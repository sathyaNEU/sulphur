#!/usr/bin/env python3
"""Generate all 16 structured/spreadsheet raw operational files for ag_task5 v5.

Strict relational integrity, operational realism, zero signposts, and zero construction tells:
- Zero pre-computed stump features (no lock_band, officer_tier, days_since_overhaul, check_reason,
  campaign_flag, cum_shifts, attrition_rate, or a8_dose).
- 100% cross-file relational integrity:
  - Every operator in badge_shift_attendance_log_2024_2026.csv has a Swedish Mon-Fri weekday
    cert_issue_date <= first_shift_date in training_qualification_register_2026.csv.
  - MES weekly operator_hours in mes_batch_run_log_2024_2026.csv reconcile 1:1 (ratio = 1.0000)
    with badge shift hours for every cell-year.
  - Every acute MSD event in ehs_ergonomic_incident_log_2024_2026.csv and
    occupational_clinic_referrals_2024_2026.csv occurs on an actual attended badge shift of an
    active cell operator, with strictly disjoint (operator_id, shift_date) pairs across the six
    capture strata (fa_both/fa_ehs_only/fa_cl_only/sv_both/sv_ehs_only/sv_cl_only) and zero
    cross-match collisions; clinic log mixes realistic FOLLOW_UP_REHAB and non-MSD visits.
  - Every handheld check in tool_vibration_spot_checks_2024_2026.csv links cleanly on
    (tool_id, check_date) to the prior PREVENTIVE_OVERHAUL in
    tool_maintenance_work_orders_2024_2026.csv (which also carries non-resetting
    ROUTINE_LUBRICATION and TRIGGER_SWITCH_CHECK orders), with NO check_reason column.
  - Authentic mid-batch interleaved exact duplicate replay rows on both large CSVs
    (badge_shift_attendance_log_2024_2026.csv ~130k rows + 215 dupes;
    mes_batch_run_log_2024_2026.csv ~107k rows + 195 dupes).
  - Uniform ISO YYYY-MM-DD dates <= 2026-12-30 on all historical logs; OOXML workbooks scrubbed
    via postprocess.normalize_ooxml with distinct human creators and CET dates.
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


def _week_start(year, w):
    return dt.date(year, 1, 1) + dt.timedelta(days=7 * int(w))


def _week_idx_for_date(d_obj):
    return min((d_obj - dt.date(d_obj.year, 1, 1)).days // 7, 51)


def _week_workdays(year, w):
    ws = _week_start(year, w)
    out = []
    for k in range(7):
        d = ws + dt.timedelta(days=k)
        if d.year == year and d <= dt.date(year, 12, 30) and _is_se_workday(d):
            out.append(d)
    if not out:
        out = [_snap_se_workday(ws + dt.timedelta(days=3), min_date=dt.date(year, 1, 2), max_date=dt.date(year, 12, 30))]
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

    # -------------------------------------------------------------------------
    # 1. cell_code_crosswalk.csv
    # -------------------------------------------------------------------------
    _write_csv(
        os.path.join(out_dir, "cell_code_crosswalk.csv"),
        ["legacy_cell_code", "canonical_cell_code", "cell_name", "effective_cutover_date"],
        [[LEGACY_MAP[c], c, core.CELL_META[c]["name"], "2024-04-01"] for c in core.CELLS],
    )

    # -------------------------------------------------------------------------
    # 2. plant_safety_calendar_2024_2026.csv
    #    12 quarterly ISO 45001 safety-KPI reporting lock dates placed at
    #    week_start(yr, q_end_w) + 7 days so every shift_date AND every
    #    week_start_date in week w maps identically to (0-7d / 8-21d / 22+d).
    # -------------------------------------------------------------------------
    cal_rows = []
    reviewers = ["Maria Berglund", "Sven Eklund", "Kerstin Holm", "Henrik Soderberg"]
    for yr in (2024, 2025, 2026):
        for qi in range(4):
            q_end_w = qi * 13 + 12
            lock_d = _week_start(yr, q_end_w) + dt.timedelta(days=7)
            cal_rows.append([
                f"CAL-{yr}-Q{qi + 1}",
                yr,
                f"Q{qi + 1}",
                lock_d.isoformat(),
                "PLANT_WIDE_SAFETY_KPI_LOCK",
                reviewers[(yr + qi) % len(reviewers)],
            ])
    _write_csv(
        os.path.join(out_dir, "plant_safety_calendar_2024_2026.csv"),
        ["calendar_id", "year", "quarter", "audit_lock_date", "audit_scope", "review_authority"],
        cal_rows,
    )

    # -------------------------------------------------------------------------
    # 3. badge_shift_attendance_log_2024_2026.csv (~130k rows + 215 dupes)
    # -------------------------------------------------------------------------
    shift_raw = []
    op_first_shift = {}
    op_month_dates = {}     # (m, c, oid) -> list of (date_obj, sh_h)
    cell_wk_shifts = {}     # (c, yr, w) -> list of (oid, date_obj)
    cell_yr_badge_hrs = {}  # (c, yr) -> total badge hours

    for r in world["s2_monthly"]:
        m, c, oid = int(r["month"]), r["cell_id"], r["operator_id"]
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        wds = _month_workdays(y, mo)
        n_sh = int(r["shifts_worked"])
        cand_days = list(wds)
        first_wd = wds[0]
        if n_sh > len(cand_days):
            nd = calendar.monthrange(y, mo)[1]
            sats = [
                dt.date(y, mo, d)
                for d in range(1, nd + 1)
                if dt.date(y, mo, d).weekday() == 5 and dt.date(y, mo, d) > first_wd and dt.date(y, mo, d) not in core.SE_SHUTDOWNS
            ]
            cand_days.extend(sats)
        if n_sh <= len(cand_days):
            picks = sorted(rng.choice(len(cand_days), size=n_sh, replace=False).tolist())
            chosen_dates = [cand_days[idx] for idx in picks]
        else:
            nd = calendar.monthrange(y, mo)[1]
            extra = [
                dt.date(y, mo, d)
                for d in range(1, nd + 1)
                if dt.date(y, mo, d) > first_wd and dt.date(y, mo, d) not in cand_days and dt.date(y, mo, d) not in core.SE_SHUTDOWNS
            ]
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
            w_idx = _week_idx_for_date(d_obj)
            cell_wk_shifts.setdefault((c, d_obj.year, w_idx), []).append((oid, d_obj))
            cell_yr_badge_hrs[(c, d_obj.year)] = cell_yr_badge_hrs.get((c, d_obj.year), 0.0) + sh_h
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

    # -------------------------------------------------------------------------
    # 4. training_qualification_register_2026.csv (strictly Mon-Fri <= first shift)
    # -------------------------------------------------------------------------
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

    # -------------------------------------------------------------------------
    # 5. qa_assembly_defect_log_2024_2026.csv (strictly on attended shifts)
    # -------------------------------------------------------------------------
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

    # -------------------------------------------------------------------------
    # 6. ehs_officer_roster_2024_2026.csv (1,092 cell-weeks, NO strictness col!)
    # -------------------------------------------------------------------------
    s1_by_key = {(r["cell_id"], r["year"], r["week"]): r for r in world["s1_weeks"]}
    s3_by_key = {(r["cell_id"], r["year"], r["week"]): r for r in world["s3_weeks"]}

    roster_raw = []
    for r in world["s1_weeks"]:
        ws = _week_start(r["year"], r["week"])
        c_code = _cell_code_for_date(r["cell_id"], ws)
        roster_raw.append((ws, c_code, r["officer_id"], "ALL_SHIFTS"))
    roster_raw.sort(key=lambda x: (x[0], x[1]))
    roster_rows = [
        [f"ROS-{ws.year}-{i:04d}", ws.isoformat(), cc, off_id, cov]
        for i, (ws, cc, off_id, cov) in enumerate(roster_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "ehs_officer_roster_2024_2026.csv"),
        ["roster_id", "week_start_date", "cell_id", "intake_officer_id", "shift_coverage"],
        roster_rows,
    )

    # -------------------------------------------------------------------------
    # 7. mes_batch_run_log_2024_2026.csv (~107k clean rows + 195 exact dupes)
    #    Reconciles 1:1 to annual badge shift hours for every cell-year,
    #    carries exact weekly HEAVY_HOUSING share and exact weekly
    #    tool_trigger_hours (per 8-hour shift = s3_weeks["t_hrs"]).
    # -------------------------------------------------------------------------
    # Compute exact per-(cell, year) scaling from s1_weeks["hours"] to cell_yr_badge_hrs
    s1_yr_hrs = {}
    for r in world["s1_weeks"]:
        k = (r["cell_id"], r["year"])
        s1_yr_hrs[k] = s1_yr_hrs.get(k, 0.0) + float(r["hours"])

    mes_raw = []
    for c in core.CELLS:
        for yr in (2024, 2025, 2026):
            scale_cy = cell_yr_badge_hrs[(c, yr)] / max(s1_yr_hrs[(c, yr)], 1e-6)
            wk_targets = [float(s1_by_key[(c, yr, w)]["hours"]) * scale_cy for w in range(52)]
            # Absorb rounding difference on final week so cell-year sum matches badge hours to 0.01 h!
            wk_targets = [round(v, 2) for v in wk_targets]
            diff_cy = round(cell_yr_badge_hrs[(c, yr)] - sum(wk_targets), 2)
            wk_targets[-1] = round(wk_targets[-1] + diff_cy, 2)

            for w in range(52):
                r1 = s1_by_key[(c, yr, w)]
                r3 = s3_by_key[(c, yr, w)]
                hrs_w = wk_targets[w]
                h_w = float(r1["heavy_share"])
                t_w = float(r3["t_hrs"])
                wds = _week_workdays(yr, w)

                n_batches = 98  # 1,092 * 98 = 107,016 clean rows (+ 195 dupes = 107,211)
                n_heavy = max(1, min(n_batches - 1, int(round(n_batches * h_w))))
                n_std = n_batches - n_heavy

                hrs_heavy_tot = round(hrs_w * h_w, 2)
                hrs_std_tot = round(hrs_w - hrs_heavy_tot, 2)

                # Generate realistic per-batch operator_hours summing exactly to hrs_heavy_tot & hrs_std_tot
                def _split_hours(total_h, n_b):
                    raw_w = rng.lognormal(mean=0.0, sigma=0.22, size=n_b)
                    vals = np.round(total_h * raw_w / np.sum(raw_w), 2)
                    vals = np.maximum(vals, 0.50)
                    vals[-1] = round(total_h - float(np.sum(vals[:-1])), 2)
                    if vals[-1] < 0.50:
                        vals = np.full(n_b, round(total_h / n_b, 2))
                        vals[-1] = round(total_h - float(np.sum(vals[:-1])), 2)
                    return vals

                hv_hrs = _split_hours(hrs_heavy_tot, n_heavy)
                st_hrs = _split_hours(hrs_std_tot, n_std)
                all_hrs = np.concatenate([hv_hrs, st_hrs])
                all_cls = ["HEAVY_HOUSING"] * n_heavy + ["STANDARD_HOUSING"] * n_std

                # Exact weekly tool_trigger_hours total = hrs_w * (t_w / 8.0)
                trig_tot = round(hrs_w * (t_w / 8.0), 2)
                trig_raw = all_hrs * (t_w / 8.0) * rng.uniform(0.93, 1.07, size=n_batches)
                trig_vals = np.round(trig_tot * trig_raw / np.sum(trig_raw), 2)
                trig_vals = np.minimum(trig_vals, np.round(all_hrs * 0.94, 2))
                trig_diff = round(trig_tot - float(np.sum(trig_vals)), 2)
                # Distribute tiny rounding diff safely across largest batches
                order_big = np.argsort(-all_hrs)
                for bi in order_big:
                    if abs(trig_diff) < 1e-6:
                        break
                    room_up = round(float(all_hrs[bi] * 0.95 - trig_vals[bi]), 2)
                    room_dn = round(float(trig_vals[bi] - 0.10), 2)
                    if trig_diff > 0 and room_up > 0:
                        step = min(trig_diff, room_up)
                        trig_vals[bi] = round(float(trig_vals[bi] + step), 2)
                        trig_diff = round(trig_diff - step, 2)
                    elif trig_diff < 0 and room_dn > 0:
                        step = min(-trig_diff, room_dn)
                        trig_vals[bi] = round(float(trig_vals[bi] - step), 2)
                        trig_diff = round(trig_diff + step, 2)

                perm = rng.permutation(n_batches)
                for idx_p, bi in enumerate(perm.tolist()):
                    d_obj = wds[idx_p % len(wds)]
                    c_code = _cell_code_for_date(c, d_obj)
                    sc = "DAY_0700" if (idx_p % 3 != 0) else "LATE_1500"
                    oh = float(all_hrs[bi])
                    th = float(trig_vals[bi])
                    hc = all_cls[bi]
                    units = max(1, int(round(oh * float(rng.uniform(2.8, 5.2) if hc == "STANDARD_HOUSING" else rng.uniform(1.4, 2.8)))))
                    mes_raw.append((d_obj, c_code, sc, hc, oh, th, units))

    mes_raw.sort(key=lambda x: (x[0], x[1], x[2]))
    mes_rows = [
        [f"BAT-{d.year}-{i:06d}", d.isoformat(), cc, sc, hc, f"{oh:.2f}", f"{th:.2f}", u]
        for i, (d, cc, sc, hc, oh, th, u) in enumerate(mes_raw, start=1)
    ]
    mes_rows_messy = _interleave_duplicates(mes_rows, 195, rng)
    _write_csv(
        os.path.join(out_dir, "mes_batch_run_log_2024_2026.csv"),
        [
            "batch_run_id", "run_date", "cell_id", "shift_code",
            "housing_class", "operator_hours", "tool_trigger_hours", "units_completed",
        ],
        mes_rows_messy,
    )

    # -------------------------------------------------------------------------
    # 8. ehs_ergonomic_incident_log_2024_2026.csv &
    # 9. occupational_clinic_referrals_2024_2026.csv
    #    Strict disjoint (operator_id, shift_date) assignment across the 6
    #    capture strata per cell-week; ZERO cross-match collisions; on-site
    #    clinic INITIAL_ACUTE visit_date == onset_date == shift_date; plus
    #    realistic FOLLOW_UP_REHAB and non-MSD occupational clinic rows.
    # -------------------------------------------------------------------------
    ehs_raw = []     # (date_obj, c_code, oid, off_id, br, sev, lt)
    clinic_raw = []  # (visit_d, onset_d, c_code, oid, reason, vtype, csev, disp)

    body_regions = ["LUMBAR_LOWER_BACK", "SHOULDER_ROTATOR", "UPPER_BACK_TRAPEZIUS", "WRIST_FOREARM"]
    body_probs = [0.46, 0.26, 0.16, 0.12]
    sev_high = ["MEDICAL_TREATMENT", "RESTRICTED_DUTY"]
    sev_high_p = [0.65, 0.35]

    used_op_date = set()
    active_ops_by_cy = {}
    for (c, yr, w), lst in cell_wk_shifts.items():
        active_ops_by_cy.setdefault((c, yr), []).extend(lst)

    for r in world["s1_weeks"]:
        c, yr, w = r["cell_id"], r["year"], r["week"]
        off_id = r["officer_id"]
        pool = list(cell_wk_shifts.get((c, yr, w), []))
        # Filter out any (oid, d) already used (guaranteed unique across weeks anyway)
        pool = [p for p in pool if p not in used_op_date]
        n_need = (
            int(r["fa_both"]) + int(r["fa_ehs_only"]) + int(r["fa_cl_only"])
            + int(r["sv_both"]) + int(r["sv_ehs_only"]) + int(r["sv_cl_only"])
        )
        if n_need == 0:
            continue
        # Ensure enough unique (oid, shift_date) pairs in this cell-week
        if len(pool) < n_need:
            wds = _week_workdays(yr, w)
            ops_cy = sorted({oid for oid, _ in active_ops_by_cy[(c, yr)]})
            for d_fb in wds:
                for oid_fb in ops_cy:
                    if (oid_fb, d_fb) not in used_op_date and (oid_fb, d_fb) not in pool:
                        pool.append((oid_fb, d_fb))
                        if len(pool) >= n_need:
                            break
                if len(pool) >= n_need:
                    break
        pick_i = rng.choice(len(pool), size=n_need, replace=False).tolist()
        chosen = [pool[i] for i in pick_i]
        for pair in chosen:
            used_op_date.add(pair)

        ptr = 0

        def _emit_batch(count, in_ehs, in_clinic, is_sev):
            nonlocal ptr
            for _ in range(count):
                oid, d_obj = chosen[ptr]
                ptr += 1
                c_code = _cell_code_for_date(c, d_obj)
                br = str(rng.choice(body_regions, p=body_probs))
                if is_sev:
                    sev = str(rng.choice(sev_high, p=sev_high_p))
                else:
                    sev = "FIRST_AID_MODIFIED"
                lt = "YES" if sev == "RESTRICTED_DUTY" else "NO"
                if in_ehs:
                    ehs_raw.append((d_obj, c_code, oid, off_id, br, sev, lt))
                if in_clinic:
                    disp = "MODIFIED_DUTY" if sev == "FIRST_AID_MODIFIED" else ("PHYSICIAN_CARE" if sev == "MEDICAL_TREATMENT" else "RESTRICTED_WORK")
                    clinic_raw.append((d_obj, d_obj, c_code, oid, "ERGONOMIC_MUSCULOSKELETAL", "INITIAL_ACUTE", sev, disp))
                    # Realistic FOLLOW_UP_REHAB visit 7-21 days later for ~45% of acute clinic cases
                    if rng.random() < 0.45:
                        fu_raw = d_obj + dt.timedelta(days=int(rng.integers(7, 22)))
                        if fu_raw <= dt.date(2026, 12, 30):
                            fu_d = _snap_se_workday(fu_raw, min_date=d_obj + dt.timedelta(days=1), max_date=dt.date(2026, 12, 30))
                            if fu_d > d_obj:
                                clinic_raw.append((fu_d, d_obj, _cell_code_for_date(c, fu_d), oid, "ERGONOMIC_MUSCULOSKELETAL", "FOLLOW_UP_REHAB", sev, "REHAB_REVIEW"))

        _emit_batch(int(r["fa_both"]), True, True, False)
        _emit_batch(int(r["fa_ehs_only"]), True, False, False)
        _emit_batch(int(r["fa_cl_only"]), False, True, False)
        _emit_batch(int(r["sv_both"]), True, True, True)
        _emit_batch(int(r["sv_ehs_only"]), True, False, True)
        _emit_batch(int(r["sv_cl_only"]), False, True, True)

    # Add realistic non-MSD routine clinic visits (~1,800 across 2024-2026)
    non_msd_reasons = ["GENERAL_ILLNESS", "VISION_HEARING_SCREEN", "ANNUAL_FITNESS_EXAM", "SKIN_IRRITATION"]
    non_msd_probs = [0.36, 0.28, 0.24, 0.12]
    all_shifts_flat = [(c, oid, d) for (c, _, _), lst in cell_wk_shifts.items() for (oid, d) in lst]
    pick_nm = rng.choice(len(all_shifts_flat), size=1850, replace=False).tolist()
    for idx_nm in pick_nm:
        c, oid, d_obj = all_shifts_flat[idx_nm]
        c_code = _cell_code_for_date(c, d_obj)
        rsn = str(rng.choice(non_msd_reasons, p=non_msd_probs))
        clinic_raw.append((d_obj, d_obj, c_code, oid, rsn, "ROUTINE_CLINIC", "NON_INJURY", "CLEARED_FOR_DUTY"))

    ehs_raw.sort(key=lambda x: (x[0], x[2], x[1]))
    ehs_rows = [
        [f"EHS-{x[0].year}-{i:05d}", x[0].isoformat(), x[1], x[2], x[3], x[4], x[5], x[6]]
        for i, x in enumerate(ehs_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "ehs_ergonomic_incident_log_2024_2026.csv"),
        [
            "incident_id", "incident_date", "cell_id", "operator_id",
            "intake_officer_id", "body_region", "severity_tier", "lost_time_case",
        ],
        ehs_rows,
    )

    clinic_raw.sort(key=lambda x: (x[0], x[3], x[4], x[5]))
    clinic_rows = [
        [f"CLN-{x[0].year}-{i:05d}", x[0].isoformat(), x[1].isoformat(), x[2], x[3], x[4], x[5], x[6], x[7]]
        for i, x in enumerate(clinic_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "occupational_clinic_referrals_2024_2026.csv"),
        [
            "visit_id", "visit_date", "onset_date", "cell_id", "operator_id",
            "reason_code", "visit_type", "clinical_severity", "disposition",
        ],
        clinic_rows,
    )

    # -------------------------------------------------------------------------
    # 10. tool_maintenance_work_orders_2024_2026.csv &
    # 11. tool_vibration_spot_checks_2024_2026.csv (ZERO check_reason column!) &
    # 12. tool_vibration_incident_log_2024_2026.csv
    # -------------------------------------------------------------------------
    tools_by_cell = {
        c: [f"TL-{c[:3]}-{k:02d}" for k in range(1, core.CELL_META[c]["s3_n_tools"] + 1)]
        for c in core.CELLS
    }
    maint_techs = [f"MTECH-{k:02d}" for k in range(1, 15)]
    meters = [f"ACC-B&K-{k:02d}" for k in range(1, 7)]

    wo_raw = []       # (svc_date, c_code, tid, wo_type, tech_id, dt_min)
    ov_dates_by_cell = {c: [] for c in core.CELLS}

    for c in core.CELLS:
        # Baseline end-of-2023 overhaul on 2023-12-28 so every Jan-2024 tool has a prior overhaul!
        base_ov = dt.date(2023, 12, 28)
        ov_dates_by_cell[c].append(base_ov)
        for tid in tools_by_cell[c]:
            wo_raw.append((base_ov, LEGACY_MAP[c], tid, "PREVENTIVE_OVERHAUL", maint_techs[int(rng.integers(0, len(maint_techs)))], int(rng.integers(75, 130))))

        for yr in (2024, 2025, 2026):
            for w in range(52):
                r3 = s3_by_key[(c, yr, w)]
                if r3["overhaul"]:
                    ws = _week_start(yr, w)
                    ov_d = _snap_se_workday(ws, min_date=dt.date(yr, 1, 2), max_date=dt.date(yr, 12, 30))
                    if ov_d not in ov_dates_by_cell[c]:
                        ov_dates_by_cell[c].append(ov_d)
                    c_code = _cell_code_for_date(c, ov_d)
                    for tid in tools_by_cell[c]:
                        wo_raw.append((
                            ov_d, c_code, tid, "PREVENTIVE_OVERHAUL",
                            maint_techs[int(rng.integers(0, len(maint_techs)))],
                            int(rng.integers(75, 135)),
                        ))
                # Realistic non-resetting routine lubrication & trigger-switch checks
                if w % 4 == 2:
                    wds = _week_workdays(yr, w)
                    d_lub = wds[int(rng.integers(0, len(wds)))]
                    c_code = _cell_code_for_date(c, d_lub)
                    sub_t = rng.choice(tools_by_cell[c], size=max(3, len(tools_by_cell[c]) // 4), replace=False).tolist()
                    for tid in sub_t:
                        wtype = "ROUTINE_LUBRICATION" if rng.random() < 0.62 else "TRIGGER_SWITCH_CHECK"
                        wo_raw.append((
                            d_lub, c_code, tid, wtype,
                            maint_techs[int(rng.integers(0, len(maint_techs)))],
                            int(rng.integers(12, 35)),
                        ))
        ov_dates_by_cell[c].sort()

    wo_raw.sort(key=lambda x: (x[0], x[2], x[3]))
    wo_rows = [
        [f"MWO-{x[0].year}-{i:05d}", x[0].isoformat(), x[1], x[2], x[3], x[4], x[5]]
        for i, x in enumerate(wo_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "tool_maintenance_work_orders_2024_2026.csv"),
        ["work_order_id", "service_date", "cell_id", "tool_id", "work_order_type", "technician_id", "downtime_minutes"],
        wo_rows,
    )

    # Build exact overhaul intervals per (cell, year) to place spot-checks at exact elapsed days!
    sc_raw = []  # (check_date, c_code, tid, measured_ahv, meter_serial)
    ov_intervals_cy = {}
    for c in core.CELLS:
        ods = ov_dates_by_cell[c]
        for idx_o, d_start in enumerate(ods):
            d_end = ods[idx_o + 1] if idx_o + 1 < len(ods) else dt.date(2026, 12, 31)
            for yr in (2024, 2025, 2026):
                # Interval overlaps year yr if d_start < Jan 1 of yr+1 and d_end > Jan 1 of yr
                if d_start <= dt.date(yr, 12, 28) and d_end >= dt.date(yr, 1, 3):
                    lo_d = max(d_start + dt.timedelta(days=1), dt.date(yr, 1, 2))
                    hi_d = min(d_end - dt.timedelta(days=1), dt.date(yr, 12, 30))
                    if hi_d >= lo_d:
                        min_u = (lo_d - d_start).days
                        max_u = (hi_d - d_start).days
                        ov_intervals_cy.setdefault((c, yr), []).append((d_start, lo_d, hi_d, min_u, max_u))

    for sc in world["s3_spot_checks"]:
        c, yr = sc["cell_id"], int(sc["year"])
        u_tgt = float(sc["u_days"])
        eps_sc = float(sc["measured_ahv"] - core._a_hv_true(u_tgt))
        ivs = ov_intervals_cy[(c, yr)]
        # Prefer intervals that actually cover u_tgt
        good_ivs = [iv for iv in ivs if iv[3] <= u_tgt <= iv[4]]
        if good_ivs:
            d_start, lo_d, hi_d, _, _ = good_ivs[int(rng.integers(0, len(good_ivs)))]
            raw_d = d_start + dt.timedelta(days=int(round(u_tgt)))
            chk_d = _snap_se_workday(raw_d, min_date=lo_d, max_date=hi_d)
        else:
            # Pick interval with closest max_u
            d_start, lo_d, hi_d, _, _ = max(ivs, key=lambda iv: iv[4])
            raw_d = min(hi_d, max(lo_d, d_start + dt.timedelta(days=int(round(u_tgt)))))
            chk_d = _snap_se_workday(raw_d, min_date=lo_d, max_date=hi_d)

        u_actual = float((chk_d - d_start).days)
        a_meas = max(float(core._a_hv_true(u_actual) + eps_sc), 1.50)
        tid = tools_by_cell[c][int(rng.integers(0, len(tools_by_cell[c])))]
        c_code = _cell_code_for_date(c, chk_d)
        sc_raw.append((chk_d, c_code, tid, a_meas, meters[int(rng.integers(0, len(meters)))]))

    sc_raw.sort(key=lambda x: (x[0], x[2]))
    sc_rows = [
        [f"VSC-{x[0].year}-{i:05d}", x[0].isoformat(), x[1], x[2], f"{x[3]:.3f}", x[4]]
        for i, x in enumerate(sc_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "tool_vibration_spot_checks_2024_2026.csv"),
        ["check_id", "check_date", "cell_id", "tool_id", "measured_ahv_ms2", "meter_serial"],
        sc_rows,
    )

    # 12. tool_vibration_incident_log_2024_2026.csv (strictly on attended shifts, NO trigger_ms2 leak!)
    vib_symptoms = ["HAND_TINGLING_NUMBNESS", "WRIST_TORQUE_KICKBACK", "WHITE_FINGER_EPISODE", "GRIP_FATIGUE_REPORT"]
    vib_probs = [0.38, 0.27, 0.19, 0.16]
    vib_raw = []
    for r in world["s3_weeks"]:
        cnt = int(r["vib_events"])
        if cnt <= 0:
            continue
        c, yr, w = r["cell_id"], r["year"], r["week"]
        pool = cell_wk_shifts.get((c, yr, w), [])
        if not pool:
            pool = active_ops_by_cy[(c, yr)]
        picks = rng.choice(len(pool), size=cnt, replace=True).tolist()
        for pi in picks:
            oid, d_obj = pool[pi]
            c_code = _cell_code_for_date(c, d_obj)
            tid = tools_by_cell[c][int(rng.integers(0, len(tools_by_cell[c])))]
            vib_raw.append((d_obj, c_code, tid, oid, str(rng.choice(vib_symptoms, p=vib_probs))))
    vib_raw.sort(key=lambda x: (x[0], x[3], x[1]))
    vib_rows = [
        [f"VIB-{x[0].year}-{i:05d}", x[0].isoformat(), x[1], x[2], x[3], x[4]]
        for i, x in enumerate(vib_raw, start=1)
    ]
    _write_csv(
        os.path.join(out_dir, "tool_vibration_incident_log_2024_2026.csv"),
        ["vib_event_id", "event_date", "cell_id", "tool_id", "operator_id", "reported_symptom"],
        vib_rows,
    )

    # -------------------------------------------------------------------------
    # 13. production_schedule_and_staffing_2027.xlsx
    # -------------------------------------------------------------------------
    wb1 = openpyxl.Workbook()
    ws_tgt = wb1.active
    ws_tgt.title = "2027_Cell_Targets"
    ws_tgt.append([
        "cell_id", "cell_name", "planned_hours_2027",
        "planned_seats_2027", "active_seats_dec_2026", "heavy_housing_share_2027",
    ])
    for c in core.CELLS:
        cm = core.CELL_META[c]
        ws_tgt.append([
            c, cm["name"], float(cm["planned_hours_2027"]),
            int(cm["s2_seats_2027"]), int(len(world["s2_dec2026_active"][c])),
            float(cm["s1_h_2027"]),
        ])
    _style_sheet(ws_tgt)

    ws_mix = wb1.create_sheet("2027_Production_Mix_Notes")
    ws_mix.append([
        "cell_id", "program_id", "engineering_scope", "heavy_housing_share_2027", "effective_date",
    ])
    scope_desc = {
        "VALV-01": "Heavy cast-iron hydraulic valve block series migration on manual clamp stands",
        "PUMP-02": "High-displacement twin-barrel cast housing series ramp-up across primary build bays",
        "ACTU-03": "Standard aluminum linear actuator assembly expansion (+26 planned operator seats)",
        "GEAR-04": "Automated overhead crane transfer shifting heavy planetary housings off manual stands",
        "SENS-05": "Steady torque-sensor harness mix paired with consolidated spring and autumn customer campaigns",
        "HYDR-06": "Steady manifold sub-assembly mix following 2026 workforce expansion stabilization",
        "SEAL-07": "Steady high-pressure seal press mix with modest three-seat capacity addition",
    }
    for ci, c in enumerate(core.CELLS, start=1):
        cm = core.CELL_META[c]
        ws_mix.append([c, f"MIX-2027-0{ci}", scope_desc[c], float(cm["s1_h_2027"]), "2027-01-01"])
    _style_sheet(ws_mix)

    p_sched = os.path.join(out_dir, "production_schedule_and_staffing_2027.xlsx")
    wb1.save(p_sched)
    postprocess.normalize_ooxml(
        p_sched, creator="Maria Berglund", last_by="Maria Berglund",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-16T08:30:00Z", modified="2026-12-16T15:18:00Z", excel=True,
    )

    # -------------------------------------------------------------------------
    # 14. capital_ergonomics_plan_2027.xlsx
    #     7 APPROVED_2027 cells + 3 superseded DRAFT_2026 plans across both tabs.
    # -------------------------------------------------------------------------
    wb2 = openpyxl.Workbook()
    ws_plan = wb2.active
    ws_plan.title = "2027_Tooling_Maintenance_Plan"
    ws_plan.append([
        "plan_id", "cell_id", "plan_status", "active_pneumatic_tools",
        "scheduled_overhaul_interval_days", "planned_mean_trigger_hrs_per_shift", "maintenance_budget_ksek",
    ])
    budget_map = {
        "VALV-01": 640.0, "PUMP-02": 720.0, "ACTU-03": 810.0, "GEAR-04": 680.0,
        "SENS-05": 420.0, "HYDR-06": 690.0, "SEAL-07": 590.0,
    }
    for c in core.CELLS:
        cm = core.CELL_META[c]
        sch = world["s3_2027_sched"][c]
        ws_plan.append([
            f"CAP-2027-{c}", c, "APPROVED_2027", int(cm["s3_n_tools"]),
            int(cm["s3_2027_int"]), round(float(np.mean(sch["t_wk"])), 3), float(budget_map[c]),
        ])

    draft_specs = [
        ("CAP-2026-D04", "SENS-05", 50, 2.95, 3.55, 12, 1140.0),
        ("CAP-2026-D09", "HYDR-06", 178, 1.95, 5.35, 20, 410.0),
        ("CAP-2026-D11", "SEAL-07", 175, 1.95, 5.15, 20, 390.0),
    ]
    draft_scheds = {}
    for pid, c, dint, tb, tp, pw, bud in draft_specs:
        sch_d = core._build_52wk_schedule(dint, tb, tp, pw)
        draft_scheds[(pid, c)] = sch_d
        ws_plan.append([
            pid, c, "DRAFT_2026", int(core.CELL_META[c]["s3_n_tools"]),
            int(dint), round(float(np.mean(sch_d["t_wk"])), 3), float(bud),
        ])
    _style_sheet(ws_plan)

    ws_wk = wb2.create_sheet("2027_Weekly_Tooling_Schedule")
    ws_wk.append([
        "plan_id", "cell_id", "plan_status", "week_number", "week_start_date",
        "scheduled_overhaul_flag", "planned_trigger_hours_per_shift",
    ])
    for c in core.CELLS:
        sch = world["s3_2027_sched"][c]
        for w in range(52):
            ws_wk.append([
                f"CAP-2027-{c}", c, "APPROVED_2027", w + 1,
                _week_start(2027, w).isoformat(),
                "YES" if bool(sch["overhaul_wk"][w]) else "NO",
                round(float(sch["t_wk"][w]), 3),
            ])
    for pid, c, *_ in draft_specs:
        sch_d = draft_scheds[(pid, c)]
        for w in range(52):
            ws_wk.append([
                pid, c, "DRAFT_2026", w + 1,
                _week_start(2027, w).isoformat(),
                "YES" if bool(sch_d["overhaul_wk"][w]) else "NO",
                round(float(sch_d["t_wk"][w]), 3),
            ])
    _style_sheet(ws_wk)

    p_cap = os.path.join(out_dir, "capital_ergonomics_plan_2027.xlsx")
    wb2.save(p_cap)
    postprocess.normalize_ooxml(
        p_cap, creator="Sven Eklund", last_by="Sven Eklund",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-18T09:10:00Z", modified="2026-12-18T16:05:00Z", excel=True,
    )

    # -------------------------------------------------------------------------
    # 15. Distractor #1: plant_compressed_air_telemetry_2026.csv
    # -------------------------------------------------------------------------
    air_rows = []
    d0 = dt.date(2026, 1, 1)
    for di in range(364):  # Jan 1 through Dec 30, 2026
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

    # -------------------------------------------------------------------------
    # 16. Distractor #2: gothenburg_warehouse_pallet_shipments_2026.xlsx
    # -------------------------------------------------------------------------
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
        created="2026-12-30T08:45:00Z", modified="2026-12-30T14:22:00Z", excel=True,
    )

    print(
        f"Generated 16 ag_task5 v5 files: "
        f"Badge={len(shift_rows_messy):,} (clean {len(shift_rows):,}), "
        f"MES={len(mes_rows_messy):,} (clean {len(mes_rows):,}), "
        f"EHS={len(ehs_rows):,}, Clinic={len(clinic_rows):,}, QA={len(qa_rows):,}, "
        f"MaintWO={len(wo_rows):,}, SpotChecks={len(sc_rows):,}, Vib={len(vib_rows):,}."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
