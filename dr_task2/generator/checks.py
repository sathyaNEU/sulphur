#!/usr/bin/env python3
"""Comprehensive Stage 3 assertion suite (checks.py) for dr_task2 Architecture 9 (v9).

Asserts:
  - Bar block R1-R7 on clean truth & cut pack
  - Every semantic fork row SF1-SF11
  - Client input gates (10+ files in 2+ categories, 2 large messy CSVs, 2 distractors, zero traces)
  - Realism sweep (non-identical counts, non-constant IDs, dates <= as_of, physical analyte scales,
    exact cross-table conservation, lateral turning angles, continuous inter-mast SD, bounded steam loads)
  - LibreOffice Calc formula recalculation of the golden Excel workbook (0 formula errors)
"""

import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import core  # noqa: E402


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def check(self, label, cond, detail=""):
        if cond:
            self.passed += 1
        else:
            self.failed += 1
            print(f"FAIL  {label}: {detail}")


def run_checks(spec=None, diag=None):
    if spec is None or diag is None:
        spec, diag = core.build_spec(core.PRIMARY_SEED, verbose=False)

    ck = Checker()
    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "viesr_2027_containment_order_golden.zip")
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prompt_txt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()

    s1, s2, s3 = diag["s1"], diag["s2"], diag["s3"]
    world = diag["world"]
    qa = world["physics_qa"]

    # ======================================================================
    # 1. BAR BLOCK R1-R7
    # ======================================================================
    # R1 raw material: no answer-key column in any shipped CSV/TSV/NDJSON
    for fn in ("ambient_perimeter_exceedances_2026.csv", "facility_multiparameter_cems_2026.csv", "facility_site_lidar_dem_2026.tsv"):
        hdr = open(os.path.join(tdir, fn), encoding="utf-8").readline().lower()
        for bad_col in ("true_fac", "is_anom", "is_rotating", "is_correct", "mcco_order", "pair_role"):
            ck.check(f"R1 no answer key {bad_col} in {fn}", bad_col not in hdr, hdr)

    # R2 neutral mess: QA filtering removes exactly expected counts without shifting golden
    exc_rows = list(csv.DictReader(open(os.path.join(tdir, "ambient_perimeter_exceedances_2026.csv"), encoding="utf-8")))
    ck.check("R2 perimeter CAL_SPAN present", sum(1 for r in exc_rows if r["qa_flag"] == "CAL_SPAN") == 16)
    ck.check("R2 perimeter VALID matches core", sum(1 for r in exc_rows if r["qa_flag"] == "VALID") == len(world["events"]))
    cems_rows = list(csv.DictReader(open(os.path.join(tdir, "facility_multiparameter_cems_2026.csv"), encoding="utf-8")))
    ck.check("R2 CEMS CAL_SPAN & TURNAROUND present", sum(1 for r in cems_rows if r["qa_flag"] != "VALID") >= 130)
    ck.check("R2 CEMS VALID matches core", sum(1 for r in cems_rows if r["qa_flag"] == "VALID") == figs["R1_conformed_counts"]["operating_shifts"])

    # R3 hurried figures outside band on every missed step
    band_map = {}
    for f in spec["figures"]:
        fid_k = f.get("id", f.get("name"))
        band = f.get("band")
        if band is None:
            m = f.get("member")
            golden = float(spec["members"][m]["golden"]) if m is not None else float(f["golden"])
            fam = [float(x) for x in (spec["members"][m].get("family") if m is not None else f.get("family") or [])]
            lo, hi = min(fam + [golden]), max(fam + [golden])
            band = [lo - 0.25 * (hi - lo), hi + 0.25 * (hi - lo)]
        band_map[fid_k] = band
    ck.check("R3 S1 hurried FAC-02 outside band", not (band_map["F1_FAC02"][0] <= s1["lag0"]["FAC-02"] <= band_map["F1_FAC02"][1]))
    ck.check("R3 S1 hurried FAC-09 outside band", not (band_map["F2_FAC09"][0] <= s1["lag0"]["FAC-09"] <= band_map["F2_FAC09"][1]))
    ck.check("R3 S1 hurried FAC-11 outside band", not (band_map["F3_FAC11"][0] <= s1["lag0"]["FAC-11"] <= band_map["F3_FAC11"][1]))
    ck.check("R3 S2 hurried FAC-04 outside band", not (band_map["F4_FAC04"][0] <= s2["voronoi"]["FAC-04"] <= band_map["F4_FAC04"][1]))
    ck.check("R3 S2 hurried FAC-10 outside band", not (band_map["F5_FAC10"][0] <= s2["voronoi"]["FAC-10"] <= band_map["F5_FAC10"][1]))
    ck.check("R3 S2 hurried FAC-06 outside band", not (band_map["F6_FAC06"][0] <= s2["voronoi"]["FAC-06"] <= band_map["F6_FAC06"][1]))
    ck.check("R3 S3 hurried FAC-01 outside band", not (band_map["F7_FAC01"][0] <= s3["ols_cls"]["FAC-01"] <= band_map["F7_FAC01"][1]))
    ck.check("R3 S3 hurried FAC-07 outside band", not (band_map["F8_FAC07"][0] <= s3["ols_cls"]["FAC-07"] <= band_map["F8_FAC07"][1]))
    ck.check("R3 S3 hurried FAC-13 outside band", not (band_map["F9_FAC13"][0] <= s3["ols_cls"]["FAC-13"] <= band_map["F9_FAC13"][1]))

    # R4 no plant: positive control + absence of decoy/method words across all text files in target/
    memo_txt = open(os.path.join(tdir, "viesr_permit_compliance_memos_2026.txt"), encoding="utf-8").read()
    ck.check("R4 positive control memo", "VIESR-2026-M19" in memo_txt and "15.086" in memo_txt)
    for fn in sorted(os.listdir(tdir)):
        if fn.endswith((".txt", ".eml", ".html", ".ndjson", ".csv", ".tsv")) and fn != "flanders_met_10min_2026.csv":
            txt = open(os.path.join(tdir, fn), encoding="utf-8").read()
            for tok in ("lagrangian", "priority-flood", "planchon-darboux", "mlts", "mahalanobis", "synthetic", "simulated", "decoy", "planted", "rubric", "ground truth", "holdout rmse", "seed="):
                ck.check(f"R4 clean {fn} no '{tok}'", tok not in txt.lower(), fn)
            ck.check(f"R4 no em/en dash in {fn}", "\u2014" not in txt and "\u2013" not in txt, fn)

    # R5 no one thing: each hidden factor appears across ALL 14 facilities (not just breaching sites)
    ck.check("R5 rotating plumes outside deciding sites", sum(1 for e in world["events"] if e["is_rotating"] and e["true_fac_id"] not in ("FAC-02", "FAC-09")) >= 30)
    ck.check("R5 compliant yards have real nonzero uncontained share", all(s2["golden"][fid] >= 1.0 for fid in core.FAC_IDS))
    ck.check("R5 minor CEMS anomalies present across all 14 facilities", all(s3["golden"][fid] >= 2.0 for fid in core.FAC_IDS))

    # R6 one-fact test: each hint rescues only its own step and misses call
    gold_set = tuple(figs["R5_mcco_roster"])
    ck.check("R6 S1 one-fact fix30 misses call", core._mcco_set(s1["fix30"], s2["golden"], s3["golden"]) != gold_set)
    ck.check("R6 S2 one-fact raw D8 misses call", core._mcco_set(s1["gold"], s2["raw_d8_near"], s3["golden"]) != gold_set)
    ck.check("R6 S3 one-fact OLS+MCD misses call", core._mcco_set(s1["gold"], s2["golden"], s3["ols_mcd"]) != gold_set)

    # R7 rivals: all 12 variants per step preserve exact MCCO roster
    n_v1 = len(s1["families"]["FAC-01"])
    n_v2 = len(s2["families"]["FAC-01"])
    n_v3 = len(s3["families"]["FAC-01"])
    s1_fams = [{fid: s1["families"][fid][k] for fid in core.FAC_IDS} for k in range(n_v1)]
    s2_fams = [{fid: s2["families"][fid][k] for fid in core.FAC_IDS} for k in range(n_v2)]
    s3_fams = [{fid: s3["families"][fid][k] for fid in core.FAC_IDS} for k in range(n_v3)]
    ck.check("R7 Step 1 all 12 variants hold call", all(core._mcco_set(v, s2["golden"], s3["golden"]) == gold_set for v in s1_fams))
    ck.check("R7 Step 2 all 12 variants hold call", all(core._mcco_set(s1["gold"], v, s3["golden"]) == gold_set for v in s2_fams))
    ck.check("R7 Step 3 all 12 variants hold call", all(core._mcco_set(s1["gold"], s2["golden"], v) == gold_set for v in s3_fams))

    # ======================================================================
    # 2. SEMANTIC FORK ASSERTIONS (SF1-SF11)
    # ======================================================================
    ck.check("SF1 regulated scope pinned without labelling distractors", "FAC-01 through FAC-14" in memo_txt and "dredging" not in memo_txt.lower() and "barge" not in memo_txt.lower())
    eml_txt = open(os.path.join(tdir, "viesr_enforcement_counsel_thread_2026.eml"), encoding="utf-8").read()
    ck.check("SF2 QA flags & CET/UTC pinned", "2026-12-31 23:59:59 CET" in memo_txt and "TELEM_DROP" in eml_txt)
    ck.check("SF3 sequential corridor_episode_id pinned", "corridor_episode_id" in eml_txt and "peak-" in eml_txt)
    ck.check("SF4 Step 1 12 Lagrangian variants agree", len(s1_fams) == 12)
    ck.check("SF5 Step 1 physical pair & turnaround separation", s1["pdis_gold"] < 0.15 and s1["pdis_lag0"] > 0.80 and s1["tconf_gold"] == 0.0 and s1["tconf_lag0"] > 0.02)
    ck.check("SF6 Step 2 active chemical polygon pinned", "PROCESS_PAD" in memo_txt and "ADMIN_COURTYARD" in eml_txt)
    ck.check("SF7 Step 2 12 hydrological variants agree", len(s2_fams) == 12)
    ck.check("SF8 Step 2 storm-sump Rel-RMSE separation", s2["sump_err"]["golden"] < 0.05 and s2["sump_err"]["voronoi"] > 0.12 and s2["sump_err"]["raw_d8_near"] > 0.10)
    ck.check("SF9 Step 3 12 high-breakdown multivariate variants agree", len(s3_fams) == 12)
    ck.check("SF10 Step 3 low-load core discrepancy separation", s3["fals_err"]["golden"] < 0.22 and s3["fals_err"]["ols_cls"] > 0.35 and s3["fals_err"]["irls_mcd"] > 0.30 and s3["fals_err"]["raw_mcd"] > 0.65)
    # SF11: inclusive >= and unrounded vs 2-dp rounded identical
    s2_r = {k: round(v, 2) for k, v in s2["golden"].items()}
    s3_r = {k: round(v, 2) for k, v in s3["golden"].items()}
    ck.check("SF11 rounded vs unrounded identical roster", core._mcco_set(s1["gold"], s2_r, s3_r) == gold_set)

    # ======================================================================
    # 3. INPUT GATES & ARCHIVE INTEGRITY
    # ======================================================================
    t_files = sorted(os.listdir(tdir))
    ck.check("Input gate >= 10 usable files", len(t_files) >= 10, f"got {len(t_files)}")
    exts = {os.path.splitext(f)[1].lower() for f in t_files}
    ck.check("Input gate >= 3 file formats", len(exts) >= 3, str(exts))
    ck.check("Input gate large CSV #1 >= 20,000 rows", sum(1 for _ in open(os.path.join(tdir, "flanders_met_10min_2026.csv"))) - 1 >= 20000)
    ck.check("Input gate large CSV #2 >= 10,000 rows", len(cems_rows) >= 10000)
    ck.check("Input gate 2 unlabelled distractors in metadata", len(meta["distractor_files"]) == 2 and all(os.path.exists(os.path.join(tdir, d)) for d in meta["distractor_files"]))
    ck.check("Archive target.zip matches target/ exactly", sorted(zipfile.ZipFile(tzip).namelist()) == t_files)
    g_files = sorted(os.listdir(gdir))
    ck.check("Archive golden.zip matches golden/ exactly", sorted(zipfile.ZipFile(gzip).namelist()) == g_files)
    ck.check("Golden files equal metadata deliverables", set(g_files) == set(meta["deliverables"]))

    # ======================================================================
    # 4. REALISM SWEEP & RULE 10 PRODUCTION PHYSICS
    # ======================================================================
    # Non-constant ID steps across event_id, survey_pt_id, sump_log_id, shift_record_id
    ev_nums = [int(r["event_id"].split("-")[-1]) for r in exc_rows]
    ck.check("Realism non-constant event_id steps", len(set(np.diff(sorted(ev_nums)))) > 5)
    cems_nums = [int(r["shift_record_id"].split("-")[-1]) for r in cems_rows[:500]]
    ck.check("Realism non-constant shift_record_id steps", len(set(np.diff(sorted(cems_nums)))) > 5)
    lidar_rows = list(csv.DictReader(open(os.path.join(tdir, "facility_site_lidar_dem_2026.tsv"), encoding="utf-8"), delimiter="\t"))
    pt_counts = {}
    for r in lidar_rows:
        pt_counts[r["facility_id"]] = pt_counts.get(r["facility_id"], 0) + 1
    ck.check("Realism non-identical LiDAR point counts across 14 sites", len(set(pt_counts.values())) >= 10)
    # Dates strictly <= 2026-12-31 in all data extracts
    ck.check("Realism all CEMS timestamps <= 2026-12-31", max(r["shift_ts_utc"][:10] for r in cems_rows) <= "2026-12-31")
    ck.check("Realism all LiDAR survey dates <= 2026-12-31", max(r["survey_date"] for r in lidar_rows) <= "2026-12-31")
    # Exact cross-table conservation: daily_ops operating_shifts & daily_mean_steam_load_pct match CEMS VALID shifts
    cems_day_loads = {}
    for r in cems_rows:
        if r["qa_flag"] == "VALID":
            k = (r["facility_id"], r["shift_ts_utc"][:10])
            cems_day_loads.setdefault(k, []).append(float(r["steam_load_pct"]))
    ops_rows = list(csv.DictReader(open(os.path.join(tdir, "facility_operations_daily_2026.tsv"), encoding="utf-8"), delimiter="\t"))
    max_ops_diff = 0.0
    for r in ops_rows:
        k = (r["facility_id"], r["op_date"])
        lds = cems_day_loads.get(k, [])
        assert int(r["operating_shifts"]) == len(lds), f"shift count mismatch {k}"
        exp_mean = float(np.mean(lds)) if lds else 0.0
        max_ops_diff = max(max_ops_diff, abs(float(r["daily_mean_steam_load_pct"]) - exp_mean))
    ck.check("Realism exact CEMS-to-daily-ops conservation", max_ops_diff <= 1e-3, f"max_diff={max_ops_diff}")

    # Rule 10 physics QA
    orients = sorted({world["yards"][f]["orient"] for f in core.FAC_IDS})
    boxes = {(world["yards"][f]["chem_box_u"], world["yards"][f]["chem_box_v"]) for f in core.FAC_IDS}
    max_load = max(float(world["cems"][f]["load_pct"].max()) for f in core.FAC_IDS)
    p95_01 = float(world["cems"]["FAC-01"]["is_anom_true"][world["cems"]["FAC-01"]["load_pct"] > 95.0].mean() * 100.0)
    p95_07 = float(world["cems"]["FAC-07"]["is_anom_true"][world["cems"]["FAC-07"]["load_pct"] > 95.0].mean() * 100.0)
    ck.check("Rule 10 Step 1 lateral turn < 130 deg & 0 boomerangs", qa["rot_turn_max_deg"] < 130.0 and qa["overshoot_boomerangs"] == 0)
    ck.check("Rule 10 Step 1 continuous inter-mast SD < 1.35x", qa["inter_mast_sd_ratio"] < 1.35)
    ck.check("Rule 10 Step 2 6 orientations & 14 distinct boxes", len(orients) == 6 and len(boxes) == 14)
    ck.check("Rule 10 Step 3 max steam load <= 99% & purity < 85%", max_load <= 99.0 and p95_01 < 85.0 and p95_07 < 85.0)
    ck.check("Rule 10 zero em/en dashes in submission.md & prompt.txt", "\u2014" not in sub_txt and "\u2013" not in sub_txt and "\u2014" not in prompt_txt and "\u2013" not in prompt_txt)

    # ======================================================================
    # 5. LIBREOFFICE CALC FORMULA RECALCULATION CHECK ON GOLDEN WORKBOOK
    # ======================================================================
    wb_path = os.path.join(gdir, "viesr_2027_compliance_audit_workbook.xlsx")
    tmp_lo = tempfile.mkdtemp(prefix="viesr_lo_")
    try:
        res = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_lo, wb_path],
            capture_output=True, text=True, timeout=60,
        )
        ck.check("Golden XLSX LibreOffice recalc exit 0", res.returncode == 0, res.stderr)
        recalc_path = os.path.join(tmp_lo, os.path.basename(wb_path))
        wb_val = openpyxl.load_workbook(recalc_path, data_only=True)
        err_cells = []
        for sname in wb_val.sheetnames:
            ws = wb_val[sname]
            for row in ws.iter_rows(values_only=False):
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith(("#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "Err:")):
                        err_cells.append(f"{sname}!{cell.coordinate}={cell.value}")
        ck.check("Golden XLSX zero formula errors after LibreOffice recalc", len(err_cells) == 0, str(err_cells[:10]))
        ws1 = wb_val["Executive_Roster"]
        ck.check("Golden XLSX Executive_Roster MCCO count == 6", ws1["N20"].value == 6, f"got {ws1['N20'].value}")
        ck.check("Golden XLSX Executive_Roster total episodes == 223", ws1["D20"].value == 223, f"got {ws1['D20'].value}")
        ck.check("Golden XLSX Executive_Roster Gate 1 breaches == 2", ws1["F20"].value == 2, f"got {ws1['F20'].value}")
        ck.check("Golden XLSX Executive_Roster Gate 2 breaches == 2", ws1["I20"].value == 2, f"got {ws1['I20'].value}")
        ck.check("Golden XLSX Executive_Roster Gate 3 breaches == 2", ws1["L20"].value == 2, f"got {ws1['L20'].value}")
    finally:
        shutil.rmtree(tmp_lo, ignore_errors=True)

    print(f"CHECKS {'PASS' if ck.failed == 0 else 'FAIL'}: {ck.passed} PASS, {ck.failed} FAIL")
    return ck.failed == 0


if __name__ == "__main__":
    ok = run_checks()
    sys.exit(0 if ok else 1)
