#!/usr/bin/env python3
"""Generate ag_task13 v5 input pack under target/, target.zip, and metadata.json.

Produces all 14 files in target/ across 5 formats (CSV, NDJSON, SQLite, XLSX, PDF, plus Python ETL)
strictly from core.simulate_world(SEED):
  - Clean commercial Schedule BV-FFR-2028 PDF (via officepdf.py, zero ampersands, zero method leaks)
  - Production ~1,650-line pure-stdlib SCADA staging ETL (bow_valley_scada_historian_etl.py)
  - 78,840 bank-hour messy net revenue power metering CSV + clean NDJSON glycol calorimeter telemetry
  - 26,280-hour messy AESO clearing CSV + scheduled multi-day HVDC intertie maintenance CSV + 2028 outlook CSV
  - 26,280-hour messy hourly DCS curtailment CSV + messy hourly plant dispatch CSV + SQLite EMS governor schedule DB
  - Clean 2028 plant metering register & 6-tier bid schedule XLSX + 3 unlabelled industrial distractors
  - Strictly Mon-Fri America/Edmonton business-hour mtimes <= 2028-01-12
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
sys.path.insert(0, HERE)

import core  # noqa: E402
import etl_template  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Bow Valley Hydrogen and Storage Corp."
EDM_TZ = ZoneInfo("America/Edmonton")
UTC = dt.timezone.utc
START_UTC = dt.datetime(2025, 1, 1, 0, 0, tzinfo=UTC)

# Mary Martinez is Commercial Dispatch Lead (PDF approver); field ops use the remaining 7 personnel
FIELD_TECHS = [
    "William McDonald",
    "Patricia Young",
    "Donna Rodriguez",
    "Krystal Robbins",
    "Jessica Simmons",
    "Richard Bentley",
    "Andrew Castillo",
]

WATER_TECHS = [
    "Trevor Patel",
    "Hannah Brooks",
    "Colin Fraser",
    "Nadia Kowalski",
]


def _fmt_local_ts(ts_utc: dt.datetime, use_slash: bool = False, extra_sec: int = 0) -> str:
    local_dt = (ts_utc + dt.timedelta(seconds=extra_sec)).astimezone(EDM_TZ)
    off = local_dt.strftime("%z")
    off_fmt = f"{off[:3]}:{off[3:]}"
    if use_slash:
        return local_dt.strftime("%Y/%m/%d %H:%M:%S") + off_fmt
    return local_dt.strftime("%Y-%m-%d %H:%M:%S") + off_fmt


def _batch_for(ts_utc: dt.datetime, rev: int = 1) -> str:
    q = (ts_utc.month - 1) // 3 + 1
    return f"EXP-{ts_utc.year}Q{q}-R{rev}"


def _write_bank_power_metering_csv(world, rng):
    """Write large messy 78,840 bank-hour bidirectional revenue metering CSV (mixed kW/MW, replays, aborts)."""
    path = os.path.join(TARGET_DIR, "bank_power_metering_2025_2027.csv")
    banks = world["s1_banks"]
    n_hrs = core.S1_N_HRS

    rows_out = []
    seq_cur = 50240
    for h_idx in range(n_hrs):
        ts_utc = START_UTC + dt.timedelta(hours=h_idx)
        use_slash = bool(rng.random() < 0.16)
        b_rev0 = _batch_for(ts_utc, rev=0)
        b_rev1 = _batch_for(ts_utc, rev=1)
        for bank_id in core.BANK_NAMES:
            p_mw = float(banks[bank_id]["p_net"][h_idx])
            seq_cur = (seq_cur + int(rng.integers(1, 3))) % 65536
            mid = f"BPM-{h_idx:05d}-{bank_id[-1]}"

            use_kw = bool(rng.random() < 0.16)
            unit_tok = "kW" if use_kw else "MW"
            mult = 1000.0 if use_kw else 1.0
            val_fmt = f"{p_mw * mult:.3f}" if use_kw else f"{p_mw:.6f}"

            if rng.random() < 0.045:
                stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
                jitter_s = int(rng.integers(1, 6))
                stale_p = p_mw + float(rng.normal(0.0, 0.35))
                stale_fmt = f"{stale_p * mult:.3f}" if use_kw else f"{stale_p:.6f}"
                rows_out.append([
                    mid, h_idx, bank_id, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=jitter_s),
                    stale_fmt, unit_tok, "REPLAY_SYNC", stale_seq, b_rev0,
                ])

            rows_out.append([
                mid, h_idx, bank_id, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
                val_fmt, unit_tok, "VALID", seq_cur, b_rev1,
            ])

            if rng.random() < 0.0025:
                ab_p = float(rng.uniform(0.5, 4.5))
                ab_tok = "DRY_RUN_ABORT" if rng.random() < 0.65 else "BENCH_DIAG"
                rows_out.append([
                    f"BPM-CAL-{h_idx:05d}-{bank_id[-1]}", h_idx, bank_id,
                    _fmt_local_ts(ts_utc, use_slash=False, extra_sec=int(rng.integers(8, 28))),
                    f"{ab_p:.6f}", "MW", ab_tok, (seq_cur - int(rng.integers(3, 9))) % 65536, b_rev1,
                ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "metering_id", "hour_index", "bank_id", "local_ts",
            "net_export_reading", "reading_unit", "meter_status",
            "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_cooling_manifold_jsonl(world):
    """Write clean NDJSON glycol cooling-manifold calorimeter telemetry + 36 cold-standby checks."""
    path = os.path.join(TARGET_DIR, "cooling_manifold_telemetry_2025_2027.jsonl")
    banks = world["s1_banks"]
    zero_chks = world["s1_zero_checks"]
    n_hrs = core.S1_N_HRS

    loop_tag = {"Bank_A": "GLY-LOOP-01A", "Bank_B": "GLY-LOOP-02B", "Bank_C": "GLY-LOOP-03C"}
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for h_idx in range(n_hrs):
            ts_iso = (START_UTC + dt.timedelta(hours=h_idx)).strftime("%Y-%m-%dT%H:%M:%SZ")
            for bank_id in core.BANK_NAMES:
                rec = {
                    "record_type": "OPERATING",
                    "bank_id": bank_id,
                    "loop_tag": loop_tag[bank_id],
                    "hour_index": h_idx,
                    "ts_utc": ts_iso,
                    "heat_rejection_mwth": round(float(banks[bank_id]["h_cool"][h_idx]), 6),
                }
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

        # 36 scheduled quarterly cold-standby zero-load turnaround calorimeter checks (12 per bank, 2025-2027)
        for idx, (bank_id, chk_num, p_zero, h_zero) in enumerate(zero_chks):
            day_off = 22 + (chk_num - 1) * 90 + (0 if bank_id == "Bank_A" else 3 if bank_id == "Bank_B" else 6)
            ts_chk = START_UTC + dt.timedelta(days=day_off, hours=15, minutes=10 + (idx % 4) * 10)
            rec = {
                "record_type": "ZERO_LOAD_CHECK",
                "check_id": f"ZLC-{bank_id[-1]}-{chk_num:02d}",
                "bank_id": bank_id,
                "loop_tag": loop_tag[bank_id],
                "ts_utc": ts_chk.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "net_export_mw": round(float(p_zero), 6),
                "heat_rejection_mwth": round(float(h_zero), 6),
                "technician": FIELD_TECHS[idx % len(FIELD_TECHS)],
            }
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
    return path


def _write_aeso_clearing_csv(world, rng):
    path = os.path.join(TARGET_DIR, "aeso_ffr_clearing_hourly_2025_2027.csv")
    h = world["s2_hist"]
    n_hrs = len(h["p_ffr"])

    rows_out = []
    seq_cur = 48120
    for h_idx in range(n_hrs):
        tr = core.TRANCHES[int(h["tranche_id"][h_idx])]
        lz = float(h["load_z"][h_idx])
        sc = float(h["s_comp"][h_idx])
        pf = float(h["p_ffr"][h_idx])
        ts_utc = START_UTC + dt.timedelta(hours=h_idx)
        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        sid = f"AESO-{ts_utc.strftime('%Y%m%d%H')}"
        use_slash = bool(rng.random() < 0.16)

        if rng.random() < 0.08:
            stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
            jitter_s = int(rng.integers(1, 6))
            stale_pf = float(max(4.0, pf + rng.normal(0.0, 4.2)))
            rows_out.append([
                sid, h_idx, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=jitter_s),
                tr, f"{lz:.5f}", f"{sc:.3f}", f"{stale_pf:.4f}",
                "REPLAY_SYNC", stale_seq, _batch_for(ts_utc, rev=0),
            ])

        rows_out.append([
            sid, h_idx, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            tr, f"{lz:.5f}", f"{sc:.3f}", f"{pf:.4f}",
            "VALID", seq_cur, _batch_for(ts_utc, rev=1),
        ])

        if rng.random() < 0.005:
            ab_sc = float(rng.uniform(480.0, 820.0))
            ab_pf = float(rng.uniform(180.0, 340.0))
            ab_tok = "DRY_RUN_ABORT" if rng.random() < 0.7 else "BENCH_DIAG"
            rows_out.append([
                f"AESO-TEST-{h_idx:05d}", h_idx, _fmt_local_ts(ts_utc, use_slash=False, extra_sec=int(rng.integers(6, 25))),
                tr, f"{lz:.5f}", f"{ab_sc:.3f}", f"{ab_pf:.4f}",
                ab_tok, (seq_cur - int(rng.integers(3, 11))) % 65536, _batch_for(ts_utc, rev=1),
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "settlement_id", "hour_index", "local_ts", "wind_tranche",
            "load_index_z", "competing_ffr_supply_mw", "ffr_clearing_cad_mwh",
            "feed_status", "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_intertie_maintenance_csv(world, rng):
    path = os.path.join(TARGET_DIR, "aeso_intertie_maintenance_2025_2027.csv")
    blocks = sorted(world["s2_hist"]["outage_blocks"], key=lambda b: (b["start_hour"], b["corridor"]))
    cats = ["PLANNED_ANNUAL_MAINTENANCE", "SCHEDULED_LINE_INSPECTION", "CONVERTER_TRANSFORMER_PM"]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "outage_id", "corridor", "start_ts_utc", "end_ts_utc",
            "start_hour_idx", "end_hour_idx", "planned_derate_mw",
            "approval_lead_days", "outage_category",
        ])
        for b in blocks:
            st_utc = START_UTC + dt.timedelta(hours=int(b["start_hour"]))
            en_utc = START_UTC + dt.timedelta(hours=int(b["end_hour"]))
            cat = cats[int(rng.integers(0, len(cats)))]
            w.writerow([
                b["outage_id"],
                b["corridor"],
                st_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                en_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                b["start_hour"],
                b["end_hour"],
                f"{b['planned_derate_mw']:.1f}",
                b["approval_lead_days"],
                cat,
            ])
    return path


def _write_2028_outlook_csv(world):
    path = os.path.join(TARGET_DIR, "aeso_2028_wind_reserve_outlook.csv")
    p = world["s2_plan"]
    n_hrs = len(p["s_comp"])
    month_hours = [744, 672, 744, 720, 744, 720, 744, 744, 720, 744, 720, 744]
    month_tags = []
    for m_idx, mh in enumerate(month_hours, start=1):
        month_tags.extend([f"2028-{m_idx:02d}"] * mh)

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "contract_hour_idx", "settlement_month", "wind_tranche",
            "load_index_z", "projected_competing_ffr_supply_mw",
        ])
        for h_idx in range(n_hrs):
            tr = core.TRANCHES[int(p["tranche_id"][h_idx])]
            w.writerow([
                h_idx,
                month_tags[h_idx],
                tr,
                f"{float(p['load_z'][h_idx]):.5f}",
                f"{float(p['s_comp'][h_idx]):.3f}",
            ])
    return path


def _write_dcs_curtailment_csv(world, rng):
    """Write messy 26,280-hour DCS forced curtailment energy export (strictly positive >= 0.05 MWh)."""
    path = os.path.join(TARGET_DIR, "dcs_curtailment_log_2025_2027.csv")
    ops = world["s3_ops"]
    curt_arr = ops["curt_mwh"]
    thd_arr = ops["grid_thd_pct"]
    amb_arr = ops["amb_temp"]
    n_hrs = len(curt_arr)

    rows_out = []
    seq_cur = 58410
    for h_idx in range(n_hrs):
        ts_utc = START_UTC + dt.timedelta(hours=h_idx)
        curt_v = float(curt_arr[h_idx])
        thd_v = float(thd_arr[h_idx])
        amb_v = float(amb_arr[h_idx])
        cid = f"DCS-{ts_utc.strftime('%Y%m%d%H')}"
        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        use_slash = bool(rng.random() < 0.18)

        if rng.random() < 0.06:
            stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
            stale_c = max(0.05, curt_v + float(rng.normal(0.0, 0.45)))
            rows_out.append([
                cid, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=int(rng.integers(1, 6))),
                f"{stale_c:.6f}", f"{thd_v:.6f}", f"{amb_v:.2f}",
                "REPLAY_SYNC", stale_seq, _batch_for(ts_utc, rev=0),
            ])

        rows_out.append([
            cid, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            f"{curt_v:.6f}", f"{thd_v:.6f}", f"{amb_v:.2f}",
            "VALID", seq_cur, _batch_for(ts_utc, rev=1),
        ])

        if rng.random() < 0.004:
            ab_tok = "DRY_RUN_ABORT" if rng.random() < 0.7 else "BENCH_DIAG"
            rows_out.append([
                f"DCS-DRILL-{h_idx:05d}", _fmt_local_ts(ts_utc, use_slash=False, extra_sec=int(rng.integers(10, 40))),
                f"{float(rng.uniform(0.5, 4.0)):.6f}", f"{thd_v:.6f}", f"{amb_v:.2f}",
                ab_tok, (seq_cur - int(rng.integers(2, 8))) % 65536, _batch_for(ts_utc, rev=1),
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "curtail_id", "event_ts_local", "curtailment_mwh",
            "grid_thd_pct", "ambient_temp_c", "dcs_status",
            "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_plant_dispatch_csv(world, rng):
    """Write messy 26,280-hour plant active dispatch and substation telemetry CSV."""
    path = os.path.join(TARGET_DIR, "plant_dispatch_telemetry_2025_2027.csv")
    ops = world["s3_ops"]
    load_arr = ops["load_mw"]
    thd_arr = ops["grid_thd_pct"]
    amb_arr = ops["amb_temp"]
    n_hrs = len(load_arr)

    rows_out = []
    seq_cur = 49310
    for h_idx in range(n_hrs):
        ts_utc = START_UTC + dt.timedelta(hours=h_idx)
        use_slash = bool(rng.random() < 0.14)
        lmw = float(load_arr[h_idx])
        thd_s = f"{float(thd_arr[h_idx]):.6f}"
        amb_s = f"{float(amb_arr[h_idx]):.2f}"
        b_rev0 = _batch_for(ts_utc, rev=0)
        b_rev1 = _batch_for(ts_utc, rev=1)
        seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536
        tid = f"SCADA-PD-{h_idx:05d}"

        if rng.random() < 0.055:
            stale_seq = (seq_cur - int(rng.integers(1, 3))) % 65536
            jitter_s = int(rng.integers(1, 6))
            stale_l = float(np.clip(lmw + rng.normal(0.0, 1.4), 0.5, 165.0))
            rows_out.append([
                tid, h_idx, _fmt_local_ts(ts_utc, use_slash=not use_slash, extra_sec=jitter_s),
                f"{stale_l:.6f}", thd_s, amb_s, "REPLAY_SYNC", stale_seq, b_rev0,
            ])

        rows_out.append([
            tid, h_idx, _fmt_local_ts(ts_utc, use_slash=use_slash, extra_sec=0),
            f"{lmw:.6f}", thd_s, amb_s, "GOOD", seq_cur, b_rev1,
        ])

        if rng.random() < 0.004:
            ab_l = float(rng.uniform(0.5, 6.0))
            ab_tok = "DRY_RUN_ABORT" if rng.random() < 0.65 else "BENCH_DIAG"
            rows_out.append([
                f"SCADA-CAL-{h_idx:05d}", h_idx,
                _fmt_local_ts(ts_utc, use_slash=False, extra_sec=int(rng.integers(8, 28))),
                f"{ab_l:.6f}", thd_s, amb_s, ab_tok, (seq_cur - int(rng.integers(3, 9))) % 65536, b_rev1,
            ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "telemetry_id", "hour_index", "local_ts", "plant_dispatch_mw",
            "grid_thd_pct", "ambient_temp_c", "tag_quality",
            "gateway_seq", "export_batch",
        ])
        w.writerows(rows_out)
    return path


def _write_ems_governor_db(world):
    """Write deterministic SQLite schedule of 2025-2027 EMS proportional governor firmware modes (no numerical gains)."""
    path = os.path.join(TARGET_DIR, "ems_governor_modes.db")
    if os.path.exists(path):
        os.remove(path)

    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA page_size = 4096")
        conn.execute("PRAGMA journal_mode = DELETE")
        conn.execute("PRAGMA synchronous = OFF")
        conn.execute(
            """
            CREATE TABLE firmware_profile_registry (
                mode_code TEXT PRIMARY KEY,
                profile_label TEXT NOT NULL,
                damping_tier TEXT NOT NULL,
                commissioning_note TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE governor_schedule_blocks (
                block_id TEXT PRIMARY KEY,
                mode_code TEXT NOT NULL,
                start_hour INTEGER NOT NULL,
                end_hour INTEGER NOT NULL,
                start_ts_utc TEXT NOT NULL,
                end_ts_utc TEXT NOT NULL,
                firmware_rev TEXT NOT NULL,
                authorized_by TEXT NOT NULL,
                FOREIGN KEY (mode_code) REFERENCES firmware_profile_registry(mode_code)
            )
            """
        )

        profiles = [
            ("G1_SOFT", "Merchant Soft Ramp Damping", "Tier 1 (Mild)", "Standard merchant AGC response profile"),
            ("G2_STANDARD", "Merchant Nominal Thermal Damping", "Tier 2 (Standard)", "Default Strathmore EMS load-governor setting"),
            ("G3_FIRM", "Merchant Firm Harmonic Guard", "Tier 3 (Elevated)", "Active dispatch back-off under grid disturbances"),
            ("G4_TIGHT", "Merchant Tight Rectifier Protection", "Tier 4 (Strict)", "Protective high-damping merchant schedule"),
        ]
        conn.executemany(
            "INSERT INTO firmware_profile_registry VALUES (?, ?, ?, ?)",
            profiles,
        )

        block_rows = []
        for idx, b in enumerate(world["s3_ops"]["gov_blocks"]):
            st_iso = (START_UTC + dt.timedelta(hours=int(b["start_hour"]))).strftime("%Y-%m-%dT%H:%M:%SZ")
            en_iso = (START_UTC + dt.timedelta(hours=int(b["end_hour"]))).strftime("%Y-%m-%dT%H:%M:%SZ")
            auth = FIELD_TECHS[idx % len(FIELD_TECHS)]
            block_rows.append((
                b["block_id"],
                b["mode_code"],
                int(b["start_hour"]),
                int(b["end_hour"]),
                st_iso,
                en_iso,
                b["firmware_rev"],
                auth,
            ))
        conn.executemany(
            "INSERT INTO governor_schedule_blocks VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            block_rows,
        )
        conn.commit()
    finally:
        conn.close()
    return path


def _style_header(ws, max_col):
    fill = PatternFill("solid", fgColor="1E3A5F")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, max_col + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 24


def _write_dispatch_envelope_xlsx():
    path = os.path.join(TARGET_DIR, "plant_dispatch_envelope_2028.xlsx")
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "Bank_Metering_Register"
    ws1.append([
        "bank_id", "substation_feeder_tag", "glycol_loop_tag",
        "bay_location", "revenue_meter_class", "auxiliary_transfer_mode",
    ])
    _style_header(ws1, 6)

    bank_rows = [
        ("Bank_A", "FDR-34.5KV-01A", "GLY-LOOP-01A", "North Bay", "Class 0.2 Bidirectional", "Automatic BTM liquefaction transfer on FFR call"),
        ("Bank_B", "FDR-34.5KV-02B", "GLY-LOOP-02B", "Central Bay", "Class 0.2 Bidirectional", "Automatic BTM liquefaction transfer on FFR call"),
        ("Bank_C", "FDR-34.5KV-03C", "GLY-LOOP-03C", "South Bay", "Class 0.2 Bidirectional", "Automatic BTM liquefaction transfer on FFR call"),
    ]
    for r in bank_rows:
        ws1.append(list(r))
    for col_l, w in (("A", 14), ("B", 22), ("C", 18), ("D", 16), ("E", 26), ("F", 48)):
        ws1.column_dimensions[col_l].width = w

    ws2 = wb.create_sheet("Bid_Tier_Schedule_2028")
    ws2.append([
        "tier_code", "commitment_mw", "annual_contract_hours", "dispatch_operating_basis",
    ])
    _style_header(ws2, 4)
    for idx, t in enumerate(core.TIERS, start=2):
        ws2.append([
            t,
            core.TIER_MW[t],
            8760,
            "Binding Firm Annual FFR Commitment (Fixed Dispatch, Merchant Governor Off)",
        ])
        ws2.cell(row=idx, column=2).number_format = "0.0"
        ws2.cell(row=idx, column=3).number_format = "#,##0"
    for col_l, w in (("A", 14), ("B", 18), ("C", 24), ("D", 68)):
        ws2.column_dimensions[col_l].width = w

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="William McDonald",
        last_by="Mary Martinez",
        created="2028-01-07T16:22:14Z",
        modified="2028-01-10T18:45:09Z",
        title="Bow Valley 2028 Bank Metering Register and Bid Tier Schedule",
        excel=True,
        company=ORG,
    )
    return path


def _write_schedule_pdf():
    path = os.path.join(TARGET_DIR, "schedule_bv_ffr_2028.pdf")

    s_title = ParagraphStyle("title", fontName="Helvetica", fontSize=14, leading=18, textColor=colors.HexColor("#143642"), spaceAfter=4)
    s_h2 = ParagraphStyle("h2", fontName="Helvetica", fontSize=11, leading=14, textColor=colors.HexColor("#143642"), spaceBefore=10, spaceAfter=4)
    s_body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.2, leading=13, textColor=colors.HexColor("#1B262C"), spaceAfter=5)
    s_th = ParagraphStyle("th", fontName="Helvetica", fontSize=8.8, leading=11, textColor=colors.HexColor("#143642"))
    s_td = ParagraphStyle("td", fontName="Helvetica", fontSize=8.8, leading=11, textColor=colors.HexColor("#1B262C"))

    hdr_box = Table(
        [[Paragraph("<b>BOW VALLEY HYDROGEN AND STORAGE CORP.</b><br/>Schedule BV-FFR-2028: 2028 AESO Firm Fast Frequency Response Bilateral Bid Terms", s_title)]],
        colWidths=[174 * mm],
    )
    hdr_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#DCE6EE")),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#143642")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    meta_tbl = Table(
        [
            [Paragraph("<b>Document ID:</b> BV-FFR-2028-REV3", s_td), Paragraph("<b>Contract Basis:</b> Standard 8,760-hr Annual Block (excl. Feb 29)", s_td)],
            [Paragraph("<b>Issuing Desk:</b> Commercial Power Market and Dispatch", s_td), Paragraph("<b>Issue Date:</b> 2028-01-10 (As-of 2028-01-12)", s_td)],
            [Paragraph("<b>Approved By:</b> Mary Martinez, Commercial Dispatch Lead", s_td), Paragraph("<b>Currency and Market:</b> CAD / Alberta Electric System Operator (AESO)", s_td)],
        ],
        colWidths=[87 * mm, 87 * mm],
    )
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F8FA")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C9D4")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    param_rows = [
        [Paragraph("<b>Parameter</b>", s_th), Paragraph("<b>Symbol</b>", s_th), Paragraph("<b>Filed Value</b>", s_th), Paragraph("<b>Contractual Basis</b>", s_th)],
        [Paragraph("Discrete Annual Bid Tiers", s_td), Paragraph("K", s_td), Paragraph("25, 50, 75, 100, 125, 150 MW", s_td), Paragraph("T025 through T150; single binding election for 2028", s_td)],
        [Paragraph("Annual Settlement Basis", s_td), Paragraph("H_yr", s_td), Paragraph("8,760 hr/yr (1.00 share)", s_td), Paragraph("Full-year firm availability margin per committed MW", s_td)],
        [Paragraph("Shortfall and Trip Penalty Rate", s_td), Paragraph("P_pen", s_td), Paragraph("CAD 6,800 / MWh", s_td), Paragraph("AESO Firm FFR non-delivery and forced curtailment charge", s_td)],
        [Paragraph("Annual Frequency-Arrest Calls", s_td), Paragraph("N_calls", s_td), Paragraph("1,150 hr/yr", s_td), Paragraph("Filed 2028 expected aggregate FFR dispatch call duration", s_td)],
        [Paragraph("Operational Delivery SD", s_td), Paragraph("sigma_op", s_td), Paragraph("4.6 MW", s_td), Paragraph("Normal ambient and switching delivery uncertainty eta ~ N(0, sigma_op^2)", s_td)],
        [Paragraph("Trip-to-Call Coincidence Share", s_td), Paragraph("f_coinc", s_td), Paragraph("0.145", s_td), Paragraph("Probability an operating-hour forced curtailment coincides with a call", s_td)],
    ]
    param_tbl = Table(param_rows, colWidths=[44 * mm, 20 * mm, 42 * mm, 68 * mm])
    param_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6EE")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9EB3C2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    story = [
        hdr_box,
        Spacer(1, 6),
        meta_tbl,
        Spacer(1, 6),
        Paragraph("<b>1. Contract Scope and Operational Record Conventions</b>", s_h2),
        Paragraph(
            "<b>1.1 Annual Election.</b> Bow Valley Hydrogen and Storage Corp. must lock in exactly one binding "
            "2028 AESO Firm Fast Frequency Response (FFR) commitment block from the six discrete contract tiers "
            "(T025: 25 MW, T050: 50 MW, T075: 75 MW, T100: 100 MW, T125: 125 MW, T150: 150 MW) prior to the "
            "annual bilateral tender deadline. Split-tier or mid-year step-down elections are not permitted. "
            "Per AESO annual bilateral block convention, contract valuation is standardized on 8,760 hours "
            "(excluding leap day February 29).",
            s_body,
        ),
        Paragraph(
            "<b>1.2 Operational Telemetry Conventions.</b> Historical operational archives span calendar years 2025 "
            "through 2027 (26,280 continuous UTC hours from 2025-01-01 00:00Z through 2027-12-31 23:00Z). Records "
            "flagged DRY_RUN_ABORT, BENCH_DIAG, SIM_TEST_DRILL, or SENSOR_FAULT_DROP represent non-operational "
            "drills or meter faults and are excluded from engineering and commercial calculations. Where SCADA or "
            "market export feeds contain duplicate transmissions for the same observation key, retain only the "
            "latest reconciled gateway transmission expressed in canonical MW and UTC timestamps.",
            s_body,
        ),
        Paragraph("<b>2. Required Component Estimates and Reporting Basis</b>", s_h2),
        Paragraph(
            "<b>2.1 Effective Continuous Fast-Ramp Headroom (C_eff, MW).</b> Gross sustained converter-coupled "
            "fast-ramp delivery capability reported by power-conversion bank (Bank_A, Bank_B, Bank_C) and facility "
            "aggregate C_eff. Each 34.5 kV bank revenue meter records hourly net electrical export equal to gross "
            "converter output less co-located behind-the-meter liquefaction and cryo-compression auxiliary load, "
            "while each bank's glycol cooling manifold records combined net waste heat rejection from both "
            "converter and auxiliary equipment above zero cold-standby baseline (verified during scheduled "
            "turnaround zero-load checks). Because behind-the-meter liquefaction auxiliaries transfer off the "
            "converter feeders automatically during an emergency AESO FFR call, contracted headroom C_eff is "
            "defined on gross converter fast-ramp capability prior to auxiliary load deduction.",
            s_body,
        ),
        Paragraph(
            "<b>2.2 Projected 2028 Annual Net Clearing Margin (R_net, CAD k/MW-yr).</b> Expected 2028 hourly AESO "
            "FFR clearing prices (CAD/MWh) reported by wind tranche (Low_Wind, Moderate_Wind, High_Wind) across the "
            "8,760 standard contract hours in aeso_2028_wind_reserve_outlook.csv, reflecting the scheduled 2028 "
            "Alberta merchant battery storage additions, converted to annual net availability margin per committed MW "
            "over the full 8,760-hour firm contract year: R_net = (sum over h=1..8760 of E[clearing_h]) / 1,000, "
            "expressed in CAD thousands per MW-year (8.76 times the 2028 hourly mean clearing price).",
            s_body,
        ),
        Paragraph(
            "<b>2.3 Expected Annual Forced Curtailment Exposure (E_trip(K), MWh/yr).</b> Expected annual plant-wide "
            "forced curtailment energy over 8,760 operating hours at each candidate fixed Firm FFR commitment tier K "
            "(evaluated at typical historical mean grid harmonic distortion). During 2025-2027 merchant operation, "
            "the facility's Energy Management System operated active proportional load-governor firmware modes "
            "(logged in the EMS governor schedule database) that automatically backed down plant dispatch in "
            "response to curtailment events. Under a binding 2028 AESO Firm FFR contract, merchant governor "
            "load-back-off is disabled during firm commitment hours so the plant holds fixed dispatch at tier K MW.",
            s_body,
        ),
        PageBreak(),
        Paragraph("<b>3. Net Annual Contract Valuation and Selection Rule</b>", s_h2),
        Paragraph(
            "<b>3.1 Expected Net Annual Contract Value V(K).</b> For each candidate commitment tier K in "
            "{25, 50, 75, 100, 125, 150} MW, expected net annual contract value in CAD millions equals gross "
            "annual bilateral availability revenue minus expected shortfall and coincident forced-curtailment penalties:",
            s_body,
        ),
        Paragraph(
            "<b>V(K) = (K * R_net / 1,000) - (P_pen / 1,000,000) * [ N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K) ]</b>",
            s_body,
        ),
        Paragraph(
            "where eta ~ Normal(0, sigma_op^2) captures filed operational delivery variability around facility "
            "effective headroom C_eff, so E[max(0, K - C_eff + eta)] = sigma_op * (phi(z) + z * Phi(z)) with "
            "z = (K - C_eff) / sigma_op, and phi / Phi denote the standard normal density and cumulative "
            "distribution functions. Expected annual forced curtailment energy E_trip(K) is the total annual "
            "curtailed MWh across 8,760 contract hours under binding fixed firm dispatch at commitment tier K MW.",
            s_body,
        ),
        Spacer(1, 4),
        KeepTogether([param_tbl]),
        Spacer(1, 8),
        Paragraph("<b>3.2 Commercial Decision Rule.</b>", s_h2),
        Paragraph(
            "Bow Valley Commercial Dispatch shall elect the single discrete bid tier K* from T025 through T150 "
            "that maximizes expected net annual contract value V(K) in CAD millions.",
            s_body,
        ),
    ]

    officepdf.build(
        path=path,
        story=story,
        title="Schedule BV-FFR-2028: 2028 AESO Firm Fast Frequency Response Bilateral Bid Terms",
        author="Mary Martinez",
        subject="2028 AESO Firm FFR Commercial Bid Schedule",
        footer="Bow Valley Hydrogen and Storage Corp. | Schedule BV-FFR-2028 | Confidential Commercial Dispatch",
        created=dt.datetime(2028, 1, 10, 17, 14, 0, tzinfo=UTC),
        modified=dt.datetime(2028, 1, 11, 19, 32, 0, tzinfo=UTC),
        producer="LibreOffice 24.8",
        page_of=True,
    )
    return path


def _write_distractors(world, rng):
    amb_2027 = world["s3_ops"]["amb_temp"][17520:26280]

    # 1) Reverse-osmosis demineralized feedwater conductivity daily logs (365 rows)
    p1 = os.path.join(TARGET_DIR, "ro_feedwater_conductivity_2027.csv")
    d0 = dt.date(2027, 1, 1)
    next_regen = int(rng.integers(10, 17))
    with open(p1, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "sample_date", "skid_id", "feed_conductivity_us_cm",
            "permeate_conductivity_us_cm", "silica_ppb", "permeate_flow_m3_hr",
            "resin_regen_flag", "water_tech",
        ])
        for i in range(365):
            dt_i = d0 + dt.timedelta(days=i)
            skid = "RO-SKID-01" if rng.random() < 0.52 else "RO-SKID-02"
            feed_c = float(np.clip(rng.normal(415.0, 28.0), 310.0, 520.0))
            perm_c = float(np.clip(rng.normal(0.085, 0.014), 0.045, 0.160))
            silica = float(np.clip(rng.normal(4.2, 0.9), 1.5, 9.0))
            flow = float(np.clip(rng.normal(24.5, 2.1), 16.0, 31.0))
            regen = "YES" if i == next_regen else "NO"
            if i == next_regen:
                next_regen = i + int(rng.integers(11, 19))
            tech = WATER_TECHS[int(rng.integers(0, len(WATER_TECHS)))]
            w.writerow([dt_i.isoformat(), skid, f"{feed_c:.1f}", f"{perm_c:.4f}", f"{silica:.2f}", f"{flow:.2f}", regen, tech])

    # 2) Liquid-hydrogen cryo-trailer boil-off dispatch logs (420 rows)
    p2 = os.path.join(TARGET_DIR, "lh2_cryo_trailer_boiloff_2027.csv")
    trailers = [f"CRYO-AB-{k:02d}" for k in range(1, 13)]
    destinations = ["Edmonton Refinery Gate", "Calgary Industrial Terminal", "Red Deer Hub", "Lethbridge Logistics Yard"]
    disp_days = np.sort(rng.integers(0, 365, size=420))
    with open(p2, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "dispatch_id", "dispatch_date", "trailer_id", "destination_terminal",
            "loaded_lh2_kg", "ambient_temp_c", "transit_hours", "boiloff_pct_per_day",
        ])
        for i in range(420):
            day_i = int(disp_days[i])
            dt_i = d0 + dt.timedelta(days=day_i)
            tr = trailers[int(rng.integers(0, len(trailers)))]
            dest = destinations[int(rng.integers(0, len(destinations)))]
            kg = float(np.clip(rng.normal(3850.0, 210.0), 3100.0, 4300.0))
            hr_i = min(len(amb_2027) - 1, day_i * 24 + int(rng.integers(7, 18)))
            amb = float(amb_2027[hr_i] + rng.normal(0.0, 0.8))
            hrs = float(np.clip(rng.normal(4.8, 1.4), 1.8, 9.5))
            boil = float(np.clip(0.32 + 0.004 * max(amb, -10.0) + rng.normal(0.0, 0.03), 0.18, 0.58))
            w.writerow([f"LH2-2027-{i+1:04d}", dt_i.isoformat(), tr, dest, f"{kg:.1f}", f"{amb:.1f}", f"{hrs:.2f}", f"{boil:.3f}"])

    # 3) Town of Strathmore industrial raw-water utility tariff workbook
    p3 = os.path.join(TARGET_DIR, "strathmore_utility_water_tariff_2028.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Water_Tariff_2028"
    ws.append(["tier_band", "monthly_volume_m3_min", "monthly_volume_m3_max", "potable_rate_cad_m3", "sewer_surcharge_cad_m3", "effective_date"])
    _style_header(ws, 6)
    bands = [
        ("Band 1 - Base Industrial", 0, 5000, 2.48, 1.12, "2028-01-01"),
        ("Band 2 - Mid Process", 5001, 15000, 2.24, 1.05, "2028-01-01"),
        ("Band 3 - High Volume", 15001, 40000, 1.98, 0.94, "2028-01-01"),
        ("Band 4 - Bulk Electrolysis", 40001, 120000, 1.76, 0.82, "2028-01-01"),
    ]
    for r_i, b in enumerate(bands, start=2):
        ws.append(list(b))
        ws.cell(row=r_i, column=4).number_format = "0.00"
        ws.cell(row=r_i, column=5).number_format = "0.00"
    for col_l, w in (("A", 28), ("B", 22), ("C", 22), ("D", 20), ("E", 22), ("F", 16)):
        ws.column_dimensions[col_l].width = w
    wb.save(p3)
    postprocess.normalize_ooxml(
        p3,
        creator="Donna Rodriguez",
        last_by="Donna Rodriguez",
        created="2027-12-20T17:05:11Z",
        modified="2028-01-04T18:19:42Z",
        title="Strathmore Industrial Water Utility Tariff 2028",
        excel=True,
        company="Town of Strathmore Utilities",
    )
    return [p1, p2, p3]


def _write_metadata_json():
    meta = {
        "task": "ag_task13",
        "version": "v5",
        "organisation": ORG,
        "geography": "Alberta, Canada (Strathmore corridor, AESO market)",
        "currency": "CAD",
        "as_of": "2028-01-12",
        "as_of_date": "2028-01-12",
        "source": "Synthetic operational simulation grounded in Alberta AESO Fast Frequency Response bilateral market structure and green-hydrogen/BESS facility telemetry (seed 132028)",
        "pull_date": "2028-01-12",
        "license": "Synthetic dataset generated for Sulfur analytical benchmark evaluation (CC-BY-4.0 / synthetic)",
        "distractor_files": [
            "ro_feedwater_conductivity_2027.csv",
            "lh2_cryo_trailer_boiloff_2027.csv",
            "strathmore_utility_water_tariff_2028.xlsx",
        ],
        "files": {
            "schedule_bv_ffr_2028.pdf": "Governing 2028 AESO Firm FFR bilateral bid schedule and commercial valuation terms",
            "bow_valley_scada_historian_etl.py": "Production pure-stdlib 2025-2027 telemetry and market conformation script",
            "bank_power_metering_2025_2027.csv": "Raw 2025-2027 3-bank hourly bidirectional net electrical export SCADA export",
            "cooling_manifold_telemetry_2025_2027.jsonl": "2025-2027 bank glycol cooling-manifold calorimeter telemetry and turnaround zero-load checks",
            "aeso_ffr_clearing_hourly_2025_2027.csv": "Raw 2025-2027 hourly AESO FFR clearing and competing supply archive",
            "aeso_intertie_maintenance_2025_2027.csv": "Scheduled 2025-2027 Alberta HVDC intertie maintenance derate calendar",
            "aeso_2028_wind_reserve_outlook.csv": "Annual 2028 AESO wind-tranche, load, and projected competing FFR supply outlook",
            "dcs_curtailment_log_2025_2027.csv": "Raw 2025-2027 hourly DCS forced curtailment energy export",
            "plant_dispatch_telemetry_2025_2027.csv": "Raw 2025-2027 hourly plant active dispatch and substation telemetry archive",
            "ems_governor_modes.db": "SQLite operational archive of 2025-2027 EMS proportional load-governor firmware blocks",
            "plant_dispatch_envelope_2028.xlsx": "2028 bank metering tag register and 6-tier discrete bid schedule",
            "ro_feedwater_conductivity_2027.csv": "Daily reverse-osmosis demineralized feedwater conductivity log",
            "lh2_cryo_trailer_boiloff_2027.csv": "Liquid-hydrogen cryo-trailer dispatch and boil-off log",
            "strathmore_utility_water_tariff_2028.xlsx": "Municipal industrial raw-water utility tariff schedule",
        },
    }
    path = os.path.join(TASK_DIR, "metadata.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return path


def build_pack(seed=core.SEED, out_root=None):
    global TASK_DIR, TARGET_DIR
    orig_task, orig_target = TASK_DIR, TARGET_DIR
    if out_root is not None:
        TASK_DIR = os.path.abspath(out_root)
        TARGET_DIR = os.path.join(TASK_DIR, "target")
    try:
        os.makedirs(TARGET_DIR, exist_ok=True)
        for fn in os.listdir(TARGET_DIR):
            fp = os.path.join(TARGET_DIR, fn)
            if os.path.isfile(fp):
                os.remove(fp)

        world = core.simulate_world(seed)
        rng = np.random.default_rng(seed + 404)

        etl_template.write_etl_script(TARGET_DIR)
        _write_bank_power_metering_csv(world, rng)
        _write_cooling_manifold_jsonl(world)
        _write_aeso_clearing_csv(world, rng)
        _write_intertie_maintenance_csv(world, rng)
        _write_2028_outlook_csv(world)
        _write_dcs_curtailment_csv(world, rng)
        _write_plant_dispatch_csv(world, rng)
        _write_ems_governor_db(world)
        _write_dispatch_envelope_xlsx()
        _write_schedule_pdf()
        _write_distractors(world, rng)
        _write_metadata_json()

        # Strictly distinct Mon-Fri business-hour America/Edmonton mtimes <= 2028-01-12
        # UTC = MST + 7h: 16:00-23:45 UTC = 09:00-16:45 MST
        # 2028-01-03 Mon, 04 Tue, 05 Wed, 06 Thu, 07 Fri, 10 Mon, 11 Tue, 12 Wed
        fallback_mtimes = {
            "ro_feedwater_conductivity_2027.csv": dt.datetime(2028, 1, 3, 18, 44, 12, tzinfo=UTC),
            "lh2_cryo_trailer_boiloff_2027.csv": dt.datetime(2028, 1, 5, 19, 7, 26, tzinfo=UTC),
            "bank_power_metering_2025_2027.csv": dt.datetime(2028, 1, 5, 16, 41, 8, tzinfo=UTC),
            "cooling_manifold_telemetry_2025_2027.jsonl": dt.datetime(2028, 1, 5, 21, 18, 40, tzinfo=UTC),
            "bow_valley_scada_historian_etl.py": dt.datetime(2028, 1, 6, 19, 14, 22, tzinfo=UTC),
            "aeso_ffr_clearing_hourly_2025_2027.csv": dt.datetime(2028, 1, 7, 17, 18, 36, tzinfo=UTC),
            "aeso_intertie_maintenance_2025_2027.csv": dt.datetime(2028, 1, 7, 20, 33, 14, tzinfo=UTC),
            "dcs_curtailment_log_2025_2027.csv": dt.datetime(2028, 1, 10, 17, 5, 44, tzinfo=UTC),
            "plant_dispatch_telemetry_2025_2027.csv": dt.datetime(2028, 1, 10, 21, 12, 18, tzinfo=UTC),
            "ems_governor_modes.db": dt.datetime(2028, 1, 10, 22, 37, 6, tzinfo=UTC),
            "aeso_2028_wind_reserve_outlook.csv": dt.datetime(2028, 1, 11, 16, 29, 50, tzinfo=UTC),
        }
        postprocess.own_mtimes(TARGET_DIR, fallback_mtimes)

        zip_path = os.path.join(TASK_DIR, "target.zip")
        postprocess.zip_folder(TARGET_DIR, zip_path, zone="America/Edmonton")
        return world, zip_path
    finally:
        TASK_DIR, TARGET_DIR = orig_task, orig_target


if __name__ == "__main__":
    _, zp = build_pack()
    files = sorted(os.listdir(TARGET_DIR))
    print(f"Built {len(files)} target files and {zp}")
