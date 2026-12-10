#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 9): Narrative documents for Setouchi Precision Photonics K.K.:
  1. SPP-QA-2027_Line_Qualification_Standard.pdf (word-processor exported PDF via officepdf.build)
  2. Q4_2026_Pre_Audit_Closeout_Summary.docx (normalized via postprocess.normalize_docx in build.py)

Every sentence pins WHAT (scope, thresholds, units, forward planning status, archive hygiene)
and NEVER hints at HOW (zero mention of calibration offsets, variance components, skip-lot/CSP-1,
propensity weights, diurnal phase, hourly integration, or over-counting). Zero em dashes.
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

import officepdf as O  # noqa: E402
import world as WD     # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE

# Exact literal pins verified by checks.py and verify.py
LITERAL = {
    "additive": (
        "Each active Kansai wafer fabrication line's projected 2027 total quality-exception rate "
        "is the exact sum of three component rates expressed in expected exception lots per 1,000 "
        "planned 2027 wafer lots: (a) expected 2027 assay out-of-specification lots per 1,000 lots, "
        "(b) expected 2027 visual-inspection rejected lots per 1,000 lots, and (c) expected 2027 "
        "burn-in stress fault lots per 1,000 lots."
    ),
    "ceiling": (
        "A line receives Mandatory Line Remediation if its projected 2027 total quality-exception "
        "rate is 60.0 or higher per 1,000 planned lots on an unrounded basis, and Full Grade-1 "
        "Renewal if strictly below 60.0 per 1,000 planned lots."
    ),
    "assay": (
        "For 2027 Automotive Grade-1 qualification, an assay out-of-specification lot is a produced "
        "wafer lot whose true underlying trace-impurity concentration exceeds 20.0 ppm, tightened "
        "from the 2024 to 2026 legacy industrial screening limit of 25.0 ppm. Production lots are "
        "assayed across central Kansai metrology laboratory analyzers with multiple replicate "
        "measurements per lot."
    ),
    "visual": (
        "The 2027 visual-inspection rejection rate is the expected count of visually non-conforming "
        "lots per 1,000 total produced wafer lots across all planned 2027 production batches, "
        "weighted by each line's approved 2027 STANDARD and HIGH_DENSITY product-grade mix "
        "(plan_status = APPROVED_2027 in the 2027 production plan workbook)."
    ),
    "burnin": (
        "The 2027 burn-in stress fault rate is the expected count of burn-in stress fault lots per "
        "1,000 planned 2027 wafer lots evaluated under each line's approved 2027 shift schedule "
        "(plan_status = APPROVED_2027 in the 2027 operating schedules workbook) and the Kansai "
        "Reference Meteorological Year ambient temperature profile."
    ),
    "hygiene": (
        "Historical exports from Q1 2024 carrying legacy line identifiers map to canonical Kansai "
        "line codes through the line code crosswalk. Exact duplicate ingestion records in telemetry, "
        "assay, or inspection extracts are removed once on primary record keys, and superseded "
        "DRAFT_2026 planning rows are excluded. Qualification workbooks shall document 2026 "
        "historical verification checks supporting the 2027 projections."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=13.0, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.2, leading=16.5, spaceAfter=4)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.3, leading=13.4,
        spaceBefore=8, spaceAfter=3, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.4, spaceAfter=3)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.8)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.6, leading=10.8)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EBF1F6")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9AA5B1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_standard_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("SETOUCHI PRECISION PHOTONICS K.K.", meta),
        Paragraph("Engineering Quality Standard SPP-QA-2027", h1),
        Paragraph("2027 Automotive Grade-1 Wafer Fabrication Line Qualification Protocol", meta),
        Paragraph(
            f"Document Owner: {PEOPLE['vp_qa']}, VP Quality Engineering  |  "
            "Effective Date: 1 January 2027  |  Issue Date: 18 November 2026  |  Revision: 2.0",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope, Additive Rate Basis, and Qualification Decision Rule", h2),
        Paragraph(
            "1.1 Scope. This standard governs the 2027 Automotive Grade-1 qualification review "
            "across Setouchi Precision Photonics K.K.'s active Kansai wafer fabrication lines "
            "(Amagasaki, Himeji, Kobe, Kyoto, Nara, Osaka, and Sakai) for calendar year 2027 "
            "customer supply commitments.",
            body,
        ),
        Paragraph("1.2 Additive Quality-Exception Rate. " + LITERAL["additive"], body),
        Paragraph("1.3 Qualification Ceiling. " + LITERAL["ceiling"], body),
        Spacer(1, 4),
        _grid(
            [
                ["Qualification Parameter", "2027 Automotive Grade-1 Requirement", "Unit / Basis"],
                ["Qualification Ceiling", ">= 60.0 Mandatory Line Remediation; < 60.0 Full Grade-1 Renewal", "Expected lots per 1,000 planned lots (unrounded)"],
                ["Trace-Impurity Specification", "True underlying lot concentration > 20.0 ppm (legacy 2024-2026 flag: 25.0 ppm)", "Expected OOS lots per 1,000 planned lots"],
                ["Visual Quality Scope", "All planned 2027 produced lots at approved 2027 product-grade mix", "Expected rejected lots per 1,000 planned lots"],
                ["Burn-In Reliability Scope", "Approved 2027 shift schedules and Kansai Reference Meteorological Year", "Expected fault lots per 1,000 planned lots"],
            ],
            [42, 82, 48],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        Paragraph("2. Component Quality-Exception Definitions", h2),
        Paragraph("2.1 Trace-Impurity Assay Out-of-Specification Lots. " + LITERAL["assay"], body),
        Paragraph(
            "Central Kansai metrology laboratory analyzers undergo scheduled preventive maintenance "
            "and periodic calibration resets recorded in the laboratory equipment service log.",
            body,
        ),
        Paragraph("2.2 Visual-Inspection Lot Rejections. " + LITERAL["visual"], body),
        Paragraph(
            "Wafer fabrication lines produce sequential batches of STANDARD and HIGH_DENSITY "
            "optoelectronic devices. Visual quality-control inspections are executed by floor "
            "inspection teams and logged by batch identifier in the visual QC register.",
            body,
        ),
        Paragraph("2.3 Burn-In Stress Faults. " + LITERAL["burnin"], body),
        Paragraph(
            "End-of-line burn-in stress testing logs daily tested lot counts and daily burn-in "
            "fault lot tallies per fabrication line. Facility SCADA historians record hourly "
            "equipment utilization load factors and site ambient temperatures across Kansai "
            "fabrication campuses.",
            body,
        ),
        Spacer(1, 4),
        Paragraph("3. Archive Conformance, Planning Versions, and Verification", h2),
        Paragraph("3.1 Record Conformance. " + LITERAL["hygiene"], body),
        Paragraph(
            "3.2 Deliverable Requirement. Each qualification submission for Board Audit review "
            "shall be compiled into a single Excel workbook stating the committed qualification "
            "status per line, the three component rates, the projected 2027 total quality-exception "
            "rate, supporting schedules, and 2026 verification checks.",
            body,
        ),
    ]
    import datetime as dt
    _, author, stamp = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["standard_pdf"])
    O.build(
        out_path,
        story,
        title="SPP-QA-2027 Automotive Grade-1 Line Qualification Standard",
        author=author,
        subject="2027 Kansai Wafer Fabrication Line Qualification",
        footer="SPP-QA-2027 | Setouchi Precision Photonics K.K.",
        created=stamp,
        modified=stamp + dt.timedelta(hours=2, minutes=17),
    )


def write_closeout_docx(target_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(22)
        sec.bottom_margin = Mm(22)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    p = doc.add_paragraph()
    r = p.add_run("SETOUCHI PRECISION PHOTONICS K.K. - INTERNAL QUALITY MEMORANDUM")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(12)

    meta_lines = [
        "Date: 8 January 2027",
        f"To: Board Audit Desk, {ORG}",
        f"From: {PEOPLE['vp_qa']}, VP Quality Engineering",
        f"Cc: {PEOPLE['metrology']} (Metrology), {PEOPLE['inspection']} (Visual QC), "
        f"{PEOPLE['reliability']} (Reliability), {PEOPLE['planning']} (Production Planning)",
        "Subject: Q4 2026 Data Freeze and Pre-Audit Closeout for 2027 Grade-1 Line Qualification",
    ]
    for line in meta_lines:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_after = Pt(2)
        rm = pm.add_run(line)
        rm.font.name = "Calibri"
        rm.font.size = Pt(10)

    body_paras = [
        (
            "All 2024 through 2026 manufacturing, metrology, visual inspection, burn-in, and "
            "facility historian extracts for our Kansai wafer fabrication network closed on "
            "31 December 2026 and are now released to the qualification audit workspace. "
            "The final approved 2027 production grade mix and 2027 operating shift schedules "
            "(signed off in December 2026 under status APPROVED_2027) accompany the historical "
            "extracts alongside the Kansai Reference Meteorological Year profile."
        ),
        (
            "Two routine operational housekeeping notes apply to the raw exports. First, "
            "early Q1 2024 plant historian records retain pre-consolidation site-letter line "
            "codes prior to our April 2024 ERP migration; the master crosswalk maps every "
            "legacy code and campus identifier to its active Kansai line code. Second, "
            "preliminary October 2026 planning sheets remain archived in the workbooks "
            "under status DRAFT_2026 alongside the signed-off APPROVED_2027 tables for "
            "version history traceability."
        ),
        (
            "All campus operations leads have verified that the archive reflects closed 2026 "
            "year-end records with no pending post-close restatements. Quality Engineering will "
            "review the completed qualification workbook with the Board Audit Desk ahead of "
            "our February 2027 automotive OEM customer sign-off."
        ),
    ]
    for txt in body_paras:
        pb = doc.add_paragraph()
        pb.paragraph_format.space_before = Pt(6)
        pb.paragraph_format.space_after = Pt(4)
        rb = pb.add_run(txt)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)

    doc.save(os.path.join(target_dir, F["closeout_docx"]))


def write_all(target_dir):
    write_standard_pdf(target_dir)
    write_closeout_docx(target_dir)
