#!/usr/bin/env python3
"""Generate all three 1-page PDF documents for ag_task2 v3 via officepdf.build (LibreOffice Writer).

Strict anti-leak & anti-template discipline:
  - Zero house-template PDF filenames (no '2027' + 'Standard/Charter/Policy/Protocol').
  - Zero statistical method names, estimator formulas, or verbatim snake_case column names.
  - Zero mention of tier-flipping reliability, positive always-taker selection, or chessboard coverage.
  - Zero em dashes or en dashes.
  - Distinct pre-as-of Europe/Copenhagen timestamps (<= 2026-12-31).
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

CPH = ZoneInfo("Europe/Copenhagen")


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    return dict(
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=8.6, leading=11.2, textColor=slate, spaceAfter=3),
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.0, leading=15.8, textColor=navy, spaceAfter=4),
        meta=ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.3, leading=10.8, textColor=slate, spaceAfter=6),
        h2=ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.0, leading=12.6, textColor=navy, spaceBefore=5.5, spaceAfter=2.5),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=8.7, leading=12.0, textColor=colors.HexColor("#1A202C"), spaceAfter=3.5),
        bullet=ParagraphStyle("Bullet", fontName="Helvetica", fontSize=8.5, leading=11.6, leftIndent=12, firstLineIndent=-8, textColor=colors.HexColor("#1A202C"), spaceAfter=2.2),
    )


def _p(text, style):
    return Paragraph(text, style)


def build_methodology_pdf(out_dir):
    st = _styles()
    story = [
        _p("JUTLAND AND ISLANDS LABOUR REGISTER OFFICE (JILRO) | AARHUS, DENMARK", st["sub"]),
        _p("Official Labour Register Methodology and Coverage Tolerance Notice (CY 2026)", st["title"]),
        _p("Ref: JILRO-METH-2026-08 | Effective Date: 14 December 2026 | Approved by: Ernst Gregersen (Chief Register Statistician) and Inga Nissen (Head of Statistical Standards)", st["meta"]),
        _p("1. Register Scope, Population, and Exclusions", st["h2"]),
        _p(
            "This notice governs the statutory compilation of Denmark's official calendar-year 2026 annual-average "
            "active resident employment register across all eight statistical provinces (Copenhagen City, Copenhagen "
            "Suburbs, North Zealand, East Jutland, South Jutland, North Jutland, Funen, and West Zealand), closed as "
            "of 31 December 2026. All employment quantities are reported in thousands of active employed residents "
            "(full-time equivalent basis for informal self-employment, 37 hours per week). Superseded 2025 preliminary "
            "pilot schedules are excluded from active 2026 compilation. Compilation is restricted to active labour-market "
            "register, household survey, and demographic frames covering working-age residents; general corporate "
            "facilities and non-labour municipal administration records sit outside statistical register scope.",
            st["body"],
        ),
        _p("2. Statutory Reconciliation Identity, Accuracy Tolerance, and Bridge Ranking", st["h2"]),
        _p(
            "Raw administrative payroll totals require three mutually exclusive coverage reconciliations to arrive "
            "at each province's official active resident employment count:",
            st["body"],
        ),
        _p(
            "<b>Official Active Employment (k) = Raw Payroll Jobs (k) - Phantom Payroll Overcoverage (k) "
            "+ Informal Self-Employment Undercoverage (k) + Non-Payroll Core Workers (k)</b>",
            st["bullet"],
        ),
        _p(
            "Each province's percentage register discrepancy is defined as Net Gap (%) = 100 times "
            "(Official Active Employment minus Raw Payroll Jobs) divided by Raw Payroll Jobs. Under JILRO's statutory "
            "5 percent accuracy tolerance, a province with Net Gap (%) strictly below -5.0% is classified as "
            "<b>Overstated</b>, a province within [-5.0%, +5.0%] inclusive is classified as <b>Within Tolerance</b>, "
            "and a province strictly above +5.0% is classified as <b>Understated</b>. For the national reconciliation "
            "bridge, the three coverage-error channels are ranked from largest to smallest by their absolute national "
            "magnitude in thousands.",
            st["body"],
        ),
        _p("3. Business Definitions of the Three Coverage Channels", st["h2"]),
        _p(
            "- <b>Phantom Payroll Overcoverage (subtracted):</b> Active payroll job records that correspond to "
            "ghost, terminated, or non-resident spells rather than active resident employment. Provincial overcoverage "
            "equals raw payroll jobs multiplied by the true phantom share, aggregated across Small, Medium, and Large "
            "employer tiers using each province's statutory 2026 payroll tier shares.",
            st["bullet"],
        ),
        _p(
            "- <b>Informal Self-Employment Undercoverage (added):</b> Unregistered informal self-employment resident "
            "FTE outside administrative payroll. The provincial target is the full-disclosure resident population mean "
            "informal FTE per working-age household (the expected informal FTE across all resident households under "
            "complete confidential time-diary disclosure), multiplied by each province's 2026 working-age household "
            "frame in thousands.",
            st["bullet"],
        ),
        _p(
            "- <b>Non-Payroll Core Workers (added):</b> Active resident primary-job core workers in non-payroll "
            "sectors (Agriculture and Maritime, Construction Trades, Health and Care Co-ops, and Professional "
            "Contractors). The provincial target covers the complete 2026 non-payroll resident population matching "
            "national tax-sector and social-security age totals, counting only primary-job core workers rather than "
            "incidental secondary filings.",
            st["bullet"],
        ),
        _p("4. Publication Release Specification", st["h2"]),
        _p(
            "The annual compilation release comprises three conformed publication artefacts: (a) a province-level CSV "
            "carrying all eight provinces with raw payroll, each coverage channel, official active employment, net gap "
            "percentage, and tolerance classification; (b) a linked Excel reconciliation workbook opening on the "
            "provincial classifications and ranked national coverage bridge with supporting channel schedules; and "
            "(c) a concise briefing slide deck opening on the provincial findings and ranked national coverage bridge.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Official_Labour_Register_Methodology.pdf")
    officepdf.build(
        out_path,
        story,
        title="Official Labour Register Methodology and Coverage Tolerance Notice (CY 2026)",
        author="Ernst Gregersen",
        subject="CY 2026 Danish Provincial Active Employment Register Compilation",
        footer="Jutland and Islands Labour Register Office | Ref JILRO-METH-2026-08",
        created=dt.datetime(2026, 12, 14, 10, 15, 0, tzinfo=CPH),
        modified=dt.datetime(2026, 12, 14, 11, 42, 0, tzinfo=CPH),
    )


def build_field_manual_pdf(out_dir):
    st = _styles()
    story = [
        _p("JUTLAND AND ISLANDS LABOUR REGISTER OFFICE (JILRO) | REGISTER OPERATIONS DIVISION", st["sub"]),
        _p("Provincial Field Operations and Administrative Feed Notes (2026 Release)", st["title"]),
        _p("Ref: JILRO-OPS-2026-11 | Effective Date: 18 December 2026 | Prepared by: Mille Dahl (Director of Register Operations) and Mikael Hermansen (Data Engineering Lead)", st["meta"]),
        _p("1. Extract Ingestion, Record Keys, and Calendar Conventions", st["h2"]),
        _p(
            "Provincial data extracts close on 30 December 2026 and are staged for year-end compilation. Nightly "
            "replication jobs occasionally replay completed transmission batches, leaving exact duplicate record "
            "identifiers across payroll validation extracts, household interview logs, and voluntary establishment "
            "sub-register filings. Each unique spell, household interview, or establishment filing must be counted "
            "once by its primary identifier. Regional collection desks record audit and interview dates in both "
            "ISO (YYYY-MM-DD) and Danish day-first (DD/MM/YYYY) formats; both formats represent valid 2025-2026 "
            "records and must be parsed according to format before date filtering.",
            st["body"],
        ),
        _p("2. Inter-Agency Payroll Validation Screens", st["h2"]),
        _p(
            "During 2026, JILRO sampled active payroll spells across all eight provinces and all three employer-size "
            "tiers (Small, Medium, and Large) and routed each spell independently through three external agency "
            "screening feeds: Tax Withholding verification, Social Insurance contribution checks, and Municipal "
            "Residency confirmation. Each agency returns an independent binary outcome (PHANTOM or ACTIVE) without "
            "seeing the other agencies' results. No manual physical audit verification is collected on these spells "
            "during routine register production.",
            st["body"],
        ),
        _p("3. Household Informal-Work Interviews and Confidential Time Diary", st["h2"]),
        _p(
            "Across 2025 and 2026, JILRO's regional field teams interviewed working-age households in every province "
            "on unregistered informal self-employment hours (converted to FTE on the 37-hour Danish statutory week). "
            "Every household completed the baseline interview and could additionally complete a voluntary confidential "
            "weekly time diary that provides a standardized weekly activity log and records additional unregistered "
            "hours. Ahead of fieldwork, households were assigned independently by randomized 50/50 lotteries to two "
            "operational outreach protocols: an advance statutory anonymity guarantee letter (SENT versus NOT_SENT) "
            "and an independent university-affiliated field enumerator (INDEPENDENT_UNI versus STANDARD_STAFF). Both "
            "assignments were executed prior to interview contact and are recorded on each household record.",
            st["body"],
        ),
        _p("4. Non-Payroll Administrative Frames and Voluntary Sub-Register", st["h2"]),
        _p(
            "Complete annual headcounts of Denmark's non-payroll working population are compiled independently by "
            "the national Tax Authority (by four economic sectors) and the Social Security Directorate (by four age "
            "bands) for 2025 and 2026, without a published 2026 two-way sector-by-age cross-tabulation. The last "
            "complete joint province-by-sector-by-age cross-tabulation comes from the 2021 decennial register census. "
            "Separately, JILRO operates a voluntary digital establishment sub-register for 2025 and 2026 in which "
            "participating non-payroll entities report both total workers and primary-job core workers by sector and "
            "age band; participation is voluntary and varies across operational groups.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Provincial_Field_Operations_Manual.pdf")
    officepdf.build(
        out_path,
        story,
        title="Provincial Field Operations and Administrative Feed Notes (2026 Release)",
        author="Mille Dahl",
        subject="Operational Architecture of 2026 Danish Labour Register Feeds",
        footer="Jutland and Islands Labour Register Office | Ref JILRO-OPS-2026-11",
        created=dt.datetime(2026, 12, 18, 9, 20, 0, tzinfo=CPH),
        modified=dt.datetime(2026, 12, 18, 10, 55, 0, tzinfo=CPH),
    )


def build_lease_distractor_pdf(out_dir):
    st = _styles()
    story = [
        _p("JUTLAND AND ISLANDS LABOUR REGISTER OFFICE | FACILITIES ADMINISTRATION", st["sub"]),
        _p("Aarhus Headquarters Lease Renewal and Premises Summary (2026)", st["title"]),
        _p("Ref: JILRO-FAC-2026-04 | Date: 22 December 2026 | Prepared by: Poul Holst (Facilities Manager) and Ester Petersen (Corporate Services)", st["meta"]),
        _p("1. Premises Footprint and Lease Terms", st["h2"]),
        _p(
            "JILRO's central administrative offices at Dokk1 Nord, Aarhus C occupy 4,820 square metres across "
            "floors 3 through 5 under a seven-year commercial lease expiring 31 December 2029. Contracted annual base "
            "rent for calendar year 2026 is DKK 7,422,800 (DKK 1,540 per square metre), indexed annually to Denmark's "
            "net consumer price index with a 2.5 percent floor and 4.0 percent ceiling. Common-area maintenance, "
            "building security, and archival climate-control charges account for DKK 1,186,400 across the four quarters.",
            st["body"],
        ),
        _p("2. Regional Field Desk Leases and Parking", st["h2"]),
        _p(
            "Seven satellite fieldwork desks operate under municipal shared-office agreements in Copenhagen, "
            "Glostrup, Hillerod, Odense, Aalborg, Aabenraa, and Roskilde, totaling 1,340 square metres at a combined "
            "2026 contracted occupancy expense of DKK 2,094,500. Forty-two fleet parking bays and twelve EV charging "
            "posts are allocated for survey enumerator vehicles; full-year 2026 fleet charging and maintenance costs "
            "are budgeted at DKK 318,900.",
            st["body"],
        ),
        _p("3. Planned 2027 Energy Retrofits", st["h2"]),
        _p(
            "LED luminaire replacement and automated HVAC setback controls scheduled for Q2 2027 are budgeted at "
            "DKK 640,000 under the capital facilities account, targeting an 11 percent reduction in headquarters "
            "electricity consumption during winter quarters. Approved by corporate services on 18 December 2026.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Aarhus_Office_Lease_Summary.pdf")
    officepdf.build(
        out_path,
        story,
        title="Aarhus Headquarters Lease Renewal and Premises Summary (2026)",
        author="Poul Holst",
        subject="Facilities Lease and Administrative Occupancy Summary",
        footer="Jutland and Islands Labour Register Office | Ref JILRO-FAC-2026-04",
        created=dt.datetime(2026, 12, 22, 13, 10, 0, tzinfo=CPH),
        modified=dt.datetime(2026, 12, 22, 14, 28, 0, tzinfo=CPH),
    )


def build_all_docs(out_dir):
    build_methodology_pdf(out_dir)
    build_field_manual_pdf(out_dir)
    build_lease_distractor_pdf(out_dir)


if __name__ == "__main__":
    build_all_docs(os.path.join(TASK_DIR, "target"))
