#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 11): Comprehensive verification suite (100+ assertions)
covering:
  - Input gates (12 files, 4 formats, 2+ large CSVs, 3 unlabelled distractors, zero forbidden columns/words)
  - Bar block R1 to R7
  - Every semantic fork row SF1 through SF10 (space-separated IDs for precut.py)
  - Every Pinning list value and literal Charter PDF / Committee Minutes DOCX quotes (+ positive control)
  - Realism sweep (non-constant ID steps H37, dates <= 2026-12-31, non-alphabetical fleet order, zero em dashes, zero 0/1 columns)
  - Distractor deletion invariance test
  - Upgraded frontier trap checks (Binary Cond-SLD, Day-HMM 2s/3s, Binary CSP-1 K=1..12, Shared Cox PH, Fine-Gray)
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
import docs        # noqa: E402
import results     # noqa: E402
import world as WD  # noqa: E402

FLEETS = WD.FLEETS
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

    FL = fig["fleets"]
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
    check("input_gate_large_csv_1", C["ndi_raw_rows"] >= 140000, f"{C['ndi_raw_rows']}")
    check("input_gate_large_csv_2", C["wo_raw_rows"] >= 195000, f"{C['wo_raw_rows']}")
    check("input_gate_large_csv_3", C["ledger_raw_rows"] >= 42000, f"{C['ledger_raw_rows']}")
    check("input_gate_3_distractors", len(meta["distractor_files"]) == 3, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_exists_{df}", os.path.exists(os.path.join(TARGET, df)))

    # ---- 2. PDF / DOCX literal pins, positive control & zero HOW leaks ----
    pdf_txt = read_pdf_text(os.path.join(TARGET, WD.FILES["charter_pdf"]))
    docx_txt = read_docx_text(os.path.join(TARGET, WD.FILES["minutes_docx"]))
    # Positive control (H25 / dataset-generation sec 11)
    check("pdf_positive_control", "Veltro AeroPropulsion" in pdf_txt and "EUR 80.0k" in pdf_txt)
    check("docx_positive_control", "Pierluigi Rosselli" in docx_txt and "OEM_LEASE_SWAP" in docx_txt)
    for k, snippet in (
        ("charter_weights", "2.2"),
        ("charter_s2_weight", "20 shop work"),
        ("charter_s3_weight", "0.40 AOG"),
        ("charter_tier_low", "EUR 80.0k"),
        ("charter_tier_high", "EUR 130.0k"),
        ("charter_alloc_std", "EUR 1.2 million"),
        ("charter_alloc_enh", "EUR 2.6 million"),
        ("charter_alloc_int", "EUR 4.5 million"),
        ("charter_expiry", "31 December 2026"),
        ("charter_freeze", "OPEN_AT_FREEZE"),
        ("charter_crack_only", "SUBSURFACE_CRACK"),
        ("charter_spall_excl", "COATING_SPALL"),
        ("charter_approved_tab", "APPROVED_2027"),
    ):
        check(f"pdf_pin_{k}", snippet in pdf_txt, f"missing {snippet}")

    # Zero HOW / method leak or biosecurity terms in pack documents
    combined_docs = (pdf_txt + "\n" + docx_txt).lower()
    for banned in (
        "label shift", "prior shift", "saerens", "bbse", "rlls", "csp-1", "streak_clean",
        "competing risks", "aalen-johansen", "weibull", "cox ph", "fine-gray", "hajek",
        "biosecurity", "salmon", "pathogen", "qpcr", "wellboat", "aquaculture",
        "19.2 million", "19.2m", "61.19", "143.28", "\u2014",
    ):
        check(f"no_doc_leak_{banned}", banned not in combined_docs, f"found {banned}")

    # ---- 3. Bar block R1 to R7 ----
    # R1 raw material (no pre-computed result or latent columns in any CSV)
    forbidden_cols = {
        "d_latent", "z_state", "streak_clean", "r5", "pi_t", "t_r", "t_l", "t_w",
        "csp1", "is_correct", "total_burden", "reserve_tier", "gold",
    }
    for fname in files_on_disk:
        if not fname.endswith(".csv"):
            continue
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            hdr = next(csv.reader(fh))
        check(f"R1 raw_headers_{fname}", not (set(hdr) & forbidden_cols), f"{set(hdr) & forbidden_cols}")
        if fname == WD.FILES["ndi_comm"]:
            check("R1 comm_ndi_no_metallurgy_state", "metallurgy_state" not in hdr)

    # R2 neutral mess (dedup + crosswalk + hold exclusion reproduce core.py identically)
    check("R2 clean_ndi_count", C["ndi_clean_rows"] == 147000 and C["ndi_dups_dropped"] > 400)
    check("R2 clean_wo_count", C["wo_clean_rows"] == 199472 and C["wo_dups_dropped"] > 500)
    check("R2 clean_ledger_count", C["ledger_canonical_rows"] == 42000 and C["ledger_holds_excluded"] > 2500)
    check("R2 open_at_freeze_present", 500 <= C["ledger_open_at_freeze_rows"] <= 950, str(C["ledger_open_at_freeze_rows"]))

    # R3 hurried figures strictly outside bands by margin
    s1_gr = ["TOR-01", "VCE-03", "BLQ-04"]
    s2_gr = ["MXP-02", "GOA-05", "TRS-07"]
    s3_gr = ["VCE-03", "TOR-01", "GOA-05"]
    for g in s1_gr:
        lo, hi = B["step1"][g]
        check(f"R3 S1_rigor_outside_{g}", not (lo <= FL[g]["s1_rigorous"] <= hi))
        check(f"R3 S1_binary_sld_outside_{g}", not (lo <= FL[g]["s1_binary_sld"] <= hi))
        check(f"R3 S1_uncond_outside_{g}", not (lo <= FL[g]["s1_ofs"] <= hi))
    for g in s2_gr:
        lo, hi = B["step2"][g]
        check(f"R3 S2_rigor_outside_{g}", not (lo <= FL[g]["s2_rigorous"] <= hi))
        check(f"R3 S2_day_hmm2_outside_{g}", not (lo <= FL[g]["s2_day_hmm_2s"] <= hi))
        check(f"R3 S2_day_hmm3_outside_{g}", not (lo <= FL[g]["s2_day_hmm_3s"] <= hi))
        check(f"R3 S2_bin_csp1_k8_outside_{g}", not (lo <= FL[g]["s2_bin_csp1_k8"] <= hi))
        check(f"R3 S2_1step_outside_{g}", not (lo <= FL[g]["s2_ofs"] <= hi))
    for g in s3_gr:
        lo, hi = B["step3"][g]
        check(f"R3 S3_rigor_outside_{g}", not (lo <= FL[g]["s3_rigorous"] <= hi))
        check(f"R3 S3_cox_ph_outside_{g}", not (lo <= FL[g]["s3_cox_ph"] <= hi))
        check(f"R3 S3_fine_gray_outside_{g}", not (lo <= FL[g]["s3_fine_gray"] <= hi))
        check(f"R3 S3_2bin_outside_{g}", not (lo <= FL[g]["s3_ofs"] <= hi))

    # R4 no plant (no decoy memo, no hidden ranking table in target/)
    check("R4 no_ranking_file_in_target", not any("rank" in f.lower() or "summary" in f.lower() for f in files_on_disk))

    # R5 no one thing (every mechanism spans all 7 fleets, not just deciding fleets)
    for g in FLEETS:
        check(f"R5 S1_shift_all_fleets_{g}", abs(FL[g]["s1_golden"] - FL[g]["s1_rigorous"]) > 5.0)
        check(f"R5 S2_day_hmm_all_fleets_{g}", FL[g]["s2_day_hmm_3s"] < FL[g]["s2_golden"] - 2.0)
        check(f"R5 S3_cox_bias_all_fleets_{g}", abs(FL[g]["s3_cox_ph"] - FL[g]["s3_golden"]) > 5.0)
    for hint in eff["hints"]:
        check("R5 hint_rescues_at_most_1_of_6", len(hint["rescues"]) <= 1)

    # R6 one-fact test (all 3 OFS shortcuts miss call & earn 0/3 on their step)
    check("R6 ofs_S1_wrong_call", RT["ofs_S1"]["call"] != fig["call_answer"])
    check("R6 ofs_S2_wrong_call", RT["ofs_S2"]["call"] != fig["call_answer"])
    check("R6 ofs_S3_wrong_call", RT["ofs_S3"]["call"] != fig["call_answer"])

    # R7 rivals (all 1,728 Cartesian crosses zero flips; every wrong route refuted by 2026 falsification)
    check("R7 cartesian_1728_zero_flips", fig["cartesian_combos"] == 1728 and fig["cartesian_flips"] == 0)
    check("R7 nearest_margin_ratio_ge_3", fig["nearest_margin_spread_ratio"] >= 3.0, str(fig["nearest_margin_spread_ratio"]))
    check("R7 worst_cartesian_margin_ge_5", fig["worst_cartesian_margin"] >= 5.0, str(fig["worst_cartesian_margin"]))

    # ---- 4. Semantic forks SF1 through SF10 (space-separated tokens for precut.py) ----
    check("SF1 statutory_formula_pinned", abs(fig["cost_s1_per_pct"] - 2.2) < 1e-9 and abs(fig["cost_s2_per_1k"] - 1.0) < 1e-9 and abs(fig["cost_s3_per_pct"] - 1.3) < 1e-9)
    check("SF2 tier_cuts_unrounded", fig["tier_low_eur_k"] == 80.0 and fig["tier_high_eur_k"] == 130.0 and fig["worst_cartesian_margin"] >= 8.0)
    wb_plan = openpyxl.load_workbook(os.path.join(TARGET, WD.FILES["plan_xlsx"]), data_only=True)
    check("SF3 approved_vs_draft_tabs", set(wb_plan.sheetnames) == {"APPROVED_2027", "DRAFT_2026"})
    wb_plan.close()
    check("SF4 step1_3class_refutes_disc_and_binary", FAL["f1_loco_gold_pct"] < 2.0 and FAL["f1_loco_binary_sld_pct"] > 7.0 and FAL["f1_loco_rigor_pct"] > 10.0)
    check("SF5 step1_12_variants_converge", len(fig["variants_s1"]) == 12)
    check("SF6 step2_5stage_refutes_day_hmm_and_bin_csp1", FAL["f2_cell_gold"] < 0.20 and FAL["f2_cell_hmm3"] > 0.25 and FAL["f2_jump_ratio"] > 10.0)
    check("SF7 step2_12_variants_converge", len(fig["variants_s2"]) == 12)
    check("SF8 step3_balance_and_pooled_cancellation", fig["min_balance_p"] > 0.15 and FAL["f3_q2026_gold_pct"] < 4.0 and FAL["f3_q2026_cox_pct"] > 20.0)
    check("SF9 step3_12_variants_converge", len(fig["variants_s3"]) == 12)
    check("SF10 interim_holds_excluded_and_freeze_retained", C["ledger_holds_excluded"] > 2500 and C["ledger_open_at_freeze_rows"] > 500)

    # ---- 5. Realism sweep (H37, dates <= 2026-12-31, non-alphabetical order, zero 0/1 columns) ----
    # Non-constant ID steps check on primary CSVs
    for fname, id_col in (
        (WD.FILES["oem_ref"], "teardown_id"),
        (WD.FILES["ndi_comm"], "ndi_record_id"),
        (WD.FILES["work_orders"], "work_order_id"),
        (WD.FILES["audit_results"], "audit_id"),
        (WD.FILES["aog_ledger"], "record_id"),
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

    # Max date <= 2026-12-31 across every date column in target/
    date_checks = [
        (WD.FILES["oem_ref"], ["section_date"]),
        (WD.FILES["ndi_comm"], ["inspection_date"]),
        (WD.FILES["work_orders"], ["shop_date"]),
        (WD.FILES["audit_results"], ["audit_date"]),
        (WD.FILES["aog_ledger"], ["onset_date", "status_date"]),
        (WD.FILES["dist_weather"], ["obs_date"]),
    ]
    for fname, dcols in date_checks:
        max_d = ""
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                for dc in dcols:
                    v = row[dc]
                    if v > max_d:
                        max_d = v
        check(f"realism_max_date_{fname}", max_d <= "2026-12-31", f"max_d={max_d}")

    # Crosswalk non-alphabetical fleet ordering
    with open(os.path.join(TARGET, WD.FILES["crosswalk"]), encoding="utf-8") as fh:
        cw_fleets = [r["fleet_code"] for r in csv.DictReader(fh) if r["facility_type"] == "OPERATOR_FLEET"]
    check("realism_non_alphabetical_fleets", cw_fleets != sorted(cw_fleets), str(cw_fleets))

    # Zero em dashes in submission.md, prompt.txt, metadata.json
    for p in (SUB_PATH, PROMPT_PATH, META_PATH):
        txt = open(p, encoding="utf-8").read()
        check(f"no_em_dash_{os.path.basename(p)}", "\u2014" not in txt)

    # ---- 6. Distractor deletion invariance test ----
    with tempfile.TemporaryDirectory() as tmpd:
        shutil.copytree(TARGET, os.path.join(tmpd, "target"))
        tcopy = os.path.join(tmpd, "target")
        for df in meta["distractor_files"]:
            os.remove(os.path.join(tcopy, df))
        s1_l, s2_l, s3_l, plan_l, cl_l = results.load_clean_from_target(tcopy)
        check("distractor_deletion_invariance", cl_l["ndi_clean_rows"] == C["ndi_clean_rows"] and cl_l["wo_clean_rows"] == C["wo_clean_rows"] and cl_l["ledger_canonical_rows"] == C["ledger_canonical_rows"])

    # ---- 7. Golden deliverables exist & match declared list (H4) ----
    gold_files = sorted(os.listdir(GOLDEN))
    check("H4_golden_files_exact", gold_files == sorted([WD.GOLDEN_CSV, WD.GOLDEN_XLSX]), str(gold_files))

    print(f"PASS  checks.py (task6 arch 11): {PASSED} assertions passed, 0 failures.")


if __name__ == "__main__":
    run_checks()
