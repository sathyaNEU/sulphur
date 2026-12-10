#!/usr/bin/env python3
"""Generate both golden deliverables for ag_task12 v4 under ag_task12/golden/ and bundle golden.zip.

Deliverables (requested by type in prompt.txt):
  1. waitemata_sme_expansion_2027.xlsx: Linked 7-tab NZ IFRS 9 credit valuation model with live formulas,
     frozen headers, print setup, native bar chart, and authentic Waitemata Mutual Bank credit-committee prose.
  2. waitemata_flagship_credit_decision_2027.pptx: 5-slide widescreen executive briefing opening on the
     recommended WAIK-DAIRY NZD 120.0M flagship allocation on Slide 1, with finding-sentence titles,
     comparative charts, clean tables, and source/page-number footer strips.

Both files pass through postprocess.normalize_ooxml / normalize_pptx with distinct NZDT timestamps
and are zipped deterministically into ag_task12/golden.zip.
"""
import datetime as dt
import io
import json
import os
import shutil
import sys
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "waitemata_sme_expansion_2027.xlsx"
PPTX_NAME = "waitemata_flagship_credit_decision_2027.pptx"
ORG = "Waitemata Mutual Bank Ltd"
NZDT = ZoneInfo("Pacific/Auckland")

NAVY = "1B365D"
SLATE = "345270"
TEAL = "1E6F73"
AWARD_BG = "D9EFE3"
DEFER_BG = "F3F4F6"
SUBTOTAL = "E6EEF6"
BORDER_THIN = Side(style="thin", color="C5CFD9")
BORDER_MED = Side(style="medium", color=NAVY)
BORDER = Border(left=BORDER_THIN, right=BORDER_THIN, top=BORDER_THIN, bottom=BORDER_THIN)
TOT_BORDER = Border(top=BORDER_THIN, bottom=BORDER_MED, left=BORDER_THIN, right=BORDER_THIN)


def _setup_sheet(ws, title, sub, freeze_cell="A5"):
    ws.views.sheetView[0].showGridLines = True
    ws.freeze_panes = freeze_cell
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.cell(1, 1, title).font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws.cell(2, 1, sub).font = Font(name="Calibri", size=10, italic=True, color="4A5568")
    ws.row_dimensions[1].height = 22
    ws.row_dimensions[2].height = 17


def _hdr(ws, row, headers, widths=None, color=NAVY):
    ws.row_dimensions[row].height = 24
    for ci, h in enumerate(headers, start=1):
        c = ws.cell(row, ci, h)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=color)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
        if widths:
            ws.column_dimensions[get_column_letter(ci)].width = widths[ci - 1]


def _write_xlsx(fig):
    wb = openpyxl.Workbook()
    order = fig["ranked_books"]
    books = fig["books"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    ctrl = fig["controls"]
    winner = fig["call_winner"]
    others = [b for b in order if b != winner]

    # ------------------------------------------------------------------
    # TAB 1: Allocation_Recommendation (opens directly on one-sentence call)
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Allocation_Recommendation"
    _setup_sheet(
        ws1,
        "Waitemata Mutual Bank Ltd: 2027 Flagship Regional SME Expansion Recommendation",
        "Indivisible NZD 120.0M Primary Revolving-Limit Allocation | Policy WMB-CAP-2027 | Valuation As of 31 December 2026",
        freeze_cell="A6",
    )
    call_cell = ws1.cell(
        3, 1,
        f"Recommendation: Allocate Waitemata Mutual Bank's entire NZD 120.0M 2027 flagship SME revolving credit-line expansion to "
        f"{winner} ({books[winner]['book_name']}), deferring {', '.join(others[:-1])}, and {others[-1]} and rejecting holding funds unallocated.",
    )
    call_cell.font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    ws1.row_dimensions[3].height = 22

    hdr1 = [
        "Rank", "Book Code", "Regional SME Book", "2027 Spread (bps)", "Pre-ECL Margin (%)",
        "2027 Taker PD (%)", "2027 Obligor EAD (%)", "2027 Post-Buyout LGD (%)",
        "2027 ECL Rate (%)", "Net Margin (%)", "Net Return (NZD M)", "2027 Committee Action",
    ]
    _hdr(ws1, 5, hdr1, [7, 14, 30, 17, 17, 17, 19, 21, 16, 15, 18, 22])

    for i, bk in enumerate(order):
        r = 6 + i
        src_r = 5 + i
        b = books[bk]
        ws1.cell(r, 1, f"=RANK(K{r},$K$6:$K$11)").number_format = "0"
        ws1.cell(r, 2, bk).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 3, b["book_name"])
        ws1.cell(r, 4, f"='Flagship_Allocation_2027'!D{src_r}").number_format = "0.0"
        ws1.cell(r, 5, f"='Flagship_Allocation_2027'!E{src_r}").number_format = "0.00"
        ws1.cell(r, 6, f"='Flagship_Allocation_2027'!F{src_r}").number_format = "0.00"
        ws1.cell(r, 7, f"='Flagship_Allocation_2027'!G{src_r}").number_format = "0.00"
        ws1.cell(r, 8, f"='Flagship_Allocation_2027'!H{src_r}").number_format = "0.00"
        ws1.cell(r, 9, f"='Flagship_Allocation_2027'!I{src_r}").number_format = "0.00"
        ws1.cell(r, 10, f"='Flagship_Allocation_2027'!J{src_r}").number_format = "0.00"
        ws1.cell(r, 11, f"='Flagship_Allocation_2027'!K{src_r}").number_format = "0.000"
        ws1.cell(r, 11).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 12, f'=IF(AND(K{r}=MAX($K$6:$K$11),K{r}>0),"Award NZD 120.0M","Defer")')
        fill_c = AWARD_BG if i == 0 else DEFER_BG
        for ci in range(1, 13):
            ws1.cell(r, ci).border = BORDER
            if ci in (1, 2, 11, 12):
                ws1.cell(r, ci).fill = PatternFill("solid", fgColor=fill_c)
            if i == 0 and ci in (2, 11, 12):
                ws1.cell(r, ci).font = Font(name="Calibri", size=10, bold=True, color=NAVY)

    ws1.cell(13, 3, "Committee Allocation Summary").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    ws1.row_dimensions[14].height = 22
    for ci, h in [(3, "Metric"), (4, "Value"), (5, "Units"), (6, "Policy Reference / Basis")]:
        c = ws1.cell(14, ci, h)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=SLATE)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
    ws1.merge_cells("F14:G14")
    ws1.cell(14, 7).border = BORDER
    ws1.cell(14, 7).fill = PatternFill("solid", fgColor=SLATE)

    sum_items = [
        ("Recommended Flagship Book", '=INDEX(B6:B11,MATCH(MAX(K6:K11),K6:K11,0))', "Book Code", "Single indivisible NZD 120.0M award (WMB-CAP-2027 Sec 1.1)", "@"),
        ("Awarded Primary Limit Envelope", "=IF(MAX(K6:K11)>0,120,0)", "NZD M", "Hold at NZD 0.0M only if all six binding books project <= 0", "0.0"),
        ("Top-Ranked 2027 Net Return", "=MAX(K6:K11)", "NZD M", "Pre-tax NZ IFRS 9 net risk-adjusted return on NZD 120.0M limit", "0.000"),
        ("Runner-Up 2027 Net Return", "=LARGE(K6:K11,2)", "NZD M", "Second-highest binding 2027 regional expansion proposal", "0.000"),
        ("Lead Over Runner-Up", "=MAX(K6:K11)-LARGE(K6:K11,2)", "NZD M", "Lead holds across alternative PD, EAD, and LGD estimators", "0.000"),
        ("Hold Unallocated Option", 0.0, "NZD M", "Rejected because WAIK-DAIRY exceeds the NZD 0.0M hurdle", "0.000"),
    ]
    for idx, (m_lbl, formula, unit, note, nfmt) in enumerate(sum_items):
        rr = 15 + idx
        ws1.row_dimensions[rr].height = 24
        ws1.cell(rr, 3, m_lbl).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 3).alignment = Alignment(vertical="center")
        c_v = ws1.cell(rr, 4, formula)
        c_v.number_format = nfmt
        c_v.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        c_v.alignment = Alignment(horizontal="right", vertical="center")
        ws1.cell(rr, 5, unit).alignment = Alignment(horizontal="center", vertical="center")
        ws1.merge_cells(start_row=rr, start_column=6, end_row=rr, end_column=7)
        c_n = ws1.cell(rr, 6, note)
        c_n.alignment = Alignment(wrap_text=True, vertical="center")
        for ci in range(3, 8):
            ws1.cell(rr, ci).border = BORDER

    chart1 = BarChart()
    chart1.type = "col"
    chart1.title = "Projected 2027 Net Risk-Adjusted Return by Regional Book (NZD M)"
    chart1.y_axis.title = "Net Return (NZD M)"
    chart1.x_axis.title = "Regional SME Book"
    chart1.add_data(Reference(ws1, min_col=11, min_row=5, max_row=11), titles_from_data=True)
    chart1.set_categories(Reference(ws1, min_col=2, min_row=6, max_row=11))
    chart1.legend = None
    chart1.width = 16.0
    chart1.height = 9.0
    ws1.add_chart(chart1, "I13")

    # ------------------------------------------------------------------
    # TAB 2: Flagship_Allocation_2027 (live NZ IFRS 9 valuation model)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Flagship_Allocation_2027")
    _setup_sheet(
        ws2,
        "2027 Flagship Capital Allocation Model (NZ IFRS 9 Net Risk-Adjusted Return)",
        "Links independent 2027 Taker PD, Obligor EAD Multiple, and Post-Buyout LGD schedules into Policy WMB-CAP-2027 Net Return",
        freeze_cell="A5",
    )
    hdr2 = [
        "Proposal ID", "Book Code", "Regional Book", "2027 Spread (bps)", "Pre-ECL Margin (%)",
        "Taker PD (%)", "Obligor EAD (%)", "Post-Buyout LGD (%)",
        "ECL Rate (%)", "Net Margin (%)", "Net Return (NZD M)", "Gap vs #1 (NZD M)", "Allocation",
    ]
    _hdr(ws2, 4, hdr2, [14, 14, 29, 17, 17, 15, 16, 19, 14, 15, 18, 17, 16])
    ws2.cell(12, 3, "Capital Envelope (NZD M)").font = Font(name="Calibri", size=10, bold=True)
    ws2.cell(12, 4, 120.0).number_format = "0.0"

    for i, bk in enumerate(order):
        r = 5 + i
        b = books[bk]
        ws2.cell(r, 1, b["proposal_id"])
        ws2.cell(r, 2, bk).font = Font(name="Calibri", size=10, bold=True)
        ws2.cell(r, 3, b["book_name"])
        ws2.cell(r, 4, b["offer_spread_2027_bps"]).number_format = "0.0"
        ws2.cell(r, 5, b["pre_ecl_margin_pct"]).number_format = "0.00"
        ws2.cell(r, 6, f"='Taker_PD_Model'!F{r}").number_format = "0.00"
        ws2.cell(r, 7, f"='Obligor_EAD_Model'!G{r}").number_format = "0.00"
        ws2.cell(r, 8, f"='Post_Buyout_LGD_Model'!G{r}").number_format = "0.00"
        ws2.cell(r, 9, f"=F{r}*(G{r}/100)*(H{r}/100)").number_format = "0.00"
        ws2.cell(r, 10, f"=E{r}-I{r}").number_format = "0.00"
        ws2.cell(r, 11, f"=$D$12*J{r}/100").number_format = "0.000"
        ws2.cell(r, 12, f"=K{r}-MAX($K$5:$K$10)").number_format = "0.000"
        ws2.cell(r, 13, f'=IF(AND(K{r}=MAX($K$5:$K$10),K{r}>0),"AWARD","DEFER")')
        for ci in range(1, 14):
            ws2.cell(r, ci).border = BORDER

    # ------------------------------------------------------------------
    # TAB 3: Taker_PD_Model
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Taker_PD_Model")
    _setup_sheet(
        ws3,
        "2027 Marginal 12-Month Taker Default Rate Schedule",
        "Joint bivariate probit offer-acceptance and default model fitted on 36,000 deduplicated 2021-2025 SME credit offers",
        freeze_cell="A5",
    )
    hdr3 = [
        "Book Code", "Regional Book", "2027 Spread (bps)", "Hist Offered PD (%)",
        "Hist Taker PD (%)", "2027 Taker PD (%)", "IMR Logit Sensitivity (%)",
        "Quadratic Spread Logit (%)", "Raw-Rate Scorecard (%)", "Shift vs Scorecard (pp)",
    ]
    _hdr(ws3, 4, hdr3, [14, 29, 17, 19, 17, 18, 22, 23, 21, 20])
    for i, bk in enumerate(order):
        r = 5 + i
        b = books[bk]
        ws3.cell(r, 1, bk).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(r, 2, b["book_name"])
        ws3.cell(r, 3, b["offer_spread_2027_bps"]).number_format = "0.0"
        ws3.cell(r, 4, b["hist_offered_pd_pct"]).number_format = "0.00"
        ws3.cell(r, 5, b["hist_taker_pd_pct"]).number_format = "0.00"
        ws3.cell(r, 6, b["s1_pd_pct"]).number_format = "0.00"
        ws3.cell(r, 6).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(r, 7, vr["V_S1_cf_imr_logit"]["s1"][bk]).number_format = "0.00"
        ws3.cell(r, 8, vr["V_S1_rf_quad_logit"]["s1"][bk]).number_format = "0.00"
        ws3.cell(r, 9, rt["rigorous"]["s1"][bk]).number_format = "0.00"
        ws3.cell(r, 10, f"=F{r}-I{r}").number_format = "+0.00;-0.00;0.00"
        for ci in range(1, 11):
            ws3.cell(r, ci).border = BORDER
    ws3.cell(12, 1, "Fitted Selection Model Parameters").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws3.cell(13, 1, "Unobserved offer-to-default correlation (rho)")
    ws3.cell(13, 2, round(fp["s1"]["rho"], 4)).number_format = "0.0000"
    ws3.cell(14, 1, "Offer acceptance spread slope (per 100 bps)")
    ws3.cell(14, 2, round(fp["s1"]["alpha_s"], 4)).number_format = "0.0000"
    ws3.cell(15, 1, "Deduplicated 2021-2025 matured offers / accepted takers")
    ws3.cell(15, 2, f"{ctrl['s1_clean_rows']:,} / {ctrl['s1_takers']:,}")

    # ------------------------------------------------------------------
    # TAB 4: Obligor_EAD_Model
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Obligor_EAD_Model")
    _setup_sheet(
        ws4,
        "2027 Total Obligor Exposure-at-Default Multiple Schedule (% of Primary Limit)",
        "Capped primary overdraft plus post-plateau linked sub-facility spillover fitted on 7,200 defaulted SME revolving obligors",
        freeze_cell="A5",
    )
    hdr4 = [
        "Book Code", "Regional Book", "2027 Mean Util (u0)", "2027 Sub-Limit Ratio",
        "Hist Primary EAD (%)", "Hist Combined EAD (%)", "2027 Obligor EAD (%)",
        "Cubic Surface (%)", "Nonparam 8x4 Grid (%)", "Additive OLS (%)", "Shift vs Book Mean (pp)",
    ]
    _hdr(ws4, 4, hdr4, [14, 29, 19, 19, 19, 20, 20, 17, 20, 16, 21])
    for i, bk in enumerate(order):
        r = 5 + i
        b = books[bk]
        ws4.cell(r, 1, bk).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(r, 2, b["book_name"])
        ws4.cell(r, 3, b["target_2027_u0_mean"]).number_format = "0.000"
        ws4.cell(r, 4, b["target_2027_rsub_mean"]).number_format = "0.000"
        ws4.cell(r, 5, b["hist_primary_ead_pct"]).number_format = "0.00"
        ws4.cell(r, 6, b["hist_combined_ead_pct"]).number_format = "0.00"
        ws4.cell(r, 7, b["s2_ead_pct"]).number_format = "0.00"
        ws4.cell(r, 7).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(r, 8, vr["V_S2_cubic_inter"]["s2"][bk]).number_format = "0.00"
        ws4.cell(r, 9, vr["V_S2_nonparam_8x4"]["s2"][bk]).number_format = "0.00"
        ws4.cell(r, 10, rt["cutoff_s2_only"]["s2"][bk]).number_format = "0.00"
        ws4.cell(r, 11, f"=G{r}-F{r}").number_format = "+0.00;-0.00;0.00"
        for ci in range(1, 12):
            ws4.cell(r, ci).border = BORDER
    s2p = fp["s2"]
    ws4.cell(12, 1, "Fitted Dual-Channel Drawdown Parameters").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for k_i, (lbl, val) in enumerate([
        ("Primary overdraft operational cap (cap1)", s2p["cap1"]),
        ("Spillover activation threshold (tau)", s2p["tau"]),
        ("Mean pre-default liquidity shock (mu_z)", s2p["mu_z"]),
        ("Liquidity shock standard deviation (sd_z)", s2p["sd_z"]),
        ("Linked sub-facility spillover slope (kappa)", s2p["kappa"]),
    ], start=13):
        ws4.cell(k_i, 1, lbl)
        ws4.cell(k_i, 2, round(val, 4)).number_format = "0.0000"

    # ------------------------------------------------------------------
    # TAB 5: Post_Buyout_LGD_Model
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Post_Buyout_LGD_Model")
    _setup_sheet(
        ws5,
        "2027 Post-Buyout Economic Loss Given Default Schedule (% of EAD)",
        "Cause-specific Weibull workout hazards over 36 months with the discontinued Crown buyout hazard set to zero (13,200 workouts)",
        freeze_cell="A5",
    )
    hdr5 = [
        "Book Code", "Regional Book", "Hist Buyout Share (%)", "All-Closed LGD (%)",
        "Non-Buyout Closed LGD (%)", "Post-Buyout Liq Share (%)", "2027 Post-Buyout LGD (%)",
        "Nelson-Aalen LGD (%)", "LogNormal Hazard (%)", "Shift vs Non-Buyout (pp)", "Cure / Liq Shape (k1/k2)",
    ]
    _hdr(ws5, 4, hdr5, [14, 29, 20, 18, 22, 22, 22, 19, 19, 21, 21])
    for i, bk in enumerate(order):
        r = 5 + i
        b = books[bk]
        bp = fp["s3_books"][bk]
        ws5.cell(r, 1, bk).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(r, 2, b["book_name"])
        ws5.cell(r, 3, b["hist_buyout_share_pct"]).number_format = "0.00"
        ws5.cell(r, 4, b["hist_allclosed_lgd_pct"]).number_format = "0.00"
        ws5.cell(r, 5, b["hist_nonbuyout_lgd_pct"]).number_format = "0.00"
        ws5.cell(r, 6, round(100.0 * bp["p_liq_post"], 2)).number_format = "0.00"
        ws5.cell(r, 7, b["s3_lgd_pct"]).number_format = "0.00"
        ws5.cell(r, 7).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(r, 8, vr["V_S3_na_exact"]["s3"][bk]).number_format = "0.00"
        ws5.cell(r, 9, vr["V_S3_lognormal_cs"]["s3"][bk]).number_format = "0.00"
        ws5.cell(r, 10, f"=G{r}-E{r}").number_format = "+0.00;-0.00;0.00"
        ws5.cell(r, 11, f"{bp['k1']:.2f} / {bp['k2']:.2f}")
        for ci in range(1, 12):
            ws5.cell(r, ci).border = BORDER
    ws5.cell(12, 1, "Empirical Conditional Workout Severities (2020-2026)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws5.cell(13, 1, "Mean LGD given CURED (%)")
    ws5.cell(13, 2, round(fp["s3_sev"]["lgd_cure_mean"], 2)).number_format = "0.00"
    ws5.cell(14, 1, "Mean LGD given RECEIVERSHIP_LIQ (%)")
    ws5.cell(14, 2, round(fp["s3_sev"]["lgd_liq_mean"], 2)).number_format = "0.00"
    ws5.cell(15, 1, "Historical CROWN_BUYOUT LGD (closed 31 Dec 2026, %)")
    ws5.cell(15, 2, round(fp["s3_sev"]["lgd_buyout_mean"], 2)).number_format = "0.00"

    # ------------------------------------------------------------------
    # TAB 6: Model_Validation_Controls
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("Model_Validation_Controls")
    _setup_sheet(
        ws6,
        "Out-of-Time Historical Model Validation & Core-Banking Archive Reconciliation",
        "Chronological holdout tests separating primary 2027 credit models from historical averages and standard benchmarks",
        freeze_cell="A5",
    )
    _hdr(ws6, 4, ["Holdout Diagnostic", "Primary Model", "Standard Benchmark", "Historical Summary", "Single-Factor Benchmark", "Ratio (Std / Primary)", "Holdout Period"],
         [40, 16, 19, 19, 22, 20, 22])
    f_rows = [
        ("Spread-Tercile Taker PD MAE (pp)", fal["f1"]["golden"], fal["f1"]["rigorous"], fal["f1"]["direct"], fal["f1"]["ofs"], "2024-2025 Offers"),
        ("Utilization x Sub-Limit Quadrant EAD MAE (pp)", fal["f2"]["golden"], fal["f2"]["rigorous"], fal["f2"]["direct"], fal["f2"]["ofs"], "2025-2026 Defaults"),
        ("Time-Window Conditional Receivership Share MAE (pp)", fal["f3"]["golden"], fal["f3"]["rigorous"], fal["f3"]["direct"], fal["f3"]["ofs"], "2024-2026 Workouts"),
    ]
    for i, (nm, g_v, r_v, d_v, o_v, win) in enumerate(f_rows, start=5):
        ws6.cell(i, 1, nm)
        ws6.cell(i, 2, g_v).number_format = "0.000"
        ws6.cell(i, 3, r_v).number_format = "0.000"
        ws6.cell(i, 4, d_v).number_format = "0.000"
        ws6.cell(i, 5, o_v).number_format = "0.000"
        ws6.cell(i, 6, f"=C{i}/B{i}").number_format = '0.00"x"'
        ws6.cell(i, 7, win)
        for ci in range(1, 8):
            ws6.cell(i, ci).border = BORDER
    ws6.cell(8, 1, "Composite Holdout Error Ratio (Mean Across Tests)").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(8, 2, 1.00).number_format = '0.00"x"'
    ws6.cell(8, 3, "=AVERAGE(C5/B5,C6/B6,C7/B7)").number_format = '0.00"x"'
    ws6.cell(8, 4, "=AVERAGE(D5/B5,D6/B6,D7/B7)").number_format = '0.00"x"'
    ws6.cell(8, 5, "=AVERAGE(E5/B5,E6/B6,E7/B7)").number_format = '0.00"x"'
    ws6.cell(8, 6, "=C8/B8").number_format = '0.00"x"'
    ws6.cell(8, 7, "All 3 Holdouts")
    for ci in range(1, 8):
        ws6.cell(8, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws6.cell(8, ci).border = TOT_BORDER

    ws6.cell(10, 1, "Core-Banking Extract Reconciliation Controls").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    _hdr(ws6, 11, ["Archive Ledger", "Raw Rows", "Duplicates Removed", "Clean Rows", "Legacy WMB-R Mapped", "Max Control Diff", "Status"], color=SLATE)
    c_rows = [
        ("SME Credit Offer Outcomes (2021-2025)", ctrl["s1_raw_rows"], ctrl["s1_dups_dropped"], ctrl["s1_clean_rows"], ctrl["s1_legacy_mapped"], ctrl["max_ctrl_diff"], "RECONCILED"),
        ("Primary & Linked Sub-Facility Drawdowns (2022-2026)", ctrl["s2_raw_rows"], ctrl["s2_dups_dropped"], ctrl["s2_clean_obligors"], ctrl["s2_legacy_mapped"], ctrl["max_ctrl_diff"], "RECONCILED"),
        ("Defaulted SME Workout Resolutions (2020-2026)", ctrl["s3_workouts"], 0, ctrl["s3_workouts"], ctrl["s3_legacy_mapped"], ctrl["max_ctrl_diff"], "RECONCILED"),
    ]
    for i, row in enumerate(c_rows, start=12):
        for ci, v in enumerate(row, start=1):
            c = ws6.cell(i, ci, v)
            c.border = BORDER
            if ci in (2, 3, 4, 5):
                c.number_format = "#,##0"
            elif ci == 6:
                c.number_format = "0.0000"

    # ------------------------------------------------------------------
    # TAB 7: Methodology_and_Notes (alternative specifications + governance notes)
    # ------------------------------------------------------------------
    ws7 = wb.create_sheet("Methodology_and_Notes")
    _setup_sheet(
        ws7,
        "Alternative Estimator Sensitivity & Governance Notes (Policy WMB-CAP-2027)",
        "Comparison of net risk-adjusted returns across alternative credit estimators and unadjusted historical benchmarks (NZD M)",
        freeze_cell="A5",
    )
    _hdr(ws7, 4, ["Valuation Specification", "Basis", "Top Book", "Lead vs #2 (NZD M)",
                  "WAIK-DAIRY", "BOPL-HORT", "AUCK-TECH", "HAWK-FOOD", "TARA-ENERGY", "CANT-LOGI"],
         [40, 16, 15, 17, 13, 13, 13, 13, 14, 13])
    spec_rows = [
        ("Primary Model (Biprobit + GH9 + Weibull CS)", "Primary", fig["call_winner"], fig["gap_1_2_nzd_m"],
         {bk: books[bk]["net_return_nzd_m"] for bk in order}),
        ("PD Alt: Heckman IMR Control-Function Logit", "Alternative", vr["V_S1_cf_imr_logit"]["winner"], vr["V_S1_cf_imr_logit"]["gap_nzd_m"], vr["V_S1_cf_imr_logit"]["net"]),
        ("PD Alt: Reduced-Form Quadratic Spread Logit", "Alternative", vr["V_S1_rf_quad_logit"]["winner"], vr["V_S1_rf_quad_logit"]["gap_nzd_m"], vr["V_S1_rf_quad_logit"]["net"]),
        ("EAD Alt: Cubic Interaction Surface", "Alternative", vr["V_S2_cubic_inter"]["winner"], vr["V_S2_cubic_inter"]["gap_nzd_m"], vr["V_S2_cubic_inter"]["net"]),
        ("EAD Alt: Nonparametric 8x4 Binned Surface", "Alternative", vr["V_S2_nonparam_8x4"]["winner"], vr["V_S2_nonparam_8x4"]["gap_nzd_m"], vr["V_S2_nonparam_8x4"]["net"]),
        ("LGD Alt: Nonparametric Nelson-Aalen Hazard", "Alternative", vr["V_S3_na_exact"]["winner"], vr["V_S3_na_exact"]["gap_nzd_m"], vr["V_S3_na_exact"]["net"]),
        ("Joint Nonparametric / Reduced-Form Suite", "Alternative", vr["V_JOINT_robust"]["winner"], vr["V_JOINT_robust"]["gap_nzd_m"], vr["V_JOINT_robust"]["net"]),
        ("Unadjusted Benchmark: Raw-Rate + Book EAD + Non-Buyout LGD", "Unadjusted", rt["rigorous"]["winner"],
         round(rt["rigorous"]["net"][rt["rigorous"]["winner"]] - sorted(rt["rigorous"]["net"].values(), reverse=True)[1], 3), rt["rigorous"]["net"]),
        ("Historical Summary Averages (Offered PD + Primary EAD + All LGD)", "Unadjusted", rt["direct"]["winner"],
         round(rt["direct"]["net"][rt["direct"]["winner"]] - sorted(rt["direct"]["net"].values(), reverse=True)[1], 3), rt["direct"]["net"]),
        ("Additive Linear EAD OLS (Primary PD & LGD)", "Unadjusted", rt["cutoff_s2_only"]["winner"],
         round(rt["cutoff_s2_only"]["net"][rt["cutoff_s2_only"]["winner"]] - sorted(rt["cutoff_s2_only"]["net"].values(), reverse=True)[1], 3), rt["cutoff_s2_only"]["net"]),
    ]
    for i, (nm, cat, win, gp, nmap) in enumerate(spec_rows, start=5):
        ws7.cell(i, 1, nm)
        ws7.cell(i, 2, cat)
        ws7.cell(i, 3, win).font = Font(name="Calibri", size=10, bold=True)
        ws7.cell(i, 4, gp).number_format = "0.000"
        for ci, bk in enumerate(["WAIK-DAIRY", "BOPL-HORT", "AUCK-TECH", "HAWK-FOOD", "TARA-ENERGY", "CANT-LOGI"], start=5):
            ws7.cell(i, ci, nmap[bk]).number_format = "0.000"
        for ci in range(1, 11):
            ws7.cell(i, ci).border = BORDER

    ws7.cell(17, 1, "Valuation Conventions & Scope Exclusions").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    notes = [
        ("As-Of Date & Horizon", "Balances and historical archives close 31 December 2026 (Pacific/Auckland); 2027 net returns are 12-month undiscounted pre-tax NZ IFRS 9 projections."),
        ("Eligible Proposal Scope", "Six BINDING_2027 regional proposals in expansion_proposals_2027.xlsx; two superseded DRAFT_2026 rows excluded per Policy WMB-CAP-2027 Sec 1.1."),
        ("Excluded Retail Files", "Retail term-deposit rollovers, branch ATM cash replenishments, and residential mortgage escrow reviews fall outside SME commercial lending scope (Policy Sec 1.2)."),
        ("Crown Buyout Wind-Down", "Per MBIE-NZ-2026-44 / WMB-GOV-2026-19, 2027 defaults are ineligible for Crown Co-Guarantee Buyout claims; 2027 LGD integrates cure and receivership hazards over 36 months."),
        ("Rounding Convention", "All intermediate PD, EAD multiple, LGD, ECL, and NZD net-return calculations execute at full floating-point precision; display rounding applies in presentation tables only."),
    ]
    for idx, (k, v) in enumerate(notes, start=18):
        ws7.cell(idx, 1, k).font = Font(name="Calibri", size=10, bold=True)
        ws7.cell(idx, 2, v)

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)
    return out_xlsx


def _make_return_chart(fig):
    order = fig["ranked_books"]
    books = fig["books"]
    rt = fig["routes"]
    fig_m, ax = plt.subplots(figsize=(6.4, 3.65), dpi=180)
    x = np.arange(len(order))
    w = 0.36
    prim = [books[b]["net_return_nzd_m"] for b in order]
    std = [rt["rigorous"]["net"][b] for b in order]
    bar_colors = ["#1E6F73" if i == 0 else "#1B365D" for i in range(len(order))]
    ax.bar(x - w / 2, prim, w, label="2027 Adjusted Valuation", color=bar_colors)
    ax.bar(x + w / 2, std, w, label="Unadjusted Standard Benchmark", color="#C4CDD6")
    ax.axhline(0.0, color="#4A5568", linewidth=0.9, linestyle="--")
    ax.text(-0.45, -0.78, "Dashed line: NZD 0.0M hold hurdle", fontsize=7.5, color="#4A5568", ha="left")
    ax.set_ylim(-0.95, max(max(prim), max(std)) * 1.12)
    ax.set_xticks(x)
    ax.set_xticklabels(order, fontsize=8.3, fontweight="bold")
    ax.set_ylabel("Projected 2027 Net Return (NZD M)", fontsize=9)
    ax.set_title("WAIK-DAIRY Tops 2027 Net Return (+NZD 0.74M Lead)", fontsize=10, fontweight="bold", color="#1B365D")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig_m.tight_layout()
    buf = io.BytesIO()
    fig_m.savefig(buf, format="png", dpi=180)
    plt.close(fig_m)
    buf.seek(0)
    return buf


def _make_drivers_chart(fig):
    books = fig["books"]
    rt = fig["routes"]
    fig_m, axes = plt.subplots(1, 3, figsize=(11.8, 3.05), dpi=180)
    specs = [
        ("2027 Taker PD (%)", ["WAIK-DAIRY", "CANT-LOGI"],
         [books["WAIK-DAIRY"]["s1_pd_pct"], books["CANT-LOGI"]["s1_pd_pct"]],
         [rt["rigorous"]["s1"]["WAIK-DAIRY"], rt["rigorous"]["s1"]["CANT-LOGI"]],
         "Raw-Rate Scorecard"),
        ("2027 Obligor EAD (%)", ["WAIK-DAIRY", "AUCK-TECH"],
         [books["WAIK-DAIRY"]["s2_ead_pct"], books["AUCK-TECH"]["s2_ead_pct"]],
         [rt["rigorous"]["s2"]["WAIK-DAIRY"], rt["rigorous"]["s2"]["AUCK-TECH"]],
         "Book Historical Mean"),
        ("2027 Post-Buyout LGD (%)", ["WAIK-DAIRY", "TARA-ENERGY"],
         [books["WAIK-DAIRY"]["s3_lgd_pct"], books["TARA-ENERGY"]["s3_lgd_pct"]],
         [rt["rigorous"]["s3"]["WAIK-DAIRY"], rt["rigorous"]["s3"]["TARA-ENERGY"]],
         "Non-Buyout Closed Avg"),
    ]
    for ax, (title, lbls, adj, unadj, unadj_lbl) in zip(axes, specs):
        x = np.arange(2)
        w = 0.34
        b1 = ax.bar(x - w / 2, adj, w, label="2027 Adjusted", color="#1B365D")
        b2 = ax.bar(x + w / 2, unadj, w, label=unadj_lbl, color="#C4CDD6")
        ymax = max(max(adj), max(unadj))
        for bars in (b1, b2):
            for bar in bars:
                h = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2, h + ymax * 0.025, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.8)
        ax.set_xticks(x)
        ax.set_xticklabels(lbls, fontsize=8.5, fontweight="bold")
        ax.set_title(title, fontsize=9.5, fontweight="bold", color="#1B365D")
        ax.set_ylim(0, ymax * 1.40)
        ax.legend(fontsize=7.3, frameon=False, loc="upper left")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig_m.tight_layout()
    buf = io.BytesIO()
    fig_m.savefig(buf, format="png", dpi=180)
    plt.close(fig_m)
    buf.seek(0)
    return buf


def _write_pptx(fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    c_navy = RGBColor(0x1B, 0x36, 0x5D)
    c_teal = RGBColor(0x1E, 0x6F, 0x73)
    c_slate = RGBColor(0x34, 0x52, 0x70)
    c_dark = RGBColor(0x1F, 0x29, 0x37)
    c_muted = RGBColor(0x64, 0x74, 0x8B)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)

    order = fig["ranked_books"]
    books = fig["books"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    w = books[fig["call_winner"]]
    ru = books[order[1]]

    def _chrome(sl, title_txt, sub_txt, page_num, total_pages=5):
        bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.10))
        bar.fill.solid()
        bar.fill.fore_color.rgb = c_navy
        bar.line.fill.background()
        tb = sl.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(12.25), Inches(0.84))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.space_after = Pt(4)
        r1 = p1.add_run()
        r1.text = title_txt
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(18.5), True, c_white
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = sub_txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(11.5), RGBColor(0xD9, 0xE2, 0xEC)

        # Source and slide-number footer strip
        ft = sl.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.25), Inches(0.32))
        ftf = ft.text_frame
        fp_l = ftf.paragraphs[0]
        fr = fp_l.add_run()
        fr.text = f"Source: Waitemata Mutual Bank Credit Risk & Capital Committee (Policy WMB-CAP-2027, As of 31 Dec 2026)        |        Slide {page_num} of {total_pages}"
        fr.font.name, fr.font.size, fr.font.color.rgb = "Calibri", Pt(9.5), c_muted

    # SLIDE 1: Recommendation & Chart (Call on Slide 1!)
    s1 = prs.slides.add_slide(blank)
    _chrome(
        s1,
        f"Allocate the NZD 120.0M 2027 Flagship SME Expansion to {w['book_code']}",
        "Board Credit Committee Recommendation | Policy WMB-CAP-2027 | Valuation As of 31 December 2026",
        1,
    )
    box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.36), Inches(5.85), Inches(1.45))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xEA)
    box.line.color.rgb = c_teal
    t1 = box.text_frame
    t1.word_wrap = True
    t1.margin_left = Inches(0.18)
    t1.margin_right = Inches(0.16)
    t1.margin_top = Inches(0.12)
    t1.margin_bottom = Inches(0.10)
    p_call = t1.paragraphs[0]
    p_call.space_after = Pt(4)
    rc1 = p_call.add_run()
    rc1.text = f"AWARD NZD 120.0M: {w['book_code']} ({w['book_name']})"
    rc1.font.name, rc1.font.size, rc1.font.bold, rc1.font.color.rgb = "Calibri", Pt(14.5), True, c_navy
    p_call2 = t1.add_paragraph()
    rc2 = p_call2.add_run()
    rc2.text = (
        f"Projected 2027 Net Return: NZD {w['net_return_nzd_m']:.3f}M (+NZD {fig['gap_1_2_nzd_m']:.3f}M over #2 {ru['book_code']}). "
        f"Defer {', '.join(order[1:])}; reject holding capital unallocated."
    )
    rc2.font.name, rc2.font.size, rc2.font.color.rgb = "Calibri", Pt(11.5), c_dark

    tb_b1 = s1.shapes.add_textbox(Inches(0.55), Inches(2.98), Inches(5.85), Inches(3.85))
    tf1 = tb_b1.text_frame
    tf1.word_wrap = True
    bullets1 = [
        ("Disciplined Pricing Contains Taker PD:", f"At 15.0 bps excess spread, {w['book_code']} projects {w['s1_pd_pct']:.2f}% marginal taker PD (vs 13.74% historical taker mean), while {books['CANT-LOGI']['book_code']} at 118.0 bps climbs to {books['CANT-LOGI']['s1_pd_pct']:.2f}%."),
        ("Low Overdraft Saturation Limits EAD:", f"Baseline utilization of 0.280 keeps {w['book_code']} total obligor EAD at {w['s2_ead_pct']:.2f}% of primary limit, while {books['AUCK-TECH']['book_code']} (0.870 utilization) spills into linked facilities at {books['AUCK-TECH']['s2_ead_pct']:.2f}%."),
        ("Post-Buyout Workouts Favor Dairy Cures:", f"Ending the Crown buyout lowers {w['book_code']} economic LGD to {w['s3_lgd_pct']:.2f}% (vs 44.07% non-buyout closed average), while {books['TARA-ENERGY']['book_code']} rises to {books['TARA-ENERGY']['s3_lgd_pct']:.2f}%."),
        ("Consistent Across Credit Estimators:", f"Alternative PD, EAD, and LGD estimators (IMR logit, nonparametric grid, Nelson-Aalen hazard) confirm {w['book_code']} #1 with at least NZD {fig['cartesian']['min_gap_nzd_m']:.3f}M lead."),
    ]
    for i, (lead, txt) in enumerate(bullets1):
        p = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
        p.space_after = Pt(10)
        r_a = p.add_run()
        r_a.text = lead + " "
        r_a.font.name, r_a.font.size, r_a.font.bold, r_a.font.color.rgb = "Calibri", Pt(11.5), True, c_navy
        r_b = p.add_run()
        r_b.text = txt
        r_b.font.name, r_b.font.size, r_b.font.color.rgb = "Calibri", Pt(11), c_dark

    s1.shapes.add_picture(_make_return_chart(fig), Inches(6.55), Inches(1.42), width=Inches(6.25))

    # SLIDE 2: Six-Book Valuation & Ranking Table
    s2 = prs.slides.add_slide(blank)
    _chrome(
        s2,
        f"{w['book_code']} Leads All Six Binding 2027 Proposals at NZD {w['net_return_nzd_m']:.3f}M",
        "NZ IFRS 9 Net Return = 120.0 * (Pre-ECL Margin - PD * EAD * LGD) / 100 | Six BINDING_2027 proposals (two DRAFT_2026 rows excluded)",
        2,
    )
    tbl = s2.shapes.add_table(7, 9, Inches(0.45), Inches(1.45), Inches(12.43), Inches(4.55)).table
    col_widths = [0.75, 1.65, 1.45, 1.25, 1.35, 1.45, 1.60, 1.58, 1.35]
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    cols2 = ["Rank", "Book Code", "2027 Spread (bps)", "Pre-ECL (%)", "Taker PD (%)", "Obligor EAD (%)", "Post-Buyout LGD (%)", "Net Return (NZD M)", "Action"]
    for ci, ch in enumerate(cols2):
        cell = tbl.cell(0, ci)
        cell.text = ch
        cell.fill.solid()
        cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(11), True, c_white
    for ri, bk in enumerate(order, start=1):
        b = books[bk]
        vals = [
            f"#{ri}", bk, f"{b['offer_spread_2027_bps']:.1f}", f"{b['pre_ecl_margin_pct']:.2f}%",
            f"{b['s1_pd_pct']:.2f}%", f"{b['s2_ead_pct']:.2f}%", f"{b['s3_lgd_pct']:.2f}%",
            f"NZD {b['net_return_nzd_m']:.3f}M",
            "AWARD 120M" if ri == 1 else "Defer",
        ]
        for ci, val in enumerate(vals):
            cell = tbl.cell(ri, ci)
            cell.text = val
            if ri == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xEA)
            p = cell.text_frame.paragraphs[0]
            p.font.name, p.font.size, p.font.bold = "Calibri", Pt(11), (ci in (0, 1, 7, 8))
            p.font.color.rgb = c_navy if ri == 1 else c_dark

    note2 = s2.shapes.add_textbox(Inches(0.45), Inches(6.18), Inches(12.4), Inches(0.68))
    ntf2 = note2.text_frame
    ntf2.word_wrap = True
    np2 = ntf2.paragraphs[0]
    nr2 = np2.add_run()
    nr2.text = (
        f"Note: Displayed figures tie at full floating-point precision to waitemata_sme_expansion_2027.xlsx (Flagship_Allocation_2027). "
        f"Holding the NZD 120.0M envelope unallocated yields NZD 0.000M and is rejected because all six binding books project positive net returns."
    )
    nr2.font.name, nr2.font.size, nr2.font.color.rgb = "Calibri", Pt(10.5), c_slate

    # SLIDE 3: Visual Comparison of Three Credit Risk Drivers
    s3 = prs.slides.add_slide(blank)
    _chrome(
        s3,
        "Pricing Selection, Overdraft Spillover, and Buyout Wind-Down Drive 2027 Risk",
        "2027 adjusted credit parameters versus unadjusted historical benchmarks across decisive regional SME books",
        3,
    )
    s3.shapes.add_picture(_make_drivers_chart(fig), Inches(0.65), Inches(1.28), width=Inches(12.0))

    tb3 = s3.shapes.add_textbox(Inches(0.55), Inches(4.52), Inches(12.25), Inches(2.40))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    items3 = [
        ("Offer Pricing & Taker Selection:",
         f"Separating excess spread from 2021-2025 RBNZ wholesale benchmark swings exposes strong adverse selection (rho = {fig['fitted_params']['s1']['rho']:.2f}). Tight pricing pulls WAIK-DAIRY down to {w['s1_pd_pct']:.2f}% PD while pushing CANT-LOGI (118 bps) to {books['CANT-LOGI']['s1_pd_pct']:.2f}%."),
        ("Primary Overdraft Cap & Linked Sub-Facility Spillover:",
         f"Primary draws cap near {fig['fitted_params']['s2']['cap1']:.2f} of limit, pushing liquidity stress past {fig['fitted_params']['s2']['tau']:.2f} into trade-finance and card lines. High-utilization AUCK-TECH (u0 = 0.870) jumps to {books['AUCK-TECH']['s2_ead_pct']:.2f}% total obligor EAD vs {w['s2_ead_pct']:.2f}% for WAIK-DAIRY."),
        ("Crown Co-Guarantee Buyout Termination (1 Jan 2027):",
         f"Closing the finite-window Crown buyout lets slow TARA-ENERGY receiverships mature (lifting LGD to {books['TARA-ENERGY']['s3_lgd_pct']:.2f}%) while allowing late seasonal WAIK-DAIRY cures to finish (cutting LGD to {w['s3_lgd_pct']:.2f}%)."),
    ]
    for i, (lead, txt) in enumerate(items3):
        p = tf3.paragraphs[0] if i == 0 else tf3.add_paragraph()
        p.space_after = Pt(9)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(11.5), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(11), c_dark

    # SLIDE 4: Out-of-Time Holdout Validation & Estimator Sensitivity
    s4 = prs.slides.add_slide(blank)
    _chrome(
        s4,
        f"Out-of-Time Holdouts and Alternative Estimators Confirm the {w['book_code']} Call",
        f"Composite chronological holdout error: 1.00x primary model vs {fal['composite']['rigorous']:.2f}x standard benchmark and {fal['composite']['direct']:.2f}x historical averages",
        4,
    )
    tbl4 = s4.shapes.add_table(5, 5, Inches(0.55), Inches(1.42), Inches(12.2), Inches(2.55)).table
    for ci, ch in enumerate(["Holdout Check (Out of Time)", "Primary Model", "Standard Benchmark", "Historical Summary", "Holdout Window"]):
        cell = tbl4.cell(0, ci)
        cell.text = ch
        cell.fill.solid()
        cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(11), True, c_white
    hrows = [
        ("Spread-Tercile Taker PD MAE (pp)", f"{fal['f1']['golden']:.3f}", f"{fal['f1']['rigorous']:.3f}", f"{fal['f1']['direct']:.3f}", "2024-2025 Offers"),
        ("Utilization x Sub-Limit Quadrant EAD MAE (pp)", f"{fal['f2']['golden']:.3f}", f"{fal['f2']['rigorous']:.3f}", f"{fal['f2']['direct']:.3f}", "2025-2026 Defaults"),
        ("Time-Window Conditional Receivership MAE (pp)", f"{fal['f3']['golden']:.3f}", f"{fal['f3']['rigorous']:.3f}", f"{fal['f3']['direct']:.3f}", "2024-2026 Workouts"),
        ("Composite Holdout Error Ratio", "1.00x", f"{fal['composite']['rigorous']:.2f}x", f"{fal['composite']['direct']:.2f}x", "All Three Archives"),
    ]
    for ri, row in enumerate(hrows, start=1):
        for ci, val in enumerate(row):
            cell = tbl4.cell(ri, ci)
            cell.text = val
            if ri == 4:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE6, 0xEE, 0xF6)
            p = cell.text_frame.paragraphs[0]
            p.font.name, p.font.size, p.font.bold = "Calibri", Pt(10.5), (ri == 4 or ci == 1)
            p.font.color.rgb = c_navy if ci == 1 else c_dark

    tb4 = s4.shapes.add_textbox(Inches(0.55), Inches(4.22), Inches(12.2), Inches(2.65))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    items4 = [
        ("Estimator Sensitivity:",
         f"Replacing bivariate probit with Heckman IMR logit ({vr['V_S1_cf_imr_logit']['s1']['CANT-LOGI']:.2f}% / {vr['V_S1_cf_imr_logit']['s1']['WAIK-DAIRY']:.2f}% PD), replacing Gauss-Hermite EAD with an 8x4 nonparametric surface ({vr['V_S2_nonparam_8x4']['s2']['AUCK-TECH']:.2f}% / {vr['V_S2_nonparam_8x4']['s2']['WAIK-DAIRY']:.2f}% EAD), or using Nelson-Aalen competing-risk hazards ({vr['V_S3_na_exact']['s3']['TARA-ENERGY']:.2f}% / {vr['V_S3_na_exact']['s3']['WAIK-DAIRY']:.2f}% LGD) preserves {w['book_code']} #1 (joint nonparametric net NZD {vr['V_JOINT_robust']['waik_net_nzd_m']:.3f}M, +NZD {vr['V_JOINT_robust']['gap_nzd_m']:.3f}M lead)."),
        ("Why Unadjusted Benchmarks Mis-Allocate:",
         f"A raw-rate taker scorecard combined with historical book EAD and non-buyout closed LGD wrongly awards AUCK-TECH (NZD {rt['rigorous']['net']['AUCK-TECH']:.3f}M) while ranking WAIK-DAIRY last (NZD {rt['rigorous']['net']['WAIK-DAIRY']:.3f}M). Omitting any single risk adjustment flips the winner to CANT-LOGI, AUCK-TECH, or TARA-ENERGY."),
    ]
    for i, (lead, txt) in enumerate(items4):
        p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
        p.space_after = Pt(12)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(12), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(11.5), c_dark

    # SLIDE 5: Deployment & Portfolio Credit Governance
    s5 = prs.slides.add_slide(blank)
    _chrome(
        s5,
        f"Deploy {w['book_code']} at 15 bps While Tightening Controls on Deferred Books",
        "2027 Flagship Rollout Conditions and Credit-Risk Re-Underwriting Priorities",
        5,
    )
    tb5 = s5.shapes.add_textbox(Inches(0.55), Inches(1.48), Inches(12.2), Inches(5.2))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    items5 = [
        (f"1. Execute {w['book_code']} NZD 120.0M Rollout Under Binding 15.0 bps Pricing:",
         f"Hold the filed 15.0 bps excess spread above the Waikato dairy wholesale benchmark and Waitemata's risk-tier credit schedule so offer acceptance stays broad across prime dairy borrowers and 2027 marginal taker PD remains near {w['s1_pd_pct']:.2f}%."),
        ("2. Institute Combined-Facility Exposure Triggers on Auckland Commercial Services:",
         f"Before reconsidering AUCK-TECH in 2028, introduce aggregate primary overdraft plus trade-finance and purchasing-card covenant limits so liquidity stress above 90% primary utilization cannot drive total obligor EAD to {books['AUCK-TECH']['s2_ead_pct']:.2f}%."),
        ("3. Re-Price Deferred Regional Books for Post-Buyout Workout Loss Reality:",
         f"Reset 2028 pricing hurdles for TARA-ENERGY ({books['TARA-ENERGY']['s3_lgd_pct']:.2f}% post-buyout LGD) and CANT-LOGI ({books['CANT-LOGI']['s1_pd_pct']:.2f}% taker PD at 118 bps), and retain BOPL-HORT (NZD {ru['net_return_nzd_m']:.3f}M) as contingency runner-up."),
        ("4. Quarterly 2027 Monitoring Triggers:",
         "Track quarterly Waikato offer take-up rates, excess-spread realization against RBNZ OCR shifts, linked sub-facility utilization among borrowers above 75% overdraft draw, and first-year post-buyout workout cure speed."),
    ]
    for i, (lead, txt) in enumerate(items5):
        p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
        p.space_after = Pt(16)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(13), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(12), c_dark

    out_pptx = os.path.join(GOLDEN_DIR, PPTX_NAME)
    prs.save(out_pptx)
    return out_pptx


def build_golden():
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))

    out_xlsx = _write_xlsx(fig)
    out_pptx = _write_pptx(fig)

    postprocess.normalize_ooxml(
        out_xlsx, "Tanya Fairhall", "Jessica Francis",
        "2027-01-04T21:15:00Z", "2027-01-05T02:28:12Z",
        excel=True, company=ORG,
    )
    postprocess.normalize_pptx(
        out_pptx, "Tanya Fairhall", "Jessica Francis",
        "2027-01-04T23:10:00Z", "2027-01-05T03:44:26Z",
        title="Waitemata Mutual Bank 2027 Flagship Regional SME Expansion Decision",
        company=ORG, revision=5, total_time=74,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        XLSX_NAME: dt.datetime(2027, 1, 5, 15, 28, 12, tzinfo=NZDT),
        PPTX_NAME: dt.datetime(2027, 1, 5, 16, 44, 26, tzinfo=NZDT),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Pacific/Auckland")
    print(f"Built {XLSX_NAME} and {PPTX_NAME} in {GOLDEN_DIR} and zipped {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
