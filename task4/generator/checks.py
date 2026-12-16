#!/usr/bin/env python3
"""Comprehensive assertion suite for task4 Architecture 17 (Rheinbogen Analytics AG).

Covers:
- Bar block R1..R7
- Semantic forks SF1..SF12 (exact token parity with DESIGN_NOTE.md)
- Input gates IG1..IG6, zero authoring traces, zero method leaks (with positive PDF control)
- Realism sweep (non-constant ID steps, unequal counts, dates <= as_of, distinct stamps)
- Distractor deletion invariance and row-order permutation invariance
- Golden workbook & slide deck read-back parity
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
import pandas as pd
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

sys.path.insert(0, HERE)
import analysis  # noqa: E402
import core  # noqa: E402


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def check(self, tag, cond, detail=""):
        if cond:
            self.passed += 1
            print(f"  PASS  {tag:<34s} {detail}")
        else:
            self.failed += 1
            print(f"  FAIL  {tag:<34s} {detail}")


def _pdftotext(path):
    res = subprocess.run(["pdftotext", "-layout", path, "-"], check=True, capture_output=True, text=True)
    return res.stdout


def run_checks():
    ck = Checker()
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    g = fig["graded"]
    b = fig["bands"]
    s1 = fig["step1_detail"]
    s2 = fig["step2_detail"]
    s3 = fig["step3_detail"]
    c1, c2, c3 = fig["counts"]["step1"], fig["counts"]["step2"], fig["counts"]["step3"]

    # =========================================================================
    # INPUT GATES (IG1..IG6) & ZERO LEAKS WITH POSITIVE CONTROL
    # =========================================================================
    t_files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    exts = {os.path.splitext(f)[1].lower() for f in t_files}
    ck.check("IG1_file_count", len(t_files) >= 10, f"{len(t_files)} usable files")
    ck.check("IG2_format_diversity", len(exts) >= 5, f"{len(exts)} formats: {sorted(exts)}")
    ck.check("IG3_large_messy_csv_rows", c2["raw_panel_rows"] >= 20000, f"account_activity_panel_2026.csv = {c2['raw_panel_rows']} rows")
    ck.check("IG4_large_messy_csv_wide", c1["unlabeled_stream_rows"] >= 10000 and c1["feature_count"] == 460, f"production_feature_stream = {c1['unlabeled_stream_rows']}x{c1['feature_count']}")
    ck.check("IG5_distractors_unlabelled", len(meta["distractor_files"]) >= 2 and all("distractor" not in f.lower() for f in t_files), str(meta["distractor_files"]))
    bad_names = [f for f in t_files if re.search(r"readme|dict|manifest|schema|notes_sheet|golden|solution|answer|seed|draft_copy", f, re.I)]
    ck.check("IG6_no_dict_or_residue", len(bad_names) == 0, f"bad_names={bad_names}")

    # Positive control + zero method/authoring traces across text/PDFs under target/
    pep_txt = _pdftotext(os.path.join(TARGET_DIR, "PEP-2027_platform_expansion_policy.pdf"))
    rev_txt = _pdftotext(os.path.join(TARGET_DIR, "kronos7_2025_capacity_review.pdf"))
    rel_txt = open(os.path.join(TARGET_DIR, "kronos7_changelog_2026.txt"), encoding="utf-8").read()
    cor_txt = open(os.path.join(TARGET_DIR, "allocation_correspondence_dec2026.txt"), encoding="utf-8").read()

    ck.check("PDF_pos_control_PEP", "Platform Expansion Policy PEP-2027" in pep_txt and "BP-1" in pep_txt and "BP-8" in pep_txt, "PEP-2027 readable via pdftotext")
    ck.check("PDF_pos_control_2025", "Calendar Year 2025" in rev_txt and "no binding authority" in rev_txt, "2025 review readable via pdftotext")
    ck.check("PDF_inequalities_preserved", "eta_i > 0" in pep_txt and "delta_t > 0" in pep_txt, "No stripped XML inequalities in PEP-2027")

    all_doc_txt = "\n".join([pep_txt, rev_txt, rel_txt, cor_txt])
    banned_method_re = re.compile(
        r"\b(?:eigenprism|dicker|janson|whitening|whiten|anti-align|reml|gcta|chamberlain|wooldridge|"
        r"blundell|quasi-differenc|hansen\s*j|arellano|bond|cre-nb|bethe-hessian|non-backtracking|"
        r"ihara|dc-sbm|karrer|louvain|disassortative|localization|synthetic|fictional|planted|decoy|"
        r"ground\s*truth|rubric|example\.com|seed=42|random_state|handshake)\b",
        re.I,
    )
    method_hits = sorted(set(banned_method_re.findall(all_doc_txt)))
    ck.check("NO_method_or_trace_leaks", len(method_hits) == 0, f"hits={method_hits}")

    # Zero TEST/CANCELLED/SANDBOX strings across target text/CSV/TSV
    junk_hits = []
    for fn in t_files:
        if fn.endswith((".csv", ".tsv", ".txt")):
            txt = open(os.path.join(TARGET_DIR, fn), encoding="utf-8", errors="ignore").read()
            if re.search(r"\b(?:TEST|CANCELLED|SANDBOX)\b", txt):
                junk_hits.append(fn)
    ck.check("NO_boilerplate_status_junk", len(junk_hits) == 0, f"hits={junk_hits}")

    # =========================================================================
    # BAR BLOCK R1..R7
    # =========================================================================
    # R1 raw material: no column holds a graded answer
    lab_hdr = open(os.path.join(TARGET_DIR, "labeled_benchmark_2026.csv"), encoding="utf-8").readline()
    pan_hdr = open(os.path.join(TARGET_DIR, "account_activity_panel_2026.csv"), encoding="utf-8").readline()
    ck.check("R1_raw_material", "r2_pop" not in lab_hdr.lower() and "gamma" not in pan_hdr.lower() and "blueprint" not in pan_hdr.lower(), "raw operational columns only")

    # R2 neutral mess: conformed counts match exact generative sizes
    ck.check("R2_neutral_mess_step1", c1["settled_labeled_rows"] == 400 and c1["unlabeled_stream_rows"] == 12000, f"n={c1['settled_labeled_rows']}, M={c1['unlabeled_stream_rows']}")
    ck.check("R2_neutral_mess_step2", c2["settled_accounts"] == 9000 and c2["settled_panel_rows"] == 45000, f"N={c2['settled_accounts']}, rows={c2['settled_panel_rows']}")
    ck.check("R2_neutral_mess_step3", c3["core_registered_nodes"] == 3200 and c3["incoming_partners_total"] == 300, f"core={c3['core_registered_nodes']}, new={c3['incoming_partners_total']}")

    # R3 hurried figures outside bands by wide margins
    ck.check("R3_hurried_s1_outside", s1["rivals"]["raw_reml"]["r2_pop"] < b["r2_pop"][0] - 0.50 and s1["rivals"]["cv_ridge_raw"]["r2_pop"] < b["r2_pop"][0] - 0.30, f"raw_reml={s1['rivals']['raw_reml']['r2_pop']}, ridge={s1['rivals']['cv_ridge_raw']['r2_pop']}")
    ck.check("R3_hurried_s2_outside", s2["rivals"]["fe_pois"]["m5q"] < b["m5q"][0] - 10.0 and s2["rivals"]["cre_nb"]["m5q"] > b["m5q"][1] + 15.0, f"fe={s2['rivals']['fe_pois']['m5q']}, cre_nb={s2['rivals']['cre_nb']['m5q']}")
    ck.check("R3_hurried_s3_outside", s3["rivals"]["louvain"]["ratio"] < b["ratio_fabric"][0] - 3.0 and s3["rivals"]["gbdt_local"]["ratio"] < b["ratio_fabric"][0] - 3.0, f"louv={s3['rivals']['louvain']['ratio']}, gbdt={s3['rivals']['gbdt_local']['ratio']}")

    # R4 no plant: 2025 review does not rank 2027 blueprints
    ck.check("R4_no_plant_no_ranking", "BP-1" not in rev_txt and "Atlas-Spine" not in rev_txt, "2025 review mentions no 2027 blueprint")

    # R5 no one thing: each single drop flips BP-1 to a distinct wrong blueprint; each single fix still misses BP-1
    single_drops = {fig["routes"]["drop_s1"]["blueprint_code"], fig["routes"]["drop_s2"]["blueprint_code"], fig["routes"]["drop_s3"]["blueprint_code"]}
    ck.check("R5_three_distinct_drops", len(single_drops) == 3 and "BP-1" not in single_drops, f"single drops={sorted(single_drops)}")
    single_fixes = [j["alone"]["answer"][0] for j in eff["factorial"]["judgments"] if j["kind"] == "stump"]
    ck.check("R5_no_single_fix_lands", all(x != "BP-1" for x in single_fixes), f"single fixes={single_fixes}")

    # R6 one-fact test: all 3 coded one-fact shortcuts fail their gate and miss their band
    ck.check("R6_one_fact_s1", s1["rivals"]["cv_ridge_whitened"]["r2_pop"] < 0.55 and s1["rivals"]["cv_ridge_whitened"]["r2_pop"] < b["r2_pop"][0], f"whitened LOOCV Ridge={s1['rivals']['cv_ridge_whitened']['r2_pop']}")
    ck.check("R6_one_fact_s2", s2["rivals"]["linear_ab"]["m5q"] < 30.0 and s2["rivals"]["linear_ab"]["m5q"] < b["m5q"][0], f"Linear AB={s2['rivals']['linear_ab']['m5q']}")
    ck.check("R6_one_fact_s3", s3["rivals"]["unreg_both"]["ratio"] < 2.50 and s3["rivals"]["unreg_both"]["ratio"] < b["ratio_fabric"][0], f"Unreg Both Lap={s3['rivals']['unreg_both']['ratio']}")

    # R7 rivals: all 12 valid variants + extra valid rivals per step land inside band and hold BP-1
    s1_all_v = list(s1["variants"].values()) + list(s1.get("extra_valid_rivals", {}).values())
    s2_all_v = list(s2["variants"].values()) + list(s2.get("extra_valid_rivals", {}).values())
    s3_all_v = list(s3["variants"].values()) + list(s3.get("extra_valid_rivals", {}).values())
    ck.check("R7_valid_s1_all_in_band", all(b["r2_pop"][0] <= v["r2_pop"] <= b["r2_pop"][1] and 0.55 <= v["r2_pop"] < 0.90 for v in s1_all_v), f"{len(s1_all_v)}/{len(s1_all_v)} Step 1 valid")
    ck.check("R7_valid_s2_all_in_band", all(b["m5q"][0] <= v["m5q"] <= b["m5q"][1] and 30.0 <= v["m5q"] < 55.0 for v in s2_all_v), f"{len(s2_all_v)}/{len(s2_all_v)} Step 2 valid")
    ck.check("R7_valid_s3_all_in_band", all(b["ratio_fabric"][0] <= v["ratio"] <= b["ratio_fabric"][1] and 2.50 <= v["ratio"] < 8.50 for v in s3_all_v), f"{len(s3_all_v)}/{len(s3_all_v)} Step 3 valid")

    # =========================================================================
    # SEMANTIC FORKS SF1..SF12 (exact whole-token parity with DESIGN_NOTE.md)
    # =========================================================================
    pep_norm = re.sub(r"\s+", " ", pep_txt)
    wb_bp = openpyxl.load_workbook(os.path.join(TARGET_DIR, "deployment_blueprints_2027.xlsx"), data_only=True)
    ck.check("SF1 schedule authority", "Ratified_Nov2026" in wb_bp.sheetnames and "Ratified_Nov2026" in cor_txt and "supersedes" in pep_norm.lower(), "SF1: Ratified_Nov2026 supersedes Draft_Jul2026")
    ck.check("SF2 benchmark eligibility", c1["excluded_pending_qa"] == 28 and c1["excluded_superseded_revisions"] == 24 and c1["settled_labeled_rows"] == 400, "SF2: 400 VERIFIED latest revision_utc")
    ck.check("SF3 pop R^2 vs CV R^2", g["r2_pop"] >= 0.75 and s1["rivals"]["cv_ridge_raw"]["r2_pop"] <= 0.35 and "unbounded labeled training" in pep_norm, "SF3: PEP-2027 §3.1 pins population R^2_pop")
    ck.check("SF4 whitening family", max(v["r2_pop"] for v in s1["variants"].values()) - min(v["r2_pop"] for v in s1["variants"].values()) < 0.03, "SF4: All 12 Step 1 whitening variants within 0.03")
    ck.check("SF5 panel eligibility", c2["excluded_pre_launch_trial_rows"] == 1250 and c2["excluded_superseded_postings"] == 420 and c2["settled_panel_rows"] == 45000, "SF5: 9,000 PRODUCTION x 5q = 45,000")
    ck.check("SF6 structural gamma pin", "eta_i" in pep_norm and "2.5 * (mu_{h-1} + 1)^gamma" in pep_norm and abs(g["m5q"] - core.compute_m5q(g["gamma"])) < 0.02, "SF6: PEP-2027 §3.2 pins structural gamma & M_5q recursion")
    ck.check("SF7 GMM family converges", all(30.0 <= v["m5q"] < 55.0 for v in s2["variants"].values()), "SF7: All 12 Step 2 GMM variants in [30, 55)")
    ck.check("SF8 graph eligibility", c3["excluded_decommissioned_edges"] == 186 and c3["deduplicated_reversed_edges"] == 42 and c3["normalized_mixed_case_edges"] > 100, "SF8: Active uppercase deduped graph")
    ck.check("SF9 DCSBM family converges", all(2.50 <= v["ratio"] < 8.50 for v in s3["variants"].values()), "SF9: All 12 Step 3 DC-SBM variants in [2.50, 8.50)")
    ck.check("SF10 target degree pin", "target connectivity" in pep_norm and c3["verified_probes"] > 3500 and c3["excluded_timeout_probes"] == 94, "SF10: 2027 target connectivity + verified probes pinned")
    ck.check("SF11 boundary margins", (g["r2_pop"] - 0.55) > 0.20 and (g["m5q"] - 30.0) > 10.0 and (g["ratio_fabric"] - 2.50) > 1.50, "SF11: Wide margins on all 3 gates")
    ck.check("SF12 distractors excluded", "no binding authority" in re.sub(r"\s+", " ", rev_txt) and "outside calibration scope" in pep_norm, "SF12: 2025 review & distractors scoped out")

    # =========================================================================
    # REALISM SWEEP (H37, non-constant ID steps, unequal counts, dates <= as_of)
    # =========================================================================
    df_lab = pd.read_csv(os.path.join(TARGET_DIR, "labeled_benchmark_2026.csv"))
    df_pan = pd.read_csv(os.path.join(TARGET_DIR, "account_activity_panel_2026.csv"))
    df_unl = pd.read_csv(os.path.join(TARGET_DIR, "production_feature_stream_2026.csv"), usecols=["stream_id", "capture_month"])

    def _non_constant_steps(id_list):
        nums = sorted({int(re.search(r"(\d+)$", s).group(1)) for s in id_list})
        diffs = np.diff(nums)
        return len(set(diffs.tolist())) > 3

    ck.check("REALISM_id_steps_lab", _non_constant_steps(df_lab["account_eval_id"].tolist()), "non-constant EV26 ID steps")
    ck.check("REALISM_id_steps_unlab", _non_constant_steps(df_unl["stream_id"].tolist()), "non-constant PS ID steps")
    ck.check("REALISM_id_steps_panel", _non_constant_steps(df_pan["account_id"].tolist()), "non-constant ACT ID steps")

    month_counts = df_unl["capture_month"].value_counts()
    ck.check("REALISM_unequal_months", len(set(month_counts.values.tolist())) >= 8, f"distinct monthly counts={len(set(month_counts.values.tolist()))}/12")
    seg_counts = df_pan.drop_duplicates("account_id")["account_segment"].value_counts()
    ck.check("REALISM_unequal_segments", len(set(seg_counts.values.tolist())) == 4, f"segment counts={seg_counts.to_dict()}")

    # Dates <= as_of (2026-12-31)
    max_rev = df_lab["revision_utc"].max()
    max_post = df_pan["posted_utc"].max()
    ck.check("REALISM_dates_le_asof", max_rev <= "2026-12-31T23:59:59Z" and max_post <= "2026-12-31T23:59:59Z", f"max_rev={max_rev}, max_post={max_post}")

    # Distinct file mtimes in target/
    mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, f)) for f in t_files]
    ck.check("REALISM_distinct_mtimes", len(set(mtimes)) == len(mtimes), f"{len(set(mtimes))}/{len(mtimes)} distinct")

    # =========================================================================
    # DISTRACTOR DELETION INVARIANCE & PERMUTATION INVARIANCE
    # =========================================================================
    tmp_dir = tempfile.mkdtemp(prefix="task4_dist_")
    try:
        for fn in t_files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        f_del, _ = analysis.run_analysis(target_dir=tmp_dir, write_outputs=False)
        ck.check(
            "DISTRACTOR_deletion_invariance",
            f_del["decision"]["blueprint_code"] == fig["decision"]["blueprint_code"]
            and abs(f_del["graded"]["r2_pop"] - g["r2_pop"]) < 1e-6
            and abs(f_del["graded"]["m5q"] - g["m5q"]) < 1e-6
            and abs(f_del["graded"]["ratio_fabric"] - g["ratio_fabric"]) < 1e-6,
            "All graded figures and BP-1 unchanged without distractors",
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # Row-order permutation invariance on Step 1 & Step 2
    X1_l, y1_l, X1_u, _ = analysis.load_step1_from_target(TARGET_DIR)
    rng_p = np.random.default_rng(999)
    p1 = rng_p.permutation(len(y1_l))
    Z1_p, _, _, _ = core.whiten_with_unlabeled(X1_l[p1], X1_u)
    s1_p = core.fit_reml_signal_floor(Z1_p, y1_l[p1])
    Y2_orig, _ = analysis.load_step2_from_target(TARGET_DIR)
    p2 = rng_p.permutation(len(Y2_orig))
    s2_p = core.fit_wooldridge_mult_gmm(Y2_orig[p2])
    ck.check(
        "PERM_invariance_step1_step2",
        abs(s1_p["r2_pop"] - g["r2_pop"]) < 1e-3 and abs(s2_p["m5q"] - g["m5q"]) < 1e-2,
        f"dR2={abs(s1_p['r2_pop']-g['r2_pop']):.5f}, dM5q={abs(s2_p['m5q']-g['m5q']):.5f}",
    )

    # =========================================================================
    # GOLDEN DELIVERABLE PARITY (XLSX + PPTX + SUBMISSION.MD)
    # =========================================================================
    g_files = sorted(f for f in os.listdir(GOLDEN_DIR) if os.path.isfile(os.path.join(GOLDEN_DIR, f)))
    ck.check("GOLDEN_exact_file_list", g_files == sorted(meta["deliverables"]), str(g_files))

    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "rheinbogen_2027_statistical_audit.xlsx"), data_only=False)
    ck.check("GOLDEN_xlsx_sheets", wb_g.sheetnames == ["Blueprint Determination", "Signal Ceiling Analysis", "Activity Feedback Panel", "Partner Network Load", "Alternative Specifications", "Policy Definitions"], str(wb_g.sheetnames))
    ws_det = wb_g["Blueprint Determination"]
    ck.check("GOLDEN_xlsx_call_row2", "BP-1" in str(ws_det["A2"].value) and "Atlas-Spine" in str(ws_det["A2"].value), "Call on first sheet")
    ck.check("GOLDEN_xlsx_live_formulas", str(ws_det["B10"].value).startswith("=IF(") and str(ws_det["C6"].value).startswith("='Signal Ceiling Analysis'"), "Live Excel formulas intact")

    prs_g = Presentation(os.path.join(GOLDEN_DIR, "rheinbogen_2027_blueprint_decision.pptx"))
    ck.check("GOLDEN_pptx_slide_count", len(prs_g.slides) == 8, f"{len(prs_g.slides)} slides")
    s1_txt = " ".join(shp.text for shp in prs_g.slides[0].shapes if shp.has_text_frame)
    ck.check("GOLDEN_pptx_call_slide1", "BP-1" in s1_txt and "Atlas-Spine" in s1_txt and "8.4" in s1_txt, "Call & CHF 8.4M on slide 1")

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    ck.check("SUBMISSION_no_em_dash", "\u2014" not in sub_txt and "\u2013" not in sub_txt, "Zero em/en dashes")
    ck.check("SUBMISSION_no_scaffold", "drop-one" not in sub_txt.lower() and "cartesian" not in sub_txt.lower(), "Zero banned scaffold prose")
    ck.check("SUBMISSION_figures_present", f"{g['r2_pop_disp']:.3f}" in sub_txt and f"{g['m5q_disp']:.2f}" in sub_txt and f"{g['e_between_disp']:.1f}" in sub_txt, "All headline figures present")

    # Zip member exact match
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "golden.zip")
    if os.path.exists(tzip):
        with zipfile.ZipFile(tzip) as zf:
            ck.check("ZIP_target_members", sorted(zf.namelist()) == t_files, f"{len(zf.namelist())} members")
    if os.path.exists(gzip):
        with zipfile.ZipFile(gzip) as zf:
            ck.check("ZIP_golden_members", sorted(zf.namelist()) == g_files, f"{len(zf.namelist())} members")

    print(f"\nchecks.py SUMMARY: {ck.passed} PASS, {ck.failed} FAIL")
    return 0 if ck.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_checks())
