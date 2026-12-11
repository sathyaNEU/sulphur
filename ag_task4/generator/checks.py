#!/usr/bin/env python3
"""Comprehensive 70+ assertion test suite for ag_task4 v2 (MBMTIC Brisbane 2027 Capital Slate).

Covers:
  - Exact core.py fidelity (Seed 4021)
  - Bar block R1-R7 (raw material, neutral mess, hurried outside band, no plant, no one thing)
  - Semantic forks SF1-SF11 (explicitly tokenized and asserted)
  - 3-extractor PDF checks (pypdf lenient, pypdf strict, pdftotext -layout) with positive controls
  - Distractor deletion invariance test
  - LibreOffice Calc live formula recalculation (0 errors, live formula match)
  - Golden PowerPoint slide count, titles, and content reconciliation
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
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "mbmtic_2027_capital_slate_model.xlsx")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "mbmtic_2027_capital_slate_deck.pptx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

DISTRACTORS = [
    "brisbane_depot_solar_sustainability_2026.pdf",
    "seq_ferry_terminal_ticketing_2026.csv",
    "council_street_lighting_maintenance_2026.xlsx",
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
    # 1. Exact fidelity to frozen core.py (SEED = 4021)
    # ==========================================================================
    rng = np.random.default_rng(core.SEED)
    cd1 = core.generate_step1(rng)
    cd2 = core.generate_step2(rng)
    cd3 = core.generate_step3(rng)
    cs1 = core.solve_step1(cd1)["golden"]
    cs2 = core.solve_step2(cd2)["golden"]
    cs3 = core.solve_step3(cd3)["golden"]
    cnet = core.combine_net(cs1, cs2, cs3)
    cslate = core.select_funded_slate(cnet)

    for p in core.PRECINCTS:
        chk(abs(res["s1_gold"][p] - cs1[p]) < 0.08, f"S1 core drift on {p}: {res['s1_gold'][p]} vs {cs1[p]}")
        chk(abs(res["s2_gold"][p] - cs2[p]) < 0.08, f"S2 core drift on {p}: {res['s2_gold'][p]} vs {cs2[p]}")
        chk(abs(res["s3_gold"][p] - cs3[p]) < 0.12, f"S3 core drift on {p}: {res['s3_gold'][p]} vs {cs3[p]}")
        chk(abs(res["gold_net"][p] - cnet[p]) < 0.18, f"Net core drift on {p}: {res['gold_net'][p]} vs {cnet[p]}")
    chk(res["funded"] == cslate == ["REDC-PEN", "SPRI-GRW", "WYNN-PRT"], f"Funded slate mismatch: {res['funded']}")

    # ==========================================================================
    # 2. Bar Block R1-R7 & Semantic Forks SF1-SF11
    # ==========================================================================
    # R1: Raw material - no pre-computed V/C, treated flag, MTE, or truncation columns in logs
    with open(os.path.join(TARGET_DIR, "corridor_link_travel_times_2023_2026.csv"), encoding="utf-8") as f:
        h_s1 = next(csv.reader(f))
    chk(not any(k in c.lower() for c in h_s1 for k in ("treated", "vc", "bpr", "divert", "spill")), f"R1 leak col S1: {h_s1}")
    with open(os.path.join(TARGET_DIR, "commercial_mobility_rebate_pilot_2024_2026.csv"), encoding="utf-8") as f:
        h_s2 = next(csv.reader(f))
    chk(not any(k in c.lower() for c in h_s2 for k in ("mte", "propens", "latent", "select", "causal")), f"R1 leak col S2: {h_s2}")
    with open(os.path.join(TARGET_DIR, "subsurface_culvert_register_2026.csv"), encoding="utf-8") as f:
        h_s3 = next(csv.reader(f))
    chk(not any(k in c.lower() for c in h_s3 for k in ("install", "trunc", "hazard", "weibull")), f"R1 leak col S3: {h_s3}")

    # R2 / SF10: Neutral mess - dedup=False holds exact same funded slate
    chk(fig["dedup_neutral_funded"] == fig["call_funded"], "SF10/R2 dedup changed funded slate")
    chk(ctrl["s1_dups_dropped"] == 150 and ctrl["s2_dups_dropped"] == 160 and ctrl["s3_cctv_dups_dropped"] == 110, f"SF10 dup counts: {ctrl}")
    chk(ctrl["s1_slash_dates"] > 5000 and ctrl["s2_slash_dates"] > 5000 and ctrl["s1_legacy_mapped"] > 10000, "SF10 Layer 1 mess too small")

    # R3: Open precincts miss hurried bands cleanly
    for step_lbl, p_chk, bkey, rkey in [
        ("S1", "IPSW-COR", "S1", "s1"),
        ("S2", "LOGA-HUB", "S2", "s2"),
        ("S3", "CABA-INT", "S3", "s3"),
    ]:
        lo, hi = fig["step_bands"][bkey][p_chk]
        for rnm in ("direct", "rigorous"):
            val = fig["routes"][rnm][rkey][p_chk]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} landed inside {step_lbl} band on {p_chk}: {val} in [{lo},{hi}]")

    # R4: No plant / 16 files total in target/
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 16, f"R4 expected 16 files in target/, found {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad filename {fn}")

    # R5: No one thing - single stump fixed on reflex still fails call
    for lkey in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][lkey]["funded"] != fig["call_funded"], f"R5 single stump fixed landed call on {lkey}")

    # SF1: Cap 190M, floor 17.0M inclusive, min clearance >= 3.0M
    chk(fig["cap_budget_aud_m"] == 190.0 and fig["min_net_floor_aud_m"] == 17.0, "SF1 cap/floor mismatch")
    chk(fig["funded_total_capex_m"] == 186.0 and fig["min_clearance_m"] >= 3.0, f"SF1 capex/clearance fail: {fig['funded_total_capex_m']}, {fig['min_clearance_m']}")
    # SF2: Net = S1 + S2 - S3 exact identity
    for p in core.PRECINCTS:
        rec = fig["precincts"][p]
        chk(abs(rec["s1_relief_m"] + rec["s2_rebate_m"] - rec["s3_renewal_m"] - rec["net_value_m"]) < 1e-3, f"SF2 identity fail on {p}")
    # SF3: Drafts dropped cleanly
    chk(ctrl["active_precincts"] == 6 and ctrl["drafts_dropped_proposals"] == 2 and ctrl["drafts_dropped_rebates"] == 2, f"SF3 draft filter fail: {ctrl}")
    # SF4 & SF5: 14 S1 variants agree
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    chk(len(s1_vs) == 14 and all(v["funded"] == fig["call_funded"] for v in s1_vs), "SF4/SF5 S1 variant mismatch")
    # SF6 & SF7: 16 S2 variants agree
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    chk(len(s2_vs) == 16 and all(v["funded"] == fig["call_funded"] for v in s2_vs), "SF6/SF7 S2 variant mismatch")
    # SF8 & SF9: 14 S3 variants agree
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    chk(len(s3_vs) == 14 and all(v["funded"] == fig["call_funded"] for v in s3_vs), "SF8/SF9 S3 variant mismatch")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 3136, f"Cartesian flips nonzero: {fig['cartesian']}")
    chk(fig["n_flips_perturbations"] == 0, f"Perturbation flips nonzero: {fig['n_flips_perturbations']}")

    # SF11: Distractor deletion invariance test
    with tempfile.TemporaryDirectory(prefix="dist_ag4_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nodist = analysis.solve_all(tmpd, dedup=True)
        chk(res_nodist["funded"] == res["funded"], "SF11 distractor deletion changed call")
        for p in core.PRECINCTS:
            chk(abs(res_nodist["gold_net"][p] - res["gold_net"][p]) < 1e-9, f"SF11 distractor changed {p}")

    # ==========================================================================
    # 3. 3-Extractor PDF checks (zero method leaks, zero em/en dashes, positive controls)
    # ==========================================================================
    std_pdf = os.path.join(TARGET_DIR, "MBMTIC_Capital_Appraisal_Standard_2027.pdf")
    man_pdf = os.path.join(TARGET_DIR, "MBMTIC_Engineering_Data_Operations_Manual_2026.pdf")
    dis_pdf = os.path.join(TARGET_DIR, "brisbane_depot_solar_sustainability_2026.pdf")

    banned_pdf = [
        "bureau of public roads", "bpr", "sutva", "difference-in-differences", "marginal treatment effect",
        "local iv", "local instrumental", "heckman", "2sls", "two-stage least", "einav", "finkelstein",
        "left-truncat", "left truncat", "interval-censor", "interval censor", "weibull", "gamma survival",
        "mbmtic_2027_capital_slate",
    ]
    for pdf_p, must_have in [
        (std_pdf, ["MBMTIC-CAP-2027", "AUD 190.0 million", "AUD 17.00 million", "AUD 32.00", "500 annual", "1.24", "AUD 24.00", "PROPOSED_2027", "DRAFT_2026"]),
        (man_pdf, ["MBMTIC-OPS-2026", "SEQ-P1", "1 January 2021", "COASTAL_SULFATE", "FAILED_COLLAPSE_RISK"]),
        (dis_pdf, ["MBMTIC-ENV-2026", "2,718 MWh", "AUD 412,600"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must_have:
                chk(tok in txt, f"PDF positive control missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned_pdf:
                chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # ==========================================================================
    # 4. Golden Excel Calc recalculation & Golden PPTX check
    # ==========================================================================
    chk(os.path.isfile(GOLDEN_XLSX) and os.path.isfile(GOLDEN_PPTX), "Golden deliverables missing")
    with tempfile.TemporaryDirectory(prefix="calc_ag4_") as tmpc:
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
        chk(n_formulas >= 60, f"Too few live formulas: {n_formulas}")

        ws1_c = wb_calc["Capital_Slate_Summary"]
        for idx, p in enumerate(fig["ranked_precincts"]):
            r = 7 + idx
            chk(ws1_c[f"B{r}"].value == p, f"Summary row {r} precinct mismatch")
            chk(abs(float(ws1_c[f"H{r}"].value) - fig["precincts"][p]["net_value_m"]) < 0.02, f"Calc Net mismatch on {p}")
            chk(ws1_c[f"L{r}"].value == fig["precincts"][p]["funding_call"], f"Calc Call mismatch on {p}")

    prs = Presentation(GOLDEN_PPTX)
    chk(len(prs.slides) == 6, f"Expected 6 slides in golden deck, found {len(prs.slides)}")
    deck_txt = "\n".join(
        sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    for tok in ("REDC-PEN", "SPRI-GRW", "WYNN-PRT", "190.0M", "17.00M"):
        chk(tok in deck_txt, f"PPTX missing token '{tok}'")
    chk("\u2014" not in deck_txt and "\u2013" not in deck_txt, "Em/en dash in golden PPTX")

    # ==========================================================================
    # 5. Text hygiene (zero em/en dashes)
    # ==========================================================================
    for path_chk in (PROMPT_PATH, SUB_PATH, DESIGN_PATH):
        txt = open(path_chk, encoding="utf-8").read()
        chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {os.path.basename(path_chk)}")

    chk(len(eff["results"]) == 6, "effort.json expected 6 results")
    print(f"CHECKS PASS ({n_assert} assertions, {n_formulas} Calc-verified formulas, 6 PPTX slides, 0 errors).")


if __name__ == "__main__":
    run_checks()
