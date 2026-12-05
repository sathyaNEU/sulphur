"""Generate three authentic operational PDFs for ag_task6/target/ via officepdf.build (zero artificial pins, zero trap hints)."""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402
import pack as PK  # noqa: E402

SGT = dt.timezone(dt.timedelta(hours=8))


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.3, leading=10.6, spaceAfter=2.8)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.2, leading=13.6, spaceAfter=2.0)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.0, leading=11.2,
                            spaceBefore=4.2, spaceAfter=1.6, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=7.9, leading=9.7)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=7.9, leading=9.7)
    else:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.8, spaceAfter=5.0)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.4, leading=15.4, spaceAfter=4.0)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.1, leading=13.2,
                            spaceBefore=7.5, spaceAfter=3.0, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=10.5)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.5, leading=10.5)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def build_all_pdfs(target_dir):
    # 1. Board Investment Review Circular (sipa_cooling_program_board_memo_2027.pdf)
    # Clean business-definition accounting basis (WHAT only, zero SQL checklist, zero analytical cues!)
    body, h1, h2, cell, hdr = _styles(compact=True)
    memo_story = [
        Paragraph("STRAITS INDUSTRIAL PARK AUTHORITY | INVESTMENT REVIEW CIRCULAR SIPA-2027-03", h2),
        Paragraph("2027 Smart Chilled-Water &amp; Pressure Management Program: Rollout Criteria", h1),
        Paragraph(f"Issued by: {PK.PEOPLE['director']} | Date: {PK.AS_OF} | Currency: Singapore Dollars (SGD)", body),
        Spacer(1, 2.5),
        Paragraph("1. Utility Accounting Basis and 2027 Rollout Hurdles", h2),
        Paragraph(
            "1.1 Each of the seven Straits Industrial Park estates (JURONG-W, TUAS-STH, WOODL-IND, CHANG-BIZ, "
            "PUNG-DIG, TAMP-WAF, SELET-AERO) is evaluated for full 2027 estate-wide deployment (complete tenant "
            "valve adoption and full active balancing dispatch) on annual net utility savings in SGD millions per year "
            "under the gazetted 2027 industrial tariff schedule (sipa_2027_tariff_and_dr_schedule.xlsx). Annual net "
            "utility savings equal: (a) full-rollout district chilled-water commodity savings across each estate's "
            "active metered tenants at the gazetted commodity tariff, minus (b) total full-deployment central chiller "
            "plant bypass electricity penalty above zero-bypass operating baseline applied to baseline annual central "
            "plant chilled-water output at the gazetted plant electricity tariff, plus (c) net annual coincident-peak "
            "electricity demand savings across 12 months on registered 2027 EMA peak curtailment capacity (RT), "
            "reflecting central chiller substation peak reduction net of tenant backup DX electricity draw over the "
            "daily EMA peak window, priced at the gazetted EMA demand and interruptible-load capacity rate.", body),
        KeepTogether([
            Paragraph("1.2 Estates are assigned independently to 2027 rollout tiers using inclusive lower hurdles:", body),
            _grid([
                ["2027 Estate Rollout Decision", "Annual Net Utility Savings (SGD M/yr)", "Capital Deployment Mandate"],
                ["Full Estate Expansion", "SGD 4.50 M or more", "Deploy smart valve &amp; pressure management estate-wide in 2027"],
                ["Targeted Sub-Loop Pilot", "SGD 2.50 M to under SGD 4.50 M", "Fund bounded sub-loop optimization and monitor hydraulics"],
                ["Hold at Current Tariff", "Under SGD 2.50 M", "Defer retrofit capital and retain existing tariff terms"],
            ], [46, 52, 72], cell, hdr),
        ]),
        Paragraph("2. Register Conventions and Reporting Scope", h2),
        Paragraph(
            "2.1 Tariff and Register Conventions: All valuations rest on gazetted 2027 schedule terms rather than "
            "preliminary 2026 working drafts, with pre-2026 park identifiers reconciled to current estate codes and "
            "all metered electric energy expressed consistently in kWh across consistent calendar dates.", body),
        Paragraph(
            "2.2 Required Portfolio Totals and Key Drivers: Report combined annual net utility savings for the "
            "Full Estate Expansion group, Targeted Sub-Loop Pilot group, and full seven-estate portfolio, along with "
            "Jurong West commodity savings, the Woodlands plus Changi minus Tuas South bypass plant electricity "
            "penalty spread, and Tampines Wafer net coincident-peak demand savings, accompanied by estimation "
            "uncertainty ranges and 2026 empirical validation checks.", body),
        Paragraph("3. Required Investment Review Deliverables", h2),
        Paragraph(
            "3.1 Board Presentation Deck (sipa_district_cooling_evaluation_2027.pptx): Summarize estate rollout calls, "
            "three-stream savings breakdown with uncertainty ranges, key estate drivers, and 2026 validation checks.", body),
        Paragraph(
            "3.2 Excel Valuation Model (sipa_cooling_valuation_model_2027.xlsx): Live Excel formulas reconciling all "
            "seven estates, Jurong West commodity savings, Woodlands and Changi versus Tuas South bypass electricity "
            "spread, Tampines Wafer net coincident-peak savings, group and portfolio totals, and 2026 validation.", body),
    ]
    O.build(
        os.path.join(target_dir, "sipa_cooling_program_board_memo_2027.pdf"),
        memo_story,
        title="2027 Smart Chilled-Water and Pressure Management Program Rollout Criteria",
        author=PK.PEOPLE["director"],
        subject="Straits Industrial Park Authority 2027 District Cooling Investment Review",
        created=dt.datetime(2027, 1, 15, 11, 20, 0, tzinfo=SGT),
        modified=dt.datetime(2027, 1, 17, 9, 30, 0, tzinfo=SGT),
        header="Straits Industrial Park Authority | Circular SIPA-2027-03",
        footer="SIPA-2027-03 | 2027 District Cooling Investment Review",
        producer="LibreOffice 24.2",
    )

    # 2. Routine District Cooling Operations & Metering Note (authentic engineering prose, no file manifest, no RCT jargon)
    body2, h12, h22, cell2, hdr2 = _styles(compact=False)
    ops_story = [
        Paragraph("STRAITS INDUSTRIAL PARK AUTHORITY | UTILITIES ENGINEERING DIVISION", h22),
        Paragraph("District Cooling Network Metering &amp; Pilot Operations Note", h12),
        Paragraph(f"Prepared by: {PK.PEOPLE['plant_eng']} &amp; {PK.PEOPLE['metering']} | Date: 16 January 2027", body2),
        Spacer(1, 5),
        Paragraph("1. Smart Balancing Valve Deployment and Tenant Chilled-Water Metering", h22),
        Paragraph(
            "During 2026, SIPA offered smart differential-pressure balancing valves across all seven industrial parks "
            "through a phased priority grant queue alongside regular tenant applications. Installation timing varied "
            "with factory maintenance shutdowns: several priority-wave factories deferred retrofit while a portion of "
            "standard-queue factories proceeded early on internal capital budgets. Weekly chilled-water billing meters "
            "across active estate factories and estate ambient wet-bulb readings span the 52-week window from July 2025 "
            "through June 2026, following the January 2026 billing system identifier migration.", body2),
        Paragraph("2. Central Plant Hydraulics, Relief Valves, and EMA Peak Curtailment Metering", h22),
        Paragraph(
            "Each industrial park's central chilled-water plant logs daily net cooling output, wholesale plant "
            "electricity consumption, loop differential pressure, daily active balancing valve dispatch share, and "
            "central chiller substation peak electrical demand. Field technicians separately carry out periodic "
            "inspection checks on distribution loop bypass relief valves. Under Singapore's EMA demand-response "
            "dispatch schedule, afternoon chilled-water curtailment events operate across the daily four-hour peak "
            "window from 14:00 to 18:00 SGT, logged as average curtailed cooling load in refrigeration tons (RT). "
            "Central plant substation meters record central chiller plant electrical demand only; industrial tenants' "
            "rooftop supplemental direct-expansion (DX) backup chillers are separately sub-metered on staggered "
            "14-day billing cycles starting in mid-January (with early-year Woodlands and Changi subbills recorded "
            "in MWh prior to a meter-unit standardization update).", body2),
        Paragraph(f"Engineering Contacts: {PK.PEOPLE['econ_lead']} (Utility Economics), {PK.PEOPLE['grid_mgr']} (EMA Grid Interface).", body2),
    ]
    O.build(
        os.path.join(target_dir, "district_cooling_network_ops_note.pdf"),
        ops_story,
        title="District Cooling Network Metering and Pilot Operations Note",
        author=PK.PEOPLE["plant_eng"],
        subject="SIPA Chilled-Water Metering, Bypass Hydraulics, and EMA Curtailment Operations",
        created=dt.datetime(2027, 1, 14, 15, 5, 0, tzinfo=SGT),
        modified=dt.datetime(2027, 1, 16, 14, 10, 0, tzinfo=SGT),
        header="Straits Industrial Park Authority | Utilities Engineering",
        footer="UE-OPS-2027-02 | District Cooling Metering & Operations Note",
        producer="LibreOffice 24.2",
    )

    # 3. Distractor PDF: rooftop_solar_lease_notice_2026.pdf
    dist_story = [
        Paragraph("STRAITS INDUSTRIAL PARK AUTHORITY | INDUSTRIAL FACILITIES OFFICE", h22),
        Paragraph("2026 Industrial Rooftop Solar Photovoltaic Lease Summary", h12),
        Paragraph(f"Prepared by: {PK.PEOPLE['facilities']} | Date: 13 January 2027", body2),
        Spacer(1, 5),
        Paragraph("1. Third-Party Rooftop PV Concession Status", h22),
        Paragraph(
            "Third-party solar developers maintain rooftop photovoltaic arrays across standard factory blocks under "
            "20-year roof-space concession leases settled separately from district cooling tariffs. Total installed "
            "rooftop capacity reached 41.8 MWp across 118 factory roofs during calendar year 2026.", body2),
        _grid([
            ["Industrial Park", "Leased Roofs", "Installed Capacity (MWp)", "Annual Roof Lease (SGD k)"],
            ["Jurong West", "28", "10.4", "624"],
            ["Tuas South", "24", "9.6", "576"],
            ["Woodlands Industrial", "22", "7.8", "468"],
            ["Changi Business Park", "19", "6.2", "372"],
            ["Seletar Aerospace", "25", "7.8", "468"],
        ], [50, 36, 44, 40], cell2, hdr2),
    ]
    O.build(
        os.path.join(target_dir, "rooftop_solar_lease_notice_2026.pdf"),
        dist_story,
        title="2026 Industrial Rooftop Solar Photovoltaic Lease Summary",
        author=PK.PEOPLE["facilities"],
        subject="SIPA Third-Party Rooftop Solar Concession Statistics",
        created=dt.datetime(2027, 1, 11, 10, 15, 0, tzinfo=SGT),
        modified=dt.datetime(2027, 1, 13, 12, 15, 0, tzinfo=SGT),
        header="Straits Industrial Park Authority | Industrial Facilities Office",
        footer="IFO-SOL-2026-08 | Rooftop Solar Lease Summary",
        producer="LibreOffice 24.2",
    )
