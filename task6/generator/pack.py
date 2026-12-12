#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 16): Generate all 10 tabular/spreadsheet pack files
under target/ strictly from frozen core.py RNG streams (SEED 61601) with realistic Layer-1
operational mess and two unlabelled Finnish logistics/energy distractors.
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
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as CORE       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

START_DATE = dt.date(2023, 1, 1)
START_UTC = dt.datetime(2023, 1, 1, 0, 0, 0)
F = WD.FILES


def _fmt_iso(d):
    return d.strftime("%Y-%m-%d")


def _fmt_fi(d):
    return d.strftime("%d.%m.%Y")


def _write_csv(path, header, rows, bom=False):
    enc = "utf-8-sig" if bom else "utf-8"
    with open(path, "w", encoding=enc, newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def generate_pack(target_dir):
    os.makedirs(target_dir, exist_ok=True)

    # 1. Exact frozen core.py RNG draws (identical order to core.build_world_and_spec!)
    rng_core = np.random.default_rng(CORE.SEED)
    s1_data, _ = CORE.gen_step1(rng_core)
    s2_data, _ = CORE.gen_step2(rng_core)
    s3_data, _ = CORE.gen_step3(rng_core)

    # Independent RNG strictly for cosmetic Layer-1 mess, auxiliary fields, and distractors
    rng_tex = np.random.default_rng(CORE.SEED + 777)

    # --------------------------------------------------------------------------
    # STEP 1 FILES: lot_impurity_assays_2023_2025.csv & field_sampling_logs_2023_2025.csv
    # --------------------------------------------------------------------------
    assay_rows = []
    sample_rows = []
    shifts = ["A-SHIFT", "B-SHIFT", "C-SHIFT"]
    instruments = ["XRF-01", "XRF-02", "ICP-03", "ICP-04"]
    rigs = ["RIG-TMP-1", "RIG-TMP-2", "RIG-TKU-1", "RIG-TKU-2"]

    for s_idx, s in enumerate(WD.STREAMS):
        d = s1_data[s]
        pref = WD.STREAM_META[s]["lot_prefix"]
        n = len(d["y"])
        # Sort by day for natural chronological operational export order
        order = np.argsort(d["days"], kind="mergesort")
        for seq, idx in enumerate(order, 1):
            day_i = int(d["days"][idx])
            assay_d = START_DATE + dt.timedelta(days=day_i)
            lot_id = f"{pref}-{assay_d.year}-{seq:05d}"
            y_val = float(d["y"][idx])
            v_val = int(round(float(d["v"][idx])))
            lab_sh = shifts[int(rng_tex.integers(0, 3))]
            inst = instruments[int(rng_tex.integers(0, 4))]
            rig = rigs[int(rng_tex.integers(0, 4))]
            temp_c = round(float(rng_tex.normal(6.5 + 11.0 * np.sin(2.0 * np.pi * (day_i - 105) / 365.25), 3.8)), 1)
            moist = round(float(np.clip(rng_tex.normal(3.4 + 0.25 * s_idx, 0.55), 0.8, 8.5)), 2)

            assay_rows.append([lot_id, _fmt_iso(assay_d), s, f"{y_val:.6f}", lab_sh, inst])
            # Mixed Finnish DD.MM.YYYY (~28%) and ISO dates + occasional trailing space on rig/shift
            d_str = _fmt_fi(assay_d) if rng_tex.random() < 0.28 else _fmt_iso(assay_d)
            rig_str = (rig + " ") if rng_tex.random() < 0.08 else rig
            sample_rows.append([lot_id, d_str, rig_str, lab_sh, v_val, f"{temp_c:.1f}", f"{moist:.2f}"])

    # Layer-1 asynchronous exact duplicate batch rows (~420 assay, ~260 sampling)
    dup_assay_idx = rng_tex.choice(len(assay_rows), size=420, replace=False)
    for di in dup_assay_idx:
        assay_rows.append(list(assay_rows[int(di)]))
    dup_samp_idx = rng_tex.choice(len(sample_rows), size=260, replace=False)
    for di in dup_samp_idx:
        sample_rows.append(list(sample_rows[int(di)]))

    _write_csv(
        os.path.join(target_dir, F["lot_assays"]),
        ["lot_id", "assay_date", "stream_name", "impurity_index", "lab_shift", "instrument_code"],
        assay_rows,
        bom=False,
    )
    _write_csv(
        os.path.join(target_dir, F["sampling_logs"]),
        ["lot_id", "sample_date", "rig_code", "shift_code", "probe_spears", "outdoor_celsius", "moisture_pct"],
        sample_rows,
        bom=True,
    )

    # --------------------------------------------------------------------------
    # STEP 2 FILES: controller_cache_config_history_2023_2025.csv & controller_fallback_spells_2023_2025.csv
    # --------------------------------------------------------------------------
    cfg_rows = []
    spell_rows = []
    fw_revs = ["FW-4.1.2", "FW-4.2.0", "FW-4.2.4", "FW-4.3.1"]
    reasons = ["OPTICAL_DRIFT_TIMEOUT", "REAGENT_PUMP_FAULT", "BUS_LINK_LOSS", "SAMPLE_CELL_FLUSH"]
    total_cal_hours = WD.N_DAYS * 24.0  # 24,096.0 h -> 120 windows of 200.8 h each x 4 analyzers = 803.2 h

    for s_idx, s in enumerate(WD.STREAMS):
        d = s2_data[s]
        pref = WD.STREAM_META[s]["lot_prefix"]
        n_win = len(d["L_win"])
        ws = int(d["win_split"])
        cal_win_h = total_cal_hours / n_win  # 200.8 calendar hours mean
        # Vary individual window widths (+/- 12% around 200.8h) with exact zero sum inside each
        # (L_level, train/test) bucket so aggregate exposure H_u per TTL regime is unchanged!
        cal_hours_arr = np.full(n_win, cal_win_h, dtype=float)
        for is_test in (False, True):
            for lv in CORE.L_GRID:
                idxs = [
                    p for p in range(n_win)
                    if ((p >= ws) == is_test) and (float(d["L_win"][p]) == float(lv))
                ]
                if len(idxs) >= 2:
                    raw_d = rng_tex.uniform(-24.0, 24.0, size=len(idxs))
                    raw_d = raw_d - float(np.mean(raw_d))
                    for p, delta_h in zip(idxs, raw_d):
                        cal_hours_arr[p] = cal_win_h + float(delta_h)
        win_starts = []
        cur_t = START_UTC
        for p in range(n_win):
            t0 = cur_t
            t1 = cur_t + dt.timedelta(hours=float(cal_hours_arr[p]))
            cur_t = t1
            win_starts.append((t0, t1))
            cfg_id = f"CFG-{pref}-{p + 1:03d}"
            fw = fw_revs[min(3, p // 30)]
            poll_s = int([15, 20, 30][p % 3])
            hb_ms = int([250, 500, 750][(p + s_idx) % 3])
            cfg_rows.append([
                cfg_id,
                s,
                t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
                t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
                4,
                f"{4.0 * float(cal_hours_arr[p]):.4f}",
                f"{float(d['L_win'][p]):.1f}",
                fw,
                poll_s,
                hb_ms,
            ])

        # Individual fallback spells
        for sp_i, (w_val, p_win) in enumerate(zip(d["W"], d["win_sp"]), 1):
            t0, t1 = win_starts[int(p_win)]
            frac = float(rng_tex.uniform(0.02, 0.96))
            sp_ts = t0 + dt.timedelta(seconds=int(frac * (t1 - t0).total_seconds()))
            anz_id = f"{pref}-AN{int(rng_tex.integers(1, 5))}"
            rsn = reasons[int(rng_tex.integers(0, len(reasons)))]
            spell_id = f"SPL-{pref}-{sp_i:05d}"
            spell_rows.append([
                spell_id,
                s,
                anz_id,
                sp_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                f"{float(w_val):.6f}",
                rsn,
            ])

    # Layer-1 exact duplicate spell rows (~180)
    dup_sp_idx = rng_tex.choice(len(spell_rows), size=180, replace=False)
    for di in dup_sp_idx:
        spell_rows.append(list(spell_rows[int(di)]))

    _write_csv(
        os.path.join(target_dir, F["cache_cfg"]),
        [
            "config_id", "stream_name", "window_start_utc", "window_end_utc",
            "active_analyzers", "operating_hours", "cache_ttl_hours",
            "firmware_rev", "polling_sec", "heartbeat_ms",
        ],
        cfg_rows,
        bom=False,
    )
    _write_csv(
        os.path.join(target_dir, F["fallback"]),
        ["spell_id", "stream_name", "analyzer_id", "spell_start_utc", "fallback_hours", "fallback_reason"],
        spell_rows,
        bom=False,
    )

    # --------------------------------------------------------------------------
    # STEP 3 FILES: silo_discharge_quality_2023_2025.csv, kiln_discharge_batches_2023_2025.csv,
    #               quarry_2026_bench_assays.csv
    # --------------------------------------------------------------------------
    silo_rows = []
    batch_rows = []
    quarry_rows = []
    kiln_lines = ["KILN-1", "KILN-2", "KILN-3"]
    bench_sectors = ["NORTH-BENCH-1", "NORTH-BENCH-2", "EAST-BENCH-1", "SOUTH-BENCH-1"]

    for s_idx, s in enumerate(WD.STREAMS):
        d = s3_data[s]
        pref = WD.STREAM_META[s]["lot_prefix"]
        base_kt = WD.STREAM_META[s]["planned_kt_2026"] / 365.0

        # Round batch rho & ppm to 4 decimals first so daily bulk means reconcile EXACTLY to rounded batch rows
        b_day = d["b_day"]
        b_rho_r = np.round(d["b_rho"], 4)
        b_ppm_r = np.round(d["b_ppm"], 4)

        day_sum_rho = np.bincount(b_day, weights=b_rho_r, minlength=WD.N_DAYS)
        day_sum_ppm = np.bincount(b_day, weights=b_ppm_r, minlength=WD.N_DAYS)
        day_cnt = np.bincount(b_day, minlength=WD.N_DAYS)
        bulk_rho_exact = day_sum_rho / np.maximum(1, day_cnt)
        bulk_ppm_exact = day_sum_ppm / np.maximum(1, day_cnt)

        for d_i in range(WD.N_DAYS):
            p_date = START_DATE + dt.timedelta(days=d_i)
            did = f"SDQ-{pref}-{d_i + 1:04d}"
            kt_d = round(float(np.clip(rng_tex.normal(base_kt, 0.14 * base_kt), 0.35, 3.0)), 3)
            hum = round(float(np.clip(rng_tex.normal(76.0 - 9.0 * np.sin(2.0 * np.pi * (d_i - 105) / 365.25), 7.5), 35.0, 99.0)), 1)
            silo_rows.append([
                did,
                _fmt_iso(p_date),
                s,
                f"{float(d['y_day'][d_i]):.6f}",
                f"{float(bulk_ppm_exact[d_i]):.6f}",
                f"{float(bulk_rho_exact[d_i]):.4f}",
                f"{kt_d:.3f}",
                f"{hum:.1f}",
            ])

        for b_i, (di, rv, pv) in enumerate(zip(b_day, b_rho_r, b_ppm_r), 1):
            p_date = START_DATE + dt.timedelta(days=int(di))
            bid = f"KDB-{pref}-{b_i:05d}"
            kl = kiln_lines[int(rng_tex.integers(0, 3))]
            bmass = round(float(np.clip(rng_tex.normal(48.0, 4.5), 32.0, 66.0)), 2)
            batch_rows.append([
                bid,
                _fmt_iso(p_date),
                s,
                kl,
                f"{float(rv):.4f}",
                f"{float(pv):.4f}",
                f"{bmass:.2f}",
            ])

        # 2026 quarry bench cores (1,800/stream)
        for q_i, (rv, pv) in enumerate(zip(d["p26_rho"], d["p26_ppm"]), 1):
            cid = f"Q26-{pref}-{q_i:04d}"
            sec = bench_sectors[q_i % len(bench_sectors)]
            qmoist = round(float(np.clip(rng_tex.normal(3.1, 0.45), 1.0, 6.5)), 2)
            quarry_rows.append([
                cid,
                sec,
                s,
                f"{float(rv):.4f}",
                f"{float(pv):.4f}",
                f"{qmoist:.2f}",
            ])

    # Layer-1 exact duplicates (~75 silo daily, ~310 kiln batches)
    for di in rng_tex.choice(len(silo_rows), size=75, replace=False):
        silo_rows.append(list(silo_rows[int(di)]))
    for di in rng_tex.choice(len(batch_rows), size=310, replace=False):
        batch_rows.append(list(batch_rows[int(di)]))

    _write_csv(
        os.path.join(target_dir, F["silo_daily"]),
        [
            "discharge_day_id", "production_date", "stream_name",
            "chute_offgrade_per_1000kt", "daily_bulk_contaminant_ppm", "daily_bulk_density_kg_m3",
            "throughput_kt", "ambient_humidity_pct",
        ],
        silo_rows,
        bom=False,
    )
    _write_csv(
        os.path.join(target_dir, F["kiln_batches"]),
        [
            "batch_id", "production_date", "stream_name", "kiln_line",
            "batch_density_kg_m3", "batch_contaminant_ppm", "batch_mass_t",
        ],
        batch_rows,
        bom=False,
    )
    _write_csv(
        os.path.join(target_dir, F["quarry_2026"]),
        ["core_id", "bench_sector", "stream_name", "bulk_density_kg_m3", "contaminant_ppm", "moisture_pct"],
        quarry_rows,
        bom=False,
    )

    # --------------------------------------------------------------------------
    # RATIFIED 2026 OPERATING SCHEDULE (CSV, NOT a DRAFT_2026 XLSX!)
    # --------------------------------------------------------------------------
    sched_rows = []
    # Superseded PRELIMINARY revision rows (2025-08-29) using flat historical mid-TTL 6.0h
    for s in WD.STREAMS:
        meta = WD.STREAM_META[s]
        sched_rows.append([
            s, meta["site"], meta["silo"], "PRELIMINARY", WD.PRELIM_DATE,
            f"{meta['planned_kt_2026'] - 15.0:.1f}", "6.0", "64", "14.0",
        ])
    # Ratified RATIFIED revision rows (2025-10-14)
    for s in WD.STREAMS:
        meta = WD.STREAM_META[s]
        L_2026 = CORE.S2_PARAMS[s][4]
        sched_rows.append([
            s, meta["site"], meta["silo"], "RATIFIED", WD.RATIFIED_DATE,
            f"{meta['planned_kt_2026']:.1f}", f"{L_2026:.1f}", "64", "14.0",
        ])
    _write_csv(
        os.path.join(target_dir, F["schedule_2026"]),
        [
            "stream_name", "site", "silo_unit", "revision_status", "ratified_date",
            "planned_volume_kt_2026", "cache_ttl_hours", "commercial_lot_tonnes", "impurity_threshold",
        ],
        sched_rows,
        bom=False,
    )

    # --------------------------------------------------------------------------
    # DISTRACTOR 1: finnish_rail_freight_tariffs_2023_2025.csv (unlabelled, unused)
    # --------------------------------------------------------------------------
    corridors = [
        ("Tampere-Turku Port", 168),
        ("Tampere-Pori Port", 114),
        ("Turku-Kotka Hub", 289),
        ("Tampere-Oulu Bulk", 482),
    ]
    rail_rows = []
    for y in (2023, 2024, 2025):
        m_max = 9 if y == 2025 else 12
        for mo in range(1, m_max + 1):
            ym = f"{y}-{mo:02d}"
            for corr, km in corridors:
                base_eur = 0.048 * km + 4.2 + 0.35 * (y - 2023)
                tariff = round(float(base_eur + rng_tex.normal(0.0, 0.25)), 2)
                diesel_idx = round(float(104.0 + 3.2 * (y - 2023) + 2.5 * np.sin(mo / 2.0) + rng_tex.normal(0.0, 1.1)), 1)
                rail_rows.append([ym, corr, km, f"{tariff:.2f}", f"{diesel_idx:.1f}", "VR-BULK-STD"])
    _write_csv(
        os.path.join(target_dir, F["dist_rail"]),
        ["billing_month", "rail_corridor", "distance_km", "eur_per_tonne", "traction_fuel_index", "tariff_code"],
        rail_rows,
        bom=False,
    )

    # --------------------------------------------------------------------------
    # DISTRACTOR 2: tampere_turku_energy_and_barge_costs_2023_2025.xlsx (unlabelled, unused)
    # --------------------------------------------------------------------------
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Power Ledger"
    ws2 = wb.create_sheet("Coastal Bunker")

    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    fill_hdr = PatternFill("solid", fgColor="23425E")
    f_body = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(border_style="thin", color="CFD8E3")
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)

    h1 = ["Month", "Facility", "Electricity MWh", "Nord Pool FI EUR/MWh", "Grid Fee EUR/MWh", "Total Power EUR"]
    ws1.append(h1)
    for c in range(1, 7):
        cell = ws1.cell(1, c)
        cell.font, cell.fill, cell.border = f_hdr, fill_hdr, b_cell
        cell.alignment = Alignment(horizontal="center", vertical="center")
    r_i = 2
    for y in (2023, 2024, 2025):
        m_max = 9 if y == 2025 else 12
        for mo in range(1, m_max + 1):
            for fac, base_mwh in (("Tampere Works", 1420.0), ("Turku Terminal", 890.0)):
                mwh = round(float(base_mwh + 140.0 * np.cos(2.0 * np.pi * (mo - 1) / 12.0) + rng_tex.normal(0.0, 35.0)), 1)
                spot = round(float(54.0 + 16.0 * np.cos(2.0 * np.pi * (mo - 1) / 12.0) + rng_tex.normal(0.0, 6.5)), 2)
                grid = 18.40 if fac == "Tampere Works" else 16.95
                tot_eur = round(mwh * (spot + grid), 2)
                ws1.append([f"{y}-{mo:02d}", fac, mwh, spot, grid, tot_eur])
                for c in range(1, 7):
                    ws1.cell(r_i, c).font = f_body
                    ws1.cell(r_i, c).border = b_cell
                ws1.cell(r_i, 6).number_format = "#,##0.00"
                r_i += 1
    for i, w in enumerate((12, 18, 16, 20, 18, 18), 1):
        ws1.column_dimensions[get_column_letter(i)].width = w
    ws1.freeze_panes = "A2"

    h2 = ["Quarter", "Port Route", "MGO Bunker EUR/t", "Pilotage Fee EUR", "Ice-Class Surcharge EUR/kt"]
    ws2.append(h2)
    for c in range(1, 6):
        cell = ws2.cell(1, c)
        cell.font, cell.fill, cell.border = f_hdr, fill_hdr, b_cell
        cell.alignment = Alignment(horizontal="center", vertical="center")
    r2 = 2
    for y in (2023, 2024, 2025):
        q_max = 3 if y == 2025 else 4
        for q in range(1, q_max + 1):
            for route, pil in (("Turku-Rauma", 640), ("Turku-Hanko", 590), ("Turku-Stockholm", 980)):
                mgo = round(float(715.0 + 18.0 * (y - 2023) + rng_tex.normal(0.0, 22.0)), 2)
                ice = 1.85 if q == 1 else (0.45 if q == 4 else 0.00)
                ws2.append([f"{y}-Q{q}", route, mgo, pil, ice])
                for c in range(1, 6):
                    ws2.cell(r2, c).font = f_body
                    ws2.cell(r2, c).border = b_cell
                r2 += 1
    for i, w in enumerate((12, 18, 18, 18, 26), 1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.freeze_panes = "A2"

    dist_xlsx_path = os.path.join(target_dir, F["dist_energy"])
    wb.save(dist_xlsx_path)
    _, creator, last_by, created, modified = WD.DIST_XLSX_STAMP
    PP.normalize_ooxml(
        dist_xlsx_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Tampere Works and Turku Terminal Power and Coastal Bunker Ledger 2023-2025",
        excel=True,
        company=WD.ORG,
    )

    return {
        "assay_rows": len(assay_rows),
        "sample_rows": len(sample_rows),
        "cfg_rows": len(cfg_rows),
        "spell_rows": len(spell_rows),
        "silo_rows": len(silo_rows),
        "batch_rows": len(batch_rows),
        "quarry_rows": len(quarry_rows),
        "sched_rows": len(sched_rows),
        "rail_rows": len(rail_rows),
    }


if __name__ == "__main__":
    out_dir = os.path.join(TASK_DIR, "target")
    print(generate_pack(out_dir))
