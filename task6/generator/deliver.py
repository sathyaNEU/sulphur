#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 13): Generate golden deliverables under task6/golden/
from task6/generator/figures.json:
  1. boreal_2027_wave1_schedule.json (stamped after AS_OF)
  2. boreal_2027_terminal_risk_model.xlsx (8-sheet formula-driven workbook + chart, postprocessed)
"""
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

TERMINALS = WD.TERMINALS


def _load_figures():
    with open(FIG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _recommendation_sentence(fig):
    w1_txt = ", ".join(f"{g} {WD.TERMINAL_META[g]['name']}" for g in fig["wave1_ordered"])
    w2_txt = ", ".join(f"{g} {WD.TERMINAL_META[g]['name']}" for g in fig["wave2_ordered"])
    return (
        f"Sequence {w1_txt} into 2027 Wave-1 modernization under Standard {WD.STANDARD_ID}, "
        f"deferring {w2_txt} to 2028 Wave 2."
    )


def write_golden_json(fig):
    order = fig["wave1_ordered"] + fig["wave2_ordered"]
    T = fig["terminals"]
    cum_w = 0
    rows = []
    for g in order:
        rec = T[g]
        in_w1 = g in fig["wave1_ordered"]
        if in_w1:
            cum_w += rec["crew_weeks"]
        rows.append({
            "rank_2027": rec["rank_2027"],
            "terminal_code": g,
            "terminal_name": rec["terminal_name"],
            "province": rec["province"],
            "freight_corridor": rec["corridor"],
            "crew_weeks_required": rec["crew_weeks"],
            "wave1_cumulative_crew_weeks": cum_w if in_w1 else None,
            "wave_assignment_2027": rec["wave_2027"],
            "expected_2027_day0_priority_penalty_cad_k_per_1k_lifts": rec["s1_golden"],
            "day0_priority_penalty_band_cad_k": rec["s1_band"],
            "expected_2027_crane_rehandle_overrun_hrs_per_1k_lifts": rec["s2_golden"],
            "crane_rehandle_overrun_band_hrs": rec["s2_band"],
            "expected_2027_diverted_gate_teu_per_1k_lifts": rec["s3_golden"],
            "diverted_gate_teu_band": rec["s3_band"],
            "statutory_exposure_components_cad_k_per_1k_lifts": {
                "day0_priority_lane_penalty_1_00x": rec["comp1_cad_k"],
                "yard_crane_rehandle_overrun_0_45x": rec["comp2_cad_k"],
                "gate_surcharge_teu_diversion_0_25x": rec["comp3_cad_k"],
            },
            "composite_2027_operational_exposure_cad_k_per_1k_lifts": rec["total_exposure_cad_k"],
        })

    payload = {
        "organization": WD.ORG,
        "standard": WD.STANDARD_ID,
        "as_of_date": WD.AS_OF,
        "primary_recommendation": _recommendation_sentence(fig),
        "wave1_capacity_summary": {
            "national_cap_crew_weeks": fig["wave1_cap_crew_weeks"],
            "wave1_crew_weeks_utilized": fig["wave1_crew_weeks_used"],
            "wave1_crew_weeks_remaining": fig["wave1_crew_weeks_slack"],
            "wave1_terminals_ordered": fig["wave1_ordered"],
            "wave2_terminals_ordered": fig["wave2_ordered"],
            "rank3_to_rank4_exposure_gap_cad_k": fig["golden_gap34_cad_k"],
            "cartesian_valid_variants_tested": fig["cartesian_combos"],
            "cartesian_wave1_flips": fig["cartesian_flips"],
            "worst_cartesian_gap_cad_k": fig["worst_cartesian_margin"],
        },
        "statutory_exposure_weights": {
            "day0_priority_lane_penalty_weight": WD.W1,
            "crane_rehandle_overrun_cad_k_per_hr": WD.W2,
            "diverted_gate_teu_cad_k_per_teu": WD.W3,
        },
        "terminals": rows,
        "chronological_2026_verification": {
            "f1_day0_cohort_penalty_rmse_cad_k": {
                "fitted_model": fig["falsification"]["f1_golden"],
                "static_final_lane_tlearner": fig["falsification"]["f1_rigorous_tlearner"],
                "static_final_lane_ipw": fig["falsification"]["f1_static_ipw"],
                "pooled_slope_td_hazard": fig["falsification"]["f1_pooled_td"],
            },
            "f2_outer_tail_compression_turnaround_rmse_hrs": {
                "fitted_model": fig["falsification"]["f2_golden"],
                "historical_class_mix_reweight": fig["falsification"]["f2_rigorous_clsmix"],
                "additive_linear_compression": fig["falsification"]["f2_additive_lin"],
                "class_pooled_quadratic_compression": fig["falsification"]["f2_pooled_quad"],
            },
            "f3_late_2026_simultaneous_surcharge_teu_rmse": {
                "fitted_model": fig["falsification"]["f3_golden"],
                "own_price_quad_controls": fig["falsification"]["f3_rigorous_ownquad"],
                "direct_own_price_log_log": fig["falsification"]["f3_direct_own"],
                "pooled_cross_window_elasticity": fig["falsification"]["f3_pooled_cross"],
            },
            "composite_normalized_rmse_ratio_vs_fitted": {
                "fitted_model": 1.0,
                "rigorous_standard_defaults": fig["falsification"]["comp_rigorous"],
                "direct_raw_defaults": fig["falsification"]["comp_direct"],
                "pooled_one_step_adjustments": fig["falsification"]["comp_pooled"],
            },
        },
        "sensitivity_summary": {
            "draft_2026_superseded_wave1": fig["routes"]["draft_2026"]["wave1_ordered"],
            "drop_step1_static_tlearner_wave1": fig["routes"]["drop_S1"]["wave1_ordered"],
            "drop_step2_class_mix_reweight_wave1": fig["routes"]["drop_S2"]["wave1_ordered"],
            "drop_step3_own_price_wave1": fig["routes"]["drop_S3"]["wave1_ordered"],
        },
    }

    out_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["json"])
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    ts = WD.GOLDEN_STAMPS[WD.GOLDEN_FILES["json"]].timestamp()
    os.utime(out_path, (ts, ts))
    return out_path


def write_golden_xlsx(fig):
    wb = openpyxl.Workbook()
    T = fig["terminals"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    order = fig["wave1_ordered"] + fig["wave2_ordered"]

    # Clean institutional slate-navy palette (distinct from library default blue)
    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="D9E4EE")
    w1_fill = PatternFill("solid", fgColor="E9F4EA")
    w2_fill = PatternFill("solid", fgColor="F5F6F8")
    banner_fill = PatternFill("solid", fgColor="EDF3F8")

    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=13, bold=True, color="1B365D")
    sub_font = Font(name="Calibri", size=10, bold=True, color="1B365D")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1A1A1A")
    body_font = Font(name="Calibri", size=10, color="1A1A1A")
    thin = Side(style="thin", color="C5CFD9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_table(ws, hdr_row, max_row, max_col, num_fmts=None):
        num_fmts = num_fmts or {}
        for col_i in range(1, max_col + 1):
            cell = ws.cell(hdr_row, col_i)
            cell.fill = navy_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
        ws.row_dimensions[hdr_row].height = 26
        for r_i in range(hdr_row + 1, max_row + 1):
            for c_i in range(1, max_col + 1):
                cell = ws.cell(r_i, c_i)
                if not cell.font or cell.font.name != "Calibri":
                    cell.font = body_font
                cell.border = border
                if c_i in num_fmts:
                    cell.number_format = num_fmts[c_i]
        ws.freeze_panes = ws.cell(hdr_row + 1, 1).coordinate
        for col in ws.columns:
            letter = col[0].column_letter
            mx = 10
            for cell in col:
                if cell.row < hdr_row:
                    continue
                v = str(cell.value or "")
                if v.startswith("="):
                    v = "123456.78"
                mx = max(mx, min(len(v), 36))
            ws.column_dimensions[letter].width = min(max(mx + 3, 12), 38)

    # ------------------------------------------------------------------
    # Sheet 1: 01 Exposure Schedule (build data first so 00 links to it)
    # ------------------------------------------------------------------
    ws_dec = wb.active
    ws_dec.title = "00 Wave-1 Decision"
    ws_sch = wb.create_sheet("01 Exposure Schedule")

    ws_sch["A1"] = "Boreal Intermodal Freight Corp. - 2027 Operational Exposure & Wave-1 Schedule (BIF-OPS-2027)"
    ws_sch["A1"].font = title_font
    ws_sch["A3"] = "Wave-1 Cap (Crew-Weeks)"
    ws_sch["B3"] = WD.WAVE1_CAP_WEEKS
    ws_sch["C3"] = "W1 (CAD k/CAD k)"
    ws_sch["D3"] = WD.W1
    ws_sch["E3"] = "W2 (CAD k/hr)"
    ws_sch["F3"] = WD.W2
    ws_sch["G3"] = "W3 (CAD k/TEU)"
    ws_sch["H3"] = WD.W3
    for col_l in ("A", "C", "E", "G"):
        ws_sch[f"{col_l}3"].font = sub_font
        ws_sch[f"{col_l}3"].fill = sub_fill
    for col_l in ("B", "D", "F", "H"):
        ws_sch[f"{col_l}3"].font = bold_font

    sch_hdrs = [
        "Rank", "Terminal", "Location", "Crew-Weeks",
        "S1: Day-0 Priority Penalty (CAD k/1k)", "S2: Crane Overrun (hrs/1k)", "S3: Diverted Gate TEUs (/1k)",
        "S1 Exposure (CAD k)", "S2 Exposure (CAD k)", "S3 Exposure (CAD k)",
        "Total Exposure E_g (CAD k/1k)", "Cum. Crew-Weeks", "2027 Wave Assignment",
    ]
    for ci, h in enumerate(sch_hdrs, 1):
        ws_sch.cell(5, ci, h)

    for idx, g in enumerate(order, start=6):
        rec = T[g]
        ws_sch.cell(idx, 1, idx - 5)
        ws_sch.cell(idx, 2, g)
        ws_sch.cell(idx, 3, f"{rec['terminal_name']}, {rec['province']}")
        ws_sch.cell(idx, 4, rec["crew_weeks"])
        ws_sch.cell(idx, 5, rec["s1_golden"])
        ws_sch.cell(idx, 6, rec["s2_golden"])
        ws_sch.cell(idx, 7, rec["s3_golden"])
        ws_sch.cell(idx, 8, f"=E{idx}*$D$3")
        ws_sch.cell(idx, 9, f"=F{idx}*$F$3")
        ws_sch.cell(idx, 10, f"=G{idx}*$H$3")
        ws_sch.cell(idx, 11, f"=SUM(H{idx}:J{idx})")
        ws_sch.cell(idx, 12, f"=SUM($D$6:D{idx})")
        ws_sch.cell(idx, 13, f'=IF(L{idx}<=$B$3,"Wave 1 (2027)","Wave 2 (2028)")')
        fill = w1_fill if g in fig["wave1_ordered"] else w2_fill
        for ci in range(1, 14):
            ws_sch.cell(idx, ci).fill = fill

    # Summary rows
    ws_sch.cell(13, 2, "Wave-1 Total")
    ws_sch.cell(13, 4, '=SUMIF(M6:M12,"Wave 1 (2027)",D6:D12)')
    ws_sch.cell(13, 11, '=AVERAGEIF(M6:M12,"Wave 1 (2027)",K6:K12)')
    ws_sch.cell(13, 13, "108 of 110 crew-weeks utilized")
    ws_sch.cell(14, 2, "Rank 3 vs Rank 4 Gap")
    ws_sch.cell(14, 11, "=K8-K9")
    ws_sch.cell(14, 13, "CAD k / 1,000 lifts margin")
    for rr in (13, 14):
        for ci in range(1, 14):
            ws_sch.cell(rr, ci).font = bold_font
            ws_sch.cell(rr, ci).fill = sub_fill

    _style_table(ws_sch, 5, 14, 13, {
        1: "0", 4: "0", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00",
        8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "0",
    })

    # ------------------------------------------------------------------
    # Sheet 0: 00 Wave-1 Decision (single-sentence call + linked formulas + chart)
    # ------------------------------------------------------------------
    ws_dec["A1"] = "Boreal Intermodal Freight Corp. - 2027 Wave-1 Modernization Sequencing Decision"
    ws_dec["A1"].font = title_font
    ws_dec["A2"] = f"Governing Standard: {WD.STANDARD_ID}  |  As-Of Date: {WD.AS_OF}  |  National 2027 Capacity Cap: {WD.WAVE1_CAP_WEEKS} Crew-Weeks"
    ws_dec["A2"].font = sub_font

    ws_dec.merge_cells("A4:I4")
    ws_dec["A4"] = _recommendation_sentence(fig)
    ws_dec["A4"].font = Font(name="Calibri", size=11, bold=True, color="1B365D")
    ws_dec["A4"].fill = banner_fill
    ws_dec["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws_dec.row_dimensions[4].height = 32

    dec_hdrs = [
        "Rank", "Terminal", "Location", "Crew-Weeks",
        "S1 Exposure (CAD k)", "S2 Exposure (CAD k)", "S3 Exposure (CAD k)",
        "Composite Exposure (CAD k/1k)", "2027 Wave",
    ]
    for ci, h in enumerate(dec_hdrs, 1):
        ws_dec.cell(6, ci, h)

    for idx, g in enumerate(order, start=7):
        sr = idx - 1  # rows 6..12 on 01 Exposure Schedule
        ws_dec.cell(idx, 1, f"='01 Exposure Schedule'!A{sr}")
        ws_dec.cell(idx, 2, f"='01 Exposure Schedule'!B{sr}")
        ws_dec.cell(idx, 3, f"='01 Exposure Schedule'!C{sr}")
        ws_dec.cell(idx, 4, f"='01 Exposure Schedule'!D{sr}")
        ws_dec.cell(idx, 5, f"='01 Exposure Schedule'!H{sr}")
        ws_dec.cell(idx, 6, f"='01 Exposure Schedule'!I{sr}")
        ws_dec.cell(idx, 7, f"='01 Exposure Schedule'!J{sr}")
        ws_dec.cell(idx, 8, f"='01 Exposure Schedule'!K{sr}")
        ws_dec.cell(idx, 9, f"='01 Exposure Schedule'!M{sr}")
        fill = w1_fill if g in fig["wave1_ordered"] else w2_fill
        for ci in range(1, 10):
            ws_dec.cell(idx, ci).fill = fill

    ws_dec.cell(15, 1, "Wave-1 Crew-Weeks Utilized")
    ws_dec.cell(15, 4, "='01 Exposure Schedule'!D13")
    ws_dec.cell(15, 5, "Cap Slack (Crew-Weeks)")
    ws_dec.cell(15, 6, f"={WD.WAVE1_CAP_WEEKS}-D15")
    ws_dec.cell(15, 7, "Rank 3 to Rank 4 Gap (CAD k)")
    ws_dec.cell(15, 8, "='01 Exposure Schedule'!K14")
    for ci in range(1, 10):
        ws_dec.cell(15, ci).font = bold_font
        ws_dec.cell(15, ci).fill = sub_fill

    _style_table(ws_dec, 6, 13, 9, {
        1: "0", 4: "0", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00",
    })
    ws_dec.column_dimensions["C"].width = 24
    ws_dec.column_dimensions["I"].width = 18

    # Stacked bar chart of S1 / S2 / S3 exposure by terminal
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Projected 2027 Operational Exposure by Terminal (CAD k / 1,000 lifts)"
    chart.y_axis.title = "CAD k per 1,000 lifts"
    chart.x_axis.title = "Terminal (Ranked Descending)"
    data_ref = Reference(ws_dec, min_col=5, max_col=7, min_row=6, max_row=13)
    cats_ref = Reference(ws_dec, min_col=2, min_row=7, max_row=13)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 18
    chart.height = 10
    ws_dec.add_chart(chart, "A17")

    # ------------------------------------------------------------------
    # Sheets 2, 3, 4: Step 1, Step 2, Step 3 detail & 12 valid variants
    # ------------------------------------------------------------------
    def _write_step_sheet(title, heading, unit_lbl, key_prefix, var_dict, trap_cols):
        ws = wb.create_sheet(title)
        ws["A1"] = heading
        ws["A1"].font = title_font
        hdrs = ["Terminal", "Location", f"Primary ({unit_lbl})", "Band Low", "Band High"] + [lbl for lbl, _ in trap_cols] + list(var_dict.keys())
        for ci, h in enumerate(hdrs, 1):
            ws.cell(3, ci, h)
        for ri, g in enumerate(TERMINALS, start=4):
            rec = T[g]
            ws.cell(ri, 1, g)
            ws.cell(ri, 2, rec["terminal_name"])
            ws.cell(ri, 3, rec[f"{key_prefix}_golden"])
            ws.cell(ri, 4, rec[f"{key_prefix}_band"][0])
            ws.cell(ri, 5, rec[f"{key_prefix}_band"][1])
            c_idx = 6
            for _, tk in trap_cols:
                ws.cell(ri, c_idx, rec[tk])
                c_idx += 1
            for vnm in var_dict:
                ws.cell(ri, c_idx, var_dict[vnm][g])
                c_idx += 1
        fmts = {ci: "#,##0.00" for ci in range(3, len(hdrs) + 1)}
        _style_table(ws, 3, 3 + len(TERMINALS), len(hdrs), fmts)

    _write_step_sheet(
        "02 Step 1 Dwell Hazard",
        "Step 1: 2027 Day-0 PRIORITY_LANE Residual Penalty (Time-Dependent Competing Risks vs Static Final-Lane Traps)",
        "CAD k/1k", "s1", fig["variants_s1"],
        [("Static T-Learner", "s1_rigorous"), ("Static Final Mean", "s1_direct"), ("Static IPW", "s1_static_ipw"),
         ("Pooled TD Slope", "s1_ofs"), ("No-Prio Baseline", "s1_over"), ("Raw Day-0 Mean", "s1_day0_raw")],
    )
    _write_step_sheet(
        "03 Step 2 Crane Rehandles",
        "Step 2: 2027 Yard Crane Rehandle-Overrun Hours (Per-Class Curved Compression vs Mix-Reweighted & Pooled Traps)",
        "hrs/1k", "s2", fig["variants_s2"],
        [("2027 Mix Reweight", "s2_rigorous"), ("Hist. Term Mean", "s2_direct"), ("Additive Linear", "s2_additive"),
         ("Pooled Quadratic", "s2_ofs"), ("Per-Class Linear", "s2_cls_lin"), ("Uniform EXP Slope", "s2_over")],
    )
    _write_step_sheet(
        "04 Step 3 Gate Cross-Price",
        "Step 3: 2027 Diverted Gate TEUs (3x3 Cross-Window Demand System vs Own-Price & Pooled-Cross Traps)",
        "TEU/1k", "s3", fig["variants_s3"],
        [("Own-Price Quad", "s3_rigorous"), ("Direct Own-Price", "s3_direct"), ("Own Poisson GLM", "s3_own_pois"),
         ("Pooled Cross Eta", "s3_ofs"), ("Uniform HAL Comp", "s3_over")],
    )

    # ------------------------------------------------------------------
    # Sheet 5: 05 2026 Verification
    # ------------------------------------------------------------------
    ws_ver = wb.create_sheet("05 2026 Verification")
    ws_ver["A1"] = "Chronological 2024-2025 -> 2026 Observable Verification Checks (F1, F2, F3)"
    ws_ver["A1"].font = title_font
    ver_rows = [
        ("F1: 2026 Day-0 Activated Cohort Penalty RMSE (CAD k/1k)", "Primary Time-Dependent Hazard", FAL["f1_golden"], 1.00),
        ("F1: 2026 Day-0 Activated Cohort Penalty RMSE (CAD k/1k)", "Static Final-Lane T-Learner", FAL["f1_rigorous_tlearner"], round(FAL["f1_rigorous_tlearner"] / FAL["f1_golden"], 2)),
        ("F1: 2026 Day-0 Activated Cohort Penalty RMSE (CAD k/1k)", "Static Final-Lane IPW", FAL["f1_static_ipw"], round(FAL["f1_static_ipw"] / FAL["f1_golden"], 2)),
        ("F1: 2026 Day-0 Activated Cohort Penalty RMSE (CAD k/1k)", "Direct Final-Lane Mean", FAL["f1_direct"], round(FAL["f1_direct"] / FAL["f1_golden"], 2)),
        ("F1: 2026 Day-0 Activated Cohort Penalty RMSE (CAD k/1k)", "Pooled-Slope Time-Dependent Hazard", FAL["f1_pooled_td"], round(FAL["f1_pooled_td"] / FAL["f1_golden"], 2)),
        ("F1: 2026 Day-0 Activated Cohort Penalty RMSE (CAD k/1k)", "Over-Corrected No-Priority Baseline", FAL["f1_over_noprio"], round(FAL["f1_over_noprio"] / FAL["f1_golden"], 2)),
        ("F2: 2026 Outer-Tail Compression (|comp|>=10%) RMSE (hrs/1k)", "Primary Per-Class Curved Compression", FAL["f2_golden"], 1.00),
        ("F2: 2026 Outer-Tail Compression (|comp|>=10%) RMSE (hrs/1k)", "Historical Class-Mix Reweighting", FAL["f2_rigorous_clsmix"], round(FAL["f2_rigorous_clsmix"] / FAL["f2_golden"], 2)),
        ("F2: 2026 Outer-Tail Compression (|comp|>=10%) RMSE (hrs/1k)", "Additive Linear Compression", FAL["f2_additive_lin"], round(FAL["f2_additive_lin"] / FAL["f2_golden"], 2)),
        ("F2: 2026 Outer-Tail Compression (|comp|>=10%) RMSE (hrs/1k)", "Class-Pooled Quadratic Compression", FAL["f2_pooled_quad"], round(FAL["f2_pooled_quad"] / FAL["f2_golden"], 2)),
        ("F2: 2026 Outer-Tail Compression (|comp|>=10%) RMSE (hrs/1k)", "Direct Historical Terminal Mean", FAL["f2_direct"], round(FAL["f2_direct"] / FAL["f2_golden"], 2)),
        ("F2: 2026 Outer-Tail Compression (|comp|>=10%) RMSE (hrs/1k)", "Over-Corrected Uniform EXP Slope", FAL["f2_over_exp_all"], round(FAL["f2_over_exp_all"] / FAL["f2_golden"], 2)),
        ("F3: Late-2026 Simultaneous Surcharge Episodes RMSE (TEU/1k)", "Primary 3x3 Cross-Price System", FAL["f3_golden"], 1.00),
        ("F3: Late-2026 Simultaneous Surcharge Episodes RMSE (TEU/1k)", "Single-Window Own-Price Quad", FAL["f3_rigorous_ownquad"], round(FAL["f3_rigorous_ownquad"] / FAL["f3_golden"], 2)),
        ("F3: Late-2026 Simultaneous Surcharge Episodes RMSE (TEU/1k)", "Direct Single-Window Own-Price", FAL["f3_direct_own"], round(FAL["f3_direct_own"] / FAL["f3_golden"], 2)),
        ("F3: Late-2026 Simultaneous Surcharge Episodes RMSE (TEU/1k)", "Pooled Cross-Window Elasticity", FAL["f3_pooled_cross"], round(FAL["f3_pooled_cross"] / FAL["f3_golden"], 2)),
        ("F3: Late-2026 Simultaneous Surcharge Episodes RMSE (TEU/1k)", "Over-Corrected Uniform HAL Comp.", FAL["f3_over_hal_comp"], round(FAL["f3_over_hal_comp"] / FAL["f3_golden"], 2)),
    ]
    for ci, h in enumerate(["Chronological 2026 Test Slice", "Model Specification", "Holdout RMSE", "Error Ratio vs Fitted"], 1):
        ws_ver.cell(3, ci, h)
    for ri, row in enumerate(ver_rows, start=4):
        for ci, val in enumerate(row, 1):
            ws_ver.cell(ri, ci, val)
    _style_table(ws_ver, 3, 3 + len(ver_rows), 4, {3: "#,##0.00", 4: "0.00\"x\""})

    # ------------------------------------------------------------------
    # Sheet 6: 06 Rival & Shortcut Routes
    # ------------------------------------------------------------------
    ws_rt = wb.create_sheet("06 Rival & Shortcut Routes")
    ws_rt["A1"] = "Wave-1 Sequencing Outcomes Across Primary, Shortcut, Over-Correction, and Superseded Plan Routes"
    ws_rt["A1"].font = title_font
    rt_hdrs = ["Route", "Wave-1 Terminals (Ordered)", "Crew-Weeks"] + TERMINALS
    for ci, h in enumerate(rt_hdrs, 1):
        ws_rt.cell(3, ci, h)
    for ri, (nm, info) in enumerate(RT.items(), start=4):
        ws_rt.cell(ri, 1, nm)
        ws_rt.cell(ri, 2, ", ".join(info["wave1_ordered"]))
        ws_rt.cell(ri, 3, info["crew_weeks"])
        for ci, g in enumerate(TERMINALS, start=4):
            ws_rt.cell(ri, ci, info["totals"][g])
    _style_table(ws_rt, 3, 3 + len(RT), len(rt_hdrs), {3: "0", **{ci: "#,##0.00" for ci in range(4, len(rt_hdrs) + 1)}})

    # ------------------------------------------------------------------
    # Sheet 7: 07 Archive Reconciliation
    # ------------------------------------------------------------------
    ws_ar = wb.create_sheet("07 Archive Reconciliation")
    ws_ar["A1"] = "2024 to 2026 Archive Conformance, Deduplication, and File Disposition Log"
    ws_ar["A1"].font = title_font
    ar_rows = [
        (WD.FILES["dwell_csv"], C["dwell_raw_rows"], C["dwell_dups_dropped"], C["dwell_clean_rows"], C["dwell_legacy_remapped"], "Used - Step 1 primary dwell log"),
        (WD.FILES["activations_csv"], C["activations_rows"], 0, C["activations_rows"], C["activations_legacy_remapped"], "Used - Step 1 priority-lane activation timestamps"),
        (WD.FILES["turnaround_csv"], C["turnaround_raw_rows"], C["turnaround_dups_dropped"], C["turnaround_clean_rows"], C["turnaround_legacy_remapped"], "Used - Step 2 yard crane turnaround events"),
        (WD.FILES["agreements_csv"], C["agreements_rows"], 0, C["agreements_rows"], 0, "Used - Step 2 contract-year shipper agreements"),
        (WD.FILES["gate_vol_csv"], C["gate_raw_rows"], C["gate_dups_dropped"], C["gate_clean_rows"], C["gate_legacy_remapped"], "Used - Step 3 daily terminal x window gate volumes"),
        (WD.FILES["tariffs_csv"], C["tariffs_rows"], 0, C["tariffs_rows"], 0, "Used - Step 3 effective-dated gate surcharge tariffs"),
        (WD.FILES["plan_xlsx"], 14, 0, 7, 0, "Used - APPROVED_2027 tab (7 DRAFT_2026 rows excluded per Clause 1.2)"),
        (WD.FILES["crosswalk"], 7, 0, 7, 7, "Used - Legacy Q1 2024 regional yard identifier crosswalk"),
        (WD.FILES["dist_diesel"], 252, 0, 0, 0, "Excluded - Regional locomotive fuel index not part of BIF-OPS-2027 Clause 1.3"),
        (WD.FILES["dist_tolls"], 84, 0, 0, 0, "Excluded - Provincial highway bridge tolls not part of BIF-OPS-2027 Clause 1.3"),
        (WD.FILES["dist_snow"], 105, 0, 0, 0, "Excluded - Winter snow-clearing contractor invoices not part of BIF-OPS-2027 Clause 1.3"),
    ]
    for ci, h in enumerate(["File Name", "Raw Rows", "Exact Duplicates Dropped", "Clean Analytic Rows", "Legacy Q1-2024 Remapped", "Disposition"], 1):
        ws_ar.cell(3, ci, h)
    for ri, row in enumerate(ar_rows, start=4):
        for ci, val in enumerate(row, 1):
            ws_ar.cell(ri, ci, val)
    _style_table(ws_ar, 3, 3 + len(ar_rows), 6, {2: "#,##0", 3: "#,##0", 4: "#,##0", 5: "#,##0"})

    out_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    wb.save(out_path)
    creator, last_by, created, modified = WD.GOLDEN_STAMPS[WD.GOLDEN_FILES["xlsx"]]
    PP.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Boreal Intermodal Freight Corp. 2027 Terminal Operational Exposure and Wave-1 Model",
        excel=True,
        company=WD.ORG,
    )
    return out_path


def main():
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    fig = _load_figures()
    jpath = write_golden_json(fig)
    xpath = write_golden_xlsx(fig)
    PP.own_mtimes(GOLDEN_DIR, {WD.GOLDEN_FILES["json"]: WD.GOLDEN_STAMPS[WD.GOLDEN_FILES["json"]]})
    print("Wrote golden deliverables:", jpath, xpath)


if __name__ == "__main__":
    main()
