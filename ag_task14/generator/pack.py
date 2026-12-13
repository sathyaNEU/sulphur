#!/usr/bin/env python3
"""
ag_task14 v3 -- Multi-Format Operational Input Pack Builder
Generates 11 realistic South Australian utility operational files under ag_task14/target/,
cuts deterministic ag_task14/target.zip, and writes provenance ag_task14/metadata.json outside target/.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import pathlib
import shutil
import sqlite3
import sys
from typing import Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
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
            "<b>Document Reference:</b> TVEC-ULR-2028-REV1   |   <b>Issued:</b> 10 February 2028   |   "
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
            "(MWh, Amperes, milliohms, and 0-to-1 State-of-Charge fraction). Commissioning, loopback, and bench diagnostic "
            "frames (COMMISSION_TEST, LOOPBACK_DRILL, METER_LAB_BENCH, SIM_INJECT, RTU_WARMUP, CAL_CHECK_SKIP) are "
            "excluded. Where multiple export batches or retransmissions exist for the same entity-time key, the latest "
            "reconciled export batch revision and unwrapped 16-bit sequence transmission governs.",
            st_body,
        ),
        Paragraph("2. Loss Component Definitions (FY2028 to FY2031)", st_h1),
        Paragraph("2.1 Medium-Voltage Feeder Cascading Fault Energy Loss -- E_cascade(y)", st_h2),
        Paragraph(
            "Across the co-operative's twelve medium-voltage distribution feeders (observed over 26,280 continuous hours "
            "per feeder across calendar years 2025 to 2027), primary exogenous weather and third-party faults initiate at "
            "stationary baseline rate mu_0 (faults per feeder-hour), while each confirmed fault (primary or induced) can "
            "trigger secondary switching-transient and dielectric faults on the same feeder with expected secondary count "
            "eta per fault, yielding historical steady-state arrival intensity mu_0 / (1 - eta) per feeder-hour. Over "
            "FY2028 to FY2031, exogenous primary fault arrivals scale proportionally with the filed network circuit-length "
            "factor L_y and per-fault secondary propagation scales proportionally with the filed distributed-inverter "
            "fault-infeed ratio phi_y, giving eta(y) = eta * phi_y. Expected annual cascading fault energy loss (GWh/yr) is:",
            st_body,
        ),
        Paragraph(
            "<b>E_cascade(y) = 12 * 8,760 * [ mu_0 * L_y / (1 - eta * phi_y) ] * MWh_per_fault / 1,000</b>",
            st_body,
        ),
        Paragraph(
            "where MWh_per_fault is the arithmetic mean unserved and pre-trip dielectric loss energy per confirmed MV "
            "fault across the conformed 2025 to 2027 fault archive.",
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
            "where c_eddy = 0.0074 W / (A^2/hr^2) is the filed co-operative eddy-loss coefficient and gamma_y is the "
            "filed FY2028 to FY2031 inverter-connected current growth multiplier.",
            st_body,
        ),
        Paragraph("2.3 Community Battery Storage Electrochemical Ohmic Loss -- E_bess(y)", st_h2),
        Paragraph(
            "Torrens Valley's community battery energy storage (BESS) fleet enters FY2028 at fresh commissioned internal "
            "resistance R_0 = 3.5 mOhm per rack. Annual internal-resistance growth Delta_R(y) (mOhm/yr) is governed by "
            "the empirical nonlinear cycle-fatigue law relating cumulative charge-discharge State-of-Charge cycle fatigue "
            "to measured annual electrochemical impedance spectroscopy (EIS) resistance growth across the 48 monitored "
            "2025 to 2027 community BESS racks (each monitored for 576 five-minute NEM intervals representing 2 full "
            "operating days, annualized by 105,120 / 576 = 182.5, and matched against three annual EIS tests per rack). "
            "Evaluating the fitted fatigue law over the filed FY2028 to FY2031 five-minute NEM fleet dispatch profiles "
            "(5,760 intervals representing 20 operating days per fiscal year, annualized by 105,120 / 5,760 = 18.25), "
            "end-of-year fleet resistance accumulates as R_int(y) = R_0 + sum_{tau <= y} Delta_R(tau), and annual BESS "
            "ohmic loss (GWh/yr) is:",
            st_body,
        ),
        Paragraph(
            "<b>E_bess(y) = N_racks(y) * (R_int(y) * 10^-3) * (I_rms(y)^2) * 8,760 / 1,000,000,000</b>",
            st_body,
        ),
        Paragraph(
            "where N_racks(y) and I_rms(y) (in Amperes) are the filed FY2028 to FY2031 active community BESS rack count "
            "and fleet RMS operating current.",
            st_body,
        ),
        Paragraph("3. Unrecovered Distribution Loss Ratio Formula and Specification Standard", st_h1),
        Paragraph(
            "3.1 Statutory ULR Definition. Because MV feeder fault unserved energy reduces verified retail metered sales "
            "while adding directly to unrecovered distribution energy, E_cascade(y) enters both numerator and denominator. "
            "With fixed transformer no-load iron core and station auxiliary loss E_core_fixed = 18.00 GWh/yr and filed "
            "gross metered distribution sales baseline E_gross_sales(y) (GWh/yr), the statutory ULR for fiscal year y is:",
            st_body,
        ),
        Paragraph(
            "<b>ULR(y) = [ E_cascade(y) + E_eddy(y) + E_bess(y) + 18.00 ] / [ E_gross_sales(y) - E_cascade(y) ] * 100%</b>",
            st_body,
        ),
        Spacer(1, 4),
    ]

    # Compact regulatory parameter summary table (pulled dynamically from core constants)
    tbl_data = [
        ["Parameter", "Symbol", *core.YEARS, "Unit"],
        ["Gross metered sales baseline", "E_gross_sales", *[f"{core.E_GROSS_SALES_GWH[y]:,.1f}" for y in core.YEARS], "GWh/yr"],
        ["Fixed iron-core and aux loss", "E_core_fixed", *[f"{core.E_CORE_FIXED_GWH:.2f}" for _ in core.YEARS], "GWh/yr"],
        ["MV circuit-length scale factor", "L_y", *[f"{core.S1_L_SCALE[y]:.2f}" for y in core.YEARS], "ratio"],
        ["MV inverter fault-infeed ratio", "phi_y", *[f"{core.S1_PHI[y]:.2f}" for y in core.YEARS], "ratio"],
        ["Inverter harmonic current factor", "gamma_y", *[f"{core.S2_GAMMA[y]:.2f}" for y in core.YEARS], "ratio"],
        ["Active community BESS racks", "N_racks", *[f"{int(core.S3_N_RACKS_FY[y])}" for y in core.YEARS], "racks"],
        ["Community BESS RMS current", "I_rms", *[f"{int(core.S3_I_RMS_FY[y]):,}" for y in core.YEARS], "A"],
        ["Statutory ULR reopener ceiling", "ULR_max", *[f"{core.ULR_LINE_PCT:.2f}%" for _ in core.YEARS], "percent"],
    ]
    tbl = Table(tbl_data, colWidths=[148, 68, 48, 48, 48, 48, 52])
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


def _write_mv_faults_sqlite(world: dict, out_path: str, rng: np.random.Generator) -> dict:
    """Build mv_fault_events_2025_2027.sqlite with feeder_registry, mv_fault_events, and feeder_patrol_notes."""
    if os.path.exists(out_path):
        os.remove(out_path)
    conn = sqlite3.connect(out_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE feeder_registry (
            feeder_id TEXT PRIMARY KEY,
            substation_name TEXT NOT NULL,
            zone_name TEXT NOT NULL,
            circuit_km REAL NOT NULL,
            nominal_kv REAL NOT NULL
        )
    """)
    cur.executemany(
        "INSERT INTO feeder_registry VALUES (?, ?, ?, ?, ?)",
        FEEDER_META,
    )

    cur.execute("""
        CREATE TABLE mv_fault_events (
            event_id TEXT NOT NULL,
            feeder_id TEXT NOT NULL,
            event_timestamp TEXT NOT NULL,
            energy_loss_val REAL NOT NULL,
            energy_unit TEXT NOT NULL,
            protection_stage TEXT NOT NULL,
            export_batch_id TEXT NOT NULL,
            seq_16bit INTEGER NOT NULL,
            frame_status TEXT NOT NULL
        )
    """)

    feeder_events = world["s1"]["feeder_events"]
    fault_mwh = world["s1"]["fault_mwh"]
    rows_to_insert: List[Tuple] = []
    ev_num = 10417
    f_offset = 0
    stages = ("STAGE_1_INST", "STAGE_2_IDMT", "AUTO_RECLOSE_L1", "EARTH_FAULT_EF")
    seq_cur = 1840

    superseded_pairs = 0
    diag_count = 0

    for f_idx, ev_arr in enumerate(feeder_events):
        fid = FEEDER_META[f_idx][0]
        for t_hr in ev_arr:
            ev_num += int(rng.integers(1, 5))  # non-constant ID step!
            ev_id = f"TVF-{ev_num:06d}"
            e_mwh = float(fault_mwh[f_offset])
            f_offset += 1

            ts_utc = EPOCH_2025 + dt.timedelta(seconds=round(float(t_hr) * 3600.0, 3))
            yr = ts_utc.year
            qtr = ((ts_utc.month - 1) // 3) + 1
            batch_main = f"EXP-{yr}Q{qtr}-R1"
            ts_str, _ = _fmt_mixed_ts(ts_utc, rng, millis=True)
            stage = stages[int(rng.integers(0, len(stages)))]

            # Mixed MWh / kWh / GJ units (~22% converted)
            u_unit = float(rng.random())
            if u_unit < 0.78:
                val, unit = round(e_mwh, 6), "MWh"
            elif u_unit < 0.93:
                val, unit = round(e_mwh * 1000.0, 3), "kWh"
            else:
                val, unit = round(e_mwh * 3.6, 5), "GJ"

            seq_cur = (seq_cur + int(rng.integers(1, 9))) % 65536

            # ~3.2% amended revisions: insert an older draft row first (with slightly shifted preliminary energy)
            # and a superseding -REV2 row in R2 carrying the exact true settled energy!
            if float(rng.random()) < 0.032:
                superseded_pairs += 1
                prelim_val = round(e_mwh * float(rng.uniform(0.72, 1.32)), 6)
                rows_to_insert.append((ev_id, fid, ts_str, prelim_val, "MWh", stage, batch_main, seq_cur, "RECONCILED"))
                seq_cur = (seq_cur + int(rng.integers(1, 7))) % 65536
                batch_rev = f"EXP-{yr}Q{qtr}-R2"
                rows_to_insert.append((f"{ev_id}-REV2", fid, ts_str, val, unit, stage, batch_rev, seq_cur, "AMENDED"))
            else:
                rows_to_insert.append((ev_id, fid, ts_str, val, unit, stage, batch_main, seq_cur, "SETTLED"))

            # ~2.8% diagnostic test frames interleaved
            if float(rng.random()) < 0.028:
                diag_count += 1
                d_ts = ts_utc + dt.timedelta(minutes=int(rng.integers(5, 55)))
                if d_ts <= dt.datetime(2027, 12, 31, 23, 50, tzinfo=UTC_TZ):
                    d_str, _ = _fmt_mixed_ts(d_ts, rng, millis=True)
                    d_code = DIAG_CODES[int(rng.integers(0, len(DIAG_CODES)))]
                    seq_cur = (seq_cur + 1) % 65536
                    rows_to_insert.append((f"TVF-DIAG-{ev_num:06d}", fid, d_str, round(float(rng.uniform(1.5, 42.0)), 4), "MWh", "TEST_TRIP", batch_main, seq_cur, d_code))

    # Deterministic shuffle of non-ordered rows while preserving chronological batch mix
    perm = rng.permutation(len(rows_to_insert))
    cur.executemany(
        "INSERT INTO mv_fault_events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [rows_to_insert[i] for i in perm],
    )

    # Routine crew inspection notes table (authentic utility DB texture, zero analytical hints)
    cur.execute("""
        CREATE TABLE feeder_patrol_notes (
            patrol_id TEXT PRIMARY KEY,
            feeder_id TEXT NOT NULL,
            patrol_date TEXT NOT NULL,
            inspector TEXT NOT NULL,
            note_text TEXT NOT NULL
        )
    """)
    note_templates = [
        "Visual thermal scan completed along 11kV air-break switch span; hardware clear.",
        "Insulator wash scheduled ahead of summer wind corridor; clearance within spec.",
        "Recloser cabinet seal replaced and battery float voltage verified at 27.1V.",
        "Padmount kiosk lock serviced and earth-grid continuity recorded nominal.",
        "Pole-top fuse carrier aligned after routine line crew patrol; no defect logged.",
        "Underground pit lid inspected for storm drainage runoff; dry on inspection.",
    ]
    patrol_rows = []
    pid = 4100
    for k in range(132):
        pid += int(rng.integers(2, 9))
        f_pick = FEEDER_META[int(rng.integers(0, len(FEEDER_META)))][0]
        day_off = int(rng.integers(15, 1085))
        p_dt = (dt.date(2025, 1, 1) + dt.timedelta(days=day_off)).isoformat()
        insp = CREW_NAMES[int(rng.integers(0, len(CREW_NAMES)))]
        txt = note_templates[int(rng.integers(0, len(note_templates)))]
        patrol_rows.append((f"PAT-{pid:05d}", f_pick, p_dt, insp, txt))
    cur.executemany("INSERT INTO feeder_patrol_notes VALUES (?, ?, ?, ?, ?)", patrol_rows)

    conn.commit()
    conn.execute("VACUUM")
    conn.close()
    return {"raw_rows": len(rows_to_insert), "staged_expected": f_offset, "superseded_pairs": superseded_pairs, "diag": diag_count}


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

        # ~4.5% late-arriving stale same-quarter backfill frames (older batch revision EXP-YYYYQ#-R1-BF < R2,
        # corrupted uncalibrated current reading) appended AFTER main records!
        # Guard cleanly rejects stale backfill; deleting the 1-line guard silently overwrites ~380 rows!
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

    # Write main records followed by late-arriving backfill tail
    all_lines = records + backfill_records
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for obj in all_lines:
            fh.write(json.dumps(obj, separators=(",", ":")) + "\n")
    return {"raw_rows": len(all_lines), "staged_expected": len(t_polls), "stale_backfills": len(backfill_records), "diag": diag_count}


def _write_bess_soc_csv(world: dict, out_path: str, rng: np.random.Generator) -> Tuple[List[str], dict]:
    """Build bess_5min_soc_telemetry_2025_2027.csv (Large Messy CSV #1, ~29,400 raw -> 27,648 staged)."""
    rack_socs = world["s3"]["rack_socs"]
    rack_ids: List[str] = []
    # Assign non-sequential rack IDs across the 12 substations
    sub_names = [m[1] for m in FEEDER_META]
    r_code = 108
    for i in range(len(rack_socs)):
        r_code += int(rng.integers(2, 7))
        rack_ids.append(f"BESS-R{r_code:03d}")

    # Anchor the 2-day 5-minute capture cleanly across the South Australia April 2026 autumn DST transition
    # (2026-04-04 12:00 UTC -> 2026-04-06 12:00 UTC spans SA's April 5 02:00-03:00 ACDT->ACST fold!)
    base_utc = dt.datetime(2026, 4, 4, 12, 0, 0, tzinfo=UTC_TZ)

    fieldnames = [
        "rack_id", "substation_name", "interval_idx", "interval_timestamp", "dst_fold",
        "soc_reading", "soc_unit", "rack_temp_c", "export_batch_id", "seq_16bit", "frame_status",
    ]
    rows: List[dict] = []
    seq_cur = 9100
    fold_dup_count = 0
    diag_count = 0

    for i, soc_arr in enumerate(rack_socs):
        rid = rack_ids[i]
        canon_sub = sub_names[i % len(sub_names)]
        aliases = SUB_ALIASES_RAW[canon_sub]
        temp_cur = float(rng.normal(25.8, 1.4))
        for k in range(len(soc_arr)):
            ts_utc = base_utc + dt.timedelta(minutes=5 * k)
            ts_str, fold_bit = _fmt_mixed_ts(ts_utc, rng, millis=False)
            soc_val = float(soc_arr[k])
            if float(rng.random()) < 0.24:
                s_val, s_unit = round(soc_val * 100.0, 4), "PCT"
            else:
                s_val, s_unit = round(soc_val, 6), "FRAC"
            sub_raw = aliases[int(rng.integers(0, len(aliases)))]
            diurnal_target = 26.5 + 3.5 * math.sin(2.0 * math.pi * (k - 72) / 288.0)
            temp_cur = 0.96 * temp_cur + 0.04 * diurnal_target + float(rng.normal(0.0, 0.18))
            temp_c = round(temp_cur, 2)
            seq_cur = (seq_cur + int(rng.integers(1, 5))) % 65536
            rows.append({
                "rack_id": rid,
                "substation_name": sub_raw,
                "interval_idx": k,
                "interval_timestamp": ts_str,
                "dst_fold": fold_bit,
                "soc_reading": s_val,
                "soc_unit": s_unit,
                "rack_temp_c": temp_c,
                "export_batch_id": "EXP-2026Q2-R2",
                "seq_16bit": seq_cur,
                "frame_status": "VALID",
            })

            # Duplicate re-transmission in alternate local ACST/ACDT clock format during the SA April fold window
            # (~240 duplicate fold frames: collapsed cleanly by guard; leaked as excess rows if guard removed!)
            local_naive = ts_utc.astimezone(ADELAIDE_TZ).replace(tzinfo=None)
            if local_naive.month == 4 and local_naive.day == 5 and local_naive.hour == 2 and (k % 3 == 0):
                fold_dup_count += 1
                alt_ts = ts_utc.strftime("%Y-%m-%dT%H:%M:%SZ") if "Z" not in ts_str else ts_utc.astimezone(ADELAIDE_TZ).strftime("%d/%m/%Y %H:%M:%S ") + (ts_utc.astimezone(ADELAIDE_TZ).tzname() or "ACST")
                rows.append({
                    "rack_id": rid,
                    "substation_name": sub_raw,
                    "interval_idx": k,
                    "interval_timestamp": alt_ts,
                    "dst_fold": fold_bit,
                    "soc_reading": round(soc_val, 6),
                    "soc_unit": "FRAC",
                    "rack_temp_c": temp_c,
                    "export_batch_id": "EXP-2026Q2-R1",
                    "seq_16bit": seq_cur,
                    "frame_status": "OK",
                })

            # ~3.6% diagnostic bench/loopback frames
            if float(rng.random()) < 0.036:
                diag_count += 1
                d_code = DIAG_CODES[int(rng.integers(0, len(DIAG_CODES)))]
                rows.append({
                    "rack_id": rid,
                    "substation_name": sub_raw,
                    "interval_idx": k,
                    "interval_timestamp": ts_str,
                    "dst_fold": fold_bit,
                    "soc_reading": round(float(rng.uniform(0.05, 0.95)), 6),
                    "soc_unit": "FRAC",
                    "rack_temp_c": temp_c,
                    "export_batch_id": "EXP-2026Q2-R2",
                    "seq_16bit": (seq_cur + 1) % 65536,
                    "frame_status": d_code,
                })

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rack_ids, {"raw_rows": len(rows), "staged_expected": sum(len(s) for s in rack_socs), "fold_dups": fold_dup_count, "diag": diag_count}


def _write_bess_eis_csv(world: dict, rack_ids: List[str], out_path: str, rng: np.random.Generator) -> dict:
    """Build bess_rack_impedance_tests_2025_2027.csv (144 staged annual EIS tests across 48 racks x 3 yrs, chronological IDs)."""
    dr_mat = world["s3"]["rack_dr"]
    fieldnames = [
        "test_id", "rack_id", "test_year", "test_timestamp",
        "delta_r_val", "delta_r_unit", "ambient_temp_c", "export_batch_id", "seq_16bit", "frame_status",
    ]
    raw_events = []
    for y_idx, yr in enumerate((2025, 2026, 2027)):
        for i, rid in enumerate(rack_ids):
            day_m = int(rng.integers(4, 24))
            ts_utc = dt.datetime(yr, 11, day_m, int(rng.integers(1, 8)), int(rng.integers(0, 59)), 0, tzinfo=UTC_TZ)
            ts_str, _ = _fmt_mixed_ts(ts_utc, rng, millis=False)
            dr_val = float(dr_mat[i, y_idx])
            if float(rng.random()) < 0.25:
                val, unit = round(dr_val / 1000.0, 8), "Ohm"
            else:
                val, unit = round(dr_val, 6), "mOhm"
            amb = round(float(rng.normal(23.0, 2.4)), 2)
            has_diag = float(rng.random()) < 0.22
            diag_val = round(float(rng.uniform(2.0, 45.0)), 4)
            raw_events.append((yr, ts_utc, rid, ts_str, val, unit, amb, has_diag, diag_val))

    raw_events.sort(key=lambda item: (item[0], item[1], item[2]))
    rows: List[dict] = []
    tid_num = 6100
    seq_cur = 3100
    diag_count = 0
    for yr, _ts_utc, rid, ts_str, val, unit, amb, has_diag, diag_val in raw_events:
        tid_num += int(rng.integers(2, 7))
        tid = f"EIS-{yr}-{tid_num:05d}"
        seq_cur = (seq_cur + int(rng.integers(1, 5))) % 65536
        batch_id = f"EXP-{yr}Q4-R2"
        rows.append({
            "test_id": tid,
            "rack_id": rid,
            "test_year": yr,
            "test_timestamp": ts_str,
            "delta_r_val": val,
            "delta_r_unit": unit,
            "ambient_temp_c": amb,
            "export_batch_id": batch_id,
            "seq_16bit": seq_cur,
            "frame_status": "VERIFIED",
        })
        if has_diag:
            diag_count += 1
            rows.append({
                "test_id": f"{tid}-CAL",
                "rack_id": rid,
                "test_year": yr,
                "test_timestamp": ts_str,
                "delta_r_val": diag_val,
                "delta_r_unit": "mOhm",
                "ambient_temp_c": amb,
                "export_batch_id": batch_id,
                "seq_16bit": (seq_cur + 1) % 65536,
                "frame_status": "METER_LAB_BENCH",
            })

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"raw_rows": len(rows), "staged_expected": len(rack_ids) * 3, "diag": diag_count}


def _write_fy_dispatch_csv(world: dict, out_path: str, rng: np.random.Generator) -> dict:
    """Build bess_fy2028_2031_dispatch_profiles.csv (Large Messy CSV #2, ~24,500 raw -> 23,040 staged) with 16-bit sequence rollover."""
    fy_socs = world["s3"]["fy_socs"]
    fieldnames = [
        "fiscal_year", "interval_idx", "interval_timestamp",
        "fleet_soc_val", "soc_unit", "export_batch_id", "seq_16bit", "frame_status",
    ]
    rows: List[dict] = []
    # Start raw 16-bit sequence at 43200 so that partway through FY2031 (~22,336 rows later) it cleanly wraps past 65535 -> 0!
    # With guard intact: unwrapped_seq climbs past 65536 smoothly -> exact 23,040 rows!
    # With 1-line guard deleted: wrapped seq < 700 gets silently dropped by the high-water filter -> missing ~700 FY2031 rows!
    seq_abs = 43200
    diag_count = 0

    base_starts = {
        "FY2028": dt.datetime(2027, 7, 1, 0, 0, 0, tzinfo=UTC_TZ),
        "FY2029": dt.datetime(2028, 7, 1, 0, 0, 0, tzinfo=UTC_TZ),
        "FY2030": dt.datetime(2029, 7, 1, 0, 0, 0, tzinfo=UTC_TZ),
        "FY2031": dt.datetime(2030, 7, 1, 0, 0, 0, tzinfo=UTC_TZ),
    }

    for yr in core.YEARS:
        arr = fy_socs[yr]
        t0 = base_starts[yr]
        for k in range(len(arr)):
            seq_abs += 1
            raw_seq = seq_abs % 65536
            ts_utc = t0 + dt.timedelta(minutes=5 * k)
            ts_str, _ = _fmt_mixed_ts(ts_utc, rng, millis=False)
            val = float(arr[k])
            if float(rng.random()) < 0.20:
                s_val, s_unit = round(val * 100.0, 4), "PCT"
            else:
                s_val, s_unit = round(val, 6), "FRAC"
            rows.append({
                "fiscal_year": yr,
                "interval_idx": k,
                "interval_timestamp": ts_str,
                "fleet_soc_val": s_val,
                "soc_unit": s_unit,
                "export_batch_id": "EXP-2028Q1-R1",
                "seq_16bit": raw_seq,
                "frame_status": "PLANNED_ACTIVE",
            })
            if float(rng.random()) < 0.055:
                diag_count += 1
                rows.append({
                    "fiscal_year": yr,
                    "interval_idx": k,
                    "interval_timestamp": ts_str,
                    "fleet_soc_val": round(float(rng.uniform(0.10, 0.90)), 6),
                    "soc_unit": "FRAC",
                    "export_batch_id": "EXP-2028Q1-R1",
                    "seq_16bit": raw_seq,
                    "frame_status": FY_DIAG_CODES[int(rng.integers(0, len(FY_DIAG_CODES)))],
                })

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"raw_rows": len(rows), "staged_expected": sum(len(a) for a in fy_socs.values()), "diag": diag_count, "max_seq_abs": seq_abs}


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


def _write_network_outlook_xlsx(out_path: str) -> None:
    """Build tvec_fy2028_2031_network_outlook.xlsx normalized via postprocess.normalize_ooxml."""
    wb = openpyxl.Workbook()

    # Sheet 1: Fiscal_Sales_and_Cascades
    ws1 = wb.active
    ws1.title = "Fiscal_Sales_and_Cascades"
    ws1["A1"] = "Torrens Valley Energy Co-operative Ltd -- FY2028-FY2031 Network Regulatory Outlook"
    ws1["A1"].font = Font(name="Calibri", size=12, bold=True, color="102A43")
    ws1["A2"] = "Prepared by Linda Palmer (Network Planning) | Schedule TVEC-ULR-2028 | As-of 2028-02-14"
    ws1["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")

    headers1 = ["Fiscal_Year", "Gross_Metered_Sales_GWh", "Fixed_Core_Aux_Loss_GWh", "ULR_Reopener_Ceiling_Pct", "MV_Circuit_Length_Scale_Ly", "MV_Fault_Infeed_Ratio_Phiy"]
    for c, h in enumerate(headers1, start=1):
        ws1.cell(4, c, h)
    _style_header(ws1, 4, len(headers1))
    for r_i, yr in enumerate(core.YEARS, start=5):
        ws1.cell(r_i, 1, yr)
        ws1.cell(r_i, 2, core.E_GROSS_SALES_GWH[yr]).number_format = "#,##0.0"
        ws1.cell(r_i, 3, core.E_CORE_FIXED_GWH).number_format = "0.00"
        ws1.cell(r_i, 4, core.ULR_LINE_PCT).number_format = "0.00"
        ws1.cell(r_i, 5, core.S1_L_SCALE[yr]).number_format = "0.00"
        ws1.cell(r_i, 6, core.S1_PHI[yr]).number_format = "0.00"
    ws1.freeze_panes = "A5"
    _autosize(ws1)

    # Sheet 2: Harmonic_Eddy_Parameters
    ws2 = wb.create_sheet("Harmonic_Eddy_Parameters")
    ws2["A1"] = "Dynamic Harmonic Eddy-Current Loss Parameters (Schedule Section 2.2)"
    ws2["A1"].font = Font(name="Calibri", size=11, bold=True, color="102A43")
    headers2 = ["Fiscal_Year", "Inverter_Connected_Feeders", "Eddy_Loss_Coeff_W_per_A2hr2", "Inverter_Current_Factor_Gammay", "Hours_Per_Year"]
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

    # Sheet 3: BESS_Fleet_Parameters
    ws3 = wb.create_sheet("BESS_Fleet_Parameters")
    ws3["A1"] = "Community BESS Fleet Operating Outlook (Schedule Section 2.3)"
    ws3["A1"].font = Font(name="Calibri", size=11, bold=True, color="102A43")
    headers3 = ["Fiscal_Year", "Active_BESS_Racks", "Fleet_RMS_Current_A", "Fresh_Resistance_R0_mOhm", "Profile_Days_Filed", "Annualization_Multiplier"]
    for c, h in enumerate(headers3, start=1):
        ws3.cell(3, c, h)
    _style_header(ws3, 3, len(headers3))
    for r_i, yr in enumerate(core.YEARS, start=4):
        ws3.cell(r_i, 1, yr)
        ws3.cell(r_i, 2, int(core.S3_N_RACKS_FY[yr])).number_format = "0"
        ws3.cell(r_i, 3, core.S3_I_RMS_FY[yr]).number_format = "#,##0"
        ws3.cell(r_i, 4, core.S3_R0_MOHM).number_format = "0.00"
        ws3.cell(r_i, 5, 20).number_format = "0"
        ws3.cell(r_i, 6, "=365/E" + str(r_i)).number_format = "0.00"
    ws3.freeze_panes = "A4"
    _autosize(ws3)

    # Sheet 4: Feeder_Asset_Register
    ws4 = wb.create_sheet("Feeder_Asset_Register")
    headers4 = ["Feeder_ID", "Zone_Substation", "SA_Operating_Zone", "Circuit_km", "Nominal_kV"]
    for c, h in enumerate(headers4, start=1):
        ws4.cell(1, c, h)
    _style_header(ws4, 1, len(headers4))
    for r_i, fm in enumerate(FEEDER_META, start=2):
        for c_i, v in enumerate(fm, start=1):
            ws4.cell(r_i, c_i, v)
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
    # 1. sa_relay_protection_calibration_2027.csv (chronological IDs matching test_date)
    p1 = os.path.join(target_dir, "sa_relay_protection_calibration_2027.csv")
    relay_models = ("SEL-751A", "ABB-REF615", "GE-F650", "Siemens-7SJ82")
    rly_raw = []
    for _ in range(1184):
        sub = FEEDER_META[int(rng.integers(0, len(FEEDER_META)))][1]
        mod = relay_models[int(rng.integers(0, len(relay_models)))]
        d_off = int(rng.integers(3, 360))
        t_dt = (dt.date(2027, 1, 1) + dt.timedelta(days=d_off)).isoformat()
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

    # 2. co_op_battery_inverter_warranty_2027.csv (chronological IDs matching opened_date)
    p2 = os.path.join(target_dir, "co_op_battery_inverter_warranty_2027.csv")
    oems = ("Sungrow-SC500", "SMA-SCS2500", "PowerElectronics-FP3", "Fronius-Tauro")
    disps = ("CLOSED_FIRMWARE", "PART_REPLACED", "NO_FAULT_FOUND", "VENDOR_CREDIT")
    wrt_raw = []
    for _ in range(864):
        sub = FEEDER_META[int(rng.integers(0, len(FEEDER_META)))][1]
        oem = oems[int(rng.integers(0, len(oems)))]
        fw = f"v{int(rng.integers(3, 6))}.{int(rng.integers(0, 14))}.{int(rng.integers(1, 9))}"
        d_off = int(rng.integers(2, 362))
        o_dt = (dt.date(2027, 1, 1) + dt.timedelta(days=d_off)).isoformat()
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

    # 1. Governing regulatory schedule PDF
    _write_governing_schedule_pdf(os.path.join(target_dir, "schedule_tvec_ulr_2028.pdf"))

    # 2. ~1,457-line operational ETL script
    etl_lines = etl_template.write_etl_script(os.path.join(target_dir, "torrens_energy_balance_etl.py"))

    # 3. SQLite MV feeder fault archive
    s1_info = _write_mv_faults_sqlite(world, os.path.join(target_dir, "mv_fault_events_2025_2027.sqlite"), rng)

    # 4. NDJSON irregular SCADA harmonic current polls
    s2_info = _write_harmonic_polls_ndjson(world, os.path.join(target_dir, "inverter_harmonic_current_polls_2025_2027.ndjson"), rng)

    # 5-7. 5-minute NEM community BESS telemetry CSVs (two large messy CSVs > 24,000 rows + annual EIS CSV)
    rack_ids, soc_info = _write_bess_soc_csv(world, os.path.join(target_dir, "bess_5min_soc_telemetry_2025_2027.csv"), rng)
    eis_info = _write_bess_eis_csv(world, rack_ids, os.path.join(target_dir, "bess_rack_impedance_tests_2025_2027.csv"), rng)
    fy_info = _write_fy_dispatch_csv(world, os.path.join(target_dir, "bess_fy2028_2031_dispatch_profiles.csv"), rng)

    # 8. Network regulatory outlook workbook
    _write_network_outlook_xlsx(os.path.join(target_dir, "tvec_fy2028_2031_network_outlook.xlsx"))

    # 9-11. Three unlabelled SA utility distractors
    _write_distractors(rng, target_dir=target_dir)

    # Distinct per-file timestamps strictly before as_of (2028-02-14)
    fallback_mtimes = {
        "torrens_energy_balance_etl.py": dt.datetime(2028, 2, 8, 5, 14, 22, tzinfo=UTC_TZ),
        "mv_fault_events_2025_2027.sqlite": dt.datetime(2028, 1, 22, 3, 41, 10, tzinfo=UTC_TZ),
        "inverter_harmonic_current_polls_2025_2027.ndjson": dt.datetime(2028, 1, 25, 4, 17, 36, tzinfo=UTC_TZ),
        "bess_5min_soc_telemetry_2025_2027.csv": dt.datetime(2028, 1, 28, 2, 53, 44, tzinfo=UTC_TZ),
        "bess_rack_impedance_tests_2025_2027.csv": dt.datetime(2028, 1, 29, 6, 12, 18, tzinfo=UTC_TZ),
        "bess_fy2028_2031_dispatch_profiles.csv": dt.datetime(2028, 2, 7, 1, 39, 52, tzinfo=UTC_TZ),
        "sa_relay_protection_calibration_2027.csv": dt.datetime(2028, 1, 18, 4, 28, 6, tzinfo=UTC_TZ),
        "co_op_battery_inverter_warranty_2027.csv": dt.datetime(2028, 1, 19, 5, 5, 48, tzinfo=UTC_TZ),
    }
    postprocess.own_mtimes(target_dir, fallback_mtimes)
    postprocess.zip_folder(target_dir, target_zip, zone="Australia/Adelaide")

    # Write metadata.json OUTSIDE target/ (source, pull_date, license, distractors, as_of, zero method/figure leaks)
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
            "bess_fy2028_2031_dispatch_profiles.csv",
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
            "c_eddy_w_per_a2hr2": 0.0074,
            "bess_fresh_r0_mohm": 3.5,
            "n_feeders": 12,
        },
        "field_terms": [
            "Unrecovered Distribution Loss Ratio",
            "Schedule TVEC-ULR-2028",
            "ACST",
            "ACDT",
            "NEM",
            "BESS",
            "EIS",
            "SCADA",
        ],
        "files": {
            "schedule_tvec_ulr_2028.pdf": {"source": "Internal regulatory filing schedule (synthetic)", "pull_date": "2028-02-10", "license": "CC-BY-4.0"},
            "torrens_energy_balance_etl.py": {"source": "Internal SCADA telemetry ETL codebase (synthetic)", "pull_date": "2028-02-08", "license": "CC-BY-4.0"},
            "mv_fault_events_2025_2027.sqlite": {"source": "Simulated OMS/ADMS MV feeder fault database", "pull_date": "2028-01-22", "license": "CC-BY-4.0"},
            "inverter_harmonic_current_polls_2025_2027.ndjson": {"source": "Simulated power-quality SCADA historian polls", "pull_date": "2028-01-25", "license": "CC-BY-4.0"},
            "bess_5min_soc_telemetry_2025_2027.csv": {"source": "Simulated 5-minute NEM community BESS SoC export", "pull_date": "2028-01-28", "license": "CC-BY-4.0"},
            "bess_rack_impedance_tests_2025_2027.csv": {"source": "Simulated annual BESS rack EIS test register", "pull_date": "2028-01-29", "license": "CC-BY-4.0"},
            "bess_fy2028_2031_dispatch_profiles.csv": {"source": "Simulated FY2028-FY2031 NEM BESS dispatch schedule", "pull_date": "2028-02-07", "license": "CC-BY-4.0"},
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
        "s1": s1_info,
        "s2": s2_info,
        "soc": soc_info,
        "eis": eis_info,
        "fy": fy_info,
        "files_count": len(os.listdir(target_dir)),
        "target_zip_bytes": os.path.getsize(target_zip),
    }


if __name__ == "__main__":
    summary = build_pack(core.SEED)
    print("Built ag_task14 v3 pack:", json.dumps(summary, indent=2))
