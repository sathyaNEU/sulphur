#!/usr/bin/env python3
"""Build golden deliverables for ag_task2 v2:
  1. fmsro_2027_municipal_register_conformed.csv
  2. fmsro_2027_register_allocation_model.xlsx (linked 7-tab live-formula workbook + chart)
Normalized via postprocess.normalize_ooxml with distinct Europe/Helsinki timestamps <= 2026-12-31.
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

ORG = "Finnish Municipal Statistics and Register Office"
HELSINKI = ZoneInfo("Europe/Helsinki")
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
CSV_NAME = "fmsro_2027_municipal_register_conformed.csv"
XLSX_NAME = "fmsro_2027_register_allocation_model.xlsx"

NAVY = "102A43"
SLATE = "486581"
ICE = "E6EEF5"
ZEBRA = "F8FAFC"
GREEN_BG = "E6F4EA"
GREEN_FG = "137333"
AMBER_BG = "FEF3C7"
AMBER_FG = "92400E"
RED_BG = "FEE2E2"
RED_FG = "991B1B"
BORDER_CLR = "CBD5E1"

THIN = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(top=THIN, bottom=MED_NAVY, left=THIN, right=THIN)

INST_GROUPS = ("HEALTH_WELFARE", "EDUCATION_RESEARCH", "MUNICIPAL_ADMIN", "PUBLIC_UTILITIES")


def _font(size=10, bold=False, italic=False, color="111827"):
    return Font(name="Calibri", size=size, bold=bold, italic=italic, color=color)


def _setup_sheet(ws, title, subtitle):
    ws.views.sheetView[0].showGridLines = True
    ws["A1"] = title
    ws["A1"].font = _font(13, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = _font(9.5, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 22
    ws.row_dimensions[2].height = 17
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def _write_header(ws, row_idx, headers, bg=NAVY, start_col=1):
    fill = PatternFill("solid", fgColor=bg)
    for off, h in enumerate(headers):
        c = ws.cell(row=row_idx, column=start_col + off, value=h)
        c.fill = fill
        c.font = _font(9.5, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row_idx].height = 28


def _style_merged(ws, row_idx, c1, c2, value, font, fill=None, align=None, border=BOX):
    if c2 > c1:
        ws.merge_cells(start_row=row_idx, start_column=c1, end_row=row_idx, end_column=c2)
    for col in range(c1, c2 + 1):
        cell = ws.cell(row=row_idx, column=col)
        if fill is not None:
            cell.fill = fill
        cell.border = border
    top = ws.cell(row=row_idx, column=c1, value=value)
    top.font = font
    if align is not None:
        top.alignment = align
    return top


def _set_widths(ws, widths):
    for ci, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def _write_csv(fig):
    order = fig["ranked_districts"]
    ds = fig["districts"]
    path = os.path.join(GOLDEN_DIR, CSV_NAME)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "rank", "district_code", "district_name",
            "e1_corporate_payroll_k_fte", "e2_micro_enterprise_k_fte", "e3_public_core_k_fte",
            "total_active_employment_k_fte", "equalization_share_pct", "equalization_allocation_eur_m",
            "statutory_grant_tier",
        ])
        for r in order:
            rec = ds[r]
            w.writerow([
                rec["rank"], r, rec["district_name"],
                f"{rec['e1_corp_k']:.4f}", f"{rec['e2_micro_k']:.4f}", f"{rec['e3_public_k']:.4f}",
                f"{rec['total_active_k']:.4f}", f"{rec['fund_share_pct']:.4f}", f"{rec['fund_alloc_eur_m']:.4f}",
                rec["grant_tier"],
            ])
    return path


def _write_xlsx(fig):
    wb = openpyxl.Workbook()
    order = fig["ranked_districts"]
    ds = fig["districts"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    lat = fig["lattice"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    ice_fill = PatternFill("solid", fgColor=ICE)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)
    amber_fill = PatternFill("solid", fgColor=AMBER_BG)
    red_fill = PatternFill("solid", fgColor=RED_BG)
    zebra_fill = PatternFill("solid", fgColor=ZEBRA)

    # SHEET 1: Equalization_Summary
    ws1 = wb.active
    ws1.title = "Equalization_Summary"
    _setup_sheet(
        ws1,
        "Finnish Municipal Statistics and Register Office 2027 Equalization Allocation",
        "As of 31 December 2026 | Standard FMSRO-REG-2027 | Fund EUR 300.00M | Tier 1 >= 120.00k FTE | Tier 2 >= 85.00k FTE | Tier 3 < 85.00k FTE",
    )
    _style_merged(
        ws1, 4, 1, 12,
        f"STATUTORY CALL: TIER 1 EXPANSION {', '.join(fig['call_tier1'])}  |  TIER 2 STANDARD {', '.join(fig['call_tier2'])}  |  TIER 3 MAINTENANCE {', '.join(fig['call_tier3'])}",
        _font(10.5, bold=True, color=GREEN_FG), fill=green_fill, align=Alignment(horizontal="left", vertical="center"),
    )
    ws1.row_dimensions[4].height = 24

    _write_header(ws1, 6, [
        "Rank", "District Code", "Regional District",
        "E1: Corporate Payroll (k FTE)", "E2: Micro-Enterprise (k FTE)", "E3: Public Core (k FTE)",
        "Total Conformed (k FTE)", "Fund Share (%)", "2027 Allocation (EUR M)",
        "Tier 1 Line", "Tier 2 Line", "2027 Grant Tier",
    ])
    for idx, r in enumerate(order):
        rr = 7 + idx
        rec = ds[r]
        tl = rec["grant_tier"]
        ws1.cell(row=rr, column=1, value=idx + 1)
        ws1.cell(row=rr, column=2, value=r)
        ws1.cell(row=rr, column=3, value=rec["district_name"])
        ws1.cell(row=rr, column=4, value=f"=Step1_Corporate_Payroll!C{rr}")
        ws1.cell(row=rr, column=5, value=f"=Step2_Micro_Survey_Bridge!E{rr}")
        ws1.cell(row=rr, column=6, value=f"=Step3_Public_Core_Register!D{rr}")
        ws1.cell(row=rr, column=7, value=f"=D{rr}+E{rr}+F{rr}")
        ws1.cell(row=rr, column=8, value=f"=G{rr}/$G$13")
        ws1.cell(row=rr, column=9, value=f"=Data_Controls_and_Inputs!$C$4*H{rr}")
        ws1.cell(row=rr, column=10, value="=Data_Controls_and_Inputs!$C$5")
        ws1.cell(row=rr, column=11, value="=Data_Controls_and_Inputs!$C$6")
        ws1.cell(row=rr, column=12, value=f'=IF(G{rr}>=J{rr},"TIER_1_EXPANSION",IF(G{rr}>=K{rr},"TIER_2_STANDARD","TIER_3_MAINTENANCE"))')

        fmts = ["0", None, None, "0.00", "0.00", "0.00", "0.00", "0.00%", "0.00", "0.00", "0.00", None]
        for ci in range(1, 13):
            cell = ws1.cell(row=rr, column=ci)
            cell.font = _font(9.5, bold=(ci in (2, 7, 9, 12)))
            cell.border = BOX
            if idx % 2 == 1:
                cell.fill = zebra_fill
            if fmts[ci - 1]:
                cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci in (1, 2, 12) else ("left" if ci == 3 else "right")), vertical="center")
        ct = ws1.cell(row=rr, column=12)
        if tl == "TIER_1_EXPANSION":
            ct.fill = green_fill; ct.font = _font(9.5, bold=True, color=GREEN_FG)
        elif tl == "TIER_2_STANDARD":
            ct.fill = amber_fill; ct.font = _font(9.5, bold=True, color=AMBER_FG)
        else:
            ct.fill = red_fill; ct.font = _font(9.5, bold=True, color=RED_FG)
        ws1.row_dimensions[rr].height = 21

    rtot = 13
    ws1.cell(row=rtot, column=1, value="ALL")
    ws1.cell(row=rtot, column=2, value="NATIONAL")
    ws1.cell(row=rtot, column=3, value="All Six Approved 2027 Finnish Districts")
    for ci, col_l, fmt in [(4, "D", "0.00"), (5, "E", "0.00"), (6, "F", "0.00"), (7, "G", "0.00"), (8, "H", "0.00%"), (9, "I", "0.00")]:
        c_cell = ws1.cell(row=rtot, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        c_cell.number_format = fmt
    ws1.cell(row=rtot, column=12, value='=COUNTIF(L7:L12,"TIER_1_EXPANSION")&" T1 / "&COUNTIF(L7:L12,"TIER_2_STANDARD")&" T2 / "&COUNTIF(L7:L12,"TIER_3_MAINTENANCE")&" T3"')
    for ci in range(1, 13):
        cell = ws1.cell(row=rtot, column=ci)
        cell.fill = ice_fill; cell.font = _font(9.5, bold=True, color=NAVY); cell.border = TOT_BORDER
        cell.alignment = Alignment(horizontal=("center" if ci in (1, 2, 12) else ("left" if ci == 3 else "right")), vertical="center")
    ws1.row_dimensions[rtot].height = 22

    chart = BarChart()
    chart.type = "col"; chart.style = 10
    chart.title = "Conformed 2027 Active Employment Base vs Statutory Tier Cutoffs (k FTE)"
    chart.y_axis.title = "Active Employment (k FTE)"; chart.x_axis.title = "Regional Statistical District"
    chart.add_data(Reference(ws1, min_col=7, max_col=7, min_row=6, max_row=12), titles_from_data=True)
    chart.add_data(Reference(ws1, min_col=10, max_col=11, min_row=6, max_row=12), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=2, min_row=7, max_row=12))
    chart.width = 21; chart.height = 11; chart.legend.position = "b"
    ws1.add_chart(chart, "B15")
    _set_widths(ws1, [7, 13, 24, 18, 18, 16, 18, 13, 18, 12, 12, 22])
    ws1.freeze_panes = "D7"

    # SHEET 2: Step1_Corporate_Payroll
    ws2 = wb.create_sheet("Step1_Corporate_Payroll")
    _setup_sheet(ws2, "Independent Step 1: Corporate Payroll Physical-Workplace Employment E1", "Verified reconciliation shares + fractional-logit HQ concentration and active-branch floor weighting (excluding CLOSED sites)")
    _write_header(ws2, 6, [
        "Rank", "District Code", "Conformed E1 (k FTE)", "Band Low", "Band High",
        "Equal All Sites (k FTE)", "Raw Filing Dist (k FTE)", "Equal Active Sites (k FTE)", "Drop Bureau (k FTE)",
    ])
    p1 = fp["s1"]
    for idx, r in enumerate(order):
        rr = 7 + idx; rec = ds[r]; lo, hi = rec["e1_band"]
        vals = [idx + 1, r, rec["e1_corp_k"], lo, hi, rec["hist_rigorous_e1_k"], rec["hist_direct_e1_k"], rec["hist_ofs_e1_k"], rec["hist_over_e1_k"]]
        fmts = ["0", None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            cell = ws2.cell(row=rr, column=ci, value=v); cell.font = _font(9.5, bold=(ci in (2, 3))); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws2.row_dimensions[rr].height = 20
    ws2.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(3, "C"), (6, "F"), (7, "G"), (8, "H"), (9, "I")]:
        c = ws2.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)"); c.number_format = "0.00"
    ws2.cell(row=13, column=4, value=fig["step_bands"]["S1"]["NATIONAL_TOTAL"][0]).number_format = "0.00"
    ws2.cell(row=13, column=5, value=fig["step_bands"]["S1"]["NATIONAL_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 10):
        c = ws2.cell(row=13, column=ci); c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER
    _write_header(ws2, 16, ["Estimated Step 1 Model Parameter", "Value", "Notes"], start_col=2)
    for i, (k, v, n) in enumerate([
        ("Fractional Logit HQ Intercept (b0)", p1["b0_hq"], f"Calibrated on {p1['n_recon_firms']} reconciled multi-site employers"),
        ("Log Active Branch Count Slope (b1)", p1["b1_log_nbr"], "Nonlinear HQ share decline as active branch network grows"),
        ("Services/Tech Sector Shift (b2)", p1["b2_tech"], "Higher HQ headcount concentration in SERVICES_TECH"),
        ("Forestry/Industry Sector Shift (b3)", p1["b3_forest"], "More distributed branch headcount in FOREST_IND"),
        ("Active Branch Floor-Area Elasticity (gamma)", p1["gamma_floor"], f"Estimated within-firm log-FTE on log-floor; {p1['n_closed_sites']:,} CLOSED sites excluded"),
        ("F1 Out-of-Sample Held-Out Site FTE RMSE", fal["f1"]["golden"], f"Equal-All={fal['f1']['rigorous']:.2f}, Raw-Billing={fal['f1']['direct']:.2f}"),
    ]):
        rr = 17 + i
        ws2.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws2.cell(row=rr, column=3, value=v).number_format = "0.000"
        ws2.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws2.cell(row=rr, column=ci).border = BOX
    _set_widths(ws2, [7, 38, 19, 13, 13, 19, 19, 20, 17])

    # SHEET 3: Step2_Micro_Survey_Bridge
    ws3 = wb.create_sheet("Step2_Micro_Survey_Bridge")
    _setup_sheet(ws3, "Independent Step 2: Micro-Enterprise Survey Redesign Bridge E2", "Poisson log-rate bridge harmonizing WEB_FIRST_1WK mode x stratum drop and W1-W5 rotation fatigue to Wave-1 CAPI_4WK")
    _write_header(ws3, 6, [
        "Rank", "District Code", "2027 Metro HH (k)", "2027 Rural HH (k)",
        "Harmonized E2 (k FTE)", "Band Low", "Band High",
        "Pooled Nat Bridge (k)", "Raw 2026 Web (k)", "Pre-2024 CAPI (k)",
    ])
    p2 = fp["s2"]
    for idx, r in enumerate(order):
        rr = 7 + idx; rec = ds[r]; lo, hi = rec["e2_band"]
        vals = [idx + 1, r, rec["hh_metro_k"], rec["hh_rural_k"], rec["e2_micro_k"], lo, hi, rec["hist_rigorous_e2_k"], rec["hist_direct_e2_k"], rec["hist_ofs_e2_k"]]
        fmts = ["0", None, "0.0", "0.0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            cell = ws3.cell(row=rr, column=ci, value=v); cell.font = _font(9.5, bold=(ci in (2, 5))); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws3.row_dimensions[rr].height = 20
    ws3.cell(row=13, column=2, value="TOTAL")
    for ci, col_l, fmt in [(3, "C", "0.0"), (4, "D", "0.0"), (5, "E", "0.00"), (8, "H", "0.00"), (9, "I", "0.00"), (10, "J", "0.00")]:
        c = ws3.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)"); c.number_format = fmt
    ws3.cell(row=13, column=6, value=fig["step_bands"]["S2"]["NATIONAL_TOTAL"][0]).number_format = "0.00"
    ws3.cell(row=13, column=7, value=fig["step_bands"]["S2"]["NATIONAL_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 11):
        c = ws3.cell(row=13, column=ci); c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER
    _write_header(ws3, 16, ["Estimated Step 2 Survey Bridge Parameter", "Value", "Notes"], start_col=2)
    for i, (k, v, n) in enumerate([
        ("WEB_FIRST vs CAPI Mode Multiplier (METRO_CORE)", p2["mode_metro"], "Small mode attenuation in dense urban segments"),
        ("WEB_FIRST vs CAPI Mode Multiplier (REGIONAL_RURAL)", p2["mode_rural"], "Severe rural web drop depressing POHJ-OUL and LAPL-ROV"),
        ("WEB_FIRST Wave-5 vs Wave-1 Multiplier", p2["web_w5"], f"W2={p2['web_w2']:.3f}, W3={p2['web_w3']:.3f}, W4={p2['web_w4']:.3f}, W5={p2['web_w5']:.3f}"),
        ("Pooled National Overlap Scalar (Biased Shortcut)", p2["pooled_nat_scalar"], "Over-inflates metro UUSI-HEL while under-correcting rural POHJ-OUL"),
        ("F2 2025Q3-Q4 Parallel CAPI Cell RMSE (per 1k HH)", fal["f2"]["golden"], f"Pooled-Bridge={fal['f2']['rigorous']:.2f}, Raw-Web={fal['f2']['direct']:.2f}"),
    ]):
        rr = 17 + i
        ws3.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws3.cell(row=rr, column=3, value=v).number_format = "0.000"
        ws3.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws3.cell(row=rr, column=ci).border = BOX
    _set_widths(ws3, [7, 42, 16, 16, 19, 12, 12, 19, 16, 16])

    # SHEET 4: Step3_Public_Core_Register (live SUMIFS from 24-cell Treasury x e-HR table!)
    ws4 = wb.create_sheet("Step3_Public_Core_Register")
    _setup_sheet(ws4, "Independent Step 3: Two-Source Cell-Stratified Public Core Employment E3", "Complete 2026 Municipal Treasury (district x institution_group) levels x cell-stratified e-HR core-statutory shares")
    _write_header(ws4, 6, [
        "Rank", "District Code", "Treasury Total 2026 (k)", "Stratified E3 (k FTE)", "Band Low", "Band High",
        "Regional Pooled Share (k)", "Raw Partial e-HR (k)", "National Pooled (k)",
    ])
    for idx, r in enumerate(order):
        rr = 7 + idx; rec = ds[r]; lo, hi = rec["e3_band"]
        vals = [
            idx + 1, r, f"=SUMIF($B$17:$B$40,B{rr},$D$17:$D$40)",
            f"=SUMIF($B$17:$B$40,B{rr},$F$17:$F$40)", lo, hi,
            rec["hist_rigorous_e3_k"], rec["hist_direct_e3_k"], rec["hist_ofs_e3_k"],
        ]
        fmts = ["0", None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            cell = ws4.cell(row=rr, column=ci, value=v); cell.font = _font(9.5, bold=(ci in (2, 4))); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws4.row_dimensions[rr].height = 20
    ws4.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(3, "C"), (4, "D"), (7, "G"), (8, "H"), (9, "I")]:
        c = ws4.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)"); c.number_format = "0.00"
    ws4.cell(row=13, column=5, value=fig["step_bands"]["S3"]["NATIONAL_TOTAL"][0]).number_format = "0.00"
    ws4.cell(row=13, column=6, value=fig["step_bands"]["S3"]["NATIONAL_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 10):
        c = ws4.cell(row=13, column=ci); c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws4, 16, ["District", "Institution Group", "Treasury 2026 Level (k FTE)", "e-HR 2026 Core Share", "Core-Statutory FTE (k)"], start_col=2)
    cell_tbl = fig["s3_cell_table"]
    cr = 17
    for r in order:
        for g in INST_GROUPS:
            cd = cell_tbl[f"{r}__{g}"]
            ws4.cell(row=cr, column=2, value=r).alignment = Alignment(horizontal="center")
            ws4.cell(row=cr, column=3, value=g)
            c_l = ws4.cell(row=cr, column=4, value=cd["L_2026_k"]); c_l.number_format = "0.000"
            c_p = ws4.cell(row=cr, column=5, value=cd["p_core_2026"]); c_p.number_format = "0.00%"
            c_e = ws4.cell(row=cr, column=6, value=f"=D{cr}*E{cr}"); c_e.number_format = "0.000"
            for ci in range(2, 7):
                ws4.cell(row=cr, column=ci).font = _font(9.0); ws4.cell(row=cr, column=ci).border = BOX
                if cr % 2 == 0: ws4.cell(row=cr, column=ci).fill = zebra_fill
            ws4.row_dimensions[cr].height = 18
            cr += 1
    _set_widths(ws4, [7, 15, 24, 24, 20, 22, 22, 18, 18])

    # SHEET 5: Variant_Battery
    ws5 = wb.create_sheet("Variant_Battery")
    _setup_sheet(ws5, f"Cross-Specification Variant Battery ({len(vr)} Variants; {cart['n_combos']:,} Cartesian Combos, {cart['n_flips']} Flips)", f"Minimum Cartesian margin across all {cart['n_combos']:,} combinations: {cart['min_margin_k']:.3f} k FTE")
    _write_header(ws5, 5, ["Step", "Variant Name", "PIRK-TAM", "POHJ-OUL", "KESK-JYV", "LAPL-ROV", "UUSI-HEL", "VARS-TUR", "Min Margin (k)", "All 6 Tiers Match?"])
    for ri, (vn, vv) in enumerate(vr.items(), start=6):
        tm = vv["tot"]
        vals = [vv["step"], vn, tm["PIRK-TAM"], tm["POHJ-OUL"], tm["KESK-JYV"], tm["LAPL-ROV"], tm["UUSI-HEL"], tm["VARS-TUR"], vv["min_clearance_k"], "MATCH" if vv["tiers"] == fig["call_tiers"] else "FLIP"]
        for ci, v in enumerate(vals, start=1):
            c = ws5.cell(row=ri, column=ci, value=v); c.font = _font(9.0, bold=(vn == "V_JOINT_robust")); c.border = BOX
            if ri % 2 == 1: c.fill = zebra_fill
            if 3 <= ci <= 9: c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci <= 2 else ("center" if ci == 10 else "right")), vertical="center")
        ws5.row_dimensions[ri].height = 18
    _set_widths(ws5, [9, 25, 12, 12, 12, 12, 12, 12, 14, 16])
    ws5.freeze_panes = "C6"

    # SHEET 6: Falsification_and_Routes
    ws6 = wb.create_sheet("Falsification_and_Routes")
    min_c = min(fal["composite"]["rigorous"], fal["composite"]["ofs"], fal["composite"]["over"])
    max_c = max(fal["composite"]["direct"], fal["composite"]["rigorous"], fal["composite"]["ofs"], fal["composite"]["over"])
    _setup_sheet(ws6, "Out-of-Sample Historical Falsification (F1-F3) and Stump Lattice", f"Native-unit out-of-sample checks reject every hurried or over-simplified rival by {min_c:.2f}x to {max_c:.2f}x")
    _write_header(ws6, 5, ["Estimator Family", "F1 Site RMSE (FTE)", "F2 Bridge RMSE (/1k)", "F3 Core RMSE (pp)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio"])
    for idx, (lbl, k) in enumerate([
        ("Golden (Workplace QMLE + Stratum-Wave Bridge + Cell Strat)", "golden"),
        ("Standard Rigorous (Equal-All + Pooled Bridge + Regional Pool)", "rigorous"),
        ("Direct Naive (Raw Billing + Raw 2026 Web + Raw e-HR)", "direct"),
        ("One-Fact Shortcuts (Equal-Active + Pre-2024 + Nat Pool)", "ofs"),
        ("Over-Corrections (Drop Bureau + Rural-W5 + Onboard Extrap)", "over"),
    ]):
        r = 6 + idx
        ws6.cell(row=r, column=1, value=lbl)
        ws6.cell(row=r, column=2, value=fal["f1"][k])
        ws6.cell(row=r, column=3, value=fal["f2"][k])
        ws6.cell(row=r, column=4, value=fal["f3"][k])
        ws6.cell(row=r, column=5, value=f"=B{r}/$B$6")
        ws6.cell(row=r, column=6, value=f"=C{r}/$C$6")
        ws6.cell(row=r, column=7, value=f"=D{r}/$D$6")
        ws6.cell(row=r, column=8, value=f"=AVERAGE(E{r}:G{r})")
        for ci in range(1, 9):
            c = ws6.cell(row=r, column=ci); c.font = _font(9.5, bold=(idx == 0 or ci == 8)); c.border = BOX
            if idx == 0: c.fill = green_fill
            elif idx % 2 == 1: c.fill = zebra_fill
            if ci in (2, 3, 4): c.number_format = "0.000"
            elif ci >= 5: c.number_format = '0.00"x"'
            c.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[r].height = 20
    _write_header(ws6, 13, ["Stump Lattice Drop", "PIRK", "POHJ", "KESK", "LAPL", "UUSI", "VARS", "T1 / T2 / T3"])
    for idx, (lk, lv) in enumerate(lat.items()):
        r = 14 + idx; tm = lv["tot"]; td = lv["tiers"]
        cs = f"{sum(v=='TIER_1_EXPANSION' for v in td.values())} / {sum(v=='TIER_2_STANDARD' for v in td.values())} / {sum(v=='TIER_3_MAINTENANCE' for v in td.values())}"
        vals = [lk, tm["PIRK-TAM"], tm["POHJ-OUL"], tm["KESK-JYV"], tm["LAPL-ROV"], tm["UUSI-HEL"], tm["VARS-TUR"], cs]
        for ci, v in enumerate(vals, start=1):
            c = ws6.cell(row=r, column=ci, value=v); c.font = _font(9.0, bold=(lk == "none")); c.border = BOX
            if lk == "none": c.fill = green_fill
            elif idx % 2 == 1: c.fill = zebra_fill
            if 2 <= ci <= 7: c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci == 1 else ("center" if ci == 8 else "right")), vertical="center")
        ws6.row_dimensions[r].height = 19
    _set_widths(ws6, [48, 15, 16, 15, 11, 11, 11, 18])

    # SHEET 7: Data_Controls_and_Inputs
    ws7 = wb.create_sheet("Data_Controls_and_Inputs")
    _setup_sheet(ws7, "Statutory Fund Parameters and Register Controls", "All inputs read directly from target/ archives as of 31 December 2026")
    _write_header(ws7, 3, ["Statutory / Control Parameter", "Symbol", "Value", "Source Document"])
    for idx, (k, sym, v, src) in enumerate([
        ("2027 Municipal Register Equalization Fund (EUR M)", "FUND_EUR_M", fig["fund_eur_m"], "FMSRO_Register_Equalization_Standard_2027.pdf Sec 1.1"),
        ("Tier 1 Expansion Cutoff (inclusive, k FTE)", "LINE_T1", fig["line_t1_k"], "FMSRO_Register_Equalization_Standard_2027.pdf Sec 1.1"),
        ("Tier 2 Standard Cutoff (inclusive, k FTE)", "LINE_T2", fig["line_t2_k"], "FMSRO_Register_Equalization_Standard_2027.pdf Sec 1.1"),
        ("Active APPROVED_2027 Districts (DRAFT_2026 dropped)", "N_DIST", ctrl["active_districts"], f"Dropped {ctrl['drafts_dropped_plan']} plan + {ctrl['drafts_dropped_hh']} frame drafts"),
        ("Step 1 Clean Corporate Payroll Filings (Dups Dropped)", "S1_PAY", ctrl["s1_payroll_clean"], f"Dropped {ctrl['s1_payroll_dups']} payroll + {ctrl['s1_sites_dups']} site dups; {ctrl['s1_employers']:,} employers"),
        ("Step 2 Clean Micro-Enterprise EA Segments (Dups Dropped)", "S2_SEG", ctrl["s2_clean_rows"], f"Dropped {ctrl['s2_dups_dropped']} dups; mapped {ctrl['s2_legacy_mapped']:,} legacy FI-D1..D6 codes"),
        ("Step 3 Clean Public e-HR Sub-Register Rows (Dups Dropped)", "S3_EHR", ctrl["s3_clean_rows"], f"Dropped {ctrl['s3_dups_dropped']} dups; paired with {ctrl['s3_frame_rows']} complete Treasury cells"),
    ]):
        r = 4 + idx
        for ci, val in enumerate([k, sym, v, src], start=1):
            c = ws7.cell(row=r, column=ci, value=val); c.font = _font(9.5, bold=(ci == 3)); c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if ci == 3 and isinstance(val, float): c.number_format = "0.00"
            elif ci == 3 and isinstance(val, int): c.number_format = "#,##0"
            c.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[r].height = 19
    _set_widths(ws7, [48, 15, 16, 58])

    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Samu Ikonen",
        last_by="Liisa Niskanen",
        created="2026-12-31T08:40:00Z",
        modified="2026-12-31T13:18:00Z",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    _write_csv(fig)
    _write_xlsx(fig)
    postprocess.own_mtimes(GOLDEN_DIR, {CSV_NAME: dt.datetime(2026, 12, 31, 12, 48, 22, tzinfo=HELSINKI)})
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Helsinki")
    print(f"Built golden deliverables in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
