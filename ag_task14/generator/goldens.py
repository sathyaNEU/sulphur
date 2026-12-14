#!/usr/bin/env python3
"""
ag_task14 v6 -- Golden Deliverables, golden.zip, and submission.md Builder
Reads ONLY figures.json and produces:
  1. golden/nordfjord_winter2029_commitment_summary.json
  2. golden/nordfjord_winter2029_coverage_model.xlsx       (7 domain-native sheets, live Excel formulas, postprocess)
  3. golden/nordfjord_psh_winter2029_etl.py                (reproducible standalone engineering script)
  4. golden.zip                                            (postprocess.zip_folder, Europe/Oslo clock)
  5. submission.md                                         (2026-12-07 4-block format, zero typed figures)
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import postprocess  # noqa: E402

ORG_NAME = "Nordfjord Kraftsamband AS"
UTC_TZ = dt.timezone.utc

GOLDEN_STAMPS = {
    "nordfjord_winter2029_commitment_summary.json": dt.datetime(2028, 2, 17, 15, 10, 0, tzinfo=UTC_TZ),
    "nordfjord_winter2029_coverage_model.xlsx": dt.datetime(2028, 2, 17, 14, 40, 0, tzinfo=UTC_TZ),
    "nordfjord_psh_winter2029_etl.py": dt.datetime(2028, 2, 17, 13, 55, 0, tzinfo=UTC_TZ),
}


# =============================================================================
# 1. TRADING JSON SETTLEMENT SUMMARY
# =============================================================================

def _write_commitment_json(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    s1d = figs["step1_diagnostics"]
    s2d = figs["step2_diagnostics"]
    s3d = figs["step3_diagnostics"]
    cc = figs["contract_constants"]
    b = figs["bands"]
    acr_lo, acr_hi = cc["acr_lines"]
    g1_lo, g1_hi = cc["g1_lines"]
    g2_lo, g2_hi = cc["g2_lines"]

    band = figs["commitment_band"]
    mw = figs["commitment_block_mw"]
    rec_text = (
        f"Certify {band} ({mw} MW Winter 2028/29 bilateral firm peak-shaving commitment block) "
        f"for Nordfjord Kraftsamband AS at Storevatn Pumped-Storage Station. "
        f"Certified Net Arbitrage Coverage Ratio ACR_2029 = {figs['acr_2029']:.4f} sits inside the "
        f"[{acr_lo:.2f}, {acr_hi:.2f}) COMMIT_REDUCED corridor (margin {figs['acr_margin_below_full']:.4f} below COMMIT_FULL "
        f"and +{figs['acr_margin_above_decline']:.4f} above DECLINE_MERCHANT), supported by "
        f"G1_Energy_Spread_Cov = {figs['g1_energy_spread_cov']:.4f}, G2_Firm_Capture_Yield = {figs['g2_firm_capture_yield']:.4f}, "
        f"eta_rt = {figs['s1_eta_rt']:.4f}, M_capture = {figs['s2_m_capture']:.4f}, and A_firm = {figs['s3_a_firm']:.4f}."
    )

    payload = {
        "document_header": {
            "entity": ORG_NAME,
            "facility": "Storevatn Pumped-Storage Station (NK_STOREVATN)",
            "bidding_zone": "NO5",
            "currency": "NOK",
            "term_sheet_reference": "NK-PSH-2029",
            "effective_as_of": figs["as_of"],
            "contract_horizon": "2028-11-01 to 2029-03-31 (Winter 2028/29)",
        },
        "recommendation": rec_text,
        "certified_decision": {
            "commitment_band": band,
            "firm_commitment_mw": mw,
            "target_delivery_block_gwh": cc["target_block_gwh"],
            "acr_2029": figs["acr_2029"],
            "acr_thresholds": {"commit_reduced_min": acr_lo, "commit_full_min": acr_hi},
            "acr_margin_below_full": figs["acr_margin_below_full"],
            "acr_margin_above_decline": figs["acr_margin_above_decline"],
            "g1_energy_spread_cov": figs["g1_energy_spread_cov"],
            "g1_thresholds": {"commit_reduced_min": g1_lo, "commit_full_min": g1_hi},
            "g2_firm_capture_yield": figs["g2_firm_capture_yield"],
            "g2_thresholds": {"commit_reduced_min": g2_lo, "commit_full_min": g2_hi},
        },
        "stage_1_hydraulic_efficiency": {
            "eta_rt": figs["s1_eta_rt"],
            "eta_rt_band": b["s1_eta_rt"],
            "mean_natural_alpine_inflow_mwh_day": figs["s1_e_nat_mwh_day"],
            "gross_pumping_input_250gwh_block_gwh": figs["s1_pump_req_gwh"],
            "reference_head_m": cc["reference_head_m"],
            "conformed_12h_shifts": figs["counts"]["n_station_shifts"],
            "operating_days": figs["counts"]["n_operating_days"],
            "diagnostics": {
                "lewbel_first_stage_f_stat": s1d["lewbel_first_stage_f"],
                "linear_iv_f_sd_weak": s1d["linear_iv_f_sd"],
                "linear_iv_f_mean_weak": s1d["linear_iv_f_mean"],
                "hansen_j_pvalue": s1d["hansen_j_p"],
                "sq_resid_vol_corr_ols_pvalue": s1d["bp_ols_p"],
                "sq_resid_vol_corr_gmm_pvalue": s1d["bp_gmm_p"],
                "bp_3df_ols_lm": s1d["bp3_ols_lm"],
                "bp_3df_gmm_pvalue": s1d["bp3_gmm_p"],
                "weather_ols_eta_biased": s1d["shortcuts"]["weather_ols"],
                "weather_ols_r2": s1d["r2_ols"],
                "q4_high_vol_ols_biased": s1d["shortcuts"]["q4_high_vol_ols"],
            },
            "alternative_estimators": s1d["variants"],
        },
        "stage_2_uniform_clearing": {
            "m_capture": figs["s2_m_capture"],
            "m_capture_band": b["s2_m_capture"],
            "expected_uniform_clearing_price_nok_mwh": figs["s2_e_c15_nok_mwh"],
            "expected_five_bidder_cost_spread_nok_mwh": figs["s2_rival_cost_range_nok_mwh"],
            "winter_offpeak_pumping_price_mean_nok_mwh": figs["s2_p_pump_offpeak_nok_mwh"],
            "competing_rivals_winter_2029": cc["n_rivals_2029"],
            "conformed_auctions_total": figs["counts"]["n_auctions_total"],
            "winter_offpeak_hours": figs["counts"]["n_winter_offpeak_hours"],
            "diagnostics": {
                "within_auction_log_bid_corr": s2d["within_auction_log_bid_corr"],
                "within_auction_log_bid_p": s2d["within_auction_log_bid_p"],
                "cross_n_ea_rel_spread": s2d["cross_n_ea_rel_spread"],
                "n5_pab_winning_bid_biased_nok_mwh": s2d["shortcuts"]["n5_pab_win_price"],
                "iid_ipv_biased_price_nok_mwh": s2d["shortcuts"]["iid_ipv_r218_price"],
                "iid_ipv_biased_spread_nok_mwh": s2d["shortcuts"]["iid_ipv_r218_range"],
            },
            "alternative_deconvolution_estimators": s2d["variants"],
        },
        "stage_3_overhaul_availability": {
            "a_firm_winter_2029": figs["s3_a_firm"],
            "a_firm_band": b["s3_a_firm"],
            "equilibrium_monthly_overhaul_rate": figs["s3_oh_rate_w29"],
            "steady_state_mean_wear_state": figs["s3_mean_wear_w29"],
            "planned_overhaul_downtime_share": s3d["w29_planned_downtime"],
            "expected_forced_outage_share": s3d["w29_forced_unavail"],
            "discount_factor_beta": cc["beta_discount"],
            "outage_penalty_multiplier_w29": cc["lambda_W29"],
            "conformed_unit_months": figs["counts"]["n_panel_unit_months"],
            "diagnostics": {
                "theta1_structural": s3d["theta1_nfxp"],
                "overhaul_cost_rc_structural": s3d["rc_nfxp"],
                "lrt_dynamic_vs_myopic_2dll": s3d["lrt_vs_myopic_2dll"],
                "fixed_policy_high_head_avail_biased": s3d["shortcuts"]["fixed_policy_high_head"],
                "myopic_beta0_avail_biased": s3d["shortcuts"]["myopic_beta0"],
            },
            "alternative_ddc_estimators": s3d["variants"],
        },
        "conformation_audit_summary": {
            "pipeline_release": figs["etl_audit"]["pipeline_version"],
            "health_checks": figs["etl_audit"]["health_summary"],
            "control_totals": figs["etl_audit"]["control_totals"],
            "clock_stats": figs["etl_audit"]["clock_stats"],
            "out_of_scope_excluded_files": [
                "aurland_sister_station_benchmark_2025_2027.csv",
                "nordpool_no2_spot_clearing_archive_2025_2027.csv",
                "sogn_snowpack_lidar_transects_2027.csv",
                "vestland_municipal_water_rights_concession_2028.xlsx",
            ],
        },
        "deliverable_pointers": {
            "trading_json_summary": "nordfjord_winter2029_commitment_summary.json",
            "underwriting_workbook": "nordfjord_winter2029_coverage_model.xlsx",
            "engineering_reproduction_script": "nordfjord_psh_winter2029_etl.py",
        },
    }

    out = golden_dir / "nordfjord_winter2029_commitment_summary.json"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return out


# =============================================================================
# 2. FORMULA-DRIVEN UNDERWRITING EXCEL WORKBOOK (7 DOMAIN-NATIVE SHEETS)
# =============================================================================

def _wb_styles() -> dict:
    thin = Side(style="thin", color="CBD2D9")
    med_b = Side(style="medium", color="102A43")
    return {
        "title_font": Font(name="Calibri", size=13, bold=True, color="102A43"),
        "banner_font": Font(name="Calibri", size=10.5, bold=True, color="102A43"),
        "sec_font": Font(name="Calibri", size=10.5, bold=True, color="1B3B5A"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "body_font": Font(name="Calibri", size=10, color="1F2933"),
        "bold_font": Font(name="Calibri", size=10, bold=True, color="1F2933"),
        "hdr_fill": PatternFill("solid", fgColor="1B3B5A"),
        "sub_fill": PatternFill("solid", fgColor="D9E2EC"),
        "banner_fill": PatternFill("solid", fgColor="E6F0FA"),
        "zebra_fill": PatternFill("solid", fgColor="F7FAFC"),
        "hi_fill": PatternFill("solid", fgColor="E6F4EA"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "total_border": Border(left=thin, right=thin, top=thin, bottom=med_b),
    }


def _fmt_hdr(ws, row_idx: int, ncols: int, st: dict) -> None:
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.font = st["hdr_font"]
        cell.fill = st["hdr_fill"]
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = st["border"]


def _fmt_body_rows(ws, start_r: int, end_r: int, ncols: int, st: dict, num_fmts: Dict[int, str] | None = None) -> None:
    for r in range(start_r, end_r + 1):
        zebra = ((r - start_r) % 2 == 1)
        for c in range(1, ncols + 1):
            cell = ws.cell(row=r, column=c)
            if cell.font.bold is not True:
                cell.font = st["body_font"]
            if zebra and cell.fill.fill_type is None:
                cell.fill = st["zebra_fill"]
            cell.border = st["border"]
            if num_fmts and c in num_fmts:
                cell.number_format = num_fmts[c]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)


def _autosize(ws, min_w: int = 12, max_w: int = 46) -> None:
    for col in ws.columns:
        col_l = get_column_letter(col[0].column)
        w = min_w
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            if val.startswith("="):
                w = max(w, 15)
            else:
                w = max(w, min(max_w, len(val) + 3))
        ws.column_dimensions[col_l].width = w


def _write_coverage_workbook(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    st = _wb_styles()
    s1d = figs["step1_diagnostics"]
    s2d = figs["step2_diagnostics"]
    s3d = figs["step3_diagnostics"]
    cc = figs["contract_constants"]
    etla = figs["etl_audit"]
    ct = etla["control_totals"]
    acr_lo, acr_hi = cc["acr_lines"]
    g1_lo, g1_hi = cc["g1_lines"]
    g2_lo, g2_hi = cc["g2_lines"]

    wb = openpyxl.Workbook()

    # ------------------------------------------------------------------
    # TAB 1: Commitment_Summary (active opening sheet)
    # ------------------------------------------------------------------
    ws_sum = wb.active
    ws_sum.title = "Commitment_Summary"
    ws_sum["A1"] = "NORDFJORD KRAFTSAMBAND AS -- WINTER 2028/29 PEAK-SHAVING CERTIFICATION"
    ws_sum["A1"].font = st["title_font"]
    ws_sum.merge_cells("A1:F1")

    ws_sum["A2"] = "Storevatn Pumped-Storage Station (NO5) | Term Sheet NK-PSH-2029 | Effective As-Of 2028-02-18"
    ws_sum["A2"].font = st["body_font"]
    ws_sum.merge_cells("A2:F2")

    ws_sum["A4"] = (
        f"CERTIFIED RECOMMENDATION: Lock in {figs['commitment_band']} ({figs['commitment_block_mw']} MW bilateral firm "
        f"peak-shaving block) for Winter 2028/29; ACR_2029 = {figs['acr_2029']:.4f} sits inside [{acr_lo:.2f}, {acr_hi:.2f})."
    )
    ws_sum["A4"].font = st["banner_font"]
    ws_sum["A4"].fill = st["banner_fill"]
    ws_sum["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws_sum.merge_cells("A4:F4")
    ws_sum.row_dimensions[4].height = 28

    ws_sum.append([])
    ws_sum.append(["Certification Metric", "Symbol", "Certified Value", "Unit / Corridor", "Source Sheet", "Status"])
    _fmt_hdr(ws_sum, 6, 6, st)

    # Live formula links from stage tabs (rows 7..16)
    ws_sum.append(["Hydraulic round-trip conversion efficiency", "eta_rt", "=Hydraulic_Efficiency!C7", "MWh out / MWh pump", "Hydraulic_Efficiency", "Estimated"])
    ws_sum.append(["Winter 2028/29 peak-to-pump capture ratio", "M_capture", "=Uniform_Clearing!C9", "NOK/MWh ratio", "Uniform_Clearing", "Estimated"])
    ws_sum.append(["Winter 2028/29 firm turbine availability", "A_firm", "=Overhaul_Availability!C10", "Availability fraction", "Overhaul_Availability", "Estimated"])
    ws_sum.append(["Energy Spread Coverage Gate", "G1_Energy_Spread_Cov", "=C7*C8", f"[{g1_lo:.2f}, {g1_hi:.2f}) corridor", "Live formula", f'=IF(C10>={g1_hi:.2f},"FULL_BAND",IF(C10>={g1_lo:.2f},"REDUCED_BAND","DECLINE_BAND"))'])
    ws_sum.append(["Firm Capture Yield Gate", "G2_Firm_Capture_Yield", "=C8*C9", f"[{g2_lo:.2f}, {g2_hi:.2f}) corridor", "Live formula", f'=IF(C11>={g2_hi:.2f},"FULL_BAND",IF(C11>={g2_lo:.2f},"REDUCED_BAND","DECLINE_BAND"))'])
    ws_sum.append(["Binding Net Arbitrage Coverage Ratio", "ACR_2029", "=C7*C8*C9", f"[{acr_lo:.2f}, {acr_hi:.2f}) corridor", "Live formula", f'=IF(C12>={acr_hi:.2f},"COMMIT_FULL",IF(C12>={acr_lo:.2f},"COMMIT_REDUCED","DECLINE_MERCHANT"))'])
    ws_sum.append(["Certified Winter 2028/29 Commitment Band", "Band", "=F12", "Term Sheet Sec 3.1", "Binding classifier", "CERTIFIED"])
    ws_sum.append(["Certified Bilateral Firm Capacity Block", "Block_MW", '=IF(C13="COMMIT_FULL",320,IF(C13="COMMIT_REDUCED",200,0))', "MW firm block", "Live formula", "CERTIFIED"])
    ws_sum.append([f"Margin below COMMIT_FULL floor ({acr_hi:.2f})", "Gap_Full", f"={acr_hi:.2f}-C12", "ratio units", "Live formula", "Headroom"])
    ws_sum.append([f"Margin above DECLINE_MERCHANT floor ({acr_lo:.2f})", "Gap_Decline", f"=C12-{acr_lo:.2f}", "ratio units", "Live formula", "Buffer"])
    _fmt_body_rows(ws_sum, 7, 16, 6, st, num_fmts={3: "0.0000"})
    ws_sum["C13"].number_format = "@"
    ws_sum["C14"].number_format = "#,##0"
    for r_hi in (12, 13, 14):
        for c in range(1, 7):
            ws_sum.cell(r_hi, c).fill = st["hi_fill"]
            ws_sum.cell(r_hi, c).font = st["bold_font"]

    ws_sum.append([])
    ws_sum.append(["Supporting Stage Quantities", "Symbol", "Certified Value", "Unit", "Estimator Range", "Reference Tab"])
    _fmt_hdr(ws_sum, 18, 6, st)
    ws_sum.append(["Mean natural alpine catchment inflow", "E_nat", "=Hydraulic_Efficiency!C8", "MWh/day", f"{figs['bands']['s1_e_nat_mwh_day'][0]:.1f} to {figs['bands']['s1_e_nat_mwh_day'][1]:.1f}", "Hydraulic_Efficiency"])
    ws_sum.append(["Gross pumping energy for 250 GWh winter block", "E_pump_req", "=Hydraulic_Efficiency!C9", "GWh", f"{figs['bands']['s1_pump_req_gwh'][0]:.1f} to {figs['bands']['s1_pump_req_gwh'][1]:.1f}", "Hydraulic_Efficiency"])
    ws_sum.append(["Expected Winter 2028/29 Uniform clearing price", "E[C_(1:5)]", "=Uniform_Clearing!C7", "NOK/MWh", f"{figs['bands']['s2_e_c15_nok_mwh'][0]:.1f} to {figs['bands']['s2_e_c15_nok_mwh'][1]:.1f}", "Uniform_Clearing"])
    ws_sum.append(["Expected within-tender 5-bidder cost spread", "E[C_(5:5)-C_(1:5)]", "=Uniform_Clearing!C10", "NOK/MWh", f"{figs['bands']['s2_rival_cost_range_nok_mwh'][0]:.1f} to {figs['bands']['s2_rival_cost_range_nok_mwh'][1]:.1f}", "Uniform_Clearing"])
    ws_sum.append(["Conformed winter off-peak pumping price mean", "P_pump", "=Uniform_Clearing!C8", "NOK/MWh", "7,200 winter hours", "Uniform_Clearing"])
    ws_sum.append(["Winter 2028/29 equilibrium monthly overhaul rate", "OH_rate", "=Overhaul_Availability!C7", "per unit-month", f"{figs['bands']['s3_oh_rate_w29'][0]:.4f} to {figs['bands']['s3_oh_rate_w29'][1]:.4f}", "Overhaul_Availability"])
    ws_sum.append(["Winter 2028/29 steady-state mean wear index", "E[x_W29]", "=Overhaul_Availability!C11", "states (0..19)", f"{figs['bands']['s3_mean_wear_w29'][0]:.3f} to {figs['bands']['s3_mean_wear_w29'][1]:.3f}", "Overhaul_Availability"])
    _fmt_body_rows(ws_sum, 19, 25, 6, st, num_fmts={3: "#,##0.0000"})
    _autosize(ws_sum)

    # ------------------------------------------------------------------
    # TAB 2: Hydraulic_Efficiency
    # ------------------------------------------------------------------
    ws_s1 = wb.create_sheet("Hydraulic_Efficiency")
    ws_s1["A1"] = "STAGE 1: STOREVATN HYDRAULIC ROUND-TRIP CONVERSION EFFICIENCY (eta_rt)"
    ws_s1["A1"].font = st["title_font"]
    ws_s1.merge_cells("A1:E1")
    ws_s1["A2"] = "Conformed 12-hour shift SCADA energy balance (2,160 shifts) paired with Statnett NO5 hourly telemetry (26,280 hours)"
    ws_s1.merge_cells("A2:E2")
    ws_s1.append([])
    ws_s1.append(["Filed Reference Constants", "Value", "Unit", "Source", "Notes"])
    _fmt_hdr(ws_s1, 4, 5, st)
    ws_s1.append(["Reference head (Storevatn Upper)", cc["reference_head_m"], "m", "Term Sheet Sec 2.1", "Control baseline"])
    ws_s1.append(["Winter 2028/29 target turbine delivery block", cc["target_block_gwh"], "GWh", "Term Sheet Sec 2.1", "Contract volume"])
    _fmt_body_rows(ws_s1, 5, 6, 5, st, num_fmts={2: "#,##0.0"})

    # Rows 7..13: Core Stage 1 estimates (C7 = eta_rt, C8 = E_nat, C9 = pump_req)
    ws_s1.cell(7, 1, "Certified hydraulic round-trip efficiency (Lewbel 2-step GMM)")
    ws_s1.cell(7, 2, "eta_rt")
    ws_s1.cell(7, 3, figs["s1_eta_rt"])
    ws_s1.cell(7, 4, "MWh out / MWh pump")
    ws_s1.cell(7, 5, f"2,160 active 12-hour shifts (min E_pump = {figs['counts']['min_shift_pump_mwh']:.1f} MWh)")
    ws_s1.cell(8, 1, "Mean daily natural alpine catchment inflow at 420.0 m head")
    ws_s1.cell(8, 2, "E_nat")
    ws_s1.cell(8, 3, figs["s1_e_nat_mwh_day"])
    ws_s1.cell(8, 4, "MWh/day")
    ws_s1.cell(8, 5, "Twice mean shift residual balance at 420.0 m head")
    ws_s1.cell(9, 1, "Gross pumping energy required for 250.0 GWh delivery block")
    ws_s1.cell(9, 2, "E_pump_req")
    ws_s1.cell(9, 3, "=B6/C7")
    ws_s1.cell(9, 4, "GWh")
    ws_s1.cell(9, 5, "Live formula: 250.0 / eta_rt")
    ws_s1.cell(10, 1, "Lewbel second-moment first-stage F-statistic")
    ws_s1.cell(10, 2, "F_lewbel")
    ws_s1.cell(10, 3, s1d["lewbel_first_stage_f"])
    ws_s1.cell(10, 4, "F(3, n-k)")
    ws_s1.cell(10, 5, f"Strong variance modulation vs weak linear F_sd={s1d['linear_iv_f_sd']:.2f}, F_mean={s1d['linear_iv_f_mean']:.2f}")
    ws_s1.cell(11, 1, "Hansen J overidentification test p-value (df=2)")
    ws_s1.cell(11, 2, "J_p")
    ws_s1.cell(11, 3, s1d["hansen_j_p"])
    ws_s1.cell(11, 4, "p-value")
    ws_s1.cell(11, 5, "Consistent across wind imbalance, intertie ramp, and spread delta")
    ws_s1.cell(12, 1, "Structural squared-residual homoskedasticity check (Lewbel GMM)")
    ws_s1.cell(12, 2, "BP_gmm_p")
    ws_s1.cell(12, 3, s1d["bp_gmm_p"])
    ws_s1.cell(12, 4, "p-value")
    ws_s1.cell(12, 5, f"r = {s1d['bp_gmm_r']:.4f} (3-df BP p = {s1d['bp3_gmm_p']:.4f}) vs OLS r = {s1d['bp_ols_r']:.4f} (p = {s1d['bp_ols_p']:.2e}, 3-df LM = {s1d['bp3_ols_lm']:.2f})")
    ws_s1.cell(13, 1, "Weather-controlled OLS R-squared (unshuffled 5-fold CV favors OLS)")
    ws_s1.cell(13, 2, "R2_ols")
    ws_s1.cell(13, 3, s1d["r2_ols"])
    ws_s1.cell(13, 4, "R^2")
    ws_s1.cell(13, 5, f"Unshuffled 5-fold CV RMSE OLS {s1d['cv5_rmse_ols_mwh']:.1f} vs Lewbel GMM {s1d['cv5_rmse_lewbel_mwh']:.1f} MWh/shift")
    _fmt_body_rows(ws_s1, 7, 13, 5, st, num_fmts={3: "#,##0.0000"})

    ws_s1.append([])
    ws_s1.append(["Stage 1 Estimator Comparison", "Specification", "eta_rt", "Pump Input (GWh)", "Assessment"])
    _fmt_hdr(ws_s1, 15, 5, st)
    s1_rows = [
        ("Lewbel 2-Step GMM (Primary)", "Demeaned shift variances SD^2 x pumping residuals (FWL)", s1d["variants"]["golden"], "=B6/C16", "Certified basis"),
        ("Lewbel 2SLS (Z^2)", "Generated-instrument 2SLS on shift variances SD^2", s1d["variants"]["v_lewbel_2sls"], "=B6/C17", "Consistent valid estimator"),
        ("Lewbel 2SLS (Linear Z)", "Generated-instrument 2SLS on unsquared shift SDs", s1d["variants"]["v_lewbel_linz"], "=B6/C18", "Consistent valid estimator"),
        ("Lewbel 2SLS (Hourly MAD)", "Generated-instrument 2SLS using shift MAD dispersion", s1d["variants"]["v_lewbel_mad"], "=B6/C19", "Consistent valid estimator"),
        ("Rigobon Tercile Regime IV", "Top vs bottom volatility tercile covariance difference", s1d["variants"]["v_rigobon_regime"], "=B6/C20", "Consistent valid estimator"),
        ("Heteroskedastic Bivariate MLE", "Full-information heteroskedastic Gaussian likelihood", s1d["variants"]["v_hetero_mle"], "=B6/C21", "Consistent valid estimator"),
        ("Q4 High-Volatility OLS", "Top-quartile volatility subset OLS without differencing", s1d["shortcuts"]["q4_high_vol_ols"], "=B6/C22", "Biased upward (retains inflow confounding)"),
        ("Weather-Controlled OLS", "Shift + head + Bergen precip + basin fill + month", s1d["shortcuts"]["weather_ols"], "=B6/C23", "Biased upward (simultaneous inflow endogeneity)"),
        ("Raw Station Energy Ratio", "Total net output / total pumping", s1d["shortcuts"]["raw_bus_ratio"], "=B6/C24", "Biased upward (conflates natural alpine inflow)"),
    ]
    for r_data in s1_rows:
        ws_s1.append(list(r_data))
    _fmt_body_rows(ws_s1, 16, 24, 5, st, num_fmts={3: "0.0000", 4: "#,##0.00"})
    _autosize(ws_s1)

    # ------------------------------------------------------------------
    # TAB 3: Uniform_Clearing
    # ------------------------------------------------------------------
    ws_s2 = wb.create_sheet("Uniform_Clearing")
    ws_s2["A1"] = "STAGE 2: WINTER 2028/29 UNIFORM MARGINAL CLEARING CAPTURE RATIO (M_capture)"
    ws_s2["A1"].font = st["title_font"]
    ws_s2.merge_cells("A1:E1")
    ws_s2["A2"] = "Nord Pool NO5 D+14_FINAL Pay-As-Bid archive (3,600 auctions, 14,400 lots) and winter off-peak prices (7,200 hours)"
    ws_s2.merge_cells("A2:E2")
    ws_s2.append([])
    ws_s2.append(["Market Clearing Parameter", "Symbol", "Value", "Unit", "Basis"])
    _fmt_hdr(ws_s2, 4, 5, st)
    ws_s2.append(["Winter 2028/29 competing thermal/peaker count", "N_rivals", cc["n_rivals_2029"], "bidders", "Term Sheet Sec 2.2"])
    ws_s2.append(["Conformed historical winter Pay-As-Bid tenders", "N_auc", figs["counts"]["n_auctions_total"], "auctions", "1,200 each at N=3, 4, 5"])
    ws_s2.append(["Expected Winter 2028/29 Uniform clearing price", "E[C_(1:5)]", figs["s2_e_c15_nok_mwh"], "NOK/MWh", "Pairwise-ECF common-shock structural deconvolution"])
    ws_s2.append(["Conformed 2025-2027 winter off-peak pump price mean", "P_pump", figs["s2_p_pump_offpeak_nok_mwh"], "NOK/MWh", "7,200 NOK-conformed winter off-peak hours"])
    ws_s2.append(["Certified Peak-to-Pump Capture Ratio", "M_capture", "=C7/C8", "ratio", "Live formula: E[C_(1:5)] / P_pump"])
    ws_s2.append(["Expected 5-bidder within-tender marginal cost spread", "E[C_(5:5)-C_(1:5)]", figs["s2_rival_cost_range_nok_mwh"], "NOK/MWh", "Deconvolved E[A] * E[X_(5:5) - X_(1:5)]"])
    ws_s2.append(["Within-auction pairwise log-bid correlation", "rho_within", s2d["within_auction_log_bid_corr"], "Pearson r", f"p = {s2d['within_auction_log_bid_p']:.2e} (rejects i.i.d. IPV)"])
    ws_s2.append(["Cross-N implied common-shock mean relative spread", "EA_spread", s2d["cross_n_ea_rel_spread"], "rel fraction", "Confirms invariant common-vs-private decomposition across N=3,4,5"])
    _fmt_body_rows(ws_s2, 5, 12, 5, st, num_fmts={3: "#,##0.0000"})

    ws_s2.append([])
    ws_s2.append(["Stage 2 Estimator Comparison", "Specification", "E[C_(1:5)] NOK/MWh", "M_capture", "Assessment"])
    _fmt_hdr(ws_s2, 14, 5, st)
    s2_rows = [
        ("Pairwise-ECF LogNormal (Primary)", "Distribution-free-in-A pairwise log-bid ECF inversion", s2d["variants_ec15"]["golden"], "=C15/$C$8", "Certified basis"),
        ("Pairwise-Variance LogNormal", "Unbiased within-auction log-bid variance inversion", s2d["variants_ec15"]["v_pair_var_ln"], "=C16/$C$8", "Consistent valid estimator"),
        ("Pairwise-Variance Gamma", "Gamma private-cost law via within-auction variance", s2d["variants_ec15"]["v_pair_var_gam"], "=C17/$C$8", "Consistent valid estimator"),
        ("Pairwise-Variance Inverse-Gaussian", "Inverse-Gaussian private-cost law via variance", s2d["variants_ec15"]["v_pair_var_ig"], "=C18/$C$8", "Consistent valid estimator"),
        ("Pairwise-ECF Gamma", "Gamma private-cost law via pairwise ECF", s2d["variants_ec15"]["v_pair_ecf_gam"], "=C19/$C$8", "Consistent valid estimator"),
        ("Adaptive Gauss-Hermite RE-MLE", "Full joint random-effects LogNormal likelihood", s2d["variants_ec15"]["v_re_mle_ln"], "=C20/$C$8", "Consistent valid estimator"),
        ("Empirical N=5 Pay-As-Bid Mean", "Unadjusted historical winning bid B_(1:5)", s2d["shortcuts"]["n5_pab_win_price"], "=C21/$C$8", "Biased upward (retains first-price bid shading)"),
        ("Within-Auction Demeaned GPV", "Naive log-demeaning without (N-1)/N deconvolution", s2d["shortcuts"]["demeaned_gpv_price"], "=C22/$C$8", "Biased downward (understates private spread)"),
        ("Textbook i.i.d. IPV (Total Var)", "Pooled symmetric i.i.d. LogNormal IPV ignoring common shock A_t", s2d["shortcuts"]["iid_ipv_r218_price"], "=C23/$C$8", f"Biased downward (inflates spread to {s2d['shortcuts']['iid_ipv_r218_range']:.1f} NOK/MWh)"),
    ]
    for r_data in s2_rows:
        ws_s2.append(list(r_data))
    _fmt_body_rows(ws_s2, 15, 23, 5, st, num_fmts={3: "#,##0.00", 4: "0.0000"})
    _autosize(ws_s2)

    # ------------------------------------------------------------------
    # TAB 4: Overhaul_Availability
    # ------------------------------------------------------------------
    ws_s3 = wb.create_sheet("Overhaul_Availability")
    ws_s3["A1"] = "STAGE 3: WINTER 2028/29 FIRM TURBINE AVAILABILITY & OVERHAUL EQUILIBRIUM (A_firm)"
    ws_s3["A1"].font = st["title_font"]
    ws_s3.merge_cells("A1:E1")
    ws_s3["A2"] = "24 reversible Francis units (12 LOW_HEAD, 12 HIGH_HEAD; 8,400 unit-months) re-optimized for Winter 2028/29 duty"
    ws_s3.merge_cells("A2:E2")
    ws_s3.append([])
    ws_s3.append(["Overhaul Equilibrium Parameter", "Symbol", "Value", "Unit", "Source / Basis"])
    _fmt_hdr(ws_s3, 4, 5, st)
    ws_s3.append(["Corporate monthly discount factor", "beta", cc["beta_discount"], "per month", "Term Sheet Sec 2.3"])
    ws_s3.append(["Planned preventive overhaul downtime fraction", "dt_oh", cc["overhaul_downtime"], "unit-month", "Term Sheet Sec 2.3"])
    ws_s3.append(["Winter 2028/29 equilibrium monthly overhaul rate", "OH_rate", figs["s3_oh_rate_w29"], "prob/month", "Bellman stationary equilibrium (lambda_W29=5.4)"])
    ws_s3.append(["Winter 2028/29 planned overhaul downtime share", "Unavail_OH", "=C6*C7", "fraction", "Live formula: dt_oh * OH_rate"])
    ws_s3.append(["Winter 2028/29 expected forced outage share", "Unavail_F", s3d["w29_forced_unavail"], "fraction", "Stationary E[(1-p(x))*(0.004 + 0.003*x)]"])
    ws_s3.append(["Certified Winter 2028/29 Firm Availability", "A_firm", "=1-C8-C9", "fraction", "Live formula: 1 - Unavail_OH - Unavail_F"])
    ws_s3.append(["Winter 2028/29 steady-state mean wear state", "E[x_W29]", figs["s3_mean_wear_w29"], "states (0..19)", "Stationary Markov distribution"])
    ws_s3.append(["Structural wear-cost parameter (Logit NFXP)", "theta_1", s3d["theta1_nfxp"], "utility/state", "Joint LOW_HEAD + HIGH_HEAD MLE"])
    ws_s3.append(["Structural preventive overhaul cost (Logit NFXP)", "RC", s3d["rc_nfxp"], "utility units", "Joint LOW_HEAD + HIGH_HEAD MLE"])
    ws_s3.append(["Dynamic vs Myopic LRT statistic (2 * DeltaLL)", "LRT_2dLL", s3d["lrt_vs_myopic_2dll"], "chi-sq units", "Identical-wear divergence across slow vs fast cascades"])
    _fmt_body_rows(ws_s3, 5, 14, 5, st, num_fmts={3: "0.0000"})

    ws_s3.append([])
    ws_s3.append(["Stage 3 Estimator Comparison", "Specification", "A_firm", "Implied Unavail", "Assessment"])
    _fmt_hdr(ws_s3, 16, 5, st)
    s3_rows = [
        ("Logit NFXP (Primary)", "Nested fixed-point Bellman MLE (beta=0.96)", s3d["variants"]["golden"], "=1-C17", "Certified basis"),
        ("Gaussian Probit DDC", "Probit Bellman fixed-point MLE", s3d["variants"]["v_probit_ddc"], "=1-C18", "Consistent valid estimator"),
        ("Hotz-Miller CCP", "Two-step matrix-inversion conditional choice prob", s3d["variants"]["v_hotz_miller_ccp"], "=1-C19", "Consistent valid estimator"),
        ("Discount-Factor NFXP (beta=0.95)", "NFXP sensitivity at beta=0.95", s3d["variants"]["v_nfxp_beta95"], "=1-C20", "Consistent valid estimator"),
        ("Empirical-Transition NFXP", "Nonparametric state-by-state P matrix", s3d["variants"]["v_emp_p_nfxp"], "=1-C21", "Consistent valid estimator"),
        ("Minimum-Distance Bellman", "Chamberlain weighted cell chi-square Bellman", s3d["variants"]["v_bellman_md"], "=1-C22", "Consistent valid estimator"),
        ("Fixed-Policy High-Head Markov", "Historical high-head logit held fixed on P_w29", s3d["shortcuts"]["fixed_policy_high_head"], "=1-C23", "Biased upward (ignores forward re-optimization)"),
        ("Reduced-Form Wear-Speed Logit", "Linear extrapolation in E[dx] without penalty shift", s3d["shortcuts"]["reduced_form_wear_logit"], "=1-C24", "Biased upward (misses 5.4x liquidated damages)"),
        ("Historical Mean Availability", "Raw 2025-2027 archive average availability", s3d["shortcuts"]["hist_direct_avail"], "=1-C25", "Biased upward (ignores both duty and penalty)"),
        ("Myopic Scaling (beta=0)", "Static myopic choice scaled by 5.4x", s3d["shortcuts"]["myopic_beta0"], "=1-C26", "Biased downward (over-triggers overhauls)"),
    ]
    for r_data in s3_rows:
        ws_s3.append(list(r_data))
    _fmt_body_rows(ws_s3, 17, 26, 5, st, num_fmts={3: "0.0000", 4: "0.0000"})
    _autosize(ws_s3)

    # ------------------------------------------------------------------
    # TAB 5: Coverage_Gates
    # ------------------------------------------------------------------
    ws_g = wb.create_sheet("Coverage_Gates")
    ws_g["A1"] = "MULTIPLICATIVE UNDERWRITING GATES & SCENARIO BRIDGE"
    ws_g["A1"].font = st["title_font"]
    ws_g.merge_cells("A1:G1")
    ws_g.append([])
    ws_g.append(["Scenario", "eta_rt", "M_capture", "A_firm", "G1 (eta*M)", "G2 (M*A)", "ACR_2029 (eta*M*A)"])
    _fmt_hdr(ws_g, 3, 7, st)

    sc_rows = [
        ("Certified Primary Basis (Live Links)", "=Hydraulic_Efficiency!C7", "=Uniform_Clearing!C9", "=Overhaul_Availability!C10"),
        ("Alternative Valid: Lewbel 2SLS + Pairwise-Var LN + Probit", s1d["variants"]["v_lewbel_2sls"], s2d["variants"]["v_pair_var_ln"], s3d["variants"]["v_probit_ddc"]),
        ("Alternative Valid: Lewbel LinZ + Pairwise-Var Gamma + Hotz-Miller", s1d["variants"]["v_lewbel_linz"], s2d["variants"]["v_pair_var_gam"], s3d["variants"]["v_hotz_miller_ccp"]),
        ("Alternative Valid: Lewbel MAD + Pairwise-Var IG + Beta-0.95", s1d["variants"]["v_lewbel_mad"], s2d["variants"]["v_pair_var_ig"], s3d["variants"]["v_nfxp_beta95"]),
        ("Alternative Valid: Rigobon IV + Pairwise-ECF Gamma + Empirical-P", s1d["variants"]["v_rigobon_regime"], s2d["variants"]["v_pair_ecf_gam"], s3d["variants"]["v_emp_p_nfxp"]),
        ("Alternative Valid: Hetero MLE + Gauss-Hermite RE-MLE + Min-Dist", s1d["variants"]["v_hetero_mle"], s2d["variants"]["v_re_mle_ln"], s3d["variants"]["v_bellman_md"]),
        ("Stress: Standard Predictive Methods (OLS + N=5 PAB + Fixed Policy)", s1d["shortcuts"]["weather_ols"], s2d["shortcuts"]["n5_pab_win_mcap"], s3d["shortcuts"]["fixed_policy_high_head"]),
        ("Stress: Textbook i.i.d. IPV Only (Ignores Common Auction Shock)", "=Hydraulic_Efficiency!C7", s2d["shortcuts"]["iid_ipv_r218_mcap"], "=Overhaul_Availability!C10"),
        ("Stress: Myopic Overhaul Scaling Only (beta=0)", "=Hydraulic_Efficiency!C7", "=Uniform_Clearing!C9", s3d["shortcuts"]["myopic_beta0"]),
        ("Stress: Historical Direct Averages (All Three Stages)", s1d["shortcuts"]["raw_bus_ratio"], s2d["shortcuts"]["pooled_pab_win_mcap"], s3d["shortcuts"]["hist_direct_avail"]),
    ]
    for idx_s, (label, v1, v2, v3) in enumerate(sc_rows, start=4):
        ws_g.append([label, v1, v2, v3, f"=B{idx_s}*C{idx_s}", f"=C{idx_s}*D{idx_s}", f"=B{idx_s}*C{idx_s}*D{idx_s}"])
    _fmt_body_rows(ws_g, 4, 13, 7, st, num_fmts={2: "0.0000", 3: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.0000", 7: "0.0000"})
    for c in range(1, 8):
        ws_g.cell(4, c).fill = st["hi_fill"]
        ws_g.cell(4, c).font = st["bold_font"]
    _autosize(ws_g)

    # ------------------------------------------------------------------
    # TAB 6: ETL_Reconciliation
    # ------------------------------------------------------------------
    ws_e = wb.create_sheet("ETL_Reconciliation")
    ws_e["A1"] = f"OPERATIONAL ARCHIVE CONFORMATION RECONCILIATION (NK-ETL v{etla['pipeline_version']})"
    ws_e["A1"].font = st["title_font"]
    ws_e.merge_cells("A1:G1")
    ws_e.append([])
    ws_e.append(["Stream", "Raw Records", "Parent Envelopes Pruned", "Retracted / Diag Dropped", "Superseded Dropped", "Unit / FX Conversions", "Conformed Rows"])
    _fmt_hdr(ws_e, 3, 7, st)

    sc_map = etla["stream_counters"]
    for skey in ("scada_tunnel_envelopes", "statnett_hourly_telemetry", "nordpool_settlement_ledger", "offpeak_pumping_prices", "governor_turbine_panel", "ecb_fx_reference"):
        c_obj = sc_map.get(skey, {})
        ws_e.append([
            skey,
            c_obj.get("raw_records", 0),
            c_obj.get("parent_envelopes_pruned", 0),
            c_obj.get("retracted_or_diag_dropped", 0),
            c_obj.get("superseded_revisions_dropped", 0),
            c_obj.get("unit_conversions_applied", 0) + c_obj.get("fx_conversions_applied", 0),
            c_obj.get("conformed_rows", 0),
        ])
    ws_e.append(["Total Across Streams", "=SUM(B4:B9)", "=SUM(C4:C9)", "=SUM(D4:D9)", "=SUM(E4:E9)", "=SUM(F4:F9)", "=SUM(G4:G9)"])
    _fmt_body_rows(ws_e, 4, 10, 7, st, num_fmts={2: "#,##0", 3: "#,##0", 4: "#,##0", 5: "#,##0", 6: "#,##0", 7: "#,##0"})
    for c in range(1, 8):
        ws_e.cell(10, c).font = st["bold_font"]
        ws_e.cell(10, c).border = st["total_border"]

    ws_e.append([])
    ws_e.append(["Key Conformed Control Totals", "Value", "Unit"])
    _fmt_hdr(ws_e, 12, 3, st)
    ws_e.append(["Station conformed 12-hour operating shift blocks (2025-2027)", ct["station_shift_rows"], "shifts"])
    ws_e.append(["Station total conformed pumping energy (2025-2027)", ct["station_total_pump_mwh"], "MWh"])
    ws_e.append(["Station total conformed net output (2025-2027)", ct["station_total_net_out_mwh"], "MWh"])
    ws_e.append(["Nord Pool conformed auction mean bid", ct["auction_mean_bid_nok_mwh"], "NOK/MWh"])
    ws_e.append(["Winter off-peak pumping mean price (7,200 h)", ct["offpeak_winter_mean_nok_mwh"], "NOK/MWh"])
    ws_e.append(["Conformed turbine preventive overhauls (350-mo panel)", ct["turbine_overhaul_events"], "events"])
    ws_e.append(["Europe/Oslo autumn DST fold events aligned", etla["clock_stats"]["oslo_dst_fold_events"], "timestamps"])
    _fmt_body_rows(ws_e, 13, 19, 3, st, num_fmts={2: "#,##0.00"})
    _autosize(ws_e)

    # ------------------------------------------------------------------
    # TAB 7: Underwriting_Notes
    # ------------------------------------------------------------------
    ws_u = wb.create_sheet("Underwriting_Notes")
    ws_u["A1"] = "COMMERCIAL UNDERWRITING BASIS AND SCOPE RECORD"
    ws_u["A1"].font = st["title_font"]
    ws_u.merge_cells("A1:B1")
    ws_u.append([])
    ws_u.append(["Topic", "Underwriting Record"])
    _fmt_hdr(ws_u, 3, 2, st)
    notes_rows = [
        ("Governing Authority", f"Term Sheet NK-PSH-2029 (issued 2028-02-14, effective 2028-02-18) and nordfjord_winter2029_contract_schedule.xlsx govern all band hurdles ([{acr_lo:.2f}, {acr_hi:.2f}), [{g1_lo:.2f}, {g1_hi:.2f}), [{g2_lo:.2f}, {g2_hi:.2f})), delivery block size (250.0 GWh), reference head (420.0 m), 12-hour shift basis, competing bidder count (5), discount factor (0.96), and Winter 2028/29 duty/penalty parameters."),
        ("Conformation Pipeline", f"All raw telemetry and settlement feeds are processed through nordfjord_legacy_scada_etl.py (v{etla['pipeline_version']}, 6/6 structural checks PASS), pruning parent collector roll-ups, bridging the 2026-07-01 cumulative-to-interval SCADA protocol cutover across 2,160 shifts, keeping ACTIVE D+14_FINAL lots, converting kW to MW and EUR to NOK via ECB daily FX, and aligning Europe/Oslo autumn clock folds."),
        ("Excluded Regional Files", "Four regional/benchmark files sit outside Term Sheet NK-PSH-2029 Storevatn/NO5 scope and do not enter any calculation: aurland_sister_station_benchmark_2025_2027.csv (sister station Aurland II), nordpool_no2_spot_clearing_archive_2025_2027.csv (neighboring NO2 zone), sogn_snowpack_lidar_transects_2027.csv (catchment snowpack transects), and vestland_municipal_water_rights_concession_2028.xlsx (municipal water concession fees)."),
        ("Hydraulic Identification", f"12-hour Storevatn energy balance is confounded by unmeasured alpine catchment inflow while Statnett grid-volatility channels exhibit weak linear first-stage mean shift (F_sd = {s1d['linear_iv_f_sd']:.2f}, F_mean = {s1d['linear_iv_f_mean']:.2f}). Second-moment heteroskedasticity identification (Lewbel 2-step GMM) achieves F = {s1d['lewbel_first_stage_f']:.1f} (Hansen J p = {s1d['hansen_j_p']:.3f}; structural squared-residual homoskedasticity r = {s1d['bp_gmm_r']:.4f}, p = {s1d['bp_gmm_p']:.3f}, 3-df BP p = {s1d['bp3_gmm_p']:.3f} vs OLS 3-df LM = {s1d['bp3_ols_lm']:.2f}), isolating eta_rt = {figs['s1_eta_rt']:.4f}."),
        ("Uniform Clearing Pricing", f"Historical NO5 Pay-As-Bid tenders exhibit strong within-auction log-bid correlation (r = {s2d['within_auction_log_bid_corr']:.4f}, p = {s2d['within_auction_log_bid_p']:.2e}) from common daily fuel/balancing shocks. Pairwise log-bid-difference ECF deconvolution separates common shocks from private plant efficiencies across N=3,4,5 (cross-N E[A] spread {s2d['cross_n_ea_rel_spread']*100:.2f}%), yielding E[C_(1:5)] = {figs['s2_e_c15_nok_mwh']:.2f} NOK/MWh, 5-bidder cost spread {figs['s2_rival_cost_range_nok_mwh']:.1f} NOK/MWh, and M_capture = {figs['s2_m_capture']:.4f}."),
        ("Overhaul Scheduling", f"Comparing LOW_HEAD and HIGH_HEAD cascades at identical wear states rejects myopic scheduling (2*DeltaLL = {s3d['lrt_vs_myopic_2dll']:.1f}). Calibrating Nordfjord's economic cost-disutility tradeoff to its 350-month fleet practice at beta = 0.96 and re-solving Winter 2028/29 Bellman equilibrium (+1.65 wear/mo, 5.4x penalty) raises overhauls to {figs['s3_oh_rate_w29'] * 100.0:.2f}%/month and lowers A_firm to {figs['s3_a_firm']:.4f}."),
        ("Decision Robustness", f"Every valid structural specification across all three stages (216/216 combinations) keeps ACR_2029 strictly inside [{acr_lo:.2f}, {acr_hi:.2f}), certifying COMMIT_REDUCED (200 MW). Upward biases from OLS, raw Pay-As-Bid winning bids, or fixed historical policies would overstate coverage above {acr_hi:.2f}, while textbook i.i.d. IPV or myopic scaling would falsely depress coverage below {acr_lo:.2f}."),
    ]
    for r_n in notes_rows:
        ws_u.append(list(r_n))
    _fmt_body_rows(ws_u, 4, 10, 2, st)
    ws_u.column_dimensions["A"].width = 24
    ws_u.column_dimensions["B"].width = 98
    for r_i in range(4, 11):
        ws_u.row_dimensions[r_i].height = 48

    out_path = golden_dir / "nordfjord_winter2029_coverage_model.xlsx"
    wb.save(out_path)
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Reidun Thomassen",
        last_by="Stine Solberg",
        created="2028-02-16T09:20:00Z",
        modified="2028-02-17T14:40:00Z",
        excel=True,
        company=ORG_NAME,
    )
    return out_path


# =============================================================================
# 3. REPRODUCIBLE ENGINEERING PYTHON SCRIPT (golden/nordfjord_psh_winter2029_etl.py)
# =============================================================================

REPRO_SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
"""
Nordfjord Kraftsamband AS -- Winter 2028/29 Peak-Shaving Certification Rebuild Script
=====================================================================================
Recommended Commitment Band: __RECOMMENDATION_LINE__

Reproduces every Winter 2028/29 bilateral peak-shaving underwriting figure directly
from the raw operational exports (directory or target.zip) by invoking the station
conformation pipeline (nordfjord_legacy_scada_etl.py) and executing all three
independent estimation stages:
  1. Hydraulic round-trip efficiency eta_rt (Lewbel 2-step heteroskedasticity GMM on 2,160 shifts)
  2. Uniform Marginal Clearing M_capture & cost spread (Krasnokutskaya Pairwise-ECF deconvolution)
  3. Firm turbine availability A_firm (forward-looking Rust Logit NFXP Bellman MLE)

Usage:
    python3 nordfjord_psh_winter2029_etl.py --input-dir <raw_dir_or_zip>
    python3 nordfjord_psh_winter2029_etl.py --input-dir <raw_dir_or_zip> --json-out summary.json --check
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy import optimize, special, stats

HEAD_REF_M = 420.0
SHIFTS_PER_DAY = 2
TARGET_BLOCK_GWH = 250.0
N_RIVALS_2029 = 5
N_STATES = 20
BETA_DISC = 0.96
OH_DOWNTIME = 0.76
FORCED_BASE = 0.004
FORCED_SLOPE = 0.003
LAM_HIST = 1.0
LAM_W29 = 5.4
P_W29_PROBS = (0.10, 0.35, 0.35, 0.20)
ACR_FLOORS = (1.04, 1.19)

EXPECTED_TARGETS = __EXPECTED_JSON__


def _resolve_raw_dir(raw_input: str) -> Tuple[Path, Path | None]:
    p = Path(raw_input).expanduser().resolve()
    if p.is_dir():
        return p, None
    if p.is_file() and p.suffix.lower() == ".zip":
        td = Path(tempfile.mkdtemp(prefix="nk_repro_zip_"))
        with zipfile.ZipFile(p, "r") as zf:
            zf.extractall(td)
        if not (td / "nordfjord_legacy_scada_etl.py").is_file():
            subs = [d for d in td.iterdir() if d.is_dir()]
            if len(subs) == 1 and (subs[0] / "nordfjord_legacy_scada_etl.py").is_file():
                return subs[0], td
        return td, td
    raise FileNotFoundError(f"Cannot resolve raw input path: {raw_input}")


def run_conformation(raw_dir: Path, staged_dir: Path) -> dict:
    etl_path = raw_dir / "nordfjord_legacy_scada_etl.py"
    if not etl_path.is_file():
        raise FileNotFoundError(f"Missing station ETL script: {etl_path}")
    subprocess.run(
        [sys.executable, str(etl_path), "--input-dir", str(raw_dir), "--output-dir", str(staged_dir), "--quiet"],
        check=True,
    )
    return json.loads((staged_dir / "conformation_audit_report.json").read_text(encoding="utf-8"))


def estimate_stage1_hydraulic(staged_dir: Path) -> dict:
    sh_rows = sorted(
        csv.DictReader(open(staged_dir / "conformed_station_shifts.csv", encoding="utf-8")),
        key=lambda r: (r["operating_date"], 0 if r["shift_code"] == "S1_NIGHT" else 1),
    )
    sh_sn: Dict[Tuple[str, str], Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(staged_dir / "conformed_statnett_hourly.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = (r["operating_date"], r["shift_code"])
            sh_sn[k]["precip"].append(float(r["precip_bergen_mm"]))
            sh_sn[k]["fill"].append(float(r["hydro_reservoir_fill_pct"]))
            sh_sn[k]["v_wind"].append(float(r["wind_imbalance_mw"]))
            sh_sn[k]["v_ramp"].append(float(r["intertie_flow_ramp_mw"]))
            sh_sn[k]["v_sprd"].append(float(r["no5_continental_spread_delta_nok"]))

    n = len(sh_rows)
    Y = np.array([float(r["net_output_mwh"]) for r in sh_rows])
    D = np.array([float(r["e_pump_mwh"]) for r in sh_rows])
    is_day = np.array([float(r["is_day_shift"]) for r in sh_rows])
    head = np.array([float(r["head_m"]) - HEAD_REF_M for r in sh_rows])
    month = np.array([int(r["month"]) - 1 for r in sh_rows], dtype=int)
    precip = np.array([float(np.mean(sh_sn[(r["operating_date"], r["shift_code"])]["precip"])) for r in sh_rows])
    fill = np.array([float(np.mean(sh_sn[(r["operating_date"], r["shift_code"])]["fill"])) - 60.0 for r in sh_rows])
    Z_sd = np.column_stack([
        [float(np.std(sh_sn[(r["operating_date"], r["shift_code"])]["v_wind"], ddof=1)) for r in sh_rows],
        [float(np.std(sh_sn[(r["operating_date"], r["shift_code"])]["v_ramp"], ddof=1)) for r in sh_rows],
        [float(np.std(sh_sn[(r["operating_date"], r["shift_code"])]["v_sprd"], ddof=1)) for r in sh_rows],
    ])

    M_dum = np.eye(12)[month][:, 1:]
    X_ctrl = np.column_stack([np.ones(n), is_day, head, precip, fill, M_dum])
    QX, _ = np.linalg.qr(X_ctrl)
    e1 = D - QX @ (QX.T @ D)
    e2 = Y - QX @ (QX.T @ Y)

    Z_sq = (Z_sd / np.mean(Z_sd, axis=0, keepdims=True)) ** 2
    Z_sq_t = Z_sq - QX @ (QX.T @ Z_sq)
    W = Z_sq_t * e1[:, None]
    W = W - W.mean(axis=0)

    # First-stage Lewbel 2SLS + 2-step efficient GMM
    e1h = W @ np.linalg.lstsq(W, e1, rcond=None)[0]
    f_lew = float((np.sum(e1h ** 2) / 3.0) / (np.sum((e1 - e1h) ** 2) / (n - X_ctrl.shape[1] - 3)))
    eta_2sls = float((e1h @ e2) / (e1h @ e1))
    r_2sls = e2 - eta_2sls * e1
    g_2sls = W * r_2sls[:, None]
    S_inv = np.linalg.inv((g_2sls.T @ g_2sls) / n)
    Av = (W.T @ e1) / n
    Bv = (W.T @ e2) / n
    eta_rt = float((Av @ S_inv @ Bv) / (Av @ S_inv @ Av))

    r_gmm = e2 - eta_rt * e1
    mg = (W.T @ r_gmm) / n
    gg = W * r_gmm[:, None]
    j_stat = float(n * mg @ np.linalg.inv((gg.T @ gg) / n) @ mg)
    j_p = float(1.0 - stats.chi2.cdf(j_stat, df=2))

    b_nat = np.linalg.lstsq(X_ctrl, Y - eta_rt * D, rcond=None)[0]
    X_ref = X_ctrl.copy()
    X_ref[:, 2] = 0.0
    e_nat_day = float(SHIFTS_PER_DAY * np.mean(X_ref @ b_nat))
    return {
        "eta_rt": eta_rt,
        "e_nat_mwh_day": e_nat_day,
        "pump_req_gwh": TARGET_BLOCK_GWH / eta_rt,
        "lewbel_first_stage_f": f_lew,
        "hansen_j_p": j_p,
    }


def _ipv_bid_map(xg: np.ndarray, Sx: np.ndarray, N: int) -> np.ndarray:
    SN = np.maximum(Sx ** (N - 1), 1e-300)
    dx = np.diff(xg)
    tail = np.zeros_like(xg)
    tail[:-1] = np.cumsum((0.5 * (SN[:-1] + SN[1:]) * dx)[::-1])[::-1]
    return xg + tail / SN


def estimate_stage2_clearing(staged_dir: Path) -> dict:
    by_auc: Dict[Tuple[int, str], List[float]] = defaultdict(list)
    with open(staged_dir / "conformed_reserve_auctions.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_auc[(int(r["n_competing"]), r["auction_id"])].append(float(r["bid_nok_mwh"]))

    auctions = {n: np.array([v for (nb, _), v in sorted(by_auc.items()) if nb == n], dtype=float) for n in (3, 4, 5)}
    p_pump = np.array([
        float(r["pump_price_nok_mwh"])
        for r in csv.DictReader(open(staged_dir / "conformed_offpeak_prices.csv", encoding="utf-8"))
        if int(r["is_winter_offpeak"]) == 1
    ])
    p_pump_mean = float(np.mean(p_pump))

    u_ecf = np.linspace(0.5, 8.0, 16)
    emp_ecf: Dict[int, np.ndarray] = {}
    for N in (3, 4, 5):
        lB = np.log(auctions[N])
        diffs = np.concatenate([lB[:, i] - lB[:, j] for i in range(N) for j in range(i + 1, N)])
        emp_ecf[N] = np.mean(np.cos(np.outer(u_ecf, diffs)), axis=1)

    def obj(log_sx: float) -> float:
        sx = math.exp(log_sx)
        xg = np.exp(np.linspace(-4.5 * sx, 4.5 * sx, 1000))
        fx = stats.lognorm.pdf(xg, s=sx)
        Sx = stats.norm.sf(np.log(xg) / sx)
        err = 0.0
        for N in (3, 4, 5):
            lbm = np.log(_ipv_bid_map(xg, Sx, N))
            cu = np.trapezoid(np.cos(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
            su = np.trapezoid(np.sin(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
            err += float(np.mean((cu ** 2 + su ** 2 - emp_ecf[N]) ** 2))
        return err

    sx_hat = math.exp(float(optimize.minimize_scalar(obj, bounds=(math.log(0.08), math.log(0.55)), method="bounded").x))
    xg = np.exp(np.linspace(-4.5 * sx_hat, 4.5 * sx_hat, 2000))
    fx = stats.lognorm.pdf(xg, s=sx_hat)
    Sx = stats.norm.sf(np.log(xg) / sx_hat)
    ea_hat = float(np.mean([
        float(np.mean(auctions[N])) / float(np.trapezoid(_ipv_bid_map(xg, Sx, N) * fx, xg))
        for N in (3, 4, 5)
    ]))
    e_c15 = float(ea_hat * np.trapezoid(xg * float(N_RIVALS_2029) * (Sx ** (N_RIVALS_2029 - 1)) * fx, xg))
    e_rng = float(ea_hat * np.trapezoid(xg * float(N_RIVALS_2029) * ((1.0 - Sx) ** (N_RIVALS_2029 - 1) - Sx ** (N_RIVALS_2029 - 1)) * fx, xg))
    return {
        "e_c15_nok_mwh": e_c15,
        "p_pump_offpeak_nok_mwh": p_pump_mean,
        "m_capture": e_c15 / p_pump_mean,
        "rival_cost_range_nok_mwh": e_rng,
    }


def _make_wear_matrix(probs: Tuple[float, ...]) -> np.ndarray:
    P = np.zeros((N_STATES, N_STATES), dtype=float)
    for x in range(N_STATES):
        for dx, pr in enumerate(probs):
            P[x, min(N_STATES - 1, x + dx)] += pr
    return P


def _solve_bellman_logit(theta1: float, rc: float, P: np.ndarray, lam: float) -> np.ndarray:
    xa = np.arange(N_STATES, dtype=float)
    u0 = -lam * theta1 * xa
    u1 = np.full(N_STATES, -rc, dtype=float)
    ev = np.zeros(N_STATES, dtype=float)
    for _ in range(1200):
        v0 = u0 + BETA_DISC * (P @ ev)
        v1 = u1 + BETA_DISC * (P[0] @ ev)
        m = np.maximum(v0, v1)
        ev_new = m + np.log(np.exp(v0 - m) + np.exp(v1 - m))
        if np.max(np.abs(ev_new - ev)) < 1e-12:
            ev = ev_new
            break
        ev = ev_new
    v0 = u0 + BETA_DISC * (P @ ev)
    v1 = u1 + BETA_DISC * (P[0] @ ev)
    return special.expit(v1 - v0)


def estimate_stage3_overhaul(staged_dir: Path) -> dict:
    rows = list(csv.DictReader(open(staged_dir / "conformed_turbine_panel.csv", encoding="utf-8")))
    cls = np.array([int(r["class_idx"]) for r in rows])
    x = np.array([int(r["wear_state_x"]) for r in rows])
    d = np.array([int(r["overhaul_decision_d"]) for r in rows], dtype=float)
    xn = np.array([int(r["next_wear_state_x"]) for r in rows])

    def _est_P(c_i: int) -> np.ndarray:
        m = (cls == c_i) & (d == 0) & (x <= 17)
        dx = np.clip(xn[m] - x[m], 0, 2)
        cnt = np.bincount(dx, minlength=3).astype(float)
        return _make_wear_matrix(tuple(float(v / cnt.sum()) for v in cnt))

    P_slow, P_fast = _est_P(0), _est_P(1)
    P_w29 = _make_wear_matrix(P_W29_PROBS)
    x0, d0 = x[cls == 0], d[cls == 0]
    x1, d1 = x[cls == 1], d[cls == 1]

    def nll(w: np.ndarray) -> float:
        th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
        p0 = np.clip(_solve_bellman_logit(th, rc, P_slow, LAM_HIST)[x0], 1e-12, 1.0 - 1e-12)
        p1 = np.clip(_solve_bellman_logit(th, rc, P_fast, LAM_HIST)[x1], 1e-12, 1.0 - 1e-12)
        return float(-np.sum(d0 * np.log(p0) + (1.0 - d0) * np.log(1.0 - p0))
                     - np.sum(d1 * np.log(p1) + (1.0 - d1) * np.log(1.0 - p1)))

    res = optimize.minimize(nll, [math.log(0.30), math.log(10.0)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6})
    th_hat, rc_hat = math.exp(float(res.x[0])), math.exp(float(res.x[1]))

    p_w29 = _solve_bellman_logit(th_hat, rc_hat, P_w29, LAM_W29)
    M = (1.0 - p_w29)[:, None] * P_w29 + p_w29[:, None] * P_w29[0][None, :]
    A = M.T - np.eye(N_STATES)
    A[-1, :] = 1.0
    rhs = np.zeros(N_STATES)
    rhs[-1] = 1.0
    pi = np.linalg.solve(A, rhs)
    pi = np.maximum(pi, 0.0)
    pi /= pi.sum()

    xa = np.arange(N_STATES, dtype=float)
    oh_rate = float(np.sum(pi * p_w29))
    forced_u = float(np.sum(pi * (1.0 - p_w29) * (FORCED_BASE + FORCED_SLOPE * xa)))
    a_firm = 1.0 - (oh_rate * OH_DOWNTIME + forced_u)
    return {
        "a_firm": a_firm,
        "oh_rate_w29": oh_rate,
        "mean_wear_w29": float(np.sum(pi * xa)),
        "theta1_nfxp": th_hat,
        "rc_nfxp": rc_hat,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Reproduce Storevatn Winter 2028/29 peak-shaving certification.")
    ap.add_argument("--input-dir", required=True, help="Raw archive directory or target.zip")
    ap.add_argument("--json-out", default=None, help="Optional path to write JSON summary")
    ap.add_argument("--check", action="store_true", help="Assert exact match against certified figures")
    args = ap.parse_args(argv)

    raw_dir, cleanup_zip = _resolve_raw_dir(args.input_dir)
    try:
        with tempfile.TemporaryDirectory(prefix="nk_repro_staged_") as s_tmp:
            s_dir = Path(s_tmp)
            etl_rep = run_conformation(raw_dir, s_dir)
            s1 = estimate_stage1_hydraulic(s_dir)
            s2 = estimate_stage2_clearing(s_dir)
            s3 = estimate_stage3_overhaul(s_dir)

        g1 = s1["eta_rt"] * s2["m_capture"]
        g2 = s2["m_capture"] * s3["a_firm"]
        acr = s1["eta_rt"] * s2["m_capture"] * s3["a_firm"]
        band = "COMMIT_FULL" if acr >= ACR_FLOORS[1] else ("COMMIT_REDUCED" if acr >= ACR_FLOORS[0] else "DECLINE_MERCHANT")
        block_mw = 320 if band == "COMMIT_FULL" else (200 if band == "COMMIT_REDUCED" else 0)

        out = {
            "commitment_band": band,
            "firm_commitment_mw": block_mw,
            "acr_2029": round(acr, 6),
            "g1_energy_spread_cov": round(g1, 6),
            "g2_firm_capture_yield": round(g2, 6),
            "stage1": s1,
            "stage2": s2,
            "stage3": s3,
            "etl_health": etl_rep["health_summary"],
            "control_totals": etl_rep["control_totals"],
        }
        print(f"RECOMMENDATION: Certify {band} ({block_mw} MW) | ACR_2029 = {acr:.4f} (G1={g1:.4f}, G2={g2:.4f})")
        print(f"  Stage 1: eta_rt = {s1['eta_rt']:.4f} | E_nat = {s1['e_nat_mwh_day']:.1f} MWh/day | Pump req = {s1['pump_req_gwh']:.1f} GWh")
        print(f"  Stage 2: E[C_(1:5)] = {s2['e_c15_nok_mwh']:.2f} NOK/MWh | Spread = {s2['rival_cost_range_nok_mwh']:.1f} NOK/MWh | P_pump = {s2['p_pump_offpeak_nok_mwh']:.2f} NOK/MWh | M_capture = {s2['m_capture']:.4f}")
        print(f"  Stage 3: A_firm = {s3['a_firm']:.4f} | OH_rate = {s3['oh_rate_w29']:.4f} | E[x_W29] = {s3['mean_wear_w29']:.3f}")

        if args.json_out:
            Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

        if args.check:
            assert band == EXPECTED_TARGETS["commitment_band"], (band, EXPECTED_TARGETS["commitment_band"])
            for k, val, tol in (
                ("s1_eta_rt", s1["eta_rt"], 1e-4),
                ("s2_m_capture", s2["m_capture"], 1e-4),
                ("s2_rival_cost_range_nok_mwh", s2["rival_cost_range_nok_mwh"], 1e-1),
                ("s3_a_firm", s3["a_firm"], 1e-4),
                ("acr_2029", acr, 1e-4),
                ("g1_energy_spread_cov", g1, 1e-4),
                ("g2_firm_capture_yield", g2, 1e-4),
            ):
                ref = float(EXPECTED_TARGETS[k])
                assert abs(val - ref) <= tol, f"{k}: got {val}, expected {ref}"
            print("CERTIFICATION REBUILD CHECK: PASS")
        return 0
    finally:
        if cleanup_zip is not None and cleanup_zip.exists():
            shutil.rmtree(cleanup_zip, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
'''


def _write_repro_script(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    exp = {
        "commitment_band": figs["commitment_band"],
        "s1_eta_rt": figs["s1_eta_rt"],
        "s2_m_capture": figs["s2_m_capture"],
        "s2_rival_cost_range_nok_mwh": figs["s2_rival_cost_range_nok_mwh"],
        "s3_a_firm": figs["s3_a_firm"],
        "acr_2029": figs["acr_2029"],
        "g1_energy_spread_cov": figs["g1_energy_spread_cov"],
        "g2_firm_capture_yield": figs["g2_firm_capture_yield"],
    }
    rec_line = f"{figs['commitment_band']} ({figs['commitment_block_mw']} MW, ACR_2029 = {figs['acr_2029']:.4f})"
    src = REPRO_SCRIPT_TEMPLATE.lstrip("\n").replace("__RECOMMENDATION_LINE__", rec_line).replace("__EXPECTED_JSON__", json.dumps(exp, indent=4))
    out = golden_dir / "nordfjord_psh_winter2029_etl.py"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(src)
    return out


# =============================================================================
# 4. SUBMISSION.MD (2026-12-07 4-BLOCK FORMAT, ZERO TYPED FIGURES, ZERO TELLS)
# =============================================================================

def _write_submission_md(out_root: Path, figs: Dict[str, Any]) -> Path:
    s1d = figs["step1_diagnostics"]
    s2d = figs["step2_diagnostics"]
    s3d = figs["step3_diagnostics"]
    cs = figs["combined_sensitivity"]
    ct = figs["etl_audit"]["control_totals"]
    cc = figs["contract_constants"]
    b = figs["bands"]
    acr_lo, acr_hi = cc["acr_lines"]
    g1_lo, g1_hi = cc["g1_lines"]
    g2_lo, g2_hi = cc["g2_lines"]

    band = figs["commitment_band"]
    mw = figs["commitment_block_mw"]

    md = f"""## Final Recommendation

Certify **{band}** ({mw} MW firm bilateral peak-shaving commitment block) for Nordfjord Kraftsamband AS at Storevatn Pumped-Storage Station for Winter 2028/29. The binding Net Arbitrage Coverage Ratio is **ACR_2029 = {figs['acr_2029']:.4f}**, sitting inside the [{acr_lo:.2f}, {acr_hi:.2f}) {band} corridor ({figs['acr_margin_below_full']:.4f} below the {acr_hi:.2f} COMMIT_FULL threshold and {figs['acr_margin_above_decline']:.4f} above the {acr_lo:.2f} DECLINE_MERCHANT floor). Both diagnostic underwriting gates confirm the same reduced band: **G1_Energy_Spread_Cov = {figs['g1_energy_spread_cov']:.4f}** (corridor {g1_lo:.2f} to {g1_hi:.2f}) and **G2_Firm_Capture_Yield = {figs['g2_firm_capture_yield']:.4f}** (corridor {g2_lo:.2f} to {g2_hi:.2f}). Locking in 320 MW (COMMIT_FULL) would misprice the Winter 2028/29 contract because mechanical hydraulic efficiency ({figs['s1_eta_rt']:.4f}), Uniform Marginal Clearing peak capture ({figs['s2_m_capture']:.4f}), and escalated-duty firm turbine availability ({figs['s3_a_firm']:.4f}) jointly fall below {acr_hi:.2f} once simultaneous alpine inflow confounding, common-shock auction bid shading, and forward-looking overhaul re-optimization are accounted for.

## Supplementary Questions

1. **Certified Winter 2028/29 commitment band and coverage ratios:** **{band}** ({mw} MW firm block, 250.0 GWh target delivery volume), with **ACR_2029 = {figs['acr_2029']:.4f}**, **G1_Energy_Spread_Cov = {figs['g1_energy_spread_cov']:.4f}**, and **G2_Firm_Capture_Yield = {figs['g2_firm_capture_yield']:.4f}**. Recorded in `nordfjord_winter2029_commitment_summary.json` (`certified_decision`), `nordfjord_winter2029_coverage_model.xlsx` (`Commitment_Summary` C10:C14), and printed by `nordfjord_psh_winter2029_etl.py`.
2. **Hydraulic conversion stage driver:** Mechanical-hydraulic round-trip conversion efficiency is **eta_rt = {figs['s1_eta_rt']:.4f}** (band {b['s1_eta_rt'][0]:.4f} to {b['s1_eta_rt'][1]:.4f}), with mean daily natural alpine catchment inflow **E_nat = {figs['s1_e_nat_mwh_day']:.1f} MWh/day** at 420.0 m head and gross pumping input required for the 250.0 GWh winter delivery block equal to **{figs['s1_pump_req_gwh']:.1f} GWh**. Carried in `Hydraulic_Efficiency` (C7:C9) and `stage_1_hydraulic_efficiency`.
3. **Uniform Marginal Clearing market stage driver:** Under Winter 2028/29 Uniform Marginal Clearing against 5 competing thermal/peaker rivals, expected inframarginal clearing price is **E[C_(1:5)] = {figs['s2_e_c15_nok_mwh']:.2f} NOK/MWh** and expected within-tender five-bidder competing cost spread is **E[C_(5:5) - C_(1:5)] = {figs['s2_rival_cost_range_nok_mwh']:.1f} NOK/MWh**, against a conformed winter off-peak pumping mean of **{figs['s2_p_pump_offpeak_nok_mwh']:.2f} NOK/MWh** over {figs['counts']['n_winter_offpeak_hours']:,} winter hours, yielding **M_capture = {figs['s2_m_capture']:.4f}** (band {b['s2_m_capture'][0]:.4f} to {b['s2_m_capture'][1]:.4f}). Carried in `Uniform_Clearing` (C7:C10) and `stage_2_uniform_clearing`.
4. **Turbine availability and overhaul stage driver:** Under Winter 2028/29 escalated wear (+1.65 states/month) and 5.4x bilateral outage liquidated-damages exposure at beta = 0.96, optimal forward-looking preventive overhauls rise to **{figs['s3_oh_rate_w29']:.4f}** per unit-month (steady-state mean wear **{figs['s3_mean_wear_w29']:.3f}**, planned overhaul downtime **{s3d['w29_planned_downtime']:.4f}**, forced outage **{s3d['w29_forced_unavail']:.4f}**), yielding **A_firm = {figs['s3_a_firm']:.4f}** (band {b['s3_a_firm'][0]:.4f} to {b['s3_a_firm'][1]:.4f}). Carried in `Overhaul_Availability` (C7:C11) and `stage_3_overhaul_availability`.
5. **Conformation control totals and out-of-scope archives:** Running `nordfjord_legacy_scada_etl.py` (v{figs['etl_audit']['pipeline_version']}, 6/6 structural checks PASS) yields {ct['station_shift_rows']:,} 12-hour operating shifts ({ct['station_total_pump_mwh']:,.2f} MWh pumping, {ct['station_total_net_out_mwh']:,.2f} MWh net output), {ct['statnett_hourly_rows']:,} Statnett NO5 hours, {ct['auction_lot_rows']:,} final auction lots ({ct['auction_unique_events']:,} tenders), {ct['offpeak_hourly_rows']:,} off-peak price hours ({ct['offpeak_winter_hours']:,} winter off-peak), and {ct['turbine_panel_rows']:,} turbine unit-months ({ct['turbine_overhaul_events']} historical overhauls), with {figs['etl_audit']['clock_stats']['oslo_dst_fold_events']} Europe/Oslo DST autumn fold timestamps aligned. Sister station Aurland II (`aurland_sister_station_benchmark_2025_2027.csv`), neighboring NO2 clearing (`nordpool_no2_spot_clearing_archive_2025_2027.csv`), snowpack transects (`sogn_snowpack_lidar_transects_2027.csv`), and municipal water concession fees (`vestland_municipal_water_rights_concession_2028.xlsx`) fall outside Term Sheet NK-PSH-2029 Storevatn/NO5 scope.

## Step-by-Step

### Independent step 1: Hydraulic round-trip conversion efficiency and alpine inflow balance

1. Run `nordfjord_legacy_scada_etl.py` on the raw Storevatn archive to conform `scada_tunnel_dispatch_envelopes_2025_2027.jsonl` and `statnett_grid_dispatch_telemetry_2025_2027.csv`, removing parent `STATION_COLLECTOR` roll-ups, bridging the 2026-07-01 cumulative-to-interval protocol cutover, converting kW fields to MW, and aligning Europe/Oslo clock folds into {ct['station_shift_rows']:,} active 12-hour shifts (`S1_NIGHT`/`S2_DAY`, minimum shift pumping {figs['counts']['min_shift_pump_mwh']:.1f} MWh) joined by `(operating_date, shift_code)` to {ct['statnett_hourly_rows']:,} hourly Statnett records.
2. Aggregate the 12 hourly Statnett telemetry readings inside each shift into mean Bergen rainfall, mean reservoir fill, and intraday dispersion (sample SD) across the three NO5 grid-volatility channels (`wind_imbalance_mw`, `intertie_flow_ramp_mw`, `no5_continental_spread_delta_nok`). Weather/shift/head/month-controlled OLS achieves `R^2 = {s1d['r2_ols']:.4f}` (unshuffled 5-fold CV RMSE {s1d['cv5_rmse_ols_mwh']:.1f} vs Lewbel 2-step GMM {s1d['cv5_rmse_lewbel_mwh']:.1f} MWh/shift) while returning `eta_rt = {s1d['shortcuts']['weather_ols']:.4f}`, and standard linear 2SLS fails weak-instrument tests (`F_sd = {s1d['linear_iv_f_sd']:.2f}`, `F_mean = {s1d['linear_iv_f_mean']:.2f}`) because volatility channels have zero linear mean shift on pumping. Yet squared OLS residuals correlate sharply with the composite normalized grid-volatility index `sum (SD_k / mean(SD_k))^2` (`r = {s1d['bp_ols_r']:.4f}`, `p = {s1d['bp_ols_p']:.2e}`; 3-df Breusch-Pagan `LM = {s1d['bp3_ols_lm']:.2f}` on shift variances), proving simultaneous alpine inflow endogeneity.
3. Apply Lewbel (2012) second-moment heteroskedasticity identification: partial out shift, head, precipitation, reservoir fill, and month controls via Frisch-Waugh-Lovell, construct generated instruments `W_k = (Z_sq_t_k) * e1_t` from demeaned shift variances `SD_k^2` (equivalently mean-normalized squared SDs `(SD_k / mean(SD_k))^2`), verify strong first-stage relevance (`F_lewbel = {s1d['lewbel_first_stage_f']:.1f}`), overidentification (`Hansen J p = {s1d['hansen_j_p']:.4f}`), and structural squared-residual homoskedasticity (`r = {s1d['bp_gmm_r']:.4f}`, `p = {s1d['bp_gmm_p']:.4f}`; 3-df BP `p = {s1d['bp3_gmm_p']:.4f}`), and estimate 2-step efficient GMM.
4. Recover mean daily natural alpine inflow `E_nat` at 420.0 m reference head (`2 x` mean shift residual balance) and divide the 250.0 GWh winter delivery block by `eta_rt`.
**Result:** Hydraulic round-trip conversion efficiency **eta_rt = {figs['s1_eta_rt']:.4f}** (band {b['s1_eta_rt'][0]:.4f} to {b['s1_eta_rt'][1]:.4f}), mean daily natural alpine inflow **{figs['s1_e_nat_mwh_day']:.1f} MWh/day** (band {b['s1_e_nat_mwh_day'][0]:.1f} to {b['s1_e_nat_mwh_day'][1]:.1f}), and gross pumping requirement **{figs['s1_pump_req_gwh']:.1f} GWh** (band {b['s1_pump_req_gwh'][0]:.1f} to {b['s1_pump_req_gwh'][1]:.1f}).

### Independent step 2: Winter 2028/29 Uniform Marginal Clearing price, cost spread, and capture ratio

1. Conform `nordpool_no5_settlement_ledger_2025_2027.json`, `nordpool_no5_offpeak_pumping_prices_2025_2027.csv`, and `ecb_eur_nok_fx_reference_2025_2027.csv` via the station ETL, retaining only `ACTIVE` `D+14_FINAL` `BIDDER_LOT` entries ({ct['auction_unique_events']:,} auctions, {ct['auction_lot_rows']:,} lots across 1,200 tenders each for N = 3, 4, and 5) and translating EUR prices via daily ECB FX rates, yielding a winter off-peak pumping mean of **{figs['s2_p_pump_offpeak_nok_mwh']:.2f} NOK/MWh** across {ct['offpeak_winter_hours']:,} flagged winter off-peak hours (`is_winter_offpeak = 1`).
2. Test bidder independence within historical Pay-As-Bid tenders: pairwise within-auction log-bid correlation is **r = {s2d['within_auction_log_bid_corr']:.4f}** (`p = {s2d['within_auction_log_bid_p']:.2e}`), showing that competing thermal/peaker costs carry a large multiplicative common daily fuel/balancing shock `A_t` alongside private plant efficiency `X_{{i,t}}` (`C_{{i,t}} = A_t * X_{{i,t}}`, `B_{{i,t}} = A_t * b_N(X_{{i,t}})`). This refutes both raw N = 5 Pay-As-Bid winning bids ({s2d['shortcuts']['n5_pab_win_price']:.2f} NOK/MWh) and pooled symmetric i.i.d. first-price LogNormal IPV inversion matching total log-bid variance ({s2d['shortcuts']['iid_ipv_r218_price']:.2f} NOK/MWh, which mistakes `Var(log A_t)` for private dispersion and inflates the 5-bidder cost spread to {s2d['shortcuts']['iid_ipv_r218_range']:.1f} NOK/MWh).
3. Separate the common auction shock `A_t` from private plant efficiency `X_{{i,t}}` via Krasnokutskaya (2011) / Kotlarski (1967) pairwise log-bid-difference Empirical Characteristic Function deconvolution (`log B_{{i,t}} - log B_{{j,t}} = log b_N(X_{{i,t}}) - log b_N(X_{{j,t}})`, algebraically invariant to `A_t`), matching the exact equilibrium first-price bid map `b_N(x)` jointly across `N in {{3, 4, 5}}`. Verify that implied common-shock mean `E[A]` matches across `N = 3, 4, 5` within {s2d['cross_n_ea_rel_spread_pct']:.2f}%.
4. Integrate the Winter 2028/29 5-bidder Uniform Marginal Clearing expectation `E[C_(1:5)] = E[A] * E[X_(1:5)]` and within-tender 5-bidder cost spread `E[C_(5:5) - C_(1:5)] = E[A] * E[X_(5:5) - X_(1:5)]`, and divide `E[C_(1:5)]` by the winter off-peak pumping mean.
**Result:** Expected Uniform Marginal Clearing price **E[C_(1:5)] = {figs['s2_e_c15_nok_mwh']:.2f} NOK/MWh** (band {b['s2_e_c15_nok_mwh'][0]:.1f} to {b['s2_e_c15_nok_mwh'][1]:.1f}), expected 5-bidder cost spread **E[C_(5:5) - C_(1:5)] = {figs['s2_rival_cost_range_nok_mwh']:.1f} NOK/MWh** (band {b['s2_rival_cost_range_nok_mwh'][0]:.1f} to {b['s2_rival_cost_range_nok_mwh'][1]:.1f}), and capture ratio **M_capture = {figs['s2_m_capture']:.4f}** (band {b['s2_m_capture'][0]:.4f} to {b['s2_m_capture'][1]:.4f}).

### Independent step 3: Winter 2028/29 firm turbine availability and preventive overhaul equilibrium

1. Conform `governor_event_streams_2025_2027.jsonl` joined to `turbine_outage_historian_2025_2027.sqlite` via the station ETL, excluding parent `CASCADE_GROUP` summaries and superseded revisions to obtain {ct['turbine_panel_rows']:,} unit-months across 24 reversible Francis units (12 `LOW_HEAD` units with mean monthly wear increment {s3d['mean_dx_slow']:.4f} and 12 `HIGH_HEAD` units with mean monthly wear increment {s3d['mean_dx_fast']:.4f}, totaling {ct['turbine_overhaul_events']} historical overhauls).
2. Compare preventive overhaul rates across `LOW_HEAD` versus `HIGH_HEAD` units at identical wear states `x in {{6..10}}` ({s3d['oh_rate_low_head_x6_10']:.4f} vs {s3d['oh_rate_high_head_x6_10']:.4f}) and test dynamic continuation against a myopic (`beta = 0`) choice specification (`2 * DeltaLL = {s3d['lrt_vs_myopic_2dll']:.2f}`), establishing that overhaul scheduling responds to forward-looking Bellman continuation values calibrated to Nordfjord's actual 350-month fleet practice rather than static thresholds or physical downtime hours alone.
3. Estimate structural wear-outage disutility and preventive overhaul cost jointly across both cascades via Rust nested fixed-point Logit Bellman MLE at the filed discount factor `beta = 0.96` (`lambda_hist = 1.0`, start-of-month reset `x_{{t+1}} = 0 + dx`, baseline `x = 0` normalized to zero incremental penalty), recovering `theta_1 = {s3d['theta1_nfxp']:.4f}` and `RC = {s3d['rc_nfxp']:.4f}`.
4. Solve the Winter 2028/29 Bellman fixed point using the filed four-step peak-shaving wear distribution `(0.10, 0.35, 0.35, 0.20)` (`E[dx] = 1.65/month`) and contractual outage penalty multiplier `lambda_W29 = 5.4`, compute the stationary Markov wear distribution `pi(x)`, and evaluate firm availability `A_firm = 1 - 0.76 * OH_rate - E[(1 - p(x)) * (0.004 + 0.003 * x)]`.
**Result:** Winter 2028/29 firm turbine availability **A_firm = {figs['s3_a_firm']:.4f}** (band {b['s3_a_firm'][0]:.4f} to {b['s3_a_firm'][1]:.4f}), equilibrium monthly overhaul rate **{figs['s3_oh_rate_w29']:.4f}** (band {b['s3_oh_rate_w29'][0]:.4f} to {b['s3_oh_rate_w29'][1]:.4f}), and steady-state mean wear state **{figs['s3_mean_wear_w29']:.3f}** (band {b['s3_mean_wear_w29'][0]:.3f} to {b['s3_mean_wear_w29'][1]:.3f}).

### Combine

Multiply the three independent stage estimates under Term Sheet NK-PSH-2029 Section 3.1:
- **G1_Energy_Spread_Cov** = `eta_rt * M_capture` = `{figs['s1_eta_rt']:.4f} * {figs['s2_m_capture']:.4f}` = **{figs['g1_energy_spread_cov']:.4f}** (inside [{g1_lo:.2f}, {g1_hi:.2f})).
- **G2_Firm_Capture_Yield** = `M_capture * A_firm` = `{figs['s2_m_capture']:.4f} * {figs['s3_a_firm']:.4f}` = **{figs['g2_firm_capture_yield']:.4f}** (inside [{g2_lo:.2f}, {g2_hi:.2f})).
- **ACR_2029** = `eta_rt * M_capture * A_firm` = `{figs['s1_eta_rt']:.4f} * {figs['s2_m_capture']:.4f} * {figs['s3_a_firm']:.4f}` = **{figs['acr_2029']:.4f}** (inside [{acr_lo:.2f}, {acr_hi:.2f}), certifying **{band}**, {mw} MW).

## Alternative Answers / Paths

### Valid routes

1. **Alternative Lewbel 2SLS scalings (squared SD, linear SD, or hourly MAD):** Using 2SLS on squared shift SDs (`eta_rt = {s1d['variants']['v_lewbel_2sls']:.4f}`), unsquared linear shift SDs (`{s1d['variants']['v_lewbel_linz']:.4f}`), or hourly MAD dispersion (`{s1d['variants']['v_lewbel_mad']:.4f}`) remains tightly inside the Step 1 band and certifies **{band}** (`ACR_2029` within {cs['acr_min']:.4f} to {cs['acr_max']:.4f}).
2. **Rigobon (2003) tercile regime IV or Heteroskedastic Bivariate Gaussian MLE:** Splitting shifts into high- vs low-volatility terciles (`eta_rt = {s1d['variants']['v_rigobon_regime']:.4f}`) or maximizing the full heteroskedastic bivariate Gaussian likelihood (`{s1d['variants']['v_hetero_mle']:.4f}`) preserves both efficiency and **{band}**.
3. **Pairwise log-bid-difference variance deconvolution across right-skewed cost families:** Matching unbiased within-auction log-bid variance under LogNormal (`M_capture = {s2d['variants']['v_pair_var_ln']:.4f}`, `E[C_(1:5)] = {s2d['variants_ec15']['v_pair_var_ln']:.2f}`), Gamma (`{s2d['variants']['v_pair_var_gam']:.4f}`, `{s2d['variants_ec15']['v_pair_var_gam']:.2f}`), or Inverse-Gaussian (`{s2d['variants']['v_pair_var_ig']:.4f}`, `{s2d['variants_ec15']['v_pair_var_ig']:.2f}`) private-cost laws keeps `ACR_2029` strictly inside [{acr_lo:.2f}, {acr_hi:.2f}) (**{band}**).
4. **Pairwise-ECF Gamma or Adaptive Gauss-Hermite Random-Effects MLE:** Fitting Pairwise-ECF Gamma (`M_capture = {s2d['variants']['v_pair_ecf_gam']:.4f}`) or integrating out `log A_t` by adaptive Gauss-Hermite quadrature RE-MLE (`M_capture = {s2d['variants']['v_re_mle_ln']:.4f}`, `E[C_(1:5)] = {s2d['variants_ec15']['v_re_mle_ln']:.2f}`) yields the same **{band}** call.
5. **Gaussian Probit DDC or Hotz-Miller CCP inversion:** Replacing Type-I EV Logit NFXP with Gaussian Probit Bellman MLE (`A_firm = {s3d['variants']['v_probit_ddc']:.4f}`) or two-step Hotz-Miller matrix-inversion CCP (`{s3d['variants']['v_hotz_miller_ccp']:.4f}`) produces tight agreement and certifies **{band}**.
6. **Empirical-transition NFXP, Minimum-Distance Bellman, or discount-factor sensitivity:** Using state-by-state empirical transitions (`A_firm = {s3d['variants']['v_emp_p_nfxp']:.4f}`), Chamberlain weighted minimum-distance Bellman (`{s3d['variants']['v_bellman_md']:.4f}`), or discount-factor sensitivity at `beta = {s3d['beta_sensitivity']:.2f}` (`{s3d['variants']['v_nfxp_beta95']:.4f}`) holds **{band}** across all valid model specifications (`ACR_2029` span {cs['acr_min']:.4f} to {cs['acr_max']:.4f}).

### Tempting wrong approaches

1. **Standard predictive OLS, empirical N=5 Pay-As-Bid mean, and fixed-policy Markov availability:** Fitting weather-controlled OLS/GAM (`eta_rt = {s1d['shortcuts']['weather_ols']:.4f}` after linear 2SLS fails weak-IV), pricing Uniform Marginal Clearing from the historical N=5 Pay-As-Bid winning bid mean (`{s2d['shortcuts']['n5_pab_win_price']:.2f} NOK/MWh`, `M_capture = {s2d['shortcuts']['n5_pab_win_mcap']:.4f}`), and running a fixed high-head logistic overhaul policy on Winter 2028/29 wear (`A_firm = {s3d['shortcuts']['fixed_policy_high_head']:.4f}`) compounds upward bias to **ACR_2029 = {cs['routes']['rigorous_standard']['acr']:.4f}** and wrongly certifies **COMMIT_FULL** (320 MW). Ruled out by three internal data checks: OLS squared-residual heteroskedasticity against composite volatility (`r = {s1d['bp_ols_r']:.4f}`, `p = {s1d['bp_ols_p']:.2e}`; 3-df BP `LM = {s1d['bp3_ols_lm']:.2f}`) versus Lewbel structural homoskedasticity (`r = {s1d['bp_gmm_r']:.4f}`, `p = {s1d['bp_gmm_p']:.4f}`; 3-df BP `p = {s1d['bp3_gmm_p']:.4f}`), cross-N Pay-As-Bid shading shift, and slow-vs-fast identical-wear divergence (`2 * DeltaLL = {s3d['lrt_vs_myopic_2dll']:.2f}`); similarly, a deterministic physical-downtime DP ignores Nordfjord's actual 350-month fleet practice pinned in Term Sheet Section 2.3.
2. **Textbook symmetric i.i.d. IPV auction inversion ignoring common shocks or myopic (beta = 0) overhaul scaling:** Applying pooled symmetric i.i.d. first-price LogNormal IPV inversion matching total log-bid variance without separating `A_t` mistakes cross-auction fuel/balancing variance for private cost dispersion, crashing clearing price to **{s2d['shortcuts']['iid_ipv_r218_price']:.2f} NOK/MWh** (`M_capture = {s2d['shortcuts']['iid_ipv_r218_mcap']:.4f}`, dragging **ACR_2029 = {cs['routes']['iid_ipv_step2_only']['acr']:.4f}** into **DECLINE_MERCHANT**) and inflating the 5-bidder cost spread to **{s2d['shortcuts']['iid_ipv_r218_range']:.1f} NOK/MWh**; likewise, scaling a static myopic logit wear coefficient directly by `lambda_W29 = 5.4` collapses availability to **A_firm = {s3d['shortcuts']['myopic_beta0']:.4f}** (`ACR_2029 = {cs['routes']['myopic_step3_only']['acr']:.4f}`, **DECLINE_MERCHANT**). Both are ruled out by within-auction log-bid correlation (`r = {s2d['within_auction_log_bid_corr']:.4f}`, `p = {s2d['within_auction_log_bid_p']:.2e}`), the dynamic-vs-myopic likelihood-ratio check (`2 * DeltaLL = {s3d['lrt_vs_myopic_2dll']:.2f}`), and Term Sheet NK-PSH-2029 Sections 2.2 and 2.3.
"""

    out = out_root / "submission.md"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(md.lstrip("\n"))
    return out


# =============================================================================
# 5. ORCHESTRATOR
# =============================================================================

def build_goldens(figs: Dict[str, Any] | None = None, out_root: str | None = None) -> Path:
    root = Path(out_root) if out_root else Path(TASK_DIR)
    if figs is None:
        figs = json.loads(Path(GEN_DIR, "figures.json").read_text(encoding="utf-8"))

    golden_dir = root / "golden"
    if golden_dir.exists():
        for child in golden_dir.iterdir():
            if child.is_file():
                child.unlink()
    golden_dir.mkdir(parents=True, exist_ok=True)

    _write_commitment_json(golden_dir, figs)
    _write_coverage_workbook(golden_dir, figs)
    _write_repro_script(golden_dir, figs)
    _write_submission_md(root, figs)

    postprocess.own_mtimes(str(golden_dir), GOLDEN_STAMPS)
    postprocess.zip_folder(str(golden_dir), str(root / "golden.zip"), zone="Europe/Oslo")
    print(f"  Goldens built: 3 files in {golden_dir}, golden.zip, and {root / 'submission.md'}")
    return golden_dir


if __name__ == "__main__":
    build_goldens()
