#!/usr/bin/env python3
"""
ag_task14 v9 -- Comprehensive Verification & Semantic Fork Test Suite
Asserts:
  - SF1..SF9 semantic fork closures (exact alignment with DESIGN_NOTE.md)
  - Held-out Q4 2027 business acceptance gates on both Step 1 and Step 2
    (confirming every bad shortcut FAILS and every Q4-passing Step 2 route stays inside FCR_50MW)
  - Active 1-line watermark epoch seal test (removing `self._commit_watermark_epoch_seal(ctx)`
    exits 0 while silently inducing 4 multi-stream corruptions)
  - Row-order permutation invariance across Steps 1, 2, and 3
  - Full 216-variant Cartesian stability (0/216 flips)
  - Golden deliverable sync across CSV, formula-driven XLSX (live formulas + cached values),
    and upgraded production ETL (`--input target.zip --check`)
"""

from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import openpyxl

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import analysis  # noqa: E402
import core  # noqa: E402


def _check_watermark_one_liner(target_dir: Path, sealed_manifest: dict) -> None:
    """Prove removing the single line `self._commit_watermark_epoch_seal(ctx)` exits 0 while causing 4 silent failures."""
    etl_src = (target_dir / "iberred_telemetry_conformation_etl.py").read_text(encoding="utf-8")
    seal_line = "        self._commit_watermark_epoch_seal(ctx)\n"
    assert etl_src.count(seal_line) == 1, "Expected exactly one active watermark seal call in shipped ETL"
    stripped_src = etl_src.replace(seal_line, "        # seal removed for fault-injection test\n", 1)

    with tempfile.TemporaryDirectory(prefix="iberred_unsealed_") as tmp:
        tmp_p = Path(tmp)
        mod_script = tmp_p / "unsealed_etl.py"
        mod_script.write_text(stripped_src, encoding="utf-8")
        out_dir = tmp_p / "staged"
        res = subprocess.run(
            [sys.executable, str(mod_script), "--input", str(target_dir), "--out", str(out_dir), "--quiet"],
            capture_output=True,
            text=True,
        )
        assert res.returncode == 0, f"Unsealed ETL must still exit 0 silently; got {res.returncode}: {res.stderr}"
        unsealed = json.loads((out_dir / "conformation_manifest.json").read_text(encoding="utf-8"))
        assert unsealed["watermark_sealed"] is False
        assert unsealed["checks_passed"] == unsealed["checks_total"] == 6

        # Failure 1: Superseded duplicate rows leak across streams
        s_ace = sealed_manifest["streams"]["ree_ace_10min"]
        u_ace = unsealed["streams"]["ree_ace_10min"]
        assert u_ace["conformed_records"] > s_ace["conformed_records"] + 2000
        assert u_ace["superseded_duplicates"] == 0
        assert unsealed["streams"]["wind_scada_15min"]["conformed_records"] > sealed_manifest["streams"]["wind_scada_15min"]["conformed_records"] + 1900

        # Failure 2: Diagnostic/retracted/retired tombstones leak across streams
        assert unsealed["streams"]["wind_scada_15min"]["quarantined_status"] == 0
        assert unsealed["streams"]["mibel_imbalance_15min"]["quarantined_status"] == 0
        assert unsealed["streams"]["ree_ace_10min"]["quarantined_status"] == 0
        assert unsealed["streams"]["vpp_oem_registry"]["quarantined_status"] == 0

        # Failure 3: Unit scaling bypassed (kW/W/Wh/cEUR flow unscaled -> control sums explode!)
        assert unsealed["streams"]["wind_scada_15min"]["unit_conversions"] == 0
        assert unsealed["streams"]["mibel_imbalance_15min"]["unit_conversions"] == 0
        assert unsealed["streams"]["wind_scada_15min"]["control_sum"] > 50.0 * sealed_manifest["streams"]["wind_scada_15min"]["control_sum"]

        # Failure 4: Parent SUBSTATION_SUMMARY roll-ups leak into OEM registry + October DST fold breaks UTC spine
        assert unsealed["streams"]["vpp_oem_registry"]["parent_rollups_pruned"] == 0
        assert unsealed["streams"]["vpp_oem_registry"]["conformed_records"] >= sealed_manifest["streams"]["vpp_oem_registry"]["conformed_records"] + 48
        assert unsealed["dst_audit"]["continuous_utc_spine"] is False


def _check_semantic_forks(figs: dict, target_dir: Path) -> None:
    """Assert every semantic fork SF1..SF9 recorded in DESIGN_NOTE.md."""
    # SF1: Balancing portfolio scope (Meseta Norte Spain REE/MIBEL only; 4 distractors excluded)
    distractors = {
        "portugal_ren_imbalance_archive_2027.csv",
        "ebro_sister_bess_benchmark_2027.csv",
        "pyrenees_hydro_snowpack_2027.csv",
        "madrid_municipal_grid_tariff_2028.xlsx",
    }
    for dname in distractors:
        assert (target_dir / dname).exists(), f"SF1 missing distractor {dname}"
    assert figs["hub_code"] == "ES_MESETA_NORTE"

    # SF2: Layer-1 revision, tombstone, unit, rollup, and fold conformation exact counts
    man = figs["conformation_manifest"]
    assert man["watermark_sealed"] is True
    assert man["watermark_seal_id"] == "SEAL-IBERRED-MESETA-2028-03-10"
    assert man["streams"]["wind_scada_15min"]["conformed_records"] == 35040
    assert man["streams"]["mibel_imbalance_15min"]["conformed_records"] == 35040
    assert man["streams"]["ree_ace_10min"]["conformed_records"] == 52560
    assert man["streams"]["dso_substation_dr"]["conformed_records"] == 4800
    assert man["streams"]["vpp_oem_registry"]["conformed_records"] == 480
    assert man["streams"]["vpp_oem_registry"]["parent_rollups_pruned"] == 48
    assert man["dst_audit"]["continuous_utc_spine"] is True

    # SF3: Step 1 forward-looking Euler estimator family convergence (6 valid variants)
    s1_vars = figs["step1"]["valid_variants"]
    assert len(s1_vars) == 6
    for vname, vd in s1_vars.items():
        assert 155.0 <= vd["c_opp"] < 245.0, f"SF3 {vname} left MID band: {vd['c_opp']}"

    # SF4: Step 1 Q4 orthogonality acceptance test, time-step basis, & multiplier 52.0
    assert figs["constants"]["S1_N_TICKS"] == 35040
    assert figs["constants"]["S1_DT_HR"] == 0.25
    assert figs["constants"]["S1_TOTAL_HRS"] == 8760.0
    assert figs["constants"]["S1_OPP_MULT"] == 52.0
    assert abs(figs["step1"]["c_opp_eur_k_mw_yr"] - 52.0 * figs["step1"]["beta_perm"]) < 1e-4
    q4_s1 = figs["step1"]["q4_euler_checks"]
    for good_k in ("golden_hac_gmm", "v_2sls_wind", "v_liml", "v_cs_var", "v_gmm_w3"):
        assert q4_s1[good_k]["passed"], f"SF4 valid Euler route {good_k} failed Q4 check"
    for bad_k in ("wrong_ols_delta0", "wrong_forward_ols", "wrong_var3_plugin_pt"):
        assert not q4_s1[bad_k]["passed"], f"SF4 wrong Step 1 route {bad_k} unexpectedly passed Q4 check"

    # SF5: Step 2 Q4-calibrated jump deconvolution estimator family convergence (6 valid variants)
    s2_vars = figs["step2"]["valid_variants"]
    assert len(s2_vars) == 6
    floor_s2 = figs["step2"]["fcr50_sig_jump_floor_mw"]
    ceil_s2 = figs["step2"]["fcr50_sig_jump_ceil_mw"]
    for vname, vd in s2_vars.items():
        assert floor_s2 < vd["sig_jump_mw"] < ceil_s2, f"SF5 {vname} left FCR_50MW envelope: {vd['sig_jump_mw']}"

    # SF6: Step 2 Q4 Gaussian diffusion + <=15% sparsity gate, exact RV=IV+JV additivity, and divisor 18,500
    assert figs["constants"]["S2_N_TICKS"] == 52560
    assert figs["constants"]["S2_JUMP_DIVISOR"] == 18500.0
    assert figs["constants"]["S2_MAX_JUMP_RATE"] == 0.15
    assert abs(figs["step2"]["iv_ann"] + figs["step2"]["jv_ann"] - figs["step2"]["rv_ann"]) < 1e-2
    sig_recomp = math.sqrt((figs["step2"]["jv_hr"] * 8760.0) / 18500.0)
    assert abs(sig_recomp - figs["step2"]["sig_jump_mw"]) < 1e-5
    q4_s2 = figs["step2"]["q4_acceptance_audit"]
    assert q4_s2["hmm_k21_rviv"]["passed"] is True
    assert q4_s2["hmm_k21_rviv"]["p_jump"] <= 0.15
    assert q4_s2["hmm_k21_rviv"]["tail3"] >= 0.0015
    assert q4_s2["hourly_loggarch_bimodal_sp15"]["passed"] is True
    assert q4_s2["hourly_loggarch_bimodal_sp15"]["alone_fcr_block"] == "FCR_50MW"
    assert q4_s2["mancini_loo12_c285"]["tail3"] < 0.0015
    for bad_k in (
        "raw_garch_merton_uncon", "raw_garch_merton_sp15",
        "bipower_variation", "medrv", "minrv", "tripower", "mad25_4sigma",
        "local_bv_4.0s", "local_bv_3.5s", "local_bv_3.0s", "mancini_loo12_c285",
        "static_3sd", "global_gmm2",
    ):
        assert q4_s2[bad_k]["passed"] is False, f"SF6 wrong Step 2 shortcut {bad_k} must FAIL Q4 + sparsity + tail3"
    for k_name, qv in q4_s2.items():
        if qv["passed"]:
            assert qv["alone_fcr_block"] == "FCR_50MW", f"SF6 Q4-passing route {k_name} did not select FCR_50MW"
            assert floor_s2 < qv["sig_jump_mw"] < ceil_s2

    # SF7: Step 3 Maddala-Nelson short-side estimator family convergence (6 valid variants)
    s3_vars = figs["step3"]["valid_variants"]
    assert len(s3_vars) == 6
    for vname, vd in s3_vars.items():
        assert 25.0 <= vd["r_vpp_mw"] < 35.0, f"SF7 {vname} left VPP_30MW tier: {vd['r_vpp_mw']}"

    # SF8: Step 3 VPP capacity scaling & 10 MW inclusive lower-bound accreditation
    assert figs["constants"]["S3_Q_VPP_MWH"] == 105.0
    assert abs(figs["step3"]["r_vpp_mw"] - 105.0 * figs["step3"]["beta_dr_kw_per_kwh"]) < 1e-4
    assert figs["step3"]["vpp_tier_code"] == "VPP_30MW"
    assert figs["step3"]["y_obs_min_kw"] > 10.0

    # SF9: Reserve dial optimization & discrete 10 MW block tie-break (0/216 core and 0/324 extended flips)
    assert figs["variant_battery"]["combinations"] == 216
    assert figs["variant_battery"]["flips"] == 0
    assert figs["variant_battery"]["all_valid_combinations"] == 324
    assert figs["variant_battery"]["all_valid_flips"] == 0
    assert figs["decision"]["call"] == "FCR_50MW|VPP_30MW|MID"
    assert figs["decision"]["cost_margin_eur_m"] > 0.40


def _check_goldens(figs: dict, task_dir: Path) -> None:
    golden_dir = task_dir / "golden"
    csv_path = golden_dir / "iberred_2028_reserve_dial.csv"
    xlsx_path = golden_dir / "iberred_2028_reserve_model.xlsx"
    py_path = golden_dir / "iberred_telemetry_conformation_etl.py"
    target_zip = task_dir / "target.zip"

    for p in (csv_path, xlsx_path, py_path, target_zip):
        assert p.exists(), f"Missing deliverable or archive: {p}"

    # 1. Check CSV reserve dial schedule
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 7, f"Expected 7 FCR block rows in CSV, got {len(rows)}"
    sel = [r for r in rows if r["selected_flag"].upper() == "SELECTED"]
    assert len(sel) == 1 and sel[0]["block_code"] == "FCR_50MW"
    assert sel[0]["vpp_accreditation_tier"] == "VPP_30MW"
    assert sel[0]["merchant_opp_band"] == "MID"
    assert abs(float(sel[0]["total_annual_cost_eur_m"]) - figs["decision"]["min_annual_cost_eur_m"]) < 1e-5
    assert abs(float(sel[0]["delta_forward_weight"]) - figs["step1"]["delta_forward"]) < 1e-4
    assert abs(float(sel[0]["beta_perm_eur_mwh_per_mw"]) - figs["step1"]["beta_perm"]) < 1e-4
    assert abs(float(sel[0]["c_opp_eur_k_mw_yr"]) - figs["step1"]["c_opp_eur_k_mw_yr"]) < 1e-4
    assert abs(float(sel[0]["sig_jump_mw"]) - figs["step2"]["sig_jump_mw"]) < 1e-4
    assert abs(float(sel[0]["r_vpp_mw"]) - figs["step3"]["r_vpp_mw"]) < 1e-4
    assert abs(float(sel[0]["feeder_bind_rate"]) - figs["step3"]["feeder_bind_rate"]) < 1e-4

    # 2. Check formula-driven workbook (live formulas + cached values + zero errors)
    wb_f = openpyxl.load_workbook(str(xlsx_path), data_only=False)
    wb_v = openpyxl.load_workbook(str(xlsx_path), data_only=True)
    assert wb_f.sheetnames[0] == "00_Reserve_Dial", f"Workbook must open on 00_Reserve_Dial, got {wb_f.sheetnames[0]}"
    assert len(wb_f.sheetnames) == 8

    formula_count = 0
    bad_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!")
    for sname in wb_f.sheetnames:
        ws_f = wb_f[sname]
        ws_v = wb_v[sname]
        for row in ws_f.iter_rows():
            for cell in row:
                v_f = cell.value
                v_c = ws_v[cell.coordinate].value
                if isinstance(v_f, str) and v_f.startswith("="):
                    formula_count += 1
                    assert v_c is not None, f"Uncached formula at {sname}!{cell.coordinate}: {v_f}"
                if isinstance(v_c, str):
                    for tok in bad_tokens:
                        assert tok not in v_c, f"Excel error {tok} at {sname}!{cell.coordinate}"
    assert formula_count >= 150, f"Expected >= 150 live Excel formulas, found {formula_count}"

    ws0_v = wb_v["00_Reserve_Dial"]
    assert ws0_v["C7"].value == "FCR_50MW"
    assert ws0_v["C8"].value == "VPP_30MW"
    assert ws0_v["C9"].value == "MID"
    assert abs(float(ws0_v["C10"].value) - figs["decision"]["min_annual_cost_eur_m"]) < 1e-5
    assert ws0_v["C20"].value == "ALL PASS"

    # 3. Execute upgraded golden ETL directly on target.zip with --check
    with tempfile.TemporaryDirectory(prefix="iberred_gold_etl_") as tmp:
        res = subprocess.run(
            [sys.executable, str(py_path), "--input", str(target_zip), "--out", tmp, "--check"],
            capture_output=True,
            text=True,
        )
        assert res.returncode == 0, f"Golden ETL --check failed:\n{res.stdout}\n{res.stderr}"
        assert "FCR_50MW|VPP_30MW|MID" in res.stdout
        assert "CERTIFICATION CHECK: PASS" in res.stdout


def _check_row_order_invariance(target_dir: Path, figs: dict) -> None:
    """Confirm shuffling DSO & OEM conformed CSV records leaves Step 3 invariant (and time-indexed Steps 1 & 2 sorted by UTC)."""
    with tempfile.TemporaryDirectory(prefix="iberred_perm_") as tmp:
        tmp_p = Path(tmp)
        subprocess.run(
            [sys.executable, str(target_dir / "iberred_telemetry_conformation_etl.py"),
             "--input", str(target_dir), "--out", str(tmp_p), "--quiet"],
            check=True,
        )
        rng = np.random.default_rng(777)
        for fname in ("conformed_dso_dr_events.csv", "conformed_vpp_oem_registry.csv"):
            fpath = tmp_p / fname
            with fpath.open("r", encoding="utf-8", newline="") as fh:
                rdr = list(csv.reader(fh))
            hdr, body = rdr[0], rdr[1:]
            idx = rng.permutation(len(body))
            with fpath.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(hdr)
                for i in idx:
                    w.writerow(body[int(i)])
        cw, _ = analysis._load_conformed_world(tmp_p)
        g1 = core.est_step1(cw, "golden")
        g2 = core.est_step2(cw, "golden")
        g3 = core.est_step3(cw, "golden")
        assert abs(g1["c_opp"] - figs["step1"]["c_opp_eur_k_mw_yr"]) < 1e-4
        assert abs(g2["sig_jump"] - figs["step2"]["sig_jump_mw"]) < 1e-4
        assert abs(g3["beta_dr"] - figs["step3"]["beta_dr_kw_per_kwh"]) < 1e-5


def run_checks(task_dir: str | Path = TASK_DIR) -> int:
    task_dir = Path(task_dir).resolve()
    target_dir = task_dir / "target"
    figs = json.loads((task_dir / "generator" / "figures.json").read_text(encoding="utf-8"))

    _check_semantic_forks(figs, target_dir)
    _check_watermark_one_liner(target_dir, figs["conformation_manifest"])
    _check_row_order_invariance(target_dir, figs)
    _check_goldens(figs, task_dir)

    print("PASS  ag_task14 v9 checks: SF1..SF9, Q4 Step 1 & Step 2 gates, 1-line watermark guard (4 silent failures verified), row-order invariance, and CSV/XLSX/ETL goldens all PASS")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
