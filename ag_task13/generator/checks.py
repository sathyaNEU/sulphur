#!/usr/bin/env python3
"""ag_task13/generator/checks.py: Comprehensive Stage 3 & Stage 5 assertion suite.

Verifies:
- Bar block R1-R7 (raw material, neutral mess, hurried miss, no plant, footprint, one-fact, rivals/variants)
- Semantic forks SF1-SF16 explicitly asserted
- Chesterton's-Fence 1-line ETL watermark distractor proof (removing 1 line exits 0 silently while
  inducing all 4 cascading pipeline failures: feeder fanout, meter batch quarantine, excess hourly
  replays, and silent negative-export polarity clamping)
- Distractor deletion invariance (deleting both distractors leaves golden CSV byte-identical)
- Realism sweep, PDF/XLSX/CSV read-back, pure-stdlib ETL check, and standalone golden script execution.
"""
import ast
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)
import core

PASSED = 0


def check(cond: bool, msg: str) -> None:
    global PASSED
    if not cond:
        raise AssertionError(f"CHECK FAIL: {msg}")
    PASSED += 1


def main() -> int:
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        figs = json.load(fh)
    with open(os.path.join(HERE, "effort.json"), "r", encoding="utf-8") as fh:
        eff = json.load(fh)
    with open(os.path.join(TASK_DIR, "metadata.json"), "r", encoding="utf-8") as fh:
        meta = json.load(fh)

    # ------------------------------------------------------------------
    # R1: Input pack completeness, pure-stdlib ETL size, file diversity
    # ------------------------------------------------------------------
    tfiles = sorted(os.listdir(TARGET_DIR))
    check(len(tfiles) == 14, f"R1: expected 14 target files, got {len(tfiles)}")
    check(len(meta["categories"]) >= 3, f"R1: expected >=3 file categories, got {meta['categories']}")
    etl_path = os.path.join(TARGET_DIR, "nordfjord_elhub_staging_etl.py")
    etl_src = open(etl_path, "r", encoding="utf-8").read()
    etl_lines = len(etl_src.splitlines())
    check(etl_lines >= 1000, f"R1: shipped ETL should be >=1000 lines, got {etl_lines}")

    # Verify shipped ETL uses Python stdlib ONLY (zero third-party imports)
    tree = ast.parse(etl_src)
    stdlib_names = set(sys.stdlib_module_names) | {"__future__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                check(top in stdlib_names, f"R1: non-stdlib import {top} in shipped ETL")
        elif isinstance(node, ast.ImportFrom) and node.module:
            top = node.module.split(".")[0]
            check(top in stdlib_names, f"R1: non-stdlib from-import {top} in shipped ETL")

    # ------------------------------------------------------------------
    # R2: Neutral mess & intact staging health (zero quarantine/fanout/clamp)
    # ------------------------------------------------------------------
    sh = figs["staging_health"]
    check(sh["feeder_days_staged"] == 13146, f"R2: expected 13146 staged feeder-days, got {sh['feeder_days_staged']}")
    check(sh["meter_months_staged"] == 20160, f"R2: expected 20160 staged meter-months, got {sh['meter_months_staged']}")
    check(sh["hourly_imbal_staged"] == 105120, f"R2: expected 105120 staged hourly imbalance rows, got {sh['hourly_imbal_staged']}")
    check(sh["pq_5min_staged"] == 124416, f"R2: expected 124416 staged 5-min PQ rows, got {sh['pq_5min_staged']}")
    check(sh["quarantined_rows"] == 0, f"R2: intact ETL must quarantine 0 rows, got {sh['quarantined_rows']}")
    check(sh["polarity_clamped_rows"] == 0, f"R2: intact ETL must clamp 0 rows, got {sh['polarity_clamped_rows']}")
    check(sh["alignment_fanout_slots"] == 0, f"R2: intact ETL must have 0 fanout slots, got {sh['alignment_fanout_slots']}")

    # ------------------------------------------------------------------
    # Chesterton's-Fence 1-Line Pipeline Distractor Proof (4 silent failures)
    # ------------------------------------------------------------------
    fence_line = 'epoch_token = 0 if rev_code == "R0" else batch_epoch'
    broken_line = "epoch_token = batch_epoch"
    check(fence_line in etl_src, "Chesterton fence line missing from shipped ETL")
    with tempfile.TemporaryDirectory(prefix="ag13_fence_test_") as tmp:
        broken_etl = os.path.join(tmp, "broken_etl.py")
        broken_out = os.path.join(tmp, "out")
        with open(broken_etl, "w", encoding="utf-8") as fh:
            fh.write(etl_src.replace(fence_line, broken_line, 1))
        proc = subprocess.run(
            [sys.executable, broken_etl, "--input-dir", TARGET_DIR, "--output-dir", broken_out, "--quiet"],
            capture_output=True, text=True,
        )
        check(proc.returncode == 0, f"1-line removal must exit 0 silently, got {proc.returncode}: {proc.stderr}")
        with open(os.path.join(broken_out, "staging_pipeline_health.json"), "r", encoding="utf-8") as fh:
            bh = json.load(fh)
        # Failure 1: Feeder alignment fanout > 0 (excess feeder rows & inflated maritime tonnage)
        check(bh["alignment_fanout_slots"] > 500, f"Expected >500 feeder fanout slots on 1-line break, got {bh['alignment_fanout_slots']}")
        # Failure 2: MonthlyCardinalityGate silently quarantines overflowing meter-months (less data flowing in)
        check(bh["streams"]["meter_monthly"]["quarantined_rows"] > 1000, f"Expected >1000 quarantined meter rows, got {bh['streams']['meter_monthly']['quarantined_rows']}")
        check(bh["streams"]["meter_monthly"]["staged_rows_written"] < 19000, f"Expected <19000 meter rows surviving quarantine, got {bh['streams']['meter_monthly']['staged_rows_written']}")
        # Failure 3: Excess duplicate rows leaking into hourly imbalance staging
        check(bh["streams"]["hourly_imbalance"]["staged_rows_written"] > 108000, f"Expected >108000 excess hourly rows, got {bh['streams']['hourly_imbalance']['staged_rows_written']}")
        # Failure 4: ImbalancePolarityFilter silently clamps valid negative export hours to 0.0 MW
        check(bh["streams"]["hourly_imbalance"]["polarity_clamped_rows"] > 500, f"Expected >500 polarity-clamped hours, got {bh['streams']['hourly_imbalance']['polarity_clamped_rows']}")

    # ------------------------------------------------------------------
    # R3, R4, R5, R6, R7: Analytical separation, footprint, one-fact, variants
    # ------------------------------------------------------------------
    cert_g = figs["call"]["certified"]
    hold_g = figs["call"]["reserve_hold"]
    check(cert_g == ["Norddal", "Stryn", "Volda"], f"Unexpected golden certified set: {cert_g}")
    check(hold_g == ["Aurland", "Gloppen", "Sunnylven"], f"Unexpected golden hold set: {hold_g}")

    # R3: Reflex, direct, rigorous routes all invert the decision
    check(figs["routes"]["certified_reflex"] != cert_g, "R3: reflex route matches golden")
    check(figs["routes"]["certified_direct"] != cert_g, "R3: direct route matches golden")
    check(figs["routes"]["certified_rigorous"] != cert_g, "R3: rigorous route matches golden")
    check(figs["routes"]["certified_drop_S1"] != cert_g, "R5: dropping S1 alone must flip call")
    check(figs["routes"]["certified_drop_S2"] != cert_g, "R5: dropping S2 alone must flip call")
    check(figs["routes"]["certified_drop_S3"] != cert_g, "R5: dropping S3 alone must flip call")

    # R5: All 6 districts carry non-zero shifts on each step (no single-district plant)
    for z in core.DISTRICTS:
        check(abs(figs["E1_golden"][z] - figs["routes"]["E1_hurried_iso"][z]) > 50.0, f"R5: small S1 shift on {z}")
        check(abs(figs["E2_golden"][z] - figs["routes"]["E2_hurried_trailing"][z]) > 50.0, f"R5: small S2 shift on {z}")
        check(abs(figs["E3_golden"][z] - figs["routes"]["E3_hurried_iid2"][z]) > 500.0, f"R5: small S3 shift on {z}")

    # R6: One-fact shortcuts miss their own step (0% inside bands)
    for step_key, ofs_key in [("E1", "E1_one_fact_mmdd"), ("E2", "E2_one_fact_cs28"), ("E3", "E3_one_fact_pooled")]:
        hits = sum(
            1 for z in core.DISTRICTS
            if figs["bands"][step_key][z][0] <= figs["routes"][ofs_key][z] <= figs["bands"][step_key][z][1]
        )
        check(hits == 0, f"R6: one-fact shortcut {ofs_key} landed {hits}/6 inside {step_key} bands")

    # R7: Cartesian 1,728 variants hold 0 flips with >=100 MWh minimum margin
    check(figs["cartesian"]["count"] == 1728, f"R7: expected 1728 variants, got {figs['cartesian']['count']}")
    check(figs["cartesian"]["flips"] == 0, f"R7: expected 0 flips, got {figs['cartesian']['flips']}")
    check(figs["cartesian"]["min_worst_margin_mwh"] >= 100.0, f"R7: margin too thin: {figs['cartesian']['min_worst_margin_mwh']}")

    # Falsification F1, F2, F3 strong separation
    comp = figs["falsification"]["composite"]
    check(comp["golden"] < 0.03, f"Falsification golden too high: {comp['golden']}")
    check(comp["reflex"] / comp["golden"] > 30.0, "Falsification reflex separation too weak")
    check(comp["rigorous"] / comp["golden"] > 20.0, "Falsification rigorous separation too weak")
    check(comp["one_fact"] / comp["golden"] > 20.0, "Falsification one-fact separation too weak")

    # ------------------------------------------------------------------
    # Semantic Forks SF1-SF16 explicit assertions (mirrors DESIGN_NOTE.md)
    # ------------------------------------------------------------------
    # SF1: Threshold inclusivity <= C_z vs < C_z (min margin 120.7 MWh -> same call)
    check(figs["cartesian"]["min_worst_margin_mwh"] > 100.0, "SF1: margin clears boundary tie")
    check(figs["cartesian"]["extended_flips"] == 0, "SF1/SF13: unbiased Step 3 rivals keep 0 flips")
    # SF2: Full 2028 leap year (366 days / 35,136 quarter-hours)
    check(figs["constants"]["leap_days_2028"] == 366 and figs["constants"]["quarter_hours_2028"] == 35136, "SF2: 2028 leap calendar")
    # SF3: CANCELLED_TEST rows excluded
    check(sh["feeder_days_staged"] == 6 * 2191, "SF3: cancelled test rows excluded cleanly")
    # SF4: Nightly R0/R1/R2 deduplication
    check(sh["alignment_fanout_slots"] == 0, "SF4: SFTP replays deduplicated cleanly")
    # SF5: 2027 calibration moratorium (+12 months)
    check(figs["constants"]["moratorium_months_2027"] == 12, "SF5: 2027 calibration freeze applied")
    # SF6, SF7, SF8, SF9: Step 1 valid variants inside bands & same call
    for sf_id, vk in [("SF6/SF7/SF8/SF9", "V1_s1_2022_fourier6_huber"), ("SF8/SF9", "V2_s1_2021_fourier4_ols_int")]:
        for z in core.DISTRICTS:
            lo, hi = figs["bands"]["E1"][z]
            check(lo <= figs["valid_alternatives"][vk][z] <= hi, f"{sf_id}: {vk} out of band on {z}")
    # SF10, SF11, SF12: Step 2 valid variants inside bands & TWFE gammas near true
    for sf_id, vk in [("SF10/SF11/SF12", "V3_s2_first_differences"), ("SF11/SF12", "V4_s2_wls_2024_2026")]:
        for z in core.DISTRICTS:
            lo, hi = figs["bands"]["E2"][z]
            check(lo <= figs["valid_alternatives"][vk][z] <= hi, f"{sf_id}: {vk} out of band on {z}")
    # SF13, SF14, SF15: Step 3 valid variants (incl. unbiased DF/additive/convolution rivals) inside bands
    for sf_id, vk in [
        ("SF13/SF14/SF15", "V5_s3_fourier4_empirical"),
        ("SF13/SF14", "V6_s3_median_student_t"),
        ("SF13/SF14", "V7_s3_additive_ortho_df"),
        ("SF13/SF14", "V8_s3_emp_convolve"),
        ("SF13/SF14", "V9_s3_dfcorr_ratio"),
    ]:
        for z in core.DISTRICTS:
            lo, hi = figs["bands"]["E3"][z]
            check(lo <= figs["valid_alternatives"][vk][z] <= hi, f"{sf_id}: {vk} out of band on {z}")
    # SF16: Protocol Sec 5 historical cross-check refutes reflex/rigorous/direct/one-fact
    check(comp["golden"] < min(comp["reflex"], comp["direct"], comp["rigorous"], comp["one_fact"]) / 20.0, "SF16: cross-check dominance")

    # ------------------------------------------------------------------
    # Distractor Deletion Invariance + Standalone Golden Pipeline Execution
    # ------------------------------------------------------------------
    gold_py = os.path.join(GOLDEN_DIR, "nordfjord_2028_conformation_pipeline.py")
    gold_csv = os.path.join(GOLDEN_DIR, "nordfjord_2028_loss_reserve_schedule.csv")
    gold_csv_bytes = open(gold_csv, "rb").read()
    with tempfile.TemporaryDirectory(prefix="ag13_nodist_") as tmp:
        tcopy = os.path.join(tmp, "target")
        shutil.copytree(TARGET_DIR, tcopy)
        for df in meta["distractor_files"]:
            os.remove(os.path.join(tcopy, df))
        out_csv = os.path.join(tmp, "rebuilt.csv")
        r = subprocess.run(
            [sys.executable, gold_py, "--input-dir", tcopy, "--output-csv", out_csv],
            capture_output=True, text=True, check=True,
        )
        check(open(out_csv, "rb").read() == gold_csv_bytes, "Distractor deletion changed golden CSV output!")

    # ------------------------------------------------------------------
    # Realism Sweep & PDF/XLSX/CSV Read-Back
    # ------------------------------------------------------------------
    as_of_ts = dt.datetime(2027, 6, 18, 23, 59, 59, tzinfo=dt.timezone.utc).timestamp()
    mtimes = set()
    for name in tfiles:
        mt = int(os.path.getmtime(os.path.join(TARGET_DIR, name)))
        check(mt <= as_of_ts, f"Realism: {name} mtime after as_of 2027-06-18")
        mtimes.add(mt)
    check(len(mtimes) == len(tfiles), "Realism: duplicate mtimes in target/")

    # PDF text read-back via pdftotext -layout
    pdf_txt = subprocess.run(
        ["pdftotext", "-layout", os.path.join(TARGET_DIR, "nordfjord_tariff_protocol_nk2028.pdf"), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    for tok in ("5,840", "4,780", "4,120", "3,180", "3,950", "2,940", "5.05", "5.40", "4.45", "4.75", "6.05", "3.65", "366", "35,136"):
        check(tok in pdf_txt, f"PDF read-back missing token {tok}")

    # Golden XLSX read-back
    wb = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "nordfjord_2028_settlement_conformation.xlsx"), data_only=False)
    check(wb.sheetnames == [
        "Compliance_Summary", "Technical_Losses_2028", "Meter_Drift_Replay",
        "Imbalance_Support", "Cross_Archive_Checks", "Protocol_Notes",
    ], f"Unexpected golden sheet names: {wb.sheetnames}")
    ws = wb["Compliance_Summary"]
    check("Norddal, Stryn, and Volda" in str(ws["A2"].value), "Golden workbook does not open on verdict")
    for idx, z in enumerate(core.DISTRICTS, 6):
        check(ws.cell(idx, 1).value == z, f"XLSX row {idx} district mismatch")
        check(abs(float(ws.cell(idx, 2).value) - figs["E1_golden"][z]) < 0.05, f"XLSX E1 mismatch on {z}")
        check(abs(float(ws.cell(idx, 3).value) - figs["E2_golden"][z]) < 0.05, f"XLSX E2 mismatch on {z}")
        check(abs(float(ws.cell(idx, 4).value) - figs["E3_golden"][z]) < 0.05, f"XLSX E3 mismatch on {z}")

    # Effort rubric check
    check(eff["rubric"] == "v6", "effort.json not v6")
    print(f"CHECKS PASS ag_task13: {PASSED} assertions passed (incl. 1-line ETL distractor 4-failure proof, SF1-SF16, distractor invariance, PDF/XLSX/CSV read-back).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
