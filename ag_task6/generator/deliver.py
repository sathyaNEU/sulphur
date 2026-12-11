#!/usr/bin/env python3
"""Build golden deliverable for ag_task6 v2:
  treb_2027_cluster_renewal_model.xlsx (linked 7-tab formula workbook + comparison bar chart)
Normalized via postprocess.normalize_ooxml with distinct Europe/Oslo timestamp <= 2026-12-31.
"""
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

ORG = "Trondelag Regional Enterprise Board"
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "treb_2027_cluster_renewal_model.xlsx"

NAVY = "1A365D"
SLATE = "334E68"
ICE = "EBF2F7"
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


def _write_xlsx(fig):
    wb = openpyxl.Workbook()
    order = fig["ranked_clusters"]
    cls = fig["clusters"]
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

    # SHEET 1: Renewal_Summary
    ws1 = wb.active
    ws1.title = "Renewal_Summary"
    _setup_sheet(
        ws1,
        "Trondelag Regional Enterprise Board 2027 Cluster Renewal Classifications",
        "As of 31 December 2026 | Policy TREB-POL-2027 | Full Renewal >= NOK 44.00M/yr | Transition >= NOK 28.00M/yr | Sunset < NOK 28.00M/yr",
    )
    _style_merged(
        ws1, 4, 1, 11,
        f"BOARD CALL: FULL RENEWAL {', '.join(fig['call_full_renewal'])}  |  TRANSITION {', '.join(fig['call_transition'])}  |  SUNSET {', '.join(fig['call_sunset'])}",
        _font(10.5, bold=True, color=GREEN_FG), fill=green_fill, align=Alignment(horizontal="left", vertical="center"),
    )
    ws1.row_dimensions[4].height = 24

    _write_header(ws1, 6, [
        "Rank", "Cluster Code", "Regional Enterprise Cluster",
        "Step 1: Grant VA (NOK M/yr)", "Step 2: Stabilization VA (NOK M/yr)",
        "Step 3: Net Voucher VA (NOK M/yr)", "Total Causal VA (NOK M/yr)",
        "Full Renewal Line", "Transition Line", "2027 Renewal Tier", "Primary Identification Driver",
    ])
    drivers = {
        "ORDA-MET": f"High capital intensity ({cls['ORDA-MET']['s2_mean_cap_int']:.2f}) delivers strong causal stabilization lift (+{cls['ORDA-MET']['s2_stab_m']:.2f}M)",
        "STEI-AGR": f"{cls['STEI-AGR']['s1_micro_firms']} MICRO_LOCAL firms capture high SME modernization grant CATE (+{cls['STEI-AGR']['s1_grant_m']:.2f}M)",
        "TROND-MAR": f"Export-oriented maritime share ({int(round(100*cls['TROND-MAR']['s3_local_share']))}% local) retains net voucher sales (+{cls['TROND-MAR']['s3_voucher_m']:.2f}M)",
        "VERD-FAB": f"{cls['VERD-FAB']['s1_large_firms']} LARGE_EXPORTER 2027 firms lower grant lift to {cls['VERD-FAB']['s1_grant_m']:.2f}M -> Transition",
        "STJO-LOG": f"Low capital intensity ({cls['STJO-LOG']['s2_mean_cap_int']:.2f}) cuts true stabilization lift to {cls['STJO-LOG']['s2_stab_m']:.2f}M once dip RTM removed",
        "NAMS-FOR": f"{int(round(100*cls['NAMS-FOR']['s3_local_share']))}% local timber share cannibalizes voucher gain -> Sunset ({cls['NAMS-FOR']['total_causal_va_m']:.2f}M)",
    }

    for idx, c in enumerate(order):
        r = 7 + idx
        rec = cls[c]
        tl = rec["renewal_tier"]
        ws1.cell(row=r, column=1, value=idx + 1)
        ws1.cell(row=r, column=2, value=c)
        ws1.cell(row=r, column=3, value=rec["cluster_name"])
        ws1.cell(row=r, column=4, value=f"=Step1_Grant_CATE!F{r}")
        ws1.cell(row=r, column=5, value=f"=Step2_Stabilization_RD!E{r}")
        ws1.cell(row=r, column=6, value=f"=Step3_Voucher_Catchment!E{r}")
        ws1.cell(row=r, column=7, value=f"=D{r}+E{r}+F{r}")
        ws1.cell(row=r, column=8, value="=Data_Controls_and_Inputs!$C$4")
        ws1.cell(row=r, column=9, value="=Data_Controls_and_Inputs!$C$5")
        ws1.cell(row=r, column=10, value=f'=IF(G{r}>=H{r},"FULL_RENEWAL",IF(G{r}>=I{r},"TRANSITION","SUNSET"))')
        ws1.cell(row=r, column=11, value=drivers[c])

        fmts = ["0", None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", None, None]
        for ci in range(1, 12):
            cell = ws1.cell(row=r, column=ci)
            cell.font = _font(9.5, bold=(ci in (2, 7, 10)))
            cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci in (1, 2, 10) else ("left" if ci in (3, 11) else "right")), vertical="center")
        ct = ws1.cell(row=r, column=10)
        if tl == "FULL_RENEWAL": ct.fill = green_fill; ct.font = _font(9.5, bold=True, color=GREEN_FG)
        elif tl == "TRANSITION": ct.fill = amber_fill; ct.font = _font(9.5, bold=True, color=AMBER_FG)
        else: ct.fill = red_fill; ct.font = _font(9.5, bold=True, color=RED_FG)
        ws1.row_dimensions[r].height = 22

    r_tot = 13
    ws1.cell(row=r_tot, column=1, value="ALL")
    ws1.cell(row=r_tot, column=2, value="PORTFOLIO")
    ws1.cell(row=r_tot, column=3, value="All Six Proposed 2027 Trondelag Clusters")
    for ci, col_l in [(4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        c_cell = ws1.cell(row=r_tot, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        c_cell.number_format = "0.00"
    ws1.cell(row=r_tot, column=10, value='=COUNTIF(J7:J12,"FULL_RENEWAL")&" Full / "&COUNTIF(J7:J12,"TRANSITION")&" Trans / "&COUNTIF(J7:J12,"SUNSET")&" Sun"')
    ws1.cell(row=r_tot, column=11, value="Six-cluster portfolio sums linked from Steps 1-3")
    for ci in range(1, 12):
        cell = ws1.cell(row=r_tot, column=ci)
        cell.fill = ice_fill; cell.font = _font(9.5, bold=True, color=NAVY); cell.border = TOT_BORDER
        cell.alignment = Alignment(horizontal=("center" if ci in (1, 2, 10) else ("left" if ci in (3, 11) else "right")), vertical="center")
    ws1.row_dimensions[r_tot].height = 22

    chart = BarChart()
    chart.type = "col"; chart.style = 10
    chart.title = "Projected 2027 Net Causal Regional Value-Added vs Policy Thresholds"
    chart.y_axis.title = "NOK Millions / Year"; chart.x_axis.title = "Regional Cluster"
    chart.add_data(Reference(ws1, min_col=7, max_col=9, min_row=6, max_row=12), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=2, min_row=7, max_row=12))
    chart.width = 21; chart.height = 11; chart.legend.position = "b"
    ws1.add_chart(chart, "B15")
    _set_widths(ws1, [7, 13, 40, 17, 18, 17, 18, 14, 14, 18, 52])
    ws1.freeze_panes = "D7"

    # SHEET 2: Step1_Grant_CATE
    ws2 = wb.create_sheet("Step1_Grant_CATE")
    _setup_sheet(ws2, "Independent Step 1: Stratified-Odds SME Modernization Grant Causal VA", "Lin covariate-interacted tier CATEs post-stratified to 2027 cluster firm-size schedules")
    _write_header(ws2, 6, [
        "Rank", "Cluster Code", "MICRO_LOCAL Firms", "MID_DOMESTIC Firms", "LARGE_EXPORTER Firms",
        "2027 Grant VA (NOK M/yr)", "Band Low", "Band High", "Tier-FE OLS (NOK M/yr)", "Raw Diff (NOK M/yr)", "Pooled IPW (NOK M/yr)",
    ])
    p1 = fp["s1"]
    for idx, c in enumerate(order):
        r = 7 + idx; rec = cls[c]; lo, hi = rec["s1_band"]
        vals = [
            idx + 1, c, rec["s1_micro_firms"], rec["s1_mid_firms"], rec["s1_large_firms"],
            f"=(C{r}*$C$17+D{r}*$C$18+E{r}*$C$19)/1000", lo, hi,
            rec["hist_rigorous_s1_m"], rec["hist_direct_s1_m"], rec["hist_ofs_s1_m"],
        ]
        fmts = ["0", None, "#,##0", "#,##0", "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            cell = ws2.cell(row=r, column=ci, value=v); cell.font = _font(9.5, bold=(ci in (2, 6))); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws2.row_dimensions[r].height = 20
    ws2.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (9, "I"), (10, "J"), (11, "K")]:
        cell = ws2.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        cell.number_format = "#,##0" if ci <= 5 else "0.00"
    for ci in range(1, 12):
        cell = ws2.cell(row=13, column=ci); cell.fill = ice_fill; cell.font = _font(9.5, bold=True, color=NAVY); cell.border = TOT_BORDER
    _write_header(ws2, 16, ["Estimated Step 1 Tier Parameter", "Value", "Notes"], start_col=2)
    for i, (k, v, n) in enumerate([
        ("MICRO_LOCAL CATE (kNOK/firm/yr)", p1["tau_micro_knok"], f"Observed lottery odds {p1['obs_odds_micro_pct']:.1f}%"),
        ("MID_DOMESTIC CATE (kNOK/firm/yr)", p1["tau_mid_knok"], f"Observed lottery odds {p1['obs_odds_mid_pct']:.1f}%"),
        ("LARGE_EXPORTER CATE (kNOK/firm/yr)", p1["tau_large_knok"], f"Observed lottery odds {p1['obs_odds_large_pct']:.1f}%"),
        ("Angrist Tier-FE OLS Biased Slope (kNOK/firm/yr)", p1["tau_fe_angrist_knok"], "Variance-weighted by p(1-p); misses VERD-FAB & STEI-AGR"),
        ("F1 Out-of-Time 2026 Tier Lift MAE (kNOK)", fal["f1"]["golden"], f"FE-OLS={fal['f1']['rigorous']:.2f}, Raw={fal['f1']['direct']:.2f}"),
    ]):
        rr = 17 + i
        ws2.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws2.cell(row=rr, column=3, value=v).number_format = "0.000"
        ws2.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws2.cell(row=rr, column=ci).border = BOX
    _set_widths(ws2, [7, 38, 17, 17, 19, 18, 12, 12, 17, 16, 17])

    # SHEET 3: Step2_Stabilization_RD
    ws3 = wb.create_sheet("Step2_Stabilization_RD")
    _setup_sheet(ws3, "Independent Step 2: Distress Stabilization Credit Causal VA", "Local-linear triangular RD (bw=0.14) with pre-dip controls interacted with firm capital intensity")
    _write_header(ws3, 6, [
        "Rank", "Cluster Code", "2027 Eligible Firms", "Mean Capital Intensity",
        "2027 Stabilization VA (NOK M/yr)", "Band Low", "Band High", "TWFE DiD (NOK M/yr)", "Before-After (NOK M/yr)", "Pooled RD (NOK M/yr)",
    ])
    p2 = fp["s2"]
    for idx, c in enumerate(order):
        r = 7 + idx; rec = cls[c]; lo, hi = rec["s2_band"]
        vals = [
            idx + 1, c, rec["s2_firms_2027"], rec["s2_mean_cap_int"],
            f"=4*C{r}*($C$17+$C$18*D{r})/1000", lo, hi,
            rec["hist_rigorous_s2_m"], rec["hist_direct_s2_m"], rec["hist_ofs_s2_m"],
        ]
        fmts = ["0", None, "#,##0", "0.000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            cell = ws3.cell(row=r, column=ci, value=v); cell.font = _font(9.5, bold=(ci in (2, 5))); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws3.row_dimensions[r].height = 20
    ws3.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(3, "C"), (5, "E"), (8, "H"), (9, "I"), (10, "J")]:
        cell = ws3.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        cell.number_format = "#,##0" if ci == 3 else "0.00"
    for ci in range(1, 11):
        cell = ws3.cell(row=13, column=ci); cell.fill = ice_fill; cell.font = _font(9.5, bold=True, color=NAVY); cell.border = TOT_BORDER
    _write_header(ws3, 16, ["Estimated Step 2 RD Parameter", "Value", "Notes"], start_col=2)
    for i, (k, v, n) in enumerate([
        ("Cutoff RD Base Quarterly Lift b0 (kNOK/qtr)", p2["rd_b0_q"], "At zero capital intensity (low-cap STJO-LOG near floor)"),
        ("Cutoff RD Capital-Intensity Slope b1 (kNOK/qtr)", p2["rd_b1_q"], "Strong structural lift in high-cap ORDA-MET"),
        ("TWFE DiD Biased Base Intercept (kNOK/qtr)", p2["did_b0_q"], "Absorbs AR(1) Ashenfelter-dip mean-reversion"),
        ("Pooled Cutoff RD Effect (kNOK/qtr)", p2["rd_pool_q"], "Omits capital-intensity slope; crushes ORDA-MET"),
        ("F2 Out-of-Time 2026-H1 Cutoff Quartile MAE (kNOK/qtr)", fal["f2"]["golden"], f"DiD={fal['f2']['rigorous']:.2f}, BA={fal['f2']['direct']:.2f}"),
    ]):
        rr = 17 + i
        ws3.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws3.cell(row=rr, column=3, value=v).number_format = "0.000"
        ws3.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws3.cell(row=rr, column=ci).border = BOX
    _set_widths(ws3, [7, 38, 17, 18, 20, 12, 12, 17, 17, 16])

    # SHEET 4: Step3_Voucher_Catchment
    ws4 = wb.create_sheet("Step3_Voucher_Catchment")
    _setup_sheet(ws4, "Independent Step 3: Net Catchment Export-Voucher Regional Value-Added", "Unit linear-trend DiD against distant controls netting paired same-catchment competitor displacement")
    _write_header(ws4, 6, [
        "Rank", "Cluster Code", "2027 Voucher Estabs", "Local Market Share",
        "2027 Net Voucher VA (NOK M/yr)", "Band Low", "Band High",
        "Recipient Trend-DiD (NOK M/yr)", "Recipient TWFE (NOK M/yr)", "Flat 78% Haircut (NOK M/yr)",
    ])
    p3 = fp["s3"]
    for idx, c in enumerate(order):
        r = 7 + idx; rec = cls[c]; lo, hi = rec["s3_band"]
        vals = [
            idx + 1, c, rec["s3_estab_2027"], rec["s3_local_share"],
            f"=12*C{r}*($C$17-$C$18*D{r})/1000", lo, hi,
            rec["hist_rigorous_s3_m"], rec["hist_direct_s3_m"], rec["hist_over_s3_m"],
        ]
        fmts = ["0", None, "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            cell = ws4.cell(row=r, column=ci, value=v); cell.font = _font(9.5, bold=(ci in (2, 5))); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if fmts[ci - 1]: cell.number_format = fmts[ci - 1]
            cell.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws4.row_dimensions[r].height = 20
    ws4.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(3, "C"), (5, "E"), (8, "H"), (9, "I"), (10, "J")]:
        cell = ws4.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        cell.number_format = "#,##0" if ci == 3 else "0.00"
    ws4.cell(row=13, column=6, value=fig["step_bands"]["S3"]["PORTFOLIO_TOTAL"][0]).number_format = "0.00"
    ws4.cell(row=13, column=7, value=fig["step_bands"]["S3"]["PORTFOLIO_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 11):
        cell = ws4.cell(row=13, column=ci); cell.fill = ice_fill; cell.font = _font(9.5, bold=True, color=NAVY); cell.border = TOT_BORDER
    _write_header(ws4, 16, ["Estimated Step 3 Catchment Parameter", "Value", "Notes"], start_col=2)
    for i, (k, v, n) in enumerate([
        ("Gross Monthly Recipient Voucher Lift (kNOK/mo)", p3["gross_m_knok"], "Unit-trend DiD vs DISTANT_CONTROL"),
        ("Same-Catchment Cannibalization Slope (kNOK/mo per unit local share)", p3["cannib_slope_m_knok"], f"Implied displacement beta = {p3['cannib_beta']:.3f}"),
        ("F3 Out-of-Time 2026 Competitor Displacement MAE (kNOK/mo)", fal["f3"]["golden"], f"Recip-Only={fal['f3']['rigorous']:.2f}, Flat-78%={fal['f3']['over']:.2f}"),
    ]):
        rr = 17 + i
        ws4.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws4.cell(row=rr, column=3, value=v).number_format = "0.000"
        ws4.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws4.cell(row=rr, column=ci).border = BOX
    _set_widths(ws4, [7, 38, 17, 17, 20, 12, 12, 19, 18, 18])

    # SHEET 5: Variant_Battery
    ws5 = wb.create_sheet("Variant_Battery")
    _setup_sheet(ws5, f"Cross-Specification Variant Battery ({len(vr)} Variants; {cart['n_combos']:,} Cartesian Combos, {cart['n_flips']} Flips)", f"Minimum Cartesian margin across all {cart['n_combos']:,} combinations: NOK {cart['min_margin_m']:.2f}M/yr")
    _write_header(ws5, 5, ["Step", "Variant Name", "ORDA-MET", "STEI-AGR", "TROND-MAR", "VERD-FAB", "STJO-LOG", "NAMS-FOR", "Min Margin (M)", "All 6 Tiers Match?"])
    for ri, (vn, vv) in enumerate(vr.items(), start=6):
        nm = vv["net"]
        vals = [vv["step"], vn, nm["ORDA-MET"], nm["STEI-AGR"], nm["TROND-MAR"], nm["VERD-FAB"], nm["STJO-LOG"], nm["NAMS-FOR"], vv["min_clearance_m"], "MATCH" if vv["tiers"] == fig["call_tiers"] else "FLIP"]
        for ci, v in enumerate(vals, start=1):
            cell = ws5.cell(row=ri, column=ci, value=v); cell.font = _font(9.0, bold=(vn == "V_JOINT_robust")); cell.border = BOX
            if ri % 2 == 1: cell.fill = zebra_fill
            if 3 <= ci <= 9: cell.number_format = "0.00"
            cell.alignment = Alignment(horizontal=("left" if ci <= 2 else ("center" if ci == 10 else "right")), vertical="center")
        ws5.row_dimensions[ri].height = 18
    _set_widths(ws5, [9, 24, 12, 12, 12, 12, 12, 12, 14, 16])
    ws5.freeze_panes = "C6"

    # SHEET 6: Falsification_and_Routes
    ws6 = wb.create_sheet("Falsification_and_Routes")
    min_comp = min(fal["composite"]["rigorous"], fal["composite"]["ofs"], fal["composite"]["over"])
    max_comp = max(fal["composite"]["direct"], fal["composite"]["rigorous"], fal["composite"]["ofs"], fal["composite"]["over"])
    _setup_sheet(ws6, "Out-of-Time Historical Falsification (F1-F3) and Stump Lattice", f"Native-unit historical checks reject every hurried or over-simplified rival by {min_comp:.2f}x to {max_comp:.2f}x")
    _write_header(ws6, 5, ["Estimator Family", "F1 Grant Tiers (kNOK)", "F2 Cutoff RD (kNOK/q)", "F3 Competitor Drop (kNOK/m)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio"])
    for idx, (lbl, k) in enumerate([
        ("Golden (Stratified CATE + Cutoff RD + Catchment Trend-DiD)", "golden"),
        ("Standard Rigorous (Tier-FE OLS + TWFE DiD + Recip Trend-DiD)", "rigorous"),
        ("Direct Naive (Raw Diff + Before-After + Recip TWFE)", "direct"),
        ("One-Fact Shortcuts (Pooled IPW + Pooled RD + Flat 48%)", "ofs"),
        ("Over-Corrections (Uniform Low + Near-Zero + Flat 78%)", "over"),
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
            cell = ws6.cell(row=r, column=ci); cell.font = _font(9.5, bold=(idx == 0 or ci == 8)); cell.border = BOX
            if idx == 0: cell.fill = green_fill
            elif idx % 2 == 1: cell.fill = zebra_fill
            if ci in (2, 3, 4): cell.number_format = "0.000"
            elif ci >= 5: cell.number_format = '0.00"x"'
            cell.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[r].height = 20
    _write_header(ws6, 13, ["Stump Lattice Drop", "ORDA", "STEI", "TROND", "VERD", "STJO", "NAMS", "Full / Trans / Sun"])
    for idx, (lk, lv) in enumerate(lat.items()):
        r = 14 + idx; nm = lv["net"]; td = lv["tiers"]
        cnt_s = f"{sum(v=='FULL_RENEWAL' for v in td.values())} / {sum(v=='TRANSITION' for v in td.values())} / {sum(v=='SUNSET' for v in td.values())}"
        vals = [lk, nm["ORDA-MET"], nm["STEI-AGR"], nm["TROND-MAR"], nm["VERD-FAB"], nm["STJO-LOG"], nm["NAMS-FOR"], cnt_s]
        for ci, v in enumerate(vals, start=1):
            cell = ws6.cell(row=r, column=ci, value=v); cell.font = _font(9.0, bold=(lk == "none")); cell.border = BOX
            if lk == "none": cell.fill = green_fill
            elif idx % 2 == 1: cell.fill = zebra_fill
            if 2 <= ci <= 7: cell.number_format = "0.00"
            cell.alignment = Alignment(horizontal=("left" if ci == 1 else ("center" if ci == 8 else "right")), vertical="center")
        ws6.row_dimensions[r].height = 19
    _set_widths(ws6, [48, 14, 14, 15, 11, 11, 11, 20])

    # SHEET 7: Data_Controls_and_Inputs
    ws7 = wb.create_sheet("Data_Controls_and_Inputs")
    _setup_sheet(ws7, "Policy Thresholds and Data Reconciliation Controls", "All inputs read directly from target/ archives as of 31 December 2026")
    _write_header(ws7, 3, ["Policy / Control Parameter", "Symbol", "Value", "Source Document"])
    for idx, (k, sym, v, src) in enumerate([
        ("Full Renewal Threshold (inclusive, NOK M/yr)", "LINE_RENEW", fig["line_renew_nok_m"], "TREB_Regional_Renewal_Policy_2027.pdf Sec 1.1"),
        ("Transition Support Threshold (inclusive, NOK M/yr)", "LINE_TRANS", fig["line_trans_nok_m"], "TREB_Regional_Renewal_Policy_2027.pdf Sec 1.1"),
        ("Active PROPOSED_2027 Clusters (DRAFT_2026 dropped)", "N_CLUST", ctrl["active_clusters"], f"Dropped {ctrl['drafts_dropped_proposals']} proposal + {ctrl['drafts_dropped_firm_mix']} mix drafts"),
        ("Step 1 Clean SME Grant Firm-Years (Dups Dropped)", "S1_N", ctrl["s1_clean_rows"], f"Dropped {ctrl['s1_dups_dropped']} dups; mapped {ctrl['s1_legacy_mapped']:,} legacy TRD codes"),
        ("Step 2 Clean Stabilization Firm-Quarters (Dups Dropped)", "S2_N", ctrl["s2_clean_rows"], f"Dropped {ctrl['s2_dups_dropped']} dups across {ctrl['s2_firms']:,} firms; cutoff <= {fig['s2_cutoff']:.2f}"),
        ("Step 3 Clean Voucher Establishment-Months (Dups Dropped)", "S3_N", ctrl["s3_clean_rows"], f"Dropped {ctrl['s3_dups_dropped']} dups across {ctrl['s3_estabs']} establishments (48 months)"),
    ]):
        r = 4 + idx
        for ci, val in enumerate([k, sym, v, src], start=1):
            cell = ws7.cell(row=r, column=ci, value=val); cell.font = _font(9.5, bold=(ci == 3)); cell.border = BOX
            if idx % 2 == 1: cell.fill = zebra_fill
            if ci == 3 and isinstance(val, float): cell.number_format = "0.00"
            elif ci == 3 and isinstance(val, int): cell.number_format = "#,##0"
            cell.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[r].height = 19
    _set_widths(ws7, [46, 15, 16, 56])

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Sverre Mathisen",
        last_by="Anita Edvardsen",
        created="2026-12-31T08:42:00Z",
        modified="2026-12-31T13:24:00Z",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    _write_xlsx(fig)
    postprocess.own_mtimes(GOLDEN_DIR, {})
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Oslo")
    print(f"Built golden workbook in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
