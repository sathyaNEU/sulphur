#!/usr/bin/env python3
"""Generate authentic Alpenmilch & Feinkost Genossenschaft governing & operational PDFs via officepdf.py (Pass 2).

Pass 2 updates:
  - Governance Standard Sec 1.2(b)-(c) & Sec 2.2: pure commercial WHAT definitions (removes explicit channel-reweighting
    coaching, explicit weekly-sum coaching, and cross-specification/audit checklist language while keeping all accounting
    definitions and hurdles strictly pinned).
  - ERP_Channel_Cutover_Note_2025.pdf: alphabetical banner/depot directory, Originally Issued 2025-02-10 / Updated 2026-10-29,
    authentic operational manual covering all cooperative feeds without curating analytical vs distractor files.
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

    # 1. Governing Standard: AFG_Trade_Promo_Governance_2027.pdf
    story1 = [
        Paragraph("ALPENMILCH &amp; FEINKOST GENOSSENSCHAFT | COMMERCIAL STANDARD AFG-2027-01", h2),
        Paragraph("2027 National Dairy Trade-Promotion Rollout Profitability and Authorization Policy", h1),
        Paragraph("Issued: 2026-10-31 | Authority: Lukas Gruber, Trade-Spend Analytics Director &amp; Katharina Bauer, Commercial Controller", body),
        Spacer(1, 2.5),
        Paragraph("1. Incremental Trade-Promotion Contribution Margin Balance", h2),
        Paragraph(
            "1.1 Prior to executing the 2027 12-week national shelf-tag dairy trade promotion across Alpenmilch &amp; "
            "Feinkost's Austrian retail partner banners, Commercial Controlling evaluates projected 12-week incremental "
            "net trade-promotion contribution margin (stated in EUR thousands, EUR k) under active 2027 commercial terms "
            "and active campaign schedules as of the 2026-10-31 reporting date. Superseded 2026 draft commercial terms "
            "and cancelled schedule rows are excluded.", body),
        Paragraph(
            "1.2 For each active retail partner banner b, projected 2027 incremental net trade-promotion contribution "
            "margin (EUR k) is defined by the commercial contribution balance:", body),
        Paragraph(
            "<b>Net Promotional Contribution Margin (b) = Incremental Promotional Volume Margin (b) "
            "- Shelf-Tag Margin Dilution (b) - Chilled Cold-Store Staging Shortfall Cost (b) "
            "- Fixed Promotional Trade Fee (b)</b>", body),
        Paragraph(
            "<b>(a) Incremental Promotional Volume Margin (EUR k):</b> Equals campaign weeks multiplied by weekly "
            "baseline cases (in thousands) multiplied by incremental promotional lift (promotional price elasticity times "
            "planned discount rate) multiplied by net promotional unit margin (regular unit margin times one minus "
            "planned discount rate) times the cooperative's 0.25 portfolio-pack conversion factor.", body),
        Paragraph(
            "<b>(b) Shelf-Tag Margin Dilution (EUR k):</b> Equals campaign weeks multiplied by weekly baseline cases "
            "(in thousands) multiplied by planned discount rate multiplied by regular unit margin multiplied by the "
            "banner-wide inframarginal shelf-tag subsidy rate across the banner's full retail checkout base (reflecting "
            "each banner's total checkout tender mix) times the cooperative's 0.42 shelf-tag revenue-conversion factor.", body),
        Paragraph(
            "<b>(c) Chilled Cold-Store Staging Shortfall Cost (EUR k):</b> Total unfulfilled promotional pallet "
            "shortfalls incurred across the active 2027 campaign schedule at the banner's regional chilled depot "
            "multiplied by the depot's contractual shortfall penalty rate (EUR k per pallet, covering emergency third-party "
            "chilled cross-docking, expedited reefer rerouting, and retailer service-level SLA penalties).", body),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.3 2027 Partner Banner Rollout Authorization Hurdles", h2),
            _grid([
                ["Authorization Tier", "Projected 2027 Net Contribution Margin", "Commercial Governance Decision"],
                ["Authorize", "120 EUR k or higher", "Approve full 12-week national shelf-tag rollout"],
                ["Conditional Pilot", "0 EUR k to under 120 EUR k", "Restrict to targeted regional store pilot pending fee renegotiation"],
                ["Hold", "Below 0 EUR k", "Defer national rollout; margin negative under 2027 commercial terms"],
            ], [42, 56, 78], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Reporting Aggregates and Workbook Deliverables", h2),
        Paragraph(
            "2.1 Cohort summary metrics report the unweighted arithmetic mean net contribution margin across banners "
            "classified in each authorization tier (Hold, Conditional Pilot, and Authorize) alongside the full-chain "
            "unweighted mean across all active partner banners. Total profit across positive-margin banners equals the "
            "sum across all active banners of max(0, Net Promotional Contribution Margin).", body),
        Paragraph(
            "2.2 The rollout reconciliation workbook shall order all active banners in descending projected net "
            "contribution margin order and provide live-formula reconciliations of each banner's promotional volume "
            "margin, shelf-tag dilution, chilled-staging shortfall, range envelopes, and authorization tiers.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "AFG_Trade_Promo_Governance_2027.pdf"),
        story1,
        title="Alpenmilch & Feinkost 2027 Trade-Promotion Rollout Policy AFG-2027-01",
        author="Lukas Gruber",
        subject="2027 National Dairy Trade-Promotion Contribution Margin and Authorization Policy",
        created=dt.datetime(2026, 10, 25, 10, 10, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 31, 9, 20, 0, tzinfo=CET),
        header="Alpenmilch & Feinkost Genossenschaft | Standard AFG-2027-01",
        footer="Commercial Controlling & Trade-Spend Analytics | Graz, Austria | 2026-10-31",
        producer="LibreOffice 24.2",
    )

    # 2. Operational Reference: ERP_Channel_Cutover_Note_2025.pdf (alphabetical directory, clean factual ops manual)
    story2 = [
        Paragraph("ALPENMILCH &amp; FEINKOST GENOSSENSCHAFT | SYSTEMS NOTE ERP-2025-04", h2),
        Paragraph("2025 Retail Scanner, Procurement, and Cold-Store WMS Identifier Cutover", h1),
        Paragraph("Originally Issued: 2025-02-10 | Updated: 2026-10-29 | Prepared by: Stefan Hofer, Commercial Systems Lead &amp; Miriam Pichler, Supply Chain Informatics", body),
        Spacer(1, 2.5),
        Paragraph("1. Legacy Partner Banner and Cold-Store Depot Harmonization", h2),
        Paragraph(
            "1.1 Effective 1 January 2025 (with regional cold-store warehouse management cutover completing in early "
            "2026), Alpenmilch &amp; Feinkost migrated legacy numeric partner banner identifiers (AF-B1 through AF-B7) "
            "to geographic banner codes and legacy warehouse codes (AT-W1 through AT-W7) to standardized chilled depot "
            "codes (CS-AT01 through CS-AT07). Pre-cutover and transition extracts retain legacy codes and European "
            "DD-MM-YYYY dates; the identifier crosswalk resides in the partner banner master workbook.", body),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.2 Partner Banner and Regional Chilled Depot Directory (Alphabetical)", h2),
            _grid([
                ["Canonical Banner", "Retail Partner Name", "Chilled Depot", "Austrian Region"],
                ["GRAZ-STEI", "Graz Steiermark Markt", "CS-AT01", "Styria"],
                ["INNS-TIR", "Innsbruck Tirol Frische", "CS-AT02", "Tyrol"],
                ["KLAG-KAR", "Klagenfurt Karnten Depot", "CS-AT03", "Carinthia"],
                ["LINZ-DON", "Linz Donau Genuss", "CS-AT04", "Upper Austria"],
                ["POLT-NIED", "St Polten Niederosterreich", "CS-AT05", "Lower Austria"],
                ["SALZ-ALP", "Salzburg Alpenhandel", "CS-AT06", "Salzburg"],
                ["WIEN-OST", "Wien Ost Lebensmittel", "CS-AT07", "Vienna"],
            ], [30, 56, 28, 62], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Retail Scanner, Procurement, Panel Attribution, and Cooperative Feeds", h2),
        Paragraph(
            "2.1 Weekly retail scanner exports track four branded dairy SKUs per panel store-week alongside off-invoice "
            "trade discounts, baseline cases, and scanned cases, linked to the retail store panel directory and dairy "
            "SKU pricing catalog. Weekly procurement and logistics extracts record delivered plant-to-store landed "
            "milk cost (EUR per 100 kg) and packaging and chilled-freight cost indices.", body),
        Paragraph(
            "2.2 Matched-control shelf-tag checkout panel logs record promotional units and estimated matched baseline "
            "units across shopper tender types. Regional cold-store warehouse exports log historical 2025-2026 bay "
            "utilization and stockouts alongside the 2027 campaign staging schedule. General cooperative operations "
            "archives (milk tanker fleet maintenance, regional culinary trade fairs, and creamery staff canteens) are "
            "maintained under separate facility administration exports.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "ERP_Channel_Cutover_Note_2025.pdf"),
        story2,
        title="Alpenmilch & Feinkost 2025 ERP and WMS Identifier Cutover Reference",
        author="Stefan Hofer",
        subject="Legacy Banner/Depot Crosswalk, POS Scanner, Procurement, and Cold-Store Feeds",
        created=dt.datetime(2026, 10, 22, 11, 15, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 29, 15, 30, 0, tzinfo=CET),
        header="Alpenmilch & Feinkost Genossenschaft | Systems Note ERP-2025-04",
        footer="Commercial Systems & Cold-Chain Informatics | Updated 2026-10-29",
        producer="LibreOffice 24.2",
    )
    print("Generated 2 Pass 2 ag_task11 PDFs via officepdf.py.")


if __name__ == "__main__":
    generate_docs()
