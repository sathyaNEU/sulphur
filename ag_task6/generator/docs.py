#!/usr/bin/env python3
"""Generate all three PDF documents for ag_task6 v2 via officepdf.build (LibreOffice Writer 24.2).

Strict anti-leak & realism discipline:
  - States ONLY governance WHAT rules, accounting identities, annualization conventions, and physical facts.
  - Zero econometric method names (no Angrist, no IPW, no AIPW, no Ashenfelter, no RD, no DiD, no ANCOVA).
  - Zero verbatim snake_case column names; zero em/en dashes.
  - Distractor PDF dated 19 Nov 2026 reports Jan-Oct 2026 YTD actuals; Sec 1.2 does not enumerate file names.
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
    navy = colors.HexColor("#1A365D")
    slate = colors.HexColor("#3D4E63")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, leading=17.5, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, leading=12.0, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=navy, spaceBefore=8.5, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.6, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.9, leading=12.4, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=slate, spaceBefore=6),
    )


def _build_policy_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("TRONDELAG REGIONAL ENTERPRISE BOARD", st["sub"]),
        Paragraph("2027 Regional Industrial Cluster Renewal Policy (TREB-POL-2027)", st["title"]),
        Paragraph(
            "Document Ref: TREB-POL-2027  |  Approved: 15 December 2026  |  "
            "Issued by: Regional Policy Evaluation Committee (Anita Edvardsen, Trondheim)",
            st["sub"],
        ),
        Paragraph("1. Evaluation Scope and Three-Tier Renewal Thresholds", st["h1"]),
        Paragraph(
            "<b>1.1 Cluster Renewal Classification:</b> As of 31 December 2026, each active regional enterprise cluster "
            "proposed for 2027 continuation (PROPOSED_2027) is classified independently for calendar year 2027 "
            "(1 January through 31 December 2027) on its Total Projected 2027 Net Causal Regional Value-Added in NOK "
            "millions per year. Superseded 2026 preliminary drafts (DRAFT_2026) are excluded from the review. "
            "A cluster is designated <b>Full Renewal</b> if and only if its projected 2027 Total Net Causal Regional "
            "Value-Added is at least <b>NOK 44.00 million per year</b> (inclusive); <b>Transition Support</b> if it is "
            "at least <b>NOK 28.00 million per year</b> (inclusive) and strictly below NOK 44.00 million per year; "
            "and <b>Sunset</b> if it is strictly below NOK 28.00 million per year.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Exclusions from Regional Program Valuation:</b> General administrative headquarters operations, "
            "external trade-delegation travel overheads, and county-wide telecommunications infrastructure maintenance "
            "are financed under separate regional administrative votes and excluded from cluster program value-added.",
            st["body"],
        ),
        Paragraph("2. Total Net Causal Regional Value-Added Accounting Identity", st["h1"]),
        Paragraph(
            "For every eligible regional cluster, projected 2027 Total Net Causal Regional Value-Added (expressed in "
            "NOK millions per year) equals the sum of the three independent industrial support streams:",
            st["body"],
        ),
        Paragraph(
            "<b>Total Net Causal Regional Value-Added (NOK M/yr) = Projected 2027 Modernization Grant Value-Added (NOK M/yr) "
            "+ Projected 2027 Stabilization Credit Value-Added (NOK M/yr) "
            "+ Projected 2027 Net Export Voucher Regional Value-Added (NOK M/yr)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Projected 2027 Modernization Grant Value-Added (NOK M/yr):</b> Expected annualized causal firm "
            "value-added delivered by the SME modernization grant program across each cluster's scheduled 2027 eligible "
            "firm-size mix (micro-local, mid-domestic, and large-exporter cohorts), expressed in NOK millions per year "
            "(converting kNOK per firm per year by dividing by 1,000).",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Projected 2027 Stabilization Credit Value-Added (NOK M/yr):</b> Expected annualized causal operating "
            "value-added delivered by the regional distress stabilization credit across each cluster's 2027 eligible "
            "applicant roster, equal to four times expected quarterly causal value-added per firm summed across the "
            "cluster's 2027 eligible firms (in NOK millions per year).",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Projected 2027 Net Export Voucher Regional Value-Added (NOK M/yr):</b> Expected annualized net "
            "regional value-added across each cluster's planned 2027 voucher establishments, equal to twelve times "
            "expected monthly net catchment value-added per supported establishment (accounting for both supported "
            "establishment value-added gains and any indirect value-added changes at competing establishments within "
            "the same local catchment) multiplied by the cluster's planned 2027 voucher count (in NOK millions per year).",
            st["bul"],
        ),
        Paragraph("3. Required Review Deliverable", st["h1"]),
        Paragraph(
            "The evaluation must be submitted in a linked Excel workbook carrying each cluster's three projected 2027 "
            "annual component figures in NOK millions, total net causal regional value-added, threshold margins, and "
            "2027 renewal classification alongside full supporting schedules.",
            st["body"],
        ),
        Paragraph(
            "Approved by Anita Edvardsen (Chair, Policy Evaluation Committee) and Sverre Mathisen (Director of Regional Economics), "
            "Trondelag Regional Enterprise Board, Kongens gate 18, 7011 Trondheim, 15 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "TREB_Regional_Renewal_Policy_2027.pdf"),
        story,
        title="2027 Regional Industrial Cluster Renewal Policy (TREB-POL-2027)",
        author="Anita Edvardsen",
        subject="Trondelag Regional Enterprise Board 2027 Cluster Renewal Governance Policy",
        header="Trondelag Regional Enterprise Board  |  TREB-POL-2027",
        footer="Regional Cluster Renewal Policy (Effective 31 December 2026)",
        created=dt.datetime(2026, 12, 12, 9, 10, 0),
        modified=dt.datetime(2026, 12, 15, 14, 15, 0),
        producer="LibreOffice 24.2",
    )


def _build_guide_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("TRONDELAG REGIONAL ENTERPRISE BOARD", st["sub"]),
        Paragraph("Regional Program Archives & Enterprise Data Operations Guide (TREB-OPS-2026)", st["title"]),
        Paragraph(
            "Document Ref: TREB-OPS-2026  |  Revision 3: 30 December 2026  |  "
            "Maintained by: Economic Data Engineering (Sverre Mathisen, Trondheim)",
            st["sub"],
        ),
        Paragraph("1. Cluster Taxonomy, Date Formats, and Extract Replays", st["h1"]),
        Paragraph(
            "<b>1.1 Legacy District Cluster Codes:</b> Prior to 1 January 2025, legacy county enterprise registries "
            "identified clusters with numeric district codes (TRD-C1 through TRD-C6). Following the January 2025 "
            "Trondelag statistical merger, records transitioned one-to-one to canonical cluster codes (TROND-MAR, "
            "ORDA-MET, STEI-AGR, VERD-FAB, STJO-LOG, and NAMS-FOR). Historical files prior to 2025 carry legacy codes "
            "mapped through the cluster code crosswalk table.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Date Formats and Batch Replays:</b> Upstream municipal registry connectors emit a mix of ISO dates "
            "(YYYY-MM-DD) and European slash dates (DD/MM/YYYY). Nightly replication feeds occasionally replay exact "
            "duplicate records sharing identical primary observation identifiers; analytical datasets retain one record "
            "per unique primary identifier.",
            st["body"],
        ),
        Paragraph("2. SME Modernization Grant Lottery Archive (2023-2026)", st["h1"]),
        Paragraph(
            "Across fiscal years 2023 through 2026, SME modernization grants were allocated through annual stratified "
            "lotteries across three firm-size tiers (MICRO_LOCAL, MID_DOMESTIC, and LARGE_EXPORTER). By board charter, "
            "annual lottery award probabilities differed across size tiers to reflect baseline capital-access rules. "
            "Each annual record reports organization number, fiscal year, firm-size tier, firm age, FTE employment, "
            "award outcome (AWARDED or NOT_AWARDED), and annual firm value-added in kNOK. A separate 2027 register "
            "specifies each cluster's scheduled 2027 eligible firm counts by size tier.",
            st["body"],
        ),
        Paragraph("3. Distress Stabilization Credit Quarterly Panel (2024-Q1 through 2026-Q2)", st["h1"]),
        Paragraph(
            "To buffer regional firms during temporary industrial contractions, TREB launched a stabilization credit "
            "beginning in 2025-Q2 (quarter index 5). Eligibility was governed by a strict threshold rule computed from "
            "pre-program quarterly operating value-added: firms whose two-quarter average value-added across 2024-Q4 "
            "and 2025-Q1 fell relative to their 2024-Q1 and 2024-Q2 average by a baseline dip score at or below -0.07 "
            "(defined as (mean(2024-Q4, 2025-Q1) - mean(2024-Q1, 2024-Q2)) / 1,000) were enrolled in the credit "
            "program starting 2025-Q2 (status ENROLLED), while firms strictly above -0.07 remained ineligible "
            "(status INELIGIBLE). Each firm's structural capital intensity index is recorded alongside quarterly "
            "value-added in kNOK, and the 2027 applicant workbook lists each cluster's 2027 eligible applicants.",
            st["body"],
        ),
        Paragraph("4. Export-Marketing Voucher & Catchment Establishment Archive (2023-2026)", st["h1"]),
        Paragraph(
            "Monthly VAT value-added filings from January 2023 through December 2026 (48 monthly periods) track 360 "
            "establishments grouped into three roles in the catchment market structure register: voucher recipients "
            "(RECIPIENT), paired competing establishments operating in the same local trade catchment that did not "
            "receive vouchers (SAME_CATCHMENT_NONRECIP), and distant establishments operating outside all six "
            "participating catchments (DISTANT_CONTROL, coded EXTERNAL_CONTROL). The catchment register also records "
            "each catchment's share of revenues sold within the local regional market, and the rollout log records "
            "staggered 2025-2026 activation months.",
            st["body"],
        ),
        Paragraph(
            "Compiled by Sverre Mathisen (Economic Data Engineering), Synnove Hauge (SME Grants), "
            "and Eli Strand (Enterprise Stabilization), Trondheim, 30 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "TREB_Program_Data_Operations_Guide_2026.pdf"),
        story,
        title="Regional Program Archives & Enterprise Data Operations Guide (TREB-OPS-2026)",
        author="Sverre Mathisen",
        subject="Trondelag Regional Enterprise Board Data Dictionary and Operational Systems Guide",
        header="Trondelag Regional Enterprise Board  |  TREB-OPS-2026",
        footer="Program Data Operations Guide (Rev. 3, December 2026)",
        created=dt.datetime(2026, 12, 28, 10, 20, 0),
        modified=dt.datetime(2026, 12, 30, 15, 35, 0),
        producer="LibreOffice 24.2",
    )


def _build_distractor_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("TRONDELAG REGIONAL ENTERPRISE BOARD", st["sub"]),
        Paragraph("Trondheim Secretariat Office Facilities & Energy Status Report (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(
            "Document Ref: TREB-FAC-2026  |  Issued: 19 November 2026  |  "
            "Prepared by: Internal Corporate Administration (Karoline Amundsen, Trondheim)",
            st["sub"],
        ),
        Paragraph("1. Headquarters Leasehold and Heating Consumption (Jan-Oct 2026 YTD)", st["h1"]),
        Paragraph(
            "Through the first ten months of 2026 (January through October 2026 year-to-date), TREB's 1,680 square "
            "metre secretariat at Kongens gate 18 averaged 74 percent weekday desk utilization across 52 administrative "
            "staff. District heating usage declined 5.8 percent versus January-October 2025 following heat-pump valve "
            "rebalancing, while electricity usage tracked 112,400 kWh under standard TronderEnergi hydroelectric supply.",
            st["body"],
        ),
        Paragraph("2. Commuting, Paper Reduction, and 2027 Minor Office Works", st["h1"]),
        Paragraph(
            "An October 2026 staff transport check recorded 61 percent AtB bus and tram commuting, 24 percent cycling "
            "or walking, and 15 percent electric car usage. Office print volume fell 31 percent year-to-date. Minor "
            "2027 office upgrades budgeted under the separate Secretariat Administration vote total NOK 480,000 for "
            "conference-room acoustic panels and winter bicycle-storage heaters.",
            st["body"],
        ),
        Paragraph(
            "Prepared for secretariat administration files, Trondheim, 19 November 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "trondheim_office_facilities_report_2026.pdf"),
        story,
        title="Trondheim Secretariat Office Facilities & Energy Status Report (Jan-Oct 2026 YTD)",
        author="Karoline Amundsen",
        subject="Secretariat Office Facilities Energy and Commuting YTD Summary",
        header="Trondelag Regional Enterprise Board  |  Corporate Administration",
        footer="Secretariat Facilities Status (Jan-Oct 2026 YTD)",
        created=dt.datetime(2026, 11, 18, 12, 15, 0),
        modified=dt.datetime(2026, 11, 19, 15, 45, 0),
        producer="LibreOffice 24.2",
    )


def build_all_pdfs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    _build_policy_pdf(out_dir)
    _build_guide_pdf(out_dir)
    _build_distractor_pdf(out_dir)


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice Writer PDFs in ag_task6/target/.")
