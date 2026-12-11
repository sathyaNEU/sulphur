#!/usr/bin/env python3
"""Generate the 3 LibreOffice Writer PDFs for ag_task3 v2 (IRVEP Portugal) via officepdf.build."""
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

ORG = "Instituto Regional de Vigilancia Epidemiologica de Portugal (IRVEP)"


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

    # 1. Governing Standard PDF (IRVEP-SURV-2027)
    s1 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("2027 Winter-Spring Surveillance Response Standard (IRVEP-SURV-2027)", st["title"]),
        Paragraph(
            "Document Ref: IRVEP-SURV-2027  |  Approved: 14 December 2026  |  Effective: 31 December 2026  |  "
            "Approved by: Bernardo Faria (Director of Regional Epidemiological Surveillance) & Luana Figueiredo",
            st["sub"],
        ),
        Paragraph("1. Scope, Active District Roster, and Activation Rule", st["h1"]),
        Paragraph(
            "<b>1.1 Eligible Districts and Threshold:</b> As of 31 December 2026, each active regional health "
            "district carried on the approved 2027 surveillance roster (status ACTIVE_2027: NORT-POR, CENT-COI, "
            "LISB-TEJ, ALEN-EVO, ALGA-FAR, and BEIR-VIS) is classified independently for the 2027 winter-spring "
            "surveillance cycle. Superseded preliminary 2026 working drafts (status DRAFT_2026) in district rosters "
            "and environmental outlook tables are excluded from statutory triage. A district is designated "
            "<b>STAGE_2_RESPONSE</b> if and only if its Combined Winter-Spring 2027 Surveillance Anomaly Index "
            "reaches at least <b>90 excess episodes per 100,000 resident-months</b> (inclusive). Any district "
            "strictly below 90 remains on <b>STAGE_1_MONITORING</b>. Classifications are independent per district "
            "with no fixed cap on the number of districts activated.",
            st["body"],
        ),
        _tbl(
            [
                ["Surveillance Designation", "Combined Anomaly Index (per 100k resident-months)", "Operational Action"],
                ["STAGE_2_RESPONSE", ">= 90 (inclusive)", "Activate regional rapid-response teams and clinical surge triage"],
                ["STAGE_1_MONITORING", "< 90 (strictly below)", "Maintain routine weekly sentinel reporting and surveillance"],
            ],
            [135, 165, 185],
        ),
        Spacer(1, 5),
        Paragraph(
            "<b>1.2 Scope Exclusions:</b> Statutory surveillance anomaly calculations cover clinical syndromic "
            "consultations, regional patient encounter histories, and environmental sentinel assay records. "
            "Non-clinical administrative support and facility overhead records sit outside epidemiological "
            "surveillance scope and do not enter any component rate.",
            st["body"],
        ),
        Paragraph("2. Combined Surveillance Anomaly Index Accounting Identity", st["h1"]),
        Paragraph(
            "For every approved regional health district, the Combined Winter-Spring 2027 Surveillance Anomaly Index "
            "(excess episodes per 100,000 resident-months) equals the exact unweighted additive sum of three mutually "
            "exclusive component rates computed to full floating-point precision before applying the 90 line:",
            st["body"],
        ),
        Paragraph(
            "<b>Combined Anomaly Index = Local-Origin Transmission Anomaly (A1) "
            "+ 36-Month Washout Incident Episode Excess (A2) "
            "+ Environmental-Sentinel Excess Incidence (A3)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Component A1 (Local-Origin Transmission Anomaly):</b> Each district's average weekly locally "
            "originated syndromic excess consultation rate (per 100,000 resident-months) over the 2024-2026 clinic "
            "archive, measuring transmission originating within that district net of imported inter-district spillovers.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Component A2 (36-Month Washout Incident Episode Excess):</b> Each district's annual 2026 new "
            "incident episode rate per 100,000 enrolled sentinel-catchment resident-months (12 times enrolled "
            "catchment population in hundreds of thousands from the approved 2027 roster). An encounter qualifies "
            "as a new incident episode when the patient had zero clinical episodes during the preceding 36 months, "
            "evaluated on a comparable 36-month washout basis across all six active districts regardless of staggered "
            "electronic health record onboarding dates.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Component A3 (Environmental-Sentinel Excess Incidence):</b> Each district's projected "
            "Winter-Spring 2027 environmental-sentinel excess incidence (per 100,000 resident-months), equal to "
            "its underlying district baseline rate plus the expected excess incidence associated with its approved "
            "2027 standardized environmental sentinel load outlook on the true underlying environmental exposure scale.",
            st["bul"],
        ),
        Paragraph("3. Required Filing Deliverables", st["h1"]),
        Paragraph(
            "The surveillance review is filed through two linked work products: (1) a linked Excel workbook "
            "carrying every active district's three component rates (A1, A2, A3), combined anomaly index, "
            "margin against 90, final designation, supporting schedules, and validation checks; and (2) an "
            "executive slide deck leading with the districts crossing the Stage 2 activation line alongside "
            "their component rate breakdowns.",
            st["body"],
        ),
        Paragraph("Issued under IRVEP Statutory Surveillance Mandate 2027. Archive close: 31 December 2026.", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "IRVEP_Surveillance_Response_Standard_2027.pdf"),
        s1,
        title="IRVEP 2027 Winter-Spring Surveillance Response Standard",
        author="Bernardo Faria",
        subject="IRVEP-SURV-2027 Statutory Surveillance Standard",
        footer="IRVEP Portugal | IRVEP-SURV-2027 (Approved 14 December 2026)",
        created=dt.datetime(2026, 12, 14, 16, 10, 0),
        modified=dt.datetime(2026, 12, 14, 16, 10, 0),
    )

    # 2. Systems & Data Architecture Guide PDF (dated 31 December 2026)
    s2 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("Surveillance Data Architecture & Warehouse Operations Guide (IRVEP-SYS-2026)", st["title"]),
        Paragraph(
            "Document Ref: IRVEP-SYS-2026  |  Published: 31 December 2026  |  "
            "Prepared by: Sara Correia (Lead Epidemiological Data Systems Engineer) & Edgar Paiva",
            st["sub"],
        ),
        Paragraph("1. Identifier Harmonization, Date Encoding, and Warehouse Hygiene", st["h1"]),
        Paragraph(
            "<b>1.1 Legacy Authority Code Transition and Dates:</b> On 1 January 2025, IRVEP transitioned regional "
            "surveillance warehouses from legacy Regional Health Authority codes (ARS-01 through ARS-06) to canonical "
            "six-character district identifiers (NORT-POR, CENT-COI, LISB-TEJ, ALEN-EVO, ALGA-FAR, BEIR-VIS). All "
            "records dated on or before 31 December 2024 carry legacy ARS identifiers and map one-to-one through the "
            "district code crosswalk table. Municipal clinic gateways emit dates in either ISO format (YYYY-MM-DD) or "
            "Portuguese day-first format (DD/MM/YYYY), all representing calendar dates through 31 December 2026.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Replication Deduplication:</b> Nightly batch replication feeds occasionally replay exact duplicate "
            "records sharing identical primary observation identifiers across syndromic, patient encounter, and "
            "environmental assay extracts. Conformed analytical datasets retain one record per unique primary identifier.",
            st["body"],
        ),
        Paragraph("2. Weekly Clinic Syndromic Network and Referral Corridors", st["h1"]),
        Paragraph(
            "The weekly clinic syndromic panel covers 144 sentinel outpatient clinics (24 per active district) across "
            "156 epidemiological weeks from January 2024 through December 2026 (week indices 0 through 155), reporting "
            "weekly syndromic excess consultation rates per 100,000 resident-months. Directed inter-district commuter "
            "and tertiary hospital-referral flows are filed in the 2026 referral flow matrix pairing each upstream "
            "origin district with each downstream destination district.",
            st["body"],
        ),
        Paragraph("3. Patient EHR Encounter Archive and Staggered Platform Cutovers", st["h1"]),
        Paragraph(
            "Patient-level clinical encounter histories span January 2020 through December 2026 (month indices 0 through "
            "83), recording encounter date, district, patient clinical risk tier (CHRONIC_HIGH or GENERAL), and syndrome "
            "category. Regional hospital networks onboarded onto the unified SClinico-Core warehouse on staggered dates "
            "documented in the 2026 platform cutover log: NORT-POR, LISB-TEJ, and BEIR-VIS loaded continuous histories "
            "from January 2020 (month 0); CENT-COI and ALEN-EVO onboarded in January 2022 (month 24); and ALGA-FAR "
            "migrated from its legacy MedSul system on 1 July 2025 (month 66), leaving pre-July 2025 Algarve encounters "
            "absent from the central warehouse.",
            st["body"],
        ),
        Paragraph("4. Environmental Sentinel Surveillance and Laboratory QA Replicates", st["h1"]),
        Paragraph(
            "Routine 2024-2026 weekly environmental sentinel exposure readings and local excess incidence are archived "
            "across two analyzer platforms: mobile FIELD_PORTABLE field units and stationary REGIONAL_LAB benchtop "
            "instruments. Under IRVEP's 2025-2026 laboratory quality assurance program, 2,400 routine samples were "
            "split blindly into duplicate aliquots (Split A and Split B) analyzed independently on the same platform "
            "tier alongside site-level sentinel excess incidence. Approved 2027 winter-spring standardized "
            "environmental sentinel load outlooks are filed separately by district.",
            st["body"],
        ),
        Paragraph("Data Warehouse Operations Close: 31 December 2026 (Lisbon / Porto).", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "IRVEP_Surveillance_Systems_Guide_2026.pdf"),
        s2,
        title="IRVEP Surveillance Data Architecture & Systems Guide",
        author="Sara Correia",
        subject="IRVEP-SYS-2026 Warehouse & Surveillance Operations Guide",
        footer="IRVEP Portugal | IRVEP-SYS-2026 (31 December 2026)",
        created=dt.datetime(2026, 12, 31, 9, 15, 0),
        modified=dt.datetime(2026, 12, 31, 9, 15, 0),
    )

    # 3. Distractor PDF: Cold-Chain Refrigerated Fleet Inspection Summary (Jan-Oct 2026 YTD, dated 20 Nov 2026)
    s3 = [
        Paragraph("IRVEP ADMINISTRATIVE SUPPORT DIVISION -- FLEET LOGISTICS", st["sub"]),
        Paragraph("Regional Cold-Chain Refrigerated Fleet Inspection Summary (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(
            "Document Ref: IRVEP-FLEET-2026-10  |  Issued: 20 November 2026  |  "
            "Prepared by: Matias Neves (Fleet Maintenance Coordinator) & Isabela Neto",
            st["sub"],
        ),
        Paragraph("1. Preventive Maintenance and Depot Utilization", st["h1"]),
        Paragraph(
            "Between 1 January 2026 and 31 October 2026, IRVEP operated 28 temperature-controlled light commercial "
            "vans across six regional administrative depots for routine courier and supply distribution. Scheduled "
            "brake, tyre, and refrigeration compressor workshop visits achieved 96.4% on-time completion across 112 "
            "service events. Fleet diesel consumption averaged 9.6 litres per 100 km across 1,075,760 YTD kilometres.",
            st["body"],
        ),
        _tbl(
            [
                ["Depot City", "Active Vans", "YTD Distance (km)", "Workshop Visits", "Fuel Economy (L/100km)"],
                ["Porto", "6", "241,800", "23", "9.4"],
                ["Coimbra", "4", "152,300", "17", "9.5"],
                ["Lisboa", "7", "268,900", "26", "9.9"],
                ["Evora", "4", "146,100", "15", "9.7"],
                ["Faro", "3", "118,400", "13", "9.3"],
                ["Viseu", "4", "148,260", "18", "9.6"],
            ],
            [95, 80, 110, 95, 105],
        ),
        Spacer(1, 5),
        Paragraph("2. Cargo Thermal Datalogger Calibration and Lease Schedule", st["h1"]),
        Paragraph(
            "All 28 cargo hold dataloggers passed annual ISO 17025 probe verification within the 2 to 8 degree Celsius "
            "specification band. Two 2019 diesel vans at Evora and Viseu are scheduled for standard lease turnover in "
            "Q2 2027 under administrative facility overhead, while municipal permits for four pilot electric van bays "
            "remain under routine review.",
            st["body"],
        ),
        Paragraph("Administrative Logistics Unit | Jan-Oct 2026 YTD Fleet Status.", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "irvep_cold_chain_fleet_audit_2026.pdf"),
        s3,
        title="IRVEP Regional Cold-Chain Fleet Inspection Summary (Jan-Oct 2026)",
        author="Matias Neves",
        subject="IRVEP-FLEET-2026-10 Administrative Fleet Maintenance",
        footer="IRVEP Administrative Support | Fleet Summary (20 November 2026)",
        created=dt.datetime(2026, 11, 20, 14, 45, 0),
        modified=dt.datetime(2026, 11, 20, 14, 45, 0),
    )


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice PDFs for ag_task3.")
