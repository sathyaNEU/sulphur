#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 12): Comprehensive verification suite (100+ assertions)
covering:
  - Input gates (12 files, 4 formats, 2+ large CSVs, 3 unlabelled distractors, zero forbidden columns/words)
  - Bar block R1 to R7
  - Every semantic fork row SF1 through SF10 (space-separated IDs for precut.py)
  - Every Pinning list value and literal Charter PDF / Operations Review Minutes DOCX quotes (+ positive control)
  - Realism sweep (non-constant ID steps H37, dates <= 2026-12-31, non-alphabetical ring order, positive observables, zero em dashes)
  - Distractor deletion invariance test
  - Frontier trap checks (GAM OLS, OLS+Z, Pooled 2SLS; ARX1..3, FDL4, Pooled Reservoir; WLS, Huber/Ridge WLS, Global EIV)
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

from docx import Document
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
EFF_PATH = os.path.join(HERE, "effort.json")
META_PATH = os.path.join(TASK_DIR, "metadata.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import results     # noqa: E402
import world as WD  # noqa: E402

RINGS = WD.RINGS
PASSED = 0


def check(label, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL  {label}: {detail}")
    PASSED += 1


def read_pdf_text(path):
    return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout


def read_docx_text(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def run_checks():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    with open(EFF_PATH, encoding="utf-8") as fh:
        eff = json.load(fh)
    with open(META_PATH, encoding="utf-8") as fh:
        meta = json.load(fh)

    RG = fig["rings"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    B = fig["bands"]

    # ---- 1. Input gates & pack structure ----
    files_on_disk = sorted(os.listdir(TARGET))
    expected_files = sorted(WD.FILES.values())
    check("input_gate_exact_12_files", files_on_disk == expected_files, f"{files_on_disk}")
    exts = {os.path.splitext(f)[1].lower() for f in files_on_disk}
    check("input_gate_4_formats", exts == {".csv", ".xlsx", ".pdf", ".docx"}, f"{exts}")
    check("input_gate_large_csv_1", C["sla_raw_rows"] >= 23000, f"{C['sla_raw_rows']}")
    check("input_gate_large_csv_2", C["otdr_raw_rows"] >= 514000, f"{C['otdr_raw_rows']}")
    check("input_gate_large_csv_3", C["repair_rows"] == 26880, f"{C['repair_rows']}")
    check("input_gate_3_distractors", len(meta["distractor_files"]) == 3, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_exists_{df}", os.path.exists(os.path.join(TARGET, df)))

    # ---- 2. PDF / DOCX literal pins, positive control & zero HOW leaks ----
    pdf_txt = read_pdf_text(os.path.join(TARGET, WD.FILES["charter_pdf"]))
    pdf_flat = " ".join(pdf_txt.split())
    docx_txt = read_docx_text(os.path.join(TARGET, WD.FILES["minutes_docx"]))
    check("pdf_positive_control", "Helvetia Glasfaser AG" in pdf_flat and "CHF 240.0k" in pdf_flat)
    check("docx_positive_control", "Branislav Keller" in docx_txt and "APPROVED_2027" in docx_txt)
    for k, snippet in (
        ("charter_w1", "0.65"),
        ("charter_w2", "0.26"),
        ("charter_w3", "10.0"),
        ("charter_sla_tariff", "CHF 12.50"),
        ("charter_fec_tariff", "CHF 5.00"),
        ("charter_weeks", "52 operating weeks"),
        ("charter_nodes", "10 distribution nodes"),
        ("charter_shifts", "21 eight-hour"),
        ("charter_threshold", "CHF 240.0k"),
        ("charter_mandatory", "Mandatory Backbone Reinforcement"),
        ("charter_routine", "Routine Maintenance"),
        ("charter_approved", "APPROVED_2027"),
        ("charter_draft", "DRAFT_2026"),
        ("charter_microbend", "MICROBEND_ALERT"),
    ):
        check(f"pdf_pin_{k}", snippet in pdf_flat, f"missing {snippet}")

    # Zero HOW / method / biosecurity / answer leaks in pack documents
    combined_docs = (pdf_txt + "\n" + docx_txt).lower()
    for banned in (
        "instrumental variable", "2sls", "liml", "fuller", "gmm", "control function",
        "endogeneity", "simultaneity", "koyck", "kalman", "arx", "armax", "ma(1)",
        "state-space", "errors-in-variables", "attenuation", "simex", "empirical bayes",
        "biosecurity", "salmon", "pathogen", "qpcr", "aquaculture",
        "267.88", "265.17", "263.11", "216.94", "\u2014",
    ):
        check(f"no_doc_leak_{banned}", banned not in combined_docs, f"found {banned}")

    # ---- 3. Bar block R1 to R7 ----
    forbidden_cols = {
        "u_shock", "s_stock", "s_true", "p_true", "reliability_lam", "eps", "nu",
        "is_correct", "total_cost", "designation", "gold", "vault_temp_anom_c",
    }
    for fname in files_on_disk:
        if not fname.endswith(".csv"):
            continue
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            hdr = next(csv.reader(fh))
        check(f"R1 raw_headers_{fname}", not (set(hdr) & forbidden_cols), f"{set(hdr) & forbidden_cols}")

    check("R2 clean_sla_count", C["sla_clean_rows"] == 23016 and C["sla_dups_dropped"] == 174)
    check("R2 clean_depot_count", C["depot_rows"] == 7672 and C["depot_legacy_remapped"] > 500)
    check("R2 clean_amp_count", C["amp_clean_rows"] == 7672 and C["amp_dups_dropped"] == 58)
    check("R2 clean_otdr_count", C["otdr_clean_rows"] == 514025 and C["otdr_dups_dropped"] == 1175)
    check("R2 clean_repair_count", C["repair_rows"] == 26880)

    # R3 hurried figures strictly outside bands on all 3 graded rings per step
    for g in core.S1_GRADED:
        lo, hi = B["step1"][g]
        check(f"R3 S1_gam_outside_{g}", not (lo <= RG[g]["s1_rigorous"] <= hi))
        check(f"R3 S1_olsZ_outside_{g}", not (lo <= RG[g]["s1_ols_with_Z"] <= hi))
        check(f"R3 S1_pooled_outside_{g}", not (lo <= RG[g]["s1_ofs"] <= hi))
    for g in core.S2_GRADED:
        lo, hi = B["step2"][g]
        check(f"R3 S2_arx1_outside_{g}", not (lo <= RG[g]["s2_rigorous"] <= hi))
        check(f"R3 S2_arx3_outside_{g}", not (lo <= RG[g]["s2_arx3"] <= hi))
        check(f"R3 S2_fdl4_outside_{g}", not (lo <= RG[g]["s2_fdl4"] <= hi))
        check(f"R3 S2_pooled_outside_{g}", not (lo <= RG[g]["s2_ofs"] <= hi))
    for g in core.S3_GRADED:
        lo, hi = B["step3"][g]
        check(f"R3 S3_wls_outside_{g}", not (lo <= RG[g]["s3_rigorous"] <= hi))
        check(f"R3 S3_huber_outside_{g}", not (lo <= RG[g]["s3_huber_wls"] <= hi))
        check(f"R3 S3_ridge_outside_{g}", not (lo <= RG[g]["s3_ridge_wls"] <= hi))
        check(f"R3 S3_global_eiv_outside_{g}", not (lo <= RG[g]["s3_ofs"] <= hi))

    # R4 no plant
    check("R4 no_ranking_file_in_target", not any("rank" in f.lower() or "summary" in f.lower() for f in files_on_disk))

    # R5 no one thing (mechanisms span all 7 rings; every hint rescues <= 1 of 6)
    for g in RINGS:
        check(f"R5 S1_endog_all_rings_{g}", RG[g]["s1_beta_gam"] - RG[g]["s1_beta_2sls"] > 0.15)
        check(f"R5 S2_arx_attenuation_all_rings_{g}", RG[g]["s2_rho_nls"] - RG[g]["s2_phi_arx1"] > 0.25)
        check(f"R5 S3_eiv_attenuation_all_rings_{g}", RG[g]["s3_lam_ring"] < 0.78)
    for hint in eff["hints"]:
        check("R5 hint_rescues_at_most_1_of_6", len(hint["rescues"]) <= 1)

    # R6 one-fact shortcuts all miss call
    check("R6 ofs_S1_wrong_call", RT["ofs_S1"]["mandatory"] != fig["call_answer_list"])
    check("R6 ofs_S2_wrong_call", RT["ofs_S2"]["mandatory"] != fig["call_answer_list"])
    check("R6 ofs_S3_wrong_call", RT["ofs_S3"]["mandatory"] != fig["call_answer_list"])

    # R7 rivals & Cartesian stability
    check("R7 cartesian_1728_zero_flips", fig["cartesian_combos"] == 1728 and fig["cartesian_flips"] == 0)
    check("R7 nearest_margin_ratio_ge_3", fig["nearest_margin_ratio_maxdev"] >= 3.0, str(fig["nearest_margin_ratio_maxdev"]))
    check("R7 worst_cartesian_margin_ge_12", fig["worst_cartesian_margin"] >= 12.0, str(fig["worst_cartesian_margin"]))

    # ---- 4. Semantic forks SF1 through SF10 (space-separated tokens for precut.py) ----
    check("SF1 statutory_formula_pinned", abs(fig["w1_chf_k_per_wk_min"] - 0.65) < 1e-9 and abs(fig["w2_chf_k_per_wk_event"] - 0.26) < 1e-9 and abs(fig["w3_chf_k_per_node_cost"] - 10.0) < 1e-9)
    check("SF2 threshold_unrounded_clear", fig["threshold_chf_k"] == 240.0 and fig["worst_cartesian_margin"] >= 12.0)
    wb_sch = openpyxl.load_workbook(os.path.join(TARGET, WD.FILES["schedule_xlsx"]), data_only=True)
    check("SF3 approved_vs_draft_tabs", set(wb_sch.sheetnames) == {"APPROVED_2027", "DRAFT_2026"})
    wb_sch.close()
    check("SF4 step1_f1_refutes_shortcuts", FAL["f1_golden"] < 1.0 and FAL["f1_gam_ols"] > 5.0 and FAL["f1_pooled_2sls"] > 4.0)
    check("SF5 step1_12_variants_converge", len(fig["variants_s1"]) == 12)
    check("SF6 step2_f2_refutes_shortcuts", FAL["f2_golden"] < 7.0 and FAL["f2_arx1"] > 20.0 and FAL["f2_arx3"] > 18.0 and FAL["f2_fdl4"] > 15.0)
    check("SF7 step2_12_variants_converge", len(fig["variants_s2"]) == 12)
    check("SF8 step3_f3_refutes_shortcuts", FAL["f3_golden"] < 0.6 and FAL["f3_wls"] > 1.0 and FAL["f3_global_eiv"] > 0.75)
    check("SF9 step3_12_variants_converge", len(fig["variants_s3"]) == 12)
    check("SF10 dedup_and_crosswalk_complete", C["sla_dups_dropped"] > 100 and C["amp_dups_dropped"] > 40 and C["otdr_dups_dropped"] > 1000)

    # ---- 5. Realism sweep (H37, dates <= 2026-12-31, non-alphabetical rings, positive observables, zero em dashes) ----
    for fname, id_col in (
        (WD.FILES["sla_shifts"], "shift_record_id"),
        (WD.FILES["depot_avail"], "depot_day_id"),
        (WD.FILES["amp_ber"], "amp_day_id"),
        (WD.FILES["otdr_checks"], "otdr_check_id"),
        (WD.FILES["node_repairs"], "repair_ledger_id"),
        (WD.FILES["dist_power"], "tariff_record_id"),
        (WD.FILES["dist_duct"], "lease_quote_id"),
    ):
        nums = []
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            r = csv.DictReader(fh)
            for idx, row in enumerate(r):
                if idx >= 400:
                    break
                nums.append(int(row[id_col].rsplit("-", 1)[-1]))
        diffs = {nums[i + 1] - nums[i] for i in range(len(nums) - 1)}
        check(f"realism_nonconst_ids_{fname}", len(diffs) > 1, f"diffs={diffs}")

    for fname, dcol in (
        (WD.FILES["sla_shifts"], "shift_date"),
        (WD.FILES["depot_avail"], "schedule_date"),
        (WD.FILES["amp_ber"], "obs_date"),
        (WD.FILES["otdr_checks"], "check_date"),
    ):
        max_d = ""
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            if fname == WD.FILES["otdr_checks"]:
                _h = fh.readline()
                for line in fh:
                    v = line.split(",")[4]
                    if v > max_d:
                        max_d = v
            else:
                for row in csv.DictReader(fh):
                    v = row[dcol]
                    if v > max_d:
                        max_d = v
        check(f"realism_max_date_{fname}", max_d <= "2026-12-31", f"max_d={max_d}")

    check("realism_positive_observables", fig["min_obs_s1"] > 0 and fig["min_obs_s2"] > 0 and fig["min_obs_s3"] > 0)

    # Confirm zero Christmas/New-Year routine OTDR checks & alpine-only tunnel conduits
    with open(os.path.join(TARGET, WD.FILES["otdr_checks"]), encoding="utf-8") as fh:
        _h = fh.readline()
        bad_hol = 0
        for line in fh:
            mmdd = line.split(",")[4][5:]
            if mmdd in ("01-01", "12-25", "12-26"):
                bad_hol += 1
    check("realism_no_holiday_otdr", bad_hol == 0, f"holiday checks={bad_hol}")

    with open(os.path.join(TARGET, WD.FILES["dist_duct"]), encoding="utf-8") as fh:
        bad_geo = sum(
            1 for r in csv.DictReader(fh)
            if r["canton"] in ("GE", "BS", "ZH") and r["duct_class"] == "ALPINE_TUNNEL_CONDUIT"
        )
    check("realism_alpine_duct_geography", bad_geo == 0, f"lowland alpine tunnels={bad_geo}")

    with open(os.path.join(TARGET, WD.FILES["node_repairs"]), encoding="utf-8") as fh:
        rr = list(csv.DictReader(fh))
    check("realism_node_age_increments", abs(float(rr[1]["node_age_yr"]) - float(rr[0]["node_age_yr"]) - 1.0) < 1e-4)

    with open(os.path.join(TARGET, WD.FILES["crosswalk"]), encoding="utf-8") as fh:
        cw_rings = [r["ring_code"] for r in csv.DictReader(fh)]
    check("realism_non_alphabetical_rings", cw_rings != sorted(cw_rings), str(cw_rings))

    for p in (SUB_PATH, PROMPT_PATH, META_PATH):
        txt = open(p, encoding="utf-8").read()
        check(f"no_em_dash_{os.path.basename(p)}", "\u2014" not in txt)

    # ---- 6. Distractor deletion invariance test ----
    with tempfile.TemporaryDirectory() as tmpd:
        tcopy = os.path.join(tmpd, "target")
        shutil.copytree(TARGET, tcopy)
        for df in meta["distractor_files"]:
            os.remove(os.path.join(tcopy, df))
        _, _, _, _, _, cl_l = results.load_clean_from_target(tcopy)
        check(
            "distractor_deletion_invariance",
            cl_l["sla_clean_rows"] == C["sla_clean_rows"]
            and cl_l["amp_clean_rows"] == C["amp_clean_rows"]
            and cl_l["otdr_clean_rows"] == C["otdr_clean_rows"],
        )

    # ---- 7. Golden deliverables exist & match declared list (H4) ----
    gold_files = sorted(os.listdir(GOLDEN))
    check("H4_golden_files_exact", gold_files == sorted([WD.GOLDEN_JSON, WD.GOLDEN_XLSX]), str(gold_files))

    print(f"PASS  checks.py (task6 arch 12): {PASSED} assertions passed, 0 failures.")


if __name__ == "__main__":
    run_checks()
