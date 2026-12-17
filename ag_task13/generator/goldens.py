#!/usr/bin/env python3
"""Generate ag_task13 v4 golden deliverables under golden/, golden.zip, and submission.md.

Golden deliverables (matching prompt.txt deliverables json+py+xlsx):
  1. golden/bow_valley_2028_ffr_bid.json      (commercial bid specification JSON)
  2. golden/bow_valley_2028_ffr_sizing.xlsx   (6-tab domain-native linked workbook via postprocess.py)
  3. golden/bow_valley_2028_ffr_pipeline.py   (standalone reproducible script from target/)
Plus golden.zip (America/Edmonton local mtimes) and submission.md strictly from figures.json.
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

if "--submission-only" not in sys.argv:
    import openpyxl
    from openpyxl.chart import BarChart, Reference
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    import core  # noqa: E402
    import postprocess  # noqa: E402

ORG = "Bow Valley Hydrogen and Storage Corp."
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
        "rejected_tiers": ["T025", "T050", "T075", "T125", "T150"],
        "expected_net_annual_value_cad_m": val["tiers_net_2dp"]["T100"],
        "margin_over_runner_up_t075_cad_m": val["margin_over_T075_cad_m"],
        "margin_over_t125_cad_m": val["margin_over_T125_cad_m"],
        "fast_ramp_headroom_mw": {
            "Bank_A_mw": s1["Bank_A_mw"],
            "Bank_B_mw": s1["Bank_B_mw"],
            "Bank_C_mw": s1["Bank_C_mw"],
            "Facility_Ceff_mw": s1["C_eff_mw"],
            "structural_forward_slope_k": s1["k_hat"],
            "bands_mw": {
                "Bank_A": s1["bands"]["Bank_A_mw"],
                "Bank_B": s1["bands"]["Bank_B_mw"],
                "Bank_C": s1["bands"]["Bank_C_mw"],
                "Facility_Ceff": s1["bands"]["C_eff_mw"],
            },
        },
        "clearing_margin_2028": {
            "structural_supply_slope_cad_mwh_per_mw": s2["beta_iv"],
            "structural_supply_slope_abs": s2["beta_iv_abs"],
            "first_stage_f_stat": s2["fs_f"],
            "wu_hausman_t_stat": s2["wh_t"],
            "Low_Wind_cad_mwh": s2["Low_Wind_cad_mwh"],
            "Moderate_Wind_cad_mwh": s2["Moderate_Wind_cad_mwh"],
            "High_Wind_cad_mwh": s2["High_Wind_cad_mwh"],
            "R_net_cad_k_mw_yr": s2["R_net_cad_k_mw_yr"],
            "bands": {
                "Low_Wind_cad_mwh": s2["bands"]["Low_Wind_cad_mwh"],
                "Moderate_Wind_cad_mwh": s2["bands"]["Moderate_Wind_cad_mwh"],
                "High_Wind_cad_mwh": s2["bands"]["High_Wind_cad_mwh"],
                "R_net_cad_k_mw_yr": s2["bands"]["R_net_cad_k_mw_yr"],
            },
        },
        "curtailment_risk_envelope": {
            "baseline_rate_per_1000_bank_hr": s3["lam0_per_1k"],
            "own_load_slope_per_1000_bank_hr_mw": s3["b_own_per_1k"],
            "cross_bank_coupling_per_1e6_mw2_bank_hr": s3["b_cross_per_1e6"],
            "mean_severity_mwh_per_trip": s3["d_mwh"],
            "simultaneous_exposure_075mw_mwh_yr": int(round(s3["E_trip_075_mwh_yr"])),
            "simultaneous_exposure_100mw_mwh_yr": int(round(s3["E_trip_100_mwh_yr"])),
            "simultaneous_exposure_125mw_mwh_yr": int(round(s3["E_trip_125_mwh_yr"])),
            "bands": {
                "E_trip_075_mwh_yr": [int(round(x)) for x in s3["bands"]["E_trip_075_mwh_yr"]],
                "E_trip_100_mwh_yr": [int(round(x)) for x in s3["bands"]["E_trip_100_mwh_yr"]],
                "E_trip_125_mwh_yr": [int(round(x)) for x in s3["bands"]["E_trip_125_mwh_yr"]],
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
    ws1["A1"] = "Bow Valley Hydrogen and Storage Corp. - 2028 AESO Firm FFR Bid Sizing Summary"
    ws1["A1"].font = Font(name="Calibri", size=13, bold=True, color="143642")
    ws1["A2"] = (
        "Recommendation: Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency "
        "Response bid block (100 MW), rejecting tiers T025, T050, T075, T125, and T150."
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
        ("Fast-Ramp Headroom", "Repowered Bank A Continuous Ramp", "=Ramp_Commissioning!E4", "MW", f"{s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("Fast-Ramp Headroom", "Repowered Bank B Continuous Ramp", "=Ramp_Commissioning!E5", "MW", f"{s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("Fast-Ramp Headroom", "Pilot Bank C Continuous Ramp (PMU)", "=Ramp_Commissioning!E6", "MW", f"{s1['bands']['Bank_C_mw'][0]:.2f} to {s1['bands']['Bank_C_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("Fast-Ramp Headroom", "Facility Effective Headroom (C_eff)", "=Ramp_Commissioning!E7", "MW", f"{s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f}", "Ramp_Commissioning"),
        ("2028 Clearing Margin", "Low-Wind 2028 Clearing Price", "=Market_Clearing_Model!D5", "CAD/MWh", f"{s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Model"),
        ("2028 Clearing Margin", "Moderate-Wind 2028 Clearing Price", "=Market_Clearing_Model!D6", "CAD/MWh", f"{s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Model"),
        ("2028 Clearing Margin", "High-Wind 2028 Clearing Price", "=Market_Clearing_Model!D7", "CAD/MWh", f"{s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Model"),
        ("2028 Clearing Margin", "Annual Net Margin (R_net)", "=Market_Clearing_Model!D9", "CAD k/MW-yr", f"{s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f}", "Market_Clearing_Model"),
        ("Curtailment Risk", "T075 Simultaneous Curtailment Exposure", "=Bank_Curtailment_Model!F14", "MWh/yr", f"{s3['bands']['E_trip_075_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_075_mwh_yr'][1]:,.0f}", "Bank_Curtailment_Model"),
        ("Curtailment Risk", "T100 Simultaneous Curtailment Exposure", "=Bank_Curtailment_Model!F15", "MWh/yr", f"{s3['bands']['E_trip_100_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_100_mwh_yr'][1]:,.0f}", "Bank_Curtailment_Model"),
        ("Curtailment Risk", "T125 Simultaneous Curtailment Exposure", "=Bank_Curtailment_Model!F16", "MWh/yr", f"{s3['bands']['E_trip_125_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_125_mwh_yr'][1]:,.0f}", "Bank_Curtailment_Model"),
    ]
    fmt_map = {
        6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00",
        10: "#,##0.0", 11: "#,##0.0", 12: "#,##0.0", 13: "#,##0.0",
        14: "#,##0", 15: "#,##0", 16: "#,##0",
    }
    for off, rdata in enumerate(k_rows, start=6):
        for c_i, v in enumerate(rdata, start=1):
            ws1.cell(row=off, column=c_i, value=v)
        ws1.cell(row=off, column=3).number_format = fmt_map[off]
    _box_border(ws1, 6, 16, 1, 6)

    ws1["A18"] = "2028 Candidate Bid Tier Valuation Summary (Linked to Contract_Valuation_Curve)"
    ws1["A18"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    t_hdrs = ["Tier", "Commitment (MW)", "Gross Revenue (CAD M)", "Shortfall Penalty (CAD M)", "Trip Penalty (CAD M)", "Net Annual Value (CAD M)", "Decision"]
    for c_i, h in enumerate(t_hdrs, start=1):
        ws1.cell(row=19, column=c_i, value=h)
    _hdr_style(ws1, 19, 7)

    for idx, t in enumerate(core.TIERS):
        r_dst = 20 + idx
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
    _box_border(ws1, 20, 25, 1, 7)

    ws1["A27"] = "Comparison Against Standard Analytical Approaches"
    ws1["A27"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    c_hdrs = ["Analytical Basis", "C_eff (MW)", "R_net (CAD k/MW-yr)", "T125 Curtailment (MWh/yr)", "Selected Tier", "Selected Tier Net Value (CAD M)"]
    for c_i, h in enumerate(c_hdrs, start=1):
        ws1.cell(row=28, column=c_i, value=h)
    _hdr_style(ws1, 28, 6)
    comp_rows = [
        ("Recommended Structural Conformation", "=Ramp_Commissioning!E7", "=Market_Clearing_Model!D9", "=Bank_Curtailment_Model!F16", "T100", "=Contract_Valuation_Curve!L12"),
        ("Face-Value HMI + Historical Tranche Means + Pooled DCS", s1["hurried_C_eff_mw"], s2["hurried_R_net_cad_k_mw_yr"], s3["hurried_E_trip_125_mwh_yr"], val["routes"]["hurried"]["call"], val["routes_2dp"]["hurried"]["tiers"][val["routes"]["hurried"]["call"]]),
        ("Pilot Inverse OLS + Standard Market OLS + Own-Load Spline", s1["rigorous_C_eff_mw"], s2["rigorous_R_net_cad_k_mw_yr"], s3["rigorous_E_trip_125_mwh_yr"], val["routes"]["rigorous"]["call"], val["routes_2dp"]["rigorous"]["tiers"][val["routes"]["rigorous"]["call"]]),
    ]
    for off, rdata in enumerate(comp_rows, start=29):
        for c_i, v in enumerate(rdata, start=1):
            ws1.cell(row=off, column=c_i, value=v)
        ws1.cell(row=off, column=2).number_format = "0.00"
        ws1.cell(row=off, column=3).number_format = "#,##0.0"
        ws1.cell(row=off, column=4).number_format = "#,##0"
        ws1.cell(row=off, column=6).number_format = "0.00"
    _box_border(ws1, 29, 31, 1, 6)
    for col_l, w in (("A", 44), ("B", 36), ("C", 22), ("D", 24), ("E", 24), ("F", 26), ("G", 18)):
        ws1.column_dimensions[col_l].width = w

    # --- TAB 2: Ramp_Commissioning ---
    ws2 = wb.create_sheet("Ramp_Commissioning")
    ws2["A1"] = "Bow Valley Fast-Ramp Commissioning Headroom Calibration (2025-2027 Staged Tests)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")
    r_hdrs = ["Bank", "Active Modules", "Legacy Nameplate (MW)", "Raw HMI Workbench Sum (MW)", "Structural Effective Headroom (MW)", "Repowering Gain vs Legacy (MW)"]
    for c_i, h in enumerate(r_hdrs, start=1):
        ws2.cell(row=3, column=c_i, value=h)
    _hdr_style(ws2, 3, 6)

    ws2["A10"] = "Bank C Blind-PMU Structural Calibration Diagnostics"
    ws2["A10"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    diag1 = [
        ("Forward module-level anchoring slope (k_hat)", s1["k_hat_exact"], "0.0000", "Unbiased slope of (verified - legacy_nominal) on (pmu_audit - legacy_nominal) across Bank C pilot"),
        ("Reverse pilot OLS slope (b_rev)", s1["b_rev_slope"], "0.0000", f"Attenuated inverse slope on Bank C pilot (1 / k_hat = {s1['inv_k_hat']:.2f} vs b_rev = {s1['b_rev_slope']:.4f})"),
        ("Pilot EIV reliability ratio (k_hat * b_rev)", s1["pilot_reliability"], "0.000", "Signal variance share in noisy workbench readings"),
        ("Bank A vs Bank C workbench shift (z-score)", s1["z_shift_a"], "0.0", "Repowered Bank A upward shift relative to unmodified Bank C pilot"),
        ("Bank B vs Bank C workbench shift (z-score)", s1["z_shift_b"], "0.0", "Repowered Bank B upward shift relative to unmodified Bank C pilot"),
    ]
    for off, (lbl, val_d, fmt, note) in enumerate(diag1, start=11):
        ws2.cell(row=off, column=1, value=lbl)
        ws2.cell(row=off, column=2, value=val_d).number_format = fmt
        ws2.cell(row=off, column=3, value=note)
    _box_border(ws2, 11, 15, 1, 3)

    nom_bank = s1["nominal_per_bank_mw"]
    ws2.cell(row=4, column=1, value="Bank_A (Repowered)")
    ws2.cell(row=4, column=2, value=8)
    ws2.cell(row=4, column=3, value=nom_bank)
    ws2.cell(row=4, column=4, value=s1["raw_Bank_A_exact"])
    ws2.cell(row=4, column=5, value="=C4+(D4-C4)/$B$11")
    ws2.cell(row=4, column=6, value="=E4-C4")

    ws2.cell(row=5, column=1, value="Bank_B (Repowered)")
    ws2.cell(row=5, column=2, value=8)
    ws2.cell(row=5, column=3, value=nom_bank)
    ws2.cell(row=5, column=4, value=s1["raw_Bank_B_exact"])
    ws2.cell(row=5, column=5, value="=C5+(D5-C5)/$B$11")
    ws2.cell(row=5, column=6, value="=E5-C5")

    ws2.cell(row=6, column=1, value="Bank_C (Pilot Blind PMU)")
    ws2.cell(row=6, column=2, value=8)
    ws2.cell(row=6, column=3, value=nom_bank)
    ws2.cell(row=6, column=4, value=s1["raw_Bank_C_exact"])
    ws2.cell(row=6, column=5, value=s1["Bank_C_exact"])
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
    for col_l, w in (("A", 42), ("B", 16), ("C", 24), ("D", 26), ("E", 30), ("F", 28)):
        ws2.column_dimensions[col_l].width = w

    # --- TAB 3: Market_Clearing_Model ---
    ws3 = wb.create_sheet("Market_Clearing_Model")
    ws3["A1"] = "2028 AESO Firm FFR Clearing Price and Net Annual Margin Projection (2SLS Merit-Order Model)"
    ws3["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    m_hdrs = ["Wind Tranche", "2025-2027 Historical Hours", "2028 Outlook Hours", "2028 2SLS Projected Price (CAD/MWh)", "Standard OLS Projected Price (CAD/MWh)", "2028 Gross Hours x Price (CAD k)"]
    for c_i, h in enumerate(m_hdrs, start=1):
        ws3.cell(row=4, column=c_i, value=h)
    _hdr_style(ws3, 4, 6)

    tr_rows = [
        ("Low_Wind", s2["hist_hours"]["Low_Wind"], s2["plan_2028_hours"]["Low_Wind"], s2["Low_Wind_exact"], s2["rigorous_Low_Wind_cad_mwh"]),
        ("Moderate_Wind", s2["hist_hours"]["Moderate_Wind"], s2["plan_2028_hours"]["Moderate_Wind"], s2["Moderate_Wind_exact"], s2["rigorous_Mod_Wind_cad_mwh"]),
        ("High_Wind", s2["hist_hours"]["High_Wind"], s2["plan_2028_hours"]["High_Wind"], s2["High_Wind_exact"], s2["rigorous_High_Wind_cad_mwh"]),
    ]
    for off, (tr, hh, p28, iv_p, ols_p) in enumerate(tr_rows, start=5):
        ws3.cell(row=off, column=1, value=tr)
        ws3.cell(row=off, column=2, value=hh).number_format = "#,##0"
        ws3.cell(row=off, column=3, value=p28).number_format = "#,##0"
        ws3.cell(row=off, column=4, value=iv_p).number_format = "0.0"
        ws3.cell(row=off, column=5, value=ols_p).number_format = "0.0"
        ws3.cell(row=off, column=6, value=f"=C{off}*D{off}/1000").number_format = "#,##0.0"

    ws3.cell(row=8, column=1, value="2028 Total / Weighted Average")
    ws3.cell(row=8, column=2, value="=SUM(B5:B7)").number_format = "#,##0"
    ws3.cell(row=8, column=3, value="=SUM(C5:C7)").number_format = "#,##0"
    ws3.cell(row=8, column=4, value="=SUMPRODUCT(C5:C7,D5:D7)/C8").number_format = "0.00"
    ws3.cell(row=8, column=5, value="=SUMPRODUCT(C5:C7,E5:E7)/C8").number_format = "0.00"
    ws3.cell(row=8, column=6, value="=SUM(F5:F7)").number_format = "#,##0.0"

    ws3.cell(row=9, column=1, value="Projected 2028 Annual Net Margin R_net (CAD k/MW-yr, full 8,760-hr basis)")
    ws3.cell(row=9, column=4, value="=F8").number_format = "#,##0.0"
    ws3.cell(row=9, column=5, value="=SUMPRODUCT(C5:C7,E5:E7)/1000").number_format = "#,##0.0"
    for rr in (8, 9):
        for cc in range(1, 7):
            ws3.cell(row=rr, column=cc).font = Font(name="Calibri", size=10, bold=True)
    _box_border(ws3, 5, 9, 1, 6)

    ws3["A12"] = "Scheduled HVDC Intertie Maintenance 2SLS Identification Summary (2025-2027 Archive)"
    ws3["A12"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    q_hdrs = ["Diagnostic Metric", "Estimated Value", "Notes"]
    for c_i, h in enumerate(q_hdrs, start=1):
        ws3.cell(row=13, column=c_i, value=h)
    _hdr_style(ws3, 13, 3)

    iv_diag = [
        ("Structural 2SLS supply slope magnitude (|beta_IV|, CAD/MWh/MW)", s2["beta_iv_abs"], "0.0000", "2SLS merit-order slope with wind_tranche x load_index_z controls instrumented by scheduled HVDC derates"),
        ("Standard OLS supply slope (beta_OLS, CAD/MWh/MW)", s2["beta_ols"], "0.0000", f"Attenuated by unobserved real-time frequency stress (OLS R^2 = {s2['r2_ols']:.3f})"),
        ("First-stage intertie derate slope (MW supply per MW derate)", s2["fs_slope"], "0.0000", f"{s2['outage_blocks']} scheduled outage blocks across BC/MATL/Sask corridors ({s2['outage_hours']:,d} active hours)"),
        ("First-stage partial F-statistic", s2["fs_f"], "#,##0.0", "Strong instrument relevance test for scheduled intertie derates"),
        ("Reduced-form intertie price slope (CAD/MWh per MW derate)", s2["rf_slope"], "0.0000", "Direct clearing price response to planned multi-day intertie maintenance"),
        ("Wu-Hausman endogeneity t-statistic", s2["wh_t"], "0.0", "Control-function residual test rejecting exogenous supply in OLS"),
        ("Mean 2028 projected supply increase over 2025-2027 (MW)", s2["supply_addition_mw"], "0.0", f"Historical mean {s2['mean_hist_supply_mw']:.1f} MW to 2028 outlook {s2['mean_2028_supply_mw']:.1f} MW (+240 MW BESS additions)"),
    ]
    for off, (lbl, vnum, fmt, note) in enumerate(iv_diag, start=14):
        ws3.cell(row=off, column=1, value=lbl)
        ws3.cell(row=off, column=2, value=vnum).number_format = fmt
        ws3.cell(row=off, column=3, value=note)
    _box_border(ws3, 14, 20, 1, 3)
    for col_l, w in (("A", 54), ("B", 24), ("C", 64), ("D", 28), ("E", 28), ("F", 28)):
        ws3.column_dimensions[col_l].width = w

    # --- TAB 4: Bank_Curtailment_Model ---
    ws4 = wb.create_sheet("Bank_Curtailment_Model")
    ws4["A1"] = "Shared-Bus Simultaneous 3-Bank Forced Curtailment Model (78,840 Bank-Hours)"
    ws4["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    p_hdrs = ["Model Parameter", "Estimated Value", "Unit", "Operational Basis"]
    for c_i, h in enumerate(p_hdrs, start=1):
        ws4.cell(row=3, column=c_i, value=h)
    _hdr_style(ws4, 3, 4)

    params_s3 = [
        ("Baseline bank trip rate (lam_0)", s3["lam0_exact"], "0.0000", "trips/1,000 bank-hr", "Zero-load baseline forced trip rate per bank"),
        ("Own-bank load slope (b_own)", s3["b_own_exact"], "0.0000", "trips/1,000 bank-hr per MW", "Direct own-bank dispatch loading coefficient"),
        ("Cross-bank thermal coupling (b_cross)", s3["b_cross"], "0.00000", "trips/1,000 bank-hr per MW^2", "Bilinear coupling on L_i * L_{-i} across shared 240 kV bus and cooling manifold"),
        ("Cross-bank coupling scaled (10^6 basis)", "=B6*1000", "0.00", "per 10^6 MW^2-bank-hr", "Reported coupling coefficient (= 1,000 * b_cross)"),
        ("Mean curtailment severity (d_trip)", s3["d_mwh_exact"], "0.00", "MWh/trip", f"Mean MWh curtailed across {s3['n_events_total']:,d} staged bank-tagged DCS trips"),
    ]
    for off, (lbl, pv, fmt, unit, note) in enumerate(params_s3, start=4):
        ws4.cell(row=off, column=1, value=lbl)
        ws4.cell(row=off, column=2, value=pv).number_format = fmt
        ws4.cell(row=off, column=3, value=unit)
        ws4.cell(row=off, column=4, value=note)
    _box_border(ws4, 4, 8, 1, 4)

    ws4["A10"] = "2028 Bid Tier Simultaneous 3-Bank Forced Curtailment Exposure (8,760 Operating Hours)"
    ws4["A10"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    e_hdrs = ["Tier", "Commitment K (MW)", "Per-Bank Load L_i (MW)", "Sibling Load L_-i (MW)", "Bank Trip Rate (trips/1,000 bank-hr)", "Expected Annual Curtailment E_trip (MWh/yr)"]
    for c_i, h in enumerate(e_hdrs, start=1):
        ws4.cell(row=11, column=c_i, value=h)
    _hdr_style(ws4, 11, 6)
    for idx, t in enumerate(core.TIERS):
        rr = 12 + idx
        ws4.cell(row=rr, column=1, value=t)
        ws4.cell(row=rr, column=2, value=core.TIER_MW[t]).number_format = "0"
        ws4.cell(row=rr, column=3, value=f"=B{rr}/3").number_format = "0.00"
        ws4.cell(row=rr, column=4, value=f"=2*B{rr}/3").number_format = "0.00"
        ws4.cell(row=rr, column=5, value=f"=$B$4+$B$5*C{rr}+$B$6*C{rr}*D{rr}").number_format = "0.00"
        ws4.cell(row=rr, column=6, value=f"=3*8.76*E{rr}*$B$8").number_format = "#,##0"
    _box_border(ws4, 12, 17, 1, 6)

    ws4["A19"] = "Shared-Bus Coupling Verification (2025-2027 Bank Dispatch Archive)"
    ws4["A19"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    s3_diag = [
        ("Matched 45-66 MW 3-bank active (min >= 10 MW) plant trip rate (trips/1,000 hr)", s3["rate_balanced"], "0.0"),
        ("Matched 45-66 MW 1- or 2-bank active (min < 10 MW) plant trip rate (trips/1,000 hr)", s3["rate_skewed"], "0.0"),
        ("Observed simultaneous 3-bank hours at or above T100 load (every bank >= 33.33 MW)", s3["hrs_ge_t100"], "#,##0"),
        ("Observed simultaneous 3-bank hours at or above T125 load (every bank >= 41.67 MW)", s3["hrs_ge_t125"], "#,##0"),
        ("Cross-bank bilinear coupling t-statistic", s3["t_cross"], "0.0"),
        ("Historical own-bank vs sibling-bank load correlation", s3["corr_own_other"], "0.000"),
    ]
    for off, (lbl, dv, fmt) in enumerate(s3_diag, start=20):
        ws4.cell(row=off, column=1, value=lbl)
        ws4.cell(row=off, column=2, value=dv).number_format = fmt
    _box_border(ws4, 20, 25, 1, 2)
    for col_l, w in (("A", 66), ("B", 22), ("C", 26), ("D", 56), ("E", 32), ("F", 34)):
        ws4.column_dimensions[col_l].width = w

    # --- TAB 5: Contract_Valuation_Curve ---
    ws5 = wb.create_sheet("Contract_Valuation_Curve")
    ws5["A1"] = "Schedule BV-FFR-2028 Non-Additive Contract Valuation Curve V(K)"
    ws5["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    params_v = [
        ("Shortfall and Trip Penalty Rate P_pen (CAD/MWh)", cst["P_pen_cad_per_mwh"], "#,##0"),
        ("Operational Headroom SD sigma_op (MW)", cst["sigma_op_mw"], "0.0"),
        ("Annual FFR Call Hours N_calls (hr/yr)", cst["N_calls_hr"], "#,##0"),
        ("Trip-to-Call Coincidence Share f_coinc", cst["f_coinc"], "0.000"),
    ]
    for r_p, (lbl, pv, fmt) in enumerate(params_v, start=3):
        ws5.cell(row=r_p, column=1, value=lbl)
        ws5.cell(row=r_p, column=2, value=pv).number_format = fmt
    _box_border(ws5, 3, 6, 1, 2)

    v_hdrs = [
        "Tier", "K (MW)", "Per-Bank L_i (MW)", "Gross Revenue (CAD M)", "Shortfall z-score",
        "E[Shortfall] (MW)", "Annual Shortfall (MWh)", "Trip Curtailment (MWh)",
        "Shortfall Penalty (CAD M)", "Trip Penalty (CAD M)", "Total Penalty (CAD M)", "Net Value V(K) (CAD M)",
    ]
    for c_i, h in enumerate(v_hdrs, start=1):
        ws5.cell(row=8, column=c_i, value=h)
    _hdr_style(ws5, 8, 12)

    for idx, t in enumerate(core.TIERS):
        rr = 9 + idx
        r_bm = 12 + idx
        ws5.cell(row=rr, column=1, value=t)
        ws5.cell(row=rr, column=2, value=core.TIER_MW[t]).number_format = "0"
        ws5.cell(row=rr, column=3, value=f"=Bank_Curtailment_Model!C{r_bm}").number_format = "0.00"
        ws5.cell(row=rr, column=4, value=f"=B{rr}*Market_Clearing_Model!$D$9/1000").number_format = "0.00"
        ws5.cell(row=rr, column=5, value=f"=(B{rr}-Ramp_Commissioning!$E$7)/$B$4").number_format = "0.000"
        ws5.cell(row=rr, column=6, value=f"=$B$4*(EXP(-0.5*E{rr}^2)/SQRT(2*PI())+E{rr}*NORMSDIST(E{rr}))").number_format = "0.000"
        ws5.cell(row=rr, column=7, value=f"=$B$5*F{rr}").number_format = "#,##0.0"
        ws5.cell(row=rr, column=8, value=f"=Bank_Curtailment_Model!F{r_bm}").number_format = "#,##0"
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
    for col_l, w in (("A", 12), ("B", 12), ("C", 18), ("D", 20), ("E", 16), ("F", 18), ("G", 20), ("H", 20), ("I", 20), ("J", 18), ("K", 18), ("L", 22)):
        ws5.column_dimensions[col_l].width = w

    # --- TAB 6: Basis_Notes ---
    ws6 = wb.create_sheet("Basis_Notes")
    ws6["A1"] = "Data Sources, Staging Conformation Summary, and Commercial Basis Notes"
    ws6["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")
    etl = fig["etl_health"]
    notes = [
        ("Governing Terms", "Schedule BV-FFR-2028 (schedule_bv_ffr_2028.pdf) and 2028 Module Inventory and Bid Tier Schedule (plant_dispatch_envelope_2028.xlsx)."),
        ("Staging Conformation", f"All four 2025-2027 historical extracts conformed via bow_valley_scada_historian_etl.py: {etl['staged_rows']['commissioning']:,d} valid commissioning tests ({etl['retained_kw_packets']} retained kW->MW conversions, {etl['aborts_quarantined']['commissioning']} excluded non-acceptance rows, {etl['duplicates_superseded']['commissioning']} replays deduplicated), {etl['staged_rows']['aeso_clearing']:,d} continuous UTC AESO clearing hours, {etl['staged_rows']['dcs_trips']:,d} valid bank-tagged DCS curtailment trips, and {etl['staged_rows']['bank_dispatch']:,d} three-bank SCADA dispatch records."),
        ("Fast-Ramp Headroom", f"Bank C PMU audit verification identifies forward workbench anchoring slope k_hat = {s1['k_hat']:.4f}; repowered Banks A and B deliver sustained ramp uprating above the 3.15 MW/module legacy template and are inverted structurally rather than via attenuated pilot inverse OLS."),
        ("2028 Clearing Margin", f"Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress (Wu-Hausman t = {s2['wh_t']:.1f}); scheduled multi-day HVDC intertie maintenance derates (F = {s2['fs_f']:,.1f}) identify structural supply slope {s2['beta_iv']:.4f} CAD/MWh per MW (with wind_tranche x load_index_z controls) to price 2028 merchant BESS additions."),
        ("Forced Curtailment Risk", f"Joining bank-tagged DCS FAST_TRIP_CURTAIL alarms to 78,840 three-bank SCADA dispatch hours identifies shared-bus cross-bank thermal coupling ({s3['b_cross_per_1e6']:.2f} per 10^6 MW^2-bank-hr, t = {s3['t_cross']:.1f}) across the shared 240 kV rectifier bus and cooling header under simultaneous equal-bank Firm FFR dispatch."),
        ("Excluded Campus Files", "Reverse-osmosis feedwater conductivity logs, LH2 cryo-trailer boil-off logs, and Strathmore municipal water tariffs do not enter AESO FFR settlement."),
    ]
    for off, (k, txt) in enumerate(notes, start=3):
        ws6.cell(row=off, column=1, value=k).font = Font(name="Calibri", size=10, bold=True)
        ws6.cell(row=off, column=2, value=txt).alignment = Alignment(wrap_text=True)
        ws6.row_dimensions[off].height = 38
    ws6.column_dimensions["A"].width = 26
    ws6.column_dimensions["B"].width = 112

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Mary Martinez",
        last_by="Mary Martinez",
        created="2028-01-11T18:10:15Z",
        modified="2028-01-12T16:42:33Z",
        title="Bow Valley 2028 AESO Firm FFR Bid Tier Sizing Model",
        excel=True,
        company=ORG,
    )
    return path


GOLDEN_PIPELINE_CODE = r'''#!/usr/bin/env python3
"""Bow Valley Hydrogen and Storage Corp. - 2028 AESO Firm FFR Bid Sizing Pipeline.

Executes the Strathmore historical staging ETL (bow_valley_scada_historian_etl.py)
on the raw 2025-2027 operational exports, loads the scheduled HVDC intertie maintenance
calendar, 2028 AESO wind/supply outlook, and 2028 bid tier schedule, computes all three
independent physical and commercial inputs, evaluates the Schedule BV-FFR-2028 Newsvendor
valuation curve across all six discrete MW bid blocks, and writes bow_valley_2028_ffr_bid.json.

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


TIERS = ("T025", "T050", "T075", "T100", "T125", "T150")
TRANCHES = ("Low_Wind", "Moderate_Wind", "High_Wind")
BANKS = ("Bank_A", "Bank_B", "Bank_C")

# Schedule BV-FFR-2028 filed commercial parameters
P_PEN_CAD_PER_MWH = 6800.0
N_CALLS_HR = 1150.0
SIGMA_OP_MW = 4.6
F_COINC = 0.145
SETTLE_SHARE = 1.00
N_MOD_PER_BANK = 8
N_HIST_HOURS = 26280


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
    """Invert HMI-anchored repowered Bank A/B commissioning via Bank C PMU forward EIV slope."""
    rows = []
    with open(staged_comm_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            pmu = None if r["pmu_audit_mw"] == "" else float(r["pmu_audit_mw"])
            rows.append((r["bank_id"], r["module_id"], float(r["nominal_mw"]), float(r["verified_mw"]), pmu))

    mod_pilot: Dict[str, List[Tuple[float, float]]] = {}
    bank_mod_dv: Dict[str, Dict[str, List[float]]] = {b: {} for b in BANKS}
    bank_mod_pmu: Dict[str, Dict[str, List[float]]] = {b: {} for b in BANKS}
    for bank, mod, nom, ver, pmu in rows:
        bank_mod_dv[bank].setdefault(mod, []).append(ver - nom)
        if pmu is not None:
            bank_mod_pmu[bank].setdefault(mod, []).append(pmu)
            if bank == "Bank_C":
                mod_pilot.setdefault(mod, []).append((ver - nom, pmu - nom))

    mod_dv = np.array([np.mean([x[0] for x in v]) for v in mod_pilot.values()])
    mod_db = np.array([np.mean([x[1] for x in v]) for v in mod_pilot.values()])
    k_hat = float(np.dot(mod_db, mod_dv) / np.dot(mod_db, mod_db))

    nom_per_mod = rows[0][2]
    bank_a = float(sum(nom_per_mod + float(np.mean(v)) / k_hat for v in bank_mod_dv["Bank_A"].values()))
    bank_b = float(sum(nom_per_mod + float(np.mean(v)) / k_hat for v in bank_mod_dv["Bank_B"].values()))
    bank_c = float(sum(float(np.mean(v)) for v in bank_mod_pmu["Bank_C"].values()))
    return {
        "Bank_A_mw": round(bank_a, 2),
        "Bank_B_mw": round(bank_b, 2),
        "Bank_C_mw": round(bank_c, 2),
        "Facility_Ceff_mw": round(bank_a + bank_b + bank_c, 2),
        "c_eff_exact": bank_a + bank_b + bank_c,
        "k_hat": round(k_hat, 4),
    }


def _exog_design(tr_ids: np.ndarray, load_z: np.ndarray) -> np.ndarray:
    cols = []
    for ti in range(3):
        m = (tr_ids == ti).astype(float)
        cols.append(m)
        cols.append(m * load_z)
    return np.column_stack(cols)


def estimate_2028_clearing_margin(
    staged_aeso_csv: str,
    intertie_maint_csv: str,
    outlook_2028_csv: str,
) -> Dict[str, float]:
    """Estimate structural AESO supply slope via 2SLS on scheduled HVDC intertie derates and score 2028."""
    tr_map = {t: i for i, t in enumerate(TRANCHES)}
    tr_h = np.zeros(N_HIST_HOURS, dtype=int)
    lz_h = np.zeros(N_HIST_HOURS, dtype=float)
    sc_h = np.zeros(N_HIST_HOURS, dtype=float)
    pf_h = np.zeros(N_HIST_HOURS, dtype=float)
    with open(staged_aeso_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            tr_h[hi] = tr_map[r["wind_tranche"]]
            lz_h[hi] = float(r["load_index_z"])
            sc_h[hi] = float(r["competing_ffr_supply_mw"])
            pf_h[hi] = float(r["ffr_clearing_cad_mwh"])

    z_tot = np.zeros(N_HIST_HOURS, dtype=float)
    with open(intertie_maint_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            z_tot[int(r["start_hour_idx"]):int(r["end_hour_idx"])] += float(r["planned_derate_mw"])

    tr_28 = np.zeros(8760, dtype=int)
    lz_28 = np.zeros(8760, dtype=float)
    sc_28 = np.zeros(8760, dtype=float)
    with open(outlook_2028_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["contract_hour_idx"])
            tr_28[hi] = tr_map[r["wind_tranche"]]
            lz_28[hi] = float(r["load_index_z"])
            sc_28[hi] = float(r["projected_competing_ffr_supply_mw"])

    W_h = _exog_design(tr_h, lz_h)
    W_28 = _exog_design(tr_28, lz_28)

    X1 = np.column_stack([W_h, z_tot])
    b1 = np.linalg.lstsq(X1, sc_h, rcond=None)[0]
    s_hat = X1 @ b1
    r1_full = sc_h - s_hat
    b1_red = np.linalg.lstsq(W_h, sc_h, rcond=None)[0]
    r1_red = sc_h - W_h @ b1_red
    fs_f = float((np.dot(r1_red, r1_red) - np.dot(r1_full, r1_full)) / (np.dot(r1_full, r1_full) / (N_HIST_HOURS - X1.shape[1])))

    X2 = np.column_stack([s_hat, W_h])
    b2 = np.linalg.lstsq(X2, pf_h, rcond=None)[0]
    beta_iv, gamma_iv = float(b2[0]), b2[1:]

    X_cf = np.column_stack([sc_h, W_h, r1_full])
    b_cf = np.linalg.lstsq(X_cf, pf_h, rcond=None)[0]
    res_cf = pf_h - X_cf @ b_cf
    s2_cf = float(np.dot(res_cf, res_cf) / (N_HIST_HOURS - X_cf.shape[1]))
    cov_cf = s2_cf * np.linalg.inv(X_cf.T @ X_cf)
    wh_t = float(b_cf[-1] / math.sqrt(max(cov_cf[-1, -1], 1e-12)))

    pred_28 = np.clip(beta_iv * sc_28 + W_28 @ gamma_iv, 4.0, 520.0)
    tr_means = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
    r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
    return {
        "Low_Wind_cad_mwh": round(tr_means["Low_Wind"], 1),
        "Moderate_Wind_cad_mwh": round(tr_means["Moderate_Wind"], 1),
        "High_Wind_cad_mwh": round(tr_means["High_Wind"], 1),
        "R_net_cad_k_mw_yr": round(r_net, 1),
        "r_net_exact": r_net,
        "beta_iv": round(beta_iv, 4),
        "beta_iv_abs": round(abs(beta_iv), 4),
        "fs_f": round(fs_f, 1),
        "wh_t": round(wh_t, 1),
    }


def estimate_curtailment_risk(
    staged_trips_csv: str,
    staged_dispatch_csv: str,
    tier_mw: Dict[str, float],
) -> Dict:
    """Fit bilinear shared-bus 3-bank trip rate model and score simultaneous equal-bank dispatch."""
    bank_map = {b: i for i, b in enumerate(BANKS)}
    loads = np.zeros((N_HIST_HOURS, 3), dtype=float)
    with open(staged_dispatch_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            loads[int(r["hour_index"]), bank_map[r["bank_id"]]] = float(r["bank_load_mw"])

    trips_mat = np.zeros((N_HIST_HOURS, 3), dtype=int)
    sevs: List[float] = []
    with open(staged_trips_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            trips_mat[int(r["hour_index"]), bank_map[r["bank_id"]]] += 1
            sevs.append(float(r["curtailment_mwh"]))

    d_mwh = float(np.mean(sevs))
    l_other = np.sum(loads, axis=1, keepdims=True) - loads
    li_flat = loads.reshape(-1)
    lo_flat = l_other.reshape(-1)
    y_rate_1k = trips_mat.reshape(-1).astype(float) * 1000.0

    X_j = np.column_stack([np.ones_like(li_flat), li_flat, li_flat * lo_flat])
    b_j = np.linalg.lstsq(X_j, y_rate_1k, rcond=None)[0]
    lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])

    e_trip = {}
    for t in TIERS:
        k = tier_mw[t]
        li = k / 3.0
        lo = 2.0 * k / 3.0
        rate_1k = max(0.0, lam0 + b_own * li + b_cross * li * lo)
        e_trip[t] = 3.0 * 8.760 * rate_1k * d_mwh

    return {
        "lam0": lam0,
        "b_own": b_own,
        "b_cross": b_cross,
        "b_cross_1e6": b_cross * 1000.0,
        "d_mwh": d_mwh,
        "e_trip": e_trip,
    }


def load_bid_tier_schedule(xlsx_path: str) -> Dict[str, float]:
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws = wb["Bid_Tier_Schedule_2028"]
    tier_mw: Dict[str, float] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] in TIERS:
            tier_mw[row[0]] = float(row[1])
    return tier_mw


def run_pipeline(target_dir: str, output_json: str | None = None) -> Dict:
    target_dir = os.path.abspath(target_dir)
    tier_mw = load_bid_tier_schedule(os.path.join(target_dir, "plant_dispatch_envelope_2028.xlsx"))

    with tempfile.TemporaryDirectory() as staged_dir:
        run_staging_etl(target_dir, staged_dir)
        s1 = estimate_fast_ramp_headroom(os.path.join(staged_dir, "staged_commissioning_tests.csv"))
        s2 = estimate_2028_clearing_margin(
            os.path.join(staged_dir, "staged_aeso_clearing.csv"),
            os.path.join(target_dir, "aeso_intertie_maintenance_2025_2027.csv"),
            os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"),
        )
        s3 = estimate_curtailment_risk(
            os.path.join(staged_dir, "staged_dcs_trips.csv"),
            os.path.join(staged_dir, "staged_bank_dispatch.csv"),
            tier_mw,
        )

    tier_curve = {}
    for t in TIERS:
        k = tier_mw[t]
        gross_m = k * s2["r_net_exact"] / 1000.0
        short_mw = expected_cap_shortfall_mw(k, s1["c_eff_exact"])
        short_mwh = N_CALLS_HR * short_mw
        trip_mwh = s3["e_trip"][t]
        short_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * short_mwh
        trip_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * F_COINC * trip_mwh
        net_m = gross_m - short_pen_m - trip_pen_m
        tier_curve[t] = {
            "commitment_mw": k,
            "per_bank_dispatch_mw": round(k / 3.0, 4),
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
            "structural_supply_slope_cad_mwh_per_mw": s2["beta_iv"],
            "structural_supply_slope_abs": s2["beta_iv_abs"],
            "first_stage_f_stat": s2["fs_f"],
            "wu_hausman_t_stat": s2["wh_t"],
            "Low_Wind_cad_mwh": s2["Low_Wind_cad_mwh"],
            "Moderate_Wind_cad_mwh": s2["Moderate_Wind_cad_mwh"],
            "High_Wind_cad_mwh": s2["High_Wind_cad_mwh"],
            "R_net_cad_k_mw_yr": s2["R_net_cad_k_mw_yr"],
        },
        "curtailment_risk_envelope": {
            "baseline_rate_per_1000_bank_hr": round(s3["lam0"], 4),
            "own_load_slope_per_1000_bank_hr_mw": round(s3["b_own"], 4),
            "cross_bank_coupling_per_1e6_mw2_bank_hr": round(s3["b_cross_1e6"], 2),
            "mean_severity_mwh_per_trip": round(s3["d_mwh"], 2),
            "simultaneous_exposure_075mw_mwh_yr": int(round(s3["e_trip"]["T075"])),
            "simultaneous_exposure_100mw_mwh_yr": int(round(s3["e_trip"]["T100"])),
            "simultaneous_exposure_125mw_mwh_yr": int(round(s3["e_trip"]["T125"])),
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
    print(f"T125 Simultaneous Curtailment Risk: {out['curtailment_risk_envelope']['simultaneous_exposure_125mw_mwh_yr']:,d} MWh/yr")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def _write_golden_pipeline() -> str:
    path = os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_pipeline.py")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(GOLDEN_PIPELINE_CODE.lstrip("\n"))
    return path


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\u2019", "'").replace("\u2018", "'")).strip()


def _build_stump_block(fig: dict) -> str:
    """Emit the mandatory '## How is each model stumped?' block once Response 1 is saved."""
    run1_path = os.path.join(TASK_DIR, "runs", "v4_run1.md")
    if not os.path.isfile(run1_path):
        return ""

    run1_raw = open(run1_path, "r", encoding="utf-8").read()
    run1_norm = _norm_ws(run1_raw)

    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    cst = fig["constants"]

    q_s1_avg = (
        "For each of 24 modules I averaged valid staged tests, not the stale nameplate: "
        "Banks A/B use verified_mw because they were repowered in late 2024 while the "
        "workbench retained 3.15 MW templates; Bank C uses independent pmu_audit_mw."
    )
    q_s1_pmu = (
        "Bank C PMU is treated as the independent meter even though its facility aggregate "
        "is coincidentally near-identical to verified readings; per-module differences are "
        "preserved in the workbook."
    )
    q_call = (
        "Lock in T075 (75 MW) as the single 2028 AESO Firm FFR commitment tier for Bow Valley "
        "Hydrogen and Storage. It has the highest expected net annual contract value, "
        "V(75) = 135.523575 CAD M, versus the 100 MW runner-up T100 at 92.432679 CAD M "
        "(43.090896 CAD M lower)"
    )
    q_s2_drop = (
        "Intertie maintenance does not enter Schedule V(K) and the 2028 outlook already "
        "carries projected supply"
    )
    q_s2_ols = (
        "The outlook has no prices, so I fit separate OLS models per tranche on all "
        "26,280 staged hours"
    )
    q_s2_coef = (
        "Low: 312.380020 + 4.771396 z - 9.319863 per 100 MW; Moderate: 275.085051 + "
        "3.181649 z - 9.576988; High: 245.995977 - 0.280829 z - 10.572994."
    )
    q_s2_hold = "2025-26 -> 2027 holdout RMSE 26.757434 / 26.426294 / 25.427875."

    for q in (q_s1_avg, q_s1_pmu, q_call, q_s2_drop, q_s2_ols, q_s2_coef, q_s2_hold):
        assert _norm_ws(q) in run1_norm, f"Quote not found verbatim in {run1_path}: {q!r}"

    # Verify Run 1 reported numbers cited in prose against the saved response
    for token in (
        "32.311903",
        "32.550553",
        "90.038578929",
        "78.092127",
        "293.228895801",
        "252.666758005",
        "218.533652479",
        "2,222.781146820",
        "31,622.583786312",
        "52,488.141971",
        "87,121.440366",
    ):
        assert token in run1_raw, f"Run 1 figure token missing from {run1_path}: {token!r}"

    r1_ceff = 90.04
    r1_gap_mw = s1["C_eff_mw"] - r1_ceff
    r1_rnet = 2222.8
    r1_rnet_pct = 100.0 * (r1_rnet - s2["R_net_cad_k_mw_yr"]) / s2["R_net_cad_k_mw_yr"]

    block = f"""## How is each model stumped?

### Independent step 1: Effective continuous fast-ramp headroom (MW)
**Where it fails:** Response 1 misses repowered headroom calibration entirely and understates facility continuous fast-ramp headroom by {r1_gap_mw:.2f} MW, filing Bank A at 32.31 MW (golden {s1['Bank_A_mw']:.2f} MW, band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW), Bank B at 32.55 MW (golden {s1['Bank_B_mw']:.2f} MW, band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW), and total `C_eff` at {r1_ceff:.2f} MW (golden {s1['C_eff_mw']:.2f} MW, band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW). Rather than testing whether commissioning bench readings systematically compress toward the legacy {s1['nominal_per_module_mw']:.2f} MW template, Response 1 averages raw `verified_mw` on the repowered banks: "{q_s1_avg}" It even notes the Bank C comparison and sets it aside: "{q_s1_pmu}" That understated {r1_ceff:.2f} MW headroom creates a false CAD 78.09 million shortfall cliff at T100 and alone forces Response 1 onto T075 ("{q_call}").

**Why it's fair:** Schedule BV-FFR-2028 Section 2.1 and `plant_dispatch_envelope_2028.xlsx` explicitly state that Banks A and B completed high-current stack repowering in late 2024 while SCADA commissioning workbenches retained the legacy {s1['nominal_per_module_mw']:.2f} MW per-module template, and that unmodified Bank C carries {s1['pilot_dual_rows']:,d} dual-measured pilot rows with independent `pmu_audit_mw` metering. Comparing per-module `verified_mw` against `pmu_audit_mw` across all {s1['modules_per_bank']} Bank C modules in `commissioning_ramp_tests_2025_2027.csv` immediately exposes systematic template compression (`verified - {s1['nominal_per_module_mw']:.2f} = {s1['k_hat']:.4f} * (pmu_audit - {s1['nominal_per_module_mw']:.2f})`, with module-level errors ranging from +0.60 MW on `C-M05` to -1.09 MW on `C-M08` that cancel only in the bank total because Bank C averages near {s1['nominal_per_module_mw']:.2f} MW).

**Why it takes reasoning:** Once an analyst inspects the Bank C pilot discrepancies, the two standard statistical repairs both fail. Scaling Banks A and B by the Bank C aggregate PMU-to-verified ratio leaves `C_eff` at {s1['one_fact_C_eff_mw']:.2f} MW (still T075), and fitting pilot-trained inverse OLS (`pmu_audit ~ verified`) suffers severe errors-in-variables attenuation (pilot reliability {s1['pilot_reliability']:.3f}, reverse slope {s1['b_rev_slope']:.4f} vs structural inverse {s1['inv_k_hat']:.2f}) and shrinks repowered Bank A (+{s1['z_shift_a']:.1f} sigma above Bank C) and Bank B (+{s1['z_shift_b']:.1f} sigma above Bank C) down to {s1['rigorous_Bank_A_mw']:.2f} MW and {s1['rigorous_Bank_B_mw']:.2f} MW (`C_eff = {s1['rigorous_C_eff_mw']:.2f} MW`, still T075). Recovering the true {s1['C_eff_mw']:.2f} MW headroom requires modeling the forward anchoring measurement mechanism on Bank C (`k_hat = {s1['k_hat']:.4f}`) and structurally inverting repowered Bank A and B deviations from the {s1['nominal_per_module_mw']:.2f} MW template.

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
**Where it fails:** Response 1 overstates projected 2028 clearing prices and annual net margin by {r1_rnet_pct:.1f}%, filing Low-Wind at 293.2 CAD/MWh (golden {s2['Low_Wind_cad_mwh']:.1f}, band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f}), Moderate-Wind at 252.7 CAD/MWh (golden {s2['Moderate_Wind_cad_mwh']:.1f}, band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f}), High-Wind at 218.5 CAD/MWh (golden {s2['High_Wind_cad_mwh']:.1f}, band {s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f}), and `R_net` at {r1_rnet:,.1f} CAD k/MW-yr (golden {s2['R_net_cad_k_mw_yr']:,.1f}, band {s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f}). Response 1 explicitly discards the scheduled HVDC intertie maintenance archive ("{q_s2_drop}") and relies on standard per-tranche OLS ("{q_s2_ols}"), obtaining attenuated supply slopes of -0.0932 to -0.1057 CAD/MWh per MW ("{q_s2_coef}") validated only by in-regime holdout RMSE ("{q_s2_hold}"). Even with golden Step 1 headroom and Step 3 curtailment, Response 1's overstated `R_net` alone flips the optimal tier upward from T100 to T125 (CAD 171.48 million vs CAD 166.51 million).

**Why it's fair:** The pack supplies `aeso_intertie_maintenance_2025_2027.csv` with {s2['outage_blocks']} pre-approved multi-day scheduled HVDC maintenance blocks across BC, MATL, and Saskatchewan corridors ({s2['outage_hours']:,d} active derate hours, approved 35 to 114 days ahead) joining cleanly on UTC `hour_index` to all {cst['archive_hours']:,d} staged hours of `aeso_ffr_clearing_hourly_2025_2027.csv`, while Schedule BV-FFR-2028 Section 2.2 requires pricing the scheduled 2028 Alberta merchant battery storage additions (shifting mean competing supply from {s2['mean_hist_supply_mw']:.1f} MW to {s2['mean_2028_supply_mw']:.1f} MW in `aeso_2028_wind_reserve_outlook.csv`).

**Why it takes reasoning:** In-sample predictive validation passes standard OLS (`R^2 = {s2['r2_ols']:.3f}`, flat 2027 holdout RMSE) because unobserved real-time grid frequency stress simultaneously raises clearing prices and pulls extra merchant FFR supply online in both training and holdout years, masking a 4.5x slope attenuation. Even after naming `aeso_intertie_maintenance_2025_2027.csv`, the obvious repair of adding hourly planned intertie derates `Z_t` as an OLS control worsens attenuation (`R_net = {s2['one_fact_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr`) by stripping away exogenous supply variation. Identifying the true merit-order price impact of +{cst['plan_bess_add_mw']:.0f} MW exogenous 2028 battery additions requires recognizing supply-price simultaneity, verifying first-stage relevance ({s2['fs_slope']:.4f} MW/MW, partial `F = {s2['fs_f']:,.1f}`) and reduced-form price lift (+{s2['rf_slope']:.4f} CAD/MWh per MW), rejecting OLS via Wu-Hausman (`t = {s2['wh_t']:.1f}`), and estimating the structural slope ({s2['beta_iv']:.4f} CAD/MWh per MW) via 2SLS.

Response 1 completed raw ETL conformation cleanly and conceptually made Independent step 3 (rejecting own-load-only trip curves in favor of a shared-bus simultaneous-dispatch Poisson log-link model that hits `E_trip(T075)` at 31,623 MWh/yr, `E_trip(T100)` at 52,488 MWh/yr, and `E_trip(T125)` at 87,121 MWh/yr, all inside the defensible bands and selecting T100 under golden Steps 1 and 2), while missing Independent step 1 and Independent step 2 on independent analytical grounds and filing T075 (`V(75) = CAD 135.52 million`) instead of golden T100.

"""
    assert "\u2014" not in block, "Em dash forbidden in stump block"
    return block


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
    r_d1_raw = val["routes_2dp"]["drop_s1_raw"]
    r_d2 = val["routes_2dp"]["drop_s2"]
    r_d3 = val["routes_2dp"]["drop_s3"]
    r_d3_dir = val["routes_2dp"]["drop_s3_direct"]
    r_plm = val["routes_2dp"]["power_law_mwh"]
    r_comb = val["routes_2dp"]["row_s1_pl_mwh_s3"]
    r_sbp = val["routes_2dp"]["shared_bus_poisson"]
    stump_block = _build_stump_block(fig)

    md = f"""## Tags

Domain: Energy Systems and Utilities / Grid Reliability and Outage Analysis
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block (100 MW), rejecting tiers T025, T050, T075, T125, and T150. Repowered facility continuous fast-ramp headroom stands at {s1['C_eff_mw']:.2f} MW (Bank A {s1['Bank_A_mw']:.2f} MW, Bank B {s1['Bank_B_mw']:.2f} MW, Bank C {s1['Bank_C_mw']:.2f} MW), and projected 2028 annual net AESO clearing margin after scheduled Alberta battery additions reaches {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (Low-Wind {s2['Low_Wind_cad_mwh']:.1f}, Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f}, High-Wind {s2['High_Wind_cad_mwh']:.1f} CAD/MWh). Under simultaneous equal-bank Firm FFR dispatch across the shared Strathmore rectifier bus, expected annual forced curtailment reaches {s3['E_trip_075_mwh_yr']:,.0f} MWh/yr at T075, {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr at T100, and {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr at T125, giving T100 peak net annual contract value of CAD {t_net['T100']:.2f} million (CAD {val['margin_over_T075_cad_m']:.2f} million above runner-up T075 and CAD {val['margin_over_T125_cad_m']:.2f} million above T125).

{stump_block}## Supplementary Questions

Deliverables are requested by file type (JSON bid summary, linked Excel workbook, and reproducible Python script); the filenames below are the illustrative golden deliverable filenames.

### bow_valley_2028_ffr_bid.json
Commercial JSON bid summary reporting the recommended tier, six-tier valuation curve, and underlying Schedule BV-FFR-2028 Section 2 ramp headroom, clearing margin, and simultaneous curtailment risk estimates.

1. Effective continuous fast-ramp headroom across the power-conversion banks (Schedule BV-FFR-2028 Section 2.1, MW):
a. Repowered Bank A continuous fast-ramp headroom: {s1['Bank_A_mw']:.2f} MW (band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW).
b. Repowered Bank B continuous fast-ramp headroom: {s1['Bank_B_mw']:.2f} MW (band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW).
c. Unmodified pilot Bank C continuous fast-ramp headroom (PMU audit): {s1['Bank_C_mw']:.2f} MW (band {s1['bands']['Bank_C_mw'][0]:.2f} to {s1['bands']['Bank_C_mw'][1]:.2f} MW).
d. Total facility effective fast-ramp headroom C_eff: {s1['C_eff_mw']:.2f} MW (band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW).

2. Projected 2028 AESO Firm FFR clearing prices by wind tranche and annual net bilateral margin (Schedule BV-FFR-2028 Section 2.2):
a. Projected 2028 Low-Wind clearing price: {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f} CAD/MWh).
b. Projected 2028 Moderate-Wind clearing price: {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f} CAD/MWh); High-Wind clearing price: {s2['High_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f} CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (band {s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f} CAD k/MW-yr).

3. Expected annual forced curtailment exposure under simultaneous symmetric three-bank dispatch (Schedule BV-FFR-2028 Section 2.3, MWh/yr):
a. Expected annual forced curtailment at T075 simultaneous dispatch E_trip(T075): {s3['E_trip_075_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_075_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_075_mwh_yr'][1]:,.0f} MWh/yr).
b. Expected annual forced curtailment at T100 simultaneous dispatch E_trip(T100): {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_100_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_100_mwh_yr'][1]:,.0f} MWh/yr).
c. Expected annual forced curtailment at T125 simultaneous dispatch E_trip(T125): {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_125_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_125_mwh_yr'][1]:,.0f} MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Ramp_Commissioning, Market_Clearing_Model, Bank_Curtailment_Model, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the raw files.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `commissioning_ramp_tests_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, yielding {etl['staged_rows']['commissioning']:,d} valid tests across {s1['total_modules']} modules ({s1['modules_per_bank']} per bank against the legacy {s1['nominal_per_module_mw']:.2f} MW per module template, {s1['nominal_facility_mw']:.1f} MW legacy total in `plant_dispatch_envelope_2028.xlsx`) after quarantining {etl['aborts_quarantined']['commissioning']} excluded non-acceptance rows, deduplicating {etl['duplicates_superseded']['commissioning']} replays, and converting {etl['raw_kw_packets']} raw kW packets ({etl['retained_kw_packets']} retained after replay deduplication) to MW.
2. Compared the {s1['pilot_dual_rows']:,d} dual-measured Bank C pilot tests (`verified_mw` vs `pmu_audit_mw`) around the legacy {s1['nominal_per_module_mw']:.2f} MW workbench pre-fill: module-level forward regression of `(verified - legacy_nominal)` on `(pmu_audit - legacy_nominal)` yields structural anchoring slope {s1['k_hat']:.4f} (closely matched by row-level forward slope {s1['k_hat_row']:.4f}), confirming that operator workbench readings compress strongly toward the legacy template while carrying a {s1['pilot_reliability']:.3f} reliability ratio.
3. Evaluated raw face-value workbench sums ({s1['hurried_C_eff_mw']:.2f} MW, with Bank A {s1['hurried_Bank_A_mw']:.2f} MW and Bank B {s1['hurried_Bank_B_mw']:.2f} MW) and pilot-trained inverse OLS `pmu_audit ~ verified` ({s1['rigorous_C_eff_mw']:.2f} MW, with Bank A {s1['rigorous_Bank_A_mw']:.2f} MW and Bank B {s1['rigorous_Bank_B_mw']:.2f} MW); the data rule out inverse OLS because reverse slope {s1['b_rev_slope']:.4f} suffers severe errors-in-variables attenuation relative to `1 / k_hat = {s1['inv_k_hat']:.2f}` and shrinks repowered Bank A ({s1['z_shift_a']:.1f} sigma above Bank C) and Bank B ({s1['z_shift_b']:.1f} sigma above Bank C) uprating back toward the legacy setpoint under prior shift.
4. Inverted repowered Bank A and Bank B mean workbench deviations through structural forward slope {s1['k_hat']:.4f} and retained direct Bank C PMU audit verification ({s1['Bank_C_mw']:.2f} MW).
5. Result: Effective continuous fast-ramp headroom is Bank A {s1['Bank_A_mw']:.2f} MW (band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW), Bank B {s1['Bank_B_mw']:.2f} MW (band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW), Bank C {s1['Bank_C_mw']:.2f} MW (band {s1['bands']['Bank_C_mw'][0]:.2f} to {s1['bands']['Bank_C_mw'][1]:.2f} MW), and facility total C_eff {s1['C_eff_mw']:.2f} MW (band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all {etl['staged_rows']['aeso_clearing']:,d} continuous UTC settlement hours across Low_Wind ({s2['hist_hours']['Low_Wind']:,d} hr), Moderate_Wind ({s2['hist_hours']['Moderate_Wind']:,d} hr), and High_Wind ({s2['hist_hours']['High_Wind']:,d} hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone alignment intact.
2. Expanded the {s2['outage_blocks']} scheduled multi-day HVDC intertie maintenance blocks in `aeso_intertie_maintenance_2025_2027.csv` across BC, MATL, and Saskatchewan corridors ({s2['outage_hours']:,d} active derate hours) to hourly UTC planned derates `Z_t` and joined them on UTC `hour_index` to historical clearing and competing supply.
3. Tested standard OLS on `competing_ffr_supply_mw` with `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction slopes (yielding plausible negative slope {s2['beta_ols']:.4f} CAD/MWh per MW, R-squared {s2['r2_ols']:.3f}, and 2028 R_net {s2['rigorous_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr) and historical tranche means (2028 R_net {s2['hurried_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr) against two-stage least squares using the same `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction controls instrumented by `Z_t`: scheduled intertie maintenance lowers competing FFR supply strongly in the first stage ({s2['fs_slope']:.4f} MW per MW derate, partial F = {s2['fs_f']:,.1f}) and lifts clearing prices in the reduced form (+{s2['rf_slope']:.4f} CAD/MWh per MW derate), yielding structural supply slope {s2['beta_iv']:.4f} CAD/MWh per MW (magnitude {s2['beta_iv_abs']:.4f}) and Wu-Hausman endogeneity t = {s2['wh_t']:.1f} that decisively rejects OLS attenuation caused by unobserved real-time frequency stress.
4. Scored all {cst['hours_per_year']:,d} hours of `aeso_2028_wind_reserve_outlook.csv` (Low_Wind {s2['plan_2028_hours']['Low_Wind']:,d} hr, Moderate_Wind {s2['plan_2028_hours']['Moderate_Wind']:,d} hr, High_Wind {s2['plan_2028_hours']['High_Wind']:,d} hr, reflecting mean competing supply rising from {s2['mean_hist_supply_mw']:.1f} MW to {s2['mean_2028_supply_mw']:.1f} MW) with the 2SLS model over the full {cst['hours_per_year']:,d}-hour contract year per Schedule BV-FFR-2028 Section 2.2.
5. Result: Projected 2028 clearing prices are Low-Wind {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f}), Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f}), High-Wind {s2['High_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f}), and projected 2028 annual net bilateral margin R_net is {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (band {s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f} CAD k/MW-yr).

### Independent step 3: Simultaneous 3-bank forced curtailment exposure (MWh/yr)
1. Conformed `dcs_curtailment_trips_2025_2027.csv` ({etl['staged_rows']['dcs_trips']:,d} valid bank-tagged `FAST_TRIP_CURTAIL` events, mean severity {s3['d_mwh']:.2f} MWh/trip) and `bank_dispatch_telemetry_2025_2027.csv` ({etl['staged_rows']['bank_dispatch']:,d} continuous bank-hours across {cst['bank_count']} banks and {cst['archive_hours']:,d} UTC hours) through `bow_valley_scada_historian_etl.py`, joining every bank trip on `(hour_index, bank_id)` and computing concurrent sibling-bank load `L_-i = L_tot - L_i`.
2. Verified the historical dispatch pattern, high-load operating support, and shared-bus interaction: historically banks rotated predominantly across single-train and dual-train profiles (`Corr(L_i, L_-i) = {s3['corr_own_other']:.3f}`), while still logging {s3['hrs_ge_t100']:,d} simultaneous three-bank hours at or above T100 balanced loading and {s3['hrs_ge_t125']:,d} hours at or above T125 balanced loading; within the matched {s3['matched_band_lo_mw']} to {s3['matched_band_hi_mw']} MW plant-total load band, three-bank active hours (every bank at least {s3['min_bank_3bank_mw']} MW, {s3['n_3bank_matched']:,d} hours) trip at {s3['rate_balanced']:.1f} plant trips per thousand hours versus {s3['rate_skewed']:.1f} plant trips per thousand hours in one- or two-bank hours (minimum bank below {s3['min_bank_3bank_mw']} MW, {s3['n_12bank_matched']:,d} hours).
3. Evaluated pooled DCS trip rates ({s3['hurried_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125), a per-bank linear own-load model ({s3['direct_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125), a per-bank own-load spline (`bank intercepts, linear and quadratic own-bank load L_i and L_i^2, truncated quadratic knot max(0, L_i - {s3['spline_knot_mw']})^2, plus grid THD and ambient temperature controls`, yielding {s3['rigorous_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125), and plant-aggregate total-load regressions ({s3['one_fact_E_trip_125_mwh_yr']:,.0f} MWh/yr linear and {s3['plant_quad_E_trip_125_mwh_yr']:,.0f} MWh/yr quadratic at T125); all are ruled out by the three-bank vs one/two-bank contrast at matched total load and the bilinear cross-bank coupling statistic (`t = {s3['t_cross']:.1f}`).
4. Fitted the joint bank-hour bilinear rate equation (`lam_0 = {s3['lam0_per_1k']:.4f}` per 10^3 bank-hr, `b_own = {s3['b_own_per_1k']:.4f}` per 10^3 MW-bank-hr, and cross-bank coupling `{s3['b_cross_per_1e6']:.2f}` per 10^6 MW^2-bank-hr) and evaluated simultaneous symmetric three-bank dispatch (`L_A = L_B = L_C = K / 3 MW` over {cst['hours_per_year']:,d} hours per Schedule BV-FFR-2028 Section 2.3 and `plant_dispatch_envelope_2028.xlsx`) across all candidate tiers.
5. Result: Expected simultaneous forced curtailment exposure is {s3['E_trip_075_mwh_yr']:,.0f} MWh/yr at T075 (band {s3['bands']['E_trip_075_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_075_mwh_yr'][1]:,.0f} MWh/yr), {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr at T100 (band {s3['bands']['E_trip_100_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_100_mwh_yr'][1]:,.0f} MWh/yr), and {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr at T125 (band {s3['bands']['E_trip_125_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_125_mwh_yr'][1]:,.0f} MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD {cst['P_pen_cad_per_mwh']:,.0f}/MWh`, `N_calls = {cst['N_calls_hr']:,.0f} hr/yr`, `sigma_op = {cst['sigma_op_mw']:.1f} MW`, `f_coinc = {cst['f_coinc']:.3f}`) yields expected 2028 net annual contract values of CAD {t_net['T025']:.2f} million at T025, CAD {t_net['T050']:.2f} million at T050, CAD {t_net['T075']:.2f} million at T075, CAD {t_net['T100']:.2f} million at T100, CAD {t_net['T125']:.2f} million at T125, and CAD {t_net['T150']:.2f} million at T150. Tier T100 maximizes expected net annual contract value by CAD {val['margin_over_T075_cad_m']:.2f} million over runner-up T075 and CAD {val['margin_over_T125_cad_m']:.2f} million over T125. Replacing structural Step 1 headroom with pilot-trained inverse OLS ({s1['rigorous_C_eff_mw']:.2f} MW) flips the selection down to {r_d1['call']} (CAD {r_d1['tiers'][r_d1['call']]:.2f} million vs T100 CAD {r_d1['tiers']['T100']:.2f} million), and raw face-value workbench sums ({s1['hurried_C_eff_mw']:.2f} MW) similarly flip to {r_d1_raw['call']} (CAD {r_d1_raw['tiers'][r_d1_raw['call']]:.2f} million vs T100 CAD {r_d1_raw['tiers']['T100']:.2f} million); using standard OLS on competing supply overstates projected 2028 clearing margin and pushes the selection up to {r_d2['call']} (CAD {r_d2['tiers'][r_d2['call']]:.2f} million vs T100 CAD {r_d2['tiers']['T100']:.2f} million); and omitting cross-bank thermal coupling via a per-bank own-load spline understates simultaneous curtailment penalties and pushes the selection up to {r_d3['call']} (CAD {r_d3['tiers'][r_d3['call']]:.2f} million vs T100 CAD {r_d3['tiers']['T100']:.2f} million; linear own-load similarly flips to {r_d3_dir['call']} at CAD {r_d3_dir['tiers'][r_d3_dir['call']]:.2f} million vs T100 CAD {r_d3_dir['tiers']['T100']:.2f} million).

## Alternative Answers / Paths

Valid routes:
1. Alternative Bank C forward-anchoring estimators give facility C_eff = {s1['v1_range_mw'][0]:.2f} to {s1['v1_range_mw'][1]:.2f} MW (including row-level forward OLS {s1['c_eff_row_mw']:.2f} MW, differing by {s1['c_eff_row_minus_mod_mw']:.2f} MW from module-mean {s1['C_eff_mw']:.2f} MW, Deming EIV {s1['variants_C_eff_mw']['v_eiv_deming']:.2f} MW, row-level EIV {s1['variants_C_eff_mw']['v_eiv_row']:.2f} MW, free-intercept forward OLS {s1['variants_C_eff_mw']['v_fwd_int']:.2f} MW, and module-mean inverse slope {s1['variants_C_eff_mw']['v_inv_mod']:.2f} MW) and all select T100.
2. Overidentified three-corridor 2SLS using BC, MATL, and Saskatchewan maintenance derates separately gives R_net = {s2['variants_R_net_2dp']['v_3corr_2sls']:,.2f} CAD k/MW-yr and selects T100.
3. Alternative 2SLS specifications give R_net = {s2['v4_range_2dp'][0]:,.2f} to {s2['v4_range_2dp'][1]:,.2f} CAD k/MW-yr (demeaned year-FE 2SLS {s2['variants_R_net_2dp']['v_year_fe_2sls']:,.2f}, per-tranche 2SLS {s2['variants_R_net_2dp']['v_per_tranche_2sls']:,.2f}, binary outage Wald IV {s2['variants_R_net_2dp']['v_binary_wald']:,.2f}, 1-step Huber 2SLS {s2['variants_R_net_2dp']['v_huber_2sls']:,.2f}) and quadratic-supply 2SLS gives R_net = {s2['variants_R_net_2dp']['v_quad_2sls']:,.2f} CAD k/MW-yr (High-Wind {s2['quad_2sls_High_Wind_cad_mwh']:.1f} CAD/MWh); all select T100.
4. Joint bank-pair OLS and direct-MWh linear/quadratic specifications (direct bilinear MWh {s3['bi_mwh_E_trip_125_mwh_yr']:,.0f}, quadratic own-load, free sibling-load main effect, bank fixed effects, weather controls, or full 2D quadratic direct MWh {s3['quad2d_mwh_E_trip_125_mwh_yr']:,.0f}) give T125 curtailment exposure = {s3['v5_range_125'][0]:,.0f} to {s3['v5_range_125'][1]:,.0f} MWh/yr and all select T100.
5. Plant-level pairwise load-product OLS ({s3['variants_E_trip_125']['v_plant_pair_ols']:,.0f} MWh/yr) and identity-link Poisson IRLS on bank-hour trip counts ({s3['variants_E_trip_125']['v_poisson_irls']:,.0f} MWh/yr) give T125 curtailment exposure = {s3['v6_range_125'][0]:,.0f} to {s3['v6_range_125'][1]:,.0f} MWh/yr and select T100.
6. Log-link count and direct-MWh GLMs (supported by {s3['hrs_ge_t100']:,d} hours at or above T100 balanced loading and {s3['hrs_ge_t125']:,d} hours at or above T125 balanced loading) all select T100: direct log-link MWh power-law GLM ({s3['power_law_mwh_E_trip_075_mwh_yr']:,.0f} / {s3['power_law_mwh_E_trip_100_mwh_yr']:,.0f} / {s3['power_law_mwh_E_trip_125_mwh_yr']:,.0f} MWh/yr at T075/T100/T125, selecting T100 at CAD {r_plm['tiers']['T100']:.2f} million vs T125 CAD {r_plm['tiers']['T125']:.2f} million), log-product plus THD Poisson GLM ({s3['logprod_thd_cnt_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125), shared-bus regime-plus-total-load Poisson log-link GLM ({s3['shared_bus_poisson_E_trip_075_mwh_yr']:,.0f} / {s3['shared_bus_poisson_E_trip_100_mwh_yr']:,.0f} / {s3['shared_bus_poisson_E_trip_125_mwh_yr']:,.0f} MWh/yr, selecting T100 at CAD {r_sbp['tiers']['T100']:.2f} million), and symmetric-only three-bank Poisson log-link GLMs (log-linear in K: {s3['sym_poisson_k_E_trip_075_mwh_yr']:,.0f} / {s3['sym_poisson_k_E_trip_100_mwh_yr']:,.0f} / {s3['sym_poisson_k_E_trip_125_mwh_yr']:,.0f} MWh/yr; log-linear in log K: {s3['sym_poisson_logk_E_trip_075_mwh_yr']:,.0f} / {s3['sym_poisson_logk_E_trip_100_mwh_yr']:,.0f} / {s3['sym_poisson_logk_E_trip_125_mwh_yr']:,.0f} MWh/yr); even combining row-level Bank C calibration ({s1['c_eff_row_mw']:.2f} MW) with direct log-link MWh curtailment keeps T100 ahead by CAD {val['row_s1_pl_mwh_s3_margin_cad_m']:.2f} million (CAD {r_comb['tiers']['T100']:.2f} million vs T125 CAD {r_comb['tiers']['T125']:.2f} million, with headroom flip threshold at {val['c_flip_pl_mwh_mw']:.2f} MW, {val['c_flip_gap_mw']:.2f} MW above facility C_eff).

Tempting wrong approaches:
1. Taking HMI commissioning readings at face value ({s1['hurried_C_eff_mw']:.2f} MW), applying historical tranche-mean AESO clearing prices ({s2['hurried_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr), and using pooled DCS trip rates ({s3['hurried_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125) selects {r_hur['call']} (CAD {r_hur['tiers'][r_hur['call']]:.2f} million vs T100 CAD {r_hur['tiers']['T100']:.2f} million); ruled out by the {s1['k_hat']:.4f} Bank C anchoring slope and {s1['z_shift_a']:.1f}/{s1['z_shift_b']:.1f} sigma repowering shift, the {s2['wh_t']:.1f} Wu-Hausman endogeneity statistic, and the {s3['rate_balanced']:.1f} vs {s3['rate_skewed']:.1f} three-bank vs one/two-bank matched-load trip contrast.
2. Fitting pilot-trained inverse OLS for commissioning ({s1['rigorous_C_eff_mw']:.2f} MW), standard tranche-and-load OLS on competing supply ({s2['rigorous_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr), and a per-bank own-load spline ({s3['rigorous_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125) selects {r_rig['call']} (CAD {r_rig['tiers'][r_rig['call']]:.2f} million vs T100 CAD {r_rig['tiers']['T100']:.2f} million; dropping Step 2 or Step 3 alone flips to {r_d2['call']}); ruled out by pilot EIV reliability ({s1['pilot_reliability']:.3f}) under repowered prior shift, scheduled intertie first-stage F = {s2['fs_f']:,.1f} and Wu-Hausman t = {s2['wh_t']:.1f}, and cross-bank thermal coupling t = {s3['t_cross']:.1f}.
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

        # Strictly Wed 2028-01-12 MST business hours (UTC = MST + 7h)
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
    if "--submission-only" in sys.argv:
        sp = _write_submission_md(_load_figures())
        print(f"Rebuilt {sp} only")
    else:
        zp, sp = build_goldens()
        print(f"Built golden deliverables, {zp}, and {sp}")
        for fn in sorted(os.listdir(GOLDEN_DIR)):
            print(f"  - {fn} ({os.path.getsize(os.path.join(GOLDEN_DIR, fn)):,} bytes)")
