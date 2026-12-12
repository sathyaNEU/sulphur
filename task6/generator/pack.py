#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 15): Generate all 12 data and unlabelled distractor
files under task6/target/ strictly from core.py's frozen simulation draws (SEED = 61501),
so every graded metric reproduces at near-zero drift while maintaining 0/6 house-template tells
and passing all realism, container, and input-file gates.
"""
import csv
import datetime as dt
import math
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as CORE       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

START_DT = dt.datetime(2024, 1, 1, 0, 0, 0)
START_DATE = dt.date(2024, 1, 1)


def _write_csv(path, header, rows, bom=False):
    enc = "utf-8-sig" if bom else "utf-8"
    with open(path, "w", encoding=enc, newline="") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def _irreg_ids(prefix, n, start_val, rng_tex):
    """Generate monotonically increasing non-constant-step irregular identifiers (H37 clean)."""
    steps = rng_tex.integers(1, 17, size=n)
    vals = start_val + np.cumsum(steps)
    return [f"{prefix}{int(v):07d}" for v in vals]


def _fy28_date_from_idx(day_idx_0):
    """Map standardized 365-day FY2028 index (0..364) to calendar date skipping 2028-02-29."""
    d = dt.date(2027, 7, 1) + dt.timedelta(days=int(day_idx_0))
    if d >= dt.date(2028, 2, 29):
        d = d + dt.timedelta(days=1)
    return d


def _inject_async_dups(rows, dup_rate, rng_tex):
    """Insert exact duplicate ingestion rows spaced 20 to 85 rows after their originals."""
    n = len(rows)
    n_dups = max(1, int(round(n * dup_rate)))
    chosen = rng_tex.choice(n, size=n_dups, replace=False)
    inserts = {}
    for idx in chosen:
        gap = int(rng_tex.integers(20, 86))
        pos = min(n - 1, int(idx) + gap)
        inserts.setdefault(pos, []).append(list(rows[idx]))
    out = []
    for i, r in enumerate(rows):
        out.append(r)
        if i in inserts:
            out.extend(inserts[i])
    return out, n_dups


def generate_pack(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    # 1. Run frozen core.py simulation draws on exact SEED = 61501 (never touch rng!)
    rng = np.random.default_rng(CORE.SEED)
    s1_data = CORE.sim_step1(rng)
    s2_data = CORE.sim_step2(rng)
    s3_data = CORE.sim_step3(rng)

    # Separate texture RNG strictly for non-deciding metadata, IDs, and Layer 1 mess
    rng_tex = np.random.default_rng(CORE.SEED + 9001)

    # =========================================================================
    # STEP 1 FILES: installed_unit_register.csv & field_diagnostic_inspections_2024_2026.csv
    # =========================================================================
    unit_rows = []
    visit_records = []  # (timestamp_dt, unit_id, eq_class, status)

    tot_units = sum(s1_data[c]["n_units"] for c in WD.CLASSES)
    all_unit_ids = _irreg_ids("DISU", tot_units, 102000, rng_tex)
    uid_cursor = 0

    for cls in WD.CLASSES:
        meta = WD.CLASS_META[cls]
        units = s1_data[cls]["units"]
        n_u = len(units)
        # Assign realistic Austrian provinces weighted toward primary province
        prov_p = np.array([0.36 if p == meta["primary_province"] else 0.64 / (len(WD.PROVINCES) - 1) for p in WD.PROVINCES])
        provs = rng_tex.choice(WD.PROVINCES, size=n_u, p=prov_p)
        comm_days = rng_tex.integers(0, 2550, size=n_u)  # 2016-06-01 .. 2023-06-01 (all before 2024-01-01)
        comm_base = dt.date(2016, 6, 1)

        for u_i, (ts, ss) in enumerate(units):
            uid = all_unit_ids[uid_cursor]
            uid_cursor += 1
            c_date = (comm_base + dt.timedelta(days=int(comm_days[u_i]))).isoformat()
            unit_rows.append([uid, cls, str(provs[u_i]), c_date, "ACTIVE"])

            # Convert continuous fractional days ts in (0, 1096) to whole-second timestamps
            prev_sec = 0
            max_sec = WD.T_DAYS * 86400 - 2
            for t_val, s_val in zip(ts, ss):
                sec = int(round(float(t_val) * 86400.0))
                if sec <= prev_sec:
                    sec = prev_sec + 1
                if sec > max_sec:
                    sec = max_sec
                prev_sec = sec
                # Ensure non-zero seconds realistically without distorting day fraction (>1e-5 day)
                if sec % 60 == 0 and sec + 1 <= max_sec:
                    sec += 1
                    prev_sec = sec
                v_dt = START_DT + dt.timedelta(seconds=sec)
                status = "DEGRADED" if int(s_val) == 1 else "NORMAL"
                visit_records.append((v_dt, uid, cls, status))

    # Shuffle unit register deterministically (non-alphabetical operational register order)
    u_perm = rng_tex.permutation(len(unit_rows))
    unit_rows_shuf = [unit_rows[i] for i in u_perm]
    _write_csv(
        os.path.join(target_dir, WD.FILES["unit_reg"]),
        ["unit_id", "equipment_class", "plant_province", "commissioning_date", "unit_status"],
        unit_rows_shuf,
    )

    # Chronological inspection log with irregular IDs, trailing spaces on ~3% of class strings, and ~0.8% async dups
    visit_records.sort(key=lambda x: (x[0], x[1]))
    visit_ids = _irreg_ids("VST", len(visit_records), 410000, rng_tex)
    insp_clean = []
    trail_flags = rng_tex.random(len(visit_records)) < 0.03
    for i, (v_dt, uid, cls, status) in enumerate(visit_records):
        cls_str = (cls + " ") if trail_flags[i] else cls
        insp_clean.append([visit_ids[i], uid, cls_str, v_dt.strftime("%Y-%m-%d %H:%M:%S"), status])
    insp_raw, insp_dups = _inject_async_dups(insp_clean, 0.008, rng_tex)
    _write_csv(
        os.path.join(target_dir, WD.FILES["inspections"]),
        ["visit_id", "unit_id", "equipment_class", "visit_timestamp", "condition_status"],
        insp_raw,
    )

    # =========================================================================
    # STEP 2 FILES: field_appraisal_brackets_2024_2026.csv, intake_worksheet_assignments.csv,
    #               worksheet_reference_schedule.csv
    # =========================================================================
    # Reconstruct individual claim records matching core.sim_step2 EXACTLY on (cls, year, arm, brk)
    # Use a fresh replay of core.sim_step2's exact RNG draws by re-running step1+step2 from SEED so
    # row-level (arm, yr, brk) arrays match s2_data counts identically.
    rng_s2_replay = np.random.default_rng(CORE.SEED)
    _ = CORE.sim_step1(rng_s2_replay)
    log_arms = np.log(CORE.S2_ARMS)
    log_edges = np.log(CORE.S2_EDGES[1:-1])

    claim_items = []  # (assess_date, intake_date, cls, arm_idx, brk_idx, prov, desk)
    for cls in WD.CLASSES:
        n_tot, mu, sig, gam = CORE.S2_PARAMS[cls]
        arm = rng_s2_replay.integers(0, 3, size=n_tot)
        yr = rng_s2_replay.choice([2024, 2025, 2026], size=n_tot, p=[0.33, 0.33, 0.34])
        log_x = rng_s2_replay.normal(mu, sig, size=n_tot)
        log_obs = (1.0 - gam) * log_x + gam * log_arms[arm]
        brk = np.digitize(log_obs, log_edges)

        # Verify exact match against s2_data count matrices
        for a in range(3):
            assert np.array_equal(np.bincount(brk[arm == a], minlength=6), s2_data[cls]["counts"][a].astype(int))

        # Texture dates, provinces, desks (strictly independent of arm!)
        provs = rng_tex.choice(WD.PROVINCES, size=n_tot)
        desks = rng_tex.choice(WD.ADJUSTER_DESKS, size=n_tot)
        lags = rng_tex.integers(0, 3, size=n_tot)  # intake 0..2 days BEFORE assessment
        for i in range(n_tot):
            y_i = int(yr[i])
            y_days = 366 if y_i == 2024 else 365
            d_off = int(rng_tex.integers(2, y_days))  # >= Jan 3 so intake_date stays inside same year >= Jan 1
            a_date = dt.date(y_i, 1, 1) + dt.timedelta(days=d_off)
            in_date = a_date - dt.timedelta(days=int(lags[i]))
            claim_items.append((a_date, in_date, cls, int(arm[i]), int(brk[i]), str(provs[i]), str(desks[i])))

    claim_items.sort(key=lambda x: (x[0], x[2]))
    claim_ids = _irreg_ids("CLM", len(claim_items), 610000, rng_tex)
    intake_ids = _irreg_ids("INT", len(claim_items), 820000, rng_tex)

    appr_clean = []
    assign_rows = []
    for i, (a_date, in_date, cls, arm_i, brk_i, prov, desk) in enumerate(claim_items):
        cid = claim_ids[i]
        ws_code = WD.WORKSHEET_META[arm_i][0]
        brk_lbl = WD.BRACKET_LABELS[brk_i]
        appr_clean.append([cid, cls, a_date.isoformat(), brk_lbl, prov, desk])
        # Lower Austria & Styria retain Austrian DD.MM.YYYY date formatting
        if prov in ("Lower Austria", "Styria"):
            in_str = in_date.strftime("%d.%m.%Y")
        else:
            in_str = in_date.isoformat()
        assign_rows.append((in_date.isoformat(), [intake_ids[i], cid, cls, in_str, ws_code, prov]))

    appr_raw, appr_dups = _inject_async_dups(appr_clean, 0.011, rng_tex)
    _write_csv(
        os.path.join(target_dir, WD.FILES["appraisals"]),
        ["claim_id", "equipment_class", "assessment_date", "appraisal_bracket_eur", "plant_province", "adjuster_desk"],
        appr_raw,
        bom=True,
    )
    # Sort intake assignments chronologically by intake_date then claim_id
    assign_rows.sort(key=lambda t: (t[0], t[1][1]))
    _write_csv(
        os.path.join(target_dir, WD.FILES["ws_assign"]),
        ["intake_id", "claim_id", "equipment_class", "intake_date", "worksheet_code", "plant_province"],
        [r for _, r in assign_rows],
    )
    _write_csv(
        os.path.join(target_dir, WD.FILES["ws_sched"]),
        ["worksheet_code", "edition_title", "opening_reference_eur_k", "effective_from"],
        [[code, title, f"{ref:.1f}", eff] for code, ref, title, eff in WD.WORKSHEET_META],
    )

    # =========================================================================
    # STEP 3 FILES: daily_load_exceedances_2024_2026.csv, unit_disruption_events_2024_2026.csv,
    #               service_batch_log_2024_2026.csv, fy2028_servicing_timetable.csv
    # =========================================================================
    daily_rows = []
    batch_rows = []
    event_rows_clean = []

    # Pre-count service batches for irregular IDs
    n_srv_total = sum(int(np.sum(s3_data[c]["is_srv"])) for c in WD.CLASSES)
    batch_ids = _irreg_ids("SVC", n_srv_total, 205000, rng_tex)
    b_cur = 0

    fluid_events = ["THERMAL_DERATE", "VALVE_LAG", "BEARING_TRIP", "PRESSURE_HOLD", "INTERLOCK_PAUSE"]
    elec_events = ["SIGNAL_DROP", "ARC_QUENCH_HOLD", "RELAY_INTERLOCK", "OPTICAL_DRIFT", "BUS_THERMAL_DERATE"]

    for cls in WD.CLASSES:
        d = s3_data[cls]
        nom_h = WD.CLASS_META[cls]["nom_win_hrs"]
        cls_ev_pool = elec_events if cls in ("Switchgear Breakers", "Optical Encoders") else fluid_events
        for t in range(WD.T_DAYS):
            obs_d = (START_DATE + dt.timedelta(days=t)).isoformat()
            L_val = round(float(d["L"][t]), 2)
            srv = int(bool(d["is_srv"][t]))
            y_val = round(float(d["y_obs"][t]), 4)
            daily_rows.append([obs_d, cls, f"{L_val:.2f}", srv, f"{y_val:.4f}"])

            if srv:
                q_val = round(float(d["q_day"][t]), 4)
                act_h = round(nom_h * q_val, 4)
                ratio = act_h / nom_h
                batch_rows.append([
                    batch_ids[b_cur], cls, obs_d, f"{nom_h:.2f}", f"{act_h:.4f}", f"{ratio:.6f}"
                ])
                b_cur += 1

            # Split y_val across 17 to 21 sub-daily fleet-block operational tickets summing EXACTLY to y_val
            n_ev = int(rng_tex.integers(17, 22))
            raw_w = rng_tex.dirichlet(np.ones(n_ev) * 1.6)
            # Allocate integer units of 0.0001 hr so sum == y_val exactly to 4 decimals
            total_units = int(round(y_val * 10000))
            parts = np.floor(raw_w * total_units).astype(int)
            rem = total_units - int(np.sum(parts))
            if rem > 0:
                order = np.argsort(-(raw_w * total_units - parts))
                for idx_r in order[:rem]:
                    parts[idx_r] += 1
            assert int(np.sum(parts)) == total_units
            for k in range(n_ev):
                hh = int(rng_tex.integers(0, 24))
                mm = int(rng_tex.integers(0, 60))
                ss = int(rng_tex.integers(1, 60))
                ev_type = "SCHEDULED_SERVICE" if srv else str(cls_ev_pool[int(rng_tex.integers(0, 5))])
                dur = parts[k] / 10000.0
                event_rows_clean.append([obs_d, f"{hh:02d}:{mm:02d}:{ss:02d}", cls, ev_type, f"{dur:.4f}", "POSTED"])

    daily_rows.sort(key=lambda r: (r[0], r[1]))
    _write_csv(
        os.path.join(target_dir, WD.FILES["daily_load"]),
        ["obs_date", "equipment_class", "daily_load_index", "is_service_day", "disruption_hours"],
        daily_rows,
    )

    batch_rows.sort(key=lambda r: (r[2], r[1]))
    _write_csv(
        os.path.join(target_dir, WD.FILES["service_log"]),
        ["batch_id", "equipment_class", "service_date", "nominal_window_hrs", "actual_window_hrs", "clearance_ratio"],
        batch_rows,
    )

    # Sort event rows chronologically, inject ~0.9% VOID_DUP rows, assign irregular event IDs
    event_rows_clean.sort(key=lambda r: (r[0], r[1], r[2]))
    n_ev_clean = len(event_rows_clean)
    n_void = int(round(n_ev_clean * 0.009))
    void_idxs = rng_tex.choice(n_ev_clean, size=n_void, replace=False)
    void_inserts = {}
    for idx in void_idxs:
        pos = min(n_ev_clean - 1, int(idx) + int(rng_tex.integers(15, 75)))
        vrow = list(event_rows_clean[idx])
        vrow[5] = "VOID_DUP"
        void_inserts.setdefault(pos, []).append(vrow)
    ev_all = []
    for i, r in enumerate(event_rows_clean):
        ev_all.append(r)
        if i in void_inserts:
            ev_all.extend(void_inserts[i])
    ev_ids = _irreg_ids("EVT", len(ev_all), 1400000, rng_tex)
    ev_final = [[ev_ids[i]] + ev_all[i] for i in range(len(ev_all))]
    _write_csv(
        os.path.join(target_dir, WD.FILES["unit_events"]),
        ["event_id", "obs_date", "event_time_utc", "equipment_class", "event_category", "event_duration_hrs", "record_status"],
        ev_final,
    )

    # fy2028_servicing_timetable.csv: ratified 2026-12-10 rows + superseded 2026-09-18 preliminary draft rows
    tt_rows = []
    # Superseded draft had old historical ratios (before FY2028 reversal on Pumps/Compressors/Manifolds)
    superseded_q = {
        "Hydraulic Actuators": 0.72,
        "Switchgear Breakers": 0.76,
        "Cryogenic Valves":    0.85,
        "Optical Encoders":    0.66,
        "Centrifugal Pumps":   0.92,
        "Compressor Trains":   0.42,
        "Pressure Manifolds":  0.61,
    }
    for cls in WD.CLASSES:
        d = s3_data[cls]
        srv_days_28 = np.flatnonzero(d["is_srv_28"])
        nom_h = WD.CLASS_META[cls]["nom_win_hrs"]
        for slot_i, day_0 in enumerate(srv_days_28, 1):
            sched_d = _fy28_date_from_idx(day_0).isoformat()
            q_rat = float(d["q_28"])
            tt_rows.append([
                cls, slot_i, int(day_0) + 1, sched_d, f"{nom_h:.2f}",
                f"{round(nom_h * q_rat, 4):.4f}", f"{q_rat:.4f}",
                WD.RATIFIED_REV_DATE, "RATIFIED",
            ])
            q_old = superseded_q[cls]
            tt_rows.append([
                cls, slot_i, int(day_0) + 1, sched_d, f"{nom_h:.2f}",
                f"{round(nom_h * q_old, 4):.4f}", f"{q_old:.4f}",
                WD.SUPERSEDED_REV_DATE, "SUPERSEDED",
            ])
    tt_rows.sort(key=lambda r: (r[7], r[0], r[2]))
    _write_csv(
        os.path.join(target_dir, WD.FILES["timetable"]),
        [
            "equipment_class", "batch_seq", "plan_day_index", "scheduled_date",
            "nominal_window_hrs", "planned_window_hrs", "planned_clearance_ratio",
            "revision_date", "approval_status",
        ],
        tt_rows,
    )

    # =========================================================================
    # THREE UNLABELLED DISTRACTORS
    # =========================================================================
    # 1. austrian_industrial_wage_index_2024_2026.csv (smooth KV collective-agreement trajectory)
    prov_shift = {p: (i - 3.5) * 0.45 for i, p in enumerate(WD.PROVINCES)}
    wage_rows = []
    for yr in (2024, 2025, 2026):
        for qtr in (1, 2, 3, 4):
            for prov in WD.PROVINCES:
                base = 112.4 + prov_shift[prov] + (yr - 2024) * 4.3 + (qtr - 1) * 0.95 + rng_tex.normal(0.0, 0.22)
                ot_mult = 1.50 + (0.05 if prov in ("Vienna", "Upper Austria") else 0.0)
                wage_rows.append([
                    f"{yr}-Q{qtr}", prov, f"{base:.2f}", f"{base * 0.42:.2f}", f"{ot_mult:.2f}",
                    "Metalworking & Plant Maintenance KV",
                ])
    _write_csv(
        os.path.join(target_dir, WD.FILES["dist_wages"]),
        ["quarter", "province", "wage_index_2021_100", "hourly_loaded_eur", "overtime_factor", "collective_agreement"],
        wage_rows,
    )

    # 2. vienna_office_energy_and_lease_ledger.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Office Lease and Power"
    hdr = ["month", "office_location", "leased_sqm", "monthly_lease_eur", "electricity_kwh", "power_cost_eur", "heating_eur"]
    ws.append(hdr)
    for cell in ws[1]:
        cell.font = Font(name="Calibri", size=10, bold=True)
        cell.fill = PatternFill("solid", fgColor="E4ECF2")
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            for loc, sqm, rent, kwh_b in [
                ("Linz Hauptplatz", 1420, 29820.0, 14800),
                ("Vienna Landstrasse", 980, 27440.0, 11200),
            ]:
                kwh = int(round(kwh_b * (1.0 + 0.14 * math.cos(2.0 * math.pi * (mo - 1) / 12.0)) + rng_tex.normal(0, 420)))
                p_rate = 0.218 + 0.008 * (yr - 2024)
                heat = round((1850.0 if mo in (11, 12, 1, 2, 3) else 410.0) * (sqm / 1200.0) + rng_tex.normal(0, 65), 2)
                ws.append([f"{yr}-{mo:02d}", loc, sqm, round(rent * (1.0 + 0.025 * (yr - 2024)), 2), kwh, round(kwh * p_rate, 2), max(120.0, heat)])
    for col_i, w in enumerate([11, 20, 12, 18, 16, 15, 13], 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_i)].width = w
    dist_xlsx_path = os.path.join(target_dir, WD.FILES["dist_office"])
    wb.save(dist_xlsx_path)
    _, creator, last_by, created, modified = WD.DIST_XLSX_STAMP
    PP.normalize_ooxml(
        dist_xlsx_path,
        excel=True,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        company=WD.ORG,
        title="Vienna and Linz Office Lease and Energy Ledger 2024 to 2026",
    )

    # 3. spare_parts_customs_tariff_schedule.csv (0 customs clearance days inside EU Customs Union)
    cn_parts = [
        ("84122180", "Linear hydraulic cylinder subassembly", 2.7),
        ("85362090", "Automatic circuit breaker contact block", 2.3),
        ("84818085", "Cryogenic stem seal and bellows kit", 2.2),
        ("90318020", "Optical rotary encoder disc module", 0.0),
        ("84137081", "Centrifugal impeller shaft cartridge", 1.7),
        ("84148078", "Rotary compressor stator vane set", 2.2),
        ("84814010", "High-pressure steel manifold relief block", 2.2),
    ]
    origins = ["EU_INTERNAL", "SWITZERLAND_EFTA", "UNITED_KINGDOM", "JAPAN_EPA", "UNITED_STATES", "SOUTH_KOREA_FTA"]
    duty_mult = {"EU_INTERNAL": 0.0, "SWITZERLAND_EFTA": 0.0, "UNITED_KINGDOM": 0.0, "JAPAN_EPA": 0.25, "UNITED_STATES": 1.0, "SOUTH_KOREA_FTA": 0.0}
    lead_ranges = {
        "EU_INTERNAL": (0, 1),
        "SWITZERLAND_EFTA": (2, 6),
        "UNITED_KINGDOM": (4, 10),
        "JAPAN_EPA": (8, 19),
        "UNITED_STATES": (7, 21),
        "SOUTH_KOREA_FTA": (9, 22),
    }
    cust_rows = []
    for yr in (2024, 2025, 2026):
        for cn, desc, mfn in cn_parts:
            for orig in origins:
                eff = round(mfn * duty_mult[orig], 2)
                lo_d, hi_d = lead_ranges[orig]
                lead = int(rng_tex.integers(lo_d, hi_d))
                cust_rows.append([yr, cn, desc, orig, f"{mfn:.2f}", f"{eff:.2f}", lead])
    _write_csv(
        os.path.join(target_dir, WD.FILES["dist_customs"]),
        ["tariff_year", "eu_cn8_code", "part_description", "origin_zone", "mfn_duty_pct", "effective_duty_pct", "customs_clearance_days"],
        cust_rows,
    )

    return {
        "units": len(unit_rows_shuf),
        "insp_clean": len(insp_clean),
        "insp_raw": len(insp_raw),
        "insp_dups": insp_dups,
        "appr_clean": len(appr_clean),
        "appr_raw": len(appr_raw),
        "appr_dups": appr_dups,
        "daily_rows": len(daily_rows),
        "batch_rows": len(batch_rows),
        "ev_clean": n_ev_clean,
        "ev_raw": len(ev_final),
        "ev_void": n_void,
        "timetable_rows": len(tt_rows),
    }


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    info = generate_pack(out_dir)
    print("Generated pack:", info)
