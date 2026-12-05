"""Export the three PDF documents in ag_task1/target/ via LibreOffice Writer (officepdf.build):
1. limmat_liquidity_reserve_policy_2027.pdf - Governing Policy LCT-LR-2027 (pins definitions, tier lines,
   and exact CSV filing schema; never mentions econometric model specifications or shortcuts).
2. treasury_liquidity_committee_brief_2027.pdf - Context capacity briefing summarizing 2026 existing facilities
   and 2027 syndicate renewal timetable (zero wrong figures, zero model hints).
3. clearing_venue_fee_schedule_2026.pdf - Unlabelled domain distractor (2026 venue clearing & custody fees).
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402
import pack as PK  # noqa: E402

CET = dt.timezone(dt.timedelta(hours=1))
FILES = {
    "policy": "limmat_liquidity_reserve_policy_2027.pdf",
    "brief": "treasury_liquidity_committee_brief_2027.pdf",
    "fees": "clearing_venue_fee_schedule_2026.pdf",
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.6, leading=13.2, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.4, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.4, leading=13.6,
                        spaceBefore=8, spaceAfter=3, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.7, leading=10.8)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.7, leading=10.8)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def _write_policy(out_dir):
    body, h1, h2, cell, hdr = _styles()
    story = [
        Paragraph("LIMMAT CLEARING &amp; TREASURY AG", h2),
        Paragraph("Policy LCT-LR-2027: Stress Liquidity Reserve Standard &amp; Syndicate Facility Renewal", h1),
        Paragraph("Document Ref: LCT-POL-2027-01 | Effective Date: 15 November 2026 | Filing As-Of: 12 January 2027", body),
        Spacer(1, 6),
        Paragraph("1. Scope and Governance", h2),
        Paragraph(
            "1.1 This policy governs the annual 2027 Stress Liquidity Reserve determination and committed bank "
            "credit-line renewal classification across all six active client clearing books of Limmat Clearing "
            "&amp; Treasury AG: NORD-EQ, ALPEN-IR, RHEIN-FX, SUD-CR, JURA-CM, and AARE-HY.", body),
        Paragraph(
            "1.2 All historical market, clearing, collateral, and omnibus-pool parameters are calibrated strictly "
            "from calendar-year 2026 trading records (252 Swiss/Eurex trading days, 2 January 2026 through "
            "30 December 2026) and evaluated against the 2027 clearing and delivery schedules.", body),
        Paragraph("2. Reserve Definition and Component Formulas", h2),
        Paragraph(
            "2.0 For each client clearing book b, the 2027 5-Day ES95 Stress Liquidity Reserve R_b (in CHF millions) "
            "combines the book's net intraday variation-margin liquidity draw and stressed collateral haircut gap: "
            "R_b = D_{b,gross,2027} * (1 - theta_{b,eff,2027}) + H_{b,stress,2027}.", body),
        Paragraph(
            "2.1 Gross Intraday Variation-Margin Draw (D_{b,gross,2027}, CHF M): Variation-margin cash flows across "
            "eight hourly intraday clearing slots (09:00 through 16:00 CET) reset to zero overnight after 08:30 "
            "settlement. Each book's daily peak intraday funding shortfall is the maximum uncollected variation-margin "
            "funding balance reached across all eight hourly slots (09:00-16:00 CET). D_{b,gross,2027} is defined "
            "as the 95% Expected Shortfall (arithmetic mean of the worst 13 out of 248 rolling 5-trading-day "
            "cumulative daily peak shortfalls) evaluated under the 2027 book notional multipliers and the 2027 "
            "projected market volatility scaling multiplier (1.18x) filed in the 2027 clearing schedule. Under the "
            "2027 schedule basis, historical hourly variation-margin call and return cash flows scale solely by each "
            "book's 2027 notional multiplier (sched_notional_2027), while the 2027 projected market volatility "
            "scaling multiplier (1.18x) applies strictly to the daily market volatility index series. Pool Gross "
            "Intraday Draw is the sum of D_{b,gross,2027} across all six books.", body),
        Paragraph(
            "2.2 Stressed Collateral Haircut Liquidity Gap (H_{b,stress,2027}, CHF M): Defined as the aggregate "
            "incremental collateral valuation shortfall across all active securities pledged by book b at the "
            "2027 99% tail stress volatility index (V_stress = 44.0): H_{b,stress,2027} = sum_{i in b} "
            "MV_{i,2027} * (h_i(V=44.0) - h_{i,base}) / 100, where MV_{i,2027} is the security's projected 2027 "
            "pledged market value (CHF M) and h_{i,base} is its active baseline haircut percentage as of "
            "31 December 2026. Corporate guarantee chains are resolved to the active ultimate parent guarantor "
            "as of 31 December 2026, and book-to-guarantor macro factor alignment is defined as the cosine "
            "similarity of normalized six-factor sensitivity vectors clipped to [0, 1]. Pool Stressed Haircut "
            "Gap is the sum of H_{b,stress,2027} across all six books.", body),
        Paragraph(
            "2.3 Effective Omnibus Cross-Margin Offset (theta_{b,eff,2027}): The clearinghouse maintains an "
            "omnibus cross-margin pool with gross capacity K_pool = CHF 240.0M. Free cross-margin headroom on "
            "any day equals K_pool minus total encumbered collateral reserved for the standing baseline reserve, "
            "scheduled exchange deliveries, sovereign auctions, and quarterly IMM rolls. Each book's 2027 effective "
            "stress cross-margin offset is evaluated at the 2027 peak concurrent scheduled encumbrance window together "
            "with the book's 2027 stress daily gross VM demand filed in the 2027 clearing schedule. Pool "
            "Schedule-Weighted Cross-Margin Offset (%) is defined as 100 * sum_b (sched_weight_b * theta_{b,eff,2027}) "
            "using the fixed 2027 book schedule weights.", body),
        Paragraph("3. Register Conformance Rules", h2),
        Paragraph(
            "3.1 Legacy sub-account identifiers must be mapped to current clearing book IDs using the active "
            "sub-account crosswalk and converted to CHF millions before book aggregation. Where multiple draft "
            "versions of a pledged security appear in the collateral inventory, only the latest active version "
            "as of 31 December 2026 applies.", body),
        Paragraph("4. Syndicate Credit-Line Facility Renewal Tiers", h2),
        KeepTogether([
            Paragraph("4.1 Each clearing book is assigned independently to a 2027 syndicate liquidity facility "
                      "disposition based on its 2027 5-Day ES95 Stress Liquidity Reserve R_b (inclusive lower bounds):", body),
            _grid([
                ["Facility Renewal Tier", "2027 Stress Reserve R_b (CHF M)", "Syndicate Action"],
                ["Expand Credit Line", ">= CHF 60.0M", "Increase committed backup facility before 1 March 2027"],
                ["Maintain / Renew", ">= CHF 35.0M and < CHF 60.0M", "Renew existing committed backup facility on current terms"],
                ["Step Down", "< CHF 35.0M", "Reduce committed backup facility to cut undrawn commitment fees"],
            ], [42, 46, 82], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("5. Syndicate Filing Register Schema", h2),
        Paragraph(
            "5.1 The book-level CSV upload for the Limmat Treasury Facility Register must contain exactly one "
            "row per clearing book sorted by book_id (or descending reserve) with columns: book_id, "
            "gross_intraday_draw_2027_chf_m, effective_offset_2027_pct, net_vm_draw_2027_chf_m, "
            "stressed_haircut_gap_2027_chf_m, stress_reserve_2027_chf_m, reserve_band_low_chf_m, "
            "reserve_band_high_chf_m, renewal_tier. Accompanying workbook summary tabs must report each book's "
            "2027 reserve forecast and range, the three pool components (Pool Gross Intraday Draw, Pool Stressed "
            "Haircut Gap, Schedule-Weighted Cross-Margin Offset %), Pool Net VM Draw, Expand-Tier Reserve Subtotal, "
            "and Total Pool Stress Reserve.", body),
        Paragraph(
            "Approved by: " + PK.PEOPLE["cro"] + ", Chief Risk Officer, and " + PK.PEOPLE["head"] +
            ", Head of Treasury &amp; Liquidity Risk, " + PK.ORG + ".", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["policy"]),
        story,
        title="Policy LCT-LR-2027 Stress Liquidity Reserve Standard",
        author=PK.PEOPLE["cro"],
        subject="2027 Clearing Book Stress Liquidity Reserve and Credit-Line Renewal Policy",
        created=dt.datetime(2026, 11, 14, 9, 40, 0, tzinfo=CET),
        modified=dt.datetime(2026, 11, 15, 14, 22, 10, tzinfo=CET),
        header="Limmat Clearing & Treasury AG | Policy LCT-LR-2027",
        footer="LCT-POL-2027-01 | Treasury & Clearing Risk Policy",
        producer="LibreOffice 24.2",
    )


def _write_brief(out_dir):
    body, h1, h2, cell, hdr = _styles()
    story = [
        Paragraph("LIMMAT CLEARING &amp; TREASURY AG - TREASURY OPERATIONS", h2),
        Paragraph("2027 Committed Liquidity Facility Renewal: Operational Briefing", h1),
        Paragraph("Prepared by: " + PK.PEOPLE["ops"] + " &amp; " + PK.PEOPLE["settle"] + " | Date: 8 January 2027", body),
        Spacer(1, 6),
        Paragraph("1. Renewal Calendar &amp; Syndicate Context", h2),
        Paragraph(
            "Limmat Clearing &amp; Treasury AG maintains six segregated committed CHF liquidity backstop lines "
            "with its Zurich clearing bank syndicate. All six facilities mature on 31 March 2027. Formal sizing "
            "recommendations and backup schedules under Policy LCT-LR-2027 are due to the syndicate lead agent "
            "ahead of the February 2027 credit committee review.", body),
        Paragraph("2. Existing 2026 Committed Facilities", h2),
        KeepTogether([
            Paragraph("Table 1 summarizes the committed CHF liquidity credit lines in force during calendar-year 2026 "
                      "together with each book's clearing mandate:", body),
            _grid([
                ["Book ID", "Clearing Mandate", "2026 Committed Line (CHF M)", "Primary Venues"],
                ["NORD-EQ", "Nordic Equity Index Options &amp; Futures", "48.0", "Eurex / SIX"],
                ["ALPEN-IR", "Swiss &amp; Euro Interest-Rate Swaps &amp; Bunds", "45.0", "LCH / Eurex"],
                ["RHEIN-FX", "G10 FX Forward &amp; Cross-Currency Basis", "48.0", "LCH / CLS"],
                ["SUD-CR", "European Investment-Grade Credit Index CDS", "52.0", "ICE / LCH"],
                ["JURA-CM", "Power &amp; Metals Exchange-Cleared Forwards", "46.0", "EEX / LME"],
                ["AARE-HY", "Sub-Investment-Grade &amp; Sovereign Spreads", "38.0", "Eurex / LCH"],
            ], [24, 68, 38, 40], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("3. Syndicate Bank Timetable &amp; Governance Sign-Off", h2),
        Paragraph(
            "3.1 Credit Committee Milestones: Draft facility sizing packages must circulate to Treasury Legal and "
            "the Chief Risk Officer by 22 January 2027 so executed commitment letters can be counter-signed with "
            "the syndicate agent banks ahead of the 1 March 2027 expansion notice deadline.", body),
        Paragraph(
            "3.2 Undrawn Commitment Fee Terms: Facility tiers carry an annual undrawn commitment fee of 32 bps "
            "on committed backstop capacity plus a 12 bps arrangement fee on any incremental line expansion above "
            "2026 committed limits. Book-level dispositions must be supported by full reconciliation schedules.", body),
        Paragraph(
            "Distribution: " + PK.PEOPLE["head"] + ", " + PK.PEOPLE["quant"] + ", " + PK.PEOPLE["counsel"] + ".", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["brief"]),
        story,
        title="2027 Liquidity Facility Operational Briefing",
        author=PK.PEOPLE["ops"],
        subject="2026 Facility Summary and 2027 Syndicate Renewal Notes",
        created=dt.datetime(2027, 1, 7, 11, 10, 0, tzinfo=CET),
        modified=dt.datetime(2027, 1, 8, 16, 15, 42, tzinfo=CET),
        header="Limmat Clearing & Treasury AG | Treasury Operations",
        footer="LCT-OPS-2027-02 | Facility Renewal Briefing",
        producer="LibreOffice 24.2",
    )


def _write_fees(out_dir):
    body, h1, h2, cell, hdr = _styles()
    story = [
        Paragraph("LIMMAT CLEARING &amp; TREASURY AG - VENUE ADMINISTRATION", h2),
        Paragraph("2026 Clearing Venue Transaction &amp; Collateral Custody Fee Schedule", h1),
        Paragraph("Ref: VFS-2026-CH | Effective: 1 January 2026 - 31 December 2026 | Contact: " + PK.PEOPLE["settle"], body),
        Spacer(1, 6),
        Paragraph("1. Standard Clearing House Transaction Tariffs", h2),
        Paragraph(
            "This schedule summarizes published exchange and central-counterparty clearing execution, trade "
            "registration, and securities custody tariffs billed to Limmat Clearing &amp; Treasury AG during "
            "calendar-year 2026. Fee rebates and volume tiers are settled quarterly through general operating accounts.", body),
        _grid([
            ["Venue", "Product Family", "Clearing Fee", "Custody Fee (bps p.a.)"],
            ["Eurex Clearing", "Index Futures &amp; Options", "CHF 0.34 / contract", "3.5 bps"],
            ["LCH SwapClear", "CHF / EUR IRS", "CHF 18.00 / trade", "4.0 bps"],
            ["EEX / ECC", "Power &amp; Metals Forwards", "EUR 0.015 / MWh", "4.5 bps"],
            ["SIX SIS", "Swiss Bond Custody", "CHF 6.50 / settlement", "2.8 bps"],
            ["ICE Clear Europe", "Credit Index CDS", "EUR 12.00 / Mio notional", "4.2 bps"],
        ], [36, 52, 46, 36], cell, hdr),
        Spacer(1, 6),
        Paragraph("2. Billing &amp; Settlement Calendar", h2),
        Paragraph(
            "Exchange execution invoices are issued on the third business day of each calendar month and debited "
            "via Zurich direct-settlement operating accounts; annual volume-tier rebates reconcile in February 2027.", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["fees"]),
        story,
        title="2026 Clearing Venue Fee Schedule",
        author=PK.PEOPLE["settle"],
        subject="2026 Exchange Clearing and Custody Fee Schedule",
        created=dt.datetime(2026, 2, 18, 14, 5, 0, tzinfo=CET),
        modified=dt.datetime(2026, 2, 19, 10, 44, 15, tzinfo=CET),
        header="Limmat Clearing & Treasury AG | Venue Administration",
        footer="VFS-2026-CH | Clearing & Custody Tariffs",
        producer="LibreOffice 24.2",
    )


def write_all(out_dir):
    _write_policy(out_dir)
    _write_brief(out_dir)
    _write_fees(out_dir)
