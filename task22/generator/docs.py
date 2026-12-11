#!/usr/bin/env python3
"""task22/generator/docs.py (Architecture 6): Three governing PDFs for Sjeverojadranska
Distribucija d.o.o. (SJD), exported from Word via LibreOffice Writer (officepdf.build):
  1. order_assessed_unauthorised_consumption.pdf  (Energy Market Oversight Directorate, 2024-09-18)
  2. loss_cover_procedure_LC-27.pdf               (Zvonko Krpan, Energy Procurement, 2026-11-18)
  3. field_services_plan_2027.pdf                 (Rozalija Puljiz, Field Services, 2026-12-03)

Pins every WHAT convention (SF1 to SF17 and all filed Pinning-list constants) once at authority.
Zero method hints, zero banned words, zero em dashes, zero ANNOUNCE phrasing.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core       # noqa: E402
import officepdf  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE
PRODUCER = "LibreOffice 24.2"

# Exact literal pins verified by checks.py and verify.py (no ANNOUNCE patterns, no em dashes, no method hints)
LITERAL_LC27 = {
    "lines_and_tech": (
        "Technical distribution losses are contracted separately under the regulator's technical-loss "
        "tariff formula and sit outside this procurement. Expected 2027 commercial loss for each supply "
        "district is the sum of three lines expressed in GWh: (a) energy drawn in calendar 2027 at "
        "supplies with no contract in force; (b) unauthorised consumption (bypass energy) in calendar "
        "2027 on supplies sitting on the December 2026 watch list; and (c) unmetered public street "
        "lantern energy burned outside the 2027 lighting-up table."
    ),
    "lot_rule": (
        "Each annual baseload procurement lot delivers 0.5 MW across all 8,760 hours of calendar year "
        "2027, equal to 4.38 GWh per lot. Each supply district contracts the largest whole number of "
        "4.38 GWh lots at or under its expected 2027 commercial loss (evaluated on expected annual "
        "loss rather than a single year's random draw)."
    ),
    "line1_def": (
        "No-contract supply energy for 2027 is the energy drawn during calendar year 2027 (1 January "
        "2027 through 31 December 2027) at supplies with no supply contract in force on each calendar "
        "day, rather than the historical energy of spells that close during 2027. Pre-July 2024 legacy "
        "billing identifiers correspond to canonical supply identifiers in the 2024 supply crosswalk; "
        "where a spell appears across multiple billing export dates, the latest extract date governs; "
        "same-day administrative reopenings with zero consumption are clerical reversals rather than "
        "no-contract spells."
    ),
    "line1_basis": (
        "The planning basis for 2027 account closures is the 2026 calendar of account closures by "
        "calendar day, premise class (flat, house, small business), and supply district. Supplies "
        "disconnected during vacant-supply rounds before 1 January 2027 remain disconnected and draw "
        "no energy in 2027; per the 2027 Field Services Plan, zero vacant-supply disconnection rounds "
        "operate in 2027."
    ),
    "line2_def": (
        "Bypass energy valuation covers exclusively the supplies sitting on the December 2026 watch "
        "list; accounts first flagged during 2027 are outside this baseline tender. Each active bypass "
        "accrues energy at the assessed annual quantity for its connection class published in Article 6 "
        "of the Order on Assessed Unauthorised Consumption (NN-2024/118), pro rata to the fraction of "
        "calendar year 2027 that it remains active."
    ),
    "line2_midmonth": (
        "A watch-list supply inspected during calendar month m of 2027 (m = 1 for January through "
        "m = 12 for December) under the 2027 Field Services Plan queue rule ceases to accrue commercial "
        "loss at the middle of its visit month, counting half of that month (0.5/12 of the year for "
        "January through 11.5/12 for December, and 1.0 for supplies not reached in 2027). Any supply "
        "regularised or cleared upon inspection in 2027 is accounted clean for the rest of 2027. "
        "Duplicate rows from revenue-assurance ledger re-exports are counted once per visit identifier."
    ),
    "line3_def": (
        "Excess burn for unmetered street lanterns equals hours lit outside the 2027 lighting-up table "
        "(24.0 minus daily lit hours on each day of 2027, summing to 4,636.34 unlit hours against "
        "4,123.66 lit hours in the 2027 table) multiplied by full circuit watts recorded in the lantern "
        "register (lamp plus control gear, not nominal lamp rating). Normal-operation lamp burn-hour "
        "accounting uses the standard annualised rate of 11.3 lit hours per day (4,124.5 hours per "
        "365-day year)."
    ),
    "line3_works": (
        "A dark (failed) lamp draws zero power and accrues no excess burn until replaced. Scheduled "
        "group replacement rounds and 2027 LED conversions to central control are accounted on their "
        "planned dates in the maintenance rota and 2027 LED conversion plan. Converted lanterns operate "
        "under central control without individual photocells and accrue zero excess burn from their "
        "planned conversion date onward. Public lighting visit history covers completed attended visits "
        "only, excluding cancelled and test work orders and duplicate handheld synchronisation entries."
    ),
    "estimation_basis": (
        "District commercial-loss estimates are grounded in SJD's operational records and checked "
        "against historical record behaviour across all six supply districts, with procurement filings "
        "reporting sensitivity across reasonable specifications."
    ),
}

LITERAL_FS = {
    "no_round_2027": (
        "Following the November 2026 executive directive suspending field vacant-supply disconnections, "
        "the 2027 Field Services Plan schedules zero vacant-supply disconnection rounds and zero "
        "crew-days across all six supply districts from 1 January 2027."
    ),
    "reminder_unchanged": (
        "Historically, monthly vacant-supply disconnection rounds operated on the first day of each "
        "month for supplies at least 45 days without a contract, with no advance notice or site "
        "pre-warning to the premise. Standard automated billing reminder letters sent at 14 days and "
        "45 days after account closure continue unchanged through 2027."
    ),
    "queue_rule": (
        "Monthly revenue-assurance field dispatches follow the December 2026 watch-list risk score in "
        "descending order (highest score first) among eligible supplies. Every inspected supply enters "
        "a 24-month rest period before returning to the dispatch queue (a supply visited in month t is "
        "next eligible in month t + 24). December 2026 scores govern the 2027 queue without monthly "
        "rescoring."
    ),
    "lighting_ops": (
        "Each supply district is organised into 48 public lighting maintenance routes (288 routes in "
        "total) on a three-year (1,096-day) group replacement rota. Every completed attended visit to "
        "an individual-photocell lantern, whether a scheduled group round or a fault attendance after "
        "a dark-lamp report, fits both a new lamp and a new photocell and logs the removed photocell's "
        "condition. Cancelled and test work orders involve no site attendance or equipment replacement."
    ),
}

LITERAL_ORDER = {
    "article6": (
        "Where unauthorised electricity consumption is established at a low-voltage supply point "
        "without reliable interval metering of the bypass period, annual unauthorised consumption is "
        "assessed by connection class at 6.0 MWh per year for single-phase LV supplies (up to 11.04 kW), "
        "14.0 MWh per year for three-phase LV supplies (11.05 to 34.50 kW), and 32.0 MWh per year for "
        "CT-metered LV supplies (above 34.50 kW), pro rata to the share of the calendar year the "
        "unauthorised condition persists."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=13.0, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.2, leading=16.4, spaceAfter=4)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.3, leading=13.4,
        spaceBefore=8, spaceAfter=3, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.4, spaceAfter=3)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=10.8)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.5, leading=10.8)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr, hdr_bg="#E4EDF2"):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(hdr_bg)),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#8EA0AA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_order_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("ENERGY MARKET OVERSIGHT DIRECTORATE  |  STATUTORY INSTRUMENT NN-2024/118", meta),
        Paragraph("Order on Assessed Unauthorised Consumption", h1),
        Paragraph("Consolidated Technical and Settlement Provisions for Low-Voltage Distribution Networks", meta),
        Paragraph("Issued: 18 September 2024  |  Effective: 1 January 2025  |  Reference: EMO-REG-2024-118", meta),
        Spacer(1, 6),
        Paragraph("Article 1. Scope and Application", h2),
        Paragraph(
            "This Order binds licensed regional electricity distribution system operators when quantifying "
            "unmetered or bypassed electricity draw established at low-voltage supply points during field "
            "verification, revenue-assurance inspections, or commercial-loss energy settlement.",
            body,
        ),
        Paragraph("Article 2. Verification of Unauthorised Conditions", h2),
        Paragraph(
            "An unauthorised consumption condition exists where field personnel document an unmetered tap, "
            "terminal block jumper, phase bypass, neutral interruption, or compromised metrological seal "
            "resulting in energy draw outside registered meter advance. Each attended inspection is logged "
            "with site identifier, inspection date, crew identifier, and outcome classification.",
            body,
        ),
        Paragraph("Article 3. Regularisation and Sealing", h2),
        Paragraph(
            "Upon confirmation of an unauthorised condition, the distribution operator restores compliant "
            "metering, applies numbered security seals, issues a written inspection protocol to the account "
            "holder or premise occupant, and records the site as regularised. Supplies inspected with intact "
            "seals and verified meter registration are logged as cleared.",
            body,
        ),
        Paragraph("Article 4. Customer Back-Billing Limits", h2),
        Paragraph(
            "Individual customer back-billing invoices are subject to statutory limitation rules and documented "
            "site evidence (including load checks, fuse ratings, and seal-tamper indicators) and may differ "
            "from forward commercial-loss settlement assessments governed by Article 6.",
            body,
        ),
        Paragraph("Article 5. Connection Class Definitions", h2),
        Paragraph(
            "Low-voltage distribution connections fall into three technical connection classes defined by "
            "contracted fuse or current-transformer capacity in the network asset register: single-phase LV "
            "(single_phase_lv, up to 11.04 kW), three-phase direct-metered LV (three_phase_lv, 11.05 to "
            "34.50 kW), and current-transformer metered LV (commercial_ct_lv, above 34.50 kW).",
            body,
        ),
        KeepTogether([
            Paragraph("Article 6. Assessed Annual Unauthorised Consumption", h2),
            Paragraph(LITERAL_ORDER["article6"], body),
            Spacer(1, 3),
            _grid(
                [
                    ["Connection Class Code", "Technical Scope", "Assessed Annual Quantity (MWh/year)"],
                    ["single_phase_lv", "Single-phase LV (up to 11.04 kW)", "6.0"],
                    ["three_phase_lv", "Three-phase LV (11.05 to 34.50 kW)", "14.0"],
                    ["commercial_ct_lv", "CT-metered LV (above 34.50 kW)", "32.0"],
                ],
                [38, 82, 48],
                cell,
                hdr,
                hdr_bg="#E8ECF0",
            ),
        ]),
        Spacer(1, 6),
        Paragraph("Article 7. Record Retention and Audit Availability", h2),
        Paragraph(
            "Distribution operators retain inspection logs, regularisation protocols, and assessed loss "
            "working papers for at least five calendar years for regulatory settlement verification.",
            body,
        ),
    ]
    fn, author, created, modified = WD.PDF_STAMPS["order_pdf"]
    officepdf.build(
        os.path.join(target_dir, fn),
        story,
        title="Order on Assessed Unauthorised Consumption (NN-2024/118)",
        author=author,
        subject="Assessed unauthorised electricity consumption by LV connection class",
        footer="Energy Market Oversight Directorate  |  Order NN-2024/118",
        created=created,
        modified=modified,
        producer=PRODUCER,
        page_of=True,
    )


def write_lc27_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("SJEVEROJADRANSKA DISTRIBUCIJA d.o.o.  |  ENERGY PROCUREMENT", meta),
        Paragraph("Loss Cover Procedure LC-27", h1),
        Paragraph("2027 Forward Commercial-Loss Energy Procurement Standard", meta),
        Paragraph(
            f"Procedure Owner: {PEOPLE['procurement']}, Head of Energy Procurement  |  "
            "Approved: 18 November 2026  |  Effective: 1 January 2027  |  Edition: 2.0",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope and Territorial Coverage", h2),
        Paragraph(
            "This procedure governs the annual forward purchase of commercial-loss cover energy for "
            "calendar year 2027 (365 calendar days, 8,760 hours) across Sjeverojadranska Distribucija "
            "d.o.o.'s six supply districts: Karlovac, Pula, Rijeka, Sisak, Varazdin, and Zadar.",
            body,
        ),
        Paragraph("2. Commercial Loss Lines and Lot Allocation Rule", h2),
        Paragraph("2.1 Commercial Loss Lines. " + LITERAL_LC27["lines_and_tech"], body),
        Paragraph("2.2 Baseload Lot Specification and Procurement Rule. " + LITERAL_LC27["lot_rule"], body),
        Spacer(1, 3),
        KeepTogether([
            _grid(
                [
                    ["Commercial-Loss Line", "Responsible Desk", "Settlement Unit"],
                    ["Line 1: No-contract supply energy", "Customer Accounts (Danica Hren)", "GWh (calendar 2027)"],
                    ["Line 2: Watch-list bypass energy", "Revenue Assurance (Rozalija Puljiz)", "GWh (calendar 2027)"],
                    ["Line 3: Street-lantern excess burn", "Public Lighting Contracts (Darko Stupalo)", "GWh (calendar 2027)"],
                    ["Procurement Lot Size", "Energy Procurement (Zvonko Krpan)", "0.5 MW x 8,760 h = 4.38 GWh"],
                ],
                [56, 66, 46],
                cell,
                hdr,
            ),
        ]),
        Spacer(1, 5),
        Paragraph("3. Line 1: Energy Drawn at Supplies with No Contract in Force", h2),
        Paragraph("3.1 Calendar Definition and Billing Conformance. " + LITERAL_LC27["line1_def"], body),
        Paragraph("3.2 Planning Basis for 2027 Closures and Disconnections. " + LITERAL_LC27["line1_basis"], body),
        Paragraph(
            "3.3 Premise Classes. Customer Accounts classifies low-voltage premises into three tariff "
            "groups recorded on the spell register: flat (residential apartments), house (detached and "
            "semi-detached dwellings), and small_business (small commercial premises).",
            body,
        ),
        Paragraph("4. Line 2: Bypass Energy on the December 2026 Watch List", h2),
        Paragraph("4.1 Population and Valuation. " + LITERAL_LC27["line2_def"], body),
        Paragraph("4.2 Inspection Cut-Off and Ledger Conformance. " + LITERAL_LC27["line2_midmonth"], body),
        Paragraph("5. Line 3: Public Street-Lantern Energy Outside the Lighting-Up Table", h2),
        Paragraph("5.1 Excess Burn and Normal-Operation Clock. " + LITERAL_LC27["line3_def"], body),
        Paragraph("5.2 Outages, Scheduled Works, Conversions, and Visit Conformance. " + LITERAL_LC27["line3_works"], body),
        Paragraph("6. Estimation Basis and Tender Filing", h2),
        Paragraph("6.1 Basis of Estimates. " + LITERAL_LC27["estimation_basis"], body),
        Paragraph(
            "6.2 Tender Package. Energy Procurement loads a district CSV carrying one row per supply "
            "district with the three commercial-loss lines in GWh, the district total in GWh, and the "
            "whole lot count, supported by an analytical spreadsheet opening on the district lot schedule.",
            body,
        ),
    ]
    fn, author, created, modified = WD.PDF_STAMPS["lc27_pdf"]
    officepdf.build(
        os.path.join(target_dir, fn),
        story,
        title="Loss Cover Procedure LC-27",
        author=author,
        subject="2027 Forward Commercial-Loss Energy Procurement Standard",
        footer="Sjeverojadranska Distribucija d.o.o.  |  Loss Cover Procedure LC-27",
        created=created,
        modified=modified,
        producer=PRODUCER,
        page_of=True,
    )


def write_fs_plan_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    # Programme table: crew-days across programmes, with vacant-supply disconnection round explicitly 0
    prog_rows = [
        ["Supply District", "Meter Reading & Verification (crew-days)", "Revenue-Assurance Inspections (crew-days)",
         "Public Lighting & LED Works (crew-days)", "Vacant-Supply Disconnection Round (rounds / crew-days)"],
        ["Karlovac", "1,420", "1,120", "840", "0 / 0"],
        ["Pula", "1,980", "1,200", "1,190", "0 / 0"],
        ["Rijeka", "2,640", "2,300", "1,480", "0 / 0"],
        ["Sisak", "1,290", "840", "710", "0 / 0"],
        ["Varazdin", "1,860", "1,500", "960", "0 / 0"],
        ["Zadar", "2,110", "1,040", "1,260", "0 / 0"],
        ["SJD Total", "11,300", "8,000", "6,440", "0 / 0"],
    ]
    insp_rows = [
        ["Supply District", "2027 Monthly Quota (visits/month)", "2027 Annual Visits", "Rest Period (months)", "Queue Basis"],
    ]
    tot_mo, tot_yr = 0, 0
    for d in WD.DIST:
        k27 = int(core.B_K27[d])
        tot_mo += k27
        tot_yr += k27 * 12
        insp_rows.append([d, f"{k27:,}", f"{k27 * 12:,}", str(core.B_REST), "Dec 2026 score descending"])
    insp_rows.append(["SJD Total", f"{tot_mo:,}", f"{tot_yr:,}", str(core.B_REST), "Dec 2026 score descending"])

    story = [
        Paragraph("SJEVEROJADRANSKA DISTRIBUCIJA d.o.o.  |  FIELD SERVICES AND REVENUE ASSURANCE", meta),
        Paragraph("2027 Field Services Operations Plan", h1),
        Paragraph("District Crew Allocations, Inspection Quotas, and Public Lighting Programmes", meta),
        Paragraph(
            f"Prepared by: {PEOPLE['revenue']}, Manager, Revenue Assurance and Field Services  |  "
            f"Co-signed: {PEOPLE['lighting']} (Public Lighting), {PEOPLE['accounts']} (Customer Accounts)  |  "
            "Issued: 3 December 2026",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. 2027 District Crew-Day Allocation and Disconnection Round Suspension", h2),
        Paragraph(LITERAL_FS["no_round_2027"], body),
        Paragraph(LITERAL_FS["reminder_unchanged"], body),
        Spacer(1, 3),
        KeepTogether([
            _grid(prog_rows, [26, 34, 36, 34, 38], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("2. 2027 Revenue-Assurance Inspection Quotas and Dispatch Queue Rule", h2),
        Paragraph(
            "Field capacity freed from the suspended vacant-supply round is redeployed to revenue-assurance "
            "inspections across all six districts in 2027. The table below sets each district's monthly "
            "inspection dispatch quota from January through December 2027.",
            body,
        ),
        Paragraph(LITERAL_FS["queue_rule"], body),
        Spacer(1, 3),
        KeepTogether([
            _grid(insp_rows, [28, 34, 28, 28, 50], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("3. 2027 Public Lighting Maintenance Rota and LED Conversion Programme", h2),
        Paragraph(LITERAL_FS["lighting_ops"], body),
        Paragraph(
            "Planned 2027 route conversions from individual-photocell high-pressure sodium luminaires to "
            "centrally controlled LED luminaires are scheduled by route and planned conversion date in "
            "the 2027 LED conversion plan workbook. Scheduled group replacement dates for all 288 routes "
            "appear in the maintenance rota schedule.",
            body,
        ),
    ]
    fn, author, created, modified = WD.PDF_STAMPS["fs_plan_pdf"]
    officepdf.build(
        os.path.join(target_dir, fn),
        story,
        title="2027 Field Services Operations Plan",
        author=author,
        subject="2027 district crew allocations, inspection queues, and lighting programmes",
        footer="Sjeverojadranska Distribucija d.o.o.  |  2027 Field Services Operations Plan",
        created=created,
        modified=modified,
        producer=PRODUCER,
        page_of=True,
    )


def write_all(target_dir):
    write_order_pdf(target_dir)
    write_lc27_pdf(target_dir)
    write_fs_plan_pdf(target_dir)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    write_all(out)
    print("Wrote 3 governing PDFs to", out)
