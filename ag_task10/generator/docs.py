#!/usr/bin/env python3
"""Generate authentic Vestland Kystgjensidig Forsikring governing & operational PDFs via officepdf.py (Pass 3).

Pass 3 updates:
  - Circular Sec 1.2(a) & 1.2(c): pure statutory accounting WHAT definitions (closes Fork #1 multi-peril treaty basis
    without announcing chronological exhaustion, deductible/limit mechanics, or elapsed-valuation-period covariate).
  - Circular Sec 2.2: removes academic cross-specification/diagnostic coaching language.
  - Policy_Admin_Migration_Note_2024.pdf: alphabetical zone directory, Updated 2026-10-29, authentic operational
    overview covering all mutual data feeds without curating analytical vs distractor files.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

TARGET_DIR = os.path.join(os.path.dirname(HERE), "target")
CET = dt.timezone(dt.timedelta(hours=1))


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.7, leading=11.4, spaceAfter=3.6)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.8, leading=14.4, spaceAfter=2.8)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.6, leading=12.0,
                        spaceBefore=5.5, spaceAfter=2.0, keepWithNext=1)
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


def generate_docs():
    os.makedirs(TARGET_DIR, exist_ok=True)
    body, h1, h2, cell, hdr = _styles()

    # 1. Governing Standard: VKF_Solvency_Catastrophe_Circular_2027.pdf
    story1 = [
        Paragraph("VESTLAND KYSTGJENSIDIG FORSIKRING | SOLVENCY-II CIRCULAR VKF-2027-02", h2),
        Paragraph("2027 Winter Storm-Season 1-in-200-Year Net Catastrophe Capital Adequacy Standard", h1),
        Paragraph("Issued: 2026-10-31 | Authority: Sindre Solberg, Chief Actuary &amp; Ingrid Haugen, Reinsurance Treaty Director", body),
        Spacer(1, 2.5),
        Paragraph("1. Capital Adequacy Accounting Identity and Scope", h2),
        Paragraph(
            "1.1 Ahead of the 2027 North Sea winter storm season, Vestland Kystgjensidig evaluates Solvency-II "
            "1-in-200-year net catastrophe capital adequacy across all seven active coastal underwriting zones "
            "(Bergen South Archipelago, Hardanger Inner Fjord, Haugaland Headland, Nordfjord Basin, Romsdal Bay "
            "Corridor, Sunnfjord Outer Coast, and Ytre Sogn Fjord Coast) as of the 2026-10-31 actuarial extract date. "
            "All monetary amounts are stated in Norwegian kroner millions (NOK M).", body),
        Paragraph(
            "1.2 For each active coastal underwriting zone z, projected 2027 net catastrophe capital margin (NOK M) "
            "is defined by the capital adequacy balance:", body),
        Paragraph(
            "<b>Net Capital Margin (z) = Allocated Capital (z) - Base Exposure Loss (z) "
            "- Pending 2027 Renewal Uplift (z) - 1-in-200 Winter Storm-Surge Loss (z) "
            "+ Effective 2027 Aggregate Treaty Recovery (z)</b>", body),
        Paragraph(
            "<b>(a) Pending 2027 Renewal Uplift:</b> Expected incremental 2027 exposure uplift (renewed minus expiring "
            "insured sum) across active policies scheduled for renewal in 2027.", body),
        Paragraph(
            "<b>(b) 1-in-200 Winter Storm-Surge Loss:</b> Projected total winter storm-surge claims loss across the "
            "three statutory 2027 winter scenario cyclones assigned to zone z.", body),
        Paragraph(
            "<b>(c) Effective 2027 Aggregate Treaty Recovery:</b> Ceded reinsurance recovery credited to zone z under "
            "Vestland Kystgjensidig's shared regional multi-peril aggregate catastrophe treaty (covering property, "
            "marine quay, and business-interruption lines), evaluated against the statutory prescribed multi-peril "
            "treaty stress gross event losses in the 2027 winter storm scenario and credited in full to each zone in "
            "the capital adequacy balance without capping against coastal storm-surge claims alone.", body),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.3 Solvency-II Zonal Adequacy Tiers and Pre-Winter Capital Actions", h2),
            _grid([
                ["Adequacy Tier", "Net Capital Margin (NOK M)", "Board Capital Action"],
                ["Capital Injection", "Below 0.0 NOK M", "Mandatory pre-winter member capital injection in ascending margin order"],
                ["Watchlist", "0.0 NOK M to under 35.0 NOK M", "Enhanced exposure monitoring and interim treaty buffer review"],
                ["Adequate", "35.0 NOK M or above", "Meets 2027 Solvency-II 1-in-200 internal capital buffer"],
            ], [42, 48, 86], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Portfolio Reporting Definitions and Active Book Scope", h2),
        Paragraph(
            "2.1 Board and supervisory filings evaluate active 2027 underwriting book records as of the reporting date. "
            "Group adequacy averages are computed as unweighted arithmetic means across zones classified in each "
            "respective tier (Capital Injection, Watchlist, and Adequate), alongside the full seven-zone unweighted "
            "portfolio mean margin. Total portfolio capital shortfall is defined as the sum across all seven active "
            "zones of max(0, -Net Capital Margin).", body),
        Paragraph(
            "2.2 The board presentation deck and linked Excel reconciliation workbook shall present all seven zones "
            "in ascending net capital margin order with component breakdowns (renewal uplift, winter storm-surge loss, "
            "and effective aggregate treaty recovery), adequacy tier classifications, range envelopes, and portfolio totals.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "VKF_Solvency_Catastrophe_Circular_2027.pdf"),
        story1,
        title="Vestland Kystgjensidig Solvency-II Catastrophe Capital Standard 2027",
        author="Sindre Solberg",
        subject="2027 Solvency-II 1-in-200-Year Net Catastrophe Capital Adequacy Circular VKF-2027-02",
        created=dt.datetime(2026, 10, 26, 9, 40, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 31, 9, 15, 0, tzinfo=CET),
        header="Vestland Kystgjensidig Forsikring | Circular VKF-2027-02",
        footer="Actuarial & Solvency Risk Management | Bergen, Norway | 2026-10-31",
        producer="LibreOffice 24.2",
    )

    # 2. Operational Reference: Policy_Admin_Migration_Note_2024.pdf
    story2 = [
        Paragraph("VESTLAND KYSTGJENSIDIG FORSIKRING | SYSTEMS &amp; DATA NOTE IT-2024-11", h2),
        Paragraph("2024 Policy Administration, Claims Ledger, and Coastal Meteorology Cutover Reference", h1),
        Paragraph("Originally Issued: 2024-02-15 | Updated: 2026-10-29 | Prepared by: Mads Lindholm, Actuarial Data Engineering &amp; Astrid Nygaard, Claims Systems Lead", body),
        Spacer(1, 2.5),
        Paragraph("1. Legacy Underwriting Zone and Coastal Gauge Re-Keying", h2),
        Paragraph(
            "1.1 On 1 January 2024, Vestland Kystgjensidig migrated its core policy administration, storm claims, "
            "and catastrophe treaty bordereau feeds from legacy numerical zone identifiers (VK-Z1 through VK-Z7) to "
            "geographic coastal zone codes, and harmonized Norwegian coastal tide-gauge feeds from legacy coastal "
            "station identifiers (NO-K1 through NO-K7) to standardized regional station codes (MET-V01 through MET-V07). "
            "Pre-cutover extracts spanning 2019 through early 2024 retain legacy identifiers and European DD-MM-YYYY "
            "date strings; the authoritative identifier mapping sits in the crosswalk worksheet of the coastal "
            "underwriting register.", body),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.2 Coastal Zone and Synoptic Gauge Directory (Alphabetical)", h2),
            _grid([
                ["Canonical Zone", "Coastal Area", "Station Code", "Primary Exposure Corridor"],
                ["BERGEN-S", "Bergen South Archipelago", "MET-V02", "Sotra, Austevoll, and southern harbor islands"],
                ["HARD-FJORD", "Hardanger Inner Fjord", "MET-V03", "Inner Hardangerfjord marine basins"],
                ["HAUG-NES", "Haugaland Headland", "MET-V07", "Karmoy and Haugesund outer coastline"],
                ["NORD-FJORD", "Nordfjord Basin", "MET-V05", "Stad and Nordfjord tidal inlets"],
                ["ROMS-BUKT", "Romsdal Bay Corridor", "MET-V06", "Molde and Romsdalsfjord waterfronts"],
                ["SOGN-YTRE", "Ytre Sogn Fjord Coast", "MET-V01", "Outer Sognefjord headlands and low quays"],
                ["SUNN-KYST", "Sunnfjord Outer Coast", "MET-V04", "Floro and outer Sunnfjord coastal parishes"],
            ], [30, 44, 26, 76], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Underwriting, Claims, Meteorology, and Mutual Operations Archives", h2),
        Paragraph(
            "2.1 Coastal storm property claims are logged at the individual claim level with paid indemnity in NOK "
            "millions and reconciled against the catastrophe event closeout register, linked by storm identifier to "
            "the 6-hourly North Sea synoptic barometric and coastal surge archive. Parcel ground elevations across "
            "direct policy administration endorsements and regional broker renewal bordereaux reference the Norwegian "
            "vertical datum NN2000 in metres.", body),
        Paragraph(
            "2.2 The historical 2019-2026 aggregate catastrophe treaty bordereau and the 2027 statutory winter storm "
            "scenario schedule report multi-peril treaty subject gross event losses (spanning property, marine quay, "
            "and business-interruption lines, distinct from coastal storm-surge property claims alone) alongside "
            "settled treaty recoveries. Policy endorsement extracts reflect underwriting system status as of "
            "2026-10-31; ancillary specialty mutual lines (marina hull, aquaculture, and inland forestry firewatch) "
            "are archived separately under general mutual operations.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "Policy_Admin_Migration_Note_2024.pdf"),
        story2,
        title="Vestland Kystgjensidig 2024 Systems Cutover and Data Dictionary Note",
        author="Mads Lindholm",
        subject="Legacy Zone/Station Crosswalk, Storm Claims, Meteorology, Treaty Bordereau, and Endorsement Extracts",
        created=dt.datetime(2026, 10, 23, 10, 20, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 29, 16, 15, 0, tzinfo=CET),
        header="Vestland Kystgjensidig Forsikring | Systems Note IT-2024-11",
        footer="Actuarial Data Engineering & Claims Systems | Updated 2026-10-29",
        producer="LibreOffice 24.2",
    )
    print("Generated 2 Pass 3 ag_task10 PDFs via officepdf.py.")


if __name__ == "__main__":
    generate_docs()
