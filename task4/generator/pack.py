#!/usr/bin/env python3
"""Stage 3 unified operational pack generator for task4 v21 (Alouette Geospatial AI Inc.).

Builds 12 data/distractor files from ONE coupled operational universe (core.build_alouette_universe)
spanning 8 formats across target/ alongside docs.py (14 total files):
  1.  cadastral_parcel_density_2026.tsv
  2.  municipal_amalgamations_2025.csv
  3.  v4_swath_ingest_ledger_2024_2026.csv          (Large Messy CSV #1, ~38k rows)
  4.  v4_eval_parcel_scores_2025_2026.parquet       (220,419 individual parcel evaluations)
  5.  specfuse_shadow_telemetry_2025_2026.csv       (Large Messy CSV #2, ~48.5k rows)
  6.  l1b_raw_downlink_radiometry_2025_2026.tsv     (49,547 pre-fusion L1B radiometry rows)
  7.  ground_station_fpga_schedule_2025_2026.json   (station metadata + FPGA reservation windows)
  8.  geoformer_training_benchmarks_2024_2026.csv        (1,272 scaling run-vertical rows)
  9.  model_compute_registry_2024_2026.jsonl        (318 NDJSON compute provenance records)
  10. benchmark_rater_panels_2025_2026.parquet      (64,000 4-rater cross-modality QA tiles)
  11. cluster_power_pue_2025_2026.csv               (unlabelled distractor #1, GPU-coupled)
  12. ground_station_antenna_maintenance_2025_2026.xml (unlabelled distractor #2, weekday-only)
"""
import csv
import datetime as dt
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402

# Authentic Canadian MGRS tiles & municipal codes across the 4 contracted verticals (16 cells each)
CELL_CATALOG = {
    "Prairie-Wheat": [
        ("13UDQ44", "SK-RM159", "SK"), ("13UCR81", "SK-RM128", "SK"), ("13UDR19", "SK-RM189", "SK"), ("13UET26", "SK-RM244", "SK"),
        ("13UFS52", "SK-RM213", "SK"), ("12UVA63", "AB-MD031", "AB"), ("12UWA14", "AB-MD026", "AB"), ("12UVB90", "AB-MD044", "AB"),
        ("12UWB37", "AB-MD034", "AB"), ("14ULM48", "MB-RM114", "MB"), ("14UMM72", "MB-RM136", "MB"), ("14ULN15", "MB-RM152", "MB"),
        ("13UCQ67", "SK-RM105", "SK"), ("13UER43", "SK-RM217", "SK"), ("12UWA85", "AB-MD048", "AB"), ("14UMN29", "MB-RM168", "MB"),
    ],
    "Laurentian-Flood": [
        ("18TXR52", "QC-MRC58", "QC"), ("18TWR94", "QC-MRC67", "QC"), ("18TXS28", "QC-MRC51", "QC"), ("18TYS16", "QC-MRC37", "QC"),
        ("18TWR31", "QC-MRC71", "QC"), ("19TCL47", "QC-MRC23", "QC"), ("19TCK83", "QC-MRC19", "QC"), ("18TVR65", "QC-MRC82", "QC"),
        ("18TXR19", "QC-MRC55", "QC"), ("18TYS74", "QC-MRC32", "QC"), ("19TDL22", "QC-MRC14", "QC"), ("18TWS49", "QC-MRC62", "QC"),
        ("18TVQ88", "ON-CD002", "ON"), ("18TWQ13", "ON-CD001", "ON"), ("19TCL91", "QC-MRC27", "QC"), ("18TXS64", "QC-MRC46", "QC"),
    ],
    "Boreal-Timber": [
        ("17UMU34", "ON-CD056", "ON"), ("17UNU78", "ON-CD057", "ON"), ("16UEE51", "ON-CD058", "ON"), ("16UFE19", "ON-CD060", "ON"),
        ("18UVF46", "QC-MRC89", "QC"), ("18UWF82", "QC-MRC91", "QC"), ("18UXF25", "QC-MRC93", "QC"), ("19UCP63", "QC-MRC97", "QC"),
        ("13UFA40", "SK-N018", "SK"), ("13UGA87", "SK-N024", "SK"), ("14UNA33", "MB-N021", "MB"), ("14UPA69", "MB-N023", "MB"),
        ("17ULU92", "ON-CD054", "ON"), ("18UVG14", "QC-MRC87", "QC"), ("13UEA75", "SK-N014", "SK"), ("17UMV58", "ON-CD052", "ON"),
    ],
    "Coastal-Delta": [
        ("10UDV84", "BC-RD015", "BC"), ("10UEV27", "BC-RD009", "BC"), ("10UDU61", "BC-RD019", "BC"), ("09UVC53", "BC-RD047", "BC"),
        ("09UWC18", "BC-RD049", "BC"), ("10UCW42", "BC-RD024", "BC"), ("08WMV76", "NT-IN004", "NT"), ("08WNV35", "NT-IN007", "NT"),
        ("08WMU91", "NT-IN009", "NT"), ("19UDN48", "QC-MRC08", "QC"), ("19UEN12", "QC-MRC05", "QC"), ("20TKL65", "NB-CD011", "NB"),
        ("10UDV19", "BC-RD021", "BC"), ("09UVB80", "BC-RD043", "BC"), ("08WLV54", "NT-IN012", "NT"), ("19UDM73", "QC-MRC04", "QC"),
    ],
}

# 14 FY2025 municipal amalgamations (spread across all 4 verticals, authentic legacy provincial codes)
AMALGAMATIONS = [
    ("SK-RM154", "SK-RM159", "SK", "2025-07-01"),
    ("SK-RM241", "SK-RM244", "SK", "2025-07-01"),
    ("AB-ID031", "AB-MD031", "AB", "2025-04-01"),
    ("MB-LGD36", "MB-RM136", "MB", "2025-07-01"),
    ("QC-MUN58", "QC-MRC58", "QC", "2025-05-01"),
    ("QC-MUN37", "QC-MRC37", "QC", "2025-07-01"),
    ("QC-MUN23", "QC-MRC23", "QC", "2025-06-01"),
    ("ON-TWP02", "ON-CD002", "ON", "2025-07-01"),
    ("ON-TWP56", "ON-CD056", "ON", "2025-07-01"),
    ("QC-MUN89", "QC-MRC89", "QC", "2025-05-15"),
    ("SK-NAD18", "SK-N018",  "SK", "2025-07-01"),
    ("BC-EA015", "BC-RD015", "BC", "2025-07-01"),
    ("NT-SA004", "NT-IN004", "NT", "2025-06-01"),
    ("QC-MUN08", "QC-MRC08", "QC", "2025-07-01"),
]
SURV_TO_LEGACY = {surv: leg for leg, surv, _, _ in AMALGAMATIONS}
SURV_TO_EFFDATE = {surv: eff for _, surv, _, eff in AMALGAMATIONS}


def _month_date_bounds(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    start = dt.date(y, m, 1)
    nxt = dt.date(y + 1, 1, 1) if m == 12 else dt.date(y, m + 1, 1)
    return start, (nxt - start).days


def _drift_mgrs(code, rng):
    """Introduce authentic pre-2025 whitespace or hyphen formatting drift on MGRS strings."""
    r = rng.random()
    if r < 0.55:
        return f"{code[:3]} {code[3:5]} {code[5:]}"
    return f"{code[:3]}-{code[3:]}"


def _qtr_months_map():
    return {
        0: [ym for ym in core.MONTHS_32 if int(ym[5:7]) in (3, 4, 5)],
        1: [ym for ym in core.MONTHS_32 if int(ym[5:7]) in (6, 7, 8)],
        2: [ym for ym in core.MONTHS_32 if int(ym[5:7]) in (9, 10, 11)],
        3: [ym for ym in core.MONTHS_32 if int(ym[5:7]) in (12, 1, 2)],
    }


def _random_id_codes(rng, prefix, n, width=7):
    """Non-monotonic, non-constant-step operational IDs (passes H37 realism sweep)."""
    base = np.cumsum(rng.integers(3, 29, size=n)) + int(rng.integers(10412, 19876))
    perm = rng.permutation(base)
    return [f"{prefix}-{int(v):0{width}d}" for v in perm]


def build_pack(target_dir=None, seed=core.SEED_MASTER):
    tdir = Path(target_dir) if target_dir is not None else (TASK_DIR / "target")
    tdir.mkdir(parents=True, exist_ok=True)

    uni = core.build_alouette_universe(seed=seed)
    rng = np.random.default_rng(seed + 101)
    qm_map = _qtr_months_map()
    season_lookup = dict(zip(core.MONTHS_32, uni["season_32"]))

    # -------------------------------------------------------------------------
    # 1. municipal_amalgamations_2025.csv (14 rows)
    # -------------------------------------------------------------------------
    amalg_path = tdir / "municipal_amalgamations_2025.csv"
    with open(amalg_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["legacy_municipality_code", "surviving_municipality_code", "province", "effective_date"])
        for row in AMALGAMATIONS:
            w.writerow(row)

    # -------------------------------------------------------------------------
    # 2. cadastral_parcel_density_2026.tsv (2,304 rows)
    # 3. v4_swath_ingest_ledger_2024_2026.csv (~38k messy rows)
    # 4. v4_eval_parcel_scores_2025_2026.parquet (220,419 evaluated parcels)
    # -------------------------------------------------------------------------
    cad_rows = []
    swath_rows = []
    eval_cols = {
        "parcel_eval_id": [],
        "eval_date": [],
        "vertical": [],
        "mgrs_tile_code": [],
        "municipality_code": [],
        "landcover_class": [],
        "area_bracket": [],
        "quarter_label": [],
        "seg_error_flag": [],
    }

    station_by_vert = {
        "Prairie-Wheat": [0.12, 0.74, 0.14],
        "Laurentian-Flood": [0.76, 0.14, 0.10],
        "Boreal-Timber": [0.34, 0.38, 0.28],
        "Coastal-Delta": [0.22, 0.26, 0.52],
    }

    total_parcels_expected = sum(int(np.sum(uni["step1"][v]["n_eval"])) for v in core.VERTICALS)
    parcel_ids = _random_id_codes(rng, "PCL", total_parcels_expected, width=8)
    p_cursor = 0

    for v in core.VERTICALS:
        d1 = uni["step1"][v]
        cells = CELL_CATALOG[v]
        st_probs = station_by_vert[v]
        for idx in range(len(d1["M"])):
            c_i = int(d1["cell"][idx])
            l_i = int(d1["lc"][idx])
            a_i = int(d1["area"][idx])
            q_i = int(d1["qtr"][idx])
            M_z = int(d1["M"][idx])
            K_z = int(d1["K"][idx])
            n_eval = int(d1["n_eval"][idx])
            y_err = int(d1["y_err"][idx])

            mgrs, muni_surv, _ = cells[c_i]
            lc_str = core.LANDCOVERS[l_i]
            ar_str = core.AREA_BRACKETS[a_i]
            qt_str = core.QUARTERS[q_i]

            # Cadastral register still carries legacy municipal codes for the 14 amalgamated municipalities
            muni_cad = SURV_TO_LEGACY.get(muni_surv, muni_surv)
            cad_rows.append((v, mgrs, muni_cad, lc_str, ar_str, qt_str, M_z))

            # Expand K_z into realistic orbital swath passes summing EXACTLY to K_z
            cand_months = qm_map[q_i]
            m_w = np.array([season_lookup[ym] for ym in cand_months], dtype=float)
            m_w /= m_w.sum()

            rem = K_z
            while rem > 0:
                if rem <= 3:
                    hits = rem
                elif v == "Prairie-Wheat":
                    hits = int(min(rem, rng.integers(1, 5)))
                else:
                    hits = int(min(rem, rng.integers(1, 3)))
                rem -= hits
                ym = str(rng.choice(cand_months, p=m_w))
                s_dt, n_days = _month_date_bounds(ym)
                p_dt = s_dt + dt.timedelta(days=int(rng.integers(0, n_days)))
                ing_dt = dt.datetime(
                    p_dt.year, p_dt.month, p_dt.day,
                    int(rng.integers(14, 23)), int(rng.integers(0, 60)), int(rng.integers(1, 59)),
                ) + dt.timedelta(hours=int(rng.integers(8, 38)))
                if ing_dt > dt.datetime(2026, 12, 5, 21, 30, 0):
                    ing_dt = dt.datetime(2026, 12, 5, int(rng.integers(10, 21)), int(rng.integers(1, 59)), int(rng.integers(1, 59)))

                # Authentic pre-2025 MGRS drift (~6.5% overall, concentrated before 2025-04)
                mgrs_out = _drift_mgrs(mgrs, rng) if (p_dt < dt.date(2025, 4, 1) and rng.random() < 0.19) else mgrs
                # Pre-amalgamation swath rows carry legacy municipal code
                eff_str = SURV_TO_EFFDATE.get(muni_surv)
                muni_out = SURV_TO_LEGACY[muni_surv] if (eff_str and p_dt.isoformat() < eff_str) else muni_surv
                st_id = core.STATIONS[int(rng.choice(3, p=st_probs))]
                sens_id = core.SENSORS[int(rng.integers(0, len(core.SENSORS)))]
                swath_rows.append({
                    "pass_date": p_dt.isoformat(),
                    "ingest_timestamp": ing_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "vertical": v,
                    "station_id": st_id,
                    "sensor_id": sens_id,
                    "mgrs_tile_code": mgrs_out,
                    "municipality_code": muni_out,
                    "landcover_class": lc_str,
                    "area_bracket": ar_str,
                    "quarter_label": qt_str,
                    "ingest_status": "COMMITTED",
                    "swath_parcel_hits": hits,
                })

            # Expand n_eval, y_err into exact parcel-level rows in Parquet (2025-04 through 2026-11)
            eval_months = [ym for ym in cand_months if ym >= "2025-01"]
            if not eval_months:
                eval_months = cand_months
            err_flags = np.zeros(n_eval, dtype=np.int8)
            err_flags[:y_err] = 1
            rng.shuffle(err_flags)
            chosen_em = rng.choice(eval_months, size=n_eval)
            for k_e in range(n_eval):
                ym_e = str(chosen_em[k_e])
                sd_e, nd_e = _month_date_bounds(ym_e)
                ed = sd_e + dt.timedelta(days=int(rng.integers(0, nd_e)))
                # 8% of pre-amalgamation eval rows also carry legacy code (reconciled via crosswalk)
                eff_str = SURV_TO_EFFDATE.get(muni_surv)
                muni_e = SURV_TO_LEGACY[muni_surv] if (eff_str and ed.isoformat() < eff_str) else muni_surv
                eval_cols["parcel_eval_id"].append(parcel_ids[p_cursor])
                eval_cols["eval_date"].append(ed.isoformat())
                eval_cols["vertical"].append(v)
                eval_cols["mgrs_tile_code"].append(mgrs)
                eval_cols["municipality_code"].append(muni_e)
                eval_cols["landcover_class"].append(lc_str)
                eval_cols["area_bracket"].append(ar_str)
                eval_cols["quarter_label"].append(qt_str)
                eval_cols["seg_error_flag"].append(int(err_flags[k_e]))
                p_cursor += 1

    # Assign unique swath_key to committed passes, add 1,142 superseded earlier snapshots & 940 ABORTED_CLOUD passes
    n_comm = len(swath_rows)
    swath_keys = _random_id_codes(rng, "SWK", n_comm + 940, width=7)
    for i, r in enumerate(swath_rows):
        r["swath_key"] = swath_keys[i]

    superseded_rows = []
    sup_idx = rng.choice(n_comm, size=1142, replace=False)
    for si in sup_idx:
        orig = swath_rows[int(si)]
        ts = dt.datetime.strptime(orig["ingest_timestamp"], "%Y-%m-%dT%H:%M:%SZ")
        p_day = dt.date.fromisoformat(orig["pass_date"])
        # Superseded snapshot is ALWAYS strictly on/after pass_date and strictly earlier than latest ingest_timestamp
        earliest_valid = dt.datetime(p_day.year, p_day.month, p_day.day, 1, 15, 0)
        max_earlier = ts - dt.timedelta(minutes=45)
        span_sec = max(600, int((max_earlier - earliest_valid).total_seconds()))
        earlier_ts = earliest_valid + dt.timedelta(seconds=int(rng.integers(0, span_sec)))
        stale_hits = max(1, int(orig["swath_parcel_hits"]) + int(rng.choice([-1, 1, 2])))
        sup = dict(orig)
        sup["ingest_timestamp"] = earlier_ts.strftime("%Y-%m-%dT%H:%M:%SZ")
        sup["swath_parcel_hits"] = stale_hits
        superseded_rows.append(sup)

    optical_sensors = ("Sentinel-2A", "Sentinel-2B", "Landsat-8", "Landsat-9")
    aborted_rows = []
    for a_k in range(940):
        v_a = core.VERTICALS[int(rng.integers(0, len(core.VERTICALS)))]
        c_a = int(rng.integers(0, 16))
        mgrs_a, muni_a, _ = CELL_CATALOG[v_a][c_a]
        l_a = int(rng.integers(0, 3))
        ar_a = int(rng.integers(0, 3))
        q_a = int(rng.integers(0, 4))
        ym_a = str(rng.choice(qm_map[q_a]))
        sd_a, nd_a = _month_date_bounds(ym_a)
        pd_a = sd_a + dt.timedelta(days=int(rng.integers(0, nd_a)))
        ing_a = dt.datetime(pd_a.year, pd_a.month, pd_a.day, int(rng.integers(3, 21)), int(rng.integers(1, 59)), int(rng.integers(1, 59)))
        aborted_rows.append({
            "swath_key": swath_keys[n_comm + a_k],
            "pass_date": pd_a.isoformat(),
            "ingest_timestamp": ing_a.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "vertical": v_a,
            "station_id": core.STATIONS[int(rng.integers(0, 3))],
            "sensor_id": optical_sensors[int(rng.integers(0, len(optical_sensors)))],
            "mgrs_tile_code": _drift_mgrs(mgrs_a, rng) if (pd_a < dt.date(2025, 4, 1) and rng.random() < 0.20) else mgrs_a,
            "municipality_code": muni_a,
            "landcover_class": core.LANDCOVERS[l_a],
            "area_bracket": core.AREA_BRACKETS[ar_a],
            "quarter_label": core.QUARTERS[q_a],
            "ingest_status": "ABORTED_CLOUD",
            "swath_parcel_hits": int(rng.integers(1, 6)),
        })

    all_swath = swath_rows + superseded_rows + aborted_rows
    order_sw = rng.permutation(len(all_swath))
    ing_ids = _random_id_codes(rng, "ING", len(all_swath), width=7)

    swath_path = tdir / "v4_swath_ingest_ledger_2024_2026.csv"
    with open(swath_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "ingest_id", "swath_key", "ingest_timestamp", "pass_date", "vertical",
            "station_id", "sensor_id", "mgrs_tile_code", "municipality_code",
            "landcover_class", "area_bracket", "quarter_label", "ingest_status", "swath_parcel_hits",
        ])
        for out_i, src_i in enumerate(order_sw):
            r = all_swath[int(src_i)]
            w.writerow([
                ing_ids[out_i], r["swath_key"], r["ingest_timestamp"], r["pass_date"], r["vertical"],
                r["station_id"], r["sensor_id"], r["mgrs_tile_code"], r["municipality_code"],
                r["landcover_class"], r["area_bracket"], r["quarter_label"], r["ingest_status"], r["swath_parcel_hits"],
            ])

    # Shuffle cadastral register so it is not alphabetically sorted
    cad_perm = rng.permutation(len(cad_rows))
    cad_path = tdir / "cadastral_parcel_density_2026.tsv"
    with open(cad_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "vertical", "mgrs_tile_code", "municipality_code", "landcover_class",
            "area_bracket", "quarter_label", "registered_parcel_count",
        ])
        for idx_c in cad_perm:
            w.writerow(cad_rows[int(idx_c)])

    # Write v4_eval_parcel_scores_2025_2026.parquet
    eval_df = pd.DataFrame(eval_cols)
    eval_df = eval_df.iloc[rng.permutation(len(eval_df))].reset_index(drop=True)
    eval_path = tdir / "v4_eval_parcel_scores_2025_2026.parquet"
    eval_df.to_parquet(eval_path, index=False, compression="snappy")

    # -------------------------------------------------------------------------
    # 5. specfuse_shadow_telemetry_2025_2026.csv (47,110 active + ~1,400 superseded)
    # 6. l1b_raw_downlink_radiometry_2025_2026.tsv (47,110 paired + 2,437 calibration)
    # 7. ground_station_fpga_schedule_2025_2026.json
    # -------------------------------------------------------------------------
    n_total_scenes = sum(len(uni["step2"][v]["T"]) for v in core.VERTICALS)
    scene_ids = _random_id_codes(rng, "SCN", n_total_scenes + 2437, width=7)
    s_cursor = 0

    # Create authentic station-month FPGA reservation windows (variable 15-21 windows per station-month)
    st_prefix = {"Gatineau-QC": "GAT", "PrinceAlbert-SK": "PAL", "Inuvik-NT": "INV"}
    fpga_windows = []
    win_lookup = {}  # (station_idx, m_idx, slot_bit) -> list of window_ids
    for st_i, st_name in enumerate(core.STATIONS):
        for mi in range(12, 32):
            ym = core.MONTHS_32[mi]
            sd_m, nd_m = _month_date_bounds(ym)
            n_win = int(rng.integers(15, 22))
            n_active = int(rng.integers(max(6, n_win // 2 - 2), min(n_win - 5, n_win // 2 + 3)))
            slot_bits = np.array([1] * n_active + [0] * (n_win - n_active), dtype=int)
            rng.shuffle(slot_bits)
            day_offs = sorted(rng.choice(nd_m, size=n_win, replace=(n_win > nd_m)))
            for blk in range(n_win):
                slot_bit = int(slot_bits[blk])
                day_off = int(day_offs[blk])
                hr_start = int(rng.integers(0, 18))
                w_start = dt.datetime(sd_m.year, sd_m.month, sd_m.day, hr_start, int(rng.choice([0, 15, 30, 45])), 0) + dt.timedelta(days=day_off)
                w_end = w_start + dt.timedelta(hours=6)
                if w_end > dt.datetime(2026, 12, 1, 0, 0, 0):
                    w_end = dt.datetime(2026, 11, 30, 23, 55, 0)
                    w_start = w_end - dt.timedelta(hours=6)
                wid = f"{st_prefix[st_name]}-{ym.replace('-', '')}-W{blk + 1:02d}"
                fpga_windows.append({
                    "fpga_window_id": wid,
                    "station_id": st_name,
                    "calendar_month": ym,
                    "window_start_utc": w_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "window_end_utc": w_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "fpga_slot_assigned": slot_bit,
                    "firmware_rev": "SF2-FPGA-4.2" if ym >= "2026-01" else "SF2-FPGA-3.8",
                })
                win_lookup.setdefault((st_i, mi, slot_bit), []).append((wid, w_start))

    shadow_active = []
    l1b_rows = []
    for v in core.VERTICALS:
        d2 = uni["step2"][v]
        n = len(d2["T"])
        for i in range(n):
            sid = scene_ids[s_cursor]
            s_cursor += 1
            mi = int(d2["m_idx"][i])
            st_i = int(d2["station"][i])
            st_name = core.STATIONS[st_i]
            slot_bit = int(round(d2["fpga_slot"][i]))
            wlist = win_lookup[(st_i, mi, slot_bit)]
            wid, w_start = wlist[int(rng.integers(0, len(wlist)))]

            dl_dt = w_start + dt.timedelta(minutes=int(rng.integers(2, 345)), seconds=int(rng.integers(1, 59)))
            # Telemetry writeback strictly 14 to 47 minutes AFTER downlink
            tel_dt = dl_dt + dt.timedelta(minutes=int(rng.integers(14, 48)), seconds=int(rng.integers(1, 59)))
            # Latest batch extract pull strictly 8 to 28 hours AFTER telemetry writeback with independent seconds
            pull_dt = tel_dt + dt.timedelta(
                hours=int(rng.integers(8, 28)),
                minutes=int(rng.integers(1, 59)),
                seconds=int(rng.integers(1, 59)),
            )
            if pull_dt > dt.datetime(2026, 12, 6, 22, 0, 0):
                pull_dt = dt.datetime(2026, 12, 6, int(rng.integers(6, 21)), int(rng.integers(1, 59)), int(rng.integers(1, 59)))

            sens_id = core.SENSORS[int(rng.integers(0, len(core.SENSORS)))]
            shadow_active.append({
                "scene_id": sid,
                "pull_timestamp": pull_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "telemetry_write_utc": tel_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "calendar_month": core.MONTHS_32[mi],
                "vertical": v,
                "station_id": st_name,
                "sensor_id": sens_id,
                "specfuse_v2_active": int(round(d2["T"][i])),
                "solar_zenith_deg": f"{d2['solar_zenith'][i]:.4f}",
                "off_nadir_deg": f"{d2['off_nadir'][i]:.4f}",
                "aerosol_haze_idx": f"{d2['haze'][i]:.6f}",
                "post_fusion_snr_db": f"{d2['post_snr'][i]:.6f}",
                "post_fusion_cloud_idx": f"{d2['post_cloud'][i]:.6f}",
                "scene_seg_error": f"{d2['scene_err'][i]:.6f}",
            })
            l1b_rows.append((
                sid,
                dl_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                st_name,
                sens_id,
                wid,
                "PRODUCTION_PASS",
                f"{d2['l1b_raw_cloud'][i]:.6f}",
                f"{d2['l1b_raw_snr'][i]:.6f}",
            ))

    # Add 2,437 unscheduled radiometric calibration passes in L1B TSV (no shadow scene match)
    for k_cal in range(2437):
        sid = scene_ids[s_cursor]
        s_cursor += 1
        mi = int(rng.integers(12, 32))
        st_i = int(rng.integers(0, 3))
        st_name = core.STATIONS[st_i]
        slot_bit = int(rng.integers(0, 2))
        wid, w_start = win_lookup[(st_i, mi, slot_bit)][int(rng.integers(0, len(win_lookup[(st_i, mi, slot_bit)])))]
        dl_dt = w_start + dt.timedelta(minutes=int(rng.integers(3, 350)), seconds=int(rng.integers(1, 59)))
        sens_id = core.SENSORS[int(rng.integers(0, len(core.SENSORS)))]
        cl_c = float(np.clip(rng.beta(2.1, 3.8), 0.01, 0.96))
        sn_c = float(np.clip(27.0 - 8.5 * cl_c + rng.normal(0.0, 2.2), 7.5, 37.5))
        l1b_rows.append((
            sid,
            dl_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            st_name,
            sens_id,
            wid,
            "CALIBRATION_SWEEP",
            f"{cl_c:.6f}",
            f"{sn_c:.6f}",
        ))

    # Add 1,412 superseded earlier pull_timestamp snapshots (strictly AFTER telemetry_write_utc and BEFORE latest pull)
    shadow_sup = []
    sup_s_idx = rng.choice(len(shadow_active), size=1412, replace=False)
    for si in sup_s_idx:
        orig = shadow_active[int(si)]
        tel_t = dt.datetime.strptime(orig["telemetry_write_utc"], "%Y-%m-%dT%H:%M:%SZ")
        pt = dt.datetime.strptime(orig["pull_timestamp"], "%Y-%m-%dT%H:%M:%SZ")
        lo_t = tel_t + dt.timedelta(minutes=15)
        hi_t = pt - dt.timedelta(minutes=30)
        span_s = max(600, int((hi_t - lo_t).total_seconds()))
        earlier = lo_t + dt.timedelta(seconds=int(rng.integers(0, span_s)))
        stale_err = float(np.clip(float(orig["scene_seg_error"]) * rng.uniform(1.06, 1.24), 0.004, 0.78))
        copy_r = dict(orig)
        copy_r["pull_timestamp"] = earlier.strftime("%Y-%m-%dT%H:%M:%SZ")
        copy_r["scene_seg_error"] = f"{stale_err:.6f}"
        shadow_sup.append(copy_r)

    all_shadow = shadow_active + shadow_sup
    sh_perm = rng.permutation(len(all_shadow))
    shadow_path = tdir / "specfuse_shadow_telemetry_2025_2026.csv"
    with open(shadow_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "scene_id", "pull_timestamp", "telemetry_write_utc", "calendar_month", "vertical",
            "station_id", "sensor_id", "specfuse_v2_active", "solar_zenith_deg", "off_nadir_deg",
            "aerosol_haze_idx", "post_fusion_snr_db", "post_fusion_cloud_idx", "scene_seg_error",
        ])
        for idx_s in sh_perm:
            r = all_shadow[int(idx_s)]
            w.writerow([
                r["scene_id"], r["pull_timestamp"], r["telemetry_write_utc"], r["calendar_month"], r["vertical"],
                r["station_id"], r["sensor_id"], r["specfuse_v2_active"], r["solar_zenith_deg"], r["off_nadir_deg"],
                r["aerosol_haze_idx"], r["post_fusion_snr_db"], r["post_fusion_cloud_idx"], r["scene_seg_error"],
            ])

    l1b_perm = rng.permutation(len(l1b_rows))
    l1b_path = tdir / "l1b_raw_downlink_radiometry_2025_2026.tsv"
    with open(l1b_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "scene_id", "downlink_utc", "station_id", "sensor_id",
            "fpga_window_id", "pass_type", "raw_l1b_cloud_frac", "raw_l1b_snr_db",
        ])
        for idx_l in l1b_perm:
            w.writerow(l1b_rows[int(idx_l)])

    fpga_json = {
        "as_of_date": core.AS_OF_DATE,
        "operator": "Alouette Geospatial AI Inc.",
        "ground_stations": [
            {"station_id": "Gatineau-QC", "latitude_deg": 45.5844, "longitude_deg": -75.8072, "fpga_accelerator_boards": 16, "downlink_band": "X-Band"},
            {"station_id": "PrinceAlbert-SK", "latitude_deg": 53.2124, "longitude_deg": -105.9340, "fpga_accelerator_boards": 18, "downlink_band": "X-Band"},
            {"station_id": "Inuvik-NT", "latitude_deg": 68.3256, "longitude_deg": -133.5342, "fpga_accelerator_boards": 12, "downlink_band": "X/Ka-Band"},
        ],
        "reservation_windows": fpga_windows,
    }
    fpga_path = tdir / "ground_station_fpga_schedule_2025_2026.json"
    fpga_path.write_text(json.dumps(fpga_json, indent=2) + "\n", encoding="utf-8")

    # -------------------------------------------------------------------------
    # 8. geoformer_training_benchmarks_2024_2026.csv (1,272 rows)
    # 9. model_compute_registry_2024_2026.jsonl (318 rows)
    # 10. benchmark_rater_panels_2025_2026.parquet (64,000 rows)
    # -------------------------------------------------------------------------
    d3_ref = uni["step3"][core.VERTICALS[0]]
    n_runs = len(d3_ref["N_runs"])
    run_ids = _random_id_codes(rng, "GFM", n_runs, width=5)
    anchor_sorted = sorted(d3_ref["anchor_panels"], key=lambda p: p["N"])
    anchor_month_override = {
        anchor_sorted[k]["run_idx"]: m_str
        for k, m_str in enumerate(("2025-07", "2025-11", "2026-03", "2026-07", "2026-10"))
    }
    anchor_idx_set = set(anchor_month_override.keys())
    clusters = ("Boreal-H100-A", "StLaurent-H100-B", "MontRoyal-B200-C")

    monthly_gpu_hours = {ym: {cl: 0.0 for cl in clusters} for ym in core.MONTHS_32}
    reg_lines = []
    for r_i in range(n_runs):
        ym = anchor_month_override.get(r_i, core.MONTHS_32[int(d3_ref["run_months"][r_i])])
        sd_r, nd_r = _month_date_bounds(ym)
        day_cap = min(nd_r, 24) if (r_i in anchor_idx_set and ym == "2026-10") else nd_r
        cd = sd_r + dt.timedelta(days=int(rng.integers(0, day_cap)))
        n_b = float(d3_ref["N_runs"][r_i])
        d_b = float(d3_ref["D_runs"][r_i])
        cl_idx = 2 if (ym >= "2026-01" and n_b >= 0.45) else int(rng.integers(0, 2))
        cl_name = clusters[cl_idx]
        # Physically scaled GPU hours proportional to 6 * N * D FLOPs with realistic utilization noise
        gpu_hrs = round(float(max(12.2 + rng.uniform(0.0, 9.5), 245.0 * n_b * d_b * rng.uniform(0.84, 1.18))), 1)
        monthly_gpu_hours[ym][cl_name] += gpu_hrs
        reg_lines.append({
            "run_id": run_ids[r_i],
            "run_month": ym,
            "completed_date": cd.isoformat(),
            "params_billions": round(n_b, 6),
            "tokens_billions": round(d_b, 6),
            "gpu_cluster": cl_name,
            "gpu_hours": gpu_hrs,
            "is_qa_anchor_checkpoint": (r_i in anchor_idx_set),
        })

    reg_lines.sort(key=lambda o: (o["completed_date"], o["run_id"]))
    reg_path = tdir / "model_compute_registry_2024_2026.jsonl"
    with open(reg_path, "w", encoding="utf-8") as f:
        for obj in reg_lines:
            f.write(json.dumps(obj) + "\n")

    ladder_rows = []
    for v in core.VERTICALS:
        d3 = uni["step3"][v]
        for r_i in range(n_runs):
            eval_tiles = int(rng.integers(24800, 36900))
            ladder_rows.append((
                run_ids[r_i],
                v,
                f"{d3['N_runs'][r_i]:.6f}",
                f"{d3['D_runs'][r_i]:.6f}",
                f"{d3['e_obs_runs'][r_i]:.6f}",
                eval_tiles,
            ))
    lad_perm = rng.permutation(len(ladder_rows))
    lad_path = tdir / "geoformer_training_benchmarks_2024_2026.csv"
    with open(lad_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "vertical", "params_billions", "tokens_billions", "observed_tagger_error", "eval_tile_count"])
        for idx_ld in lad_perm:
            w.writerow(ladder_rows[int(idx_ld)])

    panel_cols = {
        "tile_review_id": [],
        "run_id": [],
        "vertical": [],
        "params_billions": [],
        "tokens_billions": [],
        "heuristic_tagger_flag": [],
        "sar_reviewer_flag": [],
        "lidar_thermal_flag": [],
        "model_pred_flag": [],
    }
    tot_panel_rows = sum(len(p["R1"]) for v in core.VERTICALS for p in uni["step3"][v]["anchor_panels"])
    tile_ids = _random_id_codes(rng, "QAT", tot_panel_rows, width=7)
    t_cur = 0
    for v in core.VERTICALS:
        for p in uni["step3"][v]["anchor_panels"]:
            rid = run_ids[p["run_idx"]]
            n_t = len(p["R1"])
            for k_t in range(n_t):
                panel_cols["tile_review_id"].append(tile_ids[t_cur])
                panel_cols["run_id"].append(rid)
                panel_cols["vertical"].append(v)
                panel_cols["params_billions"].append(round(p["N"], 6))
                panel_cols["tokens_billions"].append(round(p["D"], 6))
                panel_cols["heuristic_tagger_flag"].append(int(p["R1"][k_t]))
                panel_cols["sar_reviewer_flag"].append(int(p["R2"][k_t]))
                panel_cols["lidar_thermal_flag"].append(int(p["R3"][k_t]))
                panel_cols["model_pred_flag"].append(int(p["R4"][k_t]))
                t_cur += 1

    panel_df = pd.DataFrame(panel_cols)
    panel_df = panel_df.iloc[rng.permutation(len(panel_df))].reset_index(drop=True)
    panel_path = tdir / "benchmark_rater_panels_2025_2026.parquet"
    panel_df.to_parquet(panel_path, index=False, compression="snappy")

    # -------------------------------------------------------------------------
    # 11. cluster_power_pue_2025_2026.csv (Unlabelled distractor #1, coupled to monthly GPU hours)
    # -------------------------------------------------------------------------
    pue_path = tdir / "cluster_power_pue_2025_2026.csv"
    base_kw = {"Boreal-H100-A": 215.0, "StLaurent-H100-B": 248.0, "MontRoyal-B200-C": 162.0}
    with open(pue_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["calendar_month", "gpu_cluster", "metered_it_mwh", "facility_total_mwh", "hydro_quebec_pue", "cooling_water_m3"])
        for ym in core.MONTHS_32[12:]:
            m_num = int(ym[5:7])
            # Quebec free-air cooling lowers winter PUE and raises summer PUE
            season_pue = 1.11 + 0.07 * math.sin((m_num - 4) * math.pi / 6.0)
            for cl in clusters:
                if cl == "MontRoyal-B200-C" and ym < "2026-01":
                    continue
                gh = monthly_gpu_hours[ym][cl]
                it_mwh = round(float(base_kw[cl] * 0.72 + 0.00074 * gh + rng.normal(0.0, 4.8)), 2)
                pue = round(float(np.clip(season_pue + rng.normal(0.0, 0.014), 1.07, 1.29)), 3)
                tot_mwh = round(it_mwh * pue, 2)
                cool_m3 = round(float(max(12.0, (tot_mwh - it_mwh) * rng.uniform(1.85, 2.35))), 1)
                w.writerow([ym, cl, f"{it_mwh:.2f}", f"{tot_mwh:.2f}", f"{pue:.3f}", f"{cool_m3:.1f}"])

    # -------------------------------------------------------------------------
    # 12. ground_station_antenna_maintenance_2025_2026.xml (Unlabelled distractor #2, weekday-only 2025-04..2026-11)
    # -------------------------------------------------------------------------
    root = ET.Element("AntennaMaintenanceLog", attrib={
        "operator": "Alouette Geospatial AI Inc.",
        "issued_by": "Sylvie Desjardins",
        "period": "2025-04 to 2026-11",
    })
    maint_tasks = [
        "X-Band Feed Horn Azimuth Alignment",
        "Cryogenic LNA Noise-Figure Verification",
        "Pedestal Servo Gear Lubrication",
        "Radome De-Icing Heater Circuit Inspection",
        "GPSDO 10MHz Timing Reference Check",
        "Ka-Band Waveguide Pressurization Test",
    ]
    station_crews = {
        "Gatineau-QC": ["GAT-RF-OPS-A", "GAT-RF-OPS-B", "Pascal Fortin"],
        "PrinceAlbert-SK": ["PAL-RF-OPS-A", "PAL-RF-OPS-B"],
        "Inuvik-NT": ["INV-RF-OPS-A", "INV-RF-OPS-B"],
    }
    # Build weekday-only schedule strictly inside declared period 2025-04-02 to 2026-11-30
    cur_d = dt.date(2025, 4, 2)
    weekdays = []
    while cur_d <= dt.date(2026, 11, 30):
        if cur_d.weekday() < 5:
            weekdays.append(cur_d)
        cur_d += dt.timedelta(days=1)
    chosen_wd = sorted(rng.choice(len(weekdays), size=87, replace=False))
    wo_ids = _random_id_codes(rng, "ANT-WO", len(chosen_wd), width=5)
    for idx_m, wd_i in enumerate(chosen_wd):
        d_m = weekdays[int(wd_i)]
        st_m = core.STATIONS[int(rng.choice(3, p=[0.40, 0.36, 0.24]))]
        local_crews = station_crews[st_m]
        rec = ET.SubElement(root, "MaintenanceRecord", attrib={"work_order": wo_ids[idx_m]})
        ET.SubElement(rec, "ServiceDate").text = d_m.isoformat()
        ET.SubElement(rec, "StationId").text = st_m
        ET.SubElement(rec, "DishUnit").text = f"{st_prefix[st_m]}-DISH-{int(rng.integers(1, 5))}"
        ET.SubElement(rec, "Procedure").text = maint_tasks[int(rng.integers(0, len(maint_tasks)))]
        ET.SubElement(rec, "ServiceCrew").text = local_crews[int(rng.integers(0, len(local_crews)))]
        ET.SubElement(rec, "DowntimeMinutes").text = str(int(rng.integers(25, 195)))
        ET.SubElement(rec, "PostCheckStatus").text = "ADJUSTED_PASS" if rng.random() < 0.08 else "PASS"

    ET.indent(root, space="  ")
    xml_path = tdir / "ground_station_antenna_maintenance_2025_2026.xml"
    ET.ElementTree(root).write(xml_path, encoding="utf-8", xml_declaration=True)

    print(
        f"pack.py built 12 data files in {tdir}: "
        f"swath={len(all_swath):,}, eval={len(eval_df):,}, shadow={len(all_shadow):,}, "
        f"l1b={len(l1b_rows):,}, ladder={len(ladder_rows):,}, panels={len(panel_df):,}"
    )
    return uni


if __name__ == "__main__":
    build_pack()
