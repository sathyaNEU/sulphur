#!/usr/bin/env python3
"""Generate both golden deliverables under task4/golden/ from generator/figures.json:

1. rheinbogen_2027_statistical_audit.xlsx (6 domain-native live-formula tabs via postprocess.py)
2. rheinbogen_2027_blueprint_decision.pptx (8-slide 16:9 executive deck via python-pptx + postprocess.py)
"""
import datetime as dt
import io
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

sys.path.insert(0, os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))
import postprocess  # noqa: E402

ORG_NAME = "Rheinbogen Analytics AG"

GOLDEN_TIMESTAMPS = {
    "rheinbogen_2027_statistical_audit.xlsx": dt.datetime(2027, 1, 4, 14, 38, 0, tzinfo=dt.timezone.utc),
    "rheinbogen_2027_blueprint_decision.pptx": dt.datetime(2027, 1, 4, 16, 14, 0, tzinfo=dt.timezone.utc),
}


def _style_table(ws, header_row, max_row, max_col, col_widths, freeze="A2"):
    ws.freeze_panes = freeze
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="D9E2EC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r in range(header_row, max_row + 1):
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = border
            if r == header_row:
                cell.fill = hdr_fill
                cell.font = hdr_font
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            else:
                cell.font = body_font
                cell.alignment = Alignment(vertical="center")
    for idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def _build_excel(fig, out_dir):
    wb = openpyxl.Workbook()
    g = fig["graded"]
    b = fig["bands"]
    th = fig["thresholds"]
    c1, c2, c3 = fig["counts"]["step1"], fig["counts"]["step2"], fig["counts"]["step3"]
    s1d, s2d, s3d = fig["step1_detail"], fig["step2_detail"], fig["step3_detail"]

    # --- Sheet 1: Blueprint Determination ---
    ws1 = wb.active
    ws1.title = "Blueprint Determination"
    ws1["A1"] = "Rheinbogen Analytics AG - 2027 KRONOS-7 Deployment Blueprint Determination (PEP-2027)"
    ws1["A1"].font = Font(name="Calibri", size=14, bold=True, color="1E3A5F")
    ws1["A2"] = fig["call_sentence"]
    ws1["A2"].font = Font(name="Calibri", size=11, bold=True, color="0B5D4B")
    ws1["A3"] = "As-of date: 2026-12-31 | Effective deployment: 2027-01-01 | Binding schedule: Ratified_Nov2026 (Draft_Jul2026 excluded)"
    ws1["A3"].font = Font(name="Calibri", size=9.5, italic=True, color="52606D")

    ws1.append([])
    ws1.append(["Technical Gate", "Primary Estimand", "Point Estimate", "Defensible Band", "Lower Cutoff", "Upper Cutoff", "Classified Tier", "Status"])
    ws1.append([
        "Gate_Scale",
        "Population R^2_pop",
        "='Signal Ceiling Analysis'!B9",
        f"{b['r2_pop'][0]:.3f} to {b['r2_pop'][1]:.3f}",
        th["scale_lo"],
        th["scale_hi"],
        '=IF(C6>=F6,"LEAKAGE_HOLD",IF(C6>=E6,"AUTHORIZED","DEFERRED"))',
        "Authorized",
    ])
    ws1.append([
        "Gate_Load",
        "5-Quarter Trajectory M_5q",
        "='Activity Feedback Panel'!B15",
        f"{b['m5q'][0]:.2f} to {b['m5q'][1]:.2f}",
        th["load_lo"],
        th["load_hi"],
        '=IF(C7>=F7,"Surge-Cluster",IF(C7>=E7,"Elastic-Cluster","Base-Cluster"))',
        "Elastic-Cluster",
    ])
    ws1.append([
        "Gate_Fabric",
        "Cross / Within Ratio",
        "='Partner Network Load'!B10",
        f"{b['ratio_fabric'][0]:.2f} to {b['ratio_fabric'][1]:.2f}",
        th["fabric_lo"],
        th["fabric_hi"],
        '=IF(C8>=F8,"Strict-Bipartite",IF(C8>=E8,"Cross-Tranche Spine","Intra-Tranche Shards"))',
        "Cross-Tranche Spine",
    ])

    ws1["C6"].number_format = "0.000"
    ws1["E6"].number_format = "0.00"
    ws1["F6"].number_format = "0.00"
    ws1["C7"].number_format = "0.00"
    ws1["E7"].number_format = "0.0"
    ws1["F7"].number_format = "0.0"
    ws1["C8"].number_format = "0.00"
    ws1["E8"].number_format = "0.00"
    ws1["F8"].number_format = "0.00"
    _style_table(ws1, 5, 8, 8, [16, 28, 16, 20, 14, 14, 22, 22], freeze="A6")

    # Live blueprint selection cell
    ws1["A10"] = "Authorized Blueprint Code"
    ws1["B10"] = (
        '=IF(OR(G6="LEAKAGE_HOLD",G8="Strict-Bipartite"),"BP-8",'
        'IF(G6="AUTHORIZED",IF(G7="Elastic-Cluster",IF(G8="Cross-Tranche Spine","BP-1","BP-2"),'
        'IF(G7="Base-Cluster","BP-3","BP-4")),'
        'IF(G7="Elastic-Cluster","BP-5",IF(G7="Base-Cluster","BP-6","BP-7"))))'
    )
    ws1["A11"] = "Authorized Blueprint Name"
    ws1["B11"] = "=INDEX(B15:B22,MATCH(B10,A15:A22,0))"
    ws1["A12"] = "Authorized Capital Budget (CHF M)"
    ws1["B12"] = "=INDEX(C15:C22,MATCH(B10,A15:A22,0))"
    ws1["B12"].number_format = "0.0"
    for rr in (10, 11, 12):
        ws1.cell(rr, 1).font = Font(name="Calibri", size=10.5, bold=True, color="1E3A5F")
        ws1.cell(rr, 2).font = Font(name="Calibri", size=10.5, bold=True, color="0B5D4B")

    ws1["A14"] = "Blueprint Code"
    ws1["B14"] = "Blueprint Name"
    ws1["C14"] = "CapEx (CHF M)"
    ws1["D14"] = "Gate_Scale Requirement"
    ws1["E14"] = "Gate_Load Requirement"
    ws1["F14"] = "Gate_Fabric Requirement"
    ws1["G14"] = "2027 Disposition"
    bp_rows = [
        ("BP-1", "Atlas-Spine", 8.4, "AUTHORIZED [0.55, 0.90)", "Elastic-Cluster [30.0, 55.0)", "Cross-Tranche Spine [2.50, 8.50)"),
        ("BP-2", "Atlas-Shard", 7.6, "AUTHORIZED [0.55, 0.90)", "Elastic-Cluster [30.0, 55.0)", "Intra-Tranche Shards (< 2.50)"),
        ("BP-3", "Base-Spine", 6.8, "AUTHORIZED [0.55, 0.90)", "Base-Cluster (< 30.0)", "Any Non-Hold Fabric (< 8.50)"),
        ("BP-4", "Surge-Spine", 10.6, "AUTHORIZED [0.55, 0.90)", "Surge-Cluster (>= 55.0)", "Any Non-Hold Fabric (< 8.50)"),
        ("BP-5", "Lean-Elastic-Spine", 5.9, "DEFERRED (< 0.55)", "Elastic-Cluster [30.0, 55.0)", "Any Non-Hold Fabric (< 8.50)"),
        ("BP-6", "Lean-Base-Shard", 4.6, "DEFERRED (< 0.55)", "Base-Cluster (< 30.0)", "Any Non-Hold Fabric (< 8.50)"),
        ("BP-7", "Lean-Surge-Shard", 7.8, "DEFERRED (< 0.55)", "Surge-Cluster (>= 55.0)", "Any Non-Hold Fabric (< 8.50)"),
        ("BP-8", "Quarantine-Audit-Hold", 3.2, "LEAKAGE_HOLD (>= 0.90)", "Any Load Tier", "Strict-Bipartite (>= 8.50)"),
    ]
    for idx, row in enumerate(bp_rows, start=15):
        for ci, val in enumerate(row, start=1):
            ws1.cell(idx, ci, val)
        ws1.cell(idx, 3).number_format = "0.0"
        ws1.cell(idx, 7, f'=IF(A{idx}=$B$10,"AUTHORIZED","Rejected")')
    _style_table(ws1, 14, 22, 7, [16, 24, 15, 24, 24, 28, 18], freeze="A6")

    # --- Sheet 2: Signal Ceiling Analysis ---
    ws2 = wb.create_sheet("Signal Ceiling Analysis")
    ws2["A1"] = "Telemetry Feature-Space Signal Ceiling and Irreducible Error Floor (460 Predictors)"
    ws2["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A5F")
    ws2.append([])
    ws2.append(["Metric", "Value", "Units / Basis", "Source / Notes"])
    s2_metrics = [
        ("Raw labeled benchmark rows", c1["raw_labeled_rows"], "rows", "labeled_benchmark_2026.csv"),
        ("Excluded PENDING_QA holdouts", c1["excluded_pending_qa"], "rows", "Blank telemetry_score_y (PEP-2027 §2.1)"),
        ("Excluded superseded revisions", c1["excluded_superseded_revisions"], "rows", "Earlier revision_utc per account_eval_id"),
        ("Settled verified labeled rows (n)", "=B4-B5-B6", "rows", "400 VERIFIED accounts x 460 features"),
        ("Unlabeled production feature stream (M)", c1["unlabeled_stream_rows"], "rows", "production_feature_stream_2026.csv"),
        ("Population explainable variance share (R^2_pop)", "=B11/(B11+B12)", "share [0,1]", "Wishart-adjusted whitened REML"),
        ("Irreducible residual SD (sigma_irred)", "=SQRT(B12)", "score points", "sqrt(sigma_irred^2)"),
        ("Estimated linear signal variance Var(X^T beta)", s1d["signal_var"], "score^2", "Whitened REML signal variance component"),
        ("Estimated irreducible noise variance sigma^2", s1d["irred_var"], "score^2", "Whitened REML residual variance component"),
        ("Whitened vs raw-X REML log-likelihood gain", s1d["dll_whitened_vs_raw"], "nats", "Confirms anisotropic anti-aligned signal"),
        ("Top-56 unlabeled PC feature variance share", s1d["top56_var_share_pct"] / 100.0, "share", "High-variance nuisance subspace"),
    ]
    for row in s2_metrics:
        ws2.append(list(row))
    for r in (4, 5, 6, 7, 8):
        ws2.cell(r, 2).number_format = "#,##0"
    ws2["B9"].number_format = "0.000"
    ws2["B10"].number_format = "0.00"
    ws2["B11"].number_format = "0.000"
    ws2["B12"].number_format = "0.000"
    ws2["B13"].number_format = "+0.0;-0.0;0.0"
    ws2["B14"].number_format = "0.0%"
    _style_table(ws2, 3, 14, 4, [44, 16, 18, 44], freeze="A4")

    ws2.append([])
    ws2.append(["Estimator Specification", "R^2_pop", "sigma_irred", "Gate_Scale Tier"])
    start_v1 = ws2.max_row
    for k, v in s1d["variants"].items():
        ws2.append([f"Valid: {k}", v["r2_pop"], v["sigma_irred"], f'=IF(B{ws2.max_row+1}>=0.9,"LEAKAGE_HOLD",IF(B{ws2.max_row+1}>=0.55,"AUTHORIZED","DEFERRED"))'])
    for k, v in s1d.get("extra_valid_rivals", {}).items():
        ws2.append([f"Valid rival: {k}", v["r2_pop"], v["sigma_irred"], f'=IF(B{ws2.max_row+1}>=0.9,"LEAKAGE_HOLD",IF(B{ws2.max_row+1}>=0.55,"AUTHORIZED","DEFERRED"))'])
    for k, v in s1d["rivals"].items():
        ws2.append([f"Biased shortcut: {k}", v["r2_pop"], v["sigma_irred"], f'=IF(B{ws2.max_row+1}>=0.9,"LEAKAGE_HOLD",IF(B{ws2.max_row+1}>=0.55,"AUTHORIZED","DEFERRED"))'])
    for r in range(start_v1 + 1, ws2.max_row + 1):
        ws2.cell(r, 2).number_format = "0.000"
        ws2.cell(r, 3).number_format = "0.00"
    _style_table(ws2, start_v1, ws2.max_row, 4, [44, 16, 18, 22], freeze="A4")

    # --- Sheet 3: Activity Feedback Panel ---
    ws3 = wb.create_sheet("Activity Feedback Panel")
    ws3["A1"] = "Quarterly Account Activity Feedback Elasticity and Five-Quarter Trajectory"
    ws3["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A5F")
    ws3.append([])
    ws3.append(["Metric", "Value", "Units / Basis", "Source / Notes"])
    s3_metrics = [
        ("Raw panel records", c2["raw_panel_rows"], "rows", "account_activity_panel_2026.csv"),
        ("Excluded PRE_LAUNCH_TRIAL rows", c2["excluded_pre_launch_trial_rows"], "rows", "250 staging accounts x 5 quarters"),
        ("Excluded superseded postings", c2["excluded_superseded_postings"], "rows", "Lower posting_seq per (account_id, quarter)"),
        ("Settled finalized panel rows", "=B4-B5-B6", "rows", "9,000 PRODUCTION accounts x 5 quarters"),
        ("Structural feedback elasticity (gamma)", g["gamma"], "elasticity", "Wooldridge 2-step multiplicative GMM"),
        ("Hansen J over-identification statistic", s2d["hansen_j"], f"chi^2 ({s2d['hansen_df']} df)", "H_{t-2} sequential moment validation"),
        ("Reference trajectory quarter h=1 (mu_1)", "=2.5*(2.0+1)^$B$8", "activity units", "mu_0 = 2.0, eta_ref = 2.5, shift = 1.0"),
        ("Reference trajectory quarter h=2 (mu_2)", "=2.5*(B10+1)^$B$8", "activity units", "PEP-2027 §3.2 recursion"),
        ("Reference trajectory quarter h=3 (mu_3)", "=2.5*(B11+1)^$B$8", "activity units", "PEP-2027 §3.2 recursion"),
        ("Reference trajectory quarter h=4 (mu_4)", "=2.5*(B12+1)^$B$8", "activity units", "PEP-2027 §3.2 recursion"),
        ("Reference trajectory quarter h=5 (mu_5)", "=2.5*(B13+1)^$B$8", "activity units", "PEP-2027 §3.2 recursion"),
        ("Five-quarter cumulative trajectory (M_5q)", "=SUM(B10:B14)", "activity units", "Gate_Load input"),
    ]
    for row in s3_metrics:
        ws3.append(list(row))
    for r in (4, 5, 6, 7):
        ws3.cell(r, 2).number_format = "#,##0"
    ws3["B8"].number_format = "0.000"
    for r in range(9, 16):
        ws3.cell(r, 2).number_format = "0.00"
    _style_table(ws3, 3, 15, 4, [44, 16, 18, 44], freeze="A4")

    ws3.append([])
    ws3.append(["Estimator Specification", "gamma", "M_5q (Live Formula)", "Gate_Load Tier"])
    start_v2 = ws3.max_row
    for k, v in s2d["variants"].items():
        r = ws3.max_row + 1
        ws3.append([f"Valid: {k}", v["gamma"], v["m5q"], f'=IF(C{r}>=55,"Surge-Cluster",IF(C{r}>=30,"Elastic-Cluster","Base-Cluster"))'])
    for k, v in s2d.get("extra_valid_rivals", {}).items():
        r = ws3.max_row + 1
        ws3.append([f"Valid rival: {k}", v["gamma"], v["m5q"], f'=IF(C{r}>=55,"Surge-Cluster",IF(C{r}>=30,"Elastic-Cluster","Base-Cluster"))'])
    for k, v in s2d["rivals"].items():
        r = ws3.max_row + 1
        ws3.append([f"Biased shortcut: {k}", v["gamma"], v["m5q"], f'=IF(C{r}>=55,"Surge-Cluster",IF(C{r}>=30,"Elastic-Cluster","Base-Cluster"))'])
    for r in range(start_v2 + 1, ws3.max_row + 1):
        ws3.cell(r, 2).number_format = "0.000"
        ws3.cell(r, 3).number_format = "0.00"
    _style_table(ws3, start_v2, ws3.max_row, 4, [44, 16, 20, 22], freeze="A4")

    # --- Sheet 4: Partner Network Load ---
    ws4 = wb.create_sheet("Partner Network Load")
    ws4["A1"] = "2027 Tranche-1 and Tranche-2 Partner Network Interaction Load Forecast"
    ws4["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A5F")
    ws4.append([])
    ws4.append(["Metric", "Value", "Units / Basis", "Source / Notes"])
    s4_metrics = [
        ("Registered core partner nodes", c3["core_registered_nodes"], "nodes", "partner_directory_2026"),
        ("Active unique core undirected links", c3["active_unique_edges"], "edges", "core_interaction_graph_2026.tsv (ACTIVE, deduped)"),
        ("Giant connected component (GCC) nodes", c3["gcc_nodes"], "nodes", f"Mean degree {c3['gcc_mean_degree']:.2f}, {c3['gcc_degree1_leaves']} leaves"),
        ("Verified 2026 onboarding probes", c3["verified_probes"], "links", f"Excluded {c3['excluded_timeout_probes']} TIMEOUT rows"),
        ("Projected within-tranche links (E_within)", g["e_within"], "links", "22,350 same-tranche unordered pairs"),
        ("Projected cross-tranche links (E_between)", g["e_between"], "links", "22,500 cross-tranche pairs (TRANCHE_1 x TRANCHE_2)"),
        ("Cross-to-within interaction ratio (Gate_Fabric)", "=B9/B8", "ratio", "Unrounded E_between / E_within"),
        ("Bethe-Hessian H(+r) informative negative eigs", len(s3d["bh_pos_neg_eigs"]), "count", str(s3d["bh_pos_neg_eigs"])),
        ("Bethe-Hessian H(-r) informative negative eigs", len(s3d["bh_neg_neg_eigs"]), "count", str(s3d["bh_neg_neg_eigs"])),
    ]
    for row in s4_metrics:
        ws4.append(list(row))
    for r in (4, 5, 6, 7, 11, 12):
        ws4.cell(r, 2).number_format = "#,##0"
    ws4["B8"].number_format = "0.0"
    ws4["B9"].number_format = "0.0"
    ws4["B10"].number_format = "0.00"
    _style_table(ws4, 3, 12, 4, [44, 16, 18, 44], freeze="A4")

    ws4.append([])
    ws4.append(["Estimator Specification", "E_within", "E_between", "Ratio (Live)", "Gate_Fabric Tier"])
    start_v3 = ws4.max_row
    for k, v in s3d["variants"].items():
        r = ws4.max_row + 1
        ws4.append([f"Valid: {k}", v["e_within"], v["e_between"], f"=C{r}/B{r}", f'=IF(D{r}>=8.5,"Strict-Bipartite",IF(D{r}>=2.5,"Cross-Tranche Spine","Intra-Tranche Shards"))'])
    for k, v in s3d.get("extra_valid_rivals", {}).items():
        r = ws4.max_row + 1
        ws4.append([f"Valid rival: {k}", v["e_within"], v["e_between"], f"=C{r}/B{r}", f'=IF(D{r}>=8.5,"Strict-Bipartite",IF(D{r}>=2.5,"Cross-Tranche Spine","Intra-Tranche Shards"))'])
    for k, v in s3d["rivals"].items():
        r = ws4.max_row + 1
        ws4.append([f"Biased shortcut: {k}", v["e_within"], v["e_between"], f"=C{r}/B{r}", f'=IF(D{r}>=8.5,"Strict-Bipartite",IF(D{r}>=2.5,"Cross-Tranche Spine","Intra-Tranche Shards"))'])
    for r in range(start_v3 + 1, ws4.max_row + 1):
        ws4.cell(r, 2).number_format = "0.0"
        ws4.cell(r, 3).number_format = "0.0"
        ws4.cell(r, 4).number_format = "0.00"
    _style_table(ws4, start_v3, ws4.max_row, 5, [42, 14, 14, 14, 24], freeze="A4")

    # --- Sheet 5: Alternative Specifications ---
    ws5 = wb.create_sheet("Alternative Specifications")
    ws5["A1"] = "Comparison of Valid Statistical Specifications vs Biased Standard Workflows"
    ws5["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A5F")
    ws5.append([])
    ws5.append(["Specification Package", "Gate_Scale (R^2)", "Gate_Load (M_5q)", "Gate_Fabric (Ratio)", "Implied Blueprint", "CapEx (CHF M)", "Assessment"])
    comp_rows = [
        ("Committed: Whitened REML + Wooldridge 2-step GMM + Bethe-Hessian DC-SBM EM", g["r2_pop"], g["m5q"], g["ratio_fabric"], "BP-1 (Atlas-Spine)", 8.4, "Primary committed specification"),
        ("Valid Alt A: Minimax EigenPrism + Wooldridge 1-step + Tau-Laplacian EM", s1d["variants"]["eigenprism_minimax"]["r2_pop"], s2d["variants"]["wooldridge_1s_std"]["m5q"], s3d["variants"]["tau10_em"]["ratio"], "BP-1 (Atlas-Spine)", 8.4, "Consistent; holds BP-1"),
        ("Valid Alt B: Ledoit-Wolf Whitened REML + BGW 2-step + Non-Backtracking EM", s1d["variants"]["whitened_reml_lw"]["r2_pop"], s2d["variants"]["scaled_ratio_2s_std"]["m5q"], s3d["variants"]["nb_em"]["ratio"], "BP-1 (Atlas-Spine)", 8.4, "Consistent; holds BP-1"),
        ("Valid Alt C: 2-Block Whitened REML + Wooldridge Ext + Karrer-Newman Greedy", s1d["variants"]["whitened_2block_reml"]["r2_pop"], s2d["variants"]["wooldridge_2s_ext"]["m5q"], s3d["variants"]["bh_greedy"]["ratio"], "BP-1 (Atlas-Spine)", 8.4, "Consistent; holds BP-1"),
        ("Biased Standard: Raw-X GCTA/REML + Conditional FE Poisson + Louvain", s1d["rivals"]["raw_reml"]["r2_pop"], s2d["rivals"]["fe_pois"]["m5q"], s3d["rivals"]["louvain"]["ratio"], "BP-6 (Lean-Base-Shard)", 4.6, "Fails all 3 archive diagnostics"),
        ("Biased Direct: LOOCV/GCV Ridge + Pooled NB + Configuration Model", s1d["rivals"]["cv_ridge_raw"]["r2_pop"], s2d["rivals"]["pooled_nb"]["m5q"], s3d["rivals"]["config"]["ratio"], "BP-7 (Lean-Surge-Shard)", 7.8, "Understates R^2, overstates M_5q, misses blocks"),
        ("Biased Hybrid: Whitened LOOCV/GCV Ridge + Poly3 CRE-Poisson + Local-Heuristic GBDT", s1d["rivals"]["cv_ridge_whitened"]["r2_pop"], s2d["rivals"]["cre_pois"]["m5q"], s3d["rivals"]["gbdt_local"]["ratio"], "BP-6 (Lean-Base-Shard)", 4.6, "Finite-sample shrinkage & local-feature inversion"),
        ("Biased Over-Spec: In-Sample Interpolation + Poly3 CRE-NB + Pure Bipartite", s1d["rivals"]["in_sample_over"]["r2_pop"], s2d["rivals"]["cre_nb"]["m5q"], s3d["rivals"]["pure_bipartite_over"]["ratio"], "BP-8 (Quarantine-Audit-Hold)", 3.2, "Overfits p>n & misspecifies bimodal eta"),
    ]
    for row in comp_rows:
        ws5.append(list(row))
    for r in range(4, ws5.max_row + 1):
        ws5.cell(r, 2).number_format = "0.000"
        ws5.cell(r, 3).number_format = "0.00"
        ws5.cell(r, 4).number_format = "0.00"
        ws5.cell(r, 6).number_format = "0.0"
    _style_table(ws5, 3, ws5.max_row, 7, [48, 16, 16, 18, 25, 14, 38], freeze="A4")

    # --- Sheet 6: Policy Definitions ---
    ws6 = wb.create_sheet("Policy Definitions")
    ws6["A1"] = "PEP-2027 Governance Conventions, Exclusions, and Audit Scope"
    ws6["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A5F")
    ws6.append([])
    ws6.append(["Topic", "Binding Rule / Convention", "Source Reference"])
    notes = [
        ("As-of valuation date", "31 December 2026; effective deployment 1 January 2027", "PEP-2027 §1.2"),
        ("Binding blueprint schedule", "Ratified_Nov2026 supersedes archived Draft_Jul2026 in full", "PEP-2027 §1.3 & Dec 2026 correspondence"),
        ("Benchmark exclusions", "Exclude 28 PENDING_QA rows (blank y) and 24 superseded revision_utc rows; retain 400 VERIFIED rows", "PEP-2027 §2.1 & kronos7_changelog_2026.txt v7.1.0"),
        ("Activity panel exclusions", "Exclude 1,250 PRE_LAUNCH_TRIAL rows and 420 superseded posting_seq rows; retain 45,000 PRODUCTION rows", "PEP-2027 §2.2 & kronos7_changelog_2026.txt v7.2.0"),
        ("Partner network exclusions", "Exclude 186 DECOMMISSIONED edges, deduplicate 42 reversed edges, uppercase-normalize IDs, exclude 94 TIMEOUT probes", "PEP-2027 §2.3 & kronos7_changelog_2026.txt v7.2.6-v7.3.1"),
        ("Boundary inclusivity & rounding", "Inclusive lower bounds [L_lo, L_hi) (>= steps up); unrounded values feed all three technical gates", "PEP-2027 §4.1"),
        ("Out-of-scope records", "kronos7_2025_capacity_review.pdf (retrospective), api_gateway_latency_2026.csv, vendor_license_schedule_2026.xlsx excluded", "PEP-2027 §1.2"),
        ("Deterministic seeds", "KMeans spectral clustering seed 4173; GBDT rival benchmark seed 41731; Louvain rival seed 4173", "Reproducibility audit log"),
    ]
    for row in notes:
        ws6.append(list(row))
    _style_table(ws6, 3, ws6.max_row, 3, [28, 76, 34], freeze="A4")

    xlsx_path = os.path.join(out_dir, "rheinbogen_2027_statistical_audit.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Silvia Ritter",
        last_by="Priscilla Stadelmann",
        created="2027-01-04T09:12:00Z",
        modified="2027-01-04T14:38:00Z",
        excel=True,
        company=ORG_NAME,
    )
    return xlsx_path


def _render_png(fig_obj):
    buf = io.BytesIO()
    fig_obj.savefig(buf, format="png", dpi=180, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig_obj)
    buf.seek(0)
    return buf


def _chart_step1(fig_data):
    s1 = fig_data["step1_detail"]
    labels = [
        "Whitened REML\n(Primary)",
        "EigenPrism\n(Minimax)",
        "Ledoit-Wolf\nWhitened REML",
        "Whitened\nLOOCV Ridge",
        "Raw-X\nLOOCV Ridge",
        "Raw-X\nGCTA/REML",
        "Top-56\nSemi-PCR",
    ]
    vals = [
        s1["variants"]["whitened_reml"]["r2_pop"],
        s1["variants"]["eigenprism_minimax"]["r2_pop"],
        s1["variants"]["whitened_reml_lw"]["r2_pop"],
        s1["rivals"]["cv_ridge_whitened"]["r2_pop"],
        s1["rivals"]["cv_ridge_raw"]["r2_pop"],
        s1["rivals"]["raw_reml"]["r2_pop"],
        s1["rivals"]["semi_pcr"]["r2_pop"],
    ]
    cols = ["#0B6E4F", "#2A9D8F", "#2A9D8F", "#C85A32", "#C85A32", "#A4243B", "#A4243B"]

    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    bars = ax.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.62)
    ax.axvline(0.55, color="#1E3A5F", linestyle="--", linewidth=1.6, label="Gate_Scale AUTHORIZED cutoff (0.55)")
    ax.axvline(0.90, color="#7C2D12", linestyle=":", linewidth=1.4, label="LEAKAGE_HOLD cutoff (0.90)")
    ax.axvspan(0.55, 0.90, color="#E6F4EA", alpha=0.35, zorder=0)
    for bar, v in zip(bars, vals[::-1]):
        ax.text(v + 0.015, bar.get_y() + bar.get_height() / 2.0, f"{v:.3f}", va="center", fontsize=9.5, fontweight="bold", color="#1F2933")
    ax.set_xlim(0.0, 1.02)
    ax.set_xlabel("Estimated Population Explainable Variance Share (R^2_pop)", fontsize=10, fontweight="bold")
    ax.set_title("Unlabeled Covariance Whitening Recovers 0.786 Signal Ceiling vs Biased Sub-0.42 Shortcuts", fontsize=11, fontweight="bold", color="#1E3A5F", pad=10)
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    ax.grid(axis="x", alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return _render_png(fig)


def _chart_step2(fig_data):
    s2 = fig_data["step2_detail"]
    labels = [
        "Wooldridge 2-Step\nGMM (Primary)",
        "Wooldridge\nExtended Inst.",
        "BGW 2-Step\nScaled Ratio",
        "Linear AB\nlog(Y+1)",
        "Poly3\nCRE-Poisson",
        "Conditional\nFE Poisson",
        "Poly3\nCRE-NegBin",
    ]
    vals = [
        s2["variants"]["wooldridge_2s_std"]["m5q"],
        s2["variants"]["wooldridge_2s_ext"]["m5q"],
        s2["variants"]["scaled_ratio_2s_std"]["m5q"],
        s2["rivals"]["linear_ab"]["m5q"],
        s2["rivals"]["cre_pois"]["m5q"],
        s2["rivals"]["fe_pois"]["m5q"],
        s2["rivals"]["cre_nb"]["m5q"],
    ]
    cols = ["#0B6E4F", "#2A9D8F", "#2A9D8F", "#C85A32", "#C85A32", "#A4243B", "#B45309"]

    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    bars = ax.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.62)
    ax.axvline(30.0, color="#1E3A5F", linestyle="--", linewidth=1.6, label="Elastic-Cluster lower cutoff (30.0)")
    ax.axvline(55.0, color="#7C2D12", linestyle=":", linewidth=1.6, label="Surge-Cluster cutoff (55.0)")
    ax.axvspan(30.0, 55.0, color="#E6F4EA", alpha=0.35, zorder=0)
    for bar, v in zip(bars, vals[::-1]):
        ax.text(v + 1.0, bar.get_y() + bar.get_height() / 2.0, f"{v:.2f}", va="center", fontsize=9.5, fontweight="bold", color="#1F2933")
    ax.set_xlim(0.0, 76.0)
    ax.set_xlabel("Five-Quarter Cumulative Standardized Trajectory M_5q (Note: Pooled NB = 358.26 off scale)", fontsize=9.5, fontweight="bold")
    ax.set_title("Multiplicative Sequential-Moment GMM Pins M_5q = 41.05 Inside Elastic-Cluster [30, 55)", fontsize=11, fontweight="bold", color="#1E3A5F", pad=10)
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    ax.grid(axis="x", alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return _render_png(fig)


def _chart_step3(fig_data):
    s3 = fig_data["step3_detail"]
    labels = [
        "Bethe-Hessian\n+ DC-SBM EM",
        "Non-Backtracking\n+ DC-SBM EM",
        "Karrer-Newman\nGreedy Profile",
        "Local-Heuristic\nGBDT",
        "Unreg. Both-Ends\nLaplacian (GCC)",
        "Louvain\nModularity",
        "Configuration\nModel",
    ]
    vals = [
        s3["variants"]["bh_em"]["ratio"],
        s3["variants"]["nb_em"]["ratio"],
        s3["variants"]["bh_greedy"]["ratio"],
        s3["rivals"]["gbdt_local"]["ratio"],
        s3["rivals"]["unreg_both"]["ratio"],
        s3["rivals"]["louvain"]["ratio"],
        s3["rivals"]["config"]["ratio"],
    ]
    cols = ["#0B6E4F", "#2A9D8F", "#2A9D8F", "#C85A32", "#C85A32", "#A4243B", "#A4243B"]

    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    bars = ax.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.62)
    ax.axvline(2.50, color="#1E3A5F", linestyle="--", linewidth=1.6, label="Cross-Tranche Spine cutoff (2.50)")
    ax.axvline(8.50, color="#7C2D12", linestyle=":", linewidth=1.5, label="Strict-Bipartite hold cutoff (8.50)")
    ax.axvspan(2.50, 8.50, color="#E6F4EA", alpha=0.35, zorder=0)
    for bar, v in zip(bars, vals[::-1]):
        ax.text(v + 0.12, bar.get_y() + bar.get_height() / 2.0, f"{v:.2f}x", va="center", fontsize=9.5, fontweight="bold", color="#1F2933")
    ax.set_xlim(0.0, 9.4)
    ax.set_xlabel("Projected Cross-Tranche to Within-Tranche Interaction Ratio (E_between / E_within)", fontsize=9.8, fontweight="bold")
    ax.set_title("Regularized Spectral DC-SBM Forecasts 4.34x Cross-Tranche Load vs Collapsed ~1.0x Baselines", fontsize=10.8, fontweight="bold", color="#1E3A5F", pad=10)
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    ax.grid(axis="x", alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return _render_png(fig)


def _build_pptx(fig, out_dir):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1E, 0x3A, 0x5F)
    TEAL = RGBColor(0x0B, 0x6E, 0x4F)
    SLATE = RGBColor(0x33, 0x4E, 0x68)
    DARK = RGBColor(0x1F, 0x29, 0x33)
    LIGHT_BG = RGBColor(0xF5, 0xF7, 0xFA)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    ACCENT_BG = RGBColor(0xE6, 0xF4, 0xEA)

    g = fig["graded"]
    b = fig["bands"]
    c1, c2, c3 = fig["counts"]["step1"], fig["counts"]["step2"], fig["counts"]["step3"]
    s1d, s2d, s3d = fig["step1_detail"], fig["step2_detail"], fig["step3_detail"]

    def _chrome(slide, title_txt, slide_num, source_txt):
        # Top banner bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(12.2), Inches(0.68))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_txt
        p.font.name = "Calibri"
        p.font.size = Pt(21)
        p.font.bold = True
        p.font.color.rgb = WHITE

        # Footer source strip + slide number
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(10.8), Inches(0.32))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Rheinbogen Analytics AG | PEP-2027 Determination (As of 2026-12-31) | Source: {source_txt}"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

        sn = slide.shapes.add_textbox(Inches(12.0), Inches(7.08), Inches(0.8), Inches(0.32))
        sp = sn.text_frame.paragraphs[0]
        sp.alignment = PP_ALIGN.RIGHT
        sp.text = f"{slide_num} / 8"
        sp.font.name = "Calibri"
        sp.font.size = Pt(9.5)
        sp.font.bold = True
        sp.font.color.rgb = NAVY

    def _add_card(slide, left, top, width, height, heading, big_val, sub_txt, highlight=False):
        shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shp.fill.solid()
        shp.fill.fore_color.rgb = ACCENT_BG if highlight else LIGHT_BG
        shp.line.color.rgb = TEAL if highlight else RGBColor(0xCB, 0xD2, 0xD9)
        shp.line.width = Pt(1.5 if highlight else 1.0)
        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.25))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = heading
        p0.font.name = "Calibri"
        p0.font.size = Pt(11.5)
        p0.font.bold = True
        p0.font.color.rgb = SLATE
        p1 = tf.add_paragraph()
        p1.text = big_val
        p1.font.name = "Calibri"
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = TEAL if highlight else NAVY
        p1.space_before = Pt(4)
        p2 = tf.add_paragraph()
        p2.text = sub_txt
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = DARK
        p2.space_before = Pt(4)

    def _add_table(slide, left, top, width, height, headers, rows, col_w=None, highlight_row=None):
        tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
        tbl = tbl_shape.table
        if col_w:
            for i, w in enumerate(col_w):
                tbl.columns[i].width = Inches(w)
        for ci, h in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            p = cell.text_frame.paragraphs[0]
            p.text = h
            p.font.name = "Calibri"
            p.font.size = Pt(10.5)
            p.font.bold = True
            p.font.color.rgb = WHITE
        for ri, rdata in enumerate(rows, start=1):
            for ci, val in enumerate(rdata):
                cell = tbl.cell(ri, ci)
                cell.fill.solid()
                if highlight_row is not None and ri == highlight_row:
                    cell.fill.fore_color.rgb = ACCENT_BG
                else:
                    cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else LIGHT_BG
                p = cell.text_frame.paragraphs[0]
                p.text = str(val)
                p.font.name = "Calibri"
                p.font.size = Pt(10)
                p.font.bold = (highlight_row is not None and ri == highlight_row)
                p.font.color.rgb = DARK

    # --- Slide 1: Opening Decision Slide ---
    s1 = prs.slides.add_slide(blank)
    _chrome(s1, "Authorize Blueprint BP-1 (Atlas-Spine, CHF 8.4M) for the 2027 KRONOS-7 Rollout", 1, "PEP-2027 & Ratified_Nov2026")
    # Decision Callout Box
    box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.2), Inches(12.23), Inches(1.35))
    box.fill.solid()
    box.fill.fore_color.rgb = ACCENT_BG
    box.line.color.rgb = TEAL
    box.line.width = Pt(2.0)
    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.34), Inches(11.75), Inches(1.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = fig["call_sentence"]
    p0.font.name = "Calibri"
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = TEAL
    p1 = tf.add_paragraph()
    p1.text = (
        f"All three independent PEP-2027 technical gates clear their central tiers cleanly under Ratified_Nov2026: "
        f"Gate_Scale R^2_pop = {g['r2_pop_disp']:.3f} (sigma_irred = {g['sigma_irred_disp']:.2f}), "
        f"Gate_Load M_5q = {g['m5q_disp']:.2f} (gamma = {g['gamma_disp']:.3f}), and "
        f"Gate_Fabric ratio = {g['ratio_fabric_disp']:.2f} (E_within = {g['e_within_disp']:.1f}, E_between = {g['e_between_disp']:.1f})."
    )
    p1.font.name = "Calibri"
    p1.font.size = Pt(12)
    p1.font.color.rgb = DARK
    p1.space_before = Pt(6)

    _add_card(
        s1, 0.55, 2.85, 3.85, 2.25,
        "Gate_Scale (460-Feature Signal Ceiling)",
        f"R^2_pop = {g['r2_pop_disp']:.3f}",
        f"AUTHORIZED [0.55, 0.90)\nIrreducible SD sigma_irred = {g['sigma_irred_disp']:.2f}\nBand: {b['r2_pop'][0]:.3f} to {b['r2_pop'][1]:.3f}\nWhitened REML (+{s1d['dll_whitened_vs_raw']:.1f} nats vs raw)",
        highlight=True,
    )
    _add_card(
        s1, 4.74, 2.85, 3.85, 2.25,
        "Gate_Load (Dynamic Activity Compounding)",
        f"M_5q = {g['m5q_disp']:.2f}",
        f"Elastic-Cluster [30.0, 55.0)\nFeedback elasticity gamma = {g['gamma_disp']:.3f}\nBand: {b['m5q'][0]:.2f} to {b['m5q'][1]:.2f}\nWooldridge 2-step GMM (J = {s2d['hansen_j']:.2f}/{s2d['hansen_df']})",
        highlight=True,
    )
    _add_card(
        s1, 8.93, 2.85, 3.85, 2.25,
        "Gate_Fabric (2027 Partner Interconnects)",
        f"Ratio = {g['ratio_fabric_disp']:.2f}x",
        f"Cross-Tranche Spine [2.50, 8.50)\nE_between = {g['e_between_disp']:.1f} vs E_within = {g['e_within_disp']:.1f}\nBand: {b['ratio_fabric'][0]:.2f} to {b['ratio_fabric'][1]:.2f}\nBethe-Hessian H(+/-r) + DC-SBM EM",
        highlight=True,
    )

    tb_bot = s1.shapes.add_textbox(Inches(0.55), Inches(5.38), Inches(12.23), Inches(1.45))
    tfb = tb_bot.text_frame
    tfb.word_wrap = True
    pb = tfb.paragraphs[0]
    pb.text = "Why Standard Workflows Misallocate 2027 Capital:"
    pb.font.name = "Calibri"
    pb.font.size = Pt(13)
    pb.font.bold = True
    pb.font.color.rgb = NAVY
    pb2 = tfb.add_paragraph()
    pb2.text = (
        "Applying raw-feature variance components or CV-Ridge on p > n predictors, Conditional FE Poisson or Pooled NB on the "
        "short overdispersed count panel, and Louvain or local-heuristic link predictors on the sparse partner graph triggers "
        "BP-6 (Lean-Base-Shard, CHF 4.6M) or BP-7 (Lean-Surge-Shard, CHF 7.8M) - under-provisioning compute fabric and deferring "
        "data scaling despite strong structural signal."
    )
    pb2.font.name = "Calibri"
    pb2.font.size = Pt(11.5)
    pb2.font.color.rgb = DARK
    pb2.space_before = Pt(4)

    # --- Slide 2: Ratified 8-Blueprint Matrix ---
    s2 = prs.slides.add_slide(blank)
    _chrome(s2, "Ratified PEP-2027 Blueprint Matrix Uniquely Selects BP-1 (CHF 8.4M)", 2, "deployment_blueprints_2027.xlsx (Ratified_Nov2026)")
    _add_table(
        s2, 0.55, 1.25, 12.23, 4.35,
        ["Code", "Blueprint Name", "CapEx (CHF M)", "Gate_Scale", "Gate_Load", "Gate_Fabric", "2027 Outcome"],
        [
            ["BP-1", "Atlas-Spine", "8.4", "AUTHORIZED [0.55, 0.90)", "Elastic [30.0, 55.0)", "Spine [2.50, 8.50)", "AUTHORIZED"],
            ["BP-2", "Atlas-Shard", "7.6", "AUTHORIZED [0.55, 0.90)", "Elastic [30.0, 55.0)", "Shards (< 2.50)", "Rejected (fabric misses)"],
            ["BP-3", "Base-Spine", "6.8", "AUTHORIZED [0.55, 0.90)", "Base (< 30.0)", "Non-Hold (< 8.50)", "Rejected (load misses)"],
            ["BP-4", "Surge-Spine", "10.6", "AUTHORIZED [0.55, 0.90)", "Surge (>= 55.0)", "Non-Hold (< 8.50)", "Rejected (load misses)"],
            ["BP-5", "Lean-Elastic-Spine", "5.9", "DEFERRED (< 0.55)", "Elastic [30.0, 55.0)", "Non-Hold (< 8.50)", "Rejected (scale misses)"],
            ["BP-6", "Lean-Base-Shard", "4.6", "DEFERRED (< 0.55)", "Base (< 30.0)", "Non-Hold (< 8.50)", "Rejected (rigorous std)"],
            ["BP-7", "Lean-Surge-Shard", "7.8", "DEFERRED (< 0.55)", "Surge (>= 55.0)", "Non-Hold (< 8.50)", "Rejected (direct raw)"],
            ["BP-8", "Quarantine-Audit-Hold", "3.2", "LEAKAGE_HOLD (>= 0.90)", "Any Tier", "Bipartite (>= 8.50)", "Rejected (over-spec)"],
        ],
        col_w=[0.95, 2.05, 1.35, 2.15, 1.85, 1.88, 2.0],
        highlight_row=1,
    )
    tb2 = s2.shapes.add_textbox(Inches(0.55), Inches(5.8), Inches(12.23), Inches(1.1))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = (
        "Governance authority: Ratified_Nov2026 supersedes archived Draft_Jul2026 per PEP-2027 §1.3 and December 2026 committee "
        "correspondence. Inclusive lower bounds (>=) govern all cutoffs; unrounded point estimates place BP-1 safely away from "
        "every tier boundary (+0.236 above 0.55, +11.05 above 30.0, +1.84 above 2.50)."
    )
    p.font.name = "Calibri"
    p.font.size = Pt(11.5)
    p.font.color.rgb = DARK

    # --- Slide 3: Step 1 Signal Ceiling ---
    s3 = prs.slides.add_slide(blank)
    _chrome(s3, f"Unlabeled Whitening Recovers R^2_pop = {g['r2_pop_disp']:.3f} and sigma_irred = {g['sigma_irred_disp']:.2f}", 3, "labeled_benchmark_2026.csv & production_feature_stream_2026.csv")
    s3.shapes.add_picture(_chart_step1(fig), Inches(0.45), Inches(1.18), width=Inches(8.3))
    _add_card(
        s3, 8.95, 1.25, 3.85, 5.45,
        "Step 1 Diagnosis (p = 460 > n = 400)",
        f"R^2_pop = {g['r2_pop_disp']:.3f}",
        (
            f"Irreducible SD: {g['sigma_irred_disp']:.2f} (band {b['sigma_irred'][0]:.2f}-{b['sigma_irred'][1]:.2f})\n"
            f"R^2_pop band: {b['r2_pop'][0]:.3f} to {b['r2_pop'][1]:.3f}\n\n"
            f"1. Settled 400 VERIFIED rows after dropping {c1['excluded_pending_qa']} PENDING_QA and {c1['excluded_superseded_revisions']} older revisions.\n\n"
            f"2. Top 56 unlabeled PCs carry {s1d['top56_var_share_pct']:.1f}% of feature variance but zero signal, causing raw-X REML (0.000), Lasso (0.000), PCR (0.000), and LOOCV/GCV Ridge (0.297) to collapse.\n\n"
            f"3. Whitening by 12,000-row Sigma_hat^(-1/2) raises marginal REML likelihood by +{s1d['dll_whitened_vs_raw']:.1f} nats; all valid likelihood, EigenPrism, and whitened MoM rivals hold inside [{b['r2_pop'][0]:.3f}, {b['r2_pop'][1]:.3f}]."
        ),
        highlight=False,
    )

    # --- Slide 4: Step 2 Dynamic Count Feedback ---
    s4 = prs.slides.add_slide(blank)
    _chrome(s4, f"Multiplicative GMM Pins Feedback gamma = {g['gamma_disp']:.3f} and M_5q = {g['m5q_disp']:.2f}", 4, "account_activity_panel_2026.csv")
    s4.shapes.add_picture(_chart_step2(fig), Inches(0.45), Inches(1.18), width=Inches(8.3))
    _add_card(
        s4, 8.95, 1.25, 3.85, 5.45,
        "Step 2 Diagnosis (N = 9,000, T = 4)",
        f"M_5q = {g['m5q_disp']:.2f}",
        (
            f"Elasticity gamma: {g['gamma_disp']:.3f} (band {b['gamma'][0]:.3f}-{b['gamma'][1]:.3f})\n"
            f"M_5q band: {b['m5q'][0]:.2f} to {b['m5q'][1]:.2f}\n\n"
            f"1. Settled 45,000 PRODUCTION rows (9,000 accounts x 5 quarters) after dropping {c2['excluded_pre_launch_trial_rows']} trial and {c2['excluded_superseded_postings']} superseded postings.\n\n"
            f"2. Zero-inflated period shocks ({s2d['zero_share_pct']:.1f}% zero quarters) and bimodal eta_i break both Conditional FE Poisson (17.68) and Poly3 CRE-NB (64.08), while Pooled NB explodes to 358.26.\n\n"
            f"3. Chamberlain/Wooldridge 2-step GMM passes Hansen J = {s2d['hansen_j']:.2f} ({s2d['hansen_df']} df); all valid Wooldridge, CUE, and BGW rivals hold inside [{b['m5q'][0]:.2f}, {b['m5q'][1]:.2f}]."
        ),
        highlight=False,
    )

    # --- Slide 5: Step 3 Sparse Partner Network ---
    s5 = prs.slides.add_slide(blank)
    _chrome(s5, f"Bethe-Hessian DC-SBM Forecasts {g['e_between_disp']:.1f} Cross vs {g['e_within_disp']:.1f} Internal Links ({g['ratio_fabric_disp']:.2f}x)", 5, "core_interaction_graph_2026.tsv & partner_onboarding_2026.sqlite")
    s5.shapes.add_picture(_chart_step3(fig), Inches(0.45), Inches(1.18), width=Inches(8.3))
    _add_card(
        s5, 8.95, 1.25, 3.85, 5.45,
        "Step 3 Diagnosis (GCC = 2,753 Nodes)",
        f"Ratio = {g['ratio_fabric_disp']:.2f}x",
        (
            f"E_within: {g['e_within_disp']:.1f} (band {b['e_within'][0]:.1f}-{b['e_within'][1]:.1f})\n"
            f"E_between: {g['e_between_disp']:.1f} (band {b['e_between'][0]:.1f}-{b['e_between'][1]:.1f})\n\n"
            f"1. Conformed {c3['active_unique_edges']} active edges (mean deg {c3['gcc_mean_degree']:.2f}, {c3['gcc_degree1_leaves']} leaves) and {c3['verified_probes']} verified probes.\n\n"
            f"2. Louvain merges disassortative roles (1.01x), unregularized Laplacian localizes on dangling leaves (1.01x), and local GBDT fails (1.05x).\n\n"
            f"3. Bethe-Hessian H(+/-r) yields exact {len(s3d['bh_pos_neg_eigs'])}+{len(s3d['bh_neg_neg_eigs'])} negative eigenvalues; all valid DC-SBM and 2027 volume-scaled rivals hold [{b['ratio_fabric'][0]:.2f}x, {b['ratio_fabric'][1]:.2f}x]."
        ),
        highlight=False,
    )

    # --- Slide 6: Conformation & Diagnostics ---
    s6 = prs.slides.add_slide(blank)
    _chrome(s6, "Archive Conformation and Internal Structural Diagnostics Across All Three Feeds", 6, "Settled 2026 KRONOS-7 Archives")
    _add_table(
        s6, 0.55, 1.25, 12.23, 4.9,
        ["Archive Feed", "Raw Rows", "Excluded / Cleaned", "Settled Analysis Sample", "Decisive Internal Diagnostic"],
        [
            [
                "Telemetry Scoring Benchmark + Unlabeled Stream",
                f"{c1['raw_labeled_rows']} lab / {c1['unlabeled_stream_rows']} unlab",
                f"{c1['excluded_pending_qa']} PENDING_QA; {c1['excluded_superseded_revisions']} superseded revision_utc",
                f"{c1['settled_labeled_rows']} labeled x {c1['feature_count']} feats + {c1['unlabeled_stream_rows']} unlabeled",
                f"Whitened REML beats raw-X REML by +{s1d['dll_whitened_vs_raw']:.1f} nats marginal log-likelihood",
            ],
            [
                "Quarterly Account Activity Panel (2025Q4-2026Q4)",
                f"{c2['raw_panel_rows']:,}",
                f"{c2['excluded_pre_launch_trial_rows']:,} PRE_LAUNCH_TRIAL; {c2['excluded_superseded_postings']} lower posting_seq",
                f"{c2['settled_panel_rows']:,} rows ({c2['settled_accounts']:,} accounts x 5 quarters)",
                f"Sequential H_(t-2) moments pass Hansen J = {s2d['hansen_j']:.2f} on {s2d['hansen_df']} df",
            ],
            [
                "Core Partner Graph & 2027 Onboarding Probes",
                f"{c3['raw_edge_rows']:,} edges / {c3['raw_probe_rows']:,} probes",
                f"{c3['excluded_decommissioned_edges']} DECOMMISSIONED; {c3['deduplicated_reversed_edges']} rev dups; {c3['excluded_timeout_probes']} TIMEOUT",
                f"{c3['active_unique_edges']:,} active edges (GCC {c3['gcc_nodes']:,}); {c3['verified_probes']:,} probes",
                f"Bethe-Hessian H(+r) {len(s3d['bh_pos_neg_eigs'])} neg eigs + H(-r) {len(s3d['bh_neg_neg_eigs'])} neg eig -> DC-SBM EM",
            ],
            [
                "Out-of-Scope & Archived Context Files",
                "4 files",
                "Draft_Jul2026, 2025 Review PDF, Gateway Latency CSV, Vendor Licenses XLSX",
                "Excluded from all 2027 gate calculations per PEP-2027 §1.2-§1.3",
                "Zero impact on committed estimates or blueprint authorization",
            ],
        ],
        col_w=[2.6, 1.55, 2.55, 2.45, 3.08],
    )

    # --- Slide 7: Alternative Specifications & Sensitivity ---
    s7 = prs.slides.add_slide(blank)
    _chrome(s7, "All Valid Specification Families Hold BP-1; Standard Shortcuts Flip Capital Tiers", 7, "rheinbogen_2027_statistical_audit.xlsx")
    _add_table(
        s7, 0.55, 1.25, 12.23, 5.1,
        ["Specification Package", "R^2_pop", "M_5q", "Fabric Ratio", "Blueprint", "CapEx (CHF M)"],
        [
            ["Committed: Whitened REML + Wooldridge 2-Step + Bethe-Hessian EM", f"{g['r2_pop_disp']:.3f}", f"{g['m5q_disp']:.2f}", f"{g['ratio_fabric_disp']:.2f}", "BP-1 (Atlas-Spine)", "8.4"],
            ["Valid Alt A: Minimax EigenPrism + Wooldridge 1-Step + Tau-Laplacian EM", f"{s1d['variants']['eigenprism_minimax']['r2_pop']:.3f}", f"{s2d['variants']['wooldridge_1s_std']['m5q']:.2f}", f"{s3d['variants']['tau10_em']['ratio']:.2f}", "BP-1 (Atlas-Spine)", "8.4"],
            ["Valid Alt B: Ledoit-Wolf Whitened + BGW 2-Step + Non-Backtracking EM", f"{s1d['variants']['whitened_reml_lw']['r2_pop']:.3f}", f"{s2d['variants']['scaled_ratio_2s_std']['m5q']:.2f}", f"{s3d['variants']['nb_em']['ratio']:.2f}", "BP-1 (Atlas-Spine)", "8.4"],
            ["Valid Alt C: 2-Block Whitened + Wooldridge Ext + Karrer-Newman Greedy", f"{s1d['variants']['whitened_2block_reml']['r2_pop']:.3f}", f"{s2d['variants']['wooldridge_2s_ext']['m5q']:.2f}", f"{s3d['variants']['bh_greedy']['ratio']:.2f}", "BP-1 (Atlas-Spine)", "8.4"],
            ["Miss Step 1 Only (Raw-X REML / LOOCV Ridge)", f"{s1d['rivals']['raw_reml']['r2_pop']:.3f}", f"{g['m5q_disp']:.2f}", f"{g['ratio_fabric_disp']:.2f}", "BP-5 (Lean-Elastic-Spine)", "5.9"],
            ["Miss Step 2 Only (Conditional FE Poisson / Poly3 CRE-NB)", f"{g['r2_pop_disp']:.3f}", f"{s2d['rivals']['fe_pois']['m5q']:.2f} / {s2d['rivals']['cre_nb']['m5q']:.2f}", f"{g['ratio_fabric_disp']:.2f}", "BP-3 (6.8M) / BP-4 (10.6M)", "6.8 / 10.6"],
            ["Miss Step 3 Only (Louvain / Config / Unreg Lap / GBDT)", f"{g['r2_pop_disp']:.3f}", f"{g['m5q_disp']:.2f}", f"{s3d['rivals']['louvain']['ratio']:.2f}", "BP-2 (Atlas-Shard)", "7.6"],
            ["Rigorous Standard (Raw-X REML + Cond FE Poisson + Louvain)", f"{s1d['rivals']['raw_reml']['r2_pop']:.3f}", f"{s2d['rivals']['fe_pois']['m5q']:.2f}", f"{s3d['rivals']['louvain']['ratio']:.2f}", "BP-6 (Lean-Base-Shard)", "4.6"],
            ["Direct Raw (LOOCV/GCV Ridge + Pooled NB + Configuration Model)", f"{s1d['rivals']['cv_ridge_raw']['r2_pop']:.3f}", f"{s2d['rivals']['pooled_nb']['m5q']:.2f}", f"{s3d['rivals']['config']['ratio']:.2f}", "BP-7 (Lean-Surge-Shard)", "7.8"],
        ],
        col_w=[4.9, 1.0, 1.4, 1.25, 2.38, 1.3],
        highlight_row=1,
    )

    # --- Slide 8: Governance Close-Out ---
    s8 = prs.slides.add_slide(blank)
    _chrome(s8, "2027 Authorization Summary and Implementation Readiness (BP-1, CHF 8.4M)", 8, "PEP-2027 & rheinbogen_2027_statistical_audit.xlsx")
    _add_card(
        s8, 0.55, 1.3, 5.9, 5.15,
        "Committed 2027 Authorization Package",
        f"{fig['decision']['blueprint_code']}: {fig['decision']['blueprint_name']} (CHF {fig['decision']['capex_chf_m']:.1f}M)",
        (
            "Effective Date: 1 January 2027 (As-of 31 December 2026)\n"
            "Binding Schedule: deployment_blueprints_2027.xlsx (Ratified_Nov2026)\n\n"
            f"- Data Scale Investment: AUTHORIZED (R^2_pop = {g['r2_pop_disp']:.3f} vs [0.55, 0.90); sigma_irred = {g['sigma_irred_disp']:.2f} score points).\n"
            f"- Compute Cluster Tier: Elastic-Cluster (gamma = {g['gamma_disp']:.3f}, 5-quarter trajectory M_5q = {g['m5q_disp']:.2f} vs [30.0, 55.0)).\n"
            f"- Interconnect Fabric: Cross-Tranche Spine (E_between = {g['e_between_disp']:.1f} vs E_within = {g['e_within_disp']:.1f}, ratio = {g['ratio_fabric_disp']:.2f}x vs [2.50, 8.50)).\n"
            f"- Capital Commitment: CHF {fig['decision']['capex_chf_m']:.1f} million authorized; BP-2 through BP-8 rejected."
        ),
        highlight=True,
    )
    _add_card(
        s8, 6.85, 1.3, 5.9, 5.15,
        "Audit Trail and Reproducibility Notes",
        "Zero Unpinned Forks",
        (
            "Backing Audit Workbook: rheinbogen_2027_statistical_audit.xlsx\n"
            "Six live-formula worksheets tie all gate tiers and BP-1 authorization directly to unrounded archive outputs.\n\n"
            "- Every primary estimate lies strictly inside its ratified tier with > 3x estimator-family spread margin.\n"
            "- +/-10% to +/-15% perturbations on each fitted input independently preserve Blueprint BP-1.\n"
            "- Deterministic seeds documented: KMeans = 4173, Louvain = 4173, GBDT = 41731, 5-fold CV = 4171.\n"
            "- Historical 2025 capacity review, API latency CSV, and vendor license schedule confirmed excluded."
        ),
        highlight=False,
    )

    pptx_path = os.path.join(out_dir, "rheinbogen_2027_blueprint_decision.pptx")
    prs.save(pptx_path)
    postprocess.normalize_pptx(
        pptx_path,
        creator="Silvia Ritter",
        last_by="Priscilla Stadelmann",
        created="2027-01-04T10:25:00Z",
        modified="2027-01-04T16:14:00Z",
        title="Rheinbogen Analytics AG - 2027 KRONOS-7 Blueprint Authorization",
        company=ORG_NAME,
    )
    return pptx_path


def build_deliverables(out_dir=GOLDEN_DIR):
    os.makedirs(out_dir, exist_ok=True)
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    x_path = _build_excel(fig, out_dir)
    p_path = _build_pptx(fig, out_dir)
    print(f"deliver.py: wrote {os.path.basename(x_path)} and {os.path.basename(p_path)}")


if __name__ == "__main__":
    build_deliverables()
