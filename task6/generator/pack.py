#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 9): Materialize all 13 tabular input files in task6/target/
directly from frozen core.simulate_step1/2/3(SEED+1/+2/+3) with authentic Layer-1 operational mess
that cleans back bit-identically to core.py's canonical arrays.

Zero Never-Filed columns (no epoch_id, cal_offset, eta, csp1, surveillance_mode, streak_clean,
sampling_prob, shift_type, phase_corr, diurnal_phase, true_ppm, latent_state).
Zero em dashes. Deterministic byte-identical rebuilds.
"""
import csv
import datetime as dt
import os
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
LINES = WD.LINES
START = WD.START_DATE
Q1_2024_END = dt.date(2024, 3, 31)


def _fmt_line(line_code, date_iso):
    if date_iso <= "2024-03-31":
        return WD.LINE_META[line_code]["legacy"]
    return line_code


def _nonconst_ids(prefix, n, rng, start=100000):
    """Generate unique integer IDs with irregular non-constant step (passes H37)."""
    steps = rng.integers(1, 7, size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}{int(v):07d}" for v in nums]


def _style_header(ws, n_cols):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CBD5E0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
    ws.freeze_panes = "A2"


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_crosswalk(target_dir):
    header = ["legacy_q1_2024_code", "line_code", "site_code", "fab_city", "primary_metrology_hub"]
    # Non-alphabetical operational order (North Lab lines then South Lab lines by commission age)
    order = ["OSA-01", "KYO-02", "KOB-03", "HIM-04", "SAK-05", "AMA-06", "NAR-07"]
    rows = []
    for lc in order:
        m = WD.LINE_META[lc]
        rows.append([m["legacy"], lc, m["site"], m["city"], m["hub"]])
    _write_csv(os.path.join(target_dir, F["crosswalk"]), header, rows)


def write_step1_files(target_dir, d1):
    rng_p = np.random.default_rng(WD.SEED + 101)
    epoch_starts, epoch_analyzer, anl_epoch_bounds = WD.reconstruct_step1_epoch_bounds()

    # 1. analyzer_calibration_log_2024_2026.csv
    # Pre-2024 staggered initial CALIBRATION_RESET dates for bounds[0]=0 so no two analyzers share 2024-01-01
    init_dates = [dt.date(2023, 12, 16) + dt.timedelta(days=int(d)) for d in rng_p.permutation(14)]
    cal_rows = []
    reset_days_by_anl = {}
    for a in range(14):
        anl_id, hub = WD.ANALYZERS[a]
        bounds = anl_epoch_bounds[a]
        reset_set = set()
        for k, b in enumerate(bounds):
            if b == 0:
                s_date = init_dates[a].isoformat()
            else:
                s_date = WD.day_to_iso(b)
                reset_set.add(int(b))
            hr = 6
            mn = int(rng_p.integers(5, 55))
            ts = f"{s_date}T{hr:02d}:{mn:02d}:00+09:00"
            tech = WD.TECH_IDS[int(rng_p.integers(0, len(WD.TECH_IDS)))]
            note = "Scheduled multi-point ICP-MS span verification and standard curve reset"
            cal_rows.append((ts, anl_id, hub, s_date, "CALIBRATION_RESET", tech, note))
        reset_days_by_anl[a] = reset_set

        # Add realistic non-calibration routine service rows (~175 per analyzer across 2024-2026)
        n_maint = int(rng_p.integers(162, 192))
        cand_days = [d for d in range(1, 1096) if d not in reset_set]
        chosen_days = sorted(rng_p.choice(cand_days, size=n_maint, replace=False).tolist())
        maint_types = [
            ("OPTICS_CLEAN", "Routine torch and skimmer cone cleaning"),
            ("REAGENT_REFILL", "Nitric acid carrier and internal standard replenishment"),
            ("FIRMWARE_CHECK", "Periodic spectrometer controller checksum and vacuum check"),
        ]
        for md in chosen_days:
            s_date = WD.day_to_iso(md)
            hr = int(rng_p.integers(7, 19))
            mn = int(rng_p.integers(0, 60))
            ts = f"{s_date}T{hr:02d}:{mn:02d}:00+09:00"
            mtype, mnote = maint_types[int(rng_p.integers(0, len(maint_types)))]
            tech = WD.TECH_IDS[int(rng_p.integers(0, len(WD.TECH_IDS)))]
            cal_rows.append((ts, anl_id, hub, s_date, mtype, tech, mnote))

    cal_rows.sort(key=lambda r: (r[0], r[1]))
    svc_ids = _nonconst_ids("SVC-", len(cal_rows), rng_p, start=21000)
    out_cal = [
        [svc_ids[i], r[1], r[2], r[3], r[0], r[4], r[5], r[6]]
        for i, r in enumerate(cal_rows)
    ]
    _write_csv(
        os.path.join(target_dir, F["cal_log"]),
        ["service_id", "analyzer_id", "lab_hub", "service_date", "service_timestamp", "service_type", "technician_id", "notes"],
        out_cal,
    )

    # 2. lot_assay_readings_2024_2026.csv
    read_lot = d1["read_lot"]
    read_line = d1["read_line"]
    read_anl = d1["read_anl"]
    read_epoch = d1["read_epoch"]
    read_dsc = d1["read_days_since_cal"]
    y_ppm = d1["y_ppm"]
    n_lots = d1["n_lots"]
    n_reads = len(read_lot)

    # Exact day of each reading (guaranteed >= epoch_starts[read_epoch] and < next bound)
    read_day = epoch_starts[read_epoch] + read_dsc
    assert int(read_day.min()) >= 0 and int(read_day.max()) <= 1095

    # Generate non-constant-step structured lot IDs
    lot_nums = 300000 + np.cumsum(rng_p.integers(1, 9, size=n_lots))
    lot_ids = [f"ASL-{LINES[int(d1['lot_line'][i])][:3]}-{int(lot_nums[i]):06d}" for i in range(n_lots)]

    # Reading timestamps strictly 08:30..21:55 JST (always after morning 06:05..06:55 CALIBRATION_RESET)
    r_hrs = rng_p.integers(8, 22, size=n_reads)
    r_mns = rng_p.integers(30, 60, size=n_reads)
    r_secs = rng_p.integers(0, 60, size=n_reads)
    # Use 00..59 for hours >= 9
    r_mns = np.where(r_hrs == 8, r_mns, rng_p.integers(0, 60, size=n_reads))

    # Build canonical reading records sorted chronologically
    day_strs = [WD.day_to_iso(d) for d in range(1096)]
    order = np.lexsort((read_lot, r_secs, r_mns, r_hrs, read_day))
    read_ids = _nonconst_ids("ICP-", n_reads, rng_p, start=400000)

    clean_rows = []
    for idx_pos, idx in enumerate(order):
        d_iso = day_strs[int(read_day[idx])]
        ts = f"{d_iso}T{int(r_hrs[idx]):02d}:{int(r_mns[idx]):02d}:{int(r_secs[idx]):02d}+09:00"
        lc = _fmt_line(LINES[int(read_line[idx])], d_iso)
        anl_id = WD.ANALYZERS[int(read_anl[idx])][0]
        ppm = float(y_ppm[idx])
        status25 = "EXCEED_25PPM" if ppm > 25.0 else "PASS"
        clean_rows.append([read_ids[idx_pos], lot_ids[int(read_lot[idx])], lc, d_iso, ts, anl_id, f"{ppm:.3f}", status25])

    # Layer-1 exact duplicate ingestion rows (~1.5% uniformly across all lines & years)
    n_dups = int(round(0.015 * n_reads))
    dup_indices = rng_p.choice(n_reads, size=n_dups, replace=False)
    all_rows = list(clean_rows)
    for di in dup_indices:
        all_rows.append(list(clean_rows[int(di)]))
    all_rows.sort(key=lambda r: (r[4], r[0]))

    _write_csv(
        os.path.join(target_dir, F["assays"]),
        ["reading_id", "lot_id", "line_code", "assay_date", "assay_timestamp", "analyzer_id", "impurity_ppm", "legacy_25ppm_status"],
        all_rows,
    )
    return {"assay_clean": n_reads, "assay_dups": n_dups, "cal_rows": len(out_cal)}


def write_step2_files(target_dir, d2):
    rng_p = np.random.default_rng(WD.SEED + 202)
    grade = d2["grade"]        # (7, 30000)
    inspected = d2["inspected"]
    rejected = d2["rejected"]
    n_lots_line = d2["n_lots_line"]
    G = len(LINES)

    # Map lot index 0..29999 to exact calendar dates matching core.py's yr_vec:
    # 0..9999 -> 2024 (366 days), 10000..19999 -> 2025 (365 days), 20000..29999 -> 2026 (365 days)
    day_of_lot = np.zeros(n_lots_line, dtype=int)
    day_of_lot[:10000] = (np.arange(10000) * 366) // 10000
    day_of_lot[10000:20000] = 366 + ((np.arange(10000) * 365) // 10000)
    day_of_lot[20000:] = 731 + ((np.arange(10000) * 365) // 10000)
    day_strs = [WD.day_to_iso(d) for d in range(1096)]

    # Irregular non-constant-step batch IDs per line
    roster_rows = []
    insp_rows = []
    batch_id_grid = [[None] * n_lots_line for _ in range(G)]

    for g, lc in enumerate(LINES):
        steps = rng_p.integers(1, 8, size=n_lots_line)
        bnums = 100000 + np.cumsum(steps)
        wafers = rng_p.choice([20, 24, 25], size=n_lots_line, p=[0.04, 0.08, 0.88])
        stations = WD.INSP_STATIONS[lc]
        for t in range(n_lots_line):
            d_idx = int(day_of_lot[t])
            d_iso = day_strs[d_idx]
            bid = f"BCH-{lc[:3]}-{d_iso[2:4]}-{int(bnums[t]):06d}"
            batch_id_grid[g][t] = bid
            lc_out = _fmt_line(lc, d_iso)
            g_str = "HIGH_DENSITY" if int(grade[g, t]) == 1 else "STANDARD"
            roster_rows.append((d_idx, g, t + 1, [bid, lc_out, d_iso, t + 1, g_str, int(wafers[t])]))
            if int(inspected[g, t]) == 1:
                lag_d = 0 if rng_p.random() < 0.82 else 1
                id_idx = min(1095, d_idx + lag_d)
                i_iso = day_strs[id_idx]
                lc_i = _fmt_line(lc, i_iso)
                st_id = stations[int(rng_p.integers(0, len(stations)))]
                res_str = "REJECT" if int(rejected[g, t]) == 1 else "PASS"
                insp_rows.append((id_idx, g, t + 1, [bid, lc_i, i_iso, st_id, res_str]))

    # Sort roster chronologically across lines (non-alphabetical daily mix)
    line_rank = {g: r for r, g in enumerate([5, 3, 2, 1, 6, 0, 4])}
    roster_rows.sort(key=lambda x: (x[0], line_rank[x[1]], x[2]))
    _write_csv(
        os.path.join(target_dir, F["roster"]),
        ["batch_id", "line_code", "prod_date", "lot_seq", "product_grade", "wafer_count"],
        [r[3] for r in roster_rows],
    )

    # Sort inspections chronologically, assign non-constant inspection IDs, inject ~1.0% exact duplicates
    insp_rows.sort(key=lambda x: (x[0], line_rank[x[1]], x[2]))
    n_insp = len(insp_rows)
    insp_ids = _nonconst_ids("VQC-", n_insp, rng_p, start=500000)
    clean_insp = [[insp_ids[i]] + r[3] for i, r in enumerate(insp_rows)]
    n_dups = int(round(0.010 * n_insp))
    dup_idx = rng_p.choice(n_insp, size=n_dups, replace=False)
    all_insp = list(clean_insp)
    for di in dup_idx:
        all_insp.append(list(clean_insp[int(di)]))
    all_insp.sort(key=lambda r: (r[3], r[0]))
    _write_csv(
        os.path.join(target_dir, F["visual_qc"]),
        ["inspection_id", "batch_id", "line_code", "insp_date", "station_id", "inspection_result"],
        all_insp,
    )
    return {"roster_rows": len(roster_rows), "insp_clean": n_insp, "insp_dups": n_dups}


def write_step3_and_plan_files(target_dir, d2, d3):
    rng_p = np.random.default_rng(WD.SEED + 303)
    T_hist = d3["T_hist"]       # (7, 1096, 24)
    L_hist = d3["L_hist"]       # (7, 1096, 24)
    T_2027 = d3["T_2027"]       # (7, 365, 24)
    L_2027 = d3["L_2027"]       # (7, 365, 24)
    lots_hist = d3["lots_hist"] # (7, 1096)
    lots_2027 = d3["lots_2027"] # (7, 365)
    faults_hist = d3["faults_hist"]

    day_strs = [WD.day_to_iso(d) for d in range(1096)]
    line_order = [5, 3, 2, 1, 6, 0, 4]

    # 1. daily_burnin_faults_2024_2026.csv
    daily_rows = []
    for d in range(1096):
        d_iso = day_strs[d]
        for g in line_order:
            lc = _fmt_line(LINES[g], d_iso)
            daily_rows.append([lc, d_iso, int(round(lots_hist[g, d])), int(faults_hist[g, d])])
    _write_csv(
        os.path.join(target_dir, F["burnin_daily"]),
        ["line_code", "fault_date", "lots_tested", "burnin_fault_lots"],
        daily_rows,
    )

    # 2. hourly_line_load_2024_2026.csv (+ ~0.5% exact duplicate telemetry ticks)
    load_rows = []
    for d in range(1096):
        d_iso = day_strs[d]
        for g in line_order:
            lc = _fmt_line(LINES[g], d_iso)
            for h in range(24):
                load_rows.append([lc, d_iso, h, f"{float(L_hist[g, d, h]):.4f}"])
    n_load_clean = len(load_rows)
    n_load_dups = int(round(0.005 * n_load_clean))
    dup_idx = rng_p.choice(n_load_clean, size=n_load_dups, replace=False)
    all_load = list(load_rows)
    for di in dup_idx:
        all_load.append(list(load_rows[int(di)]))
    all_load.sort(key=lambda r: (r[1], r[2], r[0]))
    _write_csv(
        os.path.join(target_dir, F["load_hourly"]),
        ["line_code", "obs_date", "obs_hour", "load_factor"],
        all_load,
    )

    # 3. hourly_ambient_temp_2024_2026.csv
    amb_rows = []
    for d in range(1096):
        d_iso = day_strs[d]
        for g in line_order:
            sc = WD.LINE_META[LINES[g]]["site"]
            for h in range(24):
                amb_rows.append([sc, d_iso, h, f"{float(T_hist[g, d, h]):.3f}"])
    _write_csv(
        os.path.join(target_dir, F["ambient_hourly"]),
        ["site_code", "obs_date", "obs_hour", "ambient_celsius"],
        amb_rows,
    )

    # 4. reference_ambient_2027.csv (ref_day_of_year 1..365, zero 2027-MM-DD date strings past as_of)
    ref_rows = []
    for d in range(365):
        for g in line_order:
            sc = WD.LINE_META[LINES[g]]["site"]
            for h in range(24):
                ref_rows.append([sc, d + 1, h, f"{float(T_2027[g, d, h]):.3f}"])
    _write_csv(
        os.path.join(target_dir, F["ref_ambient"]),
        ["site_code", "ref_day_of_year", "ref_hour", "ambient_celsius"],
        ref_rows,
    )

    # 5. production_plan_2027.xlsx (APPROVED_2027 + superseded DRAFT_2026 rows)
    wb_p = openpyxl.Workbook()
    ws_gm = wb_p.active
    ws_gm.title = "2027_Grade_Mix"
    ws_gm.append(["line_code", "fab_city", "planned_lots_2027", "standard_share", "high_density_share", "plan_status"])
    _style_header(ws_gm, 6)
    s2_params = d2["params"]
    for g in line_order:
        lc = LINES[g]
        city = WD.LINE_META[lc]["city"]
        w_hd_27 = float(d2["w_2027"][g])
        w_hd_draft = float(s2_params[lc][5])  # historical mix in superseded Oct 2026 draft
        planned_27 = int(round(float(np.sum(lots_2027[g]))))
        planned_draft = int(round(planned_27 * (0.96 + 0.015 * (g % 5))))
        ws_gm.append([lc, city, planned_27, round(1.0 - w_hd_27, 4), round(w_hd_27, 4), "APPROVED_2027"])
        ws_gm.append([lc, city, planned_draft, round(1.0 - w_hd_draft, 4), round(w_hd_draft, 4), "DRAFT_2026"])
    for r in range(2, ws_gm.max_row + 1):
        ws_gm.cell(r, 3).number_format = "#,##0"
        ws_gm.cell(r, 4).number_format = "0.0000"
        ws_gm.cell(r, 5).number_format = "0.0000"
    for col, wid in [(1, 14), (2, 16), (3, 18), (4, 16), (5, 19), (6, 16)]:
        ws_gm.column_dimensions[get_column_letter(col)].width = wid

    ws_cw = wb_p.create_sheet("Site_Crosswalk")
    ws_cw.append(["line_code", "legacy_q1_2024_code", "site_code", "fab_city", "primary_metrology_hub"])
    _style_header(ws_cw, 5)
    for g in line_order:
        lc = LINES[g]
        m = WD.LINE_META[lc]
        ws_cw.append([lc, m["legacy"], m["site"], m["city"], m["hub"]])
    for col, wid in [(1, 14), (2, 20), (3, 14), (4, 16), (5, 22)]:
        ws_cw.column_dimensions[get_column_letter(col)].width = wid
    wb_p.save(os.path.join(target_dir, F["prod_plan"]))

    # 6. operating_schedules_2027.xlsx (Hourly_Load_Schedule_2027 + Daily_Lot_Throughput, both with APPROVED_2027 & DRAFT_2026)
    wb_s = openpyxl.Workbook()
    ws_hl = wb_s.active
    ws_hl.title = "Hourly_Load_Schedule_2027"
    ws_hl.append(["line_code", "day_of_year", "hour_of_day", "load_factor", "plan_status"])
    _style_header(ws_hl, 5)
    for d in range(365):
        for g in line_order:
            lc = LINES[g]
            for h in range(24):
                ws_hl.append([lc, d + 1, h, round(float(L_2027[g, d, h]), 4), "APPROVED_2027"])
    # Include superseded DRAFT_2026 first-week (days 1..7) hourly baseline rows using 2026 day-1..7 load
    for d in range(7):
        for g in line_order:
            lc = LINES[g]
            for h in range(24):
                ws_hl.append([lc, d + 1, h, round(float(L_hist[g, 731 + d, h]), 4), "DRAFT_2026"])
    for col, wid in [(1, 14), (2, 14), (3, 14), (4, 14), (5, 16)]:
        ws_hl.column_dimensions[get_column_letter(col)].width = wid

    ws_dl = wb_s.create_sheet("Daily_Lot_Throughput")
    ws_dl.append(["line_code", "day_of_year", "planned_lots", "plan_status"])
    _style_header(ws_dl, 4)
    for d in range(365):
        for g in line_order:
            lc = LINES[g]
            l_ap = int(round(float(lots_2027[g, d])))
            l_dr = max(14, l_ap - 1 + (g % 3))
            ws_dl.append([lc, d + 1, l_ap, "APPROVED_2027"])
            ws_dl.append([lc, d + 1, l_dr, "DRAFT_2026"])
    for col, wid in [(1, 14), (2, 14), (3, 15), (4, 16)]:
        ws_dl.column_dimensions[get_column_letter(col)].width = wid
    wb_s.save(os.path.join(target_dir, F["schedules"]))

    return {"burnin_rows": len(daily_rows), "load_clean": n_load_clean, "load_dups": n_load_dups}


def write_distractors(target_dir):
    # Distractor 1: cleanroom_consumables_spend_2024_2026.csv (monthly JPY spend by line)
    rng1 = np.random.default_rng(WD.SEED + 901)
    line_order = [5, 3, 2, 1, 6, 0, 4]
    base_jpy = {
        "OSA-01": 18400000, "KYO-02": 15900000, "KOB-03": 20100000,
        "HIM-04": 16800000, "SAK-05": 17500000, "AMA-06": 19200000, "NAR-07": 15100000,
    }
    rows1 = []
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            ym = f"{yr}-{mo:02d}"
            for g in line_order:
                lc = LINES[g]
                b = base_jpy[lc] * (1.0 + 0.025 * (yr - 2024))
                pr = int(round(b * 0.44 * rng1.uniform(0.91, 1.09)))
                n2 = int(round(b * 0.23 * rng1.uniform(0.93, 1.07)))
                carr = int(round(b * 0.19 * rng1.uniform(0.88, 1.12)))
                diw = int(round(b * 0.14 * rng1.uniform(0.92, 1.08)))
                rows1.append([ym, lc, WD.LINE_META[lc]["city"], pr, n2, carr, diw, pr + n2 + carr + diw])
    _write_csv(
        os.path.join(target_dir, F["dist_spend"]),
        ["fiscal_month", "line_code", "fab_city", "photoresist_jpy", "nitrogen_gas_jpy",
         "wafer_carriers_jpy", "di_water_polish_jpy", "total_consumables_jpy"],
        rows1,
    )

    # Distractor 2: operator_training_certifications_2026.csv (annual cleanroom safety & ESD roster)
    rng2 = np.random.default_rng(WD.SEED + 902)
    modules = ["ESD-101", "CR-ISO4", "CHEM-H2", "LOTO-EQ", "OPT-SAFE"]
    n_ops = 418
    op_ids = _nonconst_ids("OP-", n_ops, rng2, start=14000)
    rows2 = []
    for i in range(n_ops):
        lc = LINES[int(rng2.integers(0, len(LINES)))]
        mod = modules[int(rng2.integers(0, len(modules)))]
        d_idx = int(rng2.integers(731, 1095))  # strictly inside 2026
        c_iso = WD.day_to_iso(d_idx)
        score = round(float(np.clip(rng2.normal(92.4, 4.1), 78.0, 100.0)), 1)
        status = "CURRENT" if score >= 82.0 else "RETEST_SCHEDULED"
        rows2.append([op_ids[i], lc, WD.LINE_META[lc]["city"], mod, c_iso, f"{score:.1f}", status])
    rows2.sort(key=lambda r: (r[4], r[0]))
    _write_csv(
        os.path.join(target_dir, F["dist_training"]),
        ["operator_id", "line_code", "fab_city", "module_code", "cert_date", "exam_score_pct", "renewal_status"],
        rows2,
    )


def write_all(target_dir):
    d1 = core.simulate_step1(np.random.default_rng(WD.SEED + 1))
    d2 = core.simulate_step2(np.random.default_rng(WD.SEED + 2))
    d3 = core.simulate_step3(np.random.default_rng(WD.SEED + 3))

    write_crosswalk(target_dir)
    s1_info = write_step1_files(target_dir, d1)
    s2_info = write_step2_files(target_dir, d2)
    s3_info = write_step3_and_plan_files(target_dir, d2, d3)
    write_distractors(target_dir)
    return {"s1": s1_info, "s2": s2_info, "s3": s3_info}
