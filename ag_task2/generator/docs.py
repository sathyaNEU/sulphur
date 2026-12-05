"""Export the three PDF documents in ag_task2/target/ via LibreOffice Writer (officepdf.build):
1. steiermark_register_standard_2027.pdf - Governing Standard STMK-REG-2027 (clean 1-page typography,
   pins identity, definitions, grant thresholds, cross-specification band definition, and CSV schema;
   zero raw LaTeX/ASCII math and zero hints on econometric estimators).
2. styria_enterprise_register_brief_2026.pdf - Provincial statistical context brief (authentic governance,
   accurate Styria NUTS-3 codes, and annual cross-register QA audit tables).
3. commercial_vehicle_fleet_report_2026.pdf - Unlabelled domain distractor (distinct transport author).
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
    "standard": "steiermark_register_standard_2027.pdf",
    "brief": "styria_enterprise_register_brief_2026.pdf",
    "fleet": "commercial_vehicle_fleet_report_2026.pdf",
}


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.0, spaceAfter=3.2)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.6, leading=14.2, spaceAfter=2.5)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.3, leading=11.8,
                            spaceBefore=5.0, spaceAfter=2.0, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.2, leading=10.0)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.2, leading=10.0)
    else:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.0, spaceAfter=5)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.8, leading=16.0, spaceAfter=4)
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
        Paragraph("LANDESAMT STEIERMARK-NORD | STATISTISCHES REGISTERWESEN", h2),
        Paragraph("Official Register Standard STMK-REG-2027: Conformed Active Enterprise Count &amp; Municipal Grant Tiers", h1),
        Paragraph("Document Ref: STMK-REG-2027-01 | Issued: 20 November 2026 | Reference Cut-Off: 18 January 2027", body),
        Spacer(1, 3),
        Paragraph("1. Scope and Territorial Coverage", h2),
        Paragraph(
            "1.1 This standard governs the annual 2027 Official Active Enterprise Register conformation and "
            "Municipal Economic Grant Tier assignment across all seven statistical districts of Landesamt "
            "Steiermark-Nord: GRAZ-ST, LEOB-MT, BRUC-MZ, MURT-OB, LIEZ-EN, WEIZ-OS, and HART-FU.", body),
        Paragraph(
            "1.2 Conformed counts reconcile the 2026 Commercial Court Register, the 2026 Partial Area-Frame Field "
            "Canvass, cross-register Municipal Trade-License linkage records, and Social Security Payroll Spell "
            "histories (2022 through 2026) carried forward to calendar-year 2027.", body),
        Paragraph("2. Official Active Enterprise Register Identity", h2),
        Paragraph(
            "2.0 For each statistical district, the 2027 Official Active Enterprise Count equals the district's "
            "2027 Surviving Registered Enterprises minus True Cross-Register Duplicates Removed plus Expected "
            "2027 Dormant Payroll Reactivations.", body),
        Paragraph(
            "2.1 Surviving Registered Enterprises: Covers all active year-end 2026 Commercial Court filings across "
            "incorporation ages 0 through 24 years aged one full calendar year into 2027 and surviving silent-exit "
            "attrition, plus the district's projected 2027 new incorporations filed in the 2027 provincial outlook. "
            "Newly incorporated enterprises entering in 2027 are active by definition. Regional Surviving Registered "
            "Enterprises is the sum across all seven districts.", body),
        Paragraph(
            "2.2 True Cross-Register Duplicates Removed: Equals all verified national-ID (FB_NR) cross-register "
            "duplicate pairs plus the true duplicate count among unkeyed cross-register candidate pairs matching "
            "on surname, trade sector, and postal prefix. Regional True Duplicates Removed is the sum across all "
            "seven districts.", body),
        Paragraph(
            "2.3 Expected 2027 Dormant Payroll Reactivations: Equals the expected count of year-end 2026 temporarily "
            "dormant payroll enterprises returning to active payroll during 2027 under each district's 2027 macro "
            "demand growth outlook. Regional Reactivated Enterprises is the sum across all seven districts.", body),
        Paragraph("3. Administrative Frame Conformance", h2),
        Paragraph(
            "3.1 Where administrative extracts retain legacy district identifiers (ST-01 through ST-07), records "
            "must be mapped to canonical seven-district codes using the official district crosswalk. Where mid-year "
            "draft amendment rows appear alongside year-end snapshots, only ACTIVE year-end records apply.", body),
        Paragraph("4. 2027 Municipal Economic Grant Tiers", h2),
        KeepTogether([
            Paragraph("4.1 Each district is assigned independently to one of three municipal economic grant tiers "
                      "based on its 2027 Official Active Enterprise Count (inclusive lower bounds):", body),
            _grid([
                ["Municipal Grant Tier", "2027 Active Enterprises", "Appropriation Action"],
                ["Expansion Grant Tier", "10,000 or more", "Full expansion infrastructure & enterprise-hub appropriation"],
                ["Maintenance Grant Tier", "7,000 to under 10,000", "Baseline municipal business-services renewal"],
                ["Consolidation Grant Tier", "Under 7,000", "Shared regional service-center consolidation allocation"],
            ], [44, 42, 84], cell, hdr),
        ]),
        Spacer(1, 3),
        Paragraph("5. Central Register Portal Filing Schema", h2),
        Paragraph(
            "5.1 The district-level CSV upload for the Landesamt Central Register Portal must contain one row per "
            "district with columns: district_id, surviving_registered_2027, true_duplicates_removed, "
            "reactivated_enterprises_2027, official_active_enterprises_2027, count_band_low, count_band_high, "
            "grant_tier. Under this filing standard, count_band_low and count_band_high report the cross-specification "
            "estimation sensitivity envelope across defensible survival, deduplication, and reactivation model "
            "specifications. Accompanying workbook summary tabs must report each district's active count and range, "
            "the three regional components, Net Deduplicated Survivors, Expansion-Tier Subtotal, and Total Official "
            "Active Enterprises.", body),
        Paragraph(
            "Issued by: " + PK.PEOPLE["director"] + ", Director of Business Registers, and " + PK.PEOPLE["method"] +
            ", Chief Statistical Methodologist, " + PK.ORG + ".", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["standard"]),
        story,
        title="Official Register Standard STMK-REG-2027",
        author=PK.PEOPLE["director"],
        subject="2027 Styrian Active Enterprise Register Conformation and Grant Tier Standard",
        created=dt.datetime(2026, 11, 18, 9, 30, 0, tzinfo=CET),
        modified=dt.datetime(2026, 11, 20, 15, 14, 22, tzinfo=CET),
        header="Landesamt Steiermark-Nord | Standard STMK-REG-2027",
        footer="STMK-REG-2027-01 | Official Statistical Business Register Standard",
        producer="LibreOffice 24.2",
    )


def _write_brief(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=False)
    story = [
        Paragraph("LANDESAMT STEIERMARK-NORD | PROVINCIAL STATISTICAL BULLETIN", h2),
        Paragraph("Styrian Business Register Production Cycle &amp; 2027 Budget Appropriation Calendar", h1),
        Paragraph("Prepared by: " + PK.PEOPLE["grants"] + " &amp; " + PK.PEOPLE["audit"] + " | Date: 11 January 2027", body),
        Spacer(1, 6),
        Paragraph("1. Provincial Appropriation Context", h2),
        Paragraph(
            "Under the Styrian Municipal Economic Promotion Act, annual regional infrastructure and enterprise-hub "
            "grants are allocated across the seven northern and eastern statistical districts according to the "
            "certified Official Active Enterprise Register published each February by Landesamt Steiermark-Nord.", body),
        Paragraph("2. Statistical Districts and Territorial Profiles", h2),
        KeepTogether([
            _grid([
                ["District ID", "District Territory", "NUTS-3 Ref", "Economic Profile"],
                ["GRAZ-ST", "Graz-Stadt &amp; Umgebung", "AT221", "Urban services, ICT, software &amp; professional offices"],
                ["LEOB-MT", "Leoben &amp; Murtal-Ost", "AT223", "Materials engineering, shared trade parks &amp; family trades"],
                ["BRUC-MZ", "Bruck-Muerzzuschlag", "AT223-E", "Metalworking, forestry logistics &amp; mid-sized crafts"],
                ["MURT-OB", "Murau &amp; Obersteiermark-West", "AT226", "Timber processing, traditional manufacturing &amp; retail"],
                ["LIEZ-EN", "Liezen &amp; Ennstal", "AT222", "Alpine seasonal hospitality, winter/summer tourism &amp; construction"],
                ["WEIZ-OS", "Weiz &amp; Oststeiermark", "AT224", "Electromechanical supply chain &amp; agro-industrial crafts"],
                ["HART-FU", "Hartberg-Fuerstenfeld", "AT224-E", "Rural commerce, spa services &amp; small regional workshops"],
            ], [22, 46, 22, 80], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("3. Annual Register Production Inputs &amp; Governance Milestones", h2),
        Paragraph(
            "Each annual production cycle combines the year-end Commercial Court extract, the municipal area-frame "
            "field canvass, the three standard cross-register record-linkage quality-assurance files (verified "
            "national-ID pairs, unkeyed candidate match pairs, and unlinked distinct-pair audit samples), and the "
            "longitudinal social-security payroll transition archive.", body),
        Paragraph(
            "The final conformed enterprise table, analytical reconciliation workbook, and executive grant-tier "
            "briefing must clear internal quality audit under Standard STMK-REG-2027 prior to transmission to "
            "the Styrian Provincial Budget Inspectorate on 1 February 2027.", body),
        Paragraph("Contacts: " + PK.PEOPLE["etl"] + " (Data Integration), " + PK.PEOPLE["field"] + " (Field Canvass).", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["brief"]),
        story,
        title="Styrian Business Register Production Cycle 2027",
        author=PK.PEOPLE["grants"],
        subject="Provincial Budget Appropriation Calendar and Territorial Overview",
        created=dt.datetime(2027, 1, 9, 10, 12, 0, tzinfo=CET),
        modified=dt.datetime(2027, 1, 11, 14, 38, 19, tzinfo=CET),
        header="Landesamt Steiermark-Nord | Provincial Statistical Bulletin",
        footer="STMK-BUL-2027-01 | Enterprise Register Production Cycle",
        producer="LibreOffice 24.2",
    )


def _write_fleet(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=False)
    story = [
        Paragraph("LANDESAMT STEIERMARK-NORD | TRANSPORT &amp; MOBILITY DESK", h2),
        Paragraph("2026 Provincial Commercial Vehicle Fleet Registration Summary", h1),
        Paragraph("Ref: STMK-TRN-2026-09 | Year-End Fleet Census: 31 December 2026 | Contact: " + PK.PEOPLE["transport"], body),
        Spacer(1, 6),
        Paragraph("1. Registered Heavy &amp; Light Commercial Vehicles", h2),
        Paragraph(
            "This bulletin tabulates licensed commercial delivery vans (Class N1) and heavy freight tractors "
            "(Class N2/N3) registered to corporate and municipal fleet operators across northern and eastern Styria "
            "during 2026 for regional road-maintenance planning.", body),
        _grid([
            ["District ID", "Light Commercial (N1)", "Heavy Freight (N2/N3)", "Electric Share (%)"],
            ["GRAZ-ST", "18,420", "3,115", "11.4%"],
            ["LEOB-MT", "7,640", "2,480", "6.2%"],
            ["BRUC-MZ", "6,890", "1,940", "5.8%"],
            ["MURT-OB", "5,410", "1,620", "4.9%"],
            ["LIEZ-EN", "7,120", "1,850", "5.5%"],
            ["WEIZ-OS", "6,950", "1,710", "6.7%"],
            ["HART-FU", "5,180", "1,390", "5.1%"],
        ], [30, 46, 46, 48], cell, hdr),
    ]
    O.build(
        os.path.join(out_dir, FILES["fleet"]),
        story,
        title="2026 Provincial Commercial Vehicle Fleet Summary",
        author=PK.PEOPLE["transport"],
        subject="2026 Styrian Commercial Fleet Registrations",
        created=dt.datetime(2027, 1, 5, 8, 45, 0, tzinfo=CET),
        modified=dt.datetime(2027, 1, 6, 11, 20, 33, tzinfo=CET),
        header="Landesamt Steiermark-Nord | Transport & Mobility Desk",
        footer="STMK-TRN-2026-09 | Commercial Vehicle Statistics",
        producer="LibreOffice 24.2",
    )


def write_all(out_dir):
    _write_standard(out_dir)
    _write_brief(out_dir)
    _write_fleet(out_dir)
