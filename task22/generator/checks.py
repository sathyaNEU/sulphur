#!/usr/bin/env python3
"""
task22/generator/checks.py
==========================
End-to-end verification suite (IG1-IG5, bar block R1-R7, SF1-SF16, distractor
deletion invariance, realism & H37 ID non-monotonicity, PDF readback, LibreOffice
Calc formula evaluation with zero errors, CSV/XLSX/submission parity, and zero
em dashes across the build).
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402

DISTRICTS = ["Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"]
CSV_NAME = "pohjanmaa_2028_overhaul_schedule.csv"
XLSX_NAME = "pohjanmaa_2028_asset_risk_workbook.xlsx"
PDF_NAME = "pohjanmaa_2028_overhaul_dispatch_directive.pdf"
ERR_TOKENS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")


def run_checks(task_dir=TASK_DIR):
    passed = 0
    failed = []

    def chk(name, cond, detail=""):
        nonlocal passed
        if cond:
            passed += 1
        else:
            failed.append((name, detail))
            print(f"FAIL [{name}]: {detail}")

    target_dir = os.path.join(task_dir, "target")
    golden_dir = os.path.join(task_dir, "golden")
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(task_dir, "metadata.json"), encoding="utf-8"))

    # 1. Input Gates IG1-IG5
    t_files = sorted(os.listdir(target_dir))
    chk("IG1_file_count", len(t_files) == 15, f"got {len(t_files)}")
    exts = {os.path.splitext(f)[1].lower() for f in t_files}
    chk("IG1_categories", exts == {".csv", ".pdf"}, f"exts={exts}")
    large_csvs = [f for f in t_files if f.endswith(".csv") and sum(1 for _ in open(os.path.join(target_dir, f))) > 20000]
    chk("IG2_large_messy_csvs", len(large_csvs) >= 2, f"large_csvs={large_csvs}")
    chk("IG3_distractors_present", all(f in t_files for f in meta["distractor_files"]), str(meta["distractor_files"]))
    chk("IG4_metadata_covers_all", set(meta["files"].keys()) == set(t_files), "metadata file set mismatch")
    for f, rec in meta["files"].items():
        chk(f"IG4_meta_{f}", all(rec.get(k) for k in ("covers", "pulled", "source", "license")), str(rec))

    # 2. Zero em dashes anywhere in authored files
    for rel in ("prompt.txt", "submission.md", "DESIGN_NOTE.md", "metadata.json"):
        txt = open(os.path.join(task_dir, rel), encoding="utf-8").read()
        chk(f"no_emdash_{rel}", "\u2014" not in txt, f"em dash in {rel}")

    # 3. Bar Block R1-R7 & Stump Factorial
    chk("R1_cartesian_zero_flips", fig["cartesian"]["flips"] == 0, f"flips={fig['cartesian']['flips']}")
    chk("R1_cartesian_margin", fig["cartesian"]["min_margin_mwh"] >= 20.0, f"margin={fig['cartesian']['min_margin_mwh']}")
    chk("R2_forcing_zero_flips", fig["forcing"]["flips"] == 0, f"flips={fig['forcing']['flips']}")
    stumps = [j for j in eff["factorial"]["judgments"] if j["kind"] == "stump"]
    chk("R3_four_stumps", len(stumps) == 4, f"n={len(stumps)}")
    drop_ans = [j["dropped"]["answer"] for j in stumps]
    chk("R4_all_drops_move_call", all(a != eff["factorial"]["golden_answer"] for a in drop_ans), str(drop_ans))
    chk("R4_distinct_drop_calls", len(set(drop_ans)) == 4, f"distinct={len(set(drop_ans))}")
    chk("R5_diag_composite_gold", fig["diagnostics"]["composite_err_golden"] <= 0.25, str(fig["diagnostics"]["composite_err_golden"]))
    chk("R5_diag_composite_rivals", fig["diagnostics"]["composite_err_raw"] >= 2.5 and fig["diagnostics"]["composite_err_rigorous"] >= 2.5, str(fig["diagnostics"]))
    # Verify Arch 9's exact pilot_inv_ols alone flips Oulu from Spring to Autumn
    chk("R6_s1_pilot_inv_flips_oulu", fig["totals"]["s1_pilot_inv_alone"]["Oulu"] < 620.0, str(fig["totals"]["s1_pilot_inv_alone"]["Oulu"]))

    # 3b. Semantic Fork Table assertions (SF1 through SF16)
    chk("SF1: additive_identity", all(abs(fig["schedule"][d]["total_mwh"] - (fig["step1_golden"][d] + fig["step2_golden"][d] + fig["step3_golden"][d] + fig["step4_golden"][d])) <= 0.03 for d in DISTRICTS), "additive mismatch")
    chk("SF2: threshold_inclusivity_same_call", fig["cartesian"]["min_margin_mwh"] >= 20.0, f"min_margin={fig['cartesian']['min_margin_mwh']}")
    chk("SF3: dedup_and_status_filter", fig["archive_audit"]["step1"]["xfmr_scada"]["raw"] > fig["archive_audit"]["step1"]["xfmr_scada"]["dedup"] > fig["archive_audit"]["step1"]["xfmr_scada"]["valid"], "layer1 counts")
    chk("SF4: dates_and_mrad_conversion", fig["step2_coefs"]["mrad_rows_converted"] > 5000, str(fig["step2_coefs"]["mrad_rows_converted"]))
    chk("SF5: non_reliability_excluded", fig["archive_audit"]["distractors"]["perimeter_patrol_rows"] == 540 and fig["archive_audit"]["distractors"]["winter_road_rows"] == 420, "distractor counts")
    chk("SF6: step1_stratified_decompression", abs(fig["diagnostics"]["f1_golden"] - fig["diagnostics"]["f1_obs"]) < 0.03 and fig["diagnostics"]["f1_pilot_inv_ols"] < 0.16, str(fig["diagnostics"]))
    chk("SF7: step1_mcar_legacy_imputation", fig["step1_golden"]["Oulu"] - fig["step1_routes"]["pilot_inv_ols"]["Oulu"] > 100.0, "Oulu E1 gap")
    chk("SF8: step1_14_variants_same_call", len(fig["step1_variants"]) == 14 and fig["cartesian"]["flips"] == 0, "S1 variants")
    chk("SF9: step2_centered_busbar_polarity", abs(fig["diagnostics"]["f2_golden"] - fig["diagnostics"]["f2_obs"]) < 0.05 and fig["diagnostics"]["f2_unsigned"] < 0.05, str(fig["diagnostics"]))
    chk("SF10: step2_14_variants_same_call", len(fig["step2_variants"]) == 14 and fig["cartesian"]["flips"] == 0, "S2 variants")
    chk("SF11: step3_post_service_accrual", abs(fig["diagnostics"]["f3_golden"] - fig["diagnostics"]["f3_obs"]) < 0.06 and fig["diagnostics"]["f3_static_agg"] < 0.15, str(fig["diagnostics"]))
    chk("SF12: step3_14_variants_same_call", len(fig["step3_variants"]) == 14 and fig["cartesian"]["flips"] == 0, "S3 variants")
    chk("SF13: step4_hmm_deconvolution", abs(fig["diagnostics"]["f4_golden"] - fig["diagnostics"]["f4_obs"]) < 0.02 and fig["diagnostics"]["f4_naive_q4"] < 0.06, str(fig["diagnostics"]))
    chk("SF14: step4_14_variants_same_call", len(fig["step4_variants"]) == 14 and fig["cartesian"]["flips"] == 0, "S4 variants")
    chk("SF15: step2_2028_age_plus_2", fig["step2_coefs"]["beta_age"] > 0.005, str(fig["step2_coefs"]["beta_age"]))
    chk("SF16: step3_2028_age_and_scale", all(fig["step3_fleet_summary"][d]["scale_2028"] > 0.9 for d in DISTRICTS), "S3 scales")

    # 4. Realism & H37 non-constant-step IDs on operational CSVs
    id_cols = {
        "xfmr_scada_provisional_2023_2026.csv": "episode_id",
        "xfmr_engineer_postmortem_2023_2026.csv": "review_id",
        "xfmr_fiber_blind_audit_2023_2026.csv": "fiber_audit_id",
        "conductor_span_register.csv": "span_id",
        "busbar_angle_telemetry_2021_2026.csv": "telemetry_id",
        "breaker_fleet_2026_12.csv": "breaker_id",
        "cable_joint_inspections_2026.csv": "inspection_2026_id",
    }
    for fn, col in id_cols.items():
        df_s = pd.read_csv(os.path.join(target_dir, fn), usecols=[col], nrows=200)
        nums = [int("".join(ch for ch in str(v) if ch.isdigit())[-5:]) for v in df_s[col] if any(ch.isdigit() for ch in str(v))]
        diffs = set(np.diff(nums[:50]))
        chk(f"H37_non_const_step_{fn}", len(diffs) > 1, f"diffs={diffs}")

    # 5. Distractor deletion invariance
    with tempfile.TemporaryDirectory() as tmpd:
        for f in t_files:
            if f not in meta["distractor_files"]:
                shutil.copy2(os.path.join(target_dir, f), os.path.join(tmpd, f))
        # Temporarily place empty distractors? No: verify analysis step1..4 don't read distractors at all!
        df_out = pd.read_csv(os.path.join(tmpd, "district_asset_outlook_2028.csv"))
        omap = df_out.set_index("district").to_dict(orient="index")
        s1 = analysis.run_step1(tmpd, omap)["golden"]
        s2 = analysis.run_step2(tmpd)["golden"]
        s3 = analysis.run_step3(tmpd, omap)["golden"]
        s4 = analysis.run_step4(tmpd, omap)["golden"]
        for d in DISTRICTS:
            chk(f"distractor_inv_{d}", abs((s1[d] + s2[d] + s3[d] + s4[d]) - fig["schedule"][d]["total_mwh"]) < 0.02, d)

    # 6. PDF positive-control readback
    pdf_txt = subprocess.check_output(["pdftotext", "-layout", os.path.join(target_dir, PDF_NAME), "-"], text=True)
    for tok in ("PAV-OPS-2028-11", "420.0", "620.0", "Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"):
        chk(f"pdf_has_{tok}", tok in pdf_txt, f"missing {tok}")
    chk("pdf_no_emdash", "\u2014" not in pdf_txt, "em dash in PDF")
    for leak_w in ("Baum-Welch", "HMM", "deconvol", "Duan", "Quasi-Poisson", "anchoring", "pilot_inv_ols"):
        chk(f"pdf_no_leak_{leak_w}", leak_w.lower() not in pdf_txt.lower(), f"leak token {leak_w} in PDF")

    # 7. Golden CSV parity
    csv_path = os.path.join(golden_dir, CSV_NAME)
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    chk("csv_six_rows", len(rows) == 6, f"n={len(rows)}")
    for row in rows:
        d = row["district"]
        s = fig["schedule"][d]
        chk(f"csv_win_{d}", row["overhaul_window_2028"] == s["window"], f"{row['overhaul_window_2028']} != {s['window']}")
        chk(f"csv_tot_{d}", abs(float(row["projected_total_mwh_yr"]) - s["total_mwh"]) <= 0.02, f"{row['projected_total_mwh_yr']} vs {s['total_mwh']}")

    # 8. LibreOffice Calc headless formula evaluation on golden workbook (zero formula errors + exact totals)
    xlsx_path = os.path.join(golden_dir, XLSX_NAME)
    with tempfile.TemporaryDirectory() as tmpd:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        calc_path = os.path.join(tmpd, XLSX_NAME)
        wb_v = openpyxl.load_workbook(calc_path, data_only=True)
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        chk("xlsx_active_tab", wb_f.sheetnames[0] == "Overhaul_Schedule", wb_f.sheetnames[0])
        err_cells = []
        formula_count = 0
        for sname in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sname], wb_v[sname]
            for row in ws_f.iter_rows():
                for cell in row:
                    val_f = cell.value
                    val_v = ws_v[cell.coordinate].value
                    if isinstance(val_f, str) and val_f.startswith("="):
                        formula_count += 1
                    if isinstance(val_v, str) and any(tok in val_v for tok in ERR_TOKENS):
                        err_cells.append((sname, cell.coordinate, val_f, val_v))
        chk("xlsx_has_formulas", formula_count >= 50, f"formula_count={formula_count}")
        chk("xlsx_zero_calc_errors", len(err_cells) == 0, str(err_cells[:10]))

        ws_ov = wb_v["Overhaul_Schedule"]
        for idx, d in enumerate(DISTRICTS):
            r = 8 + idx
            tot_xl = float(ws_ov.cell(r, 7).value)
            win_xl = str(ws_ov.cell(r, 10).value)
            chk(f"xlsx_tot_{d}", abs(tot_xl - fig["schedule"][d]["total_mwh"]) <= 0.05, f"{tot_xl} vs {fig['schedule'][d]['total_mwh']}")
            chk(f"xlsx_win_{d}", win_xl == fig["schedule"][d]["window"], f"{win_xl} vs {fig['schedule'][d]['window']}")

        ws_dg = wb_v["Diagnostic_Checks"]
        ce_xl = float(ws_dg["D9"].value)
        chk("xlsx_diag_comp_err", abs(ce_xl - fig["diagnostics"]["composite_err_golden"]) <= 0.005, f"{ce_xl} vs {fig['diagnostics']['composite_err_golden']}")

    # 9. Zips exist and non-empty
    for zname in ("target.zip", "golden.zip"):
        zp = os.path.join(task_dir, zname)
        chk(f"zip_exists_{zname}", os.path.exists(zp) and os.path.getsize(zp) > 1000, zp)

    print(f"CHECKS SUMMARY: {passed} PASS, {len(failed)} FAIL")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    run_checks(TASK_DIR)
