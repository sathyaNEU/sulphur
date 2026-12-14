#!/usr/bin/env python3
"""
ag_task14 v4 -- Multi-Format Operational Input Pack Builder
Generates 11 realistic South Australian utility operational files under ag_task14/target/,
cuts deterministic ag_task14/target.zip, and writes provenance ag_task14/metadata.json outside target/.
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
from typing import Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

sys.path.insert(0, GEN_DIR)
import core  # noqa: E402
import etl_template  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Torrens Valley Energy Co-operative Ltd"
ADELAIDE_TZ = ZoneInfo("Australia/Adelaide")
UTC_TZ = dt.timezone.utc
EPOCH_2025 = dt.datetime(2025, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)

# 12 South Australian distribution feeders across 4 zones (non-alphabetical operational order)
FEEDER_META = [
    ("FDR_AH_104", "Mount Barker ZS", "Adelaide Hills", 48.6, 11.0),
    ("FDR_BA_211", "Tanunda ZS", "Barossa", 61.2, 11.0),
    ("FDR_FL_307", "Victor Harbor ZS", "Fleurieu", 53.8, 11.0),
    ("FDR_EY_419", "Port Lincoln ZS", "Eyre", 74.5, 33.0),
    ("FDR_AH_118", "Hahndorf ZS", "Adelaide Hills", 41.9, 11.0),
    ("FDR_BA_224", "Nuriootpa ZS", "Barossa", 57.4, 11.0),
    ("FDR_FL_315", "Goolwa ZS", "Fleurieu", 46.2, 11.0),
    ("FDR_EY_431", "Tumby Bay ZS", "Eyre", 82.1, 33.0),
    ("FDR_BA_239", "Gawler East ZS", "Barossa", 39.7, 11.0),
    ("FDR_FL_328", "Strathalbyn ZS", "Fleurieu", 58.9, 11.0),
    ("FDR_EY_446", "Cummins ZS", "Eyre", 91.4, 33.0),
    ("FDR_AH_127", "Clare Valley ZS", "Adelaide Hills", 64.3, 11.0),
]

SUB_ALIASES_RAW = {
    "Mount Barker ZS": ["Mount Barker ZS", "MT_BARKER_ZS", "Mt Barker"],
    "Hahndorf ZS": ["Hahndorf ZS", "HAHNDORF_ZS", "Hahndorf"],
    "Tanunda ZS": ["Tanunda ZS", "TANUNDA_ZS", "Tanunda"],
    "Nuriootpa ZS": ["Nuriootpa ZS", "NURIOOTPA_ZS", "Nuriootpa"],
    "Gawler East ZS": ["Gawler East ZS", "GAWLER_EAST_ZS", "Gawler East"],
    "Victor Harbor ZS": ["Victor Harbor ZS", "VICTOR_HARBOR_ZS", "Victor Harbor"],
    "Goolwa ZS": ["Goolwa ZS", "GOOLWA_ZS", "Goolwa"],
    "Strathalbyn ZS": ["Strathalbyn ZS", "STRATHALBYN_ZS", "Strathalbyn"],
    "Port Lincoln ZS": ["Port Lincoln ZS", "PORT_LINCOLN_ZS", "Port Lincoln"],
    "Tumby Bay ZS": ["Tumby Bay ZS", "TUMBY_BAY_ZS", "Tumby Bay"],
    "Cummins ZS": ["Cummins ZS", "CUMMINS_ZS", "Cummins"],
    "Clare Valley ZS": ["Clare Valley ZS", "CLARE_VALLEY_ZS", "Clare Valley"],
}

DIAG_CODES = ("COMMISSION_TEST", "LOOPBACK_DRILL", "METER_LAB_BENCH")
FY_DIAG_CODES = ("SIM_INJECT", "CAL_CHECK_SKIP")
CREW_NAMES = ("Nicholas Cabrera", "Dana Sullivan", "Jim Andrade", "Christine Clements")

# 4 seasonal 5-day synchronized campaigns (120 hr each = 480 hr total, all in 2026)
CAMPAIGN_BASES = (
    ("Summer_2026", dt.datetime(2026, 1, 12, 0, 0, 0, tzinfo=UTC_TZ)),
    ("Autumn_2026", dt.datetime(2026, 4, 4, 0, 0, 0, tzinfo=UTC_TZ)),
    ("Winter_2026", dt.datetime(2026, 7, 13, 0, 0, 0, tzinfo=UTC_TZ)),
    ("Spring_2026", dt.datetime(2026, 10, 12, 0, 0, 0, tzinfo=UTC_TZ)),
)


def _fmt_mixed_ts(ts_utc: dt.datetime, rng: np.random.Generator, millis: bool = False) -> Tuple[str, int]:
    """Format a UTC timestamp using realistic mixed ISO (+09:30/+10:30/Z) and AU DD/MM/YYYY ACST/ACDT conventions."""
    local_dt = ts_utc.astimezone(ADELAIDE_TZ)
    fold_bit = int(local_dt.fold)
    u = float(rng.random())
    frac = f".{ts_utc.microsecond // 1000:03d}" if millis else ""
    if u < 0.48:
        return ts_utc.strftime("%Y-%m-%dT%H:%M:%S") + frac + "Z", fold_bit
    if u < 0.80:
        off = local_dt.utcoffset()
        tot_m = int(off.total_seconds() // 60)
        oh, om = divmod(abs(tot_m), 60)
        sgn = "+" if tot_m >= 0 else "-"
        return local_dt.strftime("%Y-%m-%dT%H:%M:%S") + frac + f"{sgn}{oh:02d}:{om:02d}", fold_bit
    zname = local_dt.tzname() or "ACST"
    return local_dt.strftime("%d/%m/%Y %H:%M:%S") + frac + f" {zname}", fold_bit


def _write_governing_schedule_pdf(out_path: str) -> None:
    """Build schedule_tvec_ulr_2028.pdf via LibreOffice Writer (officepdf.build). Pure WHAT, zero HOW."""
    st_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor("#102A43"), spaceAfter=4)
    st_sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=9.5, leading=13, textColor=colors.HexColor("#486581"), spaceAfter=10)
    st_h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#102A43"), spaceBefore=10, spaceAfter=4)
    st_h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=9.8, leading=13.5, textColor=colors.HexColor("#243B53"), spaceBefore=6, spaceAfter=3)
    st_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=colors.HexColor("#1F2933"), spaceAfter=5)
    st_note = ParagraphStyle("Note", fontName="Helvetica-Oblique", fontSize=8.5, leading=12, textColor=colors.HexColor("#52606D"), spaceAfter=4)

    story = [
        Paragraph("TORRENS VALLEY ENERGY CO-OPERATIVE LTD", st_sub),
        Paragraph("Schedule TVEC-ULR-2028: Unrecovered Distribution Loss Ratio Statutory Reopener Basis", st_title),
        Paragraph(
            "<b>Document Reference:</b> TVEC-ULR-2028-REV2   |   <b>Issued:</b> 10 February 2028   |   "
            "<b>As-Of Cutoff:</b> 14 February 2028   |   <b>Authority:</b> Head of Network Regulatory Affairs and Energy Balance (Travis Chavez)",
            st_note,
        ),
        Spacer(1, 4),
        Paragraph("1. Statutory Determination Scope and Telemetry Conformation", st_h1),
        Paragraph(
            "1.1 Regulatory Question and Determination Window. Under South Australian member-owned distribution tariff "
            "covenants, Torrens Valley Energy Co-operative Ltd must lodge a statutory network tariff reopener whenever "
            "its projected annual Unrecovered Distribution Loss Ratio (ULR) reaches or exceeds 8.50 percent in any "
            "Australian fiscal year (1 July to 30 June) across the four-year regulatory control window FY2028 through "
            "FY2031. The filing determination names the earliest fiscal year in FY2028 to FY2031 with ULR(y) greater than "
            "or equal to 8.50 percent, or NO_REOPENER if all four fiscal years remain below 8.50 percent. All empirical "
            "operational archives close on 31 December 2027 UTC prior to the 14 February 2028 as-of cutoff.",
            st_body,
        ),
        Paragraph(
            "1.2 Telemetry Staging and Conformation Rules. Prior to engineering estimation, raw operational field "
            "exports must be conformed to canonical UTC timestamps (realigning South Australian ACST +09:30 and ACDT "
            "+10:30 local records including April autumn daylight-saving transitions) and canonical engineering units "
            "(Amperes, Ohms, and GWh per year). Commissioning, loopback, and bench diagnostic frames "
            "(COMMISSION_TEST, LOOPBACK_DRILL, METER_LAB_BENCH, SIM_INJECT, RTU_WARMUP, CAL_CHECK_SKIP) are "
            "excluded. Where multiple export batches or retransmissions exist for the same entity-time key, the latest "
            "reconciled export batch revision and unwrapped 16-bit sequence transmission governs.",
            st_body,
        ),
        Paragraph("2. Loss Component Definitions (FY2028 to FY2031)", st_h1),
        Paragraph("2.1 Medium-Voltage Feeder Conductor Joule Heating Loss -- E_cond(y)", st_h2),
        Paragraph(
            "Across the co-operative's twelve rural medium-voltage feeder trunks, physical conductor Joule heating "
            "integrates instantaneous squared current I_f(t)^2 continuously over each operating year. Field SCADA "
            "integrating meters archive uniform 15-minute interval-averaged feeder current I_bar_f(t) over 6,000 "
            "consecutive intervals per feeder. Decomposing continuous-time feeder current into its periodic diurnal "
            "mean load profile mu_f(t) and stationary zero-mean sub-hourly distributed-generation fluctuation X_f(t) "
            "gives instantaneous mean-square current E[I_f(t)^2] = E[mu_f^2] + E[X_f^2]. Across FY2028 to FY2031, "
            "periodic diurnal mean load scales by filed load factor L_y and instantaneous sub-hourly fluctuation "
            "standard deviation scales by filed distributed-generation volatility factor kappa_y. Expected annual "
            "conductor Joule heating loss (GWh/yr) is:",
            st_body,
        ),
        Paragraph(
            "<b>E_cond(y) = sum_{f=1..12} R_eff,f * [ (L_y^2) * E[mu_f^2] + (kappa_y^2) * E[X_f^2] ] * 8,760 / 1,000,000,000</b>",
            st_body,
        ),
        Paragraph(
            "where R_eff,f is each feeder's filed effective three-phase trunk conductor resistance (in Ohms) recorded "
            "in the network regulatory outlook register.",
            st_body,
        ),
        Paragraph("2.2 Frequency-Dependent Harmonic Eddy-Current Loss -- E_eddy(y)", st_h2),
        Paragraph(
            "High-penetration inverter switching and industrial variable-speed drives induce periodic current oscillations "
            "on the twelve distribution feeders. Following IEEE C57.110 frequency-squared eddy-current and dielectric "
            "heating physics, continuous-time dynamic eddy-current power loss scales with the stationary continuous-time "
            "mean-square current slew rate E[(dI/dt)^2] (in A^2/hr^2) of the underlying periodic feeder current "
            "oscillations (excluding white instrument measurement noise). Expected annual harmonic eddy-current loss "
            "(GWh/yr) across FY2028 to FY2031 is:",
            st_body,
        ),
        Paragraph(
            "<b>E_eddy(y) = 12 * c_eddy * (gamma_y^2) * E[(dI/dt)^2] * 8,760 / 1,000,000</b>",
            st_body,
        ),
        Paragraph(
            "where c_eddy = 0.0074 kW / (A^2/hr^2) is the filed co-operative eddy-loss coefficient and gamma_y is the "
            "filed FY2028 to FY2031 inverter-connected current growth multiplier.",
            st_body,
        ),
        Paragraph("2.3 Three-Phase Neutral-Return Conductor Loss -- E_neutral(y)", st_h2),
        Paragraph(
            "Across Torrens Valley's twelve distribution feeder zones (each with filed effective neutral-return resistance "
            "R_neutral_zone = 16.5 Ohm, aggregate 198.0 Ohm), forty-eight single-phase distribution laterals carry hourly "
            "branch current I_m(h) (m = 1..48). Each lateral is permanently wired to one of the three balanced 120-degree "
            "AC phases (A, B, or C); legacy GIS phase designations are unrecorded in the current asset register. By "
            "three-phase AC current conservation, the substation neutral-bond return current magnitude I_N(h) equals the "
            "120-degree vector sum of the forty-eight lateral currents, monitored across four synchronized seasonal "
            "five-day campaigns (480 hours). Evaluating neutral return across the filed FY2028 to FY2031 representative "
            "seasonal hourly lateral operating profiles (96 hours per fiscal year), expected annual neutral-return loss "
            "(GWh/yr) is:",
            st_body,
        ),
        Paragraph(
            "<b>E_neutral(y) = 12 * R_neutral_zone * E[I_N(y)^2] * 8,760 / 1,000,000,000</b>",
            st_body,
        ),
        Paragraph(
            "where E[I_N(y)^2] is the arithmetic mean of squared neutral-return current I_N(h)^2 across the 96 filed "
            "representative seasonal hours of fiscal year y.",
            st_body,
        ),
        Paragraph("3. Unrecovered Distribution Loss Ratio Formula and Specification Standard", st_h1),
        Paragraph(
            "3.1 Statutory ULR Definition. Under South Australian energy-balance accounting, total annual unrecovered "
            "distribution loss E_loss(y) equals the sum of conductor Joule heating, harmonic eddy-current loss, "
            "neutral-return loss, and fixed transformer iron-core and station auxiliary loss E_core_fixed = 18.00 GWh/yr. "
            "With filed net annual billed metered sales E_billed_sales(y) (GWh/yr), total network energy injected is "
            "E_billed_sales(y) + E_loss(y), and the statutory ULR for fiscal year y is:",
            st_body,
        ),
        Paragraph(
            "<b>E_loss(y) = E_cond(y) + E_eddy(y) + E_neutral(y) + 18.00</b>",
            st_body,
        ),
        Paragraph(
            "<b>ULR(y) = E_loss(y) / [ E_billed_sales(y) + E_loss(y) ] * 100%</b>",
            st_body,
        ),
        Spacer(1, 4),
    ]

    tbl_data = [
        ["Parameter", "Symbol", *core.YEARS, "Unit"],
        ["Net annual billed metered sales", "E_billed_sales", *[f"{core.E_BILLED_SALES_GWH[y]:,.1f}" for y in core.YEARS], "GWh/yr"],
        ["Fixed iron-core and aux loss", "E_core_fixed", *[f"{core.E_CORE_FIXED_GWH:.2f}" for _ in core.YEARS], "GWh/yr"],
        ["Diurnal mean load scale factor", "L_y", *[f"{core.S1_L_SCALE[y]:.2f}" for y in core.YEARS], "ratio"],
        ["Sub-hourly DER volatility factor", "kappa_y", *[f"{core.S1_KAPPA[y]:.2f}" for y in core.YEARS], "ratio"],
        ["Inverter harmonic current factor", "gamma_y", *[f"{core.S2_GAMMA[y]:.2f}" for y in core.YEARS], "ratio"],
        ["Zone neutral-return resistance", "R_neutral_zone", *[f"{core.S3_R_NEUTRAL_ZONE_OHM:.1f}" for _ in core.YEARS], "Ohm"],
        ["Statutory ULR reopener ceiling", "ULR_max", *[f"{core.ULR_LINE_PCT:.2f}%" for _ in core.YEARS], "percent"],
    ]
    tbl = Table(tbl_data, colWidths=[152, 72, 46, 46, 46, 46, 52])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102A43")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (1, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BCCCDC")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    story.append(KeepTogether([tbl, Spacer(1, 6)]))

    story.append(Paragraph(
        "3.2 Model Specification Selection Criterion. Where multiple estimation approaches are evaluated for any loss "
        "component, the filing must adopt the specification that reconciles consistently with all internal operational "
        "diagnostics and physical conservation properties present in the historical 2025 to 2027 archive. All "
        "calculations must carry full internal floating-point precision through to final percentage ULR(y). "
        "Approved for regulatory filing by Travis Chavez, Head of Network Regulatory Affairs and Energy Balance, "
        "Torrens Valley Energy Co-operative Ltd, Adelaide, South Australia.",
        st_body,
    ))

    officepdf.build(
        out_path,
        story,
        title="Schedule TVEC-ULR-2028 -- Unrecovered Distribution Loss Ratio Statutory Reopener Basis",
        author="Travis Chavez",
        subject="FY2028-FY2031 ULR Reopener Basis",
        footer="Torrens Valley Energy Co-operative Ltd | Schedule TVEC-ULR-2028 | Issued 10 Feb 2028",
        created=dt.datetime(2028, 2, 10, 3, 18, 42, tzinfo=UTC_TZ),
        modified=dt.datetime(2028, 2, 10, 4, 41, 15, tzinfo=UTC_TZ),
    )


def _write_feeder_15min_csv(world: dict, out_path: str, rng: np.random.Generator) -> dict:
    """Build mv_feeder_15min_current_2025_2027.csv (Large Messy CSV #1, ~75,200 raw -> 72,000 staged)."""
    y_15m = world["s1"]["y_15m"]
    # Anchor 6,000 x 15-min intervals (62.5 days) across SA April 5, 2026 autumn DST fold!
    base_utc = dt.datetime(2026, 3, 5, 0, 0, 0, tzinfo=UTC_TZ)

    fieldnames = [
        "feeder_id", "substation_name", "zone_name", "interval_idx",
        "interval_end_timestamp", "dst_fold", "avg_current_reading",
        "current_unit", "ambient_temp_c", "export_batch_id", "seq_16bit", "frame_status",
    ]
    rows: List[dict] = []
    seq_cur = 12400
    alt_dup_count = 0
    diag_count = 0

    for f_idx, fm in enumerate(FEEDER_META):
        fid, canon_sub, zone_name, _, _ = fm
        aliases = SUB_ALIASES_RAW[canon_sub]
        arr = y_15m[f_idx]
        temp_cur = float(rng.normal(21.4, 1.8))
        for k in range(len(arr)):
            ts_utc = base_utc + dt.timedelta(minutes=15 * k)
            ts_str, fold_bit = _fmt_mixed_ts(ts_utc, rng, millis=False)
            val_a = float(arr[k])
            if float(rng.random()) < 0.20:
                c_val, c_unit = round(val_a / 1000.0, 7), "kA"
            else:
                c_val, c_unit = round(val_a, 6), "A"
            sub_raw = aliases[int(rng.integers(0, len(aliases)))]
            # Peak around 15:00 Adelaide local time (~05:00 UTC -> k%96 == 20, sin peak at +pi/2 when offset -4 -> 20-(-4)=24=quarter day)
            diurnal_t = 22.0 + 5.2 * math.sin(2.0 * math.pi * (k + 4) / 96.0)
            temp_cur = 0.94 * temp_cur + 0.06 * diurnal_t + float(rng.normal(0.0, 0.25))
            temp_c = round(temp_cur, 2)
            seq_cur = (seq_cur + int(rng.integers(1, 4))) % 65536

            rows.append({
                "feeder_id": fid,
                "substation_name": sub_raw,
                "zone_name": zone_name,
                "interval_idx": k,
                "interval_end_timestamp": ts_str,
                "dst_fold": fold_bit,
                "avg_current_reading": c_val,
                "current_unit": c_unit,
                "ambient_temp_c": temp_c,
                "export_batch_id": "EXP-2026Q2-R2",
                "seq_16bit": seq_cur,
                "frame_status": "VERIFIED",
            })

            # Duplicate re-transmission in alternate local ACST/ACDT vs UTC clock string during SA April fold
            # plus occasional gateway clock replays (~280 total): collapsed cleanly by 1-line epoch barrier guard,
            # leaked silently as excess duplicate rows when guard is removed!
            local_naive = ts_utc.astimezone(ADELAIDE_TZ).replace(tzinfo=None)
            in_fold = (local_naive.month == 4 and local_naive.day == 5 and local_naive.hour == 2)
            if in_fold or float(rng.random()) < 0.0028:
                alt_dup_count += 1
                if "Z" not in ts_str:
                    alt_ts = ts_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
                else:
                    loc_d = ts_utc.astimezone(ADELAIDE_TZ)
                    alt_ts = loc_d.strftime("%d/%m/%Y %H:%M:%S ") + (loc_d.tzname() or "ACST")
                rows.append({
                    "feeder_id": fid,
                    "substation_name": sub_raw,
                    "zone_name": zone_name,
                    "interval_idx": k,
                    "interval_end_timestamp": alt_ts,
                    "dst_fold": fold_bit,
                    "avg_current_reading": round(val_a * float(rng.uniform(0.94, 1.06)), 6),
                    "current_unit": "A",
                    "ambient_temp_c": temp_c,
                    "export_batch_id": "EXP-2026Q2-R1",
                    "seq_16bit": seq_cur,
                    "frame_status": "OK",
                })

            # ~3.1% diagnostic bench/loopback frames
            if float(rng.random()) < 0.031:
                diag_count += 1
                d_code = DIAG_CODES[int(rng.integers(0, len(DIAG_CODES)))]
                rows.append({
                    "feeder_id": fid,
                    "substation_name": sub_raw,
                    "zone_name": zone_name,
                    "interval_idx": k,
                    "interval_end_timestamp": ts_str,
                    "dst_fold": fold_bit,
                    "avg_current_reading": round(float(rng.uniform(-45.0, 260.0)), 4),
                    "current_unit": "A",
                    "ambient_temp_c": temp_c,
                    "export_batch_id": "EXP-2026Q2-R2",
                    "seq_16bit": (seq_cur + 1) % 65536,
                    "frame_status": d_code,
                })

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"raw_rows": len(rows), "staged_expected": int(y_15m.size), "alt_dups": alt_dup_count, "diag": diag_count}


def _write_harmonic_polls_ndjson(world: dict, out_path: str, rng: np.random.Generator) -> dict:
    """Build inverter_harmonic_current_polls_2025_2027.ndjson with irregular timestamps and late stale backfills."""
    t_polls = world["s2"]["t_polls"]
    i_obs = world["s2"]["i_obs"]
    monitors = ("PQ_BUS_AH01", "PQ_BUS_BA02", "PQ_BUS_FL03", "PQ_BUS_EY04")

    records: List[dict] = []
    backfill_records: List[dict] = []
    poll_num = 20500
    seq_cur = 4200
    diag_count = 0

    for idx in range(len(t_polls)):
        poll_num += int(rng.integers(1, 4))
        pid = f"PQP-{poll_num:06d}"
        ts_utc = EPOCH_2025 + dt.timedelta(seconds=round(float(t_polls[idx]) * 3600.0, 3))
        yr = ts_utc.year
        qtr = ((ts_utc.month - 1) // 3) + 1
        batch_id = f"EXP-{yr}Q{qtr}-R2"
        ts_str, fold_bit = _fmt_mixed_ts(ts_utc, rng, millis=True)
        mon = monitors[int(rng.integers(0, len(monitors)))]
        bus_kv = round(float(rng.normal(11.08, 0.14)), 4)

        val_a = float(i_obs[idx])
        if float(rng.random()) < 0.18:
            reading, unit = round(val_a / 1000.0, 7), "kA"
        else:
            reading, unit = round(val_a, 6), "A"

        seq_cur = (seq_cur + int(rng.integers(1, 5))) % 65536
        rec = {
            "poll_id": pid,
            "monitor_id": mon,
            "poll_timestamp": ts_str,
            "dst_fold": fold_bit,
            "current_reading": reading,
            "current_unit": unit,
            "bus_voltage_kv": bus_kv,
            "export_batch_id": batch_id,
            "seq_16bit": seq_cur,
            "frame_status": "VERIFIED",
        }
        records.append(rec)

        # ~4.5% late-arriving stale same-quarter backfill frames (older batch revision EXP-YYYYQ#-R1-BF < R2)
        if float(rng.random()) < 0.045:
            stale_batch = f"EXP-{yr}Q{qtr}-R1-BF"
            corrupt_a = round(max(15.0, val_a * float(rng.uniform(0.55, 0.72))), 6)
            backfill_records.append({
                "poll_id": pid,
                "monitor_id": mon,
                "poll_timestamp": ts_str,
                "dst_fold": fold_bit,
                "current_reading": corrupt_a,
                "current_unit": "A",
                "bus_voltage_kv": bus_kv,
                "export_batch_id": stale_batch,
                "seq_16bit": seq_cur,
                "frame_status": "SETTLED",
            })

        # ~3.0% diagnostic loopback/bench records
        if float(rng.random()) < 0.030:
            diag_count += 1
            d_code = DIAG_CODES[int(rng.integers(0, len(DIAG_CODES)))]
            records.append({
                "poll_id": f"PQP-DIAG-{poll_num:06d}",
                "monitor_id": mon,
                "poll_timestamp": ts_str,
                "dst_fold": fold_bit,
                "current_reading": round(float(rng.uniform(45.0, 290.0)), 4),
                "current_unit": "A",
                "bus_voltage_kv": bus_kv,
                "export_batch_id": batch_id,
                "seq_16bit": (seq_cur + 1) % 65536,
                "frame_status": d_code,
            })

    all_lines = records + backfill_records
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for obj in all_lines:
            fh.write(json.dumps(obj, separators=(",", ":")) + "\n")
    return {"raw_rows": len(all_lines), "staged_expected": len(t_polls), "stale_backfills": len(backfill_records), "diag": diag_count}


def _make_lateral_ids(rng: np.random.Generator) -> List[str]:
    """Generate 48 realistic non-constant-step South Australian single-phase lateral IDs (zero phase hints)."""
    ids: List[str] = []
    num = 107
    for _ in range(core.S3_M_LATERALS):
        num += int(rng.integers(2, 7))
        ids.append(f"LAT-{num:03d}")
    return ids


def _campaign_ts(hr_idx: int) -> Tuple[str, dt.datetime]:
    camp = hr_idx // 120
    off_h = hr_idx % 120
    label, base = CAMPAIGN_BASES[camp]
    return label, base + dt.timedelta(hours=off_h)


def _write_neutral_ct_sqlite(world: dict, lateral_ids: List[str], out_path: str, rng: np.random.Generator) -> dict:
    """Build substation_neutral_ct_2025_2027.sqlite with lateral_registry (NO phase labels), substation_neutral_ct, and patrol notes."""
    if os.path.exists(out_path):
        os.remove(out_path)
    conn = sqlite3.connect(out_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE lateral_registry (
            lateral_id TEXT PRIMARY KEY,
            feeder_id TEXT NOT NULL,
            substation_name TEXT NOT NULL,
            zone_name TEXT NOT NULL,
            customer_count INTEGER NOT NULL,
            meter_model TEXT NOT NULL
        )
    """)
    meter_models = ("EDMI-Mk7C", "Landis+Gyr-E350", "Secure-Sprint350", "Itron-ACE2000")
    reg_rows = []
    for idx, lid in enumerate(lateral_ids):
        fm = FEEDER_META[idx % len(FEEDER_META)]
        cust = int(rng.integers(24, 92))
        mmod = meter_models[int(rng.integers(0, len(meter_models)))]
        reg_rows.append((lid, fm[0], fm[1], fm[2], cust, mmod))
    cur.executemany("INSERT INTO lateral_registry VALUES (?, ?, ?, ?, ?, ?)", reg_rows)

    cur.execute("""
        CREATE TABLE substation_neutral_ct (
            reading_id TEXT NOT NULL,
            campaign_hour_idx INTEGER NOT NULL,
            season_label TEXT NOT NULL,
            reading_timestamp TEXT NOT NULL,
            neutral_current_val REAL NOT NULL,
            current_unit TEXT NOT NULL,
            substation_name TEXT NOT NULL,
            export_batch_id TEXT NOT NULL,
            seq_16bit INTEGER NOT NULL,
            frame_status TEXT NOT NULL
        )
    """)

    in_obs = world["s3"]["in_obs_hist"]
    rows_to_insert: List[Tuple] = []
    rid_num = 30400
    seq_cur = 2210
    superseded_pairs = 0
    diag_count = 0

    for h_idx in range(len(in_obs)):
        rid_num += int(rng.integers(2, 7))
        rid = f"NCT-{rid_num:06d}"
        s_label, ts_utc = _campaign_ts(h_idx)
        qtr = ((ts_utc.month - 1) // 3) + 1
        batch_r1 = f"EXP-2026Q{qtr}-R1"
        batch_r2 = f"EXP-2026Q{qtr}-R2"
        ts_str, _ = _fmt_mixed_ts(ts_utc, rng, millis=False)
        val_a = float(in_obs[h_idx])
        if float(rng.random()) < 0.22:
            c_val, c_unit = round(val_a / 1000.0, 7), "kA"
        else:
            c_val, c_unit = round(val_a, 6), "A"
        sub_raw = SUB_ALIASES_RAW["Mount Barker ZS"][int(rng.integers(0, 3))]
        seq_cur = (seq_cur + int(rng.integers(1, 6))) % 65536

        # ~20% amended -REV2 revisions (~95 pairs): collapsed cleanly onto canonical reading_id by guard,
        # leaked silently as excess duplicate rows if 1-line guard is deleted!
        if float(rng.random()) < 0.20:
            superseded_pairs += 1
            prelim = round(max(1.0, val_a * float(rng.uniform(0.70, 1.30))), 6)
            rows_to_insert.append((rid, h_idx, s_label, ts_str, prelim, "A", sub_raw, batch_r1, seq_cur, "RECONCILED"))
            seq_cur = (seq_cur + int(rng.integers(1, 5))) % 65536
            rows_to_insert.append((f"{rid}-REV2", h_idx, s_label, ts_str, c_val, c_unit, sub_raw, batch_r2, seq_cur, "AMENDED"))
        else:
            rows_to_insert.append((rid, h_idx, s_label, ts_str, c_val, c_unit, sub_raw, batch_r1, seq_cur, "SETTLED"))

        if float(rng.random()) < 0.08:
            diag_count += 1
            d_code = DIAG_CODES[int(rng.integers(0, len(DIAG_CODES)))]
            seq_cur = (seq_cur + 1) % 65536
            rows_to_insert.append((f"NCT-DIAG-{rid_num:06d}", h_idx, s_label, ts_str, round(float(rng.uniform(8.0, 195.0)), 4), "A", sub_raw, batch_r1, seq_cur, d_code))

    perm = rng.permutation(len(rows_to_insert))
    cur.executemany(
        "INSERT INTO substation_neutral_ct VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [rows_to_insert[i] for i in perm],
    )

    cur.execute("""
        CREATE TABLE substation_patrol_notes (
            patrol_id TEXT PRIMARY KEY,
            substation_name TEXT NOT NULL,
            patrol_date TEXT NOT NULL,
            inspector TEXT NOT NULL,
            note_text TEXT NOT NULL
        )
    """)
    note_templates = [
        "Visual thermal scan completed along 11kV air-break switch span; hardware clear.",
        "Insulator wash scheduled ahead of peak wind corridor; clearance within spec.",
        "Neutral earthing resistor cabinet seal replaced and earth-grid continuity verified nominal.",
        "Padmount kiosk lock serviced and busbar torque inspection logged clear.",
        "Pole-top fuse carrier aligned after routine line crew patrol; no defect logged.",
        "Underground pit lid inspected for storm drainage runoff; dry on inspection.",
    ]
    patrol_rows = []
    pid = 4100
    for _ in range(132):
        pid += int(rng.integers(2, 9))
        s_pick = FEEDER_META[int(rng.integers(0, len(FEEDER_META)))][1]
        day_off = int(rng.integers(15, 1085))
        p_dt_obj = dt.date(2025, 1, 1) + dt.timedelta(days=day_off)
        if p_dt_obj.month == 12 and p_dt_obj.day in (25, 26):
            p_dt_obj += dt.timedelta(days=3)
        p_dt = p_dt_obj.isoformat()
        insp = CREW_NAMES[int(rng.integers(0, len(CREW_NAMES)))]
        txt = note_templates[int(rng.integers(0, len(note_templates)))]
        patrol_rows.append((f"PAT-{pid:05d}", s_pick, p_dt, insp, txt))
    cur.executemany("INSERT INTO substation_patrol_notes VALUES (?, ?, ?, ?, ?)", patrol_rows)

    conn.commit()
    conn.execute("VACUUM")
    conn.close()
    return {"raw_rows": len(rows_to_insert), "staged_expected": len(in_obs), "superseded_pairs": superseded_pairs, "diag": diag_count}


def _write_lateral_hist_csv(world: dict, lateral_ids: List[str], out_path: str, rng: np.random.Generator) -> dict:
    """Build lateral_hourly_current_2025_2027.csv (Large Messy CSV #2, ~24,400 raw -> 23,040 staged)."""
    I_hist = world["s3"]["I_lat_hist"]  # (480, 48)
    fieldnames = [
        "campaign_hour_idx", "lateral_id", "reading_timestamp",
        "lateral_current_val", "current_unit", "export_batch_id", "seq_16bit", "frame_status",
    ]
    rows: List[dict] = []
    seq_cur = 7400
    dup_count = 0
    diag_count = 0

    for h_idx in range(I_hist.shape[0]):
        _, ts_utc = _campaign_ts(h_idx)
        qtr = ((ts_utc.month - 1) // 3) + 1
        b_r1 = f"EXP-2026Q{qtr}-R1"
        b_r2 = f"EXP-2026Q{qtr}-R2"
        for m_idx, lid in enumerate(lateral_ids):
            ts_str, _ = _fmt_mixed_ts(ts_utc, rng, millis=False)
            val_a = float(I_hist[h_idx, m_idx])
            if float(rng.random()) < 0.22:
                c_val, c_unit = round(val_a * 1000.0, 3), "mA"
            else:
                c_val, c_unit = round(val_a, 6), "A"
            seq_cur = (seq_cur + int(rng.integers(1, 5))) % 65536

            if float(rng.random()) < 0.024:
                dup_count += 1
                rows.append({
                    "campaign_hour_idx": h_idx,
                    "lateral_id": lid,
                    "reading_timestamp": ts_str,
                    "lateral_current_val": round(val_a * float(rng.uniform(0.82, 1.18)), 6),
                    "current_unit": "A",
                    "export_batch_id": b_r1,
                    "seq_16bit": seq_cur,
                    "frame_status": "RECONCILED",
                })
                seq_cur = (seq_cur + 1) % 65536
                rows.append({
                    "campaign_hour_idx": h_idx,
                    "lateral_id": lid,
                    "reading_timestamp": ts_str,
                    "lateral_current_val": c_val,
                    "current_unit": c_unit,
                    "export_batch_id": b_r2,
                    "seq_16bit": seq_cur,
                    "frame_status": "VERIFIED",
                })
            else:
                rows.append({
                    "campaign_hour_idx": h_idx,
                    "lateral_id": lid,
                    "reading_timestamp": ts_str,
                    "lateral_current_val": c_val,
                    "current_unit": c_unit,
                    "export_batch_id": b_r1,
                    "seq_16bit": seq_cur,
                    "frame_status": "SETTLED",
                })

            if float(rng.random()) < 0.036:
                diag_count += 1
                rows.append({
                    "campaign_hour_idx": h_idx,
                    "lateral_id": lid,
                    "reading_timestamp": ts_str,
                    "lateral_current_val": round(float(rng.uniform(-12.0, 68.0)), 4),
                    "current_unit": "A",
                    "export_batch_id": b_r1,
                    "seq_16bit": (seq_cur + 1) % 65536,
                    "frame_status": DIAG_CODES[int(rng.integers(0, len(DIAG_CODES)))],
                })

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"raw_rows": len(rows), "staged_expected": int(I_hist.size), "dups": dup_count, "diag": diag_count}


def _write_lateral_fy_csv(world: dict, lateral_ids: List[str], out_path: str, rng: np.random.Generator) -> dict:
    """Build lateral_fy2028_2031_profiles.csv (~19,450 raw -> 18,432 staged) with 16-bit sequence rollover."""
    I_fy = world["s3"]["I_lat_fy"]
    fieldnames = [
        "fiscal_year", "profile_hour_idx", "lateral_id", "profile_timestamp",
        "forecast_current_val", "current_unit", "export_batch_id", "seq_16bit", "frame_status",
    ]
    rows: List[dict] = []
    # Start raw 16-bit sequence at 47800 so that partway through FY2031 (after 17,735 rows) it wraps past 65535 -> 0!
    # With guard intact: unwrapped_seq climbs past 65536 cleanly -> exact 18,432 rows!
    # With 1-line guard deleted: wrapped seq 0..696 gets silently dropped by high-water filter -> missing ~696 rows!
    seq_abs = 47800
    diag_count = 0

    season_starts = {
        "FY2028": (dt.datetime(2027, 7, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2027, 10, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2028, 1, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2028, 4, 15, 0, 0, tzinfo=UTC_TZ)),
        "FY2029": (dt.datetime(2028, 7, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2028, 10, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2029, 1, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2029, 4, 15, 0, 0, tzinfo=UTC_TZ)),
        "FY2030": (dt.datetime(2029, 7, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2029, 10, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2030, 1, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2030, 4, 15, 0, 0, tzinfo=UTC_TZ)),
        "FY2031": (dt.datetime(2030, 7, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2030, 10, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2031, 1, 15, 0, 0, tzinfo=UTC_TZ), dt.datetime(2031, 4, 15, 0, 0, tzinfo=UTC_TZ)),
    }

    for yr in core.YEARS:
        mat = I_fy[yr]  # (96, 48)
        s_bases = season_starts[yr]
        for h_idx in range(mat.shape[0]):
            s_i = h_idx // 24
            hod = h_idx % 24
            ts_utc = s_bases[s_i] + dt.timedelta(hours=hod)
            for m_idx, lid in enumerate(lateral_ids):
                seq_abs += 1
                raw_seq = seq_abs % 65536
                ts_str, _ = _fmt_mixed_ts(ts_utc, rng, millis=False)
                val_a = float(mat[h_idx, m_idx])
                if float(rng.random()) < 0.20:
                    c_val, c_unit = round(val_a * 1000.0, 3), "mA"
                else:
                    c_val, c_unit = round(val_a, 6), "A"
                rows.append({
                    "fiscal_year": yr,
                    "profile_hour_idx": h_idx,
                    "lateral_id": lid,
                    "profile_timestamp": ts_str,
                    "forecast_current_val": c_val,
                    "current_unit": c_unit,
                    "export_batch_id": "EXP-2028Q1-R1",
                    "seq_16bit": raw_seq,
                    "frame_status": "PLANNED_ACTIVE",
                })
                if float(rng.random()) < 0.055:
                    diag_count += 1
                    rows.append({
                        "fiscal_year": yr,
                        "profile_hour_idx": h_idx,
                        "lateral_id": lid,
                        "profile_timestamp": ts_str,
                        "forecast_current_val": round(float(rng.uniform(-15.0, 65.0)), 4),
                        "current_unit": "A",
                        "export_batch_id": "EXP-2028Q1-R1",
                        "seq_16bit": raw_seq,
                        "frame_status": FY_DIAG_CODES[int(rng.integers(0, len(FY_DIAG_CODES)))],
                    })

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"raw_rows": len(rows), "staged_expected": sum(int(m.size) for m in I_fy.values()), "diag": diag_count, "max_seq_abs": seq_abs}


def _style_header(ws, row_idx: int, ncols: int, fill_hex: str = "102A43") -> None:
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _autosize(ws) -> None:
    for col in ws.columns:
        mx = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(42, max(12, mx + 4))


def _write_network_outlook_xlsx(world: dict, out_path: str) -> None:
    """Build tvec_fy2028_2031_network_outlook.xlsx normalized via postprocess.normalize_ooxml."""
    wb = openpyxl.Workbook()

    # Sheet 1: Fiscal_Sales_and_Conductors
    ws1 = wb.active
    ws1.title = "Fiscal_Sales_and_Conductors"
    ws1["A1"] = "Torrens Valley Energy Co-operative Ltd -- FY2028-FY2031 Network Regulatory Outlook"
    ws1["A1"].font = Font(name="Calibri", size=12, bold=True, color="102A43")
    ws1["A2"] = "Prepared by Linda Palmer (Network Planning) | Schedule TVEC-ULR-2028 | As-of 2028-02-14"
    ws1["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")

    headers1 = ["Fiscal_Year", "Net_Billed_Sales_GWh", "Fixed_Core_Aux_Loss_GWh", "ULR_Reopener_Ceiling_Pct", "Diurnal_Mean_Load_Scale_Ly", "DER_Volatility_Scale_Kappay"]
    for c, h in enumerate(headers1, start=1):
        ws1.cell(4, c, h)
    _style_header(ws1, 4, len(headers1))
    for r_i, yr in enumerate(core.YEARS, start=5):
        ws1.cell(r_i, 1, yr)
        ws1.cell(r_i, 2, core.E_BILLED_SALES_GWH[yr]).number_format = "#,##0.0"
        ws1.cell(r_i, 3, core.E_CORE_FIXED_GWH).number_format = "0.00"
        ws1.cell(r_i, 4, core.ULR_LINE_PCT).number_format = "0.00"
        ws1.cell(r_i, 5, core.S1_L_SCALE[yr]).number_format = "0.00"
        ws1.cell(r_i, 6, core.S1_KAPPA[yr]).number_format = "0.00"
    ws1.freeze_panes = "A5"
    _autosize(ws1)

    # Sheet 2: Harmonic_Eddy_Parameters
    ws2 = wb.create_sheet("Harmonic_Eddy_Parameters")
    ws2["A1"] = "Dynamic Harmonic Eddy-Current Loss Parameters (Schedule Section 2.2)"
    ws2["A1"].font = Font(name="Calibri", size=11, bold=True, color="102A43")
    headers2 = ["Fiscal_Year", "Inverter_Connected_Feeders", "Eddy_Loss_Coeff_kW_per_A2hr2", "Inverter_Current_Factor_Gammay", "Hours_Per_Year"]
    for c, h in enumerate(headers2, start=1):
        ws2.cell(3, c, h)
    _style_header(ws2, 3, len(headers2))
    for r_i, yr in enumerate(core.YEARS, start=4):
        ws2.cell(r_i, 1, yr)
        ws2.cell(r_i, 2, core.N_FEEDERS).number_format = "0"
        ws2.cell(r_i, 3, core.S2_C_EDDY).number_format = "0.0000"
        ws2.cell(r_i, 4, core.S2_GAMMA[yr]).number_format = "0.00"
        ws2.cell(r_i, 5, 8760).number_format = "#,##0"
    ws2.freeze_panes = "A4"
    _autosize(ws2)

    # Sheet 3: Neutral_Return_Parameters
    ws3 = wb.create_sheet("Neutral_Return_Parameters")
    ws3["A1"] = "Three-Phase Neutral-Return Conductor Loss Parameters (Schedule Section 2.3)"
    ws3["A1"].font = Font(name="Calibri", size=11, bold=True, color="102A43")
    headers3 = ["Fiscal_Year", "Feeder_Zones", "Neutral_Return_Resistance_Ohm", "Aggregate_Neutral_Resistance_Ohm", "Representative_Forecast_Hours", "Hours_Per_Year"]
    for c, h in enumerate(headers3, start=1):
        ws3.cell(3, c, h)
    _style_header(ws3, 3, len(headers3))
    agg_neut = float(core.N_FEEDERS * core.S3_R_NEUTRAL_ZONE_OHM)
    for r_i, yr in enumerate(core.YEARS, start=4):
        ws3.cell(r_i, 1, yr)
        ws3.cell(r_i, 2, core.N_FEEDERS).number_format = "0"
        ws3.cell(r_i, 3, core.S3_R_NEUTRAL_ZONE_OHM).number_format = "0.00"
        ws3.cell(r_i, 4, agg_neut).number_format = "0.00"
        ws3.cell(r_i, 5, core.S3_T_FY_HRS).number_format = "0"
        ws3.cell(r_i, 6, 8760).number_format = "#,##0"
    ws3.freeze_panes = "A4"
    _autosize(ws3)

    # Sheet 4: Feeder_Asset_Register
    ws4 = wb.create_sheet("Feeder_Asset_Register")
    headers4 = ["Feeder_ID", "Zone_Substation", "SA_Operating_Zone", "Circuit_km", "Nominal_kV", "Effective_3Ph_Resistance_Ohm"]
    for c, h in enumerate(headers4, start=1):
        ws4.cell(1, c, h)
    _style_header(ws4, 1, len(headers4))
    r_eff_fdr = world["s1"]["r_eff_fdr"]
    for r_i, (fm, r_ohm) in enumerate(zip(FEEDER_META, r_eff_fdr), start=2):
        for c_i, v in enumerate(fm, start=1):
            ws4.cell(r_i, c_i, v)
        ws4.cell(r_i, 6, float(r_ohm)).number_format = "0.000"
    ws4.freeze_panes = "A2"
    _autosize(ws4)

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Linda Palmer",
        last_by="Linda Palmer",
        created="2028-02-09T01:22:14Z",
        modified="2028-02-09T04:55:31Z",
        title="Torrens Valley FY2028-FY2031 Network Regulatory Outlook",
        excel=True,
        company=ORG_NAME,
    )


def _write_distractors(rng: np.random.Generator, target_dir: str = TARGET_DIR) -> None:
    """Write 3 realistic unlabelled South Australian distribution distractors (never read by golden)."""
    # 1. sa_relay_protection_calibration_2027.csv
    p1 = os.path.join(target_dir, "sa_relay_protection_calibration_2027.csv")
    relay_models = ("SEL-751A", "ABB-REF615", "GE-F650", "Siemens-7SJ82")
    rly_raw = []
    for _ in range(1184):
        sub = FEEDER_META[int(rng.integers(0, len(FEEDER_META)))][1]
        mod = relay_models[int(rng.integers(0, len(relay_models)))]
        d_off = int(rng.integers(3, 360))
        t_dt_obj = dt.date(2027, 1, 1) + dt.timedelta(days=d_off)
        if t_dt_obj.month == 12 and t_dt_obj.day in (25, 26):
            t_dt_obj += dt.timedelta(days=3)
        t_dt = t_dt_obj.isoformat()
        pickup = round(float(rng.uniform(210.0, 580.0)), 1)
        delay = round(float(rng.uniform(42.0, 310.0)), 1)
        pf = "PASS" if float(rng.random()) < 0.96 else "RECAL_PASS"
        tech = CREW_NAMES[int(rng.integers(0, len(CREW_NAMES)))]
        rly_raw.append((t_dt, sub, mod, pickup, delay, pf, tech))
    rly_raw.sort(key=lambda r: (r[0], r[1]))
    with open(p1, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["calibration_id", "substation_name", "relay_model", "test_date", "pickup_amps", "trip_delay_ms", "pass_flag", "technician"])
        cid = 3010
        for t_dt, sub, mod, pickup, delay, pf, tech in rly_raw:
            cid += int(rng.integers(1, 5))
            w.writerow([f"RLY-{cid:05d}", sub, mod, t_dt, pickup, delay, pf, tech])

    # 2. co_op_battery_inverter_warranty_2027.csv
    p2 = os.path.join(target_dir, "co_op_battery_inverter_warranty_2027.csv")
    oems = ("Sungrow-SC500", "SMA-SCS2500", "PowerElectronics-FP3", "Fronius-Tauro")
    disps = ("CLOSED_FIRMWARE", "PART_REPLACED", "NO_FAULT_FOUND", "VENDOR_CREDIT")
    wrt_raw = []
    for _ in range(864):
        sub = FEEDER_META[int(rng.integers(0, len(FEEDER_META)))][1]
        oem = oems[int(rng.integers(0, len(oems)))]
        fw = f"v{int(rng.integers(3, 6))}.{int(rng.integers(0, 14))}.{int(rng.integers(1, 9))}"
        d_off = int(rng.integers(2, 362))
        o_dt_obj = dt.date(2027, 1, 1) + dt.timedelta(days=d_off)
        if o_dt_obj.month == 12 and o_dt_obj.day in (25, 26):
            o_dt_obj += dt.timedelta(days=3)
        o_dt = o_dt_obj.isoformat()
        amt = round(float(rng.uniform(420.0, 14800.0)), 2)
        disp = disps[int(rng.integers(0, len(disps)))]
        wrt_raw.append((o_dt, sub, oem, fw, amt, disp))
    wrt_raw.sort(key=lambda r: (r[0], r[1]))
    with open(p2, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["warranty_ticket", "substation_name", "inverter_oem", "firmware_build", "opened_date", "claim_aud", "disposition"])
        wid = 820
        for o_dt, sub, oem, fw, amt, disp in wrt_raw:
            wid += int(rng.integers(1, 6))
            w.writerow([f"WRT-{wid:05d}", sub, oem, fw, o_dt, amt, disp])

    # 3. sa_streetlighting_luminaire_schedule_2028.xlsx
    p3 = os.path.join(target_dir, "sa_streetlighting_luminaire_schedule_2028.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "LED_Luminaire_Tariffs"
    ws["A1"] = "South Australia Public Unmetered Streetlighting Tariff Schedule -- FY2028"
    ws["A1"].font = Font(name="Calibri", size=11, bold=True, color="102A43")
    hdrs = ["Tariff_Code", "Luminaire_Class", "Rated_Watts", "Annual_Burn_Hours", "Daily_Charge_AUD", "Council_Tier"]
    for c, h in enumerate(hdrs, start=1):
        ws.cell(3, c, h)
    _style_header(ws, 3, len(hdrs))
    rows_sl = [
        ("SL-LED-18", "Minor Road Category P4 LED 18W", 18, 4120, 0.342, "Regional Council"),
        ("SL-LED-28", "Minor Road Category P3 LED 28W", 28, 4120, 0.418, "Regional Council"),
        ("SL-LED-45", "Collector Road Category V5 LED 45W", 45, 4120, 0.564, "Township Arterial"),
        ("SL-LED-92", "Major Arterial Category V3 LED 92W", 92, 4120, 0.895, "State Highway"),
        ("SL-LED-148", "Highway Interchange Category V1 LED 148W", 148, 4120, 1.245, "State Highway"),
        ("SL-HPS-250", "Legacy High-Pressure Sodium 250W (Retiring)", 282, 4120, 1.790, "Legacy Transition"),
    ]
    for r_i, row in enumerate(rows_sl, start=4):
        for c_i, v in enumerate(row, start=1):
            ws.cell(r_i, c_i, v)
    ws.freeze_panes = "A4"
    _autosize(ws)
    wb.save(p3)
    postprocess.normalize_ooxml(
        p3,
        creator="Christine Clements",
        last_by="Christine Clements",
        created="2028-02-05T00:44:12Z",
        modified="2028-02-05T02:19:48Z",
        title="South Australia Public Streetlighting Luminaire Schedule FY2028",
        excel=True,
        company=ORG_NAME,
    )


def build_pack(seed: int = core.SEED, out_root: str = TASK_DIR) -> dict:
    """Build the entire multi-format input pack under <out_root>/target/ and cut deterministic target.zip."""
    target_dir = os.path.join(out_root, "target")
    target_zip = os.path.join(out_root, "target.zip")
    meta_path = os.path.join(out_root, "metadata.json")

    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    world = core.simulate_world(seed)
    rng = np.random.default_rng(seed + 777)
    lateral_ids = _make_lateral_ids(rng)

    # 1. Governing regulatory schedule PDF
    _write_governing_schedule_pdf(os.path.join(target_dir, "schedule_tvec_ulr_2028.pdf"))

    # 2. ~1,480-line operational ETL script
    etl_lines = etl_template.write_etl_script(os.path.join(target_dir, "torrens_energy_balance_etl.py"))

    # 3. Large Messy CSV #1: 15-minute SCADA integrating-meter feeder current archive
    s1_info = _write_feeder_15min_csv(world, os.path.join(target_dir, "mv_feeder_15min_current_2025_2027.csv"), rng)

    # 4. NDJSON irregular SCADA harmonic current polls
    s2_info = _write_harmonic_polls_ndjson(world, os.path.join(target_dir, "inverter_harmonic_current_polls_2025_2027.ndjson"), rng)

    # 5-7. Unlabelled-phase 48-lateral CSVs (Large Messy CSV #2 + FY profiles) + SQLite neutral-bond CT DB
    lat_h_info = _write_lateral_hist_csv(world, lateral_ids, os.path.join(target_dir, "lateral_hourly_current_2025_2027.csv"), rng)
    nct_info = _write_neutral_ct_sqlite(world, lateral_ids, os.path.join(target_dir, "substation_neutral_ct_2025_2027.sqlite"), rng)
    lat_fy_info = _write_lateral_fy_csv(world, lateral_ids, os.path.join(target_dir, "lateral_fy2028_2031_profiles.csv"), rng)

    # 8. Network regulatory outlook workbook
    _write_network_outlook_xlsx(world, os.path.join(target_dir, "tvec_fy2028_2031_network_outlook.xlsx"))

    # 9-11. Three unlabelled SA utility distractors
    _write_distractors(rng, target_dir=target_dir)

    # Distinct per-file timestamps strictly before as_of (2028-02-14)
    fallback_mtimes = {
        "torrens_energy_balance_etl.py": dt.datetime(2028, 2, 8, 5, 14, 22, tzinfo=UTC_TZ),
        "mv_feeder_15min_current_2025_2027.csv": dt.datetime(2028, 1, 22, 3, 41, 10, tzinfo=UTC_TZ),
        "inverter_harmonic_current_polls_2025_2027.ndjson": dt.datetime(2028, 1, 25, 4, 17, 36, tzinfo=UTC_TZ),
        "lateral_hourly_current_2025_2027.csv": dt.datetime(2028, 1, 28, 2, 53, 44, tzinfo=UTC_TZ),
        "substation_neutral_ct_2025_2027.sqlite": dt.datetime(2028, 1, 29, 6, 12, 18, tzinfo=UTC_TZ),
        "lateral_fy2028_2031_profiles.csv": dt.datetime(2028, 2, 7, 1, 39, 52, tzinfo=UTC_TZ),
        "sa_relay_protection_calibration_2027.csv": dt.datetime(2028, 1, 18, 4, 28, 6, tzinfo=UTC_TZ),
        "co_op_battery_inverter_warranty_2027.csv": dt.datetime(2028, 1, 19, 5, 5, 48, tzinfo=UTC_TZ),
    }
    postprocess.own_mtimes(target_dir, fallback_mtimes)
    postprocess.zip_folder(target_dir, target_zip, zone="Australia/Adelaide")

    # Write metadata.json OUTSIDE target/
    meta = {
        "task": "ag_task14",
        "organisation": ORG_NAME,
        "as_of": "2028-02-14",
        "decision": "Earliest fiscal year in FY2028 to FY2031 breaching the 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling",
        "deliverables": [
            "torrens_fy2028_ulr_reopener_model.xlsx",
            "torrens_fy2028_ulr_regulatory_brief.pptx",
            "torrens_fy2028_ulr_pipeline.py",
        ],
        "forward_files": [
            "tvec_fy2028_2031_network_outlook.xlsx",
            "lateral_fy2028_2031_profiles.csv",
            "sa_streetlighting_luminaire_schedule_2028.xlsx",
        ],
        "distractor_files": [
            "sa_relay_protection_calibration_2027.csv",
            "co_op_battery_inverter_warranty_2027.csv",
            "sa_streetlighting_luminaire_schedule_2028.xlsx",
        ],
        "stated_inputs": {
            "ulr_ceiling_pct": 8.50,
            "e_core_fixed_gwh": 18.00,
            "c_eddy_kw_per_a2hr2": 0.0074,
            "r_neutral_zone_ohm": 16.5,
            "n_feeders": 12,
            "n_laterals": 48,
        },
        "field_terms": [
            "Unrecovered Distribution Loss Ratio",
            "Schedule TVEC-ULR-2028",
            "ACST",
            "ACDT",
            "SCADA",
            "GIS",
            "CT",
            "Joule",
        ],
        "files": {
            "schedule_tvec_ulr_2028.pdf": {"source": "Internal regulatory filing schedule (synthetic)", "pull_date": "2028-02-10", "license": "CC-BY-4.0"},
            "torrens_energy_balance_etl.py": {"source": "Internal SCADA telemetry ETL codebase (synthetic)", "pull_date": "2028-02-08", "license": "CC-BY-4.0"},
            "mv_feeder_15min_current_2025_2027.csv": {"source": "Simulated 15-minute MV feeder integrating-meter export", "pull_date": "2028-01-22", "license": "CC-BY-4.0"},
            "inverter_harmonic_current_polls_2025_2027.ndjson": {"source": "Simulated power-quality SCADA historian polls", "pull_date": "2028-01-25", "license": "CC-BY-4.0"},
            "lateral_hourly_current_2025_2027.csv": {"source": "Simulated 48-lateral hourly branch current campaigns", "pull_date": "2028-01-28", "license": "CC-BY-4.0"},
            "substation_neutral_ct_2025_2027.sqlite": {"source": "Simulated substation neutral-bond CT monitoring database", "pull_date": "2028-01-29", "license": "CC-BY-4.0"},
            "lateral_fy2028_2031_profiles.csv": {"source": "Simulated FY2028-FY2031 48-lateral seasonal operating profiles", "pull_date": "2028-02-07", "license": "CC-BY-4.0"},
            "tvec_fy2028_2031_network_outlook.xlsx": {"source": "Simulated network planning regulatory outlook workbook", "pull_date": "2028-02-09", "license": "CC-BY-4.0"},
            "sa_relay_protection_calibration_2027.csv": {"source": "Simulated zone-substation relay calibration log", "pull_date": "2028-01-18", "license": "CC-BY-4.0"},
            "co_op_battery_inverter_warranty_2027.csv": {"source": "Simulated community BESS warranty register", "pull_date": "2028-01-19", "license": "CC-BY-4.0"},
            "sa_streetlighting_luminaire_schedule_2028.xlsx": {"source": "Simulated SA public streetlighting tariff schedule", "pull_date": "2028-02-05", "license": "CC-BY-4.0"},
        },
    }
    with open(meta_path, "w", encoding="utf-8") as mf:
        json.dump(meta, mf, indent=2)
        mf.write("\n")

    return {
        "etl_lines": etl_lines,
        "feeder_15min": s1_info,
        "harmonic_polls": s2_info,
        "lateral_hist": lat_h_info,
        "neutral_ct": nct_info,
        "lateral_fy": lat_fy_info,
        "files_count": len(os.listdir(target_dir)),
        "target_zip_bytes": os.path.getsize(target_zip),
    }


if __name__ == "__main__":
    summary = build_pack(core.SEED)
    print("Built ag_task14 v4 pack:", json.dumps(summary, indent=2))
