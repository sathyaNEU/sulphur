#!/usr/bin/env python3
"""Build all three golden deliverables and cut target.zip and golden.zip for ag_task4 (v4).

Deliverables (matching prompt.txt exactly):
  1. deltalijn_phasing_forecast.csv      (machine-readable 2027-2032 phasing schedule)
  2. deltalijn_spatial_appraisal.xlsx    (6 domain-native live-formula sheets, normalized OOXML)
  3. deltalijn_board_briefing.pptx       (6 executive widescreen slides with matplotlib charts, normalized OOXML)

Strict anti-templating & golden-realism compliance:
  - Zero Step1/2/3, Falsification, F1/F2/F3, Method Grid, Drop-One, or Route Comparisons tabs.
  - Every summary cell formula-driven and verified via LibreOffice Calc recalculation (0 formula errors).
  - Distinct post-as-of timestamps (< ship date 2026-12-17) and deterministic zip cuts.
"""
import csv
import datetime as dt
import io
import json
import os
import shutil
import subprocess
import sys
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

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))
import postprocess  # noqa: E402
from sim import NACE_SECTORS, ORG_NAME, PERSONAS  # noqa: E402

NAVY = "#16324F"
TEAL = "#1F6E8C"
OCHRE = "#C87D20"
CRIMSON = "#A83232"
SLATE = "#44546A"
LIGHT_BG = "#F4F7FA"
SAGE = "#2E7D5B"


def _write_phasing_csv(golden_dir, figs):
    path = os.path.join(golden_dir, "deltalijn_phasing_forecast.csv")
    fields = [
        "year",
        "authorized_plan",
        "outer_corridor_mode",
        "tod_zoning_regime",
        "cofinancing_horizon",
        "direct_capex_eur_m",
        "national_cofinancing_eur_m",
        "regional_municipal_share_eur_m",
        "direct_gva_eur_m",
        "total_type1_regional_gva_eur_m",
        "indicative_office_lvc_eur_m",
        "projected_outer_branch_gain_k_day",
        "projected_suburban_relief_k_day",
        "dedicated_office_tod_uplift_pct",
        "dedicated_res_station_hub_eur_sqm",
        "deltalijn_type1_gva_multiplier",
        "prog_local_supply_retention_pct",
    ]
    comp = figs["recommendation_components"]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in figs["phasing_trajectory_2027_2032"]:
            w.writerow({
                "year": r["year"],
                "authorized_plan": figs["recommendation"],
                "outer_corridor_mode": comp["mode_phasing"],
                "tod_zoning_regime": comp["tod_zoning_lvc"],
                "cofinancing_horizon": comp["national_cofinancing"],
                "direct_capex_eur_m": f"{r['direct_capex_eur_m']:.2f}",
                "national_cofinancing_eur_m": f"{r['national_cofinancing_eur_m']:.2f}",
                "regional_municipal_share_eur_m": f"{r['regional_municipal_share_eur_m']:.2f}",
                "direct_gva_eur_m": f"{r['direct_gva_eur_m']:.2f}",
                "total_type1_regional_gva_eur_m": f"{r['total_type1_regional_gva_eur_m']:.2f}",
                "indicative_office_lvc_eur_m": f"{r['indicative_office_lvc_eur_m']:.2f}",
                "projected_outer_branch_gain_k_day": f"{r['projected_outer_branch_gain_k_day']:.2f}",
                "projected_suburban_relief_k_day": f"{r['projected_suburban_relief_k_day']:.2f}",
                "dedicated_office_tod_uplift_pct": f"{figs['F2a_office_uplift_pct']:.1f}",
                "dedicated_res_station_hub_eur_sqm": f"{figs['F2b_res_tod_hub_eur']:.0f}",
                "deltalijn_type1_gva_multiplier": f"{figs['F3a_regional_gva_mult']:.3f}",
                "prog_local_supply_retention_pct": f"{figs['F3b_prog_retention_pct']:.2f}",
            })
    return path


def _verify_calc_formulas(xlsx_path):
    """Recalculate with LibreOffice Calc and assert zero formula errors across all sheets."""
    work = tempfile.mkdtemp(prefix="calc-chk-")
    try:
        prof = "file://" + os.path.join(work, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", work, xlsx_path],
            check=True, capture_output=True, timeout=180, env=dict(os.environ, TZ="UTC"),
        )
        out_x = os.path.join(work, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(out_x, data_only=True)
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        n_formulas = 0
        errs = []
        bad_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")
        for sname in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sname], wb_v[sname]
            for row in ws_f.iter_rows():
                for cell in row:
                    val = cell.value
                    if isinstance(val, str) and val.startswith("="):
                        n_formulas += 1
                        cv = ws_v[cell.coordinate].value
                        if cv is None or (isinstance(cv, str) and any(t in cv for t in bad_tokens)):
                            errs.append(f"{sname}!{cell.coordinate}: formula={val!r} -> {cv!r}")
        wb_v.close()
        wb_f.close()
        assert not errs, f"Excel formula errors: {errs[:5]}"
        assert n_formulas >= 40, f"Too few live formulas: {n_formulas}"
        return n_formulas
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _write_appraisal_xlsx(golden_dir, figs):
    path = os.path.join(golden_dir, "deltalijn_spatial_appraisal.xlsx")
    wb = openpyxl.Workbook()

    f_navy = PatternFill("solid", fgColor="16324F")
    f_sub = PatternFill("solid", fgColor="E9EFF5")
    f_acc = PatternFill("solid", fgColor="E6F3EE")
    f_warn = PatternFill("solid", fgColor="FDF1E6")
    f_tot = PatternFill("solid", fgColor="F2F4F7")

    t_title = Font(name="Calibri", size=13, bold=True, color="16324F")
    t_sub = Font(name="Calibri", size=9.5, italic=True, color="44546A")
    t_sec = Font(name="Calibri", size=11, bold=True, color="16324F")
    t_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    t_bold = Font(name="Calibri", size=10, bold=True, color="111111")
    t_body = Font(name="Calibri", size=10, color="111111")
    t_call = Font(name="Calibri", size=10.5, bold=True, color="16324F")
    thin = Side(style="thin", color="C5CFD9")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_hdr(ws, row_idx, cols):
        for ci, txt in enumerate(cols, 1):
            c = ws.cell(row=row_idx, column=ci, value=txt)
            c.font = t_hdr
            c.fill = f_navy
            c.alignment = Alignment(horizontal="center" if ci > 1 else "left", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[row_idx].height = 24

    def style_row(ws, row_idx, n_cols, bold=False, fill=None):
        for ci in range(1, n_cols + 1):
            c = ws.cell(row=row_idx, column=ci)
            c.font = t_bold if bold else t_body
            if fill is not None:
                c.fill = fill
            c.border = bdr

    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]

    # =========================================================================
    # Sheet 1: Executive Phasing Plan (opens on committed recommendation)
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Executive Phasing Plan"
    ws1["A1"] = "Deltalijn 2027-2032 Corridor Phasing and Station-Precinct Zoning Authorization"
    ws1["A1"].font = t_title
    ws1["A2"] = f"{ORG_NAME}  |  Valuation Cutoff: 2025-12-31  |  2025 Constant EUR"
    ws1["A2"].font = t_sub

    ws1.merge_cells("A4:G4")
    ws1["A4"] = (
        "Recommendation: Authorize Plan P2-Standard (Core Rail plus Outer Express BRT Feeder, Standard Commercial-Anchor "
        "TOD Land-Value Capture, and 6-Year Standard National Co-Financing over 2027-2032), rejecting Full Dual-Branch "
        "Heavy Rail, Deficit-Grant Required TOD, and an Accelerated 4-Year Growth Bond."
    )
    ws1["A4"].font = t_call
    ws1["A4"].fill = f_acc
    ws1["A4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws1.row_dimensions[4].height = 34
    for ci in range(1, 8):
        ws1.cell(row=4, column=ci).border = bdr

    ws1["A6"] = "Statutory Charter Benchmark Assessment (Live Links to Model Tabs)"
    ws1["A6"].font = t_sec
    style_hdr(ws1, 7, [
        "Spatial Appraisal Dimension", "Estimate", "Unit", "Lower Threshold",
        "Upper Threshold", "Statutory Band", "Authorized Mandate",
    ])

    ws1.cell(row=8, column=1, value="2030 Core-to-Outer Polder Daily Commuting Gain")
    ws1.cell(row=8, column=2, value="='Commuting Network Forecast'!E12/1000").number_format = "0.00"
    ws1.cell(row=8, column=3, value="k commuters/day")
    ws1.cell(row=8, column=4, value=35.0).number_format = "0.00"
    ws1.cell(row=8, column=5, value=58.0).number_format = "0.00"
    ws1.cell(row=8, column=6, value='=IF(B8<D8,"Band 0",IF(B8<E8,"Band 1","Band 2"))')
    ws1.cell(row=8, column=7, value='=IF(B8<D8,"Core Rail Spine Only",IF(B8<E8,"Core Rail + Outer Express BRT Feeder","Full Dual-Branch Heavy Rail"))')
    style_row(ws1, 8, 7)

    ws1.cell(row=9, column=1, value="2030 Core-to-Suburban Ring Daily Commuting Relief")
    ws1.cell(row=9, column=2, value="='Commuting Network Forecast'!C15").number_format = "0.00"
    ws1.cell(row=9, column=3, value="k commuters/day")
    ws1.cell(row=9, column=4, value="-")
    ws1.cell(row=9, column=5, value="-")
    ws1.cell(row=9, column=6, value="Supporting KPI")
    ws1.cell(row=9, column=7, value="Peak commuter relief across 13 Suburban Ring wards under Plan P2-Standard")
    style_row(ws1, 9, 7)

    ws1.cell(row=10, column=1, value="Dedicated Commercial-Office TOD Land-Value Uplift")
    ws1.cell(row=10, column=2, value="='Station Land-Value Model'!C13").number_format = "0.0"
    ws1.cell(row=10, column=3, value="% uplift")
    ws1.cell(row=10, column=4, value=190.0).number_format = "0.0"
    ws1.cell(row=10, column=5, value=260.0).number_format = "0.0"
    ws1.cell(row=10, column=6, value='=IF(B10<D10,"Band 0",IF(B10<E10,"Band 1","Band 2"))')
    ws1.cell(row=10, column=7, value='=IF(B10<D10,"Deficit-Grant Required TOD",IF(B10<E10,"Standard Commercial-Anchor TOD LVC","Self-Financing High-Yield TOD"))')
    style_row(ws1, 10, 7)

    ws1.cell(row=11, column=1, value="Dedicated Residential Station-Hub Expected Land Value")
    ws1.cell(row=11, column=2, value="='Station Land-Value Model'!C14").number_format = "#,##0"
    ws1.cell(row=11, column=3, value="EUR/m^2")
    ws1.cell(row=11, column=4, value="-")
    ws1.cell(row=11, column=5, value="-")
    ws1.cell(row=11, column=6, value="Supporting KPI")
    ws1.cell(row=11, column=7, value="Arithmetic expected fiscal base at station hub (A_hub=+1.15)")
    style_row(ws1, 11, 7)

    ws1.cell(row=12, column=1, value="Deltalijn Type-I Regional GVA Multiplier")
    ws1.cell(row=12, column=2, value="='Regional Input-Output Model'!C16").number_format = "0.000"
    ws1.cell(row=12, column=3, value="EUR/EUR")
    ws1.cell(row=12, column=4, value=1.26).number_format = "0.00"
    ws1.cell(row=12, column=5, value=1.59).number_format = "0.00"
    ws1.cell(row=12, column=6, value='=IF(B12<D12,"Band 0",IF(B12<E12,"Band 1","Band 2"))')
    ws1.cell(row=12, column=7, value='=IF(B12<D12,"Extended 8-Year Co-Financing",IF(B12<E12,"6-Year Standard National Co-Financing","Accelerated 4-Year Growth Bond"))')
    style_row(ws1, 12, 7)

    ws1.cell(row=13, column=1, value="Programme-Weighted Local Supply Retention")
    ws1.cell(row=13, column=2, value="='Regional Input-Output Model'!C17").number_format = "0.00"
    ws1.cell(row=13, column=3, value="% local share")
    ws1.cell(row=13, column=4, value="-")
    ws1.cell(row=13, column=5, value="-")
    ws1.cell(row=13, column=6, value="Supporting KPI")
    ws1.cell(row=13, column=7, value="Direct-demand-weighted open-economy retention across 8 NACE sectors")
    style_row(ws1, 13, 7)

    ws1.cell(row=14, column=1, value="Authorized Charter Plan Designation")
    ws1.cell(row=14, column=2, value='=IF(AND(F8="Band 1",F10="Band 1",F12="Band 1"),"Plan P2-Standard","Other Plan")')
    ws1.cell(row=14, column=3, value="Band (1, 1, 1)")
    ws1.cell(row=14, column=4, value="6 Years")
    ws1.cell(row=14, column=5, value="2027-2032")
    ws1.cell(row=14, column=6, value="Aligned Middle Tier")
    ws1.cell(row=14, column=7, value="Core Rail + Express BRT | Standard TOD LVC | 6-Yr Standard Co-Financing")
    style_row(ws1, 14, 7, bold=True, fill=f_acc)

    ws1["A16"] = "Programme Financial and Economic Envelope (2027-2032, EUR Millions)"
    ws1["A16"].font = t_sec
    style_hdr(ws1, 17, ["Programme Total", "Amount (EUR M)", "Basis / Source Tab"])
    fin_summary = [
        ("Total Direct Capital Expenditure (2027-2032)", "='2027-2032 Capital Trajectory'!B11", "Core Rail + Outer Express BRT Feeder schedule"),
        ("National Co-Financing Grant (55% Share)", "='2027-2032 Capital Trajectory'!C11", "6-Year Standard National Co-Financing"),
        ("Regional and Municipal Capital Share (45%)", "='2027-2032 Capital Trajectory'!D11", "Provincie Zuid-Holland and RSMSA municipalities"),
        ("Direct Programme Gross Value Added", "='2027-2032 Capital Trajectory'!E11", "National NACE value-added shares on EUR 1,450M"),
        ("Total Type-I Regional Gross Value Added", "='2027-2032 Capital Trajectory'!F11", f"Direct GVA times {figs['F3a_regional_gva_mult']:.3f} Type-I regional multiplier"),
        ("Indicative Commercial-Office TOD LVC Yield", "='2027-2032 Capital Trajectory'!G11", "22% statutory capture on 48.5 ha upzoned office land"),
    ]
    for idx_f, (lbl, fml, note) in enumerate(fin_summary, 18):
        ws1.cell(row=idx_f, column=1, value=lbl)
        c = ws1.cell(row=idx_f, column=2, value=fml)
        c.number_format = "#,##0.0"
        c.alignment = Alignment(horizontal="right")
        ws1.cell(row=idx_f, column=3, value=note)
        style_row(ws1, idx_f, 3, bold=(idx_f in (18, 22)), fill=(f_tot if idx_f in (18, 22) else None))

    ws1.freeze_panes = "A8"
    for ci, w_col in enumerate([44, 16, 17, 15, 15, 16, 48], 1):
        ws1.column_dimensions[get_column_letter(ci)].width = w_col

    # =========================================================================
    # Sheet 2: Commuting Network Forecast
    # =========================================================================
    ws2 = wb.create_sheet("Commuting Network Forecast")
    ws2["A1"] = "2030 Outer Polder Branch Commuting Redistribution and Suburban Ring Relief"
    ws2["A1"].font = t_title
    ws2["A2"] = "Source: deltalijn_mobility_network.sqlite (48 employment hubs x 30 residential wards; 20-node LogNormal Mixed Logit)"
    ws2["A2"].font = t_sub

    ws2["A4"] = "Outer Polder Branch Core-Hub Commuter Forecast by Ward (Daily Weekday Commuters)"
    ws2["A4"].font = t_sec
    style_hdr(ws2, 5, [
        "Ward ID", "Outer Polder Ward Name", "2025 Baseline Core Commuters",
        "2030 Projected (Mixed Logit)", "2030 Net Gain (Mixed Logit)",
        "2030 Projected (Spline IIA Benchmark)", "2030 Net Gain (Spline IIA Benchmark)",
    ])
    for idx_w, wrow in enumerate(s1["ward_breakdown"], 6):
        ws2.cell(row=idx_w, column=1, value=wrow["ward_id"])
        ws2.cell(row=idx_w, column=2, value=wrow["ward_name"])
        ws2.cell(row=idx_w, column=3, value=wrow["base_core_2025"]).number_format = "#,##0.0"
        ws2.cell(row=idx_w, column=4, value=wrow["proj_core_2030_mixed_logit"]).number_format = "#,##0.0"
        ws2.cell(row=idx_w, column=5, value=f"=D{idx_w}-C{idx_w}").number_format = "#,##0.0"
        ws2.cell(row=idx_w, column=6, value=wrow["proj_core_2030_spline_iia"]).number_format = "#,##0.0"
        ws2.cell(row=idx_w, column=7, value=f"=F{idx_w}-C{idx_w}").number_format = "#,##0.0"
        style_row(ws2, idx_w, 7)

    ws2.cell(row=12, column=1, value="TOTAL")
    ws2.cell(row=12, column=2, value="All 6 Outer Polder Branch Wards (from 22 Core Hubs)")
    for ci, col in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws2.cell(row=12, column=ci, value=f"=SUM({col}6:{col}11)")
        c.number_format = "#,##0.0"
    style_row(ws2, 12, 7, bold=True, fill=f_sub)

    ws2["A14"] = "Committed Commuting Model Parameters and Metropolitan Summary"
    ws2["A14"].font = t_sec
    hv = s1["historical_validation"]
    s1_meta = [
        ("2030 Core-to-Suburban Ring Daily Commuting Relief (22 core hubs to 13 Suburban Ring wards, k/day)", round(s1["golden_sub_k"], 4), "0.00", f"Band: {figs['F1b_band'][0]:.2f} to {figs['F1b_band'][1]:.2f} k/day (2025 baseline {s1['diagnostics']['base_sub_k']:.2f}k/day)"),
        ("Core-to-Outer Polder Gain (thousands/day)", "=E12/1000", "0.00", f"Band: {figs['F1a_band'][0]:.2f} to {figs['F1a_band'][1]:.2f} k/day (Band 1: 35k to 58k)"),
        ("Fitted Log-Travel-Disutility Mean (mu_b)", round(s1["diagnostics"]["mu_b"], 4), "0.0000", "Implies median beta = exp(mu_b)"),
        ("Fitted Log-Travel-Disutility Dispersion (sigma_b)", round(s1["diagnostics"]["sig_b"], 4), "0.0000", "Captures continuous worker heterogeneity"),
        ("2022-2025 Upgraded-Pair Shift RMSE (352 pairs)", hv["backcast_2025_fit"]["lognormal_mxl"]["upg_rmse"], "0.00", f"Mixed Logit vs Spline PPML {hv['backcast_2025_fit']['spline_ppml']['upg_rmse']:.2f} and Power Pivot {hv['backcast_2025_fit']['power_pivot']['upg_rmse']:.2f}"),
        ("Choice-Set Congestion Residual Slope (Mixed Logit vs Spline IIA)", round(s1["diagnostics"]["cong_slope_gold"], 4), "0.0000", f"Spline IIA leaves slope {s1['diagnostics']['cong_slope_rigorous']:.4f} (NLL gain {s1['diagnostics']['nll_gain_over_spline']:,.1f} nats)"),
    ]
    for idx_m, (lbl, val, fmt, note) in enumerate(s1_meta, 15):
        ws2.cell(row=idx_m, column=1, value=lbl)
        ws2.merge_cells(start_row=idx_m, start_column=1, end_row=idx_m, end_column=2)
        c = ws2.cell(row=idx_m, column=3, value=val)
        c.number_format = fmt
        ws2.cell(row=idx_m, column=4, value=note)
        ws2.merge_cells(start_row=idx_m, start_column=4, end_row=idx_m, end_column=7)
        style_row(ws2, idx_m, 7, bold=(idx_m in (15, 16)), fill=(f_acc if idx_m in (15, 16) else None))

    ws2["A22"] = "Alternative Preference Specifications and IIA Benchmarks"
    ws2["A22"].font = t_sec
    style_hdr(ws2, 23, ["Specification", "Model Class", "Outer Gain (k/day)", "Suburban Relief (k/day)", "Implied Corridor Mode"])
    s1_specs = [
        ("LogNormal Mixed Logit (GH20, Primary)", "Random-Coefficient Choice", s1["golden_gain_k"], s1["golden_sub_k"]),
        ("LogNormal Mixed Logit Observed-Flow Pivot (GH20)", "Random-Coefficient Choice", s1["variants"]["LogNormal_GH20_Pivot"]["gain_k"], s1["variants"]["LogNormal_GH20_Pivot"]["sub_k"]),
        ("Latent-Class Logit (K=4 Classes)", "Discrete-Mixture Choice", s1["variants"]["LatentClass_K4"]["gain_k"], s1["variants"]["LatentClass_K4"]["sub_k"]),
        ("Gamma Mixed Logit", "Random-Coefficient Choice", s1["variants"]["Gamma_ML"]["gain_k"], s1["variants"]["Gamma_ML"]["sub_k"]),
        ("Cubic-Spline PPML Gravity (IIA Benchmark)", "Homogeneous IIA (Biased)", s1["routes"]["rigorous"]["gain_k"], s1["routes"]["rigorous"]["sub_k"]),
        ("Tanner-Gamma PPML Gravity (IIA Benchmark)", "Homogeneous IIA (Biased)", s1["routes"]["hurried"]["gain_k"], s1["routes"]["hurried"]["sub_k"]),
        ("Power-Law Observed-Flow Pivot (IIA Benchmark)", "Homogeneous IIA Pivot (Biased)", s1["routes"]["pow_pivot"]["gain_k"], s1["routes"]["pow_pivot"]["sub_k"]),
    ]
    for idx_sp, (nm, cls, gv, sv) in enumerate(s1_specs, 24):
        ws2.cell(row=idx_sp, column=1, value=nm)
        ws2.cell(row=idx_sp, column=2, value=cls)
        ws2.cell(row=idx_sp, column=3, value=round(gv, 2)).number_format = "0.00"
        ws2.cell(row=idx_sp, column=4, value=round(sv, 2)).number_format = "0.00"
        ws2.cell(row=idx_sp, column=5, value=f'=IF(C{idx_sp}<35,"Core Rail Only",IF(C{idx_sp}<58,"Core Rail + Express BRT","Full Heavy Rail"))')
        style_row(ws2, idx_sp, 5, fill=(f_warn if "Biased" in cls else (f_acc if "Primary" in nm else None)))

    ws2.freeze_panes = "A6"
    for ci, w_col in enumerate([26, 28, 18, 22, 24, 22, 22], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w_col

    # =========================================================================
    # Sheet 3: Station Land-Value Model
    # =========================================================================
    ws3 = wb.create_sheet("Station Land-Value Model")
    ws3["A1"] = "Exclusionary TOD Station-Precinct Land-Value Appraisal (Open Ascending Auction Model)"
    ws3["A1"].font = t_title
    ws3["A2"] = "Source: zuid_holland_mixed_use_parcel_sales.csv (20,000 openbare veiling bij opbod sales standardized to EUR/m^2) + deltalijn_station_precinct_zoning_plan.json"
    ws3["A2"].font = t_sub

    ws3["A4"] = "Structural Three-Sector Private Bid Parameters (Ascending-Auction Second-Order-Statistic MLE)"
    ws3["A4"].font = t_sec
    style_hdr(ws3, 5, [
        "Land-Use Sector", "Observed Auction Wins", "Intercept (a_k)",
        "Accessibility Slope (b_k)", "Lot Frontage (g_k)", "Sector Shifter (z_k)", "Log-Bid Dispersion (sigma_k)",
    ])
    sec_rows = [
        ("Commercial Office", s2["diagnostics"]["n_office"], s2["params"]["office"]),
        ("Industrial Logistics", s2["diagnostics"]["n_logistics"], s2["params"]["logistics"]),
        ("Residential", s2["diagnostics"]["n_residential"], s2["params"]["residential"]),
    ]
    for idx_s, (snm, nwin, prm) in enumerate(sec_rows, 6):
        ws3.cell(row=idx_s, column=1, value=snm)
        ws3.cell(row=idx_s, column=2, value=nwin).number_format = "#,##0"
        ws3.cell(row=idx_s, column=3, value=round(prm["a"], 5)).number_format = "0.0000"
        ws3.cell(row=idx_s, column=4, value=round(prm["b"], 5)).number_format = "0.0000"
        ws3.cell(row=idx_s, column=5, value=round(prm["g"], 5)).number_format = "0.0000"
        ws3.cell(row=idx_s, column=6, value=round(prm["z"], 5)).number_format = "0.0000"
        ws3.cell(row=idx_s, column=7, value=round(prm["sig"], 5)).number_format = "0.0000"
        style_row(ws3, idx_s, 7)
    ws3.cell(row=9, column=1, value="Total Mixed-Use Open Ascending Auction Sample (2020-2025)")
    ws3.cell(row=9, column=2, value="=SUM(B6:B8)").number_format = "#,##0"
    ws3.cell(row=9, column=3, value=f"Includes {s2['diagnostics']['n_are_rows']} pre-2021 Dutch are records converted at 100 m^2/are (Delta LL +{s2['diagnostics']['delta_ll_asc_vs_fp']:,.1f} nats vs First-Price B_(1))")
    ws3.merge_cells("C9:G9")
    style_row(ws3, 9, 7, bold=True, fill=f_tot)

    ws3["A11"] = "Zoning Target Evaluation Coordinates and Committed TOD Appraisal Results"
    ws3["A11"].font = t_sec
    style_hdr(ws3, 12, ["Appraisal Parameter / Output", "Coordinate / Formula Basis", "Value", "Unit", "Charter Band / Note"])
    ws3.cell(row=13, column=1, value="Dedicated Commercial-Office TOD Percentage Uplift")
    ws3.cell(row=13, column=2, value="A_pre = -0.60 to A_post = +0.90 (delta = 1.50)")
    ws3.cell(row=13, column=3, value="=100*(EXP(D6*(0.90-(-0.60)))-1)").number_format = "0.0"
    ws3.cell(row=13, column=4, value="% uplift")
    ws3.cell(row=13, column=5, value=f"Band {figs['F2a_band'][0]:.1f}% to {figs['F2a_band'][1]:.1f}% (Charter Band 1: 190% to 260%)")
    style_row(ws3, 13, 5, bold=True, fill=f_acc)

    ws3.cell(row=14, column=1, value="Dedicated Residential Station-Hub Expected Land Value")
    ws3.cell(row=14, column=2, value="A_hub = +1.15, X_ref = 0.10, Z2_ref = 0.15 (arithmetic mean)")
    ws3.cell(row=14, column=3, value="=EXP(C8+D8*1.15+E8*0.10+F8*0.15+0.5*G8^2)").number_format = "#,##0.0"
    ws3.cell(row=14, column=4, value="EUR/m^2")
    ws3.cell(row=14, column=5, value=f"Band: EUR {figs['F2b_band'][0]:,.0f} to EUR {figs['F2b_band'][1]:,.0f}/m^2")
    style_row(ws3, 14, 5, bold=True, fill=f_acc)

    ws3.cell(row=15, column=1, value="Pre-Rail Unconditional Office Expected Land Value (Baseline)")
    ws3.cell(row=15, column=2, value="A_pre = -0.60, X = 0.00, Z0 = 0.00 (arithmetic mean)")
    ws3.cell(row=15, column=3, value="=EXP(C6+D6*(-0.60)+0.5*G6^2)").number_format = "#,##0.0"
    ws3.cell(row=15, column=4, value="EUR/m^2")
    ws3.cell(row=15, column=5, value="Baseline for 48.5 ha upzoned commercial-office LVC projection")
    style_row(ws3, 15, 5)

    ws3["A17"] = "Ascending-Auction Valuation Specifications vs Misspecified Benchmarks"
    ws3["A17"].font = t_sec
    style_hdr(ws3, 18, ["Specification", "Model Class", "Office TOD Uplift (%)", "Res. Hub Value (EUR/m^2)", "Implied TOD Regime"])
    s2_specs = [
        ("Ascending-Auction 3-Sector Normal MLE (Primary)", "Structural Ascending Auction", s2["golden_up_pct"], s2["golden_res_eur"]),
        ("Unrestricted All-Covariate Ascending-Auction MLE", "Structural Ascending Auction", s2["variants"]["AscAuction_Normal_AllCovs"]["up_pct"], s2["variants"]["AscAuction_Normal_AllCovs"]["res_eur"]),
        ("Correlated 1-Factor Ascending-Auction MLE", "Structural Ascending Auction", s2["variants"]["AscAuction_Corr1Factor"]["up_pct"], s2["variants"]["AscAuction_Corr1Factor"]["res_eur"]),
        ("Student-t (df=15) Ascending-Auction MLE", "Structural Ascending Auction", s2["variants"]["AscAuction_StudentT15"]["up_pct"], s2["variants"]["AscAuction_StudentT15"]["res_eur"]),
        ("First-Price B_(1) 3-Sector MLE (Misspecified Format)", "Wrong Auction Format (Biased)", s2["routes"]["rigorous"]["up_pct"], s2["routes"]["rigorous"]["res_eur"]),
        ("Binary Heckman ML (All Covariates, Misspecified)", "Runner-Up Selection (Biased)", s2["routes"]["hurried"]["up_pct"], s2["routes"]["hurried"]["res_eur"]),
        ("Stratified Linear Hedonic OLS (Unadjusted)", "Naive Runner-Up OLS (Biased)", s2["routes"]["direct"]["up_pct"], s2["routes"]["direct"]["res_eur"]),
    ]
    for idx_sp, (nm, cls, upv, rv) in enumerate(s2_specs, 19):
        ws3.cell(row=idx_sp, column=1, value=nm)
        ws3.cell(row=idx_sp, column=2, value=cls)
        ws3.cell(row=idx_sp, column=3, value=round(upv, 1)).number_format = "0.0"
        ws3.cell(row=idx_sp, column=4, value=round(rv, 1)).number_format = "#,##0.0"
        ws3.cell(row=idx_sp, column=5, value=f'=IF(C{idx_sp}<190,"Deficit-Grant Required",IF(C{idx_sp}<260,"Standard Commercial-Anchor LVC","High-Yield Self-Financing"))')
        style_row(ws3, idx_sp, 5, fill=(f_warn if "Biased" in cls else (f_acc if "Primary" in nm else None)))

    ws3.freeze_panes = "A6"
    for ci, w_col in enumerate([46, 38, 18, 22, 44, 18, 22], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = w_col

    # =========================================================================
    # Sheet 4: Regional Input-Output Model
    # =========================================================================
    ws4 = wb.create_sheet("Regional Input-Output Model")
    ws4["A1"] = "Metropolitan Open-Economy Regional Purchase Coefficients and Type-I GVA Multiplier"
    ws4["A1"].font = t_title
    ws4["A2"] = "Source: cbs_national_io_and_accounts.xlsx + regional_subzone_sector_output_panel.csv (19,200 DEFINITIVE rows, 48 zones x 50 quarters 2013Q2-2025Q3)"
    ws4["A2"].font = t_sub

    ws4["A4"] = "Sector-Specific Supply Retention Estimates vs Non-Survey and Single-Equation Benchmarks"
    ws4["A4"].font = t_sec
    style_hdr(ws4, 5, [
        "NACE Code", "Industry Group", "Direct Capex (EUR M)", "Demand Weight (w_k)",
        "VA Share (v_k)", "ZH LQ", "FLQ (delta=0.30)", "LOO-Mean OLS (Biased)", "Leontief MLE RPC (r_k)",
    ])
    from analysis import load_pack
    pk = load_pack(TARGET_DIR)["s3"]
    for i in range(8):
        rn = 6 + i
        ws4.cell(row=rn, column=1, value=NACE_SECTORS[i][0])
        ws4.cell(row=rn, column=2, value=NACE_SECTORS[i][1])
        ws4.cell(row=rn, column=3, value=round(float(pk["capex_vec"][i]), 2)).number_format = "#,##0.00"
        ws4.cell(row=rn, column=4, value=f"=C{rn}/$C$14").number_format = "0.0000"
        ws4.cell(row=rn, column=5, value=round(float(pk["v_nat"][i]), 4)).number_format = "0.0000"
        ws4.cell(row=rn, column=6, value=round(float(pk["LQ"][i]), 4)).number_format = "0.0000"
        ws4.cell(row=rn, column=7, value=round(float(s3["r_flq30"][i]), 4)).number_format = "0.0000"
        ws4.cell(row=rn, column=8, value=round(float(s3["r_loo_ols"][i]), 4)).number_format = "0.0000"
        ws4.cell(row=rn, column=9, value=round(float(s3["r_gold"][i]), 4)).number_format = "0.0000"
        style_row(ws4, rn, 9)

    ws4.cell(row=14, column=1, value="TOTAL / WT")
    ws4.cell(row=14, column=2, value="Deltalijn Programme Direct-Demand-Weighted Summary")
    ws4.cell(row=14, column=3, value="=SUM(C6:C13)").number_format = "#,##0.00"
    ws4.cell(row=14, column=4, value="=SUM(D6:D13)").number_format = "0.0000"
    ws4.cell(row=14, column=5, value="=SUMPRODUCT(D6:D13,E6:E13)").number_format = "0.0000"
    ws4.cell(row=14, column=6, value="=SUMPRODUCT(D6:D13,F6:F13)").number_format = "0.0000"
    ws4.cell(row=14, column=7, value="=SUMPRODUCT(D6:D13,G6:G13)").number_format = "0.0000"
    ws4.cell(row=14, column=8, value="=SUMPRODUCT(D6:D13,H6:H13)").number_format = "0.0000"
    ws4.cell(row=14, column=9, value="=SUMPRODUCT(D6:D13,I6:I13)").number_format = "0.0000"
    style_row(ws4, 14, 9, bold=True, fill=f_sub)

    ws4.cell(row=16, column=1, value="Committed Type-I Regional GVA Multiplier")
    ws4.merge_cells("A16:B16")
    ws4.cell(row=16, column=3, value="=C19/C18").number_format = "0.000"
    ws4.cell(row=16, column=4, value="EUR GVA / EUR Direct GVA")
    ws4.merge_cells("D16:I16")
    style_row(ws4, 16, 9, bold=True, fill=f_acc)

    ws4.cell(row=17, column=1, value="Programme-Weighted Local Supply Retention (%)")
    ws4.merge_cells("A17:B17")
    ws4.cell(row=17, column=3, value="=100*I14").number_format = "0.00"
    ws4.cell(row=17, column=4, value="% of direct programme supply retained within Zuid-Holland")
    ws4.merge_cells("D17:I17")
    style_row(ws4, 17, 9, bold=True, fill=f_acc)

    ws4.cell(row=18, column=1, value="Direct Programme Gross Value Added (EUR M)")
    ws4.merge_cells("A18:B18")
    ws4.cell(row=18, column=3, value="=SUMPRODUCT(C6:C13,E6:E13)").number_format = "#,##0.00"
    ws4.cell(row=18, column=4, value="Direct GVA embedded in EUR 1,450M programme")
    ws4.merge_cells("D18:I18")
    style_row(ws4, 18, 9)

    ws4.cell(row=19, column=1, value="Total Type-I Direct + Indirect Regional GVA (EUR M)")
    ws4.merge_cells("A19:B19")
    ws4.cell(row=19, column=3, value=round(s3["total_gva_eur_m"], 4)).number_format = "#,##0.00"
    ws4.cell(row=19, column=4, value="Computed from v_nat' (I - diag(r_gold) A_nat)^-1 capex_vec")
    ws4.merge_cells("D19:I19")
    style_row(ws4, 19, 9)

    ws4["A21"] = "Regionalization Specification Comparison"
    ws4["A21"].font = t_sec
    style_hdr(ws4, 22, ["Specification", "Method Class", "Type-I GVA Multiplier", "Weighted Retention (%)", "Implied Co-Financing"])
    s3_specs = [
        ("Full-Information Leontief Precision MLE (Two-Way FE, Primary)", "Structural Covariance", s3["golden_gva_mult"], s3["golden_ret_pct"]),
        ("Off-Diagonal Shock Decorrelation GMM", "Structural Covariance", s3["variants"]["Decorr_GMM_Corr"]["gva_mult"], s3["variants"]["Decorr_GMM_Corr"]["retention_pct"]),
        ("Student-t (df=15) Structural QML", "Structural Covariance", s3["variants"]["Leontief_QML_t15"]["gva_mult"], s3["variants"]["Leontief_QML_t15"]["retention_pct"]),
        ("Macro-Regressed Leontief Precision MLE", "Structural Covariance", s3["variants"]["Leontief_MLE_MacroReg"]["gva_mult"], s3["variants"]["Leontief_MLE_MacroReg"]["retention_pct"]),
        ("Quarter-Demeaned First-Diff Leontief MLE", "Structural Covariance", s3["variants"]["Leontief_MLE_FirstDiff"]["gva_mult"], s3["variants"]["Leontief_MLE_FirstDiff"]["retention_pct"]),
        ("Row-Normalized A_off Panel OLS (Simultaneity Biased)", "Simultaneity-Biased OLS", s3["routes"]["rigorous"]["gva_mult"], s3["routes"]["rigorous"]["retention_pct"]),
        ("Leave-One-Out Mean Panel OLS (Simultaneity Biased)", "Simultaneity-Biased OLS", s3["routes"]["hurried"]["gva_mult"], s3["routes"]["hurried"]["retention_pct"]),
        ("Flegg Location Quotient (delta=0.30)", "Non-Survey LQ (Biased)", s3["routes"]["cutoff"]["gva_mult"], s3["routes"]["cutoff"]["retention_pct"]),
        ("Simple Location Quotient (SLQ)", "Non-Survey LQ (Biased)", s3["routes"]["direct"]["gva_mult"], s3["routes"]["direct"]["retention_pct"]),
    ]
    for idx_sp, (nm, cls, gmv, prv) in enumerate(s3_specs, 23):
        ws4.cell(row=idx_sp, column=1, value=nm)
        ws4.cell(row=idx_sp, column=2, value=cls)
        ws4.cell(row=idx_sp, column=3, value=round(gmv, 3)).number_format = "0.000"
        ws4.cell(row=idx_sp, column=4, value=round(prv, 2)).number_format = "0.00"
        ws4.cell(row=idx_sp, column=5, value=f'=IF(C{idx_sp}<1.26,"Extended 8-Yr",IF(C{idx_sp}<1.59,"6-Yr Standard Co-Financing","Accelerated 4-Yr Bond"))')
        style_row(ws4, idx_sp, 5, fill=(f_warn if "Biased" in cls else (f_acc if "Primary" in nm else None)))

    ws4.freeze_panes = "A6"
    for ci, w_col in enumerate([18, 46, 18, 18, 16, 12, 16, 20, 20], 1):
        ws4.column_dimensions[get_column_letter(ci)].width = w_col

    # =========================================================================
    # Sheet 5: 2027-2032 Capital Trajectory
    # =========================================================================
    ws5 = wb.create_sheet("2027-2032 Capital Trajectory")
    ws5["A1"] = "Plan P2-Standard Annual Capital, Co-Financing, GVA, and Ridership Trajectory (2027-2032)"
    ws5["A1"].font = t_title
    ws5["A2"] = "EUR Millions (2025 Constant Prices)  |  Matches deltalijn_phasing_forecast.csv identically"
    ws5["A2"].font = t_sub

    style_hdr(ws5, 4, [
        "Year", "Direct Capex (EUR M)", "National Co-Financing (55%)", "Regional Share (45%)",
        "Direct GVA (EUR M)", "Total Type-I GVA (EUR M)", "Indicative Office LVC (EUR M)",
        "Outer Branch Gain (k/day)", "Suburban Relief (k/day)",
    ])
    for idx_y, r in enumerate(figs["phasing_trajectory_2027_2032"], 5):
        ws5.cell(row=idx_y, column=1, value=r["year"])
        ws5.cell(row=idx_y, column=2, value=r["direct_capex_eur_m"]).number_format = "#,##0.00"
        ws5.cell(row=idx_y, column=3, value=f"=0.55*B{idx_y}").number_format = "#,##0.00"
        ws5.cell(row=idx_y, column=4, value=f"=B{idx_y}-C{idx_y}").number_format = "#,##0.00"
        ws5.cell(row=idx_y, column=5, value=f"=B{idx_y}*'Regional Input-Output Model'!$E$14").number_format = "#,##0.00"
        ws5.cell(row=idx_y, column=6, value=f"=E{idx_y}*'Regional Input-Output Model'!$C$16").number_format = "#,##0.00"
        ws5.cell(row=idx_y, column=7, value=r["indicative_office_lvc_eur_m"]).number_format = "#,##0.00"
        ws5.cell(row=idx_y, column=8, value=r["projected_outer_branch_gain_k_day"]).number_format = "0.00"
        ws5.cell(row=idx_y, column=9, value=r["projected_suburban_relief_k_day"]).number_format = "0.00"
        style_row(ws5, idx_y, 9)

    ws5.cell(row=11, column=1, value="2027-2032 Total / 2030 Steady State")
    for ci, col in [(2, "B"), (3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        ws5.cell(row=11, column=ci, value=f"=SUM({col}5:{col}10)").number_format = "#,##0.00"
    ws5.cell(row=11, column=8, value="=MAX(H5:H10)").number_format = "0.00"
    ws5.cell(row=11, column=9, value="=MAX(I5:I10)").number_format = "0.00"
    style_row(ws5, 11, 9, bold=True, fill=f_sub)

    ws5.freeze_panes = "A5"
    for ci, w_col in enumerate([30, 18, 22, 18, 18, 22, 24, 22, 22], 1):
        ws5.column_dimensions[get_column_letter(ci)].width = w_col

    # =========================================================================
    # Sheet 6: Methodology & Notes
    # =========================================================================
    ws6 = wb.create_sheet("Methodology & Notes")
    ws6["A1"] = "Appraisal Governance, Data Hygiene, and Estimation Notes"
    ws6["A1"].font = t_title
    ws6["A2"] = f"Prepared by {ORG_NAME} Spatial Economics Desk  |  As of 2025-12-31"
    ws6["A2"].font = t_sub

    ac = figs["assembly_counts"]
    notes = [
        ("As-Of Cutoff & Price Base", "All records close cleanly at 31 December 2025; monetary values are denominated in 2025 constant EUR."),
        ("Scope Exclusions", "Provincial recreational bicycle path counters (provincial_cycling_counter_monthly.json) and municipal listed-monument conservation registers (zuid_holland_heritage_monuments.tsv) are excluded per Charter Section 1.4."),
        ("Commuting Network Assembly", f"Uses peak door-to-door rail/transit-equivalent travel times (2025 and 2030) from deltalijn_mobility_network.sqlite across {ac['hubs']} employment hubs and {ac['wards']} residential wards ({ac['total_daily_commuters_2025']:,} weekday commuters; {ac['core_hubs']} core hubs to {ac['outer_wards']} Outer Polder Branch wards and {ac['suburban_wards']} intermediate Suburban Ring wards), holding 2025 hub employment fixed while ward totals adjust freely (Charter Sections 2.1 and 2.2) and validated on the 352-pair 2022-2025 timetable acceleration archive in historical_commuting_2022 (Charter Section 2.3)."),
        ("Open Ascending Land Auctions & Unit Hygiene", f"All {ac['parcel_sales']:,} mixed-use open ascending public auction closings (openbare veiling bij opbod, closing to the highest-bidding sector at the withdrawal price of the last competing bidder) in zuid_holland_mixed_use_parcel_sales.csv are parsed with semicolon delimiters and European comma decimals; {ac['legacy_are_rows']} pre-2021 records in Dutch ares convert to EUR/m^2 at 100 m^2 per are per Charter Section 3.3."),
        ("Regional Accounts Vintage & Retention Basis", f"Regional purchase coefficients measure observed metropolitan supply retention empirically from the CBS sub-regional quarterly output panel rather than non-survey employment ratios or location quotients (Charter Section 4.2), filtered strictly to the {ac['panel_definitive_rows']:,} latest DEFINITIVE CBS records (excluding {ac['panel_provisional_rows']:,} superseded PROVISIONAL releases) across 48 Zuid-Holland sub-regions and 50 closed quarters (2013Q2-2025Q3) per Charter Section 4.3."),
        ("Numerical Precision", "All underlying estimations run in IEEE float64 precision; display cells round commuting gain and Suburban Ring relief to 0.01k/day, office uplift to 0.1%, residential hub values to whole EUR/m^2, GVA multipliers to 0.001, and weighted retention to 0.01%."),
    ]
    style_hdr(ws6, 4, ["Topic", "Operational Specification"])
    for idx_n, (k, v) in enumerate(notes, 5):
        ws6.cell(row=idx_n, column=1, value=k)
        c = ws6.cell(row=idx_n, column=2, value=v)
        c.alignment = Alignment(wrap_text=True)
        ws6.row_dimensions[idx_n].height = 30
        style_row(ws6, idx_n, 2)
    ws6.column_dimensions["A"].width = 32
    ws6.column_dimensions["B"].width = 96

    wb.save(path)
    n_fml = _verify_calc_formulas(path)
    postprocess.normalize_ooxml(
        path,
        creator=PERSONAS["director"],
        last_by=PERSONAS["io_lead"],
        created="2026-01-05T10:12:00Z",
        modified="2026-01-12T16:45:00Z",
        excel=True,
        company=ORG_NAME,
    )
    return path, n_fml


def _make_chart_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return buf


def _chart_step1(figs):
    s1 = figs["step1"]
    labels = [
        "LogNormal Mixed Logit\n(Committed)",
        "Latent-Class K=4",
        "Cubic-Spline PPML\n(IIA Benchmark)",
        "Tanner-Gamma PPML\n(IIA Benchmark)",
        "Power-Law Pivot\n(IIA Benchmark)",
    ]
    vals = [
        s1["golden_gain_k"],
        s1["variants"]["LatentClass_K4"]["gain_k"],
        s1["routes"]["rigorous"]["gain_k"],
        s1["routes"]["hurried"]["gain_k"],
        s1["routes"]["pow_pivot"]["gain_k"],
    ]
    colors_bar = [TEAL, "#4A90A4", CRIMSON, "#C45B5B", "#9E2A2B"]
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    y = np.arange(len(labels))[::-1]
    bars = ax.barh(y, vals, color=colors_bar, height=0.58, edgecolor="none")
    ax.axvspan(35.0, 58.0, color="#E6F3EE", alpha=0.65, zorder=0, label="Band 1: Express BRT (35k-58k)")
    ax.axvline(35.0, color=SAGE, linestyle="--", linewidth=1.4)
    ax.axvline(58.0, color=OCHRE, linestyle="--", linewidth=1.4)
    ax.text(35.8, len(labels) - 0.55, "35.0k Floor\n(Defer below)", fontsize=8, color=SAGE, fontweight="bold", va="top")
    ax.text(58.8, len(labels) - 0.55, "58.0k Ceiling\n(Heavy Rail above)", fontsize=8, color=OCHRE, fontweight="bold", va="top")
    for b, v in zip(bars, vals):
        ax.text(v + 1.2, b.get_y() + b.get_height() / 2.0, f"{v:.2f}k", va="center", fontsize=9, fontweight="bold", color="#1A1A1A")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0, 105)
    ax.set_xlabel("2030 Core-to-Outer Polder Daily Commuting Gain (thousands/day)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_title("Mixed-Logit Commuting Gain Stays Inside the Express BRT Band (35k to 58k/day)", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.45)
    return _make_chart_bytes(fig)


def _chart_step2(figs):
    s2 = figs["step2"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.7))

    lbls = ["Ascending MLE\n(Committed)", "All-Cov\nAscending", "First-Price\nB_(1) MLE", "Stratified\nOLS", "Binary\nHeckman ML"]
    vals = [
        s2["golden_up_pct"],
        s2["variants"]["AscAuction_Normal_AllCovs"]["up_pct"],
        s2["routes"]["rigorous"]["up_pct"],
        s2["routes"]["direct"]["up_pct"],
        s2["routes"]["hurried"]["up_pct"],
    ]
    cols = [TEAL, "#4A90A4", CRIMSON, "#C45B5B", "#9E2A2B"]
    x = np.arange(len(lbls))
    ax1.axhspan(190.0, 260.0, color="#E6F3EE", alpha=0.65, zorder=0)
    ax1.axhline(190.0, color=SAGE, linestyle="--", linewidth=1.2)
    ax1.axhline(260.0, color=OCHRE, linestyle="--", linewidth=1.2)
    b1 = ax1.bar(x, vals, color=cols, width=0.58)
    for bar, v in zip(b1, vals):
        ax1.text(bar.get_x() + bar.get_width() / 2.0, v + 5, f"{v:.1f}%", ha="center", fontsize=8, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(lbls, fontsize=7.6)
    ax1.set_ylim(0, 290)
    ax1.set_ylabel("Dedicated Office TOD Uplift (%)", fontsize=8.8, fontweight="bold", color=NAVY)
    ax1.set_title("Ascending-Auction MLE Clears 190% LVC Floor", fontsize=9.4, fontweight="bold", color=NAVY)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    rvals = [
        s2["golden_res_eur"],
        s2["variants"]["AscAuction_Normal_AllCovs"]["res_eur"],
        s2["routes"]["rigorous"]["res_eur"],
        s2["routes"]["direct"]["res_eur"],
        s2["routes"]["hurried"]["res_eur"],
    ]
    b2 = ax2.bar(x, rvals, color=cols, width=0.58)
    for bar, v in zip(b2, rvals):
        ax2.text(bar.get_x() + bar.get_width() / 2.0, v + 22, f"{v:,.0f}", ha="center", fontsize=8, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(lbls, fontsize=7.6)
    ax2.set_ylim(0, 1480)
    ax2.set_ylabel("Residential Hub Value (EUR/m^2)", fontsize=8.8, fontweight="bold", color=NAVY)
    ax2.set_title("Residential Value Recovers Latent Private Bids", fontsize=9.4, fontweight="bold", color=NAVY)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.2)
    return _make_chart_bytes(fig)


def _chart_step3(figs):
    s3 = figs["step3"]
    rb = figs["rpc_bounds_pct"]
    short_sec = [
        "Civil & Rail (38%)", "Rail Equip (28%)", "Freight Log (14%)", "Energy Grid (12%)",
        "Gen Build (4%)", "Prof Svcs (2%)", "Real Estate (1%)", "Local Trade (1%)",
    ]
    y = np.arange(8)[::-1]
    h = 0.26
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.barh(y + h, [100.0 * x for x in s3["r_flq30"]], height=h, color="#C97B63",
            label=f"FLQ (delta=0.30): {s3['routes']['cutoff']['retention_pct']:.1f}% weighted")
    ax.barh(y, [100.0 * x for x in s3["r_loo_ols"]], height=h, color=OCHRE,
            label=f"LOO-Mean OLS: {s3['routes']['hurried']['retention_pct']:.1f}% weighted")
    ax.barh(y - h, [100.0 * x for x in s3["r_gold"]], height=h, color=TEAL,
            label=f"Leontief Precision MLE: {figs['F3b_prog_retention_pct']:.1f}% weighted")
    for yi, rg in zip(y, s3["r_gold"]):
        ax.text(100.0 * rg + 1.4, yi - h, f"{100.0 * rg:.1f}%", va="center", fontsize=7.6, fontweight="bold", color=NAVY)
    ax.set_yticks(y)
    ax.set_yticklabels(short_sec, fontsize=8.5)
    ax.set_xlim(0, 114)
    ax.set_xlabel("Local Supply Retention / Regional Purchase Coefficient (%)", fontsize=9.2, fontweight="bold", color=NAVY)
    ax.set_title(
        f"Cross-Hauling Cuts Tradable Capital Retention to {rb['tradable_min_pct']:.0f}%-{rb['tradable_max_pct']:.0f}% "
        f"(vs {rb['local_min_pct']:.0f}%-{rb['local_max_pct']:.0f}% Local Services)",
        fontsize=9.8, fontweight="bold", color=NAVY, pad=8,
    )
    ax.legend(loc="lower right", fontsize=8.0, frameon=True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.4)
    return _make_chart_bytes(fig)


def _chart_trajectory(figs):
    traj = figs["phasing_trajectory_2027_2032"]
    yrs = [str(r["year"]) for r in traj]
    nat = [r["national_cofinancing_eur_m"] for r in traj]
    reg = [r["regional_municipal_share_eur_m"] for r in traj]
    gva = [r["total_type1_regional_gva_eur_m"] for r in traj]

    x = np.arange(len(yrs))
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    ax.bar(x, nat, width=0.52, color=NAVY, label="National Co-Financing Grant (55%)")
    ax.bar(x, reg, width=0.52, bottom=nat, color=TEAL, label="Regional & Municipal Share (45%)")
    ax.plot(x, gva, color=OCHRE, marker="o", linewidth=2.4, markersize=7, label="Annual Type-I Regional GVA")
    for xi, n, r, g in zip(x, nat, reg, gva):
        ax.text(xi, n + r + 8, f"{n + r:.0f}M", ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
        ax.text(xi, g - 24, f"{g:.0f}M", ha="center", fontsize=8, fontweight="bold", color=OCHRE)
    ax.set_xticks(x)
    ax.set_xticklabels(yrs, fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 410)
    ax.set_ylabel("EUR Millions (2025 Constant Prices)", fontsize=9.2, fontweight="bold", color=NAVY)
    ax.set_title("Plan P2-Standard Annual Capital Phasing and Regional GVA Profile (2027-2032)", fontsize=10.2, fontweight="bold", color=NAVY, pad=8)
    ax.legend(loc="upper right", fontsize=8.3, frameon=True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    return _make_chart_bytes(fig)


def _write_briefing_pptx(golden_dir, figs):
    path = os.path.join(golden_dir, "deltalijn_board_briefing.pptx")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    c_navy = RGBColor(0x16, 0x32, 0x4F)
    c_teal = RGBColor(0x1F, 0x6E, 0x8C)
    c_ochre = RGBColor(0xC8, 0x7D, 0x20)
    c_slate = RGBColor(0x44, 0x54, 0x6A)
    c_text = RGBColor(0x1E, 0x29, 0x3B)
    c_card = RGBColor(0xF1, 0xF5, 0xF9)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)

    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    rb = figs["rpc_bounds_pct"]

    def add_header_footer(slide, title, subtitle, slide_no, source):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
        bar.fill.solid()
        bar.fill.fore_color.rgb = c_navy
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(12.1), Inches(0.95))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Calibri"
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = c_navy
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = c_slate

        ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.08), Inches(11.2), Inches(0.3))
        pf = ft.text_frame.paragraphs[0]
        pf.text = f"Source: {source}  |  {ORG_NAME} (As of 31 Dec 2025)"
        pf.font.name = "Calibri"
        pf.font.size = Pt(8.5)
        pf.font.color.rgb = c_slate

        sn = slide.shapes.add_textbox(Inches(12.1), Inches(7.08), Inches(0.7), Inches(0.3))
        ps = sn.text_frame.paragraphs[0]
        ps.alignment = PP_ALIGN.RIGHT
        ps.text = f"{slide_no} / 6"
        ps.font.name = "Calibri"
        ps.font.size = Pt(8.5)
        ps.font.bold = True
        ps.font.color.rgb = c_navy

    def add_kpi_card(slide, left, top, width, height, kicker, big_val, sub_txt, accent):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        box.fill.solid()
        box.fill.fore_color.rgb = c_card
        box.line.color.rgb = accent
        box.line.width = Pt(1.5)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.18)
        tf.margin_top = Inches(0.14)
        p0 = tf.paragraphs[0]
        p0.text = kicker
        p0.font.name = "Calibri"
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = c_slate
        p1 = tf.add_paragraph()
        p1.text = big_val
        p1.font.name = "Calibri"
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = accent
        p2 = tf.add_paragraph()
        p2.text = sub_txt
        p2.font.name = "Calibri"
        p2.font.size = Pt(10)
        p2.font.color.rgb = c_text

    # Slide 1: Recommendation & Executive Overview
    sl1 = prs.slides.add_slide(blank)
    add_header_footer(
        sl1,
        "Authorize Plan P2-Standard for the 2027-2032 Deltalijn Corridor",
        "Board Capital Authorization Briefing  |  Provincial Spatial Council of Zuid-Holland Budget Review",
        1, "RSMSA Deltalijn Spatial Appraisal Model (2025 Constant EUR)",
    )
    rec_box = sl1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.38), Inches(12.1), Inches(1.15))
    rec_box.fill.solid()
    rec_box.fill.fore_color.rgb = c_navy
    rec_box.line.fill.background()
    rtf = rec_box.text_frame
    rtf.word_wrap = True
    rtf.margin_left = Inches(0.24)
    rtf.margin_top = Inches(0.16)
    rp = rtf.paragraphs[0]
    rp.text = (
        "Authorize Plan P2-Standard (Core Rail plus Outer Express BRT Feeder, Standard Commercial-Anchor TOD "
        "Land-Value Capture, and 6-Year Standard National Co-Financing over 2027-2032), rejecting Full Dual-Branch "
        "Heavy Rail, Deficit-Grant Required TOD, and an Accelerated 4-Year Growth Bond."
    )
    rp.font.name = "Calibri"
    rp.font.size = Pt(14)
    rp.font.bold = True
    rp.font.color.rgb = c_white

    add_kpi_card(
        sl1, 0.6, 2.85, 3.85, 2.2,
        "OUTER POLDER COMMUTING (BAND 1: 35k-58k)",
        f"+{figs['F1a_outer_gain_k']:.2f}k / day",
        f"Suburban Ring relief: {figs['F1b_suburban_relief_k']:.2f}k commuters/day\nSelects Core Rail + Outer Express BRT Feeder",
        c_teal,
    )
    add_kpi_card(
        sl1, 4.72, 2.85, 3.85, 2.2,
        "DEDICATED OFFICE TOD UPLIFT (BAND 1: 190%-260%)",
        f"+{figs['F2a_office_uplift_pct']:.1f}%",
        f"Residential station-hub value: EUR {figs['F2b_res_tod_hub_eur']:,.0f}/m^2\nSelects Standard Commercial-Anchor TOD LVC",
        c_navy,
    )
    add_kpi_card(
        sl1, 8.85, 2.85, 3.85, 2.2,
        "REGIONAL TYPE-I GVA MULTIPLIER (BAND 1: 1.26-1.59)",
        f"{figs['F3a_regional_gva_mult']:.3f}x",
        f"Programme local supply retention: {figs['F3b_prog_retention_pct']:.2f}%\nSelects 6-Year Standard Co-Financing (2027-2032)",
        c_ochre,
    )

    foot_box = sl1.shapes.add_textbox(Inches(0.6), Inches(5.35), Inches(12.1), Inches(1.4))
    ftf = foot_box.text_frame
    ftf.word_wrap = True
    for line in [
        f"Programme Envelope: EUR {figs['combine_totals']['total_capex_eur_m']:,.1f}M direct capital expenditure (55% National Grant EUR {figs['combine_totals']['total_national_cofinancing_eur_m']:,.1f}M, 45% Regional/Municipal EUR {figs['combine_totals']['total_regional_share_eur_m']:,.1f}M).",
        f"Economic Impact: EUR {figs['combine_totals']['total_type1_regional_gva_eur_m']:,.1f}M cumulative Type-I regional GVA across 2027-2032, plus EUR {figs['combine_totals']['indicative_office_lvc_eur_m']:,.1f}M indicative commercial-office TOD LVC.",
        "Governance Basis: Every benchmark rests on its own independent spatial dataset and clears its statutory threshold margin across alternative econometric specifications.",
    ]:
        p = ftf.add_paragraph() if ftf.paragraphs[0].text else ftf.paragraphs[0]
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(11.5)
        p.font.color.rgb = c_text
        p.space_after = Pt(5)

    # Slide 2: Commuting Forecast
    sl2 = prs.slides.add_slide(blank)
    add_header_footer(
        sl2,
        f"Outer Polder capture reaches {figs['F1a_outer_gain_k']:.2f}k/day, favoring Express BRT over heavy rail",
        "Accounting for heterogeneous worker travel aversion prevents a +41% to +94% IIA overbuild error",
        2, f"deltalijn_mobility_network.sqlite (48 hubs x 30 wards, {figs['assembly_counts']['total_daily_commuters_2025']:,} weekday commuters)",
    )
    sl2.shapes.add_picture(_chart_step1(figs), Inches(0.55), Inches(1.42), width=Inches(8.1))
    tb2 = sl2.shapes.add_textbox(Inches(8.85), Inches(1.55), Inches(3.9), Inches(5.1))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    for idx_t, (hd, bd) in enumerate([
        ("Clustered Station Substitution", f"Opening six nearby Outer Polder wards intensifies competition among short-commute households; cubic-spline PPML inflates gain to {s1['routes']['rigorous']['gain_k']:.2f}k/day and power-law pivots inflate it to {s1['routes']['pow_pivot']['gain_k']:.2f}k/day."),
        ("Suburban Ring Relief Calibration", f"Random-coefficient choice modeling places Core-to-Suburban Ring daily commuting relief at {figs['F1b_suburban_relief_k']:.2f}k/day (band {figs['F1b_band'][0]:.2f}k to {figs['F1b_band'][1]:.2f}k), versus {s1['routes']['rigorous']['sub_k']:.2f}k to {s1['routes']['pow_pivot']['sub_k']:.2f}k under IIA models and pivots."),
        ("Capital Discipline", f"Holding capture at {figs['F1a_outer_gain_k']:.2f}k/day (band {figs['F1a_band'][0]:.2f}k to {figs['F1a_band'][1]:.2f}k) keeps the corridor firmly inside Band 1 (35k to 58k), avoiding EUR 470M in excess heavy-rail capital."),
    ]):
        ph = tf2.add_paragraph() if idx_t > 0 else tf2.paragraphs[0]
        ph.text = hd
        ph.font.name = "Calibri"; ph.font.size = Pt(12); ph.font.bold = True; ph.font.color.rgb = c_navy
        pb = tf2.add_paragraph()
        pb.text = bd
        pb.font.name = "Calibri"; pb.font.size = Pt(10.5); pb.font.color.rgb = c_text; pb.space_after = Pt(12)

    # Slide 3: Station-Precinct Land Value
    sl3 = prs.slides.add_slide(blank)
    add_header_footer(
        sl3,
        f"Dedicated Office TOD uplift hits {figs['F2a_office_uplift_pct']:.1f}% while Residential hub value settles at EUR {figs['F2b_res_tod_hub_eur']:,.0f}/m^2",
        "Recovering private valuations from open ascending municipal auctions unlocks Standard TOD LVC",
        3, "zuid_holland_mixed_use_parcel_sales.csv (20,000 openbare veiling bij opbod sales standardized to EUR/m^2)",
    )
    sl3.shapes.add_picture(_chart_step2(figs), Inches(0.5), Inches(1.5), width=Inches(8.6))
    tb3 = sl3.shapes.add_textbox(Inches(9.25), Inches(1.55), Inches(3.55), Inches(5.1))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    for idx_t, (hd, bd) in enumerate([
        ("Open Ascending Auction Clearing", "Municipal land parcels sell via openbare veiling bij opbod, closing to the highest-bidding sector at the final competing bidder's withdrawal price rather than the winner's private valuation."),
        ("Office LVC Viability", f"Treating runner-up closing prices as winner values collapses Office uplift to {s2['routes']['hurried']['up_pct']:.1f}% (Binary Heckman ML), {s2['routes']['direct']['up_pct']:.1f}% (OLS), or {s2['routes']['rigorous']['up_pct']:.1f}% (First-Price MLE); ascending-auction MLE recovers {figs['F2a_office_uplift_pct']:.1f}% (band {figs['F2a_band'][0]:.1f}% to {figs['F2a_band'][1]:.1f}%)."),
        ("Realistic Residential Base", f"Dedicated Residential station-hub land value sits at EUR {figs['F2b_res_tod_hub_eur']:,.0f}/m^2 (band EUR {figs['F2b_band'][0]:,.0f} to EUR {figs['F2b_band'][1]:,.0f}/m^2), versus EUR {s2['routes']['rigorous']['res_eur']:,.0f}/m^2 under first-price MLE and EUR {s2['routes']['hurried']['res_eur']:,.0f}/m^2 under Binary Heckman ML."),
    ]):
        ph = tf3.add_paragraph() if idx_t > 0 else tf3.paragraphs[0]
        ph.text = hd
        ph.font.name = "Calibri"; ph.font.size = Pt(12); ph.font.bold = True; ph.font.color.rgb = c_navy
        pb = tf3.add_paragraph()
        pb.text = bd
        pb.font.name = "Calibri"; pb.font.size = Pt(10.5); pb.font.color.rgb = c_text; pb.space_after = Pt(12)

    # Slide 4: Regional Input-Output Multiplier
    sl4 = prs.slides.add_slide(blank)
    add_header_footer(
        sl4,
        f"Cross-hauling trims the Deltalijn Type-I GVA multiplier to {figs['F3a_regional_gva_mult']:.3f} ({figs['F3b_prog_retention_pct']:.2f}% retention)",
        f"Tradable rail and machinery supply chains retain {rb['tradable_min_pct']:.0f}%-{rb['tradable_max_pct']:.0f}% locally despite high LQs",
        4, "cbs_national_io_and_accounts.xlsx + regional_subzone_sector_output_panel.csv (19,200 definitive rows, 2013Q2-2025Q3)",
    )
    sl4.shapes.add_picture(_chart_step3(figs), Inches(0.5), Inches(1.45), width=Inches(8.2))
    tb4 = sl4.shapes.add_textbox(Inches(8.9), Inches(1.55), Inches(3.85), Inches(5.1))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    for idx_t, (hd, bd) in enumerate([
        ("Asymmetric Trade Leakage", f"Provincial location quotients in Zuid-Holland exceed 1.0 in heavy civil, logistics, and grid utilities, yet open-economy cross-hauling leaves tradable retention at {rb['tradable_min_pct']:.1f}%-{rb['tradable_max_pct']:.1f}% versus {rb['local_min_pct']:.1f}%-{rb['local_max_pct']:.1f}% in local services."),
        ("Capital Mix Concentration", f"Because 92% of Deltalijn direct capex concentrates in the four tradable capital sectors, programme-weighted local retention is {figs['F3b_prog_retention_pct']:.2f}% (band {figs['F3b_band'][0]:.2f}% to {figs['F3b_band'][1]:.2f}%)."),
        ("Co-Financing Discipline", f"The {figs['F3a_regional_gva_mult']:.3f} Type-I GVA multiplier (band {figs['F3a_band'][0]:.3f} to {figs['F3a_band'][1]:.3f}) sits cleanly in Band 1 (1.26 to 1.59), ruling out an over-leveraged 4-Year Growth Bond driven by LOO-Mean OLS ({s3['routes']['hurried']['gva_mult']:.3f}), RowNorm OLS ({s3['routes']['rigorous']['gva_mult']:.3f}), or FLQ ({s3['routes']['cutoff']['gva_mult']:.3f})."),
    ]):
        ph = tf4.add_paragraph() if idx_t > 0 else tf4.paragraphs[0]
        ph.text = hd
        ph.font.name = "Calibri"; ph.font.size = Pt(12); ph.font.bold = True; ph.font.color.rgb = c_navy
        pb = tf4.add_paragraph()
        pb.text = bd
        pb.font.name = "Calibri"; pb.font.size = Pt(10.5); pb.font.color.rgb = c_text; pb.space_after = Pt(12)

    # Slide 5: 2027-2032 Capital Trajectory
    sl5 = prs.slides.add_slide(blank)
    add_header_footer(
        sl5,
        "Plan P2-Standard phases EUR 1,450M across 2027-2032 under 55% national co-financing",
        "Peak construction aligns with 2029-2030 Outer Express BRT commissioning and TOD parcel delivery",
        5, "deltalijn_engineering_cost_schedule.json & deltalijn_phasing_forecast.csv",
    )
    sl5.shapes.add_picture(_chart_trajectory(figs), Inches(0.55), Inches(1.48), width=Inches(8.15))
    tb5 = sl5.shapes.add_textbox(Inches(8.9), Inches(1.55), Inches(3.85), Inches(5.1))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    ct = figs["combine_totals"]
    for idx_t, (hd, bd) in enumerate([
        ("Balanced Disbursement Curve", "Annual direct capital rises from EUR 130.5M in 2027 to a peak of EUR 348.0M in 2030 as Outer Express BRT enters full operation, tapering to EUR 145.0M in 2032."),
        ("Cumulative Regional Value Added", f"EUR {ct['total_direct_gva_eur_m']:,.1f}M of direct programme GVA generates EUR {ct['total_type1_regional_gva_eur_m']:,.1f}M in total Type-I regional GVA over the six-year buildout."),
        ("Municipal LVC Cushion", f"Standard Commercial-Anchor TOD zoning across 48.5 ha provides an indicative EUR {ct['indicative_office_lvc_eur_m']:,.1f}M LVC offset against the EUR {ct['total_regional_share_eur_m']:,.1f}M regional-municipal capital share."),
    ]):
        ph = tf5.add_paragraph() if idx_t > 0 else tf5.paragraphs[0]
        ph.text = hd
        ph.font.name = "Calibri"; ph.font.size = Pt(12); ph.font.bold = True; ph.font.color.rgb = c_navy
        pb = tf5.add_paragraph()
        pb.text = bd
        pb.font.name = "Calibri"; pb.font.size = Pt(10.5); pb.font.color.rgb = c_text; pb.space_after = Pt(12)

    # Slide 6: Spatial Tradeoffs & Authorization Summary Table
    sl6 = prs.slides.add_slide(blank)
    add_header_footer(
        sl6,
        "Spatial tradeoffs confirm Plan P2-Standard as the sole well-calibrated authorization",
        "Summary of statutory margins and risks avoided relative to naive planning benchmarks",
        6, "RSMSA-DL-2026-01 Charter Matrix & Deltalijn Spatial Appraisal Workbook",
    )
    rows_t = [
        ["Plan Dimension", "Committed Figure (Band)", "Charter Band", "Authorized Plan P2-Standard", "Risk Avoided vs Textbook Shortcuts"],
        ["Outer Corridor Mode", f"{figs['F1a_outer_gain_k']:.2f}k/day\n({figs['F1a_band'][0]:.2f}k-{figs['F1a_band'][1]:.2f}k)", "Band 1\n(35k-58k)", "Core Rail + Outer\nExpress BRT Feeder", f"Avoids EUR 470M Heavy Rail overbuild from IIA bias ({s1['routes']['rigorous']['gain_k']:.1f}k-{s1['routes']['pow_pivot']['gain_k']:.1f}k)"],
        ["Station TOD Zoning", f"{figs['F2a_office_uplift_pct']:.1f}% uplift\n({figs['F2a_band'][0]:.1f}%-{figs['F2a_band'][1]:.1f}%)", "Band 1\n(190%-260%)", "Standard Commercial-\nAnchor TOD LVC", f"Avoids deficit grants from OLS/Heckman/First-Price collapse ({s2['routes']['hurried']['up_pct']:.1f}%-{s2['routes']['rigorous']['up_pct']:.1f}%)"],
        ["National Co-Financing", f"{figs['F3a_regional_gva_mult']:.3f}x GVA\n({figs['F3a_band'][0]:.3f}-{figs['F3a_band'][1]:.3f})", "Band 1\n(1.26-1.59)", "6-Year Standard\nCo-Financing (2027-32)", f"Avoids over-leveraged 4-Yr Bond from OLS/FLQ inflation ({s3['routes']['rigorous']['gva_mult']:.2f}-{s3['routes']['cutoff']['gva_mult']:.2f}x)"],
        ["Supporting KPIs", f"{figs['F1b_suburban_relief_k']:.2f}k sub relief |\nEUR {figs['F2b_res_tod_hub_eur']:,.0f}/m^2 | {figs['F3b_prog_retention_pct']:.2f}%", "Verified\nacross models", f"EUR {ct['total_capex_eur_m']:,.0f}M Capex /\nEUR {ct['total_type1_regional_gva_eur_m']:,.1f}M Type-I GVA", "Aligns Suburban Ring relief, residential hub pricing, and local supply capacity"],
    ]
    tbl_shape = sl6.shapes.add_table(len(rows_t), 5, Inches(0.55), Inches(1.52), Inches(12.2), Inches(4.95))
    tbl = tbl_shape.table
    col_ws = [Inches(1.85), Inches(2.25), Inches(1.45), Inches(2.6), Inches(4.05)]
    for ci, w_in in enumerate(col_ws):
        tbl.columns[ci].width = w_in
    for ri, rdata in enumerate(rows_t):
        for ci, txt in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.text = txt
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = c_navy
            elif ri % 2 == 1:
                cell.fill.fore_color.rgb = c_card
            else:
                cell.fill.fore_color.rgb = c_white
            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = Pt(10.5 if ri == 0 else 10)
                p.font.bold = (ri == 0 or ci == 0)
                p.font.color.rgb = c_white if ri == 0 else c_text

    prs.save(path)
    postprocess.normalize_pptx(
        path,
        creator=PERSONAS["director"],
        last_by=PERSONAS["director"],
        created="2026-01-07T09:30:00Z",
        modified="2026-01-14T11:18:00Z",
        title="Deltalijn 2027-2032 Corridor Phasing and Station-Precinct Zoning Board Briefing",
        company=ORG_NAME,
    )
    return path


def build_deliverables_and_zips():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    for fn in os.listdir(GOLDEN_DIR):
        p = os.path.join(GOLDEN_DIR, fn)
        if os.path.isfile(p):
            os.remove(p)

    csv_p = _write_phasing_csv(GOLDEN_DIR, figs)
    xlsx_p, n_fml = _write_appraisal_xlsx(GOLDEN_DIR, figs)
    pptx_p = _write_briefing_pptx(GOLDEN_DIR, figs)

    utc = dt.timezone.utc
    postprocess.own_mtimes(
        GOLDEN_DIR,
        {"deltalijn_phasing_forecast.csv": dt.datetime(2026, 1, 13, 15, 4, 18, tzinfo=utc)},
    )

    target_zip = os.path.join(TASK_DIR, "target.zip")
    golden_zip = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(TARGET_DIR, target_zip, prefix="", zone="Europe/Amsterdam")
    postprocess.zip_folder(GOLDEN_DIR, golden_zip, prefix="", zone="Europe/Amsterdam")

    return {
        "csv": csv_p, "xlsx": xlsx_p, "pptx": pptx_p,
        "calc_formulas": n_fml, "target_zip": target_zip, "golden_zip": golden_zip,
    }


if __name__ == "__main__":
    res = build_deliverables_and_zips()
    print(f"DELIVER OK: 3 golden files ({res['calc_formulas']} Calc-verified formulas), target.zip & golden.zip cut.")
