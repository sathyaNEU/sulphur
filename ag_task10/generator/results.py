#!/usr/bin/env python3
"""Compute ag_task10 v3 figures.json and v6-compliant effort.json directly from blind analysis.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _call_label(surp):
    return "Switch to Proposed Program" if surp >= analysis.THRESHOLD_SURPLUS else "Retain Existing Treaty"


def _slate_list(surp_dict, branches):
    return [f"{b}: {_call_label(surp_dict[b])}" for b in sorted(branches)]


def _band_with_floor(gold_val, vmin, vmax, floor_frac=0.03, nonneg=False, pad_lo=0.0, pad_hi=0.0):
    fl = abs(gold_val) * floor_frac
    lo = min(vmin, gold_val - fl) - pad_lo
    hi = max(vmax, gold_val + fl) + pad_hi
    if nonneg:
        lo = max(0.0, lo)
    lo_r = math.floor(float(lo) * 100.0) / 100.0
    hi_r = math.ceil(float(hi) * 100.0) / 100.0
    if nonneg and lo_r < 0.0:
        lo_r = 0.0
    return [lo_r, hi_r]


def compute_all(target_dir=None):
    res = analysis.run_all(target_dir or analysis.TARGET_DIR)
    data = res["data"]
    branches = data["branches"]
    costs = data["firm_costs"]
    s1_g, s2_g, s3_g, surp_g = res["s1_gold"], res["s2_gold"], res["s3_gold"], res["gold_surp"]
    g_slate = _slate_list(surp_g, branches)

    s1_bands, s2_bands, s3_bands, surp_bands = {}, {}, {}, {}
    for b in branches:
        v1 = [v["s1"][b] for v in res["variants"].values()] + [s1_g[b]]
        v2 = [v["s2"][b] for v in res["variants"].values()] + [s2_g[b]]
        v3 = [v["s3"][b] for v in res["variants"].values()] + [s3_g[b]]
        vt = [v["surp"][b] for v in res["variants"].values()] + [surp_g[b]]
        s1_bands[b] = _band_with_floor(s1_g[b], min(v1), max(v1), nonneg=True, pad_lo=0.0, pad_hi=0.03 if s1_g[b] > 2.0 else 0.0)
        s2_bands[b] = _band_with_floor(s2_g[b], min(v2), max(v2), nonneg=True, pad_lo=0.0, pad_hi=0.01)
        s3_bands[b] = _band_with_floor(s3_g[b], min(v3), max(v3), nonneg=True, pad_lo=0.0, pad_hi=0.01)
        surp_bands[b] = _band_with_floor(surp_g[b], min(vt), max(vt), nonneg=False)

    # 6 +/-5% component perturbations (0/6 call flips!)
    perturbations = {}
    pert_rows = []
    for pname, mult in [
        ("S1_xol_-5pct", 0.95), ("S1_xol_+5pct", 1.05),
        ("S2_captive_-5pct", 0.95), ("S2_captive_+5pct", 1.05),
        ("S3_iot_-5pct", 0.95), ("S3_iot_+5pct", 1.05),
    ]:
        p1 = {b: s1_g[b] * (mult if pname.startswith("S1") else 1.0) for b in branches}
        p2 = {b: s2_g[b] * (mult if pname.startswith("S2") else 1.0) for b in branches}
        p3 = {b: s3_g[b] * (mult if pname.startswith("S3") else 1.0) for b in branches}
        psurp = {b: p1[b] + p2[b] + p3[b] - costs[b] for b in branches}
        flips = [b for b in branches if _call_label(psurp[b]) != _call_label(surp_g[b])]
        perturbations[pname] = dict(flips=flips, n_flips=len(flips), surp={b: round(psurp[b], 2) for b in branches})
        pert_rows.append({"input": pname, "answer": _slate_list(psurp, branches)})

    desc_order = sorted(branches, key=lambda b: surp_g[b], reverse=True)
    switch_branches = [b for b in desc_order if surp_g[b] >= analysis.THRESHOLD_SURPLUS]
    retain_branches = [b for b in desc_order if surp_g[b] < analysis.THRESHOLD_SURPLUS]
    min_margin_branch = min(branches, key=lambda b: abs(surp_g[b] - analysis.THRESHOLD_SURPLUS))
    min_margin_val = round(abs(surp_g[min_margin_branch] - analysis.THRESHOLD_SURPLUS), 2)

    r_dir = res["routes"]["direct"]
    r_rig = res["routes"]["rigorous"]
    lat = res["lattice"]
    fal = res["falsification"]
    s1m, s2m, s3m = res["s1_meta"], res["s2_meta"], res["s3_meta"]

    branch_detail = {}
    for rank_i, b in enumerate(desc_order, 1):
        sites_26 = [r for r in data["sites_by_year"][2026] if r["branch"] == b]
        sites_27 = [r for r in data["sites_by_year"][2027] if r["branch"] == b]
        tiv_26 = sum(r["tiv_eur_m"] for r in sites_26)
        tiv_27 = sum(r["tiv_eur_m"] for r in sites_27)
        max_cl_26 = max((sum(1 for r in sites_26 if r["cluster_id"] == cid) for cid in {r["cluster_id"] for r in sites_26}), default=0)
        max_cl_27 = max((sum(1 for r in sites_27 if r["cluster_id"] == cid) for cid in {r["cluster_id"] for r in sites_27}), default=0)
        work_exp_27 = sum(s["exps"][2027] for s in data["subsidiaries"] if s["branch"] == b)
        p26 = s3m["p2026"][b]
        p27 = data["p2027_target"][b]
        gross_b = s1_g[b] + s2_g[b] + s3_g[b]
        branch_detail[b] = dict(
            rank=rank_i,
            branch_name=data["branch_names"][b],
            sites_2026=len(sites_26),
            sites_2027=len(sites_27),
            prop_tiv_2026_eur_m=round(tiv_26, 2),
            prop_tiv_2027_eur_m=round(tiv_27, 2),
            max_cluster_sites_2026=max_cl_26,
            max_cluster_sites_2027=max_cl_27,
            s1_xol_eur_m=round(s1_g[b], 2),
            s1_xol_exact=float(s1_g[b]),
            s1_band=s1_bands[b],
            work_exposure_2027_eur_m=round(work_exp_27, 2),
            s2_captive_eur_m=round(s2_g[b], 2),
            s2_captive_exact=float(s2_g[b]),
            s2_band=s2_bands[b],
            machinery_tiv_2027_eur_m=round(data["tiv_2027_s3"][b], 2),
            p2026_compliance_pct=round(p26 * 100.0, 2),
            p2027_target_pct=round(p27 * 100.0, 2),
            incremental_jump_pp=round((p27 - p26) * 100.0, 2),
            s3_iot_eur_m=round(s3_g[b], 2),
            s3_iot_exact=float(s3_g[b]),
            s3_band=s3_bands[b],
            gross_benefit_eur_m=round(gross_b, 2),
            gross_benefit_exact=float(gross_b),
            firm_cost_2027_eur_m=round(costs[b], 2),
            net_surplus_eur_m=round(surp_g[b], 2),
            net_surplus_exact=float(surp_g[b]),
            surplus_band=surp_bands[b],
            renewal_decision=_call_label(surp_g[b]),
            direct_s1=round(r_dir["s1"][b], 2),
            rigorous_s1=round(r_rig["s1"][b], 2),
            direct_s2=round(r_dir["s2"][b], 2),
            rigorous_s2=round(r_rig["s2"][b], 2),
            direct_s3=round(r_dir["s3"][b], 2),
            rigorous_s3=round(r_rig["s3"][b], 2),
            direct_surplus=round(r_dir["surp"][b], 2),
            rigorous_surplus=round(r_rig["surp"][b], 2),
        )

    r2_step1 = {b: round(s1_g[b], 2) for b in ("LYON-CHIM", "MARS-PORT", "LILL-TEXT")}
    r3_step2 = {b: round(s2_g[b], 2) for b in ("NANT-NAVA", "STRAS-MACH")}
    r4_step3 = {b: round(s3_g[b], 2) for b in ("TOUL-AERO", "GREN-ELEC")}

    ofs_all_surp = {
        b: res["routes"]["ofs_S1"]["s1"][b] + res["routes"]["ofs_S2"]["s2"][b] + res["routes"]["ofs_S3"]["s3"][b] - costs[b]
        for b in branches
    }

    figures_payload = {
        "task": "ag_task10",
        "architecture": "v3",
        "organization": "Mutuelle d'Assurance Industrielle du Rhone",
        "as_of": "2026-12-31",
        "threshold_surplus_eur_m": analysis.THRESHOLD_SURPLUS,
        "xol_terms": {
            "attach_eur_m": data["xol_attach"],
            "limit_eur_m": data["xol_limit"],
            "hours_clause": int(data["xol_hours"]),
        },
        "formula_constants": {
            "working_claim_cap_keur": 250,
            "f3_tiv_scale_eur_m": 100,
            "n_branches": len(branches),
            "n_switch": len(switch_branches),
            "n_retain": len(retain_branches),
            "window_48h": 48,
            "window_96h": 96,
            "eb_cluster_prior": 8,
            "eb_group_vol_prior": 16,
            "buhlmann_k": 60,
            "t_df": 12,
            "winsor_pct": 99,
            "mc_seed_s1": analysis.S1_MC_SEED,
            "mc_seed_s2": analysis.S2_MC_SEED,
            "mc_seed_f1": analysis.F1_MC_SEED,
            "mc_draws_s1": s1m["n_mc"],
            "mc_draws_s2": s2m["n_mc"],
            "mc_draws_f1": 12000,
            "perturbation_pct": 5,
            "band_floor_pct": 3,
            "min_event_gap_days": 14,
            "f2_exposure_split_eur_m": 380,
            "f3_ofs_generic_jump_pct": 32,
        },
        "s1_window_max_diff": round(
            max(
                abs(res["variants"][vk]["s1"][b] - s1_g[b])
                for vk in ("V_S1_window_48h", "V_S1_window_96h", "V_S1_single_linkage_72h")
                for b in branches
            ),
            2,
        ),
        "r1_wcl_clean_rows": data["controls"]["wcl_clean_rows"],
        "r2_step1_xol_eur_m": r2_step1,
        "r3_step2_captive_eur_m": r3_step2,
        "r4_step3_iot_eur_m": r4_step3,
        "r5_fal_composite": round(fal["composite_ratio"]["golden"], 2),
        "r6_renewal_call": g_slate,
        "desc_order": desc_order,
        "switch_branches": switch_branches,
        "retain_branches": retain_branches,
        "min_margin_branch": min_margin_branch,
        "min_margin_val": min_margin_val,
        "portfolio_totals": {
            "s1_total_eur_m": round(sum(s1_g.values()), 2),
            "s2_total_eur_m": round(sum(s2_g.values()), 2),
            "s3_total_eur_m": round(sum(s3_g.values()), 2),
            "gross_benefit_total_eur_m": round(sum(s1_g.values()) + sum(s2_g.values()) + sum(s3_g.values()), 2),
            "firm_cost_total_eur_m": round(sum(costs.values()), 2),
            "net_surplus_total_eur_m": round(sum(surp_g.values()), 2),
            "switch_group_net_surplus_eur_m": round(sum(surp_g[b] for b in switch_branches), 2),
            "retain_group_net_surplus_eur_m": round(sum(surp_g[b] for b in retain_branches), 2),
        },
        "controls": data["controls"],
        "fitted_params": {
            "s1": {
                "p_hit": round(s1m["p_hit"], 4),
                "p_hit_cont": round(s1m["p_hit_cont"], 4),
                "mle_grid_step": 0.0025,
                "p_hit_pct": round(s1m["p_hit"] * 100.0, 2),
                "lam_pool": round(s1m["lam_pool"], 4),
                "lam_cont": round(s1m["lam_cont"], 4),
                "mu_ln": round(s1m["mu_ln"], 4),
                "sig_ln": round(s1m["sig_ln"], 4),
                "sr_mean": round(s1m["sr_mean"], 4),
                "sr_sd": round(s1m["sr_sd"], 4),
                "n_multi_occs": s1m["n_multi_occs"],
                "n_all_occs": s1m["n_all_occs"],
                "mc_seed": s1m["mc_seed"],
                "n_mc": s1m["n_mc"],
            },
            "s2": {
                "rate_hat": round(s2m["rate_hat"], 5),
                "rate_hat_pct": round(s2m["rate_hat"] * 100.0, 3),
                "sig_g_hat": round(s2m["sig_g_hat"], 4),
                "emp_cv": round(s2m["emp_cv"], 4),
                "sig_common_hat": round(s2m["sig_common_hat"], 4),
                "sig_s_hat": round(s2m["sig_s_hat"], 4),
                "mean_hhi": round(s2m["mean_hhi"], 4),
                "n_group_years": s2m["n_group_years"],
                "mc_seed": s2m["mc_seed"],
                "n_mc": s2m["n_mc"],
            },
            "s3": {
                "late_sav_rate": round(s3m["late_sav_rate"], 5),
                "late_sav_per_100m": round(s3m["late_sav_rate"] * 100.0, 2),
                "fs_lift_pp": round(s3m["fs_lift"] * 100.0, 2),
                "fs_fstat": round(s3m["fs_fstat"], 1),
                "itt_sav_rate": round(s3m["itt_sav_rate"], 5),
                "itt_sav_per_100m": round(s3m["itt_sav_rate"] * 100.0, 2),
                "direct_ols_rate": round(res["sh3_meta"]["direct_rate"], 5),
                "direct_ols_per_100m": round(res["sh3_meta"]["direct_rate"] * 100.0, 2),
                "mean_incremental_jump_pp": round(res["sh3_meta"]["mean_dp"] * 100.0, 2),
                "p2026_pct": {b: round(v * 100.0, 2) for b, v in s3m["p2026"].items()},
            },
            "rivals": {
                "s1_catdir_p_hit": round(res["rival_meta"]["s1_catdir_p_hit"], 4),
                "s1_catdir_lam": round(res["rival_meta"]["s1_catdir_lam"], 4),
                "s2_emp_cv": round(res["rival_meta"]["s2_emp_cv"], 4),
                "s3_twfe_iv_rate": round(res["rival_meta"]["s3_twfe_iv_rate"], 5),
                "s3_twfe_rate": round(res["rival_meta"]["s3_twfe_rate"], 5),
                "s3_prop_log_pct": round(res["rival_meta"]["s3_prop_log_pct"], 2),
            },
        },
        "branches": branch_detail,
        "falsification": {
            "f1_mae": {k: round(v, 3) for k, v in fal["f1_mae"].items()},
            "f2_mae": {k: round(v, 3) for k, v in fal["f2_mae"].items()},
            "f3_mae": {k: round(v, 3) for k, v in fal["f3_mae"].items()},
            "composite": {k: round(v, 3) for k, v in fal["composite"].items()},
            "composite_ratio": {k: round(v, 2) for k, v in fal["composite_ratio"].items()},
            "f3_trial_actual": round(fal["f3_trial_actual"], 2),
            "f3_trial_dp_pp": round(fal["f3_trial_dp"] * 100.0, 2),
            "f3_trial_d_hi_pct": round(fal["f3_trial_d_hi"] * 100.0, 2),
            "f3_trial_d_lo_pct": round(fal["f3_trial_d_lo"] * 100.0, 2),
        },
        "n_variants": len(res["variants"]),
        "cartesian": res["cartesian"],
        "perturbations_5pct": {
            "n_tests": len(perturbations),
            "n_flips": sum(v["n_flips"] for v in perturbations.values()),
            "details": perturbations,
        },
        "variants": {
            k: {
                "s1": {b: round(v["s1"][b], 2) for b in branches},
                "s2": {b: round(v["s2"][b], 2) for b in branches},
                "s3": {b: round(v["s3"][b], 2) for b in branches},
                "surp": {b: round(v["surp"][b], 2) for b in branches},
            }
            for k, v in res["variants"].items()
        },
        "lattice": {
            k: {
                "surp": {b: round(v["surp"][b], 2) for b in branches},
                "switch": [b for b in desc_order if v["surp"][b] >= analysis.THRESHOLD_SURPLUS],
            }
            for k, v in lat.items()
        },
        "routes": {
            k: {
                "s1": {b: round(v["s1"][b], 2) for b in branches},
                "s2": {b: round(v["s2"][b], 2) for b in branches},
                "s3": {b: round(v["s3"][b], 2) for b in branches},
                "surp": {b: round(v["surp"][b], 2) for b in branches},
            }
            for k, v in res["routes"].items()
        },
        "graded_items": [
            {"id": "S1_LYON_xol", "step": "Step1", "golden": round(s1_g["LYON-CHIM"], 2), "band": s1_bands["LYON-CHIM"]},
            {"id": "S1_MARS_xol", "step": "Step1", "golden": round(s1_g["MARS-PORT"], 2), "band": s1_bands["MARS-PORT"]},
            {"id": "S1_LILL_xol", "step": "Step1", "golden": round(s1_g["LILL-TEXT"], 2), "band": s1_bands["LILL-TEXT"]},
            {"id": "S2_NANT_captive", "step": "Step2", "golden": round(s2_g["NANT-NAVA"], 2), "band": s2_bands["NANT-NAVA"]},
            {"id": "S2_STRAS_captive", "step": "Step2", "golden": round(s2_g["STRAS-MACH"], 2), "band": s2_bands["STRAS-MACH"]},
            {"id": "S3_TOUL_iot", "step": "Step3", "golden": round(s3_g["TOUL-AERO"], 2), "band": s3_bands["TOUL-AERO"]},
            {"id": "S3_GREN_iot", "step": "Step3", "golden": round(s3_g["GREN-ELEC"], 2), "band": s3_bands["GREN-ELEC"]},
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    effort_payload = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Projected 2027 72-hour industrial-corridor occurrence XoL recovery via cluster support modeling",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2027 inuring parent-group captive stop-loss credit via sister pooling, 2027 M&A, and group volatility",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 mandatory IoT endorsement machinery-breakdown savings via randomized-voucher IV LATE and incremental compliance",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2019-2026 MAIR reinsurance archive (deduplicated claims & pilot feeds, legacy MR-B1..MR-B7 mapped, indicative quotes & distractors dropped)",
                "graded_as": "Step-by-Step",
                "figure": "r1_wcl_clean_rows",
                "depends": [],
                "golden": data["controls"]["wcl_clean_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["wcl_raw_rows"],
                    "careful": data["controls"]["wcl_clean_rows"],
                    "thorough": data["controls"]["wcl_clean_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 72-hour industrial-corridor occurrence XoL recovery (EUR M) via cluster support modeling (Step 1)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "Step1",
                "figure": "r2_step1_xol_eur_m",
                "depends": ["R1"],
                "precedent": ["L35", "N01", "L39"],
                "golden": r2_step1,
                "bands": {b: s1_bands[b] for b in r2_step1},
                "passes": {
                    "quick": {b: round(r_dir["s1"][b], 2) for b in r2_step1},
                    "careful": {b: round(r_rig["s1"][b], 2) for b in r2_step1},
                    "thorough": r2_step1,
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 inuring parent-group captive stop-loss credit (EUR M) via sister pooling, 2027 M&A, and group volatility (Step 2)",
                "graded_as": "Step 2 (Ask 2)",
                "step": "Step2",
                "figure": "r3_step2_captive_eur_m",
                "depends": ["R1"],
                "precedent": ["L08", "L16", "N09"],
                "golden": r3_step2,
                "bands": {b: s2_bands[b] for b in r3_step2},
                "passes": {
                    "quick": {b: round(r_dir["s2"][b], 2) for b in r3_step2},
                    "careful": {b: round(r_rig["s2"][b], 2) for b in r3_step2},
                    "thorough": r3_step2,
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 mandatory IoT endorsement machinery-breakdown savings (EUR M) via IV LATE and incremental compliance (Step 3)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "Step3",
                "figure": "r4_step3_iot_eur_m",
                "depends": ["R1"],
                "precedent": ["L23", "N19", "L40"],
                "golden": r4_step3,
                "bands": {b: s3_bands[b] for b in r4_step3},
                "passes": {
                    "quick": {b: round(r_dir["s3"][b], 2) for b in r4_step3},
                    "careful": {b: round(r_rig["s3"][b], 2) for b in r4_step3},
                    "thorough": r4_step3,
                },
            },
            {
                "id": "R5",
                "name": "Native-unit 2024-2026 held-out falsification composite error ratio (F1 cluster-density XoL, F2 parent-group captive, F3 2025 high-compliance trial)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L46"],
                "golden": round(fal["composite_ratio"]["golden"], 2),
                "band": [0.0, 1.80],
                "partly": [1.80, 2.50],
                "passes": {
                    "quick": round(fal["composite_ratio"]["direct"], 2),
                    "careful": round(fal["composite_ratio"]["rigorous"], 2),
                    "thorough": round(fal["composite_ratio"]["golden"], 2),
                },
            },
            {
                "id": "R6",
                "name": "Seven-branch 2027 Switch to Proposed Program versus Retain Existing Treaty renewal slate against the 0.00 EUR M threshold",
                "graded_as": "Recommendation",
                "figure": "r6_renewal_call",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L60"],
                "golden": g_slate,
                "exact": True,
                "passes": {
                    "quick": _slate_list(r_dir["surp"], branches),
                    "careful": _slate_list(r_rig["surp"], branches),
                    "thorough": g_slate,
                },
            },
        ],
        "hints": [
            {
                "sentence": "72-hour industrial-corridor catastrophe events hit co-located insured sites simultaneously so per-occurrence XoL recoveries scale nonlinearly with 2027 cluster site concentration rather than linearly with branch TIV",
                "rescues": ["R2"],
            },
            {
                "sentence": "Inuring captive stop-loss treaties attach above expected annual loss at the multi-branch parent holding group after 2027 M&A consolidations under correlated parent-group annual volatility",
                "rescues": ["R3"],
            },
            {
                "sentence": "Mandatory 2027 IoT endorsement machinery-breakdown savings require randomized-voucher IV LATE applied strictly to each branch's incremental compliance jump above its 2026 baseline",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_slate, "golden": True},
            {"name": "direct", "answer": _slate_list(r_dir["surp"], branches)},
            {"name": "rigorous", "answer": _slate_list(r_rig["surp"], branches)},
            {"name": "ofs_all", "answer": _slate_list(ofs_all_surp, branches)},
            {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["surp"], branches)},
            {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["surp"], branches)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": k, "answer": _slate_list(v["surp"], branches)}
                for k, v in res["variants"].items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _slate_list(r_dir["surp"], branches)},
                {"name": "rigorous", "answer": _slate_list(r_rig["surp"], branches)},
                {"name": "ofs_all", "answer": _slate_list(ofs_all_surp, branches)},
                {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["surp"], branches)},
                {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["surp"], branches)},
                {"name": "hedge", "answer": _slate_list(res["routes"]["hedge"]["surp"], branches)},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_slate,
            "reflex_route": {"answer": _slate_list(r_rig["surp"], branches)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "72-hour industrial-corridor occurrence XoL cluster support nonlinearity",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L35", "N01", "L39"],
                    "dropped": {
                        "answer": _slate_list(lat["S1"]["surp"], branches),
                        "results_moved": ["R2", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S2+S3"]["surp"], branches),
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Inuring parent-holding-group stochastic captive stop-loss pooling and 2027 M&A",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L08", "L16", "N09"],
                    "dropped": {
                        "answer": _slate_list(lat["S2"]["surp"], branches),
                        "results_moved": ["R3", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S3"]["surp"], branches),
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Mandatory IoT endorsement savings via randomized-voucher IV LATE and incremental compliance",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L23", "N19", "L40"],
                    "dropped": {
                        "answer": _slate_list(lat["S3"]["surp"], branches),
                        "results_moved": ["R4", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S2"]["surp"], branches),
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "R1_clean",
                    "name": "Raw reinsurance archive deduplication, legacy MR-B1..MR-B7 crosswalk, and firm-quote filtering",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(
        f"Wrote {FIGURES_PATH} and {EFFORT_PATH} "
        f"(SWITCH={switch_branches}, RETAIN={retain_branches}, min_margin={min_margin_branch} {min_margin_val:.2f}, "
        f"cart_flips={res['cartesian']['n_flips']}/{res['cartesian']['n_combos']})."
    )
    return figures_payload, effort_payload


if __name__ == "__main__":
    compute_all()
