#!/usr/bin/env python3
"""Generate both governing PDF documents for ag_task12 v5 via officepdf.build (LibreOffice Writer 24.2).

Strict anti-leak discipline:
  - States ONLY operational definitions, governance WHAT rules, eligibility, and accounting identities.
  - Zero statistical models, zero survival/hazard/AIPW/GLM formulas, zero tariff multipliers or shifts.
  - Zero verbatim snake_case CSV column names (keeps leak.py Sweep 12 100% clean).
  - Zero em dashes or en dashes.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#3D4E63")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, leading=17.5, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, leading=12.0, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=navy, spaceBefore=8.5, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.6, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.9, leading=12.4, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=slate, spaceBefore=6),
    )


def _build_charter_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("VALOIS CREDIT RECOUVREMENT SAS", st["sub"]),
        Paragraph("2027 Regional SME Workout Mandate Conversion Charter (VCR-MC-2027)", st["title"]),
        Paragraph(
            "Document Ref: VCR-MC-2027  |  Approved: 11 December 2026  |  "
            "Issued by: Commercial Workout Portfolio Management (Louis Guilbert, Head of Commercial Workout Portfolios)",
            st["sub"],
        ),
        Paragraph("1. Scope, Conversion Hurdle, and Onboarding Capacity", st["h1"]),
        Paragraph(
            "<b>1.1 Mandate Conversion Decision Rule:</b> For calendar year 2027 (1 January through 31 December 2027, "
            "evaluated as of 31 December 2026 CET), Valois Credit Recouvrement SAS will convert regional SME default "
            "portfolios from external debt collection agencies (DCAs) to in-house servicing wherever a binding regional "
            "portfolio projects an annual Net Conversion Surplus of at least <b>EUR 1.80 million</b> (inclusive). "
            "Operational onboarding capacity limits 2027 conversion to <b>at most three regional portfolios</b>, selected "
            "in descending order of projected Net Conversion Surplus. Any region below EUR 1.80 million, or ranked "
            "outside the top three, remains with external DCA servicing for 2027. If no binding regional portfolio meets "
            "the EUR 1.80 million hurdle, zero portfolios are converted.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Binding Mandate Schedule:</b> Valuation uses binding 2027 mandate schedule rows (BINDING_2027) only. "
            "Superseded 2026 draft schedule entries (DRAFT_2026) are non-binding and excluded from conversion sizing.",
            st["body"],
        ),
        Paragraph(
            "<b>1.3 Excluded Corporate and Context Items:</b> Corporate headquarters IT licensing and office leases, "
            "national macroeconomic insolvency indices, and external call-center SLA telemetry fall outside regional "
            "mandate conversion surplus and are excluded from regional financial sizing.",
            st["body"],
        ),
        Paragraph("2. Net Conversion Surplus Identity and Component Definitions", st["h1"]),
        Paragraph(
            "For each eligible regional SME portfolio, projected 2027 annual Net Conversion Surplus (in EUR millions, "
            "undiscounted) combines three regional recovery and enforcement components weighted by the binding 2027 "
            "regional contract volumes (EUR millions) and contracted external-DCA payment-plan yield benchmark (in percent):",
            st["body"],
        ),
        Paragraph(
            "<b>Net Conversion Surplus (EUR M) = Flow Volume (M) * (Restructuring Lift / 100) "
            "+ Plan Volume (M) * ((Active Plan Yield - DCA Benchmark) / 100) "
            "- Enforcement Volume (M) * (Enforcement Cost Rate / 100)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Consensual Restructuring Recovery Lift (percentage points of defaulted principal):</b> Expected "
            "24-month incremental gross recovery rate lift from assigning a newly defaulted SME account to Valois's "
            "consensual restructuring track at intake versus standard non-restructured collection, measured over the "
            "24-month post-default horizon (counting realized cumulative recoveries at month 24 for accounts still open "
            "at month 24, account-weighted across the region's defaulted SME population).",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Active Payment-Plan Collection Yield (percent of scheduled 2027 principal):</b> Total gross cash "
            "expected to be collected during calendar year 2027 from installment payment plans active on 31 December 2026, "
            "divided by total scheduled 2027 installments across the remaining contractual tenor months of those active "
            "accounts in 2027.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Direct Judicial and Bailiff Enforcement Cost Rate (percent of defaulted principal):</b> "
            "Principal-weighted direct legal and bailiff enforcement cost rate (total projected direct enforcement "
            "disbursements divided by total defaulted principal) projected across the region's 2027 target judicial "
            "enforcement caseload under the commercial-tribunal tariff schedules applicable to 2027 filings.",
            st["bul"],
        ),
        KeepTogether([
            Paragraph("3. Governance Parameters and Conversion Deliverables", st["h1"]),
            Table(
                [
                    ["Governance Parameter", "Charter VCR-MC-2027 Specification"],
                    ["Annual Net Surplus Hurdle", "EUR 1.80 million (inclusive) per converted regional portfolio"],
                    ["2027 Onboarding Capacity Cap", "Maximum 3 regional portfolios, ranked by descending net surplus"],
                    ["Valuation As-Of Date", "31 December 2026 (CET); forward operating year 2027"],
                    ["Eligible Contract Rows", "BINDING_2027 schedule rows only (DRAFT_2026 excluded)"],
                    ["Required Deliverables", "Linked regional valuation Excel workbook and matching CSV call schedule"],
                ],
                colWidths=[165, 300],
            ),
        ]),
        Paragraph(
            "Authorized by Valois Credit Recouvrement SAS Portfolio Investment Committee: Louis Guilbert "
            "(Head of Commercial Workout Portfolios) and Sylvie Morin (Commercial Risk Reporting Lead), Paris, 11 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Valois_2027_Mandate_Conversion_Charter.pdf"),
        story,
        title="2027 Regional SME Workout Mandate Conversion Charter (VCR-MC-2027)",
        author="Louis Guilbert",
        subject="Valois Credit Recouvrement 2027 Mandate Conversion Standard",
        header="Valois Credit Recouvrement SAS  |  VCR-MC-2027",
        footer="Regional SME Workout Mandate Conversion Charter (FY 2027)",
        created=dt.datetime(2026, 12, 10, 9, 14, 0),
        modified=dt.datetime(2026, 12, 11, 14, 22, 0),
        producer="LibreOffice 24.2",
    )


def _build_ops_manual_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("VALOIS CREDIT RECOUVREMENT SAS", st["sub"]),
        Paragraph("Regional Collections, Installment Servicing, and Judicial Billing Manual (VCR-OPS-2026)", st["title"]),
        Paragraph(
            "Document Ref: VCR-OPS-2026 Rev. 4  |  Effective: 4 December 2026  |  "
            "Issued by: Syndicate Mandate Control (Benjamin Chevalier, Syndicate Mandate Controller)",
            st["sub"],
        ),
        Paragraph("1. Regional Jurisdictions, Extract Hygiene, and Workout Governance", st["h1"]),
        Paragraph(
            "<b>1.1 Regional Commercial-Court Jurisdictions:</b> Valois services defaulted French SME commercial loans "
            "across six regional jurisdictions: Bordeaux / Nouvelle-Aquitaine (BORD-NAQ), Lille / Hauts-de-France "
            "(LILL-HDF), Lyon / Auvergne-Rhone-Alpes (LYON-ARA), Nantes / Pays de la Loire (NANT-PDL), Strasbourg / "
            "Grand Est (STRA-GES), and Toulouse / Occitanie (TOUL-OCC).",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Extract Hygiene and Deduplication:</b> All operational exports use ISO calendar dates (YYYY-MM-DD, "
            "Europe/Paris) closing on 31 December 2026. Occasional nightly extract replays emit duplicate lines sharing "
            "the same primary account, docket, payment, or litigation case identifier; Mandate Control deduplicates on "
            "the primary record identifier, trims incidental whitespace, and normalizes currency strings to numeric EUR.",
            st["body"],
        ),
        Paragraph(
            "<b>1.3 Core-Servicing Regional Code Migration:</b> Effective 1 January 2023, Valois migrated its regional "
            "branch identifiers from legacy codes (VCR-R1 through VCR-R6) to canonical regional jurisdiction codes. "
            "Historical records dated in 2021 and 2022 preserve legacy branch aliases; the regional crosswalk tab in the "
            "2027 mandate conversion schedule workbook maps each legacy alias 1-to-1 to its canonical jurisdiction.",
            st["body"],
        ),
        Paragraph(
            "<b>1.4 Consensual Restructuring Committee Dockets:</b> Defaulted SME accounts remain in standard recovery "
            "until a formal consensual restructuring application is reviewed and approved by the regional restructuring "
            "committee. Committee docket registers record application dates, committee decision dates, approved tenors, "
            "and docket outcomes (APPROVED, REJECTED, or WITHDRAWN). Accounts that remain unresolved on 31 December 2026 "
            "carry blank close dates; accounts with at least 24 months elapsed since default record realized 24-month "
            "cumulative recovery, while more recent open defaults carry blank cumulative recovery.",
            st["body"],
        ),
        Paragraph("2. Installment Payment-Plan Servicing and Contractual Maturity", st["h1"]),
        Paragraph(
            "<b>2.1 Live Servicing Ledger versus Origination Register:</b> SME installment payment plans are originated "
            "on fixed contractual tenors of 24, 36, 48, or 60 months from plan origination. Accounts that reach the end "
            "of their contractual tenor on or before 31 December 2026 mature normally as paid-off schedules and roll off "
            "the live active-servicing ledger; plans that break prior to scheduled maturity also exit the live ledger. "
            "The permanent origination register retains every contract originated since 2021 at its initial contract terms, "
            "while the live monthly payment extract records installment receipts only for plans active on 31 December 2026.",
            st["body"],
        ),
        Paragraph("3. Judicial Enforcement Tracks and Commercial-Tribunal Billing", st["h1"]),
        Paragraph(
            "<b>3.1 Filing-Date Tariff Rule:</b> Judicial collections proceed through three statutory tracks across "
            "regional commercial tribunals (Tribunaux de Commerce): summary payment orders (ORDER_TO_PAY), bailiff "
            "enforcement writs (ASSET_SEIZURE), and contested insolvency litigation (CONTESTED_COURT). Commercial "
            "tribunal clerk fees and court-appointed appraisal tariffs follow the regional schedule in effect on the "
            "<b>case filing date</b>. Regional commercial-court administrative circulars, clerk recesses, and procedural "
            "notices are logged in the regional court registry archive.",
            st["body"],
        ),
        Paragraph(
            "<b>3.2 Closed Cases versus Active Litigation:</b> Closed judicial cases carry final settlement dates and "
            "total finalized legal and bailiff disbursements. Cases still open in active litigation (IN_LITIGATION) on "
            "31 December 2026 carry blank close dates and record interim progress advances only.",
            st["body"],
        ),
        Paragraph(
            "Maintained by Syndicate Mandate Control (Benjamin Chevalier), Consensual Restructuring Desk (Monique Weber), "
            "Installment Servicing (Laetitia Chartier), and Judicial Enforcement (Constance Buisson), Paris, 4 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Valois_Collections_Operations_Manual_2026.pdf"),
        story,
        title="Regional Collections, Installment Servicing, and Judicial Billing Manual (VCR-OPS-2026)",
        author="Benjamin Chevalier",
        subject="Valois Credit Recouvrement Operational Servicing and Billing Reference",
        header="Valois Credit Recouvrement SAS  |  VCR-OPS-2026",
        footer="Operations Manual (Rev. 4, December 2026)",
        created=dt.datetime(2026, 12, 3, 10, 28, 0),
        modified=dt.datetime(2026, 12, 4, 15, 41, 0),
        producer="LibreOffice 24.2",
    )


def build_all_pdfs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    _build_charter_pdf(out_dir)
    _build_ops_manual_pdf(out_dir)


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("DOCS OK: 2 PDFs written via officepdf.build")
