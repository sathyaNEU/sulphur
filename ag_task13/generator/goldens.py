#!/usr/bin/env python3
"""Generate ag_task13 v2 golden deliverables under golden/, golden.zip, and submission.md.

Golden deliverables (matching prompt.txt deliverables json+py+xlsx):
  1. golden/bow_valley_2028_ffr_bid.json      (commercial bid specification JSON)
  2. golden/bow_valley_2028_ffr_sizing.xlsx   (domain-native linked workbook via postprocess.py)
  3. golden/bow_valley_2028_ffr_pipeline.py   (standalone reproducible script from target/)
Plus golden.zip (America/Edmonton local mtimes) and submission.md strictly from figures.json.
"""
import datetime as dt
import json
import os
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Bow Valley Hydrogen & Storage Corp."
UTC = dt.timezone.utc


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_bid_json(fig: dict) -> str:
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    val = fig["valuation"]
    payload = {
        "organisation": ORG,
        "contract_schedule": "Schedule BV-FFR-2028",
        "contract_year": 2028,
        "as_of_date": "2028-01-12",
        "currency": "CAD",
        "recommended_tier": fig["recommended_tier"],
        "recommended_commitment_mw": fig["recommended_mw"],
        "rejected_tiers": ["T040", "T060", "T080", "T120", "T140"],
        "expected_net_annual_value_cad_m": val["tiers_net_2dp"]["T100"],
        "margin_over_runner_up_t120_cad_m": val["margin_over_T120_cad_m"],
        "margin_over_t080_cad_m": val["margin_over_T080_cad_m"],
        "fast_ramp_headroom_mw": {
            "Bank_A_mw": s1["Bank_A_mw"],
            "Bank_B_mw": s1["Bank_B_mw"],
            "Bank_C_mw": s1["Bank_C_mw"],
            "Facility_Ceff_mw": s1["C_eff_mw"],
            "structural_forward_slope_k": s1["k_hat"],
            "bands_mw": {
                "Bank_A": s1["bands"]["Bank_A_mw"],
                "Bank_B": s1["bands"]["Bank_B_mw"],
                "Facility_Ceff": s1["bands"]["C_eff_mw"],
            },
        },
        "clearing_margin_2028": {
            "Low_Wind_cad_mwh": s2["Low_Wind_cad_mwh"],
            "Moderate_Wind_cad_mwh": s2["Moderate_Wind_cad_mwh"],
            "High_Wind_cad_mwh": s2["High_Wind_cad_mwh"],
            "R_net_cad_k_mw_yr": s2["R_net_cad_k_mw_yr"],
            "scarcity_crossing_threshold_mw": s2["crossing_threshold_mw"],
            "additive_crossing_jump_cad_mwh": s2["est_jump_cad_mwh"],
            "additive_below_slope_cad_per_mw": s2["est_below_slope_cad_per_mw"],
            "bands": {
                "Low_Wind_cad_mwh": s2["bands"]["Low_Wind_cad_mwh"],
                "Moderate_Wind_cad_mwh": s2["bands"]["Moderate_Wind_cad_mwh"],
                "R_net_cad_k_mw_yr": s2["bands"]["R_net_cad_k_mw_yr"],
            },
        },
        "curtailment_risk_envelope": {
            "baseline_normal_pressure_rate_per_1000hr": s3["lam_G_per_1000hr"],
            "baseline_normal_pressure_severity_mwh": s3["d_G_mwh"],
            "incremental_high_pressure_rate_per_1000hr": s3["lam_P_per_1000hr"],
            "incremental_high_pressure_severity_mwh": s3["d_P_mwh"],
            "standby_exposure_120mw_mwh_yr": int(round(s3["E_trip_120_mwh_yr"])),
            "standby_exposure_100mw_mwh_yr": int(round(s3["E_trip_100_mwh_yr"])),
            "bands": {
                "lam_G_per_1000hr": s3["bands"]["lam_G_per_1000hr"],
                "lam_P_per_1000hr": s3["bands"]["lam_P_per_1000hr"],
                "E_trip_120_mwh_yr": [int(round(x)) for x in s3["bands"]["E_trip_120_mwh_yr"]],
            },
        },
        "tier_valuation_curve": val["tiers"],
    }
    path = os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_bid.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return path


def _hdr_style(ws, row_idx, max_col, bg="143642"):
    fill = PatternFill("solid", fgColor=bg)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, max_col + 1):
        c = ws.cell(row=row_idx, column=col)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[row_idx].height = 24


def _box_border(ws, r1, r2, c1, c2):
    thin = Side(border_style="thin", color="D4DCE2")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            ws.cell(row=r, column=c).border = border


def _write_sizing_xlsx(fig: dict) -> str:
    path = os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_sizing.xlsx")
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    val = fig["valuation"]
    cst = fig["constants"]

    wb = openpyxl.Workbook()

    # --- TAB 1: Bid_Recommendation ---
    ws1 = wb.active
    ws1.title = "Bid_Recommendation"
    ws1["A1"] = "Bow Valley Hydrogen & Storage Corp. - 2028 AESO Firm FFR Bid Sizing Summary"
    ws1["A1"].font = Font(name="Calibri", size=13, bold=True, color="143642")
    ws1["A2"] = (
        "Recommendation: Commit Bow Valley Hydrogen & Storage Corp. to the T100 annual AESO Firm Fast Frequency "
        "Response bid block (100 MW), rejecting tiers T040, T060, T080, T120, and T140."
    )
    ws1["A2"].font = Font(name="Calibri", size=10.5, bold=True, color="0F5132")
    ws1["A2"].fill = PatternFill("solid", fgColor="E6F4EA")
    ws1.merge_cells("A2:G2")
    ws1.row_dimensions[2].height = 28
    ws1["A2"].alignment = Alignment(vertical="center", wrap_text=True)

    ws1["A4"] = "Key Decision Inputs (Linked to Component Tabs)"
    ws1["A4"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    headers_k = ["Component", "Metric", "Recommended Estimate", "Unit", "Defensible Band", "Source Sheet"]
    for c_i, h in enumerate(headers_k, start=1):
        ws1.cell(row=5, column=c_i, value=h)
    _hdr_style(ws1, 5, 6)

    k_rows = [
        ("Fast-Ramp Headroom", "Bank A Continuous Ramp", "=Ramp_Commissioning!E4", "MW", f"{s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("Fast-Ramp Headroom", "Bank B Continuous Ramp", "=Ramp_Commissioning!E5", "MW", f"{s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("Fast-Ramp Headroom", "Facility Effective Headroom (C_eff)", "=Ramp_Commissioning!E7", "MW", f"{s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("2028 Clearing Margin", "Low-Wind Clearing Spread", "=Market_Clearing_Spread!D5", "CAD/MWh", f"{s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Spread"),
        ("2028 Clearing Margin", "Moderate-Wind Clearing Spread", "=Market_Clearing_Spread!D6", "CAD/MWh", f"{s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Spread"),
        ("2028 Clearing Margin", "Annual Net Margin (R_net)", "=Market_Clearing_Spread!D9", "CAD k/MW-yr", f"{s2['bands']['R_net_cad_k_mw_yr'][0]:.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:.1f}", "Market_Clearing_Spread"),
        ("Curtailment Risk", "Grid-Harmonic Trip Rate (lam_G)", "=Trip_Risk_Envelope!C5", "trips/1,000 hr", f"{s3['bands']['lam_G_per_1000hr'][0]:.2f} to {s3['bands']['lam_G_per_1000hr'][1]:.2f}", "Trip_Risk_Envelope"),
        ("Curtailment Risk", "High-Pressure Purge Rate (lam_P)", "=Trip_Risk_Envelope!C6", "trips/1,000 hr", f"{s3['bands']['lam_P_per_1000hr'][0]:.2f} to {s3['bands']['lam_P_per_1000hr'][1]:.2f}", "Trip_Risk_Envelope"),
        ("Curtailment Risk", "120 MW Standby Exposure", "=Trip_Risk_Envelope!E15", "MWh/yr", f"{s3['bands']['E_trip_120_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_120_mwh_yr'][1]:,.0f}", "Trip_Risk_Envelope"),
    ]
    for off, rdata in enumerate(k_rows, start=6):
        for c_i, v in enumerate(rdata, start=1):
            ws1.cell(row=off, column=c_i, value=v)
        ws1.cell(row=off, column=3).number_format = "#,##0.00" if off in (6, 7, 8, 12, 13) else ("#,##0.0" if off in (9, 10, 11) else "#,##0")
    _box_border(ws1, 6, 14, 1, 6)

    ws1["A16"] = "2028 Candidate Bid Tier Valuation Summary (Linked to Contract_Valuation_Curve)"
    ws1["A16"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    t_hdrs = ["Tier", "Commitment (MW)", "Gross Revenue (CAD M)", "Shortfall Penalty (CAD M)", "Trip Penalty (CAD M)", "Net Annual Value (CAD M)", "Decision"]
    for c_i, h in enumerate(t_hdrs, start=1):
        ws1.cell(row=17, column=c_i, value=h)
    _hdr_style(ws1, 17, 7)

    for idx, t in enumerate(core.TIERS):
        r_dst = 18 + idx
        r_src = 9 + idx
        ws1.cell(row=r_dst, column=1, value=f"=Contract_Valuation_Curve!A{r_src}")
        ws1.cell(row=r_dst, column=2, value=f"=Contract_Valuation_Curve!B{r_src}")
        ws1.cell(row=r_dst, column=3, value=f"=Contract_Valuation_Curve!D{r_src}")
        ws1.cell(row=r_dst, column=4, value=f"=Contract_Valuation_Curve!I{r_src}")
        ws1.cell(row=r_dst, column=5, value=f"=Contract_Valuation_Curve!J{r_src}")
        ws1.cell(row=r_dst, column=6, value=f"=Contract_Valuation_Curve!L{r_src}")
        ws1.cell(row=r_dst, column=7, value="RECOMMENDED" if t == "T100" else "Reject")
        ws1.cell(row=r_dst, column=2).number_format = "0"
        for cc in (3, 4, 5, 6):
            ws1.cell(row=r_dst, column=cc).number_format = "0.00"
        if t == "T100":
            for cc in range(1, 8):
                ws1.cell(row=r_dst, column=cc).fill = PatternFill("solid", fgColor="E6F4EA")
                ws1.cell(row=r_dst, column=cc).font = Font(name="Calibri", size=10, bold=True, color="0F5132")
    _box_border(ws1, 18, 23, 1, 7)

    ws1["A25"] = "Comparison Against Standard Analytical Approaches"
    ws1["A25"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    c_hdrs = ["Analytical Basis", "C_eff (MW)", "R_net (CAD k/MW-yr)", "120 MW Curtailment (MWh/yr)", "Selected Tier", "Selected Tier Net Value (CAD M)"]
    for c_i, h in enumerate(c_hdrs, start=1):
        ws1.cell(row=26, column=c_i, value=h)
    _hdr_style(ws1, 26, 6)
    comp_rows = [
        ("Recommended Structural Conformation", "=Ramp_Commissioning!E7", "=Market_Clearing_Spread!D9", "=Trip_Risk_Envelope!E15", "T100", "=Contract_Valuation_Curve!L12"),
        ("Face-Value HMI + Pooled Historical Spread + Pooled DCS", s1["hurried_C_eff_mw"], s2["hurried_R_net_cad_k_mw_yr"], s3["hurried_E_trip_120_mwh_yr"], val["routes"]["hurried"]["call"], val["routes_2dp"]["hurried"]["tiers"][val["routes"]["hurried"]["call"]]),
        ("Pilot Inverse OLS + Log-Price Crossing + SCADA THD GLM", s1["rigorous_C_eff_mw"], s2["rigorous_R_net_cad_k_mw_yr"], s3["rigorous_E_trip_120_mwh_yr"], val["routes"]["rigorous"]["call"], val["routes_2dp"]["rigorous"]["tiers"][val["routes"]["rigorous"]["call"]]),
    ]
    for off, rdata in enumerate(comp_rows, start=27):
        for c_i, v in enumerate(rdata, start=1):
            ws1.cell(row=off, column=c_i, value=v)
        ws1.cell(row=off, column=2).number_format = "0.00"
        ws1.cell(row=off, column=3).number_format = "0.0"
        ws1.cell(row=off, column=4).number_format = "#,##0"
        ws1.cell(row=off, column=6).number_format = "0.00"
    _box_border(ws1, 27, 29, 1, 6)
    for col_l, w in (("A", 38), ("B", 30), ("C", 22), ("D", 24), ("E", 22), ("F", 24), ("G", 18)):
        ws1.column_dimensions[col_l].width = w

    # --- TAB 2: Ramp_Commissioning ---
    ws2 = wb.create_sheet("Ramp_Commissioning")
    ws2["A1"] = "Bow Valley Fast-Ramp Commissioning Headroom Calibration (2025-2027 Staged Tests)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")
    r_hdrs = ["Bank", "Active Modules", "Nominal Rating (MW)", "Raw HMI Workbench Sum (MW)", "Structural Effective Headroom (MW)", "Degradation vs Nominal (MW)"]
    for c_i, h in enumerate(r_hdrs, start=1):
        ws2.cell(row=3, column=c_i, value=h)
    _hdr_style(ws2, 3, 6)

    # Calibration parameters stored in B11:B15 so Bank A/B effective headroom computes via live Excel formula!
    ws2["A10"] = "Bank C Blind-PMU Structural Calibration Diagnostics"
    ws2["A10"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    diag1 = [
        ("Forward module-level anchoring slope (k_hat)", s1["k_hat"], "0.000", "Unbiased slope of (verified - nominal) on (blind_pmu - nominal) across Bank C pilot"),
        ("Reverse pilot OLS slope (b_rev)", s1["b_rev_slope"], "0.000", "Attenuated inverse slope on Bank C pilot (1 / k_hat = 2.70 vs b_rev = 0.834)"),
        ("Pilot EIV reliability ratio (k_hat * b_rev)", s1["pilot_reliability"], "0.00", "Signal variance share in noisy workbench readings"),
        ("Bank A vs Bank C workbench shift (z-score)", s1["z_shift_a"], "0.0", "Legacy Bank A shift relative to unshifted Bank C pilot"),
        ("Bank B vs Bank C workbench shift (z-score)", s1["z_shift_b"], "0.0", "Legacy Bank B shift relative to unshifted Bank C pilot"),
    ]
    for off, (lbl, val_d, fmt, note) in enumerate(diag1, start=11):
        ws2.cell(row=off, column=1, value=lbl)
        ws2.cell(row=off, column=2, value=val_d).number_format = fmt
        ws2.cell(row=off, column=3, value=note)
    _box_border(ws2, 11, 15, 1, 3)

    ws2.cell(row=4, column=1, value="Bank_A")
    ws2.cell(row=4, column=2, value=8)
    ws2.cell(row=4, column=3, value=54.0)
    ws2.cell(row=4, column=4, value=s1["hurried_Bank_A_mw"])
    ws2.cell(row=4, column=5, value="=C4+(D4-C4)/$B$11")
    ws2.cell(row=4, column=6, value="=E4-C4")

    ws2.cell(row=5, column=1, value="Bank_B")
    ws2.cell(row=5, column=2, value=8)
    ws2.cell(row=5, column=3, value=54.0)
    ws2.cell(row=5, column=4, value=s1["hurried_Bank_B_mw"])
    ws2.cell(row=5, column=5, value="=C5+(D5-C5)/$B$11")
    ws2.cell(row=5, column=6, value="=E5-C5")

    ws2.cell(row=6, column=1, value="Bank_C (Pilot Blind PMU)")
    ws2.cell(row=6, column=2, value=8)
    ws2.cell(row=6, column=3, value=54.0)
    ws2.cell(row=6, column=4, value=round(s1["hurried_C_eff_mw"] - s1["hurried_Bank_A_mw"] - s1["hurried_Bank_B_mw"], 2))
    ws2.cell(row=6, column=5, value=s1["Bank_C_mw"])
    ws2.cell(row=6, column=6, value="=E6-C6")

    ws2.cell(row=7, column=1, value="Facility Total (C_eff)")
    ws2.cell(row=7, column=2, value="=SUM(B4:B6)")
    ws2.cell(row=7, column=3, value="=SUM(C4:C6)")
    ws2.cell(row=7, column=4, value="=SUM(D4:D6)")
    ws2.cell(row=7, column=5, value="=SUM(E4:E6)")
    ws2.cell(row=7, column=6, value="=SUM(F4:F6)")
    for rr in range(4, 8):
        for cc in (3, 4, 5, 6):
            ws2.cell(row=rr, column=cc).number_format = "0.00"
        if rr == 7:
            for cc in range(1, 7):
                ws2.cell(row=rr, column=cc).font = Font(name="Calibri", size=10, bold=True)
    _box_border(ws2, 4, 7, 1, 6)
    for col_l, w in (("A", 42), ("B", 16), ("C", 24), ("D", 26), ("E", 30), ("F", 26)):
        ws2.column_dimensions[col_l].width = w

    # --- TAB 3: Market_Clearing_Spread ---
    ws3 = wb.create_sheet("Market_Clearing_Spread")
    ws3["A1"] = "2028 AESO Firm FFR Clearing Spread & Net Annual Margin Projection"
    ws3["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    m_hdrs = ["Wind Tranche", "2025-2027 Historical Hours", "2028 Outlook Hours", "2028 Additive Spread (CAD/MWh)", "Log-OLS Spread (CAD/MWh)", "2028 Gross Hours x Spread (CAD k)"]
    for c_i, h in enumerate(m_hdrs, start=1):
        ws3.cell(row=4, column=c_i, value=h)
    _hdr_style(ws3, 4, 6)

    tr_rows = [
        ("Low_Wind", s2["hist_hours"]["Low_Wind"], s2["plan_2028_hours"]["Low_Wind"], s2["Low_Wind_cad_mwh"], s2["rigorous_Low_Wind_cad_mwh"]),
        ("Moderate_Wind", s2["hist_hours"]["Moderate_Wind"], s2["plan_2028_hours"]["Moderate_Wind"], s2["Moderate_Wind_cad_mwh"], s2["rigorous_Mod_Wind_cad_mwh"]),
        ("High_Wind", s2["hist_hours"]["High_Wind"], s2["plan_2028_hours"]["High_Wind"], s2["High_Wind_cad_mwh"], s2["rigorous_High_Wind_cad_mwh"]),
    ]
    for off, (tr, hh, p28, add_sp, log_sp) in enumerate(tr_rows, start=5):
        ws3.cell(row=off, column=1, value=tr)
        ws3.cell(row=off, column=2, value=hh).number_format = "#,##0"
        ws3.cell(row=off, column=3, value=p28).number_format = "#,##0"
        ws3.cell(row=off, column=4, value=add_sp).number_format = "0.0"
        ws3.cell(row=off, column=5, value=log_sp).number_format = "0.0"
        ws3.cell(row=off, column=6, value=f"=C{off}*D{off}/1000").number_format = "#,##0.0"

    ws3.cell(row=8, column=1, value="2028 Total / Weighted Average")
    ws3.cell(row=8, column=2, value="=SUM(B5:B7)").number_format = "#,##0"
    ws3.cell(row=8, column=3, value="=SUM(C5:C7)").number_format = "#,##0"
    ws3.cell(row=8, column=4, value="=SUMPRODUCT(C5:C7,D5:D7)/C8").number_format = "0.00"
    ws3.cell(row=8, column=5, value="=SUMPRODUCT(C5:C7,E5:E7)/C8").number_format = "0.00"
    ws3.cell(row=8, column=6, value="=SUM(F5:F7)").number_format = "#,##0.0"

    ws3.cell(row=9, column=1, value="Projected 2028 Annual Net Margin R_net (CAD k/MW-yr, 0.50 settlement share)")
    ws3.cell(row=9, column=4, value="=0.5*F8").number_format = "0.0"
    ws3.cell(row=9, column=5, value="=0.5*SUMPRODUCT(C5:C7,E5:E7)/1000").number_format = "0.0"
    for rr in (8, 9):
        for cc in range(1, 7):
            ws3.cell(row=rr, column=cc).font = Font(name="Calibri", size=10, bold=True)
    _box_border(ws3, 5, 9, 1, 6)

    ws3["A12"] = "Cross-Quartile Scale-Invariance Diagnostic at 450 MW Reserve Crossing (Historical 2025-2027)"
    ws3["A12"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    q_hdrs = ["Base Pool Price Quartile", "Additive Crossing Jump (CAD/MWh)", "Log-Scale Crossing Jump (log points)"]
    for c_i, h in enumerate(q_hdrs, start=1):
        ws3.cell(row=13, column=c_i, value=h)
    _hdr_style(ws3, 13, 3)
    for qi in range(4):
        ws3.cell(row=14 + qi, column=1, value=f"Q{qi+1} Base Pool Price")
        ws3.cell(row=14 + qi, column=2, value=s2["cad_jumps_q1_q4"][qi]).number_format = "0.00"
        ws3.cell(row=14 + qi, column=3, value=s2["log_jumps_q1_q4"][qi]).number_format = "0.00"
    ws3.cell(row=18, column=1, value="Cross-Quartile Spread / Ratio (Max vs Min)")
    ws3.cell(row=18, column=2, value="=MAX(B14:B17)-MIN(B14:B17)").number_format = "0.00"
    ws3.cell(row=18, column=3, value="=MAX(C14:C17)/MIN(C14:C17)").number_format = '0.00"x"'
    for cc in range(1, 4):
        ws3.cell(row=18, column=cc).font = Font(name="Calibri", size=10, bold=True)
    _box_border(ws3, 14, 18, 1, 3)
    for col_l, w in (("A", 42), ("B", 26), ("C", 26), ("D", 28), ("E", 26), ("F", 30)):
        ws3.column_dimensions[col_l].width = w

    # --- TAB 4: Trip_Risk_Envelope ---
    ws4 = wb.create_sheet("Trip_Risk_Envelope")
    ws4["A1"] = "State-Dependent Forced Curtailment Risk Decomposition (DCS Trips x Process Historian Pressure)"
    ws4["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    p_hdrs = ["Process Component", "Operating Regime", "Trip Intensity (trips/1,000 hr)", "Mean Severity (MWh/trip)", "Expected MWh per 1,000 hr"]
    for c_i, h in enumerate(p_hdrs, start=1):
        ws4.cell(row=4, column=c_i, value=h)
    _hdr_style(ws4, 4, 5)

    ws4.cell(row=5, column=1, value="Baseline Normal-Pressure Forced Trips")
    ws4.cell(row=5, column=2, value="Normal load (< 1.80 bar)")
    ws4.cell(row=5, column=3, value=s3["lam_G_per_1000hr"]).number_format = "0.00"
    ws4.cell(row=5, column=4, value=s3["d_G_mwh"]).number_format = "0.00"
    ws4.cell(row=5, column=5, value="=C5*D5").number_format = "#,##0.0"

    ws4.cell(row=6, column=1, value="Incremental High-Pressure Standby Trips (Excess)")
    ws4.cell(row=6, column=2, value="High-pressure standby (>= 1.80 bar)")
    ws4.cell(row=6, column=3, value=s3["lam_P_per_1000hr"]).number_format = "0.00"
    ws4.cell(row=6, column=4, value=s3["d_P_mwh"]).number_format = "0.00"
    ws4.cell(row=6, column=5, value="=C6*D6").number_format = "#,##0.0"
    _box_border(ws4, 5, 6, 1, 5)

    ws4["A9"] = "2028 Bid Tier Forced Curtailment Exposure (8,760 Operating Hours)"
    ws4["A9"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    e_hdrs = ["Tier", "Commitment (MW)", "High-Pressure Standby Share (w_highP)", "Annual Standby Hours", "Expected Forced Curtailment E_trip (MWh/yr)"]
    for c_i, h in enumerate(e_hdrs, start=1):
        ws4.cell(row=10, column=c_i, value=h)
    _hdr_style(ws4, 10, 5)
    for idx, t in enumerate(core.TIERS):
        rr = 11 + idx
        ws4.cell(row=rr, column=1, value=t)
        ws4.cell(row=rr, column=2, value=core.TIER_MW[t]).number_format = "0"
        ws4.cell(row=rr, column=3, value=core.W_HIGH_P[t]).number_format = "0.00"
        ws4.cell(row=rr, column=4, value=f"=8760*C{rr}").number_format = "#,##0.0"
        ws4.cell(row=rr, column=5, value=f"=8.76*($E$5+C{rr}*$E$6)").number_format = "#,##0"
    _box_border(ws4, 11, 16, 1, 5)

    ws4["A19"] = "Process Historian Pressure-Regime Verification (2025-2027 Archive)"
    ws4["A19"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    ws4.cell(row=20, column=1, value="Normal low band (< 1.20 bar) observed trip rate (trips/1,000 hr)")
    ws4.cell(row=20, column=2, value=s3["rate_below_12bar"]).number_format = "0.0"
    ws4.cell(row=21, column=1, value="Normal upper band (1.20 to 1.80 bar) observed trip rate (trips/1,000 hr)")
    ws4.cell(row=21, column=2, value=s3["rate_12_to_18bar"]).number_format = "0.0"
    ws4.cell(row=22, column=1, value="High-pressure standby (>= 1.80 bar) observed total trip rate (trips/1,000 hr)")
    ws4.cell(row=22, column=2, value=s3["rate_high_bar"]).number_format = "0.0"
    ws4.cell(row=23, column=1, value="Mean trip duration: normal (< 1.80 bar) vs high-pressure (>= 1.80 bar) (min)")
    ws4.cell(row=23, column=2, value=s3["dur_safe_min"]).number_format = "0.0"
    ws4.cell(row=23, column=3, value=s3["dur_high_min"]).number_format = "0.0"
    _box_border(ws4, 20, 23, 1, 3)
    for col_l, w in (("A", 48), ("B", 32), ("C", 28), ("D", 24), ("E", 34)):
        ws4.column_dimensions[col_l].width = w

    # --- TAB 5: Contract_Valuation_Curve ---
    ws5 = wb.create_sheet("Contract_Valuation_Curve")
    ws5["A1"] = "Schedule BV-FFR-2028 Non-Additive Contract Valuation Curve V(K)"
    ws5["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    params_v = [
        ("Shortfall & Trip Penalty Rate P_pen (CAD/MWh)", cst["P_pen_cad_per_mwh"], "#,##0"),
        ("Operational Headroom SD sigma_op (MW)", cst["sigma_op_mw"], "0.0"),
        ("Annual FFR Call Hours N_calls (hr/yr)", cst["N_calls_hr"], "0"),
        ("Trip-to-Call Coincidence Share f_coinc", cst["f_coinc"], "0.000"),
    ]
    for r_p, (lbl, pv, fmt) in enumerate(params_v, start=3):
        ws5.cell(row=r_p, column=1, value=lbl)
        ws5.cell(row=r_p, column=2, value=pv).number_format = fmt
    _box_border(ws5, 3, 6, 1, 2)

    v_hdrs = [
        "Tier", "K (MW)", "w_highP", "Gross Revenue (CAD M)", "Shortfall z-score",
        "E[Shortfall] (MW)", "Annual Shortfall (MWh)", "Trip Curtailment (MWh)",
        "Shortfall Penalty (CAD M)", "Trip Penalty (CAD M)", "Total Penalty (CAD M)", "Net Value V(K) (CAD M)",
    ]
    for c_i, h in enumerate(v_hdrs, start=1):
        ws5.cell(row=8, column=c_i, value=h)
    _hdr_style(ws5, 8, 12)

    for idx, t in enumerate(core.TIERS):
        rr = 9 + idx
        r_tr = 11 + idx
        ws5.cell(row=rr, column=1, value=t)
        ws5.cell(row=rr, column=2, value=core.TIER_MW[t]).number_format = "0"
        ws5.cell(row=rr, column=3, value=f"=Trip_Risk_Envelope!C{r_tr}").number_format = "0.00"
        ws5.cell(row=rr, column=4, value=f"=B{rr}*Market_Clearing_Spread!$D$9/1000").number_format = "0.00"
        ws5.cell(row=rr, column=5, value=f"=(B{rr}-Ramp_Commissioning!$E$7)/$B$4").number_format = "0.000"
        ws5.cell(row=rr, column=6, value=f"=$B$4*(EXP(-0.5*E{rr}^2)/SQRT(2*PI())+E{rr}*NORMSDIST(E{rr}))").number_format = "0.000"
        ws5.cell(row=rr, column=7, value=f"=$B$5*F{rr}").number_format = "#,##0.0"
        ws5.cell(row=rr, column=8, value=f"=Trip_Risk_Envelope!E{r_tr}").number_format = "#,##0"
        ws5.cell(row=rr, column=9, value=f"=($B$3/1000000)*G{rr}").number_format = "0.00"
        ws5.cell(row=rr, column=10, value=f"=($B$3/1000000)*$B$6*H{rr}").number_format = "0.00"
        ws5.cell(row=rr, column=11, value=f"=I{rr}+J{rr}").number_format = "0.00"
        ws5.cell(row=rr, column=12, value=f"=D{rr}-K{rr}").number_format = "0.00"
        if t == "T100":
            for cc in range(1, 13):
                ws5.cell(row=rr, column=cc).fill = PatternFill("solid", fgColor="E6F4EA")
                ws5.cell(row=rr, column=cc).font = Font(name="Calibri", size=10, bold=True, color="0F5132")
    _box_border(ws5, 9, 14, 1, 12)

    chart = BarChart()
    chart.type = "col"
    chart.title = "2028 Expected Net Annual FFR Contract Value by Bid Tier (CAD M)"
    chart.y_axis.title = "Net Annual Value (CAD M)"
    chart.x_axis.title = "Discrete Bid Tier"
    data_ref = Reference(ws5, min_col=12, min_row=8, max_row=14)
    cats_ref = Reference(ws5, min_col=1, min_row=9, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 18
    chart.height = 10
    ws5.add_chart(chart, "A17")
    for col_l, w in (("A", 12), ("B", 12), ("C", 12), ("D", 20), ("E", 16), ("F", 18), ("G", 20), ("H", 20), ("I", 20), ("J", 18), ("K", 18), ("L", 22)):
        ws5.column_dimensions[col_l].width = w

    # --- TAB 6: Basis_Notes ---
    ws6 = wb.create_sheet("Basis_Notes")
    ws6["A1"] = "Data Sources, Staging Conformation Summary, and Commercial Basis Notes"
    ws6["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")
    etl = fig["etl_health"]
    notes = [
        ("Governing Terms", "Schedule BV-FFR-2028 (schedule_bv_ffr_2028.pdf) and 2028 Dispatch Operating Envelope (plant_dispatch_envelope_2028.xlsx)."),
        ("Staging Conformation", f"All four 2025-2027 historical extracts conformed via bow_valley_scada_historian_etl.py: {etl['staged_rows']['commissioning']} valid commissioning tests ({etl['retained_kw_packets']} retained kW->MW conversions, {etl['aborts_quarantined']['commissioning']} DRY_RUN_ABORT excluded, {etl['duplicates_superseded']['commissioning']} replays deduplicated), {etl['staged_rows']['aeso_clearing']:,d} continuous UTC AESO clearing hours, {etl['staged_rows']['dcs_trips']} valid DCS curtailment trips, and {etl['staged_rows']['historian_pressure']:,d} Process Historian hourly differential-pressure records."),
        ("Fast-Ramp Headroom", f"Bank C PMU audit verification identifies forward workbench anchoring slope k_hat = {s1['k_hat']:.3f}; legacy Banks A and B carry thermal degradation relative to Bank C and are inverted structurally rather than via attenuated pilot inverse OLS."),
        ("2028 Clearing Margin", f"Historical AESO reserve crossings below 450 MW exhibit a scale-invariant additive CAD/MWh jump across baseline price quartiles Q1-Q4 ({s2['cad_q_spread']:.2f} CAD/MWh spread vs {s2['log_q_ratio']:.2f}x multiplicative log collapse), integrated over the 8,760-hour 2028 wind/reserve outlook."),
        ("Forced Curtailment Risk", f"Joining DCS FAST_TRIP_CURTAIL alarms to Process Historian stack differential pressure separates baseline normal-pressure trips (<1.80 bar, {s3['lam_G_per_1000hr']:.2f} trips per thousand hours) from incremental elevated-pressure standby trips (>=1.80 bar, {s3['lam_P_per_1000hr']:.2f} excess trips per thousand hours)."),
        ("Excluded Campus Files", "Reverse-osmosis feedwater conductivity logs, LH2 cryo-trailer boil-off logs, and Strathmore municipal water tariffs do not enter AESO FFR settlement."),
    ]
    for off, (k, txt) in enumerate(notes, start=3):
        ws6.cell(row=off, column=1, value=k).font = Font(name="Calibri", size=10, bold=True)
        ws6.cell(row=off, column=2, value=txt).alignment = Alignment(wrap_text=True)
        ws6.row_dimensions[off].height = 36
    ws6.column_dimensions["A"].width = 26
    ws6.column_dimensions["B"].width = 108

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Mary Martinez",
        last_by="Mary Martinez",
        created="2028-01-11T18:10:15Z",
        modified="2028-01-12T15:42:33Z",
        title="Bow Valley 2028 AESO Firm FFR Bid Tier Sizing Model",
        excel=True,
        company=ORG,
    )
    return path


GOLDEN_PIPELINE_CODE = r'''#!/usr/bin/env python3
"""Bow Valley Hydrogen & Storage Corp. - 2028 AESO Firm FFR Bid Sizing Pipeline.

Executes the Strathmore historical staging ETL (bow_valley_scada_historian_etl.py)
on the raw 2025-2027 operational exports, loads the clean 2028 AESO outlook and plant
dispatch operating envelope, computes all three independent physical/commercial inputs,
evaluates the Schedule BV-FFR-2028 Newsvendor valuation curve across all six discrete
MW bid blocks, and writes bow_valley_2028_ffr_bid.json.

Usage:
    python3 bow_valley_2028_ffr_pipeline.py --target-dir ./target --output-json bow_valley_2028_ffr_bid.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl


TIERS = ("T040", "T060", "T080", "T100", "T120", "T140")
TRANCHES = ("Low_Wind", "Moderate_Wind", "High_Wind")

# Schedule BV-FFR-2028 filed commercial parameters
P_PEN_CAD_PER_MWH = 5200.0
N_CALLS_HR = 340.0
SIGMA_OP_MW = 5.5
F_COINC = 0.145
SETTLE_SHARE = 0.50
CROSSING_RM_MW = 450.0
PURGE_PRESSURE_BAR = 1.80
N_MOD_PER_BANK = 8


def expected_cap_shortfall_mw(k_mw: float, c_eff_mw: float, sigma_op: float = SIGMA_OP_MW) -> float:
    """Closed-form E[max(0, K - C_eff + eta)] for eta ~ N(0, sigma_op^2)."""
    z = (k_mw - c_eff_mw) / sigma_op
    phi = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    Phi = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    return sigma_op * (phi + z * Phi)


def run_staging_etl(target_dir: str, staged_dir: str) -> Dict:
    etl_script = os.path.join(target_dir, "bow_valley_scada_historian_etl.py")
    cmd = [
        sys.executable,
        etl_script,
        "--input-dir",
        target_dir,
        "--output-dir",
        staged_dir,
        "--verify-staging",
        "--checksum-manifest",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Staging ETL exited {res.returncode}:\n{res.stdout}\n{res.stderr}")
    with open(os.path.join(staged_dir, "staging_pipeline_health.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def estimate_fast_ramp_headroom(staged_comm_csv: str) -> Dict[str, float]:
    """Invert HMI-anchored Bank A/B commissioning via Bank C PMU-audit forward EIV slope."""
    rows = []
    with open(staged_comm_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            pmu = None if r["pmu_audit_mw"] == "" else float(r["pmu_audit_mw"])
            rows.append((r["bank_id"], r["module_id"], float(r["nominal_mw"]), float(r["verified_mw"]), pmu))

    mod_pilot: Dict[str, List[Tuple[float, float]]] = {}
    for bank, mod, nom, ver, pmu in rows:
        if bank == "Bank_C" and pmu is not None:
            mod_pilot.setdefault(mod, []).append((ver - nom, pmu - nom))

    mod_dv = np.array([np.mean([x[0] for x in v]) for v in mod_pilot.values()])
    mod_db = np.array([np.mean([x[1] for x in v]) for v in mod_pilot.values()])
    k_hat = float(np.dot(mod_db, mod_dv) / np.dot(mod_db, mod_db))

    nom_per_mod = rows[0][2]
    bank_nom = N_MOD_PER_BANK * nom_per_mod
    dv_a = float(np.mean([ver - nom for bank, _, nom, ver, _ in rows if bank == "Bank_A"]))
    dv_b = float(np.mean([ver - nom for bank, _, nom, ver, _ in rows if bank == "Bank_B"]))
    db_c = float(np.mean([pmu - nom for bank, _, nom, _, pmu in rows if bank == "Bank_C" and pmu is not None]))

    bank_a = bank_nom + N_MOD_PER_BANK * (dv_a / k_hat)
    bank_b = bank_nom + N_MOD_PER_BANK * (dv_b / k_hat)
    bank_c = bank_nom + N_MOD_PER_BANK * db_c
    return {
        "Bank_A_mw": round(bank_a, 2),
        "Bank_B_mw": round(bank_b, 2),
        "Bank_C_mw": round(bank_c, 2),
        "Facility_Ceff_mw": round(bank_a + bank_b + bank_c, 2),
        "c_eff_exact": bank_a + bank_b + bank_c,
        "k_hat": round(k_hat, 3),
    }


def estimate_2028_clearing_margin(staged_aeso_csv: str, outlook_2028_csv: str) -> Dict[str, float]:
    """Fit additive CAD/MWh scarcity crossing model below 450 MW and integrate over 2028 outlook."""
    hist = {tr: {"base": [], "rm": [], "sp": []} for tr in TRANCHES}
    with open(staged_aeso_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            tr = r["wind_tranche"]
            hist[tr]["base"].append(float(r["base_pool_cad_mwh"]))
            hist[tr]["rm"].append(float(r["reserve_margin_mw"]))
            hist[tr]["sp"].append(float(r["ffr_spread_cad_mwh"]))

    plan = {tr: {"base": [], "rm": []} for tr in TRANCHES}
    with open(outlook_2028_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            tr = r["wind_tranche"]
            plan[tr]["base"].append(float(r["base_pool_cad_mwh"]))
            plan[tr]["rm"].append(float(r["reserve_margin_mw"]))

    all_base = np.concatenate([np.array(hist[tr]["base"]) for tr in TRANCHES])
    all_rm = np.concatenate([np.array(hist[tr]["rm"]) for tr in TRANCHES])
    all_sp = np.concatenate([np.array(hist[tr]["sp"]) for tr in TRANCHES])
    all_cross = (all_rm < CROSSING_RM_MW).astype(float)
    all_below = np.maximum(0.0, CROSSING_RM_MW - all_rm)
    dummies = np.column_stack([
        np.concatenate([np.ones(len(hist[t]["base"])) if t == tr else np.zeros(len(hist[t]["base"])) for t in TRANCHES])
        for tr in TRANCHES
    ])
    X = np.column_stack([dummies, all_base, all_cross, all_below])
    beta = np.linalg.lstsq(X, all_sp, rcond=None)[0]

    tr_means = {}
    total_spread_hrs = 0.0
    for idx, tr in enumerate(TRANCHES):
        b28 = np.array(plan[tr]["base"])
        rm28 = np.array(plan[tr]["rm"])
        pred = beta[idx] + beta[3] * b28 + beta[4] * (rm28 < CROSSING_RM_MW).astype(float) + beta[5] * np.maximum(0.0, CROSSING_RM_MW - rm28)
        tr_means[tr] = float(np.mean(pred))
        total_spread_hrs += float(np.sum(pred))

    r_net = SETTLE_SHARE * total_spread_hrs / 1000.0
    return {
        "Low_Wind_cad_mwh": round(tr_means["Low_Wind"], 1),
        "Moderate_Wind_cad_mwh": round(tr_means["Moderate_Wind"], 1),
        "High_Wind_cad_mwh": round(tr_means["High_Wind"], 1),
        "R_net_cad_k_mw_yr": round(r_net, 1),
        "r_net_exact": r_net,
        "jump_cad_mwh": round(float(beta[4]), 2),
        "below_slope_cad_per_mw": round(float(beta[5]), 3),
    }


def estimate_curtailment_risk(staged_trips_csv: str, staged_hist_csv: str, w_high_p: Dict[str, float]) -> Dict[str, float]:
    """Isolate normal-pressure forced trips (<1.80 bar) and incremental high-pressure trips (>=1.80 bar)."""
    diff_p_by_hr: Dict[int, float] = {}
    with open(staged_hist_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            diff_p_by_hr[int(r["hour_index"])] = float(r["stack_diff_pressure_bar"])

    n_safe = sum(1 for p in diff_p_by_hr.values() if p < PURGE_PRESSURE_BAR)
    n_high = sum(1 for p in diff_p_by_hr.values() if p >= PURGE_PRESSURE_BAR)

    safe_sevs: List[float] = []
    high_sevs: List[float] = []
    with open(staged_trips_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            p = diff_p_by_hr[int(r["hour_index"])]
            sev = float(r["curtailment_mwh"])
            if p < PURGE_PRESSURE_BAR:
                safe_sevs.append(sev)
            else:
                high_sevs.append(sev)

    lam_g = 1000.0 * len(safe_sevs) / n_safe
    d_g = float(np.mean(safe_sevs))
    lam_high_tot = 1000.0 * len(high_sevs) / n_high
    lam_p = max(0.0, lam_high_tot - lam_g)
    mwh_1k_safe = 1000.0 * sum(safe_sevs) / n_safe
    mwh_1k_high = 1000.0 * sum(high_sevs) / n_high
    d_p = (mwh_1k_high - mwh_1k_safe) / max(lam_p, 1e-6)
    e_trip_120 = 8.760 * (lam_g * d_g + w_high_p["T120"] * lam_p * d_p)
    return {
        "lam_g": lam_g,
        "d_g": d_g,
        "lam_p": lam_p,
        "d_p": d_p,
        "e_trip_120": e_trip_120,
    }


def load_dispatch_envelope(xlsx_path: str) -> Tuple[Dict[str, float], Dict[str, float]]:
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws = wb["Dispatch_Envelope_2028"]
    tier_mw: Dict[str, float] = {}
    w_high_p: Dict[str, float] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] in TIERS:
            tier_mw[row[0]] = float(row[1])
            w_high_p[row[0]] = float(row[2])
    return tier_mw, w_high_p


def run_pipeline(target_dir: str, output_json: str | None = None) -> Dict:
    target_dir = os.path.abspath(target_dir)
    tier_mw, w_high_p = load_dispatch_envelope(os.path.join(target_dir, "plant_dispatch_envelope_2028.xlsx"))

    with tempfile.TemporaryDirectory() as staged_dir:
        run_staging_etl(target_dir, staged_dir)
        s1 = estimate_fast_ramp_headroom(os.path.join(staged_dir, "staged_commissioning_tests.csv"))
        s2 = estimate_2028_clearing_margin(
            os.path.join(staged_dir, "staged_aeso_clearing.csv"),
            os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"),
        )
        s3 = estimate_curtailment_risk(
            os.path.join(staged_dir, "staged_dcs_trips.csv"),
            os.path.join(staged_dir, "staged_historian_pressure.csv"),
            w_high_p,
        )

    tier_curve = {}
    for t in TIERS:
        k = tier_mw[t]
        gross_m = k * s2["r_net_exact"] / 1000.0
        short_mw = expected_cap_shortfall_mw(k, s1["c_eff_exact"])
        short_mwh = N_CALLS_HR * short_mw
        trip_mwh = 8.760 * (s3["lam_g"] * s3["d_g"] + w_high_p[t] * s3["lam_p"] * s3["d_p"])
        short_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * short_mwh
        trip_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * F_COINC * trip_mwh
        net_m = gross_m - short_pen_m - trip_pen_m
        tier_curve[t] = {
            "commitment_mw": k,
            "w_high_p": w_high_p[t],
            "gross_revenue_cad_m": round(gross_m, 4),
            "expected_shortfall_mw": round(short_mw, 4),
            "expected_shortfall_mwh": round(short_mwh, 2),
            "expected_trip_curtailment_mwh": round(trip_mwh, 2),
            "shortfall_penalty_cad_m": round(short_pen_m, 4),
            "trip_penalty_cad_m": round(trip_pen_m, 4),
            "total_penalty_cad_m": round(short_pen_m + trip_pen_m, 4),
            "net_value_cad_m": round(net_m, 4),
        }

    best_tier = max(TIERS, key=lambda t: tier_curve[t]["net_value_cad_m"])
    result = {
        "recommended_tier": best_tier,
        "recommended_commitment_mw": int(tier_mw[best_tier]),
        "rejected_tiers": [t for t in TIERS if t != best_tier],
        "expected_net_annual_value_cad_m": round(tier_curve[best_tier]["net_value_cad_m"], 2),
        "fast_ramp_headroom_mw": {
            "Bank_A_mw": s1["Bank_A_mw"],
            "Bank_B_mw": s1["Bank_B_mw"],
            "Bank_C_mw": s1["Bank_C_mw"],
            "Facility_Ceff_mw": s1["Facility_Ceff_mw"],
            "structural_forward_slope_k": s1["k_hat"],
        },
        "clearing_margin_2028": {
            "Low_Wind_cad_mwh": s2["Low_Wind_cad_mwh"],
            "Moderate_Wind_cad_mwh": s2["Moderate_Wind_cad_mwh"],
            "High_Wind_cad_mwh": s2["High_Wind_cad_mwh"],
            "R_net_cad_k_mw_yr": s2["R_net_cad_k_mw_yr"],
            "additive_crossing_jump_cad_mwh": s2["jump_cad_mwh"],
            "additive_below_slope_cad_per_mw": s2["below_slope_cad_per_mw"],
        },
        "curtailment_risk_envelope": {
            "baseline_normal_pressure_rate_per_1000hr": round(s3["lam_g"], 2),
            "baseline_normal_pressure_severity_mwh": round(s3["d_g"], 2),
            "incremental_high_pressure_rate_per_1000hr": round(s3["lam_p"], 2),
            "incremental_high_pressure_severity_mwh": round(s3["d_p"], 2),
            "standby_exposure_120mw_mwh_yr": int(round(s3["e_trip_120"])),
        },
        "tier_valuation_curve": tier_curve,
    }

    if output_json:
        with open(output_json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(result, fh, indent=2)
            fh.write("\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Bow Valley 2028 AESO Firm FFR bid tier sizing.")
    parser.add_argument("--target-dir", default=".", help="Directory containing the raw Bow Valley input pack.")
    parser.add_argument("--output-json", default=None, help="Optional destination path for bow_valley_2028_ffr_bid.json.")
    args = parser.parse_args()

    out = run_pipeline(args.target_dir, args.output_json)
    print(f"Recommended 2028 AESO Firm FFR Tier: {out['recommended_tier']} ({out['recommended_commitment_mw']} MW)")
    print(f"Expected Net Annual Contract Value: CAD {out['expected_net_annual_value_cad_m']:.2f}M")
    print(f"Facility Effective Ramp Headroom:   {out['fast_ramp_headroom_mw']['Facility_Ceff_mw']:.2f} MW")
    print(f"Projected 2028 Annual Net Margin:   {out['clearing_margin_2028']['R_net_cad_k_mw_yr']:.1f} CAD k/MW-yr")
    print(f"120 MW Standby Curtailment Risk:    {out['curtailment_risk_envelope']['standby_exposure_120mw_mwh_yr']:,d} MWh/yr")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def _write_golden_pipeline() -> str:
    path = os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_pipeline.py")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(GOLDEN_PIPELINE_CODE.lstrip("\n"))
    return path


def _write_submission_md(fig: dict) -> str:
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    val = fig["valuation"]
    cst = fig["constants"]
    etl = fig["etl_health"]

    t_net = val["tiers_net_2dp"]
    r_hur = val["routes_2dp"]["hurried"]
    r_rig = val["routes_2dp"]["rigorous"]
    r_d1 = val["routes_2dp"]["drop_s1"]
    r_d2 = val["routes_2dp"]["drop_s2"]
    r_d3 = val["routes_2dp"]["drop_s3"]

    md = f"""## Tags

Domain: Energy Systems and Utilities / Distribution Losses and Energy Balance
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block (100 MW), rejecting tiers T040, T060, T080, T120, and T140. Facility continuous fast-ramp headroom stands at {s1['C_eff_mw']:.2f} MW (Bank A {s1['Bank_A_mw']:.2f} MW, Bank B {s1['Bank_B_mw']:.2f} MW), and projected 2028 annual net AESO clearing margin reaches {s2['R_net_cad_k_mw_yr']:.1f} CAD k/MW-yr (Low-Wind {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh, Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh). Pushing commitment into extended high-pressure standby exposes Bow Valley to {s3['lam_P_per_1000hr']:.2f} incremental elevated-pressure forced trips per thousand standby hours on top of {s3['lam_G_per_1000hr']:.2f} baseline normal-pressure forced trips per thousand hours, lifting T120 standby forced curtailment exposure to {s3['E_trip_120_mwh_yr']:,.0f} MWh/yr.

## How is each model stumped?

**Independent step 1: Effective continuous fast-ramp headroom (MW)**

**Where it fails:** Response 1 fails to correct legacy Bank A and Bank B commissioning readings for operator workbench anchoring toward the {s1['nominal_per_module_mw']:.2f} MW nominal firmware pre-fill, overstating continuous fast-ramp headroom across both legacy banks and the facility total. After staging all {etl['staged_rows']['commissioning']} commissioning tests, Response 1 sets "effective reading = pmu_audit_mw when present (all 320 staged Bank_C tests) else verified_mw" and reports Bank A at {s1['hurried_Bank_A_mw']:.2f} MW (golden {s1['Bank_A_mw']:.2f} MW, band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW), Bank B at {s1['hurried_Bank_B_mw']:.2f} MW (golden {s1['Bank_B_mw']:.2f} MW, band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW), and facility C_eff at 148.82 MW (golden {s1['C_eff_mw']:.2f} MW, band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW). Even more tellingly, Response 1 inspects the {s1['pilot_dual_rows']} paired Bank C tests and logs the exact two-sided compression signature in its own output ("Bank_C PMU splits: M01-M04 PMU exceed verified by 0.205-0.385 MW; M05-M08 fall short by 0.141-0.494 MW; net bank effect +0.112250 MW"), yet stops at the near-zero net sum and asserts that "verified C-M05..M08 readings sit above PMU by up to 0.494 MW; Banks A/B have no PMU channel, so verified is the only evidence". Inflating facility C_eff wipes out expected delivery shortfall penalties at 140 MW ("does not beat T140 because C_eff 148.822 MW makes the 140 MW block nearly shortfall-free"), flipping the committed recommendation from T100 (CAD {t_net['T100']:.2f} million) to "Lock in T140 - 140 MW firm Fast Frequency Response for 2028" (reported CAD {r_d1['tiers']['T140']:.2f} million vs true CAD {t_net['T140']:.2f} million).

**Why it's fair:** All evidence required to detect and quantify workbench anchoring sits openly across the {etl['staged_rows']['commissioning']} staged rows of `commissioning_ramp_tests_2025_2027.csv` and the {s1['nominal_per_module_mw']:.2f} MW nominal per-module rating in `plant_dispatch_envelope_2028.xlsx`. Rather than a planted defect or hidden outlier, anchoring operates uniformly across all {s1['total_modules']} modules and all {s1['pilot_dual_rows']} dual-measured Bank C pilot tests: every above-nominal Bank C module (C-M01 through C-M04) is compressed downward toward {s1['nominal_per_module_mw']:.2f} MW on `verified_mw`, while every below-nominal Bank C module (C-M05 through C-M08) is pulled upward toward {s1['nominal_per_module_mw']:.2f} MW on `verified_mw`. Comparing `(verified - {s1['nominal_per_module_mw']:.2f})` against `(pmu_audit - {s1['nominal_per_module_mw']:.2f})` across Bank C yields structural forward slope {s1['k_hat']:.3f}, while every one of the 16 legacy Bank A and Bank B modules sits strictly below {s1['nominal_per_module_mw']:.2f} MW ({s1['z_shift_a']:.1f} and {s1['z_shift_b']:.1f} sigma below Bank C), meaning the bias does not cancel on legacy banks as it fortuitously did on centered Bank C.

**Why it takes reasoning:** Recognizing that Bank C's PMU and verified readings disagree does not by itself recover the answer. Two standard repairs still fail completely: applying a Bank C bank-level ratio yields nearly face-value headroom and still selects T140 because Bank C's positive and negative module deviations cancel around {s1['nominal_per_module_mw']:.2f} MW; and fitting a standard supervised inverse regression (`pmu_audit ~ verified`) on Bank C yields {s1['rigorous_C_eff_mw']:.2f} MW and still selects T140 because measurement noise in `verified_mw` (reliability ratio {s1['pilot_reliability']:.2f}) attenuates the reverse slope to {s1['b_rev_slope']:.3f} (versus structural `1 / k_hat = {s1['inv_k_hat']:.2f}`), shrinking legacy Bank A and B degradation back toward zero under prior shift. Recovering true ramp headroom requires modeling the forward physical reporting mechanism `(verified - nominal) = k * (true - nominal) + noise` on Bank C, recognizing the legacy prior shift relative to Bank C, and inverting Bank A and B mean deviations through the structural forward slope `k_hat = {s1['k_hat']:.3f}`.

Steps made by Response 1 (single-response mode; no Response 2 on file): Response 1 made Independent step 2 (Low-Wind {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh, Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh, R_net {s2['R_net_cad_k_mw_yr']:.1f} CAD k/MW-yr), Independent step 3 (lambda_G {s3['lam_G_per_1000hr']:.2f} trips per thousand hours, lambda_P {s3['lam_P_per_1000hr']:.2f} trips per thousand hours, E_trip(T120) {s3['E_trip_120_mwh_yr']:,.0f} MWh/yr), and R1 ETL staging conformance unprompted; only Independent step 1 stumped Response 1.

## Supplementary Questions

### bow_valley_2028_ffr_bid.json
Commercial JSON bid specification reporting the recommended tier, six-tier valuation curve, and underlying ramp headroom, clearing margin, and forced curtailment risk estimates.

1. Effective continuous fast-ramp headroom across the power-conversion banks (MW):
a. Legacy Bank A continuous fast-ramp headroom: {s1['Bank_A_mw']:.2f} MW (band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW).
b. Legacy Bank B continuous fast-ramp headroom: {s1['Bank_B_mw']:.2f} MW (band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW).
c. Total facility effective fast-ramp headroom C_eff: {s1['C_eff_mw']:.2f} MW (band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW).

2. Projected 2028 AESO Firm FFR clearing spreads and annual net bilateral margin:
a. Projected 2028 Low-Wind clearing spread: {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f} CAD/MWh).
b. Projected 2028 Moderate-Wind clearing spread: {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f} CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: {s2['R_net_cad_k_mw_yr']:.1f} CAD k/MW-yr (band {s2['bands']['R_net_cad_k_mw_yr'][0]:.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:.1f} CAD k/MW-yr).

3. State-dependent forced curtailment risk envelope across the 2028 contract year:
a. Baseline normal-pressure forced trip intensity lambda_G: {s3['lam_G_per_1000hr']:.2f} trips per thousand hours (band {s3['bands']['lam_G_per_1000hr'][0]:.2f} to {s3['bands']['lam_G_per_1000hr'][1]:.2f} trips per thousand hours).
b. Incremental elevated-pressure standby forced trip intensity lambda_P: {s3['lam_P_per_1000hr']:.2f} trips per thousand hours (band {s3['bands']['lam_P_per_1000hr'][0]:.2f} to {s3['bands']['lam_P_per_1000hr'][1]:.2f} trips per thousand hours).
c. Expected annual forced curtailment energy at T120 standby exposure E_trip(T120): {s3['E_trip_120_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_120_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_120_mwh_yr'][1]:,.0f} MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Ramp_Commissioning, Market_Clearing_Spread, Trip_Risk_Envelope, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the raw files.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `commissioning_ramp_tests_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, yielding {etl['staged_rows']['commissioning']} valid tests across {s1['total_modules']} modules ({s1['modules_per_bank']} per bank at {s1['nominal_per_module_mw']:.2f} MW nominal each, {s1['nominal_facility_mw']:.1f} MW total in `plant_dispatch_envelope_2028.xlsx`) after quarantining {etl['aborts_quarantined']['commissioning']} DRY_RUN_ABORT rows, deduplicating {etl['duplicates_superseded']['commissioning']} replays, and converting {etl['raw_kw_packets']} raw kW packets ({etl['retained_kw_packets']} retained after replay deduplication) to MW.
2. Compared the {s1['pilot_dual_rows']} dual-measured Bank C pilot tests (`verified_mw` vs `pmu_audit_mw`) against the {s1['nominal_per_module_mw']:.2f} MW nominal workbench pre-fill: module-level forward regression of `(verified - nominal)` on `(pmu_audit - nominal)` yields structural anchoring slope {s1['k_hat']:.3f}, confirming that operator workbench checks pull strongly toward nominal while carrying a {s1['pilot_reliability']:.2f} reliability ratio.
3. Evaluated raw face-value workbench sums ({s1['hurried_C_eff_mw']:.2f} MW, with Bank A {s1['hurried_Bank_A_mw']:.2f} MW and Bank B {s1['hurried_Bank_B_mw']:.2f} MW) and pilot-trained inverse OLS `pmu_audit ~ verified` ({s1['rigorous_C_eff_mw']:.2f} MW, with Bank A {s1['rigorous_Bank_A_mw']:.2f} MW and Bank B {s1['rigorous_Bank_B_mw']:.2f} MW); the data rule out inverse OLS because reverse slope {s1['b_rev_slope']:.3f} suffers severe errors-in-variables attenuation relative to `1 / k_hat = {s1['inv_k_hat']:.2f}` and shrinks legacy Bank A ({s1['z_shift_a']:.1f} sigma below Bank C) and Bank B ({s1['z_shift_b']:.1f} sigma below Bank C) thermal degradation back toward zero under prior shift.
4. Inverted legacy Bank A and Bank B mean workbench deviations through the forward slope {s1['k_hat']:.3f} and retained direct Bank C PMU audit verification ({s1['Bank_C_mw']:.2f} MW).
5. Result: Effective continuous fast-ramp headroom is Bank A {s1['Bank_A_mw']:.2f} MW (band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW), Bank B {s1['Bank_B_mw']:.2f} MW (band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW), and facility total C_eff {s1['C_eff_mw']:.2f} MW (band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all {etl['staged_rows']['aeso_clearing']:,d} continuous UTC settlement hours across Low_Wind ({s2['hist_hours']['Low_Wind']:,d} hr), Moderate_Wind ({s2['hist_hours']['Moderate_Wind']:,d} hr), and High_Wind ({s2['hist_hours']['High_Wind']:,d} hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone offset alignment intact.
2. Tested the crossing response below the {s2['crossing_threshold_mw']:.0f} MW system reserve-margin threshold across baseline pool price quartiles Q1 through Q4 comparing hours in [{s2['crossing_diag_lo_mw']:.0f}, {s2['crossing_threshold_mw']:.0f}) MW against hours at or above {s2['crossing_threshold_mw']:.0f} MW: the excess CAD/MWh crossing jump stays flat across quartiles ({s2['cad_jumps_q1_q4'][0]:.2f}, {s2['cad_jumps_q1_q4'][1]:.2f}, {s2['cad_jumps_q1_q4'][2]:.2f}, {s2['cad_jumps_q1_q4'][3]:.2f} CAD/MWh, max-minus-min spread {s2['cad_q_spread']:.2f} CAD/MWh), whereas the relative log-ratio jump `log(spread / base)` collapses by {s2['log_q_ratio']:.2f}x from low-base to high-base hours ({s2['log_jumps_q1_q4'][0]:.2f} down to {s2['log_jumps_q1_q4'][3]:.2f} log points).
3. Evaluated pooled historical average clearing spreads ({s2['hurried_pooled_spread_cad_mwh']:.2f} CAD/MWh, yielding {s2['hurried_R_net_cad_k_mw_yr']:.2f} CAD k/MW-yr) and multiplicative `log(spread)` crossing OLS on `log(base_pool_cad_mwh)` with Duan smearing ({s2['rigorous_R_net_cad_k_mw_yr']:.2f} CAD k/MW-yr); the cross-quartile scale-invariance test rules out both because 2028 wind build-out shifts reserve crossings heavily into low-base High_Wind ({s2['plan_2028_hours']['High_Wind']:,d} hr) and Moderate_Wind ({s2['plan_2028_hours']['Moderate_Wind']:,d} hr) hours in `aeso_2028_wind_reserve_outlook.csv`, where multiplicative log pricing severely understates additive CAD scarcity jumps.
4. Fitted the pooled additive CAD/MWh piecewise crossing regression including `wind_tranche` intercepts and `base_pool_cad_mwh` (`+{s2['est_jump_cad_mwh']:.2f} CAD/MWh` step plus `{s2['est_below_slope_cad_per_mw']:.3f} CAD/MWh` per MW below {s2['crossing_threshold_mw']:.0f} MW), integrated expected spreads across all {cst['hours_per_year']:,d} hours of `aeso_2028_wind_reserve_outlook.csv` (High_Wind {s2['High_Wind_cad_mwh']:.1f} CAD/MWh), and applied the {cst['settle_share']:.2f} bilateral settlement share per Schedule BV-FFR-2028 Section 2.2 ({cst['k_eq_hr_per_yr']:.2f} k-eq-hr/yr).
5. Result: Projected 2028 clearing spreads are Low-Wind {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f} CAD/MWh), Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f} CAD/MWh), and annual net bilateral margin R_net {s2['R_net_cad_k_mw_yr']:.1f} CAD k/MW-yr (band {s2['bands']['R_net_cad_k_mw_yr'][0]:.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:.1f} CAD k/MW-yr).

### Independent step 3: State-dependent forced curtailment risk envelope (trips per thousand hours and MWh/yr)
1. Conformed `dcs_curtailment_trips_2025_2027.csv` ({etl['staged_rows']['dcs_trips']} valid `FAST_TRIP_CURTAIL` events) and `process_historian_pressure_2025_2027.csv` ({etl['staged_rows']['historian_pressure']:,d} continuous UTC hours) through `bow_valley_scada_historian_etl.py`, joining every DCS alarm on UTC `hour_index` to stack differential pressure.
2. Profiled trip rates and event durations across Process Historian differential-pressure bands: trip intensity stays flat across the entire normal-pressure regime below {s3['purge_pressure_bar']:.2f} bar ({s3['rate_below_12bar']:.1f} trips/1,000 hr below {s3['diag_mid_bar']:.2f} bar and {s3['rate_12_to_18bar']:.1f} trips/1,000 hr from {s3['diag_mid_bar']:.2f} to {s3['purge_pressure_bar']:.2f} bar, mean duration {s3['dur_safe_min']:.1f} min across {s3['n_hours_safe']:,d} hours), then jumps {s3['high_to_safe_rate_ratio']:.1f}x to {s3['rate_high_bar']:.1f} trips/1,000 hr with mean duration {s3['dur_high_min']:.1f} min at or above {s3['purge_pressure_bar']:.2f} bar ({s3['n_hours_high']:,d} hours).
3. Evaluated pooled DCS trip rates ({s3['hurried_pooled_rate']:.2f} trips/1,000 hr, giving {s3['hurried_E_trip_120_mwh_yr']:,.0f} MWh/yr at T120) and a SCADA-only grid THD and ambient temperature regression ({s3['rigorous_E_trip_120_mwh_yr']:,.0f} MWh/yr at T120); both are ruled out by the {s3['high_to_safe_rate_ratio']:.1f}x surge and bimodal duration jump once stack differential pressure reaches or exceeds {s3['purge_pressure_bar']:.2f} bar.
4. Isolated baseline normal-pressure forced trips below {s3['purge_pressure_bar']:.2f} bar ({s3['lam_G_per_1000hr']:.2f} trips/1,000 hr, mean {s3['d_G_mwh']:.2f} MWh/trip), recovered incremental elevated-pressure standby trip intensity ({s3['lam_P_per_1000hr']:.2f} trips/1,000 hr) and severity ({s3['d_P_mwh']:.2f} MWh/trip) by moment subtraction at or above {s3['purge_pressure_bar']:.2f} bar, and evaluated expected 8,760-hour forced curtailment across the filed standby shares in `plant_dispatch_envelope_2028.xlsx` ({cst['W_HIGH_P']['T100']:.2f} at T100 giving {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr; {cst['W_HIGH_P']['T120']:.2f} at T120 giving {s3['E_trip_120_mwh_yr']:,.0f} MWh/yr).
5. Result: Baseline normal-pressure forced trip rate is {s3['lam_G_per_1000hr']:.2f} trips per thousand hours (band {s3['bands']['lam_G_per_1000hr'][0]:.2f} to {s3['bands']['lam_G_per_1000hr'][1]:.2f}), incremental elevated-pressure standby trip rate is {s3['lam_P_per_1000hr']:.2f} trips per thousand hours (band {s3['bands']['lam_P_per_1000hr'][0]:.2f} to {s3['bands']['lam_P_per_1000hr'][1]:.2f}), and T120 standby forced curtailment exposure is {s3['E_trip_120_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_120_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_120_mwh_yr'][1]:,.0f} MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD {cst['P_pen_cad_per_mwh']:,.0f}/MWh`, `N_calls = {cst['N_calls_hr']:.0f} hr/yr`, `sigma_op = {cst['sigma_op_mw']:.1f} MW`, `f_coinc = {cst['f_coinc']:.3f}`) yields expected 2028 net annual contract values of CAD {t_net['T040']:.2f} million at T040, CAD {t_net['T060']:.2f} million at T060, CAD {t_net['T080']:.2f} million at T080, CAD {t_net['T100']:.2f} million at T100, CAD {t_net['T120']:.2f} million at T120, and CAD {t_net['T140']:.2f} million at T140. Tier T100 maximizes expected net annual contract value by CAD {val['margin_over_T120_cad_m']:.2f} million over runner-up T120 and CAD {val['margin_over_T080_cad_m']:.2f} million over T080. Leaving out the commissioning anchoring correction overstates physical ramp headroom and flips the selection to {r_d1['call']} (CAD {r_d1['tiers'][r_d1['call']]:.2f} million vs T100 CAD {r_d1['tiers']['T100']:.2f} million); leaving out the additive scarcity crossing model depresses projected clearing margin and drops the selection to {r_d2['call']} (CAD {r_d2['tiers'][r_d2['call']]:.2f} million vs T100 CAD {r_d2['tiers']['T100']:.2f} million); and ignoring elevated-pressure standby trips understates standby curtailment penalties and pushes the selection to {r_d3['call']} (CAD {r_d3['tiers'][r_d3['call']]:.2f} million vs T100 CAD {r_d3['tiers']['T100']:.2f} million).

## Alternative Answers / Paths

Valid routes:
1. Row-level forward anchoring OLS on Bank C pilot pairs gives facility C_eff = {s1['variants_C_eff_mw']['v_fwd_row']:.2f} MW and selects T100.
2. Deming errors-in-variables forward slope or forward OLS with free intercept on Bank C gives facility C_eff = {s1['variants_C_eff_mw']['v_eiv_deming']:.2f} to {s1['variants_C_eff_mw']['v_fwd_int']:.2f} MW and selects T100.
3. Fitting separate per-tranche additive CAD/MWh crossing regressions gives R_net = {s2['variants_R_net']['v_per_tranche_add']:.1f} CAD k/MW-yr and selects T100.
4. Huber-weighted additive crossing regression or 25 MW non-parametric reserve-margin bin averages give R_net = {s2['variants_R_net']['v_huber_add']:.1f} to {s2['variants_R_net']['v_bin_10mw']:.1f} CAD k/MW-yr and select T100.
5. Shifting the normal-pressure baseline cutoff to below 1.50 bar or tightening the elevated-pressure standby cutoff to at or above 1.90 bar gives lambda_P = {s3['variants_lam_P']['v_tight_safe_135']:.2f} to {s3['variants_lam_P']['v_high_190']:.2f} trips per thousand hours and selects T100.
6. Separating elevated-pressure standby trips jointly by pressure at or above {s3['purge_pressure_bar']:.2f} bar and duration above 32 min gives T120 standby exposure = {s3['variants_E_trip_120']['v_dur_mixture']:,.0f} MWh/yr and selects T100.

Tempting wrong approaches:
1. Taking HMI commissioning readings at face value ({s1['hurried_C_eff_mw']:.2f} MW), applying pooled 2025-2027 historical AESO spreads ({s2['hurried_R_net_cad_k_mw_yr']:.2f} CAD k/MW-yr), and using pooled DCS trip rates ({s3['hurried_E_trip_120_mwh_yr']:,.0f} MWh/yr at T120) selects {r_hur['call']} (CAD {r_hur['tiers'][r_hur['call']]:.2f} million vs T100 CAD {r_hur['tiers']['T100']:.2f} million); ruled out by the {s1['k_hat']:.3f} Bank C anchoring slope and {s1['z_shift_a']:.1f}/{s1['z_shift_b']:.1f} sigma legacy shift, the +{s2['est_jump_cad_mwh']:.2f} CAD/MWh scarcity jump below {s2['crossing_threshold_mw']:.0f} MW, and the {s3['high_to_safe_rate_ratio']:.1f}x Process Historian trip jump at or above {s3['purge_pressure_bar']:.2f} bar.
2. Fitting pilot-trained inverse OLS for commissioning ({s1['rigorous_C_eff_mw']:.2f} MW), multiplicative log(spread) crossing OLS with Duan smearing ({s2['rigorous_R_net_cad_k_mw_yr']:.2f} CAD k/MW-yr), and a SCADA-only grid THD and ambient temperature trip regression ({s3['rigorous_E_trip_120_mwh_yr']:,.0f} MWh/yr at T120) selects {r_rig['call']} (CAD {r_rig['tiers'][r_rig['call']]:.2f} million vs T100 CAD {r_rig['tiers']['T100']:.2f} million); ruled out by pilot errors-in-variables reliability attenuation ({s1['pilot_reliability']:.2f}) under legacy Bank A/B prior shift, the {s2['log_q_ratio']:.2f}x cross-quartile log-jump collapse vs {s2['cad_q_spread']:.2f} CAD/MWh additive stability, and the Process Historian normal-pressure invariance ({s3['rate_below_12bar']:.1f} vs {s3['rate_12_to_18bar']:.1f} trips per thousand hours) against the {s3['rate_high_bar']:.1f} trips per thousand hours elevated-pressure surge.
"""
    path = os.path.join(TASK_DIR, "submission.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(md.lstrip("\n"))
    return path


def build_goldens(out_root: str | None = None):
    global TASK_DIR, GOLDEN_DIR
    orig_task, orig_golden = TASK_DIR, GOLDEN_DIR
    if out_root is not None:
        TASK_DIR = os.path.abspath(out_root)
        GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
    try:
        os.makedirs(GOLDEN_DIR, exist_ok=True)
        for fn in os.listdir(GOLDEN_DIR):
            fp = os.path.join(GOLDEN_DIR, fn)
            if os.path.isfile(fp):
                os.remove(fp)

        fig = _load_figures()
        _write_bid_json(fig)
        _write_sizing_xlsx(fig)
        _write_golden_pipeline()

        fallback_mtimes = {
            "bow_valley_2028_ffr_bid.json": dt.datetime(2028, 1, 12, 16, 4, 18, tzinfo=UTC),
            "bow_valley_2028_ffr_pipeline.py": dt.datetime(2028, 1, 12, 16, 11, 42, tzinfo=UTC),
        }
        postprocess.own_mtimes(GOLDEN_DIR, fallback_mtimes)

        zip_path = os.path.join(TASK_DIR, "golden.zip")
        postprocess.zip_folder(GOLDEN_DIR, zip_path, zone="America/Edmonton")
        sub_path = _write_submission_md(fig)
        return zip_path, sub_path
    finally:
        TASK_DIR, GOLDEN_DIR = orig_task, orig_golden


if __name__ == "__main__":
    zp, sp = build_goldens()
    print(f"Built golden deliverables, {zp}, and {sp}")
    for fn in sorted(os.listdir(GOLDEN_DIR)):
        print(f"  - {fn} ({os.path.getsize(os.path.join(GOLDEN_DIR, fn)):,} bytes)")
