#!/usr/bin/env python3
"""task34/generator/docs.py: Generate the three text/document files under task34/target/:
  1) SKH-CRD-2027.pdf                (binding credit standard via officepdf.build, 3-4 pages)
  2) close_out_summary_2026.pdf      (neutral alphabetical operational close-out memo via officepdf.build, 2 pages; Gate G safe)
  3) audit_correspondence_2026q4.txt (strictly neutral operational timetable & archive cut-off thread)

Zero method hints, zero rankings, zero naive net spreads, zero em/en dashes.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#475569")
    return {
        "title": ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=13.5, textColor=navy, spaceBefore=0, spaceAfter=4),
        "sub": ParagraphStyle("S", fontName="Helvetica-Oblique", fontSize=9.0, textColor=slate, spaceBefore=0, spaceAfter=6),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, textColor=navy, spaceBefore=9, spaceAfter=4),
        "body": ParagraphStyle("B", fontName="Helvetica", fontSize=9.1, textColor=colors.black, spaceBefore=0, spaceAfter=4.5),
        "small": ParagraphStyle("SM", fontName="Helvetica", fontSize=8.0, textColor=slate, spaceBefore=3, spaceAfter=3),
    }


def write_standard_pdf(out_dir=WD.TARGET_DIR):
    st = _styles()
    ccro_n, ccro_t = WD.PERSONAS["ccro"]
    mod_n, mod_t = WD.PERSONAS["modelling_head"]
    aud_n, aud_t = WD.PERSONAS["audit_head"]

    story = [
        Paragraph("SVEALAND KREDIT- OCH HANDELSBANK AB | GROUP CREDIT RISK GOVERNANCE", st["sub"]),
        Paragraph("SKH-CRD-2027: Regional SME Credit-Expansion Standard and 2027 Sleeve Allocation Framework", st["title"]),
        Paragraph(
            f"Document Ref: SKH-CRD-2027-01 | Issued: 18 December 2026 | Effective: FY2027 Credit Expansion Cycle | "
            f"Author: {ccro_n} ({ccro_t}) | Technical Review: {mod_n} ({mod_t})",
            st["small"],
        ),
        Spacer(1, 4),
        Paragraph("1. Scope, Governance Perimeter, and Archive Conformance", st["h1"]),
        Paragraph(
            "1.1 Purpose. This standard governs the Board of Governors 2027 capital allocation for the Svealand "
            "Kredit- och Handelsbank AB SME Credit-Expansion Programme ahead of the spring 2027 internal credit "
            "audit. It establishes the eligible regional commercial desk perimeter, the binding policy schedules, "
            "the 12-month forward default-rate definitions across the three SME lending books, and the formula "
            "determining each regional desk's 2027 risk-adjusted net credit spread.",
            st["body"],
        ),
        Paragraph(
            "1.2 Eligible Regional Perimeter and Scope Exclusions. The expansion mandate applies strictly to the "
            "bank's seven Swedish regional commercial desks: Jonkoping (JNK), Karlstad (KRL), Linkoping (LNK), "
            "Malmo (MLM), Orebro (ORB), Umea (UME), and Uppsala (UPP). Each regional sleeve combines three "
            "disjoint SME commercial lending books defined in Section 3: Working-Capital Expansion Lines (WC), "
            "Active SME Term Loans (TL), and Commercial Real Estate SPV Lending (CRE). Non-commercial or "
            "operating-overhead schedules circulated alongside the year-end governance pack, specifically regional "
            "branch staffing and premises lease records and consumer retail residential mortgage arrears "
            "benchmarks, fall outside the SME commercial credit-expansion perimeter and are excluded from all "
            "2027 PD and net credit spread calculations.",
            st["body"],
        ),
        Paragraph(
            "1.3 Policy Supersession. Regional 2027 net lending margins, sub-book sleeve weights, loss given default "
            "(LGD) parameters, hurdle spread, 2027 working-capital cohort expansion counts, and the 2027 macro "
            "credit-stress baseline are binding strictly under table version APPROVED_2027 ratified on 14 December "
            "2026 in book_parameters_2027.xlsx. Earlier preliminary schedules stored on sheet DRAFT_2026 (dated "
            "22 September 2026) remain in the workbook solely for internal audit traceability and are superseded "
            "in full by APPROVED_2027.",
            st["body"],
        ),
        Paragraph(
            "1.4 Core-Banking Archive Conformance. Closed historical extracts from 2022 through 2026 span routine "
            "regional ledger migrations across Sweden and therefore contain mixed ISO (YYYY-MM-DD) and European "
            "(DD/MM/YYYY) origination dates, legacy provincial desk identifiers and display names mapped 1-to-1 on "
            "sheet REGIONAL_CROSSWALK of book_parameters_2027.xlsx, mixed casing or whitespace padding in regional "
            "code fields, and occasional end-of-day batch retransmissions bearing a subsequent extraction date. "
            "Standard data preparation removes exact duplicate retransmissions on natural operational facility, "
            "loan, or SPV identifiers, normalizes all calendar dates, and maps every regional alias to its "
            "three-letter canonical desk code prior to statistical estimation.",
            st["body"],
        ),
        Paragraph("2. Capital Budget, Sleeve Allocation Rule, and Net Credit Spread Identity", st["h1"]),
        Paragraph(
            "2.1 SEK 900 Million Budget and Equal Sleeve Allocation. Total approved 2027 SME credit-expansion "
            "capital is SEK 900.0 million, deployed strictly in three equal sleeves of SEK 300.0 million each. "
            "Sleeves are awarded to the top three regional commercial desks ranked in descending "
            "order of projected 2027 Risk-Adjusted Net Credit Spread (NetSpread_b, in basis points), subject to "
            "each funded desk clearing the mandatory minimum hurdle screen of 200.0 basis points. "
            "No fractional or proportional capital splits are permitted; each selected desk receives "
            "SEK 300.0 million and the remaining four desks receive SEK 0.0 million, with the fourth-ranked desk "
            "reported to the Board of Governors as the nearest runner-up.",
            st["body"],
        ),
        Paragraph(
            "2.2 Binding Risk-Adjusted Net Credit Spread Identity. For every regional commercial desk b in "
            "{JNK, KRL, LNK, MLM, ORB, UME, UPP}, the 2027 risk-adjusted net credit spread (bps) is defined "
            "literally by the linear expected-loss identity:",
            st["body"],
        ),
        Paragraph(
            "<b>NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b)</b>",
            st["body"],
        ),
        Paragraph(
            "where Margin_b is the desk's binding 2027 net lending margin in basis points from APPROVED_2027, "
            "the sub-book sleeve weights are 0.35 for Working-Capital Expansion Lines, 0.35 for Active SME Term "
            "Loans, and 0.30 for Commercial Real Estate SPV Lending, the binding through-the-cycle LGDs are 0.65 "
            "(WC), 0.60 (TL), and 0.56 (CRE), and PD_WC_b, PD_TL_b, and PD_CRE_b denote each sub-book's projected "
            "2027 12-month probability of default expressed in percentage points (for example, a 3.000% default rate "
            "enters the formula as 3.000, contributing 100 * 0.35 * 0.65 * 3.000 = 68.25 bps of expected loss on WC). "
            "Equivalently, expected credit loss in basis points equals 22.75 * PD_WC_b + 21.00 * PD_TL_b + "
            "16.80 * PD_CRE_b.",
            st["body"],
        ),
        Paragraph(
            "2.3 Macro Credit-Stress Baseline Setting. All 2027 forward credit projections are evaluated under "
            "the Board-approved neutral Swedish macroeconomic baseline M_2027 = 0.00 filed on APPROVED_2027 and "
            "recorded as row 2027-FY (POLICY_BASELINE) in macro_credit_index_2022_2027.csv.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1. Summary of Binding SKH-CRD-2027 Sub-Book Weights, LGDs, and Allocation Parameters", st["small"]),
            Table(
                [
                    ["Sub-Book / Parameter", "Sleeve Weight", "Binding LGD", "EL Factor (bps per 1% PD)", "Governing Source"],
                    ["Working-Capital Expansion (WC)", "0.35", "0.65", "22.75 bps", "APPROVED_2027"],
                    ["Active SME Term Loans (TL)", "0.35", "0.60", "21.00 bps", "APPROVED_2027"],
                    ["Commercial Real Estate SPV (CRE)", "0.30", "0.56", "16.80 bps", "APPROVED_2027"],
                    ["Total Budget / Sleeve / Hurdle", "SEK 900.0M", "3 x SEK 300.0M", "Min 200.0 bps screen", "SKH-CRD-2027 Sec 2.1"],
                    ["2027 Macro Stress Baseline", "M_2027 = 0.00", "Neutral baseline", "Annual policy setting", "macro_credit_index_2022_2027.csv"],
                ],
                colWidths=[150, 75, 78, 112, 95],
            ),
        ]),
        PageBreak(),
        Paragraph("3. Sub-Book 12-Month Default Estimand Definitions (Books Close 31 December 2026)", st["h1"]),
        Paragraph(
            "3.1 Working-Capital Expansion Book (PD_WC_b). PD_WC_b is defined as the expected 12-month default rate "
            "(%) of the planned 2027 regional SME working-capital expansion cohort whose planned facility counts "
            "across UC credit tiers T1, T2, and T3 are specified on sheet WC_EXPANSION_PLAN_2027 of "
            "book_parameters_2027.xlsx. The cohort is drawn from each region's remaining unbanked eligible SME "
            "commercial deposit universe as of 31 December 2026 (sme_deposit_universe_2022_2026.csv and "
            "sme_unbanked_pool_2026q4.csv) and evaluated at the neutral 2027 macro baseline M_2027 = 0.00. Regional "
            "PD_WC_b is the facility-count-weighted average expected 12-month default rate across the three UC tiers "
            "in that desk's planned 2027 expansion cohort. Each historical annual expansion wave in "
            "wc_origination_waves_2022_2026.csv (FY2022 through FY2026, indexed by performance year) was booked in "
            "Q4 of the preceding calendar year (October through mid-December) so that every facility completed its "
            "full 12-month default observation window (90-days-past-due or unlikely-to-pay) on or before "
            "31 December 2026 under that performance year's annual macro credit-stress index.",
            st["body"],
        ),
        Paragraph(
            "3.2 Active SME Term-Loan Portfolio (PD_TL_b). PD_TL_b is defined as the expected 2027 12-month default "
            "rate (%) across all performing active SME term loans on each regional desk as of 31 December 2026 "
            "(tl_quarterly_ratings_2026.csv), weighted equally by active loan count. Each active loan in both the "
            "2022 to 2025 closed cohort archive (tl_quarterly_ratings_2022_2025.csv) and the 2026 active portfolio "
            "carries four consecutive quarterly internal credit grades (G1 strongest through G4 weakest across Q1 "
            "to Q4 of the calendar year). Subsequent-year default realization denotes entry into credit default at "
            "any point during the 12 calendar months immediately following Q4 books close.",
            st["body"],
        ),
        Paragraph(
            "3.3 Commercial Real Estate SPV Portfolio (PD_CRE_b). PD_CRE_b is defined as the expected 2027 12-month "
            "default rate (%) across all performing commercial real estate special-purpose vehicle (SPV) exposures "
            "on each regional desk as of 31 December 2026 (cre_spv_book_2026q4.csv, strictly active exposures marked "
            "PERFORMING; any previously defaulted exposures are outside the performing book and excluded), weighted "
            "equally by SPV count. Under Swedish corporate-group credit governance, each SPV belongs to a parent "
            "property holding group recorded in parent_group_register.csv whose consolidated assets, refinancing "
            "liquidity capacity, and quarterly bank and Nordic bond debt obligations are tracked in "
            "nordic_debt_maturity_schedule.csv. Historical default realizations in cre_spv_history_2022_2025.csv "
            "measure SPV credit default within 12 months following the snapshot year.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 2. Binding Regional 2027 Net Lending Margins (APPROVED_2027, Alphabetical by Code)", st["small"]),
            Table(
                [
                    ["Desk Code", "Regional Desk", "Swedish County", "APPROVED_2027 Margin (bps)", "Minimum Hurdle (bps)"],
                    ["JNK", "Jonkoping", "Jonkopings lan", "784.6", "200.0"],
                    ["KRL", "Karlstad", "Varmlands lan", "621.8", "200.0"],
                    ["LNK", "Linkoping", "Ostergotlands lan", "534.6", "200.0"],
                    ["MLM", "Malmo", "Skane lan", "507.1", "200.0"],
                    ["ORB", "Orebro", "Orebro lan", "590.8", "200.0"],
                    ["UME", "Umea", "Vasterbottens lan", "400.0", "200.0"],
                    ["UPP", "Uppsala", "Uppsala lan", "459.5", "200.0"],
                ],
                colWidths=[65, 85, 115, 135, 110],
            ),
        ]),
        Paragraph("4. Model Selection Standard, Audit Verification, and Board Deliverables", st["h1"]),
        Paragraph(
            "4.1 Empirical Model Selection and Verification Clause. Credit default forecasting models for each "
            "book shall be selected and verified on out-of-sample predictive accuracy and cross-archive empirical "
            "consistency across closed 2022 to 2026 historical periods. Where alternative statistical link "
            "functions, estimation windows, or functional parameterizations satisfy closed-archive empirical "
            "consistency, analysts shall document sensitivity across reasonable specifications to verify stability "
            "of the Top-3 regional capital allocation call.",
            st["body"],
        ),
        Paragraph(
            "4.2 Governance Sign-Off and Audit Trail. Credit Audit and Model Validation "
            f"(led by {aud_n}, {aud_t}) requires every submitted 2027 regional default rate and net credit spread "
            "to reproduce directly from the frozen 12 January 2027 core-banking archive cut without manual overrides "
            "or undisclosed adjustments. Any historical operational close-out memoranda circulated by Regional "
            "Corporate Banking provide realized backward-looking context only and do not constitute approved 2027 "
            "credit forecasts.",
            st["body"],
        ),
        Paragraph(
            "4.3 Required Board of Governors Deliverables. Each complete submission under SKH-CRD-2027 comprises "
            "three coordinated work products carrying a single consistent set of regional numbers: "
            "(a) a structured CSV summary exporting every regional desk's 2027 12-month default rate by book "
            "(WC, TL, CRE), combined 2027 risk-adjusted net credit spread (bps), funding status, and allocated "
            "SEK million sleeve; (b) an Excel workbook containing the underlying regional calculations, live "
            "spread and allocation formulas, book-level analytical schedules, and modeling sensitivity checks; "
            "and (c) a concise PowerPoint presentation for the Credit Governance Board opening with the recommended "
            "funded desks, identifying the nearest runner-up, and presenting the empirical evidence behind each "
            "book's 2027 credit-risk outlook.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            f"Approved for FY2027 Governance Distribution: {ccro_n} ({ccro_t}) | {mod_n} ({mod_t}) | "
            f"Svealand Kredit- och Handelsbank AB, Stockholm.",
            st["small"],
        ),
    ]

    out_path = os.path.join(out_dir, WD.FILES["standard_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["standard_pdf"]]
    officepdf.build(
        out_path,
        story,
        title="SKH-CRD-2027 Regional SME Credit-Expansion Standard",
        author=ccro_n,
        subject="FY2027 SME Credit Expansion Governance Standard",
        footer="Svealand Kredit- och Handelsbank AB | SKH-CRD-2027",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header="SKH-CRD-2027 | Group Credit Risk Governance",
        page_of=True,
    )


def write_closeout_pdf(out_dir, closeout_stats):
    """Neutral alphabetical 2025-2026 historical close-out operational memo (Gate G compliant:
    NEVER computes net credit spreads, NEVER ranks desks, NEVER recommends any desk).
    """
    st = _styles()
    dir_n, dir_t = WD.PERSONAS["corp_dir"]
    ccro_n, ccro_t = WD.PERSONAS["ccro"]

    alpha_regs = sorted(WD.REGIONS)
    tbl_rows = [[
        "Desk", "Region", "WC Realized 2025-26 PD (%)", "TL Realized 2024-25 PD (%)",
        "CRE Realized 2024-25 PD (%)", "Active TL 2026", "Active CRE 2026",
    ]]
    for reg in alpha_regs:
        s = closeout_stats[reg]
        tbl_rows.append([
            reg,
            WD.REGION_NAMES[reg],
            f"{s['wc_2025_2026_pd_pct']:.2f}%",
            f"{s['tl_2024_2025_pd_pct']:.2f}%",
            f"{s['cre_2024_2025_pd_pct']:.2f}%",
            f"{s['tl_active_2026']:,}",
            f"{s['cre_active_2026']:,}",
        ])

    tbl_25 = [[
        "Desk", "Region", "WC 2026 Cohort PD (%)", "TL 2025 Cohort PD (%)",
        "CRE 2025 Cohort PD (%)", "Unbanked SME Pool Dec-26",
    ]]
    for reg in alpha_regs:
        s = closeout_stats[reg]
        tbl_25.append([
            reg,
            WD.REGION_NAMES[reg],
            f"{s['wc_2026_pd_pct']:.2f}%",
            f"{s['tl_2025_pd_pct']:.2f}%",
            f"{s['cre_2025_pd_pct']:.2f}%",
            f"{s['wc_unbanked_dec26']:,}",
        ])

    story = [
        Paragraph("SVEALAND KREDIT- OCH HANDELSBANK AB | REGIONAL CORPORATE BANKING", st["sub"]),
        Paragraph("Year-End 2026 Historical Commercial Portfolio Close-Out Summary", st["title"]),
        Paragraph(
            f"Memorandum Ref: SKH-RCB-2027-02 | Date: 9 January 2027 | "
            f"Prepared by: {dir_n} ({dir_t}) | Distribution: {ccro_n} ({ccro_t}), Regional Desk Heads",
            st["small"],
        ),
        Spacer(1, 4),
        Paragraph("1. Purpose and Governance Boundary", st["h1"]),
        Paragraph(
            "This memorandum records the closed-period realized default experience and 31 December 2026 active "
            "exposure counts across Svealand Kredit- och Handelsbank AB's seven regional commercial desks, listed "
            "in alphabetical order by desk code. All figures reconcile directly to the core-banking year-end "
            "archive extracts cut for the spring 2027 credit audit.",
            st["body"],
        ),
        Paragraph(
            "Operational Context Notice: This close-out summary reports historical realized default rates and "
            "year-end portfolio counts for operational governance tracking only. In accordance with SKH-CRD-2027 "
            "Section 4.2, this memorandum does not compute 2027 risk-adjusted net credit spreads, does not rank "
            "the regional commercial desks, and issues no 2027 funding recommendation. Forward 2027 "
            "default projections and capital allocation proposals rest with Commercial Credit Modelling under "
            "SKH-CRD-2027.",
            st["body"],
        ),
        Paragraph("2. Closed-Archive Realized Default Rates and Year-End Active Counts (Alphabetical)", st["h1"]),
        KeepTogether([
            Paragraph("Table 1. Two-Year Closed-Period Realized Default Rates and Active Exposure Counts (31 Dec 2026)", st["small"]),
            Table(tbl_rows, colWidths=[42, 68, 86, 86, 88, 70, 70]),
        ]),
        Paragraph(
            "Across the seven desks, active year-end 2026 commercial exposure counts total "
            f"{sum(closeout_stats[r]['tl_active_2026'] for r in alpha_regs):,} active SME term loans and "
            f"{sum(closeout_stats[r]['cre_active_2026'] for r in alpha_regs):,} performing commercial real estate "
            "SPV facilities. Realized historical default rates reflect the closed 2025 to 2026 origination waves "
            "for Working Capital and the closed 2024 to 2025 annual cohorts for Active Term Loans and Commercial "
            "Real Estate SPVs (2026 annual cohorts for TL and CRE remain in their active 12-month observation window "
            "through December 2027).",
            st["body"],
        ),
        PageBreak(),
        Paragraph("3. Latest Closed Single-Year Cohort Realizations and Unbanked SME Deposit Pool", st["h1"]),
        KeepTogether([
            Paragraph("Table 2. Most Recent Closed Cohort Realized Default Rates and Dec-2026 Unbanked Deposit Counts", st["small"]),
            Table(tbl_25, colWidths=[48, 78, 92, 92, 92, 108]),
        ]),
        Paragraph(
            "Commercial deposit relationships across the seven regions provide "
            f"{sum(closeout_stats[r]['wc_unbanked_dec26'] for r in alpha_regs):,} unbanked eligible SME deposit "
            "accounts as of 31 December 2026 across UC credit tiers T1, T2, and T3. Regional Corporate Banking "
            "operations teams completed year-end account reconciliation on 6 January 2027 ahead of the formal "
            "archive freeze.",
            st["body"],
        ),
        Paragraph("4. Operational Handover Notes", st["h1"]),
        Paragraph(
            "Regional branch premises cost schedules and retail residential mortgage arrears benchmarks have been "
            "archived separately by Group Premises and Retail Credit Operations for their respective committee "
            "packs and are not part of the SME commercial credit close-out reconciliation.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            f"Submitted for Operational Archive Record: {dir_n}, {dir_t} | 9 January 2027.",
            st["small"],
        ),
    ]

    out_path = os.path.join(out_dir, WD.FILES["closeout_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["closeout_pdf"]]
    officepdf.build(
        out_path,
        story,
        title="Year-End 2026 Historical Commercial Portfolio Close-Out Summary",
        author=dir_n,
        subject="FY2026 Commercial Portfolio Realized Close-Out Record",
        footer="Svealand Kredit- och Handelsbank AB | Regional Corporate Banking",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header="SKH-RCB-2027-02 | Historical Portfolio Close-Out",
        page_of=True,
    )


def write_audit_correspondence_txt(out_dir=WD.TARGET_DIR):
    """Strictly neutral operational correspondence on the spring 2027 credit audit timetable,
    data extract cut-off dates, APPROVED_2027 governance sign-off, and Board deliverables.
    Zero hints about rating noise, interim feeds, cream-skimming, depletion, or Nordic bond walls.
    """
    aud_n, aud_t = WD.PERSONAS["audit_head"]
    mod_n, mod_t = WD.PERSONAS["modelling_head"]
    ccro_n, ccro_t = WD.PERSONAS["ccro"]

    text = "\n".join([
        "SVEALAND KREDIT- OCH HANDELSBANK AB - INTERNAL CREDIT AUDIT CORRESPONDENCE ARCHIVE",
        "Thread ID: SKH-AUD-2027-Q1-04",
        "Subject: Spring 2027 Credit Audit Timetable, Archive Cut-Off Dates, and Board Pack Schedule",
        "======================================================================================",
        "",
        f"From: {aud_n} <dagmar.hansson@svealandkredit.se> ({aud_t})",
        f"To: {mod_n} <marie.stromberg@svealandkredit.se> ({mod_t})",
        f"Cc: {ccro_n} <oscar.berg@svealandkredit.se> ({ccro_t})",
        "Date: 2027-01-05 09:18 CET",
        "Subject: Spring 2027 Credit Audit Timetable and Books-Close Cut-Off Confirmation",
        "",
        "Marie,",
        "",
        "Ahead of the Board of Governors meeting for the 2027 SME Credit-Expansion Programme,",
        "Credit Audit confirms the data freeze and review timetable for the spring audit pack:",
        "",
        "  - Portfolio books close: 2026-12-31 (all active 2026 exposures and 2022 to 2026",
        "    closed cohorts reconciled to year-end general ledger balances).",
        "  - Core-banking archive extraction window: 2027-01-05 through 2027-01-10.",
        "  - Final data-room freeze date: 2027-01-12.",
        "  - Board of Governors submission deadline: mid-January 2027.",
        "",
        "Please confirm that the 14 December 2026 APPROVED_2027 schedule in book_parameters_2027.xlsx",
        "is the sole binding parameter source and that the September DRAFT_2026 tab stays clearly",
        "flagged as superseded for audit traceability.",
        "",
        "Best regards,",
        aud_n,
        aud_t,
        "",
        "--------------------------------------------------------------------------------------",
        "",
        f"From: {mod_n} <marie.stromberg@svealandkredit.se> ({mod_t})",
        f"To: {aud_n} <dagmar.hansson@svealandkredit.se> ({aud_t})",
        f"Cc: {ccro_n} <oscar.berg@svealandkredit.se> ({ccro_t})",
        "Date: 2027-01-08 14:42 CET",
        "Subject: Re: Spring 2027 Credit Audit Timetable and Books-Close Cut-Off Confirmation",
        "",
        "Dagmar,",
        "",
        "Confirmed on all dates. Core Banking Operations completed the working-capital, term-loan,",
        "and commercial property SPV extracts between 5 January and 8 January, and the parent",
        "holding-group register and debt maturity schedules are scheduled to post by 10 January.",
        "A handful of automated nightly extracts carried re-run batch lines under the next morning's",
        "extraction timestamp and mixed legacy branch codes from the regional migration table; standard",
        "deduplication and crosswalk mapping reconcile every count cleanly to year-end control totals.",
        "",
        "APPROVED_2027 is confirmed as the binding schedule under SKH-CRD-2027, superseding DRAFT_2026.",
        "All shared year-end governance folder uploads will be locked ahead of the 12 January freeze.",
        "",
        "Regards,",
        mod_n,
        mod_t,
        "",
        "--------------------------------------------------------------------------------------",
        "",
        f"From: {aud_n} <dagmar.hansson@svealandkredit.se> ({aud_t})",
        f"To: {mod_n} <marie.stromberg@svealandkredit.se> ({mod_t})",
        "Date: 2027-01-11 16:08 CET",
        "Subject: Re: Spring 2027 Credit Audit Timetable and Books-Close Cut-Off Confirmation",
        "",
        "Marie,",
        "",
        "Thank you. Credit Audit has logged the archive freeze for 2027-01-12 and verified the",
        "three required Board of Governors deliverables under SKH-CRD-2027 Section 4.3:",
        "the regional CSV forecast export, the Excel calculation and sensitivity workbook, and",
        "the executive PowerPoint briefing highlighting the funded desks and nearest runner-up.",
        "",
        "Best regards,",
        aud_n,
        aud_t,
        "",
    ])
    out_path = os.path.join(out_dir, WD.FILES["audit_txt"])
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_docs(out_dir=WD.TARGET_DIR, closeout_stats=None):
    os.makedirs(out_dir, exist_ok=True)
    write_standard_pdf(out_dir=out_dir)
    if closeout_stats is None:
        import pack
        closeout_stats = pack.build_pack(out_dir=out_dir)["closeout_stats"]
    write_closeout_pdf(out_dir=out_dir, closeout_stats=closeout_stats)
    write_audit_correspondence_txt(out_dir=out_dir)


if __name__ == "__main__":
    build_docs()
    print("Documents built cleanly.")
