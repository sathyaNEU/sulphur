#!/usr/bin/env python3
"""task22/generator/docs.py (Architecture 7): Governing standard rs_2027_reliability_standard.pdf
for Red Austral de Transmision S.A., rendered from Word via LibreOffice Writer (officepdf.build).

Pins every WHAT convention (SF1..SF18 and all filed statutory Pinning-list constants) cleanly at
authority. Zero Never-filed terms, zero method hints, zero snake_case column dictionaries, zero
em dashes, zero ANNOUNCE phrasing.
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

import core        # noqa: E402
import officepdf   # noqa: E402
import world as WD  # noqa: E402

PRODUCER = "LibreOffice 24.2"

# Exact literal pins verified by checks.py and verify.py (strictly WHAT, zero Never-filed words, zero em dashes)
LITERAL_RS2027 = {
    "conformation": (
        "All reliability records conform to post-2024 Energy Management System canonical bay identifiers "
        "using the 2024 bay identifier migration table. Where identical operational keys appear across "
        "multiple SCADA export dates, the latest valid export governs; entries marked cancelled test "
        "records are excluded from operational totals."
    ),
    "net_eue": (
        "For each regional transmission zone, 2027 Net Expected Unserved Energy (Net EUE, expressed in "
        "MWh) equals expected 2027 condition-watch substation bay forced-outage MWh plus expected 2027 "
        "transmission corridor forced-outage MWh less expected 2027 deliverable industrial Fast-Frequency-"
        "Response (FFR) firming relief MWh. Technical transmission line losses are settled separately under "
        "the national tariff formula and sit outside RS-2027."
    ),
    "ceiling_rule": (
        "Each transmission zone is certified against a statutory reliability ceiling equal to 40.0 MWh per "
        "TWh of filed 2027 zonal electricity demand (40 ppm Expected Unserved Energy standard). Any zone "
        "whose expected 2027 Net EUE meets or exceeds its statutory ceiling breaches certification and "
        "contracts its full filed 4-hour N-1 contingency standby reserve block (in MWh); any zone strictly "
        "below its statutory ceiling passes certification and contracts 0 MWh. Compliance is evaluated on "
        "expected annual MWh rather than a single stochastic realization."
    ),
    "stream1_scope": (
        "Stream 1 covers expected forced-outage MWh over a fresh 12-month operating cycle starting at "
        "monitoring month 1 on 1 January 2027 (monitoring months 1 through 12, resetting from Day 1 with "
        "no carried-forward 2026 elapsed watch time) across the December 2026 active condition-watch "
        "high-voltage substation bay fleet roster, assuming Automated Condition-Protection Unit (ACPU) "
        "protection is commissioned and active from Day 1 (1 January 2027) on every roster bay. The "
        "December 2026 condition-watch fleet roster is the sole Stream 1 scoring population, distinct "
        "from open 2026 records in the historical watch-spell archive."
    ),
    "stream1_legacy": (
        "In the 2021-2026 condition-watch history, watch spells are tracked on a 12-month monthly "
        "monitoring cycle (month 1 is the entry calendar month through month 12, or December 2026 for "
        "spells still active at year-end). Each bay operates under legacy relay protection through the "
        "calendar month preceding its recorded ACPU commissioning date and under ACPU protection from "
        "its commissioning calendar month onward. Spells ending in an unplanned outage are recorded as "
        "FORCED_TRIP; spells returning to normal operating thresholds without tripping are recorded as "
        "CLEARED_NO_TRIP; spells finishing the 12-month cycle without tripping or clearing are recorded "
        "as CYCLE_END_ACTIVE; spells still open at 31 December 2026 carry status OPEN_ACTIVE with a "
        "blank end date."
    ),
    "stream2_scope": (
        "Stream 2 covers expected 2027 annual forced-outage MWh across all registered high-voltage "
        "transmission corridors evaluated at their 2027 conductor age (2026 registered age plus one year) "
        "and their filed 2027 planned corridor net-load transfer shifts. Annual and planned corridor "
        "net-load shifts are stated in percentage points of corridor thermal rating (for example, +10.0 "
        "denotes a net load increase equal to 10.0 percent of corridor thermal rating)."
    ),
    "stream3_scope": (
        "Stream 3 covers expected 2027 deliverable industrial FFR firming relief MWh exclusively from "
        "facilities active on the December 2026 FFR roster with contractual coverage extending into 2027; "
        "uncontracted 2027 enrollments are outside this certification. Individual FFR contracts expire "
        "at their stated contract end month with no automatic renewal and contribute 0 MWh in any month "
        "after contract expiration."
    ),
    "stream3_telemetry": (
        "The permanent 2021-2026 FFR enrollment register records every historical contract at enrollment "
        "(contracted MW, enrollment month, and contractual end month) and is not retroactively edited. "
        "Monthly settlement telemetry logs active participating facilities each month; once a facility "
        "stops participating or reaches contract expiration, no further monthly telemetry records are "
        "posted for it."
    ),
    "stream3_hours": (
        "Deliverable 2027 FFR firming relief MWh is integrated across all twelve calendar months of 2027 "
        "using the filed 2027 monthly expected N-1 contingency relief hours (summing to 4.00 hours per "
        "year across the winter and summer peak seasons)."
    ),
    "filing_package": (
        "The grid planning system loads a six-row CSV (one row per zone, no portfolio total row) carrying "
        "the three reliability streams in MWh, Net EUE in MWh, the statutory ceiling, certification "
        "status, and contracted standby reserve in MWh, accompanied by a zone reliability spreadsheet and "
        "a committee slide deck opening on the standby reserve call."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle(
        "RA_Body", parent=ss["BodyText"], fontName="Helvetica",
        fontSize=9.2, leading=13.0, spaceAfter=5, textColor=colors.HexColor("#1B2430"),
    )
    h1 = ParagraphStyle(
        "RA_H1", parent=ss["Heading1"], fontName="Helvetica-Bold",
        fontSize=14.0, leading=17.5, spaceBefore=2, spaceAfter=4, textColor=colors.HexColor("#0F2D4A"),
    )
    h2 = ParagraphStyle(
        "RA_H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
        fontSize=10.6, leading=14.0, spaceBefore=9, spaceAfter=3, textColor=colors.HexColor("#0F2D4A"),
    )
    meta = ParagraphStyle(
        "RA_Meta", parent=body, fontSize=8.3, leading=11.4, spaceAfter=2,
        textColor=colors.HexColor("#4B5A6B"),
    )
    cell = ParagraphStyle(
        "RA_Cell", parent=body, fontSize=8.4, leading=10.8, spaceAfter=0,
    )
    hdr = ParagraphStyle(
        "RA_Hdr", parent=cell, fontName="Helvetica-Bold", textColor=colors.HexColor("#0F2D4A"),
    )
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths_mm, cell_style, hdr_style, hdr_bg="#E6EEF5"):
    mm = 72.0 / 25.4
    data = []
    for ri, row in enumerate(rows):
        st = hdr_style if ri == 0 else cell_style
        data.append([Paragraph(str(v), st) for v in row])
    t = Table(data, colWidths=[w * mm for w in widths_mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(hdr_bg)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C5D1DE")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    return t


def write_rs2027_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()

    zone_rows = [
        [
            "Transmission Zone",
            "Filed 2027 Demand (TWh)",
            "Statutory Ceiling at 40 ppm (MWh)",
            "Filed 4-Hour N-1 Standby Block (MWh)",
        ]
    ]
    for i, z in enumerate(WD.ZONES):
        zone_rows.append([
            z,
            f"{core.LOAD_TWH_2027[i]:.1f}",
            f"{int(round(core.CEILING_MWH[i])):,}",
            f"{int(round(core.STANDBY_BLOCK_MWH[i])):,}",
        ])

    stream_rows = [
        ["Reliability Stream", "Responsible Engineering Desk", "Sign in Net EUE", "Unit"],
        ["Stream 1: Condition-watch substation bays (Day-1 ACPU)", f"Substation Protection ({WD.PEOPLE['protection']})", "Positive (+)", "MWh"],
        ["Stream 2: HV transmission corridors (2027 transfer plan)", f"Grid Dispatch ({WD.PEOPLE['dispatch']})", "Positive (+)", "MWh"],
        ["Stream 3: Deliverable industrial FFR firming relief", f"Industrial Flexibility ({WD.PEOPLE['settlements']})", "Deduction (-)", "MWh"],
    ]

    story = [
        Paragraph("RED AUSTRAL DE TRANSMISION S.A.  |  TRANSMISSION RELIABILITY PLANNING", meta),
        Paragraph("Grid Reliability Standard RS-2027", h1),
        Paragraph("2027 Regional Expected Unserved Energy Certification and Mandatory N-1 Standby Reserve", meta),
        Paragraph(
            f"Standard Owner: {WD.PEOPLE['reliability']}, Transmission Reliability Planning  |  "
            "Approved: 19 November 2026  |  Effective: 1 January 2027  |  Edition: 2027.1",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope, Territorial Coverage, and Record Conformation", h2),
        Paragraph(
            "1.1 Scope. This standard governs the 2027 annual reliability certification across Red Austral de "
            "Transmision S.A.'s six regional high-voltage transmission zones: Atacama, Biobio, Coquimbo, "
            "Los Lagos, Maule, and Valparaiso. Historical operational archives close on 31 December 2026 "
            "for the January 2027 certification filing.",
            body,
        ),
        Paragraph("1.2 Governance. Each regional reliability stream is assembled from its dedicated operational record system under single national Chile standard calendar conventions.", body),
        Paragraph("1.3 Record Conformation Rules. " + LITERAL_RS2027["conformation"], body),
        Paragraph("2. Net Expected Unserved Energy and Mandatory Standby Reserve Rule", h2),
        Paragraph("2.1 Net Expected Unserved Energy Identity. " + LITERAL_RS2027["net_eue"], body),
        Paragraph("2.2 Statutory Ceiling and Mandatory N-1 Standby Blocks. " + LITERAL_RS2027["ceiling_rule"], body),
        Paragraph("2.3 Evaluation Basis. Expected annual 2027 MWh is evaluated across all twelve months of calendar year 2027 under filed 2027 operating plans.", body),
        Spacer(1, 3),
        KeepTogether([_grid(zone_rows, [38, 40, 46, 46], cell, hdr)]),
        Spacer(1, 5),
        KeepTogether([_grid(stream_rows, [62, 56, 30, 22], cell, hdr, hdr_bg="#EDF2F7")]),
        Spacer(1, 5),
        Paragraph("3. Stream 1: Condition-Watch HV Substation Bays under Day-1 ACPU", h2),
        Paragraph("3.1 Target Population and Operating Basis. " + LITERAL_RS2027["stream1_scope"], body),
        Paragraph("3.2 Historical Protection Status and Spell Outcomes. " + LITERAL_RS2027["stream1_legacy"], body),
        Paragraph("4. Stream 2: HV Transmission Corridors under the 2027 Transfer Plan", h2),
        Paragraph("4.1 Corridor Population, Age, and Transfer Shifts. " + LITERAL_RS2027["stream2_scope"], body),
        Paragraph("5. Stream 3: Deliverable Industrial FFR Firming Relief", h2),
        Paragraph("5.1 Target Roster and Contractual Maturity Rule. " + LITERAL_RS2027["stream3_scope"], body),
        Paragraph("5.2 Permanent Enrollment Register and Monthly Settlement Telemetry. " + LITERAL_RS2027["stream3_telemetry"], body),
        Paragraph("5.3 Filed 2027 N-1 Contingency Dispatch Schedule. " + LITERAL_RS2027["stream3_hours"], body),
        Paragraph("6. Validation and Compliance Filing Package", h2),
        Paragraph("6.1 Verification and Deliverables. " + LITERAL_RS2027["filing_package"], body),
    ]

    import datetime as dt
    fn, author, created_s, modified_s = WD.CONTAINER_STAMPS["std_pdf"]
    created = dt.datetime.fromisoformat(created_s).replace(tzinfo=dt.timezone(dt.timedelta(hours=-3)))
    modified = dt.datetime.fromisoformat(modified_s).replace(tzinfo=dt.timezone(dt.timedelta(hours=-3)))
    out_path = os.path.join(target_dir, fn)
    officepdf.build(
        out_path,
        story,
        title="Grid Reliability Standard RS-2027",
        author=author,
        subject="2027 regional Expected Unserved Energy certification and N-1 standby reserve standard",
        footer="Red Austral de Transmision S.A.  |  Grid Reliability Standard RS-2027",
        created=created,
        modified=modified,
        producer=PRODUCER,
        page_of=True,
    )
    return out_path


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(tdir, exist_ok=True)
    p = write_rs2027_pdf(tdir)
    print("Wrote", p)
