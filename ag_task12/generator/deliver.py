#!/usr/bin/env python3
"""Build realistic analyst-grade golden workbook bsk_recovery_valuation_2027.xlsx and golden.zip for ag_task12 v3."""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

CET = ZoneInfo("Europe/Brussels")
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_XLSX = os.path.join(GOLDEN_DIR, "bsk_recovery_valuation_2027.xlsx")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

NAVY = "1B365D"
SLATE = "334E68"
SOFT_BG = "EEF2F7"
WHITE = "FFFFFF"
INK = "102A43"
MUTED = "486581"
RETAIN_BG = "E3F4EA"
RETAIN_FG = "155E37"
SELL_BG = "FBE9E7"
SELL_FG = "8E2424"
BORDER_HEX = "CBD5E1"

THIN_SIDE = Side(style="thin", color=BORDER_HEX)
MED_NAVY = Side(style="medium", color=NAVY)
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(top=Side(style="thin", color=NAVY), bottom=Side(style="double", color=NAVY), left=THIN_SIDE, right=THIN_SIDE)


def _hdr_style(ws, row_idx, n_cols):
    fill = PatternFill("solid", fgColor=NAVY)
    font = Font(name="Calibri", size=10, bold=True, color=WHITE)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center" if c > 2 else "left", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
    ws.row_dimensions[row_idx].height = 26


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w


def _page_setup(ws, freeze_cell="A5"):
    ws.freeze_panes = freeze_cell
    ws.sheet_view.showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _banner(ws, title, subtitle):
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color=MUTED)
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    books = fig["books"]
    fp = fig["fitted_params"]

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    wb = openpyxl.Workbook()

    # =========================================================================
    # Sheet 1: Executive_Summary (decision call + live linked summary + chart)
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    _banner(
        ws1,
        "Retain LUIK-MAAS, CHAR-SAMB, and GENT-LEIE; Sell ANTW-NOORD, LEUV-BRAB, BRUG-KUST, and NAMU-ARDE",
        "Brabant-Schelde Kredietbank NV | 2027 Distressed Installment-Credit Retain-or-Sell Valuation (as of 2026-12-31, Standard BSK-CRV-2027)",
    )
    ws1["A3"] = (
        "Recommendation: Retain LUIK-MAAS, CHAR-SAMB, and GENT-LEIE for in-house 2027 collections and execute the binding "
        "external portfolio sale for ANTW-NOORD, LEUV-BRAB, BRUG-KUST, and NAMU-ARDE; trailing cash, stock-allocated center "
        "budgets, and nominal ACTIVE guarantee flags reverse six of seven portfolio calls."
    )
    ws1["A3"].font = Font(name="Calibri", size=10, bold=True, color=INK)
    ws1["A3"].alignment = Alignment(wrap_text=True)
    ws1.merge_cells("A3:K3")
    ws1.row_dimensions[3].height = 30

    headers1 = [
        "Portfolio Code", "Regional Portfolio", "31 Dec 2026 Face (EUR)",
        "Step 1: Unsecured Cash (% face)", "Step 2: Servicing Cost (% face)",
        "Step 3: Guarantee Recovery (% face)", "Projected Net Recovery (% face)",
        "Binding External Bid (% face)", "Retain Hurdle (+2.50 pp)",
        "Margin vs Hurdle (pp)", "2027 Disposition",
    ]
    ws1.append([])
    for c, h in enumerate(headers1, 1):
        ws1.cell(row=5, column=c, value=h)
    _hdr_style(ws1, 5, len(headers1))

    for i, b in enumerate(order):
        r_es = 6 + i
        r_pv = 5 + i  # corresponding row on Portfolio_Valuation_2027
        ws1.cell(r_es, 1, f"=Portfolio_Valuation_2027!A{r_pv}")
        ws1.cell(r_es, 2, f"=Portfolio_Valuation_2027!B{r_pv}")
        ws1.cell(r_es, 3, f"=Portfolio_Valuation_2027!D{r_pv}")
        ws1.cell(r_es, 4, f"=Portfolio_Valuation_2027!E{r_pv}")
        ws1.cell(r_es, 5, f"=Portfolio_Valuation_2027!F{r_pv}")
        ws1.cell(r_es, 6, f"=Portfolio_Valuation_2027!G{r_pv}")
        ws1.cell(r_es, 7, f"=Portfolio_Valuation_2027!H{r_pv}")
        ws1.cell(r_es, 8, f"=Portfolio_Valuation_2027!K{r_pv}")
        ws1.cell(r_es, 9, f"=Portfolio_Valuation_2027!L{r_pv}")
        ws1.cell(r_es, 10, f"=Portfolio_Valuation_2027!M{r_pv}")
        ws1.cell(r_es, 11, f"=Portfolio_Valuation_2027!N{r_pv}")
        disp = books[b]["disposition"]
        for c in range(1, 12):
            cell = ws1.cell(r_es, c)
            cell.font = Font(name="Calibri", size=10, bold=(c in (1, 7, 11)), color=(RETAIN_FG if (c == 11 and disp == "Retain") else SELL_FG if c == 11 else INK))
            if c == 11:
                cell.fill = PatternFill("solid", fgColor=(RETAIN_BG if disp == "Retain" else SELL_BG))
                cell.alignment = Alignment(horizontal="center")
            elif i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor=SOFT_BG)
            cell.border = GRID_BORDER
            if c == 3:
                cell.number_format = "#,##0"
                cell.alignment = Alignment(horizontal="right")
            elif 4 <= c <= 10:
                cell.number_format = "+0.00;-0.00;0.00" if c == 10 else "0.00"
                cell.alignment = Alignment(horizontal="right")

    # Weighted & Total summary row
    r_tot = 13
    ws1.cell(r_tot, 1, "TOTAL / WTD")
    ws1.cell(r_tot, 2, "Seven Active Regional Portfolios")
    ws1.cell(r_tot, 3, "=SUM(C6:C12)")
    ws1.cell(r_tot, 4, "=SUMPRODUCT(C6:C12,D6:D12)/C13")
    ws1.cell(r_tot, 5, "=SUMPRODUCT(C6:C12,E6:E12)/C13")
    ws1.cell(r_tot, 6, "=SUMPRODUCT(C6:C12,F6:F12)/C13")
    ws1.cell(r_tot, 7, "=D13+F13-E13")
    ws1.cell(r_tot, 8, "=SUMPRODUCT(C6:C12,H6:H12)/C13")
    ws1.cell(r_tot, 9, "=H13+2.5")
    ws1.cell(r_tot, 10, "=G13-I13")
    ws1.cell(r_tot, 11, '=COUNTIF(K6:K12,"Retain")&" Retain / "&COUNTIF(K6:K12,"Sell")&" Sell"')
    for c in range(1, 12):
        cell = ws1.cell(r_tot, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        cell.border = TOTAL_BORDER
        if c == 3:
            cell.number_format = "#,##0"
            cell.alignment = Alignment(horizontal="right")
        elif 4 <= c <= 10:
            cell.number_format = "+0.00;-0.00;0.00" if c == 10 else "0.00"
            cell.alignment = Alignment(horizontal="right")
        elif c == 11:
            cell.alignment = Alignment(horizontal="center")

    # Compact KPI callout block below table
    ws1["A15"] = "Retained Portfolios (3): LUIK-MAAS, CHAR-SAMB, GENT-LEIE"
    ws1["A15"].font = Font(name="Calibri", size=10, bold=True, color=RETAIN_FG)
    ws1["A16"] = "Sold Portfolios (4): ANTW-NOORD, LEUV-BRAB, BRUG-KUST, NAMU-ARDE"
    ws1["A16"].font = Font(name="Calibri", size=10, bold=True, color=SELL_FG)
    ws1["A17"] = "Basis: BSK-CRV-2027 undiscounted Jan-Dec 2027 economic recovery (% of 31 Dec 2026 active face); Retain iff Net >= Binding Bid + 2.50 pp. Excludes DRAFT_2026 bids, RUNOFF-KEM, and non-collections branch/mortgage files."
    ws1["A17"].font = Font(name="Calibri", size=9, italic=True, color=MUTED)

    # Embedded openpyxl bar chart: Net Recovery vs Retain Hurdle across 7 portfolios
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "Projected 2027 Net Economic Recovery vs Retain Hurdle (% of Dec-2026 Face)"
    chart.y_axis.title = "% of 31 Dec 2026 Face Balance"
    chart.x_axis.title = "Regional Portfolio"
    chart.style = 10
    chart.width = 21
    chart.height = 10.5
    cats = Reference(ws1, min_col=1, min_row=6, max_row=12)
    net_ref = Reference(ws1, min_col=7, min_row=5, max_row=12)
    hrd_ref = Reference(ws1, min_col=9, min_row=5, max_row=12)
    chart.add_data(net_ref, titles_from_data=True)
    chart.add_data(hrd_ref, titles_from_data=True)
    chart.set_categories(cats)
    chart.series[0].graphicalProperties.solidFill = NAVY
    chart.series[1].graphicalProperties.solidFill = "C05621"
    chart.legend.position = "b"
    ws1.add_chart(chart, "A19")

    _set_widths(ws1, [15, 25, 19, 17, 17, 17, 18, 16, 16, 16, 18])
    _page_setup(ws1, "A6")

    # =========================================================================
    # Sheet 2: Portfolio_Valuation_2027 (full formula-driven Combine schedule)
    # =========================================================================
    ws2 = wb.create_sheet("Portfolio_Valuation_2027")
    _banner(
        ws2,
        "2027 Portfolio Economic Valuation Schedule (All Figures Linked from Steps 1 to 3)",
        "Identity per BSK-CRV-2027 Sec 1.2: Net Economic Recovery = Unsecured Cash + Guarantee Recovery - Servicing Cost (% of Dec-2026 face)",
    )
    ws2["A3"] = "Retain Spread Buffer (pp):"
    ws2["A3"].font = Font(name="Calibri", size=10, bold=True, color=INK)
    ws2["B3"] = fig["hurdle_buffer_pp"]
    ws2["B3"].number_format = "0.00"
    ws2["B3"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)

    headers2 = [
        "Portfolio Code", "Regional Portfolio", "Active Accounts", "31 Dec 2026 Face (EUR)",
        "Unsecured Cash (% face)", "Direct Servicing Cost (% face)", "Guarantee Recovery (% face)",
        "Projected Net Recovery (% face)", "Cross-Spec Low (% face)", "Cross-Spec High (% face)",
        "Binding Bid (% face)", "Retain Hurdle (% face)", "Margin vs Hurdle (pp)",
        "2027 Disposition", "Projected Net Value (EUR)", "Binding Sale Proceeds (EUR)",
    ]
    for c, h in enumerate(headers2, 1):
        ws2.cell(row=4, column=c, value=h)
    _hdr_style(ws2, 4, len(headers2))

    for i, b in enumerate(order):
        r = 5 + i
        rec = books[b]
        ws2.cell(r, 1, b)
        ws2.cell(r, 2, rec["book_name"])
        ws2.cell(r, 3, f"=S1_Cash_Reactivation!C{r}")
        ws2.cell(r, 4, f"=S1_Cash_Reactivation!D{r}")
        ws2.cell(r, 5, f"=S1_Cash_Reactivation!I{r}")
        ws2.cell(r, 6, f"=S2_Servicing_Turnover!J{r}")
        ws2.cell(r, 7, f"=S3_Guarantee_Staleness!H{r}")
        ws2.cell(r, 8, f"=E{r}+G{r}-F{r}")
        ws2.cell(r, 9, rec["net_band"][0])
        ws2.cell(r, 10, rec["net_band"][1])
        ws2.cell(r, 11, rec["external_bid_pct"])
        ws2.cell(r, 12, f"=K{r}+$B$3")
        ws2.cell(r, 13, f"=H{r}-L{r}")
        ws2.cell(r, 14, f'=IF(H{r}>=L{r},"Retain","Sell")')
        ws2.cell(r, 15, f"=D{r}*H{r}/100")
        ws2.cell(r, 16, f"=D{r}*K{r}/100")
        for c in range(1, 17):
            cell = ws2.cell(r, c)
            cell.font = Font(name="Calibri", size=10, bold=(c in (1, 8, 14)), color=INK)
            cell.border = GRID_BORDER
            if i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor=SOFT_BG)
            if c == 3:
                cell.number_format = "#,##0"
            elif c in (4, 15, 16):
                cell.number_format = "#,##0.00"
            elif 5 <= c <= 13:
                cell.number_format = "+0.00;-0.00;0.00" if c == 13 else "0.00"
            elif c == 14:
                cell.alignment = Alignment(horizontal="center")

    r_t2 = 12
    ws2.cell(r_t2, 1, "TOTAL / WTD")
    ws2.cell(r_t2, 2, "Active 2027 Sale Scope")
    ws2.cell(r_t2, 3, "=SUM(C5:C11)")
    ws2.cell(r_t2, 4, "=SUM(D5:D11)")
    ws2.cell(r_t2, 5, "=SUMPRODUCT(D5:D11,E5:E11)/D12")
    ws2.cell(r_t2, 6, "=SUMPRODUCT(D5:D11,F5:F11)/D12")
    ws2.cell(r_t2, 7, "=SUMPRODUCT(D5:D11,G5:G11)/D12")
    ws2.cell(r_t2, 8, "=E12+G12-F12")
    ws2.cell(r_t2, 9, "=SUMPRODUCT(D5:D11,I5:I11)/D12")
    ws2.cell(r_t2, 10, "=SUMPRODUCT(D5:D11,J5:J11)/D12")
    ws2.cell(r_t2, 11, "=SUMPRODUCT(D5:D11,K5:K11)/D12")
    ws2.cell(r_t2, 12, "=K12+$B$3")
    ws2.cell(r_t2, 13, "=H12-L12")
    ws2.cell(r_t2, 14, '=COUNTIF(N5:N11,"Retain")&" Retain / "&COUNTIF(N5:N11,"Sell")&" Sell"')
    ws2.cell(r_t2, 15, "=SUM(O5:O11)")
    ws2.cell(r_t2, 16, "=SUM(P5:P11)")
    for c in range(1, 17):
        cell = ws2.cell(r_t2, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        cell.border = TOTAL_BORDER
        if c == 3:
            cell.number_format = "#,##0"
        elif c in (4, 15, 16):
            cell.number_format = "#,##0.00"
        elif 5 <= c <= 13:
            cell.number_format = "+0.00;-0.00;0.00" if c == 13 else "0.00"

    _set_widths(ws2, [15, 25, 14, 18, 16, 16, 16, 16, 14, 14, 14, 14, 15, 16, 19, 19])
    _page_setup(ws2, "A5")

    # =========================================================================
    # Sheet 3: S1_Cash_Reactivation (Independent Step 1 schedule)
    # =========================================================================
    ws3 = wb.create_sheet("S1_Cash_Reactivation")
    _banner(
        ws3,
        "Independent Step 1: Projected 2027 External Unsecured Borrower Cash Collections",
        "Fitted blindly on 111,543 deduplicated 2024-2026 account-month payment records; non-monotonic silence-duration x seasonal rollout",
    )
    headers3 = [
        "Portfolio Code", "Regional Portfolio", "Active Accounts", "31 Dec 2026 Face (EUR)",
        "Salaried Share (%)", "Dec-2026 Dormant d>=6 (%)", "Dec-2026 Peak-Window d=6..15 (%)",
        "2026 Trailing Cash (% face)", "Projected 2027 Cash (% face)", "Band Low (% face)",
        "Band High (% face)", "Projected 2027 Cash (EUR)", "Rigorous Active-Only (% face)",
    ]
    for c, h in enumerate(headers3, 1):
        ws3.cell(row=4, column=c, value=h)
    _hdr_style(ws3, 4, len(headers3))

    for i, b in enumerate(order):
        r = 5 + i
        rec = books[b]
        ws3.cell(r, 1, b)
        ws3.cell(r, 2, rec["book_name"])
        ws3.cell(r, 3, rec["active_accounts"])
        ws3.cell(r, 4, rec["face_balance_eur"])
        ws3.cell(r, 5, rec["salaried_share_pct"])
        ws3.cell(r, 6, rec["dormant_share_dec26_pct"])
        ws3.cell(r, 7, rec["fresh_dormant_6_15_pct"])
        ws3.cell(r, 8, rec["trailing_2026_cash_pct"])
        ws3.cell(r, 9, rec["s1_cash_exact"])
        ws3.cell(r, 10, rec["s1_band"][0])
        ws3.cell(r, 11, rec["s1_band"][1])
        ws3.cell(r, 12, f"=D{r}*I{r}/100")
        ws3.cell(r, 13, rec["rigorous_s1_pct"])
        for c in range(1, 14):
            cell = ws3.cell(r, c)
            cell.font = Font(name="Calibri", size=10, bold=(c in (1, 9)), color=INK)
            cell.border = GRID_BORDER
            if i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor=SOFT_BG)
            if c == 3:
                cell.number_format = "#,##0"
            elif c in (4, 12):
                cell.number_format = "#,##0.00"
            elif c >= 5:
                cell.number_format = "0.00"

    ws3.cell(12, 1, "TOTAL / WTD")
    ws3.cell(12, 2, "Seven Active Portfolios")
    ws3.cell(12, 3, "=SUM(C5:C11)")
    ws3.cell(12, 4, "=SUM(D5:D11)")
    ws3.cell(12, 8, "=SUMPRODUCT(D5:D11,H5:H11)/D12")
    ws3.cell(12, 9, "=SUMPRODUCT(D5:D11,I5:I11)/D12")
    ws3.cell(12, 12, "=SUM(L5:L11)")
    ws3.cell(12, 13, "=SUMPRODUCT(D5:D11,M5:M11)/D12")
    for c in range(1, 14):
        cell = ws3.cell(12, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        cell.border = TOTAL_BORDER
        if c == 3:
            cell.number_format = "#,##0"
        elif c in (4, 12):
            cell.number_format = "#,##0.00"
        elif c in (8, 9, 13):
            cell.number_format = "0.00"

    # Fitted S1 parameters table
    ws3["A15"] = "Fitted Step 1 Reactivation Hazard Parameters (2024-2026 Tape)"
    ws3["A15"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    s1p = fp["s1"]
    param_rows = [
        ("Peak silence duration (months)", round(s1p["peak_d"], 2)),
        ("Log-duration width", round(s1p["log_w"], 4)),
        ("Salaried peak base monthly hazard", round(s1p["b_sal"], 4)),
        ("Self-employed peak base monthly hazard", round(s1p["b_self"], 4)),
        ("Residual deep-silence monthly floor", round(s1p["floor"], 4)),
        ("Active payer mean payment (% face)", round(100.0 * s1p["act_mu"], 2)),
        ("Dormant reactivation lump-sum (% face)", round(100.0 * s1p["react_mu"], 2)),
    ]
    for idx, (lbl, val) in enumerate(param_rows, 16):
        ws3.cell(idx, 1, lbl).font = Font(name="Calibri", size=10, color=INK)
        ws3.cell(idx, 2, val).font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        ws3.cell(idx, 2).number_format = "0.0000" if isinstance(val, float) and val < 1 else "0.00"

    _set_widths(ws3, [16, 25, 14, 18, 15, 18, 20, 17, 17, 14, 14, 18, 19])
    _page_setup(ws3, "A5")

    # =========================================================================
    # Sheet 4: S2_Servicing_Turnover (Independent Step 2 schedule with live cost formulas)
    # =========================================================================
    ws4 = wb.create_sheet("S2_Servicing_Turnover")
    _banner(
        ws4,
        "Independent Step 2: Projected 2027 Direct Servicing & Legal Handling Costs",
        "Fitted blindly via relative-error NNLS on 144 shared cost-center GL rows (4 centers x 36 months incl. RUNOFF-KEM) and 226,581 workflow events",
    )
    # Parameter block in rows 15-18 so main table rows 5-11 align identically with Sheet 2!
    s2p = fp["s2_eur_per_unit"]
    ws4["A15"] = "Fitted Unit Cost Rates (EUR per activity unit)"
    ws4["A15"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    s2_rates = [
        ("Open account-month (EUR)", s2p["open_account_month"]),
        ("New legal-notice entry (EUR)", s2p["legal_notice"]),
        ("Broken-promise follow-up (EUR)", s2p["broken_promise"]),
        ("Handler / panel handoff (EUR)", s2p["handler_handoff"]),
    ]
    for idx, (lbl, val) in enumerate(s2_rates, 16):
        ws4.cell(idx, 1, lbl).font = Font(name="Calibri", size=10, color=INK)
        ws4.cell(idx, 2, val).font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        ws4.cell(idx, 2).number_format = "#,##0.00"

    headers4 = [
        "Portfolio Code", "Cost Center", "31 Dec 2026 Face (EUR)",
        "2027 Stock (acct-mo)", "2027 Legal Notices", "2027 Broken Promises",
        "2027 Panel Handoffs", "Projected 2027 Cost (EUR)", "Finance 2026 Stock-Alloc (EUR)",
        "Projected 2027 Cost (% face)", "Band Low (% face)", "Band High (% face)",
        "Stock-Only OLS (% face)",
    ]
    for c, h in enumerate(headers4, 1):
        ws4.cell(row=4, column=c, value=h)
    _hdr_style(ws4, 4, len(headers4))

    for i, b in enumerate(order):
        r = 5 + i
        rec = books[b]
        ws4.cell(r, 1, b)
        ws4.cell(r, 2, rec["cost_center"])
        ws4.cell(r, 3, f"=S1_Cash_Reactivation!D{r}")
        ws4.cell(r, 4, rec["s2_stock_2027"])
        ws4.cell(r, 5, rec["s2_legal_2027"])
        ws4.cell(r, 6, rec["s2_break_2027"])
        ws4.cell(r, 7, rec["s2_xfer_2027"])
        ws4.cell(r, 8, f"=D{r}*$B$16+E{r}*$B$17+F{r}*$B$18+G{r}*$B$19")
        ws4.cell(r, 9, rec["finance_alloc_2026_eur"])
        ws4.cell(r, 10, f"=100*H{r}/C{r}")
        ws4.cell(r, 11, rec["s2_band"][0])
        ws4.cell(r, 12, rec["s2_band"][1])
        ws4.cell(r, 13, rec["rigorous_s2_pct"])
        for c in range(1, 14):
            cell = ws4.cell(r, c)
            cell.font = Font(name="Calibri", size=10, bold=(c in (1, 10)), color=INK)
            cell.border = GRID_BORDER
            if i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor=SOFT_BG)
            if 4 <= c <= 7:
                cell.number_format = "#,##0"
            elif c in (3, 8, 9):
                cell.number_format = "#,##0.00"
            elif c >= 10:
                cell.number_format = "0.00"

    ws4.cell(12, 1, "TOTAL / WTD")
    ws4.cell(12, 2, "4 Shared Centers")
    ws4.cell(12, 3, "=SUM(C5:C11)")
    ws4.cell(12, 4, "=SUM(D5:D11)")
    ws4.cell(12, 5, "=SUM(E5:E11)")
    ws4.cell(12, 6, "=SUM(F5:F11)")
    ws4.cell(12, 7, "=SUM(G5:G11)")
    ws4.cell(12, 8, "=SUM(H5:H11)")
    ws4.cell(12, 9, "=SUM(I5:I11)")
    ws4.cell(12, 10, "=100*H12/C12")
    ws4.cell(12, 13, "=SUMPRODUCT(C5:C11,M5:M11)/C12")
    for c in range(1, 14):
        cell = ws4.cell(12, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        cell.border = TOTAL_BORDER
        if 4 <= c <= 7:
            cell.number_format = "#,##0"
        elif c in (3, 8, 9):
            cell.number_format = "#,##0.00"
        elif c in (10, 13):
            cell.number_format = "0.00"

    _set_widths(ws4, [15, 16, 18, 16, 15, 16, 16, 19, 20, 18, 14, 14, 17])
    _page_setup(ws4, "A5")

    # =========================================================================
    # Sheet 5: S3_Guarantee_Staleness (Independent Step 3 schedule)
    # =========================================================================
    ws5 = wb.create_sheet("S3_Guarantee_Staleness")
    _banner(
        ws5,
        "Independent Step 3: Projected 2027 Third-Party Credit-Guarantee Recoveries",
        "Continuous two-regime interval-censored survival fitted on 6,800 periodic reviews (July 2025 break) and 2,400 formal claims",
    )
    headers5 = [
        "Portfolio Code", "Regional Portfolio", "31 Dec 2026 Face (EUR)",
        "Cached ACTIVE Share (%)", "Mean Cert Staleness Dec-26 (mo)", "Nominal Cover Cap (% face)",
        "Direct Nominal Payout (% face)", "Projected 2027 Guarantee (% face)",
        "Band Low (% face)", "Band High (% face)", "Projected 2027 Payout (EUR)",
        "Raw Review-Lapse (% face)",
    ]
    for c, h in enumerate(headers5, 1):
        ws5.cell(row=4, column=c, value=h)
    _hdr_style(ws5, 4, len(headers5))

    for i, b in enumerate(order):
        r = 5 + i
        rec = books[b]
        ws5.cell(r, 1, b)
        ws5.cell(r, 2, rec["book_name"])
        ws5.cell(r, 3, f"=S1_Cash_Reactivation!D{r}")
        ws5.cell(r, 4, rec["s3_active_share_pct"])
        ws5.cell(r, 5, rec["s3_mean_staleness_mo"])
        ws5.cell(r, 6, rec["s3_nom_cap_pct"])
        ws5.cell(r, 7, rec["direct_s3_pct"])
        ws5.cell(r, 8, rec["s3_guar_exact"])
        ws5.cell(r, 9, rec["s3_band"][0])
        ws5.cell(r, 10, rec["s3_band"][1])
        ws5.cell(r, 11, f"=C{r}*H{r}/100")
        ws5.cell(r, 12, rec["rigorous_s3_pct"])
        for c in range(1, 13):
            cell = ws5.cell(r, c)
            cell.font = Font(name="Calibri", size=10, bold=(c in (1, 8)), color=INK)
            cell.border = GRID_BORDER
            if i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor=SOFT_BG)
            if c in (3, 11):
                cell.number_format = "#,##0.00"
            elif c >= 4:
                cell.number_format = "0.00"

    ws5.cell(12, 1, "TOTAL / WTD")
    ws5.cell(12, 2, "Seven Active Portfolios")
    ws5.cell(12, 3, "=SUM(C5:C11)")
    ws5.cell(12, 7, "=SUMPRODUCT(C5:C11,G5:G11)/C12")
    ws5.cell(12, 8, "=SUMPRODUCT(C5:C11,H5:H11)/C12")
    ws5.cell(12, 11, "=SUM(K5:K11)")
    ws5.cell(12, 12, "=SUMPRODUCT(C5:C11,L5:L11)/C12")
    for c in range(1, 13):
        cell = ws5.cell(12, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        cell.border = TOTAL_BORDER
        if c in (3, 11):
            cell.number_format = "#,##0.00"
        elif c in (7, 8, 12):
            cell.number_format = "0.00"

    ws5["A15"] = "Fitted Scheme Monthly Lapse Hazards (Pre vs Post July 2025)"
    ws5["A15"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    ws5.cell(16, 1, "Guarantor Scheme"); ws5.cell(16, 2, "Pre-Jul-2025 Hazard (/mo)"); ws5.cell(16, 3, "Post-Jul-2025 Hazard (/mo)")
    _hdr_style(ws5, 16, 3)
    s3p = fp["s3"]
    for idx, sc in enumerate(("VLAIO-KMO", "SOWALFIN-REG", "FED-GARANTIE"), 17):
        ws5.cell(idx, 1, sc).border = GRID_BORDER
        ws5.cell(idx, 2, s3p["lam_pre"][sc]).border = GRID_BORDER
        ws5.cell(idx, 3, s3p["lam_post"][sc]).border = GRID_BORDER
        ws5.cell(idx, 2).number_format = "0.0000"
        ws5.cell(idx, 3).number_format = "0.0000"
    ws5.cell(21, 1, "Approved Claim Payout Severity (% of cap)").font = Font(name="Calibri", size=10, color=INK)
    ws5.cell(21, 2, s3p["payout_severity_pct"]).font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws5.cell(21, 2).number_format = "0.00"

    _set_widths(ws5, [15, 25, 18, 17, 20, 17, 18, 18, 14, 14, 18, 18])
    _page_setup(ws5, "A5")

    # =========================================================================
    # Sheet 6: Falsification_2026 (Native-unit 2026 validation + Stump Lattice)
    # =========================================================================
    ws6 = wb.create_sheet("Falsification_2026")
    _banner(
        ws6,
        "2026 Native-Unit Falsification Diagnostics & Independent Stump Lattice",
        "Zero 2027 outcomes observed; every competing shortcut is refuted on held-out 2026 book cash (F1), 2026 center GL invoices (F2), and 2026 claim approvals (F3)",
    )
    fal = fig["falsification"]
    headers6 = [
        "Valuation Route", "F1: 2026 Cash MAE (pp)", "F2: 2026 GL Holdout MAPE (%)",
        "F3: 2026 Claim Approval RMSE (pp)", "Composite Error Ratio (x Golden)", "Books Misclassified (of 7)",
    ]
    for c, h in enumerate(headers6, 1):
        ws6.cell(row=4, column=c, value=h)
    _hdr_style(ws6, 4, len(headers6))

    gold_calls = {b: books[b]["disposition"] for b in order}
    route_meta = [
        ("golden", "Golden (Silence-Duration + Workflow-Turnover + Interval-Censored)"),
        ("ofs", "One-Fact Shortcuts (Flat Silent + Total Events + Post-Break Flat Lapse)"),
        ("direct", "Direct Official (Trailing-12m Cash + Finance Stock Budget + Nominal ACTIVE)"),
        ("cutoff", "Cutoff Heuristic (d<=18 Flat + High-Cost Center Surcharge + <12m Cert Cutoff)"),
        ("rigorous", "Rigorous Standard (Active-Only Markov + Stock OLS + Raw Scheme Lapse)"),
        ("over", "Over-Correction (Peak Rate on All Dormant + Stressed Cost + Flat 14% Survival)"),
    ]
    for idx, (rk, rlbl) in enumerate(route_meta, 5):
        rmap = "ofs_all" if rk == "ofs" else ("generous" if rk == "over" else rk)
        wrong_n = sum(1 for b in order if fig["routes"][rmap]["calls"][b] != gold_calls[b])
        ws6.cell(idx, 1, rlbl)
        ws6.cell(idx, 2, fal["f1_mae_pp"][rk])
        ws6.cell(idx, 3, fal["f2_mape_pct"][rk])
        ws6.cell(idx, 4, fal["f3_rmse_pp"][rk])
        ws6.cell(idx, 5, f"=(B{idx}/$B$5+C{idx}/$C$5+D{idx}/$D$5)/3")
        ws6.cell(idx, 6, wrong_n)
        for c in range(1, 7):
            cell = ws6.cell(idx, c)
            cell.font = Font(name="Calibri", size=10, bold=(idx == 5), color=INK)
            cell.border = GRID_BORDER
            if c in (2, 3, 4, 5):
                cell.number_format = "0.00"
            elif c == 6:
                cell.number_format = "0"
                cell.alignment = Alignment(horizontal="center")

    # Lattice table
    ws6["A13"] = "Independent Stump Drop Lattice (Net Economic Recovery % face and Misclassified Books)"
    ws6["A13"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    lat_hdr = ["Steps Omitted"] + order + ["Wrong Calls"]
    for c, h in enumerate(lat_hdr, 1):
        ws6.cell(14, c, h)
    _hdr_style(ws6, 14, len(lat_hdr))
    for idx, lk in enumerate(("none", "S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"), 15):
        lrec = fig["lattice"][lk]
        ws6.cell(idx, 1, "None (Golden)" if lk == "none" else f"Drop {lk}")
        wrong_n = sum(1 for b in order if lrec["calls"][b] != gold_calls[b])
        for j, b in enumerate(order, 2):
            ws6.cell(idx, j, lrec["net"][b]).number_format = "0.00"
        ws6.cell(idx, 9, wrong_n).number_format = "0"
        for c in range(1, 10):
            ws6.cell(idx, c).border = GRID_BORDER
            ws6.cell(idx, c).font = Font(name="Calibri", size=10, bold=(lk == "none"), color=INK)

    _set_widths(ws6, [52, 16, 16, 16, 16, 16, 14, 14, 14])
    _page_setup(ws6, "A5")

    # =========================================================================
    # Sheet 7: Sensitivity_Variants (expanded blind cross-spec variants + 6 +/-10% shocks)
    # =========================================================================
    ws7 = wb.create_sheet("Sensitivity_Variants")
    nv = fig["n_variants"]
    nc = fig["cartesian"]["n_combos"]
    _banner(
        ws7,
        f"Cross-Specification Variant Battery ({nv} Blind Variants) & +/-10% Perturbation Check",
        f"All {nv} blind variants, all {nc} Cartesian combinations, and all 6 +/-10% component perturbations preserve the exact seven-portfolio Retain-vs-Sell call",
    )
    headers7 = ["Specification Variant"] + [f"{b} Net (%)" for b in order] + ["Retain Count", "Call Flips vs Golden"]
    for c, h in enumerate(headers7, 1):
        ws7.cell(4, c, h)
    _hdr_style(ws7, 4, len(headers7))

    row_i = 5
    # Golden baseline row first
    ws7.cell(row_i, 1, "Golden Baseline (Log-normal S1 + Rel-NLS S2 + Review-MLE S3)")
    for j, b in enumerate(order, 2):
        ws7.cell(row_i, j, books[b]["net_recovery_pct"]).number_format = "0.00"
    ws7.cell(row_i, 9, 3)
    ws7.cell(row_i, 10, 0)
    for c in range(1, 11):
        ws7.cell(row_i, c).border = GRID_BORDER
        ws7.cell(row_i, c).font = Font(name="Calibri", size=10, bold=True, color=NAVY)

    for vk, vrec in fig["variants"].items():
        row_i += 1
        flips = sum(1 for b in order if vrec["calls"][b] != gold_calls[b])
        n_ret = sum(1 for b in order if vrec["calls"][b] == "Retain")
        ws7.cell(row_i, 1, vk)
        for j, b in enumerate(order, 2):
            ws7.cell(row_i, j, vrec["net"][b]).number_format = "0.00"
        ws7.cell(row_i, 9, n_ret)
        ws7.cell(row_i, 10, flips)
        for c in range(1, 11):
            ws7.cell(row_i, c).border = GRID_BORDER
            ws7.cell(row_i, c).font = Font(name="Calibri", size=10, color=INK)

    row_i += 1
    ws7.cell(row_i, 1, f"TOTAL FLIPS ACROSS ALL {nv} BLIND VARIANTS")
    ws7.cell(row_i, 10, f"=SUM(J6:J{row_i - 1})")
    for c in range(1, 11):
        ws7.cell(row_i, c).border = TOTAL_BORDER
        ws7.cell(row_i, c).font = Font(name="Calibri", size=10, bold=True, color=NAVY)

    _set_widths(ws7, [48, 13, 13, 13, 13, 13, 13, 13, 13, 18])
    _page_setup(ws7, "A5")

    wb.save(GOLDEN_XLSX)
    postprocess.normalize_ooxml(
        GOLDEN_XLSX,
        creator="Martine Martens",
        last_by="Martine Martens",
        company="Brabant-Schelde Kredietbank NV",
        created="2027-01-04T09:15:00Z",
        modified="2027-01-04T15:30:00Z",
        excel=True,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        "bsk_recovery_valuation_2027.xlsx": dt.datetime(2027, 1, 4, 16, 30, 12, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Brussels")
    print(f"Built {GOLDEN_XLSX} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
