#!/usr/bin/env python3
"""Generate authentic BC health-authority PDFs for ag_task7/target/ via officepdf.py (LibreOffice 24.2).

Uses ReportLab platypus Flowables (Paragraph, Spacer, Table) as required by officepdf.build().
Pins all statutory accounting definitions (WHAT only, zero method announcements or leak cues).
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

TARGET_DIR = os.path.join(os.path.dirname(HERE), "target")
PST = dt.timezone(dt.timedelta(hours=-8))


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.4, leading=10.8, spaceAfter=3.0)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.4, leading=13.8, spaceAfter=2.2)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.2, leading=11.4,
                            spaceBefore=4.5, spaceAfter=1.8, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=7.9, leading=9.8)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=7.9, leading=9.8)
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
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDF1F7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def generate_docs():
    os.makedirs(TARGET_DIR, exist_ok=True)
    body, h1, h2, cell, hdr = _styles(compact=True)

    # 1. Governing Benchmarking Circular: pcha_2027_benchmarking_circular.pdf
    story1 = [
        Paragraph("PACIFIC CASCADE HEALTH AUTHORITY | FINANCE &amp; QUALITY CIRCULAR PCHA-2027-04", h2),
        Paragraph("2027 Acute Inpatient Cost Benchmarking Review: Accounting Basis &amp; Tier Criteria", h1),
        Paragraph("Issued: 2027-01-20 | From: Nicole Rose, Chief Financial Officer &amp; Elizabeth Keller, VP Clinical Quality", body),
        Spacer(1, 2.5),
        Paragraph("1. Scope and Additive Acute Episode Cost Definition", h2),
        Paragraph(
            "1.1 For the 2027 provincial acute-care benchmarking review, all seven Pacific Cascade Health Authority "
            "acute hospitals (VICT-GEN, NANA-REG, KELO-MED, KAML-RIV, PG-NORTH, VERN-VAL, and COUR-BAY) are evaluated on "
            "true 2027 risk-adjusted acute inpatient cost per episode in Canadian dollars (CAD/episode), covering the "
            "APPROVED 2027 acute inpatient volume schedule in pcha_2027_hospital_gl_and_capacity.xlsx.", body),
        Paragraph(
            "1.2 Hospital discharge abstracts capture direct acute ward and surgical care costs excluding regional "
            "shared diagnostic hub operations, inter-hospital acute-to-step-down transfer and alternate-level-of-care (ALC) "
            "carrying costs, and provincial case-mix index (CMI) audit restatements. Under authority double-entry cost "
            "accounting, each hospital's true 2027 risk-adjusted acute cost per episode equals the exact additive sum of "
            "four components (without rescaling diagnostic or transfer streams by CMI): (a) Baseline Direct Inpatient Cost "
            "per Reported CMI Unit, defined as total hospital direct inpatient cost divided by total hospital reported CMI "
            "units; plus (b) Shared Diagnostic Hub Cost per Acute Episode reconciling actual weekly regional hub "
            "general-ledger expenditure across ordered diagnostic modalities; plus (c) Attributed Inter-Hospital Transfer "
            "and ALC Wait Cost per Acute Episode evaluated directly at each hospital's budgeted 2027 steady-state step-down "
            "occupancy (proj_2027_stepdown_occ in Hospital_Budget_2027) and approved 2027 ambulance and ALC bed-day rates; "
            "plus (d) Case-Mix Cost Adjustment equal to total direct inpatient cost per reference-benchmarked CMI unit "
            "minus baseline direct inpatient cost per reported CMI unit, anchored to the Provincial Reference Consensus "
            "Panel standard at Victoria General Hospital and Kelowna Medical Centre (zero reference discrepancy).", body),
        KeepTogether([
            Paragraph("1.3 Hospitals are classified independently against 2027 benchmarking thresholds using inclusive lower bounds:", body),
            _grid([
                ["2027 Benchmarking Tier", "Risk-Adjusted Acute Cost (CAD/Episode)", "Governance Action"],
                ["Remediation Required", "CAD 11,500 or more", "Mandatory clinical and operational cost remediation plan"],
                ["Peer Watchlist", "CAD 9,800 to under CAD 11,500", "Quarterly finance and quality variance monitoring"],
                ["Benchmark Efficient", "Under CAD 9,800", "Retained as provincial acute efficiency reference"],
            ], [46, 54, 70], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Register Conventions and Benchmarking Deliverable", h2),
        Paragraph(
            "2.1 All valuations rely strictly on APPROVED 2027 schedule rows in pcha_2027_hospital_gl_and_capacity.xlsx "
            "rather than superseded fall planning drafts, with pre-April 2026 legacy facility codes resolved via "
            "hospital_code_crosswalk.csv, calendar dates normalized across clinical and financial extracts, and regional "
            "hub ledger amounts standardized into Canadian dollars (CAD).", body),
        Paragraph(
            "2.2 Finance and Analytics will deliver one Excel benchmarking workbook (pcha_hospital_benchmarking_model_2027.xlsx) "
            "reporting each hospital's four-component CAD episode cost bridge, cross-specification sensitivity range across "
            "alternative empirical estimators, and 2027 tier classification, alongside unweighted hospital averages for the "
            "Remediation Required and Peer Watchlist groups, full-system episode-weighted acute cost per episode across "
            "approved 2027 episodes, total 2027 risk-adjusted acute inpatient spend (CAD millions), and explicit breakouts "
            "for Kamloops Riverside's shared diagnostic spend per episode, Prince George Northern's post-acute transfer and "
            "wait cost per episode, and Vernon Valley's case-mix cost adjustment per episode.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "pcha_2027_benchmarking_circular.pdf"),
        story1,
        title="PCHA 2027 Acute Inpatient Cost Benchmarking Circular",
        author="Nicole Rose",
        subject="Circular PCHA-2027-04 Acute Benchmarking Definitions",
        created=dt.datetime(2027, 1, 19, 10, 10, 0, tzinfo=PST),
        modified=dt.datetime(2027, 1, 20, 8, 35, 14, tzinfo=PST),
        header="Pacific Cascade Health Authority | Circular PCHA-2027-04",
        footer="Issued 2027-01-20 | Finance & Quality Standards Secretariat",
        producer="LibreOffice 24.2",
    )

    # 2. Operational Clinical Systems Note: regional_clinical_systems_note.pdf
    b2, h1_2, h2_2, _, _ = _styles(compact=False)
    story2 = [
        Paragraph("PACIFIC CASCADE HEALTH AUTHORITY | CLINICAL INFORMATION &amp; SHARED SERVICES", h2_2),
        Paragraph("Regional Diagnostic Hubs, Step-Down Transfers, and Chart Audit Operations (CS-2027-02)", h1_2),
        Paragraph("Prepared by: Dennis Wells, Director of Diagnostic &amp; Transfer Operations &amp; Douglas Jordan, Health Information Management | Date: 2027-01-16", b2),
        Spacer(1, 3.0),
        Paragraph("1. Shared Regional Diagnostic Hubs and Legacy Chargebacks", h2_2),
        Paragraph(
            "Advanced imaging and pathology services across our seven hospitals are operated by three shared regional hubs: "
            "Vancouver Island Hub (HUB-VAN-ISL), Okanagan-Thompson Hub (HUB-OKAN-THOMP), and Northern BC Hub (HUB-NORTH-BC). "
            "Throughout 2026, clinical requisitions posted a legacy flat internal chargeback of CAD 305 per test unit across "
            "all four modalities (3-Tesla MRI, PET-CT, molecular pathology, and routine automated lab panels), while actual "
            "weekly hub operating costs were recorded on regional hub general-ledger statements. Prior to the April 1, 2026 "
            "ERP cutover, Q1 hub ledger extracts reported values in thousands of Canadian dollars (CAD_K) alongside legacy "
            "facility codes and Canadian day/month/year dates.", b2),
        Paragraph("2. Acute-to-Step-Down Transfers and 2027 Northern Ward Consolidation", h2_2),
        Paragraph(
            "Acute patients cleared for sub-acute rehabilitation or convalescent placement transfer to each hospital's "
            "designated regional step-down facility via BC inter-facility ambulance transport. When receiving step-down "
            "bed occupancy tightens during seasonal respiratory surges or bed closures, originating acute hospitals incur "
            "alternate-level-of-care (ALC) waiting days until placement occurs. For fiscal 2027, Northern Health has "
            "scheduled an 18-bed transitional ward renovation and consolidation at Northern Regional Step-Down (SD-NORTH-REG), "
            "reflected in the approved 2027 steady-state step-down occupancy schedule.", b2),
        Paragraph("3. Provincial Chart Review Programme", h2_2),
        Paragraph(
            "During 2026, twelve travelling physician reviewers audited sampled inpatient abstracts across overlapping "
            "pairs of Pacific Cascade hospitals to compare hospital-coded CMI against bedside clinical charts. In parallel, "
            "the Provincial Reference Consensus Panel conducted consensus reference chart reviews at Victoria General "
            "Hospital and Kelowna Medical Centre to establish the provincial CMI reference benchmark.", b2),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "regional_clinical_systems_note.pdf"),
        story2,
        title="PCHA Regional Clinical Systems and Shared Services Note",
        author="Dennis Wells",
        subject="Shared Diagnostic Hubs, Transfers, and Coding Audit Operations",
        created=dt.datetime(2027, 1, 15, 11, 5, 0, tzinfo=PST),
        modified=dt.datetime(2027, 1, 16, 14, 22, 40, tzinfo=PST),
        header="Pacific Cascade Health Authority | Memo CS-2027-02",
        footer="Clinical Information & Shared Services | 2027-01-16",
        producer="LibreOffice 24.2",
    )

    # 3. Distractor PDF: volunteer_auxiliary_report_2026.pdf
    story3 = [
        Paragraph("PACIFIC CASCADE HEALTH AUTHORITY | VOLUNTEER &amp; AUXILIARY SERVICES", h2_2),
        Paragraph("2026 Hospital Volunteer Auxiliary Community Impact Summary", h1_2),
        Paragraph("Prepared by: Colton Price, Volunteer Services Coordinator &amp; Robert Benton, Community Relations Lead | Date: 2027-01-14", b2),
        Spacer(1, 3.0),
        Paragraph("1. Volunteer Hours and Gift-Shop Fundraising", h2_2),
        Paragraph(
            "During calendar 2026, 684 active hospital auxiliary volunteers contributed 41,280 community service hours "
            "across information desks, patient wayfinding, inpatient book carts, and hospital gift shops throughout the "
            "Pacific Cascade region. Auxiliary gift shops and seasonal charity raffles raised CAD 312,400 toward lobby "
            "seating upgrades, pediatric playroom supplies, and patient family lounge amenities.", b2),
        Paragraph("2. 2027 Community Recruitment Priorities", h2_2),
        Paragraph(
            "Auxiliary chapters will launch weekend student orientation sessions across Vancouver Island and Okanagan "
            "campuses in spring 2027 to expand outpatient clinic greeting coverage.", b2),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "volunteer_auxiliary_report_2026.pdf"),
        story3,
        title="PCHA 2026 Hospital Volunteer Auxiliary Report",
        author="Colton Price",
        subject="2026 Volunteer Hours and Auxiliary Fundraising",
        created=dt.datetime(2027, 1, 12, 9, 40, 0, tzinfo=PST),
        modified=dt.datetime(2027, 1, 14, 15, 18, 10, tzinfo=PST),
        header="Pacific Cascade Health Authority | Volunteer Services",
        footer="Community Impact Summary | 2027-01-14",
        producer="LibreOffice 24.2",
    )
    print("Generated 3 ag_task7 PDFs via officepdf.py.")


if __name__ == "__main__":
    generate_docs()
