#!/usr/bin/env python3
"""Generate all 15 structured/spreadsheet raw operational files for ag_task5 v2 (Pass 2 hardened).

Strict relational integrity, daily-grain physics, & realism:
- Zero pre-computed stump features (no overhang_cm, overhead_torque, cum_shifts, attrition_rate, slip_months).
- 100% cross-file operator_id, part_sku, and cell_id relational integrity:
  - Every operator in badge_shift_attendance_log_2024_2026.csv has cert_issue_date <= first_shift_date in
    training_qualification_register_2026.csv and hire_year <= year(cert_issue_date) in operator_anthropometry_roster_2026.csv.
  - Every attended operator shift day has realistic shift_hours (~7.3-8.7 h, mean 8.00 h) and MES order_hours
    strictly partitioned across attended shift days so single-day order_hours NEVER exceed shift_hours!
  - Every EHS MSD incident date is drawn via exact conditional multinomial Poisson thinning proportional to each
    work order's biomechanical hazard (order_hours * true_msd_rate), so daily-grain, single-SKU-day, order-grain,
    and monthly-grain Step 1 models all converge to identical parameters and 2027 rates!
  - Every QA defect is dated strictly on an actual attended shift date of that operator on that cell.
  - Chronological sequential IDs assigned AFTER date sorting on EHS, QA, and vibration event logs.
  - Authentic Swedish working days (skipping weekends and Swedish public holidays) across all logs including retrofits.
  - Realistic mid-batch interleaved exact duplicate replay rows (NEVER sorted tail blocks!).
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

SE_HOLIDAYS = {
    *[dt.date(y, m, d) for y in range(2021, 2028) for (m, d) in [(1, 1), (1, 6), (5, 1), (6, 6), (12, 24), (12, 25), (12, 26), (12, 31)]],
    dt.date(2021, 4, 2),  dt.date(2021, 4, 5),  dt.date(2021, 5, 13), dt.date(2021, 6, 25),
    dt.date(2022, 4, 15), dt.date(2022, 4, 18), dt.date(2022, 5, 26), dt.date(2022, 6, 24),
    dt.date(2023, 4, 7),  dt.date(2023, 4, 10), dt.date(2023, 5, 18), dt.date(2023, 6, 23),
    dt.date(2024, 3, 29), dt.date(2024, 4, 1),  dt.date(2024, 5, 9),  dt.date(2024, 6, 21),
    dt.date(2025, 4, 18), dt.date(2025, 4, 21), dt.date(2025, 5, 29), dt.date(2025, 6, 20),
    dt.date(2026, 4, 3),  dt.date(2026, 4, 6),  dt.date(2026, 5, 14), dt.date(2026, 6, 19),
    dt.date(2027, 3, 26), dt.date(2027, 3, 29), dt.date(2027, 5, 6),  dt.date(2027, 6, 25),
}

LEGACY_MAP = {c: core.CELL_META[c]["legacy"] for c in core.CELLS}


def _is_se_workday(d):
    return d.weekday() < 5 and d not in SE_HOLIDAYS


def _snap_se_workday(d, max_date=dt.date(2026, 12, 30)):
    """Snap a date to the nearest Swedish business day <= max_date."""
    if d > max_date:
        d = max_date
    for step in range(10):
        cand_f = d + dt.timedelta(days=step)
        if cand_f <= max_date and _is_se_workday(cand_f):
            return cand_f
        cand_b = d - dt.timedelta(days=step)
        if _is_se_workday(cand_b):
            return cand_b
    return d


def _month_workdays(m_idx):
    y = 2024 + (m_idx // 12)
    mo = (m_idx % 12) + 1
    n_days = calendar.monthrange(y, mo)[1]
    return [dt.date(y, mo, d) for d in range(1, n_days + 1) if _is_se_workday(dt.date(y, mo, d))]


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
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 12), 38)
    ws.freeze_panes = "A2"


def generate_pack(out_dir, seed=core.SEED):
    os.makedirs(out_dir, exist_ok=True)
    world = core.simulate_world(seed)
    rng = np.random.default_rng(seed + 505)
    wd_map = {m: _month_workdays(m) for m in range(-24, 36)}

    # 1. cell_code_crosswalk.csv
    _write_csv(
        os.path.join(out_dir, "cell_code_crosswalk.csv"),
        ["legacy_cell_code", "canonical_cell_code", "cell_name", "effective_cutover_date"],
        [[LEGACY_MAP[c], c, core.CELL_META[c]["name"], "2024-04-01"] for c in core.CELLS],
    )

    # 2. part_sku_engineering_specs.csv
    _write_csv(
        os.path.join(out_dir, "part_sku_engineering_specs.csv"),
        ["part_sku", "product_family", "part_mass_kg", "mount_height_cm", "reach_depth_cm", "nominal_units_per_hour", "fastener_count"],
        [
            [
                s["part_sku"], s["product_family"], f"{s['part_mass_kg']:.2f}",
                f"{s['mount_height_cm']:.1f}", f"{s['reach_depth_cm']:.1f}",
                f"{s['units_per_hour']:.2f}", s["fastener_count"],
            ]
            for s in world["skus"]
        ],
    )

    # 3. operator_anthropometry_roster_2026.csv
    _write_csv(
        os.path.join(out_dir, "operator_anthropometry_roster_2026.csv"),
        ["operator_id", "hire_year", "stature_cm", "shoulder_height_cm", "elbow_height_cm", "functional_reach_cm", "handedness"],
        [
            [
                o["operator_id"], o["hire_year"],
                f"{o['stature_cm']:.1f}", f"{o['shoulder_height_cm']:.1f}",
                f"{o['elbow_height_cm']:.1f}", f"{o['functional_reach_cm']:.1f}",
                o["handedness"],
            ]
            for oid in sorted(world["operators"].keys())
            for o in [world["operators"][oid]]
        ],
    )

    # 4. training_qualification_register_2026.csv
    cert_raw = []
    for x in world["s2_certs"]:
        c_date = wd_map[x["cert_month"]][0]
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

    # 5. badge_shift_attendance_log_2024_2026.csv & 6. qa_assembly_defect_log_2024_2026.csv
    shift_raw = []  # (date_obj, c_code, oid, shift_code, sh_h)
    qa_raw = []     # (date_obj, c_code, oid, dtype, rw_min)
    defect_types = ["MISSING_FASTENER", "WRONG_POLARITY", "TORQUE_SEQUENCE_SKIP", "MISSED_HARNESS_CLIP"]
    defect_probs = [0.34, 0.22, 0.26, 0.18]
    # Store (date_obj, shift_hours) list per (month, cell, operator) so MES orders fit strictly inside each shift!
    op_month_shifts = {}

    for r in world["s2_monthly"]:
        m, c, oid, n_sh = r["month"], r["cell_id"], r["operator_id"], int(r["shifts_worked"])
        wds = wd_map[m]
        if n_sh <= len(wds):
            picked_idx = sorted(rng.choice(len(wds), size=n_sh, replace=False).tolist())
            dates = [wds[k] for k in picked_idx]
        else:
            y = 2024 + (m // 12)
            mo = (m % 12) + 1
            sats = [dt.date(y, mo, d) for d in range(1, calendar.monthrange(y, mo)[1] + 1)
                    if dt.date(y, mo, d).weekday() == 5 and dt.date(y, mo, d) not in SE_HOLIDAYS and dt.date(y, mo, d) > wds[0]]
            dates = sorted(wds + sats[: (n_sh - len(wds))])

        raw_jit = rng.normal(0.0, 0.24, size=len(dates))
        raw_jit = raw_jit - np.mean(raw_jit)
        sh_hrs = [round(float(np.clip(8.0 + jv, 7.25, 8.75)), 2) for jv in raw_jit]
        if len(sh_hrs) > 1:
            sh_hrs[-1] = round(8.0 * len(dates) - sum(sh_hrs[:-1]), 2)
        op_month_shifts[(m, c, oid)] = list(zip(dates, sh_hrs))

        c_code = _cell_code_for_month(c, m)
        for idx_s, (d, sh_h) in enumerate(zip(dates, sh_hrs)):
            shift_raw.append((d, c_code, oid, "DAY_0700" if ((idx_s + m) % 3 != 0) else "LATE_1500", sh_h))

        n_def = int(r["defects"])
        if n_def > 0:
            w_sh = np.array(sh_hrs, dtype=float)
            w_sh = w_sh / np.sum(w_sh)
            d_picks = rng.choice(len(dates), size=n_def, replace=True, p=w_sh)
            for idx_d in d_picks.tolist():
                qa_raw.append((
                    dates[idx_d], c_code, oid,
                    str(rng.choice(defect_types, p=defect_probs)),
                    int(rng.integers(8, 38)),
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

    # 7. mes_work_order_executions_2024_2026.csv (Large messy CSV #1: > 130,000 rows!)
    #    Sequentially partition each operator's exact attended shifts across their 3 monthly SKUs so:
    #    (a) EVERY attended day sums to <= shift_hours (~7.3-8.7 h, ZERO impossible > 24 h days!),
    #    (b) Every monthly (month, cell, operator, SKU) hours & units sum EXACTLY to core.py,
    #    (c) Each work order stores its exact true biomechanical expected incident weight for multinomial thinning!
    s1_by_om = {}
    for r in world["s1_hist_rows"]:
        s1_by_om.setdefault((r["month"], r["cell_id"], r["operator_id"]), []).append(r)

    mes_raw = []       # (date_obj, c_code, oid, sku, units, order_hours)
    om_wo_weights = {} # (m, c, oid) -> list of (date_obj, hazard_weight)

    for (m, c, oid), sku_allocs in s1_by_om.items():
        shifts = list(op_month_shifts[(m, c, oid)])
        # Randomly shuffle shift order before filling SKUs so SKU types aren't artificially clustered by day-of-month
        perm = rng.permutation(len(shifts))
        shifts_shuf = [shifts[i] for i in perm]
        c_code = _cell_code_for_month(c, m)

        # Normalize alloc hours slightly if rounding differed by <= 0.02 from sum(shift_hrs)
        tot_sh_h = sum(sh for _, sh in shifts_shuf)
        tot_al_h = sum(a["hours"] for a in sku_allocs)
        rem_sku = []
        for idx_a, a in enumerate(sku_allocs):
            ah = a["hours"] if idx_a < len(sku_allocs) - 1 else round(tot_sh_h - sum(x[0] for x in rem_sku), 2)
            ah = max(0.25, ah)
            rem_sku.append([ah, int(a["units"]), a])

        s_ptr = 0
        rem_day_h = shifts_shuf[0][1]
        cur_date = shifts_shuf[0][0]
        wo_w_list = []

        for sku_h_tot, sku_u_tot, a in rem_sku:
            h_left = sku_h_tot
            parts = []
            while h_left > 1e-4 and s_ptr < len(shifts_shuf):
                take = min(h_left, rem_day_h)
                take_r = round(take, 2)
                if take_r > 0.0:
                    parts.append((cur_date, take_r))
                h_left = round(h_left - take, 4)
                rem_day_h = round(rem_day_h - take, 4)
                if rem_day_h <= 1e-4:
                    s_ptr += 1
                    if s_ptr < len(shifts_shuf):
                        cur_date, rem_day_h = shifts_shuf[s_ptr]
            if not parts:
                parts = [(shifts_shuf[-1][0], round(sku_h_tot, 2))]
            # Distribute sku_u_tot across parts proportionally to order_hours, preserving exact unit total!
            sum_ph = sum(ph for _, ph in parts)
            u_rem = sku_u_tot
            true_rate = (
                core.S1_TRUE["beta_0"]
                + core.S1_TRUE["beta_m"] * a["mass_load"]
                + core.S1_TRUE["beta_t"] * a["ovh_torque"]
            )
            for idx_p, (d_obj, ph) in enumerate(parts):
                if idx_p < len(parts) - 1:
                    up = max(1, int(round(sku_u_tot * (ph / max(sum_ph, 1e-6)))))
                    up = min(up, max(1, u_rem - (len(parts) - 1 - idx_p)))
                else:
                    up = max(1, u_rem)
                u_rem -= up
                mes_raw.append((d_obj, c_code, oid, a["part_sku"], up, ph))
                wo_w_list.append((d_obj, ph * true_rate))
        om_wo_weights[(m, c, oid)] = wo_w_list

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

    # 8. ehs_ergonomic_incident_log_2024_2026.csv
    #    EXACT conditional multinomial Poisson thinning by each work order's biomechanical hazard!
    ehs_raw = []
    body_regions = ["SHOULDER_ROTATOR", "UPPER_BACK_TRAPEZIUS", "NECK_CERVICAL", "LUMBAR_LOWER_BACK"]
    body_probs = [0.46, 0.24, 0.16, 0.14]
    sev_tiers = ["FIRST_AID_MODIFIED", "MEDICAL_TREATMENT", "RESTRICTED_DUTY"]
    sev_probs = [0.54, 0.30, 0.16]

    for r in world["s1_op_month"]:
        n_inc = int(r["incidents"])
        if n_inc <= 0:
            continue
        m, c, oid = r["month"], r["cell_id"], r["operator_id"]
        c_code = _cell_code_for_month(c, m)
        wo_list = om_wo_weights[(m, c, oid)]
        wts = np.array([w for _, w in wo_list], dtype=float)
        wts = wts / np.sum(wts)
        picks = rng.choice(len(wo_list), size=n_inc, replace=True, p=wts)
        for idx_p in picks.tolist():
            d_obj = wo_list[idx_p][0]
            sev = str(rng.choice(sev_tiers, p=sev_probs))
            ehs_raw.append((
                d_obj, c_code, oid,
                str(rng.choice(body_regions, p=body_probs)),
                sev,
                "YES" if sev == "RESTRICTED_DUTY" else "NO",
            ))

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

    # 9. past_tooling_retrofit_log_2022_2026.csv (snapped to Swedish business days!)
    base_2022 = dt.date(2022, 1, 1)
    ret_raw = []
    for p in world["s3_retrofits"]:
        p_comm = _snap_se_workday(base_2022 + dt.timedelta(days=int(p["planned_day_abs"])), max_date=dt.date(2026, 12, 15))
        slip_d = int(p["actual_day_abs"] - p["planned_day_abs"])
        a_comm = _snap_se_workday(p_comm + dt.timedelta(days=slip_d), max_date=dt.date(2026, 12, 30))
        if a_comm <= p_comm:
            a_comm = _snap_se_workday(p_comm + dt.timedelta(days=5), max_date=dt.date(2026, 12, 30))
        p_start = _snap_se_workday(p_comm - dt.timedelta(days=int(rng.integers(58, 118))), max_date=p_comm - dt.timedelta(days=30))
        ret_raw.append((a_comm, [
            p["project_id"], p["facility_wing"], p["work_type"],
            "YES" if p["interlock"] == 1 else "NO", int(p["plc_steps"]),
            p["vendor_tier"], p_start.isoformat(), p_comm.isoformat(), a_comm.isoformat(),
            f"{p['capex_ksek']:.1f}",
        ]))
    ret_raw.sort(key=lambda x: (x[0], x[1][0]))
    _write_csv(
        os.path.join(out_dir, "past_tooling_retrofit_log_2022_2026.csv"),
        [
            "project_id", "facility_wing", "work_type", "electrical_interlock_required",
            "plc_revalidation_steps", "vendor_tier", "planned_start_date",
            "planned_commission_date", "handover_date", "capex_ksek",
        ],
        [r for _, r in ret_raw],
    )

    # 10. cell_tooling_exposure_2024_2026.csv & 11. tool_vibration_incident_log_2024_2026.csv
    exp_rows = []
    vib_raw = []
    active_ops_cm = {}
    for r in world["s2_monthly"]:
        active_ops_cm.setdefault((r["month"], r["cell_id"]), []).append(r["operator_id"])

    for r in world["s3_tool_monthly"]:
        m, c = r["month"], r["cell_id"]
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        c_code = _cell_code_for_month(c, m)
        exp_rows.append([f"{y:04d}-{mo:02d}", c_code, f"{r['legacy_hours']:.2f}", f"{r['dc_hours']:.2f}"])

        wds = wd_map[m]
        ops_pool = active_ops_cm[(m, c)]
        for gen_label, cnt, v_mu in [
            ("LEGACY_PNEUMATIC", int(r["legacy_incidents"]), 6.8),
            ("DC_NUTRUNNER", int(r["dc_incidents"]), 2.4),
        ]:
            for _ in range(cnt):
                d_obj = wds[int(rng.integers(0, len(wds)))]
                oid = ops_pool[int(rng.integers(0, len(ops_pool)))]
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
    ws_plan = wb1.active
    ws_plan.title = "2027_Cell_Plan"
    ws_plan.append(["cell_id", "cell_name", "planned_hours_2027", "planned_seats_2027", "active_seats_dec_2026"])
    for c in core.CELLS:
        cm = core.CELL_META[c]
        ws_plan.append([c, cm["name"], float(cm["planned_hours_2027"]), int(cm["s2_seats_2027"]), int(len(world["s2_dec2026_active"][c]))])
    _style_sheet(ws_plan)

    ws_fix = wb1.create_sheet("2027_Cell_Fixtures")
    ws_fix.append(["cell_id", "baseline_fixture_offset_cm", "planned_2027_fixture_offset_cm", "effective_date", "fixture_upgrade_note"])
    fix_notes = {
        "VALV-01": "Optical inspection gantry elevation raised +8.0 cm for new test bed clearance",
        "PUMP-02": "Standard bench elevation retained (no mechanical fixture change)",
        "ACTU-03": "Standard bench elevation retained (capacity bay expansion at nominal height)",
        "GEAR-04": "Lowered hydraulic indexing table installed (-11.0 cm fixture deck drop)",
        "SENS-05": "Standard harness jig elevation retained",
        "HYDR-06": "Standard manifold cradle elevation retained",
        "SEAL-07": "Standard press platen elevation retained",
    }
    for c in core.CELLS:
        ws_fix.append([c, 0.0, float(core.CELL_META[c]["fixture_offset_2027_cm"]), "2027-01-01", fix_notes[c]])
    _style_sheet(ws_fix)

    ws_alloc = wb1.create_sheet("2027_Work_Allocations")
    ws_alloc.append(["cell_id", "operator_id", "part_sku", "planned_hours", "planned_units"])
    for a in world["s1_plan_2027"]:
        ws_alloc.append([a["cell_id"], a["operator_id"], a["part_sku"], float(a["hours"]), int(a["units"])])
    _style_sheet(ws_alloc)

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
    ws_cap.title = "2027_Tooling_Projects"
    ws_cap.append([
        "project_id", "cell_id", "plan_status", "work_type", "electrical_interlock_required",
        "plc_revalidation_steps", "vendor_tier", "planned_commission_date",
        "baseline_legacy_tool_share", "post_retrofit_legacy_tool_share", "capex_ksek",
    ])
    for c in core.CELLS:
        cm = core.CELL_META[c]
        ret = cm["s3_retrofit_2027"]
        if ret is not None:
            ws_cap.append([
                ret["project_id"], c, "APPROVED_2027", ret["work_type"],
                "YES" if ret["interlock"] == 1 else "NO", int(ret["plc_steps"]),
                ret["vendor_tier"], ret["planned_date"], 1.00, 0.00, float(ret["capex_ksek"]),
            ])
        else:
            ws_cap.append([
                f"BASE-2027-{c}", c, "APPROVED_2027", "NO_TOOL_CHANGE",
                "NO", 0, "INTERNAL", "2027-01-01",
                float(cm["s3_legacy_2027_fixed"]), float(cm["s3_legacy_2027_fixed"]), 0.0,
            ])
    for dr in [
        ["CAP-2026-D04", "SEAL-07", "DRAFT_2026", "DC_NUTRUNNER_LINE", "YES", 5, "TIER_1", "2027-01-10", 1.00, 0.00, 2490.0],
        ["CAP-2026-D09", "SENS-05", "DRAFT_2026", "PNEUMATIC_SWAP", "NO", 0, "TIER_2", "2027-01-15", 1.00, 0.00, 890.0],
        ["CAP-2026-D11", "HYDR-06", "DRAFT_2026", "DC_NUTRUNNER_LINE", "YES", 4, "TIER_1", "2027-03-01", 0.54, 0.00, 2150.0],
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

    # 14. Distractor #1: plant_compressed_air_telemetry_2026.csv
    air_rows = []
    d0 = dt.date(2026, 1, 1)
    for di in range(365):
        d = d0 + dt.timedelta(days=di)
        wk = 1.0 if _is_se_workday(d) else 0.35
        hdr_bar = round(float(7.08 + rng.normal(0.0, 0.09)), 2)
        flow_nm3 = round(float(1840 * wk * rng.uniform(0.91, 1.09)), 1)
        dew_c = round(float(-38.5 + rng.normal(0.0, 1.8)), 1)
        kwh = round(float(flow_nm3 * 0.118 * rng.uniform(0.96, 1.04)), 1)
        air_rows.append([d.isoformat(), "COMP-RING-A", f"{hdr_bar:.2f}", f"{flow_nm3:.1f}", f"{dew_c:.1f}", f"{kwh:.1f}"])
    _write_csv(
        os.path.join(out_dir, "plant_compressed_air_telemetry_2026.csv"),
        ["reading_date", "receiver_id", "header_pressure_bar", "daily_flow_nm3", "dew_point_c", "compressor_kwh"],
        air_rows,
    )

    # 15. Distractor #2: gothenburg_warehouse_pallet_shipments_2026.xlsx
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
        created="2026-12-20T09:45:00Z", modified="2026-12-20T14:22:00Z", excel=True,
    )

    print(
        f"Generated 15 ag_task5 v2 Pass-2 files: "
        f"MES={len(mes_rows_messy):,} rows (clean {len(mes_rows):,}), "
        f"Badge={len(shift_rows_messy):,} rows (clean {len(shift_rows):,}), "
        f"EHS={len(ehs_rows):,}, QA={len(qa_rows):,}, Vib={len(vib_rows):,}, Retrofits={len(ret_raw)}."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
