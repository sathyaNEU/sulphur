#!/usr/bin/env python3
"""Build golden deliverables for ag_task2 v3:
  1. jilro_2026_conformed_province_employment_register.csv (province publication pipeline table)
  2. jilro_2026_employment_reconciliation_workbook.xlsx (6 domain-native tabs, Calc-cached <v> formulas, BarChart)
  3. jilro_2026_register_quality_briefing.pptx (6-slide widescreen executive briefing deck, native tables & charts)
  4. ag_task2/golden.zip (deterministic archive with distinct Europe/Copenhagen timestamps)
"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from zoneinfo import ZoneInfo

import lxml.etree as ET
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import analysis  # noqa: E402
import postprocess  # noqa: E402

CPH = ZoneInfo("Europe/Copenhagen")
ORG = "Jutland and Islands Labour Register Office"


def _recalc_with_calc(xlsx_path):
    """Recalculate all Excel formulas via headless LibreOffice Calc and inject cached <v> values into openpyxl XML."""
    with tempfile.TemporaryDirectory(prefix="calc_ag2v3_") as tmp:
        res = subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            capture_output=True, text=True, check=True,
        )
        out_fp = os.path.join(tmp, os.path.basename(xlsx_path))
        assert os.path.isfile(out_fp), f"Calc output missing: {res.stdout} {res.stderr}"
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_v = openpyxl.load_workbook(out_fp, data_only=True)
        sheet_vals = {}
        for idx, sn in enumerate(wb_f.sheetnames, start=1):
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            cv = {}
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_v[cell.coordinate].value
                        if val is not None:
                            cv[cell.coordinate] = val
            sheet_vals[f"xl/worksheets/sheet{idx}.xml"] = cv

        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{ns}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{ns}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{ns}}}v")
                            if isinstance(val, bool):
                                c_el.attrib["t"] = "b"
                                v_el.text = "1" if val else "0"
                            elif isinstance(val, (int, float)):
                                c_el.attrib.pop("t", None)
                                v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
                            else:
                                c_el.attrib["t"] = "str"
                                v_el.text = str(val)
                    raw = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, raw)
        shutil.copyfile(tmp_out, xlsx_path)


def _xl_styles():
    thin = Side(border_style="thin", color="CBD5E0")
    med = Side(border_style="medium", color="1B365D")
    return {
        "title": Font(name="Calibri", size=14, bold=True, color="1B365D"),
        "subtitle": Font(name="Calibri", size=10, italic=True, color="4A5568"),
        "sec": Font(name="Calibri", size=11, bold=True, color="1B365D"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "hdr_fill": PatternFill("solid", fgColor="1B365D"),
        "over_fill": PatternFill("solid", fgColor="FCE8E6"),
        "within_fill": PatternFill("solid", fgColor="E6F4EA"),
        "under_fill": PatternFill("solid", fgColor="FEF7E0"),
        "tot_fill": PatternFill("solid", fgColor="EDF2F7"),
        "body": Font(name="Calibri", size=10, color="1A202C"),
        "bold": Font(name="Calibri", size=10, bold=True, color="1A202C"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "tot_border": Border(top=med, bottom=med, left=thin, right=thin),
    }


def _style_table(ws, r1, r2, c1, c2, st, num_fmts=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            if r == r1:
                cell.font = st["hdr_font"]
                cell.fill = st["hdr_fill"]
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = st["body"]
                cell.border = st["border"]
                if num_fmts and c in num_fmts:
                    cell.number_format = num_fmts[c]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")


def _fit_cols(ws, min_w=12, max_w=34):
    for col in ws.columns:
        mx = 0
        for c in col:
            v = c.value
            if v is None:
                continue
            s = str(v)
            mx = max(mx, 13 if s.startswith("=") else len(s))
        ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, min_w), max_w)


def _build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    st = _xl_styles()
    provs = analysis.PROVINCES
    gp = fig["golden"]["provinces"]
    nat = fig["golden"]["national"]
    dg = fig["diagnostics"]

    # ==================== TAB 1: Register Summary ====================
    ws1 = wb.active
    ws1.title = "Register Summary"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Jutland and Islands Labour Register Office (JILRO) | CY 2026 Provincial Active Employment Register"
    ws1["A1"].font = st["title"]
    ws1["A2"] = (
        f"Official 2026 active employment totals {nat['official_employed_k']:.2f}k vs {nat['raw_payroll_k']:.1f}k raw payroll "
        f"({nat['net_gap_pct']:+.2f}% net): Overstated (<-5%): North Zealand, West Zealand; "
        f"Understated (>+5%): South Jutland, North Jutland; Within Tolerance: Copenhagen City, Copenhagen Suburbs, East Jutland, Funen."
    )
    ws1["A2"].font = st["bold"]
    ws1["A3"] = (
        f"Ref: JILRO-METH-2026-08 | National Bridge Rank by |Delta|: #1 Phantom Payroll Overcoverage (-{nat['phantom_overcov_k']:.2f}k) "
        f"> #2 Informal Self-Employment (+{nat['informal_selfemp_k']:.2f}k) > #3 Non-Payroll Core (+{nat['nonpayroll_core_k']:.2f}k)"
    )
    ws1["A3"].font = st["subtitle"]

    hdr1 = [
        "Province", "Raw Payroll Jobs (k)", "Phantom Payroll Overcoverage (-k)",
        "Informal Self-Employment (+k)", "Non-Payroll Core Workers (+k)",
        "Official Active Employment (k)", "Net Gap (k)", "Net Gap (%)",
        "Tolerance Classification", "Official Band Low (k)", "Official Band High (k)",
    ]
    ws1.append([])
    ws1.append(hdr1)  # row 5
    for idx, p in enumerate(provs):
        r = 6 + idx
        ws1.cell(r, 1, p)
        ws1.cell(r, 2, f"='Inputs & Scope'!B{r+6}")
        ws1.cell(r, 3, f"=-'Payroll Screen Deconv'!F{r}")
        ws1.cell(r, 4, f"='Informal Diary IV'!I{r}")
        ws1.cell(r, 5, f"='Non-Payroll IPF Raking'!F{r}")
        ws1.cell(r, 6, f"=B{r}+C{r}+D{r}+E{r}")
        ws1.cell(r, 7, f"=F{r}-B{r}")
        ws1.cell(r, 8, f"=G{r}/B{r}")
        ws1.cell(r, 9, f'=IF(H{r}<-\'Inputs & Scope\'!$B$4,"Overstated",IF(H{r}>\'Inputs & Scope\'!$B$4,"Understated","Within Tolerance"))')
        ws1.cell(r, 10, gp[p]["official_band"][0])
        ws1.cell(r, 11, gp[p]["official_band"][1])

    _style_table(ws1, 5, 13, 1, 11, st, num_fmts={
        2: "#,##0.00", 3: "+#,##0.00;-#,##0.00;0.00", 4: "+#,##0.00;-#,##0.00;0.00",
        5: "+#,##0.00;-#,##0.00;0.00", 6: "#,##0.00", 7: "+#,##0.00;-#,##0.00;0.00",
        8: "+0.00%;-0.00%;0.00%", 10: "#,##0.00", 11: "#,##0.00",
    })
    for idx, p in enumerate(provs):
        r = 6 + idx
        cls = gp[p]["classification"]
        fl = st["over_fill"] if cls == "Overstated" else (st["under_fill"] if cls == "Understated" else st["within_fill"])
        ws1.cell(r, 9).fill = fl
        ws1.cell(r, 9).font = st["bold"]

    # Row 14: National Total
    ws1.cell(14, 1, "Denmark National Total")
    for ci, col_l in [(2, "B"), (3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        ws1.cell(14, ci, f"=SUM({col_l}6:{col_l}13)")
    ws1.cell(14, 8, "=G14/B14")
    ws1.cell(14, 9, '=COUNTIF(I6:I13,"Overstated")&" Over / "&COUNTIF(I6:I13,"Within Tolerance")&" Tol / "&COUNTIF(I6:I13,"Understated")&" Under"')
    ws1.cell(14, 10, "=SUM(J6:J13)")
    ws1.cell(14, 11, "=SUM(K6:K13)")
    for ci in range(1, 12):
        cell = ws1.cell(14, ci)
        cell.font = st["bold"]
        cell.fill = st["tot_fill"]
        cell.border = st["tot_border"]
        if ci in (2, 6, 10, 11):
            cell.number_format = "#,##0.00"
        elif ci in (3, 4, 5, 7):
            cell.number_format = "+#,##0.00;-#,##0.00;0.00"
        elif ci == 8:
            cell.number_format = "+0.00%;-0.00%;0.00%"

    # Ranked National Coverage Bridge (rows 16-20)
    ws1["A16"] = "National Coverage-Error Reconciliation Bridge (Ranked by Absolute Magnitude)"
    ws1["A16"].font = st["sec"]
    bhdr = ["Rank", "Coverage Error Channel", "Signed National Effect (k)", "Absolute Magnitude (k)", "Share of Gross Bridge (%)"]
    for ci, h in enumerate(bhdr, 1):
        ws1.cell(17, ci, h)
    bridge_rows = [
        ("Phantom Payroll Overcoverage", "=C14"),
        ("Informal Self-Employment Undercoverage", "=D14"),
        ("Non-Payroll Core Workers", "=E14"),
    ]
    for i, (lbl, fml) in enumerate(bridge_rows):
        rr = 18 + i
        ws1.cell(rr, 1, f"=RANK(D{rr},$D$18:$D$20)")
        ws1.cell(rr, 2, lbl)
        ws1.cell(rr, 3, fml)
        ws1.cell(rr, 4, f"=ABS(C{rr})")
        ws1.cell(rr, 5, f"=D{rr}/SUM($D$18:$D$20)")
    _style_table(ws1, 17, 20, 1, 5, st, num_fmts={
        1: "0", 3: "+#,##0.00;-#,##0.00;0.00", 4: "#,##0.00", 5: "0.0%",
    })

    # Native clustered column chart: Raw Payroll vs Official Active Employment
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "CY 2026 Raw Payroll vs Official Active Employment by Province (k)"
    chart.y_axis.title = "Active Employed Residents (Thousands)"
    chart.x_axis.title = "Danish Statistical Province"
    d_raw = Reference(ws1, min_col=2, min_row=5, max_row=13)
    d_off = Reference(ws1, min_col=6, min_row=5, max_row=13)
    cats = Reference(ws1, min_col=1, min_row=6, max_row=13)
    chart.add_data(d_raw, titles_from_data=True)
    chart.add_data(d_off, titles_from_data=True)
    chart.set_categories(cats)
    chart.width = 18
    chart.height = 10
    ws1.add_chart(chart, "G16")

    # ==================== TAB 2: Payroll Screen Deconv ====================
    ws2 = wb.create_sheet("Payroll Screen Deconv")
    ws2["A1"] = "Channel 1: Tier-Stratified Unsupervised 3-Screen Dawid-Skene Phantom Payroll Overcoverage (-S1)"
    ws2["A1"].font = st["title"]
    ws2["A2"] = f"48,000 deduplicated spells | Held-out Q4 8-cell multinomial LL gain: +{dg['s1']['delta_ll_vs_pool_ds']:.1f} vs pooled DS, +{dg['s1']['delta_ll_vs_sym_ds']:.1f} vs symmetric DS"
    ws2["A2"].font = st["subtitle"]
    hdr2 = [
        "Province", "Raw Payroll (k)", "Small Tier pi", "Medium Tier pi", "Large Tier pi",
        "Tier-Weighted Phantom Overcoverage (k)", "12-Variant Band Low (k)", "12-Variant Band High (k)",
        "Majority Vote Shortcut (k)", "Pooled DS (No Tier) Shortcut (k)",
    ]
    for ci, h in enumerate(hdr2, 1):
        ws2.cell(5, ci, h)
    for idx, p in enumerate(provs):
        r = 6 + idx
        pi_t = dg["s1"]["pi_gold"][p]
        ws2.cell(r, 1, p)
        ws2.cell(r, 2, f"='Inputs & Scope'!B{r+6}")
        ws2.cell(r, 3, pi_t["Small"])
        ws2.cell(r, 4, pi_t["Medium"])
        ws2.cell(r, 5, pi_t["Large"])
        ws2.cell(r, 6, f"=B{r}*(C{r}*'Inputs & Scope'!C{r+6}+D{r}*'Inputs & Scope'!D{r+6}+E{r}*'Inputs & Scope'!E{r+6})")
        ws2.cell(r, 7, gp[p]["s1_band"][0])
        ws2.cell(r, 8, gp[p]["s1_band"][1])
        ws2.cell(r, 9, round(fig["rivals"]["s1"]["majority_vote"][p], 4))
        ws2.cell(r, 10, round(fig["rivals"]["s1"]["pooled_dawid_skene_no_tier"][p], 4))
    ws2.cell(14, 1, "National Total")
    for ci, col_l in [(2, "B"), (6, "F"), (7, "G"), (8, "H"), (9, "I"), (10, "J")]:
        ws2.cell(14, ci, f"=SUM({col_l}6:{col_l}13)")
    _style_table(ws2, 5, 14, 1, 10, st, num_fmts={
        2: "#,##0.00", 3: "0.00%", 4: "0.00%", 5: "0.00%",
        6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00",
    })
    for ci in range(1, 11):
        ws2.cell(14, ci).font = st["bold"]
        ws2.cell(14, ci).fill = st["tot_fill"]
        ws2.cell(14, ci).border = st["tot_border"]

    ws2["A16"] = "Estimated Agency Screen Sensitivity (Se) and Specificity (Sp) by Employer Tier"
    ws2["A16"].font = st["sec"]
    for ci, h in enumerate(["Employer Tier", "Tax Se", "Social Se", "Municipal Se", "Tax Sp", "Social Sp", "Municipal Sp", "Reliable Screen"], 1):
        ws2.cell(17, ci, h)
    tier_best = {"Small": "Municipal Residency", "Medium": "Social Insurance", "Large": "Tax Withholding"}
    for idx, t in enumerate(analysis.TIERS):
        rr = 18 + idx
        se_v, sp_v = dg["s1"]["se_gold"][t], dg["s1"]["sp_gold"][t]
        ws2.cell(rr, 1, t)
        for j in range(3):
            ws2.cell(rr, 2 + j, se_v[j])
            ws2.cell(rr, 5 + j, sp_v[j])
        ws2.cell(rr, 8, tier_best[t])
    _style_table(ws2, 17, 20, 1, 8, st, num_fmts={2: "0.0%", 3: "0.0%", 4: "0.0%", 5: "0.0%", 6: "0.0%", 7: "0.0%"})

    # ==================== TAB 3: Informal Diary IV ====================
    ws3 = wb.create_sheet("Informal Diary IV")
    ws3["A1"] = "Channel 2: Randomized-Encouragement 2SLS Informal Self-Employment Undercoverage (+S2)"
    ws3["A1"].font = st["title"]
    ws3["A2"] = f"48,000 deduplicated household interviews | Min First-Stage F = {dg['s2']['first_stage_F_min']:.1f} | Split-Z RF RMSE: IV {dg['s2']['rmse_rf_jump_iv']:.5f} vs OLS {dg['s2']['rmse_rf_jump_ols']:.5f} ({dg['s2']['f2_ratio_vs_ols']:.2f}x) & GBDT {dg['s2']['rmse_rf_jump_gbdt']:.5f} ({dg['s2']['f2_ratio_vs_gbdt']:.2f}x)"
    ws3["A2"].font = st["subtitle"]
    hdr3 = [
        "Province", "Households (k)", "Observed E[Y]", "Observed E[D]", "Compliance (11 vs 00)",
        "First-Stage F", "2SLS Delta_p", "Full-Disclosure mu_p(1)", "Informal Self-Employment (k)",
        "Band Low (k)", "Band High (k)", "OLS Shortcut (k)", "GBDT T-Learner (k)",
    ]
    for ci, h in enumerate(hdr3, 1):
        ws3.cell(5, ci, h)
    for idx, p in enumerate(provs):
        r = 6 + idx
        ws3.cell(r, 1, p)
        ws3.cell(r, 2, f"='Inputs & Scope'!F{r+6}")
        ws3.cell(r, 3, dg["s2"]["mean_y_obs"][p])
        ws3.cell(r, 4, dg["s2"]["mean_d_obs"][p])
        ws3.cell(r, 5, dg["s2"]["compliance_11_vs_00"][p])
        ws3.cell(r, 6, dg["s2"]["first_stage_F"][p])
        ws3.cell(r, 7, dg["s2"]["delta_2sls"][p])
        ws3.cell(r, 8, f"=C{r}+(1-D{r})*G{r}")
        ws3.cell(r, 9, f"=B{r}*H{r}")
        ws3.cell(r, 10, gp[p]["s2_band"][0])
        ws3.cell(r, 11, gp[p]["s2_band"][1])
        ws3.cell(r, 12, round(fig["rivals"]["s2"]["ols_d_plus_covs"][p], 4))
        ws3.cell(r, 13, round(fig["rivals"]["s2"]["gbdt_t_learner"][p], 4))
    ws3.cell(14, 1, "National Total")
    for ci, col_l in [(2, "B"), (9, "I"), (10, "J"), (11, "K"), (12, "L"), (13, "M")]:
        ws3.cell(14, ci, f"=SUM({col_l}6:{col_l}13)")
    _style_table(ws3, 5, 14, 1, 13, st, num_fmts={
        2: "#,##0.0", 3: "0.0000", 4: "0.0%", 5: "0.0%", 6: "#,##0.0",
        7: "0.0000", 8: "0.0000", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00",
    })
    for ci in range(1, 14):
        ws3.cell(14, ci).font = st["bold"]
        ws3.cell(14, ci).fill = st["tot_fill"]
        ws3.cell(14, ci).border = st["tot_border"]

    # ==================== TAB 4: Non-Payroll IPF Raking ====================
    ws4 = wb.create_sheet("Non-Payroll IPF Raking")
    ws4["A1"] = "Channel 3: Census-2021-Seeded Deming-Stephan IPF Dual-Marginal Non-Payroll Core Workers (+S3)"
    ws4["A1"].font = st["title"]
    ws4["A2"] = (
        f"2025->2026 cell core-count RMSE: 2D-Cell {dg['s3']['rmse_25to26_cell_2d']:.4f} vs 1-Way Sector {dg['s3']['rmse_25to26_cell_1way_sector']:.4f} "
        f"({dg['s3']['f3_ratio_vs_1way_sector']:.2f}x) | 2021 Census 2x2 log-odds deviation: Census-IPF {dg['s3']['lodds_dev_census_ipf']:.4f} vs Subreg-IPF {dg['s3']['lodds_dev_subreg_ipf']:.3f}"
    )
    ws4["A2"].font = st["subtitle"]
    hdr4 = [
        "Province", "Complete 2026 Non-Payroll (k)", "Sub-Register Reported (k)", "Sub-Register Core (k)",
        "IPF Implied Core Rate", "Census-IPF Core Workers (k)", "Band Low (k)", "Band High (k)",
        "1-Way Sector Shortcut (k)", "Subreg-IPF Shortcut (k)",
    ]
    for ci, h in enumerate(hdr4, 1):
        ws4.cell(5, ci, h)
    H26 = dg["s3"]["H26"]
    C26 = dg["s3"]["C26"]
    for idx, p in enumerate(provs):
        r = 6 + idx
        h_sum = sum(sum(row) for row in H26[idx])
        c_sum = sum(sum(row) for row in C26[idx])
        t_tot = dg["s3"]["T_tot_2026"][p]
        s3_val = fig["golden"]["s3"][p]
        ws4.cell(r, 1, p)
        ws4.cell(r, 2, t_tot)
        ws4.cell(r, 3, round(h_sum, 4))
        ws4.cell(r, 4, round(c_sum, 4))
        ws4.cell(r, 5, round(s3_val / t_tot, 6))
        ws4.cell(r, 6, f"=B{r}*E{r}")
        ws4.cell(r, 7, gp[p]["s3_band"][0])
        ws4.cell(r, 8, gp[p]["s3_band"][1])
        ws4.cell(r, 9, round(fig["rivals"]["s3"]["one_way_sector"][p], 4))
        ws4.cell(r, 10, round(fig["rivals"]["s3"]["subreg_seeded_ipf"][p], 4))
    ws4.cell(14, 1, "National Total")
    for ci, col_l in [(2, "B"), (3, "C"), (4, "D"), (6, "F"), (7, "G"), (8, "H"), (9, "I"), (10, "J")]:
        ws4.cell(14, ci, f"=SUM({col_l}6:{col_l}13)")
    ws4.cell(14, 5, "=F14/B14")
    _style_table(ws4, 5, 14, 1, 10, st, num_fmts={
        2: "#,##0.00", 3: "#,##0.00", 4: "#,##0.00", 5: "0.00%",
        6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00",
    })
    for ci in range(1, 11):
        ws4.cell(14, ci).font = st["bold"]
        ws4.cell(14, ci).fill = st["tot_fill"]
        ws4.cell(14, ci).border = st["tot_border"]

    ws4["A16"] = "Chessboard Coverage & Core-Rate Structure Diagnostic"
    ws4["A16"].font = st["sec"]
    for i, (k_lbl, k_val) in enumerate([
        ("1-Way Sector Coverage Range (Flat Illusion)", f"{dg['s3']['sec_cov_1way_range'][0]*100:.1f}% to {dg['s3']['sec_cov_1way_range'][1]*100:.1f}%"),
        ("1-Way Age-Band Coverage Range (Flat Illusion)", f"{dg['s3']['age_cov_1way_range'][0]*100:.1f}% to {dg['s3']['age_cov_1way_range'][1]*100:.1f}%"),
        ("Even (Sector+Age) Cells Mean Sub-Register Coverage / Core Rate", f"{dg['s3']['even_cell_cov_mean']*100:.1f}% coverage / {dg['s3']['even_core_rate_mean']*100:.1f}% core"),
        ("Odd (Sector+Age) Cells Mean Sub-Register Coverage / Core Rate", f"{dg['s3']['odd_cell_cov_mean']*100:.1f}% coverage / {dg['s3']['odd_core_rate_mean']*100:.1f}% core"),
    ], 17):
        ws4.cell(i, 1, k_lbl).font = st["bold"]
        ws4.cell(i, 4, k_val).font = st["body"]

    # ==================== TAB 5: Variant & Rival Matrix ====================
    ws5 = wb.create_sheet("Variant & Rival Matrix")
    ws5["A1"] = "Robustness Across 1,728 Estimator Combinations and Comparison Against Failing Routes"
    ws5["A1"].font = st["title"]
    ws5["A2"] = (
        f"Full 12x12x12 Cartesian sweep: {fig['cartesian']['flips_prov']}/1,728 province classification flips, "
        f"{fig['cartesian']['flips_bridge']}/1,728 bridge rank flips, min province margin {fig['cartesian']['min_prov_margin_pp']:.2f} pp, "
        f"min bridge gaps +{fig['cartesian']['min_br_gap12_k']:.2f}k and +{fig['cartesian']['min_br_gap23_k']:.2f}k."
    )
    ws5["A2"].font = st["subtitle"]
    hdr5 = ["Route / Estimator", "National S1 (k)", "National S2 (k)", "National S3 (k)", "Official Total (k)", "Bridge Rank Order", "Province Calls Match Golden?"]
    for ci, h in enumerate(hdr5, 1):
        ws5.cell(5, ci, h)
    gold_call = fig["route_summaries"]["golden"]["call"]
    for idx, (rk, rdict) in enumerate(fig["route_summaries"].items()):
        r = 6 + idx
        ws5.cell(r, 1, rdict["name"])
        ws5.cell(r, 2, rdict["s1_total_k"])
        ws5.cell(r, 3, rdict["s2_total_k"])
        ws5.cell(r, 4, rdict["s3_total_k"])
        ws5.cell(r, 5, rdict["official_total_k"])
        ws5.cell(r, 6, " > ".join(x.split()[0] for x in rdict["bridge_rank"]))
        ws5.cell(r, 7, "MATCH" if rdict["call"] == gold_call else "MISMATCH (FLIPPED)")
    _style_table(ws5, 5, 5 + len(fig["route_summaries"]), 1, 7, st, num_fmts={
        2: "#,##0.00", 3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00",
    })

    # ==================== TAB 6: Inputs & Scope ====================
    ws6 = wb.create_sheet("Inputs & Scope")
    ws6["A1"] = "Statutory Parameters, Conformed Frames, and Record Deduplication Log"
    ws6["A1"].font = st["title"]
    params = [
        ("Methodology Reference", "JILRO-METH-2026-08"),
        ("Statutory Accuracy Tolerance (+/-)", 0.05),
        ("Danish Statutory Workweek (Hours/FTE)", 37),
        ("As-Of Register Cutoff", "2026-12-31"),
        ("Excluded 2025 Preliminary Pilot Rows", fig["cleaning"]["pilot_rows_excluded"]),
        ("Step 1 Spells (Raw -> Deduplicated)", f"{fig['cleaning']['s1_raw_rows']} -> {fig['cleaning']['s1_dedup_rows']} (-{fig['cleaning']['s1_dups_removed']} dups)"),
        ("Step 2 Interviews (Raw -> Deduplicated)", f"{fig['cleaning']['s2_raw_rows']} -> {fig['cleaning']['s2_dedup_rows']} (-{fig['cleaning']['s2_dups_removed']} dups)"),
        ("Step 3 2026 Sub-Register Filings (Raw -> Dedup)", f"{fig['cleaning']['s3_2026_raw_rows']} -> {fig['cleaning']['s3_2026_dedup_rows']} (-{fig['cleaning']['s3_2026_dups_removed']} dups)"),
    ]
    for i, (k, val) in enumerate(params, 3):
        ws6.cell(i, 1, k).font = st["bold"]
        c = ws6.cell(i, 2, val)
        c.font = st["body"]
        if k == "Statutory Accuracy Tolerance (+/-)":
            c.number_format = "0.0%"

    for ci, h in enumerate(["Province", "Raw Payroll (k)", "Small Share", "Medium Share", "Large Share", "Households (k)"], 1):
        ws6.cell(11, ci, h)
    for idx, p in enumerate(provs):
        r = 12 + idx
        ws6.cell(r, 1, p)
        ws6.cell(r, 2, fig["raw_payroll_k"][p])
        ws6.cell(r, 3, 0.30)
        ws6.cell(r, 4, 0.35)
        ws6.cell(r, 5, 0.35)
        ws6.cell(r, 6, fig["households_k"][p])
    _style_table(ws6, 11, 19, 1, 6, st, num_fmts={2: "#,##0.0", 3: "0.0%", 4: "0.0%", 5: "0.0%", 6: "#,##0.0"})

    for ws in wb.worksheets:
        _fit_cols(ws)
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws1.column_dimensions["I"].width = 25

    wb.save(out_path)
    _recalc_with_calc(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Ernst Gregersen",
        last_by="Inga Nissen",
        created="2026-12-31T12:15:00Z",
        modified="2026-12-31T12:42:00Z",
        title="JILRO CY 2026 Provincial Active Employment Register Reconciliation Workbook",
        excel=True,
        company=ORG,
    )


def _write_csv_deliverable(fig, out_path):
    gp = fig["golden"]["provinces"]
    br_str = " > ".join(fig["golden"]["bridge_rank"])
    hdr = [
        "province", "raw_payroll_jobs_k", "phantom_payroll_overcoverage_k",
        "informal_self_employment_k", "nonpayroll_core_workers_k",
        "official_active_employment_k", "net_gap_k", "net_gap_pct",
        "tolerance_classification", "official_band_low_k", "official_band_high_k",
        "national_bridge_rank_order",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(hdr)
        for p in analysis.PROVINCES:
            d = gp[p]
            w.writerow([
                p,
                f"{d['raw_payroll_k']:.2f}",
                f"{d['phantom_overcov_k']:.2f}",
                f"{d['informal_selfemp_k']:.2f}",
                f"{d['nonpayroll_core_k']:.2f}",
                f"{d['official_employed_k']:.2f}",
                f"{d['net_gap_k']:.2f}",
                f"{d['net_gap_pct']:.2f}",
                d["classification"],
                f"{d['official_band'][0]:.2f}",
                f"{d['official_band'][1]:.2f}",
                br_str,
            ])


def _build_pptx(fig, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    TEAL = RGBColor(0x0E, 0x74, 0x90)
    SLATE = RGBColor(0x47, 0x55, 0x69)
    DARK = RGBColor(0x1E, 0x29, 0x3B)
    RED = RGBColor(0xB9, 0x1C, 0x1C)
    GREEN = RGBColor(0x15, 0x80, 0x3D)
    AMBER = RGBColor(0xB4, 0x53, 0x09)
    LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    BORDER = RGBColor(0xCB, 0xD5, 0xE1)

    nat = fig["golden"]["national"]
    gp = fig["golden"]["provinces"]
    dg = fig["diagnostics"]
    rs = fig["route_summaries"]

    def _chrome(slide, title_txt, sub_txt, page_no):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.10))
        bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.23), Inches(0.46))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = title_txt
        p.font.name = "Calibri"; p.font.size = Pt(18.5); p.font.bold = True; p.font.color.rgb = WHITE
        sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.64), Inches(12.23), Inches(0.36))
        stf = sb.text_frame; stf.word_wrap = True
        sp = stf.paragraphs[0]; sp.text = sub_txt
        sp.font.name = "Calibri"; sp.font.size = Pt(11); sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.23), Inches(0.30))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Jutland and Islands Labour Register Office (JILRO) | CY 2026 Register Quality Briefing | Ref JILRO-METH-2026-08   |   Slide {page_no} of 6"
        fp.font.name = "Calibri"; fp.font.size = Pt(9); fp.font.color.rgb = SLATE

    def _card(slide, x, y, w, h, kpi, label, sub, accent=NAVY):
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid(); sh.fill.fore_color.rgb = LIGHT_BG
        sh.line.color.rgb = BORDER; sh.line.width = Pt(1)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.08))
        bar.fill.solid(); bar.fill.fore_color.rgb = accent; bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.16), Inches(w - 0.36), Inches(h - 0.24))
        tf = tb.text_frame; tf.word_wrap = True
        p0 = tf.paragraphs[0]; p0.text = kpi
        p0.font.name = "Calibri"; p0.font.size = Pt(24); p0.font.bold = True; p0.font.color.rgb = accent
        p1 = tf.add_paragraph(); p1.text = label; p1.space_before = Pt(2)
        p1.font.name = "Calibri"; p1.font.size = Pt(11.5); p1.font.bold = True; p1.font.color.rgb = DARK
        p2 = tf.add_paragraph(); p2.text = sub; p2.space_before = Pt(3)
        p2.font.name = "Calibri"; p2.font.size = Pt(10); p2.font.color.rgb = SLATE

    # --- Slide 1: Executive Recommendation & Ranked Bridge ---
    s1 = prs.slides.add_slide(blank)
    _chrome(
        s1,
        "CY 2026 Official Active Employment: 1,129.63k Residents",
        "Four provinces breach the +/-5.0% statutory payroll accuracy tolerance (2 Overstated, 2 Understated); Phantom Payroll leads the national bridge",
        1,
    )
    _card(s1, 0.55, 1.32, 2.90, 1.55, f"{nat['official_employed_k']:,.2f}k", "Official Active Employment", f"vs {nat['raw_payroll_k']:,.1f}k raw payroll ({nat['net_gap_pct']:+.2f}% net)", NAVY)
    _card(s1, 3.65, 1.32, 2.90, 1.55, f"-{nat['phantom_overcov_k']:.2f}k", "#1 Phantom Payroll Overcoverage", "Largest national gap (52.7% gross bridge)", RED)
    _card(s1, 6.75, 1.32, 2.90, 1.55, f"+{nat['informal_selfemp_k']:.2f}k", "#2 Informal Self-Employment", "2nd largest gap (+85.5k below #1)", TEAL)
    _card(s1, 9.85, 1.32, 2.93, 1.55, f"+{nat['nonpayroll_core_k']:.2f}k", "#3 Non-Payroll Core Workers", "3rd largest gap (+24.4k below #2)", GREEN)

    # Decision box
    box = s1.shapes.add_textbox(Inches(0.55), Inches(3.12), Inches(12.23), Inches(3.75))
    tf = box.text_frame; tf.word_wrap = True
    bullets = [
        ("Overstated Provinces (Net Gap < -5.0%): ", f"West Zealand ({gp['West Zealand']['official_employed_k']:.2f}k vs {gp['West Zealand']['raw_payroll_k']:.1f}k raw, {gp['West Zealand']['net_gap_pct']:+.2f}%) and North Zealand ({gp['North Zealand']['official_employed_k']:.2f}k vs {gp['North Zealand']['raw_payroll_k']:.1f}k raw, {gp['North Zealand']['net_gap_pct']:+.2f}%). High phantom payroll overcoverage (-22.5% and -22.1%) overwhelms modest informal and non-payroll additions."),
        ("Understated Provinces (Net Gap > +5.0%): ", f"North Jutland ({gp['North Jutland']['official_employed_k']:.2f}k vs {gp['North Jutland']['raw_payroll_k']:.1f}k raw, {gp['North Jutland']['net_gap_pct']:+.2f}%) and South Jutland ({gp['South Jutland']['official_employed_k']:.2f}k vs {gp['South Jutland']['raw_payroll_k']:.1f}k raw, {gp['South Jutland']['net_gap_pct']:+.2f}%). Concentrated primary-job non-payroll core workers (+11.9% and +11.6% of raw payroll) push official counts well above raw payroll."),
        ("Within Tolerance Provinces ([-5.0%, +5.0%] inclusive): ", f"Copenhagen City ({gp['Copenhagen City']['official_employed_k']:.2f}k, {gp['Copenhagen City']['net_gap_pct']:+.2f}%), Copenhagen Suburbs ({gp['Copenhagen Suburbs']['official_employed_k']:.2f}k, {gp['Copenhagen Suburbs']['net_gap_pct']:+.2f}%), East Jutland ({gp['East Jutland']['official_employed_k']:.2f}k, {gp['East Jutland']['net_gap_pct']:+.2f}%), and Funen ({gp['Funen']['official_employed_k']:.2f}k, {gp['Funen']['net_gap_pct']:+.2f}%). In all four, large offsetting coverage channels nearly cancel out."),
        ("Why Standard Methods Fail: ", "Majority vote, OLS/GBDT, and 1-way stratification misclassify 6 of 8 provinces and invert the bridge; pooled Dawid-Skene + GBDT + sub-register IPF misclassifies six of the eight provinces. Across 1,728 valid estimator combinations, 0/1,728 flip any call."),
    ]
    for i, (lead, rest) in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run(); r1.text = lead; r1.font.name = "Calibri"; r1.font.size = Pt(12.5); r1.font.bold = True; r1.font.color.rgb = NAVY
        r2 = p.add_run(); r2.text = rest; r2.font.name = "Calibri"; r2.font.size = Pt(12); r2.font.color.rgb = DARK

    # --- Slide 2: Provincial Reconciliation Table ---
    s2 = prs.slides.add_slide(blank)
    _chrome(s2, "Provincial Employment Reconciliation & +/-5.0% Tolerance Calls", "Exact identity: Official = Raw Payroll - Phantom Payroll + Informal Self-Employment + Non-Payroll Core (thousands)", 2)
    rows_n = 10
    cols_n = 8
    tbl_sh = s2.shapes.add_table(rows_n, cols_n, Inches(0.55), Inches(1.32), Inches(12.23), Inches(5.35))
    tbl = tbl_sh.table
    col_w = [2.20, 1.15, 1.30, 1.30, 1.30, 1.35, 1.25, 2.38]
    for ci, w in enumerate(col_w):
        tbl.columns[ci].width = Inches(w)
    hdrs = ["Province", "Raw (k)", "-S1 Phantom", "+S2 Informal", "+S3 Non-Pay", "Official (k)", "Net Gap %", "Tolerance Call"]
    for ci, h in enumerate(hdrs):
        c = tbl.cell(0, ci); c.text = h
        c.fill.solid(); c.fill.fore_color.rgb = NAVY
        p = c.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10.5); p.font.bold = True; p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
    for r_i, prov in enumerate(analysis.PROVINCES, 1):
        d = gp[prov]
        vals = [prov, f"{d['raw_payroll_k']:.1f}", f"-{d['phantom_overcov_k']:.2f}", f"+{d['informal_selfemp_k']:.2f}",
                f"+{d['nonpayroll_core_k']:.2f}", f"{d['official_employed_k']:.2f}", f"{d['net_gap_pct']:+.2f}%", d["classification"]]
        for ci, val in enumerate(vals):
            c = tbl.cell(r_i, ci); c.text = val
            p = c.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10.5); p.font.color.rgb = DARK
            p.alignment = PP_ALIGN.LEFT if ci in (0, 7) else PP_ALIGN.RIGHT
            if ci == 7:
                p.font.bold = True
                if val == "Overstated": p.font.color.rgb = RED
                elif val == "Understated": p.font.color.rgb = AMBER
                else: p.font.color.rgb = GREEN
    tot_vals = ["Denmark Total", f"{nat['raw_payroll_k']:.1f}", f"-{nat['phantom_overcov_k']:.2f}",
                f"+{nat['informal_selfemp_k']:.2f}", f"+{nat['nonpayroll_core_k']:.2f}",
                f"{nat['official_employed_k']:.2f}", f"{nat['net_gap_pct']:+.2f}%", "2 Over / 4 Tol / 2 Under"]
    for ci, val in enumerate(tot_vals):
        c = tbl.cell(9, ci); c.text = val; c.fill.solid(); c.fill.fore_color.rgb = RGBColor(0xED, 0xF2, 0xF7)
        p = c.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10.5); p.font.bold = True; p.font.color.rgb = NAVY
        p.alignment = PP_ALIGN.LEFT if ci in (0, 7) else PP_ALIGN.RIGHT

    # --- Slide 3: National Coverage Bridge Chart ---
    s3 = prs.slides.add_slide(blank)
    _chrome(s3, "National Coverage Bridge: Golden vs Naive & Standard ML Routes", "Absolute channel totals (thousands): shortcuts invert the bridge or miss every channel by 43k to 101k", 3)
    cd = CategoryChartData()
    cd.categories = ["#1 Phantom Payroll (|S1|)", "#2 Informal Self-Emp (|S2|)", "#3 Non-Payroll Core (|S3|)"]
    cd.add_series("Golden (Tier-DS / 2SLS / Census-IPF)", (round(nat["phantom_overcov_k"], 2), round(nat["informal_selfemp_k"], 2), round(nat["nonpayroll_core_k"], 2)))
    cd.add_series("Reflex (Maj Vote / OLS / 1-Way Sec)", (rs["reflex"]["s1_total_k"], rs["reflex"]["s2_total_k"], rs["reflex"]["s3_total_k"]))
    cd.add_series("Rigorous ML (Pool DS / GBDT / Sub-IPF)", (rs["rigorous_ml"]["s1_total_k"], rs["rigorous_ml"]["s2_total_k"], rs["rigorous_ml"]["s3_total_k"]))
    ch = s3.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.32), Inches(12.23), Inches(4.55), cd).chart
    ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
    nt = s3.shapes.add_textbox(Inches(0.55), Inches(6.00), Inches(12.23), Inches(0.95))
    np0 = nt.text_frame.paragraphs[0]; nt.text_frame.word_wrap = True
    np0.text = (
        "Key Bridge Finding: Under the Reflex route, Informal Self-Employment (145.9k) overtakes Phantom Payroll (96.1k), inverting the #1/#2 national rank. "
        "Under the Rigorous ML route, Pooled Dawid-Skene overstates S1 by +57.5k (254.7k), GBDT overstates S2 by +42.7k (145.2k), and Sub-Register IPF understates S3 by -46.9k (27.3k)."
    )
    np0.font.name = "Calibri"; np0.font.size = Pt(11); np0.font.color.rgb = DARK

    # --- Slide 4: Step 1 & Step 2 Evidence ---
    s4 = prs.slides.add_slide(blank)
    _chrome(s4, "Channel 1 (Latent-Class Screens) & Channel 2 (Encouragement IV)", "Self-contained out-of-sample checks F1 (+684.1 LL) and F2 (7.24x-7.38x RMSE) force the structural models", 4)
    tb_l = s4.shapes.add_textbox(Inches(0.55), Inches(1.32), Inches(5.90), Inches(5.45))
    tfl = tb_l.text_frame; tfl.word_wrap = True
    p = tfl.paragraphs[0]; p.text = "Channel 1: Rotating Agency Screen Reliability (-S1)"; p.font.name = "Calibri"; p.font.size = Pt(14); p.font.bold = True; p.font.color.rgb = NAVY
    for line in [
        "Three independent agency screens (Tax, Social Insurance, Municipal Residency) across 48,000 deduplicated spells with zero ground-truth labels.",
        f"Tier-stratified Dawid-Skene MLE reveals one crisp screen per tier (Se ~91%-92%, Sp ~95%-96%) while the other two screens sit near Se ~28%-30%: Municipal in Small, Social in Medium, Tax in Large.",
        "Because two screens miss ~70% of true phantoms in every tier, majority vote collapses to 96.1k (-101k error), pushing Copenhagen City (+7.97%) and Suburbs (+7.24%) into false Understated calls.",
        f"Pooled Dawid-Skene ignores tier rotation and inflates S1 to 254.7k, pushing Copenhagen City (-11.30%) and Suburbs (-11.90%) into false Overstated calls. Held-out Q4 8-cell LL favors tier-stratified MLE by +{dg['s1']['delta_ll_vs_pool_ds']:.1f} nats.",
    ]:
        q = tfl.add_paragraph(); q.text = "- " + line; q.space_before = Pt(8); q.font.name = "Calibri"; q.font.size = Pt(11); q.font.color.rgb = DARK

    tb_r = s4.shapes.add_textbox(Inches(6.85), Inches(1.32), Inches(5.90), Inches(5.45))
    tfr = tb_r.text_frame; tfr.word_wrap = True
    p = tfr.paragraphs[0]; p.text = "Channel 2: Diary Always-Taker Selection & IV (+S2)"; p.font.name = "Calibri"; p.font.size = Pt(14); p.font.bold = True; p.font.color.rgb = TEAL
    for line in [
        "48,000 household interviews pair baseline informal hours with an optional confidential time diary and two randomized 50/50 outreach lotteries (anonymity letter Z1, independent enumerator Z2).",
        f"First-stage encouragement compliance is strong in every province (min F = {dg['s2']['first_stage_F_min']:.1f}), cleanly identifying each province's causal disclosure lift Delta_p.",
        "High-informal households voluntarily adopt the diary unencouraged (positive always-taker selection), so OLS (145.9k), Diary-Only (145.9k), and 300-tree GBDT T-learner (145.2k) severely overstate East Jutland (+17.99% / +6.98%) and Funen (+17.31% / +7.12%).",
        f"Split-instrument reduced-form prediction (fitting on Z1=0 to predict (1,1)-(0,0) jump): IV RMSE {dg['s2']['rmse_rf_jump_iv']:.5f} beats OLS by {dg['s2']['f2_ratio_vs_ols']:.2f}x and GBDT by {dg['s2']['f2_ratio_vs_gbdt']:.2f}x.",
    ]:
        q = tfr.add_paragraph(); q.text = "- " + line; q.space_before = Pt(8); q.font.name = "Calibri"; q.font.size = Pt(11); q.font.color.rgb = DARK

    # --- Slide 5: Step 3 Evidence & Chessboard Structure ---
    s5 = prs.slides.add_slide(blank)
    _chrome(s5, "Channel 3: Census-Seeded IPF Undoes 4x4 Chessboard Coverage Bias", "Flat 1-way marginal coverage (44%-54%) hides 84% vs 10% cell selection; Census IPF recovers +74.24k core workers", 5)
    cd5 = CategoryChartData()
    cd5.categories = ["South Jutland", "North Jutland", "Copenhagen City", "Copenhagen Suburbs", "Denmark Total (x0.2)"]
    cd5.add_series("Census-2021 IPF (Golden)", (round(gp["South Jutland"]["nonpayroll_core_k"], 2), round(gp["North Jutland"]["nonpayroll_core_k"], 2), round(gp["Copenhagen City"]["nonpayroll_core_k"], 2), round(gp["Copenhagen Suburbs"]["nonpayroll_core_k"], 2), round(nat["nonpayroll_core_k"] * 0.2, 2)))
    cd5.add_series("1-Way Sector Stratification", (round(fig["rivals"]["s3"]["one_way_sector"]["South Jutland"], 2), round(fig["rivals"]["s3"]["one_way_sector"]["North Jutland"], 2), round(fig["rivals"]["s3"]["one_way_sector"]["Copenhagen City"], 2), round(fig["rivals"]["s3"]["one_way_sector"]["Copenhagen Suburbs"], 2), round(rs["drop_s3_1way"]["s3_total_k"] * 0.2, 2)))
    cd5.add_series("Sub-Register-Seeded IPF", (round(fig["rivals"]["s3"]["subreg_seeded_ipf"]["South Jutland"], 2), round(fig["rivals"]["s3"]["subreg_seeded_ipf"]["North Jutland"], 2), round(fig["rivals"]["s3"]["subreg_seeded_ipf"]["Copenhagen City"], 2), round(fig["rivals"]["s3"]["subreg_seeded_ipf"]["Copenhagen Suburbs"], 2), round(rs["drop_s3_subipf"]["s3_total_k"] * 0.2, 2)))
    ch5 = s5.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.30), Inches(12.23), Inches(4.25), cd5).chart
    ch5.has_legend = True; ch5.legend.position = XL_LEGEND_POSITION.BOTTOM; ch5.legend.include_in_layout = False
    nt5 = s5.shapes.add_textbox(Inches(0.55), Inches(5.70), Inches(12.23), Inches(1.20))
    p5 = nt5.text_frame.paragraphs[0]; nt5.text_frame.word_wrap = True
    p5.text = (
        f"Structural Mechanism & Falsification F3: Even (sector+age) cells exhibit {dg['s3']['even_cell_cov_mean']*100:.1f}% voluntary coverage with {dg['s3']['even_core_rate_mean']*100:.1f}% core rates, "
        f"while odd cells exhibit {dg['s3']['odd_cell_cov_mean']*100:.1f}% coverage with {dg['s3']['odd_core_rate_mean']*100:.1f}% core rates. Because 1-way sector ({dg['s3']['sec_cov_1way_range'][0]*100:.1f}%-{dg['s3']['sec_cov_1way_range'][1]*100:.1f}%) "
        f"and age ({dg['s3']['age_cov_1way_range'][0]*100:.1f}%-{dg['s3']['age_cov_1way_range'][1]*100:.1f}%) totals appear flat, 1-way and sub-register-seeded IPF understate South/North Jutland by ~9k each, flipping both out of Understated. "
        f"2D cell rates beat 1-way sector by {dg['s3']['f3_ratio_vs_1way_sector']:.2f}x on 2025->2026 RMSE, and Census-IPF preserves 2021 2x2 log-odds exactly (0.000 vs 4.238)."
    )
    p5.font.name = "Calibri"; p5.font.size = Pt(10.5); p5.font.color.rgb = DARK

    # --- Slide 6: Robustness & Publication Sign-Off ---
    s6 = prs.slides.add_slide(blank)
    _chrome(s6, "Full 1,728-Variant Robustness and CY 2026 Publication Package", "Zero flips across all 12x12x12 defensible estimator combinations; pipeline CSV and Calc-verified workbook aligned", 6)
    _card(s6, 0.55, 1.35, 3.85, 1.65, "0 / 1,728", "Province & Bridge Flips", "12 S1 x 12 S2 x 12 S3 valid estimators tested blindly", GREEN)
    _card(s6, 4.74, 1.35, 3.85, 1.65, f"{fig['cartesian']['min_prov_margin_pp']:.2f} pp", "Worst-Case Tolerance Margin", "Across all 8 provinces and all 1,728 combinations", NAVY)
    _card(s6, 8.93, 1.35, 3.85, 1.65, f"+{fig['cartesian']['min_br_gap12_k']:.1f}k / +{fig['cartesian']['min_br_gap23_k']:.1f}k", "Minimum National Bridge Gaps", "Worst-case separation (#1 vs #2 and #2 vs #3)", TEAL)

    tb6 = s6.shapes.add_textbox(Inches(0.55), Inches(3.25), Inches(12.23), Inches(3.60))
    tf6 = tb6.text_frame; tf6.word_wrap = True
    items6 = [
        ("Step 1 Valid Family (12 Variants): ", "Tier-stratified EM MLE, direct L-BFGS-B MLE, Hui-Walter closed-form Method of Moments, MAP EM (alpha 1 & 2), posterior expectations, cell-independent MAP EM, alternate start, Q1-Q3 / Q2-Q4 holdouts, information-weighted deconvolution, and best-screen Rogan-Gladen."),
        ("Step 2 Valid Family (12 Variants): ", "Province-specific 2SLS on (Z1,Z2) with and without demographic controls, saturated (Z1,Z2,Z1*Z2), Wald single-instrument (Z1, Z2, Z1|Z2, Z1+Z2), LIML with and without covariates, two-step optimal GMM IV, and 2026-only 2SLS."),
        ("Step 3 Valid Family (12 Variants): ", "Census-2021-seeded Deming-Stephan IPF (headcount-weighted, unweighted, median, 10%-trimmed, 2025-26 pooled, EB-shrunk rates), minimum chi-squared raking, Hellinger raking, national Census seed, two-step 2025-26 IPF, and independence-product marginals."),
        ("Conformed Deliverables: ", "jilro_2026_conformed_province_employment_register.csv (pipeline ingestion), jilro_2026_employment_reconciliation_workbook.xlsx (6 linked sheets + chart), and jilro_2026_register_quality_briefing.pptx (this deck)."),
    ]
    for i, (lead, rest) in enumerate(items6):
        p = tf6.paragraphs[0] if i == 0 else tf6.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run(); r1.text = lead; r1.font.name = "Calibri"; r1.font.size = Pt(12); r1.font.bold = True; r1.font.color.rgb = NAVY
        r2 = p.add_run(); r2.text = rest; r2.font.name = "Calibri"; r2.font.size = Pt(11.5); r2.font.color.rgb = DARK

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Ernst Gregersen",
        last_by="Inga Nissen",
        created="2026-12-31T13:05:00Z",
        modified="2026-12-31T13:32:00Z",
        title="JILRO CY 2026 Provincial Active Employment Register Quality Briefing",
        company=ORG,
    )


def build_golden():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    gdir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir, exist_ok=True)

    csv_path = os.path.join(gdir, "jilro_2026_conformed_province_employment_register.csv")
    xlsx_path = os.path.join(gdir, "jilro_2026_employment_reconciliation_workbook.xlsx")
    pptx_path = os.path.join(gdir, "jilro_2026_register_quality_briefing.pptx")

    _write_csv_deliverable(fig, csv_path)
    _build_workbook(fig, xlsx_path)
    _build_pptx(fig, pptx_path)

    stamps = {
        xlsx_path: dt.datetime(2026, 12, 31, 13, 42, 0, tzinfo=CPH),
        pptx_path: dt.datetime(2026, 12, 31, 14, 32, 0, tzinfo=CPH),
        csv_path: dt.datetime(2026, 12, 31, 14, 48, 0, tzinfo=CPH),
    }
    for fp, tm in stamps.items():
        ts = tm.timestamp()
        os.utime(fp, (ts, ts))

    gzip_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, gzip_path, prefix="", zone="Europe/Copenhagen")
    print(f"Built 3 golden deliverables -> {gzip_path}")


if __name__ == "__main__":
    build_golden()
