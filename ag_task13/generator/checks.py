#!/usr/bin/env python3
"""Comprehensive Stage 3 verification suite for ag_task13 v4.

Asserts:
  - Semantic forks SF1 through SF10 (every alternative ruled out or convergent on T100)
  - Review 2 stability invariants (row vs module-mean S1 gap < 0.25 MW, observed high-load
    3-bank hours >= 1,500 at T100 and >= 400 at T125, row-S1 + direct log-link MWh S3 holds
    T100 by >= CAD 10M with C_flip gap >= 4.0 MW)
  - Bar block R1 through R7 (pack structure, ETL neutrality and CLI flags, 1-line guard
    4 silent failures, distractor deletion invariance, 624-combo internal Cartesian sweep,
    step independence and lattice separation, golden pipeline and XML/formula integrity)
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile as zf_mod

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

PASSED = 0


def check(name: str, cond: bool, detail: str = ""):
    global PASSED
    if not cond:
        raise AssertionError(f"CHECK FAILED [{name}]: {detail}")
    PASSED += 1


def run_all_checks():
    global PASSED
    PASSED = 0

    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    with open(os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_bid.json"), "r", encoding="utf-8") as fh:
        g_bid = json.load(fh)

    # --- R1: Input Pack Structure and Metadata ---
    target_files = sorted(os.listdir(TARGET_DIR))
    check("R1_file_count", len(target_files) == 12, f"expected 12 target files, got {len(target_files)}")
    exts = {os.path.splitext(f)[1] for f in target_files}
    check("R1_categories", {".csv", ".xlsx", ".pdf", ".py"}.issubset(exts), f"exts={exts}")
    check("R1_metadata_outside_target", os.path.isfile(os.path.join(TASK_DIR, "metadata.json")))
    check("R1_metadata_not_in_target", "metadata.json" not in target_files)
    for large_csv, min_rows in (
        ("aeso_ffr_clearing_hourly_2025_2027.csv", 26280),
        ("bank_dispatch_telemetry_2025_2027.csv", 78840),
    ):
        n_rows = sum(1 for _ in open(os.path.join(TARGET_DIR, large_csv), encoding="utf-8")) - 1
        check(f"R1_large_{large_csv}", n_rows >= min_rows, f"rows={n_rows} < {min_rows}")

    # --- R2: Shipped ETL Neutrality and Full CLI Surface ---
    etl_path = os.path.join(TARGET_DIR, "bow_valley_scada_historian_etl.py")
    etl_lines = sum(1 for _ in open(etl_path, encoding="utf-8"))
    check("R2_etl_line_count", etl_lines >= 1000, f"lines={etl_lines}")
    with tempfile.TemporaryDirectory() as td1, tempfile.TemporaryDirectory() as td2:
        r_aud = subprocess.run([sys.executable, etl_path, "--input-dir", TARGET_DIR, "--audit-schema"], capture_output=True, text=True)
        check("R2_cli_audit_schema", r_aud.returncode == 0, r_aud.stderr)

        r_run1 = subprocess.run(
            [sys.executable, etl_path, "--input-dir", TARGET_DIR, "--output-dir", td1,
             "--verify-staging", "--checksum-manifest", "--profile-quality",
             "--write-quarantine", "--partition-by-year", "--print-report"],
            capture_output=True, text=True,
        )
        check("R2_cli_full_run", r_run1.returncode == 0, f"{r_run1.stdout}\n{r_run1.stderr}")
        check("R2_quarantine_csv", os.path.isfile(os.path.join(td1, "quarantine_audit_log.csv")))
        check("R2_yearly_partitions", os.path.isdir(os.path.join(td1, "by_year", "2027")))

        h1_path = os.path.join(td1, "staging_pipeline_health.json")
        r_run2 = subprocess.run(
            [sys.executable, etl_path, "--input-dir", TARGET_DIR, "--output-dir", td2,
             "--verify-staging", "--checksum-manifest", "--compare-baseline", h1_path],
            capture_output=True, text=True,
        )
        check("R2_cli_compare_baseline", r_run2.returncode == 0, r_run2.stderr)
        h2 = json.load(open(os.path.join(td2, "staging_pipeline_health.json"), encoding="utf-8"))
        check("R2_idempotent_sha256", h2["baseline_comparison"]["exact_idempotent_match"] is True)
        check("R2_all_verifications_passed", h2["all_verifications_passed"] is True)

        world = analysis.load_world_from_bundle(TARGET_DIR, td1)

    # --- R3: 1-Line ETL Guard (4 Distinct Silent Failures, Exit 0) ---
    etl_src = open(etl_path, encoding="utf-8").read()
    guard_line = "        frames = self.realigner.realign_stream_frames(stream_name, frames)\n"
    check("R3_guard_line_unique", etl_src.count(guard_line) == 1)
    with tempfile.TemporaryDirectory() as td_b:
        broken_etl = os.path.join(td_b, "broken_etl.py")
        open(broken_etl, "w", encoding="utf-8").write(etl_src.replace(guard_line, ""))
        out_b = os.path.join(td_b, "staged")
        rb = subprocess.run([sys.executable, broken_etl, "--input-dir", TARGET_DIR, "--output-dir", out_b], capture_output=True, text=True)
        check("R3_broken_exits_zero_silently", rb.returncode == 0 and rb.stderr == "", f"rc={rb.returncode} err={rb.stderr}")

        aeso_b = list(csv.DictReader(open(os.path.join(out_b, "staged_aeso_clearing.csv"), encoding="utf-8")))
        hrs_b = [int(x["hour_index"]) for x in aeso_b]
        dup_hrs = len(hrs_b) - len(set(hrs_b))
        miss_hrs = len(set(range(26280)) - set(hrs_b))
        comm_b = list(csv.DictReader(open(os.path.join(out_b, "staged_commissioning_tests.csv"), encoding="utf-8")))
        unscaled_kw = sum(1 for x in comm_b if float(x["verified_mw"]) > 100.0)
        bd_b = {
            (int(x["hour_index"]), x["bank_id"]): float(x["grid_thd_pct"])
            for x in csv.DictReader(open(os.path.join(out_b, "staged_bank_dispatch.csv"), encoding="utf-8"))
        }
        trips_b = list(csv.DictReader(open(os.path.join(out_b, "staged_dcs_trips.csv"), encoding="utf-8")))
        bad_joins = sum(
            1 for x in trips_b
            if (int(x["hour_index"]), x["bank_id"]) not in bd_b
            or abs(float(x["grid_thd_pct"]) - bd_b[(int(x["hour_index"]), x["bank_id"])]) >= 0.02
        )

        check("R3_silent_fail_1_excess_duplicates", dup_hrs >= 500, f"dup_hrs={dup_hrs}")
        check("R3_silent_fail_2_dropped_post_wrap", miss_hrs >= 5000, f"miss_hrs={miss_hrs}")
        check("R3_silent_fail_3_bad_dcs_dispatch_joins", bad_joins >= 400, f"bad_joins={bad_joins}/{len(trips_b)}")
        check("R3_silent_fail_4_unscaled_kw_packets", unscaled_kw >= 500, f"kw={unscaled_kw}")

    # --- R4: Distractor Deletion Invariance ---
    distractors = {
        "ro_feedwater_conductivity_2027.csv",
        "lh2_cryo_trailer_boiloff_2027.csv",
        "strathmore_utility_water_tariff_2028.xlsx",
    }
    gp_path = os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_pipeline.py")
    with tempfile.TemporaryDirectory() as td_nod:
        t_copy = os.path.join(td_nod, "target")
        os.makedirs(t_copy)
        for fn in target_files:
            if fn not in distractors:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(t_copy, fn))
        out_j1 = os.path.join(td_nod, "full.json")
        out_j2 = os.path.join(td_nod, "nodist.json")
        r1 = subprocess.run([sys.executable, gp_path, "--target-dir", TARGET_DIR, "--output-json", out_j1], capture_output=True, text=True)
        r2 = subprocess.run([sys.executable, gp_path, "--target-dir", t_copy, "--output-json", out_j2], capture_output=True, text=True)
        check("R4_golden_pipeline_full", r1.returncode == 0, r1.stderr)
        check("R4_golden_pipeline_no_distractors", r2.returncode == 0, r2.stderr)
        check("R4_distractor_invariance_byte_exact", open(out_j1).read() == open(out_j2).read())

        j1 = json.load(open(out_j1, encoding="utf-8"))
        check("R4_bid_json_tier_match", j1["recommended_tier"] == g_bid["recommended_tier"] == "T100")
        check("R4_bid_json_net_val_match", j1["expected_net_annual_value_cad_m"] == g_bid["expected_net_annual_value_cad_m"])
        check("R4_bid_json_ceff_match", j1["fast_ramp_headroom_mw"]["Facility_Ceff_mw"] == g_bid["fast_ramp_headroom_mw"]["Facility_Ceff_mw"])
        check("R4_bid_json_rnet_match", j1["clearing_margin_2028"]["R_net_cad_k_mw_yr"] == g_bid["clearing_margin_2028"]["R_net_cad_k_mw_yr"])
        check("R4_bid_json_e125_match", j1["curtailment_risk_envelope"]["simultaneous_exposure_125mw_mwh_yr"] == g_bid["curtailment_risk_envelope"]["simultaneous_exposure_125mw_mwh_yr"])

    # --- SF1 to SF10 Semantic Fork Assertions and Full 624-Combination Internal Sweep ---
    s1_vmodes = list(core.S1_VMODES)
    s2_vmodes = list(core.S2_VMODES)
    s3_vmodes = list(core.S3_VMODES)

    s1_vars = {m: core.fit_step1(world, m) for m in s1_vmodes}
    s2_vars = {m: core.fit_step2(world, m) for m in s2_vmodes}
    s3_vars = {m: core.fit_step3(world, m) for m in s3_vmodes}
    s1_g, s2_g, s3_g = s1_vars["golden"], s2_vars["golden"], s3_vars["golden"]
    s1_h, s2_h, s3_h = core.fit_step1(world, "hurried"), core.fit_step2(world, "hurried"), core.fit_step3(world, "hurried")
    s1_r, s2_r, s3_r = core.fit_step1(world, "rigorous"), core.fit_step2(world, "rigorous"), core.fit_step3(world, "rigorous")
    s3_d = core.fit_step3(world, "direct")

    # SF1: Non-acceptance abort rows excluded per Schedule BV-FFR-2028 Section 1.2
    raw_comm = list(csv.DictReader(open(os.path.join(TARGET_DIR, "commissioning_ramp_tests_2025_2027.csv"), encoding="utf-8")))
    n_dry = sum(1 for r in raw_comm if r["test_status"] in ("DRY_RUN_ABORT", "BENCH_DIAG"))
    check("SF1_non_acceptance_excluded", n_dry > 100 and len(world["s1_rows"]) == 6720, f"n_dry={n_dry} len={len(world['s1_rows'])}")

    # SF2: Step 1 forward EIV variants hold T100; row vs module-mean tightly convergent; inverse OLS ruled out
    for m in s1_vmodes:
        vt = core.evaluate_tiers(s1_vars[m]["c_eff"], s2_g["r_net"], s3_g["e_trip"])
        check(f"SF2_variant_{m}_holds_T100", max(core.TIERS, key=lambda t: vt[t]) == "T100")
    check("SF2_row_vs_mod_tight", abs(s1_vars["v_fwd_row"]["c_eff"] - s1_g["c_eff"]) < 0.25, f"diff={abs(s1_vars['v_fwd_row']['c_eff'] - s1_g['c_eff']):.4f}")
    check("SF2_inverse_ols_ruled_out", s1_g["reliability"] < 0.45 and s1_g["z_shift_a"] > 50.0 and s1_g["z_shift_b"] > 50.0)

    # SF3: Bank C direct PMU audit vs inverted Bank C workbench agree closely and hold T100
    vt_sf3 = core.evaluate_tiers(s1_vars["v_all_inv"]["c_eff"], s2_g["r_net"], s3_g["e_trip"])
    check("SF3_bank_c_basis_holds_T100", abs(s1_vars["v_all_inv"]["Bank_C"] - s1_g["Bank_C"]) < 0.25 and max(core.TIERS, key=lambda t: vt_sf3[t]) == "T100")

    # SF4: Step 2 2SLS vs standard OLS ruled out by strong intertie first-stage F and Wu-Hausman t
    check("SF4_2sls_vs_ols_identification", s2_g["fs_f"] > 1000.0 and abs(s2_g["wh_t"]) > 50.0 and s2_g["beta_ols"] < -0.05 and s2_g["beta_iv"] < -0.35)

    # SF5: Step 2 2SLS specification variants (incl. quadratic-supply 2SLS) all select T100 and sit inside bands
    b_low = fig["step2"]["bands"]["Low_Wind_cad_mwh"]
    b_mod = fig["step2"]["bands"]["Moderate_Wind_cad_mwh"]
    b_hi = fig["step2"]["bands"]["High_Wind_cad_mwh"]
    b_rn = fig["step2"]["bands"]["R_net_cad_k_mw_yr"]
    for m in s2_vmodes:
        vt = core.evaluate_tiers(s1_g["c_eff"], s2_vars[m]["r_net"], s3_g["e_trip"])
        check(f"SF5_variant_{m}_holds_T100", max(core.TIERS, key=lambda t: vt[t]) == "T100")
        check(f"SF5_variant_{m}_in_bands", (
            b_low[0] <= s2_vars[m]["Low_Wind"] <= b_low[1]
            and b_mod[0] <= s2_vars[m]["Moderate_Wind"] <= b_mod[1]
            and b_hi[0] <= s2_vars[m]["High_Wind"] <= b_hi[1]
            and b_rn[0] <= s2_vars[m]["r_net"] <= b_rn[1]
        ), f"{m}: {s2_vars[m]}")

    # SF6: Step 3 joint bank-pair bilinear coupling + observed high-load 3-bank operating support
    check("SF6_shared_bus_coupling_evidence", s3_g["rate_balanced"] - s3_g["rate_skewed"] > 25.0 and s3_g["t_cross"] > 15.0 and s3_g["corr_own_other"] < -0.10)
    check("SF6_observed_high_load_support", s3_g["hrs_ge_t100"] >= 1500 and s3_g["hrs_ge_t125"] >= 400, f"hrs100={s3_g['hrs_ge_t100']} hrs125={s3_g['hrs_ge_t125']}")

    # SF7: All 16 Step 3 joint specification variants (incl. shared-bus Poisson, symmetric-only Poisson, direct log-link MWh, logprod+THD) hold T100 and sit inside Step 3 bands
    b075 = fig["step3"]["bands"]["E_trip_075_mwh_yr"]
    b100 = fig["step3"]["bands"]["E_trip_100_mwh_yr"]
    b125 = fig["step3"]["bands"]["E_trip_125_mwh_yr"]
    for m in s3_vmodes:
        vt = core.evaluate_tiers(s1_g["c_eff"], s2_g["r_net"], s3_vars[m]["e_trip"])
        check(f"SF7_variant_{m}_holds_T100", max(core.TIERS, key=lambda t: vt[t]) == "T100")
        check(f"SF7_variant_{m}_in_e075_band", b075[0] <= s3_vars[m]["e_trip_075"] <= b075[1], f"{m}: {s3_vars[m]['e_trip_075']} vs {b075}")
        check(f"SF7_variant_{m}_in_e100_band", b100[0] <= s3_vars[m]["e_trip_100"] <= b100[1], f"{m}: {s3_vars[m]['e_trip_100']} vs {b100}")
        check(f"SF7_variant_{m}_in_e125_band", b125[0] <= s3_vars[m]["e_trip_125"] <= b125[1], f"{m}: {s3_vars[m]['e_trip_125']} vs {b125}")

    # Realism sanity: Alberta seasonal weather (winter cold, summer warm)
    amb_arr = world["s3_dispatch"]["amb_temp"]
    check("R7_alberta_seasonal_temps", float(np.mean(amb_arr[:744])) < -2.0 and float(np.mean(amb_arr[4344:5088])) > 12.0)

    # SF8: Closed-form Gaussian Newsvendor vs 50,000-draw Monte Carlo replay
    mc_rng = np.random.default_rng(2028)
    eta = mc_rng.normal(0.0, core.SIGMA_OP_MW, size=50000)
    mc_tiers = {}
    for t in core.TIERS:
        k = core.TIER_MW[t]
        short_mc = float(np.mean(np.maximum(0.0, k - s1_g["c_eff"] + eta)))
        mc_tiers[t] = k * s2_g["r_net"] / 1000.0 - core.P_PEN_M * (core.N_CALLS_HR * short_mc + core.F_COINC * s3_g["e_trip"][t])
    check("SF8_mc_matches_closed_form", max(core.TIERS, key=lambda t: mc_tiers[t]) == "T100" and abs(mc_tiers["T100"] - fig["valuation"]["tiers"]["T100"]["net_value_cad_m"]) < 0.15)

    # SF9: Maximize expected net annual value V(K) pinned in Schedule BV-FFR-2028 Section 3.2
    check("SF9_unique_peak_T100", fig["valuation"]["margin_over_T075_cad_m"] > 8.0 and fig["valuation"]["margin_over_T125_cad_m"] > 12.0)

    # SF10: Latest canonical sequence per observation retains exact 26,280 clearing and 78,840 bank-dispatch rows
    check("SF10_canonical_dedup_exact", fig["etl_health"]["staged_rows"]["aeso_clearing"] == 26280 and fig["etl_health"]["staged_rows"]["bank_dispatch"] == 78840)

    # --- R5: Full 896-Combination Internal Cartesian Sweep + Review 2 Combined Stability ---
    flips = 0
    total = 0
    min_m075 = 1e9
    min_m125 = 1e9
    for m1 in s1_vmodes:
        for m2 in s2_vmodes:
            for m3 in s3_vmodes:
                total += 1
                vt = core.evaluate_tiers(s1_vars[m1]["c_eff"], s2_vars[m2]["r_net"], s3_vars[m3]["e_trip"])
                min_m075 = min(min_m075, vt["T100"] - vt["T075"])
                min_m125 = min(min_m125, vt["T100"] - vt["T125"])
                if max(core.TIERS, key=lambda t: vt[t]) != "T100":
                    flips += 1
    check("R5_896_internal_cartesian_zero_flips", total == 896 and flips == 0 and min_m075 >= 8.0 and min_m125 >= 7.0, f"flips={flips}/{total} min075={min_m075:.2f} min125={min_m125:.2f}")
    check("R5_review2_killer_combo_holds_T100", fig["valuation"]["routes"]["row_s1_pl_mwh_s3"]["call"] == "T100" and fig["valuation"]["row_s1_pl_mwh_s3_margin_cad_m"] >= 10.0 and fig["valuation"]["c_flip_gap_mw"] >= 4.0)

    # --- R6: Step Separation and Distinct Wrong Calls ---
    def best_of(a, b, c):
        vt = core.evaluate_tiers(a["c_eff"], b["r_net"], c["e_trip"])
        return max(core.TIERS, key=lambda t: vt[t])

    check("R6_drop_s1_flips_T075", best_of(s1_r, s2_g, s3_g) == "T075")
    check("R6_drop_s1_raw_flips_T075", best_of(s1_h, s2_g, s3_g) == "T075")
    check("R6_drop_s2_flips_T125", best_of(s1_g, s2_r, s3_g) == "T125")
    check("R6_drop_s3_flips_T125", best_of(s1_g, s2_g, s3_r) == "T125")
    check("R6_drop_s3_direct_flips_T125", best_of(s1_g, s2_g, s3_d) == "T125")
    check("R6_drop_s3_hurried_flips_T125", best_of(s1_g, s2_g, s3_h) == "T125")
    check("R6_hurried_flips_T075", best_of(s1_h, s2_h, s3_h) == "T075")
    check("R6_rigorous_flips_T075", best_of(s1_r, s2_r, s3_r) == "T075")
    check("R6_fix_s1_only_not_T100", best_of(s1_g, s2_r, s3_r) != "T100")
    check("R6_fix_s2_only_not_T100", best_of(s1_r, s2_g, s3_r) != "T100")
    check("R6_fix_s3_only_not_T100", best_of(s1_r, s2_r, s3_g) != "T100")

    # --- R7: Golden Workbook Formula Integrity, Domain-Native Tabs, Zero Em Dashes, Zero Ampersands ---
    xlsx_path = os.path.join(GOLDEN_DIR, "bow_valley_2028_ffr_sizing.xlsx")
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    expected_tabs = [
        "Bid_Recommendation",
        "Ramp_Commissioning",
        "Market_Clearing_Model",
        "Bank_Curtailment_Model",
        "Contract_Valuation_Curve",
        "Basis_Notes",
    ]
    check("R7_domain_native_tabs", wb.sheetnames == expected_tabs, f"tabs={wb.sheetnames}")
    formula_count = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, str):
                    if val.startswith("="):
                        formula_count += 1
                    for err_tok in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A"):
                        check("R7_no_formula_errors", err_tok not in val, f"found {err_tok} in {ws.title}")
    check("R7_live_formula_count", formula_count >= 60, f"formulas={formula_count}")

    for xp in (
        xlsx_path,
        os.path.join(TARGET_DIR, "plant_dispatch_envelope_2028.xlsx"),
        os.path.join(TARGET_DIR, "strathmore_utility_water_tariff_2028.xlsx"),
    ):
        with zf_mod.ZipFile(xp) as zf_chk:
            for member in zf_chk.namelist():
                if member.endswith(".xml") or member.endswith(".rels"):
                    ET.fromstring(zf_chk.read(member))
        check(f"R7_xml_well_formed_{os.path.basename(xp)}", True)

    ws_rc = wb["Ramp_Commissioning"]
    check("R7_rc_banka_formula", str(ws_rc["E4"].value).startswith("=C4+(D4-C4)/$B$11"))
    check("R7_rc_total_formula", str(ws_rc["E7"].value) == "=SUM(E4:E6)")
    k_wb = float(ws_rc["B11"].value)
    nom_b = float(ws_rc["C4"].value)
    ceff_wb = (nom_b + (float(ws_rc["D4"].value) - nom_b) / k_wb) + (nom_b + (float(ws_rc["D5"].value) - nom_b) / k_wb) + float(ws_rc["E6"].value)
    check("R7_wb_ceff_formula_eval", abs(ceff_wb - fig["step1"]["C_eff_mw"]) < 0.05, f"{ceff_wb} vs {fig['step1']['C_eff_mw']}")

    ws_mc = wb["Market_Clearing_Model"]
    check("R7_mc_rnet_formula", str(ws_mc["D9"].value) == "=F8")
    rnet_wb = sum(float(ws_mc.cell(row=r, column=3).value) * float(ws_mc.cell(row=r, column=4).value) / 1000.0 for r in (5, 6, 7))
    check("R7_wb_rnet_formula_eval", abs(rnet_wb - fig["step2"]["R_net_cad_k_mw_yr"]) < 0.2, f"{rnet_wb} vs {fig['step2']['R_net_cad_k_mw_yr']}")

    ws_bm = wb["Bank_Curtailment_Model"]
    check("R7_bm_e125_formula", str(ws_bm["F16"].value) == "=3*8.76*E16*$B$8")
    li_125, lo_125 = 125.0 / 3.0, 250.0 / 3.0
    rate_125_wb = float(ws_bm["B4"].value) + float(ws_bm["B5"].value) * li_125 + float(ws_bm["B6"].value) * li_125 * lo_125
    e125_wb = 3.0 * 8.76 * rate_125_wb * float(ws_bm["B8"].value)
    check("R7_wb_e125_formula_eval", abs(e125_wb - fig["step3"]["E_trip_125_mwh_yr"]) < 5.0, f"{e125_wb} vs {fig['step3']['E_trip_125_mwh_yr']}")

    ws_cv = wb["Contract_Valuation_Curve"]
    check("R7_cv_net_formula_T100", str(ws_cv["L12"].value) == "=D12-K12")
    check("R7_cv_shortfall_formula_T100", "NORMSDIST(E12)" in str(ws_cv["F12"].value))

    # Zero em dashes across authored text and scripts; zero ampersands in prompt and submission
    for fp in (
        os.path.join(TASK_DIR, "prompt.txt"),
        os.path.join(TASK_DIR, "DESIGN_NOTE.md"),
        os.path.join(TASK_DIR, "submission.md"),
        etl_path,
        gp_path,
    ):
        txt = open(fp, encoding="utf-8").read()
        check(f"R7_no_em_dash_{os.path.basename(fp)}", "\u2014" not in txt, f"em dash found in {fp}")
    for fp in (
        os.path.join(TASK_DIR, "prompt.txt"),
        os.path.join(TASK_DIR, "submission.md"),
    ):
        txt = open(fp, encoding="utf-8").read()
        check(f"R7_no_ampersand_{os.path.basename(fp)}", "&" not in txt, f"ampersand found in {fp}")

    print(f"CHECKS PASS: {PASSED} assertions passed (SF1-SF10, R1-R7, 0/896 Cartesian flips, min margin +{min(min_m075, min_m125):.2f}M, 4/4 silent ETL guard failures)")


if __name__ == "__main__":
    run_all_checks()
