#!/usr/bin/env python3
"""Golden deliverable generator for task22 Architecture 13 (Jysk-Fynsk Elnet A/S).

Emits all three deliverables requested in prompt.txt under golden/ and zips them into golden.zip:
  1. jfen_2028_proposal_verdicts.csv
  2. jfen_2028_reliability_restructuring_model.xlsx (6 domain-native tabs, live formulas, native chart)
  3. jfen_2028_board_reliability_briefing.pptx      (5-slide 16:9 board deck with custom-styled charts)
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import analysis  # noqa: E402
import core  # noqa: E402
import postprocess  # noqa: E402
import world as world_mod  # noqa: E402

# Corporate Nordic slate/navy/teal palette (non-default styling)
NAVY = "162D4C"
SLATE = "3A506B"
LIGHT_BG = "F4F6F9"
ACCENT_TEAL = "1B7F79"
APPROVE_BG = "DFF2E8"
HOLD_BG = "FDF3DC"
REJECT_BG = "FBE3E3"
BORDER_CLR = "CBD5E1"

F_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
F_CALL = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=10, color="1E293B")
F_BOLD = Font(name="Calibri", size=10, bold=True, color="0F172A")
F_NOTE = Font(name="Calibri", size=9, italic=True, color="475569")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_SLATE = PatternFill("solid", fgColor=SLATE)
FILL_ZEBRA = PatternFill("solid", fgColor=LIGHT_BG)
FILL_APP = PatternFill("solid", fgColor=APPROVE_BG)
FILL_HOLD = PatternFill("solid", fgColor=HOLD_BG)
FILL_REJ = PatternFill("solid", fgColor=REJECT_BG)
THIN = Side(style="thin", color=BORDER_CLR)
BDR = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _call_sentence(figs):
    pr = figs["proposals"]
    return (
        f"Approve P4_Integrated_Package (+{pr['P4_Integrated_Package']['net_value_dkk_m']:.2f} DKK M/yr), "
        f"hold P2_Corridor_Maintenance (+{pr['P2_Corridor_Maintenance']['net_value_dkk_m']:.2f} DKK M/yr) "
        f"and P3_GenSet_Renewal (+{pr['P3_GenSet_Renewal']['net_value_dkk_m']:.2f} DKK M/yr) for scope "
        f"refinement, and reject P1_BusTie_Consolidation ({pr['P1_BusTie_Consolidation']['net_value_dkk_m']:.2f} DKK M/yr)."
    )


def _compute_substation_2028_breakdown(target_dir):
    """Per-substation 2028 coupled-bus incremental MWh from the smooth cubic fit."""
    d1, _, _, _, _, _, _, sub_info = analysis.load_pack_arrays(target_dir)
    sub_id, own_u, lj, tie = d1["sub_id"], d1["own_u"], d1["l_joint"], d1["bus_tie"]
    temp, wind, doy, y = d1["temp"], d1["wind"], d1["doy"], d1["outage_mwh"]
    p28 = d1["plan_2028"]
    X_base = core._s1_base_design(sub_id, own_u, wind, doy)

    def b_cubic(L, T):
        lc = L - 0.70
        return np.column_stack([np.ones_like(L), lc, lc ** 2, lc ** 3, (lc ** 2) * (T - 10.0)])

    B_hist = b_cubic(lj, temp) * tie[:, None]
    X = np.hstack([X_base, B_hist])
    b = core._ols(X, y)
    b_c = b[-B_hist.shape[1]:]
    inc_plan = np.maximum(0.0, b_cubic(p28["l_joint"], p28["temp"]) @ b_c)

    sub_list = list(sub_info.values())
    rows = []
    for idx, s in enumerate(sub_list):
        m_p = p28["sub_id"] == idx
        m_h_tie = (sub_id == idx) & (tie == 1)
        rows.append({
            "substation_id": s["id"],
            "substation_name": s["name"],
            "zone_class": s["zone_class"],
            "targeted": "YES" if s["targeted"] else "NO",
            "rating_mw": s["rating_mw"],
            "hist_closed_fdr_days": int(np.sum(m_h_tie)),
            "plan_mean_lj": round(float(np.mean(p28["l_joint"][m_p])), 4),
            "plan_p90_lj": round(float(np.quantile(p28["l_joint"][m_p], 0.90)), 4),
            "inc_mwh_2028": float(np.sum(inc_plan[m_p])),
        })
    return rows


def _write_verdicts_csv(out_path, figs):
    props = figs["proposals"]
    call_str = _call_sentence(figs)
    names = {
        "P1_BusTie_Consolidation": "Full 12-Substation Bus-Tie Consolidation",
        "P2_Corridor_Maintenance": "Overhead Corridor Maintenance Expansion (+19,200 hrs/yr)",
        "P3_GenSet_Renewal": "28-Trailer Mobile GenSet Lease Renewal",
        "P4_Integrated_Package": "Integrated Targeted Ties, Maintenance, and 18-Trailer Fleet",
    }
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "proposal_id", "proposal_name", "verdict",
            "net_annual_value_dkk_m", "margin_vs_nearest_hurdle_dkk_m",
            "net_outage_energy_impact_mwh", "voll_impact_dkk_m",
            "net_cash_flow_dkk_m", "board_recommendation",
        ])
        for pid in ("P1_BusTie_Consolidation", "P2_Corridor_Maintenance",
                    "P3_GenSet_Renewal", "P4_Integrated_Package"):
            p = props[pid]
            wr.writerow([
                pid, names[pid], p["verdict"],
                f"{p['net_value_dkk_m']:.2f}",
                f"{p['margin_dkk_m']:.2f}",
                f"{p['outage_mwh']:.1f}",
                f"{p['voll_impact_dkk_m']:.2f}",
                f"{p['net_cash_flow_dkk_m']:.2f}",
                call_str,
            ])


def _style_range(ws, min_r, max_r, min_c, max_c, font=F_BODY, fill=None, align=None, num_fmt=None):
    for r in range(min_r, max_r + 1):
        for c in range(min_c, max_c + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = font
            cell.border = BDR
            if fill is not None:
                cell.fill = fill
            if align is not None:
                cell.alignment = align
            if num_fmt is not None:
                cell.number_format = num_fmt


def _write_model_xlsx(out_path, figs, sub_rows):
    wb = openpyxl.Workbook()
    meta = figs["meta"]
    graded = figs["graded"]
    bands = figs["bands"]
    diag = figs["diagnostics"]
    sd = figs["step_details"]
    cnt = figs["counts"]
    sc = figs["shortcuts"]
    call_str = _call_sentence(figs)

    # Create all 6 domain-native tabs in presentation order
    ws_call = wb.active
    ws_call.title = "Board Verdict"
    ws_econ = wb.create_sheet("2028 Proposal Economics")
    ws_bt = wb.create_sheet("Bus-Tie Overload Model")
    ws_iv = wb.create_sheet("Corridor Maintenance IV")
    ws_gs = wb.create_sheet("Mobile GenSet Add-Back")
    ws_notes = wb.create_sheet("Archive Conformance Notes")

    # =========================================================================
    # TAB 3: Bus-Tie Overload Model (per-substation breakdown with live SUMs)
    # =========================================================================
    ws_bt.merge_cells("A1:I1")
    ws_bt["A1"] = "Jysk-Fynsk Elnet A/S  |  2028 Coupled-Bus Single-Transformer Thermal Overload Exposure"
    ws_bt["A1"].font = F_TITLE
    ws_bt["A1"].fill = FILL_NAVY
    ws_bt.row_dimensions[1].height = 28

    ws_bt["A3"] = "Conformed Telemetry & Switching Basis (2021-2025)"
    ws_bt["A3"].font = F_SEC
    bt_hdrs = [
        "Substation ID", "Substation Name", "Zone Class", "Targeted Rural (P4)",
        "Single-Bank Rating (MW)", "Hist. Closed Feeder-Days",
        "2028 Mean L_joint", "2028 P90 L_joint", "2028 Incremental Coupled ENS (MWh/yr)",
    ]
    for ci, h in enumerate(bt_hdrs, start=1):
        c = ws_bt.cell(row=4, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BDR
    ws_bt.row_dimensions[4].height = 26

    for idx, sr in enumerate(sub_rows, start=5):
        ws_bt.cell(row=idx, column=1, value=sr["substation_id"])
        ws_bt.cell(row=idx, column=2, value=sr["substation_name"])
        ws_bt.cell(row=idx, column=3, value=sr["zone_class"])
        ws_bt.cell(row=idx, column=4, value=sr["targeted"])
        ws_bt.cell(row=idx, column=5, value=sr["rating_mw"])
        ws_bt.cell(row=idx, column=6, value=sr["hist_closed_fdr_days"])
        ws_bt.cell(row=idx, column=7, value=sr["plan_mean_lj"])
        ws_bt.cell(row=idx, column=8, value=sr["plan_p90_lj"])
        ws_bt.cell(row=idx, column=9, value=sr["inc_mwh_2028"])
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        _style_range(ws_bt, idx, idx, 1, 9, font=F_BODY, fill=fill)
        ws_bt.cell(row=idx, column=5).number_format = "0.00"
        ws_bt.cell(row=idx, column=6).number_format = "#,##0"
        ws_bt.cell(row=idx, column=7).number_format = "0.000"
        ws_bt.cell(row=idx, column=8).number_format = "0.000"
        ws_bt.cell(row=idx, column=9).number_format = "#,##0.0"

    ws_bt.cell(row=17, column=1, value="TOTAL FULL (12 SUBSTATIONS)")
    ws_bt.cell(row=17, column=6, value="=SUM(F5:F16)")
    ws_bt.cell(row=17, column=9, value="=SUM(I5:I16)")
    _style_range(ws_bt, 17, 17, 1, 9, font=F_BOLD, fill=FILL_ZEBRA)
    ws_bt.cell(row=17, column=6).number_format = "#,##0"
    ws_bt.cell(row=17, column=9).number_format = "#,##0.0"

    ws_bt.cell(row=18, column=1, value="TARGETED RURAL (4 SUBSTATIONS, P4)")
    ws_bt.cell(row=18, column=6, value='=SUMIF(D5:D16,"YES",F5:F16)')
    ws_bt.cell(row=18, column=9, value='=SUMIF(D5:D16,"YES",I5:I16)')
    _style_range(ws_bt, 18, 18, 1, 9, font=F_BOLD, fill=FILL_APP)
    ws_bt.cell(row=18, column=6).number_format = "#,##0"
    ws_bt.cell(row=18, column=9).number_format = "#,##0.0"

    ws_bt["A20"] = "Identification & Residual Diagnostics"
    ws_bt["A20"].font = F_SEC
    bt_diag_rows = [
        ("Routine split-bus own-feeder 5-fold CV R^2 (seed 42) / in-sample R^2", f"{diag['s1_cv_r2_own']:.3f} / {diag['s1_r2_own']:.3f}", "@", "Passes routine CV because 88% of history runs split-bus"),
        ("Raw open-tie vs closed-tie mean ENS (MWh/feeder-day)", f"{diag['s1_raw_open_mean']:.4f} vs {diag['s1_raw_tie_mean']:.4f}", "@", "Shoulder-season maintenance masks peak overload in raw means"),
        ("Open-tie sibling-load physical placebo (log-space t-stat)", diag["s1_open_sib_placebo_t"], "0.00", "Confirms zero cross-feeder load coupling when bus-tie is open"),
        ("High-load coupled residual bias (L_joint >= 1.00): Cubic vs Own-Feeder", f"{diag['s1_hi_bias_golden']:.4f} vs {diag['s1_hi_bias_rigorous']:.4f}", "@", "Own-feeder CV fails on unplanned peak coupled closures"),
        ("Full 12-substation defensible band (MWh/yr)", f"{bands['S1_Full_Coupled_MWh'][0]:.1f} to {bands['S1_Full_Coupled_MWh'][1]:.1f}", "@", "Span across 14 nonlinear coupled-bus specifications"),
        ("Targeted 4-substation defensible band (MWh/yr)", f"{bands['S1_Targeted_Coupled_MWh'][0]:.1f} to {bands['S1_Targeted_Coupled_MWh'][1]:.1f}", "@", "Span across 14 nonlinear coupled-bus specifications"),
    ]
    for r_off, (lbl, val, nfmt, note) in enumerate(bt_diag_rows, start=21):
        ws_bt.cell(row=r_off, column=1, value=lbl)
        ws_bt.merge_cells(start_row=r_off, start_column=1, end_row=r_off, end_column=4)
        ws_bt.cell(row=r_off, column=5, value=val)
        ws_bt.merge_cells(start_row=r_off, start_column=6, end_row=r_off, end_column=9)
        ws_bt.cell(row=r_off, column=6, value=note)
        _style_range(ws_bt, r_off, r_off, 1, 9, font=F_BODY)
        ws_bt.cell(row=r_off, column=5).number_format = nfmt

    for ci, w in enumerate([22, 18, 19, 18, 22, 20, 17, 17, 26], start=1):
        ws_bt.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    ws_bt.freeze_panes = "A5"

    # =========================================================================
    # TAB 4: Corridor Maintenance IV (live lag-sum formulas)
    # =========================================================================
    ws_iv.merge_cells("A1:I1")
    ws_iv["A1"] = "Jysk-Fynsk Elnet A/S  |  2028 Preventive Overhead Corridor Maintenance (3-Quarter Permit 2SLS)"
    ws_iv["A1"].font = F_TITLE
    ws_iv["A1"].fill = FILL_NAVY
    ws_iv.row_dimensions[1].height = 28

    iv_hdrs = [
        "Corridor Zone", "Active Feeders", "Lag-0 IV Slope", "Lag-1 IV Slope", "Lag-2 IV Slope",
        "Cumulative 3-Qtr Slope (MWh/100h)", "2028 Planned Units (100h/yr)",
        "2028 Causal Avoided ENS (MWh/yr)", "Defensible Band (MWh/yr)",
    ]
    for ci, h in enumerate(iv_hdrs, start=1):
        c = ws_iv.cell(row=4, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BDR
    ws_iv.row_dimensions[4].height = 26

    c_lags = sd["s2_coast_iv_lags"]
    i_lags = sd["s2_inland_iv_lags"]
    ws_iv.cell(row=5, column=1, value="Coastal-Exposure Overhead")
    ws_iv.cell(row=5, column=2, value=96)
    ws_iv.cell(row=5, column=3, value=c_lags[0])
    ws_iv.cell(row=5, column=4, value=c_lags[1])
    ws_iv.cell(row=5, column=5, value=c_lags[2])
    ws_iv.cell(row=5, column=6, value="=-SUM(C5:E5)")
    ws_iv.cell(row=5, column=7, value=96.0)
    ws_iv.cell(row=5, column=8, value="=F5*G5")
    ws_iv.cell(row=5, column=9, value=f"{bands['S2_Avoided_Coast_MWh'][0]:.1f} to {bands['S2_Avoided_Coast_MWh'][1]:.1f}")

    ws_iv.cell(row=6, column=1, value="Sheltered Inland Overhead")
    ws_iv.cell(row=6, column=2, value=96)
    ws_iv.cell(row=6, column=3, value=i_lags[0])
    ws_iv.cell(row=6, column=4, value=i_lags[1])
    ws_iv.cell(row=6, column=5, value=i_lags[2])
    ws_iv.cell(row=6, column=6, value="=-SUM(C6:E6)")
    ws_iv.cell(row=6, column=7, value=96.0)
    ws_iv.cell(row=6, column=8, value="=F6*G6")
    ws_iv.cell(row=6, column=9, value=f"{bands['S2_Avoided_Inland_MWh'][0]:.1f} to {bands['S2_Avoided_Inland_MWh'][1]:.1f}")

    ws_iv.cell(row=7, column=1, value="TOTAL OVERHEAD MAINTENANCE EXPANSION")
    ws_iv.cell(row=7, column=2, value="=SUM(B5:B6)")
    ws_iv.cell(row=7, column=7, value="=SUM(G5:G6)")
    ws_iv.cell(row=7, column=8, value="=SUM(H5:H6)")

    _style_range(ws_iv, 5, 6, 1, 9, font=F_BODY)
    _style_range(ws_iv, 7, 7, 1, 9, font=F_BOLD, fill=FILL_ZEBRA)
    for r in (5, 6):
        ws_iv.cell(row=r, column=2).number_format = "#,##0"
        for c in (3, 4, 5, 6):
            ws_iv.cell(row=r, column=c).number_format = "0.0000"
        ws_iv.cell(row=r, column=7).number_format = "#,##0.0"
        ws_iv.cell(row=r, column=8).number_format = "#,##0.0"
    ws_iv.cell(row=7, column=2).number_format = "#,##0"
    ws_iv.cell(row=7, column=7).number_format = "#,##0.0"
    ws_iv.cell(row=7, column=8).number_format = "#,##0.0"

    ws_iv["A9"] = "Instrument Strength, Endogeneity, and Exclusion Placebo Checks"
    ws_iv["A9"].font = F_SEC
    iv_diag_rows = [
        ("First-stage municipal permit F-statistic (Coastal / Inland)", f"{diag['s2_fs_f_coast']:.1f} / {diag['s2_fs_f_inland']:.1f}", "Strong exogenous road-occupation and shelterbelt clearance shift"),
        ("Wu-Hausman endogeneity t-statistic (Coastal / Inland)", f"{diag['s2_wh_t_coast']:.2f} / {diag['s2_wh_t_inland']:.2f}", "Reactive emergency repair crowd-out biases TWFE OLS by ~2.3x"),
        ("Underground cable reduced-form placebo t-statistic (48 feeders)", f"{diag['s2_ug_placebo_t']:.2f}", "Overhead municipal permits show zero statistically significant effect on cable"),
        ("3-lag TWFE OLS within R^2 (Coastal / Inland)", f"{diag['s2_r2_within_coast']:.3f} / {diag['s2_r2_within_inland']:.3f}", f"OLS predicts {sc['s2_rigorous_coast']:.1f} / {sc['s2_rigorous_inland']:.1f} MWh (RF error {diag['s2_rf_err_rigorous']:.4f} vs {diag['s2_rf_err_golden']:.4f})"),
        ("Same-period lag-0 2SLS shortcut (Coastal / Inland MWh/yr)", f"{sc['s2_one_fact_coast']:.1f} / {sc['s2_one_fact_inland']:.1f}", "Omitting quarters t-1 and t-2 misses ~70% of steady-state savings"),
    ]
    for r_off, (lbl, val, note) in enumerate(iv_diag_rows, start=10):
        ws_iv.cell(row=r_off, column=1, value=lbl)
        ws_iv.merge_cells(start_row=r_off, start_column=1, end_row=r_off, end_column=4)
        ws_iv.cell(row=r_off, column=5, value=val)
        ws_iv.merge_cells(start_row=r_off, start_column=6, end_row=r_off, end_column=9)
        ws_iv.cell(row=r_off, column=6, value=note)
        _style_range(ws_iv, r_off, r_off, 1, 9, font=F_BODY)

    for ci, w in enumerate([32, 14, 14, 14, 14, 22, 22, 24, 20], start=1):
        ws_iv.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    ws_iv.freeze_panes = "A5"

    # =========================================================================
    # TAB 5: Mobile GenSet Add-Back
    # =========================================================================
    ws_gs.merge_cells("A1:G1")
    ws_gs["A1"] = "Jysk-Fynsk Elnet A/S  |  2028 Gross Storm Exposure and Mobile GenSet Fleet-Capped Offset"
    ws_gs["A1"].font = F_TITLE
    ws_gs["A1"].fill = FILL_NAVY
    ws_gs.row_dimensions[1].height = 28

    gs_hdrs = [
        "Storm Exposure / Fleet Mitigation Metric", "2028 Projection (MWh/yr)",
        "Defensible Band (MWh/yr)", "Net-Only Shortcut (2023-25)",
        "Raw Same-Date TSV Shortcut", "Fleet / Policy Basis", "Notes",
    ]
    for ci, h in enumerate(gs_hdrs, start=1):
        c = ws_gs.cell(row=4, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BDR
    ws_gs.row_dimensions[4].height = 26

    ws_gs.cell(row=5, column=1, value="2028 Gross Unmitigated West-Jutland Gale Exposure")
    ws_gs.cell(row=5, column=2, value=graded["S3_Gross_Gale_MWh_raw"])
    ws_gs.cell(row=5, column=3, value=f"{bands['S3_Gross_Gale_MWh'][0]:.1f} to {bands['S3_Gross_Gale_MWh'][1]:.1f}")
    ws_gs.cell(row=5, column=4, value=sc["s3_rigorous_gale"])
    ws_gs.cell(row=5, column=5, value=sc["s3_one_fact_gale"])
    ws_gs.cell(row=5, column=6, value="Load Index 1.16")
    ws_gs.cell(row=5, column=7, value="Direct 5-yr empirical replay after T+1 EMERGENCY_ISLANDING add-back")

    ws_gs.cell(row=6, column=1, value="2028 Gross Unmitigated Kattegat Wet-Sleet Exposure")
    ws_gs.cell(row=6, column=2, value=graded["S3_Gross_Sleet_MWh_raw"])
    ws_gs.cell(row=6, column=3, value=f"{bands['S3_Gross_Sleet_MWh'][0]:.1f} to {bands['S3_Gross_Sleet_MWh'][1]:.1f}")
    ws_gs.cell(row=6, column=4, value=sc["s3_rigorous_sleet"])
    ws_gs.cell(row=6, column=5, value=sc["s3_one_fact_sleet"])
    ws_gs.cell(row=6, column=6, value="Load Index 1.16")
    ws_gs.cell(row=6, column=7, value="Direct 5-yr empirical replay after T+1 EMERGENCY_ISLANDING add-back")

    ws_gs.cell(row=7, column=1, value="Total 2028 Gross Unmitigated Storm Exposure")
    ws_gs.cell(row=7, column=2, value="=SUM(B5:B6)")
    ws_gs.cell(row=7, column=3, value="Sum of corridors")
    ws_gs.cell(row=7, column=4, value="=SUM(D5:D6)")
    ws_gs.cell(row=7, column=5, value="=SUM(E5:E6)")
    ws_gs.cell(row=7, column=6, value="Both corridors")
    ws_gs.cell(row=7, column=7, value="Denominator for P4 overlap factor")

    ws_gs.cell(row=8, column=1, value="2028 Mobile GenSet Offset: 28-Trailer Renewal (P3)")
    ws_gs.cell(row=8, column=2, value=graded["S3_Offset_28_MWh_raw"])
    ws_gs.cell(row=8, column=3, value=f"{bands['S3_Offset_28_MWh'][0]:.1f} to {bands['S3_Offset_28_MWh'][1]:.1f}")
    ws_gs.cell(row=8, column=4, value=sc["s3_rigorous_off28"])
    ws_gs.cell(row=8, column=5, value=sc["s3_one_fact_off28"])
    ws_gs.cell(row=8, column=6, value="min(0.80*G, 28*0.45*0.90)")
    ws_gs.cell(row=8, column=7, value="Closed-form 5-year daily replay (365.25/1,826 annualization)")

    ws_gs.cell(row=9, column=1, value="2028 Mobile GenSet Offset: 18-Trailer Resized Fleet (P4)")
    ws_gs.cell(row=9, column=2, value=graded["S3_Offset_18_MWh_raw"])
    ws_gs.cell(row=9, column=3, value="Derived under same add-back")
    ws_gs.cell(row=9, column=4, value=None)
    ws_gs.cell(row=9, column=5, value=None)
    ws_gs.cell(row=9, column=6, value="min(0.80*G, 18*0.45*0.90)")
    ws_gs.cell(row=9, column=7, value="Before P4 maintenance overlap haircut")

    _style_range(ws_gs, 5, 9, 1, 7, font=F_BODY)
    _style_range(ws_gs, 7, 7, 1, 7, font=F_BOLD, fill=FILL_ZEBRA)
    _style_range(ws_gs, 8, 8, 1, 7, font=F_BOLD, fill=FILL_HOLD)
    for r in range(5, 10):
        ws_gs.cell(row=r, column=2).number_format = "#,##0.0"
        ws_gs.cell(row=r, column=4).number_format = "#,##0.0"
        ws_gs.cell(row=r, column=5).number_format = "#,##0.0"

    ws_gs["A11"] = "Settlement Clock & Fleet-Expansion Invariance Verification"
    ws_gs["A11"].font = F_SEC
    gs_diags = [
        ("Gale storm severity vs GenSet discharge correlation (Same-day vs T+1 shift)", f"{diag['s3_clock_corr_same']:.3f} vs {diag['s3_clock_corr_next']:.3f}", "Proves post-demobilization T+1 settlement dating"),
        ("Weather-adjusted 2024-25 (28 trailers) / 2021-22 (10 trailers) storm level ratio", f"Gross {diag['s3_era_ratio_gross']:.3f} | Net {diag['s3_era_ratio_net']:.3f} | Raw {diag['s3_era_ratio_raw']:.3f}", "Reconstructed gross exposure is structurally invariant across fleet expansion"),
        ("Net-only reported Gale active-day R^2 (2023-2025 / 2021-2025)", f"{diag['s3_r2_net_gale_23_25']:.3f} / {diag['s3_r2_net_gale_21_25']:.3f}", "High R^2 masks embedded islanding mitigation"),
        ("Active TSV run tickets: Emergency / Load-Bank Exercise / Planned Bypass", f"{cnt['genset_tsv_emergency_tickets']:,} / {cnt['genset_tsv_exercise_tickets']:,} / {cnt['genset_tsv_bypass_tickets']:,}", "Non-emergency modes stripped before add-back"),
    ]
    for r_off, (lbl, val, note) in enumerate(gs_diags, start=12):
        ws_gs.cell(row=r_off, column=1, value=lbl)
        ws_gs.merge_cells(start_row=r_off, start_column=1, end_row=r_off, end_column=3)
        ws_gs.cell(row=r_off, column=4, value=val)
        ws_gs.merge_cells(start_row=r_off, start_column=5, end_row=r_off, end_column=7)
        ws_gs.cell(row=r_off, column=5, value=note)
        _style_range(ws_gs, r_off, r_off, 1, 7, font=F_BODY)

    for ci, w in enumerate([44, 22, 22, 22, 22, 26, 44], start=1):
        ws_gs.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    ws_gs.freeze_panes = "A5"

    # =========================================================================
    # TAB 2: 2028 Proposal Economics (100% live Excel formulas from Tabs 3-5!)
    # =========================================================================
    ws_econ.merge_cells("A1:I1")
    ws_econ["A1"] = "Jysk-Fynsk Elnet A/S  |  2028 Proposal Net Annual Economic Value & Hurdle Valuation"
    ws_econ["A1"].font = F_TITLE
    ws_econ["A1"].fill = FILL_NAVY
    ws_econ.row_dimensions[1].height = 28

    ws_econ["A3"] = "Filed Statutory Parameters (JFEN-REL-2028-04)"
    ws_econ["A3"].font = F_SEC
    params = [
        ("VoLL (DKK M / MWh)", meta["voll_dkk_m_per_mwh"], "0.000"),
        ("Reject Below Hurdle (DKK M/yr)", meta["reject_below_dkk_m"], "0.0"),
        ("Approve At/Above Hurdle (DKK M/yr)", meta["approve_at_dkk_m"], "0.0"),
        ("P4 Overlap Coefficient", meta["p4_overlap_coeff"], "0.00"),
        ("P4 Computed Overlap Fraction", "=MIN(0.40, B7*'Corridor Maintenance IV'!H7/'Mobile GenSet Add-Back'!B7)", "0.00%"),
    ]
    for r_idx, (lbl, val, nfmt) in enumerate(params, start=4):
        ws_econ.cell(row=r_idx, column=1, value=lbl)
        ws_econ.cell(row=r_idx, column=2, value=val)
        _style_range(ws_econ, r_idx, r_idx, 1, 2, font=F_BODY)
        ws_econ.cell(row=r_idx, column=2).number_format = nfmt

    econ_hdrs = [
        "Proposal ID", "Proposal Description", "Net Outage Energy Impact (MWh/yr)",
        "VoLL Economic Value (DKK M/yr)", "Capex / O&M Saving (DKK M/yr)",
        "Opex / Lease Cost (DKK M/yr)", "Net Annual Value (DKK M/yr)",
        "Margin vs Nearest Hurdle (DKK M)", "2028 Board Verdict",
    ]
    for ci, h in enumerate(econ_hdrs, start=1):
        c = ws_econ.cell(row=11, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BDR
    ws_econ.row_dimensions[11].height = 28

    prop_formulas = [
        (
            "P1_BusTie_Consolidation", "Full 12-Substation Bus-Tie Consolidation",
            "=-'Bus-Tie Overload Model'!I17",
            meta["p1_capex_saving"], 0.0,
        ),
        (
            "P2_Corridor_Maintenance", "Overhead Corridor Maintenance Expansion",
            "='Corridor Maintenance IV'!H7",
            0.0, -meta["p2_maint_opex"],
        ),
        (
            "P3_GenSet_Renewal", "28-Trailer Mobile GenSet Lease Renewal",
            "='Mobile GenSet Add-Back'!B8",
            0.0, -meta["p3_genset28_lease"],
        ),
        (
            "P4_Integrated_Package", "Integrated 4-Rural Ties + Maint + 18-Trailer Fleet",
            "='Corridor Maintenance IV'!H7 + 'Mobile GenSet Add-Back'!B9*(1-$B$8) - 'Bus-Tie Overload Model'!I18",
            meta["p4_targeted_capex_saving"], -(meta["p2_maint_opex"] + meta["p4_genset18_lease"]),
        ),
    ]
    for r_idx, (pid, desc, mwh_f, cap_s, op_c) in enumerate(prop_formulas, start=12):
        ws_econ.cell(row=r_idx, column=1, value=pid)
        ws_econ.cell(row=r_idx, column=2, value=desc)
        ws_econ.cell(row=r_idx, column=3, value=mwh_f)
        ws_econ.cell(row=r_idx, column=4, value=f"=C{r_idx}*$B$4")
        ws_econ.cell(row=r_idx, column=5, value=cap_s)
        ws_econ.cell(row=r_idx, column=6, value=op_c)
        ws_econ.cell(row=r_idx, column=7, value=f"=D{r_idx}+E{r_idx}+F{r_idx}")
        ws_econ.cell(row=r_idx, column=8, value=f"=IF(G{r_idx}<$B$5, G{r_idx}-$B$5, IF(G{r_idx}<$B$6, MIN(G{r_idx}-$B$5, $B$6-G{r_idx}), G{r_idx}-$B$6))")
        ws_econ.cell(row=r_idx, column=9, value=f'=IF(G{r_idx}<$B$5, "REJECT", IF(G{r_idx}<$B$6, "HOLD", "APPROVE"))')
        v_fill = FILL_REJ if pid == "P1_BusTie_Consolidation" else (FILL_APP if pid == "P4_Integrated_Package" else FILL_HOLD)
        _style_range(ws_econ, r_idx, r_idx, 1, 8, font=F_BODY)
        _style_range(ws_econ, r_idx, r_idx, 9, 9, font=F_BOLD, fill=v_fill, align=Alignment(horizontal="center"))
        ws_econ.cell(row=r_idx, column=3).number_format = "#,##0.0"
        for col_c in (4, 5, 6, 7, 8):
            ws_econ.cell(row=r_idx, column=col_c).number_format = "#,##0.00"

    for ci, w in enumerate([26, 42, 22, 20, 20, 20, 20, 22, 18], start=1):
        ws_econ.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    ws_econ.freeze_panes = "A12"

    # =========================================================================
    # TAB 1: Board Verdict (Active opening tab! Linked formulas + native chart)
    # =========================================================================
    ws_call.merge_cells("A1:H1")
    ws_call["A1"] = "Jysk-Fynsk Elnet A/S  |  2028 Grid Reliability Restructuring Authorization Verdicts"
    ws_call["A1"].font = F_TITLE
    ws_call["A1"].fill = FILL_NAVY
    ws_call.row_dimensions[1].height = 30

    ws_call.merge_cells("A3:H3")
    ws_call["A3"] = call_str
    ws_call["A3"].font = F_CALL
    ws_call["A3"].fill = FILL_APP
    ws_call["A3"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws_call.row_dimensions[3].height = 30

    ws_call["A5"] = "Four-Proposal Authorization Schedule (Linked to 2028 Proposal Economics)"
    ws_call["A5"].font = F_SEC

    call_hdrs = [
        "Proposal ID", "Proposal Name", "2028 Verdict",
        "Net Annual Value (DKK M/yr)", "Margin vs Hurdle (DKK M)",
        "Net Outage Impact (MWh/yr)", "VoLL Impact (DKK M/yr)", "Net Cash Flow (DKK M/yr)",
    ]
    for ci, h in enumerate(call_hdrs, start=1):
        c = ws_call.cell(row=6, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BDR
    ws_call.row_dimensions[6].height = 26

    for idx in range(4):
        r_call = 7 + idx
        r_ec = 12 + idx
        ws_call.cell(row=r_call, column=1, value=f"='2028 Proposal Economics'!A{r_ec}")
        ws_call.cell(row=r_call, column=2, value=f"='2028 Proposal Economics'!B{r_ec}")
        ws_call.cell(row=r_call, column=3, value=f"='2028 Proposal Economics'!I{r_ec}")
        ws_call.cell(row=r_call, column=4, value=f"='2028 Proposal Economics'!G{r_ec}")
        ws_call.cell(row=r_call, column=5, value=f"='2028 Proposal Economics'!H{r_ec}")
        ws_call.cell(row=r_call, column=6, value=f"='2028 Proposal Economics'!C{r_ec}")
        ws_call.cell(row=r_call, column=7, value=f"='2028 Proposal Economics'!D{r_ec}")
        ws_call.cell(row=r_call, column=8, value=f"='2028 Proposal Economics'!E{r_ec}+'2028 Proposal Economics'!F{r_ec}")
        v_fill = FILL_REJ if idx == 0 else (FILL_APP if idx == 3 else FILL_HOLD)
        _style_range(ws_call, r_call, r_call, 1, 8, font=F_BODY)
        _style_range(ws_call, r_call, r_call, 3, 3, font=F_BOLD, fill=v_fill, align=Alignment(horizontal="center"))
        ws_call.cell(row=r_call, column=4).number_format = "#,##0.00"
        ws_call.cell(row=r_call, column=5).number_format = "#,##0.00"
        ws_call.cell(row=r_call, column=6).number_format = "#,##0.0"
        ws_call.cell(row=r_call, column=7).number_format = "#,##0.00"
        ws_call.cell(row=r_call, column=8).number_format = "#,##0.00"

    ws_call["A13"] = "Key 2028 Physical Outage Exposures and Avoided Outage Energy (MWh/yr)"
    ws_call["A13"].font = F_SEC
    drv_hdrs = ["Physical Reliability Quantity", "2028 Estimate (MWh/yr)", "Defensible Band (MWh/yr)", "Linked Model Tab"]
    for ci, h in enumerate(drv_hdrs, start=1):
        c = ws_call.cell(row=14, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.border = BDR
    drv_rows = [
        ("Full 12-Substation Coupled-Bus Overload Exposure", "='Bus-Tie Overload Model'!I17", f"{bands['S1_Full_Coupled_MWh'][0]:.1f} to {bands['S1_Full_Coupled_MWh'][1]:.1f}", "Bus-Tie Overload Model"),
        ("Targeted 4 Rural Substations Coupled-Bus Overload Exposure", "='Bus-Tie Overload Model'!I18", f"{bands['S1_Targeted_Coupled_MWh'][0]:.1f} to {bands['S1_Targeted_Coupled_MWh'][1]:.1f}", "Bus-Tie Overload Model"),
        ("Coastal-Exposure Overhead Causal Maintenance Avoided ENS", "='Corridor Maintenance IV'!H5", f"{bands['S2_Avoided_Coast_MWh'][0]:.1f} to {bands['S2_Avoided_Coast_MWh'][1]:.1f}", "Corridor Maintenance IV"),
        ("Sheltered Inland Overhead Causal Maintenance Avoided ENS", "='Corridor Maintenance IV'!H6", f"{bands['S2_Avoided_Inland_MWh'][0]:.1f} to {bands['S2_Avoided_Inland_MWh'][1]:.1f}", "Corridor Maintenance IV"),
        ("Gross Unmitigated West-Jutland Gale Storm Exposure", "='Mobile GenSet Add-Back'!B5", f"{bands['S3_Gross_Gale_MWh'][0]:.1f} to {bands['S3_Gross_Gale_MWh'][1]:.1f}", "Mobile GenSet Add-Back"),
        ("Gross Unmitigated Kattegat Wet-Sleet Storm Exposure", "='Mobile GenSet Add-Back'!B6", f"{bands['S3_Gross_Sleet_MWh'][0]:.1f} to {bands['S3_Gross_Sleet_MWh'][1]:.1f}", "Mobile GenSet Add-Back"),
        ("28-Trailer Mobile GenSet Renewal Avoided Storm ENS", "='Mobile GenSet Add-Back'!B8", f"{bands['S3_Offset_28_MWh'][0]:.1f} to {bands['S3_Offset_28_MWh'][1]:.1f}", "Mobile GenSet Add-Back"),
    ]
    for r_idx, (lbl, fml, bnd, tab) in enumerate(drv_rows, start=15):
        ws_call.cell(row=r_idx, column=1, value=lbl)
        ws_call.cell(row=r_idx, column=2, value=fml)
        ws_call.cell(row=r_idx, column=3, value=bnd)
        ws_call.cell(row=r_idx, column=4, value=tab)
        _style_range(ws_call, r_idx, r_idx, 1, 4, font=F_BODY)
        ws_call.cell(row=r_idx, column=2).number_format = "#,##0.0"

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2028 Net Annual Economic Value by Proposal (DKK M/yr)"
    chart.y_axis.title = "DKK M / yr"
    chart.x_axis.title = "Proposal"
    data_ref = Reference(ws_call, min_col=4, min_row=6, max_row=10)
    cats_ref = Reference(ws_call, min_col=1, min_row=7, max_row=10)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 16.5
    chart.height = 9.5
    ws_call.add_chart(chart, "E13")

    for ci, w in enumerate([44, 38, 16, 22, 22, 22, 20, 22], start=1):
        ws_call.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    ws_call.freeze_panes = "A7"

    # =========================================================================
    # TAB 6: Archive Conformance Notes
    # =========================================================================
    ws_notes.merge_cells("A1:D1")
    ws_notes["A1"] = "Jysk-Fynsk Elnet A/S  |  Archive Conformance, Scope Exclusions, and Filing Notes"
    ws_notes["A1"].font = F_TITLE
    ws_notes["A1"].fill = FILL_NAVY
    ws_notes.row_dimensions[1].height = 28

    note_hdrs = ["Control Area", "Record Count / Metric", "Standard / Notice Reference", "Operational Conformance Note"]
    for ci, h in enumerate(note_hdrs, start=1):
        c = ws_notes.cell(row=3, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_SLATE
        c.border = BDR

    note_rows = [
        ("Evaluation Cutoff & Horizon", "2021-01-01 to 2025-12-31 (as of 2026-09-14)", "JFEN-REL-2028-04 Sec 1", "Includes 2026-01-01 year-end settlement closeout postings"),
        ("Feeder Daily Outage Telemetry", f"{cnt['feeder_daily_rows']:,} rows ({cnt['dms_classic_kwh_rows']:,} kWh / {cnt['netcontrol_v5_mwh_rows']:,} MWh)", "OT-MIG-2024-07 Item 1", "Pre-2024-04-01 DMS_CLASSIC records divided by 1,000 to convert kWh to MWh"),
        ("Substation Bus-Tie Switching Journal", f"{cnt['ndjson_raw_lines']:,} lines -> {cnt['ndjson_unique_events']:,} events ({cnt['ndjson_settled_closed_substation_days']:,} closed)", "OT-MIG-2024-07 Item 2", f"Final settled revision retained per event; {cnt['ndjson_cancelled_preliminary_orders']:,} cancelled preliminary orders excluded"),
        ("Hourly Storm Meteorology Rollup", f"{cnt['hourly_weather_rows']:,} hourly rows -> 1,826 civil days", "JFEN-REL-2028-04 Sec 3", "Grouped by local Danish civil date (Europe/Copenhagen); gale = max(0, peak gust - 14.0), sleet = 24h sum"),
        ("Quarterly Corridor Maintenance & Permits", f"{cnt['quarterly_maintenance_rows']:,} feeder-quarters; {cnt['xml_permit_quarters']:,} permit quarters", "JFEN-REL-2028-04 Sec 2", "192 overhead feeders (96 Coastal-Exposure, 96 Sheltered Inland) plus 48 underground cable feeders across 16 municipalities"),
        ("Storm Ledger & Mobile GenSet Run Log", f"{cnt['storm_ledger_rows']:,} storm rows; {cnt['genset_tsv_total_tickets']:,} run tickets", "JFEN-REL-2028-04 Sec 3", f"{cnt['genset_tsv_emergency_tickets']:,} EMERGENCY_ISLANDING tickets aligned T+1 -> T; exercise & bypass runs excluded"),
        ("Excluded Out-of-Scope Files", "400 kV Interconnectors & District Heating CHP", "JFEN-REL-2028-04 Sec 1", "Bulk cross-border transmission and non-electric municipal heat schedules excluded"),
        ("Precision & Rounding Convention", "MWh to 1 decimal; DKK M to 2 decimals", "Board Filing Standard", "All Excel formulas compute on full unrounded double precision before display rounding"),
    ]
    for r_idx, row in enumerate(note_rows, start=4):
        for c_idx, val in enumerate(row, start=1):
            ws_notes.cell(row=r_idx, column=c_idx, value=val)
        _style_range(ws_notes, r_idx, r_idx, 1, 4, font=F_BODY)
    for ci, w in enumerate([32, 38, 26, 66], start=1):
        ws_notes.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    ws_notes.freeze_panes = "A4"

    wb.active = 0
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Benthe Nissen",
        last_by="Benjamin Klausen",
        created="2026-09-15T09:20:00Z",
        modified="2026-09-15T16:45:00Z",
        excel=True,
        company=world_mod.ORG_NAME,
    )


def _write_briefing_pptx(out_path, figs):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    title_only_layout = prs.slide_layouts[5]

    props = figs["proposals"]
    graded = figs["graded"]
    bands = figs["bands"]
    diag = figs["diagnostics"]
    sc = figs["shortcuts"]
    sd = figs["step_details"]
    call_str = _call_sentence(figs)

    C_NAVY = RGBColor(0x16, 0x2D, 0x4C)
    C_SLATE = RGBColor(0x3A, 0x50, 0x6B)
    C_TEAL = RGBColor(0x1B, 0x7F, 0x79)
    C_AMBER = RGBColor(0xC2, 0x78, 0x03)
    C_RED = RGBColor(0xB4, 0x23, 0x18)
    C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
    C_MUTED = RGBColor(0x64, 0x74, 0x8B)
    C_BG = RGBColor(0xF8, 0xFA, 0xFC)
    C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

    def _style_chart(chart, series_rgbs=None, point_rgbs=None, title_text=None):
        if title_text is not None:
            chart.has_title = True
            chart.chart_title.text_frame.text = title_text
            tp = chart.chart_title.text_frame.paragraphs[0]
            tp.font.name = "Calibri"
            tp.font.size = Pt(12)
            tp.font.bold = True
            tp.font.color.rgb = C_NAVY
        cat_ax = chart.category_axis
        cat_ax.tick_label_position = XL_TICK_LABEL_POSITION.LOW
        cat_ax.tick_labels.font.name = "Calibri"
        cat_ax.tick_labels.font.size = Pt(10.5)
        cat_ax.tick_labels.font.color.rgb = C_TEXT
        val_ax = chart.value_axis
        val_ax.tick_labels.font.name = "Calibri"
        val_ax.tick_labels.font.size = Pt(10)
        val_ax.tick_labels.font.color.rgb = C_MUTED
        if chart.has_legend:
            chart.legend.font.name = "Calibri"
            chart.legend.font.size = Pt(10.5)
            chart.legend.font.color.rgb = C_TEXT
        if series_rgbs:
            for idx_s, rgb in enumerate(series_rgbs):
                if idx_s < len(chart.series):
                    s_obj = chart.series[idx_s]
                    s_obj.format.fill.solid()
                    s_obj.format.fill.fore_color.rgb = rgb
        if point_rgbs and len(chart.series) > 0:
            s0 = chart.series[0]
            for idx_p, rgb in enumerate(point_rgbs):
                pt = s0.points[idx_p]
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb = rgb

    def _new_slide(title_text, slide_num):
        slide = prs.slides.add_slide(title_only_layout)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_NAVY
        bar.line.fill.background()
        sp_tree = slide.shapes._spTree
        sp_tree.remove(bar._element)
        sp_tree.insert(2, bar._element)

        title_shape = slide.shapes.title
        title_shape.left = Inches(0.55)
        title_shape.top = Inches(0.16)
        title_shape.width = Inches(12.2)
        title_shape.height = Inches(0.75)
        tf = title_shape.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(19.5)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.32))
        ft_p = ft.text_frame.paragraphs[0]
        ft_p.text = (
            f"Jysk-Fynsk Elnet A/S  |  JFEN-REL-2028-04  |  Closed 2021-2025 Archives as of 14 September 2026"
            f"                                                          Slide {slide_num} of 5"
        )
        ft_p.font.name = "Calibri"
        ft_p.font.size = Pt(9.5)
        ft_p.font.color.rgb = C_MUTED
        return slide

    def _add_bullets(slide, left, top, width, height, items, font_size=13.0):
        box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = box.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.color.rgb = C_TEXT
            p.space_after = Pt(8)

    p1 = props["P1_BusTie_Consolidation"]
    p2 = props["P2_Corridor_Maintenance"]
    p3 = props["P3_GenSet_Renewal"]
    p4 = props["P4_Integrated_Package"]

    # -------------------------------------------------------------------------
    # SLIDE 1: Opening Recommendation, Verdicts Table, and Net Value Bar Chart
    # -------------------------------------------------------------------------
    s1 = _new_slide(
        f"Approve P4 (+{p4['net_value_dkk_m']:.2f}M DKK); Hold P2 and P3; Reject P1 ({p1['net_value_dkk_m']:.2f}M DKK)", 1
    )
    banner = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.25), Inches(12.2), Inches(0.68))
    banner.fill.solid()
    banner.fill.fore_color.rgb = C_BG
    banner.line.color.rgb = C_TEAL
    btf = banner.text_frame
    btf.word_wrap = True
    bp = btf.paragraphs[0]
    bp.text = call_str
    bp.font.name = "Calibri"
    bp.font.size = Pt(12.5)
    bp.font.bold = True
    bp.font.color.rgb = C_NAVY

    tbl_shape = s1.shapes.add_table(5, 5, Inches(0.55), Inches(2.15), Inches(6.6), Inches(4.4))
    tbl = tbl_shape.table
    for ci, cw in enumerate([Inches(1.85), Inches(1.05), Inches(1.25), Inches(1.25), Inches(1.20)]):
        tbl.columns[ci].width = cw
    hdrs = ["Proposal", "Verdict", "Net Value\n(DKK M/yr)", "Hurdle Margin\n(DKK M)", "Net MWh\nImpact"]
    for ci, h in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_SLATE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

    p_order = [
        ("P1 Bus-Tie (12 sub)", "P1_BusTie_Consolidation"),
        ("P2 Maint (+19.2k h)", "P2_Corridor_Maintenance"),
        ("P3 GenSet (28 trl)", "P3_GenSet_Renewal"),
        ("P4 Integrated Pkg", "P4_Integrated_Package"),
    ]
    for ri, (label, pid) in enumerate(p_order, start=1):
        p_info = props[pid]
        vals = [
            label,
            p_info["verdict"],
            f"{p_info['net_value_dkk_m']:+.2f}",
            f"{p_info['margin_dkk_m']:+.2f}",
            f"{p_info['outage_mwh']:+.1f}",
        ]
        for ci, v in enumerate(vals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_BG if ri % 2 == 1 else C_WHITE
            para = cell.text_frame.paragraphs[0]
            para.text = v
            para.font.name = "Calibri"
            para.font.size = Pt(11)
            para.font.bold = (ci in (0, 1))
            if ci == 1:
                para.font.color.rgb = C_TEAL if v == "APPROVE" else (C_RED if v == "REJECT" else C_AMBER)
            else:
                para.font.color.rgb = C_TEXT
            para.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER

    cd1 = CategoryChartData()
    cd1.categories = ["P1 Bus-Tie", "P2 Maint", "P3 GenSet 28", "P4 Integrated"]
    cd1.add_series(
        "Net Annual Value (DKK M/yr)",
        [p1["net_value_dkk_m"], p2["net_value_dkk_m"], p3["net_value_dkk_m"], p4["net_value_dkk_m"]],
    )
    ch1 = s1.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.35), Inches(2.15), Inches(5.4), Inches(4.4), cd1).chart
    ch1.has_legend = False
    _style_chart(
        ch1,
        point_rgbs=[C_RED, C_AMBER, C_AMBER, C_TEAL],
        title_text="2028 Net Annual Value vs Hurdles (0 / 22 DKK M)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 2: Coupled-Bus Single-Transformer Overload
    # -------------------------------------------------------------------------
    s2 = _new_slide(
        f"Full 12-Substation Bus-Tie Consolidation Adds {graded['S1_Full_Coupled_MWh']:.1f} MWh/yr Overload, Turning P1 Negative", 2
    )
    cd2 = CategoryChartData()
    cd2.categories = ["Full 12 Substations (P1)", "Targeted 4 Rural (P4)"]
    cd2.add_series("Coupled-Bus Cubic Model", [graded["S1_Full_Coupled_MWh"], graded["S1_Targeted_Coupled_MWh"]])
    cd2.add_series("Pooled Sibling Split-Bus CV", [sc["s1_rigorous_full"], sc["s1_rigorous_targ"]])
    cd2.add_series("Flat Bus-Tie Dummy", [sc["s1_one_fact_full"], sc["s1_one_fact_targ"]])
    ch2 = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.45), Inches(6.6), Inches(5.1), cd2).chart
    ch2.has_legend = True
    ch2.legend.position = XL_LEGEND_POSITION.BOTTOM
    _style_chart(
        ch2,
        series_rgbs=[C_NAVY, C_MUTED, C_AMBER],
        title_text="2028 Incremental Coupled-Bus Overload Exposure (MWh/yr)",
    )

    _add_bullets(s2, 7.45, 1.55, 5.3, 5.0, [
        f"Conformed 43,824 daily feeder rows across the April 2024 kWh-to-MWh cutover and joined {figs['counts']['ndjson_settled_closed_substation_days']:,} settled closed-tie substation-days from switching journal revisions.",
        f"Routine split-bus CV (5-fold CV R^2 = {diag['s1_cv_r2_own']:.3f}, seed 42) misses peak single-transformer thermal overload because 88% of history runs split-bus and scheduled maintenance clusters in calm shoulder months.",
        f"Unplanned peak closures span 2028 joint bus loading cleanly: full consolidation adds {graded['S1_Full_Coupled_MWh']:.1f} MWh/yr (band {bands['S1_Full_Coupled_MWh'][0]:.1f} to {bands['S1_Full_Coupled_MWh'][1]:.1f}), costing {abs(p1['voll_impact_dkk_m']):.2f}M DKK in VoLL against 52.0M DKK savings (P1 = {p1['net_value_dkk_m']:.2f}M DKK REJECT).",
        f"Restricting consolidation to 4 low-coincidence rural substations limits overload to {graded['S1_Targeted_Coupled_MWh']:.1f} MWh/yr (band {bands['S1_Targeted_Coupled_MWh'][0]:.1f} to {bands['S1_Targeted_Coupled_MWh'][1]:.1f}), preserving positive economics inside P4.",
        f"Open-tie sibling-load placebo is zero (t = {diag['s1_open_sib_placebo_t']:.2f}); high-load coupled residual bias drops from {diag['s1_hi_bias_rigorous']:.4f} to {diag['s1_hi_bias_golden']:.4f} MWh/feeder-day.",
    ])

    # -------------------------------------------------------------------------
    # SLIDE 3: Preventive Corridor Maintenance IV
    # -------------------------------------------------------------------------
    s3 = _new_slide(
        f"Causal 3-Quarter Corridor Maintenance Saves {sd['s2_total_avoided_mwh']:.1f} MWh/yr, Holding P2 at +{p2['net_value_dkk_m']:.2f}M DKK", 3
    )
    cd3 = CategoryChartData()
    cd3.categories = ["Coastal-Exposure Overhead", "Sheltered Inland Overhead"]
    cd3.add_series("3-Lag Permit 2SLS", [graded["S2_Avoided_Coast_MWh"], graded["S2_Avoided_Inland_MWh"]])
    cd3.add_series("3-Lag TWFE OLS (Crowd-Out)", [sc["s2_rigorous_coast"], sc["s2_rigorous_inland"]])
    cd3.add_series("Lag-0 2SLS (Omits Lags 1-2)", [sc["s2_one_fact_coast"], sc["s2_one_fact_inland"]])
    ch3 = s3.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.45), Inches(6.6), Inches(5.1), cd3).chart
    ch3.has_legend = True
    ch3.legend.position = XL_LEGEND_POSITION.BOTTOM
    _style_chart(
        ch3,
        series_rgbs=[C_TEAL, C_MUTED, C_AMBER],
        title_text="2028 Avoided Outage Energy per Corridor (+9,600 hrs/yr each)",
    )

    _add_bullets(s3, 7.45, 1.55, 5.3, 5.0, [
        f"Emergency fault repairs crowd out preventive maintenance hours on degraded feeders, biasing observational 3-lag TWFE OLS despite high within-R^2 ({diag['s2_r2_within_coast']:.3f} / {diag['s2_r2_within_inland']:.3f}).",
        f"Exogenous municipal road-occupation and shelterbelt permits (320 municipality-quarters) deliver strong first-stage power (F = {diag['s2_fs_f_coast']:.1f} Coastal, {diag['s2_fs_f_inland']:.1f} Inland) and pass the 48-feeder underground cable exclusion placebo (t = {diag['s2_ug_placebo_t']:.2f}).",
        f"3-quarter distributed-lag 2SLS estimates steady-state savings of {graded['S2_Avoided_Coast_MWh']:.1f} MWh/yr Coastal-Exposure ({bands['S2_Avoided_Coast_MWh'][0]:.1f} to {bands['S2_Avoided_Coast_MWh'][1]:.1f}) and {graded['S2_Avoided_Inland_MWh']:.1f} MWh/yr Sheltered Inland ({bands['S2_Avoided_Inland_MWh'][0]:.1f} to {bands['S2_Avoided_Inland_MWh'][1]:.1f}).",
        f"Wu-Hausman strongly rejects OLS (t = {diag['s2_wh_t_coast']:.2f} / {diag['s2_wh_t_inland']:.2f}); stopping at lag-0 2SLS captures only {sc['s2_one_fact_coast']:.1f} / {sc['s2_one_fact_inland']:.1f} MWh/yr.",
        f"At VoLL = 0.120M DKK/MWh minus 21.0M DKK opex, standalone P2 earns +{p2['net_value_dkk_m']:.2f}M DKK/yr (HOLD below 22.0M DKK).",
    ])

    # -------------------------------------------------------------------------
    # SLIDE 4: Storm Gross Add-Back & Mobile GenSet Fleet
    # -------------------------------------------------------------------------
    s4 = _new_slide(
        f"Gross Storm Exposure Reaches {sd['s3_total_gross_mwh']:,.1f} MWh/yr; 28-Trailer Renewal Holds at +{p3['net_value_dkk_m']:.2f}M DKK", 4
    )
    cd4 = CategoryChartData()
    cd4.categories = ["West-Jutland Gale", "Kattegat Wet-Sleet", "28-Trailer Offset"]
    cd4.add_series("T+1 Empirical Replay", [graded["S3_Gross_Gale_MWh"], graded["S3_Gross_Sleet_MWh"], graded["S3_Offset_28_MWh"]])
    cd4.add_series("Reported Net Ledger (2023-25)", [sc["s3_rigorous_gale"], sc["s3_rigorous_sleet"], sc["s3_rigorous_off28"]])
    cd4.add_series("Raw Same-Date TSV Add-Back", [sc["s3_one_fact_gale"], sc["s3_one_fact_sleet"], sc["s3_one_fact_off28"]])
    ch4 = s4.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.45), Inches(6.6), Inches(5.1), cd4).chart
    ch4.has_legend = True
    ch4.legend.position = XL_LEGEND_POSITION.BOTTOM
    _style_chart(
        ch4,
        series_rgbs=[C_NAVY, C_MUTED, C_RED],
        title_text="2028 Gross Storm Exposure and 28-Trailer Offset (MWh/yr)",
    )

    _add_bullets(s4, 7.45, 1.55, 5.3, 5.0, [
        f"Regulatory storm ENS (2021-2025) already nets out emergency islanding from the expanding Mobile GenSet fleet (10 -> 18 -> 28 trailers), causing weather-adjusted reported storm levels to drop to {diag['s3_era_ratio_net']:.3f}x.",
        f"Stripping LOAD_BANK_EXERCISE and PLANNED_BYPASS tickets, shifting EMERGENCY_ISLANDING settlements from T+1 to storm-onset day (correlation jumps {diag['s3_clock_corr_same']:.3f} to {diag['s3_clock_corr_next']:.3f}), and scaling by delivery_eff restores structural invariance ({diag['s3_era_ratio_gross']:.3f}x).",
        f"Direct 5-year empirical replay at load index 1.16 projects {graded['S3_Gross_Gale_MWh']:.1f} MWh/yr Gale ({bands['S3_Gross_Gale_MWh'][0]:.1f} to {bands['S3_Gross_Gale_MWh'][1]:.1f}) and {graded['S3_Gross_Sleet_MWh']:.1f} MWh/yr Sleet ({bands['S3_Gross_Sleet_MWh'][0]:.1f} to {bands['S3_Gross_Sleet_MWh'][1]:.1f}).",
        f"Applying daily fleet reach/availability caps yields {graded['S3_Offset_28_MWh']:.1f} MWh/yr for 28 trailers ({bands['S3_Offset_28_MWh'][0]:.1f} to {bands['S3_Offset_28_MWh'][1]:.1f}) and {graded['S3_Offset_18_MWh']:.1f} MWh/yr for 18 trailers.",
        f"Standalone 28-trailer renewal yields +{p3['net_value_dkk_m']:.2f}M DKK/yr after 70.0M DKK lease cost (HOLD); diminishing tail utilization favors resizing to 18 trailers inside P4.",
    ])

    # -------------------------------------------------------------------------
    # SLIDE 5: Integrated Package P4 Economic Bridge & Robustness
    # -------------------------------------------------------------------------
    s5 = _new_slide(
        f"P4 Integrated Package Clears Approval by +{p4['margin_dkk_m']:.2f}M DKK/yr Across All Verified Methods", 5
    )
    t5_shape = s5.shapes.add_table(8, 4, Inches(0.55), Inches(1.45), Inches(7.4), Inches(5.1))
    t5 = t5_shape.table
    for ci, cw in enumerate([Inches(3.2), Inches(1.3), Inches(1.4), Inches(1.5)]):
        t5.columns[ci].width = cw
    h5 = ["P4 Economic Bridge Component", "Physical (MWh/yr)", "Cash / VoLL (DKK M)", "Basis / Standard"]
    for ci, h in enumerate(h5):
        cell = t5.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_SLATE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

    b5_rows = [
        ("Targeted 4 Rural Bus-Tie Capex/O&M Saving", "-", "+20.00", "2028 Plan"),
        ("Targeted 4 Rural Coupled-Bus Overload", f"-{graded['S1_Targeted_Coupled_MWh']:.1f}", f"{-0.12*graded['S1_Targeted_Coupled_MWh_raw']:+.2f}", "Coupled-Bus Cubic Model"),
        ("Overhead Corridor Maintenance (+19,200 hrs)", f"+{sd['s2_total_avoided_mwh']:.1f}", f"{0.12*sd['s2_total_avoided_mwh']:+.2f}", "Municipal-Permit 3-Lag IV"),
        ("Corridor Maintenance Incremental Opex", "-", "-21.00", "2028 Plan"),
        (f"18-Trailer GenSet Offset (after {p4['overlap_pct']:.2f}% overlap)", f"+{p4['off18_after_overlap_mwh']:.1f}", f"{0.12*p4['off18_after_overlap_mwh']:+.2f}", "JFEN-REL-2028-04 Sec 4"),
        ("Resized 18-Trailer Mobile GenSet Lease", "-", "-47.00", "2028 Plan"),
        ("P4 Integrated Package Net Annual Value", f"+{p4['outage_mwh']:.1f}", f"+{p4['net_value_dkk_m']:.2f}", "APPROVE (>= 22.0)"),
    ]
    for ri, row in enumerate(b5_rows, start=1):
        for ci, val in enumerate(row):
            cell = t5.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xDF, 0xF2, 0xE8) if ri == 7 else (C_BG if ri % 2 == 1 else C_WHITE)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(10.5)
            p.font.bold = (ri == 7 or ci == 0)
            p.font.color.rgb = C_NAVY if ri == 7 else C_TEXT
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER

    share_18 = 100.0 * graded["S3_Offset_18_MWh_raw"] / max(graded["S3_Offset_28_MWh_raw"], 1e-6)
    _add_bullets(s5, 8.2, 1.55, 4.6, 5.0, [
        f"Why P4 outperforms all three standalone options: pairing targeted 4-rural bus ties ({graded['S1_Targeted_Coupled_MWh']:.1f} MWh overload vs {graded['S1_Full_Coupled_MWh']:.1f} full) with maintenance and a right-sized 18-trailer fleet cuts 23.0M DKK/yr of low-utilization tail trailer leases while keeping {share_18:.1f}% of 28-trailer storm mitigation.",
        f"Statutory overlap adjustment (0.25 * {sd['s2_total_avoided_mwh']:.1f} / {sd['s3_total_gross_mwh']:.1f} = {p4['overlap_pct']:.2f}%) prevents double-counting avoided storm faults.",
        f"Decision stability: every defensible estimator across all three physical chains holds the exact 4-proposal call with minimum hurdle margins of {p1['min_cart_margin']:.2f}M (P1), {p2['min_cart_margin']:.2f}M (P2), {p3['min_cart_margin']:.2f}M (P3), and {p4['min_cart_margin']:.2f}M DKK (P4).",
        "Next step: authorize P4 execution for FY2028 procurement; defer standalone P2/P3 and retire standalone 12-substation P1.",
    ], font_size=12.5)

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Benthe Nissen",
        last_by="Marius Winther",
        created="2026-09-16T08:15:00Z",
        modified="2026-09-16T11:30:00Z",
        title="Jysk-Fynsk Elnet 2028 Grid Reliability Restructuring Board Briefing",
        company=world_mod.ORG_NAME,
        revision=5,
        total_time=84,
    )


def build_goldens(task_dir):
    target_dir = os.path.join(task_dir, "target")
    golden_dir = os.path.join(task_dir, "golden")
    gen_dir = os.path.join(task_dir, "generator")
    os.makedirs(golden_dir, exist_ok=True)

    with open(os.path.join(gen_dir, "figures.json"), "r", encoding="utf-8") as fh:
        figs = json.load(fh)

    sub_rows = _compute_substation_2028_breakdown(target_dir)

    csv_path = os.path.join(golden_dir, "jfen_2028_proposal_verdicts.csv")
    xlsx_path = os.path.join(golden_dir, "jfen_2028_reliability_restructuring_model.xlsx")
    pptx_path = os.path.join(golden_dir, "jfen_2028_board_reliability_briefing.pptx")

    _write_verdicts_csv(csv_path, figs)
    _write_model_xlsx(xlsx_path, figs, sub_rows)
    _write_briefing_pptx(pptx_path, figs)

    postprocess.own_mtimes(golden_dir, {
        "jfen_2028_proposal_verdicts.csv": dt.datetime(2026, 9, 15, 11, 10, 0, tzinfo=dt.timezone.utc),
    })

    zip_path = os.path.join(task_dir, "golden.zip")
    postprocess.zip_folder(golden_dir, zip_path, prefix="", zone="Europe/Copenhagen")
    return [csv_path, xlsx_path, pptx_path], zip_path


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    files, zp = build_goldens(tdir)
    print(f"Built {len(files)} golden deliverables and {zp}")
