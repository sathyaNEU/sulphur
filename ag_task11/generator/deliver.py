#!/usr/bin/env python3
"""Generate golden deliverable for ag_task11: alpenmilch_promo_rollout_2027.xlsx (6-tab live-formula workbook).

Every calculated metric uses live Excel formulas verified via headless LibreOffice Calc recalculation,
polished for authentic corporate controlling presentation, scrubbed with postprocess.normalize_ooxml,
and packed into ag_task11/golden.zip.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

import openpyxl
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
CET = dt.timezone(dt.timedelta(hours=1))

NAVY = "163A5F"
SLATE = "2E5B88"
ICE = "EBF2F9"
ZEBRA = "F7FAFC"
GOLD_BG = "FFF7DF"
RED_BG = "FDECEC"
GREEN_BG = "EAF6EE"
BORDER_C = "CBD5E1"


def _thin():
    s = Side(border_style="thin", color=BORDER_C)
    return Border(left=s, right=s, top=s, bottom=s)


def _style_header(ws, row_idx, ncols, fill_hex=NAVY):
    hf = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor=fill_hex)
    bdr = _thin()
    for ci in range(1, ncols + 1):
        c = ws.cell(row_idx, ci)
        c.font = hf
        c.fill = fill
        c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row_idx].height = 24


def _autofit(ws, max_w=34):
    for ci, col in enumerate(ws.columns, start=1):
        mx = 0
        for cell in col:
            if cell.row <= 2:
                continue
            val = cell.value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                s = "123,456.78"
            mx = max(mx, len(s))
        ws.column_dimensions[get_column_letter(ci)].width = min(max_w, max(11, mx + 4))


def _verify_libreoffice_formulas(xlsx_path, figs):
    with tempfile.TemporaryDirectory(prefix="lo_ag11_") as td:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc = os.path.join(td, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(recalc, data_only=True)
        errs = []
        for name in wb.sheetnames:
            ws = wb[name]
            for r in ws.iter_rows(values_only=False):
                for c in r:
                    if isinstance(c.value, str) and c.value.startswith("#"):
                        errs.append((name, c.coordinate, c.value))
        assert not errs, f"LibreOffice formula errors: {errs}"

        ws_exec = wb["Executive_Summary"]
        order = figs["desc_order"]
        for i, b in enumerate(order, start=6):
            net_v = float(ws_exec[f"H{i}"].value)
            tier_v = str(ws_exec[f"I{i}"].value)
            exp_v = float(figs["banners"][b]["net_promo_margin_eur_k"])
            exp_t = figs["banners"][b]["authorization_tier"]
            assert abs(net_v - exp_v) < 0.02, f"Exec {b} mismatch: {net_v} vs {exp_v}"
            assert tier_v == exp_t, f"Exec tier {b} mismatch: {tier_v} vs {exp_t}"

        # Check summary KPI block (rows 15..21)
        g = figs["golden"]
        checks = [
            ("B15", g["A_hold_group_mean_eur_k"]),
            ("B16", figs["writeup_metrics"]["pilot_group_mean_eur_k"]),
            ("B17", g["A_authorize_group_mean_eur_k"]),
            ("B18", g["A_chain_mean_margin_eur_k"]),
            ("B19", g["A_authorized_chain_profit_eur_k"]),
            ("E15", g["C1_wien_iv_promo_margin_eur_k"]),
            ("E16", g["C2_graz_shelftag_dilution_eur_k"]),
            ("E17", g["C3_inns_staging_shortfall_eur_k"]),
        ]
        for coord, exp in checks:
            got = float(ws_exec[coord].value)
            assert abs(got - exp) < 0.02, f"Exec KPI {coord} mismatch: {got} vs {exp}"


def build_golden():
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    order = figs["desc_order"]
    wm = figs["writeup_metrics"]
    bdet = figs["banners"]
    fl = figs["falsification"]

    wb = Workbook()
    bdr = _thin()
    title_f = Font(name="Calibri", size=14, bold=True, color=NAVY)
    sub_f = Font(name="Calibri", size=9.5, italic=True, color="475569")
    bf = Font(name="Calibri", size=10)
    bold_f = Font(name="Calibri", size=10, bold=True)

    # ------------------------------------------------------------------
    # Tab 1: Executive_Summary
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Alpenmilch & Feinkost Genossenschaft | 2027 National Dairy Trade-Promotion Rollout Reconciliation"
    ws1["A1"].font = title_f
    ws1.merge_cells("A1:K1")
    ws1["A2"] = "Policy AFG-2027-01 | As of 2026-10-31 | All Monetary Figures in EUR Thousands (EUR k) | Ordered Descending by Projected Net Margin"
    ws1["A2"].font = sub_f
    ws1.merge_cells("A2:K2")

    hdr1 = [
        "Rank", "Banner Code", "Retail Partner Banner", "Causal Volume Margin (C1)",
        "Shelf-Tag Dilution (C2)", "Chilled Staging Shortfall (C3)", "Fixed Trade Fee",
        "Projected Net Margin", "Authorization Tier", "Band Low", "Band High",
    ]
    ws1.append([])
    ws1.append([])
    ws1.append(hdr1)
    _style_header(ws1, 5, len(hdr1))

    # Row index lookup on Banner_Contribution_Model (rows 5..11 match desc_order)
    for idx, b in enumerate(order, start=1):
        r = 5 + idx
        mr = 4 + idx
        bd = bdet[b]
        ws1.cell(r, 1, idx).alignment = Alignment(horizontal="center")
        ws1.cell(r, 2, b).font = bold_f
        ws1.cell(r, 3, bd["banner_name"])
        ws1.cell(r, 4, f"='Banner_Contribution_Model'!K{mr}").number_format = "#,##0.00"
        ws1.cell(r, 5, f"='Banner_Contribution_Model'!L{mr}").number_format = "#,##0.00"
        ws1.cell(r, 6, f"='Banner_Contribution_Model'!M{mr}").number_format = "#,##0.00"
        ws1.cell(r, 7, f"='Banner_Contribution_Model'!F{mr}").number_format = "#,##0.00"
        ws1.cell(r, 8, f"=D{r}-E{r}-F{r}-G{r}").number_format = "#,##0.00"
        ws1.cell(r, 9, f'=IF(H{r}<0,"Hold",IF(H{r}<120,"Conditional Pilot","Authorize"))').alignment = Alignment(horizontal="center")
        ws1.cell(r, 10, f"='Sensitivity_Falsification'!C{mr}").number_format = "#,##0.00"
        ws1.cell(r, 11, f"='Sensitivity_Falsification'!D{mr}").number_format = "#,##0.00"

        tier_fill = GREEN_BG if bd["authorization_tier"] == "Authorize" else (GOLD_BG if bd["authorization_tier"] == "Conditional Pilot" else RED_BG)
        for ci in range(1, 12):
            c = ws1.cell(r, ci)
            if ci != 2:
                c.font = bold_f if ci in (8, 9) else bf
            c.border = bdr
            if ci in (8, 9):
                c.fill = PatternFill("solid", fgColor=tier_fill)
            elif idx % 2 == 0:
                c.fill = PatternFill("solid", fgColor=ZEBRA)

    # KPI Summary Block (rows 14..19)
    ws1["A14"] = "Chain & Cohort Rollout Summary (EUR k)"
    ws1["A14"].font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    ws1["A14"].fill = PatternFill("solid", fgColor=SLATE)
    ws1["B14"] = "Golden Value"
    ws1["C14"] = "18-Variant / 216-Combo Band"
    _style_header(ws1, 14, 3, fill_hex=SLATE)

    ws1["D14"] = "Decisive Driver Diagnostic (EUR k)"
    ws1["E14"] = "Golden Value"
    ws1["F14"] = "Cross-Spec Band"
    for ci in (4, 5, 6):
        c = ws1.cell(14, ci)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=SLATE)
        c.border = bdr
        c.alignment = Alignment(horizontal="center")

    bands = figs["bands"]
    kpis_left = [
        ("Hold Group Mean Margin (< 0.0 EUR k)", '=AVERAGEIF(I6:I12,"Hold",H6:H12)', f"{bands['A_hold_group_mean_eur_k'][0]:.2f} to {bands['A_hold_group_mean_eur_k'][1]:.2f}"),
        ("Conditional Pilot Group Mean Margin (0.0 to < 120.0 EUR k)", '=AVERAGEIF(I6:I12,"Conditional Pilot",H6:H12)', f"{wm['pilot_group_band_low_eur_k']:.2f} to {wm['pilot_group_band_high_eur_k']:.2f}"),
        ("Authorize Group Mean Margin (>= 120.0 EUR k)", '=AVERAGEIF(I6:I12,"Authorize",H6:H12)', f"{bands['A_authorize_group_mean_eur_k'][0]:.2f} to {bands['A_authorize_group_mean_eur_k'][1]:.2f}"),
        ("Full-Chain Mean Net Margin (All 7 Banners)", "=AVERAGE(H6:H12)", f"{bands['A_chain_mean_margin_eur_k'][0]:.2f} to {bands['A_chain_mean_margin_eur_k'][1]:.2f}"),
        ("Total Profit Across Positive-Margin Banners", '=SUMIF(H6:H12,">0")', f"{bands['A_authorized_chain_profit_eur_k'][0]:.2f} to {bands['A_authorized_chain_profit_eur_k'][1]:.2f}"),
    ]
    wien_r = 6 + order.index("WIEN-OST")
    graz_r = 6 + order.index("GRAZ-STEI")
    inns_r = 6 + order.index("INNS-TIR")
    kpis_right = [
        ("Wien Ost Incremental Volume Margin (C1)", f"=D{wien_r}", f"{bands['C1_wien_iv_promo_margin_eur_k'][0]:.2f} to {bands['C1_wien_iv_promo_margin_eur_k'][1]:.2f}"),
        ("Graz Steiermark Shelf-Tag Dilution (C2)", f"=E{graz_r}", f"{bands['C2_graz_shelftag_dilution_eur_k'][0]:.2f} to {bands['C2_graz_shelftag_dilution_eur_k'][1]:.2f}"),
        ("Innsbruck Tirol Staging Shortfall Cost (C3)", f"=F{inns_r}", f"{bands['C3_inns_staging_shortfall_eur_k'][0]:.2f} to {bands['C3_inns_staging_shortfall_eur_k'][1]:.2f}"),
        ("Cartesian Tier Flips / Rank Swaps (216 Combos)", "0 / 0", "6 S1 x 6 S2 x 6 S3"),
        ("Empirical Falsification Composite Ratio (F1-F3)", "1.00x", f"Rivals {fl['composite_ofs']:.2f}x to {fl['composite_over']:.2f}x"),
    ]
    for offset in range(5):
        r = 15 + offset
        lbl, frm, bnd = kpis_left[offset]
        ws1.cell(r, 1, lbl).font = bold_f if offset in (3, 4) else bf
        c_v = ws1.cell(r, 2, frm)
        c_v.font = bold_f
        c_v.number_format = "#,##0.00"
        ws1.cell(r, 3, bnd).font = bf
        for ci in (1, 2, 3):
            ws1.cell(r, ci).border = bdr
            if offset % 2 == 1:
                ws1.cell(r, ci).fill = PatternFill("solid", fgColor=ZEBRA)

        rlbl, rfrm, rbnd = kpis_right[offset]
        ws1.cell(r, 4, rlbl).font = bf
        c_rv = ws1.cell(r, 5, rfrm)
        c_rv.font = bold_f
        if isinstance(rfrm, str) and rfrm.startswith("="):
            c_rv.number_format = "#,##0.00"
        ws1.cell(r, 6, rbnd).font = bf
        for ci in (4, 5, 6):
            ws1.cell(r, ci).border = bdr
            if offset % 2 == 1:
                ws1.cell(r, ci).fill = PatternFill("solid", fgColor=ZEBRA)

    # BarChart on Executive_Summary
    ch1 = BarChart()
    ch1.type = "col"
    ch1.style = 10
    ch1.title = "Projected 2027 Net Promotional Contribution Margin (EUR k)"
    ch1.y_axis.title = "EUR Thousands"
    ch1.x_axis.title = "Retail Partner Banner"
    data_ref = Reference(ws1, min_col=8, min_row=5, max_row=12)
    cats_ref = Reference(ws1, min_col=2, min_row=6, max_row=12)
    ch1.add_data(data_ref, titles_from_data=True)
    ch1.set_categories(cats_ref)
    ch1.legend = None
    ch1.width = 18
    ch1.height = 10
    ws1.add_chart(ch1, "A21")

    # ------------------------------------------------------------------
    # Tab 2: Banner_Contribution_Model
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Banner_Contribution_Model")
    ws2["A1"] = "2027 Commercial Contribution Margin Model (Live Formula Reconciliation Across All 7 Active Banners)"
    ws2["A1"].font = title_f
    ws2.merge_cells("A1:O1")
    ws2["A2"] = "Policy Constants: C1 Pack Conversion = 0.25 | C2 Shelf-Tag Conversion = 0.42 | Hurdles: Hold < 0.0, Pilot 0.0-120.0, Authorize >= 120.0 EUR k"
    ws2["A2"].font = sub_f
    ws2.merge_cells("A2:O2")
    ws2["A3"] = "C1_Scale"
    ws2["B3"] = 0.25
    ws2["C3"] = "C2_Scale"
    ws2["D3"] = 0.42

    hdr2 = [
        "Banner Code", "Banner Name", "Depot", "Promo Weeks", "Weekly Base Cases (k)",
        "Fixed Trade Fee (EUR k)", "Planned Discount", "Regular Unit Margin (EUR)",
        "Causal Elasticity (2SLS)", "Blended Infra Rate",
        "C1 Volume Margin (EUR k)", "C2 Shelf-Tag Dilution (EUR k)",
        "C3 Staging Shortfall (EUR k)", "Net Contribution Margin (EUR k)", "Authorization Tier",
    ]
    ws2.append(hdr2)
    _style_header(ws2, 4, len(hdr2))

    for idx, b in enumerate(order, start=1):
        r = 4 + idx
        bd = bdet[b]
        ws2.cell(r, 1, b).font = bold_f
        ws2.cell(r, 2, bd["banner_name"])
        ws2.cell(r, 3, bd["depot_code"])
        ws2.cell(r, 4, bd["promo_weeks"])
        ws2.cell(r, 5, bd["base_wk_cases"]).number_format = "0.0"
        ws2.cell(r, 6, bd["fixed_fee_eur_k"]).number_format = "#,##0.00"
        ws2.cell(r, 7, bd["planned_disc"]).number_format = "0.0%"
        ws2.cell(r, 8, bd["unit_margin_eur"]).number_format = "0.00"
        ws2.cell(r, 9, f"='IV_Elasticity_Audit'!D{r}").number_format = "0.0000"
        ws2.cell(r, 10, f"='MultiChannel_Dilution'!I{r}").number_format = "0.0000"
        ws2.cell(r, 11, f"=D{r}*E{r}*(I{r}*G{r})*(H{r}*(1-G{r}))*$B$3").number_format = "#,##0.00"
        ws2.cell(r, 12, f"=D{r}*E{r}*G{r}*H{r}*J{r}*$D$3").number_format = "#,##0.00"
        ws2.cell(r, 13, f"='ColdStore_Staging_Replay'!H{r}").number_format = "#,##0.00"
        ws2.cell(r, 14, f"=K{r}-L{r}-M{r}-F{r}").number_format = "#,##0.00"
        ws2.cell(r, 15, f'=IF(N{r}<0,"Hold",IF(N{r}<120,"Conditional Pilot","Authorize"))').alignment = Alignment(horizontal="center")
        for ci in range(1, 16):
            ws2.cell(r, ci).border = bdr
            if ci != 1:
                ws2.cell(r, ci).font = bold_f if ci in (14, 15) else bf

    # Totals row
    tr = 12
    ws2.cell(tr, 1, "CHAIN TOTAL / MEAN").font = bold_f
    ws2.cell(tr, 6, "=SUM(F5:F11)").number_format = "#,##0.00"
    ws2.cell(tr, 11, "=SUM(K5:K11)").number_format = "#,##0.00"
    ws2.cell(tr, 12, "=SUM(L5:L11)").number_format = "#,##0.00"
    ws2.cell(tr, 13, "=SUM(M5:M11)").number_format = "#,##0.00"
    ws2.cell(tr, 14, "=AVERAGE(N5:N11)").number_format = "#,##0.00"
    ws2.cell(tr, 15, "Chain Mean").alignment = Alignment(horizontal="center")
    for ci in range(1, 16):
        ws2.cell(tr, ci).font = bold_f
        ws2.cell(tr, ci).fill = PatternFill("solid", fgColor=ICE)
        ws2.cell(tr, ci).border = bdr

    # ------------------------------------------------------------------
    # Tab 3: IV_Elasticity_Audit (S1)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("IV_Elasticity_Audit")
    ws3["A1"] = "2SLS Instrumental-Variable Promotional Elasticity Audit (Farm-Gate Raw Milk & Packaging Resin Instruments)"
    ws3["A1"].font = title_f
    ws3.merge_cells("A1:I1")
    ws3["A2"] = "Store-Week Conformed Scanner & Commodity Cost Panel (2024-2026) | Comparison Against Endogenous OLS and Seasonal-FE OLS"
    ws3["A2"].font = sub_f
    ws3.merge_cells("A2:I2")
    ws3.append([])
    hdr3 = [
        "Banner Code", "Banner Name", "Store-Weeks (n)", "2SLS Causal Elasticity",
        "Endogenous OLS Elasticity", "Seasonal-FE OLS Elasticity", "OLS Bias (OLS - 2SLS)",
        "1st-Stage Joint F-Stat", "C1 Volume Margin (EUR k)",
    ]
    ws3.append(hdr3)
    _style_header(ws3, 4, len(hdr3))

    for idx, b in enumerate(order, start=1):
        r = 4 + idx
        bd = bdet[b]
        ws3.cell(r, 1, b).font = bold_f
        ws3.cell(r, 2, bd["banner_name"])
        ws3.cell(r, 3, bd["n_store_weeks"]).number_format = "#,##0"
        ws3.cell(r, 4, bd["beta_iv"]).number_format = "0.0000"
        ws3.cell(r, 5, bd["beta_ols"]).number_format = "0.0000"
        ws3.cell(r, 6, bd["beta_ols_fe"]).number_format = "0.0000"
        ws3.cell(r, 7, f"=E{r}-D{r}").number_format = "+0.0000;-0.0000;0.0000"
        ws3.cell(r, 8, bd["first_stage_f"]).number_format = "#,##0.1"
        ws3.cell(r, 9, f"='Banner_Contribution_Model'!K{r}").number_format = "#,##0.00"
        for ci in range(1, 10):
            ws3.cell(r, ci).border = bdr
            if ci != 1:
                ws3.cell(r, ci).font = bold_f if ci in (4, 9) else bf

    # ------------------------------------------------------------------
    # Tab 4: MultiChannel_Dilution (S2)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("MultiChannel_Dilution")
    ws4["A1"] = "Multi-Channel Shelf-Tag Inframarginal Margin Dilution Model (Brand App, Retailer Loyalty & Anonymous Cash)"
    ws4["A1"].font = title_f
    ws4.merge_cells("A1:K1")
    ws4["A2"] = "Event-Aggregated 2025-2026 Basket Dilution Rates Weighted by Banner POS Checkout Mix | Audited Against 2026 Control Stores (F2)"
    ws4["A2"].font = sub_f
    ws4.merge_cells("A2:K2")
    ws4.append([])
    hdr4 = [
        "Banner Code", "Events Audited", "App Share", "Loyalty Share", "Cash Share",
        "App Infra Rate", "Loyalty Infra Rate", "Cash Infra Rate", "Blended Infra Rate",
        "F2 Pred vs Obs (EUR/100c)", "C2 Dilution Cost (EUR k)",
    ]
    ws4.append(hdr4)
    _style_header(ws4, 4, len(hdr4))

    for idx, b in enumerate(order, start=1):
        r = 4 + idx
        bd = bdet[b]
        ws4.cell(r, 1, b).font = bold_f
        ws4.cell(r, 2, bd["n_basket_events"]).number_format = "#,##0"
        ws4.cell(r, 3, bd["sh_app"]).number_format = "0.0%"
        ws4.cell(r, 4, bd["sh_loy"]).number_format = "0.0%"
        ws4.cell(r, 5, bd["sh_cash"]).number_format = "0.0%"
        ws4.cell(r, 6, bd["rate_app"]).number_format = "0.0000"
        ws4.cell(r, 7, bd["rate_loy"]).number_format = "0.0000"
        ws4.cell(r, 8, bd["rate_cash"]).number_format = "0.0000"
        ws4.cell(r, 9, f"=C{r}*F{r}+D{r}*G{r}+E{r}*H{r}").number_format = "0.0000"
        ws4.cell(r, 10, f"{bd['f2_pred_eur']:.2f} vs {bd['f2_obs_eur']:.2f}").alignment = Alignment(horizontal="center")
        ws4.cell(r, 11, f"='Banner_Contribution_Model'!L{r}").number_format = "#,##0.00"
        for ci in range(1, 12):
            ws4.cell(r, ci).border = bdr
            if ci != 1:
                ws4.cell(r, ci).font = bold_f if ci in (9, 11) else bf

    # ------------------------------------------------------------------
    # Tab 5: ColdStore_Staging_Replay (S3)
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("ColdStore_Staging_Replay")
    ws5["A1"] = "2027 12-Week Chilled Cold-Store Staging Replay (Net of Baseline Occupancy & Ring-Fenced Export Bays)"
    ws5["A1"].font = title_f
    ws5.merge_cells("A1:I1")
    ws5["A2"] = "Top Table: Banner Summary Linked to 84 Active Weekly Campaign Rows Below (Exact Formula Replay)"
    ws5["A2"].font = sub_f
    ws5.merge_cells("A2:I2")
    ws5.append([])
    hdr5a = [
        "Banner Code", "Depot", "Physical Cap (Pallets)", "Peak Export Hold (Pallets)",
        "Binding Weeks (of 12)", "Total Shortfall (Pallets)", "Penalty (EUR k/Pallet)",
        "C3 Staging Shortfall Cost (EUR k)", "Region",
    ]
    ws5.append(hdr5a)
    _style_header(ws5, 4, len(hdr5a))

    # Weekly schedule detail starts at row 15 (header row 14, data rows 15..98 = 84 rows)
    ws5.cell(13, 1, "Active 2027 12-Week Campaign Staging Schedule (All 7 Depots, 84 Active Rows)").font = bold_f
    hdr5b = [
        "Banner Code", "Week #", "Week Start Date", "Physical Cap", "Baseline Occ",
        "Ring-Fenced Export", "Net Available Headroom", "Planned Promo Demand", "Weekly Shortfall (Pallets)",
    ]
    for ci, h in enumerate(hdr5b, start=1):
        ws5.cell(14, ci, h)
    _style_header(ws5, 14, len(hdr5b), fill_hex=SLATE)

    all_traces = wm["all_weekly_traces"]
    w_row = 15
    for b in order:
        for wt in all_traces[b]:
            ws5.cell(w_row, 1, b).font = bf
            ws5.cell(w_row, 2, wt["week"]).alignment = Alignment(horizontal="center")
            ws5.cell(w_row, 3, wt["date"]).alignment = Alignment(horizontal="center")
            ws5.cell(w_row, 4, wt["phys_cap"]).number_format = "0.0"
            ws5.cell(w_row, 5, wt["base_occ"]).number_format = "0.0"
            ws5.cell(w_row, 6, wt["export_hold"]).number_format = "0.0"
            ws5.cell(w_row, 7, f"=MAX(0,D{w_row}-E{w_row}-F{w_row})").number_format = "0.0"
            ws5.cell(w_row, 8, wt["promo_demand"]).number_format = "0.0"
            ws5.cell(w_row, 9, f"=MAX(0,H{w_row}-G{w_row})").number_format = "0.0"
            for ci in range(1, 10):
                ws5.cell(w_row, ci).border = bdr
                ws5.cell(w_row, ci).font = bf
            w_row += 1

    last_w = w_row - 1
    for idx, b in enumerate(order, start=1):
        r = 4 + idx
        bd = bdet[b]
        ws5.cell(r, 1, b).font = bold_f
        ws5.cell(r, 2, bd["depot_code"])
        ws5.cell(r, 3, bd["phys_cap_pallets"]).number_format = "0.0"
        ws5.cell(r, 4, bd["peak_export_pallets"]).number_format = "0.0"
        ws5.cell(r, 5, f'=COUNTIFS($A$15:$A${last_w},A{r},$I$15:$I${last_w},">0")').alignment = Alignment(horizontal="center")
        ws5.cell(r, 6, f"=SUMIF($A$15:$A${last_w},A{r},$I$15:$I${last_w})").number_format = "#,##0.0"
        ws5.cell(r, 7, bd["penalty_per_pallet_k"]).number_format = "0.00"
        ws5.cell(r, 8, f"=F{r}*G{r}").number_format = "#,##0.00"
        ws5.cell(r, 9, bd["region"])
        for ci in range(1, 10):
            ws5.cell(r, ci).border = bdr
            if ci != 1:
                ws5.cell(r, ci).font = bold_f if ci == 8 else bf

    # ------------------------------------------------------------------
    # Tab 6: Sensitivity_Falsification
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("Sensitivity_Falsification")
    ws6["A1"] = "Cross-Specification Uncertainty Bands (18 Variants / 216 Cartesian Combos) & Empirical Falsification F1-F3"
    ws6["A1"].font = title_f
    ws6.merge_cells("A1:I1")
    ws6["A2"] = "0/216 Cartesian Tier Flips | 0/216 Rank Swaps | 0/6 Stream Perturbation Flips | Native-Unit Out-of-Sample Empirical Tests"
    ws6["A2"].font = sub_f
    ws6.merge_cells("A2:I2")
    ws6.append([])
    hdr6a = [
        "Banner Code", "Golden Net Margin (EUR k)", "216-Combo Band Low", "216-Combo Band High",
        "Band Width", "Reflex Route (EUR k)", "Direct Route (EUR k)", "Golden Tier", "Reflex Tier (Wrong)",
    ]
    ws6.append(hdr6a)
    _style_header(ws6, 4, len(hdr6a))

    for idx, b in enumerate(order, start=1):
        r = 4 + idx
        bd = bdet[b]
        ws6.cell(r, 1, b).font = bold_f
        ws6.cell(r, 2, f"='Banner_Contribution_Model'!N{r}").number_format = "#,##0.00"
        ws6.cell(r, 3, bd["band_low_eur_k"]).number_format = "#,##0.00"
        ws6.cell(r, 4, bd["band_high_eur_k"]).number_format = "#,##0.00"
        ws6.cell(r, 5, f"=D{r}-C{r}").number_format = "#,##0.00"
        ws6.cell(r, 6, bd["reflex_margin_eur_k"]).number_format = "#,##0.00"
        ws6.cell(r, 7, bd["direct_margin_eur_k"]).number_format = "#,##0.00"
        ws6.cell(r, 8, bd["authorization_tier"]).alignment = Alignment(horizontal="center")
        ws6.cell(r, 9, "Authorize").alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws6.cell(r, ci).border = bdr
            if ci != 1:
                ws6.cell(r, ci).font = bold_f if ci == 2 else bf

    ws6.cell(14, 1, "Empirical Falsification Diagnostics (2024-2026 Held-Out Audits F1-F3)").font = bold_f
    hdr6b = ["Route / Estimator", "F1 Pass-Through RMSE (Lift)", "F2 Control-Store RMSE (EUR/100c)", "F3 Stockout RMSE (Pallets)", "Composite Ratio vs Golden"]
    for ci, h in enumerate(hdr6b, start=1):
        ws6.cell(15, ci, h)
    _style_header(ws6, 15, len(hdr6b), fill_hex=SLATE)

    fal_rows = [
        ("Golden (2SLS IV + 3-Channel + Weekly Export-Net Replay)", fl["F1_golden_lift"], fl["F2_golden_eur"], fl["F3_golden_pallets"], fl["composite_golden"]),
        ("One-Fact Shortcuts (OLS+FE / No-Cash / Avg-Export)", fl["F1_ofs_lift"], fl["F2_ofs_eur"], fl["F3_ofs_pallets"], fl["composite_ofs"]),
        ("Reflex Standard Route (OLS / App-Only / Phys-Cap)", fl["F1_reflex_lift"], fl["F2_reflex_eur"], fl["F3_reflex_pallets"], fl["composite_rigorous"]),
        ("Direct Raw Route (Naive Lift / Zero Dilution / Zero Shortfall)", fl["F1_direct_lift"], fl["F2_direct_eur"], fl["F3_direct_pallets"], fl["composite_direct"]),
        ("Over-Correction Cutoff Route", fl["F1_over_lift"], fl["F2_over_eur"], fl["F3_over_pallets"], fl["composite_over"]),
    ]
    for off, (rname, e1, e2, e3, comp) in enumerate(fal_rows):
        r = 16 + off
        ws6.cell(r, 1, rname).font = bold_f if off == 0 else bf
        ws6.cell(r, 2, e1).number_format = "0.000"
        ws6.cell(r, 3, e2).number_format = "0.00"
        ws6.cell(r, 4, e3).number_format = "0.00"
        ws6.cell(r, 5, comp).number_format = '0.00"x"'
        for ci in range(1, 6):
            ws6.cell(r, ci).border = bdr
            if off == 0:
                ws6.cell(r, ci).fill = PatternFill("solid", fgColor=GREEN_BG)

    for ws in wb.worksheets:
        _autofit(ws)
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    xlsx_path = os.path.join(GOLDEN_DIR, "alpenmilch_promo_rollout_2027.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, "Lukas Gruber", "Katharina Bauer",
        "2026-10-31T10:15:00Z", "2026-10-31T14:40:00Z",
        title="Alpenmilch & Feinkost 2027 National Dairy Trade-Promotion Rollout Reconciliation",
        excel=True, company="Alpenmilch & Feinkost Genossenschaft",
    )
    _verify_libreoffice_formulas(xlsx_path, figs)

    postprocess.own_mtimes(GOLDEN_DIR, {
        "alpenmilch_promo_rollout_2027.xlsx": dt.datetime(2026, 10, 31, 14, 42, 18, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Vienna")
    print(f"Built {GOLDEN_ZIP} (6-tab live-formula alpenmilch_promo_rollout_2027.xlsx verified via LibreOffice Calc).")


if __name__ == "__main__":
    build_golden()
