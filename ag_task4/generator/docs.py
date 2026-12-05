"""Export the three PDF documents in ag_task4/target/ via LibreOffice Writer (officepdf.build):
1. kmma_capital_allocation_standard_2027.pdf - Governing Standard KMMA-CAP-2027 (clean 1-page typography,
   pins exact valuation identity, -6 C / 92% / 30 pp battery rules, commissioning slippage timing, 25% all-channel
   discount, SEK 420.0 M proportional allocation rule across >= 25.0 M corridors, tier lines, and cross-specification
   sensitivity envelope definition; zero raw LaTeX/ASCII math and zero econometric estimator hints).
2. kmma_electrification_board_brief_2027.pdf - Board capital-cycle context brief neutrally listing all active feeds.
3. transit_shelter_ad_revenue_2026.pdf - Unlabelled commercial distractor (distinct author Henrik Sjoberg).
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
    "standard": "kmma_capital_allocation_standard_2027.pdf",
    "brief": "kmma_electrification_board_brief_2027.pdf",
    "ads": "transit_shelter_ad_revenue_2026.pdf",
}


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.2, leading=10.3, spaceAfter=2.4)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.1, leading=13.4, spaceAfter=1.8)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=8.9, leading=11.0,
                            spaceBefore=4.0, spaceAfter=1.5, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=7.9, leading=9.4)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=7.9, leading=9.4)
    else:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.0, spaceAfter=5)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.6, leading=15.8, spaceAfter=4)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.4,
                            spaceBefore=8, spaceAfter=3, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.6)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.6, leading=10.6)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def _write_standard(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=True)
    story = [
        Paragraph("KATTEGAT METROPOLITAN MOBILITY AGENCY | CAPITAL PLANNING STANDARD", h2),
        Paragraph("Capital Allocation Standard KMMA-CAP-2027: 2027 Electric Fleet &amp; Depot Capital Envelope", h1),
        Paragraph("Document Ref: KMMA-CAP-2027-01 | Issued: 4 December 2026 | Valuation Date: 20 January 2027", body),
        Spacer(1, 2),
        Paragraph("1. Scope and Corridor Coverage", h2),
        Paragraph(
            "1.1 This standard governs the 2027 Annualized Corridor Electrification Relief Valuation and allocation "
            "of the fixed SEK 420 M Metropolitan Electric Fleet and Depot Capital Envelope across all seven "
            "Gothenburg transit corridors: HAGA-01, LIND-02, MOLO-03, FRID-04, ANGE-05, PART-06, and TORSL-07.", body),
        Paragraph("2. Three-Stream Corridor Electrification Relief Identity", h2),
        Paragraph(
            "2.0 For each corridor, 2027 Annualized Electrification Relief Value (SEK millions) equals the sum of "
            "three operational streams: Winter End-of-Cycle Battery Deficit Relief Value plus Slippage-Adjusted 2027 "
            "Depot Electrification Savings plus 2027 All-Channel Fare-Integration Mode-Shift Value. Network-wide "
            "component totals equal the sums of each respective stream across all seven corridors.", body),
        Paragraph(
            "2.1 Winter End-of-Cycle Battery Deficit Relief Value: Evaluated at full round-trip completion "
            "(elapsed time equal to corridor cycle duration), standard winter design temperature (-6 C), corridor "
            "design payload, and 92% terminal departure state of charge. Value equals each corridor's avoided "
            "relief-bus unit value (swap_val_per_pp_sek_m) multiplied by uncapped energy-equivalent end-of-cycle "
            "winter state-of-charge drop above the 30.0 percentage-point baseline thermal buffer (floored at zero).", body),
        Paragraph(
            "2.2 Slippage-Adjusted 2027 Depot Electrification Savings: Accrues strictly during calendar-year 2027 "
            "months following actual expected substation feeder commissioning. Value equals full-year electrification "
            "savings multiplied by the active 2027 service fraction: max(0, (12 minus effective commissioning month) "
            "divided by 12), where effective commissioning month equals planned commissioning month plus expected "
            "commissioning slippage in months calibrated on 2021 through 2026 municipal works (using municipal "
            "works records through the 31 December 2026 cutoff).", body),
        Paragraph(
            "2.3 2027 All-Channel Fare-Integration Mode-Shift Value: Evaluates the planned 25% transfer-fare "
            "discount across all three payment channels (SMART_CARD, MOBILE_APP, EMPLOYER_PASS). Value equals "
            "annual corridor mode revenue multiplied by the baseline-channel-weighted expected 2027 ridership lift "
            "across the three channels, using non-pilot 2026 weeks for baseline corridor channel shares.", body),
        Paragraph("3. Register Conformance and Quality Controls", h2),
        Paragraph(
            "3.1 Legacy Gothenburg route codes (GBG-11 through GBG-77) must be mapped via corridor_code_crosswalk.csv. "
            "Substation trenching lengths recorded in meters must be converted to kilometers (divided by 1,000). "
            "In capital_works_schedule_2027.xlsx, only APPROVED corridor rows apply (excluding DRAFT_SUPERSEDED drafts).", body),
        Paragraph("4. Funding Tiers and Proportional Capital Envelope Allocation", h2),
        KeepTogether([
            Paragraph("4.1 Corridors are classified independently using inclusive lower thresholds; funded corridors "
                      "(SEK 25.0 M or more) share the fixed SEK 420 M capital envelope proportionally to their "
                      "2027 Annualized Electrification Relief Value, while Deferred corridors receive SEK 0.0 M in 2027:", body),
            _grid([
                ["Funding Tier", "2027 Relief Value", "2027 Capital Allocation Action"],
                ["Full Depot &amp; E-Bus Conversion", "SEK 42.0 M or more", "Proportional share of SEK 420 M (full depot + articulated e-bus rollout)"],
                ["Standard E-Bus Fleet Upgrade", "SEK 25.0 M to under 42.0 M", "Proportional share of SEK 420 M (standard fleet electrification)"],
                ["Defer to 2028", "Under SEK 25.0 M", "SEK 0.0 M in 2027; hold for 2028 municipal capital cycle"],
            ], [46, 42, 82], cell, hdr),
        ]),
        Paragraph("5. Sensitivity Reporting and Cohort Totals", h2),
        Paragraph(
            "5.1 Uncertainty ranges filed in the capital allocation workbook represent the cross-specification "
            "estimation sensitivity envelope across defensible modeling specifications for the three operational "
            "relief streams. Full-Conversion Cohort Totals sum relief value and allocated capital across all "
            "corridors classified into Full Depot &amp; E-Bus Conversion.", body),
        Paragraph(
            "Issued by: " + PK.PEOPLE["director"] + ", Director of Fleet &amp; Capital Planning, and " +
            PK.PEOPLE["econ"] + ", Head of Capital Analytics, " + PK.ORG + ".", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["standard"]),
        story,
        title="Capital Allocation Standard KMMA-CAP-2027",
        author=PK.PEOPLE["director"],
        subject="2027 Gothenburg Electric Fleet and Depot Capital Allocation Standard",
        created=dt.datetime(2026, 12, 2, 9, 15, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 4, 14, 52, 11, tzinfo=CET),
        header="Kattegat Metropolitan Mobility Agency | Standard KMMA-CAP-2027",
        footer="KMMA-CAP-2027-01 | Municipal Electrification Capital Standard",
        producer="LibreOffice 24.2",
    )


def _write_brief(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=False)
    story = [
        Paragraph("KATTEGAT METROPOLITAN MOBILITY AGENCY | EXECUTIVE BOARD BRIEFING NOTE", h2),
        Paragraph("2027 Gothenburg Bus Electrification Cycle &amp; Archive Overview", h1),
        Paragraph("Prepared by: " + PK.PEOPLE["elec"] + " &amp; " + PK.PEOPLE["fare"] + " | Date: 16 January 2027", body),
        Spacer(1, 6),
        Paragraph("1. Capital Allocation Mandate", h2),
        Paragraph(
            "For the 2027 municipal budget year, the Gothenburg Metropolitan Council approved a fixed SEK 420 M "
            "capital envelope for electric bus acquisitions, opportunity chargers, and depot feeder upgrades across "
            "seven priority trunk corridors governed by Standard KMMA-CAP-2027.", body),
        Paragraph("2. Priority Metropolitan Transit Corridors", h2),
        KeepTogether([
            _grid([
                ["Corridor ID", "Corridor Alignment", "Cycle (min)", "Grade (%)", "Depot Zone"],
                ["HAGA-01", "Haga - Linne - Central Station", "54.0", "2.8%", "DEPOT-CENTRUM"],
                ["LIND-02", "Lindholmen - Hisingen Bridge - Eriksberg", "78.0", "4.8%", "DEPOT-HISINGEN"],
                ["MOLO-03", "Molndal - Korsvagen - Sahlgrenska", "60.0", "3.2%", "DEPOT-SYD"],
                ["FRID-04", "Frolunda Torg - Majorna - Jarntorget", "58.0", "3.1%", "DEPOT-VAST"],
                ["ANGE-05", "Angered - Gamlestaden - Nordstan", "64.0", "3.4%", "DEPOT-NORD"],
                ["PART-06", "Partille - Savedalen - Redbergsplatsen", "58.0", "2.9%", "DEPOT-OST"],
                ["TORSL-07", "Torslanda - Biskopsgarden - Volvo Torslanda", "48.0", "2.3%", "DEPOT-ARENDAL"],
            ], [20, 62, 22, 20, 46], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("3. Operational Data Archives Included for the 2027 Appraisal", h2),
        Paragraph(
            "The appraisal package draws on municipal operations archives including: 2026 clock-hour electric-bus "
            "battery telemetry polls, the 2021 through 2026 municipal substation and feeder commissioning log "
            "(recording completed and ongoing civil utility works), 2026 daily automated fare-collection boardings "
            "across payment channels during the off-peak transfer-fare pilot (where legacy gateway rules applied "
            "the 25% transfer discount to smart-card readers), and the 2024 through 2025 regional tariff adjustment "
            "ledger recording channel-level fare and ridership changes.", body),
        Paragraph(
            "The Board requires a single reconciled capital allocation workbook covering corridor relief values, "
            "proportional SEK 420 M allocations, tier designations, uncertainty ranges, and historical model "
            "validation ahead of the February 2027 budget vote.", body),
        Paragraph("Operational contacts: " + PK.PEOPLE["depot"] + " (Depot Operations), " +
                  PK.PEOPLE["econ"] + " (Capital Analytics).", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["brief"]),
        story,
        title="2027 Gothenburg Bus Electrification Cycle Brief",
        author=PK.PEOPLE["elec"],
        subject="Kattegat Metropolitan Mobility Agency 2027 Capital Appraisal Archive",
        created=dt.datetime(2027, 1, 14, 10, 5, 0, tzinfo=CET),
        modified=dt.datetime(2027, 1, 16, 15, 29, 44, tzinfo=CET),
        header="Kattegat Metropolitan Mobility Agency | Board Brief",
        footer="KMMA-BRD-2027-02 | 2027 Fleet Electrification Appraisal",
        producer="LibreOffice 24.2",
    )


def _write_ads(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=False)
    story = [
        Paragraph("KATTEGAT METROPOLITAN MOBILITY AGENCY | COMMERCIAL MEDIA DESK", h2),
        Paragraph("2026 Transit Shelter Digital Signage &amp; Advertising Concession Summary", h1),
        Paragraph("Ref: KMMA-MED-2026-11 | Compiled: 12 January 2027 | Contact: " + PK.PEOPLE["media"], body),
        Spacer(1, 6),
        Paragraph("1. Shelter Concession Inventory and Commercial Yields", h2),
        Paragraph(
            "During 2026, municipal transit-shelter outdoor media concessions generated gross commercial signage "
            "revenue across illuminated bus stops, tram interchanges, and commuter hubs in Greater Gothenburg.", body),
        _grid([
            ["Depot Zone", "Illuminated Shelters", "Digital Displays", "2026 Gross Revenue (SEK k)"],
            ["DEPOT-CENTRUM", "248", "92", "18,420"],
            ["DEPOT-HISINGEN", "194", "54", "11,260"],
            ["DEPOT-SYD", "162", "41", "9,180"],
            ["DEPOT-VAST", "175", "38", "8,940"],
            ["DEPOT-NORD", "140", "29", "6,820"],
            ["DEPOT-OST", "126", "24", "5,910"],
            ["DEPOT-ARENDAL", "98", "18", "4,350"],
        ], [36, 42, 38, 54], cell, hdr),
    ]
    O.build(
        os.path.join(out_dir, FILES["ads"]),
        story,
        title="2026 Transit Shelter Advertising Concession Summary",
        author=PK.PEOPLE["media"],
        subject="Gothenburg Transit Shelter Media Concession Statistics",
        created=dt.datetime(2027, 1, 10, 8, 50, 0, tzinfo=CET),
        modified=dt.datetime(2027, 1, 12, 13, 41, 19, tzinfo=CET),
        header="Kattegat Metropolitan Mobility Agency | Commercial Media Desk",
        footer="KMMA-MED-2026-11 | Transit Shelter Concession Report",
        producer="LibreOffice 24.2",
    )


def write_all(out_dir):
    _write_standard(out_dir)
    _write_brief(out_dir)
    _write_ads(out_dir)
