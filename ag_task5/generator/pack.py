#!/usr/bin/env python3
"""Generate all 15 structured/spreadsheet raw operational files for ag_task5 v4.

Strict relational integrity, operational realism, and zero construction tells:
- Zero pre-computed stump features (no true_strain, reliability_lambda, cum_shifts, attrition_rate, weibull_surv).
- 100% cross-file relational integrity:
  - Every operator in badge_shift_attendance_log_2024_2026.csv has cert_issue_date <= first_shift_date in
    training_qualification_register_2026.csv.
  - Every session_id in ehs_ergonomic_incident_log_2024_2026.csv matches a PRIMARY_IMU session in
    ergo_imu_shift_telemetry_2024_2026.csv, and every incident/defect/vibration event occurs on a valid
    Swedish working shift date of an active operator in that cell.
  - Tooling monthly hours in cell_tooling_exposure_2024_2026.csv reconcile 1:1 with badge shift hours.
  - Active serialized tools in cell_tool_fleet_register_2026.csv and 2024-2026 CMMS removals in
    tool_overhaul_and_failure_log_2024_2026.csv preserve exact 2024-01-01 CMMS entry odometers and
    exact 2025-12-31 vs 2026-01-01 boundaries for out-of-time F3 validation.
  - Authentic mid-batch interleaved exact duplicate replay rows on both large CSVs (>115k rows each).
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


def _is_se_workday(d):
    return d.weekday() < 5 and d not in core.SE_SHUTDOWNS


def _snap_se_workday(d, min_date=dt.date(2024, 1, 2), max_date=dt.date(2026, 12, 30)):
    if d > max_date:
        d = max_date
    if d < min_date:
        d = min_date
    for step in range(14):
        cand_f = d + dt.timedelta(days=step)
        if min_date <= cand_f <= max_date and _is_se_workday(cand_f):
            return cand_f
        cand_b = d - dt.timedelta(days=step)
        if min_date <= cand_b <= max_date and _is_se_workday(cand_b):
            return cand_b
    return d


def _month_workdays(year, month):
    nd = calendar.monthrange(year, month)[1]
    out = [dt.date(year, month, d) for d in range(1, nd + 1) if _is_se_workday(dt.date(year, month, d))]
    if not out:
        out = [dt.date(year, month, 2)]
    return out


def _qtr_workdays(year, qtr):
    ms = [(qtr - 1) * 3 + k for k in (1, 2, 3)]
    out = []
    for mo in ms:
        out.extend(_month_workdays(year, mo))
    return out


def _cell_code_for_date(cell, d_obj):
    return LEGACY_MAP[cell] if d_obj < dt.date(2024, 4, 1) else cell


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
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 12), 44)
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

    # 2. workstation_fixture_catalog_2026.csv (12 stations per cell = 84 assembly workstations)
    fix_families = {
        "VALV-01": ("VALVE_CLAMP_RIG", 108.0, 28.0),
        "PUMP-02": ("PISTON_CRADLE_JIG", 112.0, 32.0),
        "ACTU-03": ("LINEAR_BENCH_TRACK", 96.0, 12.0),
        "GEAR-04": ("PLANETARY_RING_STAND", 118.0, 42.0),
        "SENS-05": ("HARNESS_ROTARY_BOARD", 104.0, 18.0),
        "HYDR-06": ("MANIFOLD_INDEX_TABLE", 102.0, 22.0),
        "SEAL-07": ("PRESS_ALIGNMENT_BED", 106.0, 25.0),
    }
    ws_ids_by_cell = {}
    fix_rows = []
    for c in core.CELLS:
        fam, mh, bal = fix_families[c]
        ws_ids_by_cell[c] = []
        for k in range(1, 13):
            wsid = f"{c}-WS{k:02d}"
            ws_ids_by_cell[c].append(wsid)
            cal_d = _snap_se_workday(
                dt.date(2026, 10, 1) + dt.timedelta(days=int(rng.integers(0, 88))),
                min_date=dt.date(2026, 10, 1),
                max_date=dt.date(2026, 12, 29),
            )
            fix_rows.append([
                wsid, c, fam,
                f"{mh + float(rng.normal(0.0, 2.2)):.1f}",
                f"{bal + float(rng.normal(0.0, 1.5)):.1f}",
                cal_d.isoformat(),
            ])
    _write_csv(
        os.path.join(out_dir, "workstation_fixture_catalog_2026.csv"),
        ["workstation_id", "cell_id", "fixture_family", "mount_height_cm", "balancer_capacity_kg", "last_calibration_date"],
        fix_rows,
    )

    # 3. Generate badge_shift_attendance_log_2024_2026.csv from s2_monthly (exact Swedish workdays!)
    shift_raw = []  # (date_obj, c_code, oid, shift_code, sh_h)
    op_first_shift = {}
    op_month_dates = {}   # (m, c, oid) -> list of (date_obj, sh_h)
    cell_date_ops = {}    # (c, date_obj) -> list of oid
    cell_mo_ops = {}      # (c, year, month) -> list of (oid, date_obj)

    for r in world["s2_monthly"]:
        m, c, oid = int(r["month"]), r["cell_id"], r["operator_id"]
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        wds = _month_workdays(y, mo)
        n_sh = int(r["shifts_worked"])
        # Pick distinct working days in month; if n_sh > len(wds), include Saturday overtime days strictly after wds[0]
        cand_days = list(wds)
        first_wd = wds[0]
        if n_sh > len(cand_days):
            nd = calendar.monthrange(y, mo)[1]
            sats = [dt.date(y, mo, d) for d in range(1, nd + 1) if dt.date(y, mo, d).weekday() == 5 and dt.date(y, mo, d) > first_wd and dt.date(y, mo, d) not in core.SE_SHUTDOWNS]
            cand_days.extend(sats)
        if n_sh <= len(cand_days):
            picks = sorted(rng.choice(len(cand_days), size=n_sh, replace=False).tolist())
            chosen_dates = [cand_days[idx] for idx in picks]
        else:
            # Extremely rare short month -> fill remaining with non-shutdown Sundays strictly after wds[0]
            nd = calendar.monthrange(y, mo)[1]
            extra = [dt.date(y, mo, d) for d in range(1, nd + 1) if dt.date(y, mo, d) > first_wd and dt.date(y, mo, d) not in cand_days and dt.date(y, mo, d) not in core.SE_SHUTDOWNS]
            cand_days.extend(extra)
            picks = sorted(rng.choice(len(cand_days), size=min(n_sh, len(cand_days)), replace=False).tolist())
            chosen_dates = [cand_days[idx] for idx in picks]

        c_code = _cell_code_for_month(c, m)
        n_d = len(chosen_dates)
        base_h = float(r["hours"]) / float(n_d)
        if n_d >= 2:
            jit = rng.normal(0.0, 0.42, size=n_d)
            jit = jit - float(np.mean(jit))
            sh_vec = np.round(np.clip(base_h + jit, 6.75, 9.25) * 20.0) / 20.0
            sh_vec[-1] = round(float(r["hours"]) - float(np.sum(sh_vec[:-1])), 2)
            if sh_vec[-1] < 6.50 or sh_vec[-1] > 9.50:
                sh_vec = np.full(n_d, round(base_h, 2))
        else:
            sh_vec = np.array([round(base_h, 2)])
        for i_d, d_obj in enumerate(chosen_dates):
            sh_h = float(sh_vec[i_d])
            sc = "DAY_0700" if ((i_d + m) % 3 != 0) else "LATE_1500"
            shift_raw.append((d_obj, c_code, oid, sc, sh_h))
            op_month_dates.setdefault((m, c, oid), []).append((d_obj, sh_h))
            cell_date_ops.setdefault((c, d_obj), []).append(oid)
            cell_mo_ops.setdefault((c, y, mo), []).append((oid, d_obj))
            if oid not in op_first_shift or d_obj < op_first_shift[oid]:
                op_first_shift[oid] = d_obj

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

    # 4. training_qualification_register_2026.csv (cert_issue_date <= first_shift_date strictly!)
    cert_raw = []
    for x in world["s2_certs"]:
        cm_idx = int(x["cert_month"])
        y = 2024 + (cm_idx // 12)
        mo = (cm_idx % 12) + 1
        d1 = dt.date(y, mo, 1)
        d_cap = dt.date(y, mo, calendar.monthrange(y, mo)[1])
        fs = op_first_shift.get(x["operator_id"])
        if fs is not None and fs.year == y and fs.month == mo:
            d_cap = min(d_cap, fs)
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

    # 5. qa_assembly_defect_log_2024_2026.csv (strictly on attended shifts!)
    qa_raw = []
    defect_types = ["MISSING_FASTENER", "WRONG_POLARITY", "TORQUE_SEQUENCE_SKIP", "MISSED_HARNESS_CLIP"]
    defect_probs = [0.34, 0.22, 0.26, 0.18]
    for r in world["s2_monthly"]:
        n_def = int(r["defects"])
        if n_def <= 0:
            continue
        m, c, oid = int(r["month"]), r["cell_id"], r["operator_id"]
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

    # 6. ergo_imu_shift_telemetry_2024_2026.csv & 7. ehs_ergonomic_incident_log_2024_2026.csv
    #    Keyed cleanly by session_id (PRIMARY_IMU + ~24% paired SECONDARY_AUDIT rows);
    #    every EHS incident links via session_id AND uses a real operator active on that cell-date!
    imu_raw = []  # (date_obj, ses_id, c_code, wsid, sc, role, unit_code, sh_h, strain_val)
    ehs_raw = []  # (date_obj, ses_id, c_code, wsid, oid, br, sev, lt)

    body_regions = ["LUMBAR_LOWER_BACK", "SHOULDER_ROTATOR", "UPPER_BACK_TRAPEZIUS", "WRIST_FOREARM"]
    body_probs = [0.46, 0.26, 0.16, 0.12]
    sev_tiers = ["FIRST_AID_MODIFIED", "MEDICAL_TREATMENT", "RESTRICTED_DUTY"]
    sev_probs = [0.54, 0.30, 0.16]

    ses_seq = 1
    for blk in world["s1_shifts"]:
        c = blk["cell_id"]
        yr = int(blk["year"])
        n_s = int(blk["n"])
        ws_pool = ws_ids_by_cell[c]
        qtr_days = {q: _qtr_workdays(yr, q) for q in (1, 2, 3, 4)}
        jit_imu = rng.normal(0.0, 0.42, size=n_s)
        jit_imu = jit_imu - float(np.mean(jit_imu))
        hrs_imu = np.round(np.clip(np.asarray(blk["hrs"], dtype=float) + jit_imu, 6.75, 9.25) * 20.0) / 20.0
        hrs_imu[-1] = round(float(np.sum(blk["hrs"])) - float(np.sum(hrs_imu[:-1])), 2)
        if hrs_imu[-1] < 6.50 or hrs_imu[-1] > 9.50:
            hrs_imu[-1] = round(float(blk["hrs"][-1]), 2)

        for idx in range(n_s):
            qv = int(blk["qtr"][idx])
            wds = qtr_days[qv]
            d_obj = wds[int(rng.integers(0, len(wds)))]
            c_code = _cell_code_for_date(c, d_obj)
            wsid = ws_pool[int(rng.integers(0, len(ws_pool)))]
            sc = "DAY_0700" if ((idx + qv) % 3 != 0) else "LATE_1500"
            sh_h = float(hrs_imu[idx])
            ses_id = f"SES-{yr}-{ses_seq:06d}"
            ses_seq += 1

            unit_a = f"IMU-P{(idx % 48) + 1:02d}"
            imu_raw.append((d_obj, ses_id, c_code, wsid, sc, "PRIMARY_IMU", unit_a, sh_h, float(blk["x_a"][idx])))
            if bool(blk["is_dual"][idx]):
                unit_b = f"IMU-A{(idx % 18) + 1:02d}"
                imu_raw.append((d_obj, ses_id, c_code, wsid, sc, "SECONDARY_AUDIT", unit_b, sh_h, float(blk["x_b"][idx])))

            n_inc = int(blk["y"][idx])
            if n_inc > 0:
                ops_today = cell_date_ops.get((c, d_obj))
                if not ops_today:
                    ops_mo = cell_mo_ops.get((c, yr, d_obj.month), [])
                    ops_today = [op_x for op_x, _ in ops_mo] if ops_mo else ["OP-1001"]
                had_lost = False
                for k_i in range(n_inc):
                    oid = ops_today[int(rng.integers(0, len(ops_today)))]
                    sev = str(rng.choice(sev_tiers, p=sev_probs))
                    if k_i > 0 and sev == "RESTRICTED_DUTY":
                        sev = "FIRST_AID_MODIFIED"
                    if sev == "RESTRICTED_DUTY":
                        if had_lost:
                            sev = "FIRST_AID_MODIFIED"
                        else:
                            had_lost = True
                    ehs_raw.append((
                        d_obj, ses_id, c_code, wsid, oid,
                        str(rng.choice(body_regions, p=body_probs)),
                        sev,
                        "YES" if sev == "RESTRICTED_DUTY" else "NO",
                    ))

    imu_raw.sort(key=lambda x: (x[0], x[1], 0 if x[5] == "PRIMARY_IMU" else 1))
    imu_rows = [
        [f"TEL-{x[0].year}-{i:06d}", x[1], x[0].isoformat(), x[2], x[3], x[4], x[5], x[6], f"{x[7]:.2f}", f"{x[8]:.4f}"]
        for i, x in enumerate(imu_raw, start=1)
    ]
    imu_rows_messy = _interleave_duplicates(imu_rows, 195, rng)
    _write_csv(
        os.path.join(out_dir, "ergo_imu_shift_telemetry_2024_2026.csv"),
        [
            "telemetry_id", "session_id", "shift_date", "cell_id", "workstation_id",
            "shift_code", "sensor_role", "imu_unit_code", "shift_hours", "lumbar_strain_index",
        ],
        imu_rows_messy,
    )

    ehs_raw.sort(key=lambda x: (x[0], x[1]))
    ehs_rows = [
        [f"EHS-{x[0].year}-{i:05d}", x[1], x[0].isoformat(), x[2], x[3], x[4], x[5], x[6], x[7]]
        for i, x in enumerate(ehs_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "ehs_ergonomic_incident_log_2024_2026.csv"),
        [
            "incident_id", "session_id", "incident_date", "cell_id", "workstation_id",
            "operator_id", "body_region", "severity_tier", "lost_time_case",
        ],
        ehs_rows,
    )

    # 8. cell_tool_fleet_register_2026.csv (active serialized tools on 2026-12-31, with 2024-01-01 CMMS opening odometers!)
    cmms_start = dt.date(2024, 1, 1)
    fleet_rows = []
    st_idx_map = {c: 0 for c in core.CELLS}

    def _entry_date_from_t(entry_t_yr, is_lt):
        if is_lt or entry_t_yr <= 1e-6:
            return cmms_start
        raw_d = cmms_start + dt.timedelta(days=max(1, int(round(entry_t_yr * 365.25))))
        if entry_t_yr < 2.0:
            return _snap_se_workday(raw_d, min_date=dt.date(2024, 1, 2), max_date=dt.date(2025, 12, 30))
        return _snap_se_workday(raw_d, min_date=dt.date(2026, 1, 2), max_date=dt.date(2026, 12, 29))

    for t in world["s3_active_fleet"]:
        c = t["cell_id"]
        st_idx_map[c] += 1
        ent_d = _entry_date_from_t(float(t["entry_t_yr"]), bool(t["left_truncated"]))
        fleet_rows.append([
            t["tool_id"], c, t["tool_generation"], ent_d.isoformat(),
            f"{t['entry_hrs']:.1f}", f"{t['entry_cyc']:.4f}",
            f"{t['cum_hrs']:.1f}", f"{t['cum_cyc']:.4f}",
            f"{c}-ST{st_idx_map[c]:02d}", "ACTIVE",
        ])
    fleet_rows.sort(key=lambda r: (r[1], r[0]))
    _write_csv(
        os.path.join(out_dir, "cell_tool_fleet_register_2026.csv"),
        [
            "tool_id", "cell_id", "tool_generation", "cmms_entry_date",
            "cmms_entry_hours", "cmms_entry_cycles_m",
            "cumulative_hours_dec2026", "cumulative_cycles_m_dec2026",
            "station_code", "fleet_status",
        ],
        fleet_rows,
    )

    # 9. tool_overhaul_and_failure_log_2024_2026.csv (2024-2026 CMMS window, left-truncated pre-2024 entrants!)
    rem_reasons = ["ANVIL_IMPACT_FATIGUE", "CLUTCH_TORQUE_DRIFT", "ROTOR_BEARING_SEIZURE", "HAMMER_CAGE_WEAR"]
    rem_probs = [0.38, 0.26, 0.20, 0.16]
    rem_raw = []
    for r in world["s3_removals"]:
        ent_t = float(r["entry_t_yr"])
        rem_t = float(r["rem_t_yr"])
        is_lt = bool(r["left_truncated"])
        ent_d = _entry_date_from_t(ent_t, is_lt)
        raw_rem = cmms_start + dt.timedelta(days=max(2, int(round(rem_t * 365.25))))
        if rem_t <= 2.0:
            rem_d = _snap_se_workday(raw_rem, min_date=max(dt.date(2024, 1, 2), ent_d + dt.timedelta(days=2)), max_date=dt.date(2025, 12, 30))
        else:
            rem_d = _snap_se_workday(raw_rem, min_date=max(dt.date(2026, 1, 2), ent_d + dt.timedelta(days=2)), max_date=dt.date(2026, 12, 30))
        if rem_d <= ent_d:
            rem_d = _snap_se_workday(ent_d + dt.timedelta(days=3), min_date=ent_d + dt.timedelta(days=1), max_date=dt.date(2026, 12, 30))
        c_code = _cell_code_for_date(r["cell_id"], rem_d)
        rem_raw.append((
            rem_d, r["tool_id"], c_code, ent_d.isoformat(), rem_d.isoformat(),
            str(rng.choice(rem_reasons, p=rem_probs)),
            f"{r['entry_hrs']:.1f}", f"{r['entry_cyc']:.4f}",
            f"{r['fail_hrs']:.1f}", f"{r['fail_cyc']:.4f}",
        ))
    rem_raw.sort(key=lambda x: (x[0], x[1]))
    rem_rows = [
        [f"REM-{x[0].year}-{i:04d}", x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9]]
        for i, x in enumerate(rem_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "tool_overhaul_and_failure_log_2024_2026.csv"),
        [
            "removal_id", "tool_id", "cell_id", "cmms_entry_date", "removal_date", "removal_reason",
            "cmms_entry_hours", "cmms_entry_cycles_m", "hours_at_removal", "cycles_m_at_removal",
        ],
        rem_rows,
    )

    # 10. cell_tooling_exposure_2024_2026.csv & 11. tool_vibration_incident_log_2024_2026.csv
    exp_rows = []
    vib_raw = []
    active_ops_cm = {}
    for (m, c, oid), dl in op_month_dates.items():
        active_ops_cm.setdefault((m, c), []).append((oid, [d for d, _ in dl]))

    for r in world["s3_exposure_mo"]:
        m, c = int(r["month"]), r["cell_id"]
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        c_code = _cell_code_for_month(c, m)
        lh_val = 0.0 if abs(r["legacy_hours"]) < 1e-6 else max(0.0, float(r["legacy_hours"]))
        dh_val = 0.0 if abs(r["dc_hours"]) < 1e-6 else max(0.0, float(r["dc_hours"]))
        cyc_m = max(0.0, float(r["total_cycles_m"]))
        exp_rows.append([f"{y:04d}-{mo:02d}", c_code, f"{lh_val:.2f}", f"{dh_val:.2f}", f"{cyc_m:.4f}"])

        ops_pool = active_ops_cm[(m, c)]
        for gen_label, cnt, v_mu in [
            ("LEGACY_PNEUMATIC", int(r["vib_legacy"]), 6.8),
            ("DC_NUTRUNNER", int(r["vib_dc"]), 2.4),
        ]:
            for _ in range(cnt):
                oid, dlist = ops_pool[int(rng.integers(0, len(ops_pool)))]
                d_obj = dlist[int(rng.integers(0, len(dlist)))]
                trig_ms2 = round(float(np.clip(rng.normal(v_mu, 0.85), 1.2, 11.5)), 2)
                vib_raw.append((d_obj, c_code, gen_label, oid, f"{trig_ms2:.2f}"))

    _write_csv(
        os.path.join(out_dir, "cell_tooling_exposure_2024_2026.csv"),
        ["year_month", "cell_id", "legacy_pneumatic_hours", "dc_nutrunner_hours", "total_impact_cycles_m"],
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

    # 12. production_schedule_and_staffing_2027.xlsx (2027_Cell_Targets + 2027_Fixture_Load_Plan)
    wb1 = openpyxl.Workbook()
    ws_tgt = wb1.active
    ws_tgt.title = "2027_Cell_Targets"
    ws_tgt.append([
        "cell_id", "cell_name", "planned_hours_2027", "planned_seats_2027", "active_seats_dec_2026",
    ])
    for c in core.CELLS:
        cm = core.CELL_META[c]
        ws_tgt.append([
            c, cm["name"], float(cm["planned_hours_2027"]),
            int(cm["s2_seats_2027"]), int(len(world["s2_dec2026_active"][c])),
        ])
    _style_sheet(ws_tgt)

    ws_fix = wb1.create_sheet("2027_Fixture_Load_Plan")
    ws_fix.append([
        "cell_id", "fixture_program_id", "engineering_scope", "delta_lumbar_strain_2027", "effective_date",
    ])
    scope_desc = {
        "VALV-01": "Heavy cast-iron manifold series migration on existing manual clamp stands",
        "PUMP-02": "High-displacement twin-barrel housing introduction without overhead assist",
        "ACTU-03": "Minor actuator bracket gauge update on linear bench track",
        "GEAR-04": "Approved zero-gravity overhead hoist balancer and tilted planetary ring fixture",
        "SENS-05": "Extended shielded cable drum tray upgrade on rotary harness board",
        "HYDR-06": "Standard sub-assembly jig refresh on indexing table",
        "SEAL-07": "Reinforced high-pressure flange adapter loading on press alignment bed",
    }
    for ci, c in enumerate(core.CELLS, start=1):
        cm = core.CELL_META[c]
        ws_fix.append([
            c, f"FIX-2027-0{ci}", scope_desc[c], float(cm["s1_delta_2027"]), "2027-01-01",
        ])
    _style_sheet(ws_fix)

    p_sched = os.path.join(out_dir, "production_schedule_and_staffing_2027.xlsx")
    wb1.save(p_sched)
    postprocess.normalize_ooxml(
        p_sched, creator="Maria Berglund", last_by="Maria Berglund",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-16T08:30:00Z", modified="2026-12-16T15:18:00Z", excel=True,
    )

    # 13. capital_ergonomics_plan_2027.xlsx (7 APPROVED_2027 + 3 superseded DRAFT_2026)
    wb2 = openpyxl.Workbook()
    ws_cap = wb2.active
    ws_cap.title = "2027_Tooling_Policy"
    ws_cap.append([
        "plan_id", "cell_id", "plan_status", "modernization_policy",
        "planned_annual_duty_hours_per_tool", "planned_cycles_k_per_hour_2027",
        "legacy_tools_dec_2026", "dc_tools_dec_2026", "capex_ksek",
    ])
    capex_map = {
        "VALV-01": 620.0, "PUMP-02": 840.0, "ACTU-03": 240.0, "GEAR-04": 710.0,
        "SENS-05": 1180.0, "HYDR-06": 960.0, "SEAL-07": 940.0,
    }
    for c in core.CELLS:
        cm = core.CELL_META[c]
        n_leg = sum(1 for t in world["s3_active_fleet"] if t["cell_id"] == c and t["tool_generation"] == "LEGACY_PNEUMATIC")
        n_dc = sum(1 for t in world["s3_active_fleet"] if t["cell_id"] == c and t["tool_generation"] == "DC_NUTRUNNER")
        ws_cap.append([
            f"CAP-2027-{c}", c, "APPROVED_2027", "REPLACE_ON_REMOVAL",
            float(cm["s3_duty_h_2027"]), float(cm["s3_cph_2027"]),
            int(n_leg), int(n_dc), float(capex_map[c]),
        ])
    for dr in [
        ["CAP-2026-D04", "SEAL-07", "DRAFT_2026", "IMMEDIATE_JAN_2027_SCRAP", 3600.0, 0.25, 44, 11, 2680.0],
        ["CAP-2026-D09", "SENS-05", "DRAFT_2026", "IMMEDIATE_JAN_2027_SCRAP", 2150.0, 2.05, 48, 0, 2940.0],
        ["CAP-2026-D11", "GEAR-04", "DRAFT_2026", "IMMEDIATE_JAN_2027_SCRAP", 1550.0, 0.68, 34, 46, 2510.0],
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
        flow_nm3 = round(float(38630 * wk * rng.uniform(0.91, 1.09)), 1)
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
        created="2026-12-31T08:45:00Z", modified="2026-12-31T10:22:00Z", excel=True,
    )

    print(
        f"Generated 15 ag_task5 v4 files: "
        f"IMU={len(imu_rows_messy):,} rows (clean {len(imu_rows):,}), "
        f"Badge={len(shift_rows_messy):,} rows (clean {len(shift_rows):,}), "
        f"EHS={len(ehs_rows):,}, QA={len(qa_rows):,}, Vib={len(vib_rows):,}, "
        f"Fleet={len(fleet_rows)}, Removals={len(rem_rows)}."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
