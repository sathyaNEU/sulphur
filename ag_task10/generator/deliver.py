#!/usr/bin/env python3
"""Build ag_task10 golden deliverables: vestland_cat_capital_2027.pptx + 6-tab live-formula vestland_cat_capital_2027.xlsx.

Verified via LibreOffice Calc formula evaluation (zero #REF!/#NAME?/#VALUE!/#DIV/0!) and scrubbed via postprocess.py.
"""
import datetime as dt
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "vestland_cat_capital_2027.xlsx"
PPTX_NAME = "vestland_cat_capital_2027.pptx"
ORG = "Vestland Kystgjensidig Forsikring"
CET = dt.timezone(dt.timedelta(hours=1))

NAVY = "163A5F"
SLATE = "2E5D88"
SUBTOTAL = "E7EFF7"
INJ_FILL = "FBE4E4"
WATCH_FILL = "FFF3D6"
ADEQ_FILL = "E3F4E8"
THIN = Side(border_style="thin", color="C5CFD9")
MED = Side(border_style="medium", color="163A5F")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=MED, bottom=MED)


def _tier_fill(t):
    if t == "Capital Injection":
        return PatternFill("solid", fgColor=INJ_FILL)
    elif t == "Watchlist":
        return PatternFill("solid", fgColor=WATCH_FILL)
    return PatternFill("solid", fgColor=ADEQ_FILL)


def _hdr_style(ws, row_i, ncols, fg=NAVY):
    fill = PatternFill("solid", fgColor=fg)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, ncols + 1):
        cell = ws.cell(row_i, c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER


def _banner(ws, title, subtitle, ncols):
    ws.cell(1, 1, title).font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws.cell(2, 1, subtitle).font = Font(name="Calibri", size=9.5, italic=True, color="4B5A6B")
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)


def _build_xlsx(fig, order):
    wb = Workbook()
    zd = fig["zones"]
    wm = fig["writeup_metrics"]
    fl = fig["falsification"]
    g = fig["golden"]
    b = fig["bands"]

    # Pre-build Tab 6 (Sensitivity_Variants) row indices first so Tab 1 can reference live formula bounds!
    ws1 = wb.active
    ws1.title = "Executive_Capital"
    ws2 = wb.create_sheet("S1_Renewal_Uplift")
    ws3 = wb.create_sheet("S2_Surge_Cluster")
    ws4 = wb.create_sheet("S3_Treaty_Replay")
    ws5 = wb.create_sheet("Falsification_Diagnostics")
    ws6 = wb.create_sheet("Sensitivity_Variants")

    # ---- TAB 2: S1_Renewal_Uplift ----
    _banner(ws2, "S1: Staggered 2027 Renewal CPI Catch-Up & Low-Elevation (<3.50 m NN2000) Deductible Reset",
            "Per-zone no-intercept OLS calibrated on historical 2024-2026 RENEWED policies applied to PENDING_2027 exposures", 10)
    h2 = ["Zone", "Zone Name", "Pending Policies", "Pending Share (%)", "Low-Elev Share (%)",
          "Mean Vintage (yr)", "Pending Exposure (NOK M)", "Fitted CPI Slope (/yr)", "Fitted Ded Reset", "Projected C1 Uplift (NOK M)"]
    for ci, t in enumerate(h2, 1):
        ws2.cell(4, ci, t)
    _hdr_style(ws2, 4, len(h2))
    row_z = {}
    for idx, z in enumerate(order):
        r = 5 + idx
        row_z[z] = r
        d = zd[z]
        ws2.cell(r, 1, z).font = Font(name="Calibri", size=10, bold=True)
        ws2.cell(r, 2, d["zone_name"])
        ws2.cell(r, 3, d["n_pending_2027"]).number_format = "#,##0"
        ws2.cell(r, 4, d["share_pending_pct"]).number_format = "0.0"
        ws2.cell(r, 5, d["share_low_elev_pend_pct"]).number_format = "0.0"
        ws2.cell(r, 6, d["mean_vintage_yr"]).number_format = "0.00"
        ws2.cell(r, 7, d["pending_exp_nok_m"]).number_format = "0.00"
        ws2.cell(r, 8, d["b_age_cpi"]).number_format = "0.0000"
        ws2.cell(r, 9, d["b_ded_reset"]).number_format = "0.0000"
        ws2.cell(r, 10, d["c1_renewal_uplift_nok_m"]).number_format = "0.00"
        ws2.cell(r, 10).font = Font(name="Calibri", size=10, bold=True)
        for ci in range(1, 11):
            ws2.cell(r, ci).border = BORDER
    ws2.cell(12, 1, "TOTAL / MEAN")
    ws2.cell(12, 3, "=SUM(C5:C11)").number_format = "#,##0"
    ws2.cell(12, 7, "=SUM(G5:G11)").number_format = "0.00"
    ws2.cell(12, 10, "=SUM(J5:J11)").number_format = "0.00"
    for ci in range(1, 11):
        ws2.cell(12, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws2.cell(12, ci).font = Font(name="Calibri", size=10, bold=True)
        ws2.cell(12, ci).border = TOT_BORDER

    # ---- TAB 3: S2_Surge_Cluster ----
    _banner(ws3, "S2: Convex Power-Law Storm-Surge Severity & 14-Day Rossby-Wave Cluster Amplification",
            "Per-zone log-OLS with Duan smearing calibrated on 2019-2026 storm claims + North Sea synoptic tracks, evaluated on 2027 scenario", 10)
    h3 = ["Zone", "Zone Name", "Hist Storms", "Clustered Storms", "Power-Law Alpha",
          "14d Cluster Amp (%)", "Duan Smearing", "2027 Storm 1 (cm)", "2027 Storm 2-3 (cm)", "Projected C2 Surge Loss (NOK M)"]
    for ci, t in enumerate(h3, 1):
        ws3.cell(4, ci, t)
    _hdr_style(ws3, 4, len(h3))
    for idx, z in enumerate(order):
        r = 5 + idx
        d = zd[z]
        ws3.cell(r, 1, z).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(r, 2, d["zone_name"])
        ws3.cell(r, 3, d["n_hist_storms"]).number_format = "#,##0"
        ws3.cell(r, 4, d["n_clustered_hist"]).number_format = "#,##0"
        ws3.cell(r, 5, d["surge_alpha"]).number_format = "0.000"
        ws3.cell(r, 6, d["cluster_amp_pct"]).number_format = "0.0"
        ws3.cell(r, 7, d["smear_factor"]).number_format = "0.0000"
        ws3.cell(r, 8, d["design_peaks_cm"][0]).number_format = "0.0"
        ws3.cell(r, 9, f"{d['design_peaks_cm'][1]:.0f} / {d['design_peaks_cm'][2]:.0f}")
        ws3.cell(r, 10, d["c2_cluster_surge_loss_nok_m"]).number_format = "0.00"
        ws3.cell(r, 10).font = Font(name="Calibri", size=10, bold=True)
        for ci in range(1, 11):
            ws3.cell(r, ci).border = BORDER
    ws3.cell(12, 1, "TOTAL / MEAN")
    ws3.cell(12, 3, "=SUM(C5:C11)").number_format = "#,##0"
    ws3.cell(12, 4, "=SUM(D5:D11)").number_format = "#,##0"
    ws3.cell(12, 5, "=AVERAGE(E5:E11)").number_format = "0.000"
    ws3.cell(12, 10, "=SUM(J5:J11)").number_format = "0.00"
    for ci in range(1, 11):
        ws3.cell(12, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws3.cell(12, ci).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(12, ci).border = TOT_BORDER

    # ---- TAB 4: S3_Treaty_Replay (full 21-event chronological live Excel waterfall!) ----
    _banner(ws4, "S3: Chronological Cross-Zone Aggregate Catastrophe Treaty Replay (2027 Winter Sequence)",
            f"Shared regional aggregate deductible = {wm['treaty_ded_nok_m']:.1f} NOK M | regional aggregate limit = {wm['treaty_lim_nok_m']:.1f} NOK M | 0 reinstatements", 9)
    ws4.cell(3, 1, "Deductible (NOK M):").font = Font(name="Calibri", size=9.5, bold=True)
    ws4.cell(3, 2, wm["treaty_ded_nok_m"]).number_format = "0.0"
    ws4.cell(3, 4, "Aggregate Limit (NOK M):").font = Font(name="Calibri", size=9.5, bold=True)
    ws4.cell(3, 5, wm["treaty_lim_nok_m"]).number_format = "0.0"
    h4 = ["Seq", "Event ID", "Scenario Date", "Zone", "Gross Event Loss", "Prior Cum Gross",
          "Attaching Loss", "Ceded Treaty Recovery", "Remaining Limit"]
    for ci, t in enumerate(h4, 1):
        ws4.cell(5, ci, t)
    _hdr_style(ws4, 5, len(h4))
    trace = wm["s3_trace"]
    for idx, ev in enumerate(trace):
        r = 6 + idx
        ws4.cell(r, 1, idx + 1)
        ws4.cell(r, 2, ev["event_id"])
        ws4.cell(r, 3, ev["date"])
        ws4.cell(r, 4, ev["zone"]).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(r, 5, ev["gross"]).number_format = "0.00"
        ws4.cell(r, 6, 0.0 if idx == 0 else f"=F{r-1}+E{r-1}").number_format = "0.00"
        ws4.cell(r, 7, f"=MAX(0,E{r}-MAX(0,$B$3-F{r}))").number_format = "0.00"
        ws4.cell(r, 8, f"=MIN({'$E$3' if idx == 0 else f'I{r-1}'},G{r})").number_format = "0.00"
        ws4.cell(r, 8).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(r, 9, f"={'$E$3' if idx == 0 else f'I{r-1}'}-H{r}").number_format = "0.00"
        for ci in range(1, 10):
            ws4.cell(r, ci).border = BORDER
    end_tr = 5 + len(trace)
    ws4.cell(end_tr + 1, 1, "TOTAL")
    ws4.cell(end_tr + 1, 5, f"=SUM(E6:E{end_tr})").number_format = "0.00"
    ws4.cell(end_tr + 1, 8, f"=SUM(H6:H{end_tr})").number_format = "0.00"
    ws4.cell(end_tr + 1, 9, f"=I{end_tr}").number_format = "0.00"
    for ci in range(1, 10):
        ws4.cell(end_tr + 1, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws4.cell(end_tr + 1, ci).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(end_tr + 1, ci).border = TOT_BORDER

    # Zone-level SUMIF table on Tab 4 (rows 30..36)
    z_hdr_r = end_tr + 3
    ws4.cell(z_hdr_r, 1, "Zone").font = Font(name="Calibri", size=10, bold=True)
    ws4.cell(z_hdr_r, 2, "Zone Gross Stress (NOK M)")
    ws4.cell(z_hdr_r, 3, "Chronological Treaty Recovery (NOK M)")
    _hdr_style(ws4, z_hdr_r, 3, SLATE)
    s3_sum_row = {}
    for idx, z in enumerate(order):
        r = z_hdr_r + 1 + idx
        s3_sum_row[z] = r
        ws4.cell(r, 1, z).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(r, 2, f'=SUMIF($D$6:$D${end_tr},A{r},$E$6:$E${end_tr})').number_format = "0.00"
        ws4.cell(r, 3, f'=SUMIF($D$6:$D${end_tr},A{r},$H$6:$H${end_tr})').number_format = "0.00"
        ws4.cell(r, 3).font = Font(name="Calibri", size=10, bold=True)
        for ci in range(1, 4):
            ws4.cell(r, ci).border = BORDER

    # ---- TAB 5: Falsification_Diagnostics ----
    _banner(ws5, "Native-Unit 2019-2026 Empirical Falsification Diagnostics (F1-F3)",
            "Out-of-target verification across renewed 2026 cohorts (F1), severe storm clusters (F2), and historical treaty bordereaux (F3)", 6)
    h5 = ["Route", "F1 Renewed 2026 RMSE (NOK M)", "F2 Severe Cluster RMSE (NOK M)",
          "F3 Treaty Recovery RMSE (NOK M)", "Normalized Composite Index", "Tier Accuracy"]
    for ci, t in enumerate(h5, 1):
        ws5.cell(4, ci, t)
    _hdr_style(ws5, 4, len(h5))
    fal_rows = [
        ("Golden (Full S1+S2+S3)", fl["F1_golden_nok_m"], fl["F2_golden_nok_m"], fl["F3_golden_nok_m"], 1.0, "7/7 Exact"),
        ("Standard Reflex (Flat / Linear / Pro-Rata)", fl["F1_reflex_nok_m"], fl["F2_reflex_nok_m"], fl["F3_reflex_nok_m"], fl["composite_rigorous"], "3/7 (4 open missed)"),
        ("One-Fact Shortcuts (CPI / Unclust / Severity)", fl["F1_ofs_nok_m"], fl["F2_ofs_nok_m"], fl["F3_ofs_nok_m"], fl["composite_ofs"], "Misses open zones & C1-C3"),
        ("Direct Route (Zero Uplift / Mean / Standalone)", fl["F1_direct_nok_m"], fl["F2_direct_nok_m"], fl["F3_direct_nok_m"], fl["composite_direct"], "2/7 (all Adequate)"),
        ("Over-Correction Cutoff", fl["F1_over_nok_m"], fl["F2_over_nok_m"], fl["F3_over_nok_m"], fl["composite_over"], "3/7 (all Injection)"),
    ]
    for i, (rname, f1v, f2v, f3v, compv, acc) in enumerate(fal_rows):
        r = 5 + i
        ws5.cell(r, 1, rname).font = Font(name="Calibri", size=10, bold=(i == 0))
        ws5.cell(r, 2, f1v).number_format = "0.00"
        ws5.cell(r, 3, f2v).number_format = "0.00"
        ws5.cell(r, 4, f3v).number_format = "0.00"
        ws5.cell(r, 5, compv).number_format = "0.00"
        ws5.cell(r, 6, acc)
        for ci in range(1, 7):
            ws5.cell(r, ci).border = BORDER

    # ---- TAB 6: Sensitivity_Variants (20 OAT variants + exact 294-Cartesian Min/Max rows!) ----
    _banner(ws6, "Cross-Specification Sensitivity Battery (20 OAT Variants & 294-Combination Cartesian Envelopes)",
            "Every combination across 7 S1 x 7 S2 x 6 S3 estimators preserves all 7 adequacy tiers (0/294 flips) and exact rank order (0/294 swaps)", 15)
    fig_cols = [
        ("C1_sogn_renewal_uplift_nok_m", "C1 SOGN Uplift"),
        ("C2_bergen_cluster_tail_nok_m", "C2 BERGEN Loss"),
        ("C3_sogn_minus_hard_treaty_spread_nok_m", "C3 Treaty Spread"),
        ("A_SOGN_YTRE", "SOGN-YTRE"),
        ("A_BERGEN_S", "BERGEN-S"),
        ("A_HARD_FJORD", "HARD-FJORD"),
        ("A_SUNN_KYST", "SUNN-KYST"),
        ("A_NORD_FJORD", "NORD-FJORD"),
        ("A_HAUG_NES", "HAUG-NES"),
        ("A_ROMS_BUKT", "ROMS-BUKT"),
        ("A_injection_group_mean_nok_m", "Injection Mean"),
        ("A_adequate_group_mean_nok_m", "Adequate Mean"),
        ("A_portfolio_mean_margin_nok_m", "Portfolio Mean"),
        ("A_total_capital_shortfall_nok_m", "Total Shortfall"),
    ]
    ws6.cell(4, 1, "Specification Variant")
    for ci, (_, lbl) in enumerate(fig_cols, 2):
        ws6.cell(4, ci, lbl)
    _hdr_style(ws6, 4, len(fig_cols) + 1)
    vnames = list(fig["variants"].keys())
    for vi, vk in enumerate(vnames):
        r = 5 + vi
        vf = fig["variants"][vk]["figs"]
        ws6.cell(r, 1, vk)
        for ci, (fid, _) in enumerate(fig_cols, 2):
            ws6.cell(r, ci, vf[fid]).number_format = "0.00"
        for ci in range(1, len(fig_cols) + 2):
            ws6.cell(r, ci).border = BORDER
    r_cmin = 5 + len(vnames) + 1
    r_cmax = r_cmin + 1
    ws6.cell(r_cmin, 1, "294-Cartesian Band Low")
    ws6.cell(r_cmax, 1, "294-Cartesian Band High")
    for ci, (fid, _) in enumerate(fig_cols, 2):
        ws6.cell(r_cmin, ci, b[fid][0]).number_format = "0.00"
        ws6.cell(r_cmax, ci, b[fid][1]).number_format = "0.00"
    for rr in (r_cmin, r_cmax):
        for ci in range(1, len(fig_cols) + 2):
            ws6.cell(rr, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
            ws6.cell(rr, ci).font = Font(name="Calibri", size=10, bold=True)
            ws6.cell(rr, ci).border = TOT_BORDER

    # ---- TAB 1: Executive_Capital (100% live formulas linking Tabs 2, 3, 4, and 6!) ----
    _banner(ws1, "Vestland Kystgjensidig Forsikring - 2027 Solvency-II 1-in-200 Net Catastrophe Capital Adequacy",
            "Net Margin = Allocated Capital - Base Loss - S1 Renewal Uplift - S2 Storm-Surge Loss + S3 Aggregate Treaty Recovery (NOK millions)", 12)
    h1 = ["Rank", "Zone", "Zone Name", "Allocated Capital", "Base Loss", "S1 Renewal Uplift",
          "S2 Cluster Loss", "S3 Treaty Recovery", "Net Capital Margin", "Band Low", "Band High", "Adequacy Tier"]
    for ci, t in enumerate(h1, 1):
        ws1.cell(4, ci, t)
    _hdr_style(ws1, 4, len(h1))
    col_by_z = {z: get_column_letter(5 + idx) for idx, z in enumerate(["SOGN-YTRE", "BERGEN-S", "HARD-FJORD", "SUNN-KYST", "NORD-FJORD", "HAUG-NES", "ROMS-BUKT"])}
    for idx, z in enumerate(order):
        r = 5 + idx
        d = zd[z]
        ws1.cell(r, 1, idx + 1)
        ws1.cell(r, 2, z).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 3, d["zone_name"])
        ws1.cell(r, 4, d["alloc_cap_nok_m"]).number_format = "0.00"
        ws1.cell(r, 5, d["base_loss_nok_m"]).number_format = "0.00"
        ws1.cell(r, 6, f"='S1_Renewal_Uplift'!J{row_z[z]}").number_format = "0.00"
        ws1.cell(r, 7, f"='S2_Surge_Cluster'!J{row_z[z]}").number_format = "0.00"
        ws1.cell(r, 8, f"='S3_Treaty_Replay'!C{s3_sum_row[z]}").number_format = "0.00"
        ws1.cell(r, 9, f"=D{r}-E{r}-F{r}-G{r}+H{r}").number_format = "0.00"
        ws1.cell(r, 9).font = Font(name="Calibri", size=10, bold=True)
        c_let = col_by_z[z]
        ws1.cell(r, 10, f"='Sensitivity_Variants'!{c_let}{r_cmin}").number_format = "0.00"
        ws1.cell(r, 11, f"='Sensitivity_Variants'!{c_let}{r_cmax}").number_format = "0.00"
        ws1.cell(r, 12, f'=IF(I{r}<0,"Capital Injection",IF(I{r}<35,"Watchlist","Adequate"))')
        ws1.cell(r, 12).fill = _tier_fill(d["adequacy_tier"])
        ws1.cell(r, 12).font = Font(name="Calibri", size=10, bold=True)
        for ci in range(1, 13):
            ws1.cell(r, ci).border = BORDER

    ws1.cell(12, 2, "PORTFOLIO")
    ws1.cell(12, 3, "Unweighted Mean (col I) / Sum (cols D-H)")
    for col_i in range(4, 9):
        cl = get_column_letter(col_i)
        ws1.cell(12, col_i, f"=SUM({cl}5:{cl}11)").number_format = "0.00"
    ws1.cell(12, 9, "=AVERAGE(I5:I11)").number_format = "0.00"
    ws1.cell(12, 10, f"='Sensitivity_Variants'!N{r_cmin}").number_format = "0.00"
    ws1.cell(12, 11, f"='Sensitivity_Variants'!N{r_cmax}").number_format = "0.00"
    ws1.cell(12, 12, "3 Inj | 2 Watch | 2 Adeq")
    for ci in range(1, 13):
        ws1.cell(12, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws1.cell(12, ci).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(12, ci).border = TOT_BORDER

    # Summary & Critical Components Block on Tab 1
    ws1.cell(14, 1, "Portfolio Subtotals & Critical Actuarial Components").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for ci, t in enumerate(["Metric ID", "Board Metric", "Golden Value", "Band Low", "Band High", "Units"], 1):
        ws1.cell(15, ci, t)
    _hdr_style(ws1, 15, 6, SLATE)
    summary_rows = [
        ("C1_SOGN", "Ytre Sogn Pending 2027 Renewal Uplift (C1)", "=F5", f"='Sensitivity_Variants'!B{r_cmin}", f"='Sensitivity_Variants'!B{r_cmax}", "NOK M"),
        ("C2_BERGEN", "Bergen South 1-in-200 Winter Storm-Surge Loss (C2)", "=G6", f"='Sensitivity_Variants'!C{r_cmin}", f"='Sensitivity_Variants'!C{r_cmax}", "NOK M"),
        ("C3_SPREAD", "Ytre Sogn Minus Hardanger Aggregate Treaty Recovery (C3)", "=H5-H7", f"='Sensitivity_Variants'!D{r_cmin}", f"='Sensitivity_Variants'!D{r_cmax}", "NOK M"),
        ("GRP_INJ", "Capital Injection Cohort Mean (SOGN, BERGEN, HARD)", "=AVERAGE(I5:I7)", f"='Sensitivity_Variants'!L{r_cmin}", f"='Sensitivity_Variants'!L{r_cmax}", "NOK M"),
        ("GRP_WATCH", "Watchlist Cohort Mean (SUNN-KYST, NORD-FJORD)", "=AVERAGE(I8:I9)", wm["watchlist_group_band_low_nok_m"], wm["watchlist_group_band_high_nok_m"], "NOK M"),
        ("GRP_ADEQ", "Adequate Cohort Mean (HAUG-NES, ROMS-BUKT)", "=AVERAGE(I10:I11)", f"='Sensitivity_Variants'!M{r_cmin}", f"='Sensitivity_Variants'!M{r_cmax}", "NOK M"),
        ("PORT_MEAN", "Full-Portfolio Unweighted Mean Net Capital Margin", "=I12", f"='Sensitivity_Variants'!N{r_cmin}", f"='Sensitivity_Variants'!N{r_cmax}", "NOK M"),
        ("SHORTFALL", "Total Portfolio Capital Shortfall Below 0.0 NOK M", "=-SUMIF(I5:I11,\"<0\")", f"='Sensitivity_Variants'!O{r_cmin}", f"='Sensitivity_Variants'!O{r_cmax}", "NOK M"),
    ]
    for i, (mid, lbl, fval, flo, fhi, unit) in enumerate(summary_rows):
        rr = 16 + i
        ws1.cell(rr, 1, mid).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 2, lbl)
        ws1.cell(rr, 3, fval).number_format = "0.00"
        ws1.cell(rr, 3).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 4, flo).number_format = "0.00"
        ws1.cell(rr, 5, fhi).number_format = "0.00"
        ws1.cell(rr, 6, unit)
        for ci in range(1, 7):
            ws1.cell(rr, ci).border = BORDER

    chart = BarChart()
    chart.type = "col"
    chart.title = "Projected 2027 Net Catastrophe Capital Margin by Zone (NOK M)"
    chart.y_axis.title = "NOK Millions"
    chart.add_data(Reference(ws1, min_col=9, min_row=4, max_row=11), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=2, min_row=5, max_row=11))
    chart.width = 16
    chart.height = 9.5
    ws1.add_chart(chart, "H14")

    for ws in (ws1, ws2, ws3, ws4, ws5, ws6):
        ws.views.sheetView[0].showGridLines = True
        for ci, col in enumerate(ws.columns, start=1):
            vals_len = [len(str(c.value or "")) for c in col[2:] if not str(c.value or "").startswith("=")]
            mx = max(vals_len) if vals_len else 12
            ws.column_dimensions[get_column_letter(ci)].width = max(12, min(36, mx + 4))

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)

    # Verify ZERO Excel formula errors via LibreOffice headless recalculation!
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, out_xlsx],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        eval_wb = load_workbook(os.path.join(td, XLSX_NAME), data_only=True)
        for sname in eval_wb.sheetnames:
            ews = eval_wb[sname]
            for row in ews.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str) and v.startswith("#"):
                        raise RuntimeError(f"Excel formula error {v} on {sname}")
        # Verify exact match of Executive_Capital margins against figures.json
        ew1 = eval_wb["Executive_Capital"]
        for idx, z in enumerate(order):
            val_xl = float(ew1.cell(5 + idx, 9).value)
            val_js = float(zd[z]["net_capital_margin_nok_m"])
            assert abs(val_xl - val_js) < 0.02, f"XLSX eval mismatch on {z}: {val_xl} vs {val_js}"
        sf_xl = float(ew1.cell(23, 3).value)
        assert abs(sf_xl - g["A_total_capital_shortfall_nok_m"]) < 0.02, f"XLSX shortfall mismatch: {sf_xl}"
    return out_xlsx


def _make_charts(fig, order, tmp_dir):
    zd = fig["zones"]
    # Chart 1: Zonal Net Capital Margin vs Reflex Route
    fig1, ax = plt.subplots(figsize=(6.4, 3.8), dpi=220)
    x = np.arange(len(order))
    gold_v = [zd[z]["net_capital_margin_nok_m"] for z in order]
    refl_v = [zd[z]["reflex_margin_nok_m"] for z in order]
    cols = ["#C0392B" if v < 0 else ("#D4AC0D" if v < 35 else "#1E8449") for v in gold_v]
    ax.bar(x - 0.18, gold_v, width=0.36, color=cols, label="Full Model (S1+S2+S3)")
    ax.bar(x + 0.18, refl_v, width=0.36, color="#95A5A6", alpha=0.85, label="Pooled / Linear / Pro-Rata Reflex")
    ax.axhline(0.0, color="#C0392B", linestyle="--", linewidth=1.1, label="Injection Hurdle (0.0)")
    ax.axhline(35.0, color="#1E8449", linestyle="--", linewidth=1.1, label="Adequate Hurdle (35.0)")
    ax.set_xticks(x)
    ax.set_xticklabels(order, rotation=24, ha="right", fontsize=8.5)
    ax.set_ylabel("2027 Net Capital Margin (NOK M)", fontsize=9)
    ax.set_title("2027 Solvency-II Net Capital Margin vs Standard Reflex", fontsize=10, fontweight="bold", color="#163A5F")
    ax.legend(fontsize=7.5, loc="upper left", frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig1.tight_layout()
    p1 = os.path.join(tmp_dir, "chart_margins.png")
    fig1.savefig(p1)
    plt.close(fig1)

    # Chart 2: Chronological Aggregate Treaty Exhaustion Curve
    trace = fig["writeup_metrics"]["s3_trace"]
    fig2, ax2 = plt.subplots(figsize=(6.2, 3.6), dpi=220)
    days = [e["day"] for e in trace]
    cum_g = [e["cum_gross"] for e in trace]
    rem_l = [e["rem_limit"] for e in trace]
    ax2.plot(days, cum_g, marker="o", linewidth=2.0, color="#163A5F", label="Cumulative Regional Gross Loss")
    ax2.plot(days, rem_l, marker="s", linewidth=2.0, color="#C0392B", label="Remaining Treaty Limit (185M Cap)")
    ax2.axhline(85.0, color="#D4AC0D", linestyle="--", linewidth=1.1, label="85M Deductible Attachment")
    ax2.set_xlabel("Winter Season Day (from 1 Nov 2026)", fontsize=9)
    ax2.set_ylabel("NOK Millions", fontsize=9)
    ax2.set_title("Chronological Aggregate Treaty Exhaustion (21 Events)", fontsize=10, fontweight="bold", color="#163A5F")
    ax2.legend(fontsize=7.5, loc="center right", frameon=False)
    ax2.grid(alpha=0.25)
    fig2.tight_layout()
    p2 = os.path.join(tmp_dir, "chart_treaty.png")
    fig2.savefig(p2)
    plt.close(fig2)
    return p1, p2


def _build_pptx(fig, order):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    c_navy = RGBColor(0x16, 0x3A, 0x5F)
    c_slate = RGBColor(0x2E, 0x5D, 0x88)
    c_dark = RGBColor(0x1F, 0x29, 0x37)
    c_muted = RGBColor(0x5A, 0x67, 0x76)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)

    zd = fig["zones"]
    g = fig["golden"]
    b = fig["bands"]
    wm = fig["writeup_metrics"]
    fl = fig["falsification"]

    def _hdr(slide, title, sub):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.18))
        bar.fill.solid()
        bar.fill.fore_color.rgb = c_navy
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.95))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(22), True, c_white
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = sub
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(12), RGBColor(0xD6, 0xE4, 0xF0)

    with tempfile.TemporaryDirectory() as td:
        p_m, p_t = _make_charts(fig, order, td)

        # Slide 1: Executive Recommendation & Capital Injection Summary
        s1 = prs.slides.add_slide(blank)
        _hdr(s1, "Vestland Kystgjensidig Forsikring: 2027 Solvency-II Catastrophe Capital Allocation",
             "1-in-200-Year Net Catastrophe Capital Adequacy | Extract Date: 2026-10-31 | Circular VKF-2027-02")
        tb1 = s1.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(5.8), Inches(5.6))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        bullets1 = [
            ("Pre-Winter Capital Injection (< 0.0 NOK M):",
             f"SOGN-YTRE ({zd['SOGN-YTRE']['net_capital_margin_nok_m']:.2f}), BERGEN-S ({zd['BERGEN-S']['net_capital_margin_nok_m']:.2f}), and HARD-FJORD ({zd['HARD-FJORD']['net_capital_margin_nok_m']:.2f} NOK M). Total shortfall: {g['A_total_capital_shortfall_nok_m']:.2f} NOK M (band {b['A_total_capital_shortfall_nok_m'][0]:.2f} to {b['A_total_capital_shortfall_nok_m'][1]:.2f})."),
            ("Watchlist (0.0 to < 35.0 NOK M):",
             f"SUNN-KYST ({zd['SUNN-KYST']['net_capital_margin_nok_m']:.2f}) and NORD-FJORD ({zd['NORD-FJORD']['net_capital_margin_nok_m']:.2f} NOK M); Watchlist mean {wm['watchlist_group_mean_nok_m']:.2f} NOK M."),
            ("Adequate (>= 35.0 NOK M):",
             f"HAUG-NES ({zd['HAUG-NES']['net_capital_margin_nok_m']:.2f}) and ROMS-BUKT ({zd['ROMS-BUKT']['net_capital_margin_nok_m']:.2f} NOK M); Adequate mean {g['A_adequate_group_mean_nok_m']:.2f} NOK M."),
            ("Portfolio Totals:",
             f"Seven-zone mean margin {g['A_portfolio_mean_margin_nok_m']:.2f} NOK M (Injection mean {g['A_injection_group_mean_nok_m']:.2f} NOK M); 0/294 Cartesian tier flips, 0/294 rank swaps, 0/6 perturbation flips."),
        ]
        for i, (lead, txt) in enumerate(bullets1):
            p = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
            p.space_after = Pt(14)
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(13), True, c_navy
            r2 = p.add_run()
            r2.text = txt
            r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(12.5), c_dark
        s1.shapes.add_picture(p_m, Inches(6.55), Inches(1.50), width=Inches(6.35))

        # Slide 2: Seven-Zone Capital Adequacy Table
        s2 = prs.slides.add_slide(blank)
        _hdr(s2, "Seven-Zone 2027 Solvency-II Capital Balance & Uncertainty Envelopes",
             "All amounts in NOK millions; ordered in strict ascending net capital margin order")
        tbl_s = s2.shapes.add_table(8, 9, Inches(0.45), Inches(1.48), Inches(12.4), Inches(4.9))
        tbl = tbl_s.table
        cols2 = ["Rank", "Zone", "Alloc Cap", "Base Loss", "S1 Uplift", "S2 Surge", "S3 Treaty", "Net Margin (Band)", "Tier"]
        for ci, h in enumerate(cols2):
            c = tbl.cell(0, ci)
            c.text = h
            c.fill.solid()
            c.fill.fore_color.rgb = c_navy
            p = c.text_frame.paragraphs[0]
            p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(10.5), True, c_white
        for idx, z in enumerate(order):
            d = zd[z]
            fid = f"A_{z.replace('-', '_')}"
            vals = [
                str(idx + 1), z, f"{d['alloc_cap_nok_m']:.1f}", f"{d['base_loss_nok_m']:.1f}",
                f"{d['c1_renewal_uplift_nok_m']:.2f}", f"{d['c2_cluster_surge_loss_nok_m']:.2f}",
                f"{d['c3_treaty_recovery_nok_m']:.2f}",
                f"{d['net_capital_margin_nok_m']:.2f} ({b[fid][0]:.2f}..{b[fid][1]:.2f})",
                d["adequacy_tier"],
            ]
            for ci, v in enumerate(vals):
                c = tbl.cell(idx + 1, ci)
                c.text = v
                p = c.text_frame.paragraphs[0]
                p.font.name, p.font.size, p.font.color.rgb = "Calibri", Pt(10), c_dark
                if ci in (1, 7, 8):
                    p.font.bold = True

        # Slide 3: Decisive Actuarial Drivers (C1, C2, C3) & Chronological Treaty Exhaustion
        s3 = prs.slides.add_slide(blank)
        _hdr(s3, "Three Independent Actuarial Drivers & Shared Aggregate Treaty Exhaustion",
             "Why naive direct and pooled-analytics routes misclassify all four open underwriting zones")
        tb3 = s3.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(5.9), Inches(5.6))
        tf3 = tb3.text_frame
        tf3.word_wrap = True
        bullets3 = [
            (f"C1 Ytre Sogn Renewal Uplift = {g['C1_sogn_renewal_uplift_nok_m']:.2f} NOK M:",
             f"Band {b['C1_sogn_renewal_uplift_nok_m'][0]:.2f} to {b['C1_sogn_renewal_uplift_nok_m'][1]:.2f} NOK M. Driven by {zd['SOGN-YTRE']['share_pending_pct']:.1f}% pending 2027 book with {zd['SOGN-YTRE']['share_low_elev_pend_pct']:.1f}% below +3.50 m NN2000 ({zd['SOGN-YTRE']['mean_vintage_yr']:.2f} yr mean vintage)."),
            (f"C2 Bergen South Winter Surge Loss = {g['C2_bergen_cluster_tail_nok_m']:.2f} NOK M:",
             f"Band {b['C2_bergen_cluster_tail_nok_m'][0]:.2f} to {b['C2_bergen_cluster_tail_nok_m'][1]:.2f} NOK M. Convex power-law exponent {zd['BERGEN-S']['surge_alpha']:.3f} compounded by +{zd['BERGEN-S']['cluster_amp_pct']:.1f}% 14-day Rossby-wave storm-cluster saturation."),
            (f"C3 Ytre Sogn Minus Hardanger Treaty Spread = {g['C3_sogn_minus_hard_treaty_spread_nok_m']:.2f} NOK M:",
             f"Band {b['C3_sogn_minus_hard_treaty_spread_nok_m'][0]:.2f} to {b['C3_sogn_minus_hard_treaty_spread_nok_m'][1]:.2f} NOK M. Early outer-coast storms exhaust the shared 185.0 NOK M regional aggregate limit before late-winter Hardanger cyclones arrive ({wm['c3_sogn_nok_m']:.2f} vs {wm['c3_hard_nok_m']:.2f} NOK M)."),
        ]
        for i, (lead, txt) in enumerate(bullets3):
            p = tf3.paragraphs[0] if i == 0 else tf3.add_paragraph()
            p.space_after = Pt(16)
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(12.5), True, c_slate
            r2 = p.add_run()
            r2.text = txt
            r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(12), c_dark
        s3.shapes.add_picture(p_t, Inches(6.6), Inches(1.62), width=Inches(6.25))

        # Slide 4: Historical Falsification (F1-F3) & Sensitivity Governance
        s4 = prs.slides.add_slide(blank)
        _hdr(s4, "Native-Unit Historical Verification (F1-F3) & 294-Combination Robustness",
             f"Composite empirical error 1.00x for Golden vs {fl['composite_rigorous']:.2f}x-{fl['composite_over']:.2f}x on rival shortcuts")
        tb4 = s4.shapes.add_textbox(Inches(0.6), Inches(1.52), Inches(12.1), Inches(5.3))
        tf4 = tb4.text_frame
        tf4.word_wrap = True
        bullets4 = [
            ("F1 Renewed 2026 Cohort Verification:",
             f"Golden vintage-age + low-elevation deductible reset achieves {fl['F1_golden_nok_m']:.2f} NOK M RMSE vs {fl['F1_reflex_nok_m']:.2f} NOK M flat portfolio average, {fl['F1_ofs_nok_m']:.2f} NOK M CPI-only, and {fl['F1_direct_nok_m']:.2f} NOK M zero uplift."),
            ("F2 2024-2026 Severe Multi-Storm Cluster Audit:",
             f"Golden convex power-law + 14-day saturation model achieves {fl['F2_golden_nok_m']:.2f} NOK M RMSE vs {fl['F2_reflex_nok_m']:.2f} NOK M linear surge regression, {fl['F2_ofs_nok_m']:.2f} NOK M unclustered power law, and {fl['F2_direct_nok_m']:.2f} NOK M mean severity."),
            ("F3 2019-2026 Aggregate Treaty Bordereau Replay:",
             f"Golden chronological replay achieves {fl['F3_golden_nok_m']:.2f} NOK M RMSE vs {fl['F3_reflex_nok_m']:.2f} NOK M pro-rata allocation, {fl['F3_ofs_nok_m']:.2f} NOK M severity-ordered cap, and {fl['F3_direct_nok_m']:.2f} NOK M standalone unexhausted quotes."),
            ("Cross-Specification & Perturbation Invariance:",
             f"All 20 OAT variants, all 294 Cartesian combinations (7 S1 x 7 S2 x 6 S3), and all 6 independent stream perturbations produce 0 tier flips and 0 rank swaps (minimum threshold margin {fig['min_margin_nok_m']:.2f} NOK M on {fig['min_margin_zone']})."),
        ]
        for i, (lead, txt) in enumerate(bullets4):
            p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
            p.space_after = Pt(16)
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(13.5), True, c_navy
            r2 = p.add_run()
            r2.text = txt
            r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13), c_dark

        # Slide 5: Board Action Plan & 2027 Treaty Restructuring Priorities
        s5 = prs.slides.add_slide(blank)
        _hdr(s5, "Pre-Winter Board Action Plan & 2027 Catastrophe Capital Governance",
             "Sequenced member capital injections and structural reinsurance adjustments prior to winter 2027")
        tb5 = s5.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.1), Inches(5.3))
        tf5 = tb5.text_frame
        tf5.word_wrap = True
        bullets5 = [
            (f"1. Authorize {g['A_total_capital_shortfall_nok_m']:.2f} NOK M Pre-Winter Capital Injection:",
             f"Fund Priority 1 SOGN-YTRE ({zd['SOGN-YTRE']['capital_shortfall_nok_m']:.2f} NOK M), Priority 2 BERGEN-S ({zd['BERGEN-S']['capital_shortfall_nok_m']:.2f} NOK M), and Priority 3 HARD-FJORD ({zd['HARD-FJORD']['capital_shortfall_nok_m']:.2f} NOK M) before seasonal exposure onset."),
            ("2. Address Low-Elevation Renewal Concentration (SOGN-YTRE & SUNN-KYST):",
             f"Accelerate actuarial re-inspection and staged storm-surge deductible restructuring across coastal parcels below +3.50 m NN2000 ahead of 2027 renewals."),
            ("3. Evaluate Reinstatement or Inner-Fjord Drop-Down Layer (HARD-FJORD):",
             f"Because early outer-coast storms exhaust the shared 185.0 NOK M regional aggregate limit prior to February-March inner-fjord storms, evaluate one paid reinstatement or a dedicated late-winter excess layer for 2028 renewal."),
        ]
        for i, (lead, txt) in enumerate(bullets5):
            p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
            p.space_after = Pt(18)
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(14), True, c_navy
            r2 = p.add_run()
            r2.text = txt
            r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13.5), c_dark

        out_pptx = os.path.join(GOLDEN_DIR, PPTX_NAME)
        prs.save(out_pptx)
    return out_pptx


def build_golden():
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)
    order = fig["priority_order"]

    out_xlsx = _build_xlsx(fig, order)
    out_pptx = _build_pptx(fig, order)

    postprocess.normalize_ooxml(
        out_xlsx, "Sindre Solberg", "Ingrid Haugen",
        "2026-10-30T13:15:00Z", "2026-10-31T08:42:18Z",
        title="Vestland Kystgjensidig 2027 Solvency-II Catastrophe Capital Reconciliation",
        excel=True, company=ORG,
    )
    postprocess.normalize_pptx(
        out_pptx, "Sindre Solberg", "Ingrid Haugen",
        "2026-10-30T15:10:00Z", "2026-10-31T09:24:36Z",
        title="Vestland Kystgjensidig 2027 Solvency-II Catastrophe Capital Board Briefing",
        company=ORG, revision=5, total_time=78,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        XLSX_NAME: dt.datetime(2026, 10, 31, 9, 42, 18, tzinfo=CET),
        PPTX_NAME: dt.datetime(2026, 10, 31, 10, 24, 36, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Oslo")
    print(f"Built {GOLDEN_ZIP} (PPTX + 6-tab live-formula XLSX verified via LibreOffice Calc).")


if __name__ == "__main__":
    build_golden()
