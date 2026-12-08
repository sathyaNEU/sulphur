#!/usr/bin/env python3
"""Build ag_task10 v2 golden deliverables: vestland_cat_capital_2027.pptx + 6-tab live-formula vestland_cat_capital_2027.xlsx."""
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
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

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
ZEBRA = "F8FAFC"
INJ_FILL = "FCE8E6"
WATCH_FILL = "FEF7E0"
ADEQ_FILL = "E6F4EA"


def _verify_libreoffice_formulas(xlsx_path, figs):
    with tempfile.TemporaryDirectory(prefix="lo_ag10_") as td:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        out_fp = os.path.join(td, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(out_fp, data_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith(("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")):
                        raise AssertionError(f"Excel formula error in {ws.title}: {val}")
        ws_mod = wb["Zone_Capital_Model"]
        order = figs["desc_order"]
        for idx, z in enumerate(order, start=1):
            r = 4 + idx
            net_v = float(ws_mod.cell(r, 9).value)
            exp_v = figs["zones"][z]["net_margin_m"]
            assert abs(net_v - exp_v) < 1e-3, f"LibreOffice formula mismatch on {z}: {net_v} vs {exp_v}"
        pm_v = float(ws_mod.cell(12, 9).value)
        assert abs(pm_v - figs["golden"]["A_portfolio_mean_margin_m"]) < 1e-3, "Portfolio mean mismatch"
        sh_v = float(ws_mod.cell(12, 12).value)
        assert abs(sh_v - figs["golden"]["A_total_shortfall_m"]) < 1e-3, "Shortfall sum mismatch"


def _build_xlsx(figs, order):
    wb = openpyxl.Workbook()
    zd = figs["zones"]
    fp = figs["fitted_params"]
    fl = figs["falsification"]
    wm = figs["writeup_metrics"]

    title_f = Font(name="Calibri", size=13, bold=True, color=NAVY)
    sub_f = Font(name="Calibri", size=10, italic=True, color="475569")
    hdr_f = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bf = Font(name="Calibri", size=10)
    bold_f = Font(name="Calibri", size=10, bold=True)
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_hdr(ws, row_idx, ncols, fill_hex=NAVY):
        fill = PatternFill("solid", fgColor=fill_hex)
        for ci in range(1, ncols + 1):
            c = ws.cell(row_idx, ci)
            c.fill = fill
            c.font = hdr_f
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr

    def _autofit(ws):
        for ci, col in enumerate(ws.columns, start=1):
            w = max((len(str(x.value or "")) for x in col if not isinstance(x, openpyxl.cell.cell.MergedCell)), default=10) + 3
            ws.column_dimensions[get_column_letter(ci)].width = min(max(w, 12), 42)

    # Tab 1: Executive_Summary
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    ws1["A1"] = "Vestland Kystgjensidig Forsikring - 2027 Solvency-II 1-in-200 Catastrophe Capital Allocation"
    ws1["A1"].font = title_f
    ws1.merge_cells("A1:G1")
    ws1["A2"] = "Standard VKF-2027-02 | Adequate >= 35.0 NOK M | Watchlist 0.0 to < 35.0 NOK M | Capital Injection < 0.0 NOK M"
    ws1["A2"].font = sub_f
    ws1.merge_cells("A2:G2")
    ws1.append([])
    ws1.append(["Key Solvency Metric", "Value", "Units", "Cross-Spec Range", "Governance Benchmark"])
    _style_hdr(ws1, 4, 5)
    b = figs["bands"]
    kpi_rows = [
        ("Portfolio Mean Net Capital Margin (Unweighted, 7 Zones)", "='Zone_Capital_Model'!I12", "NOK M", f"{b['A_portfolio_mean_margin_m'][0]:.2f} to {b['A_portfolio_mean_margin_m'][1]:.2f}", "7 Active 2027 Zones"),
        ("Total Pre-Winter Solvency Capital Shortfall (< 0.0 NOK M)", "='Zone_Capital_Model'!L12", "NOK M", f"{b['A_total_shortfall_m'][0]:.2f} to {b['A_total_shortfall_m'][1]:.2f}", "sum max(0, -Net Margin)"),
        ("SOGN-YTRE 1-in-200 Inundated Floor Area (Component 1)", "='Coastal_Exposure_Schedule'!H11", "ksqm", f"{b['C1_sogn_dmg_ksqm'][0]:.2f} to {b['C1_sogn_dmg_ksqm'][1]:.2f}", "Per-Zone Deconvolution"),
        ("BERGEN-S 1-in-200 Contractor Unit Repair Cost (Component 2)", "='Repair_Cost_Schedule'!F10", "NOK k/sqm", f"{b['C2_bergen_unit_cost_k'][0]:.2f} to {b['C2_bergen_unit_cost_k'][1]:.2f}", "Simultaneous 7-Zone Load"),
        ("Remaining 2027 Coastal-Surge Aggregate Treaty Pool (Component 3)", "='Aggregate_Treaty_Schedule'!C7", "NOK M", f"{b['C3_remaining_treaty_m'][0]:.2f} to {b['C3_remaining_treaty_m'][1]:.2f}", "NAO = 2.40 Regime"),
    ]
    for ri, row in enumerate(kpi_rows, start=5):
        for ci, val in enumerate(row, start=1):
            c = ws1.cell(ri, ci, val)
            c.border = bdr
            c.font = bold_f if ci in (1, 2) else bf
            if ci == 2:
                c.number_format = "0.00"

    ws1.cell(12, 1, "Zone Adequacy Ranking (Descending Projected Net Capital Margin)").font = bold_f
    hdr1b = ["Rank", "Zone Code", "Underwriting Zone", "Net Capital Margin (NOK M)", "Shortfall (NOK M)", "216-Combo Range (NOK M)", "Adequacy Tier"]
    for ci, h in enumerate(hdr1b, start=1):
        ws1.cell(13, ci, h)
    _style_hdr(ws1, 13, len(hdr1b), fill_hex=SLATE)
    for idx, z in enumerate(order, start=1):
        r_src = 4 + idx
        r = 13 + idx
        t = zd[z]["adequacy_tier"]
        fill_c = ADEQ_FILL if t == "Adequate" else (WATCH_FILL if t == "Watchlist" else INJ_FILL)
        ws1.cell(r, 1, idx).alignment = Alignment(horizontal="center")
        ws1.cell(r, 2, z).font = bold_f
        ws1.cell(r, 3, zd[z]["zone_name"])
        ws1.cell(r, 4, f"='Zone_Capital_Model'!I{r_src}").number_format = "0.00"
        ws1.cell(r, 5, f"='Zone_Capital_Model'!L{r_src}").number_format = "0.00"
        ws1.cell(r, 6, f"{zd[z]['band_low_m']:.2f} to {zd[z]['band_high_m']:.2f}").alignment = Alignment(horizontal="center")
        ws1.cell(r, 7, f"='Zone_Capital_Model'!M{r_src}").alignment = Alignment(horizontal="center")
        for ci in range(1, 8):
            c = ws1.cell(r, ci)
            c.border = bdr
            if ci not in (2,):
                c.font = bold_f if ci in (4, 7) else bf
            if ci == 7:
                c.fill = PatternFill("solid", fgColor=fill_c)

    # Tab 2: Zone_Capital_Model (live linked formulas!)
    ws2 = wb.create_sheet("Zone_Capital_Model")
    ws2["A1"] = "2027 Solvency-II 1-in-200 Zone Catastrophe Capital Model (VKF-2027-02)"
    ws2["A1"].font = title_f
    ws2.merge_cells("A1:M1")
    ws2["A2"] = "Net Capital Margin = Allocated Capital - (Inundated Floor Area ksqm * Contractor Unit Cost NOK k/sqm) + Pro-Rata Remaining Aggregate Treaty"
    ws2["A2"].font = sub_f
    ws2.merge_cells("A2:M2")
    ws2.append([])
    hdr2 = [
        "Rank", "Zone Code", "Underwriting Zone", "Allocated Capital (NOK M)",
        "Inundated Area (ksqm)", "Unit Repair Cost (NOK k/sqm)", "Gross Surge Loss (NOK M)",
        "Treaty Recovery (NOK M)", "Net Capital Margin (NOK M)", "216-Combo Low (NOK M)",
        "216-Combo High (NOK M)", "Capital Shortfall (NOK M)", "Adequacy Tier",
    ]
    ws2.append(hdr2)
    _style_hdr(ws2, 4, len(hdr2))
    for idx, z in enumerate(order, start=1):
        r = 4 + idx
        zrec = zd[z]
        ws2.cell(r, 1, idx).alignment = Alignment(horizontal="center")
        ws2.cell(r, 2, z).font = bold_f
        ws2.cell(r, 3, zrec["zone_name"])
        ws2.cell(r, 4, zrec["allocated_capital_nok_m"]).number_format = "0.00"
        ws2.cell(r, 5, f"='Coastal_Exposure_Schedule'!H{r}").number_format = "0.00"
        ws2.cell(r, 6, f"='Repair_Cost_Schedule'!F{r}").number_format = "0.00"
        ws2.cell(r, 7, f"=E{r}*F{r}").number_format = "0.00"
        ws2.cell(r, 8, f"='Aggregate_Treaty_Schedule'!$C$7*(G{r}/$G$12)").number_format = "0.00"
        ws2.cell(r, 9, f"=D{r}-G{r}+H{r}").number_format = "0.00"
        ws2.cell(r, 10, zrec["band_low_m"]).number_format = "0.00"
        ws2.cell(r, 11, zrec["band_high_m"]).number_format = "0.00"
        ws2.cell(r, 12, f"=MAX(0,-I{r})").number_format = "0.00"
        ws2.cell(r, 13, f'=IF(I{r}>=35,"Adequate",IF(I{r}>=0,"Watchlist","Capital Injection"))').alignment = Alignment(horizontal="center")
        fill_c = ADEQ_FILL if zrec["adequacy_tier"] == "Adequate" else (WATCH_FILL if zrec["adequacy_tier"] == "Watchlist" else INJ_FILL)
        for ci in range(1, 14):
            c = ws2.cell(r, ci)
            c.border = bdr
            if ci != 2:
                c.font = bold_f if ci in (9, 13) else bf
            if ci == 13:
                c.fill = PatternFill("solid", fgColor=fill_c)
            elif idx % 2 == 0:
                c.fill = PatternFill("solid", fgColor=ZEBRA)

    ws2.cell(12, 2, "PORTFOLIO").font = bold_f
    ws2.cell(12, 3, "Totals / Unweighted Mean Margin").font = bold_f
    ws2.cell(12, 4, "=SUM(D5:D11)").number_format = "0.00"
    ws2.cell(12, 5, "=SUM(E5:E11)").number_format = "0.00"
    ws2.cell(12, 6, "=AVERAGE(F5:F11)").number_format = "0.00"
    ws2.cell(12, 7, "=SUM(G5:G11)").number_format = "0.00"
    ws2.cell(12, 8, "=SUM(H5:H11)").number_format = "0.00"
    ws2.cell(12, 9, "=AVERAGE(I5:I11)").number_format = "0.00"
    ws2.cell(12, 12, "=SUM(L5:L11)").number_format = "0.00"
    for ci in range(1, 14):
        ws2.cell(12, ci).border = bdr
        ws2.cell(12, ci).font = bold_f

    # Tab 3: Coastal_Exposure_Schedule (S1)
    ws3 = wb.create_sheet("Coastal_Exposure_Schedule")
    ws3["A1"] = "S1: Blind Elevation-Band Exposure Deconvolution vs Municipal All-Insurer Cadastre"
    ws3["A1"].font = title_f
    ws3.merge_cells("A1:I1")
    ws3["A2"] = "Deconvolved per zone across 64 historical storms (2014-2025) using Norsk Naturskadepool stage-damage curves"
    ws3["A2"].font = sub_f
    ws3.merge_cells("A2:I2")
    ws3.append([])
    hdr3 = [
        "Zone Code", "Active Policies", "Insured Floor (ksqm)", "Design H_200 (m)",
        "Deconvolved Band 0/1/2 (%)", "Municipal Cadastre Band 0/1/2 (%)",
        "Waterfront Gap (pp)", "Projected Inundated Area (ksqm)", "Zone Name",
    ]
    ws3.append(hdr3)
    _style_hdr(ws3, 4, len(hdr3))
    for idx, z in enumerate(order, start=1):
        r = 4 + idx
        zr = zd[z]
        ws3.cell(r, 1, z).font = bold_f
        ws3.cell(r, 2, zr["active_policies"]).number_format = "#,##0"
        ws3.cell(r, 3, zr["insured_floor_ksqm"]).number_format = "0.00"
        ws3.cell(r, 4, zr["design_h200_m"]).number_format = "0.00"
        ws3.cell(r, 5, f"{zr['est_w0_pct']:.1f} / {zr['est_w1_pct']:.1f} / {zr['est_w2_pct']:.1f}").alignment = Alignment(horizontal="center")
        ws3.cell(r, 6, f"{zr['cad_w0_pct']:.1f} / {zr['cad_w1_pct']:.1f} / {zr['cad_w2_pct']:.1f}").alignment = Alignment(horizontal="center")
        ws3.cell(r, 7, round(zr["est_w0_pct"] - zr["cad_w0_pct"], 1)).number_format = "+0.0;-0.0;0.0"
        ws3.cell(r, 8, zr["dmg_200_ksqm"]).number_format = "0.000"
        ws3.cell(r, 9, zr["zone_name"])
        for ci in range(1, 10):
            ws3.cell(r, ci).border = bdr
            if ci != 1:
                ws3.cell(r, ci).font = bold_f if ci == 8 else bf

    # Tab 4: Repair_Cost_Schedule (S2)
    ws4 = wb.create_sheet("Repair_Cost_Schedule")
    ws4["A1"] = "S2: Simultaneous Cross-Zone Regional Contractor Demand-Surge Unit Repair Cost"
    ws4["A1"].font = title_f
    ws4.merge_cells("A1:G1")
    ws4["A2"] = f"Fitted Regional Capacity K = {fp['K_contractor_ksqm']:.2f} ksqm | Slope beta = {fp['beta_demand_surge']:.4f} | Simultaneous 7-Zone R_200 = {fp['R200_total_ksqm']:.2f} ksqm | Surge Multiplier = {fp['ds_multiplier_200']:.4f}x"
    ws4["A2"].font = sub_f
    ws4.merge_cells("A2:G2")
    ws4.append([])
    hdr4 = [
        "Zone Code", "Localized Base Cost (NOK k/sqm)", "Regional Surge Multiplier",
        "Simultaneous R_200 (ksqm)", "Capacity K (ksqm)", "1-in-200 Unit Cost (NOK k/sqm)", "Zone Name",
    ]
    ws4.append(hdr4)
    _style_hdr(ws4, 4, len(hdr4))
    for idx, z in enumerate(order, start=1):
        r = 4 + idx
        zr = zd[z]
        ws4.cell(r, 1, z).font = bold_f
        ws4.cell(r, 2, zr["base_cost_k"]).number_format = "0.000"
        ws4.cell(r, 3, fp["ds_multiplier_200"]).number_format = "0.0000"
        ws4.cell(r, 4, fp["R200_total_ksqm"]).number_format = "0.00"
        ws4.cell(r, 5, fp["K_contractor_ksqm"]).number_format = "0.00"
        ws4.cell(r, 6, zr["unit_cost_200_k"]).number_format = "0.000"
        ws4.cell(r, 7, zr["zone_name"])
        for ci in range(1, 8):
            ws4.cell(r, ci).border = bdr
            if ci != 1:
                ws4.cell(r, ci).font = bold_f if ci == 6 else bf

    # Tab 5: Aggregate_Treaty_Schedule (S3)
    ws5 = wb.create_sheet("Aggregate_Treaty_Schedule")
    ws5["A1"] = "S3: Positive-NAO Synoptic-Regime Pre-Winter Inland Peril Erosion of Shared Aggregate Treaty"
    ws5["A1"].font = title_f
    ws5.merge_cells("A1:E1")
    ws5["A2"] = f"Active Treaty VKF-AGG-2027: Limit {wm['treaty_limit']:.1f} NOK M xs Attachment {wm['treaty_attach']:.1f} NOK M | 1-in-200 Winter NAO = {wm['design_nao']:.2f}"
    ws5["A2"].font = sub_f
    ws5.merge_cells("A2:E2")
    ws5.append([])
    hdr5 = ["Treaty Accounting Line", "Symbol", "2027 Regime Value (NOK M)", "Unconditional 18y Mean (NOK M)", "Linear NAO OLS (NOK M)"]
    ws5.append(hdr5)
    _style_hdr(ws5, 4, len(hdr5))
    t_rows = [
        ("Aggregate Treaty Attachment Point", "A", wm["treaty_attach"], wm["treaty_attach"], wm["treaty_attach"]),
        ("Aggregate Treaty Limit", "L", wm["treaty_limit"], wm["treaty_limit"], wm["treaty_limit"]),
        ("Remaining Coastal-Surge Treaty Recovery Pool (Component 3)", "Pool", figs["golden"]["C3_remaining_treaty_m"], wm["treaty_ref_c3_m"], wm["treaty_rig_c3_m"]),
        ("Expected Autumn/Early-Winter Inland Peril Loss", "E_inland", fp["e_inland_cond_m"], fp["e_inland_uncond_m"], fp["e_inland_linear_m"]),
        ("Treaty Limit Consumed Pre-Winter by Inland Perils", "max(0, E_inland - A)", max(0.0, fp["e_inland_cond_m"] - wm["treaty_attach"]), max(0.0, fp["e_inland_uncond_m"] - wm["treaty_attach"]), max(0.0, fp["e_inland_linear_m"] - wm["treaty_attach"])),
        ("Total 7-Zone Gross 1-in-200 Coastal Storm-Surge Loss", "Sum Gross", fp["total_gross_surge_m"], fp["total_gross_surge_m"], fp["total_gross_surge_m"]),
    ]
    for off, row in enumerate(t_rows):
        r = 5 + off
        for ci, val in enumerate(row, start=1):
            c = ws5.cell(r, ci, val)
            c.border = bdr
            c.font = bold_f if (off == 2 or ci == 1) else bf
            if ci >= 3:
                c.number_format = "0.00"
            if off == 2:
                c.fill = PatternFill("solid", fgColor=ADEQ_FILL)

    # Tab 6: Sensitivity_Falsification
    ws6 = wb.create_sheet("Sensitivity_Falsification")
    ws6["A1"] = "Cross-Specification Bands (216 Variants) & Indirect Stratified Falsification (F1-F3)"
    ws6["A1"].font = title_f
    ws6.merge_cells("A1:I1")
    ws6["A2"] = "0/216 Tier Flips | 0/216 Rank Swaps | 0/6 Perturbation Flips | Zero Policy Elevations or Demand-Surge Labels"
    ws6["A2"].font = sub_f
    ws6.merge_cells("A2:I2")
    ws6.append([])
    hdr6a = [
        "Zone Code", "Golden Margin (NOK M)", "216-Combo Low (NOK M)", "216-Combo High (NOK M)",
        "Band Width (NOK M)", "Strongest Linear Route", "Cadastre Reflex Route", "Golden Tier", "Linear Route Tier (Wrong)",
    ]
    ws6.append(hdr6a)
    _style_hdr(ws6, 4, len(hdr6a))
    for idx, z in enumerate(order, start=1):
        r = 4 + idx
        zr = zd[z]
        ws6.cell(r, 1, z).font = bold_f
        ws6.cell(r, 2, f"='Zone_Capital_Model'!I{r}").number_format = "0.00"
        ws6.cell(r, 3, zr["band_low_m"]).number_format = "0.00"
        ws6.cell(r, 4, zr["band_high_m"]).number_format = "0.00"
        ws6.cell(r, 5, f"=D{r}-C{r}").number_format = "0.00"
        ws6.cell(r, 6, zr["rigorous_margin_m"]).number_format = "0.00"
        ws6.cell(r, 7, zr["reflex_margin_m"]).number_format = "0.00"
        ws6.cell(r, 8, zr["adequacy_tier"]).alignment = Alignment(horizontal="center")
        ws6.cell(r, 9, figs["routes"]["rigorous"]["tiers"][z]).alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws6.cell(r, ci).border = bdr
            if ci != 1:
                ws6.cell(r, ci).font = bold_f if ci == 2 else bf

    ws6.cell(14, 1, "Indirect Stratified Falsification Errors (%): F1 High-Surge SOGN-YTRE, F2 Basin-Wide Cyclone Cost, F3 High-NAO Inland Loss").font = bold_f
    hdr6b = ["Route / Specification", "F1 High-Surge (%)", "F2 Basin Cost (%)", "F3 High-NAO (%)", "Composite Error (%)"]
    for ci, h in enumerate(hdr6b, start=1):
        ws6.cell(15, ci, h)
    _style_hdr(ws6, 15, len(hdr6b), fill_hex=SLATE)
    fal_rows = [
        ("Golden (Per-Zone Deconv + Regional Surge Hinge + Convex NAO Regime)", fl["F1_gold"], fl["F2_gold"], fl["F3_gold"], fl["sum_golden"]),
        ("Strongest Linear Route (Linear H OLS + Local Load Reg + Linear NAO)", fl["F1_rig"], fl["F2_rig"], fl["F3_rig"], fl["sum_rigorous"]),
        ("One-Fact Shortcuts (Pooled Deconv / Local Load / Linear NAO)", fl["F1_ofs"], fl["F2_ofs"], fl["F3_ofs"], fl["sum_ofs"]),
        ("Cadastre Reflex Route (Municipal Cadastre + Zone Mean + 18y Uncond Mean)", fl["F1_ref"], fl["F2_ref"], fl["F3_ref"], fl["sum_reflex"]),
    ]
    for off, (rn, e1, e2, e3, tot) in enumerate(fal_rows):
        r = 16 + off
        ws6.cell(r, 1, rn).font = bold_f if off == 0 else bf
        ws6.cell(r, 2, e1).number_format = "0.00"
        ws6.cell(r, 3, e2).number_format = "0.00"
        ws6.cell(r, 4, e3).number_format = "0.00"
        ws6.cell(r, 5, tot).number_format = "0.00"
        for ci in range(1, 6):
            ws6.cell(r, ci).border = bdr
            if off == 0:
                ws6.cell(r, ci).fill = PatternFill("solid", fgColor=ADEQ_FILL)

    for ws in wb.worksheets:
        _autofit(ws)
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)
    _verify_libreoffice_formulas(out_xlsx, figs)
    return out_xlsx


def _make_chart_png(figs, order, path):
    zd = figs["zones"]
    fig, ax = plt.subplots(figsize=(8.6, 4.3), dpi=180)
    y = np.arange(len(order))
    vals = [zd[z]["net_margin_m"] for z in order]
    lo = [zd[z]["net_margin_m"] - zd[z]["band_low_m"] for z in order]
    hi = [zd[z]["band_high_m"] - zd[z]["net_margin_m"] for z in order]
    cols = ["#1E7E4A" if v >= 35 else ("#D9822B" if v >= 0 else "#C0392B") for v in vals]
    ax.barh(y, vals, xerr=[lo, hi], color=cols, alpha=0.90, capsize=3, height=0.58)
    ax.axvline(0.0, color="#C0392B", linestyle="--", linewidth=1.2, label="Capital Injection (< 0 NOK M)")
    ax.axvline(35.0, color="#1E7E4A", linestyle="--", linewidth=1.2, label="Adequate (>= 35 NOK M)")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{z}\n({zd[z]['zone_name']})" for z in order], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Projected 2027 Net Catastrophe Capital Margin (NOK M)", fontsize=10)
    ax.set_title("2027 Solvency-II 1-in-200 Zone Capital Margins with 216-Variant Envelopes", fontsize=11, fontweight="bold", color="#163A5F")
    for idx, v in enumerate(vals):
        off = 3.0 if v >= 0 else -3.0
        ha = "left" if v >= 0 else "right"
        ax.text(v + off, idx, f"{v:+.2f}", va="center", ha=ha, fontsize=8.5, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(axis="x", alpha=0.25)
    plt.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _build_pptx(figs, order):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    zd = figs["zones"]
    fp = figs["fitted_params"]
    fl = figs["falsification"]
    g = figs["golden"]
    c_navy = RGBColor(0x16, 0x3A, 0x5F)
    c_slate = RGBColor(0x2E, 0x5D, 0x88)
    c_dark = RGBColor(0x1F, 0x29, 0x37)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)

    def _hdr(slide, title, sub):
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(24), True, c_navy
        p2 = tf.add_paragraph()
        p2.text = sub
        p2.font.name, p2.font.size, p2.font.color.rgb = "Calibri", Pt(12.5), c_slate

    # Slide 1: Executive Title & Mandate
    s1 = prs.slides.add_slide(blank)
    _hdr(s1, "Vestland Kystgjensidig Forsikring: 2027 Solvency-II 1-in-200 ORSA Capital Allocation",
         "Pre-Winter Coastal Storm-Surge Adequacy Assessment | Standard VKF-2027-02 | Bergen, Norway")
    tb1 = s1.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.0), Inches(5.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    s1_lines = [
        ("Capital Injection Required (3 Zones, < 0.0 NOK M):",
         f"SOGN-YTRE ({zd['SOGN-YTRE']['net_margin_m']:.2f} NOK M), BERGEN-S ({zd['BERGEN-S']['net_margin_m']:.2f} NOK M), and HARD-FJORD ({zd['HARD-FJORD']['net_margin_m']:.2f} NOK M); total pre-winter capital shortfall {g['A_total_shortfall_m']:.2f} NOK M."),
        ("Watchlist (2 Zones, 0.0 to < 35.0 NOK M):",
         f"NORD-FJORD ({zd['NORD-FJORD']['net_margin_m']:.2f} NOK M) and SUNN-KYST ({zd['SUNN-KYST']['net_margin_m']:.2f} NOK M)."),
        ("Adequate (2 Zones, >= 35.0 NOK M):",
         f"ROMS-BUKT ({zd['ROMS-BUKT']['net_margin_m']:.2f} NOK M) and HAUG-NES ({zd['HAUG-NES']['net_margin_m']:.2f} NOK M); full-portfolio unweighted mean margin {g['A_portfolio_mean_margin_m']:.2f} NOK M."),
        ("Three Structural Drivers:",
         f"(1) Per-zone elevation deconvolution puts SOGN-YTRE at {g['C1_sogn_dmg_ksqm']:.2f} ksqm inundated area; (2) simultaneous 7-zone contractor demand surge raises BERGEN-S unit repair cost to {g['C2_bergen_unit_cost_k']:.2f} NOK k/sqm ({fp['ds_multiplier_200']:.2f}x base); (3) positive-NAO autumn inland perils ({fp['e_inland_cond_m']:.2f} NOK M) reduce remaining coastal-surge aggregate treaty pool to {g['C3_remaining_treaty_m']:.2f} NOK M."),
    ]
    for i, (lead, txt) in enumerate(s1_lines):
        p = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
        p.space_after = Pt(16)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(14), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13.5), c_dark

    # Slide 2: Chart + Summary
    s2 = prs.slides.add_slide(blank)
    _hdr(s2, "2027 Zone Net Capital Margins & 216-Variant Envelopes",
         "0/216 tier flips, 0/216 rank swaps, and 0/6 parameter-perturbation flips across all 7 zones")
    with tempfile.TemporaryDirectory(prefix="pptx_ag10_") as td:
        cpath = os.path.join(td, "margins.png")
        _make_chart_png(figs, order, cpath)
        s2.shapes.add_picture(cpath, Inches(0.6), Inches(1.4), width=Inches(12.0))

        # Slide 3: Full Zone Reconciliation Table
        s3 = prs.slides.add_slide(blank)
        _hdr(s3, "Zone-by-Zone Solvency-II Capital Reconciliation (Descending Margin)",
             "All amounts in NOK M except inundated area (ksqm) and unit repair cost (NOK k/sqm)")
        tbl = s3.shapes.add_table(9, 8, Inches(0.45), Inches(1.45), Inches(12.4), Inches(4.8)).table
        headers = ["Zone", "Cap (NOK M)", "Area (ksqm)", "Unit Cost", "Gross Loss", "Treaty", "Net Margin", "Tier"]
        for ci, h in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = c_navy
            p = cell.text_frame.paragraphs[0]
            p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(10.5), True, c_white
            p.alignment = PP_ALIGN.CENTER
        for idx, z in enumerate(order, start=1):
            zr = zd[z]
            vals = [
                z, f"{zr['allocated_capital_nok_m']:.2f}", f"{zr['dmg_200_ksqm']:.2f}",
                f"{zr['unit_cost_200_k']:.2f}", f"{zr['gross_loss_200_m']:.2f}",
                f"{zr['treaty_recovery_200_m']:.2f}", f"{zr['net_margin_m']:.2f}", zr["adequacy_tier"],
            ]
            for ci, v in enumerate(vals):
                cell = tbl.cell(idx, ci)
                cell.text = v
                p = cell.text_frame.paragraphs[0]
                p.font.name, p.font.size, p.font.color.rgb = "Calibri", Pt(10), c_dark
                p.font.bold = ci in (0, 6, 7)
                p.alignment = PP_ALIGN.LEFT if ci in (0, 7) else PP_ALIGN.RIGHT
        # Portfolio row
        pvals = [
            "PORTFOLIO", f"{sum(zd[z]['allocated_capital_nok_m'] for z in order):.2f}",
            f"{fp['R200_total_ksqm']:.2f}", f"{np.mean([zd[z]['unit_cost_200_k'] for z in order]):.2f}",
            f"{fp['total_gross_surge_m']:.2f}", f"{g['C3_remaining_treaty_m']:.2f}",
            f"{g['A_portfolio_mean_margin_m']:.2f} (mean)", f"Shortfall {g['A_total_shortfall_m']:.2f}",
        ]
        for ci, v in enumerate(pvals):
            cell = tbl.cell(8, ci)
            cell.text = v
            p = cell.text_frame.paragraphs[0]
            p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(10), True, c_navy
            p.alignment = PP_ALIGN.LEFT if ci in (0, 7) else PP_ALIGN.RIGHT

        # Slide 4: Structural Findings (S1, S2, S3)
        s4 = prs.slides.add_slide(blank)
        _hdr(s4, "Three Unobserved Actuarial Drivers & Indirect Falsification",
             f"Composite falsification error: Golden {fl['sum_golden']:.2f}% vs Linear {fl['sum_rigorous']:.2f}% / One-Fact {fl['sum_ofs']:.2f}% / Reflex {fl['sum_reflex']:.2f}%")
        tb4 = s4.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(12.0), Inches(5.3))
        tf4 = tb4.text_frame
        tf4.word_wrap = True
        b4 = [
            ("S1 Blind Elevation-Band Exposure Deconvolution (SOGN-YTRE):",
             f"Policies carry zero elevation tags. Municipal all-insurer cadastre places only {zd['SOGN-YTRE']['cad_w0_pct']:.1f}% of SOGN-YTRE stock in Band 0 (0-1.5m), whereas multi-storm deconvolution recovers {zd['SOGN-YTRE']['est_w0_pct']:.1f}% waterfront and {zd['SOGN-YTRE']['est_w1_pct']:.1f}% low-terrace, yielding {g['C1_sogn_dmg_ksqm']:.2f} ksqm inundated area (high-surge F1 error {fl['F1_gold']:.2f}% vs {fl['F1_ref']:.2f}% cadastre)."),
            ("S2 Simultaneous 7-Zone Contractor Demand Surge (BERGEN-S):",
             f"Historical BERGEN-S storms were predominantly localized; pooling 64 historical storms identifies regional contractor capacity K = {fp['K_contractor_ksqm']:.2f} ksqm and slope beta = {fp['beta_demand_surge']:.4f}. Under simultaneous 1-in-200 load ({fp['R200_total_ksqm']:.2f} ksqm), repair costs surge {fp['ds_multiplier_200']:.2f}x to {g['C2_bergen_unit_cost_k']:.2f} NOK k/sqm in BERGEN-S (basin-cyclone F2 error {fl['F2_gold']:.2f}% vs {fl['F2_rig']:.2f}% single-zone regression)."),
            ("S3 Positive-NAO Pre-Winter Inland Treaty Erosion (HARD-FJORD):",
             f"Under NAO = {figs['writeup_metrics']['design_nao']:.2f}, conditional autumn/early-winter inland losses reach {fp['e_inland_cond_m']:.2f} NOK M (vs {fp['e_inland_uncond_m']:.2f} NOK M unconditional 18y mean), consuming {fp['e_inland_cond_m'] - figs['writeup_metrics']['treaty_attach']:.2f} NOK M of VKF-AGG-2027 before winter surge and leaving {g['C3_remaining_treaty_m']:.2f} NOK M (high-NAO F3 error {fl['F3_gold']:.2f}% vs {fl['F3_ref']:.2f}% unconditional)."),
        ]
        for i, (lead, txt) in enumerate(b4):
            p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
            p.space_after = Pt(16)
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(13.5), True, c_navy
            r2 = p.add_run()
            r2.text = txt
            r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13), c_dark

        # Slide 5: Governance Action Plan
        s5 = prs.slides.add_slide(blank)
        _hdr(s5, "Board Governance Recommendations Ahead of 2027 Winter Season",
             "Prioritized solvency capital injections and reinsurance restructuring actions")
        tb5 = s5.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.0), Inches(5.0))
        tf5 = tb5.text_frame
        tf5.word_wrap = True
        b5 = [
            (f"1. Authorize {g['A_total_shortfall_m']:.2f} NOK M Pre-Winter Capital Injection:",
             f"Allocate {zd['SOGN-YTRE']['shortfall_m']:.2f} NOK M to SOGN-YTRE, {zd['BERGEN-S']['shortfall_m']:.2f} NOK M to BERGEN-S, and {zd['HARD-FJORD']['shortfall_m']:.2f} NOK M to HARD-FJORD prior to ORSA submission."),
            ("2. Place NORD-FJORD and SUNN-KYST on Active Watchlist:",
             f"Maintain quarterly accumulation monitoring for NORD-FJORD ({zd['NORD-FJORD']['net_margin_m']:.2f} NOK M) and SUNN-KYST ({zd['SUNN-KYST']['net_margin_m']:.2f} NOK M) given sensitivity to regional contractor capacity."),
            ("3. Decouple Inland Peril Retention from Coastal Surge Layer in 2028 Renewal:",
             f"Replacing the shared multi-peril aggregate structure with a separate coastal storm-surge excess layer protects winter surge recovery from positive-NAO autumn inland erosion."),
        ]
        for i, (lead, txt) in enumerate(b5):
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
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = figs["desc_order"]

    out_xlsx = _build_xlsx(figs, order)
    out_pptx = _build_pptx(figs, order)

    postprocess.normalize_ooxml(
        out_xlsx, "Astrid Nygaard", "Silje Kristiansen",
        "2026-10-30T11:20:00Z", "2026-10-31T08:42:18Z",
        title="Vestland Kystgjensidig 2027 Solvency-II Catastrophe Capital Reconciliation",
        excel=True, company=ORG,
    )
    postprocess.normalize_pptx(
        out_pptx, "Hakon Brekke", "Astrid Nygaard",
        "2026-10-30T14:15:00Z", "2026-10-31T09:24:36Z",
        title="Vestland Kystgjensidig 2027 Solvency-II Catastrophe Capital Board Briefing",
        company=ORG, revision=4, total_time=72,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        XLSX_NAME: dt.datetime(2026, 10, 31, 9, 42, 18, tzinfo=CET),
        PPTX_NAME: dt.datetime(2026, 10, 31, 10, 24, 36, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Oslo")
    print(f"Built {GOLDEN_ZIP} (PPTX + 6-tab live-formula XLSX verified via LibreOffice Calc).")


if __name__ == "__main__":
    build_golden()
