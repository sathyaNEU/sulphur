#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 12): Build both golden deliverables in task6/golden/
strictly from task6/generator/figures.json:
  1. hgf_2027_backbone_designations.json
  2. hgf_2027_ring_reliability_model.xlsx (live Excel formulas, Alpine Slate corporate palette,
     embedded stacked bar chart, shared strings, normalized via postprocess.py)

Zero em dashes. Deterministic byte-identical rebuilds.
"""
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402
import world as WD  # noqa: E402

RINGS = WD.RINGS

# Alpine Slate corporate palette (golden-realism compliant, zero stock openpyxl blue)
SLATE = "1E2D3B"
GLACIER = "EBF1F5"
ZEBRA = "F6F9FB"
TOT_BG = "DCE7F0"
MAND_BG = "FCEAEA"
MAND_FG = "9E2A2B"
ROUT_BG = "E6F4EC"
ROUT_FG = "1B5E3A"
BORDER_C = "B6C4D0"
DARK_C = "1A2433"
MUTED_C = "4B5B6B"

F_TITLE = Font(name="Calibri", size=14, bold=True, color=SLATE)
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=DARK_C)
F_SUB = Font(name="Calibri", size=10, italic=True, color=MUTED_C)
F_SEC = Font(name="Calibri", size=11, bold=True, color=SLATE)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_DATA = Font(name="Calibri", size=10, color=DARK_C)
F_BOLD = Font(name="Calibri", size=10, bold=True, color=DARK_C)
F_MAND = Font(name="Calibri", size=10, bold=True, color=MAND_FG)
F_ROUT = Font(name="Calibri", size=10, bold=True, color=ROUT_FG)
F_NOTE = Font(name="Calibri", size=9.5, color=MUTED_C)

FILL_HDR = PatternFill("solid", fgColor=SLATE)
FILL_SUB = PatternFill("solid", fgColor=GLACIER)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_TOT = PatternFill("solid", fgColor=TOT_BG)
FILL_MAND = PatternFill("solid", fgColor=MAND_BG)
FILL_ROUT = PatternFill("solid", fgColor=ROUT_BG)

THIN_SIDE = Side(style="thin", color=BORDER_C)
MED_SLATE = Side(style="medium", color=SLATE)
DOUBLE_BOT = Side(style="double", color=SLATE)

B_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
B_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_SLATE, bottom=MED_SLATE)
B_TOT = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_BOT)

AL_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_RIGHT = Alignment(horizontal="right", vertical="center")
AL_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def call_sentence():
    return (
        "Designate LAU-02, BRN-03, and ZUR-05 for 2027 Mandatory Backbone Reinforcement and "
        "retain GEN-01, BAS-04, LUG-06, and STG-07 on Routine Maintenance under Charter "
        "HGF-SLA-2027, rejecting both the standard unadjusted modeling pipeline and the pooled "
        "or single-correction shortcuts that invert multiple regional rings."
    )


def style_header_row(ws, row_idx, headers):
    ws.row_dimensions[row_idx].height = 28
    for c_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=row_idx, column=c_idx, value=h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.border = B_HDR
        cell.alignment = AL_CENTER


def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def setup_sheet(ws, title, subtitle, freeze="A9"):
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws["A1"] = title
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 24
    ws["A2"] = subtitle
    ws["A2"].font = F_SUB
    ws.row_dimensions[2].height = 18
    ws.freeze_panes = freeze


def style_data_cell(cell, num_fmt=None, align=AL_RIGHT, bold=False, zebra=False):
    cell.font = F_BOLD if bold else F_DATA
    cell.border = B_CELL
    cell.alignment = align
    if num_fmt:
        cell.number_format = num_fmt
    if zebra:
        cell.fill = FILL_ZEBRA


def write_golden_json(fig):
    RG = fig["rings"]
    B = fig["bands"]
    payload = {
        "organization": WD.ORG,
        "charter_standard": WD.STANDARD_ID,
        "evaluation_as_of": WD.AS_OF,
        "approved_schedule_sheet": "APPROVED_2027",
        "statutory_basis": {
            "currency": "CHF",
            "annual_cost_unit": "CHF thousands per 100 route-km per year",
            "reinforcement_threshold_chf_k_per_100km": fig["threshold_chf_k"],
            "reinforcement_threshold_chf_per_100km": fig["threshold_chf"],
            "comparison_basis": "unrounded",
            "weight_s1_chf_k_per_weekly_outage_min": fig["w1_chf_k_per_wk_min"],
            "weight_s2_chf_k_per_weekly_fec_event": fig["w2_chf_k_per_wk_event"],
            "weight_s3_chf_k_per_annual_node_cost": fig["w3_chf_k_per_node_cost"],
        },
        "recommendation": call_sentence(),
        "network_summary": {
            "total_rings": fig["n_rings"],
            "total_route_km": fig["route_km_total"],
            "mandatory_backbone_reinforcement_count": fig["n_mandatory_rings"],
            "mandatory_backbone_reinforcement_rings": fig["call_answer_list"],
            "routine_maintenance_count": fig["n_routine_rings"],
            "routine_maintenance_rings": fig["routine_list"],
            "cartesian_combinations_tested": fig["cartesian_combos"],
            "cartesian_designation_flips": fig["cartesian_flips"],
            "worst_cartesian_margin_chf_k": fig["worst_cartesian_margin"],
            "worst_cartesian_margin_ring": fig["worst_cartesian_ring"],
        },
        "rings": [
            {
                "ring_code": g,
                "ring_name": RG[g]["ring_name"],
                "canton": RG[g]["canton"],
                "route_km": RG[g]["route_km"],
                "approved_2027_targets": {
                    "fixed_protection_capacity_tbps": RG[g]["x_2027"],
                    "sustained_drive_power_dbm": RG[g]["p_2027"],
                    "target_splice_alert_rate": RG[g]["p3_2027"],
                },
                "s1_weekly_outage_min_per_100km": RG[g]["s1_golden"],
                "s1_band_min_per_100km": B["step1"][g],
                "s2_weekly_fec_events_per_100km": RG[g]["s2_golden"],
                "s2_band_events_per_100km": B["step2"][g],
                "s3_annual_splice_cost_chf_k_per_node": RG[g]["s3_golden"],
                "s3_band_chf_k_per_node": B["step3"][g],
                "cost_s1_chf_k_per_100km": RG[g]["cost_s1_chf_k"],
                "cost_s2_chf_k_per_100km": RG[g]["cost_s2_chf_k"],
                "cost_s3_chf_k_per_100km": RG[g]["cost_s3_chf_k"],
                "total_reliability_cost_chf_k_per_100km": RG[g]["total_cost_chf_k"],
                "margin_vs_threshold_chf_k": RG[g]["signed_margin_chf_k"],
                "designation": RG[g]["designation"],
            }
            for g in RINGS
        ],
    }
    out_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_JSON)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return out_path


def build_executive_sheet(wb, fig):
    ws = wb.active
    ws.title = "Executive_Summary"
    setup_sheet(
        ws,
        "Helvetia Glasfaser AG - 2027 Regional Optical Backbone Reinforcement Designations",
        f"Charter {WD.STANDARD_ID} | Evaluation As-Of {WD.AS_OF} | Approved Schedule: APPROVED_2027 (CHF k / 100 route-km / yr)",
        freeze="A9",
    )

    ws.merge_cells("A3:L3")
    ws["A3"] = "Recommendation: " + call_sentence()
    ws["A3"].font = F_CALL
    ws["A3"].fill = FILL_SUB
    ws["A3"].alignment = AL_LEFT
    ws["A3"].border = B_CELL
    ws.row_dimensions[3].height = 34

    # Statutory parameters row (referenced live by formulas)
    ws["A5"] = "Charter Statutory Parameters (HGF-SLA-2027 Sec 1.3)"
    ws["A5"].font = F_SEC
    params = [
        ("A6", "S1 Weight (CHF k/min/wk)"), ("B6", fig["w1_chf_k_per_wk_min"]),
        ("C6", "S2 Weight (CHF k/evt/wk)"), ("D6", fig["w2_chf_k_per_wk_event"]),
        ("E6", "S3 Nodes / 100 km"), ("F6", fig["w3_chf_k_per_node_cost"]),
        ("G6", "Threshold (CHF k/100 km)"), ("H6", fig["threshold_chf_k"]),
    ]
    for lbl_ref, val in params:
        ws[lbl_ref] = val
    for c_i in range(1, 9):
        c = ws.cell(row=6, column=c_i)
        c.border = B_CELL
        if c_i % 2 == 1:
            c.font = F_BOLD
            c.fill = FILL_SUB
            c.alignment = AL_LEFT
        else:
            c.font = F_BOLD
            c.alignment = AL_RIGHT
            c.number_format = "0.00"
    ws.row_dimensions[6].height = 20

    headers = [
        "Ring Code", "Region", "Route km",
        "S1 Weekly Outage (min/100 km)", "S2 Weekly FEC Events (/100 km)",
        "S3 Splice Repair (CHF k/node/yr)",
        "S1 Cost (CHF k/100 km)", "S2 Cost (CHF k/100 km)", "S3 Cost (CHF k/100 km)",
        "Total Annual Cost (CHF k/100 km)", "Margin vs 240.0k (CHF k)",
        "2027 Charter Designation",
    ]
    style_header_row(ws, 8, headers)

    RG = fig["rings"]
    for idx, g in enumerate(RINGS):
        r = 9 + idx
        s_row = 6 + idx  # matching data rows on Step1, Step2, Step3 tabs
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 21

        ws.cell(row=r, column=1, value=g)
        style_data_cell(ws.cell(row=r, column=1), align=AL_CENTER, bold=True, zebra=zeb)
        ws.cell(row=r, column=2, value=f"{RG[g]['ring_name']} ({RG[g]['canton']})")
        style_data_cell(ws.cell(row=r, column=2), align=AL_LEFT, zebra=zeb)
        ws.cell(row=r, column=3, value=RG[g]["route_km"])
        style_data_cell(ws.cell(row=r, column=3), "#,##0", AL_RIGHT, zebra=zeb)

        # Cross-sheet live links to Step1, Step2, Step3 tabs
        ws.cell(row=r, column=4, value=f"='Step1_SLA_Outage_IV'!E{s_row}")
        style_data_cell(ws.cell(row=r, column=4), "#,##0.00", AL_RIGHT, zebra=zeb)
        ws.cell(row=r, column=5, value=f"='Step2_Thermal_Fatigue'!E{s_row}")
        style_data_cell(ws.cell(row=r, column=5), "#,##0.00", AL_RIGHT, zebra=zeb)
        ws.cell(row=r, column=6, value=f"='Step3_Splice_EIV'!E{s_row}")
        style_data_cell(ws.cell(row=r, column=6), "#,##0.00", AL_RIGHT, zebra=zeb)

        ws.cell(row=r, column=7, value=f"=$B$6*D{r}")
        style_data_cell(ws.cell(row=r, column=7), "#,##0.00", AL_RIGHT, zebra=zeb)
        ws.cell(row=r, column=8, value=f"=$D$6*E{r}")
        style_data_cell(ws.cell(row=r, column=8), "#,##0.00", AL_RIGHT, zebra=zeb)
        ws.cell(row=r, column=9, value=f"=$F$6*F{r}")
        style_data_cell(ws.cell(row=r, column=9), "#,##0.00", AL_RIGHT, zebra=zeb)

        ws.cell(row=r, column=10, value=f"=SUM(G{r}:I{r})")
        style_data_cell(ws.cell(row=r, column=10), "#,##0.00", AL_RIGHT, bold=True, zebra=zeb)
        ws.cell(row=r, column=11, value=f"=J{r}-$H$6")
        style_data_cell(ws.cell(row=r, column=11), "+#,##0.00;-#,##0.00;0.00", AL_RIGHT, zebra=zeb)

        desig_cell = ws.cell(
            row=r, column=12,
            value=f'=IF(J{r}>=$H$6,"Mandatory Backbone Reinforcement","Routine Maintenance")',
        )
        is_mand = RG[g]["designation"] == "Mandatory Backbone Reinforcement"
        desig_cell.font = F_MAND if is_mand else F_ROUT
        desig_cell.fill = FILL_MAND if is_mand else FILL_ROUT
        desig_cell.border = B_CELL
        desig_cell.alignment = AL_CENTER

    # Summary row 16
    r_tot = 16
    ws.row_dimensions[r_tot].height = 23
    ws.cell(row=r_tot, column=1, value="NETWORK")
    ws.cell(row=r_tot, column=2, value="7 Swiss Regional Rings (Equal-Ring Mean / Total km)")
    ws.cell(row=r_tot, column=3, value="=SUM(C9:C15)")
    ws.cell(row=r_tot, column=4, value="=AVERAGE(D9:D15)")
    ws.cell(row=r_tot, column=5, value="=AVERAGE(E9:E15)")
    ws.cell(row=r_tot, column=6, value="=AVERAGE(F9:F15)")
    ws.cell(row=r_tot, column=7, value="=AVERAGE(G9:G15)")
    ws.cell(row=r_tot, column=8, value="=AVERAGE(H9:H15)")
    ws.cell(row=r_tot, column=9, value="=AVERAGE(I9:I15)")
    ws.cell(row=r_tot, column=10, value="=AVERAGE(J9:J15)")
    ws.cell(row=r_tot, column=11, value="=AVERAGE(K9:K15)")
    ws.cell(row=r_tot, column=12, value='=COUNTIF(L9:L15,"Mandatory Backbone Reinforcement")&" Mandatory / "&COUNTIF(L9:L15,"Routine Maintenance")&" Routine"')
    for ci in range(1, 13):
        c = ws.cell(row=r_tot, column=ci)
        c.font = F_BOLD
        c.fill = FILL_TOT
        c.border = B_TOT
        if ci == 1 or ci == 12:
            c.alignment = AL_CENTER
        elif ci == 2:
            c.alignment = AL_LEFT
        else:
            c.alignment = AL_RIGHT
            c.number_format = "#,##0" if ci == 3 else ("+#,##0.00;-#,##0.00;0.00" if ci == 11 else "#,##0.00")

    # Notes block
    notes = [
        "Notes and Governance Basis:",
        "1. Statutory Weights (HGF-SLA-2027 Sec 1.3): S1 = CHF 12.50/min x 52 weeks (0.65 CHF k per weekly outage min/100 km); S2 = CHF 5.00/event x 52 weeks (0.26 CHF k per weekly FEC event/100 km); S3 = 10 statutory access nodes/100 km (10.0 CHF k per CHF k/node/yr).",
        "2. Unrounded Cut: Designations apply unrounded totals against CHF 240.0k per 100 route-km. Across all 1,728 Cartesian crosses (12 valid estimators per step), 0 rings flip designation (worst margin CHF 18.10k on STG-07).",
        "3. Scope and Exclusions: Evaluated on deduplicated 2024 to 2026 archives mapped via ring_code_crosswalk.csv and APPROVED_2027 schedules (excluding superseded DRAFT_2026). Cantonal power tariffs, fiber duct lease indices, and warehouse freight rates carry no Charter cost terms and are excluded.",
    ]
    for i, txt in enumerate(notes):
        rn = 18 + i
        ws.merge_cells(start_row=rn, start_column=1, end_row=rn, end_column=12)
        ws.cell(row=rn, column=1, value=txt).font = F_BOLD if i == 0 else F_NOTE
        ws.cell(row=rn, column=1).alignment = AL_LEFT
        ws.row_dimensions[rn].height = 18

    # Stacked Bar Chart comparing component costs across the 7 rings
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "LAU-02, BRN-03, and ZUR-05 exceed the CHF 240.0k / 100 km reinforcement threshold"
    chart.y_axis.title = "Annual Reliability Cost (CHF k / 100 route-km)"
    chart.x_axis.title = "Swiss Regional Optical Backbone Ring"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 300
    data_ref = Reference(ws, min_col=7, max_col=9, min_row=8, max_row=15)
    cats_ref = Reference(ws, min_col=1, min_row=9, max_row=15)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 23
    chart.height = 11
    chart_colors = ["1E2D3B", "3F6D8F", "B5543B"]
    for idx_s, s in enumerate(chart.series):
        s.graphicalProperties.solidFill = chart_colors[idx_s]
    ws.add_chart(chart, "A23")

    set_col_widths(ws, [12, 18, 11, 15, 15, 16, 14, 14, 14, 17, 15, 31])


def build_step1_sheet(wb, fig):
    ws = wb.create_sheet("Step1_SLA_Outage_IV")
    setup_sheet(
        ws,
        "Independent Step 1: 2027 Weekly SLA-Breach Protection-Switching Outage Minutes per 100 Route-km",
        "Per-ring 2SLS with quadratic weather/load controls on daily NOC depot transponder availability vs reactive-dispatch traps",
        freeze="A6",
    )
    headers = [
        "Ring Code", "Region", "2027 Fixed x", "First-Stage F",
        "Golden 2SLS (min/wk)", "Band Low", "Band High",
        "Slope beta_2SLS", "Biased beta_GAM", "Hansen J p-val",
        "Passive 2026 GAM R2", "Spline/GAM OLS Trap", "OLS + Z Trap",
        "Pooled 2SLS Trap", "Uncond. Wald Over-Corr.",
    ]
    style_header_row(ws, 5, headers)
    RG = fig["rings"]
    B1 = fig["bands"]["step1"]
    for idx, g in enumerate(RINGS):
        r = 6 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 20
        vals = [
            (g, None, AL_CENTER, True),
            (RG[g]["ring_name"], None, AL_LEFT, False),
            (RG[g]["x_2027"], "0.0", AL_RIGHT, False),
            (RG[g]["s1_first_stage_F"], "#,##0.0", AL_RIGHT, False),
            (RG[g]["s1_exact"], "#,##0.00", AL_RIGHT, True),
            (B1[g][0], "#,##0.00", AL_RIGHT, False),
            (B1[g][1], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s1_beta_2sls"], "0.000", AL_RIGHT, False),
            (RG[g]["s1_beta_gam"], "0.000", AL_RIGHT, False),
            (RG[g]["s1_hansen_p"], "0.000", AL_RIGHT, False),
            (RG[g]["s1_cv26_r2_gam"], "0.000", AL_RIGHT, False),
            (RG[g]["s1_rigorous"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s1_ols_with_Z"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s1_ofs"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s1_over"], "#,##0.00", AL_RIGHT, False),
        ]
        for ci, (val, nf, al, bld) in enumerate(vals, 1):
            ws.cell(row=r, column=ci, value=val)
            style_data_cell(ws.cell(row=r, column=ci), nf, al, bld, zeb)

    # 12 valid Step 1 estimators table
    ws["A15"] = "Step 1 Convergent Valid Estimator Family (12 per-ring IV / control-function specifications)"
    ws["A15"].font = F_SEC
    style_header_row(ws, 16, ["Estimator Specification"] + RINGS)
    lbls = fig["variant_labels"]["step1"]
    for idx, (vk, vmap) in enumerate(fig["variants_s1"].items()):
        r = 17 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 19
        ws.cell(row=r, column=1, value=lbls[vk])
        style_data_cell(ws.cell(row=r, column=1), align=AL_LEFT, bold=(idx == 0), zebra=zeb)
        for ci, g in enumerate(RINGS, 2):
            ws.cell(row=r, column=ci, value=vmap[g])
            style_data_cell(ws.cell(row=r, column=ci), "#,##0.00", AL_RIGHT, bold=(idx == 0), zebra=zeb)

    set_col_widths(ws, [44, 13, 12, 13, 15, 11, 11, 13, 13, 12, 14, 15, 13, 14, 16])


def build_step2_sheet(wb, fig):
    ws = wb.create_sheet("Step2_Thermal_Fatigue")
    setup_sheet(
        ws,
        "Independent Step 2: 2027 Steady-State Weekly DWDM Optical-Link FEC-Degradation Events per 100 Route-km",
        "Per-ring profiled geometric thermal-fatigue stock NLS vs ARX(1..3) observation-noise attenuation and short-lag traps",
        freeze="A6",
    )
    headers = [
        "Ring Code", "Region", "2027 Power (dBm)", "Fitted Decay rho_NLS",
        "Golden NLS (evt/wk)", "Band Low", "Band High",
        "Steady Slope beta_NLS", "ARX(1) phi", "ARX(1) Slope", "Koyck-IV F",
        "Static OLS Trap", "ARX(1) OLS Trap", "ARX(3) OLS Trap",
        "FDL(4) Trap", "Pooled Reservoir Trap",
    ]
    style_header_row(ws, 5, headers)
    RG = fig["rings"]
    B2 = fig["bands"]["step2"]
    for idx, g in enumerate(RINGS):
        r = 6 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 20
        vals = [
            (g, None, AL_CENTER, True),
            (RG[g]["ring_name"], None, AL_LEFT, False),
            (RG[g]["p_2027"], "0.0", AL_RIGHT, False),
            (RG[g]["s2_rho_nls"], "0.000", AL_RIGHT, False),
            (RG[g]["s2_exact"], "#,##0.00", AL_RIGHT, True),
            (B2[g][0], "#,##0.00", AL_RIGHT, False),
            (B2[g][1], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_beta_nls"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_phi_arx1"], "0.000", AL_RIGHT, False),
            (RG[g]["s2_beta_arx1"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_koyck_F"], "#,##0.0", AL_RIGHT, False),
            (RG[g]["s2_direct"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_rigorous"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_arx3"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_fdl4"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s2_ofs"], "#,##0.00", AL_RIGHT, False),
        ]
        for ci, (val, nf, al, bld) in enumerate(vals, 1):
            ws.cell(row=r, column=ci, value=val)
            style_data_cell(ws.cell(row=r, column=ci), nf, al, bld, zeb)

    ws["A15"] = "Step 2 Convergent Valid Estimator Family (12 per-ring state-space / Koyck / distributed-lag specifications)"
    ws["A15"].font = F_SEC
    style_header_row(ws, 16, ["Estimator Specification"] + RINGS)
    lbls = fig["variant_labels"]["step2"]
    for idx, (vk, vmap) in enumerate(fig["variants_s2"].items()):
        r = 17 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 19
        ws.cell(row=r, column=1, value=lbls[vk])
        style_data_cell(ws.cell(row=r, column=1), align=AL_LEFT, bold=(idx == 0), zebra=zeb)
        for ci, g in enumerate(RINGS, 2):
            ws.cell(row=r, column=ci, value=vmap[g])
            style_data_cell(ws.cell(row=r, column=ci), "#,##0.00", AL_RIGHT, bold=(idx == 0), zebra=zeb)

    set_col_widths(ws, [46, 13, 13, 14, 15, 11, 11, 14, 11, 12, 11, 13, 13, 13, 12, 16])


def build_step3_sheet(wb, fig):
    ws = wb.create_sheet("Step3_Splice_EIV")
    setup_sheet(
        ws,
        "Independent Step 3: 2027 Annual Access-Node Emergency Splice-Closure Repair Cost (CHF k / node / yr)",
        "Per-ring method-of-moments binomial errors-in-variables deattenuation vs check-weighted WLS and global-lambda traps",
        freeze="A6",
    )
    headers = [
        "Ring Code", "Region", "2027 Target p", "Mean OTDR Checks n",
        "Golden MoM EIV (CHF k)", "Band Low", "Band High",
        "Ring Reliability lam", "Odd/Even Split Corr", "Slope beta_MoM",
        "Attenuated beta_WLS", "WLS t-stat", "Raw OLS Trap",
        "n-Weighted WLS Trap", "Huber-WLS Trap", "Global EIV Trap",
    ]
    style_header_row(ws, 5, headers)
    RG = fig["rings"]
    B3 = fig["bands"]["step3"]
    for idx, g in enumerate(RINGS):
        r = 6 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 20
        vals = [
            (g, None, AL_CENTER, True),
            (RG[g]["ring_name"], None, AL_LEFT, False),
            (RG[g]["p3_2027"], "0.00", AL_RIGHT, False),
            (RG[g]["s3_mean_n_checks"], "0.0", AL_RIGHT, False),
            (RG[g]["s3_exact"], "#,##0.00", AL_RIGHT, True),
            (B3[g][0], "#,##0.00", AL_RIGHT, False),
            (B3[g][1], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s3_lam_ring"], "0.000", AL_RIGHT, False),
            (RG[g]["s3_corr_odd_even"], "0.000", AL_RIGHT, False),
            (RG[g]["s3_beta_mom"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s3_beta_wls"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s3_t_wls"], "0.0", AL_RIGHT, False),
            (RG[g]["s3_direct"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s3_rigorous"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s3_huber_wls"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["s3_ofs"], "#,##0.00", AL_RIGHT, False),
        ]
        for ci, (val, nf, al, bld) in enumerate(vals, 1):
            ws.cell(row=r, column=ci, value=val)
            style_data_cell(ws.cell(row=r, column=ci), nf, al, bld, zeb)

    ws["A15"] = "Step 3 Convergent Valid Estimator Family (12 per-ring binomial EIV / marginal MLE / IV / EB / SIMEX specifications)"
    ws["A15"].font = F_SEC
    style_header_row(ws, 16, ["Estimator Specification"] + RINGS)
    lbls = fig["variant_labels"]["step3"]
    for idx, (vk, vmap) in enumerate(fig["variants_s3"].items()):
        r = 17 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 19
        ws.cell(row=r, column=1, value=lbls[vk])
        style_data_cell(ws.cell(row=r, column=1), align=AL_LEFT, bold=(idx == 0), zebra=zeb)
        for ci, g in enumerate(RINGS, 2):
            ws.cell(row=r, column=ci, value=vmap[g])
            style_data_cell(ws.cell(row=r, column=ci), "#,##0.00", AL_RIGHT, bold=(idx == 0), zebra=zeb)

    set_col_widths(ws, [48, 13, 12, 14, 15, 11, 11, 14, 14, 12, 14, 11, 12, 15, 13, 13])


def build_verification_sheet(wb, fig):
    ws = wb.create_sheet("Verification_2026")
    setup_sheet(
        ws,
        "Chronological 2024 to 2025 -> 2026 Native-Unit Verification Suite",
        "Fitted strictly on 2024 to 2025 archives and scored on observable 2026 operational records (zero 2027 target leakage)",
        freeze="A6",
    )
    FAL = fig["falsification"]
    headers = [
        "Verification Check", "Golden Basis", "Pooled / Global Shortcut",
        "Rigorous Standard Shortcut", "Direct Raw Shortcut", "Upgraded Trap Alternative",
        "Why Standard Diagnostics Mislead",
    ]
    style_header_row(ws, 5, headers)
    rows = [
        (
            "F1: 2026 Depot-Readiness Reduced-Form Slope RMSE (min/wk per unit)",
            FAL["f1_golden"], FAL["f1_pooled_2sls"], FAL["f1_gam_ols"],
            FAL["f1_direct"], FAL["f1_ols_with_Z"],
            f"Passive 2026 CV favours GAM OLS (RMSE {FAL['cv26_s1_rmse_gam']:.3f}, R2 {FAL['cv26_s1_r2_gam']:.3f}) over 2SLS ({FAL['cv26_s1_rmse_2sls']:.3f}) because U co-moves with X.",
        ),
        (
            "F2: 2026 Open-Loop 60-Day Block Average BER RMSE (events/wk)",
            FAL["f2_golden"], FAL["f2_pooled"], FAL["f2_arx1"],
            FAL["f2_static"], FAL["f2_arx2"],
            f"Teacher-forced 1-step 2026 CV makes ARX(3) ({FAL['cv26_s2_1step_arx3']:.2f}) look close to NLS ({FAL['cv26_s2_1step_nls']:.2f}); open-loop 60-day blocks expose ARX collapse.",
        ),
        (
            "F3: 2026 Feeder-District Aggregated Splice Cost RMSE (CHF k/node/yr)",
            FAL["f3_golden"], FAL["f3_global_eiv"], FAL["f3_wls"],
            FAL["f3_direct"], FAL["f3_huber_wls"],
            f"Node-level WLS shows min t = {FAL['s3_wls_min_t']:.1f} and mean R2 = {FAL['s3_wls_mean_r2']:.3f}, masking ring-varying binomial attenuation (global lam {fig['s3_lam_global']:.3f}).",
        ),
        (
            "Composite Normalized Verification Error Ratio (Golden = 1.00)",
            FAL["composite_golden"], FAL["composite_pooled"], FAL["composite_rigorous"],
            FAL["composite_direct"], FAL["composite_comb_b"],
            "Every shortcut family produces 6.4x to 12.8x higher chronological 2026 verification error than the golden basis.",
        ),
    ]
    for idx, row_v in enumerate(rows):
        r = 6 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 34
        for ci, val in enumerate(row_v, 1):
            ws.cell(row=r, column=ci, value=val)
            nf = "0.000" if idx == 2 and 2 <= ci <= 6 else ("0.00" if 2 <= ci <= 6 else None)
            al = AL_LEFT if ci in (1, 7) else AL_RIGHT
            style_data_cell(ws.cell(row=r, column=ci), nf, al, bold=(idx == 3 or ci == 2), zebra=zeb)

    # Archive Conformance Control Counts
    C = fig["cleaning"]
    ws["A12"] = "Archive Conformance Control Totals (HGF-SLA-2027 Sec 1.2)"
    ws["A12"].font = F_SEC
    style_header_row(ws, 13, ["Archive File", "Raw Rows", "Exact Dups Dropped", "Q1-2024 Legacy Codes Mapped", "Clean Rows Retained", "Grain / Notes"])
    clean_rows = [
        (WD.FILES["sla_shifts"], C["sla_raw_rows"], C["sla_dups_dropped"], C["sla_legacy_remapped"], C["sla_clean_rows"], "8-hour shifts (1,096 days x 3 shifts x 7 rings)"),
        (WD.FILES["depot_avail"], C["depot_rows"], 0, C["depot_legacy_remapped"], C["depot_rows"], "Daily NOC depot readiness (1,096 days x 7 rings)"),
        (WD.FILES["amp_ber"], C["amp_raw_rows"], C["amp_dups_dropped"], C["amp_legacy_remapped"], C["amp_clean_rows"], "Daily optical-amplifier telemetry (1,096 days x 7 rings)"),
        (WD.FILES["otdr_checks"], C["otdr_raw_rows"], C["otdr_dups_dropped"], C["otdr_legacy_remapped"], C["otdr_clean_rows"], "Individual field OTDR checks across 8,960 access nodes"),
        (WD.FILES["node_repairs"], C["repair_rows"], 0, 0, C["repair_rows"], "Annual node emergency repair ledger (8,960 nodes x 3 yr)"),
    ]
    for idx, cr in enumerate(clean_rows):
        r = 14 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 20
        for ci, val in enumerate(cr, 1):
            ws.cell(row=r, column=ci, value=val)
            style_data_cell(
                ws.cell(row=r, column=ci),
                "#,##0" if 2 <= ci <= 5 else None,
                AL_LEFT if ci in (1, 6) else AL_RIGHT,
                zebra=zeb,
            )

    set_col_widths(ws, [42, 15, 16, 17, 15, 17, 56])


def build_sensitivity_sheet(wb, fig):
    ws = wb.create_sheet("Sensitivity_and_Rivals")
    setup_sheet(
        ws,
        "1,728-Combination Cartesian Stability Audit and Superseded Schedule Comparison",
        "Every combination of 12 valid estimators per step (12 x 12 x 12 = 1,728 crosses) preserves all seven ring designations with 0 flips",
        freeze="A6",
    )
    headers = [
        "Ring Code", "Region", "Golden Total (CHF k)", "Threshold Margin (CHF k)",
        "1,728-Cross Min", "1,728-Cross Max", "Max Dev from Golden",
        "1,728-Cross Half-Spread", "Margin / Max Dev", "Margin / Half-Spread",
        "Superseded DRAFT_2026", "Cartesian Flips",
    ]
    style_header_row(ws, 5, headers)
    RG = fig["rings"]
    draft_t = fig["routes"]["draft_2026_schedule"]["totals"]
    for idx, g in enumerate(RINGS):
        r = 6 + idx
        zeb = (idx % 2 == 1)
        ws.row_dimensions[r].height = 20
        vals = [
            (g, None, AL_CENTER, True),
            (RG[g]["ring_name"], None, AL_LEFT, False),
            (RG[g]["total_cost_chf_k"], "#,##0.00", AL_RIGHT, True),
            (RG[g]["abs_margin_chf_k"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["cart_min_chf_k"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["cart_max_chf_k"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["cart_max_dev_chf_k"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["cart_half_spread_chf_k"], "#,##0.00", AL_RIGHT, False),
            (RG[g]["cart_margin_ratio_maxdev"], "0.00\"x\"", AL_RIGHT, False),
            (RG[g]["cart_margin_ratio_halfsp"], "0.00\"x\"", AL_RIGHT, False),
            (draft_t[g], "#,##0.00", AL_RIGHT, False),
            (0, "#,##0", AL_CENTER, True),
        ]
        for ci, (val, nf, al, bld) in enumerate(vals, 1):
            ws.cell(row=r, column=ci, value=val)
            style_data_cell(ws.cell(row=r, column=ci), nf, al, bld, zeb)

    notes = [
        f"Worst Cartesian Margin Across All 1,728 Combinations: CHF {fig['worst_cartesian_margin']:.2f}k on {fig['worst_cartesian_ring']} ({fig['worst_cartesian_combo_label']}).",
        f"Thinnest Absolute Golden Margin: CHF {fig['thinnest_abs_margin_chf_k']:.2f}k on {fig['thinnest_abs_margin_ring']}. Nearest Margin / Max-Deviation Ratio: {fig['nearest_margin_ratio_maxdev']:.2f}x on {fig['nearest_margin_ratio_maxdev_ring']} (Half-Spread Ratio: {fig['nearest_margin_ratio_halfsp']:.2f}x on {fig['nearest_margin_ratio_halfsp_ring']}).",
        f"Superseded DRAFT_2026 Schedule Check (excluded by HGF-SLA-2027 Sec 1.2): {fig['routes']['draft_2026_schedule']['call']}.",
        "Excluded Non-Charter Files: alpine_transit_power_tariffs_2024_2026.csv, cantonal_duct_lease_index_2024_2026.csv, and spare_optics_warehouse_freight_2024_2026.xlsx carry utility, duct-lease, and courier rates with no Charter reliability-cost terms.",
    ]
    for i, txt in enumerate(notes):
        rn = 15 + i
        ws.merge_cells(start_row=rn, start_column=1, end_row=rn, end_column=12)
        ws.cell(row=rn, column=1, value=txt).font = F_NOTE
        ws.cell(row=rn, column=1).alignment = AL_LEFT
        ws.row_dimensions[rn].height = 20

    set_col_widths(ws, [12, 14, 16, 17, 14, 14, 15, 17, 14, 16, 17, 12])


def build_routes_sheet(wb, fig):
    ws = wb.create_sheet("Routes_Comparison")
    setup_sheet(
        ws,
        "Comparison of Golden Basis Against Hurried, Single-Drop, Pooled, and Frontier Trap Routes",
        "Composite annual reliability costs (CHF k / 100 route-km) and resulting Mandatory Backbone Reinforcement sets",
        freeze="A6",
    )
    headers = ["Analytical Route"] + RINGS + ["Mandatory Count", "Mandatory Ring Set", "Matches Golden"]
    style_header_row(ws, 5, headers)

    route_rows = [
        ("golden", "Golden Basis (2SLS Quad + Profiled NLS + MoM EIV)"),
        ("direct", "Direct Raw Route (Bivariate OLS + Static OLS + Raw OLS)"),
        ("rigorous", "Rigorous Standard Route (GAM OLS + ARX(1) + n-Weighted WLS)"),
        ("drop_S1", "Drop Step 1 Alone (GAM OLS on S1, Golden S2 & S3)"),
        ("drop_S2", "Drop Step 2 Alone (ARX(1) on S2, Golden S1 & S3)"),
        ("drop_S3", "Drop Step 3 Alone (n-Weighted WLS on S3, Golden S1 & S2)"),
        ("drop_S1_S2", "Drop Steps 1 and 2 (GAM OLS + ARX(1), Golden S3)"),
        ("drop_S1_S3", "Drop Steps 1 and 3 (GAM OLS + n-WLS, Golden S2)"),
        ("drop_S2_S3", "Drop Steps 2 and 3 (ARX(1) + n-WLS, Golden S1)"),
        ("ofs_S1", "Step 1 One-Fact Shortcut (Ring-Pooled 2SLS, Golden S2 & S3)"),
        ("ofs_S2", "Step 2 One-Fact Shortcut (Pooled Reservoir, Golden S1 & S3)"),
        ("ofs_S3", "Step 3 One-Fact Shortcut (Global Reliability EIV, Golden S1 & S2)"),
        ("over_S1", "Step 1 Over-Correction (Unconditional Wald IV, Golden S2 & S3)"),
        ("over_S2", "Step 2 Over-Correction (Permanent Fatigue Extrapolation, Golden S1 & S3)"),
        ("over_S3", "Step 3 Over-Correction (Worst-Ring EIV Scaling, Golden S1 & S2)"),
        ("frontier_comb_b", "Frontier Trap B (OLS+Z + ARX(2) + Huber-WLS)"),
        ("frontier_comb_c", "Frontier Trap C (Pooled 2SLS + ARX(3) + Ridge-WLS)"),
        ("s2_arx3_only", "Step 2 ARX(3) Alone (Golden S1 & S3)"),
        ("s2_fdl4_only", "Step 2 Short FDL(4) Alone (Golden S1 & S3)"),
        ("calibrated", "Calibrated Subsample Route (Calm Weather + 2026 ARX(2) + 2026 WLS)"),
        ("cutoff", "High-Threshold Subsample Route (z1>0 + Extreme P + High-n WLS)"),
        ("generous", "Generous Over-Correction Route (All Three Over-Corrected)"),
        ("hedge", "Hedged Blend Route (70% Rigorous + 30% Pooled)"),
    ]
    RT = fig["routes"]
    for idx, (rk, rlbl) in enumerate(route_rows):
        r = 6 + idx
        zeb = (idx % 2 == 1)
        rt = RT[rk]
        ws.row_dimensions[r].height = 20
        ws.cell(row=r, column=1, value=rlbl)
        style_data_cell(ws.cell(row=r, column=1), align=AL_LEFT, bold=(rk == "golden"), zebra=zeb)
        for ci, g in enumerate(RINGS, 2):
            ws.cell(row=r, column=ci, value=rt["totals"][g])
            style_data_cell(ws.cell(row=r, column=ci), "#,##0.00", AL_RIGHT, bold=(rk == "golden"), zebra=zeb)
        ws.cell(row=r, column=9, value=rt["n_mandatory"])
        style_data_cell(ws.cell(row=r, column=9), "#,##0", AL_CENTER, bold=(rk == "golden"), zebra=zeb)
        ws.cell(row=r, column=10, value=", ".join(rt["mandatory"]) if rt["mandatory"] else "None")
        style_data_cell(ws.cell(row=r, column=10), align=AL_LEFT, bold=(rk == "golden"), zebra=zeb)
        mc = ws.cell(row=r, column=11, value="YES" if rt["matches_golden"] else "NO")
        mc.font = F_ROUT if rt["matches_golden"] else F_MAND
        mc.fill = FILL_ROUT if rt["matches_golden"] else FILL_MAND
        mc.border = B_CELL
        mc.alignment = AL_CENTER

    set_col_widths(ws, [50, 10, 10, 10, 10, 10, 10, 10, 13, 28, 14])


def write_golden_xlsx(fig):
    wb = Workbook()
    build_executive_sheet(wb, fig)
    build_step1_sheet(wb, fig)
    build_step2_sheet(wb, fig)
    build_step3_sheet(wb, fig)
    build_verification_sheet(wb, fig)
    build_sensitivity_sheet(wb, fig)
    build_routes_sheet(wb, fig)

    out_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_XLSX)
    wb.save(out_path)
    name, creator, last_by, created, modified = WD.GOLDEN_XLSX_STAMP
    postprocess.normalize_ooxml(
        out_path,
        creator,
        last_by,
        created,
        modified,
        excel=True,
        company=WD.ORG,
    )
    return out_path


def main():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    p_json = write_golden_json(fig)
    p_xlsx = write_golden_xlsx(fig)
    postprocess.own_mtimes(GOLDEN_DIR, WD.GOLDEN_EXPORTED)
    print(f"Golden JSON written: {p_json} ({os.path.getsize(p_json):,} bytes)")
    print(f"Golden XLSX written: {p_xlsx} ({os.path.getsize(p_xlsx):,} bytes)")


if __name__ == "__main__":
    main()
