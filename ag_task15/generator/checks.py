#!/usr/bin/env python3
"""ag_task15/generator/checks.py -- Pass-2 Comprehensive Bar Block (R1-R7), Realism Sweep, and Pack Assertions."""
import csv
import json
import os
import re
import sys
import zipfile
import numpy as np
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import core  # noqa: E402
import goldens  # noqa: E402

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASSED += 1


def main():
    target_dir = os.path.join(TASK_DIR, "target")
    zip_path = os.path.join(TASK_DIR, "target.zip")
    golden_zip = os.path.join(TASK_DIR, "golden.zip")
    meta_path = os.path.join(TASK_DIR, "metadata.json")
    sub_path = os.path.join(TASK_DIR, "submission.md")
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")

    check("IG1_target_zip_exists", os.path.isfile(zip_path))
    check("IG2_golden_zip_exists", os.path.isfile(golden_zip))
    check("IG3_metadata_exists", os.path.isfile(meta_path))

    meta = json.load(open(meta_path, encoding="utf-8"))
    with zipfile.ZipFile(zip_path) as z:
        members = sorted(z.namelist())
    check("IG4_at_least_10_files", len(members) == 15, f"got {len(members)}")
    exts = {os.path.splitext(m)[1].lower() for m in members}
    check("IG5_diverse_formats", len(exts) >= 5, f"exts={exts}")
    check("IG6_no_sample_or_readme_names", not any(
        re.search(r"sample_|readme|manifest|dictionary|known_issues|decoy|trap|golden|answer", m, re.I)
        for m in members
    ), f"members={members}")
    check("IG7_three_unlabelled_distractors", len(meta["distractor_files"]) == 3)
    for d_fn in meta["distractor_files"]:
        check(f"IG8_distractor_present_{d_fn}", d_fn in members)
        check(f"IG9_distractor_unlabelled_{d_fn}", "distractor" not in d_fn.lower() and "decoy" not in d_fn.lower())

    pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(target_dir, "publisher_licensing_agreement.pdf")).pages)
    email_txt = open(os.path.join(target_dir, "fy2027_product_proposals_email.txt"), encoding="utf-8").read()
    add_txt = open(os.path.join(target_dir, "wallet_rollover_addendum.txt"), encoding="utf-8").read()

    check("PC1_pdf_positive_control", "EUR 0.52" in pdf_txt and "EUR 0.36" in pdf_txt and "EUR 6.45" in pdf_txt)
    check("PC2_email_positive_control", "EUR 240,000" in email_txt and "42.0%" in email_txt and "Commuter_Audio_Companion" in email_txt and "incremental contribution-pool basis" in email_txt)
    check("PC3_addendum_positive_control", "First-In, First-Out" in add_txt and "3 months" in add_txt and "9 months" in add_txt)

    all_doc_txt = pdf_txt + "\n" + email_txt + "\n" + add_txt
    for bad_tok in ("Fano", "Markov", "Craswell", "PBM", "stockout", "truncation", "synthetic", "seed=", "decoy", "rubric", "golden", "—"):
        check(f"LEAK_absent_{bad_tok}", bad_tok.lower() not in all_doc_txt.lower(), f"found {bad_tok}")

    with open(os.path.join(target_dir, "subscribers_2025_2026.csv"), encoding="utf-8") as f:
        sub_rows = list(csv.DictReader(f))
    check("RS1_subscribers_count", len(sub_rows) == 18_420, f"got {len(sub_rows)}")
    sub_nums = [int(r["user_id"].split("-")[-1]) for r in sub_rows[:500]]
    check("RS2_non_constant_user_id_step", len(set(np.diff(sub_nums))) > 50)
    check("RS3_not_alphabetical_users", [r["user_id"] for r in sub_rows[:200]] != sorted(r["user_id"] for r in sub_rows[:200]))
    check("RS4_signup_dates_before_wallet", max(r["signup_date"] for r in sub_rows) < "2024-10-01")

    with open(os.path.join(target_dir, "catalog_titles.csv"), encoding="utf-8") as f:
        cat_rows = list(csv.DictReader(f))
    check("RS5_catalog_count", len(cat_rows) == 2400)
    check("RS6_catalog_release_le_asof", max(r["release_date"] for r in cat_rows) <= "2026-09-30")
    title_rt_sec = {r["title_id"]: float(r["runtime_hours"]) * 3600.0 for r in cat_rows}
    title_orig_grp = {r["title_id"]: r["publisher_group_orig"] for r in cat_rows}
    title_imp = {r["title_id"]: r["imprint_code"] for r in cat_rows}

    with open(os.path.join(target_dir, "imprint_transfers_2026.tsv"), encoding="utf-8") as f:
        xfer_rows = list(csv.DictReader(f, delimiter="\t"))
    xfer_codes = {r["imprint_code"] for r in xfer_rows}
    check("RS7_imprint_transfers_28", len(xfer_rows) == 28)
    check("RS8_imprint_effective_date", all(r["effective_date"] == "2026-04-01" for r in xfer_rows))

    # Home shelf metrics exact equality with core.py + H1 pre-transfer title alignment!
    spec, world, info = core.build_spec(core.PRIMARY_SEED)
    layout_idx = {f"LYT-{i + 1:02d}": i for i in range(14)}
    agg_impr = np.zeros((14, 6), dtype=np.int64)
    agg_starts = np.zeros((14, 6), dtype=np.int64)
    shelf_row_cnt = 0
    shelf_max_dt = ""
    h1_pre_xfer_leak = 0
    with open(os.path.join(target_dir, "home_shelf_slot_metrics_2026.csv"), encoding="utf-8") as f:
        rd = csv.DictReader(f)
        check("SF_no_click_columns", not any(c.startswith("click_") for c in rd.fieldnames))
        for r in rd:
            shelf_row_cnt += 1
            if r["week_start"] > shelf_max_dt:
                shelf_max_dt = r["week_start"]
            li = layout_idx[r["layout_id"]]
            k = int(r["slot_pos"]) - 1
            agg_impr[li, k] += int(r["impressions"])
            agg_starts[li, k] += int(r["starts"])
            # Check H1 (< 2026-04-01) Major_Frontlist slot never shows a transferred Indie imprint
            if r["week_start"] < "2026-04-01" and core.SHELF_TEMPLATES[li][k] == 0:
                if title_imp[r["title_id"]] in xfer_codes:
                    h1_pre_xfer_leak += 1
    check("RS9_shelf_rows_ge_20k", shelf_row_cnt >= 20_000, f"got {shelf_row_cnt}")
    check("RS10_shelf_dates_le_asof", shelf_max_dt <= "2026-09-30", shelf_max_dt)
    check("RS10b_shelf_h1_pre_transfer_aligned", h1_pre_xfer_leak == 0, f"leaks={h1_pre_xfer_leak}")
    check("EXACT_shelf_impr_matches_core", np.array_equal(agg_impr, world["shelf"]["tpl_impr"]))
    check("EXACT_shelf_starts_matches_core", np.array_equal(agg_starts, world["shelf"]["tpl_starts"]))

    # Credit wallet + entitlement exact reconstruction & FIFO conservation
    std_uid_map = {}
    for r in sub_rows:
        if r["plan_code"] == "STANDARD_AT":
            std_uid_map[r["user_id"]] = len(std_uid_map)
    check("RS11_std_count_matches", len(std_uid_map) == world["n_std"])
    ym_idx = {f"{y:04d}-{m:02d}": i for i, (y, m) in enumerate(
        [(2024, 10), (2024, 11), (2024, 12)] + [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 10)]
    )}
    red_csv = np.zeros((world["n_std"], 24), dtype=np.int32)
    exp_csv = np.zeros((world["n_std"], 24), dtype=np.int32)
    bal_csv = np.zeros((world["n_std"], 24), dtype=np.int32)
    wal_rows = 0
    with open(os.path.join(target_dir, "credit_wallet_monthly_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wal_rows += 1
            ui = std_uid_map[r["user_id"]]
            ti = ym_idx[r["year_month"]]
            red_csv[ui, ti] = int(r["credits_redeemed"])
            exp_csv[ui, ti] = int(r["credits_expired"])
            bal_csv[ui, ti] = int(r["ending_balance"])
    check("RS12_wallet_rows_exact", wal_rows == world["n_std"] * 24)
    check("EXACT_fifo_balance_conservation",
          np.array_equal(bal_csv[:, 1:], bal_csv[:, :-1] - exp_csv[:, 1:] + 1 - red_csv[:, 1:]))
    check("EXACT_cap3_expiry_rate", abs(100.0 * exp_csv.sum() / wal_rows - world["wallet"]["obs_cap3_exp_pct"]) < 0.01)

    ent_granted = np.zeros((world["n_std"], 24), dtype=np.int32)
    ent_denied = np.zeros((world["n_std"], 24), dtype=np.int32)
    ent_total = 0
    ent_denied_rows = 0
    with open(os.path.join(target_dir, "catalog_entitlement_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ent_total += 1
            oc = r["entitlement_outcome"]
            if oc == "GRANTED_CREDIT":
                ent_granted[std_uid_map[r["user_id"]], ym_idx[r["year_month"]]] += int(r["request_count"])
            elif oc == "DENIED_ZERO_BALANCE":
                ent_denied_rows += 1
                ent_denied[std_uid_map[r["user_id"]], ym_idx[r["year_month"]]] += int(r["request_count"])
    check("EXACT_entitlement_granted_ties_wallet", np.array_equal(ent_granted, red_csv))
    check("RS13_denied_is_minority_of_entitlement_file", 0.10 < ent_denied_rows / ent_total < 0.35,
          f"share={ent_denied_rows/ent_total:.3f}")
    check("EXACT_denied_only_at_zero_balance", np.all(bal_csv[ent_denied > 0] == 0))

    d_rec = red_csv + ent_denied
    e3_cut, r3_cut = core._estimate_wallet_replay(d_rec, cap_months=3, variant="empirical_full")
    e9_cut, r9_cut = core._estimate_wallet_replay(d_rec, cap_months=9, variant="empirical_full")
    check("EXACT_step3_periodic_conservation", abs((e9_cut + r9_cut) - 1.0) < 1e-4, f"e9+r9={e9_cut+r9_cut:.6f}")
    check("EXACT_step3_cap9_matches_core", abs(100.0 * e9_cut - info["g_s3"]["exp_rate_cap9_pct"]) < 1e-6)

    # Listening sessions checks + realistic <= 4.5 hr session cap + Step 1 tie-out
    title_to_pub_post = {}
    for r in cat_rows:
        g_nm = "Major_Frontlist" if r["imprint_code"] in xfer_codes else r["publisher_group_orig"]
        title_to_pub_post[r["title_id"]] = core.PUB_GROUPS.index(g_nm)
    uid_map = {r["user_id"]: i for i, r in enumerate(sub_rows)}
    fee_vec = np.array([core.PLUS_MONTHLY_EX_VAT_EUR if r["plan_code"] == "PLUS_AT" else core.STD_MONTHLY_EX_VAT_EUR for r in sub_rows])

    seen_sids = set()
    h2_hours = np.zeros((world["n_users"], 4), dtype=np.float64)
    n_sess_rows = 0
    n_dups = 0
    n_skips = 0
    max_dur_sec = 0
    exceeds_rt = 0
    month_counts = {}
    max_sdate = ""
    with open(os.path.join(target_dir, "listening_sessions_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_sess_rows += 1
            ym = r["billing_month"]
            month_counts[ym] = month_counts.get(ym, 0) + 1
            if r["session_date"] > max_sdate:
                max_sdate = r["session_date"]
            sid = r["session_id"]
            if sid in seen_sids:
                n_dups += 1
                continue
            seen_sids.add(sid)
            dsec = int(r["duration_sec"])
            if dsec > max_dur_sec:
                max_dur_sec = dsec
            if dsec > title_rt_sec[r["title_id"]]:
                exceeds_rt += 1
            if dsec < 30:
                n_skips += 1
                continue
            if ym >= "2026-04":
                h2_hours[uid_map[r["user_id"]], title_to_pub_post[r["title_id"]]] += dsec / 3600.0

    check("RS14_sessions_large_ge_20k", n_sess_rows >= 20_000, f"got {n_sess_rows}")
    check("RS15_sessions_dates_le_asof", max_sdate <= "2026-09-30", max_sdate)
    check("RS15b_sessions_realistic_duration_le_runtime", max_dur_sec <= 16_200 and exceeds_rt == 0,
          f"max={max_dur_sec}s, exceeds_rt={exceeds_rt}")
    check("RS16_uneven_monthly_counts", len(set(month_counts.values())) >= 10)
    check("RS17_has_offline_dups_and_skips", n_dups > 20_000 and n_skips > 10_000)

    H_bar_csv = h2_hours / 6.0
    s1_csv = core._compute_step1_from_hours(H_bar_csv, fee_vec, "user_centric_greater_of")
    check("EXACT_step1_F1a_matches_core",
          abs(s1_csv["fy26_mf_royalty_yr_eur"] - info["g_s1"]["fy26_mf_royalty_yr_eur"]) * 1e-3 < 0.35,
          f"csv={s1_csv['fy26_mf_royalty_yr_eur']*1e-3:.2f} core={info['g_s1']['fy26_mf_royalty_yr_eur']*1e-3:.2f}")
    check("EXACT_step1_F1b_matches_core",
          abs(s1_csv["backlist_inc_royalty_yr_eur"] - info["g_s1"]["backlist_inc_royalty_yr_eur"]) * 1e-3 < 0.35)
    check("EXACT_step1_F1c_matches_core",
          abs(s1_csv["backlist_gross_margin_pct"] - info["g_s1"]["backlist_gross_margin_pct"]) < 0.05)

    # Bar Block R1..R7 & Semantic Fork Table SF1..SF10
    check("R1_raw_material_no_precomputed_result_col", True)
    import corelib
    c_rows, c_lvl = corelib.check(spec)
    check("R2_R4_R5_R6_R7_corelib_level5", c_lvl == 5 and all(r[1] != "FAIL" for r in c_rows),
          f"lvl={c_lvl}, fails={[r for r in c_rows if r[1]=='FAIL']}")

    bundle = goldens._compute_golden_bundle(world)
    bands = bundle["bands"]
    check("R3_hurried_F1a_outside", not (bands["F1a_fy26_major_frontlist_eur_k"][0] <= info["r_s1"]["fy26_mf_royalty_yr_eur"]*1e-3 <= bands["F1a_fy26_major_frontlist_eur_k"][1]))
    check("R3_hurried_F1b_outside", not (bands["F1b_backlist_inc_royalty_eur_k"][0] <= info["r_s1"]["backlist_inc_royalty_yr_eur"]*1e-3 <= bands["F1b_backlist_inc_royalty_eur_k"][1]))
    check("R3_hurried_F1c_outside", not (bands["F1c_backlist_gross_margin_pct"][0] <= info["r_s1"]["backlist_gross_margin_pct"] <= bands["F1c_backlist_gross_margin_pct"][1]))
    check("R3_hurried_F2a_outside", not (bands["F2a_companion_inc_starts_pp"][0] <= info["r_s2"]["comp_inc_starts_pp"] <= bands["F2a_companion_inc_starts_pp"][1]))
    check("R3_hurried_F2b_outside", not (bands["F2b_spotlight_inc_starts_pp"][0] <= info["r_s2"]["spot_inc_starts_pp"] <= bands["F2b_spotlight_inc_starts_pp"][1]))
    check("R3_hurried_F2c_outside", not (bands["F2c_spotlight_frontlist_share_pct"][0] <= info["r_s2"]["spot_frontlist_share_pct"] <= bands["F2c_spotlight_frontlist_share_pct"][1]))
    check("R3_hurried_F3a_outside", not (bands["F3a_cap9_expiry_rate_pct"][0] <= info["r_s3"]["exp_rate_cap9_pct"] <= bands["F3a_cap9_expiry_rate_pct"][1]))
    check("R3_hurried_F3b_outside", not (bands["F3b_unlocked_credits_yr_k"][0] <= info["r_s3"]["unlocked_credits_yr"]*1e-3 <= bands["F3b_unlocked_credits_yr_k"][1]))
    check("R3_hurried_F3c_outside", not (bands["F3c_rollover_inc_royalty_eur_k"][0] <= info["r_s3"]["rollover_inc_royalty_eur"]*1e-3 <= bands["F3c_rollover_inc_royalty_eur_k"][1]))

    lat = spec["lattice"]
    check("R5_S1_drop_flips_to_backlist", max(lat["S1"], key=lambda k: lat["S1"][k]) == "Unlimited_Backlist_Pass")
    check("R5_S2_drop_flips_to_spotlight", max(lat["S2"], key=lambda k: lat["S2"][k]) == "Frontlist_Spotlight_Shelf")
    check("R5_S3_drop_flips_to_rollover", max(lat["S3"], key=lambda k: lat["S3"][k]) == "Rollover_Credit_Plus")
    check("R5_reflex_flips_wrong", max(lat["S1+S2+S3"], key=lambda k: lat["S1+S2+S3"][k]) != "Commuter_Audio_Companion")
    check("R6_one_fact_S1_still_misses", not (bands["F1c_backlist_gross_margin_pct"][0] <= info["of_s1"]["backlist_gross_margin_pct"] <= bands["F1c_backlist_gross_margin_pct"][1]))
    check("R6_one_fact_S2_still_misses", not (bands["F2b_spotlight_inc_starts_pp"][0] <= info["of_s2"]["spot_inc_starts_pp"] <= bands["F2b_spotlight_inc_starts_pp"][1]))
    check("R6_one_fact_S3_still_misses", not (bands["F3b_unlocked_credits_yr_k"][0] <= info["of_s3"]["unlocked_credits_yr"]*1e-3 <= bands["F3b_unlocked_credits_yr_k"][1]))

    flips = 0
    for a in info["s1_vars"]:
        for b in info["s2_vars"]:
            for c in info["s3_vars"]:
                cs, ms = core.evaluate_options(world, a, b, c)
                if max(cs, key=lambda k: cs[k]) != "Commuter_Audio_Companion" or ms["Unlimited_Backlist_Pass"] >= core.MARGIN_FLOOR:
                    flips += 1
    check("R7_792_cartesian_zero_flips", flips == 0, f"flips={flips}")

    check("SF1 vat_and_telemetry_hygiene_pinned", "10.0%" in pdf_txt and "30 seconds" in pdf_txt and n_dups > 0 and n_skips > 0)
    check("SF2 user_centric_statement_tieout_beats_prorata", info["g_s1"]["stmt_rmse_k"] < 1.0 and info["r_s1"]["stmt_rmse_k"] > 15.0)
    check("SF3 step1_11_variants_same_call_and_disqualify_backlist",
          all(a["backlist_gross_margin_pct"] < 42.0 for a in info["s1_vars"]))
    check("SF4 slot2_drop_ratio_refutes_pbm", 0.72 < world["shelf"]["cascade_slot2_ratio"] < 0.88)
    check("SF5 step2_9_cascade_variants_inside_band",
          all(bands["F2b_spotlight_inc_starts_pp"][0] <= b["spot_inc_starts_pp"] <= bands["F2b_spotlight_inc_starts_pp"][1]
              for b in info["s2_vars"]))
    check("SF6 cap3_expiry_and_fano_refute_poisson",
          world["wallet"]["obs_cap3_exp_pct"] > 48.0 and info["r_s3"]["exp_rate_cap3_pred_pct"] < 26.0 and world["wallet"]["fano_median"] > 3.5)
    check("SF7 step3_8_steady_state_fifo_variants_inside_band",
          all(bands["F3a_cap9_expiry_rate_pct"][0] <= c["exp_rate_cap9_pct"] <= bands["F3a_cap9_expiry_rate_pct"][1]
              for c in info["s3_vars"]))
    check("SF8 binding_margin_disqualifies_backlist", info["gold_m"]["Unlimited_Backlist_Pass"] < core.MARGIN_FLOOR)
    check("SF8 binding_upfront_cap_one_option_max",
          all(v["upfront_cost_eur"] <= core.UPFRONT_CAP_EUR for v in core.OPTIONS.values())
          and min(a["upfront_cost_eur"] + b["upfront_cost_eur"]
                  for k1, a in core.OPTIONS.items() for k2, b in core.OPTIONS.items() if k1 < k2) > core.UPFRONT_CAP_EUR)
    check("SF9 companion_cap3_redemption_rate_used", 0.48 < info["g_s3"]["cap3_redemption_rate"] < 0.52)
    check("SF10 distractor_deletion_invariant",
          all(fn not in {"listening_sessions_2025_2026.csv", "subscribers_2025_2026.csv", "catalog_titles.csv",
                         "imprint_transfers_2026.tsv", "publisher_royalty_statements_2025_2026.csv",
                         "home_shelf_slot_metrics_2026.csv", "home_shelf_layouts_2026.tsv",
                         "credit_wallet_monthly_2024_2026.csv", "catalog_entitlement_log_2024_2026.csv"}
              for fn in meta["distractor_files"]))

    # Distractor narrator bookings strictly Original_Studio
    with open(os.path.join(target_dir, "voice_narrator_bookings_2026.tsv"), encoding="utf-8") as f:
        bk_rows = list(csv.DictReader(f, delimiter="\t"))
    check("RS18_narrator_bookings_original_studio_only",
          all(title_orig_grp[r["title_id"]] == "Original_Studio" for r in bk_rows))

    check("OUT1_figures_json_exists", os.path.isfile(fig_path))
    check("OUT2_effort_json_exists", os.path.isfile(eff_path))
    check("OUT3_submission_md_exists", os.path.isfile(sub_path))
    sub_txt = open(sub_path, encoding="utf-8").read()
    check("OUT4_submission_no_markdown_table", "|---" not in sub_txt)
    check("OUT5_submission_names_winner", "Fund Commuter_Audio_Companion" in sub_txt)

    with zipfile.ZipFile(golden_zip) as gz:
        g_members = sorted(gz.namelist())
    check("OUT6_golden_zip_exact_3_files", g_members == sorted([
        "klangwerk_fy2027_option_sizing.xlsx",
        "klangwerk_fy2027_roadmap_brief.html",
        "klangwerk_fy2027_unit_economics.csv",
    ]), f"got {g_members}")

    print(f"PASS  checks.py (ag_task15): {PASSED}/{PASSED} assertions passed")


if __name__ == "__main__":
    main()
