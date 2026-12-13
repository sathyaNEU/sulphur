#!/usr/bin/env python3
"""task6/generator/deliver.py -- Architecture 19 golden deliverable builder.
Reads results_cache.json and writes:
  - task6/golden/vasteras_2027_qualification_summary.csv
  - task6/golden/vasteras_2027_reliability_audit.xlsx (live Excel formulas, native chart, normalized via postprocess)
"""
import csv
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
REPO_DIR = os.path.dirname(TASK_DIR)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


REC_TEXT = (
    "Three of Vasteras Keramik och Fiber AB's five candidate 2027 insulator formulations clear "
    "the 70.0% type-qualification survival floor: Alumina-Dense (76.69%), Zirconia-Core (76.52%), "
    "and Silicon-Nitride (79.59%) qualify; Mullite-Fiber (56.10%) and Spinel-Matrix (47.54%) fail."
)


def _rec_sentence(res):
    s = res["summary"]
    return (
        f"{res['qualifying_count']} of {len(res['candidates'])} candidate 2027 insulator formulations "
        f"clear the {res['spec']['survival_floor_r_min']*100:.1f}% type-qualification survival floor: "
        f"Alumina-Dense ({s['Alumina-Dense']['r_sys']*100:.2f}%), "
        f"Zirconia-Core ({s['Zirconia-Core']['r_sys']*100:.2f}%), and "
        f"Silicon-Nitride ({s['Silicon-Nitride']['r_sys']*100:.2f}%) qualify; "
        f"Mullite-Fiber ({s['Mullite-Fiber']['r_sys']*100:.2f}%) and "
        f"Spinel-Matrix ({s['Spinel-Matrix']['r_sys']*100:.2f}%) fail."
    )


def _write_csv(res, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["summary_csv"])
    rec_str = _rec_sentence(res)
    r_min = float(res["spec"]["survival_floor_r_min"])
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "formulation", "plant_site", "matrix_family",
            "p_pore_gt60um", "p_early_le400h", "nu_seam_gt45mm_per_m",
            "pore_survival", "bushing_survival", "seam_survival",
            "composite_survival_r_sys", "threshold_r_min", "margin_pp",
            "qualification_status", "qualifying_count", "recommendation",
        ])
        for m in res["candidates"]:
            s = res["summary"][m]
            meta = WD.FORMULATION_META[m]
            w.writerow([
                m, meta["site"], meta["matrix_family"],
                f"{s['p_pore']:.6f}", f"{s['p_early']:.6f}", f"{s['nu_seam']:.6f}",
                f"{s['pore_survival']:.6f}", f"{s['bushing_survival']:.6f}", f"{s['seam_survival']:.6f}",
                f"{s['r_sys']:.6f}", f"{r_min:.4f}", f"{s['margin_pp']:.4f}",
                s["status"], res["qualifying_count"], rec_str,
            ])
    return path


def _style_sheet(ws, col_widths, freeze_cell="A5"):
    ws.views.sheetView[0].showGridLines = True
    if freeze_cell:
        ws.freeze_panes = freeze_cell
    for idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1


def _write_xlsx(res, out_dir):
    wb = openpyxl.Workbook()
    cands = res["candidates"]
    spec = res["spec"]
    rec_str = _rec_sentence(res)

    navy = "1B365D"
    slate = "3A4A5A"
    hdr_fill = PatternFill("solid", fgColor=navy)
    sub_fill = PatternFill("solid", fgColor="E8EEF5")
    zebra_fill = PatternFill("solid", fgColor="F5F8FB")
    pass_fill = PatternFill("solid", fgColor="E3F2E8")
    fail_fill = PatternFill("solid", fgColor="FCE8E6")
    banner_fill = PatternFill("solid", fgColor="EDF3FA")

    thin = Side(style="thin", color="C4D0DD")
    med = Side(style="medium", color=navy)
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_hdr = Border(left=thin, right=thin, top=med, bottom=med)

    f_title = Font(name="Calibri", size=13, bold=True, color=navy)
    f_sub = Font(name="Calibri", size=9.5, italic=True, color=slate)
    f_sec = Font(name="Calibri", size=10.5, bold=True, color=navy)
    f_hdr = Font(name="Calibri", size=9.5, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=9.5, color="111111")
    f_bold = Font(name="Calibri", size=9.5, bold=True, color="111111")
    f_pass = Font(name="Calibri", size=9.5, bold=True, color="145A32")
    f_fail = Font(name="Calibri", size=9.5, bold=True, color="922B21")

    def style_header_row(ws, row_i, ncols):
        ws.row_dimensions[row_i].height = 30
        for c in range(1, ncols + 1):
            cell = ws.cell(row=row_i, column=c)
            cell.font = f_hdr
            cell.fill = hdr_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = bdr_hdr

    def style_data_row(ws, row_i, ncols, zebra=False):
        ws.row_dimensions[row_i].height = 20
        for c in range(1, ncols + 1):
            cell = ws.cell(row=row_i, column=c)
            if not cell.font or cell.font.name != "Calibri":
                cell.font = f_body
            cell.border = bdr
            if zebra and cell.fill.fill_type is None:
                cell.fill = zebra_fill

    # =========================================================================
    # SHEET 1: Qualification Summary
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Qualification Summary"
    ws1["A1"] = "Vasteras Keramik och Fiber AB - 2027 Insulator Type-Qualification Reliability Audit (VKF-TQ-2027)"
    ws1["A1"].font = f_title
    ws1["A2"] = f"Archive Freeze: {WD.AS_OF} | Ratified Spec: VKF-2027-REV1 (2026-12-15) | Prepared for Type-Review Panel"
    ws1["A2"].font = f_sub

    ws1.merge_cells("A3:L3")
    ws1["A3"] = f"Recommendation: {rec_str}"
    ws1["A3"].font = Font(name="Calibri", size=10, bold=True, color=navy)
    ws1["A3"].fill = banner_fill
    ws1["A3"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws1.row_dimensions[3].height = 32
    for c in range(1, 13):
        ws1.cell(row=3, column=c).border = bdr

    # Pinned statutory parameters block (rows 5-6)
    ws1["A5"] = "Collar Length L_collar (m)"
    ws1["B5"] = float(spec["collar_exposure_length_m"])
    ws1["B5"].number_format = "0.000"
    ws1["C5"] = "Survival Floor R_min"
    ws1["D5"] = float(spec["survival_floor_r_min"])
    ws1["D5"].number_format = "0.0%"
    ws1["E5"] = "Qualifying Count"
    ws1["F5"] = '=COUNTIF(L9:L13,"QUALIFIES")'
    ws1["F5"].number_format = "0"
    ws1["G5"] = "Candidate Count"
    ws1["H5"] = "=COUNTA(A9:A13)"
    ws1["H5"].number_format = "0"
    for col_lbl in (1, 3, 5, 7):
        ws1.cell(row=5, column=col_lbl).font = f_bold
        ws1.cell(row=5, column=col_lbl).fill = sub_fill
        ws1.cell(row=5, column=col_lbl).border = bdr
    for col_val in (2, 4, 6, 8):
        ws1.cell(row=5, column=col_val).font = f_bold
        ws1.cell(row=5, column=col_val).alignment = Alignment(horizontal="center")
        ws1.cell(row=5, column=col_val).border = bdr
    ws1.row_dimensions[5].height = 20

    ws1["A7"] = "Formulation Type-Qualification Scorecard (Live Formula-Linked to Component Sheets)"
    ws1["A7"].font = f_sec

    h1 = [
        "Formulation", "Plant Site", "Matrix Family",
        "Pore Exceedance p_pore (>60 um)", "Bushing Early Fail p_early (<=400 h)", "Severe Seam Rate nu_seam (>45 mm/m)",
        "Pore Survival (1 - p_pore)", "Bushing Survival (1 - p_early)", "Seam Survival exp(-L*nu)",
        "Composite Survival R_sys", "Margin vs 70.0% (pp)", "Qualification Status",
    ]
    for ci, text in enumerate(h1, 1):
        ws1.cell(row=8, column=ci, value=text)
    style_header_row(ws1, 8, 12)

    for idx, m in enumerate(cands):
        r = 9 + idx
        meta = WD.FORMULATION_META[m]
        qual = res["summary"][m]["qualifies"]
        ws1.cell(row=r, column=1, value=m).font = f_bold
        ws1.cell(row=r, column=2, value=meta["site"]).font = f_body
        ws1.cell(row=r, column=3, value=meta["matrix_family"]).font = f_body
        # Live links to component sheets (rows 6..10 on Pore Stereology, Bushing Endurance, Seam Delamination)
        cr = 6 + idx
        c_p1 = ws1.cell(row=r, column=4, value=f"='Pore Stereology'!F{cr}")
        c_p2 = ws1.cell(row=r, column=5, value=f"='Bushing Endurance'!H{cr}")
        c_n3 = ws1.cell(row=r, column=6, value=f"='Seam Delamination'!I{cr}")
        c_s1 = ws1.cell(row=r, column=7, value=f"=1-D{r}")
        c_s2 = ws1.cell(row=r, column=8, value=f"=1-E{r}")
        c_s3 = ws1.cell(row=r, column=9, value=f"=EXP(-$B$5*F{r})")
        c_rs = ws1.cell(row=r, column=10, value=f"=G{r}*H{r}*I{r}")
        c_mg = ws1.cell(row=r, column=11, value=f"=(J{r}-$D$5)*100")
        c_st = ws1.cell(row=r, column=12, value=f'=IF(J{r}>=$D$5,"QUALIFIES","FAIL")')

        for c in (c_p1, c_p2, c_s1, c_s2, c_s3):
            c.number_format = "0.00%"
            c.alignment = Alignment(horizontal="right")
        c_n3.number_format = "0.000"
        c_n3.alignment = Alignment(horizontal="right")
        c_rs.number_format = "0.00%"
        c_rs.font = f_bold
        c_rs.alignment = Alignment(horizontal="right")
        c_mg.number_format = "+0.00;-0.00;0.00"
        c_mg.alignment = Alignment(horizontal="right")
        c_st.alignment = Alignment(horizontal="center")
        c_st.font = f_pass if qual else f_fail
        c_st.fill = pass_fill if qual else fail_fill
        style_data_row(ws1, r, 12, zebra=(idx % 2 == 1))

    # Auxiliary chart table (clean helper area below scorecard, rows 16-22, columns A-C)
    ws1["A16"] = "Composite Survival vs 70.0% Qualification Floor (Chart Series)"
    ws1["A16"].font = f_sec
    ws1.cell(row=17, column=1, value="Formulation")
    ws1.cell(row=17, column=2, value="Composite Survival (%)")
    ws1.cell(row=17, column=3, value="Qualification Floor (%)")
    style_header_row(ws1, 17, 3)
    for idx, m in enumerate(cands):
        rr = 18 + idx
        sr = 9 + idx
        ws1.cell(row=rr, column=1, value=f"=A{sr}").font = f_body
        c_v = ws1.cell(row=rr, column=2, value=f"=J{sr}*100")
        c_t = ws1.cell(row=rr, column=3, value="=$D$5*100")
        c_v.number_format = "0.00"
        c_t.number_format = "0.00"
        style_data_row(ws1, rr, 3, zebra=(idx % 2 == 1))

    # Native Excel Bar Chart comparing Composite Survival vs 70.0% floor
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2027 Candidate Composite Survival (%) vs 70.0% Floor"
    chart.y_axis.title = "Survival Probability (%)"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 100
    chart.x_axis.title = "Candidate Formulation"
    data_ref = Reference(ws1, min_col=2, max_col=3, min_row=17, max_row=22)
    cats_ref = Reference(ws1, min_col=1, min_row=18, max_row=22)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.series[0].graphicalProperties.solidFill = "1B365D"
    chart.series[1].graphicalProperties.solidFill = "C0392B"
    chart.width = 18.5
    chart.height = 9.5
    chart.legend.position = "b"
    ws1.add_chart(chart, "E16")

    _style_sheet(ws1, [18, 17, 21, 16, 16, 17, 14, 15, 14, 16, 14, 15], freeze_cell="A9")

    # =========================================================================
    # SHEET 2: Pore Stereology (Step 1)
    # =========================================================================
    ws2 = wb.create_sheet("Pore Stereology")
    ws2["A1"] = "Internal 3D Spherical Pore Exceedance (p_pore,g = P(D_3D > 60.0 um)) - Finite-Thickness Slab Unfolding"
    ws2["A1"].font = f_title
    ws2["A2"] = "Wafer thickness t = 35.0 um (candidates); pixel spans normalized by microscope_objectives um_per_pixel in metrology_register.sqlite"
    ws2["A2"].font = f_sub

    h2 = [
        "Formulation", "Slab Thickness t (um)", "Normalized Pores (n)", "2D Projected Mean (um)", "2D Projected CV",
        "Unfolded 3D p_pore (>60 um)", "Honest Band Low", "Honest Band High",
        "Raw 2D P(d > 60)", "ASTM 4/pi Scaled", "Zero-Thickness Wicksell (t=0)", "Bias of Raw 2D (pp)",
    ]
    for ci, text in enumerate(h2, 1):
        ws2.cell(row=5, column=ci, value=text)
    style_header_row(ws2, 5, 12)

    for idx, m in enumerate(cands):
        r = 6 + idx
        d = res["step1"][m]
        ws2.cell(row=r, column=1, value=m).font = f_bold
        ws2.cell(row=r, column=2, value=d["t_um"]).number_format = "0.0"
        ws2.cell(row=r, column=3, value=d["n_obs"]).number_format = "#,##0"
        ws2.cell(row=r, column=4, value=d["mean_d_2d"]).number_format = "0.00"
        ws2.cell(row=r, column=5, value=d["cv_d_2d"]).number_format = "0.000"
        c_g = ws2.cell(row=r, column=6, value=d["golden"])
        c_g.number_format = "0.00%"
        c_g.font = f_bold
        ws2.cell(row=r, column=7, value=d["band"][0]).number_format = "0.00%"
        ws2.cell(row=r, column=8, value=d["band"][1]).number_format = "0.00%"
        ws2.cell(row=r, column=9, value=d["raw2d"]).number_format = "0.00%"
        ws2.cell(row=r, column=10, value=d["astm_4pi"]).number_format = "0.00%"
        ws2.cell(row=r, column=11, value=d["wicksell_t0"]).number_format = "0.00%"
        c_b = ws2.cell(row=r, column=12, value=f"=(I{r}-F{r})*100")
        c_b.number_format = "+0.00;-0.00;0.00"
        style_data_row(ws2, r, 12, zebra=(idx % 2 == 1))

    ws2.merge_cells("A13:L13")
    ws2["A13"] = "Method Note: Discrete finite-thickness Volterra-Abel 2nd-kind Richardson-Lucy EM (2.0 um bins, 90 iterations) recovers the unique 3D sphere diameter distribution; 13 discrete EM, Tikhonov NNLS, and parametric BIC MLE rebuilds agree within the reported honest band."
    ws2["A13"].font = f_sub
    ws2["A13"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws2.row_dimensions[13].height = 28
    _style_sheet(ws2, [18, 13, 15, 14, 12, 16, 13, 13, 13, 13, 16, 14], freeze_cell="A6")

    # =========================================================================
    # SHEET 3: Bushing Endurance (Step 2)
    # =========================================================================
    ws3 = wb.create_sheet("Bushing Endurance")
    ws3["A1"] = "Individual Bushing Early-Life Failure Probability (p_early,g = P(T_indiv <= 400.0 h)) - Superposed Renewal Deconvolution"
    ws3["A1"].font = f_title
    ws3["A2"] = "Parallel bank size m = 4 (candidates); ABB-PLC-V3 minutes divided by 60.0; steady-state pooled gaps (65 per bench x 210 benches)"
    ws3["A2"].font = f_sub

    h3 = [
        "Formulation", "Benches (m=4)", "Pooled Gaps (n)", "Mean Gap E[U] (h)", "Gap CV(U)",
        "Fitted Shape k_hat", "Fitted Scale lam_hat (h)",
        "Individual p_early (<=400h)", "Honest Band Low", "Honest Band High",
        "Bench Fano (W=4000h)", "Model CV^2", "Exp Hazard Shortcut", "Fresh-Min 1-S_U^(1/4)",
    ]
    for ci, text in enumerate(h3, 1):
        ws3.cell(row=5, column=ci, value=text)
    style_header_row(ws3, 5, 14)

    for idx, m in enumerate(cands):
        r = 6 + idx
        d = res["step2"][m]
        ws3.cell(row=r, column=1, value=m).font = f_bold
        ws3.cell(row=r, column=2, value=d["n_benches"]).number_format = "#,##0"
        ws3.cell(row=r, column=3, value=d["n_gaps"]).number_format = "#,##0"
        ws3.cell(row=r, column=4, value=d["mean_u"]).number_format = "#,##0.0"
        ws3.cell(row=r, column=5, value=d["cv_u"]).number_format = "0.000"
        ws3.cell(row=r, column=6, value=d["k_hat"]).number_format = "0.000"
        ws3.cell(row=r, column=7, value=d["lam_hat"]).number_format = "#,##0.0"
        c_g = ws3.cell(row=r, column=8, value=d["golden"])
        c_g.number_format = "0.00%"
        c_g.font = f_bold
        ws3.cell(row=r, column=9, value=d["band"][0]).number_format = "0.00%"
        ws3.cell(row=r, column=10, value=d["band"][1]).number_format = "0.00%"
        ws3.cell(row=r, column=11, value=d["fano"]).number_format = "0.000"
        ws3.cell(row=r, column=12, value=d["cv2_model"]).number_format = "0.000"
        ws3.cell(row=r, column=13, value=d["exp_haz"]).number_format = "0.00%"
        ws3.cell(row=r, column=14, value=d["fresh_min"]).number_format = "0.00%"
        style_data_row(ws3, r, 14, zebra=(idx % 2 == 1))

    ws3.merge_cells("A13:N13")
    ws3["A13"] = "Method Note: Exact marginal equilibrium superposition likelihood f_U(u) = f(u)*S_e(u)^3 + 3*S(u)^2*S_e(u)^2/mu matches exact closed-form nonparametric inversion 1 - S_U(400)/G(400)^(3/4) and observed bench-count Fano dispersion across all five formulations."
    ws3["A13"].font = f_sub
    ws3["A13"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws3.row_dimensions[13].height = 28
    _style_sheet(ws3, [17, 11, 13, 13, 11, 12, 14, 16, 12, 12, 13, 11, 13, 14], freeze_cell="A6")

    # =========================================================================
    # SHEET 4: Seam Delamination (Step 3)
    # =========================================================================
    ws4 = wb.create_sheet("Seam Delamination")
    ws4["A1"] = "Individual Severe Seam Micro-Delamination Intensity (nu_seam,g > 45.0 mm per m) - 1D Boolean Vacancy Inversion"
    ws4["A1"].font = f_title
    ws4["A2"] = "Continuous 12.0 m optical scan strips (220 strips per candidate); lambda recovered from clear inter-zone gaps and S_X(45) from two-point clean vacancy covariance"
    ws4["A2"].font = f_sub

    h4 = [
        "Formulation", "Scan Strips (12 m)", "Merged Zones (n)", "Covered Fraction", "Mean Clump E[C] (mm)",
        "Arrival Rate lambda (/m)", "True Mean E[X] (mm)", "Individual Tail S_X(>45 mm)",
        "Severe Rate nu_seam (/m)", "Honest Band Low", "Honest Band High",
        "Raw Zones (>45 mm/m)", "Exp-Mean Shortcut (/m)", "Rescaled Clumps Shortcut (/m)",
    ]
    for ci, text in enumerate(h4, 1):
        ws4.cell(row=5, column=ci, value=text)
    style_header_row(ws4, 5, 14)

    for idx, m in enumerate(cands):
        r = 6 + idx
        d = res["step3"][m]
        ws4.cell(row=r, column=1, value=m).font = f_bold
        ws4.cell(row=r, column=2, value=d["n_strips"]).number_format = "#,##0"
        ws4.cell(row=r, column=3, value=d["n_zones"]).number_format = "#,##0"
        ws4.cell(row=r, column=4, value=d["p_cov"]).number_format = "0.0%"
        ws4.cell(row=r, column=5, value=d["mean_clump_mm"]).number_format = "0.00"
        ws4.cell(row=r, column=6, value=d["lam_per_m"]).number_format = "0.000"
        ws4.cell(row=r, column=7, value=d["EX_hat"]).number_format = "0.00"
        ws4.cell(row=r, column=8, value=d["sx_golden"]).number_format = "0.00%"
        c_g = ws4.cell(row=r, column=9, value=d["golden"])
        c_g.number_format = "0.000"
        c_g.font = f_bold
        ws4.cell(row=r, column=10, value=d["band"][0]).number_format = "0.000"
        ws4.cell(row=r, column=11, value=d["band"][1]).number_format = "0.000"
        ws4.cell(row=r, column=12, value=d["nu_raw"]).number_format = "0.000"
        ws4.cell(row=r, column=13, value=d["nu_exp_mean"]).number_format = "0.000"
        ws4.cell(row=r, column=14, value=d["nu_resc"]).number_format = "0.000"
        style_data_row(ws4, r, 14, zebra=(idx % 2 == 1))

    ws4.merge_cells("A13:N13")
    ws4["A13"] = "Method Note: Clear inter-zone gaps identify lambda = 1/E[G]; the two-point clean conditional probability q(t) = P(I(x+t)=1 | I(x)=1) satisfies H(t) = -(1/lambda)*ln(q(t)) = integral_0^t S_X(u) du, uniquely recovering S_X(45.0) across parametric and nonparametric PAVA/local-linear rebuilds."
    ws4["A13"].font = f_sub
    ws4["A13"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws4.row_dimensions[13].height = 28
    _style_sheet(ws4, [17, 12, 13, 12, 13, 13, 12, 15, 15, 12, 12, 14, 14, 15], freeze_cell="A6")

    # =========================================================================
    # SHEET 5: Calibration Checks (Corundum-Ref-2025)
    # =========================================================================
    ws5 = wb.create_sheet("Calibration Checks")
    ws5["A1"] = "Corundum-Ref-2025 Cross-Regime Physical Consistency Checks (Zero Free Parameters)"
    ws5["A1"].font = f_title
    ws5["A2"] = "Validates each inverse operator by testing invariance of recovered material properties across paired hardware configurations (no ground truth needed)"
    ws5["A2"].font = f_sub

    h5 = [
        "Physical Domain", "Paired Reference Regimes", "Estimator Evaluated",
        "Regime A Estimate", "Regime B Estimate", "Abs. Discrepancy |A - B|", "Assessment",
    ]
    for ci, text in enumerate(h5, 1):
        ws5.cell(row=5, column=ci, value=text)
    style_header_row(ws5, 5, 7)

    r1, r2, r3 = res["ref1"], res["ref2"], res["ref3"]
    cal_rows = [
        ("Pore Stereology (p_pore > 60 um)", "t = 15.0 um vs t = 60.0 um", "Finite-thickness Bach EM (Selected)", r1["bach_t15"], r1["bach_t60"], "Invariant across wafer thickness"),
        ("Pore Stereology (p_pore > 60 um)", "t = 15.0 um vs t = 60.0 um", "Raw 2D projected silhouettes", r1["raw_t15"], r1["raw_t60"], "Fails: rises with slice thickness"),
        ("Pore Stereology (p_pore > 60 um)", "t = 15.0 um vs t = 60.0 um", "ASTM 4/pi mean-chord scaling", r1["astm_t15"], r1["astm_t60"], "Fails: large thickness drift"),
        ("Pore Stereology (p_pore > 60 um)", "t = 15.0 um vs t = 60.0 um", "Zero-thickness Wicksell (t=0)", r1["wick_t15"], r1["wick_t60"], "Fails: severe over-unfolding at t=60"),
        ("Bushing Endurance (p_early <= 400 h)", "m = 2 vs m = 6 parallel bank", "Cox-Smith superposition MLE (Selected)", r2["cs_wb_m2"], r2["cs_wb_m6"], "Invariant across bank size"),
        ("Bushing Endurance (p_early <= 400 h)", "m = 2 vs m = 6 parallel bank", "m-scaled pooled gaps P(m*U <= 400)", r2["scale_m2"], r2["scale_m6"], "Fails: shifts with bank size m"),
        ("Bushing Endurance (p_early <= 400 h)", "m = 2 vs m = 6 parallel bank", "Fresh-series root 1 - S_U^(1/m)", r2["fmin_m2"], r2["fmin_m6"], "Fails: ignores equilibrium residual life"),
        ("Seam Delamination (S_X > 45 mm)", "Low vs High extrusion rate", "Matheron-Hall vacancy inversion (Selected)", r3["hall_sx_lo"], r3["hall_sx_hi"], "Invariant across defect density"),
        ("Seam Delamination (S_X > 45 mm)", "Low vs High extrusion rate", "Raw merged zones P(C > 45)", r3["raw_clump_lo"], r3["raw_clump_hi"], "Fails: triples under higher overlap"),
        ("Seam Delamination (S_X > 45 mm)", "Low vs High extrusion rate", "Mean-rescaled clumps C*(E[X]/E[C])", r3["resc_sx_lo"], r3["resc_sx_hi"], "Fails: busy-period tail shifts with overlap"),
    ]
    for idx, (dom, reg, est, va, vb, note) in enumerate(cal_rows):
        rr = 6 + idx
        ws5.cell(row=rr, column=1, value=dom).font = f_body
        ws5.cell(row=rr, column=2, value=reg).font = f_body
        is_sel = "(Selected)" in est
        ws5.cell(row=rr, column=3, value=est).font = f_bold if is_sel else f_body
        ws5.cell(row=rr, column=4, value=va).number_format = "0.00%"
        ws5.cell(row=rr, column=5, value=vb).number_format = "0.00%"
        c_d = ws5.cell(row=rr, column=6, value=f"=ABS(D{rr}-E{rr})")
        c_d.number_format = "0.00%"
        c_d.font = f_pass if is_sel else f_fail
        ws5.cell(row=rr, column=7, value=note).font = f_pass if is_sel else f_body
        if is_sel:
            for ci in range(1, 8):
                ws5.cell(row=rr, column=ci).fill = pass_fill
        style_data_row(ws5, rr, 7, zebra=(not is_sel and idx % 2 == 1))

    # Summary combined discrepancy block (rows 18-23), spanning A:C for labels and D:E for metrics
    ws5["A18"] = "Combined Cross-Regime Discrepancy (Sum of Three Absolute Invariance Gaps)"
    ws5["A18"].font = f_sec
    ws5.merge_cells("A19:C19")
    ws5.cell(row=19, column=1, value="Method Family")
    ws5.cell(row=19, column=4, value="Combined Gap (pp)")
    ws5.cell(row=19, column=5, value="Multiple of Selected")
    style_header_row(ws5, 19, 5)
    comb_rows = [
        ("Selected Inverse Operators (Bach + Cox-Smith + Hall)", "=(F6+F10+F13)*100"),
        ("Textbook One-Fact Proxies (ASTM 4/pi + Fresh-Min + Rescaled Clumps)", "=(F8+F12+F15)*100"),
        ("Zero-Thickness Wicksell + Fresh-Min + Rescaled Clumps", "=(F9+F12+F15)*100"),
        ("Raw Direct Observables (Raw 2D + m-Scaled Gaps + Raw Merged Clumps)", "=(F7+F11+F14)*100"),
    ]
    for idx, (lbl, fml) in enumerate(comb_rows):
        rr = 20 + idx
        ws5.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=3)
        ws5.cell(row=rr, column=1, value=lbl).font = f_bold if idx == 0 else f_body
        c_g = ws5.cell(row=rr, column=4, value=fml)
        c_g.number_format = "0.00"
        c_g.alignment = Alignment(horizontal="right")
        c_m = ws5.cell(row=rr, column=5, value=f"=D{rr}/$D$20")
        c_m.number_format = '0.0"x"'
        c_m.alignment = Alignment(horizontal="right")
        style_data_row(ws5, rr, 5, zebra=(idx % 2 == 1))

    _style_sheet(ws5, [30, 26, 38, 17, 17, 17, 38], freeze_cell="A6")

    # =========================================================================
    # SHEET 6: Audit Notes
    # =========================================================================
    ws6 = wb.create_sheet("Audit Notes")
    ws6["A1"] = "Archive Conformance, Specification Audit, and Excluded Administrative Records"
    ws6["A1"].font = f_title
    ws6["A2"] = f"Organization: {WD.ORG} | Freeze Date: {WD.AS_OF} | Audit Lead: {WD.PEOPLE['director']}"
    ws6["A2"].font = f_sub

    h6 = ["Archive File", "Category", "Record Count / Scope", "Normalization / Disposition"]
    for ci, text in enumerate(h6, 1):
        ws6.cell(row=5, column=ci, value=text)
    style_header_row(ws6, 5, 4)

    cnt = res["counts"]
    audit_rows = [
        (WD.FILES["spec_pdf"], "Governing Standard", "VKF-TQ-2027 (2 pages)", "Used: pins candidate list, thresholds, survival formula, and 70.0% unrounded floor"),
        (WD.FILES["circular_docx"], "Lab Circular", "VKF-LAB-2026-12", "Used: confirms 2026-12-31 freeze, Corundum-Ref-2025 setups, and hardware migrations"),
        (WD.FILES["spec_json"], "Specification JSON", "2 revisions", "Used: RATIFIED_2026-12-15 retained (70.0%, 0.095 m); PROVISIONAL_DRAFT_2026-09-14 excluded"),
        (WD.FILES["sqlite_db"], "Metrology SQLite", "4 calibration tables", f"Used: {cnt['microscope_objectives']} objectives, {cnt['specimen_preps']} wafer preps, 2 PLC models, {cnt['benches']} benches"),
        (WD.FILES["microscopy_csv"], "Petrography CSV", f"{cnt['microscopy_rows']:,} pores", "Used: pixel spans multiplied by objective um_per_pixel; 70,000 candidate + 24,000 ref"),
        (WD.FILES["busbar_csv"], "Endurance CSV", f"{cnt['busbar_rows']:,} trip rows", f"Used: ABB-PLC-V3 ({cnt['ctrl_row_counts']['ABB-PLC-V3']:,} rows) divided by 60.0; ABB-PLC-V2 ({cnt['ctrl_row_counts']['ABB-PLC-V2']:,} rows) in hours"),
        (WD.FILES["seam_tsv"], "Optical Seam TSV", f"{cnt['seam_zone_rows']:,} merged zones", "Used: continuous 12,000 mm strip scans joined to seam_extrusion_strips_2026.csv"),
        (WD.FILES["seam_strips_csv"], "Extrusion Strips CSV", f"{cnt['seam_strip_rows']:,} strips", "Used: 1,100 candidate strips (220 x 5) + 320 Corundum-Ref-2025 calibration strips"),
        (WD.FILES["tariff_xlsx"], "Commercial Tariff", "60 kiln-months (SE3)", "Excluded per VKF-TQ-2027 Sec 1.2: electricity tariffs do not enter physical survival"),
        (WD.FILES["powder_json"], "Supplier Assays", "45 vendor certificates", "Excluded per VKF-TQ-2027 Sec 1.2: raw powder purity certs outside qualification formula"),
        (WD.FILES["accred_txt"], "Accreditation Log", "8 SWEDAC events", "Excluded per VKF-TQ-2027 Sec 1.2: compliance calendar carries no survival inputs"),
    ]
    for idx, (fn, cat, sc, disp) in enumerate(audit_rows):
        rr = 6 + idx
        ws6.cell(row=rr, column=1, value=fn).font = f_bold
        ws6.cell(row=rr, column=2, value=cat).font = f_body
        ws6.cell(row=rr, column=3, value=sc).font = f_body
        ws6.cell(row=rr, column=4, value=disp).font = f_body
        style_data_row(ws6, rr, 4, zebra=(idx % 2 == 1))

    _style_sheet(ws6, [42, 20, 22, 84], freeze_cell="A6")

    xlsx_path = os.path.join(out_dir, WD.GOLDEN_FILES["audit_xlsx"])
    wb.save(xlsx_path)
    PP.normalize_ooxml(
        xlsx_path,
        creator=WD.PEOPLE["director"],
        last_by=WD.PEOPLE["director"],
        created=WD.AUDIT_CREATED_UTC,
        modified=WD.AUDIT_MODIFIED_UTC,
        title="Vasteras Keramik och Fiber AB 2027 Reliability Qualification Audit",
        excel=True,
        company=WD.ORG,
    )
    return xlsx_path


def main():
    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        res = json.load(f)
    if os.path.isdir(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)

    p_csv = _write_csv(res, GOLDEN_DIR)
    p_xlsx = _write_xlsx(res, GOLDEN_DIR)
    PP.own_mtimes(GOLDEN_DIR, WD.GOLDEN_MTIMES)
    print(f"Wrote {p_csv} ({os.path.getsize(p_csv):,} bytes)")
    print(f"Wrote {p_xlsx} ({os.path.getsize(p_xlsx):,} bytes)")


if __name__ == "__main__":
    main()
