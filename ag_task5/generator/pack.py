#!/usr/bin/env python3
"""Generate all 15 structured/spreadsheet raw operational files for ag_task5 v3.

Strict relational integrity, daily-grain physics, and operational realism:
- Zero pre-computed stump features (no fatigue_stock, streak, cum_shifts, attrition_rate, weibull_surv, daily_tonnes).
- 100% cross-file operator_id, part_sku, tool_id, and cell_id relational integrity:
  - Unified daily badge shifts drive BOTH Step 1 (MES work orders + EHS MSD incidents) and Step 2 (QA defects).
  - Every operator in badge_shift_attendance_log_2024_2026.csv has cert_issue_date <= first_shift_date in
    training_qualification_register_2026.csv.
  - Every attended operator shift day has sum(MES order_hours) == shift_hours (7.25-8.75 h, ZERO >24 h days!)
    and sum(units_assembled * part_mass_kg) / 1000 reproducing core.py daily lifted tonnage w to < 0.004 t.
  - Every EHS MSD incident and QA defect is dated strictly on an actual attended shift date of that operator on that cell.
  - Tooling monthly hours in cell_tooling_exposure_2024_2026.csv reconcile 1:1 with badge shift hours.
  - Active serialized tools in cell_tool_fleet_register_2026.csv and completed removals in
    tool_overhaul_and_failure_log_2022_2026.csv preserve exact pre/post-2026-01-01 date boundaries.
  - Authentic mid-batch interleaved exact duplicate replay rows on both large CSVs (>120k rows each).
  - Uniform ISO YYYY-MM-DD dates; OOXML workbooks scrubbed via postprocess.py.
"""
import calendar
import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

CET = ZoneInfo("Europe/Stockholm")
LEGACY_MAP = {c: core.CELL_META[c]["legacy"] for c in core.CELLS}
BASE_2024 = dt.date(2024, 1, 1)
BASE_2027 = dt.date(2027, 1, 1)


def _is_se_workday(d):
    return d.weekday() < 5 and d not in core.SE_SHUTDOWNS


def _snap_se_workday(d, min_date=dt.date(2017, 1, 2), max_date=dt.date(2026, 12, 30)):
    if d > max_date:
        d = max_date
    if d < min_date:
        d = min_date
    for step in range(12):
        cand_f = d + dt.timedelta(days=step)
        if min_date <= cand_f <= max_date and _is_se_workday(cand_f):
            return cand_f
        cand_b = d - dt.timedelta(days=step)
        if min_date <= cand_b <= max_date and _is_se_workday(cand_b):
            return cand_b
    return d


def _cell_code_for_month(cell, m_idx):
    return LEGACY_MAP[cell] if m_idx in (0, 1, 2) else cell


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _interleave_duplicates(rows, n_dups, rng):
    if n_dups <= 0 or not rows:
        return rows
    n = len(rows)
    pick_idx = sorted(rng.choice(n, size=min(n_dups, n), replace=False).tolist())
    inserts = {}
    for idx in pick_idx:
        pos = min(n - 1, idx + int(rng.integers(1, 19)))
        inserts.setdefault(pos, []).append(rows[idx])
    out = []
    for i, r in enumerate(rows):
        out.append(r)
        if i in inserts:
            out.extend(inserts[i])
    return out


def _style_sheet(ws):
    hdr_fill = PatternFill("solid", fgColor="1F3864")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111111")
    for col_i in range(1, ws.max_column + 1):
        c = ws.cell(row=1, column=col_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
    for r_i in range(2, ws.max_row + 1):
        for col_i in range(1, ws.max_column + 1):
            ws.cell(row=r_i, column=col_i).font = body_font
    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 12), 40)
    ws.freeze_panes = "A2"


def generate_pack(out_dir, seed=core.SEED):
    os.makedirs(out_dir, exist_ok=True)
    world = core.simulate_world(seed)
    rng = np.random.default_rng(seed + 505)

    # 1. cell_code_crosswalk.csv
    _write_csv(
        os.path.join(out_dir, "cell_code_crosswalk.csv"),
        ["legacy_cell_code", "canonical_cell_code", "cell_name", "effective_cutover_date"],
        [[LEGACY_MAP[c], c, core.CELL_META[c]["name"], "2024-04-01"] for c in core.CELLS],
    )

    # 2. part_sku_engineering_specs.csv
    _write_csv(
        os.path.join(out_dir, "part_sku_engineering_specs.csv"),
        ["part_sku", "product_family", "part_mass_kg", "unit_length_cm", "nominal_units_per_hour", "fastener_count"],
        [
            [
                s["part_sku"], s["product_family"], f"{s['part_mass_kg']:.2f}",
                f"{round(s['reach_depth_cm'] * 0.85, 1):.1f}",
                f"{s['units_per_hour']:.2f}", s["fastener_count"],
            ]
            for s in world["skus"]
        ],
    )

    # Group SKUs by mass tier for authentic cell work-order allocation
    skus_by_tier = {"LIGHT": [], "MOD": [], "HEAVY": []}
    for s in world["skus"]:
        skus_by_tier[s["_tier"]].append(s)
    tier_for_cell = {
        c: ("LIGHT" if core.CELL_META[c]["s1_sku_tier"] in ("LIGHT", "MOD_LIGHT") else core.CELL_META[c]["s1_sku_tier"])
        for c in core.CELLS
    }

    # Find each operator's earliest attended shift date so cert_issue_date <= first_shift_date strictly!
    op_first_shift = {}
    for rec in world["op_seqs"]:
        if len(rec["day_ords"]) > 0:
            d_first = BASE_2024 + dt.timedelta(days=int(rec["day_ords"][0]))
            oid = rec["operator_id"]
            if oid not in op_first_shift or d_first < op_first_shift[oid]:
                op_first_shift[oid] = d_first

    # 3. training_qualification_register_2026.csv
    cert_raw = []
    for x in world["s2_certs"]:
        cm_idx = x["cert_month"]
        y = 2024 + (cm_idx // 12)
        mo = (cm_idx % 12) + 1
        d1 = dt.date(y, mo, 1)
        # Keep cert date strictly inside (y, mo) and <= operator's first shift date
        d_cap = dt.date(y, mo, calendar.monthrange(y, mo)[1])
        fs = op_first_shift.get(x["operator_id"])
        if fs is not None and fs.year == y and fs.month == mo:
            d_cap = min(d_cap, fs)
        # First Swedish business day in [d1, d_cap]; if none (e.g., first shift falls on day 1-2 weekend), use d_cap (never a shutdown holiday!)
        c_date = None
        for k in range((d_cap - d1).days + 1):
            cand = d1 + dt.timedelta(days=k)
            if _is_se_workday(cand):
                c_date = cand
                break
        if c_date is None:
            c_date = d_cap if d_cap not in core.SE_SHUTDOWNS else (d_cap + dt.timedelta(days=1))
        if fs is not None and c_date > fs:
            c_date = fs
        cert_raw.append((c_date, x["operator_id"], x["cell_id"]))
    cert_raw.sort(key=lambda t: (t[0], t[1]))
    cert_rows = [
        [f"CERT-{d.year}-{i:04d}", oid, cid, d.isoformat(), "CERTIFIED"]
        for i, (d, oid, cid) in enumerate(cert_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "training_qualification_register_2026.csv"),
        ["cert_id", "operator_id", "cell_id", "cert_issue_date", "cert_status"],
        cert_rows,
    )

    # 4. badge_shift_attendance_log_2024_2026.csv, 5. mes_work_order_executions_2024_2026.csv,
    #    6. ehs_ergonomic_incident_log_2024_2026.csv (ALL on unified daily shifts!)
    shift_raw = []   # (date_obj, c_code, oid, shift_code, sh_h)
    mes_raw = []     # (date_obj, c_code, oid, part_sku, units, order_hours)
    ehs_raw = []     # (date_obj, c_code, oid, body_region, sev, lost_time)
    op_month_dates = {}  # (m, c, oid) -> list of (date_obj, sh_h)

    body_regions = ["LUMBAR_LOWER_BACK", "SHOULDER_ROTATOR", "UPPER_BACK_TRAPEZIUS", "WRIST_FOREARM"]
    body_probs = [0.44, 0.28, 0.16, 0.12]
    sev_tiers = ["FIRST_AID_MODIFIED", "MEDICAL_TREATMENT", "RESTRICTED_DUTY"]
    sev_probs = [0.54, 0.30, 0.16]

    for rec in world["op_seqs"]:
        c = rec["cell_id"]
        oid = rec["operator_id"]
        pool = skus_by_tier[tier_for_cell[c]]
        n_pool = len(pool)

        for idx_s in range(len(rec["day_ords"])):
            d_ord = int(rec["day_ords"][idx_s])
            m = int(rec["months"][idx_s])
            sh_h = float(rec["hours"][idx_s])
            w_t = float(rec["w"][idx_s])
            n_inc = int(rec["incidents"][idx_s])

            d_obj = BASE_2024 + dt.timedelta(days=d_ord)
            c_code = _cell_code_for_month(c, m)
            sc = "DAY_0700" if ((idx_s + m) % 3 != 0) else "LATE_1500"
            shift_raw.append((d_obj, c_code, oid, sc, sh_h))
            op_month_dates.setdefault((m, c, oid), []).append((d_obj, sh_h))

            # Partition shift into 1 or 2 realistic MES work orders matching w_t (tonnes) and sh_h (hours)
            target_kg = w_t * 1000.0
            if rng.random() < 0.45 and n_pool >= 2:
                i1, i2 = rng.choice(n_pool, size=2, replace=False).tolist()
                s1, s2 = pool[i1], pool[i2]
                frac1 = float(rng.uniform(0.38, 0.62))
                h1 = round(sh_h * frac1, 2)
                h2 = round(sh_h - h1, 2)
                kg1 = target_kg * frac1
                u1 = max(1, int(round(kg1 / s1["part_mass_kg"])))
                rem_kg = max(s2["part_mass_kg"], target_kg - u1 * s1["part_mass_kg"])
                u2 = max(1, int(round(rem_kg / s2["part_mass_kg"])))
                mes_raw.append((d_obj, c_code, oid, s1["part_sku"], u1, h1))
                mes_raw.append((d_obj, c_code, oid, s2["part_sku"], u2, h2))
            else:
                s1 = pool[int(rng.integers(0, n_pool))]
                u1 = max(1, int(round(target_kg / s1["part_mass_kg"])))
                mes_raw.append((d_obj, c_code, oid, s1["part_sku"], u1, sh_h))

            had_lost = False
            for k_inc in range(n_inc):
                sev = str(rng.choice(sev_tiers, p=sev_probs))
                if k_inc > 0 and sev == "RESTRICTED_DUTY":
                    sev = "FIRST_AID_MODIFIED"
                if sev == "RESTRICTED_DUTY":
                    if had_lost:
                        sev = "FIRST_AID_MODIFIED"
                    else:
                        had_lost = True
                ehs_raw.append((
                    d_obj, c_code, oid,
                    str(rng.choice(body_regions, p=body_probs)),
                    sev,
                    "YES" if sev == "RESTRICTED_DUTY" else "NO",
                ))

    shift_raw.sort(key=lambda x: (x[0], x[2], x[1]))
    shift_rows = [
        [f"SHF-{d.year}-{i:06d}", d.isoformat(), cc, oid, sc, f"{sh_h:.2f}"]
        for i, (d, cc, oid, sc, sh_h) in enumerate(shift_raw, start=1)
    ]
    shift_rows_messy = _interleave_duplicates(shift_rows, 215, rng)
    _write_csv(
        os.path.join(out_dir, "badge_shift_attendance_log_2024_2026.csv"),
        ["shift_id", "shift_date", "cell_id", "operator_id", "shift_code", "shift_hours"],
        shift_rows_messy,
    )

    mes_raw.sort(key=lambda x: (x[0], x[2], x[3]))
    mes_rows = [
        [f"WO-{d.year}-{i:06d}", d.isoformat(), cc, oid, sku, up, f"{ph:.2f}"]
        for i, (d, cc, oid, sku, up, ph) in enumerate(mes_raw, start=1)
    ]
    mes_rows_messy = _interleave_duplicates(mes_rows, 190, rng)
    _write_csv(
        os.path.join(out_dir, "mes_work_order_executions_2024_2026.csv"),
        ["order_id", "work_date", "cell_id", "operator_id", "part_sku", "units_assembled", "order_hours"],
        mes_rows_messy,
    )

    ehs_raw.sort(key=lambda x: (x[0], x[2], x[1]))
    ehs_rows = [
        [f"EHS-{d.year}-{i:05d}", d.isoformat(), cc, oid, br, sev, lt]
        for i, (d, cc, oid, br, sev, lt) in enumerate(ehs_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "ehs_ergonomic_incident_log_2024_2026.csv"),
        ["incident_id", "incident_date", "cell_id", "operator_id", "body_region", "severity_tier", "lost_time_case"],
        ehs_rows,
    )

    # 7. qa_assembly_defect_log_2024_2026.csv (dated strictly on actual attended shifts!)
    qa_raw = []
    defect_types = ["MISSING_FASTENER", "WRONG_POLARITY", "TORQUE_SEQUENCE_SKIP", "MISSED_HARNESS_CLIP"]
    defect_probs = [0.34, 0.22, 0.26, 0.18]
    for r in world["s2_monthly"]:
        n_def = int(r["defects"])
        if n_def <= 0:
            continue
        m, c, oid = r["month"], r["cell_id"], r["operator_id"]
        c_code = _cell_code_for_month(c, m)
        sh_list = op_month_dates[(m, c, oid)]
        wts = np.array([hh for _, hh in sh_list], dtype=float)
        wts = wts / np.sum(wts)
        picks = rng.choice(len(sh_list), size=n_def, replace=True, p=wts)
        for idx_d in picks.tolist():
            qa_raw.append((
                sh_list[idx_d][0], c_code, oid,
                str(rng.choice(defect_types, p=defect_probs)),
                int(rng.integers(8, 38)),
            ))
    qa_raw.sort(key=lambda x: (x[0], x[2], x[1]))
    qa_rows = [
        [f"QAD-{d.year}-{i:05d}", d.isoformat(), cc, oid, dt_t, rw]
        for i, (d, cc, oid, dt_t, rw) in enumerate(qa_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "qa_assembly_defect_log_2024_2026.csv"),
        ["defect_id", "defect_date", "cell_id", "operator_id", "defect_type", "rework_minutes"],
        qa_rows,
    )

    # 8. cell_tool_fleet_register_2026.csv (active serialized tools as of 2026-12-31, right-censored!)
    end_2026 = dt.date(2026, 12, 31)
    fleet_rows = []
    st_idx_map = {c: 0 for c in core.CELLS}
    for t in world["s3_active_fleet"]:
        c = t["cell_id"]
        st_idx_map[c] += 1
        raw_inst = end_2026 - dt.timedelta(days=max(2, int(round(t["install_yr_ago"] * 365.25))))
        # Preserve exact 2025-12-31 vs 2026-01-01 boundary for out-of-time 2026 F3!
        if t["install_yr_ago"] > 1.0:
            inst_d = _snap_se_workday(raw_inst, min_date=dt.date(2019, 1, 2), max_date=dt.date(2025, 12, 30))
        else:
            inst_d = _snap_se_workday(raw_inst, min_date=dt.date(2026, 1, 2), max_date=dt.date(2026, 12, 30))
        fleet_rows.append([
            t["tool_serial_id"], c, t["tool_generation"], inst_d.isoformat(),
            f"{t['cum_hours']:.1f}", f"{c}-ST{st_idx_map[c]:02d}", "ACTIVE",
        ])
    fleet_rows.sort(key=lambda r: (r[1], r[0]))
    _write_csv(
        os.path.join(out_dir, "cell_tool_fleet_register_2026.csv"),
        ["tool_id", "cell_id", "tool_generation", "install_date", "cumulative_operating_hours", "station_code", "fleet_status"],
        fleet_rows,
    )

    # 9. tool_overhaul_and_failure_log_2022_2026.csv (completed legacy pneumatic wear-out removals)
    rem_reasons = ["VANE_MOTOR_WEAR", "CLUTCH_TORQUE_DRIFT", "ROTOR_BEARING_SEIZURE", "HAMMER_CAGE_FATIGUE"]
    rem_probs = [0.36, 0.28, 0.20, 0.16]
    rem_raw = []
    for r in world["s3_removals"]:
        raw_rem = end_2026 - dt.timedelta(days=max(2, int(round(r["removal_yr_ago"] * 365.25))))
        if r["removal_yr_ago"] < 1.0:
            rem_d = _snap_se_workday(raw_rem, min_date=dt.date(2026, 1, 2), max_date=dt.date(2026, 12, 30))
        else:
            rem_d = _snap_se_workday(raw_rem, min_date=dt.date(2022, 1, 3), max_date=dt.date(2025, 12, 30))
        life_days = max(35, int(round((r["install_yr_ago"] - r["removal_yr_ago"]) * 365.25)))
        raw_inst = rem_d - dt.timedelta(days=life_days)
        if r["install_yr_ago"] > 1.0:
            inst_d = _snap_se_workday(raw_inst, min_date=dt.date(2017, 1, 2), max_date=min(dt.date(2025, 12, 30), rem_d - dt.timedelta(days=20)))
        else:
            inst_d = _snap_se_workday(raw_inst, min_date=dt.date(2026, 1, 2), max_date=rem_d - dt.timedelta(days=20))
        rem_c_code = LEGACY_MAP[r["cell_id"]] if rem_d < dt.date(2024, 4, 1) else r["cell_id"]
        rem_raw.append((
            rem_d, r["tool_serial_id"], rem_c_code, inst_d.isoformat(),
            rem_d.isoformat(), str(rng.choice(rem_reasons, p=rem_probs)), f"{r['life_hours']:.1f}",
        ))
    rem_raw.sort(key=lambda x: (x[0], x[1]))
    rem_rows = [
        [f"REM-{x[0].year}-{i:04d}", x[1], x[2], x[3], x[4], x[5], x[6]]
        for i, x in enumerate(rem_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "tool_overhaul_and_failure_log_2022_2026.csv"),
        ["removal_id", "tool_id", "cell_id", "install_date", "removal_date", "removal_reason", "hours_at_removal"],
        rem_rows,
    )

    # 10. cell_tooling_exposure_2024_2026.csv & 11. tool_vibration_incident_log_2024_2026.csv
    exp_rows = []
    vib_raw = []
    active_ops_cm = {}
    for (m, c, oid), dl in op_month_dates.items():
        active_ops_cm.setdefault((m, c), []).append((oid, [d for d, _ in dl]))

    for r in world["s3_tool_monthly"]:
        m, c = r["month"], r["cell_id"]
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        c_code = _cell_code_for_month(c, m)
        lh_val = 0.0 if abs(r["legacy_hours"]) < 1e-6 else max(0.0, float(r["legacy_hours"]))
        dh_val = 0.0 if abs(r["dc_hours"]) < 1e-6 else max(0.0, float(r["dc_hours"]))
        exp_rows.append([f"{y:04d}-{mo:02d}", c_code, f"{lh_val:.2f}", f"{dh_val:.2f}"])

        ops_pool = active_ops_cm[(m, c)]
        for gen_label, cnt, v_mu in [
            ("LEGACY_PNEUMATIC", int(r["legacy_incidents"]), 6.8),
            ("DC_NUTRUNNER", int(r["dc_incidents"]), 2.4),
        ]:
            for _ in range(cnt):
                oid, dlist = ops_pool[int(rng.integers(0, len(ops_pool)))]
                d_obj = dlist[int(rng.integers(0, len(dlist)))]
                trig_ms2 = round(float(np.clip(rng.normal(v_mu, 0.85), 1.2, 11.5)), 2)
                vib_raw.append((d_obj, c_code, gen_label, oid, f"{trig_ms2:.2f}"))

    _write_csv(
        os.path.join(out_dir, "cell_tooling_exposure_2024_2026.csv"),
        ["year_month", "cell_id", "legacy_pneumatic_hours", "dc_nutrunner_hours"],
        exp_rows,
    )
    vib_raw.sort(key=lambda x: (x[0], x[3], x[1]))
    vib_rows = [
        [f"VIB-{d.year}-{i:05d}", d.isoformat(), cc, gl, oid, tv]
        for i, (d, cc, gl, oid, tv) in enumerate(vib_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "tool_vibration_incident_log_2024_2026.csv"),
        ["vib_event_id", "event_date", "cell_id", "tool_generation", "operator_id", "vibration_trigger_ms2"],
        vib_rows,
    )

    # 12. production_schedule_and_staffing_2027.xlsx
    wb1 = openpyxl.Workbook()
    ws_tgt = wb1.active
    ws_tgt.title = "2027_Cell_Targets"
    ws_tgt.append([
        "cell_id", "cell_name", "planned_hours_2027", "planned_seats_2027",
        "active_seats_dec_2026", "planned_rotation_code",
    ])
    for c in core.CELLS:
        cm = core.CELL_META[c]
        # Exact identity: planned_hours_2027 == planned_seats_2027 * sum(2027_Crew_Shift_Calendar.planned_shift_hours)
        exact_hrs_27 = float(int(cm["s2_seats_2027"]) * float(np.sum(world["s1_plan_2027"][c]["hours"])))
        ws_tgt.append([
            c, cm["name"], exact_hrs_27, int(cm["s2_seats_2027"]),
            int(len(world["s2_dec2026_active"][c])), cm["s1_rot_2027"],
        ])
    _style_sheet(ws_tgt)

    ws_cal = wb1.create_sheet("2027_Crew_Shift_Calendar")
    ws_cal.append(["cell_id", "shift_date", "planned_shift_hours"])
    for c in core.CELLS:
        plan_c = world["s1_plan_2027"][c]
        for d_off, sh_h in zip(plan_c["days"], plan_c["hours"]):
            d_obj = BASE_2027 + dt.timedelta(days=int(d_off))
            ws_cal.append([c, d_obj.isoformat(), float(sh_h)])
    _style_sheet(ws_cal)

    # 2027_SKU_Production_Mix: varied realistic order-hour splits & clean 1-dp planned_units_per_shift
    ws_mix = wb1.create_sheet("2027_SKU_Production_Mix")
    ws_mix.append(["cell_id", "part_sku", "planned_order_hours_per_shift", "planned_units_per_shift"])
    cell_hour_splits = [
        [3.25, 2.50, 2.25], [2.75, 2.75, 2.50], [3.50, 2.50, 2.00],
        [3.00, 2.75, 2.25], [2.50, 3.00, 2.50], [3.25, 2.75, 2.00], [2.75, 3.00, 2.25],
    ]
    for ci, c in enumerate(core.CELLS):
        cm = core.CELL_META[c]
        pool = skus_by_tier[tier_for_cell[c]]
        chosen = [pool[(ci * 2 + k) % len(pool)] for k in range(3)]
        hrs_split = cell_hour_splits[ci]
        tgt_kg = cm["s1_w_target"] * 1000.0
        u_vals = []
        kg_used = 0.0
        for k, (sk, hh) in enumerate(zip(chosen, hrs_split)):
            if k < 2:
                uk = round((tgt_kg * (hh / 8.0)) / sk["part_mass_kg"], 1)
                kg_used += uk * sk["part_mass_kg"]
                u_vals.append(uk)
            else:
                uk = round((tgt_kg - kg_used) / sk["part_mass_kg"], 1)
                u_vals.append(uk)
        for sk, hh, uk in zip(chosen, hrs_split, u_vals):
            ws_mix.append([c, sk["part_sku"], float(hh), float(uk)])
    _style_sheet(ws_mix)

    p_sched = os.path.join(out_dir, "production_schedule_and_staffing_2027.xlsx")
    wb1.save(p_sched)
    postprocess.normalize_ooxml(
        p_sched, creator="Maria Berglund", last_by="Maria Berglund",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-16T08:30:00Z", modified="2026-12-16T15:18:00Z", excel=True,
    )

    # 13. capital_ergonomics_plan_2027.xlsx
    wb2 = openpyxl.Workbook()
    ws_cap = wb2.active
    ws_cap.title = "2027_Tooling_Policy"
    ws_cap.append([
        "plan_id", "cell_id", "plan_status", "modernization_policy",
        "planned_annual_duty_hours_per_tool", "legacy_tools_dec_2026", "dc_tools_dec_2026", "capex_ksek",
    ])
    capex_map = {
        "VALV-01": 620.0, "PUMP-02": 840.0, "ACTU-03": 240.0, "GEAR-04": 710.0,
        "SENS-05": 1180.0, "HYDR-06": 960.0, "SEAL-07": 940.0,
    }
    for c in core.CELLS:
        cm = core.CELL_META[c]
        n_leg = cm["s3_n_leg_rec"] + cm["s3_n_leg_old"]
        n_dc = cm["s3_n_dc"]
        ws_cap.append([
            f"CAP-2027-{c}", c, "APPROVED_2027", "REPLACE_ON_REMOVAL",
            float(cm["s3_d27"]), int(n_leg), int(n_dc), float(capex_map[c]),
        ])
    for dr in [
        ["CAP-2026-D04", "SEAL-07", "DRAFT_2026", "IMMEDIATE_JAN_2027_SCRAP", 1850.0, 38, 12, 2680.0],
        ["CAP-2026-D09", "SENS-05", "DRAFT_2026", "IMMEDIATE_JAN_2027_SCRAP", 3150.0, 40, 0, 2940.0],
        ["CAP-2026-D11", "GEAR-04", "DRAFT_2026", "IMMEDIATE_JAN_2027_SCRAP", 1550.0, 40, 48, 2510.0],
    ]:
        ws_cap.append(dr)
    _style_sheet(ws_cap)

    p_cap = os.path.join(out_dir, "capital_ergonomics_plan_2027.xlsx")
    wb2.save(p_cap)
    postprocess.normalize_ooxml(
        p_cap, creator="Sven Eklund", last_by="Sven Eklund",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-18T09:10:00Z", modified="2026-12-18T16:05:00Z", excel=True,
    )

    # 14. Distractor #1: plant_compressed_air_telemetry_2026.csv (reconciles to ~1,332 MWh in Energy Audit PDF!)
    air_rows = []
    d0 = dt.date(2026, 1, 1)
    for di in range(365):
        d = d0 + dt.timedelta(days=di)
        wk = 1.0 if _is_se_workday(d) else 0.35
        hdr_bar = round(float(7.08 + rng.normal(0.0, 0.09)), 2)
        flow_nm3 = round(float(38630 * wk * rng.uniform(0.91, 1.09)), 1)
        dew_c = round(float(-38.5 + rng.normal(0.0, 1.8)), 1)
        kwh = round(float(flow_nm3 * 0.118 * rng.uniform(0.96, 1.04)), 1)
        air_rows.append([d.isoformat(), "COMP-RING-A", f"{hdr_bar:.2f}", f"{flow_nm3:.1f}", f"{dew_c:.1f}", f"{kwh:.1f}"])
    _write_csv(
        os.path.join(out_dir, "plant_compressed_air_telemetry_2026.csv"),
        ["reading_date", "receiver_id", "header_pressure_bar", "daily_flow_nm3", "dew_point_c", "compressor_kwh"],
        air_rows,
    )

    # 15. Distractor #2: gothenburg_warehouse_pallet_shipments_2026.xlsx (year-end close stamp 2026-12-31)
    wb3 = openpyxl.Workbook()
    ws_wh = wb3.active
    ws_wh.title = "Outbound_Pallets_2026"
    ws_wh.append(["dispatch_month", "destination_hub", "carrier_code", "pallets_shipped", "gross_weight_kg", "freight_cost_ksek"])
    hubs = [
        ("Stockholm-Arlanda", "POSTNORD-FRT"),
        ("Malmo-Oresund", "DHL-NORDIC"),
        ("Oslo-Alnabru", "BRING-CARGO"),
        ("Copenhagen-Kastrup", "DSV-ROAD"),
        ("Tampere-Port", "SCHENKER-SE"),
    ]
    for mo in range(1, 13):
        ym = f"2026-{mo:02d}"
        for hub, car in hubs:
            pallets = int(rng.integers(58, 134))
            wt_kg = int(round(pallets * float(rng.uniform(310.0, 440.0))))
            cost = round(float(pallets * rng.uniform(0.68, 1.12)), 1)
            ws_wh.append([ym, hub, car, pallets, wt_kg, cost])
    _style_sheet(ws_wh)

    p_wh = os.path.join(out_dir, "gothenburg_warehouse_pallet_shipments_2026.xlsx")
    wb3.save(p_wh)
    postprocess.normalize_ooxml(
        p_wh, creator="Anders Lindquist", last_by="Anders Lindquist",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-31T08:45:00Z", modified="2026-12-31T10:22:00Z", excel=True,
    )

    print(
        f"Generated 15 ag_task5 v3 files: "
        f"MES={len(mes_rows_messy):,} rows (clean {len(mes_rows):,}), "
        f"Badge={len(shift_rows_messy):,} rows (clean {len(shift_rows):,}), "
        f"EHS={len(ehs_rows):,}, QA={len(qa_rows):,}, Vib={len(vib_rows):,}, "
        f"Fleet={len(fleet_rows)}, Removals={len(rem_rows)}."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
