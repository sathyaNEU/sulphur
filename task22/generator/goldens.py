#!/usr/bin/env python3
"""Emit the three golden deliverables matching prompt.txt (csv+json+xlsx) strictly from figures.json (Arch 17).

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

# Distinct post-as_of timestamps for non-container golden files (XLSX uses internal modified stamp via own_mtimes)
GOLDEN_EXPORT_MTIMES = {
    "bto_2028_reliability_components.csv":  dt.datetime(2026, 6, 17, 11, 28, 12, tzinfo=dt.timezone.utc),
    "bto_2028_adequacy_certification.json": dt.datetime(2026, 6, 18, 8, 6, 44, tzinfo=dt.timezone.utc),
}


def _autosize(ws, min_w=13, max_w=105):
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
            "superpopulation_mg_se_ci_95_lower_mwh_yr": cmb["LCB_95_super"],
            "superpopulation_mg_se_ci_95_upper_mwh_yr": cmb["UCB_95_super"],
            "superpopulation_mg_relative_se_pct": cmb["rel_se_super_pct"],
        },
        "component_factors": {
            "distribution_transfer_factor_F_dist": cmb["F_dist"],
            "distribution_transfer_factor_se": cmb["se_F_dist"],
            "substation_der_multiplier_m_DER": cmb["m_DER"],
            "substation_der_multiplier_se": cmb["se_m_DER"],
            "transmission_corridor_burden_T_2028_mwh_yr": cmb["T_2028"],
            "transmission_corridor_burden_se_mwh_yr": cmb["se_T_2028"],
            "transmission_corridor_burden_superpopulation_se_mwh_yr": cmb["se_T_2028_super"],
        },
        "component_estimates": [
            {
                "component_id": "DIST_COASTAL_TRANSFER_MWH",
                "description": "Baltic Coastal 10 kV feeders 2028 incremental backup-transfer outage burden",
                "estimate": g["S1_Coastal_Transfer_Burden_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S1_Coastal_Transfer_Burden_MWh"],
                "ci_95_lower": ci["S1_Coastal_Transfer_Burden_MWh"][0],
                "ci_95_upper": ci["S1_Coastal_Transfer_Burden_MWh"][1],
            },
            {
                "component_id": "DIST_FOREST_TRANSFER_MWH",
                "description": "Inland Forest 10 kV feeders 2028 incremental backup-transfer outage burden",
                "estimate": g["S1_Forest_Transfer_Burden_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S1_Forest_Transfer_Burden_MWh"],
                "ci_95_lower": ci["S1_Forest_Transfer_Burden_MWh"][0],
                "ci_95_upper": ci["S1_Forest_Transfer_Burden_MWh"][1],
            },
            {
                "component_id": "SUB_RING_DER_MULT",
                "description": "Industrial-Ring 110/10 kV substations 2028 local DER severity multiplier",
                "estimate": g["S2_Ring_DER_Multiplier"],
                "unit": "multiplier",
                "standard_error": gse["S2_Ring_DER_Multiplier"],
                "ci_95_lower": ci["S2_Ring_DER_Multiplier"][0],
                "ci_95_upper": ci["S2_Ring_DER_Multiplier"][1],
            },
            {
                "component_id": "SUB_HUB_DER_MULT",
                "description": "Regional-Hub 110/10 kV substations 2028 local DER severity multiplier",
                "estimate": g["S2_Hub_DER_Multiplier"],
                "unit": "multiplier",
                "standard_error": gse["S2_Hub_DER_Multiplier"],
                "ci_95_lower": ci["S2_Hub_DER_Multiplier"][0],
                "ci_95_upper": ci["S2_Hub_DER_Multiplier"][1],
            },
            {
                "component_id": "TX110_TRUNK_BURDEN_MWH",
                "description": "Coastal Trunk 110 kV transmission corridors (COAST_TRUNK) 2028 contingency burden T_trunk",
                "estimate": g["S3_Trunk_Corridor_Burden_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S3_Trunk_Corridor_Burden_MWh"],
                "superpopulation_se": gse["S3_Trunk_Corridor_Burden_MWh_super"],
                "ci_95_lower": ci["S3_Trunk_Corridor_Burden_MWh"][0],
                "ci_95_upper": ci["S3_Trunk_Corridor_Burden_MWh"][1],
            },
            {
                "component_id": "TX110_LOOP_BURDEN_MWH",
                "description": "Inland Loop 110 kV transmission corridors (INLAND_LOOP) 2028 contingency burden T_loop",
                "estimate": g["S3_Loop_Corridor_Burden_MWh"],
                "unit": "MWh/yr",
                "standard_error": gse["S3_Loop_Corridor_Burden_MWh"],
                "superpopulation_se": gse["S3_Loop_Corridor_Burden_MWh_super"],
                "ci_95_lower": ci["S3_Loop_Corridor_Burden_MWh"][0],
                "ci_95_upper": ci["S3_Loop_Corridor_Burden_MWh"][1],
            },
        ],
    }
    txt = json.dumps(payload, indent=2) + "\n"
    assert "\u2014" not in txt and "\u2013" not in txt
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(txt)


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
            "stream": "Distribution Transfer Burden",
            "metric_id": "DIST_COASTAL_TRANSFER_MWH",
            "metric_label": "Baltic Coastal 2028 incremental backup-transfer outage burden",
            "estimate": f"{g['S1_Coastal_Transfer_Burden_MWh']:.1f}",
            "standard_error": f"{gse['S1_Coastal_Transfer_Burden_MWh']:.1f}",
            "relative_se_pct": f"{100.0 * gse_ex['S1_Coastal_Transfer_Burden_MWh'] / g_ex['S1_Coastal_Transfer_Burden_MWh']:.2f}",
            "ci_95_lower": f"{ci['S1_Coastal_Transfer_Burden_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S1_Coastal_Transfer_Burden_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Distribution Transfer Burden",
            "metric_id": "DIST_FOREST_TRANSFER_MWH",
            "metric_label": "Inland Forest 2028 incremental backup-transfer outage burden",
            "estimate": f"{g['S1_Forest_Transfer_Burden_MWh']:.1f}",
            "standard_error": f"{gse['S1_Forest_Transfer_Burden_MWh']:.1f}",
            "relative_se_pct": f"{100.0 * gse_ex['S1_Forest_Transfer_Burden_MWh'] / g_ex['S1_Forest_Transfer_Burden_MWh']:.2f}",
            "ci_95_lower": f"{ci['S1_Forest_Transfer_Burden_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S1_Forest_Transfer_Burden_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Distribution Transfer Burden",
            "metric_id": "DIST_TRANSFER_FACTOR",
            "metric_label": "System distribution backup-transfer burden factor (F_dist)",
            "estimate": f"{cmb['F_dist']:.4f}",
            "standard_error": f"{cmb['se_F_dist']:.4f}",
            "relative_se_pct": f"{100.0 * c_ex['se_F_dist'] / c_ex['F_dist']:.2f}",
            "ci_95_lower": f"{ci['F_dist'][0]:.4f}",
            "ci_95_upper": f"{ci['F_dist'][1]:.4f}",
            "unit": "multiplier",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "Substation DER Stress",
            "metric_id": "SUB_RING_DER_MULT",
            "metric_label": "Industrial-Ring 2028 local DER severity multiplier",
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
            "metric_label": "Regional-Hub 2028 local DER severity multiplier",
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
            "stream": "HV Corridor Contingency Burden",
            "metric_id": "TX110_TRUNK_BURDEN_MWH",
            "metric_label": "Coastal Trunk corridors (COAST_TRUNK) 2028 contingency burden (T_trunk)",
            "estimate": f"{g['S3_Trunk_Corridor_Burden_MWh']:.1f}",
            "standard_error": f"{gse['S3_Trunk_Corridor_Burden_MWh']:.2f}",
            "relative_se_pct": f"{100.0 * gse_ex['S3_Trunk_Corridor_Burden_MWh'] / g_ex['S3_Trunk_Corridor_Burden_MWh']:.2f}",
            "ci_95_lower": f"{ci['S3_Trunk_Corridor_Burden_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S3_Trunk_Corridor_Burden_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "HV Corridor Contingency Burden",
            "metric_id": "TX110_LOOP_BURDEN_MWH",
            "metric_label": "Inland Loop corridors (INLAND_LOOP) 2028 contingency burden (T_loop)",
            "estimate": f"{g['S3_Loop_Corridor_Burden_MWh']:.1f}",
            "standard_error": f"{gse['S3_Loop_Corridor_Burden_MWh']:.2f}",
            "relative_se_pct": f"{100.0 * gse_ex['S3_Loop_Corridor_Burden_MWh'] / g_ex['S3_Loop_Corridor_Burden_MWh']:.2f}",
            "ci_95_lower": f"{ci['S3_Loop_Corridor_Burden_MWh'][0]:.1f}",
            "ci_95_upper": f"{ci['S3_Loop_Corridor_Burden_MWh'][1]:.1f}",
            "unit": "MWh/yr",
            "verdict": cmb["verdict"],
        },
        {
            "stream": "HV Corridor Contingency Burden",
            "metric_id": "TX110_TOTAL_CORRIDOR_BURDEN_MWH",
            "metric_label": "Total 2028 110 kV corridor contingency burden (T_2028 = T_trunk + T_loop)",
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
    cmb = f["combine"]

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
        ("Distribution Backup-Transfer Factor (F_dist)", "='01 Feeder Transfer Burden'!B9", "multiplier", "='01 Feeder Transfer Burden'!C9", "=D8/B8", "01 Feeder Transfer Burden (1 + (C_coast + C_forest) / 6,000)"),
        ("Substation DER Severity Multiplier (m_DER)", "='02 Substation DER Factors'!B9", "multiplier", "='02 Substation DER Factors'!C9", "=D9/B9", "02 Substation DER Factors (0.55*m_ring + 0.45*m_hub)"),
        ("HV Corridor Contingency Burden (T_2028)", "='03 HV Corridor Burden'!B8", "MWh/yr", "='03 HV Corridor Burden'!C8", "=D10/B10", "03 HV Corridor Burden (T_trunk + T_loop across 320 corridors)"),
        ("Projected 2028 Compound Exposure (E_2028)", "=B8*B9*B10", "MWh/yr", "=B11*E11", "=SQRT(E8^2+E9^2+E10^2)", "E_2028 = T_2028 * m_DER * F_dist"),
        ("Two-Sided 95% Normal Quantile (z_95)", 1.959963984540054, "z-score", "", "", "Directive BTO-REL-2028-09 Section 1"),
        ("Compound Log-Scale Relative SE", "=E11", "ratio", "", "", "Independent disjoint-layer error propagation (finite-pop Step 3 SE)"),
        ("95% Lower Confidence Bound (LCB_95)", "=B11*EXP(-B12*B13)", "MWh/yr", "", "", "Must be >= 1,450.0 to hold baseline"),
        ("95% Upper Confidence Bound (UCB_95)", "=B11*EXP(B12*B13)", "MWh/yr", "", "", "Must be < 2,250.0 to hold baseline"),
        ("Interval Width (UCB_95 - LCB_95)", "=B15-B14", "MWh/yr", "", "", f"Super-pop MG SE robustness CI: [{cmb['LCB_95_super']:,.1f}, {cmb['UCB_95_super']:,.1f}] -> HOLD_BASELINE"),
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
        ("Baltic Coastal 2028 Backup-Transfer Burden", "='01 Feeder Transfer Burden'!B6", "='01 Feeder Transfer Burden'!C6",
         "MWh/yr", "01 Feeder Transfer Burden", "#,##0.0", "0.0"),
        ("Inland Forest 2028 Backup-Transfer Burden", "='01 Feeder Transfer Burden'!B7", "='01 Feeder Transfer Burden'!C7",
         "MWh/yr", "01 Feeder Transfer Burden", "#,##0.0", "0.0"),
        ("Industrial-Ring 2028 DER Severity Multiplier", "='02 Substation DER Factors'!B6", "='02 Substation DER Factors'!C6",
         "multiplier", "02 Substation DER Factors", "0.000", "0.0000"),
        ("Regional-Hub 2028 DER Severity Multiplier", "='02 Substation DER Factors'!B7", "='02 Substation DER Factors'!C7",
         "multiplier", "02 Substation DER Factors", "0.000", "0.0000"),
        ("Coastal Trunk Corridor Burden (T_trunk)", "='03 HV Corridor Burden'!B6", "='03 HV Corridor Burden'!C6",
         "MWh/yr", "03 HV Corridor Burden", "#,##0.0", "0.00"),
        ("Inland Loop Corridor Burden (T_loop)", "='03 HV Corridor Burden'!B7", "='03 HV Corridor Burden'!C7",
         "MWh/yr", "03 HV Corridor Burden", "#,##0.0", "0.00"),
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

    # -------------------- TAB 1: 01 Feeder Transfer Burden --------------------
    ws1 = wb.create_sheet("01 Feeder Transfer Burden")
    ws1["A1"] = "10 kV Overhead Distribution Backup-Transfer Outage Burden (2021-2025 Panel)"
    ws1["A1"].font = TITLE_FONT
    ws1["A2"] = "2,400 feeders (1,200 Baltic Coastal, 1,200 Inland Forest) x 5 years  |  2-Step Arellano-Bond Predetermined-X FD-GMM"
    ws1["A2"].font = SUB_FONT
    _style_hdr(ws1, 5, ["Distribution Class / Parameter", "Projected Burden", "Standard Error", "Slope beta (MWh/MW)", "2028 Delta_X (MW)", "Feeders / Basis"])

    s1_rows = [
        ("Baltic Coastal 2028 Backup-Transfer Burden", "=D6*E6*F6", gse_ex["S1_Coastal_Transfer_Burden_MWh"], sd["s1_beta_coast_exact"], m["s1_dx_coast_mw"], m["s1_n_class"]),
        ("Inland Forest 2028 Backup-Transfer Burden", "=D7*E7*F7", gse_ex["S1_Forest_Transfer_Burden_MWh"], sd["s1_beta_forest_exact"], m["s1_dx_forest_mw"], m["s1_n_class"]),
        ("Statutory Scaling Reference (E_dist_ref)", m["dist_ref_mwh_yr"], 0.0, "", "", "Fixed Commission denominator (MWh/yr)"),
        ("System Distribution Transfer Factor (F_dist)", "=1+(B6+B7)/B8", "=SQRT(C6^2+C7^2)/B8", "", "", "Live formula feeding 00 Adequacy Verdict"),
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
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 5 and v != "":
                cell.number_format = "0.00"; cell.alignment = Alignment(horizontal="right")
            elif c == 6 and isinstance(v, int):
                cell.number_format = "#,##0"; cell.alignment = Alignment(horizontal="right")

    ws1["A12"] = (
        f"Estimator Sensitivity & Sequential-Exogeneity Diagnostics "
        f"(Wooldridge Lead t = {sd['s1_t_lead'][0]:.1f} / {sd['s1_t_lead'][1]:.1f}; "
        f"AB2 Hansen J p = {sd['s1_p_ab2'][0]:.3f} / {sd['s1_p_ab2'][1]:.3f})"
    )
    ws1["A12"].font = SEC_FONT
    _style_hdr(ws1, 13, ["Estimator", "Coastal (MWh/yr)", "Forest (MWh/yr)", "F_dist", "Key Diagnostic", "Assessment"])
    v1 = sd["s1_variants"]
    s1_comp = [
        ("Arellano-Bond 2-Step Predet FD-GMM (Primary)", v1["ab2_predet_fd"][0], v1["ab2_predet_fd"][1], v1["ab2_predet_fd"][2],
         f"Hansen J={sd['s1_J_ab2'][0]:.2f}/{sd['s1_J_ab2'][1]:.2f} (p={sd['s1_p_ab2'][0]:.3f}/{sd['s1_p_ab2'][1]:.3f}); z={sd['s1_z_golden']:.2f}", "Consistent; handles post-outage derating feedback"),
        ("Arellano-Bover 2-Step FOD-GMM", v1["fod2_gmm"][0], v1["fod2_gmm"][1], v1["fod2_gmm"][2],
         f"FOD Hansen p={sd['s1_p_fod2'][0]:.3f}/{sd['s1_p_fod2'][1]:.3f}", "Forward orthogonal deviations check (agrees within 0.3%)"),
        ("Blundell-Bond 2-Step System GMM", v1["bb2_sys_gmm"][0], v1["bb2_sys_gmm"][1], v1["bb2_sys_gmm"][2],
         f"Sys-GMM Hansen p={sd['s1_p_bb2'][0]:.3f}/{sd['s1_p_bb2'][1]:.3f}", "Consistent system-GMM check"),
        ("Conservative Lag-2 FD-2SLS (X_{<=t-2})", v1["fd_2sls_xtm2"][0], v1["fd_2sls_xtm2"][1], v1["fd_2sls_xtm2"][2],
         "Valid even under contemporaneous endogeneity", "Robustness bound (inside band, certifies HOLD_BASELINE)"),
        ("Strictly Lagged FOD-2SLS (X_{<=t-1})", v1["fod_2sls_xtm1"][0], v1["fod_2sls_xtm1"][1], v1["fod_2sls_xtm1"][2],
         "Excludes contemporaneous X_t instrument", "Robustness bound (inside band, certifies HOLD_BASELINE)"),
        ("Dynamic-Y Predetermined-X AB-GMM", v1["dyn_y_predet_ab"][0], v1["dyn_y_predet_ab"][1], v1["dyn_y_predet_ab"][2],
         f"Estimated AR(1) rho={sd['s1_dyn_pred_rho'][0]:.3f}/{sd['s1_dyn_pred_rho'][1]:.3f}", "Confirms zero lagged-Y state dependence"),
        ("Textbook PanelOLS TWFE OLS (Rejected)", sc["s1_twfe"][0], sc["s1_twfe"][1], sc["s1_twfe"][2],
         f"R^2={sd['s1_r2_twfe'][0]:.3f}/{sd['s1_r2_twfe'][1]:.3f}; t={sd['s1_t_twfe'][0]:.1f}/{sd['s1_t_twfe'][1]:.1f}; z={sd['s1_z_twfe']:.1f}",
         f"Strict-exogeneity feedback inflation (+{sd['s1_twfe_bias_pct'][0]:.1f}%/+{sd['s1_twfe_bias_pct'][1]:.1f}%) -> MANDATE"),
        ("First-Differenced OLS (Rejected)", sc["s1_fd_ols"][0], sc["s1_fd_ols"][1], sc["s1_fd_ols"][2],
         f"Predet moment z={sd['s1_z_fd']:.1f}", "Amplifies feedback bias in differences -> MANDATE"),
        ("Dynamic-Y AB-GMM Strict-Exog X (Rejected)", sc["s1_dyn_exog"][0], sc["s1_dyn_exog"][1], sc["s1_dyn_exog"][2],
         f"Hansen J={sd['s1_J_dyn_exog'][0]:.1f}/{sd['s1_J_dyn_exog'][1]:.1f} (p<1e-90)", "Overidentification decisively rejects strict exogeneity of X"),
        ("Pooled OLS / RE GLS (Rejected)", sc["s1_pols"][0], sc["s1_pols"][1], sc["s1_pols"][2],
         f"RE GLS: {sc['s1_re_gls'][0]:,.1f} / {sc['s1_re_gls'][1]:,.1f}", "Correlated feeder baselines + feedback bias -> MANDATE"),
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
            elif c in (5, 6):
                cell.alignment = Alignment(horizontal="left", indent=1)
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
            elif c == 6:
                if isinstance(v, float):
                    cell.number_format = "0.00"; cell.alignment = Alignment(horizontal="right")
                else:
                    cell.alignment = Alignment(horizontal="left", indent=1)

    ws2["A12"] = f"Factor Rank Diagnostics (Bai-Ng IC_p2 & Empirical Marchenko-Pastur Upper Bulk Edge = {sd['s2_mp_edge']:.1f})"
    ws2["A12"].font = SEC_FONT
    _style_hdr(ws2, 13, ["Estimator", "m_ring", "m_hub", "m_DER", "Top Residual SV / IC_p2", "Assessment"])
    s2_comp = [
        ("Bai (2009) IFE Rank 3 (Primary)", sd["s2_variants"]["bai_ife_r3"][0], sd["s2_variants"]["bai_ife_r3"][1], sd["s2_variants"]["bai_ife_r3"][2],
         f"SV1={sd['s2_sv_golden_top3'][0]:.1f} | LM={sd['s2_pesaran_lm_golden']:.2f} | IC_p2(3)={sd['s2_ic_p2']['3']:.3f}", "Optimal Bai-Ng rank; isolates local substation-specific DER effect"),
        ("Bai IFE Rank 4 (Over-specified check)", sd["s2_variants"]["bai_ife_r4"][0], sd["s2_variants"]["bai_ife_r4"][1], sd["s2_variants"]["bai_ife_r4"][2],
         f"IC_p2(4)={sd['s2_ic_p2']['4']:.3f}", "Over-specified rank-4 stability check"),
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
        ("Pesaran CCEP Global (Rejected)", sd["s2_ccep_global"][0], sd["s2_ccep_global"][1], sd["s2_ccep_global"][2],
         f"County CCEP: {sd['s2_ccep_county'][0]:.3f}/{sd['s2_ccep_county'][1]:.3f} (m_DER={sd['s2_ccep_county'][2]:.4f})", "Zero-mean county factor loadings violate Pesaran rank condition"),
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
            elif c in (5, 6):
                cell.alignment = Alignment(horizontal="left", indent=1)
    ws2.freeze_panes = "A6"
    _autosize(ws2)

    # -------------------- TAB 3: 03 HV Corridor Burden --------------------
    ws3 = wb.create_sheet("03 HV Corridor Burden")
    ws3["A1"] = "110 kV Transmission Corridor Contingency Burden (320 Corridors x 48 Months 2022-2025)"
    ws3["A1"].font = TITLE_FONT
    ws3["A2"] = "Exact Joint Interaction-Weighted / Heterogeneous-Slope Fixed Effects (IWFE) over Corridor-Level 2028 Load Plan"
    ws3["A2"].font = SUB_FONT
    _style_hdr(ws3, 5, ["Corridor Class / Result", "Projected Burden", "Finite-Pop SE", "Super-Pop MG SE", "Mean Slope beta_i", "Total 2028 Delta_P / Notes"])

    s3_rows = [
        ("Coastal Trunk Corridors (COAST_TRUNK) T_trunk", g_ex["S3_Trunk_Corridor_Burden_MWh"], gse_ex["S3_Trunk_Corridor_Burden_MWh"], gse_ex["S3_Trunk_Corridor_Burden_MWh_super"], sd["s3_b_mean_trunk"], f"160 corridors; sum(Delta_P_i) = {m['s3_trunk_total_dP_mw']:.3f} MW"),
        ("Inland Loop Corridors (INLAND_LOOP) T_loop", g_ex["S3_Loop_Corridor_Burden_MWh"], gse_ex["S3_Loop_Corridor_Burden_MWh"], gse_ex["S3_Loop_Corridor_Burden_MWh_super"], sd["s3_b_mean_loop"], f"160 corridors; sum(Delta_P_i) = {m['s3_loop_total_dP_mw']:.3f} MW"),
        ("Total 2028 110 kV Corridor Burden (T_2028)", "=B6+B7", "=SQRT(C6^2+C7^2)", "=SQRT(D6^2+D7^2)", "", f"Live sum feeding 00 Adequacy Verdict; total Delta_P = {m['s3_total_dP_mw']:.3f} MW"),
    ]
    for r_idx, row in enumerate(s3_rows, 6):
        for c, v in enumerate(row, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 8 else BODY_FONT
            cell.border = TOT_BORDER if r_idx == 8 else BORDER
            if r_idx == 8:
                cell.fill = SUB_FILL
            if c == 2:
                cell.number_format = "#,##0.0"; cell.alignment = Alignment(horizontal="right")
            elif c in (3, 4):
                cell.number_format = "0.00"; cell.alignment = Alignment(horizontal="right")
            elif c == 5 and v != "":
                cell.number_format = "0.0000"; cell.alignment = Alignment(horizontal="right")
            elif c == 6:
                cell.alignment = Alignment(horizontal="left", indent=1)

    ws3["A11"] = (
        f"Estimator Sensitivity & Slope-Heterogeneity Diagnostics "
        f"(Swamy/Nested F = {sd['s3_F_hom'][0]:.1f} / {sd['s3_F_hom'][1]:.1f}; "
        f"GSU FE-vs-IWFE z_cond = {sd['s3_z_gsu_cond'][0]:.1f} / {sd['s3_z_gsu_cond'][1]:.1f})"
    )
    ws3["A11"].font = SEC_FONT
    _style_hdr(ws3, 12, ["Estimator", "T_trunk (MWh/yr)", "T_loop (MWh/yr)", "T_2028 (MWh/yr)", "Key Diagnostic", "Assessment"])
    v3 = sd["s3_variants"]
    s3_comp = [
        ("Exact Joint IWFE (Primary)", v3["iwfe_joint"][0], v3["iwfe_joint"][1], v3["iwfe_joint"][2],
         f"r(beta_i, log sd_L)={sd['s3_r_logsd'][0]:.3f}/{sd['s3_r_logsd'][1]:.3f}; max|r_obs|={sd['s3_max_abs_r_uncorr']:.4f}", "Consistent; sums each corridor's own beta_i * Delta_P_i"),
        ("Cross-Sectionally Demeaned Mean Group (CS-MG)", v3["mg_cs_dm"][0], v3["mg_cs_dm"][1], v3["mg_cs_dm"][2],
         f"Weighted CS-MG: {v3['mg_cs_weighted'][0]:.1f} / {v3['mg_cs_weighted'][1]:.1f}", "Consistent Pesaran-Smith MG (agrees within 1.5%)"),
        ("Swamy (1970) Random Coefficients GLS", v3["swamy_rc_gls"][0], v3["swamy_rc_gls"][1], v3["swamy_rc_gls"][2],
         "Optimal GLS weighting across corridor slopes", "Consistent random-coefficients check (agrees within 0.8%)"),
        ("Analytical MixedLM REML", v3["mixedlm_reml"][0], v3["mixedlm_reml"][1], v3["mixedlm_reml"][2],
         "Random intercept + random slope REML", "Consistent mixed-effects check"),
        ("Empirical Bayes BLUP Corridor Projection", v3["eb_blup"][0], v3["eb_blup"][1], v3["eb_blup"][2],
         "Shrinkage BLUP per corridor * Delta_P_i", "Consistent corridor-level shrinkage check"),
        ("Inverse-Load-Variance-Weighted FE (IVW-FE)", v3["ivw_fe_loadvar"][0], v3["ivw_fe_loadvar"][1], v3["ivw_fe_loadvar"][2],
         "Cancels Var(L_tilde_i) implicit TWFE weights", "Consistent weighted-FE check"),
        ("Textbook PanelOLS TWFE OLS (Rejected)", sc["s3_twfe"][0], sc["s3_twfe"][1], sc["s3_twfe"][2],
         f"R^2={sd['s3_r2_tw'][0]:.3f}/{sd['s3_r2_tw'][1]:.3f}; t={sd['s3_t_tw'][0]:.1f}/{sd['s3_t_tw'][1]:.1f}; GSU z={sd['s3_z_gsu_cond'][0]:.1f}", "Variance-weights high-volatility corridors (+57%/+58%) -> MANDATE"),
        ("Random-Intercept RE GLS (Rejected)", sc["s3_re_gls"][0], sc["s3_re_gls"][1], sc["s3_re_gls"][2],
         "Homogeneous slope + variance weighting", "Flips system verdict to MANDATE_EXPANSION"),
        ("Residual-Heteroskedastic WLS (Rejected)", sc["s3_wls"][0], sc["s3_wls"][1], sc["s3_wls"][2],
         "Weights by 1/Var(resid_i), not 1/Var(L_i)", "Leaves load-variance weighting intact -> MANDATE"),
        ("TWFE + L^2 / L*mean_L / L*length_km (Rejected)", sc["s3_l2"][0], sc["s3_l2"][1], sc["s3_l2"][2],
         f"L*mean_L={sc['s3_mL'][2]:.1f}; L*length={sc['s3_len'][2]:.1f}", "Observable interactions have |r|<0.03 with beta_i -> MANDATE"),
        ("Pooled OLS with Month FE (Rejected)", sc["s3_pols"][0], sc["s3_pols"][1], sc["s3_pols"][2],
         f"Corridor-FE F={sd['s3_F_fe'][0]:.1f}/{sd['s3_F_fe'][1]:.1f}", "Negatively correlated hardening collapses slope -> RELEASE_STANDBY"),
    ]
    for r_idx, row in enumerate(s3_comp, 13):
        for c, v in enumerate(row, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BOLD_FONT if r_idx == 13 else BODY_FONT
            cell.border = BORDER
            if c in (2, 3, 4):
                cell.number_format = "#,##0.0"; cell.alignment = Alignment(horizontal="right")
            elif c in (5, 6):
                cell.alignment = Alignment(horizontal="left", indent=1)
    ws3.freeze_panes = "A6"
    _autosize(ws3)

    # -------------------- TAB 4: 04 Conformation Ledger --------------------
    ws4 = wb.create_sheet("04 Conformation Ledger")
    ws4["A1"] = "Multi-Format Operational Archive Conformation & Control Totals"
    ws4["A1"].font = TITLE_FONT
    ws4["A2"] = "DMS-Legacy -> GridPulse v4 Cutover (2023-07-01), NDJSON Settlement, XML Corridor Register, and Exclusions"
    ws4["A2"].font = SUB_FONT
    _style_hdr(ws4, 4, ["Archive File", "Format", "Raw Records", "Conformed Records", "Conformation Rule Applied", "Scope Status"])

    ledger_rows = [
        ("bto_asset_registry.sqlite", "SQLite", cnt["feeders_total"] + cnt["substations_total"] + cnt["buses_total"] + cnt["corridors_total"],
         cnt["feeders_total"] + cnt["substations_total"] + cnt["buses_total"] + cnt["corridors_total"],
         "2,400 feeders, 160 substations, 96 buses, 320 corridors; 1-to-1 legacy ID crosswalk and kWh/kW divisor log", "Used"),
        ("feeder_annual_outages_2021_2025.csv", "CSV", cnt["feeder_annual_rows"], cnt["feeder_annual_rows"],
         f"{cnt['feeder_legacy_kwh_rows']:,} DMS-Legacy kWh/kW rows (2021-2022) /1,000; {cnt['feeder_gridpulse_mwh_rows']:,} GridPulse v4 MWh/MW rows", "Used"),
        ("county_winter_weather_2021_2025.tsv", "TSV", cnt["weather_tsv_rows"], cnt["weather_tsv_rows"],
         "Joined 1-to-1 on (feeder_id, calendar_year) across 2021-2025", "Used"),
        ("substation_weekly_der_outages_2022_2025.csv", "CSV", cnt["substation_weekly_rows"], cnt["substation_monthly_cells"],
         f"{cnt['substation_legacy_kwh_rows']:,} kWh rows /1,000; 4 calendar-aligned weeks rolled up to 160 x 48 balanced months", "Used"),
        ("der_inverter_reverse_flow_2022_2025.jsonl", "NDJSON", cnt["ndjson_total_lines"], cnt["ndjson_settled_cells"],
         f"Retained max(rev_seq) settled postings; {cnt['ndjson_superseded_provisional']:,} superseded provisional rev_seq=1 excluded", "Used"),
        ("grid_110kv_corridor_contingencies_2022_2025.csv", "CSV", cnt["corridor_monthly_rows"], cnt["corridor_monthly_rows"],
         f"{cnt['corridor_legacy_rows']:,} DMS-Legacy kWh/yr & kW rows (/1,000, CORR_OLD_*, EET->UTC); {cnt['corridor_gridpulse_rows']:,} GridPulse v4 rows", "Used"),
        ("grid_110kv_corridor_register.xml", "XML", cnt["corridors_total"], cnt["corridors_total"],
         f"Parsed {cnt['trunk_corridors']:,} COAST_TRUNK and {cnt['loop_corridors']:,} INLAND_LOOP corridors linked to 96 parent 110 kV buses", "Used"),
        ("bto_2028_adequacy_plan.xlsx", "XLSX", cnt["corridors_total"] + 10, cnt["corridors_total"] + 10,
         f"Filed 320 corridor Delta_P_i ({m['s3_total_dP_mw']:.3f} MW), DER targets, +7.05/+6.00 MW transfer plan, E_dist_ref, deadband", "Used"),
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
            elif c == 5:
                cell.alignment = Alignment(horizontal="left", indent=1)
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

    postprocess.own_mtimes(gdir, GOLDEN_EXPORT_MTIMES)

    zpath = os.path.join(task_dir, "golden.zip")
    postprocess.zip_folder(gdir, zpath, prefix="", zone="Europe/Vilnius")
    return gdir, zpath


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    gd, zp = build_goldens(tdir)
    print(f"Built {len(os.listdir(gd))} golden deliverables into {gd} and {zp}")
