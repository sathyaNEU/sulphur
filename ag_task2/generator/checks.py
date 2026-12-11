#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task2 v2 (FMSRO Finland 2027 Equalization Register)."""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "fmsro_2027_municipal_register_conformed.csv")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "fmsro_2027_register_allocation_model.xlsx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

DISTRACTORS = [
    "finnish_public_library_circulation_2026.pdf",
    "municipal_winter_road_salt_tonnage_2026.csv",
    "archipelago_commuter_ferry_fuel_2026.xlsx",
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

    # 1. Core.py fidelity (SEED = 2021)
    cd1, cd2, cd3 = core.generate_step1_data(), core.generate_step2_data(), core.generate_step3_data()
    cs1, cs2, cs3 = core.solve_step1(cd1)["golden"], core.solve_step2(cd2)["golden"], core.solve_step3(cd3)["golden"]
    ctot = core.combine_tot(cs1, cs2, cs3)
    for r in core.REGIONS:
        chk(abs(res["s1_gold"][r] - cs1[r]) < 0.05, f"S1 core drift {r}")
        chk(abs(res["s2_gold"][r] - cs2[r]) < 0.05, f"S2 core drift {r}")
        chk(abs(res["s3_gold"][r] - cs3[r]) < 0.05, f"S3 core drift {r}")
        chk(abs(res["gold_tot"][r] - ctot[r]) < 0.10, f"Total core drift {r}")
        chk(res["gold_tiers"][r] == core.classify_tier(ctot[r]), f"Tier mismatch {r}")

    # 2. Bar block R1-R7 & Semantic forks
    for fn, bads in [
        ("incomes_register_payroll_2024_2026.csv", ("hq_share", "qmle", "true_fte", "flag", "is_multi", "in_recon")),
        ("micro_labour_panel_survey_2024_2026.csv", ("bridge", "fatigue", "true_rate", "flag")),
        ("public_hr_detailed_subregister_2024_2026.csv", ("simpson", "coverage", "stratified", "flag")),
    ]:
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            hdr = next(csv.reader(f))
        chk(not any(b in col.lower() for col in hdr for b in bads), f"R1 bad col in {fn}: {hdr}")

    chk(fig["dedup_neutral_tiers"] == fig["call_tiers"], "R2 dedup flipped call")
    chk(ctrl["s1_payroll_dups"] == 140 and ctrl["s1_sites_dups"] == 85 and ctrl["s2_dups_dropped"] == 210 and ctrl["s3_dups_dropped"] == 160, f"Dup counts mismatch: {ctrl}")

    # R3: Hurried misses open bands
    for st_l, rg, bk, rk in [("S1", "UUSI-HEL", "S1", "s1"), ("S2", "POHJ-OUL", "S2", "s2"), ("S3", "PIRK-TAM", "S3", "s3")]:
        lo, hi = fig["step_bands"][bk][rg]
        for rnm in ("direct", "rigorous"):
            val = fig["routes"][rnm][rk][rg]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} inside {st_l} band on {rg}: {val} in [{lo},{hi}]")

    # R4: 15 files, clean filenames
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 15, f"R4 expected 15 files, got {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad name {fn}")

    # R5: No one thing
    for lkey in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][lkey]["tiers"] != fig["call_tiers"], f"R5 single stump fixed landed call on {lkey}")

    # SF1, SF2, SF3, SF4, SF5, SF6
    chk(fig["fund_eur_m"] == 300.0 and fig["line_t1_k"] == 120.0 and fig["line_t2_k"] == 85.0 and fig["min_clearance_k"] >= 7.5, "SF1 clearance fail")
    chk(abs(sum(fig["fund_alloc_eur_m"].values()) - 300.0) < 0.05, "SF1 fund sum != 300.0")
    chk(ctrl["active_districts"] == 6 and ctrl["drafts_dropped_plan"] == 2 and ctrl["drafts_dropped_hh"] == 2, f"SF6 draft filter fail: {ctrl}")
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    chk(len(s1_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s1_vs), "SF1/SF2 S1 variants fail")
    chk(len(s2_vs) == 16 and all(v["tiers"] == fig["call_tiers"] for v in s2_vs), "SF3/SF4 S2 variants fail")
    chk(len(s3_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s3_vs), "SF5 S3 variants fail")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 3136, f"SF1-SF5 Cartesian fail: {fig['cartesian']}")
    chk(fig["n_flips_perturbations"] == 0, f"Perturbation flips: {fig['n_flips_perturbations']}")

    # SF6: Distractor deletion invariance
    with tempfile.TemporaryDirectory(prefix="dist_ag2_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nd = analysis.solve_all(tmpd, dedup=True)
        chk(res_nd["gold_tiers"] == res["gold_tiers"], "SF6 distractor deletion changed call")
        for r in core.REGIONS:
            chk(abs(res_nd["gold_tot"][r] - res["gold_tot"][r]) < 1e-9, f"SF6 distractor changed {r}")

    # 3. 3-Extractor PDF checks
    std_p = os.path.join(TARGET_DIR, "FMSRO_Register_Equalization_Standard_2027.pdf")
    ops_p = os.path.join(TARGET_DIR, "FMSRO_Administrative_Register_Guide_2026.pdf")
    dis_p = os.path.join(TARGET_DIR, "finnish_public_library_circulation_2026.pdf")
    banned = [
        "fractional logit", "quasi-mle", "poisson glm", "negative binomial", "simpson",
        "horvitz-thompson", "empirical bayes", "rotation-group fatigue", "huber", "fmsro_2027_register",
    ]
    for pdf_p, must in [
        (std_p, ["FMSRO-REG-2027", "EUR 300 million", "120 thousand FTE", "85 thousand FTE", "APPROVED_2027"]),
        (ops_p, ["FMSRO-OPS-2026", "FI-D1", "TILI_KESKUS_BUREAU", "CAPI_4WK", "WEB_FIRST_1WK", "HEALTH_WELFARE"]),
        (dis_p, ["FMCS-LIB-2026", "Jan-Oct 2026", "67.4 million"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must:
                chk(tok in txt, f"PDF missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned:
                chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # 4. Golden CSV + Calc recalculation
    chk(os.path.isfile(GOLDEN_CSV) and os.path.isfile(GOLDEN_XLSX), "Golden deliverable missing")
    with open(GOLDEN_CSV, encoding="utf-8") as f:
        gcsv = list(csv.DictReader(f))
    chk(len(gcsv) == 6, f"Golden CSV expected 6 rows, got {len(gcsv)}")
    chk(abs(sum(float(r["equalization_allocation_eur_m"]) for r in gcsv) - 300.0) < 0.01, "Golden CSV alloc sum != 300")

    with tempfile.TemporaryDirectory(prefix="calc_ag2_") as tmpc:
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpc, GOLDEN_XLSX], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(tmpc, os.path.basename(GOLDEN_XLSX)), data_only=True)
        wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_form = 0
        for sn in wb_c.sheetnames:
            for rc, rf in zip(wb_c[sn].iter_rows(values_only=True), wb_f[sn].iter_rows(values_only=True)):
                for vc, vf in zip(rc, rf):
                    if isinstance(vf, str) and vf.startswith("="):
                        n_form += 1
                    if isinstance(vc, str):
                        chk(not any(vc.startswith(e) for e in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")), f"Calc err {sn}: {vc}")
        chk(n_form >= 90, f"Too few formulas: {n_form}")
        ws1 = wb_c["Equalization_Summary"]
        for idx, r in enumerate(fig["ranked_districts"]):
            rr = 7 + idx
            chk(ws1[f"B{rr}"].value == r, f"Row {rr} district mismatch")
            chk(abs(float(ws1[f"G{rr}"].value) - fig["districts"][r]["total_active_k"]) < 0.05, f"Calc total mismatch {r}")
            chk(abs(float(ws1[f"I{rr}"].value) - fig["districts"][r]["fund_alloc_eur_m"]) < 0.05, f"Calc alloc mismatch {r}")
            chk(ws1[f"L{rr}"].value == fig["districts"][r]["grant_tier"], f"Calc tier mismatch {r}")

    for path_chk in (PROMPT_PATH, SUB_PATH, DESIGN_PATH):
        txt = open(path_chk, encoding="utf-8").read()
        chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(path_chk)}")

    chk(len(eff["results"]) == 6, "effort.json expected 6 results")
    print(f"CHECKS PASS ({n_assert} assertions, {n_form} Calc-verified formulas, 0 errors).")


if __name__ == "__main__":
    run_checks()
