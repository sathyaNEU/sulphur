#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 13): Governing narrative documents for
Boreal Intermodal Freight Corp. (BIF):
  1. BIF_OPS_2027_Charter.pdf (Edition 2.6, issued 16 December 2026 after 10 Dec ratification)
  2. terminal_ops_review_minutes_dec2026.docx (Meeting 14 Dec, issued 15 Dec; authentic Canadian
     intermodal operations review with winter crane de-icing, Montreal chassis staging, APPROVED_2027
     ratification, and year-end archive freeze; zero distractor callouts, zero method hints)

Zero statistical method hints, zero em dashes, containers scrubbed via officepdf.py and postprocess.py.
"""
import os
import sys

from docx import Document
from docx.shared import Mm, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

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

# Exact literal WHAT pins verified by checks.py and verify.py (zero HOW / method hints)
LITERAL = {
    "scope": (
        "This standard governs the 2027 Wave-1 modernization sequence across Boreal Intermodal "
        "Freight Corp.'s seven Canadian regional rail-port intermodal terminals: VAN-01 Vancouver, "
        "PRU-02 Prince Rupert, CGY-03 Calgary, WPG-04 Winnipeg, TOR-05 Toronto-Vaughan, MTL-06 "
        "Montreal, and HAL-07 Halifax."
    ),
    "hygiene": (
        "Legacy Q1 2024 Canadian regional yard identifiers map to canonical terminal codes through "
        "terminal_code_crosswalk.csv. Exact duplicate ingestion records in import container dwell "
        "logs, yard crane turnaround logs, or daily gate volume exports are removed once on primary "
        "record keys (spell_id, turnaround_id, and gate_obs_id). All 2027 modernization inputs use "
        "the Board-ratified APPROVED_2027 worksheet in terminal_operating_plan_2027.xlsx and "
        "exclude the superseded DRAFT_2026 working tab."
    ),
    "formula": (
        "Each terminal's projected 2027 annual operational exposure per 1,000 container lifts "
        "(CAD thousands per 1,000 lifts) is the additive sum of three statutory exposure streams: "
        "(a) 1.00 times expected 2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff "
        "penalty per 1,000 containers (CAD thousands per 1,000 lifts); (b) CAD 450 per yard crane "
        "rehandle-overrun hour, equal to 0.45 times expected 2027 yard crane rehandle-overrun "
        "hours per 1,000 lifts; and (c) CAD 250 net contribution margin loss per diverted TEU, "
        "equal to 0.25 times expected 2027 diverted gate TEUs per 1,000 baseline lifts."
    ),
    "cap_rule": (
        "Terminals are sequenced into 2027 Wave 1 in strictly descending order of unrounded "
        "projected 2027 annual operational exposure per 1,000 lifts until adding the next terminal "
        "would exceed the national engineering capacity cap of 110 crew-weeks in 2027, using each "
        "terminal's crew-week allocation in APPROVED_2027. Terminals not placed in Wave 1 are "
        "scheduled for 2028 Wave 2."
    ),
    "step1": (
        "Expected 2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff penalty per 1,000 "
        "containers (CAD thousands per 1,000 lifts) measures expected container penalty over the "
        "72-hour dwell horizon (combining RAIL_CUTOFF_MISS and EXTENDED_STORAGE charges, with "
        "EXPRESS_CLEAR at CAD 0) once Boreal Intermodal transitions on 1 January 2027 to enrolling "
        "all eligible import containers into PRIORITY_LANE continuously from discharge at gate-in "
        "(hour 0), evaluated over each terminal's 2024 to 2026 customs risk, vessel delay, reefer, "
        "and winter arrival baseline."
    ),
    "step2": (
        "Expected 2027 yard crane rehandle-overrun hours per 1,000 lifts measures expected crane "
        "rehandle-overrun hours per 1,000 container lifts under each terminal's approved 2027 "
        "rail-window compression percentage and approved 2027 shipper-class mix (EXPRESS_REEFER, "
        "STANDARD_DOMESTIC, and HEAVY_BULK) in APPROVED_2027, evaluated across each terminal's "
        "2024 to 2026 ambient temperature and yard utilization baseline."
    ),
    "step3": (
        "Expected 2027 diverted gate TEUs per 1,000 baseline lifts measures expected total daily "
        "gate TEU volume reduction per 1,000 baseline TEUs across PEAK_DAY, EVENING, and OVERNIGHT "
        "appointment windows when Boreal Intermodal moves simultaneously from each terminal's "
        "baseline three-window gate surcharge schedule to its approved 2027 three-window surcharge "
        "schedule in APPROVED_2027, evaluated at each terminal's 2024 to 2026 rail freight index, "
        "statutory holiday, and seasonal baseline."
    ),
    "verification": (
        "Estimates supporting the 2027 Wave-1 modernization sequence shall be grounded in the "
        "2024 to 2026 terminal operating records, corroborated against observable 2026 actual "
        "operating slices trained on 2024 to 2025 history, and accompanied by terminal-level "
        "sensitivity across reasonable modeling alternatives."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.2, leading=12.6, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.8, leading=16.0, spaceAfter=4)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.1, leading=13.0,
        spaceBefore=8, spaceAfter=3, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.4, leading=11.0, spaceAfter=3)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.4, leading=10.5)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.4, leading=10.5)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EFF4")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#73879B")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_charter_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("BOREAL INTERMODAL FREIGHT CORP.", meta),
        Paragraph("2027 Terminal Modernization Sequencing Standard (BIF-OPS-2027)", h1),
        Paragraph("Canadian Regional Rail-Port Intermodal Operational Exposure and Wave-1 Capacity Standard", meta),
        Paragraph(
            f"Standard Owner: {PEOPLE['ops_dir']}, VP National Terminal Operations  |  "
            "Effective Date: 1 January 2027  |  Issue Date: 16 December 2026  |  Edition: 2.6",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope, Archive Conformance, and Wave-1 Capacity Rule", h2),
        Paragraph("1.1 Regional Terminal Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Archive Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Statutory Exposure Formula and Wave-1 Cap. " + LITERAL["formula"], body),
        Paragraph(LITERAL["cap_rule"], body),
        Spacer(1, 4),
        _grid(
            [
                ["Modernization Wave", "Sequencing Criterion (Unrounded Exposure E_g)", "2027 Engineering Allocation"],
                ["Wave 1 (2027)", "Highest-exposure terminals in descending order within 110 crew-weeks", "Up to 110 crew-weeks total"],
                ["Wave 2 (2028)", "Remaining regional terminals beyond the 2027 110 crew-week cap", "Deferred to 2028 capital cycle"],
            ],
            [42, 76, 54],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        _grid(
            [
                ["Operational Exposure Stream", "Statutory Unit Rate and Scaling Basis", "Weight (CAD k / 1,000 lifts)"],
                ["Day-0 PRIORITY_LANE Residual Penalty", "Direct penalty charge per 1,000 containers (72h dwell horizon)", "1.00 x CAD k / 1,000 lifts"],
                ["Yard Crane Rehandle Overruns", "CAD 450 per overrun crane-hour per 1,000 lifts", "0.45 x overrun hours / 1,000 lifts"],
                ["Gate Appointment Volume Diversion", "CAD 250 net contribution margin loss per diverted TEU", "0.25 x diverted TEUs / 1,000 lifts"],
            ],
            [56, 68, 48],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        Paragraph("2. Operational Exposure Stream Definitions", h2),
        Paragraph("2.1 Day-0 PRIORITY_LANE Residual Demurrage and Rail-Cutoff Penalty. " + LITERAL["step1"], body),
        Paragraph("2.2 Yard Crane Rehandle-Overrun Hours. " + LITERAL["step2"], body),
        Paragraph("2.3 Diverted Gate TEU Volume. " + LITERAL["step3"], body),
        Spacer(1, 4),
        Paragraph("3. Verification and Reporting Deliverables", h2),
        Paragraph("3.1 Chronological 2026 Checks. " + LITERAL["verification"], body),
        Paragraph(
            "3.2 Submission Package. Each national sequencing review filing shall provide: "
            "(i) a structured JSON summary file holding the 2027 Wave-1 modernization sequence, "
            "crew-week utilization against the 110 crew-week cap, and all seven terminals' expected "
            "2027 Day-0 priority-lane penalty, crane rehandle-overrun hours, diverted gate TEUs, "
            "statutory component exposures, unrounded composite exposure, and wave assignment; and "
            "(ii) an accompanying Excel workbook documenting the fitted terminal models, 2024 to 2026 "
            "archive reconciliation, chronological 2026 checks, and sensitivity across reasonable "
            "modeling alternatives.",
            body,
        ),
    ]
    _, author, created, modified = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["charter_pdf"])
    O.build(
        out_path,
        story,
        title="BIF-OPS-2027 Terminal Modernization Sequencing Standard",
        author=author,
        subject="2027 Canadian Rail-Port Intermodal Wave-1 Modernization Sequencing Standard",
        footer="BIF-OPS-2027 | Boreal Intermodal Freight Corp.",
        created=created,
        modified=modified,
    )
    return out_path


def write_minutes_docx(target_dir):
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
    r = p.add_run("BOREAL INTERMODAL FREIGHT CORP.")
    r.bold = True
    r.font.size = Pt(12)

    p = doc.add_paragraph()
    r = p.add_run("Monthly National Terminal Operations Review Minutes (December 2026)")
    r.bold = True
    r.font.size = Pt(13)

    doc.add_paragraph(
        f"Date of Meeting: 14 December 2026  |  Issue Date: 15 December 2026  |  Location: Toronto-Vaughan HQ & National Bridge\n"
        f"Chair: {PEOPLE['ops_dir']} (VP National Terminal Operations)\n"
        f"Attendees: {PEOPLE['rail_lead']} (Rail-Port Flow), {PEOPLE['yard_lead']} (Yard Crane Ops), "
        f"{PEOPLE['gate_lead']} (Gate Commercial), {PEOPLE['plan_lead']} (Capital Planning), "
        f"{PEOPLE['gov_lead']} (Operating Standards, Recorder), {PEOPLE['eng_lead']} (Terminal Systems)"
    )

    sections = [
        (
            "1. Winter Crane De-Icing and Prairie Track-Switch Readiness",
            f"{PEOPLE['yard_lead']} reported that glycol de-icing carts and RTG rail-switch heaters at "
            "Calgary, Winnipeg, and Montreal passed December cold-soak testing ahead of holiday volumes. "
            "No unplanned crane outages were logged across the western network in November."
        ),
        (
            "2. Port of Montreal Chassis Pool Staging and Atlantic Vessel Windows",
            f"{PEOPLE['rail_lead']} reviewed late-autumn container discharge bunching at Halifax and "
            "Montreal caused by North Atlantic storm delays. Temporary off-dock chassis staging leases "
            "expire on 31 March 2027 and will be reviewed at the February operations committee."
        ),
        (
            "3. Ratification of 2027 Operating Plan and Gate-In Priority Enrollment Cutover",
            f"{PEOPLE['plan_lead']} confirmed that the Executive Capital Committee formally ratified the "
            "APPROVED_2027 terminal operating schedule on 10 December 2026, superseding the October "
            "DRAFT_2026 working draft. Effective 1 January 2027, Boreal Intermodal transitions from "
            "mid-stay priority upgrades to continuous Day-0 PRIORITY_LANE enrollment at container "
            "discharge across all seven regional yards, implements the ratified 2027 shipper rail-window "
            "compression schedules and cargo-mix allocations, and deploys the simultaneous 2027 "
            "three-window gate appointment surcharge schedule. The 2027 national modernization "
            "engineering team remains capped at 110 crew-weeks under Standard BIF-OPS-2027."
        ),
        (
            "4. Year-End Terminal Operating System Archive Freeze",
            f"{PEOPLE['eng_lead']} confirmed that all 2024 to 2026 terminal operating system extracts "
            "will freeze at 23:59 UTC on 31 December 2026 for final Wave-1 sequencing analysis in early "
            "January 2027. Legacy Q1 2024 regional yard codes remain mapped via the national master "
            "crosswalk, and routine duplicate message retransmissions from the nightly EDI batch jobs "
            "continue to carry identical primary record identifiers."
        ),
        (
            "5. Action Items",
            f"(a) {PEOPLE['gov_lead']} to issue Edition 2.6 of Standard BIF-OPS-2027 on 16 December 2026 "
            f"reflecting the ratified 110 crew-week cap; (b) {PEOPLE['gate_lead']} to distribute the "
            "approved 2027 gate appointment tariff notices to regional drayage carriers before 22 December "
            f"2026; (c) {PEOPLE['eng_lead']} to deliver the frozen 2024 to 2026 operating extracts to "
            "Capital Planning by 12 January 2027."
        ),
    ]
    for title, text in sections:
        hp = doc.add_paragraph()
        hr = hp.add_run(title)
        hr.bold = True
        hr.font.size = Pt(11)
        doc.add_paragraph(text)

    out_path = os.path.join(target_dir, F["minutes_docx"])
    doc.save(out_path)
    _, creator, last_by, created, modified = WD.DOCX_STAMP
    PP.normalize_docx(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        revision=3,
        total_time=47,
        seed=WD.SEED + 19,
        title="Monthly National Terminal Operations Review Minutes - December 2026",
        company=ORG,
    )
    return out_path


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    print("Wrote:", write_charter_pdf(out_dir))
    print("Wrote:", write_minutes_docx(out_dir))
