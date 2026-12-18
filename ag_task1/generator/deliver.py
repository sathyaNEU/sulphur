#!/usr/bin/env python3
"""Build golden deliverables for ag_task1 v6:
  1. pinheiros_2027_capacity_model.xlsx          (5 domain-native tabs, Calc-cached live formulas, native BarChart)
  2. pinheiros_2027_capacity_committee_deck.pptx (7-slide 16:9 trustee briefing deck with crisp matplotlib charts)
  3. ag_task1/golden.zip                         (deterministic archive with distinct America/Sao_Paulo timestamps)
"""
import datetime as dt
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from zoneinfo import ZoneInfo

import lxml.etree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Pinheiros Asset Management S.A."
BRT = ZoneInfo("America/Sao_Paulo")

# Executive palette (B3 Navy, Institutional Teal, Slate, Muted Coral, Soft Ice)
HEX_NAVY = "1B365D"
HEX_TEAL = "0F6B7A"
HEX_SLATE = "4A5568"
HEX_DARK = "1A202C"
HEX_CORAL = "C53030"
HEX_ICE = "F0F4F8"
HEX_PASS_BG = "E6F4EA"
HEX_CEIL_BG = "D2EBF0"
HEX_FAIL_BG = "FCE8E6"
HEX_ZEBRA = "F7FAFC"

RGB_NAVY = PptxRGB(0x1B, 0x36, 0x5D)
RGB_TEAL = PptxRGB(0x0F, 0x6B, 0x7A)
RGB_SLATE = PptxRGB(0x4A, 0x55, 0x68)
RGB_DARK = PptxRGB(0x1A, 0x20, 0x2C)
RGB_CORAL = PptxRGB(0xC5, 0x30, 0x30)
RGB_WHITE = PptxRGB(0xFF, 0xFF, 0xFF)
RGB_ICE = PptxRGB(0xF0, 0xF4, 0xF8)
RGB_BORDER = PptxRGB(0xCB, 0xD5, 0xE0)
RGB_CEIL_BG = PptxRGB(0xD2, 0xEB, 0xF0)
RGB_FAIL_BG = PptxRGB(0xFC, 0xE8, 0xE6)
RGB_PASS_BG = PptxRGB(0xE6, 0xF4, 0xEA)


def _recalc_with_calc(xlsx_path):
    """Recalculate all Excel formulas via headless LibreOffice Calc and inject cached <v> values."""
    with tempfile.TemporaryDirectory(prefix="calc_ag1v6_") as tmp:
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
    med = Side(border_style="medium", color=HEX_NAVY)
    return {
        "title": Font(name="Calibri", size=14, bold=True, color=HEX_NAVY),
        "sub": Font(name="Calibri", size=10, italic=True, color=HEX_SLATE),
        "sec": Font(name="Calibri", size=11, bold=True, color=HEX_NAVY),
        "call_font": Font(name="Calibri", size=11, bold=True, color=HEX_NAVY),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "hdr_fill": PatternFill("solid", fgColor=HEX_NAVY),
        "call_fill": PatternFill("solid", fgColor=HEX_CEIL_BG),
        "pass_fill": PatternFill("solid", fgColor=HEX_PASS_BG),
        "fail_fill": PatternFill("solid", fgColor=HEX_FAIL_BG),
        "zebra": PatternFill("solid", fgColor=HEX_ZEBRA),
        "body": Font(name="Calibri", size=10, color=HEX_DARK),
        "bold": Font(name="Calibri", size=10, bold=True, color=HEX_DARK),
        "note": Font(name="Calibri", size=9, italic=True, color=HEX_SLATE),
        "border": Border(bottom=thin),
        "top_med": Border(top=med, bottom=thin),
        "box": Border(left=thin, right=thin, top=thin, bottom=thin),
    }


def _set_header_row(ws, row_idx, headers, st):
    for c_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row_idx, column=c_idx, value=text)
        cell.font = st["hdr_font"]
        cell.fill = st["hdr_fill"]
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row_idx].height = 24


def build_golden_xlsx(fig, out_path):
    st = _xl_styles()
    wb = openpyxl.Workbook()
    tiers = fig["tier_table"]
    diag = fig["diagnostics"]
    params = fig["params"]
    counts = fig["counts"]

    # =========================================================================
    # TAB 1: Executive Capacity Decision
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Executive Capacity Decision"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "Pinheiros IBrX-Alpha Master FIM: CY 2027 AUM Capacity Ceiling Model"
    ws1["A1"].font = st["title"]
    ws1["A2"] = "Pinheiros Asset Management S.A. (Sao Paulo, Brazil) | Valuation As-Of 31 December 2026 | Currency: BRL"
    ws1["A2"].font = st["sub"]

    ws1["A4"] = "RECOMMENDED CEILING:"
    ws1["A4"].font = st["call_font"]
    ws1["B4"] = (
        "Set the CY 2027 AUM deployment ceiling for Pinheiros IBrX-Alpha Master FIM at BRL 250 million "
        "(rejecting BRL 300M, BRL 350M, and BRL 400M)."
    )
    ws1["B4"].font = st["call_font"]
    for col in range(1, 12):
        ws1.cell(row=4, column=col).fill = st["call_fill"]
        ws1.cell(row=4, column=col).border = st["box"]
    ws1.merge_cells("B4:K4")
    ws1.row_dimensions[4].height = 24

    ws1["A6"] = "1. Projected CY 2027 Net Information Ratio Across Authorized AUM Tiers (Linked to Component Tabs)"
    ws1["A6"].font = st["sec"]
    hdr1 = [
        "Authorized Tier", "AUM Ceiling (BRL M)", "Charter Alpha (bps/yr)",
        "Adverse Selection (bps/yr)", "Unfilled Drag (bps/yr)", "Fixed Fee (bps/yr)",
        "Net Active Alpha (bps/yr)", "Active Volatility (bps/yr)", "Projected Net IR",
        "Clears 1.00 Floor", "Ceiling Status",
    ]
    _set_header_row(ws1, 7, hdr1, st)

    for idx, row in enumerate(tiers):
        r = 8 + idx
        tcode = row["tier"]
        ws1.cell(row=r, column=1, value=tcode)
        ws1.cell(row=r, column=2, value=f"='Tier Inputs & Policy'!B{14 + idx}")
        ws1.cell(row=r, column=3, value="='Tier Inputs & Policy'!B4")
        ws1.cell(row=r, column=4, value=f"='Execution Markout Model'!B{17 + idx}")
        ws1.cell(row=r, column=5, value=f"='Intraday Liquidity Replay'!B{18 + idx}")
        ws1.cell(row=r, column=6, value=f"=10000*'Tier Inputs & Policy'!$B$5/B{r}")
        ws1.cell(row=r, column=7, value=f"=C{r}-D{r}-E{r}-F{r}")
        ws1.cell(row=r, column=8, value=f"='Active Risk & Fragility'!E{22 + idx}")
        ws1.cell(row=r, column=9, value=f"=G{r}/H{r}")
        ws1.cell(row=r, column=10, value=f'=IF(I{r}>=\'Tier Inputs & Policy\'!$B$8,"PASS","BREACH")')
        if idx == 0:
            ws1.cell(row=r, column=11, value=f'=IF(J{r}="PASS","COMPLIANT","REJECT")')
        else:
            ws1.cell(row=r, column=11, value=f'=IF(AND(J{r}="PASS",LEFT(K{r-1},9)="COMPLIANT"),IF(I{r+1}<\'Tier Inputs & Policy\'!$B$8,"COMPLIANT (CEILING)","COMPLIANT"),"REJECT")' if idx < len(tiers) - 1 else f'=IF(AND(J{r}="PASS",LEFT(K{r-1},9)="COMPLIANT"),"COMPLIANT (CEILING)","REJECT")')

        fill = st["call_fill"] if tcode == "BRL_250M" else (st["pass_fill"] if row["clears_floor"] else st["fail_fill"])
        for c_idx in range(1, 12):
            cell = ws1.cell(row=r, column=c_idx)
            cell.font = st["bold"] if tcode == "BRL_250M" else st["body"]
            cell.fill = fill
            cell.border = st["border"]
            if c_idx == 1 or c_idx >= 10:
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(horizontal="right")
        ws1.cell(row=r, column=2).number_format = "#,##0"
        for c_idx in (3, 4, 5, 6, 7, 8):
            ws1.cell(row=r, column=c_idx).number_format = "#,##0.0"
        ws1.cell(row=r, column=9).number_format = "0.000"

    # Summary KPI cells derived via Excel formulas
    ws1["A16"] = "Binding Ceiling Summary"
    ws1["A16"].font = st["sec"]
    kpi_rows = [
        ("Highest Compliant CY 2027 Ceiling (BRL M)", '=INDEX(B8:B14,MATCH("COMPLIANT (CEILING)",K8:K14,0))', "#,##0"),
        ("Ceiling Net IR Clearance Above 1.00 Floor", '=INDEX(I8:I14,MATCH("COMPLIANT (CEILING)",K8:K14,0))-\'Tier Inputs & Policy\'!B8', "+0.000;-0.000;0.000"),
        ("Next Higher Tier (BRL 300M) Net IR Shortfall", "=I12-'Tier Inputs & Policy'!B8", "+0.000;-0.000;0.000"),
        ("Compliant Tiers Count (Clearing 1.00 Prefix)", '=COUNTIF(K8:K14,"COMPLIANT*")', "0"),
    ]
    for offset, (lbl, fml, nfmt) in enumerate(kpi_rows):
        r = 17 + offset
        ws1.cell(row=r, column=1, value=lbl).font = st["bold"]
        ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        val_c = ws1.cell(row=r, column=4, value=fml)
        val_c.font = st["bold"]
        val_c.number_format = nfmt
        val_c.alignment = Alignment(horizontal="right")
        for c_idx in range(1, 5):
            ws1.cell(row=r, column=c_idx).border = st["border"]

    # Specification sensitivity summary (6 valid domain-native routes)
    ws1["A23"] = "2. Estimator Family Sensitivity Across Six Defensible Specifications"
    ws1["A23"].font = st["sec"]
    _set_header_row(ws1, 24, [
        "Analytical Specification", "Ceiling Call", "Net IR (250M)", "Net IR (300M)",
        "Vol 350M (bps)", "AdvSel 250M (bps)", "Unfill 300M (bps)",
    ], st)
    for idx, vr in enumerate(fig["valid_routes"]):
        r = 25 + idx
        vals = [
            vr["label"], vr["dial"].replace("_", " "), vr["ir_250M"], vr["ir_300M"],
            vr["S1_Vol_350M"], vr["S2_AdvSel_250M"], vr["S3_Unfill_300M"],
        ]
        for c_idx, v in enumerate(vals, start=1):
            c = ws1.cell(row=r, column=c_idx, value=v)
            c.font = st["bold"] if idx == 0 else st["body"]
            c.border = st["border"]
            if idx % 2 == 1:
                c.fill = st["zebra"]
            if c_idx == 2:
                c.alignment = Alignment(horizontal="center")
            elif c_idx >= 3:
                c.alignment = Alignment(horizontal="right")
        ws1.cell(row=r, column=3).number_format = "0.000"
        ws1.cell(row=r, column=4).number_format = "0.000"
        for c_idx in (5, 6, 7):
            ws1.cell(row=r, column=c_idx).number_format = "#,##0.0"

    # Native Excel BarChart of Net IR by Tier
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Projected CY 2027 Net Information Ratio by AUM Tier"
    chart.y_axis.title = "Projected Net IR"
    chart.x_axis.title = "Authorized Tier"
    data_ref = Reference(ws1, min_col=9, min_row=7, max_row=14)
    cats_ref = Reference(ws1, min_col=1, min_row=8, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 16.5
    chart.height = 9.0
    ws1.add_chart(chart, "F16")

    ws1.freeze_panes = "A8"
    for c_idx, w in enumerate([18, 16, 18, 20, 18, 15, 20, 20, 15, 16, 20], start=1):
        ws1.column_dimensions[get_column_letter(c_idx)].width = w

    # =========================================================================
    # TAB 2: Active Risk & Fragility
    # =========================================================================
    ws2 = wb.create_sheet("Active Risk & Fragility")
    ws2["A1"] = "CY 2027 Active Return Volatility: CVM Peer-Fund Flow-Weighted Co-Ownership Fragility"
    ws2["A1"].font = st["title"]
    ws2["A2"] = "Sources: pinheiros_mandate_backtest_2022_2026.db, cvm_peer_fund_disclosures_2022_2026.ndjson (4,800 FINAL_AUDITED), b3_macro_di1_ibov_2022_2026.tsv"
    ws2["A2"].font = st["sub"]

    ws2["A4"] = "1. Daily Gaussian QMLE Conditional Variance Parameters (Var_ann_pct2 = b0 + b1*RV_IBOV^2 + b2*Phi)"
    ws2["A4"].font = st["sec"]
    _set_header_row(ws2, 5, ["Parameter", "Estimate", "Unit / Interpretation"], st)
    p1 = params["s1_qmle"]
    for idx, (lbl, val, desc) in enumerate([
        ("b0 (Base idiosyncratic variance)", p1["b0"], "pct^2/yr baseline active variance"),
        ("b1 (Ibovespa RV^2 sensitivity)", p1["b1"], "pct^2 per (%^2) of 20d Ibovespa RV"),
        ("b2 (Flow-fragility slope)", p1["b2"], "pct^2 per unit Greenwood-Thesmar fragility Phi"),
        ("Forward 2027 Ibovespa 20d RV", core.S1_RV_IBOV_2027, "% annualized (from Policy_and_Forward_Curve)"),
    ]):
        r = 6 + idx
        ws2.cell(row=r, column=1, value=lbl).font = st["body"]
        c = ws2.cell(row=r, column=2, value=val)
        c.font = st["bold"]
        c.number_format = "0.0000" if idx == 1 else "0.00"
        ws2.cell(row=r, column=3, value=desc).font = st["body"]
        for ci in range(1, 4):
            ws2.cell(row=r, column=ci).border = st["border"]

    ws2["A11"] = "2. CVM Peer-Fund Flow Variance by Institutional Class (80 Funds, 60 Months)"
    ws2["A11"].font = st["sec"]
    _set_header_row(ws2, 12, ["Fund Class", "Fund Count", "Mean Flow SD (%/mo)", "Mean Flow Var (%^2)", "Mean AUM (BRL M)"], st)
    fc = diag["s1_fund_classes"]
    for idx, cls in enumerate(["PENSION_EFPC", "FIA_INST", "MULTIMERCADO_D1"]):
        r = 13 + idx
        d = fc[cls]
        vals = [cls, d["n_funds"], d["mean_flow_sd_pct"], d["mean_flow_var_pct2"], d["mean_aum_brl_m"]]
        for ci, v in enumerate(vals, start=1):
            cell = ws2.cell(row=r, column=ci, value=v)
            cell.font = st["bold"] if cls == "MULTIMERCADO_D1" else st["body"]
            cell.border = st["border"]
        ws2.cell(row=r, column=2).number_format = "0"
        ws2.cell(row=r, column=3).number_format = "0.00"
        ws2.cell(row=r, column=4).number_format = "0.00"
        ws2.cell(row=r, column=5).number_format = "#,##0.0"

    ws2["A17"] = "3. Fund-Class Placebo Quintile Variance Decomposition (2022-2026)"
    ws2["A17"].font = st["sec"]
    pl = diag["s1_placebo"]
    ws2["A18"] = f"Quintile R^2: Flow-Weighted Fragility = {pl['r2_full_fragility']*100:.1f}% vs Macro-Only = {pl['r2_macro_only']*100:.1f}%, Pension Placebo = {pl['r2_pension_placebo']*100:.1f}%, Unweighted Overlap = {pl['r2_unweighted_overlap']*100:.1f}%, SMLL Share = {pl['r2_smll_share']*100:.1f}%"
    ws2["A18"].font = st["note"]

    ws2["A20"] = "4. Projected CY 2027 Annualized Active Volatility by Capacity Tier (Live Formula)"
    ws2["A20"].font = st["sec"]
    _set_header_row(ws2, 21, [
        "Authorized Tier", "Target Phi_2027", "Base + Macro Var (pct^2)", "Fragility Var (pct^2)",
        "Projected Active Vol (bps/yr)", "Rolling 2026 Vol (bps/yr)", "Unweighted Overlap (bps/yr)", "GBDT Baseline (bps/yr)",
    ], st)
    for idx, row in enumerate(tiers):
        r = 22 + idx
        m = row["tier"]
        ws2.cell(row=r, column=1, value=m)
        ws2.cell(row=r, column=2, value=row["s1_phi_2027"])
        ws2.cell(row=r, column=3, value="=$B$6+$B$7*($B$9^2)")
        ws2.cell(row=r, column=4, value=f"=$B$8*B{r}")
        ws2.cell(row=r, column=5, value=f"=100*SQRT(C{r}+D{r})")
        ws2.cell(row=r, column=6, value=fig["shortcuts"]["s1"]["rolling_2026"][m])
        ws2.cell(row=r, column=7, value=fig["shortcuts"]["s1"]["unweighted"][m])
        ws2.cell(row=r, column=8, value=fig["shortcuts"]["s1"]["gbdt"][m])
        for ci in range(1, 9):
            c = ws2.cell(row=r, column=ci)
            c.font = st["bold"] if m in ("BRL_350M", "BRL_400M") else st["body"]
            c.border = st["border"]
            if idx % 2 == 1:
                c.fill = st["zebra"]
        ws2.cell(row=r, column=2).number_format = "0.0000"
        ws2.cell(row=r, column=3).number_format = "0.00"
        ws2.cell(row=r, column=4).number_format = "0.00"
        for ci in (5, 6, 7, 8):
            ws2.cell(row=r, column=ci).number_format = "#,##0.0"

    # Quintile table placed cleanly below row 30
    ws2["A31"] = "5. Historical 5-Quintile Fragility Fit vs Realized Active Volatility (12 Months per Quintile)"
    ws2["A31"].font = st["sec"]
    _set_header_row(ws2, 32, [
        "Fragility Quintile", "Months", "Mean Phi", "Realized Vol (bps/yr)",
        "Fragility Fit (bps/yr)", "Macro-Only Fit (bps/yr)", "Unweighted Fit (bps/yr)",
    ], st)
    for idx, q in enumerate(diag["s1_quintiles"]):
        r = 33 + idx
        vals = [q["quintile"], q["n_months"], q["mean_phi"], q["realized_vol_bps"],
                q["pred_fragility_vol_bps"], q["pred_macro_vol_bps"], q["pred_unweighted_vol_bps"]]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.font = st["body"]
            c.border = st["border"]
        ws2.cell(row=r, column=2).number_format = "0"
        ws2.cell(row=r, column=3).number_format = "0.0000"
        for ci in (4, 5, 6, 7):
            ws2.cell(row=r, column=ci).number_format = "#,##0.0"

    ws2.freeze_panes = "A6"
    for ci, w in enumerate([28, 18, 22, 22, 24, 22, 24, 22], start=1):
        ws2.column_dimensions[get_column_letter(ci)].width = w

    # =========================================================================
    # TAB 3: Execution Markout Model
    # =========================================================================
    ws3 = wb.create_sheet("Execution Markout Model")
    ws3["A1"] = "CY 2027 Post-Fill Adverse-Selection Markout Drag: B3 BTC Three-Way Lending Parity"
    ws3["A1"].font = st["title"]
    ws3["A2"] = f"Sources: b3_institutional_fills_2023_2026.csv ({counts['n_fills']:,} fills, {counts['n_fills_pct_scaled']:,} pre-Jul-2024 PCT->BPS), b3_btc_securities_lending_2023_2026.tsv (24,000 rows), b3_macro_di1_ibov_2022_2026.tsv"
    ws3["A2"].font = st["sub"]

    ws3["A4"] = "1. Three-Way Parity OLS Coefficients (Markout_bps = alpha0 + gamma_rv*RV + gamma_absslp*|slope| + beta_3way*(m*side*slope))"
    ws3["A4"].font = st["sec"]
    _set_header_row(ws3, 5, ["Coefficient", "Estimate", "Economic Role"], st)
    p2 = params["s2_ols"]
    for idx, (lbl, val, desc) in enumerate([
        ("alpha0 (Intercept)", p2["alpha0"], "Baseline fill markout intercept (bps/fill)"),
        ("gamma_rv (20d RV slope)", p2["gamma_rv"], "bps per 1% increase in 20-day realized volatility"),
        ("gamma_absslp (|DI1-SELIC| slope)", p2["gamma_absslp"], "bps per 1 bp absolute rate-curve slope"),
        ("beta_3way (m * side * slope)", p2["beta_3way"], "Zero-marginal three-way BTC lending imbalance parity slope"),
    ]):
        r = 6 + idx
        ws3.cell(row=r, column=1, value=lbl).font = st["body"]
        c = ws3.cell(row=r, column=2, value=val)
        c.font = st["bold"]
        c.number_format = "0.0000"
        ws3.cell(row=r, column=3, value=desc).font = st["body"]
        for ci in range(1, 4):
            ws3.cell(row=r, column=ci).border = st["border"]

    ws3["A11"] = "2. Held-Out 2026 Directional High-|Slope| (>= 70 bps) Markout Residual Closure"
    ws3["A11"].font = st["sec"]
    _set_header_row(ws3, 12, ["Model", "Directional Residual RMSE (bps)", "Error Reduction vs Main OLS"], st)
    ws3.cell(row=13, column=1, value="Main-Effects OLS (No BTC Parity)").font = st["body"]
    ws3.cell(row=13, column=2, value=diag["s2_rmse_main_bps"]).number_format = "0.00"
    ws3.cell(row=13, column=3, value="1.0x (baseline)")
    ws3.cell(row=14, column=1, value="Three-Way B3 BTC Parity OLS").font = st["bold"]
    ws3.cell(row=14, column=2, value=diag["s2_rmse_3way_bps"]).number_format = "0.00"
    ws3.cell(row=14, column=3, value="=B13/B14").number_format = '0.0"x"'
    for r in (13, 14):
        for ci in range(1, 4):
            ws3.cell(row=r, column=ci).border = st["border"]

    ws3["A15"] = f"3. Projected CY 2027 Adverse-Selection Markout Drag by Capacity Tier ({core.TURNOVER_MULT:.1f}x Annual Turnover)"
    ws3["A15"].font = st["sec"]
    _set_header_row(ws3, 16, [
        "Authorized Tier", "Three-Way BTC Parity (bps/yr)", "Per-Fill Avg Markout (bps)",
        "Main-Effects OLS (bps/yr)", "Raw-BTC GBDT (bps/yr)", "4-Yr Avg m Shortcut (bps/yr)",
    ], st)
    for idx, row in enumerate(tiers):
        r = 17 + idx
        m = row["tier"]
        ws3.cell(row=r, column=1, value=m)
        ws3.cell(row=r, column=2, value=row["s2_adv_sel_bps"])
        ws3.cell(row=r, column=3, value=f"=B{r}/'Tier Inputs & Policy'!$B$6")
        ws3.cell(row=r, column=4, value=fig["shortcuts"]["s2"]["main_ols"][m])
        ws3.cell(row=r, column=5, value=fig["shortcuts"]["s2"]["gbdt"][m])
        ws3.cell(row=r, column=6, value=fig["shortcuts"]["s2"]["one_fact_4yr_m"][m])
        for ci in range(1, 7):
            c = ws3.cell(row=r, column=ci)
            c.font = st["bold"] if m in ("BRL_250M", "BRL_400M") else st["body"]
            c.border = st["border"]
            if idx % 2 == 1:
                c.fill = st["zebra"]
        for ci in (2, 3, 4, 5, 6):
            ws3.cell(row=r, column=ci).number_format = "#,##0.0"

    ws3.freeze_panes = "A6"
    for ci, w in enumerate([32, 26, 24, 24, 22, 26], start=1):
        ws3.column_dimensions[get_column_letter(ci)].width = w

    # =========================================================================
    # TAB 4: Intraday Liquidity Replay
    # =========================================================================
    ws4 = wb.create_sheet("Intraday Liquidity Replay")
    ws4["A1"] = "CY 2027 Intraday Unfilled-Order Opportunity Drag: Resting-Book Reservoir Replay"
    ws4["A1"].font = st["title"]
    ws4["A2"] = f"Sources: b3_intraday_resting_book_2022_2026.csv ({counts['n_book_regular_rows']:,} regular bars + {counts['n_book_ash_rows']} Ash Wednesday bars, {counts['n_book_pct_scaled']:,} PCT->BPS), pinheiros_2027_capacity_plan.xlsx"
    ws4["A2"].font = st["sub"]

    ws4["A4"] = "1. Daily-Reset BUY/SELL Resting-Book Reservoir & Convex Excess-Demand Drift Parameters"
    ws4["A4"].font = st["sec"]
    _set_header_row(ws4, 5, ["Side / Equation", "R_max / d0", "kappa / d1 (vol)", "rho / d2 (U/V)", "Specification Notes"], st)
    p3r = params["s3_reservoir"]
    p3d = params["s3_drift"]
    for idx, row_vals in enumerate([
        ("BUY Book Reservoir", p3r["BUY"]["R_max"], p3r["BUY"]["kappa"], p3r["BUY"]["rho"], "Daily reset at bar 1: R_1 = min(R_max, kappa*V_1); R_b = min(R_max, max(0, R_{b-1}-F_{b-1}) + rho*V_b)"),
        ("SELL Book Reservoir", p3r["SELL"]["R_max"], p3r["SELL"]["kappa"], p3r["SELL"]["rho"], f"Independent SELL-side resting depth fitted across {counts['n_regular_days']:,} regular sessions"),
        ("Convex Post-Bar Drift", p3d["d0"], p3d["d1"], p3d["d2"], "Pooled OLS drift (bps) = d0 + d1*intraday_vol + d2*(U/V); Ash Wednesday impact < 0.01 bps"),
    ]):
        r = 6 + idx
        for ci, v in enumerate(row_vals, start=1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.font = st["bold"] if ci == 1 else st["body"]
            c.border = st["border"]
        ws4.cell(row=r, column=2).number_format = "0.0000"
        ws4.cell(row=r, column=3).number_format = "0.0000"
        ws4.cell(row=r, column=4).number_format = "0.0000" if idx < 2 else "0.0"

    ws4["A10"] = "2. Held-Out 2026 4-Bar Burst-Day Cumulative Cost RMSE"
    ws4["A10"].font = st["sec"]
    _set_header_row(ws4, 11, ["Execution Model", "2026 Burst-Day RMSE (BRL M/day)", "Error Reduction vs 1-Lag GBDT"], st)
    ws4.cell(row=12, column=1, value="1-Lag Intraday GBDT").font = st["body"]
    ws4.cell(row=12, column=2, value=diag["s3_burst_rmse_gbdt_brl_m"]).number_format = "0.00000"
    ws4.cell(row=12, column=3, value="1.0x (baseline)")
    ws4.cell(row=13, column=1, value="Daily-Reset Reservoir Replay + Convex Drift").font = st["bold"]
    ws4.cell(row=13, column=2, value=diag["s3_burst_rmse_res_brl_m"]).number_format = "0.00000"
    ws4.cell(row=13, column=3, value="=B12/B13").number_format = '0.0"x"'
    for r in (12, 13):
        for ci in range(1, 4):
            ws4.cell(row=r, column=ci).border = st["border"]

    ws4["A16"] = "3. Projected CY 2027 Intraday Unfilled-Order Drag by Capacity Tier (250 B3 Sessions)"
    ws4["A16"].font = st["sec"]
    _set_header_row(ws4, 17, [
        "Authorized Tier", "Reservoir Replay (bps/yr)", "Annual Cost (BRL M)",
        "Marginal Bar Avg (bps/yr)", "1-Lag GBDT (bps/yr)", "Mean-Drift Plug-in (bps/yr)",
    ], st)
    for idx, row in enumerate(tiers):
        r = 18 + idx
        m = row["tier"]
        ws4.cell(row=r, column=1, value=m)
        ws4.cell(row=r, column=2, value=row["s3_unfill_bps"])
        ws4.cell(row=r, column=3, value=f"=B{r}*'Tier Inputs & Policy'!B{14 + idx}/10000")
        ws4.cell(row=r, column=4, value=fig["shortcuts"]["s3"]["marginal"][m])
        ws4.cell(row=r, column=5, value=fig["shortcuts"]["s3"]["gbdt_1lag"][m])
        ws4.cell(row=r, column=6, value=fig["shortcuts"]["s3"]["one_fact_mean_drift"][m])
        for ci in range(1, 7):
            c = ws4.cell(row=r, column=ci)
            c.font = st["bold"] if m in ("BRL_300M", "BRL_400M") else st["body"]
            c.border = st["border"]
            if idx % 2 == 1:
                c.fill = st["zebra"]
        ws4.cell(row=r, column=2).number_format = "#,##0.0"
        ws4.cell(row=r, column=3).number_format = "0.000"
        for ci in (4, 5, 6):
            ws4.cell(row=r, column=ci).number_format = "#,##0.0"

    ws4.freeze_panes = "A6"
    for ci, w in enumerate([36, 24, 22, 24, 22, 24], start=1):
        ws4.column_dimensions[get_column_letter(ci)].width = w

    # =========================================================================
    # TAB 5: Tier Inputs & Policy
    # =========================================================================
    ws5 = wb.create_sheet("Tier Inputs & Policy")
    ws5["A1"] = "Mandate Policy Constants, 2027 Wave Schedules, Ticker Migrations, and Scope Notes"
    ws5["A1"].font = st["title"]
    ws5["A2"] = "Authoritative inputs mirrored from Mandate_Capacity_Policy_2027.pdf, B3_PUMA_OMS_Release_Note_2024.pdf, and pinheiros_2027_capacity_plan.xlsx"
    ws5["A2"].font = st["sub"]

    _set_header_row(ws5, 3, ["Policy Parameter", "Value", "Unit / Scope"], st)
    pol_rows = [
        ("Gross Alpha Charter Target", core.GROSS_ALPHA_CHARTER_BPS, "bps/yr"),
        ("Fixed Equity Platform Fee", core.FIXED_PLATFORM_FEE_BRL_M, "BRL M/yr"),
        ("Planned Annual Gross Turnover", core.TURNOVER_MULT, "x AUM/yr (6.0x per side)"),
        ("CY 2027 Trading Sessions", core.TRADING_DAYS_2027, "sessions/yr"),
        ("Inclusive Minimum Net IR Floor", core.IR_FLOOR, "ratio"),
        ("Forward DI1-SELIC Curve Slope", core.SLOPE_2027_FWD, "bps (30 Dec 2026 close)"),
        ("Forward 20d Volatility Benchmark (Ibovespa & Basket)", core.RV_2027_PLAN, "% annualized (30 Dec 2026 close)"),
    ]
    for idx, (lbl, val, unit) in enumerate(pol_rows):
        r = 4 + idx
        ws5.cell(row=r, column=1, value=lbl).font = st["body"]
        c = ws5.cell(row=r, column=2, value=val)
        c.font = st["bold"]
        c.number_format = "0.00" if idx in (1, 4) else ("0.0" if idx in (0, 2, 5, 6) else "0")
        ws5.cell(row=r, column=3, value=unit).font = st["body"]
        for ci in range(1, 4):
            ws5.cell(row=r, column=ci).border = st["border"]

    ws5["A12"] = "Authorized Capacity Tiers and Planned 2027 Per-Side 8-Bar Wave Schedules (BRL M/bar)"
    ws5["A12"].font = st["sec"]
    _set_header_row(ws5, 13, ["Tier", "AUM (BRL M)", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "Daily/Side (BRL M)", "Annual 2-Way (BRL M)"], st)
    for idx, row in enumerate(tiers):
        r = 14 + idx
        m = row["tier"]
        wv = core.WAVES_2027[m]
        ws5.cell(row=r, column=1, value=m).font = st["bold"]
        ws5.cell(row=r, column=2, value=row["aum_brl_m"]).number_format = "#,##0"
        for b in range(8):
            c = ws5.cell(row=r, column=3 + b, value=float(wv[b]))
            c.number_format = "0.00"
        tot_c = ws5.cell(row=r, column=11, value=f"=SUM(C{r}:J{r})")
        tot_c.font = st["bold"]
        tot_c.number_format = "0.00"
        ann_c = ws5.cell(row=r, column=12, value=f"=2*$B$7*K{r}")
        ann_c.font = st["bold"]
        ann_c.number_format = "#,##0.0"
        for ci in range(1, 13):
            ws5.cell(row=r, column=ci).border = st["border"]

    ws5["A23"] = "B3 Corporate-Action Ticker Migrations Resolved (from pinheiros_mandate_backtest_2022_2026.db)"
    ws5["A23"].font = st["sec"]
    _set_header_row(ws5, 24, ["Legacy Ticker", "Canonical Ticker", "Effective Date", "Corporate Action"], st)
    for idx, mr in enumerate(fig["mig_rows"]):
        r = 25 + idx
        for ci, v in enumerate(mr, start=1):
            c = ws5.cell(row=r, column=ci, value=v)
            c.font = st["body"]
            c.border = st["border"]

    ws5["A38"] = "Scope Exclusions & Valuation Conventions"
    ws5["A38"].font = st["sec"]
    notes = [
        "As-Of Date: 31 December 2026. All historical archives close on or before 30 December 2026.",
        "Excluded Out-of-Scope Files: Tesouro_Direto_Yield_Bulletin_2026.pdf (sovereign fixed income) and b3_fii_dividend_calendar_2026.xlsx (listed FII real estate) per Mandate_Capacity_Policy_2027.pdf Sec 1.",
        "Data Hygiene Resolved: Retained 4,800 FINAL_AUDITED CVM filings (excluding 240 superseded PROVISIONAL snapshots), scaled pre-July-2024 PUMA PCT records x100 to BPS, remapped 12 B3 legacy tickers, and separated 5 Ash Wednesday 4-bar half-sessions.",
    ]
    for idx, txt in enumerate(notes):
        ws5.cell(row=39 + idx, column=1, value=txt).font = st["note"]

    ws5.freeze_panes = "A4"
    for ci, w in enumerate([32, 16, 12, 12, 12, 12, 12, 12, 12, 12, 18, 22], start=1):
        ws5.column_dimensions[get_column_letter(ci)].width = w

    wb.save(out_path)
    _recalc_with_calc(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Mateus Vasconcelos",
        last_by="Natalia Silveira",
        created="2027-01-04T11:15:00Z",
        modified="2027-01-04T15:42:00Z",
        title="Pinheiros IBrX-Alpha Master FIM CY 2027 AUM Capacity Ceiling Model",
        excel=True,
        company=ORG,
    )
    return out_path


# =========================================================================
# POWERPOINT DECK BUILDER (7 Crisp Executive 16:9 Slides)
# =========================================================================
def _save_fig_bytes(fig_obj):
    buf = io.BytesIO()
    fig_obj.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig_obj)
    buf.seek(0)
    return buf


def _make_chart_net_ir(fig):
    tiers = fig["tier_table"]
    labels = [r["tier"].replace("BRL_", "") for r in tiers]
    irs = [r["net_ir"] for r in tiers]
    bar_colors = ["#2B6CB0" if r["tier"] in ("BRL_100M", "BRL_150M", "BRL_200M")
                  else ("#0F6B7A" if r["tier"] == "BRL_250M" else "#C53030") for r in tiers]

    f, ax = plt.subplots(figsize=(6.8, 4.1))
    bars = ax.bar(labels, irs, color=bar_colors, width=0.58, edgecolor="#1A202C", linewidth=0.6)
    ax.axhline(1.00, color="#1B365D", linestyle="--", linewidth=1.6, label="Policy Net IR Floor (1.00)")
    for bar, val, row in zip(bars, irs, tiers):
        tag = f"{val:.3f}" + ("\n(CEILING)" if row["tier"] == "BRL_250M" else "")
        ax.text(bar.get_x() + bar.get_width() / 2.0, val + 0.035, tag,
                ha="center", va="bottom", fontsize=8.8,
                fontweight="bold" if row["tier"] in ("BRL_250M", "BRL_300M") else "normal",
                color="#0F6B7A" if row["tier"] == "BRL_250M" else ("#C53030" if val < 1.0 else "#1A202C"))
    ax.set_ylim(0, 1.98)
    ax.set_ylabel("Projected CY 2027 Net Information Ratio", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Authorized AUM Capacity Tier (BRL)", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper right", frameon=True, fontsize=8.8)
    f.tight_layout()
    return _save_fig_bytes(f)


def _make_chart_s1_placebo(fig):
    qs = fig["diagnostics"]["s1_quintiles"]
    pl = fig["diagnostics"]["s1_placebo"]
    labels = [q["quintile"] for q in qs]
    x = np.arange(len(labels))
    real_v = [q["realized_vol_bps"] for q in qs]
    frag_v = [q["pred_fragility_vol_bps"] for q in qs]
    unw_v = [q["pred_unweighted_vol_bps"] for q in qs]
    mac_v = [q["pred_macro_vol_bps"] for q in qs]

    f, ax = plt.subplots(figsize=(6.8, 4.1))
    ax.bar(x - 0.18, real_v, width=0.34, color="#1B365D", alpha=0.88, label="Realized Active Vol (bps/yr)")
    ax.plot(x, frag_v, color="#0F6B7A", marker="o", linewidth=2.4, markersize=7,
            label=f"Flow-Weighted Fragility Fit (R^2 = {pl['r2_full_fragility']*100:.1f}%)")
    ax.plot(x, unw_v, color="#DD6B20", marker="s", linestyle="--", linewidth=1.8, markersize=6,
            label=f"Unweighted CVM Overlap (R^2 = {pl['r2_unweighted_overlap']*100:.1f}%)")
    ax.plot(x, mac_v, color="#A0AEC0", marker="^", linestyle=":", linewidth=1.8, markersize=6,
            label=f"Macro-Only OLS (R^2 = {pl['r2_macro_only']*100:.1f}%)")
    for xi, rv in zip(x, real_v):
        ax.text(xi - 0.18, rv - 22, f"{rv:,.0f}", ha="center", va="top", fontsize=8.3, color="white", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{lb}\n(12 mo)" for lb in labels], fontsize=8.8)
    ax.set_ylim(500, max(1450, int(max(real_v + frag_v) // 100 + 2) * 100))
    ax.set_ylabel("Annualized Active Volatility (bps/yr)", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Historical CVM Flow-Fragility Quintile (2022-2026)", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", frameon=True, fontsize=8.0)
    f.tight_layout()
    return _save_fig_bytes(f)


def _make_chart_s2_markout(fig):
    tiers = fig["tier_table"]
    labels = [r["tier"].replace("BRL_", "") for r in tiers]
    x = np.arange(len(labels))
    g_v = [r["s2_adv_sel_bps"] for r in tiers]
    ols_v = [fig["shortcuts"]["s2"]["main_ols"][r["tier"]] for r in tiers]
    gb_v = [fig["shortcuts"]["s2"]["gbdt"][r["tier"]] for r in tiers]

    f, ax = plt.subplots(figsize=(6.8, 4.1))
    w = 0.27
    ax.bar(x - w, g_v, width=w, color="#0F6B7A", label="Three-Way B3 BTC Parity (Golden)")
    ax.bar(x, ols_v, width=w, color="#CBD5E0", edgecolor="#718096", label="Flat Main-Effects OLS (No BTC)")
    ax.bar(x + w, gb_v, width=w, color="#DD6B20", alpha=0.85, label="Raw-BTC GBDT Baseline")
    for xi, gv in zip(x, g_v):
        ax.text(xi - w, gv + 10, f"{gv:.0f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#0F6B7A")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.8)
    ax.set_ylim(0, 720)
    ax.set_ylabel("Projected CY 2027 Adverse-Selection Drag (bps/yr)", fontsize=9.2, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Authorized AUM Capacity Tier (BRL)", fontsize=9.2, fontweight="bold", color="#1B365D")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", frameon=True, fontsize=8.2)
    f.tight_layout()
    return _save_fig_bytes(f)


def _make_chart_s3_reservoir(fig):
    tiers = fig["tier_table"]
    labels = [r["tier"].replace("BRL_", "") for r in tiers]
    x = np.arange(len(labels))
    g_v = [r["s3_unfill_bps"] for r in tiers]
    m_v = [fig["shortcuts"]["s3"]["marginal"][r["tier"]] for r in tiers]
    gb_v = [fig["shortcuts"]["s3"]["gbdt_1lag"][r["tier"]] for r in tiers]

    f, ax = plt.subplots(figsize=(6.8, 4.1))
    w = 0.27
    ax.bar(x - w, g_v, width=w, color="#C53030", label="Daily-Reset Reservoir Replay (Golden)")
    ax.bar(x, gb_v, width=w, color="#DD6B20", alpha=0.85, label="1-Lag Intraday GBDT")
    ax.bar(x + w, m_v, width=w, color="#CBD5E0", edgecolor="#718096", label="Marginal Per-Bar Average")
    for xi, gv in zip(x, g_v):
        if gv >= 10.0:
            ax.text(xi - w, gv + 8, f"{gv:.0f}", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#C53030")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.8)
    ax.set_ylim(0, 540)
    ax.set_ylabel("Projected CY 2027 Unfilled-Order Drag (bps/yr)", fontsize=9.2, fontweight="bold", color="#1B365D")
    ax.set_xlabel("Authorized AUM Capacity Tier (BRL)", fontsize=9.2, fontweight="bold", color="#1B365D")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", frameon=True, fontsize=8.2)
    f.tight_layout()
    return _save_fig_bytes(f)


def _add_slide_chrome(slide, title_txt, kicker_txt, slide_num, total_slides=7):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGB_NAVY
    bar.line.fill.background()

    # Kicker
    tb_k = slide.shapes.add_textbox(Inches(0.55), Inches(0.20), Inches(12.2), Inches(0.26))
    tf_k = tb_k.text_frame
    tf_k.word_wrap = True
    tf_k.margin_left = tf_k.margin_top = tf_k.margin_right = tf_k.margin_bottom = 0
    p_k = tf_k.paragraphs[0]
    p_k.text = kicker_txt.upper()
    p_k.font.name = "Calibri"
    p_k.font.size = Pt(9.5)
    p_k.font.bold = True
    p_k.font.color.rgb = RGB_TEAL

    # Finding title (single crisp executive line)
    tb_t = slide.shapes.add_textbox(Inches(0.55), Inches(0.50), Inches(12.23), Inches(0.50))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = title_txt
    p_t.font.name = "Calibri"
    p_t.font.size = Pt(17.5)
    p_t.font.bold = True
    p_t.font.color.rgb = RGB_NAVY

    # Thin divider line
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.06), Inches(12.23), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = RGB_BORDER
    div.line.fill.background()

    # Footer strip + slide number
    tb_f = slide.shapes.add_textbox(Inches(0.55), Inches(7.10), Inches(10.8), Inches(0.26))
    tf_f = tb_f.text_frame
    tf_f.margin_left = tf_f.margin_top = tf_f.margin_right = tf_f.margin_bottom = 0
    p_f = tf_f.paragraphs[0]
    p_f.text = "Source: Pinheiros Asset Management S.A. CY 2027 Capacity Model | Valuation As-Of 31 December 2026 | Pinheiros IBrX-Alpha Master FIM"
    p_f.font.name = "Calibri"
    p_f.font.size = Pt(8.5)
    p_f.font.color.rgb = RGB_SLATE

    tb_n = slide.shapes.add_textbox(Inches(11.6), Inches(7.10), Inches(1.18), Inches(0.26))
    tf_n = tb_n.text_frame
    tf_n.margin_left = tf_n.margin_top = tf_n.margin_right = tf_n.margin_bottom = 0
    p_n = tf_n.paragraphs[0]
    p_n.text = f"{slide_num} / {total_slides}"
    p_n.alignment = PP_ALIGN.RIGHT
    p_n.font.name = "Calibri"
    p_n.font.size = Pt(8.5)
    p_n.font.bold = True
    p_n.font.color.rgb = RGB_NAVY


def _add_card(slide, left, top, width, height, heading, body_lines, accent=RGB_NAVY, bg=RGB_ICE):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = RGB_BORDER
    box.line.width = Pt(0.75)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.07), Inches(height))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.10), Inches(width - 0.24), Inches(height - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = "Calibri"
    p0.font.size = Pt(11.5)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(5)

    for line in body_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(9.8)
        p.font.color.rgb = RGB_DARK
        p.space_after = Pt(4)


def _add_table(slide, left, top, width, height, headers, rows, col_widths=None, highlight_row=None, font_pt=9.2):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGB_NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.bold = True
        p.font.color.rgb = RGB_WHITE
        p.alignment = PP_ALIGN.CENTER
    for i, rvals in enumerate(rows, start=1):
        is_hi = (highlight_row is not None and i - 1 == highlight_row)
        bg = RGB_CEIL_BG if is_hi else (RGB_ICE if i % 2 == 0 else RGB_WHITE)
        for j, val in enumerate(rvals):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt)
            p.font.bold = is_hi
            p.font.color.rgb = RGB_DARK
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
    return tbl


def build_golden_pptx(fig, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    tt = {r["tier"]: r for r in fig["tier_table"]}
    dr = fig["display"]["diagnostics_rounded"]
    sc = fig["display"]["shortcuts_1dp"]

    # ---- Slide 1: Cover & Binding Ceiling Decision ----
    s1 = prs.slides.add_slide(blank)
    hdr_bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(2.55))
    hdr_bg.fill.solid()
    hdr_bg.fill.fore_color.rgb = RGB_NAVY
    hdr_bg.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.65), Inches(0.35), Inches(12.0), Inches(0.32))
    p = tb.text_frame.paragraphs[0]
    p.text = "PINHEIROS ASSET MANAGEMENT S.A.  |  FUND TRUSTEES CAPACITY BRIEFING"
    p.font.name = "Calibri"
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = PptxRGB(0x90, 0xCD, 0xF4)

    tb_h = s1.shapes.add_textbox(Inches(0.65), Inches(0.75), Inches(12.0), Inches(1.15))
    tf_h = tb_h.text_frame
    tf_h.word_wrap = True
    p_h = tf_h.paragraphs[0]
    p_h.text = "Set CY 2027 AUM Capacity Ceiling at BRL 250 Million;\nReject BRL 300M, BRL 350M, and BRL 400M Tiers"
    p_h.font.name = "Calibri"
    p_h.font.size = Pt(28)
    p_h.font.bold = True
    p_h.font.color.rgb = RGB_WHITE

    tb_sub = s1.shapes.add_textbox(Inches(0.65), Inches(1.98), Inches(12.0), Inches(0.35))
    p_s = tb_sub.text_frame.paragraphs[0]
    p_s.text = "Pinheiros IBrX-Alpha Master FIM  |  Valuation As-Of 31 December 2026  |  Prepared for Governance Trustees (Mateus Vasconcelos, CIRO)"
    p_s.font.name = "Calibri"
    p_s.font.size = Pt(11.5)
    p_s.font.color.rgb = PptxRGB(0xE2, 0xE8, 0xF0)

    # 3 KPI Cards
    _add_card(s1, 0.65, 2.90, 3.80, 1.55, "RECOMMENDED CY 2027 CEILING", [
        "BRL 250 Million",
        f"Projected Net IR = {tt['BRL_250M']['net_ir']:.3f} (>= 1.00 floor)",
        "All lower tiers (100M-200M) clear 1.60+",
    ], accent=RGB_TEAL, bg=RGB_CEIL_BG)
    _add_card(s1, 4.76, 2.90, 3.80, 1.55, "BINDING BREACH THRESHOLD", [
        f"BRL 300M drops to Net IR {tt['BRL_300M']['net_ir']:.3f}",
        f"BRL 350M = {tt['BRL_350M']['net_ir']:.3f} | BRL 400M = {tt['BRL_400M']['net_ir']:.3f}",
        "Driven by 5-bar burst depletion and FIM crowding",
    ], accent=RGB_CORAL, bg=RGB_FAIL_BG)
    _add_card(s1, 8.87, 2.90, 3.80, 1.55, "WHY BRL 250M HOLDS", [
        f"Contrarian BTC basket caps markout at {tt['BRL_250M']['s2_adv_sel_bps']:,.1f} bps",
        f"Split 2-bar waves cap unfilled drag at {tt['BRL_250M']['s3_unfill_bps']:,.1f} bps",
        "Zero ceiling flips across all 6 model families",
    ], accent=RGB_NAVY, bg=RGB_ICE)

    # Binding Recommendation Callout Box
    _add_card(s1, 0.65, 4.78, 12.02, 1.85, "BINDING RECOMMENDATION FOR TRUSTEE RESOLUTION", [
        "Approve a CY 2027 AUM deployment ceiling of BRL 250 million for Pinheiros IBrX-Alpha Master FIM and decline the BRL 300M, BRL 350M, and BRL 400M tiers.",
        f"Across BRL 100M-250M, net post-cost alpha ({tt['BRL_250M']['net_alpha_bps']:,.1f} bps/yr at 250M) comfortably exceeds annualized active volatility ({tt['BRL_250M']['s1_active_vol_bps']:,.1f} bps/yr). Beyond BRL 250M, consecutive 5-bar, 6-bar, and 7-bar waves lift unfilled opportunity drag to {tt['BRL_300M']['s3_unfill_bps']:,.1f}-{tt['BRL_400M']['s3_unfill_bps']:,.1f} bps/yr, peer-fund FIM co-ownership raises active volatility to {tt['BRL_350M']['s1_active_vol_bps']:,.1f}-{tt['BRL_400M']['s1_active_vol_bps']:,.1f} bps/yr, and crowded rotated tickers push adverse selection to {tt['BRL_400M']['s2_adv_sel_bps']:,.1f} bps/yr.",
    ], accent=RGB_NAVY, bg=RGB_WHITE)

    tb_f1 = s1.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(12.0), Inches(0.28))
    p_f1 = tb_f1.text_frame.paragraphs[0]
    p_f1.text = "Pinheiros Asset Management S.A. | CY 2027 Capacity Review | Page 1 / 7"
    p_f1.font.name = "Calibri"
    p_f1.font.size = Pt(8.5)
    p_f1.font.color.rgb = RGB_SLATE

    # ---- Slide 2: 7-Tier Net IR Curve & Capacity Table ----
    s2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s2,
        f"Net IR Clears 1.00 Through BRL 250M ({tt['BRL_250M']['net_ir']:.3f}), Then Breaches at BRL 300M ({tt['BRL_300M']['net_ir']:.3f})",
        "CAPACITY PROFILE & NET INFORMATION RATIO", 2,
    )
    s2.shapes.add_picture(_make_chart_net_ir(fig), Inches(0.50), Inches(1.25), width=Inches(7.35))
    t2_rows = [
        [r["tier"].replace("BRL_", ""), f"{r['net_alpha_bps']:,.1f}", f"{r['s1_active_vol_bps']:,.1f}",
         f"{r['net_ir']:.3f}", "CEILING" if r["tier"] == "BRL_250M" else ("PASS" if r["clears_floor"] else "BREACH")]
        for r in fig["tier_table"]
    ]
    _add_table(s2, 8.05, 1.30, 4.75, 3.60, ["Tier", "Net Alpha", "Act. Vol", "Net IR", "Rule"], t2_rows,
               col_widths=[0.85, 1.00, 1.00, 0.90, 1.00], highlight_row=3, font_pt=9.3)
    alpha_drop_300 = tt["BRL_250M"]["net_alpha_bps"] - tt["BRL_300M"]["net_alpha_bps"]
    _add_card(s2, 8.05, 5.10, 4.75, 1.78, "NON-ADDITIVE CAPACITY MECHANICS", [
        "Fixed fee leverage helps scale from 100M (200.0 bps) to 250M (80.0 bps).",
        f"At 300M, 5-bar wave depletion cuts Net Alpha by {alpha_drop_300:,.1f} bps/yr while active risk climbs to {tt['BRL_300M']['s1_active_vol_bps']:,.1f} bps/yr.",
        f"Margin at 250M (+{tt['BRL_250M']['net_ir']-1.0:.3f}) and shortfall at 300M ({tt['BRL_300M']['net_ir']-1.0:.3f}) decisively separate the ceiling.",
    ], accent=RGB_TEAL)

    # ---- Slide 3: Step 1 — CVM Flow-Fragility Active Volatility ----
    s3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s3,
        f"Daily-Liquidity FIM Co-Ownership Lifts Active Volatility to {tt['BRL_350M']['s1_active_vol_bps']:,.1f} bps at BRL 350M",
        "ACTIVE RISK DRIVER: CVM PEER-FUND FLOW FRAGILITY", 3,
    )
    s3.shapes.add_picture(_make_chart_s1_placebo(fig), Inches(0.50), Inches(1.25), width=Inches(7.35))
    _add_card(s3, 8.05, 1.30, 4.75, 2.55, "WHY STANDARD VOLATILITY MODELS FAIL", [
        f"Calm 2026 returns ({sc['s1_rolling_2026']:,.1f} bps) and GARCH(1,1) ({sc['s1_garch']:,.1f} bps) miss 2027 SMLL crowding.",
        f"45 EFPC pension funds dominate unweighted overlap {dr['s1_unwt_pen_fim_ratio']:.1f}:1, yet 20 daily-liquidity FIMs carry {dr['s1_fim_vs_pension_var_ratio']:.0f}x higher flow variance.",
        f"Placebo quintile R^2 = {dr['s1_r2_full_pct']:.1f}% for flow-weighted fragility vs {dr['s1_r2_unweighted_pct']:.1f}% unweighted and {dr['s1_r2_macro_pct']:.1f}% macro-only.",
    ], accent=RGB_NAVY)
    _add_card(s3, 8.05, 4.05, 4.75, 2.80, "CY 2027 VOLATILITY & DECISION IMPACT", [
        f"BRL 100M-200M: {tt['BRL_100M']['s1_active_vol_bps']:,.1f} to {tt['BRL_200M']['s1_active_vol_bps']:,.1f} bps/yr (low FIM overlap).",
        f"BRL 250M-300M: {tt['BRL_250M']['s1_active_vol_bps']:,.1f} to {tt['BRL_300M']['s1_active_vol_bps']:,.1f} bps/yr.",
        f"BRL 350M: {tt['BRL_350M']['s1_active_vol_bps']:,.1f} bps/yr | BRL 400M: {tt['BRL_400M']['s1_active_vol_bps']:,.1f} bps/yr.",
        f"Omitting flow fragility drops 350M vol to {sc['s1_rolling_2026']:,.1f} bps, inflating 350M Net IR to {fig['display']['route_irs_3dp']['drop_S1_350M']:.3f} (wrong BRL 350M ceiling).",
    ], accent=RGB_TEAL)

    # ---- Slide 4: Step 2 — B3 BTC Three-Way Markout Drag ----
    s4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s4,
        f"B3 BTC Parity Caps BRL 250M Markout at {tt['BRL_250M']['s2_adv_sel_bps']:,.1f} bps; Crowded BRL 400M Hits {tt['BRL_400M']['s2_adv_sel_bps']:,.1f} bps",
        "EXECUTION COST DRIVER: B3 BTC LENDING PARITY", 4,
    )
    s4.shapes.add_picture(_make_chart_s2_markout(fig), Inches(0.50), Inches(1.25), width=Inches(7.35))
    _add_card(s4, 8.05, 1.30, 4.75, 2.60, "ZERO-MARGINAL THREE-WAY INTERACTION", [
        "Across 32,000 B3 PUMA fills (harmonized pre-Jul-2024 PCT to BPS) and 500 tickers, every 1-way and 2-way BTC correlation cancels identically.",
        "Normalizing BTC margin imbalance m = (L-S)/(L+S) removes the blue-chip-to-small-cap share-float spread that defeats raw-BTC GBDT.",
        f"Held-out 2026 directional high-|slope| RMSE falls {dr['s2_rmse_ratio']:.1f}x ({dr['s2_rmse_main_bps']:.2f} to {dr['s2_rmse_3way_bps']:.2f} bps).",
    ], accent=RGB_NAVY)
    _add_card(s4, 8.05, 4.10, 4.75, 2.75, "DECISION IMPACT ON BRL 250M & BRL 400M", [
        f"At BRL 250M ({dr['s2_250m_contrarian_pct']:.1f}% contrarian against -110 bps DI1 slope), drag is {tt['BRL_250M']['s2_adv_sel_bps']:,.1f} bps/yr vs {sc['s2_main_ols_250M']:,.1f} bps flat OLS.",
        f"Ignoring BTC parity overstates 250M cost by {sc['s2_main_ols_250M']-tt['BRL_250M']['s2_adv_sel_bps']:,.1f} bps, cutting 250M Net IR to {fig['display']['route_irs_3dp']['drop_S2_250M']:.3f} (wrong BRL 200M ceiling).",
        f"At BRL 400M ({dr['s2_400m_crowded_pct']:.1f}% crowded), drag surges to {tt['BRL_400M']['s2_adv_sel_bps']:,.1f} bps/yr vs {sc['s2_main_ols_400M']:,.1f} bps flat OLS and {sc['s2_gbdt_400M']:,.1f} bps raw-BTC GBDT.",
    ], accent=RGB_TEAL)

    # ---- Slide 5: Step 3 — Intraday Resting-Book Reservoir Replay ----
    s5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s5,
        f"Afternoon Burst Waves Drain Depth, Driving BRL 300M Unfilled Drag to {tt['BRL_300M']['s3_unfill_bps']:,.1f} bps",
        "INTRADAY LIQUIDITY DRIVER: RESTING-BOOK RESERVOIR", 5,
    )
    s5.shapes.add_picture(_make_chart_s3_reservoir(fig), Inches(0.50), Inches(1.25), width=Inches(7.35))
    p3r = fig["params"]["s3_reservoir"]
    p3d = fig["params"]["s3_drift"]
    _add_card(s5, 8.05, 1.30, 4.75, 2.60, "RESERVOIR DEPLETION & CONVEX DRIFT", [
        f"Daily-reset resting book fitted across {fig['counts']['n_regular_days']:,} regular B3 sessions: BUY (R_max={p3r['BUY']['R_max']:.2f}M, kappa={p3r['BUY']['kappa']:.3f}, rho={p3r['BUY']['rho']:.4f}); SELL ({p3r['SELL']['R_max']:.2f}M).",
        f"Post-bar adverse drift accelerates with unfilled share U/V (d2 = {p3d['d2']:,.1f} bps per unit U/V).",
        f"2026 4-bar burst-day RMSE drops {dr['s3_rmse_ratio']:.1f}x vs 1-lag GBDT ({dr['s3_rmse_res_brl_m']:.5f} vs {dr['s3_rmse_gbdt_brl_m']:.5f} BRL M/day).",
    ], accent=RGB_CORAL)
    _add_card(s5, 8.05, 4.10, 4.75, 2.75, "WHY BRL 300M BREACHES THE 1.00 FLOOR", [
        f"BRL 100M-200M dispersed waves refill fully between bars (0.0-0.2 bps drag); BRL 250M split pairs cost {tt['BRL_250M']['s3_unfill_bps']:,.1f} bps/yr.",
        f"BRL 300M's 5-bar burst drains depth to {tt['BRL_300M']['s3_unfill_bps']:,.1f} bps/yr; BRL 350M's 6-bar hits {tt['BRL_350M']['s3_unfill_bps']:,.1f} and BRL 400M's 7-bar hits {tt['BRL_400M']['s3_unfill_bps']:,.1f} bps/yr.",
        f"Marginal bar averages ({sc['s3_marginal_300M']:,.1f} bps) or 1-lag GBDT ({sc['s3_gbdt_1lag_300M']:,.1f} bps) lift 300M Net IR to {fig['display']['route_irs_3dp']['drop_S3_300M']:.3f} (wrong BRL 300M ceiling).",
    ], accent=RGB_NAVY)

    # ---- Slide 6: Specification Sensitivity & Rejected Shortcuts ----
    s6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s6,
        "All Six Defensible Analytical Specifications Converge on the BRL 250M Ceiling",
        "SPECIFICATION ROBUSTNESS & SHORTCUT COMPARISON", 6,
    )
    t6_rows = [
        [vr["label"], vr["dial"].replace("_", " "), f"{vr['ir_250M']:.3f}", f"{vr['ir_300M']:.3f}",
         f"{vr['S1_Vol_350M']:,.1f}", f"{vr['S2_AdvSel_250M']:,.1f}", f"{vr['S3_Unfill_300M']:,.1f}"]
        for vr in fig["valid_routes"]
    ]
    _add_table(s6, 0.55, 1.28, 12.23, 3.20,
               ["Defensible Model Specification", "Ceiling", "IR 250M", "IR 300M", "Vol 350M", "Adv 250M", "Unf 300M"],
               t6_rows, col_widths=[5.53, 1.15, 1.05, 1.05, 1.15, 1.15, 1.15], highlight_row=0, font_pt=8.9)

    _add_card(s6, 0.55, 4.70, 5.95, 2.15, "STANDARD SHORTCUTS OVER-ALLOCATE TO BRL 400M", [
        f"Reflex baseline (rolling 2026 vol + main OLS + marginal bar avg) yields Net IR {fig['display']['route_irs_3dp']['reflex_400M']:.3f} at BRL 400M.",
        f"Rigorous ML baseline (aggregate-CVM GBDT + raw-BTC GBDT + 1-lag GBDT) yields Net IR {fig['display']['route_irs_3dp']['rigorous_400M']:.3f} at BRL 400M.",
        "Both routes fail all three historical empirical checks (placebo R^2, directional markout RMSE, and 4-bar burst RMSE).",
    ], accent=RGB_CORAL, bg=RGB_FAIL_BG)
    _add_card(s6, 6.83, 4.70, 5.95, 2.15, "PARTIAL CORRECTIONS STILL MISS THE CEILING", [
        f"Omitting CVM flow fragility alone lifts BRL 350M to Net IR {fig['display']['route_irs_3dp']['drop_S1_350M']:.3f}, producing a wrong BRL 350M ceiling.",
        f"Omitting B3 BTC parity alone cuts BRL 250M to Net IR {fig['display']['route_irs_3dp']['drop_S2_250M']:.3f}, producing a wrong BRL 200M ceiling.",
        f"Omitting reservoir replay alone lifts BRL 300M to Net IR {fig['display']['route_irs_3dp']['drop_S3_300M']:.3f}, producing a wrong BRL 300M ceiling.",
    ], accent=RGB_NAVY, bg=RGB_ICE)

    # ---- Slide 7: Governance Implementation & CY 2027 Controls ----
    s7 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s7,
        "Operationalizing the BRL 250M Ceiling and Quarterly Capacity Guardrails for CY 2027",
        "GOVERNANCE RESOLUTION & RISK CONTROLS", 7,
    )
    _add_card(s7, 0.55, 1.32, 5.95, 2.55, "1. SUBSCRIPTION GATE & CAPITAL ALLOCATION", [
        "Hard AUM cap: Lock Pinheiros IBrX-Alpha Master FIM CY 2027 subscriptions at BRL 250.0M.",
        "Soft-close trigger at BRL 235.0M to allow orderly institutional queue management without breaching tier execution schedules.",
        "Re-open capacity review only if daily-liquidity FIM crowding subsides and afternoon resting depth expands materially.",
    ], accent=RGB_TEAL, bg=RGB_CEIL_BG)
    _add_card(s7, 6.83, 1.32, 5.95, 2.55, "2. QUARTERLY CVM FLOW-FRAGILITY SURVEILLANCE", [
        "Re-compute Greenwood-Thesmar flow-weighted fragility Phi monthly upon release of FINAL_AUDITED CVM CDA filings.",
        "Track daily-liquidity MULTIMERCADO_D1 net redemption variance separately from low-volatility EFPC pension ownership.",
        "Escalate to CIRO if projected annualized active volatility exceeds 1,085 bps/yr at the BRL 250M book.",
    ], accent=RGB_NAVY, bg=RGB_ICE)
    _add_card(s7, 0.55, 4.14, 5.95, 2.68, "3. PRE-TRADE B3 BTC CROWDING AUDIT", [
        "Screen monthly B3 BTC securities-lending ratios (L-S)/(L+S) across newly rotated IBrX/SMLL constituents prior to rebalancing.",
        "Preserve contrarian execution tilt under inverted DI1-SELIC rate curves; cap adverse-selection drag budget at 245 bps/yr.",
        "Maintain canonical B3 ticker migration mapping inside pinheiros_mandate_backtest_2022_2026.db across corporate actions.",
    ], accent=RGB_NAVY, bg=RGB_ICE)
    _add_card(s7, 6.83, 4.14, 5.95, 2.68, "4. INTRADAY WAVE PACING DISCIPLINE", [
        "Enforce the BRL 250M split-pair execution template ([1.48, 1.48, 0, 0, 1.52, 1.52, 0, 0] BRL M/side; 12.0x annual gross turnover) to allow bars 3-4 depth recovery.",
        "Prohibit consecutive 5-bar or longer afternoon bursts without CIRO sign-off; suspend algorithmic waves on Ash Wednesday half-sessions.",
        "Audit PUMA OMS post-trade markouts and post-bar drifts strictly in standardized BPS units.",
    ], accent=RGB_CORAL, bg=RGB_WHITE)

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Mateus Vasconcelos",
        last_by="Natalia Silveira",
        created="2027-01-05T09:30:00Z",
        modified="2027-01-05T14:18:00Z",
        title="Pinheiros IBrX-Alpha Master FIM CY 2027 Capacity Ceiling Briefing",
        company=ORG,
    )
    return out_path


def build_goldens():
    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, encoding="utf-8") as f:
        fig = json.load(f)

    gdir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir, exist_ok=True)

    xlsx_path = os.path.join(gdir, "pinheiros_2027_capacity_model.xlsx")
    pptx_path = os.path.join(gdir, "pinheiros_2027_capacity_committee_deck.pptx")
    build_golden_xlsx(fig, xlsx_path)
    build_golden_pptx(fig, pptx_path)

    stamps = {
        "pinheiros_2027_capacity_model.xlsx": dt.datetime(2027, 1, 4, 12, 42, 0, tzinfo=BRT),
        "pinheiros_2027_capacity_committee_deck.pptx": dt.datetime(2027, 1, 5, 11, 18, 0, tzinfo=BRT),
    }
    postprocess.own_mtimes(gdir, stamps)
    gzip_path = os.path.join(TASK_DIR, "golden.zip")
    if os.path.exists(gzip_path):
        os.remove(gzip_path)
    postprocess.zip_folder(gdir, gzip_path, zone="America/Sao_Paulo")
    print(f"Built golden deliverables in {gdir} and {gzip_path} ({os.path.getsize(gzip_path):,} bytes).")
    return [xlsx_path, pptx_path, gzip_path]


if __name__ == "__main__":
    build_goldens()
