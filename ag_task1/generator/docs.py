#!/usr/bin/env python3
"""docs.py: Emit the 5 governing operational documents & PDF distractor for ag_task1 v7.5.

All 3 PDFs are rendered cleanly via LibreOffice Writer (officepdf.build), and the DOCX is
normalized via postprocess.normalize_docx. Distinct Australian personas and distinct pre-as-of
timestamps (Dec 2026) are stamped on every file. Strictly WHAT contractual terms and statutory
definitions: zero method hints, zero graded figures, zero em/en dashes, zero model contests.
"""
import datetime as dt
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import officepdf  # noqa: E402
import postprocess  # noqa: E402

SYD_TZ = dt.timezone(dt.timedelta(hours=11))  # AEDT in December (UTC+11)


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    dark = colors.HexColor("#1A202C")
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.0, textColor=slate, spaceAfter=2),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.0, textColor=navy, spaceAfter=4),
        "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=9.0, textColor=slate, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, textColor=navy, spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.0, textColor=dark, spaceAfter=5),
        "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=8.8, textColor=dark, spaceAfter=3),
        "tbl_h": ParagraphStyle("tbl_h", fontName="Helvetica-Bold", fontSize=8.2, textColor=navy),
        "tbl_c": ParagraphStyle("tbl_c", fontName="Helvetica", fontSize=8.2, textColor=dark),
    }


def _tbl(data, col_widths, st):
    rows = []
    for r_i, row in enumerate(data):
        p_st = st["tbl_h"] if r_i == 0 else st["tbl_c"]
        rows.append([Paragraph(str(cell), p_st) for cell in row])
    return Table(rows, colWidths=col_widths)


def _write_ima_fee_addendum_pdf(path):
    """1. ima_fee_addendum_2026.pdf (1-page IMA Fee & Mandate Addendum via officepdf.build)."""
    st = _styles()
    st["h2"] = ParagraphStyle("h2_ima", fontName="Helvetica-Bold", fontSize=10.0, textColor=colors.HexColor("#1B365D"), spaceBefore=6, spaceAfter=3)
    st["body"] = ParagraphStyle("body_ima", fontName="Helvetica", fontSize=8.6, leading=11.0, textColor=colors.HexColor("#1A202C"), spaceAfter=4)
    st["sub"] = ParagraphStyle("sub_ima", fontName="Helvetica", fontSize=8.4, textColor=colors.HexColor("#4A5568"), spaceAfter=5)
    st["tbl_h"] = ParagraphStyle("tbl_h_ima", fontName="Helvetica-Bold", fontSize=7.9, textColor=colors.HexColor("#1B365D"))
    st["tbl_c"] = ParagraphStyle("tbl_c_ima", fontName="Helvetica", fontSize=7.9, textColor=colors.HexColor("#1A202C"))
    story = [
        Paragraph("BENNELONG SYSTEMATIC EQUITIES PTY LTD | ABN 48 612 904 317 | AFSL 498211", st["kicker"]),
        Paragraph("Investment Management Agreement: FY2027 Fee and Mandate Addendum", st["title"]),
        Paragraph("Document Ref: BSE-IMA-2026-04 | Effective Date: 1 January 2027 | Issued: 14 December 2026 | Sydney, NSW", st["sub"]),
        Paragraph("1. Mandate Scope and Historical Evaluation Track Record", st["h2"]),
        Paragraph(
            "This Addendum governs the Bennelong ASX Market-Neutral Fund (the Fund), a single-fund Australian "
            "institutional equity mandate domiciled in Sydney with a contractual Base Capital of AUD 250.0 million. "
            "Mandate reporting is prepared strictly in Australian dollars (AUD) as of 31 December 2026.",
            st["body"],
        ),
        Paragraph(
            "For FY2027 performance-fee budgeting and investor reporting across calendar quarters Q1_2027 through Q4_2027, "
            "the Fund's baseline 1.0x capital-trading alpha, average deployed equity capital, and FY2027 target-portfolio "
            "active return volatility are anchored to the full five-year 2022-2026 historical track record closing "
            "31 December 2026 (20 calendar quarters, 60 monthly Fund Admin NAV statements, and regular ASX trading "
            "sessions from 4 January 2022 through 30 December 2026). Quarterly return projections adopt 63 regular "
            "ASX trading sessions per quarter.",
            st["body"],
        ),
        Paragraph("2. Contractual Fee Schedule, Hurdle, and Historical Crystallization Terms", st["h2"]),
        KeepTogether([
            Paragraph("Table 1: Binding Mandate Parameters (AUD Basis, Effective 1 January 2027)", st["body"]),
            _tbl([
                ["Parameter", "Contractual Specification", "Application"],
                ["Contractual Base Capital", "AUD 250.0 million", "Fixed management fee base"],
                ["Annualized Volatility Target", "8.00% p.a. (400.0 bps/quarter)", "FY2027 quarterly vol-target scaling numerator"],
                ["Maximum Gross Exposure Multiple", "1.25x deployed equity capital", "Hard upper cap on quarterly vol-target scaling"],
                ["Fixed Management Fee", "1.50% p.a. (37.5 bps/quarter)", "37.5 bps/63 sessions on Base Capital (AUD 14,880.95/session) from 5 Jan 2022"],
                ["Performance-Fee Hurdle", "+195.0 bps/quarter (inclusive)", "Quarterly net excess return threshold (>= +195.0)"],
                ["Historical Performance Fee", "20.0% above +195.0 bps/quarter", "Crystallized Mar/Jun/Sep/Dec vs quarter opening NAV"],
                ["Quarterly Session Convention", "63 regular ASX sessions/quarter", "Scaling basis for quarterly active volatility"],
            ], [145, 165, 180], st),
        ]),
        Paragraph(
            "During the 2022-2026 track record, daily fixed management fees (37.5 bps/quarter divided by 63 sessions "
            "on AUD 250.0 million Base Capital, accrued at AUD 14,880.95 per regular ASX session) and prime-broker "
            "daily financing accruals commence on the first trading session following initial portfolio inception at "
            "the close of 4 January 2022 (commencing 5 January 2022). Historical performance fees crystallized at "
            "quarter-end months (March, June, September, and December) equal 20.0% of cumulative quarterly "
            "pre-performance-fee comprehensive P&L in excess of 1.95% (+195.0 bps) of the quarter's opening NAV (floored "
            "at zero).",
            st["body"],
        ),
        Paragraph("3. FY2027 Target Equity Portfolios and Volatility-Targeted Return Basis", st["h2"]),
        Paragraph(
            "Pursuant to the Investment Committee resolution of 11 December 2026, effective 1 January 2027 the Fund "
            "transitions from its 2022-2026 sector-neutral positioning to the ratified FY2027 quarterly target equity "
            "portfolios (Schedule A: 374 dollar-neutral, beta-neutral stock-quarter target weights across seasoned ASX "
            "300 constituents covering Q1_2027 through Q4_2027, scaled to 1.0x gross equity capital where the sum of "
            "absolute active weights equals 2.00).",
            st["body"],
        ),
        Paragraph(
            "For each FY2027 calendar quarter (Q1_2027, Q2_2027, Q3_2027, and Q4_2027), the Fund's projected quarterly "
            "volatility-targeted net excess return (in basis points per quarter) equals the quarterly volatility-target "
            "exposure multiple applied to combined 1.0x gross quarterly return, less the 37.5 bps/quarter contractual "
            "fixed management fee:",
            st["body"],
        ),
        Paragraph(
            "<b>Projected Quarterly Net Excess Return = Exposure Multiple x (Quarterly 1.0x Capital-Trading Alpha + "
            "Quarterly 1.0x Net Dividend and Franking Carry) - 37.5 bps</b>",
            st["body"],
        ),
        Paragraph(
            "where: (i) the quarterly Exposure Multiple is the lesser of 1.25 and 400.0 bps divided by that quarter's "
            "projected 1.0x active return volatility; (ii) Quarterly 1.0x Capital-Trading Alpha is the Fund's reconciled "
            "five-year (2022-2026) historical 1.0x quarterly AUD capital-trading alpha in basis points per quarter "
            "(excluding dividends, franking credits, prime-broker financing, and management or performance fees); "
            "(iii) Quarterly 1.0x Net Dividend and Franking Carry equals the Fund's five-year (2022-2026) seasonal "
            "average contractual net dividend and franking carry for that calendar quarter (in AUD millions, comprising "
            "long cash dividends plus statutory eligible franking credits less short cash dividend obligations and "
            "domiciled manufactured franking debits) divided by the Fund's five-year mean daily deployed 1.0x equity "
            "capital (sum of absolute AUD equity market values divided by 2, in AUD millions) and multiplied by 10,000; "
            "and (iv) each quarter's projected 1.0x active return volatility is the full five-year (2022-2026) "
            "equal-weighted historical 63-session quarterly 1.0x active return volatility (in bps/quarter) of the "
            "ratified FY2027 target equity portfolio for that quarter.",
            st["body"],
        ),
        Paragraph(
            "A quarter clears the contractual performance-fee hurdle if and only if its projected quarterly net excess "
            "return is at least +195.0 bps/quarter (inclusive). Projected full-year FY2027 net excess return is "
            "determined by geometrically compounding the four quarterly projected net excess returns over the calendar "
            "year.",
            st["body"],
        ),
        Spacer(1, 3),
        Paragraph(
            "Authorised for issue by: Michael Jones, Chief Investment Officer, Bennelong Systematic Equities Pty Ltd "
            "(Level 28, 1 Farrer Place, Sydney NSW 2000).",
            st["sub"],
        ),
    ]
    created = dt.datetime(2026, 12, 14, 9, 42, 0, tzinfo=SYD_TZ)
    modified = dt.datetime(2026, 12, 14, 15, 18, 0, tzinfo=SYD_TZ)
    officepdf.build(
        path,
        story,
        title="Bennelong ASX Market-Neutral Fund - FY2027 IMA Fee and Mandate Addendum",
        author="Michael Jones",
        subject="IMA Fee Schedule, Volatility Target, and FY2027 Mandate Terms",
        footer="Bennelong Systematic Equities Pty Ltd | BSE-IMA-2026-04 | Confidential",
        created=created,
        modified=modified,
        page_of=True,
    )
    return modified


def _write_prime_broker_pdf(path):
    """2. prime_broker_financing_agreement_2026.pdf (1-page PB schedule via officepdf.build)."""
    st = _styles()
    story = [
        Paragraph("MACQUARIE PRIME SERVICES AUSTRALIA | EQUITIES FINANCING & SECURITIES LENDING", st["kicker"]),
        Paragraph("Prime Brokerage Financing and Manufactured-Dividend Schedule", st["title"]),
        Paragraph("Schedule Ref: MQP-BSE-2026-09 | Client: Bennelong ASX Market-Neutral Fund | Issued: 16 December 2026", st["sub"]),
        Paragraph("1. Short-Proceeds Cash Rebate and Stock-Loan Fee Terms", st["h2"]),
        Paragraph(
            "Under the Australian Institutional Prime Brokerage Agreement between Macquarie Prime Services (Prime Broker) "
            "and Bennelong Systematic Equities Pty Ltd as investment manager for Bennelong ASX Market-Neutral Fund, "
            "daily financing accruals apply to prior-close AUD market value of short equity positions starting on the "
            "first trading session after portfolio inception (5 January 2022) on an ACT/252 session basis:",
            st["body"],
        ),
        KeepTogether([
            _tbl([
                ["Financing Item", "Contractual Rate / Formula", "Cash Settlement Basis"],
                ["Short-Proceeds Cash Rebate", "max(RBA Cash Rate - 150 bps, 0.00%) / 252", "Credited daily to Fund cash account"],
                ["General Collateral Stock-Loan Fee", "42.0 bps p.a. / 252 on prior-close short MV", "Debited daily from Fund cash account"],
                ["Short Cash Dividend Compensation", "100.0% of declared AUD cash dividend per share", "Debited on ex-date for cum-div shorts"],
                ["Manufactured Franking (AU Resident Super)", "30/70 gross-up on franked portion of cash div", "Debited in cash on ex-date"],
                ["Manufactured Franking (Offshore Exempt)", "0.0% franking compensation (cash dividend only)", "No franking debit levied"],
            ], [150, 185, 155], st),
        ]),
        Paragraph(
            "When the Reserve Bank of Australia (RBA) official cash rate is below 1.50% p.a., the short-proceeds cash "
            "rebate rate is floored at 0.00% p.a. (no negative rebate debit is charged to the Fund).",
            st["body"],
        ),
        Paragraph("2. Manufactured Franking Credit Billing by Underlying Stock Lender Domicile", st["h2"]),
        Paragraph(
            "Where the Fund holds an open short equity position at the close of the business day immediately prior to an "
            "ASX ex-dividend date (cum-dividend close), Macquarie Prime Services allocates the short borrow across one "
            "to three underlying institutional stock lenders on the ex-dividend borrow allocation schedule. For all "
            "borrowed shares, the Fund pays a manufactured cash dividend equal to 100.0% of the declared AUD cash "
            "dividend per share on ex-date.",
            st["body"],
        ),
        Paragraph(
            "In addition, for shares borrowed from Australian resident superannuation fund lenders (classified as "
            "AU_RESIDENT_SUPER), Australian prime-brokerage market convention requires full cash compensation for lost "
            "franking credits at the statutory 30.0% Australian corporate tax rate: the manufactured franking debit equals "
            "the ex-dividend borrowed share quantity times the declared AUD cash dividend per share times the franking "
            "percentage times 30/70, debited directly from Fund cash on ex-date and reflected inside audited monthly "
            "NAV comprehensive P&L. Shares borrowed from tax-exempt offshore institutional lenders (classified as "
            "OFFSHORE_EXEMPT) incur zero manufactured franking credit charges.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            "Confirmed by: Laura Bates, Head of Australian Equity Finance, Macquarie Prime Services (50 Martin Place, "
            "Sydney NSW 2000).",
            st["sub"],
        ),
    ]
    created = dt.datetime(2026, 12, 16, 10, 15, 0, tzinfo=SYD_TZ)
    modified = dt.datetime(2026, 12, 16, 16, 40, 0, tzinfo=SYD_TZ)
    officepdf.build(
        path,
        story,
        title="Macquarie Prime Services - Financing and Manufactured-Dividend Schedule",
        author="Laura Bates",
        subject="Stock-Loan Fee, Short-Proceeds Rebate, and Manufactured Franking Terms",
        footer="Macquarie Prime Services Australia | MQP-BSE-2026-09 | Client Copy",
        created=created,
        modified=modified,
        page_of=True,
    )
    return modified


def _write_apra_distractor_pdf(path):
    """3. apra_superannuation_benchmark_notice_2026.pdf (1-page unlabelled APRA distractor via officepdf.build)."""
    st = _styles()
    story = [
        Paragraph("AUSTRALIAN PRUDENTIAL REGULATION AUTHORITY | SUPERANNUATION DATA & ANALYTICS", st["kicker"]),
        Paragraph("Quarterly MySuper Performance Test Benchmark Parameters - Q3 2026 Update", st["title"]),
        Paragraph("Information Paper Ref: APRA-YFYS-2026-Q3 | Release Date: 10 December 2026 | Sydney, NSW", st["sub"]),
        Paragraph("1. Annual Performance Test Reference Indices", st["h2"]),
        Paragraph(
            "Pursuant to the Superannuation Industry (Supervision) Regulations 1994, APRA publishes quarterly updates to "
            "the Strategic Asset Allocation (SAA) reference indices applied in the Your Future, Your Super (YFYS) "
            "MySuper and Trustee-Directed Product (TDP) annual performance assessment. This notice summarizes the "
            "completed September 2026 quarter (Q3 2026) benchmark index returns and administration fee medians across "
            "APRA-regulated registrable superannuation entities (RSEs).",
            st["body"],
        ),
        KeepTogether([
            _tbl([
                ["Asset Class", "YFYS Reference Benchmark Index", "Q3 2026 Return", "5-Yr Ann. Return", "Med. Fee (bps)"],
                ["Australian Equities", "S&P/ASX 300 Total Return Index", "+3.42%", "+8.94%", "24 bps"],
                ["International Equities (Unhedged)", "MSCI ACWI ex-AU Net AUD", "+4.18%", "+11.26%", "31 bps"],
                ["Australian Fixed Interest", "Bloomberg AusBond Composite 0+ Yr", "+1.12%", "+1.85%", "19 bps"],
                ["Cash", "Bloomberg AusBond Bank Bill Index", "+1.04%", "+2.89%", "12 bps"],
                ["Australian Listed Property", "S&P/ASX 300 A-REIT TR Index", "+2.65%", "+6.72%", "28 bps"],
            ], [125, 165, 65, 70, 65], st),
        ]),
        Paragraph("2. Representative Administration Fees and RSE Reporting Calendar", st["h2"]),
        Paragraph(
            "For the 2026 assessment cycle, the asset-weighted median representative administration fee across 58 MySuper "
            "products stood at 0.27% p.a. on a representative AUD 50,000 member balance. RSE licensees must lodge "
            "Reporting Standard SRS 550.0 asset allocation tables within 28 calendar days of quarter-end via APRA "
            "Connect. Updated MySuper performance test determinations for the 2026-27 assessment cycle will be released "
            "following receipt of June 2027 quarterly trustee returns.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            "Enquiries: Christopher Hendricks, Superannuation Statistics Division, APRA (1 Martin Place, Sydney NSW 2000).",
            st["sub"],
        ),
    ]
    created = dt.datetime(2026, 12, 10, 11, 5, 0, tzinfo=SYD_TZ)
    modified = dt.datetime(2026, 12, 10, 14, 22, 0, tzinfo=SYD_TZ)
    officepdf.build(
        path,
        story,
        title="APRA Quarterly MySuper Performance Test Benchmark Parameters - Q3 2026",
        author="Christopher Hendricks",
        subject="YFYS Reference Benchmark Indices and Median RSE Administration Fees",
        footer="Australian Prudential Regulation Authority | APRA-YFYS-2026-Q3",
        created=created,
        modified=modified,
        page_of=True,
    )
    return modified


def _style_docx_table(tab, col_widths_mm):
    tab.autofit = False
    tblpr = tab._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblpr.append(lay)
    for j, gc in enumerate(tab._tbl.tblGrid.findall(qn("w:gridCol"))):
        if j < len(col_widths_mm):
            gc.set(qn("w:w"), str(int(round(col_widths_mm[j] / 25.4 * 1440))))
    for row_idx, row in enumerate(tab.rows):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        for j, cell in enumerate(row.cells):
            cell.width = Mm(col_widths_mm[j])
            tcpr = cell._tc.get_or_add_tcPr()
            if row_idx == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:fill"), "EBF0F5")
                tcpr.append(shd)
            bdr = OxmlElement("w:tcBorders")
            bot = OxmlElement("w:bottom")
            bot.set(qn("w:val"), "single")
            bot.set(qn("w:sz"), "6" if row_idx == 0 else "4")
            bot.set(qn("w:color"), "1B365D" if row_idx == 0 else "CBD5E0")
            bdr.append(bot)
            tcpr.append(bdr)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                if row_idx < len(tab.rows) - 1:
                    p.paragraph_format.keep_with_next = True
                for r in p.runs:
                    r.font.name = "Calibri"
                    r.font.size = Pt(8.5)
                    r.font.bold = (row_idx == 0)
                    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) if row_idx == 0 else RGBColor(0x1A, 0x20, 0x2C)


def _write_fund_admin_docx(path):
    """4. fund_admin_accounting_operations_memo_2026.docx (2-page DOCX via python-docx + postprocess.normalize_docx)."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(20)
    sec.top_margin = sec.bottom_margin = Mm(18)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(9.5)

    def add_p(text, size=9.5, bold=False, color=RGBColor(0x1A, 0x20, 0x2C), before=0, after=5):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        return p

    navy = RGBColor(0x1B, 0x36, 0x5D)
    slate = RGBColor(0x4A, 0x55, 0x68)

    add_p("LINK FUND SOLUTIONS AUSTRALIA | INSTITUTIONAL FUND ACCOUNTING & TAX OPERATIONS", size=8.0, bold=True, color=slate, after=2)
    add_p("Accounting Valuation, Corporate Actions, and Franking Compliance Operations Memo", size=14.0, bold=True, color=navy, after=3)
    add_p("Memo Ref: LFS-OPS-2026-118 | Fund: Bennelong ASX Market-Neutral Fund | Date: 18 December 2026 | Prepared by: Jimmy Hopkins", size=8.8, color=slate, after=8)

    add_p("1. Purpose and Monthly Audited NAV Accounting Structure", size=11.0, bold=True, color=navy, before=4, after=4)
    add_p(
        "Link Fund Solutions Australia maintains the official audited books of record for Bennelong ASX Market-Neutral "
        "Fund. Each monthly audited NAV statement reports opening net asset value, aggregate monthly comprehensive "
        "profit and loss in AUD, quarterly institutional net unit subscriptions and redemptions, annual June 30 "
        "Australian Managed Investment Trust (MIT) cash distributions, and closing net asset value satisfying the "
        "exact balance-sheet identity: Closing NAV equals Opening NAV plus Monthly Comprehensive P&L plus Net "
        "Subscriptions/Redemptions less MIT Cash Distributions, reconciled to the cent."
    )
    add_p(
        "Monthly comprehensive P&L aggregates seven contractual cash and mark-to-market components across all regular "
        "ASX trading sessions in the month: (i) AUD equity capital-trading P&L net of brokerage and settled cash "
        "takeover proceeds, (ii) accrued ex-date net cash dividends on held equity positions, (iii) daily "
        "short-proceeds cash rebate interest, less (iv) daily general-collateral stock-loan borrow fees, (v) ex-date "
        "manufactured franking credit cash debits billed on Australian resident superannuation short borrows, (vi) "
        "daily fixed management fees, and (vii) quarterly 20.0% performance fees crystallized at March, June, "
        "September, and December month-ends. Long franking credits are tax-offset attributes distributed off-NAV to "
        "Australian unitholders on annual Attribution Managed Investment Trust Member Annual (AMMA) statements and "
        "are excluded from monthly Fund NAV."
    )

    add_p("2. Security Valuation, Dual-Listed ASX CDIs, Local Fills, Brokerage GST, and Corporate Actions", size=11.0, bold=True, color=navy, before=6, after=4)
    add_p(
        "Official daily closing prices and live institutional broker execution prices are captured from primary "
        "listing exchange feeds in the issuer's home currency (AUD, USD, GBP, or NZD) per underlying home share. For "
        "dual-listed foreign issuers traded on ASX as CHESS Depositary Interests (CDIs), the security master records "
        "each issuer's home currency and CDI conversion ratio (5, 10, or 20 CDIs per underlying home share). End-of-day "
        "AUD security valuation and AUD broker fill settlement prices are both converted identically by dividing the "
        "primary-exchange home price by the CDI conversion ratio and multiplying by the daily RBA 16:00 AEST exchange "
        "rate."
    )
    add_p(
        "Institutional equity brokerage is billed at 4.20 bps ex-GST plus 10.0% Australian Goods and Services Tax "
        "(GST). As an Australian financial-supply trust, the Fund claims a 75.0% Reduced Input Tax Credit (RITC) on "
        "brokerage GST, resulting in an effective net brokerage cost of 4.305 bps (4.20 * (1 + 0.10 * 0.25)) of AUD "
        "traded fill value."
    )
    add_p(
        "Corporate actions recorded in the CHESS corporate-actions log follow institutional accounting treatment: "
        "(a) compulsory cash takeover exits settle all held long or short shares on the effective settlement date at "
        "the cash offer price per share in AUD, with total cash proceeds recognized directly inside equity "
        "capital-trading P&L; (b) stock splits and reverse consolidations adjust share quantities on the effective "
        "date by the announced share ratio with no cash settlement."
    )
    add_p(
        "Daily deployed 1.0x equity capital is defined as half of total gross AUD equity market value at the close of "
        "each regular ASX session (sum of absolute end-of-day AUD equity market values divided by 2). Daily 1.0x "
        "capital-trading return equals daily AUD capital P&L divided by prior-close deployed 1.0x equity capital."
    )

    add_p("3. Dividend Accrual Timing and ATO 45-Day Holding-Period Compliance Convention", size=11.0, bold=True, color=navy, before=6, after=4)
    add_p(
        "Entitlement to declared ASX dividends attaches to cumulative share holdings held at the close of the regular "
        "ASX trading session immediately preceding the ex-dividend date (cum-dividend close). Cash dividends accrue "
        "into Fund NAV on the ex-dividend date, and gross franking credit per share equals the AUD cash dividend per "
        "share times the franking percentage times 30/70 at the 30.0% Australian corporate tax rate."
    )
    add_p(
        "To determine qualified long franking credits attributable to unitholders under Australian Income Tax "
        "Assessment Act 1997 (ITAA 1997) s.207-145 and former ITAA 1936 s.160APHO (the 45-day holding-period rule), "
        "Bennelong maintains a split-aware First-In, First-Out (FIFO) tax-lot compliance sub-ledger matching each "
        "cum-dividend long holding to its acquisition and disposal dates (with a blank disposal date where a lot "
        "remains open at the final ASX trading session of the reporting year, 30 December 2026). Qualification is "
        "assessed per individual FIFO lot tranche over the statutory primary qualification window from the "
        "acquisition date through the earlier of the disposal date (or 30 December 2026 if still open) and 45 "
        "calendar days after the ex-dividend date:"
    )

    tab = doc.add_table(rows=5, cols=2)
    t_rows = [
        ("Statutory / Operational Rule Element", "Compliance Treatment Applied to Long FIFO Lot Tranches"),
        ("Primary Qualification Window", "Calendar span from lot acquisition date through the earlier of disposal date (or 30 December 2026 if open) and ex-dividend date plus 45 calendar days"),
        ("Excluded Boundary Dates", "Exclude the acquisition date always; exclude the disposal date whenever closed on or before ex-dividend date plus 45 calendar days"),
        ("Materially Diminished Risk Windows", "Deduct every calendar day overlapping any documented GICS sector-ETF delta-hedge window (inclusive start through end date intersected with the tranche's at-risk days)"),
        ("Eligibility Threshold", "A long FIFO tranche qualifies for its full 30/70 franking credit if and only if clear at-risk calendar days >= 45; disqualified tranches retain 100% of cash dividends and receive AUD 0.00 franking credit"),
    ]
    for ri, (c0, c1) in enumerate(t_rows):
        tab.cell(ri, 0).text = c0
        tab.cell(ri, 1).text = c1
    _style_docx_table(tab, [55, 115])

    add_p(
        "Approved by: Jimmy Hopkins, Senior Manager, Institutional Fund Accounting, Link Fund Solutions Australia "
        "(Level 12, 680 George Street, Sydney NSW 2000).",
        size=8.5, color=slate, before=6, after=2,
    )

    doc.save(path)
    created_s = "2026-12-18T00:15:00Z"   # 11:15 AEDT on 18 Dec 2026
    modified_s = "2026-12-18T04:30:00Z"  # 15:30 AEDT on 18 Dec 2026
    postprocess.normalize_docx(
        path,
        creator="Jimmy Hopkins",
        last_by="Jimmy Hopkins",
        created=created_s,
        modified=modified_s,
        revision=3,
        total_time=64,
        seed="ag_task1_fund_admin_memo_2026",
        title="Bennelong ASX Market-Neutral Fund - Fund Administration Operations Memo",
        company="Link Fund Solutions Australia",
    )
    return dt.datetime(2026, 12, 18, 4, 30, 0, tzinfo=dt.timezone.utc)


def _write_ic_minutes_txt(path):
    """5. ic_year_end_minutes_2026_12.txt (1-page plain-text IC minutes dated 11 Dec 2026)."""
    text = """BENNELONG SYSTEMATIC EQUITIES PTY LTD
INVESTMENT COMMITTEE - Q4 YEAR-END MEETING MINUTES (APPROVED)
========================================================================
Meeting Date:   11 December 2026 (10:00-11:25 AEDT)
Location:       Boardroom B, Level 28, 1 Farrer Place, Sydney NSW 2000
Reference:      IC-MIN-2026-12-11
Chair:          Robert Moore (Managing Director & IC Chair)
Attendees:      Michael Jones (Chief Investment Officer)
                Mary Campbell (Chief Risk Officer)
                Jean Reed (Head of Portfolio Operations)
                Kimberly Harrison (Lead Quantitative Strategist)
Minutes By:     Amanda Freeman (Committee Secretary)

1. FY2027 MANDATE REVIEW AND IMA ADDENDUM AUTHORISATION
The Investment Committee approved the FY2027 mandate parameters for
Bennelong ASX Market-Neutral Fund (Contractual Base Capital AUD 250.0
million) and authorised the Chief Investment Officer to issue IMA
Addendum BSE-IMA-2026-04 effective 1 January 2027. Year-end FY2027
quarterly return and risk projections (Q1_2027 through Q4_2027) are to
be prepared as of 31 December 2026 using the full five-year 2022-2026
track record closing 31 December 2026 (20 calendar quarters and 60
monthly audited Fund Admin NAV statements).

2. RATIFICATION OF FY2027 QUARTERLY TARGET EQUITY PORTFOLIOS
Following the Q4 portfolio review, the Committee formally ratified
Schedule A (FY2027 quarterly target equity portfolios: 374 dollar-neutral
and beta-neutral stock-quarter target weights across seasoned ASX 300
constituents covering Q1_2027 through Q4_2027 at 1.0x gross equity
capital) for implementation effective 1 January 2027. FY2027 quarterly
active risk projections are to be evaluated on these ratified quarterly
target portfolios across the full five-year (2022-2026) equal-weighted
historical equity return record.

3. MANDATE SCOPE AND REPORTING BOUNDARY
The Committee reaffirmed that Bennelong ASX Market-Neutral Fund is a
single-mandate domestic Australian equity fund. Mandate return
reconciliation, tax-credit carry, and active risk reporting cover the
Fund's ASX equity portfolio and directly associated prime-brokerage
financing only; non-equity asset classes and external industry
benchmarks sit outside the Fund's mandate reporting boundary.

4. YEAR-END REPORTING SIGN-OFF AND ADMINISTRATIVE RESOLUTIONS
(a) Year-End Investor Reporting Cut-Off: Quantitative Research and
    Portfolio Operations are authorised to finalise the FY2027
    quarterly return and risk projection package upon receipt of the
    December 2026 audited NAV statement from Link Fund Solutions,
    evaluated as of 31 December 2026.
(b) Annual MIT Distribution and Tax Calendar: The Committee noted
    Link Fund Solutions' standing schedule for the annual 30 June 2027
    Managed Investment Trust (MIT) cash distribution and unitholder
    AMMA franking credit statements.
(c) Prime-Brokerage Annual Schedule Renewal: Operations reported that
    Macquarie Prime Services will issue its annual financing and
    manufactured-dividend schedule confirming unchanged general
    collateral borrow (42.0 bps p.a.) and short-proceeds rebate spread
    (150 bps) terms for FY2027.

Signed:
Robert Moore, Investment Committee Chair
Mary Campbell, Chief Risk Officer
Date: 11 December 2026
"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return dt.datetime(2026, 12, 11, 14, 15, 0, tzinfo=SYD_TZ)


def write_docs(out_dir):
    """Write all 5 governing & distractor documents into out_dir; return {filename: aware datetime}."""
    os.makedirs(out_dir, exist_ok=True)
    stamps = {}
    stamps["ima_fee_addendum_2026.pdf"] = _write_ima_fee_addendum_pdf(
        os.path.join(out_dir, "ima_fee_addendum_2026.pdf")
    )
    stamps["prime_broker_financing_agreement_2026.pdf"] = _write_prime_broker_pdf(
        os.path.join(out_dir, "prime_broker_financing_agreement_2026.pdf")
    )
    stamps["apra_superannuation_benchmark_notice_2026.pdf"] = _write_apra_distractor_pdf(
        os.path.join(out_dir, "apra_superannuation_benchmark_notice_2026.pdf")
    )
    stamps["fund_admin_accounting_operations_memo_2026.docx"] = _write_fund_admin_docx(
        os.path.join(out_dir, "fund_admin_accounting_operations_memo_2026.docx")
    )
    stamps["ic_year_end_minutes_2026_12.txt"] = _write_ic_minutes_txt(
        os.path.join(out_dir, "ic_year_end_minutes_2026_12.txt")
    )
    return stamps


if __name__ == "__main__":
    target_dir = os.path.join(os.path.dirname(HERE), "target")
    s = write_docs(target_dir)
    for k, v in sorted(s.items()):
        print(f"  {k:52s} {v.isoformat()}")
