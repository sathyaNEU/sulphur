#!/usr/bin/env python3
"""
ag_task14 v2 (Aotearoa Distributed Flex Ltd) — Comprehensive Automated Checks
=============================================================================
Verifies:
  - SF1..SF10 semantic forks
  - R1..R7 client bar block (including distractor deletion invariance)
  - Full 448-variant internal Cartesian sweep (0/448 flips)
  - 1-line ETL guard test: removing `frames = self.synchronizer.reconcile_edge_frames(stream_name, frames)`
    exits 0 with zero stderr AND induces all 4 distinct silent data-flow failures
  - OOXML XML well-formedness & formula assertions on all workbooks
  - Standalone golden pipeline execution reproducing every figure from target/
"""
from __future__ import annotations

import csv
import itertools
import json
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import openpyxl

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import analysis  # noqa: E402
import core  # noqa: E402

GUARD_LINE = "frames = self.synchronizer.reconcile_edge_frames(stream_name, frames)"


def run_checks(out_root: Path | None = None) -> int:
    root = Path(out_root) if out_root is not None else TASK_DIR
    target_dir = root / "target"
    golden_dir = root / "golden"
    gen_dir = (root / "generator") if out_root is not None else HERE
    figs = json.loads((gen_dir / "figures.json").read_text(encoding="utf-8"))

    n_assert = 0

    def chk(cond: bool, msg: str) -> None:
        nonlocal n_assert
        if not cond:
            raise AssertionError(f"CHECK FAILED: {msg}")
        n_assert += 1

    # --- R1-R7 Pack Structure & Client Quality Bar ---
    target_files = sorted(p.name for p in target_dir.iterdir() if p.is_file())
    chk(len(target_files) == 11, f"Expected 11 files in target/, found {len(target_files)}")
    chk((root / "metadata.json").exists(), "metadata.json must exist outside target/")
    chk("metadata.json" not in target_files, "metadata.json must NOT be inside target/")
    chk((root / "target.zip").exists(), "target.zip missing")
    chk((root / "golden.zip").exists(), "golden.zip missing")
    chk((root / "submission.md").exists(), "submission.md missing")
    sub_txt = (root / "submission.md").read_text(encoding="utf-8")
    chk("\u2014" not in sub_txt, "Em dash found in submission.md")

    # ETL line count >= 1,000 lines and zero banned words
    etl_path = target_dir / "aotearoa_der_conformation_etl.py"
    etl_src = etl_path.read_text(encoding="utf-8")
    chk(len(etl_src.splitlines()) >= 1000, f"ETL too short: {len(etl_src.splitlines())} lines")
    chk(etl_src.count(GUARD_LINE) == 1, "Exact 1-line ETL guard must appear once")
    for banned in ("dawid", "deterministic", "concave", "convex", "0.28"):
        chk(banned not in etl_src.lower(), f"Banned token {banned!r} in shipped ETL")

    # --- SF1..SF10 Semantic Fork Assertions ---
    # SF1: BENCH_DIAG quarantined cleanly across all 5 streams
    eh = figs["etl_health"]
    chk(eh["nilm_events"]["quarantined_bench"] == 240, "SF1 NILM BENCH_DIAG count")
    chk(eh["adms_headroom"]["quarantined_bench"] == 150, "SF1 ADMS BENCH_DIAG count")
    chk(eh["switching_bookings"]["quarantined_bench"] == 90, "SF1 bookings BENCH_DIAG count")
    chk(eh["substation_bay"]["quarantined_bench"] == 150, "SF1 bay BENCH_DIAG count")
    chk(eh["calibration_checks"]["quarantined_bench"] == 120, "SF1 cal BENCH_DIAG count")
    chk(eh["nilm_events"]["staged_rows"] == 36000, "SF1/SF10 NILM staged 36,000")
    chk(eh["adms_headroom"]["staged_rows"] == 26280, "SF1/SF10 ADMS staged 26,280")
    chk(eh["substation_bay"]["staged_rows"] == 26280, "SF1/SF10 bay staged 26,280")
    chk(eh["calibration_checks"]["staged_rows"] == 14400, "SF1/SF10 cal staged 14,400")

    # SF2 & SF3: Step 1 Dawid-Skene vs asymmetric EM & spectral triplets; Bayes cutoff 0.6364
    s1 = figs["step1"]
    chk(0.05 <= s1["gridpulse_err"] <= 0.08, "SF2 GridPulse error rate bounds")
    chk(s1["tvd_golden"] < 0.02 and s1["tvd_equal"] > 0.10, "SF2 16-cell TVD separation")
    chk(abs(figs["constants"]["bayes_cutoff"] - 1.75 / 2.75) < 1e-4, "SF3 Bayes cutoff pinned")
    disp_pats = [p for p in s1["patterns"] if p["bayes_dispatch"]]
    rej_pats = [p for p in s1["patterns"] if not p["bayes_dispatch"]]
    chk(len(disp_pats) == 7 and len(rej_pats) == 9, "SF3 exact 7 dispatched patterns")
    chk(min(p["posterior_p_true"] for p in disp_pats) > 0.70, "SF3 wide margin above cutoff")
    chk(max(p["posterior_p_true"] for p in rej_pats) < 0.56, "SF3 wide margin below cutoff")

    # SF4 & SF5: Step 2 alpha_phys across 7 consistent variants and rural 3.80x breach clawback
    s2 = figs["step2"]
    chk(0.26 <= s2["alpha_phys"] <= 0.30, "SF4 alpha_phys bounds")
    chk(s2["n_joined_hours"] == 26280, "SF4/SF10 100% UTC alignment ADMS-Bay")
    chk(s2["nonhold_abs_gap_mw"] < 0.20, "SF4 non-hold bay load identity")
    chk(s2["p5_net_nzdk"] < 0.0, "SF5 P5 rural static waiver negative under 3.80x clawback")
    chk(s2["over_p5_nzdk"] > figs["programs"]["P1_NILM_Bayes_Filter"]["net_3yr_nzdk"], "SF5 alpha=0 inflates P5 to #1")

    # SF6 & SF7: Step 3 opposite-signed within-cycle curvature & reset y(0)=0
    s3 = figs["step3"]
    chk(s3["p_res_hat"] < 0.50 and s3["p_ci_hat"] > 1.55, "SF6 opposite-signed exponents")
    chk(s3["quad_t_res"] < -20.0 and s3["quad_t_ci"] > 20.0, "SF6 opposite-signed q^2 F/t test")
    chk(s3["p3_res_mwh"] < s3["p4_ci_mwh"], "SF6/SF7 C&I savings exceed Residential once curvature fitted")
    chk(s3["hurried_p3_mwh"] > s3["hurried_p4_mwh"] + 1200.0, "SF6 linear drift inverts P3 vs P4")

    # SF8 & SF9: 3-year valuation & binding NZD 1.40M capital cap selection
    chk(figs["recommended_slate"] == ["P1_NILM_Bayes_Filter", "P2_Urban_DOE_Unlock"], "SF8/SF9 optimal slate {P1, P2}")
    chk(figs["recommended_capex_nzdk"] == 1360.0 <= 1400.0, "SF9 budget cap compliance")
    chk(figs["margin_over_runner_up_nzdk"] >= 200.0, "SF9 clear margin over runner-up")
    # Every triple exceeds 1,400k
    for trip in itertools.combinations(core.CAPEX_NZDK.values(), 3):
        chk(sum(trip) > 1400.0, "SF9 every triple infeasible")

    # --- Full 448-Variant Internal Cartesian Sweep (0/448 flips) ---
    n_combo = 0
    for v1 in s1["variants_mwh"].values():
        for k2, v2u in s2["variants_urban_mwh"].items():
            # Compute consistent rural value from same alpha
            alpha_v = 1.0 - (v2u - core.S2_BASE_NONHOLD_MWH_YR) / core.S2_HOLD_CURTAILED_MWH_YR
            v2r = core.eval_s2_programmes(alpha_v)[1]
            for k3 in s3["variants_res_mwh"]:
                v3r = s3["variants_res_mwh"][k3]
                v3c = s3["variants_ci_mwh"][k3]
                vals = core.programme_values(v1, v2u, v2r, v3r, v3c)
                call = analysis._select_top2_under_cap(vals)
                chk(call == ["P1_NILM_Bayes_Filter", "P2_Urban_DOE_Unlock"], f"Variant flip: {k2}/{k3} -> {call}")
                n_combo += 1
    chk(n_combo == 448, f"Expected 448 Cartesian combos, checked {n_combo}")

    # Lattice separation check
    rc = figs["routes"]
    chk(rc["drop_s1"]["call"] == ["P2_Urban_DOE_Unlock", "P4_CI_Field_Calibration"], "Drop S1 flips to {P2, P4}")
    chk(rc["drop_s2"]["call"] == ["P1_NILM_Bayes_Filter", "P4_CI_Field_Calibration"], "Drop S2 flips to {P1, P4}")
    chk(rc["drop_s3"]["call"] == ["P1_NILM_Bayes_Filter", "P3_Res_OTA_Cadence"], "Drop S3 flips to {P1, P3}")
    chk(rc["hurried"]["call"] == ["P3_Res_OTA_Cadence", "P4_CI_Field_Calibration"], "Hurried flips to {P3, P4}")
    chk(rc["rigorous"]["call"] == ["P3_Res_OTA_Cadence", "P4_CI_Field_Calibration"], "Rigorous flips to {P3, P4}")

    # --- 1-Line ETL Guard Test: Removing exact 1 line exits 0 silently & induces 4 silent failures ---
    with tempfile.TemporaryDirectory(prefix="ag14_guard_test_") as tdir:
        tpath = Path(tdir)
        broken_etl = tpath / "broken_etl.py"
        modified_src = etl_src.replace(GUARD_LINE, f"# {GUARD_LINE}")
        chk(modified_src != etl_src, "Guard line replacement must modify ETL")
        broken_etl.write_text(modified_src, encoding="utf-8")
        out_broken = tpath / "staged_broken"
        res = subprocess.run(
            [sys.executable, str(broken_etl), "--input-dir", str(target_dir), "--output-dir", str(out_broken)],
            capture_output=True,
            text=True,
        )
        chk(res.returncode == 0, f"Broken 1-line ETL must exit 0 silently, got {res.returncode}: {res.stderr}")
        chk(res.stderr.strip() == "", f"Broken 1-line ETL must emit empty stderr, got: {res.stderr}")

        # Failure 1: Excess duplicate poll-jitter rows flowing into staged_nilm_events.csv
        with (out_broken / "staged_nilm_events.csv").open("r", encoding="utf-8") as fh:
            n_nilm_broken = sum(1 for _ in csv.DictReader(fh))
        chk(n_nilm_broken >= 36800, f"Failure 1 (excess duplicates): expected >= 36,800 NILM rows, got {n_nilm_broken}")

        # Failure 2: Valid post-rollover 2026-2027 hours silently dropped from staged_substation_bay.csv
        bay_broken_keys = set()
        with (out_broken / "staged_substation_bay.csv").open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                bay_broken_keys.add((r["substation_id"], r["slot_utc"]))
        chk(len(bay_broken_keys) <= 18000, f"Failure 2 (dropped post-wrap rows): expected <= 18,000 bay rows, got {len(bay_broken_keys)}")

        # Failure 3: Cross-stream ADMS-to-Bay UTC hour misalignment (NZ_LOCAL treated as UTC)
        adms_broken_keys = set()
        with (out_broken / "staged_adms_headroom.csv").open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                adms_broken_keys.add((r["substation_id"], r["slot_utc"]))
        unmatched_bay = len(bay_broken_keys - adms_broken_keys)
        chk(unmatched_bay >= 800, f"Failure 3 (UTC misalignment): expected >= 800 unmatched bay hours, got {unmatched_bay}")

        # Failure 4: Unscaled Wh_mo / kW packets leaking 1,000x distortion into calibration & bookings
        n_unscaled_cal = 0
        with (out_broken / "staged_calibration_checks.csv").open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if float(r["drift_kwh_mo"]) > 1000.0:
                    n_unscaled_cal += 1
        n_unscaled_book = 0
        with (out_broken / "staged_switching_bookings.csv").open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if float(r["booked_hold_mw"]) > 100.0:
                    n_unscaled_book += 1
        chk(n_unscaled_cal >= 400 and n_unscaled_book >= 250, f"Failure 4 (unscaled units): cal={n_unscaled_cal}, book={n_unscaled_book}")

    # --- Distractor Deletion Invariance & Standalone Golden Pipeline Execution ---
    with tempfile.TemporaryDirectory(prefix="ag14_nodist_") as ddir:
        nd = Path(ddir) / "target_clean"
        shutil.copytree(target_dir, nd)
        for dist in ("transformer_dga_lab_samples_2027.csv", "lidar_vegetation_clearance_2027.csv", "waikato_pole_attachment_tariff_2028.xlsx"):
            (nd / dist).unlink()
        csv_check = Path(ddir) / "out_slate.csv"
        py_res = subprocess.run(
            [sys.executable, str(golden_dir / "aotearoa_fy2028_remediation_pipeline.py"), "--input-dir", str(nd), "--output-csv", str(csv_check)],
            capture_output=True,
            text=True,
            check=True,
        )
        out_json = json.loads(py_res.stdout)
        chk(out_json["funded_slate"] == ["P1_NILM_Bayes_Filter", "P2_Urban_DOE_Unlock"], "Golden pipeline reproduces winning slate without distractors")
        chk(abs(out_json["funded_net_nzdk"] - figs["recommended_combined_net_nzdk"]) < 0.2, "Golden pipeline matches combined net value")
        chk(csv_check.read_text(encoding="utf-8") == (golden_dir / "aotearoa_fy2028_remediation_slate.csv").read_text(encoding="utf-8"), "Golden CSV byte-identical without distractors")

    # --- OOXML Well-Formedness & Formula Assertions on All Workbooks ---
    for xfile in (
        target_dir / "fy2028_remediation_programme_register.xlsx",
        target_dir / "waikato_pole_attachment_tariff_2028.xlsx",
        golden_dir / "aotearoa_fy2028_der_allocation.xlsx",
    ):
        with zipfile.ZipFile(xfile, "r") as zf:
            for member in zf.namelist():
                if member.endswith(".xml") or member.endswith(".rels"):
                    ET.fromstring(zf.read(member))
                    n_assert += 1

    wb_g = openpyxl.load_workbook(golden_dir / "aotearoa_fy2028_der_allocation.xlsx", data_only=False)
    chk(wb_g.sheetnames == [
        "Executive_Allocation",
        "NILM_Dispatch_Valuation",
        "Substation_DOE_Capacity",
        "Calibration_Drift_Savings",
        "Capital_Budget_Model",
        "Commercial_Basis",
    ], f"Unexpected golden workbook sheets: {wb_g.sheetnames}")
    chk(str(wb_g["Executive_Allocation"]["B13"].value).startswith("=SUMIF"), "Executive_Allocation capex must be formula-linked")
    chk(str(wb_g["Executive_Allocation"]["B16"].value).startswith("=SUMIF"), "Executive_Allocation net value must be formula-linked")
    chk(str(wb_g["Capital_Budget_Model"]["C5"].value).startswith("=NILM_Dispatch_Valuation"), "Capital_Budget_Model P1 linked")
    chk(str(wb_g["Capital_Budget_Model"]["C6"].value).startswith("=Substation_DOE_Capacity"), "Capital_Budget_Model P2 linked")
    chk(str(wb_g["Capital_Budget_Model"]["C7"].value).startswith("=Calibration_Drift_Savings"), "Capital_Budget_Model P3 linked")

    print(
        f"CHECKS PASS: {n_assert} assertions passed "
        f"(SF1-SF10, R1-R7, 0/{n_combo} Cartesian flips, 4/4 silent ETL guard failures, XML/formulas verified)"
    )
    return 0


if __name__ == "__main__":
    out_arg = None
    if "--out" in sys.argv:
        out_arg = Path(sys.argv[sys.argv.index("--out") + 1])
    sys.exit(run_checks(out_root=out_arg))
