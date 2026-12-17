#!/usr/bin/env python3
"""
ag_task14 v10 -- Input Pack Generator
IberRed Grid Storage and Balancing S.A. (Meseta Norte Balancing Hub, Spain / MIBEL / REE)
As-of: 2028-03-15 | Seed: 149028 | Currency: EUR | Timezone: Europe/Madrid

Generates all 14 files in target/ across 7 formats (PDF, XLSX, Python, JSONL, JSON, CSV, SQLite),
applies distinct per-file save timestamps inside the fiction calendar, writes metadata.json,
and packages target.zip byte-deterministically via postprocess.zip_folder(..., zone="Europe/Madrid").
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import sqlite3
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import core  # noqa: E402
import etl_template  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "IberRed Grid Storage and Balancing S.A."
HUB_CODE = "ES_MESETA_NORTE"
WATERMARK_SEAL = "SEAL-IBERRED-MESETA-2028-03-10"
AS_OF_DATE = "2028-03-15"
UTC_TZ = dt.timezone.utc
MADRID_TZ = ZoneInfo("Europe/Madrid")

# Fresh Spanish people (guard.py names --geo Spain --n 8 --seed 147028, ASCII-normalized)
PEOPLE = {
    "risk_director": "Tania Bauza",
    "etl_lead": "Magdalena Jover",
    "structuring_lead": "Florinda Ortiz",
    "regulatory_lead": "Encarnacion Palacio",
    "field_eng_1": "Conrado Salmeron",
    "field_eng_2": "Olga Manzano",
    "field_eng_3": "Miriam Nicolas",
    "field_eng_4": "Filomena Ortega",
}

PROVINCES = ("Burgos", "Palencia", "Valladolid", "Leon", "Zamora", "Segovia", "Soria", "Avila")
CORRIDORS = (
    ("MESETA_NORTE_400KV", "Burgos-Palencia 400 kV Wind Corridor", 400),
    ("DUERO_EOLO_220KV", "Duero Valley 220 kV Collector Trunk", 220),
    ("TIERRA_CAMPOS_220KV", "Tierra de Campos 220 kV Wind Spine", 220),
    ("PALENCIA_SUR_400KV", "Palencia Sur 400 kV Grid Interface", 400),
)


def _fmt_iso_z(d_utc: dt.datetime) -> str:
    return d_utc.astimezone(UTC_TZ).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fmt_madrid_iso(d_utc: dt.datetime) -> Tuple[str, int]:
    d_loc = d_utc.astimezone(MADRID_TZ)
    off = d_loc.utcoffset() or dt.timedelta(hours=1)
    hrs = int(off.total_seconds() // 3600)
    sign = "+" if hrs >= 0 else "-"
    return d_loc.strftime("%Y-%m-%dT%H:%M:%S") + f"{sign}{abs(hrs):02d}:00", int(d_loc.fold)


def _fmt_madrid_naive_fold(d_utc: dt.datetime) -> Tuple[str, int]:
    d_loc = d_utc.astimezone(MADRID_TZ)
    return d_loc.strftime("%Y-%m-%dT%H:%M:%S"), int(d_loc.fold)


def _fmt_spanish_local(d_utc: dt.datetime) -> Tuple[str, int]:
    d_loc = d_utc.astimezone(MADRID_TZ)
    off = d_loc.utcoffset() or dt.timedelta(hours=1)
    tz_tag = "CEST" if int(off.total_seconds() // 3600) == 2 else "CET"
    return d_loc.strftime("%d/%m/%Y %H:%M:%S ") + tz_tag, int(d_loc.fold)


def _is_oct_fold_window(d_utc: dt.datetime) -> bool:
    """2027-10-31 00:00:00Z .. 01:59:59Z covers Madrid 02:00..03:00 CEST (fold=0) & CET (fold=1)."""
    return d_utc.year == 2027 and d_utc.month == 10 and d_utc.day == 31 and d_utc.hour in (0, 1)


def _format_ts_mixed(d_utc: dt.datetime, rng: np.random.Generator) -> Tuple[str, int]:
    if _is_oct_fold_window(d_utc):
        return _fmt_madrid_naive_fold(d_utc)
    u = float(rng.random())
    if u < 0.62:
        return _fmt_iso_z(d_utc), 0
    if u < 0.84:
        return _fmt_madrid_iso(d_utc)
    return _fmt_spanish_local(d_utc)


def _write_calendar_csv(target_dir: Path, rng: np.random.Generator) -> Path:
    out_path = target_dir / "iberia_fx_settlement_calendar_2027.csv"
    d0 = dt.date(2027, 1, 1)
    fx = 1.0845
    rows = []
    for day_idx in range(365):
        cur = d0 + dt.timedelta(days=day_idx)
        noon_loc = dt.datetime(cur.year, cur.month, cur.day, 12, 0, tzinfo=MADRID_TZ)
        off_hrs = int((noon_loc.utcoffset() or dt.timedelta(hours=1)).total_seconds() // 3600)
        is_dst = cur in (dt.date(2027, 3, 28), dt.date(2027, 10, 31))
        fx = float(1.088 + 0.965 * (fx - 1.088) + rng.normal(0.0, 0.0032))
        rows.append({
            "operating_date": cur.isoformat(),
            "madrid_offset_hrs": off_hrs,
            "is_dst_transition": "TRUE" if is_dst else "FALSE",
            "settlement_batch_seal": WATERMARK_SEAL,
            "eur_usd_ref": f"{fx:.4f}",
        })
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=["operating_date", "madrid_offset_hrs", "is_dst_transition", "settlement_batch_seal", "eur_usd_ref"],
        )
        w.writeheader()
        w.writerows(rows)
    return out_path


def _write_historian_sqlite(target_dir: Path, rng: np.random.Generator) -> Path:
    db_path = target_dir / "substation_asset_historian_2027.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE operating_corridors (
                corridor_id INTEGER PRIMARY KEY,
                corridor_code TEXT UNIQUE NOT NULL,
                hub_code TEXT NOT NULL,
                description TEXT NOT NULL,
                voltage_kv INTEGER NOT NULL
            );
            CREATE TABLE substations (
                substation_id INTEGER PRIMARY KEY,
                substation_code TEXT UNIQUE NOT NULL,
                hub_code TEXT NOT NULL,
                corridor_code TEXT NOT NULL,
                province TEXT NOT NULL,
                voltage_kv INTEGER NOT NULL,
                feeder_group TEXT NOT NULL,
                registered_der_count INTEGER NOT NULL,
                commissioning_year INTEGER NOT NULL
            );
            CREATE TABLE etl_watermark_audit (
                audit_id INTEGER PRIMARY KEY,
                hub_code TEXT NOT NULL,
                watermark_seal_id TEXT NOT NULL,
                seal_status TEXT NOT NULL,
                sealed_utc TEXT NOT NULL,
                signed_by TEXT NOT NULL,
                notes TEXT NOT NULL
            );
            CREATE TABLE field_patrol_notes (
                note_id INTEGER PRIMARY KEY,
                substation_code TEXT NOT NULL,
                patrol_date TEXT NOT NULL,
                inspector TEXT NOT NULL,
                remark TEXT NOT NULL
            );
            """
        )

        for cid, (ccode, desc, kv) in enumerate(CORRIDORS):
            cur.execute(
                "INSERT INTO operating_corridors VALUES (?, ?, ?, ?, ?)",
                (cid, ccode, HUB_CODE, desc, kv),
            )

        kv_choices = (20, 45, 66)
        for sid in range(core.S3_N_SUBSTATIONS):
            sub_code = f"SUB_MN_{sid + 1:02d}"
            ccode = CORRIDORS[sid % 4][0]
            prov = PROVINCES[int(rng.integers(0, len(PROVINCES)))]
            kv = int(kv_choices[int(rng.choice([0, 1, 2], p=[0.46, 0.34, 0.20]))])
            fgrp = f"MN_GRP_{(sid % 12) + 1:02d}"
            yr = int(rng.integers(2016, 2027))
            cur.execute(
                "INSERT INTO substations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (sid, sub_code, HUB_CODE, ccode, prov, kv, fgrp, core.S3_UNITS_PER_SUB, yr),
            )

        cur.executemany(
            "INSERT INTO etl_watermark_audit VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    1, HUB_CODE, "SEAL-IBERRED-MESETA-2027-09-18", "SUPERSEDED",
                    "2027-09-18T11:05:00Z", PEOPLE["etl_lead"],
                    "Q3 interim historian reconciliation seal",
                ),
                (
                    2, HUB_CODE, "SEAL-IBERRED-MESETA-2028-01-19", "SUPERSEDED",
                    "2028-01-19T16:40:00Z", PEOPLE["etl_lead"],
                    "Preliminary FY2027 year-end archive seal prior to Q4-R3 backfill",
                ),
                (
                    3, HUB_CODE, WATERMARK_SEAL, "ACTIVE",
                    "2028-03-10T14:22:00Z", PEOPLE["etl_lead"],
                    "Final audited 2027 Meseta Norte conformation batch seal for Schedule IR-BAL-2028",
                ),
            ],
        )

        inspectors = (
            PEOPLE["field_eng_1"],
            PEOPLE["field_eng_2"],
            PEOPLE["field_eng_3"],
            PEOPLE["field_eng_4"],
        )
        remarks = (
            "RTU fiber optic link checked; normal telemetry heartbeats verified on primary bay.",
            "Inverter enclosure thermal filters replaced during scheduled preventive maintenance visit.",
            "Secondary metering CT cabinet seals intact; DSO gateway clock sync within tolerance.",
            "Substation breaker auxiliary contacts cleaned; zero pending mechanical alarms.",
            "BESS HVAC coolant pressure verified nominal; ambient sensor recalibrated on site.",
            "Gateway firmware batch check passed; local buffer storage cleared after archive pull.",
        )
        d0 = dt.date(2027, 1, 10)
        for nid in range(1, 145):
            sub_idx = int(rng.integers(0, core.S3_N_SUBSTATIONS))
            pdate = d0 + dt.timedelta(days=int(rng.integers(0, 345)))
            cur.execute(
                "INSERT INTO field_patrol_notes VALUES (?, ?, ?, ?, ?)",
                (
                    nid,
                    f"SUB_MN_{sub_idx + 1:02d}",
                    pdate.isoformat(),
                    inspectors[int(rng.integers(0, len(inspectors)))],
                    remarks[int(rng.integers(0, len(remarks)))],
                ),
            )

        conn.commit()
    finally:
        conn.close()
    return db_path


def _write_wind_15min_jsonl(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "wind_scada_15min_telemetry_2027.jsonl"
    W = world["s1"]["W"]
    t0 = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    lines: List[str] = []

    for idx in range(len(W)):
        d_utc = t0 + dt.timedelta(minutes=15 * idx)
        w_val = float(W[idx])
        qtr = min(4, (d_utc.month - 1) // 3 + 1)
        ts_str, fold_val = _format_ts_mixed(d_utc, rng)
        use_kw = float(rng.random()) < 0.16
        val_out = round(w_val * 1000.0, 3) if use_kw else round(w_val, 6)
        unit_out = "KW" if use_kw else "MW"
        corr = CORRIDORS[idx % 4][0]

        pkt = {
            "envelope": {
                "packet_id": f"WSC15_{idx:05d}",
                "hub_code": HUB_CODE,
                "corridor_code": corr,
                "export_batch_rev": f"EXP-2027Q{qtr}-R2",
                "gateway_seq": 50000 + idx,
                "record_status": "VALID",
            },
            "telemetry": {
                "interval_ts": ts_str,
                "dst_fold": fold_val,
                "wind_output_val": val_out,
                "power_unit": unit_out,
                "quality_code": 192,
            },
        }
        lines.append(json.dumps(pkt, separators=(",", ":")))

        # ~5.5% superseded earlier batch revision
        if float(rng.random()) < 0.055:
            stale = {
                "envelope": {
                    "packet_id": f"WSC15_{idx:05d}",
                    "hub_code": HUB_CODE,
                    "corridor_code": corr,
                    "export_batch_rev": f"EXP-2027Q{qtr}-R1",
                    "gateway_seq": 10000 + idx,
                    "record_status": "AMENDED",
                },
                "telemetry": {
                    "interval_ts": ts_str,
                    "dst_fold": fold_val,
                    "wind_output_val": round(w_val + float(rng.normal(0.0, 2.4)), 6),
                    "power_unit": "MW",
                    "quality_code": 128,
                },
            }
            lines.append(json.dumps(stale, separators=(",", ":")))

        # ~1.5% chronologically interleaved diagnostic/retracted frames
        if float(rng.random()) < 0.015:
            diag_ts = _fmt_iso_z(d_utc + dt.timedelta(seconds=35))
            st_lbl = "DIAGNOSTIC_TEST" if float(rng.random()) < 0.60 else "RETRACTED"
            diag = {
                "envelope": {
                    "packet_id": f"WSC15_DIAG_{idx:05d}",
                    "hub_code": HUB_CODE,
                    "corridor_code": corr,
                    "export_batch_rev": f"EXP-2027Q{qtr}-R2",
                    "gateway_seq": 90000 + idx,
                    "record_status": st_lbl,
                },
                "telemetry": {
                    "interval_ts": diag_ts,
                    "dst_fold": 0,
                    "wind_output_val": round(float(rng.uniform(45.0, 220.0)), 4),
                    "power_unit": "MW",
                    "quality_code": 64,
                },
            }
            lines.append(json.dumps(diag, separators=(",", ":")))

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def _write_mibel_15min_csv(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "mibel_imbalance_15min_settlement_2027.csv"
    P = world["s1"]["P"]
    t0 = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    cols = [
        "settlement_id", "bidding_zone", "interval_ts", "dst_fold",
        "imbalance_price_val", "price_unit", "export_batch_rev", "feed_seq", "settlement_status",
    ]
    rows: List[dict] = []

    for idx in range(len(P)):
        d_utc = t0 + dt.timedelta(minutes=15 * idx)
        p_val = float(P[idx])
        qtr = min(4, (d_utc.month - 1) // 3 + 1)
        ts_str, fold_val = _format_ts_mixed(d_utc, rng)
        use_ceur = float(rng.random()) < 0.18
        val_out = f"{p_val * 100.0:.4f}" if use_ceur else f"{p_val:.6f}"
        unit_out = "CEUR/MWH" if use_ceur else "EUR/MWH"

        rows.append({
            "settlement_id": f"MIB15_{idx:05d}",
            "bidding_zone": "ES_MIBEL",
            "interval_ts": ts_str,
            "dst_fold": fold_val,
            "imbalance_price_val": val_out,
            "price_unit": unit_out,
            "export_batch_rev": f"EXP-2027Q{qtr}-R2",
            "feed_seq": 60000 + idx,
            "settlement_status": "SETTLED",
        })

        # ~5.5% superseded earlier revision
        if float(rng.random()) < 0.055:
            rows.append({
                "settlement_id": f"MIB15_{idx:05d}",
                "bidding_zone": "ES_MIBEL",
                "interval_ts": ts_str,
                "dst_fold": fold_val,
                "imbalance_price_val": f"{p_val + float(rng.normal(0.0, 3.8)):.6f}",
                "price_unit": "EUR/MWH",
                "export_batch_rev": f"EXP-2027Q{qtr}-R1",
                "feed_seq": 10000 + idx,
                "settlement_status": "AMENDED",
            })

        # ~1.5% chronologically interleaved diagnostic/retracted frames
        if float(rng.random()) < 0.015:
            st_lbl = "RETRACTED" if float(rng.random()) < 0.55 else "SIM_LOOPBACK"
            rows.append({
                "settlement_id": f"MIB15_DIAG_{idx:05d}",
                "bidding_zone": "ES_MIBEL",
                "interval_ts": _fmt_iso_z(d_utc + dt.timedelta(seconds=40)),
                "dst_fold": 0,
                "imbalance_price_val": f"{float(rng.uniform(25.0, 155.0)):.4f}",
                "price_unit": "EUR/MWH",
                "export_batch_rev": f"EXP-2027Q{qtr}-R2",
                "feed_seq": 95000 + idx,
                "settlement_status": st_lbl,
            })

    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return out_path


def _write_ree_ace_csv(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "ree_ace_10min_telemetry_2027.csv"
    r_ace = world["s2"]["r_ace"]
    t0 = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    cols = [
        "control_area", "interval_ts", "dst_fold", "ace_delta_val", "power_unit",
        "freq_dev_mhz", "corridor_wind_mw", "export_batch_rev", "rtu_seq", "packet_status",
    ]
    rows: List[dict] = []

    for idx in range(len(r_ace)):
        d_utc = t0 + dt.timedelta(minutes=10 * idx)
        ace_mw = float(r_ace[idx])
        qtr = min(4, (d_utc.month - 1) // 3 + 1)
        ts_str, fold_val = _format_ts_mixed(d_utc, rng)
        use_kw = float(rng.random()) < 0.15
        val_out = f"{ace_mw * 1000.0:.3f}" if use_kw else f"{ace_mw:.6f}"
        unit_out = "KW" if use_kw else "MW"
        freq_mhz = -0.34 * ace_mw + float(rng.normal(0.0, 8.5))
        corr_wind = max(5.0, 138.0 + 48.0 * math.sin(2.0 * math.pi * idx / 144.0) + float(rng.normal(0.0, 14.0)))

        rows.append({
            "control_area": "REE_ES_PENINSULA",
            "interval_ts": ts_str,
            "dst_fold": fold_val,
            "ace_delta_val": val_out,
            "power_unit": unit_out,
            "freq_dev_mhz": f"{freq_mhz:.4f}",
            "corridor_wind_mw": f"{corr_wind:.3f}",
            "export_batch_rev": f"EXP-2027Q{qtr}-R2",
            "rtu_seq": 70000 + idx,
            "packet_status": "FINAL",
        })

        # ~4% superseded revision replay
        if float(rng.random()) < 0.04:
            rows.append({
                "control_area": "REE_ES_PENINSULA",
                "interval_ts": ts_str,
                "dst_fold": fold_val,
                "ace_delta_val": f"{ace_mw + float(rng.normal(0.0, 3.2)):.6f}",
                "power_unit": "MW",
                "freq_dev_mhz": f"{freq_mhz:.4f}",
                "corridor_wind_mw": f"{corr_wind:.3f}",
                "export_batch_rev": f"EXP-2027Q{qtr}-R1",
                "rtu_seq": 10000 + idx,
                "packet_status": "AMENDED",
            })

        # ~1.5% chronologically interleaved diagnostic/retracted packets
        if float(rng.random()) < 0.015:
            st_lbl = "DIAGNOSTIC_TEST" if float(rng.random()) < 0.55 else "RETRACTED"
            rows.append({
                "control_area": "REE_ES_PENINSULA",
                "interval_ts": _fmt_iso_z(d_utc + dt.timedelta(seconds=25)),
                "dst_fold": 0,
                "ace_delta_val": f"{float(rng.normal(0.0, 26.0)):.6f}",
                "power_unit": "MW",
                "freq_dev_mhz": f"{float(rng.normal(0.0, 12.0)):.4f}",
                "corridor_wind_mw": f"{corr_wind:.3f}",
                "export_batch_rev": f"EXP-2027Q{qtr}-R2",
                "rtu_seq": 140000 + idx,
                "packet_status": st_lbl,
            })

    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return out_path


def _write_dso_dr_csv(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "dso_substation_dr_events_2027.csv"
    s3 = world["s3"]
    cols = [
        "event_id", "unit_id", "substation_code", "event_ts", "dst_fold",
        "peak_shave_response_val", "response_unit", "pre_event_soc_frac",
        "feeder_load_ratio", "transformer_temp_c", "export_batch_rev", "ledger_seq", "audit_status",
    ]
    rows: List[dict] = []
    t0 = dt.datetime(2027, 1, 2, 17, 0, 0, tzinfo=UTC_TZ)

    for ev_i in range(len(s3["Y"])):
        u_idx = int(s3["ev_unit_idx"][ev_i])
        sub_idx = int(s3["ev_sub_idx"][ev_i])
        sub_code = f"SUB_MN_{sub_idx + 1:02d}"
        unit_id = f"DER_MN_{sub_idx + 1:02d}_U{(u_idx % core.S3_UNITS_PER_SUB) + 1:02d}"
        ev_k = ev_i % core.S3_EVENTS_PER_UNIT
        event_id = f"EV_2027_{ev_i + 1:05d}"

        # Spread 10 peak-shaving activations per unit naturally across 2027 evening peaks
        day_off = min(362, 12 + 34 * ev_k + int(rng.integers(-6, 7)))
        hr_off = int(rng.integers(16, 22))
        mn_off = int(rng.choice([0, 15, 30, 45]))
        d_utc = t0 + dt.timedelta(days=day_off, hours=hr_off - 17, minutes=mn_off)
        qtr = min(4, (d_utc.month - 1) // 3 + 1)
        ts_str, fold_val = _format_ts_mixed(d_utc, rng)

        y_kw = float(s3["Y"][ev_i])
        soc = float(s3["Z"][ev_i])
        load_r = float(s3["W1"][ev_i])
        temp_c = float(s3["W2"][ev_i])
        use_w = float(rng.random()) < 0.16

        rows.append({
            "event_id": event_id,
            "unit_id": unit_id,
            "substation_code": sub_code,
            "event_ts": ts_str,
            "dst_fold": fold_val,
            "peak_shave_response_val": f"{y_kw * 1000.0:.3f}" if use_w else f"{y_kw:.6f}",
            "response_unit": "W" if use_w else "KW",
            "pre_event_soc_frac": f"{soc:.6f}",
            "feeder_load_ratio": f"{load_r:.6f}",
            "transformer_temp_c": f"{temp_c:.4f}",
            "export_batch_rev": f"EXP-2027Q{qtr}-R2",
            "ledger_seq": 30000 + ev_i,
            "audit_status": "FINAL",
        })

        # ~6% superseded earlier revision
        if float(rng.random()) < 0.06:
            rows.append({
                "event_id": event_id,
                "unit_id": unit_id,
                "substation_code": sub_code,
                "event_ts": ts_str,
                "dst_fold": fold_val,
                "peak_shave_response_val": f"{max(5.0, y_kw + float(rng.normal(0.0, 2.5))):.6f}",
                "response_unit": "KW",
                "pre_event_soc_frac": f"{soc:.6f}",
                "feeder_load_ratio": f"{load_r:.6f}",
                "transformer_temp_c": f"{temp_c:.4f}",
                "export_batch_rev": f"EXP-2027Q{qtr}-R1",
                "ledger_seq": 5000 + ev_i,
                "audit_status": "AMENDED",
            })

        # ~2% diagnostic/retracted test activation records
        if float(rng.random()) < 0.02:
            st_lbl = "RETRACTED" if float(rng.random()) < 0.50 else "DIAGNOSTIC_TEST"
            rows.append({
                "event_id": f"EV_DIAG_{ev_i + 1:05d}",
                "unit_id": unit_id,
                "substation_code": sub_code,
                "event_ts": _fmt_iso_z(d_utc + dt.timedelta(minutes=5)),
                "dst_fold": 0,
                "peak_shave_response_val": f"{float(rng.uniform(18.0, 46.0)):.6f}",
                "response_unit": "KW",
                "pre_event_soc_frac": f"{float(rng.uniform(0.40, 0.90)):.6f}",
                "feeder_load_ratio": f"{float(rng.uniform(0.50, 0.90)):.6f}",
                "transformer_temp_c": f"{float(rng.uniform(38.0, 64.0)):.4f}",
                "export_batch_rev": f"EXP-2027Q{qtr}-R2",
                "ledger_seq": 85000 + ev_i,
                "audit_status": st_lbl,
            })

    perm = rng.permutation(len(rows))
    shuffled = [rows[int(p)] for p in perm]
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(shuffled)
    return out_path


def _write_oem_registry_json(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "vpp_oem_battery_registry_2027.json"
    s3 = world["s3"]
    unit_cap = s3["unit_battery_kwh"]
    exports: List[dict] = []
    seq_ctr = 3000

    for sid in range(core.S3_N_SUBSTATIONS):
        sub_code = f"SUB_MN_{sid + 1:02d}"
        ccode = CORRIDORS[sid % 4][0]
        lo = sid * core.S3_UNITS_PER_SUB
        hi = lo + core.S3_UNITS_PER_SUB
        sub_caps = unit_cap[lo:hi]
        recs: List[dict] = []

        # 1 parent SUBSTATION_SUMMARY roll-up node per substation (48 total; pruned when hierarchy_fold_armed!)
        recs.append({
            "node_level": "SUBSTATION_SUMMARY",
            "unit_id": f"SUM_MN_{sid + 1:02d}",
            "asset_status": "ACTIVE",
            "export_batch_rev": "EXP-2027Q4-R2",
            "registry_seq": 9000 + sid,
            "battery_spec": {
                "installed_capacity_val": round(float(np.sum(sub_caps)), 6),
                "capacity_unit": "KWH",
                "chemistry": "LFP_AGGREGATE",
            },
            "inverter_profile": {
                "rated_inverter_kw": round(float(np.sum(sub_caps)) * 0.52, 4),
                "firmware_rev": "GW-SUM-4.2",
            },
        })

        for j in range(core.S3_UNITS_PER_SUB):
            u_idx = lo + j
            unit_id = f"DER_MN_{sid + 1:02d}_U{j + 1:02d}"
            cap_kwh = float(unit_cap[u_idx])
            seq_ctr += 1
            use_wh = float(rng.random()) < 0.16
            chem = "LFP" if float(rng.random()) < 0.64 else "NMC"
            inv_kw = round(cap_kwh * float(rng.uniform(0.48, 0.58)), 4)

            recs.append({
                "node_level": "DER_UNIT_LEAF",
                "unit_id": unit_id,
                "asset_status": "ACTIVE",
                "export_batch_rev": "EXP-2027Q4-R2",
                "registry_seq": 30000 + seq_ctr,
                "battery_spec": {
                    "installed_capacity_val": round(cap_kwh * 1000.0, 3) if use_wh else round(cap_kwh, 6),
                    "capacity_unit": "WH" if use_wh else "KWH",
                    "chemistry": chem,
                },
                "inverter_profile": {
                    "rated_inverter_kw": inv_kw,
                    "firmware_rev": "INV-ES-6.4",
                },
            })

            # ~6% superseded earlier revision
            if float(rng.random()) < 0.06:
                recs.append({
                    "node_level": "DER_UNIT_LEAF",
                    "unit_id": unit_id,
                    "asset_status": "AMENDED",
                    "export_batch_rev": "EXP-2027Q2-R1",
                    "registry_seq": 5000 + seq_ctr,
                    "battery_spec": {
                        "installed_capacity_val": round(max(12.0, cap_kwh + float(rng.normal(0.0, 4.5))), 6),
                        "capacity_unit": "KWH",
                        "chemistry": chem,
                    },
                    "inverter_profile": {
                        "rated_inverter_kw": inv_kw,
                        "firmware_rev": "INV-ES-6.1",
                    },
                })

        # 1 RETIRED or DIAGNOSTIC_TEST leaf per substation (48 quarantined rows; positive kWh!)
        st_lbl = "RETIRED" if (sid % 2 == 0) else "DIAGNOSTIC_TEST"
        recs.append({
            "node_level": "DER_UNIT_LEAF",
            "unit_id": f"DER_MN_{sid + 1:02d}_RET",
            "asset_status": st_lbl,
            "export_batch_rev": "EXP-2027Q4-R2",
            "registry_seq": 90000 + sid,
            "battery_spec": {
                "installed_capacity_val": round(float(rng.uniform(22.0, 75.0)), 6),
                "capacity_unit": "KWH",
                "chemistry": "LFP",
            },
            "inverter_profile": {
                "rated_inverter_kw": 25.0,
                "firmware_rev": "INV-ES-5.9",
            },
        })

        exports.append({
            "substation_code": sub_code,
            "corridor_code": ccode,
            "export_region": "Castilla y Leon",
            "asset_records": recs,
        })

    doc = {
        "registry_release": "OEM-VPP-ES-2027-FINAL",
        "hub_code": HUB_CODE,
        "exported_utc": "2028-02-18T11:15:00Z",
        "substation_exports": exports,
    }
    out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    return out_path


def _style_sheet(ws, col_widths: Dict[int, float]) -> None:
    for idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(idx)].width = width
    ws.views.sheetView[0].showGridLines = True


def _inject_cached_values(xlsx_path: Path, cache_map: Dict[int, Dict[str, float]]) -> None:
    """Inject OOXML cached <v> values into formula cells so data_only readers never see None."""
    with zipfile.ZipFile(str(xlsx_path), "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    cell_pat = re.compile(r'<c r="([A-Z]+\d+)"([^>]*)>(<f[^>]*>.*?</f>)(?:<v>.*?</v>)?</c>', re.S)
    patched = []
    for fname, raw in items:
        m_s = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", fname)
        if m_s and int(m_s.group(1)) in cache_map:
            scache = cache_map[int(m_s.group(1))]
            txt = raw.decode("utf-8")
            def _repl(m: re.Match) -> str:
                coord, attrs, ftag = m.group(1), m.group(2), m.group(3)
                if coord not in scache:
                    return m.group(0)
                attrs_clean = re.sub(r'\s+t="[^"]*"', "", attrs)
                return f'<c r="{coord}"{attrs_clean}>{ftag}<v>{repr(float(scache[coord]))}</v></c>'
            txt = cell_pat.sub(_repl, txt)
            raw = txt.encode("utf-8")
        patched.append((fname, raw))
    with zipfile.ZipFile(str(xlsx_path), "w") as zout:
        for fname, raw in patched:
            zi = zipfile.ZipInfo(fname, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, raw)


def _write_reserve_schedule_xlsx(target_dir: Path) -> Path:
    out_path = target_dir / "iberred_reserve_schedule_2028.xlsx"
    wb = openpyxl.Workbook()

    navy_fill = PatternFill("solid", fgColor="102A43")
    slate_fill = PatternFill("solid", fgColor="D9E2EC")
    soft_fill = PatternFill("solid", fgColor="F0F4F8")
    thin = Side(style="thin", color="BCCCDC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    f_title = Font(name="Calibri", size=12, bold=True, color="102A43")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_sub = Font(name="Calibri", size=10, bold=True, color="102A43")
    f_body = Font(name="Calibri", size=10, color="102A43")

    # Sheet 1: Contract_Parameters
    ws = wb.active
    ws.title = "Contract_Parameters"
    ws["A1"] = "IberRed Grid Storage and Balancing S.A. - Schedule IR-BAL-2028 Contractual Constants"
    ws["A1"].font = f_title
    ws["A2"] = f"Hub: {HUB_CODE} | Market: Spain REE / MIBEL | Currency: EUR | Effective: 2028-03-15"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="486581")

    headers = ["Parameter", "Symbol", "Value", "Units", "Schedule Ref"]
    for c_i, h in enumerate(headers, 1):
        cell = ws.cell(4, c_i, h)
        cell.font = f_hdr
        cell.fill = navy_fill
        cell.alignment = Alignment(horizontal="center" if c_i in (2, 3) else "left", vertical="center")
        cell.border = border

    params = [
        ("Merchant opportunity shadow multiplier", "OPP_SHADOW_MULT", 250.00, "EUR k/MW-yr per sigma_c", "Sec. 2.1"),
        ("15-minute wind/MIBEL calendar intervals", "TICKS_15M_YR", 35040, "intervals", "Sec. 2.1"),
        ("Wind/MIBEL sampling step", "DT_15M_HR", 0.25, "hours/interval", "Sec. 2.1"),
        ("Total wind/MIBEL calendar hours", "HRS_YR", "=C6*C7", "hours", "Sec. 2.1"),
        ("REE 10-minute calendar intervals", "TICKS_10M_YR", 52560, "intervals (8,760 h)", "Sec. 2.2"),
        ("Actuarial jump-scale divisor", "ACE_JUMP_DIVISOR", 18500.0, "MW^2 / MW^2", "Sec. 2.2"),
        ("Maximum discrete trip interval share", "MAX_TRIP_SHARE", 0.15, "share of 10-min intervals", "Sec. 2.2"),
        ("Installed VPP fleet storage capacity", "VPP_FLEET_MWH", 105.0, "MWh", "Sec. 2.3"),
        ("Convex BESS lockup congestion slope", "KAPPA_CONG", 6.20, "EUR k/(MW^2 * yr)", "Sec. 3.1"),
        ("Unserved contingency event penalty", "P_PEN", 4.00, "EUR k/(MW * event)", "Sec. 3.1"),
        ("Actuarial contingency windows per year", "N_YR", 400, "windows/yr", "Sec. 3.1"),
        ("Annualized penalty coefficient (P_pen * N_yr)", "PEN_ANNUAL_COEF", "=C14*C15", "EUR k/(MW * yr)", "Sec. 3.1"),
    ]
    for r_i, row_vals in enumerate(params, 5):
        for c_i, val in enumerate(row_vals, 1):
            cell = ws.cell(r_i, c_i, val)
            cell.font = f_body
            cell.border = border
            if r_i % 2 == 0:
                cell.fill = soft_fill
            if c_i == 3:
                cell.alignment = Alignment(horizontal="right")
                if isinstance(val, float) or (isinstance(val, str) and val.startswith("=")):
                    cell.number_format = "#,##0.00"
                else:
                    cell.number_format = "#,##0"
    _style_sheet(ws, {1: 44, 2: 20, 3: 15, 4: 28, 5: 14})

    # Sheet 2: FCR_Block_Schedule
    ws2 = wb.create_sheet("FCR_Block_Schedule")
    ws2["A1"] = "Discrete 10 MW REE Fast-Reserve (FCR) Contractual Block Schedule (2028/29)"
    ws2["A1"].font = f_title
    for c_i, h in enumerate(["Block Code", "Contracted Reserve R (MW)", "Tie-Break Priority", "Settlement Basis"], 1):
        cell = ws2.cell(3, c_i, h)
        cell.font = f_hdr
        cell.fill = navy_fill
        cell.border = border
    for idx, mw in enumerate(core.DIAL_BLOCKS_MW, 1):
        r_i = 3 + idx
        vals = [f"FCR_{int(mw)}MW", int(mw), idx, "8,760 h annual balancing availability"]
        for c_i, v in enumerate(vals, 1):
            cell = ws2.cell(r_i, c_i, v)
            cell.font = f_body
            cell.border = border
            if c_i in (2, 3):
                cell.alignment = Alignment(horizontal="right")
    ws2["A12"] = "Selection Rule: Lock the discrete block minimizing C(R) in EUR M/yr; lower MW block wins exact ties."
    ws2["A12"].font = f_sub
    _style_sheet(ws2, {1: 16, 2: 26, 3: 20, 4: 38})

    # Sheet 3: VPP_and_Opp_Tiers
    ws3 = wb.create_sheet("VPP_and_Opp_Tiers")
    ws3["A1"] = "VPP Firm Accreditation Tranches and Merchant Opportunity Shadow Bands"
    ws3["A1"].font = f_title
    ws3["A3"] = "Table A: VPP Firm Accreditation Tranches (Inclusive Lower Bound, MW)"
    ws3["A3"].font = f_sub
    for c_i, h in enumerate(["Tier Code", "Lower Bound (MW, incl.)", "Upper Bound (MW, excl.)", "Nominal Accredited MW"], 1):
        cell = ws3.cell(4, c_i, h)
        cell.font = f_hdr
        cell.fill = navy_fill
        cell.border = border
    vpp_rows = [
        ("VPP_10MW", 0.0, 15.0, 10),
        ("VPP_20MW", 15.0, 25.0, 20),
        ("VPP_30MW", 25.0, 35.0, 30),
        ("VPP_40MW", 35.0, 45.0, 40),
        ("VPP_50MW", 45.0, "Open", 50),
    ]
    for r_i, rv in enumerate(vpp_rows, 5):
        for c_i, v in enumerate(rv, 1):
            cell = ws3.cell(r_i, c_i, v)
            cell.font = f_body
            cell.border = border
            if c_i > 1:
                cell.alignment = Alignment(horizontal="right")

    ws3["A12"] = "Table B: Merchant Opportunity Shadow Rate Bands (EUR k/MW-yr, Inclusive Lower Bound)"
    ws3["A12"].font = f_sub
    for c_i, h in enumerate(["Band Code", "Lower Bound (EUR k/MW-yr)", "Upper Bound (EUR k/MW-yr)", "Commercial Hedging Desk Action"], 1):
        cell = ws3.cell(13, c_i, h)
        cell.font = f_hdr
        cell.fill = navy_fill
        cell.border = border
    opp_rows = [
        ("LOW", 0.0, 155.0, "Standard merchant sleeve; low foregone imbalance spread"),
        ("MID", 155.0, 245.0, "Balanced sleeve; co-optimize BESS lock-up against VPP firm cover"),
        ("HIGH", 245.0, "Open", "Elevated opportunity rate; cap BESS lock-up exposure"),
    ]
    for r_i, rv in enumerate(opp_rows, 14):
        for c_i, v in enumerate(rv, 1):
            cell = ws3.cell(r_i, c_i, v)
            cell.font = f_body
            cell.border = border
            if c_i in (2, 3):
                cell.alignment = Alignment(horizontal="right")
    _style_sheet(ws3, {1: 16, 2: 26, 3: 26, 4: 54})

    # Sheet 4: Hub_Scope_Register
    ws4 = wb.create_sheet("Hub_Scope_Register")
    ws4["A1"] = "Meseta Norte Balancing Hub Scope and Excluded Reference Archives"
    ws4["A1"].font = f_title
    for c_i, h in enumerate(["Scope Field", "Filed Value"], 1):
        cell = ws4.cell(3, c_i, h)
        cell.font = f_hdr
        cell.fill = navy_fill
        cell.border = border
    scope_rows = [
        ("Operating Entity", ORG),
        ("Hub Identifier", HUB_CODE),
        ("Bidding Zone / Control Area", "ES_MIBEL / REE_ES_PENINSULA"),
        ("Active Watermark Seal", WATERMARK_SEAL),
        ("Reference Pipeline", "iberred_telemetry_conformation_etl.py (v2.4.0)"),
        ("Conformed Portfolio Grain", "35,040 15-min wind/MIBEL ticks; 52,560 10-min ACE ticks; 48 substations / 480 DER batteries / 4,800 DR events"),
        ("Excluded Archives (Sec. 1.1)", "Portugal REN imbalance archive; Ebro sister BESS benchmark; Pyrenees hydro snowpack; Madrid municipal grid tariffs"),
    ]
    for r_i, (k, v) in enumerate(scope_rows, 4):
        c1, c2 = ws4.cell(r_i, 1, k), ws4.cell(r_i, 2, v)
        c1.font, c2.font = f_sub, f_body
        c1.fill = slate_fill
        c1.border = c2.border = border
    _style_sheet(ws4, {1: 30, 2: 96})

    wb.save(str(out_path))
    _inject_cached_values(out_path, {1: {"C8": 8760.0, "C16": 1600.0}})
    postprocess.normalize_ooxml(
        str(out_path),
        creator=PEOPLE["structuring_lead"],
        last_by=PEOPLE["structuring_lead"],
        created="2028-03-09T09:42:18Z",
        modified="2028-03-11T11:18:44Z",
        excel=True,
        company=ORG,
    )
    return out_path


def _write_schedule_pdf(target_dir: Path) -> Path:
    """
    Generate clean 1-page Word-style PDF schedule_ir_bal_2028.pdf via officepdf.build.
    CRITICAL: Dark navy (#102A43) table header text, ZERO statistical method hints, ZERO golden figures!
    """
    out_path = target_dir / "schedule_ir_bal_2028.pdf"
    navy = colors.HexColor("#102A43")
    muted = colors.HexColor("#627D98")

    st_h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=11.5, textColor=navy, spaceBefore=0, spaceAfter=1.5)
    st_sub = ParagraphStyle("sub", fontName="Helvetica-Oblique", fontSize=7.4, textColor=muted, spaceBefore=0, spaceAfter=4)
    st_h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=8.4, textColor=navy, spaceBefore=4, spaceAfter=1.5)
    st_body = ParagraphStyle("body", fontName="Helvetica", fontSize=7.4, leading=9.3, textColor=colors.black, spaceBefore=0, spaceAfter=2.0)
    st_tbl_h = ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=7.2, leading=8.8, textColor=navy)
    st_tbl = ParagraphStyle("td", fontName="Helvetica", fontSize=7.2, leading=8.8, textColor=colors.black)

    def _p(txt: str, st=st_body) -> Paragraph:
        return Paragraph(txt, st)

    tbl_data = [
        [_p("Schedule Parameter", st_tbl_h), _p("Symbol", st_tbl_h), _p("Filed Value", st_tbl_h), _p("Commercial Basis", st_tbl_h)],
        [_p("Opportunity shadow multiplier", st_tbl), _p("OPP_SHADOW_MULT", st_tbl), _p("250.00", st_tbl), _p("EUR k/MW-yr per sigma_c; 35,040 15-min ticks (8,760 h)", st_tbl)],
        [_p("Actuarial jump-scale divisor", st_tbl), _p("ACE_JUMP_DIVISOR", st_tbl), _p("18,500", st_tbl), _p("sigma_jump = sqrt(JV_ann / 18,500); model-implied IV_ann; &lt;=15% trips; calm/storm Q4 + causal LL", st_tbl)],
        [_p("Installed VPP fleet capacity", st_tbl), _p("VPP_FLEET_MWH", st_tbl), _p("105.0 MWh", st_tbl), _p("R_vpp = 105.0 * beta_DR across 48 substations (480 units, 4,800 events)", st_tbl)],
        [_p("BESS lockup congestion / Penalty", st_tbl), _p("kappa / P_pen / N_yr", st_tbl), _p("6.20 / 4.00 / 400", st_tbl), _p("EUR k/(MW^2-yr); EUR k/(MW-event); 400 windows/yr", st_tbl)],
        [_p("Discrete FCR blocks / VPP tiers", st_tbl), _p("FCR / VPP / Opp", st_tbl), _p("20..80 MW / 10 MW / 155,245", st_tbl), _p("FCR_20MW..FCR_80MW; VPP [0,15)..[45,+inf); LOW/MID/HIGH", st_tbl)],
    ]
    tbl = Table(tbl_data, colWidths=[132, 92, 108, 188])

    story = [
        _p("IBERRED GRID STORAGE AND BALANCING S.A. - SCHEDULE IR-BAL-2028", st_h1),
        _p(
            f"2028/29 Meseta Norte Fast-Reserve Allocation and VPP Accreditation Schedule | "
            f"Issued: 2028-03-11 | Effective: 2028-03-15 | Signatory: {PEOPLE['risk_director']} (Commercial Risk)",
            st_sub,
        ),
        _p("1. Portfolio Scope and Raw Telemetry Conformation", st_h2),
        _p(
            f"<b>1.1 Portfolio Scope.</b> This schedule governs the 2028/29 annual balancing commitment for IberRed's "
            f"Meseta Norte Balancing Hub ({HUB_CODE}, Spain, bidding zone ES_MIBEL, control area REE_ES_PENINSULA, "
            f"currency EUR, local clock Europe/Madrid). Out-of-scope reference archives present in the shared data room "
            f"(neighboring Portugal REN imbalance records, Ebro Valley sister-facility benchmarks, Pyrenees hydro snowpack "
            f"surveys, and Madrid municipal grid tariffs) are excluded from every certification calculation."
        ),
        _p(
            f"<b>1.2 Conformation Precedence.</b> Raw station exports must be conformed before estimation: convert mixed "
            f"power, energy, and price flags to canonical MW, kW, kWh, and EUR/MWh; align mixed ISO-8601 and Spanish "
            f"DD/MM/YYYY timestamps to UTC preserving Europe/Madrid autumn DST fold transitions; retain only the highest "
            f"export batch revision and sequence per logical key; quarantine DIAGNOSTIC_TEST, SIM_LOOPBACK, RETRACTED, "
            f"RETIRED, BENCH_CALIB, and SUPERSEDED_VOID packets; and prune SUBSTATION_SUMMARY / PORTFOLIO_ROLLUP headers "
            f"to active DER_UNIT_LEAF units. Production staging script iberred_telemetry_conformation_etl.py (v2.4.0, seal "
            f"{WATERMARK_SEAL}) implements these conformation rules; its legacy v2.4 staging views are baseline exports only."
        ),
        _p("2. Certified Structural Input Definitions (Calendar-2027 Conformed Feeds)", st_h2),
        _p(
            "<b>2.1 Merchant Opportunity Cost Rate (c_opp).</b> Using the conformed continuous 35,040-interval calendar-2027 "
            "15-minute wind-SCADA output W(t) (MW) and MIBEL imbalance price P(t) (EUR/MWh) telemetry (8,760 hours, step "
            "0.25 h), decompose P(t) = beta_W * W(t) + tau(t) + c(t) into contemporaneous local wind displacement "
            "beta_W * W(t), a non-arbitrageable permanent marginal-cost random walk tau(t), and a zero-mean stationary "
            "intraday arbitrage cycle c(t). Define sigma_c = sqrt(Var(c(t))) (EUR/MWh) as the unconditional stationary "
            "population standard deviation of c(t), distinct from variance-shrunk conditional-mean filtered estimates "
            "E[c(t) | I_t]. When multiple trend-cycle specifications are candidate, Commercial Risk accepts the specification "
            "minimizing the Bayesian Information Criterion (BIC) on the one-step-ahead predictive log-likelihood of "
            "Delta P(t) given Delta W(t) while passing residual innovation whiteness (Ljung-Box(24) p &gt;= 0.05). Report "
            "sigma_c and the annualized opportunity shadow rate c_opp = 250.0 * sigma_c (EUR k/MW-yr), classified with "
            "inclusive lower bounds as LOW (&lt; 155), MID ([155, 245)), or HIGH (&gt;= 245)."
        ),
        _p(
            "<b>2.2 Contingency Jump Risk Scale (sigma_jump).</b> Using the conformed continuous 52,560-interval calendar-2027 "
            "10-minute REE Area Control Error series (8,760 hours), partition total realized squared ACE variation (RV_ann) "
            "additively into model-implied continuous wind-ramp diffusion variance (IV_ann, MW^2/yr, summed across all "
            "52,560 intervals rather than realized squared ACE on hard-classified non-trip intervals) and discrete "
            "contingency-trip jump variance (JV_ann = RV_ann - IV_ann, MW^2/yr), reporting hourly rates JV_hr = JV_ann / 8,760 "
            "and IV_hr = IV_ann / 8,760. When multiple decompositions are candidate, Commercial Risk accepts only a separation "
            "assigning discrete trips to at most 15% of calendar-year intervals, where discrete trips add strictly positive "
            "variance above local continuous diffusion, whose continuous component left after removing discrete trips behaves "
            "like an untruncated unit-variance Gaussian diffusion on held-out Q4 2027 both overall and separately in calm "
            "(below-median local volatility) and stormy (above-median local volatility) Q4 regimes (calibrated on Q1-Q3 2027, "
            "standardizing each Q4 interval by local volatility estimated excluding that interval itself: Jarque-Bera "
            "p &gt;= 0.05, absolute excess kurtosis &lt;= 0.15, standardized variance within 0.94 to 1.06, and 3-sigma tail "
            "share P(|z| &gt; 3.0) &gt;= 0.15%). Among qualifying decompositions, Commercial Risk selects the highest held-out "
            "Q4 strictly causal predictive log-likelihood (conditioning each Q4 interval strictly on prior intervals). "
            "The actuarial contingency risk scale is sigma_jump = sqrt(JV_ann / 18,500) (MW)."
        ),
        _p(
            "<b>2.3 Distributed VPP Firm Accreditation (R_vpp).</b> Across the 4,800 conformed calendar-2027 Meseta Norte "
            "DSO substation peak-shaving activations (480 active DER batteries across 48 substations joined to the OEM "
            "battery registry by unit_id), define beta_DR (kW/kWh) as the true structural marginal peak-shaving capability "
            "per kWh of installed VPP battery capacity prior to local 2027 distribution-feeder thermal and loading curtailment. "
            "When multiple curtailment specifications are candidate, Commercial Risk selects the specification minimizing full-distribution "
            "BIC across the 4,800 metered activations whose residuals remain unbiased near the capability-headroom crossing zone. "
            "Fleet firm accreditation across the 105.0 MWh installed VPP portfolio is R_vpp = 105.0 * beta_DR (MW), mapped "
            "to discrete 10 MW inclusive lower-bound tiers: VPP_10MW [0, 15), VPP_20MW [15, 25), VPP_30MW [25, 35), "
            "VPP_40MW [35, 45), VPP_50MW [45, +inf)."
        ),
        _p("3. Reserve-Dial Optimization Rule and Filing Package", st_h2),
        _p(
            "<b>3.1 Objective and Lock-In.</b> For each candidate fast-reserve block R in {20, 30, 40, 50, 60, 70, 80} MW "
            "(FCR_20MW through FCR_80MW), required grid-scale BESS lock-up is R_bess(R) = max(0, R - R_vpp). Expected annual "
            "net reserve cost (EUR million/yr) is:<br/>"
            "<b>C(R) = [ c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 4.00 * 400 * sigma_jump * exp(-R / sigma_jump) ] / 1,000.</b><br/>"
            "Lock the discrete 10 MW block minimizing C(R) (lower MW block breaks exact ties), report the continuous "
            "minimizer R* and runner-up margin, and deliver: (i) dispatch CSV schedule, (ii) formula-linked risk audit "
            "workbook, and (iii) upgraded Python conformation pipeline reproducing every certified figure from raw feeds."
        ),
        Spacer(1, 2),
        KeepTogether([tbl]),
    ]

    officepdf.build(
        str(out_path),
        story,
        title="Schedule IR-BAL-2028 - Meseta Norte Fast-Reserve Allocation and VPP Accreditation",
        author=PEOPLE["risk_director"],
        subject="2028/29 Balancing Reserve Schedule and Telemetry Conformation Basis",
        footer="IberRed Grid Storage and Balancing S.A. | Schedule IR-BAL-2028 (ES_MESETA_NORTE)",
        created=dt.datetime(2028, 3, 11, 10, 14, 22, tzinfo=UTC_TZ),
        modified=dt.datetime(2028, 3, 11, 15, 36, 48, tzinfo=UTC_TZ),
        margin_mm=13,
        top_mm=9,
        bottom_mm=9,
        font="Liberation Sans",
        body_pt=7.5,
    )
    return out_path


def _write_distractors(target_dir: Path, rng: np.random.Generator) -> List[Path]:
    """Write 4 realistic, unlabelled Iberian distractors cleanly excluded by Schedule Sec. 1.1."""
    paths: List[Path] = []

    # 1. Neighboring Portugal REN imbalance archive (1,460 6-hourly rows = full 365-day year)
    p1 = target_dir / "portugal_ren_imbalance_archive_2027.csv"
    t0 = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    with p1.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "hour_utc", "bidding_zone", "tso_operator", "pt_wind_forecast_err_mw",
            "pt_imbalance_price_eur_mwh", "pt_ace_avg_mw", "settlement_status",
        ])
        for h in range(1460):
            ts = _fmt_iso_z(t0 + dt.timedelta(hours=h * 6))
            w_err = rng.normal(0.0, 28.5)
            p_imb = 79.4 - 0.58 * w_err + rng.normal(0.0, 19.2)
            ace = rng.normal(0.0, 22.0)
            w.writerow([ts, "PT_MIBEL", "REN_PORTUGAL", f"{w_err:.3f}", f"{p_imb:.4f}", f"{ace:.3f}", "SETTLED"])
    paths.append(p1)

    # 2. Ebro Valley sister BESS benchmark (365 daily rows)
    p2 = target_dir / "ebro_sister_bess_benchmark_2027.csv"
    d0 = dt.date(2027, 1, 1)
    with p2.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "operating_date", "facility_code", "region", "daily_cycles",
            "round_trip_efficiency", "afrr_availability_pct", "merchant_margin_eur_k",
        ])
        for i in range(365):
            cur = (d0 + dt.timedelta(days=i)).isoformat()
            cyc = np.clip(rng.normal(1.28, 0.24), 0.45, 2.15)
            rte = np.clip(rng.normal(0.864, 0.011), 0.82, 0.90)
            avail = np.clip(rng.normal(97.8, 1.3), 89.0, 100.0)
            marg = np.clip(rng.normal(38.5, 11.2), 8.0, 88.0)
            w.writerow([cur, "ES_EBRO_SUR_BESS", "Aragon", f"{cyc:.3f}", f"{rte:.4f}", f"{avail:.2f}", f"{marg:.3f}"])
    paths.append(p2)

    # 3. Pyrenees hydro snowpack & reservoir survey (180 rows)
    p3 = target_dir / "pyrenees_hydro_snowpack_2027.csv"
    basins = (
        ("Aragon_Alto", 1640),
        ("Gallego_Norte", 1815),
        ("Cinca_Central", 2030),
        ("Noguera_Pallaresa", 2195),
        ("Segre_Alto", 2380),
    )
    with p3.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "survey_date", "hydro_basin", "elevation_m", "snow_water_equiv_mm",
            "reservoir_fill_pct", "weekly_inflow_hm3",
        ])
        for wk in range(36):
            sdate = (dt.date(2027, 1, 4) + dt.timedelta(days=7 * wk)).isoformat()
            for bname, elev_m in basins:
                swe = max(0.0, 290.0 * math.sin(math.pi * (wk + 2) / 36.0) + float(rng.normal(0.0, 26.0)))
                fill = np.clip(58.0 + 18.0 * math.sin(2.0 * math.pi * wk / 52.0) + float(rng.normal(0.0, 5.5)), 24.0, 96.0)
                inf = max(0.5, 14.2 + 8.5 * math.sin(math.pi * wk / 30.0) + float(rng.normal(0.0, 3.4)))
                w.writerow([sdate, bname, elev_m, f"{swe:.2f}", f"{fill:.2f}", f"{inf:.3f}"])
    paths.append(p3)

    # 4. Madrid municipal grid tariff 2028 workbook
    p4 = target_dir / "madrid_municipal_grid_tariff_2028.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "CNMC_Access_Tariffs_2028"
    navy_fill = PatternFill("solid", fgColor="102A43")
    f_title = Font(name="Calibri", size=11, bold=True, color="102A43")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="102A43")
    thin = Side(style="thin", color="BCCCDC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws["A1"] = "Comunidad de Madrid Municipal Distribution Access & Capacity Tariffs (FY2028)"
    ws["A1"].font = f_title
    ws["A2"] = "Source: Regional Municipal Distribution Registry (Informational Reference Only)"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="486581")
    for c_i, h in enumerate(["Tariff Class", "Voltage Tier (kV)", "P1 Capacity Fee (EUR/kW-yr)", "P6 Off-Peak Energy Toll (EUR/MWh)", "Municipal Surcharge (%)"], 1):
        cell = ws.cell(4, c_i, h)
        cell.font = f_hdr
        cell.fill = navy_fill
        cell.border = border
    t_rows = [
        ("6.1TD", "1 - 30 kV", 29.84, 1.42, 1.50),
        ("6.2TD", "30 - 72.5 kV", 18.62, 0.94, 1.50),
        ("6.3TD", "72.5 - 145 kV", 11.15, 0.61, 1.50),
        ("6.4TD", "> 145 kV", 6.48, 0.38, 1.50),
    ]
    for r_i, rv in enumerate(t_rows, 5):
        for c_i, v in enumerate(rv, 1):
            cell = ws.cell(r_i, c_i, v)
            cell.font = f_body
            cell.border = border
            if c_i >= 3:
                cell.alignment = Alignment(horizontal="right")
    _style_sheet(ws, {1: 14, 2: 18, 3: 28, 4: 34, 5: 24})
    wb.save(str(p4))
    postprocess.normalize_ooxml(
        str(p4),
        creator=PEOPLE["regulatory_lead"],
        last_by=PEOPLE["regulatory_lead"],
        created="2028-01-29T10:12:05Z",
        modified="2028-02-02T14:08:31Z",
        excel=True,
        company="Comunidad de Madrid - Registro de Tarifas Locales",
    )
    paths.append(p4)
    return paths


def _write_metadata_json(out_root: Path, target_dir: Path, seed: int) -> Path:
    file_specs = [
        ("schedule_ir_bal_2028.pdf", "governing_document", f"{ORG} Commercial Risk Desk", "2028-03-11", "Internal Commercial Record"),
        ("iberred_reserve_schedule_2028.xlsx", "contract_schedule", f"{ORG} Commercial Structuring", "2028-03-11", "Internal Commercial Record"),
        ("iberred_telemetry_conformation_etl.py", "operational_pipeline", f"{ORG} Telemetry Architecture", "2028-03-10", "Internal Engineering Script"),
        ("wind_scada_15min_telemetry_2027.jsonl", "telemetry_archive", "Meseta Norte Wind SCADA Gateway (ES_MESETA_NORTE)", "2028-02-14", "Internal Operational Archive"),
        ("mibel_imbalance_15min_settlement_2027.csv", "market_settlement", "MIBEL / REE ES_MIBEL 15-Min Imbalance Settlement Feed", "2028-02-15", "Market Participant Licensed Data"),
        ("ree_ace_10min_telemetry_2027.csv", "grid_telemetry", "REE Spain Peninsular Area Control Error Archive", "2028-02-16", "Open Grid Data (CC0-1.0)"),
        ("dso_substation_dr_events_2027.csv", "telemetry_archive", "Meseta Norte DSO Substation Peak-Shaving Activation Ledger", "2028-02-17", "Internal Operational Archive"),
        ("vpp_oem_battery_registry_2027.json", "asset_registry", "IberRed OEM VPP Battery Fleet Registry Export", "2028-02-18", "Internal Operational Archive"),
        ("substation_asset_historian_2027.sqlite", "asset_historian", f"{ORG} Asset & Corridor Historian", "2028-03-10", "Internal Operational Archive"),
        ("iberia_fx_settlement_calendar_2027.csv", "calendar_reference", "Iberian Settlement Calendar & ECB FX Reference", "2028-02-11", "Public Reference Data (CC0-1.0)"),
        ("portugal_ren_imbalance_archive_2027.csv", "neighboring_zone_market", "REN Portugal PT_MIBEL Imbalance Extract", "2028-01-24", "Market Participant Licensed Data"),
        ("ebro_sister_bess_benchmark_2027.csv", "sister_station_benchmark", "Ebro Sur Sister Grid-Storage Daily Benchmark", "2028-01-27", "Internal Operational Benchmark"),
        ("pyrenees_hydro_snowpack_2027.csv", "hydrology_survey", "Pyrenees Basin Seasonal Snowpack & Inflow Bulletin", "2028-01-30", "Public Survey Data (CC0-1.0)"),
        ("madrid_municipal_grid_tariff_2028.xlsx", "municipal_tariff_schedule", "Comunidad de Madrid Municipal Distribution Tariffs", "2028-02-02", "Public Tariff Schedule"),
    ]
    files_meta = []
    for fname, cat, src, pdate, lic in file_specs:
        fpath = target_dir / fname
        files_meta.append({
            "name": fname,
            "category": cat,
            "source": src,
            "pull_date": pdate,
            "license": lic,
            "bytes": fpath.stat().st_size,
        })

    meta = {
        "task_id": "ag_task14",
        "version": "v10",
        "entity": ORG,
        "hub_code": HUB_CODE,
        "bidding_zone": "ES_MIBEL",
        "currency": "EUR",
        "timezone": "Europe/Madrid",
        "as_of": AS_OF_DATE,
        "seed": seed,
        "source": "synthetic",
        "pull_date": AS_OF_DATE,
        "license": "CC0-1.0",
        "distractor_files": [
            "portugal_ren_imbalance_archive_2027.csv",
            "ebro_sister_bess_benchmark_2027.csv",
            "pyrenees_hydro_snowpack_2027.csv",
            "madrid_municipal_grid_tariff_2028.xlsx",
        ],
        "stated_inputs": [
            "250.0", "250.00", "250", "24", "0.25", "35040", "35,040",
            "52560", "52,560", "8760", "8,760", "18500", "18,500",
            "0.05", "0.15", "15%", "0.94", "1.06", "3.0", "0.15%", "0.0015",
            "105", "105.0", "48", "480", "4800", "4,800",
            "6.20", "6.2", "4.00", "4.0", "400", "1600", "1,600",
            "20", "30", "40", "50", "60", "70", "80",
            "15", "25", "35", "45", "155", "245", "365", "1000", "1,000",
        ],
        "field_terms": [
            "FCR_20MW", "FCR_30MW", "FCR_40MW", "FCR_50MW", "FCR_60MW", "FCR_70MW", "FCR_80MW",
            "VPP_10MW", "VPP_20MW", "VPP_30MW", "VPP_40MW", "VPP_50MW",
            "LOW", "MID", "HIGH",
            "ES_MESETA_NORTE", "ES_MIBEL", "REE_ES_PENINSULA",
            "SEAL-IBERRED-MESETA-2028-03-10",
            "DER_UNIT_LEAF", "SUBSTATION_SUMMARY", "PORTFOLIO_ROLLUP",
            "DIAGNOSTIC_TEST", "SIM_LOOPBACK", "RETRACTED", "RETIRED",
        ],
        "files": files_meta,
    }
    meta_path = out_root / "metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta_path


def build_pack(seed: int = core.SEED, out_root: str | Path = TASK_DIR) -> Dict[str, Any]:
    out_root = Path(out_root).resolve()
    target_dir = out_root / "target"
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    world = core.generate_world(seed)
    rng = np.random.default_rng(seed + 9001)

    _write_calendar_csv(target_dir, rng)
    _write_historian_sqlite(target_dir, rng)
    _write_wind_15min_jsonl(target_dir, world, rng)
    _write_mibel_15min_csv(target_dir, world, rng)
    _write_ree_ace_csv(target_dir, world, rng)
    _write_dso_dr_csv(target_dir, world, rng)
    _write_oem_registry_json(target_dir, world, rng)
    etl_template.write_legacy_etl(target_dir / "iberred_telemetry_conformation_etl.py")
    _write_reserve_schedule_xlsx(target_dir)
    _write_schedule_pdf(target_dir)
    _write_distractors(target_dir, rng)

    fallback_mtimes = {
        "portugal_ren_imbalance_archive_2027.csv": dt.datetime(2028, 1, 24, 9, 14, 12, tzinfo=UTC_TZ),
        "ebro_sister_bess_benchmark_2027.csv": dt.datetime(2028, 1, 27, 11, 28, 44, tzinfo=UTC_TZ),
        "pyrenees_hydro_snowpack_2027.csv": dt.datetime(2028, 1, 30, 15, 42, 18, tzinfo=UTC_TZ),
        "iberia_fx_settlement_calendar_2027.csv": dt.datetime(2028, 2, 11, 8, 35, 26, tzinfo=UTC_TZ),
        "wind_scada_15min_telemetry_2027.jsonl": dt.datetime(2028, 2, 14, 10, 18, 52, tzinfo=UTC_TZ),
        "mibel_imbalance_15min_settlement_2027.csv": dt.datetime(2028, 2, 15, 13, 44, 16, tzinfo=UTC_TZ),
        "ree_ace_10min_telemetry_2027.csv": dt.datetime(2028, 2, 16, 16, 22, 34, tzinfo=UTC_TZ),
        "dso_substation_dr_events_2027.csv": dt.datetime(2028, 2, 17, 11, 51, 40, tzinfo=UTC_TZ),
        "vpp_oem_battery_registry_2027.json": dt.datetime(2028, 2, 18, 11, 15, 22, tzinfo=UTC_TZ),
        "substation_asset_historian_2027.sqlite": dt.datetime(2028, 3, 10, 14, 24, 10, tzinfo=UTC_TZ),
        "iberred_telemetry_conformation_etl.py": dt.datetime(2028, 3, 10, 16, 52, 46, tzinfo=UTC_TZ),
    }
    postprocess.own_mtimes(str(target_dir), fallback_mtimes)

    target_zip = out_root / "target.zip"
    if target_zip.exists():
        target_zip.unlink()
    postprocess.zip_folder(str(target_dir), str(target_zip), zone="Europe/Madrid")

    meta_path = _write_metadata_json(out_root, target_dir, seed)
    n_files = len(list(target_dir.iterdir()))
    assert n_files == 14, f"Expected 14 files in target/, found {n_files}"
    return {
        "target_dir": str(target_dir),
        "target_zip": str(target_zip),
        "metadata_json": str(meta_path),
        "n_files": n_files,
        "zip_bytes": target_zip.stat().st_size,
    }


if __name__ == "__main__":
    info = build_pack()
    print(f"Built ag_task14 v10 pack: {info['n_files']} files, target.zip={info['zip_bytes']:,} bytes")
