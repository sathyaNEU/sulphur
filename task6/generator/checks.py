#!/usr/bin/env python3
"""task6/generator/checks.py -- Architecture 21 comprehensive pack, deliverable, bar-block (R1-R7),
semantic-fork (SF1-SF8), strict oracle-vs-golden accuracy gate, standalone Python pipeline execution,
distractor-deletion invariance, and LibreOffice Calc zero-formula-error audit.
"""
import csv
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import openpyxl
from docx import Document
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402
import world as WD   # noqa: E402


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

    # Large CSV/TSV size check (2 large CSVs > 2 MB each + large TSV > 2 MB)
    s1_sz = os.path.getsize(os.path.join(target_dir, WD.FILES["s1_train_csv"]))
    s2_sz = os.path.getsize(os.path.join(target_dir, WD.FILES["s2_train_csv"]))
    s3_sz = os.path.getsize(os.path.join(target_dir, WD.FILES["s3_train_tsv"]))
    ck.check(s1_sz > 2_000_000, f"s1_train_csv too small: {s1_sz}")
    ck.check(s2_sz > 2_000_000, f"s2_train_csv too small: {s2_sz}")
    ck.check(s3_sz > 2_000_000, f"s3_train_tsv too small: {s3_sz}")

    # 2. Governing PDF & DOCX check (exact 2 pages, pure WHAT, zero method leaks)
    pdf_path = os.path.join(target_dir, WD.FILES["spec_pdf"])
    reader = PdfReader(pdf_path)
    ck.check(len(reader.pages) == 2, f"Expected 2-page PDF, got {len(reader.pages)}")
    pdf_txt = "\n".join(p.extract_text() or "" for p in reader.pages)
    for must_have in ("MRGC-2027", "4.50", "1.80", "38.0", "40.0", "RATIFIED_2027", "PROVISIONAL_OCT2026",
                      "Core-Sorting", "Cold-Chain", "Peak-Automated", "160,000", "195,000", "172,000"):
        ck.check(must_have in pdf_txt, f"PDF missing required pin: {must_have}")

    docx_doc = Document(os.path.join(target_dir, WD.FILES["memo_docx"]))
    docx_txt = "\n".join(p.text for p in docx_doc.paragraphs)
    for tbl in docx_doc.tables:
        for row in tbl.rows:
            docx_txt += "\n" + " ".join(c.text for c in row.cells)

    forbidden_terms = (
        "invariant causal", "anti-causal", "front-door", "front door", "Pearl",
        "mediator", "mediation", "proximal", "negative control", "negative-control",
        "bridge function", "2SLS", "instrument", "unobserved confounder",
        "spurious", "orthogonalization", "DML", "ICP", "IRM", "Robinson",
        "Gauss-Hermite", "back-door", "collider",
    )
    for forbidden in forbidden_terms:
        ck.check(re.search(rf"\b{re.escape(forbidden)}\b", pdf_txt, re.I) is None,
                 f"PDF leaked forbidden term: {forbidden}")
        ck.check(re.search(rf"\b{re.escape(forbidden)}\b", docx_txt, re.I) is None,
                 f"DOCX leaked forbidden term: {forbidden}")

    # 3. SQLite calibration register & exact firmware v1 conformation check
    con = sqlite3.connect(os.path.join(target_dir, WD.FILES["cal_sqlite"]))
    n_gains = con.execute("SELECT COUNT(*) FROM sensor_gains").fetchone()[0]
    n_hubs = con.execute("SELECT COUNT(*) FROM hub_registry").fetchone()[0]
    con.close()
    ck.check(n_gains == 16, f"Expected 16 sensor_gains rows, got {n_gains}")
    ck.check(n_hubs == 6, f"Expected 6 hub_registry rows, got {n_hubs}")
    ck.check(C["archive_counts"]["s1_v1_conformed_rows"] > 6000, "Too few v1 rows conformed")

    # 4. Data integrity checks (Step 2 train/target mediator schema; Step 3 TSV/JSON schema; dates <= AS_OF; zero NaN)
    with open(os.path.join(target_dir, WD.FILES["s2_train_csv"]), encoding="utf-8") as f:
        rdr2 = csv.DictReader(f)
        ck.check("belt_speed_index" in rdr2.fieldnames, "s2_train_csv missing belt_speed_index")
        n_s2_tr = 0
        bad_s2_date = 0
        bad_s2_val = 0
        for row in rdr2:
            n_s2_tr += 1
            if row["dispatch_date"] > WD.AS_OF:
                bad_s2_date += 1
            if not math.isfinite(float(row["belt_speed_index"])) or not math.isfinite(float(row["unit_cost_eur"])):
                bad_s2_val += 1
    ck.check(n_s2_tr == 20000, f"Expected 20,000 s2_train rows, got {n_s2_tr}")
    ck.check(bad_s2_date == 0 and bad_s2_val == 0, f"s2_train date/value errors: {bad_s2_date}/{bad_s2_val}")

    with open(os.path.join(target_dir, WD.FILES["s2_target_csv"]), encoding="utf-8") as f:
        rdr2t = csv.DictReader(f)
        ck.check("belt_speed_index" not in rdr2t.fieldnames, "s2_target_csv must NOT include belt_speed_index")
        n_s2_te = sum(1 for _ in rdr2t)
    ck.check(n_s2_te == 4500, f"Expected 4,500 s2_target rows, got {n_s2_te}")

    with open(os.path.join(target_dir, WD.FILES["s3_train_tsv"]), encoding="utf-8") as f:
        rdr3 = csv.DictReader(f, delimiter="\t")
        ck.check("feeder_queue_index" in rdr3.fieldnames and "manual_bay_load_index" in rdr3.fieldnames,
                 "s3_train_tsv missing proxy meter columns")
        n_tsv = 0
        bad_s3_date = 0
        bad_s3_val = 0
        for row in rdr3:
            n_tsv += 1
            if row["window_date"] > WD.AS_OF:
                bad_s3_date += 1
            for col in ("feeder_queue_index", "manual_bay_load_index", "bypass_ratio", "escalation_severity_pts"):
                if not math.isfinite(float(row[col])):
                    bad_s3_val += 1
    ck.check(n_tsv == 24000, f"Expected 24,000 s3_train_tsv rows, got {n_tsv}")
    ck.check(bad_s3_date == 0 and bad_s3_val == 0, f"s3_train_tsv date/value errors: {bad_s3_date}/{bad_s3_val}")

    with open(os.path.join(target_dir, WD.FILES["s3_target_json"]), encoding="utf-8") as f:
        doc3 = json.load(f)
    ck.check(len(doc3["windows"]) == 4500, f"Expected 4,500 s3_target windows, got {len(doc3['windows'])}")
    ck.check(all("feeder_queue_index" not in w and "manual_bay_load_index" not in w for w in doc3["windows"][:10]),
             "s3_target_json must NOT contain proxy meters")
    mod_counts = {m: sum(1 for w in doc3["windows"] if w["release_module"] == m) for m in WD.MODULES}
    ck.check(all(v == 1500 for v in mod_counts.values()), f"s3_target_json module counts off: {mod_counts}")

    # 5. Core numerical / structural checks (R1-R7 + SF1-SF8 + strict oracle-vs-golden gate)
    s1, s2, s3, comb = C["step1"], C["step2"], C["step3"], C["combine"]
    ck.check(comb["golden_deploy"] == ["Cold-Chain"], f"Wrong golden deploy set: {comb['golden_deploy']}")
    ck.check(comb["cartesian_count"] == 1728, f"Expected 1,728 Cartesian crosses, got {comb['cartesian_count']}")
    ck.check(comb["cartesian_flips"] == 0, f"Cartesian flips detected: {comb['cartesian_flips']}")
    ck.check(s1["loeo_ratio"] > 3.5, f"ERM LOHO dominance too weak: {s1['loeo_ratio']}")
    ck.check(s1["anova_F_inv"] < 2.5 and s1["anova_F_erm"] > 100.0, "S1 ANOVA separation weak")
    ck.check(s2["direct_cv5_r2"] > 0.70, f"S2 Direct 5f-CV R^2 too low: {s2['direct_cv5_r2']}")
    ck.check(s2["t_A_given_M"] > 50.0 and s2["t_M"] < -50.0, "S2 Front-Door confounding/mediation signal weak")
    ck.check(s2["direct_linear_slope_a"] > 0.0 and s2["beta_M"] < -10.0, "S2 sign reversal absent")
    ck.check(s3["f_stage1"] > 1000.0, f"S3 Proximal Stage-1 F too weak: {s3['f_stage1']}")
    ck.check(s3["cv5_all_r2"] > s3["cv5_xa_r2"] + 0.08, "S3 CV inversion too weak")
    ck.check(s3["t_z_given_w"] > 40.0 and s3["t_z_prox"] < 2.5, "S3 proximal falsification signal off")

    # Strict Oracle-vs-Golden accuracy gate (prevents any Arch 20-style MLP smoothing bias!)
    W_oracle = CORE.generate_world(WD.SEED)
    for m in WD.MODULES:
        pt = W_oracle["S1"]["te"][m]["p_true"]
        ct = W_oracle["S2"]["te"][m]["c_true"]
        qt = W_oracle["S3"]["te"][m]["q_true"]
        rt = (WD.VOLUMES[m] / 1e6) * pt * ct * (1.0 + WD.ALPHA_CASC * qt)
        ck.check(abs(s1["golden_p_surge"][m] - pt) < 0.006, f"Oracle drift S1 {m}: {s1['golden_p_surge'][m]:.4f} vs {pt:.4f}")
        ck.check(abs(s2["golden_c_ctrl"][m] - ct) < 0.80, f"Oracle drift S2 {m}: {s2['golden_c_ctrl'][m]:.2f} vs {ct:.2f}")
        ck.check(abs(s3["golden_q_esc"][m] - qt) < 0.010, f"Oracle drift S3 {m}: {s3['golden_q_esc'][m]:.4f} vs {qt:.4f}")
        ck.check(abs(comb["golden_R_m"][m] - rt) < 0.08, f"Oracle drift R_m {m}: {comb['golden_R_m'][m]:.3f} vs {rt:.3f}")

    # Every single-stump and composite wrong route flips the call!
    for key in ("S1_lost", "S2_lost", "S3_lost", "S1_S2_lost", "S1_S3_lost", "S2_S3_lost",
                "reflex_all_lost", "rigorous_standard_ml", "one_fact_lin_inv",
                "one_fact_naive2s", "one_fact_proxy_xaw", "s2_dml_route", "s3_2sls_iv_route"):
        ck.check(comb["routes_deploy"][key] != comb["golden_deploy"], f"Route {key} landed golden call!")

    # Margin vs valid half-spread >= 5.0x and worst-case Cartesian clearance >= EUR 0.50M on every module
    for m in WD.MODULES:
        margin = abs(4.50 - comb["golden_R_m"][m])
        hspread = 0.5 * (comb["cartesian_max_R_m"][m] - comb["cartesian_min_R_m"][m])
        worst_clear = (4.50 - comb["cartesian_max_R_m"][m]) if m in comb["golden_deploy"] else (comb["cartesian_min_R_m"][m] - 4.50)
        ck.check(margin / hspread >= 5.0 and worst_clear >= 0.50,
                 f"Module {m} margin/half-spread or clearance too thin: {margin/hspread:.2f}x, clear {worst_clear:.3f}M")

    # SF1-SF8 semantic forks
    ck.check(comb["sf1_provisional_R_m"]["Cold-Chain"] != comb["golden_R_m"]["Cold-Chain"], "SF1 provisional identical")
    ck.check(abs(s1["shortcuts"]["uncal_p"]["Core-Sorting"] - s1["golden_p_surge"]["Core-Sorting"]) > 5e-4, "SF2 uncal no effect")
    ck.check(abs(s1["shortcuts"]["plugin_mean_gt38_p"]["Cold-Chain"] - s1["golden_p_surge"]["Cold-Chain"]) > 0.02, "SF3 plugin close")
    ck.check(len(s1["valid_variants"]) == 12, f"SF4 expected 12 Step 1 valid variants, got {len(s1['valid_variants'])}")
    ck.check(len(s2["valid_variants"]) == 12, f"SF5 expected 12 Step 2 valid variants, got {len(s2['valid_variants'])}")
    ck.check(len(s3["valid_variants"]) == 12, f"SF6 expected 12 Step 3 valid variants, got {len(s3['valid_variants'])}")
    rounded_deploy = [m for m in WD.MODULES if round(comb["golden_R_m"][m], 2) < 4.50]
    ck.check(rounded_deploy == comb["golden_deploy"], f"SF7 rounding flipped call: {rounded_deploy}")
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
        r = subprocess.run([sys.executable, "-I", py_path, "--data-dir", clean_dir, "--out-csv", out_csv],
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
            ck.check(n_formulas >= 35, f"Too few live Excel formulas: {n_formulas}")
            ck.check(len(err_cells) == 0, f"Formula errors after LibreOffice Calc recalc: {err_cells[:8]}")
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
