#!/usr/bin/env python3
"""Strictly blind end-to-end analytical engine for ag_task5 v3.

ZERO imports from core.py: reads exclusively from raw operational CSV/XLSX files in target/.
Implements:
- Full Layer-1 ingestion & conformance (Q1-2024 crosswalk mapping, exact duplicate replay removal
  on MES and badge logs, APPROVED_2027 capital filter dropping DRAFT_2026 rows).
- Step 1: Daily multi-day biomechanical fatigue carryover (exponential rest-day recovery + convex hazard)
  + 11 blind variants (including init_zero_2027, dist_lag_7d, power_free, nb_mle, log_poisson, binned_2d, huber, lad_l1).
- Step 2: Cell-specific operator attrition from certification survivors & badge exits + cumulative-shift learning curve
  + 11 blind variants (including badge_exit_km, end_of_month_exit, badge_km_eom, power_curve, step_bins, spline_curve).
- Step 3: Right-censored Weibull wear-out survival governing replace-on-removal DC nutrunner conversion
  + 10 blind variants (including gamma_surv, lognormal_surv, loglogistic_surv, kaplan_meier, nelson_aalen, piecewise_exp, eb_cell_rates, cell_fe_poisson).
- Full 1,210-combination Cartesian cross-specification stability matrix (11 x 11 x 10).
- Native-unit 2026 held-out falsification F1, F2, F3 (zero 2027 outcomes observed).
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from scipy import stats
from scipy.optimize import linprog, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

THRESHOLD_RATE = 20.00
BASE_2024 = dt.date(2024, 1, 1)
BASE_2027 = dt.date(2027, 1, 1)
END_2025 = dt.date(2025, 12, 31)
END_2026 = dt.date(2026, 12, 31)


def _l1_linprog(X, y, w=None, nonneg=False):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    wt = np.ones(n) if w is None else np.asarray(w, dtype=float)
    wt = wt / max(float(np.mean(wt)), 1e-9)
    c = np.concatenate([np.zeros(p), wt, wt])
    A_eq = np.hstack([X, np.eye(n), -np.eye(n)])
    bounds = ([(0.0, None)] * p if nonneg else [(None, None)] * p) + [(0.0, None)] * (2 * n)
    res = linprog(c, A_eq=A_eq, b_eq=y, bounds=bounds, method="highs")
    if not res.success:
        sw = np.sqrt(np.maximum(wt, 1e-9))
        coef, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        return np.maximum(coef, 0.0) if nonneg else coef
    return res.x[:p]


def _huber_irls(X, y, w=None, delta=1.345, nonneg=False, n_iter=30):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    wt = np.ones(n) if w is None else np.asarray(w, dtype=float)
    sw = np.sqrt(np.maximum(wt, 1e-9))
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    if nonneg:
        beta = np.maximum(beta, 0.0)
    for _ in range(n_iter):
        r = y - X @ beta
        mad = np.median(np.abs(r - np.median(r))) * 1.4826 + 1e-6
        u = np.abs(r) / (delta * mad)
        hw = np.where(u <= 1.0, 1.0, 1.0 / np.maximum(u, 1e-9))
        eff_w = wt * hw
        if nonneg:
            res = minimize(
                lambda b: float(np.sum(eff_w * (y - X @ b) ** 2)),
                beta, bounds=[(0.0, None)] * p, method="L-BFGS-B",
            )
            beta = res.x
        else:
            s2 = np.sqrt(np.maximum(eff_w, 1e-9))
            beta, *_ = np.linalg.lstsq(X * s2[:, None], y * s2, rcond=None)
    return beta


def _read_csv_dedup(path):
    raw_n = 0
    seen = set()
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        cols = r.fieldnames
        for row in r:
            raw_n += 1
            key = tuple(row[c] for c in cols)
            if key in seen:
                continue
            seen.add(key)
            rows.append(row)
    return rows, raw_n, raw_n - len(rows)


def _compute_fatigue_series(day_ords, w_vals, tau, init_f=0.0):
    n = len(day_ords)
    f_pre = np.zeros(n, dtype=float)
    if n == 0:
        return f_pre
    f_cur = float(init_f)
    f_pre[0] = f_cur
    for i in range(1, n):
        gap = int(day_ords[i] - day_ords[i - 1])
        f_cur = float(np.exp(-gap / tau)) * (f_cur + float(w_vals[i - 1]))
        f_pre[i] = f_cur
    return f_pre


def _compute_streak_and_lags(day_ords, w_vals, max_lag=7):
    n = len(day_ords)
    streak = np.ones(n, dtype=int)
    lags = np.zeros((n, max_lag), dtype=float)
    for i in range(n):
        if i > 0 and (day_ords[i] - day_ords[i - 1]) == 1:
            streak[i] = streak[i - 1] + 1
        j = i - 1
        while j >= 0:
            gap = int(day_ords[i] - day_ords[j])
            if gap > max_lag:
                break
            if gap >= 1:
                lags[i, gap - 1] += float(w_vals[j])
            j -= 1
    return streak, lags


def _weib_fleg(u0, du, k, eta):
    grid = np.linspace(0.0, float(du), 160)
    u = float(u0) + grid
    S = np.exp(-((u / eta) ** k - (float(u0) / eta) ** k))
    return float(np.trapezoid(S, grid) / max(float(du), 1e-9))


def load_pack(target_dir=TARGET_DIR):
    """Ingest and conform all 15 usable operational records from target/ (ignoring the 3 distractors)."""
    # 1. Crosswalk
    cw_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "cell_code_crosswalk.csv"))
    legacy_to_canon = {r["legacy_cell_code"]: r["canonical_cell_code"] for r in cw_rows}
    cell_names = {r["canonical_cell_code"]: r["cell_name"] for r in cw_rows}
    cells = [r["canonical_cell_code"] for r in cw_rows]

    def norm_cell(cc):
        return legacy_to_canon.get(cc, cc)

    # 2. SKU engineering specs
    sku_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "part_sku_engineering_specs.csv"))
    sku_mass = {r["part_sku"]: float(r["part_mass_kg"]) for r in sku_rows}

    # 3. Training qualification register
    cert_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "training_qualification_register_2026.csv"))
    certs = []
    cert_m_by_op = {}
    for r in cert_rows:
        d = dt.date.fromisoformat(r["cert_issue_date"])
        cm = (d.year - 2024) * 12 + (d.month - 1)
        c = norm_cell(r["cell_id"])
        oid = r["operator_id"]
        certs.append(dict(operator_id=oid, cell_id=c, cert_month=cm, cert_date=d))
        cert_m_by_op[oid] = cm

    # 4. Badge shift attendance log (Large CSV #2 — exact duplicate removal!)
    badge_rows, badge_raw_n, badge_dups = _read_csv_dedup(os.path.join(target_dir, "badge_shift_attendance_log_2024_2026.csv"))
    # Map (cell, op, date_iso) -> (day_ord, month_idx, shift_hours)
    shift_map = {}
    for r in badge_rows:
        d = dt.date.fromisoformat(r["shift_date"])
        c = norm_cell(r["cell_id"])
        oid = r["operator_id"]
        m = (d.year - 2024) * 12 + (d.month - 1)
        d_ord = (d - BASE_2024).days
        shift_map[(c, oid, r["shift_date"])] = (d_ord, m, float(r["shift_hours"]))

    # 5. MES work order executions (Large CSV #1 — exact duplicate removal!)
    mes_rows, mes_raw_n, mes_dups = _read_csv_dedup(os.path.join(target_dir, "mes_work_order_executions_2024_2026.csv"))
    daily_tonnes = {}
    daily_mes_hrs = {}
    for r in mes_rows:
        c = norm_cell(r["cell_id"])
        oid = r["operator_id"]
        diso = r["work_date"]
        k = (c, oid, diso)
        t_kg = float(r["units_assembled"]) * sku_mass[r["part_sku"]]
        daily_tonnes[k] = daily_tonnes.get(k, 0.0) + t_kg / 1000.0
        daily_mes_hrs[k] = daily_mes_hrs.get(k, 0.0) + float(r["order_hours"])

    # 6. EHS musculoskeletal overexertion incident log
    ehs_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "ehs_ergonomic_incident_log_2024_2026.csv"))
    daily_msd = {}
    for r in ehs_rows:
        c = norm_cell(r["cell_id"])
        k = (c, r["operator_id"], r["incident_date"])
        daily_msd[k] = daily_msd.get(k, 0) + 1

    # Assemble per-operator sorted daily shift sequences for Step 1
    by_op_daily = {}
    for (c, oid, diso), (d_ord, m, sh_h) in shift_map.items():
        w_t = daily_tonnes.get((c, oid, diso), 0.0)
        y_i = daily_msd.get((c, oid, diso), 0)
        by_op_daily.setdefault((c, oid), []).append((d_ord, m, sh_h, w_t, y_i))

    op_seqs = []
    op_sh_by_cm = {}
    for (c, oid), lst in sorted(by_op_daily.items()):
        lst.sort(key=lambda x: x[0])
        d_ords = np.array([x[0] for x in lst], dtype=int)
        months = np.array([x[1] for x in lst], dtype=int)
        hours = np.array([x[2] for x in lst], dtype=float)
        ws = np.array([x[3] for x in lst], dtype=float)
        ys = np.array([x[4] for x in lst], dtype=int)
        st, lags = _compute_streak_and_lags(d_ords, ws, max_lag=7)
        op_seqs.append(dict(
            cell_id=c, operator_id=oid, day_ords=d_ords, months=months,
            hours=hours, w=ws, incidents=ys, streak=st, lags=lags,
        ))
        for mm, hh in zip(months, hours):
            k = (c, oid, int(mm))
            pn, ph = op_sh_by_cm.get(k, (0, 0.0))
            op_sh_by_cm[k] = (pn + 1, ph + float(hh))

    # 7. QA cognitive assembly defect log -> monthly Step 2 panel
    qa_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "qa_assembly_defect_log_2024_2026.csv"))
    qa_by_cm = {}
    for r in qa_rows:
        d = dt.date.fromisoformat(r["defect_date"])
        m = (d.year - 2024) * 12 + (d.month - 1)
        k = (norm_cell(r["cell_id"]), r["operator_id"], m)
        qa_by_cm[k] = qa_by_cm.get(k, 0) + 1

    # Compute empirical cell mean shifts/month for pre-2024 cumulative shift initialization
    s2_cell_spm = {}
    for c in cells:
        vals = [n_sh for (cc, _, _), (n_sh, _) in op_sh_by_cm.items() if cc == c]
        s2_cell_spm[c] = float(np.mean(vals))

    s2_monthly = []
    s2_dec2025_active = {c: [] for c in cells}
    s2_dec2026_active = {c: [] for c in cells}
    by_cop = {}
    for (c, oid, m), (n_sh, hrs) in op_sh_by_cm.items():
        by_cop.setdefault((c, oid), []).append((m, n_sh, hrs))

    for (c, oid), mlist in sorted(by_cop.items()):
        mlist.sort(key=lambda x: x[0])
        cm_cert = cert_m_by_op[oid]
        cum_sh = max(0, -cm_cert) * s2_cell_spm[c]
        for m, n_sh, hrs in mlist:
            defs = qa_by_cm.get((c, oid, m), 0)
            s2_monthly.append(dict(
                month=m, cell_id=c, operator_id=oid, cert_month=cm_cert,
                shifts_start=cum_sh, shifts_worked=n_sh, hours=hrs, defects=defs,
            ))
            cum_sh += n_sh
            if m == 23:
                s2_dec2025_active[c].append(dict(operator_id=oid, cum_shifts=cum_sh))
            if m == 35:
                s2_dec2026_active[c].append(dict(operator_id=oid, cum_shifts=cum_sh))

    s2_2026_obs_rate = {}
    for c in cells:
        r26 = [r for r in s2_monthly if r["cell_id"] == c and 24 <= r["month"] <= 35]
        s2_2026_obs_rate[c] = 1000.0 * sum(r["defects"] for r in r26) / sum(r["hours"] for r in r26)

    # 8. Active serialized tool fleet register (2026-12-31)
    fleet_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "cell_tool_fleet_register_2026.csv"))
    s3_active_fleet = []
    for r in fleet_rows:
        inst_d = dt.date.fromisoformat(r["install_date"])
        cum_h = float(r["cumulative_operating_hours"])
        age_26_days = max(1, (END_2026 - inst_d).days)
        duty_26 = cum_h / (age_26_days / 365.25)
        u_end25 = cum_h * ((END_2025 - inst_d).days / float(age_26_days)) if inst_d <= END_2025 else None
        s3_active_fleet.append(dict(
            tool_id=r["tool_id"], cell_id=norm_cell(r["cell_id"]),
            tool_generation=r["tool_generation"], install_date=inst_d,
            cum_hours=cum_h, duty_2026_est=duty_26, u_end2025=u_end25,
        ))

    # 9. Completed legacy pneumatic tool removals (2022-2026)
    rem_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "tool_overhaul_and_failure_log_2022_2026.csv"))
    s3_removals = []
    for r in rem_rows:
        inst_d = dt.date.fromisoformat(r["install_date"])
        rem_d = dt.date.fromisoformat(r["removal_date"])
        lh = float(r["hours_at_removal"])
        life_days = max(1, (rem_d - inst_d).days)
        duty_est = lh / (life_days / 365.25)
        u_end25 = lh * ((END_2025 - inst_d).days / float(life_days)) if (rem_d > END_2025 and inst_d <= END_2025) else None
        s3_removals.append(dict(
            removal_id=r["removal_id"], tool_id=r["tool_id"], cell_id=norm_cell(r["cell_id"]),
            install_date=inst_d, removal_date=rem_d, removal_year=rem_d.year,
            life_hours=lh, duty_est=duty_est, u_end2025=u_end25,
        ))

    # 10. Monthly cell tooling exposure & vibration incidents (2024-2026)
    exp_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "cell_tooling_exposure_2024_2026.csv"))
    vib_rows, _, _ = _read_csv_dedup(os.path.join(target_dir, "tool_vibration_incident_log_2024_2026.csv"))
    vib_cnt = {}
    for r in vib_rows:
        d = dt.date.fromisoformat(r["event_date"])
        m = (d.year - 2024) * 12 + (d.month - 1)
        k = (m, norm_cell(r["cell_id"]), r["tool_generation"])
        vib_cnt[k] = vib_cnt.get(k, 0) + 1

    s3_tool_monthly = []
    for r in exp_rows:
        y, mo = map(int, r["year_month"].split("-"))
        m = (y - 2024) * 12 + (mo - 1)
        c = norm_cell(r["cell_id"])
        lh = float(r["legacy_pneumatic_hours"])
        dh = float(r["dc_nutrunner_hours"])
        li = vib_cnt.get((m, c, "LEGACY_PNEUMATIC"), 0)
        di = vib_cnt.get((m, c, "DC_NUTRUNNER"), 0)
        s3_tool_monthly.append(dict(
            month=m, cell_id=c, legacy_hours=lh, dc_hours=dh,
            total_hours=lh + dh, legacy_incidents=li, dc_incidents=di, total_incidents=li + di,
        ))

    # 11. 2027 production schedule & staffing workbook
    wb1 = openpyxl.load_workbook(os.path.join(target_dir, "production_schedule_and_staffing_2027.xlsx"), data_only=True)
    ws_tgt = wb1["2027_Cell_Targets"]
    hdr_t = [c.value for c in ws_tgt[1]]
    cell_plan_2027 = {}
    for row in ws_tgt.iter_rows(min_row=2, values_only=True):
        d = dict(zip(hdr_t, row))
        cell_plan_2027[d["cell_id"]] = dict(
            cell_name=d["cell_name"],
            planned_hours_2027=float(d["planned_hours_2027"]),
            planned_seats_2027=int(d["planned_seats_2027"]),
            active_seats_dec_2026=int(d["active_seats_dec_2026"]),
            planned_rotation_code=str(d["planned_rotation_code"]),
        )

    ws_mix = wb1["2027_SKU_Production_Mix"]
    hdr_m = [c.value for c in ws_mix[1]]
    w27_by_cell = {c: 0.0 for c in cells}
    for row in ws_mix.iter_rows(min_row=2, values_only=True):
        d = dict(zip(hdr_m, row))
        w27_by_cell[d["cell_id"]] += float(d["planned_units_per_shift"]) * sku_mass[d["part_sku"]] / 1000.0

    ws_cal = wb1["2027_Crew_Shift_Calendar"]
    hdr_c = [c.value for c in ws_cal[1]]
    cal_by_cell = {c: [] for c in cells}
    for row in ws_cal.iter_rows(min_row=2, values_only=True):
        d = dict(zip(hdr_c, row))
        dt_obj = dt.date.fromisoformat(str(d["shift_date"])[:10])
        cal_by_cell[d["cell_id"]].append(((dt_obj - BASE_2027).days, float(d["planned_shift_hours"])))

    s1_plan_2027 = {}
    for c in cells:
        cal_c = sorted(cal_by_cell[c], key=lambda x: x[0])
        days27 = np.array([x[0] for x in cal_c], dtype=int)
        hrs27 = np.array([x[1] for x in cal_c], dtype=float)
        w27 = np.full(len(days27), w27_by_cell[c], dtype=float)
        days_2y = np.concatenate([days27, days27 + 365])
        w_2y = np.concatenate([w27, w27])
        st_2y, lag_2y = _compute_streak_and_lags(days_2y, w_2y, max_lag=7)
        s1_plan_2027[c] = dict(
            cell_id=c, rot_code=cell_plan_2027[c]["planned_rotation_code"],
            days=days27, hours=hrs27, w=w27, w_target=w27_by_cell[c],
            streak=st_2y[len(days27):], lags=lag_2y[len(days27):],
        )

    # 12. 2027 capital ergonomics plan workbook (filter strictly to APPROVED_2027!)
    wb2 = openpyxl.load_workbook(os.path.join(target_dir, "capital_ergonomics_plan_2027.xlsx"), data_only=True)
    ws_cap = wb2["2027_Tooling_Policy"]
    hdr_cap = [c.value for c in ws_cap[1]]
    s3_plan_2027 = {}
    draft_dropped = 0
    for row in ws_cap.iter_rows(min_row=2, values_only=True):
        d = dict(zip(hdr_cap, row))
        if d["plan_status"] != "APPROVED_2027":
            draft_dropped += 1
            continue
        s3_plan_2027[d["cell_id"]] = dict(
            plan_id=d["plan_id"], policy=d["modernization_policy"],
            duty_2027=float(d["planned_annual_duty_hours_per_tool"]),
            legacy_dec_2026=int(d["legacy_tools_dec_2026"]),
            dc_dec_2026=int(d["dc_tools_dec_2026"]),
            capex_ksek=float(d["capex_ksek"]),
        )
    for t in s3_active_fleet:
        t["duty_2027"] = s3_plan_2027[t["cell_id"]]["duty_2027"]

    # Control metrics
    badge_hrs_total = sum(r["hours"] for r in s2_monthly)
    tool_hrs_total = sum(r["total_hours"] for r in s3_tool_monthly)
    controls = dict(
        cells_count=len(cells),
        sku_count=len(sku_rows),
        cert_count=len(certs),
        mes_raw_rows=mes_raw_n,
        mes_dups_dropped=mes_dups,
        mes_clean_rows=len(mes_rows),
        badge_raw_rows=badge_raw_n,
        badge_dups_dropped=badge_dups,
        badge_clean_rows=len(badge_rows),
        ehs_incident_rows=len(ehs_rows),
        qa_defect_rows=len(qa_rows),
        fleet_active_tools=len(s3_active_fleet),
        fleet_legacy_tools=sum(1 for t in s3_active_fleet if t["tool_generation"] == "LEGACY_PNEUMATIC"),
        fleet_dc_tools=sum(1 for t in s3_active_fleet if t["tool_generation"] == "DC_NUTRUNNER"),
        tool_removal_rows=len(s3_removals),
        tool_exposure_rows=len(s3_tool_monthly),
        vib_incident_rows=len(vib_rows),
        draft_projects_dropped=draft_dropped,
        total_planned_hours_2027=sum(cell_plan_2027[c]["planned_hours_2027"] for c in cells),
        tooling_to_badge_hours_ratio=round(tool_hrs_total / max(badge_hrs_total, 1.0), 4),
        max_daily_mes_hours=round(max(daily_mes_hrs.values()), 2),
    )

    return dict(
        cells=cells, cell_names=cell_names, op_seqs=op_seqs,
        s1_plan_2027=s1_plan_2027, s2_certs=certs, s2_monthly=s2_monthly,
        s2_cell_spm=s2_cell_spm, s2_dec2025_active=s2_dec2025_active,
        s2_dec2026_active=s2_dec2026_active, s2_2026_obs_rate=s2_2026_obs_rate,
        s3_active_fleet=s3_active_fleet, s3_removals=s3_removals,
        s3_tool_monthly=s3_tool_monthly, s3_plan_2027=s3_plan_2027,
        cell_plan_2027=cell_plan_2027, controls=controls,
    )


# =============================================================================
# STEP 1 BLIND ESTIMATORS & SHORTCUTS
# =============================================================================

def _flatten_s1(data, max_month=35, min_month=0, tau=None):
    w_l, h_l, y_l, st_l, lag_l, m_l, c_l, f_l = [], [], [], [], [], [], [], []
    for rec in data["op_seqs"]:
        f_seq = _compute_fatigue_series(rec["day_ords"], rec["w"], tau, 0.0) if tau is not None else None
        mk = (rec["months"] >= min_month) & (rec["months"] <= max_month)
        if not np.any(mk):
            continue
        w_l.append(rec["w"][mk])
        h_l.append(rec["hours"][mk])
        y_l.append(rec["incidents"][mk])
        st_l.append(rec["streak"][mk])
        lag_l.append(rec["lags"][mk])
        m_l.append(rec["months"][mk])
        c_l.append(np.full(int(np.sum(mk)), rec["cell_id"], dtype=object))
        if f_seq is not None:
            f_l.append(f_seq[mk])
    out = dict(
        w=np.concatenate(w_l), h=np.concatenate(h_l), y=np.concatenate(y_l),
        streak=np.concatenate(st_l), lags=np.vstack(lag_l),
        months=np.concatenate(m_l), cells=np.concatenate(c_l),
    )
    if tau is not None:
        out["f_pre"] = np.concatenate(f_l)
    return out


def _plan_f_pre(plan_rec, tau, init_zero=False):
    days = plan_rec["days"]
    w = plan_rec["w"]
    if init_zero:
        return _compute_fatigue_series(days, w, tau, 0.0)
    days_2y = np.concatenate([days, days + 365])
    w_2y = np.concatenate([w, w])
    return _compute_fatigue_series(days_2y, w_2y, tau, 0.0)[len(days):]


def _agg_s1_bins(d_flat, n_w=6, n_f=14):
    w_q = np.quantile(d_flat["w"], np.linspace(0.0, 1.0, n_w + 1))
    w_q[-1] += 1e-6
    f_pos = d_flat["f_pre"][d_flat["f_pre"] > 1e-6]
    f_q = np.concatenate([[0.0], np.quantile(f_pos, np.linspace(0.0, 1.0, n_f))])
    f_q[-1] += 1e-6
    wb = np.clip(np.searchsorted(w_q, d_flat["w"], side="right") - 1, 0, n_w - 1)
    fb = np.clip(np.searchsorted(f_q, d_flat["f_pre"], side="right") - 1, 0, n_f - 1)
    bid = wb * n_f + fb
    rows = []
    for k in np.unique(bid):
        mk = (bid == k)
        hk = float(np.sum(d_flat["h"][mk])) / 1000.0
        if hk <= 0:
            continue
        rows.append((
            hk,
            float(np.sum(d_flat["y"][mk])),
            float(np.sum(d_flat["w"][mk] * d_flat["h"][mk]) / np.sum(d_flat["h"][mk])),
            float(np.sum(d_flat["f_pre"][mk] * d_flat["h"][mk]) / np.sum(d_flat["h"][mk])),
            float(np.sum((d_flat["f_pre"][mk] ** 2) * d_flat["h"][mk]) / np.sum(d_flat["h"][mk])),
        ))
    arr = np.array(rows, dtype=float)
    return arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]


def fit_s1_blind(data, mode="golden", max_month=35):
    min_m = 12 if mode == "recent_24m" else 0
    cells = data["cells"]
    init_zero = (mode == "init_zero_2027")

    if mode == "dist_lag_7d":
        d = _flatten_s1(data, max_month=max_month, min_month=min_m)
        hk = d["h"] / 1000.0
        y = d["y"]
        w = d["w"]
        L = d["lags"]

        def nll_dl(p):
            b0, bw, bf = p[0], p[1], p[2]
            wts = np.exp(p[3:])
            wts = wts / max(float(np.sum(wts)), 1e-9)
            z = L @ wts
            lam = np.maximum(b0 + bw * w + bf * (z ** 2), 1e-5)
            return float(np.sum(hk * lam - y * np.log(np.maximum(hk * lam, 1e-12))))

        p0 = [1.8, 2.8, 120.0, 0.0, -0.4, -0.8, -1.2, -1.6, -2.0, -2.4]
        bnds = [(0.05, 15.0), (0.0, 25.0), (0.0, 800.0)] + [(-8.0, 2.0)] * 7
        res = minimize(nll_dl, p0, bounds=bnds, method="L-BFGS-B")
        b0, bw, bf = res.x[0], res.x[1], res.x[2]
        wts = np.exp(res.x[3:])
        wts = wts / float(np.sum(wts))
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            z27 = pl["lags"] @ wts
            preds[c] = float(np.mean(b0 + bw * pl["w"] + bf * (z27 ** 2)))
        return preds, dict(b0=float(b0), bw=float(bw), bf=float(bf), wts=wts.tolist())

    tau_grid = [1.5, 1.9, 2.2, 2.5, 2.8, 3.2, 3.7]
    best_nll = 1e30
    best_tau = 2.5
    best_beta = np.array([1.8, 2.8, 19.0])
    best_flat = None
    for tau in tau_grid:
        d = _flatten_s1(data, max_month=max_month, min_month=min_m, tau=tau)
        hk_t = d["h"] / 1000.0
        w_t = d["w"]
        f2_t = d["f_pre"] ** 2
        y_t = d["y"].astype(float)
        res = minimize(
            lambda b: float(np.sum(hk_t * np.maximum(b[0] + b[1] * w_t + b[2] * f2_t, 1e-5)
                                   - y_t * np.log(np.maximum(hk_t * (b[0] + b[1] * w_t + b[2] * f2_t), 1e-12)))),
            [2.0, 3.0, 20.0], bounds=[(0.1, 20.0), (0.0, 30.0), (0.0, 120.0)], method="L-BFGS-B",
        )
        if res.fun < best_nll:
            best_nll = res.fun
            best_tau = tau
            best_beta = res.x.copy()
            best_flat = d

    tau_star = best_tau
    d = best_flat
    hk_d = d["h"] / 1000.0
    y_d = d["y"].astype(float)
    w_d = d["w"]
    f_d = d["f_pre"]
    hk_b, y_b, w_b, f_b, f2_b = _agg_s1_bins(d)
    r_b = y_b / hk_b
    X_b = np.column_stack([np.ones_like(w_b), w_b, f2_b])

    if mode in ("golden", "recent_24m", "init_zero_2027"):
        b = best_beta
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            f27 = _plan_f_pre(pl, tau_star, init_zero=init_zero)
            preds[c] = float(np.mean(b[0] + b[1] * pl["w"] + b[2] * (f27 ** 2)))
        return preds, dict(tau=tau_star, beta=b.tolist())

    if mode == "nb_mle":
        def nll_nb(p):
            b0, b1, b2, alpha = p
            mu = hk_b * np.maximum(b0 + b1 * w_b + b2 * f2_b, 1e-5)
            r_nb = 1.0 / max(alpha, 1e-4)
            return -float(np.sum(
                stats.nbinom.logpmf(np.round(y_b).astype(int), r_nb, r_nb / (r_nb + mu))
            ))
        res = minimize(nll_nb, [best_beta[0], best_beta[1], best_beta[2], 0.03],
                       bounds=[(0.05, 15.0), (0.0, 25.0), (0.0, 80.0), (1e-4, 1.5)], method="L-BFGS-B")
        b = res.x[:3]
        preds = {c: float(np.mean(b[0] + b[1] * data["s1_plan_2027"][c]["w"] + b[2] * (_plan_f_pre(data["s1_plan_2027"][c], tau_star) ** 2))) for c in cells}
        return preds, dict(tau=tau_star, beta=b.tolist())

    if mode == "log_poisson":
        f2_d = f_d ** 2
        res = minimize(
            lambda b: float(np.sum(hk_d * np.exp(np.clip(b[0] + b[1] * w_d + b[2] * f_d + b[3] * f2_d, -5, 5))
                                   - y_d * (np.log(hk_d) + np.clip(b[0] + b[1] * w_d + b[2] * f_d + b[3] * f2_d, -5, 5)))),
            [0.8, 0.8, 0.6, 0.2], method="BFGS",
        )
        b = res.x
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            f27 = _plan_f_pre(pl, tau_star)
            preds[c] = float(np.mean(np.exp(b[0] + b[1] * pl["w"] + b[2] * f27 + b[3] * (f27 ** 2))))
        return preds, dict(tau=tau_star, beta=b.tolist())

    if mode == "add_lin_quad":
        res = minimize(
            lambda b: float(np.sum(hk_d * np.maximum(b[0] + b[1] * w_d + b[2] * f_d + b[3] * (f_d ** 2), 1e-5)
                                   - y_d * np.log(np.maximum(hk_d * (b[0] + b[1] * w_d + b[2] * f_d + b[3] * (f_d ** 2)), 1e-12)))),
            [best_beta[0], best_beta[1], 0.5, best_beta[2]],
            bounds=[(0.05, 15.0), (0.0, 25.0), (0.0, 30.0), (0.0, 120.0)], method="L-BFGS-B",
        )
        b = res.x
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            f27 = _plan_f_pre(pl, tau_star)
            preds[c] = float(np.mean(b[0] + b[1] * pl["w"] + b[2] * f27 + b[3] * (f27 ** 2)))
        return preds, dict(tau=tau_star, beta=b.tolist())

    if mode in ("log_lin_f", "log_lin_f_init0"):
        res = minimize(
            lambda b: float(np.sum(hk_d * np.exp(np.clip(b[0] + b[1] * w_d + b[2] * f_d, -5, 5))
                                   - y_d * (np.log(hk_d) + np.clip(b[0] + b[1] * w_d + b[2] * f_d, -5, 5)))),
            [0.6, 1.0, 1.5], method="BFGS",
        )
        b = res.x
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            f27 = _plan_f_pre(pl, tau_star, init_zero=(mode == "log_lin_f_init0"))
            preds[c] = float(np.mean(np.exp(b[0] + b[1] * pl["w"] + b[2] * f27)))
        return preds, dict(tau=tau_star, beta=b.tolist())

    if mode == "dlag7_log":
        L_d = d["lags"]
        res = minimize(
            lambda b: float(np.sum(hk_d * np.exp(np.clip(b[0] + b[1] * w_d + L_d @ b[2:], -5, 5))
                                   - y_d * (np.log(hk_d) + np.clip(b[0] + b[1] * w_d + L_d @ b[2:], -5, 5)))),
            [0.6, 1.0, 1.0, 0.7, 0.5, 0.3, 0.2, 0.1, 0.05], method="BFGS",
        )
        b = res.x
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            preds[c] = float(np.mean(np.exp(b[0] + b[1] * pl["w"] + pl["lags"] @ b[2:])))
        return preds, dict(beta=b.tolist())

    if mode == "power_free":
        res = minimize(
            lambda p: float(np.sum(hk_d * np.maximum(p[0] + p[1] * w_d + p[2] * (np.maximum(f_d, 1e-6) ** p[3]), 1e-5)
                                   - y_d * np.log(np.maximum(hk_d * (p[0] + p[1] * w_d + p[2] * (np.maximum(f_d, 1e-6) ** p[3])), 1e-12)))),
            [best_beta[0], best_beta[1], best_beta[2], 2.0],
            bounds=[(0.05, 15.0), (0.0, 25.0), (0.0, 90.0), (1.1, 3.2)], method="L-BFGS-B",
        )
        b0, b1, b2, gam = res.x
        preds = {c: float(np.mean(b0 + b1 * data["s1_plan_2027"][c]["w"] + b2 * (np.maximum(_plan_f_pre(data["s1_plan_2027"][c], tau_star), 1e-6) ** gam))) for c in cells}
        return preds, dict(tau=tau_star, beta=[float(b0), float(b1), float(b2)], gamma=float(gam))

    if mode in ("wls", "huber", "lad_l1"):
        if mode == "wls":
            sw = np.sqrt(hk_b)
            b, *_ = np.linalg.lstsq(X_b * sw[:, None], r_b * sw, rcond=None)
            b = np.maximum(b, 0.0)
        elif mode == "huber":
            b = _huber_irls(X_b, r_b, w=hk_b, nonneg=True)
        else:
            b = _l1_linprog(X_b, r_b, w=hk_b, nonneg=True)
        preds = {c: float(np.mean(b[0] + b[1] * data["s1_plan_2027"][c]["w"] + b[2] * (_plan_f_pre(data["s1_plan_2027"][c], tau_star) ** 2))) for c in cells}
        return preds, dict(tau=tau_star, beta=b.tolist())

    if mode == "binned_2d":
        w_edges = np.array([0.0, 0.19, 0.35, 10.0])
        f_edges = np.quantile(f_d, np.linspace(0.0, 1.0, 9))
        f_edges[0] = -1e-6
        f_edges[-1] += 10.0
        w_bi = np.clip(np.searchsorted(w_edges, w_d, side="right") - 1, 0, 2)
        f_bi = np.clip(np.searchsorted(f_edges, f_d, side="right") - 1, 0, 7)
        cell_r = {}
        marg_f = {}
        for fi in range(8):
            mk = (f_bi == fi)
            marg_f[fi] = 1000.0 * float(np.sum(y_d[mk])) / max(float(np.sum(d["h"][mk])), 1.0)
        for wi in range(3):
            for fi in range(8):
                mk = (w_bi == wi) & (f_bi == fi)
                h_sum = float(np.sum(d["h"][mk]))
                cell_r[(wi, fi)] = 1000.0 * float(np.sum(y_d[mk])) / h_sum if h_sum >= 800.0 else marg_f[fi]
        preds = {}
        for c in cells:
            pl = data["s1_plan_2027"][c]
            f27 = _plan_f_pre(pl, tau_star)
            wb27 = np.clip(np.searchsorted(w_edges, pl["w"], side="right") - 1, 0, 2)
            fb27 = np.clip(np.searchsorted(f_edges, f27, side="right") - 1, 0, 7)
            preds[c] = float(np.mean([cell_r[(int(wi), int(fi))] for wi, fi in zip(wb27, fb27)]))
        return preds, dict(tau=tau_star, n_bins=24)

    raise ValueError(mode)


def eval_s1_shortcuts(data, max_month=35):
    d = _flatten_s1(data, max_month=max_month)
    cells = data["cells"]
    hk = d["h"] / 1000.0
    y = d["y"]
    w = d["w"]

    res_stat = minimize(
        lambda b: float(np.sum(hk * np.maximum(b[0] + b[1] * w, 1e-5) - y * np.log(np.maximum(hk * (b[0] + b[1] * w), 1e-12)))),
        [2.0, 12.0], bounds=[(0.05, 25.0), (0.0, 80.0)], method="L-BFGS-B",
    )
    b_stat = res_stat.x

    st_rates = {}
    for sv in range(1, 7):
        mk = (d["streak"] == sv) if sv < 6 else (d["streak"] >= 6)
        st_rates[sv] = 1000.0 * float(np.sum(y[mk])) / max(float(np.sum(d["h"][mk])), 1.0)

    mk_hi = (d["streak"] >= 4)
    r_hi = 1000.0 * float(np.sum(y[mk_hi])) / max(float(np.sum(d["h"][mk_hi])), 1.0)
    r_lo = 1000.0 * float(np.sum(y[~mk_hi])) / max(float(np.sum(d["h"][~mk_hi])), 1.0)

    mk_peak = (w >= 0.36) & (d["streak"] >= 5)
    peak_heavy_r = 1000.0 * float(np.sum(y[mk_peak])) / max(float(np.sum(d["h"][mk_peak])), 1.0)

    out = {k: {} for k in ("direct", "rigorous", "ofs", "over", "cutoff")}
    for c in cells:
        mk_26 = (d["cells"] == c) & (d["months"] >= max(0, max_month - 11))
        out["direct"][c] = 1000.0 * float(np.sum(y[mk_26])) / max(float(np.sum(d["h"][mk_26])), 1.0)
        pl = data["s1_plan_2027"][c]
        out["rigorous"][c] = float(np.mean(b_stat[0] + b_stat[1] * pl["w"]))
        out["ofs"][c] = float(np.mean([st_rates[min(int(sv), 6)] for sv in pl["streak"]]))
        out["cutoff"][c] = float(np.mean(np.where(pl["streak"] >= 4, r_hi, r_lo)))
        out["over"][c] = peak_heavy_r if pl["w_target"] > 0.34 else out["direct"][c]
    out["b_stat"] = b_stat.tolist()
    out["st_rates"] = st_rates
    out["r_hi"] = r_hi
    out["r_lo"] = r_lo
    out["peak_heavy_r"] = peak_heavy_r
    return out


# =============================================================================
# STEP 2 BLIND ESTIMATORS & SHORTCUTS
# =============================================================================

def _rollout_s2(dec_roster, seats_2027, q_annual, err_asym, err_nov, tau_shifts,
                spm, rate_fn=None, exit_timing="start"):
    p_exit_m = 1.0 - (1.0 - float(np.clip(q_annual, 0.0, 0.95))) ** (1.0 / 12.0)
    surv_m = 1.0 - p_exit_m

    def _rate(n_val):
        if rate_fn is not None:
            return float(rate_fn(n_val))
        return float(err_asym + err_nov * np.exp(-n_val / max(tau_shifts, 1.0)))

    cohorts = [(1.0, float(n0)) for n0 in dec_roster]
    tot_h = 0.0
    tot_err = 0.0
    for _ in range(12):
        if exit_timing == "start":
            cohorts = [(w * surv_m, n0) for (w, n0) in cohorts if w * surv_m > 1e-9]
            cur_pop = sum(w for w, _ in cohorts)
            hire_w = max(0.0, float(seats_2027) - cur_pop)
            if hire_w > 1e-9:
                cohorts.append((hire_w, 0.0))
            for w, n0 in cohorts:
                mid_n = n0 + 0.5 * spm
                h_m = w * spm * 8.0
                tot_h += h_m
                tot_err += _rate(mid_n) * h_m / 1000.0
            cohorts = [(w, n0 + spm) for (w, n0) in cohorts]
        else:
            cur_pop = sum(w for w, _ in cohorts)
            hire_w = max(0.0, float(seats_2027) - cur_pop)
            if hire_w > 1e-9:
                cohorts.append((hire_w, 0.0))
            for w, n0 in cohorts:
                mid_n = n0 + 0.5 * spm
                h_m = w * spm * 8.0
                tot_h += h_m
                tot_err += _rate(mid_n) * h_m / 1000.0
            cohorts = [(w * surv_m, n0 + spm) for (w, n0) in cohorts if w * surv_m > 1e-9]
    return 1000.0 * tot_err / max(tot_h, 1e-9)


def fit_s2_blind(data, mode="golden", max_month=35, target_seats=None):
    min_m = 12 if mode == "recent_24m" else 0
    cells = data["cells"]
    rows = [r for r in data["s2_monthly"] if min_m <= r["month"] <= max_month]
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defects = np.array([r["defects"] for r in rows], dtype=float)

    surv_ops = {(r["cell_id"], r["operator_id"]) for r in data["s2_monthly"] if r["month"] == max_month}
    active_by_cm = {}
    op_months = {}
    for r in data["s2_monthly"]:
        if r["month"] <= max_month:
            active_by_cm.setdefault((r["cell_id"], r["month"]), set()).add(r["operator_id"])
            op_months.setdefault((r["cell_id"], r["operator_id"]), []).append(r["month"])

    end_ord = (dt.date(2026, 12, 31) - BASE_2024).days if max_month == 35 else (dt.date(2025, 12, 31) - BASE_2024).days
    q_cell = {}
    for c in cells:
        certs_c = [x for x in data["s2_certs"] if x["cell_id"] == c and x["cert_month"] <= max_month - 1]
        ages = np.array([max_month - x["cert_month"] for x in certs_c], dtype=float)
        alive = np.array([1.0 if (c, x["operator_id"]) in surv_ops else 0.0 for x in certs_c], dtype=float)
        res_s = minimize(
            lambda z: -float(np.sum(alive * np.log(np.clip((1.0 - 1.0 / (1.0 + np.exp(-z[0]))) ** ages, 1e-9, 1 - 1e-9))
                                    + (1.0 - alive) * np.log(np.clip(1.0 - (1.0 - 1.0 / (1.0 + np.exp(-z[0]))) ** ages, 1e-9, 1 - 1e-9)))),
            [-3.0], method="BFGS",
        )
        p_surv = float(1.0 / (1.0 + np.exp(-res_s.x[0])))

        at_risk = exits = 0
        s_prod = 1.0
        n_trans = 0
        for m in range(min_m, max_month):
            s0 = active_by_cm.get((c, m), set())
            s1 = active_by_cm.get((c, m + 1), set())
            if len(s0) > 0:
                at_risk += len(s0)
                ex_m = len(s0 - s1)
                exits += ex_m
                s_prod *= max(1.0 - ex_m / float(len(s0)), 1e-6)
                n_trans += 1
        p_km = exits / max(at_risk, 1)
        p_km_prod = 1.0 - (s_prod ** (1.0 / max(n_trans, 1)))

        if mode in ("badge_exit_km", "badge_km_eom"):
            q_cell[c] = float(1.0 - (1.0 - p_km) ** 12)
        elif mode in ("badge_km_35", "badge_km_35_eom"):
            q_cell[c] = float(1.0 - (1.0 - p_km_prod) ** 12)
        elif mode == "badge_cont_eom":
            py_c = 0.0
            ex_c = 0.0
            for seq in data["op_seqs"]:
                if seq["cell_id"] != c:
                    continue
                mk_s = seq["months"] <= max_month
                if not np.any(mk_s):
                    continue
                d_s = seq["day_ords"][mk_s]
                m_s = seq["months"][mk_s]
                if int(m_s[-1]) == max_month:
                    py_c += max(float(end_ord - int(d_s[0])), 15.0) / 365.25
                else:
                    py_c += max(float(int(d_s[-1]) - int(d_s[0])) + 15.0, 15.0) / 365.25
                    ex_c += 1.0
            q_cell[c] = float(1.0 - np.exp(-ex_c / max(py_c, 1e-6)))
        elif mode in ("joint_surv_exit", "joint_surv_eom"):
            def nll_j(z):
                pm = 1.0 / (1.0 + np.exp(-z[0]))
                s_c = np.clip((1.0 - pm) ** ages, 1e-9, 1 - 1e-9)
                ll1 = np.sum(alive * np.log(s_c) + (1.0 - alive) * np.log(1.0 - s_c))
                ll2 = exits * np.log(max(pm, 1e-9)) + (at_risk - exits) * np.log(max(1.0 - pm, 1e-9))
                return -float(ll1 + ll2)
            p_m = float(1.0 / (1.0 + np.exp(-minimize(nll_j, [-3.0], method="BFGS").x[0])))
            q_cell[c] = float(1.0 - (1.0 - p_m) ** 12)
        elif mode == "joint_exact_eom":
            def nll_je(z):
                lam = float(np.exp(z[0]))
                ll = 0.0
                for x in certs_c:
                    ms = op_months.get((c, x["operator_id"]))
                    cm = x["cert_month"]
                    if ms is None:
                        dur = max(0.5 - cm, 0.5)
                        ll += float(np.log(max(1.0 - np.exp(-lam * dur), 1e-12)))
                    else:
                        m1 = max(ms)
                        if m1 == max_month:
                            dur = max(float(max_month - cm), 0.5)
                            ll += -lam * dur
                        else:
                            dur_s = max(float(m1 - cm), 0.0)
                            ll += -lam * dur_s + float(np.log(max(1.0 - np.exp(-lam), 1e-12)))
                return -float(ll)
            lam_hat = float(np.exp(minimize(nll_je, [-3.0], method="BFGS").x[0]))
            q_cell[c] = float(1.0 - np.exp(-12.0 * lam_hat))
        elif mode == "joint_exact_day_cspline_eom":
            op_span_c = {}
            for seq in data["op_seqs"]:
                if seq["cell_id"] != c:
                    continue
                mk_s = seq["months"] <= max_month
                if np.any(mk_s):
                    op_span_c[seq["operator_id"]] = (int(seq["day_ords"][mk_s][-1]), int(seq["months"][mk_s][-1]))
            def nll_jd(z):
                lam = float(np.exp(z[0]))
                ll = 0.0
                for x in certs_c:
                    c_ord = (x["cert_date"] - BASE_2024).days
                    sp = op_span_c.get(x["operator_id"])
                    if sp is None:
                        dur = max(float(-c_ord), 15.0)
                        ll += float(np.log(max(1.0 - np.exp(-lam * dur), 1e-12)))
                    else:
                        d1, m1 = sp
                        if m1 == max_month:
                            ll += -lam * max(float(end_ord - c_ord), 15.0)
                        else:
                            ll += float(np.log(max(lam, 1e-12))) - lam * max(float(d1 - c_ord) + 15.0, 15.0)
                return -float(ll)
            lam_d = float(np.exp(minimize(nll_jd, [np.log(0.0005)], method="BFGS").x[0]))
            q_cell[c] = float(1.0 - np.exp(-365.25 * lam_d))
        else:
            q_cell[c] = float(1.0 - (1.0 - p_surv) ** 12)

    rate_fn = None
    ea, en, tau = 3.4, 27.0, 150.0
    if mode in (
        "golden", "badge_exit_km", "badge_km_35", "badge_km_35_eom", "badge_cont_eom",
        "joint_surv_exit", "joint_surv_eom", "joint_exact_eom",
        "recent_24m", "end_of_month_exit", "badge_km_eom",
    ):
        res = minimize(
            lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * np.exp(-mid_n / p[2]), 1e-5)
                                   - defects * np.log(np.maximum(hrs_k * (p[0] + p[1] * np.exp(-mid_n / p[2])), 1e-12)))),
            [3.4, 27.0, 150.0], bounds=[(0.2, 20.0), (1.0, 80.0), (25.0, 600.0)], method="L-BFGS-B",
        )
        ea, en, tau = [float(x) for x in res.x]
    elif mode == "joint_exact_day_cspline_eom":
        knots = np.quantile(mid_n, [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0])
        def _ncs(x_arr):
            xa = np.asarray(x_arr, dtype=float)
            kK, kKm1 = knots[-1], knots[-2]
            dp = lambda u, k: (np.maximum(u - k, 0.0) ** 3 - np.maximum(u - kK, 0.0) ** 3) / (kK - k)
            dKm1 = dp(xa, kKm1)
            cols = [np.ones_like(xa), xa] + [dp(xa, knots[j]) - dKm1 for j in range(len(knots) - 2)]
            return np.column_stack(cols)
        X_cs = _ncs(mid_n)
        mu_c, sd_c = X_cs[:, 1:].mean(axis=0), X_cs[:, 1:].std(axis=0)
        X_std = np.column_stack([X_cs[:, 0], (X_cs[:, 1:] - mu_c) / sd_c])
        b_cs = minimize(
            lambda b: float(np.sum(hrs_k * np.exp(np.clip(X_std @ b, -4, 5))
                                   - defects * (np.log(hrs_k) + np.clip(X_std @ b, -4, 5)))),
            [np.log(6.0)] + [0.0] * (X_std.shape[1] - 1), method="BFGS",
        ).x
        def rate_fn(nv):
            xv = _ncs([nv])
            xs = np.concatenate([[1.0], (xv[0, 1:] - mu_c) / sd_c])
            return float(np.exp(np.clip(xs @ b_cs, -4, 5)))
    elif mode == "power_curve":
        res = minimize(
            lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * ((1.0 + mid_n / p[2]) ** (-p[3])), 1e-5)
                                   - defects * np.log(np.maximum(hrs_k * (p[0] + p[1] * ((1.0 + mid_n / p[2]) ** (-p[3]))), 1e-12)))),
            [2.8, 28.0, 160.0, 1.4], bounds=[(0.1, 15.0), (1.0, 80.0), (20.0, 800.0), (0.3, 6.0)], method="L-BFGS-B",
        )
        pa, pb, pc, pd = [float(x) for x in res.x]
        rate_fn = lambda nv: pa + pb * ((1.0 + nv / pc) ** (-pd))
    elif mode in ("step_bins", "spline_curve"):
        edges = np.array([0.0, 25.0, 55.0, 90.0, 140.0, 210.0, 320.0, 500.0, 9999.0])
        b_rates = []
        b_mids = []
        for k in range(len(edges) - 1):
            mk = (mid_n >= edges[k]) & (mid_n < edges[k + 1])
            b_rates.append(float(np.sum(defects[mk]) / max(np.sum(hrs_k[mk]), 1e-6)))
            b_mids.append(float(np.mean(mid_n[mk])) if np.any(mk) else 0.5 * (edges[k] + min(edges[k + 1], 700.0)))
        if mode == "step_bins":
            rate_fn = lambda nv: b_rates[int(np.clip(np.searchsorted(edges, nv, side="right") - 1, 0, len(b_rates) - 1))]
        else:
            bm_a = np.array(b_mids, dtype=float)
            br_a = np.array(b_rates, dtype=float)
            rate_fn = lambda nv: float(np.interp(nv, bm_a, br_a))
    elif mode in ("huber_curve", "lad_l1_curve"):
        edges = np.linspace(0.0, 650.0, 27)
        bx, by, bw = [], [], []
        for k in range(len(edges) - 1):
            mk = (mid_n >= edges[k]) & (mid_n < edges[k + 1])
            if np.sum(hrs_k[mk]) > 0.3:
                bx.append(float(np.mean(mid_n[mk])))
                by.append(float(np.sum(defects[mk]) / np.sum(hrs_k[mk])))
                bw.append(float(np.sum(hrs_k[mk])))
        bx, by, bw = np.array(bx), np.array(by), np.array(bw)
        best_loss, best_p = 1e30, (3.4, 27.0, 150.0)
        for t_cand in (90.0, 120.0, 145.0, 160.0, 185.0, 220.0):
            X = np.column_stack([np.ones_like(bx), np.exp(-bx / t_cand)])
            coef = _huber_irls(X, by, w=bw, nonneg=True) if mode == "huber_curve" else _l1_linprog(X, by, w=bw, nonneg=True)
            loss = float(np.sum(bw * np.abs(by - X @ coef)))
            if loss < best_loss:
                best_loss = loss
                best_p = (float(coef[0]), float(coef[1]), float(t_cand))
        ea, en, tau = best_p
    else:
        raise ValueError(mode)

    roster_map = data["s2_dec2026_active"] if max_month == 35 else data["s2_dec2025_active"]
    timing = "end" if mode in (
        "end_of_month_exit", "badge_km_eom", "badge_km_35_eom", "badge_cont_eom",
        "joint_surv_eom", "joint_exact_eom", "joint_exact_day_cspline_eom",
    ) else "start"
    preds = {}
    for c in cells:
        seats = target_seats[c] if target_seats is not None else data["cell_plan_2027"][c]["planned_seats_2027"]
        spm_c = float(len(data["s1_plan_2027"][c]["days"]) / 12.0) if max_month == 35 else data["s2_cell_spm"][c]
        preds[c] = _rollout_s2(
            [st["cum_shifts"] for st in roster_map[c]], seats, q_cell[c],
            ea, en, tau, spm=spm_c, rate_fn=rate_fn, exit_timing=timing,
        )
    return preds, dict(q_cell=q_cell, curve=dict(err_asym=ea, err_nov=en, tau_shifts=tau))


def eval_s2_shortcuts(data, max_month=35, target_seats=None):
    cells = data["cells"]
    rows = [r for r in data["s2_monthly"] if r["month"] <= max_month]
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defects = np.array([r["defects"] for r in rows], dtype=float)

    res = minimize(
        lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * np.exp(-mid_n / p[2]), 1e-5)
                               - defects * np.log(np.maximum(hrs_k * (p[0] + p[1] * np.exp(-mid_n / p[2])), 1e-12)))),
        [3.4, 27.0, 150.0], bounds=[(0.2, 20.0), (1.0, 80.0), (25.0, 600.0)], method="L-BFGS-B",
    )
    ea, en, tau = [float(x) for x in res.x]

    surv_ops = {(r["cell_id"], r["operator_id"]) for r in data["s2_monthly"] if r["month"] == max_month}
    certs_all = [x for x in data["s2_certs"] if x["cert_month"] <= max_month - 1]
    ages = np.array([max_month - x["cert_month"] for x in certs_all], dtype=float)
    alive = np.array([1.0 if (x["cell_id"], x["operator_id"]) in surv_ops else 0.0 for x in certs_all], dtype=float)
    res_q = minimize(
        lambda z: -float(np.sum(alive * np.log(np.clip((1.0 - 1.0 / (1.0 + np.exp(-z[0]))) ** ages, 1e-9, 1 - 1e-9))
                                + (1.0 - alive) * np.log(np.clip(1.0 - (1.0 - 1.0 / (1.0 + np.exp(-z[0]))) ** ages, 1e-9, 1 - 1e-9)))),
        [-3.0], method="BFGS",
    )
    q_pool = float(1.0 - (1.0 - 1.0 / (1.0 + np.exp(-res_q.x[0]))) ** 12)

    r_nov = float(np.sum(defects[mid_n < 120.0]) / max(np.sum(hrs_k[mid_n < 120.0]), 1e-6))
    r_vet = float(np.sum(defects[mid_n >= 120.0]) / max(np.sum(hrs_k[mid_n >= 120.0]), 1e-6))

    roster_map = data["s2_dec2026_active"] if max_month == 35 else data["s2_dec2025_active"]
    out = {k: {} for k in ("direct", "rigorous", "ofs", "over", "cutoff")}
    for c in cells:
        seats = target_seats[c] if target_seats is not None else data["cell_plan_2027"][c]["planned_seats_2027"]
        spm_c = float(len(data["s1_plan_2027"][c]["days"]) / 12.0) if max_month == 35 else data["s2_cell_spm"][c]
        r_trail = [r for r in rows if r["cell_id"] == c and r["month"] >= max(0, max_month - 11)]
        out["direct"][c] = 1000.0 * sum(r["defects"] for r in r_trail) / sum(r["hours"] for r in r_trail)
        dec_r = [st["cum_shifts"] for st in roster_map[c]]
        out["rigorous"][c] = _rollout_s2(dec_r, seats, 0.0, ea, en, tau, spm=spm_c)
        out["ofs"][c] = _rollout_s2(dec_r, seats, q_pool, ea, en, tau, spm=spm_c)
        out["over"][c] = _rollout_s2(dec_r, seats, 0.52, ea, en, tau, spm=spm_c)
        out["cutoff"][c] = _rollout_s2(dec_r, seats, 0.0, ea, en, tau, spm=spm_c,
                                       rate_fn=lambda nv: r_nov if nv < 120.0 else r_vet)
    return out, q_pool


# =============================================================================
# STEP 3 BLIND ESTIMATORS & SHORTCUTS
# =============================================================================

def fit_s3_blind(data, mode="golden", asof_year=2026):
    cells = data["cells"]
    if asof_year == 2026:
        ev_u = np.array([r["life_hours"] for r in data["s3_removals"]
                         if (mode != "recent_36m" or r["removal_year"] >= 2024)], dtype=float)
        ce_u = np.array([t["cum_hours"] for t in data["s3_active_fleet"]
                         if t["tool_generation"] == "LEGACY_PNEUMATIC"], dtype=float)
    else:
        ev_u = np.array([r["life_hours"] for r in data["s3_removals"] if r["removal_date"] <= END_2025], dtype=float)
        ce_list = [t["u_end2025"] for t in data["s3_active_fleet"]
                   if t["tool_generation"] == "LEGACY_PNEUMATIC" and t["u_end2025"] is not None and t["u_end2025"] > 0]
        for r in data["s3_removals"]:
            if r["u_end2025"] is not None and r["u_end2025"] > 0:
                ce_list.append(r["u_end2025"])
        ce_u = np.array(ce_list, dtype=float)

    max_m = 35 if asof_year == 2026 else 23
    tm = [r for r in data["s3_tool_monthly"] if r["month"] <= max_m]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in tm) / sum(r["legacy_hours"] for r in tm)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in tm) / sum(r["dc_hours"] for r in tm)

    cell_r_leg, cell_r_dc = {}, {}
    if mode == "eb_cell_rates":
        for c in cells:
            tc = [r for r in tm if r["cell_id"] == c]
            hl = sum(r["legacy_hours"] for r in tc)
            il = sum(r["legacy_incidents"] for r in tc)
            hd = sum(r["dc_hours"] for r in tc)
            id_ = sum(r["dc_incidents"] for r in tc)
            cell_r_leg[c] = 1000.0 * (il + 60.0 * r_leg) / (hl + 60000.0)
            cell_r_dc[c] = 1000.0 * (id_ + 60.0 * r_dc) / (hd + 60000.0)
    elif mode == "cell_fe_poisson":
        # Multiplicative cell fixed-effect Poisson GLM on (legacy, dc) exposures
        c_idx = {c: i for i, c in enumerate(cells)}
        obs_h, obs_y, obs_ci, obs_is_leg = [], [], [], []
        for r in tm:
            if r["legacy_hours"] > 0:
                obs_h.append(r["legacy_hours"] / 1000.0); obs_y.append(r["legacy_incidents"])
                obs_ci.append(c_idx[r["cell_id"]]); obs_is_leg.append(1.0)
            if r["dc_hours"] > 0:
                obs_h.append(r["dc_hours"] / 1000.0); obs_y.append(r["dc_incidents"])
                obs_ci.append(c_idx[r["cell_id"]]); obs_is_leg.append(0.0)
        oh, oy, oci, oil = np.array(obs_h), np.array(obs_y), np.array(obs_ci), np.array(obs_is_leg)

        def nll_fe(p):
            # p[0]=log(r_dc), p[1]=log(r_leg/r_dc), p[2..7]=cell FE (constrained mean 0 via penalty)
            fe = np.concatenate([[0.0], p[2:]])
            fe = fe - np.mean(fe)
            eta_v = p[0] + p[1] * oil + fe[oci]
            lam = np.exp(np.clip(eta_v, -4, 5))
            return float(np.sum(oh * lam - oy * np.log(np.maximum(oh * lam, 1e-12))) + 10.0 * np.sum(fe ** 2))

        res_fe = minimize(nll_fe, [np.log(r_dc), np.log(r_leg / max(r_dc, 0.1))] + [0.0] * (len(cells) - 1), method="BFGS")
        fe_hat = np.concatenate([[0.0], res_fe.x[2:]])
        fe_hat = fe_hat - np.mean(fe_hat)
        for i, c in enumerate(cells):
            cell_r_dc[c] = float(np.exp(res_fe.x[0] + fe_hat[i]))
            cell_r_leg[c] = float(np.exp(res_fe.x[0] + res_fe.x[1] + fe_hat[i]))
    else:
        for c in cells:
            cell_r_leg[c] = r_leg
            cell_r_dc[c] = r_dc

    meta = dict(r_leg=r_leg, r_dc=r_dc)
    if mode in ("golden", "eb_cell_rates", "cell_fe_poisson", "recent_36m"):
        def nll_wb(p):
            k, eta = np.exp(p[0]), np.exp(p[1])
            ll1 = np.sum(np.log(k) - k * np.log(eta) + (k - 1.0) * np.log(ev_u) - (ev_u / eta) ** k)
            ll0 = np.sum(-(ce_u / eta) ** k)
            return -float(ll1 + ll0)
        kc, etac = np.exp(minimize(nll_wb, [np.log(3.5), np.log(3600.0)], method="Nelder-Mead").x)
        sf_fn = lambda u: np.exp(-((np.maximum(u, 0.0) / etac) ** kc))
        meta.update(k=float(kc), eta=float(etac))
    elif mode == "gamma_surv":
        def nll_gm(p):
            a, sc = np.exp(p[0]), np.exp(p[1])
            return -float(np.sum(stats.gamma.logpdf(ev_u, a, scale=sc)) + np.sum(stats.gamma.logsf(ce_u, a, scale=sc)))
        ag, scg = np.exp(minimize(nll_gm, [np.log(10.0), np.log(350.0)], method="Nelder-Mead").x)
        sf_fn = lambda u: stats.gamma.sf(u, ag, scale=scg)
        meta.update(a=float(ag), scale=float(scg))
    elif mode == "lognormal_surv":
        def nll_ln(p):
            mu, sig = p[0], np.exp(p[1])
            return -float(np.sum(stats.lognorm.logpdf(ev_u, s=sig, scale=np.exp(mu)))
                          + np.sum(stats.lognorm.logsf(ce_u, s=sig, scale=np.exp(mu))))
        res = minimize(nll_ln, [np.log(3500.0), np.log(0.30)], method="Nelder-Mead")
        muln, sigln = float(res.x[0]), float(np.exp(res.x[1]))
        sf_fn = lambda u: stats.lognorm.sf(u, s=sigln, scale=np.exp(muln))
        meta.update(mu=muln, sig=sigln)
    elif mode == "loglogistic_surv":
        def nll_ll(p):
            beta, alpha = np.exp(p[0]), np.exp(p[1])
            z1 = (ev_u / alpha) ** beta
            z0 = (ce_u / alpha) ** beta
            ll1 = np.sum(np.log(beta / alpha) + (beta - 1.0) * np.log(ev_u / alpha) - 2.0 * np.log1p(z1))
            ll0 = np.sum(-np.log1p(z0))
            return -float(ll1 + ll0)
        bl, al = np.exp(minimize(nll_ll, [np.log(4.0), np.log(3400.0)], method="Nelder-Mead").x)
        sf_fn = lambda u: 1.0 / (1.0 + (np.maximum(u, 0.0) / al) ** bl)
        meta.update(beta=float(bl), alpha=float(al))
    elif mode in ("kaplan_meier", "nelson_aalen"):
        all_t = np.concatenate([ev_u, ce_u])
        all_e = np.concatenate([np.ones(len(ev_u)), np.zeros(len(ce_u))])
        order = np.argsort(all_t)
        all_t, all_e = all_t[order], all_e[order]
        ts, ss = [0.0], [1.0]
        n_risk, s_cur, h_cur, idx = len(all_t), 1.0, 0.0, 0
        while idx < len(all_t):
            tv = all_t[idx]
            d_cnt = c_cnt = 0
            while idx < len(all_t) and all_t[idx] == tv:
                if all_e[idx] == 1:
                    d_cnt += 1
                else:
                    c_cnt += 1
                idx += 1
            if d_cnt > 0:
                if mode == "kaplan_meier":
                    s_cur *= max(1.0 - d_cnt / n_risk, 1e-6)
                else:
                    h_cur += d_cnt / n_risk
                    s_cur = float(np.exp(-h_cur))
                ts.append(float(tv)); ss.append(float(s_cur))
            n_risk -= (d_cnt + c_cnt)
        ts_a, ss_a = np.array(ts), np.array(ss)
        tail_lam = max(0.0005, float(-np.log(max(ss_a[-1], 1e-5)) / max(ts_a[-1], 1000.0)) * 2.5)
        def sf_fn(u):
            u_a = np.asarray(u, dtype=float)
            pos = np.clip(np.searchsorted(ts_a, u_a, side="right") - 1, 0, len(ss_a) - 1)
            s_v = ss_a[pos]
            return np.where(u_a > ts_a[-1], s_v * np.exp(-tail_lam * (u_a - ts_a[-1])), s_v)
    elif mode == "piecewise_exp":
        knots = np.array([0.0, 1200.0, 2000.0, 2800.0, 3600.0, 4400.0, 12000.0])
        n_bins = len(knots) - 1
        d_b = np.zeros(n_bins); e_b = np.zeros(n_bins)
        for u in ev_u:
            for k in range(n_bins):
                if u > knots[k]:
                    e_b[k] += min(u, knots[k + 1]) - knots[k]
                if knots[k] < u <= knots[k + 1]:
                    d_b[k] += 1.0
        for u in ce_u:
            for k in range(n_bins):
                if u > knots[k]:
                    e_b[k] += min(u, knots[k + 1]) - knots[k]
        h_b = np.array([(d_b[k] + 0.15) / max(e_b[k] + 150.0, 1.0) for k in range(n_bins)])
        h_b[-1] = max(h_b[-1], h_b[-2] * 1.15)
        def sf_fn(u):
            u_a = np.asarray(u, dtype=float)
            ch = np.zeros_like(u_a)
            for k in range(n_bins):
                dur = np.clip(u_a - knots[k], 0.0, knots[k + 1] - knots[k])
                ch += h_b[k] * dur
            return np.exp(-ch)
    else:
        raise ValueError(mode)

    def _fleg(u0, du):
        grid = np.linspace(0.0, float(du), 160)
        s0 = max(float(sf_fn(np.array([float(u0)]))[0]), 1e-9)
        su = sf_fn(float(u0) + grid)
        return float(np.trapezoid(np.minimum(1.0, su / s0), grid) / max(float(du), 1e-9))

    preds, leg_shares = {}, {}
    for c in cells:
        tools_c = [t for t in data["s3_active_fleet"] if t["cell_id"] == c]
        f_tot = sum(_fleg(t["cum_hours"], t["duty_2027"]) for t in tools_c if t["tool_generation"] == "LEGACY_PNEUMATIC")
        f_leg = f_tot / len(tools_c)
        leg_shares[c] = f_leg
        preds[c] = f_leg * cell_r_leg[c] + (1.0 - f_leg) * cell_r_dc[c]
    meta["leg_shares"] = leg_shares
    meta["sf_fn"] = sf_fn
    return preds, meta


def eval_s3_shortcuts(data, asof_year=2026):
    cells = data["cells"]
    if asof_year == 2026:
        ev_u = np.array([r["life_hours"] for r in data["s3_removals"]], dtype=float)
        ce_u = np.array([t["cum_hours"] for t in data["s3_active_fleet"]
                         if t["tool_generation"] == "LEGACY_PNEUMATIC"], dtype=float)
        max_m = 35
    else:
        ev_u = np.array([r["life_hours"] for r in data["s3_removals"] if r["removal_date"] <= END_2025], dtype=float)
        ce_list = [t["u_end2025"] for t in data["s3_active_fleet"]
                   if t["tool_generation"] == "LEGACY_PNEUMATIC" and t["u_end2025"] is not None and t["u_end2025"] > 0]
        for r in data["s3_removals"]:
            if r["u_end2025"] is not None and r["u_end2025"] > 0:
                ce_list.append(r["u_end2025"])
        ce_u = np.array(ce_list, dtype=float)
        max_m = 23

    tm = [r for r in data["s3_tool_monthly"] if r["month"] <= max_m]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in tm) / sum(r["legacy_hours"] for r in tm)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in tm) / sum(r["dc_hours"] for r in tm)
    lam_const = float(len(ev_u) / (np.sum(ev_u) + np.sum(ce_u)))

    def nll_unc(p):
        k, eta = np.exp(p[0]), np.exp(p[1])
        return -float(np.sum(np.log(k) - k * np.log(eta) + (k - 1.0) * np.log(ev_u) - (ev_u / eta) ** k))
    ku, etau = np.exp(minimize(nll_unc, [np.log(3.0), np.log(2500.0)], method="Nelder-Mead").x)
    mean_fail_u = float(np.mean(ev_u))

    out = {k: {} for k in ("direct", "rigorous", "ofs", "over", "cutoff")}
    for c in cells:
        tc = [r for r in tm if r["cell_id"] == c and r["month"] >= max(0, max_m - 11)]
        out["direct"][c] = 1000.0 * sum(r["total_incidents"] for r in tc) / sum(r["total_hours"] for r in tc)
        tools_c = [t for t in data["s3_active_fleet"] if t["cell_id"] == c]
        nt = len(tools_c)
        f_exp = f_unc = f_cut = 0.0
        for t in tools_c:
            if t["tool_generation"] == "LEGACY_PNEUMATIC":
                du, u0 = t["duty_2027"], t["cum_hours"]
                f_exp += (1.0 - np.exp(-lam_const * du)) / (lam_const * du)
                f_unc += _weib_fleg(u0, du, ku, etau)
                f_cut += float(np.clip((mean_fail_u - u0) / du, 0.0, 1.0))
        out["rigorous"][c] = (f_exp / nt) * r_leg + (1.0 - f_exp / nt) * r_dc
        out["ofs"][c] = (f_unc / nt) * r_leg + (1.0 - f_unc / nt) * r_dc
        out["over"][c] = r_dc
        out["cutoff"][c] = (f_cut / nt) * r_leg + (1.0 - f_cut / nt) * r_dc

    return out, dict(lam_const=lam_const, ku=float(ku), etau=float(etau), mean_fail_u=mean_fail_u, r_leg=r_leg, r_dc=r_dc)


# =============================================================================
# NATIVE-UNIT 2026 HELD-OUT FALSIFICATION (F1, F2, F3)
# =============================================================================

def compute_falsification(data):
    cells = data["cells"]
    # F1: Train Step 1 on 2024-2025, evaluate on 2026 cell x prior-5d-load strata
    _, s1_25 = fit_s1_blind(data, "golden", max_month=23)
    s1_sh25 = eval_s1_shortcuts(data, max_month=23)
    tau25, b25 = s1_25["tau"], s1_25["beta"]
    d26 = _flatten_s1(data, max_month=35, min_month=24, tau=tau25)
    r5_26 = np.sum(d26["lags"][:, :5], axis=1)
    med_r5 = float(np.median(r5_26))
    st26 = d26["streak"]

    def _f1_mae(pred_vec):
        errs = []
        for c in cells:
            for hi_grp in (0, 1):
                mk = (d26["cells"] == c) & ((r5_26 > med_r5).astype(int) == hi_grp)
                if np.sum(d26["h"][mk]) < 500.0:
                    continue
                obs_r = 1000.0 * float(np.sum(d26["y"][mk])) / float(np.sum(d26["h"][mk]))
                pr_r = float(np.sum(pred_vec[mk] * d26["h"][mk]) / np.sum(d26["h"][mk]))
                errs.append(abs(pr_r - obs_r))
        return float(np.mean(errs))

    p_g = b25[0] + b25[1] * d26["w"] + b25[2] * (d26["f_pre"] ** 2)
    p_dir = np.array([s1_sh25["direct"][c] for c in d26["cells"]], dtype=float)
    p_rig = s1_sh25["b_stat"][0] + s1_sh25["b_stat"][1] * d26["w"]
    p_ofs = np.array([s1_sh25["st_rates"][min(int(sv), 6)] for sv in st26], dtype=float)
    p_over = np.array([s1_sh25["peak_heavy_r"] if data["s1_plan_2027"][c]["w_target"] > 0.34 else s1_sh25["direct"][c] for c in d26["cells"]], dtype=float)
    p_cut = np.where(st26 >= 4, s1_sh25["r_hi"], s1_sh25["r_lo"])
    f1 = dict(golden=_f1_mae(p_g), direct=_f1_mae(p_dir), rigorous=_f1_mae(p_rig),
              ofs=_f1_mae(p_ofs), over=_f1_mae(p_over), cutoff=_f1_mae(p_cut))

    # F2: Train Step 2 on 2024-2025, forecast 2026 cell QA error rates using Dec-2026 observed active seats
    seats_26 = {c: data["cell_plan_2027"][c]["active_seats_dec_2026"] for c in cells}
    s2_g26, _ = fit_s2_blind(data, "golden", max_month=23, target_seats=seats_26)
    s2_sh26, _ = eval_s2_shortcuts(data, max_month=23, target_seats=seats_26)
    obs26 = data["s2_2026_obs_rate"]
    f2 = {k: float(np.mean([abs((s2_g26 if k == "golden" else s2_sh26[k])[c] - obs26[c]) for c in cells]))
          for k in ("golden", "direct", "rigorous", "ofs", "over", "cutoff")}

    # F3: Train Step 3 survival as of 2025-12-31, evaluate 2026 removal fraction across 4 age quartiles
    _, m3_25 = fit_s3_blind(data, "golden", asof_year=2025)
    _, sh3_25 = eval_s3_shortcuts(data, asof_year=2025)
    fleet25 = []
    for t in data["s3_active_fleet"]:
        if t["tool_generation"] == "LEGACY_PNEUMATIC" and t["u_end2025"] is not None and t["u_end2025"] > 0:
            fleet25.append((t["u_end2025"], t["duty_2026_est"], 0.0))
    for r in data["s3_removals"]:
        if r["u_end2025"] is not None and r["u_end2025"] > 0:
            fleet25.append((r["u_end2025"], r["duty_est"], 1.0))
    u25_a = np.array([x[0] for x in fleet25])
    du26_a = np.array([x[1] for x in fleet25])
    rem26_a = np.array([x[2] for x in fleet25])
    q_edges = np.quantile(u25_a, [0.0, 0.25, 0.50, 0.75, 1.0])
    q_edges[-1] += 1.0

    def _f3_rmse(prob_vec):
        sq = []
        for qi in range(4):
            mk = (u25_a >= q_edges[qi]) & (u25_a < q_edges[qi + 1])
            if np.sum(mk) < 5:
                continue
            sq.append((float(np.mean(prob_vec[mk])) - float(np.mean(rem26_a[mk]))) ** 2)
        return float(np.sqrt(np.mean(sq)))

    sf25 = m3_25["sf_fn"]
    p3_g = 1.0 - np.clip(sf25(u25_a + du26_a) / np.maximum(sf25(u25_a), 1e-9), 0.0, 1.0)
    p3_dir = np.zeros_like(u25_a)
    p3_rig = 1.0 - np.exp(-sh3_25["lam_const"] * du26_a)
    ku25, etau25 = sh3_25["ku"], sh3_25["etau"]
    p3_ofs = 1.0 - np.exp(-(((u25_a + du26_a) / etau25) ** ku25 - (u25_a / etau25) ** ku25))
    p3_over = np.ones_like(u25_a)
    p3_cut = (u25_a + du26_a >= sh3_25["mean_fail_u"]).astype(float)
    f3 = dict(golden=_f3_rmse(p3_g), direct=_f3_rmse(p3_dir), rigorous=_f3_rmse(p3_rig),
              ofs=_f3_rmse(p3_ofs), over=_f3_rmse(p3_over), cutoff=_f3_rmse(p3_cut))

    def comp(k):
        return (f1[k] / max(f1["golden"], 1e-6) + f2[k] / max(f2["golden"], 1e-6) + f3[k] / max(f3["golden"], 1e-6)) / 3.0

    return dict(f1_mae=f1, f2_mae=f2, f3_rmse=f3, composite_ratio={k: comp(k) for k in f1},
                f1_med_r5=round(med_r5, 4), f3_fleet25_n=len(fleet25))


def run_all(target_dir=TARGET_DIR):
    data = load_pack(target_dir)
    cells = data["cells"]

    s1_gold, s1_meta = fit_s1_blind(data, "golden")
    s2_gold, s2_meta = fit_s2_blind(data, "golden")
    s3_gold, s3_meta = fit_s3_blind(data, "golden")
    s1_sh = eval_s1_shortcuts(data)
    s2_sh, s2_q_pool = eval_s2_shortcuts(data)
    s3_sh, s3_sh_meta = eval_s3_shortcuts(data)

    s1_modes = [
        "golden", "init_zero_2027", "nb_mle", "log_poisson", "add_lin_quad", "log_lin_f", "log_lin_f_init0",
        "dlag7_log", "power_free", "dist_lag_7d", "wls", "huber", "lad_l1", "binned_2d", "recent_24m",
    ]
    s2_modes = [
        "golden", "badge_exit_km", "badge_km_35", "badge_km_35_eom", "badge_cont_eom",
        "joint_surv_exit", "joint_surv_eom", "joint_exact_eom", "joint_exact_day_cspline_eom",
        "power_curve", "step_bins", "spline_curve", "huber_curve", "lad_l1_curve",
        "recent_24m", "end_of_month_exit", "badge_km_eom",
    ]
    s3_modes = [
        "golden", "gamma_surv", "lognormal_surv", "loglogistic_surv", "kaplan_meier",
        "nelson_aalen", "piecewise_exp", "eb_cell_rates", "cell_fe_poisson", "recent_36m",
    ]

    s1_vars = {m: (s1_gold if m == "golden" else fit_s1_blind(data, m)[0]) for m in s1_modes}
    s2_vars = {m: (s2_gold if m == "golden" else fit_s2_blind(data, m)[0]) for m in s2_modes}
    s3_vars = {m: (s3_gold if m == "golden" else fit_s3_blind(data, m)[0]) for m in s3_modes}

    def comb(a, b, d):
        return {c: a[c] + b[c] + d[c] for c in cells}

    gold_tot = comb(s1_gold, s2_gold, s3_gold)
    gold_call = tuple(1 if gold_tot[c] >= THRESHOLD_RATE else 0 for c in cells)

    variants = {}
    for m in s1_modes[1:]:
        variants[f"V_S1_{m}"] = dict(s1=s1_vars[m], s2=s2_gold, s3=s3_gold, tot=comb(s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        variants[f"V_S2_{m}"] = dict(s1=s1_gold, s2=s2_vars[m], s3=s3_gold, tot=comb(s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        variants[f"V_S3_{m}"] = dict(s1=s1_gold, s2=s2_gold, s3=s3_vars[m], tot=comb(s1_gold, s2_gold, s3_vars[m]))
    for vname, m1, m2, m3 in [
        ("V_J1_dlag_km_gamma", "dist_lag_7d", "badge_exit_km", "gamma_surv"),
        ("V_J2_huber_power_lnorm", "huber", "power_curve", "lognormal_surv"),
        ("V_J3_lad_lad_km", "lad_l1", "lad_l1_curve", "kaplan_meier"),
        ("V_J4_init0_bkeom_pwe", "init_zero_2027", "badge_km_eom", "piecewise_exp"),
    ]:
        variants[vname] = dict(s1=s1_vars[m1], s2=s2_vars[m2], s3=s3_vars[m3], tot=comb(s1_vars[m1], s2_vars[m2], s3_vars[m3]))

    # Full 15 x 17 x 10 = 2,550 Cartesian stability check
    n_combos = 0
    n_flips = 0
    worst_margin = 999.0
    for m1 in s1_modes:
        for m2 in s2_modes:
            for m3 in s3_modes:
                n_combos += 1
                tot_c = comb(s1_vars[m1], s2_vars[m2], s3_vars[m3])
                call_c = tuple(1 if tot_c[c] >= THRESHOLD_RATE else 0 for c in cells)
                if call_c != gold_call:
                    n_flips += 1
                mm = min(abs(tot_c[c] - THRESHOLD_RATE) for c in cells)
                if mm < worst_margin:
                    worst_margin = mm

    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]
    lattice = {
        "S1": dict(s1=r1, s2=s2_gold, s3=s3_gold, tot=comb(r1, s2_gold, s3_gold)),
        "S2": dict(s1=s1_gold, s2=r2, s3=s3_gold, tot=comb(s1_gold, r2, s3_gold)),
        "S3": dict(s1=s1_gold, s2=s2_gold, s3=r3, tot=comb(s1_gold, s2_gold, r3)),
        "S1+S2": dict(s1=r1, s2=r2, s3=s3_gold, tot=comb(r1, r2, s3_gold)),
        "S1+S3": dict(s1=r1, s2=s2_gold, s3=r3, tot=comb(r1, s2_gold, r3)),
        "S2+S3": dict(s1=s1_gold, s2=r2, s3=r3, tot=comb(s1_gold, r2, r3)),
        "S1+S2+S3": dict(s1=r1, s2=r2, s3=r3, tot=comb(r1, r2, r3)),
    }

    def blend(a, b, w):
        return {c: w * a[c] + (1.0 - w) * b[c] for c in cells}

    h1, h2, h3 = blend(s1_gold, r1, 0.20), blend(s2_gold, r2, 0.20), blend(s3_gold, r3, 0.20)
    routes = {
        "direct": dict(s1=d1, s2=d2, s3=d3, tot=comb(d1, d2, d3)),
        "rigorous": dict(s1=r1, s2=r2, s3=r3, tot=comb(r1, r2, r3)),
        "cutoff": dict(s1=s1_sh["cutoff"], s2=s2_sh["cutoff"], s3=s3_sh["cutoff"],
                       tot=comb(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])),
        "generous": dict(s1=s1_sh["over"], s2=s2_sh["over"], s3=s3_sh["over"],
                         tot=comb(s1_sh["over"], s2_sh["over"], s3_sh["over"])),
        "hedge": dict(s1=h1, s2=h2, s3=h3, tot=comb(h1, h2, h3)),
        "ofs_S1": dict(s1=s1_sh["ofs"], s2=s2_gold, s3=s3_gold, tot=comb(s1_sh["ofs"], s2_gold, s3_gold)),
        "ofs_S2": dict(s1=s1_gold, s2=s2_sh["ofs"], s3=s3_gold, tot=comb(s1_gold, s2_sh["ofs"], s3_gold)),
        "ofs_S3": dict(s1=s1_gold, s2=s2_gold, s3=s3_sh["ofs"], tot=comb(s1_gold, s2_gold, s3_sh["ofs"])),
        "over_S1": dict(s1=s1_sh["over"], s2=s2_gold, s3=s3_gold, tot=comb(s1_sh["over"], s2_gold, s3_gold)),
        "over_S2": dict(s1=s1_gold, s2=s2_sh["over"], s3=s3_gold, tot=comb(s1_gold, s2_sh["over"], s3_gold)),
        "over_S3": dict(s1=s1_gold, s2=s2_gold, s3=s3_sh["over"], tot=comb(s1_gold, s2_gold, s3_sh["over"])),
    }

    fal = compute_falsification(data)
    return dict(
        data=data, s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold, gold_tot=gold_tot,
        s1_meta=s1_meta, s2_meta=s2_meta, s2_q_pool=s2_q_pool, s3_meta=s3_meta, s3_sh_meta=s3_sh_meta,
        variants=variants, lattice=lattice, routes=routes, falsification=fal,
        cartesian=dict(n_combos=n_combos, n_flips=n_flips, worst_margin=round(worst_margin, 3)),
    )


if __name__ == "__main__":
    out = run_all()
    print(f"Blind analysis OK: {len(out['variants'])} variants, Cartesian {out['cartesian']['n_flips']}/{out['cartesian']['n_combos']} flips.")
    for c in out["data"]["cells"]:
        print(f"  {c}: S1={out['s1_gold'][c]:.2f} S2={out['s2_gold'][c]:.2f} S3={out['s3_gold'][c]:.2f} Tot={out['gold_tot'][c]:.2f}")
