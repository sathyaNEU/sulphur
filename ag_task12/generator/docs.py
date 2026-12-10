#!/usr/bin/env python3
"""Generate all 4 PDF documents for ag_task12 v4 via officepdf.build (LibreOffice Writer 24.2).

Every document states ONLY operational definitions and governance WHAT rules;
zero statistical models, zero spillover thresholds, zero competing-risk methods,
and zero candidate rankings or answers appear anywhere.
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
    slate = colors.HexColor("#3A4A5E")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.5, leading=18, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.2, leading=12.5, textColor=slate, spaceAfter=9),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.8, leading=13.5, textColor=navy, spaceBefore=9, spaceAfter=3.5),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.3, leading=13.0, spaceAfter=4.5),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=9.1, leading=12.8, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.3, leading=11.0, textColor=slate, spaceBefore=6),
    )


def _build_policy_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("WAITEMATA MUTUAL BANK LTD", st["sub"]),
        Paragraph("Capital Allocation Policy WMB-CAP-2027: Flagship Regional SME Credit Expansion", st["title"]),
        Paragraph(
            "Document Ref: WMB-CAP-2027  |  Approved: 15 December 2026  |  "
            "Issued by: Credit Risk & Capital Committee (Jessica Francis, Chief Credit Officer)",
            st["sub"],
        ),
        Paragraph("1. Scope, Capital Envelope, and Allocation Rule", st["h1"]),
        Paragraph(
            "<b>1.1 Indivisible 2027 Allocation Envelope:</b> For the 2027 financial year (1 January through 31 December 2027), "
            "Waitemata Mutual Bank Ltd (WMB) has authorized a single indivisible capital allocation of <b>NZD 120.0 million</b> "
            "in primary committed SME revolving credit-line capacity. The entire NZD 120.0 million flagship allocation must be "
            "assigned to the single active regional SME lending book carrying binding 2027 status (<b>BINDING_2027</b>) in the "
            "2027 expansion proposal schedule that earns the highest positive projected 2027 Net Risk-Adjusted Return. "
            "Superseded <b>DRAFT_2026</b> proposal entries are non-binding and excluded. If no binding regional proposal projects "
            "a strictly positive net return (greater than NZD 0.0 million), the Board holds the NZD 120.0 million envelope unallocated.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Excluded Retail Operations:</b> Consumer and retail branch operations fall outside commercial SME revolving "
            "credit capital allocation and are excluded from 2027 flagship capital evaluation.",
            st["body"],
        ),
        Paragraph("2. NZ IFRS 9 Net Risk-Adjusted Return Identity and Component Definitions", st["h1"]),
        Paragraph(
            "For each eligible regional SME lending book i, projected 2027 annual Expected Credit Loss rate (ECL_Pct, in percent "
            "of committed primary revolving limit) and pre-tax 2027 Net Risk-Adjusted Return (Net_Return_NZD_M, in NZD millions) "
            "are defined on an undiscounted 12-month basis as of 31 December 2026:",
            st["body"],
        ),
        Paragraph(
            "<b>ECL_Pct_i = PD_Pct_i * (EAD_Multiple_Pct_i / 100) * (LGD_Pct_i / 100)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>Net_Return_NZD_M_i = 120.0 * (Pre_ECL_Margin_Pct_i - ECL_Pct_i) / 100</b>",
            st["bul"],
        ),
        Paragraph(
            "where Pre_ECL_Margin_Pct_i is the regional book's filed 2027 pre-ECL net margin (net of direct operating expenses, "
            "expressed as a percentage of committed primary revolving limit) carried in the binding 2027 proposal schedule.",
            st["body"],
        ),
        Paragraph(
            "<b>2.1 Marginal 12-Month Taker Default Rate (PD_Pct):</b> Expected 12-month credit default rate (in percent) among "
            "SME borrowers who accept Waitemata's 2027 credit-line expansion offer at the book's filed 2027 regional pricing spread "
            "(basis points above the contemporaneous RBNZ/sector wholesale benchmark plus Waitemata's published risk-tier "
            "credit pricing grid), evaluated across the pre-qualified 2027 regional applicant roster (weighted by expected offer acceptance).",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Total Obligor Exposure-at-Default Multiple (EAD_Multiple_Pct):</b> Expected total defaulted obligor credit "
            "exposure across both the primary revolving overdraft facility and any linked trade-finance or commercial purchasing-card "
            "sub-facilities, expressed as a percentage of the primary committed revolving limit, averaged across the book's 2027 "
            "target SME facility roster.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Economic Loss Given Default (LGD_Pct):</b> Expected economic loss as a percentage of total Exposure at Default "
            "over Waitemata's standard 36-month workout resolution horizon for 2027 defaults, reflecting standard commercial recovery "
            "operations following termination of the 2020-2026 Crown SME Co-Guarantee Buyout programme effective 1 January 2027.",
            st["bul"],
        ),
        KeepTogether([
            Paragraph("3. Governance Parameters and Board Deliverables", st["h1"]),
            Table(
                [
                    ["Governance Parameter", "Policy WMB-CAP-2027 Specification"],
                    ["Flagship 2027 Allocation", "Single indivisible NZD 120.0M primary revolving-limit award (or hold if <= 0)"],
                    ["Reporting As-Of Date", "31 December 2026 (NZDT)"],
                    ["Eligible Proposals", "BINDING_2027 regional proposals only (DRAFT_2026 excluded)"],
                    ["Workout Horizon & Regime", "36-month standard resolution horizon; zero Crown buyout claims from 1 Jan 2027"],
                    ["Committee Deliverables", "Linked Excel valuation workbook and concise executive briefing deck (call on Slide 1)"],
                ],
                colWidths=[165, 300],
            ),
        ]),
        Paragraph(
            "Approved by Credit Risk & Capital Committee: Jessica Francis (Chief Credit Officer) and Tanya Fairhall "
            "(Head of Commercial Credit Portfolio), Auckland, 15 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Waitemata_Capital_Allocation_Policy_2027.pdf"),
        story,
        title="Capital Allocation Policy WMB-CAP-2027: Flagship Regional SME Credit Expansion",
        author="Jessica Francis",
        subject="Waitemata Mutual Bank 2027 SME Credit Expansion Allocation Standard",
        header="Waitemata Mutual Bank Ltd  |  WMB-CAP-2027",
        footer="Capital Allocation Policy (2027 Financial Year)",
        created=dt.datetime(2026, 12, 14, 21, 12, 0),
        modified=dt.datetime(2026, 12, 15, 2, 34, 0),
        producer="LibreOffice 24.2",
    )


def _build_ops_guide_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("WAITEMATA MUTUAL BANK LTD", st["sub"]),
        Paragraph("SME Credit Pricing, Facility Ledger, and Workout Operations Guide (WMB-OPS-2026)", st["title"]),
        Paragraph(
            "Document Ref: WMB-OPS-2026 Rev. 3  |  Effective: 10 December 2026  |  "
            "Issued by: SME Facilities Operations (Suzanne Clarke)",
            st["sub"],
        ),
        Paragraph("1. Regional Book Migration and Core-Banking Extract Hygiene", st["h1"]),
        Paragraph(
            "Waitemata Mutual Bank operates six regional SME commercial lending desks serving Waikato, Bay of Plenty, "
            "Hawke's Bay, Canterbury, Auckland, and Taranaki. On 1 January 2024, WMB completed its core-banking ledger "
            "re-platforming from legacy regional branch identifiers (WMB-R1 through WMB-R6) to canonical regional book codes. "
            "Historical exports dated prior to 1 January 2024 preserve legacy WMB-R1..R6 codes so audit trails match legacy "
            "general-ledger statements; the regional crosswalk maps each legacy code 1-to-1 to its canonical book.",
            st["body"],
        ),
        Paragraph(
            "All commercial credit exports use standard ISO calendar dates (YYYY-MM-DD) under New Zealand time (Pacific/Auckland) "
            "and close on 31 December 2026. Month-end core-banking batch failovers occasionally re-write an identical transaction "
            "row carrying the same unique offer or drawdown record identifier; Financial Control deduplicates on primary "
            "record identifier before reconciling annual operating totals.",
            st["body"],
        ),
        Paragraph("2. SME Revolving Offer Pricing and Commercial Bureau Default Monitoring", st["h1"]),
        Paragraph(
            "Each formal SME revolving credit-line offer carries an annualized interest rate quoted as the sum of three "
            "additive components: (i) the monthly RBNZ OCR plus regional sector wholesale funding benchmark published "
            "by Treasury, (ii) Waitemata's published credit-bureau risk-tier add-on of 0.85 percentage points per 100 bureau "
            "points below 700 (0.00 percentage points for bureau scores of 700 or higher), and (iii) the regional pricing spread "
            "set on the individual offer.",
            st["body"],
        ),
        Paragraph(
            "To comply with Reserve Bank of New Zealand internal-ratings reject-inference governance, Waitemata subscribes to "
            "an annual New Zealand commercial credit bureau (Centrix / Equifax NZ) 12-month default monitoring match covering "
            "all formal SME credit offers, including both accepted facilities and declined offers. The matured offer register "
            "contains all 2021-2025 offer cohorts whose full 12-month bureau monitoring windows closed on or before 31 December 2026.",
            st["body"],
        ),
        Paragraph("3. Primary Overdraft Facilities and Linked Ancillary Sub-Facilities", st["h1"]),
        Paragraph(
            "Waitemata commercial SME customers are boarded under a single unique obligor reference. Each SME holds a primary "
            "revolving overdraft line administered in the core overdraft ledger, where automated operational blocks restrict "
            "primary overdraft over-limit extensions near the committed facility limit. In addition, eligible commercial "
            "clients maintain linked trade-finance documentary lines or commercial purchasing-card sub-facilities tracked in a "
            "separate ancillary facility ledger under the same obligor reference.",
            st["body"],
        ),
        Paragraph(
            "Annual credit reviews refresh collateral valuations, Personal Property Securities Register (PPSR) perfection filings, "
            "and financial covenant compliance (debt-to-EBITDA and working-capital headroom). Baseline 12-month prior utilization "
            "captures average primary overdraft draw twelve months prior to any subsequent default event.",
            st["body"],
        ),
        Paragraph("4. Defaulted SME Workout Administration and Resolution Coding", st["h1"]),
        Paragraph(
            "When a regional SME facility enters default (90 days past due or unlikeliness-to-pay classification), the file "
            "transfers to Waitemata Workout & Credit Recoveries. Workouts remain active up to Waitemata's 36-month standard "
            "resolution window and close under one of three terminal statuses: CURED (borrower returns to performing status "
            "or refinances in full), RECEIVERSHIP_LIQ (formal receivership, security enforcement, or liquidation), or "
            "CROWN_BUYOUT (settlement under the 2020-2026 Crown SME Co-Guarantee Buyout programme). Workouts still unresolved "
            "as of 31 December 2026 are recorded as IN_WORKOUT with blank resolution date and blank realized economic loss.",
            st["body"],
        ),
        Paragraph(
            "Issued by SME Facilities Operations: Suzanne Clarke, with Treasury sign-off by Philip O'Brien, 10 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Waitemata_SME_Facility_Operations_Guide_2026.pdf"),
        story,
        title="SME Credit Pricing, Facility Ledger, and Workout Operations Guide (WMB-OPS-2026)",
        author="Suzanne Clarke",
        subject="Waitemata Mutual Bank SME Credit Operations and Ledger Conventions",
        header="Waitemata Mutual Bank Ltd  |  WMB-OPS-2026 Rev. 3",
        footer="SME Credit Operations Guide",
        created=dt.datetime(2026, 12, 9, 22, 18, 0),
        modified=dt.datetime(2026, 12, 10, 3, 45, 0),
        producer="LibreOffice 24.2",
    )


def _build_winddown_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("WAITEMATA MUTUAL BANK LTD - WORKOUT & CREDIT RECOVERIES", st["sub"]),
        Paragraph("Operational Bulletin WMB-GOV-2026-19: Closure of Crown SME Co-Guarantee Buyout Window", st["title"]),
        Paragraph(
            "Ref: MBIE-NZ-2026-44 / WMB-GOV-2026-19  |  Date: 18 December 2026  |  "
            "Author: Hannah Edwards, Head of Workout & Credit Recoveries",
            st["sub"],
        ),
        Paragraph("1. Termination of Crown Co-Guarantee Buyout Facility", st["h1"]),
        Paragraph(
            "In accordance with Crown Commercial Support Notice MBIE-NZ-2026-44, the temporary 2020-2026 Crown SME Co-Guarantee "
            "Buyout facility closes permanently to all new default claim submissions at 17:00 NZDT on 31 December 2026. "
            "Waitemata Mutual Bank participated in the scheme across all six regional SME portfolios from January 2020 through "
            "December 2026 under standard statutory eligibility rules.",
            st["body"],
        ),
        Paragraph("2. Impact on 2027 New Defaults and Workout Processing", st["h1"]),
        Paragraph(
            "All SME revolving credit defaults occurring on or after 1 January 2027 are strictly ineligible for Crown buyout "
            "claims and will resolve exclusively through standard commercial workout channels (borrower cure or formal "
            "receivership / liquidation). Valid claims lodged prior to 17:00 NZDT on 31 December 2026 for pre-2027 defaults "
            "will settle under transitional audit procedures during Q1 2027.",
            st["body"],
        ),
        Paragraph("3. Operational Archive and Reporting Compliance", st["h1"]),
        Paragraph(
            "Workout managers must retain historical CROWN_BUYOUT settlement documentation for seven years under Reserve Bank "
            "of New Zealand prudential record-keeping rules. Regional portfolio projections for the 2027 capital allocation cycle "
            "must reflect post-closure recovery conditions with zero Crown buyout recoveries on 2027 originations.",
            st["body"],
        ),
        Paragraph(
            "For administrative inquiries regarding transitional Q1 2027 settlement files, contact Workout Administration, "
            "Auckland Head Office. Signed: Hannah Edwards, 18 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "crown_buyout_winddown_notice_2026.pdf"),
        story,
        title="Operational Bulletin WMB-GOV-2026-19: Closure of Crown SME Co-Guarantee Buyout Window",
        author="Hannah Edwards",
        subject="Closure of 2020-2026 Crown SME Co-Guarantee Buyout Programme",
        header="Waitemata Mutual Bank Ltd  |  WMB-GOV-2026-19",
        footer="Workout & Credit Recoveries Operational Bulletin",
        created=dt.datetime(2026, 12, 17, 23, 5, 0),
        modified=dt.datetime(2026, 12, 18, 4, 22, 0),
        producer="LibreOffice 24.2",
    )


def _build_distractor_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("WAITEMATA MUTUAL BANK LTD - RETAIL BANKING OPERATIONS", st["sub"]),
        Paragraph("2026 Residential Mortgage Council-Rates & Insurance Escrow Reconciliation Review", st["title"]),
        Paragraph(
            "Ref: WMB-RET-2026-08  |  Date: 22 December 2026  |  "
            "Prepared by: James Coley, Retail Operations & Branch Audit Controller",
            st["sub"],
        ),
        Paragraph("1. Scope of Retail Residential Escrow Audit", st["h1"]),
        Paragraph(
            "This annual internal audit reviews residential home-loan escrow sub-accounts maintained for Waitemata Mutual Bank "
            "owner-occupier mortgage customers opting into automated quarterly local-council rates and dwelling-insurance "
            "disbursements during calendar year 2026. Commercial SME lending facilities do not maintain residential escrow accounts.",
            st["body"],
        ),
        Paragraph("2. Reconciliation Findings Across Retail Regions", st["h1"]),
        Paragraph(
            "Across 14,820 active residential escrow sub-accounts holding NZD 19.42 million in aggregate year-end trust balances, "
            "99.84% of quarterly municipal rates disbursements cleared on or before council due dates. Twelve minor timing "
            "variances caused by Auckland and Christchurch council valuation reassessments were remediated within five business "
            "days with zero customer penalty fees.",
            st["body"],
        ),
        Paragraph(
            "Reviewed and closed for 2026 retail internal audit archive. James Coley, 22 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf"),
        story,
        title="2026 Residential Mortgage Council-Rates & Insurance Escrow Reconciliation Review",
        author="James Coley",
        subject="2026 Retail Residential Mortgage Escrow Audit",
        header="Waitemata Mutual Bank Ltd  |  Retail Operations Audit",
        footer="WMB-RET-2026-08 (Residential Escrow Review)",
        created=dt.datetime(2026, 12, 21, 21, 40, 0),
        modified=dt.datetime(2026, 12, 22, 1, 18, 0),
        producer="LibreOffice 24.2",
    )


def generate_docs(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    _build_policy_pdf(target_dir)
    _build_ops_guide_pdf(target_dir)
    _build_winddown_pdf(target_dir)
    _build_distractor_pdf(target_dir)
    print(f"Generated 4 PDF documents in {target_dir}.")


if __name__ == "__main__":
    generate_docs(os.path.join(TASK_DIR, "target"))
