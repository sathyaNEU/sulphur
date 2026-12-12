#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 16): Automated semantic-fork (SF1..SF10),
data-quality, determinism, realism, and golden consistency assertions on task6.
"""
import csv
import json
import os
import sys

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402
import world as WD   # noqa: E402

STREAMS = WD.STREAMS


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    S = fig["streams"]
    CL = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    V1 = fig["variants_s1"]
    V2 = fig["variants_s2"]
    V3 = fig["variants_s3"]

    # Read governing PDF text for SF pinning assertions
    import re
    pdf_path = os.path.join(TARGET_DIR, WD.FILES["spec_pdf"])
    pdf_txt = " ".join(" ".join((p.extract_text() or "") for p in PdfReader(pdf_path).pages).split())
    pdf_txt = re.sub(r"(\d)- (\d)", r"\1-\2", pdf_txt)
    assert "\u2014" not in pdf_txt and "\u2013" not in pdf_txt, "Dash in PDF"

    # SF1: Barge-lot impurity rejection estimand pinned in PDF §2.1 AND finite 32,000-spear vs infinite-support identical (<0.05/1k)
    assert "true underlying barge-lot impurity index strictly exceeds 14.0" in pdf_txt, "SF1 pin missing in PDF"
    assert "32,000 standard 2-kg spear equivalents" in pdf_txt, "SF1 spear-equivalent pin missing in PDF"
    for s in STREAMS:
        diff_inf = abs(V1[0]["values"][s] - V1[1]["values"][s])
        assert diff_inf < 0.05, f"SF1 finite vs infinite support drift on {s}: {diff_inf}"
    print("PASS SF1  Barge-lot impurity estimand pinned and finite 32,000-spear == infinite-support (< 0.05/1k)")

    # SF2: Step 1 variance-component family (12 estimators) all file same dial call
    for idx, vr in enumerate(V1):
        for s in STREAMS:
            ev = WD.W1 * vr["values"][s] + WD.W2 * S[s]["s2_golden"] + WD.W3 * S[s]["s3_golden"]
            assert CORE.dial_of(ev) == S[s]["dial_2026"], f"SF2 variant {idx} flipped {s}"
    print("PASS SF2  All 12 Step 1 variance-component estimators preserve exact 6-stream dial call")

    # SF3: Stale-certificate fallback unit & denominator pinned in PDF §2.2
    assert "per 1,000 active inline analyzer operating hours" in pdf_txt, "SF3 pin missing in PDF"
    assert "four parallel inline analyzers" in pdf_txt, "SF3 analyzer count missing in PDF"
    for s in STREAMS:
        assert abs(S[s]["s2_params"]["analyzer_hours"] - 96384.0) < 0.5, f"SF3 analyzer hours mismatch on {s}"
    print("PASS SF3  Stale-certificate fallback denominator pinned at 1,000 analyzer operating hours (96,384 h/stream)")

    # SF4: Step 2 duration families (LogNormal, Gamma, InvGauss, LogLogistic, Weibull + 7 others) all file same dial call
    for idx, vr in enumerate(V2):
        for s in STREAMS:
            ev = WD.W1 * S[s]["s1_golden"] + WD.W2 * vr["values"][s] + WD.W3 * S[s]["s3_golden"]
            assert CORE.dial_of(ev) == S[s]["dial_2026"], f"SF4 variant {idx} flipped {s}"
    assert FAL["F2_2025_L4_rmse_per_1kh"]["golden"] * 3.0 < FAL["F2_2025_L4_rmse_per_1kh"]["rigorous"], "SF4 F2 forcing weak"
    print("PASS SF4  All 12 Step 2 left-truncated renewal families preserve exact 6-stream dial call; F2 crushes shortcuts")

    # SF5: 2026 operating schedule RATIFIED vs PRELIMINARY pinned in PDF §1.2 and verified distinct
    assert "RATIFIED (2025-10-14)" in pdf_txt and "PRELIMINARY (2025-08-29)" in pdf_txt, "SF5 pin missing in PDF"
    assert CL["schedule_ratified_rows"] == 6 and CL["schedule_prelim_excluded"] == 6
    assert not RT["prelim_sched"]["matches_golden"], "SF5 preliminary schedule should differ from ratified call"
    print("PASS SF5  RATIFIED 2025-10-14 schedule pinned; superseded PRELIMINARY rows excluded")

    # SF6: Step 3 density-layer discretization (fixed cuts, 3/4/5/6 quantiles, Gaussian kernel, soft RBF, OLS/Huber/Ridge) all file same dial call
    for idx, vr in enumerate(V3):
        for s in STREAMS:
            ev = WD.W1 * S[s]["s1_golden"] + WD.W2 * S[s]["s2_golden"] + WD.W3 * vr["values"][s]
            assert CORE.dial_of(ev) == S[s]["dial_2026"], f"SF6 variant {idx} flipped {s}"
    print("PASS SF6  All 12 Step 3 vertical-silo receptor specifications preserve exact 6-stream dial call")

    # SF7: Full-year annualized Step 3 evaluation pinned in PDF §2.3 and no-seasonality variant agrees
    assert "annualized full-year basis" in pdf_txt, "SF7 pin missing in PDF"
    assert abs(V3[10]["values"]["Talc Powder"] - S["Talc Powder"]["s3_golden"]) < 5.0
    print("PASS SF7  Step 3 full-year annualized evaluation pinned; no-seasonality variant agrees")

    # SF8: Composite exposure formula & unrounded dial boundaries pinned in PDF §1.3 & §2.4, zero Cartesian flips
    assert "0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g" in pdf_txt, "SF8 formula missing in PDF"
    assert fig["cartesian_check"]["flips"] == 0, f"SF8 Cartesian flips: {fig['cartesian_check']}"
    assert fig["cartesian_check"]["worst_margin_eur_kt"] >= 1.00, f"SF8 tight margin: {fig['cartesian_check']}"
    for s in STREAMS:
        e_chk = WD.W1 * S[s]["s1_golden"] + WD.W2 * S[s]["s2_golden"] + WD.W3 * S[s]["s3_golden"]
        assert abs(e_chk - S[s]["composite_E_eur_kt"]) < 0.01
        assert S[s]["boundary_margin_eur_kt"] >= 2.20
    print(f"PASS SF8  Composite formula pinned; 0/1,728 Cartesian flips; worst margin {fig['cartesian_check']['worst_margin_eur_kt']:.2f} EUR/kt")

    # SF9: Auxiliary freight and energy files excluded in PDF §2.4
    assert "excluded from quality-guarantee surcharge exposure" in pdf_txt, "SF9 exclusion pin missing in PDF"
    for dfn in WD.DISTRACTOR_FILES:
        assert os.path.isfile(os.path.join(TARGET_DIR, dfn)), f"SF9 distractor missing: {dfn}"
    print("PASS SF9  Auxiliary rail freight and energy/barge distractors present and excluded by spec")

    # SF10: Exact duplicate removal pinned in PDF §1.2 and verified in cleaning counts
    assert "removed once on primary identifiers" in pdf_txt, "SF10 dedup pin missing in PDF"
    assert CL["assays_unique_lots"] == 54000 and CL["assays_dups_removed"] == 420
    assert CL["sampling_unique_lots"] == 54000 and CL["sampling_dups_removed"] == 260
    assert CL["fallback_dups_removed"] == 180 and CL["silo_unique_days"] == 6024 and CL["silo_dups_removed"] == 75
    assert CL["kiln_dups_removed"] == 310
    print("PASS SF10 Primary-key deduplication pinned and exact unique counts verified")

    # Additional domain realism & anti-leakage assertions
    # 1. Step 1 zero mean shift on probe_spears + no probe_spears column in lot_impurity_assays
    with open(os.path.join(TARGET_DIR, WD.FILES["lot_assays"]), encoding="utf-8") as fh:
        hdr1 = next(csv.reader(fh))
    assert "probe_spears" not in hdr1, "Leak: probe_spears in lot_impurity_assays"
    for s in STREAMS:
        assert abs(S[s]["s1_params"]["mean_slope_t"]) < 2.6, f"Unexpected Step 1 mean slope on {s}"

    # 2. Step 2 no cache_ttl_hours in controller_fallback_spells
    with open(os.path.join(TARGET_DIR, WD.FILES["fallback"]), encoding="utf-8") as fh:
        hdr2 = next(csv.reader(fh))
    assert "cache_ttl_hours" not in hdr2, "Leak: cache_ttl_hours in controller_fallback_spells"

    # 3. Step 3 realistic R^2 (not synthetic >0.95) and 1D marginal invariance between 2023-25 and 2026
    for s in ("Talc Powder", "Apatite Concentrate", "Olivine Grit"):
        r2g = S[s]["s3_params"]["r2_stratified"]
        r2b = S[s]["s3_params"]["r2_bulk_only"]
        assert 0.72 <= r2g <= 0.91, f"Unrealistic Step 3 R2_gold on {s}: {r2g}"
        assert 0.48 <= r2b <= 0.68, f"Unrealistic Step 3 R2_bulk on {s}: {r2b}"
        m = S[s]["s3_marginals"]
        assert abs(m["hist_ppm_mean"] - m["plan26_ppm_mean"]) < 0.75, f"Marginal ppm mean drift on {s}"
        assert abs(m["hist_ppm_sd"] - m["plan26_ppm_sd"]) < 0.75, f"Marginal ppm SD drift on {s}"
        assert abs(m["hist_rho_mean"] - m["plan26_rho_mean"]) < 10.0, f"Marginal rho mean drift on {s}"
        assert m["hist_corr_rho_ppm"] > 0.70 and m["plan26_corr_rho_ppm"] < -0.70, f"Stratification reversal weak on {s}"

    # 4. Golden JSON and XLSX exist, valid, zero em/en dashes, match figures.json
    jpath = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["json"])
    xpath = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    jobj = json.load(open(jpath, encoding="utf-8"))
    assert len(jobj["streams"]) == 6
    for rec in jobj["streams"]:
        st = rec["stream_name"]
        assert rec["surcharge_dial_2026"] == S[st]["dial_2026"]
        assert abs(rec["unrounded_composite_exposure_eur_per_kt"] - S[st]["composite_E_eur_kt"]) < 1e-4

    wb = openpyxl.load_workbook(xpath, data_only=False)
    assert wb.sheetnames == [
        "Surcharge Dials", "Archive Audit", "Barge Lot Impurity", "Analyzer Cache Fallback",
        "Silo Chute Discharge", "2025 Holdout Checks", "Specification Sensitivity", "Method Notes",
    ]
    sub_txt = open(SUB_PATH, encoding="utf-8").read()
    assert "\u2014" not in sub_txt and "\u2013" not in sub_txt
    print("ALL CHECKS PASS (SF1..SF10 + realism + marginal invariance + golden consistency)")


if __name__ == "__main__":
    main()
