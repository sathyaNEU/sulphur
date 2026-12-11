#!/usr/bin/env python3
"""task39/generator/docs.py: Generate the two shipped PDF documents under task39/target/
strictly via officepdf.build (Word -> LibreOffice Writer PDF export, clean container metadata):
  1) ALCO_LCR_2027_liquidity_stress_standard.pdf  (binding standard, zero method hints)
  2) treasury_it_platform_budget_2027.pdf         (unlabelled corporate IT budget distractor)
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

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
        "title": ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=14, textColor=navy, spaceBefore=0, spaceAfter=4),
        "sub": ParagraphStyle("S", fontName="Helvetica-Oblique", fontSize=9.2, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.8, textColor=navy, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("B", fontName="Helvetica", fontSize=9.3, textColor=colors.black, spaceBefore=0, spaceAfter=5),
        "small": ParagraphStyle("SM", fontName="Helvetica", fontSize=8.2, textColor=slate, spaceBefore=4, spaceAfter=3),
    }


def write_standard_pdf(out_dir=WD.TARGET_DIR):
    st = _styles()
    story = [
        Paragraph("RIJNVELD SPAAR- EN HANDELSBANK N.V.", st["sub"]),
        Paragraph("ALCO-LCR-2027: Regional Liquidity Stress Standard and Standby HQLA Tranche Sizing", st["title"]),
        Paragraph(
            "Document Ref: RSH-ALCO-2027-04 | Issued: 15 December 2026 | Effective: 2027 Annual Stress Cycle | "
            f"Owner: {WD.PERSONAS['alm_head'][0]} ({WD.PERSONAS['alm_head'][1]}) | "
            f"Approved by: {WD.PERSONAS['cro'][0]} ({WD.PERSONAS['cro'][1]})",
            st["small"],
        ),
        Spacer(1, 4),
        Paragraph("1. Scope, Governance Perimeter, and Archive Conformance", st["h1"]),
        Paragraph(
            "1.1 Purpose. This standard governs the Asset and Liability Committee (ALCO) January 2027 severe-stress "
            "30-day liquidity net cash outflow assessment and pre-funding of standby covered-bond Level-1 High-Quality "
            "Liquid Asset (HQLA) liquidity tranches across Rijnveld Spaar- en Handelsbank N.V. regional deposit books.",
            st["body"],
        ),
        Paragraph(
            "1.2 Perimeter and Exclusions. The severe-stress liquidity outflow calculation covers strictly the bank's "
            "seven Dutch regional deposit books (ARN-GELD, EHV-BRAB, GRO-NOOR, MST-LIMB, RTM-RIJN, UTR-MIDD, and "
            "ZWO-OVER) across three mutually disjoint funding channels defined in Section 3: Channel 1 (regional sight "
            "deposits), Channel 2 (corporate operational deposits and committed revolving credit facilities), and "
            "Channel 3 (retail fixed-term deposits). Non-deposit treasury, lending, real-estate, and operating-budget "
            "schedules (such as mortgage portfolio prepayment tracks, branch real-estate lease schedules, and corporate "
            "technology capital budgets) fall outside the severe-stress deposit-outflow perimeter and shall be excluded "
            "from regional cash outflow totals.",
            st["body"],
        ),
        Paragraph(
            "1.3 Policy Supersession. Baseline regional Level-1 HQLA reserve limits and 2027 severe-stress scenario "
            "parameters are binding strictly under version APPROVED_2027 approved by ALCO on 11 December 2026 "
            "(alco_liquidity_policy_2027.xlsx). Earlier working tables labelled DRAFT_2026 (dated 18 September 2026) "
            "are retained in the policy workbook for governance audit traceability only and shall not be used in "
            "tranche sizing or stress calculations.",
            st["body"],
        ),
        Paragraph(
            "1.4 Core-Banking Archive Conformance. Historical extracts across 2022 to 2026 reflect routine Dutch "
            "core-banking system transitions, including mixed regional date formats, legacy provincial branch aliases "
            "mapped in REGIONAL_CROSSWALK, the 2025 corporate deposit ledger migration from legacy treasury extracts "
            "(EUR thousands) to SAP ALM postings (EUR millions), and occasional end-of-day batch retransmissions. "
            "Analysts shall deduplicate exact batch retransmissions on natural operational keys, normalize all dates "
            "to Europe/Amsterdam business dates, map all legacy codes to canonical regional book identifiers, and "
            "align currency units to EUR millions prior to estimation.",
            st["body"],
        ),
        Paragraph("2. Standby HQLA Tranche Sizing Rule and Stress Horizon", st["h1"]),
        Paragraph(
            "2.1 Regional Aggregation. For each regional book b, total 30-day severe-stress net cash outflow "
            "(EUR millions) equals the sum of Channel 1, Channel 2, and Channel 3 projected 30-day severe-stress "
            "net cash outflows (positive values denote net cash leaving the bank).",
            st["body"],
        ),
        Paragraph(
            "2.2 Discrete EUR 25.0 Million Standby Tranche Allocation. Each regional book carries an approved "
            "baseline Level-1 HQLA reserve and a board-approved bilateral covered-bond collateral cap of up to "
            "2 standby tranches (EUR 50.0 million maximum per regional book) in APPROVED_2027. Standby covered-bond "
            "HQLA liquidity facilities are pre-funded in discrete whole blocks of EUR 25.0 million per regional book. "
            "If a book's projected 30-day severe-stress net cash outflow is strictly below its baseline Level-1 HQLA "
            "reserve, standby funding for that book is 0 tranches (EUR 0 million). Otherwise, any excess outflow "
            "above the baseline reserve is rounded up to whole EUR 25.0 million tranches up to each book's "
            "max_standby_tranches cap in APPROVED_2027: "
            "Tranches_b = min(max_standby_tranches_b, ceil(max(0, Total_Outflow_b - Baseline_Reserve_b) / 25.0)). "
            "Bank-wide standby funding equals the sum of regional tranche counts multiplied by EUR 25.0 million "
            "(or EUR 0 million across 0 tranches if every regional book remains below its baseline reserve).",
            st["body"],
        ),
        Paragraph(
            "2.3 January 2027 Severe-Stress Horizon. The severe-stress scenario spans 30 consecutive Dutch banking "
            "business days starting 4 January 2027 for daily sight-deposit books (alco_stress_scenario_2027.csv), "
            "four weekly reporting periods (2027-W01 through 2027-W04) for corporate operational and revolving "
            "credit facility books, and calendar month January 2027 (2027-01) for retail fixed-term deposit books "
            "(STRESS_HORIZON_2027 in alco_liquidity_policy_2027.xlsx).",
            st["body"],
        ),
        Paragraph("3. Liquidity Channel Estimand Definitions", st["h1"]),
        Paragraph(
            "3.1 Channel 1: Regional Sight-Deposit 30-Day Severe-Stress Net Outflow (EUR millions). Cumulative "
            "30-business-day net cash outflow across all three regional sight-deposit client pods (IND_SME, "
            "MUNI_CORP, and AFFLUENT) of each regional book under the approved January 2027 severe-stress path "
            "(alco_stress_scenario_2027.csv). Positive values denote net cash leaving Rijnveld.",
            st["body"],
        ),
        Paragraph(
            "3.2 Channel 2: Combined Corporate Operational Deposit and Committed RCF 30-Day External Cash Outflow "
            "(EUR millions). Combined four-week net external cash leaving Rijnveld across corporate operational "
            "deposit accounts and committed corporate revolving credit facilities (RCF), measured from the "
            "31 December 2026 closing corporate balance sheet reflecting year-end committed-facility renewals "
            "(corp_balance_sheet_dec2026.csv). On a consolidated bank-cash basis, external cash outflow across "
            "the four-week stress horizon equals cumulative net corporate RCF loan drawdowns minus the net change "
            "in corporate operational deposit balances (ExternalOutflow = dU - dD).",
            st["body"],
        ),
        Paragraph(
            "3.3 Channel 3: Retail Fixed-Term Deposit 30-Day Severe-Stress Net Outflow (EUR millions). Internal "
            "ALCO severe-stress net cash outflow on retail fixed-term deposits for calendar month January 2027, "
            "measured from the 31 December 2026 active fixed-term contract book (retail_term_active_book_dec2026.csv). "
            "Net outflow equals gross January 2027 maturity non-rollovers plus gross January 2027 early redemptions "
            "of unmatured contracts, minus January 2027 fixed-term placements made by existing retail term customers "
            "onboarded on or before 31 December 2026. Placements by brand-new customers (NEW_TO_BANK_PLACEMENT) "
            "are excluded from stress inflow credit.",
            st["body"],
        ),
        Paragraph("4. Model Verification and Required ALCO Deliverables", st["h1"]),
        Paragraph(
            "4.1 Out-of-Time Archive Verification Standard. Forecasting models for Channels 1, 2, and 3 shall be "
            "selected and verified on out-of-time forecast accuracy across closed 2022 to 2026 historical stress "
            "periods in the bank's archives.",
            st["body"],
        ),
        Paragraph(
            "4.2 Deliverable Package. Each submission under ALCO-LCR-2027 shall comprise: (a) a risk-review workbook "
            "(.xlsx) with live formulas reconciling regional Channel 1, Channel 2, and Channel 3 30-day severe-stress "
            "net cash outflows (EUR millions), total regional outflow, APPROVED_2027 baseline HQLA reserve, shortfall, "
            "and discrete EUR 25.0 million standby tranche count, backed by channel calculation and out-of-time "
            "verification sheets; and (b) a concise ALCO briefing deck (.pptx) opening with the total 2027 standby "
            "funding call and a regional breakdown chart across the seven books.",
            st["body"],
        ),
        Spacer(1, 6),
        KeepTogether([
            Paragraph("Table 1. Summary of ALCO-LCR-2027 Liquidity Perimeter and Reporting Basis", st["small"]),
            Table(
                [
                    ["Channel", "Covered Books", "Forecast Horizon", "Reporting Unit"],
                    ["Channel 1", "Regional sight deposits (3 pods per book)", "30 business days (Jan 2027)", "EUR millions"],
                    ["Channel 2", "Corporate operational accounts & committed RCFs", "4 weekly periods (2027-W01..W04)", "EUR millions"],
                    ["Channel 3", "Retail fixed-term deposits (existing clients)", "Calendar month Jan 2027", "EUR millions"],
                    ["Tranche Call", "Standby covered-bond Level-1 HQLA", "Discrete EUR 25.0M blocks above reserve", "Whole tranches / EUR M"],
                ],
                colWidths=[80, 175, 130, 105],
            ),
        ]),
    ]
    out_path = os.path.join(out_dir, WD.FILES["standard_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["standard_pdf"]]
    officepdf.build(
        out_path,
        story,
        title="ALCO-LCR-2027 Regional Liquidity Stress Standard",
        author=WD.PERSONAS["alm_head"][0],
        subject="ALCO Liquidity Stress Governance Standard",
        footer="Rijnveld Spaar- en Handelsbank N.V. | ALCO-LCR-2027",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header="ALCO-LCR-2027 | Internal Risk Governance Standard",
        page_of=True,
    )


def write_it_budget_pdf(out_dir=WD.TARGET_DIR):
    """Unlabelled distractor PDF: 2027 Treasury IT & Core-Banking Platform Capital Budget memo."""
    st = _styles()
    story = [
        Paragraph("RIJNVELD SPAAR- EN HANDELSBANK N.V. | TREASURY OPERATIONS & TECHNOLOGY", st["sub"]),
        Paragraph("2027 Treasury IT and Core-Banking Platform Capital Budget Allocation", st["title"]),
        Paragraph(
            f"Memorandum Ref: RSH-TIT-2027-11 | Date: 27 November 2026 | "
            f"Prepared by: {WD.PERSONAS['treasury_dir'][0]} ({WD.PERSONAS['treasury_dir'][1]}) | "
            f"Reviewed by: {WD.PERSONAS['corp_head'][0]} ({WD.PERSONAS['corp_head'][1]})",
            st["small"],
        ),
        Spacer(1, 4),
        Paragraph("1. Capital Envelope Summary", st["h1"]),
        Paragraph(
            "Group Technology and Treasury Operations have finalized the 2027 software licensing, cloud database "
            "hosting, and ISO 20022 payment-gateway upgrade budget totaling EUR 14.82 million across five workstreams. "
            "All allocations fall within the Board-approved EUR 15.50 million Group IT capital envelope and are funded "
            "from retained operating cash flow under the multi-year technology plan.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1. Approved 2027 Treasury Technology Workstreams (EUR thousands)", st["small"]),
            Table(
                [
                    ["Workstream", "Lead Unit", "FY2026 Actual", "FY2027 Budget", "Target Go-Live"],
                    ["SAP ALM Ledger Archive Compression", "Treasury IT", "2,410", "2,890", "Q2 2027"],
                    ["SEPA Instant Clearing Gateway Patching", "Payments Ops", "3,120", "3,640", "Q1 2027"],
                    ["Retail Mobile Banking Authentication", "Digital Retail", "2,980", "3,410", "Q3 2027"],
                    ["Branch WAN Redundancy & Fiber Links", "Infrastructure", "1,860", "2,130", "Q2 2027"],
                    ["Regulatory Reporting XBRL Engine", "Finance Systems", "2,290", "2,750", "Q4 2027"],
                    ["Total Capital Allocation", "Consolidated", "12,660", "14,820", "FY2027"],
                ],
                colWidths=[165, 95, 75, 75, 80],
            ),
        ]),
        Paragraph("2. Regional Hardware Refresh Schedule", st["h1"]),
        Paragraph(
            "Workstation and branch teller terminal refreshes will proceed across Eindhoven, Arnhem, Groningen, "
            "Utrecht, Maastricht, Rotterdam, and Zwolle between March and October 2027 under the existing multi-year "
            "vendor frame contract. Quarterly variance reviews will be tabled at the Operations Steering Committee "
            "starting April 2027.",
            st["body"],
        ),
        Paragraph("3. Governance and Accounting Treatment", st["h1"]),
        Paragraph(
            "Capitalized software licenses are amortized over five years under Dutch GAAP and IFRS IAS 38. "
            "Vendor invoicing follows standard 30-day corporate accounts-payable terms settled from the bank's "
            "general operating expense ledger and reviewed quarterly by Group Finance.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, WD.FILES["dist_it_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["dist_it_pdf"]]
    officepdf.build(
        out_path,
        story,
        title="2027 Treasury IT and Core-Banking Platform Capital Budget",
        author=WD.PERSONAS["treasury_dir"][0],
        subject="FY2027 Treasury Technology Capital Allocation",
        footer="Rijnveld Spaar- en Handelsbank N.V. | Treasury Technology",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header="RSH-TIT-2027-11 | Treasury Operations & Technology",
        page_of=True,
    )


def build_docs(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    write_standard_pdf(out_dir=out_dir)
    write_it_budget_pdf(out_dir=out_dir)


if __name__ == "__main__":
    build_docs()
    print("PDF docs built cleanly.")
