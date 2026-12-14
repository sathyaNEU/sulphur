#!/usr/bin/env python3
"""
ag_task14 v5 -- Raw Operational Pack Generator (Nordfjord Kraftsamband AS)
Builds all 13 raw operational files under target/, metadata.json, and target.zip.

Files generated under target/:
  1.  term_sheet_nk_psh_2029.pdf                         (officepdf.py, Reidun Thomassen)
  2.  nordfjord_legacy_scada_etl.py                      (etl_template.py, Sverre Andreassen)
  3.  scada_tunnel_dispatch_envelopes_2025_2027.jsonl    (4-level nested NDJSON, 1,080 days)
  4.  statnett_grid_dispatch_telemetry_2025_2027.csv     (28k+ raw -> 26,280 hourly NO5 rows)
  5.  nordpool_no5_settlement_ledger_2025_2027.json      (4-level nested JSON, 3,600 auctions)
  6.  nordpool_no5_offpeak_pumping_prices_2025_2027.csv  (28k+ raw -> 26,280 hourly rows, EUR/NOK)
  7.  ecb_eur_nok_fx_reference_2025_2027.csv             (1,095 daily ECB EUR/NOK FX rates)
  8.  governor_event_streams_2025_2027.jsonl             (4-level nested NDJSON, 8,400 unit-months)
  9.  turbine_outage_historian_2025_2027.sqlite          (unit_registry, monthly_condition_panel, notes)
  10. nordfjord_winter2029_contract_schedule.xlsx        (postprocess.py, Stine Solberg)
  11. vestland_salmon_bypass_flow_2027.csv               (unlabelled distractor #1)
  12. sogn_snowpack_lidar_transects_2027.csv             (unlabelled distractor #2)
  13. vestland_grid_tariff_connection_fees_2028.xlsx     (unlabelled distractor #3, Jon Larsen)
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import core  # noqa: E402
import etl_template  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Nordfjord Kraftsamband AS"
GRID_ORG_NAME = "Vestland Nett AS"
OSLO_TZ = ZoneInfo("Europe/Oslo")
UTC_TZ = dt.timezone.utc

# Distinct, strictly pre-as-of (2028-02-18) stamps for every file in target/
FILE_STAMPS: Dict[str, dt.datetime] = {
    "term_sheet_nk_psh_2029.pdf": dt.datetime(2028, 2, 14, 11, 25, 0, tzinfo=UTC_TZ),
    "nordfjord_legacy_scada_etl.py": dt.datetime(2028, 2, 10, 14, 20, 0, tzinfo=UTC_TZ),
    "scada_tunnel_dispatch_envelopes_2025_2027.jsonl": dt.datetime(2028, 2, 4, 9, 15, 0, tzinfo=UTC_TZ),
    "statnett_grid_dispatch_telemetry_2025_2027.csv": dt.datetime(2028, 2, 5, 13, 42, 0, tzinfo=UTC_TZ),
    "nordpool_no5_settlement_ledger_2025_2027.json": dt.datetime(2028, 2, 6, 16, 10, 0, tzinfo=UTC_TZ),
    "nordpool_no5_offpeak_pumping_prices_2025_2027.csv": dt.datetime(2028, 2, 7, 10, 5, 0, tzinfo=UTC_TZ),
    "ecb_eur_nok_fx_reference_2025_2027.csv": dt.datetime(2028, 2, 3, 15, 30, 0, tzinfo=UTC_TZ),
    "governor_event_streams_2025_2027.jsonl": dt.datetime(2028, 2, 8, 11, 48, 0, tzinfo=UTC_TZ),
    "turbine_outage_historian_2025_2027.sqlite": dt.datetime(2028, 2, 9, 8, 55, 0, tzinfo=UTC_TZ),
    "nordfjord_winter2029_contract_schedule.xlsx": dt.datetime(2028, 2, 12, 14, 35, 0, tzinfo=UTC_TZ),
    "vestland_salmon_bypass_flow_2027.csv": dt.datetime(2028, 1, 22, 12, 18, 0, tzinfo=UTC_TZ),
    "sogn_snowpack_lidar_transects_2027.csv": dt.datetime(2028, 1, 26, 9, 50, 0, tzinfo=UTC_TZ),
    "vestland_grid_tariff_connection_fees_2028.xlsx": dt.datetime(2028, 1, 30, 15, 12, 0, tzinfo=UTC_TZ),
}

# Scheduled June tunnel dewatering inspection days excluded from station daily operating archive (15 days -> 1,080 operating days)
DEWATERING_DAYS = frozenset({
    "2025-06-11", "2025-06-12", "2025-06-13", "2025-06-14", "2025-06-15",
    "2026-06-11", "2026-06-12", "2026-06-13", "2026-06-14", "2026-06-15",
    "2027-06-11", "2027-06-12", "2027-06-13", "2027-06-14", "2027-06-15",
})


def _calendar_dates_2025_2027() -> List[dt.date]:
    d0 = dt.date(2025, 1, 1)
    return [d0 + dt.timedelta(days=k) for k in range(1095)]


def _operating_dates_1080() -> List[dt.date]:
    days = [d for d in _calendar_dates_2025_2027() if d.isoformat() not in DEWATERING_DAYS]
    assert len(days) == core.S1_N_DAYS, f"Expected {core.S1_N_DAYS} operating days, got {len(days)}"
    return days


def _winter_contract_dates_450() -> List[dt.date]:
    """150 winter contract days/yr (Jan 1..Mar 30 + Nov 1..Dec 31 = 150) x 3 yrs = 450 days."""
    out = []
    for d in _calendar_dates_2025_2027():
        if d.month in (1, 2, 11, 12) or (d.month == 3 and d.day <= 30):
            out.append(d)
    assert len(out) == 450, f"Expected 450 winter dates, got {len(out)}"
    return out


# =============================================================================
# 1. TERM SHEET PDF (VIA OFFICEPDF / LIBREOFFICE WRITER)
# =============================================================================

def _write_term_sheet_pdf(target_dir: Path) -> None:
    st_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=12.5, leading=15, spaceBefore=0, spaceAfter=3, textColor=colors.HexColor("#102A43"))
    st_sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.5, leading=11, spaceBefore=0, spaceAfter=6, textColor=colors.HexColor("#486581"))
    st_h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=9.1, leading=11.2, spaceBefore=4.5, spaceAfter=2.2, textColor=colors.HexColor("#102A43"))
    st_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=7.95, leading=10.1, spaceBefore=0, spaceAfter=2.6, textColor=colors.HexColor("#1F2933"))
    st_tbl_h = ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=7.6, leading=9.2, textColor=colors.HexColor("#102A43"))
    st_tbl_c = ParagraphStyle("TC", fontName="Helvetica", fontSize=7.5, leading=9.1, textColor=colors.HexColor("#1F2933"))
    st_tbl_r = ParagraphStyle("TR", fontName="Helvetica", fontSize=7.5, leading=9.1, alignment=TA_RIGHT, textColor=colors.HexColor("#1F2933"))

    tbl_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B3B5A")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7FA")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD2D9")),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ])

    story = [
        Paragraph("NORDFJORD KRAFTSAMBAND AS  |  TERM SHEET NK-PSH-2029", st_title),
        Paragraph(
            "Winter 2028/29 Bilateral Firm Peak-Shaving Certification Schedule  |  Storevatn Pumped-Storage Station (NO5)  |  "
            "Issued: 2028-02-14  |  Effective As-Of: 2028-02-18  |  Signatory: Reidun Thomassen, Commercial Risk Desk",
            st_sub,
        ),
        Paragraph("1. Certification Scope and Operational Conformation Authority", st_h1),
        Paragraph(
            "<b>1.1 Scope.</b> This schedule governs the Winter 2028/29 (1 November 2028 through 31 March 2029) bilateral firm "
            "peak-shaving capacity certification for Nordfjord Kraftsamband AS at Storevatn Pumped-Storage Station (Vestland, "
            "Norway, NO5 bidding zone, NOK settlement currency). Storevatn operates 24 reversible Francis pump-turbines "
            "(12 LOW_HEAD cascade units and 12 HIGH_HEAD cascade units) against a 420.0 m reference hydraulic head and a "
            "250.0 GWh contracted Winter 2028/29 peak turbine delivery block. All certification figures are stated in NOK, "
            "MWh/GWh, and dimensionless ratios without intermediate display rounding.",
            st_body,
        ),
        Paragraph(
            "<b>1.2 Archive Conformation Rules.</b> Operational dispatch, grid telemetry, and market settlement records span "
            "calendar 2025-01-01 through 2027-12-31, while the reversible turbine fleet reliability historian retains "
            "350 cumulative operating months per unit since 1996-1998 commissioning (month_idx 0..349 across 24 units), "
            "all conformed via the station conformation pipeline (nordfjord_legacy_scada_etl.py, Release 4.1.2). "
            "Storevatn daily station energy records derive from leaf UNIT_BAY payloads in MWh across both the pre-July 2026 "
            "cumulative register protocol (NK-SCADA-2025) and the post-July 2026 interval delta protocol (NK-SCADA-2026B), "
            "with parent STATION_COLLECTOR roll-up summaries omitted. Nord Pool NO5 auction authority rests on ACTIVE "
            "D+14_FINAL BIDDER_LOT records, with D+1_PROVISIONAL, RETRACTED, and AREA_AGGREGATE blocks omitted. EUR prices "
            "translate to NOK/MWh at the delivery-date ECB EUR/NOK middle rate. Governor panel records retain leaf TURBINE_NODE "
            "entries aligned to the cavern historian unit registry, omitting CASCADE_GROUP roll-ups and superseded revisions, "
            "with Europe/Oslo local timestamps aligned to UTC across October autumn clock folds. This schedule applies strictly "
            "to Storevatn station dispatch, Statnett NO5 grid telemetry, Nord Pool NO5 settlement and off-peak prices, ECB FX "
            "reference rates, and Storevatn turbine governor/outage records.",
            st_body,
        ),
        Paragraph("2. Component Accounting Definitions (Winter 2028/29 Underwriting Basis)", st_h1),
        Paragraph(
            "<b>2.1 Hydraulic Round-Trip Conversion Efficiency (eta_rt).</b> Daily net station output equals turbine generation "
            "plus upper-reservoir storage change, Y_t = E_gen,t + Delta_Storage,t (MWh/day), evaluated at the 420.0 m reference "
            "head across active pumping operating days (E_pump,t > 0). The certified conversion efficiency eta_rt measures "
            "marginal mechanical-hydraulic energy returned per MWh of pumping input E_pump,t, isolated from natural alpine "
            "catchment inflow entering Storevatn upper reservoir (E_nat, MWh/day). Gross Winter 2028/29 pumping input required "
            "for the 250.0 GWh target turbine block equals 250.0 / eta_rt (GWh).",
            st_body,
        ),
        Paragraph(
            "<b>2.2 Winter 2028/29 Peak-to-Pump Capture Ratio (M_capture).</b> Historical 2025-2027 NO5 winter reserve tenders "
            "settled under first-price Pay-As-Bid rules across varying bidder counts (N in {3, 4, 5}). Effective Winter 2028/29, "
            "Nord Pool NO5 winter reserve procurement transitions to Uniform Marginal Clearing against N = 5 competing "
            "thermal/peaker bidders whose marginal operating costs draw independently from the underlying NO5 thermal/peaker "
            "cost distribution. As an inframarginal hydro facility, Nordfjord receives the expected marginal cost of the "
            "lowest-cost competing rival, E[C_(1:5)] (NOK/MWh). The certified capture ratio equals "
            "M_capture = E[C_(1:5)] / P_pump_offpeak, where P_pump_offpeak is the conformed mean NOK/MWh price across the "
            "7,200 flagged winter off-peak pumping settlement hours (is_winter_offpeak = 1 across 2025-2027). Underwriting "
            "reports E[C_(1:5)], M_capture, and the median competing peaker marginal cost (NOK/MWh).",
            st_body,
        ),
        Paragraph(
            "<b>2.3 Winter 2028/29 Firm Turbine Availability (A_firm).</b> Each reversible pump-turbine occupies a discrete "
            "cavitation wear state x in {0, 1, ..., 19}. A scheduled monthly preventive overhaul occurs at the start of the "
            "operating month, incurring 0.76 unit-month planned downtime and resetting wear to x = 0 before the month's "
            "stochastic wear increment dx draws (so next month's wear state follows x_{t+1} = 0 + dx). Deferring overhaul "
            "incurs expected forced outage fraction 0.004 + 0.003 * x and advances wear from x to min(19, x + dx). Across the "
            "350-month historical fleet reliability record (baseline penalty weight lambda_hist = 1.0), LOW_HEAD and HIGH_HEAD "
            "cascades scheduled preventive overhauls on a forward-looking monthly basis at Nordfjord's filed corporate monthly "
            "discount factor beta = 0.96, balancing overhaul cost against cumulative expected wear-outage exposure. Baseline "
            "routine outage risk at zero wear (x = 0, forced outage 0.004) represents fixed normal operating baseline (zero "
            "incremental wear-penalty disutility); under Winter 2028/29 bilateral peak-shaving duty, contractual liquidated-"
            "damages exposure scales incremental wear disutility (proportional to wear state x) by lambda_W29 = 5.4 while "
            "monthly wear advances per the four-step distribution (0.10, 0.35, 0.35, 0.20) for dx in {0, 1, 2, 3} "
            "(mean +1.65 states/month, capped at x = 19). Certified firm availability A_firm is the steady-state unit "
            "availability (1 - expected overhaul downtime - expected forced outage) under forward-looking optimal preventive "
            "overhaul scheduling in the Winter 2028/29 duty regime, reported alongside equilibrium monthly overhaul rate and "
            "steady-state mean wear state.",
            st_body,
        ),
        Paragraph("3. Multiplicative Coverage Ratios, Commitment Bands, and Required Package", st_h1),
    ]

    band_rows = [
        [Paragraph("Commitment Band", st_tbl_h), Paragraph("Firm Block", st_tbl_h), Paragraph("Binding ACR_2029 Rule", st_tbl_h), Paragraph("G1 Diagnostic Band", st_tbl_h), Paragraph("G2 Diagnostic Band", st_tbl_h)],
        [Paragraph("<b>COMMIT_FULL</b>", st_tbl_c), Paragraph("320 MW", st_tbl_r), Paragraph("ACR_2029 >= 1.15", st_tbl_c), Paragraph("G1 >= 1.66", st_tbl_c), Paragraph("G2 >= 1.58", st_tbl_c)],
        [Paragraph("<b>COMMIT_REDUCED</b>", st_tbl_c), Paragraph("200 MW", st_tbl_r), Paragraph("1.00 <= ACR_2029 < 1.15", st_tbl_c), Paragraph("1.35 <= G1 < 1.66", st_tbl_c), Paragraph("1.30 <= G2 < 1.58", st_tbl_c)],
        [Paragraph("<b>DECLINE_MERCHANT</b>", st_tbl_c), Paragraph("0 MW", st_tbl_r), Paragraph("ACR_2029 < 1.00", st_tbl_c), Paragraph("G1 < 1.35", st_tbl_c), Paragraph("G2 < 1.30", st_tbl_c)],
    ]
    t_bands = Table(band_rows, colWidths=[110, 58, 128, 102, 102])
    t_bands.setStyle(tbl_style)

    param_rows = [
        [Paragraph("Filed Contract Parameter", st_tbl_h), Paragraph("Filed Value", st_tbl_h), Paragraph("Contract Reference", st_tbl_h)],
        [Paragraph("Reference hydraulic head / Winter target delivery block", st_tbl_c), Paragraph("420.0 m  /  250.0 GWh", st_tbl_r), Paragraph("Section 2.1; Contract Schedule", st_tbl_c)],
        [Paragraph("Winter 2028/29 competing Uniform Clearing thermal/peaker count", st_tbl_c), Paragraph("5 rivals (inframarginal PSH)", st_tbl_r), Paragraph("Section 2.2; Market Assumptions", st_tbl_c)],
        [Paragraph("Corporate monthly discount factor (beta) / Overhaul downtime", st_tbl_c), Paragraph("0.96  /  0.76 unit-month", st_tbl_r), Paragraph("Section 2.3; Overhaul Schedule", st_tbl_c)],
        [Paragraph("Forced outage schedule per wear state x in {0..19}", st_tbl_c), Paragraph("0.004 + 0.003 * x", st_tbl_r), Paragraph("Section 2.3; Overhaul Schedule", st_tbl_c)],
        [Paragraph("Winter 2028/29 wear transition P(dx=0,1,2,3) / Outage multiplier", st_tbl_c), Paragraph("(0.10, 0.35, 0.35, 0.20)  /  5.4x", st_tbl_r), Paragraph("Section 2.3; Overhaul Schedule", st_tbl_c)],
    ]
    t_params = Table(param_rows, colWidths=[235, 130, 135])
    t_params.setStyle(tbl_style)

    story.extend([
        Paragraph(
            "<b>3.1 Certification Formulas.</b> The three component estimates multiply into the binding Net Arbitrage Coverage "
            "Ratio ACR_2029 = eta_rt * M_capture * A_firm and two diagnostic underwriting hurdle ratios: "
            "G1_Energy_Spread_Cov = eta_rt * M_capture and G2_Firm_Capture_Yield = M_capture * A_firm. Band boundaries are "
            "inclusive at the lower bound (>=). ACR_2029 is the sole binding band classifier.",
            st_body,
        ),
        KeepTogether([t_bands, Spacer(1, 5)]),
        KeepTogether([t_params, Spacer(1, 5)]),
        Paragraph(
            "<b>3.2 Required Filing Package.</b> Certification submission comprises three synchronized artifacts: "
            "(1) a machine-readable JSON settlement summary for the trading desk carrying the certified commitment band, "
            "coverage ratios, stage estimates, and conformation totals; (2) a formula-driven Excel underwriting workbook "
            "for risk finance tracing each stage into G1, G2, and ACR_2029; and (3) a reproducible Python script for "
            "engineering that runs conformation from raw operating records and reproduces every certified figure.",
            st_body,
        ),
    ])

    pdf_path = target_dir / "term_sheet_nk_psh_2029.pdf"
    officepdf.build(
        str(pdf_path),
        story,
        title="Term Sheet NK-PSH-2029 -- Winter 2028/29 Peak-Shaving Certification",
        author="Reidun Thomassen",
        subject="Storevatn PSH Winter 2028/29 Bilateral Arbitrage Coverage Certification",
        footer="Nordfjord Kraftsamband AS  |  Term Sheet NK-PSH-2029  |  Effective 2028-02-18",
        created=dt.datetime(2028, 2, 14, 8, 40, 0, tzinfo=UTC_TZ),
        modified=FILE_STAMPS["term_sheet_nk_psh_2029.pdf"],
        margin_mm=15,
        top_mm=13,
        bottom_mm=13,
        producer="LibreOffice 25.8",
        header="NORDFJORD KRAFTSAMBAND AS  |  TERM SHEET NK-PSH-2029",
        page_of=True,
        body_pt=8.0,
    )


# =============================================================================
# 2. CONTRACT SCHEDULE WORKBOOK + DISTRACTOR WORKBOOK (VIA POSTPROCESS)
# =============================================================================

def _style_header_row(ws, row_idx: int, ncols: int, fill_hex: str = "1B3B5A") -> None:
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="CBD2D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border


def _autofit_sheet(ws, min_w: int = 12, max_w: int = 44) -> None:
    for col in ws.columns:
        col_letter = col[0].column_letter
        longest = 0
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            longest = max(longest, len(val))
        ws.column_dimensions[col_letter].width = max(min_w, min(max_w, longest + 3))


def _write_contract_schedule_xlsx(target_dir: Path) -> None:
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "Underwriting_Hurdles"
    ws1.append(["Metric", "Code", "Commit_Reduced_Floor", "Commit_Full_Floor", "Binding_Rule", "Schedule_Ref"])
    _style_header_row(ws1, 1, 6)
    ws1.append(["Net Arbitrage Coverage Ratio", "ACR_2029", 1.00, 1.15, "Binding commitment band classifier (inclusive >=)", "Sec 3.1"])
    ws1.append(["Energy Spread Coverage Gate", "G1_Energy_Spread_Cov", 1.35, 1.66, "Diagnostic hurdle: eta_rt * M_capture", "Sec 3.1"])
    ws1.append(["Firm Capture Yield Gate", "G2_Firm_Capture_Yield", 1.30, 1.58, "Diagnostic hurdle: M_capture * A_firm", "Sec 3.1"])
    ws1.append(["", "", "", "", "", ""])
    ws1.append(["Commitment_Band", "Firm_Block_MW", "ACR_Min_Inclusive", "ACR_Max_Exclusive", "Contract_Horizon", "Settlement_Currency"])
    _style_header_row(ws1, 6, 6, fill_hex="334E68")
    ws1.append(["COMMIT_FULL", 320, 1.15, "Unbounded", "2028-11-01 to 2029-03-31", "NOK"])
    ws1.append(["COMMIT_REDUCED", 200, 1.00, 1.15, "2028-11-01 to 2029-03-31", "NOK"])
    ws1.append(["DECLINE_MERCHANT", 0, 0.00, 1.00, "2028-11-01 to 2029-03-31", "NOK"])
    _autofit_sheet(ws1)

    ws2 = wb.create_sheet("Station_Parameters")
    ws2.append(["Parameter", "Symbol", "Value", "Unit", "Effective_Date"])
    _style_header_row(ws2, 1, 5)
    ws2.append(["Reference hydraulic head (Storevatn Upper)", "H_ref", 420.0, "m", "2028-02-18"])
    ws2.append(["Winter 2028/29 target turbine delivery block", "Q_block", 250.0, "GWh", "2028-11-01"])
    ws2.append(["Total reversible Francis pump-turbines", "N_units", 24, "units", "2028-02-18"])
    ws2.append(["LOW_HEAD cascade unit count", "N_low_head", 12, "units", "2028-02-18"])
    ws2.append(["HIGH_HEAD cascade unit count", "N_high_head", 12, "units", "2028-02-18"])
    ws2.append(["SCADA protocol cutover date (NK-SCADA-2025 to 2026B)", "T_cutover", "2026-07-01", "ISO date", "2026-07-01"])
    _autofit_sheet(ws2)

    ws3 = wb.create_sheet("Market_Assumptions")
    ws3.append(["Parameter", "Symbol", "Value", "Unit", "Contract_Basis"])
    _style_header_row(ws3, 1, 5)
    ws3.append(["Historical NO5 reserve tender clearing format (2025-2027)", "Rule_hist", "Pay-As-Bid", "format", "Nord Pool NO5"])
    ws3.append(["Winter 2028/29 NO5 reserve clearing format", "Rule_2029", "Uniform Marginal Clearing", "format", "Term Sheet Sec 2.2"])
    ws3.append(["Competing thermal/peaker bidders in Winter 2028/29", "N_rivals", 5, "bidders", "Term Sheet Sec 2.2"])
    ws3.append(["Nordfjord dispatch position", "Position", "Inframarginal", "status", "Receives E[C_(1:5)]"])
    ws3.append(["Authoritative settlement run", "Run_auth", "D+14_FINAL", "run_type", "Active BIDDER_LOT"])
    _autofit_sheet(ws3)

    ws4 = wb.create_sheet("Overhaul_Schedule")
    ws4.append(["Parameter", "Symbol", "Value", "Unit", "Reference"])
    _style_header_row(ws4, 1, 5)
    ws4.append(["Discrete cavitation wear state grid", "X_grid", "0..19 (20 states)", "index", "Sec 2.3"])
    ws4.append(["Corporate monthly discount factor", "beta", 0.96, "per month", "Sec 2.3"])
    ws4.append(["Scheduled preventive overhaul downtime", "dt_oh", 0.76, "unit-month", "Sec 2.3"])
    ws4.append(["Forced outage base intercept (at x=0)", "f_0", 0.004, "fraction", "Sec 2.3"])
    ws4.append(["Forced outage wear slope (per wear state)", "f_1", 0.003, "fraction/state", "Sec 2.3"])
    ws4.append(["Historical outage penalty weight (350-mo fleet record)", "lambda_hist", 1.0, "multiplier", "1996-1998 commissioned fleet"])
    ws4.append(["Winter 2028/29 bilateral outage penalty weight", "lambda_W29", 5.4, "multiplier", "Applies to incremental wear x > 0"])
    ws4.append(["Overhaul wear reset timing", "Reset_timing", "Start-of-month (x_next = 0 + dx)", "convention", "Sec 2.3; resets before dx draw"])
    ws4.append(["Winter 2028/29 P(dx = 0)", "p_w29_0", 0.10, "probability", "Sec 2.3"])
    ws4.append(["Winter 2028/29 P(dx = 1)", "p_w29_1", 0.35, "probability", "Sec 2.3"])
    ws4.append(["Winter 2028/29 P(dx = 2)", "p_w29_2", 0.35, "probability", "Sec 2.3"])
    ws4.append(["Winter 2028/29 P(dx = 3)", "p_w29_3", 0.20, "probability", "Sec 2.3"])
    ws4.append(["Winter 2028/29 mean monthly wear increment", "E[dx_W29]", "=0*C10+1*C11+2*C12+3*C13", "states/month", "Live formula"])
    _autofit_sheet(ws4)

    out_path = target_dir / "nordfjord_winter2029_contract_schedule.xlsx"
    wb.save(out_path)
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Stine Solberg",
        last_by="Stine Solberg",
        created="2028-02-12T10:15:00Z",
        modified="2028-02-12T14:35:00Z",
        excel=True,
        company=ORG_NAME,
    )


def _write_distractors(target_dir: Path, seed: int) -> None:
    rng = np.random.default_rng(seed + 9101)

    # Distractor 1: vestland_salmon_bypass_flow_2027.csv (river bypass environmental monitoring)
    p1 = target_dir / "vestland_salmon_bypass_flow_2027.csv"
    d0 = dt.date(2027, 1, 1)
    stations = ("GLOPPEN_WEIR_N", "STRYN_BYPASS_E", "EID_OUTFLOW_W")
    with open(p1, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["obs_date", "monitoring_weir", "bypass_discharge_m3s", "river_deg_c", "dissolved_o2_mgl", "smolt_counter_count", "telemetry_qc"])
        for k in range(365):
            day = d0 + dt.timedelta(days=k)
            seas = math.sin(2.0 * math.pi * (k - 110) / 365.0)
            for st in stations:
                q_m3s = max(1.8, 12.4 + 6.5 * seas + float(rng.normal(0.0, 1.9)))
                wt = max(1.2, 7.2 + 5.8 * seas + float(rng.normal(0.0, 0.8)))
                do2 = max(7.5, 11.8 - 0.25 * wt + float(rng.normal(0.0, 0.3)))
                smolt = int(max(0, round((35.0 if 4 <= day.month <= 7 else 2.0) * rng.exponential(1.0))))
                w.writerow([day.isoformat(), st, f"{q_m3s:.3f}", f"{wt:.2f}", f"{do2:.2f}", smolt, "PASS"])

    # Distractor 2: sogn_snowpack_lidar_transects_2027.csv (catchment airborne LiDAR transects)
    p2 = target_dir / "sogn_snowpack_lidar_transects_2027.csv"
    corridors = ("JOSTEDAL_NORTH", "BREHEIMEN_WEST", "MYKLEBUST_RIDGE", "ALFOTBREEN_SOUTH")
    survey_dates = ("2027-02-15", "2027-03-20", "2027-04-22", "2027-05-18", "2027-11-28", "2027-12-19")
    with open(p2, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["survey_date", "transect_corridor", "elevation_band_m", "snow_depth_cm", "swe_mm", "crust_density_kgm3", "aircraft_pass_id"])
        for s_idx, sdate in enumerate(survey_dates):
            # Winter/spring ripening increases snow density from Feb (~300) to May (~430); fresh Nov/Dec snow resets lower (~260-290)
            base_dens = (305.0, 345.0, 390.0, 435.0, 265.0, 285.0)[s_idx]
            for corr in corridors:
                for elev in (900, 1100, 1300, 1500):
                    depth = max(15.0, (elev - 650.0) * 0.24 + (40.0 if s_idx in (1, 2) else 0.0) + float(rng.normal(0.0, 18.0)))
                    dens = max(210.0, min(490.0, base_dens + float(rng.normal(0.0, 14.0))))
                    swe = depth * dens / 100.0
                    w.writerow([sdate, corr, elev, f"{depth:.1f}", f"{swe:.1f}", f"{dens:.1f}", f"LN-NVE-{20270 + s_idx}"])

    # Distractor 3: vestland_grid_tariff_connection_fees_2028.xlsx (regional industrial grid tariff schedule)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Regional_Tariffs_2028"
    ws.append(["Voltage_Level_kV", "Customer_Band", "Fixed_Charge_NOK_Yr", "Capacity_Fee_NOK_kW_Yr", "Energy_Surcharge_Ore_kWh", "Effective_From"])
    _style_header_row(ws, 1, 6, fill_hex="243B53")
    rows_t = [
        ("132 kV Regional", "Industrial > 25 MW", 485000, 148.50, 1.42, "2028-01-01"),
        ("66 kV Regional", "Industrial 5-25 MW", 265000, 192.00, 1.85, "2028-01-01"),
        ("22 kV Distribution", "Commercial > 1 MW", 98000, 312.40, 3.10, "2028-01-01"),
        ("22 kV Distribution", "Commercial < 1 MW", 42000, 358.00, 3.65, "2028-01-01"),
        ("0.4 kV Low Voltage", "Municipal Auxiliaries", 14500, 445.00, 4.95, "2028-01-01"),
    ]
    for r in rows_t:
        ws.append(list(r))
    _autofit_sheet(ws)
    p3 = target_dir / "vestland_grid_tariff_connection_fees_2028.xlsx"
    wb.save(p3)
    postprocess.normalize_ooxml(
        str(p3),
        creator="Jon Larsen",
        last_by="Jon Larsen",
        created="2028-01-30T11:05:00Z",
        modified="2028-01-30T15:12:00Z",
        excel=True,
        company=GRID_ORG_NAME,
    )


# =============================================================================
# 3. ECB FX + FIVE OPERATIONAL STREAMS
# =============================================================================

def _write_ecb_fx_csv(target_dir: Path, seed: int) -> Dict[str, float]:
    rng = np.random.default_rng(seed + 101)
    dates = _calendar_dates_2025_2027()
    fx_map: Dict[str, float] = {}
    level = 11.48
    rows_out: List[List[Any]] = []
    for k, d in enumerate(dates):
        level = 0.985 * level + 0.015 * (11.55 + 0.22 * math.sin(2.0 * math.pi * k / 365.0)) + float(rng.normal(0.0, 0.032))
        rate = round(max(10.65, min(12.45, level)), 4)
        iso = d.isoformat()
        fx_map[iso] = rate
        rows_out.append([iso, f"{rate:.4f}", "ECB_REF_1415CET", "OFFICIAL"])
        if k % 58 == 7:
            rows_out.append([iso, f"{rate + 0.0412:.4f}", "ECB_PRELIM_INDICATIVE", "RETRACTED"])

    p = target_dir / "ecb_eur_nok_fx_reference_2025_2027.csv"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["rate_date", "eur_nok_mid", "fixing_source", "publication_status"])
        w.writerows(rows_out)
    return fx_map


def _write_scada_jsonl(target_dir: Path, world: dict, seed: int) -> None:
    rng = np.random.default_rng(seed + 202)
    s1 = world["s1"]
    op_dates = _operating_dates_1080()
    bays = ("BAY_U1", "BAY_U2", "BAY_U3")
    bay_shares = (0.352, 0.338, 0.310)
    cutover = dt.date(2026, 7, 1)

    cum_p = {"BAY_U1": 12400.0, "BAY_U2": 11850.0, "BAY_U3": 10920.0}
    cum_g = {"BAY_U1": 18200.0, "BAY_U2": 17650.0, "BAY_U3": 16100.0}
    cum_s = {"BAY_U1": 52000.0, "BAY_U2": 49500.0, "BAY_U3": 46800.0}
    st_cum_p, st_cum_g, st_cum_s = 35170.0, 51950.0, 148300.0

    envelopes: List[Dict[str, Any]] = []

    # Opening cumulative register anchors on 2024-12-31
    for bay in bays:
        envelopes.append({
            "envelope_id": f"ENV-20241231-{bay}-ANCHOR",
            "ingest_meta": {
                "protocol_rev": "NK-SCADA-2025",
                "settlement_epoch": 20241231,
                "revision_seq": 1,
                "lifecycle_state": "OPENING_ANCHOR",
                "clock_zone": "Europe/Oslo",
                "local_ts": "2024-12-31T23:00:00+01:00",
            },
            "hierarchy": {"facility_code": "NK_STOREVATN", "node_tier": "UNIT_BAY", "bay_id": bay},
            "telemetry": {
                "operating_date": "2024-12-31",
                "head_reading": {"value": 420.0, "unit": "m"},
                "is_idle_day": 0,
                "energy_block": {
                    "register_mode": "REGISTER_CUMULATIVE",
                    "cum_pump_mwh": round(cum_p[bay], 6),
                    "cum_gen_mwh": round(cum_g[bay], 6),
                    "cum_storage_mwh": round(cum_s[bay], 6),
                },
            },
        })

    for idx, d in enumerate(op_dates):
        d_iso = d.isoformat()
        d_compact = d.strftime("%Y%m%d")
        head_val = float(s1["head_m"][idx])
        ep_day = float(s1["E_pump"][idx])
        eg_day = float(s1["E_gen"][idx])
        ds_day = float(s1["delta_stor"][idx])
        idle_flag = 1 if bool(s1["is_idle"][idx]) else 0
        is_v2 = d >= cutover
        proto = "NK-SCADA-2026B" if is_v2 else "NK-SCADA-2025"

        # Compute realistic Oslo local timestamp (explicit +02:00 / +01:00 on October DST Sundays)
        utc_ref = dt.datetime(d.year, d.month, d.day, 1, 0, 0, tzinfo=UTC_TZ) if (d.month == 10 and d.weekday() == 6 and d.day >= 25) else dt.datetime(d.year, d.month, d.day, 22, 0, 0, tzinfo=UTC_TZ)
        local_ts = utc_ref.astimezone(OSLO_TZ).isoformat()

        # Partition exact daily totals across BAY_U1..U3 (sum = exact daily station value)
        w_jit = np.array(bay_shares) + rng.normal(0.0, 0.012, 3)
        w_jit = np.clip(w_jit, 0.25, 0.42)
        w_jit /= w_jit.sum()
        bay_p = [round(ep_day * w_jit[0], 6), round(ep_day * w_jit[1], 6)]
        bay_p.append(round(ep_day - bay_p[0] - bay_p[1], 6))
        bay_g = [round(eg_day * w_jit[0], 6), round(eg_day * w_jit[1], 6)]
        bay_g.append(round(eg_day - bay_g[0] - bay_g[1], 6))
        bay_s = [round(ds_day * w_jit[0], 6), round(ds_day * w_jit[1], 6)]
        bay_s.append(round(ds_day - bay_s[0] - bay_s[1], 6))

        for b_i, bay in enumerate(bays):
            dp, dg, ds = bay_p[b_i], bay_g[b_i], bay_s[b_i]
            if not is_v2:
                prev_p, prev_g, prev_s = cum_p[bay], cum_g[bay], cum_s[bay]
                cum_p[bay] = round(prev_p + dp, 6)
                cum_g[bay] = round(prev_g + dg, 6)
                cum_s[bay] = round(prev_s + ds, 6)
                eblk = {
                    "register_mode": "REGISTER_CUMULATIVE",
                    "cum_pump_mwh": cum_p[bay],
                    "cum_gen_mwh": cum_g[bay],
                    "cum_storage_mwh": cum_s[bay],
                }
            else:
                eblk = {
                    "register_mode": "INTERVAL_DELTA",
                    "unit": "kWh",
                    "pump_qty": round(dp * 1000.0, 3),
                    "gen_qty": round(dg * 1000.0, 3),
                    "storage_abs_qty": round(abs(ds) * 1000.0, 3),
                    "storage_flow_sign": "INFLOW" if ds >= 0.0 else "DRAWDOWN",
                }

            emit_amended = (rng.random() < 0.13)
            if emit_amended:
                # Stale rev 1 superseded by rev 2 AMENDED
                stale_eblk = dict(eblk)
                if not is_v2:
                    stale_eblk["cum_gen_mwh"] = round(cum_g[bay] + float(rng.normal(24.0, 6.0)), 6)
                else:
                    stale_eblk["gen_qty"] = round((dg + float(rng.normal(24.0, 6.0))) * 1000.0, 3)
                envelopes.append({
                    "envelope_id": f"ENV-{d_compact}-{bay}-R01",
                    "ingest_meta": {
                        "protocol_rev": proto,
                        "settlement_epoch": int(d_compact) * 10 + 1,
                        "revision_seq": 1,
                        "lifecycle_state": "ACTIVE",
                        "clock_zone": "Europe/Oslo",
                        "local_ts": local_ts,
                    },
                    "hierarchy": {"facility_code": "NK_STOREVATN", "node_tier": "UNIT_BAY", "bay_id": bay},
                    "telemetry": {
                        "operating_date": d_iso,
                        "head_reading": {"value": round(head_val, 6), "unit": "m"},
                        "is_idle_day": idle_flag,
                        "energy_block": stale_eblk,
                    },
                })
                envelopes.append({
                    "envelope_id": f"ENV-{d_compact}-{bay}-R02",
                    "ingest_meta": {
                        "protocol_rev": proto,
                        "settlement_epoch": int(d_compact) * 10 + 4,
                        "revision_seq": 2,
                        "lifecycle_state": "AMENDED",
                        "clock_zone": "Europe/Oslo",
                        "local_ts": local_ts,
                    },
                    "hierarchy": {"facility_code": "NK_STOREVATN", "node_tier": "UNIT_BAY", "bay_id": bay},
                    "telemetry": {
                        "operating_date": d_iso,
                        "head_reading": {"value": round(head_val, 6), "unit": "m"},
                        "is_idle_day": idle_flag,
                        "energy_block": eblk,
                    },
                })
            else:
                envelopes.append({
                    "envelope_id": f"ENV-{d_compact}-{bay}-R01",
                    "ingest_meta": {
                        "protocol_rev": proto,
                        "settlement_epoch": int(d_compact) * 10 + 1,
                        "revision_seq": 1,
                        "lifecycle_state": "ACTIVE",
                        "clock_zone": "Europe/Oslo",
                        "local_ts": local_ts,
                    },
                    "hierarchy": {"facility_code": "NK_STOREVATN", "node_tier": "UNIT_BAY", "bay_id": bay},
                    "telemetry": {
                        "operating_date": d_iso,
                        "head_reading": {"value": round(head_val, 6), "unit": "m"},
                        "is_idle_day": idle_flag,
                        "energy_block": eblk,
                    },
                })

            if rng.random() < 0.035:
                re_blk = dict(eblk)
                if not is_v2:
                    re_blk["cum_pump_mwh"] = round(cum_p[bay] + 12.5, 6)
                else:
                    re_blk["pump_qty"] = round((dp + 12.5) * 1000.0, 3)
                envelopes.append({
                    "envelope_id": f"ENV-{d_compact}-{bay}-RET",
                    "ingest_meta": {
                        "protocol_rev": proto,
                        "settlement_epoch": int(d_compact) * 10 + 9,
                        "revision_seq": 3,
                        "lifecycle_state": "RETRACTED",
                        "clock_zone": "Europe/Oslo",
                        "local_ts": local_ts,
                    },
                    "hierarchy": {"facility_code": "NK_STOREVATN", "node_tier": "UNIT_BAY", "bay_id": bay},
                    "telemetry": {
                        "operating_date": d_iso,
                        "head_reading": {"value": round(head_val, 6), "unit": "m"},
                        "is_idle_day": idle_flag,
                        "energy_block": re_blk,
                    },
                })

        # Parent STATION_COLLECTOR roll-up envelope (must be pruned so station energy is not doubled!)
        if not is_v2:
            p_prev, g_prev, s_prev = st_cum_p, st_cum_g, st_cum_s
            st_cum_p = round(p_prev + ep_day, 6)
            st_cum_g = round(g_prev + eg_day, 6)
            st_cum_s = round(s_prev + ds_day, 6)
            st_blk = {
                "register_mode": "REGISTER_CUMULATIVE",
                "prev_cum_pump_mwh": p_prev,
                "prev_cum_gen_mwh": g_prev,
                "prev_cum_storage_mwh": s_prev,
                "cum_pump_mwh": st_cum_p,
                "cum_gen_mwh": st_cum_g,
                "cum_storage_mwh": st_cum_s,
            }
        else:
            st_blk = {
                "register_mode": "INTERVAL_DELTA",
                "unit": "kWh",
                "pump_qty": round(ep_day * 1000.0, 3),
                "gen_qty": round(eg_day * 1000.0, 3),
                "storage_abs_qty": round(abs(ds_day) * 1000.0, 3),
                "storage_flow_sign": "INFLOW" if ds_day >= 0.0 else "DRAWDOWN",
            }
        envelopes.append({
            "envelope_id": f"ENV-{d_compact}-STATION-COL",
            "ingest_meta": {
                "protocol_rev": proto,
                "settlement_epoch": int(d_compact) * 10 + 2,
                "revision_seq": 1,
                "lifecycle_state": "ACTIVE",
                "clock_zone": "Europe/Oslo",
                "local_ts": local_ts,
            },
            "hierarchy": {"facility_code": "NK_STOREVATN", "node_tier": "STATION_COLLECTOR", "bay_id": "STATION_SUM"},
            "telemetry": {
                "operating_date": d_iso,
                "head_reading": {"value": round(head_val, 6), "unit": "m"},
                "is_idle_day": idle_flag,
                "energy_block": st_blk,
            },
        })

    # Shuffle deterministically (opening anchors interleaved too, proving row-order invariance)
    order = rng.permutation(len(envelopes))
    p = target_dir / "scada_tunnel_dispatch_envelopes_2025_2027.jsonl"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        for i in order:
            fh.write(json.dumps(envelopes[int(i)], separators=(",", ":")) + "\n")


def _split_nonneg_24h(daily_mean: float, rng: np.random.Generator) -> np.ndarray:
    """Distribute a non-negative daily mean across 24 hours with exact arithmetic mean == daily_mean."""
    if daily_mean <= 1e-12:
        return np.zeros(24, dtype=float)
    w = rng.uniform(0.35, 1.65, 24)
    w *= 24.0 / float(np.sum(w))
    return daily_mean * w


def _write_statnett_hourly_csv(target_dir: Path, world: dict, seed: int) -> None:
    rng = np.random.default_rng(seed + 303)
    s1 = world["s1"]
    op_dates = _operating_dates_1080()
    op_idx = {d.isoformat(): i for i, d in enumerate(op_dates)}
    all_dates = _calendar_dates_2025_2027()

    cols = [
        "obs_timestamp", "dst_fold", "power_unit", "record_state", "revision_seq", "batch_epoch",
        "area_load_mw", "wind_no5_mw", "hydro_reservoir_fill_pct", "precip_bergen_mm",
        "air_deg_c_bergen", "freq_hz", "no5_no1_flow_mw", "hvdc_nsl_derate_mw",
        "hvdc_skagerrak_derate_mw", "hvdc_norned_derate_mw", "spilled_mwh", "inertia_gws",
    ]
    rows: List[List[Any]] = []

    for day_k, d in enumerate(all_dates):
        d_iso = d.isoformat()
        s_i = op_idx.get(d_iso)
        if s_i is not None:
            z_nsl_24 = _split_nonneg_24h(float(s1["Z_hvdc"][s_i, 0]), rng)
            z_skag_24 = _split_nonneg_24h(float(s1["Z_hvdc"][s_i, 1]), rng)
            z_norn_24 = _split_nonneg_24h(float(s1["Z_hvdc"][s_i, 2]), rng)
            prec_24 = _split_nonneg_24h(float(s1["precip_bergen"][s_i]), rng)
            bf_day = float(s1["basin_fill"][s_i])
            bf_noise = rng.normal(0.0, 0.15, 24)
            bf_noise -= np.mean(bf_noise)
            bf_24 = np.clip(bf_day + bf_noise, 18.0, 96.0)
            bf_24 += bf_day - float(np.mean(bf_24))
        else:
            z_nsl_24 = np.zeros(24)
            z_skag_24 = np.zeros(24)
            z_norn_24 = np.zeros(24)
            prec_24 = _split_nonneg_24h(float(rng.uniform(1.0, 7.0)), rng)
            bf_24 = np.full(24, 68.5)

        seas_temp = 7.8 + 8.4 * math.sin(2.0 * math.pi * (day_k - 115) / 365.0)
        for hr in range(24):
            utc_dt = dt.datetime(d.year, d.month, d.day, hr, 0, 0, tzinfo=UTC_TZ)
            oslo_dt = utc_dt.astimezone(OSLO_TZ)
            fold_val = int(oslo_dt.fold)

            # Mix explicit Oslo ISO, UTC Z, and Norwegian DD.MM.YYYY HH:MM formats
            r_fmt = rng.random()
            if r_fmt < 0.55:
                ts_str = oslo_dt.isoformat()
            elif r_fmt < 0.85:
                ts_str = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            else:
                ts_str = oslo_dt.strftime("%d.%m.%Y %H:%M")

            load_mw = max(850.0, 2250.0 - 420.0 * math.sin(2.0 * math.pi * (day_k - 105) / 365.0) + 310.0 * math.sin(2.0 * math.pi * (hr - 6) / 24.0) + float(rng.normal(0.0, 85.0)))
            wind_mw = max(5.0, 290.0 + 140.0 * math.cos(2.0 * math.pi * day_k / 365.0) + float(rng.normal(0.0, 95.0)))
            flow_no1 = 420.0 + 180.0 * math.sin(2.0 * math.pi * hr / 24.0) + float(rng.normal(0.0, 90.0))
            temp_c = seas_temp + 2.4 * math.sin(2.0 * math.pi * (hr - 8) / 24.0) + float(rng.normal(0.0, 1.4))
            freq_hz = max(49.82, min(50.18, 50.0 + float(rng.normal(0.0, 0.032))))
            spill = max(0.0, float(rng.exponential(12.0))) if d.month in (5, 6, 7) else 0.0
            inertia = max(115.0, min(195.0, 148.0 + 0.01 * load_mw + float(rng.normal(0.0, 5.5))))

            use_kw = (rng.random() < 0.18)
            p_unit = "kW" if use_kw else "MW"
            scale = 1000.0 if use_kw else 1.0

            def _make_row(status: str, rseq: int, bep: int, pert: float = 0.0) -> List[Any]:
                return [
                    ts_str, fold_val, p_unit, status, rseq, bep,
                    f"{(load_mw + pert) * scale:.4f}",
                    f"{wind_mw * scale:.4f}",
                    f"{bf_24[hr]:.6f}",
                    f"{prec_24[hr]:.6f}",
                    f"{temp_c:.3f}",
                    f"{freq_hz:.4f}",
                    f"{flow_no1 * scale:.4f}",
                    f"{z_nsl_24[hr] * scale:.6f}",
                    f"{z_skag_24[hr] * scale:.6f}",
                    f"{z_norn_24[hr] * scale:.6f}",
                    f"{spill:.4f}",
                    f"{inertia:.3f}",
                ]

            b_ym = d.year * 100 + d.month
            if rng.random() < 0.056:
                rows.append(_make_row("ACTIVE", 1, b_ym * 10 + 1, pert=float(rng.normal(55.0, 20.0))))
                rows.append(_make_row("ACTIVE", 2, b_ym * 10 + 5, pert=0.0))
            else:
                rows.append(_make_row("ACTIVE", 1, b_ym * 10 + 1, pert=0.0))

            if rng.random() < 0.012:
                rows.append(_make_row("DIAG_HEARTBEAT", 1, b_ym * 10 + 9, pert=120.0))

    order = rng.permutation(len(rows))
    p = target_dir / "statnett_grid_dispatch_telemetry_2025_2027.csv"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for i in order:
            w.writerow(rows[int(i)])


def _write_nordpool_ledger_json(target_dir: Path, world: dict, fx_map: Dict[str, float], seed: int) -> None:
    rng = np.random.default_rng(seed + 404)
    auctions_map = world["s2"]["auctions"]
    winter_dates = _winter_contract_dates_450()
    peak_hours = (8, 9, 10, 11, 16, 17, 18, 19)

    # Pair 3,600 (N, row_idx) slots deterministically with 450 winter dates x 8 peak hours
    slots: List[Tuple[int, int]] = []
    for n_bid in core.S2_N_LIST:
        for i in range(core.S2_AUCTIONS_PER_N):
            slots.append((n_bid, i))
    perm = rng.permutation(len(slots))

    auction_days: List[Dict[str, Any]] = []
    slot_pos = 0
    for d in winter_dates:
        d_iso = d.isoformat()
        d_cmp = d.strftime("%Y%m%d")
        fx = fx_map[d_iso]
        for ph in peak_hours:
            n_bid, a_idx = slots[int(perm[slot_pos])]
            slot_pos += 1
            bids_nok = [float(x) for x in auctions_map[n_bid][a_idx]]
            auc_id = f"NO5-PAB-{d_cmp}-H{ph:02d}"

            use_eur = (rng.random() < 0.36)
            ccy = "EUR" if use_eur else "NOK"
            denom = fx if use_eur else 1.0

            lot_entries = [
                {"bidder_slot": f"LOT_{j + 1}", "price": round(b / denom, 6), "volume_mw": 40.0}
                for j, b in enumerate(bids_nok)
            ]
            agg_entries = [
                {"bidder_slot": "AGG_CLEARING_MIN", "price": round(min(bids_nok), 4), "volume_mw": 40.0 * n_bid},
                {"bidder_slot": "AGG_MEAN_SUBMITTED", "price": round(float(np.mean(bids_nok)), 4), "volume_mw": 40.0 * n_bid},
            ]

            runs: List[Dict[str, Any]] = []
            # ~40% of auctions carry an earlier D+1_PROVISIONAL run (superseded or retracted)
            if rng.random() < 0.40:
                prov_shift = float(rng.normal(28.0, 12.0))
                prov_lots = [
                    {"bidder_slot": f"LOT_{j + 1}", "price": round(max(60.0, b + prov_shift) / denom, 6), "volume_mw": 40.0}
                    for j, b in enumerate(bids_nok)
                ]
                runs.append({
                    "run_id": f"{auc_id}-D01",
                    "run_type": "D+1_PROVISIONAL",
                    "run_status": "RETRACTED" if rng.random() < 0.5 else "SUPERSEDED",
                    "published_utc": (d + dt.timedelta(days=1)).isoformat() + "T11:15:00Z",
                    "clearing_blocks": [
                        {"node_level": "AREA_AGGREGATE", "currency": "NOK", "bids": agg_entries},
                        {"node_level": "BIDDER_LOT", "currency": ccy, "bids": prov_lots},
                    ],
                })

            # Authoritative D+14_FINAL ACTIVE run
            runs.append({
                "run_id": f"{auc_id}-D14",
                "run_type": "D+14_FINAL",
                "run_status": "ACTIVE",
                "published_utc": (d + dt.timedelta(days=14)).isoformat() + "T11:30:00Z",
                "clearing_blocks": [
                    {"node_level": "AREA_AGGREGATE", "currency": "NOK", "bids": agg_entries},
                    {"node_level": "BIDDER_LOT", "currency": ccy, "bids": lot_entries},
                ],
            })

            auction_days.append({
                "delivery_date": d_iso,
                "delivery_hour_utc": ph,
                "auction_id": auc_id,
                "n_competing_declared": n_bid,
                "settlement_runs": runs,
            })

    payload = {
        "ledger_header": {
            "exchange": "Nord Pool AS",
            "bidding_zone": "NO5",
            "product_code": "NO5_WINTER_RESERVE_PAB",
            "settlement_authority": "D+14_FINAL",
            "extract_date": "2028-02-06",
        },
        "auction_days": auction_days,
    }
    p = target_dir / "nordpool_no5_settlement_ledger_2025_2027.json"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, separators=(",", ":"))
        fh.write("\n")


def _write_offpeak_prices_csv(target_dir: Path, world: dict, fx_map: Dict[str, float], seed: int) -> None:
    rng = np.random.default_rng(seed + 505)
    p_pump_hrs = world["s2"]["p_pump_hrs"]
    winter_set = {d.isoformat() for d in _winter_contract_dates_450()}
    peak_hours = frozenset({8, 9, 10, 11, 16, 17, 18, 19})
    all_dates = _calendar_dates_2025_2027()

    cols = ["delivery_ts", "dst_fold", "currency", "spot_price", "is_winter_offpeak", "settlement_status", "revision_seq"]
    rows: List[List[Any]] = []
    wp_idx = 0

    for day_k, d in enumerate(all_dates):
        d_iso = d.isoformat()
        fx = fx_map[d_iso]
        is_w_day = d_iso in winter_set
        for hr in range(24):
            utc_dt = dt.datetime(d.year, d.month, d.day, hr, 0, 0, tzinfo=UTC_TZ)
            oslo_dt = utc_dt.astimezone(OSLO_TZ)
            fold_val = int(oslo_dt.fold)
            ts_str = oslo_dt.isoformat() if rng.random() < 0.70 else utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

            if is_w_day and hr not in peak_hours:
                is_wop = 1
                px_nok = float(p_pump_hrs[wp_idx])
                wp_idx += 1
            else:
                is_wop = 0
                base_non = 285.0 if hr in peak_hours else 162.0
                px_nok = max(55.0, base_non + 40.0 * math.cos(2.0 * math.pi * day_k / 365.0) + float(rng.normal(0.0, 28.0)))

            use_eur = (rng.random() < 0.45)
            ccy = "EUR" if use_eur else "NOK"
            px_val = px_nok / fx if use_eur else px_nok

            if rng.random() < 0.052:
                rows.append([ts_str, fold_val, ccy, f"{px_val * 1.07:.6f}", is_wop, "FINAL", 1])
                rows.append([ts_str, fold_val, ccy, f"{px_val:.6f}", is_wop, "FINAL", 2])
            else:
                rows.append([ts_str, fold_val, ccy, f"{px_val:.6f}", is_wop, "FINAL", 1])

            if rng.random() < 0.012:
                rows.append([ts_str, fold_val, ccy, f"{max(12.0, px_val * 0.86):.6f}", is_wop, "RETRACTED_ESTIMATE", 1])

    assert wp_idx == len(p_pump_hrs), f"Expected {len(p_pump_hrs)} winter off-peak hours, mapped {wp_idx}"
    order = rng.permutation(len(rows))
    p = target_dir / "nordpool_no5_offpeak_pumping_prices_2025_2027.csv"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for i in order:
            w.writerow(rows[int(i)])


def _write_governor_and_sqlite(target_dir: Path, world: dict, seed: int) -> None:
    rng = np.random.default_rng(seed + 606)
    panel = world["s3"]["panel"]  # columns: [cls_idx, unit_idx, month_idx, x, d, x_next, forced_u]

    # 1. SQLite turbine_outage_historian_2025_2027.sqlite
    db_path = target_dir / "turbine_outage_historian_2025_2027.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE unit_registry (
            unit_id TEXT PRIMARY KEY,
            cascade_class TEXT NOT NULL,
            class_idx INTEGER NOT NULL,
            runner_serial TEXT NOT NULL,
            rated_head_m REAL NOT NULL,
            commissioned_year INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE monthly_condition_panel (
            unit_id TEXT NOT NULL,
            month_idx INTEGER NOT NULL,
            forced_unavail_frac REAL NOT NULL,
            ambient_cavern_c REAL NOT NULL,
            inspection_flag TEXT NOT NULL,
            PRIMARY KEY (unit_id, month_idx)
        )
    """)
    cur.execute("""
        CREATE TABLE cavern_inspection_notes (
            note_id INTEGER PRIMARY KEY,
            inspection_date TEXT NOT NULL,
            unit_id TEXT NOT NULL,
            inspector TEXT NOT NULL,
            remark TEXT NOT NULL
        )
    """)

    for c_idx, (c_name, pref, r_head) in enumerate([("LOW_HEAD", "NK_LH", 380.0), ("HIGH_HEAD", "NK_HH", 460.0)]):
        for u in range(12):
            uid = f"{pref}_{u + 1:02d}"
            cur.execute(
                "INSERT INTO unit_registry VALUES (?, ?, ?, ?, ?, ?)",
                (uid, c_name, c_idx, f"KV-FR-{c_idx + 1}{u + 1:02d}", r_head, 1996 + (u % 3)),
            )

    envelopes: List[Dict[str, Any]] = []
    # Track cascade summaries for CASCADE_GROUP parent envelopes
    cascade_buckets: Dict[Tuple[str, int], List[Tuple[int, int, int]]] = {}

    for row in panel:
        c_idx = int(row[0])
        u_idx = int(row[1])
        m_idx = int(row[2])
        x_val = int(row[3])
        d_val = int(row[4])
        xn_val = int(row[5])
        f_unavail = float(row[6])

        c_name = "LOW_HEAD" if c_idx == 0 else "HIGH_HEAD"
        uid = f"{'NK_LH' if c_idx == 0 else 'NK_HH'}_{u_idx + 1:02d}"
        amb_c = round(11.8 + 1.6 * math.sin(2.0 * math.pi * m_idx / 12.0) + float(rng.normal(0.0, 0.45)), 3)
        insp = "CAVITATION_SCAN" if (m_idx % 6 == 0) else "ROUTINE"
        cur.execute(
            "INSERT INTO monthly_condition_panel VALUES (?, ?, ?, ?, ?)",
            (uid, m_idx, round(f_unavail, 6), amb_c, insp),
        )
        cascade_buckets.setdefault((c_name, m_idx), []).append((x_val, d_val, xn_val))

        btemp = round(38.0 + 0.55 * x_val + float(rng.normal(0.0, 1.1)), 2)
        if rng.random() < 0.16:
            # Superseded revision 1 with perturbed wear/action, corrected by revision 2 AMENDED
            bad_x = min(19, max(0, x_val + (1 if x_val < 18 else -1)))
            envelopes.append({
                "event_uid": f"GOV-{uid}-M{m_idx:03d}-R1",
                "stream_header": {"record_tier": "TURBINE_NODE", "lifecycle_status": "ACTIVE", "revision_seq": 1, "epoch_seq": 5000 + m_idx},
                "asset_ref": {"unit_id": uid, "cascade_code": c_name, "month_idx": m_idx},
                "governor_payload": {"cavitation_wear_idx": bad_x, "overhaul_triggered": d_val, "post_interval_wear_idx": xn_val, "bearing_temp_c": btemp},
            })
            envelopes.append({
                "event_uid": f"GOV-{uid}-M{m_idx:03d}-R2",
                "stream_header": {"record_tier": "TURBINE_NODE", "lifecycle_status": "AMENDED", "revision_seq": 2, "epoch_seq": 5500 + m_idx},
                "asset_ref": {"unit_id": uid, "cascade_code": c_name, "month_idx": m_idx},
                "governor_payload": {"cavitation_wear_idx": x_val, "overhaul_triggered": d_val, "post_interval_wear_idx": xn_val, "bearing_temp_c": btemp},
            })
        else:
            envelopes.append({
                "event_uid": f"GOV-{uid}-M{m_idx:03d}-R1",
                "stream_header": {"record_tier": "TURBINE_NODE", "lifecycle_status": "ACTIVE", "revision_seq": 1, "epoch_seq": 5000 + m_idx},
                "asset_ref": {"unit_id": uid, "cascade_code": c_name, "month_idx": m_idx},
                "governor_payload": {"cavitation_wear_idx": x_val, "overhaul_triggered": d_val, "post_interval_wear_idx": xn_val, "bearing_temp_c": btemp},
            })

        if rng.random() < 0.045:
            envelopes.append({
                "event_uid": f"GOV-{uid}-M{m_idx:03d}-RET",
                "stream_header": {"record_tier": "TURBINE_NODE", "lifecycle_status": "RETRACTED", "revision_seq": 3, "epoch_seq": 6000 + m_idx},
                "asset_ref": {"unit_id": uid, "cascade_code": c_name, "month_idx": m_idx},
                "governor_payload": {"cavitation_wear_idx": x_val, "overhaul_triggered": 1 - d_val, "post_interval_wear_idx": xn_val, "bearing_temp_c": btemp},
            })

    # Parent CASCADE_GROUP summary envelopes (700 rows = 2 cascades x 350 months)
    for (c_name, m_idx), vals in sorted(cascade_buckets.items()):
        avg_x = int(round(float(np.mean([v[0] for v in vals]))))
        any_d = 1 if any(v[1] == 1 for v in vals) else 0
        avg_xn = int(round(float(np.mean([v[2] for v in vals]))))
        envelopes.append({
            "event_uid": f"GOV-{c_name}-GRP-M{m_idx:03d}",
            "stream_header": {"record_tier": "CASCADE_GROUP", "lifecycle_status": "ACTIVE", "revision_seq": 1, "epoch_seq": 5100 + m_idx},
            "asset_ref": {"unit_id": f"GRP_{c_name}", "cascade_code": c_name, "month_idx": m_idx},
            "governor_payload": {"cavitation_wear_idx": avg_x, "overhaul_triggered": any_d, "post_interval_wear_idx": avg_xn, "bearing_temp_c": 41.5, "fallback_forced_frac": 0.018},
        })

    # Routine cavern inspection notes (varied spacing, unit selection, and operational remarks)
    inspectors = ("Line Lunde", "Martine Sandvik", "Thea Jakobsen", "Tone Myhre")
    remarks = (
        "Guide vane clearance checked within tolerance; shaft seal leakage nominal.",
        "Runner blade trailing edge inspected via borescope; minor pitting logged for next outage.",
        "Thrust bearing oil cooling heat exchanger flushed and pressure-tested.",
        "Stator winding insulation resistance within NVE periodic verification limits.",
        "Draft tube inspection hatch re-torqued following scheduled walkdown.",
        "Governor hydraulic actuator accumulators topped up to 62 bar nitrogen pre-charge.",
        "Spiral case manhole gaskets inspected dry; piezometer lines bled clear.",
        "Upper labyrinth seal gap verified on feeler gauge; within overhaul specification.",
        "Generator air cooler differential temperature checked under peak load run.",
        "Spherical main inlet valve bypass seal tested; zero weepage at 42 bar.",
        "Shaft runout dial indicator verified at guide bearing; vibration baseline normal.",
        "Excitation brush gear dusted and spring tension checked across slip rings.",
    )
    all_uids = [f"NK_LH_{k:02d}" for k in range(1, 13)] + [f"NK_HH_{k:02d}" for k in range(1, 13)]
    cur_date = dt.date(2025, 1, 11)
    for n_i in range(1, 145):
        cur_date = cur_date + dt.timedelta(days=int(rng.integers(5, 10)))
        if cur_date > dt.date(2027, 12, 20):
            cur_date = dt.date(2027, 12, 20)
        uid = all_uids[int(rng.integers(0, len(all_uids)))]
        insp_name = inspectors[int(rng.integers(0, len(inspectors)))]
        rem_txt = remarks[int(rng.integers(0, len(remarks)))]
        cur.execute(
            "INSERT INTO cavern_inspection_notes VALUES (?, ?, ?, ?, ?)",
            (n_i, cur_date.isoformat(), uid, insp_name, rem_txt),
        )

    conn.commit()
    conn.close()

    order = rng.permutation(len(envelopes))
    p = target_dir / "governor_event_streams_2025_2027.jsonl"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        for i in order:
            fh.write(json.dumps(envelopes[int(i)], separators=(",", ":")) + "\n")


# =============================================================================
# 4. METADATA.JSON AND PACK ORCHESTRATOR
# =============================================================================

def _write_metadata_json(out_root: Path, target_dir: Path) -> None:
    files_meta = [
        {"name": "term_sheet_nk_psh_2029.pdf", "category": "governing_document", "source": "Nordfjord Kraftsamband AS Commercial Risk Desk", "pull_date": "2028-02-14", "license": "Internal Commercial Record"},
        {"name": "nordfjord_legacy_scada_etl.py", "category": "operational_pipeline", "source": "Nordfjord Kraftsamband AS Operations Data Engineering", "pull_date": "2028-02-10", "license": "Internal Engineering Script"},
        {"name": "scada_tunnel_dispatch_envelopes_2025_2027.jsonl", "category": "telemetry_archive", "source": "Storevatn SCADA Historian (NK_STOREVATN)", "pull_date": "2028-02-04", "license": "Internal Operational Archive"},
        {"name": "statnett_grid_dispatch_telemetry_2025_2027.csv", "category": "grid_telemetry", "source": "Statnett SF NO5 Grid Operations Export", "pull_date": "2028-02-05", "license": "Open Grid Data (NLOD 2.0)"},
        {"name": "nordpool_no5_settlement_ledger_2025_2027.json", "category": "market_settlement", "source": "Nord Pool AS NO5 Reserve Tender Settlement Extract", "pull_date": "2028-02-06", "license": "Market Participant Licensed Data"},
        {"name": "nordpool_no5_offpeak_pumping_prices_2025_2027.csv", "category": "market_settlement", "source": "Nord Pool AS NO5 Hourly Day-Ahead Settlement Extract", "pull_date": "2028-02-07", "license": "Market Participant Licensed Data"},
        {"name": "ecb_eur_nok_fx_reference_2025_2027.csv", "category": "fx_reference", "source": "European Central Bank Daily EUR/NOK Reference Rates", "pull_date": "2028-02-03", "license": "Public Reference Data (ECB)"},
        {"name": "governor_event_streams_2025_2027.jsonl", "category": "telemetry_archive", "source": "Storevatn Governor & Cavitation Monitoring Bus", "pull_date": "2028-02-08", "license": "Internal Operational Archive"},
        {"name": "turbine_outage_historian_2025_2027.sqlite", "category": "asset_historian", "source": "Nordfjord Kraftsamband AS Cavern Asset Historian", "pull_date": "2028-02-09", "license": "Internal Operational Archive"},
        {"name": "nordfjord_winter2029_contract_schedule.xlsx", "category": "contract_schedule", "source": "Nordfjord Kraftsamband AS Commercial Structuring", "pull_date": "2028-02-12", "license": "Internal Commercial Record"},
        {"name": "vestland_salmon_bypass_flow_2027.csv", "category": "environmental_monitoring", "source": "Vestland River Environmental Telemetry", "pull_date": "2028-01-22", "license": "Public Environmental Data (NLOD 2.0)"},
        {"name": "sogn_snowpack_lidar_transects_2027.csv", "category": "hydrology_survey", "source": "Sogn Catchment Seasonal Airborne Survey", "pull_date": "2028-01-26", "license": "Public Survey Data (NLOD 2.0)"},
        {"name": "vestland_grid_tariff_connection_fees_2028.xlsx", "category": "regional_tariffs", "source": "Vestland Nett AS Published Connection Tariffs", "pull_date": "2028-01-30", "license": "Public Regulated Tariff Schedule"},
    ]
    for entry in files_meta:
        fp = target_dir / entry["name"]
        entry["bytes"] = fp.stat().st_size

    meta = {
        "task_id": "ag_task14",
        "version": "v5",
        "entity": ORG_NAME,
        "bidding_zone": "NO5",
        "currency": "NOK",
        "timezone": "Europe/Oslo",
        "as_of": "2028-02-18",
        "seed": core.SEED,
        "distractor_files": [
            "vestland_salmon_bypass_flow_2027.csv",
            "sogn_snowpack_lidar_transects_2027.csv",
            "vestland_grid_tariff_connection_fees_2028.xlsx",
        ],
        "stated_inputs": [
            "420.0", "420", "250.0", "250", "5", "0.96", "0.76",
            "0.004", "0.003", "5.4", "1.65", "0.10", "0.35", "0.20",
            "1.00", "1.15", "1.35", "1.66", "1.30", "1.58",
            "200", "320", "24", "12", "20",
            "26,280", "26280", "1,080", "1080", "14,400", "14400",
            "8,400", "8400", "7,200", "7200", "3,600", "3600", "1,095", "1095",
        ],
        "field_terms": [
            "COMMIT_FULL", "COMMIT_REDUCED", "DECLINE_MERCHANT",
            "ACR_2029", "G1_Energy_Spread_Cov", "G2_Firm_Capture_Yield",
            "NK_STOREVATN", "NO5", "Pay-As-Bid", "Uniform Marginal Clearing",
            "LOW_HEAD", "HIGH_HEAD", "D+14_FINAL", "UNIT_BAY", "BIDDER_LOT", "TURBINE_NODE",
        ],
        "files": files_meta,
    }
    with open(out_root / "metadata.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")


def build_pack(seed: int = core.SEED, out_root: str | None = None) -> Path:
    root = Path(out_root) if out_root else Path(TASK_DIR)
    target_dir = root / "target"
    if target_dir.exists():
        for child in target_dir.iterdir():
            if child.is_file():
                child.unlink()
    target_dir.mkdir(parents=True, exist_ok=True)

    world = core.simulate_world(seed)

    # Emit 13 files in target/
    _write_term_sheet_pdf(target_dir)
    n_etl_lines = etl_template.write_etl_script(str(target_dir / "nordfjord_legacy_scada_etl.py"))
    fx_map = _write_ecb_fx_csv(target_dir, seed)
    _write_scada_jsonl(target_dir, world, seed)
    _write_statnett_hourly_csv(target_dir, world, seed)
    _write_nordpool_ledger_json(target_dir, world, fx_map, seed)
    _write_offpeak_prices_csv(target_dir, world, fx_map, seed)
    _write_governor_and_sqlite(target_dir, world, seed)
    _write_contract_schedule_xlsx(target_dir)
    _write_distractors(target_dir, seed)

    # Set distinct, strictly pre-as-of file timestamps and zip deterministically in Europe/Oslo clock
    postprocess.own_mtimes(str(target_dir), FILE_STAMPS)
    postprocess.zip_folder(str(target_dir), str(root / "target.zip"), zone="Europe/Oslo")
    _write_metadata_json(root, target_dir)

    print(f"  Pack built: 13 files in {target_dir} (ETL={n_etl_lines} lines)")
    return target_dir


if __name__ == "__main__":
    build_pack()
