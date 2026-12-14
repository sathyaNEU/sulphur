#!/usr/bin/env python3
"""task6/generator/checks.py -- Architecture 20 comprehensive pack, deliverable, bar-block (R1-R7),
semantic-fork (SF1-SF8), standalone Python pipeline execution, distractor-deletion invariance,
and LibreOffice Calc zero-formula-error audit.
"""
import csv
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import results as RES  # noqa: E402
import world as WD     # noqa: E402


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def check(self, cond, msg):
        if cond:
            self.passed += 1
        else:
            self.failed.append(msg)
            print(f"FAIL: {msg}")

    def summary(self):
        print(f"checks.py summary: {self.passed} PASS, {len(self.failed)} FAIL")
        if self.failed:
            sys.exit(1)


def main():
    ck = Checker()
    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        C = json.load(f)

    # 1. File inventory & R1-R7 bar block
    actual_files = sorted(os.listdir(target_dir))
    expected_files = sorted(WD.FILES.values())
    ck.check(actual_files == expected_files, f"target/ files mismatch: {actual_files} vs {expected_files}")
    ck.check(len(actual_files) == 12, f"Expected 12 target files, got {len(actual_files)}")
    ck.check(len(WD.DISTRACTOR_FILES) >= 2, "Need >= 2 unlabelled distractors")
    for fn in WD.DISTRACTOR_FILES:
        ck.check(os.path.exists(os.path.join(target_dir, fn)), f"Missing distractor {fn}")

    # Large CSV check (2 large CSVs > 1 MB each)
    s1_sz = os.path.getsize(os.path.join(target_dir, WD.FILES["s1_train_csv"]))
    s2_sz = os.path.getsize(os.path.join(target_dir, WD.FILES["s2_train_csv"]))
    ck.check(s1_sz > 2_000_000, f"s1_train_csv too small: {s1_sz}")
    ck.check(s2_sz > 2_000_000, f"s2_train_csv too small: {s2_sz}")

    # 2. Governing PDF check (exact 2 pages, pure WHAT, zero method leaks)
    pdf_path = os.path.join(target_dir, WD.FILES["spec_pdf"])
    reader = PdfReader(pdf_path)
    ck.check(len(reader.pages) == 2, f"Expected 2-page PDF, got {len(reader.pages)}")
    pdf_txt = "\n".join(p.extract_text() or "" for p in reader.pages)
    for must_have in ("MRGC-2027", "4.50", "1.80", "38.0", "40.0", "RATIFIED_2027", "PROVISIONAL_OCT2026",
                      "Core-Sorting", "Cold-Chain", "Peak-Automated", "190,000", "215,000", "220,000"):
        ck.check(must_have in pdf_txt, f"PDF missing required pin: {must_have}")
    for forbidden in ("invariant causal", "anti-causal", "regularization-induced", "post-double-selection",
                      "Robinson", "Chapman-Kolmogorov", "Kramers", "bistable", "saddle-node", "Monte Carlo",
                      "spurious", "orthogonalization", "DML", "ICP", "IRM", "EKF"):
        ck.check(re.search(rf"\b{re.escape(forbidden)}\b", pdf_txt, re.I) is None,
                 f"PDF leaked forbidden term: {forbidden}")

    # 3. SQLite calibration register & exact firmware v1 conformation check
    con = sqlite3.connect(os.path.join(target_dir, WD.FILES["cal_sqlite"]))
    n_gains = con.execute("SELECT COUNT(*) FROM sensor_gains").fetchone()[0]
    n_hubs = con.execute("SELECT COUNT(*) FROM hub_registry").fetchone()[0]
    con.close()
    ck.check(n_gains == 16, f"Expected 16 sensor_gains rows, got {n_gains}")
    ck.check(n_hubs == 6, f"Expected 6 hub_registry rows, got {n_hubs}")
    ck.check(C["archive_counts"]["s1_v1_conformed_rows"] > 6000, "Too few v1 rows conformed")

    # 4. Data integrity & continuity checks (TSV state continuity, no NaN, dates <= 2026-12-31)
    with open(os.path.join(target_dir, WD.FILES["s3_train_tsv"]), encoding="utf-8") as f:
        rdr = csv.DictReader(f, delimiter="\t")
        prev_by_run = {}
        n_tsv = 0
        max_cont_err = 0.0
        for row in rdr:
            n_tsv += 1
            ck.check(row["run_date"] <= WD.AS_OF, f"TSV date past as_of: {row['run_date']}")
            rid = row["run_id"]
            t = int(row["hour_t"])
            y0 = float(row["backlog_index_t"])
            y1 = float(row["backlog_index_next"])
            if rid in prev_by_run:
                max_cont_err = max(max_cont_err, abs(y0 - prev_by_run[rid]))
            prev_by_run[rid] = y1
    ck.check(n_tsv == 30000, f"Expected 30,000 TSV rows, got {n_tsv}")
    ck.check(max_cont_err < 1e-6, f"TSV state continuity broken: max diff {max_cont_err}")

    # 5. Core numerical / structural checks (R1-R7 + SF1-SF8)
    s1, s2, s3, comb = C["step1"], C["step2"], C["step3"], C["combine"]
    ck.check(comb["golden_deploy"] == ["Cold-Chain"], f"Wrong golden deploy set: {comb['golden_deploy']}")
    ck.check(comb["cartesian_count"] >= 1728, f"Cartesian count too low: {comb['cartesian_count']}")
    ck.check(comb["cartesian_flips"] == 0, f"Cartesian flips detected: {comb['cartesian_flips']}")
    ck.check(s1["loeo_ratio"] > 3.5, f"ERM LOEO dominance too weak: {s1['loeo_ratio']}")
    ck.check(s1["anova_F_inv"] < 2.5 and s1["anova_F_erm"] > 100.0, "S1 ANOVA separation weak")
    ck.check(s2["propensity_r2"] > 0.90, f"S2 propensity R^2 too low: {s2['propensity_r2']}")
    ck.check(s2["tau_jridge"][0] > 0.0 and s2["tau_gold"][0] < -10.0, "S2 RIC sign flip absent")
    ck.check(s3["one_step_r2"] > 0.95, f"S3 1-step R^2 too low: {s3['one_step_r2']}")
    ck.check(all(v == 0.0 for v in s3["shortcuts"]["det_rollout_q"].values()), "S3 deterministic rollout escaped")
    ck.check(s3["golden_q_esc"]["Peak-Automated"] > 0.70, "S3 Peak-Automated escape too low")
    # Every single-stump loss flips the call!
    for key in ("S1_lost", "S2_lost", "S3_lost", "reflex_all_lost", "rigorous_standard_ml",
                "one_fact_lin_inv", "one_fact_lin_dml", "one_fact_ekf"):
        ck.check(comb["routes_deploy"][key] != comb["golden_deploy"], f"Route {key} landed golden call!")
    # Margin vs valid half-spread >= 1.8x and worst-case Cartesian clearance >= EUR 0.25M on every module
    for m in WD.MODULES:
        margin = abs(4.50 - comb["golden_R_m"][m])
        hspread = 0.5 * (comb["cartesian_max_R_m"][m] - comb["cartesian_min_R_m"][m])
        worst_clear = (4.50 - comb["cartesian_max_R_m"][m]) if m in comb["golden_deploy"] else (comb["cartesian_min_R_m"][m] - 4.50)
        ck.check(margin / hspread >= 1.8 and worst_clear >= 0.25,
                 f"Module {m} margin/half-spread or clearance too thin: {margin/hspread:.2f}x, clear {worst_clear:.3f}M")
    # SF1 provisional fork differs cleanly
    ck.check(comb["sf1_provisional_R_m"]["Cold-Chain"] != comb["golden_R_m"]["Cold-Chain"], "SF1 provisional identical")
    # SF2 uncalibrated v1 fork shifts Step 1
    ck.check(abs(s1["shortcuts"]["uncal_p"]["Core-Sorting"] - s1["golden_p_surge"]["Core-Sorting"]) > 5e-4, "SF2 uncal had no effect")
    # SF3 plugin mean>38 differs strongly from full predictive tail
    ck.check(abs(s1["shortcuts"]["plugin_mean_gt38_p"]["Cold-Chain"] - s1["golden_p_surge"]["Cold-Chain"]) > 0.02, "SF3 plugin close to tail")
    # SF4 Step 1 invariant model family convergence (all 13 valid variants inside band & same call)
    ck.check(len(s1["valid_variants"]) >= 12, f"SF4 too few Step 1 valid variants: {len(s1['valid_variants'])}")
    # SF5 Step 2 orthogonal DML family convergence (all 14 valid variants inside band & same call)
    ck.check(len(s2["valid_variants"]) >= 12, f"SF5 too few Step 2 valid variants: {len(s2['valid_variants'])}")
    # SF6 Step 3 stochastic rollout family convergence (all 13 valid variants inside band & same call)
    ck.check(len(s3["valid_variants"]) >= 12, f"SF6 too few Step 3 valid variants: {len(s3['valid_variants'])}")
    # SF7 rounding before threshold comparison gives identical call (min margin > 0.60M)
    rounded_deploy = [m for m in WD.MODULES if round(comb["golden_R_m"][m], 2) < 4.50]
    ck.check(rounded_deploy == comb["golden_deploy"], f"SF7 rounding flipped call: {rounded_deploy}")
    # SF8 distractor files excluded from R_m (verified below via distractor-deletion invariance)
    ck.check(len(WD.DISTRACTOR_FILES) == 2, "SF8 distractor count check")

    # 6. Distractor-deletion invariance test (copy target without distractors, run standalone pipeline!)
    tmp_dir = tempfile.mkdtemp(prefix="task6-checks-")
    try:
        clean_dir = os.path.join(tmp_dir, "no_distractors")
        os.makedirs(clean_dir)
        for fn in os.listdir(target_dir):
            if fn not in WD.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(target_dir, fn), os.path.join(clean_dir, fn))
        py_path = os.path.join(golden_dir, WD.GOLDEN_FILES["pipeline_py"])
        out_csv = os.path.join(tmp_dir, "pred_no_dist.csv")
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        r = subprocess.run([sys.executable, py_path, "--data-dir", clean_dir, "--out-csv", out_csv],
                           capture_output=True, text=True, env=env, timeout=180)
        ck.check(r.returncode == 0, f"Standalone pipeline failed without distractors: {r.stderr}")
        if r.returncode == 0:
            gold_csv_bytes = open(os.path.join(golden_dir, WD.GOLDEN_FILES["predictions_csv"]), "rb").read()
            nodist_bytes = open(out_csv, "rb").read()
            ck.check(gold_csv_bytes == nodist_bytes, "Pipeline output changed when distractors were deleted!")

        # 7. LibreOffice Calc formula recalculation check on golden workbook (isolated profile!)
        xlsx_src = os.path.join(golden_dir, WD.GOLDEN_FILES["audit_xlsx"])
        lo_out = os.path.join(tmp_dir, "lo_recalc")
        os.makedirs(lo_out)
        prof = "file://" + os.path.join(tmp_dir, "lo_profile")
        r_lo = subprocess.run(
            ["soffice", f"-env:UserInstallation={prof}", "--headless", "--convert-to", "xlsx", "--outdir", lo_out, xlsx_src],
            capture_output=True, text=True, timeout=120,
        )
        ck.check(r_lo.returncode == 0, f"LibreOffice Calc conversion failed: {r_lo.stderr}")
        recalc_path = os.path.join(lo_out, WD.GOLDEN_FILES["audit_xlsx"])
        if os.path.exists(recalc_path):
            wb_val = openpyxl.load_workbook(recalc_path, data_only=True)
            wb_frm = openpyxl.load_workbook(xlsx_src, data_only=False)
            n_formulas = 0
            err_cells = []
            for sname in wb_val.sheetnames:
                ws_v = wb_val[sname]
                ws_f = wb_frm[sname]
                for row in ws_f.iter_rows():
                    for cell in row:
                        if isinstance(cell.value, str) and cell.value.startswith("="):
                            n_formulas += 1
                            val = ws_v[cell.coordinate].value
                            if val is None or (isinstance(val, str) and val.startswith("#")):
                                err_cells.append(f"{sname}!{cell.coordinate}={val!r}")
            ck.check(n_formulas >= 60, f"Too few live Excel formulas: {n_formulas}")
            ck.check(len(err_cells) == 0, f"Formula errors after LibreOffice Calc recalc: {err_cells[:8]}")
            # Verify recalculated Release Decision R_m and calls match cache!
            ws_dec = wb_val["Release Decision"]
            for idx_m, m in enumerate(WD.MODULES):
                rr = 12 + idx_m
                val_r = float(ws_dec.cell(rr, 11).value)
                val_c = str(ws_dec.cell(rr, 13).value)
                exp_c = "Deploy" if m in comb["golden_deploy"] else "Hold"
                ck.check(abs(val_r - comb["golden_R_m"][m]) < 1e-4, f"XLSX {m} R_m mismatch: {val_r} vs {comb['golden_R_m'][m]}")
                ck.check(val_c == exp_c, f"XLSX {m} call mismatch: {val_c} vs {exp_c}")
            wb_val.close()
            wb_frm.close()

        # 8. Header newline & ASCII cleanliness check on golden XLSX + submission.md
        wb_chk = openpyxl.load_workbook(xlsx_src, data_only=False)
        for sname in wb_chk.sheetnames:
            ws = wb_chk[sname]
            for row in ws.iter_rows(max_row=25):
                for cell in row:
                    if isinstance(cell.value, str):
                        ck.check("\n" not in cell.value, f"Newline in XLSX cell {sname}!{cell.coordinate}")
                        ck.check("\u2014" not in cell.value and "\u2013" not in cell.value, f"Unicode dash in {sname}!{cell.coordinate}")
        wb_chk.close()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    ck.check("\u2014" not in sub_txt and "\u2013" not in sub_txt, "Unicode dash in submission.md")

    ck.summary()


if __name__ == "__main__":
    main()
