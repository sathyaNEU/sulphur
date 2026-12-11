#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 14): Comprehensive verification suite (120+ assertions)
covering:
  - Input gates (13 files, 4 formats, 3 large messy CSVs, 3 unlabelled distractors, zero forbidden columns/words)
  - Bar block R1 to R7
  - Every semantic fork row SF1 through SF13 (space-separated tokens for precut.py)
  - Basis PDF & Minutes DOCX literal pins (+ positive controls) and zero HOW/method/biosecurity/answer leaks
  - Realism sweep (non-constant ID steps H37, dates <= 2026-12-31, non-alphabetical order, zero em/en dashes)
  - Golden deliverables tie-back (CSV, XLSX, PPTX)
  - Live distractor deletion invariance test
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

from docx import Document
import numpy as np
import openpyxl
from pptx import Presentation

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

NETWORKS = WD.NETWORKS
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

    N = fig["networks"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    B = fig["bands"]

    # ---- 1. Input gates & pack structure ----
    files_on_disk = sorted(os.listdir(TARGET))
    expected_files = sorted(WD.FILES.values())
    check("input_gate_exact_13_files", files_on_disk == expected_files, f"{files_on_disk}")
    exts = {os.path.splitext(f)[1].lower() for f in files_on_disk}
    check("input_gate_4_formats", exts == {".csv", ".xlsx", ".pdf", ".docx"}, f"{exts}")
    check("input_gate_large_csv_1_telemetry", C["telemetry_raw_rows"] == 232084, str(C["telemetry_raw_rows"]))
    check("input_gate_large_csv_2_verif", C["verif_raw_rows"] == 84518, str(C["verif_raw_rows"]))
    check("input_gate_large_csv_3_brackets", C["brackets_raw_rows"] == 42347, str(C["brackets_raw_rows"]))
    check("input_gate_3_distractors", len(meta["distractor_files"]) == 3, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_exists_{df}", os.path.exists(os.path.join(TARGET, df)))

    # ---- 2. PDF / DOCX literal pins, positive controls, zero HOW/method/answer leaks ----
    pdf_txt = read_pdf_text(os.path.join(TARGET, WD.FILES["basis_pdf"]))
    pdf_flat = " ".join(pdf_txt.split())
    docx_txt = read_docx_text(os.path.join(TARGET, WD.FILES["minutes_docx"]))
    check("pdf_positive_control", "Tasman Precision Instruments Ltd." in pdf_flat and "NZD 340.0 thousand" in pdf_flat)
    check("docx_positive_control", "Vincent Gardiner" in docx_txt and "APPROVED_2027" in docx_txt)
    for k, snippet in (
        ("basis_std", "TPI-RM-2027"),
        ("basis_screen", "NZD 340.0 thousand"),
        ("basis_w1", "1.00 * R1_g"),
        ("basis_w2", "0.70 * R2_g"),
        ("basis_w3", "0.65 * R3_g"),
        ("basis_s1_tau", "NZD 100.0 thousand"),
        ("basis_s2_tol", "4.0 mV"),
        ("basis_op_days", "250 active operating days"),
        ("basis_approved", "APPROVED_2027"),
        ("basis_draft", "DRAFT_2026"),
        ("basis_freeze", "31 December 2026"),
        ("basis_unreturned", "unreturned"),
    ):
        check(f"pdf_pin_{k}", snippet in pdf_flat, f"missing {snippet}")

    combined_docs = (pdf_txt + "\n" + docx_txt).lower()
    for banned in (
        "anchoring", "variance compression", "decompression", "starting-point",
        "random slope", "empirical bayes", "dersimonian", "reml", "zero-mean drift",
        "mnar", "heckman", "bivariate probit", "selection bias", "non-ignorable",
        "biosecurity", "pathogen", "salmon", "synthetic", "planted", "decoy",
        "459.5", "448.4", "434.3", "372.6", "303.0", "301.6", "345.6", "\u2014", "\u2013",
    ):
        check(f"no_doc_leak_{banned}", banned not in combined_docs, f"found {banned}")

    # ---- 3. Bar block R1 to R7 ----
    forbidden_cols = {
        "true_rate", "is_fault", "is_correct", "total_loss", "triage_designation",
        "gold", "truth", "s1_true", "s2_true", "s3_true", "anchor_pull", "drift_rate",
    }
    for fname in files_on_disk:
        if not fname.endswith(".csv"):
            continue
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            hdr = next(csv.reader(fh))
        check(f"R1 raw_headers_{fname}", not (set(hdr) & forbidden_cols), f"{set(hdr) & forbidden_cols}")
        check(f"R1 no_flag_is_prefix_{fname}", not any(c.startswith(("is_", "true_")) or c.endswith("_flag") for c in hdr), str(hdr))

    check("R2 clean_brackets_count", C["brackets_clean_rows"] == 42000 and C["brackets_dups_dropped"] == 347)
    check("R2 clean_telemetry_count", C["telemetry_clean_rows"] == 231000 and C["telemetry_dups_dropped"] == 1084)
    check("R2 clean_verif_count", C["verif_clean_rows"] == 84000 and C["verif_dups_dropped"] == 518)
    check("R2 legacy_remapped_nonzero", C["brackets_legacy_remapped"] > 2000 and C["telemetry_legacy_remapped"] > 15000 and C["verif_legacy_remapped"] > 5000)

    # R3 hurried figures strictly outside bands on all 3 graded networks per step
    for g in core.S1_GRADED:
        lo, hi = B["step1"][g]
        check(f"R3 S1_pooled_outside_{g}", not (lo <= N[g]["s1_pooled_mle"] <= hi), f"{N[g]['s1_pooled_mle']} in [{lo},{hi}]")
        check(f"R3 S1_direct_outside_{g}", not (lo <= N[g]["s1_direct"] <= hi))
        check(f"R3 S1_armfe_outside_{g}", not (lo <= N[g]["s1_arm_fe"] <= hi))
        check(f"R3 S1_ofs_outside_{g}", not (lo <= N[g]["s1_ofs_mean_only"] <= hi))
    for g in core.S2_GRADED:
        lo, hi = B["step2"][g]
        check(f"R3 S2_raw_outside_{g}", not (lo <= N[g]["s2_direct"] <= hi), f"{N[g]['s2_direct']} in [{lo},{hi}]")
        check(f"R3 S2_twfe_outside_{g}", not (lo <= N[g]["s2_twfe"] <= hi))
        check(f"R3 S2_perrig_outside_{g}", not (lo <= N[g]["s2_per_rig_reml"] <= hi))
        check(f"R3 S2_ofs_outside_{g}", not (lo <= N[g]["s2_ofs_unshrunk"] <= hi))
    for g in core.S3_GRADED:
        lo, hi = B["step3"][g]
        check(f"R3 S3_aipwxz_outside_{g}", not (lo <= N[g]["s3_aipw_xz"] <= hi), f"{N[g]['s3_aipw_xz']} in [{lo},{hi}]")
        check(f"R3 S3_cc_outside_{g}", not (lo <= N[g]["s3_direct_cc"] <= hi))
        check(f"R3 S3_aipwx_outside_{g}", not (lo <= N[g]["s3_aipw_x"] <= hi))
        check(f"R3 S3_ofs_outside_{g}", not (lo <= N[g]["s3_ofs_pooled_rho"] <= hi))

    # R4 no plant / no ranking or dictionary artifact
    check("R4 no_ranking_or_dict_file", not any(
        tok in f.lower() for f in files_on_disk for tok in ("rank", "summary", "readme", "dict", "notes", "schema")
    ))

    # R5 mechanisms span all 7 networks; every hint rescues <= 1 of 6
    for g in NETWORKS:
        check(f"R5 S1_gamma_all_{g}", 0.25 <= N[g]["s1_gamma"] <= 0.70, str(N[g]["s1_gamma"]))
        check(f"R5 S2_drift_all_{g}", 0.025 <= N[g]["s2_sig_eb"] <= 0.13, str(N[g]["s2_sig_eb"]))
        check(f"R5 S3_rho_all_{g}", abs(N[g]["s3_rho"]) >= 0.14, str(N[g]["s3_rho"]))
    for hint in eff["hints"]:
        check("R5 hint_rescues_at_most_1_of_6", len(hint["rescues"]) <= 1)

    # R6 one-fact shortcuts all miss call
    check("R6 ofs_S1_wrong_call", RT["ofs_S1"]["call_tokens"] != fig["call_answer_list"])
    check("R6 ofs_S2_wrong_call", RT["ofs_S2"]["call_tokens"] != fig["call_answer_list"])
    check("R6 ofs_S3_wrong_call", RT["ofs_S3"]["call_tokens"] != fig["call_answer_list"])

    # R7 rivals & Cartesian stability
    check("R7 cartesian_1728_zero_flips", fig["cartesian_combos"] == 1728 and fig["cartesian_flips"] == 0)
    check("R7 nearest_margin_ratio_ge_3", fig["nearest_margin_ratio_maxdev"] >= 3.0, str(fig["nearest_margin_ratio_maxdev"]))
    check("R7 worst_cartesian_gap34_ge_20", fig["worst_cartesian_gap34"] >= 20.0, str(fig["worst_cartesian_gap34"]))
    check("R7 worst_cartesian_gap45_ge_15", fig["worst_cartesian_gap45"] >= 15.0, str(fig["worst_cartesian_gap45"]))

    # ---- 4. Semantic forks SF1 through SF13 (space-separated tokens for precut.py) ----
    check("SF1 dedup_primary_keys", C["brackets_dups_dropped"] == 347 and C["telemetry_dups_dropped"] == 1084 and C["verif_dups_dropped"] == 518)
    check("SF2 legacy_crosswalk_mapped", C["brackets_legacy_remapped"] > 0 and C["telemetry_legacy_remapped"] > 0 and C["verif_legacy_remapped"] > 0)
    wb_p = openpyxl.load_workbook(os.path.join(TARGET, WD.FILES["plan_xlsx"]), data_only=True)
    check("SF3 approved_vs_draft_tabs", set(wb_p.sheetnames) == {"APPROVED_2027", "DRAFT_2026"})
    wb_p.close()
    check("SF4 distractors_excluded", len(meta["distractor_files"]) == 3)
    check("SF5 step1_f1_refutes_shortcuts", FAL["f1_golden"] < 3.0 and FAL["f1_pooled_mle"] > 20.0 and FAL["f1_arm_fe"] > 20.0)
    check("SF6 step1_12_variants_converge", len(fig["variants_s1"]) == 12)
    check("SF7 step2_f2_refutes_shortcuts", FAL["f2_golden"] < 0.90 and FAL["f2_direct"] > 1.3 and FAL["f2_twfe_mean"] > 2.0 and FAL["f2_per_rig_reml"] > 1.4)
    check("SF8 step2_12_variants_converge", len(fig["variants_s2"]) == 12)
    check("SF9 step2_min_cycle_lengths_in_band", all(B["step2"][g][0] <= fig["variants_s2"]["cycle_eb_min12"][g] <= B["step2"][g][1] and B["step2"][g][0] <= fig["variants_s2"]["cycle_eb_min18"][g] <= B["step2"][g][1] for g in NETWORKS))
    check("SF10 step3_f3_refutes_shortcuts", FAL["f3_golden"] < 4.5 and FAL["f3_mar_aipw"] > 12.0 and FAL["f3_ofs_pooled_rho"] > 10.0)
    check("SF11 step3_12_variants_converge", len(fig["variants_s3"]) == 12)
    check("SF12 unrounded_screen_and_weights", abs(fig["w1_nzd_k"] - 1.0) < 1e-9 and abs(fig["w2_nzd_k"] - 0.70) < 1e-9 and abs(fig["w3_nzd_k"] - 0.65) < 1e-9 and abs(fig["screen_nzd_k"] - 340.0) < 1e-9)
    check("SF13 heldout_2026_composite_ratio", FAL["comp_rigorous"] >= 5.0 and FAL["comp_ofs_all"] >= 3.5)

    # ---- 5. Realism sweep (H37 non-constant IDs, dates <= 2026-12-31, zero em/en dashes) ----
    for fname, id_col in (
        (WD.FILES["brackets_csv"], "assessment_id"),
        (WD.FILES["dispatch_csv"], "dispatch_id"),
        (WD.FILES["telemetry_csv"], "telemetry_id"),
        (WD.FILES["resets_csv"], "reset_event_id"),
        (WD.FILES["verif_csv"], "module_id"),
        (WD.FILES["outreach_csv"], "outreach_id"),
        (WD.FILES["dist_power"], "tariff_record_id"),
        (WD.FILES["dist_freight"], "freight_log_id"),
    ):
        nums = []
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            for idx, row in enumerate(csv.DictReader(fh)):
                if idx >= 400:
                    break
                nums.append(int(row[id_col].rsplit("-", 1)[-1]))
        diffs = {nums[i + 1] - nums[i] for i in range(len(nums) - 1)}
        check(f"realism_nonconst_ids_{fname}", len(diffs) > 1, f"diffs={diffs}")

    for fname, dcol in (
        (WD.FILES["brackets_csv"], "incident_date"),
        (WD.FILES["telemetry_csv"], "obs_date"),
        (WD.FILES["resets_csv"], "reset_date"),
        (WD.FILES["verif_csv"], "commission_date"),
        (WD.FILES["outreach_csv"], "scheduled_outreach_date"),
    ):
        max_d = ""
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                v = row[dcol][:10]
                if v > max_d:
                    max_d = v
        check(f"realism_max_date_{fname}", max_d <= "2026-12-31", f"max_d={max_d}")

    # Zero em/en dashes across prompt, submission, design note, metadata
    for pth in (PROMPT_PATH, SUB_PATH, os.path.join(TASK_DIR, "DESIGN_NOTE.md"), META_PATH):
        txt = open(pth, encoding="utf-8").read()
        check(f"no_em_en_dash_{os.path.basename(pth)}", "\u2014" not in txt and "\u2013" not in txt)
    sub_txt = open(SUB_PATH, encoding="utf-8").read()
    check("no_monte_carlo_in_submission", "monte carlo" not in sub_txt.lower())
    check("no_clause_in_submission", "clause " not in sub_txt.lower())

    # ---- 6. Golden deliverables tie-back (CSV, XLSX, PPTX) ----
    check("golden_files_exact", sorted(os.listdir(GOLDEN)) == sorted(WD.GOLDEN_FILES.values()))
    with open(os.path.join(GOLDEN, WD.GOLDEN_FILES["csv"]), encoding="utf-8") as fh:
        g_rows = list(csv.DictReader(fh))
    check("golden_csv_7_rows", len(g_rows) == 7)
    check("golden_csv_top3_match", [r["network_code"] for r in g_rows[:3]] == fig["top3_ordered"])
    check("golden_csv_runner_up_match", g_rows[3]["network_code"] == fig["runner_up"])

    prs = Presentation(os.path.join(GOLDEN, WD.GOLDEN_FILES["pptx"]))
    check("golden_pptx_5_slides", len(prs.slides) == 5)
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("golden_pptx_slide1_call", all(g in s1_txt for g in fig["top3_ordered"] + [fig["runner_up"]]))

    # ---- 7. Live distractor deletion invariance test ----
    with tempfile.TemporaryDirectory() as td:
        for fn in files_on_disk:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET, fn), os.path.join(td, fn))
        s1_a, s2_a, s3_a, pa_a, _, cl_a = results._load_target_data(TARGET)
        s1_b, s2_b, s3_b, pa_b, _, cl_b = results._load_target_data(td)
        check("distractor_deletion_cleaning_identical", cl_a == cl_b)
        check("distractor_deletion_plan_identical", pa_a == pa_b)
        for g in NETWORKS:
            check(f"distractor_deletion_s1_{g}", np.array_equal(s1_a["counts_all"][g], s1_b["counts_all"][g]))
            check(f"distractor_deletion_s2_{g}", np.array_equal(s2_a[g]["Y"], s2_b[g]["Y"]))
            check(f"distractor_deletion_s3_{g}", np.array_equal(s3_a[g]["R"], s3_b[g]["R"]))

    print(f"ALL CHECKS PASSED: {PASSED} assertions, 0 failures")


if __name__ == "__main__":
    run_checks()
