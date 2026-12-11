#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task6 v2 (Trondelag Regional Enterprise Board 2027 Renewal Review)."""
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
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "treb_2027_cluster_renewal_model.xlsx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

DISTRACTORS = [
    "trondheim_office_facilities_report_2026.pdf",
    "nordic_trade_fair_travel_expenses_2026.csv",
    "regional_broadband_tower_uptime_2026.xlsx",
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

    # 1. Core.py fidelity (SEED = 6021 with decoupled per-step RNGs)
    cd1 = core.generate_step1(np.random.default_rng(core.SEED + 101))
    cd2 = core.generate_step2(np.random.default_rng(core.SEED + 202))
    cd3 = core.generate_step3(np.random.default_rng(core.SEED + 303))
    cs1, cs2, cs3 = core.solve_step1(cd1)["golden"], core.solve_step2(cd2)["golden"], core.solve_step3(cd3)["golden"]
    cnet = core.combine_net(cs1, cs2, cs3)
    for c in core.CLUSTERS:
        chk(abs(res["s1_gold"][c] - cs1[c]) < 0.05, f"S1 core drift {c}")
        chk(abs(res["s2_gold"][c] - cs2[c]) < 0.08, f"S2 core drift {c}")
        chk(abs(res["s3_gold"][c] - cs3[c]) < 0.05, f"S3 core drift {c}")
        chk(abs(res["gold_net"][c] - cnet[c]) < 0.12, f"Net core drift {c}")
        chk(res["gold_tiers"][c] == core.classify_tier(cnet[c]), f"Tier mismatch {c}")

    # 2. Bar Block R1-R7 & Semantic Forks SF1-SF10
    with open(os.path.join(TARGET_DIR, "sme_modernization_grant_panel_2023_2026.csv"), encoding="utf-8") as f:
        h1 = next(csv.reader(f))
    chk(not any(k in col.lower() for col in h1 for k in ("cate", "ipw", "propens", "odds", "flag")), f"R1 bad col S1: {h1}")
    with open(os.path.join(TARGET_DIR, "stabilization_credit_quarterly_panel_2024_2026.csv"), encoding="utf-8") as f:
        h2 = next(csv.reader(f))
    chk(not any(k in col.lower() for col in h2 for k in ("ashenfelter", "rtm", "reversion", "flag")), f"R1 bad col S2: {h2}")
    with open(os.path.join(TARGET_DIR, "export_voucher_establishment_sales_2023_2026.csv"), encoding="utf-8") as f:
        h3 = next(csv.reader(f))
    chk(not any(k in col.lower() for col in h3 for k in ("cannib", "pretrend", "treated", "flag")), f"R1 bad col S3: {h3}")

    # SF9 / R2: Neutral mess
    chk(fig["dedup_neutral_tiers"] == fig["call_tiers"], "SF9/R2 dedup flipped call")
    chk(ctrl["s1_dups_dropped"] == 150 and ctrl["s2_dups_dropped"] == 180 and ctrl["s3_dups_dropped"] == 110, f"SF9 dup counts: {ctrl}")

    # R3: Hurried misses open cluster bands
    for st_l, cl_c, bk, rk in [("S1", "VERD-FAB", "S1", "s1"), ("S2", "STJO-LOG", "S2", "s2"), ("S3", "NAMS-FOR", "S3", "s3")]:
        lo, hi = fig["step_bands"][bk][cl_c]
        for rnm in ("direct", "rigorous"):
            val = fig["routes"][rnm][rk][cl_c]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} inside {st_l} band on {cl_c}: {val} in [{lo},{hi}]")

    # R4: 15 files, clean filenames
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 15, f"R4 expected 15 files, got {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad name {fn}")

    # R5: No one thing
    for lkey in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][lkey]["tiers"] != fig["call_tiers"], f"R5 single stump fixed landed call on {lkey}")

    # SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8
    chk(fig["line_renew_nok_m"] == 44.0 and fig["line_trans_nok_m"] == 28.0 and fig["min_clearance_m"] >= 4.0, "SF1 clearance fail")
    for c in core.CLUSTERS:
        rec = fig["clusters"][c]
        chk(abs(rec["s1_grant_m"] + rec["s2_stab_m"] + rec["s3_voucher_m"] - rec["total_causal_va_m"]) < 1e-3, f"SF2 sum fail {c}")
    chk(ctrl["active_clusters"] == 6 and ctrl["drafts_dropped_proposals"] == 2 and ctrl["drafts_dropped_firm_mix"] == 2, f"SF3 drafts fail: {ctrl}")
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    chk(len(s1_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s1_vs), "SF4 S1 variants fail")
    chk(len(s2_vs) == 25 and all(v["tiers"] == fig["call_tiers"] for v in s2_vs), "SF5/SF6 S2 variants fail")
    chk(len(s3_vs) == 18 and all(v["tiers"] == fig["call_tiers"] for v in s3_vs), "SF7/SF8 S3 variants fail")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 6300, f"Cartesian fail: {fig['cartesian']}")
    chk(fig["n_flips_perturbations"] == 0, f"Perturbation flips: {fig['n_flips_perturbations']}")

    # SF10: Distractor deletion invariance
    with tempfile.TemporaryDirectory(prefix="dist_ag6_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS: continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nd = analysis.solve_all(tmpd, dedup=True)
        chk(res_nd["gold_tiers"] == res["gold_tiers"], "SF10 distractor deletion changed call")
        for c in core.CLUSTERS:
            chk(abs(res_nd["gold_net"][c] - res["gold_net"][c]) < 1e-9, f"SF10 distractor changed {c}")

    # 3. 3-Extractor PDF checks
    pol_p = os.path.join(TARGET_DIR, "TREB_Regional_Renewal_Policy_2027.pdf")
    ops_p = os.path.join(TARGET_DIR, "TREB_Program_Data_Operations_Guide_2026.pdf")
    dis_p = os.path.join(TARGET_DIR, "trondheim_office_facilities_report_2026.pdf")
    banned = [
        "angrist", "inverse probability", "ipw", "aipw", "ashenfelter", "regression to the mean",
        "regression-to-the-mean", "regression discontinuity", "local-linear", "ancova", "difference-in-differences",
        "callaway", "cannibalization", "cannibalisation", "business-stealing", "trewdb_2027_cluster", "treb_2027_cluster",
    ]
    for pdf_p, must in [
        (pol_p, ["TREB-POL-2027", "NOK 44.00 million", "NOK 28.00 million", "PROPOSED_2027", "DRAFT_2026"]),
        (ops_p, ["TREB-OPS-2026", "TRD-C1", "MICRO_LOCAL", "ENROLLED", "SAME_CATCHMENT_NONRECIP"]),
        (dis_p, ["TREB-FAC-2026", "Jan-Oct 2026", "112,400 kWh"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must: chk(tok in txt, f"PDF missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned: chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # 4. Golden Calc recalculation
    chk(os.path.isfile(GOLDEN_XLSX), "Golden XLSX missing")
    with tempfile.TemporaryDirectory(prefix="calc_ag6_") as tmpc:
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpc, GOLDEN_XLSX], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(tmpc, os.path.basename(GOLDEN_XLSX)), data_only=True)
        wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_form = 0
        for sn in wb_c.sheetnames:
            for rc, rf in zip(wb_c[sn].iter_rows(values_only=True), wb_f[sn].iter_rows(values_only=True)):
                for vc, vf in zip(rc, rf):
                    if isinstance(vf, str) and vf.startswith("="): n_form += 1
                    if isinstance(vc, str):
                        chk(not any(vc.startswith(e) for e in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")), f"Calc err {sn}: {vc}")
        chk(n_form >= 60, f"Too few formulas: {n_form}")
        ws1 = wb_c["Renewal_Summary"]
        for idx, c in enumerate(fig["ranked_clusters"]):
            r = 7 + idx
            chk(ws1[f"B{r}"].value == c, f"Row {r} cluster mismatch")
            chk(abs(float(ws1[f"G{r}"].value) - fig["clusters"][c]["total_causal_va_m"]) < 0.05, f"Calc total mismatch {c}")
            chk(ws1[f"J{r}"].value == fig["clusters"][c]["renewal_tier"], f"Calc tier mismatch {c}")

    for path_chk in (PROMPT_PATH, SUB_PATH, DESIGN_PATH):
        txt = open(path_chk, encoding="utf-8").read()
        chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(path_chk)}")

    chk(len(eff["results"]) == 6, "effort.json expected 6 results")
    print(f"CHECKS PASS ({n_assert} assertions, {n_form} Calc-verified formulas, 0 errors).")


if __name__ == "__main__":
    run_checks()
