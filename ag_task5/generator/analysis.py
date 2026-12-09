#!/usr/bin/env python3
"""100% blind end-to-end analysis engine for ag_task5 v4.

Reads ONLY files in ag_task5/target/ (never imports core.py or generator parameters).
Implements:
- Step 1 (S1): Fixed-Effects Classical EIV Wearable IMU Deconvolution (11 blind variants + 5 shortcuts)
- Step 2 (S2): Survivor-Cohort Cell Attrition & Cumulative-Shift Learning Curve (12 blind variants + 5 shortcuts)
- Step 3 (S3): Left-Truncated Miner Impact-Cycle Wear-Out Survival (10 blind variants + 5 shortcuts)
- 4 joint cross-combinations + full 1,320-combination Cartesian invariance sweep (designations + primary channels)
- Out-of-time 2026 native-unit falsification (F1, F2, F3 - zero 2027 targets observed)
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from scipy import stats
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
THRESHOLD_RATE = 20.00
PRIMARY_CHANNELS = ("Musculoskeletal Overexertion", "Cognitive Assembly Error", "Hand-Arm Tooling")


def _ym_to_idx(ym_str):
    y, m = int(ym_str[:4]), int(ym_str[5:7])
    return (y - 2024) * 12 + (m - 1)


def _date_to_m_idx(d_str):
    y, m = int(d_str[:4]), int(d_str[5:7])
    return (y - 2024) * 12 + (m - 1)


def load_target_data(target_dir=TARGET_DIR):
    """Read, conform, and deduplicate all 15 operational files in target/ blindly."""
    # 1. Crosswalk
    legacy_to_canon = {}
    cell_names = {}
    cells = []
    with open(os.path.join(target_dir, "cell_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r["canonical_cell_code"].strip()
            legacy_to_canon[r["legacy_cell_code"].strip()] = c
            legacy_to_canon[c] = c
            cell_names[c] = r["cell_name"].strip()
            cells.append(c)
    cell_to_idx = {c: i for i, c in enumerate(cells)}

    def canon(code):
        return legacy_to_canon[code.strip()]

    # 2. Workstation fixture catalog (reference register)
    workstations = []
    with open(os.path.join(target_dir, "workstation_fixture_catalog_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            workstations.append(r)

    # 3. 2027 Production Schedule & Fixture Load Plan
    wb_prod = openpyxl.load_workbook(os.path.join(target_dir, "production_schedule_and_staffing_2027.xlsx"), data_only=True)
    ws_tgt = wb_prod["2027_Cell_Targets"]
    hdr_t = [c.value for c in ws_tgt[1]]
    cell_plan_2027 = {}
    for row in ws_tgt.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_t, row))
        c = canon(str(rec["cell_id"]))
        cell_plan_2027[c] = dict(
            cell_name=str(rec["cell_name"]),
            planned_hours_2027=float(rec["planned_hours_2027"]),
            planned_seats_2027=int(rec["planned_seats_2027"]),
            active_seats_dec_2026=int(rec["active_seats_dec_2026"]),
        )

    ws_fix = wb_prod["2027_Fixture_Load_Plan"]
    hdr_f = [c.value for c in ws_fix[1]]
    s1_plan_2027 = {}
    for row in ws_fix.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_f, row))
        c = canon(str(rec["cell_id"]))
        s1_plan_2027[c] = dict(
            program_id=str(rec["fixture_program_id"]),
            scope=str(rec["engineering_scope"]),
            delta_2027=float(rec["delta_lumbar_strain_2027"]),
            effective_date=str(rec["effective_date"]),
        )

    # 4. 2027 Capital Ergonomics Tooling Plan (filter strictly to APPROVED_2027!)
    wb_cap = openpyxl.load_workbook(os.path.join(target_dir, "capital_ergonomics_plan_2027.xlsx"), data_only=True)
    ws_cap = wb_cap["2027_Tooling_Policy"]
    hdr_c = [c.value for c in ws_cap[1]]
    s3_plan_2027 = {}
    draft_dropped = 0
    for row in ws_cap.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_c, row))
        if str(rec["plan_status"]).strip() != "APPROVED_2027":
            draft_dropped += 1
            continue
        c = canon(str(rec["cell_id"]))
        dh = float(rec["planned_annual_duty_hours_per_tool"])
        cph = float(rec["planned_cycles_k_per_hour_2027"])
        s3_plan_2027[c] = dict(
            plan_id=str(rec["plan_id"]),
            policy=str(rec["modernization_policy"]),
            duty_h_2027=dh,
            cph_2027=cph,
            duty_c_2027=(dh / 1000.0) * cph,
            legacy_dec_2026=int(rec["legacy_tools_dec_2026"]),
            dc_dec_2026=int(rec["dc_tools_dec_2026"]),
            capex_ksek=float(rec["capex_ksek"]),
        )

    # 5. Step 1: Wearable IMU Telemetry (dedup on telemetry_id) + EHS MSD Incidents (linked via session_id)
    seen_tel = set()
    imu_raw_n = 0
    imu_dups = 0
    sessions = {}  # session_id -> dict
    with open(os.path.join(target_dir, "ergo_imu_shift_telemetry_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            imu_raw_n += 1
            tid = r["telemetry_id"].strip()
            if tid in seen_tel:
                imu_dups += 1
                continue
            seen_tel.add(tid)
            sid = r["session_id"].strip()
            c = canon(r["cell_id"])
            yr = int(r["shift_date"][:4])
            mo = int(r["shift_date"][5:7])
            qtr = (mo - 1) // 3 + 1
            role = r["sensor_role"].strip()
            val = float(r["lumbar_strain_index"])
            sh_h = float(r["shift_hours"])
            rec = sessions.get(sid)
            if rec is None:
                rec = dict(cell_id=c, cell_idx=cell_to_idx[c], year=yr, qtr=qtr, hrs=sh_h, x_a=np.nan, x_b=np.nan, y=0)
                sessions[sid] = rec
            if role == "PRIMARY_IMU":
                rec["x_a"] = val
            elif role == "SECONDARY_AUDIT":
                rec["x_b"] = val

    ehs_rows_n = 0
    with open(os.path.join(target_dir, "ehs_ergonomic_incident_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ehs_rows_n += 1
            sid = r["session_id"].strip()
            sessions[sid]["y"] += 1

    ses_list = list(sessions.values())
    s1_arrays = dict(
        c_idx=np.array([s["cell_idx"] for s in ses_list], dtype=int),
        yr=np.array([s["year"] for s in ses_list], dtype=int),
        qtr=np.array([s["qtr"] for s in ses_list], dtype=int),
        x_a=np.array([s["x_a"] for s in ses_list], dtype=float),
        x_b=np.array([s["x_b"] for s in ses_list], dtype=float),
        is_dual=np.array([not np.isnan(s["x_b"]) for s in ses_list], dtype=bool),
        hrs_k=np.array([s["hrs"] for s in ses_list], dtype=float) / 1000.0,
        y=np.array([s["y"] for s in ses_list], dtype=float),
    )

    # 6. Step 2: Training Certifications + Badge Attendance (dedup on shift_id) + QA Defects
    certs = []
    cert_by_op = {}
    with open(os.path.join(target_dir, "training_qualification_register_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = canon(r["cell_id"])
            oid = r["operator_id"].strip()
            cm_idx = _date_to_m_idx(r["cert_issue_date"])
            rec = dict(operator_id=oid, cell_id=c, cert_date=r["cert_issue_date"].strip(), cert_month=cm_idx)
            certs.append(rec)
            cert_by_op[oid] = rec

    seen_sh = set()
    badge_raw_n = 0
    badge_dups = 0
    op_mo_shifts = {}   # (m, c, oid) -> [n_shifts, hours]
    op_active_mo = {}   # (c, oid) -> set of months m in 0..35
    badge_hrs_total = 0.0
    with open(os.path.join(target_dir, "badge_shift_attendance_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            badge_raw_n += 1
            shid = r["shift_id"].strip()
            if shid in seen_sh:
                badge_dups += 1
                continue
            seen_sh.add(shid)
            c = canon(r["cell_id"])
            oid = r["operator_id"].strip()
            m = _date_to_m_idx(r["shift_date"])
            sh_h = float(r["shift_hours"])
            badge_hrs_total += sh_h
            cur = op_mo_shifts.get((m, c, oid))
            if cur is None:
                op_mo_shifts[(m, c, oid)] = [1, sh_h]
            else:
                cur[0] += 1
                cur[1] += sh_h
            op_active_mo.setdefault((c, oid), set()).add(m)

    # Observed average shifts per active operator-month per cell (for pre-2024 tenure reconstruction)
    s2_cell_spm = {}
    for c in cells:
        vals = [v[0] for (m, cc, _), v in op_mo_shifts.items() if cc == c]
        s2_cell_spm[c] = float(np.mean(vals)) if vals else 20.0

    qa_by_mo_op = {}
    qa_rows_n = 0
    with open(os.path.join(target_dir, "qa_assembly_defect_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            qa_rows_n += 1
            c = canon(r["cell_id"])
            oid = r["operator_id"].strip()
            m = _date_to_m_idx(r["defect_date"])
            qa_by_mo_op[(m, c, oid)] = qa_by_mo_op.get((m, c, oid), 0) + 1

    # Reconstruct cumulative shifts per operator across 0..35
    op_cum_pre = {}
    for oid, crec in cert_by_op.items():
        c = crec["cell_id"]
        cm_idx = crec["cert_month"]
        op_cum_pre[oid] = float(max(0, -cm_idx) * s2_cell_spm[c])

    s2_monthly = []
    s2_dec25_active = {c: [] for c in cells}
    s2_dec26_active = {c: [] for c in cells}
    op_running = dict(op_cum_pre)
    for m in range(36):
        keys_m = sorted([k for k in op_mo_shifts if k[0] == m], key=lambda x: (x[1], x[2]))
        for _, c, oid in keys_m:
            n_sh, hrs = op_mo_shifts[(m, c, oid)]
            st_sh = op_running[oid]
            defs = qa_by_mo_op.get((m, c, oid), 0)
            s2_monthly.append(dict(
                month=m, cell_id=c, operator_id=oid,
                cert_month=cert_by_op[oid]["cert_month"],
                shifts_start=st_sh, shifts_worked=n_sh, hours=hrs, defects=defs,
            ))
            op_running[oid] = st_sh + n_sh
            if m == 23:
                s2_dec25_active[c].append(dict(operator_id=oid, cum_shifts=op_running[oid]))
            if m == 35:
                s2_dec26_active[c].append(dict(operator_id=oid, cum_shifts=op_running[oid]))

    # 7. Step 3: Fleet Register + 2024-2026 CMMS Removals + Tooling Exposure + Vibration Incidents
    s3_active_fleet = []
    with open(os.path.join(target_dir, "cell_tool_fleet_register_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = canon(r["cell_id"])
            s3_active_fleet.append(dict(
                tool_id=r["tool_id"].strip(),
                cell_id=c,
                tool_generation=r["tool_generation"].strip(),
                entry_date=r["cmms_entry_date"].strip(),
                entry_hrs=float(r["cmms_entry_hours"]),
                entry_cyc=float(r["cmms_entry_cycles_m"]),
                cum_hrs=float(r["cumulative_hours_dec2026"]),
                cum_cyc=float(r["cumulative_cycles_m_dec2026"]),
            ))

    s3_removals = []
    with open(os.path.join(target_dir, "tool_overhaul_and_failure_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = canon(r["cell_id"])
            s3_removals.append(dict(
                removal_id=r["removal_id"].strip(),
                tool_id=r["tool_id"].strip(),
                cell_id=c,
                entry_date=r["cmms_entry_date"].strip(),
                removal_date=r["removal_date"].strip(),
                rem_year=int(r["removal_date"][:4]),
                entry_hrs=float(r["cmms_entry_hours"]),
                entry_cyc=float(r["cmms_entry_cycles_m"]),
                fail_hrs=float(r["hours_at_removal"]),
                fail_cyc=float(r["cycles_m_at_removal"]),
            ))

    exp_by_cm = {}
    tool_exp_hrs_total = 0.0
    tool_exp_rows_n = 0
    with open(os.path.join(target_dir, "cell_tooling_exposure_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tool_exp_rows_n += 1
            m = _ym_to_idx(r["year_month"].strip())
            c = canon(r["cell_id"])
            lh = float(r["legacy_pneumatic_hours"])
            dh = float(r["dc_nutrunner_hours"])
            cm_cyc = float(r["total_impact_cycles_m"])
            tool_exp_hrs_total += lh + dh
            exp_by_cm[(m, c)] = dict(month=m, cell_id=c, legacy_hours=lh, dc_hours=dh, total_cycles_m=cm_cyc, vib_legacy=0, vib_dc=0)

    vib_rows_n = 0
    with open(os.path.join(target_dir, "tool_vibration_incident_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            vib_rows_n += 1
            m = _date_to_m_idx(r["event_date"])
            c = canon(r["cell_id"])
            gen = r["tool_generation"].strip()
            if gen == "LEGACY_PNEUMATIC":
                exp_by_cm[(m, c)]["vib_legacy"] += 1
            else:
                exp_by_cm[(m, c)]["vib_dc"] += 1
    s3_exposure_mo = list(exp_by_cm.values())

    # Reconstruct Dec-2025 active legacy fleet blindly from fleet + 2026 removals for F3 out-of-time check!
    # Every legacy tool active on 2025-12-31 is either:
    #   (a) in s3_active_fleet (LEGACY_PNEUMATIC) with entry_date <= 2025-12-31, or
    #   (b) in s3_removals with rem_year == 2026 and entry_date <= 2025-12-31!
    # We reconstruct exact Dec-2025 cumulative hours/cycles linearly from entry_date to end_date (2026-12-31 or removal_date).
    d_dec25 = dt.date(2025, 12, 31)
    d_dec26 = dt.date(2026, 12, 31)
    # Estimate per-cell 2026 annual duty hours & cycles per tool empirically from surviving 2024-2026 legacy tools
    cell_emp_hy, cell_emp_cy = {}, {}
    for c in cells:
        hy_vals, cy_vals = [], []
        for t in s3_active_fleet:
            if t["cell_id"] == c and t["tool_generation"] == "LEGACY_PNEUMATIC":
                ed = dt.date.fromisoformat(t["entry_date"])
                dt_yr = max((d_dec26 - ed).days / 365.25, 0.15)
                hy_vals.append((t["cum_hrs"] - t["entry_hrs"]) / dt_yr)
                cy_vals.append((t["cum_cyc"] - t["entry_cyc"]) / dt_yr)
        cell_emp_hy[c] = float(np.median(hy_vals)) if hy_vals else 1600.0
        cell_emp_cy[c] = float(np.median(cy_vals)) if cy_vals else 1.1

    s3_active_dec25 = []
    for t in s3_active_fleet:
        if t["tool_generation"] != "LEGACY_PNEUMATIC":
            continue
        ed = dt.date.fromisoformat(t["entry_date"])
        if ed <= d_dec25:
            span_tot = max((d_dec26 - ed).days, 1)
            span_pre = max((d_dec25 - ed).days, 0)
            frac = float(span_pre) / float(span_tot)
            c25 = t["entry_cyc"] + frac * (t["cum_cyc"] - t["entry_cyc"])
            h25 = t["entry_hrs"] + frac * (t["cum_hrs"] - t["entry_hrs"])
            s3_active_dec25.append(dict(
                tool_id=t["tool_id"], cell_id=t["cell_id"],
                entry_cyc=t["entry_cyc"], entry_hrs=t["entry_hrs"],
                cyc_dec25=c25, hrs_dec25=h25,
                cyc_2026=cell_emp_cy[t["cell_id"]], hrs_2026=cell_emp_hy[t["cell_id"]],
                failed_in_2026=False,
            ))
    for r in s3_removals:
        ed = dt.date.fromisoformat(r["entry_date"])
        if r["rem_year"] == 2026 and ed <= d_dec25:
            rd = dt.date.fromisoformat(r["removal_date"])
            span_tot = max((rd - ed).days, 1)
            span_pre = max((d_dec25 - ed).days, 0)
            frac = float(span_pre) / float(span_tot)
            c25 = r["entry_cyc"] + frac * (r["fail_cyc"] - r["entry_cyc"])
            h25 = r["entry_hrs"] + frac * (r["fail_hrs"] - r["entry_hrs"])
            s3_active_dec25.append(dict(
                tool_id=r["tool_id"], cell_id=r["cell_id"],
                entry_cyc=r["entry_cyc"], entry_hrs=r["entry_hrs"],
                cyc_dec25=c25, hrs_dec25=h25,
                cyc_2026=cell_emp_cy[r["cell_id"]], hrs_2026=cell_emp_hy[r["cell_id"]],
                failed_in_2026=True,
            ))

    controls = dict(
        cells_count=len(cells),
        total_planned_hours_2027=float(sum(v["planned_hours_2027"] for v in cell_plan_2027.values())),
        workstation_count=len(workstations),
        imu_raw_rows=imu_raw_n,
        imu_clean_rows=imu_raw_n - imu_dups,
        imu_dups_dropped=imu_dups,
        imu_sessions_clean=len(sessions),
        imu_dual_sessions=int(np.sum(s1_arrays["is_dual"])),
        ehs_incident_rows=ehs_rows_n,
        badge_raw_rows=badge_raw_n,
        badge_clean_rows=badge_raw_n - badge_dups,
        badge_dups_dropped=badge_dups,
        cert_count=len(certs),
        qa_defect_rows=qa_rows_n,
        fleet_total_tools=len(s3_active_fleet),
        fleet_legacy_tools=sum(1 for t in s3_active_fleet if t["tool_generation"] == "LEGACY_PNEUMATIC"),
        fleet_dc_tools=sum(1 for t in s3_active_fleet if t["tool_generation"] == "DC_NUTRUNNER"),
        tool_removal_rows=len(s3_removals),
        tool_exposure_rows=tool_exp_rows_n,
        vib_incident_rows=vib_rows_n,
        draft_projects_dropped=draft_dropped,
        tooling_to_badge_hours_ratio=float(tool_exp_hrs_total / max(badge_hrs_total, 1.0)),
    )

    return dict(
        cells=cells, cell_names=cell_names, cell_to_idx=cell_to_idx,
        cell_plan_2027=cell_plan_2027, s1_plan_2027=s1_plan_2027, s3_plan_2027=s3_plan_2027,
        s1_arrays=s1_arrays, s2_certs=certs, s2_monthly=s2_monthly,
        s2_dec25_active=s2_dec25_active, s2_dec26_active=s2_dec26_active,
        s2_cell_spm=s2_cell_spm, op_active_mo=op_active_mo,
        s3_active_fleet=s3_active_fleet, s3_removals=s3_removals,
        s3_exposure_mo=s3_exposure_mo, s3_active_dec25=s3_active_dec25,
        controls=controls,
    )


# =============================================================================
# STEP 1: FE CLASSICAL EIV WEARABLE IMU DECONVOLUTION
# =============================================================================

def _fit_fe_poisson_slope(c_idx, x_vec, hrs_k, y_vec, n_groups):
    def nll_grad(p):
        alphas = p[:n_groups]
        beta = p[n_groups]
        eta = alphas[c_idx] + beta * x_vec
        mu = hrs_k * np.exp(np.clip(eta, -12.0, 12.0))
        nll = float(np.sum(mu - y_vec * (np.log(np.maximum(hrs_k, 1e-12)) + eta)))
        diff = mu - y_vec
        g = np.zeros(n_groups + 1, dtype=float)
        np.add.at(g[:n_groups], c_idx, diff)
        g[n_groups] = float(np.sum(diff * x_vec))
        return nll, g

    p0 = np.zeros(n_groups + 1, dtype=float)
    for ci in range(n_groups):
        mk = (c_idx == ci)
        if np.any(mk):
            p0[ci] = np.log(max(float(np.sum(y_vec[mk])) / max(float(np.sum(hrs_k[mk])), 1e-9), 0.1))
    p0[n_groups] = 0.3
    res = minimize(nll_grad, p0, jac=True, method="L-BFGS-B")
    return res.x[:n_groups], float(res.x[n_groups])


def _s1_project(data, beta_use, emp26_base=False):
    d = data["s1_arrays"]
    cells = data["cells"]
    out = {}
    base26 = {}
    for ci, c in enumerate(cells):
        mk26 = (d["c_idx"] == ci) & (d["yr"] == 2026)
        r26_emp = float(np.sum(d["y"][mk26]) / np.sum(d["hrs_k"][mk26]))
        if emp26_base:
            r26_base = r26_emp
        else:
            x26 = float(np.mean(d["x_a"][mk26]))
            num, den = 0.0, 0.0
            for yr in (2024, 2025, 2026):
                mky = (d["c_idx"] == ci) & (d["yr"] == yr)
                xy = float(np.mean(d["x_a"][mky]))
                num += float(np.sum(d["y"][mky]))
                den += float(np.sum(d["hrs_k"][mky])) * np.exp(beta_use * (xy - x26))
            r26_base = num / max(den, 1e-9)
        base26[c] = r26_base
        out[c] = float(r26_base * np.exp(beta_use * data["s1_plan_2027"][c]["delta_2027"]))
    return out, base26


def fit_step1(data):
    d = data["s1_arrays"]
    cells = data["cells"]
    n_c = len(cells)
    c_idx, yr, x_a, x_b, is_dual, hrs_k, y = d["c_idx"], d["yr"], d["x_a"], d["x_b"], d["is_dual"], d["hrs_k"], d["y"]

    # Classical sensor noise variance from paired dual-strap checks
    sig2_eps = 0.5 * float(np.var(x_a[is_dual] - x_b[is_dual], ddof=1))

    # Within-cell and within-(cell,year) variance decomposition
    x_cell_dm = np.empty_like(x_a)
    x_cy_dm = np.empty_like(x_a)
    for ci in range(n_c):
        mk = (c_idx == ci)
        x_cell_dm[mk] = x_a[mk] - float(np.mean(x_a[mk]))
        for yv in (2024, 2025, 2026):
            mky = mk & (yr == yv)
            x_cy_dm[mky] = x_a[mky] - float(np.mean(x_a[mky]))
    var_tot_cell = float(np.var(x_cell_dm, ddof=n_c))
    sig2_x_cell = max(var_tot_cell - sig2_eps, 0.02)
    lam_cell = sig2_x_cell / (sig2_x_cell + sig2_eps)

    var_tot_w = float(np.var(x_cy_dm, ddof=n_c * 3))
    sig2_x_w = max(var_tot_w - sig2_eps, 0.02)
    lam_w = sig2_x_w / (sig2_x_w + sig2_eps)

    _, beta_naive = _fit_fe_poisson_slope(c_idx, x_a, hrs_k, y, n_c)
    beta_rc = float(beta_naive / lam_cell)
    gold, base26_gold = _s1_project(data, beta_rc, emp26_base=False)

    # V2: Structural MGF EIV-MLE (combining single and dual readings analytically)
    lam2 = sig2_x_cell / (sig2_x_cell + 0.5 * sig2_eps)
    mu_cell = np.array([float(np.mean(x_a[c_idx == ci])) for ci in range(n_c)])
    x_bar = np.where(is_dual, 0.5 * (x_a + x_b), x_a)
    x_post_mean = np.where(is_dual, mu_cell[c_idx] + lam2 * (x_bar - mu_cell[c_idx]),
                           mu_cell[c_idx] + lam_cell * (x_a - mu_cell[c_idx]))
    v_post = np.where(is_dual, (1.0 - lam2) * sig2_x_cell, (1.0 - lam_cell) * sig2_x_cell)

    def mgf_nll_grad(p):
        alphas = p[:n_c]
        beta = p[n_c]
        eta = alphas[c_idx] + beta * x_post_mean + 0.5 * (beta ** 2) * v_post
        mu = hrs_k * np.exp(np.clip(eta, -12.0, 12.0))
        nll = float(np.sum(mu - y * (np.log(np.maximum(hrs_k, 1e-12)) + eta)))
        diff = mu - y
        g = np.zeros(n_c + 1, dtype=float)
        np.add.at(g[:n_c], c_idx, diff)
        g[n_c] = float(np.sum(diff * (x_post_mean + beta * v_post)))
        return nll, g

    p_init = np.append([np.log(max(float(np.sum(y[c_idx == ci])) / float(np.sum(hrs_k[c_idx == ci])), 0.1)) for ci in range(n_c)], beta_rc)
    res_mgf = minimize(mgf_nll_grad, p_init, jac=True, method="L-BFGS-B")
    beta_gh = float(res_mgf.x[n_c])

    # V3: True 11-point Gauss-Hermite numerical quadrature Marginal Poisson-Normal EIV-MLE
    gh_n11, gh_w11 = np.polynomial.hermite.hermgauss(11)
    gh_z11 = np.sqrt(2.0) * gh_n11
    log_gh_w = np.log(np.maximum(gh_w11 / np.sqrt(np.pi), 1e-300))[None, :]
    gh_x = x_post_mean[:, None] + np.sqrt(np.maximum(v_post, 1e-8))[:, None] * gh_z11[None, :]
    y_col = y[:, None]
    lh_col = np.log(np.maximum(hrs_k, 1e-12))[:, None]
    hk_col = hrs_k[:, None]

    def gh_quad_nll_grad(p):
        alphas = p[:n_c]
        beta = p[n_c]
        eta = alphas[c_idx][:, None] + beta * gh_x
        mu = hk_col * np.exp(np.clip(eta, -12.0, 12.0))
        lp = y_col * (lh_col + eta) - mu + log_gh_w
        m = np.max(lp, axis=1, keepdims=True)
        ex = np.exp(lp - m)
        s_ex = np.sum(ex, axis=1, keepdims=True)
        post_w = ex / s_ex
        nll = -float(np.sum(m[:, 0] + np.log(s_ex[:, 0])))
        diff = post_w * (mu - y_col)
        g = np.zeros(n_c + 1, dtype=float)
        np.add.at(g[:n_c], c_idx, np.sum(diff, axis=1))
        g[n_c] = float(np.sum(diff * gh_x))
        return nll, g

    res_ghq = minimize(gh_quad_nll_grad, res_mgf.x, jac=True, method="L-BFGS-B", options={"maxiter": 40})
    beta_gh_quad = float(res_ghq.x[n_c])

    # V4: Nonlinear rational SIMEX (B=50, seed=20270517)
    rng_sx = np.random.default_rng(20270517)
    zetas = np.array([0.0, 0.25, 0.5, 1.0, 1.5])
    b_sx = [beta_naive]
    for z in zetas[1:]:
        b_rep = []
        for _ in range(50):
            xz = x_a + rng_sx.normal(0.0, np.sqrt(z * sig2_eps), size=len(x_a))
            _, bz = _fit_fe_poisson_slope(c_idx, xz, hrs_k, y, n_c)
            b_rep.append(bz)
        b_sx.append(float(np.mean(b_rep)))
    b_sx = np.array(b_sx)
    res_sx = minimize(
        lambda p: float(np.sum((b_sx - p[0] / (p[1] + zetas)) ** 2)),
        [beta_naive * 1.6, 1.5],
        bounds=[(0.05, 5.0), (1.05, 12.0)],
    )
    beta_simex = float(res_sx.x[0] / max(res_sx.x[1] - 1.0, 0.05))

    # V5: Symmetric dual-sensor replicate IV
    c_d, xa_d, xb_d, hk_d, y_d = c_idx[is_dual], x_a[is_dual], x_b[is_dual], hrs_k[is_dual], y[is_dual]
    _, b_iv_b = _fit_fe_poisson_slope(c_d, xb_d, hk_d, y_d, n_c)
    _, b_iv_a = _fit_fe_poisson_slope(c_d, xa_d, hk_d, y_d, n_c)
    xa_dm = xa_d - np.array([float(np.mean(xa_d[c_d == ci])) for ci in range(n_c)])[c_d]
    xb_dm = xb_d - np.array([float(np.mean(xb_d[c_d == ci])) for ci in range(n_c)])[c_d]
    cov_ab = float(np.mean(xa_dm * xb_dm))
    beta_rep_iv = 0.5 * float(
        b_iv_b / max(cov_ab / max(float(np.mean(xb_dm ** 2)), 1e-6), 0.1)
        + b_iv_a / max(cov_ab / max(float(np.mean(xa_dm ** 2)), 1e-6), 0.1)
    )

    # V6: Cell-Year Grouped-Mean Wald FE-Poisson (21 cell-years)
    cy_c, cy_x, cy_h, cy_y = [], [], [], []
    for ci in range(n_c):
        for yv in (2024, 2025, 2026):
            mk = (c_idx == ci) & (yr == yv)
            cy_c.append(ci)
            cy_x.append(float(np.mean(x_a[mk])))
            cy_h.append(float(np.sum(hrs_k[mk])))
            cy_y.append(float(np.sum(y[mk])))
    _, beta_cy_wald = _fit_fe_poisson_slope(np.array(cy_c), np.array(cy_x), np.array(cy_h), np.array(cy_y), n_c)

    # V7: Per-cell reliability RC
    lams_c = []
    for ci in range(n_c):
        mk = (c_idx == ci)
        mkd = mk & is_dual
        s2e_c = 0.5 * float(np.var(x_a[mkd] - x_b[mkd], ddof=1))
        vt_c = float(np.var(x_a[mk], ddof=1))
        lams_c.append(max(vt_c - s2e_c, 0.02) / max(vt_c, 0.05))
    beta_rc_cell = float(beta_naive / float(np.mean(lams_c)))

    # V8: Empirical 2026 baseline RC
    v_emp26, _ = _s1_project(data, beta_rc, emp26_base=True)

    # V9: Mixed-reliability dual-averaged RC
    _, beta_avg_raw = _fit_fe_poisson_slope(c_idx, x_bar, hrs_k, y, n_c)
    p_d = float(np.mean(is_dual))
    beta_rc_bar = float(beta_avg_raw / ((1.0 - p_d) * lam_cell + p_d * lam2))

    # V10: Matched 21 cell-year FE RC
    cy_idx = c_idx * 3 + (yr - 2024)
    _, beta_naive_cy = _fit_fe_poisson_slope(cy_idx, x_a, hrs_k, y, n_c * 3)
    beta_rc_w = float(beta_naive_cy / lam_w)

    # V11 & V12: Recent 2025-2026 window RC (3-year baseline & consistent 2025-2026 baseline)
    mk25 = (yr >= 2025)
    _, b_n25 = _fit_fe_poisson_slope(c_idx[mk25], x_a[mk25], hrs_k[mk25], y[mk25], n_c)
    is_d25 = is_dual[mk25]
    s2e_25 = 0.5 * float(np.var(x_a[mk25][is_d25] - x_b[mk25][is_d25], ddof=1))
    dm25 = np.concatenate([x_a[mk25][c_idx[mk25] == ci] - np.mean(x_a[mk25][c_idx[mk25] == ci]) for ci in range(n_c)])
    vt25 = float(np.var(dm25, ddof=n_c))
    beta_rc_2526 = float(b_n25 / max((vt25 - s2e_25) / vt25, 0.1))

    v_rec2526_b2526 = {}
    for ci, c in enumerate(cells):
        mk26 = (c_idx == ci) & (yr == 2026)
        x26 = float(np.mean(x_a[mk26]))
        num25, den25 = 0.0, 0.0
        for yv in (2025, 2026):
            mky = (c_idx == ci) & (yr == yv)
            xy = float(np.mean(x_a[mky]))
            num25 += float(np.sum(y[mky]))
            den25 += float(np.sum(hrs_k[mky])) * np.exp(beta_rc_2526 * (xy - x26))
        v_rec2526_b2526[c] = float((num25 / max(den25, 1e-9)) * np.exp(beta_rc_2526 * data["s1_plan_2027"][c]["delta_2027"]))

    variants = {
        "V_S1_rc_poisson": gold,
        "V_S1_gh_eiv_mle": _s1_project(data, beta_gh)[0],
        "V_S1_gh_quad_mle": _s1_project(data, beta_gh_quad)[0],
        "V_S1_simex_rat": _s1_project(data, beta_simex)[0],
        "V_S1_rep_iv": _s1_project(data, beta_rep_iv)[0],
        "V_S1_cell_yr_wald": _s1_project(data, beta_cy_wald)[0],
        "V_S1_per_cell_lam": _s1_project(data, beta_rc_cell)[0],
        "V_S1_emp26_base": v_emp26,
        "V_S1_rc_avg_bar": _s1_project(data, beta_rc_bar)[0],
        "V_S1_rc_within_yr": _s1_project(data, beta_rc_w)[0],
        "V_S1_recent_2526": _s1_project(data, beta_rc_2526)[0],
        "V_S1_rec2526_base2526": v_rec2526_b2526,
        "V_S1_emp26_wald": _s1_project(data, beta_cy_wald, emp26_base=True)[0],
        "V_S1_emp26_repiv": _s1_project(data, beta_rep_iv, emp26_base=True)[0],
    }

    # Shortcuts
    obs26 = {c: float(np.sum(y[(c_idx == ci) & (yr == 2026)]) / np.sum(hrs_k[(c_idx == ci) & (yr == 2026)]))
             for ci, c in enumerate(cells)}
    _, b_dual_only = _fit_fe_poisson_slope(c_d, 0.5 * (xa_d + xb_d), hk_d, y_d, n_c)
    shortcuts = dict(
        direct=obs26,
        rigorous=_s1_project(data, beta_naive)[0],
        ofs=_s1_project(data, beta_avg_raw)[0],
        cutoff=_s1_project(data, b_dual_only)[0],
        over=_s1_project(data, beta_rc * 1.60)[0],
    )
    meta = dict(
        beta_rc=beta_rc, beta_naive=beta_naive, beta_gh=beta_gh, beta_gh_quad=beta_gh_quad,
        beta_simex_rat=beta_simex, beta_rep_iv=beta_rep_iv, beta_cy_wald=beta_cy_wald,
        beta_avg_raw=beta_avg_raw, beta_dual_only=b_dual_only,
        sig_eps=float(np.sqrt(sig2_eps)), sig_x=float(np.sqrt(sig2_x_cell)),
        lam_cell=lam_cell, lam_within=lam_w, base26=base26_gold, obs26=obs26,
    )
    return gold, variants, meta, shortcuts


# =============================================================================
# STEP 2: SURVIVOR-COHORT ATTRITION & CUMULATIVE-SHIFT LEARNING CURVE
# =============================================================================

def _rollout_s2(dec_roster, seats_2027, q_annual, rate_fn, spm=20.0, eom_exit=False):
    p_exit = 1.0 - (1.0 - float(np.clip(q_annual, 0.0, 0.995))) ** (1.0 / 12.0)
    cw = [1.0] * len(dec_roster)
    cn = [float(x) for x in dec_roster]
    if seats_2027 > len(dec_roster):
        cw.append(float(seats_2027 - len(dec_roster)))
        cn.append(0.0)
    tot = 0.0
    for _ in range(12):
        if not eom_exit:
            ex = sum(w * p_exit for w in cw)
            cw = [w * (1.0 - p_exit) for w in cw]
            if ex > 1e-12:
                cw.append(ex)
                cn.append(0.0)
        sw = sum(cw)
        mr = sum(w * rate_fn(n + 0.5 * spm) for w, n in zip(cw, cn)) / max(sw, 1e-9)
        tot += mr
        cn = [n + spm for n in cn]
        if eom_exit:
            ex = sum(w * p_exit for w in cw)
            cw = [w * (1.0 - p_exit) for w in cw]
            if ex > 1e-12:
                cw.append(ex)
                cn.append(0.0)
    return float(tot / 12.0)


def _fit_s2_attrition_certs(data, max_month=35):
    cells = data["cells"]
    act = {c: {r["operator_id"] for r in data["s2_monthly"] if r["cell_id"] == c and r["month"] == max_month} for c in cells}
    q_cell = {}
    all_pairs = []
    for c in cells:
        pairs = []
        for x in data["s2_certs"]:
            if x["cell_id"] != c or x["cert_month"] > max_month - 1:
                continue
            age = max_month - x["cert_month"]
            surv = 1 if x["operator_id"] in act[c] else 0
            pairs.append((age, surv))
            all_pairs.append((age, surv))

        def nll(p):
            pm = float(p[0])
            val = 0.0
            for age, surv in pairs:
                ps = max(1e-12, min(1.0 - 1e-12, (1.0 - pm) ** age))
                val -= np.log(ps) if surv else np.log(1.0 - ps)
            return val

        res = minimize(nll, [0.015], bounds=[(1e-5, 0.18)], method="L-BFGS-B")
        pm_hat = float(res.x[0])
        q_cell[c] = float(1.0 - (1.0 - pm_hat) ** 12)

    def nll_p(p):
        pm = float(p[0])
        val = 0.0
        for age, surv in all_pairs:
            ps = max(1e-12, min(1.0 - 1e-12, (1.0 - pm) ** age))
            val -= np.log(ps) if surv else np.log(1.0 - ps)
        return val

    res_p = minimize(nll_p, [0.015], bounds=[(1e-5, 0.18)], method="L-BFGS-B")
    q_pool = float(1.0 - (1.0 - float(res_p.x[0])) ** 12)
    return q_cell, q_pool


def _fit_s2_badge_km(data, min_m=0):
    cells = data["cells"]
    q_km = {}
    for c in cells:
        exits, at_risk = 0, 0
        for m in range(min_m, 35):
            ops_m = {oid for (cc, oid), ms in data["op_active_mo"].items() if cc == c and m in ms}
            ops_next = {oid for (cc, oid), ms in data["op_active_mo"].items() if cc == c and (m + 1) in ms}
            at_risk += len(ops_m)
            exits += len(ops_m - ops_next)
        pm = exits / max(float(at_risk), 1.0)
        q_km[c] = float(1.0 - (1.0 - pm) ** 12)
    return q_km


def _fit_s2_curve(rows, mode="exp"):
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hk = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defs = np.array([r["defects"] for r in rows], dtype=float)

    if mode == "exp":
        def nll(p):
            ea, en, tau = float(np.exp(p[0])), float(np.exp(p[1])), float(np.exp(p[2]))
            mu = hk * (ea + en * np.exp(-mid_n / tau))
            return float(np.sum(mu - defs * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll, [np.log(3.5), np.log(27.0), np.log(155.0)], method="Nelder-Mead", options={"maxiter": 4000})
        ea, en, tau = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(np.exp(res.x[2]))
        return (lambda x: ea + en * np.exp(-x / tau)), (ea, en, tau)

    if mode == "power":
        def nll(p):
            ea, en, b, c0 = float(np.exp(p[0])), float(np.exp(p[1])), float(np.exp(p[2])), float(np.exp(p[3]))
            mu = hk * (ea + en * ((mid_n + c0) / c0) ** (-b))
            return float(np.sum(mu - defs * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll, [np.log(3.0), np.log(27.0), np.log(1.8), np.log(160.0)], method="Nelder-Mead", options={"maxiter": 5000})
        ea, en, b, c0 = [float(np.exp(v)) for v in res.x]
        return (lambda x: ea + en * ((x + c0) / c0) ** (-b)), (ea, en, b, c0)

    if mode == "mono_spline":
        knots = np.array([0.0, 40.0, 100.0, 200.0, 360.0, 700.0, 2000.0])
        def nll(p):
            # Strictly non-increasing spline heights from right to left
            inc = np.exp(p)
            vals = np.cumsum(inc[::-1])[::-1]
            r_hat = np.interp(mid_n, knots, vals)
            mu = hk * r_hat
            return float(np.sum(mu - defs * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll, np.log([8.0, 6.0, 5.5, 4.5, 2.2, 0.4, 3.4]), method="Nelder-Mead", options={"maxiter": 5000})
        inc = np.exp(res.x)
        vals = np.cumsum(inc[::-1])[::-1]
        return (lambda x: float(np.interp(x, knots, vals))), tuple(float(v) for v in vals)

    if mode == "spline":
        knots = np.array([0.0, 40.0, 100.0, 200.0, 360.0, 700.0, 2000.0])
        def nll(p):
            vals = np.exp(p)
            r_hat = np.interp(mid_n, knots, vals)
            mu = hk * r_hat
            return float(np.sum(mu - defs * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll, np.log([30.0, 22.0, 16.0, 10.5, 6.0, 3.8, 3.4]), method="Nelder-Mead", options={"maxiter": 5000})
        vals = np.exp(res.x)
        return (lambda x: float(np.interp(x, knots, vals))), tuple(float(v) for v in vals)

    if mode == "huber":
        emp_r = defs / np.maximum(hk, 1e-9)
        def loss(p):
            ea, en, tau = float(np.exp(p[0])), float(np.exp(p[1])), float(np.exp(p[2]))
            res_v = (emp_r - (ea + en * np.exp(-mid_n / tau))) * np.sqrt(hk)
            a = np.abs(res_v)
            d = 4.0
            return float(np.sum(np.where(a <= d, 0.5 * a * a, d * (a - 0.5 * d))))
        res = minimize(loss, [np.log(3.5), np.log(27.0), np.log(155.0)], method="Nelder-Mead", options={"maxiter": 4000})
        ea, en, tau = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(np.exp(res.x[2]))
        return (lambda x: ea + en * np.exp(-x / tau)), (ea, en, tau)

    # Non-parametric step bins
    edges = [0.0, 40.0, 90.0, 160.0, 260.0, 400.0, 650.0, 9999.0]
    b_rates = []
    for i in range(len(edges) - 1):
        mk = (mid_n >= edges[i]) & (mid_n < edges[i + 1])
        b_rates.append(float(np.sum(defs[mk]) / max(float(np.sum(hk[mk])), 1e-6)))
    def _bin_fn(x):
        for i in range(len(edges) - 1):
            if edges[i] <= x < edges[i + 1]:
                return b_rates[i]
        return b_rates[-1]
    return _bin_fn, tuple(b_rates)


def fit_step2(data):
    cells = data["cells"]
    q_cert, q_pool = _fit_s2_attrition_certs(data, max_month=35)
    q_km = _fit_s2_badge_km(data, min_m=0)
    q_km24 = _fit_s2_badge_km(data, min_m=12)
    q_joint = {c: 0.5 * (q_cert[c] + q_km[c]) for c in cells}

    fn_exp, (ea, en, tau) = _fit_s2_curve(data["s2_monthly"], "exp")
    fn_pow, _ = _fit_s2_curve(data["s2_monthly"], "power")
    fn_spl, _ = _fit_s2_curve(data["s2_monthly"], "spline")
    fn_mspl, _ = _fit_s2_curve(data["s2_monthly"], "mono_spline")
    fn_bin, _ = _fit_s2_curve(data["s2_monthly"], "bins")
    fn_hub, _ = _fit_s2_curve(data["s2_monthly"], "huber")
    fn_rec, _ = _fit_s2_curve([r for r in data["s2_monthly"] if r["month"] >= 12], "exp")

    # Joint Poisson MLE with cell fixed effects + exponential learning curve (covers LRT p=0.0016 cell-FE rival)
    mid_all = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in data["s2_monthly"]], dtype=float)
    hk_all = np.array([r["hours"] / 1000.0 for r in data["s2_monthly"]], dtype=float)
    def_all = np.array([r["defects"] for r in data["s2_monthly"]], dtype=float)
    c_all = np.array([data["cell_to_idx"][r["cell_id"]] for r in data["s2_monthly"]], dtype=int)
    n_cells = len(cells)

    def _fe_lc_nll(p):
        ea_f, en_f, tau_f = float(np.exp(p[0])), float(np.exp(p[1])), float(np.exp(p[2]))
        g_raw = np.zeros(n_cells, dtype=float)
        g_raw[1:] = p[3:]
        g_c = np.exp(g_raw - float(np.mean(g_raw)))
        mu = hk_all * g_c[c_all] * (ea_f + en_f * np.exp(-mid_all / tau_f))
        return float(np.sum(mu - def_all * np.log(np.maximum(mu, 1e-12))))

    p0_fe = np.concatenate([[np.log(ea), np.log(en), np.log(tau)], np.zeros(n_cells - 1)])
    res_fe = minimize(_fe_lc_nll, p0_fe, method="BFGS", options={"maxiter": 200})
    ea_fe, en_fe, tau_fe = float(np.exp(res_fe.x[0])), float(np.exp(res_fe.x[1])), float(np.exp(res_fe.x[2]))
    g_raw = np.zeros(n_cells, dtype=float)
    g_raw[1:] = res_fe.x[3:]
    g_fe = np.exp(g_raw - float(np.mean(g_raw)))
    cell_fe_mult = {c: float(g_fe[data["cell_to_idx"][c]]) for c in cells}
    fn_exp_fe = lambda x: ea_fe + en_fe * np.exp(-x / tau_fe)

    # Plateau-clamped 4-knot cubic-like natural spline (clamped flat past s=600)
    k_cl = np.array([0.0, 75.0, 200.0, 420.0, 650.0])
    def _cl_nll(p):
        v = np.exp(p)
        r_hat = np.interp(np.minimum(mid_all, 650.0), k_cl, v)
        mu = hk_all * r_hat
        return float(np.sum(mu - def_all * np.log(np.maximum(mu, 1e-12))))
    res_cl = minimize(_cl_nll, np.log([29.0, 18.0, 10.0, 5.2, 3.6]), method="Nelder-Mead", options={"maxiter": 4000})
    v_cl = np.exp(res_cl.x)
    fn_cl_spl = lambda x: float(np.interp(min(x, 650.0), k_cl, v_cl))

    def _proj(q_map, fn, eom=False, mult_map=None):
        out = {}
        for c in cells:
            cp = data["cell_plan_2027"][c]
            spm_c = float(cp["planned_hours_2027"] / (8.0 * cp["planned_seats_2027"] * 12.0))
            ros = [st["cum_shifts"] for st in data["s2_dec26_active"][c]]
            m_c = mult_map[c] if mult_map is not None else 1.0
            out[c] = _rollout_s2(ros, cp["planned_seats_2027"], q_map[c], lambda x, _m=m_c, _f=fn: _m * _f(x), spm=spm_c, eom_exit=eom)
        return out

    gold = _proj(q_cert, fn_exp, eom=False)
    variants = {
        "V_S2_cert_surv_exp": gold,
        "V_S2_badge_exit_km": _proj(q_km, fn_exp, eom=False),
        "V_S2_badge_km_eom": _proj(q_km, fn_exp, eom=True),
        "V_S2_badge_km_24m": _proj(q_km24, fn_exp, eom=False),
        "V_S2_joint_surv_exit": _proj(q_joint, fn_exp, eom=False),
        "V_S2_joint_surv_eom": _proj(q_joint, fn_exp, eom=True),
        "V_S2_power_curve": _proj(q_cert, fn_pow, eom=False),
        "V_S2_spline_curve": _proj(q_cert, fn_spl, eom=False),
        "V_S2_mono_spline": _proj(q_cert, fn_mspl, eom=False),
        "V_S2_clamped_spline": _proj(q_cert, fn_cl_spl, eom=False),
        "V_S2_step_bins": _proj(q_cert, fn_bin, eom=False),
        "V_S2_huber_curve": _proj(q_cert, fn_hub, eom=False),
        "V_S2_end_of_month_exit": _proj(q_cert, fn_exp, eom=True),
        "V_S2_recent_24m": _proj(q_cert, fn_rec, eom=False),
        "V_S2_rec24_consistent": _proj(q_km24, fn_rec, eom=False),
        "V_S2_cell_fe_exp": _proj(q_cert, fn_exp_fe, eom=False, mult_map=cell_fe_mult),
        "V_S2_km24_cell_fe": _proj(q_km24, fn_exp_fe, eom=False, mult_map=cell_fe_mult),
    }

    obs26 = {}
    for c in cells:
        sub = [r for r in data["s2_monthly"] if r["cell_id"] == c and r["month"] >= 24]
        obs26[c] = 1000.0 * sum(r["defects"] for r in sub) / sum(r["hours"] for r in sub)

    shortcuts = dict(
        direct=obs26,
        rigorous=_proj({c: 0.0 for c in cells}, fn_exp),
        ofs=_proj({c: q_pool for c in cells}, fn_exp),
        cutoff=_proj({c: (0.22 if q_cert[c] >= 0.35 else 0.0) for c in cells}, fn_exp),
        over=_proj({c: min(q_cert[c] * 1.65 + 0.14, 0.85) for c in cells}, fn_exp),
    )
    meta = dict(
        err_asym=ea, err_nov=en, tau_shifts=tau,
        q_cell=q_cert, q_km=q_km, q_pool=q_pool,
        q_cell_pct={c: round(100.0 * v, 2) for c, v in q_cert.items()},
        q_pool_pct=round(100.0 * q_pool, 2),
        obs26=obs26,
    )
    return gold, variants, meta, shortcuts


# =============================================================================
# STEP 3: LEFT-TRUNCATED MINER IMPACT-CYCLE WEAR-OUT SURVIVAL
# =============================================================================

def _weib_share(c0, dc, k, eta):
    if dc <= 1e-9:
        return 1.0
    g = np.linspace(0.0, float(dc), 160)
    S = np.exp(-(((float(c0) + g) / eta) ** k - (float(c0) / eta) ** k))
    return float(np.trapezoid(S, g) / float(dc))


def _fit_lt_weib(a_ev, t_ev, a_ce, t_ce, left_trunc=True):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    s0 = max(float(np.median(t_ev)), 0.5)

    def nll(p):
        k = float(np.exp(p[0]))
        eta = float(np.exp(p[1]))
        ll_ev = np.sum(np.log(k / eta) + (k - 1.0) * np.log(np.maximum(t_ev / eta, 1e-9)) - (t_ev / eta) ** k)
        ll_ce = -np.sum((t_ce / eta) ** k)
        if left_trunc:
            ll_ev += np.sum((a_ev / eta) ** k)
            ll_ce += np.sum((a_ce / eta) ** k)
        return -float(ll_ev + ll_ce)

    res = minimize(nll, [np.log(2.2), np.log(s0)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_gamma(a_ev, t_ev, a_ce, t_ce):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    def nll(p):
        a, sc = float(np.exp(p[0])), float(np.exp(p[1]))
        ll = (
            np.sum(stats.gamma.logpdf(t_ev, a=a, scale=sc) - stats.gamma.logsf(a_ev, a=a, scale=sc))
            + np.sum(stats.gamma.logsf(t_ce, a=a, scale=sc) - stats.gamma.logsf(a_ce, a=a, scale=sc))
        )
        return -float(ll) if np.isfinite(ll) else 1e12
    res = minimize(nll, [np.log(3.5), np.log(0.6)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_lognorm(a_ev, t_ev, a_ce, t_ce):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    def nll(p):
        s, sc = float(np.exp(p[0])), float(np.exp(p[1]))
        ll = (
            np.sum(stats.lognorm.logpdf(t_ev, s=s, scale=sc) - stats.lognorm.logsf(a_ev, s=s, scale=sc))
            + np.sum(stats.lognorm.logsf(t_ce, s=s, scale=sc) - stats.lognorm.logsf(a_ce, s=s, scale=sc))
        )
        return -float(ll) if np.isfinite(ll) else 1e12
    res = minimize(nll, [np.log(0.55), np.log(1.8)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_loglogis(a_ev, t_ev, a_ce, t_ce):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    def nll(p):
        b, al = float(np.exp(p[0])), float(np.exp(p[1]))
        lse_ev = -np.log1p((a_ev / al) ** b)
        lf_ev = np.log(b / al) + (b - 1.0) * np.log(np.maximum(t_ev / al, 1e-9)) - 2.0 * np.log1p((t_ev / al) ** b)
        ls_ce = -np.log1p((t_ce / al) ** b)
        lse_ce = -np.log1p((a_ce / al) ** b)
        return -float(np.sum(lf_ev - lse_ev) + np.sum(ls_ce - lse_ce))
    res = minimize(nll, [np.log(3.0), np.log(1.8)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_pwe(a_ev, t_ev, a_ce, t_ce, knots=(0.0, 1.0, 2.0, 3.0, 4.0, 9.0)):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    a_all, t_all = np.concatenate([a_ev, a_ce]), np.concatenate([t_ev, t_ce])
    rates = np.zeros(len(knots) - 1, dtype=float)
    for bi in range(len(knots) - 1):
        lo, hi = knots[bi], knots[bi + 1]
        exp_b = float(np.sum(np.maximum(np.minimum(t_all, hi) - np.maximum(a_all, lo), 0.0)))
        ev_b = float(np.sum((t_ev > lo) & (t_ev <= hi)))
        rates[bi] = max(ev_b, 0.25) / max(exp_b, 1e-4)
    return knots, rates


def _pwe_share(c0, dc, knots, rates):
    if dc <= 1e-9:
        return 1.0
    def ch(x):
        s = 0.0
        for bi in range(len(rates)):
            lo, hi = knots[bi], knots[bi + 1]
            if x > lo:
                s += rates[bi] * (min(x, hi) - lo)
        return s
    h0 = ch(c0)
    g = np.linspace(0.0, float(dc), 120)
    return float(np.trapezoid([np.exp(-(ch(c0 + x) - h0)) for x in g], g) / float(dc))


def _lt_km_share(a_ev, t_ev, a_ce, t_ce, c0, dc, nelson_aalen=False, flat_tail=False):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    a_all, t_all = np.concatenate([a_ev, a_ce]), np.concatenate([t_ev, t_ce])
    ev_t = np.sort(np.unique(t_ev))
    t_pts, s_vals = [0.0], [1.0]
    s_cur, ch_cur = 1.0, 0.0
    for ti in ev_t:
        nr = float(np.sum((a_all < ti) & (t_all >= ti)))
        di = float(np.sum(t_ev == ti))
        if nr >= 1.0:
            if nelson_aalen:
                ch_cur += di / nr
                s_cur = float(np.exp(-ch_cur))
            else:
                s_cur *= max(1.0 - di / nr, 1e-6)
        t_pts.append(float(ti))
        s_vals.append(s_cur)
    t_pts, s_vals = np.array(t_pts), np.array(s_vals)
    mt, sm = t_pts[-1], max(s_vals[-1], 1e-4)
    tlam = max(-np.log(sm) / max(mt, 1.0), 0.35) * 2.0
    def _S(x):
        if x <= mt:
            return float(s_vals[max(int(np.searchsorted(t_pts, x, side="right")) - 1, 0)])
        return float(sm) if flat_tail else float(sm * np.exp(-tlam * (x - mt)))
    s0 = max(_S(c0), 1e-6)
    g = np.linspace(0.0, float(dc), 120)
    return float(np.trapezoid([min(_S(c0 + x) / s0, 1.0) for x in g], g) / float(dc))


def fit_step3(data):
    cells = data["cells"]
    exp_mo = data["s3_exposure_mo"]
    r_leg = 1000.0 * sum(r["vib_legacy"] for r in exp_mo) / sum(r["legacy_hours"] for r in exp_mo)
    r_dc = 1000.0 * sum(r["vib_dc"] for r in exp_mo) / sum(r["dc_hours"] for r in exp_mo)
    exp26 = [r for r in exp_mo if r["month"] >= 24]
    r_leg_26 = 1000.0 * sum(r["vib_legacy"] for r in exp26) / sum(r["legacy_hours"] for r in exp26)
    r_dc_26 = 1000.0 * sum(r["vib_dc"] for r in exp26) / sum(r["dc_hours"] for r in exp26)

    r_leg_eb, r_dc_eb = {}, {}
    r_leg_fe, r_dc_fe = {}, {}
    for c in cells:
        sub = [r for r in exp_mo if r["cell_id"] == c]
        lh = sum(r["legacy_hours"] for r in sub)
        dh = sum(r["dc_hours"] for r in sub)
        vl = sum(r["vib_legacy"] for r in sub)
        vd = sum(r["vib_dc"] for r in sub)
        r_leg_eb[c] = (1000.0 * vl + 25.0 * r_leg) / (lh + 25.0) if lh > 0 else r_leg
        r_dc_eb[c] = (1000.0 * vd + 25.0 * r_dc) / (dh + 25.0) if dh > 0 else r_dc
        r_leg_fe[c] = (1000.0 * vl / lh) if lh > 100.0 else r_leg
        r_dc_fe[c] = (1000.0 * vd / dh) if dh > 100.0 else r_dc

    rems = data["s3_removals"]
    leg_act = [t for t in data["s3_active_fleet"] if t["tool_generation"] == "LEGACY_PNEUMATIC"]
    a_ev_c, t_ev_c = [r["entry_cyc"] for r in rems], [r["fail_cyc"] for r in rems]
    a_ce_c, t_ce_c = [t["entry_cyc"] for t in leg_act], [t["cum_cyc"] for t in leg_act]
    a_ev_h, t_ev_h = [r["entry_hrs"] for r in rems], [r["fail_hrs"] for r in rems]
    a_ce_h, t_ce_h = [t["entry_hrs"] for t in leg_act], [t["cum_hrs"] for t in leg_act]

    k_lt, eta_lt = _fit_lt_weib(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=True)
    ga_a, ga_sc = _fit_lt_gamma(a_ev_c, t_ev_c, a_ce_c, t_ce_c)
    ln_s, ln_sc = _fit_lt_lognorm(a_ev_c, t_ev_c, a_ce_c, t_ce_c)
    ll_b, ll_al = _fit_lt_loglogis(a_ev_c, t_ev_c, a_ce_c, t_ce_c)
    pwe_k, pwe_r = _fit_lt_pwe(a_ev_c, t_ev_c, a_ce_c, t_ce_c)

    # Recent 2025-2026 CMMS window left-truncated Weibull
    d_25 = dt.date(2025, 1, 1)
    d_26 = dt.date(2026, 12, 31)
    rems_25 = [r for r in rems if r["rem_year"] >= 2025]
    a_ev_25, t_ev_25 = [], []
    for r in rems_25:
        ed = dt.date.fromisoformat(r["entry_date"])
        rd = dt.date.fromisoformat(r["removal_date"])
        if ed < d_25:
            frac = float((d_25 - ed).days) / max(float((rd - ed).days), 1.0)
            a_ev_25.append(r["entry_cyc"] + frac * (r["fail_cyc"] - r["entry_cyc"]))
        else:
            a_ev_25.append(r["entry_cyc"])
        t_ev_25.append(r["fail_cyc"])
    a_ce_25 = []
    for t in leg_act:
        ed = dt.date.fromisoformat(t["entry_date"])
        if ed < d_25:
            frac = float((d_25 - ed).days) / max(float((d_26 - ed).days), 1.0)
            a_ce_25.append(t["entry_cyc"] + frac * (t["cum_cyc"] - t["entry_cyc"]))
        else:
            a_ce_25.append(t["entry_cyc"])
    k_25, eta_25 = _fit_lt_weib(a_ev_25, t_ev_25, a_ce_25, t_ce_c, left_trunc=True)

    def _proj(share_fn, rate_mode="pool"):
        out, shares = {}, {}
        for c in cells:
            sp = data["s3_plan_2027"][c]
            n_tot = sp["legacy_dec_2026"] + sp["dc_dec_2026"]
            leg_c = [t for t in leg_act if t["cell_id"] == c]
            f_leg = sum(share_fn(t, sp) for t in leg_c) / float(n_tot)
            shares[c] = f_leg
            if rate_mode == "eb":
                rl, rd = r_leg_eb[c], r_dc_eb[c]
            elif rate_mode == "fe":
                rl, rd = r_leg_fe[c], r_dc_fe[c]
            elif rate_mode == "pool26":
                rl, rd = r_leg_26, r_dc_26
            else:
                rl, rd = r_leg, r_dc
            out[c] = float(f_leg * rl + (1.0 - f_leg) * rd)
        return out, shares

    gold, gold_shares = _proj(lambda t, sp: _weib_share(t["cum_cyc"], sp["duty_c_2027"], k_lt, eta_lt))
    variants = {
        "V_S3_lt_weibull_cyc": gold,
        "V_S3_lt_gamma_cyc": _proj(lambda t, sp: float(np.trapezoid(
            np.minimum(stats.gamma.sf(t["cum_cyc"] + np.linspace(0, sp["duty_c_2027"], 120), a=ga_a, scale=ga_sc)
                       / max(float(stats.gamma.sf(t["cum_cyc"], a=ga_a, scale=ga_sc)), 1e-12), 1.0),
            np.linspace(0, sp["duty_c_2027"], 120)) / sp["duty_c_2027"]))[0],
        "V_S3_lt_lognorm_cyc": _proj(lambda t, sp: float(np.trapezoid(
            np.minimum(stats.lognorm.sf(t["cum_cyc"] + np.linspace(0, sp["duty_c_2027"], 120), s=ln_s, scale=ln_sc)
                       / max(float(stats.lognorm.sf(t["cum_cyc"], s=ln_s, scale=ln_sc)), 1e-12), 1.0),
            np.linspace(0, sp["duty_c_2027"], 120)) / sp["duty_c_2027"]))[0],
        "V_S3_lt_loglogis_cyc": _proj(lambda t, sp: float(np.trapezoid(
            np.minimum((1.0 / (1.0 + ((t["cum_cyc"] + np.linspace(0, sp["duty_c_2027"], 120)) / ll_al) ** ll_b))
                       / max(1.0 / (1.0 + (t["cum_cyc"] / ll_al) ** ll_b), 1e-12), 1.0),
            np.linspace(0, sp["duty_c_2027"], 120)) / sp["duty_c_2027"]))[0],
        "V_S3_lt_pwe_cyc": _proj(lambda t, sp: _pwe_share(t["cum_cyc"], sp["duty_c_2027"], pwe_k, pwe_r))[0],
        "V_S3_lt_km_cyc": _proj(lambda t, sp: _lt_km_share(a_ev_c, t_ev_c, a_ce_c, t_ce_c, t["cum_cyc"], sp["duty_c_2027"], False, False))[0],
        "V_S3_lt_km_flat": _proj(lambda t, sp: _lt_km_share(a_ev_c, t_ev_c, a_ce_c, t_ce_c, t["cum_cyc"], sp["duty_c_2027"], False, True))[0],
        "V_S3_lt_na_cyc": _proj(lambda t, sp: _lt_km_share(a_ev_c, t_ev_c, a_ce_c, t_ce_c, t["cum_cyc"], sp["duty_c_2027"], True, False))[0],
        "V_S3_eb_cell_rates": _proj(lambda t, sp: _weib_share(t["cum_cyc"], sp["duty_c_2027"], k_lt, eta_lt), "eb")[0],
        "V_S3_cell_fe_poisson": _proj(lambda t, sp: _weib_share(t["cum_cyc"], sp["duty_c_2027"], k_lt, eta_lt), "fe")[0],
        "V_S3_vib_rates_2026": _proj(lambda t, sp: _weib_share(t["cum_cyc"], sp["duty_c_2027"], k_lt, eta_lt), "pool26")[0],
        "V_S3_recent_2526": _proj(lambda t, sp: _weib_share(t["cum_cyc"], sp["duty_c_2027"], k_25, eta_25))[0],
    }

    # Shortcuts
    obs26 = {}
    for c in cells:
        sub = [r for r in exp_mo if r["cell_id"] == c and r["month"] >= 24]
        obs26[c] = 1000.0 * sum(r["vib_legacy"] + r["vib_dc"] for r in sub) / sum(r["legacy_hours"] + r["dc_hours"] for r in sub)

    k_r116, eta_r116 = _fit_lt_weib(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=False)
    k_nolt_c, eta_nolt_c = _fit_lt_weib(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=False)
    k_lth, eta_lth = _fit_lt_weib(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=True)

    shortcuts = dict(
        direct=obs26,
        rigorous=_proj(lambda t, sp: _weib_share(t["cum_hrs"], sp["duty_h_2027"], k_r116, eta_r116))[0],
        ofs=_proj(lambda t, sp: _weib_share(t["cum_cyc"], sp["duty_c_2027"], k_nolt_c, eta_nolt_c))[0],
        cutoff=_proj(lambda t, sp: _weib_share(t["cum_hrs"], sp["duty_h_2027"], k_lth, eta_lth))[0],
        over={c: float(r_dc) for c in cells},
    )
    meta = dict(
        r_legacy=r_leg, r_dc=r_dc,
        k_lt=k_lt, eta_lt=eta_lt,
        k_r116=k_r116, eta_r116=eta_r116,
        k_nolt_c=k_nolt_c, eta_nolt_c=eta_nolt_c,
        k_lth=k_lth, eta_lth=eta_lth,
        leg_shares=gold_shares,
        f3_fleet25_n=len(data["s3_active_dec25"]),
        obs26=obs26,
    )
    return gold, variants, meta, shortcuts


# =============================================================================
# OUT-OF-TIME 2026 FALSIFICATION (F1, F2, F3 - ZERO 2027 TARGET OBSERVED)
# =============================================================================

def compute_falsification(data):
    cells = data["cells"]
    n_c = len(cells)
    d = data["s1_arrays"]
    mk_tr = (d["yr"] <= 2025)
    mk_26 = (d["yr"] == 2026)

    c_tr, xa_tr, xb_tr, id_tr, hk_tr, y_tr = (
        d["c_idx"][mk_tr], d["x_a"][mk_tr], d["x_b"][mk_tr], d["is_dual"][mk_tr], d["hrs_k"][mk_tr], d["y"][mk_tr]
    )
    _, bn_tr = _fit_fe_poisson_slope(c_tr, xa_tr, hk_tr, y_tr, n_c)
    s2e_tr = 0.5 * float(np.var(xa_tr[id_tr] - xb_tr[id_tr], ddof=1))
    dm_tr = np.concatenate([xa_tr[c_tr == ci] - np.mean(xa_tr[c_tr == ci]) for ci in range(n_c)])
    vt_tr = float(np.var(dm_tr, ddof=n_c))
    b_rc_tr = bn_tr / max((vt_tr - s2e_tr) / vt_tr, 0.1)
    xbar_tr = np.where(id_tr, 0.5 * (xa_tr + xb_tr), xa_tr)
    _, b_ofs_tr = _fit_fe_poisson_slope(c_tr, xbar_tr, hk_tr, y_tr, n_c)
    _, b_cut_tr = _fit_fe_poisson_slope(c_tr[id_tr], xbar_tr[id_tr], hk_tr[id_tr], y_tr[id_tr], n_c)

    def _f1(b_hat):
        sq, ae = [], []
        for ci in range(n_c):
            m1 = (c_tr == ci)
            m2 = (d["c_idx"][mk_26] == ci)
            r_tr = float(np.sum(y_tr[m1]) / np.sum(hk_tr[m1]))
            dx = float(np.mean(d["x_a"][mk_26][m2]) - np.mean(xa_tr[m1]))
            r_act = float(np.sum(d["y"][mk_26][m2]) / np.sum(d["hrs_k"][mk_26][m2]))
            diff = r_tr * np.exp(b_hat * dx) - r_act
            sq.append(diff * diff)
            ae.append(abs(diff))
        return float(np.mean(sq)), float(np.mean(ae))

    f1_raw = dict(golden=_f1(b_rc_tr), direct=_f1(0.0), rigorous=_f1(bn_tr), ofs=_f1(b_ofs_tr), cutoff=_f1(b_cut_tr), over=_f1(b_rc_tr * 1.55))
    f1_mse = {k: v[0] for k, v in f1_raw.items()}
    f1_mae = {k: v[1] for k, v in f1_raw.items()}

    # F2: 2022-2025 cert survival -> 2026 observed badge-roster exit fraction
    q_tr, q_pool_tr = _fit_s2_attrition_certs(data, max_month=23)
    obs_ex = {}
    for c in cells:
        o25 = {st["operator_id"] for st in data["s2_dec25_active"][c]}
        o26 = {st["operator_id"] for st in data["s2_dec26_active"][c]}
        obs_ex[c] = float(len(o25 - o26)) / max(float(len(o25)), 1.0)

    def _f2(mode):
        sq, ae = [], []
        for c in cells:
            if mode in ("direct", "rigorous"):
                pred = 0.0
            elif mode == "golden":
                pred = float(q_tr[c])
            elif mode == "ofs":
                pred = float(q_pool_tr)
            elif mode == "cutoff":
                pred = 0.22 if q_tr[c] >= 0.35 else 0.0
            else:
                pred = min(float(q_tr[c]) * 1.65 + 0.14, 0.85)
            diff = pred - obs_ex[c]
            sq.append(diff * diff)
            ae.append(abs(diff))
        return float(np.mean(sq)), float(np.mean(ae))

    f2_raw = {k: _f2(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    f2_mse = {k: v[0] for k, v in f2_raw.items()}
    f2_mae = {k: v[1] for k, v in f2_raw.items()}

    # F3: 2024-2025 CMMS removals + Dec-2025 active fleet -> 2026 per-cell removal fractions
    rems_tr = [r for r in data["s3_removals"] if r["rem_year"] <= 2025]
    act_25 = data["s3_active_dec25"]
    a_ev_c, t_ev_c = [r["entry_cyc"] for r in rems_tr], [r["fail_cyc"] for r in rems_tr]
    a_ce_c, t_ce_c = [t["entry_cyc"] for t in act_25], [t["cyc_dec25"] for t in act_25]
    a_ev_h, t_ev_h = [r["entry_hrs"] for r in rems_tr], [r["fail_hrs"] for r in rems_tr]
    a_ce_h, t_ce_h = [t["entry_hrs"] for t in act_25], [t["hrs_dec25"] for t in act_25]

    k_g, e_g = _fit_lt_weib(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=True)
    k_r, e_r = _fit_lt_weib(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=False)
    k_o, e_o = _fit_lt_weib(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=False)
    k_c, e_c = _fit_lt_weib(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=True)

    def _f3(mode):
        sq = []
        for c in cells:
            sub = [t for t in act_25 if t["cell_id"] == c]
            if not sub:
                continue
            obs = float(np.mean([1.0 if t["failed_in_2026"] else 0.0 for t in sub]))
            if mode == "direct":
                pred = 0.0
            elif mode == "golden":
                pred = float(np.mean([1.0 - np.exp(-(((t["cyc_dec25"] + t["cyc_2026"]) / e_g) ** k_g - (t["cyc_dec25"] / e_g) ** k_g)) for t in sub]))
            elif mode == "rigorous":
                pred = float(np.mean([1.0 - np.exp(-(((t["hrs_dec25"] + t["hrs_2026"]) / e_r) ** k_r - (t["hrs_dec25"] / e_r) ** k_r)) for t in sub]))
            elif mode == "ofs":
                pred = float(np.mean([1.0 - np.exp(-(((t["cyc_dec25"] + t["cyc_2026"]) / e_o) ** k_o - (t["cyc_dec25"] / e_o) ** k_o)) for t in sub]))
            elif mode == "cutoff":
                pred = float(np.mean([1.0 - np.exp(-(((t["hrs_dec25"] + t["hrs_2026"]) / e_c) ** k_c - (t["hrs_dec25"] / e_c) ** k_c)) for t in sub]))
            else:
                pred = 1.0
            sq.append((pred - obs) ** 2)
        mse = float(np.mean(sq))
        return mse, float(np.sqrt(mse))

    f3_raw = {k: _f3(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    f3_mse = {k: v[0] for k, v in f3_raw.items()}
    f3_rmse = {k: v[1] for k, v in f3_raw.items()}

    comp = {k: float((f1_mse[k] / max(f1_mse["golden"], 1e-8) + f2_mse[k] / max(f2_mse["golden"], 1e-8) + f3_mse[k] / max(f3_mse["golden"], 1e-8)) / 3.0)
            for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    return dict(
        f1_mse=f1_mse, f2_mse=f2_mse, f3_mse=f3_mse,
        f1_mae=f1_mae, f2_mae=f2_mae, f3_rmse=f3_rmse,
        composite_ratio=comp,
    )


def primary_channel(s1_v, s2_v, s3_v):
    vals = [
        ("Musculoskeletal Overexertion", s1_v),
        ("Cognitive Assembly Error", s2_v),
        ("Hand-Arm Tooling", s3_v),
    ]
    return max(vals, key=lambda x: x[1])[0]


def run_all(target_dir=TARGET_DIR):
    data = load_target_data(target_dir)
    cells = data["cells"]
    s1_gold, s1_vars, s1_meta, s1_sh = fit_step1(data)
    s2_gold, s2_vars, s2_meta, s2_sh = fit_step2(data)
    s3_gold, s3_vars, s3_meta, s3_sh = fit_step3(data)

    def combine(a, b, d):
        return {c: float(a[c] + b[c] + d[c]) for c in cells}

    gold_tot = combine(s1_gold, s2_gold, s3_gold)
    gold_tiers = {c: (gold_tot[c] >= THRESHOLD_RATE) for c in cells}
    gold_ch = {c: primary_channel(s1_gold[c], s2_gold[c], s3_gold[c]) for c in cells}

    variants = {}
    for k1, v1 in s1_vars.items():
        variants[k1] = dict(s1=v1, s2=s2_gold, s3=s3_gold, tot=combine(v1, s2_gold, s3_gold))
    for k2, v2 in s2_vars.items():
        if k2 != "V_S2_cert_surv_exp":
            variants[k2] = dict(s1=s1_gold, s2=v2, s3=s3_gold, tot=combine(s1_gold, v2, s3_gold))
    for k3, v3 in s3_vars.items():
        if k3 != "V_S3_lt_weibull_cyc":
            variants[k3] = dict(s1=s1_gold, s2=s2_gold, s3=v3, tot=combine(s1_gold, s2_gold, v3))

    # 4 Joint cross-combinations
    for jk, k1, k2, k3 in [
        ("V_J1_gh_km_gamma", "V_S1_gh_eiv_mle", "V_S2_badge_km_eom", "V_S3_lt_gamma_cyc"),
        ("V_J2_simex_joint_km", "V_S1_simex_rat", "V_S2_joint_surv_eom", "V_S3_lt_km_cyc"),
        ("V_J3_wald_power_ln", "V_S1_cell_yr_wald", "V_S2_power_curve", "V_S3_lt_lognorm_cyc"),
        ("V_J4_repiv_rec_pwe", "V_S1_rep_iv", "V_S2_recent_24m", "V_S3_lt_pwe_cyc"),
    ]:
        variants[jk] = dict(s1=s1_vars[k1], s2=s2_vars[k2], s3=s3_vars[k3], tot=combine(s1_vars[k1], s2_vars[k2], s3_vars[k3]))

    # Full Cartesian cross-product invariance check (designations + primary channels!)
    n_combos, n_flips, n_ch_flips = 0, 0, 0
    min_cart_margin = 999.0
    for v1 in s1_vars.values():
        for v2 in s2_vars.values():
            for v3 in s3_vars.values():
                n_combos += 1
                tot = combine(v1, v2, v3)
                tiers = {c: (tot[c] >= THRESHOLD_RATE) for c in cells}
                if tiers != gold_tiers:
                    n_flips += 1
                for c in cells:
                    min_cart_margin = min(min_cart_margin, abs(tot[c] - THRESHOLD_RATE))
                    if tiers[c] and primary_channel(v1[c], v2[c], v3[c]) != gold_ch[c]:
                        n_ch_flips += 1

    # Lattice & routes
    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]
    lattice = {
        "S1": dict(s1=r1, s2=s2_gold, s3=s3_gold, tot=combine(r1, s2_gold, s3_gold)),
        "S2": dict(s1=s1_gold, s2=r2, s3=s3_gold, tot=combine(s1_gold, r2, s3_gold)),
        "S3": dict(s1=s1_gold, s2=s2_gold, s3=r3, tot=combine(s1_gold, s2_gold, r3)),
        "S1+S2": dict(s1=r1, s2=r2, s3=s3_gold, tot=combine(r1, r2, s3_gold)),
        "S1+S3": dict(s1=r1, s2=s2_gold, s3=r3, tot=combine(r1, s2_gold, r3)),
        "S2+S3": dict(s1=s1_gold, s2=r2, s3=r3, tot=combine(s1_gold, r2, r3)),
        "S1+S2+S3": dict(s1=r1, s2=r2, s3=r3, tot=combine(r1, r2, r3)),
    }
    routes = {
        "direct": dict(s1=d1, s2=d2, s3=d3, tot=combine(d1, d2, d3)),
        "rigorous": dict(s1=r1, s2=r2, s3=r3, tot=combine(r1, r2, r3)),
        "cutoff": dict(s1=s1_sh["cutoff"], s2=s2_sh["cutoff"], s3=s3_sh["cutoff"], tot=combine(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])),
        "generous": dict(s1=s1_sh["over"], s2=s2_sh["over"], s3=d3, tot=combine(s1_sh["over"], s2_sh["over"], d3)),
        "ofs_S1": dict(s1=s1_sh["ofs"], s2=s2_gold, s3=s3_gold, tot=combine(s1_sh["ofs"], s2_gold, s3_gold)),
        "ofs_S2": dict(s1=s1_gold, s2=s2_sh["ofs"], s3=s3_gold, tot=combine(s1_gold, s2_sh["ofs"], s3_gold)),
        "ofs_S3": dict(s1=s1_gold, s2=s2_gold, s3=s3_sh["ofs"], tot=combine(s1_gold, s2_gold, s3_sh["ofs"])),
    }

    fal = compute_falsification(data)
    return dict(
        data=data,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold, gold_tot=gold_tot,
        gold_channels=gold_ch,
        s1_meta=s1_meta, s2_meta=s2_meta, s3_meta=s3_meta,
        s1_vars=s1_vars, s2_vars=s2_vars, s3_vars=s3_vars,
        variants=variants,
        cartesian=dict(n_combos=n_combos, n_flips=n_flips, n_channel_flips=n_ch_flips, min_margin=float(min_cart_margin)),
        lattice=lattice, routes=routes, falsification=fal,
    )


if __name__ == "__main__":
    res = run_all()
    print("=== BLIND analysis.py (ag_task5 v4) ===")
    for c in sorted(res["data"]["cells"], key=lambda x: res["gold_tot"][x], reverse=True):
        des = "REDESIGN" if res["gold_tot"][c] >= THRESHOLD_RATE else "MONITORING"
        ch = res["gold_channels"][c] if des == "REDESIGN" else "-"
        print(f"  {c:8s}: S1={res['s1_gold'][c]:5.2f} | S2={res['s2_gold'][c]:5.2f} | S3={res['s3_gold'][c]:5.2f} | TOT={res['gold_tot'][c]:5.2f} ({des:10s}) primary={ch}")
    print("Cartesian:", res["cartesian"])
    print("Falsification composite:", {k: round(v, 3) for k, v in res["falsification"]["composite_ratio"].items()})
