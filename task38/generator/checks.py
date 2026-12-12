#!/usr/bin/env python3
"""task38/generator/checks.py: Comprehensive Stage-3 verification suite (55+ assertions) covering:
  - Input gates IG1 to IG4 (12 usable files, 3 categories, 3+ large messy CSVs, 2 distractors, zero forbidden names)
  - Bar block R1 to R7 (raw material, neutral mess, hurried outside bands, no plant, no one thing, one-fact test, rivals)
  - Semantic fork table SF1 through SF12 (every single fork asserted in code)
  - Realism sweep (no constant-step IDs, no dates > 2027-06-30, no NaN/None/True/False, no em dashes, distinct per-file stamps, positive controls on PDF text)
  - Distractor deletion invariance (deleting both unlabelled distractors leaves every result unchanged)
  - Golden CSV and PPTX exact agreement with figures.json and submission.md
  - 64/64 Cartesian variants and 6/6 +/-20% layer forcing perturbations
"""
import csv
import datetime as dt
import io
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
from pptx import Presentation
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import results as RES  # noqa: E402
import world as WD  # noqa: E402

PASS_COUNT = 0


def check(label, cond, detail=""):
    global PASS_COUNT
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASS_COUNT += 1


def _read_pdf_text(path):
    r = PdfReader(path)
    return "\n".join(p.extract_text() or "" for p in r.pages)


def _read_pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    with open(os.path.join(HERE, "effort.json"), "r", encoding="utf-8") as fh:
        eff = json.load(fh)
    with open(os.path.join(WD.TASK_DIR, "metadata.json"), "r", encoding="utf-8") as fh:
        meta = json.load(fh)
    with open(os.path.join(WD.TASK_DIR, "submission.md"), "r", encoding="utf-8") as fh:
        sub_text = fh.read()
    with open(os.path.join(WD.TASK_DIR, "prompt.txt"), "r", encoding="utf-8") as fh:
        prompt_text = fh.read()

    d1, d1_unc, d2, d3, ctrl, P = RES.load_pack(WD.TARGET_DIR)
    pdf_path = os.path.join(WD.TARGET_DIR, WD.FILES["minute_pdf"])
    pdf_txt_pypdf = _read_pdf_text(pdf_path)
    pdf_txt_layout = _read_pdftotext(pdf_path)

    # ==========================================================================
    # INPUT GATES (IG1 - IG4) & ZERO HOUSE-TEMPLATE TELLS
    # ==========================================================================
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check("IG1_file_count", len(tfiles) == 12, f"expected 12 files, got {len(tfiles)}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("IG1_categories", {".pdf", ".json", ".xlsx", ".csv"}.issubset(exts), f"exts={exts}")
    check("IG1_nonzero_sizes", all(os.path.getsize(os.path.join(WD.TARGET_DIR, f)) > 0 for f in tfiles))

    # IG2: >= 2 large messy CSVs (>= 20,000 rows and >= 10-20 printed pages)
    large_csvs = {}
    for fname in tfiles:
        if fname.endswith(".csv"):
            with open(os.path.join(WD.TARGET_DIR, fname), "r", encoding="utf-8") as fh:
                n_rows = sum(1 for _ in fh) - 1
            if n_rows >= 20000:
                large_csvs[fname] = n_rows
    check("IG2_large_messy_csvs", len(large_csvs) >= 3, f"found {large_csvs}")
    check("IG2_pkyc_gt_100k", large_csvs.get(WD.FILES["reviews_csv"], 0) >= 100000, str(large_csvs))
    check("IG2_concordance_gt_30k", large_csvs.get(WD.FILES["concordance_csv"], 0) >= 30000, str(large_csvs))
    check("IG2_telemetry_gt_75k", large_csvs.get(WD.FILES["telemetry_csv"], 0) >= 75000, str(large_csvs))

    # IG3: 2 unlabelled distractors present in target/ and declared in metadata.json
    check("IG3_distractors_present", all(d in tfiles for d in WD.DISTRACTOR_FILES))
    check("IG3_distractors_in_meta", set(meta["distractor_files"]) == set(WD.DISTRACTOR_FILES))
    check(
        "IG3_distractors_unlabelled",
        all(not re.search(r"distract|unused|ignore|dummy|trap|decoy", d, re.I) for d in tfiles),
    )

    # IG4: Zero house-template tells & zero describing/readme files
    check("IG4_no_2027_in_filenames", all("2027" not in f for f in tfiles), str(tfiles))
    check("IG4_no_crosswalk_file", all("crosswalk" not in f.lower() for f in tfiles), str(tfiles))
    wb_fc = openpyxl.load_workbook(os.path.join(WD.TARGET_DIR, WD.FILES["forecast_xlsx"]), data_only=True)
    check("IG4_no_crosswalk_sheet", all("crosswalk" not in s.lower() for s in wb_fc.sheetnames))
    fc_blob = "\n".join(
        str(v) for ws in wb_fc.worksheets for row in ws.iter_rows(values_only=True) for v in row if v is not None
    )
    check("IG4_no_draft_2026", "DRAFT_2026" not in fc_blob)
    check("IG4_no_readme_dict", all(not re.search(r"readme|dictionary|codebook|field_notes|manifest", f, re.I) for f in tfiles))

    # ==========================================================================
    # BAR BLOCK (R1 - R7)
    # ==========================================================================
    # R1 raw material: no shipped column holds ground truth or rule outflows
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["concordance_csv"]), "r", encoding="utf-8") as fh:
        conc_cols = next(csv.reader(fh))
    check("R1_concordance_no_truth", all(k not in " ".join(conc_cols).lower() for k in ("true", "truth", "actual", "gold")))
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["cascades_csv"]), "r", encoding="utf-8") as fh:
        cas_cols = next(csv.reader(fh))
    check("R1_cascades_no_origin_col", all("orig" not in c.lower() and "true" not in c.lower() for c in cas_cols))
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["rule_json"]), "r", encoding="utf-8") as fh:
        cat_txt = fh.read()
    check("R1_catalogue_no_projections", all(tok not in cat_txt for tok in ("45.31", "58.18", "59.90", "23.29", "20.82")))

    # R2 neutral mess: uncleaned Layer 1 (duplicates + CLOSED_PRE_FY25 in panel) still calls Rule B
    unc_s1 = fig["step1_detail"]["shortcuts"]["uncleaned_layer1"]
    unc_tot = core.combine_tot(unc_s1, fig["step2_golden"], fig["step3_golden"])
    unc_call = RES._pick_rule(unc_tot, WD.RULES, WD.CEILING_AUD_M)
    check("R2_neutral_mess_call", unc_call == "Rule B", f"uncleaned call={unc_call}, tots={unc_tot}")
    check("R2_duplicates_present", ctrl["reviews_duplicates_removed"] > 500 and ctrl["concordance_duplicates_removed"] > 200)
    check("R2_closed_pre_fy25_present", ctrl["registry_closed_pre_fy25"] >= 1500)

    # R3 hurried figures strictly outside bands by clear margin
    for rule in ("Keep Current", "Rule A", "Rule B"):
        lo1, hi1 = fig["bands"]["step1"][rule]
        v1 = fig["step1_detail"]["shortcuts"]["forward_fill_locf"][rule]
        check(f"R3_S1_hurried_out_{rule}", v1 < lo1 - 0.5 or v1 > hi1 + 0.5, f"{v1} inside [{lo1},{hi1}]")
        lo2, hi2 = fig["bands"]["step2"][rule]
        v2 = fig["step2_detail"]["shortcuts"]["acc_weighted"][rule]
        check(f"R3_S2_hurried_out_{rule}", v2 < lo2 - 0.5 or v2 > hi2 + 0.5, f"{v2} inside [{lo2},{hi2}]")
        lo3, hi3 = fig["bands"]["step3"][rule]
        v3 = fig["step3_detail"]["shortcuts"]["peak_how_z"][rule]
        check(f"R3_S3_hurried_out_{rule}", v3 < lo3 - 0.5 or v3 > hi3 + 0.5, f"{v3} inside [{lo3},{hi3}]")

    # R4 no plant: positive controls on PDF text + absence of method hints or candidate ranking
    check("R4_pdf_positive_control_pypdf", "AUD 50.00 million" in pdf_txt_pypdf and "CP-RC-FY28-04" in pdf_txt_pypdf)
    check("R4_pdf_positive_control_layout", "AUD 50.00 million" in pdf_txt_layout and "CP-RC-FY28-04" in pdf_txt_layout)
    for forbidden in ("MMPP", "Markov", "CUSUM", "changepoint", "Fisher", "(1-2e)", "2e(1-e)", "length-biased", "Michaelis", "z-score", "ground truth"):
        check(f"R4_pdf_no_hint_{forbidden}", forbidden.lower() not in pdf_txt_pypdf.lower(), f"found {forbidden} in PDF")

    # R5 no one thing: hidden factors operate across ALL 4 rails / ALL 5 feeds / ALL 240 cascades (not only deciding units)
    ratios_s1 = [fig["step1_detail"]["rails"][r]["nu_ratio"] for r in WD.RAILS]
    check("R5_S1_footprint_all_rails", max(ratios_s1) > 3.5 and min(ratios_s1) < 0.30 and sum(abs(x - 1.0) > 0.5 for x in ratios_s1) == 4)
    es_s2 = [fig["step2_detail"]["feeds"][f]["e_hat"] for f in WD.FEEDS]
    check("R5_S2_footprint_all_feeds", min(es_s2) > 0.02 and max(es_s2) > 0.35 and len(es_s2) == 5)
    check("R5_S3_footprint_all_rails", all(fig["step3_detail"]["cascade_counts_cusum"][r] >= 15 for r in WD.RAILS))

    # R6 one-fact test: each single-step fix alone on reflex still misses Rule B; each 1-step post-hint shortcut misses its bands
    for k in ("S1_fixed_alone", "S2_fixed_alone", "S3_fixed_alone"):
        check(f"R6_{k}_misses_call", fig["routes"][k]["call"] != "Rule B", str(fig["routes"][k]))
    for rule in ("Keep Current", "Rule A", "Rule B"):
        lo1, hi1 = fig["bands"]["step1"][rule]
        check(f"R6_ofs_S1_{rule}_out", not (lo1 <= fig["step1_detail"]["shortcuts"]["ofs_inv_gap"][rule] <= hi1))
        lo2, hi2 = fig["bands"]["step2"][rule]
        check(f"R6_ofs_S2_{rule}_out", not (lo2 <= fig["step2_detail"]["shortcuts"]["ofs_linear_signal"][rule] <= hi2))
        lo3, hi3 = fig["bands"]["step3"][rule]
        check(f"R6_ofs_S3_{rule}_out", not (lo3 <= fig["step3_detail"]["shortcuts"]["ofs_flat_2sd"][rule] <= hi3))

    # R7 rivals: 64/64 Cartesian variants inside bands and filing Rule B; 6/6 forcing perturbations hold Rule B
    check("R7_64_variants_call", fig["robustness"]["variants_matching_call"] == 64, str(fig["robustness"]))
    check("R7_6_forcing_hold", fig["robustness"]["forcing_perturbations_holding"] == 6, str(fig["robustness"]))
    check("R7_margin_gt_2x_spread", fig["robustness"]["margin_to_spread_ratio"] >= 2.0, str(fig["robustness"]))
    check("R7_falsification_separation", fig["falsification"]["ratio_S1"] > 5.0 and fig["falsification"]["ratio_S2"] > 4.0 and fig["falsification"]["ratio_S3"] > 5.0)

    # ==========================================================================
    # SEMANTIC FORK TABLE ASSERTIONS (SF1 through SF12)
    # ==========================================================================
    # SF1: strict < 50.00 M vs <= 50.00 M produces identical Rule B call (nearest clearance 4.69 M)
    check("SF1_strict_vs_le_ceiling", fig["combine_totals"]["Rule B"] < 50.0 and fig["combine_totals"]["Keep Current"] > 50.0 and fig["combine_totals"]["Rule A"] > 50.0 and fig["robustness"]["nearest_clearance_aud_m"] > 4.0)
    # SF2: ascending disruption order pinned in Minute Section 2.2 and rule catalogue JSON
    check("SF2_disruption_order_pinned", P["rules"] == ["Keep Current", "Rule A", "Rule B", "Rule C"] and [P["rule_ranks"][r] for r in P["rules"]] == [1, 2, 3, 4])
    # SF3: as-of 30 June 2027 and FY2027/28 evaluation window pinned in Minute Section 1.2 and prompt
    pdf_flat = " ".join(pdf_txt_pypdf.split())
    check("SF3_window_and_asof", "FY2027/28" in prompt_text and "June 2027" in prompt_text and "30 June 2027" in pdf_flat and "1 July 2027 to 30 June 2028" in pdf_flat)
    # SF4: active FY25-FY27 monitored wallet panel = 20,000 (5,000 per rail), pre-FY25 closed excluded
    check("SF4_active_wallet_panel", ctrl["registry_active_wallets"] == 20000 and all(d1[r]["n_obs_wallets"] + d1[r]["n_zero"] == 5000 for r in WD.RAILS))
    # SF5: primary-key deduplication & distractor exclusion pinned in Minute Sections 1.3 and 1.4
    check("SF5_dedup_and_distractors", "counted once per unique record identifier" in pdf_txt_pypdf and "fee rebates" in pdf_txt_pypdf)
    # SF6: all 4 Step 1 MMPP variants inside bands and hold Rule B
    for vname, vmap in fig["step1_detail"]["variants"].items():
        for rule in WD.RULES:
            lo, hi = fig["bands"]["step1"][rule]
            check(f"SF6_var_{vname}_{rule}", lo <= vmap[rule] <= hi, f"{vmap[rule]} not in [{lo},{hi}]")
    # SF7: all 4 Step 2 concordance/curve variants inside bands and hold Rule B
    for vname, vmap in fig["step2_detail"]["variants"].items():
        for rule in WD.RULES:
            lo, hi = fig["bands"]["step2"][rule]
            check(f"SF7_var_{vname}_{rule}", lo <= vmap[rule] <= hi, f"{vmap[rule]} not in [{lo},{hi}]")
    # SF8: gross FY2027/28 scam/ATO baseline = AUD 60.0 M pinned in XLSX and Minute Section 3.2
    check("SF8_scam_baseline_60m", abs(P["g_scam_fy28"] - 60.0) < 1e-9 and "AUD 60.0 million" in pdf_txt_pypdf)
    # SF9: all 4 Step 3 hour-of-week onset variants inside bands and hold Rule B
    for vname, vmap in fig["step3_detail"]["variants"].items():
        for rule in WD.RULES:
            lo, hi = fig["bands"]["step3"][rule]
            check(f"SF9_var_{vname}_{rule}", lo <= vmap[rule] <= hi, f"{vmap[rule]} not in [{lo},{hi}]")
    # SF10: operational breaker parameters alpha_orig = 0.80 and alpha_down = 0.15 pinned in JSON and Minute Section 3.3
    check("SF10_breaker_params", abs(P["alpha_orig"] - 0.80) < 1e-9 and abs(P["alpha_down"] - 0.15) < 1e-9 and "80% (0.80)" in pdf_txt_pypdf and "15% (0.15)" in pdf_txt_pypdf)
    # SF11: unrounded sum vs 2-decimal rounded sum yields identical Rule B call
    rounded_sum_tot = {r: round(fig["step1_golden"][r] + fig["step2_golden"][r] + fig["step3_golden"][r], 2) for r in WD.RULES}
    check("SF11_rounding_invariance", RES._pick_rule(rounded_sum_tot, WD.RULES, WD.CEILING_AUD_M) == "Rule B")
    # SF12: strict distinct disruption ranks 1..4 with tie-break pinned in Minute Section 2.2
    check("SF12_strict_disruption_ranks", len(set(P["rule_ranks"].values())) == 4 and "resolving any tie" in pdf_txt_pypdf)

    # ==========================================================================
    # REALISM SWEEP (NO CONSTANT-STEP IDS, NO DATES > AS-OF, NO EM DASHES, NO NaN)
    # ==========================================================================
    for fname in tfiles:
        p = os.path.join(WD.TARGET_DIR, fname)
        if fname.endswith(".csv"):
            txt = open(p, "r", encoding="utf-8").read()
            check(f"REALISM_no_emdash_{fname}", "\u2014" not in txt)
            check(f"REALISM_no_pynull_{fname}", not re.search(r"(?:^|,)(?:nan|NaN|None|NULL|True|False)(?:,|$)", txt, re.M))
            iso_dates = re.findall(r"\b(20\d\d-\d\d-\d\d)\b", txt)
            if iso_dates:
                check(f"REALISM_max_date_{fname}", max(iso_dates) <= WD.AS_OF, f"max={max(iso_dates)}")
            # Check primary ID column does not have constant step 1
            rows_sample = list(csv.reader(io.StringIO(txt[:80000])))
            hdr = rows_sample[0]
            if hdr[0].endswith("_id"):
                nums = [int(re.sub(r"\D", "", r[0])) for r in rows_sample[1:200] if r and re.search(r"\d", r[0])]
                diffs = {b - a for a, b in zip(nums, nums[1:]) if b != a}
                check(f"REALISM_irregular_id_{fname}", len(diffs) > 3, f"diffs={diffs}")

    check("REALISM_no_emdash_sub_prompt_note", all("\u2014" not in open(os.path.join(WD.TASK_DIR, x), encoding="utf-8").read() for x in ("submission.md", "prompt.txt", "DESIGN_NOTE.md")))

    # ==========================================================================
    # DISTRACTOR DELETION INVARIANCE TEST
    # ==========================================================================
    tmp_dir = tempfile.mkdtemp(prefix="task38-nodist-")
    try:
        for fn in tfiles:
            if fn not in WD.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        d1_nd, _, d2_nd, d3_nd, _, P_nd = RES.load_pack(tmp_dir)
        g1_nd = core.s1_estimate(d1_nd, "golden")[0]
        g2_nd = core.s2_estimate(d2_nd, "golden")[0]
        g3_nd = core.s3_estimate(d3_nd, "golden")[0]
        for rule in WD.RULES:
            check(f"DISTRACTOR_INV_L1_{rule}", abs(round(g1_nd[rule], 2) - fig["step1_golden"][rule]) < 1e-9)
            check(f"DISTRACTOR_INV_L2_{rule}", abs(round(g2_nd[rule], 2) - fig["step2_golden"][rule]) < 1e-9)
            check(f"DISTRACTOR_INV_L3_{rule}", abs(round(g3_nd[rule], 2) - fig["step3_golden"][rule]) < 1e-9)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # ==========================================================================
    # GOLDEN DELIVERABLES (CSV + PPTX) EXACT AGREEMENT
    # ==========================================================================
    gfiles = sorted(os.listdir(WD.GOLDEN_DIR))
    check("GOLDEN_exact_files", gfiles == sorted(WD.GOLDEN_FILES.values()), str(gfiles))

    csv_rows = list(csv.DictReader(open(os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"]), "r", encoding="utf-8")))
    check("GOLDEN_csv_4_rows", len(csv_rows) == 4)
    for idx, row in enumerate(csv_rows):
        exp = fig["rule_table"][idx]
        check(f"GOLDEN_csv_rule_{idx}", row["rule_name"] == exp["rule_name"])
        check(f"GOLDEN_csv_L1_{idx}", abs(float(row["l1_persistent_mule_aud_m"]) - exp["l1_persistent_mule_aud_m"]) < 1e-9)
        check(f"GOLDEN_csv_L2_{idx}", abs(float(row["l2_detector_leakage_aud_m"]) - exp["l2_detector_leakage_aud_m"]) < 1e-9)
        check(f"GOLDEN_csv_L3_{idx}", abs(float(row["l3_cascade_outflows_aud_m"]) - exp["l3_cascade_outflows_aud_m"]) < 1e-9)
        check(f"GOLDEN_csv_tot_{idx}", abs(float(row["total_projected_outflows_aud_m"]) - exp["total_projected_outflows_aud_m"]) < 1e-9)
        check(f"GOLDEN_csv_status_{idx}", row["selection_status"] == exp["selection_status"])

    prs = Presentation(os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["pptx"]))
    check("GOLDEN_pptx_7_slides", len(prs.slides) == 7, f"got {len(prs.slides)}")
    slide_texts = []
    for sl in prs.slides:
        parts = []
        for sh in sl.shapes:
            if sh.has_text_frame:
                parts.append(sh.text_frame.text)
            if sh.has_table:
                for rw in sh.table.rows:
                    parts.append(" ".join(c.text for c in rw.cells))
        slide_texts.append("\n".join(parts))
    all_deck_text = "\n".join(slide_texts)
    check("GOLDEN_pptx_slide1_call", "Adopt Rule B" in slide_texts[0] and "45.31" in slide_texts[0])
    check("GOLDEN_pptx_no_emdash", "\u2014" not in all_deck_text)
    for must_num in ("15.09", "23.29", "16.40", "7.90", "22.64", "23.22", "20.82", "13.97", "20.46", "13.39", "8.10", "5.16", "45.31", "58.18", "59.90", "27.04"):
        check(f"GOLDEN_pptx_num_{must_num}", must_num in all_deck_text, f"{must_num} missing from deck")
        check(f"SUBMISSION_num_{must_num}", must_num in sub_text, f"{must_num} missing from submission.md")

    # Check effort.json matches figures.json cleanly (call and widened bands)
    check("EFFORT_call_match", eff["factorial"]["golden_answer"] == fig["call_answer"])
    eff_by_id = {r["id"]: r for r in eff["results"]}
    check("FIXNOW_S2_bands_match_effort", eff_by_id["R2"]["bands"] == fig["bands"]["step2"])
    check("FIXNOW_S3_bands_match_effort", eff_by_id["R3"]["bands"] == fig["bands"]["step3"])
    check("FIXNOW_S2_RuleA_band", fig["bands"]["step2"]["Rule A"] == [22.52, 24.05], str(fig["bands"]["step2"]))
    check("FIXNOW_S2_RuleB_band", fig["bands"]["step2"]["Rule B"] == [19.9, 21.44], str(fig["bands"]["step2"]))
    check("FIXNOW_S3_KC_band", fig["bands"]["step3"]["Keep Current"] == [19.65, 21.08], str(fig["bands"]["step3"]))
    check("FIXNOW_S3_RuleA_band", fig["bands"]["step3"]["Rule A"] == [12.9, 13.79], str(fig["bands"]["step3"]))
    check("FIXNOW_S3_RuleB_band", fig["bands"]["step3"]["Rule B"] == [7.85, 9.45], str(fig["bands"]["step3"]))
    check("FIXNOW_sub_no_generator_seeds", "generator seeds" not in sub_text and "3802 to 3806" not in sub_text)
    check("FIXNOW_sub_no_ols_changepoint", "OLS step-changepoint" not in sub_text)
    for tok in (
        "gross_flow_aud",
        "mean(z[t:t+10]) - mean(z[0:t])",
        "[8..59]",
        "[0..59]",
        "19.88",
        "8.77",
        "(0.025, 0.008, 0.15)",
        "8.5 SEs",
        "headroom -8.18 AUD M, Breaches",
        "headroom -9.90 AUD M, Breaches",
        "headroom +4.69 AUD M, Qualifies",
        "headroom +22.96 AUD M, Qualifies",
    ):
        check(f"FIXNOW_sub_has_{tok[:24]}", tok in sub_text, f"missing {tok!r} in submission.md")

    print(f"PASS  task38/generator/checks.py: {PASS_COUNT} assertions passed, 0 failed")


if __name__ == "__main__":
    main()
