#!/usr/bin/env python3
"""Generate the 3 LibreOffice-stamped PDFs for ag_task7 v2 (HMHQC Switzerland) via officepdf.build."""
from __future__ import annotations

import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

ZUR = ZoneInfo("Europe/Zurich")
ORG = "Helvetic Mutual Hospital Quality Consortium"
NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#475569")
ICE = colors.HexColor("#EDF2F8")
GRID = colors.HexColor("#CBD5E1")


def _styles():
    ss = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("T", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=NAVY, alignment=0, spaceAfter=4),
        "sub": ParagraphStyle("S", parent=ss["Normal"], fontName="Helvetica-Oblique", fontSize=9.5, leading=13, textColor=SLATE, spaceAfter=10),
        "h2": ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=NAVY, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("B", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#111827"), spaceAfter=6),
    }


def _tbl(headers, rows, widths):
    # Raw-string cells with explicit TableStyle BACKGROUND/TEXTCOLOR (clean rendering under officepdf.build)
    data = [[str(h) for h in headers]] + [[str(c) for c in r] for r in rows]
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#111827")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ICE]),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def build_all_pdfs(target_dir: str) -> None:
    st = _styles()

    # 1. Governing Standard: HMHQC_Quality_Cost_Standard_2027.pdf
    s1 = [
        Paragraph("HMHQC-QUAL-2027: Surgical Episode Cost Remediation Standard", st["title"]),
        Paragraph(f"{ORG} | Statutory Contracting Governance Circular | Effective 2027 Contracting Cycle (Issued December 2026)", st["sub"]),
        Paragraph("1.1 Scope, Population, and Remediation Threshold", st["h2"]),
        Paragraph(
            "This standard governs the annual trustees' benchmarking determination prior to the 2027 cantonal contracting freeze across "
            "all active member hospital networks listed with status ACTIVE_2027 in the consortium network roster. Preliminary schedules marked "
            "DRAFT_2026 are superseded planning records and are excluded from 2027 contracting determinations. Historical archives close at "
            "31 December 2026. Each active cantonal hospital network is evaluated independently in Swiss francs (CHF) per comparable surgical "
            "episode against an inclusive benchmark threshold of CHF 30,500 per episode: networks at or above CHF 30,500 are classified "
            "REMEDIATION_REQUIRED, and networks strictly below CHF 30,500 are classified BENCHMARK_COMPLIANT.",
            st["body"],
        ),
        Paragraph("1.2 Clinical Episode Accounting Boundary", st["h2"]),
        Paragraph(
            "Benchmark determinations cover direct clinical surgical episodes, settled post-operative complications, and acute inpatient ward "
            "overruns only. Non-clinical facility operations and administrative support services sit outside clinical episode cost accounting "
            "and do not enter any component.",
            st["body"],
        ),
        Paragraph("2. Statutory Three-Component Episode Cost Definition", st["h2"]),
        Paragraph(
            "Each active network's 2027 Total Comparable Surgical Episode Cost (CHF per episode) is the exact additive sum of three mutually "
            "exclusive statutory components computed at full precision before final classification:",
            st["body"],
        ),
        _tbl(
            ["Component", "Statutory Title", "Basis and Accounting Scope"],
            [
                ["C1", "Originating-Hub Bundled Complication Cost", "Expected settled post-operative complication cost per episode attributed to the patient's pre-operative staging hub across the equal one-third reference procedure mix (CARDIAC_VALVE, ORTHO_REVISION, VASCULAR_GRAFT)."],
                ["C2", "Reference-Acuity Baseline Surgical Cost", "Expected inpatient surgical episode cost per case evaluated at the consortium reference pre-operative clinical acuity level (X* = 0.0) across the network's surgical caseload."],
                ["C3", "Surgical-Originated Bottleneck Overrun Cost", "Cumulative 2024 to 2026 ward length-of-stay overrun cost (CHF) for incidents originating in SURGICAL_THEATRE divided by the network's active overrun episode denominator in the 2027 roster."],
            ],
            [0.95, 1.95, 3.7],
        ),
        Spacer(1, 8),
        Paragraph("3. Trustee Filing Requirements", st["h2"]),
        Paragraph(
            "The benchmarking submission to the Board of Trustees consists of a linked Excel workbook presenting each active network's "
            "2027 compliance verdict (REMEDIATION_REQUIRED or BENCHMARK_COMPLIANT), Total Comparable Surgical Episode Cost, threshold margin "
            "against CHF 30,500, and separate schedules reconciling C1, C2, and C3 with supporting historical verification checks.",
            st["body"],
        ),
    ]
    officepdf.build(
        os.path.join(target_dir, "HMHQC_Quality_Cost_Standard_2027.pdf"),
        s1,
        title="HMHQC Surgical Episode Cost Remediation Standard 2027",
        author="Reto Schurch",
        subject="HMHQC-QUAL-2027 Statutory Cost Standard",
        footer=f"{ORG} | HMHQC-QUAL-2027",
        created=dt.datetime(2026, 12, 16, 10, 12, 0, tzinfo=ZUR),
        modified=dt.datetime(2026, 12, 18, 14, 42, 0, tzinfo=ZUR),
    )

    # 2. Operational Manual: HMHQC_Clinical_Operations_Manual_2026.pdf
    s2 = [
        Paragraph("HMHQC Clinical Data Feeds & Cantonal Operations Manual (2026 Edition)", st["title"]),
        Paragraph(f"{ORG} | Clinical Informatics & Inter-Cantonal Operations Desk | As of 31 December 2026", st["sub"]),
        Paragraph("1. Member Network Registry and Data Feed Conventions", st["h2"]),
        Paragraph(
            "Six cantonal hospital networks participate in the 2027 contracting cycle: Zurich Kantonsspital Network (ZURI-KSP), "
            "Bern Insel Regional Network (BERN-INS), Basel Universitatsklinik Network (BASE-UNI), Geneva Cantonal Hospital Network (GENV-HUG), "
            "Vaud Lausanne Hospital Network (VAUD-CHU), and Ticino Ente Ospedaliero Network (TICI-EOC). Prior to 1 January 2025, cantonal "
            "billing feeds exported legacy five-character registry codes (CH-H1 through CH-H6), mapped one-to-one in the hospital crosswalk; "
            "records dated on or after 1 January 2025 carry canonical eight-character network codes. Cantonal EHR extract engines emit mixed "
            "ISO (YYYY-MM-DD) and European (DD/MM/YYYY) date strings, and nightly batch retries occasionally emit duplicate primary record "
            "identifiers that are counted once.",
            st["body"],
        ),
        Paragraph("2. Inter-Cantonal Step-Down Transfers and Bundled Complication Settlement", st["h2"]),
        Paragraph(
            "Under consortium reciprocal agreements, patients undergoing pre-operative staging and index intervention at one cantonal hub "
            "may transfer to a partner hospital for post-operative step-down recovery and final discharge. The bundled complication "
            "settlement ledger logs both the pre-operative staging hub and the discharging hospital alongside procedure class "
            "(CARDIAC_VALVE, ORTHO_REVISION, VASCULAR_GRAFT) and settled CHF complication spend.",
            st["body"],
        ),
        Paragraph("3. Pre-Operative Clinical Acuity Intake Channels", st["h2"]),
        Paragraph(
            "Patients enter surgical scheduling through two intake channels: PRIMARY_CARE_REFERRAL (community referring physician "
            "assessment) and HOSPITAL_PREADMIT (in-hospital anaesthesiology clinic assessment). Both channels record pre-operative acuity "
            "on a common numeric scale centered around zero. During 2025 and 2026, participating clinics also logged a routine paired "
            "pre-operative assessment panel recording duplicate pre-operative intake assessments alongside realized surgical episode cost.",
            st["body"],
        ),
        Paragraph("4. Multi-Ward Operational Telemetry and Overrun Incident Logs", st["h2"]),
        Paragraph(
            "Each network exports daily operational load indices across three care units: SURGICAL_THEATRE (theatre utilization minutes "
            "per slot), PHARMACY_DISPENSING (compounding queue backlog units), and REHAB_DISCHARGE (bed-turnaround readiness index). "
            "When an inpatient stay breaches length-of-stay overrun limits, the overrun incident log records the discharge date, total "
            "overrun cost in CHF, and the ward closing the final discharge ticket.",
            st["body"],
        ),
    ]
    officepdf.build(
        os.path.join(target_dir, "HMHQC_Clinical_Operations_Manual_2026.pdf"),
        s2,
        title="HMHQC Clinical Data Feeds and Operations Manual 2026",
        author="Giuseppina Isler",
        subject="Cantonal Hospital Network Data Feeds and Operational Context",
        footer=f"{ORG} | Clinical Operations Manual 2026",
        created=dt.datetime(2026, 12, 31, 9, 25, 0, tzinfo=ZUR),
        modified=dt.datetime(2026, 12, 31, 16, 10, 0, tzinfo=ZUR),
    )

    # 3. Unlabelled Administrative Distractor PDF: hmhqc_campus_parking_review_2026.pdf
    s3 = [
        Paragraph("Cantonal Hospital Campus Parking & Staff Shuttle Review (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(f"{ORG} | Campus Mobility & Facilities Desk | Issued 20 November 2026", st["sub"]),
        Paragraph("1. Staff Parking Occupancy and Permit Utilization", st["h2"]),
        Paragraph(
            "Across all six cantonal hospital campuses from January through October 2026, structured staff parking decks averaged 81.4% "
            "weekday peak occupancy between 07:30 and 15:30 CET. Electric vehicle charging bays expanded by 42 stalls consortium-wide, with "
            "highest utilization recorded at Zurich and Geneva decks during winter months.",
            st["body"],
        ),
        _tbl(
            ["Facility", "Structured Bays", "Avg Weekday Peak (%)", "EV Charging Stalls", "YTD Shuttle Trips"],
            [
                ["Zurich Deck", "1,420", "86.2%", "64", "15,380"],
                ["Bern Site", "1,180", "82.5%", "48", "11,840"],
                ["Basel Park", "980", "80.1%", "44", "10,730"],
                ["Geneva Hub", "1,110", "84.0%", "56", "13,030"],
                ["Lausanne Lot", "1,040", "79.4%", "42", "10,940"],
                ["Ticino Annex", "760", "76.2%", "32", "7,900"],
            ],
            [1.55, 1.15, 1.45, 1.25, 1.2],
        ),
        Spacer(1, 8),
        Paragraph("2. Winter Gate Servicing and Shuttle Fleet Contracts", st["h2"]),
        Paragraph(
            "Barrier-gate replacement and winter snow-clearance subcontract renewals are managed under municipal campus transport budgets "
            "and scheduled for vendor review in Q1 2027.",
            st["body"],
        ),
    ]
    officepdf.build(
        os.path.join(target_dir, "hmhqc_campus_parking_review_2026.pdf"),
        s3,
        title="HMHQC Campus Parking and Staff Shuttle Review Jan-Oct 2026 YTD",
        author="Hanna Stauffer",
        subject="Campus Transport and Staff Mobility Summary",
        footer=f"{ORG} | Campus Mobility Review (Nov 2026)",
        created=dt.datetime(2026, 11, 20, 11, 5, 0, tzinfo=ZUR),
        modified=dt.datetime(2026, 11, 20, 15, 22, 0, tzinfo=ZUR),
    )


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 PDFs for ag_task7.")
