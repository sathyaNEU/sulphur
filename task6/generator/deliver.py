#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 14): Build the three requested golden deliverables
under task6/golden/ strictly from generator/figures.json, polished for golden-realism and
scrubbed through postprocess.py (normalize_ooxml, normalize_pptx, own_mtimes; chart PNGs
written with Software=None).

Deliverables:
  1. tasman_2027_network_triage.csv
  2. tasman_2027_quality_loss_model.xlsx
  3. tasman_2027_board_briefing.pptx
"""
import csv
import io
import json
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402
import world as WD  # noqa: E402

GF = WD.GOLDEN_FILES
NETWORKS = WD.NETWORKS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_csv(golden_dir, fig):
    path = os.path.join(golden_dir, GF["csv"])
    fields = [
        "rank_2027", "network_code", "network_name", "island",
        "active_rigs_2027", "cadence_operating_days_2027",
        "r1_major_repair_per_1k", "r2_drift_oot_per_1k", "r3_comm_fault_per_1k",
        "loss_r1_nzd_k", "loss_r2_nzd_k", "loss_r3_nzd_k",
        "total_loss_nzd_k_per_100_rigs", "clears_340k_screen", "triage_designation",
    ]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for row in fig["triage_table"]:
            w.writerow({
                "rank_2027": row["rank_2027"],
                "network_code": row["network_code"],
                "network_name": row["network_name"],
                "island": row["island"],
                "active_rigs_2027": row["active_rigs_2027"],
                "cadence_operating_days_2027": row["cadence_operating_days_2027"],
                "r1_major_repair_per_1k": f"{row['s1_golden']:.2f}",
                "r2_drift_oot_per_1k": f"{row['s2_golden']:.2f}",
                "r3_comm_fault_per_1k": f"{row['s3_golden']:.2f}",
                "loss_r1_nzd_k": f"{row['w1_loss_nzd_k']:.2f}",
                "loss_r2_nzd_k": f"{row['w2_loss_nzd_k']:.2f}",
                "loss_r3_nzd_k": f"{row['w3_loss_nzd_k']:.2f}",
                "total_loss_nzd_k_per_100_rigs": f"{row['total_loss_nzd_k']:.2f}",
                "clears_340k_screen": row["clears_340k_screen"],
                "triage_designation": row["triage_designation"],
            })
    return path


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B3A57")
    prio_fill = PatternFill("solid", fgColor="FDEBD0")
    run_fill = PatternFill("solid", fgColor="EBF5FB")
    zebra = PatternFill("solid", fgColor="F7F9FB")
    call_fill = PatternFill("solid", fgColor="EEF4FA")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B3A57")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B3A57")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111111")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111111")
    f_note = Font(name="Calibri", size=9, italic=True, color="444444")

    thin = Side(style="thin", color="C5CFD9")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_table(ws, start_row, headers, rows, col_widths, num_fmts=None, hi_prio=None, hi_run=None):
        num_fmts = num_fmts or {}
        hi_prio = hi_prio or set()
        hi_run = hi_run or set()
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(start_row, ci, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[start_row].height = 25
        for idx, r in enumerate(rows):
            ri = start_row + 1 + idx
            if idx in hi_prio:
                fill = prio_fill
            elif idx in hi_run:
                fill = run_fill
            else:
                fill = zebra if idx % 2 == 1 else None
            for ci, val in enumerate(r, start=1):
                c = ws.cell(ri, ci, val)
                c.font = f_bold if ((idx in hi_prio or idx in hi_run) and ci in (1, 2, len(headers))) else f_body
                if fill:
                    c.fill = fill
                c.border = bdr
                if ci in num_fmts:
                    c.number_format = num_fmts[ci]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
        for ci, w in enumerate(col_widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
        ws.freeze_panes = f"A{start_row + 1}"

    N = fig["networks"]
    top3 = fig["top3_ordered"]
    run_up = fig["runner_up"]
    defer = fig["deferred_ordered"]

    # Map network -> row index in Step1/Step2/Step3 sheets (rows 5..11 in station order NETWORKS)
    net_to_row = {g: 5 + i for i, g in enumerate(NETWORKS)}

    # --- Sheet 1: 00 Executive Triage ---
    ws = wb.active
    ws.title = "00 Executive Triage"
    ws["A1"] = "Tasman Precision Instruments Ltd.: 2027 Regional Sensor-Network Quality-Failure Loss Triage (TPI-RM-2027)"
    ws["A1"].font = f_title
    ws["A2"] = (
        f"Recommendation: Prioritize {', '.join(top3)} for 2027 intervention under Protocol TPI-RM-2027 with "
        f"{run_up} as fourth-ranked runner-up clearing NZD 340.0 thousand per 100 active rigs, and retain "
        f"{', '.join(defer)} on routine monitoring."
    )
    ws["A2"].font = f_call
    ws["A2"].fill = call_fill
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.merge_cells("A2:M2")
    ws.row_dimensions[2].height = 28

    ws["A3"] = (
        f"Archives closed 31 December 2026 | Compilation as-of {WD.AS_OF} | Rank-3 vs Rank-4 gap: "
        f"NZD {fig['golden_gap34_nzd_k']:.2f}k | Rank-4 vs Rank-5 gap: NZD {fig['golden_gap45_nzd_k']:.2f}k | "
        f"1,728 Cartesian valid model crosses: {fig['cartesian_flips']} flips (min margin/dev {fig['nearest_margin_ratio_maxdev']:.2f}x)"
    )
    ws["A3"].font = f_note

    sum_rows = []
    for idx, row in enumerate(fig["triage_table"]):
        g = row["network_code"]
        sr = net_to_row[g]
        er = 6 + idx
        sum_rows.append([
            f"=RANK(K{er},$K$6:$K$12,0)",
            g,
            row["network_name"],
            row["active_rigs_2027"],
            f"=Step1_Repair_Severity!H{sr}",
            f"=Step2_Drift_Resets!H{sr}",
            f"=Step3_Comm_Selection!H{sr}",
            f"=1.00*E{er}",
            f"=0.70*F{er}",
            f"=0.65*G{er}",
            f"=H{er}+I{er}+J{er}",
            f'=IF(K{er}>=340,"YES","NO")',
            f'=IF(AND(L{er}="YES",A{er}<=3),"Priority Intervention (2027)",IF(AND(L{er}="YES",A{er}=4),"Next-in-Line Runner-Up","Routine Monitoring"))',
        ])
    _style_table(
        ws, 5,
        [
            "Rank", "Network", "Region", "Active Rigs",
            "R1 Repair (>100k /1k)", "R2 Drift (>4mV /1k)", "R3 Comm Fault (/1k)",
            "W1 Loss (1.00*R1)", "W2 Loss (0.70*R2)", "W3 Loss (0.65*R3)",
            "Total 2027 Loss (NZD k/100 rigs)", "Clears 340k", "2027 Triage Designation",
        ],
        sum_rows,
        [7, 10, 14, 11, 18, 18, 18, 16, 16, 16, 22, 12, 28],
        num_fmts={
            1: "0", 4: "#,##0", 5: "0.00", 6: "0.00", 7: "0.00",
            8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00",
        },
        hi_prio={0, 1, 2},
        hi_run={3},
    )
    ws["A14"] = (
        "Basis note: L_g = 1.00*R1 + 0.70*R2 + 0.65*R3 (NZD thousands per 100 active rigs) evaluated unrounded against "
        "NZD 340.0 thousand per Protocol TPI-RM-2027 Sections 1.3 and 3.4. Component columns pull unrounded estimates directly from Step 1-3 sheets."
    )
    ws["A14"].font = f_note

    # Embedded native stacked bar chart on Executive Triage sheet
    ch = BarChart()
    ch.type = "bar"
    ch.grouping = "stacked"
    ch.overlap = 100
    ch.title = "Projected 2027 Quality-Failure Loss by Stream (NZD k per 100 Active Rigs)"
    ch.y_axis.title = "Regional Network"
    ch.x_axis.title = "Expected Annual Loss (NZD k / 100 active rigs)"
    data_ref = Reference(ws, min_col=8, min_row=5, max_col=10, max_row=12)
    cats_ref = Reference(ws, min_col=2, min_row=6, max_row=12)
    ch.add_data(data_ref, titles_from_data=True)
    ch.set_categories(cats_ref)
    ch.width = 20
    ch.height = 10
    ws.add_chart(ch, "A16")

    # --- Sheet 2: Step1_Repair_Severity ---
    ws1 = wb.create_sheet("Step1_Repair_Severity")
    ws1["A1"] = "Independent Step 1: 2027 Unanchored Major Field Repair-Severity Tail Rate (> NZD 100.0k per 1,000 Incidents)"
    ws1["A1"].font = f_title
    ws1["A2"] = (
        "Joint 3-arm interval-censored LogNormal MLE over 42,000 deduplicated 6-bracket assessments joined to "
        "opening reference bands (NZD 20k, 52k, 155k), simultaneously decompressing location and within-arm log-SD (1 - gamma_g)."
    )
    ws1["A2"].font = f_note
    s1_rows = []
    for g in NETWORKS:
        r = N[g]
        b = r["s1_band"]
        s1_rows.append([
            g, r["network_name"], r["s1_mu"], r["s1_sigma"], r["s1_gamma"],
            fig["variants_s1"]["t12_joint_mle"][g],
            r["s1_pooled_mle"],
            r["s1_unrounded"],
            f"{b[0]:.2f} to {b[1]:.2f}",
            r["s1_arm_obs_tail"][0], r["s1_arm_obs_tail"][1], r["s1_arm_obs_tail"][2],
        ])
    _style_table(
        ws1, 4,
        [
            "Network", "Region", "Fitted mu", "Fitted sigma", "Fitted gamma",
            "Var: Student-t(12)", "Shortcut: Pooled MLE", "Committed R1 (/1k)",
            "Admissible Band (/1k)", "Obs >100k Arm 20k", "Obs >100k Arm 52k", "Obs >100k Arm 155k",
        ],
        s1_rows,
        [10, 14, 12, 12, 12, 18, 18, 18, 20, 16, 16, 17],
        num_fmts={3: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.00", 7: "0.00", 8: "0.00", 10: "0.00", 11: "0.00", 12: "0.00"},
    )

    # --- Sheet 3: Step2_Drift_Resets ---
    ws2 = wb.create_sheet("Step2_Drift_Resets")
    ws2["A1"] = "Independent Step 2: 2027 Between-Calibration Out-of-Tolerance Operating-Day Rate (> +/- 4.0 mV per 1,000 Rig-Days)"
    ws2["A1"].font = f_title
    ws2["A2"] = (
        "Peer-demeaned per-cycle OLS slopes (cycles >= 15 operating days) deconvolved via DerSimonian-Laird Empirical Bayes "
        "and integrated uniformly over [0, cadence_operating_days_2027] from APPROVED_2027 using 40-point Gauss-Legendre quadrature."
    )
    ws2["A2"].font = f_note
    s2_rows = []
    for g in NETWORKS:
        r = N[g]
        b = r["s2_band"]
        s2_rows.append([
            g, r["cadence_operating_days_2027"], r["s2_cycles_n"],
            r["s2_mu_eb"], r["s2_sig_eb"], r["s2_sig_eps"],
            r["s2_direct"],
            r["s2_unrounded"],
            f"{b[0]:.2f} to {b[1]:.2f}",
            fig["variants_s2"]["cycle_reml_mle"][g], r["s2_ofs_unshrunk"], r["s2_cal_day_scaled"],
        ])
    _style_table(
        ws2, 4,
        [
            "Network", "2027 Cadence (op d)", "Cycles (>=15d)",
            "EB Mean mu_d", "EB SD sig_d", "Noise sig_eps (mV)",
            "Shortcut: Raw Peer Dev", "Committed R2 (/1k)",
            "Admissible Band (/1k)", "Var: Cycle REML", "Shortcut: Unshrunk OLS", "Check: Cal-Day Scaled",
        ],
        s2_rows,
        [10, 18, 14, 13, 13, 16, 20, 18, 20, 16, 20, 20],
        num_fmts={2: "0", 3: "#,##0", 4: "0.0000", 5: "0.0000", 6: "0.000", 7: "0.00", 8: "0.00", 10: "0.00", 11: "0.00", 12: "0.00"},
    )

    # --- Sheet 4: Step3_Comm_Selection ---
    ws3 = wb.create_sheet("Step3_Comm_Selection")
    ws3["A1"] = "Independent Step 3: 2027 Post-Commissioning Severe-Fault Prevalence (Per-Network Bivariate-Probit MNAR MLE)"
    ws3["A1"].font = f_title
    ws3["A2"] = (
        "Per-network full-information Bivariate-Probit selection MLE (12-point Plackett Gauss-Legendre quadrature) over "
        "84,000 commissioned modules joined to exogenous 4-tier outreach schedules, marginalized across all commissioned modules."
    )
    ws3["A2"].font = f_note
    s3_rows = []
    for g in NETWORKS:
        r = N[g]
        b = r["s3_band"]
        s3_rows.append([
            g, r["s3_return_rate"], r["s3_c0"], r["s3_c1"], r["s3_rho"],
            fig["variants_s3"]["logistic_mnar_mle"][g],
            r["s3_aipw_xz"],
            r["s3_unrounded"],
            f"{b[0]:.2f} to {b[1]:.2f}",
            r["s3_direct_cc"], r["s3_tier_obs_rates"][0], r["s3_tier_obs_rates"][3],
        ])
    _style_table(
        ws3, 4,
        [
            "Network", "Return Rate", "Probit c0", "Probit c1", "Selection rho",
            "Var: Logistic MNAR", "Shortcut: MAR AIPW(X,Z)", "Committed R3 (/1k)",
            "Admissible Band (/1k)", "Shortcut: Complete-Case", "Obs Tier-1 (/1k)", "Obs Tier-4 (/1k)",
        ],
        s3_rows,
        [10, 12, 11, 11, 13, 18, 22, 18, 20, 20, 16, 16],
        num_fmts={2: "0.0%", 3: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.00", 7: "0.00", 8: "0.00", 10: "0.00", 11: "0.00", 12: "0.00"},
    )

    # --- Sheet 5: 2026_Verification ---
    ws4 = wb.create_sheet("2026_Verification")
    ws4["A1"] = "Chronological 2024-2025 Trained -> Observable 2026 Archive Verification Suite (F1, F2, F3)"
    ws4["A1"].font = f_title
    fal = fig["falsification"]
    f_rows = [
        ["F1 (Step 1)", "Held-out 2026 Arm-H (NZD 155k) 6-bracket proportion RMSE (pp)", fal["f1_golden"], fal["f1_pooled_mle"], fal["f1_arm_fe"], fal["f1_ofs_pooled_gamma"], "Refutes pooled, arm-FE, and pooled national gamma"],
        ["F2 (Step 2)", "Held-out 2026 peer-adjusted reset-day excess RMS jump RMSE (mV)", fal["f2_golden"], fal["f2_direct"], fal["f2_per_rig_reml"], fal["f2_ofs_unshrunk"], "Refutes raw dev, TWFE, per-rig REML, and unshrunk OLS"],
        ["F3 (Step 3)", "Held-out 2026 Tier-4 minus Tier-1 observed fault-rate shift RMSE (pp)", fal["f3_golden"], fal["f3_mar_aipw"], fal["f3_complete_case"], fal["f3_ofs_pooled_rho"], "Refutes complete-case, MAR AIPW, and pooled national rho"],
        ["Composite", "Mean normalized error ratio vs Golden (= 1.00)", 1.00, fal["comp_rigorous"], fal["comp_armfe_perrig_mar"], fal["comp_ofs_all"], f"Golden beats shortcuts by {fal['comp_ofs_all']:.2f}x to {fal['comp_armfe_perrig_mar']:.2f}x"],
    ]
    _style_table(
        ws4, 3,
        ["Check", "Observable 2026 Archive Statistic", "Golden Model", "Rigorous Default", "Alt Shortcut", "One-Fact Partial", "Diagnostic Conclusion"],
        f_rows,
        [13, 52, 14, 16, 15, 16, 44],
        num_fmts={3: "0.000", 4: "0.000", 5: "0.000", 6: "0.000"},
        hi_prio={3},
    )

    # Per-network 2026 verification slice below
    ws4["A9"] = "Per-Network Observable 2026 Verification Slices"
    ws4["A9"].font = f_bold
    net_v_rows = [
        [g, N[g]["f1_2026_rmse_pp"], N[g]["f2_2026_obs_mv"], N[g]["f2_2026_pred_mv"], N[g]["f3_2026_obs_pp"], N[g]["f3_2026_pred_pp"]]
        for g in NETWORKS
    ]
    _style_table(
        ws4, 10,
        ["Network", "F1 Arm-H RMSE (pp)", "F2 Obs Jump (mV)", "F2 Pred Jump (mV)", "F3 Obs Shift (pp)", "F3 Pred Shift (pp)"],
        net_v_rows,
        [13, 20, 18, 18, 18, 18],
        num_fmts={2: "0.00", 3: "0.000", 4: "0.000", 5: "0.00", 6: "0.00"},
    )
    ws4.freeze_panes = "A4"

    # --- Sheet 6: Variant_Battery_36 ---
    ws5 = wb.create_sheet("Variant_Battery_36")
    ws5["A1"] = "36 Valid Statistical Estimators (12 per Step; All 1,728 Cartesian Crosses Hold Exact Top-3 + Runner-Up)"
    ws5["A1"].font = f_title
    vb_rows = []
    for step_lbl, vdict in [
        ("Step 1 (R1)", fig["variants_s1"]),
        ("Step 2 (R2)", fig["variants_s2"]),
        ("Step 3 (R3)", fig["variants_s3"]),
    ]:
        for vname, vals in vdict.items():
            vb_rows.append([step_lbl, vname] + [vals[g] for g in NETWORKS])
    _style_table(
        ws5, 3,
        ["Step", "Valid Estimator"] + NETWORKS,
        vb_rows,
        [14, 22] + [11] * len(NETWORKS),
        num_fmts={ci: "0.00" for ci in range(3, 3 + len(NETWORKS))},
    )

    # --- Sheet 7: Rival_Routes_Audit ---
    ws6 = wb.create_sheet("Rival_Routes_Audit")
    ws6["A1"] = "Alternative and Shortcut Routes Audit (Total Projected 2027 Loss L_g in NZD k per 100 Active Rigs)"
    ws6["A1"].font = f_title
    rr_rows = []
    for rkey, rlabel in [
        ("golden", "Golden (all 3 steps right)"),
        ("drop_S1", "Drop Step 1 (pooled interval MLE)"),
        ("drop_S1_armfe", "Drop Step 1 (arm-FE interval MLE)"),
        ("drop_S2", "Drop Step 2 (raw peer deviation)"),
        ("drop_S2_perrig", "Drop Step 2 (per-rig REML)"),
        ("drop_S2_twfe", "Drop Step 2 (TWFE mean slope)"),
        ("drop_S3", "Drop Step 3 (MAR AIPW(X,Z))"),
        ("ofs_S1", "One-fact Step 1 (mean-only, no SD decompression)"),
        ("ofs_S2", "One-fact Step 2 (unshrunk per-cycle OLS)"),
        ("ofs_S3", "One-fact Step 3 (pooled national rho)"),
        ("over_S1", "Over-correct Step 1 (uniform gamma=0.66)"),
        ("over_S2", "Over-correct Step 2 (uniform WLG sigma_d)"),
        ("over_S3", "Over-correct Step 3 (uniform rho=-0.78)"),
        ("direct", "Direct raw defaults (all 3 naive)"),
        ("rigorous", "Rigorous defaults (pooled + raw + MAR AIPW)"),
        ("armfe_perrig_aipwx", "Frontier Comb B (arm-FE + per-rig + AIPW-X)"),
        ("pool_twfe_aipwx", "Frontier Comb C (pooled + TWFE + AIPW-X)"),
        ("draft_2026", "Superseded DRAFT_2026 cadences (excluded)"),
    ]:
        rd = fig["routes"][rkey]
        call_s = f"{', '.join(rd['top3_ordered'])} | RU: {rd['runner_up']}"
        rr_rows.append([rlabel, call_s] + [rd["totals"][g] for g in NETWORKS])
    _style_table(
        ws6, 3,
        ["Route", "Top-3 Priority | Runner-Up"] + NETWORKS,
        rr_rows,
        [44, 34] + [11] * len(NETWORKS),
        num_fmts={ci: "0.00" for ci in range(3, 3 + len(NETWORKS))},
        hi_prio={0},
    )

    # --- Sheet 8: Archive_Conventions ---
    ws7 = wb.create_sheet("Archive_Conventions")
    ws7["A1"] = "TPI-RM-2027 Archive Conformance, Exclusions, and Reconciliation Controls"
    ws7["A1"].font = f_title
    C = fig["cleaning"]
    conv_rows = [
        ["Archive freeze", f"Closed 31 December 2026 (23:59 NZDT); model compilation as-of {WD.AS_OF}"],
        ["Step 1 reconciliation", f"{C['brackets_raw_rows']:,} raw rows -> {C['brackets_clean_rows']:,} unique assessments ({C['brackets_dups_dropped']:,} exact assessment_id duplicates dropped, {C['brackets_legacy_remapped']:,} legacy Q1 2024 codes mapped, {C['dispatch_dmy_parsed']:,} South Island DD/MM/YYYY dispatch dates parsed)"],
        ["Step 2 reconciliation", f"{C['telemetry_raw_rows']:,} raw rows -> {C['telemetry_clean_rows']:,} rig-days ({C['telemetry_dups_dropped']:,} exact duplicates dropped, {C['telemetry_legacy_remapped']:,} legacy Q1 2024 codes mapped; {C['total_rigs']} rigs x {C['operating_days']} operating days; {C['resets_rows']:,} calibration reset events)"],
        ["Step 3 reconciliation", f"{C['verif_raw_rows']:,} raw rows -> {C['verif_clean_rows']:,} commissioned modules ({C['verif_dups_dropped']:,} exact duplicates dropped, {C['verif_legacy_remapped']:,} legacy Q1 2024 codes mapped; {fig['constants']['s3_overall_missing_pct']:.2f}% unreturned)"],
        ["Planning schedule", "Board-ratified APPROVED_2027 worksheet in network_calibration_plan_2027.xlsx used; superseded DRAFT_2026 excluded per Section 1.2"],
        ["Excluded commercial logs", "nz_industrial_power_tariffs_2024_2026.csv, depot_fleet_fuel_and_lease_ledger_2024_2026.xlsx, and spare_sensor_freight_log_2024_2026.csv carry no TPI-RM-2027 exposure terms and are excluded"],
    ]
    _style_table(ws7, 3, ["Control Area", "Applied Standard Basis"], conv_rows, [26, 102])

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_XLSX_STAMP
    postprocess.normalize_ooxml(
        out_path, creator, last_by, created, modified,
        title="Tasman Precision Instruments 2027 Regional Sensor-Network Quality-Failure Loss Model",
        excel=True, company=WD.ORG,
    )
    return out_path


def _make_stacked_chart_png(fig):
    rows = fig["triage_table"][::-1]
    nets = [f"{r['network_code']} ({r['network_name']})" for r in rows]
    c1 = np.array([r["w1_loss_nzd_k"] for r in rows])
    c2 = np.array([r["w2_loss_nzd_k"] for r in rows])
    c3 = np.array([r["w3_loss_nzd_k"] for r in rows])
    tot = c1 + c2 + c3

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CCCCCC"})
    f, ax = plt.subplots(figsize=(9.0, 4.3), dpi=180)
    y = np.arange(len(nets))
    ax.barh(y, c1, height=0.58, color="#1B3A57", label="Step 1: Major Repair Severity (1.00 x R1)")
    ax.barh(y, c2, left=c1, height=0.58, color="#C85A32", label="Step 2: Calibration Drift (0.70 x R2)")
    ax.barh(y, c3, left=c1 + c2, height=0.58, color="#3A7CA5", label="Step 3: Commissioning Faults (0.65 x R3)")

    ax.axvline(WD.SCREEN_NZD_K, color="#B22222", linestyle="--", linewidth=1.4)
    ax.text(WD.SCREEN_NZD_K + 5, 0.15, "NZD 340.0k Screen", color="#B22222", fontsize=8.5, fontweight="bold")

    for yi, (r, tv) in enumerate(zip(rows, tot)):
        tag = "  [PRIORITY]" if r["rank_2027"] <= 3 else ("  [RUNNER-UP]" if r["rank_2027"] == 4 else "")
        ax.text(
            tv + 6.0, yi, f"NZD {tv:.1f}k{tag}", va="center", fontsize=8.5,
            fontweight="bold" if r["rank_2027"] <= 4 else "normal",
            color="#1B3A57" if r["rank_2027"] <= 3 else ("#2E6B9E" if r["rank_2027"] == 4 else "#555555"),
        )

    ax.set_yticks(y)
    ax.set_yticklabels(nets, fontsize=9.0, fontweight="bold")
    ax.set_xlim(0, 585)
    ax.set_xlabel("Projected 2027 Expected Quality-Failure Loss (NZD thousands per 100 active rigs)", fontsize=9.0)
    ax.set_title(
        f"AKL-01, WLG-02, and HLZ-04 Lead Top-3 Priority Slate; NPE-07 Clears Screen by NZD {fig['golden_npe_vs_screen_nzd_k']:.1f}k",
        fontsize=10.2, fontweight="bold", pad=10, color="#1B3A57",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True, fontsize=8.0)
    plt.tight_layout()

    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_rival_chart_png(fig):
    rows = fig["triage_table"]
    nets = [r["network_code"] for r in rows]
    g_vals = [r["total_loss_nzd_k"] for r in rows]
    r_vals = [fig["routes"]["rigorous"]["totals"][g] for g in nets]

    f, ax = plt.subplots(figsize=(8.8, 3.8), dpi=180)
    x = np.arange(len(nets))
    w = 0.36
    ax.bar(x - w / 2, g_vals, width=w, color="#1B3A57", label="TPI-RM-2027 Full Model (Top-3: AKL-01, WLG-02, HLZ-04; RU: NPE-07)")
    ax.bar(x + w / 2, r_vals, width=w, color="#B8C4D0", label="Standard Shortcuts (Top-3: TRG-05, CHC-03, DUD-06; RU: NPE-07)")
    ax.axhline(WD.SCREEN_NZD_K, color="#B22222", linestyle="--", linewidth=1.2, label="NZD 340.0k Intervention Screen")
    ax.set_xticks(x)
    ax.set_xticklabels(nets, fontsize=9.2, fontweight="bold")
    ax.set_ylabel("Projected 2027 Loss (NZD k / 100 rigs)", fontsize=9.0)
    ax.set_ylim(0, 535)
    ax.set_title("Standard Shortcut Estimators Invert Every Single Slot of the Top-3 Priority Slate", fontsize=10.2, fontweight="bold", color="#1B3A57")
    for xi, (gv, rv) in enumerate(zip(g_vals, r_vals)):
        ax.text(xi - w / 2, gv + 8, f"{gv:.1f}", ha="center", fontsize=8.0, fontweight="bold", color="#1B3A57")
        ax.text(xi + w / 2, rv + 8, f"{rv:.1f}", ha="center", fontsize=8.0, color="#555555")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper right", frameon=True, fontsize=7.8)
    plt.tight_layout()

    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _write_pptx(golden_dir, fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1B, 0x3A, 0x57)
    SLATE = RGBColor(0x4A, 0x55, 0x68)
    TEXT = RGBColor(0x1A, 0x20, 0x2C)

    N = fig["networks"]
    fal = fig["falsification"]
    top3 = fig["top3_ordered"]
    run_up = fig["runner_up"]
    defer = fig["deferred_ordered"]

    def _header(slide, title_text, slide_num):
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.32), Inches(12.1), Inches(0.82))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(21.5)
        p.font.bold = True
        p.font.color.rgb = NAVY

        ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.06), Inches(12.1), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Tasman Precision Instruments Ltd.  |  TPI-RM-2027 Reliability Triage  |  Archives Closed 31 Dec 2026  |  Slide {slide_num} of 5"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _body_lines(slide, left, top, width, height, items, font_pt=13.2):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = item
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt)
            p.font.color.rgb = TEXT
            p.space_after = Pt(8)

    # Slide 1: Executive Priority Call + Stacked Breakdown Chart
    s1 = prs.slides.add_slide(blank)
    _header(s1, f"Prioritize {', '.join(top3)} for 2027 Intervention with {run_up} as Runner-Up", 1)
    _body_lines(s1, 0.6, 1.22, 12.1, 0.92, [
        f"2027 Triage Call: Prioritize {', '.join(top3)} (NZD {N[top3[0]]['total_loss_nzd_k']:.2f}k, {N[top3[1]]['total_loss_nzd_k']:.2f}k, and {N[top3[2]]['total_loss_nzd_k']:.2f}k per 100 active rigs) under Protocol TPI-RM-2027 with {run_up} (NZD {N[run_up]['total_loss_nzd_k']:.2f}k) as fourth-ranked runner-up clearing NZD 340.0k; retain {', '.join(defer)} on routine monitoring.",
    ], font_pt=13.0)
    s1.shapes.add_picture(_make_stacked_chart_png(fig), Inches(1.1), Inches(2.22), width=Inches(11.0))

    # Slide 2: Step 1 Repair Severity
    s2 = prs.slides.add_slide(blank)
    _header(s2, f"Step 1: Reference-Band Decompression Lifts AKL-01 to {N['AKL-01']['s1_golden']:.2f} and Lowers CHC-03 to {N['CHC-03']['s1_golden']:.2f}", 2)
    _body_lines(s2, 0.6, 1.32, 12.1, 5.3, [
        f"Field protocol structure: Across 42,000 deduplicated bracketed repair assessments joined to field_assessment_dispatch_2024_2026.csv, randomized opening reference bands (NZD 20k, 52k, 155k) pull perceived repair values and compress within-arm log-SD by (1 - gamma_g), with network-specific gamma_g ranging from {min(N[g]['s1_gamma'] for g in NETWORKS):.2f} to {max(N[g]['s1_gamma'] for g in NETWORKS):.2f}.",
        f"Why standard interval models fail: Pooled interval-censored LogNormal MLE drops AKL-01 from {N['AKL-01']['s1_golden']:.2f} to {N['AKL-01']['s1_pooled_mle']:.2f} and lifts CHC-03 from {N['CHC-03']['s1_golden']:.2f} to {N['CHC-03']['s1_pooled_mle']:.2f}; arm fixed effects collapse AKL-01 to {N['AKL-01']['s1_arm_fe']:.2f}, and location-only adjustment leaves AKL-01 at {N['AKL-01']['s1_ofs_mean_only']:.2f} versus nonparametric fixed-point Probit@100 {N['AKL-01']['s1_probit_at_100']:.2f}.",
        f"2026 verification (F1): Predicting held-out 2026 Arm-H (NZD 155k) six-bracket proportions from 2024-2025 Arms L and M yields RMSE {fal['f1_golden']:.2f} percentage points for joint decompression versus {fal['f1_pooled_mle']:.2f} pp (pooled MLE), {fal['f1_arm_fe']:.2f} pp (arm-FE), and {fal['f1_ofs_pooled_gamma']:.2f} pp (pooled national gamma).",
        f"2027 committed R1 (> NZD 100k per 1,000 incidents): AKL-01 {N['AKL-01']['s1_golden']:.2f} (band {N['AKL-01']['s1_band'][0]:.2f} to {N['AKL-01']['s1_band'][1]:.2f}), NPE-07 {N['NPE-07']['s1_golden']:.2f} ({N['NPE-07']['s1_band'][0]:.2f} to {N['NPE-07']['s1_band'][1]:.2f}), HLZ-04 {N['HLZ-04']['s1_golden']:.2f}, TRG-05 {N['TRG-05']['s1_golden']:.2f}, WLG-02 {N['WLG-02']['s1_golden']:.2f}, DUD-06 {N['DUD-06']['s1_golden']:.2f}, CHC-03 {N['CHC-03']['s1_golden']:.2f} ({N['CHC-03']['s1_band'][0]:.2f} to {N['CHC-03']['s1_band'][1]:.2f}).",
    ])

    # Slide 3: Step 2 Calibration Drift Resets
    s3 = prs.slides.add_slide(blank)
    _header(s3, f"Step 2: Per-Cycle Drift Deconvolution Lifts WLG-02 to {N['WLG-02']['s2_golden']:.2f} and Clears High-Noise TRG-05", 3)
    _body_lines(s3, 0.6, 1.32, 12.1, 5.3, [
        f"Telemetry process: Across 231,000 deduplicated rig-days (308 rigs x 750 active operating days) joined to {fig['cleaning']['resets_rows']:,} zero-point reset dates, daily readings combine large shared region-day load, permanent rig baselines, daily noise, and fresh zero-mean per-cycle random drift rates.",
        f"Why standard panel checks look flat: Marginal correlation between sensor reading and elapsed days is <= {fal['s2_max_abs_corr_y_tau']:.4f}, and two-way fixed-effects mean drift is <= {fal['s2_max_abs_twfe_mu']:.4f} mV/day. Raw peer-demeaned exceedance misprices WLG-02 at {N['WLG-02']['s2_direct']:.2f} and inflates noisy TRG-05 (sig_eps {N['TRG-05']['s2_sig_eps']:.2f} mV) to {N['TRG-05']['s2_direct']:.2f}; unshrunk per-cycle OLS leaves TRG-05 inflated at {N['TRG-05']['s2_ofs_unshrunk']:.2f}.",
        f"2026 verification (F2): Predicting held-out 2026 peer-adjusted reset-day excess RMS jumps yields RMSE {fal['f2_golden']:.3f} mV for DerSimonian-Laird EB versus {fal['f2_direct']:.3f} mV (raw dev), {fal['f2_twfe_mean']:.3f} mV (TWFE), {fal['f2_per_rig_reml']:.3f} mV (per-rig REML), and {fal['f2_ofs_unshrunk']:.3f} mV (unshrunk per-cycle OLS).",
        f"2027 committed R2 (> +/- 4.0 mV per 1,000 rig-days under APPROVED_2027 cadences): WLG-02 {N['WLG-02']['s2_golden']:.2f} (band {N['WLG-02']['s2_band'][0]:.2f} to {N['WLG-02']['s2_band'][1]:.2f}), HLZ-04 {N['HLZ-04']['s2_golden']:.2f}, CHC-03 {N['CHC-03']['s2_golden']:.2f}, NPE-07 {N['NPE-07']['s2_golden']:.2f} ({N['NPE-07']['s2_band'][0]:.2f} to {N['NPE-07']['s2_band'][1]:.2f}), DUD-06 {N['DUD-06']['s2_golden']:.2f}, AKL-01 {N['AKL-01']['s2_golden']:.2f}, TRG-05 {N['TRG-05']['s2_golden']:.2f} ({N['TRG-05']['s2_band'][0]:.2f} to {N['TRG-05']['s2_band'][1]:.2f}).",
    ])

    # Slide 4: Step 3 Commissioning Selection
    s4 = prs.slides.add_slide(blank)
    _header(s4, f"Step 3: Opposite-Signed Selection Lifts HLZ-04 to {N['HLZ-04']['s3_golden']:.2f} and Reduces DUD-06 to {N['DUD-06']['s3_golden']:.2f}", 4)
    _body_lines(s4, 0.6, 1.32, 12.1, 5.3, [
        f"Missingness structure: {fig['constants']['s3_overall_missing_pct']:.2f}% of 84,000 newly commissioned modules lack returned verification audits. Exogenous 4-tier outreach retries (outreach_contact_attempts_2024_2026.csv) shift return probability strongly while revealing opposite-signed outcome selection across networks (HLZ-04 rho = {N['HLZ-04']['s3_rho']:+.2f} vs DUD-06 rho = {N['DUD-06']['s3_rho']:+.2f}).",
        f"Why national and MAR checks fail: Opposite-signed regional selection cancels nationally (pooled corr(Y, Z | R=1) = {fal['s3_nat_pooled_corr_yz']:+.4f}, pooled rho = {fal['s3_pooled_rho']:+.4f}). Doubly-robust MAR AIPW(X, Z) pushes HLZ-04 down to {N['HLZ-04']['s3_aipw_xz']:.2f} and DUD-06 up to {N['DUD-06']['s3_aipw_xz']:.2f}.",
        f"2026 verification (F3): Predicting held-out 2026 Tier-4 minus Tier-1 observed fault-rate shifts across all seven networks yields RMSE {fal['f3_golden']:.2f} pp for per-network Bivariate-Probit MLE versus {fal['f3_mar_aipw']:.2f} pp (complete-case / MAR AIPW) and {fal['f3_ofs_pooled_rho']:.2f} pp (pooled national rho).",
        f"2027 committed R3 (per 1,000 commissioned modules): HLZ-04 {N['HLZ-04']['s3_golden']:.2f} (band {N['HLZ-04']['s3_band'][0]:.2f} to {N['HLZ-04']['s3_band'][1]:.2f}), CHC-03 {N['CHC-03']['s3_golden']:.2f}, TRG-05 {N['TRG-05']['s3_golden']:.2f}, DUD-06 {N['DUD-06']['s3_golden']:.2f} ({N['DUD-06']['s3_band'][0]:.2f} to {N['DUD-06']['s3_band'][1]:.2f}), NPE-07 {N['NPE-07']['s3_golden']:.2f} ({N['NPE-07']['s3_band'][0]:.2f} to {N['NPE-07']['s3_band'][1]:.2f}), WLG-02 {N['WLG-02']['s3_golden']:.2f}, AKL-01 {N['AKL-01']['s3_golden']:.2f}.",
    ])

    # Slide 5: Robustness & Shortcut Inversion
    s5 = prs.slides.add_slide(blank)
    _header(s5, "All 1,728 Valid Model Combinations Hold Top-3 Priority Set and Runner-Up While Shortcuts Invert Every Slot", 5)
    s5.shapes.add_picture(_make_rival_chart_png(fig), Inches(0.85), Inches(1.22), width=Inches(11.4))
    _body_lines(s5, 0.7, 5.75, 11.9, 1.15, [
        f"Robustness: Across all {fig['cartesian_combos']:,} Cartesian crosses of 12 valid estimators per step, 0 flips occur of Top-3 Priority set ({', '.join(top3)}) or runner-up {run_up} (worst #3-#4 gap NZD {fig['worst_cartesian_gap34']:.2f}k; worst #4-#5 gap NZD {fig['worst_cartesian_gap45']:.2f}k; min NPE-07 margin above 340k NZD {fig['min_cart_npe_vs_screen_nzd_k']:.2f}k). Composite 2026 verification error is {fal['comp_rigorous']:.2f}x to {fal['comp_armfe_perrig_mar']:.2f}x larger on shortcut defaults.",
    ], font_pt=12.0)

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_PPTX_STAMP
    postprocess.normalize_pptx(
        out_path, creator, last_by, created, modified,
        title="Tasman Precision Instruments 2027 Regional Sensor-Network Triage Executive Briefing",
        company=WD.ORG,
    )
    return out_path


def main():
    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir)
    fig = _load_figures()
    p_csv = _write_csv(golden_dir, fig)
    p_xlsx = _write_xlsx(golden_dir, fig)
    p_pptx = _write_pptx(golden_dir, fig)
    postprocess.own_mtimes(golden_dir, WD.GOLDEN_EXPORTED)
    for p in (p_csv, p_xlsx, p_pptx):
        print(f"Wrote {os.path.basename(p)} ({os.path.getsize(p):,} bytes)")


if __name__ == "__main__":
    main()
