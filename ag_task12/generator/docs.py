#!/usr/bin/env python3
"""Build the three non-CSV pack files under target/:
1. Laurentian_FY28_Buyout_Term_Sheet.pdf (via LibreOffice Writer / officepdf.py; pure economic WHAT only)
2. ic_closeout_brief_may2027.txt (internal archive close-out email thread among registered personas)
3. buyout_pro_forma_summary_fy28.xlsx (commercial summary workbook scrubbed via postprocess.py)
"""
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402
import world  # noqa: E402

WRITERS_DIR = os.path.join(world.REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS_DIR not in sys.path:
    sys.path.insert(0, WRITERS_DIR)

import officepdf  # noqa: E402
import postprocess  # noqa: E402


def build_term_sheet_pdf(out_dir):
    """Build Laurentian_FY28_Buyout_Term_Sheet.pdf via officepdf.build (strictly economic WHAT, zero recipes)."""
    pdf_path = os.path.join(out_dir, "Laurentian_FY28_Buyout_Term_Sheet.pdf")
    created, modified, author = world.CONTAINER_STAMPS["Laurentian_FY28_Buyout_Term_Sheet.pdf"]

    st_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14, spaceBefore=0, spaceAfter=4,
                              textColor=colors.HexColor("#1B365D"))
    st_sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.8, spaceBefore=0, spaceAfter=8,
                            textColor=colors.HexColor("#4A5568"))
    st_h = ParagraphStyle("Head", fontName="Helvetica-Bold", fontSize=10.2, spaceBefore=9, spaceAfter=3,
                          textColor=colors.HexColor("#1B365D"))
    st_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=8.9, spaceBefore=0, spaceAfter=4.5,
                             textColor=colors.HexColor("#1A202C"))
    st_eq = ParagraphStyle("Eq", fontName="Helvetica-Bold", fontSize=8.8, spaceBefore=2, spaceAfter=5,
                           textColor=colors.HexColor("#1B365D"))

    # Contracted commercial schedule table (alphabetical by portfolio code; zero ranking or forward metrics)
    t_sched = [["Portfolio Code", "Commercial Receivables Book", "FY28 Turnover (CAD M)", "Gross Fee Rate",
                "Fixed Acq. Amort. (CAD M)"]]
    for p in world.PORTFOLIOS_ALPHA:
        c1 = core.S1_TRUE[p]
        t_sched.append([
            p,
            world.PORTFOLIO_LABELS[p],
            f"{c1['fy28_turnover_cad_m']:,.2f}",
            f"{c1['gross_fee_rate'] * 100:.2f}%",
            f"{world.FIXED_ACQ_AMORT[p]:.2f}",
        ])

    t_fund = [["Portfolio Code", "Contracted FY28 Funded EAD (CAD M)", "Locked FY28 CORRA Base",
               "Annual Insured Exposure (CAD M)", "Quarterly Tranche Obligors", "Stop-Loss Deductible"]]
    for p in world.PORTFOLIOS_ALPHA:
        c2 = core.S2_TRUE[p]
        c3 = core.S3_TRUE[p]
        t_fund.append([
            p,
            f"{c2['funded_ead_cad_m']:,.2f}",
            f"{world.FY28_CORRA_PCT:.2f}%",
            f"{c3['E_annual']:,.2f}",
            f"{int(c3['m_fy28'])}",
            f"{c3['D'] * 100:.2f}%",
        ])

    story = [
        Paragraph("LAURENTIAN COMMERCIAL FACTORING INC.", st_title),
        Paragraph("<b>Investment Committee Buyout Term Sheet (FY2027/28 Mandate)</b><br/>"
                  "Reference: LCF/IC/2708   |   Effective Date: 14 May 2027   |   "
                  "Prepared by: Matthew Tucker, VP of Portfolio Sourcing and Acquisitions<br/>"
                  "Distribution: Investment Committee, Credit Risk Committee, Treasury (Montreal &amp; Toronto)", st_sub),

        Paragraph("1. Mandate Scope and Reporting Basis", st_h),
        Paragraph("<b>1.1 Evaluation Window.</b> This term sheet governs the forward economic valuation of candidate "
                  "commercial trade-receivables portfolio acquisitions for Fiscal Year FY2027/28, spanning "
                  "1 July 2027 through 30 June 2028 (four fiscal quarters, Q1 through Q4 FY2027/28).", st_body),
        Paragraph("<b>1.2 Archive Close.</b> Historical commercial factoring, treasury funding, and obligor credit "
                  "archives closed on 30 April 2027. Scheduled corporate debt-maturity calendars extend through "
                  "30 June 2028 to cover the full evaluation period.", st_body),
        Paragraph("<b>1.3 Currency and Units.</b> All valuation figures are reported in Canadian dollars millions "
                  "(CAD M). Funding spreads quoted in basis points convert at 100 basis points per percentage point.", st_body),
        Paragraph("<b>1.4 Candidate Portfolio Structures.</b> Six standalone Canadian commercial trade-receivables "
                  "books are open for mandate evaluation alongside a Pass election (listed alphabetically by code): "
                  "CHEM_PROC (Specialty Chemical Trade Factoring), CORE_DISC (Core Invoice Discounting), "
                  "FOOD_DIST (Agri-Food Wholesale Factoring), INDL_CONF (Industrial Supply-Chain Confirming), "
                  "MED_EQUIP (Medical &amp; Lab Supply Receivables), and TRANS_FRT (Freight &amp; Fleet Logistics Factoring).",
                  st_body),

        Paragraph("2. Hurdle Rule, Net Economic Contribution Identity, and Tie-Break", st_h),
        Paragraph("<b>2.1 Single-Option Threshold.</b> Under the FY2027/28 capital mandate, Laurentian approves at most "
                  "one buyout structure whose annual FY2027/28 Net Economic Contribution sits strictly above the "
                  "CAD 5.00M minimum hurdle. Where no candidate clears CAD 5.00M, Laurentian elects Pass.", st_body),
        Paragraph("<b>2.2 Combination Identity.</b> Annual FY2027/28 Net Economic Contribution (CAD M) for each "
                  "buyout structure is defined as:", st_body),
        Paragraph("Net Economic Contribution = Net Collectible Fee Yield - Funded Carrying Charge "
                  "- Expected Retained Stop-Loss ECL - Fixed Acquisition Amortization", st_eq),
        Paragraph("<b>2.3 Precision and Tie-Break.</b> Intermediate computations retain full floating-point precision "
                  "and round solely at presentation. Any tie strictly above CAD 5.00M breaks in favour of the "
                  "structure with lower Expected Retained Stop-Loss ECL.", st_body),

        KeepTogether([
            Paragraph("Table 1. Contracted FY2027/28 Commercial Turnover, Gross Fee Rates, and Fixed Acquisition Amortization", st_h),
            Table(t_sched, colWidths=[72, 174, 84, 72, 92]),
        ]),

        PageBreak(),

        Paragraph("3. FY2027/28 Net Collectible Fee Yield", st_h),
        Paragraph("<b>3.1 Economic Definition.</b> FY2027/28 Net Collectible Fee Yield (CAD M) equals contracted gross "
                  "factoring fee revenue on planned FY2027/28 invoice turnover, less all expected unrecoverable "
                  "credit-dilution losses borne by Laurentian on settled receivables. Factor-borne credit dilution "
                  "comprises formally logged credit disputes, formally posted credit memos, and any unlogged "
                  "credit-related payment shortfalls absorbed by Laurentian, excluding commercial trade rebates and "
                  "prompt-payment discounts recovered from sellers.", st_body),
        Paragraph("<b>3.2 Record Scoping.</b> Active commercial billing, bank clearing, and seller-reserve records "
                  "carry status POSTED, CLEARED, or SETTLED. Entries carrying status VOID_CANCELLED or VOID_REVERSED "
                  "sit outside mandate scope, and exact duplicate export rows sharing a transaction identifier "
                  "represent a single underlying transaction.", st_body),

        Paragraph("4. FY2027/28 Funded Carrying Charge", st_h),
        Paragraph("<b>4.1 Economic Definition.</b> FY2027/28 Funded Carrying Charge (CAD M) equals each portfolio's "
                  "contracted FY2027/28 funded receivables exposure (CAD M) multiplied by its projected FY2027/28 "
                  "all-in annual warehouse funding rate. The all-in annual funding rate equals Laurentian's locked "
                  "3.80% FY2027/28 CORRA benchmark plus each portfolio's projected FY2027/28 effective warehouse "
                  "borrowing-base spread reflecting expected supply-chain counterparty credit stress across the "
                  "FY2027/28 evaluation window.", st_body),
        Paragraph("<b>4.2 Record Scoping.</b> Active monthly treasury funding entries carry status FINAL. Corporate "
                  "credit-monitor observations carry status REALIZED through April 2027 and SCHEDULED_REFI_WALL "
                  "from May 2027 through June 2028. Entries carrying status VOID_REVERSED and exact duplicate "
                  "export rows sharing a record identifier sit outside mandate scope.", st_body),

        Paragraph("5. FY2027/28 Expected Retained Stop-Loss ECL", st_h),
        Paragraph("<b>5.1 Economic Definition.</b> FY2027/28 Expected Retained Stop-Loss ECL (CAD M) equals annual "
                  "insured receivables exposure multiplied by the expected retained quarterly tranche loss rate "
                  "E[min(L_block, 5.90%)]. Laurentian's aggregate stop-loss credit-insurance treaty attaches per "
                  "quarterly obligor-pool tranche at a deductible rate of 5.90% of tranche exposure evaluated at "
                  "each portfolio's contractual FY2027/28 quarterly tranche block size in obligors.", st_body),
        Paragraph("<b>5.2 Record Scoping.</b> Active historical credit loss records carry status SETTLED. Entries "
                  "carrying status VOID_REVERSED and exact duplicate export rows sharing a record identifier sit "
                  "outside mandate scope.", st_body),

        KeepTogether([
            Paragraph("Table 2. Contracted FY2027/28 Warehouse Funding Balances and Stop-Loss Treaty Terms", st_h),
            Table(t_fund, colWidths=[66, 94, 78, 92, 84, 80]),
        ]),

        Paragraph("6. Valuation Governance", st_h),
        Paragraph("<b>6.1 Empirical Specification Selection.</b> Where historical archives support multiple empirical "
                  "specifications for an unlogged fee-dilution rate, forward warehouse funding spread, or quarterly "
                  "tranche loss distribution, the Investment Committee adopts specifications that achieve lower "
                  "out-of-sample prediction error on held-out historical archive periods or held-out underwriting "
                  "pool sizes.", st_body),
        Spacer(1, 6),
        Paragraph("Issued by Laurentian Commercial Factoring Inc., Montreal &amp; Toronto, 14 May 2027.", st_sub),
    ]

    officepdf.build(
        path=pdf_path,
        story=story,
        title="Laurentian FY2027/28 Commercial Factoring Buyout Term Sheet",
        author=author,
        subject="FY2027/28 Portfolio Acquisition Mandate and Economic Valuation Terms",
        footer="Laurentian Commercial Factoring Inc. | IC Buyout Term Sheet LCF/IC/2708",
        created=created,
        modified=modified,
        header="Laurentian Commercial Factoring Inc. | Confidential Investment Committee Document",
        page_of=True,
        body_pt=8.9,
    )
    return pdf_path


def build_closeout_memo_txt(out_dir):
    """Build ic_closeout_brief_may2027.txt (internal archive close-out brief; zero hints, zero ranking)."""
    txt_path = os.path.join(out_dir, "ic_closeout_brief_may2027.txt")
    body = """From: Laura Pineda <l.pineda@laurentianfactoring.ca>
To: Matthew Tucker <m.tucker@laurentianfactoring.ca>; Justin French <j.french@laurentianfactoring.ca>; Megan Hamilton <m.hamilton@laurentianfactoring.ca>; John Zavala <j.zavala@laurentianfactoring.ca>
Date: 11 May 2027 16:42 EDT
Subject: April 2027 Archive Freeze Complete - FY2027/28 Buyout Docket

Team,

Montreal and Toronto operations completed the 30 April 2027 archive freeze across billing, lockbox clearing, seller reserve accounting, warehouse funding, and obligor credit loss subsystems. Standard nightly re-exports and reversed draft postings remain visible in the raw extracts per IT retention rules.

All six candidate commercial receivables books remain open on the Investment Committee docket ahead of the 21 May 2027 decision session.

Laura Pineda
Director, Commercial Operations & Data Governance
Laurentian Commercial Factoring Inc.

------------------------------------------------------------------------
From: Justin French <j.french@laurentianfactoring.ca>
To: Laura Pineda <l.pineda@laurentianfactoring.ca>; Matthew Tucker <m.tucker@laurentianfactoring.ca>; Megan Hamilton <m.hamilton@laurentianfactoring.ca>; John Zavala <j.zavala@laurentianfactoring.ca>
Date: 12 May 2027 14:15 EDT
Subject: Re: April 2027 Archive Freeze Complete - FY2027/28 Buyout Docket

Laura and all,

Treasury confirmed the 12-month forward CORRA swap lock at 3.80% for Fiscal Year FY2027/28 (1 July 2027 through 30 June 2028) this morning. I uploaded the final commercial schedule workbook reflecting the contracted acquisition amortizations, turnover plans, funded balances, and stop-loss treaty block sizes approved by syndicate counsel.

The Q1 Montreal and Toronto branch staffing review was also circulated to department heads ahead of next week's governance meeting.

Justin French
VP, Treasury & Warehouse Funding
Laurentian Commercial Factoring Inc.

------------------------------------------------------------------------
From: Matthew Tucker <m.tucker@laurentianfactoring.ca>
To: Justin French <j.french@laurentianfactoring.ca>; Laura Pineda <l.pineda@laurentianfactoring.ca>; Megan Hamilton <m.hamilton@laurentianfactoring.ca>; John Zavala <j.zavala@laurentianfactoring.ca>
Date: 14 May 2027 09:47 EDT
Subject: Re: April 2027 Archive Freeze Complete - FY2027/28 Buyout Docket

Thanks Justin and Laura.

The signed FY2027/28 Investment Committee Buyout Term Sheet is now posted. Megan and John will finalize the independent valuation workbook ahead of next week's committee vote. Please keep the six portfolio structures evaluated symmetrically against the CAD 5.00M hurdle with no preliminary deal-team preference carried into the package.

Matthew Tucker
VP, Portfolio Sourcing and Acquisitions
Laurentian Commercial Factoring Inc.
"""
    with open(txt_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    return txt_path


def build_pro_forma_xlsx(out_dir):
    """Build buyout_pro_forma_summary_fy28.xlsx (3 domain-native tabs, zero DRAFT_2026, zero ranking)."""
    xlsx_path = os.path.join(out_dir, "buyout_pro_forma_summary_fy28.xlsx")
    wb = openpyxl.Workbook()

    navy = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="EBF1F6")
    zebra = PatternFill("solid", fgColor="F7FAFC")
    white = PatternFill("solid", fgColor="FFFFFF")
    thin_side = Side(style="thin", color="CBD5E0")
    med_navy = Side(style="medium", color="1B365D")
    border_cell = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    border_hdr = Border(left=thin_side, right=thin_side, top=med_navy, bottom=med_navy)

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=9.5, italic=True, color="4A5568")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_cell = Font(name="Calibri", size=10, color="1A202C")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1A202C")

    def style_sheet(ws, title, subtitle, headers, rows, col_widths, num_fmts):
        ws.views.sheetView[0].showGridLines = True
        ws["A1"] = title
        ws["A1"].font = f_title
        ws["A2"] = subtitle
        ws["A2"].font = f_sub

        hdr_row = 4
        for j, h in enumerate(headers, start=1):
            c = ws.cell(row=hdr_row, column=j, value=h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center" if j > 2 else "left", vertical="center", wrap_text=True)
            c.border = border_hdr
        ws.row_dimensions[hdr_row].height = 28

        for i, rdata in enumerate(rows):
            rnum = hdr_row + 1 + i
            fill = zebra if i % 2 == 1 else white
            for j, val in enumerate(rdata, start=1):
                c = ws.cell(row=rnum, column=j, value=val)
                c.font = f_bold if j == 1 else f_cell
                c.fill = fill
                c.border = border_cell
                if j in num_fmts:
                    c.number_format = num_fmts[j]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
            ws.row_dimensions[rnum].height = 20

        for j, w in enumerate(col_widths, start=1):
            col_letter = openpyxl.utils.get_column_letter(j)
            ws.column_dimensions[col_letter].width = w
        ws.freeze_panes = "A5"

    # Tab 1: Deal Parameters
    ws1 = wb.active
    ws1.title = "Deal Parameters"
    rows1 = []
    for p in world.PORTFOLIOS_ALPHA:
        c1 = core.S1_TRUE[p]
        rows1.append([
            p,
            world.PORTFOLIO_LABELS[p],
            c1["fy28_turnover_cad_m"],
            c1["gross_fee_rate"],
            f"=C{len(rows1) + 5}*D{len(rows1) + 5}",
            world.FIXED_ACQ_AMORT[p],
        ])
    style_sheet(
        ws1,
        "Laurentian Commercial Factoring Inc. - FY2027/28 Buyout Commercial Parameters",
        "Alphabetical schedule of contracted FY2027/28 turnover, gross fee rates, and fixed acquisition amortization (CAD M); archive close 30 April 2027.",
        ["Portfolio Code", "Portfolio Name", "Planned FY28 Turnover (CAD M)", "Contracted Gross Fee Rate",
         "Contracted Gross Fee Revenue (CAD M)", "Fixed Acquisition Amortization (CAD M)"],
        rows1,
        [16, 36, 22, 18, 24, 24],
        {3: "#,##0.00", 4: "0.00%", 5: "#,##0.00", 6: "#,##0.00"},
    )
    ws1["A12"] = "Minimum Mandate Hurdle (CAD M)"
    ws1["A12"].font = f_bold
    ws1["A12"].fill = sub_fill
    ws1["B12"] = "Single-option Net Economic Contribution threshold (else Pass)"
    ws1["B12"].font = f_sub
    ws1["B12"].fill = sub_fill
    ws1["C12"] = world.HURDLE_CAD_M
    ws1["C12"].font = f_bold
    ws1["C12"].number_format = "#,##0.00"
    ws1["C12"].fill = sub_fill

    # Tab 2: Funding & CORRA
    ws2 = wb.create_sheet("Funding & CORRA")
    rows2 = []
    for p in world.PORTFOLIOS_ALPHA:
        c2 = core.S2_TRUE[p]
        rows2.append([
            p,
            world.PORTFOLIO_LABELS[p],
            c2["funded_ead_cad_m"],
            world.FY28_CORRA_PCT / 100.0,
            f"=C{len(rows2) + 5}*D{len(rows2) + 5}",
            len(world.FACILITIES_BY_PORTFOLIO[p]),
        ])
    style_sheet(
        ws2,
        "Laurentian Commercial Factoring Inc. - FY2027/28 Warehouse Funding Schedule",
        "Contracted FY2027/28 funded receivables balances (CAD M) and locked 3.80% CORRA benchmark confirmed 12 May 2027.",
        ["Portfolio Code", "Portfolio Name", "Contracted FY28 Funded EAD (CAD M)", "Locked FY28 CORRA Base",
         "Base CORRA Funding Cost (CAD M)", "Active Warehouse Facilities"],
        rows2,
        [16, 36, 24, 18, 22, 18],
        {3: "#,##0.00", 4: "0.00%", 5: "#,##0.00", 6: "#,##0"},
    )

    # Tab 3: Stop-Loss Treaty
    ws3 = wb.create_sheet("Stop-Loss Treaty")
    rows3 = []
    for p in world.PORTFOLIOS_ALPHA:
        c3 = core.S3_TRUE[p]
        rows3.append([
            p,
            world.PORTFOLIO_LABELS[p],
            c3["E_annual"],
            int(c3["m_fy28"]),
            c3["D"],
            f"=C{len(rows3) + 5}*E{len(rows3) + 5}",
        ])
    style_sheet(
        ws3,
        "Laurentian Commercial Factoring Inc. - FY2027/28 Aggregate Stop-Loss Credit Treaty",
        "Contractual annual insured exposure (CAD M), quarterly tranche obligor block sizes, and 5.90% first-loss deductible rate.",
        ["Portfolio Code", "Portfolio Name", "Annual Insured Exposure (CAD M)", "Quarterly Tranche Block Size (Obligors)",
         "Stop-Loss Deductible Rate", "Deductible Cap (CAD M)"],
        rows3,
        [16, 36, 24, 24, 20, 20],
        {3: "#,##0.00", 4: "#,##0", 5: "0.00%", 6: "#,##0.00"},
    )

    wb.save(xlsx_path)
    created, modified, creator, last_by = world.CONTAINER_STAMPS["buyout_pro_forma_summary_fy28.xlsx"]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Laurentian FY2027/28 Buyout Pro Forma Commercial Summary",
        excel=True,
        company=world.ORG_NAME,
    )
    return xlsx_path


def generate_all_docs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pdf_p = build_term_sheet_pdf(out_dir)
    txt_p = build_closeout_memo_txt(out_dir)
    xlsx_p = build_pro_forma_xlsx(out_dir)
    return {"pdf": pdf_p, "txt": txt_p, "xlsx": xlsx_p}
