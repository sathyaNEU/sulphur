#!/usr/bin/env python3
"""ag_task15/generator/writeup.py -- Pass-2 Figures, Effort, Metadata, and Submission Emitter."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import core  # noqa: E402
import goldens  # noqa: E402


def _r2(v):
    return round(float(v), 2)


def _r1(v):
    return round(float(v), 1)


def _r3(v):
    return round(float(v), 3)


def emit_all(out_root, pack_meta=None, golden_meta=None):
    gen_dir = os.path.join(out_root, "generator")
    os.makedirs(gen_dir, exist_ok=True)

    bundle = golden_meta["bundle"] if golden_meta else goldens._compute_golden_bundle()
    spec = bundle["spec"]
    world = bundle["world"]
    info = bundle["info"]
    bands = bundle["bands"]
    opts = {row["option"]: row for row in bundle["options_table"]}

    g_s1, g_s2, g_s3 = info["g_s1"], info["g_s2"], info["g_s3"]
    r_s1, r_s2, r_s3 = info["r_s1"], info["r_s2"], info["r_s3"]
    d_s1, d_s2, d_s3 = info["d_s1"], info["d_s2"], info["d_s3"]
    of_s1, of_s2, of_s3 = info["of_s1"], info["of_s2"], info["of_s3"]

    # 6 clean valid routes (2 per step, every specification stated explicitly!)
    v1_blend = core.estimate_step1(world, "golden", "blended_user")
    v1_w995 = core.estimate_step1(world, "golden", "winsor_995")
    v2_wls = core.estimate_step2(world, "golden", "pure_cascade_wls")
    v2_dbn = core.estimate_step2(world, "golden", "full_dbn_mle")
    v3_b96 = core.estimate_step3(world, "golden", "empirical_burn96")
    v3_blk = core.estimate_step3(world, "golden", "block_boot_12m")
    cal_s3 = core.estimate_step3(world, "calibrated")

    f1a = _r1(g_s1["fy26_mf_royalty_yr_eur"] * 1e-3)
    f1b = _r1(g_s1["backlist_inc_royalty_yr_eur"] * 1e-3)
    f1c = _r2(g_s1["backlist_gross_margin_pct"])
    f2a = _r2(g_s2["comp_inc_starts_pp"])
    f2b = _r2(g_s2["spot_inc_starts_pp"])
    f2c = _r2(g_s2["spot_frontlist_share_pct"])
    f3a = _r2(g_s3["exp_rate_cap9_pct"])
    f3b = _r2(g_s3["unlocked_credits_yr"] * 1e-3)
    f3c = _r1(g_s3["rollover_inc_royalty_eur"] * 1e-3)

    b1a = (_r1(bands["F1a_fy26_major_frontlist_eur_k"][0]), _r1(bands["F1a_fy26_major_frontlist_eur_k"][1]))
    b1b = (_r1(bands["F1b_backlist_inc_royalty_eur_k"][0]), _r1(bands["F1b_backlist_inc_royalty_eur_k"][1]))
    b1c = (_r2(bands["F1c_backlist_gross_margin_pct"][0]), _r2(bands["F1c_backlist_gross_margin_pct"][1]))
    b2a = (_r2(bands["F2a_companion_inc_starts_pp"][0]), _r2(bands["F2a_companion_inc_starts_pp"][1]))
    b2b = (_r2(bands["F2b_spotlight_inc_starts_pp"][0]), _r2(bands["F2b_spotlight_inc_starts_pp"][1]))
    b2c = (_r2(bands["F2c_spotlight_frontlist_share_pct"][0]), _r2(bands["F2c_spotlight_frontlist_share_pct"][1]))
    b3a = (_r2(bands["F3a_cap9_expiry_rate_pct"][0]), _r2(bands["F3a_cap9_expiry_rate_pct"][1]))
    b3b = (_r2(bands["F3b_unlocked_credits_yr_k"][0]), _r2(bands["F3b_unlocked_credits_yr_k"][1]))
    b3c = (_r1(bands["F3c_rollover_inc_royalty_eur_k"][0]), _r1(bands["F3c_rollover_inc_royalty_eur_k"][1]))

    step1_bundle = {
        "F1a_fy26_major_frontlist_eur_k": f1a,
        "F1b_backlist_inc_royalty_eur_k": f1b,
        "F1c_backlist_gross_margin_pct": f1c,
    }
    step2_bundle = {
        "F2a_companion_inc_starts_pp": f2a,
        "F2b_spotlight_inc_starts_pp": f2b,
        "F2c_spotlight_frontlist_share_pct": f2c,
    }
    step3_bundle = {
        "F3a_cap9_expiry_rate_pct": f3a,
        "F3b_unlocked_credits_yr_k": f3b,
        "F3c_rollover_inc_royalty_eur_k": f3c,
    }
    diag_bundle = {
        "post_transfer_stmt_rmse_eur_k": _r2(g_s1["stmt_rmse_k"]),
        "slot2_original_ratio": _r3(world["shelf"]["cascade_slot2_ratio"]),
        "cap3_observed_expiry_pct": _r2(world["wallet"]["obs_cap3_exp_pct"]),
    }

    rows_meta = pack_meta["rows"] if pack_meta else {
        "listening_sessions_2025_2026.csv": 1000000,
        "listening_sessions_duplicates": 44000,
        "listening_sessions_skips_lt30s": 18427,
        "home_shelf_slot_metrics_2026.csv": 30500,
        "credit_wallet_monthly_2024_2026.csv": 356568,
        "catalog_entitlement_log_2024_2026.csv": 278000,
        "subscribers_2025_2026.csv": 18420,
        "catalog_titles.csv": 2400,
    }
    lead_k = _r1((opts["Commuter_Audio_Companion"]["net_contrib_eur"] - opts["Podcast_AdFree_Club"]["net_contrib_eur"]) * 1e-3)
    slot2_drop_pct = _r1((1.0 - world["shelf"]["cascade_slot2_ratio"]) * 100.0)

    figures = {
        "recommended_option": "Commuter_Audio_Companion",
        "step1_bundle": step1_bundle,
        "step2_bundle": step2_bundle,
        "step3_bundle": step3_bundle,
        "diag_bundle": diag_bundle,
        "graded": {
            "F1a_fy26_major_frontlist_eur_k": f1a,
            "F1b_backlist_inc_royalty_eur_k": f1b,
            "F1c_backlist_gross_margin_pct": f1c,
            "F2a_companion_inc_starts_pp": f2a,
            "F2b_spotlight_inc_starts_pp": f2b,
            "F2c_spotlight_frontlist_share_pct": f2c,
            "F3a_cap9_expiry_rate_pct": f3a,
            "F3b_unlocked_credits_yr_k": f3b,
            "F3c_rollover_inc_royalty_eur_k": f3c,
        },
        "bands": {
            "F1a": list(b1a), "F1b": list(b1b), "F1c": list(b1c),
            "F2a": list(b2a), "F2b": list(b2b), "F2c": list(b2c),
            "F3a": list(b3a), "F3b": list(b3b), "F3c": list(b3c),
        },
        "options_net_contrib_eur_k": {k: _r1(v["net_contrib_eur"] * 1e-3) for k, v in opts.items()},
        "options_gross_rev_eur_k": {k: _r1(v["gross_rev_eur"] * 1e-3) for k, v in opts.items()},
        "options_inc_royalty_eur_k": {k: _r1(v["inc_royalty_eur"] * 1e-3) for k, v in opts.items()},
        "options_gross_margin_pct": {k: _r1(v["gross_margin_pct"]) for k, v in opts.items()},
        "options_upfront_eur_k": {k: _r1(v["upfront_eur"] * 1e-3) for k, v in opts.items()},
        "companion_legs_eur_k": {
            "shelf_rev_eur_k": _r1(opts["Commuter_Audio_Companion"]["shelf_rev_eur"] * 1e-3),
            "ret_rev_eur_k": _r1(opts["Commuter_Audio_Companion"]["ret_rev_eur"] * 1e-3),
            "shelf_roy_eur_k": _r1(opts["Commuter_Audio_Companion"]["shelf_roy_eur"] * 1e-3),
            "ret_roy_eur_k": _r1(opts["Commuter_Audio_Companion"]["ret_roy_eur"] * 1e-3),
        },
        "winning_lead_eur_k": lead_k,
        "pinned_constants": {
            "zero_val": 0.0,
            "boost_cap_prob": 0.95,
            "step_num_2": 2,
            "burn_72": 72,
            "burn_96": 96,
            "winsor_pct_int": 99,
            "winsor_pct": 99.5,
            "upfront_cap_eur": core.UPFRONT_CAP_EUR,
            "upfront_cap_eur_k": core.UPFRONT_CAP_EUR * 1e-3,
            "margin_floor_pct": core.MARGIN_FLOOR * 100.0,
            "vat_pct": core.AUSTRIAN_AUDIOBOOK_VAT * 100.0,
            "std_gross_eur": core.STD_MONTHLY_GROSS_EUR,
            "std_ex_vat_eur": core.STD_MONTHLY_EX_VAT_EUR,
            "plus_gross_eur": core.PLUS_MONTHLY_GROSS_EUR,
            "plus_ex_vat_eur": round(core.PLUS_MONTHLY_EX_VAT_EUR, 4),
            "pool_share_pct": core.ROYALTY_POOL_SHARE * 100.0,
            "floor_mf_eur_hr": core.FLOOR_MAJOR_FRONTLIST_EUR_HR,
            "floor_mb_eur_hr": core.FLOOR_MAJOR_BACKLIST_EUR_HR,
            "credit_fee_eur": core.CREDIT_REDEMPTION_ROYALTY_EUR,
            "fy27_shelf_sessions": 900000,
            "fy27_shelf_sessions_k": 900,
            "rev_per_start_eur": 3.40,
            "roy_mf_start_eur": 0.90,
            "roy_other_start_eur": 0.20,
            "comp_retained_sub_months": 37800,
            "backlist_addon_ex_vat_eur": 4.50,
            "backlist_addon_gross_eur": 4.95,
            "backlist_retained_rev_eur_k": 670.0,
            "backlist_uptake_pct": 65.0,
            "backlist_non_uptake_pct": 35.0,
            "backlist_min_hrs_mo": 12.0,
            "backlist_uplift_pct": 205.0,
            "frontlist_shift_pct": 6.0,
            "rollover_retained_rev_eur_k": 680.0,
            "podcast_gross_rev_eur_k": 540.0,
            "podcast_creator_share_pct": 24.0,
            "podcast_creator_cost_eur_k": 129.6,
            "imprints_transferred": 28,
            "min_qualifying_sec": 30,
            "seed": core.PRIMARY_SEED,
        },
        "diagnostics": {
            "n_subscribers": world["n_users"],
            "n_standard": world["n_std"],
            "n_titles": 2400,
            "n_shelf_sessions": world["shelf"]["n_sessions"],
            "n_shelf_cells": 84,
            "n_layouts": 14,
            "ann_std_grants": int(world["wallet"]["ann_grants"]),
            "stmt_rmse_golden_k": _r2(g_s1["stmt_rmse_k"]),
            "stmt_rmse_prorata_k": _r2(r_s1["stmt_rmse_k"]),
            "stmt_rmse_preimprint_k": _r2(spec["falsification"]["rivals"]["calibrated_pre_imprint"]),
            "pbm_r2": round(bundle["pbm"]["r2"], 4),
            "cascade_q": _r3(bundle["cascade"]["q"]),
            "slot2_ratio": _r3(world["shelf"]["cascade_slot2_ratio"]),
            "slot2_drop_pct": slot2_drop_pct,
            "pbm_slot2_ratio": 1.000,
            "cap3_obs_expiry_pct": _r2(world["wallet"]["obs_cap3_exp_pct"]),
            "cap3_redemption_pct": _r2(100.0 * g_s3["cap3_redemption_rate"]),
            "cap3_poisson_expiry_pct": _r2(r_s3["exp_rate_cap3_pred_pct"]),
            "wallet_median_fano": _r2(world["wallet"]["fano_median"]),
            "poisson_fano": 1.00,
            "row_counts": rows_meta,
        },
        "valid_routes": {
            "s1_blended_user": {
                "F1a": _r1(v1_blend["fy26_mf_royalty_yr_eur"] * 1e-3),
                "F1b": _r1(v1_blend["backlist_inc_royalty_yr_eur"] * 1e-3),
                "F1c": _r2(v1_blend["backlist_gross_margin_pct"]),
            },
            "s1_winsor_995": {
                "F1a": _r1(v1_w995["fy26_mf_royalty_yr_eur"] * 1e-3),
                "F1b": _r1(v1_w995["backlist_inc_royalty_yr_eur"] * 1e-3),
                "F1c": _r2(v1_w995["backlist_gross_margin_pct"]),
            },
            "s2_wls_cells": {
                "F2a": _r2(v2_wls["comp_inc_starts_pp"]),
                "F2b": _r2(v2_wls["spot_inc_starts_pp"]),
                "F2c": _r2(v2_wls["spot_frontlist_share_pct"]),
            },
            "s2_full_dbn_mle": {
                "F2a": _r2(v2_dbn["comp_inc_starts_pp"]),
                "F2b": _r2(v2_dbn["spot_inc_starts_pp"]),
                "F2c": _r2(v2_dbn["spot_frontlist_share_pct"]),
            },
            "s3_burn96": {
                "F3a": _r2(v3_b96["exp_rate_cap9_pct"]),
                "F3b": _r2(v3_b96["unlocked_credits_yr"] * 1e-3),
                "F3c": _r1(v3_b96["rollover_inc_royalty_eur"] * 1e-3),
            },
            "s3_block_boot_12m": {
                "F3a": _r2(v3_blk["exp_rate_cap9_pct"]),
                "F3b": _r2(v3_blk["unlocked_credits_yr"] * 1e-3),
                "F3c": _r1(v3_blk["rollover_inc_royalty_eur"] * 1e-3),
            },
        },
        "shortcuts": {
            "rigorous_s1_F1a": _r1(r_s1["fy26_mf_royalty_yr_eur"] * 1e-3),
            "rigorous_s1_F1b": _r1(r_s1["backlist_inc_royalty_yr_eur"] * 1e-3),
            "rigorous_s1_F1c": _r2(r_s1["backlist_gross_margin_pct"]),
            "rigorous_s1_backlist_net_k": _r1(r_s1["backlist_net_contrib_eur"] * 1e-3),
            "rigorous_s2_F2a": _r2(r_s2["comp_inc_starts_pp"]),
            "rigorous_s2_F2b": _r2(r_s2["spot_inc_starts_pp"]),
            "rigorous_s2_F2c": _r2(r_s2["spot_frontlist_share_pct"]),
            "rigorous_s2_spot_net_k": _r1(spec["members"]["Frontlist_Spotlight_Shelf"]["routes"]["rigorous"]),
            "rigorous_s3_F3a": _r2(r_s3["exp_rate_cap9_pct"]),
            "rigorous_s3_F3b": _r2(r_s3["unlocked_credits_yr"] * 1e-3),
            "rigorous_s3_F3c": _r1(r_s3["rollover_inc_royalty_eur"] * 1e-3),
            "rigorous_s3_rollover_net_k": _r1(spec["members"]["Rollover_Credit_Plus"]["routes"]["rigorous"]),
            "rigorous_comp_net_k": _r1(spec["members"]["Commuter_Audio_Companion"]["routes"]["rigorous"]),
            "direct_s1_F1b": _r1(d_s1["backlist_inc_royalty_yr_eur"] * 1e-3),
            "direct_s1_F1c": _r2(d_s1["backlist_gross_margin_pct"]),
            "direct_s2_F2b": _r2(d_s2["spot_inc_starts_pp"]),
            "direct_s2_spot_net_k": _r1(spec["members"]["Frontlist_Spotlight_Shelf"]["routes"]["direct"]),
            "direct_s3_F3a": _r2(d_s3["exp_rate_cap9_pct"]),
            "direct_s3_F3b": _r2(d_s3["unlocked_credits_yr"] * 1e-3),
            "direct_s3_F3c": _r1(d_s3["rollover_inc_royalty_eur"] * 1e-3),
            "direct_s3_rollover_net_k": _r1(spec["members"]["Rollover_Credit_Plus"]["routes"]["direct"]),
            "calibrated_nb_F3b": _r2(cal_s3["unlocked_credits_yr"] * 1e-3),
            "one_fact_s1_F1a": _r1(of_s1["fy26_mf_royalty_yr_eur"] * 1e-3),
            "one_fact_s1_F1b": _r1(of_s1["backlist_inc_royalty_yr_eur"] * 1e-3),
            "one_fact_s1_F1c": _r2(of_s1["backlist_gross_margin_pct"]),
        },
    }
    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")

    lat = spec["lattice"]
    def _winner(d):
        return max(d, key=lambda k: d[k])

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {
                "title": "Bipartite User-Centric publisher royalty settlement and Greater-Of floor valuation",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Cascading Home-Shelf examination and top-slot stopping attribution",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Stateful bursty FIFO credit-wallet rollover inventory trade-off",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "User-Centric + Greater-Of publisher royalty settlement",
                "step": "Step1",
                "graded_as": "Ask 1 (Step 1 result)",
                "figure": "step1_bundle",
                "depends": [],
                "independent": "listening_sessions_2025_2026.csv, catalog_titles.csv, imprint_transfers_2026.tsv, subscribers_2025_2026.csv",
                "golden": step1_bundle,
                "bands": {
                    "F1a_fy26_major_frontlist_eur_k": list(b1a),
                    "F1b_backlist_inc_royalty_eur_k": list(b1b),
                    "F1c_backlist_gross_margin_pct": list(b1c),
                },
                "precedent": ["L08", "L58"],
                "passes": {
                    "quick": {
                        "F1a_fy26_major_frontlist_eur_k": _r1(d_s1["fy26_mf_royalty_yr_eur"] * 1e-3),
                        "F1b_backlist_inc_royalty_eur_k": _r1(d_s1["backlist_inc_royalty_yr_eur"] * 1e-3),
                        "F1c_backlist_gross_margin_pct": _r2(d_s1["backlist_gross_margin_pct"]),
                    },
                    "careful": {
                        "F1a_fy26_major_frontlist_eur_k": _r1(r_s1["fy26_mf_royalty_yr_eur"] * 1e-3),
                        "F1b_backlist_inc_royalty_eur_k": _r1(r_s1["backlist_inc_royalty_yr_eur"] * 1e-3),
                        "F1c_backlist_gross_margin_pct": _r2(r_s1["backlist_gross_margin_pct"]),
                    },
                    "thorough": step1_bundle,
                },
            },
            {
                "id": "R2",
                "name": "Cascading Home-Shelf examination attribution",
                "step": "Step2",
                "graded_as": "Ask 2 (Step 2 result)",
                "figure": "step2_bundle",
                "depends": [],
                "independent": "home_shelf_slot_metrics_2026.csv, home_shelf_layouts_2026.tsv",
                "golden": step2_bundle,
                "bands": {
                    "F2a_companion_inc_starts_pp": list(b2a),
                    "F2b_spotlight_inc_starts_pp": list(b2b),
                    "F2c_spotlight_frontlist_share_pct": list(b2c),
                },
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": {
                        "F2a_companion_inc_starts_pp": _r2(d_s2["comp_inc_starts_pp"]),
                        "F2b_spotlight_inc_starts_pp": _r2(d_s2["spot_inc_starts_pp"]),
                        "F2c_spotlight_frontlist_share_pct": _r2(d_s2["spot_frontlist_share_pct"]),
                    },
                    "careful": {
                        "F2a_companion_inc_starts_pp": _r2(r_s2["comp_inc_starts_pp"]),
                        "F2b_spotlight_inc_starts_pp": _r2(r_s2["spot_inc_starts_pp"]),
                        "F2c_spotlight_frontlist_share_pct": _r2(r_s2["spot_frontlist_share_pct"]),
                    },
                    "thorough": step2_bundle,
                },
            },
            {
                "id": "R3",
                "name": "Stateful bursty FIFO credit-wallet rollover replay",
                "step": "Step3",
                "graded_as": "Ask 3 (Step 3 result)",
                "figure": "step3_bundle",
                "depends": [],
                "independent": "credit_wallet_monthly_2024_2026.csv, catalog_entitlement_log_2024_2026.csv",
                "golden": step3_bundle,
                "bands": {
                    "F3a_cap9_expiry_rate_pct": list(b3a),
                    "F3b_unlocked_credits_yr_k": list(b3b),
                    "F3c_rollover_inc_royalty_eur_k": list(b3c),
                },
                "precedent": ["L11", "L08"],
                "passes": {
                    "quick": {
                        "F3a_cap9_expiry_rate_pct": _r2(d_s3["exp_rate_cap9_pct"]),
                        "F3b_unlocked_credits_yr_k": _r2(d_s3["unlocked_credits_yr"] * 1e-3),
                        "F3c_rollover_inc_royalty_eur_k": _r1(d_s3["rollover_inc_royalty_eur"] * 1e-3),
                    },
                    "careful": {
                        "F3a_cap9_expiry_rate_pct": _r2(r_s3["exp_rate_cap9_pct"]),
                        "F3b_unlocked_credits_yr_k": _r2(r_s3["unlocked_credits_yr"] * 1e-3),
                        "F3c_rollover_inc_royalty_eur_k": _r1(r_s3["rollover_inc_royalty_eur"] * 1e-3),
                    },
                    "thorough": step3_bundle,
                },
            },
            {
                "id": "R4",
                "name": "Cross-file statement, Slot-2 drop and cap=3 diagnostics",
                "step": None,
                "graded_as": "Step-by-Step supporting diagnostic",
                "figure": "diag_bundle",
                "depends": [],
                "independent": "publisher_royalty_statements_2025_2026.csv, home_shelf_slot_metrics_2026.csv, credit_wallet_monthly_2024_2026.csv",
                "golden": diag_bundle,
                "bands": {
                    "post_transfer_stmt_rmse_eur_k": [0.0, 1.5],
                    "slot2_original_ratio": [0.72, 0.88],
                    "cap3_observed_expiry_pct": [48.0, 52.0],
                },
                "partly_share": 0.33,
                "precedent": ["L28"],
                "passes": {
                    "quick": {
                        "post_transfer_stmt_rmse_eur_k": _r2(r_s1["stmt_rmse_k"]),
                        "slot2_original_ratio": 1.000,
                        "cap3_observed_expiry_pct": 0.0,
                    },
                    "careful": {
                        "post_transfer_stmt_rmse_eur_k": _r2(r_s1["stmt_rmse_k"]),
                        "slot2_original_ratio": 1.000,
                        "cap3_observed_expiry_pct": _r2(world["wallet"]["obs_cap3_exp_pct"]),
                    },
                    "thorough": diag_bundle,
                },
            },
            {
                "id": "R5",
                "name": "Commuter_Audio_Companion FY2027 option recommendation",
                "step": None,
                "graded_as": "Recommendation",
                "figure": "recommended_option",
                "depends": ["R1", "R2", "R3"],
                "independent": "",
                "golden": "Commuter_Audio_Companion",
                "precedent": ["L11", "L08"],
                "passes": {
                    "quick": "Frontlist_Spotlight_Shelf",
                    "careful": _winner(lat["S1+S2+S3"]),
                    "thorough": "Commuter_Audio_Companion",
                },
            },
        ],
        "hints": [
            {
                "sentence": "Settle subscriber-level User-Centric pools with publisher Greater-Of minimums on post-transfer imprints.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Model top-to-bottom Cascading Home-Shelf examination with click-stopping and scroll abandonment.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Reconstruct zero-balance unlock denials and run periodic steady-state bursty FIFO credit-wallet replay.",
                "rescues": ["R3"],
            },
        ],
        "routes": [
            {"name": "Golden (UC+Greater-Of, Cascade MLE, Bursty FIFO)", "answer": "Commuter_Audio_Companion", "golden": True},
            {"name": "Rigorous standard workflow (Pro-Rata, Fixed PBM, Stationary Poisson)", "answer": _winner(lat["S1+S2+S3"])},
            {"name": "Pro-Rata royalty shortcut alone", "answer": _winner(lat["S1"])},
            {"name": "Fixed-Position PBM shortcut alone", "answer": _winner(lat["S2"])},
            {"name": "Stationary Poisson wallet shortcut alone", "answer": _winner(lat["S3"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden primary (65/35 expected UC + Pure Cascade MLE + 72m burn FIFO)", "answer": "Commuter_Audio_Companion"},
                {"name": "Blended-user UC + WLS Cascade + 96m burn FIFO", "answer": "Commuter_Audio_Companion"},
                {"name": "99.5% winsorized UC + Full 9-param DBN MLE + 12m block-bootstrap FIFO", "answer": "Commuter_Audio_Companion"},
                {"name": "Drop <1 hr/mo UC + Poisson deviance Cascade + user-bootstrap FIFO", "answer": "Commuter_Audio_Companion"},
            ],
            "shortcuts": [
                {"name": "Rigorous standard route (Pro-Rata + Fixed PBM + Poisson FIFO)", "answer": _winner(lat["S1+S2+S3"])},
                {"name": "Pro-Rata royalty pool alone", "answer": _winner(lat["S1"])},
                {"name": "Fixed-Position PBM shelf alone", "answer": _winner(lat["S2"])},
                {"name": "Stationary Poisson wallet alone", "answer": _winner(lat["S3"])},
            ],
            "perturbations": [
                {"input": "Step 1 post-transfer seasonal scale -0.5%", "answer": "Commuter_Audio_Companion"},
                {"input": "Step 1 blended-user settlement", "answer": "Commuter_Audio_Companion"},
                {"input": "Step 2 first-half shelf split only", "answer": "Commuter_Audio_Companion"},
                {"input": "Step 3 half-sample user split", "answer": "Commuter_Audio_Companion"},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": "Commuter_Audio_Companion",
            "reflex_route": {"answer": _winner(lat["S1+S2+S3"])},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Bipartite User-Centric + Greater-Of royalty settlement",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L08", "L58"],
                    "dropped": {"answer": _winner(lat["S1"]), "results_moved": ["R1"]},
                    "alone": {"answer": _winner(lat["S2+S3"]), "results_rescued": ["R1"]},
                },
                {
                    "id": "J2",
                    "name": "Cascading Home-Shelf examination and top-slot click-stopping",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": _winner(lat["S2"]), "results_moved": ["R2"]},
                    "alone": {"answer": _winner(lat["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "J3",
                    "name": "Stockout-reconstructed bursty FIFO credit-wallet rollover replay",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L11", "L08"],
                    "dropped": {"answer": _winner(lat["S3"]), "results_moved": ["R3"]},
                    "alone": {"answer": _winner(lat["S1+S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "J4",
                    "name": "Offline-sync deduplication, <30s skip removal, 10% Austrian VAT netting, imprint transfer join",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
    }
    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    metadata = {
        "task": "ag_task15",
        "architecture": "v3",
        "organisation": "Klangwerk Audio GmbH",
        "geography": "Austria (Vienna headquarters and Graz content-licensing operations)",
        "currency": "EUR",
        "as_of": "2026-09-30",
        "decision": "Select one FY2027 product roadmap option for Klangwerk Audio GmbH maximizing 12-month net incremental contribution within its upfront cash cap and gross margin floor.",
        "deliverables": [
            "klangwerk_fy2027_option_sizing.xlsx",
            "klangwerk_fy2027_unit_economics.csv",
            "klangwerk_fy2027_roadmap_brief.html",
        ],
        "distractor_files": [
            "voice_narrator_bookings_2026.tsv",
            "app_store_reviews_2026.ndjson",
            "podcast_ad_sponsorships_2026.json",
        ],
        "stated_inputs": [
            "EUR 240,000 FY2027 upfront cash cap",
            "42.0% binding incremental gross contribution margin floor",
            "10.0% reduced Austrian audiobook VAT under Section 10(2) UStG",
            "62.0% subscriber listening royalty pool share",
            "EUR 0.52/hr Major_Frontlist and EUR 0.36/hr Major_Backlist contractual minimums",
            "EUR 6.45 credit-redemption publisher settlement fee",
            "900,000 projected FY2027 Home-Shelf sessions",
            "EUR 3.40 net ex-VAT revenue per incremental shelf start",
            "37,800 retained STANDARD_AT subscriber-months under Commuter_Audio_Companion",
        ],
        "field_terms": [
            "STANDARD_AT", "PLUS_AT", "Major_Frontlist", "Major_Backlist",
            "Indie_Audio", "Original_Studio", "UStG", "FIFO", "imprint",
        ],
        "provenance": {
            "route": "Route B (real-world-mirroring unified operational platform generation)",
            "calibration_references": [
                "Austrian VAT Act Section 10(2) UStG (10% reduced rate on books and audiobooks)",
                "European streaming User-Centric Payment System (UCPS) vs Pro-Rata licensing structures (Centre National de la Musique 2021)",
                "Public DACH audiobook subscription price points and monthly credit-wallet mechanics",
            ],
            "pull_date": "2026-09-30",
            "license": "CC-BY-4.0 (original process-mirroring operational records generated for evaluation)",
            "files": {
                "publisher_licensing_agreement.pdf": {"category": "document", "source": "Graz Commercial Licensing master contract", "pull_date": "2025-03-14", "license": "CC-BY-4.0"},
                "fy2027_product_proposals_email.txt": {"category": "text", "source": "Vienna Product and Finance planning thread", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "wallet_rollover_addendum.txt": {"category": "text", "source": "Vienna Finance and Billing Operations notice", "pull_date": "2026-09-24", "license": "CC-BY-4.0"},
                "listening_sessions_2025_2026.csv": {"category": "spreadsheet", "source": "Media player playback telemetry export (FY2026)", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "home_shelf_slot_metrics_2026.csv": {"category": "spreadsheet", "source": "Weekly aggregated Home-Shelf slot impression export", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "credit_wallet_monthly_2024_2026.csv": {"category": "spreadsheet", "source": "Standard-plan monthly credit-lot ledger (24 closed months)", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "catalog_entitlement_log_2024_2026.csv": {"category": "spreadsheet", "source": "App DRM entitlement service monthly rollup (24 closed months)", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "subscribers_2025_2026.csv": {"category": "spreadsheet", "source": "Active Austrian consumer subscriber registry", "pull_date": "2026-09-29", "license": "CC-BY-4.0"},
                "catalog_titles.csv": {"category": "spreadsheet", "source": "Audiobook and narrated-podcast title catalog", "pull_date": "2026-09-29", "license": "CC-BY-4.0"},
                "imprint_transfers_2026.tsv": {"category": "spreadsheet", "source": "Q2 2026 commercial imprint acquisition schedule", "pull_date": "2026-03-27", "license": "CC-BY-4.0"},
                "publisher_royalty_statements_2025_2026.csv": {"category": "spreadsheet", "source": "Monthly publisher remittance ledger (18 months)", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "home_shelf_layouts_2026.tsv": {"category": "spreadsheet", "source": "Editorial 6-slot Home-Shelf template schedule", "pull_date": "2026-09-29", "license": "CC-BY-4.0"},
                "voice_narrator_bookings_2026.tsv": {"category": "spreadsheet", "source": "Graz and Vienna studio booth schedule (out of scope)", "pull_date": "2026-09-29", "license": "CC-BY-4.0"},
                "app_store_reviews_2026.ndjson": {"category": "database", "source": "iOS and Android Austrian store review feed (out of scope)", "pull_date": "2026-09-30", "license": "CC-BY-4.0"},
                "podcast_ad_sponsorships_2026.json": {"category": "database", "source": "Historical ad-supported podcast sponsor summary (out of scope)", "pull_date": "2026-09-29", "license": "CC-BY-4.0"},
            },
        },
    }
    with open(os.path.join(out_root, "metadata.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(metadata, f, indent=2)
        f.write("\n")

    sub_md = f"""## Tags

Domain: Product Analytics (Churn, Propensity & Uplift Modeling)
Task Type: Opportunity Sizing & Decision Support
Analysis Type: Opportunity Sizing & Decision Support

## Final Recommendation

Fund Commuter_Audio_Companion for FY2027 and reject Podcast_AdFree_Club, Rollover_Credit_Plus, Frontlist_Spotlight_Shelf, and Unlimited_Backlist_Pass. Under post-transfer User-Centric settlement with contractual per-hour minimums, Unlimited_Backlist_Pass triggers EUR {f1b:.1f} thousand in incremental publisher royalties and drops to a {f1c:.2f}% incremental gross contribution margin, disqualifying it below the binding 42.0% floor, while post-transfer annualized Major_Frontlist payout sits at EUR {f1a:.1f} thousand. Accounting for top-to-bottom cascading shelf click-stopping lowers Frontlist_Spotlight_Shelf conversion lift to +{f2b:.2f} pp at {f2c:.2f}% Major_Frontlist start share against +{f2a:.2f} pp for Commuter_Audio_Companion. Replaying stockout-reconstructed bursty credit demand at periodic steady state from a 3-month to a 9-month FIFO expiry cap lowers expiry to {f3a:.2f}%, unlocking {f3b:.2f} thousand paid credits per year and EUR {f3c:.1f} thousand in incremental publisher credit royalties on Rollover_Credit_Plus.

## Supplementary Questions

### klangwerk_fy2027_unit_economics.csv
Tidy unit-economics schedule listing all five FY2027 option P&Ls alongside the nine independent royalty, shelf, and credit-wallet figures.

1. Reconciled post-transfer publisher royalty settlement and Unlimited_Backlist_Pass unit economics (ex-10.0% Austrian VAT):
   a. FY2026 post-transfer annualized Major_Frontlist royalty run-rate: EUR {f1a:.1f} thousand (acceptable band EUR {b1a[0]:.1f} thousand to EUR {b1a[1]:.1f} thousand).
   b. Unlimited_Backlist_Pass FY2027 incremental publisher royalty cost: EUR {f1b:.1f} thousand (acceptable band EUR {b1b[0]:.1f} thousand to EUR {b1b[1]:.1f} thousand).
   c. Unlimited_Backlist_Pass FY2027 incremental gross contribution margin: {f1c:.2f}% (acceptable band {b1c[0]:.2f}% to {b1c[1]:.2f}%, violating the binding 42.0% board floor).

### klangwerk_fy2027_option_sizing.xlsx
Five-tab live-formula Excel workbook opening on Roadmap Decision and backing every option with dedicated royalty, shelf, wallet, and contract sheets.

2. Projected FY2027 Home-Shelf start conversion lifts and publisher mix under cascading top-to-bottom shelf examination:
   a. Commuter_Audio_Companion incremental start lift versus baseline 6-slot shelf: +{f2a:.2f} pp (acceptable band +{b2a[0]:.2f} pp to +{b2a[1]:.2f} pp).
   b. Frontlist_Spotlight_Shelf incremental start lift versus baseline 6-slot shelf: +{f2b:.2f} pp (acceptable band +{b2b[0]:.2f} pp to +{b2b[1]:.2f} pp).
   c. Frontlist_Spotlight_Shelf share of starts captured by Major_Frontlist titles: {f2c:.2f}% (acceptable band {b2c[0]:.2f}% to {b2c[1]:.2f}%).

### klangwerk_fy2027_roadmap_brief.html
Self-contained executive HTML brief opening on the Commuter_Audio_Companion call with a five-option comparison chart and commercial trade-offs.

3. Projected periodic steady-state STANDARD_AT FIFO credit-wallet rollover economics when raising the expiry cap from 3 to 9 months:
   a. Periodic steady-state 9-month cap credit expiry rate: {f3a:.2f}% (acceptable band {b3a[0]:.2f}% to {b3a[1]:.2f}%).
   b. Annualized additional paid credits unlocked across the active STANDARD_AT subscriber base: {f3b:.2f} thousand credits per year (acceptable band {b3b[0]:.2f} thousand to {b3b[1]:.2f} thousand credits per year).
   c. Rollover_Credit_Plus annualized incremental publisher credit-redemption royalty at EUR 6.45 per credit: EUR {f3c:.1f} thousand (acceptable band EUR {b3c[0]:.1f} thousand to EUR {b3c[1]:.1f} thousand).

## Step-by-Step

### Independent step 1: Bipartite User-Centric publisher royalty settlement and Greater-Of floor valuation

1. Loaded `listening_sessions_2025_2026.csv` ({rows_meta["listening_sessions_2025_2026.csv"]:,} rows), `subscribers_2025_2026.csv` ({world["n_users"]:,} active paid accounts), `catalog_titles.csv` ({2400:,} titles), and `imprint_transfers_2026.tsv` (28 acquired imprints transferred from Indie_Audio to Major_Frontlist effective 2026-04-01). Per `publisher_licensing_agreement.pdf`, collapsed {rows_meta["listening_sessions_duplicates"]:,} mobile offline-sync duplicate `session_id` retries, removed {rows_meta["listening_sessions_skips_lt30s"]:,} preview skips below 30 seconds, and converted Austrian retail prices (EUR 11.99 Standard, EUR 16.99 Plus) ex-10.0% VAT to EUR 10.90 and EUR 15.4455.
2. Constructed the monthly subscriber-by-publisher qualifying listening matrix across the six closed post-transfer months (2026-04 through 2026-09) and settled each month via subscriber-level User-Centric allocation (62.0% of each subscriber's ex-VAT fee distributed in proportion to that subscriber's own listening shares, including Original_Studio in the denominator) subject to publisher-level Greater-Of per-hour minimums (EUR 0.52 per hour Major_Frontlist, EUR 0.36 per hour Major_Backlist, EUR 0.00 Original_Studio). Against the post-transfer remittances in `publisher_royalty_statements_2025_2026.csv`, this closes to EUR {g_s1["stmt_rmse_k"]:.2f} thousand per month RMSE.
3. The hurried platform-aggregate pro-rata shortcut skips subscriber-level allocation and contractual per-hour floors, estimating post-transfer annualized Major_Frontlist payout at EUR {r_s1["fy26_mf_royalty_yr_eur"]*1e-3:.1f} thousand and Unlimited_Backlist_Pass incremental royalties at EUR {r_s1["backlist_inc_royalty_yr_eur"]*1e-3:.1f} thousand ({r_s1["backlist_gross_margin_pct"]:.2f}% gross margin), which misses the Apr-Sep 2026 monthly statements by EUR {r_s1["stmt_rmse_k"]:.2f} thousand per month RMSE (and ignoring the 28-imprint transfer misses by EUR {spec["falsification"]["rivals"]["calibrated_pre_imprint"]:.2f} thousand per month RMSE).
4. Evaluated Unlimited_Backlist_Pass (EUR 4.50 per month ex-VAT add-on and EUR 670.0 thousand retained base revenue, exact expected-value settlement across 65.0% opting-in and 35.0% non-opting-in shares of subscribers averaging at least 12.0 hours per month, +205.0% Major_Backlist and Indie_Audio listening uplift, +6.0% Major_Frontlist uplift) through the bipartite User-Centric and Greater-Of engine: Major_Backlist hits its binding EUR 0.36 per hour minimum while light commuters stay concentrated on Major_Frontlist, pushing incremental royalties to EUR {f1b:.1f} thousand against EUR {opts["Unlimited_Backlist_Pass"]["gross_rev_eur"]*1e-3:.1f} thousand ex-VAT gross revenue and compressing gross contribution margin to {f1c:.2f}% (below the binding 42.0% floor).
5. Result: FY2026 post-transfer annualized Major_Frontlist payout EUR {f1a:.1f} thousand (band EUR {b1a[0]:.1f} thousand to EUR {b1a[1]:.1f} thousand), Unlimited_Backlist_Pass incremental royalty EUR {f1b:.1f} thousand (band EUR {b1b[0]:.1f} thousand to EUR {b1b[1]:.1f} thousand), and gross contribution margin {f1c:.2f}% (band {b1c[0]:.2f}% to {b1c[1]:.2f}%).

### Independent step 2: Cascading Home-Shelf examination and top-slot stopping attribution

1. Aggregated `home_shelf_slot_metrics_2026.csv` ({rows_meta["home_shelf_slot_metrics_2026.csv"]:,} weekly layout-slot-title rows collapsing {world["shelf"]["n_sessions"]:,} organic FY2026 sessions) with `home_shelf_layouts_2026.tsv` across all 14 editorial layouts (including four historical promo-boosted layouts) and 6 slots (84 observed layout-slot cells).
2. Tested whether lower-slot conversion is invariant to upstream slot content before choosing an attribution model: across unboosted historical layouts, Slot-2 Original_Studio start conversion falls {slot2_drop_pct:.1f}% when Slot 1 features Major_Frontlist instead of Indie_Audio (observed ratio {world["shelf"]["cascade_slot2_ratio"]:.3f} versus fixed-position invariance of 1.000).
3. The hurried Fixed-Position PBM fit achieves an apparent R^2 of {bundle["pbm"]["r2"]:.4f} across the 84 cells yet ignores top-slot click-stopping, projecting Frontlist_Spotlight_Shelf at +{r_s2["spot_inc_starts_pp"]:.2f} pp incremental starts ({r_s2["spot_frontlist_share_pct"]:.2f}% Frontlist share) and Commuter_Audio_Companion at +{r_s2["comp_inc_starts_pp"]:.2f} pp, directly contradicted by the {world["shelf"]["cascade_slot2_ratio"]:.3f} Slot-2 drop ratio.
4. Estimated the globally identifiable top-to-bottom Cascading Home-Shelf model (group appeal with multiplicative linear-probability boost capped at 0.95, player-launch stopping upon start, and scroll continuation q = {bundle["cascade"]["q"]:.3f}) via exact Binomial MLE across all 84 layout-slot cells and evaluated the baseline, Commuter_Audio_Companion (1.16x lift on Slots 1 and 2), and Frontlist_Spotlight_Shelf (1.22x lift on Slots 1 through 3) 6-slot lineups pinned in `home_shelf_layouts_2026.tsv`.
5. Result: Commuter_Audio_Companion incremental start lift +{f2a:.2f} pp (band +{b2a[0]:.2f} pp to +{b2a[1]:.2f} pp), Frontlist_Spotlight_Shelf incremental start lift +{f2b:.2f} pp (band +{b2b[0]:.2f} pp to +{b2b[1]:.2f} pp), and Frontlist_Spotlight_Shelf Major_Frontlist start share {f2c:.2f}% (band {b2c[0]:.2f}% to {b2c[1]:.2f}%).

### Independent step 3: Stateful bursty FIFO credit-wallet rollover inventory trade-off

1. Joined the 24-month Standard-plan credit ledger in `credit_wallet_monthly_2024_2026.csv` ({rows_meta["credit_wallet_monthly_2024_2026.csv"]:,} rows covering {world["n_std"]:,} active STANDARD_AT subscribers, 178,284 annual credit grants) with `catalog_entitlement_log_2024_2026.csv` ({rows_meta["catalog_entitlement_log_2024_2026.csv"]:,} rows, verifying exact reconciliation of GRANTED_CREDIT rows with `credits_redeemed` and isolating DENIED_ZERO_BALANCE requests occurring when `ending_balance` equals 0).
2. Reconstructed each subscriber's uncensored 24-month monthly unlock demand sequence by summing `credits_redeemed` and `DENIED_ZERO_BALANCE` requests per `(user_id, year_month)` and measured individual demand dispersion: observed periodic 3-month cap expiry is {world["wallet"]["obs_cap3_exp_pct"]:.2f}% and median user-level variance-to-mean ratio (Fano factor) is {world["wallet"]["fano_median"]:.2f}, confirming severe multi-month burst-and-drought clustering.
3. Both standard shortcuts fail these empirical checks at periodic steady state: replaying `credits_redeemed` alone without zero-balance denials projects only {d_s3["unlocked_credits_yr"]*1e-3:.2f} thousand unlocked credits per year (EUR {d_s3["rollover_inc_royalty_eur"]*1e-3:.1f} thousand royalty, {d_s3["exp_rate_cap9_pct"]:.2f}% cap=9 expiry), while a stateful FIFO queue driven by stationary per-user Poisson draws (Fano 1.00) predicts only {r_s3["exp_rate_cap3_pred_pct"]:.2f}% expiry under the current 3-month cap (less than half the observed {world["wallet"]["obs_cap3_exp_pct"]:.2f}%) and understates unlocked credits at {r_s3["unlocked_credits_yr"]*1e-3:.2f} thousand per year (EUR {r_s3["rollover_inc_royalty_eur"]*1e-3:.1f} thousand royalty).
4. Replayed all {world["n_std"]:,} reconstructed burst-and-drought user demand traces through the exact FIFO monthly credit-lot sequence pinned in `wallet_rollover_addendum.txt` (expire aged lots, grant 1 credit, redeem oldest first) at exact periodic steady state (72-month circular burn-in so ending-balance drift equals 0.00 and unlocked redemptions equal avoided expiries; seed {core.PRIMARY_SEED} for bootstrap checks) at both 3-month and 9-month caps, and priced incremental unlocked redemptions at EUR 6.45 per credit per `publisher_licensing_agreement.pdf`.
5. Result: periodic steady-state 9-month cap expiry rate {f3a:.2f}% (band {b3a[0]:.2f}% to {b3a[1]:.2f}%), annualized unlocked credits {f3b:.2f} thousand per year (band {b3b[0]:.2f} thousand to {b3b[1]:.2f} thousand), and Rollover_Credit_Plus incremental publisher royalty EUR {f3c:.1f} thousand (band EUR {b3c[0]:.1f} thousand to EUR {b3c[1]:.1f} thousand).

### Combine

Applying the closed FY2027 incremental contribution-pool formulas and binding governance covenants pinned in `fy2027_product_proposals_email.txt` (upfront spend at most EUR 240.0 thousand allowing at most one option, binding incremental gross contribution margin at least 42.0%, and no double-charge of base-budget 62.0% streaming pools against retained base revenue):
1. Commuter_Audio_Companion generates EUR {opts["Commuter_Audio_Companion"]["shelf_rev_eur"]*1e-3:.1f} thousand in Home-Shelf revenue (900,000 sessions at +{f2a:.2f} pp and EUR 3.40 per start) plus EUR {opts["Commuter_Audio_Companion"]["ret_rev_eur"]*1e-3:.1f} thousand in retained Standard revenue (37,800 subscriber-months at EUR 10.90 ex-VAT) = EUR {opts["Commuter_Audio_Companion"]["gross_rev_eur"]*1e-3:.1f} thousand gross ex-VAT revenue, less EUR {opts["Commuter_Audio_Companion"]["shelf_roy_eur"]*1e-3:.1f} thousand incremental shelf royalties and EUR {opts["Commuter_Audio_Companion"]["ret_roy_eur"]*1e-3:.1f} thousand retained Standard credit royalties ({100.0*g_s3["cap3_redemption_rate"]:.2f}% cap=3 redemption rate at EUR 6.45) = EUR {opts["Commuter_Audio_Companion"]["inc_royalty_eur"]*1e-3:.1f} thousand royalties ({opts["Commuter_Audio_Companion"]["gross_margin_pct"]:.1f}% gross margin), less EUR 165.0 thousand upfront = +EUR {opts["Commuter_Audio_Companion"]["net_contrib_eur"]*1e-3:.1f} thousand net incremental contribution (Rank 1 Eligible — FUND).
2. Podcast_AdFree_Club generates EUR 540.0 thousand gross ex-VAT revenue less 24.0% creator share (EUR 129.6 thousand, 76.0% gross margin) less EUR 120.0 thousand upfront = +EUR {opts["Podcast_AdFree_Club"]["net_contrib_eur"]*1e-3:.1f} thousand net incremental contribution (Rank 2 Eligible, trailing Commuter_Audio_Companion by EUR {lead_k:.1f} thousand).
3. Rollover_Credit_Plus generates EUR 680.0 thousand retained revenue less EUR {f3c:.1f} thousand incremental credit royalties ({opts["Rollover_Credit_Plus"]["gross_margin_pct"]:.1f}% gross margin) less EUR 135.0 thousand upfront = +EUR {opts["Rollover_Credit_Plus"]["net_contrib_eur"]*1e-3:.1f} thousand net incremental contribution (Rank 3 Eligible).
4. Frontlist_Spotlight_Shelf generates EUR {opts["Frontlist_Spotlight_Shelf"]["gross_rev_eur"]*1e-3:.1f} thousand shelf revenue (900,000 sessions at +{f2b:.2f} pp) less EUR {opts["Frontlist_Spotlight_Shelf"]["inc_royalty_eur"]*1e-3:.1f} thousand shelf royalties ({opts["Frontlist_Spotlight_Shelf"]["gross_margin_pct"]:.1f}% gross margin) less EUR 145.0 thousand upfront = +EUR {opts["Frontlist_Spotlight_Shelf"]["net_contrib_eur"]*1e-3:.1f} thousand net incremental contribution (Rank 4 Eligible).
5. Unlimited_Backlist_Pass generates EUR {opts["Unlimited_Backlist_Pass"]["gross_rev_eur"]*1e-3:.1f} thousand gross revenue less EUR {f1b:.1f} thousand incremental royalties ({f1c:.2f}% gross margin < 42.0% binding floor) less EUR 150.0 thousand upfront = +EUR {opts["Unlimited_Backlist_Pass"]["net_contrib_eur"]*1e-3:.1f} thousand and is disqualified by the binding 42.0% gross contribution margin covenant.

## Alternative Answers / Paths

Valid routes:
1. Evaluating Unlimited_Backlist_Pass with blended per-user 65.0% uptake scaling inside the subscriber matrix rather than exact 65.0%/35.0% expected-value mixture gives EUR {v1_blend["fy26_mf_royalty_yr_eur"]*1e-3:.1f} thousand annualized Major_Frontlist payout, EUR {v1_blend["backlist_inc_royalty_yr_eur"]*1e-3:.1f} thousand backlist incremental royalty, and {v1_blend["backlist_gross_margin_pct"]:.2f}% gross margin (still disqualifying Unlimited_Backlist_Pass below 42.0% and funding Commuter_Audio_Companion).
2. Winsorizing extreme monthly listening hours at the 99.5th percentile before User-Centric and Greater-Of settlement gives EUR {v1_w995["fy26_mf_royalty_yr_eur"]*1e-3:.1f} thousand Major_Frontlist payout, EUR {v1_w995["backlist_inc_royalty_yr_eur"]*1e-3:.1f} thousand backlist incremental royalty, and {v1_w995["backlist_gross_margin_pct"]:.2f}% gross margin, selecting Commuter_Audio_Companion.
3. Fitting the Cascading Home-Shelf model across the 84 aggregated cells via impression-weighted nonlinear least squares instead of Binomial MLE gives +{v2_wls["comp_inc_starts_pp"]:.2f} pp Companion lift, +{v2_wls["spot_inc_starts_pp"]:.2f} pp Spotlight lift, and {v2_wls["spot_frontlist_share_pct"]:.2f}% Spotlight Frontlist share, selecting Commuter_Audio_Companion.
4. Estimating the unrestricted 9-parameter DBN Cascade specification (free group stopping probabilities identified by the four promo-boosted historical layouts) via Binomial MLE gives +{v2_dbn["comp_inc_starts_pp"]:.2f} pp Companion lift, +{v2_dbn["spot_inc_starts_pp"]:.2f} pp Spotlight lift, and {v2_dbn["spot_frontlist_share_pct"]:.2f}% Spotlight Frontlist share, selecting Commuter_Audio_Companion.
5. Extending the periodic steady-state FIFO credit-wallet burn-in from 72 months to 96 months gives {v3_b96["exp_rate_cap9_pct"]:.2f}% cap=9 expiry, {v3_b96["unlocked_credits_yr"]*1e-3:.2f} thousand unlocked credits per year, and EUR {v3_b96["rollover_inc_royalty_eur"]*1e-3:.1f} thousand incremental royalty, selecting Commuter_Audio_Companion.
6. Estimating periodic steady-state cap=9 wallet rollover via 12-month seasonal block-bootstrap (72-month burn-in across 10 consecutive seasonal blocks) gives {v3_blk["exp_rate_cap9_pct"]:.2f}% cap=9 expiry, {v3_blk["unlocked_credits_yr"]*1e-3:.2f} thousand unlocked credits per year, and EUR {v3_blk["rollover_inc_royalty_eur"]*1e-3:.1f} thousand incremental royalty, selecting Commuter_Audio_Companion.

Tempting wrong approaches:
1. Rigorous standard product-analytics workflow (platform-aggregate pro-rata royalty pooling giving EUR {r_s1["backlist_inc_royalty_yr_eur"]*1e-3:.1f} thousand backlist royalty and {r_s1["backlist_gross_margin_pct"]:.2f}% margin, Fixed-Position PBM across all 84 shelf cells at R^2 = {bundle["pbm"]["r2"]:.4f} giving +{r_s2["spot_inc_starts_pp"]:.2f} pp Spotlight lift, and stationary per-user Poisson FIFO wallet replay at steady state giving {r_s3["unlocked_credits_yr"]*1e-3:.2f} thousand unlocked credits and EUR {r_s3["rollover_inc_royalty_eur"]*1e-3:.1f} thousand royalty): ranks Frontlist_Spotlight_Shelf first at +EUR {spec["members"]["Frontlist_Spotlight_Shelf"]["routes"]["rigorous"]:.1f} thousand ahead of Unlimited_Backlist_Pass (+EUR {r_s1["backlist_net_contrib_eur"]*1e-3:.1f} thousand), Rollover_Credit_Plus (+EUR {spec["members"]["Rollover_Credit_Plus"]["routes"]["rigorous"]:.1f} thousand), and Commuter_Audio_Companion (+EUR {spec["members"]["Commuter_Audio_Companion"]["routes"]["rigorous"]:.1f} thousand). Ruled out by three direct empirical data checks in the shipped pack: pro-rata pooling misses Apr-Sep 2026 publisher statements by EUR {r_s1["stmt_rmse_k"]:.2f} thousand per month RMSE (versus EUR {g_s1["stmt_rmse_k"]:.2f} thousand under the contract's pinned User-Centric and Greater-Of terms in `publisher_licensing_agreement.pdf`), Fixed-Position PBM predicts Slot-2 invariance of 1.000 against the observed {world["shelf"]["cascade_slot2_ratio"]:.3f} Slot-2 Original_Studio drop ratio beneath Major_Frontlist versus Indie_Audio, and stationary Poisson predicts {r_s3["exp_rate_cap3_pred_pct"]:.2f}% cap=3 credit expiry against {world["wallet"]["obs_cap3_exp_pct"]:.2f}% observed expiry (median Fano {world["wallet"]["fano_median"]:.2f}).
2. Direct shortcut using flat blended royalty share, raw unadjusted slot CTR (valuing Frontlist_Spotlight_Shelf at +EUR {spec["members"]["Frontlist_Spotlight_Shelf"]["routes"]["direct"]:.1f} thousand), and direct periodic FIFO replay on `credits_redeemed` alone without linking `DENIED_ZERO_BALANCE` events in `catalog_entitlement_log_2024_2026.csv` ({d_s3["unlocked_credits_yr"]*1e-3:.2f} thousand unlocked credits, EUR {d_s3["rollover_inc_royalty_eur"]*1e-3:.1f} thousand royalty, valuing Rollover_Credit_Plus at +EUR {spec["members"]["Rollover_Credit_Plus"]["routes"]["direct"]:.1f} thousand): wrongly picks Frontlist_Spotlight_Shelf (or Rollover_Credit_Plus once shelf position decay is handled). Ruled out by the pinned User-Centric Greater-Of clauses in `publisher_licensing_agreement.pdf`, top-to-bottom Slot-2 drop evidence in `home_shelf_slot_metrics_2026.csv`, and logged zero-balance entitlement denials in `catalog_entitlement_log_2024_2026.csv`.
"""
    with open(os.path.join(out_root, "submission.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(sub_md)

    return {"figures": figures, "effort": effort, "metadata": metadata}


if __name__ == "__main__":
    out_dir = os.path.abspath(os.path.join(HERE, ".."))
    emit_all(out_dir)
    print("Emitted figures.json, effort.json, metadata.json, and submission.md")
