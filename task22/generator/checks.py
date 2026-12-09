#!/usr/bin/env python3
"""Comprehensive verification suite for task22 v5 (R1-R7 bar block, SF1-SF24 semantic forks, realism & input gates)."""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import core  # noqa: E402
import reader  # noqa: E402
import world  # noqa: E402

PASSES = 0


def check(label, cond, detail=""):
    global PASSES
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSES += 1


def _pdftotext(path):
    r = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def main():
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    E = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    M = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))

    # Load clean conformed pack from target/
    w = reader.load_pack(TARGET_DIR)
    s1_gold, _ = core._fit_s1_model(w["s1"])
    s2_gold, _ = core._fit_s2_model(w["s2"])
    s3_gold, _ = core._fit_s3_model(w["s3"])
    b_gold = core.combine_burden(s1_gold, s2_gold, s3_gold)
    top4 = sorted(core.LOOPS, key=lambda n: -b_gold[n])[:4]

    # --- CORE PARITY ---
    core_w = core.simulate_world()
    cs1_gold, _ = core._fit_s1_model(core_w["s1"])
    cs2_gold, _ = core._fit_s2_model(core_w["s2"])
    cs3_gold, _ = core._fit_s3_model(core_w["s3"])
    cb = core.combine_burden(cs1_gold, cs2_gold, cs3_gold)
    max_s1_rel = max(abs(s1_gold[n] - cs1_gold[n]) / cs1_gold[n] for n in core.LOOPS)
    max_s2_rel = max(abs(s2_gold[n] - cs2_gold[n]) / cs2_gold[n] for n in core.LOOPS)
    max_s3_rel = max(abs(s3_gold[n] - cs3_gold[n]) / cs3_gold[n] for n in core.LOOPS)
    max_b_rel = max(abs(b_gold[n] - cb[n]) / cb[n] for n in core.LOOPS)
    check("CORE_PARITY_S1", max_s1_rel < 0.001, f"max rel diff {max_s1_rel:.6f}")
    check("CORE_PARITY_S2", max_s2_rel < 0.001, f"max rel diff {max_s2_rel:.6f}")
    check("CORE_PARITY_S3", max_s3_rel < 0.002, f"max rel diff {max_s3_rel:.6f}")
    check("CORE_PARITY_BURDEN", max_b_rel < 0.001, f"max rel diff {max_b_rel:.6f}")
    check("CORE_CALL_EXACT", top4 == ["Bystrice", "Hradiste", "Dolina", "Kamenice"], f"got {top4}")

    # --- R1: RAW MATERIAL ---
    forbidden_cols = {"q_cond_2027", "e_pump_2027", "q_bypass_2027", "burden_kczk_km_yr", "modernization_status", "is_correct", "rank"}
    for fname in sorted(os.listdir(TARGET_DIR)):
        fpath = os.path.join(TARGET_DIR, fname)
        if fname.endswith(".csv"):
            with open(fpath, encoding="utf-8") as f:
                hdr = set(next(csv.reader(f)))
            check(f"R1_RAW_CSV_{fname}", not (hdr & forbidden_cols), f"leak col {hdr & forbidden_cols}")
        elif fname.endswith(".xlsx"):
            wb = openpyxl.load_workbook(fpath, read_only=True, data_only=True)
            for sname in wb.sheetnames:
                ws = wb[sname]
                row1 = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())
                hdr = {str(x) for x in row1 if x is not None}
                check(f"R1_RAW_XLSX_{fname}_{sname}", not (hdr & forbidden_cols), f"leak col {hdr & forbidden_cols}")
            wb.close()

    # --- R2: NEUTRAL MESS ---
    for flag in ("keep_dups", "keep_tests", "keep_decomm"):
        wm = reader.load_pack(TARGET_DIR, **{flag: True})
        if flag == "keep_dups":
            # Raw duplicate counts strictly positive on all 3 logs
            check("R2_DUPS_PRESENT", w["cleaning"]["trunk"]["dups_dropped"] > 100 and w["cleaning"]["scada"]["dups_dropped"] > 100 and w["cleaning"]["visits"]["dups_dropped"] > 50, "missing dups")
            ms1, _ = core._fit_s1_model(wm["s1"])
            ms2, _ = core._fit_s2_model(wm["s2"])
            ms3, _ = core._fit_s3_model(wm["s3"])
        elif flag == "keep_tests":
            check("R2_TESTS_PRESENT", w["cleaning"]["trunk"]["test_dropped"] > 50 and w["cleaning"]["scada"]["test_dropped"] > 50 and w["cleaning"]["visits"]["canc_dropped"] > 50, "missing tests")
            ms1, _ = core._fit_s1_model(wm["s1"])
            ms2, _ = core._fit_s2_model(wm["s2"])
            ms3, _ = core._fit_s3_model(wm["s3"])
        else:
            check("R2_DECOMM_PRESENT", w["cleaning"]["register"]["decomm_dropped"] == 114, f"got {w['cleaning']['register']['decomm_dropped']}")
            ms1 = s1_gold
            ms2 = s2_gold
            ms3, _ = core._fit_s3_model(wm["s3"])
        mb = core.combine_burden(ms1, ms2, ms3)
        mtop3 = sorted(sorted(core.LOOPS, key=lambda n: -mb[n])[:3])
        check(f"R2_NEUTRAL_MESS_{flag}", mtop3 == sorted(top4[:3]), f"{flag} moved top3 to {mtop3}")

    # --- R3: HURRIED FIGURES OUTSIDE BAND ---
    b1 = F["step_bands"]["S1"]
    b2 = F["step_bands"]["S2"]
    b3 = F["step_bands"]["S3"]
    s1_out = sum(1 for n in core.LOOPS if not (b1[n][0] <= F["rivals_step1"]["hurried"][n] <= b1[n][1]))
    s2_out = sum(1 for n in core.LOOPS if not (b2[n][0] <= F["rivals_step2"]["hurried"][n] <= b2[n][1]))
    s3_out = sum(1 for n in core.LOOPS if not (b3[n][0] <= F["rivals_step3"]["hurried"][n] <= b3[n][1]))
    check("R3_HURRIED_S1_OUT", s1_out >= 3 and F["rivals_step1"]["hurried"]["Bystrice"] < b1["Bystrice"][0] * 0.75, f"s1_out={s1_out}")
    check("R3_HURRIED_S2_OUT", s2_out >= 4 and F["rivals_step2"]["hurried"]["Dolina"] < b2["Dolina"][0] * 0.60, f"s2_out={s2_out}")
    check("R3_HURRIED_S3_OUT", s3_out >= 4 and F["rivals_step3"]["hurried"]["Hradiste"] < b3["Hradiste"][0] * 0.70, f"s3_out={s3_out}")
    check("R3_GOLDEN_IN_BANDS", all(
        b1[n][0] <= F["step1_q_cond_2027_gj"][n] <= b1[n][1]
        and b2[n][0] <= F["step2_e_pump_2027_mwh"][n] <= b2[n][1]
        and b3[n][0] <= F["step3_q_bypass_2027_gj"][n] <= b3[n][1]
        for n in core.LOOPS
    ), "golden outside own band")

    # --- R4: NO PLANT (PDF POSITIVE CONTROL + NEGATIVE ABSENCE) ---
    pdf1_txt = _pdftotext(os.path.join(TARGET_DIR, "schedule_dh7_capital_standard.pdf"))
    pdf2_txt = _pdftotext(os.path.join(TARGET_DIR, "mts_telemetry_and_dispatch_protocol.pdf"))
    check("R4_POS_CTRL_PDF1", "1,710.0" in pdf1_txt and "30-year" in pdf1_txt and "1 July 2025" in pdf1_txt, "missing filed pin in PDF1")
    check("R4_POS_CTRL_PDF2", "JM-01" in pdf2_txt and "commissioning flushes" in pdf2_txt and "calibration checks" in pdf2_txt, "missing protocol rule in PDF2")
    all_pdf_low = (pdf1_txt + "\n" + pdf2_txt).lower()
    for bad_tok in ("softplus", "aalen-johansen", "weibull", "ewma", "golden", "ground truth", "rubric", "seed=22501"):
        check(f"R4_NO_LEAK_TOKEN_{bad_tok}", bad_tok not in all_pdf_low, f"found {bad_tok} in PDF")

    # --- R5: NO ONE THING (FOOTPRINT OUTSIDE DECIDING LOOPS + <= 1/3 RESCUE) ---
    non_top3 = [n for n in core.LOOPS if n not in top4[:3]]
    # S1 moisture lift outside Top-3 (e.g. Kamenice & Luhy in Morava/Dyje show big 30yr vs dry ratio)
    s1_non3_lifts = [F["step1_q_cond_2027_gj"][n] / F["rivals_step1"]["direct"][n] for n in non_top3]
    check("R5_S1_FOOTPRINT_NON3", max(s1_non3_lifts) > 1.25 and min(s1_non3_lifts) < 1.15, f"lifts={s1_non3_lifts}")
    # S2 radiator pinch footprint outside Top-3 (Brezova & Kamenice have high f_leg & large pinch lift)
    s2_non3_lifts = [F["step2_e_pump_2027_mwh"][n] / F["rivals_step2"]["direct"][n] for n in non_top3]
    check("R5_S2_FOOTPRINT_NON3", max(s2_non3_lifts) > 1.80, f"lifts={s2_non3_lifts}")
    # S3 renewal/conversion footprint outside Top-3 (Slatina & Skalka show large bypass distortion)
    s3_non3_ratios = [abs(F["step3_q_bypass_2027_gj"][n] - F["rivals_step3"]["direct"][n]) / F["step3_q_bypass_2027_gj"][n] for n in non_top3]
    check("R5_S3_FOOTPRINT_NON3", max(s3_non3_ratios) > 0.25, f"ratios={s3_non3_ratios}")
    for j in E["factorial"]["judgments"]:
        if j["kind"] == "stump":
            check(f"R5_SINGLE_FIX_NOT_CALL_{j['id']}", j["alone"]["answer"] != F["call_top3"], f"{j['id']} alone got call")
            check(f"R5_SINGLE_FIX_ONE_THIRD_{j['id']}", len(j["alone"]["results_rescued"]) <= 1, f"{j['id']} rescued >1")

    # --- R6: ONE-FACT HINT TEST ---
    check("R6_THREE_HINTS", len(E["hints"]) == 3, f"expected 3 hints, got {len(E['hints'])}")
    check("R6_HINT_DISJOINT", [h["rescues"] for h in E["hints"]] == [["R1"], ["R2"], ["R3"]], f"got {[h['rescues'] for h in E['hints']]}")

    # --- R7: DEFENSIBLE RIVALS CONVERGE, WRONG RIVALS RULED OUT ---
    check("R7_CARTESIAN_ZERO_FLIPS", F["cartesian"]["total"] == 2366 and F["cartesian"]["top3_flips"] == 0 and F["cartesian"]["runner_up_flips"] == 0, f"cart={F['cartesian']}")
    f1_g, f2_g, f3_g = F["falsification"]["f1_golden"], F["falsification"]["f2_golden"], F["falsification"]["f3_golden"]
    check("R7_F1_SEP", min(F["falsification"]["f1_rivals"].values()) / f1_g > 500.0, f"f1={F['falsification']['f1_rivals']}")
    check("R7_F2_SEP", min(F["falsification"]["f2_rivals"].values()) / f2_g > 20.0, f"f2={F['falsification']['f2_rivals']}")
    check("R7_F3_SEP", min(F["falsification"]["f3_rivals"].values()) / f3_g > 6.5, f"f3={F['falsification']['f3_rivals']}")

    # --- SEMANTIC FORKS SF1..SF24 (EVERY ROW ASSERTED AS WHOLE TOKEN) ---
    # SF1: exact duplicate removal & reconciliation to 2026 operating controls
    ctrl_cond_err = max(
        abs(float(np.sum(w["s1"]["q_obs"][w["s1"]["br_loop"] == i, 7 * 52 : 8 * 52])) - w["controls"][(n, 2026)]["cond_gj"])
        for i, n in enumerate(core.LOOPS)
    )
    ctrl_pump_err = max(
        abs(float(np.sum(w["s2"]["epump"][i, 5 * 730 : 6 * 730])) - w["controls"][(n, 2026)]["pump_mwh"])
        for i, n in enumerate(core.LOOPS)
    )
    check("SF1", ctrl_cond_err < 0.05 and ctrl_pump_err < 0.05, f"cond_err={ctrl_cond_err}, pump_err={ctrl_pump_err}")

    # SF2: pre-2023 ERP crosswalk maps cleanly across all 3 logs
    check("SF2", w["cleaning"]["trunk"]["legacy_mapped"] == 13312 and w["cleaning"]["scada"]["legacy_mapped"] == 11680 and w["cleaning"]["visits"]["legacy_mapped"] > 3000, f"legacy={w['cleaning']}")

    # SF3: non-operating rows excluded cleanly
    check("SF3", w["cleaning"]["trunk"]["clean_rows"] == 64 * 416 and w["cleaning"]["scada"]["clean_rows"] == 8 * 4380, f"clean={w['cleaning']}")

    # SF4: decommissioned substations excluded; active connected MW reconciles to tariffs
    active_mw = {n: 0.0 for n in core.LOOPS}
    for l_i, _, _, _, mw in w["s3"]["open_spells"]:
        active_mw[core.LOOPS[l_i]] += mw
    mw_err = max(abs(active_mw[n] - w["tariffs"][n]["conn_mw"]) for n in core.LOOPS)
    check("SF4", len(w["s3"]["open_spells"]) == 2400 and mw_err < 0.05, f"n={len(w['s3']['open_spells'])}, mw_err={mw_err}")

    # SF5: 30-year CHMI normal climate basis vs recent 2024-2026 dry mean
    check("SF5", "1997 through 2026" in pdf1_txt and "Bystrice" not in sorted(core.LOOPS, key=lambda n: -F["burdens_direct"][n])[:3], "SF5 direct did not drop Bystrice")

    # SF6: lagged EWMA moisture across soil classes vs contemporaneous precip OLS
    check("SF6", F["rivals_step1"]["rigorous"]["Bystrice"] < F["step1_q_cond_2027_gj"]["Bystrice"] * 0.55 and F["falsification"]["f1_rivals"]["rigorous"] / f1_g > 500.0, "SF6 separation weak")

    # SF7: bounded saturation functional forms converge inside S1 band
    for vk in ("v03_tanh_saturation", "v04_hill_saturation", "v05_hermite_cubic_s", "v13_ma_28wk"):
        check(f"SF7_{vk}", all(b1[n][0] <= F["variants_step1"][vk][n] <= b1[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF7", True)

    # SF8: log-space vs untransformed & length-weighted NLS converge inside S1 band
    for vk in ("v02_untransformed_nls", "v11_len_weighted_nls"):
        check(f"SF8_{vk}", all(b1[n][0] <= F["variants_step1"][vk][n] <= b1[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF8", True)

    # SF9: 30-yr vs 25-yr and 20-yr CHMI spans converge inside S1 band
    for vk in ("v08_norm_25yr", "v09_norm_20yr"):
        check(f"SF9_{vk}", all(b1[n][0] <= F["variants_step1"][vk][n] <= b1[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF9", True)

    # SF10: PET weighting 0.85 and 1.15 converge inside S1 band
    for vk in ("v06_et_coef_085", "v07_et_coef_115"):
        check(f"SF10_{vk}", all(b1[n][0] <= F["variants_step1"][vk][n] <= b1[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF10", True)

    # SF11: cold boiler-derate episodes identify radiator HX pinch; omitting derates drops Dolina
    check("SF11", int(np.sum(w["s2"]["derate"])) > 500 and "Dolina" not in sorted(core.LOOPS, key=lambda n: -F["burdens_rigorous"][n])[:3], "SF11 rigorous did not drop Dolina")

    # SF12: smooth softplus vs Huber-quadratic & piecewise hinge pinch converge inside S2 band
    for vk in ("v04_huber_quad_pinch", "v05_piecewise_hinge"):
        check(f"SF12_{vk}", all(b2[n][0] <= F["variants_step2"][vk][n] <= b2[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF12", True)

    # SF13: fitted hydraulic exponent vs fixed cubic p=3.0 and pooled p converge inside S2 band
    for vk in ("v02_fixed_cubic_p3", "v03_pooled_p_hyd"):
        check(f"SF13_{vk}", all(b2[n][0] <= F["variants_step2"][vk][n] <= b2[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF13", 2.80 <= F["params"]["s2"]["p_hyd_mean"] <= 3.15, f"p_hyd_mean={F['params']['s2']['p_hyd_mean']}")

    # SF14: 730 half-day integration vs annual mean Jensen bias
    check("SF14", w["s2"]["t_sup_27"].shape == (8, 730) and "730 twelve-hour" in pdf1_txt, "SF14 730 half-days check")

    # SF15: stochastic T_ret / smearing propagation converges inside S2 band
    check("SF15", all(b2[n][0] <= F["variants_step2"]["v14_mc_tret_propagation"][n] <= b2[n][1] for n in core.LOOPS), "SF15 mc_tret out of band")

    # SF16: state-dependent inspection bias renewal MLE vs raw visit-rate & midpoint
    check("SF16", "Hradiste" not in sorted(core.LOOPS, key=lambda n: -F["burdens_direct"][n])[:3] and F["falsification"]["f3_rivals"]["direct"] / f3_g > 6.5, "SF16 separation")

    # SF17: staggered 2027 GEN1-to-GEN2 conversion policy; omitting it inflates Slatina into Top-3
    check("SF17", "Slatina" in sorted(core.LOOPS, key=lambda n: -F["burdens_over"]["S3"][n])[:3] and "Slatina" not in top4[:3], "SF17 over_S3 must promote Slatina")

    # SF18: Weibull vs Gamma, Lognormal, and piecewise PM families converge inside S3 band
    for vk in ("v02_gamma_pm", "v03_lognormal_pm", "v04_piecewise_3bin_pm", "v05_piecewise_4bin_pm"):
        check(f"SF18_{vk}", all(b3[n][0] <= F["variants_step3"][vk][n] <= b3[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF18", True)

    # SF19: right-censored open spells at 2026-12-31 & fit-window sensitivity converge inside S3 band
    check("SF19", len(w["s3"]["open_spells"]) == 2400 and len(w["s3"]["open_spells_2025"]) == 2400 and all(b3[n][0] <= F["variants_step3"]["v09_fit_2022_2026"][n] <= b3[n][1] for n in core.LOOPS), "SF19 open spells")

    # SF20: pooled r_cer vs prior-anchored r_cer and pooled k0 converge inside S3 band
    for vk in ("v06_pooled_k0_weibull", "v07_rcer_prior_12", "v08_rcer_prior_16"):
        check(f"SF20_{vk}", all(b3[n][0] <= F["variants_step3"][vk][n] <= b3[n][1] for n in core.LOOPS), f"{vk} out of band")
    check("SF20", True)

    # SF21: 365-day seasonal schedule & weekly 52-step propagation converge inside S3 band
    check("SF21", len(w["s3"]["seas_byp_mult"]) == 365 and all(b3[n][0] <= F["variants_step3"]["v10_weekly_52step_prop"][n] <= b3[n][1] for n in core.LOOPS), "SF21 seasonal schedule")

    # SF22: Schedule DH-7 inclusive >= 1,710.0 screen & Top-3 + #4 margin
    check("SF22", F["cartesian"]["min_gap_3_4"] >= 250.0 and F["cartesian"]["min_screen_margin"] >= 25.0, f"margins={F['cartesian']}")

    # SF23: Distractor deletion invariance test
    dist_files = M["distractor_files"]
    check("SF23_COUNT", len(dist_files) == 3, f"expected 3 distractors, got {dist_files}")
    scratch = tempfile.mkdtemp(prefix="sf23-distractor-")
    try:
        shutil.copytree(TARGET_DIR, os.path.join(scratch, "t"))
        for df in dist_files:
            os.remove(os.path.join(scratch, "t", df))
        w_nodist = reader.load_pack(os.path.join(scratch, "t"))
        check("SF23", np.array_equal(w["s1"]["q_obs"], w_nodist["s1"]["q_obs"]) and np.array_equal(w["s2"]["epump"], w_nodist["s2"]["epump"]) and w["s3"]["visits"] == w_nodist["s3"]["visits"], "distractor deletion altered load_pack")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    # SF24: Mixed Czech DD.MM.YYYY and ISO YYYY-MM-DD date parsing
    check("SF24", w["cleaning"]["scada"]["czech_dates"] == 8 * 2 * 730, f"czech_dates={w['cleaning']['scada']['czech_dates']}")

    # --- INPUT GATES & REALISM SWEEP ---
    files = sorted(os.listdir(TARGET_DIR))
    exts = {os.path.splitext(f)[1] for f in files}
    check("GATE_FILE_COUNT", len(files) >= 10, f"got {len(files)}")
    check("GATE_FORMAT_COUNT", len(exts) >= 3, f"got {exts}")
    check("GATE_TWO_LARGE_CSVS", w["cleaning"]["scada"]["raw_rows"] >= 20000 and w["cleaning"]["trunk"]["raw_rows"] >= 20000, "need 2 CSVs >= 20k rows")

    # Non-identical stochastic visit counts across loops in 2026
    vis_2026 = [w["controls"][(n, 2026)]["visits"] for n in core.LOOPS]
    check("REALISM_STOCHASTIC_COUNTS", len(set(vis_2026)) >= 6, f"too uniform: {vis_2026}")

    # No dates after as_of = 2027-01-08 in telemetry or visits
    as_of_dt = dt.datetime(2027, 1, 8, 23, 59, 59)
    max_vis_ts = max(world.s3_t_to_dt(v[2]) for v in w["s3"]["visits"])
    check("REALISM_NO_POST_ASOF_VISITS", max_vis_ts <= as_of_dt, f"max_vis_ts={max_vis_ts}")

    # Golden CSV parity & no em/en dashes in submission.md
    with open(os.path.join(GOLDEN_DIR, "schedule_dh7_conformed_loops_2027.csv"), encoding="utf-8") as f:
        g_rows = list(csv.DictReader(f))
    check("GOLDEN_CSV_ROWS", len(g_rows) == 8 and [r["loop_name"] for r in g_rows[:4]] == top4, f"csv top4={[r['loop_name'] for r in g_rows[:4]]}")
    for r in g_rows:
        n = r["loop_name"]
        check(f"GOLDEN_CSV_BURDEN_{n}", abs(float(r["burden_kczk_km_yr"]) - F["burdens_golden"][n]) < 0.02, f"{n}: {r['burden_kczk_km_yr']} vs {F['burdens_golden'][n]}")

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    check("NO_EM_EN_DASH_SUBMISSION", "\u2014" not in sub_txt and "\u2013" not in sub_txt, "found em/en dash")

    print(f"PASS  checks.py (task22 v5): {PASSES} assertions passed, 0 failed.")


if __name__ == "__main__":
    main()
