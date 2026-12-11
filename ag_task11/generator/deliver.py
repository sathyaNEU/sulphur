#!/usr/bin/env python3
"""Build ag_task11 v3 golden deliverables: Calc-cached linked Excel workbook + 6-slide PPTX deck + golden.zip."""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

import openpyxl
from lxml import etree as ET
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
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
XLSX_NAME = "solterra_2027_campaign_eval_model.xlsx"
PPTX_NAME = "solterra_2027_brand_board_deck.pptx"
ORG = "Solterra Iberica de Bebidas S.A."
SKUS = ("CAPSULE_ESPRESSO", "WHOLE_BEAN_ROAST", "COLD_BREW_RTD")
Q_BINS = ((0, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 17), (18, 20), (21, 999))

NAVY = "1B365D"
SLATE = "475569"
ICE = "EDF2F8"
ZEBRA = "F8FAFC"
RED_BG = "FEE2E2"
RED_FG = "991B1B"
GREEN_BG = "DCFCE7"
GREEN_FG = "166534"
BORDER_C = "CBD5E1"
THIN = Side(style="thin", color=BORDER_C)
MED = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=MED, bottom=MED)


def _font(sz=10.0, bold=False, italic=False, color="111827"):
    return Font(name="Calibri", size=sz, bold=bold, italic=italic, color=color)


def _setup_sheet(ws, title: str, subtitle: str):
    ws.views.sheetView[0].showGridLines = True
    ws.cell(row=1, column=1, value=ORG.upper()).font = _font(9.0, bold=True, color=SLATE)
    ws.cell(row=2, column=1, value=title).font = _font(14.0, bold=True, color=NAVY)
    ws.cell(row=3, column=1, value=subtitle).font = _font(9.5, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 16
    ws.row_dimensions[2].height = 24
    ws.row_dimensions[3].height = 18


def _write_header(ws, row: int, headers: list[str], start_col: int = 1):
    fill = PatternFill("solid", fgColor=NAVY)
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + i, value=h)
        c.fill = fill
        c.font = _font(9.5, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row].height = 28


def _set_widths(ws, widths: list[int]):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _inject_calc_cached_values(xlsx_path: str) -> None:
    """Evaluate every live formula via LibreOffice Calc and inject exact <v> cached values into openpyxl XML."""
    with tempfile.TemporaryDirectory(prefix="cache_ag11_") as tmp:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        eval_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(eval_path, data_only=True)
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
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

        NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{NS}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{NS}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{NS}}}v")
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


def _bin_month_counts(age0: int) -> list[int]:
    cnts = [0] * len(Q_BINS)
    for m in range(12):
        tau = age0 + m
        for bi, (lo, hi) in enumerate(Q_BINS):
            if lo <= tau <= hi:
                cnts[bi] += 1
                break
    return cnts


def _write_xlsx(fig: dict) -> str:
    wb = openpyxl.Workbook()
    rg = fig["regions"]
    auth_list = fig["auth_regions"]
    hold_list = fig["hold_regions"]
    order = auth_list + hold_list
    p1 = fig["params"]["s1"]
    p2 = fig["params"]["s2"]
    p3 = fig["params"]["s3"]
    fal = fig["falsification"]
    rt = fig["routes"]
    ctrl = fig["controls"]
    cart = fig["cartesian"]
    line_int = int(round(fig["line_eurk"]))

    zebra_fill = PatternFill("solid", fgColor=ZEBRA)
    ice_fill = PatternFill("solid", fgColor=ICE)
    red_fill = PatternFill("solid", fgColor=RED_BG)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)

    # SHEET 1: 00_Rollout_Summary
    ws1 = wb.active
    ws1.title = "00_Rollout_Summary"
    _setup_sheet(
        ws1,
        f"2027 Brand Campaign Rollout Authorization: Authorize {', '.join(auth_list)}; Hold {', '.join(hold_list)}",
        f"Standard SOLT-MKT-2027 (inclusive >= EUR {line_int}k): 4 Authorize | 2 Hold | 0/{cart['n_combos']:,} Cartesian flips (min margin {cart['min_margin']:.2f} EUR k)",
    )
    _write_header(ws1, 5, [
        "Rank", "Region Code", "Spanish Commercial Region", "Sales Hub",
        "C1 CTV Brand (EUR k)", "C2 Price Promo (EUR k)", "C3 Digital Conv (EUR k)",
        "Total 2027 Net (EUR k)", "Auth Line (EUR k)", "Margin vs 180",
        "2027 Authorization Call", "Primary Analytical Driver",
    ])
    drivers = {
        "MADR-CEN": f"Strong mature CTV cohort (C1 {rg['MADR-CEN']['s1_c1']:.2f}) and solid targeted pricing (C2 {rg['MADR-CEN']['s2_c2']:.2f}) plus digital lift (C3 {rg['MADR-CEN']['s3_c3']:.2f})",
        "BARC-CAT": f"Mature Wave 1 CTV cohort (age {rg['BARC-CAT']['age0']}m at Jan 2027) delivers C1 {rg['BARC-CAT']['s1_c1']:.2f} vs static TWFE {rt['rigorous']['s1']['BARC-CAT']:.2f}",
        "SEVI-AND": f"Prior-shift digital lift (+{100*rg['SEVI-AND']['pi_lift']:.1f} pp true vs {100*(rg['SEVI-AND']['lab_trt']-rg['SEVI-AND']['lab_ctrl']):+.1f} pp scanned) delivers C3 {rg['SEVI-AND']['s3_c3']:.2f}",
        "BILB-EUS": f"Targeted 2-SKU promo preserves net volume expansion (C2 {rg['BILB-EUS']['s2_c2']:.2f}) paired with solid CTV and digital streams",
        "VALE-LEV": f"Simultaneous 25% all-3-line discount triggers cross-line cannibalization (C2 {rg['VALE-LEV']['s2_c2']:.2f} vs own-price {rt['rigorous']['s2']['VALE-LEV']:.2f})",
        "VIGO-GAL": f"New CTV launch cohort (age 0m, C1 {rg['VIGO-GAL']['s1_c1']:.2f}) and modest true digital lift (C3 {rg['VIGO-GAL']['s3_c3']:.2f}) stay well below 180",
    }
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        is_auth = rec["tier"] == "AUTHORIZE_ROLLOUT"
        vals = [
            idx + 1, r, rec["region_name"], rec["sales_hub"],
            f"='01_Step1_CTV_Dynamic'!N{row_i}",
            f"='02_Step2_SKU_CrossPrice'!G{row_i}",
            f"='03_Step3_Digital_PriorShift'!H{row_i}",
            f"=E{row_i}+F{row_i}+G{row_i}",
            "='06_Data_Controls'!$C$4",
            f"=H{row_i}-I{row_i}",
            f'=IF(H{row_i}>=I{row_i},"AUTHORIZE_ROLLOUT","HOLD_CAMPAIGN")',
            drivers[r],
        ]
        fmts = ["0", None, None, None, "0.00", "0.00", "0.00", "0.00", "0", "+0.00;-0.00;0.00", None, None]
        for ci, v in enumerate(vals, start=1):
            c = ws1.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8, 11)), color=(GREEN_FG if is_auth else RED_FG) if ci == 11 else "111827")
            c.border = BOX
            if ci == 11:
                c.fill = green_fill if is_auth else red_fill
            elif idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 11) else ("left" if ci in (3, 4, 12) else "right")), vertical="center")
        ws1.row_dimensions[row_i].height = 21

    r_tot = 12
    ws1.cell(row=r_tot, column=2, value="MEAN / CALL")
    ws1.cell(row=r_tot, column=3, value="Six-Region Unweighted Mean (EUR k)")
    ws1.cell(row=r_tot, column=4, value="Iberian Total")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (10, "J")]:
        ws1.cell(row=r_tot, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
    ws1.cell(row=r_tot, column=9, value="='06_Data_Controls'!$C$4")
    ws1.cell(row=r_tot, column=11, value='=COUNTIF(K6:K11,"AUTHORIZE_ROLLOUT")&" AUTHORIZED"')
    ws1.cell(row=r_tot, column=12, value="Four regions authorized (>= 180 EUR k); two held (< 180 EUR k)")
    for ci in range(1, 13):
        c = ws1.cell(row=r_tot, column=ci)
        c.fill = ice_fill
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = TOT_BORDER
        if ci in (5, 6, 7, 8):
            c.number_format = "0.00"
        elif ci == 9:
            c.number_format = "0"
        elif ci == 10:
            c.number_format = "+0.00;-0.00;0.00"
        c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 11) else ("left" if ci in (3, 4, 12) else "right")), vertical="center")
    ws1.row_dimensions[r_tot].height = 22

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Projected 2027 Net Campaign Contribution vs Authorization Line (EUR 180k)"
    chart.y_axis.title = "Net Incremental Contribution (EUR k)"
    chart.x_axis.title = "Spanish Commercial Region"
    chart.add_data(Reference(ws1, min_col=8, max_col=9, min_row=5, max_row=11), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=2, min_row=6, max_row=11))
    chart.width = 21
    chart.height = 11
    chart.legend.position = "b"
    ws1.add_chart(chart, "B14")
    _set_widths(ws1, [6, 13, 28, 22, 17, 17, 17, 18, 14, 14, 21, 58])
    ws1.freeze_panes = "D6"

    # SHEET 2: 01_Step1_CTV_Dynamic
    ws2 = wb.create_sheet("01_Step1_CTV_Dynamic")
    _setup_sheet(
        ws2,
        "Independent Step 1: Staggered Connected-TV Brand-Equity Incremental Margin (C1)",
        "Callaway-Sant'Anna dynamic quarterly event-time lift vs never-treated clusters across 180 store clusters x 36 months",
    )
    _write_header(ws2, 5, [
        "Rank", "Region Code", "Planned Clusters", "Jan-27 Age (m)", "Media Fee (EUR k)",
        "m[0-2]", "m[3-5]", "m[6-8]", "m[9-11]", "m[12-14]", "m[15-17]", "m[18-20]", "m[21+]",
        "C1 Net Margin (EUR k)", "Band Low", "Band High", "Static TWFE Shortcut", "Pooled DiD Direct",
    ])
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        mcnts = _bin_month_counts(rec["age0"])
        lo, hi = rec["s1_band"]
        vals = [
            idx + 1, r, rec["n_cl"], rec["age0"], rec["media_fee"],
            *mcnts,
            f"=C{row_i}*SUMPRODUCT(F{row_i}:M{row_i},$F$16:$M$16)-E{row_i}",
            lo, hi, rt["rigorous"]["s1"][r], rt["direct"]["s1"][r],
        ]
        fmts = ["0", None, "0", "0", "0.00"] + ["0"] * 8 + ["0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 14)))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws2.row_dimensions[row_i].height = 20

    ws2.cell(row=12, column=2, value="MEAN")
    ws2.cell(row=12, column=3, value="=SUM(C6:C11)").number_format = "0"
    ws2.cell(row=12, column=5, value="=SUM(E6:E11)").number_format = "0.00"
    for ci, col_l in [(14, "N"), (17, "Q"), (18, "R")]:
        c = ws2.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws2.cell(row=12, column=15, value=fig["step1_mean_band"][0]).number_format = "0.00"
    ws2.cell(row=12, column=16, value=fig["step1_mean_band"][1]).number_format = "0.00"
    for ci in range(1, 19):
        c = ws2.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws2, 15, [
        "Fitted Quarterly Event-Time Lift (EUR k / cluster-month)",
        "tau 0-2", "tau 3-5", "tau 6-8", "tau 9-11", "tau 12-14", "tau 15-17", "tau 18-20", "tau 21+",
    ], start_col=5)
    ws2.cell(row=16, column=5, value="CS Never-Treated Lift (EUR k/cl-m)").font = _font(9.5, bold=True)
    ws2.cell(row=16, column=5).border = BOX
    for bi, bv in enumerate(p1["q_bins"]):
        c = ws2.cell(row=16, column=6 + bi, value=bv)
        c.number_format = "0.0000"
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = BOX
        c.alignment = Alignment(horizontal="right", vertical="center")
    _write_header(ws2, 18, ["Step 1 Diagnostic Parameter", "Value", "Interpretation"], start_col=2)
    for ii, (k, v, n) in enumerate([
        ("Static TWFE Pooled DiD Coefficient (EUR k/cl-m)", p1["beta_twfe"], "Negative Goodman-Bacon weights collapse mature BARC-CAT lift"),
        ("Pooled Treated-vs-Control Mean DiD (EUR k/cl-m)", p1["beta_pool"], "Averages early ramp and mature months; understates mature cohorts"),
        ("F1 2026 Wave-Month Out-of-Time RMSE (Golden)", fal["f1"]["golden"], f"Static TWFE={fal['f1']['rigorous']:.3f}, Pooled={fal['f1']['direct']:.3f}, Binary={fal['f1']['ofs']:.3f}"),
    ]):
        rr = 19 + ii
        ws2.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws2.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws2.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4):
            ws2.cell(row=rr, column=ci).border = BOX
    _set_widths(ws2, [6, 13, 15, 14, 30, 8, 8, 8, 8, 9, 9, 9, 8, 17, 11, 11, 17, 16])

    # SHEET 3: 02_Step2_SKU_CrossPrice
    ws3 = wb.create_sheet("02_Step2_SKU_CrossPrice")
    _setup_sheet(
        ws3,
        "Independent Step 2: Coordinated Multi-Line Price-Campaign 12-Week Gross Margin (C2)",
        "Full 3x3 log-log own- and cross-price substitute demand matrix fitted across 8,424 weekly retail POS rows",
    )
    _write_header(ws3, 5, [
        "Rank", "Region Code", "Capsule Price Ratio", "Whole Bean Ratio", "Cold-Brew Ratio",
        "Discount Structure", "C2 Gross Margin (EUR k)", "Band Low", "Band High",
        "Own-Price Shortcut", "Zero-Expansion Over",
    ])
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        pr = rec["pr"]
        lo, hi = rec["s2_band"]
        n_cut = sum(1 for x in pr if x < 0.999)
        desc = "Simultaneous 3-SKU cut" if n_cut == 3 else (f"Targeted {n_cut}-SKU promo" if n_cut > 0 else "List price hold")
        vals = [
            idx + 1, r, pr[0], pr[1], pr[2], desc,
            f"=SUMIF($B$23:$B$40,B{row_i},$I$23:$I$40)",
            lo, hi, rt["rigorous"]["s2"][r], rt["over_S2"]["s2"][r],
        ]
        fmts = ["0", None, "0.00", "0.00", "0.00", None, "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws3.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 7)))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else ("left" if ci == 6 else "right")), vertical="center")
        ws3.row_dimensions[row_i].height = 20

    ws3.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(7, "G"), (10, "J"), (11, "K")]:
        c = ws3.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws3.cell(row=12, column=8, value=fig["step2_mean_band"][0]).number_format = "0.00"
    ws3.cell(row=12, column=9, value=fig["step2_mean_band"][1]).number_format = "0.00"
    for ci in range(1, 12):
        c = ws3.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    # 3x3 Cross-Price Elasticity Matrix (Rows 15-18)
    _write_header(ws3, 15, [
        "Coffee Line (Demand Equation)", "Ref List Price (EUR)", "Unit Cost (EUR)",
        "Elast: Capsule", "Elast: Whole Bean", "Elast: Cold-Brew", "Joint Net Elast (Row Sum)", "Own-Price Only (Biased)",
    ], start_col=2)
    E_mat = p2["E_matrix"]
    for ji, sk in enumerate(SKUS):
        rr = 16 + ji
        vals = [
            sk, p2["p0"][ji], p2["cost"][ji],
            E_mat[ji][0], E_mat[ji][1], E_mat[ji][2],
            f"=SUM(E{rr}:G{rr})", p2["e_own_full"][ji],
        ]
        for ci, v in enumerate(vals, start=2):
            c = ws3.cell(row=rr, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8)))
            c.border = BOX
            if ci >= 3:
                c.number_format = "0.00" if ci <= 4 else "0.0000"
                c.alignment = Alignment(horizontal="right", vertical="center")
        ws3.row_dimensions[rr].height = 19

    # 18 Regional SKU Calculation Lines (Rows 22-40)
    _write_header(ws3, 22, [
        "Region Code", "SKU Line", "Baseline Packs (k)", "Planned 2027 Price",
        "Unit Cost", "Log-Vol Multiplier", "Projected 12wk Packs (k)", "12wk Gross Margin (EUR k)",
    ], start_col=2)
    sku_row = 23
    for r in order:
        rec = rg[r]
        reg_row_ref = 6 + order.index(r)
        for ji, sk in enumerate(SKUS):
            er = 16 + ji
            vals = [
                r, sk, rec["q0"][ji], rec["p27"][ji], f"=$D${er}",
                f"=EXP($E${er}*LN($C${reg_row_ref})+$F${er}*LN($D${reg_row_ref})+$G${er}*LN($E${reg_row_ref}))",
                f"=D{sku_row}*G{sku_row}",
                f"=H{sku_row}*(E{sku_row}-F{sku_row})",
            ]
            fmts = [None, None, "0.00", "0.00", "0.00", "0.0000", "0.00", "0.00"]
            for ci, v in enumerate(vals, start=2):
                c = ws3.cell(row=sku_row, column=ci, value=v)
                c.font = _font(9.0, bold=(ci == 9))
                c.border = BOX
                if sku_row % 2 == 0:
                    c.fill = zebra_fill
                if fmts[ci - 2]:
                    c.number_format = fmts[ci - 2]
                c.alignment = Alignment(horizontal=("left" if ci <= 3 else "right"), vertical="center")
            ws3.row_dimensions[sku_row].height = 18
            sku_row += 1
    _set_widths(ws3, [6, 22, 20, 18, 18, 22, 20, 20, 20, 18, 19])

    # SHEET 4: 03_Step3_Digital_PriorShift
    ws4 = wb.create_sheet("03_Step3_Digital_PriorShift")
    _setup_sheet(
        ws4,
        "Independent Step 3: Unlabelled-Adjusted Digital-Conversion Incremental Margin (C3)",
        "Arm-calibrated 2-D Gaussian-mixture EM prior-shift estimation across 30,000 households with universal behavioral scores",
    )
    _write_header(ws4, 5, [
        "Rank", "Region Code", "Addressable HH (k)", "Margin/HH (EUR)",
        "True Control Adoption", "True Treatment Adoption", "Incremental Lift",
        "C3 Digital Margin (EUR k)", "Band Low", "Band High",
        "Labelled Logit Shortcut", "Raw Labelled Diff",
    ])
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        lo, hi = rec["s3_band"]
        vals = [
            idx + 1, r, rec["hh_k"], rec["margin_hh"],
            rec["pi_ctrl"], rec["pi_trt"], f"=F{row_i}-E{row_i}",
            f"=C{row_i}*D{row_i}*G{row_i}",
            lo, hi, rt["rigorous"]["s3"][r], rt["direct"]["s3"][r],
        ]
        fmts = ["0", None, "0.0", "0.00", "0.0%", "0.0%", "+0.0%;-0.0%;0.0%", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws4.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8)))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws4.row_dimensions[row_i].height = 20

    ws4.cell(row=12, column=2, value="MEAN")
    ws4.cell(row=12, column=3, value="=SUM(C6:C11)").number_format = "0.0"
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (11, "K"), (12, "L")]:
        c = ws4.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.0%" if ci in (5, 6, 7) else "0.00"
    ws4.cell(row=12, column=9, value=fig["step3_mean_band"][0]).number_format = "0.00"
    ws4.cell(row=12, column=10, value=fig["step3_mean_band"][1]).number_format = "0.00"
    for ci in range(1, 13):
        c = ws4.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws4, 15, ["Calibrated Class-Conditional Behavioral Signal Centroids", "basket_affinity_z", "category_velocity_z", "Notes"], start_col=2)
    for ii, (lbl, vec, nt) in enumerate([
        ("Control Adopted (Y=1) Centroid", p3["mu1_ctrl"], "Estimated from SCANNED Control adopters"),
        ("Control Non-Adopted (Y=0) Centroid", p3["mu0_ctrl"], "Estimated from SCANNED Control non-adopters"),
        ("Treatment Adopted (Y=1) Centroid", p3["mu1_trt"], "Estimated from SCANNED Treatment adopters"),
        ("Treatment Non-Adopted (Y=0) Centroid", p3["mu0_trt"], "Estimated from SCANNED Treatment non-adopters"),
    ]):
        rr = 16 + ii
        ws4.cell(row=rr, column=2, value=lbl).font = _font(9.5, bold=True)
        ws4.cell(row=rr, column=3, value=vec[0]).number_format = "+0.000;-0.000;0.000"
        ws4.cell(row=rr, column=4, value=vec[1]).number_format = "+0.000;-0.000;0.000"
        ws4.cell(row=rr, column=5, value=nt).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4, 5):
            ws4.cell(row=rr, column=ci).border = BOX
    _set_widths(ws4, [6, 38, 17, 17, 19, 20, 15, 20, 11, 11, 19, 17])

    # SHEET 5: 04_Sensitivity_42_Variants
    ws5 = wb.create_sheet(f"04_Sensitivity_{fig['n_step_variants']}_Variants")
    _setup_sheet(
        ws5,
        f"Cross-Specification Sensitivity Battery ({fig['n_step_variants']} Blind Variants across S1, S2, S3)",
        f"Cartesian grid ({cart['n_combos']:,} combinations): {cart['n_flips']} flips | min Cartesian margin = {cart['min_margin']:.2f} EUR k",
    )
    _write_header(ws5, 5, ["Step", "Variant Name"] + order + ["Min Margin", "Call Match"])
    for idx, (vn, vd) in enumerate(fig["variants"].items()):
        row_i = 6 + idx
        if "s1" in vd:
            st_lbl = "Step1"
            tot_v = {r: vd["s1"][r] + rg[r]["s2_c2"] + rg[r]["s3_c3"] for r in order}
        elif "s2" in vd:
            st_lbl = "Step2"
            tot_v = {r: rg[r]["s1_c1"] + vd["s2"][r] + rg[r]["s3_c3"] for r in order}
        else:
            st_lbl = "Step3"
            tot_v = {r: rg[r]["s1_c1"] + rg[r]["s2_c2"] + vd["s3"][r] for r in order}
        mc = min(abs(tot_v[r] - fig["line_eurk"]) for r in order)
        vals = [
            st_lbl, vn,
            *[tot_v[r] for r in order],
            mc,
            f'=IF(AND(C{row_i}>=180,D{row_i}>=180,E{row_i}>=180,F{row_i}>=180,G{row_i}<180,H{row_i}<180),"MATCH","FLIP")',
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws5.cell(row=row_i, column=ci, value=val)
            c.font = _font(9.0, bold=(ci in (2, 10)), color=(GREEN_FG if ci == 10 else "111827"))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if 3 <= ci <= 9:
                c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci <= 2 else ("center" if ci == 10 else "right")), vertical="center")
        ws5.row_dimensions[row_i].height = 18
    _set_widths(ws5, [10, 26, 12, 12, 12, 12, 12, 12, 13, 12])
    ws5.freeze_panes = "C6"

    # SHEET 6: 05_Falsification_F1_F3
    ws6 = wb.create_sheet("05_Falsification_F1_F3")
    _setup_sheet(
        ws6,
        "Native-Unit 2026 Out-of-Time Historical Falsification (F1-F3)",
        "F1: 2026 wave-month CTV RMSE | F2: 2026 joint 3-SKU bundle log-vol RMSE | F3: 2026 all-household behavioral signal RMSE",
    )
    _write_header(ws6, 5, ["Route", "F1 (2026 CTV)", "F2 (2026 Bundle)", "F3 (2026 Signal)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio"])
    for idx, (rk, lbl) in enumerate([
        ("golden", "Golden (Dynamic CS + 3x3 Cross-Price + Prior-Shift EM)"),
        ("rigorous", "Rigorous Standard (Static TWFE + Own-Price + Labelled Logit)"),
        ("direct", "Direct Naive (Pooled DiD + Own-Price + Raw Labelled Diff)"),
        ("ofs", "Single-Fact Shortcuts (Binary 6m + 30% Haircut + Arm Logit)"),
        ("over", "Over-Corrections (Mature to All + Zero Expansion + Raw Trt)"),
    ]):
        row_i = 6 + idx
        vals = [
            lbl, fal["f1"][rk], fal["f2"][rk], fal["f3"][rk],
            f"=B{row_i}/$B$6", f"=C{row_i}/$C$6", f"=D{row_i}/$D$6",
            f"=(E{row_i}*F{row_i}*G{row_i})^(1/3)",
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws6.cell(row=row_i, column=ci, value=val)
            c.font = _font(9.5, bold=(idx == 0 or ci == 8), color=(GREEN_FG if idx == 0 else "111827"))
            c.border = BOX
            if idx == 0:
                c.fill = green_fill
            elif idx % 2 == 1:
                c.fill = zebra_fill
            if 2 <= ci <= 4:
                c.number_format = "0.000"
            elif 5 <= ci <= 8:
                c.number_format = '0.00"x"'
            c.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[row_i].height = 20
    _set_widths(ws6, [52, 16, 16, 16, 12, 12, 12, 15])

    # SHEET 7: 06_Data_Controls
    ws7 = wb.create_sheet("06_Data_Controls")
    _setup_sheet(
        ws7,
        "Statutory Thresholds, Archive Controls, and Commercial Data Hygiene Audit",
        "As-of 31 December 2026 | SOLT-MKT-2027 & SOLT-OPS-2026-12 reconciliation controls",
    )
    _write_header(ws7, 3, ["Control Parameter", "Code", "Value", "Source / Verification"])
    tot_drafts = fig["r1_controls"]["drafts_dropped_total"]
    ctrl_rows = [
        ("Regional Rollout Authorization Line (inclusive, EUR k)", "LINE_EURK", line_int, "SOLT_Brand_Campaign_Standard_2027.pdf Sec 1.1"),
        ("Active Spanish Commercial Regions (ACTIVE_2027)", "N_ACTIVE", ctrl["active_regions"], f"Dropped {tot_drafts} DRAFT_2026 rows across 5 planning workbooks"),
        ("Clean Connected-TV Store-Cluster-Month Rows (2024-2026)", "S1_CLEAN", ctrl["s1_clean_rows"], f"Dropped {ctrl['s1_dups_dropped']} dups; parsed {ctrl['s1_slash_dates']:,} slash dates; mapped {ctrl['s1_legacy_mapped']:,} ES codes"),
        ("Clean Weekly Multi-SKU POS Price-Volume Rows (2024-2026)", "S2_CLEAN", ctrl["s2_clean_rows"], f"Dropped {ctrl['s2_dups_dropped']} dups; parsed {ctrl['s2_slash_dates']:,} slash dates; mapped {ctrl['s2_legacy_mapped']:,} ES codes"),
        ("Clean Household Digital Campaign Panel Rows (2025-2026)", "S3_CLEAN", ctrl["s3_clean_rows"], f"Dropped {ctrl['s3_dups_dropped']} dups; parsed {ctrl['s3_slash_dates']:,} slash dates; {ctrl['s3_scanned_rows']:,} scanned / {ctrl['s3_unlabelled_rows']:,} unlabelled"),
    ]
    for idx, (k, sym, v, src) in enumerate(ctrl_rows):
        row_i = 4 + idx
        for ci, val in enumerate([k, sym, v, src], start=1):
            c = ws7.cell(row=row_i, column=ci, value=val)
            c.font = _font(9.5, bold=(ci == 3))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci == 3:
                c.number_format = "#,##0"
            c.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[row_i].height = 19
    _set_widths(ws7, [50, 14, 14, 70])

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    _inject_calc_cached_values(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Isaac Figueroa",
        last_by="Soledad Neira",
        created="2026-12-31T10:40:00Z",
        modified="2026-12-31T14:15:00Z",
        title="Solterra Iberica 2027 Regional Brand Campaign Rollout Model",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def _write_pptx(fig: dict) -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    rg = fig["regions"]
    auth_list = fig["auth_regions"]
    hold_list = fig["hold_regions"]
    order = auth_list + hold_list
    fal = fig["falsification"]
    p1 = fig["params"]["s1"]
    p2 = fig["params"]["s2"]
    rt = fig["routes"]
    cart = fig["cartesian"]
    sc = fig["summary_scalars"]
    ctrl = fig["controls"]
    line_int = int(round(fig["line_eurk"]))

    c_navy = RGBColor(0x1B, 0x36, 0x5D)
    c_slate = RGBColor(0x47, 0x55, 0x69)
    c_dark = RGBColor(0x11, 0x18, 0x27)
    c_red = RGBColor(0x99, 0x1B, 0x1B)
    c_green = RGBColor(0x16, 0x65, 0x34)
    c_ice = RGBColor(0xED, 0xF2, 0xF8)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)
    c_red_bg = RGBColor(0xFE, 0xE2, 0xE2)
    c_green_bg = RGBColor(0xDC, 0xFC, 0xE7)

    def _add_slide(title_text: str, subtitle_text: str):
        sl = prs.slides.add_slide(prs.slide_layouts[5])
        t = sl.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.62)
        tf = t.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(19), True, c_navy

        sub = sl.shapes.add_textbox(Inches(0.55), Inches(0.88), Inches(12.2), Inches(0.38))
        sp = sub.text_frame.paragraphs[0]
        sp.text = subtitle_text
        sp.font.name, sp.font.size, sp.font.italic, sp.font.color.rgb = "Calibri", Pt(12), True, c_slate

        foot = sl.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.30))
        fp_p = foot.text_frame.paragraphs[0]
        fp_p.text = f"{ORG} | 2027 Brand Campaign Rollout Review (As of 31 December 2026)"
        fp_p.font.name, fp_p.font.size, fp_p.font.color.rgb = "Calibri", Pt(9), c_slate
        return sl

    def _add_bullets(sl, left, top, width, height, items, font_sz=13):
        box = sl.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = box.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name, p.font.size, p.font.color.rgb = "Calibri", Pt(font_sz), c_dark
            p.space_after = Pt(8)

    # SLIDE 1: Executive Decision & 6-Region Contribution Table
    sl1 = _add_slide(
        f"Authorize 2027 Rollout in {', '.join(auth_list)}",
        f"Four Spanish regions clear the EUR {line_int}k threshold (mean {fig['auth_mean_eurk']:.2f} EUR k); {', '.join(hold_list)} remain on Hold",
    )
    tbl = sl1.shapes.add_table(7, 7, Inches(0.55), Inches(1.45), Inches(12.2), Inches(3.9)).table
    for ci, cw in enumerate([1.30, 2.50, 1.35, 1.35, 1.35, 1.60, 2.75]):
        tbl.columns[ci].width = Inches(cw)
    hdrs = ["Region", "Commercial Region", "C1 CTV", "C2 Price", "C3 Digital", "Total (EUR k)", "2027 Rollout Call"]
    for ci, h in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.text = h; p.font.name = "Calibri"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = c_white
        p.alignment = PP_ALIGN.CENTER
    for idx, r in enumerate(order, start=1):
        rec = rg[r]
        is_auth = rec["tier"] == "AUTHORIZE_ROLLOUT"
        vals = [
            r, rec["region_name"], f"{rec['s1_c1']:.2f}", f"{rec['s2_c2']:.2f}",
            f"{rec['s3_c3']:.2f}", f"{rec['total_eurk']:.2f}",
            f"AUTHORIZE ({rec['margin_eurk']:+.2f})" if is_auth else f"HOLD ({rec['margin_eurk']:+.2f})",
        ]
        for ci, val in enumerate(vals):
            cell = tbl.cell(idx, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = (c_green_bg if is_auth else c_red_bg) if ci == 6 else (c_ice if idx % 2 == 0 else c_white)
            p = cell.text_frame.paragraphs[0]
            p.text = val; p.font.name = "Calibri"; p.font.size = Pt(11)
            p.font.bold = (ci in (0, 5, 6))
            p.font.color.rgb = (c_green if is_auth else c_red) if ci == 6 else c_dark
            p.alignment = PP_ALIGN.CENTER if ci in (0, 6) else (PP_ALIGN.LEFT if ci == 1 else PP_ALIGN.RIGHT)
    _add_bullets(sl1, 0.55, 5.55, 12.2, 1.35, [
        f"SOLT-MKT-2027: inclusive EUR {line_int}k net incremental contribution across C1 + C2 + C3; minimum golden clearance is {fig['min_clearance_eurk']:.2f} EUR k ({fig['min_clearance_region']} {rg[fig['min_clearance_region']]['total_eurk']:.2f}).",
        "Standard static TWFE, single-SKU own-price regressions, and labelled logistic models wrongly hold BARC-CAT and SEVI-AND while over-pricing VALE-LEV's all-3-line discount.",
    ], font_sz=12)

    # SLIDE 2: Visual Comparison Against EUR 180k Line
    sl2 = _add_slide(
        f"Projected 2027 Net Contribution vs Authorization Threshold (EUR {line_int}k)",
        f"Decisive separation: lowest authorized region clears by {rg[auth_list[-1]]['margin_eurk']:+.2f} EUR k; highest held region sits {rg[hold_list[0]]['margin_eurk']:+.2f} EUR k below",
    )
    cd = CategoryChartData()
    cd.categories = order
    cd.add_series("Net Contribution (EUR k)", [round(rg[r]["total_eurk"], 2) for r in order])
    cd.add_series("Authorization Line (180)", [180.0] * len(order))
    ch = sl2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.45), Inches(8.1), Inches(5.3), cd).chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.font.name, ch.legend.font.size = "Calibri", Pt(10)
    _add_bullets(sl2, 8.90, 1.55, 3.85, 5.2, [
        f"MADR-CEN ({rg['MADR-CEN']['total_eurk']:.2f}): Broad contribution across mature CTV ({rg['MADR-CEN']['s1_c1']:.2f}), targeted pricing ({rg['MADR-CEN']['s2_c2']:.2f}), and digital ({rg['MADR-CEN']['s3_c3']:.2f}).",
        f"BARC-CAT ({rg['BARC-CAT']['total_eurk']:.2f}): Driven by mature Wave 1 CTV brand equity (C1 {rg['BARC-CAT']['s1_c1']:.2f}).",
        f"SEVI-AND ({rg['SEVI-AND']['total_eurk']:.2f}): Driven by true digital conversion lift (C3 {rg['SEVI-AND']['s3_c3']:.2f}).",
        f"BILB-EUS ({rg['BILB-EUS']['total_eurk']:.2f}): Targeted 2-SKU promo retains net expansion (C2 {rg['BILB-EUS']['s2_c2']:.2f}).",
        f"Hold (< 180): VALE-LEV ({rg['VALE-LEV']['total_eurk']:.2f}) cannibalized across 3 SKUs; VIGO-GAL ({rg['VIGO-GAL']['total_eurk']:.2f}) early launch.",
    ], font_sz=11.5)

    # SLIDE 3: Step 1 Staggered CTV Brand-Equity Curve
    sl3 = _add_slide(
        "Step 1 (C1): Dynamic Event-Time Connected-TV Brand-Equity Ramp",
        "180 retail store clusters x 36 months: brand equity builds steeply after staggered Wave 1-3 CTV launches",
    )
    _add_bullets(sl3, 0.60, 1.50, 12.0, 5.2, [
        f"Event-Time Maturity Curve: Callaway-Sant'Anna lift against never-treated clusters grows from {p1['q_bins'][0]:.2f} EUR k/cluster-month (months 0-2) to {p1['q_bins'][3]:.2f} (months 9-11) and {p1['q_bins'][-1]:.2f} (months 21+).",
        f"BARC-CAT Recovery: Mature Wave 1 clusters (age {rg['BARC-CAT']['age0']}m at Jan 2027) deliver C1 = {rg['BARC-CAT']['s1_c1']:.2f} EUR k, whereas static TWFE suffers negative Goodman-Bacon weights (beta = {p1['beta_twfe']:.3f}, collapsing BARC-CAT to {rt['rigorous']['s1']['BARC-CAT']:.2f} and holding it).",
        f"VIGO-GAL Launch Discipline: Newly entering Wave clusters (age 0m) earn C1 = {rg['VIGO-GAL']['s1_c1']:.2f} EUR k, preventing over-authorization under naive mature-lift extrapolation ({rt['over_S1']['s1']['VIGO-GAL']:.2f} EUR k).",
        f"Out-of-Time Falsification F1 (2026 wave-month holdout): Dynamic CS RMSE {fal['f1']['golden']:.3f} vs {fal['f1']['rigorous']:.3f} static TWFE, {fal['f1']['direct']:.3f} pooled DiD, and {fal['f1']['ofs']:.3f} binary 6-month split.",
    ], font_sz=13)

    # SLIDE 4: Step 2 Multi-SKU Cross-Price Substitution
    sl4 = _add_slide(
        "Step 2 (C2): Multi-Line Coffee Cross-Price Substitution Matrix",
        "8,424 weekly POS rows (156 weeks + 2026 joint bundle trials): cross-line switching offsets two-thirds of joint cuts",
    )
    _add_bullets(sl4, 0.60, 1.50, 12.0, 5.2, [
        f"Full 3x3 Cross-Price Elasticity Matrix: Own-price diagonal averages {sc['e_own_mean']:.2f} (Capsules {sc['e_cap_own']:.2f}, Whole Bean {sc['e_bean_own']:.2f}, Cold-Brew {sc['e_rtd_own']:.2f}), offset by cross-price substitution (Capsules {sc['e_cap_cross_bean']:+.2f} / {sc['e_cap_cross_rtd']:+.2f}), leaving joint net elasticity {sc['e_cap_net']:.2f} (portfolio mean {sc['e_net_mean']:.2f}).",
        f"VALE-LEV Simultaneous 25% Cut: Discounting all three coffee lines together yields C2 = {rg['VALE-LEV']['s2_c2']:.2f} EUR k (Total {rg['VALE-LEV']['total_eurk']:.2f} -> Hold), whereas single-SKU own-price regressions inflate C2 to {rt['rigorous']['s2']['VALE-LEV']:.2f} (wrongly authorizing VALE-LEV at {rt['drop_S2']['tot']['VALE-LEV']:.2f}).",
        f"BILB-EUS Targeted 2-SKU Promo: Selective pricing delivers C2 = {rg['BILB-EUS']['s2_c2']:.2f} EUR k (Total {rg['BILB-EUS']['total_eurk']:.2f} -> Authorize), versus {rt['over_S2']['s2']['BILB-EUS']:.2f} under a zero-expansion over-correction.",
        f"Out-of-Time Falsification F2 (2026 joint bundle trials): Full 3x3 matrix RMSE {fal['f2']['golden']:.2f} vs {fal['f2']['rigorous']:.2f} own-price regression, {fal['f2']['ofs']:.2f} 30% haircut, and {fal['f2']['over']:.2f} zero-expansion.",
    ], font_sz=13)

    # SLIDE 5: Step 3 Unlabelled Prior-Shift Digital Conversion
    sl5 = _add_slide(
        "Step 3 (C3): Unlabelled Prior-Shift Re-Estimation under QR Scan Bias",
        "30,000 household records: volunteered receipt-scan selection depends on both adoption and treatment QR prompts",
    )
    _add_bullets(sl5, 0.60, 1.50, 12.0, 5.2, [
        f"Label Selection Distortion: In SEVI-AND, QR prompts raise Treatment scan rates to {sc['sevi_scan_trt_pct']:.1f}% vs {sc['sevi_scan_ctrl_pct']:.1f}% in Control, pulling in non-adopting Treatment scanners so raw scanned conversion drops from {sc['sevi_lab_ctrl_pct']:.1f}% to {sc['sevi_lab_trt_pct']:.1f}% ({sc['sevi_lab_lift_pp']:+.1f} pp).",
        f"Prior-Shift Recovery: Arm-calibrated 2-D Gaussian-mixture EM over universal behavioral signals (basket_affinity_z, category_velocity_z) recovers SEVI-AND true lift of +{sc['sevi_true_lift_pp']:.1f} pp and C3 = {rg['SEVI-AND']['s3_c3']:.2f} EUR k (versus {rt['rigorous']['s3']['SEVI-AND']:.2f} labelled logit).",
        f"VIGO-GAL Protection: True prior-shift lift holds VIGO-GAL at C3 = {rg['VIGO-GAL']['s3_c3']:.2f} EUR k (Total {rg['VIGO-GAL']['total_eurk']:.2f} -> Hold), avoiding raw labelled treatment adoption over-projection ({rt['over_S3']['s3']['VIGO-GAL']:.2f} EUR k).",
        f"Out-of-Time Falsification F3 (2026 full-panel behavioral signal mean): Prior-shift EM RMSE {fal['f3']['golden']:.2f} vs {fal['f3']['rigorous']:.2f} labelled logit, {fal['f3']['direct']:.2f} raw labelled diff, and {fal['f3']['over']:.2f} raw treatment adoption.",
    ], font_sz=13)

    # SLIDE 6: Robustness & Archive Audit
    sl6 = _add_slide(
        "Cross-Specification Robustness & Commercial Archive Hygiene",
        f"Zero authorization flips across all {cart['n_combos']:,} blind estimator combinations and all +/-5% stress tests",
    )
    tot_dups = ctrl["s1_dups_dropped"] + ctrl["s2_dups_dropped"] + ctrl["s3_dups_dropped"]
    _add_bullets(sl6, 0.60, 1.50, 12.0, 5.2, [
        f"{fig['n_step_variants']}-Variant Blind Battery ({fig['n_s1_variants']} S1 x {fig['n_s2_variants']} S2 x {fig['n_s3_variants']} S3): Every combination of Callaway-Sant'Anna/Sun-Abraham/spline/TWFE-ES, 3x3 OLS/Huber/WLS/symmetric/sub-window demand, and GMM-EM/unlabelled-EM/moment/BBSE/Saerens estimators files identical calls ({cart['n_flips']}/{cart['n_combos']:,} flips; worst-case margin {cart['min_margin']:.2f} EUR k).",
        "Stress Testing: Perturbing fitted CTV event-time lifts, the 3x3 cross-price elasticity matrix, or prior-shift conversion lifts by +/-5% produces 0/6 authorization flips.",
        f"Composite Falsification Ratio (F1-F3): Golden 1.00x versus {fal['composite']['rigorous']:.2f}x rigorous standard workflow, {fal['composite']['direct']:.2f}x direct naive, {fal['composite']['ofs']:.2f}x single-fact shortcuts, and {fal['composite']['over']:.2f}x over-corrections.",
        f"Archive Hygiene: Deduplicated {tot_dups} exact export replays, standardized mixed ISO and DD/MM/YYYY dates, mapped pre-2025 ES-R1..R6 codes, dropped {fig['r1_controls']['drafts_dropped_total']} DRAFT_2026 rows, and excluded 3 non-commercial facilities/admin files.",
    ], font_sz=13)

    pptx_path = os.path.join(GOLDEN_DIR, PPTX_NAME)
    prs.save(pptx_path)
    postprocess.normalize_pptx(
        pptx_path,
        creator="Isaac Figueroa",
        last_by="Soledad Neira",
        created="2026-12-31T11:20:00Z",
        modified="2026-12-31T14:35:00Z",
        title="Solterra Iberica 2027 Regional Brand Campaign Rollout Board Deck",
        company=ORG,
        revision=3,
        total_time=58,
    )
    return pptx_path


def build_golden() -> None:
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    _write_xlsx(fig)
    _write_pptx(fig)
    postprocess.own_mtimes(GOLDEN_DIR, {
        XLSX_NAME: dt.datetime(2026, 12, 31, 14, 15, 0, tzinfo=dt.timezone.utc),
        PPTX_NAME: dt.datetime(2026, 12, 31, 14, 35, 0, tzinfo=dt.timezone.utc),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Madrid")
    print(f"Built golden deliverables (Calc-cached xlsx, 6-slide pptx) in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
