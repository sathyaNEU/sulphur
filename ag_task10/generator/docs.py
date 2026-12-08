#!/usr/bin/env python3
"""Generate authentic LibreOffice-exported PDFs for ag_task10 v2 via officepdf.build (pure WHAT, zero coaching, zero em/en dashes)."""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

CET = dt.timezone(dt.timedelta(hours=1))


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.7, leading=11.4, spaceAfter=3.6)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.8, leading=14.4, spaceAfter=2.8)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.6, leading=12.0,
        spaceBefore=5.5, spaceAfter=2.0, keepWithNext=1,
    )
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.0, leading=10.0)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.0, leading=10.0)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def generate_docs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    body, h1, h2, cell, hdr = _styles()

    # 1. Governing Actuarial Valuation Standard VKF-2027-02 (pure Solvency-II accounting WHAT, zero estimation hints)
    story1 = [
        Paragraph("VESTLAND KYSTGJENSIDIG FORSIKRING | ACTUARIAL STANDARD VKF-2027-02", h2),
        Paragraph("2027 Solvency-II 1-in-200-Year Winter Storm-Surge Capital Margin and Adequacy Standard", h1),
        Paragraph(
            "Issued: 2026-10-21 | Authority: Sindre Solberg, Chief Actuary | Bergen, Norway",
            body,
        ),
        Spacer(1, 2.5),
        Paragraph("1. Scope and Solvency-II Catastrophe Capital Balance", h2),
        Paragraph(
            "1.1 Ahead of the 2027 Solvency-II Own Risk and Solvency Assessment (ORSA) filing to Finanstilsynet, "
            "Actuarial Risk evaluates projected 2027 1-in-200-year net retained winter storm-surge capital margins "
            "(stated in NOK millions, NOK M) across all active 2027 coastal underwriting zones and active property "
            "policies in force as of 2026-10-31. Superseded 2026 draft zone register rows, expired reinsurance treaty "
            "layers, and prior historical policy snapshots are excluded from the active 2027 valuation base.",
            body,
        ),
        Paragraph(
            "1.2 Under the statutory 2027 simultaneous 1-in-200-year regional winter cyclone scenario specified in the "
            "active zone capital register (zone design surge heights H_200 and winter North Atlantic Oscillation index "
            "NAO_200 = 2.40), each underwriting zone z's projected net retained catastrophe capital margin (NOK M) is "
            "defined by:",
            body,
        ),
        Paragraph(
            "<b>Net Capital Margin (z) = Allocated Solvency Capital (z) - Gross 1-in-200 Storm-Surge Loss (z) + "
            "Allocated Coastal-Surge Aggregate Treaty Recovery (z)</b>",
            body,
        ),
        Paragraph(
            "<b>(a) Gross 1-in-200 Storm-Surge Loss (NOK M):</b> Equals projected 1-in-200 inundated floor area in "
            "zone z (expressed in thousand square meters, ksqm) multiplied by zone z's projected 1-in-200 contractor "
            "unit repair cost (expressed in NOK thousands per square meter, NOK k/sqm). Structural inundation damage "
            "fractions by coastal elevation stratum follow the Norsk Naturskadepool stage-damage schedule "
            "min(cap_b, slope_b * max(0, H - threshold_b)) published in the active underwriting register.",
            body,
        ),
        Paragraph(
            "<b>(b) Shared Multi-Peril Aggregate Catastrophe Treaty Recovery (NOK M):</b> Under active 2027 treaty "
            "VKF-AGG-2027 (Limit L = 175.0 NOK M excess of Attachment A = 155.0 NOK M over the 1 September to "
            "31 August underwriting year), the aggregate layer covers combined autumn and early-winter inland peril "
            "losses (landslides, debris flows, and inland windstorms) plus winter coastal storm-surge losses. The "
            "incremental aggregate treaty recovery pool available for the 1-in-200 winter coastal storm surge equals "
            "min(L, max(0, E_inland + Total_Gross_Surge - A)) - min(L, max(0, E_inland - A)), where E_inland denotes "
            "expected pre-winter autumn and early-winter inland peril losses under the 1-in-200 winter synoptic regime. "
            "The remaining coastal-surge treaty recovery pool is allocated across the seven zones pro rata by each "
            "zone's share of total seven-zone gross 1-in-200 coastal storm-surge loss.",
            body,
        ),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.3 2027 Pre-Winter Solvency Adequacy Hurdles", h2),
            _grid([
                ["Adequacy Tier", "Projected 2027 Net Capital Margin", "Solvency Governance Action"],
                ["Adequate", "35.0 NOK M or higher", "Capital buffer satisfies internal ORSA solvency target"],
                ["Watchlist", "0.0 NOK M to under 35.0 NOK M", "Monitor quarterly accumulation and facultative cessions"],
                ["Capital Injection", "Below 0.0 NOK M", "Mandate pre-winter mutual capital allocation before season open"],
            ], [38, 56, 82], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Portfolio Aggregates and Board Filing Deliverables", h2),
        Paragraph(
            "2.1 Portfolio mean margin equals the unweighted arithmetic mean of projected 2027 net capital margins "
            "across all seven active underwriting zones. Total solvency capital shortfall equals the sum across all "
            "active zones of max(0, -Net Capital Margin), stated in NOK M.",
            body,
        ),
        Paragraph(
            "2.2 The board presentation deck and linked Excel reconciliation workbook shall order all seven active "
            "underwriting zones in descending projected net capital margin order. The workbook shall carry the "
            "executive summary, zone capital model, coastal exposure schedule, repair-cost schedule, aggregate treaty "
            "schedule, and cross-specification sensitivity diagnostics with live linked formulas.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "VKF_ORSA_Catastrophe_Standard_2027.pdf"),
        story1,
        title="Vestland Kystgjensidig 2027 Solvency-II ORSA Catastrophe Standard VKF-2027-02",
        author="Sindre Solberg",
        subject="2027 Solvency-II 1-in-200-Year Winter Storm-Surge Capital Margin and Adequacy Standard",
        created=dt.datetime(2026, 10, 18, 9, 15, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 21, 14, 10, 0, tzinfo=CET),
        header="Vestland Kystgjensidig Forsikring | Standard VKF-2027-02",
        footer="Actuarial Risk & Reinsurance | Bergen, Norway | 2026-10-21",
        producer="LibreOffice 24.2",
    )

    # 2. Systems Cutover Note IT-2024-03 (pure IT crosswalk & operational systems note, zero distractor curation)
    story2 = [
        Paragraph("VESTLAND KYSTGJENSIDIG FORSIKRING | SYSTEMS NOTE IT-2024-03", h2),
        Paragraph("2024 Policy Administration, Claims Archive, and Meteorological Identifier Cutover", h1),
        Paragraph(
            "Originally Issued: 2024-02-01 | Updated: 2026-10-25 | Authority: Mads Lindholm, Actuarial Systems Lead",
            body,
        ),
        Spacer(1, 2.5),
        Paragraph("1. Legacy Underwriting Zone Code and Date Format Migration", h2),
        Paragraph(
            "1.1 Effective 1 January 2024, Vestland Kystgjensidig migrated its policy administration register, "
            "historical coastal storm-surge claims archive, inland peril claims archive, and tide-gauge extracts from "
            "legacy numeric zone codes (VK-Z1 through VK-Z7) to canonical geographic zone codes. Historical entries "
            "dated prior to 1 January 2024 retain European DD-MM-YYYY date formatting, while records dated from "
            "1 January 2024 onward use ISO YYYY-MM-DD formatting.",
            body,
        ),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.2 Underwriting Zone and Tide-Gauge Directory (Alphabetical)", h2),
            _grid([
                ["Legacy Code", "Canonical Zone", "Underwriting Zone Name", "Tide Gauge", "Coastal Region"],
                ["VK-Z1", "BERGEN-S", "Bergen South & Sotra", "NO-BGO", "Vestland South"],
                ["VK-Z2", "HARD-FJORD", "Hardanger Inner Fjord", "NO-HRD", "Hardanger"],
                ["VK-Z3", "HAUG-NES", "Haugalandet Headland", "NO-HUG", "Rogaland North"],
                ["VK-Z4", "NORD-FJORD", "Nordfjord Outer Basin", "NO-NFD", "Vestland North"],
                ["VK-Z5", "ROMS-BUKT", "Romsdalsfjord Bay", "NO-RMS", "More og Romsdal"],
                ["VK-Z6", "SOGN-YTRE", "Ytre Sogn Outer Coast", "NO-SGN", "Sogn"],
                ["VK-Z7", "SUNN-KYST", "Sunnhordland Archipelago", "NO-SUN", "Sunnhordland"],
            ], [24, 28, 52, 24, 48], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Archival Extracts in the October 2026 Underwriting Package", h2),
        Paragraph(
            "2.1 The policy administration export holds annual October snapshots from 2023 through 2026 alongside "
            "active 2026-10-31 policies. Historical coastal storm-surge claims from 2014 through 2025 are closed and "
            "settled in full, recorded alongside Met Norway tide-gauge surge readings and Kartverket municipal "
            "building elevation summaries.",
            body,
        ),
        Paragraph(
            "2.2 Underwriting-year meteorological series cover 2008/09 through 2025/26 (September through August) "
            "alongside settled autumn and early-winter inland peril claims. Routine mutual administration extracts "
            "covering branch premises, prior-year member rebates, and Bergen headquarters electric fleet mileage are "
            "exported from corporate finance systems.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Actuarial_Data_Cutover_Note_2024.pdf"),
        story2,
        title="Vestland Kystgjensidig 2024 Policy and Claims Identifier Cutover Note IT-2024-03",
        author="Mads Lindholm",
        subject="Legacy Zone Code Crosswalk, Claims Archive, and Meteorological Feeds",
        created=dt.datetime(2026, 10, 20, 10, 0, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 25, 11, 45, 0, tzinfo=CET),
        header="Vestland Kystgjensidig Forsikring | Systems Note IT-2024-03",
        footer="Actuarial Systems & Data Administration | Updated 2026-10-25",
        producer="LibreOffice 24.2",
    )
    print("Generated 2 ag_task10 v2 PDFs via officepdf.build.")


if __name__ == "__main__":
    generate_docs(os.path.join(os.path.dirname(HERE), "target"))
