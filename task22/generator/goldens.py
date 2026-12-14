#!/usr/bin/env python3
"""Emit the three golden deliverables matching prompt.txt (csv+json+xlsx) strictly from figures.json.

Deliverables in task22/golden/ and task22/golden.zip:
  1. bto_2028_adequacy_certification.json
  2. bto_2028_reliability_components.csv
  3. bto_2028_adequacy_certification_model.xlsx (5 domain-native tabs, live Excel formulas,
     opens on 00 Adequacy Verdict, normalized via postprocess.normalize_ooxml).
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

NAVY = "16324F"
TEAL = "1E6091"
MINT = "E6F4EA"
AMBER = "FEF3C7"
LIGHT = "F1F5F9"
RULE = "CBD5E1"
THIN = Side(style="thin", color=RULE)
MED_NAVY = Side(style="medium", color=NAVY)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(top=THIN, bottom=MED_NAVY, left=THIN, right=THIN)

HDR_FILL = PatternFill("solid", fgColor=NAVY)
SUB_FILL = PatternFill("solid", fgColor=LIGHT)
CALL_FILL = PatternFill("solid", fgColor=MINT)
NOTE_FILL = PatternFill("solid", fgColor=AMBER)

TITLE_FONT = Font(name="Calibri", size=13, bold=True, color=NAVY)
SUB_FONT = Font(name="Calibri", size=9.5, italic=True, color="475569")
SEC_FONT = Font(name="Calibri", size=11, bold=True, color=TEAL)
HDR_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10, color="0F172A")
BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="0F172A")
CALL_FONT = Font(name="Calibri", size=11, bold=True, color="065F46")

# Distinct post-as_of timestamps (2026-06-15 cutoff -> 2026-06-17..2026-06-19)
GOLDEN_MTIMES = {
    "bto_2028_reliability_components.csv":           "2026-06-17T14:28:12+03:00",
    "bto_2028_adequacy_certification.json":          "2026-06-18T11:06:44+03:00",
    "bto_2028_adequacy_certification_model.xlsx":    "2026-06-19T16:41:28+03:00",
}


def _autosize(ws, min_w=13, max_w=88):
    merged_coords = set()
    for rng in ws.merged_cells.ranges:
        for r in range(rng.min_row, rng.max_row + 1):
            for c in range(rng.min_col, rng.max_col + 1):
                merged_coords.add((r, c))
    for col_idx in range(1, ws.max_column + 1):
        best = min_w
        for row_idx in range(3, min(ws.max_row + 1, 140)):
            if (row_idx, col_idx) in merged_coords:
                continue
            val = ws.cell(row_idx, col_idx).value
            if val is not None and not str(val).startswith("="):
                s = str(val)
                best = max(best, int(len(s) * 1.12) + 5)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(best, max_w)


def _style_hdr(ws, row_idx, headers):
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row_idx, c, h)
        cell.font = HDR_FONT
        cell.fill = HDR_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row_idx].height = 24


def write_certification_json(out_path, f):
    m = f["meta"]
    g = f["graded"]
    gse = f["graded_se"]
    ci = f["graded_ci95"]
    cmb = f["combine"]
    payload = {
        "filing_authority": "Lithuanian Ministry of Energy Adequacy Commission",
        "operator": m["organisation"],
        "directive": m["directive"],
        "as_of_date": m["as_of"],
        "planning_year": m["planning_year"],
        "certification_verdict": cmb["verdict"],
        "disposition": "Certify standard adequacy compliance and retain baseline 2028 standby reserves; decline reserve release and decline mandatory emergency expansion.",
        "statutory_deadband_mwh_yr": {
            "lower_floor": m["deadband_lo_mwh_yr"],
            "upper_ceiling": m["deadband_hi_mwh_yr"],
            "confidence_level_pct": m["confidence_level_pct"],
        },
        "compound_adequacy_exposure_2028": {
            "point_estimate_mwh_yr": cmb["E_2028"],
            "standard_error_mwh_yr": cmb["E_2028_se_mwh_yr"],
            "ci_95_lower_mwh_yr": cmb["LCB_95"],
            "ci_95_upper_mwh_yr": cmb["UCB_95"],
            "relative_se_pct": cmb["rel_se_pct"],
            "margin_above_floor_mwh_yr": cmb["margin_above_floor"],
            "margin_below_ceiling_mwh_yr": cmb["margin_below_ceiling"],
        },
        "component_factors": {
            "distribution_carryover_factor_F_carry": cmb["F_carry"],
            "distribution_carryover_factor_se": cmb["se_F_carry"],
            "substation_der_multiplier_m_DER": cmb["m_DER"],
            "substation_der_multiplier_se": cmb["se_m_DER"],
            "transmission_bay_burden_T_2028_mwh_yr": cmb["T_2028"],
            "transmission_bay_burden_se_mwh_yr": cmb["se_T_2028"],
        },
        "component_estimates": [
            {
                "component_id": "DIST_COASTAL_CARRYOVER_MWH",
                "description": "Baltic Coastal 10 kV feeders 2026-2028 annualized post-storm carryover",
                "estimate": g["S1_Coastal_Carryover_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S1_Coastal_Carryover_MWh"],
                "ci_95_lower": ci["S1_Coastal_Carryover_MWh"][0],
                "ci_95_upper": ci["S1_Coastal_Carryover_MWh"][1],
            },
            {
                "component_id": "DIST_FOREST_CARRYOVER_MWH",
                "description": "Inland Forest 10 kV feeders 2026-2028 annualized post-storm carryover",
                "estimate": g["S1_Forest_Carryover_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S1_Forest_Carryover_MWh"],
                "ci_95_lower": ci["S1_Forest_Carryover_MWh"][0],
                "ci_95_upper": ci["S1_Forest_Carryover_MWh"][1],
            },
            {
                "component_id": "SUB_RING_DER_MULT",
                "description": "Industrial-Ring 110/10 kV substations 2028 DER severity multiplier",
                "estimate": g["S2_Ring_DER_Multiplier"],
                "unit": "multiplier",
                "standard_error": gse["S2_Ring_DER_Multiplier"],
                "ci_95_lower": ci["S2_Ring_DER_Multiplier"][0],
                "ci_95_upper": ci["S2_Ring_DER_Multiplier"][1],
            },
            {
                "component_id": "SUB_HUB_DER_MULT",
                "description": "Regional-Hub 110/10 kV substations 2028 DER severity multiplier",
                "estimate": g["S2_Hub_DER_Multiplier"],
                "unit": "multiplier",
                "standard_error": gse["S2_Hub_DER_Multiplier"],
                "ci_95_lower": ci["S2_Hub_DER_Multiplier"][0],
                "ci_95_upper": ci["S2_Hub_DER_Multiplier"][1],
            },
            {
                "component_id": "TX110_LINE_BAY_BURDEN_MWH",
                "description": "110 kV Overhead Line Bays (LINE_BAY) 2028 projected contingency burden T_line",
                "estimate": g["S3_Line_Bay_Burden_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S3_Line_Bay_Burden_MWh"],
                "ci_95_lower": ci["S3_Line_Bay_Burden_MWh"][0],
                "ci_95_upper": ci["S3_Line_Bay_Burden_MWh"][1],
            },
            {
                "component_id": "TX110_XFMR_BAY_BURDEN_MWH",
                "description": "110 kV Substation Autotransformer Bays (XFMR_BAY) 2028 projected contingency burden T_xfmr",
                "estimate": g["S3_Xfmr_Bay_Burden_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S3_Xfmr_Bay_Burden_MWh"],
                "ci_95_lower": ci["S3_Xfmr_Bay_Burden_MWh"][0],
                "ci_95_upper": ci["S3_Xfmr_Bay_Burden_MWh"][1],
            },
        ],
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def write_components_csv(out_path, f):
    g = f["graded"]
    g_ex = f["graded_exact"]
    gse = f["graded_se"]
    gse_ex = f["graded_se_exact"]
    ci = f["graded_ci95"]
    cmb = f["combine"]
    c_ex = f["combine_exact"]
    rows = [
        {
            "stream": "Distribution Carryover",
            "metric_id": "DIST_COASTAL_CARRYOVER_MWH",
            "metric_label": "Baltic Coastal 2026-2028 annualized post-storm carryover",
            "estimate": f"{g['S1_Coastal_Carryover_MWh']:.1f}",
            "standard_error": f"{gse['S1_Coastal_Carryover_MWh']:.1f}",
            "relative_se_pct": f"{100.0 * gse_ex['S1_Coastal_Carryover_MWh'] / g_ex['S1_Coastal_Carryover_MWh']:.2f}",
            "ci_95_lower": f"{ci['S1_Coastal_Carryover_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S1_Coastal_Carryover_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Distribution Carryover",
            "metric_id": "DIST_FOREST_CARRYOVER_MWH",
            "metric_label": "Inland Forest 2026-2028 annualized post-storm carryover",
            "estimate": f"{g['S1_Forest_Carryover_MWh']:.1f}",
            "standard_error": f"{gse['S1_Forest_Carryover_MWh']:.1f}",
            "relative_se_pct": f"{100.0 * gse_ex['S1_Forest_Carryover_MWh'] / g_ex['S1_Forest_Carryover_MWh']:.2f}",
            "ci_95_lower": f"{ci['S1_Forest_Carryover_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S1_Forest_Carryover_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Distribution Carryover",
            "metric_id": "DIST_CARRYOVER_FACTOR",
            "metric_label": "System distribution post-storm carryover factor (F_carry)",
            "estimate": f"{cmb['F_carry']:.4f}",
            "standard_error": f"{cmb['se_F_carry']:.4f}",
            "relative_se_pct": f"{100.0 * c_ex['se_F_carry'] / c_ex['F_carry']:.2f}",
            "ci_95_lower": f"{ci['F_carry'][0]:.4f}",
            "ci_95_upper": f"{ci['F_carry'][1]:.4f}",
            "unit": "multiplier",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Substation DER Stress",
            "metric_id": "SUB_RING_DER_MULT",
            "metric_label": "Industrial-Ring 2028 DER severity multiplier",
            "estimate": f"{g['S2_Ring_DER_Multiplier']:.3f}",
            "standard_error": f"{gse['S2_Ring_DER_Multiplier']:.4f}",
            "relative_se_pct": f"{100.0 * gse_ex['S2_Ring_DER_Multiplier'] / g_ex['S2_Ring_DER_Multiplier']:.2f}",
            "ci_95_lower": f"{ci['S2_Ring_DER_Multiplier'][0]:.3f}",
            "ci_95_upper": f"{ci['S2_Ring_DER_Multiplier'][1]:.3f}",
            "unit": "multiplier",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Substation DER Stress",
            "metric_id": "SUB_HUB_DER_MULT",
            "metric_label": "Regional-Hub 2028 DER severity multiplier",
            "estimate": f"{g['S2_Hub_DER_Multiplier']:.3f}",
            "standard_error": f"{gse['S2_Hub_DER_Multiplier']:.4f}",
            "relative_se_pct": f"{100.0 * gse_ex['S2_Hub_DER_Multiplier'] / g_ex['S2_Hub_DER_Multiplier']:.2f}",
            "ci_95_lower": f"{ci['S2_Hub_DER_Multiplier'][0]:.3f}",
            "ci_95_upper": f"{ci['S2_Hub_DER_Multiplier'][1]:.3f}",
            "unit": "multiplier",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Substation DER Stress",
            "metric_id": "SUB_SYSTEM_DER_MULT",
            "metric_label": "Load-weighted 2028 substation DER severity multiplier (m_DER)",
            "estimate": f"{cmb['m_DER']:.4f}",
            "standard_error": f"{cmb['se_m_DER']:.4f}",
            "relative_se_pct": f"{100.0 * c_ex['se_m_DER'] / c_ex['m_DER']:.2f}",
            "ci_95_lower": f"{ci['m_DER'][0]:.4f}",
            "ci_95_upper": f"{ci['m_DER'][1]:.4f}",
            "unit": "multiplier",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "110 kV Bay Contingency Burden",
            "metric_id": "TX110_LINE_BAY_BURDEN_MWH",
            "metric_label": "Overhead Line Bays (LINE_BAY) 2028 contingency burden (T_line)",
            "estimate": f"{g['S3_Line_Bay_Burden_MWh']:.1f}",
            "standard_error": f"{gse['S3_Line_Bay_Burden_MWh']:.2f}",
            "relative_se_pct": f"{100.0 * gse_ex['S3_Line_Bay_Burden_MWh'] / g_ex['S3_Line_Bay_Burden_MWh']:.2f}",
            "ci_95_lower": f"{ci['S3_Line_Bay_Burden_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S3_Line_Bay_Burden_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "110 kV Bay Contingency Burden",
            "metric_id": "TX110_XFMR_BAY_BURDEN_MWH",
            "metric_label": "Autotransformer Bays (XFMR_BAY) 2028 contingency burden (T_xfmr)",
            "estimate": f"{g['S3_Xfmr_Bay_Burden_MWh']:.1f}",
            "standard_error": f"{gse['S3_Xfmr_Bay_Burden_MWh']:.2f}",
            "relative_se_pct": f"{100.0 * gse_ex['S3_Xfmr_Bay_Burden_MWh'] / g_ex['S3_Xfmr_Bay_Burden_MWh']:.2f}",
            "ci_95_lower": f"{ci['S3_Xfmr_Bay_Burden_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S3_Xfmr_Bay_Burden_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "110 kV Bay Contingency Burden",
            "metric_id": "TX110_TOTAL_BAY_BURDEN_MWH",
            "metric_label": "Total 2028 110 kV bay contingency burden (T_2028 = T_line + T_xfmr)",
            "estimate": f"{cmb['T_2028']:.1f}",
            "standard_error": f"{cmb['se_T_2028']:.2f}",
            "relative_se_pct": f"{100.0 * c_ex['se_T_2028'] / c_ex['T_2028']:.2f}",
            "ci_95_lower": f"{ci['T_2028'][0]:.1f}",
            "ci_95_upper": f"{ci['T_2028'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "System Adequacy Certification",
            "metric_id": "SYS_COMPOUND_EXPOSURE_2028",
            "metric_label": "Projected 2028 compound grid adequacy exposure (E_2028)",
            "estimate": f"{cmb['E_2028']:.1f}",
            "standard_error": f"{cmb['E_2028_se_mwh_yr']:.1f}",
            "relative_se_pct": f"{cmb['rel_se_pct']:.2f}",
            "ci_95_lower": f"{cmb['LCB_95']:.1f}",
            "ci_95_upper": f"{cmb['UCB_95']:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
    ]
    fieldnames = [
        "stream", "metric_id", "metric_label", "estimate", "standard_error",
        "relative_se_pct", "ci_95_lower", "ci_95_upper", "unit", "verdict",
    ]
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_certification_xlsx(out_path, f):
    """Build 5-tab formula-linked executive adequacy workbook opening on 00 Adequacy Verdict."""
    m = f["meta"]
    g_ex = f["graded_exact"]
    gse_ex = f["graded_se_exact"]
    sd = f["step_details"]
    sc = f["shortcuts"]
    cnt = f["counts"]

    wb = openpyxl.Workbook()

    # -------------------- TAB 0: 00 Adequacy Verdict --------------------
    ws0 = wb.active
    ws0.title = "00 Adequacy Verdict"
    ws0.views.sheetView[0].showGridLines = True
    ws0["A1"] = "Baltijos Tinklo Operavimas AB - FY2028 System-Wide Grid Reliability Adequacy Certification"
    ws0["A1"].font = TITLE_FONT
    ws0["A2"] = "Directive BTO-REL-2028-09  |  As-of Cutoff: 2026-06-15  |  Prepared by Dominykas Kavaliauskas, Senior Adequacy Analyst"
    ws0["A2"].font = SUB_FONT

    ws0["A4"] = "CERTIFICATION VERDICT:"
    ws0["A4"].font = BOLD_FONT
    ws0["B4"] = (
        '=IF(B15<B17,"RELEASE_STANDBY",IF(B14>=B18,"MANDATE_EXPANSION",'
        'IF(AND(B14>=B17,B15<B18),"HOLD_BASELINE",IF(B14<B17,"AUDIT_FLOOR","AUDIT_CEILING"))))'
    )
    ws0["B4"].font = CALL_FONT
    ws0["B4"].fill = CALL_FILL
    ws0["B4"].alignment = Alignment(horizontal="center")
    ws0["C4"] = "Retain baseline 2028 standby reserves; decline reserve release and decline mandatory emergency expansion."
    ws0["C4"].font = CALL_FONT
    ws0["C4"].fill = CALL_FILL
    for col_i in range(1, 8):
        ws0.cell(4, col_i).border = BORDER
        if col_i >= 2:
            ws0.cell(4, col_i).fill = CALL_FILL

    ws0["A6"] = "1. Live Compound Adequacy Model and 95% Interval Certification"
    ws0["A6"].font = SEC_FONT
    _style_hdr(ws0, 7, ["Line Item", "Value", "Unit", "Standard Error", "Rel. SE", "Source / Statutory Basis"])

    verdict_rows = [
        ("Distribution Post-Storm Carryover Factor (F_carry)", "='01 Feeder Carryover'!B9", "multiplier", "='01 Feeder Carryover'!C9", "=D8/B8", "01 Feeder Carryover (1 + (C_coast + C_forest) / 6,000)"),
        ("Substation DER Severity Multiplier (m_DER)", "='02 Substation DER Factors'!B9", "multiplier", "='02 Substation DER Factors'!C9", "=D9/B9", "02 Substation DER Factors (0.55*m_ring + 0.45*m_hub)"),
        ("110 kV Transmission Bay Burden (T_2028)", "='03 HV Bay Severity'!B8", "MWh/yr", "='03 HV Bay Severity'!C8", "=D10/B10", "03 HV Bay Severity (T_line + T_xfmr expansion corridors)"),
        ("Projected 2028 Compound Exposure (E_2028)", "=B8*B9*B10", "MWh/yr", "=B11*E11", "=SQRT(E8^2+E9^2+E10^2)", "E_2028 = T_2028 * m_DER * F_carry"),
        ("Two-Sided 95% Normal Quantile (z_95)", 1.959963984540054, "z-score", "", "", "Directive BTO-REL-2028-09 Section 1"),
        ("Compound Log-Scale Relative SE", "=E11", "ratio", "", "", "Independent disjoint-layer error propagation"),
        ("95% Lower Confidence Bound (LCB_95)", "=B11*EXP(-B12*B13)", "MWh/yr", "", "", "Must be >= 1,450.0 to hold baseline"),
        ("95% Upper Confidence Bound (UCB_95)", "=B11*EXP(B12*B13)", "MWh/yr", "", "", "Must be < 2,250.0 to hold baseline"),
        ("Interval Width (UCB_95 - LCB_95)", "=B15-B14", "MWh/yr", "", "", "Two-sided 95% confidence span"),
        ("Statutory Deadband Lower Floor", 1450.0, "MWh/yr", "", "", "bto_2028_adequacy_plan.xlsx (04_Statutory_Deadband)"),
        ("Statutory Deadband Upper Ceiling", 2250.0, "MWh/yr", "", "", "bto_2028_adequacy_plan.xlsx (04_Statutory_Deadband)"),
        ("Margin Above Lower Floor (LCB_95 - 1,450)", "=B14-B17", "MWh/yr", "", "", "Positive confirms strictly above release trigger"),
        ("Margin Below Upper Ceiling (2,250 - UCB_95)", "=B18-B15", "MWh/yr", "", "", "Positive confirms strictly below expansion trigger"),
    ]
    num_fmts = {
        8: ("0.0000", "0.0000", "0.00%"),
        9: ("0.0000", "0.0000", "0.00%"),
        10: ("#,##0.0", "0.00", "0.00%"),
        11: ("#,##0.0", "#,##0.0", "0.00%"),
        12: ("0.0000", "", ""),
        13: ("0.00%", "", ""),
        14: ("#,##0.0", "", ""),
        15: ("#,##0.0", "", ""),
        16: ("#,##0.0", "", ""),
        17: ("#,##0.0", "", ""),
        18: ("#,##0.0", "", ""),
        19: ("+#,##0.0;-#,##0.0;0.0", "", ""),
        20: ("+#,##0.0;-#,##0.0;0.0", "", ""),
    }
    for r_idx, row in enumerate(verdict_rows, 8):
        for c, v in enumerate(row, 1):
            cell = ws0.cell(r_idx, c, v)
            is_key = r_idx in (11, 14, 15, 19, 20)
            cell.font = BOLD_FONT if is_key else BODY_FONT
            cell.border = TOT_BORDER if r_idx == 11 else BORDER
            if r_idx in (11, 14, 15):
                cell.fill = SUB_FILL
            elif r_idx in (19, 20):
                cell.fill = CALL_FILL
            if c == 2:
                cell.number_format = num_fmts[r_idx][0]
                cell.alignment = Alignment(horizontal="right")
            elif c == 4 and num_fmts[r_idx][1]:
                cell.number_format = num_fmts[r_idx][1]
                cell.alignment = Alignment(horizontal="right")
            elif c == 5 and num_fmts[r_idx][2]:
                cell.number_format = num_fmts[r_idx][2]
                cell.alignment = Alignment(horizontal="right")
            elif c == 3:
                cell.alignment = Alignment(horizontal="center")
            elif c == 6:
                cell.alignment = Alignment(horizontal="left", indent=1)

    ws0["A22"] = "2. Filed 2028 Adequacy Component Estimates"
    ws0["A22"].font = SEC_FONT
    _style_hdr(ws0, 23, ["Component Metric", "Estimate", "Standard Error", "95% Lower", "95% Upper", "Unit", "Supporting Tab"])
    comp_links = [
        ("Baltic Coastal 2026-2028 Annualized Carryover", "='01 Feeder Carryover'!B6", "='01 Feeder Carryover'!C6",
         "MWh/yr", "01 Feeder Carryover", "#,##0.0", "0.0"),
        ("Inland Forest 2026-2028 Annualized Carryover", "='01 Feeder Carryover'!B7", "='01 Feeder Carryover'!C7",
         "MWh/yr", "01 Feeder Carryover", "#,##0.0", "0.0"),
        ("Industrial-Ring 2028 DER Severity Multiplier", "='02 Substation DER Factors'!B6", "='02 Substation DER Factors'!C6",
         "multiplier", "02 Substation DER Factors", "0.000", "0.0000"),
        ("Regional-Hub 2028 DER Severity Multiplier", "='02 Substation DER Factors'!B7", "='02 Substation DER Factors'!C7",
         "multiplier", "02 Substation DER Factors", "0.000", "0.0000"),
        ("110 kV Overhead Line Bay Burden (T_line)", "='03 HV Bay Severity'!B6", "='03 HV Bay Severity'!C6",
         "MWh/yr", "03 HV Bay Severity", "#,##0.0", "0.00"),
        ("110 kV Autotransformer Bay Burden (T_xfmr)", "='03 HV Bay Severity'!B7", "='03 HV Bay Severity'!C7",
         "MWh/yr", "03 HV Bay Severity", "#,##0.0", "0.00"),
    ]
    for r_idx, (lbl, f_est, f_se, u_str, tab_str, fmt_e, fmt_se) in enumerate(comp_links, 24):
        vals = [lbl, f_est, f_se, f"=B{r_idx}-$B$12*C{r_idx}", f"=B{r_idx}+$B$12*C{r_idx}", u_str, tab_str]
        for c, v in enumerate(vals, 1):
            cell = ws0.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if c in (2, 4, 5):
                cell.number_format = fmt_e; cell.alignment = Alignment(horizontal="right")
            elif c == 3:
                cell.number_format = fmt_se; cell.alignment = Alignment(horizontal="right")
            elif c == 6:
                cell.alignment = Alignment(horizontal="center")

    ws0["A31"] = "3. Adequacy Deadband Benchmark Chart Series"
    ws0["A31"].font = SEC_FONT
    _style_hdr(ws0, 32, ["Benchmark", "MWh/yr"])
    chart_rows = [
        ("Deadband Floor", "=B17"),
        ("95% Lower Bound", "=B14"),
        ("Projected E_2028", "=B11"),
        ("95% Upper Bound", "=B15"),
        ("Deadband Ceiling", "=B18"),
    ]
    for r_idx, (lbl, fml) in enumerate(chart_rows, 33):
        c1 = ws0.cell(r_idx, 1, lbl); c1.font = BODY_FONT; c1.border = BORDER
        c2 = ws0.cell(r_idx, 2, fml); c2.font = BODY_FONT; c2.border = BORDER; c2.number_format = "#,##0.0"

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "FY2028 Compound Exposure & 95% CI vs. Statutory Deadband (MWh/yr)"
    chart.y_axis.title = "MWh / year"
    chart.legend = None
    data_ref = Reference(ws0, min_col=2, min_row=32, max_row=37)
    cats_ref = Reference(ws0, min_col=1, min_row=33, max_row=37)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16.5
    chart.height = 8.5
    ws0.add_chart(chart, "D31")
    ws0.freeze_panes = "A8"
    _autosize(ws0)

    # -------------------- TAB 1: 01 Feeder Carryover --------------------
    ws1 = wb.create_sheet("01 Feeder Carryover")
    ws1["A1"] = "10 kV Overhead Distribution Post-Storm Carryover (2021-2025 Dynamic Panel)"
    ws1["A1"].font = TITLE_FONT
    ws1["A2"] = "2,400 feeders (1,200 Baltic Coastal, 1,200 Inland Forest)  |  2-Step Arellano-Bond Difference GMM"
    ws1["A2"].font = SUB_FONT
    _style_hdr(ws1, 5, ["Distribution Class / Parameter", "Estimate", "Standard Error", "AR(1) Persistence", "Unit", "Notes"])

    s1_rows = [
        ("Baltic Coastal 2026-2028 Annualized Carryover", g_ex["S1_Coastal_Carryover_MWh"], gse_ex["S1_Coastal_Carryover_MWh"], sd["s1_rho_coast"], "MWh/yr", "1,200 coastal 10 kV feeders; Dec 2025 freezing-rain decay"),
        ("Inland Forest 2026-2028 Annualized Carryover", g_ex["S1_Forest_Carryover_MWh"], gse_ex["S1_Forest_Carryover_MWh"], sd["s1_rho_forest"], "MWh/yr", "1,200 inland forest 10 kV feeders; Dec 2025 freezing-rain decay"),
        ("Statutory Carryover Scaling Reference (E_dist_ref)", m["e_dist_ref_mwh_yr"], 0.0, "", "MWh/yr", "Fixed Commission denominator (BTO-REL-2028-09 Sec 2)"),
        ("System Distribution Carryover Factor (F_carry)", "=1+(B6+B7)/B8", "=SQRT(C6^2+C7^2)/B8", "", "multiplier", "Live formula feeding 00 Adequacy Verdict"),
    ]
    for r_idx, row in enumerate(s1_rows, 6):
        for c, v in enumerate(row, 1):
            cell = ws1.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 9 else BODY_FONT
            cell.border = TOT_BORDER if r_idx == 9 else BORDER
            if r_idx == 9:
                cell.fill = SUB_FILL
            if c == 2:
                cell.number_format = "0.0000" if r_idx == 9 else "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c == 3:
                cell.number_format = "0.0000" if r_idx == 9 else "0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c == 4 and v != "":
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right")
            elif c == 5:
                cell.alignment = Alignment(horizontal="center")

    ws1["A12"] = "Estimator Sensitivity & Exogenous Lagged-Weather Orthogonality Diagnostics"
    ws1["A12"].font = SEC_FONT
    _style_hdr(ws1, 13, ["Estimator", "Coastal (MWh/yr)", "Forest (MWh/yr)", "F_carry", "Weather Moment |z|", "Assessment"])
    s1_comp = [
        ("Arellano-Bond 2-Step Diff-GMM (Primary)", sd["s1_variants"]["ab2_yw"][0], sd["s1_variants"]["ab2_yw"][1], sd["s1_variants"]["ab2_yw"][2], sd["s1_z_golden"], "Consistent; satisfies lagged-weather orthogonality"),
        ("Blundell-Bond 2-Step System GMM", sd["s1_variants"]["bb2_sys"][0], sd["s1_variants"]["bb2_sys"][1], sd["s1_variants"]["bb2_sys"][2], "", "Consistent system-GMM check (agrees within 0.6 SE)"),
        ("Fixed-Point Nickell-Kiviet LSDVC", sd["s1_variants"]["kiviet_lsdvc"][0], sd["s1_variants"]["kiviet_lsdvc"][1], sd["s1_variants"]["kiviet_lsdvc"][2], "", "Finite-T bias correction (agrees within 0.8 SE)"),
        ("Arellano-Bover 2-Step FOD-GMM", sd["s1_variants"]["fod2_gmm"][0], sd["s1_variants"]["fod2_gmm"][1], sd["s1_variants"]["fod2_gmm"][2], "", "Forward orthogonal deviations check (agrees within 0.4 SE)"),
        ("Pooled 2024-2025 Weather-Lag IRF", sd["s1_variants"]["w_irf_2025"][0], sd["s1_variants"]["w_irf_2025"][1], sd["s1_variants"]["w_irf_2025"][2], "", "Unconstrained dynamic weather-lag IRF check"),
        ("Dynamic Within-FE OLS (Rejected)", sc["s1_twfe"][0], sc["s1_twfe"][1], sc["s1_twfe"][2], sd["s1_z_twfe"], f"Short-panel Nickell downward bias (despite calm 2024 Coastal RMSE {sd['s1_rmse_twfe_2024']:.3f} vs {sd['s1_rmse_ab2_2024']:.3f})"),
        ("First-Differenced OLS (Rejected)", sc["s1_fd_ols"][0], sc["s1_fd_ols"][1], sc["s1_fd_ols"][2], sd["s1_z_fd"], "Negative differenced-error correlation collapses persistence"),
        ("Pooled Dynamic OLS (Rejected)", sc["s1_pols"][0], sc["s1_pols"][1], sc["s1_pols"][2], sd["s1_z_pols"], "Omits permanent feeder heterogeneity; overstates persistence"),
        ("Freezing-Rain Hours DL-OLS (Rejected)", sc["s1_frz_dl"][0], sc["s1_frz_dl"][1], sc["s1_frz_dl"][2], "", "Station hours decoupled from feeder outage state dynamics"),
    ]
    for r_idx, row in enumerate(s1_comp, 14):
        for c, v in enumerate(row, 1):
            cell = ws1.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 14 else BODY_FONT
            cell.border = BORDER
            if c in (2, 3):
                cell.number_format = "#,##0.0"; cell.alignment = Alignment(horizontal="right")
            elif c == 4:
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 5 and v != "":
                cell.number_format = "0.00"; cell.alignment = Alignment(horizontal="right")
    ws1.freeze_panes = "A6"
    _autosize(ws1)

    # -------------------- TAB 2: 02 Substation DER Factors --------------------
    ws2 = wb.create_sheet("02 Substation DER Factors")
    ws2["A1"] = "110/10 kV Primary Substation Local DER Interconnection Multipliers (2022-2025 Monthly Panel)"
    ws2["A1"].font = TITLE_FONT
    ws2["A2"] = "160 substations x 48 months (rolled from 30,720 weekly records)  |  Bai (2009) Rank-3 Interactive Fixed Effects"
    ws2["A2"].font = SUB_FONT
    _style_hdr(ws2, 5, ["Substation Class / Parameter", "Multiplier / Value", "Standard Error", "DER Slope beta", "2028 Delta_X", "Load Weight / Notes"])

    s2_rows = [
        ("Industrial-Ring 2028 DER Multiplier (m_ring)", "=1+D6*E6/B8", gse_ex["S2_Ring_DER_Multiplier"], sd["s2_beta_ring_exact"], m["s2_dx_ring"], m["s2_w_ring"]),
        ("Regional-Hub 2028 DER Multiplier (m_hub)", "=1+D7*E7/B8", gse_ex["S2_Hub_DER_Multiplier"], sd["s2_beta_hub_exact"], m["s2_dx_hub"], m["s2_w_hub"]),
        ("Statutory Pre-DER Reference Baseline (Y0)", m["s2_y0_ring"], 0.0, "", "", "Fixed MWh/substation-month reference (BTO-REL-2028-09 Sec 2)"),
        ("System DER Severity Multiplier (m_DER)", "=F6*B6+F7*B7", "=SQRT((F6*C6)^2+(F7*C7)^2)", "", "", "Live formula feeding 00 Adequacy Verdict"),
    ]
    for r_idx, row in enumerate(s2_rows, 6):
        for c, v in enumerate(row, 1):
            cell = ws2.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 9 else BODY_FONT
            cell.border = TOT_BORDER if r_idx == 9 else BORDER
            if r_idx == 9:
                cell.fill = SUB_FILL
            if c == 2:
                cell.number_format = "0.0000" if r_idx == 9 else ("0.00" if r_idx == 8 else "0.000")
                cell.alignment = Alignment(horizontal="right")
            elif c == 3:
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 4 and v != "":
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 5 and v != "":
                cell.number_format = "0.00"; cell.alignment = Alignment(horizontal="right")
            elif c == 6 and isinstance(v, float):
                cell.number_format = "0.00"; cell.alignment = Alignment(horizontal="right")

    ws2["A12"] = f"Factor Rank Diagnostics (Bai-Ng IC_p2 & Empirical Marchenko-Pastur Upper Bulk Edge = {sd['s2_mp_edge']:.1f})"
    ws2["A12"].font = SEC_FONT
    _style_hdr(ws2, 13, ["Estimator", "m_ring", "m_hub", "m_DER", "Top Residual SV / IC_p2", "Assessment"])
    s2_comp = [
        ("Bai (2009) IFE Rank 3 (Primary)", sd["s2_variants"]["bai_ife_r3"][0], sd["s2_variants"]["bai_ife_r3"][1], sd["s2_variants"]["bai_ife_r3"][2],
         f"SV1={sd['s2_sv_golden_top3'][0]:.1f} | LM={sd['s2_pesaran_lm_golden']:.2f} | IC_p2(3)={sd['s2_ic_p2']['3']:.3f}", "Optimal Bai-Ng rank; isolates local substation-specific DER effect"),
        ("Bai IFE Rank 4 (Over-specified check)", sd["s2_variants"]["bai_ife_r4"][0], sd["s2_variants"]["bai_ife_r4"][1], sd["s2_variants"]["bai_ife_r4"][2],
         f"IC_p2(4)={sd['s2_ic_p2']['4']:.3f}", "Over-specified rank-4 stability check (agrees within 0.2 SE)"),
        ("Iteratively Debiased Nuclear-Norm IFE", sd["s2_variants"]["nuc_deb_105"][0], sd["s2_variants"]["nuc_deb_105"][1], sd["s2_variants"]["nuc_deb_105"][2],
         f"Small-lambda {sd['s2_nuc_small'][0]:.3f}/{sd['s2_nuc_small'][1]:.3f}", "Recovers rank 3; iterative debiasing converges to Bai IFE"),
        ("2-Stage FWL Time-PC(X) Projection (k=2)", sd["s2_variants"]["fwl_x_pc2"][0], sd["s2_variants"]["fwl_x_pc2"][1], sd["s2_variants"]["fwl_x_pc2"][2],
         f"X SVs={sd['s2_sv_x_top4'][0]:.1f}/{sd['s2_sv_x_top4'][1]:.1f}", "Strips both shared DER factors + orthogonal Y factor"),
        ("Additive TWFE + County x Month FE (Rejected)", sc["s2_twfe_ctym"][0], sc["s2_twfe_ctym"][1], sc["s2_twfe_ctym"][2],
         f"SV1={sd['s2_sv_twfe_top4'][0]:.1f} | LM={sd['s2_pesaran_lm_twfe']:,.1f} | IC_p2(0)={sd['s2_ic_p2']['0']:.3f}", f"Conflates system-wide swings with local DER (R^2={sd['s2_r2_twfe_cty']:.3f})"),
        ("Rank-1 Bai IFE (Rejected)", sc["s2_rank1"][0], sc["s2_rank1"][1], sc["s2_rank1"][2],
         f"SV1={sd['s2_sv_rank1_top3'][0]:.1f} | IC_p2(1)={sd['s2_ic_p2']['1']:.3f}", "Strips orthogonal Factor 1 only; leaves both DER factors"),
        ("Rank-2 Bai IFE (Rejected)", sc["s2_rank2"][0], sc["s2_rank2"][1], sc["s2_rank2"][2],
         f"SV1={sd['s2_sv_rank2_top3'][0]:.1f} | IC_p2(2)={sd['s2_ic_p2']['2']:.3f}", "Misses third interactive factor; still overstates local DER"),
        ("Pesaran CCEP Global (Rejected)", sd["s2_ccep_global"][0], sd["s2_ccep_global"][1], round(0.55*sd["s2_ccep_global"][0]+0.45*sd["s2_ccep_global"][1], 4),
         f"SV1={sd['s2_ccep_global'][2]:.1f} vs edge {sd['s2_mp_edge']:.1f}", "Zero-mean county factor loadings violate Pesaran rank condition"),
    ]
    for r_idx, row in enumerate(s2_comp, 14):
        for c, v in enumerate(row, 1):
            cell = ws2.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 14 else BODY_FONT
            cell.border = BORDER
            if c in (2, 3):
                cell.number_format = "0.000"; cell.alignment = Alignment(horizontal="right")
            elif c == 4:
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
    ws2.freeze_panes = "A6"
    _autosize(ws2)

    # -------------------- TAB 3: 03 HV Bay Severity --------------------
    ws3 = wb.create_sheet("03 HV Bay Severity")
    ws3["A1"] = "110 kV Protection Bay Ordinal Contingency Severity Burden (8,000 Bays x 3 Winter Cycles 2023-2025)"
    ws3["A1"].font = TITLE_FONT
    ws3["A2"] = "Baetschmann-Staub-Winkelmann (2015) Blow-Up and Cluster (BUC) Fixed-Effects Ordered Logit"
    ws3["A2"].font = SUB_FONT
    _style_hdr(ws3, 5, ["Transmission Bay Class / Result", "Projected Burden", "Standard Error", "BUC Slope beta", "Unit", "Diagnostic / Statutory Basis"])

    s3_rows = [
        ("Overhead Line Bays (LINE_BAY) 2028 Burden (T_line)", "=L13", gse_ex["S3_Line_Bay_Burden_MWh"], sd["s3_beta_line_exact"], "MWh/yr", f"{m['s3_n_line']} expansion bays at +{m['s3_dl_line']:.1f} MW/bay; Brant chi2={sd['s3_brant_line']:.2f}"),
        ("Autotransformer Bays (XFMR_BAY) 2028 Burden (T_xfmr)", "=L14", gse_ex["S3_Xfmr_Bay_Burden_MWh"], sd["s3_beta_xfmr_exact"], "MWh/yr", f"{m['s3_n_xfmr']} expansion bays at +{m['s3_dl_xfmr']:.1f} MW/bay; Brant chi2={sd['s3_brant_xfmr']:.2f}"),
        ("Total 2028 110 kV Bay Contingency Burden (T_2028)", "=B6+B7", "=SQRT(C6^2+C7^2)", "", "MWh/yr", "Live sum T_line + T_xfmr feeding 00 Adequacy Verdict"),
    ]
    for r_idx, row in enumerate(s3_rows, 6):
        for c, v in enumerate(row, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 8 else BODY_FONT
            cell.border = TOT_BORDER if r_idx == 8 else BORDER
            if r_idx == 8:
                cell.fill = SUB_FILL
            if c == 2:
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c == 3:
                cell.number_format = "0.00"
                cell.alignment = Alignment(horizontal="right")
            elif c == 4 and v != "":
                cell.number_format = "0.0000"
                cell.alignment = Alignment(horizontal="right")
            elif c == 5:
                cell.alignment = Alignment(horizontal="center")

    # Live Formula Schedule: Filing pre-addition baseline cum_p0 -> post-addition cum_p28 -> E[MWh/bay] -> T_class
    ws3["A11"] = "Live 2028 Bay-Level Ordinal Severity Shift Calculation (Filed Tier Energies: 0.0 / 0.5 / 2.5 / 12.0 MWh)"
    ws3["A11"].font = SEC_FONT
    _style_hdr(ws3, 12, [
        "Bay Class", "2028 Bays", "dL (MW)", "beta (/MW)", "P0(S>=1)", "P0(S>=2)", "P0(S>=3)",
        "P28(S>=1)", "P28(S>=2)", "P28(S>=3)", "E[MWh/bay]", "Burden (MWh/yr)",
    ])
    p0_l = m["s3_cum_p0_line"]
    p0_x = m["s3_cum_p0_xfmr"]
    sched_rows = [
        ("LINE_BAY", m["s3_n_line"], m["s3_dl_line"], "=D6", p0_l[0], p0_l[1], p0_l[2]),
        ("XFMR_BAY", m["s3_n_xfmr"], m["s3_dl_xfmr"], "=D7", p0_x[0], p0_x[1], p0_x[2]),
    ]
    for r_idx, (cname, nb, dl, bfml, p1, p2, p3) in enumerate(sched_rows, 13):
        vals = [
            cname, nb, dl, bfml, p1, p2, p3,
            f"=1/(1+EXP(-(LN(E{r_idx}/(1-E{r_idx}))+D{r_idx}*C{r_idx})))",
            f"=1/(1+EXP(-(LN(F{r_idx}/(1-F{r_idx}))+D{r_idx}*C{r_idx})))",
            f"=1/(1+EXP(-(LN(G{r_idx}/(1-G{r_idx}))+D{r_idx}*C{r_idx})))",
            f"=0.5*(H{r_idx}-I{r_idx})+2.5*(I{r_idx}-J{r_idx})+12.0*J{r_idx}",
            f"=B{r_idx}*K{r_idx}",
        ]
        for c, v in enumerate(vals, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BOLD_FONT if c == 12 else BODY_FONT
            cell.border = BORDER
            if c == 1:
                cell.alignment = Alignment(horizontal="center")
            elif c == 2:
                cell.number_format = "#,##0"; cell.alignment = Alignment(horizontal="right")
            elif c == 3:
                cell.number_format = "0.0"; cell.alignment = Alignment(horizontal="right")
            elif c == 4:
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c in (5, 6, 7, 8, 9, 10):
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 11:
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 12:
                cell.number_format = "#,##0.0"; cell.alignment = Alignment(horizontal="right")

    ws3["A17"] = f"Estimator Sensitivity & Neyman-Scott Short-Panel Diagnostics (T=2 vs T=3 Drift: BUC |z|={sd['s3_drift_buc_z']:.2f} vs UC-FE |z|={sd['s3_drift_uc_z']:.2f})"
    ws3["A17"].font = SEC_FONT
    _style_hdr(ws3, 18, ["Estimator", "T_line (MWh/yr)", "T_xfmr (MWh/yr)", "T_2028 (MWh/yr)", "Key Diagnostic", "Assessment"])
    v3 = sd["s3_variants"]
    s3_comp = [
        ("BUC Conditional FE Ordered Logit (Primary)", v3["buc_bsw"][0], v3["buc_bsw"][1], v3["buc_bsw"][2],
         f"T-drift |z|={sd['s3_drift_buc_z']:.2f}; Brant chi2={sd['s3_brant_line']:.2f}/{sd['s3_brant_xfmr']:.2f}", "Consistent; conditions out all 8,000 bay hardening FEs"),
        ("Das-van Soest (1999) Minimum-Distance GLS", v3["dvs_gls"][0], v3["dvs_gls"][1], v3["dvs_gls"][2],
         "Optimal inverse-variance weighting across k=1,2,3", "Consistent minimum-distance FE ordered logit check"),
        ("Ferrer-i-Carbonell & Frijters (2004) FCF", v3["fcf_mean"][0], v3["fcf_mean"][1], v3["fcf_mean"][2],
         "Bay-mean dichotomized Chamberlain conditional logit", "Consistent conditional logit check"),
        ("Pairwise T=2 BUC Conditional Logit", v3["buc_t2_pairs"][0], v3["buc_t2_pairs"][1], v3["buc_t2_pairs"][2],
         "All 3 winter pairs stacked with bay-clustered SE", "Confirms T-invariance of conditional likelihood"),
        ("Gauss-Hermite CRE-RE Ordered Logit", v3["cre_re_logit"][0], v3["cre_re_logit"][1], v3["cre_re_logit"][2],
         f"LR_RE_var={sd['s3_lr_re_line']:,.0f}/{sd['s3_lr_re_xfmr']:,.0f}; LR_Mundlak={sd['s3_lr_mund_line']:,.0f}/{sd['s3_lr_mund_xfmr']:,.0f}", "Consistent quadrature integration over unobserved bay hardening"),
        ("Gauss-Hermite CRE-RE Ordered Probit", v3["cre_re_probit"][0], v3["cre_re_probit"][1], v3["cre_re_probit"][2],
         f"Probit vs Logit dLL={sd['s3_dll_lp_line']:+.1f}/{sd['s3_dll_lp_xfmr']:+.1f}", "Link-function invariance check (agrees tightly on MWh scale)"),
        ("Pooled Ordered Logit (Rejected)", sc["s3_pooled"][0], sc["s3_pooled"][1], sc["s3_pooled"][2],
         f"Mundlak Wald |z|={sd['s3_z_mundlak']:.1f} (p<1e-100)", "Omits correlated bay hardening; flips call to RELEASE_STANDBY"),
        ("Plain RE Ordered Logit (Rejected)", sc["s3_re_ologit"][0], sc["s3_re_ologit"][1], sc["s3_re_ologit"][2],
         f"LR_Mundlak={sd['s3_lr_mund_line']:,.0f}/{sd['s3_lr_mund_xfmr']:,.0f}", "Assumes zero load-hardening correlation; flips to RELEASE_STANDBY"),
        ("Pooled Mundlak Ordered Logit (Rejected)", sc["s3_mundlak_pool"][0], sc["s3_mundlak_pool"][1], sc["s3_mundlak_pool"][2],
         f"LR_RE_var={sd['s3_lr_re_line']:,.0f}/{sd['s3_lr_re_xfmr']:,.0f}", "Omits RE variance integration; logistic scale attenuation -> RELEASE"),
        ("Linear / Quadratic FE OLS on Tier MWh (Rejected)", sc["s3_lin_fe"][0], sc["s3_lin_fe"][1], sc["s3_lin_fe"][2],
         f"Quad FE T_2028={sc['s3_quad_fe'][2]:.1f} MWh/yr", "Linearizing discrete severe-tier jump understates shift -> RELEASE"),
        ("Unconditional FE Ordered Logit MLE (Rejected)", sc["s3_uc_fe_logit"][0], sc["s3_uc_fe_logit"][1], sc["s3_uc_fe_logit"][2],
         f"T=2 vs T=3 drift |z|={sd['s3_drift_uc_z']:.2f} (p<1e-25)", "Neyman-Scott incidental-parameters inflation (+45%) -> MANDATE"),
        ("Unconditional FE Ordered Probit MLE (Rejected)", sc["s3_uc_fe_probit"][0], sc["s3_uc_fe_probit"][1], sc["s3_uc_fe_probit"][2],
         "4,000 incidental intercepts at T=3", "Neyman-Scott incidental-parameters inflation (+44%) -> MANDATE"),
    ]
    for r_idx, row in enumerate(s3_comp, 19):
        for c, v in enumerate(row, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 19 else BODY_FONT
            cell.border = BORDER
            if c in (2, 3, 4):
                cell.number_format = "#,##0.0"; cell.alignment = Alignment(horizontal="right")
    ws3.freeze_panes = "A6"
    _autosize(ws3)

    # -------------------- TAB 4: 04 Conformation Ledger --------------------
    ws4 = wb.create_sheet("04 Conformation Ledger")
    ws4["A1"] = "Multi-Format Operational Archive Conformation & Control Totals"
    ws4["A1"].font = TITLE_FONT
    ws4["A2"] = "DMS-Legacy -> GridPulse v4 Cutover (2023-07-01), NDJSON Settlement, XML Protection Register, and Exclusions"
    ws4["A2"].font = SUB_FONT
    _style_hdr(ws4, 4, ["Archive File", "Format", "Raw Records", "Conformed Records", "Conformation Rule Applied", "Scope Status"])

    ledger_rows = [
        ("bto_asset_registry.sqlite", "SQLite", cnt["feeders_total"] + cnt["substations_total"] + cnt["buses_total"] + cnt["bays_total"],
         cnt["feeders_total"] + cnt["substations_total"] + cnt["buses_total"] + cnt["bays_total"],
         "2,400 feeders, 160 substations, 96 buses, 8,000 protection bays; 1-to-1 legacy ID crosswalk and kWh/kW divisor log", "Used"),
        ("feeder_annual_outages_2021_2025.csv", "CSV", cnt["feeder_annual_rows"], cnt["feeder_annual_rows"],
         f"{cnt['feeder_legacy_kwh_rows']:,} DMS-Legacy kWh rows divided by 1,000; {cnt['feeder_gridpulse_mwh_rows']:,} GridPulse v4 MWh rows", "Used"),
        ("county_winter_weather_2021_2025.tsv", "TSV", cnt["weather_tsv_rows"], cnt["weather_tsv_rows"],
         "Joined 1-to-1 on (feeder_id, calendar_year) across 2021-2025", "Used"),
        ("substation_weekly_der_outages_2022_2025.csv", "CSV", cnt["substation_weekly_rows"], cnt["substation_monthly_cells"],
         f"{cnt['substation_legacy_kwh_rows']:,} kWh rows /1,000; 4 calendar-aligned weeks rolled up to 160 x 48 balanced months", "Used"),
        ("der_inverter_reverse_flow_2022_2025.jsonl", "NDJSON", cnt["ndjson_total_lines"], cnt["ndjson_settled_cells"],
         f"Retained max(rev_seq) settled postings; {cnt['ndjson_superseded_provisional']:,} superseded provisional rev_seq=1 excluded", "Used"),
        ("grid_110kv_bay_contingencies_2023_2025.csv", "CSV", cnt["bay_contingency_rows"], cnt["bay_contingency_rows"],
         f"{cnt['bay_legacy_kw_rows']:,} Winter 2023 DMS-Legacy kW rows /1,000 & BAY_OLD_* mapped (EET->UTC); {cnt['bay_gridpulse_mw_rows']:,} MW rows", "Used"),
        ("grid_110kv_bay_protection_register.xml", "XML", cnt["xml_protection_bays"], cnt["xml_protection_bays"],
         f"Parsed {cnt['line_bays']:,} LINE_BAY and {cnt['xfmr_bays']:,} XFMR_BAY class assignments linked to 96 parent 110 kV buses", "Used"),
        ("bto_2028_adequacy_plan.xlsx", "XLSX", 10, 10,
         f"Filed {m['s3_n_line']} LINE_BAY (+{m['s3_dl_line']:.1f} MW) & {m['s3_n_xfmr']} XFMR_BAY (+{m['s3_dl_xfmr']:.1f} MW), tier MWh, DER shifts, E_dist_ref, deadband", "Used"),
        ("bto_2028_adequacy_standard.pdf", "PDF", 1, 1,
         "Directive BTO-REL-2028-09 statutory compound identity, definitions, and 95% interval rule", "Used"),
        ("gridpulse_migration_release_note.txt", "TXT", 1, 1,
         "Ticket CHG-2023-0701-GP4 cutover rules for kWh/kW units, legacy IDs, timezones, and NDJSON rev_seq", "Used"),
        ("nordbalt_hvdc_market_flows_2022_2025.json", "JSON", cnt["distractor_nordbalt_days"], 0,
         "Cross-border 700 MW HVDC market exchange and Nord Pool spot prices; outside 110/10 kV adequacy scope", "Excluded"),
        ("vilnius_kaunas_chp_district_heating_2022_2025.xlsx", "XLSX", cnt["distractor_chp_rows"], 0,
         "Municipal thermal cogeneration and district-heating dispatch (GJ); outside electric adequacy scope", "Excluded"),
    ]
    for r_idx, row in enumerate(ledger_rows, 5):
        for c, v in enumerate(row, 1):
            cell = ws4.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if c in (3, 4):
                cell.number_format = "#,##0"; cell.alignment = Alignment(horizontal="right")
            elif c in (2, 6):
                cell.alignment = Alignment(horizontal="center")
            if row[5] == "Excluded":
                cell.fill = NOTE_FILL
    ws4.freeze_panes = "A5"
    _autosize(ws4)

    # Ensure active sheet is strictly index 0 (00 Adequacy Verdict) and clean 1-page-wide landscape print layout
    wb.active = 0
    for i, s in enumerate(wb.worksheets):
        s.views.sheetView[0].tabSelected = (i == 0)
        s.page_setup.orientation = s.ORIENTATION_LANDSCAPE
        s.page_setup.paperSize = s.PAPERSIZE_A4
        s.page_setup.fitToWidth = 1
        s.page_setup.fitToHeight = 0
        s.sheet_properties.pageSetUpPr.fitToPage = True

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Dominykas Kavaliauskas",
        last_by="Dominykas Kavaliauskas",
        created="2026-06-18T09:14:22Z",
        modified="2026-06-19T13:41:28Z",
        title="BTO FY2028 Grid Reliability Adequacy Certification Model",
        excel=True,
        company="Baltijos Tinklo Operavimas AB",
    )


def build_goldens(task_dir):
    gen_dir = os.path.join(task_dir, "generator")
    with open(os.path.join(gen_dir, "figures.json"), "r", encoding="utf-8") as fh:
        f = json.load(fh)

    gdir = os.path.join(task_dir, "golden")
    if os.path.exists(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir, exist_ok=True)

    write_certification_json(os.path.join(gdir, "bto_2028_adequacy_certification.json"), f)
    write_components_csv(os.path.join(gdir, "bto_2028_reliability_components.csv"), f)
    write_certification_xlsx(os.path.join(gdir, "bto_2028_adequacy_certification_model.xlsx"), f)

    for fn, iso_ts in GOLDEN_MTIMES.items():
        fp = os.path.join(gdir, fn)
        ts = dt.datetime.fromisoformat(iso_ts).timestamp()
        os.utime(fp, (ts, ts))

    zpath = os.path.join(task_dir, "golden.zip")
    postprocess.zip_folder(gdir, zpath, prefix="", zone="Europe/Vilnius")
    return gdir, zpath


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    gd, zp = build_goldens(tdir)
    print(f"Built {len(os.listdir(gd))} golden deliverables into {gd} and {zp}")
