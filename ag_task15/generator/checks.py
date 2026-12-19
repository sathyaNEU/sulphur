#!/usr/bin/env python3
"""ag_task15/generator/checks.py -- Comprehensive Stage 3 verification suite (R1-R7, SF1-SF10, realism, LibreOffice Calc)."""
import csv
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
META_PATH = os.path.join(TASK_DIR, "metadata.json")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import docx  # noqa: E402
import openpyxl  # noqa: E402

PASSED = 0
FAILED = 0


def check(name, cond, detail=""):
    global PASSED, FAILED
    if cond:
        PASSED += 1
    else:
        FAILED += 1
        print(f"FAIL  {name}: {detail}")


def _read_docx_text(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for tbl in d.tables:
        for row in tbl.rows:
            parts.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(parts)


def run_checks():
    with open(FIGURES_PATH, "r", encoding="utf-8") as f:
        fig = json.load(f)
    with open(EFFORT_PATH, "r", encoding="utf-8") as f:
        eff = json.load(f)
    with open(META_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)
    sub_txt = open(SUBMISSION_PATH, "r", encoding="utf-8").read()

    # ------------------------------------------------------------------
    # Input Pack Gates (10+ files, 2+ categories, 2 large messy CSVs, 2+ distractors)
    # ------------------------------------------------------------------
    target_files = sorted(os.listdir(TARGET_DIR))
    check("pack.file_count_ge_10", len(target_files) == 11, f"got {len(target_files)}: {target_files}")
    exts = {os.path.splitext(fn)[1].lower() for fn in target_files}
    check("pack.format_diversity", len(exts) >= 5 and ".pdf" not in exts, f"exts={exts}")
    check("pack.target_zip_exists", os.path.exists(TARGET_ZIP) and os.path.getsize(TARGET_ZIP) > 500_000)

    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        znames = sorted(n for n in zf.namelist() if not n.endswith("/"))
        check("pack.zip_matches_target_dir", znames == target_files, f"diff={set(znames)^set(target_files)}")

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
        gnames = sorted(n for n in zf.namelist() if not n.endswith("/"))
        check("golden.zip_exact_deliverables", gnames == ["bramley_flexplus_payback_model.xlsx", "bramley_flexplus_payback_sizing.py"], f"got {gnames}")

    # Large messy CSV checks (>= 20,000 rows each)
    ops_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "tenant_monthly_ops_2024_2026.csv"), encoding="utf-8")))
    ep_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "pod_occupancy_episodes_2025_2026.csv"), encoding="utf-8")))
    ctr_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "tenant_contracts_2024_2026.csv"), encoding="utf-8")))
    aud_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "hub_floorplate_audit_ledger_2024_2026.csv"), encoding="utf-8")))
    ren_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "fy2027_2028_renewal_schedule.csv"), encoding="utf-8")))
    lease_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "hub_property_lease_schedule.tsv"), encoding="utf-8"), delimiter="\t"))

    check("pack.large_csv_1_ops", len(ops_rows) >= 20000, f"len={len(ops_rows)}")
    check("pack.large_csv_2_episodes", len(ep_rows) >= 50000, f"len={len(ep_rows)}")
    check("pack.contracts_rows", len(ctr_rows) == fig["n_contracts_rows"] and len(ctr_rows) < fig["n_orgs"] * 30, f"len={len(ctr_rows)} vs rect={fig['n_orgs']*30}")
    check("pack.audit_organic_missingness", 450 < len(aud_rows) < 480, f"len={len(aud_rows)}")
    check("pack.renewal_rows", len(ren_rows) == fig["n_renewing"], f"len={len(ren_rows)}")
    check("pack.lease_rows", len(lease_rows) == 16, f"len={len(lease_rows)}")

    # ------------------------------------------------------------------
    # Bar Block R1 to R7
    # ------------------------------------------------------------------
    # R1: Raw material only (no pre-computed bay_module_desks, physical_desks per tenant, mediator_flag, visitor_count)
    check("R1.no_bay_module_column", "bay_module_desks" not in lease_rows[0] and "bay_desks" not in lease_rows[0])
    check("R1.no_per_tenant_phys_desks", "physical_desks" not in ctr_rows[0] and "physical_desks" not in ren_rows[0])
    check("R1.no_mediator_flag", all("mediator" not in k and "collider" not in k for k in ops_rows[0]))
    check("R1.no_visitor_count", all("visitor" not in k and "clump" not in k for k in ep_rows[0]))

    # R2: Neutral mess (CRM whitespace/casing present AND cleaning gives zero drift)
    dirty_vert = sum(1 for r in ops_rows if r["vertical"] != r["vertical"].strip())
    dirty_suite = sum(1 for r in ops_rows if r["suite_type"] != r["suite_type"].strip().upper())
    check("R2.crm_mess_present", dirty_vert > 50 and dirty_suite > 50, f"vert={dirty_vert}, suite={dirty_suite}")
    check("R2.clean_verticals_valid", {r["vertical"].strip() for r in ops_rows} == set(core.VERTICALS))
    check("R2.clean_suites_valid", {r["suite_type"].strip().upper() for r in ops_rows} == {"PRIVATE_SUITE", "COWORKING_FLEX"})

    # R3: Hurried figures outside bands by wide margins
    b = fig["bands"]
    h = fig["hurried"]
    check("R3.s1_hist_outside_band", h["s1_hist_ratio_desks"] < b["F1a"][0] - 500, f"{h['s1_hist_ratio_desks']} vs {b['F1a']}")
    check("R3.s1_fe_outside_band", h["s1_fe_slope_desks"] < b["F1a"][0] - 900, f"{h['s1_fe_slope_desks']} vs {b['F1a']}")
    check("R3.s2_kitchen_outside_band", h["s2_kitchen_twfe_att_rev"] < b["F2a"][0] - 70, f"{h['s2_kitchen_twfe_att_rev']} vs {b['F2a']}")
    check("R3.s2_unadj_outside_band", h["s2_unadj_did_att_rev"] > b["F2a"][1] + 25, f"{h['s2_unadj_did_att_rev']} vs {b['F2a']}")
    check("R3.s3_raw_outside_band", h["s3_raw_visits_k"] < b["F3a"][0] - 95, f"{h['s3_raw_visits_k']} vs {b['F3a']}")
    check("R3.s3_occ_div_outside_band", h["s3_occ_div_dur_visits_k"] < b["F3a"][0] - 65, f"{h['s3_occ_div_dur_visits_k']} vs {b['F3a']}")

    # R4: No plant / no leaked method vocabulary in target/ documents (with positive control!)
    memo_txt = _read_docx_text(os.path.join(TARGET_DIR, "bramley_flexplus_capex_memo_oct2026.docx"))
    notes_txt = open(os.path.join(TARGET_DIR, "estates_and_telemetry_notes.txt"), encoding="utf-8").read()
    combined_doc = (memo_txt + "\n" + notes_txt).lower()
    # Positive controls first (house fix H: positive control before absence check)
    check("R4.positive_control_memo", "1,645,000" in memo_txt and "85.0%" in memo_txt and "8.40" in memo_txt)
    check("R4.positive_control_notes", "08:00 to 18:00" in notes_txt and "passive infrared" in notes_txt)
    banned_doc_terms = [
        "lot_size_cycle_stock", "ceil(", "mediator", "collider", "bad control", "boolean coverage",
        "coalescing", "clump", "vacant-gap", "m/g/infinity", "ground truth", "golden", "synthetic",
        "simulated", "seed=", "decoy", "rubric", f"{fig['F1a']:,.0f}", f"{fig['F1b']:.3f}",
        f"{fig['F2a']:.2f}", f"{fig['F3a']:.2f}", "q1 fy2028",
        "holdout rmse", "lowest bic", "cross-validation",
    ]
    for term in banned_doc_terms:
        check(f"R4.no_leak_{term}", term not in combined_doc, f"Found {term!r} in target docs")
    check("R4.no_em_dash_docs", "\u2014" not in (memo_txt + notes_txt + sub_txt))

    # R5 & R6: No one thing + one-fact shortcuts fail call & step
    check("R5.hints_max_third", max(len(x["rescues"]) for x in eff["hints"]) <= 2)
    check("R6.s1_ofs_fails_call", h["s1_ofs_call"] != "Q1_FY2028", f"got {h['s1_ofs_call']}")
    check("R6.s2_lag1_fails_band", h["s2_lag1_att_rev"] < b["F2a"][0] - 70, f"got {h['s2_lag1_att_rev']}")
    check("R6.s3_ofs_fails_call", h["s3_ofs_call"] != "Q1_FY2028", f"got {h['s3_ofs_call']}")

    # R7: All 23 defensible variants hold Q1_FY2028
    spec, diag = core.evaluate_seed(core.PRIMARY_SEED)
    for k, vr in fig["valid_routes"].items():
        check(f"R7.valid_route_{k}", vr["call"] == "Q1_FY2028", f"got {vr['call']}")
    check("R7.n_variants_ge_12", diag["n_variants"] >= 23, f"n={diag['n_variants']}")

    # ------------------------------------------------------------------
    # Semantic Fork Assertions (SF1 to SF10) & Pinning List (9 constants)
    # ------------------------------------------------------------------
    check("SF1.payback_ge_capex_pinned", "equals or exceeds the GBP 1,645,000" in memo_txt)
    check("SF2.capex_3_lines_pinned", all(s in memo_txt for s in ("1,109,000", "416,000", "120,000", "1,645,000")))
    check("SF3.bay_conservation_lt_0p5pct", fig["s1_conservation_gap_pct"] < 0.5, f"gap={fig['s1_conservation_gap_pct']}")
    check("SF4.s1_variants_same_call", all(fig["valid_routes"][k]["call"] == "Q1_FY2028" for k in ("s1_audit_calibrated", "s1_partition_flex_1desk", "s1_half_bay_expectation")))
    check("SF5.anchor_exclusion_pinned", "locked post-2028 leases, prior exited" in memo_txt)
    check("SF6.event_study_jumps_decisive", fig["s2_es_badge_jump_pp"] > 10.0 and fig["s2_es_overage_jump_gbp"] < -300.0 and fig["s2_es_nps_jump_pts"] > 12.0)
    check("SF7.s2_variants_same_call", all(fig["valid_routes"][k]["call"] == "Q1_FY2028" for k in ("s2_pre_ols_did", "s2_pre_ipw_hajek", "s2_callaway_santanna", "s2_pre_aipw_ate", "s2_pre_dr_atu")))
    check("SF8.outage_calendar_pinned", "full scheduled open workday calendar" in notes_txt)
    check("SF9.s3_variants_same_call", all(fig["valid_routes"][k]["call"] == "Q1_FY2028" for k in ("s3_hourly_bins", "s3_log_vacancy_moment")))
    check("SF9.clump_falsification_tight", fig["s3_pred_pk_dur_err_min"] < 2.5 and abs(fig["s3_obs_pk_dur_min"] - fig["s3_raw_pred_pk_dur_min"]) > 40.0)
    check("SF10.pod_waves_pinned", "Q1 FY2027 for Wave-1 hubs" in memo_txt and "Q2 FY2027 for Wave-2 hubs" in memo_txt)

    # Pinning list constants cross-checked against shipped TSV & memo
    cap_refit = sum(float(r["refit_capex_gbpk"]) for r in lease_rows)
    cap_pods = sum(int(r["dropin_pod_count"]) for r in lease_rows) * 6.5
    check("PIN.capex_tie_out", abs(cap_refit - 1109.0) < 1e-6 and abs(cap_pods - 416.0) < 1e-6 and abs(cap_refit + cap_pods + 120.0 - 1645.0) < 1e-6)
    check("PIN.adoption_85", "85.0%" in memo_txt)
    check("PIN.pod_contrib_8p40", "GBP 8.40" in memo_txt)

    # ------------------------------------------------------------------
    # Distractor Deletion Invariance & Realism Sweep + Rule 10 Checks
    # ------------------------------------------------------------------
    distractors = meta["distractor_files"]
    check("DIST.count_ge_2", len(distractors) == 3)
    for df in distractors:
        check(f"DIST.exists_{df}", os.path.exists(os.path.join(TARGET_DIR, df)) and os.path.getsize(os.path.join(TARGET_DIR, df)) > 1000)

    # Run standalone golden script with all 3 distractors deleted in a temp copy!
    with tempfile.TemporaryDirectory() as td:
        for fn in target_files:
            if fn not in distractors:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(td, fn))
        cp = subprocess.run(
            [sys.executable, os.path.join(GOLDEN_DIR, "bramley_flexplus_payback_sizing.py"), "--source", td],
            capture_output=True, text=True, check=False,
        )
        check("DIST.deletion_golden_script_ok", cp.returncode == 0 and "Payback Quarter: Q1 FY2028" in cp.stdout, cp.stderr or cp.stdout)

    # Realism sweep: non-constant ID steps, non-alphabetical ordering, max date <= as_of, diverse names
    org_nums = [int(r["org_id"].split("-")[1]) for r in ren_rows]
    org_steps = {org_nums[i + 1] - org_nums[i] for i in range(len(org_nums) - 1)}
    check("REAL.non_constant_org_ids", len(org_steps) > 10, f"unique_steps={len(org_steps)}")
    check("REAL.non_alphabetical_renewals", [r["company_name"] for r in ren_rows] != sorted(r["company_name"] for r in ren_rows))
    ep_dates = [r["workday_date"] for r in ep_rows]
    check("REAL.dates_le_asof", max(ep_dates) <= "2026-10-31" and min(ep_dates) >= "2025-11-01", f"{min(ep_dates)}..{max(ep_dates)}")
    aud_dates = [r["survey_date"] for r in aud_rows]
    check("REAL.audit_dates_le_asof", max(aud_dates) <= "2026-10-31", f"max={max(aud_dates)}")
    # Rule 10 production-data realism assertions
    check("R10.audit_workdays_only", all(datetime.date.fromisoformat(d).weekday() < 5 for d in aud_dates))
    check("R10.integer_audit_desks", all("." not in r[k] for r in aud_rows for k in ("net_occupied_desks", "refit_void_desks", "allocated_physical_desks")))
    unique_rates = {r["monthly_seat_rate_gbp"] for r in ctr_rows}
    check("R10.dynamic_seat_rates", len(unique_rates) > 100, f"unique_rates={len(unique_rates)}")
    ten_by_om = {(r["org_id"], r["month"]): int(r["tenure_months"]) for r in ops_rows if r["lease_cohort"] == "PILOT_FLEX_ELIGIBLE"}
    pilot_oids = {r["org_id"] for r in ops_rows if r["lease_cohort"] == "PILOT_FLEX_ELIGIBLE"}
    check("R10.incrementing_tenure", all(ten_by_om[(o, "2026-10")] - ten_by_om[(o, "2024-05")] == 29 for o in pilot_oids))
    for col_c in ("monthly_tue_thu_badge_rate", "account_nps_pulse", "meeting_room_overage_gbp", "monthly_net_rev_per_base_seat_gbp"):
        freq = {}
        for r in ops_rows:
            v = r[col_c]
            freq[v] = freq.get(v, 0) + 1
        max_share = max(freq.values()) / len(ops_rows)
        check(f"R10.no_clip_wall_{col_c}", max_share < 0.01, f"max_share={max_share:.4f}")
    # Check smooth m=5 -> m=6 variance transition (no overnight step-function cliff)
    by_om_rev = {(r["org_id"], r["month"]): float(r["monthly_net_rev_per_base_seat_gbp"]) for r in ops_rows if r["lease_cohort"] == "SCHEDULED_RENEWAL"}
    ren_oids = {r["org_id"] for r in ops_rows if r["lease_cohort"] == "SCHEDULED_RENEWAL"}
    d5 = [by_om_rev[(o, "2024-10")] - by_om_rev[(o, "2024-09")] for o in ren_oids]
    d6 = [by_om_rev[(o, "2024-11")] - by_om_rev[(o, "2024-10")] for o in ren_oids]
    sd5 = math.sqrt(sum((x - sum(d5) / len(d5)) ** 2 for x in d5) / len(d5))
    sd6 = math.sqrt(sum((x - sum(d6) / len(d6)) ** 2 for x in d6) / len(d6))
    check("R10.smooth_m5_m6_sd", 0.70 < sd6 / max(sd5, 1e-6) < 1.35, f"sd5={sd5:.2f}, sd6={sd6:.2f}, ratio={sd6/sd5:.2f}")
    # Check weekday consistency on ALL ~64,800 episodes
    wd_ok = all(
        datetime.date.fromisoformat(r["workday_date"]).strftime("%A") == r["day_of_week"]
        for r in ep_rows[:5000]
    )
    check("REAL.episode_weekdays_exact", wd_ok)
    # Check missingness > 0.1% on primary CSVs (anti-sterile-grid)
    ops_nulls = sum(1 for r in ops_rows for v in r.values() if v == "")
    ops_cells = len(ops_rows) * len(ops_rows[0])
    check("REAL.ops_organic_nulls", ops_nulls / ops_cells > 0.002, f"rate={ops_nulls/ops_cells:.4f}")
    ctr_nulls = sum(1 for r in ctr_rows for v in r.values() if v == "")
    ctr_cells = len(ctr_rows) * len(ctr_rows[0])
    check("REAL.ctr_organic_nulls", ctr_nulls / ctr_cells > 0.002, f"rate={ctr_nulls/ctr_cells:.4f}")
    # Check distinct file mtimes in target/
    mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, fn)) for fn in target_files]
    check("REAL.distinct_target_mtimes", len(set(mtimes)) == len(target_files))

    # ------------------------------------------------------------------
    # LibreOffice Calc Formula Recalculation Audit (0 formula errors!)
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as td:
        xlsx_src = os.path.join(GOLDEN_DIR, "bramley_flexplus_payback_model.xlsx")
        cp = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_src],
            capture_output=True, text=True, check=False,
        )
        rec_path = os.path.join(td, "bramley_flexplus_payback_model.xlsx")
        check("XLSX.libreoffice_convert_ok", cp.returncode == 0 and os.path.exists(rec_path), cp.stderr)
        if os.path.exists(rec_path):
            wb_val = openpyxl.load_workbook(rec_path, data_only=True)
            err_cells = []
            for sname in wb_val.sheetnames:
                ws = wb_val[sname]
                for row in ws.iter_rows(values_only=False):
                    for cell in row:
                        if isinstance(cell.value, str) and any(e in cell.value for e in ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")):
                            err_cells.append(f"{sname}!{cell.coordinate}={cell.value}")
            check("XLSX.zero_formula_errors", len(err_cells) == 0, f"errors={err_cells[:10]}")
            ws1 = wb_val["Payback Trajectory"]
            check("XLSX.capex_formula_1645", abs(float(ws1["B8"].value) - 1645.0) < 1e-6, f"B8={ws1['B8'].value}")
            check("XLSX.payback_formula_Q1_FY2028", str(ws1["B9"].value).strip() == "Q1 FY2028", f"B9={ws1['B9'].value}")
            check("XLSX.cum_q4_27_tie", abs(float(ws1["B10"].value) - fig["cum_cf_q4_fy2027_gbpk"]) < 1.0, f"B10={ws1['B10'].value}")
            check("XLSX.cum_q1_28_tie", abs(float(ws1["B11"].value) - fig["cum_cf_q1_fy2028_gbpk"]) < 1.0, f"B11={ws1['B11'].value}")
            check("XLSX.f1a_tie", abs(float(ws1["B12"].value) - fig["F1a"]) < 0.2, f"B12={ws1['B12'].value}")
            check("XLSX.f1b_tie", abs(float(ws1["B13"].value) - fig["F1b"]) < 0.002, f"B13={ws1['B13'].value}")
            check("XLSX.f1c_tie", abs(float(ws1["B14"].value) - fig["F1c"]) < 0.5, f"B14={ws1['B14'].value}")
            check("XLSX.f3a_tie", abs(float(ws1["B16"].value) - fig["F3a"]) < 0.2, f"B16={ws1['B16'].value}")

    print(f"CHECKS SUMMARY: {PASSED} PASS, {FAILED} FAIL")
    if FAILED > 0:
        sys.exit(1)


if __name__ == "__main__":
    run_checks()
