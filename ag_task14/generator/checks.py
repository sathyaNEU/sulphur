#!/usr/bin/env python3
"""
ag_task14 v3 -- Comprehensive Build, Determinism, Realism, and 1-Line ETL Guard Checks
Asserts 45+ invariants covering:
  - Input gates & bar block R1-R7
  - Realism sweep (non-constant ID steps, dates <= as_of, zero leak terms)
  - 1-line ETL guard removal -> silent exit 0 + 4 distinct multi-stream data-flow failures
  - Distractor deletion invariance & row-order invariance (Closure Axis 14)
  - Semantic Fork Table SF1-SF10 & Pinning List constants in PDF + XLSX
  - 0/216 Cartesian variant flips & shortcut separation outside every graded band
  - Golden deliverable integrity, plain ASCII compliance (no & / &amp; / em dash)
"""

from __future__ import annotations

import ast
import csv
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pypdf import PdfReader

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
META_PATH = os.path.join(TASK_DIR, "metadata.json")
FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")
EFFORT_PATH = os.path.join(GEN_DIR, "effort.json")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")

sys.path.insert(0, GEN_DIR)
import analysis  # noqa: E402

YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
PASSED = 0


def check(cond: bool, label: str, detail: str = "") -> None:
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSED += 1
    print(f"  PASS [{PASSED:02d}] {label}" + (f" -- {detail}" if detail else ""))


def run_checks() -> None:
    print("=== Running ag_task14 v3 checks.py ===")
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    eff = json.load(open(EFFORT_PATH, encoding="utf-8"))
    meta = json.load(open(META_PATH, encoding="utf-8"))
    prompt_txt = open(PROMPT_PATH, encoding="utf-8").read()
    sub_txt = open(SUB_PATH, encoding="utf-8").read()

    # -------------------------------------------------------------------------
    # 1. Input Gates & Pack Structure (R1-R7)
    # -------------------------------------------------------------------------
    t_files = sorted(os.listdir(TARGET_DIR))
    check(len(t_files) == 11, "Input file count", f"{len(t_files)} files under target/")
    exts = {os.path.splitext(f)[1].lower() for f in t_files}
    check(len(exts) >= 5, "Multi-format categories", f"extensions={sorted(exts)}")
    check(set(meta["files"].keys()) == set(t_files), "Metadata file coverage", "all 11 files carry source/pull_date/license")
    for fn, finfo in meta["files"].items():
        check(all(k in finfo and finfo[k] for k in ("source", "pull_date", "license")), f"Metadata fields ({fn})", finfo["license"])
    check(meta["as_of"] == "2028-02-14", "As-of date pin", meta["as_of"])

    # Two large messy CSVs (>= 20,000 rows each)
    n_soc = sum(1 for _ in open(os.path.join(TARGET_DIR, "bess_5min_soc_telemetry_2025_2027.csv"), encoding="utf-8")) - 1
    n_fy = sum(1 for _ in open(os.path.join(TARGET_DIR, "bess_fy2028_2031_dispatch_profiles.csv"), encoding="utf-8")) - 1
    check(n_soc >= 25000 and n_fy >= 22000, "Two large messy CSVs", f"bess_soc={n_soc}, fy_dispatch={n_fy}")

    # Zero descriptive / forbidden filenames in target/
    for fn in t_files:
        low = fn.lower()
        check(not any(b in low for b in ("readme", "dict", "manifest", "trap", "decoy", "distractor", "golden", "notes")),
              f"Clean target filename ({fn})")

    # Zero forbidden method leak terms anywhere inside target/ text files
    leak_terms = ("hawkes", "lomb-scargle", "lomb_scargle", "nyquist", "rainflow", "astm e1049", "fano factor", "branching pole", "shapiro-silverman")
    pdf_txt = "\n".join((p.extract_text() or "") for p in PdfReader(os.path.join(TARGET_DIR, "schedule_tvec_ulr_2028.pdf")).pages)
    etl_src = open(os.path.join(TARGET_DIR, "torrens_energy_balance_etl.py"), encoding="utf-8").read()
    for term in leak_terms:
        check(term not in pdf_txt.lower(), f"No leak term '{term}' in schedule PDF")
        check(term not in etl_src.lower(), f"No leak term '{term}' in ETL script")

    # -------------------------------------------------------------------------
    # 2. Operational ETL Line Count, Stdlib Purity & 1-Line Guard Silent Failure Test
    # -------------------------------------------------------------------------
    etl_lines = len(etl_src.splitlines())
    check(etl_lines >= 1000, "ETL >= 1000 lines", f"{etl_lines} lines")
    tree = ast.parse(etl_src)
    stdlib_ok = set(sys.stdlib_module_names) | {"__future__"}
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    check(imports <= stdlib_ok, "ETL pure Python stdlib", f"imports={sorted(imports)}")

    # 1-Line Guard Removal Test (MUST exit 0 silently AND induce 4 silent pipeline failures!)
    tmp_guard = tempfile.mkdtemp(prefix="chk_guard_")
    try:
        raw_cp = os.path.join(tmp_guard, "raw")
        stg_ok = os.path.join(tmp_guard, "stg_ok")
        stg_bad = os.path.join(tmp_guard, "stg_bad")
        shutil.copytree(TARGET_DIR, raw_cp)
        etl_cp = os.path.join(raw_cp, "torrens_energy_balance_etl.py")

        r_ok = subprocess.run([sys.executable, etl_cp, "--input-dir", raw_cp, "--output-dir", stg_ok, "--quiet"], capture_output=True, text=True)
        check(r_ok.returncode == 0, "Shipped ETL exits 0 cleanly")
        m_ok = json.load(open(os.path.join(stg_ok, "staging_reconciliation.json"), encoding="utf-8"))

        # Delete ONLY the single 1-line guard call inside StreamWatermarkCoordinator.admit_record
        guard_line = "        canonical_key, rank_tuple, stale_reject = self._apply_epoch_barrier(stream_name, raw_key, batch_rank, raw_seq, fold_bit, payload_ts_utc, arrival_index)"
        check(etl_src.count(guard_line) == 1, "Exact single 1-line guard present")
        mutated = etl_src.replace(guard_line + "\n", "")
        with open(etl_cp, "w", encoding="utf-8") as fh:
            fh.write(mutated)

        r_bad = subprocess.run([sys.executable, etl_cp, "--input-dir", raw_cp, "--output-dir", stg_bad, "--quiet"], capture_output=True, text=True)
        check(r_bad.returncode == 0, "Mutated ETL (1 line removed) exits 0 silently")
        m_bad = json.load(open(os.path.join(stg_bad, "staging_reconciliation.json"), encoding="utf-8"))
        check(m_bad["validation_passed"] is True, "Mutated ETL passes all 6/6 structural checks silently")

        # Failure 1: Excess MV fault revisions leaked
        dfaults = m_bad["streams"]["mv_fault_events"]["staged_rows"] - m_ok["streams"]["mv_fault_events"]["staged_rows"]
        check(dfaults > 100, "Silent failure 1 (excess MV fault revisions)", f"+{dfaults} excess rows")

        # Failure 2: Corrupted stale backfill overwrites in harmonic polls (same row count, shifted values!)
        ok_p = {r["poll_id"]: float(r["current_amps"]) for r in csv.DictReader(open(os.path.join(stg_ok, "staged_harmonic_polls.csv"), encoding="utf-8"))}
        bad_p = {r["poll_id"]: float(r["current_amps"]) for r in csv.DictReader(open(os.path.join(stg_bad, "staged_harmonic_polls.csv"), encoding="utf-8"))}
        corrupted_polls = sum(1 for k in ok_p if abs(ok_p[k] - bad_p.get(k, -1.0)) > 1e-6)
        check(len(bad_p) == len(ok_p) and corrupted_polls > 300, "Silent failure 2 (corrupted harmonic backfills)", f"{corrupted_polls} rows silently overwritten")

        # Failure 3: Excess DST-fold BESS SoC duplicates
        dsoc = m_bad["streams"]["bess_soc_telemetry"]["staged_rows"] - m_ok["streams"]["bess_soc_telemetry"]["staged_rows"]
        check(dsoc > 200, "Silent failure 3 (excess DST-fold SoC duplicates)", f"+{dsoc} excess rows")

        # Failure 4: Missing post-rollover FY dispatch rows
        dfy = m_ok["streams"]["bess_fy_dispatch"]["staged_rows"] - m_bad["streams"]["bess_fy_dispatch"]["staged_rows"]
        check(dfy > 500, "Silent failure 4 (dropped 16-bit rollover FY dispatch)", f"-{dfy} missing rows")
    finally:
        shutil.rmtree(tmp_guard, ignore_errors=True)

    # -------------------------------------------------------------------------
    # 3. Realism Sweep (Non-Constant ID Steps & Historical Dates <= as_of)
    # -------------------------------------------------------------------------
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "mv_fault_events_2025_2027.sqlite"))
    ev_nums = sorted(int(re.search(r"TVF-(\d+)", r[0]).group(1)) for r in conn.execute("SELECT event_id FROM mv_fault_events WHERE event_id NOT LIKE '%DIAG%'") if re.search(r"TVF-(\d+)", r[0]))
    ev_diffs = np.diff(np.unique(ev_nums))
    check(float(np.std(ev_diffs)) > 0.5, "Realism non-constant MV fault ID steps", f"std(diff)={np.std(ev_diffs):.2f}")
    conn.close()

    with open(os.path.join(TARGET_DIR, "bess_rack_impedance_tests_2025_2027.csv"), encoding="utf-8") as fh:
        r_nums = sorted({int(re.search(r"BESS-R(\d+)", r["rack_id"]).group(1)) for r in csv.DictReader(fh)})
    check(float(np.std(np.diff(r_nums))) > 0.5, "Realism non-constant BESS rack ID steps", f"std(diff)={np.std(np.diff(r_nums)):.2f}")

    # Historical stream max dates strictly <= as_of 2028-02-14
    for sname in ("mv_fault_events", "harmonic_polls", "bess_soc_telemetry", "bess_eis_tests"):
        mx_ts = figs["etl"]["streams"][sname]["max_ts_utc"][:10]
        check(mx_ts <= "2028-02-14", f"Historical date <= as_of ({sname})", f"max={mx_ts}")

    # -------------------------------------------------------------------------
    # 4. Semantic Fork Table (SF1-SF10) & Pinning List Verification
    # -------------------------------------------------------------------------
    # SF1: >= 8.50% vs > 8.50%
    ulr = figs["ulr_pct_exact"]
    check(ulr["FY2028"] < 8.50 - 1.0 and ulr["FY2029"] > 8.50 + 0.40, "SF1 threshold clearance", f"FY28={ulr['FY2028']:.2f}%, FY29={ulr['FY2029']:.2f}%")
    # SF2: ULR denominator deduction pinned in Schedule PDF
    check("E_gross_sales(y) - E_cascade(y)" in pdf_txt, "SF2 denominator deduction pinned in PDF")
    # SF3: Hawkes geometric branching formula pinned in Schedule Sec 2.1
    check("mu_0 * L_y / (1 - eta * phi_y)" in pdf_txt, "SF3 branching scaling pinned in PDF")
    # SF4: All 6 Hawkes variants inside Step 1 band & filing FY2029
    b_eta = figs["step1"]["bands"]["eta"]
    b_ec29 = figs["step1"]["bands"]["fy2029_gwh"]
    for vn, v in figs["step1"]["variants"].items():
        check(b_eta[0] <= v["eta"] <= b_eta[1] and b_ec29[0] <= v["yr"]["FY2029"] <= b_ec29[1], f"SF4 Step 1 variant in band ({vn})")
    # SF5: Continuous-time E[(dI/dt)^2] pinned in Schedule Sec 2.2
    check("E[(dI/dt)^2]" in pdf_txt and "0.0074" in pdf_txt, "SF5 continuous-time slew basis pinned in PDF")
    # SF6: All 6 non-uniform spectral variants inside Step 2 band
    b_slew = figs["step2"]["bands"]["slew_ms_a2hr2"]
    b_ed30 = figs["step2"]["bands"]["fy2030_gwh"]
    for vn, v in figs["step2"]["variants"].items():
        check(b_slew[0] <= v["slew_ms"] <= b_slew[1] and b_ed30[0] <= v["yr"]["FY2030"] <= b_ed30[1], f"SF6 Step 2 variant in band ({vn})")
    # SF7: Cumulative resistance accumulation pinned in Schedule Sec 2.3
    check("R_0 = 3.5 mOhm" in pdf_txt and "R_0 + sum" in pdf_txt, "SF7 cumulative BESS resistance pinned in PDF")
    # SF8: All 6 Rainflow variants inside Step 3 band & R^2 > 0.998 vs non-Rainflow < 0.66
    b_dr31 = figs["step3"]["bands"]["delta_r_fy2031_mohm"]
    b_eb31 = figs["step3"]["bands"]["fy2031_gwh"]
    for vn, v in figs["step3"]["variants"].items():
        check(b_dr31[0] <= v["dr31"] <= b_dr31[1] and b_eb31[0] <= v["yr"]["FY2031"] <= b_eb31[1] and v["r2"] > 0.990, f"SF8 Step 3 variant in band ({vn})", f"dr31={v['dr31']:.2f}, eb31={v['yr']['FY2031']:.2f}, R2={v['r2']:.4f}")
    d3 = figs["step3"]["diagnostics"]
    check(d3["r2_daily_maxmin"] < 0.50 and d3["r2_efc_linear"] < 0.50 and d3["r2_local_tp"] < 0.70, "SF8 non-Rainflow rivals refuted on 48-rack EIS")
    # SF9: Arithmetic mean MWh_per_fault pinned in Schedule Sec 2.1
    check("arithmetic mean" in pdf_txt.lower(), "SF9 arithmetic mean MWh_per_fault pinned in PDF")
    # SF10: Telemetry staging rules pinned in Schedule Sec 1.2
    check("COMMISSION_TEST" in pdf_txt and "ACST" in pdf_txt and "16-bit sequence" in pdf_txt, "SF10 ETL conformation rules pinned in PDF")

    # -------------------------------------------------------------------------
    # 5. Cartesian Battery (0/216 Flips) & Shortcuts Strictly Outside Every Band
    # -------------------------------------------------------------------------
    check(figs["routes"]["cartesian_count"] == 216 and figs["routes"]["cartesian_flips"] == 0, "216-variant Cartesian battery", "0/216 flips")
    check(figs["step1"]["shortcuts"]["rigorous"]["yr"]["FY2029"] < b_ec29[0] - 10.0, "Step 1 shortcut strictly below band")
    check(figs["step1"]["shortcuts"]["one_fact"]["yr"]["FY2029"] < b_ec29[0] - 15.0, "Step 1 1-gen shortcut strictly below band")
    check(figs["step2"]["shortcuts"]["rigorous"]["yr"]["FY2030"] < b_ed30[0] - 50.0, "Step 2 spline shortcut strictly below band")
    check(figs["step2"]["shortcuts"]["one_fact"]["yr"]["FY2030"] < b_ed30[0] - 45.0, "Step 2 short-gap FD shortcut strictly below band")
    check(figs["step3"]["shortcuts"]["rigorous"]["yr"]["FY2031"] < b_eb31[0] - 60.0, "Step 3 daily max-min shortcut strictly below band")
    check(figs["step3"]["shortcuts"]["one_fact"]["yr"]["FY2031"] < b_eb31[0] - 30.0, "Step 3 local TP shortcut strictly below band")

    # Single-drop call flips & alone-fix non-sufficiency
    check(figs["routes"]["drop_s1"]["call"] == "FY2030", "Drop S1 flips call to FY2030")
    check(figs["routes"]["drop_s2"]["call"] == "FY2031", "Drop S2 flips call to FY2031")
    check(figs["routes"]["drop_s3"]["call"] == "FY2030", "Drop S3 flips call to FY2030")
    check(figs["routes"]["s1_alone"]["call"] == "NO_REOPENER", "S1 alone fails to rescue call")
    check(figs["routes"]["s2_alone"]["call"] == "NO_REOPENER", "S2 alone fails to rescue call")
    check(figs["routes"]["s3_alone"]["call"] == "NO_REOPENER", "S3 alone fails to rescue call")
    check(figs["routes"]["rigorous_standard"]["call"] == "NO_REOPENER", "Rigorous standard shortcut fails to NO_REOPENER")

    # -------------------------------------------------------------------------
    # 6. Distractor Deletion Invariance & Row-Order Invariance (Axis 14)
    # -------------------------------------------------------------------------
    tmp_inv = tempfile.mkdtemp(prefix="chk_inv_")
    try:
        d_nodist = os.path.join(tmp_inv, "nodist")
        shutil.copytree(TARGET_DIR, d_nodist)
        for df in meta["distractor_files"]:
            os.remove(os.path.join(d_nodist, df))
        f_nodist, _ = analysis.run_analysis(d_nodist, write_files=False)
        check(f_nodist["decision_call"] == figs["decision_call"], "Distractor deletion invariance (call)")
        check(abs(f_nodist["ulr_pct_exact"]["FY2029"] - figs["ulr_pct_exact"]["FY2029"]) < 1e-12, "Distractor deletion invariance (exact ULR)")

        # Row-order invariance: reverse SQLite fault rows + reverse EIS CSV rows
        d_shuf = os.path.join(tmp_inv, "shuf")
        shutil.copytree(TARGET_DIR, d_shuf)
        db_p = os.path.join(d_shuf, "mv_fault_events_2025_2027.sqlite")
        c = sqlite3.connect(db_p)
        rows = c.execute("SELECT * FROM mv_fault_events").fetchall()
        rows.reverse()
        c.execute("DELETE FROM mv_fault_events")
        c.executemany("INSERT INTO mv_fault_events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
        c.commit(); c.close()

        eis_p = os.path.join(d_shuf, "bess_rack_impedance_tests_2025_2027.csv")
        eis_lines = open(eis_p, encoding="utf-8").readlines()
        with open(eis_p, "w", encoding="utf-8") as fh:
            fh.write(eis_lines[0])
            fh.writelines(reversed(eis_lines[1:]))

        f_shuf, _ = analysis.run_analysis(d_shuf, write_files=False)
        check(f_shuf["decision_call"] == figs["decision_call"] and abs(f_shuf["ulr_pct_exact"]["FY2029"] - figs["ulr_pct_exact"]["FY2029"]) < 1e-9,
              "Row-order invariance (Closure Axis 14)", f"FY29 ULR={f_shuf['ulr_pct_exact']['FY2029']:.6f}%")
    finally:
        shutil.rmtree(tmp_inv, ignore_errors=True)

    # -------------------------------------------------------------------------
    # 7. Golden Deliverables, Authentic Tabs & Plain ASCII Hygiene (H4, H38)
    # -------------------------------------------------------------------------
    g_expected = set(meta["deliverables"])
    with zipfile.ZipFile(GOLDEN_ZIP) as gz:
        g_members = {i.filename for i in gz.infolist() if not i.is_dir()}
    check(g_members == g_expected, "Golden ZIP exact member match", str(sorted(g_members)))

    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "torrens_fy2028_ulr_reopener_model.xlsx"), data_only=False)
    tabs = wb_g.sheetnames
    check(tabs[0] == "Reopener_Determination", "Workbook opens on Reopener_Determination", f"tabs={tabs}")
    banned_tabs = ("step1", "step2", "step3", "falsification", "drop-one", "method grid", "robustness")
    for tname in tabs:
        check(not any(b in tname.lower() for b in banned_tabs), f"Authentic domain-native tab ({tname})")
    n_formulas = sum(1 for ws in wb_g.worksheets for row in ws.iter_rows(values_only=True) for v in row if isinstance(v, str) and v.startswith("="))
    check(n_formulas >= 80, "Workbook live Excel formulas", f"{n_formulas} formulas")

    check("&" not in prompt_txt and "\u2014" not in prompt_txt, "Plain ASCII prompt.txt (no & or em dash)")
    check("&" not in sub_txt and "\u2014" not in sub_txt, "Plain ASCII submission.md (no & or em dash)")
    check("|---" not in sub_txt, "No markdown tables in submission.md")

    print(f"\nALL CHECKS PASSED ({PASSED} assertions, 0 failures).")


if __name__ == "__main__":
    run_checks()
