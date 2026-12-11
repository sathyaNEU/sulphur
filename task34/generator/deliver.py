#!/usr/bin/env python3
"""task34/generator/deliver.py: Build all three requested golden deliverables under task34/golden/
strictly from generator/figures.json, polished per golden-realism and normalized via postprocess.py
(normalize_ooxml, normalize_pptx, own_mtimes; PNG charts with Software=None):
  1. regional_pd_and_spread_2027.csv
  2. svealand_sme_allocation_2027.xlsx
  3. svealand_credit_committee_2027.pptx
"""
import csv
import io
import json
import os
import re
import shutil
import sys
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

GF = WD.GOLDEN_FILES
REGIONS = WD.REGIONS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_csv(golden_dir, fig):
    out_path = os.path.join(golden_dir, GF["csv"])
    fields = [
        "rank", "region_code", "region_name", "margin_2027_bps",
        "wc_pd_2027_pct", "tl_pd_2027_pct", "cre_pd_2027_pct",
        "total_el_2027_bps", "net_credit_spread_2027_bps",
        "clears_200bps_hurdle", "funding_decision", "allocated_sleeve_sekm",
    ]
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for rec in fig["region_table"]:
            w.writerow([
                rec["rank"],
                rec["region_code"],
                rec["region_name"],
                f"{rec['margin_2027_bps']:.1f}",
                f"{rec['wc_pd_2027_pct']:.3f}",
                f"{rec['tl_pd_2027_pct']:.3f}",
                f"{rec['cre_pd_2027_pct']:.3f}",
                f"{rec['total_el_bps']:.2f}",
                f"{rec['net_spread_2027_bps']:.2f}",
                "YES" if rec["clears_200bps_hurdle"] else "NO",
                rec["funding_decision"],
                f"{rec['allocated_sleeve_sekm']:.1f}",
            ])
    return out_path


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    tint_fund = PatternFill("solid", fgColor="E6F4EA")
    tint_run = PatternFill("solid", fgColor="EBF3FA")
    tint_call = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med_top = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med_top, bottom=med_top)

    def _style_table(ws, start_row, headers, rows, widths, num_fmts=None, hi_rows=None, run_rows=None, total_last=False):
        num_fmts = num_fmts or {}
        hi_rows = hi_rows or set()
        run_rows = run_rows or set()
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(start_row, ci, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[start_row].height = 28
        for idx, row in enumerate(rows):
            ri = start_row + 1 + idx
            is_tot = total_last and (idx == len(rows) - 1)
            is_hi = idx in hi_rows
            is_run = idx in run_rows
            fill = tot_fill if is_tot else (tint_fund if is_hi else (tint_run if is_run else (zebra if idx % 2 == 1 else None)))
            for ci, val in enumerate(row, start=1):
                c = ws.cell(ri, ci, val)
                c.font = f_bold if (is_tot or (is_hi and ci in (1, 2, len(headers) - 1, len(headers)))) else f_body
                if fill:
                    c.fill = fill
                c.border = bdr_tot if is_tot else bdr
                if ci in num_fmts:
                    c.number_format = num_fmts[ci]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
        ws.freeze_panes = f"A{start_row + 1}"

    rtab = fig["region_table"]
    # Map region code -> row index on channel tabs (rows 5..11 in sorted rtab order)
    # Using exact same row ordering across Allocation_Summary and channel tabs keeps formulas transparent.

    # --- Sheet 1: Allocation_Summary ---
    ws0 = wb.active
    ws0.title = "Allocation_Summary"
    ws0["A1"] = "Svealand Kredit- och Handelsbank AB | 2027 SME Credit-Expansion Capital Allocation (SKH-CRD-2027)"
    ws0["A1"].font = f_title
    ws0["A2"] = (
        "Allocation Call: Fund Linkoping (LNK), Uppsala (UPP), and Malmo (MLM) with equal SEK 300.0 million sleeves "
        "(SEK 900.0 million total) under SKH-CRD-2027, naming Umea (UME) as nearest runner-up and declining Orebro (ORB), "
        "Karlstad (KRL), and Jonkoping (JNK) rather than funding ORB, JNK, and KRL as standard scorecards indicate."
    )
    ws0["A2"].font = f_call
    ws0["A2"].fill = tint_call
    ws0.merge_cells("A2:L2")
    ws0.row_dimensions[2].height = 30
    ws0["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    sum_headers = [
        "Desk Code", "Regional Desk", "2027 Margin (bps)",
        "WC PD 2027 (%)", "TL PD 2027 (%)", "CRE PD 2027 (%)",
        "Total EL (bps)", "Net Credit Spread (bps)", "Rank",
        "200 bps Screen", "Funding Decision", "Allocated Sleeve (SEK M)",
    ]
    sum_rows = []
    cached = {}
    for idx, rec in enumerate(rtab):
        re_i = 5 + idx
        sum_rows.append([
            rec["region_code"],
            rec["region_name"],
            rec["margin_2027_bps"],
            f"=Step1_WC_Depletion!C{re_i}",
            f"=Step2_TL_HMM_Deconv!C{re_i}",
            f"=Step3_CRE_Parent_Wall!C{re_i}",
            f"=100*(0.35*0.65*D{re_i}+0.35*0.60*E{re_i}+0.30*0.56*F{re_i})",
            f"=C{re_i}-G{re_i}",
            f"=RANK(H{re_i},$H$5:$H$11)",
            f'=IF(H{re_i}>=200,"PASS","FAIL")',
            f'=IF(AND(H{re_i}>=200,I{re_i}<=3),"FUND",IF(I{re_i}=4,"RUNNER_UP","DECLINE"))',
            f"=IF(AND(H{re_i}>=200,I{re_i}<=3),300,0)",
        ])
        el_v = 100.0 * (0.35 * 0.65 * rec["wc_pd_2027_pct"] + 0.35 * 0.60 * rec["tl_pd_2027_pct"] + 0.30 * 0.56 * rec["cre_pd_2027_pct"])
        ns_v = rec["margin_2027_bps"] - el_v
        cached[f"D{re_i}"] = (f"{rec['wc_pd_2027_pct']:.3f}", False)
        cached[f"E{re_i}"] = (f"{rec['tl_pd_2027_pct']:.3f}", False)
        cached[f"F{re_i}"] = (f"{rec['cre_pd_2027_pct']:.3f}", False)
        cached[f"G{re_i}"] = (f"{el_v:.2f}", False)
        cached[f"H{re_i}"] = (f"{ns_v:.2f}", False)
        cached[f"I{re_i}"] = (str(rec["rank"]), False)
        cached[f"J{re_i}"] = ("PASS" if rec["clears_200bps_hurdle"] else "FAIL", True)
        cached[f"K{re_i}"] = (rec["funding_decision"], True)
        cached[f"L{re_i}"] = (f"{rec['allocated_sleeve_sekm']:.1f}", False)

    sum_rows.append([
        "SUMMARY", "Equal-Weighted Mean / Total Budget",
        "=AVERAGE(C5:C11)", "=AVERAGE(D5:D11)", "=AVERAGE(E5:E11)", "=AVERAGE(F5:F11)",
        "=AVERAGE(G5:G11)", "=AVERAGE(H5:H11)", "", "", "3 Funded Sleeves", "=SUM(L5:L11)",
    ])
    cached["C12"] = (f"{sum(r['margin_2027_bps'] for r in rtab)/7.0:.1f}", False)
    cached["D12"] = (f"{sum(r['wc_pd_2027_pct'] for r in rtab)/7.0:.3f}", False)
    cached["E12"] = (f"{sum(r['tl_pd_2027_pct'] for r in rtab)/7.0:.3f}", False)
    cached["F12"] = (f"{sum(r['cre_pd_2027_pct'] for r in rtab)/7.0:.3f}", False)
    cached["G12"] = (f"{sum(r['total_el_bps'] for r in rtab)/7.0:.2f}", False)
    cached["H12"] = (f"{sum(r['net_spread_2027_bps'] for r in rtab)/7.0:.2f}", False)
    cached["L12"] = (f"{sum(r['allocated_sleeve_sekm'] for r in rtab):.1f}", False)

    _style_table(
        ws0, 4, sum_headers, sum_rows,
        [11, 22, 16, 14, 14, 15, 14, 19, 8, 14, 16, 19],
        num_fmts={3: "0.0", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.00", 8: "0.00", 9: "0", 12: "#,##0.0"},
        hi_rows={0, 1, 2}, run_rows={3}, total_last=True,
    )
    ws0["A14"] = (
        f"Notes: Computed from closed 2022 to 2026 archives (books close 31 December 2026; freeze 12 January 2027) under "
        f"SKH-CRD-2027 APPROVED_2027 margins and M_2027 = 0.00. Top-3 clearance over runner-up UME is {fig['golden_top3_gap_bps']:.2f} bps "
        f"(minimum {fig['cartesian_min_top3_gap_bps']:.2f} bps across all {fig['cartesian_variant_count']:,} Cartesian variants; 0 flips)."
    )
    ws0["A14"].font = f_note

    # --- Sheet 2: Step1_WC_Depletion ---
    ws1 = wb.create_sheet("Step1_WC_Depletion")
    ws1["A1"] = "Independent Step 1: 2027 SME Working-Capital Expansion PD (%) Under Finite Deposit-Pool Depletion"
    ws1["A1"].font = f_title
    f1d = fig["falsification"]["F1_wc_penetration_gap_pp"]
    ws1["A2"] = (
        f"Probit GLM in inverse-normal cumulative penetration Phi^-1(q) integrated over each (region x UC-tier) 2027 interval "
        f"[q_end26, q_end27] at M_2027 = 0.00 (10-node Gauss-Legendre). F1 closed-archive 2025-26 T1/T2 penetration gap: "
        f"observed {f1d['obs']:.2f} pp vs golden {f1d['golden']:.2f} pp (reflex {f1d['reflex']:.2f} pp; rigorous {f1d['rigorous']:.2f} pp)."
    )
    ws1["A2"].font = f_note
    c1_rows = []
    rt = fig["routes"]
    ps = fig["step1_diag"]["pen_summary"]
    for rec in rtab:
        r = rec["region_code"]
        p = ps[r]
        c1_rows.append([
            r, rec["region_name"], rec["wc_pd_2027_pct"],
            rec["wc_band_pct"][0], rec["wc_band_pct"][1],
            p["eligible_u"], p["q_pre22"], p["q_end26"], p["q_end27"], p["planned_n27"],
            rt["reflex"]["wc"][r], rt["rigorous"]["wc"][r], rt["ofs_S1"]["wc"][r],
        ])
    _style_table(
        ws1, 4,
        ["Desk Code", "Regional Desk", "Golden WC PD (%)", "Band Low (%)", "Band High (%)",
         "Eligible SMEs", "Pre-2022 q", "End-2026 q", "End-2027 q", "Planned 2027 n",
         "Pooled Reflex (%)", "Rigorous Vintage (%)", "Wave-Only Shortcut (%)"],
        c1_rows, [11, 14, 15, 13, 13, 13, 11, 11, 11, 14, 16, 18, 20],
        num_fmts={3: "0.000", 4: "0.000", 5: "0.000", 6: "#,##0", 7: "0.0%", 8: "0.0%", 9: "0.0%", 10: "#,##0", 11: "0.000", 12: "0.000", 13: "0.000"},
        hi_rows={0, 4},
    )

    # --- Sheet 3: Step2_TL_HMM_Deconv ---
    ws2 = wb.create_sheet("Step2_TL_HMM_Deconv")
    ws2["A1"] = "Independent Step 2: 2027 Active SME Term-Loan Portfolio PD (%) via 4-State HMM Deconvolution"
    ws2["A1"].font = f_title
    d2 = fig["step2_diag"]
    f2d = fig["falsification"]["F2_tl_ck_excess_diag_pp"]
    ws2["A2"] = (
        f"4-state latent transition T4 and latent grade PDs {d2['d_latent_pct']}% fitted on 2022-2025 cohorts; region-specific "
        f"2026 symmetric ordinal noise fitted on Q1-Q4 2026 paths. F2 CK excess 2-step diagonal return (LNK/JNK): "
        f"observed {f2d['obs']:.2f} pp vs golden {f2d['golden']:.2f} pp (shortcuts 0.00 pp); SF12 sym-vs-asym delta LL = {d2['sf12_delta_ll_total']:.1f}."
    )
    ws2["A2"].font = f_note
    c2_rows = []
    for rec in rtab:
        r = rec["region_code"]
        c2_rows.append([
            r, rec["region_name"], rec["tl_pd_2027_pct"],
            rec["tl_band_pct"][0], rec["tl_band_pct"][1],
            d2["eps_2026_hats"][r], d2["ck_obs_pp"][r], d2["ck_golden_pp"][r],
            rt["reflex"]["tl"][r], rt["rigorous"]["tl"][r], rt["ofs_S2"]["tl"][r],
        ])
    _style_table(
        ws2, 4,
        ["Desk Code", "Regional Desk", "Golden TL PD (%)", "Band Low (%)", "Band High (%)",
         "2026 Noise eps_hat", "Obs CK Excess (pp)", "HMM CK Excess (pp)",
         "Empirical Q4 Reflex (%)", "4Q Lagged Rigorous (%)", "Median-Grade Shortcut (%)"],
        c2_rows, [11, 14, 15, 13, 13, 17, 17, 17, 20, 20, 22],
        num_fmts={3: "0.000", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.00", 8: "0.00", 9: "0.000", 10: "0.000", 11: "0.000"},
        hi_rows={1, 6},
    )

    # --- Sheet 4: Step3_CRE_Parent_Wall ---
    ws3 = wb.create_sheet("Step3_CRE_Parent_Wall")
    ws3["A1"] = "Independent Step 3: 2027 Commercial Real Estate SPV Portfolio PD (%) Under Parent Pre-Maturity Walls"
    ws3["A1"].font = f_title
    d3 = fig["step3_diag"]
    f3d = fig["falsification"]["F3_cre_premat_gap_pp"]
    ws3["A2"] = (
        f"Joint Gaussian lead-time kernel MLE on consolidated parent-group unrefinanced debt maturities across dq=1..8 "
        f"(peaking 3 to 15 months ahead). F3 closed-archive 2022-25 next-year Q1-Q3 vs same-year Q1-Q2 shortfall gap: "
        f"observed {f3d['obs']:.2f} pp vs golden {f3d['golden']:.2f} pp (reflex {f3d['reflex']:.2f} pp; rigorous {f3d['rigorous']:.2f} pp)."
    )
    ws3["A2"].font = f_note
    c3_rows = []
    for rec in rtab:
        r = rec["region_code"]
        ws_r = d3["wall_summary"][r]
        c3_rows.append([
            r, rec["region_name"], rec["cre_pd_2027_pct"],
            rec["cre_band_pct"][0], rec["cre_band_pct"][1],
            ws_r["n_spv_2026q4"], ws_r["share_q12_2027_shortfall_pct"], ws_r["share_q1_q3_2028_shortfall_pct"],
            rt["reflex"]["cre"][r], rt["rigorous"]["cre"][r], rt["ofs_S3"]["cre"][r],
        ])
    _style_table(
        ws3, 4,
        ["Desk Code", "Regional Desk", "Golden CRE PD (%)", "Band Low (%)", "Band High (%)",
         "Performing SPVs Dec-26", "Q1-Q2 2027 Wall Share (%)", "Q1-Q3 2028 Wall Share (%)",
         "Standalone SPV Reflex (%)", "Same-Year Rigorous (%)", "Raw 24m Debt Shortcut (%)"],
        c3_rows, [11, 14, 16, 13, 13, 20, 22, 22, 22, 20, 22],
        num_fmts={3: "0.000", 4: "0.000", 5: "0.000", 6: "#,##0", 7: "0.0", 8: "0.0", 9: "0.000", 10: "0.000", 11: "0.000"},
        hi_rows={2, 5},
    )

    # --- Sheet 5: Archive_Falsification ---
    ws4 = wb.create_sheet("Archive_Falsification")
    ws4["A1"] = "Closed-Archive Empirical Consistency Diagnostics F1, F2, and F3 (SKH-CRD-2027 Section 4.1)"
    ws4["A1"].font = f_title
    fal = fig["falsification"]
    g_comp = fal["composite_mae_pp"]["golden"]
    f_rows = [
        ["Observed Historical Archive Statistic", fal["F1_wc_penetration_gap_pp"]["obs"], fal["F2_tl_ck_excess_diag_pp"]["obs"], fal["F3_cre_premat_gap_pp"]["obs"], 0.0, "Closed-archive empirical target"],
        ["Golden (three latent credit models)", fal["F1_wc_penetration_gap_pp"]["golden"], fal["F2_tl_ck_excess_diag_pp"]["golden"], fal["F3_cre_premat_gap_pp"]["golden"], g_comp, "PASS (lowest error across F1, F2, F3)"],
        ["Rigorous standard scorecards", fal["F1_wc_penetration_gap_pp"]["rigorous"], fal["F2_tl_ck_excess_diag_pp"]["rigorous"], fal["F3_cre_premat_gap_pp"]["rigorous"], fal["composite_mae_pp"]["rigorous"], f"REFUTED ({fal['composite_mae_pp']['rigorous']/g_comp:.1f}x worse)"],
        ["Reflex Basel IRB single-book scorecards", fal["F1_wc_penetration_gap_pp"]["reflex"], fal["F2_tl_ck_excess_diag_pp"]["reflex"], fal["F3_cre_premat_gap_pp"]["reflex"], fal["composite_mae_pp"]["reflex"], f"REFUTED ({fal['composite_mae_pp']['reflex']/g_comp:.1f}x worse)"],
        ["Direct raw historical regional averages", fal["F1_wc_penetration_gap_pp"]["direct"], fal["F2_tl_ck_excess_diag_pp"]["direct"], fal["F3_cre_premat_gap_pp"]["direct"], fal["composite_mae_pp"]["direct"], f"REFUTED ({fal['composite_mae_pp']['direct']/g_comp:.1f}x worse)"],
        ["One-fact partial fixes (wave-only / median / raw 24m)", fal["F1_wc_penetration_gap_pp"]["one_fact"], fal["F2_tl_ck_excess_diag_pp"]["one_fact"], fal["F3_cre_premat_gap_pp"]["one_fact"], fal["composite_mae_pp"]["one_fact"], f"REFUTED ({fal['composite_mae_pp']['one_fact']/g_comp:.1f}x worse)"],
        ["Generous over-correction", fal["F1_wc_penetration_gap_pp"]["generous"], fal["F2_tl_ck_excess_diag_pp"]["generous"], fal["F3_cre_premat_gap_pp"]["generous"], fal["composite_mae_pp"]["generous"], f"REFUTED ({fal['composite_mae_pp']['generous']/g_comp:.1f}x worse)"],
    ]
    _style_table(
        ws4, 3,
        ["Model Route", "F1: WC 25-26 Pen Gap (pp)", "F2: TL 2026 CK Excess (pp)",
         "F3: CRE Pre-Mat Gap (pp)", "Composite MAE (pp)", "SKH-CRD-2027 Sec 4.1 Verdict"],
        f_rows, [46, 23, 23, 23, 19, 32],
        num_fmts={2: "0.00", 3: "0.00", 4: "0.00", 5: "0.000"},
        hi_rows={1},
    )

    # --- Sheet 6: Variant_Battery ---
    ws5 = wb.create_sheet("Variant_Battery")
    ws5["A1"] = f"Multi-Family Sensitivity Battery (13 x 13 x 13 = {fig['cartesian_variant_count']:,} Cartesian Combinations, {fig['cartesian_flips']} Flips)"
    ws5["A1"].font = f_title
    vb_rows = []
    for item in fig["single_step_variants"]:
        vb_rows.append([item["step"].upper(), item["name"]] + [item["values"][r] for r in REGIONS])
    _style_table(
        ws5, 3, ["Step", "Estimator Specification"] + REGIONS, vb_rows,
        [10, 26] + [11] * len(REGIONS),
        num_fmts={i: "0.000" for i in range(3, 3 + len(REGIONS))},
    )

    # --- Sheet 7: Rival_Routes_Audit ---
    ws6 = wb.create_sheet("Rival_Routes_Audit")
    ws6["A1"] = "Rival and Shortcut Route Audit: 2027 Regional Net Credit Spreads (bps) and Top-3 Call"
    ws6["A1"].font = f_title
    rr_rows = []
    for rkey, rlabel in [
        ("golden", "Golden (all 3 latent credit models)"),
        ("S1_dropped", "Drop Step 1 alone (pooled WC scorecard)"),
        ("S2_dropped", "Drop Step 2 alone (empirical Q4 TL PD)"),
        ("S3_dropped", "Drop Step 3 alone (standalone SPV CRE)"),
        ("reflex", "Reflex route (all 3 standard IRB scorecards)"),
        ("rigorous", "Rigorous route (vintage WC, 4Q-lag TL, same-yr CRE)"),
        ("direct", "Direct raw historical default averages"),
        ("calibrated", "Calibrated close-out scaling"),
        ("cutoff", "Threshold cutoff filters"),
        ("generous", "Generous over-correction"),
        ("ofs_S1", "One-fact Step 1 (wave-only without pre-2022)"),
        ("ofs_S2", "One-fact Step 2 (4Q median grade)"),
        ("ofs_S3", "One-fact Step 3 (raw 24m parent debt)"),
    ]:
        rd = rt[rkey]
        rr_rows.append([rlabel, ", ".join(rd["call"])] + [rd["net_spread_bps"][r] for r in REGIONS])
    _style_table(
        ws6, 3, ["Route", "Top-3 Funded Call"] + REGIONS, rr_rows,
        [44, 18] + [11] * len(REGIONS),
        num_fmts={i: "0.00" for i in range(3, 3 + len(REGIONS))},
        hi_rows={0},
    )

    # --- Sheet 8: Filing_Conventions ---
    ws7 = wb.create_sheet("Filing_Conventions")
    ws7["A1"] = "SKH-CRD-2027 Governance Conventions, Exclusions, and Archive Reconciliation Controls"
    ws7["A1"].font = f_title
    am = fig["archive_meta"]
    conv_rows = [
        ["Books close and archive freeze", "Portfolio books close 31 December 2026; archive freeze 12 January 2027; workbook compiled 14 January 2027"],
        ["Governing standard and supersession", "SKH-CRD-2027 APPROVED_2027 (ratified 14 Dec 2026) margins, weights (0.35/0.35/0.30), LGDs (0.65/0.60/0.56), 200 bps hurdle, SEK 900M / 3 x SEK 300M rule, and M_2027 = 0.00 supersede DRAFT_2026"],
        ["Scope exclusions (Sec 1.2 & 3.3)", "Excluded branch_staffing_and_premises_2026.csv and retail_mortgage_arrears_benchmark_2026.xlsx; CRE active book scoped strictly to performing_status = PERFORMING"],
        ["Archive 1 (WC) conformance", f"Deduplicated {am['wc_waves_unique']:,} unique 2022-2026 WC originations (from {am['wc_waves_raw']:,} raw rows), reconciled to 21 deposit universe cells and {am['wc_unbanked_rows']:,} unbanked Dec-2026 SMEs"],
        ["Archive 2 (TL) conformance", f"Deduplicated {am['tl_hist_unique']:,} closed 2022-2025 loan-years and {am['tl_2026_unique']:,} active 2026 SME term loans across G1-G4 quarterly paths"],
        ["Archive 3 (CRE) conformance", f"Deduplicated {am['cre_hist_unique']:,} 2022-2025 SPV-years and {am['cre_book26_rows']:,} performing Dec-2026 SPVs linked across {am['cre_parents_rows']:,} parent-year snapshots and {am['cre_maturity_rows']:,} quarterly maturity entries"],
        ["Reproducibility and stability", f"Deterministic BFGS MLE / quadrature estimators (zero simulation noise in estimation; data seed {fig['seed']}); 0/{fig['cartesian_variant_count']:,} Cartesian flips (min clearance {fig['cartesian_min_top3_gap_bps']:.2f} bps) and 6/6 +/-10% channel perturbations hold UPP, LNK, MLM"],
    ]
    _style_table(ws7, 3, ["Control Area", "Applied SKH-CRD-2027 Basis"], conv_rows, [32, 102])

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)

    # Inject exact cached values into Allocation_Summary formula cells before postprocess normalization
    with zipfile.ZipFile(out_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm == "xl/worksheets/sheet1.xml":
            s = data.decode("utf-8")
            for cref, (val, is_str) in cached.items():
                if is_str:
                    s = re.sub(
                        rf'(<c r="{cref}"[^>]*)><f>([^<]*)</f>(?:<v>[^<]*</v>)?</c>',
                        rf'\g<1> t="str"><f>\g<2></f><v>{val}</v></c>',
                        s,
                    )
                else:
                    s = re.sub(
                        rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                        rf'\g<1><v>{val}</v>\g<2>',
                        s,
                    )
            data = s.encode("utf-8")
        new_items.append((nm, data))
    with zipfile.ZipFile(out_path, "w") as zout:
        for nm, data in new_items:
            zout.writestr(nm, data)

    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["modelling_head"][0],
        last_by=WD.PERSONAS["ccro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Svealand 2027 SME Credit-Expansion Allocation and PD Modeling Workbook",
        excel=True,
        company=WD.ORG_NAME,
    )
    return out_path


def _make_spread_chart_png(fig):
    rows = list(reversed(fig["region_table"]))
    labels = [f"{r['region_code']} ({r['region_name']})" for r in rows]
    ns = np.array([r["net_spread_2027_bps"] for r in rows])
    sp = np.array([r["family_spread_bps"] for r in rows])
    cols = [
        "#1B365D" if r["funding_decision"] == "FUND" else ("#2A7B88" if r["funding_decision"] == "RUNNER_UP" else "#94A3B8")
        for r in rows
    ]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(9.2, 4.4), dpi=180)
    y = np.arange(len(rows))
    ax.barh(y, ns, height=0.56, color=cols, xerr=sp, error_kw={"ecolor": "#334155", "capsize": 3, "lw": 1.1})
    ax.axvline(200.0, color="#B91C1C", linestyle="--", linewidth=1.6, label="SKH-CRD-2027 200 bps Screen")

    for yi, r in enumerate(rows):
        tag = "  [FUND SEK 300M]" if r["funding_decision"] == "FUND" else ("  [Runner-Up]" if r["funding_decision"] == "RUNNER_UP" else "  [Decline]")
        ax.text(r["net_spread_2027_bps"] + r["family_spread_bps"] + 4.5, yi, f"{r['net_spread_2027_bps']:.2f} bps{tag}",
                va="center", fontsize=8.5, fontweight="bold" if r["funding_decision"] == "FUND" else "normal",
                color="#1B365D" if r["funding_decision"] == "FUND" else "#334155")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.2, fontweight="bold")
    ax.set_xlim(0, 395)
    ax.set_xlabel("2027 Risk-Adjusted Net Credit Spread (bps; error bars show 52-variant max spread)", fontsize=8.8)
    ax.set_title(
        f"Linkoping, Uppsala, and Malmo Lead 2027 Net Credit Spreads by {fig['golden_top3_gap_bps']:.2f} bps Over Runner-Up Umea",
        fontsize=10.0, fontweight="bold", pad=10, color="#1B365D",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_channel_comparison_png(fig, step_idx):
    rt = fig["routes"]
    regs = ["LNK", "UPP", "MLM", "UME", "ORB", "KRL", "JNK"]
    x = np.arange(len(regs))
    w = 0.26

    if step_idx == 1:
        g = [fig["step1_golden"][r] for r in regs]
        rf = [rt["reflex"]["wc"][r] for r in regs]
        rg = [rt["rigorous"]["wc"][r] for r in regs]
        title = "Working-Capital 2027 PD (%): Finite-Pool Depletion vs Standard IRB Scorecards"
        lbls = ("Golden (Depletion Probit)", "Rigorous (Vintage IRB)", "Reflex (Pooled IRB)")
    elif step_idx == 2:
        g = [fig["step2_golden"][r] for r in regs]
        rf = [rt["reflex"]["tl"][r] for r in regs]
        rg = [rt["rigorous"]["tl"][r] for r in regs]
        title = "Active Term-Loan 2027 PD (%): 4-State HMM Deconvolution vs Observed-Grade Scorecards"
        lbls = ("Golden (4-State HMM)", "Rigorous (4Q-Lag Logit)", "Reflex (Empirical Q4)")
    else:
        g = [fig["step3_golden"][r] for r in regs]
        rf = [rt["reflex"]["cre"][r] for r in regs]
        rg = [rt["rigorous"]["cre"][r] for r in regs]
        title = "Commercial Real Estate SPV 2027 PD (%): Parent Pre-Maturity Wall vs Standalone / Same-Year"
        lbls = ("Golden (Lead-Time Kernel)", "Rigorous (Same-Yr 2027)", "Reflex (Standalone SPV)")

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(9.0, 3.35), dpi=180)
    ax.bar(x - w, g, width=w, color="#1B365D", label=lbls[0])
    ax.bar(x, rg, width=w, color="#2A7B88", label=lbls[1])
    ax.bar(x + w, rf, width=w, color="#C85A32", label=lbls[2])
    for xi, gv in zip(x, g):
        ax.text(xi - w, gv + 0.25, f"{gv:.2f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1B365D")
    ax.set_xticks(x)
    ax.set_xticklabels(regs, fontsize=9.0, fontweight="bold")
    ax.set_ylabel("Projected 2027 12-Month PD (%)", fontsize=8.8)
    ax.set_ylim(0, max(max(g), max(rf), max(rg)) * 1.18)
    ax.set_title(title, fontsize=9.8, fontweight="bold", color="#1B365D", pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.8)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_falsification_png(fig):
    fal = fig["falsification"]["composite_mae_pp"]
    rt = fig["routes"]
    keys = ["golden", "rigorous", "direct", "one_fact", "reflex", "generous"]
    labels = ["Golden\n(Latent)", "Rigorous\n(Standard)", "Direct\n(Raw Hist)", "One-Fact\n(Partial)", "Reflex\n(Pooled)", "Generous\n(Over-Corr)"]
    vals = [fal[k] for k in keys]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.65), dpi=180)

    # Left panel: Golden vs Rigorous net spreads on the 6 open desks
    open_r = ["UPP", "LNK", "MLM", "ORB", "KRL", "JNK"]
    x1 = np.arange(len(open_r))
    ax1.bar(x1 - 0.18, [rt["golden"]["net_spread_bps"][r] for r in open_r], width=0.35, color="#1B365D", label="Golden Net Spread")
    ax1.bar(x1 + 0.18, [rt["rigorous"]["net_spread_bps"][r] for r in open_r], width=0.35, color="#C85A32", label="Rigorous Standard Shortcut")
    ax1.axhline(200.0, color="#64748B", linestyle="--", linewidth=1.1)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(open_r, fontsize=8.5, fontweight="bold")
    ax1.set_ylabel("2027 Net Credit Spread (bps)", fontsize=8.5)
    ax1.set_title("Standard Scorecards Invert the Top-3 Slate", fontsize=9.4, fontweight="bold", color="#1B365D")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor="white")

    # Right panel: Composite archive falsification MAE (pp)
    x2 = np.arange(len(keys))
    cols = ["#2A7B88"] + ["#C85A32"] * 5
    bars = ax2.bar(x2, vals, width=0.58, color=cols)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels, fontsize=7.4)
    ax2.set_ylim(0, max(vals) * 1.16)
    ax2.set_ylabel("Composite F1-F3 Archive MAE (pp)", fontsize=8.5)
    ax2.set_title("Closed-Archive Consistency (SKH-CRD-2027 Sec 4.1)", fontsize=9.4, fontweight="bold", color="#1B365D")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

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

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    SLATE = RGBColor(0x47, 0x55, 0x69)
    TEXT = RGBColor(0x11, 0x18, 0x27)
    LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)

    def _header(slide, title, snum):
        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(12.2), Inches(0.72))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(20.5)
        p.font.bold = True
        p.font.color.rgb = NAVY
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.2), Inches(0.28))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Svealand Kredit- och Handelsbank AB  |  SKH-CRD-2027 Credit Governance Board  |  Books Close 31 Dec 2026  |  Slide {snum} of 6"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _prose(slide, left, top, width, height, items, pt=12.2):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name = "Calibri"
            p.font.size = Pt(pt)
            p.font.color.rgb = TEXT
            p.space_after = Pt(6)

    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    ns_g = rt["golden"]["net_spread_bps"]

    # Slide 1: Funding Call + Regional Spread Chart
    s1 = prs.slides.add_slide(blank)
    _header(s1, "Fund Linkoping, Uppsala, and Malmo at SEK 300M Each Under SKH-CRD-2027 (Runner-Up Umea)", 1)
    _prose(s1, 0.55, 1.05, 12.2, 0.85, [
        f"Board Call: Allocate the SEK 900 million 2027 SME credit-expansion budget in three equal SEK 300 million sleeves to "
        f"Linkoping ({ns_g['LNK']:.2f} bps), Uppsala ({ns_g['UPP']:.2f} bps), and Malmo ({ns_g['MLM']:.2f} bps), naming Umea "
        f"({ns_g['UME']:.2f} bps) as nearest runner-up and declining Orebro ({ns_g['ORB']:.2f}), Karlstad ({ns_g['KRL']:.2f}), "
        f"and Jonkoping ({ns_g['JNK']:.2f}) rather than funding ORB, JNK, and KRL as standard scorecards indicate.",
    ], pt=12.4)
    s1.shapes.add_picture(_make_spread_chart_png(fig), Inches(1.0), Inches(1.98), width=Inches(11.3))

    # Slide 2: Step 1 WC
    s2 = prs.slides.add_slide(blank)
    ps = fig["step1_diag"]["pen_summary"]
    _header(s2, f"Working Capital: Deposit-Pool Depletion Lifts Orebro to {g1['ORB']:.3f}% and Keeps Uppsala at {g1['UPP']:.3f}%", 2)
    s2.shapes.add_picture(_make_channel_comparison_png(fig, 1), Inches(0.85), Inches(1.05), width=Inches(11.5))
    _prose(s2, 0.55, 5.15, 12.2, 1.85, [
        f"Mechanism: Branch relationship screening depletes unobserved cash-flow quality as cumulative pool penetration q rises across pre-2022 legacy banked firms and 2022-2026 waves. Orebro's planned 2027 expansion jumps cumulative penetration from {ps['ORB']['q_end26_pct']:.1f}% to {ps['ORB']['q_end27_pct']:.1f}% (marginal PD {g1['ORB']:.3f}%, band {b1['ORB'][0]:.3f}-{b1['ORB'][1]:.3f}%), whereas Uppsala remains lightly penetrated ({ps['UPP']['q_end26_pct']:.1f}% to {ps['UPP']['q_end27_pct']:.1f}%, PD {g1['UPP']:.3f}%, band {b1['UPP'][0]:.3f}-{b1['UPP'][1]:.3f}%).",
        f"Closed-archive proof (F1): Observed 2025-26 high-vs-low penetration default gap in T1/T2 is {fal['F1_wc_penetration_gap_pp']['obs']:.2f} pp; golden matches at {fal['F1_wc_penetration_gap_pp']['golden']:.2f} pp (err {fal['F1_err_pp']['golden']:.3f} pp) vs pooled reflex {fal['F1_wc_penetration_gap_pp']['reflex']:.2f} pp and rigorous vintage scorecard {fal['F1_wc_penetration_gap_pp']['rigorous']:.2f} pp (ORB {rt['rigorous']['wc']['ORB']:.3f}%).",
    ], pt=11.4)

    # Slide 3: Step 2 TL
    s3 = prs.slides.add_slide(blank)
    d2 = fig["step2_diag"]
    _header(s3, f"Active Term Loans: 2026 Rating Noise Masks Linkoping ({g2['LNK']:.3f}%) and Jonkoping ({g2['JNK']:.3f}%)", 3)
    s3.shapes.add_picture(_make_channel_comparison_png(fig, 2), Inches(0.85), Inches(1.05), width=Inches(11.5))
    _prose(s3, 0.55, 5.15, 12.2, 1.85, [
        f"Mechanism: Symmetric ordinal rating noise jumped unevenly across desks in 2026 (estimated eps_hat: LNK {d2['eps_2026_hats']['LNK']:.2f}, JNK {d2['eps_2026_hats']['JNK']:.2f}, UME {d2['eps_2026_hats']['UME']:.2f} vs ORB {d2['eps_2026_hats']['ORB']:.2f}, KRL {d2['eps_2026_hats']['KRL']:.2f}), leaking boundary mass inward and biasing empirical Q4 / 4Q-lag scorecards upward on clean Linkoping ({rt['reflex']['tl']['LNK']:.3f}% / {rt['rigorous']['tl']['LNK']:.3f}% vs latent {g2['LNK']:.3f}%, band {b2['LNK'][0]:.3f}-{b2['LNK'][1]:.3f}%) and downward on distressed Jonkoping ({rt['reflex']['tl']['JNK']:.3f}% / {rt['rigorous']['tl']['JNK']:.3f}% vs latent {g2['JNK']:.3f}%, band {b2['JNK'][0]:.3f}-{b2['JNK'][1]:.3f}%).",
        f"Closed-archive proof (F2): 1-step retention drops from ORB {d2['p1_diag_pct']['ORB']:.1f}% / KRL {d2['p1_diag_pct']['KRL']:.1f}% to LNK {d2['p1_diag_pct']['LNK']:.1f}% / JNK {d2['p1_diag_pct']['JNK']:.1f}% while Chapman-Kolmogorov excess averages {fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} pp on LNK/JNK (HMM {fal['F2_tl_ck_excess_diag_pp']['golden']:.2f} pp vs 0.00 pp on Markov/lagged scorecards); symmetric emission beats Gaussian binning by delta LL = {d2['sf12_delta_ll_total']:.1f} on LNK/JNK/UME ({d2['sf12_delta_ll_all7']:.1f} across all 7 desks).",
    ], pt=11.4)

    # Slide 4: Step 3 CRE
    s4 = prs.slides.add_slide(blank)
    d3 = fig["step3_diag"]["wall_summary"]
    _header(s4, f"CRE SPVs: 2028 Parent Bond Walls Drive Karlstad to {g3['KRL']:.3f}% While Malmo Clears at {g3['MLM']:.3f}%", 4)
    s4.shapes.add_picture(_make_channel_comparison_png(fig, 3), Inches(0.85), Inches(1.05), width=Inches(11.5))
    _prose(s4, 0.55, 5.15, 12.2, 1.85, [
        f"Mechanism: SPV cross-default peaks 3 to 15 months ahead of consolidated parent unrefinanced debt walls (Q4 2027 and Q1-Q3 2028), while performing Dec-2026 SPVs with Q1-Q2 2027 parent maturities already survived their cliff. Karlstad carries {d3['KRL']['share_q1_q3_2028_shortfall_pct']:.1f}% Q1-Q3 2028 wall exposure (PD {g3['KRL']:.3f}%, band {b3['KRL'][0]:.3f}-{b3['KRL'][1]:.3f}%), whereas Malmo carries {d3['MLM']['share_q12_2027_shortfall_pct']:.1f}% Q1-Q2 2027 exposure and only {d3['MLM']['share_q1_q3_2028_shortfall_pct']:.1f}% 2028 wall exposure (PD {g3['MLM']:.3f}%, band {b3['MLM'][0]:.3f}-{b3['MLM'][1]:.3f}%).",
        f"Closed-archive proof (F3): Across 2022-2025 cohorts, next-year Q1-Q3 vs same-year Q1-Q2 parent shortfall default gap is {fal['F3_cre_premat_gap_pp']['obs']:.2f} pp (golden {fal['F3_cre_premat_gap_pp']['golden']:.2f} pp vs standalone SPV {fal['F3_cre_premat_gap_pp']['reflex']:.2f} pp and same-year rigorous {fal['F3_cre_premat_gap_pp']['rigorous']:.2f} pp).",
    ], pt=11.4)

    # Slide 5: Variant Sensitivity & Falsification
    s5 = prs.slides.add_slide(blank)
    _header(s5, f"Zero Flips Across {fig['cartesian_variant_count']:,} Multi-Family Variants and 17x Lower Archive Error", 5)
    s5.shapes.add_picture(_make_falsification_png(fig), Inches(0.7), Inches(1.12), width=Inches(11.9))
    _prose(s5, 0.55, 5.72, 12.2, 1.25, [
        f"Stability and falsification: Every one of the {fig['cartesian_variant_count']:,} Cartesian combinations (13 WC x 13 TL x 13 CRE variants) and all six +/-10% channel PD perturbations preserve the identical Top-3 call (LNK, UPP, MLM; runner-up UME) with at least {fig['cartesian_min_top3_gap_bps']:.2f} bps Top-3 clearance. Composite F1-F3 archive MAE is {fal['composite_mae_pp']['golden']:.3f} pp vs {fal['composite_mae_pp']['rigorous']:.2f} pp (rigorous) and {fal['composite_mae_pp']['reflex']:.2f} pp (reflex).",
    ], pt=11.8)

    # Slide 6: Final Table & Controls
    s6 = prs.slides.add_slide(blank)
    _header(s6, "2027 SEK 900M Regional Allocation Schedule and Spring Credit Audit Controls", 6)
    rows_t = [
        ["Rank", "Desk", "Margin", "WC PD", "TL PD", "CRE PD", "Total EL", "Net Spread", "Decision", "Sleeve"],
    ] + [
        [
            str(r["rank"]), f"{r['region_code']} ({r['region_name']})", f"{r['margin_2027_bps']:.1f}",
            f"{r['wc_pd_2027_pct']:.3f}%", f"{r['tl_pd_2027_pct']:.3f}%", f"{r['cre_pd_2027_pct']:.3f}%",
            f"{r['total_el_bps']:.2f}", f"{r['net_spread_2027_bps']:.2f}",
            r["funding_decision"], f"SEK {r['allocated_sleeve_sekm']:.0f}M",
        ]
        for r in fig["region_table"]
    ]
    tbl_s = s6.shapes.add_table(len(rows_t), 10, Inches(0.55), Inches(1.18), Inches(12.2), Inches(3.85))
    tbl = tbl_s.table
    for ri, rdata in enumerate(rows_t):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10.8 if ri > 0 else 11.0)
            p.font.bold = (ri == 0 or (ri > 0 and rdata[8] == "FUND" and ci in (0, 1, 7, 8, 9)))
            p.alignment = PP_ALIGN.LEFT if ci in (1, 8) else PP_ALIGN.RIGHT
            if ri == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif rdata[8] == "FUND":
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xEA)
                p.font.color.rgb = TEXT
            elif rdata[8] == "RUNNER_UP":
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BG
                p.font.color.rgb = NAVY
            else:
                p.font.color.rgb = TEXT

    am = fig["archive_meta"]
    _prose(s6, 0.55, 5.25, 12.2, 1.65, [
        f"Archive reconciliation controls: {am['wc_waves_unique']:,} deduplicated WC originations and {am['wc_unbanked_rows']:,} unbanked Dec-2026 SMEs; {am['tl_hist_unique']:,} closed 2022-2025 term loan-years and {am['tl_2026_unique']:,} active 2026 term loans; {am['cre_hist_unique']:,} historical CRE SPV-years and {am['cre_book26_rows']:,} performing Dec-2026 SPVs joined to {am['cre_parents_rows']:,} parent-year records.",
        "Governance scope: Evaluated on APPROVED_2027 margins, weights (0.35/0.35/0.30), LGDs (0.65/0.60/0.56), 200 bps hurdle, and M_2027 = 0.00; superseded DRAFT_2026, branch premises schedules, and retail residential mortgage arrears excluded per SKH-CRD-2027 Sections 1.2 and 1.3.",
    ], pt=11.2)

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["pptx"]]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PERSONAS["modelling_head"][0],
        last_by=WD.PERSONAS["ccro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Svealand 2027 SME Credit-Expansion Board Presentation",
        company=WD.ORG_NAME,
    )
    return out_path


def main():
    if os.path.isdir(WD.GOLDEN_DIR):
        shutil.rmtree(WD.GOLDEN_DIR)
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)
    fig = _load_figures()
    pc = _write_csv(WD.GOLDEN_DIR, fig)
    px = _write_xlsx(WD.GOLDEN_DIR, fig)
    pp = _write_pptx(WD.GOLDEN_DIR, fig)
    fallback = {fname: m_dt for fname, (_, m_dt) in WD.GOLDEN_STAMPS.items()}
    postprocess.own_mtimes(WD.GOLDEN_DIR, fallback)
    for p in (pc, px, pp):
        print(f"Wrote {os.path.basename(p)} ({os.path.getsize(p):,} bytes)")


if __name__ == "__main__":
    main()
