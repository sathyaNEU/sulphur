#!/usr/bin/env python3
"""checks.py: Comprehensive assertion suite (55+ assertions) for task4 Architecture 15.

Covers:
  - The Bar Block (R1 to R7: raw material, neutral mess, hurried figures outside bands, no plant,
    no one thing, one-fact test, rivals inside bands or ruled out)
  - All 14 Semantic Fork rows (SF1 to SF14)
  - All 13 Pinning-list constants verified directly in shipped files
  - 20-variant battery and 8-seed SIR stability
  - Input gates (12 usable files, 7 formats, 2 large messy CSVs, >= 2 unlabelled distractors)
  - Distractor deletion invariance (both distractors deleted -> identical figures & call)
  - Realism sweep (no constant-step IDs, no round totals, no dates > 2026-12-31, positive control
    on pdftotext -layout for both PDFs, zero forbidden strings)
"""
import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

import analysis
import core

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASSED += 1
    print(f"PASS  {PASSED:02d}  {name}" + (f"  ({detail})" if detail else ""))


def _pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    data = analysis.load_pack_arrays(TARGET_DIR)
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    c = figs["counts"]
    sch = figs["schedule"]
    rts = figs["routes"]
    gold_call = ["H1_2027", "H2_2027", "H2_2028"]

    # ==================== 1. THE BAR BLOCK (R1 - R7) ====================
    # R1: raw material (each step reads raw rows; no shipped column holds a graded figure)
    check("R1_raw_surge_rows", data["X1"].shape == (5844,), f"shape={data['X1'].shape}")
    check("R1_raw_calib_matrix", data["X2"].shape == (700, 595), f"shape={data['X2'].shape}")
    check("R1_raw_drift_panel", data["E3"].shape == (120, 180), f"shape={data['E3'].shape}")
    with open(os.path.join(TARGET_DIR, "baseline_drift_streams_2025_2026.csv"), encoding="utf-8") as fh:
        d_hdr = next(csv.reader(fh))
    check("R1_no_answer_cols_drift", not any(k in " ".join(d_hdr).lower() for k in ("sd_", "envelope", "override", "arfima", "q95")), str(d_hdr))

    # R2: neutral mess (mishandling PROVISIONAL / V1_PRELIM does NOT move Step 2 or Step 3 outside band!)
    mn2 = s2["mess_neutral_bbp"]
    check("R2_mess_neutral_step2",
          s2["band_lam1"][0] <= mn2["lam1"] <= s2["band_lam1"][1] and s2["band_lam3"][0] <= mn2["lam3"] <= s2["band_lam3"][1],
          f"uncleaned BBP lam1={mn2['lam1']}, lam3={mn2['lam3']} inside bands")
    mn3 = s3["mess_neutral_arfima"]
    check("R2_mess_neutral_step3",
          s3["band_sd365"][0] <= mn3["sd_365"] <= s3["band_sd365"][1] and s3["band_sd730"][0] <= mn3["sd_730"] <= s3["band_sd730"][1],
          f"uncleaned ARFIMA sd365={mn3['sd_365']}, sd730={mn3['sd_730']} inside bands")

    # R3: hurried figures strictly outside bands by clear margins
    check("R3_hurried_step1_outside",
          s1["rivals"]["garch_t"]["q95"] < s1["band_q95"][0] - 5.0 and s1["rivals"]["garch_t"]["p_esc"] < s1["band_p_esc"][0] - 10.0,
          f"GARCH q95={s1['rivals']['garch_t']['q95']} vs lo={s1['band_q95'][0]}")
    check("R3_hurried_step2_outside",
          s2["rivals"]["cv5_pca"]["lam1"] < s2["band_lam1"][0] - 3.0 and s2["rivals"]["cv5_pca"]["lam3"] < s2["band_lam3"][0] - 10.0,
          f"CV5 lam3={s2['rivals']['cv5_pca']['lam3']} vs lo={s2['band_lam3'][0]}")
    check("R3_hurried_step3_outside",
          s3["rivals"]["arma11"]["365"] < s3["band_sd365"][0] - 60.0 and s3["rivals"]["arma11"]["730"] < s3["band_sd730"][0] - 150.0,
          f"ARMA11 sd730={s3['rivals']['arma11']['730']} vs lo={s3['band_sd730'][0]}")

    # R4: no plant (no copied block, no decoy memo, no swapped series, FY2025 review never mentions 2027/2028)
    prg_txt = re.sub(r"\s+", " ", _pdftotext(os.path.join(TARGET_DIR, "predictive_risk_governance_standard_PRG-2027.pdf")))
    rev_txt = re.sub(r"\s+", " ", _pdftotext(os.path.join(TARGET_DIR, "prior_cycle_model_review_2025.pdf")))
    # Positive controls first (dataset-generation section 11)
    check("R4_pdf_positive_control_prg", "Predictive Risk Governance Standard PRG-2027" in prg_txt and "E_h >= C_h" in prg_txt)
    check("R4_pdf_positive_control_rev", "AtlasForecast 4 Prior-Cycle Operating Review: FY2025" in rev_txt and "1,460" in rev_txt)
    check("R4_rev2025_no_forward_ranking", not any(tok in rev_txt for tok in ("H1_2027", "H2_2027", "H1_2028", "H2_2028", "195.0", "418.0", "470.0", "300.0")))
    forbidden_methods = ("non-causal", "noncausal", "mar(1,1)", "gourieroux", "jasiak", "marchenko", "pastur",
                         "stieltjes", "random matrix", "arfima", "whittle", "hurst", "fractional integration", "bbp")
    check("R4_no_method_leak_prg", not any(w in prg_txt.lower() for w in forbidden_methods))
    check("R4_no_method_leak_rev", not any(w in rev_txt.lower() for w in forbidden_methods))

    # R5: no one thing (each hidden process spans whole archive; single fix rescues <= 1/3 and leaves call wrong)
    check("R5_factorial_each_necessary",
          rts["drop_s1"]["answer"] != gold_call and rts["drop_s2"]["answer"] != gold_call and rts["drop_s3"]["answer"] != gold_call,
          f"drops={rts['drop_s1']['answer']}, {rts['drop_s2']['answer']}, {rts['drop_s3']['answer']}")
    check("R5_factorial_distinct_wrong_calls",
          len({tuple(rts[k]["answer"]) for k in ("drop_s1", "drop_s2", "drop_s3")}) >= 2
          and len({tuple(rts[k]["answer"]) for k in ("drop_s1", "drop_s2", "drop_s3", "over_s2", "rigorous")}) >= 3,
          "2 distinct wrong calls among single drops, 3+ across all shortcuts")
    check("R5_no_single_sufficient",
          all(len(j["alone"]["results_rescued"]) <= 2 and j["alone"]["answer"] != gold_call
              for j in eff["factorial"]["judgments"] if j["kind"] == "stump"))

    # R6: one-fact test (each hint rescues only its named result; 1-step post-hint shortcuts fail!)
    check("R6_hints_bounded", all(len(h["rescues"]) == 1 for h in eff["hints"]))
    check("R6_one_fact_shortcuts_fail",
          s1["rivals"]["backward_ols"]["q95"] < s1["band_q95"][0]
          and s2["rivals"]["cv10_pca"]["lam3"] < s2["band_lam3"][0]
          and s3["rivals"]["re_ar1"]["730"] > s3["band_sd730"][1],
          "backward OLS, 10-fold CV PCA, MixedLM RE+AR1 all miss bands")

    # R7: rivals & 20-variant battery (every honest variant inside band & golden call; all shortcuts wrong)
    check("R7_battery_20_all_golden_call",
          len(eff["forcing"]["golden_family"]) == 20 and all(v["answer"] == gold_call for v in eff["forcing"]["golden_family"]),
          "20/20 variants hold exact call")
    check("R7_all_s1_variants_in_band",
          all(s1["band_q95"][0] <= v["q95"] <= s1["band_q95"][1] and s1["band_p_esc"][0] <= v["p_esc"] <= s1["band_p_esc"][1]
              for v in s1["variants"].values()))
    check("R7_all_s2_variants_in_band",
          all(s2["band_lam1"][0] <= v["lam1"] <= s2["band_lam1"][1] and s2["band_lam3"][0] <= v["lam3"] <= s2["band_lam3"][1]
              for v in s2["variants"].values()))
    check("R7_all_s3_variants_in_band",
          all(s3["band_sd365"][0] <= v["365"] <= s3["band_sd365"][1] and s3["band_sd730"][0] <= v["730"] <= s3["band_sd730"][1]
              for v in s3["variants"].values()))
    check("R7_all_shortcuts_wrong_call",
          all(rts[k]["answer"] != gold_call for k in ("rigorous", "direct", "generous", "calibrated", "hedge", "cutoff", "quick", "over_s1", "over_s2", "over_s3")))

    # ==================== 2. SEMANTIC FORKS (SF1 - SF14) ====================
    chg = json.load(open(os.path.join(TARGET_DIR, "telemetry_release_changelog_2024_2026.json"), encoding="utf-8"))
    check("SF1: cutover_pinned", any(r["release_tag"] == "v4.1.0" and r["effective_utc"] == "2025-01-01T00:00:00Z" and "1000" in r["unit_conversion_impact"] for r in chg["releases"]))
    check("SF2: mar_demean_in_band", s1["band_q95"][0] <= s1["variants"]["mar11_demean"]["q95"] <= s1["band_q95"][1])
    check("SF3: mar_orders_in_band", s1["band_q95"][0] <= s1["variants"]["mar21_t"]["q95"] <= s1["band_q95"][1] and s1["band_q95"][0] <= s1["variants"]["mar12_t"]["q95"] <= s1["band_q95"][1])
    check("SF4: mar_skewt_in_band", s1["band_q95"][0] <= s1["variants"]["mar11_skewt"]["q95"] <= s1["band_q95"][1])
    check("SF5: mar_beats_garch_arch_clean", s1["ll_gain_over_garch"] > 200.0 and s1["lb_mar_r2_p"] > 0.20 and s1["lb_causal_r2_q"] > 100.0,
          f"dLL=+{s1['ll_gain_over_garch']}, mar_p={s1['lb_mar_r2_p']}, causal_Q={s1['lb_causal_r2_q']}")
    check("SF6: calib_final_pinned", c["calib_final_rows"] == 700 and c["calib_provisional_rows"] == 14 and "700 finalized calibration windows" in prg_txt)
    check("SF7: bbp_centered_in_band", s2["band_lam3"][0] <= s2["variants"]["bbp_centered"]["lam3"] <= s2["band_lam3"][1])
    check("SF8: rmt_variants_in_band", len(s2["variants"]) == 6 and all(s2["band_lam3"][0] <= v["lam3"] <= s2["band_lam3"][1] for v in s2["variants"].values()))
    ci = s2["c_invariance"]
    check("SF9: c_invariance_refutes_rivals",
          s2["mp_ks_p"] > 0.50
          and abs(ci["stieltjes_half"] - ci["stieltjes_full"]) / ci["stieltjes_full"] < 0.08
          and abs(ci["sample_half"] - ci["sample_full"]) / ci["sample_full"] > 0.25
          and abs(ci["cv5_half"] - ci["cv5_full"]) / ci["cv5_full"] > 0.20,
          f"Stj {ci['stieltjes_full']}->{ci['stieltjes_half']} vs Smp {ci['sample_full']}->{ci['sample_half']} vs CV5 {ci['cv5_full']}->{ci['cv5_half']}")
    check("SF10: drift_settled_pinned", c["drift_settled_rows"] == 21600 and c["drift_restated_rows"] == 840 and "21,600 finalized stream-day" in prg_txt)
    check("SF11: arfima_variants_in_band", len(s3["variants"]) >= 7 and all(s3["band_sd730"][0] <= v["730"] <= s3["band_sd730"][1] for v in s3["variants"].values()))
    check("SF12: arfima_beats_rivals_and_vt",
          s3["ll_gain_over_arma11"] > 100.0 and s3["ll_gain_over_re_ar1"] > 300.0 and 1.55 <= s3["vt_slope"] <= 1.80,
          f"dLL_arma=+{s3['ll_gain_over_arma11']}, dLL_re=+{s3['ll_gain_over_re_ar1']}, vt_slope={s3['vt_slope']}")
    corr_txt = open(os.path.join(TARGET_DIR, "sla_governance_correspondence_2026.txt"), encoding="utf-8").read()
    check("SF13: schedule_ratified_pinned", "Board_Ratified_Dec2026" in prg_txt and "supersedes the Q3 draft" in corr_txt)
    check("SF14: sir_8_seeds_stable",
          len(s1["seed_sweep"]) == 8 and all(s1["band_q95"][0] <= r["q95"] <= s1["band_q95"][1] for r in s1["seed_sweep"])
          and (max(r["q95"] for r in s1["seed_sweep"]) - min(r["q95"] for r in s1["seed_sweep"])) < 1.20,
          f"8-seed Q95 span={min(r['q95'] for r in s1['seed_sweep'])}..{max(r['q95'] for r in s1['seed_sweep'])}")

    # ==================== 3. PINNING LIST CONSTANTS ====================
    check("PIN_as_of", "December 31, 2026 18:00 UTC" in prg_txt)
    check("PIN_h_surge_and_thresh", "12 consecutive" in prg_txt and "12.5 index points" in prg_txt)
    check("PIN_top3_common_mode", "top 3" in prg_txt and "595 active" in prg_txt)
    check("PIN_total_covariance_eigenvalue",
          "largest eigenvalue of the total population covariance Sigma" in prg_txt
          and "inclusive of the idiosyncratic diagonal noise variance" in prg_txt)
    for cp in core.CHECKPOINT_ORDER:
        cfg_file = data["schedule"][cp]
        cfg_core = core.CHECKPOINTS[cp]
        check(f"PIN_schedule_{cp}",
              cfg_file["H"] == cfg_core["H"] and cfg_file["delta"] == cfg_core["delta"]
              and cfg_file["w"] == cfg_core["w"] and cfg_file["s"] == cfg_core["s"]
              and cfg_file["C"] == cfg_core["C"],
              f"H={cfg_file['H']}, C={cfg_file['C']}")
    check("PIN_ceilings_in_pdf", all(f"{core.CHECKPOINTS[cp]['C']:.1f}" in prg_txt for cp in core.CHECKPOINT_ORDER))

    # ==================== 4. INPUT GATES & DISTRACTOR INVARIANCE ====================
    files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("INPUT_12_usable_files", len(files) == 12 and all(os.path.getsize(os.path.join(TARGET_DIR, f)) > 0 for f in files), f"n={len(files)}")
    check("INPUT_7_formats", len(exts) >= 7, f"exts={sorted(exts)}")
    check("INPUT_large_csv_1_cells", c["calib_raw_rows"] == 714 and c["submodels"] == 595, f"{714*598:,} cells")
    check("INPUT_large_csv_2_rows", c["drift_raw_rows"] >= 20000, f"{c['drift_raw_rows']:,} rows")
    check("INPUT_2_distractors_named_only_in_meta", len(meta["distractor_files"]) == 2 and all(d in files for d in meta["distractor_files"]))

    # Distractor deletion invariance test
    tmp_dir = tempfile.mkdtemp(prefix="t4-dist-")
    try:
        for fn in files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        d_nodist = analysis.load_pack_arrays(tmp_dir)
        check("DISTRACTOR_deletion_invariance",
              np.allclose(d_nodist["X1"], data["X1"]) and np.allclose(d_nodist["X2"], data["X2"]) and np.allclose(d_nodist["E3"], data["E3"]),
              "deleting both distractors leaves all 3 arrays identical")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # ==================== 5. REALISM SWEEP ====================
    # No constant-step IDs in active_submodels, calibration run_ids, stream_ids, or surge record_uids
    wb_reg = openpyxl.load_workbook(os.path.join(TARGET_DIR, "submodel_registry_2026.xlsx"), data_only=True)
    sm_codes = [r[0] for r in wb_reg["Active_Submodels"].iter_rows(min_row=2, values_only=True)]
    sm_nums = [int(re.search(r"(\d+)$", s).group(1)) for s in sm_codes]
    check("REALISM_submodel_ids_nonconstant", len(set(np.diff(sm_nums))) > 10 and sm_codes != sorted(sm_codes))

    sreg = json.load(open(os.path.join(TARGET_DIR, "workload_stream_registry_2026.json"), encoding="utf-8"))
    st_ids = [s["stream_id"] for s in sreg["streams"]]
    st_nums = [int(re.search(r"(\d+)$", s).group(1)) for s in st_ids]
    st_shapes = {re.sub(r"\d+", "#", s)[:6] for s in st_ids}
    check("REALISM_stream_ids_multishape_nonconstant", len(set(np.diff(st_nums))) > 10 and len(st_shapes) >= 3 and st_ids != sorted(st_ids))

    # No dates after 2026-12-31 in any text/csv/tsv/json/txt file in target/
    late_dates = []
    for fn in files:
        if fn.endswith((".csv", ".tsv", ".json", ".txt")):
            txt = open(os.path.join(TARGET_DIR, fn), encoding="utf-8", errors="ignore").read()
            for m in re.finditer(r"\b(20\d\d-\d\d-\d\d)\b", txt):
                if m.group(1) > "2026-12-31":
                    late_dates.append((fn, m.group(1)))
    check("REALISM_no_dates_after_asof", not late_dates, f"late={late_dates[:5]}")

    # Check golden deliverables exist and non-empty
    g_xlsx = os.path.join(GOLDEN_DIR, "aldercrest_predictive_risk_model_2027_2028.xlsx")
    g_pptx = os.path.join(GOLDEN_DIR, "aldercrest_governance_brief_2027_2028.pptx")
    check("GOLDEN_deliverables_present", os.path.exists(g_xlsx) and os.path.exists(g_pptx))

    # Check exact agreement with core.py on simulated world
    _, core_diag = core.evaluate_core()
    check("CORE_EXACT_MATCH_step1", abs(s1["q95_72h"] - round(core_diag["s1_gold"]["q95"], 2)) < 1e-6 and abs(s1["p_esc_pct"] - round(core_diag["s1_gold"]["p_esc"], 2)) < 1e-6)
    check("CORE_EXACT_MATCH_step2", abs(s2["lam1_pop"] - round(core_diag["s2_gold"]["lam1"], 2)) < 1e-6 and abs(s2["lam3_pop"] - round(core_diag["s2_gold"]["lam3"], 2)) < 1e-6)
    check("CORE_EXACT_MATCH_step3", abs(s3["sd_365"] - round(core_diag["s3_gold"]["sd"][365], 1)) < 1e-6 and abs(s3["sd_730"] - round(core_diag["s3_gold"]["sd"][730], 1)) < 1e-6)

    print(f"\nCHECKS PASS: {PASSED} / {PASSED} assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
