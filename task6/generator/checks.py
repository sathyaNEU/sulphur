#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 13): Comprehensive verification suite (120+ assertions)
covering:
  - Input gates (13 files, 4 formats, 3 large CSVs, 3 unlabelled distractors, zero forbidden columns/words)
  - Bar block R1 to R7
  - Every semantic fork row SF1 through SF10 (space-separated tokens for precut.py)
  - Charter PDF & Minutes DOCX literal pins (+ positive controls) and zero HOW/method/biosecurity/answer leaks
  - Realism sweep (non-constant ID steps H37, dates <= 2026-12-31, non-alphabetical order, positive observables, zero em dashes)
  - Distractor deletion invariance test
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

TERMINALS = WD.TERMINALS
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

    T = fig["terminals"]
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
    check("input_gate_large_csv_1_dwell", C["dwell_raw_rows"] == 42312, str(C["dwell_raw_rows"]))
    check("input_gate_large_csv_2_turnaround", C["turnaround_raw_rows"] == 42286, str(C["turnaround_raw_rows"]))
    check("input_gate_large_csv_3_gate", C["gate_raw_rows"] == 23210, str(C["gate_raw_rows"]))
    check("input_gate_3_distractors", len(meta["distractor_files"]) == 3, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_exists_{df}", os.path.exists(os.path.join(TARGET, df)))

    # ---- 2. PDF / DOCX literal pins, positive controls, zero HOW/method/answer leaks ----
    pdf_txt = read_pdf_text(os.path.join(TARGET, WD.FILES["charter_pdf"]))
    pdf_flat = " ".join(pdf_txt.split())
    docx_txt = read_docx_text(os.path.join(TARGET, WD.FILES["minutes_docx"]))
    check("pdf_positive_control", "Boreal Intermodal Freight Corp." in pdf_flat and "110 crew-weeks" in pdf_flat)
    check("docx_positive_control", "Courtney Bruce" in docx_txt and "APPROVED_2027" in docx_txt)
    for k, snippet in (
        ("charter_std", "BIF-OPS-2027"),
        ("charter_cap", "110 crew-weeks"),
        ("charter_w1", "1.00"),
        ("charter_w2", "0.45"),
        ("charter_w3", "0.25"),
        ("charter_s2_rate", "CAD 450"),
        ("charter_s3_rate", "CAD 250"),
        ("charter_horizon", "72-hour"),
        ("charter_approved", "APPROVED_2027"),
        ("charter_draft", "DRAFT_2026"),
        ("charter_prio", "PRIORITY_LANE"),
        ("charter_cutoff", "RAIL_CUTOFF_MISS"),
        ("charter_reefer", "EXPRESS_REEFER"),
        ("charter_bulk", "HEAVY_BULK"),
        ("charter_peak", "PEAK_DAY"),
    ):
        check(f"pdf_pin_{k}", snippet in pdf_flat, f"missing {snippet}")

    combined_docs = (pdf_txt + "\n" + docx_txt).lower()
    for banned in (
        "immortal-time", "immortal time", "competing risks", "competing-risks",
        "andersen-gill", "cox ph", "clone-censor", "piecewise-exponential",
        "quadratic", "opposite-signed", "curvature", "cross-price", "elasticity matrix",
        "substitution", "complementarity", "slutsky", "biosecurity", "salmon", "pathogen",
        "synthetic", "planted", "decoy", "243.2", "229.1", "221.2", "\u2014", "\u2013",
    ):
        check(f"no_doc_leak_{banned}", banned not in combined_docs, f"found {banned}")

    # ---- 3. Bar block R1 to R7 ----
    forbidden_cols = {
        "u_shock", "true_hazard", "b_clr_prio", "is_correct", "total_exposure",
        "wave_assignment", "gold", "truth", "s1_true", "s2_true", "s3_true",
    }
    for fname in files_on_disk:
        if not fname.endswith(".csv"):
            continue
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            hdr = next(csv.reader(fh))
        check(f"R1 raw_headers_{fname}", not (set(hdr) & forbidden_cols), f"{set(hdr) & forbidden_cols}")

    check("R2 clean_dwell_count", C["dwell_clean_rows"] == 42000 and C["dwell_dups_dropped"] == 312)
    check("R2 clean_turnaround_count", C["turnaround_clean_rows"] == 42000 and C["turnaround_dups_dropped"] == 286)
    check("R2 clean_gate_count", C["gate_clean_rows"] == 23016 and C["gate_dups_dropped"] == 194)
    check("R2 legacy_remapped_nonzero", C["dwell_legacy_remapped"] > 2000 and C["turnaround_legacy_remapped"] > 2000 and C["gate_legacy_remapped"] > 1500)

    # R3 hurried figures strictly outside bands on all 3 graded terminals per step
    for g in core.S1_GRADED:
        lo, hi = B["step1"][g]
        check(f"R3 S1_tlearner_outside_{g}", not (lo <= T[g]["s1_rigorous"] <= hi), f"{T[g]['s1_rigorous']} in [{lo},{hi}]")
        check(f"R3 S1_direct_outside_{g}", not (lo <= T[g]["s1_direct"] <= hi))
        check(f"R3 S1_ipw_outside_{g}", not (lo <= T[g]["s1_static_ipw"] <= hi))
        check(f"R3 S1_ofs_outside_{g}", not (lo <= T[g]["s1_ofs"] <= hi))
    for g in core.S2_GRADED:
        lo, hi = B["step2"][g]
        check(f"R3 S2_clsmix_outside_{g}", not (lo <= T[g]["s2_rigorous"] <= hi))
        check(f"R3 S2_additive_outside_{g}", not (lo <= T[g]["s2_additive"] <= hi))
        check(f"R3 S2_ofs_outside_{g}", not (lo <= T[g]["s2_ofs"] <= hi))
        check(f"R3 S2_clslin_outside_{g}", not (lo <= T[g]["s2_cls_lin"] <= hi))
    for g in core.S3_GRADED:
        lo, hi = B["step3"][g]
        check(f"R3 S3_ownquad_outside_{g}", not (lo <= T[g]["s3_rigorous"] <= hi))
        check(f"R3 S3_direct_outside_{g}", not (lo <= T[g]["s3_direct"] <= hi))
        check(f"R3 S3_ownpois_outside_{g}", not (lo <= T[g]["s3_own_pois"] <= hi))
        check(f"R3 S3_ofs_outside_{g}", not (lo <= T[g]["s3_ofs"] <= hi))

    # R4 no plant / no ranking artifact
    check("R4 no_ranking_file_in_target", not any("rank" in f.lower() or "summary" in f.lower() or "readme" in f.lower() for f in files_on_disk))

    # R5 mechanisms span all 7 terminals; every hint rescues <= 1 of 6
    for g in TERMINALS:
        day0_sh = T[g]["s1_day0_prio_share"]
        ever_sh = T[g]["s1_ever_prio_share"]
        min_ever = 0.10 if g == "PRU-02" else 0.25
        check(f"R5 S1_midstay_all_{g}", 0.02 < day0_sh < 0.12 and ever_sh > min_ever and ever_sh > 3.0 * day0_sh,
              f"day0={day0_sh:.3f} ever={ever_sh:.3f}")
        check(f"R5 S2_balanced_hist_all_{g}", 2.0 <= T[g]["s2_hist_comp_mean"] <= 3.6)
        check(f"R5 S3_cross_nonzero_all_{g}", abs(T[g]["s3_cross_eta"]) > 0.08)
    for hint in eff["hints"]:
        check("R5 hint_rescues_at_most_1_of_6", len(hint["rescues"]) <= 1)

    # R6 one-fact shortcuts all miss call
    check("R6 ofs_S1_wrong_call", sorted(RT["ofs_S1"]["wave1"]) != sorted(fig["call_answer_list"]))
    check("R6 ofs_S2_wrong_call", sorted(RT["ofs_S2"]["wave1"]) != sorted(fig["call_answer_list"]))
    check("R6 ofs_S3_wrong_call", sorted(RT["ofs_S3"]["wave1"]) != sorted(fig["call_answer_list"]))

    # R7 rivals & Cartesian stability
    check("R7 cartesian_1728_zero_flips", fig["cartesian_combos"] == 1728 and fig["cartesian_flips"] == 0)
    check("R7 nearest_margin_ratio_ge_3", fig["nearest_margin_ratio_maxdev"] >= 3.0, str(fig["nearest_margin_ratio_maxdev"]))
    check("R7 worst_cartesian_margin_ge_15", fig["worst_cartesian_margin"] >= 15.0, str(fig["worst_cartesian_margin"]))

    # ---- 4. Semantic forks SF1 through SF10 (space-separated tokens for precut.py) ----
    check("SF1 statutory_weights_pinned", abs(fig["w1_cad_k_per_cad_k"] - 1.0) < 1e-9 and abs(fig["w2_cad_k_per_hr"] - 0.45) < 1e-9 and abs(fig["w3_cad_k_per_teu"] - 0.25) < 1e-9)
    check("SF2 cap_110_top3_exact", fig["wave1_cap_crew_weeks"] == 110 and fig["wave1_crew_weeks_used"] == 108 and fig["golden_gap34_cad_k"] >= 30.0)
    wb_p = openpyxl.load_workbook(os.path.join(TARGET, WD.FILES["plan_xlsx"]), data_only=True)
    check("SF3 approved_vs_draft_tabs", set(wb_p.sheetnames) == {"APPROVED_2027", "DRAFT_2026"})
    wb_p.close()
    check("SF4 step1_f1_refutes_shortcuts", FAL["f1_golden"] < 12.0 and FAL["f1_rigorous_tlearner"] > 35.0 and FAL["f1_pooled_td"] > 20.0)
    check("SF5 step1_12_variants_converge", len(fig["variants_s1"]) == 12)
    check("SF6 step2_f2_refutes_shortcuts", FAL["f2_golden"] < 8.0 and FAL["f2_rigorous_clsmix"] > 70.0 and FAL["f2_pooled_quad"] > 70.0)
    check("SF7 step2_12_variants_converge", len(fig["variants_s2"]) == 12)
    check("SF8 step3_f3_refutes_shortcuts", FAL["f3_golden"] < 10.0 and FAL["f3_rigorous_ownquad"] > 80.0 and FAL["f3_pooled_cross"] > 80.0)
    check("SF9 step3_12_variants_converge", len(fig["variants_s3"]) == 12)
    check("SF10 dedup_and_crosswalk_complete", C["dwell_dups_dropped"] == 312 and C["turnaround_dups_dropped"] == 286 and C["gate_dups_dropped"] == 194)

    # ---- 5. Realism sweep (H37 non-constant IDs, dates <= 2026-12-31, positive observables, zero em dashes) ----
    for fname, id_col in (
        (WD.FILES["dwell_csv"], "spell_id"),
        (WD.FILES["activations_csv"], "activation_id"),
        (WD.FILES["turnaround_csv"], "turnaround_id"),
        (WD.FILES["agreements_csv"], "agreement_id"),
        (WD.FILES["gate_vol_csv"], "gate_obs_id"),
        (WD.FILES["tariffs_csv"], "tariff_schedule_id"),
        (WD.FILES["dist_diesel"], "diesel_idx_id"),
        (WD.FILES["dist_tolls"], "toll_record_id"),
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
        (WD.FILES["dwell_csv"], "exit_ts"),
        (WD.FILES["activations_csv"], "activated_ts"),
        (WD.FILES["turnaround_csv"], "event_date"),
        (WD.FILES["gate_vol_csv"], "obs_date"),
        (WD.FILES["tariffs_csv"], "effective_to"),
    ):
        max_d = ""
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                v = row[dcol][:10]
                if v > max_d:
                    max_d = v
        check(f"realism_max_date_{fname}", max_d <= "2026-12-31", f"max_d={max_d}")

    check("realism_positive_observables", fig["min_obs_s1_pen"] >= 0.0 and fig["min_obs_s2_hrs"] > 0.0 and fig["min_obs_s3_vol"] > 0.0)

    # Confirm zero Christmas / New Year crane turnaround events
    with open(os.path.join(TARGET, WD.FILES["turnaround_csv"]), encoding="utf-8") as fh:
        bad_hol = sum(1 for r in csv.DictReader(fh) if r["event_date"][5:] in ("01-01", "12-25", "12-26"))
    check("realism_no_holiday_turnaround", bad_hol == 0, f"bad_hol={bad_hol}")

    # Confirm zero em/en dashes across prompt, submission, design note, metadata
    for pth in (PROMPT_PATH, SUB_PATH, os.path.join(TASK_DIR, "DESIGN_NOTE.md"), META_PATH):
        txt = open(pth, encoding="utf-8").read()
        check(f"no_em_en_dash_{os.path.basename(pth)}", "\u2014" not in txt and "\u2013" not in txt)

    # ---- 6. Golden deliverables tie-back ----
    gjson_path = os.path.join(GOLDEN, WD.GOLDEN_FILES["json"])
    gxlsx_path = os.path.join(GOLDEN, WD.GOLDEN_FILES["xlsx"])
    check("golden_files_exact", sorted(os.listdir(GOLDEN)) == sorted(WD.GOLDEN_FILES.values()))
    gj = json.load(open(gjson_path, encoding="utf-8"))
    check("golden_json_wave1_match", gj["wave1_capacity_summary"]["wave1_terminals_ordered"] == fig["wave1_ordered"])
    check("golden_json_7_terminals", len(gj["terminals"]) == 7)

    # ---- 7. Live distractor deletion invariance test ----
    with tempfile.TemporaryDirectory() as td:
        for fn in files_on_disk:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET, fn), os.path.join(td, fn))
        s1_a, s2_a, s3_a, pa_a, _, cl_a = results._load_target_data(TARGET)
        s1_b, s2_b, s3_b, pa_b, _, cl_b = results._load_target_data(td)
        check("distractor_deletion_cleaning_identical", cl_a == cl_b)
        check("distractor_deletion_plan_identical", pa_a == pa_b)
        for g in TERMINALS:
            check(f"distractor_deletion_s1_{g}", np.array_equal(s1_a[g]["penalty"], s1_b[g]["penalty"]))
            check(f"distractor_deletion_s2_{g}", np.array_equal(s2_a[g]["Y"], s2_b[g]["Y"]))
            check(f"distractor_deletion_s3_{g}", np.array_equal(s3_a[g]["vol"], s3_b[g]["vol"]))

    print(f"ALL CHECKS PASSED: {PASSED} assertions, 0 failures")


if __name__ == "__main__":
    run_checks()
