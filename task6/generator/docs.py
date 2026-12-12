#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 15): Governing narrative documents for
Danube Industrial Systems Mutual GmbH (Linz & Vienna, Austria; EUR; FY2028):
  1. danube_fy2028_underwriting_basis.pdf (2-page basis via officepdf.py / LibreOffice Writer)
  2. trustees_treaty_briefing_note_dec2026.docx (briefing note via postprocess.normalize_docx)

States every WHAT definition and every factual operational provenance condition (unit register
continuous coverage including unvisited units, independent random rotation of preliminary appraisal
worksheet editions WS_1/WS_2/WS_3, standardized 365-day FY2028 servicing + non-service SLA excess
scope) with ZERO statistical method names, ZERO bias/anchoring hints, ZERO em/en dashes.
"""
import os
import sys

from docx import Document
from docx.shared import Mm, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf as O     # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE

# Exact literal WHAT and operational provenance pins (zero statistical methods or bias hints)
LITERAL = {
    "scope": (
        "This underwriting basis governs the FY2028 (1 July 2027 to 30 June 2028) reliability "
        "loss assessment and treaty retention placement across Danube Industrial Systems Mutual "
        "GmbH's seven Austrian industrial process-equipment classes: Hydraulic Actuators, "
        "Switchgear Breakers, Cryogenic Valves, Optical Encoders, Centrifugal Pumps, Compressor "
        "Trains, and Pressure Manifolds."
    ),
    "hygiene": (
        "Historical engineering and claims archives close on 31 December 2026 (1,096 calendar "
        "days from 1 January 2024 through 31 December 2026). Routine duplicate batch ingestion "
        "rows in diagnostic inspection logs and preliminary field appraisal exports are removed "
        "once on primary record identifiers (visit_id and claim_id) after standardizing text "
        "spacing; voided duplicate operational event rows marked record_status = VOID_DUP in "
        "unit_disruption_events_2024_2026.csv are excluded. All FY2028 servicing schedules use "
        "exclusively the Board-ratified revision_date = 2026-12-10 rows in "
        "fy2028_servicing_timetable.csv and exclude the superseded 2026-09-18 preliminary "
        "revision."
    ),
    "tiers": (
        "Each equipment class is evaluated independently on its unrounded projected FY2028 "
        "expected composite reliability loss burden L_g (EUR thousands per 1,000 active "
        "unit-years) against two treaty retention boundaries: classes strictly below EUR 265.0 "
        "thousand are assigned Retain (Self-Insure); classes at least EUR 265.0 thousand and "
        "strictly below EUR 365.0 thousand are assigned Co-Insure (50% Quota Share); and classes "
        "at or above EUR 365.0 thousand are assigned Cede (Full Reinsurance)."
    ),
    "step1": (
        "Continuous-Time Degraded-State Occupancy Rate (R1, per 1,000 active unit-days) measures "
        "the expected proportion of active operating time across 2024 to 2026 during which an "
        "insured unit operates in DEGRADED condition. All equipment units listed in "
        "installed_unit_register.csv operate continuously throughout the 1,096-day observation "
        "horizon from 1 January 2024 through 31 December 2026 while "
        "field_diagnostic_inspections_2024_2026.csv records irregular event-driven and scheduled "
        "field diagnostic visits logging instantaneous NORMAL or DEGRADED status; active "
        "registered units with zero logged inspections remain in the evaluated population."
    ),
    "step2": (
        "Underlying Severe Repair-Claim Tail Exceedance Rate (R2, per 1,000 claims) measures "
        "each equipment class's underlying share of field repair claims whose true repair "
        "severity exceeds EUR 85,000 (EUR 85.0 thousand). The archive "
        "field_appraisal_brackets_2024_2026.csv records preliminary bracketed field adjuster "
        "appraisals rather than finalized settlement invoices. At initial claim intake, central "
        "intake assigns every incoming claim independently of claim attributes and class "
        "severity to one of three printed appraisal worksheet editions (WS_1, WS_2, WS_3) logged "
        "in intake_worksheet_assignments.csv whose opening printed reference amounts appear in "
        "worksheet_reference_schedule.csv. R2 targets each class's underlying claim-severity "
        "exceedance above EUR 85,000 independent of worksheet edition assignment."
    ),
    "step3": (
        "FY2028 Expected Annual SLA-Breach Excess Disruption Hours (R3, hours per fleet-block "
        "per year) measures expected annual cumulative daily disruption hours strictly exceeding "
        "the 2.0-hour daily operational SLA tolerance, evaluated on a steady-state annual "
        "run-rate basis summed across a standardized 365-day treaty year (excluding leap day "
        "29 February) covering both scheduled servicing days and non-service operating days under "
        "the ratified 2026-12-10 timetable in fy2028_servicing_timetable.csv and each class's "
        "empirical 2024 to 2026 daily operating-load distribution (evaluated over the three "
        "365-day annual load trajectories in daily_load_exceedances_2024_2026.csv, reconciled "
        "against unit_disruption_events_2024_2026.csv). Historical scheduled servicing runs and "
        "their actual-to-nominal window ratios (clearance_ratio = actual_window_hrs / "
        "nominal_window_hrs) are recorded in service_batch_log_2024_2026.csv."
    ),
    "formula": (
        "Each equipment class's expected FY2028 composite reliability loss burden per 1,000 "
        "unit-years (L_g, in EUR thousands) is the additive sum of the three disjoint quality "
        "streams: L_g = 0.55 * R1_g + 1.05 * R2_g + 0.60 * R3_g. The three exposure weights "
        "reflect Danube Mutual's standardized FY2028 treaty exposure basis: (a) EUR 0.55 "
        "thousand per 1-per-1,000 degraded unit-day occupancy point per 1,000 active unit-years; "
        "(b) 15 field repair claims per 1,000 unit-years at EUR 70.0 thousand incremental "
        "severe-overhaul loss above routine maintenance (EUR 1.05 thousand per 1-per-1,000 point "
        "of R2); and (c) EUR 600 per excess SLA-breach fleet-block hour (EUR 0.60 thousand per "
        "annual excess hour of R3)."
    ),
    "verification": (
        "Every distribution estimate supporting the FY2028 retention and cession placement shall "
        "be derived from the closed 2024 to 2026 archives, corroborated with chronological 2024 "
        "to 2025 trained verification checks scored on observable 2026 archive records across all "
        "three streams, and documented alongside sensitivity across reasonable modeling "
        "specifications."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.9, leading=12.1, spaceAfter=4.2)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.4, leading=15.2, spaceAfter=3.2)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.8, leading=12.5,
        spaceBefore=6.5, spaceAfter=2.4, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.2, leading=10.6, spaceAfter=2.2)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.1, leading=10.0)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.1, leading=10.0)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EFF4")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#6D8196")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_basis_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("DANUBE INDUSTRIAL SYSTEMS MUTUAL GMBH  |  LINZ & VIENNA", meta),
        Paragraph("Danube FY2028 Underwriting Basis", h1),
        Paragraph("Austrian Industrial Process-Equipment Reliability Loss Assessment and Treaty Retention Schedule", meta),
        Paragraph(
            f"Document Owner: {PEOPLE['chief_uw']}, Chief Underwriting Officer  |  "
            "Treaty Period: FY2028 (1 July 2027 to 30 June 2028)  |  Issue Date: 16 December 2026",
            meta,
        ),
        Spacer(1, 4.5),
        Paragraph("1. Scope, Archive Conformance, and Treaty Retention Lines", h2),
        Paragraph("1.1 Equipment Class Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Archive Freeze and Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Treaty Placement Boundaries. " + LITERAL["tiers"], body),
        Spacer(1, 2.5),
        _grid(
            [
                ["FY2028 Treaty Tier", "Unrounded Composite Burden L_g (EUR k / 1,000 unit-years)", "Treaty Risk Structure"],
                ["Retain (Self-Insure)", "L_g strictly below EUR 265.0 thousand", "100% Mutual balance-sheet retention"],
                ["Co-Insure (50% Quota Share)", "EUR 265.0 thousand <= L_g < EUR 365.0 thousand", "50% Mutual / 50% Treaty Panel quota share"],
                ["Cede (Full Reinsurance)", "L_g at or above EUR 365.0 thousand", "100% Excess/Facultative reinsurance cession"],
            ],
            [46, 74, 52],
            cell,
            hdr,
        ),
        Spacer(1, 4.5),
        Paragraph("2. Component Distribution Definitions and Exposure Weights", h2),
        Paragraph("2.1 " + LITERAL["step1"], body),
        Paragraph("2.2 " + LITERAL["step2"], body),
        Paragraph("2.3 " + LITERAL["step3"], body),
        PageBreak(),
        Paragraph("2.4 Composite Exposure Formula. " + LITERAL["formula"], body),
        Spacer(1, 2.5),
        _grid(
            [
                ["Reliability Loss Component", "Unit Basis", "FY2028 Exposure Weight"],
                ["Degraded-State Occupancy (R1)", "Expected DEGRADED unit-days per 1,000 active unit-days", "0.55 x R1_g (EUR k)"],
                ["Severe Repair-Claim Exceedance (R2)", "Underlying claims > EUR 85.0k per 1,000 field claims", "1.05 x R2_g (EUR k)"],
                ["Annual SLA-Breach Excess Disruption (R3)", "Expected annual hours > 2.0 h/day per fleet-block", "0.60 x R3_g (EUR k)"],
            ],
            [56, 72, 44],
            cell,
            hdr,
        ),
        Spacer(1, 4.5),
        Paragraph("3. Historical Verification and Underwriting Deliverables", h2),
        Paragraph("3.1 Chronological 2026 Verification. " + LITERAL["verification"], body),
        Paragraph(
            "3.2 Submission Package. The FY2028 underwriting filing comprises: (i) a formula-linked "
            "Excel workbook containing the seven-class treaty placement call, component distribution "
            "estimates (R1, R2, R3), composite expected burdens L_g, archive reconciliation counts, "
            "chronological 2026 verification checks, and specification sensitivity; and (ii) a "
            "concise PowerPoint briefing deck opening with the FY2028 retention, co-insurance, and "
            "cession call for the Mutual Trustees' vote.",
            body,
        ),
    ]
    _, author, created, modified = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["basis_pdf"])
    O.build(
        out_path,
        story,
        title="Danube FY2028 Underwriting Basis",
        author=author,
        subject="FY2028 Austrian Industrial Process-Equipment Treaty Retention and Cession Basis",
        footer="Danube FY2028 Underwriting Basis | Danube Industrial Systems Mutual GmbH",
        created=created,
        modified=modified,
    )
    return out_path


def write_briefing_docx(target_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(20)
        sec.bottom_margin = Mm(20)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    p = doc.add_paragraph()
    r = p.add_run("DANUBE INDUSTRIAL SYSTEMS MUTUAL GMBH")
    r.bold = True
    r.font.size = Pt(12)

    p = doc.add_paragraph()
    r = p.add_run("Mutual Trustees Treaty Committee Briefing Note (December 2026)")
    r.bold = True
    r.font.size = Pt(13)

    doc.add_paragraph(
        f"Meeting Date: 14 December 2026  |  Issued: 15 December 2026  |  Location: Linz Headquarters & Vienna Office\n"
        f"Chair: {PEOPLE['chief_uw']} (Chief Underwriting Officer)\n"
        f"Secretary: {PEOPLE['trustee_sec']} (Trustees Committee Secretariat)\n"
        f"Attendees: {PEOPLE['field_eng']} (Field Engineering), {PEOPLE['claims_dir']} (Claims Operations), "
        f"{PEOPLE['ops_plan']} (Plant Servicing & Scheduling), {PEOPLE['actuary']} (Treaty Actuarial), "
        f"{PEOPLE['finance']} (Mutual Finance)"
    )

    sections = [
        (
            "1. Ratification of the FY2028 Plant Servicing Timetable",
            f"{PEOPLE['ops_plan']} confirmed that member plant operators and the Mutual Trustees "
            "ratified the final FY2028 servicing timetable on 10 December 2026 (recorded under "
            "revision_date = 2026-12-10 in fy2028_servicing_timetable.csv). The earlier preliminary "
            "working draft dated 2026-09-18 is formally superseded and must be excluded from FY2028 "
            "treaty underwriting evaluations. All seven equipment classes operate on the standardized "
            "365-day annual servicing cycle."
        ),
        (
            "2. Field Inspection Coverage and Claims Intake Administration",
            f"{PEOPLE['field_eng']} confirmed that installed_unit_register.csv lists every active "
            "insured unit continuously covered across 2024 to 2026, including units that logged zero "
            "field diagnostic visits during the period. "
            f"{PEOPLE['claims_dir']} noted that regional adjusters log preliminary bracketed field "
            "appraisals rather than final invoices in field_appraisal_brackets_2024_2026.csv, and "
            "that central intake rotates three standard printed appraisal worksheet editions (WS_1, "
            "WS_2, WS_3) independently across incoming claims prior to field inspection; regional "
            "intake dates in Lower Austria and Styria retain DD.MM.YYYY formatting in "
            "intake_worksheet_assignments.csv."
        ),
        (
            "3. Year-End Archive Freeze and Treaty Vote Schedule",
            f"{PEOPLE['chief_uw']} noted that all 2024 to 2026 engineering, diagnostic, appraisal, "
            "disruption, and servicing extracts freeze on 31 December 2026. Nightly EDI uploads "
            "occasionally emit asynchronous duplicate rows carrying identical visit_id or claim_id "
            "identifiers, and unit_disruption_events_2024_2026.csv flags cancelled duplicate entries "
            "as VOID_DUP. The Trustees will vote on the FY2028 Retain / Co-Insure / Cede placement "
            "table at the January underwriting session."
        ),
        (
            "4. Year-End Finance and Office Operations Update",
            f"{PEOPLE['finance']} noted that Vienna and Linz branch lease renewals, Q4 Austrian "
            "collective-agreement maintenance wage updates, and EU spare-parts customs filings "
            "closed on schedule ahead of the January accounting close."
        ),
    ]
    for title, text in sections:
        hp = doc.add_paragraph()
        hr = hp.add_run(title)
        hr.bold = True
        hr.font.size = Pt(11)
        doc.add_paragraph(text)

    out_path = os.path.join(target_dir, F["briefing_docx"])
    doc.save(out_path)
    _, creator, last_by, created, modified = WD.DOCX_STAMP
    PP.normalize_docx(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        revision=3,
        total_time=44,
        seed=WD.SEED + 23,
        title="Mutual Trustees Treaty Committee Briefing Note - December 2026",
        company=ORG,
    )
    return out_path


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    print("Wrote:", write_basis_pdf(out_dir))
    print("Wrote:", write_briefing_docx(out_dir))
