#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 11): Narrative governing documents for
Veltro AeroPropulsion S.p.A. (VAP):
  1. VAP_WRP_2027_Charter.pdf (Word-exported PDF via officepdf.build)
  2. board_warranty_committee_minutes_nov2026.docx (normalized via postprocess.normalize_docx in build.py)

Every sentence pins WHAT (scope, statutory weights, tier thresholds, pool expiry, freeze date,
archive hygiene, selection principle in business terms) and NEVER hints at HOW (zero mention of
label shift, prior shift, EM/BBSE/RLLS, CSP-1, adaptive sampling, clearing streaks, competing
risks, cause-specific hazards, Weibull, Cox PH, Fine-Gray, or non-proportionality). Zero em dashes.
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
        "This charter governs the 2027 statutory engine warranty reserve allocation across Veltro "
        "AeroPropulsion S.p.A.'s seven Italian regional operator fleets (TOR-01 Torino, MXP-02 "
        "Milano-Malpensa, VCE-03 Venezia, BLQ-04 Bologna, GOA-05 Genova, VRN-06 Verona, and "
        "TRS-07 Trieste). The three independent OEM Metallurgical Teardown Reference Cells "
        "(CELL-ALP Bolzano, CELL-PAD Modena, and CELL-ADR Ancona) are separately funded bench "
        "evaluation laboratories excluded from commercial fleet reserve tiering."
    ),
    "hygiene": (
        "Legacy Q1 2024 maintenance-ERP fleet identifiers map to canonical fleet codes through "
        "fleet_code_crosswalk.csv. Exact duplicate ingestion records in blade NDI telemetry, "
        "borescope work orders, or borescope audit result extracts are removed once on primary "
        "record keys. Each unscheduled AOG fault episode in aog_fault_resolution_2024_2026.csv is "
        "counted once at its latest terminal or 31 December 2026 freeze status (record_status in "
        "{TERMINAL_EXIT, OPEN_AT_FREEZE}, excluding interim AOG_INSPECTION_HOLD updates). Forward "
        "2027 fleet mixes use the approved APPROVED_2027 worksheet in fleet_operating_plan_2027.xlsx "
        "and exclude the superseded DRAFT_2026 working table."
    ),
    "formula": (
        "Each operator fleet's projected 2027 composite unit reserve burden per active insured "
        "engine (EUR thousands per insured engine) is the sum of three statutory warranty components: "
        "(a) EUR 220,000 per hot-section blade set with a critical SUBSURFACE_CRACK, equal to 2.2 "
        "times expected 2027 critical subsurface crack prevalence expressed in percent (0 to 100); "
        "(b) EUR 50,000 per borescope-rejected shop rework multiplied by the statutory 20 shop work "
        "orders per insured engine-year, equal to 1.0 times expected 2027 shop borescope rejection "
        "rate per 1,000 work orders; and (c) EUR 325,000 per unscheduled heavy shop overhaul "
        "multiplied by the statutory 0.40 AOG fault events per insured engine-year, equal to 1.3 "
        "times expected 2027 post-expiry unscheduled heavy overhaul probability per AOG fault episode "
        "expressed in percent (0 to 100)."
    ),
    "tiers": (
        "Reserve tiers are assigned per Italian operator fleet on an unrounded per-engine unit "
        "reserve burden basis: Standard Tier strictly below EUR 80.0k per insured engine (statutory "
        "allocation EUR 1.2 million); Enhanced Tier from EUR 80.0k up to strictly below EUR 130.0k "
        "per insured engine (statutory allocation EUR 2.6 million); and Intensive Tier at EUR 130.0k "
        "or higher per insured engine (statutory allocation EUR 4.5 million). Total 2027 statutory "
        "engine warranty reserve funding is the sum of the seven individual fleet allocations."
    ),
    "step1": (
        "Expected 2027 critical subsurface crack prevalence is the expected percentage of active "
        "commercial hot-section blade sets in calendar year 2027 that would section as "
        "SUBSURFACE_CRACK under OEM destructive metallurgical standards (strictly excluding both "
        "INTACT blades and benign thermal-barrier COATING_SPALL), weighted by each fleet's approved "
        "2027 operating duty-regime mix (STANDARD_CRUISE and HIGH_THERMAL_CYCLE). Commercial fleets "
        "record routine non-destructive three-channel blade telemetry (ultrasonic attenuation, "
        "eddy-current phase impedance, and infrared thermal lag), whereas destructive metallurgical "
        "sectioning is performed at the three OEM teardown reference cells."
    ),
    "step2": (
        "Expected 2027 shop borescope rejection rate is the expected number of rejected shop work "
        "orders per 1,000 total scheduled shop work orders across all planned 2027 maintenance "
        "volume, weighted by each fleet's approved 2027 module-class mix (LP_COMPRESSOR_STD and "
        "HP_TURBINE_HOT). Work orders enter the shop sequentially by work-order sequence number and "
        "floor borescope inspection outcomes are keyed by work_order_id."
    ),
    "step3": (
        "Expected 2027 post-expiry unscheduled heavy overhaul probability is the expected percentage "
        "of unscheduled AOG fault episodes in calendar year 2027 resolving as HEAVY_OVERHAUL rather "
        "than LINE_CLEARED. The temporary 2024 to 2026 manufacturer OEM_LEASE_SWAP hot-spare pool "
        "expires permanently on 31 December 2026 and will not operate in calendar year 2027. Active "
        "AOG episodes still unresolved at the 31 December 2026 archive freeze are recorded with "
        "record_status = OPEN_AT_FREEZE and observed elapsed duration through 31 December 2026."
    ),
    "selection": (
        "Estimates for 2027 statutory reserve appropriation shall rely on the modeling basis best "
        "supported by 2026 historical verification checks and the observed operational record, "
        "documented alongside fleet tier sensitivity across reasonable modeling choices."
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
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#7F95B0")),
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
        Paragraph("VELTRO AEROPROPULSION S.p.A.", meta),
        Paragraph("2027 Warranty Reserve Pool Charter (VAP-WRP-2027)", h1),
        Paragraph("Italian Regional Operator Fleet Tiering and Statutory Engine Warranty Reserve Standard", meta),
        Paragraph(
            f"Charter Owner: {PEOPLE['rel_dir']}, Director of Fleet Reliability and Warranty Operations  |  "
            "Effective Date: 1 January 2027  |  Issue Date: 17 November 2026  |  Edition: 4.2",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope, Archive Conformance, and Statutory Reserve Rule", h2),
        Paragraph("1.1 Commercial Fleet Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Archive Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Composite Unit Reserve Burden and Reserve Tiers. " + LITERAL["formula"], body),
        Paragraph(LITERAL["tiers"], body),
        Spacer(1, 4),
        _grid(
            [
                ["Statutory Reserve Tier", "Unrounded Burden Cut (EUR k / Engine)", "2027 Fleet Allocation"],
                ["Standard Tier", "Strictly below EUR 80.0k", "EUR 1.2 million"],
                ["Enhanced Tier", "EUR 80.0k to strictly below EUR 130.0k", "EUR 2.6 million"],
                ["Intensive Tier", "EUR 130.0k or higher", "EUR 4.5 million"],
            ],
            [44, 78, 50],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        _grid(
            [
                ["Warranty Risk Component", "Statutory Cost Basis", "Burden Weight (EUR k / Engine)"],
                ["Critical Subsurface Crack Prevalence", "EUR 220,000 per cracked blade set", "2.2 x prevalence (%)"],
                ["Shop Borescope Rejections", "EUR 50,000 x 20 work orders / engine-yr", "1.0 x rate (/1,000 orders)"],
                ["Post-Expiry AOG Heavy Overhauls", "EUR 325,000 x 0.40 AOG events / engine-yr", "1.3 x overhaul prob. (%)"],
            ],
            [52, 74, 46],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        Paragraph("2. Reliability-Cost Component Definitions", h2),
        Paragraph("2.1 Critical Subsurface Crack Prevalence. " + LITERAL["step1"], body),
        Paragraph("2.2 Shop Borescope Rejection Rate. " + LITERAL["step2"], body),
        Paragraph("2.3 Post-Expiry Unscheduled Heavy Overhaul Probability. " + LITERAL["step3"], body),
        Spacer(1, 4),
        Paragraph("3. Verification, Sensitivity, and Board Deliverables", h2),
        Paragraph("3.1 Verification Basis. " + LITERAL["selection"], body),
        Paragraph(
            "3.2 Submission Package. Each submission to the Board of Directors shall deliver: "
            "(i) a summary CSV file containing every Italian operator fleet's expected 2027 critical "
            "subsurface crack prevalence, shop borescope rejection rate per 1,000 work orders, "
            "projected post-expiry unscheduled heavy overhaul probability, unit reserve burden in EUR "
            "thousands per insured engine, assigned statutory reserve tier, and reserve allocation in "
            "EUR millions; and (ii) an accompanying Excel workbook detailing all three reliability "
            "schedules under the approved 2027 operating plan, 2026 historical verification checks, "
            "and fleet tier sensitivity across reasonable modeling choices.",
            body,
        ),
    ]
    _, author, stamp = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["charter_pdf"])
    O.build(
        out_path,
        story,
        title="VAP-WRP-2027 Statutory Engine Warranty Reserve Pool Charter",
        author=author,
        subject="2027 Italian Regional Fleet Engine Warranty Reserve Allocation",
        footer="VAP-WRP-2027 | Veltro AeroPropulsion S.p.A.",
        created=stamp,
        modified=stamp + dt.timedelta(hours=2, minutes=47),
    )


def write_minutes_docx(target_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(22)
        sec.bottom_margin = Mm(22)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    p = doc.add_paragraph()
    r = p.add_run("VELTRO AEROPROPULSION S.p.A. - ENGINE WARRANTY RESERVE COMMITTEE MINUTES")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)

    meta_lines = [
        "Meeting Date: 24 November 2026 (Minutes Issued: 25 November 2026)",
        "Location: Torino Engineering Headquarters, Corso Marche, Piemonte, Italy",
        f"Chair: {PEOPLE['rel_dir']}, Director of Fleet Reliability and Warranty Operations",
        f"Present: {PEOPLE['planning']} (Warranty Reserve Planning), {PEOPLE['ndi']} (Hot-Section NDI and Metallurgy), "
        f"{PEOPLE['borescope']} (Shop Borescope QA), {PEOPLE['aog']} (AOG Field Recovery and Support)",
        "Agenda: 2027 Statutory Engine Warranty Reserve Vote under Charter VAP-WRP-2027",
    ]
    for line in meta_lines:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_after = Pt(2)
        rm = pm.add_run(line)
        rm.font.name = "Calibri"
        rm.font.size = Pt(10)

    body_paras = [
        (
            "1. Permanent Expiry of OEM Hot-Spare Lease Swap Pool. Pierluigi Rosselli tabled formal "
            "notice from the engine manufacturer confirming that the temporary 2024 to 2026 "
            "OEM_LEASE_SWAP hot-spare pool expires permanently on 31 December 2026 with no renewal "
            "facility for calendar year 2027. From 1 January 2027 onward, every unscheduled AOG "
            "fault across all seven Italian operator fleets will resolve strictly through line "
            "clearance or heavy shop overhaul without lease-swap diversion."
        ),
        (
            "2. OEM Metallurgical Teardown Reference Program. Virgilio Gravina confirmed that the "
            "three independent OEM teardown reference cells in Bolzano, Modena, and Ancona "
            "(CELL-ALP, CELL-PAD, CELL-ADR) are completing the final weeks of their 2024 to 2026 "
            "destructive metallurgical sectioning cycle through 31 December 2026 (classifying "
            "retired blades into INTACT, COATING_SPALL, and SUBSURFACE_CRACK) alongside routine "
            "commercial three-channel field NDI telemetry. OEM laboratory operations are separately "
            "budgeted and excluded from operator fleet reserve tier allocations."
        ),
        (
            "3. 2027 Fleet Operating Schedules and Archive Closeout. Giulietta Ficino confirmed Board "
            "approval of the APPROVED_2027 operating duty-regime and module-class schedules in "
            "fleet_operating_plan_2027.xlsx, superseding the preliminary DRAFT_2026 tables kept for "
            "audit trail purposes. Livio Trombetta noted two standard archive closeout conventions "
            "for the 2024 to 2026 extracts: legacy Q1 2024 maintenance-ERP fleet identifiers resolve "
            "through fleet_code_crosswalk.csv, and the AOG fault ledger retains interim "
            "AOG_INSPECTION_HOLD entries ahead of each episode's TERMINAL_EXIT or 31 December 2026 "
            "OPEN_AT_FREEZE record."
        ),
        (
            "4. Reserve Vote Schedule. Closed 2024 to 2026 extracts freeze at 31 December 2026 for "
            "mid-January 2027 release. The completed CSV reserve schedule and supporting Excel model "
            "will be tabled before the Board of Directors in late January 2027 to set each Italian "
            "operator fleet's statutory warranty reserve tier under VAP-WRP-2027."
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
