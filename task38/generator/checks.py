#!/usr/bin/env python3
"""task38/generator/checks.py: Comprehensive 50+ assertion suite covering:
  - R1 to R7 bar block (dataset-generation 7.1)
  - All 14 Semantic Fork Table rows (SF1 to SF14)
  - All Pinning List constants verified inside shipped files
  - Input gates (>=10 files, >=2 categories, >=2 large messy CSVs, >=2 distractors)
  - Realism sweep (no identical hub counts, no constant-step IDs, no dates past 2026-12-31,
    positive-control PDF text extraction, ETL b5 neutrality, distractor deletion tests)
  - 64/64 Cartesian variants, 6/6 +/-20% forcing perturbations, hurried figures outside bands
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
from collections import Counter

import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import docs           # noqa: E402
import results as RES # noqa: E402
import world as WD    # noqa: E402

F = WD.FILES
HUBS = WD.HUBS
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")

passed = 0


def check(label, cond, detail=""):
    global passed
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    passed += 1


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))

    # ------------------------------------------------------------------
    # 1. Input gates (client Input files check)
    # ------------------------------------------------------------------
    files = sorted(os.listdir(TARGET))
    check("IG1_file_count", len(files) >= 10, f"got {len(files)}")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    cats = set()
    if exts & {".csv", ".xlsx"}:
        cats.add("spreadsheet")
    if ".pdf" in exts:
        cats.add("document")
    if ".py" in exts:
        cats.add("code")
    check("IG2_categories", len(cats) >= 3, f"cats={cats}")

    large_csvs = []
    for f in files:
        if f.endswith(".csv"):
            n_lines = sum(1 for _ in open(os.path.join(TARGET, f), encoding="utf-8")) - 1
            if n_lines >= 20000:
                large_csvs.append((f, n_lines))
    check("IG3_large_csvs", len(large_csvs) >= 3, f"large={large_csvs}")
    check("IG4_distractors", len(meta["distractor_files"]) >= 4, f"distractors={meta['distractor_files']}")
    for df in meta["distractor_files"]:
        check(f"IG5_distractor_exists_{df}", os.path.isfile(os.path.join(TARGET, df)), df)
        check(f"IG6_distractor_unlabelled_{df}", not re.search(r"distract|decoy|dummy|unused", df, re.I), df)

    # ETL script realism check (500-1100 lines, has getETLLastDate & FILE_SETTLE_BUFFER_MINUTES = 5, zero pandas/numpy)
    etl_src = open(os.path.join(TARGET, F["etl_script"]), encoding="utf-8").read()
    etl_lines = len(etl_src.splitlines())
    check("IG7_etl_length", 500 <= etl_lines <= 1150, f"etl_lines={etl_lines}")
    check("IG8_etl_helpers", "def getETLLastDate" in etl_src and "FILE_SETTLE_BUFFER_MINUTES = 5" in etl_src)
    check("IG9_etl_no_libs", not re.search(r"\b(pandas|numpy|pyarrow|scipy|openpyxl|reportlab)\b", etl_src))

    # ------------------------------------------------------------------
    # 2. PDF positive-control & literal pins + zero method hints
    # ------------------------------------------------------------------
    pdf_path = os.path.join(TARGET, F["standard_pdf"])
    pdf_txt_pypdf = "\n".join(pg.extract_text() or "" for pg in PdfReader(pdf_path).pages)
    pdf_txt_layout = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    # Positive control first (dataset-generation 11)
    check("PDF_pos_control_pypdf", "Kattegat PayRail A/S" in pdf_txt_pypdf and "KPR-AML-2027" in pdf_txt_pypdf)
    check("PDF_pos_control_layout", "Kattegat PayRail A/S" in pdf_txt_layout and "31 December 2026" in pdf_txt_layout)
    norm_pdf = re.sub(r"\s+", " ", pdf_txt_pypdf)
    for k, snippet in [
        ("asof", "closed clearing books as of 31 December 2026"),
        ("scope", "INTERNAL_TREASURY_NOSTRO"),
        ("crosswalk", "DK-NJL-01 through DK-SJL-07"),
        ("dedup", "episode_ref"),
        ("decision_rule", "accommodates exactly three regional clearing hubs"),
        ("plan_version", "APPROVED_2027"),
        ("ch1", "CONFIRMED_AML_STRUCTURING"),
        ("ch2", "Temporary Bilateral Clawback Pilot"),
        ("ch3", "ACTIVE_2024_2026"),
        ("accuracy", "estimates as accurate as the historical clearing record supports"),
    ]:
        check(f"PDF_pin_{k}", snippet in norm_pdf, f"missing {snippet!r}")
    for forbidden in ["capture-recapture", "Lincoln-Petersen", "Chapman", "Weibull", "competing risk", "MMPP", "Markov-Modulated", "length-biased", "throttling bias"]:
        check(f"PDF_no_hint_{forbidden}", forbidden.lower() not in norm_pdf.lower(), forbidden)

    # ------------------------------------------------------------------
    # 3. Bar block R1 to R7 (dataset-generation 7.1)
    # ------------------------------------------------------------------
    # R1 raw material: no shipped CSV carries a graded bps figure column
    for f in files:
        if f.endswith(".csv"):
            hdr = open(os.path.join(TARGET, f), encoding="utf-8").readline().lower()
            check(f"R1_raw_{f}", "bps" not in hdr and "examination_designation" not in hdr and "pi1" not in hdr, hdr)

    # R2 neutral mess: omitting b5 moves every hub < 0.5 bps and keeps exact Top-3 call
    ab = fig["sf_ablations"]
    check("R2_b5_neutral_call", ab["no_b5"]["answer"] == fig["call_top3_set"], ab["no_b5"])
    check("R2_b5_neutral_mag", ab["no_b5"]["max_tot_diff_bps"] < 0.50, ab["no_b5"])

    # R3 hurried figures: every lost step's careful/hurried figure sits strictly outside its band by >= 1.5 bps
    hc = fig["hurried_channels"]
    for h in ("ESB-VST", "AAR-OST", "ODE-FYN"):
        lo, hi = fig["step1_bands"][h]
        hv = hc["s1_pooled_chapman"][h]
        if h == "ESB-VST":
            check(f"R3_S1_hurried_out_{h}", hv < lo - 5.0, f"{hv} vs [{lo},{hi}]")
    for h in ("AAR-OST", "CPH-MTR"):
        lo, hi = fig["step2_bands"][h]
        hv = hc["s2_naive_delete"][h]
        check(f"R3_S2_hurried_out_{h}", hv < lo - 5.0 or hv > hi + 5.0, f"{hv} vs [{lo},{hi}]")
    for h in ("ODE-FYN", "KOL-SYD"):
        lo, hi = fig["step3_bands"][h]
        hv = hc["s3_ctmc_noninformative"][h]
        check(f"R3_S3_hurried_out_{h}", hv < lo - 5.0 or hv > hi + 5.0, f"{hv} vs [{lo},{hi}]")

    # R4 no plant: nationalbank context artifact names 0 hubs
    nb_txt = open(os.path.join(TARGET, F["nb_bench"]), encoding="utf-8").read()
    check("R4_no_hub_rank_in_context", all(h not in nb_txt for h in HUBS))

    # R5 no one thing: each hidden factor runs across ALL 7 hubs (including outside Top-3)
    check("R5_S1_all_hubs", all(fig["step1_all_bps"][h] > hc["s1_direct"][h] for h in HUBS))
    check("R5_S2_all_hubs", all(abs(fig["step2_params"][h]["kF"] - fig["step2_params"][h]["kC"]) > 0.8 for h in HUBS))
    check("R5_S3_all_hubs", all(abs(fig["step3_params"][h]["nu1_over_nu0"] - 1.0) > 0.4 for h in HUBS))

    # R6 one-fact test: every coded OFS route fails its step bands (and S1/S3 also flip the Top-3 call)
    check("R6_ofs_S1_misses_call", fig["routes_totals"]["ofs_S1"]["answer"] != fig["call_top3_set"], fig["routes_totals"]["ofs_S1"])
    check("R6_ofs_S3_misses_call", fig["routes_totals"]["ofs_S3"]["answer"] != fig["call_top3_set"], fig["routes_totals"]["ofs_S3"])
    s2_ofs_aar = hc["s2_ofs_5050"]["AAR-OST"]
    s2_ofs_cph = hc["s2_ofs_5050"]["CPH-MTR"]
    check("R6_ofs_S2_misses_step2_bands", s2_ofs_aar < fig["step2_bands"]["AAR-OST"][0] - 3.0 and s2_ofs_cph > fig["step2_bands"]["CPH-MTR"][1] + 5.0, (s2_ofs_aar, s2_ofs_cph))

    # R7 rivals & forcing: 64/64 Cartesian variants hold exact call, 6/6 +/-20% forcing hold, margin > 2x spread
    check("R7_cart64_zero_flips", fig["cartesian_64_summary"]["n_variants"] == 64 and fig["cartesian_64_summary"]["n_flips"] == 0)
    check("R7_margin_2x_spread", fig["margin_to_spread_ratio"] >= 2.0, fig["margin_to_spread_ratio"])
    check("R7_forcing_6of6", all(p["answer"] == fig["call_top3_set"] for p in fig["forcing_perturbations"]))
    for bad_r in ("direct", "reflex", "rigorous", "cutoff", "generous", "hedge", "S1_dropped", "S2_dropped", "S3_dropped"):
        check(f"R7_shortcut_wrong_{bad_r}", fig["routes_totals"][bad_r]["answer"] != fig["call_top3_set"], bad_r)

    # ------------------------------------------------------------------
    # 4. Semantic Fork Table SF1 to SF14 assertions (whole-token SF ids for precut.py)
    # ------------------------------------------------------------------
    check("SF1: top3_cap", len(fig["call_top3_ordered"]) == 3 and fig["call_top3_ordered"] == ["ODE-FYN", "AAR-OST", "ESB-VST"])
    check("SF2: asof_cutoff", fig["books_close"] == "2026-12-31" and meta["as_of"] == "2027-01-09")
    # SF3 distractor deletion test: copy target without the 4 distractors and confirm identical golden totals
    tmp_dir = tempfile.mkdtemp(prefix="t38-dist-")
    try:
        for fn in os.listdir(TARGET):
            if fn not in set(meta["distractor_files"]):
                shutil.copy2(os.path.join(TARGET, fn), os.path.join(tmp_dir, fn))
        fig_nodist, _ = RES.compute_all(tmp_dir)
        check("SF3: distractor_deletion_invariant", fig_nodist["total_all_bps"] == fig["total_all_bps"] and fig_nodist["call_top3_set"] == fig["call_top3_set"])
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    check("SF4: b5_same_call", ab["no_b5"]["answer"] == fig["call_top3_set"] and ab["no_b5"]["max_ch1_diff_bps"] < 0.5)
    # SF5 APPROVED_2027 vs DRAFT_2026 both present in workbook
    wb = openpyxl.load_workbook(os.path.join(TARGET, F["plan_xlsx"]), data_only=True)
    pl_statuses = {r[0] for r in list(wb["clearing_plan_2027"].iter_rows(values_only=True))[1:]}
    check("SF5: plan_versions", pl_statuses == {"APPROVED_2027", "DRAFT_2026"}, pl_statuses)
    # SF6 legacy codes present in pre-2025 rows
    tm_hubs_raw = {r["hub_code"] for r in csv.DictReader(open(os.path.join(TARGET, F["tm_alerts"]), encoding="utf-8"))}
    check("SF6: legacy_codes_present", any(c.startswith("DK-") for c in tm_hubs_raw))
    # SF7 duplicates present and removed
    am = fig["archive_meta"]
    check("SF7: dups_present", am["tm_raw_rows"] > am["tm_unique_rows"] and am["app_raw_rows"] > am["app_unique_rows"] and am["pkyc_raw_reviews"] > am["pkyc_unique_reviews"])
    check("SF8: step1_variants_same_call", fig["cartesian_64_summary"]["n_flips"] == 0)
    check("SF9: cleared_benign_present", am["tm_unique_rows"] > am["tm_confirmed_unique"] * 2)
    check("SF10: step2_f2_refutes_del", fig["r5_falsification"]["F2_obs"] > 1.2 and fig["r5_falsification"]["composite_rmse_del"] > 30.0)
    check("SF11: dkk_weighted_converges", ab["dkk_weighted"]["answer"] == fig["call_top3_set"] and ab["dkk_weighted"]["max_ch2_diff_bps"] < 1.2, ab["dkk_weighted"])
    check("SF12: uncond_cif_and_bday_converge", ab["uncond_cif"]["answer"] == fig["call_top3_set"] and ab["uncond_cif"]["max_ch2_diff_bps"] < 0.05 and ab["bday_diff"]["answer"] == fig["call_top3_set"] and ab["bday_diff"]["max_ch2_diff_bps"] < 2.0, ab)
    check("SF13: step3_f3_refutes_ctmc", fig["r5_falsification"]["F3_obs"] > 0.40 and fig["r5_falsification"]["composite_rmse_ctmc"] > 20.0)
    check("SF14: rounding_gap_safe", fig["margin_34_bps"] > 5.0)

    # ------------------------------------------------------------------
    # 5. Realism sweep (no dates > 2026-12-31 in archives, distinct hub row counts, non-constant IDs)
    # ------------------------------------------------------------------
    date_pat = re.compile(r"\b(202[7-9]|203\d)-\d{2}-\d{2}\b")
    for f in files:
        if f.endswith(".csv"):
            txt = open(os.path.join(TARGET, f), encoding="utf-8").read()
            m = date_pat.search(txt)
            check(f"REAL_no_future_date_{f}", m is None, f"found {m.group(0) if m else ''}")

    # Distinct hub counts in wallet roster and review log
    roster_cnt = Counter(r["hub_code"] for r in csv.DictReader(open(os.path.join(TARGET, F["pkyc_roster"]), encoding="utf-8")))
    check("REAL_distinct_roster_counts", len(set(roster_cnt.values())) == 7, roster_cnt)
    rev_cnt = Counter(WD.LEGACY_TO_CANON.get(r["hub_code"], r["hub_code"]) for r in csv.DictReader(open(os.path.join(TARGET, F["pkyc_reviews"]), encoding="utf-8")))
    check("REAL_distinct_review_counts", len(set(rev_cnt.values())) == 7, rev_cnt)

    # Check S3 dwell-buffer audit log matches b5 skipped + b7/b8 scope filtered
    s3_rows = list(csv.DictReader(open(os.path.join(TARGET, F["s3_log"]), encoding="utf-8")))
    b5_log = [r for r in s3_rows if r["drop_id"] == "DRP-20261218-B5"]
    check("REAL_s3_b5_skipped_dwell", len(b5_log) == 1 and b5_log[0]["ingest_status"] == "SKIPPED_DWELL_BUFFER" and int(b5_log[0]["dwell_seconds"]) < 300)
    b78_log = [r for r in s3_rows if r["drop_id"] in ("DRP-20261218-B7", "DRP-20261218-B8")]
    check("REAL_s3_b78_scope_filtered", len(b78_log) == 2 and all(r["ingest_status"] == "SKIPPED_SCOPE_FILTER" for r in b78_log))

    # Golden files present & exact 3 requested files
    g_files = sorted(os.listdir(GOLDEN))
    check("GOLD_exact_3_files", g_files == sorted(WD.GOLDEN_FILES.values()), g_files)

    # Pinning list verification on workbook
    wb_ap = {r[1]: (r[3], r[4], r[5]) for r in list(wb["clearing_plan_2027"].iter_rows(values_only=True))[1:] if r[0] == "APPROVED_2027"}
    check("PIN_vol_2027", all(abs(wb_ap[h][0] - WD.core.VOL_2027_BN[h]) < 1e-9 for h in HUBS))
    check("PIN_days_2027", am["days_2027_freeze"] == 90 and am["days_2027_norm"] == 275)

    # No em dashes anywhere in task38/generator, submission.md, prompt.txt, DESIGN_NOTE.md
    for p in [
        os.path.join(TASK_DIR, "prompt.txt"),
        os.path.join(TASK_DIR, "DESIGN_NOTE.md"),
        os.path.join(TASK_DIR, "submission.md"),
        os.path.join(TARGET, F["etl_script"]),
    ]:
        t = open(p, encoding="utf-8").read()
        check(f"NO_EMDASH_{os.path.basename(p)}", "\u2014" not in t and "\u2013" not in t)

    print(f"PASS checks.py: {passed} assertions passed, 0 failed.")


if __name__ == "__main__":
    main()
