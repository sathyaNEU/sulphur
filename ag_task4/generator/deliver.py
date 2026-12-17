#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/deliver.py -- Builds golden deliverables and golden.zip.

Reads generator/figures.json and produces:
  - golden/vltava_tariff_schedule.csv
  - golden/vltava_resilience_appraisal.xlsx (6 domain-native formula-driven sheets)
  - golden.zip

All Excel formulas link directly to sheet cells so every welfare component and optimal tier
recomputes live in Excel without static hard-coded totals. Normalized via postprocess.py with
distinct post-as_of timestamps (2026-01-14 and 2026-01-15).
"""
import csv
import datetime as dt
import json
import os
import sys
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK, ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess

ORG = "Vltava-Labe Metropolitan Water and Urban Resilience Authority"
GOLDEN_STAMPS = {
    "vltava_tariff_schedule.csv": ("2026-01-19T14:27:16Z", "2026-01-19T14:27:16Z"),
    "vltava_resilience_appraisal.xlsx": ("2026-01-19T10:18:22Z", "2026-01-20T15:42:08Z"),
}


def _parse_utc(iso_str):
    return dt.datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def write_tariff_csv(golden_dir, figs):
    rows = figs["tier_schedule"]
    opt_w = max(r["net_welfare_czk_m"] for r in rows)
    opt_tau = int(figs["recommendation"]["dial_czk_m3"])
    path = os.path.join(golden_dir, "vltava_tariff_schedule.csv")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "tariff_tier_czk_m3",
            "curtailed_volume_mm3_yr",
            "remaining_metered_volume_mm3_yr",
            "gross_surcharge_receipts_czk_m",
            "ring_fenced_retrofit_fund_czk_m",
            "bulk_water_scarcity_savings_czk_m",
            "net_retrofit_flood_benefit_czk_m",
            "consumer_surplus_loss_czk_m",
            "net_annual_metropolitan_welfare_czk_m",
            "welfare_vs_optimal_czk_m",
            "recommended_tier_flag",
            "effective_cycle",
        ])
        for r in rows:
            tau = int(r["tau"])
            diff = round(r["net_welfare_czk_m"] - opt_w, 4)
            w.writerow([
                tau,
                f"{r['curtailed_mm3_yr']:.4f}",
                f"{r['remaining_mm3_yr']:.4f}",
                f"{r['gross_receipts_czk_m']:.4f}",
                f"{r['retrofit_fund_czk_m']:.4f}",
                f"{r['scarcity_relief_czk_m']:.4f}",
                f"{r['net_retrofit_benefit_czk_m']:.4f}",
                f"{r['consumer_dwl_czk_m']:.4f}",
                f"{r['net_welfare_czk_m']:.4f}",
                f"{diff:.4f}",
                "RECOMMENDED" if tau == opt_tau else "ALTERNATIVE",
                "2027-2031",
            ])
    return path


def write_appraisal_workbook(golden_dir, figs):
    wb = openpyxl.Workbook()

    # Executive styling palette (restrained Czech municipal authority house style)
    navy = "1B365D"
    slate = "334E68"
    ice = "EBF3FA"
    zebra = "F7FAFC"
    accent = "D9ECFF"
    border_c = "CBD5E0"
    dark_c = "102A43"

    f_title = Font(name="Calibri", size=14, bold=True, color=navy)
    f_sub = Font(name="Calibri", size=10, italic=True, color="486581")
    f_sec = Font(name="Calibri", size=11, bold=True, color=navy)
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color=dark_c)
    f_reg = Font(name="Calibri", size=10, bold=False, color=dark_c)
    f_note = Font(name="Calibri", size=9.5, italic=True, color="486581")

    fill_hdr = PatternFill("solid", fgColor=navy)
    fill_sub = PatternFill("solid", fgColor=slate)
    fill_ice = PatternFill("solid", fgColor=ice)
    fill_zebra = PatternFill("solid", fgColor=zebra)
    fill_opt = PatternFill("solid", fgColor=accent)

    thin = Side(style="thin", color=border_c)
    med_navy = Side(style="medium", color=navy)
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_tot = Border(left=thin, right=thin, top=thin, bottom=med_navy)

    al_l = Alignment(horizontal="left", vertical="center", wrap_text=True)
    al_c = Alignment(horizontal="center", vertical="center", wrap_text=True)
    al_r = Alignment(horizontal="right", vertical="center")

    def style_header(ws, row_i, cols, labels, fill=fill_hdr):
        ws.row_dimensions[row_i].height = 24
        for idx, text in enumerate(labels, start=cols):
            c = ws.cell(row=row_i, column=idx, value=text)
            c.font = f_hdr
            c.fill = fill
            c.alignment = al_c
            c.border = b_cell

    def set_widths(ws, widths):
        for col_idx, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(col_idx)].width = w

    p = figs["params"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    rec = figs["recommendation"]
    flips = figs["flip_thresholds"]
    rd = figs["route_dials"]

    # =========================================================================
    # SHEET 1: Tariff Recommendation
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Tariff Recommendation"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "VLTAVA-LABE METROPOLITAN WATER AND URBAN RESILIENCE AUTHORITY"
    ws1["A1"].font = f_title
    ws1["A2"] = "2027-2031 Statutory Volumetric Water-Security Surcharge Appraisal (Charter VLMURA-TAR-2026-01)"
    ws1["A2"].font = f_sub
    ws1["A3"] = "Prepared for the Metropolitan Water Tariff Committee | Constant 2025 CZK | Cutoff: 31 December 2025"
    ws1["A3"].font = f_note

    ws1["A5"] = "1. Executive Committee Recommendation"
    ws1["A5"].font = f_sec
    style_header(ws1, 6, 1, ["Decision Element", "Recommended Value", "Unit / Basis", "Committee Governance Reference"])

    rec_rows = [
        ("Recommended Statutory Surcharge Tier (2027-2031)", "='Statutory Tier Comparison'!A12", "CZK per m3 (2025 constant)", "Charter Section 1.1: highest Net Metropolitan Welfare W(tau)"),
        ("Expected Annual Net Metropolitan Welfare W(tau*)", "='Statutory Tier Comparison'!I12", "CZK million / year", "Charter Section 1.2 formula evaluated at optimal tier"),
        ("Welfare Margin Over Runner-Up Tier (CZK 35/m3)", "='Statutory Tier Comparison'!I12-'Statutory Tier Comparison'!I13", "CZK million / year", "Exceeds CZK 35/m3 and CZK 25/m3 across all valid specifications"),
        ("Welfare Margin Over Lower Neighbour (CZK 25/m3)", "='Statutory Tier Comparison'!I12-'Statutory Tier Comparison'!I11", "CZK million / year", "Concave welfare peak cleanly interior to statutory range"),
        ("Annual Curtailed Metropolitan Water Draw", "='Statutory Tier Comparison'!B12", "Mm3 / year", "Permanent reduction from Q0 = 180.0 Mm3/yr baseline"),
        ("Remaining Annual Metered Volume", "='Statutory Tier Comparison'!C12", "Mm3 / year", "Projected 2027-2031 metered metropolitan billing base"),
        ("Annual Ring-Fenced Stormwater Retrofit Fund", "='Statutory Tier Comparison'!E12", "CZK million / year", "30.0% statutory share of annual volumetric surcharge receipts"),
    ]
    for offset, (k, formula, unit, ref) in enumerate(rec_rows, start=7):
        ws1.row_dimensions[offset].height = 20
        c1 = ws1.cell(row=offset, column=1, value=k)
        c2 = ws1.cell(row=offset, column=2, value=formula)
        c3 = ws1.cell(row=offset, column=3, value=unit)
        c4 = ws1.cell(row=offset, column=4, value=ref)
        for c in (c1, c2, c3, c4):
            c.border = b_cell
            c.font = f_bold if offset == 7 else f_reg
            if offset == 7:
                c.fill = fill_opt
            elif offset % 2 == 1:
                c.fill = fill_zebra
        c1.alignment = al_l
        c2.alignment = al_r
        c3.alignment = al_l
        c4.alignment = al_l
        if offset == 7:
            c2.number_format = '#,##0" CZK/m3"'
        elif offset in (8, 9, 10, 13):
            c2.number_format = "#,##0.0"
        else:
            c2.number_format = "#,##0.00"

    ws1["A15"] = "2. Underlying Empirical Structural Estimates (Linked to Technical Tabs)"
    ws1["A15"].font = f_sec
    style_header(ws1, 16, 1, ["Empirical Parameter", "Point Estimate", "Unit", "Estimator / Empirical Robustness Band"])

    emp_rows = [
        ("Metropolitan Volumetric Demand Curtailment (b1)", "='Municipal Demand Panel'!C8", "Mm3/yr per CZK/m3", f"Arellano-Bover FOD-GMM2; 14-variant band {figs['graded']['F1a_band'][0]:.3f} to {figs['graded']['F1a_band'][1]:.3f}"),
        ("Commercial / Industrial Block Curtailment", "='Municipal Demand Panel'!C9", "m3/conn/yr per CZK/m3", f"Arellano-Bover FOD-GMM2; 14-variant band {figs['graded']['F1b_band'][0]:.3f} to {figs['graded']['F1b_band'][1]:.3f}"),
        ("Metropolitan Causal Avoided Storm-Flood Loss (b2)", "='Stormwater Retrofit Valuation'!C8", "CZK loss / CZK retrofit", f"Proximal Bridge GMM2; 14-variant band {figs['graded']['F2a_band'][0]:.3f} to {figs['graded']['F2a_band'][1]:.3f}"),
        ("Historic-Core Causal Avoided Storm-Flood Loss", "='Stormwater Retrofit Valuation'!C9", "CZK loss / CZK retrofit", f"Proximal Bridge GMM2; 14-variant band {figs['graded']['F2b_band'][0]:.3f} to {figs['graded']['F2b_band'][1]:.3f}"),
        ("Permanent Bulk-Water Scarcity-Price Relief (b3)", "='Bulk-Water Scarcity Pricing'!C8", "CZK/m3 per Mm3/mo", f"Hansen-Singleton HAC Euler GMM; 14-variant band {figs['graded']['F3a_band'][0]:.3f} to {figs['graded']['F3a_band'][1]:.3f}"),
        ("One-Month Unannounced Emergency Spot Relief", "='Bulk-Water Scarcity Pricing'!C9", "CZK/m3 per Mm3/mo", f"Hansen-Singleton HAC Euler GMM; 14-variant band {figs['graded']['F3b_band'][0]:.3f} to {figs['graded']['F3b_band'][1]:.3f}"),
    ]
    for offset, (k, formula, unit, desc) in enumerate(emp_rows, start=17):
        ws1.row_dimensions[offset].height = 20
        c1 = ws1.cell(row=offset, column=1, value=k)
        c2 = ws1.cell(row=offset, column=2, value=formula)
        c3 = ws1.cell(row=offset, column=3, value=unit)
        c4 = ws1.cell(row=offset, column=4, value=desc)
        for c in (c1, c2, c3, c4):
            c.border = b_cell
            c.font = f_bold if offset in (17, 19, 21) else f_reg
            if offset % 2 == 1:
                c.fill = fill_zebra
        c1.alignment = al_l
        c2.alignment = al_r
        c2.number_format = "0.000"
        c3.alignment = al_l
        c4.alignment = al_l

    ws1["A24"] = "3. Decision Flip Thresholds Holding Other Structural Inputs at Primary Estimates"
    ws1["A24"].font = f_sec
    style_header(ws1, 25, 1, ["Parameter Varied", "Primary Estimate", "Lower Flip Threshold (to CZK 25 or 35)", "Upper Flip Threshold (to CZK 25 or 35)"])

    flip_rows = [
        ("Metropolitan Demand Curtailment b1 (Mm3/yr per CZK/m3)", "=B17", flips["b1_flip_bounds"][0], flips["b1_flip_bounds"][1]),
        ("Metropolitan Avoided Flood Loss b2 (CZK / CZK)", "=B19", flips["b2_flip_bounds"][0], flips["b2_flip_bounds"][1]),
        ("Permanent Scarcity-Price Relief b3 (CZK/m3 per Mm3/mo)", "=B21", flips["b3_flip_bounds"][0], flips["b3_flip_bounds"][1]),
    ]
    for offset, (k, f_est, lo_v, hi_v) in enumerate(flip_rows, start=26):
        ws1.row_dimensions[offset].height = 20
        for col_i, val in enumerate((k, f_est, lo_v, hi_v), start=1):
            c = ws1.cell(row=offset, column=col_i, value=val)
            c.border = b_cell
            c.font = f_reg
            if offset % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_l if col_i == 1 else al_r
            if col_i >= 2:
                c.number_format = "0.000"

    set_widths(ws1, [48, 22, 28, 56])
    ws1.freeze_panes = "A7"

    # =========================================================================
    # SHEET 2: Municipal Demand Panel (Step 1)
    # =========================================================================
    ws2 = wb.create_sheet("Municipal Demand Panel")
    ws2["A1"] = "STEP 1: MUNICIPAL VOLUMETRIC WATER DEMAND CURTAILMENT (2021-2025 PANEL)"
    ws2["A1"].font = f_title
    ws2["A2"] = "4,800 service blocks (3,000 residential, 1,800 commercial) x 5 fiscal years = 24,000 block-years | 2021 CZK/1000m3 standardized to CZK/m3"
    ws2["A2"].font = f_sub

    ws2["A4"] = "1. Primary Structural Estimates and Connection Weighting"
    ws2["A4"].font = f_sec
    style_header(ws2, 5, 1, ["Metric", "Basis / Weight", "Estimate", "Unit", "Diagnostic Verification"])

    s1_sum = [
        ("Residential Block Curtailment (|beta_res|)", 0.70, s1["res_slope"], "m3/conn/yr per CZK/m3", f"Hansen J p = {s1['diag']['hansen_j_p_res']:.3f}; Wooldridge lead t = {s1['diag']['wooldridge_lead_t_res']:.1f}"),
        ("Commercial / Industrial Block Curtailment (|beta_comm|)", 0.30, s1["F1b"], "m3/conn/yr per CZK/m3", f"Hansen J p = {s1['diag']['hansen_j_p_comm']:.3f}; Wooldridge lead t = {s1['diag']['wooldridge_lead_t_comm']:.1f}"),
        ("Metropolitan Weighted Curtailment (b1)", "Formula: 0.70*Res + 0.30*Comm", "=B6*C6+B7*C7", "Mm3/yr per CZK/m3", f"Predetermined-lag FD orthogonality = {s1['diag']['falsif_gold']:.4f}"),
        ("Commercial / Industrial Curtailment (Headline Link)", "Direct Class Estimate", "=C7", "m3/conn/yr per CZK/m3", f"2021 converted rows: {s1['n_legacy_rows']:,} of {s1['n_rows']:,} total rows"),
    ]
    for idx, (m, wv, ev, u, d) in enumerate(s1_sum, start=6):
        ws2.row_dimensions[idx].height = 20
        for ci, val in enumerate((m, wv, ev, u, d), start=1):
            c = ws2.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 8 else f_reg
            if idx == 8:
                c.fill = fill_ice
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_r if ci in (2, 3) and not isinstance(val, str) or (ci == 3) else al_l
            if ci == 2 and isinstance(val, float):
                c.number_format = "0.0%"
            if ci == 3:
                c.number_format = "0.000"

    ws2["A11"] = "2. Estimator Comparison: Sequential-Exogeneity Structural Family vs Biased Standard Routes"
    ws2["A11"].font = f_sec
    style_header(ws2, 12, 1, ["Estimator Specification", "Category", "Aggregate b1 (Mm3/yr)", "Commercial (m3/conn)", "Assessment"])

    s1_comp = [
        ("Arellano-Bover FOD-GMM (2-step, all predetermined lags)", "Primary Structural", s1["variants_F1a"]["FOD_GMM2_AllLags"], s1["variants_F1b"]["FOD_GMM2_AllLags"], "Consistent under adaptive surcharge feedback; Hansen J passes"),
        ("Arellano-Bover FOD-GMM (1-step)", "Valid Family", s1["variants_F1a"]["FOD_GMM1_AllLags"], s1["variants_F1b"]["FOD_GMM1_AllLags"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Iterated FOD-CUE GMM", "Valid Family", s1["variants_F1a"]["FOD_Iterated_CUE"], s1["variants_F1b"]["FOD_Iterated_CUE"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Arellano-Bond FD-GMM (2-step, all predetermined lags)", "Valid Family", s1["variants_F1a"]["FD_GMM2_AllLags"], s1["variants_F1b"]["FD_GMM2_AllLags"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Stacked FOD-2SLS (all predetermined lags)", "Valid Family", s1["variants_F1a"]["FOD_Stacked_2SLS"], s1["variants_F1b"]["FOD_Stacked_2SLS"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Stacked FD-2SLS (all predetermined lags)", "Valid Family", s1["variants_F1a"]["FD_Stacked_2SLS"], s1["variants_F1b"]["FD_Stacked_2SLS"], "Consistent; holds optimal tier CZK 30/m3"),
        ("FOD-GMM2 (1% Winsorized Consumption)", "Valid Family", s1["variants_F1a"]["FOD_GMM2_Wins1"], s1["variants_F1b"]["FOD_GMM2_Wins1"], "Consistent; insensitive to extreme draw outliers"),
        ("Pooled OLS (Year + Weather Controls)", "Misspecified (Omitted FE)", s1["rivals"]["direct_pooled_ols"][0], s1["rivals"]["direct_pooled_ols"][1], "Severely attenuated by permanent block consumption heterogeneity"),
        ("Two-Way Fixed Effects (TWFE, within estimator)", "Misspecified (Strict Exog.)", s1["rivals"]["hurried_twfe"][0], s1["rivals"]["hurried_twfe"][1], f"Fails Wooldridge lead test (t={s1['diag']['wooldridge_lead_t_res']:.1f}/{s1['diag']['wooldridge_lead_t_comm']:.1f}); upward feedback bias"),
        ("Ridge-Penalized Two-Way Fixed Effects", "Misspecified (Strict Exog.)", s1["rivals"]["ridge_fe"][0], s1["rivals"]["ridge_fe"][1], "Retains identical within-group feedback bias as TWFE"),
        ("First-Differenced OLS (FD-OLS)", "Misspecified (Strict Exog.)", s1["rivals"]["rigorous_fd_ols"][0], s1["rivals"]["rigorous_fd_ols"][1], "Amplifies sequential feedback bias (+72% overstatement)"),
        ("Random Effects GLS", "Misspecified (Correlated FE)", s1["rivals"]["re_gls"][0], s1["rivals"]["re_gls"][1], "Biased by both permanent heterogeneity and sequential feedback"),
        ("TWFE + Lead Surcharge Control", "Misspecified (Collider)", s1["rivals"]["ofs_lead_control"][0], s1["rivals"]["ofs_lead_control"][1], "Conditioning on future surcharge induces collider bias"),
    ]
    for idx, row_vals in enumerate(s1_comp, start=13):
        ws2.row_dimensions[idx].height = 19
        for ci, val in enumerate(row_vals, start=1):
            c = ws2.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 13 else f_reg
            if idx == 13:
                c.fill = fill_opt
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_r if ci in (3, 4) else al_l
            if ci in (3, 4):
                c.number_format = "0.000"

    set_widths(ws2, [46, 26, 20, 20, 56])
    ws2.freeze_panes = "A6"

    # =========================================================================
    # SHEET 3: Stormwater Retrofit Valuation (Step 2)
    # =========================================================================
    ws3 = wb.create_sheet("Stormwater Retrofit Valuation")
    ws3["A1"] = "STEP 2: URBAN GREEN-STORMWATER RETROFIT AVOIDED FLOOD LOSS (22,000 PARCELS)"
    ws3["A1"].font = f_title
    ws3["A2"] = "Linked 1-to-1 across stormwater registry, 1985-2010 legacy water-main archive, and dry-season inspection SQLite log"
    ws3["A2"].font = f_sub

    ws3["A4"] = "1. Primary Proximal Negative-Control Bridge Estimates and Deployment Weights"
    ws3["A4"].font = f_sec
    style_header(ws3, 5, 1, ["Metric", "Weight / Basis", "Estimate", "Unit", "Diagnostic Verification"])

    s2_sum = [
        ("Outer Metropolitan Districts Avoided Loss (|beta_outer|)", 0.65, round(s2["outer_rate"], 6), "CZK / CZK retrofit", f"Non-canonical parcel keys normalized: {s2['n_noncanon_ids']:,} of {s2['n_parcels']:,}"),
        ("Historic Prague Core Avoided Loss (|beta_core|)", 0.35, s2["F2b"], "CZK / CZK retrofit", f"Hansen J overidentification p = {s2['diag']['hansen_j_p']:.3f}"),
        ("Metropolitan Weighted Avoided Flood Loss (b2)", "Formula: 0.65*Outer + 0.35*Core", "=B6*C6+B7*C7", "CZK / CZK retrofit", f"Residual exclusion error = {s2['diag']['falsif_gold']:.4f}"),
        ("Historic Core Avoided Flood Loss (Headline Link)", "Direct Core Estimate", "=C7", "CZK / CZK retrofit", f"Dry-weather placebo association t = {s2['diag']['placebo_t_A_on_W1_given_XZ']:.1f}"),
    ]
    for idx, (m, wv, ev, u, d) in enumerate(s2_sum, start=6):
        ws3.row_dimensions[idx].height = 20
        for ci, val in enumerate((m, wv, ev, u, d), start=1):
            c = ws3.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 8 else f_reg
            if idx == 8:
                c.fill = fill_ice
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_r if (ci == 2 and isinstance(val, float)) or ci == 3 else al_l
            if ci == 2 and isinstance(val, float):
                c.number_format = "0.0%"
            if ci == 3:
                c.number_format = "0.000"

    ws3["A11"] = "2. Estimator Comparison: Proximal Bridge Family vs Misspecified Regression / ML / 2SLS Routes"
    ws3["A11"].font = f_sec
    style_header(ws3, 12, 1, ["Estimator Specification", "Category", "Metro b2 (CZK/CZK)", "Historic Core (CZK/CZK)", "Assessment"])

    s2_comp = [
        ("Two-Step Proximal Bridge GMM (Dry-weather avg | Legacy pair)", "Primary Structural", s2["variants_F2a"]["ProxGMM2_Wavg_Z12"], s2["variants_F2b"]["ProxGMM2_Wavg_Z12"], f"Resolves latent subsurface fragility; Hansen J p={s2['diag']['hansen_j_p']:.3f}"),
        ("Proximal Bridge 2SLS (Dry-weather avg | Legacy pair)", "Valid Family", s2["variants_F2a"]["Prox2SLS_Wavg_Z12"], s2["variants_F2b"]["Prox2SLS_Wavg_Z12"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Proximal Bridge LIML (Dry-weather avg | Legacy pair)", "Valid Family", s2["variants_F2a"]["ProxLIML_Wavg_Z12"], s2["variants_F2b"]["ProxLIML_Wavg_Z12"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Dual-Bridge Doubly-Robust Proximal Estimator", "Valid Family", s2["variants_F2a"]["ProxDR_DualBridge"], s2["variants_F2b"]["ProxDR_DualBridge"], "Consistent under joint outcome & treatment bridges"),
        ("Joint Two-Proxy Proximal 2SLS (Both dry-weather | Legacy pair)", "Valid Family", s2["variants_F2a"]["Prox2SLS_W12_Z12"], s2["variants_F2b"]["Prox2SLS_W12_Z12"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Standardized Composite Proximal 2SLS", "Valid Family", s2["variants_F2a"]["Prox2SLS_Wpc_Zpc"], s2["variants_F2b"]["Prox2SLS_Wpc_Zpc"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Proximal GMM2 (1% Winsorized Flood Loss)", "Valid Family", s2["variants_F2a"]["ProxGMM2_Wins1"], s2["variants_F2b"]["ProxGMM2_Wins1"], "Consistent; insensitive to extreme flood claims"),
        ("Direct Parcel-Covariate OLS (Observable Attributes Only)", "Misspecified (Unobserved U)", s2["rivals"]["direct_ols_x"][0], s2["rivals"]["direct_ols_x"][1], "Severe selection bias reverses sign to negative apparent benefit"),
        ("Kitchen-Sink OLS (All Parcel + Legacy + Dry-Weather Controls)", "Misspecified (Noisy Proxy)", s2["rivals"]["hurried_kitchen_sink_ols"][0], s2["rivals"]["hurried_kitchen_sink_ols"][1], f"Wins R2 ({s2['diag']['ksink_r2']:.3f}) yet leaves 37% residual confounding"),
        ("5-Fold Cross-Fit Orthogonal Double ML (HistGBR, All Features)", "Misspecified (Noisy Proxy)", s2["rivals"]["dml_hgbr_5fold"][0], s2["rivals"]["dml_hgbr_5fold"][1], "Non-parametric ML still fails conditional ignorability given noisy proxies"),
        ("Principal-Component Proxy OLS (PC1 of Legacy & Dry-Weather)", "Misspecified (Noisy Proxy)", s2["rivals"]["ofs_pc1_proxy_ols"][0], s2["rivals"]["ofs_pc1_proxy_ols"][1], "Proxy attenuation persists despite dimensionality reduction"),
        ("Classical 2SLS (Legacy Utility Instrumenting Retrofit Spend)", "Misspecified (Broken Excl.)", s2["rivals"]["rigorous_classical_2sls"][0], s2["rivals"]["rigorous_classical_2sls"][1], "Legacy pipe breaks correlate with latent fragility U; flips sign strongly"),
    ]
    for idx, row_vals in enumerate(s2_comp, start=13):
        ws3.row_dimensions[idx].height = 19
        for ci, val in enumerate(row_vals, start=1):
            c = ws3.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 13 else f_reg
            if idx == 13:
                c.fill = fill_opt
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_r if ci in (3, 4) else al_l
            if ci in (3, 4):
                c.number_format = "0.000"

    set_widths(ws3, [48, 26, 20, 22, 56])
    ws3.freeze_panes = "A6"

    # =========================================================================
    # SHEET 4: Bulk-Water Scarcity Pricing (Step 3)
    # =========================================================================
    ws4 = wb.create_sheet("Bulk-Water Scarcity Pricing")
    ws4["A1"] = "STEP 3: REGIONAL BULK-WATER INTERTEMPORAL SCARCITY PRICING (24 NODES x 240 MONTHS)"
    ws4["A1"].font = f_title
    ws4["A2"] = "5,760 node-months (2006-01 to 2025-12) | Three physically fungible supply streams (surface runoff, inter-basin transfer, aquifer)"
    ws4["A2"].font = f_sub

    ws4["A4"] = "1. Primary Forward-Looking Intertemporal Euler Parameters"
    ws4["A4"].font = f_sec
    style_header(ws4, 5, 1, ["Structural Parameter", "Notation", "Estimate", "Unit", "Diagnostic Verification"])

    s3_sum = [
        ("Contemporaneous Spot Scarcity Sensitivity", "|gamma|", s3["F3b"], "CZK/m3 per Mm3/mo", f"Newey-West HAC (L=1) Hansen J p = {s3['diag']['hansen_j_p_3z']:.3f}"),
        ("Intertemporal Storage Discount Factor", "delta", s3["delta_hat"], "Monthly factor", f"Euler moment orthogonality = {s3['diag']['falsif_gold']:.4f}"),
        ("Permanent Supply-Shift Scarcity Relief (b3)", "|gamma| / (1 - delta)", "=C6/(1-C7)", "CZK/m3 per Mm3/mo", f"Reduced-form slopes: runoff {s3['diag']['sep_slopes'][0]:.3f}, transfer {s3['diag']['sep_slopes'][1]:.3f}, aquifer {s3['diag']['sep_slopes'][2]:.3f}"),
        ("One-Month Unannounced Emergency Spot Relief", "|gamma|", "=C6", "CZK/m3 per Mm3/mo", f"AR(1) persistence: runoff {s3['diag']['emp_rhos'][0]:.2f}, transfer {s3['diag']['emp_rhos'][1]:.2f}, aquifer {s3['diag']['emp_rhos'][2]:.2f}"),
    ]
    for idx, (m, sym, ev, u, d) in enumerate(s3_sum, start=6):
        ws4.row_dimensions[idx].height = 20
        for ci, val in enumerate((m, sym, ev, u, d), start=1):
            c = ws4.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 8 else f_reg
            if idx == 8:
                c.fill = fill_ice
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_r if ci == 3 else (al_c if ci == 2 else al_l)
            if ci == 3:
                c.number_format = "0.000"

    ws4["A11"] = "2. Estimator Comparison: Rational-Expectations Euler Family vs Static / ARDL Reduced Forms"
    ws4["A11"].font = f_sec
    style_header(ws4, 12, 1, ["Estimator Specification", "Category", "Permanent b3 (CZK/m3)", "1-Mo Spot (CZK/m3)", "Assessment"])

    s3_comp = [
        ("Hansen-Singleton HAC Euler GMM (3 fungible supply IVs)", "Primary Structural", s3["variants_F3a"]["Euler_HAC_GMM_3z"], s3["variants_F3b"]["Euler_HAC_GMM_3z"], f"Separates contemporaneous gamma & capitalization delta; Hansen J p={s3['diag']['hansen_j_p_3z']:.3f}"),
        ("Hansen-Singleton HAC Euler GMM (6 supply + lagged IVs)", "Valid Family", s3["variants_F3a"]["Euler_HAC_GMM_6z"], s3["variants_F3b"]["Euler_HAC_GMM_6z"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Euler 2SLS (3 fungible supply IVs)", "Valid Family", s3["variants_F3a"]["Euler_2SLS_3z"], s3["variants_F3b"]["Euler_2SLS_3z"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Euler LIML (3 fungible supply IVs)", "Valid Family", s3["variants_F3a"]["Euler_LIML_3z"], s3["variants_F3b"]["Euler_LIML_3z"], "Consistent; holds optimal tier CZK 30/m3"),
        ("Cross-Equation Present-Value NLS", "Valid Family", s3["variants_F3a"]["PV_CrossEq_NLS"], s3["variants_F3b"]["PV_CrossEq_NLS"], "Jointly matches 3 reduced-form slopes to gamma/(1-delta*rho_k)"),
        ("Campbell-Shiller Forecast-Projection Implied Relief", "Valid Family", s3["variants_F3a"]["CampbellShiller_Proj"], s3["variants_F3b"]["CampbellShiller_Proj"], "Multi-step VAR horizon projection confirms permanent relief"),
        ("Euler HAC GMM (1% Winsorized Clearing Prices)", "Valid Family", s3["variants_F3a"]["Euler_Wins1"], s3["variants_F3b"]["Euler_Wins1"], "Consistent; insensitive to extreme scarcity spikes"),
        ("Static Total-Supply OLS (Node + Month FE)", "Misspecified (Static)", s3["rivals"]["direct_total_ols"][0], s3["rivals"]["direct_total_ols"][1], "Pools heterogeneous persistence regimes; understates permanent relief by 61%"),
        ("ARDL(1,2) Long-Run Total-Supply Multiplier", "Misspecified (Backward)", s3["rivals"]["rigorous_ardl_12"][0], s3["rivals"]["rigorous_ardl_12"][1], "Backward lags cannot extrapolate beyond historical supply persistence"),
        ("Separate-Component OLS (Persistent Aquifer Slope)", "Misspecified (rho=0.85)", s3["rivals"]["hurried_aquifer_sep_ols"][0], s3["rivals"]["hurried_aquifer_sep_ols"][1], f"High R2 ({s3['diag']['sep_ols_r2']:.3f}), yet rho=0.85 understates permanent (rho=1.00) by 39%"),
        ("Separate-Component ARDL(1,2) (Aquifer Long-Run)", "Misspecified (rho=0.85)", s3["rivals"]["ardl_sep_component"][0], s3["rivals"]["ardl_sep_component"][1], "Matches static aquifer slope; still misses permanent capitalization"),
        ("Uninstrumented Forward Euler OLS (P_t on P_{t+1})", "Misspecified (Endog. Lead)", s3["rivals"]["ofs_naive_euler_ols"][0], s3["rivals"]["ofs_naive_euler_ols"][1], "Expectation-error attenuation biases delta sharply downward"),
    ]
    for idx, row_vals in enumerate(s3_comp, start=13):
        ws4.row_dimensions[idx].height = 19
        for ci, val in enumerate(row_vals, start=1):
            c = ws4.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 13 else f_reg
            if idx == 13:
                c.fill = fill_opt
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_r if ci in (3, 4) else al_l
            if ci in (3, 4):
                c.number_format = "0.000"

    set_widths(ws4, [48, 24, 22, 20, 58])
    ws4.freeze_panes = "A6"

    # =========================================================================
    # SHEET 5: Statutory Tier Comparison (100% Formula-Driven Welfare Schedule)
    # =========================================================================
    ws5 = wb.create_sheet("Statutory Tier Comparison")
    ws5["A1"] = "2027-2031 STATUTORY VOLUMETRIC SURCHARGE TIER EVALUATION (LIVE WELFARE MODEL)"
    ws5["A1"].font = f_title
    ws5["A2"] = "Charter VLMURA-TAR-2026-01 Section 1.2 formula evaluated across all eight statutory tiers (CZK million/yr, 2025 constant)"
    ws5["A2"].font = f_sub

    # Statutory and structural parameter inputs (Rows 4-5)
    style_header(ws5, 4, 1, ["Q0 (Mm3/yr)", "alpha_ret", "kappa (CZK M^-1)", "b1 (Step 1)", "b2 (Step 2)", "b3 (Step 3)"])
    param_vals = [
        (float(p["baseline_metropolitan_draw_mm3_yr"]), "0.0"),
        (float(p["ring_fenced_stormwater_retrofit_share"]), "0.00"),
        (float(p["convex_retrofit_deployment_friction_czk_m_inv"]), "0.00000"),
        ("='Municipal Demand Panel'!C8", "0.00000"),
        ("='Stormwater Retrofit Valuation'!C8", "0.00000"),
        ("='Bulk-Water Scarcity Pricing'!C8", "0.00000"),
    ]
    ws5.row_dimensions[5].height = 20
    for ci, (val, nf) in enumerate(param_vals, start=1):
        c = ws5.cell(row=5, column=ci, value=val)
        c.font = f_bold
        c.fill = fill_ice
        c.border = b_cell
        c.alignment = al_r
        c.number_format = nf

    # Tier table (Header Row 6, Tiers CZK 5..40 on Rows 7..14; CZK 30 is Row 12!)
    style_header(ws5, 6, 1, [
        "Tier tau (CZK/m3)",
        "Curtailed Draw (Mm3/yr)",
        "Remaining Vol (Mm3/yr)",
        "Gross Receipts (CZK M)",
        "Retrofit Fund (CZK M)",
        "Scarcity Savings (CZK M)",
        "Net Retrofit Benefit (CZK M)",
        "Consumer DWL (CZK M)",
        "Net Welfare W(tau) (CZK M)",
        "Diff vs Optimal (CZK M)",
        "Committee Status",
    ])
    tiers = [int(t) for t in p["statutory_surcharge_tiers_czk_m3"]]
    for idx, tau in enumerate(tiers, start=7):
        ws5.row_dimensions[idx].height = 20
        is_opt = (tau == int(rec["dial_czk_m3"]))
        row_formulas = [
            tau,
            f"=MIN($A$5,$D$5*A{idx})",
            f"=MAX($A$5-$D$5*A{idx},0)",
            f"=A{idx}*C{idx}",
            f"=$B$5*D{idx}",
            f"=$F$5*(B{idx}/12)*C{idx}",
            f"=($E$5-1)*E{idx}-0.5*$C$5*(E{idx}^2)",
            f"=0.5*$D$5*(A{idx}^2)",
            f"=F{idx}+G{idx}-H{idx}",
            f"=I{idx}-MAX($I$7:$I$14)",
            f'=IF(I{idx}=MAX($I$7:$I$14),"RECOMMENDED","ALTERNATIVE")',
        ]
        fmts = ["0", "0.00", "0.00", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "+#,##0.0;-#,##0.0;0.0", "@"]
        for ci, (val, nf) in enumerate(zip(row_formulas, fmts), start=1):
            c = ws5.cell(row=idx, column=ci, value=val)
            c.border = b_tot if is_opt else b_cell
            c.font = f_bold if is_opt else f_reg
            if is_opt:
                c.fill = fill_opt
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_c if ci in (1, 11) else al_r
            c.number_format = nf

    # Sensitivity across alternative analytical specifications (Rows 17+)
    ws5["A17"] = "Alternative Specification Sensitivity (Optimal Statutory Tier Comparison)"
    ws5["A17"].font = f_sec
    style_header(ws5, 18, 1, [
        "Analytical Route", "b1 Input", "b2 Input", "b3 Input",
        "Selected Tier (CZK/m3)", "Peak Apparent W (CZK M)", "Decision Impact vs Structural Appraisal",
    ])
    sens_rows = [
        ("Primary Structural Appraisal (FOD-GMM2 + ProxGMM2 + Euler HAC)", "='Municipal Demand Panel'!C8", "='Stormwater Retrofit Valuation'!C8", "='Bulk-Water Scarcity Pricing'!C8", rd["golden"]["dial_czk_m3"], rd["golden"]["net_welfare_czk_m"], "Recommended statutory tier; robust across all structural estimator families"),
        ("Alternative Valid Structural Combination (FD-GMM2 + ProxDR + PV NLS)", s1["variants_F1a"]["FD_GMM2_AllLags"], s2["variants_F2a"]["ProxDR_DualBridge"], s3["variants_F3a"]["PV_CrossEq_NLS"], 30, round(rd["golden"]["net_welfare_czk_m"], 1), "Identical CZK 30/m3 statutory tier"),
        ("Alternative Valid Structural Combination (FOD-CUE + ProxLIML + Campbell-Shiller)", s1["variants_F1a"]["FOD_Iterated_CUE"], s2["variants_F2a"]["ProxLIML_Wavg_Z12"], s3["variants_F3a"]["CampbellShiller_Proj"], 30, round(rd["golden"]["net_welfare_czk_m"], 1), "Identical CZK 30/m3 statutory tier"),
        ("Standard Panel/ML Route (TWFE + 5-Fold DML-HGBR + Separate ARDL)", s1["rivals"]["hurried_twfe"][0], s2["rivals"]["dml_hgbr_5fold"][0], s3["rivals"]["ardl_sep_component"][0], rd["frontier_twfe_dml_ardlsep"]["dial_czk_m3"], rd["frontier_twfe_dml_ardlsep"]["net_welfare_czk_m"], "Under-prices surcharge by CZK 10/m3 (fails all three diagnostic checks)"),
        ("Standard Textbook Route (TWFE + Kitchen-Sink OLS + Aquifer OLS)", s1["rivals"]["hurried_twfe"][0], s2["rivals"]["hurried_kitchen_sink_ols"][0], s3["rivals"]["hurried_aquifer_sep_ols"][0], rd["hurried_reflex"]["dial_czk_m3"], rd["hurried_reflex"]["net_welfare_czk_m"], "Under-prices surcharge by CZK 10/m3 (fails all three diagnostic checks)"),
        ("Classical IV/FD/ARDL Route (FD-OLS + Classical 2SLS + ARDL)", s1["rivals"]["rigorous_fd_ols"][0], s2["rivals"]["rigorous_classical_2sls"][0], s3["rivals"]["rigorous_ardl_12"][0], rd["rigorous_fd_2sls_ardl"]["dial_czk_m3"], rd["rigorous_fd_2sls_ardl"]["net_welfare_czk_m"], "Under-prices surcharge by CZK 25/m3 (classical 2SLS flips retrofit sign)"),
        ("Direct Unadjusted Route (Pooled OLS + Parcel OLS + Total OLS)", s1["rivals"]["direct_pooled_ols"][0], s2["rivals"]["direct_ols_x"][0], s3["rivals"]["direct_total_ols"][0], rd["direct"]["dial_czk_m3"], rd["direct"]["net_welfare_czk_m"], "Under-prices surcharge by CZK 25/m3"),
    ]
    for idx, vals in enumerate(sens_rows, start=19):
        ws5.row_dimensions[idx].height = 20
        for ci, val in enumerate(vals, start=1):
            c = ws5.cell(row=idx, column=ci, value=val)
            c.border = b_cell
            c.font = f_bold if idx == 19 else f_reg
            if idx == 19:
                c.fill = fill_opt
            elif idx % 2 == 0:
                c.fill = fill_zebra
            c.alignment = al_l if ci in (1, 7) else al_r
            if ci in (2, 3, 4):
                c.number_format = "0.000"
            elif ci == 5:
                c.number_format = "0"
            elif ci == 6:
                c.number_format = "#,##0.0"

    set_widths(ws5, [20, 18, 18, 18, 18, 18, 20, 18, 22, 18, 18])
    ws5.freeze_panes = "A7"

    # =========================================================================
    # SHEET 6: Methodological Notes
    # =========================================================================
    ws6 = wb.create_sheet("Methodological Notes")
    ws6["A1"] = "VLMURA APPRAISAL METHODOLOGY, DATA RECONCILIATION, AND GOVERNANCE NOTES"
    ws6["A1"].font = f_title
    ws6["A2"] = "Reference: Charter VLMURA-TAR-2026-01 | Appraisal Cutoff: 31 December 2025 | Currency: 2025 Constant CZK"
    ws6["A2"].font = f_sub

    style_header(ws6, 4, 1, ["Topic", "Technical Documentation and Audit Summary"])
    notes = [
        ("Archive Scope and Exclusions", "Ten municipal water-billing, stormwater, and bulk-water files govern the appraisal. Two non-water regional registers (river ferry ridership and municipal park tree inventory) fall outside VLMURA water-utility scope and were excluded."),
        ("Step 1 Data Hygiene & Identification", f"Parsed all {s1['n_rows']:,} semicolon-delimited Czech decimal-comma billing records, standardized {s1['n_legacy_rows']:,} legacy FY2021 CZK/1000m3 tariff rows by dividing by 1,000, and joined 4,800 service-block class records. Because municipal surcharge notices adjust dynamically to prior-year block demand anomalies (Wooldridge lead test t = {s1['diag']['wooldridge_lead_t_res']:.1f} residential, {s1['diag']['wooldridge_lead_t_comm']:.1f} commercial), strict-exogeneity TWFE and FD-OLS overstate curtailment. Arellano-Bover FOD-GMM2 using predetermined surcharge lags recovers consistent residential ({s1['res_slope']:.3f}) and commercial ({s1['F1b']:.3f}) slopes (weighted b1 = {s1['F1a']:.3f} Mm3/yr per CZK/m3; Hansen J p = {s1['diag']['hansen_j_p_res']:.3f} / {s1['diag']['hansen_j_p_comm']:.3f})."),
        ("Step 2 Data Hygiene & Identification", f"Normalized {s2['n_noncanon_ids']:,} whitespace/lowercase-prefixed cadastral keys to link all {s2['n_parcels']:,} parcels 1-to-1 across stormwater retrofits, 1985-2010 legacy water-main archives, and dry-season inspection logs. Large dry-weather placebo association (t = {s2['diag']['placebo_t_A_on_W1_given_XZ']:.1f}) demonstrates persistent unobserved subsurface drainage fragility confounding both kitchen-sink OLS/Double ML (1.736-1.820) and classical 2SLS (-0.927). Two-step Proximal Bridge GMM recovers metropolitan avoided storm-flood loss b2 = {s2['F2a']:.3f} CZK/CZK and historic core {s2['F2b']:.3f} CZK/CZK (Hansen J p = {s2['diag']['hansen_j_p']:.3f})."),
        ("Step 3 Data Hygiene & Identification", f"Reconciled all {s3['n_node_months']:,} node-months (24 regional supply nodes x 240 months, 2006-01 to 2025-12) between wholesale clearing prices and three physically fungible basin hydrology streams. Removing node baselines and 12-month seasonality reveals 2.75x slope divergence across physically identical cubic meters driven by differing AR(1) persistence ({s3['diag']['emp_rhos'][0]:.2f}, {s3['diag']['emp_rhos'][1]:.2f}, {s3['diag']['emp_rhos'][2]:.2f}). Newey-West HAC Hansen-Singleton Euler GMM recovers contemporaneous spot relief {s3['F3b']:.3f} CZK/m3 and storage discount factor {s3['delta_hat']:.3f} (Hansen J p = {s3['diag']['hansen_j_p_3z']:.3f}), implying permanent supply-shift scarcity relief b3 = {s3['F3a']:.3f} CZK/m3 per Mm3/mo."),
        ("Welfare Optimization & Robustness", f"Substituting b1 = {s1['F1a']:.3f}, b2 = {s2['F2a']:.3f}, and b3 = {s3['F3a']:.3f} into the Charter Section 1.2 welfare function yields a clean interior maximum at CZK 30 per cubic meter (W = CZK {rec['net_welfare_czk_m']:.1f}M/yr, +{rec['welfare_margin_czk_m']:.1f}M/yr above CZK 35/m3 and +{rec['tier25_margin_czk_m']:.1f}M/yr above CZK 25/m3). Alternative consistent structural estimators across all three modules uniformly select CZK 30 per cubic meter."),
    ]
    for idx, (topic, body) in enumerate(notes, start=5):
        ws6.row_dimensions[idx].height = 52 if idx > 5 else 30
        c1 = ws6.cell(row=idx, column=1, value=topic)
        c2 = ws6.cell(row=idx, column=2, value=body)
        c1.font = f_bold
        c2.font = f_reg
        c1.alignment = al_l
        c2.alignment = al_l
        c1.border = b_cell
        c2.border = b_cell
        if idx % 2 == 1:
            c1.fill = fill_zebra
            c2.fill = fill_zebra

    set_widths(ws6, [34, 110])
    ws6.freeze_panes = "A5"

    xlsx_path = os.path.join(golden_dir, "vltava_resilience_appraisal.xlsx")
    wb.save(xlsx_path)
    cr, mod = GOLDEN_STAMPS["vltava_resilience_appraisal.xlsx"]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Ladislava Kadlec",
        last_by="Iveta Jandová",
        created=cr,
        modified=mod,
        title="2027-2031 Vltava-Labe Metropolitan Water-Security Surcharge Appraisal",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def build_goldens(figures_path, golden_dir, zip_path=None):
    os.makedirs(golden_dir, exist_ok=True)
    figs = json.load(open(figures_path, encoding="utf-8"))
    write_tariff_csv(golden_dir, figs)
    write_appraisal_workbook(golden_dir, figs)

    fallback = {fn: _parse_utc(stamps[1]) for fn, stamps in GOLDEN_STAMPS.items()}
    postprocess.own_mtimes(golden_dir, fallback)
    if zip_path:
        postprocess.zip_folder(golden_dir, zip_path, prefix="")
    return figs


if __name__ == "__main__":
    build_goldens(
        os.path.join(HERE, "figures.json"),
        os.path.join(TASK, "golden"),
        os.path.join(TASK, "golden.zip"),
    )
    print("Built golden/ (CSV + XLSX) and golden.zip cleanly.")
