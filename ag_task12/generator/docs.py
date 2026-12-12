#!/usr/bin/env python3
"""ag_task12/generator/docs.py: Generate the two document artifacts under ag_task12/target/ (Architecture v7):
  1. Laurentian_FY28_Buyout_Term_Sheet.pdf (via officepdf.build: Word -> LibreOffice Writer PDF)
  2. ic_sourcing_thread_may2027.txt (internal Investment Committee planning thread)
Strictly pins WHAT definitions only; zero method hints, zero column lists, zero em dashes.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#1E3A5F")
    slate = colors.HexColor("#475569")
    return {
        "kicker": ParagraphStyle("K", fontName="Helvetica-Bold", fontSize=8.5, textColor=slate, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=13.5, textColor=navy, spaceBefore=0, spaceAfter=4),
        "meta": ParagraphStyle("M", fontName="Helvetica", fontSize=8.2, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, textColor=navy, spaceBefore=9, spaceAfter=3),
        "body": ParagraphStyle("B", fontName="Helvetica", fontSize=9.1, textColor=colors.black, spaceBefore=0, spaceAfter=4.5),
        "cell": ParagraphStyle("C", fontName="Helvetica", fontSize=7.7, textColor=colors.black, spaceBefore=0, spaceAfter=0),
        "cell_b": ParagraphStyle("CB", fontName="Helvetica-Bold", fontSize=7.7, textColor=navy, spaceBefore=0, spaceAfter=0),
    }


def write_term_sheet_pdf(out_dir=WD.TARGET_DIR):
    """Build Laurentian_FY28_Buyout_Term_Sheet.pdf via LibreOffice Writer export (officepdf.build)."""
    st = _styles()
    vp_risk = WD.PERSONAS["vp_risk"]
    ceo = WD.PERSONAS["ceo"]
    vp_src = WD.PERSONAS["vp_sourcing"]

    # Commercial terms table (alphabetical by structure name, zero rankings or projections)
    t_rows = [
        [
            Paragraph("<b>Portfolio Structure</b>", st["cell_b"]),
            Paragraph("<b>Code</b>", st["cell_b"]),
            Paragraph("<b>Annual Fee</b>", st["cell_b"]),
            Paragraph("<b>FY28 EAD (CAD M)</b>", st["cell_b"]),
            Paragraph("<b>Seller Agent</b>", st["cell_b"]),
            Paragraph("<b>Fixed Amort. (CAD M)</b>", st["cell_b"]),
            Paragraph("<b>Insured Exp. / Tranche / Ded.</b>", st["cell_b"]),
        ]
    ]
    for s in sorted(core.SECTORS, key=lambda k: WD.SECTOR_LABELS[k]):
        cfg2 = core.S2_FY28_BUYOUTS[s]
        p3 = core.S3_TRUE[s]
        t_rows.append(
            [
                Paragraph(WD.SECTOR_LABELS[s], st["cell"]),
                Paragraph(s, st["cell"]),
                Paragraph(f"{core.S1_TRUE[s]['fee_rate'] * 100:.1f}%", st["cell"]),
                Paragraph(f"{cfg2['funded_ead_cad_m']:.1f}", st["cell"]),
                Paragraph(cfg2["seller_agent"], st["cell"]),
                Paragraph(f"{core.FIXED_ACQ_AMORT[s]:.2f}", st["cell"]),
                Paragraph(f"CAD {p3['E_annual']:.1f}M / {int(p3['m_fy28'])} obligors / {p3['D'] * 100:.2f}%", st["cell"]),
            ]
        )
    terms_table = Table(t_rows, colWidths=[100, 62, 42, 48, 82, 52, 107])

    story = [
        Paragraph("LAURENTIAN COMMERCIAL FACTORING INC.  |  MONTREAL & TORONTO", st["kicker"]),
        Paragraph("Investment Committee Mandate and FY2027/28 Portfolio Buyout Term Sheet", st["title"]),
        Paragraph(
            f"Document Ref: LCF-IC-2027-05  |  Date: 14 May 2027  |  Prepared by: {vp_risk[0]} ({vp_risk[1]})  |  "
            f"Sponsor: {vp_src[0]} ({vp_src[1]})  |  Mandate Sign-Off: {ceo[0]} ({ceo[1]})",
            st["meta"],
        ),
        Paragraph("1. Mandate Scope, Operating Window, and Archive Cutoff", st["h1"]),
        Paragraph(
            "1.1 Operating Window and Candidate Buyout Structures. Laurentian Commercial Factoring Inc. is evaluating "
            "three commercial trade-receivables portfolio buyout structures for the FY2027/28 operating year spanning "
            "1 July 2027 to 30 June 2028 (four fiscal quarters, Q1 through Q4 FY2027/28). The three candidate structures, "
            "listed alphabetically, are Core Invoice Discounting (CORE_DISC), Cross-Border Export Factoring (XBDR_EXPT), "
            "and Industrial Supply-Chain Confirming (INDL_CONF). Each candidate is evaluated alongside a Pass option "
            "representing capital retention with no buyout acquisition.",
            st["body"],
        ),
        Paragraph(
            "1.2 Archive Cutoff and Valuation Scope. All historical operational ledgers close as of 30 April 2027 "
            "(covering May 2021 through April 2027 for daily revolving facility and documentary LC ledgers, Q2 2021 "
            "through Q1 2027 across 24 closed quarters for syndicated co-lending quote archives, and Q1 2021 through "
            "Q1 2027 for settled quarterly credit-loss books). This mandate package is issued on 14 May 2027 and governs "
            "the commercial factoring portfolio buyout valuation defined in Sections 2 through 5 below.",
            st["body"],
        ),
        Paragraph(
            "1.3 Reporting Currency and Unit Conventions. All valuation outputs are stated in Canadian dollar millions "
            "(CAD M). Each unique operational event, quote, or balance record is counted once; amounts reported in CAD "
            "thousands convert by dividing by 1,000, and credit spreads quoted in basis points (bps) convert to annual "
            "percentage points by dividing by 100 (or decimal rates by dividing by 10,000).",
            st["body"],
        ),
        Paragraph("2. Decision Rule, Economic Contribution Identity, and Tie-Break", st["h1"]),
        Paragraph(
            "2.1 Single-Structure Hurdle Rule. Laurentian's cooperative capital allocation policy authorizes acquiring "
            "at most one buyout structure for FY2027/28. The Investment Committee will acquire the single buyout structure "
            "delivering the highest projected FY2027/28 Net Economic Contribution strictly above Laurentian's CAD 5.00M "
            "minimum hurdle. If no candidate clears CAD 5.00M, Laurentian selects Pass.",
            st["body"],
        ),
        Paragraph(
            "2.2 Net Economic Contribution Identity. For each buyout structure, projected FY2027/28 Net Economic "
            "Contribution (CAD M) equals Deployable Factoring Fee Revenue minus Funded Carrying Charge minus Expected "
            "Retained First-Loss Tranche ECL minus Fixed Annual Acquisition Amortization. Contracted commercial terms "
            "and fixed acquisition amortizations (covering legal closing, onboarding, and systems integration amortized "
            "to FY2027/28) are fixed in Table 1 below and in the FY2027/28 pro forma commercial summary workbook.",
            st["body"],
        ),
        KeepTogether(
            [
                Paragraph("<b>Table 1. FY2027/28 Contracted Buyout Commercial Terms and Fixed Acquisition Costs</b>", st["body"]),
                terms_table,
            ]
        ),
        Paragraph(
            "2.3 Precision Standard, Rounding, and Tie-Break. Every valuation estimate is expected to be as tight as "
            "Laurentian's historical operational records can honestly support. All component projections carry full "
            "floating-point precision through combination, with rounding applied solely for presentation. In the event "
            "of an exact tie between two structures above the CAD 5.00M hurdle, selection favours the structure with the "
            "lower expected retained first-loss credit-insurance loss.",
            st["body"],
        ),
        Paragraph("3. Deployable Factoring Fee Revenue Terms", st["h1"]),
        Paragraph(
            "3.1 Active Trade-Finance Commitments. Revolving factoring facilities operate alongside off-balance-sheet "
            "documentary import letters of credit recorded in the trade-finance commitment schedule. Active documentary "
            "commitments on any historical business day comprise all contracts carrying ISSUED or SETTLED status whose "
            "effective term spans that business day (issue date on or before the business day and expiry date on or "
            "after the business day). Draft records marked CANCELLED_PRE_ISSUE represent voided pre-issuance entries "
            "and fall outside active commitments.",
            st["body"],
        ),
        Paragraph(
            "3.2 Standby-LC Reserve Policy and FY2027/28 Monthly Deployable Fee Calculation. Laurentian's revolving "
            "warehouse credit lines apply lender-enforced standby-LC reserve blocks governed by each portfolio's "
            "empirical credit-line drawdown capacity under concurrent import letters of credit rather than uniform "
            "1-to-1 face subtraction. For each buyout structure and each of the 12 fiscal months of FY2027/28 "
            "(July 2027 through June 2028), monthly deployable factoring volume equals the lesser of scheduled pipeline "
            "demand and that effective usable revolving capacity under the monthly planned credit limit and scheduled "
            "import letter-of-credit balance. Annual FY2027/28 deployable factoring fee revenue equals the sum across "
            "all 12 fiscal months of one-twelfth of the contracted annualized fee rate (16.8% for CORE_DISC, 18.4% for "
            "XBDR_EXPT, and 17.8% for INDL_CONF) multiplied by monthly deployable volume.",
            st["body"],
        ),
        Paragraph("4. Funded Carrying Charge and Cooperative Treasury Funding Basis", st["h1"]),
        Paragraph(
            "4.1 Syndicate Pricing Scales and Active Co-Lending Quote Scope. Each candidate buyout portfolio's seller "
            "facility roster quotes borrowing-base collateral spreads under that seller's regional syndicate agent's "
            "own internal pricing scale (SYN_QC_NORD for CORE_DISC, SYN_ATL_EX for XBDR_EXPT, and SYN_WEST_IND for "
            "INDL_CONF), whereas Laurentian funds acquired trade receivables under its Master Cooperative Treasury "
            "Standard (LAURENTIAN_REF). Active historical pricing records across the 24-quarter syndicated co-lending "
            "archive (Q2 2021 through Q1 2027) comprise records carrying FINAL status; preliminary committee drafts "
            "carrying VOID_SUPERSEDED status represent superseded negotiation versions and fall outside active pricing "
            "records.",
            st["body"],
        ),
        Paragraph(
            "4.2 FY2027/28 Funded Carrying Charge Calculation. For each buyout structure, the FY2027/28 funded "
            "carrying charge (CAD M) equals its contracted FY2027/28 funded receivables balance (CAD 135.0M for "
            "CORE_DISC, CAD 225.0M for XBDR_EXPT, and CAD 315.0M for INDL_CONF) multiplied by its all-in annual "
            "funding rate. The all-in annual funding rate equals Laurentian's locked FY2027/28 CORRA funding benchmark "
            "of 3.80% plus the buyout roster's exposure-weighted borrowing-base spread restated onto Laurentian's "
            "Master Cooperative Treasury Standard (LAURENTIAN_REF).",
            st["body"],
        ),
        Paragraph("5. Stop-Loss Credit-Insurance Treaty and Retained ECL Terms", st["h1"]),
        Paragraph(
            "5.1 Historical Obligor Loss Scope. Quarterly credit-loss experience is governed by settled historical "
            "obligor-quarter records carrying SETTLED status across Q1 2021 through Q1 2027. Reversal entries carrying "
            "VOID_REVERSED status represent cancelled accounting adjustments and fall outside settled loss experience.",
            st["body"],
        ),
        Paragraph(
            "5.2 Quarterly Stop-Loss Attachment and Retained Tranche Loss. Each buyout structure carries CAD 475.0M of "
            "annual insured trade-receivables exposure covered by an aggregate quarterly stop-loss credit-insurance "
            "treaty. Stop-loss protection attaches per quarterly obligor-pool tranche at a deductible rate of 5.90% of "
            "tranche exposure, evaluated on contractual FY2027/28 quarterly tranche block sizes of 120 obligors for "
            "CORE_DISC, 180 obligors for XBDR_EXPT, and 160 obligors for INDL_CONF. On each quarterly tranche block, "
            "Laurentian retains the realized tranche loss rate up to the 5.90% deductible and cedes quarterly tranche "
            "losses in excess of 5.90% to the treaty insurer. Annual FY2027/28 expected retained first-loss ECL (CAD M) "
            "equals CAD 475.0M multiplied by the expected retained quarterly tranche loss rate.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            f"Issued under authority of the Investment Committee, {WD.ORG_NAME}, 14 May 2027. "
            "Distribution: Executive Committee, Portfolio Sourcing, Treasury, and Credit Risk Governance.",
            st["meta"],
        ),
    ]

    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["term_sheet_pdf"]]
    out_path = os.path.join(out_dir, WD.FILES["term_sheet_pdf"])
    officepdf.build(
        out_path,
        story=story,
        title="Laurentian FY2027/28 Portfolio Buyout Term Sheet and Investment Committee Mandate",
        author=vp_risk[0],
        subject="FY2027/28 Commercial Trade-Receivables Portfolio Buyout Mandate",
        footer="Laurentian Commercial Factoring Inc.  |  LCF-IC-2027-05  |  14 May 2027",
        created=c_dt,
        modified=m_dt,
        header="Laurentian Commercial Factoring Inc.  |  Investment Committee Term Sheet",
        page_of=True,
    )
    return out_path


def write_ic_thread_txt(out_dir=WD.TARGET_DIR):
    """Write ic_sourcing_thread_may2027.txt: brief 3-email pre-vote coordination thread among
    Justin French, John Zavala, and Megan Hamilton (11-13 May 2027). Zero file inventories,
    zero distractor mentions, zero Layer-1 mess hints, zero rankings, zero em dashes.
    """
    ceo = WD.PERSONAS["ceo"]
    src = WD.PERSONAS["vp_sourcing"]
    rsk = WD.PERSONAS["vp_risk"]
    trs = WD.PERSONAS["treasury_dir"]
    ops = WD.PERSONAS["credit_ops"]

    body = f"""Subject: FY2027/28 Portfolio Buyout Vote Logistics and Term Sheet Sign-Off
Thread-ID: LCF-2027-05-IC-018

------------------------------------------------------------------------
From: {src[0]} <{src[2]}>
To: {ceo[0]} <{ceo[2]}>; {rsk[0]} <{rsk[2]}>; {trs[0]} <{trs[2]}>; {ops[0]} <{ops[2]}>
Date: Tue, 11 May 2027 09:14:00 -0400
Subject: FY2027/28 Portfolio Buyout Vote Logistics and Term Sheet Sign-Off

Team,

Counterparty sellers have signed off on the final FY2027/28 commercial terms
(1 July 2027 to 30 June 2028) ahead of our 14 May 2027 Investment Committee
vote. All three buyout structures (Core Invoice Discounting, Cross-Border
Export Factoring, and Industrial Supply-Chain Confirming) remain open going
into the vote alongside our CAD 5.00M cooperative hurdle, with Pass if none
of the three clears the bar.

Please confirm once the 30 April 2027 close extracts and commercial schedules
are ready for {rsk[0]} and {ceo[0]} to release the final Term Sheet package.

Best regards,
{src[0]}
{src[1]}
Laurentian Commercial Factoring Inc.

------------------------------------------------------------------------
From: {ops[0]} <{ops[2]}>
To: {src[0]} <{src[2]}>; {ceo[0]} <{ceo[2]}>; {rsk[0]} <{rsk[2]}>; {trs[0]} <{trs[2]}>
Date: Wed, 12 May 2027 10:18:00 -0400
Subject: Re: FY2027/28 Portfolio Buyout Vote Logistics and Term Sheet Sign-Off

Justin,

Credit Operations completed the 30 April 2027 operational close extracts across
Montreal and Toronto books (May 2021 through April 2027 for daily facility
books, and Q1 2027 close for quarterly co-lending and credit settlement books)
and posted them to the committee folder for the 14 May vote.

Regards,
{ops[0]}
{ops[1]}

------------------------------------------------------------------------
From: {trs[0]} <{trs[2]}>
To: {ops[0]} <{ops[2]}>; {src[0]} <{src[2]}>; {ceo[0]} <{ceo[2]}>; {rsk[0]} <{rsk[2]}>
Date: Thu, 13 May 2027 14:35:00 -0400
Subject: Re: FY2027/28 Portfolio Buyout Vote Logistics and Term Sheet Sign-Off

Thanks John. Treasury finalized the FY2027/28 commercial summary schedule and
confirmed our locked 3.80% FY2027/28 base funding benchmark and cooperative
treasury funding terms are fixed directly in the Term Sheet schedule rather
than floating off external macro money-market rates.

{rsk[0]} and {ceo[0]} have cleared the Term Sheet for release tomorrow ahead of
the 14 May Investment Committee vote, with all three buyout structures open for
decision.

Best,
{trs[0]}
{trs[1]}
"""
    out_path = os.path.join(out_dir, WD.FILES["ic_thread_txt"])
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    return out_path


def build_docs(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    p1 = write_term_sheet_pdf(out_dir)
    p2 = write_ic_thread_txt(out_dir)
    return {"pdf": p1, "txt": p2}


if __name__ == "__main__":
    print("Docs built:", build_docs())
