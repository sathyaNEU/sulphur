#!/usr/bin/env python3
"""Generate ag_task13 v5 golden deliverables under golden/, golden.zip, and submission.md.

Golden deliverables (matching prompt.txt deliverables json+py+xlsx):
  1. golden/bow_valley_2028_ffr_bid.json      (commercial bid specification JSON)
  2. golden/bow_valley_2028_ffr_sizing.xlsx   (6-tab domain-native linked workbook via postprocess.py)
  3. golden/bow_valley_2028_ffr_pipeline.py   (standalone reproducible script from target/)
Plus golden.zip (America/Edmonton local mtimes) and submission.md strictly from figures.json.
"""
import datetime as dt
import json
import os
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
            "mean_converter_heat_ratio_k1": s1["k1_mean"],
            "mean_auxiliary_heat_ratio_k2": s1["k2_mean"],
            "cold_standby_zero_offset_mwth": s1["zero_mean_h"],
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
            "open_loop_baseline_mwh_per_hr": s3["alpha_hr"],
            "open_loop_slope_mwh_per_hr_per_100mw": s3["beta_per_100mw"],
            "overidentification_lrt_5df": s3["lrt_oid"],
            "open_loop_exposure_025mw_mwh_yr": int(round(s3["E_trip_025_mwh_yr"])),
            "open_loop_exposure_100mw_mwh_yr": int(round(s3["E_trip_100_mwh_yr"])),
            "open_loop_exposure_125mw_mwh_yr": int(round(s3["E_trip_125_mwh_yr"])),
            "bands": {
                "E_trip_025_mwh_yr": [int(round(x)) for x in s3["bands"]["E_trip_025_mwh_yr"]],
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
    ws1.freeze_panes = "A6"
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
        ("Fast-Ramp Headroom", "Bank A Gross Converter Headroom", "=Bank_Headroom_Analysis!F4", "MW", f"{s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f}", "Bank_Headroom_Analysis"),
        ("Fast-Ramp Headroom", "Bank B Gross Converter Headroom", "=Bank_Headroom_Analysis!F5", "MW", f"{s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f}", "Bank_Headroom_Analysis"),
        ("Fast-Ramp Headroom", "Bank C Gross Converter Headroom", "=Bank_Headroom_Analysis!F6", "MW", f"{s1['bands']['Bank_C_mw'][0]:.2f} to {s1['bands']['Bank_C_mw'][1]:.2f}", "Bank_Headroom_Analysis"),
        ("Fast-Ramp Headroom", "Facility Effective Headroom (C_eff)", "=Bank_Headroom_Analysis!F7", "MW", f"{s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f}", "Bank_Headroom_Analysis"),
        ("2028 Clearing Margin", "Low-Wind 2028 Clearing Price", "=Market_Clearing_Model!D5", "CAD/MWh", f"{s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Model"),
        ("2028 Clearing Margin", "Moderate-Wind 2028 Clearing Price", "=Market_Clearing_Model!D6", "CAD/MWh", f"{s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Model"),
        ("2028 Clearing Margin", "High-Wind 2028 Clearing Price", "=Market_Clearing_Model!D7", "CAD/MWh", f"{s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f}", "Market_Clearing_Model"),
        ("2028 Clearing Margin", "Annual Net Margin (R_net)", "=Market_Clearing_Model!D9", "CAD k/MW-yr", f"{s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f}", "Market_Clearing_Model"),
        ("Curtailment Risk", "T025 Open-Loop Curtailment Exposure", "=Curtailment_Risk_Model!D12", "MWh/yr", f"{s3['bands']['E_trip_025_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_025_mwh_yr'][1]:,.0f}", "Curtailment_Risk_Model"),
        ("Curtailment Risk", "T100 Open-Loop Curtailment Exposure", "=Curtailment_Risk_Model!D15", "MWh/yr", f"{s3['bands']['E_trip_100_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_100_mwh_yr'][1]:,.0f}", "Curtailment_Risk_Model"),
        ("Curtailment Risk", "T125 Open-Loop Curtailment Exposure", "=Curtailment_Risk_Model!D16", "MWh/yr", f"{s3['bands']['E_trip_125_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_125_mwh_yr'][1]:,.0f}", "Curtailment_Risk_Model"),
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
        ws1.cell(row=r_dst, column=3, value=f"=Contract_Valuation_Curve!C{r_src}")
        ws1.cell(row=r_dst, column=4, value=f"=Contract_Valuation_Curve!H{r_src}")
        ws1.cell(row=r_dst, column=5, value=f"=Contract_Valuation_Curve!I{r_src}")
        ws1.cell(row=r_dst, column=6, value=f"=Contract_Valuation_Curve!K{r_src}")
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
        ("Recommended Structural Identification", "=Bank_Headroom_Analysis!F7", "=Market_Clearing_Model!D9", "=Curtailment_Risk_Model!D16", "T100", "=Contract_Valuation_Curve!K12"),
        ("Face-Value Net Export + Historical Means + Pooled Curtailment", s1["hurried_C_eff_mw"], s2["hurried_R_net_cad_k_mw_yr"], s3["hurried_E_trip_125_mwh_yr"], val["routes"]["hurried"]["call"], val["routes_2dp"]["hurried"]["tiers"][val["routes"]["hurried"]["call"]]),
        ("Orthogonal PCA + Standard Market OLS + Flexible Spline", s1["rigorous_C_eff_mw"], s2["rigorous_R_net_cad_k_mw_yr"], s3["rigorous_E_trip_125_mwh_yr"], val["routes"]["rigorous"]["call"], val["routes_2dp"]["rigorous"]["tiers"][val["routes"]["rigorous"]["call"]]),
    ]
    for off, rdata in enumerate(comp_rows, start=29):
        for c_i, v in enumerate(rdata, start=1):
            ws1.cell(row=off, column=c_i, value=v)
        ws1.cell(row=off, column=2).number_format = "0.00"
        ws1.cell(row=off, column=3).number_format = "#,##0.0"
        ws1.cell(row=off, column=4).number_format = "#,##0"
        ws1.cell(row=off, column=6).number_format = "0.00"
    _box_border(ws1, 29, 31, 1, 6)
    for col_l, w in (("A", 54), ("B", 34), ("C", 22), ("D", 24), ("E", 24), ("F", 26), ("G", 18)):
        ws1.column_dimensions[col_l].width = w

    # --- TAB 2: Bank_Headroom_Analysis ---
    ws2 = wb.create_sheet("Bank_Headroom_Analysis")
    ws2.freeze_panes = "A4"
    ws2["A1"] = "Bow Valley Converter Fast-Ramp Headroom Unmixing (78,840 Bank-Hours, Multi-Lag SOBI)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")
    r_hdrs = [
        "Bank", "Mean Net Export P_net (MW)", "Mean Glycol Heat H_cool (MWth)",
        "Converter Ratio k1 (MWth/MW)", "Auxiliary Ratio k2 (MWth/MW)",
        "Gross Headroom s_FFR (MW)", "BTM Liquefaction Load s_aux (MW)",
    ]
    for c_i, h in enumerate(r_hdrs, start=1):
        ws2.cell(row=3, column=c_i, value=h)
    _hdr_style(ws2, 3, 7)

    pb = s1["per_bank"]
    for off, b in enumerate(core.BANK_NAMES, start=4):
        d = pb[b]
        ws2.cell(row=off, column=1, value=b)
        ws2.cell(row=off, column=2, value=d["mean_p_net_mw"]).number_format = "0.0000"
        ws2.cell(row=off, column=3, value=d["mean_h_cool_mwth"]).number_format = "0.0000"
        ws2.cell(row=off, column=4, value=d["k1_ffr"]).number_format = "0.0000"
        ws2.cell(row=off, column=5, value=d["k2_aux"]).number_format = "0.0000"
        ws2.cell(row=off, column=6, value=f"=(E{off}*B{off}+C{off})/(D{off}+E{off})").number_format = "0.00"
        ws2.cell(row=off, column=7, value=f"=F{off}-B{off}").number_format = "0.00"

    ws2.cell(row=7, column=1, value="Facility Total (C_eff)")
    ws2.cell(row=7, column=2, value="=SUM(B4:B6)").number_format = "0.00"
    ws2.cell(row=7, column=3, value="=SUM(C4:C6)").number_format = "0.00"
    ws2.cell(row=7, column=4, value="=AVERAGE(D4:D6)").number_format = "0.0000"
    ws2.cell(row=7, column=5, value="=AVERAGE(E4:E6)").number_format = "0.0000"
    ws2.cell(row=7, column=6, value="=SUM(F4:F6)").number_format = "0.00"
    ws2.cell(row=7, column=7, value="=SUM(G4:G6)").number_format = "0.00"
    for cc in range(1, 8):
        ws2.cell(row=7, column=cc).font = Font(name="Calibri", size=10, bold=True)
    _box_border(ws2, 4, 7, 1, 7)

    ws2["A10"] = "Multi-Lag Temporal Unmixing and Cold-Standby Baseline Diagnostics"
    ws2["A10"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    d1_hdrs = ["Diagnostic Metric", "Estimated Value", "Physical and Statistical Interpretation"]
    for c_i, h in enumerate(d1_hdrs, start=1):
        ws2.cell(row=11, column=c_i, value=h)
    _hdr_style(ws2, 11, 3)
    diag1 = [
        ("Cold-standby calorimeter zero-load mean (MWth, n=36 checks)", s1["zero_mean_h"], "0.0000", "Confirms zero thermal intercept c0 = 0 MWth at zero electrical and auxiliary load"),
        ("Mean converter heat-rejection ratio k1 (+dH/dP eigenvector)", s1["k1_mean"], "0.0000", "Positive dH/dP slope identifies gross converter export stream s_FFR"),
        ("Mean auxiliary heat-rejection ratio k2 (-dH/dP eigenvector)", s1["k2_mean"], "0.0000", "Negative dH/dP slope (-k2) identifies behind-the-meter liquefaction draw s_aux"),
        ("Minimum AR(1) persistence separation (phi_aux - phi_ffr)", s1["phi_gap_min"], "0.000", "Distinct temporal spectra uniquely identify the non-orthogonal mixing columns"),
        ("Max lag-1 cross-covariance symmetry error", s1["sym_err_max"], "0.0000", "Confirms independent zero-cross-correlation Gaussian AR(1) sources"),
        ("Mean bivariate OLS slope H_cool ~ P_net (MWth/MW)", s1["ols_slope_mean"], "0.0000", f"Positive reduced-form OLS slope (R^2 = {s1['ols_r2_mean']:.3f}) conflates converter and auxiliary heat"),
    ]
    for off, (lbl, val_d, fmt, note) in enumerate(diag1, start=12):
        ws2.cell(row=off, column=1, value=lbl)
        ws2.cell(row=off, column=2, value=val_d).number_format = fmt
        ws2.cell(row=off, column=3, value=note)
    _box_border(ws2, 12, 17, 1, 3)
    for col_l, w in (("A", 48), ("B", 24), ("C", 62), ("D", 24), ("E", 24), ("F", 24), ("G", 28)):
        ws2.column_dimensions[col_l].width = w

    # --- TAB 3: Market_Clearing_Model ---
    ws3 = wb.create_sheet("Market_Clearing_Model")
    ws3.freeze_panes = "A5"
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
    for col_l, w in (("A", 56), ("B", 24), ("C", 66), ("D", 28), ("E", 28), ("F", 28)):
        ws3.column_dimensions[col_l].width = w

    # --- TAB 4: Curtailment_Risk_Model ---
    ws4 = wb.create_sheet("Curtailment_Risk_Model")
    ws4.freeze_panes = "A4"
    ws4["A1"] = "Open-Loop Forced Curtailment Identification Across 4 EMS Governor Modes (26,280 Hours)"
    ws4["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")

    p_hdrs = ["Structural Parameter", "Estimated Value", "Unit", "Operational Basis"]
    for c_i, h in enumerate(p_hdrs, start=1):
        ws4.cell(row=3, column=c_i, value=h)
    _hdr_style(ws4, 3, 4)

    params_s3 = [
        ("Open-loop baseline curtailment (alpha)", s3["alpha_exact"], "0.0000", "MWh/hr at 0 MW", "Open-loop intercept evaluated at historical mean grid THD"),
        ("Open-loop load slope (beta)", s3["beta_exact"], "0.0000", "MWh/hr per 100 MW", "Ljung (1974) 4-mode closed-loop Gaussian FIML structural slope"),
        ("Overidentification LRT (5 df, p > 0.50)", s3["lrt_oid"], "0.00", "chi-square (5 df)", "Confirms invariant open-loop slope and homoskedastic innovations across all 4 modes"),
        ("Constant-gain Rigobon rival LRT (5 df)", s3["lrt_rig"], "0.0", "chi-square (5 df)", f"Decisively rejects heteroskedastic-variance explanation (wrong beta = {s3['beta_rigobon_per_100mw']:.2f})"),
        ("Mode-dummy 2SLS first-stage F-stat", s3["f_mode_2sls"], "0.00", "F-statistic", "Confirms zero cross-mode mean dispatch shift (mode-dummy 2SLS uninformative)"),
    ]
    for off, (lbl, pv, fmt, unit, note) in enumerate(params_s3, start=4):
        ws4.cell(row=off, column=1, value=lbl)
        ws4.cell(row=off, column=2, value=pv).number_format = fmt
        ws4.cell(row=off, column=3, value=unit)
        ws4.cell(row=off, column=4, value=note)
    _box_border(ws4, 4, 8, 1, 4)

    ws4["A10"] = "2028 Bid Tier Open-Loop Forced Curtailment Exposure (8,760 Binding Firm Hours)"
    ws4["A10"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    e_hdrs = ["Tier", "Commitment K (MW)", "Open-Loop Hourly Rate (MWh/hr)", "Expected Annual Curtailment E_trip (MWh/yr)"]
    for c_i, h in enumerate(e_hdrs, start=1):
        ws4.cell(row=11, column=c_i, value=h)
    _hdr_style(ws4, 11, 4)
    for idx, t in enumerate(core.TIERS):
        rr = 12 + idx
        ws4.cell(row=rr, column=1, value=t)
        ws4.cell(row=rr, column=2, value=core.TIER_MW[t]).number_format = "0"
        ws4.cell(row=rr, column=3, value=f"=$B$4+$B$5*(B{rr}/100)").number_format = "0.0000"
        ws4.cell(row=rr, column=4, value=f"=8760*C{rr}").number_format = "#,##0"
    _box_border(ws4, 12, 17, 1, 4)

    ws4["A19"] = "Empirical Closed-Loop Covariance Structure by EMS Governor Mode (ems_governor_modes.db)"
    ws4["A19"].font = Font(name="Calibri", size=11, bold=True, color="143642")
    m_hdrs2 = [
        "Governor Mode", "Hours", "Mean Dispatch (MW)", "Mean Curtailment (MWh/hr)",
        "Var(L/100)", "Var(Y)", "Cov(L/100, Y)", "Within-Mode OLS Slope", "Ljung Gain K_hat",
    ]
    for c_i, h in enumerate(m_hdrs2, start=1):
        ws4.cell(row=20, column=c_i, value=h)
    _hdr_style(ws4, 20, 9)
    for off, md in enumerate(s3["per_mode"], start=21):
        ws4.cell(row=off, column=1, value=md["mode_code"])
        ws4.cell(row=off, column=2, value=md["hours"]).number_format = "#,##0"
        ws4.cell(row=off, column=3, value=md["mean_load_mw"]).number_format = "0.00"
        ws4.cell(row=off, column=4, value=md["mean_curt_mwh"]).number_format = "0.000"
        ws4.cell(row=off, column=5, value=md["var_x"]).number_format = "0.0000"
        ws4.cell(row=off, column=6, value=md["var_y"]).number_format = "0.0000"
        ws4.cell(row=off, column=7, value=md["cov_xy"]).number_format = "0.0000"
        ws4.cell(row=off, column=8, value=f"=G{off}/E{off}").number_format = "0.000"
        ws4.cell(row=off, column=9, value=md["k_hat_ljung"]).number_format = "0.0000"
    _box_border(ws4, 21, 24, 1, 9)
    for col_l, w in (("A", 38), ("B", 18), ("C", 26), ("D", 56), ("E", 14), ("F", 14), ("G", 16), ("H", 22), ("I", 18)):
        ws4.column_dimensions[col_l].width = w

    # --- TAB 5: Contract_Valuation_Curve ---
    ws5 = wb.create_sheet("Contract_Valuation_Curve")
    ws5.freeze_panes = "A9"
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
        "Tier", "K (MW)", "Gross Revenue (CAD M)", "Shortfall z-score",
        "E[Shortfall] (MW)", "Annual Shortfall (MWh)", "Open-Loop Curtailment (MWh)",
        "Shortfall Penalty (CAD M)", "Trip Penalty (CAD M)", "Total Penalty (CAD M)", "Net Value V(K) (CAD M)",
    ]
    for c_i, h in enumerate(v_hdrs, start=1):
        ws5.cell(row=8, column=c_i, value=h)
    _hdr_style(ws5, 8, 11)

    for idx, t in enumerate(core.TIERS):
        rr = 9 + idx
        r_cr = 12 + idx
        ws5.cell(row=rr, column=1, value=t)
        ws5.cell(row=rr, column=2, value=core.TIER_MW[t]).number_format = "0"
        ws5.cell(row=rr, column=3, value=f"=B{rr}*Market_Clearing_Model!$D$9/1000").number_format = "0.00"
        ws5.cell(row=rr, column=4, value=f"=(B{rr}-Bank_Headroom_Analysis!$F$7)/$B$4").number_format = "0.000"
        ws5.cell(row=rr, column=5, value=f"=$B$4*(EXP(-0.5*D{rr}^2)/SQRT(2*PI())+D{rr}*NORMSDIST(D{rr}))").number_format = "0.000"
        ws5.cell(row=rr, column=6, value=f"=$B$5*E{rr}").number_format = "#,##0.0"
        ws5.cell(row=rr, column=7, value=f"=Curtailment_Risk_Model!D{r_cr}").number_format = "#,##0"
        ws5.cell(row=rr, column=8, value=f"=($B$3/1000000)*F{rr}").number_format = "0.00"
        ws5.cell(row=rr, column=9, value=f"=($B$3/1000000)*$B$6*G{rr}").number_format = "0.00"
        ws5.cell(row=rr, column=10, value=f"=H{rr}+I{rr}").number_format = "0.00"
        ws5.cell(row=rr, column=11, value=f"=C{rr}-J{rr}").number_format = "0.00"
        if t == "T100":
            for cc in range(1, 12):
                ws5.cell(row=rr, column=cc).fill = PatternFill("solid", fgColor="E6F4EA")
                ws5.cell(row=rr, column=cc).font = Font(name="Calibri", size=10, bold=True, color="0F5132")
    _box_border(ws5, 9, 14, 1, 11)

    chart = BarChart()
    chart.type = "col"
    chart.title = "2028 Expected Net Annual FFR Contract Value Peaks at T100 (CAD M)"
    chart.y_axis.title = "Net Annual Value (CAD M)"
    chart.x_axis.title = "Discrete Bid Tier"
    data_ref = Reference(ws5, min_col=11, min_row=8, max_row=14)
    cats_ref = Reference(ws5, min_col=1, min_row=9, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 18
    chart.height = 10
    ws5.add_chart(chart, "A17")
    for col_l, w in (("A", 12), ("B", 12), ("C", 22), ("D", 16), ("E", 18), ("F", 22), ("G", 24), ("H", 22), ("I", 20), ("J", 20), ("K", 24)):
        ws5.column_dimensions[col_l].width = w

    # --- TAB 6: Basis_Notes ---
    ws6 = wb.create_sheet("Basis_Notes")
    ws6["A1"] = "Data Sources, Staging Conformation Summary, and Commercial Basis Notes"
    ws6["A1"].font = Font(name="Calibri", size=12, bold=True, color="143642")
    etl = fig["etl_health"]
    notes = [
        ("Governing Terms", "Schedule BV-FFR-2028 (schedule_bv_ffr_2028.pdf, as-of 2028-01-12) and 2028 Bank Metering Register and Bid Tier Schedule (plant_dispatch_envelope_2028.xlsx)."),
        ("Staging Conformation", f"All four 2025-2027 raw historical CSV extracts conformed via bow_valley_scada_historian_etl.py: {etl['staged_rows']['bank_power_metering']:,d} bank-hours of bidirectional revenue metering ({etl['retained_kw_packets']:,d} retained kW->MW conversions, {etl['aborts_quarantined']['bank_power_metering']} aborts quarantined, {etl['duplicates_superseded']['bank_power_metering']:,d} replays superseded), {etl['staged_rows']['aeso_clearing']:,d} continuous UTC AESO clearing hours, {etl['staged_rows']['dcs_curtailment']:,d} hourly DCS forced curtailment records, and {etl['staged_rows']['plant_dispatch']:,d} hourly plant dispatch telemetry records."),
        ("Fast-Ramp Headroom", f"Joining staged net feeder export to cooling_manifold_telemetry_2025_2027.jsonl (including {s1['n_zero_checks']} cold-standby turnaround checks verifying {s1['zero_mean_h']:+.4f} MWth zero offset) and unmixing via multi-lag Gaussian SOBI separates gross converter export (mean k1 = {s1['k1_mean']:.4f} MWth/MW) from behind-the-meter liquefaction draw (mean k2 = {s1['k2_mean']:.4f} MWth/MW), giving facility C_eff = {s1['C_eff_mw']:.2f} MW."),
        ("2028 Clearing Margin", f"Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress (Wu-Hausman t = {s2['wh_t']:.1f}); scheduled multi-day HVDC intertie maintenance derates (F = {s2['fs_f']:,.1f}) identify structural supply slope {s2['beta_iv']:.4f} CAD/MWh per MW (with wind_tranche x load_index_z controls) to price +240 MW of 2028 merchant BESS additions."),
        ("Forced Curtailment Risk", f"Joining hourly DCS curtailment and plant dispatch telemetry to the {s3['n_gov_blocks']} scheduled EMS governor blocks in ems_governor_modes.db and solving the 4-mode Ljung (1974) closed-loop Gaussian FIML recovers open-loop slope {s3['beta_per_100mw']:.3f} MWh/hr per 100 MW (overidentification LRT = {s3['lrt_oid']:.2f} on 5 df, rejecting constant-gain Rigobon IV at LRT = {s3['lrt_rig']:.1f})."),
        ("Excluded Campus Files", "Reverse-osmosis feedwater conductivity logs, LH2 cryo-trailer boil-off logs, and Strathmore municipal water tariffs do not enter AESO FFR settlement."),
    ]
    for off, (k, txt) in enumerate(notes, start=3):
        ws6.cell(row=off, column=1, value=k).font = Font(name="Calibri", size=10, bold=True)
        ws6.cell(row=off, column=2, value=txt).alignment = Alignment(wrap_text=True)
        ws6.row_dimensions[off].height = 42
    ws6.column_dimensions["A"].width = 26
    ws6.column_dimensions["B"].width = 114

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
on the raw 2025-2027 operational exports, loads the glycol cooling-manifold NDJSON log,
scheduled HVDC intertie maintenance calendar, 2028 AESO wind/supply outlook, EMS
governor firmware mode SQLite schedule, and 2028 bid tier schedule, computes all three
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
import sqlite3
import subprocess
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl
from scipy.optimize import minimize


TIERS = ("T025", "T050", "T075", "T100", "T125", "T150")
TRANCHES = ("Low_Wind", "Moderate_Wind", "High_Wind")
BANKS = ("Bank_A", "Bank_B", "Bank_C")
GOV_MODES = ("G1_SOFT", "G2_STANDARD", "G3_FIRM", "G4_TIGHT")

# Schedule BV-FFR-2028 filed commercial parameters
P_PEN_CAD_PER_MWH = 6800.0
N_CALLS_HR = 1150.0
SIGMA_OP_MW = 4.6
F_COINC = 0.145
SETTLE_SHARE = 1.00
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


def estimate_fast_ramp_headroom(staged_bpm_csv: str, cooling_jsonl: str) -> Dict[str, float]:
    """Unmix gross converter fast-ramp headroom from BTM liquefaction draw via multi-lag Gaussian SOBI."""
    p_net = {b: np.zeros(N_HIST_HOURS, dtype=float) for b in BANKS}
    with open(staged_bpm_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            p_net[r["bank_id"]][int(r["hour_index"])] = float(r["net_export_mw"])

    h_cool = {b: np.zeros(N_HIST_HOURS, dtype=float) for b in BANKS}
    zero_h: List[float] = []
    with open(cooling_jsonl, "r", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec["record_type"] == "OPERATING":
                h_cool[rec["bank_id"]][int(rec["hour_index"])] = float(rec["heat_rejection_mwth"])
            elif rec["record_type"] == "ZERO_LOAD_CHECK":
                zero_h.append(float(rec["heat_rejection_mwth"]))

    bank_ffr: Dict[str, float] = {}
    k1_vals: List[float] = []
    k2_vals: List[float] = []
    for b in BANKS:
        X = np.column_stack([p_net[b], h_cool[b]])
        Xc = X - X.mean(axis=0)
        R0 = (Xc.T @ Xc) / Xc.shape[0]
        R1 = (Xc[1:].T @ Xc[:-1]) / (Xc.shape[0] - 1)
        _, vecs = np.linalg.eig(R1 @ np.linalg.inv(R0))
        slopes = [float(vecs[1, j].real / vecs[0, j].real) for j in range(2)]
        if slopes[0] >= slopes[1]:
            k1, k2 = slopes[0], -slopes[1]
        else:
            k1, k2 = slopes[1], -slopes[0]
        k1_vals.append(k1)
        k2_vals.append(k2)
        bank_ffr[b] = float((k2 * np.mean(p_net[b]) + np.mean(h_cool[b])) / (k1 + k2))

    c_eff = sum(bank_ffr.values())
    return {
        "Bank_A_mw": round(bank_ffr["Bank_A"], 2),
        "Bank_B_mw": round(bank_ffr["Bank_B"], 2),
        "Bank_C_mw": round(bank_ffr["Bank_C"], 2),
        "Facility_Ceff_mw": round(c_eff, 2),
        "c_eff_exact": c_eff,
        "k1_mean": round(float(np.mean(k1_vals)), 4),
        "k2_mean": round(float(np.mean(k2_vals)), 4),
        "zero_mean_h": round(float(np.mean(zero_h)), 4),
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


def estimate_open_loop_curtailment(
    staged_curt_csv: str,
    staged_dispatch_csv: str,
    gov_modes_db: str,
    tier_mw: Dict[str, float],
) -> Dict:
    """Identify open-loop load-curtailment law via 4-mode Ljung (1974) closed-loop Gaussian FIML."""
    curt_mwh = np.zeros(N_HIST_HOURS, dtype=float)
    with open(staged_curt_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            curt_mwh[int(r["hour_index"])] = float(r["curtailment_mwh"])

    load_mw = np.zeros(N_HIST_HOURS, dtype=float)
    grid_thd = np.zeros(N_HIST_HOURS, dtype=float)
    with open(staged_dispatch_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            load_mw[hi] = float(r["plant_dispatch_mw"])
            grid_thd[hi] = float(r["grid_thd_pct"])

    mode_map = {m: i for i, m in enumerate(GOV_MODES)}
    mode_ids = np.full(N_HIST_HOURS, -1, dtype=int)
    conn = sqlite3.connect(gov_modes_db)
    try:
        for mcode, st_h, en_h in conn.execute("SELECT mode_code, start_hour, end_hour FROM governor_schedule_blocks"):
            mode_ids[int(st_h):int(en_h)] = mode_map[mcode]
    finally:
        conn.close()

    x = load_mw / 100.0
    w = grid_thd - float(np.mean(grid_thd))
    cov_list: List[Tuple[int, np.ndarray]] = []
    for m in range(4):
        mk = mode_ids == m
        nm = int(np.sum(mk))
        Wm = np.column_stack([np.ones(nm), w[mk]])
        xm = x[mk] - Wm @ np.linalg.lstsq(Wm, x[mk], rcond=None)[0]
        ym = curt_mwh[mk] - Wm @ np.linalg.lstsq(Wm, curt_mwh[mk], rcond=None)[0]
        cov_list.append((nm, np.cov(np.vstack([xm, ym]), ddof=2)))

    def nll(th: np.ndarray) -> float:
        b = th[0]
        ks = th[1:5]
        se2 = math.exp(th[5])
        sn2 = math.exp(th[6])
        tot = 0.0
        for (nm, cm), km in zip(cov_list, ks):
            den = (1.0 + b * km) ** 2
            if den < 1e-8:
                return 1e12
            vL = (sn2 + km * km * se2) / den
            vY = (b * b * sn2 + se2) / den
            cLY = (b * sn2 - km * se2) / den
            det = vL * vY - cLY * cLY
            if det <= 1e-12:
                return 1e12
            tr = (vY * cm[0, 0] + vL * cm[1, 1] - 2.0 * cLY * cm[0, 1]) / det
            tot += 0.5 * nm * (math.log(det) + tr)
        return float(tot)

    bounds = [(0.0, 50.0)] + [(0.0, 5.0)] * 4 + [(-6.0, 6.0), (-6.0, 6.0)]
    best = min(
        (minimize(nll, [b0, 0.15, 0.28, 0.42, 0.55, 0.8, -2.0], method="L-BFGS-B", bounds=bounds) for b0 in (4.0, 10.0, 18.0)),
        key=lambda r: r.fun,
    )
    beta_hat = float(best.x[0])
    alpha_hat = float(np.mean(curt_mwh) - beta_hat * np.mean(x))
    nll_sat = float(sum(0.5 * nm * (math.log(float(np.linalg.det(cm))) + 2.0) for nm, cm in cov_list))
    lrt_oid = float(2.0 * (best.fun - nll_sat))

    e_trip = {t: 8760.0 * max(0.0, alpha_hat + beta_hat * (tier_mw[t] / 100.0)) for t in TIERS}
    return {
        "alpha": alpha_hat,
        "beta": beta_hat,
        "lrt_oid": lrt_oid,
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
        s1 = estimate_fast_ramp_headroom(
            os.path.join(staged_dir, "staged_bank_power_metering.csv"),
            os.path.join(target_dir, "cooling_manifold_telemetry_2025_2027.jsonl"),
        )
        s2 = estimate_2028_clearing_margin(
            os.path.join(staged_dir, "staged_aeso_clearing.csv"),
            os.path.join(target_dir, "aeso_intertie_maintenance_2025_2027.csv"),
            os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"),
        )
        s3 = estimate_open_loop_curtailment(
            os.path.join(staged_dir, "staged_dcs_curtailment.csv"),
            os.path.join(staged_dir, "staged_plant_dispatch.csv"),
            os.path.join(target_dir, "ems_governor_modes.db"),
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
            "mean_converter_heat_ratio_k1": s1["k1_mean"],
            "mean_auxiliary_heat_ratio_k2": s1["k2_mean"],
            "cold_standby_zero_offset_mwth": s1["zero_mean_h"],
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
            "open_loop_baseline_mwh_per_hr": round(s3["alpha"], 4),
            "open_loop_slope_mwh_per_hr_per_100mw": round(s3["beta"], 3),
            "overidentification_lrt_5df": round(s3["lrt_oid"], 2),
            "open_loop_exposure_025mw_mwh_yr": int(round(s3["e_trip"]["T025"])),
            "open_loop_exposure_100mw_mwh_yr": int(round(s3["e_trip"]["T100"])),
            "open_loop_exposure_125mw_mwh_yr": int(round(s3["e_trip"]["T125"])),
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
    print(f"T125 Open-Loop Curtailment Risk:    {out['curtailment_risk_envelope']['open_loop_exposure_125mw_mwh_yr']:,d} MWh/yr")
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
    r_d1_raw = val["routes_2dp"]["drop_s1_raw"]
    r_d1_1f = val["routes_2dp"]["drop_s1_one_fact"]
    r_d2 = val["routes_2dp"]["drop_s2"]
    r_d3 = val["routes_2dp"]["drop_s3"]
    r_d3_m0 = val["routes_2dp"]["drop_s3_mode0"]
    r_d3_rig = val["routes_2dp"]["drop_s3_rigobon"]

    run1_path = os.path.join(os.path.dirname(HERE), "runs", "v5_run1.md")
    stump_block = ""
    if os.path.isfile(run1_path):
        run1_txt = open(run1_path, "r", encoding="utf-8").read()
        r1_quotes = [
            "I joined hourly planned derating into staged clearing by hour_index and fit a linear clearing equation with tranche intercepts, tranche-specific competing-supply and load_index_z slopes, and a common outage-derate term.",
            "supply slopes = -0.023522 / -0.034195 / -0.038452 CAD/MWh per MW; load slopes = 3.636696 / 0.812188 / -1.844062 CAD/MWh per z; derate = 0.327174 CAD/MWh per MW.",
            "coefficients are an extrapolating linear model validated only by leave-one-year-out prediction, not a structural market-clearing proof.",
            "omitting it biases scheduled-battery supply slopes steeper.",
            "per-mode slopes at mean splits vary from +0.042109 (G1) through +0.013481 (G2), -0.000610 (G3) to -0.005193 (G4): firmware back-off feedback, not fixed-dispatch physics.",
            "I modeled Y = a*(D0 - mu_D0) + b*(THD - THD_bar) + E, C = C0 + deltaY, D = D0 - gammaY; delta is damping (G2 standard fixed at 1) and gamma is back-off.",
            "deltas = 1.424397 / 1.000000 / 0.709352 / 0.492669; gammas = -6.040962 / -1.874918 / 0.766313 / 2.477034.",
            "Firm governor-off operation uses G2-standard/identity damping (delta = 1) and removes gamma load-back-off.",
            "Historical firmware modes are treated as estimation instruments for structural curtailment response, not as merchant damping imposed during firm hours.",
            "it overstates fixed-dispatch exposure and is not the contract regime.",
        ]
        for q in r1_quotes:
            assert q in run1_txt, f"Stump quote missing from runs/v5_run1.md: {q}"
        for tok in ("294.887320", "252.965482", "221.264497", "2235.895506", "82,868.042379", "123.891692", "40.654200", "42.987358", "40.250134"):
            assert tok in run1_txt, f"Expected Response 1 figure missing from runs/v5_run1.md: {tok}"

        stump_block = f"""

## How is each model stumped?

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)

**Where it fails:** Response 1 missed Independent step 2 completely, filing 2028 projected clearing prices of 294.89 CAD/MWh (Low-Wind), 252.97 CAD/MWh (Moderate-Wind), and 221.26 CAD/MWh (High-Wind) and an annual net bilateral margin R_net of 2,235.90 CAD k/MW-yr against the golden estimates of {s2['Low_Wind_cad_mwh']:.1f}, {s2['Moderate_Wind_cad_mwh']:.1f}, and {s2['High_Wind_cad_mwh']:.1f} CAD/MWh and R_net of {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (71.1% too high). Response 1 did join the scheduled HVDC intertie outage archive, stating: "I joined hourly planned derating into staged clearing by hour_index and fit a linear clearing equation with tranche intercepts, tranche-specific competing-supply and load_index_z slopes, and a common outage-derate term." Instead of using planned intertie derating as an instrumental variable for endogenous competing FFR supply, Response 1 put derate directly into OLS as a control variable alongside competing supply. That flattened its estimated supply slopes to "supply slopes = -0.023522 / -0.034195 / -0.038452 CAD/MWh per MW; load slopes = 3.636696 / 0.812188 / -1.844062 CAD/MWh per z; derate = 0.327174 CAD/MWh per MW." Setting derate to zero in 2028 then priced the +240 MW of scheduled Alberta battery additions at roughly -0.03 CAD/MWh per MW instead of the structural {s2['beta_iv']:.4f} CAD/MWh per MW, inflating 2028 revenue by +CAD 929k per MW-year and flipping the optimal bid tier from T100 to T125.

**Why it's fair:** All evidence sits transparently across the staged {etl['staged_rows']['aeso_clearing']:,d}-hour AESO clearing table (`aeso_ffr_clearing_hourly_2025_2027.csv`), the {s2['outage_blocks']} scheduled multi-day HVDC maintenance blocks (`aeso_intertie_maintenance_2025_2027.csv`, approved 35 to 115 days ahead across BC, MATL, and Saskatchewan corridors), and the {cst['hours_per_year']:,d}-hour 2028 reserve outlook (`aeso_2028_wind_reserve_outlook.csv`, where mean competing supply jumps from {s2['mean_hist_supply_mw']:.1f} MW to {s2['mean_2028_supply_mw']:.1f} MW). The simultaneous endogeneity problem spans all {etl['staged_rows']['aeso_clearing']:,d} historical hours rather than any planted defect: unobserved real-time frequency stress pushes both merchant competing FFR supply and clearing prices up together. A careful analyst comparing Response 1's own OLS table against the reduced form sees an immediate 11x physical contradiction: 1 MW of scheduled intertie derate lowers competing supply by {abs(s2['fs_slope']):.4f} MW (first-stage F = {s2['fs_f']:,.1f}) and raises clearing price by +{s2['rf_slope']:.4f} CAD/MWh, yet OLS-with-derate claims 1 MW of competing supply only moves price by -0.024 to -0.038 CAD/MWh while even flipping the High-Wind load slope negative (-1.844 CAD/MWh per z).

**Why it takes reasoning:** Recognizing that intertie outages belong in the model is not enough, and the obvious repair (adding planned derates as an OLS control) makes the bias worse rather than better. Conditioning OLS on the exogenous supply shifter strips out exogenous variation in competing supply and leaves almost pure unobserved frequency-stress confounding, collapsing the supply slope from {s2['beta_ols']:.4f} (maintenance-free OLS, R_net = {s2['rigorous_R_net_cad_k_mw_yr']:,.1f}) all the way to -0.03 (R_net = 2,235.9). Standard predictive validation cannot catch this error either: Response 1 relied on leave-one-year-out cross-validation and noted that its "coefficients are an extrapolating linear model validated only by leave-one-year-out prediction, not a structural market-clearing proof." Even after noticing that dropping derate made supply slopes steeper, Response 1 dismissed that movement by claiming "omitting it biases scheduled-battery supply slopes steeper." Getting the 2028 margin right requires causal identification: recognizing scheduled intertie maintenance as an excluded supply instrument, verifying relevance (F = {s2['fs_f']:,.1f}) and endogeneity (Wu-Hausman t = {s2['wh_t']:.1f}), and estimating the structural merit-order slope via 2SLS, LIML, or GMM ({s2['beta_iv']:.4f} CAD/MWh per MW) before scoring the 2028 BESS supply shift.

### Independent step 3: Open-loop annual forced curtailment exposure (MWh/yr)

**Where it fails:** Response 1 missed Independent step 3 completely, filing E_trip(T125) = 82,868.04 MWh/yr (and implying 79,731 MWh/yr at T025 and 82,084 MWh/yr at T100) against the golden open-loop estimates of {s3['E_trip_025_mwh_yr']:,.0f} MWh/yr at T025, {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr at T100, and {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr at T125 (-33.2% at T125 and +173.8% at T025). Response 1 joined the four scheduled EMS firmware modes and saw the mode-dependent slope rotation, noting that "per-mode slopes at mean splits vary from +0.042109 (G1) through +0.013481 (G2), -0.000610 (G3) to -0.005193 (G4): firmware back-off feedback, not fixed-dispatch physics." However, instead of formulating a simultaneous closed-loop feedback system linking curtailment C and actual dispatch D, Response 1 fit an uncoupled open-loop factor equation: "I modeled Y = a*(D0 - mu_D0) + b*(THD - THD_bar) + E, C = C0 + deltaY, D = D0 - gammaY; delta is damping (G2 standard fixed at 1) and gamma is back-off." That fit produced an open-loop dispatch slope of just 0.003581 MWh/MW-hr (30.3x smaller than the golden 0.10836 MWh/MW-hr) alongside physically impossible negative back-off parameters in half the modes: "deltas = 1.424397 / 1.000000 / 0.709352 / 0.492669; gammas = -6.040962 / -1.874918 / 0.766313 / 2.477034." Understating the T100-to-T125 curtailment penalty increment by 97% (784 MWh/yr vs golden 23,731 MWh/yr) independently flipped the optimal bid tier from T100 to T125.

**Why it's fair:** The entire closed-loop mechanism sits openly across {etl['staged_rows']['dcs_curtailment']:,d} continuous operating hours in `dcs_curtailment_log_2025_2027.csv`, `plant_dispatch_telemetry_2025_2027.csv` (with {s3['hrs_ge_100']:,d} hours at or above 100 MW and {s3['hrs_ge_125']:,d} hours at or above 125 MW), and the {s3['n_gov_blocks']} scheduled multi-day firmware blocks (`G1_SOFT`, `G2_STANDARD`, `G3_FIRM`, `G4_TIGHT`) in `ems_governor_modes.db`. Schedule BV-FFR-2028 Section 2.3 explicitly defines the 2028 firm contract as fixed open-loop dispatch with merchant governor load back-off disabled. Across the four modes, mean dispatch stays flat near {s3['mean_load_mw']:.2f} MW (mode-dummy 2SLS first-stage F = {s3['f_mode_2sls']:.2f}), while the within-mode `(Var(D), Var(C), Cov(D, C))` covariance matrix rotates monotonically as governor damping tightens. Response 1's own fitted parameters directly refute its model: negative back-off in G1 (-6.041) and G2 (-1.875) would mean the load-shedding governor amplifies dispatch when curtailment rises; enforcing physical non-negative back-off (`gamma >= 0`) on Response 1's own equation blows its 20-moment Gaussian likelihood-ratio statistic up to LRT = 2,031.5 (9 df), whereas 4-mode Ljung closed-loop FIML fits all four modes with strictly positive back-off gains and overidentification LRT = {s3['lrt_oid']:.2f} on 5 df.

**Why it takes reasoning:** Standard observational repairs all fail cleanly: pooled OLS (`R^2 = {s3['r2_ols']:.3f}`) and flexible quadratic splines give only {s3['rigorous_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125 (flipping T100 to T125); mode-dummy 2SLS fails completely because mean dispatch does not shift across modes (`F = {s3['f_mode_2sls']:.2f}`); fitting OLS only on the softest mode `G1_SOFT` (`+0.042109 MWh/MW-hr`, {s3['one_fact_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125) still retains 61% closed-loop attenuation and flips to T125; and constant-gain heteroskedastic Rigobon/Lewbel IV overstates the slope (`beta = {s3['beta_rigobon_per_100mw']:.2f}`, rejected at LRT = {s3['lrt_rig']:.1f} on 5 df) and flips down to T050. Response 1 went further and attempted a latent multi-mode decomposition, yet still missed because omitting the simultaneous feedback loop `C = alpha + beta*D + ...` and `D = D0 - K_m*C` left its open-loop slope unidentified up to an arbitrary scale normalization. Pinning `delta = 1` at `G2_STANDARD` kept 3.71x merchant closed-loop damping active during firm hours ("Firm governor-off operation uses G2-standard/identity damping (delta = 1) and removes gamma load-back-off."), directly contradicting its own reading of Schedule 2.3 ("Historical firmware modes are treated as estimation instruments for structural curtailment response, not as merchant damping imposed during firm hours."), while forcing `D0` orthogonal to `THD` collapsed `a` to 0.003581 (11.8x flatter than `G1_SOFT` and 5.0x flatter than pooled OLS, which Response 1 dismissed by claiming "it overstates fixed-dispatch exposure and is not the contract regime."). Remarkably, Response 1's own fitted `(delta, gamma)` pairs lie on the exact closed-loop line `delta_m = 0.7798 - 0.10853 * gamma_m` (`R^2 = 0.9982`), encoding the true open-loop slope 10.85 MWh/hr per 100 MW. Extracting it requires recognizing Ljung (1974) closed-loop controller gain-switching identification and solving the joint covariance equations (FIML, optimal GMM, or minimum distance) for the mode-invariant plant slope `beta = {s3['beta_per_100mw']:.3f} MWh/hr per 100 MW`.

Response 1 made Independent step 1: Effective continuous fast-ramp headroom (MW) via bank-specific 0-96-hour AR(1) auto/cross-covariance nonlinear least squares (`C_eff = 123.89 MW` vs golden `{s1['C_eff_mw']:.2f} MW`, with Bank A `40.65`, Bank B `42.99`, and Bank C `40.25 MW` all inside band)."""

    md = f"""## Tags

Domain: Energy Systems and Utilities / Grid Reliability and Outage Analysis
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block, rejecting tiers T025, T050, T075, T125, and T150. Gross continuous converter fast-ramp headroom stands at {s1['C_eff_mw']:.2f} MW (Bank A {s1['Bank_A_mw']:.2f} MW, Bank B {s1['Bank_B_mw']:.2f} MW, Bank C {s1['Bank_C_mw']:.2f} MW), and projected 2028 annual net AESO clearing margin after scheduled Alberta battery additions reaches {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (Low-Wind {s2['Low_Wind_cad_mwh']:.1f}, Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f}, High-Wind {s2['High_Wind_cad_mwh']:.1f} CAD/MWh). Under binding open-loop Firm FFR dispatch without merchant governor back-off, expected annual forced curtailment reaches {s3['E_trip_025_mwh_yr']:,.0f} MWh/yr at T025, {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr at T100, and {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr at T125.{stump_block}

## Supplementary Questions

Deliverables are requested by file type (JSON bid summary, linked Excel workbook, and reproducible Python script); the filenames below are the illustrative golden deliverable filenames.

### bow_valley_2028_ffr_bid.json
Commercial JSON bid summary reporting the recommended tier, six-tier valuation curve, and underlying Schedule BV-FFR-2028 Section 2 fast-ramp headroom, clearing margin, and open-loop curtailment estimates.

1. Effective continuous fast-ramp headroom across the three converter banks (Schedule BV-FFR-2028 Section 2.1, MW):
a. Bank A gross continuous fast-ramp headroom: {s1['Bank_A_mw']:.2f} MW (band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW).
b. Bank B gross continuous fast-ramp headroom: {s1['Bank_B_mw']:.2f} MW (band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW).
c. Bank C gross continuous fast-ramp headroom: {s1['Bank_C_mw']:.2f} MW (band {s1['bands']['Bank_C_mw'][0]:.2f} to {s1['bands']['Bank_C_mw'][1]:.2f} MW).
d. Total facility effective fast-ramp headroom C_eff: {s1['C_eff_mw']:.2f} MW (band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW).

2. Projected 2028 AESO Firm FFR clearing prices by wind tranche and annual net bilateral margin (Schedule BV-FFR-2028 Section 2.2):
a. Projected 2028 Low-Wind clearing price: {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f} CAD/MWh).
b. Projected 2028 Moderate-Wind clearing price: {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f} CAD/MWh); High-Wind clearing price: {s2['High_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f} CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (band {s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f} CAD k/MW-yr).

3. Open-loop annual forced curtailment exposure under binding firm dispatch (Schedule BV-FFR-2028 Section 2.3, MWh/yr):
a. Open-loop annual forced curtailment at T025 E_trip(T025): {s3['E_trip_025_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_025_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_025_mwh_yr'][1]:,.0f} MWh/yr).
b. Open-loop annual forced curtailment at T100 E_trip(T100): {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_100_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_100_mwh_yr'][1]:,.0f} MWh/yr).
c. Open-loop annual forced curtailment at T125 E_trip(T125): {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr (band {s3['bands']['E_trip_125_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_125_mwh_yr'][1]:,.0f} MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Bank_Headroom_Analysis, Market_Clearing_Model, Curtailment_Risk_Model, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the input pack.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `bank_power_metering_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, recovering {etl['staged_rows']['bank_power_metering']:,d} continuous UTC bank-hours across Bank_A, Bank_B, and Bank_C after quarantining {etl['aborts_quarantined']['bank_power_metering']} fault rows, superseding {etl['duplicates_superseded']['bank_power_metering']:,d} replay packets, and converting {etl['raw_kw_packets']:,d} raw kW packets ({etl['retained_kw_packets']:,d} retained after deduplication) to MW.
2. Joined `cooling_manifold_telemetry_2025_2027.jsonl` on `(bank_id, hour_index)` across all {etl['staged_rows']['bank_power_metering']:,d} operating bank-hours and verified on the {s1['n_zero_checks']} scheduled cold-standby turnaround checks that calorimeter heat rejection sits at {s1['zero_mean_h']:+.4f} MWth (zero thermal intercept at zero load per Schedule BV-FFR-2028 Section 2.1).
3. Evaluated face-value net feeder export ({s1['hurried_C_eff_mw']:.2f} MW: Bank A {s1['hurried_Bank_A_mw']:.2f}, Bank B {s1['hurried_Bank_B_mw']:.2f}, Bank C {s1['hurried_Bank_C_mw']:.2f} MW), orthogonal PCA on `(P_net, H_cool)` ({s1['rigorous_C_eff_mw']:.2f} MW), and equal-thermal-factor `std(H)/std(P)` scaling ({s1['one_fact_C_eff_mw']:.2f} MW); the data rule all three out because net metering deducts behind-the-meter liquefaction load (`P_net = s_FFR - s_aux`), mean per-bank bivariate OLS (`slope = {s1['ols_slope_mean']:+.4f} MWth/MW`, `R^2 = {s1['ols_r2_mean']:.3f}`) blends both sources, orthogonal PCA imposes perpendicular axes on a non-orthogonal physical mixing matrix, and both streams have zero-kurtosis Gaussian marginals with distinct temporal persistence (minimum persistence gap `{s1['phi_gap_min']:.3f}`, max Frobenius-relative lag-1 cross-covariance symmetry error `|R1[0,1]-R1[1,0]|/||R1||_F = {s1['sym_err_max']:.4f}`).
4. Applied multi-lag second-order blind temporal unmixing (`R_1 R_0^-1` eigendecomposition per bank), labeling gross converter output by its positive `+dH/dP` eigenvector (mean `k_1 = {s1['k1_mean']:.4f} MWth/MW`) and behind-the-meter liquefaction draw by its negative `-dH/dP` eigenvector (mean `k_2 = {s1['k2_mean']:.4f} MWth/MW`), then inverted `(k_2 * mean(P_net) + mean(H_cool)) / (k_1 + k_2)` for each bank.
5. Result: Effective continuous fast-ramp headroom is Bank A {s1['Bank_A_mw']:.2f} MW (band {s1['bands']['Bank_A_mw'][0]:.2f} to {s1['bands']['Bank_A_mw'][1]:.2f} MW), Bank B {s1['Bank_B_mw']:.2f} MW (band {s1['bands']['Bank_B_mw'][0]:.2f} to {s1['bands']['Bank_B_mw'][1]:.2f} MW), Bank C {s1['Bank_C_mw']:.2f} MW (band {s1['bands']['Bank_C_mw'][0]:.2f} to {s1['bands']['Bank_C_mw'][1]:.2f} MW), and facility total C_eff {s1['C_eff_mw']:.2f} MW (band {s1['bands']['C_eff_mw'][0]:.2f} to {s1['bands']['C_eff_mw'][1]:.2f} MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all {etl['staged_rows']['aeso_clearing']:,d} continuous UTC settlement hours across Low_Wind ({s2['hist_hours']['Low_Wind']:,d} hr), Moderate_Wind ({s2['hist_hours']['Moderate_Wind']:,d} hr), and High_Wind ({s2['hist_hours']['High_Wind']:,d} hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone alignment intact.
2. Expanded the {s2['outage_blocks']} scheduled multi-day HVDC intertie maintenance blocks in `aeso_intertie_maintenance_2025_2027.csv` across BC, MATL, and Saskatchewan corridors ({s2['outage_hours']:,d} active derate hours) to hourly UTC planned derates `Z_t` and joined them on UTC `hour_index` to historical clearing and competing supply.
3. Tested standard OLS on `competing_ffr_supply_mw` with `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction slopes (yielding plausible negative slope {s2['beta_ols']:.4f} CAD/MWh per MW, `R^2 = {s2['r2_ols']:.3f}`, and 2028 R_net {s2['rigorous_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr) and historical tranche means (2028 R_net {s2['hurried_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr) against two-stage least squares using the same controls instrumented by `Z_t`: scheduled intertie maintenance lowers competing FFR supply strongly in the first stage ({s2['fs_slope']:.4f} MW per MW derate, partial F = {s2['fs_f']:,.1f}) and lifts clearing prices in the reduced form (+{s2['rf_slope']:.4f} CAD/MWh per MW derate), yielding structural supply slope {s2['beta_iv']:.4f} CAD/MWh per MW (magnitude {s2['beta_iv_abs']:.4f}) and Wu-Hausman endogeneity t = {s2['wh_t']:.1f} that decisively rejects OLS attenuation caused by unobserved real-time frequency stress.
4. Scored all {cst['hours_per_year']:,d} hours of `aeso_2028_wind_reserve_outlook.csv` (Low_Wind {s2['plan_2028_hours']['Low_Wind']:,d} hr, Moderate_Wind {s2['plan_2028_hours']['Moderate_Wind']:,d} hr, High_Wind {s2['plan_2028_hours']['High_Wind']:,d} hr, reflecting mean competing supply rising from {s2['mean_hist_supply_mw']:.1f} MW to {s2['mean_2028_supply_mw']:.1f} MW) with the 2SLS model over the full {cst['hours_per_year']:,d}-hour contract year per Schedule BV-FFR-2028 Section 2.2.
5. Result: Projected 2028 clearing prices are Low-Wind {s2['Low_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Low_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Low_Wind_cad_mwh'][1]:.1f}), Moderate-Wind {s2['Moderate_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['Moderate_Wind_cad_mwh'][0]:.1f} to {s2['bands']['Moderate_Wind_cad_mwh'][1]:.1f}), High-Wind {s2['High_Wind_cad_mwh']:.1f} CAD/MWh (band {s2['bands']['High_Wind_cad_mwh'][0]:.1f} to {s2['bands']['High_Wind_cad_mwh'][1]:.1f}), and projected 2028 annual net bilateral margin R_net is {s2['R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr (band {s2['bands']['R_net_cad_k_mw_yr'][0]:,.1f} to {s2['bands']['R_net_cad_k_mw_yr'][1]:,.1f} CAD k/MW-yr).

### Independent step 3: Open-loop annual forced curtailment exposure (MWh/yr)
1. Conformed `dcs_curtailment_log_2025_2027.csv` ({etl['staged_rows']['dcs_curtailment']:,d} continuous UTC hours) and `plant_dispatch_telemetry_2025_2027.csv` ({etl['staged_rows']['plant_dispatch']:,d} continuous UTC hours, spanning {s3['hrs_ge_100']:,d} hours at or above 100 MW and {s3['hrs_ge_125']:,d} hours at or above 125 MW) through `bow_valley_scada_historian_etl.py`, and joined all {s3['n_gov_blocks']} multi-day scheduled EMS governor firmware blocks (`G1_SOFT`, `G2_STANDARD`, `G3_FIRM`, `G4_TIGHT`) from `ems_governor_modes.db` on `hour_index`.
2. Partialed out observed `grid_thd_pct` within each governor mode and examined the empirical `(Var(L/100), Var(Y), Cov(L/100, Y))` second-moment trajectory across the four scheduled modes: mean dispatch stays flat near {s3['mean_load_mw']:.2f} MW across modes (mode-dummy 2SLS first-stage `F = {s3['f_mode_2sls']:.2f}`), confirming zero cross-mode mean shift while the covariance matrix rotates systematically with controller damping.
3. Evaluated pooled mean curtailment ({s3['hurried_E_trip_125_mwh_yr']:,.0f} MWh/yr flat), pooled linear OLS with THD and ambient controls (`R^2 = {s3['r2_ols']:.3f}`, pooled slope `{s3['beta_ols_per_100mw']:.3f}`), flexible quadratic spline plus THD and ambient controls (giving {s3['rigorous_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125), gentlest `G1_SOFT` within-mode OLS (`slope = {s3['beta_mode0_per_100mw']:.3f}`, giving {s3['one_fact_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125), constant-gain heteroskedastic Rigobon/Lewbel 7-parameter MLE (`beta = {s3['beta_rigobon_per_100mw']:.2f}`, rejected at overidentification LRT = {s3['lrt_rig']:.1f} on 5 df), and varying-plant-slope 7-parameter MLE (rejected at LRT = {s3['lrt_dual']:,.1f} on 5 df); all are ruled out by active closed-loop feedback and the 4-mode Ljung overidentification test (LRT = {s3['lrt_oid']:.2f} on 5 df).
4. Solved the 7-parameter Ljung (1974) 4-mode closed-loop Gaussian FIML over the 12 empirical within-mode covariance moments, recovering open-loop slope {s3['beta_per_100mw']:.3f} MWh/hr per 100 MW and baseline {s3['alpha_hr']:.4f} MWh/hr at mean grid THD, and evaluated open-loop annual curtailment over {cst['hours_per_year']:,d} binding firm hours per Schedule BV-FFR-2028 Section 2.3.
5. Result: Open-loop annual forced curtailment exposure is {s3['E_trip_025_mwh_yr']:,.0f} MWh/yr at T025 (band {s3['bands']['E_trip_025_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_025_mwh_yr'][1]:,.0f} MWh/yr), {s3['E_trip_100_mwh_yr']:,.0f} MWh/yr at T100 (band {s3['bands']['E_trip_100_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_100_mwh_yr'][1]:,.0f} MWh/yr), and {s3['E_trip_125_mwh_yr']:,.0f} MWh/yr at T125 (band {s3['bands']['E_trip_125_mwh_yr'][0]:,.0f} to {s3['bands']['E_trip_125_mwh_yr'][1]:,.0f} MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD {cst['P_pen_cad_per_mwh']:,.0f} per MWh`, `N_calls = {cst['N_calls_hr']:,.0f} hr/yr`, `sigma_op = {cst['sigma_op_mw']:.1f} MW`, `f_coinc = {cst['f_coinc']:.3f}`) yields expected 2028 net annual contract values of CAD {t_net['T025']:.2f} million at T025, CAD {t_net['T050']:.2f} million at T050, CAD {t_net['T075']:.2f} million at T075, CAD {t_net['T100']:.2f} million at T100, CAD {t_net['T125']:.2f} million at T125, and CAD {t_net['T150']:.2f} million at T150. Tier T100 maximizes expected net annual contract value by CAD {val['margin_over_T075_cad_m']:.2f} million over T075 and CAD {val['margin_over_T125_cad_m']:.2f} million over T125 (headroom flip threshold {val['c_flip_mw']:.2f} MW, {val['c_flip_gap_mw']:.2f} MW above facility C_eff). Replacing SOBI headroom with orthogonal PCA ({s1['rigorous_C_eff_mw']:.2f} MW) or raw net export ({s1['hurried_C_eff_mw']:.2f} MW) flips the selection down to {r_d1['call']} (CAD {r_d1['tiers'][r_d1['call']]:.2f} million vs T100 CAD {r_d1['tiers']['T100']:.2f} million; raw net export CAD {r_d1_raw['tiers'][r_d1_raw['call']]:.2f} million vs CAD {r_d1_raw['tiers']['T100']:.2f} million), while equal-factor `std(H)/std(P)` scaling ({s1['one_fact_C_eff_mw']:.2f} MW) flips up to {r_d1_1f['call']}; using standard OLS on competing supply pushes the selection up to {r_d2['call']} (CAD {r_d2['tiers'][r_d2['call']]:.2f} million vs T100 CAD {r_d2['tiers']['T100']:.2f} million); and using a flexible quadratic spline/OLS or gentlest Mode-0 OLS for curtailment pushes the selection up to {r_d3['call']} (CAD {r_d3['tiers'][r_d3['call']]:.2f} million vs T100 CAD {r_d3['tiers']['T100']:.2f} million; Mode-0 OLS CAD {r_d3_m0['tiers'][r_d3_m0['call']]:.2f} million vs T100 CAD {r_d3_m0['tiers']['T100']:.2f} million), whereas constant-gain Rigobon MLE overstates curtailment and (with curtailment floored at zero) flips down to {r_d3_rig['call']}.

## Alternative Answers / Paths

Valid routes:
1. All twelve multi-lag temporal SOBI and spectral/state-space unmixing estimators for fast-ramp headroom give facility C_eff = {s1['v1_range_mw'][0]:.2f} to {s1['v1_range_mw'][1]:.2f} MW (VAR(1) eigendecomposition {s1['variants_C_eff_mw']['golden']:.2f}, noise-free lag-2/lag-1 {s1['variants_C_eff_mw']['v_lag21']:.2f}, lag-3/lag-1 {s1['variants_C_eff_mw']['v_lag31']:.2f}, lag-2/lag-0 generalized eigendecomposition {s1['variants_C_eff_mw']['v_lag20_geig']:.2f}, symmetric generalized eigendecomposition {s1['variants_C_eff_mw']['v_sym_geig']:.2f}, Cardoso-Souloumiac JAD lags 1 to 6 {s1['variants_C_eff_mw']['v_sobi_jad']:.2f} and lags 2 to 8 {s1['variants_C_eff_mw']['v_sobi_2to8']:.2f}, Welch cross-spectral PSD {s1['variants_C_eff_mw']['v_spectral_psd']:.2f}, 2-factor Gaussian Whittle state-space MLE {s1['variants_C_eff_mw']['v_whittle_mle']:.2f}, pooled-bank SOBI {s1['variants_C_eff_mw']['v_pooled_banks']:.2f}, 1% Huber-Winsorized SOBI {s1['variants_C_eff_mw']['v_huber_cov']:.2f}, and 2026-2027 subsample SOBI {s1['variants_C_eff_mw']['v_sub_2026_27']:.2f}) and all select T100.
2. Overidentified three-corridor 2SLS ({s2['variants_R_net_2dp']['v_3corr_2sls']:,.2f} CAD k/MW-yr), exact three-corridor Anderson-Rubin LIML ({s2['variants_R_net_2dp']['v_liml_3corr']:,.2f}), and two-step heteroskedasticity-consistent three-corridor GMM ({s2['variants_R_net_2dp']['v_gmm_3corr']:,.2f}) all select T100.
3. Alternative causal IV specifications give R_net = {s2['v2_range_2dp'][0]:,.2f} to {s2['v2_range_2dp'][1]:,.2f} CAD k/MW-yr (per-tranche 2SLS {s2['variants_R_net_2dp']['v_per_tranche_2sls']:,.2f}, Huber-weighted 2SLS {s2['variants_R_net_2dp']['v_huber_2sls']:,.2f}, year-FE 2SLS {s2['variants_R_net_2dp']['v_year_fe_2sls']:,.2f}, binary outage Wald IV {s2['variants_R_net_2dp']['v_binary_wald']:,.2f}, plus quadratic-supply 2SLS at {s2['quad_2sls_R_net_cad_k_mw_yr']:,.1f}) and all select T100.
4. Alternative four-mode Ljung (1974) closed-loop estimators agree tightly inside the band: two-step optimal 12-moment GMM ({s3['variants_E_trip_125']['v_gmm_opt']:,.0f} MWh/yr at T125), equally-weighted minimum distance ({s3['variants_E_trip_125']['v_md_ew']:,.0f}), pooled-FWL FIML ({s3['variants_E_trip_125']['v_pfwl_fiml']:,.0f}), and unconditional FIML ignoring grid THD ({s3['variants_E_trip_125']['v_uncond_fiml']:,.0f}), all selecting T100.
5. All four leave-one-mode-out three-mode Ljung FIMLs ({s3['lomo_range_125'][0]:,.0f} to {s3['lomo_range_125'][1]:,.0f} MWh/yr at T125), 1% Huber-Winsorized covariance FIML ({s3['variants_E_trip_125']['v_huber_fiml']:,.0f}), and 2026-2027 subsample FIML ({s3['variants_E_trip_125']['v_sub_2026_27']:,.0f}) all select T100.
6. An open-loop quadratic load extension using Ljung-recovered exogenous dispatch innovations (`eta_hat = dx + K_hat_m * dY`) gives {s3['quad_ext_E_trip_025_mwh_yr']:,.0f} / {s3['quad_ext_E_trip_100_mwh_yr']:,.0f} / {s3['quad_ext_E_trip_125_mwh_yr']:,.0f} MWh/yr at T025/T100/T125, confirming linear open-loop load scaling and selecting T100.

Tempting wrong approaches:
1. Taking net bank export at face value ({s1['hurried_C_eff_mw']:.2f} MW), applying historical tranche-mean AESO clearing prices ({s2['hurried_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr), and using pooled mean curtailment ({s3['hurried_E_trip_125_mwh_yr']:,.0f} MWh/yr flat) selects {r_hur['call']} (CAD {r_hur['tiers'][r_hur['call']]:.2f} million vs T100 CAD {r_hur['tiers']['T100']:.2f} million); ruled out by the opposite-signed `+dH/dP` and `-dH/dP` SOBI eigenvectors and zero-load calorimeter baseline ({s1['zero_mean_h']:+.4f} MWth), the {s2['wh_t']:.1f} Wu-Hausman endogeneity statistic, and the 4-mode Ljung overidentification test (LRT = {s3['lrt_oid']:.2f} vs Rigobon LRT = {s3['lrt_rig']:.1f}).
2. Fitting orthogonal PCA on `(P_net, H_cool)` ({s1['rigorous_C_eff_mw']:.2f} MW), standard tranche-and-load OLS on competing supply ({s2['rigorous_R_net_cad_k_mw_yr']:,.1f} CAD k/MW-yr, `R^2 = {s2['r2_ols']:.3f}`), and a flexible quadratic spline plus THD and ambient controls ({s3['rigorous_E_trip_125_mwh_yr']:,.0f} MWh/yr at T125, linear OLS `R^2 = {s3['r2_ols']:.3f}`) selects {r_rig['call']} (CAD {r_rig['tiers'][r_rig['call']]:.2f} million vs T100 CAD {r_rig['tiers']['T100']:.2f} million; dropping Step 2 or Step 3 alone flips to {r_d2['call']}, and applying constant-gain Rigobon IV with curtailment floored at zero to Step 3 flips to {r_d3_rig['call']}); ruled out by non-orthogonal lag-1/lag-0 covariance eigenvectors, scheduled intertie first-stage F = {s2['fs_f']:,.1f} and Wu-Hausman t = {s2['wh_t']:.1f}, and 4-mode Ljung LRT = {s3['lrt_oid']:.2f} rejecting both Rigobon (LRT = {s3['lrt_rig']:.1f}) and varying-slope (LRT = {s3['lrt_dual']:,.1f}) rivals.
"""
    assert "\u2014" not in md, "Em dash forbidden in submission.md"
    assert "&" not in md, "Ampersand forbidden in submission.md"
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
