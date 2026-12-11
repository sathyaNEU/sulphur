#!/usr/bin/env python3
"""Generate all three PDF documents for ag_task2 v2 via officepdf.build (LibreOffice Writer 24.2).

Strict anti-leak & realism discipline:
  - States ONLY statutory WHAT rules, accounting identities, register definitions, and operational facts.
  - Zero statistical method names (no fractional logit, no Poisson GLM, no Simpson, no Horvitz-Thompson, no empirical Bayes).
  - Zero verbatim snake_case column names; zero em/en dashes.
  - Distractor PDF dated 18 Nov 2026 reports Jan-Oct 2026 YTD actuals; Sec 1.2 does not enumerate file names.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#102A43")
    slate = colors.HexColor("#486581")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, leading=17.5, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, leading=12.0, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=navy, spaceBefore=8.5, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.6, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.9, leading=12.4, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=slate, spaceBefore=6),
    )


def _build_standard_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("FINNISH MUNICIPAL STATISTICS AND REGISTER OFFICE (FMSRO)", st["sub"]),
        Paragraph("2027 Municipal Register Equalization Standard (FMSRO-REG-2027)", st["title"]),
        Paragraph(
            "Document Ref: FMSRO-REG-2027  |  Approved: 14 December 2026  |  "
            "Issued by: Register Equalization Board (Liisa Niskanen, Helsinki)",
            st["sub"],
        ),
        Paragraph("1. Equalization Fund Scope, Proportional Formula, and Statutory Tiers", st["h1"]),
        Paragraph(
            "<b>1.1 Eligible Districts and Allocation Rule:</b> As of 31 December 2026, Finland's fixed "
            "<b>EUR 300 million</b> 2027 Municipal Register Equalization Fund is allocated across the six "
            "approved regional statistical districts (status APPROVED_2027: UUSI-HEL, PIRK-TAM, VARS-TUR, "
            "POHJ-OUL, KESK-JYV, and LAPL-ROV). Preliminary 2026 working drafts (DRAFT_2026) are superseded and "
            "excluded. Each approved district receives a share of the EUR 300 million fund strictly proportional "
            "to its Conformed 2027 Active Employment Base (expressed in thousands of full-time equivalents, k FTE) "
            "divided by the six-district total. Independently, each district is assigned a statutory 2027 grant tier "
            "from its Conformed 2027 Active Employment Base: <b>TIER_1_EXPANSION</b> at or above <b>120 thousand FTE</b> "
            "(inclusive), <b>TIER_2_STANDARD</b> at or above <b>85 thousand FTE</b> (inclusive) and strictly below "
            "120 thousand FTE, and <b>TIER_3_MAINTENANCE</b> strictly below 85 thousand FTE.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Exclusions from Active Employment Equalization:</b> Municipal public library circulation, "
            "winter road maintenance salt and plowing operations, and archipelago commuter ferry vessel fuel "
            "schedules are administered under separate municipal service votes and excluded from register employment.",
            st["body"],
        ),
        Paragraph("2. Three-Block Conformed Active Employment Accounting Identity", st["h1"]),
        Paragraph(
            "For every approved regional district, the Conformed 2027 Active Employment Base (in k FTE) equals the "
            "exact additive sum of three mutually exclusive administrative employment blocks:",
            st["body"],
        ),
        Paragraph(
            "<b>Conformed Active Employment (k FTE) = Corporate Payroll Physical-Workplace Employment (E1) "
            "+ Harmonized Micro-Enterprise Household Employment (E2) "
            "+ Public-Sector Core-Statutory Employment (E3)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Corporate Payroll Physical-Workplace Employment (E1, k FTE):</b> Active 2026 corporate Incomes "
            "Register payroll FTEs attributed strictly to the regional districts where active physical workplaces "
            "operate, excluding permanently closed legacy premises.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Micro-Enterprise Household Employment (E2, k FTE):</b> Annual 2026 micro-enterprise active FTE "
            "rate per working-age household measured on the statutory Wave-1 four-week face-to-face reference "
            "benchmark (CAPI_4WK, rotation wave 1), applied to each district's 2027 approved working-age household "
            "frame (in thousands of households) across metro-core and regional-rural strata.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Public-Sector Core-Statutory Employment (E3, k FTE):</b> Annual 2026 permanent core-statutory "
            "public employment (excluding fixed-term project staff and external contractors) covering the full public "
            "workforce recorded in the complete Municipal Treasury headcount frame across all four institutional groups.",
            st["bul"],
        ),
        Paragraph("3. Required Review Deliverables", st["h1"]),
        Paragraph(
            "The statutory submission comprises a conformed district register CSV export and a linked Excel workbook "
            "carrying each district's three conformed employment blocks (E1, E2, E3 in k FTE), total active employment, "
            "EUR 300 million fund allocation, and 2027 grant tier alongside full supporting schedules.",
            st["body"],
        ),
        Paragraph(
            "Approved by Liisa Niskanen (Chair, Register Equalization Board) and Samu Ikonen (Chief Statistician), "
            "Finnish Municipal Statistics and Register Office, Tyopajankatu 13, 00580 Helsinki, 14 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "FMSRO_Register_Equalization_Standard_2027.pdf"),
        story,
        title="2027 Municipal Register Equalization Standard (FMSRO-REG-2027)",
        author="Liisa Niskanen",
        subject="Finnish Municipal Statistics and Register Office 2027 Equalization Governance Standard",
        header="Finnish Municipal Statistics and Register Office  |  FMSRO-REG-2027",
        footer="Municipal Register Equalization Standard (Effective 31 December 2026)",
        created=dt.datetime(2026, 12, 11, 9, 20, 0),
        modified=dt.datetime(2026, 12, 14, 15, 10, 0),
        producer="LibreOffice 24.2",
    )


def _build_guide_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("FINNISH MUNICIPAL STATISTICS AND REGISTER OFFICE (FMSRO)", st["sub"]),
        Paragraph("Administrative Register Systems & Survey Operations Guide (FMSRO-OPS-2026)", st["title"]),
        Paragraph(
            "Document Ref: FMSRO-OPS-2026  |  Revision 4: 29 December 2026  |  "
            "Maintained by: Register Engineering Unit (Jasmin Viitala, Helsinki)",
            st["sub"],
        ),
        Paragraph("1. District Codes, Date Formats, and Replication Extracts", st["h1"]),
        Paragraph(
            "<b>1.1 Pre-2025 Legacy Regional Codes:</b> Prior to the 1 January 2025 statistical taxonomy reform, "
            "administrative feeds tagged regional districts with numeric identifiers FI-D1 through FI-D6. From "
            "1 January 2025 onward, systems emit canonical mnemonic codes (UUSI-HEL, PIRK-TAM, VARS-TUR, POHJ-OUL, "
            "KESK-JYV, and LAPL-ROV). Legacy 2024 records map one-to-one through the district code crosswalk table.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Date Formats and Extract Replays:</b> Regional transfer gateways emit both ISO dates (YYYY-MM-DD) "
            "and European slash dates (DD/MM/YYYY). Nightly spool restarts occasionally replay exact duplicate lines "
            "sharing identical primary record identifiers; conformed extracts retain one record per unique identifier.",
            st["body"],
        ),
        Paragraph("2. Corporate Incomes Register, Establishment Directory, and Workplace Reconciliation", st["h1"]),
        Paragraph(
            "The corporate payroll archive covers 2,650 registered employers across 2024 through 2026. Multi-site "
            "employers frequently remit consolidated payroll through head offices or national payroll service bureaus; "
            "in particular, employers using the TILI_KESKUS_BUREAU channel consolidated their statutory filing address "
            "into Uusimaa Metro (UUSI-HEL) starting in 2025. The establishment directory lists every registered premise "
            "with its district, role (SINGLE_SITE, HEAD_OFFICE, or BRANCH), operational status (ACTIVE or CLOSED), and "
            "floor area in square metres; historical closed branches remain in the directory marked CLOSED. During "
            "2025-2026, FMSRO field auditors conducted a stratified workplace reconciliation covering a subset of "
            "multi-site employers, recording verified physical-workplace 2026 FTE counts by premise.",
            st["body"],
        ),
        Paragraph("3. Quarterly Micro-Enterprise Rotating-Panel Enumeration-Area Survey (2024-2026)", st["h1"]),
        Paragraph(
            "FMSRO fields a quarterly five-wave rotating-panel household enumeration-area survey across two geographic "
            "strata (METRO_CORE and REGIONAL_RURAL), logging interviewed households and active micro-enterprise FTEs "
            "per sampled segment. Through 2025-Q2, all segments used four-week face-to-face enumeration (CAPI_4WK). "
            "Beginning in 2025-Q3, FMSRO introduced a one-week web-first instrument (WEB_FIRST_1WK). During 2025-Q3 "
            "and 2025-Q4, sampled segments within every district and stratum were randomly split 50/50 between "
            "CAPI_4WK and WEB_FIRST_1WK before transitioning fully to WEB_FIRST_1WK across all four quarters of 2026. "
            "Approved 2027 working-age household counts by district and stratum are filed in the 2027 household frame.",
            st["body"],
        ),
        Paragraph("4. Municipal Treasury Frame and Public e-HR Sub-Register (2024-2026)", st["h1"]),
        Paragraph(
            "The Municipal Treasury quarterly headcount register provides 100 percent statutory coverage of total "
            "public-sector FTEs across all six districts and four institutional groups (HEALTH_WELFARE, "
            "EDUCATION_RESEARCH, MUNICIPAL_ADMIN, and PUBLIC_UTILITIES), without separating permanent core staff "
            "from temporary hires or external contractors. A separate agency-level e-HR sub-register breaks down "
            "total FTEs into core statutory, fixed-term project, and external contractor components as public "
            "agencies complete staged technical onboarding between 2024 and 2026; onboarding pace varies across "
            "regions and institutional groups, and non-onboarded agencies remain absent from the e-HR extract.",
            st["body"],
        ),
        Paragraph(
            "Compiled by Jasmin Viitala (Register Engineering), Tapani Salonen (Business Registers), "
            "and Antti Liukkonen (Household Surveys), Helsinki, 29 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "FMSRO_Administrative_Register_Guide_2026.pdf"),
        story,
        title="Administrative Register Systems & Survey Operations Guide (FMSRO-OPS-2026)",
        author="Jasmin Viitala",
        subject="Finnish Municipal Statistics and Register Office Data Operations Reference",
        header="Finnish Municipal Statistics and Register Office  |  FMSRO-OPS-2026",
        footer="Administrative Register Operations Guide (Rev. 4, December 2026)",
        created=dt.datetime(2026, 12, 27, 10, 15, 0),
        modified=dt.datetime(2026, 12, 29, 16, 20, 0),
        producer="LibreOffice 24.2",
    )


def _build_distractor_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("FINNISH MUNICIPAL CULTURAL SERVICES CONSORTIUM", st["sub"]),
        Paragraph("Public Library Circulation & Digital Reading Status Report (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(
            "Document Ref: FMCS-LIB-2026  |  Issued: 18 November 2026  |  "
            "Prepared by: Municipal Cultural Statistics Desk (Anna Silvennoinen, Tampere)",
            st["sub"],
        ),
        Paragraph("1. Print Circulation, E-Book Holds, and Reading-Room Attendance (Jan-Oct 2026 YTD)", st["h1"]),
        Paragraph(
            "Across January through October 2026 year-to-date, participating Finnish municipal library networks "
            "recorded 67.4 million physical loans across 712 main and branch libraries and 128 mobile bookmobiles. "
            "Digital e-book and audiobook checkouts through the national E-kirjasto platform rose 14.2 percent "
            "compared with January-October 2025, reaching 4.82 million holds across 1.19 million active cardholders.",
            st["body"],
        ),
        Paragraph("2. Mobile Bookmobile Fleet and Winter Reading-Room Hours", st["h1"]),
        Paragraph(
            "Evening self-service library access accounted for 31 percent of weekday visits during autumn 2026. "
            "Municipal cultural committees budgeted EUR 1.85 million for 2027 bookmobile chassis maintenance and "
            "RFID return-sorter replacements under separate local cultural service appropriations.",
            st["body"],
        ),
        Paragraph(
            "Filed for municipal cultural administration reference, Tampere, 18 November 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "finnish_public_library_circulation_2026.pdf"),
        story,
        title="Public Library Circulation & Digital Reading Status Report (Jan-Oct 2026 YTD)",
        author="Anna Silvennoinen",
        subject="Finnish Municipal Public Library Circulation YTD Summary",
        header="Finnish Municipal Cultural Services  |  Library Statistics",
        footer="Public Library Circulation Summary (Jan-Oct 2026 YTD)",
        created=dt.datetime(2026, 11, 17, 11, 30, 0),
        modified=dt.datetime(2026, 11, 18, 14, 45, 0),
        producer="LibreOffice 24.2",
    )


def build_all_pdfs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    _build_standard_pdf(out_dir)
    _build_guide_pdf(out_dir)
    _build_distractor_pdf(out_dir)


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice Writer PDFs in ag_task2/target/.")
