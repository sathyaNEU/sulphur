#!/usr/bin/env python3
"""Data pack builder for ag_task14 v12 (Warta-Baltyk Sieci S.A., Poland, PLN).

Generates all 13 usable operational archives in target/ across 8 formats
(csv, json, jsonl, pdf, py, sqlite, tsv, xlsx) directly from core.py's frozen
process simulation (SEED = 141228), with container scrubbing via officepdf.py
and postprocess.py and distinct per-file in-fiction timestamps <= 2028-04-12.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import shutil
import sqlite3
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO = TASK_DIR.parent
WRITERS_DIR = REPO / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(WRITERS_DIR) not in sys.path:
    sys.path.insert(0, str(WRITERS_DIR))

import core  # noqa: E402
import etl_legacy  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Warta-Baltyk Sieci S.A."
AS_OF_DATE = "2028-04-12"
WARSAW_TZ = ZoneInfo("Europe/Warsaw")
UTC_TZ = dt.timezone.utc

BESS_SITES = [
    ("BESS-01", "Pomerania-Slupsk-BESS-1", "Pomerania", 2024),
    ("BESS-02", "Pomerania-Tczew-BESS-2", "Pomerania", 2025),
    ("BESS-03", "Wielkopolska-Poznan-BESS-3", "Wielkopolska", 2024),
    ("BESS-04", "Wielkopolska-Konin-BESS-4", "Wielkopolska", 2025),
    ("BESS-05", "Pomerania-Koszalin-BESS-5", "Pomerania", 2026),
]

COASTAL_HUB_NAMES = [
    "Baltic-Landing-Ustka",
    "Baltic-Landing-Leba",
    "Baltic-Landing-Wladyslawowo",
    "Baltic-Landing-Gdynia",
    "Baltic-Landing-Gdansk",
    "Baltic-Landing-Krynica",
]

REGION_PREFIXES = {
    0: ["Poznan-SW", "Leszno", "Koscian", "Grodzisk", "Nowy-Tomysl", "Wolsztyn"],
    1: ["Koszalin", "Slupsk", "Kolobrzeg", "Szczecinek", "Bytow", "Miastko"],
    2: ["Konin", "Kalisz", "Gniezno", "Wrzesnia", "Jarocin", "Turek"],
    3: ["Gdansk-N", "Gdynia-E", "Tczew", "Starogard", "Kwidzyn", "Chojnice"],
}

PARTICIPANT_ROSTER = [
    ("GEN-NORTH", "Baltyk-Thermal-Reserve-SA", "STRATEGIC_RESERVE", 5, 55.0, "CCGT-Reserve"),
    ("GEN-WEST", "Warta-Thermal-Reserve-SA", "STRATEGIC_RESERVE", 5, 55.0, "CCGT-Reserve"),
    ("GEN-RIV1", "Pomerania-Wind-Portfolio-Sp", "MARKET_PARTICIPANT", 8, 75.0, "Onshore-Offshore-Wind"),
    ("GEN-RIV2", "Wielkopolska-MidMerit-Gas-SA", "MARKET_PARTICIPANT", 8, 82.0, "Mid-Merit-Gas"),
    ("GEN-RIV3", "Notec-Industrial-CHP-Sp", "MARKET_PARTICIPANT", 8, 55.0, "Industrial-CHP"),
    ("GEN-RIV4", "Vistula-Flexible-Thermal-SA", "MARKET_PARTICIPANT", 8, 79.0, "Flexible-Thermal"),
    ("GEN-RIV5", "Oder-Peaking-OCGT-SA", "MARKET_PARTICIPANT", 8, 75.0, "Peaking-OCGT"),
]


def _euro_fmt(val: float, decimals: int = 6) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def _select_peak_market_dates() -> list[tuple[str, str]]:
    """Deterministically map 150 peak/shoulder market days across Calendar-2027."""
    start = dt.date(2027, 1, 1)
    weekdays = [
        start + dt.timedelta(days=k)
        for k in range(365)
        if (start + dt.timedelta(days=k)).weekday() < 5
    ]
    # Pick 150 evenly spaced weekday trading dates across all four quarters of 2027
    idx = np.linspace(0, len(weekdays) - 1, 150).round().astype(int)
    chosen = [weekdays[int(i)] for i in idx]
    return [(f"DAY-{k + 1:03d}", d.isoformat()) for k, d in enumerate(chosen)]


def _write_regional_calendar(target_dir: Path, peak_dates: list[tuple[str, str]]) -> None:
    peak_map = {d_iso: day_id for day_id, d_iso in peak_dates}
    start = dt.date(2027, 1, 1)
    out_path = target_dir / "regional_calendar_2027.csv"
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "calendar_date",
            "day_of_week",
            "warsaw_utc_offset_hours",
            "dst_shift_type",
            "is_peak_market_day",
            "day_id",
        ])
        for k in range(365):
            cur = start + dt.timedelta(days=k)
            iso = cur.isoformat()
            noon_local = dt.datetime(cur.year, cur.month, cur.day, 12, 0, tzinfo=WARSAW_TZ)
            offset_h = int(noon_local.utcoffset().total_seconds() // 3600)
            if iso == "2027-03-28":
                dst_flag = "SPRING_FORWARD"
            elif iso == "2027-10-31":
                dst_flag = "AUTUMN_FALLBACK"
            else:
                dst_flag = "NONE"
            day_id = peak_map.get(iso, "")
            w.writerow([iso, cur.weekday(), offset_h, dst_flag, 1 if day_id else 0, day_id])


def _write_topology_sqlite(target_dir: Path, d2: dict) -> None:
    db_path = target_dir / "grid_asset_topology_2027.sqlite"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA journal_mode = DELETE;")
        conn.execute("PRAGMA page_size = 4096;")
        cur = conn.cursor()

        cur.executescript(
            """
            CREATE TABLE bess_installations (
                bess_id TEXT PRIMARY KEY,
                site_name TEXT NOT NULL,
                voivodeship TEXT NOT NULL,
                emax_mwh REAL NOT NULL,
                pmax_mw REAL NOT NULL,
                eta_c REAL NOT NULL,
                eta_d REAL NOT NULL,
                soc_mid_frac REAL NOT NULL,
                commissioned_year INTEGER NOT NULL
            );
            CREATE TABLE substations_hv (
                substation_id TEXT PRIMARY KEY,
                node_idx INTEGER NOT NULL UNIQUE,
                station_name TEXT NOT NULL,
                region_code INTEGER NOT NULL,
                x_km REAL NOT NULL,
                y_km REAL NOT NULL,
                init_load_mw REAL NOT NULL,
                industrial_share REAL NOT NULL,
                voltage_kv INTEGER NOT NULL
            );
            CREATE TABLE base_lines_110kv (
                line_id TEXT PRIMARY KEY,
                from_substation TEXT NOT NULL,
                to_substation TEXT NOT NULL,
                reactance_ohm REAL NOT NULL,
                voltage_kv INTEGER NOT NULL,
                commissioned_year INTEGER NOT NULL,
                FOREIGN KEY (from_substation) REFERENCES substations_hv(substation_id),
                FOREIGN KEY (to_substation) REFERENCES substations_hv(substation_id)
            );
            CREATE TABLE coastal_landing_hubs (
                hub_id TEXT PRIMARY KEY,
                substation_id TEXT NOT NULL UNIQUE,
                hub_name TEXT NOT NULL,
                landing_capacity_mw REAL NOT NULL,
                FOREIGN KEY (substation_id) REFERENCES substations_hv(substation_id)
            );
            CREATE TABLE interconnection_queue_2024_2026 (
                corridor_id TEXT PRIMARY KEY,
                from_substation TEXT NOT NULL,
                to_substation TEXT NOT NULL,
                reactance_ohm REAL NOT NULL,
                voltage_kv INTEGER NOT NULL,
                lottery_cohort TEXT NOT NULL,
                lottery_status TEXT NOT NULL,
                FOREIGN KEY (from_substation) REFERENCES substations_hv(substation_id),
                FOREIGN KEY (to_substation) REFERENCES substations_hv(substation_id)
            );
            CREATE TABLE generating_units (
                participant_code TEXT PRIMARY KEY,
                operator_name TEXT NOT NULL,
                portfolio_class TEXT NOT NULL,
                n_offer_blocks INTEGER NOT NULL,
                nominal_block_mw REAL NOT NULL,
                technology_group TEXT NOT NULL
            );
            """
        )

        for idx, (bid, sname, voiv, cyear) in enumerate(BESS_SITES):
            cur.execute(
                "INSERT INTO bess_installations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    bid,
                    sname,
                    voiv,
                    float(core.BESS_EMAX[idx]),
                    float(core.BESS_PMAX[idx]),
                    float(core.BESS_ETA_C),
                    float(core.BESS_ETA_D),
                    float(core.BESS_SOC_MID_FRAC),
                    cyear,
                ),
            )

        coords = d2["coords"]
        region = d2["region"]
        init_load = d2["init_load_mw"]
        ind_share = d2["ind_share"]
        volt_220 = d2["volt_220"]

        reg_counts = {0: 0, 1: 0, 2: 0, 3: 0}
        for i in range(core.N_NODES):
            rc = int(region[i])
            reg_counts[rc] += 1
            prefixes = REGION_PREFIXES[rc]
            pref = prefixes[(reg_counts[rc] - 1) % len(prefixes)]
            st_name = f"ST-{pref}-{reg_counts[rc]:02d}"
            cur.execute(
                "INSERT INTO substations_hv VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    f"SUB-{i + 1:03d}",
                    i,
                    st_name,
                    rc,
                    round(float(coords[i, 0]), 6),
                    round(float(coords[i, 1]), 6),
                    round(float(init_load[i]), 8),
                    round(float(ind_share[i]), 8),
                    220 if float(volt_220[i]) > 0.5 else 110,
                ),
            )

        rng_yr = np.random.default_rng(core.SEED + 505)
        for idx, ((u, v), x_ohm) in enumerate(sorted(d2["base_edges"].items()), 1):
            cur.execute(
                "INSERT INTO base_lines_110kv VALUES (?, ?, ?, ?, ?, ?)",
                (
                    f"LINE-110-{idx:04d}",
                    f"SUB-{u + 1:03d}",
                    f"SUB-{v + 1:03d}",
                    round(float(x_ohm), 8),
                    110,
                    int(rng_yr.integers(1984, 2022)),
                ),
            )

        for idx, (cnode, cmw) in enumerate(zip(d2["coastal_nodes"], d2["coastal_mw"]), 1):
            cur.execute(
                "INSERT INTO coastal_landing_hubs VALUES (?, ?, ?, ?)",
                (
                    f"COAST-{idx:02d}",
                    f"SUB-{int(cnode) + 1:03d}",
                    COASTAL_HUB_NAMES[idx - 1],
                    float(cmw),
                ),
            )

        for k in range(core.N_CAND_LINES):
            u = int(d2["cand_u"][k])
            v = int(d2["cand_v"][k])
            x_ohm = float(d2["cand_x"][k])
            status = "APPROVED" if int(d2["g_sel"][k]) == 1 else "DEFERRED"
            cur.execute(
                "INSERT INTO interconnection_queue_2024_2026 VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    f"LINE-220-{k + 1:03d}",
                    f"SUB-{u + 1:03d}",
                    f"SUB-{v + 1:03d}",
                    round(x_ohm, 8),
                    220,
                    "WB-PERMIT-2024-2026",
                    status,
                ),
            )

        for row in PARTICIPANT_ROSTER:
            cur.execute("INSERT INTO generating_units VALUES (?, ?, ?, ?, ?, ?)", row)

        conn.commit()
        conn.execute("VACUUM;")
    finally:
        conn.close()


def _write_bess_dispatch_csv(target_dir: Path, d1: dict) -> dict:
    """Write 45,120-row messy BESS SCADA dispatch CSV (43,800 DISPATCH + 1,320 HEARTBEAT)."""
    epoch_start_utc = dt.datetime(2026, 12, 31, 23, 0, 0, tzinfo=UTC_TZ)
    out_path = target_dir / "bess_storage_dispatch_2027.csv"
    rng = np.random.default_rng(core.SEED + 606)

    p_obs = d1["p_obs"]
    uc = d1["uc"]
    ud = d1["ud"]
    soc = d1["soc"]

    # Pre-format all 8,760 Europe/Warsaw ISO timestamps with explicit +01:00 / +02:00 offsets
    local_ts_arr = [
        (epoch_start_utc + dt.timedelta(hours=h)).astimezone(WARSAW_TZ).isoformat()
        for h in range(core.BESS_HOURS)
    ]

    # Select 264 deterministic heartbeat hours per BESS (1,320 total)
    hb_hours_per_bess = [
        set(int(x) for x in np.linspace(12 + b * 3, core.BESS_HOURS - 25, 264).round().astype(int))
        for b in range(core.N_BESS)
    ]

    total_rows = 0
    kw_rows = 0
    hb_rows = 0

    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "bess_id",
            "local_timestamp_warsaw",
            "utc_hour_index",
            "record_kind",
            "unit_code",
            "day_ahead_price_pln_mwh",
            "charge_power_raw",
            "discharge_power_raw",
            "soc_mwh",
            "scada_block_id",
        ])
        for b in range(core.N_BESS):
            bid = BESS_SITES[b][0]
            hb_set = hb_hours_per_bess[b]
            for h in range(core.BESS_HOURS):
                ts_loc = local_ts_arr[h]
                blk_id = h // core.BESS_BLOCK_H + 1
                # BESS-02 and BESS-04 emit kW unit codes through Q1-Q3 (hours 0..5499)
                use_kw = (b in (1, 3)) and (h < 5500)
                if use_kw:
                    unit_code = "kW"
                    c_raw = float(uc[b, h]) * 1000.0
                    d_raw = float(ud[b, h]) * 1000.0
                    kw_rows += 1
                else:
                    unit_code = "MW"
                    c_raw = float(uc[b, h])
                    d_raw = float(ud[b, h])

                w.writerow([
                    bid,
                    ts_loc,
                    h,
                    "DISPATCH",
                    unit_code,
                    f"{float(p_obs[b, h]):.8f}",
                    f"{c_raw:.8f}",
                    f"{d_raw:.8f}",
                    f"{float(soc[b, h]):.8f}",
                    blk_id,
                ])
                total_rows += 1

                if h in hb_set:
                    stale_soc = max(0.0, min(float(core.BESS_EMAX[b]), float(soc[b, h]) + float(rng.normal(0.0, 0.35))))
                    w.writerow([
                        bid,
                        ts_loc,
                        h,
                        "HEARTBEAT",
                        unit_code,
                        f"{float(p_obs[b, h]):.8f}",
                        "0.00000000",
                        "0.00000000",
                        f"{stale_soc:.8f}",
                        blk_id,
                    ])
                    total_rows += 1
                    hb_rows += 1

    return {"total_rows": total_rows, "kw_rows": kw_rows, "heartbeat_rows": hb_rows}


def _write_nodal_settlements_jsonl(target_dir: Path, d2: dict) -> dict:
    """Write 4,680-line monthly nodal congestion settlement JSONL (4,320 FINAL + 360 PROVISIONAL_REVERSED)."""
    out_path = target_dir / "nodal_congestion_settlements_2027.jsonl"
    rng = np.random.default_rng(core.SEED + 707)
    delta_c = d2["delta_c"]

    # Realistic Polish seasonal congestion weights across 12 months
    base_weights = np.array([0.115, 0.105, 0.095, 0.072, 0.062, 0.058, 0.060, 0.064, 0.074, 0.088, 0.098, 0.109])
    total_lines = 0
    final_lines = 0
    rev_lines = 0

    with out_path.open("w", encoding="utf-8") as fh:
        for i in range(core.N_NODES):
            sid = f"SUB-{i + 1:03d}"
            w = base_weights * rng.uniform(0.86, 1.14, size=12)
            w = w / np.sum(w)
            legs = [round(float(delta_c[i] * w[m]), 8) for m in range(11)]
            legs.append(round(float(delta_c[i]) - sum(legs), 8))
            rev_month = int(rng.integers(2, 12))

            for m in range(1, 13):
                ym = f"2027-{m:02d}"
                rec = {
                    "substation_id": sid,
                    "billing_month": ym,
                    "settlement_status": "FINAL",
                    "settlement_doc_ref": f"SET-{ym.replace('-', '')}-{i + 1:03d}",
                    "congestion_delta_leg_pln_kw": legs[m - 1],
                    "currency": "PLN",
                }
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                total_lines += 1
                final_lines += 1

                if m == rev_month:
                    prov_amt = round(float(rng.uniform(22.0, 48.0)), 8)
                    rev_rec = {
                        "substation_id": sid,
                        "billing_month": ym,
                        "settlement_status": "PROVISIONAL_REVERSED",
                        "settlement_doc_ref": f"PRV-{ym.replace('-', '')}-{i + 1:03d}",
                        "congestion_delta_leg_pln_kw": prov_amt,
                        "currency": "PLN",
                    }
                    fh.write(json.dumps(rev_rec, separators=(",", ":")) + "\n")
                    total_lines += 1
                    rev_lines += 1

    return {"total_lines": total_lines, "final_lines": final_lines, "reversed_lines": rev_lines}


def _write_wholesale_market_files(target_dir: Path, d3: dict, peak_dates: list[tuple[str, str]]) -> dict:
    """Write hourly_market_clearing_2027.tsv, gas_carbon_indices_2027.json, and 62,400-row European bids CSV."""
    peak_hours = [8, 9, 10, 11, 16, 17, 18, 19]

    # 1. gas_carbon_indices_2027.json
    day_idx = d3["day_idx"]
    gas_h = d3["gas_h"]
    co2_h = d3["co2_h"]
    daily_indices = []
    for d_i, (day_id, trade_date) in enumerate(peak_dates):
        h0 = d_i * 8
        daily_indices.append({
            "day_id": day_id,
            "trade_date": trade_date,
            "ttf_gas_pln_mwh_th": round(float(gas_h[h0]), 8),
            "eu_ets_co2_pln_t": round(float(co2_h[h0]), 8),
        })
    gas_json = {
        "organization": ORG_NAME,
        "adequacy_zone": "Pomerania-Wielkopolska",
        "currency": "PLN",
        "calendar_year": 2027,
        "fy2028_forward_benchmark": {
            "ttf_gas_pln_mwh_th": float(core.GAS_FWD_2028),
            "eu_ets_co2_pln_t": float(core.CO2_FWD_2028),
            "rated_reserve_dispatch_factor": float(core.Q_REF_RESERVE),
        },
        "daily_spot_indices": daily_indices,
    }
    (target_dir / "gas_carbon_indices_2027.json").write_text(
        json.dumps(gas_json, indent=2) + "\n", encoding="utf-8"
    )

    # 2. hourly_market_clearing_2027.tsv
    clearing_path = target_dir / "hourly_market_clearing_2027.tsv"
    with clearing_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "market_hour_id",
            "day_id",
            "trade_date",
            "utc_timestamp",
            "system_load_mw",
            "clearing_price_pln_mwh",
            "baltic_wind_index",
            "strat_base_mw_north",
            "strat_base_mw_west",
        ])
        for t in range(core.N_MKT_HOURS):
            d_i = int(day_idx[t])
            day_id, trade_date = peak_dates[d_i]
            yr, mo, dy = map(int, trade_date.split("-"))
            loc_hr = peak_hours[t % 8]
            loc_dt = dt.datetime(yr, mo, dy, loc_hr, 0, tzinfo=WARSAW_TZ)
            utc_ts = loc_dt.astimezone(UTC_TZ).strftime("%Y-%m-%dT%H:%M:%SZ")
            w.writerow([
                f"MKT-2027-{t + 1:04d}",
                day_id,
                trade_date,
                utc_ts,
                f"{float(d3['system_load'][t]):.6f}",
                f"{float(d3['clearing_price'][t]):.6f}",
                f"{float(d3['wind_state'][t]):.8f}",
                f"{float(d3['strat_base_mw'][t, 0]):.8f}",
                f"{float(d3['strat_base_mw'][t, 1]):.8f}",
            ])

    # 3. wholesale_day_ahead_bids_2027.csv (60,000 active + 2,400 superseded rev=1 amendments = 62,400 rows)
    rng = np.random.default_rng(core.SEED + 808)
    ts_rng = np.random.default_rng(core.SEED + 809)
    bids_path = target_dir / "wholesale_day_ahead_bids_2027.csv"
    riv_u_grid = np.linspace(0.15, 0.95, 8)
    strat_u_grid = d3["q_rel_grid"]
    strat_codes = ["GEN-NORTH", "GEN-WEST"]
    rival_codes = ["GEN-RIV1", "GEN-RIV2", "GEN-RIV3", "GEN-RIV4", "GEN-RIV5"]

    # Deterministic 2,400 (hour, participant, block) tuples carrying a superseded rev=1 intraday offer
    all_keys = []
    for t in range(core.N_MKT_HOURS):
        for g_i in range(2):
            for k in range(5):
                all_keys.append((t, strat_codes[g_i], k + 1))
        for r_i in range(5):
            for k in range(8):
                all_keys.append((t, rival_codes[r_i], k + 1))
    rev_pick = set(int(x) for x in rng.choice(len(all_keys), size=2400, replace=False))
    rev_key_set = {all_keys[i] for i in rev_pick}

    total_rows = 0
    superseded_rows = 0

    with bids_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow([
            "market_hour_id",
            "participant_code",
            "block_no",
            "submission_rev",
            "submitted_at_utc",
            "block_utilization_frac",
            "offer_price_pln_mwh",
            "offer_mw",
        ])

        for t in range(core.N_MKT_HOURS):
            d_i = int(day_idx[t])
            _, trade_date = peak_dates[d_i]
            yr, mo, dy = map(int, trade_date.split("-"))
            prev_day = dt.date(yr, mo, dy) - dt.timedelta(days=1)
            mhid = f"MKT-2027-{t + 1:04d}"

            # Strategic participants (2 x 5 blocks)
            for g_i, pcode in enumerate(strat_codes):
                for k in range(5):
                    bno = k + 1
                    price = float(d3["strat_bids"][t, g_i, k])
                    mw = float(d3["strat_mw"][t, g_i, k])
                    ufrac = float(strat_u_grid[k])
                    has_rev = (t, pcode, bno) in rev_key_set

                    if has_rev:
                        p_old = max(25.0, price + float(rng.choice([-1.0, 1.0]) * rng.uniform(32.0, 68.0)))
                        mw_old = max(15.0, mw + float(rng.uniform(-10.0, 10.0)))
                        dt_r1 = dt.datetime(prev_day.year, prev_day.month, prev_day.day, 8, 5, 0, tzinfo=UTC_TZ) + dt.timedelta(
                            minutes=(t % 8) * 6 + g_i * 2, seconds=k * 11 + int(ts_rng.integers(0, 9))
                        )
                        ts_rev1 = dt_r1.strftime("%Y-%m-%dT%H:%M:%SZ")
                        w.writerow([
                            mhid, pcode, bno, 1, ts_rev1,
                            _euro_fmt(ufrac, 4), _euro_fmt(p_old, 8), _euro_fmt(mw_old, 8),
                        ])
                        total_rows += 1
                        superseded_rows += 1
                        dt_fin = dt.datetime(prev_day.year, prev_day.month, prev_day.day, 10, 5, 0, tzinfo=UTC_TZ) + dt.timedelta(
                            minutes=(t % 8) * 6 + g_i * 2, seconds=k * 13 + int(ts_rng.integers(0, 9))
                        )
                        ts_final = dt_fin.strftime("%Y-%m-%dT%H:%M:%SZ")
                        rev_final = 2
                    else:
                        dt_fin = dt.datetime(prev_day.year, prev_day.month, prev_day.day, 9, 2, 0, tzinfo=UTC_TZ) + dt.timedelta(
                            minutes=(t % 8) * 6 + g_i * 3, seconds=k * 9 + int(ts_rng.integers(0, 11))
                        )
                        ts_final = dt_fin.strftime("%Y-%m-%dT%H:%M:%SZ")
                        rev_final = 1

                    w.writerow([
                        mhid, pcode, bno, rev_final, ts_final,
                        _euro_fmt(ufrac, 4), _euro_fmt(price, 8), _euro_fmt(mw, 8),
                    ])
                    total_rows += 1

            # Rival participants (5 x 8 blocks)
            for r_i, pcode in enumerate(rival_codes):
                for k in range(8):
                    bno = k + 1
                    col_idx = r_i * 8 + k
                    price = float(d3["riv_prices"][t, col_idx])
                    mw = float(d3["riv_mw"][t, col_idx])
                    ufrac = float(riv_u_grid[k])
                    has_rev = (t, pcode, bno) in rev_key_set

                    if has_rev:
                        p_old = max(15.0, price + float(rng.choice([-1.0, 1.0]) * rng.uniform(28.0, 62.0)))
                        mw_old = max(12.0, mw + float(rng.uniform(-12.0, 12.0)))
                        dt_r1 = dt.datetime(prev_day.year, prev_day.month, prev_day.day, 8, 4, 0, tzinfo=UTC_TZ) + dt.timedelta(
                            minutes=(t % 8) * 6 + r_i, seconds=k * 7 + int(ts_rng.integers(0, 7))
                        )
                        ts_rev1 = dt_r1.strftime("%Y-%m-%dT%H:%M:%SZ")
                        w.writerow([
                            mhid, pcode, bno, 1, ts_rev1,
                            _euro_fmt(ufrac, 4), _euro_fmt(p_old, 8), _euro_fmt(mw_old, 8),
                        ])
                        total_rows += 1
                        superseded_rows += 1
                        dt_fin = dt.datetime(prev_day.year, prev_day.month, prev_day.day, 10, 4, 0, tzinfo=UTC_TZ) + dt.timedelta(
                            minutes=(t % 8) * 6 + r_i, seconds=k * 7 + int(ts_rng.integers(0, 9))
                        )
                        ts_final = dt_fin.strftime("%Y-%m-%dT%H:%M:%SZ")
                        rev_final = 2
                    else:
                        dt_fin = dt.datetime(prev_day.year, prev_day.month, prev_day.day, 9, 1, 0, tzinfo=UTC_TZ) + dt.timedelta(
                            minutes=(t % 8) * 6 + r_i, seconds=k * 7 + int(ts_rng.integers(0, 10))
                        )
                        ts_final = dt_fin.strftime("%Y-%m-%dT%H:%M:%SZ")
                        rev_final = 1

                    w.writerow([
                        mhid, pcode, bno, rev_final, ts_final,
                        _euro_fmt(ufrac, 4), _euro_fmt(price, 8), _euro_fmt(mw, 8),
                    ])
                    total_rows += 1

    return {"total_rows": total_rows, "superseded_rows": superseded_rows, "active_rows": total_rows - superseded_rows}


def _style_header(ws, n_cols: int) -> None:
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"


def _write_capacity_plan_xlsx(target_dir: Path, d2: dict) -> Path:
    """Write wb_fy2028_capacity_plan.xlsx (4 domain tabs, scrubbed via postprocess.py)."""
    out_path = target_dir / "wb_fy2028_capacity_plan.xlsx"
    wb = openpyxl.Workbook()

    # Tab 1: BESS_Storage_Specs
    ws1 = wb.active
    ws1.title = "BESS_Storage_Specs"
    ws1.append([
        "bess_id", "site_name", "voivodeship", "emax_mwh", "pmax_mw",
        "eta_c", "eta_d", "soc_mid_frac", "block_hours", "rated_crate_fy2028",
    ])
    for idx, (bid, sname, voiv, _) in enumerate(BESS_SITES):
        ws1.append([
            bid, sname, voiv,
            float(core.BESS_EMAX[idx]), float(core.BESS_PMAX[idx]),
            float(core.BESS_ETA_C), float(core.BESS_ETA_D),
            float(core.BESS_SOC_MID_FRAC), int(core.BESS_BLOCK_H), float(core.RATED_CRATE),
        ])
    _style_header(ws1, 10)
    for col, w in zip("ABCDEFGHIJ", [12, 28, 16, 12, 12, 10, 10, 14, 13, 18]):
        ws1.column_dimensions[col].width = w

    # Tab 2: FY2028_Grid_Access_Plan
    ws2 = wb.create_sheet("FY2028_Grid_Access_Plan")
    ws2.append(["substation_id", "region_code", "init_load_mw", "dz_2028_planned_increment", "unit_notes"])
    for i in range(core.N_NODES):
        ws2.append([
            f"SUB-{i + 1:03d}",
            int(d2["region"][i]),
            round(float(d2["init_load_mw"][i]), 6),
            round(float(d2["dz_2028"][i]), 8),
            "FY2028/29 planned clean-corridor access increment",
        ])
    # Statutory parameter rows (prefixed PARAM: for clean machine lookup)
    ws2.append(["PARAM:D0_OHM", "", "", float(core.D0_OHM), "Reference reactance scale (ohm)"])
    ws2.append(["PARAM:PEAKER_AVOIDED_PLN_KW_YR", "", "", float(core.PEAKER_AVOIDED_PLN_KW_YR), "Avoided peaking-unit fixed annuity (PLN/kW-yr)"])
    ws2.append(["PARAM:LOTTERY_CANDIDATE_COUNT", "", "", int(core.N_CAND_LINES), "2024-2026 permitting cohort candidate 220 kV corridors"])
    ws2.append(["PARAM:LOTTERY_APPROVED_COUNT", "", "", int(core.N_SEL_LINES), "Uniformly selected 220 kV corridors in 2024-2026 lottery"])
    ws2.append(["PARAM:DZ_2028_AGGREGATE_SUM", "", "", float(core.DZ_SUM_NORM), "Aggregate FY2028/29 planned grid access increment"])
    _style_header(ws2, 5)
    for col, w in zip("ABCDE", [32, 14, 15, 26, 48]):
        ws2.column_dimensions[col].width = w

    # Tab 3: FY2028_Thermal_Forwards
    ws3 = wb.create_sheet("FY2028_Thermal_Forwards")
    ws3.append(["parameter_key", "parameter_value", "unit", "scope_description"])
    ws3.append(["ttf_gas_pln_mwh_th", float(core.GAS_FWD_2028), "PLN/MWh_th", "FY2028/29 forward TTF natural gas benchmark"])
    ws3.append(["eu_ets_co2_pln_t", float(core.CO2_FWD_2028), "PLN/tCO2", "FY2028/29 forward EU-ETS carbon allowance benchmark"])
    ws3.append(["rated_reserve_dispatch_factor", float(core.Q_REF_RESERVE), "fraction", "Statutory FY2028/29 rated thermal reserve dispatch factor Q_REF"])
    ws3.append(["strategic_block_mw", 55.0, "MW", "Nominal step width per strategic reserve offer block"])
    ws3.append(["strategic_operator_1", "GEN-NORTH", "code", "Designated strategic thermal reserve portfolio (North)"])
    ws3.append(["strategic_operator_2", "GEN-WEST", "code", "Designated strategic thermal reserve portfolio (West)"])
    ws3.append(["block_utilization_step_1", 0.35, "fraction", "Strategic supply block 1 relative utilization"])
    ws3.append(["block_utilization_step_2", 0.50, "fraction", "Strategic supply block 2 relative utilization"])
    ws3.append(["block_utilization_step_3", 0.65, "fraction", "Strategic supply block 3 relative utilization"])
    ws3.append(["block_utilization_step_4", 0.75, "fraction", "Strategic supply block 4 relative utilization (Q_REF)"])
    ws3.append(["block_utilization_step_5", 0.90, "fraction", "Strategic supply block 5 relative utilization"])
    _style_header(ws3, 4)
    for col, w in zip("ABCD", [32, 18, 16, 52]):
        ws3.column_dimensions[col].width = w

    # Tab 4: Statutory_Gate_Bands
    ws4 = wb.create_sheet("Statutory_Gate_Bands")
    ws4.append(["gate_code", "metric_unit", "tier_index", "tier_label", "lower_inclusive", "upper_exclusive", "dial_contribution_rule"])
    ws4.append(["GATE_A_BESS_WEAR", "PLN/MWh", 0, "TIER_1_LOW_WEAR", 0.0, 145.0, "55 * s_A"])
    ws4.append(["GATE_A_BESS_WEAR", "PLN/MWh", 1, "TIER_2_MODERATE_WEAR", 145.0, 215.0, "55 * s_A"])
    ws4.append(["GATE_A_BESS_WEAR", "PLN/MWh", 2, "TIER_3_HIGH_WEAR", 215.0, 99999.0, "55 * s_A"])
    ws4.append(["GATE_B_GRID_CREDIT", "MW", 0, "TIER_1_LOW_CREDIT", 0.0, 110.0, "45 * (2 - s_B)"])
    ws4.append(["GATE_B_GRID_CREDIT", "MW", 1, "TIER_2_MODERATE_CREDIT", 110.0, 190.0, "45 * (2 - s_B)"])
    ws4.append(["GATE_B_GRID_CREDIT", "MW", 2, "TIER_3_HIGH_CREDIT", 190.0, 99999.0, "45 * (2 - s_B)"])
    ws4.append(["GATE_C_RESERVE_STRIKE", "PLN/MWh", 0, "TIER_1_LOW_STRIKE", 0.0, 295.0, "20 * (s_C ^ 2)"])
    ws4.append(["GATE_C_RESERVE_STRIKE", "PLN/MWh", 1, "TIER_2_STANDARD_STRIKE", 295.0, 375.0, "20 * (s_C ^ 2)"])
    ws4.append(["GATE_C_RESERVE_STRIKE", "PLN/MWh", 2, "TIER_3_HIGH_STRIKE", 375.0, 99999.0, "20 * (s_C ^ 2)"])
    ws4.append(["ESCALATION_DIAL", "MW", "", "DIAL_<MW>MW", 100.0, 380.0, "DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*(s_C^2)"])
    _style_header(ws4, 7)
    for col, w in zip("ABCDEFG", [24, 14, 12, 26, 16, 16, 52]):
        ws4.column_dimensions[col].width = w

    wb.save(str(out_path))
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Fryderyk Aleksa",
        last_by="Nicole Wojtasiewicz",
        created="2028-03-28T10:12:00Z",
        modified="2028-04-09T14:22:00Z",
        title="Warta-Baltyk FY2028/29 Capacity Adequacy Plan and Statutory Bands",
        excel=True,
        company=ORG_NAME,
    )
    return out_path


def _write_standard_pdf(target_dir: Path) -> Path:
    """Write standard_wb_cap_2028.pdf via LibreOffice Writer (officepdf.py).

    States pure operational WHAT definitions, conformation specifications,
    statutory band cutoffs, and the escalation dial equation. Carries zero
    estimation method names, hints, or golden values.
    """
    out_path = target_dir / "standard_wb_cap_2028.pdf"
    h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=13, leading=16, spaceBefore=4, spaceAfter=6, textColor=colors.HexColor("#1B365D"))
    h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    h3 = ParagraphStyle("H3", fontName="Helvetica-Bold", fontSize=9.5, leading=12, spaceBefore=6, spaceAfter=3, textColor=colors.HexColor("#2B4C7E"))
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.0, leading=12.5, spaceBefore=0, spaceAfter=5)
    meta = ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.5, leading=11, spaceBefore=0, spaceAfter=6, textColor=colors.HexColor("#444444"))
    tcell = ParagraphStyle("TCell", fontName="Helvetica", fontSize=6.8, leading=9.0)
    thdr = ParagraphStyle("THdr", fontName="Helvetica-Bold", fontSize=6.8, leading=9.0)

    story = [
        Paragraph("WARTA-BALTYK SIECI S.A.", h1),
        Paragraph("<b>Standard WB-CAP-2028: FY2028/29 Generation Capacity Adequacy Multi-Gate Profile and Firm Reserve Escalation Schedule</b>", h2),
        Paragraph(
            "Document Ref: WB-CAP-2028-REV1 | Effective Issue Date: 2028-04-12 | Adequacy Zone: Pomerania and Wielkopolska (50 Hz, PLN, Europe/Warsaw)<br/>"
            "Issuing Authority: Natasza Jop, Head of System Adequacy and Reserve Planning | Technical Review: Tobiasz Syroka, Fryderyk Aleksa",
            meta,
        ),

        Paragraph("Section 1. Filing Window, Statutory Asset Scope, and Operational Feed Conformation", h2),
        Paragraph("1.1 Adequacy Window and Scope", h3),
        Paragraph(
            "This standard governs the FY2028/29 Generation Capacity Adequacy filing (delivery year July 2028 through June 2029) "
            "for the Pomerania-Wielkopolska Adequacy Zone. All certified adequacy parameters derive from closed Calendar-2027 "
            "operational archives (2027-01-01 through 2027-12-31) together with the forward capacity schedules filed in "
            "wb_fy2028_capacity_plan.xlsx. The statutory adequacy profile covers three operational asset groups: "
            "(a) the five utility-scale 4-hour battery energy storage installations (BESS-01 through BESS-05); "
            "(b) the 360 regional 110/220 kV high-voltage substations, base 110 kV transmission lines, six Baltic coastal offshore "
            "wind landing hubs, and the 2024-2026 permitting cohort of 72 candidate 220 kV trunk corridors; and "
            "(c) the two designated strategic thermal reserve operators (GEN-NORTH and GEN-WEST) participating in the regional "
            "day-ahead wholesale electricity market alongside five non-strategic operators (GEN-RIV1 through GEN-RIV5). "
            "Archives originating from external Polish energy facilities outside these three asset groups are outside the "
            "Pomerania-Wielkopolska adequacy filing scope.",
            body,
        ),
        Paragraph("1.2 Operational Feed Conformation Rules", h3),
        Paragraph(
            "Production feed conformation is governed by warta_baltyk_capacity_conformation_etl.py (v2.3.0). Conformed staging "
            "records obey three operational conventions: "
            "(1) BESS SCADA dispatch telemetry carries Europe/Warsaw local wall-clock timestamps with explicit CET (+01:00) and "
            "CEST (+02:00) offsets across the 2027-03-28 and 2027-10-31 daylight saving transitions; active operational dispatch "
            "frames (tagged DISPATCH) are retained while telemetry keep-alive frames (tagged HEARTBEAT) are excluded; power "
            "telemetry reported in kilowatts (kW) rather than megawatts (MW) converts to megawatts upon division by 1,000.0, "
            "producing 8,760 conformed UTC hourly intervals per installation across the full calendar year. "
            "(2) Monthly nodal congestion settlement ledgers report closed monthly legs (status FINAL) alongside superseded "
            "mid-year reversals (status PROVISIONAL_REVERSED); each substation's closed 2024-to-2027 annual congestion cost "
            "change delta_c (PLN/kW-yr) equals the sum of its twelve FINAL monthly legs across all 360 regional substations. "
            "(3) Day-ahead wholesale supply offers use European semicolon delimiters and comma decimal separators; intraday "
            "offer amendments carry incrementing revision indices, and the active market bid stack retains only the highest "
            "revision per hourly trading interval, registered market operator, and offer tranche across the scheduled peak and "
            "shoulder trading calendar.",
            body,
        ),

        Paragraph("Section 2. Definitions of the Three Statutory Adequacy Gates", h2),
        Paragraph("2.1 Gate A: BESS Cycling-Wear Rate (GATE_A_BESS_WEAR)", h3),
        Paragraph(
            "Gate A certifies the marginal electrochemical cycling-degradation cost MC80 (PLN/MWh) of Warta-Baltyk's utility-scale "
            "4-hour battery storage fleet evaluated at the statutory FY2028/29 rated reserve discharge duty of 0.80 C "
            "(u_d / P_max = 0.80) and mid-band state of charge (SoC = 0.50 * E_max), together with the incremental marginal cycling-wear "
            "slope c2 with respect to discharge C-rate (PLN/MWh per C-rate unit). Each installation b in BESS-01..05 has nameplate "
            "energy capacity E_max (40, 50, 60, 48, 56 MWh), rated power P_max = E_max / 4.0 MW, charge efficiency eta_c = 0.94, "
            "and discharge efficiency eta_d = 0.94, obeying hourly energy conservation SoC(b,t) = SoC(b,t-1) + eta_c * u_c(b,t) - u_d(b,t) / eta_d "
            "with 0 <= u_c, u_d <= P_max and 0 <= SoC <= E_max across 72-hour energy-neutral scheduling blocks returning to 0.50 * E_max. "
            "During Calendar-2027, site controllers dispatched charge and discharge schedules economically against local day-ahead wholesale "
            "electricity prices subject to physical power and state-of-charge limits and underlying cycling and state-of-charge "
            "degradation costs. Reported figures for Gate A are MC80 (PLN/MWh) and c2 (PLN/MWh).",
            body,
        ),
        Paragraph("2.2 Gate B: FY2028/29 Grid-Access Peaking-Capacity Offset (GATE_B_GRID_CREDIT)", h3),
        Paragraph(
            "Gate B certifies the FY2028/29 peaking-capacity offset G_offset (MW) credited to planned high-voltage transmission corridor "
            "additions, together with the underlying causal nodal congestion relief magnitude |beta_grid| (PLN/kW-yr per clean-corridor "
            "access unit). For any grid configuration G(g) consisting of the base 110 kV transmission network plus active 220 kV "
            "corridor set g, each substation i's Baltic Clean-Corridor Access Index is defined as "
            "Z_i(g) = sum over coastal hubs c of M_c / (1 + (d_{G(g)}(i, c) / D0)^2), where d_{G(g)}(i, c) is the shortest electrical-reactance "
            "path (in ohms) on the undirected reactance graph from substation i to coastal landing hub c, M_c is hub c's landing capacity (MW) "
            "for each registered Baltic coastal landing hub, and D0 = 40.0 ohm is the statutory reactance scale. Realized 2024-to-2027 corridor "
            "access gain is Delta Z_i = Z_i(g_obs) - Z_i(0), where g_obs denotes the 2024-2026 permitting cohort outcome recorded in "
            "the 2024-2026 transmission permitting registry: out of 72 technically qualified candidate 220 kV trunk corridors, statutory permitting "
            "selected exactly 18 corridors uniformly at random without replacement (status APPROVED) and deferred the remaining 54 corridors "
            "(status DEFERRED). Parameter beta_grid measures the causal change in closed 2024-to-2027 annual nodal congestion cost delta_c (PLN/kW-yr) "
            "per unit of clean-corridor access gain Delta Z_i holding underlying regional electrification and substation growth fixed. "
            "The FY2028/29 Grid-Access Peaking-Capacity Offset converts |beta_grid| into firm peaking MW via "
            "G_offset = |beta_grid| * (sum_{i=1..360} dz_{2028,i}) / C_peaker, where dz_{2028,i} are the substation-level FY2028/29 planned "
            "access increments filed in wb_fy2028_capacity_plan.xlsx (summing to 15,634.0 access units) and C_peaker = 180.0 PLN/kW-yr is the "
            "avoided peaking-unit fixed annuity.",
            body,
        ),
        Paragraph("2.3 Gate C: Strategic Thermal Reserve Avoidable Cost (GATE_C_RESERVE_STRIKE)", h3),
        Paragraph(
            "Gate C certifies the FY2028/29 physical short-run avoidable marginal generation cost c_res (PLN/MWh) of the designated "
            "strategic thermal reserve portfolio (GEN-NORTH and GEN-WEST combined) evaluated at the filed FY2028/29 forward benchmark "
            "(TTF natural gas = 108.0 PLN/MWh_th, EU-ETS carbon = 240.0 PLN/tCO2, rated reserve utilization factor Q_REF = 0.75), "
            "together with the portfolio's physical incremental heat rate HR_phys (MWh_th/MWh_el). In the regional day-ahead wholesale "
            "electricity market (across all peak and shoulder trading hours of the 150-day active settlement calendar), all seven "
            "registered operators submit hourly non-decreasing multi-step price-quantity supply offers; all cleared generation settles "
            "at a single hourly uniform marginal clearing price reported in the market clearing ledger. Both designated strategic "
            "operators also carry metered inframarginal baseload generation settled at the same hourly uniform clearing price. "
            "Daily TTF natural gas and EU-ETS carbon spot indices are recorded in the regional fuel and carbon price archive.",
            body,
        ),

        Paragraph("Section 3. Statutory Gate Bands, Escalation Dial Formula, and Filing Package", h2),
        Paragraph("3.1 Gate Tier Classification and Firm Reserve Escalation Dial", h3),
        Paragraph(
            "Each adequacy gate is classified independently into an ordered tier index s in {0, 1, 2} using half-open [lower, upper) "
            "intervals with zero cross-gate netting. Full IEEE-754 floating-point precision is retained through estimation and "
            "classification, with display rounding applied only on reporting.",
            body,
        ),
        KeepTogether([
            Table(
                [
                    [Paragraph("Adequacy Gate", thdr), Paragraph("Metric", thdr), Paragraph("Tier 1 (s = 0)", thdr), Paragraph("Tier 2 (s = 1)", thdr), Paragraph("Tier 3 (s = 2)", thdr)],
                    [Paragraph("GATE_A_BESS_WEAR", tcell), Paragraph("MC80 (PLN/MWh)", tcell), Paragraph("< 145.0<br/>TIER_1_LOW_WEAR", tcell), Paragraph("145.0 to < 215.0<br/>TIER_2_MODERATE_WEAR", tcell), Paragraph(">= 215.0<br/>TIER_3_HIGH_WEAR", tcell)],
                    [Paragraph("GATE_B_GRID_CREDIT", tcell), Paragraph("G_offset (MW)", tcell), Paragraph("< 110.0<br/>TIER_1_LOW_CREDIT", tcell), Paragraph("110.0 to < 190.0<br/>TIER_2_MODERATE_CREDIT", tcell), Paragraph(">= 190.0<br/>TIER_3_HIGH_CREDIT", tcell)],
                    [Paragraph("GATE_C_RESERVE_STRIKE", tcell), Paragraph("c_res (PLN/MWh)", tcell), Paragraph("< 295.0<br/>TIER_1_LOW_STRIKE", tcell), Paragraph("295.0 to < 375.0<br/>TIER_2_STANDARD_STRIKE", tcell), Paragraph(">= 375.0<br/>TIER_3_HIGH_STRIKE", tcell)],
                ],
                colWidths=[116, 62, 102, 118, 100],
            ),
        ]),
        Paragraph(
            "From the ordered three-gate tier vector (s_A, s_B, s_C), the statutory FY2028/29 Firm Reserve Escalation Dial (in MW) "
            "is defined by the statutory schedule:<br/>"
            "<b>DIAL_MW = 100 + 55 * s_A + 45 * (2 - s_B) + 20 * (s_C ^ 2)</b><br/>"
            "The filing code is formatted as DIAL_&lt;DIAL_MW&gt;MW, spanning DIAL_100MW (at s_A=0, s_B=2, s_C=0) through "
            "DIAL_380MW (at s_A=2, s_B=0, s_C=2).",
            body,
        ),
        Paragraph("3.2 Required Adequacy Filing Package", h3),
        Paragraph(
            "The certified FY2028/29 submission to the Pomerania-Wielkopolska Adequacy Portal comprises three deliverables: "
            "(1) an upgraded Python pipeline conforming all Calendar-2027 operational feeds and recomputing each adequacy gate's "
            "estimates, tier classifications, and escalation dial; "
            "(2) a JSON regulatory filing payload reporting the conformation seal, control totals, each gate's underlying estimates "
            "and certified tier label, and the statutory escalation dial code; and "
            "(3) an engineering audit Excel workbook containing formula-linked gate tier classifications, the escalation dial calculation, "
            "feed conformation totals, and supporting estimation schedules for all three adequacy gates.",
            body,
        ),
        Spacer(1, 10),
        Paragraph(
            "<b>Authorized Sign-off:</b> Natasza Jop, Head of System Adequacy and Reserve Planning, Warta-Baltyk Sieci S.A., Gdansk, 2028-04-12.",
            body,
        ),
    ]

    issue_dt = dt.datetime(2028, 4, 12, 9, 15, 0, tzinfo=WARSAW_TZ)
    officepdf.build(
        str(out_path),
        story,
        title="Standard WB-CAP-2028: FY2028/29 Generation Capacity Adequacy Profile",
        author="Natasza Jop",
        subject="FY2028/29 Generation Capacity Adequacy Multi-Gate Standard",
        footer="Warta-Baltyk Sieci S.A. | Standard WB-CAP-2028 | Effective 2028-04-12",
        created=issue_dt,
        modified=issue_dt,
        page_of=True,
    )
    return out_path


def _write_distractors(target_dir: Path) -> None:
    """Write three authentic unlabelled Polish energy sector archives outside the adequacy scope."""
    rng = np.random.default_rng(core.SEED + 917)
    start = dt.date(2027, 1, 1)

    # 1. silesia_mine_methane_chp_2027.tsv (Upper Silesia coal-mine methane cogeneration)
    p1 = target_dir / "silesia_mine_methane_chp_2027.tsv"
    with p1.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["date_utc", "plant_code", "mine_basin", "ch4_capture_nm3", "electric_output_mwh", "district_heat_gj"])
        plants = [("SL-CH4-01", "Katowice-East"), ("SL-CH4-02", "Rybnik-South"), ("SL-CH4-03", "Gliwice-West")]
        for k in range(365):
            d_iso = (start + dt.timedelta(days=k)).isoformat()
            seas = 1.0 + 0.22 * math.cos(2.0 * math.pi * (k - 15) / 365.0)
            for pc, basin in plants:
                ch4 = float(rng.normal(42000.0 * seas, 2800.0))
                elec = ch4 * 0.0036 * float(rng.uniform(0.95, 1.04))
                heat = ch4 * 0.0155 * float(rng.uniform(0.92, 1.08))
                w.writerow([d_iso, pc, basin, f"{ch4:.1f}", f"{elec:.2f}", f"{heat:.1f}"])

    # 2. carpathian_pumped_hydro_inflow_2027.xlsx (Southern Carpathian hydrological inflow)
    p2 = target_dir / "carpathian_pumped_hydro_inflow_2027.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Carpathian_Weekly_Inflow"
    ws.append(["iso_week", "basin_station", "natural_inflow_m3s", "upper_reservoir_pct", "spillway_release_m3s"])
    stations = ["Solina-Upper", "Porabka-Zar", "Czorsztyn-Niedzica"]
    for wk in range(1, 53):
        melt = 1.0 + 0.55 * math.exp(-0.5 * ((wk - 16) / 4.5) ** 2)
        for st in stations:
            inflow = max(2.5, float(rng.normal(18.5 * melt, 3.8)))
            res_pct = max(32.0, min(96.0, float(rng.normal(68.0 + 8.0 * (melt - 1.0), 6.5))))
            spill = max(0.0, inflow - 26.0) * float(rng.uniform(0.4, 0.9))
            ws.append([f"2027-W{wk:02d}", st, round(inflow, 2), round(res_pct, 1), round(spill, 2)])
    _style_header(ws, 5)
    for col, wd in zip("ABCDE", [12, 22, 20, 20, 22]):
        ws.column_dimensions[col].width = wd
    wb.save(str(p2))
    postprocess.normalize_ooxml(
        str(p2),
        creator="Marika Fiedoruk",
        last_by="Albert Malon",
        created="2028-03-14T09:05:00Z",
        modified="2028-03-22T11:47:00Z",
        title="Carpathian Pumped-Hydro Weekly Reservoir Inflow Log 2027",
        excel=True,
        company=ORG_NAME,
    )

    # 3. gdansk_lng_regasification_sendout_2027.csv (Coastal LNG terminal sendout)
    p3 = target_dir / "gdansk_lng_regasification_sendout_2027.csv"
    with p3.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["gas_day", "berth_code", "regas_sendout_gwh", "boiloff_recovery_mwh", "tank_inventory_pct"])
        inv = 74.3
        next_cargo = 14
        for k in range(365):
            d_iso = (start + dt.timedelta(days=k)).isoformat()
            winter = 1.0 + 0.28 * math.cos(2.0 * math.pi * (k - 10) / 365.0)
            sendout = max(45.0, float(rng.normal(148.0 * winter, 14.0)))
            boil = max(12.0, float(rng.normal(28.0, 3.2)))
            drawdown = float(rng.uniform(1.0, 1.9)) * (0.85 + 0.15 * winter)
            inv = inv - drawdown
            if k == next_cargo:
                inv = min(float(rng.uniform(86.0, 93.2)), inv + float(rng.uniform(21.0, 31.0)))
                next_cargo = k + int(rng.integers(14, 24))
            inv = max(23.5, inv)
            w.writerow([d_iso, "FSRU-GDANSK-B1", f"{sendout:.2f}", f"{boil:.2f}", f"{inv:.1f}"])


def build_pack(target_dir: Path, seed: int = core.SEED) -> dict:
    """Cut all 13 target/ files cleanly with distinct timestamps <= 2028-04-12."""
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    d1 = core._generate_step1(seed)
    d2 = core._generate_step2(seed)
    d3 = core._generate_step3(seed)
    peak_dates = _select_peak_market_dates()

    _write_regional_calendar(target_dir, peak_dates)
    _write_topology_sqlite(target_dir, d2)
    bess_meta = _write_bess_dispatch_csv(target_dir, d1)
    nodal_meta = _write_nodal_settlements_jsonl(target_dir, d2)
    bids_meta = _write_wholesale_market_files(target_dir, d3, peak_dates)
    _write_capacity_plan_xlsx(target_dir, d2)
    _write_standard_pdf(target_dir)
    etl_lines = etl_legacy.write_legacy_etl(target_dir / "warta_baltyk_capacity_conformation_etl.py")
    _write_distractors(target_dir)

    # Set distinct in-fiction modification times <= 2028-04-12 (containers keep their own embedded save times)
    fallback_mtimes = {
        "silesia_mine_methane_chp_2027.tsv": dt.datetime(2028, 3, 19, 14, 33, 28, tzinfo=UTC_TZ),
        "gdansk_lng_regasification_sendout_2027.csv": dt.datetime(2028, 3, 26, 17, 12, 51, tzinfo=UTC_TZ),
        "regional_calendar_2027.csv": dt.datetime(2028, 4, 1, 7, 45, 10, tzinfo=UTC_TZ),
        "grid_asset_topology_2027.sqlite": dt.datetime(2028, 4, 2, 11, 18, 45, tzinfo=UTC_TZ),
        "gas_carbon_indices_2027.json": dt.datetime(2028, 4, 3, 15, 9, 33, tzinfo=UTC_TZ),
        "nodal_congestion_settlements_2027.jsonl": dt.datetime(2028, 4, 4, 8, 52, 19, tzinfo=UTC_TZ),
        "hourly_market_clearing_2027.tsv": dt.datetime(2028, 4, 5, 13, 27, 4, tzinfo=UTC_TZ),
        "warta_baltyk_capacity_conformation_etl.py": dt.datetime(2028, 4, 6, 16, 40, 12, tzinfo=UTC_TZ),
        "bess_storage_dispatch_2027.csv": dt.datetime(2028, 4, 7, 10, 14, 37, tzinfo=UTC_TZ),
        "wholesale_day_ahead_bids_2027.csv": dt.datetime(2028, 4, 8, 12, 5, 44, tzinfo=UTC_TZ),
    }
    postprocess.own_mtimes(str(target_dir), fallback_mtimes)

    return {
        "files_count": len(list(target_dir.iterdir())),
        "bess": bess_meta,
        "nodal": nodal_meta,
        "bids": bids_meta,
        "etl_lines": etl_lines,
        "base_lines_count": len(d2["base_edges"]),
    }


if __name__ == "__main__":
    meta = build_pack(TASK_DIR / "target")
    print(json.dumps(meta, indent=2))
