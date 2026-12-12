#!/usr/bin/env python3
"""task38/generator/checks.py: Comprehensive Stage-3 verification suite (Architecture v3, 70+ assertions) covering:
  - Input gates IG1 to IG4 (12 usable files, 4 categories, 3 large messy CSVs, 2 distractors, zero house tells, disjoint WLT-/END-/ACC- namespaces)
  - Bar block R1 to R7 (raw material, neutral mess, hurried outside bands, no plant, no one thing, one-fact test, rivals)
  - Semantic fork table SF1 through SF12 (every single fork asserted as its own token)
  - Realism sweep (no constant-step IDs, no dates > 2027-06-30, no NaN/None/True/False, no em dashes, positive controls on PDF text)
  - Distractor deletion invariance (deleting both unlabelled distractors leaves every result unchanged)
  - Golden CSV and PPTX exact agreement with figures.json, submission.md, and effort.json
  - 64/64 Cartesian variants, 6/6 +/-20% layer forcing perturbations, and explicit BOOTSTRAP_SEED = 380301
"""
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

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
    pdf_flat = " ".join(pdf_txt_pypdf.split())

    # ==========================================================================
    # INPUT GATES (IG1 - IG4), DISJOINT NAMESPACES & ZERO HOUSE-TEMPLATE TELLS
    # ==========================================================================
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check("IG1_file_count", len(tfiles) == 12, f"expected 12 files, got {len(tfiles)}: {tfiles}")
    check("IG1_exact_v3_manifest", tfiles == sorted(WD.FILES.values()), f"got {tfiles}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("IG1_categories", {".pdf", ".json", ".xlsx", ".csv"}.issubset(exts), f"exts={exts}")
    check("IG1_nonzero_sizes", all(os.path.getsize(os.path.join(WD.TARGET_DIR, f)) > 0 for f in tfiles))

    # Zero stale v2 files remaining in target/
    for stale in ("dual_review_concordance", "model_retraining_cycles", "npp_cascade_events", "rail_minute_telemetry"):
        check(f"IG1_no_stale_v2_{stale}", all(stale not in f for f in tfiles), f"found stale {stale}")

    # IG2: >= 3 large messy CSVs (>= 20,000 rows)
    large_csvs = {}
    for fname in tfiles:
        if fname.endswith(".csv"):
            with open(os.path.join(WD.TARGET_DIR, fname), "r", encoding="utf-8") as fh:
                n_rows = sum(1 for _ in fh) - 1
            if n_rows >= 20000:
                large_csvs[fname] = n_rows
    check("IG2_large_messy_csvs", len(large_csvs) >= 3, f"found {large_csvs}")
    check("IG2_pkyc_gt_100k", large_csvs.get(WD.FILES["reviews_csv"], 0) >= 100000, str(large_csvs))
    check("IG2_ep_claims_gt_100k", large_csvs.get(WD.FILES["ep_claims_csv"], 0) >= 100000, str(large_csvs))
    check("IG2_auth_posture_gt_70k", large_csvs.get(WD.FILES["auth_posture_csv"], 0) >= 70000, str(large_csvs))

    # IG3: 2 unlabelled distractors present in target/ and declared in metadata.json
    check("IG3_distractors_present", all(d in tfiles for d in WD.DISTRACTOR_FILES))
    check("IG3_distractors_in_meta", set(meta["distractor_files"]) == set(WD.DISTRACTOR_FILES))
    check(
        "IG3_distractors_unlabelled",
        all(not re.search(r"distract|unused|ignore|dummy|trap|decoy", d, re.I) for d in tfiles),
    )

    # IG4: Zero house-template tells & strictly disjoint entity namespaces (WLT-, END-, ACC-)
    check("IG4_no_2027_in_filenames", all("2027" not in f for f in tfiles), str(tfiles))
    check("IG4_no_crosswalk_file", all("crosswalk" not in f.lower() for f in tfiles), str(tfiles))
    wb_fc = openpyxl.load_workbook(os.path.join(WD.TARGET_DIR, WD.FILES["forecast_xlsx"]), data_only=True)
    check("IG4_forecast_sheets", wb_fc.sheetnames == ["rail_wallet_forecast", "endpoint_count_forecast", "dispute_volume_growth"], str(wb_fc.sheetnames))
    check("IG4_no_crosswalk_sheet", all("crosswalk" not in s.lower() for s in wb_fc.sheetnames))
    fc_blob = "\n".join(
        str(v) for ws in wb_fc.worksheets for row in ws.iter_rows(values_only=True) for v in row if v is not None
    )
    check("IG4_no_draft_2026", "DRAFT_2026" not in fc_blob)
    check("IG4_no_readme_dict", all(not re.search(r"readme|dictionary|codebook|field_notes|manifest", f, re.I) for f in tfiles))

    # Disjoint entity namespaces check
    wlt_sample = next(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.FILES["registry_csv"]), encoding="utf-8")))["wallet_id"]
    end_sample = next(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.FILES["ep_claims_csv"]), encoding="utf-8")))["endpoint_id"]
    acc_sample = next(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.FILES["auth_posture_csv"]), encoding="utf-8")))["account_id"]
    check("IG4_disjoint_namespaces", wlt_sample.startswith("WLT-") and end_sample.startswith("END-") and acc_sample.startswith("ACC-"),
          f"got {wlt_sample}, {end_sample}, {acc_sample}")

    # ==========================================================================
    # BAR BLOCK (R1 - R7)
    # ==========================================================================
    # R1 raw material: zero forbidden helper/truth columns in any CSV; zero projections in JSON
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["ep_audits_csv"]), "r", encoding="utf-8") as fh:
        aud_cols = next(csv.reader(fh))
    check("R1_audits_no_tier_cadence", all(k not in " ".join(aud_cols).lower() for k in ("tier", "cadence", "remediation", "reset", "tau", "cycle_len")), str(aud_cols))

    with open(os.path.join(WD.TARGET_DIR, WD.FILES["ep_claims_csv"]), "r", encoding="utf-8") as fh:
        cl_cols = next(csv.reader(fh))
    check("R1_claims_no_audit_tau_scam", all(k not in " ".join(cl_cols).lower() for k in ("is_audit", "tau", "tier", "scam", "benign", "cadence")), str(cl_cols))

    with open(os.path.join(WD.TARGET_DIR, WD.FILES["disputes_csv"]), "r", encoding="utf-8") as fh:
        disp_cols = next(csv.reader(fh))
    check("R1_disputes_no_truth", all(k not in " ".join(disp_cols).lower() for k in ("true", "truth", "actual", "gold", "misrep")), str(disp_cols))

    with open(os.path.join(WD.TARGET_DIR, WD.FILES["auth_posture_csv"]), "r", encoding="utf-8") as fh:
        pos_cols = next(csv.reader(fh))
    check("R1_posture_no_fido_anom_loss", all(k not in " ".join(pos_cols).lower() for k in ("anomalous", "fido", "loss", "claim", "ato", "scam")), str(pos_cols))

    with open(os.path.join(WD.TARGET_DIR, WD.FILES["rule_json"]), "r", encoding="utf-8") as fh:
        cat_txt = fh.read()
    check("R1_catalogue_no_projections", all(tok not in cat_txt for tok in ("45.71", "57.11", "59.67", "23.47", "19.68", "27.83")))

    # R2 neutral mess: uncleaned Layer 1 still calls Rule B; realistic duplicates and pre-FY25 closed wallets present
    unc_s1 = fig["step1_detail"]["shortcuts"]["uncleaned_layer1"]
    unc_tot = RES._add_layers(unc_s1, fig["step2_golden"], fig["step3_golden"], WD.RULES)
    unc_call = RES._pick_rule(unc_tot, WD.RULES, WD.CEILING_AUD_M)
    check("R2_neutral_mess_call", unc_call == "Rule B", f"uncleaned call={unc_call}, tots={unc_tot}")
    check("R2_duplicates_present",
          ctrl["reviews_duplicates_removed"] > 500
          and ctrl["audits_duplicates_removed"] > 100
          and ctrl["claims_duplicates_removed"] > 500
          and ctrl["disputes_duplicates_removed"] > 200
          and ctrl["posture_duplicates_removed"] > 500)
    check("R2_closed_pre_fy25_present", ctrl["registry_closed_pre_fy25"] >= 1500)

    # R3 hurried figures strictly outside bands by clear margin (> 0.50 M)
    for rule in ("Keep Current", "Rule A", "Rule B"):
        lo1, hi1 = fig["bands"]["step1"][rule]
        v1 = fig["step1_detail"]["shortcuts"]["voronoi_locf"][rule]
        check(f"R3_S1_hurried_out_{rule}", v1 < lo1 - 0.5 or v1 > hi1 + 0.5, f"{v1} inside [{lo1},{hi1}]")
        lo2, hi2 = fig["bands"]["step2"][rule]
        v2 = fig["step2_detail"]["shortcuts"]["rigorous_audit_ols"][rule]
        check(f"R3_S2_hurried_out_{rule}", v2 < lo2 - 0.5 or v2 > hi2 + 0.5, f"{v2} inside [{lo2},{hi2}]")
        lo3, hi3 = fig["bands"]["step3"][rule]
        v3 = fig["step3_detail"]["shortcuts"]["rigorous_intake_trend"][rule]
        check(f"R3_S3_hurried_out_{rule}", v3 < lo3 - 0.5 or v3 > hi3 + 0.5, f"{v3} inside [{lo3},{hi3}]")

    # R4 no plant: positive controls on PDF text via pypdf AND pdftotext -layout, plus zero design-term leaks
    check("R4_pdf_positive_control_pypdf",
          "AUD 50.00 million" in pdf_flat and "CP-RC-FY28-04" in pdf_flat and "empirical estimates" in pdf_flat)
    check("R4_pdf_positive_control_layout",
          "AUD 50.00 million" in " ".join(pdf_txt_layout.split()) and "CP-RC-FY28-04" in pdf_txt_layout)
    forbidden_terms = (
        "MMPP", "Markov", "occupancy likelihood", "remediation", "reset", "credential rotation",
        "inter-audit", "drift", "TWFE", "fixed effects", "weeks_since_last_audit", "probation",
        "cadence", "misreport", "misclassif", "FIDO2", "passkey", "SMS-OTP", "legacy_sms",
        "Simpson", "reversal", "adjust for", "additive-intensity", "Poisson", "deconvolv", "ground truth",
    )
    for bad in forbidden_terms:
        check(f"R4_pdf_no_leak_{bad}", bad.lower() not in pdf_flat.lower(), f"found leaked term {bad!r} in PDF")
    # Also check word-boundary tau not leaked in PDF
    check("R4_pdf_no_leak_tau", not re.search(r"\btau\b", pdf_flat, re.I), "found 'tau' in PDF")

    # R5 no one thing: hidden factors operate across ALL 4 rails in Steps 1, 2, and 3
    ratios_s1 = [fig["step1_detail"]["rails"][r]["nu_ratio"] for r in WD.RAILS]
    check("R5_S1_footprint_all_rails", max(ratios_s1) > 3.5 and min(ratios_s1) < 0.30 and sum(abs(x - 1.0) > 0.5 for x in ratios_s1) == 4)
    ratios_s2 = [fig["step2_detail"]["rails"][r]["peak_to_cont_ratio"] for r in WD.RAILS]
    pooled_s2 = [fig["step2_detail"]["rails"][r]["pooled_u_diff"] for r in WD.RAILS]
    check("R5_S2_footprint_all_rails", min(ratios_s2) > 1.40 and max(ratios_s2) > 1.90 and all(d < 0 for d in pooled_s2))
    corrs_s3 = [fig["step3_detail"]["rails"][r]["raw_corr_x_y"] for r in WD.RAILS]
    est_ato_s3 = [fig["step3_detail"]["rails"][r]["est_ato_share_pct"] for r in WD.RAILS]
    check("R5_S3_footprint_all_rails", all(c < 0 for c in corrs_s3) and min(est_ato_s3) < 10.0 and max(est_ato_s3) > 65.0)

    # R6 one-fact test: each single-step fix alone on reflex still misses Rule B; each 1-step post-hint shortcut misses its bands
    for k in ("S1_fixed_alone", "S2_fixed_alone", "S3_fixed_alone"):
        check(f"R6_{k}_misses_call", fig["routes"][k]["call"] != "Rule B", str(fig["routes"][k]))
    for rule in ("Keep Current", "Rule A", "Rule B"):
        lo1, hi1 = fig["bands"]["step1"][rule]
        check(f"R6_ofs_S1_{rule}_out", not (lo1 <= fig["step1_detail"]["shortcuts"]["ofs_inv_gap"][rule] <= hi1))
        lo2, hi2 = fig["bands"]["step2"][rule]
        check(f"R6_ofs_S2_{rule}_out", not (lo2 <= fig["step2_detail"]["shortcuts"]["ofs_raw_tau_diff"][rule] <= hi2))
        lo3, hi3 = fig["bands"]["step3"][rule]
        check(f"R6_ofs_S3_{rule}_out", not (lo3 <= fig["step3_detail"]["shortcuts"]["ofs_unweighted_x_ols"][rule] <= hi3))

    # R7 rivals: 64/64 Cartesian variants hold Rule B, 6/6 forcing hold Rule B, falsification separation > 50x
    check("R7_64_variants_call", fig["robustness"]["variants_matching_call"] == 64, str(fig["robustness"]))
    check("R7_6_forcing_hold", fig["robustness"]["forcing_perturbations_holding"] == 6, str(fig["robustness"]))
    check("R7_margin_gt_5x_spread", fig["robustness"]["margin_to_spread_ratio"] >= 5.0, str(fig["robustness"]))
    check("R7_falsification_separation",
          fig["falsification"]["ratio_S1"] > 50.0
          and fig["falsification"]["ratio_S2"] > 50.0
          and fig["falsification"]["ratio_S3"] > 50.0)

    # ==========================================================================
    # SEMANTIC FORK TABLE ASSERTIONS (SF1 through SF12)
    # ==========================================================================
    # SF1: strict < 50.00 M vs <= 50.00 M ceiling
    check("SF1_strict_vs_le_ceiling",
          fig["combine_totals"]["Rule B"] < 50.0
          and fig["combine_totals"]["Keep Current"] > 50.0
          and fig["combine_totals"]["Rule A"] > 50.0
          and fig["robustness"]["nearest_clearance_aud_m"] > 4.0)
    # SF2: candidate disruption order pinned in CP-RC-FY28-04 Section 2.2 and catalogue JSON
    check("SF2_disruption_order_pinned",
          P["rules"] == ["Keep Current", "Rule A", "Rule B", "Rule C"]
          and [P["rule_ranks"][r] for r in P["rules"]] == [1, 2, 3, 4])
    # SF3: as-of 30 June 2027 and FY2027/28 evaluation window pinned in prompt and Minute Section 1.2
    check("SF3_window_and_asof",
          "FY2027/28" in prompt_text and "June 2027" in prompt_text
          and "30 June 2027" in pdf_flat and "1 July 2027 to 30 June 2028" in pdf_flat)
    # SF4: active FY25-FY27 monitored wallet panel = 20,000 (5,000/rail), pre-FY25 closed excluded
    check("SF4_active_wallet_panel",
          ctrl["registry_active_wallets"] == 20000
          and all(d1[r]["n_obs_wallets"] + d1[r]["n_zero"] == 5000 for r in WD.RAILS))
    # SF5: primary-key deduplication and out-of-scope distractor exclusion pinned in Minute Sections 1.3-1.4
    check("SF5_dedup_and_distractors",
          "counted once per unique record identifier" in pdf_flat and "fee rebates" in pdf_flat)
    # SF6: all 4 Step 1 MMPP variants inside bands and hold Rule B
    for vname, vmap in fig["step1_detail"]["variants"].items():
        for rule in WD.RULES:
            lo, hi = fig["bands"]["step1"][rule]
            check(f"SF6_var_{vname}_{rule}", lo <= vmap[rule] <= hi, f"{vmap[rule]} not in [{lo},{hi}]")
    # SF7: all Step 2 inter-audit TWFE variants inside bands and hold Rule B
    for vname, vmap in fig["step2_detail"]["variants"].items():
        for rule in WD.RULES:
            lo, hi = fig["bands"]["step2"][rule]
            check(f"SF7_var_{vname}_{rule}", lo <= vmap[rule] <= hi, f"{vmap[rule]} not in [{lo},{hi}]")
    # SF8: equal-weighted commercial endpoint average across all 640 active endpoints (160/rail)
    check("SF8_endpoint_equal_weighting",
          ctrl["active_endpoints_total"] == 640
          and "equal-weighted across all active commercial endpoints" in pdf_flat)
    # SF9: all 4 Step 3 additive-intensity deconvolution variants inside bands and hold Rule B
    for vname, vmap in fig["step3_detail"]["variants"].items():
        for rule in WD.RULES:
            lo, hi = fig["bands"]["step3"][rule]
            check(f"SF9_var_{vname}_{rule}", lo <= vmap[rule] <= hi, f"{vmap[rule]} not in [{lo},{hi}]")
    # SF10: rail-specific certified ATO and APP scam control efficiencies in catalogue JSON and Minute Section 3.3
    check("SF10_rail_specific_controls",
          abs(P["dispute_ctrl"]["Rule B"]["payid_p2p"][1] - 0.86) < 1e-9
          and abs(P["dispute_ctrl"]["Rule B"]["outbound_remit"][0] - 0.88) < 1e-9
          and "rail-specific interception efficiencies" in pdf_flat)
    # SF11: unrounded vs 2-decimal rounded additive Combine preserves identical Rule B call
    rounded_sum_tot = {r: round(fig["step1_golden"][r] + fig["step2_golden"][r] + fig["step3_golden"][r], 2) for r in WD.RULES}
    check("SF11_rounding_invariance", RES._pick_rule(rounded_sum_tot, WD.RULES, WD.CEILING_AUD_M) == "Rule B")
    # SF12: strict distinct disruption ranks 1..4 with tie-break pinned in Minute Section 2.2
    check("SF12_strict_disruption_ranks",
          len(set(P["rule_ranks"].values())) == 4 and "resolving any tie" in pdf_flat)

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
            rows_sample = list(csv.reader(io.StringIO(txt[:80000])))
            hdr = rows_sample[0]
            if hdr[0].endswith("_id"):
                nums = [int(re.sub(r"\D", "", r[0])) for r in rows_sample[1:200] if r and re.search(r"\d", r[0])]
                diffs = {b - a for a, b in zip(nums, nums[1:]) if b != a}
                check(f"REALISM_irregular_id_{fname}", len(diffs) > 3, f"diffs={diffs}")

    check("REALISM_no_emdash_sub_prompt_note",
          all("\u2014" not in open(os.path.join(WD.TASK_DIR, x), encoding="utf-8").read() for x in ("submission.md", "prompt.txt", "DESIGN_NOTE.md")))

    # ==========================================================================
    # DISTRACTOR DELETION INVARIANCE TEST
    # ==========================================================================
    tmp_dir = tempfile.mkdtemp(prefix="task38-nodist-")
    try:
        for fn in tfiles:
            if fn not in WD.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        d1_nd, _, d2_nd, d3_nd, _, _ = RES.load_pack(tmp_dir)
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
    # GOLDEN DELIVERABLES (CSV + PPTX) & SUBMISSION / EFFORT EXACT AGREEMENT
    # ==========================================================================
    gfiles = sorted(os.listdir(WD.GOLDEN_DIR))
    check("GOLDEN_exact_files", gfiles == sorted(WD.GOLDEN_FILES.values()), str(gfiles))

    csv_rows = list(csv.DictReader(open(os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"]), "r", encoding="utf-8")))
    check("GOLDEN_csv_4_rows", len(csv_rows) == 4)
    for idx, row in enumerate(csv_rows):
        exp = fig["rule_table"][idx]
        check(f"GOLDEN_csv_rule_{idx}", row["rule_name"] == exp["rule_name"])
        check(f"GOLDEN_csv_L1_{idx}", abs(float(row["l1_persistent_mule_aud_m"]) - exp["l1_persistent_mule_aud_m"]) < 1e-9)
        check(f"GOLDEN_csv_L2_{idx}", abs(float(row["l2_endpoint_scam_aud_m"]) - exp["l2_endpoint_scam_aud_m"]) < 1e-9)
        check(f"GOLDEN_csv_L3_{idx}", abs(float(row["l3_disputed_transfer_aud_m"]) - exp["l3_disputed_transfer_aud_m"]) < 1e-9)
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
    check("GOLDEN_pptx_slide1_call", "Adopt Rule B" in slide_texts[0] and f"{fig['combine_totals']['Rule B']:.2f}" in slide_texts[0])
    check("GOLDEN_pptx_no_emdash", "\u2014" not in all_deck_text)

    for r in WD.RULES:
        for val in (fig["step1_golden"][r], fig["step2_golden"][r], fig["step3_golden"][r], fig["combine_totals"][r]):
            tok = f"{val:.2f}"
            check(f"GOLDEN_pptx_num_{r}_{tok}", tok in all_deck_text, f"{tok} missing from deck")
            check(f"SUBMISSION_num_{r}_{tok}", tok in sub_text, f"{tok} missing from submission.md")

    check("SUBMISSION_explicit_bootstrap_seed", f"BOOTSTRAP_SEED = {WD.BOOTSTRAP_SEED}" in sub_text)
    check("SUBMISSION_no_stump_block_before_runs", "## How is each model stumped?" not in sub_text)
    check("EFFORT_call_match", eff["factorial"]["golden_answer"] == fig["call_answer"])
    eff_by_id = {r["id"]: r for r in eff["results"]}
    check("EFFORT_S1_bands_match", eff_by_id["R1"]["bands"] == fig["bands"]["step1"])
    check("EFFORT_S2_bands_match", eff_by_id["R2"]["bands"] == fig["bands"]["step2"])
    check("EFFORT_S3_bands_match", eff_by_id["R3"]["bands"] == fig["bands"]["step3"])

    print(f"PASS  task38/generator/checks.py: {PASS_COUNT} assertions passed, 0 failed")


if __name__ == "__main__":
    main()
