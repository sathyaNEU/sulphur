"""Generate three clean 1-page operational PDFs for ag_task5/target/ via officepdf.build (zero artificial pins, zero trap hints)."""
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

AEDT = dt.timezone(dt.timedelta(hours=11))


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.4, leading=10.8, spaceAfter=3.0)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.4, leading=13.8, spaceAfter=2.2)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.1, leading=11.4,
                            spaceBefore=4.5, spaceAfter=1.8, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.0, leading=9.8)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.0, leading=9.8)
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
    # 1. Operational planning brief (tasman_rail_2027_roster_brief.pdf) - natural Victorian rail brief, zero artificial multipliers!
    body, h1, h2, cell, hdr = _styles(compact=True)
    brief_story = [
        Paragraph("TASMAN RAIL OPERATIONS CONTROL | OPERATIONS PLANNING CIRCULAR OC-2027-04", h2),
        Paragraph("Tasman Rail Operations Control: 2027 Signalling Workload &amp; Roster Review", h1),
        Paragraph(f"Prepared by: {PK.PEOPLE['director']} | Issued: {PK.AS_OF} | Authority: Victorian Rail Safety Notice VRSN-14", body),
        Spacer(1, 3),
        Paragraph("1. Statutory Safety Threshold and 2027 Desk Intervention Tiers", h2),
        Paragraph(
            "1.1 Under Victorian Rail Safety Notice VRSN-14, every Priority-1 signalling alarm across Tasman Rail's "
            "seven Victorian train-control desks must be acknowledged by a human signaller within 15.0 seconds. "
            "For the 2027 timetable roster review, each desk is evaluated on its expected total 2027 human-caused "
            "Priority-1 alarm overrun rate (&gt; 15.0 s) per 1,000 active dispatch hours, equal to the exhaustive "
            "sum of overruns across its three mutually exclusive operating windows: steady single-desk control, "
            "amalgamated overnight console blocks, and shift-handover transitions.", body),
        KeepTogether([
            Paragraph("1.2 Desks are classified independently using inclusive lower thresholds:", body),
            _grid([
                ["2027 Desk Classification", "Threshold (Overruns / 1,000 Active Hrs)", "Operational Action"],
                ["Console Split &amp; Roster Redesign", "18.0 or more", "Split desk console workload and redesign 2027 shift lines"],
                ["Targeted Roster Stagger", "11.0 to under 18.0", "Stagger peak relief handovers and monitor quarterly"],
                ["Routine Monitoring", "Under 11.0", "Retain existing console staffing under standard safety audit"],
            ], [48, 52, 70], cell, hdr),
        ]),
        Paragraph("2. Population, Conformance, and Network Filing Definitions", h2),
        Paragraph(
            "2.1 Population: All seven Victorian train-control desks listed with plan_status = APPROVED in "
            "timetable_2027_roster_plan.xlsx (MEL-EAST, MEL-WEST, GEEL-COR, BEND-LIN, BALL-COR, GIPP-REG, ALBU-FRT). "
            "Exclude superseded DRAFT_REV1 timetable rows.", body),
        Paragraph(
            "2.2 Register Conformance: Reconcile legacy Q1 V/Line desk codes (VL-E1 through VL-AF) via "
            "desk_code_crosswalk.csv, normalize mixed Australian DD/MM/YYYY and ISO YYYY-MM-DD dates, and convert "
            "millisecond gateway latency logs to seconds (divide by 1,000).", body),
        Paragraph(
            "2.3 Cohort and Network Totals: Each desk's annual 2027 human overruns equal its total overrun rate "
            "multiplied by approved 2027 active dispatch hours (in thousands). The full-network rate is total "
            "annual human overruns divided by total approved active dispatch hours. The Console Split group "
            "summary reports the unweighted mean rate and combined annual overruns across all desks classified "
            "into Console Split &amp; Roster Redesign. Uncertainty ranges report cross-specification estimation "
            "sensitivity across defensible modeling specifications.", body),
        Paragraph("3. Required Planning Deliverables", h2),
        Paragraph(
            "3.1 Desk Summary CSV (tasman_control_fatigue_summary_2027.csv): Columns desk_id, corridor_name, "
            "steady_single_desk_rate, night_amalgamation_rate, handover_rotation_rate, total_overrun_rate_2027, "
            "band_low, band_high, annual_overruns_2027, and intervention_tier.", body),
        Paragraph(
            "3.2 Reconciliation Workbook (tasman_control_fatigue_reconciliation_2027.xlsx): Live Excel formulas "
            "reconciling all seven desks, Bendigo steady single-desk overruns, Ballarat night-amalgamation burden, "
            "Gippsland shift-handover overruns, Split group and full-network totals, uncertainty ranges, and "
            "2026 operational diagnostic checks.", body),
    ]
    O.build(
        os.path.join(target_dir, "tasman_rail_2027_roster_brief.pdf"),
        brief_story,
        title="Tasman Rail 2027 Signalling Workload and Roster Review",
        author=PK.PEOPLE["director"],
        subject="Victorian Rail Safety Notice VRSN-14 2027 Control Desk Workload Review",
        created=dt.datetime(2027, 1, 14, 10, 15, 0, tzinfo=AEDT),
        modified=dt.datetime(2027, 1, 16, 9, 50, 0, tzinfo=AEDT),
        header="Tasman Rail Operations Control | Circular OC-2027-04",
        footer="OC-2027-04 | 2027 Signalling Workload & Roster Review",
        producer="LibreOffice 24.2",
    )

    # 2. Routine SCADA & Control Room Systems Architecture Note (neutral production facts, zero math hints!)
    body2, h12, h22, cell2, hdr2 = _styles(compact=False)
    ops_story = [
        Paragraph("TASMAN RAIL OPERATIONS CONTROL | CONTROL SYSTEMS ENGINEERING", h22),
        Paragraph("Control Room SCADA Architecture &amp; Telemetry Handover Note", h12),
        Paragraph(f"Prepared by: {PK.PEOPLE['scada_lead']} &amp; {PK.PEOPLE['roster_mgr']} | Date: 15 January 2027", body2),
        Spacer(1, 5),
        Paragraph("1. SCADA Concentrator Topology and Onboard ATP Logging", h22),
        Paragraph(
            "Priority-1 trackside signalling alarms route from field interlockings through three regional SCADA "
            "concentrators (GW-METRO-1, GW-REG-WEST, GW-REG-EAST) before displaying at train-control consoles. "
            "Weekly concentrator health pings and gateway burst utilization metrics are archived in "
            "scada_gateway_diagnostics_2026.json. During Week 28 of 2026, Geelong Interurban signalling traffic "
            "was cut over between regional and metropolitan concentrators as recorded in "
            "console_topology_amalgamations_2026.xlsx. Independently, onboard Automatic Train Protection (ATP) "
            "units log elapsed human acknowledgement time whenever a locomotive approaches a restrictive aspect "
            "for more than 9.5 seconds.", body2),
        Paragraph("2. Overnight Console Amalgamations and Shift Handover Records", h22),
        Paragraph(
            "During overnight low-frequency windows, two or three adjacent desks are amalgamated onto a single "
            "shared wing console. Overrun counts in night_console_amalgamation_log_2026.csv are recorded at the "
            "combined wing-console level, while individual pairing rosters and night train counts are archived "
            "in console_topology_amalgamations_2026.xlsx. Shift handovers across daytime (DAY_0600), afternoon "
            "(AFTERNOON_1400), and night (NIGHT_2200) bands are logged per operator in roster_shift_chains_2026.csv, "
            "distinguishing regular relief from cross-desk swap cover.", body2),
        Paragraph(f"Engineering Contacts: {PK.PEOPLE['hf_lead']} (Human Factors), {PK.PEOPLE['atp_analyst']} (ATP Telemetry).", body2),
    ]
    O.build(
        os.path.join(target_dir, "scada_architecture_ops_note.pdf"),
        ops_story,
        title="Control Room SCADA Architecture and Telemetry Handover Note",
        author=PK.PEOPLE["scada_lead"],
        subject="Tasman Rail SCADA Concentrator Topology and Roster Logging",
        created=dt.datetime(2027, 1, 13, 14, 20, 0, tzinfo=AEDT),
        modified=dt.datetime(2027, 1, 15, 11, 5, 0, tzinfo=AEDT),
        header="Tasman Rail Operations Control | Control Systems Engineering",
        footer="CSE-NOTE-2027-01 | SCADA & Telemetry Handover Note",
        producer="LibreOffice 24.2",
    )

    # 3. Distractor PDF: passenger_kiosk_feedback_2026.pdf (clean 1-page commuter amenity note)
    dist_story = [
        Paragraph("TASMAN RAIL CUSTOMER EXPERIENCE | STATION AMENITIES UNIT", h22),
        Paragraph("Regional Station Kiosk &amp; Commuter Amenity Survey 2026", h12),
        Paragraph(f"Compiled by: {PK.PEOPLE['superintendent']} | Date: 13 January 2027", body2),
        Spacer(1, 5),
        Paragraph("1. Summary of Station Retail and Platform Seating Feedback", h22),
        Paragraph(
            "Across 4,210 commuter responses collected at Southern Cross, Geelong, Bendigo, Ballarat, and "
            "Traralgon stations during 2026, overall platform cleanliness scored 4.1 out of 5.0 and morning "
            "coffee kiosk queuing satisfaction averaged 3.8 out of 5.0. Commuters requested additional "
            "undercover bicycle lockers at Ballarat and Bendigo prior to winter 2027.", body2),
        _grid([
            ["Station Hub", "Survey Responses", "Seating Score (/5)", "Kiosk Score (/5)"],
            ["Southern Cross", "1,480", "4.0", "3.9"],
            ["Geelong", "890", "4.2", "3.8"],
            ["Bendigo", "640", "4.1", "3.7"],
            ["Ballarat", "690", "3.9", "3.8"],
            ["Traralgon", "510", "4.3", "4.0"],
        ], [50, 42, 39, 39], cell2, hdr2),
    ]
    O.build(
        os.path.join(target_dir, "passenger_kiosk_feedback_2026.pdf"),
        dist_story,
        title="Regional Station Kiosk and Commuter Amenity Survey 2026",
        author=PK.PEOPLE["superintendent"],
        subject="2026 Victorian Station Retail and Commuter Satisfaction Results",
        created=dt.datetime(2027, 1, 11, 9, 10, 0, tzinfo=AEDT),
        modified=dt.datetime(2027, 1, 13, 12, 40, 0, tzinfo=AEDT),
        header="Tasman Rail Customer Experience | Station Amenities Unit",
        footer="CE-SURV-2026-09 | Regional Commuter Amenity Survey",
        producer="LibreOffice 24.2",
    )
