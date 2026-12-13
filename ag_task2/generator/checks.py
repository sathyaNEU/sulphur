#!/usr/bin/env python3
"""Comprehensive post-build audit for ag_task2 v5:
  - Asserts all 10 semantic forks SF1..SF10 explicitly
  - Asserts strict unimodality on every continuous data column in target/
  - Asserts zero em/en dashes across prompt.txt, submission.md, target/ JSON & PDF, and golden/ deliverables
  - Asserts every formula in golden/slovenia_2027_housing_equalization_model.xlsx has a Calc-cached <v> with zero errors
  - Asserts exact reconciliation between figures.json, golden XLSX, and golden JSON manifest
  - Asserts distractor-deletion invariance across the 3 excluded statistical releases
"""
import csv
import json
import os
import shutil
import sys
import tempfile
import zipfile
import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

EXCEL_ERRORS = {"#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "#NUM!", "Err:"}


def _assert_unimodal(vals, name, bins=30):
    arr = np.asarray(vals, dtype=np.float64)
    lo, hi = np.quantile(arr, 0.01), np.quantile(arr, 0.99)
    hist, _ = np.histogram(arr[(arr >= lo) & (arr <= hi)], bins=bins)
    # Smooth lightly (3-bin moving avg) and count strict interior local maxima > 15% of global peak
    sm = np.convolve(hist.astype(float), [0.25, 0.5, 0.25], mode="same")
    pk = float(sm.max())
    modes = [
        i for i in range(1, len(sm) - 1)
        if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > 0.15 * pk
    ]
    assert len(modes) <= 1, f"Bimodal histogram detected in {name}: modes at bins {modes}, hist={hist.tolist()}"


def check_all():
    with tempfile.TemporaryDirectory(prefix="chk_ag2v5_") as tdir:
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip"), "r") as zf:
            zf.extractall(tdir)
        _check_with_dir(tdir)


def _check_with_dir(tdir):
    gdir = os.path.join(TASK_DIR, "golden")
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)

    # SF1: Active NUTS-2 cohesion treasury dwelling stock closed 2026-12-31
    assert fig["frame_k"]["Zahodna Slovenija"] == 420.0, "SF1 Zahodna frame mismatch"
    assert fig["frame_k"]["Vzhodna Slovenija"] == 440.0, "SF1 Vzhodna frame mismatch"
    assert len(fig["municipalities"]) == 16, "SF1 municipality count mismatch"

    # SF2: Exact multiplicative demographic-fiscal formula
    for t in analysis.TREASURIES:
        tr = fig["treasuries"][t]
        ek_chk = tr["dwellings_k"] * (tr["primary_share_pct"] / 100.0) * (tr["active_occupancy_pct"] / 100.0) - tr["permit_lapse_k"]
        lb_chk = ek_chk * tr["entitlement_eur"] / 1000.0
        assert abs(ek_chk - tr["eligible_households_k"]) < 0.05, f"SF2 eligible mismatch on {t}"
        assert abs(lb_chk - tr["liability_eur_m"]) < 0.05, f"SF2 liability mismatch on {t}"

    # SF3: Left-inclusive ceiling tier assignment & large headroom
    assert fig["treasuries"]["Zahodna Slovenija"]["tier_code"] == "Tier II", "SF3 Zahodna tier"
    assert fig["treasuries"]["Vzhodna Slovenija"]["tier_code"] == "Tier III", "SF3 Vzhodna tier"
    assert fig["stability"]["min_margin_eur_m"] >= 3.0, f"SF3 margin too thin: {fig['stability']}"

    # SF4: Exact deduplication counts & mixed date retention
    d1, d2, d3, d4 = fig["diagnostics"]["S1"], fig["diagnostics"]["S2"], fig["diagnostics"]["S3"], fig["diagnostics"]["S4"]
    assert d1["aud_dedup_rows"] == 48000 and d1["aud_raw_rows"] > 48000, "SF4 audits"
    assert d1["reg_dedup_rows"] == 100000 and d1["reg_raw_rows"] > 100000, "SF4 signs"
    assert d2["int_dedup_rows"] == 28000 and d2["int_raw_rows"] > 28000, "SF4 interviews"
    assert d2["cal_dedup_rows"] == 5000 and d2["cal_raw_rows"] > 5000, "SF4 calibration"
    assert d4["snap_dedup_rows"] == 40000 and d4["snap_raw_rows"] > 40000, "SF4 snapshots"
    assert d4["post_dedup_rows"] == 160000 and d4["post_raw_rows"] > 160000, "SF4 postings"

    # SF5: Step 1 primary-residence share channel-stratified deconvolution & transfer diagnostic
    assert d1["arm_rotation_deg"] > 45.0, "SF5 arm rotation"
    assert d1["bt25_mae_arm_em_pp"] < 0.5 and d1["bt25_mae_pooled_em_pp"] > 5.0, "SF5 transfer check"

    # SF6: Step 2 unanchored annual entitlement mode-specific structural inversion
    assert d2["gamma_cati_full"] > 0.70 and d2["gamma_capi_full"] < 0.20, "SF6 mode anchoring"
    assert d2["pilot_cv_rmse_ols_eur"] < d2["pilot_cv_rmse_inv_eur"] * 0.6, "SF6 pilot CV trap"
    assert abs(d2["outer_hi_bias_ols_eur"]) > 100.0 and abs(d2["outer_hi_bias_inv_eur"]) < 25.0, "SF6 outer bias"

    # SF7: Step 3 competing-risk temporary-permit overcoverage weighted by households_covered=15
    assert d3["h_early_std_mo"] > 0.025 and d3["h_early_blue_mo"] < 0.005, "SF7 early exit hazards"
    assert d3["p_grace_by_class"]["EU_BLUE_CARD"] > 0.80, "SF7 blue card grace deferral"
    assert d3["bt26_mae_surv_k"] < 1.0 and d3["bt26_mae_nom_k"] > 8.0, "SF7 closed 2026 cohort check"

    # SF8: Step 4 full-year utility-verified active occupancy & exact -1.000 conservation
    assert abs(d4["cons_slope_water"] + 1.0) < 0.05 and abs(d4["cons_slope_heat"] + 1.0) < 0.05, "SF8 conservation slopes"
    assert d4["rebuilt_gain"] > 0.008 and d4["agg_gain"] < 0.001, "SF8 CV log-loss trap"

    # SF9: Distractor-deletion invariance (3 excluded Slovenian statistical releases)
    distractors = [
        "slovenia_vineyard_census_2025.csv",
        "industrial_producer_price_index_2024_2026.xlsx",
        "public_library_circulation_2025.json",
    ]
    with tempfile.TemporaryDirectory(prefix="sf9_ag2v5_") as tmp:
        for fn in os.listdir(tdir):
            if fn not in distractors:
                shutil.copy2(os.path.join(tdir, fn), os.path.join(tmp, fn))
        res_nodist = analysis.run_full_analysis(tmp)
        for t in analysis.TREASURIES:
            assert abs(res_nodist["treasuries"][t]["liability_eur_m"] - fig["treasuries"][t]["liability_eur_m"]) < 1e-6, "SF9 distractor leakage"

    # SF10: Full 20,736-combination variant stability & all shortcuts miss tiers
    assert fig["stability"]["total_combinations"] == 20736, "SF10 combo count"
    assert fig["stability"]["tier_flips"] == 0, f"SF10 flips={fig['stability']['tier_flips']}"
    for sname, sc in fig["scenarios"].items():
        assert sc["matches_golden_tiers"] is False, f"SF10 unstumped scenario: {sname}"

    # Unimodality audit on continuous shipped columns
    x1, x2, x3 = [], [], []
    with open(os.path.join(tdir, "e_uprava_signs_of_life_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            x1.append(float(r["postal_receipt_index"]))
            x2.append(float(r["digital_tax_health_index"]))
            x3.append(float(r["municipal_service_index"]))
    _assert_unimodal(x1, "e_uprava.postal_receipt_index")
    _assert_unimodal(x2, "e_uprava.digital_tax_health_index")
    _assert_unimodal(x3, "e_uprava.municipal_service_index")

    rr = []
    with open(os.path.join(tdir, "housing_entitlement_interviews_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            rr.append(float(r["reported_entitlement_eur"]))
    _assert_unimodal(rr, "interviews.reported_entitlement_eur")

    us = []
    with open(os.path.join(tdir, "utility_occupancy_snapshots_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            us.append(float(r["utility_posted_index"]))
    _assert_unimodal(us, "utility_snapshots.utility_posted_index")

    # Zero em/en dashes across prose, PDF, JSON, XLSX
    bad_dash = ("\u2014", "\u2013")
    for fp in [
        os.path.join(TASK_DIR, "prompt.txt"),
        os.path.join(TASK_DIR, "submission.md"),
        os.path.join(tdir, "statutory_appropriation_bands_2027.json"),
        os.path.join(gdir, "slovenia_2027_equalization_filing.json"),
    ]:
        txt = open(fp, encoding="utf-8").read()
        for ch in bad_dash:
            assert ch not in txt, f"Em/en dash found in {fp}"
    pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(tdir, "Parliamentary_Resolution_2027_Housing_Equalization.pdf")).pages)
    for ch in bad_dash:
        assert ch not in pdf_txt, "Em/en dash found in resolution PDF"

    # Golden Excel formula cache & error audit + JSON reconciliation
    xl_path = os.path.join(gdir, "slovenia_2027_housing_equalization_model.xlsx")
    wb_f = openpyxl.load_workbook(xl_path, data_only=False)
    wb_v = openpyxl.load_workbook(xl_path, data_only=True)
    n_formulas = 0
    for sn in wb_f.sheetnames:
        ws_f, ws_v = wb_f[sn], wb_v[sn]
        for row in ws_f.iter_rows():
            for cell in row:
                val = cell.value
                if isinstance(val, str):
                    for ch in bad_dash:
                        assert ch not in val, f"Em/en dash in XLSX {sn}!{cell.coordinate}"
                if isinstance(val, str) and val.startswith("="):
                    n_formulas += 1
                    cv = ws_v[cell.coordinate].value
                    assert cv is not None, f"Uncached formula at {sn}!{cell.coordinate}: {val}"
                    if isinstance(cv, str):
                        for err in EXCEL_ERRORS:
                            assert not cv.startswith(err), f"Excel error at {sn}!{cell.coordinate}: {cv}"

    ws1 = wb_v["Equalization Summary"]
    assert abs(float(ws1["I8"].value) - fig["treasuries"]["Zahodna Slovenija"]["liability_eur_m"]) < 0.02
    assert abs(float(ws1["I9"].value) - fig["treasuries"]["Vzhodna Slovenija"]["liability_eur_m"]) < 0.02
    assert ws1["J8"].value == "Tier II" and ws1["J9"].value == "Tier III"
    assert abs(float(ws1["I10"].value) - fig["national_liability_eur_m"]) < 0.02
    wb_f.close()
    wb_v.close()

    with open(os.path.join(gdir, "slovenia_2027_equalization_filing.json"), encoding="utf-8") as f:
        man = json.load(f)
    assert man["cohesion_treasuries"][0]["assigned_tier_code"] == "Tier II"
    assert man["cohesion_treasuries"][1]["assigned_tier_code"] == "Tier III"
    assert abs(man["national_summary"]["projected_liability_eur_m"] - round(fig["national_liability_eur_m"], 2)) < 1e-6

    print(
        f"CHECKS PASS: SF1-SF10 verified, 5 continuous columns strictly unimodal, "
        f"{n_formulas} Calc-cached formulas with 0 errors, JSON+XLSX reconciled, 0 em/en dashes."
    )


if __name__ == "__main__":
    check_all()
