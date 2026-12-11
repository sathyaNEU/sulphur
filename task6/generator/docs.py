#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 14): Governing narrative documents for
Tasman Precision Instruments Ltd. (TPI, New Zealand, NZD):
  1. TPI_RM_2027_Reliability_Measurement_Basis.pdf (Edition 3.1, issued 16 December 2026 via officepdf.py)
  2. board_reliability_review_minutes_dec2026.docx (Meeting 14 Dec, issued 15 Dec via postprocess.normalize_docx)

Zero statistical method hints, zero distractor callouts, zero em/en dashes.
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
        "This measurement basis governs the 2027 quality-failure loss triage across Tasman "
        "Precision Instruments Ltd.'s seven New Zealand regional industrial sensor networks: "
        "AKL-01 Auckland, WLG-02 Wellington, CHC-03 Christchurch, HLZ-04 Hamilton, "
        "TRG-05 Tauranga, DUD-06 Dunedin, and NPE-07 Napier."
    ),
    "hygiene": (
        "Legacy Q1 2024 regional depot identifiers map to canonical network codes through "
        "network_code_crosswalk.csv. Exact duplicate ingestion rows in field severity bracket "
        "exports, daily rig telemetry exports, or commissioning verification exports are removed "
        "once on primary record keys (assessment_id, telemetry_id or rig_id plus obs_date, and "
        "module_id). All 2027 planning parameters use the Board-ratified APPROVED_2027 worksheet "
        "in network_calibration_plan_2027.xlsx and exclude the superseded DRAFT_2026 working "
        "sheet. Historical archives close on 31 December 2026."
    ),
    "triage": (
        "Networks are evaluated on unrounded projected 2027 expected annual quality-failure loss "
        "per 100 active rigs (NZD thousands) against the priority intervention screen of NZD "
        "340.0 thousand per 100 active rigs. Ranked strictly descending among networks clearing "
        "at least NZD 340.0 thousand, the top three networks are designated Priority Intervention "
        "(2027), the fourth clearing network is designated Next-in-Line Runner-Up, and all "
        "remaining networks are designated Routine Monitoring (or none if no network clears NZD "
        "340.0 thousand)."
    ),
    "step1": (
        "Major Field Repair-Severity Tail Rate (R1, per 1,000 service incidents) measures the "
        "expected 2027 share of regional field service incidents whose true underlying repair "
        "cost exceeds NZD 100.0 thousand, evaluated on each network's underlying repair-severity "
        "distribution across 2024 to 2026 field repair incidents."
    ),
    "step2": (
        "Between-Calibration Out-of-Tolerance Operating-Day Rate (R2, per 1,000 active rig-days) "
        "measures the expected 2027 proportion of active industrial operating days on which a "
        "sensor rig's cumulative calibration drift from its most recent zero-point calibration "
        "reset exceeds plus or minus 4.0 mV across a full calibration cycle of "
        "cadence_operating_days_2027 active operating days as ratified in APPROVED_2027. Elapsed "
        "between-calibration time is counted in active operating days (250 active operating days "
        "per year, matching the logged operating-day cadence of daily_rig_telemetry_2024_2026.csv)."
    ),
    "step3": (
        "Post-Commissioning Severe-Fault Prevalence (R3, per 1,000 commissioned modules) measures "
        "the expected 2027 population rate of severe commissioning faults across all newly "
        "commissioned sensor modules in each regional network, covering both verified and "
        "unreturned commissioning records."
    ),
    "formula": (
        "Each regional network's projected 2027 expected annual quality-failure loss per 100 "
        "active rigs (L_g, in NZD thousands per 100 active rigs) is the additive sum of the three "
        "disjoint component streams: L_g = 1.00 * R1_g + 0.70 * R2_g + 0.65 * R3_g. The three "
        "weights reflect Tasman Precision Instruments' standardized operational exposure basis: "
        "(a) 10 field service incidents per 100 active rigs per year at NZD 100 thousand excess "
        "major-overhaul loss (1.00 NZD thousand per 1-per-1,000 point of R1); (b) 35,000 "
        "rig-operating-day equivalents per 100 active rigs per year at NZD 20 off-spec quality "
        "loss per out-of-tolerance rig-day (0.70 NZD thousand per 1-per-1,000 point of R2); and "
        "(c) 10 newly commissioned modules per 100 active rigs per year at NZD 65 thousand severe "
        "warranty rework cost (0.65 NZD thousand per 1-per-1,000 point of R3)."
    ),
    "verification": (
        "Every distribution estimate supporting the 2027 regional triage call shall be grounded "
        "in the closed 2024 to 2026 operating archives, corroborated with chronological 2024 to "
        "2025 trained verification checks scored on observable 2026 archive records across all "
        "three quality streams, and accompanied by sensitivity across reasonable statistical "
        "modeling specifications."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.0, leading=12.4, spaceAfter=4.5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.6, leading=15.6, spaceAfter=3.5)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.9, leading=12.8,
        spaceBefore=7, spaceAfter=2.5, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.3, leading=10.8, spaceAfter=2.5)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.2, leading=10.2)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.2, leading=10.2)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EFF4")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#73879B")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_basis_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("TASMAN PRECISION INSTRUMENTS LTD.", meta),
        Paragraph("2027 Regional Sensor-Network Reliability Measurement Basis (TPI-RM-2027)", h1),
        Paragraph("New Zealand Industrial Sensor Fleet Quality-Failure Loss Standard and Intervention Triage", meta),
        Paragraph(
            f"Document Owner: {PEOPLE['ops_dir']}, VP National Field Reliability  |  "
            "Effective Date: 1 January 2027  |  Issue Date: 16 December 2026  |  Edition: 3.1",
            meta,
        ),
        Spacer(1, 5),
        Paragraph("1. Scope, Archive Conformance, and 2027 Priority Screen", h2),
        Paragraph("1.1 Regional Network Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Archive Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Priority Intervention Screen and Runner-Up Designation. " + LITERAL["triage"], body),
        Spacer(1, 3),
        _grid(
            [
                ["Triage Designation", "Eligibility Criterion (Unrounded 2027 Loss L_g)", "2027 Field Program Allocation"],
                ["Priority Intervention (2027)", "Top 3 networks clearing L_g >= NZD 340.0 thousand / 100 rigs", "Immediate Q1-Q3 2027 reliability intervention"],
                ["Next-in-Line Runner-Up", "Rank #4 network clearing L_g >= NZD 340.0 thousand / 100 rigs", "Standby remediation reserve"],
                ["Routine Monitoring", "Networks below NZD 340.0 thousand or ranked beyond #4", "Standard scheduled depot servicing"],
            ],
            [46, 74, 52],
            cell,
            hdr,
        ),
        Spacer(1, 5),
        Paragraph("2. Standardized Expected-Loss Exposure Basis", h2),
        Paragraph("2.1 Exposure Weights. " + LITERAL["formula"], body),
        Spacer(1, 3),
        _grid(
            [
                ["Quality-Failure Stream", "Unit Basis (per 1,000 exposures)", "Loss Weight (NZD k / 100 rigs)"],
                ["Major Field Repair Severity (R1)", "Underlying repair severity > NZD 100.0k per 1,000 incidents", "1.00 x R1_g"],
                ["Calibration Drift Out-of-Tolerance (R2)", "Cumulative drift > +/- 4.0 mV per 1,000 active rig-days", "0.70 x R2_g"],
                ["Post-Commissioning Severe Faults (R3)", "Population severe fault rate per 1,000 commissioned modules", "0.65 x R3_g"],
            ],
            [56, 72, 44],
            cell,
            hdr,
        ),
        Spacer(1, 5),
        Paragraph("3. Component Distribution Definitions", h2),
        Paragraph("3.1 " + LITERAL["step1"], body),
        Paragraph("3.2 " + LITERAL["step2"], body),
        Paragraph("3.3 " + LITERAL["step3"], body),
        Paragraph("3.4 Composite Loss Formula. Total expected 2027 quality-failure loss per 100 active rigs is L_g = 1.00 * R1_g + 0.70 * R2_g + 0.65 * R3_g (NZD thousands), evaluated unrounded against NZD 340.0 thousand.", body),
        Spacer(1, 4),
        Paragraph("4. Historical Verification and Submission Deliverables", h2),
        Paragraph("4.1 Chronological 2026 Verification. " + LITERAL["verification"], body),
        Paragraph(
            "4.2 Filing Package. Each annual triage filing comprises: (i) a ranked network CSV table "
            "carrying every network's projected 2027 component rates (R1, R2, R3 per 1,000 exposures), "
            "weighted component losses, composite expected loss L_g (NZD thousands per 100 active rigs), "
            "screen clearance, rank, and 2027 designation; (ii) a formula-linked Excel workbook "
            "documenting archive reconciliation, statistical distribution estimates, 2026 verification "
            "checks, and model-specification sensitivity; and (iii) a concise executive briefing deck "
            "opening with the 2027 priority network call.",
            body,
        ),
    ]
    _, author, created, modified = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["basis_pdf"])
    O.build(
        out_path,
        story,
        title="TPI-RM-2027 Regional Sensor-Network Reliability Measurement Basis",
        author=author,
        subject="2027 New Zealand Industrial Sensor Fleet Quality-Failure Loss Standard",
        footer="TPI-RM-2027 | Tasman Precision Instruments Ltd.",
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
    r = p.add_run("TASMAN PRECISION INSTRUMENTS LTD.")
    r.bold = True
    r.font.size = Pt(12)

    p = doc.add_paragraph()
    r = p.add_run("National Field Reliability Review Committee Minutes (December 2026)")
    r.bold = True
    r.font.size = Pt(13)

    doc.add_paragraph(
        f"Date of Meeting: 14 December 2026  |  Issue Date: 15 December 2026  |  Location: Wellington HQ & Regional Bridge\n"
        f"Chair: {PEOPLE['ops_dir']} (VP National Field Reliability)\n"
        f"Attendees: {PEOPLE['sev_lead']} (Field Repair Assessment), {PEOPLE['cal_lead']} (Metrology & Calibration), "
        f"{PEOPLE['comm_lead']} (Commissioning Assurance), {PEOPLE['plan_lead']} (Fleet Planning), "
        f"{PEOPLE['gov_lead']} (Quality Standards, Recorder), {PEOPLE['fin_lead']} (Regional Depot Finance)"
    )

    sections = [
        (
            "1. North Island Dairy-Season Load-Cell Spare Readiness",
            f"{PEOPLE['sev_lead']} reported that spare load-cell arrays and torque transducer bridges "
            "for the Waikato and Hawke's Bay autumn processing peak cleared incoming QA inspection "
            "at Penrose on schedule. Regional depot staging cages are fully stocked ahead of the "
            "January factory restart."
        ),
        (
            "2. Cook Strait Ferry Calibration-Rig Transfers and South Island Coverage",
            f"{PEOPLE['cal_lead']} noted that mobile zero-point calibration vans moving between "
            "Wellington, Christchurch, and Dunedin remain unaffected by December Cook Strait sailing "
            "adjustments. South Island depots continue operating standard 250 active industrial "
            "operating days per year after statutory holidays and the year-end shutdown."
        ),
        (
            "3. Ratification of 2027 Calibration Schedule and Priority Screen",
            f"{PEOPLE['plan_lead']} confirmed that the Executive Operations Board formally ratified "
            "the APPROVED_2027 calibration cadence schedule on 14 December 2026, superseding the "
            "earlier DRAFT_2026 working draft in network_calibration_plan_2027.xlsx. Under Edition "
            "3.1 of Standard TPI-RM-2027, the 2027 regional reliability triage identifies the top "
            "three networks clearing NZD 340.0 thousand per 100 active rigs plus the fourth-ranked "
            "clearing runner-up across all seven regional networks."
        ),
        (
            "4. Year-End Operating Archive Freeze and Legacy Code Conformance",
            f"{PEOPLE['comm_lead']} confirmed that all 2024 to 2026 field repair assessment, "
            "daily telemetry, calibration reset, commissioning verification, and outreach contact "
            "extracts will freeze at 23:59 NZDT on 31 December 2026 for January triage modeling. "
            "Legacy Q1 2024 regional depot codes remain mapped in network_code_crosswalk.csv, South "
            "Island field dispatch logs retain their historical DD/MM/YYYY date formatting, and "
            "routine nightly batch retransmissions carry identical primary record identifiers."
        ),
        (
            "5. Action Items",
            f"(a) {PEOPLE['gov_lead']} to publish Edition 3.1 of TPI-RM-2027 on 16 December 2026; "
            f"(b) {PEOPLE['plan_lead']} to lock APPROVED_2027 cadences in the planning workbook; "
            f"(c) {PEOPLE['comm_lead']} to release frozen 2024 to 2026 regional archives by 12 January 2027."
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
        revision=4,
        total_time=52,
        seed=WD.SEED + 19,
        title="National Field Reliability Review Committee Minutes - December 2026",
        company=ORG,
    )
    return out_path


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    print("Wrote:", write_basis_pdf(out_dir))
    print("Wrote:", write_minutes_docx(out_dir))
