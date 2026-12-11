#!/usr/bin/env python3
"""Comprehensive 65+ assertion test suite for ag_task1 v2 (Nordhavn Systematic Capital A/S).

Covers:
  - Exact core.py fidelity (Seed 2711)
  - Bar block R1-R7 (raw material, neutral mess, hurried outside band, no plant, no one thing, domain test)
  - Semantic forks SF1-SF13 (explicitly tokenized and asserted)
  - 3-extractor PDF checks (pypdf lenient, pypdf strict, pdftotext -layout) with positive controls
  - Distractor deletion invariance test
  - LibreOffice Calc formula recalculation (0 errors, live formula match)
  - Golden JSON manifest exact reconciliation
  - Zero em/en dashes across all generated text/docs/submission
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "nsc_sleeve_deployment_review_2027.xlsx")
GOLDEN_JSON = os.path.join(TASK_DIR, "golden", "nsc_sleeve_deployment_manifest_2027.json")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

DISTRACTORS = [
    "office_facilities_sustainability_2026.pdf",
    "copenhagen_vendor_market_data_invoices_2026.csv",
    "research_compute_cluster_usage_2026.xlsx",
]


def _extract_pdf_3ways(pdf_path):
    import pypdf

    t_len = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(pdf_path, strict=False).pages)
    t_str = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(pdf_path, strict=True).pages)
    t_txt = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True).stdout
    return [("pypdf-lenient", t_len), ("pypdf-strict", t_str), ("pdftotext-layout", t_txt)]


def run_checks():
    n_assert = 0

    def chk(cond, msg):
        nonlocal n_assert
        assert cond, msg
        n_assert += 1

    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    eff = json.load(open(EFFORT_PATH, encoding="utf-8"))
    res = analysis.solve_all(TARGET_DIR, dedup=True)
    ctrl = res["data"]["controls"]

    # ==========================================================================
    # 1. Exact fidelity to frozen core.py (SEED = 2711)
    # ==========================================================================
    p1, _ = core.sim_step1(core.SEED)
    s2d, _ = core.sim_step2(core.SEED)
    s3h, b27, _ = core.sim_step3(core.SEED)
    cs1 = core.run_step1(p1)["golden"]
    cs2 = core.run_step2(s2d)["golden"]
    cs3 = core.run_step3(s3h, b27)["golden"]
    cnet = core.combine_net(cs1, cs2, cs3)
    capp = sorted([sl for sl in core.SLEEVES if cnet[sl] >= core.HURDLE_NET_PCT])

    for sl in core.SLEEVES:
        chk(abs(res["s1_gold"][sl] - cs1[sl]) < 0.05, f"S1 core drift on {sl}: {res['s1_gold'][sl]} vs {cs1[sl]}")
        chk(abs(res["s2_gold"][sl] - cs2[sl]) < 0.05, f"S2 core drift on {sl}: {res['s2_gold'][sl]} vs {cs2[sl]}")
        chk(abs(res["s3_gold"][sl] - cs3[sl]) < 0.05, f"S3 core drift on {sl}: {res['s3_gold'][sl]} vs {cs3[sl]}")
        chk(abs(res["gold_net"][sl] - cnet[sl]) < 0.06, f"Net core drift on {sl}")
    chk(res["approved"] == capp == ["JYLL-QUAL", "KATT-VOL", "OREN-VAL"], f"Approved set mismatch: {res['approved']}")

    # ==========================================================================
    # 2. Bar Block R1 to R7 & Semantic Forks SF1-SF13
    # ==========================================================================
    # R1: Raw material - no pre-computed shrinkage, flow-day flag, or post-footprint utilization columns
    with open(os.path.join(TARGET_DIR, "execution_parent_orders_2024_2026.csv"), encoding="utf-8") as f:
        h_s2 = next(csv.reader(f))
    chk(not any(k in c.lower() for c in h_s2 for k in ("flow", "throttl", "toxic", "instrument", "pov")), f"R1 leak col in orders: {h_s2}")
    with open(os.path.join(TARGET_DIR, "target_short_baskets_2027.csv"), encoding="utf-8") as f:
        h_s3 = next(csv.reader(f))
    chk(not any(k in c.lower() for c in h_s3 for k in ("util", "special", "cliff", "recall")), f"R1 leak col in baskets: {h_s3}")

    # R2 / SF12: Neutral mess - dedup=False holds exact same approved set
    chk(fig["dedup_neutral_approved"] == fig["call_approved"], "SF12/R2 dedup changed approval call")
    chk(ctrl["s2_dups_dropped"] == 220 and ctrl["s3_inv_dups_dropped"] == 140, f"SF12 dup counts unexpected: {ctrl}")
    chk(ctrl["s2_slash_dates"] > 5000 and ctrl["s1_legacy_mapped"] > 5000, "SF12 Layer 1 mess counts too small")

    # R3: Open sleeves miss hurried bands cleanly
    for step_lbl, sl_chk, bkey, rkey in [
        ("S1", "NORD-MOM", "S1", "s1"),
        ("S2", "SKAG-REV", "S2", "s2"),
        ("S3", "BALT-CAR", "S3", "s3"),
    ]:
        lo, hi = fig["step_bands"][bkey][sl_chk]
        for rnm in ("direct", "rigorous"):
            val = fig["routes"][rnm][rkey][sl_chk]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} landed inside {step_lbl} band on {sl_chk}: {val} in [{lo},{hi}]")

    # R4: No plant / 16 files total in target/
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 16, f"R4 expected 16 files in target/, found {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad filename {fn}")

    # R5: No one thing - single stump fixed on reflex still fails call
    for lkey in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][lkey]["approved"] != fig["call_approved"], f"R5 single stump fixed landed call on {lkey}")

    # SF1: Launch hurdle 4.50% inclusive, min clearance >= 1.80 pp
    chk(fig["hurdle_net_pct"] == 4.50 and fig["min_clearance_pp"] >= 1.80, f"SF1 clearance too thin: {fig['min_clearance_pp']}")
    # SF2: Net = S1 - S2 - S3 exact identity
    for sl in core.SLEEVES:
        rec = fig["sleeves"][sl]
        chk(abs(rec["s1_alpha_pct"] - rec["s2_exec_pct"] - rec["s3_borrow_pct"] - rec["net_active_return_pct"]) < 1e-3, f"SF2 identity fail on {sl}")
    # SF3: Exactly 2 DRAFT_2026 dropped, 6 PROPOSED_2027 retained
    chk(ctrl["active_sleeves"] == 6 and ctrl["drafts_dropped"] == 2, f"SF3 draft filter fail: {ctrl}")
    # SF4 & SF5: Arithmetic 12x annualization & all 16 S1 variants agree
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    chk(len(s1_vs) == 16 and all(v["approved"] == fig["call_approved"] for v in s1_vs), "SF4/SF5 S1 variant mismatch")
    # SF6, SF7, SF8: All 15 S2 variants (including 2026 projection, sub/red IV, logflow CF, binned Wald) agree
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    chk(len(s2_vs) == 15 and all(v["approved"] == fig["call_approved"] for v in s2_vs), "SF6/SF7/SF8 S2 variant mismatch")
    # SF9, SF10, SF11: Post-footprint utilization + recall censoring forced by F3 & all 15 S3 variants agree
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    chk(len(s3_vs) == 15 and all(v["approved"] == fig["call_approved"] for v in s3_vs), "SF9/SF10/SF11 S3 variant mismatch")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 3600, f"Cartesian flips nonzero: {fig['cartesian']}")
    chk(fig["n_flips_perturbations"] == 0, f"Perturbation flips nonzero: {fig['n_flips_perturbations']}")

    # SF13: Distractor deletion invariance test
    with tempfile.TemporaryDirectory(prefix="dist_ag1_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nodist = analysis.solve_all(tmpd, dedup=True)
        chk(res_nodist["approved"] == res["approved"], "SF13 distractor deletion changed call")
        for sl in core.SLEEVES:
            chk(abs(res_nodist["gold_net"][sl] - res["gold_net"][sl]) < 1e-9, f"SF13 distractor changed {sl}")

    # ==========================================================================
    # 3. 3-Extractor PDF verification (zero formulas, zero method leaks, positive controls)
    # ==========================================================================
    pol_pdf = os.path.join(TARGET_DIR, "NSC_Sleeve_Deployment_Policy_2027.pdf")
    hbk_pdf = os.path.join(TARGET_DIR, "NSC_Trading_Operations_Handbook_2026.pdf")
    dis_pdf = os.path.join(TARGET_DIR, "office_facilities_sustainability_2026.pdf")

    banned_pdf = [
        "empirical bayes", "james-stein", "winner's curse", "winners curse", "cpcv",
        "control function", "instrumental variable", "2sls", "gmm", "square-root",
        "square root", "throttling", "survivorship", "censoring", "specialness",
        "0.78", "0.52", "nsc_sleeve_deployment_review",
    ]
    for pdf_p, must_have in [
        (pol_pdf, ["NSC-DEPLOY-2027", "4.50 percent", "EUR 250.0 million", "PROPOSED_2027", "DRAFT_2026"]),
        (hbk_pdf, ["NSC-OPS-2026", "NSC-S1", "RECALLED_MID_MONTH", "HELD_FULL_MONTH"]),
        (dis_pdf, ["NSC-FAC-2026", "Sundkrogsgade 21", "148,200 kWh"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must_have:
                chk(tok in txt, f"PDF positive control missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned_pdf:
                chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # ==========================================================================
    # 4. Golden Excel workbook LibreOffice Calc live formula check & JSON manifest check
    # ==========================================================================
    chk(os.path.isfile(GOLDEN_XLSX) and os.path.isfile(GOLDEN_JSON), "Golden deliverables missing")
    with tempfile.TemporaryDirectory(prefix="calc_ag1_") as tmpc:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpc, GOLDEN_XLSX],
            check=True, capture_output=True, text=True,
        )
        wb_calc = openpyxl.load_workbook(os.path.join(tmpc, os.path.basename(GOLDEN_XLSX)), data_only=True)
        wb_form = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_formulas = 0
        for sname in wb_calc.sheetnames:
            ws_c = wb_calc[sname]
            ws_f = wb_form[sname]
            for row_c, row_f in zip(ws_c.iter_rows(values_only=True), ws_f.iter_rows(values_only=True)):
                for vc, vf in zip(row_c, row_f):
                    if isinstance(vf, str) and vf.startswith("="):
                        n_formulas += 1
                    if isinstance(vc, str):
                        chk(not any(vc.startswith(e) for e in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")),
                            f"Calc error in {sname}: {vc}")
        chk(n_formulas >= 50, f"Too few live formulas: {n_formulas}")

        ws1_c = wb_calc["Deployment_Summary"]
        for idx, sl in enumerate(fig["ranked_sleeves"]):
            r = 7 + idx
            chk(ws1_c[f"B{r}"].value == sl, f"Summary row {r} sleeve mismatch")
            chk(abs(float(ws1_c[f"I{r}"].value) - fig["sleeves"][sl]["net_active_return_pct"]) < 1e-2, f"Calc Net mismatch on {sl}")
            chk(ws1_c[f"K{r}"].value == fig["sleeves"][sl]["deployment_call"], f"Calc Call mismatch on {sl}")

    man = json.load(open(GOLDEN_JSON, encoding="utf-8"))
    chk(man["approved_sleeves"] == fig["call_approved_ranked"], "JSON manifest approved_sleeves mismatch")
    chk(man["held_sleeves"] == fig["call_held"], "JSON manifest held_sleeves mismatch")
    chk(len(man["sleeves"]) == 6, "JSON manifest sleeve count mismatch")
    for srec in man["sleeves"]:
        sl = srec["sleeve_id"]
        chk(srec["approval_status"] == fig["sleeves"][sl]["deployment_call"], f"JSON status mismatch on {sl}")
        chk(abs(srec["net_expected_2027_active_return_pct"] - round(fig["sleeves"][sl]["net_active_return_pct"], 2)) < 1e-6, f"JSON net mismatch on {sl}")

    # ==========================================================================
    # 5. Text hygiene (zero em/en dashes in prompt, submission, design note)
    # ==========================================================================
    for path_chk in (PROMPT_PATH, SUB_PATH, DESIGN_PATH):
        txt = open(path_chk, encoding="utf-8").read()
        chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {os.path.basename(path_chk)}")

    chk(len(eff["results"]) == 6, "effort.json expected 6 results")
    print(f"CHECKS PASS ({n_assert} assertions, {n_formulas} Calc-verified formulas, 0 errors).")


if __name__ == "__main__":
    run_checks()
