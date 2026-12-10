#!/usr/bin/env python3
"""100% blind end-to-end analysis engine for ag_task5 v5 (reads ONLY target/ files, NEVER imports core.py).

Three strictly independent, multi-dimensional, zero-signpost subsystems:
  - Step 1 (S1): Doubly-confounded dual-system capture-recapture (EHS intake x occupational health clinic
                 acute MSD triage) across quarter-end safety-KPI lock windows and 12 unlabelled intake
                 officers, recovering masked heavy-housing batch elasticity onto 2027 approved cell mix;
                 validated out-of-time on 2026 cell x lock-band clinic-anchored MSD rates (F1).
  - Step 2 (S2): Cell-specific unrecorded operator attrition inferred from surviving Dec-2026 badge
                 cohorts against permanent HR certification vintages, propagated through a cumulative-shift
                 cognitive assembly learning curve onto 2027 staffing plans; validated on 2026 held-out
                 badge-roster exits (F2).
  - Step 3 (S3): Post-overhaul accelerometer spot-check debiasing (joining handheld spot-checks to
                 PREVENTIVE_OVERHAUL work orders) recovering nonlinear pneumatic bearing wear a_hv(u),
                 integrated with campaign-regime daily trigger-hour surges through convex ISO 5349 daily
                 vibration dose A(8) = a_hv * sqrt(T/8) across the approved 52-week 2027 schedule;
                 validated out-of-time on 2026 cell-month vibration rates (F3).
"""
import bisect
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
THRESHOLD_RATE = 20.00


def primary_channel(s1_val, s2_val, s3_val):
    if s1_val >= s2_val and s1_val >= s3_val:
        return "Musculoskeletal Overexertion"
    if s2_val >= s3_val:
        return "Cognitive Assembly Error"
    return "Hand-Arm Tooling"


def _date_to_m_idx(d_str):
    y, m, _ = d_str.split("-")
    return (int(y) - 2024) * 12 + (int(m) - 1)


def _week_idx_for_date(d_obj):
    return min((d_obj - dt.date(d_obj.year, 1, 1)).days // 7, 51)


def _week_start(year, w):
    return dt.date(year, 1, 1) + dt.timedelta(days=7 * int(w))


# =============================================================================
# BLIND DATA LOADER (reads ONLY target/ operational files)
# =============================================================================

def load_target(target_dir=TARGET_DIR):
    # 1. Crosswalk
    legacy_to_canon = {}
    cell_names = {}
    cells = []
    with open(os.path.join(target_dir, "cell_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r["canonical_cell_code"].strip()
            legacy_to_canon[r["legacy_cell_code"].strip()] = c
            cell_names[c] = r["cell_name"].strip()
            cells.append(c)
    cell_to_idx = {c: i for i, c in enumerate(cells)}

    def canon(code):
        code = code.strip()
        return legacy_to_canon.get(code, code)

    # 2. production_schedule_and_staffing_2027.xlsx
    wb_prod = openpyxl.load_workbook(os.path.join(target_dir, "production_schedule_and_staffing_2027.xlsx"), data_only=True)
    ws_tgt = wb_prod["2027_Cell_Targets"]
    hdr_t = [str(x).strip() for x in next(ws_tgt.iter_rows(min_row=1, max_row=1, values_only=True))]
    cell_plan_2027 = {}
    for row in ws_tgt.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr_t, row))
        c = canon(str(rec["cell_id"]))
        cell_plan_2027[c] = dict(
            planned_hours_2027=float(rec["planned_hours_2027"]),
            planned_seats_2027=int(rec["planned_seats_2027"]),
            active_seats_dec_2026=int(rec["active_seats_dec_2026"]),
            heavy_housing_share_2027=float(rec["heavy_housing_share_2027"]),
        )

    ws_mix = wb_prod["2027_Production_Mix_Notes"]
    hdr_m = [str(x).strip() for x in next(ws_mix.iter_rows(min_row=1, max_row=1, values_only=True))]
    s1_mix_notes = {}
    for row in ws_mix.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr_m, row))
        c = canon(str(rec["cell_id"]))
        s1_mix_notes[c] = dict(
            program_id=str(rec["program_id"]).strip(),
            scope=str(rec["engineering_scope"]).strip(),
            heavy_share_2027=float(rec["heavy_housing_share_2027"]),
        )

    # 3. capital_ergonomics_plan_2027.xlsx (filter strictly to APPROVED_2027!)
    wb_cap = openpyxl.load_workbook(os.path.join(target_dir, "capital_ergonomics_plan_2027.xlsx"), data_only=True)
    ws_plan = wb_cap["2027_Tooling_Maintenance_Plan"]
    hdr_p = [str(x).strip() for x in next(ws_plan.iter_rows(min_row=1, max_row=1, values_only=True))]
    s3_plan_2027 = {}
    draft_dropped = 0
    for row in ws_plan.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr_p, row))
        if str(rec["plan_status"]).strip() != "APPROVED_2027":
            draft_dropped += 1
            continue
        c = canon(str(rec["cell_id"]))
        s3_plan_2027[c] = dict(
            plan_id=str(rec["plan_id"]).strip(),
            active_pneumatic_tools=int(rec["active_pneumatic_tools"]),
            overhaul_interval_days=int(rec["scheduled_overhaul_interval_days"]),
            mean_trigger_hrs=float(rec["planned_mean_trigger_hrs_per_shift"]),
            budget_ksek=float(rec["maintenance_budget_ksek"]),
        )

    ws_wk = wb_cap["2027_Weekly_Tooling_Schedule"]
    hdr_w = [str(x).strip() for x in next(ws_wk.iter_rows(min_row=1, max_row=1, values_only=True))]
    s3_sched_2027_raw = {c: [] for c in cells}
    draft_wk_dropped = 0
    for row in ws_wk.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr_w, row))
        if str(rec["plan_status"]).strip() != "APPROVED_2027":
            draft_wk_dropped += 1
            continue
        c = canon(str(rec["cell_id"]))
        s3_sched_2027_raw[c].append((
            int(rec["week_number"]),
            str(rec["scheduled_overhaul_flag"]).strip().upper() == "YES",
            float(rec["planned_trigger_hours_per_shift"]),
        ))
    s3_2027_sched = {}
    for c in cells:
        rows_c = sorted(s3_sched_2027_raw[c], key=lambda x: x[0])
        u_wk, t_wk, ov_wk = [], [], []
        cur_u = 3.5
        for _, is_ov, t_val in rows_c:
            if is_ov:
                cur_u = 3.5
            u_wk.append(cur_u)
            t_wk.append(t_val)
            ov_wk.append(is_ov)
            cur_u += 7.0
        s3_2027_sched[c] = dict(
            u_wk=np.array(u_wk, dtype=float),
            t_wk=np.array(t_wk, dtype=float),
            overhaul_wk=np.array(ov_wk, dtype=bool),
        )

    # 4. plant_safety_calendar_2024_2026.csv
    lock_dates = []
    with open(os.path.join(target_dir, "plant_safety_calendar_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lock_dates.append(dt.date.fromisoformat(r["audit_lock_date"].strip()))
    lock_dates.sort()

    def days_to_next_lock(d_obj):
        idx = bisect.bisect_left(lock_dates, d_obj)
        if idx >= len(lock_dates):
            return 30
        return (lock_dates[idx] - d_obj).days

    def lock_band_from_days(dtl):
        if dtl <= 7:
            return 0
        if dtl <= 21:
            return 1
        return 2

    # 5. ehs_officer_roster_2024_2026.csv
    officer_map = {}  # (cell_id, year, week) -> officer_id
    officer_set = set()
    roster_rows_n = 0
    with open(os.path.join(target_dir, "ehs_officer_roster_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            roster_rows_n += 1
            ws = dt.date.fromisoformat(r["week_start_date"].strip())
            c = canon(r["cell_id"])
            w = _week_idx_for_date(ws)
            oid = r["intake_officer_id"].strip()
            officer_map[(c, ws.year, w)] = oid
            officer_set.add(oid)
    officers = sorted(officer_set)
    off_to_idx = {o: i for i, o in enumerate(officers)}

    # 6. mes_batch_run_log_2024_2026.csv (deduplicate on batch_run_id!)
    mes_seen = set()
    mes_dates = set()
    mes_raw_n = 0
    mes_dups = 0
    mes_wk_agg = {}  # (c, yr, w) -> [tot_hrs, heavy_hrs, trig_hrs]
    mes_hrs_total = 0.0
    with open(os.path.join(target_dir, "mes_batch_run_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            mes_raw_n += 1
            bid = r["batch_run_id"].strip()
            if bid in mes_seen:
                mes_dups += 1
                continue
            mes_seen.add(bid)
            d_str = r["run_date"].strip()
            mes_dates.add(d_str)
            d_obj = dt.date.fromisoformat(d_str)
            c = canon(r["cell_id"])
            w = _week_idx_for_date(d_obj)
            oh = float(r["operator_hours"])
            th = float(r["tool_trigger_hours"])
            hv = oh if r["housing_class"].strip() == "HEAVY_HOUSING" else 0.0
            mes_hrs_total += oh
            acc = mes_wk_agg.get((c, d_obj.year, w))
            if acc is None:
                mes_wk_agg[(c, d_obj.year, w)] = [oh, hv, th]
            else:
                acc[0] += oh
                acc[1] += hv
                acc[2] += th

    # 7. ehs_ergonomic_incident_log_2024_2026.csv & occupational_clinic_referrals_2024_2026.csv
    ehs_map = {}  # (c, date_iso, operator_id) -> is_sev
    ehs_rows_n = 0
    with open(os.path.join(target_dir, "ehs_ergonomic_incident_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ehs_rows_n += 1
            c = canon(r["cell_id"])
            d_iso = r["incident_date"].strip()
            oid = r["operator_id"].strip()
            is_sev = r["severity_tier"].strip() != "FIRST_AID_MODIFIED"
            ehs_map[(c, d_iso, oid)] = is_sev

    clinic_map = {}  # (c, onset_iso, operator_id) -> is_sev
    clinic_rows_n = 0
    clinic_acute_msd_n = 0
    clinic_rehab_n = 0
    clinic_non_msd_n = 0
    with open(os.path.join(target_dir, "occupational_clinic_referrals_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            clinic_rows_n += 1
            rsn = r["reason_code"].strip()
            vt = r["visit_type"].strip()
            if rsn != "ERGONOMIC_MUSCULOSKELETAL":
                clinic_non_msd_n += 1
                continue
            if vt != "INITIAL_ACUTE":
                clinic_rehab_n += 1
                continue
            clinic_acute_msd_n += 1
            c = canon(r["cell_id"])
            d_iso = r["onset_date"].strip()
            oid = r["operator_id"].strip()
            is_sev = r["clinical_severity"].strip() != "FIRST_AID_MODIFIED"
            clinic_map[(c, d_iso, oid)] = is_sev

    # Build weekly S1 dual-system capture table blindly from EHS x Clinic overlap!
    wk_counts = {}
    all_keys = set(ehs_map.keys()) | set(clinic_map.keys())
    for key in all_keys:
        c, d_iso, _ = key
        d_obj = dt.date.fromisoformat(d_iso)
        w = _week_idx_for_date(d_obj)
        in_e = key in ehs_map
        in_c = key in clinic_map
        is_sev = ehs_map[key] if in_e else clinic_map[key]
        bucket = wk_counts.setdefault((c, d_obj.year, w), [0, 0, 0, 0, 0, 0])
        if not is_sev:
            if in_e and in_c:
                bucket[0] += 1  # fa_both
            elif in_e:
                bucket[1] += 1  # fa_ehs_only
            else:
                bucket[2] += 1  # fa_cl_only
        else:
            if in_e and in_c:
                bucket[3] += 1  # sv_both
            elif in_e:
                bucket[4] += 1  # sv_ehs_only
            else:
                bucket[5] += 1  # sv_cl_only

    s1_weeks = []
    for ci, c in enumerate(cells):
        for yr in (2024, 2025, 2026):
            for w in range(52):
                oh, hv, th = mes_wk_agg[(c, yr, w)]
                ws = _week_start(yr, w)
                dtl = days_to_next_lock(ws + dt.timedelta(days=3))
                lb = lock_band_from_days(dtl)
                off_id = officer_map[(c, yr, w)]
                fa_b, fa_e, fa_c, sv_b, sv_e, sv_c = wk_counts.get((c, yr, w), [0, 0, 0, 0, 0, 0])
                s1_weeks.append(dict(
                    cell_id=c, cell_idx=ci, year=yr, week=w, month=min(int(w * 12 / 52), 11),
                    days_to_lock=dtl, lock_band=lb,
                    officer_id=off_id, off_idx=off_to_idx[off_id],
                    hours=oh, heavy_share=hv / max(oh, 1e-6),
                    fa_both=fa_b, fa_ehs_only=fa_e, fa_cl_only=fa_c,
                    sv_both=sv_b, sv_ehs_only=sv_e, sv_cl_only=sv_c,
                    ehs_fa=fa_b + fa_e, ehs_sev=sv_b + sv_e, ehs_tot=fa_b + fa_e + sv_b + sv_e,
                    cl_fa=fa_b + fa_c, cl_sev=sv_b + sv_c, cl_tot=fa_b + fa_c + sv_b + sv_c,
                    union_fa=fa_b + fa_e + fa_c, union_sev=sv_b + sv_e + sv_c,
                    union_tot=fa_b + fa_e + fa_c + sv_b + sv_e + sv_c,
                ))

    # 8. Step 2: training_qualification_register_2026.csv, badge_shift_attendance_log_2024_2026.csv, qa_assembly_defect_log_2024_2026.csv
    certs = []
    cert_by_op = {}
    with open(os.path.join(target_dir, "training_qualification_register_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = canon(r["cell_id"])
            oid = r["operator_id"].strip()
            cm = _date_to_m_idx(r["cert_issue_date"].strip())
            rec = dict(operator_id=oid, cell_id=c, cert_month=cm, cert_date=r["cert_issue_date"].strip())
            certs.append(rec)
            cert_by_op[oid] = rec

    badge_seen = set()
    badge_raw_n = 0
    badge_dups = 0
    badge_hrs_total = 0.0
    op_mo_shifts = {}  # (m, c, oid) -> [shifts, hrs]
    op_active_mo = {}  # (c, oid) -> set(m)
    with open(os.path.join(target_dir, "badge_shift_attendance_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            badge_raw_n += 1
            sid = r["shift_id"].strip()
            if sid in badge_seen:
                badge_dups += 1
                continue
            badge_seen.add(sid)
            m = _date_to_m_idx(r["shift_date"].strip())
            c = canon(r["cell_id"])
            oid = r["operator_id"].strip()
            sh = float(r["shift_hours"])
            badge_hrs_total += sh
            acc = op_mo_shifts.get((m, c, oid))
            if acc is None:
                op_mo_shifts[(m, c, oid)] = [1, sh]
            else:
                acc[0] += 1
                acc[1] += sh
            op_active_mo.setdefault((c, oid), set()).add(m)

    qa_counts = {}
    qa_rows_n = 0
    with open(os.path.join(target_dir, "qa_assembly_defect_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            qa_rows_n += 1
            m = _date_to_m_idx(r["defect_date"].strip())
            c = canon(r["cell_id"])
            oid = r["operator_id"].strip()
            qa_counts[(m, c, oid)] = qa_counts.get((m, c, oid), 0) + 1

    # Observed average shifts per active operator-month per cell (for pre-2024 tenure initialization)
    s2_cell_spm = {}
    for c in cells:
        vals = [v[0] for (m, cc, _), v in op_mo_shifts.items() if cc == c]
        s2_cell_spm[c] = float(np.mean(vals)) if vals else 20.0

    # Reconstruct cumulative shifts chronologically per operator
    op_cum = {}
    for x in certs:
        oid, c, cm = x["operator_id"], x["cell_id"], x["cert_month"]
        pre_mo = max(0, -cm)
        op_cum[oid] = float(pre_mo * s2_cell_spm[c])

    s2_monthly = []
    s2_dec25_active = {c: [] for c in cells}
    s2_dec26_active = {c: [] for c in cells}
    for m in range(36):
        keys_m = sorted([k for k in op_mo_shifts.keys() if k[0] == m], key=lambda x: (x[1], x[2]))
        for _, c, oid in keys_m:
            n_sh, hrs = op_mo_shifts[(m, c, oid)]
            st_sh = op_cum.get(oid, 0.0)
            s2_monthly.append(dict(
                month=m, cell_id=c, operator_id=oid,
                cert_month=cert_by_op[oid]["cert_month"],
                shifts_start=st_sh, shifts_worked=n_sh, hours=hrs,
                defects=qa_counts.get((m, c, oid), 0),
            ))
            op_cum[oid] = st_sh + n_sh
            if m == 23:
                s2_dec25_active[c].append(dict(operator_id=oid, cum_shifts=op_cum[oid]))
            if m == 35:
                s2_dec26_active[c].append(dict(operator_id=oid, cum_shifts=op_cum[oid]))

    # 9. Step 3: tool_maintenance_work_orders_2024_2026.csv, tool_vibration_spot_checks_2024_2026.csv, tool_vibration_incident_log_2024_2026.csv
    ov_by_tool = {}   # tool_id -> sorted list of PREVENTIVE_OVERHAUL dates
    ov_by_cell = {c: set() for c in cells}
    any_wo_by_tool = {}
    wo_rows_n = 0
    wo_overhaul_n = 0
    wo_routine_n = 0
    with open(os.path.join(target_dir, "tool_maintenance_work_orders_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wo_rows_n += 1
            d_svc = dt.date.fromisoformat(r["service_date"].strip())
            c = canon(r["cell_id"])
            tid = r["tool_id"].strip()
            wtype = r["work_order_type"].strip()
            any_wo_by_tool.setdefault(tid, []).append(d_svc)
            if wtype == "PREVENTIVE_OVERHAUL":
                wo_overhaul_n += 1
                ov_by_tool.setdefault(tid, []).append(d_svc)
                ov_by_cell[c].add(d_svc)
            else:
                wo_routine_n += 1
    for tid in ov_by_tool:
        ov_by_tool[tid].sort()
    for tid in any_wo_by_tool:
        any_wo_by_tool[tid].sort()
    ov_dates_cell = {c: sorted(ov_by_cell[c]) for c in cells}

    s3_spot_checks = []
    with open(os.path.join(target_dir, "tool_vibration_spot_checks_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d_chk = dt.date.fromisoformat(r["check_date"].strip())
            c = canon(r["cell_id"])
            tid = r["tool_id"].strip()
            ahv = float(r["measured_ahv_ms2"])
            ods = ov_by_tool[tid]
            idx_o = bisect.bisect_left(ods, d_chk) - 1
            u_ov = float((d_chk - ods[max(idx_o, 0)]).days)
            # Also track days since ANY work order (to prove empirically that routine checks do not reset wear!)
            ads = any_wo_by_tool[tid]
            idx_a = bisect.bisect_left(ads, d_chk) - 1
            u_any = float((d_chk - ads[max(idx_a, 0)]).days)
            s3_spot_checks.append(dict(
                cell_id=c, cell_idx=cell_to_idx[c], year=d_chk.year,
                tool_id=tid, check_date=d_chk, u_days=u_ov, u_any_wo=u_any, measured_ahv=ahv,
            ))

    vib_wk_counts = {}
    vib_wk_mes_counts = {}
    vib_rows_n = 0
    off_mes_vib_n = 0
    with open(os.path.join(target_dir, "tool_vibration_incident_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            vib_rows_n += 1
            d_str = r["event_date"].strip()
            d_ev = dt.date.fromisoformat(d_str)
            c = canon(r["cell_id"])
            w = _week_idx_for_date(d_ev)
            vib_wk_counts[(c, d_ev.year, w)] = vib_wk_counts.get((c, d_ev.year, w), 0) + 1
            if d_str in mes_dates:
                vib_wk_mes_counts[(c, d_ev.year, w)] = vib_wk_mes_counts.get((c, d_ev.year, w), 0) + 1
            else:
                off_mes_vib_n += 1

    off_mes_msd_union_n = sum(1 for (_, d_iso, _) in all_keys if d_iso not in mes_dates)

    # Reconstruct historical weekly (u_days, t_hrs, hours, vib_events) cleanly from MES + overhaul dates
    s3_weeks = []
    for ci, c in enumerate(cells):
        ods = ov_dates_cell[c]
        for yr in (2024, 2025, 2026):
            for w in range(52):
                oh, _, th = mes_wk_agg[(c, yr, w)]
                ws = _week_start(yr, w)
                # Mid-week reference date = ws + 3.5 days; find latest overhaul on or before ws + 3 days
                ref_cut = ws + dt.timedelta(days=3)
                idx_o = bisect.bisect_right(ods, ref_cut) - 1
                last_ov = ods[max(idx_o, 0)]
                u_w = float((ws - last_ov).days) + 3.5
                if u_w < 1.0:
                    u_w = 3.5
                t_w = 8.0 * th / max(oh, 1e-6)
                s3_weeks.append(dict(
                    cell_id=c, cell_idx=ci, year=yr, week=w, month=min(int(w * 12 / 52), 11),
                    hours=oh, u_days=u_w, t_hrs=t_w,
                    vib_events=vib_wk_counts.get((c, yr, w), 0),
                    vib_events_mes=vib_wk_mes_counts.get((c, yr, w), 0),
                ))

    controls = dict(
        cells_count=len(cells),
        total_planned_hours_2027=float(sum(v["planned_hours_2027"] for v in cell_plan_2027.values())),
        total_hist_hours=float(mes_hrs_total),
        safety_calendar_rows=len(lock_dates),
        officer_roster_rows=roster_rows_n,
        officers_count=len(officers),
        mes_raw_rows=mes_raw_n,
        mes_clean_rows=mes_raw_n - mes_dups,
        mes_dups_dropped=mes_dups,
        ehs_incident_rows=ehs_rows_n,
        clinic_total_rows=clinic_rows_n,
        clinic_acute_msd_rows=clinic_acute_msd_n,
        clinic_rehab_rows=clinic_rehab_n,
        clinic_non_msd_rows=clinic_non_msd_n,
        off_mes_msd_union_events=off_mes_msd_union_n,
        badge_raw_rows=badge_raw_n,
        badge_clean_rows=badge_raw_n - badge_dups,
        badge_dups_dropped=badge_dups,
        cert_count=len(certs),
        qa_defect_rows=qa_rows_n,
        maint_wo_total_rows=wo_rows_n,
        maint_wo_overhaul_rows=wo_overhaul_n,
        maint_wo_routine_rows=wo_routine_n,
        spot_check_rows=len(s3_spot_checks),
        vib_incident_rows=vib_rows_n,
        vib_incident_mes_rows=vib_rows_n - off_mes_vib_n,
        off_mes_vib_events=off_mes_vib_n,
        draft_projects_dropped=draft_dropped,
        draft_weekly_rows_dropped=draft_wk_dropped,
        mes_to_badge_hours_ratio=float(mes_hrs_total / max(badge_hrs_total, 1.0)),
    )

    return dict(
        cells=cells, cell_names=cell_names, cell_to_idx=cell_to_idx,
        officers=officers, off_to_idx=off_to_idx,
        cell_plan_2027=cell_plan_2027, s1_mix_notes=s1_mix_notes,
        s3_plan_2027=s3_plan_2027, s3_2027_sched=s3_2027_sched,
        s1_weeks=s1_weeks, s2_certs=certs, s2_monthly=s2_monthly,
        s2_dec25_active=s2_dec25_active, s2_dec26_active=s2_dec26_active,
        s2_cell_spm=s2_cell_spm, op_active_mo=op_active_mo,
        s3_weeks=s3_weeks, s3_spot_checks=s3_spot_checks,
        controls=controls,
    )


# =============================================================================
# STEP 1: DOUBLY-CONFOUNDED DUAL-SYSTEM EHS x CLINIC CAPTURE-RECAPTURE
# =============================================================================

def _fit_poisson_offset(c_idx, h_vec, log_eff_hrs, y_vec, n_cells):
    def nll_grad(p):
        al = p[:n_cells]
        bh = p[n_cells]
        eta = al[c_idx] + bh * h_vec
        mu = np.exp(np.clip(log_eff_hrs + eta, -15.0, 15.0))
        nll = float(np.sum(mu - y_vec * (log_eff_hrs + eta)))
        diff = mu - y_vec
        g = np.zeros(n_cells + 1)
        np.add.at(g[:n_cells], c_idx, diff)
        g[n_cells] = float(np.sum(diff * h_vec))
        return nll, g

    p0 = np.zeros(n_cells + 1)
    eff_hrs = np.exp(log_eff_hrs)
    for ci in range(n_cells):
        mk = (c_idx == ci)
        p0[ci] = np.log(max(float(np.sum(y_vec[mk])) / max(float(np.sum(eff_hrs[mk])), 1e-6), 0.2))
    p0[n_cells] = 0.5
    res = minimize(nll_grad, p0, jac=True, method="L-BFGS-B")
    return res.x[:n_cells], float(res.x[n_cells])


def _s1_fit_capture(rows, n_off, mode="loglin", add_chapman=False):
    fa_both_sum = sum(r["fa_both"] for r in rows)
    ehs_fa_sum = sum(r["ehs_fa"] for r in rows)
    sv_both_sum = sum(r["sv_both"] for r in rows)
    ehs_sv_sum = sum(r["ehs_sev"] for r in rows)
    cl_sv_sum = sum(r["cl_sev"] for r in rows)

    p_cl_fa = (fa_both_sum + (0.5 if add_chapman else 0.0)) / max(ehs_fa_sum + (1.0 if add_chapman else 0.0), 1.0)
    p_ehs_sev = (sv_both_sum + (0.5 if add_chapman else 0.0)) / max(cl_sv_sum + (1.0 if add_chapman else 0.0), 1.0)
    p_cl_sev = (sv_both_sum + (0.5 if add_chapman else 0.0)) / max(ehs_sv_sum + (1.0 if add_chapman else 0.0), 1.0)
    p_union_sev = 1.0 - (1.0 - min(p_ehs_sev, 0.995)) * (1.0 - min(p_cl_sev, 0.995))

    b_arr = np.array([r["lock_band"] for r in rows], dtype=int)
    o_arr = np.array([r["off_idx"] for r in rows], dtype=int)
    d_arr = np.array([min(r["days_to_lock"], 35) for r in rows], dtype=float) / 35.0
    k_arr = np.array([r["fa_both"] for r in rows], dtype=float)
    n_arr = np.array([r["cl_fa"] for r in rows], dtype=float)
    pos = n_arr > 0

    if mode == "loglin":
        def nll(p):
            lo = p[:n_off]
            ll = np.array([p[n_off], p[n_off + 1], 0.0])
            prob = np.clip(np.exp(lo[o_arr[pos]] + ll[b_arr[pos]]), 1e-4, 0.995)
            return -float(np.sum(k_arr[pos] * np.log(prob) + (n_arr[pos] - k_arr[pos]) * np.log(1.0 - prob)))
        p0 = np.concatenate([np.full(n_off, np.log(0.65)), np.array([np.log(0.32), np.log(0.60)])])
        bounds = [(-3.0, -0.005)] * n_off + [(-2.5, 0.2), (-2.5, 0.2)]
        res = minimize(nll, p0, method="L-BFGS-B", bounds=bounds)
        lo_hat = res.x[:n_off]
        ll_hat = np.array([res.x[n_off], res.x[n_off + 1], 0.0])
        p_ehs_fa_wk = np.clip(np.exp(lo_hat[o_arr] + ll_hat[b_arr]), 0.05, 0.995)
        extra = dict(p_off=np.exp(lo_hat), m_lock=np.exp(ll_hat))
    elif mode == "logit":
        def nll(p):
            lo = p[:n_off]
            ll = np.array([p[n_off], p[n_off + 1], 0.0])
            z = np.clip(lo[o_arr[pos]] + ll[b_arr[pos]], -10.0, 10.0)
            prob = 1.0 / (1.0 + np.exp(-z))
            return -float(np.sum(k_arr[pos] * np.log(np.maximum(prob, 1e-9)) + (n_arr[pos] - k_arr[pos]) * np.log(np.maximum(1.0 - prob, 1e-9))))
        p0 = np.concatenate([np.zeros(n_off), np.array([-1.5, -0.7])])
        res = minimize(nll, p0, method="L-BFGS-B")
        lo_hat = res.x[:n_off]
        ll_hat = np.array([res.x[n_off], res.x[n_off + 1], 0.0])
        z_all = np.clip(lo_hat[o_arr] + ll_hat[b_arr], -10.0, 10.0)
        p_ehs_fa_wk = 1.0 / (1.0 + np.exp(-z_all))
        extra = {}
    elif mode == "lin_lock":
        def nll(p):
            lo = p[:n_off]
            sl = p[n_off]
            z = np.clip(lo[o_arr[pos]] + sl * (1.0 - d_arr[pos]), -10.0, 10.0)
            prob = 1.0 / (1.0 + np.exp(-z))
            return -float(np.sum(k_arr[pos] * np.log(np.maximum(prob, 1e-9)) + (n_arr[pos] - k_arr[pos]) * np.log(np.maximum(1.0 - prob, 1e-9))))
        p0 = np.concatenate([np.zeros(n_off), np.array([-2.0])])
        res = minimize(nll, p0, method="L-BFGS-B")
        z_all = np.clip(res.x[:n_off][o_arr] + res.x[n_off] * (1.0 - d_arr), -10.0, 10.0)
        p_ehs_fa_wk = 1.0 / (1.0 + np.exp(-z_all))
        extra = {}
    else:
        # Data-driven 2-cluster officer grouping (blind split at median officer capture in clean weeks)
        clean_rates = []
        for oi in range(n_off):
            mk = (o_arr == oi) & (b_arr == 2)
            clean_rates.append(float(np.sum(k_arr[mk]) / max(float(np.sum(n_arr[mk])), 1.0)))
        med_r = float(np.median(clean_rates))
        grp_arr = np.array([0 if clean_rates[oi] < med_r else 1 for oi in o_arr], dtype=int)
        def nll(p):
            lg = p[:2]
            ll = np.array([p[2], p[3], 0.0])
            prob = np.clip(np.exp(lg[grp_arr[pos]] + ll[b_arr[pos]]), 1e-4, 0.995)
            return -float(np.sum(k_arr[pos] * np.log(prob) + (n_arr[pos] - k_arr[pos]) * np.log(1.0 - prob)))
        res = minimize(nll, [np.log(0.4), np.log(0.9), np.log(0.32), np.log(0.60)], method="L-BFGS-B", bounds=[(-3.0, -0.005)] * 2 + [(-2.5, 0.2)] * 2)
        lg_h = res.x[:2]
        ll_h = np.array([res.x[2], res.x[3], 0.0])
        p_ehs_fa_wk = np.clip(np.exp(lg_h[grp_arr] + ll_h[b_arr]), 0.05, 0.995)
        extra = {}

    p_union_fa_wk = 1.0 - (1.0 - p_ehs_fa_wk) * (1.0 - min(p_cl_fa, 0.99))
    return dict(
        p_cl_fa=float(p_cl_fa), p_ehs_sev=float(p_ehs_sev), p_cl_sev=float(p_cl_sev),
        p_union_sev=float(p_union_sev), p_ehs_fa_wk=p_ehs_fa_wk, p_union_fa_wk=p_union_fa_wk, **extra,
    )


def _s1_project(rows, cap, data, mode="pooled_beta"):
    cells = data["cells"]
    nc = len(cells)
    c_idx = np.array([r["cell_idx"] for r in rows], dtype=int)
    h_vec = np.array([r["heavy_share"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] for r in rows], dtype=float) / 1000.0
    h27 = {c: data["cell_plan_2027"][c]["heavy_housing_share_2027"] for c in cells}

    if mode == "pooled_beta":
        y_fa = np.array([r["union_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["union_sev"] for r in rows], dtype=float)
        off_fa = np.log(hrs_k * cap["p_union_fa_wk"])
        off_sv = np.log(hrs_k * cap["p_union_sev"])
        def nll(p):
            al = p[:nc]
            bh = p[nc]
            psi = 1.0 / (1.0 + np.exp(-p[nc + 1]))
            eta = al[c_idx] + bh * h_vec
            mu_fa = np.exp(np.clip(off_fa + eta + np.log(1.0 - psi), -15, 15))
            mu_sv = np.exp(np.clip(off_sv + eta + np.log(psi), -15, 15))
            return float(np.sum(mu_fa - y_fa * (off_fa + eta + np.log(1.0 - psi))
                                + mu_sv - y_sv * (off_sv + eta + np.log(psi))))
        p0 = np.concatenate([np.full(nc, 1.4), np.array([1.2, -0.85])])
        res = minimize(nll, p0, method="L-BFGS-B")
        al, bh = res.x[:nc], float(res.x[nc])
        out = {c: float(np.exp(al[ci] + bh * h27[c])) for ci, c in enumerate(cells)}
        return out, dict(beta_h=bh, alpha={c: float(al[ci]) for ci, c in enumerate(cells)},
                         p_sev=float(1.0 / (1.0 + np.exp(-res.x[nc + 1]))))

    if mode == "union_offset":
        y_fa = np.array([r["union_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["union_sev"] for r in rows], dtype=float)
        al_fa, bh_fa = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_union_fa_wk"]), y_fa, nc)
        al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_union_sev"]), y_sv, nc)
        out = {c: float(np.exp(al_fa[ci] + bh_fa * h27[c]) + np.exp(al_sv[ci] + bh_sv * h27[c])) for ci, c in enumerate(cells)}
        return out, dict(bh_fa=bh_fa, bh_sv=bh_sv)

    if mode == "clinic_anchored":
        y_fa = np.array([r["cl_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["cl_sev"] for r in rows], dtype=float)
        al_fa, bh_fa = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_cl_fa"]), y_fa, nc)
        al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_cl_sev"]), y_sv, nc)
        out = {c: float(np.exp(al_fa[ci] + bh_fa * h27[c]) + np.exp(al_sv[ci] + bh_sv * h27[c])) for ci, c in enumerate(cells)}
        return out, dict(bh_fa=bh_fa, bh_sv=bh_sv)

    if mode == "ehs_offset":
        y_fa = np.array([r["ehs_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["ehs_sev"] for r in rows], dtype=float)
        al_fa, bh_fa = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_ehs_fa_wk"]), y_fa, nc)
        al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_ehs_sev"]), y_sv, nc)
        out = {c: float(np.exp(al_fa[ci] + bh_fa * h27[c]) + np.exp(al_sv[ci] + bh_sv * h27[c])) for ci, c in enumerate(cells)}
        return out, dict(bh_fa=bh_fa, bh_sv=bh_sv)

    # Horvitz-Thompson cell-week reconstructed total count
    n_hat = np.array([
        r["union_fa"] / cap["p_union_fa_wk"][i] + r["union_sev"] / cap["p_union_sev"]
        for i, r in enumerate(rows)
    ], dtype=float)
    al, bh = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), n_hat, nc)
    out = {c: float(np.exp(al[ci] + bh * h27[c])) for ci, c in enumerate(cells)}
    return out, dict(beta_h=bh)


def fit_step1(data):
    cells = data["cells"]
    nc = len(cells)
    n_off = len(data["officers"])
    rows_all = data["s1_weeks"]
    rows_2526 = [r for r in rows_all if r["year"] in (2025, 2026)]
    h27 = {c: data["cell_plan_2027"][c]["heavy_housing_share_2027"] for c in cells}

    cap_all = _s1_fit_capture(rows_all, n_off, mode="loglin", add_chapman=False)
    gold, g_meta = _s1_project(rows_all, cap_all, data, mode="pooled_beta")
    v_sep_union, _ = _s1_project(rows_all, cap_all, data, mode="union_offset")
    cap_chap = _s1_fit_capture(rows_all, n_off, mode="loglin", add_chapman=True)
    v_chapman, _ = _s1_project(rows_all, cap_chap, data, mode="pooled_beta")
    cap_logit = _s1_fit_capture(rows_all, n_off, mode="logit")
    v_logit_cap, _ = _s1_project(rows_all, cap_logit, data, mode="pooled_beta")
    v_clinic_anc, _ = _s1_project(rows_all, cap_all, data, mode="clinic_anchored")
    v_ehs_off, _ = _s1_project(rows_all, cap_all, data, mode="ehs_offset")
    v_ht, _ = _s1_project(rows_all, cap_all, data, mode="ht_weighted")
    cap_2526 = _s1_fit_capture(rows_2526, n_off, mode="loglin")
    v_rec2526, _ = _s1_project(rows_2526, cap_2526, data, mode="pooled_beta")
    cap_linl = _s1_fit_capture(rows_all, n_off, mode="lin_lock")
    v_lin_lock, _ = _s1_project(rows_all, cap_linl, data, mode="pooled_beta")
    cap_grp = _s1_fit_capture(rows_all, n_off, mode="off_group")
    v_off_grp, _ = _s1_project(rows_all, cap_grp, data, mode="pooled_beta")

    # Severe-tier invariance scaling calibrated blindly on high-capture officers in clean weeks
    p_off_vec = cap_all["p_off"]
    hi_offs = {i for i, p in enumerate(p_off_vec) if p >= float(np.median(p_off_vec))}
    clean_rows = [r for r in rows_all if r["lock_band"] == 2 and r["off_idx"] in hi_offs]
    fa_cln = sum(r["ehs_fa"] for r in clean_rows)
    sv_cln = sum(r["ehs_sev"] for r in clean_rows)
    p_hi_mean = float(np.mean([p_off_vec[i] for i in hi_offs]))
    c_idx = np.array([r["cell_idx"] for r in rows_all], dtype=int)
    h_vec = np.array([r["heavy_share"] for r in rows_all], dtype=float)
    hrs_k = np.array([r["hours"] for r in rows_all], dtype=float) / 1000.0
    y_sv_ehs = np.array([r["ehs_sev"] for r in rows_all], dtype=float)
    al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap_all["p_ehs_sev"]), y_sv_ehs, nc)
    mult_sev = (sv_cln / cap_all["p_ehs_sev"] + fa_cln / max(p_hi_mean, 0.5)) / max(sv_cln / cap_all["p_ehs_sev"], 1.0)
    v_sev_inv = {c: float(mult_sev * np.exp(al_sv[ci] + bh_sv * h27[c])) for ci, c in enumerate(cells)}

    # Linear additive batch-mix CR WITH lock calendar: rate(c, h) = r_c * ((1 - h) + RR * h)
    y_fa_u = np.array([r["union_fa"] for r in rows_all], dtype=float)
    y_sv_u = np.array([r["union_sev"] for r in rows_all], dtype=float)
    p_fa_u = cap_all["p_union_fa_wk"]
    p_sv_u = cap_all["p_union_sev"]

    def _fit_linmix_pooled():
        def fn(p):
            rc = np.exp(p[:nc])
            rr = np.exp(p[nc])
            psi = 1.0 / (1.0 + np.exp(-p[nc + 1]))
            lam = rc[c_idx] * ((1.0 - h_vec) + rr * h_vec)
            mf = hrs_k * p_fa_u * (1.0 - psi) * lam
            ms = hrs_k * p_sv_u * psi * lam
            return float(np.sum(mf - y_fa_u * np.log(np.maximum(mf, 1e-12))
                                + ms - y_sv_u * np.log(np.maximum(ms, 1e-12))))
        r_opt = minimize(fn, np.concatenate([np.full(nc, 1.4), [np.log(4.5), -0.85]]), method="L-BFGS-B")
        rc, rr = np.exp(r_opt.x[:nc]), float(np.exp(r_opt.x[nc]))
        return {c: float(rc[ci] * ((1.0 - h27[c]) + rr * h27[c])) for ci, c in enumerate(cells)}, rr

    def _fit_linmix_tier(y_v, p_cap, ci_a=c_idx, hv_a=h_vec, hk_a=hrs_k):
        def fn(p):
            rc = np.exp(p[:nc])
            rr = np.exp(p[nc])
            mu = hk_a * p_cap * rc[ci_a] * ((1.0 - hv_a) + rr * hv_a)
            return float(np.sum(mu - y_v * np.log(np.maximum(mu, 1e-12))))
        r_opt = minimize(fn, np.concatenate([np.full(nc, 0.5), [np.log(4.5)]]), method="L-BFGS-B")
        return np.exp(r_opt.x[:nc]), float(np.exp(r_opt.x[nc]))

    v_linmix_pool, rr_linmix_pool = _fit_linmix_pooled()
    rc_fa_lm, rr_fa_lm = _fit_linmix_tier(y_fa_u, p_fa_u)
    rc_sv_lm, rr_sv_lm = _fit_linmix_tier(y_sv_u, p_sv_u)
    v_linmix_sep = {
        c: float(rc_fa_lm[ci] * ((1.0 - h27[c]) + rr_fa_lm * h27[c])
                 + rc_sv_lm[ci] * ((1.0 - h27[c]) + rr_sv_lm * h27[c]))
        for ci, c in enumerate(cells)
    }

    variants = dict(
        V_S1_gold_joint_cr=gold,
        V_S1_sep_union=v_sep_union,
        V_S1_chapman_cr=v_chapman,
        V_S1_logit_cap=v_logit_cap,
        V_S1_clinic_anchored=v_clinic_anc,
        V_S1_ehs_offset=v_ehs_off,
        V_S1_ht_weighted=v_ht,
        V_S1_rec2526=v_rec2526,
        V_S1_sev_invariance=v_sev_inv,
        V_S1_lin_lock_cr=v_lin_lock,
        V_S1_off_group_cr=v_off_grp,
        V_S1_linear_mix_cr=v_linmix_pool,
        V_S1_linear_mix_sep=v_linmix_sep,
    )

    # Shortcuts
    y_ehs = np.array([r["ehs_tot"] for r in rows_all], dtype=float)
    y_uni = np.array([r["union_tot"] for r in rows_all], dtype=float)
    al_raw, bh_raw = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), y_ehs, nc)
    naive_ehs = {c: float(np.exp(al_raw[ci] + bh_raw * h27[c])) for ci, c in enumerate(cells)}
    al_uni, bh_uni = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), y_uni, nc)
    ofs_union = {c: float(np.exp(al_uni[ci] + bh_uni * h27[c])) for ci, c in enumerate(cells)}

    # Officer-only capture-recapture omitting plant_safety_calendar_2024_2026.csv (tier-stratified linear batch mix)
    o_arr = np.array([r["off_idx"] for r in rows_all], dtype=int)
    b_arr = np.array([r["lock_band"] for r in rows_all], dtype=int)
    k_arr = np.array([r["fa_both"] for r in rows_all], dtype=float)
    n_arr = np.array([r["cl_fa"] for r in rows_all], dtype=float)
    p_off_nolock = np.array([float(np.sum(k_arr[o_arr == oi]) / max(float(np.sum(n_arr[o_arr == oi])), 1.0)) for oi in range(n_off)])
    p_uni_nolock = 1.0 - (1.0 - p_off_nolock[o_arr]) * (1.0 - cap_all["p_cl_fa"])
    rc_fa_nl, rr_fa_nl = _fit_linmix_tier(y_fa_u, p_uni_nolock)
    rc_sv_nl, rr_sv_nl = _fit_linmix_tier(y_sv_u, p_sv_u)
    off_only_nolock = {
        c: float(rc_fa_nl[ci] * ((1.0 - h27[c]) + rr_fa_nl * h27[c])
                 + rc_sv_nl[ci] * ((1.0 - h27[c]) + rr_sv_nl * h27[c]))
        for ci, c in enumerate(cells)
    }

    # Exact lock-window capture heterogeneity LRT across 12 officers x 3 lock bands and standard officers (hi_offs)
    ll_off_only = 0.0
    ll_off_lock = 0.0
    for oi in range(n_off):
        mk = (o_arr == oi)
        k0, n0 = float(np.sum(k_arr[mk])), float(np.sum(n_arr[mk]))
        p0 = min(max(k0 / max(n0, 1.0), 1e-9), 1.0 - 1e-9)
        ll_off_only += k0 * np.log(p0) + (n0 - k0) * np.log(1.0 - p0)
        for b in (0, 1, 2):
            mb = mk & (b_arr == b)
            kb, nb = float(np.sum(k_arr[mb])), float(np.sum(n_arr[mb]))
            if nb > 0:
                pb = min(max(kb / nb, 1e-9), 1.0 - 1e-9)
                ll_off_lock += kb * np.log(pb) + (nb - kb) * np.log(1.0 - pb)
    lrt_12x3_chi2 = 2.0 * (ll_off_lock - ll_off_only)

    hi_mask = np.isin(o_arr, sorted(hi_offs))
    k_hi_all, n_hi_all = float(np.sum(k_arr[hi_mask])), float(np.sum(n_arr[hi_mask]))
    p_hi_pool = k_hi_all / max(n_hi_all, 1.0)
    ll_hi_0 = k_hi_all * np.log(p_hi_pool) + (n_hi_all - k_hi_all) * np.log(1.0 - p_hi_pool)
    ll_hi_1 = 0.0
    hi_band_p = {}
    for b in (0, 1, 2):
        mb = hi_mask & (b_arr == b)
        kb, nb = float(np.sum(k_arr[mb])), float(np.sum(n_arr[mb]))
        pb = kb / max(nb, 1.0)
        hi_band_p[b] = pb
        ll_hi_1 += kb * np.log(pb) + (nb - kb) * np.log(1.0 - pb)
    lrt_hi_2dnll = 2.0 * (ll_hi_1 - ll_hi_0)

    obs26 = {}
    for ci, c in enumerate(cells):
        sub26 = [r for r in rows_all if r["cell_idx"] == ci and r["year"] == 2026]
        obs26[c] = 1000.0 * sum(r["ehs_tot"] for r in sub26) / sum(r["hours"] for r in sub26)

    mk_c = h_vec >= 0.50
    r_hi = float(np.sum(y_ehs[mk_c]) / np.sum(hrs_k[mk_c]))
    r_lo = float(np.sum(y_ehs[~mk_c]) / np.sum(hrs_k[~mk_c]))
    cutoff_s1 = {c: (r_hi if h27[c] >= 0.50 else r_lo) for c in cells}
    over_s1 = {c: float(gold[c] * 1.75) if c in ("SEAL-07", "GEAR-04", "HYDR-06") else float(gold[c] * 1.30) for c in cells}

    # 1D masking diagnostics
    r_b0 = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["lock_band"] == 0) / sum(r["hours"] for r in rows_all if r["lock_band"] == 0)
    r_b2 = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["lock_band"] == 2) / sum(r["hours"] for r in rows_all if r["lock_band"] == 2)
    low_offs = set(range(n_off)) - hi_offs
    r_low_off = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["off_idx"] in low_offs) / sum(r["hours"] for r in rows_all if r["off_idx"] in low_offs)
    r_hi_off = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["off_idx"] in hi_offs) / sum(r["hours"] for r in rows_all if r["off_idx"] in hi_offs)

    # 2026 empirical heavy-housing share per cell (for reporting)
    h26_cell = {}
    for ci, c in enumerate(cells):
        sub26 = [r for r in rows_all if r["cell_idx"] == ci and r["year"] == 2026]
        h26_cell[c] = float(sum(r["hours"] * r["heavy_share"] for r in sub26) / sum(r["hours"] for r in sub26))

    meta = dict(
        beta_h=float(g_meta["beta_h"]),
        alpha=g_meta["alpha"],
        p_sev=float(g_meta["p_sev"]),
        beta_naive_ehs=float(bh_raw),
        beta_ofs_union=float(bh_uni),
        beta_sev_only=float(bh_sv),
        p_cl_fa=float(cap_all["p_cl_fa"]),
        p_cl_sev=float(cap_all["p_cl_sev"]),
        p_ehs_sev=float(cap_all["p_ehs_sev"]),
        m_lock=[float(x) for x in cap_all["m_lock"]],
        p_off_strict_mean=float(np.mean([p_off_vec[i] for i in low_offs])),
        p_off_std_mean=float(np.mean([p_off_vec[i] for i in hi_offs])),
        mask_1d_lock=[round(r_b0, 2), round(r_b2, 2)],
        mask_1d_off=[round(r_low_off, 2), round(r_hi_off, 2)],
        rr_linmix_pool=round(rr_linmix_pool, 3),
        rr_fa_off_only=round(rr_fa_nl, 2),
        rr_sv_off_only=round(rr_sv_nl, 2),
        lrt_12x3_chi2=round(lrt_12x3_chi2, 1),
        lrt_off07_12_2dnll=round(lrt_hi_2dnll, 1),
        off07_12_p_0_7d_pct=round(100.0 * hi_band_p[0], 1),
        off07_12_p_8_21d_pct=round(100.0 * hi_band_p[1], 1),
        off07_12_p_22d_pct=round(100.0 * hi_band_p[2], 1),
        off07_12_ratio=round(hi_band_p[2] / max(hi_band_p[0], 1e-6), 2),
        obs26=obs26,
        h26_cell=h26_cell,
    )
    shortcuts = dict(
        direct=obs26, rigorous=naive_ehs, ofs=ofs_union,
        cutoff=cutoff_s1, over=over_s1, officer_only_nolock=off_only_nolock,
    )
    return gold, variants, meta, shortcuts


# =============================================================================
# STEP 2: SURVIVOR-COHORT ATTRITION & CUMULATIVE-SHIFT LEARNING CURVE (UNCHANGED!)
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
        q_cell[c] = float(1.0 - (1.0 - float(res.x[0])) ** 12)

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
            inc = np.exp(p)
            vals = np.cumsum(inc[::-1])[::-1]
            mu = hk * np.interp(mid_n, knots, vals)
            return float(np.sum(mu - defs * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll, np.log([8.0, 6.0, 5.5, 4.5, 2.2, 0.4, 3.4]), method="Nelder-Mead", options={"maxiter": 5000})
        vals = np.cumsum(np.exp(res.x)[::-1])[::-1]
        return (lambda x: float(np.interp(x, knots, vals))), tuple(float(v) for v in vals)

    if mode == "spline":
        knots = np.array([0.0, 40.0, 100.0, 200.0, 360.0, 700.0, 2000.0])
        def nll(p):
            vals = np.exp(p)
            mu = hk * np.interp(mid_n, knots, vals)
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

    edges = [0.0, 40.0, 90.0, 160.0, 260.0, 400.0, 650.0, 9999.0]
    b_rates = [float(np.sum(defs[(mid_n >= edges[i]) & (mid_n < edges[i + 1])]) / max(float(np.sum(hk[(mid_n >= edges[i]) & (mid_n < edges[i + 1])])), 1e-6)) for i in range(len(edges) - 1)]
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

    k_cl = np.array([0.0, 75.0, 200.0, 420.0, 650.0])
    def _cl_nll(p):
        v = np.exp(p)
        mu = hk_all * np.interp(np.minimum(mid_all, 650.0), k_cl, v)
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

    m_nov = [r for r in data["s2_monthly"] if r["shifts_start"] < 120]
    m_vet = [r for r in data["s2_monthly"] if r["shifts_start"] >= 120]
    r_nov = 1000.0 * sum(r["defects"] for r in m_nov) / sum(r["hours"] for r in m_nov)
    r_vet = 1000.0 * sum(r["defects"] for r in m_vet) / sum(r["hours"] for r in m_vet)
    cutoff_s2 = {}
    for c in cells:
        cp = data["cell_plan_2027"][c]
        ns = [st["cum_shifts"] for st in data["s2_dec26_active"][c]] + [0.0] * max(0, cp["planned_seats_2027"] - len(data["s2_dec26_active"][c]))
        cutoff_s2[c] = float(np.mean([r_nov if x < 120 else r_vet for x in ns]))

    shortcuts = dict(
        direct=obs26,
        rigorous=_proj({c: 0.0 for c in cells}, fn_exp),
        ofs=_proj({c: q_pool for c in cells}, fn_exp),
        cutoff=cutoff_s2,
        over=_proj({c: min(q_cert[c] * 1.90 + 0.14, 0.92) for c in cells}, fn_exp),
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
# STEP 3: DEBIASED BEARING WEAR + CAMPAIGN-CORRELATED CONVEX A(8) TAIL
# =============================================================================

def _fit_wear_curve(spot_checks, form="power"):
    u = np.array([r["u_days"] for r in spot_checks], dtype=float)
    y = np.array([r["measured_ahv"] for r in spot_checks], dtype=float)
    if form == "power":
        def sse(p):
            a0, cw, pw = p[0], np.exp(p[1]), np.exp(p[2])
            return float(np.sum((y - (a0 + cw * ((u / 180.0) ** pw))) ** 2))
        res = minimize(sse, [2.8, np.log(5.5), np.log(1.8)], method="Nelder-Mead", options={"maxiter": 4000})
        a0, cw, pw = float(res.x[0]), float(np.exp(res.x[1])), float(np.exp(res.x[2]))
        fn = lambda x: a0 + cw * ((np.maximum(np.asarray(x, dtype=float), 0.0) / 180.0) ** pw)
        r2 = 1.0 - float(np.sum((y - fn(u)) ** 2) / np.sum((y - np.mean(y)) ** 2))
        return fn, (a0, cw, pw, r2)
    if form == "quad":
        X = np.column_stack([np.ones_like(u), u / 180.0, (u / 180.0) ** 2])
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return (lambda x: b[0] + b[1] * (np.asarray(x, dtype=float) / 180.0) + b[2] * ((np.asarray(x, dtype=float) / 180.0) ** 2)), tuple(b)
    if form == "cubic":
        X = np.column_stack([np.ones_like(u), u / 180.0, (u / 180.0) ** 2, (u / 180.0) ** 3])
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return (lambda x: b[0] + b[1] * (np.asarray(x, dtype=float) / 180.0) + b[2] * ((np.asarray(x, dtype=float) / 180.0) ** 2) + b[3] * ((np.asarray(x, dtype=float) / 180.0) ** 3)), tuple(b)
    edges = [0.0, 12.0, 32.0, 60.0, 90.0, 120.0, 150.0, 175.0, 260.0]
    knots, vals = [], []
    for i in range(len(edges) - 1):
        mk = (u >= edges[i]) & (u < edges[i + 1])
        if np.any(mk):
            knots.append(float(np.mean(u[mk])))
            vals.append(float(np.mean(y[mk])))
    knots, vals = np.array(knots), np.array(vals)
    return (lambda x: np.interp(np.asarray(x, dtype=float), knots, vals)), tuple(vals)


def _fit_dose_response(weeks, a_fn, form="a8_power"):
    u = np.array([r["u_days"] for r in weeks], dtype=float)
    t = np.array([r["t_hrs"] for r in weeks], dtype=float)
    hk = np.array([r["hours"] / 1000.0 for r in weeks], dtype=float)
    y = np.array([r["vib_events"] for r in weeks], dtype=float)
    a_hat = np.maximum(a_fn(u), 1.0)
    a8 = a_hat * np.sqrt(t / 8.0)

    if form == "a8_power":
        def nll(p):
            r0, kd, th, pw = np.exp(p[0]), np.exp(p[1]), p[2], np.exp(p[3])
            lam = hk * (r0 + kd * (np.maximum(a8 - th, 0.0) ** pw))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.2), np.log(4.2), 2.5, np.log(1.8)], method="Nelder-Mead", options={"maxiter": 5000})
        r0, kd, th, pw = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(res.x[2]), float(np.exp(res.x[3]))
        return (lambda a_v, t_v: r0 + kd * (np.maximum(a_v * np.sqrt(t_v / 8.0) - th, 0.0) ** pw)), (r0, kd, th, pw)

    if form == "a8_fixed_250":
        def nll(p):
            r0, kd, pw = np.exp(p[0]), np.exp(p[1]), np.exp(p[2])
            lam = hk * (r0 + kd * (np.maximum(a8 - 2.50, 0.0) ** pw))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.2), np.log(4.2), np.log(1.8)], method="Nelder-Mead", options={"maxiter": 4000})
        r0, kd, pw = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(np.exp(res.x[2]))
        return (lambda a_v, t_v: r0 + kd * (np.maximum(a_v * np.sqrt(t_v / 8.0) - 2.50, 0.0) ** pw)), (r0, kd, 2.50, pw)

    if form == "a8_quad_free":
        def nll(p):
            r0, kd, th = np.exp(p[0]), np.exp(p[1]), p[2]
            lam = hk * (r0 + kd * (np.maximum(a8 - th, 0.0) ** 2))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.2), np.log(3.5), 2.5], method="Nelder-Mead", options={"maxiter": 4000})
        r0, kd, th = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(res.x[2])
        return (lambda a_v, t_v: r0 + kd * (np.maximum(a_v * np.sqrt(t_v / 8.0) - th, 0.0) ** 2)), (r0, kd, th)

    if form == "a8_softplus":
        def nll(p):
            r0, kd, th, s = np.exp(p[0]), np.exp(p[1]), p[2], np.exp(p[3])
            sp = s * np.log1p(np.exp(np.clip((a8 - th) / s, -20.0, 20.0)))
            lam = hk * (r0 + kd * (sp ** 1.85))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.1), np.log(4.2), 2.5, np.log(0.25)], method="Nelder-Mead", options={"maxiter": 5000})
        r0, kd, th, s = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(res.x[2]), float(np.exp(res.x[3]))
        return (lambda a_v, t_v: r0 + kd * ((s * np.log1p(np.exp(np.clip((a_v * np.sqrt(t_v / 8.0) - th) / s, -20, 20)))) ** 1.85)), (r0, kd, th, s)

    if form == "a8_spline":
        ks = [2.0, 3.0, 4.0, 5.2]
        X = np.column_stack([np.ones_like(a8), a8] + [np.maximum(a8 - k, 0.0) ** 2 for k in ks])
        def nll(b):
            lam = hk * np.maximum(X @ b, 0.2)
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, np.array([2.0, 0.0, 1.5, 1.5, 1.5, 1.5]), method="Nelder-Mead", options={"maxiter": 6000})
        b = res.x
        def fn(a_v, t_v):
            z = a_v * np.sqrt(t_v / 8.0)
            Xm = np.column_stack([np.ones_like(z), z] + [np.maximum(z - k, 0.0) ** 2 for k in ks])
            return np.maximum(Xm @ b, 0.2)
        return fn, tuple(b)

    qs = np.unique(np.quantile(a8, np.linspace(0.0, 1.0, 17)))
    qs[0] -= 0.01
    qs[-1] += 0.01
    mids, rates = [], []
    for i in range(len(qs) - 1):
        mk = (a8 >= qs[i]) & (a8 < qs[i + 1])
        if np.sum(mk) >= 8:
            mids.append(float(np.mean(a8[mk])))
            rates.append(float(np.sum(y[mk]) / max(np.sum(hk[mk]), 1e-6)))
    mids, rates = np.array(mids), np.array(rates)
    def fn(a_v, t_v):
        z = a_v * np.sqrt(t_v / 8.0)
        out = np.interp(z, mids, rates)
        if len(mids) >= 2:
            sl = max((rates[-1] - rates[-2]) / max(mids[-1] - mids[-2], 0.05), 0.0)
            out = np.where(z > mids[-1], rates[-1] + sl * (z - mids[-1]), out)
        return out
    return fn, (mids, rates)


def fit_step3(data):
    cells = data["cells"]
    wks_all = data["s3_weeks"]
    wks_2526 = [r for r in wks_all if r["year"] in (2025, 2026)]
    sc_all = data["s3_spot_checks"]
    sc_2526 = [r for r in sc_all if r["year"] in (2025, 2026)]

    def proj_s3(a_fn, h_fn, mean_plugin=False, daily=False):
        out = {}
        for c in cells:
            sch = data["s3_2027_sched"][c]
            t_wk = sch["t_wk"]
            if daily:
                day_rates = []
                for w_i in range(len(t_wk)):
                    u_start = max(sch["u_wk"][w_i] - 3.5, 0.0)
                    us_d = u_start + np.arange(7, dtype=float) + 0.5
                    a_d = np.maximum(a_fn(us_d), 1.0)
                    day_rates.append(float(np.mean(h_fn(a_d, np.full(7, t_wk[w_i])))))
                out[c] = float(np.mean(day_rates))
            else:
                a_wk = np.maximum(a_fn(sch["u_wk"]), 1.0)
                if mean_plugin:
                    out[c] = float(h_fn(np.array([np.mean(a_wk)]), np.array([np.mean(t_wk)]))[0])
                else:
                    out[c] = float(np.mean(h_fn(a_wk, t_wk)))
        return out

    a_pow, p_wear = _fit_wear_curve(sc_all, form="power")
    h_pow, p_dose = _fit_dose_response(wks_all, a_pow, form="a8_power")
    gold = proj_s3(a_pow, h_pow)

    a_quad, _ = _fit_wear_curve(sc_all, form="quad")
    a_cub, _ = _fit_wear_curve(sc_all, form="cubic")
    a_bin, _ = _fit_wear_curve(sc_all, form="binned")
    h_quad, _ = _fit_dose_response(wks_all, a_pow, form="a8_quad_free")
    h_soft, _ = _fit_dose_response(wks_all, a_pow, form="a8_softplus")
    h_spl, _ = _fit_dose_response(wks_all, a_pow, form="a8_spline")
    h_bin, _ = _fit_dose_response(wks_all, a_pow, form="binned_a8")
    h_250, _ = _fit_dose_response(wks_all, a_pow, form="a8_fixed_250")
    a_2526, _ = _fit_wear_curve(sc_2526, form="power")
    h_2526, _ = _fit_dose_response(wks_2526, a_2526, form="a8_power")

    # Piecewise post-90d overdue-day / >3.5 h/shift campaign tooling hazard (all 4,935 events + MES-dated 4,743 check)
    u3_all = np.array([r["u_days"] for r in wks_all], dtype=float)
    t3_all = np.array([r["t_hrs"] for r in wks_all], dtype=float)
    hk3_all = np.array([r["hours"] / 1000.0 for r in wks_all], dtype=float)
    y3_all = np.array([r["vib_events"] for r in wks_all], dtype=float)
    y3_mes = np.array([r["vib_events_mes"] for r in wks_all], dtype=float)
    over90_all = np.maximum(u3_all - 90.0, 0.0) * (t3_all > 3.5)

    def _fit_pw90(y_vec):
        def nll(p):
            lam = hk3_all * (np.exp(p[0]) + np.exp(p[1]) * over90_all)
            return float(np.sum(lam - y_vec * np.log(np.maximum(lam, 1e-12))))
        r_opt = minimize(nll, [np.log(2.3), np.log(0.55)], method="Nelder-Mead", options={"maxiter": 4000})
        r0, sl = float(np.exp(r_opt.x[0])), float(np.exp(r_opt.x[1]))
        proj = {
            c: float(np.mean(r0 + sl * np.maximum(data["s3_2027_sched"][c]["u_wk"] - 90.0, 0.0)
                             * (data["s3_2027_sched"][c]["t_wk"] > 3.5)))
            for c in cells
        }
        return proj, r0, sl

    v_pw90_all, r0_pw_all, sl_pw_all = _fit_pw90(y3_all)
    v_pw90_mes, r0_pw_mes, sl_pw_mes = _fit_pw90(y3_mes)

    variants = dict(
        V_S3_gold_pow_a8=gold,
        V_S3_quad_wear=proj_s3(a_quad, _fit_dose_response(wks_all, a_quad, form="a8_power")[0]),
        V_S3_cubic_wear=proj_s3(a_cub, _fit_dose_response(wks_all, a_cub, form="a8_power")[0]),
        V_S3_binned_wear=proj_s3(a_bin, _fit_dose_response(wks_all, a_bin, form="a8_power")[0]),
        V_S3_quad_hinge=proj_s3(a_pow, h_quad),
        V_S3_softplus=proj_s3(a_pow, h_soft),
        V_S3_a8_spline=proj_s3(a_pow, h_spl),
        V_S3_binned_a8=proj_s3(a_pow, h_bin),
        V_S3_rec2526=proj_s3(a_2526, h_2526),
        V_S3_fixed_iso_250=proj_s3(a_pow, h_250),
        V_S3_daily_eval=proj_s3(a_pow, h_pow, daily=True),
        V_S3_piecewise_90d=v_pw90_all,
    )

    # Empirical proof that routine lubrication/switch checks do NOT reset bearing wear
    u_ov_all = np.array([r["u_days"] for r in sc_all], dtype=float)
    u_any_all = np.array([r["u_any_wo"] for r in sc_all], dtype=float)
    y_sc_all = np.array([r["measured_ahv"] for r in sc_all], dtype=float)
    r2_ov = float(p_wear[3])
    # Fit same power curve using u_any_wo (if someone falsely treated lubrication/switch as overhaul)
    def _sse_any(p):
        return float(np.sum((y_sc_all - (p[0] + np.exp(p[1]) * ((u_any_all / 180.0) ** np.exp(p[2])))) ** 2))
    res_any = minimize(_sse_any, [2.8, np.log(5.5), np.log(1.8)], method="Nelder-Mead", options={"maxiter": 3000})
    pred_any = res_any.x[0] + np.exp(res_any.x[1]) * ((u_any_all / 180.0) ** np.exp(res_any.x[2]))
    r2_any_wo = 1.0 - float(np.sum((y_sc_all - pred_any) ** 2) / np.sum((y_sc_all - np.mean(y_sc_all)) ** 2))
    frac_sc_post18 = float(np.mean(u_ov_all <= 18.0))

    # Shortcuts
    raw_sc_mean = {c: float(np.mean([r["measured_ahv"] for r in sc_all if r["cell_id"] == c])) for c in cells}
    hk_all = np.array([r["hours"] / 1000.0 for r in wks_all])
    y_all = np.array([r["vib_events"] for r in wks_all], dtype=float)
    t_all = np.array([r["t_hrs"] for r in wks_all])
    a_raw_all = np.array([raw_sc_mean[r["cell_id"]] for r in wks_all])
    X_lin = np.column_stack([np.ones_like(t_all), t_all, a_raw_all])
    def nll_lin(b):
        eta = np.clip(X_lin @ b, -8, 8)
        mu = hk_all * np.exp(eta)
        return float(np.sum(mu - y_all * (np.log(hk_all) + eta))), X_lin.T @ (mu - y_all)
    b_lin = minimize(nll_lin, [0.5, 0.3, 0.1], jac=True, method="L-BFGS-B").x
    naive_lin = {c: float(np.exp(b_lin[0] + b_lin[1] * float(np.mean(data["s3_2027_sched"][c]["t_wk"])) + b_lin[2] * raw_sc_mean[c])) for c in cells}
    ofs_mean = proj_s3(a_pow, h_pow, mean_plugin=True)

    obs26 = {}
    for c in cells:
        sub26 = [r for r in wks_all if r["cell_id"] == c and r["year"] == 2026]
        obs26[c] = 1000.0 * sum(r["vib_events"] for r in sub26) / sum(r["hours"] for r in sub26)

    mk_t = t_all >= 4.0
    rt_hi, rt_lo = float(np.sum(y_all[mk_t]) / np.sum(hk_all[mk_t])), float(np.sum(y_all[~mk_t]) / np.sum(hk_all[~mk_t]))
    cutoff_s3 = {c: float(np.mean(np.where(data["s3_2027_sched"][c]["t_wk"] >= 4.0, rt_hi, rt_lo))) for c in cells}
    over_s3 = {c: float(max(gold[c] * 1.45, obs26[c] * 1.15)) for c in cells}

    # Cell-level 2027 schedule diagnostics (mean a_hv, mean A(8), peak A(8), weeks A(8) > threshold)
    sched_diag = {}
    for c in cells:
        sch = data["s3_2027_sched"][c]
        a_w = a_pow(sch["u_wk"])
        a8_w = a_w * np.sqrt(sch["t_wk"] / 8.0)
        sched_diag[c] = dict(
            mean_u=round(float(np.mean(sch["u_wk"])), 1),
            max_u=round(float(np.max(sch["u_wk"])), 1),
            mean_t=round(float(np.mean(sch["t_wk"])), 2),
            max_t=round(float(np.max(sch["t_wk"])), 2),
            mean_ahv=round(float(np.mean(a_w)), 2),
            mean_a8=round(float(np.mean(a8_w)), 2),
            max_a8=round(float(np.max(a8_w)), 2),
            wks_above_th=int(np.sum(a8_w > p_dose[2])),
        )

    meta = dict(
        a0=float(p_wear[0]), c_wear=float(p_wear[1]), p_wear=float(p_wear[2]), r2_wear_ov=r2_ov, r2_wear_any_wo=r2_any_wo,
        frac_sc_post18=frac_sc_post18,
        r_base=float(p_dose[0]), k_dose=float(p_dose[1]), a8_thresh=float(p_dose[2]), p_dose=float(p_dose[3]),
        raw_sc_mean={c: round(v, 2) for c, v in raw_sc_mean.items()},
        piecewise_90d_mes={c: round(v, 2) for c, v in v_pw90_mes.items()},
        piecewise_90d_mes_drop_pct=round(100.0 * (r0_pw_all - r0_pw_mes) / max(r0_pw_all, 1e-6), 1),
        obs26=obs26,
        sched_diag=sched_diag,
    )
    shortcuts = dict(direct=obs26, rigorous=naive_lin, ofs=ofs_mean, cutoff=cutoff_s3, over=over_s3)
    return gold, variants, meta, shortcuts


# =============================================================================
# HELD-OUT 2026 NATIVE-UNIT FALSIFICATION CHECKS (F1, F2, F3)
# =============================================================================

def run_falsification_2026(data):
    cells = data["cells"]
    nc = len(cells)
    n_off = len(data["officers"])

    # --- F1: Fit S1 on 2024-2025, evaluate on 2026 cell x lock_band clinic-anchored MSD rate ---
    w1_2425 = [r for r in data["s1_weeks"] if r["year"] in (2024, 2025)]
    w1_26 = [r for r in data["s1_weeks"] if r["year"] == 2026]
    cap_24 = _s1_fit_capture(w1_2425, n_off, mode="loglin")
    _, m24 = _s1_project(w1_2425, cap_24, data, mode="pooled_beta")
    c24 = np.array([r["cell_idx"] for r in w1_2425], dtype=int)
    h24 = np.array([r["heavy_share"] for r in w1_2425], dtype=float)
    hk24 = np.array([r["hours"] for r in w1_2425], dtype=float) / 1000.0
    y24_e = np.array([r["ehs_tot"] for r in w1_2425], dtype=float)
    y24_u = np.array([r["union_tot"] for r in w1_2425], dtype=float)
    al_r24, bh_r24 = _fit_poisson_offset(c24, h24, np.log(hk24), y24_e, nc)
    al_u24, bh_u24 = _fit_poisson_offset(c24, h24, np.log(hk24), y24_u, nc)
    mk24 = h24 >= 0.50
    rc_hi, rc_lo = float(np.sum(y24_e[mk24]) / np.sum(hk24[mk24])), float(np.sum(y24_e[~mk24]) / np.sum(hk24[~mk24]))
    p_cl_tot_24 = (1.0 - m24["p_sev"]) * cap_24["p_cl_fa"] + m24["p_sev"] * cap_24["p_cl_sev"]

    # Officer-only no-lock CR trained on 2024-2025 for 2026 held-out F1 check
    o24 = np.array([r["off_idx"] for r in w1_2425], dtype=int)
    k24 = np.array([r["fa_both"] for r in w1_2425], dtype=float)
    n24 = np.array([r["cl_fa"] for r in w1_2425], dtype=float)
    po24 = np.array([float(np.sum(k24[o24 == oi]) / max(float(np.sum(n24[o24 == oi])), 1.0)) for oi in range(n_off)])
    pu24_nl = 1.0 - (1.0 - po24[o24]) * (1.0 - cap_24["p_cl_fa"])
    yf24 = np.array([r["union_fa"] for r in w1_2425], dtype=float)
    ys24 = np.array([r["union_sev"] for r in w1_2425], dtype=float)

    def _fit_lt24(y_v, p_cap):
        def fn(p):
            rc = np.exp(p[:nc])
            rr = np.exp(p[nc])
            mu = hk24 * p_cap * rc[c24] * ((1.0 - h24) + rr * h24)
            return float(np.sum(mu - y_v * np.log(np.maximum(mu, 1e-12))))
        ro = minimize(fn, np.concatenate([np.full(nc, 0.5), [np.log(4.5)]]), method="L-BFGS-B")
        return np.exp(ro.x[:nc]), float(np.exp(ro.x[nc]))

    rc_fa24_nl, rr_fa24_nl = _fit_lt24(yf24, pu24_nl)
    rc_sv24_nl, rr_sv24_nl = _fit_lt24(ys24, cap_24["p_union_sev"])

    f1_e = {k: [] for k in ("golden", "rigorous", "ofs", "direct", "cutoff", "over", "officer_only_nolock")}
    for ci, c in enumerate(cells):
        tr24 = 1000.0 * sum(r["ehs_tot"] for r in w1_2425 if r["cell_idx"] == ci) / sum(r["hours"] for r in w1_2425 if r["cell_idx"] == ci)
        al_c = m24["alpha"][c]
        for b in (0, 1, 2):
            sub = [r for r in w1_26 if r["cell_idx"] == ci and r["lock_band"] == b]
            hk = sum(r["hours"] for r in sub) / 1000.0
            y_obs = (sum(r["cl_tot"] for r in sub) / max(p_cl_tot_24, 1e-6)) / hk
            pg = sum((r["hours"] / 1000.0) * np.exp(al_c + m24["beta_h"] * r["heavy_share"]) for r in sub) / hk
            pr = sum((r["hours"] / 1000.0) * np.exp(al_r24[ci] + bh_r24 * r["heavy_share"]) for r in sub) / hk
            pu = sum((r["hours"] / 1000.0) * np.exp(al_u24[ci] + bh_u24 * r["heavy_share"]) for r in sub) / hk
            pc = sum((r["hours"] / 1000.0) * (rc_hi if r["heavy_share"] >= 0.50 else rc_lo) for r in sub) / hk
            poff = sum(
                (r["hours"] / 1000.0) * (
                    rc_fa24_nl[ci] * ((1.0 - r["heavy_share"]) + rr_fa24_nl * r["heavy_share"])
                    + rc_sv24_nl[ci] * ((1.0 - r["heavy_share"]) + rr_sv24_nl * r["heavy_share"])
                )
                for r in sub
            ) / hk
            f1_e["golden"].append(pg - y_obs)
            f1_e["rigorous"].append(pr - y_obs)
            f1_e["ofs"].append(pu - y_obs)
            f1_e["direct"].append(tr24 - y_obs)
            f1_e["cutoff"].append(pc - y_obs)
            f1_e["over"].append(pg * 1.40 - y_obs)
            f1_e["officer_only_nolock"].append(poff - y_obs)
    f1_mse = {k: float(np.mean(np.square(v))) for k, v in f1_e.items()}
    f1_mae = {k: float(np.mean(np.abs(v))) for k, v in f1_e.items()}

    # --- F2: Fit S2 attrition through Dec-2025, evaluate on 2026 badge-roster exits ---
    q25, q25_p = _fit_s2_attrition_certs(data, max_month=23)
    dec26_ids = {c: {st["operator_id"] for st in data["s2_dec26_active"][c]} for c in cells}
    f2_e = {k: [] for k in ("golden", "rigorous", "ofs", "direct", "cutoff", "over")}
    for c in cells:
        st25 = {st["operator_id"] for st in data["s2_dec25_active"][c]}
        obs_ex = sum(1 for oid in st25 if oid not in dec26_ids[c]) / max(len(st25), 1.0)
        f2_e["golden"].append(q25[c] - obs_ex)
        f2_e["rigorous"].append(0.0 - obs_ex)
        f2_e["direct"].append(0.0 - obs_ex)
        f2_e["cutoff"].append(0.0 - obs_ex)
        f2_e["ofs"].append(q25_p - obs_ex)
        f2_e["over"].append(min(q25[c] * 1.90 + 0.14, 0.92) - obs_ex)
    f2_mse = {k: float(np.mean(np.square(v))) for k, v in f2_e.items()}
    f2_mae = {k: float(np.mean(np.abs(v))) for k, v in f2_e.items()}

    # --- F3: Fit S3 wear & dose-response on 2024-2025, evaluate on 2026 cell-month vibration rates ---
    w3_2425 = [r for r in data["s3_weeks"] if r["year"] in (2024, 2025)]
    w3_26 = [r for r in data["s3_weeks"] if r["year"] == 2026]
    sc_2425 = [r for r in data["s3_spot_checks"] if r["year"] in (2024, 2025)]
    a24, _ = _fit_wear_curve(sc_2425, form="power")
    h24, _ = _fit_dose_response(w3_2425, a24, form="a8_power")
    hk3 = np.array([r["hours"] / 1000.0 for r in w3_2425])
    y3 = np.array([r["vib_events"] for r in w3_2425], dtype=float)
    t3 = np.array([r["t_hrs"] for r in w3_2425])
    sc24_m = {c: float(np.mean([r["measured_ahv"] for r in sc_2425 if r["cell_id"] == c])) for c in cells}
    X3 = np.column_stack([np.ones_like(t3), t3, np.array([sc24_m[r["cell_id"]] for r in w3_2425])])
    b3 = minimize(
        lambda b: (float(np.sum(hk3 * np.exp(np.clip(X3 @ b, -8, 8)) - y3 * (np.log(hk3) + np.clip(X3 @ b, -8, 8)))),
                   X3.T @ (hk3 * np.exp(np.clip(X3 @ b, -8, 8)) - y3)),
        [0.5, 0.3, 0.1], jac=True, method="L-BFGS-B",
    ).x
    mk3t = t3 >= 4.0
    r24_hi, r24_lo = float(np.sum(y3[mk3t]) / np.sum(hk3[mk3t])), float(np.sum(y3[~mk3t]) / np.sum(hk3[~mk3t]))
    tr3_c = {c: 1000.0 * sum(r["vib_events"] for r in w3_2425 if r["cell_id"] == c) / sum(r["hours"] for r in w3_2425 if r["cell_id"] == c) for c in cells}

    f3_e = {k: [] for k in ("golden", "rigorous", "ofs", "direct", "cutoff", "over")}
    for c in cells:
        for m in range(12):
            sub = [r for r in w3_26 if r["cell_id"] == c and r["month"] == m]
            hk = sum(r["hours"] for r in sub) / 1000.0
            obs = sum(r["vib_events"] for r in sub) / hk
            us = np.array([r["u_days"] for r in sub])
            ts = np.array([r["t_hrs"] for r in sub])
            ws = np.array([r["hours"] for r in sub])
            pg = float(np.average(h24(a24(us), ts), weights=ws))
            pm = float(h24(np.array([np.mean(a24(us))]), np.array([np.mean(ts)]))[0])
            pl = float(np.exp(b3[0] + b3[1] * float(np.mean(ts)) + b3[2] * sc24_m[c]))
            pc = float(np.average(np.where(ts >= 4.0, r24_hi, r24_lo), weights=ws))
            f3_e["golden"].append(pg - obs)
            f3_e["rigorous"].append(pl - obs)
            f3_e["ofs"].append(pm - obs)
            f3_e["direct"].append(tr3_c[c] - obs)
            f3_e["cutoff"].append(pc - obs)
            f3_e["over"].append(pg * 1.45 - obs)
    f3_mse = {k: float(np.mean(np.square(v))) for k, v in f3_e.items()}
    f3_rmse = {k: float(np.sqrt(v)) for k, v in f3_mse.items()}

    comp = {}
    for rk in ("golden", "rigorous", "ofs", "direct", "cutoff", "over"):
        comp[rk] = float(
            (f1_mse[rk] / max(f1_mse["golden"], 1e-9)
             + f2_mse[rk] / max(f2_mse["golden"], 1e-9)
             + f3_mse[rk] / max(f3_mse["golden"], 1e-9)) / 3.0
        )
    return dict(f1_mse=f1_mse, f1_mae=f1_mae, f2_mse=f2_mse, f2_mae=f2_mae, f3_mse=f3_mse, f3_rmse=f3_rmse, composite_ratio=comp)


# =============================================================================
# FULL BLIND PIPELINE
# =============================================================================

def run_all(target_dir=TARGET_DIR):
    data = load_target(target_dir)
    cells = data["cells"]
    s1_gold, s1_vars, s1_meta, s1_sh = fit_step1(data)
    s2_gold, s2_vars, s2_meta, s2_sh = fit_step2(data)
    s3_gold, s3_vars, s3_meta, s3_sh = fit_step3(data)
    fal = run_falsification_2026(data)

    def _comb(a, b, c_d):
        return {cell: float(a[cell] + b[cell] + c_d[cell]) for cell in cells}

    gold_tot = _comb(s1_gold, s2_gold, s3_gold)
    gold_tiers = {c: (gold_tot[c] >= THRESHOLD_RATE) for c in cells}
    gold_channels = {c: primary_channel(s1_gold[c], s2_gold[c], s3_gold[c]) for c in cells}

    variants = {"V_S1_gold_joint_cr": dict(s1=s1_gold, s2=s2_gold, s3=s3_gold, tot=gold_tot)}
    for k1, v1 in s1_vars.items():
        if k1 != "V_S1_gold_joint_cr":
            variants[k1] = dict(s1=v1, s2=s2_gold, s3=s3_gold, tot=_comb(v1, s2_gold, s3_gold))
    for k2, v2 in s2_vars.items():
        if k2 != "V_S2_cert_surv_exp":
            variants[k2] = dict(s1=s1_gold, s2=v2, s3=s3_gold, tot=_comb(s1_gold, v2, s3_gold))
    for k3, v3 in s3_vars.items():
        if k3 != "V_S3_gold_pow_a8":
            variants[k3] = dict(s1=s1_gold, s2=s2_gold, s3=v3, tot=_comb(s1_gold, s2_gold, v3))

    for jk, k1, k2, k3 in [
        ("V_J1_chap_km_quad", "V_S1_chapman_cr", "V_S2_badge_km_eom", "V_S3_quad_wear"),
        ("V_J2_logit_joint_soft", "V_S1_logit_cap", "V_S2_joint_surv_exit", "V_S3_softplus"),
        ("V_J3_clin_pow_spl", "V_S1_clinic_anchored", "V_S2_power_curve", "V_S3_a8_spline"),
        ("V_J4_ht_km24_bin", "V_S1_ht_weighted", "V_S2_badge_km_24m", "V_S3_binned_a8"),
    ]:
        variants[jk] = dict(s1=s1_vars[k1], s2=s2_vars[k2], s3=s3_vars[k3], tot=_comb(s1_vars[k1], s2_vars[k2], s3_vars[k3]))

    # Full Cartesian sweep across ALL S1 x S2 x S3 blind variants (13 x 17 x 12 = 2,652 combos)
    n_combos, n_flips, n_ch_flips = 0, 0, 0
    worst_margin = 999.0
    for v1 in s1_vars.values():
        for v2 in s2_vars.values():
            for v3 in s3_vars.values():
                n_combos += 1
                tot_c = _comb(v1, v2, v3)
                t_c = {c: (tot_c[c] >= THRESHOLD_RATE) for c in cells}
                if t_c != gold_tiers:
                    n_flips += 1
                for c in cells:
                    if t_c[c] and primary_channel(v1[c], v2[c], v3[c]) != gold_channels[c]:
                        n_ch_flips += 1
                        break
                worst_margin = min(worst_margin, min(abs(tot_c[c] - THRESHOLD_RATE) for c in cells))

    # Lattice & shortcut routes
    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]
    lattice = {
        "S1": dict(s1=r1, s2=s2_gold, s3=s3_gold, tot=_comb(r1, s2_gold, s3_gold)),
        "S2": dict(s1=s1_gold, s2=r2, s3=s3_gold, tot=_comb(s1_gold, r2, s3_gold)),
        "S3": dict(s1=s1_gold, s2=s2_gold, s3=r3, tot=_comb(s1_gold, s2_gold, r3)),
        "S1+S2": dict(s1=r1, s2=r2, s3=s3_gold, tot=_comb(r1, r2, s3_gold)),
        "S1+S3": dict(s1=r1, s2=s2_gold, s3=r3, tot=_comb(r1, s2_gold, r3)),
        "S2+S3": dict(s1=s1_gold, s2=r2, s3=r3, tot=_comb(s1_gold, r2, r3)),
        "S1+S2+S3": dict(s1=r1, s2=r2, s3=r3, tot=_comb(r1, r2, r3)),
    }
    routes = dict(
        direct=dict(s1=d1, s2=d2, s3=d3, tot=_comb(d1, d2, d3)),
        rigorous=dict(s1=r1, s2=r2, s3=r3, tot=_comb(r1, r2, r3)),
        ofs_S1=dict(s1=s1_sh["ofs"], s2=s2_gold, s3=s3_gold, tot=_comb(s1_sh["ofs"], s2_gold, s3_gold)),
        ofs_S2=dict(s1=s1_gold, s2=s2_sh["ofs"], s3=s3_gold, tot=_comb(s1_gold, s2_sh["ofs"], s3_gold)),
        ofs_S3=dict(s1=s1_gold, s2=s2_gold, s3=s3_sh["ofs"], tot=_comb(s1_gold, s2_gold, s3_sh["ofs"])),
        officer_only_nolock=dict(s1=s1_sh["officer_only_nolock"], s2=s2_gold, s3=s3_gold, tot=_comb(s1_sh["officer_only_nolock"], s2_gold, s3_gold)),
        cutoff=dict(s1=s1_sh["cutoff"], s2=s2_sh["cutoff"], s3=s3_sh["cutoff"], tot=_comb(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])),
        generous=dict(s1=s1_sh["over"], s2=s2_sh["over"], s3=s3_sh["over"], tot=_comb(s1_sh["over"], s2_sh["over"], s3_sh["over"])),
    )

    return dict(
        data=data,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold,
        gold_tot=gold_tot, gold_channels=gold_channels,
        s1_meta=s1_meta, s2_meta=s2_meta, s3_meta=s3_meta,
        s1_vars=s1_vars, s2_vars=s2_vars, s3_vars=s3_vars,
        variants=variants, lattice=lattice, routes=routes,
        falsification=fal,
        cartesian=dict(n_combos=n_combos, n_flips=n_flips, n_channel_flips=n_ch_flips, worst_margin=round(worst_margin, 3)),
    )


if __name__ == "__main__":
    res = run_all()
    print("=== BLIND ANALYSIS SUMMARY (ag_task5 v5) ===")
    for c in sorted(res["data"]["cells"], key=lambda x: -res["gold_tot"][x]):
        tot = res["gold_tot"][c]
        tier = f"REDESIGN ({res['gold_channels'][c]})" if tot >= THRESHOLD_RATE else "MONITORING"
        print(f"  {c:7s}: S1={res['s1_gold'][c]:5.2f} | S2={res['s2_gold'][c]:5.2f} | S3={res['s3_gold'][c]:5.2f} | Tot={tot:5.2f} ({tot-20:+5.2f}) -> {tier}")
    print("Controls:", {k: res["data"]["controls"][k] for k in ("mes_clean_rows", "badge_clean_rows", "ehs_incident_rows", "clinic_acute_msd_rows", "spot_check_rows", "mes_to_badge_hours_ratio")})
    print("Cartesian:", res["cartesian"])
    print("Falsification composite:", {k: round(v, 2) for k, v in res["falsification"]["composite_ratio"].items()})
