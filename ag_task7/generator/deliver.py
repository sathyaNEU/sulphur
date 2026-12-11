#!/usr/bin/env python3
"""Build ag_task7 v2 golden workbook hmhqc_2027_surgical_cost_benchmark.xlsx and golden.zip."""
from __future__ import annotations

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

ORG = "Helvetic Mutual Hospital Quality Consortium"
NAVY = "1B365D"
SLATE = "475569"
ICE = "EDF2F8"
ZEBRA = "F8FAFC"
RED_BG = "FEE2E2"
RED_FG = "991B1B"
GREEN_BG = "DCFCE7"
GREEN_FG = "166534"
THIN = Side(style="thin", color="CBD5E1")
MED_NAVY = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(top=Side(style="thin", color=NAVY), bottom=Side(style="double", color=NAVY), left=THIN, right=THIN)


def _font(size=10, bold=False, italic=False, color="111827"):
    return Font(name="Calibri", size=size, bold=bold, italic=italic, color=color)


def _setup_sheet(ws, title: str, subtitle: str) -> None:
    ws.views.sheetView[0].showGridLines = True
    ws["A1"] = title
    ws["A1"].font = _font(14, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = _font(10, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18
    ws.row_dimensions[3].height = 8


def _write_header(ws, row: int, headers: list[str], start_col: int = 1) -> None:
    fill = PatternFill("solid", fgColor=NAVY)
    for idx, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + idx, value=h)
        c.fill = fill
        c.font = _font(9.5, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(left=THIN, right=THIN, top=MED_NAVY, bottom=MED_NAVY)
    ws.row_dimensions[row].height = 28


def _set_widths(ws, widths: list[float]) -> None:
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build_goldens(figures_path: str | None = None) -> None:
    figures_path = figures_path or os.path.join(HERE, "figures.json")
    fig = json.load(open(figures_path, encoding="utf-8"))
    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    wb = openpyxl.Workbook()
    order = fig["ranked_networks"]
    nets = fig["networks"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    cells = fig["s1_cell_table"]

    zebra_fill = PatternFill("solid", fgColor=ZEBRA)
    ice_fill = PatternFill("solid", fgColor=ICE)
    red_fill = PatternFill("solid", fgColor=RED_BG)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)

    # SHEET 1: 00_Executive_Summary
    ws = wb.active
    ws.title = "00_Executive_Summary"
    _setup_sheet(
        ws,
        "HMHQC 2027 Surgical Episode Cost Remediation Benchmark (CHF / Episode)",
        "Statutory Contracting Determination (HMHQC-QUAL-2027) | Inclusive Remediation Threshold: CHF 30,500 / Episode | As of 31 December 2026",
    )
    ws["A4"] = "Remediation Threshold (CHF/ep)"
    ws["A4"].font = _font(9.5, bold=True, color=NAVY)
    ws["B4"] = float(fig["line_chf"])
    ws["B4"].number_format = "#,##0"
    ws["B4"].font = _font(10, bold=True, color=NAVY)
    ws["D4"] = "Reference Acuity X*"
    ws["D4"].font = _font(9.5, bold=True, color=NAVY)
    ws["E4"] = float(fig["reference_acuity_x_star"])
    ws["E4"].number_format = "0.0"
    ws["G4"] = "Active Networks"
    ws["G4"].font = _font(9.5, bold=True, color=NAVY)
    ws["H4"] = int(ctrl["active_networks"])
    ws["H4"].number_format = "0"

    _write_header(ws, 6, [
        "Rank", "Network Code", "Cantonal Hospital Network", "Canton",
        "C1 Originating-Hub Complication", "C2 Ref-Acuity Surgical Base", "C3 Surgical-Origin Overrun",
        "Total Episode Cost (CHF)", "Margin vs 30,500", "2027 Compliance Verdict",
    ])
    for idx, h in enumerate(order):
        r = 7 + idx
        rec = nets[h]
        is_rem = rec["verdict"] == "REMEDIATION_REQUIRED"
        vals = [
            idx + 1, h, rec["network_name"], rec["canton"],
            f"='01_Step1_Hub_Complications'!F{6 + idx}",
            f"='02_Step2_Acuity_EIV'!F{6 + idx}",
            f"='03_Step3_Ward_Overruns'!G{6 + idx}",
            f"=E{r}+F{r}+G{r}",
            f"=H{r}-$B$4",
            f'=IF(H{r}>=$B$4,"REMEDIATION_REQUIRED","BENCHMARK_COMPLIANT")',
        ]
        fmts = ["0", None, None, None, "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "+#,##0.00;-#,##0.00;0.00", None]
        for ci, v in enumerate(vals, start=1):
            c = ws.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8, 10)), color=(RED_FG if (ci == 10 and is_rem) else (GREEN_FG if ci == 10 else "111827")))
            c.border = BOX
            if ci == 10:
                c.fill = red_fill if is_rem else green_fill
            elif idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 10) else ("left" if ci in (3, 4) else "right")), vertical="center")
        ws.row_dimensions[r].height = 20

    ws.cell(row=13, column=2, value="MEAN (6)")
    ws.cell(row=13, column=3, value="Consortium Unweighted Mean Across 6 Active Networks")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")]:
        c = ws.cell(row=13, column=ci, value=f"=AVERAGE({col_l}7:{col_l}12)")
        c.number_format = "#,##0.00" if ci != 9 else "+#,##0.00;-#,##0.00;0.00"
    ws.cell(row=13, column=10, value='=COUNTIF(J7:J12,"REMEDIATION_REQUIRED")&" Remediation / "&COUNTIF(J7:J12,"BENCHMARK_COMPLIANT")&" Compliant"')
    for ci in range(1, 11):
        c = ws.cell(row=13, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER
        c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 10) else ("left" if ci in (3, 4) else "right")), vertical="center")
    ws.row_dimensions[13].height = 22

    # Summary KPI block
    _write_header(ws, 16, ["Summary Benchmark Control", "Formula / Value", "Statutory Note"], start_col=2)
    kpis = [
        ("Remediation Group Mean (3 Networks)", '=AVERAGEIF(J7:J12,"REMEDIATION_REQUIRED",H7:H12)', "ZURI-KSP, BERN-INS, BASE-UNI (>= CHF 30,500 inclusive)"),
        ("Compliant Group Mean (3 Networks)", '=AVERAGEIF(J7:J12,"BENCHMARK_COMPLIANT",H7:H12)', "GENV-HUG, VAUD-CHU, TICI-EOC (< CHF 30,500)"),
        ("Minimum Threshold Clearance (CHF)", "=MIN(ABS(I7),ABS(I8),ABS(I9),ABS(I10),ABS(I11),ABS(I12))", f"Nearest network to CHF 30,500 benchmark (min clearance CHF {fig['min_clearance']:,.2f})"),
        ("Cartesian Cross-Spec Flips (2,940)", fig["cartesian"]["n_flips"], f"Min Cartesian margin CHF {fig['cartesian']['min_margin']:,.2f} across 43 blind variants"),
    ]
    for i, (k, v, n) in enumerate(kpis):
        rr = 17 + i
        ws.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        c = ws.cell(row=rr, column=3, value=v)
        c.number_format = "#,##0.00" if i < 3 else "0"
        c.font = _font(9.5, bold=True, color=NAVY)
        ws.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws.cell(row=rr, column=ci).border = BOX

    # Stacked Bar Chart comparing C1 + C2 + C3 across 6 networks
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "2027 Comparable Surgical Episode Cost by Statutory Component (CHF)"
    chart.y_axis.title = "CHF per Episode"
    chart.x_axis.title = "Cantonal Hospital Network"
    data_ref = Reference(ws, min_col=5, max_col=7, min_row=6, max_row=12)
    cats_ref = Reference(ws, min_col=2, min_row=7, max_row=12)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16.5
    chart.height = 9.5
    ws.add_chart(chart, "F15")

    _set_widths(ws, [7, 15, 34, 14, 20, 20, 20, 20, 17, 25])
    ws.freeze_panes = "C7"

    # SHEET 2: 01_Step1_Hub_Complications
    ws2 = wb.create_sheet("01_Step1_Hub_Complications")
    _setup_sheet(
        ws2,
        "Independent Step 1: Originating-Hub Standardized Bundled Complication Cost (C1)",
        "Equal one-third procedure-class standardization (CARDIAC_VALVE, ORTHO_REVISION, VASCULAR_GRAFT) attributed to pre-op staging_hub",
    )
    _write_header(ws2, 5, [
        "Rank", "Network Code", "CARDIAC_VALVE", "ORTHO_REVISION", "VASCULAR_GRAFT",
        "C1 Standardized Hub Cost", "Band Low", "Band High",
        "Discharge-Std Shortcut", "Raw Discharge Mean", "Unstd Hub Mean (ofs)", "Local-Retained Over",
    ])
    for idx, h in enumerate(order):
        r = 6 + idx
        rec = nets[h]
        lo, hi = rec["s1_band"]
        vals = [
            idx + 1, h,
            cells[f"{h}__CARDIAC_VALVE"], cells[f"{h}__ORTHO_REVISION"], cells[f"{h}__VASCULAR_GRAFT"],
            f"=AVERAGE(C{r}:E{r})", lo, hi,
            rec["hist_rigorous_s1"], rec["hist_direct_s1"], rec["hist_ofs_s1"], rec["hist_over_s1"],
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 6)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if ci >= 3: c.number_format = "#,##0.00"
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws2.row_dimensions[r].height = 20
    ws2.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (9, "I"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws2.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "#,##0.00"
    ws2.cell(row=12, column=7, value=fig["step_bands"]["S1"]["MEAN_6_NETWORKS"][0]).number_format = "#,##0.00"
    ws2.cell(row=12, column=8, value=fig["step_bands"]["S1"]["MEAN_6_NETWORKS"][1]).number_format = "#,##0.00"
    for ci in range(1, 13):
        c = ws2.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws2, 15, ["Step 1 Diagnostic", "Value", "Notes"], start_col=2)
    for i, (k, v, n) in enumerate([
        ("Clean Settled Bundled Episodes (2025-2026)", ctrl["s1_clean_rows"], f"{ctrl['s1_dups_dropped']} exact replays removed; {ctrl['s1_legacy_mapped']} legacy codes mapped"),
        ("Total External Inter-Canton Transfers", fp["s1"]["external_trf_episodes_total"], f"ZURI-KSP outbound transfer share = {fp['s1']['zuri_trf_out_pct']:.1f}%"),
        ("ZURI-KSP ORTHO_REVISION Mix Share (%)", fp["s1"]["zuri_ortho_pct"], "High low-cost ortho share pulls unstandardized staging mean down"),
        ("F1 Held-Out 2026 External Transfer RMSE (CHF)", fal["f1"]["golden"], f"Discharge-Std={fal['f1']['rigorous']:.1f}, Raw={fal['f1']['direct']:.1f}, Unstd-Hub={fal['f1']['ofs']:.1f}"),
    ]):
        rr = 16 + i
        ws2.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        c = ws2.cell(row=rr, column=3, value=v)
        c.number_format = "#,##0" if isinstance(v, int) else "#,##0.00"
        ws2.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws2.cell(row=rr, column=ci).border = BOX
    _set_widths(ws2, [7, 15, 16, 16, 16, 22, 13, 13, 20, 18, 19, 19])

    # SHEET 3: 02_Step2_Acuity_EIV
    ws3 = wb.create_sheet("02_Step2_Acuity_EIV")
    _setup_sheet(
        ws3,
        "Independent Step 2: Reference-Acuity Baseline Surgical Cost (C2 at X* = 0)",
        "Channel-specific regression calibration de-attenuating pre-op acuity screening noise via 2,200 paired pre-op workups",
    )
    _write_header(ws3, 5, [
        "Rank", "Network Code", "Network Name", "Mean Observed Cost (Y)",
        "Mean Observed Acuity (W)", "C2 Baseline at X*=0", "Band Low", "Band High",
        "FE-OLS Shortcut", "Unadjusted Mean", "Hosp-Preadmit OLS (ofs)", "Over-Corrected (Lab/Pool)",
    ])
    for idx, h in enumerate(order):
        r = 6 + idx
        rec = nets[h]
        lo, hi = rec["s2_band"]
        vals = [
            idx + 1, h, rec["network_name"], rec["s2_mean_y"], rec["s2_mean_w"],
            f"=D{r}-$C$16*E{r}", lo, hi,
            rec["hist_rigorous_s2"], rec["hist_direct_s2"], rec["hist_ofs_s2"], rec["hist_over_s2"],
        ]
        fmts = ["0", None, None, "#,##0.00", "0.0000", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws3.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 6)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else ("left" if ci == 3 else "right")), vertical="center")
        ws3.row_dimensions[r].height = 20
    ws3.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(4, "D"), (5, "E"), (6, "F"), (9, "I"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws3.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "#,##0.00" if ci != 5 else "0.0000"
    ws3.cell(row=12, column=7, value=fig["step_bands"]["S2"]["MEAN_6_NETWORKS"][0]).number_format = "#,##0.00"
    ws3.cell(row=12, column=8, value=fig["step_bands"]["S2"]["MEAN_6_NETWORKS"][1]).number_format = "#,##0.00"
    for ci in range(1, 13):
        c = ws3.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws3, 15, ["Step 2 EIV Parameter / Diagnostic", "Value", "Notes"], start_col=2)
    p2 = fp["s2"]
    for i, (k, v, n) in enumerate([
        ("De-Attenuated Acuity Slope (beta_regcal)", p2["beta_regcal"], "Channel-specific regression calibration across 18,000 cases + 2,200 paired workups"),
        ("Symmetric Paired-Workup IV Slope (beta_iv_sym)", p2["beta_iv_sym"], "Cross-assessment IV (W2 on W1 and W1 on W2) independent confirmation"),
        ("PRIMARY_CARE_REFERRAL Reliability (lambda_pc)", p2["lam_pc"], f"Paired noise variance = {p2['var_u_pc']:.4f}"),
        ("HOSPITAL_PREADMIT Reliability (lambda_hosp)", p2["lam_hosp"], f"Paired noise variance = {p2['var_u_hosp']:.4f}; pooled = {p2['lam_pool']:.4f}"),
        ("Biased FE-OLS Slope (rigorous shortcut)", p2["beta_fe_ols"], f"Attenuated ~73%; Hospital-preadmit OLS={p2['beta_lab_ols']:.1f}; Over={p2['beta_over']:.1f}"),
        ("F2 Paired-Workup Quartile RMSE (CHF)", fal["f2"]["golden"], f"FE-OLS={fal['f2']['rigorous']:.1f}, Unadj={fal['f2']['direct']:.1f}, Preadmit-OLS={fal['f2']['ofs']:.1f}"),
    ]):
        rr = 16 + i
        ws3.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws3.cell(row=rr, column=3, value=v).number_format = "#,##0.0000"
        ws3.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws3.cell(row=rr, column=ci).border = BOX
    _set_widths(ws3, [7, 15, 34, 19, 19, 20, 13, 13, 17, 17, 21, 21])

    # SHEET 4: 03_Step3_Ward_Overruns
    ws4 = wb.create_sheet("03_Step3_Ward_Overruns")
    _setup_sheet(
        ws4,
        "Independent Step 3: Surgical-Originated Bottleneck Overrun Cost (C3)",
        "Earliest unit departure from own per-(network, unit) historical MAD norm across [t-4, t] divided by each network's active roster denominator",
    )
    _write_header(ws4, 5, [
        "Rank", "Network Code", "Total Incidents", "Surgical-Origin Count", "Surgical-Origin CHF Sum",
        "Roster Ep Denom", "C3 Overrun Cost / Ep", "Band Low", "Band High",
        "Same-Day Peak Shortcut", "Final Signoff Shortcut", "Raw Deviation (ofs)", "Any-Day Surgical (over)",
    ])
    for idx, h in enumerate(order):
        r = 6 + idx
        rec = nets[h]
        lo, hi = rec["s3_band"]
        vals = [
            idx + 1, h, rec["s3_total_inc_cnt"], rec["s3_surg_inc_cnt"], rec["s3_surg_sum_chf"],
            int(rec["ep_denom"]), f"=E{r}/F{r}", lo, hi,
            rec["hist_rigorous_s3"], rec["hist_direct_s3"], rec["hist_ofs_s3"], rec["hist_over_s3"],
        ]
        fmts = ["0", None, "#,##0", "#,##0", "#,##0.00", "#,##0", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 7)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws4.row_dimensions[r].height = 20
    ws4.cell(row=12, column=2, value="TOTAL / MEAN")
    ws4.cell(row=12, column=3, value="=SUM(C6:C11)").number_format = "#,##0"
    ws4.cell(row=12, column=4, value="=SUM(D6:D11)").number_format = "#,##0"
    ws4.cell(row=12, column=5, value="=SUM(E6:E11)").number_format = "#,##0.00"
    ws4.cell(row=12, column=6, value="=SUM(F6:F11)").number_format = "#,##0"
    for ci, col_l in [(7, "G"), (10, "J"), (11, "K"), (12, "L"), (13, "M")]:
        c = ws4.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "#,##0.00"
    ws4.cell(row=12, column=8, value=fig["step_bands"]["S3"]["MEAN_6_NETWORKS"][0]).number_format = "#,##0.00"
    ws4.cell(row=12, column=9, value=fig["step_bands"]["S3"]["MEAN_6_NETWORKS"][1]).number_format = "#,##0.00"
    for ci in range(1, 14):
        c = ws4.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws4, 15, ["Step 3 Telemetry Scale / Diagnostic", "Value", "Notes"], start_col=2)
    p3 = fp["s3"]
    for i, (k, v, n) in enumerate([
        ("SURGICAL_THEATRE Mean Per-Network MAD SD", p3["surg_mad_sd"], f"Mean per-network median = {p3['surg_median']:.2f}; tight native scale hides spikes under raw cutoffs"),
        ("PHARMACY_DISPENSING Mean Per-Network MAD SD", p3["pharm_mad_sd"], f"Mean per-network median = {p3['pharm_median']:.2f}; 5x surgical dispersion"),
        ("REHAB_DISCHARGE Mean Per-Network MAD SD", p3["rehab_mad_sd"], f"Mean per-network median = {p3['rehab_median']:.2f}; 8x surgical dispersion"),
        ("F3 2026 Precursor Miss Rate (%)", p3["f3_2026_exact_pct"], f"{p3['f3_2026_miss_cnt']}/{p3['f3_2026_total_cnt']} exact (floored at 0.50% for ratios); Peak={fal['f3']['rigorous']:.1f}%, Signoff={fal['f3']['direct']:.1f}%"),
    ]):
        rr = 16 + i
        ws4.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws4.cell(row=rr, column=3, value=v).number_format = "0.000"
        ws4.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws4.cell(row=rr, column=ci).border = BOX
    _set_widths(ws4, [7, 15, 15, 18, 22, 16, 20, 13, 13, 20, 20, 18, 20])

    # SHEET 5: 04_Sensitivity_43_Variants
    ws5 = wb.create_sheet("04_Sensitivity_43_Variants")
    _setup_sheet(
        ws5,
        f"Cross-Specification Sensitivity Battery ({fig['n_step_variants']} Blind Variants + Joint Robust)",
        f"Cartesian grid ({fig['cartesian']['n_combos']:,} combinations): {fig['cartesian']['n_flips']} flips | min Cartesian margin = CHF {fig['cartesian']['min_margin']:,.2f}",
    )
    _write_header(ws5, 5, ["Step", "Variant Name", "ZURI-KSP", "BERN-INS", "BASE-UNI", "GENV-HUG", "VAUD-CHU", "TICI-EOC", "Min Margin", "Verdict Match"])
    for idx, (vn, vv) in enumerate(fig["variants"].items()):
        r = 6 + idx
        vals = [
            vv["step"], vn,
            vv["tot"]["ZURI-KSP"], vv["tot"]["BERN-INS"], vv["tot"]["BASE-UNI"],
            vv["tot"]["GENV-HUG"], vv["tot"]["VAUD-CHU"], vv["tot"]["TICI-EOC"],
            vv["min_clearance"],
            f'=IF(AND(C{r}>=30500,D{r}>=30500,E{r}>=30500,F{r}<30500,G{r}<30500,H{r}<30500),"MATCH","FLIP")',
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws5.cell(row=r, column=ci, value=val)
            c.font = _font(9.0, bold=(ci in (2, 10)), color=(GREEN_FG if ci == 10 else "111827"))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if 3 <= ci <= 9: c.number_format = "#,##0.00"
            c.alignment = Alignment(horizontal=("left" if ci <= 2 else ("center" if ci == 10 else "right")), vertical="center")
        ws5.row_dimensions[r].height = 18
    _set_widths(ws5, [10, 26, 13, 13, 13, 13, 13, 13, 13, 14])
    ws5.freeze_panes = "C6"

    # SHEET 6: 05_Falsification_F1_F3
    ws6 = wb.create_sheet("05_Falsification_F1_F3")
    _setup_sheet(
        ws6,
        "Native-Unit Historical Out-of-Sample Falsification (F1-F3)",
        "F1: 2026 external transfer RMSE (CHF) | F2: Paired-workup acuity quartile RMSE (CHF) | F3: 2026 precursor miss rate (%)",
    )
    _write_header(ws6, 5, ["Route", "F1 (2026 Trf CHF)", "F2 (Workup CHF)", "F3 (Precursor %)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio"])
    for idx, (rk, lbl) in enumerate([
        ("golden", "Golden (Staging Hub Std + RegCal EIV + Earliest Own-Norm)"),
        ("rigorous", "Rigorous Standard (Disch Std + FE-OLS + Same-Day Peak)"),
        ("direct", "Direct Naive (Raw Disch + Unadj Mean + Final Signoff)"),
        ("ofs", "One-Fact Shortcuts (Unstd Hub + Preadmit OLS + Raw Dev)"),
        ("over", "Over-Corrections (Local Retained + Lab/Pool + Any-Day Surg)"),
    ]):
        r = 6 + idx
        vals = [
            lbl, fal["f1"][rk], fal["f2"][rk], fal["f3"][rk],
            f"=B{r}/$B$6", f"=C{r}/$C$6", f"=D{r}/$D$6", f"=AVERAGE(E{r}:G{r})",
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws6.cell(row=r, column=ci, value=val)
            c.font = _font(9.5, bold=(idx == 0 or ci == 8), color=(GREEN_FG if idx == 0 else "111827"))
            c.border = BOX
            if idx == 0: c.fill = green_fill
            elif idx % 2 == 1: c.fill = zebra_fill
            if 2 <= ci <= 4: c.number_format = "#,##0.00"
            elif 5 <= ci <= 8: c.number_format = '0.00"x"'
            c.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[r].height = 20
    _set_widths(ws6, [52, 17, 17, 17, 12, 12, 12, 15])

    # SHEET 7: 06_Data_Controls
    ws7 = wb.create_sheet("06_Data_Controls")
    _setup_sheet(
        ws7,
        "Data Ingestion, Crosswalk Mapping, Deduplication, and Scope Controls",
        "Strict ACTIVE_2027 filtering, exact primary-ID replay deduplication, ISO/CH date parsing, and pre-2025 CH-H1..H6 mapping",
    )
    _write_header(ws7, 5, ["Control Item", "Raw Rows", "Dropped / Mapped", "Clean Rows", "Audit Note"])
    c_rows = [
        ("Active Cantonal Networks (Network_Roster_2027)", ctrl["active_networks"] + ctrl["drafts_dropped_roster"], ctrl["drafts_dropped_roster"], ctrl["active_networks"], "Dropped superseded DRAFT_2026 rows"),
        ("Procedure Reference Weights & Parameters", 5 + ctrl["drafts_dropped_weights"], ctrl["drafts_dropped_weights"], 5, "Retained ACTIVE_2027 equal 1/3 weights & 30,500 line"),
        ("Bundled Complication Ledger (2025-2026)", ctrl["s1_raw_rows"], ctrl["s1_dups_dropped"], ctrl["s1_clean_rows"], f"{ctrl['s1_slash_dates']:,} slash dates; {ctrl['s1_legacy_mapped']:,} legacy codes mapped"),
        ("Surgical Acuity Cost Panel (2024-2026)", ctrl["s2_raw_rows"], ctrl["s2_dups_dropped"], ctrl["s2_clean_rows"], f"{ctrl['s2_slash_dates']:,} slash dates; {ctrl['s2_legacy_mapped']:,} legacy codes mapped"),
        ("Paired Acuity Workups (2025-2026)", ctrl["rep_raw_rows"], ctrl["rep_dups_dropped"], ctrl["rep_clean_rows"], f"{ctrl['rep_slash_dates']:,} slash dates; {ctrl['rep_legacy_mapped']:,} legacy codes mapped"),
        ("Daily Ward Telemetry (2024-2026)", ctrl["tele_raw_rows"], ctrl["tele_dups_dropped"], ctrl["tele_clean_rows"], f"{ctrl['tele_slash_dates']:,} slash dates; {ctrl['tele_legacy_mapped']:,} legacy codes mapped"),
        ("Ward Overrun Incidents (2024-2026)", ctrl["inc_raw_rows"], ctrl["inc_dups_dropped"], ctrl["inc_clean_rows"], f"{ctrl['inc_slash_dates']:,} slash dates; {ctrl['inc_legacy_mapped']:,} legacy codes mapped"),
        ("Non-Clinical Administrative Files Set Aside", 3, 3, 0, "Campus parking review, laundry linen log, canteen refrigeration checks"),
    ]
    for idx, row_v in enumerate(c_rows):
        r = 6 + idx
        for ci, val in enumerate(row_v, start=1):
            c = ws7.cell(row=r, column=ci, value=val)
            c.font = _font(9.5, bold=(ci == 1))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if ci in (2, 3, 4): c.number_format = "#,##0"
            c.alignment = Alignment(horizontal=("left" if ci in (1, 5) else "right"), vertical="center")
        ws7.row_dimensions[r].height = 20
    _set_widths(ws7, [44, 13, 17, 13, 52])

    xlsx_path = os.path.join(golden_dir, "hmhqc_2027_surgical_cost_benchmark.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, creator="Reto Schurch", last_by="Giuseppina Isler",
        created="2027-01-04T09:18:22Z", modified="2027-01-05T14:46:10Z",
        title="HMHQC 2027 Surgical Episode Cost Remediation Benchmark", excel=True, company=ORG,
    )
    postprocess.own_mtimes(golden_dir, {})
    postprocess.zip_folder(golden_dir, os.path.join(TASK_DIR, "golden.zip"), zone="Europe/Zurich")
    print(f"Built golden deliverable in {golden_dir} and {os.path.join(TASK_DIR, 'golden.zip')}.")


if __name__ == "__main__":
    build_goldens()
