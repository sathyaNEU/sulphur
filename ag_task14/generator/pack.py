#!/usr/bin/env python3
"""
ag_task14 v7 -- Input Pack Generator
IberRed Grid Storage and Balancing S.A. (Meseta Norte Balancing Hub, Spain / MIBEL / REE)
As-of: 2028-03-15 | Seed: 147028 | Currency: EUR | Timezone: Europe/Madrid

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
import shutil
import sqlite3
import sys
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
    "MESETA_NORTE_400KV",
    "DUERO_EOLO_220KV",
    "TIERRA_CAMPOS_220KV",
    "PALENCIA_SUR_400KV",
)
# Exact shift-invariant physical offset for DSO & OEM premise attributes:
# guarantees strictly positive MWh/kW everywhere and summer_base < avg_load < winter_peak
# while keeping (K_dso - K_oem) and Var(K_oem) mathematically identical.
K_SHIFT = (160.0, 28.0, 10.0)


def _fmt_iso_z(d_utc: dt.datetime, subsecond: bool = False) -> str:
    d = d_utc.astimezone(UTC_TZ)
    if subsecond:
        return d.strftime("%Y-%m-%dT%H:%M:%S.") + f"{d.microsecond:06d}Z"
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def _fmt_madrid_iso(d_utc: dt.datetime, subsecond: bool = False) -> Tuple[str, int]:
    d_loc = d_utc.astimezone(MADRID_TZ)
    off = d_loc.utcoffset() or dt.timedelta(hours=1)
    hrs = int(off.total_seconds() // 3600)
    sign = "+" if hrs >= 0 else "-"
    off_s = f"{sign}{abs(hrs):02d}:00"
    if subsecond:
        ts = d_loc.strftime("%Y-%m-%dT%H:%M:%S.") + f"{d_loc.microsecond:06d}{off_s}"
    else:
        ts = d_loc.strftime("%Y-%m-%dT%H:%M:%S") + off_s
    return ts, int(d_loc.fold)


def _fmt_madrid_naive_fold(d_utc: dt.datetime, subsecond: bool = False) -> Tuple[str, int]:
    """Emit naive local Europe/Madrid clock string + explicit dst_fold flag for October autumn fold."""
    d_loc = d_utc.astimezone(MADRID_TZ)
    if subsecond:
        ts = d_loc.strftime("%Y-%m-%dT%H:%M:%S.") + f"{d_loc.microsecond:06d}"
    else:
        ts = d_loc.strftime("%Y-%m-%dT%H:%M:%S")
    return ts, int(d_loc.fold)


def _fmt_spanish_local(d_utc: dt.datetime, subsecond: bool = False) -> Tuple[str, int]:
    d_loc = d_utc.astimezone(MADRID_TZ)
    off = d_loc.utcoffset() or dt.timedelta(hours=1)
    tz_tag = "CEST" if int(off.total_seconds() // 3600) == 2 else "CET"
    if subsecond:
        ts = d_loc.strftime("%d/%m/%Y %H:%M:%S.") + f"{d_loc.microsecond:06d} {tz_tag}"
    else:
        ts = d_loc.strftime("%d/%m/%Y %H:%M:%S ") + tz_tag
    return ts, int(d_loc.fold)


def _is_oct_fold_window(d_utc: dt.datetime) -> bool:
    """2027-10-31 00:00:00Z .. 01:59:59.999999Z covers Madrid 02:00..03:00 CEST (fold=0) & CET (fold=1)."""
    return (
        d_utc.year == 2027
        and d_utc.month == 10
        and d_utc.day == 31
        and d_utc.hour in (0, 1)
    )


def _session_starts_utc(rng: np.random.Generator) -> List[dt.datetime]:
    """36 active 12h high-wind sessions across 2027 with natural synoptic spacing; session 29 spans Oct 31 DST fold."""
    base = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    starts: List[dt.datetime] = []
    for sid in range(core.S1_N_SESSIONS):
        if sid == 29:
            starts.append(dt.datetime(2027, 10, 30, 22, 0, 0, tzinfo=UTC_TZ))
        else:
            day_off = 3 + 10 * sid + int(rng.integers(-2, 3))
            day_off = max(1, min(362, day_off))
            hr_off = int(rng.integers(3, 12))
            starts.append(base + dt.timedelta(days=day_off, hours=hr_off))
    return starts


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


def _write_historian_sqlite(
    target_dir: Path,
    world: dict,
    sess_starts: List[dt.datetime],
    rng: np.random.Generator,
) -> Path:
    db_path = target_dir / "substation_asset_historian_2027.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE session_calendar (
                session_id INTEGER PRIMARY KEY,
                session_code TEXT UNIQUE NOT NULL,
                hub_code TEXT NOT NULL,
                start_utc TEXT NOT NULL,
                end_utc TEXT NOT NULL,
                start_epoch_utc REAL NOT NULL,
                duration_hrs REAL NOT NULL,
                corridor_name TEXT NOT NULL,
                regime_tag TEXT NOT NULL
            );
            CREATE TABLE substations (
                block_id INTEGER PRIMARY KEY,
                substation_code TEXT UNIQUE NOT NULL,
                hub_code TEXT NOT NULL,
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

        # 36 high-wind operating sessions
        for sid, s_start in enumerate(sess_starts):
            s_end = s_start + dt.timedelta(hours=core.S1_SESSION_HRS)
            corr = CORRIDORS[int(rng.integers(0, len(CORRIDORS)))]
            reg = "HIGH_WIND_SYNOPTIC" if float(rng.random()) < 0.68 else "FRONTAL_RAMP"
            cur.execute(
                "INSERT INTO session_calendar VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    sid,
                    f"SES_2027_{sid + 1:02d}",
                    HUB_CODE,
                    _fmt_iso_z(s_start, subsecond=False),
                    _fmt_iso_z(s_end, subsecond=False),
                    float(s_start.timestamp()),
                    float(core.S1_SESSION_HRS),
                    corr,
                    reg,
                ),
            )

        # 480 anonymized Meseta Norte substations (natural non-cyclic attribute draws)
        kv_choices = (20, 45, 66)
        for b in world["s3"]["blocks"]:
            bid = int(b["block_id"])
            sub_code = f"SUB_MN_{bid + 1:03d}"
            prov = PROVINCES[int(rng.integers(0, len(PROVINCES)))]
            kv = int(kv_choices[int(rng.choice([0, 1, 2], p=[0.46, 0.34, 0.20]))])
            fgrp = f"MN_GRP_{int(rng.integers(1, 17)):02d}"
            yr = int(rng.integers(2015, 2027))
            cur.execute(
                "INSERT INTO substations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (bid, sub_code, HUB_CODE, prov, kv, fgrp, int(b["m"]), yr),
            )

        # Watermark audit trail (superseded seals + active 2028-03-10 seal)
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

        # 144 realistic field patrol notes (zero analytical hints, season-neutral remarks)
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
            sub_idx = int(rng.integers(0, 480))
            pdate = d0 + dt.timedelta(days=int(rng.integers(0, 345)))
            cur.execute(
                "INSERT INTO field_patrol_notes VALUES (?, ?, ?, ?, ?)",
                (
                    nid,
                    f"SUB_MN_{sub_idx + 1:03d}",
                    pdate.isoformat(),
                    inspectors[int(rng.integers(0, len(inspectors)))],
                    remarks[int(rng.integers(0, len(remarks)))],
                ),
            )

        conn.commit()
    finally:
        conn.close()
    return db_path


def _exact_session_microseconds(t_hrs: np.ndarray) -> np.ndarray:
    """Convert session-relative hours to strictly increasing integer microseconds (guards rare <1us collision)."""
    us = np.rint(t_hrs * 3600.0 * 1_000_000.0).astype(np.int64)
    for i in range(1, len(us)):
        if us[i] <= us[i - 1]:
            us[i] = us[i - 1] + 1
    return us


def _write_wind_jsonl(
    target_dir: Path,
    world: dict,
    sess_starts: List[dt.datetime],
    rng: np.random.Generator,
) -> Path:
    out_path = target_dir / "wind_scada_async_events_2027.jsonl"
    records: List[dict] = []

    for s in world["s1"]["sessions"]:
        sid = int(s["session_id"])
        s_code = f"SES_2027_{sid + 1:02d}"
        s_start = sess_starts[sid]
        tw_us = _exact_session_microseconds(s["tw"])
        W = s["W"]
        sess_recs: List[dict] = []

        for idx in range(len(tw_us)):
            d_utc = s_start + dt.timedelta(microseconds=int(tw_us[idx]))
            w_val = float(W[idx])
            uid = f"WSC_{sid:02d}_{idx:05d}"

            # Choose timestamp format (force naive local fold during Oct 31 00:00Z..02:00Z!)
            if _is_oct_fold_window(d_utc):
                ts_str, fold_val = _fmt_madrid_naive_fold(d_utc, subsecond=True)
            else:
                u_ts = float(rng.random())
                if u_ts < 0.06:
                    ts_str, fold_val = _fmt_spanish_local(d_utc, subsecond=True)
                elif u_ts < 0.18:
                    ts_str, fold_val = _fmt_madrid_iso(d_utc, subsecond=True)
                else:
                    ts_str, fold_val = _fmt_iso_z(d_utc, subsecond=True), 0

            # ~18% reported in kW
            use_kw = float(rng.random()) < 0.18
            val_out = round(w_val * 1000.0, 3) if use_kw else round(w_val, 6)
            unit_out = "KW" if use_kw else "MW"
            win_batch = "EXP-2027Q4-R2"
            win_seq = 20000 + idx

            sess_recs.append({
                "envelope": {
                    "event_uid": uid,
                    "hub_code": HUB_CODE,
                    "session_code": s_code,
                    "export_batch_rev": win_batch,
                    "gateway_seq": win_seq,
                    "record_status": "VALID",
                },
                "telemetry": {
                    "event_ts": ts_str,
                    "dst_fold": fold_val,
                    "wind_output_val": val_out,
                    "power_unit": unit_out,
                    "scada_bus": f"RTU_MN_{(idx % 6) + 1:02d}",
                },
            })

            # ~8.5% superseded earlier revision (perturbed raw wind value so unsealed run leaks duplicates!)
            if float(rng.random()) < 0.085:
                pert_w = w_val + float(rng.normal(0.0, 4.5))
                sess_recs.append({
                    "envelope": {
                        "event_uid": uid,
                        "hub_code": HUB_CODE,
                        "session_code": s_code,
                        "export_batch_rev": "EXP-2027Q2-R1",
                        "gateway_seq": 10000 + idx,
                        "record_status": "AMENDED",
                    },
                    "telemetry": {
                        "event_ts": _fmt_iso_z(d_utc, subsecond=True),
                        "dst_fold": 0,
                        "wind_output_val": round(pert_w, 6),
                        "power_unit": "MW",
                        "scada_bus": f"RTU_MN_{(idx % 6) + 1:02d}",
                    },
                })

        # ~1.8% quarantined diagnostic/loopback/retracted packets per session
        n_diag = max(12, int(round(0.018 * len(tw_us))))
        for d_i in range(n_diag):
            us_off = int(rng.integers(10_000_000, int(core.S1_SESSION_HRS * 3600 * 1_000_000) - 10_000_000))
            d_utc = s_start + dt.timedelta(microseconds=us_off)
            st_lbl = ("DIAGNOSTIC_TEST", "SIM_LOOPBACK", "RETRACTED")[d_i % 3]
            sess_recs.append({
                "envelope": {
                    "event_uid": f"WSC_DIAG_{sid:02d}_{d_i:04d}",
                    "hub_code": HUB_CODE,
                    "session_code": s_code,
                    "export_batch_rev": "EXP-2027Q4-R2",
                    "gateway_seq": 90000 + d_i,
                    "record_status": st_lbl,
                },
                "telemetry": {
                    "event_ts": _fmt_iso_z(d_utc, subsecond=True),
                    "dst_fold": 0,
                    "wind_output_val": round(float(rng.uniform(310.0, 490.0)), 4),
                    "power_unit": "MW",
                    "scada_bus": "RTU_TEST_BENCH",
                },
            })

        # Deterministic in-session shuffle so revisions & tombstones are interleaved naturally
        perm = rng.permutation(len(sess_recs))
        for p_idx in perm:
            records.append(sess_recs[int(p_idx)])

    with out_path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
    return out_path


def _write_mibel_price_csv(
    target_dir: Path,
    world: dict,
    sess_starts: List[dt.datetime],
    rng: np.random.Generator,
) -> Path:
    out_path = target_dir / "mibel_imbalance_price_ticks_2027.csv"
    cols = [
        "tick_uid", "bidding_zone", "session_code", "tick_ts", "dst_fold",
        "imbalance_price_val", "price_unit", "export_batch_rev", "feed_seq", "tick_status",
    ]
    rows: List[dict] = []

    for s in world["s1"]["sessions"]:
        sid = int(s["session_id"])
        s_code = f"SES_2027_{sid + 1:02d}"
        s_start = sess_starts[sid]
        tp_us = _exact_session_microseconds(s["tp"])
        P = s["P"]
        sess_rows: List[dict] = []

        for idx in range(len(tp_us)):
            d_utc = s_start + dt.timedelta(microseconds=int(tp_us[idx]))
            p_val = float(P[idx])
            uid = f"MBL_{sid:02d}_{idx:05d}"

            if _is_oct_fold_window(d_utc):
                ts_str, fold_val = _fmt_madrid_naive_fold(d_utc, subsecond=True)
            else:
                u_ts = float(rng.random())
                if u_ts < 0.06:
                    ts_str, fold_val = _fmt_spanish_local(d_utc, subsecond=True)
                elif u_ts < 0.18:
                    ts_str, fold_val = _fmt_madrid_iso(d_utc, subsecond=True)
                else:
                    ts_str, fold_val = _fmt_iso_z(d_utc, subsecond=True), 0

            use_ceur = float(rng.random()) < 0.20
            val_out = f"{p_val * 100.0:.4f}" if use_ceur else f"{p_val:.6f}"
            unit_out = "CEUR/MWH" if use_ceur else "EUR/MWH"

            sess_rows.append({
                "tick_uid": uid,
                "bidding_zone": "ES_MIBEL",
                "session_code": s_code,
                "tick_ts": ts_str,
                "dst_fold": fold_val,
                "imbalance_price_val": val_out,
                "price_unit": unit_out,
                "export_batch_rev": "EXP-2027Q4-R3",
                "feed_seq": 30000 + idx,
                "tick_status": "SETTLED",
            })

            if float(rng.random()) < 0.085:
                pert_p = p_val + float(rng.normal(0.0, 6.5))
                sess_rows.append({
                    "tick_uid": uid,
                    "bidding_zone": "ES_MIBEL",
                    "session_code": s_code,
                    "tick_ts": _fmt_iso_z(d_utc, subsecond=True),
                    "dst_fold": 0,
                    "imbalance_price_val": f"{pert_p:.6f}",
                    "price_unit": "EUR/MWH",
                    "export_batch_rev": "EXP-2027Q1-R1",
                    "feed_seq": 10000 + idx,
                    "tick_status": "AMENDED",
                })

        n_diag = max(10, int(round(0.018 * len(tp_us))))
        for d_i in range(n_diag):
            us_off = int(rng.integers(10_000_000, int(core.S1_SESSION_HRS * 3600 * 1_000_000) - 10_000_000))
            d_utc = s_start + dt.timedelta(microseconds=us_off)
            st_lbl = ("RETRACTED", "DIAGNOSTIC_TEST", "BENCH_CALIB")[d_i % 3]
            sess_rows.append({
                "tick_uid": f"MBL_DIAG_{sid:02d}_{d_i:04d}",
                "bidding_zone": "ES_MIBEL",
                "session_code": s_code,
                "tick_ts": _fmt_iso_z(d_utc, subsecond=True),
                "dst_fold": 0,
                "imbalance_price_val": f"{float(rng.uniform(-160.0, -45.0)):.4f}",
                "price_unit": "EUR/MWH",
                "export_batch_rev": "EXP-2027Q4-R3",
                "feed_seq": 95000 + d_i,
                "tick_status": st_lbl,
            })

        perm = rng.permutation(len(sess_rows))
        for p_idx in perm:
            rows.append(sess_rows[int(p_idx)])

    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return out_path


def _write_ree_ace_csv(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "ree_ace_10min_telemetry_2027.csv"
    cols = [
        "control_area", "interval_ts", "dst_fold", "ace_delta_val", "power_unit",
        "freq_dev_mhz", "corridor_wind_mw", "export_batch_rev", "rtu_seq", "packet_status",
    ]
    r_ace = world["s2"]["r_ace"]
    n = len(r_ace)
    t0 = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)

    # Independent realistic corridor wind generation trace (zero leakage of latent sigma_t!)
    wind_cor = np.empty(n, dtype=float)
    w_state = 0.0
    eps_w = rng.normal(0.0, 22.0, n)
    t_arr = np.arange(n, dtype=float)
    seas = 460.0 + 135.0 * np.cos(2.0 * math.pi * t_arr / n) + 55.0 * np.sin(2.0 * math.pi * t_arr / 144.0)
    for i in range(n):
        w_state = 0.985 * w_state + eps_w[i]
        wind_cor[i] = float(np.clip(seas[i] + w_state, 65.0, 1180.0))

    freq_noise = rng.normal(0.0, 32.0, n)
    rows: List[dict] = []

    # Pre-select ~1.6% quarantined diagnostic/loopback ticks and interleave chronologically
    n_diag = 840
    diag_ticks = rng.choice(n, size=n_diag, replace=False)
    diag_by_tick: Dict[int, Tuple[int, str, float, float]] = {}
    for d_i, tick_i in enumerate(diag_ticks):
        st_lbl = ("DIAGNOSTIC_TEST", "SIM_LOOPBACK", "RETRACTED")[int(rng.integers(0, 3))]
        spike = float(rng.choice([-1.0, 1.0]) * rng.uniform(95.0, 165.0))
        f_diag = -0.82 * spike + float(rng.normal(0.0, 28.0))
        diag_by_tick[int(tick_i)] = (d_i, st_lbl, spike, f_diag)

    for idx in range(n):
        d_utc = t0 + dt.timedelta(minutes=10 * idx)
        ace_mw = float(r_ace[idx])
        freq_mhz = -0.82 * ace_mw + float(freq_noise[idx])
        cw_mw = float(wind_cor[idx])

        # Force naive Europe/Madrid local clock with explicit dst_fold during Oct 31 00:00Z..01:50Z
        if _is_oct_fold_window(d_utc):
            ts_str, fold_val = _fmt_madrid_naive_fold(d_utc, subsecond=False)
        else:
            u_ts = float(rng.random())
            if u_ts < 0.05:
                ts_str, fold_val = _fmt_spanish_local(d_utc, subsecond=False)
            elif u_ts < 0.14:
                ts_str, fold_val = _fmt_madrid_iso(d_utc, subsecond=False)
            else:
                ts_str, fold_val = _fmt_iso_z(d_utc, subsecond=False), 0

        use_kw = float(rng.random()) < 0.15
        val_out = f"{ace_mw * 1000.0:.3f}" if use_kw else f"{ace_mw:.6f}"
        unit_out = "KW" if use_kw else "MW"

        rows.append({
            "control_area": "REE_ES_PENINSULA",
            "interval_ts": ts_str,
            "dst_fold": fold_val,
            "ace_delta_val": val_out,
            "power_unit": unit_out,
            "freq_dev_mhz": f"{freq_mhz:.4f}",
            "corridor_wind_mw": f"{cw_mw:.3f}",
            "export_batch_rev": "EXP-2027Q4-R3",
            "rtu_seq": 60000 + idx,
            "packet_status": "FINAL",
        })

        # ~4.0% superseded earlier revision
        if float(rng.random()) < 0.040:
            pert_ace = ace_mw + float(rng.normal(0.0, 8.5))
            rows.append({
                "control_area": "REE_ES_PENINSULA",
                "interval_ts": _fmt_iso_z(d_utc, subsecond=False),
                "dst_fold": 0,
                "ace_delta_val": f"{pert_ace:.6f}",
                "power_unit": "MW",
                "freq_dev_mhz": f"{freq_mhz:.4f}",
                "corridor_wind_mw": f"{cw_mw:.3f}",
                "export_batch_rev": "EXP-2027Q2-R1",
                "rtu_seq": 10000 + idx,
                "packet_status": "AMENDED",
            })

        # Chronologically interleaved quarantined diagnostic/loopback packet (large spike if seal removed!)
        if idx in diag_by_tick:
            d_i, st_lbl, spike, f_diag = diag_by_tick[idx]
            rows.append({
                "control_area": "REE_ES_PENINSULA",
                "interval_ts": _fmt_iso_z(d_utc, subsecond=False),
                "dst_fold": 0,
                "ace_delta_val": f"{spike:.6f}",
                "power_unit": "MW",
                "freq_dev_mhz": f"{f_diag:.4f}",
                "corridor_wind_mw": f"{cw_mw:.3f}",
                "export_batch_rev": "EXP-2027Q4-R3",
                "rtu_seq": 140000 + d_i,
                "packet_status": st_lbl,
            })

    # Deterministic chunked interleave (keep broadly chronological like real export dumps with backfills)
    chunk = 400
    final_rows: List[dict] = []
    for start in range(0, len(rows), chunk):
        blk = rows[start:start + chunk]
        perm = rng.permutation(len(blk))
        for p in perm:
            final_rows.append(blk[int(p)])

    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(final_rows)
    return out_path


def _write_dso_dr_csv(target_dir: Path, world: dict, rng: np.random.Generator) -> Path:
    out_path = target_dir / "dso_substation_dr_events_2027.csv"
    cols = [
        "substation_code", "dso_anon_token", "peak_shave_response_val", "response_unit",
        "dso_annual_billed_mwh", "dso_winter_peak_val", "peak_unit", "dso_summer_base_kw",
        "export_batch_rev", "ledger_seq", "audit_status",
    ]
    rows: List[dict] = []
    seq_ctr = 5000

    for b in world["s3"]["blocks"]:
        bid = int(b["block_id"])
        sub_code = f"SUB_MN_{bid + 1:03d}"
        m = int(b["m"])
        Y = b["Y_dso"]
        Kd = b["K_dso"]

        for i in range(m):
            tok = f"DSO_MN_{bid + 1:03d}_P{i + 1:02d}"
            y_kw = float(Y[i])
            k_ann = float(Kd[i, 0]) + K_SHIFT[0]
            k_win = float(Kd[i, 1]) + K_SHIFT[1]
            k_sum = float(Kd[i, 2]) + K_SHIFT[2]
            seq_ctr += 1

            use_w_resp = float(rng.random()) < 0.15
            use_w_peak = float(rng.random()) < 0.12
            rows.append({
                "substation_code": sub_code,
                "dso_anon_token": tok,
                "peak_shave_response_val": f"{y_kw * 1000.0:.3f}" if use_w_resp else f"{y_kw:.6f}",
                "response_unit": "W" if use_w_resp else "KW",
                "dso_annual_billed_mwh": f"{k_ann:.6f}",
                "dso_winter_peak_val": f"{k_win * 1000.0:.3f}" if use_w_peak else f"{k_win:.6f}",
                "peak_unit": "W" if use_w_peak else "KW",
                "dso_summer_base_kw": f"{k_sum:.6f}",
                "export_batch_rev": "EXP-2027Q4-R2",
                "ledger_seq": 20000 + seq_ctr,
                "audit_status": "FINAL",
            })

            # ~6% superseded earlier revision
            if float(rng.random()) < 0.06:
                rows.append({
                    "substation_code": sub_code,
                    "dso_anon_token": tok,
                    "peak_shave_response_val": f"{y_kw + float(rng.normal(0.0, 2.2)):.6f}",
                    "response_unit": "KW",
                    "dso_annual_billed_mwh": f"{k_ann:.6f}",
                    "dso_winter_peak_val": f"{k_win:.6f}",
                    "peak_unit": "KW",
                    "dso_summer_base_kw": f"{k_sum:.6f}",
                    "export_batch_rev": "EXP-2027Q3-R1",
                    "ledger_seq": 5000 + seq_ctr,
                    "audit_status": "AMENDED",
                })

        # ~12% of blocks carry a retracted/diagnostic test meter record
        if float(rng.random()) < 0.125:
            st_lbl = "RETRACTED" if float(rng.random()) < 0.50 else "DIAGNOSTIC_TEST"
            rows.append({
                "substation_code": sub_code,
                "dso_anon_token": f"DSO_MN_{bid + 1:03d}_DIAG",
                "peak_shave_response_val": f"{float(rng.uniform(28.0, 48.0)):.6f}",
                "response_unit": "KW",
                "dso_annual_billed_mwh": f"{float(rng.uniform(162.0, 184.0)):.6f}",
                "dso_winter_peak_val": f"{float(rng.uniform(31.0, 43.0)):.6f}",
                "peak_unit": "KW",
                "dso_summer_base_kw": f"{float(rng.uniform(10.5, 17.5)):.6f}",
                "export_batch_rev": "EXP-2027Q4-R2",
                "ledger_seq": 80000 + bid,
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
    exports: List[dict] = []
    seq_ctr = 3000

    for b in world["s3"]["blocks"]:
        bid = int(b["block_id"])
        sub_code = f"SUB_MN_{bid + 1:03d}"
        m = int(b["m"])
        Xo = b["X_oem"]
        Ko = b["K_oem"]
        recs: List[dict] = []

        # 1 parent SUBSTATION_SUMMARY roll-up node per block (pruned when hierarchy_fold_armed is True!)
        recs.append({
            "node_level": "SUBSTATION_SUMMARY",
            "oem_unit_token": f"OEM_SUM_{bid + 1:03d}",
            "asset_status": "ACTIVE",
            "export_batch_rev": "EXP-2027Q4-R2",
            "registry_seq": 9000 + bid,
            "battery_spec": {
                "installed_capacity_val": round(float(np.sum(Xo)), 6),
                "capacity_unit": "KWH",
                "chemistry": "LFP_AGGREGATE",
            },
            "premise_profile": {
                "oem_annual_billed_mwh": round(float(np.mean(Ko[:, 0])) + K_SHIFT[0], 6),
                "oem_winter_peak_kw": round(float(np.mean(Ko[:, 1])) + K_SHIFT[1], 6),
                "oem_summer_base_kw": round(float(np.mean(Ko[:, 2])) + K_SHIFT[2], 6),
            },
        })

        for j in range(m):
            tok = f"OEM_MN_{bid + 1:03d}_U{j + 1:02d}"
            cap_kwh = float(Xo[j])
            k_ann = float(Ko[j, 0]) + K_SHIFT[0]
            k_win = float(Ko[j, 1]) + K_SHIFT[1]
            k_sum = float(Ko[j, 2]) + K_SHIFT[2]
            seq_ctr += 1

            use_wh = float(rng.random()) < 0.15
            chem = "LFP" if float(rng.random()) < 0.62 else "NMC"
            recs.append({
                "node_level": "DER_UNIT_LEAF",
                "oem_unit_token": tok,
                "asset_status": "ACTIVE",
                "export_batch_rev": "EXP-2027Q4-R2",
                "registry_seq": 30000 + seq_ctr,
                "battery_spec": {
                    "installed_capacity_val": round(cap_kwh * 1000.0, 3) if use_wh else round(cap_kwh, 6),
                    "capacity_unit": "WH" if use_wh else "KWH",
                    "chemistry": chem,
                },
                "premise_profile": {
                    "oem_annual_billed_mwh": round(k_ann, 6),
                    "oem_winter_peak_kw": round(k_win, 6),
                    "oem_summer_base_kw": round(k_sum, 6),
                },
            })

            # ~6% superseded earlier revision
            if float(rng.random()) < 0.06:
                recs.append({
                    "node_level": "DER_UNIT_LEAF",
                    "oem_unit_token": tok,
                    "asset_status": "AMENDED",
                    "export_batch_rev": "EXP-2027Q2-R1",
                    "registry_seq": 5000 + seq_ctr,
                    "battery_spec": {
                        "installed_capacity_val": round(max(4.0, cap_kwh + float(rng.normal(0.0, 3.0))), 6),
                        "capacity_unit": "KWH",
                        "chemistry": chem,
                    },
                    "premise_profile": {
                        "oem_annual_billed_mwh": round(k_ann, 6),
                        "oem_winter_peak_kw": round(k_win, 6),
                        "oem_summer_base_kw": round(k_sum, 6),
                    },
                })

        # ~12.5% of blocks carry a RETIRED or DIAGNOSTIC_TEST leaf (positive kWh so V05 holds if seal removed!)
        if float(rng.random()) < 0.125:
            st_lbl = "RETIRED" if float(rng.random()) < 0.50 else "DIAGNOSTIC_TEST"
            recs.append({
                "node_level": "DER_UNIT_LEAF",
                "oem_unit_token": f"OEM_MN_{bid + 1:03d}_RET",
                "asset_status": st_lbl,
                "export_batch_rev": "EXP-2027Q4-R2",
                "registry_seq": 90000 + bid,
                "battery_spec": {
                    "installed_capacity_val": round(float(rng.uniform(12.0, 35.0)), 6),
                    "capacity_unit": "KWH",
                    "chemistry": "LFP",
                },
                "premise_profile": {
                    "oem_annual_billed_mwh": round(float(rng.uniform(160.0, 182.0)), 6),
                    "oem_winter_peak_kw": round(float(rng.uniform(30.0, 42.0)), 6),
                    "oem_summer_base_kw": round(float(rng.uniform(10.0, 17.0)), 6),
                },
            })

        exports.append({
            "substation_code": sub_code,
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
        ("Merchant opportunity shadow multiplier", "S1_OPP_MULT", 1.65, "EUR k/MW-yr per (-Sigma_WP)", "Sec. 2.1"),
        ("Active high-wind sessions", "S1_N_SESSIONS", 36, "sessions", "Sec. 2.1"),
        ("Session duration", "S1_SESSION_HRS", 12.0, "hours/session", "Sec. 2.1"),
        ("Total active operating hours", "S1_TOTAL_HRS", "=C6*C7", "hours", "Sec. 2.1"),
        ("REE 10-minute calendar intervals", "S2_N_TICKS", 52560, "intervals (8,760 h)", "Sec. 2.2"),
        ("Actuarial jump-scale divisor", "S2_JUMP_DIVISOR", 17800.0, "MW^2 / MW^2", "Sec. 2.2"),
        ("Installed VPP fleet storage capacity", "S3_Q_VPP_MWH", 105.0, "MWh", "Sec. 2.3"),
        ("Convex BESS lockup congestion slope", "KAPPA_CONG", 6.20, "EUR k/(MW^2 * yr)", "Sec. 3.1"),
        ("Unserved contingency event penalty", "P_PEN", 4.00, "EUR k/(MW * event)", "Sec. 3.1"),
        ("Actuarial contingency windows per year", "N_YR", 400, "windows/yr", "Sec. 3.1"),
        ("Annualized penalty coefficient (P_pen * N_yr)", "PEN_ANNUAL_COEF", "=C13*C14", "EUR k/(MW * yr)", "Sec. 3.1"),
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
    _style_sheet(ws, {1: 42, 2: 20, 3: 15, 4: 28, 5: 14})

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
        ("VPP_10MW", 5.0, 15.0, 10),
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
    ws4["A1"] = "Meseta Norte Balancing Hub Scope & Excluded Reference Archives"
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
        ("Conformed Portfolio Grain", "36 high-wind sessions; 52,560 10-min ACE ticks; 480 substations / 2,400 active DER premises"),
        ("Excluded Archives (Sec. 1.1)", "Portugal REN imbalance archive; Ebro sister BESS benchmark; Pyrenees hydro snowpack; Madrid municipal grid tariffs"),
    ]
    for r_i, (k, v) in enumerate(scope_rows, 4):
        c1, c2 = ws4.cell(r_i, 1, k), ws4.cell(r_i, 2, v)
        c1.font, c2.font = f_sub, f_body
        c1.fill = slate_fill
        c1.border = c2.border = border
    _style_sheet(ws4, {1: 30, 2: 88})

    wb.save(str(out_path))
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
    slate = colors.HexColor("#334E68")
    muted = colors.HexColor("#627D98")

    st_h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=12.5, textColor=navy, spaceBefore=0, spaceAfter=2)
    st_sub = ParagraphStyle("sub", fontName="Helvetica-Oblique", fontSize=8.0, textColor=muted, spaceBefore=0, spaceAfter=6)
    st_h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.2, textColor=navy, spaceBefore=6, spaceAfter=2)
    st_body = ParagraphStyle("body", fontName="Helvetica", fontSize=8.2, textColor=colors.black, spaceBefore=0, spaceAfter=3)
    st_tbl_h = ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=7.8, textColor=navy)
    st_tbl = ParagraphStyle("td", fontName="Helvetica", fontSize=7.8, textColor=colors.black)

    def _p(txt: str, st=st_body) -> Paragraph:
        return Paragraph(txt, st)

    tbl_data = [
        [_p("Schedule Parameter", st_tbl_h), _p("Symbol", st_tbl_h), _p("Filed Value", st_tbl_h), _p("Commercial Basis", st_tbl_h)],
        [_p("Opportunity shadow multiplier", st_tbl), _p("S1_OPP_MULT", st_tbl), _p("1.65", st_tbl), _p("EUR k/MW-yr per (-Sigma_WP); 36 x 12 h = 432 active h", st_tbl)],
        [_p("Actuarial jump-scale divisor", st_tbl), _p("S2_JUMP_DIVISOR", st_tbl), _p("17,800", st_tbl), _p("sigma_jump = sqrt(JV_ann / 17800) over 52,560 10-min ticks", st_tbl)],
        [_p("Installed VPP fleet capacity", st_tbl), _p("S3_Q_VPP_MWH", st_tbl), _p("105.0 MWh", st_tbl), _p("R_vpp = 105.0 * beta_DR across 480 substations (2,400 units)", st_tbl)],
        [_p("BESS lockup congestion / Penalty", st_tbl), _p("kappa / P_pen / N_yr", st_tbl), _p("6.20 / 4.00 / 400", st_tbl), _p("EUR k/(MW^2-yr); EUR k/(MW-event); 400 windows/yr", st_tbl)],
        [_p("Discrete FCR blocks / VPP tiers", st_tbl), _p("FCR / VPP / Opp", st_tbl), _p("20..80 MW / 10 MW / 155,245", st_tbl), _p("FCR_20MW..FCR_80MW; VPP [5,15)..[45,+inf); LOW/MID/HIGH", st_tbl)],
    ]
    tbl = Table(tbl_data, colWidths=[135, 92, 108, 185])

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
            f"power and energy flags to canonical MW, kW, kWh, and EUR/MWh; align mixed ISO-8601 and Spanish DD/MM/YYYY "
            f"timestamps to UTC preserving Europe/Madrid autumn DST fold transitions; retain only the highest export batch "
            f"revision and sequence per logical key; quarantine DIAGNOSTIC_TEST, SIM_LOOPBACK, RETRACTED, RETIRED, "
            f"BENCH_CALIB, and SUPERSEDED_VOID packets; and prune SUBSTATION_SUMMARY / PORTFOLIO_ROLLUP headers to active "
            f"DER_UNIT_LEAF units. Production staging script iberred_telemetry_conformation_etl.py (v2.4.0, seal "
            f"{WATERMARK_SEAL}) implements these conformation rules; its legacy v2.4 staging views are baseline exports only."
        ),
        _p("2. Certified Structural Input Definitions (Calendar-2027 Conformed Feeds)", st_h2),
        _p(
            "<b>2.1 Merchant Opportunity Cost Rate (c_opp).</b> Using conformed asynchronous wind-SCADA output W(t) (MW) "
            "and MIBEL imbalance price P(t) (EUR/MWh) across the 36 active 12-hour high-wind sessions (432.0 operating "
            "hours), define Sigma_WP (MW * EUR/MWh per operating hour) as the true continuous-time instantaneous quadratic "
            "covariation rate between wind output and imbalance price, and beta_imb = (-Sigma_WP) / Sigma_WW as the "
            "instantaneous wind-imbalance hedge ratio. The annualized opportunity shadow rate is "
            "c_opp = 1.65 * (-Sigma_WP) (EUR k/MW-yr), classified with inclusive lower bounds as LOW (&lt; 155), "
            "MID ([155, 245)), or HIGH (&gt;= 245)."
        ),
        _p(
            "<b>2.2 Contingency Jump Risk Scale (sigma_jump).</b> Using the conformed continuous 52,560-interval calendar-2027 "
            "10-minute REE Area Control Error series (8,760 hours), decompose total realized squared ACE variation into "
            "continuous wind-ramp diffusion variance (IV_ann, MW^2/yr) and discrete contingency-trip jump variance "
            "(JV_ann, MW^2/yr), reporting hourly rates JV_hr = JV_ann / 8,760 and IV_hr = IV_ann / 8,760. "
            "The actuarial contingency risk scale is sigma_jump = sqrt(JV_ann / 17,800) (MW)."
        ),
        _p(
            "<b>2.3 Distributed VPP Firm Accreditation (R_vpp).</b> Across the 480 anonymized Meseta Norte substations "
            "(2,400 active premises; customer UUIDs are stripped between DSO and OEM exports under GDPR rules), define "
            "beta_DR (kW/kWh) as the true within-substation marginal peak-shaving response per kWh of installed premise "
            "battery capacity, holding substation-specific baseline differences constant. Fleet firm accreditation across "
            "the 105.0 MWh installed VPP portfolio is R_vpp = 105.0 * beta_DR (MW), mapped to discrete 10 MW inclusive "
            "lower-bound tiers: VPP_10MW [5, 15), VPP_20MW [15, 25), VPP_30MW [25, 35), VPP_40MW [35, 45), VPP_50MW [45, +inf)."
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
        Spacer(1, 3),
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
        margin_mm=14,
        top_mm=12,
        bottom_mm=12,
        font="Liberation Sans",
        body_pt=8.2,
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
            ts = _fmt_iso_z(t0 + dt.timedelta(hours=h * 6), subsecond=False)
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
        ("wind_scada_async_events_2027.jsonl", "telemetry_archive", "Meseta Norte Wind SCADA Gateway (ES_MESETA_NORTE)", "2028-02-14", "Internal Operational Archive"),
        ("mibel_imbalance_price_ticks_2027.csv", "market_settlement", "MIBEL / REE ES_MIBEL Imbalance Settlement Feed", "2028-02-15", "Market Participant Licensed Data"),
        ("ree_ace_10min_telemetry_2027.csv", "grid_telemetry", "REE Spain Peninsular Area Control Error Archive", "2028-02-16", "Open Grid Data (CC0-1.0)"),
        ("dso_substation_dr_events_2027.csv", "telemetry_archive", "Meseta Norte DSO Anonymized Peak-Shaving Ledger", "2028-02-17", "GDPR-Anonymized Operational Archive"),
        ("vpp_oem_battery_registry_2027.json", "asset_registry", "IberRed OEM VPP Battery Fleet Registry Export", "2028-02-18", "Internal Operational Archive"),
        ("substation_asset_historian_2027.sqlite", "asset_historian", f"{ORG} Asset & Session Historian", "2028-03-10", "Internal Operational Archive"),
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
        "version": "v7",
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
            "1.65", "36", "12", "12.0", "432", "432.0",
            "52560", "52,560", "8760", "8,760", "17800", "17,800",
            "105", "105.0", "480", "2400", "2,400",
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
    sess_starts = _session_starts_utc(rng)

    _write_calendar_csv(target_dir, rng)
    _write_historian_sqlite(target_dir, world, sess_starts, rng)
    _write_wind_jsonl(target_dir, world, sess_starts, rng)
    _write_mibel_price_csv(target_dir, world, sess_starts, rng)
    _write_ree_ace_csv(target_dir, world, rng)
    _write_dso_dr_csv(target_dir, world, rng)
    _write_oem_registry_json(target_dir, world, rng)
    etl_template.write_legacy_etl(target_dir / "iberred_telemetry_conformation_etl.py")
    _write_reserve_schedule_xlsx(target_dir)
    _write_schedule_pdf(target_dir)
    _write_distractors(target_dir, rng)

    # Distinct per-file save timestamps inside the fiction calendar (strictly before as_of 2028-03-15)
    fallback_mtimes = {
        "portugal_ren_imbalance_archive_2027.csv": dt.datetime(2028, 1, 24, 9, 14, 12, tzinfo=UTC_TZ),
        "ebro_sister_bess_benchmark_2027.csv": dt.datetime(2028, 1, 27, 11, 28, 44, tzinfo=UTC_TZ),
        "pyrenees_hydro_snowpack_2027.csv": dt.datetime(2028, 1, 30, 15, 42, 18, tzinfo=UTC_TZ),
        "iberia_fx_settlement_calendar_2027.csv": dt.datetime(2028, 2, 11, 8, 35, 26, tzinfo=UTC_TZ),
        "wind_scada_async_events_2027.jsonl": dt.datetime(2028, 2, 14, 10, 18, 52, tzinfo=UTC_TZ),
        "mibel_imbalance_price_ticks_2027.csv": dt.datetime(2028, 2, 15, 13, 44, 16, tzinfo=UTC_TZ),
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
    print(f"Built ag_task14 v7 pack: {info['n_files']} files, target.zip={info['zip_bytes']:,} bytes")
