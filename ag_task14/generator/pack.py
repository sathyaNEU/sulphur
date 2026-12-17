#!/usr/bin/env python3
"""Input pack generator for ag_task14 v11 (Mittelland Netzwerke AG, Switzerland).

Builds 14 multi-format operational files under target/ across 7 categories
(csv, jsonl, pdf, py, sqlite, tsv, xlsx) directly from core.py's frozen DGP arrays,
scrubbed through officepdf.build and postprocess.normalize_ooxml / own_mtimes for
100% container hygiene and byte-identical rebuilds.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import pathlib
import sqlite3
import sys
from typing import Any, Dict, List, Tuple

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

HERE = pathlib.Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO_DIR = TASK_DIR.parent
WRITERS_DIR = REPO_DIR / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(WRITERS_DIR))

import core  # noqa: E402
import etl_legacy  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402


ORG_NAME = "Mittelland Netzwerke AG"
AS_OF_DATE = "2028-04-10"
UTC = dt.timezone.utc

# Authentic Aargau (AG), Solothurn (SO), and Lucerne (LU) distribution substations
# (60 stations, unsorted, 3 distinct cantonal ID formats, irregular non-constant numeric suffixes)
SWISS_TOWNS = [
    ("Aarau Nord", "AG", "AAR-CORR-01"),
    ("Olten Sued", "SO", "OLT-CORR-02"),
    ("Sursee West", "LU", "LUZ-CORR-04"),
    ("Baden Ost", "AG", "LIM-CORR-03"),
    ("Wettingen", "AG", "LIM-CORR-03"),
    ("Grenchen", "SO", "SOL-CORR-05"),
    ("Emmenbruecke", "LU", "LUZ-CORR-04"),
    ("Brugg", "AG", "AAR-CORR-01"),
    ("Solothurn", "SO", "SOL-CORR-05"),
    ("Kriens", "LU", "LUZ-CORR-04"),
    ("Lenzburg", "AG", "AAR-CORR-01"),
    ("Zofingen", "AG", "OLT-CORR-02"),
    ("Horw", "LU", "LUZ-CORR-04"),
    ("Oensingen", "SO", "SOL-CORR-05"),
    ("Wohlen", "AG", "FRE-CORR-06"),
    ("Rheinfelden", "AG", "LIM-CORR-03"),
    ("Balsthal", "SO", "SOL-CORR-05"),
    ("Willisau", "LU", "LUZ-CORR-04"),
    ("Hochdorf", "LU", "FRE-CORR-06"),
    ("Dornach", "SO", "OLT-CORR-02"),
    ("Bremgarten", "AG", "FRE-CORR-06"),
    ("Sempach", "LU", "LUZ-CORR-04"),
    ("Suhr", "AG", "AAR-CORR-01"),
    ("Derendingen", "SO", "SOL-CORR-05"),
    ("Ebikon", "LU", "LUZ-CORR-04"),
    ("Spreitenbach", "AG", "LIM-CORR-03"),
    ("Biberist", "SO", "SOL-CORR-05"),
    ("Rothrist", "AG", "OLT-CORR-02"),
    ("Rothenburg", "LU", "LUZ-CORR-04"),
    ("Frick", "AG", "LIM-CORR-03"),
    ("Muri", "AG", "FRE-CORR-06"),
    ("Zuchwil", "SO", "SOL-CORR-05"),
    ("Meggen", "LU", "LUZ-CORR-04"),
    ("Oftringen", "AG", "OLT-CORR-02"),
    ("Reinach", "AG", "FRE-CORR-06"),
    ("Trimbach", "SO", "OLT-CORR-02"),
    ("Ruswil", "LU", "LUZ-CORR-04"),
    ("Windisch", "AG", "AAR-CORR-01"),
    ("Schoenenwerd", "SO", "OLT-CORR-02"),
    ("Wolhusen", "LU", "LUZ-CORR-04"),
    ("Moehlin", "AG", "LIM-CORR-03"),
    ("Subingen", "SO", "SOL-CORR-05"),
    ("Buchrain", "LU", "LUZ-CORR-04"),
    ("Buchs", "AG", "AAR-CORR-01"),
    ("Hergiswil", "LU", "LUZ-CORR-04"),
    ("Laufenburg", "AG", "LIM-CORR-03"),
    ("Haerkingen", "SO", "OLT-CORR-02"),
    ("Malters", "LU", "LUZ-CORR-04"),
    ("Sins", "AG", "FRE-CORR-06"),
    ("Niedergoesgen", "SO", "OLT-CORR-02"),
    ("Eschenbach", "LU", "FRE-CORR-06"),
    ("Seon", "AG", "AAR-CORR-01"),
    ("Egerkingen", "SO", "OLT-CORR-02"),
    ("Dagmersellen", "LU", "OLT-CORR-02"),
    ("Klingnau", "AG", "LIM-CORR-03"),
    ("Bellach", "SO", "SOL-CORR-05"),
    ("Reiden", "LU", "OLT-CORR-02"),
    ("Aarburg", "AG", "OLT-CORR-02"),
    ("Breitenbach", "SO", "SOL-CORR-05"),
    ("Entlebuch", "LU", "LUZ-CORR-04"),
]
assert len(SWISS_TOWNS) == core.N_SUBS


def _make_substation_catalog(rng_meta: np.random.Generator) -> List[Dict[str, Any]]:
    """Build 60 realistic Swiss substation definitions with irregular IDs and CT ratios."""
    ct_choices = [120.0, 160.0, 200.0, 240.0, 250.0, 300.0, 400.0, 500.0]
    cutover_months = [5, 6, 7, 7, 7, 8]  # May-Aug 2027 RTU firmware rollout wave
    name_templates = [
        "{town} 50/16kV",
        "UW {town}",
        "Unterwerk {town} Dist",
        "Station {town} MV",
    ]
    used_nums = set()
    catalog: List[Dict[str, Any]] = []
    num_cursor = 107
    # Randomized prefix shapes (never modulo-3 round-robin)
    shapes = rng_meta.permutation(np.repeat([0, 1, 2], core.N_SUBS // 3))
    for idx, (town, canton, group) in enumerate(SWISS_TOWNS):
        step = int(rng_meta.integers(3, 19))
        num_cursor += step
        while num_cursor in used_nums:
            num_cursor += 3
        used_nums.add(num_cursor)
        shape_i = int(shapes[idx])
        if shape_i == 0:
            sid = f"UW-{canton}-{num_cursor}"
        elif shape_i == 1:
            sid = f"STN_{canton}_{num_cursor + 300}"
        else:
            sid = f"ML-{canton}{num_cursor + 600}"
        sname = name_templates[int(rng_meta.integers(0, len(name_templates)))].format(town=town)
        ct_ratio = float(ct_choices[int(rng_meta.integers(0, len(ct_choices)))])
        comm_yr = int(rng_meta.integers(1979, 2024))
        cmon = int(cutover_months[int(rng_meta.integers(0, len(cutover_months)))])
        cut_hr = int(rng_meta.integers(1, 5))
        cut_mn = int(rng_meta.choice([0, 15, 30, 45]))
        cutover_utc = f"2027-{cmon:02d}-01T{cut_hr:02d}:{cut_mn:02d}:00Z"
        catalog.append({
            "sort_index": idx,
            "substation_id": sid,
            "station_name": sname,
            "canton": canton,
            "feeder_group": group,
            "ct_ratio": ct_ratio,
            "commissioned_year": comm_yr,
            "cutover_month": cmon,
            "cutover_utc": cutover_utc,
        })
    return catalog


def _make_commercial_accounts(rng_meta: np.random.Generator) -> List[Dict[str, Any]]:
    """Generate 4,000 commercial account IDs across 3 billing-system formats with irregular gaps."""
    cantons = ["AG", "SO", "LU"]
    canton_p = [0.46, 0.26, 0.28]
    meter_classes = ["M-MV20", "M-LV400", "M-IND-B", "M-COM-P"]
    tariff_groups = ["LEISTUNG-C1", "LEISTUNG-C2", "GEWERBE-MV"]
    accts: List[Dict[str, Any]] = []
    cur_a, cur_b, cur_c = 10412, 201904, 500311
    for i in range(core.N_SITES):
        fmt = int(rng_meta.integers(0, 3))
        if fmt == 0:
            cur_a += int(rng_meta.integers(2, 13))
            aid = f"K-{cur_a}"
        elif fmt == 1:
            cur_b += int(rng_meta.integers(3, 17))
            yr_tag = 2018 + (i % 8)
            aid = f"GV-{yr_tag}-{cur_b % 100000:05d}"
        else:
            cur_c += int(rng_meta.integers(2, 15))
            aid = f"CHML-{cur_c}"
        canton = str(rng_meta.choice(cantons, p=canton_p))
        mclass = str(meter_classes[int(rng_meta.integers(0, len(meter_classes)))])
        tgrp = str(tariff_groups[int(rng_meta.integers(0, len(tariff_groups)))])
        accts.append({
            "site_index": i,
            "account_id": aid,
            "canton": canton,
            "meter_class": mclass,
            "tariff_group": tgrp,
        })
    return accts


def _style_xlsx_sheet(ws, header_fill_hex: str = "1F4E78") -> None:
    """Apply clean corporate Excel styling and auto-fit widths."""
    header_fill = PatternFill(start_color=header_fill_hex, end_color=header_fill_hex, fill_type="solid")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111111")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
            cell.border = border

    for col in ws.columns:
        max_len = 10
        col_letter = col[0].column_letter
        for cell in col:
            val_s = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, min(42, len(val_s) + 3))
        ws.column_dimensions[col_letter].width = max_len


def _write_governing_pdf(target_dir: pathlib.Path) -> pathlib.Path:
    """Write Standard MN-REL-2028 via LibreOffice Writer (officepdf.build): pure WHAT, zero HOW."""
    pdf_path = target_dir / "standard_mn_rel_2028.pdf"
    title_st = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.0, leading=16, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    sub_st = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.6, leading=11, spaceAfter=8, textColor=colors.HexColor("#444444"))
    h1_st = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.0, leading=13, spaceBefore=7, spaceAfter=3, textColor=colors.HexColor("#1B365D"))
    body_st = ParagraphStyle("Body", fontName="Helvetica", fontSize=8.8, leading=11.5, spaceAfter=4, alignment=TA_LEFT)
    tbl_hdr = ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=8.0, leading=10, textColor=colors.white)
    tbl_cell = ParagraphStyle("TC", fontName="Helvetica", fontSize=8.0, leading=10)

    story: List[Any] = [
        Paragraph("MITTELLAND NETZWERKE AG - STANDARD MN-REL-2028", title_st),
        Paragraph(
            "<b>FY2028/29 Grid Reliability Penalty Bridge and Remediation Posture Governance</b><br/>"
            "Issued by: Yasmine Brun, Director of Grid Operations and Network Reliability (Aarau, Switzerland) | "
            "Effective: 2028-04-08 | As-Of Valuation Date: 2028-04-10 | Currency: CHF | Clock: UTC / Europe/Zurich",
            sub_st,
        ),
        Paragraph("1. Territory Scope and Telemetry Conformation Rules", h1_st),
        Paragraph(
            "<b>1.1 Scope and Exclusions.</b> This standard governs the FY2028/29 reliability penalty bridge "
            "(1 July 2028 through 30 June 2029) strictly for Mittelland Netzwerke AG's cantonal electricity "
            "distribution network across Aargau (AG), Solothurn (SO), and Lucerne (LU), calibrated from closed "
            "Calendar-2027 operational feeds (1 January 2027 through 31 December 2027 UTC, 365 days, 8,760 hours). "
            "High-voltage cross-border transmission schedules, out-of-territory hydro storage records, and "
            "non-electric municipal thermal network feeds lie outside cantonal electricity distribution scope "
            "and are excluded from all certified figures.",
            body_st,
        ),
        Paragraph(
            "<b>1.2 Telemetry Conformation Precedence.</b> Operational feeds must be conformed using the Aarau "
            "production ETL schema rules before estimation: (a) substation hourly busbar frames under legacy "
            "firmware v1.4 (strictly prior to each substation's cutover timestamp in the SQLite asset historian) "
            "report secondary-side kW and must be multiplied by the station's CT ratio and divided by 1,000 to "
            "obtain primary MW; firmware v2.1 frames report primary MW directly and take sole precedence from the "
            "cutover timestamp onward; (b) commercial peak-demand billing rows are semicolon-delimited with mixed "
            "comma/dot decimals and kW/MW units, and only rows whose billing month lies inside the contract "
            "version's active window [effective_from, superseded_at) in the SQLite historian are retained (48,000 "
            "active site-months); (c) rural feeder 15-minute SCADA active-fault snapshots normalize mixed Unix-ms "
            "and ISO-UTC timestamps to canonical interval-end UTC ticks (35,040 ticks), drop RTU reboot sentinels "
            "(-999), collapse sub-interval keep-alive heartbeats, and align hourly weather strictly on UTC hour "
            "indices without local CEST wall-clock shifts. All intermediate arithmetic retains full double precision.",
            body_st,
        ),
        Paragraph("2. Subsystem Penalty Definitions (FY2028/29 Valuation Basis)", h1_st),
        Paragraph(
            "<b>2.1 Subsystem 1: Behind-the-Meter Heat-Pump Thermal Overload (HEAT_PUMP_OVERLOAD).</b> Each "
            "conformed substation busbar load cell across the 60 cantonal substations, 24 calendar day-types "
            "(12 months by weekday and weekend), and 24 hours reflects the additive physical superposition of "
            "three cantonal behind-the-meter end-use classes: winter-peaking residential heat pumps, weekday-midday "
            "commercial HVAC, and overnight EV charging. Each end-use class shares a cantonal day-type seasonality "
            "profile and diurnal load shape scaled by each substation's installed class base. For FY2028/29, each "
            "substation's heat-pump base scales by its filed fy2028_hp_growth_factor in the Asset and Tariff Plan "
            "workbook, commercial HVAC scales by 1.05, and night EV scales by 1.12. The annual FY2028/29 thermal "
            "overload penalty C_HP (CHF M/yr) prices positive hourly exceedance max(0, Y_2028(s, d, h) - K_s) "
            "above each substation's rated capacity K_s at CHF 100.00/MWh, weighted by exact Calendar-2027 day counts "
            "per day-type (summing to 365 days) and summed across all 60 substations and 24 hours. Certify both "
            "Calendar-2027 aggregate behind-the-meter Heat-Pump energy E_HP_2027 (GWh/yr) and C_HP (CHF M/yr).",
            body_st,
        ),
        Paragraph(
            "<b>2.2 Subsystem 2: Commercial 500 kW Capacity-Tier Unabated Gap (TARIFF_NOTCH_CAPACITY_GAP).</b> "
            "Commercial customers face a 500.0 kW monthly peak capacity threshold: demand z <= 500.0 kW pays "
            "T_0 = CHF 14.00/kW-mo, while any peak strictly above 500.0 kW triggers an additional fixed monthly "
            "MV-bay step-up fee Delta_F = CHF 2,000.00/mo (benchmark marginal capacity value P_val = CHF 42.00/kW-mo; "
            "net capacity margin m = P_val - T_0 = CHF 28.00/kW-mo). Under Calendar-2027 manual operations, a "
            "non-zero share of commercial sites remained non-responsive to the 500.0 kW capacity-tier step. Under "
            "Mittelland's FY2028/29 automated BEMS rollout, residual non-responsive manual inertia falls to "
            "A_2028 = 0.10, while the remaining 90% adjust automatically according to the underlying structural "
            "peak-demand elasticity e_struct implied by the 2027 commercial billing distribution. The annual "
            "FY2028/29 capacity-gap penalty C_TN (CHF M/yr) prices unabated monthly peak demand above 500.0 kW "
            "across the 48,000 site-months at CHF 9.40/kW-mo: zero for responsive sites whose counterfactual peak "
            "lies within the automated curtailment range above 500.0 kW, and (z - 500.0) for responsive sites above "
            "that range and for the 10% non-responsive share. Certify both e_struct (and 2027 manual inertia share) "
            "and C_TN (CHF M/yr).",
            body_st,
        ),
        Paragraph(
            "<b>2.3 Subsystem 3: Rural Feeder Statutory Outage Exceedance (OUTAGE_EXCEEDANCE_PENALTY).</b> Under "
            "ElCom statutory reliability compensation, Mittelland pays CHF 385.00 per feeder-hour of individual "
            "rural feeder outage duration strictly exceeding TAU = 3.0 hours, i.e., max(0, S - 3.0), scaled by "
            "FY2028/29 rural network exposure growth of 1.10 across the 8,760-hour year: "
            "C_FO = 385.00 x 1.10 x 8,760 x lambda_bar x E[max(0, S - 3.0)] / 10^6 (CHF M/yr), where lambda_bar is "
            "the annual mean fault arrival rate per hour from the 365 daily intake records. Because the legacy ADMS "
            "retains only 15-minute interval-end concurrent open-fault counts, hourly regional wind and storm "
            "precipitation weather, and daily intake counts (no per-fault restoration logs), certify E[max(0, S - 3.0)] "
            "(hours per fault) and C_FO (CHF M/yr) accounting for both the individual fault duration distribution and "
            "time-varying weather-driven storm arrivals.",
            body_st,
        ),
        Paragraph("3. Common Remediation Posture Bands, Ranking Rule, and Reporting Package", h1_st),
        Paragraph(
            "<b>3.1 Posture Classification and Priority Ranking.</b> Each subsystem's FY2028/29 annual penalty is "
            "classified independently using inclusive lower bounds (CHF M/yr). Top Phase-1 capital priority (#1) "
            "goes to the subsystem with the highest annual CHF M/yr penalty; exact ties break alphabetically by "
            "driver code.",
            body_st,
        ),
    ]

    band_data = [
        [Paragraph("Posture Band", tbl_hdr), Paragraph("Annual Penalty Interval (CHF M/yr)", tbl_hdr), Paragraph("Capital Governance Action", tbl_hdr)],
        [Paragraph("NEGLIGIBLE", tbl_cell), Paragraph("< 10.0", tbl_cell), Paragraph("Routine operational monitoring; no capital allocation", tbl_cell)],
        [Paragraph("MONITOR", tbl_cell), Paragraph("10.0 <= Penalty < 18.0", tbl_cell), Paragraph("Quarterly engineering watch list; engineering study only", tbl_cell)],
        [Paragraph("PHASE_2_TARGETED", tbl_cell), Paragraph("18.0 <= Penalty < 30.0", tbl_cell), Paragraph("Targeted Phase-2 remediation tranche (FY2029/30)", tbl_cell)],
        [Paragraph("PHASE_1_CRITICAL", tbl_cell), Paragraph("30.0 <= Penalty < 46.0", tbl_cell), Paragraph("Immediate Phase-1 critical capital priority (FY2028/29)", tbl_cell)],
        [Paragraph("EMERGENCY_WAIVER", tbl_cell), Paragraph(">= 46.0", tbl_cell), Paragraph("Statutory ElCom emergency filing and board waiver", tbl_cell)],
    ]
    tbl = Table(band_data, colWidths=[115, 145, 230])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7FA")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>3.2 Required Deliverables.</b> Engineering upgrades the Aarau conformation pipeline "
        "(mittelland_grid_conformation_etl.py) so it recomputes the certified FY2028/29 reliability bridge from "
        "raw operational feeds. Finance loads a clean ranked bridge CSV into the annual capital plan, and network "
        "auditors receive a formula-linked Excel audit workbook opening on the ranked bridge summary and tracing "
        "each subsystem's structural basis and conformed lineage.",
        body_st,
    ))

    officepdf.build(
        str(pdf_path),
        story=story,
        title="Standard MN-REL-2028: FY2028/29 Grid Reliability Penalty Bridge Governance",
        author="Yasmine Brun",
        subject="Mittelland Netzwerke AG FY2028/29 Reliability Penalty Governance",
        footer="Mittelland Netzwerke AG | Standard MN-REL-2028 | Effective 2028-04-08",
        created=dt.datetime(2028, 4, 7, 14, 18, 22, tzinfo=UTC),
        modified=dt.datetime(2028, 4, 8, 9, 41, 15, tzinfo=UTC),
        margin_mm=16,
        top_mm=14,
        bottom_mm=14,
        producer="LibreOffice 24.8",
        header="MITTELLAND NETZWERKE AG | STANDARD MN-REL-2028",
        page_of=True,
        body_pt=8.8,
    )
    return pdf_path


def _write_asset_tariff_plan_xlsx(
    target_dir: pathlib.Path,
    catalog: List[Dict[str, Any]],
    s1: Dict[str, Any],
) -> pathlib.Path:
    """Write mittelland_fy2028_asset_tariff_plan.xlsx and scrub via postprocess.py."""
    xlsx_path = target_dir / "mittelland_fy2028_asset_tariff_plan.xlsx"
    wb = openpyxl.Workbook()

    # Sheet 1: Substation_Ratings_FY2028
    ws1 = wb.active
    ws1.title = "Substation_Ratings_FY2028"
    ws1.append([
        "substation_id", "canton", "rated_capacity_mw",
        "fy2028_hp_growth_factor", "fy2028_chvac_growth_factor", "fy2028_ev_growth_factor",
        "station_name", "feeder_group",
    ])
    for idx, sub in enumerate(catalog):
        ws1.append([
            sub["substation_id"],
            sub["canton"],
            float(s1["K_s"][idx]),
            float(s1["g_hp"][idx]),
            float(core.CHVAC_GROWTH_2028),
            float(core.EV_GROWTH_2028),
            sub["station_name"],
            sub["feeder_group"],
        ])
    _style_xlsx_sheet(ws1)

    # Sheet 2: Daytype_Calendar_2027
    ws2 = wb.create_sheet("Daytype_Calendar_2027")
    ws2.append(["daytype_id", "month_num", "day_kind", "day_count", "hours_per_day", "total_hours_2027"])
    for dt_id in range(core.N_DAYTYPES):
        m_num = (dt_id // 2) + 1
        kind = "WEEKEND" if (dt_id % 2 == 1) else "WEEKDAY"
        d_cnt = int(core.DAYTYPE_DAYS[dt_id])
        ws2.append([dt_id, m_num, kind, d_cnt, 24, d_cnt * 24])
    _style_xlsx_sheet(ws2)

    # Sheet 3: Commercial_Tariff_Tiers
    ws3 = wb.create_sheet("Commercial_Tariff_Tiers")
    ws3.append(["parameter_key", "numeric_value", "unit", "governance_reference"])
    tariff_rows = [
        ("HP_OVERLOAD_PENALTY_CHF_MWH", float(core.HP_PENALTY_CHF_MWH), "CHF/MWh", "Standard MN-REL-2028 Sec. 2.1"),
        ("CAPACITY_TIER_THRESHOLD_KW", float(core.NOTCH_K0), "kW", "Standard MN-REL-2028 Sec. 2.2"),
        ("BASE_CAPACITY_RATE_CHF_KW_MO", float(core.T0_CHF_KW_MO), "CHF/kW-mo", "Standard MN-REL-2028 Sec. 2.2"),
        ("BENCHMARK_CAPACITY_VALUE_CHF_KW_MO", float(core.P_VAL_CHF_KW_MO), "CHF/kW-mo", "Standard MN-REL-2028 Sec. 2.2"),
        ("NET_CAPACITY_MARGIN_CHF_KW_MO", float(core.MARGIN_M), "CHF/kW-mo", "Standard MN-REL-2028 Sec. 2.2"),
        ("MV_BAY_FIXED_FEE_CHF_MO", float(core.DELTA_F_CHF_MO), "CHF/mo", "Standard MN-REL-2028 Sec. 2.2"),
        ("FY2028_RESIDUAL_MANUAL_INERTIA", float(core.A_2028_TARGET), "share", "Standard MN-REL-2028 Sec. 2.2"),
        ("CAPACITY_GAP_PENALTY_CHF_KW_MO", float(core.TN_PENALTY_CHF_KW_MO), "CHF/kW-mo", "Standard MN-REL-2028 Sec. 2.2"),
    ]
    for r in tariff_rows:
        ws3.append(list(r))
    _style_xlsx_sheet(ws3)

    # Sheet 4: ElCom_Outage_Schedule
    ws4 = wb.create_sheet("ElCom_Outage_Schedule")
    ws4.append(["schedule_key", "value_or_band", "lower_chf_m", "upper_chf_m", "unit_or_rule"])
    outage_rows = [
        ("STATUTORY_EXCEEDANCE_BAR_HR", float(core.TAU_OUTAGE_HR), None, None, "hours per individual fault"),
        ("FY2028_EXPOSURE_GROWTH_FACTOR", float(core.FO_GROWTH_2028), None, None, "multiplier"),
        ("STATUTORY_PENALTY_CHF_PER_FEEDER_HR", float(core.FO_PENALTY_CHF_HR), None, None, "CHF per excess feeder-hour"),
        ("ANNUAL_CONTRACT_HOURS", 8760.0, None, None, "hours per non-leap year"),
        ("BAND_0", "NEGLIGIBLE", 0.0, 10.0, "CHF M/yr inclusive lower"),
        ("BAND_1", "MONITOR", 10.0, 18.0, "CHF M/yr inclusive lower"),
        ("BAND_2", "PHASE_2_TARGETED", 18.0, 30.0, "CHF M/yr inclusive lower"),
        ("BAND_3", "PHASE_1_CRITICAL", 30.0, 46.0, "CHF M/yr inclusive lower"),
        ("BAND_4", "EMERGENCY_WAIVER", 46.0, "INF", "CHF M/yr inclusive lower"),
    ]
    for r in outage_rows:
        ws4.append(list(r))
    _style_xlsx_sheet(ws4)

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Cornel Probst",
        last_by="Yasmine Brun",
        created="2028-04-03T11:24:10Z",
        modified="2028-04-06T16:08:44Z",
        excel=True,
        company=ORG_NAME,
    )
    return xlsx_path


def _write_sqlite_historian(
    target_dir: pathlib.Path,
    catalog: List[Dict[str, Any]],
    accounts: List[Dict[str, Any]],
    superseded_plan: Dict[int, Tuple[int, str]],
) -> pathlib.Path:
    """Write deterministic SQLite asset historian (substations, cutover log, commercial vintages)."""
    db_path = target_dir / "substation_asset_historian_2027.sqlite"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA page_size = 4096;")
        conn.execute("PRAGMA journal_mode = DELETE;")
        conn.executescript(
            """
            CREATE TABLE substations (
                substation_id TEXT PRIMARY KEY,
                station_name TEXT NOT NULL,
                canton TEXT NOT NULL,
                ct_ratio REAL NOT NULL,
                commissioned_year INTEGER NOT NULL,
                feeder_group TEXT NOT NULL,
                sort_index INTEGER NOT NULL
            );
            CREATE TABLE firmware_cutover_log (
                substation_id TEXT PRIMARY KEY,
                prior_firmware TEXT NOT NULL,
                target_firmware TEXT NOT NULL,
                cutover_utc TEXT NOT NULL,
                field_engineer TEXT NOT NULL,
                FOREIGN KEY (substation_id) REFERENCES substations(substation_id)
            );
            CREATE TABLE commercial_contracts (
                account_id TEXT NOT NULL,
                contract_version INTEGER NOT NULL,
                tariff_group TEXT NOT NULL,
                effective_from TEXT NOT NULL,
                superseded_at TEXT NOT NULL,
                canton TEXT NOT NULL,
                meter_class TEXT NOT NULL,
                PRIMARY KEY (account_id, contract_version)
            );
            """
        )

        engineers = ["Wolfgang Rey", "Dominique Ziegler", "Mohammed Thommen", "Jose Wegmann"]
        eng_rng = np.random.default_rng(core.SEED + 901)
        eng_probs = [0.31, 0.24, 0.27, 0.18]
        for i, sub in enumerate(catalog):
            conn.execute(
                "INSERT INTO substations VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    sub["substation_id"],
                    sub["station_name"],
                    sub["canton"],
                    sub["ct_ratio"],
                    sub["commissioned_year"],
                    sub["feeder_group"],
                    sub["sort_index"],
                ),
            )
            conn.execute(
                "INSERT INTO firmware_cutover_log VALUES (?, ?, ?, ?, ?)",
                (
                    sub["substation_id"],
                    "v1.4",
                    "v2.1",
                    sub["cutover_utc"],
                    str(eng_rng.choice(engineers, p=eng_probs)),
                ),
            )

        vintage_rows: List[Tuple[str, int, str, str, str, str, str]] = []
        for acct in accounts:
            si = acct["site_index"]
            if si in superseded_plan:
                rev_month, _ = superseded_plan[si]
                rev_iso = f"2027-{rev_month:02d}-01"
                vintage_rows.append((
                    acct["account_id"], 1, acct["tariff_group"],
                    "2026-01-01", rev_iso, acct["canton"], acct["meter_class"],
                ))
                vintage_rows.append((
                    acct["account_id"], 2, acct["tariff_group"],
                    rev_iso, "2029-01-01", acct["canton"], acct["meter_class"],
                ))
            else:
                vintage_rows.append((
                    acct["account_id"], 1, acct["tariff_group"],
                    "2026-01-01", "2029-01-01", acct["canton"], acct["meter_class"],
                ))

        conn.executemany(
            "INSERT INTO commercial_contracts VALUES (?, ?, ?, ?, ?, ?, ?)",
            vintage_rows,
        )
        conn.commit()
        conn.execute("VACUUM;")
    finally:
        conn.close()
    return db_path


def _write_substation_jsonl(
    target_dir: pathlib.Path,
    catalog: List[Dict[str, Any]],
    s1: Dict[str, Any],
    rng_meta: np.random.Generator,
) -> Tuple[pathlib.Path, int]:
    """Write substation_hourly_load_2027.jsonl with v1.4 CT-ratio scaling, v2.1 primary MW, and cutover overlaps."""
    jsonl_path = target_dir / "substation_hourly_load_2027.jsonl"
    Y_obs = s1["Y_obs"]
    frames: List[Dict[str, Any]] = []

    # Exact mid-month 2027 representative dates matching actual 2027 calendar weekday/weekend days
    rep_day: Dict[int, int] = {}
    for m_num in range(1, 13):
        wd_dom = next(d for d in range(8, 20) if dt.date(2027, m_num, d).weekday() < 5)
        we_dom = next(d for d in range(8, 22) if dt.date(2027, m_num, d).weekday() >= 5)
        rep_day[(m_num - 1) * 2] = wd_dom
        rep_day[(m_num - 1) * 2 + 1] = we_dom

    for s_idx, sub in enumerate(catalog):
        cmon = sub["cutover_month"]
        sid = sub["substation_id"]
        ct_ratio = sub["ct_ratio"]
        for dt_id in range(core.N_DAYTYPES):
            m_num = (dt_id // 2) + 1
            day_dom = rep_day[dt_id]
            for hr in range(core.N_HOURS):
                val_mw = round(float(Y_obs[s_idx, dt_id, hr]), 6)
                ts_iso = f"2027-{m_num:02d}-{day_dom:02d}T{hr:02d}:00:00Z"
                if m_num < cmon:
                    # Pre-cutover legacy firmware v1.4 reports unscaled secondary kW
                    kw_sec = round((val_mw * 1000.0) / ct_ratio, 6)
                    frames.append({
                        "substation_id": sid,
                        "firmware_version": "v1.4",
                        "sample_epoch_utc": ts_iso,
                        "daytype_id": dt_id,
                        "hour_of_day": hr,
                        "meter_reading": {"kw_secondary": kw_sec, "quality": "SETTLED"},
                    })
                else:
                    # Post-cutover firmware v2.1 reports primary MW directly
                    frames.append({
                        "substation_id": sid,
                        "firmware_version": "v2.1",
                        "sample_epoch_utc": ts_iso,
                        "daytype_id": dt_id,
                        "hour_of_day": hr,
                        "meter_reading": {"mw_primary": val_mw, "quality": "SETTLED"},
                    })
                    # Emit realistic v1.4 parallel shadow frame on cutover month weekday (dt_id == (cmon-1)*2)
                    # for hours 0..7 so 60 x 8 = 480 cutover-overlap frames require the boundary latch!
                    if m_num == cmon and (dt_id % 2 == 0) and hr < 8:
                        stale_kw_sec = round(((val_mw * 1.48) * 1000.0) / ct_ratio, 6)
                        frames.append({
                            "substation_id": sid,
                            "firmware_version": "v1.4",
                            "sample_epoch_utc": ts_iso,
                            "daytype_id": dt_id,
                            "hour_of_day": hr,
                            "meter_reading": {"kw_secondary": stale_kw_sec, "quality": "CUTOVER_SHADOW"},
                        })

    # Shuffle deterministically so input order is realistic operational batch arrival
    perm = rng_meta.permutation(len(frames))
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as fh:
        for idx in perm:
            fh.write(json.dumps(frames[int(idx)], separators=(",", ":")) + "\n")
    return jsonl_path, len(frames)


def _write_commercial_billing_csv(
    target_dir: pathlib.Path,
    accounts: List[Dict[str, Any]],
    s2: Dict[str, Any],
    superseded_plan: Dict[int, Tuple[int, str]],
    rng_meta: np.random.Generator,
) -> Tuple[pathlib.Path, int]:
    """Write commercial_peak_demand_billing_2027.csv (~49,420 rows, semicolon, comma-decimals, MW/kW)."""
    csv_path = target_dir / "commercial_peak_demand_billing_2027.csv"
    z_obs = s2["z_obs"].reshape(core.N_SITES, core.N_MONTHS)
    rows: List[Tuple[str, str, int, str, str, str]] = []

    for s_idx, acct in enumerate(accounts):
        aid = acct["account_id"]
        has_rev = s_idx in superseded_plan
        rev_m = superseded_plan[s_idx][0] if has_rev else 99
        for m_idx in range(core.N_MONTHS):
            mon = m_idx + 1
            bmonth = f"2027-{mon:02d}"
            peak_kw = round(float(z_obs[s_idx, m_idx]), 2)
            active_ver = 2 if (has_rev and mon >= rev_m) else 1

            use_mw = float(rng_meta.random()) < 0.11
            use_comma = float(rng_meta.random()) < 0.72
            if use_mw:
                val_str = f"{peak_kw / 1000.0:.5f}"
                unit_str = "MW"
            else:
                val_str = f"{peak_kw:.2f}"
                unit_str = "kW"
            if use_comma:
                val_str = val_str.replace(".", ",")
            rows.append((aid, bmonth, active_ver, val_str, unit_str, "SETTLED"))

            # For accounts with mid-year contract vintage revision, emit superseded v1 billing notice
            # on the revision month and the month after (total ~1,420 superseded rows)
            if has_rev and mon in (rev_m, min(12, rev_m + 1)):
                if mon == rev_m or (mon == rev_m + 1 and s_idx % 2 == 0):
                    old_peak = round(max(135.0, peak_kw * float(rng_meta.uniform(1.06, 1.18))), 2)
                    old_str = f"{old_peak:.2f}".replace(".", ",") if use_comma else f"{old_peak:.2f}"
                    rows.append((aid, bmonth, 1, old_str, "kW", "SUPERSEDED_NOTICE"))

    perm = rng_meta.permutation(len(rows))
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(["account_id", "billing_month", "contract_version", "metered_peak_val", "demand_unit", "ledger_note"])
        for idx in perm:
            w.writerow(rows[int(idx)])
    return csv_path, len(rows)


def _write_scada_weather_daily(
    target_dir: pathlib.Path,
    s3: Dict[str, Any],
    rng_meta: np.random.Generator,
) -> Tuple[int, int, int]:
    """Write rural_feeder_active_faults_2027.csv (~36,480 rows), weather TSV (8,760), daily CSV (365), calendar, HDD."""
    start_utc = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC)
    rtu_nodes = ["RTU-LU-41", "FDS-AG-108", "SCADA-SO-19", "RTU-AG-73", "FDS-LU-214", "SCADA-AG-52"]

    # 1. SCADA 15-min active faults CSV (~36,480 rows)
    scada_rows: List[Tuple[str, str, int, str]] = []
    N_t = s3["N_t"]
    for k in range(core.N_TICKS_15M):
        ts = start_utc + dt.timedelta(minutes=15 * (k + 1))
        use_unix = float(rng_meta.random()) < 0.43
        ts_str = str(int(ts.timestamp() * 1000)) if use_unix else ts.strftime("%Y-%m-%dT%H:%M:%SZ")
        rtu = rtu_nodes[int(rng_meta.integers(0, len(rtu_nodes)))]
        cnt = int(round(N_t[k]))
        scada_rows.append((ts_str, rtu, cnt, "OK"))

        # Realistic RTU reboot sentinel (-999) emitted ~2.1% of ticks with varied offset
        if float(rng_meta.random()) < 0.021:
            sent_ts = ts - dt.timedelta(seconds=int(rng_meta.integers(14, 78)))
            scada_rows.append((sent_ts.strftime("%Y-%m-%dT%H:%M:%SZ"), rtu, -999, "RTU_REBOOT"))

        # Realistic sub-interval/duplicate keep-alive heartbeat (~2.0% of ticks) with varied offset
        if float(rng_meta.random()) < 0.020:
            if k % 2 == 0:
                hb_ts = ts - dt.timedelta(seconds=int(rng_meta.integers(160, 620)))
                hb_str = str(int(hb_ts.timestamp() * 1000)) if use_unix else hb_ts.strftime("%Y-%m-%dT%H:%M:%SZ")
                scada_rows.append((hb_str, rtu, max(0, cnt + int(rng_meta.choice([1, 2, 3]))), "KEEPALIVE_SYNC"))
            else:
                scada_rows.append((ts_str, rtu, cnt, "KEEPALIVE_DUP"))

    scada_path = target_dir / "rural_feeder_active_faults_2027.csv"
    with scada_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["poll_timestamp", "rtu_node_id", "open_feeder_faults", "poll_status_code"])
        for row in scada_rows:
            w.writerow(row)

    # 2. Regional weather TSV (8,760 hourly rows) — smooth AR(1) ambient_celsius + storm_precip_index
    cest_start = dt.datetime(2027, 3, 28, 1, 0, 0, tzinfo=UTC)
    cest_end = dt.datetime(2027, 10, 31, 1, 0, 0, tzinfo=UTC)
    weather_path = target_dir / "mittelland_regional_weather_2027.tsv"
    temp_anom = 0.0
    with weather_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["timestamp_utc", "wind_gust_ms", "storm_precip_index", "ambient_celsius", "local_dst_shift_h"])
        for h in range(8760):
            ts = start_utc + dt.timedelta(hours=h)
            season = math.cos(2.0 * math.pi * (h / 8760.0 - 0.55))
            diurnal = math.sin(2.0 * math.pi * ((h % 24) - 8) / 24.0)
            temp_anom = 0.94 * temp_anom + float(rng_meta.normal(0.0, 0.52))
            temp_c = round(10.2 + 9.4 * season + 3.6 * diurnal + temp_anom, 2)
            if abs(temp_c) < 0.005:
                temp_c = 0.0
            dst_shift = 1 if (cest_start <= ts < cest_end) else 0
            w.writerow([
                ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                f"{float(s3['wind_ms'][h]):.4f}",
                f"{float(s3['snow_idx'][h]):.5f}",
                f"{temp_c:.2f}",
                dst_shift,
            ])

    # 3. Calendar CSV (365 rows) & Daily Intake CSV (365 rows)
    cal_path = target_dir / "mittelland_control_area_calendar_2027.csv"
    daily_path = target_dir / "rural_daily_fault_intake_2027.csv"
    desks = ["Aarau-North-Desk", "Olten-Mid-Desk", "Luzern-South-Desk"]

    cal_rows: List[Tuple[str, int, int, int, int]] = []
    d0 = dt.date(2027, 1, 1)
    cur_date = d0
    for m_idx, (n_wd, n_we) in enumerate(core.MONTH_WD_WE_2027):
        m_num = m_idx + 1
        days_in_m = n_wd + n_we
        wd_left, we_left = n_wd, n_we
        for _ in range(days_in_m):
            is_we_cal = 1 if cur_date.weekday() >= 5 else 0
            if is_we_cal == 1 and we_left > 0:
                is_we = 1; we_left -= 1
            elif is_we_cal == 0 and wd_left > 0:
                is_we = 0; wd_left -= 1
            elif we_left > 0:
                is_we = 1; we_left -= 1
            else:
                is_we = 0; wd_left -= 1
            dt_id = m_idx * 2 + is_we
            ts_noon = dt.datetime(cur_date.year, cur_date.month, cur_date.day, 12, 0, tzinfo=UTC)
            tz_off = 2 if (cest_start <= ts_noon < cest_end) else 1
            cal_rows.append((cur_date.isoformat(), m_num, is_we, dt_id, tz_off))
            cur_date += dt.timedelta(days=1)

    with cal_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["calendar_date", "month_num", "is_weekend", "daytype_id", "zurich_utc_offset_h"])
        w.writerows(cal_rows)

    with daily_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["calendar_date", "new_faults_opened", "dispatch_desk"])
        for d_idx, c_row in enumerate(cal_rows):
            desk = desks[int(rng_meta.integers(0, len(desks)))]
            w.writerow([c_row[0], int(round(s3["A_daily"][d_idx])), desk])

    return len(scada_rows), 8760, 365


def _write_hdd_reference(target_dir: pathlib.Path, s1: Dict[str, Any]) -> pathlib.Path:
    """Write cantonal_substation_hdd_reference_2027.csv (24 day-types)."""
    hdd_path = target_dir / "cantonal_substation_hdd_reference_2027.csv"
    with hdd_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["daytype_id", "month_num", "day_kind", "day_count", "mean_hdd_c", "mean_cdd_c"])
        for dt_id in range(core.N_DAYTYPES):
            m_num = (dt_id // 2) + 1
            kind = "WEEKEND" if (dt_id % 2 == 1) else "WEEKDAY"
            hdd_val = float(s1["hdd"][dt_id])
            cdd_val = max(0.0, round(6.8 - 0.55 * hdd_val, 3))
            w.writerow([dt_id, m_num, kind, int(core.DAYTYPE_DAYS[dt_id]), f"{hdd_val:.4f}", f"{cdd_val:.3f}"])
    return hdd_path


def _write_swiss_distractors(target_dir: pathlib.Path, rng_meta: np.random.Generator) -> List[str]:
    """Write 3 authentic unlabelled non-Mittelland Swiss energy archives (smooth seasonal dynamics)."""
    # Distractor 1: Swissgrid cross-border transmission ATC auction TSV (730 rows, AR(1) autocorrelated)
    p1 = target_dir / "swissgrid_cross_border_atc_2027.tsv"
    borders = ["CH-DE", "CH-FR"]
    d0 = dt.date(2027, 1, 1)
    ar_imp = {"CH-DE": 1680.0, "CH-FR": 1520.0}
    ar_exp = {"CH-DE": 1440.0, "CH-FR": 1310.0}
    ar_clr = {"CH-DE": 7.8, "CH-FR": 6.4}
    with p1.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["delivery_date", "border_corridor", "atc_import_mw", "atc_export_mw", "auction_clearing_eur_mwh"])
        for d in range(365):
            dt_s = (d0 + dt.timedelta(days=d)).isoformat()
            seas = math.cos(2.0 * math.pi * (d / 365.0 - 0.05))
            for brd in borders:
                ar_imp[brd] = 0.84 * ar_imp[brd] + 0.16 * (1620.0 + 340.0 * seas) + float(rng_meta.normal(0.0, 95.0))
                ar_exp[brd] = 0.84 * ar_exp[brd] + 0.16 * (1410.0 - 260.0 * seas) + float(rng_meta.normal(0.0, 85.0))
                ar_clr[brd] = 0.80 * ar_clr[brd] + 0.20 * (8.5 + 3.6 * seas) + float(rng_meta.normal(0.0, 1.35))
                w.writerow([dt_s, brd, round(max(620.0, ar_imp[brd]), 1), round(max(540.0, ar_exp[brd]), 1), round(max(0.45, ar_clr[brd]), 2)])

    # Distractor 2: Canton Valais alpine pumped-storage reservoir levels XLSX (smooth snowmelt hydro curve)
    p2 = target_dir / "valais_alpine_pumped_storage_reservoir_2027.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Valais_Alpine_Storage_2027"
    ws.append(["iso_week", "reservoir_complex", "stored_energy_gwh", "fill_pct", "inflow_m3_s", "pumping_gwh"])
    complexes = [("Grande Dixence", 1580.0), ("Nant de Drance", 420.0), ("Mauvoisin", 910.0)]
    fill_state = {name: 0.56 for name, _ in complexes}
    for wk in range(1, 53):
        # Alpine snowmelt peaks June-August (wk 23-33), reservoir fills late summer and draws down winter
        melt = max(0.0, math.sin(2.0 * math.pi * (wk - 14) / 52.0))
        target_fill = 0.54 + 0.31 * math.sin(2.0 * math.pi * (wk - 22) / 52.0)
        for cpx, cap in complexes:
            fill_state[cpx] = 0.72 * fill_state[cpx] + 0.28 * target_fill + float(rng_meta.normal(0.0, 0.014))
            fill = max(0.17, min(0.94, fill_state[cpx]))
            inflow = round(max(1.4, 3.8 + 38.0 * (melt ** 1.4) + float(rng_meta.normal(0.0, 1.9))), 2)
            pump = round(max(3.2, 16.5 + 11.0 * melt + float(rng_meta.normal(0.0, 2.4))), 2)
            ws.append([f"2027-W{wk:02d}", cpx, round(cap * fill, 2), round(100.0 * fill, 2), inflow, pump])
    _style_xlsx_sheet(ws, header_fill_hex="2E5B44")
    wb.save(p2)
    postprocess.normalize_ooxml(
        str(p2),
        creator="Nicola Favre",
        last_by="Nicola Favre",
        created="2028-03-14T08:42:19Z",
        modified="2028-03-18T15:11:03Z",
        excel=True,
        company="Forces Motrices Valaisannes SA",
    )

    # Distractor 3: Basel municipal district-heating steam network CSV (all 3 loops daily, smooth AR(1))
    p3 = target_dir / "basel_district_heating_steam_network_2027.csv"
    loops = [("Kleinbasel-Nord", 1.00), ("Grossbasel-Zentrum", 1.18), ("St-Johann-Ind", 0.86)]
    mwh_state = {name: 680.0 * mult for name, mult in loops}
    with p3.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading_date", "district_loop", "supply_celsius", "return_celsius", "thermal_sendout_mwh"])
        for d in range(365):
            dt_s = (d0 + dt.timedelta(days=d)).isoformat()
            season = math.cos(2.0 * math.pi * (d / 365.0 - 0.04))
            for loop_name, mult in loops:
                sup = round(108.0 + 15.5 * season + float(rng_meta.normal(0.0, 1.4)), 2)
                ret = round(58.0 + 6.2 * season + float(rng_meta.normal(0.0, 0.9)), 2)
                base_mwh = (660.0 + 440.0 * season) * mult
                mwh_state[loop_name] = 0.78 * mwh_state[loop_name] + 0.22 * base_mwh + float(rng_meta.normal(0.0, 22.0))
                w.writerow([dt_s, loop_name, sup, ret, round(max(145.0, mwh_state[loop_name]), 1)])

    return [p1.name, p2.name, p3.name]


def _write_metadata_json(task_root: pathlib.Path, distractor_names: List[str]) -> pathlib.Path:
    """Write metadata.json outside target/ (provenance, pull dates, licenses, distractors; zero graded figures)."""
    meta = {
        "task": "ag_task14",
        "architecture": "v11",
        "organisation": ORG_NAME,
        "geography": "Switzerland (Aargau, Solothurn, Lucerne cantonal distribution territory)",
        "currency": "CHF",
        "as_of": AS_OF_DATE,
        "decision": "Rank Mittelland Netzwerke AG's three FY2028/29 grid reliability penalty drivers, assign each to its statutory remediation posture band, and identify the top Phase-1 capital priority.",
        "deliverables": [
            "mittelland_fy2028_reliability_bridge.csv",
            "mittelland_fy2028_reliability_audit.xlsx",
            "mittelland_grid_conformation_etl.py",
        ],
        "distractor_files": distractor_names,
        "stated_inputs": [
            "10.0", "18.0", "30.0", "46.0",
            "100.0", "1.05", "1.12", "60", "24", "365", "8760",
            "500", "500.0", "14.0", "42.0", "28.0", "2000.0", "0.10", "9.40",
            "3.0", "1.10", "385.0", "15", "35040", "48000", "34560", "4000",
        ],
        "field_terms": [
            "Mittelland Netzwerke AG",
            "Standard MN-REL-2028",
            "ElCom",
            "Leistungstarif",
            "CT ratio",
            "busbar load",
            "BEMS",
            "ADMS SCADA",
            "HEAT_PUMP_OVERLOAD",
            "TARIFF_NOTCH_CAPACITY_GAP",
            "OUTAGE_EXCEEDANCE_PENALTY",
            "PHASE_1_CRITICAL",
            "PHASE_2_TARGETED",
            "MONITOR",
            "commercial",
            "substation",
            "outage",
            "tariff",
            "capacity",
            "cantonal",
            "feeder",
            "firmware",
            "cutover",
            "exceedance",
            "overload",
            "weather",
            "contract",
            "sqlite",
        ],
        "files": {
            "standard_mn_rel_2028.pdf": {
                "source": "Mittelland Netzwerke AG Grid Governance Office (Yasmine Brun)",
                "pull_date": "2028-04-08",
                "license": "CC0-1.0",
                "how_made": "Governance standard document authored in LibreOffice Writer.",
            },
            "mittelland_fy2028_asset_tariff_plan.xlsx": {
                "source": "Mittelland Netzwerke AG Asset Management (Cornel Probst)",
                "pull_date": "2028-04-06",
                "license": "CC0-1.0",
                "how_made": "FY2028/29 planning parameter workbook for Mittelland Netzwerke AG.",
            },
            "mittelland_grid_conformation_etl.py": {
                "source": "Mittelland Netzwerke AG Grid Data Engineering (Harun Beck)",
                "pull_date": "2028-04-06",
                "license": "CC0-1.0",
                "how_made": "Production pure-stdlib Python ingestion and staging pipeline (v1.8.0).",
            },
            "substation_hourly_load_2027.jsonl": {
                "source": "Mittelland Netzwerke AG RTU/SCADA Historian",
                "pull_date": "2028-03-29",
                "license": "CC0-1.0",
                "how_made": "NDJSON primary/secondary busbar metering log for 2027.",
            },
            "substation_asset_historian_2027.sqlite": {
                "source": "Mittelland Netzwerke AG Enterprise Asset Registry",
                "pull_date": "2028-03-31",
                "license": "CC0-1.0",
                "how_made": "Relational asset and agreement database exported for 2027 operations.",
            },
            "commercial_peak_demand_billing_2027.csv": {
                "source": "Mittelland Netzwerke AG Billing Ledger",
                "pull_date": "2028-04-01",
                "license": "CC0-1.0",
                "how_made": "Semicolon-delimited European monthly peak demand ledger for 2027.",
            },
            "rural_feeder_active_faults_2027.csv": {
                "source": "Mittelland Netzwerke AG Rural ADMS Archive",
                "pull_date": "2028-03-27",
                "license": "CC0-1.0",
                "how_made": "Quarter-hour open-incident snapshot log for rural lines in 2027.",
            },
            "mittelland_regional_weather_2027.tsv": {
                "source": "Mittelland Regional Meteorological Station Feed (Aarau-Olten-Luzern)",
                "pull_date": "2028-03-25",
                "license": "CC0-1.0",
                "how_made": "Tab-separated meteorological station observations for 2027.",
            },
            "rural_daily_fault_intake_2027.csv": {
                "source": "Mittelland Netzwerke AG Dispatch Desk Log",
                "pull_date": "2028-03-26",
                "license": "CC0-1.0",
                "how_made": "Daily trouble-ticket intake ledger for rural lines in 2027.",
            },
            "cantonal_substation_hdd_reference_2027.csv": {
                "source": "Mittelland Climate Reference Desk",
                "pull_date": "2028-03-22",
                "license": "CC0-1.0",
                "how_made": "Heating and cooling degree-day summary table for 2027.",
            },
            "mittelland_control_area_calendar_2027.csv": {
                "source": "Mittelland Control Area Scheduling Desk",
                "pull_date": "2028-03-20",
                "license": "CC0-1.0",
                "how_made": "2027 operating day-type and Europe/Zurich clock offset table.",
            },
            "swissgrid_cross_border_atc_2027.tsv": {
                "source": "Swissgrid Cross-Border Auction Export",
                "pull_date": "2028-03-16",
                "license": "CC0-1.0",
                "how_made": "Cross-border transmission auction table for 2027.",
            },
            "valais_alpine_pumped_storage_reservoir_2027.xlsx": {
                "source": "Forces Motrices Valaisannes SA Hydrology Desk (Nicola Favre)",
                "pull_date": "2028-03-18",
                "license": "CC0-1.0",
                "how_made": "Weekly Canton Valais alpine reservoir workbook for 2027.",
            },
            "basel_district_heating_steam_network_2027.csv": {
                "source": "Basel Municipal District Heating Operations",
                "pull_date": "2028-03-19",
                "license": "CC0-1.0",
                "how_made": "Daily municipal steam loop temperature log for 2027.",
            },
        },
    }
    meta_path = task_root / "metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta_path


def build_pack(target_dir: pathlib.Path, task_root: pathlib.Path) -> Dict[str, Any]:
    """Generate the complete 14-file target/ pack and metadata.json deterministically."""
    import shutil
    target_dir.mkdir(parents=True, exist_ok=True)
    for old in list(target_dir.iterdir()):
        if old.is_dir():
            shutil.rmtree(old)
        else:
            old.unlink()

    # Use core.py's EXACT rng stream and order so every DGP array matches core.py bit-for-bit!
    rng_core = np.random.default_rng(core.SEED)
    s1 = core._generate_step1(rng_core)
    s2 = core._generate_step2(rng_core)
    s3 = core._generate_step3(rng_core)

    # Separate deterministic RNG for metadata/hygiene packaging so core arrays are never perturbed
    rng_meta = np.random.default_rng(core.SEED + 777)
    catalog = _make_substation_catalog(rng_meta)
    accounts = _make_commercial_accounts(rng_meta)

    # Pick ~950 commercial sites to undergo a mid-year contract revision (creating ~1,420 superseded rows)
    rev_sites = rng_meta.choice(core.N_SITES, size=948, replace=False)
    superseded_plan: Dict[int, Tuple[int, str]] = {}
    for si in rev_sites:
        rev_m = int(rng_meta.integers(3, 11))
        superseded_plan[int(si)] = (rev_m, f"2027-{rev_m:02d}-01")

    _write_governing_pdf(target_dir)
    _write_asset_tariff_plan_xlsx(target_dir, catalog, s1)
    _write_sqlite_historian(target_dir, catalog, accounts, superseded_plan)
    _, n_jsonl = _write_substation_jsonl(target_dir, catalog, s1, rng_meta)
    _, n_com = _write_commercial_billing_csv(target_dir, accounts, s2, superseded_plan, rng_meta)
    n_scada, n_wx, n_daily = _write_scada_weather_daily(target_dir, s3, rng_meta)
    _write_hdd_reference(target_dir, s1)
    distractors = _write_swiss_distractors(target_dir, rng_meta)

    # Ship legacy v1.8.0 pure-stdlib ETL in target/
    etl_path = target_dir / "mittelland_grid_conformation_etl.py"
    etl_path.write_text(etl_legacy.get_legacy_etl_source(), encoding="utf-8")

    # Apply distinct per-file mtimes strictly before as_of = 2028-04-10 (container gate H1)
    file_mtimes = {
        "swissgrid_cross_border_atc_2027.tsv": dt.datetime(2028, 3, 16, 10, 14, 22, tzinfo=UTC),
        "valais_alpine_pumped_storage_reservoir_2027.xlsx": dt.datetime(2028, 3, 18, 15, 11, 3, tzinfo=UTC),
        "basel_district_heating_steam_network_2027.csv": dt.datetime(2028, 3, 19, 9, 47, 51, tzinfo=UTC),
        "mittelland_control_area_calendar_2027.csv": dt.datetime(2028, 3, 20, 11, 5, 18, tzinfo=UTC),
        "cantonal_substation_hdd_reference_2027.csv": dt.datetime(2028, 3, 22, 14, 33, 9, tzinfo=UTC),
        "mittelland_regional_weather_2027.tsv": dt.datetime(2028, 3, 25, 8, 22, 40, tzinfo=UTC),
        "rural_daily_fault_intake_2027.csv": dt.datetime(2028, 3, 26, 16, 18, 12, tzinfo=UTC),
        "rural_feeder_active_faults_2027.csv": dt.datetime(2028, 3, 27, 17, 4, 55, tzinfo=UTC),
        "substation_hourly_load_2027.jsonl": dt.datetime(2028, 3, 29, 13, 52, 7, tzinfo=UTC),
        "substation_asset_historian_2027.sqlite": dt.datetime(2028, 3, 31, 12, 9, 31, tzinfo=UTC),
        "commercial_peak_demand_billing_2027.csv": dt.datetime(2028, 4, 1, 15, 38, 46, tzinfo=UTC),
        "mittelland_fy2028_asset_tariff_plan.xlsx": dt.datetime(2028, 4, 6, 16, 8, 44, tzinfo=UTC),
        "mittelland_grid_conformation_etl.py": dt.datetime(2028, 4, 6, 18, 21, 19, tzinfo=UTC),
        "standard_mn_rel_2028.pdf": dt.datetime(2028, 4, 8, 9, 41, 15, tzinfo=UTC),
    }
    postprocess.own_mtimes(str(target_dir), file_mtimes)
    _write_metadata_json(task_root, distractors)

    return {
        "n_files": len(list(target_dir.iterdir())),
        "raw_jsonl": n_jsonl,
        "raw_commercial": n_com,
        "raw_scada": n_scada,
        "raw_weather": n_wx,
        "raw_daily": n_daily,
        "distractors": distractors,
        "s1_truth": s1,
        "s2_truth": s2,
        "s3_truth": s3,
    }


if __name__ == "__main__":
    info = build_pack(TASK_DIR / "target", TASK_DIR)
    print(f"Built pack: {info['n_files']} files | jsonl={info['raw_jsonl']} com={info['raw_commercial']} scada={info['raw_scada']}")
