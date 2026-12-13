#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 18): Emit the two requested golden deliverables:
  1. task6/golden/schelde_2027_covenant_forecast.json
  2. task6/golden/schelde_2027_distribution_workbook.xlsx (7 domain-native tabs, live Excel
     formulas, executive chart vs EUR 2.40M ceiling, normalized via postprocess.normalize_ooxml).
"""
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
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

RECOMMENDATION = (
    "Projected 2027 annualized severe-breach exposure at Schelde Procesinstallaties NV first crosses "
    "the EUR 2.40 million covenant ceiling in 2027-Q4, so arrange external standby cover for 2027-Q4 "
    "only and decline full-year standby cover."
)


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        return json.load(fh)


def write_golden_json(figs, out_dir):
    quarters_out = []
    for q in WD.QUARTERS:
        meta = WD.CAMPAIGN_META[q]
        eq = figs["exposure_eur_m"][q]
        breach = q in figs["standby_cover_quarters"]
        quarters_out.append({
            "quarter": q,
            "campaign_code": meta["campaign_code"],
            "alloy_grade": meta["alloy_grade"],
            "thermal_regime": meta["thermal_regime"],
            "T_PM_days": int(figs["pm_schedule_days"][q]),
            "core_embrittlement_exceedance_pct": figs["step1_golden_pct"][q],
            "core_embrittlement_band_pct": figs["step1_bands_pct"][q],
            "unplanned_seal_failure_rate_per_skid_yr": figs["step2_golden"][q],
            "unplanned_seal_failure_band": figs["step2_bands"][q],
            "thermal_surge_exceedance_pct": figs["step3_golden_pct"][q],
            "thermal_surge_band_pct": figs["step3_bands_pct"][q],
            "annualized_exposure_eur_m": eq,
            "exposure_sensitivity_range_eur_m": figs["exposure_bounds_eur_m"][q],
            "margin_to_ceiling_eur_m": round(figs["exposure_eur_m_raw"][q] - figs["ceiling_eur_m"], 3),
            "covenant_status": "BREACH" if breach else "COMPLIANT",
            "standby_cover_required": breach,
        })

    payload = {
        "organization": WD.ORG,
        "specification": "SP-COV-2027",
        "as_of": WD.AS_OF,
        "plan_year": WD.PLAN_YEAR,
        "active_skids": figs["archive_audit"]["skid_count"],
        "severe_shutdown_cost_eur": 112000,
        "covenant_ceiling_eur_m": figs["ceiling_eur_m"],
        "recommendation": RECOMMENDATION,
        "first_breach_quarter": figs["first_breach_quarter"],
        "standby_cover_quarters": figs["standby_cover_quarters"],
        "compliant_quarters": figs["compliant_quarters"],
        "quarters": quarters_out,
        "diagnostic_checks": {
            "embrittlement_bench_r2": round(figs["step1_params"]["bench_r2"], 3),
            "embrittlement_bench_ols_rmse_mpa": round(figs["step1_params"]["bench_rmse_ols"], 2),
            "embrittlement_bench_gls_inv_rmse_mpa": round(figs["step1_params"]["bench_rmse_inv"], 2),
            "embrittlement_2d_pushforward_error_adopted": figs["diagnostic_closure"]["step1_2d_pushforward_err_golden"],
            "embrittlement_2d_pushforward_error_disc_ols": figs["diagnostic_closure"]["step1_2d_pushforward_err_disc_ols"],
            "embrittlement_2d_pushforward_error_disc_logit": figs["diagnostic_closure"]["step1_2d_pushforward_err_disc_logit"],
            "seal_consecutive_spell_spearman_observed": figs["diagnostic_closure"]["step2_spearman_rho_observed"],
            "seal_consecutive_spell_spearman_adopted": figs["diagnostic_closure"]["step2_spearman_rho_golden"],
            "seal_consecutive_spell_spearman_nonfrailty": figs["diagnostic_closure"]["step2_spearman_rho_nonfrailty"],
            "thermal_active_residual_skew_observed_mean": figs["diagnostic_closure"]["step3_mean_skew_w_observed"],
            "thermal_active_residual_skew_adopted_mean": figs["diagnostic_closure"]["step3_mean_skew_w_gamma"],
            "thermal_active_residual_skew_gaussian_mean": figs["diagnostic_closure"]["step3_mean_skew_w_gauss"],
            "thermal_min_dnll_vs_gaussian": figs["diagnostic_closure"]["step3_min_dnll_vs_gauss"],
            "thermal_max_dnll_vs_gaussian": figs["diagnostic_closure"]["step3_max_dnll_vs_gauss"],
        },
        "archive_reconciliation": {
            "bench_rows": figs["archive_audit"]["bench_rows"],
            "field_inspections_total": figs["archive_audit"]["field_rows"],
            "field_fw32_conformed": figs["archive_audit"]["field_fw32_rows"],
            "active_skids": figs["archive_audit"]["skid_count"],
            "seal_lifecycle_spells": figs["archive_audit"]["seal_spells"],
            "seal_unplanned_failures": figs["archive_audit"]["seal_failures"],
            "idle_baseline_rows": figs["archive_audit"]["idle_rows"],
            "active_telemetry_raw_rows": figs["archive_audit"]["active_raw_rows"],
            "scheduled_outage_rows_excluded": figs["archive_audit"]["active_outage_excluded"],
            "active_operating_rows_used": figs["archive_audit"]["active_operating_rows"],
            "active_gen1_offset_conformed": figs["archive_audit"]["active_gen1_conformed"],
            "excluded_administrative_files": list(WD.DISTRACTOR_FILES),
        },
    }
    out_path = os.path.join(out_dir, WD.GOLDEN_FILES["json"])
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    return out_path


def write_golden_xlsx(figs, out_dir):
    wb = openpyxl.Workbook()

    # Cohesive restrained executive palette (Schelde Navy + Steel Slate + Soft Alerts)
    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="2F5597")
    soft_fill = PatternFill("solid", fgColor="E9EFF7")
    zebra_fill = PatternFill("solid", fgColor="F7F9FC")
    ok_fill = PatternFill("solid", fgColor="E4F3E8")
    breach_fill = PatternFill("solid", fgColor="FCE4D6")
    banner_fill = PatternFill("solid", fgColor="EDF2F8")

    f_title = Font(name="Calibri", size=14, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=10, italic=True, color="4A5A6A")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111111")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111111")
    f_ok = Font(name="Calibri", size=10, bold=True, color="1E6B38")
    f_breach = Font(name="Calibri", size=10, bold=True, color="9C2B1B")

    thin = Side(border_style="thin", color="CBD5E1")
    med_navy = Side(border_style="medium", color="1B365D")
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_hdr = Border(left=thin, right=thin, top=med_navy, bottom=med_navy)

    def style_hdr(ws, row, cols):
        ws.row_dimensions[row].height = 24
        for c in range(1, cols + 1):
            cell = ws.cell(row, c)
            cell.fill = navy_fill
            cell.font = f_hdr
            cell.border = b_hdr
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def style_row(ws, row, cols, zebra=False):
        ws.row_dimensions[row].height = 20
        for c in range(1, cols + 1):
            cell = ws.cell(row, c)
            cell.font = f_body
            cell.border = b_cell
            if zebra:
                cell.fill = zebra_fill

    def set_widths(ws, widths):
        for idx, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(idx)].width = w
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    # ------------------------------------------------------------------
    # Tab 1: Covenant Summary
    # ------------------------------------------------------------------
    ws_sum = wb.active
    ws_sum.title = "Covenant Summary"
    ws_sum.views.sheetView[0].showGridLines = True

    ws_sum["A1"] = "Schelde Procesinstallaties NV: 2027 Covenant Ceiling Crossed Only in 2027-Q4"
    ws_sum["A1"].font = f_title
    ws_sum["A2"] = f"Technical Covenant Specification SP-COV-2027  |  Archive close: {WD.AS_OF}  |  All exposure figures in EUR millions annualized"
    ws_sum["A2"].font = f_sub

    ws_sum.merge_cells("A4:I4")
    ws_sum["A4"] = RECOMMENDATION
    ws_sum["A4"].font = f_bold
    ws_sum["A4"].fill = banner_fill
    ws_sum["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws_sum.row_dimensions[4].height = 34
    for col_i in range(1, 10):
        ws_sum.cell(4, col_i).border = b_hdr

    ws_sum["A6"] = "2027 Quarterly Severe-Breach Covenant Determination (Formula-Linked to Working Schedules)"
    ws_sum["A6"].font = f_sec

    sum_headers = [
        "Quarter", "Embrittlement >68 MPa (%)", "Seal Failure Rate (/skid-yr)",
        "Thermal Surge >27 K (%)", "Projected Exposure (EUR M)", "Covenant Ceiling (EUR M)",
        "Margin vs Ceiling (EUR M)", "Sensitivity Range (EUR M)", "Covenant Determination",
    ]
    for j, h in enumerate(sum_headers, 1):
        ws_sum.cell(7, j, h)
    style_hdr(ws_sum, 7, len(sum_headers))

    for i, q in enumerate(WD.QUARTERS):
        r = 8 + i
        qf_r = 10 + i
        ws_sum.cell(r, 1, f"='Quarterly Forecast'!A{qf_r}")
        ws_sum.cell(r, 2, f"='Quarterly Forecast'!E{qf_r}")
        ws_sum.cell(r, 3, f"='Quarterly Forecast'!F{qf_r}")
        ws_sum.cell(r, 4, f"='Quarterly Forecast'!G{qf_r}")
        ws_sum.cell(r, 5, f"='Quarterly Forecast'!H{qf_r}")
        ws_sum.cell(r, 6, f"='Quarterly Forecast'!I{qf_r}")
        ws_sum.cell(r, 7, f"='Quarterly Forecast'!J{qf_r}")
        ws_sum.cell(r, 8, f"=TEXT('Quarterly Forecast'!K{qf_r},\"0.000\")&\" to \"&TEXT('Quarterly Forecast'!L{qf_r},\"0.000\")")
        ws_sum.cell(r, 9, f"='Quarterly Forecast'!M{qf_r}")
        style_row(ws_sum, r, 9, zebra=(i % 2 == 1))
        ws_sum.cell(r, 1).alignment = Alignment(horizontal="center")
        ws_sum.cell(r, 2).number_format = "0.00"
        ws_sum.cell(r, 3).number_format = "0.000"
        ws_sum.cell(r, 4).number_format = "0.00"
        ws_sum.cell(r, 5).number_format = "0.000"
        ws_sum.cell(r, 6).number_format = "0.00"
        ws_sum.cell(r, 7).number_format = "+0.000;-0.000;0.000"
        ws_sum.cell(r, 8).alignment = Alignment(horizontal="center")
        ws_sum.cell(r, 9).alignment = Alignment(horizontal="center")
        if q in figs["standby_cover_quarters"]:
            ws_sum.cell(r, 5).font = f_breach
            ws_sum.cell(r, 9).font = f_breach
            ws_sum.cell(r, 9).fill = breach_fill
        else:
            ws_sum.cell(r, 9).font = f_ok
            ws_sum.cell(r, 9).fill = ok_fill

    ws_sum["A13"] = "Key Decision Facts"
    ws_sum["A13"].font = f_sec
    facts = [
        ("First quarter crossing EUR 2.40M ceiling", "='Quarterly Forecast'!D16"),
        ("Quarters requiring external standby cover", "2027-Q4 only (1 of 4 quarters)"),
        ("Tightest compliant margin (2027-Q2)", "='Quarterly Forecast'!J11"),
        ("Breach margin above ceiling (2027-Q4)", "='Quarterly Forecast'!J13"),
        ("Covered active skid base", "='Quarterly Forecast'!D4"),
        ("Exposure formula scale (N x EUR 0.112M)", "='Quarterly Forecast'!D6"),
    ]
    for k, (lbl, val) in enumerate(facts):
        r = 14 + k
        ws_sum.cell(r, 1, lbl).font = f_bold
        ws_sum.cell(r, 1).fill = soft_fill
        ws_sum.cell(r, 1).border = b_cell
        ws_sum.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        ws_sum.cell(r, 2).border = b_cell
        ws_sum.cell(r, 3).border = b_cell
        c_v = ws_sum.cell(r, 4, val)
        c_v.font = f_body
        c_v.border = b_cell
        ws_sum.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        ws_sum.cell(r, 5).border = b_cell
        if k in (2, 3):
            c_v.number_format = "+0.000;-0.000;0.000"
        elif k == 4:
            c_v.number_format = "#,##0"
        elif k == 5:
            c_v.number_format = "0.0"

    # Native Excel Bar + Line Chart comparing Quarterly Projected Exposure vs EUR 2.40M Ceiling
    bar = BarChart()
    bar.type = "col"
    bar.style = 10
    bar.title = "Projected 2027 Quarterly Severe-Breach Exposure vs EUR 2.40M Ceiling"
    bar.y_axis.title = "Annualized Exposure (EUR M)"
    bar.x_axis.title = "2027 Operating Quarter"
    bar.y_axis.scaling.min = 0.0
    bar.y_axis.scaling.max = 4.5
    data_bar = Reference(ws_sum, min_col=5, min_row=7, max_row=11)
    cats = Reference(ws_sum, min_col=1, min_row=8, max_row=11)
    bar.add_data(data_bar, titles_from_data=True)
    bar.set_categories(cats)
    bar.series[0].graphicalProperties.solidFill = "1B365D"

    line = LineChart()
    data_line = Reference(ws_sum, min_col=6, min_row=7, max_row=11)
    line.add_data(data_line, titles_from_data=True)
    line.series[0].graphicalProperties.line.solidFill = "C0392B"
    line.series[0].graphicalProperties.line.width = 28000
    bar += line
    bar.width = 18.5
    bar.height = 10.5
    bar.legend.position = "b"
    ws_sum.add_chart(bar, "A21")

    set_widths(ws_sum, [14, 18, 18, 17, 18, 16, 17, 18, 24])
    ws_sum.freeze_panes = "A8"

    # ------------------------------------------------------------------
    # Tab 2: Quarterly Forecast
    # ------------------------------------------------------------------
    ws_qf = wb.create_sheet("Quarterly Forecast")
    ws_qf["A1"] = "2027 Quarterly Severe-Breach Exposure Forecast Schedule (SP-COV-2027)"
    ws_qf["A1"].font = f_title
    ws_qf["A2"] = "Multiplicative exposure identity: E_q = (N x C_event) x lambda_q(T_PM,q) x p_vuln,q x p_surge,q (unrounded test against EUR 2.40M)"
    ws_qf["A2"].font = f_sub

    params = [
        ("Active skids (N)", figs["archive_audit"]["skid_count"], "#,##0", "SP-COV-2027 Section 1.1"),
        ("Severe containment shutdown cost (EUR M)", 0.112, "0.000", "SP-COV-2027 Section 3.1 (EUR 112,000)"),
        ("Portfolio exposure scale (EUR M)", "=D4*D5", "0.0", "2,500 x EUR 0.112M"),
        ("Annualized covenant ceiling (EUR M)", figs["ceiling_eur_m"], "0.00", "SP-COV-2027 Section 3.1"),
    ]
    for idx, (lbl, val, fmt, src) in enumerate(params):
        r = 4 + idx
        ws_qf.cell(r, 1, lbl).font = f_bold
        ws_qf.cell(r, 1).fill = soft_fill
        ws_qf.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        for cc in range(1, 4):
            ws_qf.cell(r, cc).border = b_cell
        c = ws_qf.cell(r, 4, val)
        c.font = f_body
        c.number_format = fmt
        c.border = b_cell
        ws_qf.cell(r, 5, src).font = f_sub
        ws_qf.merge_cells(start_row=r, start_column=5, end_row=r, end_column=7)
        for cc in range(5, 8):
            ws_qf.cell(r, cc).border = b_cell

    qf_headers = [
        "Quarter", "Campaign Code", "Alloy Grade", "T_PM (days)",
        "p_vuln,q (%)", "lambda_q (/skid-yr)", "p_surge,q (%)",
        "Annualized E_q (EUR M)", "Ceiling (EUR M)", "Margin (EUR M)",
        "Sens. Low (EUR M)", "Sens. High (EUR M)", "Covenant Status",
    ]
    for j, h in enumerate(qf_headers, 1):
        ws_qf.cell(9, j, h)
    style_hdr(ws_qf, 9, len(qf_headers))

    for i, q in enumerate(WD.QUARTERS):
        r = 10 + i
        meta = WD.CAMPAIGN_META[q]
        ws_qf.cell(r, 1, q)
        ws_qf.cell(r, 2, meta["campaign_code"])
        ws_qf.cell(r, 3, meta["alloy_grade"])
        ws_qf.cell(r, 4, int(figs["pm_schedule_days"][q]))
        ws_qf.cell(r, 5, f"='Embrittlement Analysis'!G{14+i}")
        ws_qf.cell(r, 6, f"='Seal Survival Renewal'!D{13+i}")
        ws_qf.cell(r, 7, f"='Thermal Surge Model'!I{10+i}")
        ws_qf.cell(r, 8, f"=$D$6*(E{r}/100)*F{r}*(G{r}/100)")
        ws_qf.cell(r, 9, "=$D$7")
        ws_qf.cell(r, 10, f"=H{r}-I{r}")
        ws_qf.cell(r, 11, figs["exposure_bounds_eur_m"][q][0])
        ws_qf.cell(r, 12, figs["exposure_bounds_eur_m"][q][1])
        ws_qf.cell(r, 13, f'=IF(H{r}>=I{r},"BREACH - STANDBY COVER","COMPLIANT")')
        style_row(ws_qf, r, 13, zebra=(i % 2 == 1))
        ws_qf.cell(r, 1).alignment = Alignment(horizontal="center")
        ws_qf.cell(r, 4).number_format = "#,##0"
        ws_qf.cell(r, 5).number_format = "0.00"
        ws_qf.cell(r, 6).number_format = "0.000"
        ws_qf.cell(r, 7).number_format = "0.00"
        ws_qf.cell(r, 8).number_format = "0.000"
        ws_qf.cell(r, 9).number_format = "0.00"
        ws_qf.cell(r, 10).number_format = "+0.000;-0.000;0.000"
        ws_qf.cell(r, 11).number_format = "0.000"
        ws_qf.cell(r, 12).number_format = "0.000"
        ws_qf.cell(r, 13).alignment = Alignment(horizontal="center")
        if q in figs["standby_cover_quarters"]:
            ws_qf.cell(r, 8).font = f_breach
            ws_qf.cell(r, 13).font = f_breach
            ws_qf.cell(r, 13).fill = breach_fill
        else:
            ws_qf.cell(r, 13).font = f_ok
            ws_qf.cell(r, 13).fill = ok_fill

    ws_qf.cell(16, 1, "First Breach Quarter").font = f_bold
    ws_qf.merge_cells("A16:C16")
    ws_qf.cell(16, 4, '=IF(H10>=I10,"2027-Q1",IF(H11>=I11,"2027-Q2",IF(H12>=I12,"2027-Q3",IF(H13>=I13,"2027-Q4","NONE"))))').font = f_breach
    ws_qf.cell(17, 1, "Breaching Quarters Count").font = f_bold
    ws_qf.merge_cells("A17:C17")
    ws_qf.cell(17, 4, '=COUNTIF(M10:M13,"BREACH*")').font = f_bold
    ws_qf.cell(17, 4).number_format = "0"

    set_widths(ws_qf, [13, 15, 13, 12, 13, 16, 13, 17, 13, 14, 14, 14, 24])
    ws_qf.freeze_panes = "A10"

    # ------------------------------------------------------------------
    # Tab 3: Embrittlement Analysis (Step 1)
    # ------------------------------------------------------------------
    ws_s1 = wb.create_sheet("Embrittlement Analysis")
    ws_s1["A1"] = "2027 Quarterly Core-Embrittlement Vulnerability Share (> 68.0 MPa)"
    ws_s1["A1"].font = f_title
    ws_s1["A2"] = "Forward 2-sensor laboratory measurement kernel fitted on 3,184 destructive bench tests, inverted and variance-deconvolved onto 40,158 FW-conformed field inspections"
    ws_s1["A2"].font = f_sub

    s1p = figs["step1_params"]
    ws_s1["A4"] = "Laboratory Forward Measurement Kernel Parameters (Z = alpha + beta*Y + gamma*Wall + e)"
    ws_s1["A4"].font = f_sec
    for j, h in enumerate(["Sensor Channel", "Intercept (alpha)", "Slope on Y (beta)", "Wall Slope (gamma)", "Residual Var", "Cross-Cov", "Effective GLS Var (v_eff)"], 1):
        ws_s1.cell(5, j, h)
    style_hdr(ws_s1, 5, 7)

    ws_s1.cell(6, 1, "Eddy-current index (Z1)")
    ws_s1.cell(6, 2, s1p["alpha"][0])
    ws_s1.cell(6, 3, s1p["beta"][0])
    ws_s1.cell(6, 4, s1p["gamma_w"][0])
    ws_s1.cell(6, 5, s1p["sigma"][0][0])
    ws_s1.cell(6, 6, s1p["sigma"][0][1])
    ws_s1.cell(6, 7, s1p["v_eff"])
    style_row(ws_s1, 6, 7)

    ws_s1.cell(7, 1, "Ultrasonic attenuation index (Z2)")
    ws_s1.cell(7, 2, s1p["alpha"][1])
    ws_s1.cell(7, 3, s1p["beta"][1])
    ws_s1.cell(7, 4, s1p["gamma_w"][1])
    ws_s1.cell(7, 5, s1p["sigma"][1][1])
    ws_s1.cell(7, 6, s1p["sigma"][1][0])
    ws_s1.cell(7, 7, s1p["sd_eff"])
    style_row(ws_s1, 7, 7, zebra=True)
    for r in (6, 7):
        for c in range(2, 8):
            ws_s1.cell(r, c).number_format = "0.0000"

    ws_s1.cell(9, 1, "Bench Y Support Range (MPa)").font = f_bold
    ws_s1.merge_cells("B9:C9")
    ws_s1.cell(9, 2, f"{s1p['bench_y_min']:.2f} to {s1p['bench_y_max']:.2f} (100% overlap)")
    ws_s1.merge_cells("D9:F9")
    ws_s1.cell(9, 4, "Bench Discriminative R^2 / OLS vs GLS-inv RMSE").font = f_bold
    ws_s1.merge_cells("G9:I9")
    ws_s1.cell(9, 7, f"R^2={s1p['bench_r2']:.3f}; OLS {s1p['bench_rmse_ols']:.2f} vs Inv {s1p['bench_rmse_inv']:.2f} MPa")

    ws_s1["A12"] = "Quarterly Deconvolved Core-Embrittlement Exceedance (> 68.0 MPa) and Estimator Comparisons"
    ws_s1["A12"].font = f_sec
    s1_headers = [
        "Quarter", "Field Inspections (n)", "Observed GLS SD (MPa)", "Deconvolved Mean Y (MPa)",
        "Deconvolved SD Y (MPa)", "Limit (MPa)", "Adopted p_vuln,q (%)",
        "Band Low (%)", "Band High (%)", "Bench-CV Quad Logit (%)", "Algebraic GLS Plug-In (%)",
    ]
    for j, h in enumerate(s1_headers, 1):
        ws_s1.cell(13, j, h)
    style_hdr(ws_s1, 13, len(s1_headers))

    for i, q in enumerate(WD.QUARTERS):
        r = 14 + i
        ws_s1.cell(r, 1, q)
        ws_s1.cell(r, 2, figs["archive_audit"]["field_by_quarter"][q])
        ws_s1.cell(r, 3, s1p["obs_t_sd"][q])
        ws_s1.cell(r, 4, s1p["mu_est"][q])
        ws_s1.cell(r, 5, s1p["sd_est"][q])
        ws_s1.cell(r, 6, 68.0)
        ws_s1.cell(r, 7, f"=100*(1-NORMDIST(F{r},D{r},E{r},TRUE))")
        ws_s1.cell(r, 8, figs["step1_bands_pct"][q][0])
        ws_s1.cell(r, 9, figs["step1_bands_pct"][q][1])
        ws_s1.cell(r, 10, figs["step1_routes_pct"]["rigorous"][q])
        ws_s1.cell(r, 11, figs["step1_routes_pct"]["inv_emp"][q])
        style_row(ws_s1, r, 11, zebra=(i % 2 == 1))
        ws_s1.cell(r, 1).alignment = Alignment(horizontal="center")
        ws_s1.cell(r, 2).number_format = "#,##0"
        ws_s1.cell(r, 3).number_format = "0.000"
        ws_s1.cell(r, 4).number_format = "0.000"
        ws_s1.cell(r, 5).number_format = "0.000"
        ws_s1.cell(r, 6).number_format = "0.0"
        ws_s1.cell(r, 7).number_format = "0.00"
        ws_s1.cell(r, 7).font = f_bold
        ws_s1.cell(r, 8).number_format = "0.00"
        ws_s1.cell(r, 9).number_format = "0.00"
        ws_s1.cell(r, 10).number_format = "0.00"
        ws_s1.cell(r, 11).number_format = "0.00"

    set_widths(ws_s1, [28, 18, 18, 19, 18, 12, 16, 13, 13, 19, 19])
    ws_s1.freeze_panes = "A14"

    # ------------------------------------------------------------------
    # Tab 4: Seal Survival Renewal (Step 2)
    # ------------------------------------------------------------------
    ws_s2 = wb.create_sheet("Seal Survival Renewal")
    ws_s2["A1"] = "2027 Quarterly Steady-State Unplanned Seal-Failure Rates Under Scheduled Preventive Intervals"
    ws_s2["A1"].font = f_title
    ws_s2["A2"] = "Covariate-adjusted Gamma-Weibull shared-frailty survival MLE across 2,500 skids and 5 years of right-censored recurrent spells"
    ws_s2["A2"].font = f_sub

    s2p = figs["step2_params"]
    ws_s2["A4"] = "Fitted Survival Model Comparison (2022-2026 Lifecycle Archive)"
    ws_s2["A4"].font = f_sec
    for j, h in enumerate(["Model Specification", "Shape k", "Scale lambda0 (d)", "Frailty Var theta", "Load Coef beta_x", "Log-Likelihood (-NLL)"], 1):
        ws_s2.cell(5, j, h)
    style_hdr(ws_s2, 5, 6)

    s2_models = [
        ("Covariate-Adjusted Gamma-Weibull Shared Frailty (Adopted)", s2p["k_g"], s2p["lam_g"], s2p["theta_g"], s2p["bx_g"], -s2p["nll_g"]),
        ("Pooled All-Spell Marginal Burr XII (Ignores Skid Clustering)", s2p["k_pb"], s2p["lam_pb"], s2p["theta_pb"], s2p["bx_pb"], -s2p["nll_pb"]),
        ("First-Spell Marginal Burr XII (Drops Recurrent Spells)", s2p["k_b1"], s2p["lam_b1"], s2p["theta_b1"], s2p["bx_b1"], -s2p["nll_b1"]),
        ("Homogeneous Covariate Weibull (No Unobserved Frailty)", s2p["k_hw"], s2p["lam_hw"], 0.0, s2p["bx_hw"], -s2p["nll_hw"]),
    ]
    for idx, row_v in enumerate(s2_models):
        r = 6 + idx
        for j, v in enumerate(row_v, 1):
            ws_s2.cell(r, j, v)
        style_row(ws_s2, r, 6, zebra=(idx % 2 == 1))
        if idx == 0:
            ws_s2.cell(r, 1).font = f_bold
        ws_s2.cell(r, 2).number_format = "0.000"
        ws_s2.cell(r, 3).number_format = "0.0"
        ws_s2.cell(r, 4).number_format = "0.000"
        ws_s2.cell(r, 5).number_format = "0.000"
        ws_s2.cell(r, 6).number_format = "#,##0.0"

    ws_s2["A11"] = "Quarterly Fleet-Average Steady-State Unplanned Failure Rate (Unplanned Failures per Skid-Year)"
    ws_s2["A11"].font = f_sec
    s2_headers = [
        "Quarter", "T_PM (days)", "Policy Horizon", "Adopted Frailty Rate",
        "Band Low", "Band High", "EB Posterior Frailty", "5-Pt Heckman-Singer",
        "Pooled Burr XII", "First-Spell Burr XII", "Homogeneous Weibull",
    ]
    for j, h in enumerate(s2_headers, 1):
        ws_s2.cell(12, j, h)
    style_hdr(ws_s2, 12, len(s2_headers))

    horizons = {"2027-Q1": "Long PM cycle", "2027-Q2": "Medium-long cycle", "2027-Q3": "Tight PM cycle", "2027-Q4": "Strictest PM cycle"}
    for i, q in enumerate(WD.QUARTERS):
        r = 13 + i
        ws_s2.cell(r, 1, q)
        ws_s2.cell(r, 2, int(figs["pm_schedule_days"][q]))
        ws_s2.cell(r, 3, horizons[q])
        ws_s2.cell(r, 4, figs["step2_golden_raw"][q])
        ws_s2.cell(r, 5, figs["step2_bands"][q][0])
        ws_s2.cell(r, 6, figs["step2_bands"][q][1])
        ws_s2.cell(r, 7, figs["step2_variants"][q]["eb_posterior_gamma_weibull"])
        ws_s2.cell(r, 8, figs["step2_variants"][q]["heckman_singer_5pt"])
        ws_s2.cell(r, 9, figs["step2_routes"]["pool_burr"][q])
        ws_s2.cell(r, 10, figs["step2_routes"]["first_burr"][q])
        ws_s2.cell(r, 11, figs["step2_routes"]["hom_weib"][q])
        style_row(ws_s2, r, 11, zebra=(i % 2 == 1))
        ws_s2.cell(r, 1).alignment = Alignment(horizontal="center")
        ws_s2.cell(r, 2).number_format = "#,##0"
        for c in range(4, 12):
            ws_s2.cell(r, c).number_format = "0.000"
        ws_s2.cell(r, 4).font = f_bold

    set_widths(ws_s2, [54, 13, 18, 17, 12, 12, 17, 17, 15, 16, 17])
    ws_s2.freeze_panes = "A13"

    # ------------------------------------------------------------------
    # Tab 5: Thermal Surge Model (Step 3)
    # ------------------------------------------------------------------
    ws_s3 = wb.create_sheet("Thermal Surge Model")
    ws_s3["A1"] = "2027 Quarterly Active Incremental Thermal-Surge Exceedance Share (> 27.0 K)"
    ws_s3["A1"].font = f_title
    ws_s3["A2"] = "Shifted-Gamma FFT convolution MLE separating active process surge S from negatively skewed idle ambient drift B conditional on intake water temperature"
    ws_s3["A2"].font = f_sub

    s3_headers = [
        "Quarter", "Idle Rows", "Active Rows", "Idle Mean Temp (C)", "Idle Slope (K/C)",
        "Gamma Loc (K)", "Gamma Shape (a)", "Gamma Scale (K)", "Adopted p_surge,q (%)",
        "Band Low (%)", "Band High (%)", "Mean-Subtracted (%)", "Gaussian Deconv (%)", "dNLL vs Gaussian",
    ]
    for j, h in enumerate(s3_headers, 1):
        ws_s3.cell(9, j, h)
    style_hdr(ws_s3, 9, len(s3_headers))

    s3_meta = [
        ("Thermal Surge Limit (K)", 27.0, "0.0"),
        ("Scheduled Outage Rows Excluded", figs["archive_audit"]["active_outage_excluded"], "#,##0"),
        ("GEN-1 Logger Offset Conformed (-273.15 K)", figs["archive_audit"]["active_gen1_conformed"], "#,##0"),
    ]
    for idx, (lbl, val, fmt) in enumerate(s3_meta):
        r = 4 + idx
        ws_s3.cell(r, 1, lbl).font = f_bold
        ws_s3.cell(r, 1).fill = soft_fill
        ws_s3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        for cc in range(1, 4):
            ws_s3.cell(r, cc).border = b_cell
        cv = ws_s3.cell(r, 4, val)
        cv.font = f_body
        cv.number_format = fmt
        cv.border = b_cell

    for i, q in enumerate(WD.QUARTERS):
        r = 10 + i
        d3 = figs["step3_diag"][q]
        ws_s3.cell(r, 1, q)
        ws_s3.cell(r, 2, figs["archive_audit"]["idle_by_quarter"][q])
        ws_s3.cell(r, 3, figs["archive_audit"]["active_by_quarter"][q])
        ws_s3.cell(r, 4, d3["t_idle_mean"])
        ws_s3.cell(r, 5, d3["b1_temp"])
        ws_s3.cell(r, 6, d3["loc_g"])
        ws_s3.cell(r, 7, d3["a_g"])
        ws_s3.cell(r, 8, d3["sc_g"])
        ws_s3.cell(r, 9, f"=100*(1-GAMMADIST($D$4-F{r},G{r},H{r},TRUE))")
        ws_s3.cell(r, 10, figs["step3_bands_pct"][q][0])
        ws_s3.cell(r, 11, figs["step3_bands_pct"][q][1])
        ws_s3.cell(r, 12, figs["step3_routes_pct"]["mean_sub"][q])
        ws_s3.cell(r, 13, figs["step3_routes_pct"]["gauss_mom"][q])
        ws_s3.cell(r, 14, d3["dnll"])
        style_row(ws_s3, r, 14, zebra=(i % 2 == 1))
        ws_s3.cell(r, 1).alignment = Alignment(horizontal="center")
        ws_s3.cell(r, 2).number_format = "#,##0"
        ws_s3.cell(r, 3).number_format = "#,##0"
        ws_s3.cell(r, 4).number_format = "0.00"
        ws_s3.cell(r, 5).number_format = "0.000"
        ws_s3.cell(r, 6).number_format = "0.000"
        ws_s3.cell(r, 7).number_format = "0.000"
        ws_s3.cell(r, 8).number_format = "0.000"
        ws_s3.cell(r, 9).number_format = "0.00"
        ws_s3.cell(r, 9).font = f_bold
        ws_s3.cell(r, 10).number_format = "0.00"
        ws_s3.cell(r, 11).number_format = "0.00"
        ws_s3.cell(r, 12).number_format = "0.00"
        ws_s3.cell(r, 13).number_format = "0.00"
        ws_s3.cell(r, 14).number_format = "+#,##0.0"

    set_widths(ws_s3, [14, 13, 14, 16, 15, 14, 14, 14, 17, 12, 12, 16, 16, 15])
    ws_s3.freeze_panes = "A10"

    # ------------------------------------------------------------------
    # Tab 6: Diagnostic Checks
    # ------------------------------------------------------------------
    ws_dc = wb.create_sheet("Diagnostic Checks")
    ws_dc["A1"] = "Empirical Consistency Diagnostics and Model-Family Sensitivity Summary"
    ws_dc["A1"].font = f_title
    ws_dc["A2"] = "Observable archive diagnostics verifying specification consistency per SP-COV-2027 Section 3.2"
    ws_dc["A2"].font = f_sub

    ws_dc["A4"] = "1. Observable Archive Consistency Checks"
    ws_dc["A4"].font = f_sec
    for j, h in enumerate(["Analysis Stream", "Observable Diagnostic Statistic", "Observed / Target", "Adopted Model", "Primary Rejected Rival", "Interpretation"], 1):
        ws_dc.cell(5, j, h)
    style_hdr(ws_dc, 5, 6)

    dc = figs["diagnostic_closure"]
    dc_rows = [
        ("Core Embrittlement", "2D Field Sensor Push-Forward RMSE (MPa-eq)", 0.000, dc["step1_2d_pushforward_err_golden"], dc["step1_2d_pushforward_err_disc_logit"],
         "Discriminative bench calibration pulls target means toward bench mean and misses observed 2D field sensor means"),
        ("Seal Replacement", "Within-Skid Consecutive-Failure Spearman rho (n=" + str(s2p["n_pair_skids"]) + ")", dc["step2_spearman_rho_observed"], dc["step2_spearman_rho_golden"], dc["step2_spearman_rho_nonfrailty"],
         "Strong positive repeat-duration persistence confirms persistent skid-level heterogeneity; non-frailty models collapse near zero"),
        ("Thermal Surge", "Active Residual Skewness Across 4 Seasons (mean)", dc["step3_mean_skew_w_observed"], dc["step3_mean_skew_w_gamma"], dc["step3_mean_skew_w_gauss"],
         "Opposite-sign skew cancellation leaves active residuals near-symmetric; Gaussian S implies strongly negative active skew (-0.49) and loses >307 NLL/quarter"),
    ]
    for idx, rv in enumerate(dc_rows):
        r = 6 + idx
        for j, v in enumerate(rv, 1):
            ws_dc.cell(r, j, v)
        style_row(ws_dc, r, 6, zebra=(idx % 2 == 1))
        for c in (3, 4, 5):
            ws_dc.cell(r, c).number_format = "0.000"
        ws_dc.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="center")
        ws_dc.cell(r, 6).alignment = Alignment(wrap_text=True, vertical="center")
        ws_dc.row_dimensions[r].height = 44

    ws_dc["A11"] = "2. Seasonal Skewness Cancellation Audit (Thermal Surge Stream)"
    ws_dc["A11"].font = f_sec
    for j, h in enumerate(["Quarter", "Raw Idle B Skew", "Raw Active W Skew", "Residual Idle B|T Skew", "Residual Active W|T Skew", "Adopted Gamma Pred Skew", "Gaussian Pred Skew", "Gamma dNLL vs Gaussian"], 1):
        ws_dc.cell(12, j, h)
    style_hdr(ws_dc, 12, 8)
    for i, q in enumerate(WD.QUARTERS):
        r = 13 + i
        d3 = figs["step3_diag"][q]
        vals = [q, d3["skew_B_raw"], d3["skew_W_raw"], d3["skew_B_res"], d3["skew_W_res"], d3["skw_pred_gam"], d3["skw_pred_gauss"], d3["dnll"]]
        for j, v in enumerate(vals, 1):
            ws_dc.cell(r, j, v)
        style_row(ws_dc, r, 8, zebra=(i % 2 == 1))
        ws_dc.cell(r, 1).alignment = Alignment(horizontal="center")
        for c in range(2, 8):
            ws_dc.cell(r, c).number_format = "+0.00;-0.00;0.00"
        ws_dc.cell(r, 8).number_format = "+#,##0.0"

    ws_dc["A19"] = "3. Decision Comparison Across Alternative Analytical Approaches (EUR M Annualized)"
    ws_dc["A19"].font = f_sec
    for j, h in enumerate(["Analytical Specification", "2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4", "Standby-Cover Quarters"], 1):
        ws_dc.cell(20, j, h)
    style_hdr(ws_dc, 20, 6)

    comp_rows = [
        ("Adopted Specification (Forward Deconv + Shared Frailty + Gamma Conv)", "golden"),
        ("Alternative Valid Family Lower Envelope", None),
        ("Alternative Valid Family Upper Envelope", None),
        ("Bench-CV Discriminative Logit + Pooled Burr XII + Mean Subtraction", "reflex"),
        ("Bench-CV OLS + First-Spell Burr XII + Gaussian Variance Deconvolution", "calibrated"),
        ("Raw Sensor Threshold + Flat RTF Rate + Mean Subtraction", "direct"),
    ]
    for idx, (label, rkey) in enumerate(comp_rows):
        r = 21 + idx
        ws_dc.cell(r, 1, label)
        if rkey is not None:
            e_d = figs["routes_exposure_eur_m"][rkey]
            call_str = ", ".join(figs["routes_calls"][rkey]) if figs["routes_calls"][rkey] else "None"
            vals = [e_d[q] for q in WD.QUARTERS]
        elif idx == 1:
            vals = [figs["exposure_bounds_eur_m"][q][0] for q in WD.QUARTERS]
            call_str = "2027-Q4"
        else:
            vals = [figs["exposure_bounds_eur_m"][q][1] for q in WD.QUARTERS]
            call_str = "2027-Q4"
        for j, v in enumerate(vals, 2):
            ws_dc.cell(r, j, v)
            ws_dc.cell(r, j).number_format = "0.000"
        ws_dc.cell(r, 6, call_str)
        style_row(ws_dc, r, 6, zebra=(idx % 2 == 1))
        if idx == 0:
            ws_dc.cell(r, 1).font = f_bold
            ws_dc.cell(r, 6).font = f_bold
        ws_dc.cell(r, 6).alignment = Alignment(horizontal="center")

    set_widths(ws_dc, [64, 36, 16, 18, 20, 56, 16, 18])
    ws_dc.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # Tab 7: Archive Reconciliation
    # ------------------------------------------------------------------
    ws_ar = wb.create_sheet("Archive Reconciliation")
    ws_ar["A1"] = "Archive Inventory, Conformance Counts, and Exclusions (As of 2026-12-31)"
    ws_ar["A1"].font = f_title
    ws_ar["A2"] = "Complete reconciliation of all 11 files in the Schelde Procesinstallaties NV year-end package"
    ws_ar["A2"].font = f_sub

    for j, h in enumerate(["Archive File", "Format", "Role in SP-COV-2027", "Raw Rows / Records", "Conformed / Used", "Handling Notes"], 1):
        ws_ar.cell(4, j, h)
    style_hdr(ws_ar, 4, 6)

    aud = figs["archive_audit"]
    ar_rows = [
        (WD.FILES["spec_pdf"], "PDF", "Governing Specification", "2 pages", "Binding", "Pins N=2,500, EUR 112k, EUR 2.40M ceiling, 68.0 MPa, 27.0 K, formula"),
        (WD.FILES["circular_docx"], "DOCX", "Operations Circular", "1 memo", "Context", "Documents FW-3.2 and GEN-1 transitions and 2026-12-31 freeze"),
        (WD.FILES["sqlite_db"], "SQLite", "Bench, Skids & Firmware", f"{aud['bench_rows']} / {aud['skid_count']} / 6", "100% used", "certification_bench, skid_register (Antwerp 742, Ghent 681, Leuven 563, Mechelen 514), sensor_firmware_revisions"),
        (WD.FILES["field_csv"], "CSV", "Pre-Campaign Field Scans", aud["field_rows"], aud["field_rows"], f"{aud['field_fw32_rows']:,} FW-3.2 rows divided by 10.0 on eddy_current_index"),
        (WD.FILES["seals_csv"], "CSV", "Seal Lifecycle History", aud["seal_spells"], aud["seal_spells"], f"{aud['seal_failures']:,} unplanned failures, {aud['seal_spells']-aud['seal_failures']:,} right-censored at 2026-12-31"),
        (WD.FILES["idle_tsv"], "TSV", "Idle Ambient Baseline", aud["idle_rows"], aud["idle_rows"], "Zero-load ambient circulation baseline across Q1-Q4"),
        (WD.FILES["active_csv"], "CSV", "Active Thermal Telemetry", aud["active_raw_rows"], aud["active_operating_rows"], f"{aud['active_outage_excluded']:,} zero/blank-load outage rows excluded; {aud['active_gen1_conformed']:,} GEN-1 rows shifted -273.15 K"),
        (WD.FILES["schedule_json"], "JSON", "Ratified 2027 Schedule", 4, 4, "T_PM_days: Q1 720, Q2 480, Q3 165, Q4 110"),
        (WD.FILES["alloy_json"], "JSON", "Administrative Reference", 48, 0, "Excluded per SP-COV-2027 Section 1.2 (supplier mill certificates)"),
        (WD.FILES["operator_xlsx"], "XLSX", "Administrative Reference", 64, 0, "Excluded per SP-COV-2027 Section 1.2 (technician statutory licenses)"),
        (WD.FILES["tariff_txt"], "TXT", "Administrative Reference", 12, 0, "Excluded per SP-COV-2027 Section 1.2 (Antwerp port LN2 spot tariffs)"),
    ]
    for idx, rv in enumerate(ar_rows):
        r = 5 + idx
        for j, v in enumerate(rv, 1):
            ws_ar.cell(r, j, v)
        style_row(ws_ar, r, 6, zebra=(idx % 2 == 1))
        if isinstance(rv[3], int):
            ws_ar.cell(r, 4).number_format = "#,##0"
        if isinstance(rv[4], int):
            ws_ar.cell(r, 5).number_format = "#,##0"
        ws_ar.cell(r, 6).alignment = Alignment(wrap_text=True)
        ws_ar.row_dimensions[r].height = 24

    set_widths(ws_ar, [42, 10, 24, 18, 16, 56])
    ws_ar.freeze_panes = "A5"

    out_path = os.path.join(out_dir, WD.GOLDEN_FILES["xlsx"])
    wb.save(out_path)
    PP.normalize_ooxml(
        out_path,
        creator=WD.PEOPLE["director"],
        last_by=WD.PEOPLE["director"],
        created=WD.GOLDEN_XLSX_CREATED_UTC,
        modified=WD.GOLDEN_XLSX_MODIFIED_UTC,
        title="Schelde Procesinstallaties NV 2027 Severe-Breach Covenant Distribution Workbook",
        excel=True,
        company=WD.ORG,
    )
    return out_path


def main():
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    figs = _load_figures()
    j_path = write_golden_json(figs, GOLDEN_DIR)
    x_path = write_golden_xlsx(figs, GOLDEN_DIR)
    PP.own_mtimes(GOLDEN_DIR, WD.GOLDEN_MTIMES)
    print(f"Wrote golden deliverables: {os.path.basename(j_path)}, {os.path.basename(x_path)}")


if __name__ == "__main__":
    main()
