#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 10): Narrative governing documents for
Consorcio Acuicola Austral S.A. (CAA):
  1. CAA_BIO_2027_Reserve_Charter.pdf (Word-exported PDF via officepdf.build)
  2. board_biosecurity_minutes_nov2026.docx (normalized via postprocess.normalize_docx in build.py)

Every sentence pins WHAT (scope, statutory weights, tier thresholds, permit expiry, archive hygiene,
selection principle in business terms) and NEVER hints at HOW (zero mention of label shift, prior shift,
EM/BBSE, CSP-1, adaptive sampling, clearing streaks, competing risks, cause-specific hazards, Weibull,
or non-proportionality). Zero em dashes.
"""
import datetime as dt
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
    "scope": (
        "This charter governs the 2027 statutory biosecurity reserve allocation across Consorcio "
        "Acuicola Austral S.A.'s seven commercial Chilean fjord salmonid production zones "
        "(CAL-01 Calbuco, ANC-02 Ancud, QUE-03 Quellon, CHA-04 Chaiten, MEL-05 Melinka, "
        "CIS-06 Cisnes, and AYS-07 Aysen). The three Valdivia Reference Pathology Institute "
        "sentinel monitoring stations (SENT-NOR, SENT-CEN, SENT-SUR) are independent research "
        "stations excluded from commercial reserve allocation."
    ),
    "hygiene": (
        "Legacy Q1 2024 zone identifiers recorded before the April 2024 ERP migration map to "
        "canonical zone codes through the master zone code crosswalk. Exact duplicate ingestion "
        "records in bio-screening, batch roster, or bio-audit extracts are removed once on "
        "primary record keys. Each acute environmental stress episode in the stress episode "
        "ledger is counted once at terminal resolution (record_status = TERMINAL_EXIT, excluding "
        "interim MONITORING_HOLD status updates). Forward 2027 zone schedules use the approved "
        "APPROVED_2027 worksheet in deployment_plan_2027.xlsx and exclude the superseded "
        "DRAFT_2026 working sheet."
    ),
    "formula": (
        "Each commercial zone's projected 2027 composite reserve burden per stocked cage (USD per "
        "stocked cage) is the sum of three statutory indemnity components: (a) USD 200 per "
        "qPCR-positive stocked cage, equal to 2.0 times expected 2027 subclinical pathogen "
        "prevalence expressed in percent (0 to 100); (b) USD 1,000 per visually rejected harvest "
        "batch per 1,000 produced batches, equal to 1.0 times expected 2027 visual bio-audit "
        "rejections per 1,000 batches; and (c) USD 1,200 per acute-stress mortality loss "
        "multiplied by the statutory 0.10 alert episodes per stocked cage, equal to 1.2 times "
        "expected 2027 post-closure acute-stress mortality probability per alert episode "
        "expressed in percent (0 to 100)."
    ),
    "tiers": (
        "Reserve tiers are assigned per commercial zone on an unrounded per-cage burden basis: "
        "Standard Tier strictly below USD 75.00 per stocked cage (statutory allocation USD 0.8 "
        "million); Enhanced Tier from USD 75.00 up to strictly below USD 125.00 per stocked cage "
        "(statutory allocation USD 2.0 million); and Intensive Tier at USD 125.00 or higher per "
        "stocked cage (statutory allocation USD 3.8 million). Total 2027 consortium statutory "
        "biosecurity reserve funding is the sum of the seven individual zone allocations."
    ),
    "step1": (
        "Expected 2027 subclinical pathogen prevalence is the expected percentage of stocked "
        "commercial cages in calendar year 2027 that would test qPCR-positive under Valdivia "
        "Reference Pathology Institute assay standards, weighted by each zone's approved 2027 "
        "hydrographic mooring regime mix (ESTUARINE_LOW_SAL, MIXED_SHELF, OCEANIC_HIGH_SAL). "
        "Commercial zones record routine non-destructive three-channel optical and eDNA cage "
        "bio-screenings, whereas destructive qPCR assays are conducted at Valdivia Reference "
        "Pathology Institute's three independent sentinel stations."
    ),
    "step2": (
        "Expected 2027 visual bio-audit rejection rate is the expected number of rejected harvest "
        "batches per 1,000 total produced harvest batches across all planned 2027 production, "
        "weighted by each zone's approved 2027 stock-strain mix (ATLANTIC_STD and COHO_HIGH_SENS). "
        "Harvest batches are recorded sequentially in the harvest batch roster and floor visual "
        "bio-audit outcomes are recorded by batch identifier."
    ),
    "step3": (
        "Expected 2027 post-closure acute-stress mortality probability per alert episode is the "
        "expected percentage of resolved acute environmental stress alert episodes in calendar "
        "year 2027 ending in MORTALITY_LOSS rather than RECOVERED. The temporary 2024 to 2026 "
        "coastal maritime permit authorizing EMERGENCY_WELLBOAT_DIVERSION expires permanently on "
        "31 December 2026 and will not operate in calendar year 2027."
    ),
    "selection": (
        "Estimates for 2027 statutory reserve appropriation shall rely on the modeling basis best "
        "supported by 2026 historical verification checks and the observed operational record, "
        "documented alongside sensitivity across reasonable modeling approaches."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.3, leading=12.8, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.2, spaceAfter=4)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.2,
        spaceBefore=8, spaceAfter=3, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.2, spaceAfter=3)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=10.6)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.5, leading=10.6)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6F2F4")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#8FA6AD")),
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
        Paragraph("CONSORCIO ACUICOLA AUSTRAL S.A.", meta),
        Paragraph("Statutory Biosecurity Reserve Charter CAA-BIO-2027", h1),
        Paragraph("2027 Chilean Fjord Production Zone Tiering and Reserve Appropriation Standard", meta),
        Paragraph(
            f"Charter Owner: {PEOPLE['bio_dir']}, Director of Biosecurity and Risk Operations  |  "
            "Effective Date: 1 January 2027  |  Issue Date: 19 November 2026  |  Edition: 3.1",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope, Archive Conformance, and Statutory Reserve Rule", h2),
        Paragraph("1.1 Commercial Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Record Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Composite Burden Formula and Reserve Tiers. " + LITERAL["formula"], body),
        Paragraph(LITERAL["tiers"], body),
        Spacer(1, 4),
        _grid(
            [
                ["Statutory Reserve Tier", "Unrounded Burden Cut (USD / Stocked Cage)", "2027 Zone Allocation"],
                ["Standard Tier", "Strictly below USD 75.00", "USD 0.8 million"],
                ["Enhanced Tier", "USD 75.00 to strictly below USD 125.00", "USD 2.0 million"],
                ["Intensive Tier", "USD 125.00 or higher", "USD 3.8 million"],
            ],
            [44, 78, 50],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        _grid(
            [
                ["Loss Component", "Statutory Indemnity Basis", "Burden Weight (USD / Cage)"],
                ["Subclinical Pathogen Prevalence", "USD 200 per qPCR-positive stocked cage", "2.0 x prevalence (%)"],
                ["Visual Bio-Audit Rejections", "USD 1,000 per rejected batch per 1,000 batches", "1.0 x rate (/1,000 batches)"],
                ["Post-Closure Stress Mortality", "USD 1,200 per mortality loss x 0.10 alerts/cage", "1.2 x mortality prob. (%)"],
            ],
            [52, 74, 46],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        Paragraph("2. Biological-Loss Component Definitions", h2),
        Paragraph("2.1 Subclinical Pathogen Prevalence. " + LITERAL["step1"], body),
        Paragraph("2.2 Visual Bio-Audit Rejection Rate. " + LITERAL["step2"], body),
        Paragraph("2.3 Post-Closure Acute-Stress Mortality Probability. " + LITERAL["step3"], body),
        Spacer(1, 4),
        Paragraph("3. Verification, Sensitivity, and Submission Deliverables", h2),
        Paragraph("3.1 Verification Basis. " + LITERAL["selection"], body),
        Paragraph(
            "3.2 Submission Package. Each submission to the Board of Trustees shall deliver: "
            "(i) a summary CSV file containing every commercial zone's expected 2027 subclinical "
            "pathogen prevalence, visual bio-audit rejection rate, projected post-closure "
            "acute-stress mortality probability, per-cage reserve burden, assigned statutory "
            "reserve tier, and statutory reserve allocation in USD millions; and (ii) a supporting "
            "Excel workbook housing the component build schedules, post-closure mortality schedule, "
            "2026 historical verification checks, and zone tier sensitivity across reasonable "
            "modeling choices.",
            body,
        ),
    ]
    _, author, stamp = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["charter_pdf"])
    O.build(
        out_path,
        story,
        title="CAA-BIO-2027 Statutory Biosecurity Reserve Charter",
        author=author,
        subject="2027 Patagonian Fjord Biosecurity Reserve Allocation",
        footer="CAA-BIO-2027 | Consorcio Acuicola Austral S.A.",
        created=stamp,
        modified=stamp + dt.timedelta(hours=3, minutes=11),
    )


def write_minutes_docx(target_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(22)
        sec.bottom_margin = Mm(22)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    p = doc.add_paragraph()
    r = p.add_run("CONSORCIO ACUICOLA AUSTRAL S.A. - BIOSECURITY AND RESERVE COMMITTEE MINUTES")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)

    meta_lines = [
        "Meeting Date: 26 November 2026 (Minutes Issued: 27 November 2026)",
        "Location: Puerto Montt Operations Center, Los Lagos, Chile",
        f"Chair: {PEOPLE['bio_dir']}, Director of Biosecurity and Risk Operations",
        f"Present: {PEOPLE['planning']} (Reserve Planning), {PEOPLE['pathology']} (Valdivia Pathology Liaison), "
        f"{PEOPLE['audit']} (Harvest Quality), {PEOPLE['stress']} (Marine Stress and Fleet Operations)",
        "Agenda: 2027 Statutory Biosecurity Reserve Appropriation under Charter CAA-BIO-2027",
    ]
    for line in meta_lines:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_after = Pt(2)
        rm = pm.add_run(line)
        rm.font.name = "Calibri"
        rm.font.size = Pt(10)

    body_paras = [
        (
            "1. Expiry of Emergency Live-Wellboat Diversion Permit. Valentina Rojas tabled formal "
            "confirmation from the maritime environmental authority that the temporary 2024 to 2026 "
            "coastal permit authorizing EMERGENCY_WELLBOAT_DIVERSION transfers during acute algal "
            "and low-oxygen stress alerts expires permanently on 31 December 2026 with no extension "
            "mechanism for calendar year 2027. From 1 January 2027 onward, active acute-stress "
            "episodes across all seven fjord zones will resolve exclusively on site without "
            "emergency diversion."
        ),
        (
            "2. Valdivia Reference Pathology Sentinel Program. Camila Paredes confirmed that the "
            "three independent sentinel monitoring stations in Corral Bay, Ancud Gulf, and Moraleda "
            "Channel (SENT-NOR, SENT-CEN, SENT-SUR) completed their closed 2024 to 2026 destructive "
            "qPCR surveillance cycle alongside standard commercial three-channel optical and eDNA "
            "cage bio-screenings. Sentinel station operations remain separately funded under "
            "research agreements and do not draw on commercial zone reserve tiers."
        ),
        (
            "3. 2027 Deployment Schedules and Archive Closeout. Ignacio Valenzuela confirmed that "
            "the Trustees signed off on the APPROVED_2027 hydrographic mooring and stock-strain "
            "deployment schedules in deployment_plan_2027.xlsx, superseding the preliminary "
            "DRAFT_2026 working tables retained for audit trail purposes. Matias Contreras noted "
            "two routine archive housekeeping items across the closed 2024 to 2026 exports: Q1 2024 "
            "pre-migration zone codes map to canonical codes through the master crosswalk, and "
            "the stress episode ledger retains interim MONITORING_HOLD log updates ahead of "
            "each episode's TERMINAL_EXIT record."
        ),
        (
            "4. Appropriation Schedule. Final 2024 to 2026 year-end extracts close on 31 December "
            "2026 for release in mid-January 2027. The completed CSV reserve summary and supporting "
            "Excel workbook will go before the Board of Trustees in late January 2027 to fix the "
            "statutory reserve appropriation for each commercial zone under CAA-BIO-2027."
        ),
    ]
    for txt in body_paras:
        pb = doc.add_paragraph()
        pb.paragraph_format.space_before = Pt(6)
        pb.paragraph_format.space_after = Pt(4)
        rb = pb.add_run(txt)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)

    doc.save(os.path.join(target_dir, F["minutes_docx"]))


def write_all(target_dir):
    write_charter_pdf(target_dir)
    write_minutes_docx(target_dir)
