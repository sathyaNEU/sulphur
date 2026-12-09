#!/usr/bin/env python3
"""Build linked executive golden workbook wisla_2027_fleet_capacity_allocation.xlsx and golden.zip for ag_task10 v4."""
import datetime as dt
import json
import os
import shutil
import sys
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIGURES_PATH = os.path.join(HERE, "figures.json")
TARGET_DIR = os.path.join(TASK_DIR, "target")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import analysis  # noqa: E402
import postprocess  # noqa: E402

CET = ZoneInfo("Europe/Warsaw")

NAVY = "1B365D"
SLATE = "2C4D75"
ICE = "EBF1F6"
LIGHT = "F7F9FB"
MINT = "E6F4EA"
ROSE = "FCE8E6"
AMBER = "FEF7E0"
BORDER_C = "CBD5E1"

F_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
F_SUB = Font(name="Calibri", size=10, italic=True, color="DCE6F2")
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=10, color="111827")
F_BOLD = Font(name="Calibri", size=10, bold=True, color="111827")
F_BLUE = Font(name="Calibri", size=10, color="003399")
F_ADMIT = Font(name="Calibri", size=10, bold=True, color="137333")
F_DEFER = Font(name="Calibri", size=10, bold=True, color="A50E0E")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_SLATE = PatternFill("solid", fgColor=SLATE)
FILL_ICE = PatternFill("solid", fgColor=ICE)
FILL_LIGHT = PatternFill("solid", fgColor=LIGHT)
FILL_MINT = PatternFill("solid", fgColor=MINT)
FILL_ROSE = PatternFill("solid", fgColor=ROSE)
FILL_AMBER = PatternFill("solid", fgColor=AMBER)

THIN = Side(style="thin", color=BORDER_C)
MED_NAVY = Side(style="medium", color=NAVY)
B_CELL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
B_TOT = Border(left=THIN, right=THIN, top=MED_NAVY, bottom=MED_NAVY)


def _banner(ws, ncols, title, subtitle):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c1 = ws.cell(1, 1, title)
    c1.font = F_TITLE; c1.fill = FILL_NAVY; c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c2 = ws.cell(2, 1, subtitle)
    c2.font = F_SUB; c2.fill = FILL_SLATE; c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 20


def _hdr_row(ws, row_idx, labels):
    ws.row_dimensions[row_idx].height = 28
    for c_i, lbl in enumerate(labels, 1):
        c = ws.cell(row_idx, c_i, lbl)
        c.font = F_HDR
        c.fill = FILL_NAVY
        c.border = B_CELL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w


def build_deliverables():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    # Also pull raw S1 cell triangles for live Excel operational-time formulas on Sheet 02
    raw_data = analysis._load_target(TARGET_DIR)
    s1_cells = raw_data["s1_cells"]

    wb = openpyxl.Workbook()

    # =========================================================================
    # SHEET 00: Executive_Slate (100% live formula links to Sheets 01..04!)
    # =========================================================================
    ws0 = wb.active
    ws0.title = "00_Executive_Slate"
    ws0.views.sheetView[0].showGridLines = True
    _banner(
        ws0, 14,
        "WISLA TRANSPORT INDEMNITY S.A. - 2027 COMMERCIAL FLEET CAPACITY ALLOCATION",
        "Solvency II Priority Admission Slate under PLN 60.0M Economic Capital Cap & 12.0% RoAC Hurdle (Standard WTI-CAP-2027)",
    )

    # Governing policy inputs & live KPI summary block (rows 4-8)
    ws0.cell(4, 1, "Governing Solvency II Cap & Hurdle").font = F_SEC
    ws0.cell(4, 6, "Recommended 2027 Growth Slate Summary").font = F_SEC

    pol_rows = [
        ("Group Economic Capital Cap (PLN M)", 60.0, "#,##0.0"),
        ("Minimum RoAC Eligibility Hurdle (%)", 0.12, "0.0%"),
        ("Valuation Period & Basis", "Jan-Dec 2027 (Undiscounted PLN)", "@"),
    ]
    for i, (lbl, val, numf) in enumerate(pol_rows, 5):
        c_l = ws0.cell(i, 1, lbl); c_l.font = F_BOLD; c_l.fill = FILL_ICE; c_l.border = B_CELL
        ws0.merge_cells(start_row=i, start_column=1, end_row=i, end_column=3)
        c_v = ws0.cell(i, 4, val); c_v.font = F_BLUE; c_v.border = B_CELL; c_v.number_format = numf
        c_v.alignment = Alignment(horizontal="right" if isinstance(val, (int, float)) else "left")

    # Live KPI formulas referencing the main 7-book table (rows 11-17)
    kpi_rows = [
        ("Regional Books Admitted (Count)", '=COUNTIF(M11:M17,"Admit to 2027 Growth Slate")', "0"),
        ("Economic Capital Deployed (PLN M)", '=SUMIF(M11:M17,"Admit to 2027 Growth Slate",J11:J17)', "#,##0.0"),
        ("Remaining Unallocated Headroom (PLN M)", '=D5-I6', "#,##0.0"),
        ("Admitted Portfolio Net Margin (PLN M)", '=SUMIF(M11:M17,"Admit to 2027 Growth Slate",I11:I17)', "#,##0.00"),
        ("Admitted Blended Portfolio RoAC (%)", '=I8/I6', "0.00%"),
    ]
    for i, (lbl, fml, numf) in enumerate(kpi_rows, 5):
        c_l = ws0.cell(i, 6, lbl); c_l.font = F_BOLD; c_l.fill = FILL_ICE; c_l.border = B_CELL
        ws0.merge_cells(start_row=i, start_column=6, end_row=i, end_column=8)
        c_v = ws0.cell(i, 9, fml); c_v.font = F_BOLD; c_v.fill = FILL_MINT if i in (5, 8, 9) else FILL_LIGHT
        c_v.border = B_CELL; c_v.number_format = numf; c_v.alignment = Alignment(horizontal="right")

    # Main 7-book Priority Allocation Table (rows 10-18)
    _hdr_row(ws0, 10, [
        "Priority Rank", "Regional Book", "Net Prem / EVY (PLN)", "Step 1: Ult Loss Cost / EVY (PLN)",
        "Step 3: Subrog Offset / EVY (PLN)", "Unit Contrib / EVY (PLN)", "Step 2: Retained EVY 2027",
        "Fixed Overhead (PLN M)", "Net Margin 2027 (PLN M)", "Required Capital (PLN M)",
        "Projected RoAC 2027 (%)", "Cum. Admitted Capital (PLN M)", "2027 Admission Status", "Committee Action",
    ])

    rank_order = fig["rank_order"]
    # Map canonical book -> row index on Sheets 01..04 (in canonical BOOKS order: rows 6..12)
    canon_books = list(fig["books"].keys())  # already in rank_order! Let's sort Sheets 01..04 in rank_order too for ultra-clean 1:1 row mapping!
    book_row_map = {b: 6 + idx for idx, b in enumerate(rank_order)}

    for idx, b in enumerate(rank_order):
        r = 11 + idx
        sr = book_row_map[b]
        is_admit = (b in fig["admitted_slate"])
        row_fill = FILL_MINT if is_admit else FILL_LIGHT

        # Priority Rank (live RANK formula over RoAC K11:K17)
        c_rk = ws0.cell(r, 1, f"=RANK(K{r},$K$11:$K$17)"); c_rk.number_format = "0"; c_rk.alignment = Alignment(horizontal="center")
        c_bk = ws0.cell(r, 2, f"='01_Inputs_And_Scope'!B{sr}")
        c_np = ws0.cell(r, 3, f"='01_Inputs_And_Scope'!I{sr}"); c_np.number_format = "#,##0.00"
        c_s1 = ws0.cell(r, 4, f"='02_Step1_Disposal_Dev'!D{sr}"); c_s1.number_format = "#,##0.00"
        c_s3 = ws0.cell(r, 5, f"='04_Step3_Subrogation_CIF'!G{sr}"); c_s3.number_format = "#,##0.00"
        c_uc = ws0.cell(r, 6, f"=C{r}-D{r}+E{r}"); c_uc.number_format = "#,##0.00"
        c_s2 = ws0.cell(r, 7, f"='03_Step2_Fleet_Exposure'!F{sr}"); c_s2.number_format = "#,##0.0"
        c_oh = ws0.cell(r, 8, f"='01_Inputs_And_Scope'!J{sr}"); c_oh.number_format = "#,##0.00"
        c_nm = ws0.cell(r, 9, f"=(G{r}*F{r})/1000000-H{r}"); c_nm.number_format = "#,##0.00"
        c_rc = ws0.cell(r, 10, f"='01_Inputs_And_Scope'!K{sr}"); c_rc.number_format = "#,##0.0"
        c_ro = ws0.cell(r, 11, f"=I{r}/J{r}"); c_ro.number_format = "0.00%"
        # Sequential cumulative capital check
        if idx == 0:
            cum_fml = f"=IF(AND(K{r}>=$D$6,J{r}<=$D$5),J{r},0)"
            ad_fml = f'=IF(AND(K{r}>=$D$6,J{r}<=$D$5),"Admit to 2027 Growth Slate","Defer (Outside 2027 Cap)")'
        else:
            prev_r = r - 1
            ad_fml = f'=IF(AND(M{prev_r}="Admit to 2027 Growth Slate",K{r}>=$D$6,L{prev_r}+J{r}<=$D$5),"Admit to 2027 Growth Slate","Defer (Outside 2027 Cap)")'
            cum_fml = f'=IF(M{r}="Admit to 2027 Growth Slate",L{prev_r}+J{r},L{prev_r})'
        c_cu = ws0.cell(r, 12, cum_fml); c_cu.number_format = "#,##0.0"
        c_st = ws0.cell(r, 13, ad_fml)
        c_ac = ws0.cell(r, 14, f'=IF(M{r}="Admit to 2027 Growth Slate","Release full 2027 regional economic capital allocation and bind approved tariff","Hold growth capacity allocation pending 2028 re-underwriting review")')

        for ci in range(1, 15):
            cell = ws0.cell(r, ci)
            cell.border = B_CELL
            cell.fill = row_fill
            cell.font = F_ADMIT if (ci == 13 and is_admit) else (F_DEFER if ci == 13 else (F_BOLD if ci in (1, 2, 11) else F_BODY))

    # Row 18: Portfolio Total / Admitted Control Row
    ws0.cell(18, 1, "TOTAL").font = F_BOLD
    ws0.cell(18, 2, "All 7 Regional Books").font = F_BOLD
    ws0.cell(18, 7, "=SUM(G11:G17)").number_format = "#,##0.0"
    ws0.cell(18, 8, "=SUM(H11:H17)").number_format = "#,##0.00"
    ws0.cell(18, 9, "=SUM(I11:I17)").number_format = "#,##0.00"
    ws0.cell(18, 10, "=SUM(J11:J17)").number_format = "#,##0.0"
    ws0.cell(18, 11, "=I18/J18").number_format = "0.00%"
    ws0.cell(18, 12, "=MAX(L11:L17)").number_format = "#,##0.0"
    ws0.cell(18, 13, '=COUNTIF(M11:M17,"Admit to 2027 Growth Slate")&" Admitted / "&COUNTIF(M11:M17,"Defer (Outside 2027 Cap)")&" Deferred"')
    ws0.cell(18, 14, '="Headroom: PLN "&TEXT(D5-L18,"0.0")&"M"')
    for ci in range(1, 15):
        c = ws0.cell(18, ci)
        c.border = B_TOT; c.fill = FILL_ICE
        if ci not in (1, 2):
            c.font = F_BOLD

    # Executive Decision Note & Bar Chart (all figures pulled dynamically from figures.json)
    bks = fig["books"]
    ws0.cell(20, 1, "Executive Decision Summary:").font = F_SEC
    ws0.merge_cells("A21:N22")
    c_note = ws0.cell(
        21, 1,
        f"Admit exactly {fig['n_admitted']} regional commercial fleet books in strict priority order: "
        f"#1 SLAS-HAUL ({bks['SLAS-HAUL']['roac_2027_pct']:+.2f}% RoAC, PLN {bks['SLAS-HAUL']['required_capital_2027_pln_m']:.1f}M), "
        f"#2 POMO-PORT ({bks['POMO-PORT']['roac_2027_pct']:+.2f}% RoAC, PLN {bks['POMO-PORT']['required_capital_2027_pln_m']:.1f}M), and "
        f"#3 WIEL-AGRI ({bks['WIEL-AGRI']['roac_2027_pct']:+.2f}% RoAC, PLN {bks['WIEL-AGRI']['required_capital_2027_pln_m']:.1f}M). "
        f"Total deployed Solvency II economic capital is PLN {fig['capital_deployed_pln_m']:.1f}M against the PLN {fig['cap_pln_m']:.1f}M cap "
        f"(PLN {fig['capital_headroom_pln_m']:.1f}M unallocated headroom), generating PLN {fig['admitted_total_margin_pln_m']:.2f}M in net "
        f"underwriting margin ({fig['admitted_blended_roac_pct']:.2f}% blended RoAC). "
        f"#4 MALO-COLD ({bks['MALO-COLD']['roac_2027_pct']:+.2f}% RoAC) clears the {fig['hurdle_roac_pct']:.1f}% hurdle but cannot fit without "
        f"breaching the PLN {fig['cap_pln_m']:.1f}M cap; #5 LODZ-TRAN ({bks['LODZ-TRAN']['roac_2027_pct']:+.2f}%), "
        f"#6 DOLN-CONS ({bks['DOLN-CONS']['roac_2027_pct']:+.2f}%), and #7 MAZO-DIST ({bks['MAZO-DIST']['roac_2027_pct']:+.2f}%) fall below the "
        f"hurdle and are deferred.",
    )
    c_note.font = F_BODY; c_note.alignment = Alignment(wrap_text=True, vertical="top")

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Projected 2027 Return on Allocated Capital (RoAC %) by Regional Fleet Book"
    chart.y_axis.title = "Projected 2027 RoAC"
    chart.x_axis.title = "Regional Fleet Book (Priority Rank Order)"
    data_ref = Reference(ws0, min_col=11, min_row=10, max_row=17)
    cats_ref = Reference(ws0, min_col=2, min_row=11, max_row=17)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 22
    chart.height = 10
    ws0.add_chart(chart, "A24")

    _set_widths(ws0, [11, 14, 16, 17, 17, 16, 16, 14, 16, 15, 16, 17, 27, 46])
    ws0.freeze_panes = "C11"

    # =========================================================================
    # SHEET 01: Inputs_And_Scope
    # =========================================================================
    ws1 = wb.create_sheet("01_Inputs_And_Scope")
    _banner(ws1, 12, "01. APPROVED 2027 TARIFF & CAPITAL FILINGS AND ARCHIVE RECONCILIATION",
            "Only formally approved 2027 committee filings enter valuation; superseded 2026 drafts and corporate facilities files excluded.")
    ws1.cell(4, 1, "Approved 2027 Regional Commercial Fleet Filings (tariff_and_capital_plan_2027.xlsx)").font = F_SEC
    _hdr_row(ws1, 5, [
        "Rank", "Book Code", "Regional Book Name", "Expiring Units 2026", "Avg Rate 2026 (PLN)",
        "Filed 2027 Rate Chg", "2027 Tariff Rate (PLN)", "Commission %", "Net Premium / EVY (PLN)",
        "Fixed Overhead (PLN M)", "Required Capital (PLN M)", "Filing Status",
    ])
    for idx, b in enumerate(rank_order):
        r = 6 + idx
        bd = fig["books"][b]
        ws1.cell(r, 1, idx + 1).alignment = Alignment(horizontal="center")
        ws1.cell(r, 2, b).font = F_BOLD
        ws1.cell(r, 3, bd["book_name"])
        ws1.cell(r, 4, bd["expiring_units_2026"]).number_format = "#,##0"
        ws1.cell(r, 5, bd["avg_rate_2026_pln"]).number_format = "#,##0.00"
        ws1.cell(r, 6, bd["filed_rate_change_2027_pct"] / 100.0).number_format = "+0.0%;-0.0%;0.0%"
        ws1.cell(r, 7, f"=E{r}*(1+F{r})").number_format = "#,##0.00"
        ws1.cell(r, 8, bd["commission_pct"] / 100.0).number_format = "0.0%"
        ws1.cell(r, 9, f"=G{r}*(1-H{r})").number_format = "#,##0.00"
        ws1.cell(r, 10, bd["fixed_overhead_2027_pln_m"]).number_format = "#,##0.00"
        ws1.cell(r, 11, bd["required_capital_2027_pln_m"]).number_format = "#,##0.0"
        ws1.cell(r, 12, "APPROVED_2027")
        for ci in range(1, 13):
            c = ws1.cell(r, ci); c.border = B_CELL
            if ci in (4, 5, 6, 8, 10, 11):
                c.font = F_BLUE
            elif ci != 2:
                c.font = F_BODY

    ws1.cell(13, 2, "TOTAL").font = F_BOLD
    ws1.cell(13, 4, "=SUM(D6:D12)").number_format = "#,##0"
    ws1.cell(13, 10, "=SUM(J6:J12)").number_format = "#,##0.00"
    ws1.cell(13, 11, "=SUM(K6:K12)").number_format = "#,##0.0"
    for ci in range(1, 13):
        c = ws1.cell(13, ci); c.border = B_TOT; c.fill = FILL_ICE; c.font = F_BOLD

    # Archive Conformance Control Block
    ws1.cell(15, 1, "Data Conformance & Reconciliation Controls").font = F_SEC
    _hdr_row(ws1, 16, ["Control Item", "Raw Count", "Excluded / Dropped", "Clean Scope Count", "Reconciliation Basis"])
    ctrl = fig["controls"]
    ctrl_rows = [
        ("Claim lifecycle transactions (2019-2026)", ctrl["raw_claim_rows"], ctrl["claim_dups_dropped"], ctrl["clean_claim_rows"], "Exact duplicate txn_id replays removed; Q1-2024 WTI-R1..R7 mapped"),
        ("Mid-term fleet endorsement ledger (2021-2026)", ctrl["raw_endorsement_rows"], ctrl["endorsement_dups_dropped"], ctrl["clean_endorsement_rows"], "Exact duplicate endorsement_id replays removed; Q1-2024 legacy mapped"),
        ("Policy renewal offer panel (2021-2026)", ctrl["renewal_panel_rows"], 0, ctrl["renewal_panel_rows"], "All 17,640 renewal offers linked 1:1 to mid-term endorsements"),
        ("Expiring Dec-2026 fleet roster (vehicles)", ctrl["expiring_roster_units"], 0, ctrl["expiring_roster_units"], "Matches SUM(D6:D12) = 44,700 approved expiring vehicles exactly"),
        ("Third-party subrogation case files (2021-2026)", ctrl["subrogation_case_rows"], 0, ctrl["subrogation_case_rows"], "2024-2026 claimed PLN reconciles 1:1 to historical earned exposure"),
        ("2027 tariff & capital filings", ctrl["approved_books"] + ctrl["draft_filings_excluded"], ctrl["draft_filings_excluded"], ctrl["approved_books"], "3 superseded DRAFT_2026 rows excluded per WTI-CAP-2027 Sec 1.1"),
    ]
    for i, rvals in enumerate(ctrl_rows, 17):
        for ci, val in enumerate(rvals, 1):
            c = ws1.cell(i, ci, val); c.border = B_CELL; c.font = F_BODY
            if ci in (2, 3, 4):
                c.number_format = "#,##0"
    _set_widths(ws1, [10, 14, 42, 18, 17, 16, 17, 14, 18, 18, 18, 18])

    # =========================================================================
    # SHEET 02: Step1_Disposal_Dev (live Excel formulas over AY 2024-2026!)
    # =========================================================================
    ws2 = wb.create_sheet("02_Step1_Disposal_Dev")
    _banner(ws2, 11, "02. STEP 1: BERQUIST-SHERMAN OPERATIONAL-TIME DISPOSAL-RATE CLAIM DEVELOPMENT",
            "Universal payout curve G(c) = c^gamma calibrated on mature AY 2019-2023 applied to post-2024 underwriting book (AY 2024-2026).")
    ws2.cell(4, 1, "Fitted Universal Operational-Time Exponent (Mature AY 2019-2023):").font = F_BOLD
    ws2.merge_cells("A4:C4")
    c_gam = ws2.cell(4, 4, fig["fitted_params"]["s1"]["gamma_op"])
    c_gam.font = F_BLUE; c_gam.number_format = "0.0000"; c_gam.border = B_CELL; c_gam.fill = FILL_AMBER

    _hdr_row(ws2, 5, [
        "Rank", "Book Code", "2024-2026 EVY Sum", "Golden Ult Loss Cost / EVY (PLN)",
        "Band Low (PLN)", "Band High (PLN)", "Paid CL Shortcut (PLN)", "Incurred CL Shortcut (PLN)",
        "Raw Reported Incurred (PLN)", "Paid CL Bias (PLN)", "Incurred CL Bias (PLN)",
    ])

    # Put detailed AY 2024-2026 rows starting at row 16 (21 rows: 7 books x 3 AYs) so rows 6..12 link via live SUMIF!
    ws2.cell(15, 1, "Post-2024 Accident-Year Detail (AY 2024-2026) with Live Operational-Time Development Formulas").font = F_SEC
    _hdr_row(ws2, 16, [
        "Book Code", "Accident Year", "Dev Lag", "Earned EVY", "Reported Claims", "Closed Claims",
        "Disposal Frac c", "Operational G(c) = c^gamma", "Cum Paid (PLN)", "Open Case Res (PLN)", "Implied Ultimate Paid (PLN)",
    ])
    det_r = 17
    for b in rank_order:
        for ay in (2024, 2025, 2026):
            d = 2027 - ay
            rec = s1_cells[(b, ay, d)]
            ws2.cell(det_r, 1, b).font = F_BOLD
            ws2.cell(det_r, 2, ay).number_format = "0"
            ws2.cell(det_r, 3, d).number_format = "0"
            ws2.cell(det_r, 4, round(rec["evy"], 2)).number_format = "#,##0.00"
            ws2.cell(det_r, 5, rec["n_ult"]).number_format = "#,##0"
            ws2.cell(det_r, 6, rec["n_closed"]).number_format = "#,##0"
            ws2.cell(det_r, 7, f"=F{det_r}/E{det_r}").number_format = "0.0000"
            ws2.cell(det_r, 8, f"=G{det_r}^$D$4").number_format = "0.0000"
            ws2.cell(det_r, 9, round(rec["cum_paid"], 2)).number_format = "#,##0.00"
            ws2.cell(det_r, 10, round(rec["case_res"], 2)).number_format = "#,##0.00"
            ws2.cell(det_r, 11, f"=I{det_r}/H{det_r}").number_format = "#,##0.00"
            for ci in range(1, 12):
                c = ws2.cell(det_r, ci); c.border = B_CELL
                if ci in (4, 5, 6, 9, 10):
                    c.font = F_BLUE
                elif ci != 1:
                    c.font = F_BODY
            det_r += 1

    # Summary rows 6..12 link live via SUMIF($A$17:$A$37, B{r}, ...)
    for idx, b in enumerate(rank_order):
        r = 6 + idx
        bd = fig["books"][b]
        ws2.cell(r, 1, idx + 1).alignment = Alignment(horizontal="center")
        ws2.cell(r, 2, b).font = F_BOLD
        ws2.cell(r, 3, f"=SUMIF($A$17:$A$37,B{r},$D$17:$D$37)").number_format = "#,##0.00"
        ws2.cell(r, 4, f"=SUMIF($A$17:$A$37,B{r},$K$17:$K$37)/C{r}").number_format = "#,##0.00"
        ws2.cell(r, 5, bd["s1_band"][0]).number_format = "#,##0.00"
        ws2.cell(r, 6, bd["s1_band"][1]).number_format = "#,##0.00"
        ws2.cell(r, 7, bd["s1_paid_cl_pln"]).number_format = "#,##0.00"
        ws2.cell(r, 8, bd["s1_inc_cl_pln"]).number_format = "#,##0.00"
        ws2.cell(r, 9, bd["s1_direct_pln"]).number_format = "#,##0.00"
        ws2.cell(r, 10, f"=G{r}-D{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        ws2.cell(r, 11, f"=H{r}-D{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for ci in range(1, 12):
            c = ws2.cell(r, ci); c.border = B_CELL
            if ci == 4:
                c.font = F_BOLD; c.fill = FILL_MINT if b in ("SLAS-HAUL", "MAZO-DIST") else FILL_LIGHT
            elif ci != 2:
                c.font = F_BODY
    _set_widths(ws2, [10, 14, 16, 20, 15, 15, 17, 18, 18, 16, 18])

    # =========================================================================
    # SHEET 03: Step2_Fleet_Exposure
    # =========================================================================
    ws3 = wb.create_sheet("03_Step2_Fleet_Exposure")
    _banner(ws3, 11, "03. STEP 2: TWO-PART EXTENSIVE RENEWAL + MID-TERM FLEET ENDORSEMENT EXPOSURE",
            "Expiring Dec-2026 fleet roster scored under filed 2027 rate changes incorporating multi-unit intensive shedding and expansion.")
    p2 = fig["fitted_params"]["s2"]
    ws3.cell(4, 1, f"Fitted Extensive Logit: a0={p2['ext_intercept']:.4f}, a_dr={p2['ext_rate_chg']:.4f}, a_lnU={p2['ext_log_units']:.4f}  |  Intensive Log-Ratio: b0={p2['int_b0']:.4f}, b1={p2['int_b1']:.4f}, b2={p2['int_b2']:.4f}, sd={p2['int_sd']:.4f}").font = F_BOLD
    _hdr_row(ws3, 5, [
        "Rank", "Book Code", "Expiring Units 2026", "Filed 2027 Rate Chg", "Extensive-Only Logit EVY",
        "Golden Retained EVY 2027", "Intensive Adjustment (EVY)", "Intensive Multiplier",
        "Band Low (EVY)", "Band High (EVY)", "2026 Flat Direct EVY",
    ])
    for idx, b in enumerate(rank_order):
        r = 6 + idx
        bd = fig["books"][b]
        ws3.cell(r, 1, idx + 1).alignment = Alignment(horizontal="center")
        ws3.cell(r, 2, b).font = F_BOLD
        ws3.cell(r, 3, f"='01_Inputs_And_Scope'!D{r}").number_format = "#,##0"
        ws3.cell(r, 4, f"='01_Inputs_And_Scope'!F{r}").number_format = "+0.0%;-0.0%;0.0%"
        ws3.cell(r, 5, bd["s2_ext_only_evy"]).number_format = "#,##0.0"
        ws3.cell(r, 6, bd["s2_evy_exact"]).number_format = "#,##0.0"
        ws3.cell(r, 7, f"=F{r}-E{r}").number_format = "+#,##0.0;-#,##0.0;0.0"
        ws3.cell(r, 8, f"=F{r}/E{r}").number_format = "0.000"
        ws3.cell(r, 9, bd["s2_band"][0]).number_format = "#,##0.0"
        ws3.cell(r, 10, bd["s2_band"][1]).number_format = "#,##0.0"
        ws3.cell(r, 11, bd["s2_direct_evy"]).number_format = "#,##0.0"
        for ci in range(1, 12):
            c = ws3.cell(r, ci); c.border = B_CELL
            if ci == 6:
                c.font = F_BOLD; c.fill = FILL_MINT if b in ("WIEL-AGRI", "DOLN-CONS") else FILL_LIGHT
            elif ci in (5, 9, 10, 11):
                c.font = F_BLUE
            elif ci != 2:
                c.font = F_BODY
    ws3.cell(13, 2, "TOTAL").font = F_BOLD
    ws3.cell(13, 3, "=SUM(C6:C12)").number_format = "#,##0"
    ws3.cell(13, 5, "=SUM(E6:E12)").number_format = "#,##0.0"
    ws3.cell(13, 6, "=SUM(F6:F12)").number_format = "#,##0.0"
    ws3.cell(13, 7, "=SUM(G6:G12)").number_format = "+#,##0.0;-#,##0.0;0.0"
    for ci in range(1, 12):
        c = ws3.cell(13, ci); c.border = B_TOT; c.fill = FILL_ICE; c.font = F_BOLD
    _set_widths(ws3, [10, 14, 18, 17, 20, 20, 19, 16, 15, 15, 18])

    # =========================================================================
    # SHEET 04: Step3_Subrogation_CIF (live Excel formula Face * CIF * Payout!)
    # =========================================================================
    ws4 = wb.create_sheet("04_Step3_Subrogation_CIF")
    _banner(ws4, 12, "04. STEP 3: COMPETING-RISKS CUMULATIVE INCIDENCE SUBROGATION RECOVERY",
            "Cause-specific competing-risks CIF to 36-month statutory bar (Polish Civil Code art. 819) on post-2024 counterparty regime.")
    ws4.cell(4, 1, "Pooled 2024-2026 Conditional Settled-to-Claimed Payout Ratio:").font = F_BOLD
    ws4.merge_cells("A4:C4")
    c_pay = ws4.cell(4, 4, fig["fitted_params"]["s3"]["pooled_payout_ratio"])
    c_pay.font = F_BLUE; c_pay.number_format = "0.0000"; c_pay.border = B_CELL; c_pay.fill = FILL_AMBER

    _hdr_row(ws4, 5, [
        "Rank", "Book Code", "2024-2026 Claimed Face / EVY (PLN)", "Weibull k1 / eta1 (mo)",
        "Weibull k2 / eta2 (mo)", "36m Competing-Risks CIF", "Golden Subrog Offset / EVY (PLN)",
        "Band Low (PLN)", "Band High (PLN)", "Single-Event KM Shortcut (PLN)",
        "Closed-Cases-Only Shortcut (PLN)", "KM Bias (PLN)",
    ])
    for idx, b in enumerate(rank_order):
        r = 6 + idx
        bd = fig["books"][b]
        sp = fig["fitted_params"]["s3"]["books"][b]
        ws4.cell(r, 1, idx + 1).alignment = Alignment(horizontal="center")
        ws4.cell(r, 2, b).font = F_BOLD
        ws4.cell(r, 3, sp["face_per_evy"]).number_format = "#,##0.00"
        ws4.cell(r, 4, f"{sp['k1']:.2f} / {sp['eta1']:.1f}m").alignment = Alignment(horizontal="center")
        ws4.cell(r, 5, f"{sp['k2']:.2f} / {sp['eta2']:.1f}m").alignment = Alignment(horizontal="center")
        ws4.cell(r, 6, sp["cif_36m"]).number_format = "0.00%"
        ws4.cell(r, 7, f"=C{r}*F{r}*$D$4").number_format = "#,##0.00"
        ws4.cell(r, 8, bd["s3_band"][0]).number_format = "#,##0.00"
        ws4.cell(r, 9, bd["s3_band"][1]).number_format = "#,##0.00"
        ws4.cell(r, 10, bd["s3_km_pln"]).number_format = "#,##0.00"
        ws4.cell(r, 11, bd["s3_closed_only_pln"]).number_format = "#,##0.00"
        ws4.cell(r, 12, f"=J{r}-G{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for ci in range(1, 13):
            c = ws4.cell(r, ci); c.border = B_CELL
            if ci == 7:
                c.font = F_BOLD; c.fill = FILL_MINT if b in ("LODZ-TRAN", "MALO-COLD") else FILL_LIGHT
            elif ci in (3, 6, 8, 9, 10, 11):
                c.font = F_BLUE
            elif ci != 2:
                c.font = F_BODY
    _set_widths(ws4, [10, 14, 22, 17, 17, 18, 22, 15, 15, 20, 21, 16])

    # =========================================================================
    # SHEET 05: Variant_Sensitivity (All 46 blind variants + Cartesian & +/-5%)
    # =========================================================================
    ws5 = wb.create_sheet("05_Variant_Sensitivity")
    _banner(ws5, 10, "05. CROSS-SPECIFICATION VARIANT BATTERY & PERTURBATION ROBUSTNESS",
            f"{fig['n_variants']} named blind variants and {fig['cartesian']['total']:,} Cartesian combinations: {fig['cartesian']['flips']} slate flips (min #3-#4 gap +{fig['cartesian']['min_rank3_rank4_gap_pp']:.2f} pp).")
    _hdr_row(ws5, 4, ["Specification / Variant", "SLAS-HAUL", "POMO-PORT", "WIEL-AGRI", "MALO-COLD", "LODZ-TRAN", "DOLN-CONS", "MAZO-DIST", "Top-3 Admitted Slate", "Matches Golden?"])
    vr = 5
    for vname, vinfo in fig["variants"].items():
        ws5.cell(vr, 1, vname).font = F_BOLD if vname.endswith(("power_nls", "two_part_hinge", "weibull_cs")) else F_BODY
        for ci, b in enumerate(rank_order, 2):
            ws5.cell(vr, ci, vinfo["roac"][b] / 100.0).number_format = "0.00%"
        ws5.cell(vr, 9, ", ".join(vinfo["admitted"]))
        c_ok = ws5.cell(vr, 10, "YES" if vinfo["matches_golden"] else "NO")
        c_ok.font = F_ADMIT if vinfo["matches_golden"] else F_DEFER
        c_ok.alignment = Alignment(horizontal="center")
        for ci in range(1, 11):
            ws5.cell(vr, ci).border = B_CELL
        vr += 1
    _set_widths(ws5, [28, 12, 12, 12, 12, 12, 12, 12, 34, 15])

    # =========================================================================
    # SHEET 06: Falsification_And_Notes (F1-F3 live ratios + executive memo)
    # =========================================================================
    ws6 = wb.create_sheet("06_Falsification_And_Notes")
    _banner(ws6, 7, "06. OUT-OF-TIME 2025-2026 FALSIFICATION CHECKS (F1-F3) & METHOD NOTES",
            "Native-unit 2025-2026 held-out validation rejecting calendar-lag, extensive-only, and single-event survival shortcuts.")
    _hdr_row(ws6, 4, [
        "Route / Method", "F1: 2025->2026 Inc Paid MAE (PLN/EVY)", "F1 Ratio vs Golden",
        "F2: 2025-2026 Multi-Unit EVY MAE", "F2 Ratio vs Golden",
        "F3: 2026 Open-Case Recovery MAE", "Composite Error Ratio",
    ])
    fal = fig["falsification"]
    f_rows = [
        ("Golden (Op-Time + Two-Part Intensive + Competing-Risks CIF)", "golden"),
        ("Rigorous Standard (Paid CL + Extensive Logit + Single-Event KM)", "rigorous"),
        ("One-Fact Shortcuts (Linear Closure + Flat Endorsement + Closed-Only)", "ofs"),
        ("Cutoff (Mature 2019-2023 + Binary Haircut + Mature 2021-2023)", "cutoff"),
        ("Direct Raw Ledger (Raw Incurred + Flat 2026 EVY + Full-Ledger Closed)", "direct"),
        ("Over-Corrected (gamma=3.4 + Unweighted Intensive + 3.0x Insolvency)", "over"),
    ]
    for i, (lbl, key) in enumerate(f_rows, 5):
        ws6.cell(i, 1, lbl).font = F_BOLD if key == "golden" else F_BODY
        ws6.cell(i, 2, fal["f1_mae_pln_evy"][key]).number_format = "#,##0.00"
        ws6.cell(i, 3, f"=B{i}/$B$5").number_format = "0.00\"x\""
        ws6.cell(i, 4, fal["f2_mae_evy_ratio"][key]).number_format = "0.0000"
        ws6.cell(i, 5, f"=D{i}/$D$5").number_format = "0.00\"x\""
        ws6.cell(i, 6, fal["f3_mae_rec_prob"][key]).number_format = "0.0000"
        ws6.cell(i, 7, f"=AVERAGE(C{i},E{i},F{i}/$F$5)").number_format = "0.00\"x\""
        for ci in range(1, 8):
            c = ws6.cell(i, ci); c.border = B_CELL
            if key == "golden":
                c.fill = FILL_MINT; c.font = F_ADMIT if ci in (1, 7) else F_BOLD

    # Shortcut Route Comparison Table (rows 13-22)
    ws6.cell(12, 1, "Impact of Methodological Shortcuts on Admitted 2027 Growth Slate").font = F_SEC
    _hdr_row(ws6, 13, ["Alternative / Shortcut Route", "Top-3 Admitted Slate", "SLAS-HAUL RoAC", "POMO-PORT RoAC", "WIEL-AGRI RoAC", "MAZO-DIST RoAC", "LODZ-TRAN RoAC"])
    r_list = [
        ("Golden (All 3 Steps Correct)", "golden"),
        ("Drop Step 1: Paid Chain-Ladder Only", "drop_S1"),
        ("Drop Step 1: Incurred Chain-Ladder Only", "inc_cl_only"),
        ("Drop Step 2: Extensive-Only Logit Retention", "drop_S2"),
        ("Drop Step 3: Single-Event Kaplan-Meier", "drop_S3"),
        ("Reflex Standard (All 3 Textbooks)", "rigorous"),
        ("Direct Raw Ledger Averages", "direct"),
    ]
    for i, (lbl, rk) in enumerate(r_list, 14):
        rv = fig["routes"][rk]
        ws6.cell(i, 1, lbl).font = F_BOLD if rk == "golden" else F_BODY
        ws6.cell(i, 2, ", ".join(rv["admitted"]))
        for ci, bk in enumerate(("SLAS-HAUL", "POMO-PORT", "WIEL-AGRI", "MAZO-DIST", "LODZ-TRAN"), 3):
            ws6.cell(i, ci, rv["roac"][bk] / 100.0).number_format = "0.00%"
        for ci in range(1, 8):
            c = ws6.cell(i, ci); c.border = B_CELL
            if rk == "golden":
                c.fill = FILL_MINT

    notes = [
        f"1. Operational-time claim development (Step 1): Katowice (SLAS-HAUL) expanded fast-track claims settlement in 2024-2026 while strengthening open case reserves, causing Paid CL ({bks['SLAS-HAUL']['s1_paid_cl_pln']:,.0f} PLN/EVY) and Incurred CL ({bks['SLAS-HAUL']['s1_inc_cl_pln']:,.0f}) to overstate ultimate loss cost ({bks['SLAS-HAUL']['s1_ult_lc_pln']:,.0f}). Warsaw (MAZO-DIST) experienced adjuster backlog and reserve weakening, causing Paid CL ({bks['MAZO-DIST']['s1_paid_cl_pln']:,.0f}) and Incurred CL ({bks['MAZO-DIST']['s1_inc_cl_pln']:,.0f}) to understate true loss cost ({bks['MAZO-DIST']['s1_ult_lc_pln']:,.0f} PLN/EVY). Operational-time development G(c) = c^{fig['fitted_params']['s1']['gamma_op']:.4f} calibrated on mature AY 2019-2023 resolves both distortions (F1 MAE {fal['f1_mae_pln_evy']['golden']:.2f} vs {fal['f1_mae_pln_evy']['rigorous']:.2f} Paid CL).",
        f"2. Intensive fleet endorsement exposure (Step 2): Pro-rating {fig['controls']['clean_endorsement_rows']:,} clean mid-term ADD_VEHICLE / REMOVE_VEHICLE records reveals that multi-unit commercial fleets expand mid-term after tariff cuts (WIEL-AGRI -12.0% -> {bks['WIEL-AGRI']['s2_evy_2027']:,.1f} EVY vs {bks['WIEL-AGRI']['s2_ext_only_evy']:,.1f} extensive-only) and shed mid-term after steep hikes (DOLN-CONS +16.0% -> {bks['DOLN-CONS']['s2_evy_2027']:,.1f} EVY vs {bks['DOLN-CONS']['s2_ext_only_evy']:,.1f} extensive-only), whereas single-unit owner-operators (MALO-COLD -10.0%) show minimal intensive expansion.",
        f"3. Competing-risks subrogation CIF (Step 3): Lodz (LODZ-TRAN) experienced a surge in counterparty insolvency abandonments in 2024-2026. Single-event Kaplan-Meier treats insolvent abandonments as right-censored and inflates LODZ-TRAN recovery to {bks['LODZ-TRAN']['s3_km_pln']:,.0f} PLN/EVY (vs {bks['LODZ-TRAN']['s3_subrog_pln']:,.0f} CIF), falsely admitting it; closed-cases-only ignores pending 36-month statutory time-bar exits on slow cold-chain arbitration (MALO-COLD {bks['MALO-COLD']['s3_closed_only_pln']:,.0f} vs {bks['MALO-COLD']['s3_subrog_pln']:,.0f} CIF), inflating MALO-COLD into the top 3. Cause-specific Weibull and Aalen-Johansen CIF price both books accurately (F3 MAE {fal['f3_mae_rec_prob']['golden']:.4f}).",
    ]
    ws6.cell(22, 1, "Key Actuarial Notes & Governance Findings").font = F_SEC
    for idx, nt in enumerate(notes):
        rr = 23 + idx * 2
        ws6.merge_cells(start_row=rr, start_column=1, end_row=rr + 1, end_column=7)
        c = ws6.cell(rr, 1, nt); c.font = F_BODY; c.alignment = Alignment(wrap_text=True, vertical="top")
    _set_widths(ws6, [48, 28, 16, 20, 16, 20, 18])

    # Remove any legacy v3 files in golden/ so only v4 golden lives there!
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    for fn in os.listdir(GOLDEN_DIR):
        os.remove(os.path.join(GOLDEN_DIR, fn))

    xlsx_path = os.path.join(GOLDEN_DIR, "wisla_2027_fleet_capacity_allocation.xlsx")
    wb.save(xlsx_path)
    t_gold = "2026-12-31T14:22:18Z"
    postprocess.normalize_ooxml(
        xlsx_path, "Blanka Suchenek", "Blanka Suchenek", t_gold, t_gold,
        title="Wisla Transport Indemnity 2027 Commercial Fleet Capacity Allocation",
        excel=True, company="Wisla Transport Indemnity S.A.",
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        "wisla_2027_fleet_capacity_allocation.xlsx": dt.datetime(2026, 12, 31, 15, 22, 18, tzinfo=CET),
    })
    golden_zip = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(GOLDEN_DIR, golden_zip, zone="Europe/Warsaw")
    print(f"Built {xlsx_path} and {golden_zip}.")


if __name__ == "__main__":
    build_deliverables()
