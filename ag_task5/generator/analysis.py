#!/usr/bin/env python3
"""Independent blind analytical engine for ag_task5 v2 (Lindholmen Precision Assembly AB).

Reads STRICTLY from ag_task5/target/ (ZERO imports from core.py!) to:
  1. Conform all 15 usable operational files (crosswalk LPA-C1..C7, deduplicate MES & badge
     logs on order_id/shift_id, filter capital_ergonomics_plan_2027.xlsx to APPROVED_2027).
  2. Independently fit Step 1 (MSD overhead torque), Step 2 (survivor-cohort attrition &
     cumulative-shift learning curve), and Step 3 (interlock x PLC retrofit commissioning slippage).
  3. Run the 31-variant blind battery, full 1,000-combination Cartesian stability check (10x10x10),
     6 +/-10% perturbations, all shortcuts/run routes/lattice entries, and native-unit 2026
     held-out falsification checks F1-F3.
"""
import csv
import datetime as dt
import os
import numpy as np
import openpyxl
from scipy.optimize import linprog, minimize
from scipy.special import gammaln

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

THRESHOLD_RATE = 20.00
DAYS_PER_MO = 30.4375


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _ym_to_m(date_str):
    y = int(date_str[:4])
    mo = int(date_str[5:7])
    return (y - 2024) * 12 + (mo - 1)


def _l1_linprog(X, y, w=None, nonneg=False):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    wt = np.ones(n) if w is None else np.asarray(w, dtype=float)
    wt = wt / np.mean(wt)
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


def load_pack(target_dir=TARGET_DIR):
    """Load and conform all 15 usable files strictly from target_dir."""
    # 1. Crosswalk
    cw_rows = _read_csv(os.path.join(target_dir, "cell_code_crosswalk.csv"))
    cw = {r["legacy_cell_code"]: r["canonical_cell_code"] for r in cw_rows}
    cells = [r["canonical_cell_code"] for r in cw_rows]
    cell_names = {r["canonical_cell_code"]: r["cell_name"] for r in cw_rows}

    def canon(cid):
        return cw.get(cid, cid)

    # 2. SKU engineering specs
    sku_map = {}
    for r in _read_csv(os.path.join(target_dir, "part_sku_engineering_specs.csv")):
        sku_map[r["part_sku"]] = dict(
            part_sku=r["part_sku"],
            product_family=r["product_family"],
            part_mass_kg=float(r["part_mass_kg"]),
            mount_height_cm=float(r["mount_height_cm"]),
            reach_depth_cm=float(r["reach_depth_cm"]),
            units_per_hour=float(r["nominal_units_per_hour"]),
            fastener_count=int(r["fastener_count"]),
        )

    # 3. Operator anthropometry roster
    op_map = {}
    for r in _read_csv(os.path.join(target_dir, "operator_anthropometry_roster_2026.csv")):
        op_map[r["operator_id"]] = dict(
            operator_id=r["operator_id"],
            hire_year=int(r["hire_year"]),
            stature_cm=float(r["stature_cm"]),
            shoulder_height_cm=float(r["shoulder_height_cm"]),
            elbow_height_cm=float(r["elbow_height_cm"]),
            functional_reach_cm=float(r["functional_reach_cm"]),
            handedness=r["handedness"],
        )

    # 4. 2027 Production schedule, fixtures, work allocations
    wb1 = openpyxl.load_workbook(os.path.join(target_dir, "production_schedule_and_staffing_2027.xlsx"), data_only=True)
    cell_plan_2027 = {}
    for row in wb1["2027_Cell_Plan"].iter_rows(min_row=2, values_only=True):
        if row[0]:
            cell_plan_2027[str(row[0])] = dict(
                cell_name=str(row[1]),
                planned_hours_2027=float(row[2]),
                planned_seats_2027=int(row[3]),
                active_seats_dec_2026=int(row[4]),
            )
    fixtures_2027 = {}
    for row in wb1["2027_Cell_Fixtures"].iter_rows(min_row=2, values_only=True):
        if row[0]:
            fixtures_2027[str(row[0])] = float(row[2])

    s1_plan_2027 = []
    for row in wb1["2027_Work_Allocations"].iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        c, oid, sku, hrs, units = str(row[0]), str(row[1]), str(row[2]), float(row[3]), int(row[4])
        sk = sku_map[sku]
        op = op_map[oid]
        eff_mh = sk["mount_height_cm"] + fixtures_2027[c]
        ovh = max(0.0, eff_mh - op["shoulder_height_cm"])
        uph = units / max(hrs, 1e-6)
        ml = sk["part_mass_kg"] * uph / 20.0
        ot = ((ovh / 10.0) ** 2) * (sk["part_mass_kg"] * (sk["reach_depth_cm"] / 35.0)) * (uph / 4.0)
        s1_plan_2027.append(dict(
            cell_id=c, operator_id=oid, part_sku=sku, hours=hrs, units=units,
            mass_load=ml, ovh_torque=ot, ovh=ovh, eff_mh=eff_mh,
            shoulder=op["shoulder_height_cm"], mass=sk["part_mass_kg"],
            raw_mh=sk["mount_height_cm"], reach=sk["reach_depth_cm"],
        ))

    # 5. MES work orders (deduplicate on order_id, aggregate to (month, cell, op, sku))
    mes_raw = _read_csv(os.path.join(target_dir, "mes_work_order_executions_2024_2026.csv"))
    seen_wo = set()
    mes_clean = []
    for r in mes_raw:
        oid_k = r["order_id"]
        if oid_k in seen_wo:
            continue
        seen_wo.add(oid_k)
        mes_clean.append(r)
    mes_dups = len(mes_raw) - len(mes_clean)

    # Aggregate MES by (month, cell_id, operator_id, part_sku) AND by daily (work_date, cell_id, operator_id)
    mes_agg = {}
    day_agg = {}
    s1_order_day = []
    for r in mes_clean:
        d_str = r["work_date"]
        m = _ym_to_m(d_str)
        c = canon(r["cell_id"])
        oid = r["operator_id"]
        sku = r["part_sku"]
        hrs = float(r["order_hours"])
        units = int(r["units_assembled"])
        g = mes_agg.setdefault((m, c, oid, sku), [0.0, 0])
        g[0] += hrs
        g[1] += units

        sk = sku_map[sku]
        op = op_map[oid]
        eff_mh = sk["mount_height_cm"]
        ovh = max(0.0, eff_mh - op["shoulder_height_cm"])
        uph = units / max(hrs, 1e-6)
        ml = sk["part_mass_kg"] * uph / 20.0
        ot = ((ovh / 10.0) ** 2) * (sk["part_mass_kg"] * (sk["reach_depth_cm"] / 35.0)) * (uph / 4.0)
        dk = (d_str, c, oid)
        dr = day_agg.setdefault(dk, dict(
            work_date=d_str, month=m, cell_id=c, operator_id=oid,
            hours=0.0, w_ml=0.0, w_ot=0.0,
        ))
        dr["hours"] += hrs
        dr["w_ml"] += hrs * ml
        dr["w_ot"] += hrs * ot
        s1_order_day.append(dict(
            day_key=dk, month=m, cell_id=c, operator_id=oid, hours=hrs,
            mass=sk["part_mass_kg"], ovh=ovh, reach=sk["reach_depth_cm"], uph=uph,
            mass_load=ml, ovh_torque=ot,
        ))

    # EHS MSD incidents per (month, cell_id, operator_id) AND per (incident_date, cell_id, operator_id)
    ehs_raw = _read_csv(os.path.join(target_dir, "ehs_ergonomic_incident_log_2024_2026.csv"))
    ehs_cnt = {}
    ehs_day_cnt = {}
    for r in ehs_raw:
        c = canon(r["cell_id"])
        oid = r["operator_id"]
        d_str = r["incident_date"]
        km = (_ym_to_m(d_str), c, oid)
        ehs_cnt[km] = ehs_cnt.get(km, 0) + 1
        kd = (d_str, c, oid)
        ehs_day_cnt[kd] = ehs_day_cnt.get(kd, 0) + 1

    s1_op_day = []
    for dk, dr in day_agg.items():
        dr["ml_bar"] = dr["w_ml"] / dr["hours"]
        dr["ot_bar"] = dr["w_ot"] / dr["hours"]
        dr["incidents"] = ehs_day_cnt.get(dk, 0)
        s1_op_day.append(dr)

    s1_hist_rows = []
    om_agg = {}
    for (m, c, oid, sku), (hrs, units) in mes_agg.items():
        sk = sku_map[sku]
        op = op_map[oid]
        eff_mh = sk["mount_height_cm"]  # baseline 2024-2026 fixture offset = 0.0 cm
        ovh = max(0.0, eff_mh - op["shoulder_height_cm"])
        uph = units / max(hrs, 1e-6)
        ml = sk["part_mass_kg"] * uph / 20.0
        ot = ((ovh / 10.0) ** 2) * (sk["part_mass_kg"] * (sk["reach_depth_cm"] / 35.0)) * (uph / 4.0)
        s1_hist_rows.append(dict(
            month=m, cell_id=c, operator_id=oid, part_sku=sku, hours=hrs, units=units,
            mass_load=ml, ovh_torque=ot, ovh=ovh, eff_mh=eff_mh,
            shoulder=op["shoulder_height_cm"], mass=sk["part_mass_kg"],
            raw_mh=sk["mount_height_cm"], reach=sk["reach_depth_cm"],
        ))
        rec = om_agg.setdefault((m, c, oid), dict(
            month=m, cell_id=c, operator_id=oid,
            hours=0.0, w_ml=0.0, w_ot=0.0, w_hi142=0.0, shoulder=op["shoulder_height_cm"],
        ))
        rec["hours"] += hrs
        rec["w_ml"] += hrs * ml
        rec["w_ot"] += hrs * ot
        rec["w_hi142"] += hrs * (1.0 if eff_mh > 142.0 else 0.0)

    s1_op_month = []
    for k, rec in om_agg.items():
        rec["ml_bar"] = rec["w_ml"] / rec["hours"]
        rec["ot_bar"] = rec["w_ot"] / rec["hours"]
        rec["incidents"] = ehs_cnt.get(k, 0)
        s1_op_month.append(rec)

    # 6. Training qualification register + Badge shifts + QA defects
    cert_raw = _read_csv(os.path.join(target_dir, "training_qualification_register_2026.csv"))
    s2_certs = []
    cert_month_by_op = {}
    for r in cert_raw:
        cm = _ym_to_m(r["cert_issue_date"])
        oid = r["operator_id"]
        c = canon(r["cell_id"])
        cert_month_by_op[oid] = cm
        s2_certs.append(dict(operator_id=oid, cell_id=c, cert_month=cm))

    shift_raw = _read_csv(os.path.join(target_dir, "badge_shift_attendance_log_2024_2026.csv"))
    seen_sh = set()
    shift_clean = []
    for r in shift_raw:
        sid = r["shift_id"]
        if sid in seen_sh:
            continue
        seen_sh.add(sid)
        shift_clean.append(r)
    badge_dups = len(shift_raw) - len(shift_clean)

    qa_raw = _read_csv(os.path.join(target_dir, "qa_assembly_defect_log_2024_2026.csv"))
    qa_cnt = {}
    for r in qa_raw:
        k = (_ym_to_m(r["defect_date"]), canon(r["cell_id"]), r["operator_id"])
        qa_cnt[k] = qa_cnt.get(k, 0) + 1

    sh_agg = {}
    for r in shift_clean:
        m = _ym_to_m(r["shift_date"])
        c = canon(r["cell_id"])
        oid = r["operator_id"]
        g = sh_agg.setdefault((m, c, oid), [0, 0.0])
        g[0] += 1
        g[1] += float(r["shift_hours"])

    s2_monthly = []
    for (m, c, oid), (n_sh, hrs) in sh_agg.items():
        s2_monthly.append(dict(
            month=m, cell_id=c, operator_id=oid,
            cert_month=cert_month_by_op[oid],
            shifts_worked=n_sh, hours=hrs,
            defects=qa_cnt.get((m, c, oid), 0),
        ))

    # Observed 2026 seats per cell (max monthly active ops in 2026, or Dec-2026 active count)
    s2_seats_2026 = {c: len([r for r in s2_monthly if r["cell_id"] == c and r["month"] == 35]) for c in cells}
    s2_seats_2027 = {c: cell_plan_2027[c]["planned_seats_2027"] for c in cells}
    s2_2026_obs_rate = {}
    for c in cells:
        cr = [r for r in s2_monthly if r["cell_id"] == c and 24 <= r["month"] <= 35]
        s2_2026_obs_rate[c] = 1000.0 * sum(r["defects"] for r in cr) / sum(r["hours"] for r in cr)

    # 7. Tooling retrofits + exposure + vibration incidents + 2027 capital ergonomics plan
    ret_raw = _read_csv(os.path.join(target_dir, "past_tooling_retrofit_log_2022_2026.csv"))
    s3_retrofits = []
    for r in ret_raw:
        p_d = dt.date.fromisoformat(r["planned_commission_date"])
        a_d = dt.date.fromisoformat(r["handover_date"])
        s3_retrofits.append(dict(
            project_id=r["project_id"],
            facility_wing=r["facility_wing"],
            work_type=r["work_type"],
            interlock=1 if r["electrical_interlock_required"].strip().upper() == "YES" else 0,
            plc_steps=int(r["plc_revalidation_steps"]),
            vendor_tier=r["vendor_tier"],
            capex_ksek=float(r["capex_ksek"]),
            actual_year=a_d.year,
            slip_mo=(a_d - p_d).days / DAYS_PER_MO,
        ))

    exp_raw = _read_csv(os.path.join(target_dir, "cell_tooling_exposure_2024_2026.csv"))
    vib_raw = _read_csv(os.path.join(target_dir, "tool_vibration_incident_log_2024_2026.csv"))
    vib_cnt = {}
    for r in vib_raw:
        k = (_ym_to_m(r["event_date"]), canon(r["cell_id"]), r["tool_generation"])
        vib_cnt[k] = vib_cnt.get(k, 0) + 1

    s3_tool_monthly = []
    for r in exp_raw:
        m = _ym_to_m(r["year_month"] + "-01")
        c = canon(r["cell_id"])
        lh = float(r["legacy_pneumatic_hours"])
        dh = float(r["dc_nutrunner_hours"])
        li = vib_cnt.get((m, c, "LEGACY_PNEUMATIC"), 0)
        di = vib_cnt.get((m, c, "DC_NUTRUNNER"), 0)
        s3_tool_monthly.append(dict(
            month=m, cell_id=c, legacy_hours=lh, dc_hours=dh,
            legacy_incidents=li, dc_incidents=di,
        ))

    wb2 = openpyxl.load_workbook(os.path.join(target_dir, "capital_ergonomics_plan_2027.xlsx"), data_only=True)
    s3_plan_2027 = {}
    drafts_dropped = 0
    for row in wb2["2027_Tooling_Projects"].iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        status = str(row[2]).strip()
        if status != "APPROVED_2027":
            drafts_dropped += 1
            continue
        c = str(row[1]).strip()
        wt = str(row[3]).strip()
        p_d = dt.date.fromisoformat(str(row[7])[:10])
        p_doy = (p_d - dt.date(2027, 1, 1)).days + 1
        s3_plan_2027[c] = dict(
            project_id=str(row[0]),
            work_type=wt,
            interlock=1 if str(row[4]).strip().upper() == "YES" else 0,
            plc_steps=int(row[5]),
            vendor_tier=str(row[6]),
            planned_date=p_d.isoformat(),
            planned_doy=p_doy,
            baseline_legacy_share=float(row[8]),
            post_legacy_share=float(row[9]),
            capex_ksek=float(row[10]),
        )

    tot_tool_hrs = sum(r["legacy_hours"] + r["dc_hours"] for r in s3_tool_monthly)
    tot_badge_hrs = sum(r["hours"] for r in s2_monthly)
    controls = dict(
        cells_count=len(cells),
        sku_count=len(sku_map),
        operator_count=len(op_map),
        mes_active_operators=len(set(r["operator_id"] for r in s1_op_month)),
        oot_med_shoulder_cm=float(np.median([o["shoulder_height_cm"] for o in op_map.values()])),
        tooling_duty_ratio=float(tot_tool_hrs / max(tot_badge_hrs, 1e-9)),
        cert_count=len(s2_certs),
        mes_raw_rows=len(mes_raw),
        mes_clean_rows=len(mes_clean),
        mes_dups_dropped=mes_dups,
        ehs_incident_rows=len(ehs_raw),
        badge_raw_rows=len(shift_raw),
        badge_clean_rows=len(shift_clean),
        badge_dups_dropped=badge_dups,
        qa_defect_rows=len(qa_raw),
        retrofit_rows=len(s3_retrofits),
        tool_exposure_rows=len(s3_tool_monthly),
        vib_incident_rows=len(vib_raw),
        draft_projects_dropped=drafts_dropped,
        total_planned_hours_2027=sum(cell_plan_2027[c]["planned_hours_2027"] for c in cells),
    )

    return dict(
        cells=cells,
        cell_names=cell_names,
        sku_map=sku_map,
        op_map=op_map,
        cell_plan_2027=cell_plan_2027,
        fixtures_2027=fixtures_2027,
        s1_plan_2027=s1_plan_2027,
        s1_hist_rows=s1_hist_rows,
        s1_op_month=s1_op_month,
        s1_op_day=s1_op_day,
        s1_order_day=s1_order_day,
        s2_certs=s2_certs,
        s2_monthly=s2_monthly,
        s2_seats_2026=s2_seats_2026,
        s2_seats_2027=s2_seats_2027,
        s2_2026_obs_rate=s2_2026_obs_rate,
        s3_retrofits=s3_retrofits,
        s3_tool_monthly=s3_tool_monthly,
        s3_plan_2027=s3_plan_2027,
        controls=controls,
    )


# =============================================================================
# STEP 1 BLIND ESTIMATORS
# =============================================================================

def fit_s1(data, mode="golden", max_month=35, target_rows=None):
    cells = data["cells"]
    rows = [r for r in data["s1_op_month"] if r["month"] <= max_month]
    if mode == "recent_24m":
        rows = [r for r in rows if r["month"] >= max(0, max_month - 23)]
    h = np.array([r["hours"] for r in rows], dtype=float)
    ml = np.array([r["ml_bar"] for r in rows], dtype=float)
    ot = np.array([r["ot_bar"] for r in rows], dtype=float)
    y = np.array([r["incidents"] for r in rows], dtype=float)
    eval_rows = data["s1_plan_2027"] if target_rows is None else target_rows
    meta = {}

    if mode in ("golden", "recent_24m"):
        def nll(b):
            lam = np.maximum((h / 1000.0) * (b[0] + b[1] * ml + b[2] * ot), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        b = minimize(nll, [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B").x
        meta["beta"] = [float(b[0]), float(b[1]), float(b[2])]
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode == "nb_mle":
        def nll(theta):
            b0, bm, bt, log_a = theta
            a = np.exp(log_a)
            mu = np.maximum((h / 1000.0) * (b0 + bm * ml + bt * ot), 1e-9)
            r_nb = 1.0 / a
            ll = (gammaln(y + r_nb) - gammaln(r_nb) - gammaln(y + 1.0)
                  + r_nb * np.log(r_nb / (r_nb + mu)) + y * np.log(mu / (r_nb + mu)))
            return float(-np.sum(ll))
        b = minimize(nll, [2.5, 0.8, 0.2, np.log(0.05)],
                     bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0), (-8.0, 2.0)], method="L-BFGS-B").x[:3]
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode in ("wls", "huber", "lad_l1"):
        sh_q = np.quantile([r["shoulder"] for r in rows], [0.25, 0.50, 0.75])
        oq = {}
        for r in rows:
            sq = int(np.searchsorted(sh_q, r["shoulder"]))
            g = oq.setdefault((r["cell_id"], sq, r["month"] // 3), [0.0, 0.0, 0.0, 0.0])
            g[0] += r["hours"]
            g[1] += r["hours"] * r["ml_bar"]
            g[2] += r["hours"] * r["ot_bar"]
            g[3] += r["incidents"]
        vals = list(oq.values())
        hq = np.array([v[0] for v in vals])
        Xq = np.column_stack([np.ones(len(vals)), [v[1] / v[0] for v in vals], [v[2] / v[0] for v in vals]])
        yq = np.array([1000.0 * v[3] / v[0] for v in vals])
        if mode == "wls":
            sw = np.sqrt(hq)
            b, *_ = np.linalg.lstsq(Xq * sw[:, None], yq * sw, rcond=None)
            b = np.maximum(b, 0.0)
        elif mode == "huber":
            b = _huber_irls(Xq, yq, w=hq, nonneg=True)
        else:
            b = _l1_linprog(Xq, yq, w=hq, nonneg=True)
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode == "power_free":
        by_om = {}
        for r in data["s1_hist_rows"]:
            if r["month"] <= max_month:
                by_om.setdefault((r["month"], r["cell_id"], r["operator_id"]), []).append(r)
        sk_lists = [by_om[(r["month"], r["cell_id"], r["operator_id"])] for r in rows]
        def _ot_p(p_exp):
            arr = np.zeros(len(rows))
            for i, lst in enumerate(sk_lists):
                th = sum(x["hours"] for x in lst)
                val = 0.0
                for x in lst:
                    uph = x["units"] / max(x["hours"], 1e-6)
                    val += x["hours"] * ((x["ovh"] / 10.0) ** p_exp) * (x["mass"] * x["reach"] / 35.0) * (uph / 4.0)
                arr[i] = val / th
            return arr
        best = (1e18, None)
        for p_try in [1.7, 1.85, 2.0, 2.15, 2.3]:
            otp = _ot_p(p_try)
            def nll_p(b):
                lam = np.maximum((h / 1000.0) * (b[0] + b[1] * ml + b[2] * otp), 1e-9)
                return float(np.sum(lam - y * np.log(lam)))
            res = minimize(nll_p, [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B")
            if res.fun < best[0]:
                best = (res.fun, (res.x, p_try))
        b, p_hat = best[1]
        def pred_fn(r):
            uph = r["units"] / max(r["hours"], 1e-6)
            ot_v = ((r["ovh"] / 10.0) ** p_hat) * (r["mass"] * r["reach"] / 35.0) * (uph / 4.0)
            return b[0] + b[1] * r["mass_load"] + b[2] * ot_v

    elif mode == "binned_lookup":
        edges = [0.0, 1.0, 15.0, 35.0, 65.0, 105.0, 999.0]
        nb = len(edges) - 1
        by_om = {}
        for r in data["s1_hist_rows"]:
            if r["month"] <= max_month:
                by_om.setdefault((r["month"], r["cell_id"], r["operator_id"]), []).append(r)
        B = np.zeros((len(rows), nb + 1))
        for i, r in enumerate(rows):
            lst = by_om[(r["month"], r["cell_id"], r["operator_id"])]
            th = sum(x["hours"] for x in lst)
            for x in lst:
                b_i = min(nb - 1, int(np.searchsorted(edges[1:], x["ovh_torque"], side="right")))
                B[i, b_i] += x["hours"] / th
            B[i, nb] = r["ml_bar"]
        def nll_b(coef):
            lam = np.maximum((h / 1000.0) * (B @ coef), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        coef = minimize(nll_b, [3.0, 4.0, 8.0, 13.0, 20.0, 26.0, 0.8],
                        bounds=[(0.1, 80.0)] * nb + [(0.0, 10.0)], method="L-BFGS-B").x
        def pred_fn(r):
            b_i = min(nb - 1, int(np.searchsorted(edges[1:], r["ovh_torque"], side="right")))
            return float(coef[b_i] + coef[nb] * r["mass_load"])

    elif mode == "daily_id_poisson":
        drows = [r for r in data["s1_op_day"] if r["month"] <= max_month]
        hd = np.array([r["hours"] for r in drows], dtype=float) / 1000.0
        mld = np.array([r["ml_bar"] for r in drows], dtype=float)
        otd = np.array([r["ot_bar"] for r in drows], dtype=float)
        yd = np.array([r["incidents"] for r in drows], dtype=float)
        Xd = np.column_stack([np.ones_like(hd), mld, otd])
        def nll_jac_d(b):
            rate = np.maximum(Xd @ b, 1e-9)
            lam = hd * rate
            val = float(np.sum(lam - yd * np.log(lam)))
            grad = Xd.T @ (hd - yd / rate)
            return val, grad
        b = minimize(nll_jac_d, [2.5, 0.8, 0.2], jac=True,
                     bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B").x
        meta["beta"] = [float(b[0]), float(b[1]), float(b[2])]
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode == "daily_log_poisson":
        drows = [r for r in data["s1_op_day"] if r["month"] <= max_month]
        day_idx_map = {(r["work_date"], r["cell_id"], r["operator_id"]): i for i, r in enumerate(drows)}
        yd = np.array([r["incidents"] for r in drows], dtype=float)
        n_days = len(drows)
        orows = [o for o in data["s1_order_day"] if o["month"] <= max_month]
        d_idx = np.array([day_idx_map[o["day_key"]] for o in orows], dtype=np.int64)
        ho = np.array([o["hours"] for o in orows], dtype=float) / 1000.0
        ms = np.array([o["mass"] for o in orows], dtype=float) / 10.0
        ov = np.array([o["ovh"] for o in orows], dtype=float) / 10.0
        Xo = np.column_stack([np.ones_like(ho), ms, ov, ov * ov, ov * ms])
        def nll_jac_l(b):
            eta = np.clip(Xo @ b, -10.0, 10.0)
            w_o = ho * np.exp(eta)
            lam = np.maximum(np.bincount(d_idx, weights=w_o, minlength=n_days), 1e-12)
            val = float(np.sum(lam - yd * np.log(lam)))
            ratio = 1.0 - yd / lam
            grad = Xo.T @ (w_o * ratio[d_idx])
            return val, grad
        b = minimize(nll_jac_l, [1.3, 0.2, 0.1, 0.05, 0.2], jac=True, method="L-BFGS-B").x
        meta["beta_log"] = [float(x) for x in b]
        def pred_fn(r):
            m_s = r["mass"] / 10.0
            o_s = r["ovh"] / 10.0
            return float(np.exp(b[0] + b[1] * m_s + b[2] * o_s + b[3] * o_s * o_s + b[4] * o_s * m_s))

    elif mode == "prop_order_log_poisson":
        drows = [r for r in data["s1_op_day"] if r["month"] <= max_month]
        day_info = {(r["work_date"], r["cell_id"], r["operator_id"]): (r["hours"], r["incidents"]) for r in drows}
        orows = [o for o in data["s1_order_day"] if o["month"] <= max_month]
        ho = np.array([o["hours"] for o in orows], dtype=float) / 1000.0
        yo = np.array([day_info[o["day_key"]][1] * (o["hours"] / max(day_info[o["day_key"]][0], 1e-9)) for o in orows], dtype=float)
        ms = np.array([o["mass"] for o in orows], dtype=float) / 10.0
        ov = np.array([o["ovh"] for o in orows], dtype=float) / 10.0
        rc = np.array([o["reach"] for o in orows], dtype=float) / 35.0
        up = np.array([o["uph"] for o in orows], dtype=float) / 4.0
        Xo = np.column_stack([np.ones_like(ho), ms, ov, ov * ov, ov * ms, ov * ov * ms, rc, up])
        def nll_jac_po(b):
            eta = np.clip(Xo @ b, -10.0, 10.0)
            lam = ho * np.exp(eta)
            val = float(np.sum(lam - yo * np.log(np.maximum(lam, 1e-12))))
            grad = Xo.T @ (lam - yo)
            return val, grad
        b = minimize(nll_jac_po, [1.2, 0.2, 0.1, 0.05, 0.1, 0.0, 0.0, 0.0], jac=True, method="L-BFGS-B").x
        def pred_fn(r):
            m_s = r["mass"] / 10.0
            o_s = r["ovh"] / 10.0
            r_s = r["reach"] / 35.0
            u_s = (r["units"] / max(r["hours"], 1e-6)) / 4.0
            return float(np.exp(b[0] + b[1] * m_s + b[2] * o_s + b[3] * o_s * o_s + b[4] * o_s * m_s + b[5] * o_s * o_s * m_s + b[6] * r_s + b[7] * u_s))

    elif mode == "single_sku_min_log":
        drows = [r for r in data["s1_op_day"] if r["month"] <= max_month]
        day_inc = {(r["work_date"], r["cell_id"], r["operator_id"]): r["incidents"] for r in drows}
        cnt = {}
        by_d = {}
        for o in data["s1_order_day"]:
            if o["month"] <= max_month:
                k = o["day_key"]
                cnt[k] = cnt.get(k, 0) + 1
                by_d[k] = o
        orows = [by_d[k] for k, v in cnt.items() if v == 1]
        ho = np.array([o["hours"] for o in orows], dtype=float) / 1000.0
        yo = np.array([day_inc[o["day_key"]] for o in orows], dtype=float)
        ms = np.array([o["mass"] for o in orows], dtype=float) / 10.0
        ov = np.array([o["ovh"] for o in orows], dtype=float) / 10.0
        Xo = np.column_stack([np.ones_like(ho), ms, ov, ov * ov])
        def nll_jac_sm(b):
            eta = np.clip(Xo @ b, -10.0, 10.0)
            lam = ho * np.exp(eta)
            val = float(np.sum(lam - yo * np.log(np.maximum(lam, 1e-12))))
            grad = Xo.T @ (lam - yo)
            return val, grad
        b = minimize(nll_jac_sm, [1.2, 0.2, 0.1, 0.05], jac=True, method="L-BFGS-B").x
        def pred_fn(r):
            m_s = r["mass"] / 10.0
            o_s = r["ovh"] / 10.0
            return float(np.exp(b[0] + b[1] * m_s + b[2] * o_s + b[3] * o_s * o_s))
    else:
        raise ValueError(mode)

    out = {}
    for c in cells:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        out[c] = 1000.0 * sum(pred_fn(r) * r["hours"] / 1000.0 for r in cr) / max(th, 1e-9)
    return out, meta


def eval_s1_shortcuts(data, max_month=35, target_rows=None):
    cells = data["cells"]
    rows = [r for r in data["s1_op_month"] if r["month"] <= max_month]
    eval_rows = data["s1_plan_2027"] if target_rows is None else target_rows
    h = np.array([r["hours"] for r in rows], dtype=float)
    ml = np.array([r["ml_bar"] for r in rows], dtype=float)
    y = np.array([r["incidents"] for r in rows], dtype=float)

    lo_m = max(0, max_month - 11)
    direct = {}
    for c in cells:
        cr = [r for r in rows if r["cell_id"] == c and r["month"] >= lo_m]
        direct[c] = 1000.0 * sum(r["incidents"] for r in cr) / sum(r["hours"] for r in cr)

    bm = minimize(lambda b: float(np.sum(np.maximum((h / 1000.0) * (b[0] + b[1] * ml), 1e-9) - y * np.log(np.maximum((h / 1000.0) * (b[0] + b[1] * ml), 1e-9)))),
                  [3.0, 2.0], bounds=[(0.1, 30.0), (0.0, 20.0)], method="L-BFGS-B").x
    rigorous = {}
    for c in cells:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        rigorous[c] = 1000.0 * sum((bm[0] + bm[1] * r["mass_load"]) * r["hours"] / 1000.0 for r in cr) / th

    cm_agg = {}
    for r in data["s1_hist_rows"]:
        if r["month"] <= max_month:
            k = (r["cell_id"], r["month"])
            g = cm_agg.setdefault(k, [0.0] * 7)
            uph = r["units"] / max(r["hours"], 1e-6)
            g[0] += r["hours"]
            g[1] += r["hours"] * r["eff_mh"]
            g[2] += r["hours"] * r["shoulder"]
            g[3] += r["hours"] * r["mass"]
            g[4] += r["hours"] * r["reach"]
            g[5] += r["hours"] * uph
            g[6] += r["hours"] * r["mass_load"]
    cm_inc = {}
    for r in rows:
        k = (r["cell_id"], r["month"])
        cm_inc[k] = cm_inc.get(k, 0) + r["incidents"]
    hc, mlc, otc, yc = [], [], [], []
    for k, g in cm_agg.items():
        th = g[0]
        ovh_bar = max(0.0, (g[1] - g[2]) / th)
        ot_bar = ((ovh_bar / 10.0) ** 2) * ((g[3] / th) * ((g[4] / th) / 35.0)) * ((g[5] / th) / 4.0)
        hc.append(th); mlc.append(g[6] / th); otc.append(ot_bar); yc.append(cm_inc[k])
    hc, mlc, otc, yc = map(np.array, (hc, mlc, otc, yc))
    bofs = minimize(lambda b: float(np.sum(np.maximum((hc / 1000.0) * (b[0] + b[1] * mlc + b[2] * otc), 1e-9) - yc * np.log(np.maximum((hc / 1000.0) * (b[0] + b[1] * mlc + b[2] * otc), 1e-9)))),
                    [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B").x
    ofs = {}
    for c in cells:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        mh_bar = sum(r["hours"] * r["eff_mh"] for r in cr) / th
        sh_bar = sum(r["hours"] * r["shoulder"] for r in cr) / th
        ms_bar = sum(r["hours"] * r["mass"] for r in cr) / th
        rc_bar = sum(r["hours"] * r["reach"] for r in cr) / th
        uph_bar = sum(r["units"] for r in cr) / th
        ml_bar = sum(r["hours"] * r["mass_load"] for r in cr) / th
        ovh_bar = max(0.0, mh_bar - sh_bar)
        ot_bar = ((ovh_bar / 10.0) ** 2) * (ms_bar * rc_bar / 35.0) * (uph_bar / 4.0)
        ofs[c] = float(bofs[0] + bofs[1] * ml_bar + bofs[2] * ot_bar)

    hi_hist = np.array([r["w_hi142"] / r["hours"] for r in rows])
    bov = minimize(lambda b: float(np.sum(np.maximum((h / 1000.0) * (b[0] + b[1] * hi_hist), 1e-9) - y * np.log(np.maximum((h / 1000.0) * (b[0] + b[1] * hi_hist), 1e-9)))),
                   [4.0, 8.0], bounds=[(0.1, 20.0), (0.0, 30.0)], method="L-BFGS-B").x
    over = {}
    for c in cells:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        hi_share = sum(r["hours"] * (1.0 if r["raw_mh"] > 142.0 else 0.0) for r in cr) / th
        over[c] = float(bov[0] + bov[1] * hi_share)

    cutoff = {}
    for c in cells:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        hvy = sum(r["hours"] * (1.0 if r["mass"] >= 8.0 else 0.0) for r in cr) / th
        cutoff[c] = float(4.2 + 9.2 * hvy)

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, over=over, cutoff=cutoff), dict(bm=bm.tolist(), bov=bov.tolist())


# =============================================================================
# STEP 2 BLIND ESTIMATORS
# =============================================================================

def _rollout_s2(dec_roster, seats_next, q_annual, spm, rate_fn, exit_timing="start"):
    s_m = float((1.0 - np.clip(q_annual, 0.0, 0.95)) ** (1.0 / 12.0))
    cohorts = [[1.0, float(n0)] for n0 in dec_roster]
    n_exp = seats_next - len(dec_roster)
    if n_exp > 0:
        cohorts.append([float(n_exp), 0.0])
    elif n_exp < 0:
        sc = seats_next / max(len(dec_roster), 1)
        cohorts = [[w * sc, n0] for w, n0 in cohorts]
    tot_wr = 0.0
    tot_w = 0.0
    for mo in range(12):
        if exit_timing == "start":
            new_c = []
            dep = 0.0
            for w, n0 in cohorts:
                sw = w * s_m
                dep += w - sw
                if sw > 1e-9:
                    new_c.append([sw, n0])
            if dep > 1e-9:
                new_c.append([dep, 0.0])
            cohorts = new_c
        for item in cohorts:
            w, n0 = item
            tot_wr += w * float(rate_fn(n0 + 0.5 * spm))
            tot_w += w
            item[1] = n0 + spm
        if exit_timing == "end" and mo < 11:
            new_c = []
            dep = 0.0
            for w, n0 in cohorts:
                sw = w * s_m
                dep += w - sw
                if sw > 1e-9:
                    new_c.append([sw, n0])
            if dep > 1e-9:
                new_c.append([dep, 0.0])
            cohorts = new_c
    return tot_wr / max(tot_w, 1e-9)


def _reconstruct_s2(data, max_month=35):
    rows = [r for r in data["s2_monthly"] if r["month"] <= max_month]
    obs_spm = float(np.mean([r["shifts_worked"] for r in rows]))
    by_op = {}
    for r in rows:
        by_op.setdefault(r["operator_id"], []).append(r)
    enriched = []
    end_roster = {c: [] for c in data["cells"]}
    for oid, rlist in by_op.items():
        rlist.sort(key=lambda x: x["month"])
        cert_m = rlist[0]["cert_month"]
        cum = max(0, -cert_m) * obs_spm
        for r in rlist:
            mid_n = cum + 0.5 * r["shifts_worked"]
            enriched.append(dict(r, est_mid_n=mid_n))
            cum += r["shifts_worked"]
            if r["month"] == max_month:
                end_roster[r["cell_id"]].append(cum)
    return enriched, end_roster, obs_spm


def _estimate_q_s2(data, mode="golden", max_month=35):
    active_end = set(r["operator_id"] for r in data["s2_monthly"] if r["month"] == max_month)
    first_seen, last_seen, op_cell = {}, {}, {}
    for r in data["s2_monthly"]:
        if r["month"] <= max_month:
            oid = r["operator_id"]
            op_cell[oid] = r["cell_id"]
            if oid not in first_seen or r["month"] < first_seen[oid]:
                first_seen[oid] = r["month"]
            if oid not in last_seen or r["month"] > last_seen[oid]:
                last_seen[oid] = r["month"]
    q_est = {}
    for c in data["cells"]:
        if mode in ("badge_exit_km", "recent_24m", "badge_km_eom"):
            lo = 0 if mode in ("badge_exit_km", "badge_km_eom") else max(0, max_month - 23)
            op_m, ex = 0, 0
            for oid, cid in op_cell.items():
                if cid != c or last_seen[oid] < lo:
                    continue
                m0 = max(lo, first_seen[oid])
                m1 = last_seen[oid]
                if m1 < max_month:
                    op_m += (m1 - m0 + 1); ex += 1
                else:
                    op_m += (max_month - m0 + (1 if mode == "badge_km_eom" else 0))
            q_est[c] = float(1.0 - np.exp(-12.0 * (ex / max(op_m, 1))))
        else:
            certs_c = [x for x in data["s2_certs"] if x["cell_id"] == c and x["cert_month"] < max_month]
            dt_v = np.array([max_month - x["cert_month"] for x in certs_c], dtype=float)
            sv = np.array([1.0 if x["operator_id"] in active_end else 0.0 for x in certs_c], dtype=float)
            def nll(lh):
                hm = float(np.exp(lh[0]))
                p = np.clip(np.exp(-hm * dt_v), 1e-9, 1.0 - 1e-9)
                ll = np.sum(sv * np.log(p) + (1.0 - sv) * np.log(1.0 - p))
                if mode == "joint_surv_exit":
                    for x in certs_c:
                        oid = x["operator_id"]
                        if oid not in active_end and oid in last_seen and last_seen[oid] >= 0:
                            t_ex = max(1.0, float(last_seen[oid] - x["cert_month"]))
                            ll += 0.25 * (np.log(max(hm, 1e-9)) - hm * t_ex)
                return float(-ll)
            hm = float(np.exp(minimize(nll, [np.log(0.015)], bounds=[(np.log(0.0005), np.log(0.25))], method="L-BFGS-B").x[0]))
            q_est[c] = float(1.0 - np.exp(-12.0 * hm))
    return q_est


def fit_s2(data, mode="golden", max_month=35, target_seats=None):
    enriched, end_roster, obs_spm = _reconstruct_s2(data, max_month=max_month)
    q_mode = mode if mode in ("badge_exit_km", "badge_km_eom", "joint_surv_exit", "recent_24m") else "golden"
    q_est = _estimate_q_s2(data, mode=q_mode, max_month=max_month)

    rows = enriched if mode != "recent_24m" else [r for r in enriched if r["month"] >= max(0, max_month - 23)]
    n_mid = np.array([r["est_mid_n"] for r in rows], dtype=float)
    h = np.array([r["hours"] for r in rows], dtype=float)
    y = np.array([r["defects"] for r in rows], dtype=float)
    meta = dict(q_cell=q_est, obs_spm=obs_spm)
    exit_timing = "end" if mode in ("end_of_month_exit", "badge_km_eom") else "start"

    if mode in ("golden", "badge_exit_km", "joint_surv_exit", "recent_24m", "end_of_month_exit", "badge_km_eom"):
        def nll(p):
            a, b, tau = p
            lam = np.maximum((h / 1000.0) * (a + b * np.exp(-n_mid / tau)), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        a, b, tau = minimize(nll, [3.5, 24.0, 150.0], bounds=[(0.5, 15.0), (1.0, 60.0), (25.0, 450.0)], method="L-BFGS-B").x
        meta["curve"] = dict(err_asym=float(a), err_nov=float(b), tau_shifts=float(tau))
        rate_fn = lambda nv: a + b * np.exp(-nv / tau)

    elif mode == "power_curve":
        def nll(p):
            a, b, c_sc, alp = p
            lam = np.maximum((h / 1000.0) * (a + b * (1.0 + n_mid / c_sc) ** (-alp)), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        a, b, c_sc, alp = minimize(nll, [2.5, 26.0, 120.0, 1.4],
                                   bounds=[(0.2, 12.0), (1.0, 60.0), (15.0, 400.0), (0.3, 4.0)], method="L-BFGS-B").x
        rate_fn = lambda nv: a + b * (1.0 + nv / c_sc) ** (-alp)

    elif mode == "spline_curve":
        knots = np.array([40.0, 110.0, 220.0, 400.0], dtype=float)
        u_max = float(np.log1p(750.0 / 100.0))
        u_k = np.log1p(knots / 100.0)
        def _sp_basis(arr):
            u = np.minimum(np.log1p(np.maximum(arr, 0.0) / 100.0), u_max)
            cols = [np.ones_like(u), u, u * u]
            for kv in u_k:
                cols.append(np.maximum(0.0, u - kv) ** 3)
            return np.column_stack(cols)
        Bs = _sp_basis(n_mid)
        hk = h / 1000.0
        def nll_jac_sp(theta):
            eta = np.clip(Bs @ theta, -6.0, 6.0)
            lam = hk * np.exp(eta)
            pen = 1e-3 * float(np.sum(theta[2:] ** 2))
            val = float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12)))) + pen
            grad = Bs.T @ (lam - y)
            grad[2:] += 2e-3 * theta[2:]
            return val, grad
        th = minimize(nll_jac_sp, np.array([3.3, -1.2, 0.2, 0.0, 0.0, 0.0, 0.0]), jac=True, method="L-BFGS-B").x
        def rate_fn(nv):
            v = float(_sp_basis(np.array([nv], dtype=float))[0] @ th)
            return float(np.exp(np.clip(v, -6.0, 6.0)))

    elif mode in ("step_bins", "huber_curve", "lad_l1_curve"):
        edges = [0, 30, 60, 100, 150, 220, 320, 460, 700, 99999]
        bm, br, bh = [], [], []
        for i in range(len(edges) - 1):
            mk = (n_mid >= edges[i]) & (n_mid < edges[i + 1])
            if np.sum(h[mk]) > 0:
                bm.append(float(np.mean(n_mid[mk])))
                br.append(float(1000.0 * np.sum(y[mk]) / np.sum(h[mk])))
                bh.append(float(np.sum(h[mk])))
        if mode == "step_bins":
            def rate_fn(nv):
                idx = min(len(br) - 1, int(np.searchsorted(edges[1:], nv, side="right")))
                return br[idx]
        else:
            bm, br, bh = map(np.array, (bm, br, bh))
            best = (1e18, None)
            for tau_try in np.linspace(80.0, 260.0, 37):
                Xb = np.column_stack([np.ones_like(bm), np.exp(-bm / tau_try)])
                coef = _huber_irls(Xb, br, w=bh, nonneg=True) if mode == "huber_curve" else _l1_linprog(Xb, br, w=bh, nonneg=True)
                pred = Xb @ coef
                loss = float(np.sum(bh * np.abs(br - pred))) if mode == "lad_l1_curve" else float(np.sum(bh * (br - pred) ** 2))
                if loss < best[0]:
                    best = (loss, (coef[0], coef[1], tau_try))
            a, b, tau = best[1]
            rate_fn = lambda nv: a + b * np.exp(-nv / tau)
    else:
        raise ValueError(mode)

    seats_map = data["s2_seats_2027"] if target_seats is None else target_seats
    out = {c: _rollout_s2(end_roster[c], seats_map[c], q_est[c], obs_spm, rate_fn, exit_timing=exit_timing) for c in data["cells"]}
    return out, meta


def eval_s2_shortcuts(data, max_month=35, target_seats=None):
    enriched, end_roster, obs_spm = _reconstruct_s2(data, max_month=max_month)
    n_mid = np.array([r["est_mid_n"] for r in enriched], dtype=float)
    h = np.array([r["hours"] for r in enriched], dtype=float)
    y = np.array([r["defects"] for r in enriched], dtype=float)
    seats_map = data["s2_seats_2027"] if target_seats is None else target_seats

    a, b, tau = minimize(
        lambda p: float(np.sum(np.maximum((h / 1000.0) * (p[0] + p[1] * np.exp(-n_mid / p[2])), 1e-9) - y * np.log(np.maximum((h / 1000.0) * (p[0] + p[1] * np.exp(-n_mid / p[2])), 1e-9)))),
        [3.5, 24.0, 150.0], bounds=[(0.5, 15.0), (1.0, 60.0), (25.0, 450.0)], method="L-BFGS-B",
    ).x
    rate_fn = lambda nv: a + b * np.exp(-nv / tau)

    lo_m = max(0, max_month - 11)
    direct = {
        c: 1000.0 * sum(r["defects"] for r in enriched if r["cell_id"] == c and r["month"] >= lo_m) /
           sum(r["hours"] for r in enriched if r["cell_id"] == c and r["month"] >= lo_m)
        for c in data["cells"]
    }
    rigorous = {c: _rollout_s2(end_roster[c], seats_map[c], 0.0, obs_spm, rate_fn) for c in data["cells"]}

    active_end = set(r["operator_id"] for r in data["s2_monthly"] if r["month"] == max_month)
    certs_all = [x for x in data["s2_certs"] if x["cert_month"] < max_month]
    dt_v = np.array([max_month - x["cert_month"] for x in certs_all], dtype=float)
    sv = np.array([1.0 if x["operator_id"] in active_end else 0.0 for x in certs_all], dtype=float)
    hm_pool = float(np.exp(minimize(
        lambda lh: float(-np.sum(sv * np.log(np.clip(np.exp(-np.exp(lh[0]) * dt_v), 1e-9, 1 - 1e-9)) + (1 - sv) * np.log(1 - np.clip(np.exp(-np.exp(lh[0]) * dt_v), 1e-9, 1 - 1e-9)))),
        [np.log(0.015)], bounds=[(np.log(0.001), np.log(0.2))], method="L-BFGS-B",
    ).x[0]))
    q_pool = float(1.0 - np.exp(-12.0 * hm_pool))
    ofs = {c: _rollout_s2(end_roster[c], seats_map[c], q_pool, obs_spm, rate_fn) for c in data["cells"]}

    q_cell = _estimate_q_s2(data, "golden", max_month=max_month)
    q_max = max(q_cell.values())
    over = {c: _rollout_s2(end_roster[c], seats_map[c], q_max, obs_spm, rate_fn) for c in data["cells"]}
    cutoff = {c: float(np.mean([rate_fn(nv) for nv in end_roster[c]])) for c in data["cells"]}
    return dict(direct=direct, rigorous=rigorous, ofs=ofs, over=over, cutoff=cutoff), dict(q_pool=q_pool)


# =============================================================================
# STEP 3 BLIND ESTIMATORS
# =============================================================================

def fit_s3(data, mode="golden", max_year=2026, max_month=35):
    t_rows = [r for r in data["s3_tool_monthly"] if r["month"] <= max_month]
    p_rows = [p for p in data["s3_retrofits"] if p["actual_year"] <= max_year and (mode != "recent_36m" or p["actual_year"] >= max_year - 2)]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in t_rows) / sum(r["legacy_hours"] for r in t_rows)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in t_rows) / sum(r["dc_hours"] for r in t_rows)

    cells = data["cells"]
    r_leg_c = {c: r_leg for c in cells}
    r_dc_c = {c: r_dc for c in cells}
    duty_scale = data["controls"]["tooling_duty_ratio"] if mode in ("duty_scaled_pooled", "duty_scaled_cell_fe") else 1.0
    if mode in ("eb_cell_shrinkage", "cell_fe_poisson", "duty_scaled_cell_fe", "unpooled_cell_rates"):
        by_c = {c: [0.0, 0.0, 0.0, 0.0] for c in cells}
        for r in t_rows:
            g = by_c[r["cell_id"]]
            g[0] += r["legacy_hours"] / 1000.0
            g[1] += r["legacy_incidents"]
            g[2] += r["dc_hours"] / 1000.0
            g[3] += r["dc_incidents"]
        if mode in ("cell_fe_poisson", "duty_scaled_cell_fe"):
            # Poisson GLM: mu_{c,g} = E_{c,g} * exp(alpha_c + beta_leg * 1_{g=leg})
            E_l = np.array([by_c[c][0] for c in cells], dtype=float)
            Y_l = np.array([by_c[c][1] for c in cells], dtype=float)
            E_d = np.array([by_c[c][2] for c in cells], dtype=float)
            Y_d = np.array([by_c[c][3] for c in cells], dtype=float)
            def nll_fe(theta):
                a_c = theta[:len(cells)]
                b_l = theta[-1]
                mu_l = np.maximum(E_l * np.exp(a_c + b_l), 1e-9)
                mu_d = np.maximum(E_d * np.exp(a_c), 1e-9)
                return float(np.sum(mu_l - Y_l * np.log(mu_l) + mu_d - Y_d * np.log(mu_d)))
            th0 = np.append(np.full(len(cells), np.log(max(r_dc, 0.1))), np.log(max(r_leg / max(r_dc, 0.1), 1.1)))
            th = minimize(nll_fe, th0, method="L-BFGS-B").x
            for i, c in enumerate(cells):
                r_dc_c[c] = float(np.exp(th[i]))
                r_leg_c[c] = float(np.exp(th[i] + th[-1]))
        elif mode == "unpooled_cell_rates":
            for c in cells:
                g = by_c[c]
                r_leg_c[c] = float(g[1] / g[0]) if g[0] > 0 else r_leg
                r_dc_c[c] = float(g[3] / g[2]) if g[2] > 0 else r_dc
        else:
            # Empirical Bayes Gamma-Poisson shrinkage of cell-specific legacy/DC rates toward pooled rates
            for idx_e, idx_y, r_pool, out_map in [(0, 1, r_leg, r_leg_c), (2, 3, r_dc, r_dc_c)]:
                Ev = np.array([by_c[c][idx_e] for c in cells], dtype=float)
                Yv = np.array([by_c[c][idx_y] for c in cells], dtype=float)
                # Marginal Negative Binomial MLE for prior Gamma shape alpha (var = r_pool^2 / alpha)
                def nll_eb(la):
                    alp = float(np.exp(la[0]))
                    mu = np.maximum(Ev * r_pool, 1e-9)
                    ll = (gammaln(Yv + alp) - gammaln(alp) - gammaln(Yv + 1.0)
                          + alp * np.log(alp / (alp + mu)) + Yv * np.log(mu / (alp + mu)))
                    return float(-np.sum(ll))
                alp_hat = float(np.exp(minimize(nll_eb, [np.log(60.0)], bounds=[(np.log(5.0), np.log(5000.0))], method="L-BFGS-B").x[0]))
                for i, c in enumerate(cells):
                    out_map[c] = float((alp_hat + Yv[i]) / (alp_hat / r_pool + Ev[i]))
    if duty_scale != 1.0:
        for c in cells:
            r_leg_c[c] *= duty_scale
            r_dc_c[c] *= duty_scale

    inter = np.array([p["interlock"] for p in p_rows], dtype=float)
    plc = np.array([p["plc_steps"] for p in p_rows], dtype=float)
    slip = np.array([p["slip_mo"] for p in p_rows], dtype=float)
    X = np.column_stack([np.ones(len(p_rows)), inter, plc, inter * plc])
    coef_out = None

    if mode in ("golden", "recent_36m", "eb_cell_shrinkage", "cell_fe_poisson", "duty_scaled_pooled", "duty_scaled_cell_fe", "unpooled_cell_rates"):
        coef, *_ = np.linalg.lstsq(X, slip, rcond=None)
        coef_out = [float(x) for x in coef]
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))
    elif mode == "log_ols":
        ly = np.log(np.maximum(slip, 0.05))
        coef, *_ = np.linalg.lstsq(X, ly, rcond=None)
        smear = float(np.mean(np.exp(ly - X @ coef)))
        pred_slip = lambda ret: float(smear * np.exp(coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))
    elif mode == "huber":
        coef = _huber_irls(X, slip, nonneg=False)
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))
    elif mode == "lad_l1":
        coef = _l1_linprog(X, slip, nonneg=False)
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))
    elif mode == "gamma_glm":
        def g_dev(b):
            mu = np.maximum(X @ b, 0.05)
            return float(2.0 * np.sum((slip - mu) / mu - np.log(slip / mu)))
        coef = minimize(g_dev, [0.5, 1.5, 0.05, 1.4], method="Nelder-Mead").x
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))
    elif mode == "stratum_mean":
        by_st = {}
        for p in p_rows:
            by_st.setdefault((p["interlock"], p["plc_steps"]), []).append(p["slip_mo"])
        pred_slip = lambda ret: float(np.mean(by_st[(ret["interlock"], ret["plc_steps"])]))
    elif mode == "full_covariates":
        wt_dc = np.array([1.0 if p["work_type"] == "DC_NUTRUNNER_LINE" else 0.0 for p in p_rows])
        wt_pn = np.array([1.0 if p["work_type"] == "PNEUMATIC_SWAP" else 0.0 for p in p_rows])
        vt1 = np.array([1.0 if p["vendor_tier"] == "TIER_1" else 0.0 for p in p_rows])
        cap = np.array([p["capex_ksek"] / 1000.0 for p in p_rows])
        Xf = np.column_stack([X, wt_dc, wt_pn, vt1, cap])
        coef, *_ = np.linalg.lstsq(Xf, slip, rcond=None)
        def pred_slip(ret):
            row = np.array([
                1.0, ret["interlock"], ret["plc_steps"], ret["interlock"] * ret["plc_steps"],
                1.0 if ret["work_type"] == "DC_NUTRUNNER_LINE" else 0.0,
                1.0 if ret["work_type"] == "PNEUMATIC_SWAP" else 0.0,
                1.0 if ret["vendor_tier"] == "TIER_1" else 0.0,
                ret["capex_ksek"] / 1000.0,
            ])
            return float(max(0.0, row @ coef))
    else:
        raise ValueError(mode)

    out = {}
    slips = {}
    leg_fracs = {}
    for c in cells:
        plan = data["s3_plan_2027"][c]
        if plan["work_type"] == "NO_TOOL_CHANGE":
            lf = plan["baseline_legacy_share"]
        else:
            s_mo = pred_slip(plan)
            slips[c] = s_mo
            lf = float(np.clip((plan["planned_doy"] + s_mo * DAYS_PER_MO) / 365.0, 0.0, 1.0))
        leg_fracs[c] = lf
        out[c] = lf * r_leg_c[c] + (1.0 - lf) * r_dc_c[c]
    return out, dict(r_legacy=r_leg, r_dc=r_dc, coef=coef_out, slips=slips, leg_fracs=leg_fracs, pred_slip=pred_slip)


def eval_s3_shortcuts(data, max_year=2026, max_month=35):
    t_rows = [r for r in data["s3_tool_monthly"] if r["month"] <= max_month]
    p_rows = [p for p in data["s3_retrofits"] if p["actual_year"] <= max_year]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in t_rows) / sum(r["legacy_hours"] for r in t_rows)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in t_rows) / sum(r["dc_hours"] for r in t_rows)
    mean_all = float(np.mean([p["slip_mo"] for p in p_rows]))
    wt_means = {wt: float(np.mean([p["slip_mo"] for p in p_rows if p["work_type"] == wt]))
                for wt in set(p["work_type"] for p in p_rows)}

    def _apply(slip_fn):
        res = {}
        for c in data["cells"]:
            plan = data["s3_plan_2027"][c]
            if plan["work_type"] == "NO_TOOL_CHANGE":
                lf = plan["baseline_legacy_share"]
            else:
                lf = float(np.clip((plan["planned_doy"] + slip_fn(plan) * DAYS_PER_MO) / 365.0, 0.0, 1.0))
            res[c] = lf * r_leg + (1.0 - lf) * r_dc
        return res

    return (
        dict(
            direct=_apply(lambda p: 0.0),
            rigorous=_apply(lambda p: mean_all),
            ofs=_apply(lambda p: wt_means[p["work_type"]]),
            over=_apply(lambda p: 12.0),
            cutoff=_apply(lambda p: 6.0),
        ),
        dict(mean_all=mean_all, wt_means=wt_means),
    )


# =============================================================================
# FULL BLIND ANALYSIS RUNNER
# =============================================================================

def run_all(target_dir=TARGET_DIR):
    data = load_pack(target_dir)
    cells = data["cells"]

    # Golden independent steps
    s1_gold, s1_meta = fit_s1(data, "golden")
    s2_gold, s2_meta = fit_s2(data, "golden")
    s3_gold, s3_meta = fit_s3(data, "golden")

    # Shortcuts
    s1_sh, _ = eval_s1_shortcuts(data)
    s2_sh, s2_sh_meta = eval_s2_shortcuts(data)
    s3_sh, s3_sh_meta = eval_s3_shortcuts(data)

    # Variant battery (12 x 11 x 13 = 1,716 Cartesian combinations)
    s1_modes = [
        "golden", "nb_mle", "wls", "huber", "lad_l1", "power_free",
        "binned_lookup", "recent_24m", "daily_id_poisson", "daily_log_poisson",
        "prop_order_log_poisson", "single_sku_min_log",
    ]
    s2_modes = [
        "golden", "badge_exit_km", "joint_surv_exit", "power_curve", "step_bins",
        "huber_curve", "lad_l1_curve", "recent_24m", "end_of_month_exit",
        "spline_curve", "badge_km_eom",
    ]
    s3_modes = [
        "golden", "log_ols", "huber", "lad_l1", "gamma_glm", "stratum_mean",
        "recent_36m", "full_covariates", "eb_cell_shrinkage", "cell_fe_poisson",
        "duty_scaled_pooled", "duty_scaled_cell_fe", "unpooled_cell_rates",
    ]

    s1_vars = {m: fit_s1(data, m)[0] for m in s1_modes}
    s2_vars = {m: fit_s2(data, m)[0] for m in s2_modes}
    s3_vars = {m: fit_s3(data, m)[0] for m in s3_modes}

    def comb(c1, c2, c3):
        return {c: c1[c] + c2[c] + c3[c] for c in cells}

    def call_of(tot_d):
        return tuple(1 if tot_d[c] >= THRESHOLD_RATE else 0 for c in cells)

    gold_tot = comb(s1_gold, s2_gold, s3_gold)
    gold_call = call_of(gold_tot)

    # 37 named variants (11 S1 + 10 S2 + 12 S3 + 4 joint cross-combinations)
    variants = {}
    for m in s1_modes[1:]:
        variants[f"V_S1_{m}"] = dict(s1=s1_vars[m], s2=s2_gold, s3=s3_gold, tot=comb(s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        variants[f"V_S2_{m}"] = dict(s1=s1_gold, s2=s2_vars[m], s3=s3_gold, tot=comb(s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        variants[f"V_S3_{m}"] = dict(s1=s1_gold, s2=s2_gold, s3=s3_vars[m], tot=comb(s1_gold, s2_gold, s3_vars[m]))
    variants["V_J1_nb_km_logols"] = dict(s1=s1_vars["nb_mle"], s2=s2_vars["badge_exit_km"], s3=s3_vars["log_ols"], tot=comb(s1_vars["nb_mle"], s2_vars["badge_exit_km"], s3_vars["log_ols"]))
    variants["V_J2_huber_power_huber"] = dict(s1=s1_vars["huber"], s2=s2_vars["power_curve"], s3=s3_vars["huber"], tot=comb(s1_vars["huber"], s2_vars["power_curve"], s3_vars["huber"]))
    variants["V_J3_lad_lad_lad"] = dict(s1=s1_vars["lad_l1"], s2=s2_vars["lad_l1_curve"], s3=s3_vars["lad_l1"], tot=comb(s1_vars["lad_l1"], s2_vars["lad_l1_curve"], s3_vars["lad_l1"]))
    variants["V_J4_bins_bins_stratum"] = dict(s1=s1_vars["binned_lookup"], s2=s2_vars["step_bins"], s3=s3_vars["stratum_mean"], tot=comb(s1_vars["binned_lookup"], s2_vars["step_bins"], s3_vars["stratum_mean"]))

    # Full 1,716-combination Cartesian stability check
    cart_flips = 0
    cart_combos = 0
    for m1 in s1_modes:
        for m2 in s2_modes:
            for m3 in s3_modes:
                cart_combos += 1
                if call_of(comb(s1_vars[m1], s2_vars[m2], s3_vars[m3])) != gold_call:
                    cart_flips += 1

    # 6 +/-10% component perturbations
    pert_flips = 0
    for idx in (0, 1, 2):
        for mult in (0.90, 1.10):
            p1 = {c: s1_gold[c] * (mult if idx == 0 else 1.0) for c in cells}
            p2 = {c: s2_gold[c] * (mult if idx == 1 else 1.0) for c in cells}
            p3 = {c: s3_gold[c] * (mult if idx == 2 else 1.0) for c in cells}
            if call_of(comb(p1, p2, p3)) != gold_call:
                pert_flips += 1

    # Lattice & run routes
    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]
    def blend(a, b, w):
        return {c: w * a[c] + (1.0 - w) * b[c] for c in cells}

    lattice = {
        "S1": dict(s1=r1, s2=s2_gold, s3=s3_gold, tot=comb(r1, s2_gold, s3_gold)),
        "S2": dict(s1=s1_gold, s2=r2, s3=s3_gold, tot=comb(s1_gold, r2, s3_gold)),
        "S3": dict(s1=s1_gold, s2=s2_gold, s3=r3, tot=comb(s1_gold, s2_gold, r3)),
        "S1+S2": dict(s1=r1, s2=r2, s3=s3_gold, tot=comb(r1, r2, s3_gold)),
        "S1+S3": dict(s1=r1, s2=s2_gold, s3=r3, tot=comb(r1, s2_gold, r3)),
        "S2+S3": dict(s1=s1_gold, s2=r2, s3=r3, tot=comb(s1_gold, r2, r3)),
        "S1+S2+S3": dict(s1=r1, s2=r2, s3=r3, tot=comb(r1, r2, r3)),
    }
    routes = {
        "direct": dict(s1=d1, s2=d2, s3=d3, tot=comb(d1, d2, d3)),
        "rigorous": dict(s1=r1, s2=r2, s3=r3, tot=comb(r1, r2, r3)),
        "cutoff": dict(s1=s1_sh["cutoff"], s2=s2_sh["cutoff"], s3=s3_sh["cutoff"], tot=comb(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])),
        "generous": dict(s1=s1_sh["over"], s2=s2_sh["over"], s3=s3_sh["over"], tot=comb(s1_sh["over"], s2_sh["over"], s3_sh["over"])),
        "hedge": dict(s1=blend(s1_gold, r1, 0.20), s2=blend(s2_gold, r2, 0.20), s3=blend(s3_gold, r3, 0.20), tot=comb(blend(s1_gold, r1, 0.20), blend(s2_gold, r2, 0.20), blend(s3_gold, r3, 0.20))),
        "hedge45": dict(s1=blend(s1_gold, r1, 0.45), s2=blend(s2_gold, r2, 0.45), s3=blend(s3_gold, r3, 0.45), tot=comb(blend(s1_gold, r1, 0.45), blend(s2_gold, r2, 0.45), blend(s3_gold, r3, 0.45))),
        "ofs_S1": dict(s1=s1_sh["ofs"], s2=s2_gold, s3=s3_gold, tot=comb(s1_sh["ofs"], s2_gold, s3_gold)),
        "ofs_S2": dict(s1=s1_gold, s2=s2_sh["ofs"], s3=s3_gold, tot=comb(s1_gold, s2_sh["ofs"], s3_gold)),
        "ofs_S3": dict(s1=s1_gold, s2=s2_gold, s3=s3_sh["ofs"], tot=comb(s1_gold, s2_gold, s3_sh["ofs"])),
        "over_S1": dict(s1=s1_sh["over"], s2=s2_gold, s3=s3_gold, tot=comb(s1_sh["over"], s2_gold, s3_gold)),
        "over_S2": dict(s1=s1_gold, s2=s2_sh["over"], s3=s3_gold, tot=comb(s1_gold, s2_sh["over"], s3_gold)),
        "over_S3": dict(s1=s1_gold, s2=s2_gold, s3=s3_sh["over"], tot=comb(s1_gold, s2_gold, s3_sh["over"])),
    }

    # Native-unit 2026 held-out falsification F1, F2, F3
    hist_26 = [r for r in data["s1_hist_rows"] if 24 <= r["month"] <= 35]
    op_med_sh = float(np.median([o["shoulder_height_cm"] for o in data["op_map"].values()]))
    _, s1_m25 = fit_s1(data, "golden", max_month=23, target_rows=hist_26)
    bg = s1_m25["beta"]
    s1_sh25, s1_sh25_m = eval_s1_shortcuts(data, max_month=23, target_rows=hist_26)
    bm, bov = s1_sh25_m["bm"], s1_sh25_m["bov"]

    def _s1_mae(fn):
        errs = []
        for c in cells:
            for grp in (0, 1):
                cr_om = [r for r in data["s1_op_month"] if r["cell_id"] == c and 24 <= r["month"] <= 35 and (1 if r["shoulder"] > op_med_sh else 0) == grp]
                cr_h = [r for r in hist_26 if r["cell_id"] == c and (1 if r["shoulder"] > op_med_sh else 0) == grp]
                if not cr_om or not cr_h:
                    continue
                obs_r = 1000.0 * sum(r["incidents"] for r in cr_om) / sum(r["hours"] for r in cr_om)
                th = sum(r["hours"] for r in cr_h)
                pred_r = 1000.0 * sum(fn(c, r) * r["hours"] / 1000.0 for r in cr_h) / th
                errs.append(abs(pred_r - obs_r))
        return float(np.mean(errs))

    f1 = dict(
        golden=_s1_mae(lambda c, r: bg[0] + bg[1] * r["mass_load"] + bg[2] * r["ovh_torque"]),
        direct=_s1_mae(lambda c, r: s1_sh25["direct"][c]),
        rigorous=_s1_mae(lambda c, r: bm[0] + bm[1] * r["mass_load"]),
        ofs=_s1_mae(lambda c, r: s1_sh25["ofs"][c]),
        over=_s1_mae(lambda c, r: bov[0] + bov[1] * (1.0 if r["raw_mh"] > 142.0 else 0.0)),
        cutoff=_s1_mae(lambda c, r: 4.2 + 9.2 * (1.0 if r["mass"] >= 8.0 else 0.0)),
    )

    s2_g26, _ = fit_s2(data, "golden", max_month=23, target_seats=data["s2_seats_2026"])
    s2_sh26, _ = eval_s2_shortcuts(data, max_month=23, target_seats=data["s2_seats_2026"])
    obs2_26 = data["s2_2026_obs_rate"]
    f2 = {
        "golden": float(np.mean([abs(s2_g26[c] - obs2_26[c]) for c in cells])),
        "direct": float(np.mean([abs(s2_sh26["direct"][c] - obs2_26[c]) for c in cells])),
        "rigorous": float(np.mean([abs(s2_sh26["rigorous"][c] - obs2_26[c]) for c in cells])),
        "ofs": float(np.mean([abs(s2_sh26["ofs"][c] - obs2_26[c]) for c in cells])),
        "over": float(np.mean([abs(s2_sh26["over"][c] - obs2_26[c]) for c in cells])),
        "cutoff": float(np.mean([abs(s2_sh26["cutoff"][c] - obs2_26[c]) for c in cells])),
    }

    _, s3_m25 = fit_s3(data, "golden", max_year=2025, max_month=23)
    _, s3_sh25_m = eval_s3_shortcuts(data, max_year=2025, max_month=23)
    hold_26 = [p for p in data["s3_retrofits"] if p["actual_year"] == 2026]
    def _rmse_s3(fn):
        return float(np.sqrt(np.mean([(fn(p) - p["slip_mo"]) ** 2 for p in hold_26])))
    f3 = dict(
        golden=_rmse_s3(s3_m25["pred_slip"]),
        direct=_rmse_s3(lambda p: 0.0),
        rigorous=_rmse_s3(lambda p: s3_sh25_m["mean_all"]),
        ofs=_rmse_s3(lambda p: s3_sh25_m["wt_means"][p["work_type"]]),
        over=_rmse_s3(lambda p: 12.0),
        cutoff=_rmse_s3(lambda p: 6.0),
    )
    comp = {k: (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0 for k in f1}

    return dict(
        data=data,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold, gold_tot=gold_tot,
        s1_meta=s1_meta, s2_meta=s2_meta, s3_meta=s3_meta,
        s2_q_pool=s2_sh_meta["q_pool"], s3_sh_meta=s3_sh_meta,
        variants=variants,
        cartesian=dict(n_combos=cart_combos, n_flips=cart_flips),
        perturbations=dict(n_tests=6, n_flips=pert_flips),
        lattice=lattice,
        routes=routes,
        falsification=dict(f1_mae=f1, f2_mae=f2, f3_rmse_mo=f3, composite_ratio=comp),
    )


if __name__ == "__main__":
    res = run_all()
    for c in res["data"]["cells"]:
        print(
            f"{c}: S1={res['s1_gold'][c]:5.2f} | S2={res['s2_gold'][c]:5.2f} | S3={res['s3_gold'][c]:5.2f} "
            f"| Tot={res['gold_tot'][c]:5.2f} ({'REDESIGN' if res['gold_tot'][c] >= THRESHOLD_RATE else 'MONITOR '})"
        )
    print("Cartesian:", res["cartesian"], "Perturbations:", res["perturbations"])
    print("Falsification composite:", {k: round(v, 2) for k, v in res["falsification"]["composite_ratio"].items()})
