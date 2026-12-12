#!/usr/bin/env python3
"""task34/generator/docs.py: Build the two PDFs via officepdf.py (LibreOffice Writer export,
Helvetica reportlab styles, aware UTC timestamps, producer='LibreOffice 24.8') and the neutral
operational cutover notes under task34/target/:
  1. SKH_2027_SME_Credit_Allocation_Brief.pdf  (governing WHAT-only Board brief, zero method hints,
     unlabelled distractors, natural commercial banking governance prose)
  2. portfolio_review_2026.pdf                 (neutral alphabetical 2025-2026 close-out review, Gate G safe)
  3. archive_cutover_notes_2026q4.txt          (routine freeze logistics correspondence aligned with CSV pull dates)
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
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
    ink = colors.HexColor("#111827")
    return {
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=navy, spaceAfter=4, alignment=TA_LEFT),
        "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=9.5, leading=12.5, textColor=slate, spaceAfter=8, alignment=TA_LEFT),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=navy, spaceBefore=10, spaceAfter=4, alignment=TA_LEFT),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.2, leading=13, textColor=ink, spaceAfter=5, alignment=TA_LEFT),
        "small": ParagraphStyle("small", fontName="Helvetica-Oblique", fontSize=8.2, leading=11, textColor=slate, spaceAfter=4, alignment=TA_LEFT),
    }


def write_brief_pdf(out_dir=WD.TARGET_DIR):
    """Build SKH_2027_SME_Credit_Allocation_Brief.pdf: pins every decision rule, formula,
    population, unit, accounting field definition, macro baseline, scope exclusion, and
    deliverable strictly as natural WHAT-only commercial credit governance prose.
    """
    st = _styles()
    ccro_n, ccro_t = WD.PERSONAS["ccro"]
    mod_n, mod_t = WD.PERSONAS["modelling_head"]
    aud_n, aud_t = WD.PERSONAS["audit_head"]

    alpha_regs = sorted(WD.REGIONS)
    margin_rows = [["Desk Code", "Regional Desk", "Swedish County", "2027 Margin (bps)", "Minimum Screen (bps)"]]
    for reg in alpha_regs:
        margin_rows.append([
            reg,
            WD.REGION_NAMES[reg],
            WD.REGION_COUNTIES[reg],
            f"{WD.FILED_MARGINS[reg]:.1f}",
            f"{WD.HURDLE_BPS:.1f}",
        ])

    story = [
        Paragraph("SVEALAND KREDIT- OCH HANDELSBANK AB", st["subtitle"]),
        Paragraph(f"{WD.BRIEF_CODE}: 2027 Regional SME Credit Allocation Brief", st["title"]),
        Paragraph(
            f"Issuing Office: Group Credit Risk Governance | Owner: {ccro_n} ({ccro_t}) | "
            f"Effective: 18 December 2026 | Portfolio Books Close: 31 December 2026",
            st["subtitle"],
        ),
        Paragraph("1. Mandate, Regional Desk Perimeter, and Scope Exclusions", st["h1"]),
        Paragraph(
            "1.1 Governance Purpose. This Board allocation brief sets out the binding financial definitions, "
            "capital-placement rule, risk-adjusted spread identity, and sub-book 12-month default-rate definitions "
            "for the annual 2027 SME credit-expansion capital allocation of Svealand Kredit- och Handelsbank AB (SKH) "
            "across its seven Swedish regional commercial desks: Jonkoping (JNK), Karlstad (KRL), Linkoping (LNK), "
            "Malmo (MLM), Orebro (ORB), Umea (UME), and Uppsala (UPP).",
            st["body"],
        ),
        Paragraph(
            "1.2 Books-Close Date and Authoritative Parameters. All active commercial lending books close at "
            "31 December 2026 and archive extracts are frozen as of 12 January 2027. Binding 2027 regional net "
            "lending margins, sub-book sleeve weights, loss-given-default (LGD) parameters, and the neutral 2027 "
            "macroeconomic baseline reside in book_parameters_2027.xlsx (tabs DESK_MARGINS, SLEEVE_WEIGHTS_LGD, "
            "and MACRO_BASELINE_2027). Regional commercial desks are identified by their three-letter uppercase "
            "codes (JNK, KRL, LNK, MLM, ORB, UME, and UPP), and core-banking exports reconcile on unique facility, "
            "loan, SPV, parent holding-group, and transaction identifiers.",
            st["body"],
        ),
        Paragraph(
            "1.3 Out-of-Scope Operations. The capital allocation mandate covers solely the three commercial SME "
            "lending books defined in Sections 3.1 to 3.3 and excludes corporate branch premises and staffing "
            "operations as well as retail residential mortgage books managed under separate bank committees.",
            st["body"],
        ),
        Paragraph("2. Capital Budget, Equal-Sleeve Placement Rule, and Net Credit Spread Identity", st["h1"]),
        Paragraph(
            "2.1 Fixed Budget and Equal-Sleeve Rule. The Board of Directors has authorized a total 2027 SME "
            "credit-expansion capital budget of SEK 900.0 million. Capital is placed in up to three equal sleeves "
            "of SEK 300.0 million each to the top three regional commercial desks ranked descending by 2027 "
            "risk-adjusted net credit spread, subject to each funded desk clearing a minimum net credit spread "
            "screen of 200.0 basis points. Any desk with a 2027 risk-adjusted net credit spread strictly below "
            "200.0 basis points is ineligible for funding; if fewer than three desks clear the 200.0 basis points "
            "screen, only those clearing desks receive SEK 300.0 million sleeves and the unplaced portion stays "
            "unallocated. Submissions also identify the closest unfunded regional desk (fourth-ranked when three "
            "desks clear the 200.0 basis points screen) as the closest runner-up.",
            st["body"],
        ),
        Paragraph(
            "2.2 Risk-Adjusted Net Credit Spread Formula. For each regional commercial desk b, the 2027 "
            "risk-adjusted net credit spread (in basis points, evaluated at full numerical precision) is defined "
            "as the desk's filed 2027 net lending margin less expected credit loss across the three commercial "
            "SME sub-books using fixed sleeve weights and LGDs:",
            st["body"],
        ),
        Paragraph(
            "<b>NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b)</b>",
            st["body"],
        ),
        Paragraph(
            "Here Margin_b is the regional 2027 net lending margin in basis points from DESK_MARGINS, and "
            "PD_WC_b, PD_TL_b, and PD_CRE_b are each desk's projected 2027 12-month default rates expressed in "
            "percentage points (for example, 3.25 for 3.25%). Each 1.00 percentage point of default rate reduces "
            "NetSpread_b by 22.75 bps for Working Capital, 21.00 bps for Term Loans, and 16.80 bps for Commercial "
            "Real Estate SPVs.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1. Fixed 2027 Commercial Sub-Book Sleeve Weights and LGD Schedule", st["small"]),
            Table(
                [
                    ["Sub-Book", "Commercial Lending Product", "Sleeve Weight", "LGD", "EL Factor (bps per 1% PD)"],
                    ["WC", "SME Working-Capital Overdraft Book", "0.35", "0.65", "22.75"],
                    ["TL", "Active SME Term-Loan Portfolio", "0.35", "0.60", "21.00"],
                    ["CRE", "Commercial Real Estate SPV Book", "0.30", "0.56", "16.80"],
                ],
                colWidths=[55, 185, 80, 60, 125],
            ),
        ]),
        KeepTogether([
            Paragraph("Table 2. Filed Regional 2027 Net Lending Margins (Alphabetical by Desk Code)", st["small"]),
            Table(margin_rows, colWidths=[68, 92, 120, 115, 110]),
        ]),
        PageBreak(),
        Paragraph("3. Sub-Book 2027 12-Month Default-Rate Definitions", st["h1"]),
        Paragraph(
            "Across all three sub-books, default denotes entry into 90-days-past-due arrears or unlikely-to-pay "
            "credit default during the 12 calendar months following the 31 December snapshot date. Every historical "
            "2022 to 2025 snapshot cohort closed its full 12-month performance window on or before 31 December 2026.",
            st["body"],
        ),
        Paragraph(
            "3.1 Working-Capital SME Overdraft Book (PD_WC_b). PD_WC_b is defined as the expected 2027 12-month "
            "default rate (%) across all performing year-end 2026 SME working-capital overdraft facilities on desk b "
            "(exposures marked PERFORMING as of 31 December 2026), weighted equally by facility count and evaluated "
            "at the neutral 2027 macro credit-stress baseline M_2027 = 0.00. Historical closed overdraft snapshots "
            "(2022 through 2025 year-ends) track default outcomes over the immediately following calendar "
            "performance year (2023 through 2026), linked by performance_year = calendar_year to "
            "annual_credit_stress_index in the bank's annual macro credit-stress series "
            "(macro_credit_index_2022_2027.csv). In the overdraft books, net_drawn_sek represents the 31 December "
            "drawn overdraft balance minus operating account cash balance in SEK against committed_limit_sek; "
            "negative net_drawn_sek balances denote a net operating cash surplus on the account and balances above "
            "committed_limit_sek reflect temporary over-limit drawings, so balance-to-limit utilization is evaluated "
            "directly as net_drawn_sek / committed_limit_sek without clamping. Commercial operating-account "
            "clearing transaction records log dated movements during each snapshot year with positive integer "
            "SEK amounts across three flow categories: SUPPLIER_SETTLEMENT (trade-supplier settlement outflow), "
            "TAX_REMITTANCE (Skatteverket VAT and payroll-tax remittance outflow), and OPERATING_RECEIPT "
            "(commercial customer operating receipt inflow).",
            st["body"],
        ),
        Paragraph(
            "3.2 Active SME Term-Loan Portfolio (PD_TL_b). PD_TL_b is defined as the expected 2027 12-month default "
            "rate (%) across all performing active SME term loans on desk b as of 31 December 2026, weighted "
            "equally by active loan count. Each loan across both the closed 2022 to 2025 annual cohorts and the "
            "active 2026 portfolio carries four consecutive quarterly internal credit grades (G1 strongest through "
            "G4 weakest across Q1 to Q4 of the calendar year). Subsequent-year default realization denotes credit "
            "default within the 12 calendar months immediately following Q4 books close.",
            st["body"],
        ),
        Paragraph(
            "3.3 Commercial Real Estate SPV Portfolio (PD_CRE_b). PD_CRE_b is defined as the expected 2027 12-month "
            "default rate (%) across all performing commercial real estate special-purpose vehicle (SPV) exposures "
            "on desk b as of 31 December 2026 (strictly active exposures marked PERFORMING; previously defaulted "
            "exposures are outside the performing book), weighted equally by SPV count. Under Swedish corporate-group "
            "credit administration, each SPV belongs to a parent property holding group whose consolidated property "
            "assets, refinancing liquidity capacity, and quarterly bank syndicate and Nordic corporate bond debt "
            "obligations across eight forward quarters are maintained in the group register and Nordic maturity "
            "schedules. Historical SPV cohort realizations measure SPV credit default within 12 months following the "
            "snapshot year.",
            st["body"],
        ),
        Paragraph("4. Empirical Verification, Validation Governance, and Board Deliverables", st["h1"]),
        Paragraph(
            "4.1 Empirical Model Verification Clause. Forecasting models for each commercial sub-book are selected "
            "and verified on out-of-sample predictive accuracy and cross-archive empirical consistency across closed "
            "2022 to 2026 historical periods. Where alternative credit-risk model specifications, historical "
            "estimation periods, or statistical formulations satisfy closed-archive empirical consistency, "
            "validation documentation reports sensitivity across reasonable specifications to verify stability "
            "of the regional capital allocation call.",
            st["body"],
        ),
        Paragraph(
            "4.2 Archive Reproducibility and Operational Reviews. Credit Risk Validation "
            f"(led by {aud_n}, {aud_t}) verifies that every submitted 2027 regional default rate and net credit "
            "spread reproduces directly from the frozen 12 January 2027 archive without manual overrides or "
            "undisclosed adjustments. Backward-looking portfolio review memoranda circulated by Regional Corporate "
            "Banking summarize historical realized averages as operational context only and are not approved 2027 "
            "forecasts.",
            st["body"],
        ),
        Paragraph(
            f"4.3 Required Board Deliverables. Each complete submission under {WD.BRIEF_CODE} delivers three "
            "coordinated work products carrying one single consistent set of regional numbers: "
            "(a) a CSV summary (regional_pd_and_spread_2027.csv) reporting each desk's 2027 12-month default rate "
            "by sub-book (WC, TL, CRE), expected credit loss, risk-adjusted net credit spread (bps), screen status, "
            "funding call, and SEK million sleeve; (b) an Excel workbook (svealand_sme_allocation_2027.xlsx) "
            "holding the executive call, live spread and allocation formulas, sub-book calculation schedules, "
            "archive verification checks, and specification comparisons; and (c) a short PowerPoint deck for the "
            "Board of Directors (svealand_credit_committee_2027.pptx) opening with the recommended funded desks, "
            "naming the closest runner-up, and presenting the empirical risk case for each sub-book.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            f"Approved for 2027 Board Allocation Distribution: {ccro_n} ({ccro_t}) | {mod_n} ({mod_t}) | "
            f"Svealand Kredit- och Handelsbank AB, Stockholm.",
            st["small"],
        ),
    ]

    out_path = os.path.join(out_dir, WD.FILES["brief_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["brief_pdf"]]
    officepdf.build(
        out_path,
        story,
        title=f"{WD.BRIEF_CODE} 2027 Regional SME Credit Allocation Brief",
        author=ccro_n,
        subject="FY2027 SME Credit Expansion Allocation Brief",
        footer=f"Svealand Kredit- och Handelsbank AB | {WD.BRIEF_CODE}",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header=f"{WD.BRIEF_CODE} | Group Credit Risk Governance",
        page_of=True,
    )


def write_review_pdf(out_dir, review_stats):
    """Build portfolio_review_2026.pdf from Malte Lindqvist: neutral alphabetical historical
    realized operational close-out context ONLY. Gate G compliant and distractor-silent.
    """
    st = _styles()
    dir_n, dir_t = WD.PERSONAS["corp_dir"]
    ccro_n, ccro_t = WD.PERSONAS["ccro"]

    alpha_regs = sorted(WD.REGIONS)
    tbl1 = [[
        "Desk", "Region", "WC 2025-26 Realized (%)", "TL 2024-25 Realized (%)",
        "CRE 2024-25 Realized (%)", "Active WC", "Active TL", "Active CRE",
    ]]
    tbl2 = [[
        "Desk", "Region", "WC 2026 Perf Yr (%)", "TL 2025 Cohort (%)", "CRE 2025 Cohort (%)",
    ]]
    for reg in alpha_regs:
        s = review_stats[reg]
        tbl1.append([
            reg,
            WD.REGION_NAMES[reg],
            f"{s['wc_2025_2026_pd_pct']:.2f}%",
            f"{s['tl_2024_2025_pd_pct']:.2f}%",
            f"{s['cre_2024_2025_pd_pct']:.2f}%",
            f"{s['wc_active_2026']:,}",
            f"{s['tl_active_2026']:,}",
            f"{s['cre_active_2026']:,}",
        ])
        tbl2.append([
            reg,
            WD.REGION_NAMES[reg],
            f"{s['wc_2026_pd_pct']:.2f}%",
            f"{s['tl_2025_pd_pct']:.2f}%",
            f"{s['cre_2025_pd_pct']:.2f}%",
        ])

    tot_wc = sum(review_stats[r]["wc_active_2026"] for r in alpha_regs)
    tot_tl = sum(review_stats[r]["tl_active_2026"] for r in alpha_regs)
    tot_cre = sum(review_stats[r]["cre_active_2026"] for r in alpha_regs)

    story = [
        Paragraph("SVEALAND KREDIT- OCH HANDELSBANK AB - REGIONAL CORPORATE BANKING", st["subtitle"]),
        Paragraph("Year-End 2026 Commercial Portfolio Operational Review", st["title"]),
        Paragraph(
            f"From: {dir_n} ({dir_t}) | To: {ccro_n} ({ccro_t}) | Date: 11 January 2027 | Ref: SKH-RCB-2027-01",
            st["subtitle"],
        ),
        Paragraph("1. Scope and Operational Notice", st["h1"]),
        Paragraph(
            "This operational review summarizes backward-looking historical realized default percentages and "
            "year-end 2026 active facility counts across Svealand Kredit- och Handelsbank's seven Swedish regional "
            "commercial lending desks, ordered alphabetically by desk abbreviation. All figures below reflect "
            "historical closed-cohort outcomes as of 31 December 2026 and are compiled for operational archive "
            "context only; they are not 2027 credit forecasts and carry no capital allocation ranking.",
            st["body"],
        ),
        Paragraph("2. Two-Year Closed-Period Historical Realizations and Active Book Counts", st["h1"]),
        KeepTogether([
            Paragraph("Table 1. Alphabetical Two-Year Closed Realized Default Rates and Year-End 2026 Active Counts", st["small"]),
            Table(tbl1, colWidths=[38, 62, 76, 76, 78, 56, 58, 60]),
        ]),
        Paragraph(
            f"As of 31 December 2026, active performing SME commercial exposures across the seven desks comprise "
            f"{tot_wc:,} working-capital overdraft facilities, {tot_tl:,} active SME term loans, and {tot_cre:,} "
            "commercial real estate SPV facilities. Closed two-year realized percentages cover the 2024 and 2025 "
            "year-end snapshots (2025 and 2026 performance years) for working-capital overdrafts, alongside the "
            "2024 and 2025 annual cohorts for term loans and commercial property SPVs.",
            st["body"],
        ),
        PageBreak(),
        Paragraph("3. Latest Single-Year Closed Cohort Realizations", st["h1"]),
        KeepTogether([
            Paragraph("Table 2. Alphabetical Most Recent Closed Single-Year Cohort Default Rates", st["small"]),
            Table(tbl2, colWidths=[60, 95, 118, 115, 116]),
        ]),
        Paragraph(
            "Regional Corporate Banking operations completed year-end commercial ledger reconciliation across all "
            "seven counties ahead of the 12 January 2027 data-room freeze. Figures reconcile to the closed "
            "31 December 2026 regional commercial control totals.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            f"Submitted for Operational Archive Record: {dir_n}, {dir_t} | 11 January 2027.",
            st["small"],
        ),
    ]

    out_path = os.path.join(out_dir, WD.FILES["review_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["review_pdf"]]
    officepdf.build(
        out_path,
        story,
        title="Year-End 2026 Commercial Portfolio Operational Review",
        author=dir_n,
        subject="FY2026 Regional Commercial Portfolio Historical Review",
        footer="Svealand Kredit- och Handelsbank AB | Regional Corporate Banking",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header="SKH-RCB-2027-01 | Historical Portfolio Review",
        page_of=True,
    )


def write_cutover_notes_txt(out_dir=WD.TARGET_DIR):
    """Routine operational archive-freeze correspondence between Dagmar Hansson and Marie Stromberg.
    Dates align strictly with CSV extract_pull_date columns and file mtimes; zero analytical hints.
    """
    aud_n, aud_t = WD.PERSONAS["audit_head"]
    mod_n, mod_t = WD.PERSONAS["modelling_head"]
    ccro_n, ccro_t = WD.PERSONAS["ccro"]

    text = "\n".join([
        "SVEALAND KREDIT- OCH HANDELSBANK AB - YEAR-END ARCHIVE CUTOVER CORRESPONDENCE",
        "Reference: SKH-CRV-2027-03",
        "Subject: 2026Q4 Portfolio Books Close and 12 January 2027 Archive Freeze Schedule",
        "================================================================================",
        "",
        f"From: {aud_n} <dagmar.hansson@svealandkredit.se> ({aud_t})",
        f"To: {mod_n} <marie.stromberg@svealandkredit.se> ({mod_t})",
        f"Cc: {ccro_n} <oscar.berg@svealandkredit.se> ({ccro_t})",
        "Date: 2027-01-05 09:20 CET",
        "Subject: 2026Q4 Archive Cutover Window and Freeze Confirmation",
        "",
        "Marie,",
        "",
        "Credit Risk Validation confirms the operational archive schedule ahead of the January 2027",
        "Board of Directors capital-allocation meeting:",
        "",
        "  - Portfolio books close: 2026-12-31 across all seven Swedish regional desks.",
        "  - Core-banking CSV extraction window: 2027-01-04 through 2027-01-11.",
        "  - Final data-room freeze: 2027-01-12.",
        "",
        "Please confirm once the working-capital, term-loan, commercial property SPV, and parent",
        "holding-group extracts are posted alongside book_parameters_2027.xlsx so Validation can",
        "lock the shared folder on 12 January.",
        "",
        "Best regards,",
        aud_n,
        aud_t,
        "",
        "--------------------------------------------------------------------------------",
        "",
        f"From: {mod_n} <marie.stromberg@svealandkredit.se> ({mod_t})",
        f"To: {aud_n} <dagmar.hansson@svealandkredit.se> ({aud_t})",
        f"Cc: {ccro_n} <oscar.berg@svealandkredit.se> ({ccro_t})",
        "Date: 2027-01-11 15:14 CET",
        "Subject: Re: 2026Q4 Archive Cutover Window and Freeze Confirmation",
        "",
        "Dagmar,",
        "",
        "Confirmed. Core Banking Operations posted the macro series and working-capital extracts on",
        "4 to 5 January, the historical term-loan rating panel on 5 January with the active 2026",
        "term-loan extract and overnight batch re-runs on 7 January, and the commercial property SPV",
        "extracts on 7 to 8 January alongside the parent holding-group register (8 January) and",
        "Nordic debt maturity schedules this morning (11 January). A few overnight batch re-runs",
        "posted into the shared folder before final check-in; all control totals reconcile to",
        "31 December 2026 general ledger balances, and book_parameters_2027.xlsx holds the approved",
        "2027 margin and LGD schedule.",
        "",
        "Regards,",
        mod_n,
        mod_t,
        "",
        "--------------------------------------------------------------------------------",
        "",
        f"From: {aud_n} <dagmar.hansson@svealandkredit.se> ({aud_t})",
        f"To: {mod_n} <marie.stromberg@svealandkredit.se> ({mod_t})",
        "Date: 2027-01-12 11:08 CET",
        "Subject: Re: 2026Q4 Archive Cutover Window and Freeze Confirmation",
        "",
        "Marie,",
        "",
        "Thank you. Credit Risk Validation has locked the 2027-01-12 archive freeze and logged the",
        f"three Board deliverables listed in {WD.BRIEF_CODE} Section 4.3: the regional CSV forecast",
        "summary, the Excel calculation workbook, and the Board PowerPoint briefing naming the",
        "recommended funded desks and closest runner-up.",
        "",
        "Best regards,",
        aud_n,
        aud_t,
        "",
    ])
    out_path = os.path.join(out_dir, WD.FILES["cutover_txt"])
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_docs(out_dir=WD.TARGET_DIR, review_stats=None):
    os.makedirs(out_dir, exist_ok=True)
    write_brief_pdf(out_dir=out_dir)
    if review_stats is None:
        import pack
        review_stats = pack.build_pack(out_dir=out_dir)["review_stats"]
    write_review_pdf(out_dir=out_dir, review_stats=review_stats)
    write_cutover_notes_txt(out_dir=out_dir)


if __name__ == "__main__":
    build_docs()
    print("Documents built cleanly.")
