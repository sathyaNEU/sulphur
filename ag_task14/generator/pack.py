#!/usr/bin/env python3
"""
ag_task14 v2 (Aotearoa Distributed Flex Ltd, New Zealand, NZD) — Input Pack Generator
=====================================================================================
Generates all 11 authentic files inside target/ (or --out <dir>/target), builds
target.zip with distinct per-file Pacific/Auckland timestamps via postprocess.py,
and emits metadata.json outside target/.

Zero draft rows, zero data dictionary/crosswalk, zero file whitelist in the PDF,
zero author vocabulary, realistic southern-hemisphere NZ seasonality & daytime
calibration hours, strictly pre-2025 install vintages, and disjoint personnel
rosters across commercial PDF, field calibration techs, and distractor files.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import core  # noqa: E402
import etl_template  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

NZ_TZ = ZoneInfo("Pacific/Auckland")
UTC_TZ = dt.timezone.utc
AS_OF_DATE = "2028-03-15"

SUBSTATIONS = [
    ("SUB_HAM_E", "Hamilton East GXP Feeder Bay", "Waikato", 33.0, 36.0),
    ("SUB_TEA_W", "Te Awamutu Regional Bay", "Waikato", 33.0, 40.0),
    ("SUB_RIC_C", "Riccarton West Zone Substation", "Canterbury", 66.0, 34.0),
    ("SUB_HOR_C", "Hornby Industrial Feeder Bay", "Canterbury", 66.0, 44.0),
    ("SUB_PEN_A", "Penrose South Metro Bay", "Auckland", 33.0, 38.0),
    ("SUB_GRA_W", "Gracefield Harbour Bay", "Wellington", 33.0, 42.0),
]
ZONES = ["Waikato", "Canterbury", "Auckland", "Wellington"]
HOLD_CATS = ["N1_TIE_BACKFEED", "SWITCHGEAR_MAINT", "BUS_SECTION_ISOL", "TAP_CHANGER_SERV"]
FIELD_TECHS = ["Amanda Joe", "Gregory Wall", "Mila Pedersen", "Mahi Bright"]
DGA_TECHS = ["Amaia Gordon", "Michael Gray"]
LIDAR_SURVEYORS = ["Xavier Hodson", "Terence Fox"]
INSTALL_VINTAGES = [
    f"{yr}-Q{q}"
    for yr in range(2019, 2024)
    for q in (1, 2, 3, 4)
    if not (yr == 2023 and q >= 3)
]


def _nz_temp_c(ts_utc: dt.datetime, zone: str, rng: np.random.Generator) -> float:
    """Realistic New Zealand southern-hemisphere diurnal & seasonal air temperature (C)."""
    loc = ts_utc.astimezone(NZ_TZ)
    doy = loc.timetuple().tm_yday
    hod = loc.hour + loc.minute / 60.0
    zone_base = {"Auckland": 16.2, "Waikato": 14.8, "Wellington": 13.4, "Canterbury": 12.1}[zone]
    # Southern hemisphere: warmest in late Jan (doy ~ 28), coolest in late Jul (doy ~ 210)
    seasonal = 5.4 * math.cos(2.0 * math.pi * (doy - 28.0) / 365.0)
    # Peak around 15:00 NZ local time
    diurnal = 3.8 * math.cos(2.0 * math.pi * (hod - 15.0) / 24.0)
    return round(zone_base + seasonal + diurnal + float(rng.normal(0.0, 1.8)), 2)


def _archive_hour_utc(hour_idx: int) -> dt.datetime:
    """Map 0..26,279 to exact UTC hourly timestamps across 2025-2027 (8,760 hr/yr)."""
    yr_offset = hour_idx // 8760
    hr_in_yr = hour_idx % 8760
    base = dt.datetime(2025 + yr_offset, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    return base + dt.timedelta(hours=hr_in_yr)


def _write_csv(path: Path, cols: List[str], rows: List[Dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def _build_commercial_pdf(dest_pdf: Path) -> None:
    """Generate clean 1-page Schedule ADF-FLEX-2028 commercial PDF via officepdf.py."""
    styles = getSampleStyleSheet()
    title_s = ParagraphStyle(
        "TitleADF",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=14.5,
        leading=18,
        textColor=colors.HexColor("#10304B"),
        spaceAfter=4,
        alignment=0,
    )
    sub_s = ParagraphStyle(
        "SubADF",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.0,
        leading=12,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=8,
    )
    h2_s = ParagraphStyle(
        "H2ADF",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=13,
        textColor=colors.HexColor("#10304B"),
        spaceBefore=7,
        spaceAfter=3,
    )
    body_s = ParagraphStyle(
        "BodyADF",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.8,
        leading=12.0,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4,
    )
    cell_s = ParagraphStyle(
        "CellADF",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.1,
        leading=10.2,
        textColor=colors.HexColor("#111827"),
    )
    hdr_s = ParagraphStyle(
        "HdrADF",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.0,
        leading=10.0,
        textColor=colors.HexColor("#10304B"),
    )

    story = [
        Paragraph("AOTEAROA DISTRIBUTED FLEX LTD", sub_s),
        Paragraph("Schedule ADF-FLEX-2028: FY2028 DER Remediation Capital Allocation Terms", title_s),
        Paragraph(
            "Effective Date: 15 March 2028 | Issued by: Capacity Planning Desk (Ava Smith) | "
            "Currency: New Zealand Dollars (NZD) | Coverage: Waikato, Canterbury, Auckland, Wellington",
            sub_s,
        ),
        Paragraph("1. Scope, Candidate Programs, and Operational Record Conventions", h2_s),
        Paragraph(
            "1.1 Capital Menu. For the FY2028 flexibility remediation capital cycle, five discrete engineering "
            "programs are eligible for funding under a fixed capital ceiling of NZD 1,400 thousand "
            "(NZD 1.40 million). Each program is indivisible (funded in full or deferred in full) and carries "
            "the firm upfront capital cost listed below.",
            body_s,
        ),
    ]

    tbl_data = [
        [
            Paragraph("Program ID", hdr_s),
            Paragraph("Engineering Scope", hdr_s),
            Paragraph("Upfront Capex (NZD k)", hdr_s),
            Paragraph("Valuation Basis", hdr_s),
        ],
        [
            Paragraph("P1_NILM_Bayes_Filter", cell_s),
            Paragraph("Edge-AI behind-the-meter DER curtailment event dispatch filter", cell_s),
            Paragraph("660", cell_s),
            Paragraph("Section 2.1", cell_s),
        ],
        [
            Paragraph("P2_Urban_DOE_Unlock", cell_s),
            Paragraph("SCADA-monitored urban Dynamic Operating Envelope release", cell_s),
            Paragraph("700", cell_s),
            Paragraph("Section 2.2", cell_s),
        ],
        [
            Paragraph("P3_Res_OTA_Cadence", cell_s),
            Paragraph("Accelerated 6-month OTA calibration across 24,000 residential inverters", cell_s),
            Paragraph("680", cell_s),
            Paragraph("Section 2.3", cell_s),
        ],
        [
            Paragraph("P4_CI_Field_Calibration", cell_s),
            Paragraph("Accelerated 6-month field calibration across 1,200 C&amp;I revenue gateways", cell_s),
            Paragraph("670", cell_s),
            Paragraph("Section 2.3", cell_s),
        ],
        [
            Paragraph("P5_Rural_Static_Waiver", cell_s),
            Paragraph("Unmonitored rural feeder static switching-hold waiver", cell_s),
            Paragraph("660", cell_s),
            Paragraph("Section 2.2", cell_s),
        ],
    ]
    tbl = Table(tbl_data, colWidths=[39 * mm, 76 * mm, 28 * mm, 27 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#10304B")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.extend([tbl, Spacer(1, 5)])

    story.extend(
        [
            Paragraph(
                "1.2 Operational Archive Conventions. Historical operational telemetry covers the three standard "
                "commercial years 2025 through 2027 (8,760 hours per standard year; leap-day 29 February excluded "
                "from annualized conversions). All operational records must be aligned to canonical UTC intervals "
                "from Pacific/Auckland local wall timestamps where applicable, converted to standard engineering "
                "units (MW, MWh, kWh/month), stripped of bench-diagnostic simulator frames (run_mode = BENCH_DIAG), "
                "and deduplicated by retaining the highest canonical sequence transmission per observation slot.",
                body_s,
            ),
            Paragraph("2. Program Settlement Recovery Definitions", h2_s),
            Paragraph(
                "2.1 Behind-the-Meter DER Event Dispatch (P1_NILM_Bayes_Filter). Each candidate half-hour DER "
                "curtailment event nominated into Transpower and retailer flexibility settlement earns +1.00 MWh "
                "per MWh of verified genuine curtailment dispatched, and incurs a settlement clawback penalty of "
                "-1.75 MWh per MWh of false-positive non-curtailment dispatched (c_fp = 1.75). Candidate volume "
                "for FY2028 is annualized at the three-year historical run rate (12,000 candidate events/yr, equal "
                "to one-third of the three-year operational event archive). Expected annual net recovery for P1 is "
                "evaluated under the dispatch decision rule across the four edge classifier indicators that "
                "maximizes expected net settled energy under the +1.00 / -1.75 settlement rule.",
                body_s,
            ),
            Paragraph(
                "2.2 Zone-Substation Hosting Capacity Release (P2_Urban_DOE_Unlock and P5_Rural_Static_Waiver). "
                "Let alpha_phys denote the fraction of booked N-1 planned switching-hold MW that is physically "
                "energized on parent substation transformer bays during scheduled switching windows. Under "
                "P2_Urban_DOE_Unlock, real-time bay SCADA telemetry unlocks 1,040 MWh/yr of non-hold feeder "
                "congestion plus the physically un-energized fraction (1 - alpha_phys) of the 5,200 MWh/yr urban "
                "curtailed switching-hold baseline with zero overload breaches: "
                "P2 annual recovery = 1,040 + (1 - alpha_phys) x 5,200 MWh/yr. "
                "Under P5_Rural_Static_Waiver, unmonitored rural feeders release 620 MWh/yr non-hold plus "
                "5,450 MWh/yr switching-hold volume administratively, subject to a 3.80x thermal-overload breach "
                "clawback on the physically energized fraction: "
                "P5 annual recovery = 620 + (1 - 3.80 x alpha_phys) x 5,450 MWh/yr.",
                body_s,
            ),
            Paragraph(
                "2.3 Accelerated Calibration Cadence (P3_Res_OTA_Cadence and P4_CI_Field_Calibration). "
                "Both programs shorten the fleet calibration interval from 12 months to 6 months. Device metering "
                "drift resets cleanly to zero immediately after each calibration event (zero drift at elapsed age "
                "zero). For each segment separately (24,000 residential inverters for P3; 1,200 C&amp;I revenue "
                "gateways for P4), annual settlement energy savings (in MWh/yr) equal fleet size multiplied by "
                "12 months times the reduction in cycle-average monthly drift rate from a 12-month cycle to a "
                "6-month cycle, divided by 1,000, where the cycle-average monthly drift rate over a T-month cycle "
                "is the mean instantaneous monthly drift (kWh/month per device) across elapsed cycle age from "
                "0 to T months.",
                body_s,
            ),
            Paragraph("3. Commercial Valuation Equation and Capital Allocation Rule", h2_s),
            Paragraph(
                "3.1 Three-Year Net Economic Value. Contracted flexibility settlement is valued over a three-year "
                "commercial tariff window (FY2028-FY2030) at a flat contracted rate of NZD 185 per MWh "
                "(NZD 0.555 thousand per MWh/yr of annual recovery). For each candidate program, three-year net "
                "economic value (in NZD thousands) equals 3 x 0.185 x Annual Recovery (MWh/yr) minus Upfront "
                "Capex (NZD thousands).",
                body_s,
            ),
            Paragraph(
                "3.2 Binding Capital Budget Selection. The capital committee selects the subset of candidate "
                "programs maximizing combined three-year net economic value subject to total upfront capital "
                "not exceeding NZD 1,400 thousand. Because every pair of programs costs between NZD 1,320k and "
                "NZD 1,380k while any three programs cost at least NZD 1,990k, at most two programs can be funded "
                "within the FY2028 ceiling.",
                body_s,
            ),
            Paragraph(
                "3.3 Committee Reporting Package. Submissions to capacity planning must report: (a) staged "
                "operational record counts across the staged operational telemetry streams; (b) the recommended "
                "two-program funding slate with total capital spend and combined three-year net value; (c) the "
                "estimated GridPulse-v3 misclassification rate and P1 annual MWh and three-year net value; (d) the "
                "estimated physically energized switching-hold occupancy fraction alpha_phys alongside P2 and P5 "
                "annual MWh and three-year net values; and (e) residential (P3) and C&amp;I (P4) six-month "
                "calibration acceleration savings in MWh/yr and three-year net value.",
                body_s,
            ),
        ]
    )

    officepdf.build(
        str(dest_pdf),
        story,
        title="Schedule ADF-FLEX-2028: FY2028 DER Remediation Capital Allocation Terms",
        author="Ava Smith",
        subject="FY2028 DER Settlement Remediation Capital Allocation Schedule",
        footer="Aotearoa Distributed Flex Ltd  |  Schedule ADF-FLEX-2028 (Effective 15 March 2028)",
        created=dt.datetime(2028, 3, 8, 14, 20, 0, tzinfo=NZ_TZ),
        modified=dt.datetime(2028, 3, 8, 14, 20, 0, tzinfo=NZ_TZ),
        margin_mm=15,
        top_mm=12,
        bottom_mm=12,
        font="Liberation Sans",
        body_pt=8.4,
    )


def _style_header(ws, row_idx: int, n_cols: int, fill_hex: str = "10304B") -> None:
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _autofit(ws) -> None:
    for col in ws.columns:
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col), default=8)
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 42)


def _build_programme_register_xlsx(dest_xlsx: Path) -> None:
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Programme_Catalog"
    ws1.append(["Aotearoa Distributed Flex Ltd - FY2028 DER Remediation Program Register"])
    ws1["A1"].font = Font(name="Calibri", size=13, bold=True, color="10304B")
    ws1.append(["Prepared: 10 March 2028 | FY2028 Flexibility Capital Cycle | Cap: NZD 1,400k"])
    ws1["A2"].font = Font(name="Calibri", size=10, italic=True, color="4B5563")
    ws1.append([])

    hdr = [
        "Program_ID",
        "Program_Name",
        "Category",
        "Upfront_Capex_NZDk",
        "Fleet_or_Baseline_Param",
        "Baseline_Value",
        "Baseline_Unit",
        "Clawback_Multiplier",
    ]
    ws1.append(hdr)
    _style_header(ws1, 4, len(hdr))
    rows = [
        ("P1_NILM_Bayes_Filter", "Edge-AI NILM Dispatch Filter", "BTM Flexibility", 660.0, "Annual candidate events", 12000, "events/yr", 1.75),
        ("P2_Urban_DOE_Unlock", "Urban SCADA Dynamic Operating Envelopes", "Hosting Capacity", 700.0, "Urban hold curtailment baseline (non-hold 1,040)", 5200, "MWh/yr", 0.0),
        ("P3_Res_OTA_Cadence", "Residential 6-Month OTA Calibration", "Metering Calibration", 680.0, "Residential inverter fleet", 24000, "inverters", 0.0),
        ("P4_CI_Field_Calibration", "C&I Gateway 6-Month Field Calibration", "Metering Calibration", 670.0, "C&I revenue gateway fleet", 1200, "gateways", 0.0),
        ("P5_Rural_Static_Waiver", "Unmonitored Rural Static Hold Waiver", "Hosting Capacity", 660.0, "Rural hold curtailment baseline (non-hold 620)", 5450, "MWh/yr", 3.80),
    ]
    for r in rows:
        ws1.append(list(r))
    for r_idx in range(5, 10):
        ws1.cell(r_idx, 4).number_format = "#,##0.0"
        ws1.cell(r_idx, 6).number_format = "#,##0"
        ws1.cell(r_idx, 8).number_format = "0.00"
    _autofit(ws1)

    ws2 = wb.create_sheet("Zone_Substations")
    hdr2 = ["Substation_ID", "Substation_Name", "Zone", "Nominal_kV", "Bay_Rating_MW", "Managed_Feeders", "Urban_NonHold_Share"]
    ws2.append(hdr2)
    _style_header(ws2, 1, len(hdr2))
    shares = [0.16, 0.18, 0.15, 0.19, 0.16, 0.16]
    for (sid, sname, zone, kv, rating), sh in zip(SUBSTATIONS, shares):
        ws2.append([sid, sname, zone, kv, rating, 4, sh])
    for r_idx in range(2, 8):
        ws2.cell(r_idx, 4).number_format = "0.0"
        ws2.cell(r_idx, 5).number_format = "0.0"
        ws2.cell(r_idx, 7).number_format = "0.00"
    _autofit(ws2)

    ws3 = wb.create_sheet("Commercial_Parameters")
    hdr3 = ["Parameter", "Value", "Units", "Reference"]
    ws3.append(hdr3)
    _style_header(ws3, 1, len(hdr3))
    params = [
        ("FY2028 Capital Budget Cap", 1400.0, "NZD k", "Schedule ADF-FLEX-2028 Sec 3.2"),
        ("Contract Valuation Horizon", 3.0, "years", "Schedule ADF-FLEX-2028 Sec 3.1"),
        ("Flexibility Settlement Tariff", 185.0, "NZD / MWh", "Schedule ADF-FLEX-2028 Sec 3.1"),
        ("Three-Year Value Factor", "=B3*B4/1000", "NZD k / (MWh/yr)", "Derived"),
        ("NILM False-Dispatch Clawback", 1.75, "MWh / MWh", "Schedule ADF-FLEX-2028 Sec 2.1"),
        ("Urban DOE Non-Hold Baseline", 1040.0, "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Urban DOE Hold Curtailment Baseline", 5200.0, "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Rural Static Non-Hold Baseline", 620.0, "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Rural Static Hold Curtailment Baseline", 5450.0, "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Rural Thermal-Breach Clawback", 3.80, "x energized hold", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Baseline Calibration Interval (T_old)", 12.0, "months", "Schedule ADF-FLEX-2028 Sec 2.3"),
        ("Accelerated Calibration Interval (T_new)", 6.0, "months", "Schedule ADF-FLEX-2028 Sec 2.3"),
    ]
    for p in params:
        ws3.append(list(p))
    _autofit(ws3)

    wb.save(dest_xlsx)
    postprocess.normalize_ooxml(
        str(dest_xlsx),
        creator="John Russell",
        last_by="John Russell",
        created="2028-03-02T22:15:22Z",
        modified="2028-03-10T03:40:18Z",
        title="FY2028 DER Remediation Program Register",
        excel=True,
        company="Aotearoa Distributed Flex Ltd",
    )


def _build_distractor_tariff_xlsx(dest_xlsx: Path) -> None:
    """Unlabelled distractor #3: Waikato third-party fibre pole-attachment tariff schedule."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Pole_Attachment_Fees_2028"
    ws.append(["Waikato Regional Infrastructure Consents - Pole Attachment Schedule (FY2028)"])
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="2B4C3F")
    ws.append(["Effective 1 April 2028 | Issued by Infrastructure Consents Desk"])
    ws.append([])
    hdr = ["Attachment_Tier", "Span_Length_Band_m", "Annual_Fee_NZD_per_Pole", "Make_Ready_Inspect_NZD", "Renewal_Term_yr"]
    ws.append(hdr)
    _style_header(ws, 4, len(hdr), fill_hex="2B4C3F")
    tiers = [
        ("Urban Concrete LV", "25-45", 46.50, 140.0, 5),
        ("Urban Timber LV", "25-45", 52.20, 165.0, 5),
        ("Suburban Shared 11kV", "45-70", 64.80, 210.0, 5),
        ("Rural Timber 11kV", "70-110", 58.40, 245.0, 7),
        ("Rural Steel 33kV Underbuild", "90-140", 91.00, 380.0, 7),
        ("Bridge Crossing Duct", "Special", 184.00, 520.0, 10),
    ]
    for t in tiers:
        ws.append(list(t))
    for r in range(5, 11):
        ws.cell(r, 3).number_format = "$#,##0.00"
        ws.cell(r, 4).number_format = "$#,##0.00"
    _autofit(ws)
    wb.save(dest_xlsx)
    postprocess.normalize_ooxml(
        str(dest_xlsx),
        creator="Sharon Pratt",
        last_by="Sharon Pratt",
        created="2028-02-15T21:05:31Z",
        modified="2028-03-07T02:22:09Z",
        title="Waikato Regional Pole Attachment Schedule FY2028",
        excel=True,
        company="Waikato Infrastructure Consents Office",
    )


def _build_distractor_csvs(target_dir: Path, seed: int) -> None:
    rng = np.random.default_rng(seed + 7701)

    # Distractor #1: transformer_dga_lab_samples_2027.csv (312 non-mechanical oil lab logs)
    dga_rows: List[Dict[str, object]] = []
    start_d = dt.date(2027, 1, 6)
    tx_ids = [f"TX_{s[0][4:]}_{i}" for s in SUBSTATIONS for i in (1, 2)]
    for i in range(312):
        samp_date = start_d + dt.timedelta(days=int(rng.integers(0, 355)))
        tx = tx_ids[i % len(tx_ids)]
        # Realistic skewed log-normal dissolved gas concentrations (ppm)
        h2 = round(float(rng.lognormal(2.9, 0.55)), 1)
        ch4 = round(float(rng.lognormal(2.4, 0.50)), 1)
        c2h4 = round(float(rng.lognormal(1.8, 0.62)), 1)
        c2h2 = round(float(max(0.0, rng.exponential(0.45) - 0.15)), 2)
        co = round(float(rng.lognormal(5.3, 0.35)), 1)
        oil_temp = round(float(rng.normal(52.0, 7.5)), 1)
        moisture = round(float(rng.lognormal(2.3, 0.28)), 1)
        dga_rows.append(
            {
                "sample_id": f"DGA27-{i + 1:04d}",
                "sample_date": samp_date.isoformat(),
                "transformer_id": tx,
                "h2_ppm": h2,
                "ch4_ppm": ch4,
                "c2h4_ppm": c2h4,
                "c2h2_ppm": c2h2,
                "co_ppm": co,
                "oil_temp_c": oil_temp,
                "moisture_ppm": moisture,
                "lab_analyst": DGA_TECHS[int(rng.integers(0, len(DGA_TECHS)))],
            }
        )
    dga_rows.sort(key=lambda r: (r["sample_date"], r["sample_id"]))
    _write_csv(
        target_dir / "transformer_dga_lab_samples_2027.csv",
        list(dga_rows[0].keys()),
        dga_rows,
    )

    # Distractor #2: lidar_vegetation_clearance_2027.csv (420 span clearance surveys)
    veg_rows: List[Dict[str, object]] = []
    species = ["Pinus radiata", "Eucalyptus globulus", "Cupressus macrocarpa", "Acacia melanoxylon", "Cordyline australis"]
    for i in range(420):
        s_date = dt.date(2027, 1, 9) + dt.timedelta(days=int(rng.integers(0, 350)))
        zone = ZONES[int(rng.integers(0, len(ZONES)))]
        span_m = round(float(rng.uniform(32.0, 98.0)), 1)
        clr_m = round(float(np.clip(rng.gamma(4.5, 0.72), 0.85, 8.5)), 2)
        canopy_m = round(float(rng.uniform(6.5, 21.0)), 1)
        action = "TRIM_PRIORITY" if clr_m < 1.8 else ("MONITOR" if clr_m < 3.0 else "COMPLIANT")
        veg_rows.append(
            {
                "survey_id": f"LID27-{i + 1:04d}",
                "flight_date": s_date.isoformat(),
                "zone": zone,
                "feeder_span": f"SP-{zone[:3].upper()}-{int(rng.integers(101, 499))}",
                "span_length_m": span_m,
                "min_clearance_m": clr_m,
                "canopy_height_m": canopy_m,
                "dominant_species": species[int(rng.integers(0, len(species)))],
                "clearance_status": action,
                "surveyor": LIDAR_SURVEYORS[int(rng.integers(0, len(LIDAR_SURVEYORS)))],
            }
        )
    veg_rows.sort(key=lambda r: (r["flight_date"], r["survey_id"]))
    _write_csv(
        target_dir / "lidar_vegetation_clearance_2027.csv",
        list(veg_rows[0].keys()),
        veg_rows,
    )


def build_pack(out_root: Path | None = None, seed: int = core.SEED) -> Dict[str, object]:
    """Build all 11 input files under target/, target.zip, and metadata.json."""
    root = Path(out_root) if out_root is not None else TASK_DIR
    target_dir = root / "target"
    target_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale target files if rebuilding in place
    for existing in target_dir.iterdir():
        if existing.is_file():
            existing.unlink()

    world = core.simulate_world(seed)
    rng_mess = np.random.default_rng(seed + 5500)

    # 1. Shipped pure-stdlib staging ETL (~1,700 lines)
    etl_lines = etl_template.write_etl(target_dir / "aotearoa_der_conformation_etl.py")

    # 2. Commercial Schedule PDF + Programme Register XLSX
    _build_commercial_pdf(target_dir / "schedule_adf_flex_2028.pdf")
    _build_programme_register_xlsx(target_dir / "fy2028_remediation_programme_register.xlsx")

    # 3. Three unlabelled NZ utility distractors
    _build_distractor_csvs(target_dir, seed)
    _build_distractor_tariff_xlsx(target_dir / "waikato_pole_attachment_tariff_2028.xlsx")

    def _interleave_sorted(
        prod_entries: List[Tuple[float, Dict[str, object]]],
        bench_entries: List[Tuple[float, Dict[str, object]]],
    ) -> List[Dict[str, object]]:
        """Merge chronologically ordered PROD_LIVE and BENCH_DIAG rows without disturbing PROD_LIVE sequence order."""
        bench_sorted = sorted(bench_entries, key=lambda x: x[0])
        merged: List[Dict[str, object]] = []
        bi = 0
        nb = len(bench_sorted)
        for ts_p, row_p in prod_entries:
            while bi < nb and bench_sorted[bi][0] <= ts_p:
                merged.append(bench_sorted[bi][1])
                bi += 1
            merged.append(row_p)
        while bi < nb:
            merged.append(bench_sorted[bi][1])
            bi += 1
        return merged

    def _nearest_weekday(d: dt.date, lo: dt.date, hi: dt.date) -> dt.date:
        if d < lo:
            d = lo
        if d > hi:
            d = hi
        wd = d.weekday()
        if wd == 5:  # Saturday
            d = d - dt.timedelta(days=1) if d - dt.timedelta(days=1) >= lo else d + dt.timedelta(days=2)
        elif wd == 6:  # Sunday
            d = d + dt.timedelta(days=1) if d + dt.timedelta(days=1) <= hi else d - dt.timedelta(days=2)
        return d

    # -----------------------------------------------------------------------
    # 4. Raw messy stream #1: nilm_classifier_events_2025_2027.csv (36,000 valid)
    # -----------------------------------------------------------------------
    s1 = world["s1"]
    nilm_prod: List[Tuple[float, Dict[str, object]]] = []
    # Spread 36,000 half-hour candidate events across 2025-2027 (52,560 half-hours -> stride ~ 1.46)
    base_start = dt.datetime(2025, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
    slot_indices = np.floor(np.linspace(0, 52559, core.S1_N_ARCHIVE_EVENTS)).astype(int)
    seq_by_zone = {z: 500 for z in ZONES}

    for i in range(core.S1_N_ARCHIVE_EVENTS):
        ev_id = f"EV-{i + 1:06d}"
        slot_utc = base_start + dt.timedelta(minutes=30 * int(slot_indices[i]))
        slot_ep = slot_utc.timestamp()
        zone = ZONES[int(rng_mess.integers(0, len(ZONES)))]
        feeder = f"FDR-{zone[:3].upper()}-{int(rng_mess.integers(1, 25)):02d}"
        q_mwh = float(s1["q_mwh"][i])
        v0, v1, v2, v3 = (int(s1["votes"][i, k]) for k in range(4))
        seq_by_zone[zone] = (seq_by_zone[zone] + int(rng_mess.integers(5, 11))) % 65536
        seq_cur = seq_by_zone[zone]

        # ~3.2% of valid rows emitted in kWh instead of MWh (tests unit scaling)
        if float(rng_mess.random()) < 0.032:
            val_out = round(q_mwh * 1000.0, 2)
            unit_out = "kWh"
        else:
            val_out = round(q_mwh, 4)
            unit_out = "MWh"

        # ~2.8% of valid rows carry small MQTT poll jitter (+19..85s) + an older pre-transmission duplicate!
        u_ts = float(rng_mess.random())
        if u_ts < 0.028:
            nilm_prod.append(
                (
                    slot_ep,
                    {
                        "event_id": ev_id,
                        "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tz_tag": "UTC",
                        "zone": zone,
                        "feeder_id": feeder,
                        "curtailable_val": round(q_mwh * float(rng_mess.uniform(0.86, 0.97)), 4),
                        "unit_code": "MWh",
                        "v_gridpulse": 1 - v0,
                        "v_kiwiedge": v1,
                        "v_solarsense": v2,
                        "v_edgewatch": v3,
                        "seq_uint16": (seq_cur - 2) % 65536,
                        "run_mode": "PROD_LIVE",
                    },
                )
            )
            jitter_sec = int(rng_mess.integers(19, 86))
            ts_str = (slot_utc + dt.timedelta(seconds=jitter_sec)).strftime("%Y-%m-%dT%H:%M:%SZ")
            tz_h = "UTC"
        elif u_ts < 0.083:
            # ~5.5% NZ local-wall timestamp
            loc_dt = slot_utc.astimezone(NZ_TZ)
            ts_str = loc_dt.strftime("%Y-%m-%d %H:%M:%S")
            tz_h = "NZ_WALL_1" if loc_dt.fold == 1 else "NZ_LOCAL"
        else:
            ts_str = slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
            tz_h = "UTC"

        nilm_prod.append(
            (
                slot_ep,
                {
                    "event_id": ev_id,
                    "ts_local_or_utc": ts_str,
                    "tz_tag": tz_h,
                    "zone": zone,
                    "feeder_id": feeder,
                    "curtailable_val": val_out,
                    "unit_code": unit_out,
                    "v_gridpulse": v0,
                    "v_kiwiedge": v1,
                    "v_solarsense": v2,
                    "v_edgewatch": v3,
                    "seq_uint16": seq_cur,
                    "run_mode": "PROD_LIVE",
                },
            )
        )

    # Interleave 240 varied BENCH_DIAG simulator packets across 2025-2027
    nilm_bench: List[Tuple[float, Dict[str, object]]] = []
    for b in range(240):
        slot_utc = base_start + dt.timedelta(minutes=30 * int(rng_mess.integers(0, 52560)))
        bz = ZONES[int(rng_mess.integers(0, len(ZONES)))]
        bfdr = f"FDR-{bz[:3].upper()}-{int(rng_mess.integers(1, 25)):02d}"
        nilm_bench.append(
            (
                slot_utc.timestamp(),
                {
                    "event_id": f"EV-SIM-{b + 1:04d}",
                    "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tz_tag": "UTC",
                    "zone": bz,
                    "feeder_id": bfdr,
                    "curtailable_val": round(float(rng_mess.uniform(0.25, 4.8)), 4),
                    "unit_code": "MWh",
                    "v_gridpulse": int(rng_mess.integers(0, 2)),
                    "v_kiwiedge": int(rng_mess.integers(0, 2)),
                    "v_solarsense": int(rng_mess.integers(0, 2)),
                    "v_edgewatch": int(rng_mess.integers(0, 2)),
                    "seq_uint16": int(rng_mess.integers(100, 65000)),
                    "run_mode": "BENCH_DIAG",
                },
            )
        )
    nilm_rows = _interleave_sorted(nilm_prod, nilm_bench)
    _write_csv(
        target_dir / "nilm_classifier_events_2025_2027.csv",
        [
            "event_id", "ts_local_or_utc", "tz_tag", "zone", "feeder_id",
            "curtailable_val", "unit_code", "v_gridpulse", "v_kiwiedge",
            "v_solarsense", "v_edgewatch", "seq_uint16", "run_mode",
        ],
        nilm_rows,
    )

    # -----------------------------------------------------------------------
    # 5. Raw messy streams #2, #3, #4: ADMS headroom, Switching bookings, Bay load
    # -----------------------------------------------------------------------
    s2 = world["s2"]
    adms_prod: List[Tuple[float, Dict[str, object]]] = []
    book_prod: List[Tuple[float, Dict[str, object]]] = []
    bay_prod: List[Tuple[float, Dict[str, object]]] = []

    seq_adms = [200] * 6
    seq_book = [400] * 6
    # Start bay RTU sequence at 100 and increment by +30 per hourly dump (2-min heartbeat ticks)
    # -> wraps 65,536 cleanly right around mid-2026 (hour ~ 2,184 of 4,380 per substation!)
    seq_bay = [100] * 6
    book_counter = 0

    for h in range(core.S2_N_HOURS_ARCHIVE):
        slot_utc = _archive_hour_utc(h)
        slot_ep = slot_utc.timestamp()
        si = int(s2["sub_idx"][h])
        sid, _, zone, nom_kv, rating_mw = SUBSTATIONS[si]
        adms_mw = float(s2["adms_allocated_mw"][h])
        hold_mw = float(s2["booked_hold_mw"][h])
        pbay_mw = float(s2["p_bay_mw"][h])
        has_h = bool(s2["has_hold"][h])
        temp_c = _nz_temp_c(slot_utc, zone, rng_mess)

        # ADMS row
        seq_adms[si] = (seq_adms[si] + 12) % 65536
        sa = seq_adms[si]
        if float(rng_mess.random()) < 0.024:
            adms_prod.append(
                (
                    slot_ep,
                    {
                        "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tz_tag": "UTC",
                        "substation_id": sid,
                        "zone": zone,
                        "rated_mw": rating_mw,
                        "allocated_val": round(adms_mw * float(rng_mess.uniform(0.93, 0.98)), 4),
                        "unit_code": "MW",
                        "air_temp_c": temp_c,
                        "seq_uint16": (sa - 2) % 65536,
                        "run_mode": "PROD_LIVE",
                    },
                )
            )
            ts_a = (slot_utc + dt.timedelta(seconds=int(rng_mess.integers(15, 75)))).strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            ts_a = slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

        if float(rng_mess.random()) < 0.014:
            adms_val_out, adms_unit = round(adms_mw * 1000.0, 1), "kW"
        else:
            adms_val_out, adms_unit = round(adms_mw, 4), "MW"

        adms_prod.append(
            (
                slot_ep,
                {
                    "ts_local_or_utc": ts_a,
                    "tz_tag": "UTC",
                    "substation_id": sid,
                    "zone": zone,
                    "rated_mw": rating_mw,
                    "allocated_val": adms_val_out,
                    "unit_code": adms_unit,
                    "air_temp_c": temp_c,
                    "seq_uint16": sa,
                    "run_mode": "PROD_LIVE",
                },
            )
        )

        # Switching booking row (present whenever has_hold is True)
        if has_h:
            book_counter += 1
            bk_id = f"SWB-{book_counter:05d}"
            seq_book[si] = (seq_book[si] + 5) % 65536
            sb = seq_book[si]
            hcat = HOLD_CATS[int(rng_mess.integers(0, len(HOLD_CATS)))]
            # ~4.2% in kW (tests silent unit scaling failure!)
            if float(rng_mess.random()) < 0.042:
                bk_val, bk_unit = round(hold_mw * 1000.0, 1), "kW"
            else:
                bk_val, bk_unit = round(hold_mw, 4), "MW"

            if float(rng_mess.random()) < 0.032:
                book_prod.append(
                    (
                        slot_ep,
                        {
                            "booking_id": bk_id,
                            "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "tz_tag": "UTC",
                            "substation_id": sid,
                            "zone": zone,
                            "booked_hold_val": round(hold_mw * float(rng_mess.uniform(0.80, 0.92)), 4),
                            "unit_code": "MW",
                            "hold_category": hcat,
                            "seq_uint16": (sb - 1) % 65536,
                            "run_mode": "PROD_LIVE",
                        },
                    )
                )
            book_prod.append(
                (
                    slot_ep,
                    {
                        "booking_id": bk_id,
                        "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tz_tag": "UTC",
                        "substation_id": sid,
                        "zone": zone,
                        "booked_hold_val": bk_val,
                        "unit_code": bk_unit,
                        "hold_category": hcat,
                        "seq_uint16": sb,
                        "run_mode": "PROD_LIVE",
                    },
                )
            )

        # Substation physical bay meter row (wraps uint16 in mid-2026 + NZ_LOCAL wall timestamps!)
        seq_bay[si] = (seq_bay[si] + 30) % 65536
        sby = seq_bay[si]
        volt_kv = round(nom_kv * float(rng_mess.normal(1.002, 0.008)), 2)

        # ~10% of bay rows emitted in Pacific/Auckland local wall time
        if float(rng_mess.random()) < 0.10:
            loc_dt = slot_utc.astimezone(NZ_TZ)
            ts_b = loc_dt.strftime("%Y-%m-%d %H:%M:%S")
            tz_b = "NZ_WALL_1" if loc_dt.fold == 1 else "NZ_LOCAL"
        else:
            ts_b = slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
            tz_b = "UTC"

        if float(rng_mess.random()) < 0.020:
            bay_prod.append(
                (
                    slot_ep,
                    {
                        "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tz_tag": "UTC",
                        "substation_id": sid,
                        "zone": zone,
                        "bay_meter_val": round(pbay_mw * float(rng_mess.uniform(1.01, 1.05)), 4),
                        "unit_code": "MW",
                        "bay_voltage_kv": volt_kv,
                        "seq_uint16": (sby - 1) % 65536,
                        "run_mode": "PROD_LIVE",
                    },
                )
            )

        bay_prod.append(
            (
                slot_ep,
                {
                    "ts_local_or_utc": ts_b,
                    "tz_tag": tz_b,
                    "substation_id": sid,
                    "zone": zone,
                    "bay_meter_val": round(pbay_mw, 4),
                    "unit_code": "MW",
                    "bay_voltage_kv": volt_kv,
                    "seq_uint16": sby,
                    "run_mode": "PROD_LIVE",
                },
            )
        )

    # Interleave varied BENCH_DIAG packets into ADMS, bookings, bay
    adms_bench: List[Tuple[float, Dict[str, object]]] = []
    bay_bench: List[Tuple[float, Dict[str, object]]] = []
    for b in range(150):
        slot_utc = _archive_hour_utc(int(rng_mess.integers(0, core.S2_N_HOURS_ARCHIVE)))
        sid, _, zone, nom_kv, rating_mw = SUBSTATIONS[int(rng_mess.integers(0, len(SUBSTATIONS)))]
        b_temp = _nz_temp_c(slot_utc, zone, rng_mess)
        adms_bench.append(
            (
                slot_utc.timestamp(),
                {
                    "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tz_tag": "UTC",
                    "substation_id": sid,
                    "zone": zone,
                    "rated_mw": rating_mw,
                    "allocated_val": round(float(rng_mess.uniform(14.0, rating_mw * 0.92)), 4),
                    "unit_code": "MW",
                    "air_temp_c": b_temp,
                    "seq_uint16": int(rng_mess.integers(100, 65000)),
                    "run_mode": "BENCH_DIAG",
                },
            )
        )
        bay_bench.append(
            (
                slot_utc.timestamp(),
                {
                    "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tz_tag": "UTC",
                    "substation_id": sid,
                    "zone": zone,
                    "bay_meter_val": round(float(rng_mess.uniform(12.0, rating_mw * 0.88)), 4),
                    "unit_code": "MW",
                    "bay_voltage_kv": round(nom_kv * float(rng_mess.normal(1.001, 0.009)), 2),
                    "seq_uint16": int(rng_mess.integers(100, 65000)),
                    "run_mode": "BENCH_DIAG",
                },
            )
        )
    book_bench: List[Tuple[float, Dict[str, object]]] = []
    for b in range(90):
        slot_utc = _archive_hour_utc(int(rng_mess.integers(0, core.S2_N_HOURS_ARCHIVE)))
        sid, _, zone, _, _ = SUBSTATIONS[int(rng_mess.integers(0, len(SUBSTATIONS)))]
        book_bench.append(
            (
                slot_utc.timestamp(),
                {
                    "booking_id": f"SWB-SIM-{b + 1:03d}",
                    "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tz_tag": "UTC",
                    "substation_id": sid,
                    "zone": zone,
                    "booked_hold_val": round(float(rng_mess.uniform(1.8, 7.4)), 4),
                    "unit_code": "MW",
                    "hold_category": HOLD_CATS[int(rng_mess.integers(0, len(HOLD_CATS)))],
                    "seq_uint16": int(rng_mess.integers(100, 65000)),
                    "run_mode": "BENCH_DIAG",
                },
            )
        )

    adms_rows = _interleave_sorted(adms_prod, adms_bench)
    book_rows = _interleave_sorted(book_prod, book_bench)
    bay_rows = _interleave_sorted(bay_prod, bay_bench)

    _write_csv(
        target_dir / "adms_feeder_headroom_2025_2027.csv",
        ["ts_local_or_utc", "tz_tag", "substation_id", "zone", "rated_mw", "allocated_val", "unit_code", "air_temp_c", "seq_uint16", "run_mode"],
        adms_rows,
    )
    _write_csv(
        target_dir / "planned_switching_bookings_2025_2027.csv",
        ["booking_id", "ts_local_or_utc", "tz_tag", "substation_id", "zone", "booked_hold_val", "unit_code", "hold_category", "seq_uint16", "run_mode"],
        book_rows,
    )
    _write_csv(
        target_dir / "substation_bay_load_2025_2027.csv",
        ["ts_local_or_utc", "tz_tag", "substation_id", "zone", "bay_meter_val", "unit_code", "bay_voltage_kv", "seq_uint16", "run_mode"],
        bay_rows,
    )

    # -----------------------------------------------------------------------
    # 6. Raw messy stream #5: inverter_ota_calibration_log_2025_2027.csv (14,400 valid)
    # -----------------------------------------------------------------------
    s3 = world["s3"]
    d_lo = dt.date(2025, 1, 3)
    d_hi = dt.date(2027, 12, 30)
    day_span = (d_hi - d_lo).days

    # Build physically consistent, strictly daytime NZ weekday check events:
    # (a) 9,600 distinct residential inverters sampled from the 24,000-unit fleet
    cal_events: List[Tuple[dt.datetime, dt.datetime, str, str, str, str, float, float, str]] = []
    res_ids = rng_mess.choice(24000, size=core.S3_N_RES_CHECKS, replace=False) + 1
    for idx in range(core.S3_N_RES_CHECKS):
        q_val = float(s3["q_res"][idx])
        y_val = float(s3["y_res"][idx])
        cdate = _nearest_weekday(d_lo + dt.timedelta(days=int(rng_mess.integers(0, day_span + 1))), d_lo, d_hi)
        loc_dt = dt.datetime(
            cdate.year, cdate.month, cdate.day,
            int(rng_mess.integers(8, 17)), int(rng_mess.integers(0, 60)), 0, tzinfo=NZ_TZ,
        )
        slot_utc = loc_dt.astimezone(UTC_TZ)
        zone = ZONES[int(rng_mess.integers(0, len(ZONES)))]
        vintage = INSTALL_VINTAGES[int(rng_mess.integers(0, len(INSTALL_VINTAGES)))]
        tech = FIELD_TECHS[int(rng_mess.integers(0, len(FIELD_TECHS)))]
        dev_id = f"INV-R-{int(res_ids[idx]):05d}"
        cal_events.append((slot_utc, loc_dt, dev_id, "RESIDENTIAL", zone, vintage, q_val, y_val, tech))

    # (b) 4,800 C&I checks across the 1,200 C&I gateways (4 visits per gateway, snake-dealt so
    #     consecutive visit gaps match months_since_calibration cleanly inside 2025-2027!)
    n_ci_gw = 1200
    ci_order = np.argsort(s3["q_ci"])
    gw_buckets: List[List[int]] = [[] for _ in range(n_ci_gw)]
    for pos, idx_ci in enumerate(ci_order):
        rnd = pos // n_ci_gw
        rem = pos % n_ci_gw
        g = rem if (rnd % 2 == 0) else (n_ci_gw - 1 - rem)
        gw_buckets[g].append(int(idx_ci))

    for g in range(n_ci_gw):
        dev_id = f"GW-CI-{g + 1:04d}"
        zone = ZONES[int(rng_mess.integers(0, len(ZONES)))]
        vintage = INSTALL_VINTAGES[int(rng_mess.integers(0, len(INSTALL_VINTAGES)))]
        visits = [gw_buckets[g][j] for j in rng_mess.permutation(4)]
        gaps_days = [max(4, int(round(float(s3["q_ci"][visits[m]]) * 30.4375))) for m in range(1, 4)]
        total_gap = sum(gaps_days)
        max_start = max(1, day_span - total_gap - 6)
        cur_date = _nearest_weekday(d_lo + dt.timedelta(days=int(rng_mess.integers(0, max_start))), d_lo, d_hi)
        for m, idx_ci in enumerate(visits):
            if m > 0:
                raw_next = cur_date + dt.timedelta(days=gaps_days[m - 1])
                nxt = _nearest_weekday(raw_next, d_lo, d_hi)
                if nxt <= cur_date:
                    nxt = _nearest_weekday(cur_date + dt.timedelta(days=3), d_lo, d_hi)
                cur_date = nxt
            loc_dt = dt.datetime(
                cur_date.year, cur_date.month, cur_date.day,
                int(rng_mess.integers(8, 17)), int(rng_mess.integers(0, 60)), 0, tzinfo=NZ_TZ,
            )
            slot_utc = loc_dt.astimezone(UTC_TZ)
            tech = FIELD_TECHS[int(rng_mess.integers(0, len(FIELD_TECHS)))]
            cal_events.append((
                slot_utc, loc_dt, dev_id, "CI_GATEWAY", zone, vintage,
                float(s3["q_ci"][idx_ci]), float(s3["y_ci"][idx_ci]), tech,
            ))

    # Sort all 14,400 valid calibration events strictly chronologically by UTC timestamp
    cal_events.sort(key=lambda e: (e[0], e[2]))

    cal_prod: List[Tuple[float, Dict[str, object]]] = []
    seq_cal = {"RESIDENTIAL": 1000, "CI_GATEWAY": 2000}
    for k, (slot_utc, loc_dt, dev_id, seg, zone, vintage, q_val, y_val, tech) in enumerate(cal_events):
        slot_ep = slot_utc.timestamp()
        temp_c = _nz_temp_c(slot_utc, zone, rng_mess)
        chk_id = f"CAL-{k + 1:05d}"

        seq_cal[seg] = (seq_cal[seg] + 9) % 65536
        sc = seq_cal[seg]

        # ~3.8% reported in Wh_mo instead of kWh_mo (tests unit scaling!)
        if float(rng_mess.random()) < 0.038:
            d_val_out, d_unit = round(y_val * 1000.0, 2), "Wh_mo"
        else:
            d_val_out, d_unit = round(y_val, 4), "kWh_mo"

        # ~2.2% duplicate pre-sync frame
        if float(rng_mess.random()) < 0.022:
            cal_prod.append(
                (
                    slot_ep,
                    {
                        "check_id": chk_id,
                        "ts_local_or_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tz_tag": "UTC",
                        "device_id": dev_id,
                        "segment": seg,
                        "zone": zone,
                        "install_vintage": vintage,
                        "months_since_calibration": round(q_val, 4),
                        "drift_val": round(y_val * float(rng_mess.uniform(0.86, 0.96)), 4),
                        "unit_code": "kWh_mo",
                        "air_temp_c": temp_c,
                        "technician": tech,
                        "seq_uint16": (sc - 2) % 65536,
                        "run_mode": "PROD_LIVE",
                    },
                )
            )

        if float(rng_mess.random()) < 0.060:
            ts_c = loc_dt.strftime("%Y-%m-%d %H:%M:%S")
            tz_c = "NZ_WALL_1" if loc_dt.fold == 1 else "NZ_LOCAL"
        else:
            ts_c = slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
            tz_c = "UTC"

        cal_prod.append(
            (
                slot_ep,
                {
                    "check_id": chk_id,
                    "ts_local_or_utc": ts_c,
                    "tz_tag": tz_c,
                    "device_id": dev_id,
                    "segment": seg,
                    "zone": zone,
                    "install_vintage": vintage,
                    "months_since_calibration": round(q_val, 4),
                    "drift_val": d_val_out,
                    "unit_code": d_unit,
                    "air_temp_c": temp_c,
                    "technician": tech,
                    "seq_uint16": sc,
                    "run_mode": "PROD_LIVE",
                },
            )
        )

    # Interleave 120 varied BENCH_DIAG calibration bench runs across 2025-2027
    cal_bench: List[Tuple[float, Dict[str, object]]] = []
    for b in range(120):
        bdate = _nearest_weekday(d_lo + dt.timedelta(days=int(rng_mess.integers(0, day_span + 1))), d_lo, d_hi)
        bloc = dt.datetime(
            bdate.year, bdate.month, bdate.day,
            int(rng_mess.integers(8, 17)), int(rng_mess.integers(0, 60)), 0, tzinfo=NZ_TZ,
        )
        bslot = bloc.astimezone(UTC_TZ)
        bz = ZONES[int(rng_mess.integers(0, len(ZONES)))]
        bseg = "RESIDENTIAL" if float(rng_mess.random()) < 0.65 else "CI_GATEWAY"
        cal_bench.append(
            (
                bslot.timestamp(),
                {
                    "check_id": f"CAL-SIM-{b + 1:03d}",
                    "ts_local_or_utc": bslot.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tz_tag": "UTC",
                    "device_id": f"BENCH-RIG-{int(rng_mess.integers(1, 5)):02d}",
                    "segment": bseg,
                    "zone": bz,
                    "install_vintage": INSTALL_VINTAGES[int(rng_mess.integers(0, len(INSTALL_VINTAGES)))],
                    "months_since_calibration": round(float(rng_mess.uniform(1.0, 12.5)), 4),
                    "drift_val": round(float(rng_mess.uniform(6.0, 65.0)), 4),
                    "unit_code": "kWh_mo",
                    "air_temp_c": _nz_temp_c(bslot, bz, rng_mess),
                    "technician": FIELD_TECHS[int(rng_mess.integers(0, len(FIELD_TECHS)))],
                    "seq_uint16": int(rng_mess.integers(100, 65000)),
                    "run_mode": "BENCH_DIAG",
                },
            )
        )

    cal_rows = _interleave_sorted(cal_prod, cal_bench)
    _write_csv(
        target_dir / "inverter_ota_calibration_log_2025_2027.csv",
        [
            "check_id", "ts_local_or_utc", "tz_tag", "device_id", "segment", "zone",
            "install_vintage", "months_since_calibration", "drift_val", "unit_code",
            "air_temp_c", "technician", "seq_uint16", "run_mode",
        ],
        cal_rows,
    )

    # 7. Distinct realistic Pacific/Auckland weekday mtimes <= 2028-03-15 (distractors interleaved)
    mtime_fallback = {
        "nilm_classifier_events_2025_2027.csv": dt.datetime(2028, 3, 2, 9, 42, 18, tzinfo=NZ_TZ),
        "transformer_dga_lab_samples_2027.csv": dt.datetime(2028, 3, 3, 15, 18, 40, tzinfo=NZ_TZ),
        "adms_feeder_headroom_2025_2027.csv": dt.datetime(2028, 3, 6, 8, 12, 34, tzinfo=NZ_TZ),
        "planned_switching_bookings_2025_2027.csv": dt.datetime(2028, 3, 6, 10, 27, 19, tzinfo=NZ_TZ),
        "substation_bay_load_2025_2027.csv": dt.datetime(2028, 3, 6, 11, 4, 51, tzinfo=NZ_TZ),
        "inverter_ota_calibration_log_2025_2027.csv": dt.datetime(2028, 3, 7, 16, 33, 8, tzinfo=NZ_TZ),
        "lidar_vegetation_clearance_2027.csv": dt.datetime(2028, 3, 9, 11, 41, 27, tzinfo=NZ_TZ),
        "aotearoa_der_conformation_etl.py": dt.datetime(2028, 3, 13, 10, 14, 44, tzinfo=NZ_TZ),
    }
    postprocess.own_mtimes(str(target_dir), mtime_fallback)
    postprocess.zip_folder(str(target_dir), str(root / "target.zip"), prefix="", zone="Pacific/Auckland")

    # 8. Write metadata.json OUTSIDE target/
    all_target_files = sorted(p.name for p in target_dir.iterdir() if p.is_file())
    meta = {
        "task": "ag_task14",
        "organisation": "Aotearoa Distributed Flex Ltd",
        "domain": "energy-systems-utilities",
        "subdomain": "distribution-losses-energy-balance",
        "objective": "etl",
        "as_of_date": AS_OF_DATE,
        "pull_date": AS_OF_DATE,
        "source": "Synthetic operational telemetry generated from ag_task14/generator/pack.py (seed 142028) simulating New Zealand DER flexibility archives",
        "license": "Synthetic benchmark data (CC0-1.0 / internal benchmark generation)",
        "timezone": "Pacific/Auckland",
        "currency": "NZD",
        "seed": seed,
        "files_in_target": all_target_files,
        "etl_lines": etl_lines,
    }
    (root / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


if __name__ == "__main__":
    out_arg = None
    if "--out" in sys.argv:
        out_arg = Path(sys.argv[sys.argv.index("--out") + 1])
    info = build_pack(out_root=out_arg)
    print(f"Pack built: {len(info['files_in_target'])} files, ETL {info['etl_lines']} lines")
