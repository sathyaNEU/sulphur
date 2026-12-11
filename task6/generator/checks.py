#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 10): Full bar block (R1 to R7), all 10 semantic forks
(SF1 to SF10), all 9 pinning-list items, input gates, realism sweep, H37 non-constant ID checks,
distractor deletion invariance, and PDF/DOCX literal pin checks (with positive controls).
Exits 0 only when every assertion passes.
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

import numpy as np
import openpyxl
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
EFF_PATH = os.path.join(HERE, "effort.json")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import docs        # noqa: E402
import results     # noqa: E402
import world as WD  # noqa: E402

ZONES = WD.ZONES
F = WD.FILES
PASSED = 0


def check(label, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSED += 1
    print(f"PASS  {label}" + (f" ({detail})" if detail else ""))


def _extract_pdf_text(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return " ".join(r.stdout.split())


def _extract_docx_text(path):
    doc = Document(path)
    return " ".join(p.text for p in doc.paragraphs if p.text.strip())


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    with open(EFF_PATH, encoding="utf-8") as fh:
        eff = json.load(fh)

    Z = fig["zones"]
    B = fig["bands"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]

    # =========================================================================
    # 1. INPUT GATES (10+ files, 2+ categories, 2+ large messy CSVs, 2+ distractors)
    # =========================================================================
    files = sorted(os.listdir(TARGET))
    check("IG1_file_count", len(files) >= 10, f"{len(files)} files")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("IG2_categories", {".pdf", ".docx", ".xlsx", ".csv"}.issubset(exts), f"exts={sorted(exts)}")

    csv_counts = {}
    for fn in files:
        if fn.endswith(".csv"):
            with open(os.path.join(TARGET, fn), encoding="utf-8") as fh:
                csv_counts[fn] = sum(1 for _ in fh) - 1
    large_csvs = [fn for fn, n in csv_counts.items() if n >= 20000]
    check("IG3_large_messy_csvs", len(large_csvs) >= 2, f"{len(large_csvs)} >=20k: {large_csvs}")
    check("IG4_distractors_present", all(os.path.exists(os.path.join(TARGET, F[k])) for k in ("dist_feed", "dist_buoys", "dist_tariffs")), "3 unlabelled distractors")

    # =========================================================================
    # 2. BAR BLOCK R1 TO R7
    # =========================================================================
    # R1: raw material only, no answer columns or never-filed columns in any CSV
    banned_cols = {
        "d_latent", "z_state", "streak_clean", "pi_t", "t_r", "t_l", "t_w", "csp1",
        "true_prev", "is_correct", "golden", "reserve_tier", "audit_fail_flag", "pcr_positive",
    }
    for fn in files:
        if fn.endswith(".csv"):
            with open(os.path.join(TARGET, fn), encoding="utf-8") as fh:
                hdr = set(next(csv.reader(fh)))
            overlap = hdr & banned_cols
            check(f"R1_clean_schema_{fn}", len(overlap) == 0, f"cols={len(hdr)}")
            # Also ensure no numeric 0/1 columns (categorical strings only)
            with open(os.path.join(TARGET, fn), encoding="utf-8") as fh:
                rdr = csv.reader(fh)
                cols = next(rdr)
                sample_rows = [next(rdr) for _ in range(min(300, csv_counts[fn]))]
            for ci, col in enumerate(cols):
                vals = {r[ci] for r in sample_rows}
                if vals and vals.issubset({"0", "1"}):
                    raise AssertionError(f"FAIL [R1_no_binary_01_{fn}]: binary 0/1 column {col}")

    # R2: neutral mess (cleaning counts exact, legacy codes mapped, duplicates removed, holds excluded)
    check("R2_bioscreen_clean", C["bioscreen_clean_rows"] == 147000 and C["bioscreen_dups_dropped"] > 400 and C["bioscreen_legacy_remapped"] > 10000,
          f"clean={C['bioscreen_clean_rows']}, dups={C['bioscreen_dups_dropped']}, legacy={C['bioscreen_legacy_remapped']}")
    check("R2_roster_clean", C["roster_clean_rows"] == 199472 and C["roster_dups_dropped"] > 500 and C["roster_legacy_remapped"] > 10000,
          f"clean={C['roster_clean_rows']}, dups={C['roster_dups_dropped']}, legacy={C['roster_legacy_remapped']}")
    check("R2_ledger_clean", C["ledger_terminal_rows"] == 42000 and C["ledger_holds_excluded"] > 2500,
          f"terminal={C['ledger_terminal_rows']}, holds={C['ledger_holds_excluded']}")
    check("R2_draft_excluded", C["draft_plan_rows_excluded"] == 7, "7 DRAFT_2026 rows excluded")

    # R3: hurried figures strictly outside bands by a clear margin; golden strictly inside
    for g in ("CAL-01", "QUE-03", "CHA-04"):
        lo, hi = B["step1"][g]
        check(f"R3_S1_gold_in_band_{g}", lo <= Z[g]["s1_golden"] <= hi, f"{Z[g]['s1_golden']} in [{lo}, {hi}]")
        check(f"R3_S1_rigor_out_{g}", Z[g]["s1_rigorous"] < lo - 1.0 or Z[g]["s1_rigorous"] > hi + 1.0,
              f"rig={Z[g]['s1_rigorous']} vs [{lo}, {hi}]")
        check(f"R3_S1_ofs_out_{g}", Z[g]["s1_ofs"] < lo - 1.0 or Z[g]["s1_ofs"] > hi + 1.0,
              f"ofs={Z[g]['s1_ofs']} vs [{lo}, {hi}]")

    for g in ("ANC-02", "MEL-05", "AYS-07"):
        lo, hi = B["step2"][g]
        check(f"R3_S2_gold_in_band_{g}", lo <= Z[g]["s2_golden"] <= hi, f"{Z[g]['s2_golden']} in [{lo}, {hi}]")
        check(f"R3_S2_rigor_out_{g}", Z[g]["s2_rigorous"] < lo - 1.0 or Z[g]["s2_rigorous"] > hi + 1.0,
              f"rig={Z[g]['s2_rigorous']} vs [{lo}, {hi}]")
        check(f"R3_S2_day_hmm_out_{g}", Z[g]["s2_day_hmm"] < lo - 5.0,
              f"day_hmm={Z[g]['s2_day_hmm']} << lo={lo}")
        check(f"R3_S2_day_np_out_{g}", Z[g]["s2_day_nonparam"] < lo - 5.0,
              f"day_np={Z[g]['s2_day_nonparam']} << lo={lo}")
        check(f"R3_S2_ofs_out_{g}", Z[g]["s2_ofs"] < lo - 1.0 or Z[g]["s2_ofs"] > hi + 1.0,
              f"ofs={Z[g]['s2_ofs']} vs [{lo}, {hi}]")

    for g in ("QUE-03", "CAL-01", "MEL-05"):
        lo, hi = B["step3"][g]
        check(f"R3_S3_gold_in_band_{g}", lo <= Z[g]["s3_golden"] <= hi, f"{Z[g]['s3_golden']} in [{lo}, {hi}]")
        check(f"R3_S3_rigor_out_{g}", Z[g]["s3_rigorous"] < lo - 2.0 or Z[g]["s3_rigorous"] > hi + 2.0,
              f"rig={Z[g]['s3_rigorous']} vs [{lo}, {hi}]")
        check(f"R3_S3_ofs_out_{g}", Z[g]["s3_ofs"] < lo - 2.0 or Z[g]["s3_ofs"] > hi + 2.0,
              f"ofs={Z[g]['s3_ofs']} vs [{lo}, {hi}]")

    # R4: no plant / no method hint in PDF or DOCX (with positive control first!)
    pdf_txt = _extract_pdf_text(os.path.join(TARGET, F["charter_pdf"]))
    docx_txt = _extract_docx_text(os.path.join(TARGET, F["minutes_docx"]))
    check("R4_pdf_positive_control", "CAA-BIO-2027" in pdf_txt and "EMERGENCY_WELLBOAT_DIVERSION" in pdf_txt, "positive control found")
    check("R4_docx_positive_control", "APPROVED_2027" in docx_txt and "Valentina Rojas" in docx_txt, "positive control found")
    forbidden_terms = [
        "label shift", "prior shift", "saerens", "bbse", "csp-1", "skip-lot", "dodge",
        "propensity", "inverse probability", "competing risk", "aalen-johansen", "weibull",
        "non-proportional", "cause-specific", "clearing streak", "streak_clean", "planted", "decoy", "synthetic",
    ]
    combined_doc = (pdf_txt + " " + docx_txt).lower()
    hits = [t for t in forbidden_terms if t in combined_doc]
    check("R4_zero_method_hints_in_docs", len(hits) == 0, f"hits={hits}")
    check("R4_zero_em_dashes_in_docs", ("\u2014" not in pdf_txt) and ("\u2014" not in docx_txt), "0 em dashes")

    # R5: universal footprint outside deciding units (all 7 zones exhibit all 3 mechanisms!)
    check("R5_S1_universal_shift", sum(1 for g in ZONES if abs(Z[g]["s1_rigorous"] - Z[g]["s1_golden"]) >= 3.0) >= 6,
          "S1 shift >=3pp across 6+ zones")
    check("R5_S2_universal_day_hmm", all(Z[g]["s2_day_hmm"] < 0.78 * Z[g]["s2_golden"] for g in ZONES),
          "Day-HMM attenuates all 7 zones >=22%")
    check("R5_S3_universal_competing", sum(1 for g in ZONES if abs(Z[g]["s3_rigorous"] - Z[g]["s3_golden"]) >= 5.0) == 7,
          "S3 deletion bias >=5pp across all 7 zones")

    # R6: one-fact test (each hint rescues 1 of 6 results, each OFS misses call)
    check("R6_hints_each_1_of_6", all(len(h["rescues"]) == 1 for h in eff["hints"]), "3 hints x 1/6")
    for k in ("ofs_S1", "ofs_S2", "ofs_S3"):
        check(f"R6_{k}_wrong_call", RT[k]["call"] != fig["call_answer"], f"{k} -> {RT[k]['call']}")

    # R7: rivals (12 variants per step all inside band, 0/1728 Cartesian flips, margin >= 2.5x)
    for vn, vm in fig["variants_s1"].items():
        for g in ZONES:
            assert B["step1"][g][0] <= vm[g] <= B["step1"][g][1], f"S1 {vn} {g} out of band"
    for vn, vm in fig["variants_s2"].items():
        for g in ZONES:
            assert B["step2"][g][0] <= vm[g] <= B["step2"][g][1], f"S2 {vn} {g} out of band"
    for vn, vm in fig["variants_s3"].items():
        for g in ZONES:
            assert B["step3"][g][0] <= vm[g] <= B["step3"][g][1], f"S3 {vn} {g} out of band"
    check("R7_all_36_variants_in_bands", True, "36x7=252 variant-zone pairs inside bands")
    check("R7_cartesian_zero_flips", fig["cartesian_flips"] == 0 and fig["worst_cartesian_margin"] >= 7.0,
          f"0/1728 flips, worst margin USD {fig['worst_cartesian_margin']}")
    check("R7_nearest_margin_ratio", fig["nearest_margin_spread_ratio"] >= 3.0,
          f"{fig['nearest_margin_zone']} {fig['nearest_margin_spread_ratio']}x")

    # =========================================================================
    # 3. SEMANTIC FORKS SF1 TO SF10 & PINNING LIST VERIFICATION
    # =========================================================================
    for key, text in docs.LITERAL.items():
        norm_pin = " ".join(text.split())
        check(f"SF_PDF_pin_{key}", norm_pin in pdf_txt, f"exact literal pin '{key}' in Charter PDF")

    check("SF1 formula_weights", fig["cost_s1_per_pct"] == 2.0 and fig["cost_s2_per_1k"] == 1.0 and fig["cost_s3_per_pct"] == 1.2, "2.0/1.0/1.2")
    check("SF2 tier_cuts_unrounded", fig["tier_low_usd"] == 75.0 and fig["tier_high_usd"] == 125.0, "75.0 / 125.0")
    check("SF3 approved_plan_loaded", C["draft_plan_rows_excluded"] == 7, "APPROVED_2027 loaded")
    check("SF4 F1_refutes_discriminative", FAL["f1_loso_gold_pct"] < 4.0 and FAL["f1_loso_rigor_pct"] > 12.0 and FAL["f1_z2026_gold"] < 0.05 and FAL["f1_z2026_rigor"] > 0.09,
          f"LOSO {FAL['f1_loso_gold_pct']}% vs {FAL['f1_loso_rigor_pct']}%, Z2026 {FAL['f1_z2026_gold']} vs {FAL['f1_z2026_rigor']}")
    check("SF5 S1_12_variants_converge", len(fig["variants_s1"]) == 12, "12 S1 variants")
    check("SF6 F2_refutes_glm_and_day_hmm", FAL["f2_streak_gold"] < 0.20 and FAL["f2_streak_hmm"] > 0.35 and FAL["f2_jump_ratio"] > 9.0,
          f"streak {FAL['f2_streak_gold']} vs HMM {FAL['f2_streak_hmm']}, jump {FAL['f2_jump_ratio']}x")
    check("SF7 S2_12_variants_converge", len(fig["variants_s2"]) == 12, "12 S2 variants")
    check("SF8 F3_and_balance_refute_deletion", fig["min_balance_p"] >= 0.15 and FAL["f3_q2026_gold_pct"] < 4.0 and FAL["f3_q2026_rigor_pct"] > 20.0,
          f"min_p={fig['min_balance_p']}, F3 {FAL['f3_q2026_gold_pct']}% vs {FAL['f3_q2026_rigor_pct']}%")
    check("SF9 S3_12_variants_converge", len(fig["variants_s3"]) == 12, "12 S3 variants")
    check("SF10 monitoring_holds_excluded", C["ledger_holds_excluded"] > 0 and C["ledger_terminal_rows"] == 42000,
          f"excluded {C['ledger_holds_excluded']} holds")

    # Frontier traps call flips
    check("TRAPS_rigorous_wrong", RT["rigorous"]["call"] != fig["call_answer"], f"rigorous -> {RT['rigorous']['total_alloc_m']}M")
    check("TRAPS_frontier_comb_wrong", RT["frontier_combined"]["call"] != fig["call_answer"], f"frontier -> {RT['frontier_combined']['total_alloc_m']}M")
    check("TRAPS_frontier_s2_hmm_alone_flips", RT["frontier_s2_hmm_only"]["call"] != fig["call_answer"],
          f"CHA-04={RT['frontier_s2_hmm_only']['totals']['CHA-04']} Enhanced")

    # =========================================================================
    # 4. REALISM SWEEP & H37 NON-CONSTANT IDS & H16 DATE CAP
    # =========================================================================
    # Check non-constant ID step on all primary ID columns
    for fn, col in (
        (F["sentinel_pcr"], "specimen_id"),
        (F["bioscreen"], "screening_id"),
        (F["roster"], "batch_id"),
        (F["bioaudit"], "audit_id"),
        (F["stress_ledger"], "record_id"),
    ):
        nums = []
        with open(os.path.join(TARGET, fn), encoding="utf-8") as fh:
            for i, row in enumerate(csv.DictReader(fh)):
                if i >= 1500:
                    break
                m = re.search(r"(\d+)$", row[col])
                nums.append(int(m.group(1)))
        diffs = np.diff(sorted(set(nums)))
        check(f"H37_nonconst_id_{col}", len(set(diffs.tolist())) >= 3, f"distinct steps={len(set(diffs.tolist()))}")

    # Check all historical record dates <= 2026-12-31 (H16)
    for fn, dcol in (
        (F["sentinel_pcr"], "sample_date"),
        (F["bioscreen"], "screen_date"),
        (F["roster"], "production_date"),
        (F["bioaudit"], "audit_date"),
        (F["stress_ledger"], "status_date"),
        (F["dist_buoys"], "obs_date"),
    ):
        max_d = ""
        with open(os.path.join(TARGET, fn), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row[dcol] > max_d:
                    max_d = row[dcol]
        check(f"H16_max_date_{fn}", max_d <= "2026-12-31", f"max={max_d}")

    # Check non-alphabetical zone ordering in crosswalk
    with open(os.path.join(TARGET, F["crosswalk"]), encoding="utf-8") as fh:
        cw_zones = [r["zone_code"] for r in csv.DictReader(fh) if r["site_type"] == "COMMERCIAL_PRODUCTION"]
    check("REALISM_non_alpha_crosswalk", cw_zones != sorted(cw_zones), f"order={cw_zones}")

    # =========================================================================
    # 5. DISTRACTOR DELETION INVARIANCE TEST
    # =========================================================================
    with tempfile.TemporaryDirectory() as tmpd:
        for fn in os.listdir(TARGET):
            if fn in (F["dist_feed"], F["dist_buoys"], F["dist_tariffs"]):
                continue
            shutil.copy2(os.path.join(TARGET, fn), os.path.join(tmpd, fn))
        s1_d, s2_d, s3_d, _, cl_d = results.load_clean_from_target(tmpd)
        check("DIST_deletion_invariance",
              cl_d["bioscreen_clean_rows"] == 147000
              and cl_d["roster_clean_rows"] == 199472
              and cl_d["ledger_terminal_rows"] == 42000
              and len(s1_d["sent"]["year"]) == 10800,
              "deleting all 3 distractors leaves every canonical input array intact")

    # =========================================================================
    # 6. GOLDEN DELIVERABLES EXISTENCE & EXACT MATCH WITH PROMPT
    # =========================================================================
    g_files = sorted(os.listdir(GOLDEN))
    check("H4_golden_exact_file_list", g_files == sorted([WD.GOLDEN_CSV, WD.GOLDEN_XLSX]), f"golden={g_files}")

    print(f"\nALL CHECKS PASSED: {PASSED} assertions, 0 failures.")


if __name__ == "__main__":
    main()
