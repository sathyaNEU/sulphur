#!/usr/bin/env python3
"""Generate the 3 LibreOffice-stamped PDFs for ag_task8 v2 (DRPDN Denmark) via officepdf.build."""
from __future__ import annotations

import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

ORG = "Danish Regional Pharmacovigilance and Dispensing Network (DRPDN)"


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#475569")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, leading=17.5, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, leading=12.0, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=navy, spaceBefore=8.5, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.6, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.9, leading=12.4, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=slate, spaceBefore=6),
    )


def _tbl(data, col_widths):
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def build_all_pdfs(target_dir: str) -> None:
    os.makedirs(target_dir, exist_ok=True)
    st = _styles()

    # 1. Governing Standard: DRPDN_Adherence_Intervention_Standard_2027.pdf
    # Pure positive statutory estimands: ZERO method hints, ZERO "rather than" coaching, ZERO distractor names!
    s1 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("2027 National Chronic Therapy Adherence Intervention Standard (DRPDN-ADH-2027)", st["title"]),
        Paragraph(
            "Document Ref: DRPDN-ADH-2027  |  Approved: 15 December 2026  |  Effective: 1 January 2027  |  "
            "Approved by: Herdis Andreasen (Head of National Pharmacovigilance Compliance) & Klara Poulsen",
            st["sub"],
        ),
        Paragraph("1. Scope, Active Regional Networks, and Intervention Line", st["h1"]),
        Paragraph(
            "<b>1.1 Eligible Networks and Statutory Threshold:</b> As of 31 December 2026, each active regional "
            "pharmacy network listed with status ACTIVE_2027 in the 2027 regional roster (AALB-NOR, AARH-MID, "
            "ESBJ-VES, KOBE-HOV, ODEN-SYD, and ROSK-SJA) is evaluated independently for calendar year 2027. "
            "Preliminary schedules marked DRAFT_2026 in roster or 2027 planning workbooks are superseded working "
            "drafts and are excluded from statutory classification. A region is classified "
            "<b>INTERVENTION_REQUIRED</b> if and only if its Combined 2027 Expected Chronic Therapy Non-Persistence "
            "Rate reaches at least <b>160.0 discontinuations per 1,000 chronic patient-years</b> (inclusive). "
            "Any region strictly below 160.0 remains on <b>STANDARD_MONITORING</b>. Classifications are independent "
            "per region with no fixed cap on the number of flagged regions.",
            st["body"],
        ),
        _tbl(
            [
                ["2027 Classification", "Combined Non-Persistence Rate (per 1,000 py)", "Statutory Operational Mandate"],
                ["INTERVENTION_REQUIRED", ">= 160.0 (inclusive)", "Mandate regional pharmacist adherence intervention protocol"],
                ["STANDARD_MONITORING", "< 160.0 (strictly below)", "Maintain routine quarterly pharmacovigilance surveillance"],
            ],
            [140, 170, 175],
        ),
        Spacer(1, 5),
        Paragraph(
            "<b>1.2 Clinical Scope Boundary:</b> Statutory non-persistence calculations cover chronic outpatient "
            "titration adverse-event records, regional routine lapsing and clinical outreach staffing logs, and "
            "formulary renewal-cohort transition records. Non-clinical administrative logistics and general facility "
            "records sit outside clinical pharmacovigilance scope and do not enter any component rate.",
            st["body"],
        ),
        Paragraph("2. Combined Non-Persistence Rate Accounting Identity", st["h1"]),
        Paragraph(
            "For every active regional pharmacy network, the Combined 2027 Expected Chronic Therapy Non-Persistence "
            "Rate (discontinuations per 1,000 chronic patient-years) equals the exact unweighted additive sum of "
            "three mutually exclusive clinical channels evaluated at full precision before applying the 160.0 line:",
            st["body"],
        ),
        Paragraph(
            "<b>Combined Rate = Multi-Cycle Adverse Discontinuation Rate (F1) "
            "+ Outreach-Adjusted Routine Lapsing Rate (F2) "
            "+ Formulary Conversion Discontinuation Rate (F3)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Channel F1 (Multi-Cycle Adverse Discontinuation Rate):</b> Each region's expected 2027 "
            "adverse-event therapy discontinuation rate per 1,000 chronic patient-years evaluated under that "
            "region's approved 2027 cohort refill-cycle mix across consecutive titrated cycles 1 through 6.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Channel F2 (Outreach-Adjusted Routine Lapsing Rate):</b> Each region's expected 2027 "
            "routine therapy lapsing rate per 1,000 chronic patient-years evaluated at that region's approved "
            "2027 enrolled chronic panel size and assigned clinical pharmacist outreach team count.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Channel F3 (Formulary Conversion Discontinuation Rate):</b> Each region's expected 2027 "
            "formulary-associated discontinuation rate per 1,000 chronic patient-years evaluated under that "
            "region's approved 2027 branded-to-biosimilar transition schedule across patient prescription "
            "renewal cohorts.",
            st["bul"],
        ),
        Paragraph("3. Required Regulatory Filing Deliverables", st["h1"]),
        Paragraph(
            "The 2027 adherence intervention review is filed through three synchronized work products: "
            "(1) a linked Excel workbook carrying every active region's three channel rates (F1, F2, F3), "
            "combined non-persistence rate, margin against 160.0, final classification, supporting schedules, "
            "and historical verification diagnostics; (2) a region-level CSV intervention register; and "
            "(3) an executive slide deck leading on the flagged regions alongside their channel breakdown.",
            st["body"],
        ),
        Paragraph("Issued under DRPDN Statutory Pharmacovigilance Mandate 2027. Archive close: 31 December 2026.", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "DRPDN_Adherence_Intervention_Standard_2027.pdf"),
        s1,
        title="DRPDN 2027 National Chronic Therapy Adherence Intervention Standard",
        author="Herdis Andreasen",
        subject="DRPDN-ADH-2027 Statutory Adherence Standard",
        footer="DRPDN Denmark | DRPDN-ADH-2027 (Approved 15 December 2026)",
        created=dt.datetime(2026, 12, 15, 11, 20, 0),
        modified=dt.datetime(2026, 12, 15, 11, 20, 0),
    )

    # 2. Registry & Operations Manual: DRPDN_Dispensing_Registry_Manual_2026.pdf (dated 31 December 2026)
    s2 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("National Dispensing Registry & Clinical Operations Manual (DRPDN-REG-2026)", st["title"]),
        Paragraph(
            "Document Ref: DRPDN-REG-2026  |  Published: 31 December 2026  |  "
            "Prepared by: Valdemar Eriksen (Lead Registry Architect) & Simon Steffensen",
            st["sub"],
        ),
        Paragraph("1. Regional Registry Identifiers and Extract Conventions", st["h1"]),
        Paragraph(
            "Six Danish regional pharmacy networks report into the central DRPDN archive: Aalborg North Jutland "
            "(AALB-NOR), Aarhus Central Jutland (AARH-MID), Esbjerg West Coast (ESBJ-VES), Copenhagen Capital "
            "(KOBE-HOV), Odense Southern Denmark (ODEN-SYD), and Roskilde Zealand (ROSK-SJA). On 1 January 2025, "
            "all regional pharmacy clearinghouses migrated from legacy Danish region codes (DK-R1 through DK-R6) "
            "to canonical eight-character network codes mapped one-to-one in the region crosswalk table. Historical "
            "extracts dated on or before 31 December 2024 carry legacy codes. Regional clearinghouses emit dates "
            "in ISO format (YYYY-MM-DD) or Danish day-first format (DD/MM/YYYY), and nightly sync retries can emit "
            "exact duplicate rows sharing an identical primary observation identifier that are counted once.",
            st["body"],
        ),
        Paragraph("2. Titration Refill-Cycle Adverse Event Registry", st["h1"]),
        Paragraph(
            "The titration adverse-event extract spans 2024 through 2026 and logs individual patient-year exposure "
            "and confirmed adverse-event therapy discontinuations indexed by the patient's consecutive titrated "
            "refill cycle (cycles 1 through 6). Regional cohort demographics evolve as patient panels mature, and "
            "the approved 2027 regional cohort cycle mix schedule specifies each region's projected 2027 share of "
            "patient-years across cycles 1 through 6.",
            st["body"],
        ),
        Paragraph("3. Routine Lapsing Panel and Clinical Pharmacist Outreach Teams", st["h1"]),
        Paragraph(
            "The monthly routine lapsing panel spans 2024 through 2026 and records each region's active chronic "
            "enrolled patient panel (in thousands), assigned clinical pharmacist outreach teams (one or two "
            "dedicated teams per region), monthly patient-years of exposure, and realized routine therapy lapses. "
            "Each assigned clinical pharmacist outreach team operates a standard telephone and pharmacy-callback "
            "case-management desk reviewing overdue refill flags, with 2026 weekly desk case-closure records "
            "archived in the clinical outreach activity log. Approved 2027 regional panel sizes and team "
            "allocations are filed in the 2027 outreach staffing plan.",
            st["body"],
        ),
        Paragraph("4. Formulary Transition Schedule and Annual Prescription Renewal Cohorts", st["h1"]),
        Paragraph(
            "Under national biosimilar dispensing rules, regions adopting the generic multi-dose pen formulary "
            "transition existing chronic patients from branded once-weekly pens onto generic multi-dose pens on "
            "each patient's annual prescription renewal anniversary month on or after the region's effective "
            "transition date. Patients whose annual renewal month has not yet arrived after the effective date "
            "remain on branded pens until their renewal anniversary month. The 2024-2026 formulary registry logs "
            "observation year, observation month, each patient's annual renewal anniversary month (1 through 12), "
            "exposure in patient-years, and formulary-related discontinuations; regional effective dates are filed "
            "in the 2027 formulary transition schedule.",
            st["body"],
        ),
        Paragraph("National Registry Close: 31 December 2026 (Copenhagen / Aarhus).", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "DRPDN_Dispensing_Registry_Manual_2026.pdf"),
        s2,
        title="DRPDN National Dispensing Registry & Clinical Operations Manual",
        author="Valdemar Eriksen",
        subject="DRPDN-REG-2026 Registry Operations Manual",
        footer="DRPDN Denmark | DRPDN-REG-2026 (31 December 2026)",
        created=dt.datetime(2026, 12, 31, 9, 45, 0),
        modified=dt.datetime(2026, 12, 31, 9, 45, 0),
    )

    # 3. Distractor PDF: drpdn_depot_courier_audit_2026.pdf (Jan-Oct 2026 YTD, dated 18 Nov 2026)
    s3 = [
        Paragraph("DRPDN ADMINISTRATIVE OPERATIONS -- REGIONAL DEPOT LOGISTICS", st["sub"]),
        Paragraph("Regional Pharmacy Depot Courier Fleet Inspection Summary (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(
            "Document Ref: DRPDN-LOG-2026-10  |  Issued: 18 November 2026  |  "
            "Prepared by: Grethe Olesen (Fleet Operations Coordinator) & Alf Simonsen",
            st["sub"],
        ),
        Paragraph("1. Preventive Maintenance and Route Utilization", st["h1"]),
        Paragraph(
            "From 1 January 2026 through 31 October 2026, DRPDN operated 34 insulated parcel vans across six "
            "regional administrative distribution depots for routine inter-branch supply deliveries. Scheduled "
            "braking, tyre, and cabin-chiller workshop services reached 97.1% on-time completion across 129 "
            "inspection events. Average fleet fuel economy measured 8.7 litres per 100 km across 1,284,400 YTD km.",
            st["body"],
        ),
        _tbl(
            [
                ["Depot City", "Active Vans", "YTD Distance (km)", "Workshop Visits", "Fuel Economy (L/100km)"],
                ["Copenhagen", "8", "312,400", "29", "9.1"],
                ["Aarhus", "6", "238,600", "23", "8.6"],
                ["Odense", "5", "194,200", "20", "8.5"],
                ["Aalborg", "5", "187,900", "18", "8.4"],
                ["Roskilde", "5", "178,500", "21", "8.8"],
                ["Esbjerg", "5", "172,800", "18", "8.7"],
            ],
            [95, 80, 110, 95, 105],
        ),
        Spacer(1, 5),
        Paragraph("2. Cold-Box Probe Verification and Lease Renewal Pipeline", st["h1"]),
        Paragraph(
            "All 34 cargo temperature loggers completed annual ISO 17025 probe checks within the 2 to 8 degree "
            "Celsius specification band. Three 2020 diesel vans stationed at Aarhus and Esbjerg enter routine "
            "administrative lease renewal in Q2 2027, while depot charging bay permits remain under municipal review.",
            st["body"],
        ),
        Paragraph("Administrative Depot Logistics Unit | Jan-Oct 2026 YTD Summary.", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "drpdn_depot_courier_audit_2026.pdf"),
        s3,
        title="DRPDN Regional Depot Courier Fleet Inspection Summary (Jan-Oct 2026)",
        author="Grethe Olesen",
        subject="DRPDN-LOG-2026-10 Administrative Fleet Maintenance",
        footer="DRPDN Administrative Logistics | Fleet Summary (18 November 2026)",
        created=dt.datetime(2026, 11, 18, 13, 30, 0),
        modified=dt.datetime(2026, 11, 18, 13, 30, 0),
    )


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice PDFs for ag_task8.")
