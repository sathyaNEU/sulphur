#!/usr/bin/env python3
"""
checks.py -- Comprehensive data, realism, semantic-fork, Bar Block (R1-R7),
mess-neutrality, distractor-deletion, and golden-consistency checks for ag_task15 (arch v2).
"""

import csv
import datetime as dt
import itertools
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import openpyxl

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

sys.path.insert(0, str(GEN_DIR))
import build as bld
import core

PASS_COUNT = 0


def check(name, cond, detail=""):
    global PASS_COUNT
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASS_COUNT += 1
    print(f"PASS  {name}" + (f"  ({detail})" if detail else ""))


def main():
    # =====================================================================
    # 1. INPUT PACK GATES (13 files, 7 formats, 2 large messy CSVs, 4 distractors)
    # =====================================================================
    files = sorted(p.name for p in TARGET_DIR.iterdir() if p.is_file())
    check("input_file_count", len(files) == 13, f"{len(files)} files")
    exts = {Path(f).suffix.lower() for f in files}
    check("input_format_diversity", len(exts) >= 6, f"{len(exts)} formats: {sorted(exts)}")
    check(
        "no_forbidden_readme_manifest",
        not any(re.search(r"readme|manifest|dictionary|summary_doc|overview", f, re.I) for f in files),
        "zero doc/manifest files",
    )

    # Check two large messy CSVs (> 20,000 rows each)
    with open(TARGET_DIR / "checkout_plan_menu_experiments_2025_2026.csv", encoding="utf-8") as f:
        s1_rows = list(csv.DictReader(f))
    with open(TARGET_DIR / "nonmember_checkout_baskets_2026.csv", encoding="utf-8") as f:
        s2_rows = list(csv.DictReader(f))
    check("large_csv_1_rows", len(s1_rows) == 64000, f"checkout_plan_menu_experiments={len(s1_rows)}")
    check("large_csv_2_rows", len(s2_rows) == 120000, f"nonmember_checkout_baskets={len(s2_rows)}")

    # Check metadata.json provenance, pull dates, license, as_of
    meta = json.loads((TASK_DIR / "metadata.json").read_text(encoding="utf-8"))
    check("metadata_as_of", meta["as_of"] == "2026-12-31", meta["as_of"])
    check("metadata_all_files_covered", set(meta["files"].keys()) == set(files), "13/13 covered")
    for fn, info in meta["files"].items():
        assert info.get("source") and info.get("pull_date") and info.get("license"), f"missing meta on {fn}"
        assert info["pull_date"] <= "2026-12-30", f"late pull_date on {fn}: {info['pull_date']}"
    check("metadata_provenance_license_dates", True, "all 13 files have source, license, pull_date <= 2026-12-30")

    # =====================================================================
    # 2. REALISM SWEEP (IDs, timestamps, sorting, Canadian metro order, Mess Layer 1)
    # =====================================================================
    # Non-constant ID steps
    s1_id_nums = [int(r["session_id"].split("-")[1]) for r in s1_rows[:2000]]
    s1_steps = set(np.diff(sorted(s1_id_nums)))
    s2_id_nums = [int(r["order_id"].split("-")[1]) for r in s2_rows[:2000]]
    s2_steps = set(np.diff(sorted(s2_id_nums)))
    check("nonuniform_session_ids", len(s1_steps) > 5, f"{len(s1_steps)} distinct ID steps")
    check("nonuniform_order_ids", len(s2_steps) > 5, f"{len(s2_steps)} distinct ID steps")
    check("unique_session_ids", len({r["session_id"] for r in s1_rows}) == len(s1_rows), "64,000 unique")
    check("unique_order_ids", len({r["order_id"] for r in s2_rows}) == len(s2_rows), "120,000 unique")

    # Max dates strictly <= 2026-12-30 (as_of 2026-12-31)
    max_s1_ts = max(r["checkout_ts_utc"] for r in s1_rows)
    max_s2_dt = max(r["order_date"] for r in s2_rows)
    check("dates_le_as_of", max_s1_ts[:10] <= "2026-12-30" and max_s2_dt <= "2026-12-30", f"max {max_s1_ts[:10]}, {max_s2_dt}")

    # Layer 1 mess verified: mobile currency strings exist & parse cleanly
    has_cad_prefix = sum(1 for r in s1_rows if r["basic_fee_cad"].startswith("CAD "))
    has_dollar_prefix = sum(1 for r in s1_rows if r["basic_fee_cad"].startswith("$"))
    has_plain_num = sum(1 for r in s1_rows if re.fullmatch(r"\d+\.\d{2}", r["basic_fee_cad"]))
    check(
        "layer1_currency_mess_present",
        has_cad_prefix > 15000 and has_dollar_prefix > 10000 and has_plain_num > 25000,
        f"CAD={has_cad_prefix}, $={has_dollar_prefix}, plain={has_plain_num}",
    )

    # Metro directory non-alphabetical & 12 Canadian target metros summing to 120,000 buyers
    with open(TARGET_DIR / "metro_directory_2026.tsv", encoding="utf-8") as f:
        mdir = list(csv.DictReader(f, delimiter="\t"))
    mnames = [r["metro_name"] for r in mdir]
    check("metro_dir_count_and_non_alpha", len(mdir) == 48 and mnames != sorted(mnames), "48 metros, non-alphabetical")
    tgt_dir = [r for r in mdir if r["fy2027_launch_metro"] == "YES"]
    check("target_12_metros_120k_buyers", len(tgt_dir) == 12 and sum(int(r["registered_annual_buyers_2026"]) for r in tgt_dir) == 120000, "12 metros, 120,000 buyers")

    # =====================================================================
    # 3. RECOMPUTE FROM DISK + SEMANTIC FORKS SF1..SF12 + BAR BLOCK R1..R7
    # =====================================================================
    res = bld.analyze_from_disk(TARGET_DIR)
    f1, f2, f3 = res["f1"], res["f2"], res["f3"]
    g1, g2, g3 = f1["golden"], f2["golden"], f3["golden"]
    gates = res["golden_gates"]
    verdict = res["verdict"]

    # Charter PDF text check for pinned conventions
    pdf_raw = subprocess.check_output(["pdftotext", str(TARGET_DIR / "hearthline_fy2027_relaunch_charter.pdf"), "-"], text=True)
    pdf_txt = re.sub(r"\s+", " ", re.sub(r"-\n\s*", "-", pdf_raw))
    check("charter_pdf_no_em_dash", "\u2014" not in pdf_raw, "zero em dashes")
    check("charter_pdf_no_method_leaks", not re.search(r"Abaluck|Adams-Prassl|Slutsky|Kleven|Waseem|bunching|Choo|Siow|Phi_ij|dominated region", pdf_txt, re.I), "zero method leaks")

    # SF1: Active-choice FY27 scope pinned in Charter Section 2
    check("SF1_active_choice_scope_pinned", "no tier is pre-selected" in pdf_txt and "100% of returning active accounts" in pdf_txt, "Charter Section 2")

    # SF2: Step 1 consideration link and covariate controls (all 8 DSC variants hold HOLD)
    s1_vars = list(f1["variants"].values())
    s1_verdicts = {core.verdict_of(core.combine_gates(v, g2, g3)) for v in s1_vars}
    check("SF2_dsc_variants_same_call", len(s1_vars) == 8 and s1_verdicts == {verdict}, f"8 variants, spread {min(v['s_paid_pct'] for v in s1_vars):.2f}-{max(v['s_paid_pct'] for v in s1_vars):.2f}%")

    # SF3: Step 1 Slutsky cross-price asymmetry refutes MNL / Nested Logit / constant-pi0
    sl = f1["slutsky_diag"]
    check("SF3_slutsky_asymmetry_refutes_rum", sl["obs_mean_ratio"] > 0.10 and sl["lr_vs_nl"] > 1000.0 and sl["lr_vs_const_pi"] > 1000.0, f"obs={sl['obs_mean_ratio']:.4f}, LR_NL={sl['lr_vs_nl']:.1f}")

    # SF4: Tax-exclusive merchandise subtotal basis pinned in Charter Section 3 and SQLite
    conn = sqlite3.connect(str(TARGET_DIR / "fulfillment_cost_schedule.db"))
    t26 = conn.execute("SELECT subtotal_basis, free_shipping_threshold_cad, below_threshold_flat_fee_cad FROM shipping_tariff_history WHERE tariff_id='SHP-2026-NM'").fetchone()
    conn.close()
    check("SF4_tax_exclusive_subtotal_pinned", t26 == ("tax_exclusive_merchandise_subtotal", 100.0, 12.0) and "tax-exclusive" in pdf_txt and "merchandise subtotal" in pdf_txt, str(t26))
    # Verify shipping fee on every basket row matches tax-exclusive subtotal < 100.00
    bad_ship = sum(1 for r in s2_rows if (float(r["merchandise_subtotal_cad"]) < 100.0) != (float(r["shipping_fee_cad"]) == 12.0))
    check("SF4_shipping_schedule_exact_on_120k_rows", bad_ship == 0, "0 mismatches")

    # SF5: Step 2 counterfactual density and notch inversion variants (all 10 hold HOLD)
    s2_vars = list(f2["variants"].values())
    s2_verdicts = {core.verdict_of(core.combine_gates(g1, v, g3)) for v in s2_vars}
    check("SF5_kw_variants_same_call", len(s2_vars) == 10 and s2_verdicts == {verdict}, f"10 variants, eps {min(v['eps_struct'] for v in s2_vars):.4f}-{max(v['eps_struct'] for v in s2_vars):.4f}")

    # SF6: Dominated region [88, 100) refutes frictionless bunching & linear kink
    check("SF6_dominated_zone_refutes_frictionless", g2["dom_obs"] > 4000 and 0.40 <= g2["a_friction"] <= 0.48 and f2["frictionless"]["offset_ratio_pct"] < 14.0 and f2["linear_kink"]["offset_ratio_pct"] > 100.0, f"dom_obs={int(g2['dom_obs'])}, a*={g2['a_friction_pct']:.2f}%")

    # SF7: Constant-elasticity (1 - d)^(-eps) discount formula pinned in Charter Section 3
    check("SF7_constant_elasticity_formula_pinned", "(1 - 0.15)^(-eps)" in pdf_txt and "CAD 104.00" in pdf_txt and "56.0%" in pdf_txt, "Charter Section 3")

    # SF8: Step 3 Choo-Siow surplus & replay variants (all 9 hold HOLD)
    s3_vars = list(f3["variants"].values())
    s3_verdicts = {core.verdict_of(core.combine_gates(g1, g2, v)) for v in s3_vars}
    check("SF8_cs_variants_same_call", len(s3_vars) == 9 and s3_verdicts == {verdict}, f"9 variants, dQ {min(v['dq_tot_k'] for v in s3_vars):.2f}-{max(v['dq_tot_k'] for v in s3_vars):.2f}k")

    # SF9: Step 3 48-metro outside-option log-match elasticities refute unconstrained log-linear / RAS / buyer MNL
    cd = f3["cs_diag"]
    check("SF9_choo_siow_outside_option_refutes_shortcuts", abs(cd["alpha_buyer_outside"] - 0.5) < 0.02 and abs(cd["beta_merchant_outside"] - 0.5) < 0.02 and f3["full_loglin"]["dq_tot_k"] > 200.0, f"alpha={cd['alpha_buyer_outside']:.4f}, beta={cd['beta_merchant_outside']:.4f}")

    # SF10: 12 Canadian target launch metros pinned in Charter Section 4 and parameters XLSX
    wb_p = openpyxl.load_workbook(TARGET_DIR / "fy2027_relaunch_parameters.xlsx", data_only=True)
    ws_tm = wb_p["Target_Launch_Metros"]
    xlsx_metros = [ws_tm.cell(r, 1).value for r in range(2, 14)]
    xlsx_buyers = sum(int(ws_tm.cell(r, 4).value) for r in range(2, 14))
    check("SF10_target_12_metros_pinned", len(xlsx_metros) == 12 and xlsx_buyers == 120000 and xlsx_metros[0] == "Toronto" and set(xlsx_metros[:3]) == {"Toronto", "Montreal", "Vancouver"}, f"top 3={xlsx_metros[:3]}, buyers={xlsx_buyers}")

    # SF11: Exact fixed costs and Board authorization gate lines pinned in Charter Section 1 and parameters XLSX
    ws_ch = wb_p["Charter_Hurdles"]
    ch_map = {ws_ch.cell(r, 1).value: ws_ch.cell(r, 3).value for r in range(2, ws_ch.max_row + 1)}
    check("SF11_charter_hurdles_pinned", ch_map["membership_fixed_cost_cad_m"] == 2.0 and ch_map["total_program_fixed_cost_cad_m"] == 3.8 and ch_map["gate1_pass_floor_cad_m"] == 2.8 and ch_map["gate3_pilot_floor_cad_m"] == 4.5 and ch_map["gate3_go_floor_cad_m"] == 8.2, "all Charter hurdles exact")

    # SF12: Distractor deletion invariance (removing all 4 unlabelled distractors changes ZERO outputs)
    distractors = meta["distractor_files"]
    check("SF12_four_distractors_present", len(distractors) == 4 and all((TARGET_DIR / fn).exists() for fn in distractors), ", ".join(distractors))
    tmp_nodist = Path(tempfile.mkdtemp(prefix="nodist-"))
    try:
        for fn in files:
            if fn not in distractors:
                shutil.copy2(TARGET_DIR / fn, tmp_nodist / fn)
        res_nd = bld.analyze_from_disk(tmp_nodist)
        check("SF12_distractor_deletion_invariant", res_nd["verdict"] == verdict and abs(res_nd["golden_gates"]["Program_Total_Net_Contribution_M"] - gates["Program_Total_Net_Contribution_M"]) < 1e-12, "bit-identical without distractors")
    finally:
        shutil.rmtree(tmp_nodist, ignore_errors=True)

    # =====================================================================
    # 4. BAR BLOCK R1-R7 & SIMULTANEOUS 720-VARIANT CARTESIAN ROBUSTNESS
    # =====================================================================
    # R1: Golden verdict is HOLD with large margin to every Charter line
    check("R1_golden_verdict_and_margins", verdict == "HOLD (Staged Regional Pilot)" and gates["Member_Net_Contribution_M"] >= 4.5 and 18.0 <= gates["Discount_Offset_Ratio_Pct"] <= 22.0 and 5.8 <= gates["Program_Total_Net_Contribution_M"] <= 7.0, f"G1={gates['Member_Net_Contribution_M']:.2f}, G2={gates['Discount_Offset_Ratio_Pct']:.2f}%, G3={gates['Program_Total_Net_Contribution_M']:.2f}")

    # R2: Every single-stump drop and pair drop flips the verdict away from HOLD
    h1, h2, h3 = f1["nested_logit"], f2["frictionless"], f3["full_loglin"]
    drops = {
        "S1": core.verdict_of(core.combine_gates(h1, g2, g3)),
        "S2": core.verdict_of(core.combine_gates(g1, h2, g3)),
        "S3": core.verdict_of(core.combine_gates(g1, g2, h3)),
        "S1+S2": core.verdict_of(core.combine_gates(h1, h2, g3)),
        "S1+S3": core.verdict_of(core.combine_gates(h1, g2, h3)),
        "S2+S3": core.verdict_of(core.combine_gates(g1, h2, h3)),
        "S1+S2+S3": core.verdict_of(core.combine_gates(h1, h2, h3)),
    }
    check("R2_every_lattice_subset_flips", all(v != verdict for v in drops.values()), str(drops))

    # R3: Zero flips across all 720 simultaneous variant combinations (8 x 10 x 9)
    flips = 0
    for v1, v2, v3 in itertools.product(s1_vars, s2_vars, s3_vars):
        if core.verdict_of(core.combine_gates(v1, v2, v3)) != verdict:
            flips += 1
    check("R3_cartesian_720_zero_flips", flips == 0, "0/720 flips")

    # R4: Mess neutrality (stripping currency strings and shuffling rows changes nothing)
    rng = np.random.default_rng(999)
    perm_idx = rng.permutation(res["s1_disk"]["n"])
    s1_shuf = {k: (v[perm_idx] if isinstance(v, np.ndarray) else v) for k, v in res["s1_disk"].items()}
    g1_shuf = core._fit_dsc(s1_shuf["Pmat"], s1_shuf["x_cov"], s1_shuf["y"])
    check("R4_row_shuffle_mess_neutral", abs(g1_shuf["s_paid_pct"] - g1["s_paid_pct"]) < 1e-6, f"diff={abs(g1_shuf['s_paid_pct'] - g1['s_paid_pct']):.2e}")

    # R5: Golden deliverables consistency (CSV vs XLSX live LibreOffice evaluation vs figures.json)
    figs = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))
    with open(GOLDEN_DIR / "hearthline_fy2027_metro_equilibrium.csv", encoding="utf-8") as f:
        g_csv = list(csv.DictReader(f))
    check("R5_golden_csv_12_metros_ordered", len(g_csv) == 12 and g_csv[0]["metro_name"] == "Toronto" and g_csv[1]["metro_name"] == "Montreal" and g_csv[2]["metro_name"] == "Vancouver", f"12 rows, top3={[r['metro_name'] for r in g_csv[:3]]}")
    csv_dq_sum = sum(float(r["incremental_matched_orders"]) for r in g_csv)
    check("R5_golden_csv_matches_figures", abs(csv_dq_sum / 1000.0 - figs["step3"]["dq_tot_k"]) < 0.01, f"sum={csv_dq_sum:.1f}")

    # R6: Evaluate golden XLSX formulas via LibreOffice Calc (zero formula errors, exact match)
    tmp_xl = Path(tempfile.mkdtemp(prefix="xlcheck-"))
    try:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmp_xl), str(GOLDEN_DIR / "hearthline_fy2027_relaunch_model.xlsx")],
            check=True, capture_output=True, text=True,
        )
        wb_eval = openpyxl.load_workbook(tmp_xl / "hearthline_fy2027_relaunch_model.xlsx", data_only=True)
        wb_form = openpyxl.load_workbook(GOLDEN_DIR / "hearthline_fy2027_relaunch_model.xlsx", data_only=False)
        check("R6_xlsx_first_sheet_board_auth", wb_form.sheetnames[0] == "Board Authorization", str(wb_form.sheetnames))
        formula_count = 0
        for sname in wb_eval.sheetnames:
            ws_e, ws_f = wb_eval[sname], wb_form[sname]
            for r in range(1, ws_e.max_row + 1):
                for c in range(1, ws_e.max_column + 1):
                    fv, ev = ws_f.cell(r, c).value, ws_e.cell(r, c).value
                    if isinstance(fv, str) and fv.startswith("="):
                        formula_count += 1
                    assert not (isinstance(ev, str) and ev.startswith("#")), f"Formula error {sname}!{ws_e.cell(r,c).coordinate}: {fv} -> {ev}"
        ws_b = wb_eval["Board Authorization"]
        check("R6_xlsx_zero_formula_errors_and_values", formula_count >= 25 and abs(ws_b["B7"].value - gates["Member_Net_Contribution_M"]) < 1e-4 and abs(ws_b["B8"].value * 100 - gates["Discount_Offset_Ratio_Pct"]) < 1e-4 and abs(ws_b["B9"].value - gates["Program_Total_Net_Contribution_M"]) < 1e-4 and ws_b["D9"].value == "HOLD (Staged Regional Pilot)", f"{formula_count} formulas, G1={ws_b['B7'].value:.4f}, G2={ws_b['B8'].value*100:.4f}%, G3={ws_b['B9'].value:.4f}, call={ws_b['D9'].value}")
    finally:
        shutil.rmtree(tmp_xl, ignore_errors=True)

    # R7: Zip archives exist, contain exact expected members, and stamps respect as-of
    with zipfile.ZipFile(TASK_DIR / "target.zip") as zt:
        check("R7_target_zip_exact", sorted(zt.namelist()) == files, f"{len(zt.namelist())} entries")
    with zipfile.ZipFile(TASK_DIR / "hearthline_fy2027_relaunch_golden.zip") as zg:
        check("R7_golden_zip_exact", sorted(zg.namelist()) == ["hearthline_fy2027_metro_equilibrium.csv", "hearthline_fy2027_relaunch_model.xlsx"], str(sorted(zg.namelist())))

    print(f"\nALL CHECKS PASSED ({PASS_COUNT} checks)")


if __name__ == "__main__":
    main()
