#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 12): Governing narrative documents for
Helvetia Glasfaser AG (HGF):
  1. HGF_SLA_2027_Charter.pdf (Edition 3.4, issued 16 December 2026 after 11 Dec Board ratification)
  2. network_ops_review_minutes_dec2026.docx (Meeting 14 Dec, issued 15 Dec; genuine Swiss telecom
     operations review with routine winter/SBB/ticketing agenda, zero distractor callout, zero
     repetition of Charter ETL checklist, zero telegraphing of modeling complications)

Zero statistical method hints, zero link to noc_transponder_availability_2024_2026.csv, zero em dashes.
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
        "This charter governs the 2027 backbone reinforcement designation across Helvetia Glasfaser "
        "AG's seven Swiss regional optical backbone rings: GEN-01 Geneve, LAU-02 Lausanne, BRN-03 "
        "Bern, BAS-04 Basel, ZUR-05 Zurich, LUG-06 Lugano, and STG-07 St. Gallen."
    ),
    "hygiene": (
        "Legacy Q1 2024 Swiss cantonal ERP ring identifiers map to canonical ring codes through "
        "ring_code_crosswalk.csv. Exact duplicate ingestion records in shift SLA logs, daily "
        "optical-amplifier logs, or field OTDR check exports are removed once on primary record "
        "keys (shift_record_id, amp_day_id, and otdr_check_id). All 2027 operational targets use "
        "the Board-ratified APPROVED_2027 worksheet in backbone_schedule_2027.xlsx and exclude the "
        "superseded DRAFT_2026 working sheet."
    ),
    "formula": (
        "Each regional ring's projected 2027 annual reliability cost per 100 route-km (CHF "
        "thousands per 100 route-km per year) is the additive sum of three statutory cost streams: "
        "(a) CHF 12.50 per SLA-breach outage minute multiplied by 52 operating weeks per year, "
        "equal to 0.65 times expected 2027 weekly SLA-breach protection-switching outage minutes "
        "per 100 route-km; (b) CHF 5.00 per optical-link FEC-degradation event multiplied by 52 "
        "operating weeks per year, equal to 0.26 times expected 2027 steady-state weekly DWDM "
        "optical-link error events per 100 route-km; and (c) the statutory access-node density of "
        "10 distribution nodes per 100 route-km multiplied by expected 2027 annual emergency "
        "splice-closure repair cost per distribution node in CHF thousands, equal to 10.0 times "
        "the per-node annual repair cost."
    ),
    "threshold": (
        "Each ring is designated independently on an unrounded annual reliability cost basis "
        "against the statutory threshold of CHF 240.0k (CHF 240,000) per 100 route-km per year: "
        "rings at CHF 240.0k or higher are designated Mandatory Backbone Reinforcement, and rings "
        "strictly below CHF 240.0k are retained on Routine Maintenance."
    ),
    "step1": (
        "Expected 2027 weekly SLA-breach protection-switching outage minutes per 100 route-km "
        "measures expected weekly outage minutes across 21 eight-hour operating shifts per week "
        "once Helvetia Glasfaser AG transitions on 1 January 2027 from real-time dynamic NOC "
        "protection-capacity dispatching to fixed pre-assigned 2027 protection capacity allocations "
        "(Tbps) set per ring in APPROVED_2027, evaluated under each ring's 2024 to 2026 traffic "
        "load, Alpine weather, shift, and seasonal baseline."
    ),
    "step2": (
        "Expected 2027 steady-state weekly DWDM optical-link FEC-degradation events per 100 "
        "route-km measures expected long-run steady-state weekly error events per 100 route-km "
        "under continuous operation at each ring's approved 2027 sustained optical-amplifier drive "
        "power level (dBm) in APPROVED_2027, evaluated under each ring's 2024 to 2026 vault "
        "thermal and DWDM spectrum utilization baseline."
    ),
    "step3": (
        "Expected 2027 annual access-node emergency splice-closure repair cost per distribution "
        "node (CHF thousands per node-year) measures expected annual emergency field repair "
        "expenditure per distribution node at each ring's approved 2027 target node-level "
        "microbend alert rate in APPROVED_2027 (where field OTDR splice inspections classify each "
        "closure check as MICROBEND_ALERT or OK), evaluated across each ring's 2024 to 2026 "
        "distribution-node age and cabinet-class profile."
    ),
    "verification": (
        "Estimates supporting 2027 backbone reinforcement designations shall be grounded in the "
        "2024 to 2026 operating archives, corroborated by chronological 2026 historical "
        "verification checks scored on observable 2026 operating records, and reported alongside "
        "ring-level sensitivity across reasonable modeling alternatives."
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
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EBF1F5")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#7A8C9E")),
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
        Paragraph("HELVETIA GLASFASER AG", meta),
        Paragraph("2027 Optical Backbone SLA Reliability Charter (HGF-SLA-2027)", h1),
        Paragraph("Swiss Regional Optical Backbone Annual Reliability Cost and Reinforcement Standard", meta),
        Paragraph(
            f"Charter Owner: {PEOPLE['ops_dir']}, Director of National Backbone Operations  |  "
            "Effective Date: 1 January 2027  |  Issue Date: 16 December 2026  |  Edition: 3.4",
            meta,
        ),
        Spacer(1, 6),
        Paragraph("1. Scope, Archive Conformance, and Reinforcement Rule", h2),
        Paragraph("1.1 Regional Ring Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Archive Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Statutory Reliability Cost and Designation Threshold. " + LITERAL["formula"], body),
        Paragraph(LITERAL["threshold"], body),
        Spacer(1, 4),
        _grid(
            [
                ["2027 Ring Designation", "Unrounded Annual Cost (CHF k / 100 route-km)", "Operational Disposition"],
                ["Mandatory Backbone Reinforcement", "CHF 240.0k or higher (CHF 240,000+)", "Capital reinforcement program in 2027"],
                ["Routine Maintenance", "Strictly below CHF 240.0k (< CHF 240,000)", "Standard operating maintenance budget"],
            ],
            [52, 66, 54],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        _grid(
            [
                ["Reliability Cost Stream", "Statutory Unit Tariff and Scaling Basis", "Annual Weight (CHF k / 100 km)"],
                ["Protection-Switching SLA Outages", "CHF 12.50 / outage min x 52 weeks / yr (21 shifts/wk)", "0.65 x weekly outage min / 100 km"],
                ["DWDM Optical-Link FEC Degradation", "CHF 5.00 / error event x 52 weeks / yr", "0.26 x weekly error events / 100 km"],
                ["Access-Node Emergency Splice Repairs", "10 statutory distribution nodes / 100 route-km", "10.0 x annual CHF k / node"],
            ],
            [52, 74, 46],
            cell,
            hdr,
        ),
        Spacer(1, 6),
        Paragraph("2. Reliability Stream Evaluation Definitions", h2),
        Paragraph("2.1 Weekly SLA-Breach Protection-Switching Outage Minutes. " + LITERAL["step1"], body),
        Paragraph("2.2 Steady-State Weekly DWDM Optical-Link Error Events. " + LITERAL["step2"], body),
        Paragraph("2.3 Annual Access-Node Emergency Splice-Closure Repair Cost. " + LITERAL["step3"], body),
        Spacer(1, 4),
        Paragraph("3. Verification and Reporting Deliverables", h2),
        Paragraph("3.1 Chronological Verification. " + LITERAL["verification"], body),
        Paragraph(
            "3.2 Submission Package. Each regional reinforcement review filing shall provide: "
            "(i) a structured JSON summary file containing all seven rings' expected 2027 weekly "
            "SLA outage minutes per 100 route-km, steady-state weekly optical-link error events "
            "per 100 route-km, annual emergency splice repair cost per distribution node, statutory "
            "component costs, composite annual reliability cost per 100 route-km, and 2027 "
            "reinforcement designation; and (ii) an accompanying Excel workbook holding the full "
            "ring breakdown, supporting 2024 to 2026 diagnostics, chronological 2026 verification "
            "checks, and modeling sensitivity.",
            body,
        ),
    ]
    _, author, stamp = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["charter_pdf"])
    O.build(
        out_path,
        story,
        title="HGF-SLA-2027 Optical Backbone SLA Reliability Charter",
        author=author,
        subject="2027 Swiss Regional Optical Backbone Reinforcement Designation Standard",
        footer="HGF-SLA-2027 | Helvetia Glasfaser AG",
        created=stamp,
        modified=stamp + dt.timedelta(hours=2, minutes=32),
    )


def write_minutes_docx(target_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(22)
        sec.bottom_margin = Mm(22)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    p = doc.add_paragraph()
    r = p.add_run("HELVETIA GLASFASER AG - MONTHLY NATIONAL BACKBONE OPERATIONS REVIEW")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)

    meta_lines = [
        "Meeting Date: 14 December 2026 (Minutes Circulated: 15 December 2026)",
        "Location: Bern Network Operations Centre, Worblaufenstrasse, Switzerland",
        f"Chair: {PEOPLE['ops_dir']}, Director of National Backbone Operations",
        f"Present: {PEOPLE['noc_lead']} (NOC Switching Operations), {PEOPLE['dwdm_lead']} (Optical Line Systems), "
        f"{PEOPLE['field_lead']} (Field Access Engineering), {PEOPLE['plan_lead']} (Capital Planning), "
        f"{PEOPLE['gov_lead']} (Infrastructure Governance)",
        "Distribution: Regional NOC Managers and Capital Planning Office",
    ]
    for line in meta_lines:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_after = Pt(2)
        rm = pm.add_run(line)
        rm.font.name = "Calibri"
        rm.font.size = Pt(10)

    body_paras = [
        (
            "1. Winter Ice-Load Patrols and Alpine Aerial Spans. Jose Grob reported that standby "
            "de-icing crews are positioned for the Oberland and Ticino overhead feeder spurs ahead "
            "of the late-December frost advisory. Two pole-mounted splice enclosures above Brig "
            "passed visual seal tests on 9 December and require no winter deferral. Action: Jose "
            "Grob to issue the Q1 2027 alpine vehicle roster by 18 December."
        ),
        (
            "2. SBB Railway-Bridge Conduit Relocation (Olten-Aarau Spur). Raffael Steffen confirmed "
            "that Swiss Federal Railways approved the weekend night-cutover window in March 2027 "
            "for the 1.4 km bridge-deck subduct bypass. Optical continuity testing on the temporary "
            "dark-fiber bypass begins in late January 2027 with zero customer SLA impact expected."
        ),
        (
            "3. Ratification of 2027 Backbone Operating Schedule and Cutover Readiness. Nikolaos "
            "Gut noted that the Executive Board formally ratified APPROVED_2027 in "
            "backbone_schedule_2027.xlsx on 11 December 2026, replacing the October DRAFT_2026 "
            "working sheet. Sabri Seiler confirmed that NOC automation scripts are staged for the "
            "1 January 2027 cutover from manual real-time protection-capacity reallocation to fixed "
            "per-ring protection-capacity commitments across all seven rings. Revised Charter "
            "Edition 3.4 will be issued on 16 December reflecting the ratified schedule."
        ),
        (
            "4. NOC Shift Handoff Ticketing Upgrade and Year-End Archive Freeze. Julian Blum "
            "confirmed that the v4.2 shift-handoff ticketing schema enters shadow testing on "
            "4 January 2027 and will not alter historical log schemas. Regional engineering teams "
            "are completing the final weeks of the 2024 to 2026 operational archive ahead of the "
            "31 December 2026 archive freeze, with January exports scheduled to close by mid-month "
            "ahead of the Q1 reinforcement capital review."
        ),
    ]
    for para in body_paras:
        pb = doc.add_paragraph()
        pb.paragraph_format.space_before = Pt(5)
        pb.paragraph_format.space_after = Pt(4)
        rb = pb.add_run(para)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10)

    out_path = os.path.join(target_dir, F["minutes_docx"])
    doc.save(out_path)


def write_all(target_dir):
    write_charter_pdf(target_dir)
    write_minutes_docx(target_dir)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    write_all(out)
    print("docs written to", out)
