#!/usr/bin/env python3
"""task22/generator/goldens.py -- Architecture 19 golden deliverables builder.

Emits all three deliverables requested by prompt.txt directly from figures.json
into task22/golden/ and packs task22/golden.zip:
  1. wcgl_fy2029_reliability_allocation.json
  2. wcgl_fy2029_capital_allocation_model.xlsx  (6 domain-native live-formula tabs)
  3. wcgl_fy2029_board_capital_briefing.pptx    (6-slide executive deck with 4 native charts)
"""
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
REPO_ROOT = TASK_DIR.parent
WRITERS_DIR = REPO_ROOT / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

sys.path.insert(0, str(WRITERS_DIR))
import postprocess  # noqa: E402

GOLDEN_MTIMES = {
    "wcgl_fy2029_reliability_allocation.json": dt.datetime(2026, 7, 3, 2, 18, 44, tzinfo=dt.timezone.utc),
    "wcgl_fy2029_capital_allocation_model.xlsx": dt.datetime(2026, 7, 5, 4, 32, 19, tzinfo=dt.timezone.utc),
    "wcgl_fy2029_board_capital_briefing.pptx": dt.datetime(2026, 7, 6, 5, 14, 52, tzinfo=dt.timezone.utc),
}


def _write_json_filing(golden_dir, figs):
    al = figs["allocation"]
    ws = figs["workstreams"]
    gr = figs["graded"]
    se = figs["se"]
    bd = figs["bands"]
    sd = figs["step_details"]
    cf = figs["conformation"]

    payload = {
        "filing_register": "New Zealand Commerce Commission DPP4 AMP Capital Register",
        "operator": "Waitaki-Canterbury Grid Lines Ltd",
        "standard": "WCGL-AMP-2028-04",
        "planning_year": "FY2028/29 (2028-04-01 to 2029-03-31)",
        "as_of_date": "2026-06-30",
        "currency": "NZD",
        "recommendation": {
            "summary": (
                "Commit NZD 24.0M across three NZD 8.0M Base Tranches (W1_Feeder NZD 8.0M, "
                "W2_Substation NZD 8.0M, W3_Automation NZD 8.0M) and retain NZD 8.0M in Contingency Reserve."
            ),
            "allocation_token": figs["call_verdict"],
            "total_budget_cap_nzdm": al["Budget_Cap_NZDM"],
            "total_committed_nzdm": al["Total_Committed_NZDM"],
            "contingency_reserve_nzdm": al["Contingency_Reserve_NZDM"],
            "tranches_committed": al["Tranches_Committed"],
            "max_tranches": al["Max_Tranches"],
        },
        "workstream_allocation": [
            {
                "workstream_id": "W1_Feeder",
                "title": "11 kV Feeder Load-Transfer Hardening",
                "funding_tier": "BASE TRANCHE",
                "tranches": 1,
                "allocated_capex_nzdm": al["W1_Feeder_NZDM"],
                "annual_benefit_nzdm": ws["W1_Feeder"]["annual_benefit_nzdm"],
                "annual_capex_charge_nzdm": al["Annual_Capex_Charge_NZDM"],
                "base_bcr": ws["W1_Feeder"]["bcr"],
                "bcr_headroom_above_1_25": ws["W1_Feeder"]["headroom_floor"],
                "bcr_margin_below_2_25": ws["W1_Feeder"]["headroom_expansion"],
                "valid_family_bcr_range": [ws["W1_Feeder"]["bcr_family_min"], ws["W1_Feeder"]["bcr_family_max"]],
                "primary_method": "Student-t simultaneous pseudo-maximum likelihood on weather- and two-way-FE-residualized 11 kV feeder panel",
            },
            {
                "workstream_id": "W2_Substation",
                "title": "33/11 kV Transformer-Bay Thermal Reconditioning",
                "funding_tier": "BASE TRANCHE",
                "tranches": 1,
                "allocated_capex_nzdm": al["W2_Substation_NZDM"],
                "annual_benefit_nzdm": ws["W2_Substation"]["annual_benefit_nzdm"],
                "annual_capex_charge_nzdm": al["Annual_Capex_Charge_NZDM"],
                "base_bcr": ws["W2_Substation"]["bcr"],
                "bcr_headroom_above_1_25": ws["W2_Substation"]["headroom_floor"],
                "bcr_margin_below_2_25": ws["W2_Substation"]["headroom_expansion"],
                "valid_family_bcr_range": [ws["W2_Substation"]["bcr_family_min"], ws["W2_Substation"]["bcr_family_max"]],
                "primary_method": "Heckman (1981) joint initial-conditions dynamic random-effects logit MLE across 6,000 transformer bays over 7 NZ financial years",
            },
            {
                "workstream_id": "W3_Automation",
                "title": "66 kV Subtransmission and Regional Fault-Isolation Rollout",
                "funding_tier": "BASE TRANCHE",
                "tranches": 1,
                "allocated_capex_nzdm": al["W3_Automation_NZDM"],
                "annual_benefit_nzdm": ws["W3_Automation"]["annual_benefit_nzdm"],
                "annual_capex_charge_nzdm": al["Annual_Capex_Charge_NZDM"],
                "base_bcr": ws["W3_Automation"]["bcr"],
                "bcr_headroom_above_1_25": ws["W3_Automation"]["headroom_floor"],
                "bcr_margin_below_2_25": ws["W3_Automation"]["headroom_expansion"],
                "valid_family_bcr_range": [ws["W3_Automation"]["bcr_family_min"], ws["W3_Automation"]["bcr_family_max"]],
                "primary_method": "Robins (1986) sequential iterated conditional expectations (ICE) G-formula evaluating full two-stage automation (1,1) versus manual switching (0,0)",
            },
        ],
        "subclass_reliability_estimates": {
            "W1_Plains_Avoided_MWh": {"estimate": gr["W1_Plains_Avoided_MWh"], "se": se["W1_Plains_Avoided_MWh"], "band": bd["W1_Plains_Avoided_MWh"], "unit": "MWh/yr"},
            "W1_Coastal_Avoided_MWh": {"estimate": gr["W1_Coastal_Avoided_MWh"], "se": se["W1_Coastal_Avoided_MWh"], "band": bd["W1_Coastal_Avoided_MWh"], "unit": "MWh/yr"},
            "W2_Industrial_Avoided_MWh": {"estimate": gr["W2_Industrial_Avoided_MWh"], "se": se["W2_Industrial_Avoided_MWh"], "band": bd["W2_Industrial_Avoided_MWh"], "unit": "MWh/yr"},
            "W2_Suburban_Avoided_MWh": {"estimate": gr["W2_Suburban_Avoided_MWh"], "se": se["W2_Suburban_Avoided_MWh"], "band": bd["W2_Suburban_Avoided_MWh"], "unit": "MWh/yr"},
            "W3_Plains_Saved_Min": {"estimate": gr["W3_Plains_Saved_Min"], "se": se["W3_Plains_Saved_Min"], "band": bd["W3_Plains_Saved_Min"], "unit": "expected minutes saved"},
            "W3_Foothills_Saved_Min": {"estimate": gr["W3_Foothills_Saved_Min"], "se": se["W3_Foothills_Saved_Min"], "band": bd["W3_Foothills_Saved_Min"], "unit": "expected minutes saved"},
        },
        "archive_conformation": {
            "feeder_monthly_rows": cf["step1_rows"]["raw"],
            "feeder_control_switching_events": cf["step1_switching_log"]["raw"],
            "feeder_unplanned_curtailments": sd["step1"]["sw_unplanned_total"],
            "bay_thermal_trip_rows": cf["step2_trips"]["raw"],
            "bay_load_jsonl_raw_lines": cf["step2_jsonl"]["raw"],
            "bay_load_settled_rows": cf["step2_jsonl"]["settled"],
            "bay_load_superseded_provisional_rows": cf["step2_jsonl"]["superseded"],
            "restoration_tickets_raw": cf["step3_tickets"]["raw"],
            "restoration_tickets_unplanned_active": cf["step3_tickets"]["unplanned"],
            "restoration_tickets_planned_excluded": cf["step3_tickets"]["planned_excluded"],
            "circuits_joined_from_xml": cf["circuits"],
            "excluded_out_of_scope_archives": [
                "transpower_gxp_spot_prices_2024_2026.json",
                "nz_south_island_hydro_storage_2020_2026.xlsx",
            ],
        },
        "key_diagnostics": {
            "W1_Feeder": {
                "operational_curtailment_evidence": {
                    "source": "feeder_control_switching_log_2021_2026.csv",
                    "unplanned_curtailment_events": [sd["step1"]["sw_unplanned_plains"], sd["step1"]["sw_unplanned_coastal"]],
                    "mean_instantaneous_load_change_mw": [sd["step1"]["sw_mean_drop_plains_mw"], sd["step1"]["sw_mean_drop_coastal_mw"]],
                    "pct_curtailed_below_pre_switch": [sd["step1"]["sw_pct_neg_plains"], sd["step1"]["sw_pct_neg_coastal"]],
                    "monthly_outage_curtailment_corr": [sd["step1"]["sw_corr_y_count_plains"], sd["step1"]["sw_corr_y_count_coastal"]],
                    "cubic_exogenous_bcr": sd["step1"]["cubic_bcr"],
                },
                "lr_vs_homoskedastic_exog": [sd["step1"]["lr_vs_hom_plains"], sd["step1"]["lr_vs_hom_coastal"]],
                "lr_vs_heteroskedastic_exog": [sd["step1"]["lr_vs_het_plains"], sd["step1"]["lr_vs_het_coastal"]],
                "cumulant_norm_golden_vs_twfe": {
                    "plains": [sd["step1"]["k_gold_plains"], sd["step1"]["k_twfe_plains"]],
                    "coastal": [sd["step1"]["k_gold_coastal"], sd["step1"]["k_twfe_coastal"]],
                },
            },
            "W2_Substation": {
                "lr_wooldridge_vs_naive_re": [sd["step2"]["lr_wl_vs_nre_ind"], sd["step2"]["lr_wl_vs_nre_sub"]],
                "distant_lag_recurrence_obs_vs_gold_vs_naive_re": {
                    "industrial": [sd["step2"]["p_dl_obs_ind"], sd["step2"]["p_dl_gold_ind"], sd["step2"]["p_dl_nre_ind"]],
                    "suburban": [sd["step2"]["p_dl_obs_sub"], sd["step2"]["p_dl_gold_sub"], sd["step2"]["p_dl_nre_sub"]],
                },
                "honore_kyriazidou_gamma": [sd["step2"]["gamma_hk_ind"], sd["step2"]["gamma_hk_sub"]],
            },
            "W3_Automation": {
                "collider_confounder_triad_tstats": {
                    "plains": [sd["step3"]["t_a1_L2_plains"], sd["step3"]["t_L2_a2_plains"], sd["step3"]["t_L2_Y_plains"]],
                    "foothills": [sd["step3"]["t_a1_L2_foothills"], sd["step3"]["t_L2_a2_foothills"], sd["step3"]["t_L2_Y_foothills"]],
                },
                "stage2_propensity_bounds": {
                    "plains": [sd["step3"]["p2_min_plains"], sd["step3"]["p2_max_plains"]],
                    "foothills": [sd["step3"]["p2_min_foothills"], sd["step3"]["p2_max_foothills"]],
                },
            },
        },
    }
    out = golden_dir / "wcgl_fy2029_reliability_allocation.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _style_sheet_print(ws):
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.views.sheetView[0].showGridLines = True


def _autosize(ws, min_w=11, max_w=54):
    for col in ws.columns:
        idx = col[0].column
        best = min_w
        for cell in col:
            val = cell.value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(s) + 4))
        ws.column_dimensions[get_column_letter(idx)].width = best


def _write_xlsx_model(golden_dir, figs):
    wb = openpyxl.Workbook()
    gr_ex = figs["graded_exact"]
    se = figs["se"]
    bd = figs["bands"]
    sd = figs["step_details"]
    cf = figs["conformation"]

    c_teal = PatternFill("solid", fgColor="0F3D4C")
    c_banner = PatternFill("solid", fgColor="E6F4F1")
    c_zebra = PatternFill("solid", fgColor="F8FAFC")
    c_total = PatternFill("solid", fgColor="EDF4F7")
    c_warn = PatternFill("solid", fgColor="FEF3C7")

    f_title = Font(name="Calibri", size=13, bold=True, color="0F3D4C")
    f_sub = Font(name="Calibri", size=9.5, italic=True, color="475569")
    f_banner = Font(name="Calibri", size=10.5, bold=True, color="0B4F3A")
    f_sec = Font(name="Calibri", size=10.5, bold=True, color="0F3D4C")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="1E293B")
    f_bold = Font(name="Calibri", size=10, bold=True, color="0F172A")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med_teal = Side(style="medium", color="0F3D4C")
    bdr_row = Border(bottom=thin)
    bdr_tot = Border(top=thin, bottom=med_teal)
    bdr_box = Border(left=med_teal, right=thin, top=thin, bottom=thin)

    # Exact 6 domain-native tabs per DESIGN_NOTE.md
    ws_exec = wb.active
    ws_exec.title = "Executive Summary"
    ws_cap = wb.create_sheet("Capital Schedule")
    ws_s1 = wb.create_sheet("Feeder Hardening")
    ws_s2 = wb.create_sheet("Bay Reconditioning")
    ws_s3 = wb.create_sheet("Restoration Automation")
    ws_conf = wb.create_sheet("Conformation Notes")

    # =========================================================================
    # TAB 3: Feeder Hardening (W1_Feeder)
    # =========================================================================
    ws_s1["A1"] = "Workstream 1: 11 kV Feeder Load-Transfer Hardening (FY2028/29)"
    ws_s1["A1"].font = f_title
    ws_s1["A2"] = "Closed Archive: FY2021/22 to FY2025/26 (240 feeders x 60 NZ financial months = 14,400 conformed rows) | Estimator: Student-t Simultaneous PML"
    ws_s1["A2"].font = f_sub

    s1_hdrs = [
        "Feeder Class", "Operated Feeders", "Months/Yr", "Uniform Relief (MW)",
        "Structural Slope (MWh/mo per MW)", "Avoided Outage Energy (MWh/yr)",
        "Std Error (MWh/yr)", "Valid Band Low", "Valid Band High", "Annual VoLL Benefit (NZD M)",
    ]
    for c, h in enumerate(s1_hdrs, 1):
        cell = ws_s1.cell(4, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws_s1.row_dimensions[4].height = 28

    s1_rows = [
        ("Plains Rural", 120, 12, 0.19, gr_ex["W1_Plains_Avoided_MWh"] / (120 * 12 * 0.19), se["W1_Plains_Avoided_MWh"], bd["W1_Plains_Avoided_MWh"][0], bd["W1_Plains_Avoided_MWh"][1]),
        ("Coastal Mixed", 120, 12, 0.18, gr_ex["W1_Coastal_Avoided_MWh"] / (120 * 12 * 0.18), se["W1_Coastal_Avoided_MWh"], bd["W1_Coastal_Avoided_MWh"][0], bd["W1_Coastal_Avoided_MWh"][1]),
    ]
    for idx, r in enumerate(s1_rows, 5):
        ws_s1.cell(idx, 1, r[0]).font = f_bold
        ws_s1.cell(idx, 2, r[1]).number_format = "#,##0"
        ws_s1.cell(idx, 3, r[2]).number_format = "#,##0"
        ws_s1.cell(idx, 4, r[3]).number_format = "0.00"
        ws_s1.cell(idx, 5, r[4]).number_format = "0.0000"
        ws_s1.cell(idx, 6, f"=B{idx}*C{idx}*D{idx}*E{idx}").number_format = "#,##0.00"
        ws_s1.cell(idx, 7, r[5]).number_format = "#,##0.00"
        ws_s1.cell(idx, 8, r[6]).number_format = "#,##0.00"
        ws_s1.cell(idx, 9, r[7]).number_format = "#,##0.00"
        ws_s1.cell(idx, 10, f"=F{idx}*'Capital Schedule'!$C$10").number_format = "#,##0.000"
        for c in range(1, 11):
            cell = ws_s1.cell(idx, c)
            if c > 1:
                cell.font = f_body
                cell.alignment = Alignment(horizontal="right", indent=1)
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)
            cell.border = bdr_row

    ws_s1.cell(7, 1, "Workstream 1 Total").font = f_bold
    ws_s1.cell(7, 2, "=SUM(B5:B6)").number_format = "#,##0"
    ws_s1.cell(7, 6, "=SUM(F5:F6)").number_format = "#,##0.00"
    ws_s1.cell(7, 10, "=SUM(J5:J6)").number_format = "#,##0.000"
    for c in range(1, 11):
        cell = ws_s1.cell(7, c)
        cell.fill = c_total
        cell.border = bdr_tot
        if c > 1:
            cell.font = f_bold
            cell.alignment = Alignment(horizontal="right", indent=1)
        else:
            cell.alignment = Alignment(horizontal="left", indent=1)

    ws_s1["A9"] = "Estimator Sensitivity and Structural Diagnostics (11 kV Feeder Archive)"
    ws_s1["A9"].font = f_sec
    for c, h in enumerate(["Specification", "Plains (MWh/yr)", "Coastal (MWh/yr)", "W1 BCR", "Funding Tier", "Diagnostic Assessment"], 1):
        cell = ws_s1.cell(10, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")

    s1_comp = [
        ("Student-t Simultaneous PML (Filed)", "=F5", "=F6", "=J7/'Capital Schedule'!$C$7", "BASE TRANCHE", f"LR vs Hom Exog +{sd['step1']['lr_vs_hom_plains']:.1f}/+{sd['step1']['lr_vs_hom_coastal']:.1f}; Cumulant norm {sd['step1']['k_gold_plains']:.3f}/{sd['step1']['k_gold_coastal']:.3f}"),
        ("FastICA (logcosh)", sd["step1"]["variants"][9]["plains_mwh"], sd["step1"]["variants"][9]["coastal_mwh"], sd["step1"]["variants"][9]["bcr"], "BASE TRANCHE", "Consistent non-Gaussian ICA inside band"),
        ("2-Step 4th-Order Cumulant GMM", sd["step1"]["variants"][6]["plains_mwh"], sd["step1"]["variants"][6]["coastal_mwh"], sd["step1"]["variants"][6]["bcr"], "BASE TRANCHE", "Consistent higher-moment GMM inside band"),
        ("Laplace Simultaneous PML", sd["step1"]["variants"][1]["plains_mwh"], sd["step1"]["variants"][1]["coastal_mwh"], sd["step1"]["variants"][1]["bcr"], "BASE TRANCHE", "Consistent heavy-tail PML inside band"),
        ("42-Month Subperiod Student-t PML", sd["step1"]["variants"][15]["plains_mwh"], sd["step1"]["variants"][15]["coastal_mwh"], sd["step1"]["variants"][15]["bcr"], "BASE TRANCHE", "Subperiod stability check inside band"),
        ("Two-Way FE Panel OLS (Refuted)", sd["step1"]["twfe_plains_mwh"], sd["step1"]["twfe_coastal_mwh"], sd["step1"]["twfe_bcr"], "DEFER", f"Contradicted by {sd['step1']['sw_unplanned_total']:,} switching curtailments ({sd['step1']['sw_mean_drop_plains_mw']:.2f}/{sd['step1']['sw_mean_drop_coastal_mw']:.2f} MW) and cumulant norm {sd['step1']['k_twfe_plains']:.3f}/{sd['step1']['k_twfe_coastal']:.3f}"),
        ("Cubic Exogenous FE OLS (Refuted)", sd["step1"]["cubic_plains_mwh"], sd["step1"]["cubic_coastal_mwh"], sd["step1"]["cubic_bcr"], "DEFER", f"Assumes zero reverse curtailment; contradicted by switching log ({sd['step1']['sw_pct_neg_plains']:.1f}% < 0, r={sd['step1']['sw_corr_y_count_plains']:.3f}/{sd['step1']['sw_corr_y_count_coastal']:.3f})"),
        ("Heteroskedastic Exog Student-t MLE (Refuted)", sd["step1"]["het_plains_mwh"], sd["step1"]["het_coastal_mwh"], sd["step1"]["het_bcr"], "DEFER", f"Imposes zero reverse feedback; contradicted by switching log and LR +{sd['step1']['lr_vs_het_plains']:.1f}/+{sd['step1']['lr_vs_het_coastal']:.1f}"),
        ("First-Differenced OLS (Refuted)", sd["step1"]["fd_plains_mwh"], sd["step1"]["fd_coastal_mwh"], sd["step1"]["fd_bcr"], "DEFER", "Differencing preserves contemporaneous feedback bias"),
    ]
    for r_i, row in enumerate(s1_comp, 11):
        for c_i, val in enumerate(row, 1):
            cell = ws_s1.cell(r_i, c_i, val)
            cell.font = f_bold if r_i == 11 else f_body
            cell.border = bdr_row
            if r_i >= 16:
                cell.fill = c_warn
            elif r_i % 2 == 0:
                cell.fill = c_zebra
            if c_i in (2, 3):
                cell.number_format = "#,##0.00"
                cell.alignment = Alignment(horizontal="right", indent=1)
            elif c_i == 4:
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right", indent=1)
            elif c_i == 5:
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)

    # =========================================================================
    # TAB 4: Bay Reconditioning (W2_Substation)
    # =========================================================================
    ws_s2["A1"] = "Workstream 2: 33/11 kV Transformer-Bay Thermal Reconditioning (FY2028/29)"
    ws_s2["A1"].font = f_title
    ws_s2["A2"] = "Closed Archive: FY2019/20 to FY2025/26 (6,000 bays x 7 FYs = 42,000 bay-years + settled NDJSON peak load) | Estimator: Heckman Joint RE Logit MLE"
    ws_s2["A2"].font = f_sub

    s2_hdrs = [
        "Transformer-Bay Class", "Operated Bays", "Avoided Trip Rate (trips/bay-yr)", "Mean Outage per Trip (MWh)",
        "Avoided Annual Trips", "Avoided Thermal Energy (MWh/yr)",
        "Std Error (MWh/yr)", "Valid Band Low", "Valid Band High", "Annual VoLL Benefit (NZD M)",
    ]
    for c, h in enumerate(s2_hdrs, 1):
        cell = ws_s2.cell(4, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws_s2.row_dimensions[4].height = 28

    s2_rows = [
        ("Industrial Baseload", 3000, sd["step2"]["avoid_rate_ind"], "'Capital Schedule'!$C$11", se["W2_Industrial_Avoided_MWh"], bd["W2_Industrial_Avoided_MWh"][0], bd["W2_Industrial_Avoided_MWh"][1]),
        ("Suburban Mixed", 3000, sd["step2"]["avoid_rate_sub"], "'Capital Schedule'!$C$12", se["W2_Suburban_Avoided_MWh"], bd["W2_Suburban_Avoided_MWh"][0], bd["W2_Suburban_Avoided_MWh"][1]),
    ]
    for idx, r in enumerate(s2_rows, 5):
        ws_s2.cell(idx, 1, r[0]).font = f_bold
        ws_s2.cell(idx, 2, r[1]).number_format = "#,##0"
        ws_s2.cell(idx, 3, r[2]).number_format = "0.000000"
        ws_s2.cell(idx, 4, f"={r[3]}").number_format = "0.000"
        ws_s2.cell(idx, 5, f"=B{idx}*C{idx}").number_format = "#,##0.00"
        ws_s2.cell(idx, 6, f"=E{idx}*D{idx}").number_format = "#,##0.00"
        ws_s2.cell(idx, 7, r[4]).number_format = "#,##0.00"
        ws_s2.cell(idx, 8, r[5]).number_format = "#,##0.00"
        ws_s2.cell(idx, 9, r[6]).number_format = "#,##0.00"
        ws_s2.cell(idx, 10, f"=F{idx}*'Capital Schedule'!$C$10").number_format = "#,##0.000"
        for c in range(1, 11):
            cell = ws_s2.cell(idx, c)
            if c > 1:
                cell.font = f_body
                cell.alignment = Alignment(horizontal="right", indent=1)
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)
            cell.border = bdr_row

    ws_s2.cell(7, 1, "Workstream 2 Total").font = f_bold
    ws_s2.cell(7, 2, "=SUM(B5:B6)").number_format = "#,##0"
    ws_s2.cell(7, 5, "=SUM(E5:E6)").number_format = "#,##0.00"
    ws_s2.cell(7, 6, "=SUM(F5:F6)").number_format = "#,##0.00"
    ws_s2.cell(7, 10, "=SUM(J5:J6)").number_format = "#,##0.000"
    for c in range(1, 11):
        cell = ws_s2.cell(7, c)
        cell.fill = c_total
        cell.border = bdr_tot
        if c > 1:
            cell.font = f_bold
            cell.alignment = Alignment(horizontal="right", indent=1)
        else:
            cell.alignment = Alignment(horizontal="left", indent=1)

    ws_s2["A9"] = "Estimator Sensitivity and Initial-Conditions Diagnostics (33/11 kV Transformer-Bay Archive)"
    ws_s2["A9"].font = f_sec
    for c, h in enumerate(["Specification", "Industrial (MWh/yr)", "Suburban (MWh/yr)", "W2 BCR", "Funding Tier", "Diagnostic Assessment"], 1):
        cell = ws_s2.cell(10, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")

    s2_comp = [
        ("Heckman Joint RE Logit MLE Q=20 (Filed)", "=F5", "=F6", "=J7/'Capital Schedule'!$C$7", "BASE TRANCHE", f"Initial-cond LR +{sd['step2']['lr_wl_vs_nre_ind']:.1f}/+{sd['step2']['lr_wl_vs_nre_sub']:.1f}; distant-lag {sd['step2']['p_dl_gold_ind']:.3f}/{sd['step2']['p_dl_gold_sub']:.3f} vs obs {sd['step2']['p_dl_obs_ind']:.3f}/{sd['step2']['p_dl_obs_sub']:.3f}"),
        ("Wooldridge Dynamic RE Logit CMLE Q=20", sd["step2"]["variants"][5]["ind_mwh"], sd["step2"]["variants"][5]["sub_mwh"], sd["step2"]["variants"][5]["bcr"], "BASE TRANCHE", f"Consistent initial-conditions CMLE; HK gamma={sd['step2']['gamma_hk_ind']:.3f}/{sd['step2']['gamma_hk_sub']:.3f}"),
        ("Rabe-Hesketh-Skrondal Constrained CMLE", sd["step2"]["variants"][10]["ind_mwh"], sd["step2"]["variants"][10]["sub_mwh"], sd["step2"]["variants"][10]["bcr"], "BASE TRANCHE", "Consistent constrained initial-conditions CMLE inside band"),
        ("2-Component Gaussian-Mixture RE CMLE", sd["step2"]["variants"][12]["ind_mwh"], sd["step2"]["variants"][12]["sub_mwh"], sd["step2"]["variants"][12]["bcr"], "BASE TRANCHE", "Flexible non-Gaussian random-effect distribution inside band"),
        ("Heckman-Singer K=5 Discrete-Mass MLE", sd["step2"]["variants"][13]["ind_mwh"], sd["step2"]["variants"][13]["sub_mwh"], sd["step2"]["variants"][13]["bcr"], "BASE TRANCHE", "Nonparametric discrete-support heterogeneity inside band"),
        ("Naive RE Dynamic Logit GLMM (Refuted)", sd["step2"]["nre_ind_mwh"], sd["step2"]["nre_sub_mwh"], sd["step2"]["nre_bcr"], "FULL EXPANSION", f"Omits Y_0 endogeneity; distant-lag {sd['step2']['p_dl_nre_ind']:.3f}/{sd['step2']['p_dl_nre_sub']:.3f} vs obs {sd['step2']['p_dl_obs_ind']:.3f}/{sd['step2']['p_dl_obs_sub']:.3f}"),
        ("Linear Arellano-Bond FD-2SLS (Refuted)", sd["step2"]["ab_ind_mwh"], sd["step2"]["ab_sub_mwh"], sd["step2"]["ab_bcr"], "FULL EXPANSION", "Overweights mid-propensity switchers across heterogeneous fleet"),
        ("Static Conditional FE Logit BUC (Refuted)", sd["step2"]["buc_ind_mwh"], sd["step2"]["buc_sub_mwh"], sd["step2"]["buc_bcr"], "DEFER", f"Static conditioning collapses dynamic gamma to {sd['step2']['buc_g_ind']:.3f}/{sd['step2']['buc_g_sub']:.3f}"),
        ("Linear TWFE Panel OLS (Refuted)", sd["step2"]["twfe_ind_mwh"], sd["step2"]["twfe_sub_mwh"], sd["step2"]["twfe_bcr"], "DEFER", "Short-T Nickell attenuation collapses persistence downward"),
    ]
    for r_i, row in enumerate(s2_comp, 11):
        for c_i, val in enumerate(row, 1):
            cell = ws_s2.cell(r_i, c_i, val)
            cell.font = f_bold if r_i == 11 else f_body
            cell.border = bdr_row
            if r_i >= 16:
                cell.fill = c_warn
            elif r_i % 2 == 0:
                cell.fill = c_zebra
            if c_i in (2, 3):
                cell.number_format = "#,##0.00"
                cell.alignment = Alignment(horizontal="right", indent=1)
            elif c_i == 4:
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right", indent=1)
            elif c_i == 5:
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)

    # =========================================================================
    # TAB 5: Restoration Automation (W3_Automation)
    # =========================================================================
    ws_s3["A1"] = "Workstream 3: 66 kV Subtransmission and Regional Fault-Isolation Rollout (FY2028/29)"
    ws_s3["A1"].font = f_title
    ws_s3["A2"] = "Closed Archive: FY2022/23 to FY2025/26 (28,000 unplanned tickets across 160 XML circuits; 2,800 planned excluded) | Estimator: Robins Sequential ICE"
    ws_s3["A2"].font = f_sub

    s3_hdrs = [
        "Operating Zone", "Active Unplanned Tickets", "Manual Regime E[Y(0,0)] (min)",
        "Full Auto Regime E[Y(1,1)] (min)", "Expected Restoration Saved (min)",
        "Std Error (min)", "Valid Band Low", "Valid Band High", "DPP4 Tariff (NZD M/min)", "Annual DPP4 Benefit (NZD M)",
    ]
    for c, h in enumerate(s3_hdrs, 1):
        cell = ws_s3.cell(4, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws_s3.row_dimensions[4].height = 28

    s3_rows = [
        ("Canterbury Plains", 14000, sd["step3"]["ey00_plains"], sd["step3"]["ey11_plains"], se["W3_Plains_Saved_Min"], bd["W3_Plains_Saved_Min"][0], bd["W3_Plains_Saved_Min"][1], "'Capital Schedule'!$C$13"),
        ("Foothills and Coastal", 14000, sd["step3"]["ey00_foothills"], sd["step3"]["ey11_foothills"], se["W3_Foothills_Saved_Min"], bd["W3_Foothills_Saved_Min"][0], bd["W3_Foothills_Saved_Min"][1], "'Capital Schedule'!$C$14"),
    ]
    for idx, r in enumerate(s3_rows, 5):
        ws_s3.cell(idx, 1, r[0]).font = f_bold
        ws_s3.cell(idx, 2, r[1]).number_format = "#,##0"
        ws_s3.cell(idx, 3, r[2]).number_format = "#,##0.00"
        ws_s3.cell(idx, 4, r[3]).number_format = "#,##0.00"
        ws_s3.cell(idx, 5, f"=C{idx}-D{idx}").number_format = "#,##0.00"
        ws_s3.cell(idx, 6, r[4]).number_format = "#,##0.00"
        ws_s3.cell(idx, 7, r[5]).number_format = "#,##0.00"
        ws_s3.cell(idx, 8, r[6]).number_format = "#,##0.00"
        ws_s3.cell(idx, 9, f"={r[7]}").number_format = "0.0000"
        ws_s3.cell(idx, 10, f"=E{idx}*I{idx}").number_format = "#,##0.000"
        for c in range(1, 11):
            cell = ws_s3.cell(idx, c)
            if c > 1:
                cell.font = f_body
                cell.alignment = Alignment(horizontal="right", indent=1)
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)
            cell.border = bdr_row

    ws_s3.cell(7, 1, "Workstream 3 Total").font = f_bold
    ws_s3.cell(7, 2, "=SUM(B5:B6)").number_format = "#,##0"
    ws_s3.cell(7, 10, "=SUM(J5:J6)").number_format = "#,##0.000"
    for c in range(1, 11):
        cell = ws_s3.cell(7, c)
        cell.fill = c_total
        cell.border = bdr_tot
        if c > 1:
            cell.font = f_bold
            cell.alignment = Alignment(horizontal="right", indent=1)
        else:
            cell.alignment = Alignment(horizontal="left", indent=1)

    ws_s3["A9"] = "Estimator Sensitivity and Sequential Feedback Diagnostics (66 kV Restoration Archive)"
    ws_s3["A9"].font = f_sec
    for c, h in enumerate(["Specification", "Plains Saved (min)", "Foothills Saved (min)", "W3 BCR", "Funding Tier", "Diagnostic Assessment"], 1):
        cell = ws_s3.cell(10, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")

    s3_comp = [
        ("Robins Sequential ICE Interacted (Filed)", "=E5", "=E6", "=J7/'Capital Schedule'!$C$7", "BASE TRANCHE", f"Triad t: A1->L2 {sd['step3']['t_a1_L2_plains']:.1f}/{sd['step3']['t_a1_L2_foothills']:.1f}; L2->A2 {sd['step3']['t_L2_a2_plains']:.1f}/{sd['step3']['t_L2_a2_foothills']:.1f}; L2->Y +{sd['step3']['t_L2_Y_plains']:.1f}/+{sd['step3']['t_L2_Y_foothills']:.1f}"),
        ("Parametric G-Computation (Linear)", sd["step3"]["variants"][5]["plains_min"], sd["step3"]["variants"][5]["foothills_min"], sd["step3"]["variants"][5]["bcr"], "BASE TRANCHE", "Consistent sequential G-computation inside band"),
        ("Robins SNMM G-Estimation (Linear)", sd["step3"]["variants"][8]["plains_min"], sd["step3"]["variants"][8]["foothills_min"], sd["step3"]["variants"][8]["bcr"], "BASE TRANCHE", "Consistent structural nested blip-down inside band"),
        ("MSM-IPTW Logit (Hajek)", sd["step3"]["variants"][10]["plains_min"], sd["step3"]["variants"][10]["foothills_min"], sd["step3"]["variants"][10]["bcr"], "BASE TRANCHE", f"Consistent inverse-probability weighting; p2 in [{sd['step3']['p2_min_plains']:.3f}, {sd['step3']['p2_max_plains']:.3f}]"),
        ("Sequential DR-AIPW (Logit + ICE)", sd["step3"]["variants"][14]["plains_min"], sd["step3"]["variants"][14]["foothills_min"], sd["step3"]["variants"][14]["bcr"], "BASE TRANCHE", "Consistent doubly-robust sequential AIPW inside band"),
        ("All-Covariate OLS Controlling for L2 (Refuted)", sd["step3"]["ols_L2_plains_min"], sd["step3"]["ols_L2_foothills_min"], sd["step3"]["ols_L2_bcr"], "DEFER", f"High R^2={sd['step3']['r2_olsL_plains']:.3f}/{sd['step3']['r2_olsL_foothills']:.3f}, yet collider L2 biases Stage 1 severely"),
        ("All-Covariate OLS Omitting L2 (Refuted)", sd["step3"]["ols_noL2_plains_min"], sd["step3"]["ols_noL2_foothills_min"], sd["step3"]["ols_noL2_bcr"], "FULL EXPANSION", "Leaves Stage 2 backfeed confounded by post-isolation backlog L2"),
        ("Single-Stage IPW on Z Alone (Refuted)", sd["step3"]["ipw_1stage_plains_min"], sd["step3"]["ipw_1stage_foothills_min"], sd["step3"]["ipw_1stage_bcr"], "FULL EXPANSION", "Ignores time-varying Stage 2 confounding via L2"),
        ("Raw (0,0) minus (1,1) Contrast (Refuted)", sd["step3"]["raw_plains_min"], sd["step3"]["raw_foothills_min"], sd["step3"]["raw_bcr"], "FULL EXPANSION", "Unadjusted baseline and time-varying confounding"),
    ]
    for r_i, row in enumerate(s3_comp, 11):
        for c_i, val in enumerate(row, 1):
            cell = ws_s3.cell(r_i, c_i, val)
            cell.font = f_bold if r_i == 11 else f_body
            cell.border = bdr_row
            if r_i >= 16:
                cell.fill = c_warn
            elif r_i % 2 == 0:
                cell.fill = c_zebra
            if c_i in (2, 3):
                cell.number_format = "#,##0.00"
                cell.alignment = Alignment(horizontal="right", indent=1)
            elif c_i == 4:
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right", indent=1)
            elif c_i == 5:
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)

    # =========================================================================
    # TAB 2: Capital Schedule (Governance Parameters + Live Tranche Allocation)
    # =========================================================================
    ws_cap["A1"] = "FY2028/29 Reliability Capital Budget Schedule (WCGL-AMP-2028-04)"
    ws_cap["A1"].font = f_title
    ws_cap["A2"] = "Binding NZD 32.0M Capital Cap | Integer NZD 8.0M Tranches | Live Formula Linkage to Workstream Tabs"
    ws_cap["A2"].font = f_sub

    ws_cap["A4"] = "Statutory Governance and DPP4 Tariff Parameters"
    ws_cap["A4"].font = f_sec
    for c, h in enumerate(["Parameter", "Code", "Value", "Unit", "Reference"], 1):
        cell = ws_cap.cell(5, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")

    cap_params = [
        ("Binding Reliability Capital Budget Cap", "BUDGET_CAP_NZDM", 32.0, "NZD M", "WCGL-AMP-2028-04 Sec 3"),
        ("Annualized Capital Charge per Base Tranche (15.0% CRF)", "ANNUAL_CAPEX_CHARGE_NZDM", 1.20, "NZD M/yr", "WCGL-AMP-2028-04 Sec 2"),
        ("Base Tranche Hurdle (1 Tranche = NZD 8.0M)", "BCR_FLOOR", 1.25, "BCR", "WCGL-AMP-2028-04 Sec 3"),
        ("Full Expansion Hurdle (2 Tranches = NZD 16.0M)", "BCR_EXPANSION", 2.25, "BCR", "WCGL-AMP-2028-04 Sec 3"),
        ("Value of Lost Load (VoLL)", "VOLL_UNPLANNED", 0.024, "NZD M/MWh", "Commerce Commission DPP4"),
        ("Industrial Bay Mean Outage per Thermal Trip", "S2_MWH_TRIP_IND", 0.172, "MWh/trip", "WCGL-AMP-2028-04 Sec 2"),
        ("Suburban Bay Mean Outage per Thermal Trip", "S2_MWH_TRIP_SUB", 0.164, "MWh/trip", "WCGL-AMP-2028-04 Sec 2"),
        ("Canterbury Plains Expected Restoration Tariff", "RESTORE_TARIFF_PLAINS", 0.0298, "NZD M/yr per min", "Commerce Commission DPP4"),
        ("Foothills and Coastal Expected Restoration Tariff", "RESTORE_TARIFF_FOOTHILLS", 0.0284, "NZD M/yr per min", "Commerce Commission DPP4"),
        ("Integer Tranche Capex Size", "TRANCHE_CAPEX_NZDM", 8.0, "NZD M", "WCGL-AMP-2028-04 Sec 3"),
    ]
    for r_i, p in enumerate(cap_params, 6):
        ws_cap.cell(r_i, 1, p[0]).font = f_body
        ws_cap.cell(r_i, 2, p[1]).font = f_bold
        c_val = ws_cap.cell(r_i, 3, p[2])
        c_val.font = f_bold
        c_val.number_format = "0.0000" if p[2] < 0.05 else ("0.000" if p[2] < 1.0 else "#,##0.00")
        c_val.alignment = Alignment(horizontal="right", indent=1)
        ws_cap.cell(r_i, 4, p[3]).font = f_body
        ws_cap.cell(r_i, 5, p[4]).font = f_note
        for c in range(1, 6):
            ws_cap.cell(r_i, c).border = bdr_row
            if c != 3:
                ws_cap.cell(r_i, c).alignment = Alignment(horizontal="left", indent=1)

    ws_cap["A17"] = "Workstream BCR Evaluation and Tranche Allocation"
    ws_cap["A17"].font = f_sec
    alloc_hdrs = [
        "Workstream", "Annual Benefit (NZD M/yr)", "Annual Charge (NZD M/yr)",
        "Base BCR", "Headroom vs 1.25", "Margin Below 2.25",
        "Eligible Tier", "Tranches Funded", "Committed Capex (NZD M)",
    ]
    for c, h in enumerate(alloc_hdrs, 1):
        cell = ws_cap.cell(18, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws_cap.row_dimensions[18].height = 28

    ws_links = [
        ("W1_Feeder (11 kV Feeder Hardening)", "='Feeder Hardening'!J7"),
        ("W2_Substation (33/11 kV Bay Reconditioning)", "='Bay Reconditioning'!J7"),
        ("W3_Automation (66 kV Fault Isolation)", "='Restoration Automation'!J7"),
    ]
    for idx, (label, ben_f) in enumerate(ws_links, 19):
        ws_cap.cell(idx, 1, label).font = f_bold
        ws_cap.cell(idx, 2, ben_f).number_format = "#,##0.000"
        ws_cap.cell(idx, 3, "=$C$7").number_format = "#,##0.00"
        ws_cap.cell(idx, 4, f"=B{idx}/C{idx}").number_format = "0.000"
        ws_cap.cell(idx, 5, f"=D{idx}-$C$8").number_format = "+0.000;-0.000;0.000"
        ws_cap.cell(idx, 6, f"=$C$9-D{idx}").number_format = "+0.000;-0.000;0.000"
        ws_cap.cell(idx, 7, f'=IF(D{idx}>=$C$9,"FULL EXPANSION",IF(D{idx}>=$C$8,"BASE TRANCHE","DEFER"))')
        ws_cap.cell(idx, 8, f"=IF(D{idx}>=$C$9,2,IF(D{idx}>=$C$8,1,0))").number_format = "#,##0"
        ws_cap.cell(idx, 9, f"=H{idx}*$C$15").number_format = "#,##0.0"
        for c in range(1, 10):
            cell = ws_cap.cell(idx, c)
            cell.border = bdr_row
            if c == 1:
                cell.alignment = Alignment(horizontal="left", indent=1)
            elif c == 7:
                cell.font = f_bold
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.font = f_bold if c in (4, 9) else f_body
                cell.alignment = Alignment(horizontal="right", indent=1)

    # Portfolio Totals & Reserve (Rows 22-24)
    ws_cap.cell(22, 1, "Total Workstream Commitments").font = f_bold
    ws_cap.cell(22, 2, "=SUM(B19:B21)").number_format = "#,##0.000"
    ws_cap.cell(22, 3, "=SUM(C19:C21)").number_format = "#,##0.00"
    ws_cap.cell(22, 4, "=B22/C22").number_format = "0.000"
    ws_cap.cell(22, 7, "3 BASE TRANCHES").alignment = Alignment(horizontal="center")
    ws_cap.cell(22, 8, "=SUM(H19:H21)").number_format = "#,##0"
    ws_cap.cell(22, 9, "=SUM(I19:I21)").number_format = "#,##0.0"

    ws_cap.cell(23, 1, "Unallocated Contingency Reserve").font = f_bold
    ws_cap.cell(23, 7, "RETAINED RESERVE").alignment = Alignment(horizontal="center")
    ws_cap.cell(23, 8, "=($C$6/$C$15)-H22").number_format = "#,##0"
    ws_cap.cell(23, 9, "=$C$6-I22").number_format = "#,##0.0"

    ws_cap.cell(24, 1, "Total FY2028/29 Reliability Budget Cap Check").font = f_bold
    ws_cap.cell(24, 8, "=H22+H23").number_format = "#,##0"
    ws_cap.cell(24, 9, "=I22+I23").number_format = "#,##0.0"

    for r_i in (22, 23, 24):
        for c in range(1, 10):
            cell = ws_cap.cell(r_i, c)
            cell.fill = c_total if r_i != 23 else c_banner
            cell.border = bdr_tot if r_i in (22, 24) else bdr_row
            cell.font = f_bold
            if c == 1:
                cell.alignment = Alignment(horizontal="left", indent=1)
            elif c != 7:
                cell.alignment = Alignment(horizontal="right", indent=1)

    # =========================================================================
    # TAB 1: Executive Summary (Active Sheet 0)
    # =========================================================================
    ws_exec["A1"] = "Waitaki-Canterbury Grid Lines Ltd - FY2028/29 Reliability Capital Allocation"
    ws_exec["A1"].font = f_title
    ws_exec["A2"] = "AMP Governance Standard WCGL-AMP-2028-04 | As-Of: 30 June 2026 | Planning Year: 1 April 2028 to 31 March 2029 | Currency: NZD"
    ws_exec["A2"].font = f_sub

    ws_exec.merge_cells("A4:G4")
    ws_exec["A4"] = (
        "RECOMMENDED ALLOCATION: Commit NZD 24.0M across three NZD 8.0M Base Tranches "
        "(W1_Feeder NZD 8.0M, W2_Substation NZD 8.0M, W3_Automation NZD 8.0M) and retain "
        "NZD 8.0M in Contingency Reserve, rejecting deferrals and rejecting Full Expansion."
    )
    ws_exec["A4"].font = f_banner
    ws_exec["A4"].fill = c_banner
    ws_exec["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws_exec["A4"].border = bdr_box
    ws_exec.row_dimensions[4].height = 34

    ws_exec["A6"] = "1. Recommended FY2028/29 Capital Allocation Schedule (NZD 32.0M Binding Cap)"
    ws_exec["A6"].font = f_sec
    for c, h in enumerate(["Budget Line", "Annual Benefit (NZD M/yr)", "Base BCR", "Funding Tier", "Tranches", "Allocated Capex (NZD M)", "Budget Share"], 1):
        cell = ws_exec.cell(7, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws_exec.row_dimensions[7].height = 24

    exec_alloc = [
        ("W1_Feeder (11 kV Feeder Hardening)", "='Capital Schedule'!B19", "='Capital Schedule'!D19", "='Capital Schedule'!G19", "='Capital Schedule'!H19", "='Capital Schedule'!I19"),
        ("W2_Substation (33/11 kV Bay Reconditioning)", "='Capital Schedule'!B20", "='Capital Schedule'!D20", "='Capital Schedule'!G20", "='Capital Schedule'!H20", "='Capital Schedule'!I20"),
        ("W3_Automation (66 kV Fault Isolation)", "='Capital Schedule'!B21", "='Capital Schedule'!D21", "='Capital Schedule'!G21", "='Capital Schedule'!H21", "='Capital Schedule'!I21"),
        ("Total Committed Workstreams", "='Capital Schedule'!B22", "='Capital Schedule'!D22", "='Capital Schedule'!G22", "='Capital Schedule'!H22", "='Capital Schedule'!I22"),
        ("Contingency Reserve (Unallocated)", None, None, "='Capital Schedule'!G23", "='Capital Schedule'!H23", "='Capital Schedule'!I23"),
        ("Total FY2028/29 Reliability Budget", None, None, "BINDING CAP", "='Capital Schedule'!H24", "='Capital Schedule'!I24"),
    ]
    for offset, row in enumerate(exec_alloc):
        r_i = 8 + offset
        ws_exec.cell(r_i, 1, row[0])
        if row[1]:
            ws_exec.cell(r_i, 2, row[1]).number_format = "#,##0.000"
        if row[2]:
            ws_exec.cell(r_i, 3, row[2]).number_format = "0.000"
        ws_exec.cell(r_i, 4, row[3])
        ws_exec.cell(r_i, 5, row[4]).number_format = "#,##0"
        ws_exec.cell(r_i, 6, row[5]).number_format = "#,##0.0"
        ws_exec.cell(r_i, 7, f"=F{r_i}/$F$13").number_format = "0.0%"
        is_sum = r_i in (11, 12, 13)
        for c in range(1, 8):
            cell = ws_exec.cell(r_i, c)
            cell.font = f_bold if (is_sum or c in (1, 6)) else f_body
            cell.border = bdr_tot if r_i in (11, 13) else bdr_row
            if r_i == 12:
                cell.fill = c_banner
            elif r_i in (11, 13):
                cell.fill = c_total
            elif r_i % 2 == 1:
                cell.fill = c_zebra
            if c == 1:
                cell.alignment = Alignment(horizontal="left", indent=1)
            elif c == 4:
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(horizontal="right", indent=1)

    ws_exec["A15"] = "2. Underlying Sub-Class FY2028/29 Reliability Estimates"
    ws_exec["A15"].font = f_sec
    for c, h in enumerate(["Workstream", "Sub-Class / Zone", "Point Estimate", "Unit", "Std Error", "Valid Band Low", "Valid Band High"], 1):
        cell = ws_exec.cell(16, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")
    ws_exec.row_dimensions[16].height = 24

    sub_links = [
        ("W1_Feeder", "Plains Rural (120 feeders)", "='Feeder Hardening'!F5", "MWh/yr avoided", "='Feeder Hardening'!G5", "='Feeder Hardening'!H5", "='Feeder Hardening'!I5"),
        ("W1_Feeder", "Coastal Mixed (120 feeders)", "='Feeder Hardening'!F6", "MWh/yr avoided", "='Feeder Hardening'!G6", "='Feeder Hardening'!H6", "='Feeder Hardening'!I6"),
        ("W2_Substation", "Industrial Baseload (3,000 bays)", "='Bay Reconditioning'!F5", "MWh/yr avoided", "='Bay Reconditioning'!G5", "='Bay Reconditioning'!H5", "='Bay Reconditioning'!I5"),
        ("W2_Substation", "Suburban Mixed (3,000 bays)", "='Bay Reconditioning'!F6", "MWh/yr avoided", "='Bay Reconditioning'!G6", "='Bay Reconditioning'!H6", "='Bay Reconditioning'!I6"),
        ("W3_Automation", "Canterbury Plains (80 circuits)", "='Restoration Automation'!E5", "expected min saved", "='Restoration Automation'!F5", "='Restoration Automation'!G5", "='Restoration Automation'!H5"),
        ("W3_Automation", "Foothills and Coastal (80 circuits)", "='Restoration Automation'!E6", "expected min saved", "='Restoration Automation'!F6", "='Restoration Automation'!G6", "='Restoration Automation'!H6"),
    ]
    for offset, row in enumerate(sub_links):
        r_i = 17 + offset
        for c, val in enumerate(row, 1):
            cell = ws_exec.cell(r_i, c, val)
            cell.font = f_bold if c in (1, 3) else f_body
            cell.border = bdr_row
            if r_i % 2 == 0:
                cell.fill = c_zebra
            if c in (3, 5, 6, 7):
                cell.number_format = "#,##0.00"
                cell.alignment = Alignment(horizontal="right", indent=1)
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)

    ws_exec["A24"] = "Note: Unrounded live formulas link the workstream tabs into Capital Schedule and Executive Summary; figures display to 2 decimal places (MWh/min) and 3 decimal places (NZD M / BCR)."
    ws_exec["A24"].font = f_note

    # =========================================================================
    # TAB 6: Conformation Notes
    # =========================================================================
    ws_conf["A1"] = "Archive Conformation Controls, Cutover Reconciliation, and Exclusions"
    ws_conf["A1"].font = f_title
    ws_conf["A2"] = "Reconciled per Change Notice CHG-2024-0401-GCNZ (1 April 2024 SCADA Migration) and Standard WCGL-AMP-2028-04"
    ws_conf["A2"].font = f_sub

    for c, h in enumerate(["Source Archive", "Raw Records", "Conformed Records", "Conformation Action and Scope Status"], 1):
        cell = ws_conf.cell(4, c, h)
        cell.fill = c_teal
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center")

    conf_rows = [
        ("wcgl_network_assets.sqlite", 6240, 6240, "100% matched crosswalk: 240 11 kV feeders (CG2-F* -> canonical) and 6,000 33/11 kV transformer bays (CG2-B* -> canonical)"),
        ("feeder_monthly_transfer_outages_2021_2026.csv", cf["step1_rows"]["raw"], cf["step1_rows"]["raw"], f"{cf['step1_rows']['legacy']:,} CanterGrid v2 rows divided by 1,000 (kWh->MWh, kW->MW); {cf['step1_rows']['modern']:,} GridCore-NZ rows retained"),
        ("feeder_control_switching_log_2021_2026.csv", cf["step1_switching_log"]["raw"], cf["step1_switching_log"]["raw"], f"{cf['step1_switching_log']['legacy_kw']:,} pre-FY2024/25 kW/CG2-F* rows conformed; {sd['step1']['sw_unplanned_total']:,} unplanned curtailments ({sd['step1']['sw_mean_drop_plains_mw']:.2f}/{sd['step1']['sw_mean_drop_coastal_mw']:.2f} MW, 100% < 0)"),
        ("substation_bay_thermal_trips_2019_2026.csv", cf["step2_trips"]["raw"], cf["step2_trips"]["raw"], f"{cf['step2_trips']['legacy']:,} pre-FY2024/25 CG2-B* codes mapped to canonical bay_id; 6,000 bays x 7 FYs balanced binary panel"),
        ("bay_load_settlement_revisions.jsonl", cf["step2_jsonl"]["raw"], cf["step2_jsonl"]["settled"], f"Retained strictly max revision_no per (bay_id, fy_year); {cf['step2_jsonl']['superseded']:,} superseded provisional rev_1 rows excluded; pre-cutover kW divided by 1,000"),
        ("niwa_canterbury_otago_weather_2019_2026.tsv", cf["weather_rows"], cf["weather_rows"], "100% 1-to-1 join on canonical (asset_id, period_key) supplying monthly feeder wind severity and annual bay weather anomalies"),
        ("subtransmission_circuit_register.xml", cf["circuits"], cf["circuits"], "80 Canterbury Plains + 80 Foothills and Coastal circuits joined 1-to-1 onto restoration tickets for overhead_exposure_idx"),
        ("regional_restoration_tickets_2022_2026.csv", cf["step3_tickets"]["raw"], cf["step3_tickets"]["unplanned"], f"Excluded {cf['step3_tickets']['planned_excluded']:,} PLANNED_MAINTENANCE rows per DPP4; {cf['step3_tickets']['legacy_seconds']:,} pre-FY2024/25 seconds divided by 60"),
        ("transpower_gxp_spot_prices_2024_2026.json", 2190, 0, "Excluded per WCGL-AMP-2028-04 Sec 1 (bulk wholesale GXP spot prices outside 66/33/11 kV distribution reliability)"),
        ("nz_south_island_hydro_storage_2020_2026.xlsx", 313, 0, "Excluded per WCGL-AMP-2028-04 Sec 1 (upstream hydro-catchment storage outside distribution reliability)"),
    ]
    for r_i, row in enumerate(conf_rows, 5):
        for c_i, val in enumerate(row, 1):
            cell = ws_conf.cell(r_i, c_i, val)
            cell.font = f_bold if c_i == 1 else f_body
            cell.border = bdr_row
            if r_i % 2 == 0:
                cell.fill = c_zebra
            if c_i in (2, 3):
                cell.number_format = "#,##0"
                cell.alignment = Alignment(horizontal="right", indent=1)
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)

    for sheet in wb.worksheets:
        _autosize(sheet, min_w=12, max_w=64)
        _style_sheet_print(sheet)
    ws_exec.column_dimensions["A"].width = 42
    ws_exec.column_dimensions["B"].width = 34
    ws_cap.column_dimensions["A"].width = 46
    ws_s1.column_dimensions["A"].width = 44
    ws_s1.column_dimensions["F"].width = 80
    ws_s2.column_dimensions["A"].width = 44
    ws_s2.column_dimensions["F"].width = 68
    ws_s3.column_dimensions["A"].width = 44
    ws_s3.column_dimensions["F"].width = 72
    ws_conf.column_dimensions["A"].width = 50
    ws_conf.column_dimensions["D"].width = 104

    ws_exec.freeze_panes = "A8"
    ws_cap.freeze_panes = "A6"
    ws_s1.freeze_panes = "A5"
    ws_s2.freeze_panes = "A5"
    ws_s3.freeze_panes = "A5"
    ws_conf.freeze_panes = "A5"
    wb.active = 0

    xlsx_path = golden_dir / "wcgl_fy2029_capital_allocation_model.xlsx"
    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Bradley O'Brien",
        last_by="Bradley O'Brien",
        created="2026-07-02T01:14:22Z",
        modified="2026-07-05T04:32:19Z",
        title="WCGL FY2028/29 Reliability Capital Allocation Model",
        excel=True,
        company="Waitaki-Canterbury Grid Lines Ltd",
    )


def _add_slide_chrome(slide, title_text, subtitle_text, slide_no):
    TEAL = RGBColor(15, 61, 76)
    SLATE = RGBColor(71, 85, 105)
    LINE = RGBColor(203, 213, 225)
    BG = RGBColor(248, 250, 252)

    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()

    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = TEAL
    top_bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(12.23), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(18.5)
    p.font.bold = True
    p.font.color.rgb = TEAL

    sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.70), Inches(12.23), Inches(0.30))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_top = Inches(0.02)
    stf.margin_bottom = Inches(0.02)
    sp = stf.paragraphs[0]
    sp.text = subtitle_text
    sp.font.name = "Calibri"
    sp.font.size = Pt(11)
    sp.font.color.rgb = SLATE

    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.06), Inches(12.23), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = LINE
    div.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(10.8), Inches(0.28))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Waitaki-Canterbury Grid Lines Ltd | WCGL-AMP-2028-04 | Closed Archives FY2019/20 to FY2025/26 | As-Of 30 June 2026"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9)
    fp.font.color.rgb = SLATE

    pg = slide.shapes.add_textbox(Inches(11.9), Inches(7.05), Inches(0.9), Inches(0.28))
    pgp = pg.text_frame.paragraphs[0]
    pgp.text = f"Slide {slide_no} / 6"
    pgp.alignment = PP_ALIGN.RIGHT
    pgp.font.name = "Calibri"
    pgp.font.size = Pt(9)
    pgp.font.bold = True
    pgp.font.color.rgb = TEAL


def _style_chart(chart, y_title):
    chart.font.name = "Calibri"
    chart.font.size = Pt(10)
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.name = "Calibri"
    chart.legend.font.size = Pt(10.5)
    chart.category_axis.tick_labels.font.name = "Calibri"
    chart.category_axis.tick_labels.font.size = Pt(10)
    chart.value_axis.tick_labels.font.name = "Calibri"
    chart.value_axis.tick_labels.font.size = Pt(10)
    chart.value_axis.has_title = True
    chart.value_axis.axis_title.text_frame.text = y_title
    tp = chart.value_axis.axis_title.text_frame.paragraphs[0]
    tp.font.name = "Calibri"
    tp.font.size = Pt(10.5)
    tp.font.bold = True


def _style_table(tbl, col_widths, header_rgb=RGBColor(15, 61, 76)):
    for idx, w in enumerate(col_widths):
        tbl.columns[idx].width = Inches(w)
    for r_i, row in enumerate(tbl.rows):
        for c_i, cell in enumerate(row.cells):
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            if r_i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_rgb
                p.font.size = Pt(10.5)
                p.font.bold = True
                p.font.color.rgb = RGBColor(255, 255, 255)
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(255, 255, 255) if r_i % 2 == 1 else RGBColor(241, 245, 249)
                p.font.size = Pt(10)
                p.font.color.rgb = RGBColor(15, 23, 42)


def _write_pptx_deck(golden_dir, figs):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    TEAL = RGBColor(15, 61, 76)
    GREEN = RGBColor(16, 122, 92)
    AMBER = RGBColor(180, 83, 9)
    SLATE = RGBColor(71, 85, 105)
    DARK = RGBColor(15, 23, 42)
    CARD_BG = RGBColor(255, 255, 255)
    MINT = RGBColor(230, 244, 241)

    ws = figs["workstreams"]
    gr = figs["graded"]
    sd = figs["step_details"]
    al = figs["allocation"]

    # =========================================================================
    # SLIDE 1: Opening Executive Allocation Recommendation
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s1,
        "Commit NZD 24.0M across three Base Tranches and retain NZD 8.0M in Reserve",
        "FY2028/29 Reliability Capital Budget Allocation under WCGL-AMP-2028-04 (NZD 32.0M Binding Cap)",
        1,
    )

    box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.26), Inches(12.23), Inches(0.92))
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = MINT
    box.line.color.rgb = GREEN
    box.line.width = Pt(1.5)
    btf = box.text_frame
    btf.word_wrap = True
    btf.margin_left = Inches(0.18)
    btf.margin_top = Inches(0.12)
    bp = btf.paragraphs[0]
    bp.text = (
        f"Board Recommendation: Allocate NZD 8.0M Base Tranches to Feeder Hardening (BCR {ws['W1_Feeder']['bcr']:.3f}), "
        f"Substation Bay Reconditioning (BCR {ws['W2_Substation']['bcr']:.3f}), and Fault-Isolation Automation "
        f"(BCR {ws['W3_Automation']['bcr']:.3f}), committing NZD 24.0M total and retaining NZD 8.0M in Contingency Reserve. "
        "Reject workstream deferrals and reject NZD 16.0M Full Expansion."
    )
    bp.font.name = "Calibri"
    bp.font.size = Pt(12.2)
    bp.font.bold = True
    bp.font.color.rgb = TEAL

    kpis = [
        ("W1_Feeder", "NZD 8.0M", f"BCR {ws['W1_Feeder']['bcr']:.3f} | BASE TRANCHE", f"{gr['W1_Plains_Avoided_MWh']:.2f} Plains / {gr['W1_Coastal_Avoided_MWh']:.2f} Coastal MWh/yr"),
        ("W2_Substation", "NZD 8.0M", f"BCR {ws['W2_Substation']['bcr']:.3f} | BASE TRANCHE", f"{gr['W2_Industrial_Avoided_MWh']:.2f} Ind / {gr['W2_Suburban_Avoided_MWh']:.2f} Sub MWh/yr"),
        ("W3_Automation", "NZD 8.0M", f"BCR {ws['W3_Automation']['bcr']:.3f} | BASE TRANCHE", f"{gr['W3_Plains_Saved_Min']:.2f} Plains / {gr['W3_Foothills_Saved_Min']:.2f} Foothills min"),
        ("Contingency Reserve", "NZD 8.0M", "25.0% Unallocated Cap", "Zero workstreams clear 2.25 Expansion hurdle"),
    ]
    for i, (head, big, sub1, sub2) in enumerate(kpis):
        x = 0.55 + i * 3.12
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.38), Inches(2.88), Inches(1.52))
        card.adjustments[0] = 0.05
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = RGBColor(203, 213, 225)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.14)
        tf.margin_top = Inches(0.10)
        p0 = tf.paragraphs[0]
        p0.text = head
        p0.font.name = "Calibri"
        p0.font.size = Pt(11)
        p0.font.bold = True
        p0.font.color.rgb = SLATE
        p1 = tf.add_paragraph()
        p1.text = big
        p1.font.name = "Calibri"
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = TEAL if i < 3 else GREEN
        p2 = tf.add_paragraph()
        p2.text = sub1
        p2.font.name = "Calibri"
        p2.font.size = Pt(10)
        p2.font.bold = True
        p2.font.color.rgb = DARK
        p3 = tf.add_paragraph()
        p3.text = sub2
        p3.font.name = "Calibri"
        p3.font.size = Pt(9.5)
        p3.font.color.rgb = SLATE

    tbl_shape = s1.shapes.add_table(6, 6, Inches(0.55), Inches(4.15), Inches(12.23), Inches(2.60))
    tbl = tbl_shape.table
    headers = ["Workstream / Budget Line", "Annual Benefit (NZD M)", "Base BCR", "Hurdle Band", "Recommended Tier", "FY2028/29 Capex"]
    rows_t1 = [
        ["W1_Feeder: 11 kV Load-Transfer Hardening", f"{ws['W1_Feeder']['annual_benefit_nzdm']:.3f}", f"{ws['W1_Feeder']['bcr']:.3f}", "1.25 to < 2.25", "BASE TRANCHE (1)", "NZD 8.0M"],
        ["W2_Substation: 33/11 kV Bay Reconditioning", f"{ws['W2_Substation']['annual_benefit_nzdm']:.3f}", f"{ws['W2_Substation']['bcr']:.3f}", "1.25 to < 2.25", "BASE TRANCHE (1)", "NZD 8.0M"],
        ["W3_Automation: 66 kV Fault Isolation", f"{ws['W3_Automation']['annual_benefit_nzdm']:.3f}", f"{ws['W3_Automation']['bcr']:.3f}", "1.25 to < 2.25", "BASE TRANCHE (1)", "NZD 8.0M"],
        ["Contingency Reserve (Unallocated)", "0.000", "n/a", "Remaining cap", "RETAINED RESERVE", "NZD 8.0M"],
        ["Total FY2028/29 Reliability Capital Cap", f"{al['Portfolio_Benefit_NZDM']:.3f}", f"{al['Portfolio_BCR']:.3f} (portfolio)", "Binding cap", "3 Tranches + Reserve", "NZD 32.0M"],
    ]
    for c_i, h in enumerate(headers):
        tbl.cell(0, c_i).text = h
    for r_i, r in enumerate(rows_t1, 1):
        for c_i, val in enumerate(r):
            tbl.cell(r_i, c_i).text = val
    _style_table(tbl, [4.03, 1.75, 1.45, 1.50, 2.00, 1.50])
    for c_i in range(6):
        tbl.cell(5, c_i).text_frame.paragraphs[0].font.bold = True

    # =========================================================================
    # SLIDE 2: Portfolio BCR Comparison (Filed vs Standard Textbook Route)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s2,
        "Standard textbook estimators invert all three workstream tranche decisions",
        f"Filed Structural BCRs Sit Cleanly in [{ws['W2_Substation']['bcr']:.3f}, {ws['W1_Feeder']['bcr']:.3f}] vs Textbook Shortcuts Crossing 1.25 or 2.25",
        2,
    )
    cd2 = CategoryChartData()
    cd2.categories = ["W1 Feeder Hardening", "W2 Bay Reconditioning", "W3 Fault Automation"]
    cd2.add_series("Filed Structural Estimate", (ws["W1_Feeder"]["bcr"], ws["W2_Substation"]["bcr"], ws["W3_Automation"]["bcr"]))
    cd2.add_series("Standard Textbook Route (TWFE / Naive RE / OLS+L2)", (sd["step1"]["twfe_bcr"], sd["step2"]["nre_bcr"], sd["step3"]["ols_L2_bcr"]))
    chart2 = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.30), Inches(7.70), Inches(5.35), cd2).chart
    _style_chart(chart2, "Workstream Base BCR (1.25 Base / 2.25 Expansion)")
    chart2.series[0].format.fill.solid()
    chart2.series[0].format.fill.fore_color.rgb = TEAL
    chart2.series[1].format.fill.solid()
    chart2.series[1].format.fill.fore_color.rgb = AMBER
    chart2.value_axis.maximum_scale = 3.2
    chart2.value_axis.minimum_scale = 0.0

    note2 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.55), Inches(1.30), Inches(4.23), Inches(5.35))
    note2.adjustments[0] = 0.03
    note2.fill.solid()
    note2.fill.fore_color.rgb = CARD_BG
    note2.line.color.rgb = RGBColor(203, 213, 225)
    ntf2 = note2.text_frame
    ntf2.word_wrap = True
    ntf2.margin_left = Inches(0.18)
    ntf2.margin_right = Inches(0.16)
    ntf2.margin_top = Inches(0.16)
    bullets2 = [
        ("Decision Reversal Diagnosis", True, TEAL, 13),
        (f"1. W1_Feeder ({ws['W1_Feeder']['bcr']:.3f} vs {sd['step1']['twfe_bcr']:.3f} TWFE): Contemporaneous reverse load-shedding during unplanned outages attenuates TWFE downward by 76%, falsely deferring a core Base Tranche.", False, DARK, 10.5),
        (f"2. W2_Substation ({ws['W2_Substation']['bcr']:.3f} vs {sd['step2']['nre_bcr']:.3f} Naive RE): Standard dynamic RE logit omitting FY2019/20 initial conditions inflates state dependence past 2.25, falsely funding NZD 16.0M Expansion.", False, DARK, 10.5),
        (f"3. W3_Automation ({ws['W3_Automation']['bcr']:.3f} vs {sd['step3']['ols_L2_bcr']:.3f} OLS+L2): Controlling for post-isolation backlog L2 opens a collider path and drops W3 below 1.25, while omitting L2 inflates W3 to {sd['step3']['ols_noL2_bcr']:.3f} Expansion.", False, DARK, 10.5),
        ("4. Portfolio Impact: Textbook modeling funds NZD 16.0M solely into bay reconditioning and defers feeders and automation; structural identification commits NZD 8.0M to each and preserves NZD 8.0M reserve.", True, GREEN, 10.5),
    ]
    for idx_b, (txt, bld, col, sz) in enumerate(bullets2):
        p = ntf2.paragraphs[0] if idx_b == 0 else ntf2.add_paragraph()
        p.text = txt
        p.space_after = Pt(10)
        p.font.name = "Calibri"
        p.font.size = Pt(sz)
        p.font.bold = bld
        p.font.color.rgb = col

    # =========================================================================
    # SLIDE 3: Workstream 1 - Feeder Hardening
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s3,
        f"W1 Feeder Hardening avoids {gr['W1_Plains_Avoided_MWh'] + gr['W1_Coastal_Avoided_MWh']:.2f} MWh/yr (BCR {ws['W1_Feeder']['bcr']:.3f}), clearing the Base hurdle",
        "11 kV Feeder Archive (240 feeders x 60 mo) | Student-t Simultaneous PML, FastICA, and 4th-Order Cumulant GMM Converge Tightly",
        3,
    )
    cd3 = CategoryChartData()
    cd3.categories = ["Student-t PML\n(Filed)", "FastICA\n(logcosh)", "Cumulant GMM\n(2-Step)", "TWFE OLS\n(Refuted)", "Het-Exog MLE\n(Refuted)"]
    cd3.add_series("Plains Rural (MWh/yr)", (gr["W1_Plains_Avoided_MWh"], sd["step1"]["variants"][9]["plains_mwh"], sd["step1"]["variants"][6]["plains_mwh"], sd["step1"]["twfe_plains_mwh"], sd["step1"]["het_plains_mwh"]))
    cd3.add_series("Coastal Mixed (MWh/yr)", (gr["W1_Coastal_Avoided_MWh"], sd["step1"]["variants"][9]["coastal_mwh"], sd["step1"]["variants"][6]["coastal_mwh"], sd["step1"]["twfe_coastal_mwh"], sd["step1"]["het_coastal_mwh"]))
    chart3 = s3.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.30), Inches(7.70), Inches(5.35), cd3).chart
    _style_chart(chart3, "Projected FY2028/29 Avoided Outage Energy (MWh/yr)")
    chart3.series[0].format.fill.solid()
    chart3.series[0].format.fill.fore_color.rgb = TEAL
    chart3.series[1].format.fill.solid()
    chart3.series[1].format.fill.fore_color.rgb = GREEN

    t3_shape = s3.shapes.add_table(6, 3, Inches(8.55), Inches(1.30), Inches(4.23), Inches(3.25))
    t3 = t3_shape.table
    t3_rows = [
        ["Metric", "Plains Rural", "Coastal Mixed"],
        ["Filed Avoided Energy", f"{gr['W1_Plains_Avoided_MWh']:.2f} MWh/yr", f"{gr['W1_Coastal_Avoided_MWh']:.2f} MWh/yr"],
        ["Valid 16-Estimator Band", f"{figs['bands']['W1_Plains_Avoided_MWh'][0]:.2f}-{figs['bands']['W1_Plains_Avoided_MWh'][1]:.2f}", f"{figs['bands']['W1_Coastal_Avoided_MWh'][0]:.2f}-{figs['bands']['W1_Coastal_Avoided_MWh'][1]:.2f}"],
        ["LR vs Homoskedastic Exog", f"+{sd['step1']['lr_vs_hom_plains']:.1f}", f"+{sd['step1']['lr_vs_hom_coastal']:.1f}"],
        ["LR vs Heteroskedastic Exog", f"+{sd['step1']['lr_vs_het_plains']:.1f}", f"+{sd['step1']['lr_vs_het_coastal']:.1f}"],
        ["Cumulant Norm (Gold vs TWFE)", f"{sd['step1']['k_gold_plains']:.3f} vs {sd['step1']['k_twfe_plains']:.3f}", f"{sd['step1']['k_gold_coastal']:.3f} vs {sd['step1']['k_twfe_coastal']:.3f}"],
    ]
    for r_i, r in enumerate(t3_rows):
        for c_i, val in enumerate(r):
            t3.cell(r_i, c_i).text = val
    _style_table(t3, [2.03, 1.10, 1.10])

    n3 = s3.shapes.add_textbox(Inches(8.55), Inches(4.78), Inches(4.23), Inches(1.90))
    ntf3 = n3.text_frame
    ntf3.word_wrap = True
    p3 = ntf3.paragraphs[0]
    p3.text = (
        f"Key Finding: Control-room switching logs document {sd['step1']['sw_unplanned_total']:,} unplanned load "
        f"curtailments ({sd['step1']['sw_mean_drop_plains_mw']:.2f}/{sd['step1']['sw_mean_drop_coastal_mw']:.2f} MW, 100% < 0), "
        "ruling out zero-feedback TWFE and cubic OLS directly alongside 4th-order cross-cumulants and simultaneous LR. "
        f"All 16 consistent estimators hold W1 BCR in [{ws['W1_Feeder']['bcr_family_min']:.3f}, {ws['W1_Feeder']['bcr_family_max']:.3f}] (BASE TRANCHE, NZD 8.0M)."
    )
    p3.font.name = "Calibri"
    p3.font.size = Pt(10.5)
    p3.font.color.rgb = DARK

    # =========================================================================
    # SLIDE 4: Workstream 2 - Bay Reconditioning
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s4,
        f"W2 Bay Reconditioning avoids {gr['W2_Industrial_Avoided_MWh'] + gr['W2_Suburban_Avoided_MWh']:.2f} MWh/yr (BCR {ws['W2_Substation']['bcr']:.3f})",
        "33/11 kV Transformer-Bay Archive (6,000 bays x 7 FYs) | Heckman Joint, Wooldridge CMLE, and Heckman-Singer Agree Tightly",
        4,
    )
    cd4 = CategoryChartData()
    cd4.categories = ["Heckman Joint\n(Filed)", "Wooldridge\nCMLE", "Heckman-Singer\n(K=5)", "Naive RE GLMM\n(Refuted)", "Linear AB-2SLS\n(Refuted)", "Static BUC\n(Refuted)"]
    cd4.add_series("Industrial Baseload (MWh/yr)", (gr["W2_Industrial_Avoided_MWh"], sd["step2"]["variants"][5]["ind_mwh"], sd["step2"]["variants"][13]["ind_mwh"], sd["step2"]["nre_ind_mwh"], sd["step2"]["ab_ind_mwh"], sd["step2"]["buc_ind_mwh"]))
    cd4.add_series("Suburban Mixed (MWh/yr)", (gr["W2_Suburban_Avoided_MWh"], sd["step2"]["variants"][5]["sub_mwh"], sd["step2"]["variants"][13]["sub_mwh"], sd["step2"]["nre_sub_mwh"], sd["step2"]["ab_sub_mwh"], sd["step2"]["buc_sub_mwh"]))
    chart4 = s4.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.30), Inches(7.70), Inches(5.35), cd4).chart
    _style_chart(chart4, "Projected FY2028/29 Avoided Thermal Energy (MWh/yr)")
    chart4.series[0].format.fill.solid()
    chart4.series[0].format.fill.fore_color.rgb = TEAL
    chart4.series[1].format.fill.solid()
    chart4.series[1].format.fill.fore_color.rgb = GREEN

    t4_shape = s4.shapes.add_table(6, 3, Inches(8.55), Inches(1.30), Inches(4.23), Inches(3.25))
    t4 = t4_shape.table
    t4_rows = [
        ["Metric", "Industrial", "Suburban"],
        ["Filed Avoided Energy", f"{gr['W2_Industrial_Avoided_MWh']:.2f} MWh/yr", f"{gr['W2_Suburban_Avoided_MWh']:.2f} MWh/yr"],
        ["Valid 16-Estimator Band", f"{figs['bands']['W2_Industrial_Avoided_MWh'][0]:.2f}-{figs['bands']['W2_Industrial_Avoided_MWh'][1]:.2f}", f"{figs['bands']['W2_Suburban_Avoided_MWh'][0]:.2f}-{figs['bands']['W2_Suburban_Avoided_MWh'][1]:.2f}"],
        ["LR (Wooldridge vs Naive RE)", f"+{sd['step2']['lr_wl_vs_nre_ind']:.1f}", f"+{sd['step2']['lr_wl_vs_nre_sub']:.1f}"],
        ["Distant-Lag Obs / Filed", f"{sd['step2']['p_dl_obs_ind']:.3f} / {sd['step2']['p_dl_gold_ind']:.3f}", f"{sd['step2']['p_dl_obs_sub']:.3f} / {sd['step2']['p_dl_gold_sub']:.3f}"],
        ["Naive RE Lag / HK gamma", f"{sd['step2']['p_dl_nre_ind']:.3f} / {sd['step2']['gamma_hk_ind']:.3f}", f"{sd['step2']['p_dl_nre_sub']:.3f} / {sd['step2']['gamma_hk_sub']:.3f}"],
    ]
    for r_i, r in enumerate(t4_rows):
        for c_i, val in enumerate(r):
            t4.cell(r_i, c_i).text = val
    _style_table(t4, [2.03, 1.10, 1.10])

    n4 = s4.shapes.add_textbox(Inches(8.55), Inches(4.78), Inches(4.23), Inches(1.90))
    ntf4 = n4.text_frame
    ntf4.word_wrap = True
    p4 = ntf4.paragraphs[0]
    p4.text = (
        f"Key Finding: Naive RE Dynamic Logit GLMM converges to sigma = {sd['step2']['nre_sig_ind']:.2f}/{sd['step2']['nre_sig_sub']:.2f} "
        f"yet inflates BCR to {sd['step2']['nre_bcr']:.3f} (FULL) by ignoring FY2019/20 initial conditions, while TWFE/BUC collapse below 0.50 (DEFER). "
        f"All 16 initial-conditions estimators hold W2 BCR in [{ws['W2_Substation']['bcr_family_min']:.3f}, {ws['W2_Substation']['bcr_family_max']:.3f}] (BASE TRANCHE, NZD 8.0M)."
    )
    p4.font.name = "Calibri"
    p4.font.size = Pt(10.5)
    p4.font.color.rgb = DARK

    # =========================================================================
    # SLIDE 5: Workstream 3 - Restoration Automation
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s5,
        f"W3 Automation saves {gr['W3_Plains_Saved_Min']:.2f} / {gr['W3_Foothills_Saved_Min']:.2f} min (BCR {ws['W3_Automation']['bcr']:.3f})",
        "Regional Restoration Archive (28,000 unplanned tickets, 160 XML circuits) | Sequential ICE, G-Comp, SNMM, IPTW, DR-AIPW, and TMLE Agree",
        5,
    )
    cd5 = CategoryChartData()
    cd5.categories = ["Sequential ICE\n(Filed)", "SNMM\nG-Estimation", "Sequential\nDR-AIPW", "OLS with L2\n(Refuted)", "OLS no L2\n(Refuted)"]
    cd5.add_series("Canterbury Plains (expected min saved)", (gr["W3_Plains_Saved_Min"], sd["step3"]["variants"][8]["plains_min"], sd["step3"]["variants"][14]["plains_min"], sd["step3"]["ols_L2_plains_min"], sd["step3"]["ols_noL2_plains_min"]))
    cd5.add_series("Foothills & Coastal (expected min saved)", (gr["W3_Foothills_Saved_Min"], sd["step3"]["variants"][8]["foothills_min"], sd["step3"]["variants"][14]["foothills_min"], sd["step3"]["ols_L2_foothills_min"], sd["step3"]["ols_noL2_foothills_min"]))
    chart5 = s5.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.30), Inches(7.70), Inches(5.35), cd5).chart
    _style_chart(chart5, "Expected Restoration-Duration Savings (Minutes)")
    chart5.series[0].format.fill.solid()
    chart5.series[0].format.fill.fore_color.rgb = TEAL
    chart5.series[1].format.fill.solid()
    chart5.series[1].format.fill.fore_color.rgb = GREEN

    t5_shape = s5.shapes.add_table(6, 3, Inches(8.55), Inches(1.30), Inches(4.23), Inches(3.25))
    t5 = t5_shape.table
    t5_rows = [
        ["Metric", "Plains", "Foothills"],
        ["Filed Expected Savings", f"{gr['W3_Plains_Saved_Min']:.2f} min", f"{gr['W3_Foothills_Saved_Min']:.2f} min"],
        ["Valid 19-Estimator Band", f"{figs['bands']['W3_Plains_Saved_Min'][0]:.2f}-{figs['bands']['W3_Plains_Saved_Min'][1]:.2f}", f"{figs['bands']['W3_Foothills_Saved_Min'][0]:.2f}-{figs['bands']['W3_Foothills_Saved_Min'][1]:.2f}"],
        ["Triad t(A1 -> L2)", f"{sd['step3']['t_a1_L2_plains']:.1f}", f"{sd['step3']['t_a1_L2_foothills']:.1f}"],
        ["Triad t(L2 -> A2)", f"{sd['step3']['t_L2_a2_plains']:.1f}", f"{sd['step3']['t_L2_a2_foothills']:.1f}"],
        ["Triad t(L2 -> Y | A1,A2,Z)", f"+{sd['step3']['t_L2_Y_plains']:.1f}", f"+{sd['step3']['t_L2_Y_foothills']:.1f}"],
    ]
    for r_i, r in enumerate(t5_rows):
        for c_i, val in enumerate(r):
            t5.cell(r_i, c_i).text = val
    _style_table(t5, [2.03, 1.10, 1.10])

    n5 = s5.shapes.add_textbox(Inches(8.55), Inches(4.78), Inches(4.23), Inches(1.90))
    ntf5 = n5.text_frame
    ntf5.word_wrap = True
    p5 = ntf5.paragraphs[0]
    p5.text = (
        f"Key Finding: Controlling for chronological post-isolation backlog L2 (R^2 = {sd['step3']['r2_olsL_plains']:.3f}) opens a collider "
        f"path dropping W3 BCR to {sd['step3']['ols_L2_bcr']:.3f} (DEFER), whereas omitting L2 leaves Stage 2 confounded at {sd['step3']['ols_noL2_bcr']:.3f} (FULL). "
        f"All 19 Robins G-methods hold W3 BCR in [{ws['W3_Automation']['bcr_family_min']:.3f}, {ws['W3_Automation']['bcr_family_max']:.3f}] (BASE TRANCHE, NZD 8.0M)."
    )
    p5.font.name = "Calibri"
    p5.font.size = Pt(10.5)
    p5.font.color.rgb = DARK

    # =========================================================================
    # SLIDE 6: Sensitivity, Governance Controls, and Board Resolution
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s6,
        "Capital split holds across all valid estimators with wide hurdle cushions",
        "Sensitivity Summary, Conformation Controls, and Proposed FY2028/29 Board Resolution",
        6,
    )
    t6_shape = s6.shapes.add_table(4, 7, Inches(0.55), Inches(1.30), Inches(12.23), Inches(2.40))
    t6 = t6_shape.table
    t6_rows = [
        ["Workstream", "Filed BCR", "Valid Family Range", "Cushion > 1.25", "Cushion < 2.25", "Recommended Tranche", "Governance Note"],
        ["W1_Feeder", f"{ws['W1_Feeder']['bcr']:.3f}", f"{ws['W1_Feeder']['bcr_family_min']:.3f} to {ws['W1_Feeder']['bcr_family_max']:.3f}", f"+{ws['W1_Feeder']['headroom_floor']:.3f}", f"+{ws['W1_Feeder']['headroom_expansion']:.3f}", "NZD 8.0M (BASE)", "16 consistent non-Gaussian estimators"],
        ["W2_Substation", f"{ws['W2_Substation']['bcr']:.3f}", f"{ws['W2_Substation']['bcr_family_min']:.3f} to {ws['W2_Substation']['bcr_family_max']:.3f}", f"+{ws['W2_Substation']['headroom_floor']:.3f}", f"+{ws['W2_Substation']['headroom_expansion']:.3f}", "NZD 8.0M (BASE)", "16 consistent initial-conditions estimators"],
        ["W3_Automation", f"{ws['W3_Automation']['bcr']:.3f}", f"{ws['W3_Automation']['bcr_family_min']:.3f} to {ws['W3_Automation']['bcr_family_max']:.3f}", f"+{ws['W3_Automation']['headroom_floor']:.3f}", f"+{ws['W3_Automation']['headroom_expansion']:.3f}", "NZD 8.0M (BASE)", "19 consistent Robins G-method estimators"],
    ]
    for r_i, r in enumerate(t6_rows):
        for c_i, val in enumerate(r):
            t6.cell(r_i, c_i).text = val
    _style_table(t6, [1.55, 1.05, 1.85, 1.35, 1.35, 1.85, 3.23])

    res_box = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(4.05), Inches(12.23), Inches(2.60))
    res_box.adjustments[0] = 0.03
    res_box.fill.solid()
    res_box.fill.fore_color.rgb = CARD_BG
    res_box.line.color.rgb = TEAL
    res_box.line.width = Pt(1.25)
    rtf = res_box.text_frame
    rtf.word_wrap = True
    rtf.margin_left = Inches(0.22)
    rtf.margin_right = Inches(0.22)
    rtf.margin_top = Inches(0.16)
    res_lines = [
        ("Proposed FY2028/29 Board Capital Resolution (WCGL-AMP-2028-04)", True, TEAL, 13.5),
        ("1. Approve NZD 8.0M Base Tranche funding for W1_Feeder (11 kV Feeder Load-Transfer Hardening), W2_Substation (33/11 kV Transformer-Bay Thermal Reconditioning), and W3_Automation (66 kV Regional Fault-Isolation Rollout), totalling NZD 24.0M committed capital.", False, DARK, 11),
        ("2. Retain NZD 8.0M in unallocated FY2028/29 Contingency Reserve because zero workstreams meet the 2.25 Full Expansion threshold under any valid specification.", False, DARK, 11),
        ("3. Confirm archive conformance across the 1 April 2024 CanterGrid v2 to GridCore-NZ SCADA cutover (14,400 feeder-months, 42,000 settled bay-years across 6,000 bays, 28,000 unplanned restoration tickets across 160 XML circuits) and exclusion of planned maintenance, GXP spot prices, and hydro storage.", False, SLATE, 10.5),
    ]
    for idx_r, (txt, bld, col, sz) in enumerate(res_lines):
        p = rtf.paragraphs[0] if idx_r == 0 else rtf.add_paragraph()
        p.text = txt
        p.space_after = Pt(8)
        p.font.name = "Calibri"
        p.font.size = Pt(sz)
        p.font.bold = bld
        p.font.color.rgb = col

    pptx_path = golden_dir / "wcgl_fy2029_board_capital_briefing.pptx"
    prs.save(str(pptx_path))
    postprocess.normalize_pptx(
        str(pptx_path),
        creator="Bradley O'Brien",
        last_by="Bradley O'Brien",
        created="2026-07-04T02:05:11Z",
        modified="2026-07-06T05:14:52Z",
        title="WCGL FY2028/29 Reliability Capital Budget Board Briefing",
        company="Waitaki-Canterbury Grid Lines Ltd",
        revision=4,
        total_time=68,
    )


def build_goldens(golden_dir=None, zip_path=None):
    golden_dir = Path(golden_dir) if golden_dir else (TASK_DIR / "golden")
    zip_path = Path(zip_path) if zip_path else (TASK_DIR / "golden.zip")
    figs = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))

    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    golden_dir.mkdir(parents=True, exist_ok=True)

    _write_json_filing(golden_dir, figs)
    _write_xlsx_model(golden_dir, figs)
    _write_pptx_deck(golden_dir, figs)

    postprocess.own_mtimes(str(golden_dir), GOLDEN_MTIMES)
    if zip_path.exists():
        zip_path.unlink()
    postprocess.zip_folder(str(golden_dir), str(zip_path), prefix="", zone="Pacific/Auckland")
    return sorted(p.name for p in golden_dir.iterdir() if p.is_file()), zip_path.stat().st_size


if __name__ == "__main__":
    files, sz = build_goldens()
    print(f"goldens.py OK (Arch 19): {len(files)} deliverables -> task22/golden.zip ({sz:,} bytes): {files}")
