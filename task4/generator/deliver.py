#!/usr/bin/env python3
"""deliver.py: Builds the two golden deliverables in task4/golden/ from figures.json:
  1. aldercrest_predictive_risk_model_2027_2028.xlsx (5 domain-native tabs, live Excel formulas, postprocess.py)
  2. aldercrest_governance_brief_2027_2028.pptx     (6 widescreen slides, clean charts, postprocess.py)

Strictly follows golden-realism, template_check.py (zero boilerplate scaffold tabs), and audit_containers.py
(distinct post-as-of stamps, stripped PNG metadata, Excel/PowerPoint dialect normalization).
"""
import json
import os
import shutil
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
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

import core
import postprocess

COMPANY = "Aldercrest Statistical Systems Inc."
XLSX_CREATED = "2027-01-04T09:32:00Z"
XLSX_MODIFIED = "2027-01-04T16:18:00Z"
PPTX_CREATED = "2027-01-05T10:05:00Z"
PPTX_MODIFIED = "2027-01-05T15:44:00Z"

# Palette: Aldercrest corporate slate-navy, deep teal, alert crimson, muted grey
NAVY = "1B365D"
SLATE = "334E68"
TEAL = "1D6F6E"
CRIMSON = "A62639"
AMBER = "B4690E"
LIGHT_BG = "F4F7FA"
CALL_BG = "EAF1F8"
OVERRIDE_BG = "FDECEC"
STD_BG = "E8F5F3"
BORDER_CLR = "CBD5E1"


def _xl_styles():
    thin = Side(style="thin", color=BORDER_CLR)
    med = Side(style="medium", color=NAVY)
    return {
        "title_font": Font(name="Calibri", size=14, bold=True, color=NAVY),
        "call_font": Font(name="Calibri", size=10.5, bold=True, color=NAVY),
        "sec_font": Font(name="Calibri", size=11, bold=True, color=NAVY),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "body_font": Font(name="Calibri", size=10, color="1E293B"),
        "bold_font": Font(name="Calibri", size=10, bold=True, color="1E293B"),
        "note_font": Font(name="Calibri", size=9, italic=True, color="475569"),
        "over_font": Font(name="Calibri", size=10, bold=True, color=CRIMSON),
        "std_font": Font(name="Calibri", size=10, bold=True, color=TEAL),
        "hdr_fill": PatternFill("solid", fgColor=NAVY),
        "sub_fill": PatternFill("solid", fgColor=SLATE),
        "zebra_fill": PatternFill("solid", fgColor=LIGHT_BG),
        "call_fill": PatternFill("solid", fgColor=CALL_BG),
        "over_fill": PatternFill("solid", fgColor=OVERRIDE_BG),
        "std_fill": PatternFill("solid", fgColor=STD_BG),
        "hdr_border": Border(bottom=med, top=thin, left=thin, right=thin),
        "cell_border": Border(bottom=thin, top=thin, left=thin, right=thin),
    }


def _apply_table(ws, start_row, headers, rows, st, num_fmts=None, col_align=None, status_col=None):
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=start_row, column=j, value=h)
        c.font = st["hdr_font"]
        c.fill = st["hdr_fill"]
        c.border = st["hdr_border"]
        c.alignment = Alignment(horizontal="center" if (num_fmts and j in num_fmts) else "left", vertical="center", wrap_text=True)
    ws.row_dimensions[start_row].height = 24

    for idx, rvals in enumerate(rows, start=1):
        r = start_row + idx
        ws.row_dimensions[r].height = 19
        for j, val in enumerate(rvals, start=1):
            c = ws.cell(row=r, column=j, value=val)
            c.font = st["body_font"]
            c.border = st["cell_border"]
            if idx % 2 == 0:
                c.fill = st["zebra_fill"]
            if num_fmts and j in num_fmts:
                c.number_format = num_fmts[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif col_align and j in col_align:
                c.alignment = Alignment(horizontal=col_align[j], vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
            if status_col and j == status_col:
                sval = str(val)
                if "OVERRIDE" in sval or sval.startswith("=IF"):
                    c.font = st["over_font"] if "H1_2028" not in str(rvals[0]) else st["std_font"]
                    c.fill = st["over_fill"] if "H1_2028" not in str(rvals[0]) else st["std_fill"]
                    c.alignment = Alignment(horizontal="center", vertical="center")
    return start_row + len(rows)


def build_workbook(figures, out_path):
    """Build aldercrest_predictive_risk_model_2027_2028.xlsx with 5 domain-native sheets."""
    st = _xl_styles()
    wb = openpyxl.Workbook()
    c = figures["counts"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]
    sch = figures["schedule"]
    rts = figures["routes"]

    # ==================== TAB 1: Checkpoint Schedule ====================
    ws = wb.active
    ws.title = "Checkpoint Schedule"
    ws.views.sheetView[0].showGridLines = True
    ws.freeze_panes = "A6"

    ws["A1"] = "Aldercrest Statistical Systems Inc. | AtlasForecast 4 Semi-Annual SLA Reserve Override Model (2027-2028)"
    ws["A1"].font = st["title_font"]
    ws.row_dimensions[1].height = 24

    ws["A2"] = (
        "Recommendation: Trigger SLA reserve overrides for H1 2027, H2 2027, and H2 2028, and retain standard "
        "automated operation for H1 2028, rejecting both all-standard operation and an all-four override posture."
    )
    ws["A2"].font = st["call_font"]
    ws["A2"].fill = st["call_fill"]
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.merge_cells("A2:J2")
    ws.row_dimensions[2].height = 28

    ws["A4"] = "1. Ratified 2027-2028 Checkpoint Predictive Stress Envelopes (PRG-2027 Section 3.4 | Board_Ratified_Dec2026)"
    ws["A4"].font = st["sec_font"]

    # Live formulas pulling Q95_72h from 'Surge Tail Dynamics'!C14, Lambda3_pop from 'Common-Mode Spectrum'!C15,
    # and sigma_cum(H) from 'Horizon Drift Scaling'!C15..C18!
    drift_cell_map = {
        "H1_2027": "'Horizon Drift Scaling'!C15",
        "H2_2027": "'Horizon Drift Scaling'!C16",
        "H1_2028": "'Horizon Drift Scaling'!C17",
        "H2_2028": "'Horizon Drift Scaling'!C18",
    }
    # Columns: A=Checkpoint, B=Horizon H_h (Days), C=Surge Coupling delta_h, D=Common-Mode Weight w_h,
    # E=Drift Scale s_h, F=Cumulative Drift SD sigma_cum (DU), G=Ceiling C_h (SRU), H=Stress Envelope E_h (SRU),
    # I=Margin vs Ceiling (SRU), J=Classification
    cp_rows = []
    for idx, cp in enumerate(core.CHECKPOINT_ORDER):
        r = 6 + idx
        cfg = sch[cp]
        env_formula = (
            f"=(1+C{r}*('Surge Tail Dynamics'!$C$14/10))"
            f"*SQRT((D{r}^2)*'Common-Mode Spectrum'!$C$15+(E{r}*F{r})^2)"
        )
        cp_rows.append([
            cp,
            cfg["H"],
            cfg["delta"],
            cfg["w"],
            cfg["s"],
            f"={drift_cell_map[cp]}",
            cfg["C"],
            env_formula,
            f"=H{r}-G{r}",
            f'=IF(H{r}>=G{r},"OVERRIDE","STANDARD")',
        ])

    end_r = _apply_table(
        ws, 5,
        ["Checkpoint", "Horizon H_h (Days)", "Surge Coupling delta_h", "Common-Mode Weight w_h",
         "Drift Scale s_h", "Drift SD sigma_cum (DU)", "Ceiling C_h (SRU)", "Envelope E_h (SRU)",
         "Margin (SRU)", "Classification"],
        cp_rows, st,
        num_fmts={2: "#,##0", 3: "0.00", 4: "0.0", 5: "0.00", 6: "0.0", 7: "0.0", 8: "0.0", 9: "+0.0;-0.0;0.0"},
        status_col=10,
    )

    ws.cell(row=end_r + 1, column=1, value="Formula: E_h = (1 + delta_h * Q95_72h / 10) * sqrt(w_h^2 * Lambda3_pop + (s_h * sigma_cum(H_h))^2); OVERRIDE iff E_h >= C_h (PRG-2027 Sec. 3.4).").font = st["note_font"]

    # Section 2: Component Valuation Summary (cross-linked)
    sec2 = end_r + 3
    ws.cell(row=sec2, column=1, value="2. Independent Risk Component Valuations (As of 2026-12-31 18:00 UTC)").font = st["sec_font"]
    comp_rows = [
        ["72-Hour Conditional Peak Surge (Q95_72h)", "='Surge Tail Dynamics'!C14", "index pts", s1["band_q95"][0], s1["band_q95"][1], "surge_index_6h_2023_2026.db", "Non-causal MAR(1,1)-t MLE + SIR (seed 415099)"],
        ["72-Hour Conditional Escalation Prob (>12.5)", "='Surge Tail Dynamics'!C15", "%", s1["band_p_esc"][0], s1["band_p_esc"][1], "surge_index_6h_2023_2026.db", f"Gourieroux-Jasiak SIR ({figures['sir_draws']:,} draws)"],
        ["Leading Population Common-Mode Variance (lam1_pop)", "='Common-Mode Spectrum'!C14", "DU^2", s2["band_lam1"][0], s2["band_lam1"][1], "submodel_calibration_matrix_2024_2026.csv", "BBP spectral deconvolution (p/n = 0.85)"],
        ["Top-3 Population Common-Mode Sum (Lambda3_pop)", "='Common-Mode Spectrum'!C15", "DU^2", s2["band_lam3"][0], s2["band_lam3"][1], "submodel_calibration_matrix_2024_2026.csv", "Sum of top-3 BBP deconvolved spikes"],
        ["12-Month Cumulative Baseline Drift SD (365d)", "='Horizon Drift Scaling'!C16", "DU", s3["band_sd365"][0], s3["band_sd365"][1], "baseline_drift_streams_2025_2026.csv", "Pooled Toeplitz ARFIMA(0,d,0) MLE"],
        ["24-Month Cumulative Baseline Drift SD (730d)", "='Horizon Drift Scaling'!C18", "DU", s3["band_sd730"][0], s3["band_sd730"][1], "baseline_drift_streams_2025_2026.csv", "Pooled Toeplitz ARFIMA(0,d,0) MLE"],
    ]
    end_r2 = _apply_table(
        ws, sec2 + 1,
        ["Risk Component", "Estimate", "Unit", "Band Low", "Band High", "Primary Archive", "Adopted Method"],
        comp_rows, st,
        num_fmts={2: "0.00", 4: "0.00", 5: "0.00"},
    )
    # Apply 1-decimal precision to drift SD rows (consistent with PRG-2027 Sec 4.2)
    for r_d in (end_r2 - 1, end_r2):
        for col_d in (2, 4, 5):
            ws.cell(row=r_d, column=col_d).number_format = "0.0"

    # Section 3: Comparison against Rejected Alternative Workflows
    sec3 = end_r2 + 2
    ws.cell(row=sec3, column=1, value="3. Comparison Against Rejected Analytical Workflows (PRG-2027 Section 1.3)").font = st["sec_font"]
    wf_rows = [
        ["Adopted Governance Valuation", rts["golden"]["envelopes"]["H1_2027"], rts["golden"]["envelopes"]["H2_2027"],
         rts["golden"]["envelopes"]["H1_2028"], rts["golden"]["envelopes"]["H2_2028"], "H1 2027, H2 2027, H2 2028", "Passes all archive diagnostics"],
        ["Standard Causal/CV/Short-Memory (AR-GARCH + 5-fold CV PCA + ARMA)", rts["rigorous"]["envelopes"]["H1_2027"], rts["rigorous"]["envelopes"]["H2_2027"],
         rts["rigorous"]["envelopes"]["H1_2028"], rts["rigorous"]["envelopes"]["H2_2028"], "None (all STANDARD)", "Fails sq-resid LB/LL, c-invariance, and ARFIMA LL"],
        ["Upper Over-Correction (Fixed nu=2.5 MAR + Sample PCA + MixedLM)", rts["generous"]["envelopes"]["H1_2027"], rts["generous"]["envelopes"]["H2_2027"],
         rts["generous"]["envelopes"]["H1_2028"], rts["generous"]["envelopes"]["H2_2028"], "All 4 (falsely overrides H1 2028)", "Fails MP BBP scaling and Toeplitz likelihood"],
        ["Conservative Shrinkage / HAC (AR(2)-t + Ledoit-Wolf + Newey-West)", rts["hedge"]["envelopes"]["H1_2027"], rts["hedge"]["envelopes"]["H2_2027"],
         rts["hedge"]["envelopes"]["H1_2028"], rts["hedge"]["envelopes"]["H2_2028"], "None (all STANDARD)", "Fails non-causal LL, RMT spike recovery, long memory"],
    ]
    _apply_table(
        ws, sec3 + 1,
        ["Analytical Workflow", "H1 2027 (C=195)", "H2 2027 (C=418)", "H1 2028 (C=470)", "H2 2028 (C=300)", "Override Call", "Diagnostic Status"],
        wf_rows, st,
        num_fmts={2: "0.0", 3: "0.0", 4: "0.0", 5: "0.0"},
    )
    for col_idx, width in enumerate([44, 15, 16, 17, 15, 28, 38, 15, 14, 15], start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # ==================== TAB 2: Surge Tail Dynamics ====================
    ws2 = wb.create_sheet("Surge Tail Dynamics")
    ws2.views.sheetView[0].showGridLines = True
    ws2.freeze_panes = "A5"
    ws2["A1"] = "Component 1: 72-Hour Conditional Surge Tail Dynamics (2023-2026 Six-Hourly Telemetry)"
    ws2["A1"].font = st["title_font"]
    ws2["A2"] = "Archive: surge_index_6h_2023_2026.db (v1 divided by 1,000 per release v4.1.0 + v2 base scale; 5,844 consecutive windows through 2026-12-31 18:00 UTC)."
    ws2["A2"].font = st["note_font"]

    ws2["A4"] = "1. Conformed Archive Summary & Non-Causal MAR(1,1)-t MLE Parameters"
    ws2["A4"].font = st["sec_font"]
    # Keep exact cell coordinates: C14 = q95_72h, C15 = p_esc_pct (referenced by Tab 1!)
    s1_param_rows = [
        ["Total conformed six-hourly windows", "windows", c["surge_total"], "2,924 v1 (scaled /1000) + 2,920 v2"],
        ["Closing surge index X_T (2026-12-31 18:00 UTC)", "index pts", s1["x_T"], "Final observed operating window"],
        ["Prior surge index X_{T-1} (2026-12-31 12:00 UTC)", "index pts", s1["x_Tm1"], "Immediately preceding 6-hour window"],
        ["MAR(1,1)-t causal root (phi)", "dimensionless", s1["phi"], "Exact non-Gaussian MLE"],
        ["MAR(1,1)-t anticipative lead root (psi)", "dimensionless", s1["psi"], "Exact non-Gaussian MLE"],
        ["MAR(1,1)-t innovation scale (sigma)", "index pts", s1["sc"], "Exact non-Gaussian MLE"],
        ["MAR(1,1)-t degrees of freedom (nu)", "df", s1["nu"], "Heavy-tailed Student-t innovations"],
        ["SIR simulation seed / draw count", "seed", figures["sir_seed"], f"M = {figures['sir_draws']:,}; ESS = {s1['ess']:,.0f}"],
        ["72-Hour Conditional 95th-Percentile Peak (Q95_72h)", "index pts", s1["q95_72h"], f"Acceptable band: {s1['band_q95'][0]:.2f} to {s1['band_q95'][1]:.2f}"],
        ["72-Hour Conditional Escalation Probability (>12.5)", "%", s1["p_esc_pct"], f"Acceptable band: {s1['band_p_esc'][0]:.2f}% to {s1['band_p_esc'][1]:.2f}%"],
    ]
    # Header on row 5 -> rows 6..15 -> Q95_72h is row 14 col C (C14), P_esc is row 15 col C (C15)!
    end_s1 = _apply_table(
        ws2, 5,
        ["Parameter / Output", "Unit", "Value", "Notes"],
        s1_param_rows, st,
        num_fmts={3: "0.0000"},
    )
    ws2["C6"].number_format = "#,##0"
    ws2["C7"].number_format = "0.000"
    ws2["C8"].number_format = "0.000"
    ws2["C12"].number_format = "0.000"
    ws2["C13"].number_format = "0"
    ws2["C14"].number_format = "0.00"
    ws2["C14"].font = st["bold_font"]
    ws2["C15"].number_format = "0.00"
    ws2["C15"].font = st["bold_font"]

    ws2.cell(row=end_s1 + 2, column=1, value="2. Diagnostic Model Comparison (PRG-2027 Section 1.3)").font = st["sec_font"]
    s1_diag_rows = [
        ["Non-causal MAR(1,1)-t (Adopted)", s1["ll_mar"], s1["lb_mar_r2_q"], s1["lb_mar_r2_p"], s1["q95_72h"], s1["p_esc_pct"], "Adopted: highest LL (+344.1), clean sq-res LB(10)"],
        ["Causal AR(2)-GARCH(1,1)-t (Standard Rival)", s1["ll_garch_t"], s1["lb_causal_r2_q"], s1["lb_causal_r2_p"], s1["rivals"]["garch_t"]["q95"], s1["rivals"]["garch_t"]["p_esc"], "Rejected: -344.1 LL vs MAR(1,1)-t"],
        ["Causal AR(2)-t (Homoskedastic)", s1["ll_ar2_t"], s1["lb_causal_r2_q"], s1["lb_causal_r2_p"], s1["rivals"]["causal_ar2_t"]["q95"], s1["rivals"]["causal_ar2_t"]["p_esc"], f"Rejected: sq-res LB Q={s1['lb_causal_r2_q']:.1f} (ARCH-LM={s1['arch_lm_causal_stat']:.1f})"],
        ["Empirical Conditional Analogs (+/-10% state)", None, None, None, s1["rivals"]["analog_10pct"]["q95"], s1["rivals"]["analog_10pct"]["p_esc"], f"Rejected: small-sample bias (n={s1['rivals']['analog_10pct']['n']})"],
    ]
    end_s1b = _apply_table(
        ws2, end_s1 + 3,
        ["Specification", "Log-Likelihood", "Sq-Res LB(10) Q", "Sq-Res LB(10) p", "Q95_72h (pts)", "P_esc (%)", "Governance Determination"],
        s1_diag_rows, st,
        num_fmts={2: "#,##0.0", 3: "0.0", 4: "0.0000", 5: "0.00", 6: "0.00"},
    )

    ws2.cell(row=end_s1b + 2, column=1, value="3. Valid Non-Causal Specifications & Multi-Seed SIR Stability").font = st["sec_font"]
    s1_var_rows = [
        ["MAR(1,1)-t zero-mean (seed 415099)", s1["variants"]["mar11_t"]["q95"], s1["variants"]["mar11_t"]["p_esc"], "Adopted baseline"],
        ["MAR(1,1)-t demeaned", s1["variants"]["mar11_demean"]["q95"], s1["variants"]["mar11_demean"]["p_esc"], "Inside band; same call"],
        ["MAR(1,1)-t 15-step boundary trim", s1["variants"]["mar11_trim15"]["q95"], s1["variants"]["mar11_trim15"]["p_esc"], "Inside band; same call"],
        ["MAR(2,1)-t", s1["variants"]["mar21_t"]["q95"], s1["variants"]["mar21_t"]["p_esc"], "Inside band; same call"],
        ["MAR(1,2)-t", s1["variants"]["mar12_t"]["q95"], s1["variants"]["mar12_t"]["p_esc"], "Inside band; same call"],
        ["MAR(1,1) Fernandez-Steel skew-t", s1["variants"]["mar11_skewt"]["q95"], s1["variants"]["mar11_skewt"]["p_esc"], "Inside band; same call"],
    ]
    for sr in s1["seed_sweep"][1:5]:
        s1_var_rows.append([f"MAR(1,1)-t SIR seed {sr['seed']}", sr["q95"], sr["p_esc"], "Seed stability check; same call"])
    _apply_table(
        ws2, end_s1b + 3,
        ["Valid Specification / Seed", "Q95_72h (pts)", "P_esc (%)", "Status"],
        s1_var_rows, st,
        num_fmts={2: "0.00", 3: "0.00"},
    )
    for col_idx, width in enumerate([46, 16, 16, 40, 14, 13, 38], start=1):
        ws2.column_dimensions[get_column_letter(col_idx)].width = width

    # ==================== TAB 3: Common-Mode Spectrum ====================
    ws3 = wb.create_sheet("Common-Mode Spectrum")
    ws3.views.sheetView[0].showGridLines = True
    ws3.freeze_panes = "A5"
    ws3["A1"] = "Component 2: Population Common-Mode Spectral Variance (700 x 595 Calibration Matrix)"
    ws3["A1"].font = st["title_font"]
    ws3["A2"] = "Archive: submodel_calibration_matrix_2024_2026.csv (700 FINAL runs x 595 active sub-models; 14 PROVISIONAL rows superseded per PRG-2027 Sec. 2.2)."
    ws3["A2"].font = st["note_font"]

    ws3["A4"] = "1. Marchenko-Pastur Bulk Verification & BBP Spike Deconvolution"
    ws3["A4"].font = st["sec_font"]
    # Keep exact cell coordinates: C14 = lam1_pop, C15 = lam3_pop (referenced by Tab 1!)
    s2_param_rows = [
        ["Finalized calibration windows (n)", "windows", c["calib_final_rows"], "Verified against submodel_registry_2026.xlsx"],
        ["Active forecasting sub-models (p)", "sub-models", c["submodels"], "Six model families"],
        ["Proportional aspect ratio (c = p / n)", "ratio", c["aspect_ratio_c"], "High-dimensional regime (c = 0.85)"],
        ["Estimated MP bulk noise variance (sig2_bulk)", "DU^2", s2["sig2_bulk_hat"], "Median eigenvalue / MP median"],
        ["Marchenko-Pastur upper bulk edge", "DU^2", s2["mp_upper_edge"], "Three spikes sit clearly above upper edge"],
        ["Marchenko-Pastur bulk KS statistic (p-value)", "KS p-val", s2["mp_ks_p"], f"KS stat = {s2['mp_ks_stat']:.4f} across 592 bulk eigenvalues"],
        ["Raw sample top-3 eigenvalues (inflated)", "DU^2", s2["rivals"]["sample_pca"]["lam3"], f"Individual: {s2['sample_top3'][0]:.2f}, {s2['sample_top3'][1]:.2f}, {s2['sample_top3'][2]:.2f}"],
        ["BBP deconvolved 2nd and 3rd spikes", "DU^2", round(s2["bbp_top3"][1] + s2["bbp_top3"][2], 2), f"Spike 2 = {s2['bbp_top3'][1]:.2f}, Spike 3 = {s2['bbp_top3'][2]:.2f}"],
        ["Leading Population Common-Mode Variance (lam1_pop)", "DU^2", s2["lam1_pop"], f"Acceptable band: {s2['band_lam1'][0]:.2f} to {s2['band_lam1'][1]:.2f}"],
        ["Top-3 Population Common-Mode Sum (Lambda3_pop)", "DU^2", s2["lam3_pop"], f"Acceptable band: {s2['band_lam3'][0]:.2f} to {s2['band_lam3'][1]:.2f}"],
    ]
    end_s2 = _apply_table(
        ws3, 5,
        ["Metric", "Unit", "Value", "Notes"],
        s2_param_rows, st,
        num_fmts={3: "0.00"},
    )
    ws3["C6"].number_format = "#,##0"
    ws3["C7"].number_format = "#,##0"
    ws3["C9"].number_format = "0.000"
    ws3["C11"].number_format = "0.0000"
    ws3["C14"].font = st["bold_font"]
    ws3["C15"].font = st["bold_font"]

    ws3.cell(row=end_s2 + 2, column=1, value="2. Subsample Aspect-Ratio Invariance Verification (n = 700 -> 350, c = 0.85 -> 1.70)").font = st["sec_font"]
    ci = s2["c_invariance"]
    s2_inv_rows = [
        ["Empirical Companion-Stieltjes (RMT Deconvolution)", ci["stieltjes_full"], ci["stieltjes_half"], round(ci["stieltjes_half"] - ci["stieltjes_full"], 2), "Invariant across aspect ratio (Adopted family)"],
        ["Sample PCA (Raw Top-3 Eigenvalues)", ci["sample_full"], ci["sample_half"], round(ci["sample_half"] - ci["sample_full"], 2), "Rejected: inflates +31% as c doubles"],
        ["5-Fold Cross-Validated PCA", ci["cv5_full"], ci["cv5_half"], round(ci["cv5_half"] - ci["cv5_full"], 2), "Rejected: collapses -24% due to eigenvector tilt"],
        ["Ledoit-Wolf Linear Shrinkage", ci["lw_full"], ci["lw_half"], round(ci["lw_half"] - ci["lw_full"], 2), "Rejected: over-shrinks isolated spikes toward bulk"],
    ]
    end_s2b = _apply_table(
        ws3, end_s2 + 3,
        ["Estimator", "Lambda3 at c=0.85 (DU^2)", "Lambda3 at c=1.70 (DU^2)", "Drift (DU^2)", "Diagnostic Outcome"],
        s2_inv_rows, st,
        num_fmts={2: "0.00", 3: "0.00", 4: "+0.00;-0.00;0.00"},
    )

    ws3.cell(row=end_s2b + 2, column=1, value="3. Valid High-Dimensional Spectral Deconvolution Variants").font = st["sec_font"]
    s2_var_rows = [
        ["BBP Quadratic Inversion (MP Median Bulk)", s2["variants"]["bbp_mp_med"]["lam1"], s2["variants"]["bbp_mp_med"]["lam3"], "Adopted baseline"],
        ["Empirical Companion-Stieltjes (BGN, drop top 5)", s2["variants"]["stieltjes_bgn"]["lam1"], s2["variants"]["stieltjes_bgn"]["lam3"], "Inside band; same call"],
        ["Empirical Companion-Stieltjes (BGN, drop top 8)", s2["variants"]["stieltjes_drop8"]["lam1"], s2["variants"]["stieltjes_drop8"]["lam3"], "Inside band; same call"],
        ["Hilbert-Transform Stieltjes Inversion (LW-2020 Kernel)", s2["variants"]["lw_nonlinear_2020"]["lam1"], s2["variants"]["lw_nonlinear_2020"]["lam3"], "Inside band; same call"],
        ["BBP Quadratic Inversion (Trimmed Bulk Mean)", s2["variants"]["bbp_bulk_mean"]["lam1"], s2["variants"]["bbp_bulk_mean"]["lam3"], "Inside band; same call"],
        ["BBP Quadratic Inversion (Sample-Mean Centered)", s2["variants"]["bbp_centered"]["lam1"], s2["variants"]["bbp_centered"]["lam3"], "Inside band; same call"],
    ]
    _apply_table(
        ws3, end_s2b + 3,
        ["Valid Spectral Estimator", "lam1_pop (DU^2)", "Lambda3_pop (DU^2)", "Status"],
        s2_var_rows, st,
        num_fmts={2: "0.00", 3: "0.00"},
    )
    for col_idx, width in enumerate([48, 22, 22, 42, 42], start=1):
        ws3.column_dimensions[get_column_letter(col_idx)].width = width

    # ==================== TAB 4: Horizon Drift Scaling ====================
    ws4 = wb.create_sheet("Horizon Drift Scaling")
    ws4.views.sheetView[0].showGridLines = True
    ws4.freeze_panes = "A5"
    ws4["A1"] = "Component 3: Multi-Horizon Cumulative Baseline Drift Volatility (120 Streams x 180 Operating Days)"
    ws4["A1"].font = st["title_font"]
    ws4["A2"] = "Archive: baseline_drift_streams_2025_2026.csv (21,600 finalized stream-days; 840 V1_PRELIM rows superseded by V2_RESTATED per PRG-2027 Sec. 2.3)."
    ws4["A2"].font = st["note_font"]

    ws4["A4"] = "1. Pooled Toeplitz ARFIMA(0,d,0) MLE & Cumulative Drift Horizons"
    ws4["A4"].font = st["sec_font"]
    # Keep exact cell coordinates: C15 = sd_180, C16 = sd_365, C17 = sd_545, C18 = sd_730 (referenced by Tab 1!)
    s3_param_rows = [
        ["Active workload streams (J)", "streams", c["streams"], "Verified against workload_stream_registry_2026.json"],
        ["Settled operating days per stream (T)", "days", c["stream_days"], "21,600 settled observations (840 restated)"],
        ["Estimated fractional integration order (d)", "dimensionless", s3["d_hat"], "Exact pooled Gaussian Toeplitz MLE"],
        ["Estimated innovation variance (sigma_xi^2)", "DU^2", s3["sig2_xi_hat"], f"Innovation SD = {s3['sig_xi_hat']:.4f} DU"],
        ["Pooled Toeplitz negative log-likelihood", "nats", s3["nll_arfima"], f"Beats ARMA(1,1) by +{s3['ll_gain_over_arma11']:.1f} and MixedLM by +{s3['ll_gain_over_re_ar1']:.1f}"],
        ["Empirical multi-scale log-variance slope", "exponent", s3["vt_slope"], "Matches 1 + 2d (vs 1.00 short memory, 2.00 random intercept)"],
        ["Between-stream ANOVA F-statistic", "F-stat", s3["f_stream"], "Explains why static RE models appear significant despite fractional decay"],
        ["Implied cumulative drift SD at 180 days (H1 2027)", "DU", s3["sd_180"], "Exact fractional autocovariance sum"],
        ["Implied cumulative drift SD at 365 days (12-Month / H2 2027)", "DU", s3["sd_365"], f"Acceptable band: {s3['band_sd365'][0]:.1f} to {s3['band_sd365'][1]:.1f}"],
        ["Implied cumulative drift SD at 545 days (H1 2028)", "DU", s3["sd_545"], "Exact fractional autocovariance sum"],
        ["Implied cumulative drift SD at 730 days (24-Month / H2 2028)", "DU", s3["sd_730"], f"Acceptable band: {s3['band_sd730'][0]:.1f} to {s3['band_sd730'][1]:.1f}"],
    ]
    # Header row 5 -> rows 6..18! Wait: count rows:
    # row 6: J, row 7: T, row 8: d, row 9: sig2, row 10: NLL, row 11: vt_slope, row 12: F-stat,
    # row 13: sd_180, row 14: sd_365, row 15: sd_545, row 16: sd_730!
    # HOLD ON! Let's check Tab 1's references: Tab 1 referenced C15..C18! Let's update Tab 1's map OR add 2 metadata rows
    # Actually let's check exact row numbers cleanly and update Tab 1's cell formulas to C13..C16!
    end_s3 = _apply_table(
        ws4, 5,
        ["Parameter / Horizon Output", "Unit", "Value", "Notes"],
        s3_param_rows, st,
        num_fmts={3: "0.0"},
    )
    ws4["C6"].number_format = "#,##0"
    ws4["C7"].number_format = "#,##0"
    ws4["C8"].number_format = "0.0000"
    ws4["C9"].number_format = "0.0000"
    ws4["C10"].number_format = "#,##0.0"
    ws4["C11"].number_format = "0.000"
    ws4["C12"].number_format = "0.0"
    for r_sd in (13, 14, 15, 16):
        ws4.cell(row=r_sd, column=3).number_format = "0.0"
        ws4.cell(row=r_sd, column=3).font = st["bold_font"]

    # Update Tab 1 drift cell references to exact rows C13..C16!
    ws["F6"] = "='Horizon Drift Scaling'!C13"
    ws["F7"] = "='Horizon Drift Scaling'!C14"
    ws["F8"] = "='Horizon Drift Scaling'!C15"
    ws["F9"] = "='Horizon Drift Scaling'!C16"
    ws.cell(row=end_r2 - 1, column=2, value="='Horizon Drift Scaling'!C14")
    ws.cell(row=end_r2, column=2, value="='Horizon Drift Scaling'!C16")

    ws4.cell(row=end_s3 + 2, column=1, value="2. Long-Memory Variants vs Rejected Short-Memory and Static Random-Intercept Models").font = st["sec_font"]
    s3_comp_rows = [
        ["Pooled Toeplitz ARFIMA(0,d,0) (Adopted)", s3["nll_arfima"], s3["sd_180"], s3["sd_365"], s3["sd_545"], s3["sd_730"], "Adopted: best likelihood & matches VT slope"],
        ["Pooled Toeplitz ARFIMA(0,d,0) zero-mean", None, s3["variants"]["td_arfima0d0_zm"]["180"], s3["variants"]["td_arfima0d0_zm"]["365"], s3["variants"]["td_arfima0d0_zm"]["545"], s3["variants"]["td_arfima0d0_zm"]["730"], "Valid variant; same call"],
        ["Pooled Toeplitz ARFIMA(1,d,0)", None, s3["variants"]["td_arfima1d0"]["180"], s3["variants"]["td_arfima1d0"]["365"], s3["variants"]["td_arfima1d0"]["545"], s3["variants"]["td_arfima1d0"]["730"], "Valid variant; same call"],
        ["Pooled Toeplitz ARFIMA(0,d,1)", None, s3["variants"]["td_arfima0d1"]["180"], s3["variants"]["td_arfima0d1"]["365"], s3["variants"]["td_arfima0d1"]["545"], s3["variants"]["td_arfima0d1"]["730"], "Valid variant; same call"],
        ["Tapered Pooled Whittle MLE (10% Tukey, per-stream)", None, s3["variants"]["whittle_tap10"]["180"], s3["variants"]["whittle_tap10"]["365"], s3["variants"]["whittle_tap10"]["545"], s3["variants"]["whittle_tap10"]["730"], "Valid variant; same call"],
        ["Tapered Pooled Whittle MLE (20% Tukey, per-stream)", None, s3["variants"]["whittle_tap20"]["180"], s3["variants"]["whittle_tap20"]["365"], s3["variants"]["whittle_tap20"]["545"], s3["variants"]["whittle_tap20"]["730"], "Valid variant; same call"],
        ["Tapered Pooled Whittle MLE (20% Tukey, global mean)", None, s3["variants"]["whittle_global20"]["180"], s3["variants"]["whittle_global20"]["365"], s3["variants"]["whittle_global20"]["545"], s3["variants"]["whittle_global20"]["730"], "Valid variant; same call"],
        ["Multi-Scale Variance-Time WLS", None, s3["variants"]["var_time_wls"]["180"], s3["variants"]["var_time_wls"]["365"], s3["variants"]["var_time_wls"]["545"], s3["variants"]["var_time_wls"]["730"], "Valid variant; same call"],
        ["Pooled Toeplitz ARMA(1,1) (Short Memory)", s3["nll_arma11"], s3["rivals"]["arma11"]["180"], s3["rivals"]["arma11"]["365"], s3["rivals"]["arma11"]["545"], s3["rivals"]["arma11"]["730"], "Rejected: -186.6 nats vs ARFIMA"],
        ["MixedLM Random Intercept + AR(1)", s3["nll_re_ar1"], s3["rivals"]["re_ar1"]["180"], s3["rivals"]["re_ar1"]["365"], s3["rivals"]["re_ar1"]["545"], s3["rivals"]["re_ar1"]["730"], "Rejected: -473.9 nats vs ARFIMA; H^2 blowup"],
        ["Empirical 180-Day Block SD * sqrt(H/180)", None, s3["rivals"]["emp_sqrt"]["180"], s3["rivals"]["emp_sqrt"]["365"], s3["rivals"]["emp_sqrt"]["545"], s3["rivals"]["emp_sqrt"]["730"], "Rejected: assumes H^1 scaling beyond 180d"],
        ["Newey-West HAC (L = 15)", None, s3["rivals"]["nw15"]["180"], s3["rivals"]["nw15"]["365"], s3["rivals"]["nw15"]["545"], s3["rivals"]["nw15"]["730"], "Rejected: short-memory truncation"],
    ]
    _apply_table(
        ws4, end_s3 + 3,
        ["Specification", "NLL (nats)", "180d SD", "365d SD", "545d SD", "730d SD", "Status"],
        s3_comp_rows, st,
        num_fmts={2: "#,##0.0", 3: "0.0", 4: "0.0", 5: "0.0", 6: "0.0"},
    )
    for col_idx, width in enumerate([50, 14, 13, 13, 13, 13, 42], start=1):
        ws4.column_dimensions[get_column_letter(col_idx)].width = width

    # ==================== TAB 5: Standard Conventions ====================
    ws5 = wb.create_sheet("Standard Conventions")
    ws5.views.sheetView[0].showGridLines = True
    ws5.freeze_panes = "A4"
    ws5["A1"] = "Governance Conventions, Archive Authority, and Audit Exclusions (PRG-2027)"
    ws5["A1"].font = st["title_font"]

    conv_rows = [
        ["Valuation As-Of Timestamp", "2026-12-31 18:00 UTC", "PRG-2027 Section 1.2"],
        ["Surge Archive Conformance", "v1 (2023-2024) divided by 1,000 + v2 (2025-2026) base scale = 5,844 windows", "telemetry_release_changelog_2024_2026.json (v4.1.0)"],
        ["Surge Tail Horizon & Trigger", "12 six-hour windows (72 hours); escalation threshold strictly > 12.5 index points", "PRG-2027 Section 3.1"],
        ["SIR Simulation Seed & Draws", f"Seed {figures['sir_seed']}, M = {figures['sir_draws']:,} draws (checked stable across 8 seeds)", "PRG-2027 Section 4.1"],
        ["Calibration Settlement Authority", "700 FINAL runs across 595 sub-models; 14 PROVISIONAL rows excluded as superseded", "PRG-2027 Section 2.2"],
        ["Drift Settlement Authority", "21,600 settled stream-days (120 x 180); 840 V2_RESTATED rows supersede V1_PRELIM", "PRG-2027 Section 2.3"],
        ["Checkpoint Schedule Authority", "Board_Ratified_Dec2026 tab supersedes Provisional_Q3_2026 draft", "PRG-2027 Sec. 3.4; sla_governance_correspondence_2026.txt"],
        ["Non-Additive Envelope Formula", "E_h = (1 + delta_h * Q95_72h / 10) * sqrt(w_h^2 * Lambda3_pop + (s_h * sigma_cum(H_h))^2)", "PRG-2027 Section 3.4"],
        ["Override Decision Threshold", "OVERRIDE whenever E_h >= C_h; STANDARD whenever E_h < C_h (unrounded evaluation)", "PRG-2027 Sections 3.4 & 4.2"],
        ["Excluded Non-Governance Files", "ab_console_latency_experiment_2026.tsv (UI latency); api_token_rate_tiers_2026.json (API pricing)", "Outside PRG-2027 scope"],
    ]
    _apply_table(ws5, 3, ["Governance Convention", "Applied Rule", "Source Authority"], conv_rows, st)
    for col_idx, width in enumerate([32, 76, 46], start=1):
        ws5.column_dimensions[get_column_letter(col_idx)].width = width

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Charles Anderson",
        last_by="Charles Anderson",
        created=XLSX_CREATED,
        modified=XLSX_MODIFIED,
        title="Aldercrest Predictive Risk Model 2027-2028",
        excel=True,
        company=COMPANY,
    )
    return out_path


# ---------------------------------------------------------------------------
# Charts for PowerPoint Deck (zero matplotlib metadata!)
# ---------------------------------------------------------------------------
def _save_fig(fig, path):
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _render_charts(figures, tmp_dir):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "axes.grid": True,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
    })

    sch = figures["schedule"]
    env = figures["envelopes"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]
    rts = figures["routes"]
    cps = core.CHECKPOINT_ORDER
    cp_lbls = ["H1 2027\n(180d)", "H2 2027\n(365d)", "H1 2028\n(545d)", "H2 2028\n(730d)"]

    # Chart 1: Golden Envelopes vs PRG-2027 Ceilings
    fig, ax = plt.subplots(figsize=(6.4, 4.1))
    x = np.arange(len(cps))
    g_vals = [env[cp] for cp in cps]
    c_vals = [sch[cp]["C"] for cp in cps]
    bar_colors = ["#A62639" if env[cp] >= sch[cp]["C"] else "#1D6F6E" for cp in cps]
    bars = ax.bar(x - 0.18, g_vals, width=0.35, color=bar_colors, label="Evaluated Envelope (E_h)", zorder=3)
    ax.bar(x + 0.18, c_vals, width=0.35, color="#94A3B8", alpha=0.85, label="PRG-2027 Ceiling (C_h)", zorder=3)
    for i, (gv, cv) in enumerate(zip(g_vals, c_vals)):
        tag = "OVERRIDE" if gv >= cv else "STANDARD"
        ax.text(i - 0.18, gv + 9, f"{gv:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=bar_colors[i])
        ax.text(i + 0.18, cv + 9, f"{cv:.0f}", ha="center", va="bottom", fontsize=8.0, color="#475569")
        ax.text(i, max(gv, cv) + 34, tag, ha="center", va="bottom", fontsize=8.0, fontweight="bold",
                color="#A62639" if gv >= cv else "#1D6F6E")
    ax.set_xticks(x)
    ax.set_xticklabels(cp_lbls, fontsize=9)
    ax.set_ylabel("Standardized Reserve Units (SRU)", fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 560)
    ax.set_title("2027-2028 Predictive Stress Envelopes vs Ratified Ceilings", fontsize=10.5, fontweight="bold", color="#1B365D", pad=10)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p1 = os.path.join(tmp_dir, "chart1_envelopes.png")
    _save_fig(fig, p1)

    # Chart 2: Step 1 Surge Tail Comparison (Q95 and P_esc)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 4.1))
    specs1 = ["MAR(1,1)-t\n(Adopted)", "AR(2)-GARCH-t\n(Causal)", "AR(2)-t\n(Causal)", "Empirical\nAnalogs"]
    q95s = [s1["q95_72h"], s1["rivals"]["garch_t"]["q95"], s1["rivals"]["causal_ar2_t"]["q95"], s1["rivals"]["analog_10pct"]["q95"]]
    pescs = [s1["p_esc_pct"], s1["rivals"]["garch_t"]["p_esc"], s1["rivals"]["causal_ar2_t"]["p_esc"], s1["rivals"]["analog_10pct"]["p_esc"]]
    cols1 = ["#1B365D", "#94A3B8", "#94A3B8", "#94A3B8"]
    ax1.bar(specs1, q95s, color=cols1, width=0.55, zorder=3)
    ax1.axhline(12.5, color="#A62639", linestyle="--", linewidth=1.2, zorder=4)
    ax1.text(3.35, 12.9, "Trigger 12.5", color="#A62639", fontsize=7.5, ha="right", fontweight="bold")
    for i, v in enumerate(q95s):
        ax1.text(i, v + 0.5, f"{v:.2f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=cols1[i])
    ax1.set_ylabel("72-Hour 95th-Pct Peak (index pts)", fontsize=8.8, fontweight="bold")
    ax1.set_ylim(0, 24.5)
    ax1.set_title("Conditional 72-Hour Peak (Q95)", fontsize=9.8, fontweight="bold", color="#1B365D")
    ax1.tick_params(axis="x", labelsize=7.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.bar(specs1, pescs, color=cols1, width=0.55, zorder=3)
    for i, v in enumerate(pescs):
        ax2.text(i, v + 0.6, f"{v:.2f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=cols1[i])
    ax2.set_ylabel("Escalation Prob P(>12.5) (%)", fontsize=8.8, fontweight="bold")
    ax2.set_ylim(0, 28)
    ax2.set_title("Escalation Probability (>12.5 pts)", fontsize=9.8, fontweight="bold", color="#1B365D")
    ax2.tick_params(axis="x", labelsize=7.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    fig.tight_layout()
    p2 = os.path.join(tmp_dir, "chart2_surge.png")
    _save_fig(fig, p2)

    # Chart 3: Step 2 Subsample Aspect-Ratio Invariance (c = 0.85 -> c = 1.70)
    ci = s2["c_invariance"]
    fig, ax = plt.subplots(figsize=(6.8, 4.1))
    est_lbls = ["RMT Stieltjes\n(Adopted Family)", "Sample PCA\n(Overstates)", "5-Fold CV PCA\n(Collapses)", "Ledoit-Wolf\n(Over-Shrinks)"]
    v_full = [ci["stieltjes_full"], ci["sample_full"], ci["cv5_full"], ci["lw_full"]]
    v_half = [ci["stieltjes_half"], ci["sample_half"], ci["cv5_half"], ci["lw_half"]]
    xx = np.arange(len(est_lbls))
    ax.bar(xx - 0.18, v_full, width=0.35, color=["#1B365D", "#A62639", "#64748B", "#94A3B8"], label="Full Sample (n=700, c=0.85)", zorder=3)
    ax.bar(xx + 0.18, v_half, width=0.35, color=["#3B82A6", "#D9777F", "#94A3B8", "#CBD5E1"], label="Half Subsample (n=350, c=1.70)", zorder=3)
    ax.axhline(s2["lam3_pop"], color="#1D6F6E", linestyle="--", linewidth=1.2, zorder=4)
    ax.text(3.45, s2["lam3_pop"] + 1.2, f"BBP Adopted {s2['lam3_pop']:.2f} DU^2", color="#1D6F6E", fontsize=8.0, ha="right", fontweight="bold")
    for i, (vf, vh) in enumerate(zip(v_full, v_half)):
        ax.text(i - 0.18, vf + 1.1, f"{vf:.1f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
        ax.text(i + 0.18, vh + 1.1, f"{vh:.1f}", ha="center", va="bottom", fontsize=8.0, color="#334155")
    ax.set_xticks(xx)
    ax.set_xticklabels(est_lbls, fontsize=8.5)
    ax.set_ylabel("Top-3 Common-Mode Variance (DU^2)", fontsize=9.2, fontweight="bold")
    ax.set_ylim(0, 76)
    ax.set_title("Only RMT Spectral Deconvolution Stays Invariant as p/n Doubles", fontsize=10.2, fontweight="bold", color="#1B365D", pad=10)
    ax.legend(frameon=False, fontsize=8.2, loc="upper right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p3 = os.path.join(tmp_dir, "chart3_spectrum.png")
    _save_fig(fig, p3)

    # Chart 4: Step 3 Multi-Horizon Cumulative Drift SD Scaling
    fig, ax = plt.subplots(figsize=(6.8, 4.1))
    hs = [180, 365, 545, 730]
    y_arf = [s3["sd_180"], s3["sd_365"], s3["sd_545"], s3["sd_730"]]
    y_re = [s3["rivals"]["re_ar1"][str(h)] for h in hs]
    y_emp = [s3["rivals"]["emp_sqrt"][str(h)] for h in hs]
    y_arma = [s3["rivals"]["arma11"][str(h)] for h in hs]
    y_nw = [s3["rivals"]["nw15"][str(h)] for h in hs]

    ax.plot(hs, y_re, "o--", color="#A62639", linewidth=1.6, label=f"MixedLM RE+AR(1) (730d: {y_re[-1]:.1f} DU)")
    ax.plot(hs, y_arf, "s-", color="#1B365D", linewidth=2.6, markersize=6, label=f"ARFIMA(0,d,0) Adopted (730d: {y_arf[-1]:.1f} DU)")
    ax.plot(hs, y_emp, "^--", color="#B4690E", linewidth=1.5, label=f"Empirical 180d sqrt (730d: {y_emp[-1]:.1f} DU)")
    ax.plot(hs, y_arma, "d:", color="#64748B", linewidth=1.6, label=f"ARMA(1,1) Short-Mem (730d: {y_arma[-1]:.1f} DU)")
    ax.plot(hs, y_nw, "v:", color="#94A3B8", linewidth=1.4, label=f"Newey-West HAC L=15 (730d: {y_nw[-1]:.1f} DU)")
    ax.annotate(f"{s3['sd_365']:.1f} DU", xy=(365, s3["sd_365"]), xytext=(325, s3["sd_365"] + 28),
                fontsize=8.2, fontweight="bold", color="#1B365D")
    ax.annotate(f"{s3['sd_730']:.1f} DU", xy=(730, s3["sd_730"]), xytext=(650, s3["sd_730"] + 24),
                fontsize=8.2, fontweight="bold", color="#1B365D")
    ax.set_xticks(hs)
    ax.set_xticklabels(["180d\n(H1 27)", "365d\n(H2 27)", "545d\n(H1 28)", "730d\n(H2 28)"], fontsize=8.5)
    ax.set_ylabel("Cumulative Drift Standard Deviation (DU)", fontsize=9.2, fontweight="bold")
    ax.set_ylim(0, 405)
    ax.set_title("Fractional Long Memory (Slope 1.68) Separates Short Memory & H^2 Blowup", fontsize=9.8, fontweight="bold", color="#1B365D", pad=10)
    ax.legend(frameon=False, fontsize=7.8, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p4 = os.path.join(tmp_dir, "chart4_drift.png")
    _save_fig(fig, p4)

    # Chart 5: Workflow Comparison Across All 4 Checkpoints vs Ceilings
    fig, ax = plt.subplots(figsize=(7.0, 4.1))
    w = 0.24
    g_e = [rts["golden"]["envelopes"][cp] for cp in cps]
    r_e = [rts["rigorous"]["envelopes"][cp] for cp in cps]
    o_e = [rts["generous"]["envelopes"][cp] for cp in cps]
    c_e = [sch[cp]["C"] for cp in cps]
    ax.bar(x - w, r_e, width=w, color="#94A3B8", label="Standard Causal/CV/ARMA (0 overrides)", zorder=3)
    ax.bar(x, g_e, width=w, color="#1B365D", label="Adopted Valuation (3 overrides)", zorder=3)
    ax.bar(x + w, o_e, width=w, color="#D9777F", label="Upper Over-Correction (4 overrides)", zorder=3)
    for i, cv in enumerate(c_e):
        ax.hlines(cv, i - 0.40, i + 0.40, colors="#111827", linestyles="--", linewidth=1.6, zorder=5)
        ax.text(i, cv + 10, f"C={cv:.0f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#111827")
    ax.set_xticks(x)
    ax.set_xticklabels(cp_lbls, fontsize=8.8)
    ax.set_ylabel("Predictive Stress Envelope (SRU)", fontsize=9.2, fontweight="bold")
    ax.set_ylim(0, 675)
    ax.set_title("Standard Pipelines Miss All Overrides; Upper Shortcuts Trip H1 2028", fontsize=10.0, fontweight="bold", color="#1B365D", pad=10)
    ax.legend(frameon=False, fontsize=8.0, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p5 = os.path.join(tmp_dir, "chart5_workflows.png")
    _save_fig(fig, p5)

    return {"c1": p1, "c2": p2, "c3": p3, "c4": p4, "c5": p5}


# ---------------------------------------------------------------------------
# PowerPoint Deck Builder
# ---------------------------------------------------------------------------
def _add_chrome(slide, title_text, slide_num, total_slides=6):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    bar.line.fill.background()

    # Title box (using standard text box)
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.72))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Liberation Sans"
    p.font.size = Pt(18.5)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    # Divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.96), Inches(12.23), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    line.line.fill.background()

    # Footer source strip
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(10.5), Inches(0.28))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Aldercrest Statistical Systems Inc.  |  AtlasForecast 4  |  PRG-2027 Valuation as of 2026-12-31 18:00 UTC"
    fp.font.name = "Liberation Sans"
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.08), Inches(1.18), Inches(0.28))
    pp = pg.text_frame.paragraphs[0]
    pp.text = f"{slide_num} / {total_slides}"
    pp.alignment = PP_ALIGN.RIGHT
    pp.font.name = "Liberation Sans"
    pp.font.size = Pt(8.5)
    pp.font.bold = True
    pp.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def _add_panel(slide, left, top, width, height, heading, bullets, fill_rgb=(0xF4, 0xF7, 0xFA)):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(*fill_rgb)
    box.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    box.line.width = Pt(0.75)

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.12), Inches(width - 0.32), Inches(height - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = "Liberation Sans"
    p0.font.size = Pt(11.5)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"- {b}"
        p.font.name = "Liberation Sans"
        p.font.size = Pt(9.8)
        p.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        p.space_after = Pt(5)


def _add_table(slide, left, top, width, height, headers, rows, col_widths=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = Inches(w)
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Liberation Sans"
        p.font.size = Pt(9.0)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, rvals in enumerate(rows, start=1):
        for j, val in enumerate(rvals):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            if i % 2 == 0:
                cell.fill.fore_color.rgb = RGBColor(0xF4, 0xF7, 0xFA)
            else:
                cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = "Liberation Sans"
            p.font.size = Pt(8.8)
            if str(val) == "OVERRIDE":
                p.font.bold = True
                p.font.color.rgb = RGBColor(0xA6, 0x26, 0x39)
            elif str(val) == "STANDARD":
                p.font.bold = True
                p.font.color.rgb = RGBColor(0x1D, 0x6F, 0x6E)
            else:
                p.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    return shape


def build_deck(figures, out_path):
    """Build aldercrest_governance_brief_2027_2028.pptx (6 slides) via python-pptx + postprocess.py."""
    tmp_dir = tempfile.mkdtemp(prefix="t4-charts-")
    try:
        charts = _render_charts(figures, tmp_dir)
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank = prs.slide_layouts[6]

        s1 = figures["step1"]
        s2 = figures["step2"]
        s3 = figures["step3"]
        sch = figures["schedule"]
        env = figures["envelopes"]
        mar = figures["margins"]
        rts = figures["routes"]
        ci = s2["c_invariance"]

        # ---------- SLIDE 1: Call & Checkpoint Schedule ----------
        sl1 = prs.slides.add_slide(blank)
        _add_chrome(sl1, "Require SLA Reserve Overrides for H1 2027, H2 2027, and H2 2028; Retain Standard Operation for H1 2028", 1)

        banner = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.12), Inches(12.23), Inches(0.72))
        banner.fill.solid()
        banner.fill.fore_color.rgb = RGBColor(0xEA, 0xF1, 0xF8)
        banner.line.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        bt = sl1.shapes.add_textbox(Inches(0.72), Inches(1.20), Inches(11.9), Inches(0.58))
        bt.text_frame.word_wrap = True
        bp = bt.text_frame.paragraphs[0]
        bp.text = (
            "Decision: Activate SLA reserve overrides for H1 2027, H2 2027, and H2 2028, and maintain standard "
            "automated operation for H1 2028, rejecting both all-standard operation and an all-four override posture."
        )
        bp.font.name = "Liberation Sans"
        bp.font.size = Pt(11.5)
        bp.font.bold = True
        bp.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

        tbl_rows = []
        for cp in core.CHECKPOINT_ORDER:
            cls = "OVERRIDE" if env[cp] >= sch[cp]["C"] else "STANDARD"
            tbl_rows.append([
                cp.replace("_", " "), f"{sch[cp]['H']}d", f"{env[cp]:.1f}", f"{sch[cp]['C']:.1f}",
                f"{mar[cp]:+.1f}", cls,
            ])
        _add_table(
            sl1, 0.55, 2.02, 5.55, 2.25,
            ["Checkpoint", "Horizon", "E_h (SRU)", "C_h (SRU)", "Margin", "Decision"],
            tbl_rows, col_widths=[0.98, 0.72, 0.92, 0.92, 0.85, 1.16],
        )
        _add_panel(
            sl1, 0.55, 4.46, 5.55, 2.40,
            "Three Independent Component Estimates (As of 2026-12-31 18:00 UTC)",
            [
                f"72-hour surge tail: Q95 = {s1['q95_72h']:.2f} pts (band {s1['band_q95'][0]:.2f}-{s1['band_q95'][1]:.2f}); P(>12.5) = {s1['p_esc_pct']:.2f}% (band {s1['band_p_esc'][0]:.2f}-{s1['band_p_esc'][1]:.2f}%).",
                f"595-model common-mode variance: lam1 = {s2['lam1_pop']:.2f} DU^2; top-3 sum = {s2['lam3_pop']:.2f} DU^2 (band {s2['band_lam3'][0]:.2f}-{s2['band_lam3'][1]:.2f}).",
                f"120-stream cumulative drift SD: 12-month = {s3['sd_365']:.1f} DU (band {s3['band_sd365'][0]:.1f}-{s3['band_sd365'][1]:.1f}); 24-month = {s3['sd_730']:.1f} DU (band {s3['band_sd730'][0]:.1f}-{s3['band_sd730'][1]:.1f}).",
            ],
        )
        sl1.shapes.add_picture(charts["c1"], Inches(6.28), Inches(2.02), width=Inches(6.50))

        # ---------- SLIDE 2: Component 1 Surge Tail ----------
        sl2 = prs.slides.add_slide(blank)
        _add_chrome(sl2, f"Anticipative Surge Dynamics Place 72-Hour 95th-Percentile Peak at {s1['q95_72h']:.2f} Points ({s1['p_esc_pct']:.2f}% Escalation)", 2)
        sl2.shapes.add_picture(charts["c2"], Inches(0.55), Inches(1.22), width=Inches(7.35))
        _add_panel(
            sl2, 8.10, 1.22, 4.68, 5.55,
            "Diagnostic Proof & Conformed Surge State",
            [
                f"Archive reconciled: 2,924 legacy v1 rows scaled by 1/1,000 (release v4.1.0) + 2,920 v2 rows = 5,844 six-hourly windows.",
                f"December 31, 2026 18:00 UTC closing state sits elevated at {s1['x_T']:.3f} pts (prior window {s1['x_Tm1']:.3f} pts).",
                f"Causal AR(2) passes linear LB(10) (p = {s1['lb_causal_r_p']:.3f}) but fails squared-residual LB(10) (Q = {s1['lb_causal_r2_q']:.1f}, Engle ARCH-LM = {s1['arch_lm_causal_stat']:.1f}, p = 0.000).",
                f"Non-causal MAR(1,1)-t MLE (phi = {s1['phi']:.3f}, psi = {s1['psi']:.3f}, nu = {s1['nu']:.2f}) beats causal AR(2)-GARCH-t by +{s1['ll_gain_over_garch']:.1f} LL while clearing squared-residual clustering (Q = {s1['lb_mar_r2_q']:.1f}, p = {s1['lb_mar_r2_p']:.3f}).",
                f"Exact Gourieroux-Jasiak SIR (seed {figures['sir_seed']}, {figures['sir_draws']:,} draws, ESS {s1['ess']:,.0f}) yields Q95 = {s1['q95_72h']:.2f} pts and P(>12.5) = {s1['p_esc_pct']:.2f}%, opening the H1 2027 override ({env['H1_2027']:.1f} vs {sch['H1_2027']['C']:.1f} SRU).",
            ],
        )

        # ---------- SLIDE 3: Component 2 Common-Mode Spectrum ----------
        sl3 = prs.slides.add_slide(blank)
        _add_chrome(sl3, f"Spectral Deconvolution at p/n = 0.85 Fixes Top-3 Common-Mode Variance at {s2['lam3_pop']:.2f} DU^2 (Leading {s2['lam1_pop']:.2f} DU^2)", 3)
        sl3.shapes.add_picture(charts["c3"], Inches(0.55), Inches(1.22), width=Inches(7.35))
        _add_panel(
            sl3, 8.10, 1.22, 4.68, 3.15,
            "High-Dimensional Spectral Proof (n = 700, p = 595)",
            [
                f"700 FINAL calibration runs retained (14 PROVISIONAL extracts superseded per PRG-2027 Sec. 2.2), giving aspect ratio c = 0.85.",
                f"592 bulk eigenvalues match the Marchenko-Pastur law with sig2_bulk = {s2['sig2_bulk_hat']:.3f} DU^2 (KS = {s2['mp_ks_stat']:.4f}, p = {s2['mp_ks_p']:.3f}); upper edge {s2['mp_upper_edge']:.2f} DU^2.",
                f"Subsample test (c = 0.85 to 1.70): empirical Stieltjes stays flat ({ci['stieltjes_full']:.2f} to {ci['stieltjes_half']:.2f}), whereas Sample PCA inflates ({ci['sample_full']:.2f} to {ci['sample_half']:.2f}) and 5-fold CV PCA collapses ({ci['cv5_full']:.2f} to {ci['cv5_half']:.2f}).",
            ],
        )
        _add_table(
            sl3, 8.10, 4.54, 4.68, 2.22,
            ["Eigenvalue", "Sample PCA", "BBP Pop (DU^2)", "CV5 PCA"],
            [
                ["Top 1 (lam1)", f"{s2['sample_top3'][0]:.2f}", f"{s2['bbp_top3'][0]:.2f}", f"{s2['rivals']['cv5_pca']['lam1']:.2f}"],
                ["Top 2 (lam2)", f"{s2['sample_top3'][1]:.2f}", f"{s2['bbp_top3'][1]:.2f}", "-"],
                ["Top 3 (lam3)", f"{s2['sample_top3'][2]:.2f}", f"{s2['bbp_top3'][2]:.2f}", "-"],
                ["Top-3 Sum", f"{s2['rivals']['sample_pca']['lam3']:.2f}", f"{s2['lam3_pop']:.2f}", f"{s2['rivals']['cv5_pca']['lam3']:.2f}"],
            ],
            col_widths=[1.35, 1.05, 1.25, 1.03],
        )

        # ---------- SLIDE 4: Component 3 Drift Scaling ----------
        sl4 = prs.slides.add_slide(blank)
        _add_chrome(sl4, f"Fractional Long Memory (d = {s3['d_hat']:.3f}) Drives {s3['sd_365']:.1f} DU 12-Month and {s3['sd_730']:.1f} DU 24-Month Drift SD", 4)
        sl4.shapes.add_picture(charts["c4"], Inches(0.55), Inches(1.22), width=Inches(7.35))
        _add_panel(
            sl4, 8.10, 1.22, 4.68, 5.55,
            "Fractional Scaling vs Short-Memory & MixedLM Traps",
            [
                f"120 active streams x 180 settled operating days (21,600 rows; 840 restated vintages resolved per PRG-2027 Sec. 2.3).",
                f"Pooled Gaussian Toeplitz ARFIMA(0,d,0) MLE yields d = {s3['d_hat']:.4f} (NLL = {s3['nll_arfima']:.1f}), outperforming ARMA(1,1) by +{s3['ll_gain_over_arma11']:.1f} nats and MixedLM RE+AR(1) by +{s3['ll_gain_over_re_ar1']:.1f} nats.",
                f"High between-stream ANOVA F-stat ({s3['f_stream']:.1f}) tempts static random-intercept models (H^2 blowup to {s3['rivals']['re_ar1']['730']:.1f} DU at 24m), while BIC-short ARMA(1,1) collapses to {s3['rivals']['arma11']['730']:.1f} DU.",
                f"Multi-scale pooled log-variance regression confirms slope {s3['vt_slope']:.3f}, matching 1 + 2d against 1.00 (short memory) and 2.00 (static random intercept).",
                f"Exact autocovariance sums yield {s3['sd_180']:.1f} DU (180d), {s3['sd_365']:.1f} DU (365d), {s3['sd_545']:.1f} DU (545d), and {s3['sd_730']:.1f} DU (730d), driving the H2 2028 override.",
            ],
        )

        # ---------- SLIDE 5: Checkpoint Attribution & Margins ----------
        sl5 = prs.slides.add_slide(blank)
        _add_chrome(sl5, "Distinct Risk Components Drive Each Override While H1 2028 Guards Against Upper Over-Correction", 5)
        sl5.shapes.add_picture(charts["c5"], Inches(0.55), Inches(1.22), width=Inches(7.45))
        _add_panel(
            sl5, 8.18, 1.22, 4.60, 5.55,
            "Checkpoint Exposure Drivers & Ceiling Guardrails",
            [
                f"H1 2027 ({env['H1_2027']:.1f} vs {sch['H1_2027']['C']:.1f} SRU, OVERRIDE): highest surge coupling (delta = 1.35); causal AR(2)-GARCH-t drops H1 2027 to {rts['drop_s1']['envelopes']['H1_2027']:.1f} SRU.",
                f"H2 2027 ({env['H2_2027']:.1f} vs {sch['H2_2027']['C']:.1f} SRU, OVERRIDE): peak cross-sectional concurrency (w = 36.0); 5-fold CV PCA drops H2 2027 to {rts['drop_s2']['envelopes']['H2_2027']:.1f} SRU.",
                f"H1 2028 ({env['H1_2028']:.1f} vs {sch['H1_2028']['C']:.1f} SRU, STANDARD): sits {abs(mar['H1_2028']):.1f} SRU below ceiling; Sample PCA ({rts['over_s2']['envelopes']['H1_2028']:.1f}), MixedLM ({rts['over_s3']['envelopes']['H1_2028']:.1f}), and fixed nu=2.5 MAR ({rts['over_s1']['envelopes']['H1_2028']:.1f}) all breach 470.0 SRU.",
                f"H2 2028 ({env['H2_2028']:.1f} vs {sch['H2_2028']['C']:.1f} SRU, OVERRIDE): 24-month drift horizon (s = 1.05); ARMA(1,1) drops H2 2028 to {rts['drop_s3']['envelopes']['H2_2028']:.1f} SRU.",
            ],
        )

        # ---------- SLIDE 6: Alternative Routes & Governance Controls ----------
        sl6 = prs.slides.add_slide(blank)
        _add_chrome(sl6, "Alternative estimators across all three archives preserve the override schedule; standard shortcuts fail diagnostics", 6)

        _add_table(
            sl6, 0.55, 1.24, 6.05, 5.55,
            ["Valid Alternative Estimator", "Component Estimate", "Schedule Call"],
            [
                ["MAR(1,1)-t demeaned / 15-step trim", f"Q95 {s1['variants']['mar11_trim15']['q95']:.2f} - {s1['variants']['mar11_demean']['q95']:.2f} pts", "H1 27, H2 27, H2 28"],
                ["MAR(2,1)-t / MAR(1,2)-t", f"Q95 {s1['variants']['mar12_t']['q95']:.2f} - {s1['variants']['mar21_t']['q95']:.2f} pts", "H1 27, H2 27, H2 28"],
                ["MAR(1,1) Fernandez-Steel skew-t", f"Q95 {s1['variants']['mar11_skewt']['q95']:.2f} pts ({s1['variants']['mar11_skewt']['p_esc']:.2f}%)", "H1 27, H2 27, H2 28"],
                ["Empirical Companion-Stieltjes (drop 5/8)", f"Lambda3 {s2['variants']['stieltjes_bgn']['lam3']:.2f} - {s2['variants']['stieltjes_drop8']['lam3']:.2f} DU^2", "H1 27, H2 27, H2 28"],
                ["Hilbert-Transform Stieltjes (LW-2020) / Cent. BBP", f"Lambda3 {s2['variants']['lw_nonlinear_2020']['lam3']:.2f} - {s2['variants']['bbp_centered']['lam3']:.2f} DU^2", "H1 27, H2 27, H2 28"],
                ["Toeplitz ARFIMA(1,d,0) / ARFIMA(0,d,1)", f"24m SD {s3['variants']['td_arfima0d1']['730']:.1f} - {s3['variants']['td_arfima1d0']['730']:.1f} DU", "H1 27, H2 27, H2 28"],
                ["Tapered Whittle (per-stream/global) & VT WLS", f"24m SD {s3['variants']['whittle_tap10']['730']:.1f} - {s3['variants']['whittle_global20']['730']:.1f} DU", "H1 27, H2 27, H2 28"],
            ],
            col_widths=[2.65, 2.05, 1.35],
        )

        _add_table(
            sl6, 6.80, 1.24, 5.98, 5.55,
            ["Ruled-Out Shortcut", "Wrong Call", "Refuting Empirical Diagnostic"],
            [
                ["Causal AR(2)-GARCH-t + 5-fold CV PCA + ARMA(1,1)", "All STANDARD (0 overrides)", "Loses +344 LL (S1), fails c-invariance (S2), loses +187 nats (S3)"],
                ["Causal AR(2)-t + Ledoit-Wolf linear + NW HAC", "All STANDARD (0 overrides)", f"Sq-res LB Q={s1['lb_causal_r2_q']:.1f}; linear shrinkage over-damps spikes; H^1 scaling"],
                ["Empirical Analogs + 10-fold CV + Emp sqrt", "All STANDARD (0 overrides)", "Small analog sample; CV eigenvector tilt; short-memory sqrt scaling"],
                ["Raw Sample PCA alone (Lambda3 = 49.42)", f"All OVERRIDE (H1 28 = {rts['over_s2']['envelopes']['H1_2028']:.1f})", "Inflates 49.4 -> 64.8 DU^2 on half-sample; violates MP BBP edge"],
                ["MixedLM RE+AR(1) alone (730d = 359.4 DU)", f"All OVERRIDE (H1 28 = {rts['over_s3']['envelopes']['H1_2028']:.1f})", "Rejected by +474 nats Toeplitz LL; VT slope 1.68 rejects H^2"],
            ],
            col_widths=[2.20, 1.50, 2.28],
        )

        prs.save(out_path)
        postprocess.normalize_pptx(
            out_path,
            creator="Janice Bailey",
            last_by="Janice Bailey",
            created=PPTX_CREATED,
            modified=PPTX_MODIFIED,
            title="Aldercrest 2027-2028 SLA Reserve Governance Brief",
            company=COMPANY,
            revision=5,
            total_time=84,
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return out_path


def build_deliverables(figures, golden_dir):
    os.makedirs(golden_dir, exist_ok=True)
    xl = build_workbook(figures, os.path.join(golden_dir, "aldercrest_predictive_risk_model_2027_2028.xlsx"))
    pp = build_deck(figures, os.path.join(golden_dir, "aldercrest_governance_brief_2027_2028.pptx"))
    return [xl, pp]


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    figs = json.load(open(os.path.join(here, "figures.json"), encoding="utf-8"))
    gdir = os.path.abspath(os.path.join(here, "..", "golden"))
    out = build_deliverables(figs, gdir)
    print("deliver.py built:", out)
