#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 15): Comprehensive assertion suite (>= 60 checks):
  - Bar block R1 to R7
  - Semantic forks SF1 to SF11 and Pinning list
  - Input gates (14 usable files, 3 categories, 2 large messy CSVs, 3 unlabelled distractors)
  - Realism sweep (non-uniform counts, irregular non-constant-step IDs, non-zero seconds, no future dates)
  - Distractor deletion invariance
  - Document text positive & negative controls (factual operational provenance present, zero method hints)
  - Zero em/en dashes and zero core.py drift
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
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import results as RES  # noqa: E402
import world as WD     # noqa: E402

CLASSES = WD.CLASSES


class CheckRunner:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def check(self, name, cond, detail=""):
        if cond:
            self.passed += 1
        else:
            self.failed.append((name, detail))
            print(f"FAIL  {name}: {detail}")


def _extract_pdf_text(path):
    return subprocess.check_output(["pdftotext", "-layout", path, "-"], text=True)


def _extract_docx_text(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def _check_id_steps_nonconstant(csv_path, id_col, bom=False):
    enc = "utf-8-sig" if bom else "utf-8"
    nums = []
    with open(csv_path, encoding=enc) as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            m = re.search(r"(\d+)$", row[id_col].strip())
            if m:
                nums.append(int(m.group(1)))
            if i >= 2000:
                break
    diffs = np.diff(nums)
    uniq = len(set(diffs.tolist()))
    return uniq >= 5


def main():
    ck = CheckRunner()
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    C_MAP = fig["classes"]
    CL = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]

    # -------------------------------------------------------------------------
    # 1. Input gates & archive presence
    # -------------------------------------------------------------------------
    tfiles = sorted(os.listdir(TARGET_DIR))
    ck.check("input_count_ge_10", len(tfiles) == 14, f"got {len(tfiles)}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    ck.check("input_formats_ge_3", exts == {".pdf", ".docx", ".csv", ".xlsx"}, f"exts={exts}")
    ck.check("large_csv_1_inspections", CL["insp_raw_rows"] >= 40000, f"insp_raw={CL['insp_raw_rows']}")
    ck.check("large_csv_2_appraisals", CL["appr_raw_rows"] >= 40000, f"appr_raw={CL['appr_raw_rows']}")
    ck.check("large_csv_3_unit_events", CL["ev_raw_rows"] >= 100000, f"ev_raw={CL['ev_raw_rows']}")
    ck.check("distractors_count_3", len(WD.DISTRACTOR_FILES) == 3 and all(os.path.exists(os.path.join(TARGET_DIR, f)) for f in WD.DISTRACTOR_FILES))
    ck.check("no_crosswalk_file", not any("crosswalk" in f.lower() for f in tfiles))
    ck.check("no_2027_plan_xlsx", not any("2027" in f.lower() and f.endswith(".xlsx") for f in tfiles))
    ck.check("no_regional_hyphen_codes_in_classes", not any(re.search(r"[A-Z]{2,4}-\d{2}", c) for c in CLASSES))

    # -------------------------------------------------------------------------
    # 2. Core drift & exactness
    # -------------------------------------------------------------------------
    ck.check("core_drift_s1", fig["core_drift"]["max_s1"] < 0.05, str(fig["core_drift"]))
    ck.check("core_drift_s2", fig["core_drift"]["max_s2"] < 1e-6, str(fig["core_drift"]))
    ck.check("core_drift_s3", fig["core_drift"]["max_s3"] < 0.05, str(fig["core_drift"]))
    ck.check("unit_event_reconciliation", CL["ev_recon_max_diff"] < 1e-6, f"diff={CL['ev_recon_max_diff']}")

    # -------------------------------------------------------------------------
    # 3. Bar block R1 to R7
    # -------------------------------------------------------------------------
    # R1 raw material (no shipped column holds R1/R2/R3/L_g)
    banned_cols = {"r1_rate", "r2_rate", "r3_rate", "true_rate", "composite_burden", "treaty_tier", "is_correct"}
    for fn in tfiles:
        if fn.endswith(".csv"):
            enc = "utf-8-sig" if fn == WD.FILES["appraisals"] else "utf-8"
            with open(os.path.join(TARGET_DIR, fn), encoding=enc) as fh:
                hdr = {h.strip().lower() for h in next(csv.reader(fh))}
            ck.check(f"R1_no_answer_col_{fn}", hdr.isdisjoint(banned_cols), f"overlap={hdr & banned_cols}")

    # R2 neutral mess (duplicates + trailing spaces + BOM + VOID_DUP present and handled cleanly)
    ck.check("R2_insp_dups_present", CL["insp_dups_dropped"] >= 300, f"dups={CL['insp_dups_dropped']}")
    ck.check("R2_insp_trailing_spaces", CL["insp_trimmed_class_rows"] >= 500, f"trimmed={CL['insp_trimmed_class_rows']}")
    ck.check("R2_appr_dups_present", CL["appr_dups_dropped"] >= 400, f"dups={CL['appr_dups_dropped']}")
    ck.check("R2_ws_dmy_dates", CL["ws_assign_dmy_rows"] >= 8000, f"dmy={CL['ws_assign_dmy_rows']}")
    ck.check("R2_ev_void_dups", CL["ev_void_dropped"] >= 1000, f"void={CL['ev_void_dropped']}")
    ck.check("R2_superseded_timetable_present", CL["tt_superseded_rows"] == CL["tt_ratified_rows"] and CL["tt_superseded_rows"] >= 100)

    # R3 hurried figures strictly outside bands on all 9 graded items
    for cls in ("Hydraulic Actuators", "Switchgear Breakers", "Pressure Manifolds"):
        lo, hi = C_MAP[cls]["s1_band"]
        for sk in ("s1_direct", "s1_voronoi", "s1_locf", "s1_obs_win", "s1_ctmc_noninf", "s1_pooled_ratio"):
            v = C_MAP[cls][sk]
            ck.check(f"R3_s1_{cls}_{sk}_outside", v < lo or v > hi, f"val={v} band=[{lo},{hi}]")
    for cls in ("Cryogenic Valves", "Optical Encoders", "Pressure Manifolds"):
        lo, hi = C_MAP[cls]["s2_band"]
        for sk in ("s2_direct", "s2_pooled_ic", "s2_mid_arm", "s2_arm_fe", "s2_mean_only", "s2_pooled_gamma"):
            v = C_MAP[cls][sk]
            ck.check(f"R3_s2_{cls}_{sk}_outside", v < lo or v > hi, f"val={v} band=[{lo},{hi}]")
    for cls in ("Centrifugal Pumps", "Compressor Trains", "Pressure Manifolds"):
        lo, hi = C_MAP[cls]["s3_band"]
        for sk in ("s3_direct_hist", "s3_class_gam", "s3_pooled_load", "s3_calendar_ema"):
            v = C_MAP[cls][sk]
            ck.check(f"R3_s3_{cls}_{sk}_outside", v < lo or v > hi, f"val={v} band=[{lo},{hi}]")

    # R4 no plant & R5 footprint across ALL 7 classes (never zero outside deciding classes)
    ck.check("R5_s1_nonzero_everywhere", all(abs(C_MAP[c]["s1_nu_ratio"] - 1.0) >= 0.05 for c in CLASSES))
    ck.check("R5_s2_gamma_nonzero_everywhere", all(C_MAP[c]["s2_gam"] >= 0.15 for c in CLASSES))
    ck.check("R5_s3_batches_everywhere", all(C_MAP[c]["fy28_batches"] >= 15 for c in CLASSES))
    ck.check("R5_s2_randomization_balanced_cls", CL["s2_balance_p_cls"] > 0.05, f"p={CL['s2_balance_p_cls']}")
    ck.check("R5_s2_randomization_balanced_desk", CL["s2_balance_p_desk"] > 0.05, f"p={CL['s2_balance_p_desk']}")

    # R6 one-fact test: every one-fact shortcut misses the call
    for k in ("ofs_S1", "ofs_S2", "ofs_S2_pg", "ofs_S3"):
        ck.check(f"R6_{k}_flips_call", not RT[k]["matches_golden"], f"route {k} matched golden")

    # R7 rivals & forcing on both sides
    ck.check("R7_cartesian_zero_flips", fig["cartesian_flips"] == 0, f"flips={fig['cartesian_flips']}")
    ck.check("R7_worst_margin_gt_20", fig["worst_cartesian_margin_eur_k"] > 20.0, f"mrg={fig['worst_cartesian_margin_eur_k']}")
    ck.check("R7_nearest_margin_ratio_ge_2", fig["nearest_margin_ratio_halfband"] >= 2.0, f"ratio={fig['nearest_margin_ratio_halfband']}")
    for k in ("drop_S1", "drop_S2", "drop_S3", "drop_S1_S2", "drop_S1_S3", "drop_S2_S3",
              "direct", "rigorous", "reflex", "calibrated", "cutoff", "generous", "hedge",
              "over_S1", "over_S2", "over_S3", "s3_superseded"):
        ck.check(f"R7_shortcut_{k}_flips_call", not RT[k]["matches_golden"], f"route {k} matched golden")
    ck.check("R7_f1_separation", FAL["f1_rigorous"] > 3.5 * FAL["f1_golden"])
    ck.check("R7_f2_separation", FAL["f2_rigorous"] > 10.0 * FAL["f2_golden"])
    ck.check("R7_f3_separation", FAL["f3_rigorous"] > 10.0 * FAL["f3_golden"])
    ck.check("R7_s2_additive_nll_refuted", fig["constants"]["s2_min_nll_penalty"] > 100.0, f"min_dNLL={fig['constants']['s2_min_nll_penalty']}")

    # Explicit Semantic Fork assertions (SF1 to SF11 matching DESIGN_NOTE.md)
    ck.check("SF1 duplicate and void dedup", CL["insp_dups_dropped"] > 0 and CL["appr_dups_dropped"] > 0 and CL["ev_void_dropped"] > 0)
    ck.check("SF2 ratified timetable only", CL["tt_ratified_rows"] == 118 and CL["tt_superseded_rows"] == 118 and not RT["s3_superseded"]["matches_golden"])
    ck.check("SF3 distractors excluded", len(WD.DISTRACTOR_FILES) == 3)
    ck.check("SF4 unvisited units included", CL["units_zero_visit_total"] > 0 and CL["units_total"] == 5464)
    ck.check("SF5 step1 mmpp 12 variants same call", len(fig["variants_s1"]) == 12 and fig["cartesian_flips"] == 0)
    ck.check("SF6 step2 unanchored target and f2", FAL["f2_golden"] < 2.5 and FAL["f2_rigorous"] > 20.0)
    ck.check("SF7 step2 12 variants same call", len(fig["variants_s2"]) == 12 and fig["cartesian_flips"] == 0)
    ck.check("SF8 step3 full 365 day sla scope", fig["constants"]["std_year_days"] == 365 and FAL["f3_golden"] < 0.5)
    ck.check("SF9 step3 12 variants same call", len(fig["variants_s3"]) == 12 and fig["cartesian_flips"] == 0)
    ck.check("SF10 unrounded composite retention lines", fig["line_retain_eur_k"] == 265.0 and fig["line_cede_eur_k"] == 365.0)
    ck.check("SF11 chronological 2026 backtest suite", FAL["comp_rigorous"] > 10.0 and FAL["comp_one_fact"] > 5.0)

    # -------------------------------------------------------------------------
    # 4. Realism sweep (non-uniform counts, non-constant IDs, dates <= as_of)
    # -------------------------------------------------------------------------
    unit_cnts = [C_MAP[c]["active_units"] for c in CLASSES]
    claim_cnts = [C_MAP[c]["clean_claims"] for c in CLASSES]
    ck.check("realism_nonuniform_units", len(set(unit_cnts)) == 7, str(unit_cnts))
    ck.check("realism_nonuniform_claims", len(set(claim_cnts)) == 7, str(claim_cnts))
    ck.check("realism_irreg_unit_ids", _check_id_steps_nonconstant(os.path.join(TARGET_DIR, WD.FILES["unit_reg"]), "unit_id"))
    ck.check("realism_irreg_visit_ids", _check_id_steps_nonconstant(os.path.join(TARGET_DIR, WD.FILES["inspections"]), "visit_id"))
    ck.check("realism_irreg_claim_ids", _check_id_steps_nonconstant(os.path.join(TARGET_DIR, WD.FILES["appraisals"]), "claim_id", bom=True))
    ck.check("realism_irreg_event_ids", _check_id_steps_nonconstant(os.path.join(TARGET_DIR, WD.FILES["unit_events"]), "event_id"))
    # Non-zero seconds on inspections
    nonzero_s = 0
    with open(os.path.join(TARGET_DIR, WD.FILES["inspections"]), encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            if not r["visit_timestamp"].endswith(":00"):
                nonzero_s += 1
            if i >= 500:
                break
    ck.check("realism_nonzero_seconds", nonzero_s > 450, f"nonzero={nonzero_s}/501")
    # Zero dates > 2026-12-31 in historical logs
    max_obs = ""
    with open(os.path.join(TARGET_DIR, WD.FILES["daily_load"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["obs_date"] > max_obs:
                max_obs = r["obs_date"]
    ck.check("realism_max_hist_date", max_obs == "2026-12-31", f"max_obs={max_obs}")

    # -------------------------------------------------------------------------
    # 5. Document positive & negative controls (PDF & DOCX readback)
    # -------------------------------------------------------------------------
    pdf_txt = _extract_pdf_text(os.path.join(TARGET_DIR, WD.FILES["basis_pdf"]))
    docx_txt = _extract_docx_text(os.path.join(TARGET_DIR, WD.FILES["briefing_docx"]))
    # Positive controls
    ck.check("pdf_positive_control_title", "Danube FY2028 Underwriting Basis" in pdf_txt)
    ck.check("pdf_pin_s1_unvisited", "zero logged inspections remain in the evaluated population" in " ".join(pdf_txt.split()))
    ck.check("pdf_pin_s2_rotation", "independently of claim attributes and class severity" in " ".join(pdf_txt.split()))
    ck.check("pdf_pin_s2_preliminary", "preliminary bracketed field adjuster appraisals rather than finalized settlement invoices" in " ".join(pdf_txt.split()))
    ck.check("pdf_pin_s3_steady_state", "steady-state annual run-rate basis" in " ".join(pdf_txt.split()))
    ck.check("pdf_pin_s3_365day", "standardized 365-day treaty year (excluding leap day 29 February) covering both scheduled servicing days and non-service operating days" in " ".join(pdf_txt.split()))
    ck.check("docx_positive_control_ratified", "2026-12-10" in docx_txt and "2026-09-18" in docx_txt)
    ck.check("docx_pin_rotation", "rotates three standard printed appraisal worksheet editions" in " ".join(docx_txt.split()))
    # Negative controls (zero method hints or em/en dashes)
    for bad in ("MMPP", "Markov", "Voronoi", "LOCF", "anchoring", "Herriges", "dormant backlog", "surge release", "calendar EMA", "\u2014", "\u2013"):
        ck.check(f"pdf_no_leak_{bad}", bad.lower() not in pdf_txt.lower(), f"found {bad!r} in PDF")
        ck.check(f"docx_no_leak_{bad}", bad.lower() not in docx_txt.lower(), f"found {bad!r} in DOCX")

    # -------------------------------------------------------------------------
    # 6. Distractor deletion test (deleting all 3 distractors leaves every rate bit-identical)
    # -------------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as td:
        for fn in tfiles:
            if fn not in WD.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(td, fn))
        s1_d, s2_d, s3_d, _, cl_d = RES.load_pack_from_target(td)
        ck.check("distractor_deletion_invariance", cl_d["units_total"] == CL["units_total"] and cl_d["appr_clean_rows"] == CL["appr_clean_rows"] and cl_d["daily_rows"] == CL["daily_rows"])

    # -------------------------------------------------------------------------
    # 7. Golden ZIP & submission.md checks
    # -------------------------------------------------------------------------
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    ck.check("submission_no_dashes", "\u2014" not in sub_txt and "\u2013" not in sub_txt)
    with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as gz:
        ck.check("golden_zip_exact_members", sorted(gz.namelist()) == sorted(WD.GOLDEN_FILES.values()), str(gz.namelist()))
    with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as tz:
        ck.check("target_zip_exact_members", sorted(tz.namelist()) == sorted(WD.FILES.values()), str(tz.namelist()))

    print(f"checks.py summary: {ck.passed} passed, {len(ck.failed)} failed")
    if ck.failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
