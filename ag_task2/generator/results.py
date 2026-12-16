#!/usr/bin/env python3
"""Generate ag_task2/generator/figures.json and v8 HLE effort.json (25/25/25 + 15 Rec + 10 IF = 100.0)
strictly from analysis.run_full_analysis(target/)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402


def _r2(x):
    return round(float(x), 2)


def _band_floor(vals, g, floor=0.03):
    lo = min(min(vals), g - floor * abs(g))
    hi = max(max(vals), g + floor * abs(g))
    return [round(float(lo), 2), round(float(hi), 2)]


def _call_str(liab_map, bands):
    parts = []
    for t in analysis.TREASURIES:
        tc, _, _ = analysis._tier_info(liab_map[t], bands)
        parts.append(f"{t.split()[0]}:{tc}")
    return "|".join(parts)


def compute_all():
    res = analysis.run_full_analysis(os.path.join(TASK_DIR, "target"))
    v = res["variants"]
    rv = res["rivals"]
    dg = res["diagnostics"]
    bands = res["bands"]
    frame_k = res["frame_k"]

    k1s, k2s, k3s = list(v["S1"].keys()), list(v["S2"].keys()), list(v["S3"].keys())
    g1 = v["S1"]["S1_v01_arm_gauss_em"]
    g2 = v["S2"]["S2_v01_kss_leaveout_akm"]
    g3 = v["S3"]["S3_v01_fastica_logcosh_gmm"]

    step_bands = {"S1": {}, "S2": {}, "S3": {}}
    for t in analysis.TREASURIES:
        step_bands["S1"][t] = _band_floor([v["S1"][k][t] for k in k1s], g1[t], floor=0.03)
        step_bands["S2"][t] = _band_floor([v["S2"][k][t] for k in k2s], g2[t], floor=0.05)
        step_bands["S3"][t] = _band_floor([v["S3"][k][t] for k in k3s], g3[t], floor=0.03)
    res["step_bands"] = step_bands

    def _liab(p1, e2, o3):
        return {
            t: float(frame_k[t] * (p1[t] / 100.0) * (o3[t] / 100.0) * e2[t] / 1000.0)
            for t in analysis.TREASURIES
        }

    # Frontier rigorous pipeline vs direct reflex baseline
    rig1 = rv["S1"]["arm_disc_logit_2025"]
    rig2 = rv["S2"]["akm_plugin_norm"]
    rig3 = rv["S3"]["ols_water_resid_1dgmm"]
    ref1 = rv["S1"]["hist_2425_audit_mean"]
    ref2 = rv["S2"]["raw_annual_income_emp"]
    ref3 = rv["S3"]["kmeans_2_log"]

    gold_liab = _liab(g1, g2, g3)
    gold_ans = _call_str(gold_liab, bands)
    rig_ans = _call_str(_liab(rig1, rig2, rig3), bands)
    ref_ans = _call_str(_liab(ref1, ref2, ref3), bands)

    d1_ans = _call_str(_liab(rig1, g2, g3), bands)
    d2_ans = _call_str(_liab(g1, rig2, g3), bands)
    d3_ans = _call_str(_liab(g1, g2, rig3), bands)

    a1_ans = _call_str(_liab(g1, rig2, rig3), bands)
    a2_ans = _call_str(_liab(rig1, g2, rig3), bands)
    a3_ans = _call_str(_liab(rig1, rig2, g3), bands)

    d2z = dg["S2"]["treasury_stats"]["Zahodna Slovenija"]
    d2e = dg["S2"]["treasury_stats"]["Vzhodna Slovenija"]
    d3z = dg["S3"]["treasury_stats"]["Zahodna Slovenija"]
    d3e = dg["S3"]["treasury_stats"]["Vzhodna Slovenija"]

    res["r1_conformed_archives"] = {
        "frame_total_k": round(sum(frame_k.values()), 1),
        "s1_audits_dedup": dg["S1"]["aud_dedup_rows"],
        "s1_signs_dedup": dg["S1"]["reg_dedup_rows"],
        "s2_panel_dedup": dg["S2"]["panel_dedup_rows"],
        "s3_meters_dedup": dg["S3"]["meters_dedup_rows"],
        "s3_dwellings_db": dg["S3"]["dwellings_db"],
    }
    res["r2_primary_share_pct"] = {t: _r2(g1[t]) for t in analysis.TREASURIES}
    res["r3_entitlement_eur"] = {t: _r2(g2[t]) for t in analysis.TREASURIES}
    res["r4_active_occupancy_pct"] = {t: _r2(g3[t]) for t in analysis.TREASURIES}
    res["r5_empirical_verifications"] = {
        "s1_arm_rotation_deg": dg["S1"]["arm_rotation_deg"],
        "s1_bt25_mae_gap_pp": round(dg["S1"]["bt25_mae_pooled_em_pp"] - dg["S1"]["bt25_mae_arm_em_pp"], 3),
        "s2_var_inflation_ratio_min": round(min(d2z["var_inflation_ratio"], d2e["var_inflation_ratio"]), 2),
        "s2_corr_ap_kss_min": round(min(d2z["corr_ap_kss"], d2e["corr_ap_kss"]), 3),
        "s3_delta_ll_ica_vs_gmm2_min": round(min(d3z["delta_ll_ica_vs_gmm2"], d3e["delta_ll_ica_vs_gmm2"]), 1),
        "s3_corr_wh_within_lca_min": round(min(d3z["corr_wh_within_lca"], d3e["corr_wh_within_lca"]), 3),
    }
    res["r6_ceiling_tier_call"] = gold_ans
    res["national_weighted_primary_pct"] = _r2((420.0 * g1["Zahodna Slovenija"] + 440.0 * g1["Vzhodna Slovenija"]) / 860.0)
    res["national_weighted_occupancy_pct"] = _r2((420.0 * g3["Zahodna Slovenija"] + 440.0 * g3["Vzhodna Slovenija"]) / 860.0)
    res["national_weighted_entitlement_eur"] = _r2(res["national_liability_eur_m"] * 1000.0 / res["national_eligible_k"])

    res["constants"] = {
        "seed": 9427,
        "treasury_count": 2,
        "municipality_count": 16,
        "ceiling_tier_bounds_eur_m": [110.0, 185.0, 295.0],
        "ceiling_tier_caps_eur_m": [110.0, 185.0, 295.0, 370.0],
        "income_threshold_eur": 35000.0,
        "statutory_grant_eur": 1800.0,
        "archive_years": [2024, 2025, 2026],
        "panel_years": [2025, 2026],
        "pct_scale": 100,
        "eur_m_scale": 1000,
        "s1_digital_pct_2026": {t: round(dg["S1"]["digital_share_2026"][t] * 100.0, 1) for t in analysis.TREASURIES},
        "s2_households_per_treasury": 16000,
        "s2_employers_per_treasury": 1600,
        "s3_utility_systems": 3,
        "s3_dwellings_per_treasury": 18000,
        "step_variants_each": 12,
        "total_step_variants": 36,
        "total_combinations": res["stability"]["total_combinations"],
        "tier_flips": res["stability"]["tier_flips"],
        "min_margin_eur_m": res["stability"]["min_margin_eur_m"],
        "v6_reflex_score": 10,
        "v6_rigorous_score": 10,
        "v6_two_lost_score": 35,
        "v6_one_lost_score": 60,
    }

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    gf_list = [
        {
            "name": f"{k1s[i]}+{k2s[i]}+{k3s[i]}",
            "answer": _call_str(_liab(v["S1"][k1s[i]], v["S2"][k2s[i]], v["S3"][k3s[i]]), bands),
        }
        for i in range(6)
    ]
    perturbs = []
    for label, m1, m2, m3 in [
        ("Primary-residence share +1.5%", 1.015, 1.0, 1.0),
        ("Primary-residence share -1.5%", 0.985, 1.0, 1.0),
        ("Annual household entitlement +1.5%", 1.0, 1.015, 1.0),
        ("Annual household entitlement -1.5%", 1.0, 0.985, 1.0),
        ("Active dwelling occupancy +1.5%", 1.0, 1.0, 1.015),
        ("Active dwelling occupancy -1.5%", 1.0, 1.0, 0.985),
    ]:
        p1p = {t: min(100.0, g1[t] * m1) for t in analysis.TREASURIES}
        e2p = {t: g2[t] * m2 for t in analysis.TREASURIES}
        o3p = {t: min(100.0, g3[t] * m3) for t in analysis.TREASURIES}
        perturbs.append({"input": label, "answer": _call_str(_liab(p1p, e2p, o3p), bands)})

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"title": "Habitual primary-residence share by NUTS-2 treasury (%)", "hard": True, "share": 25.0},
            "Step2": {"title": "Leave-out bias-corrected permanent household entitlement (EUR/household)", "hard": True, "share": 25.0},
            "Step3": {"title": "ICA-unmixed active residential dwelling occupancy share (%)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed multi-format Slovenian archives",
                "graded_as": "Instruction following / supporting",
                "figure": "r1_conformed_archives",
                "depends": [],
                "golden": res["r1_conformed_archives"],
                "bands": {
                    "frame_total_k": [859.9, 860.1],
                    "s1_audits_dedup": [47999, 48001],
                    "s1_signs_dedup": [99999, 100001],
                    "s2_panel_dedup": [63999, 64001],
                    "s3_meters_dedup": [107999, 108001],
                    "s3_dwellings_db": [35999, 36001],
                },
                "passes": {
                    "quick": {
                        "frame_total_k": 860.0,
                        "s1_audits_dedup": dg["S1"]["aud_raw_rows"],
                        "s1_signs_dedup": dg["S1"]["reg_raw_rows"],
                        "s2_panel_dedup": dg["S2"]["panel_raw_rows"],
                        "s3_meters_dedup": dg["S3"]["meters_raw_rows"],
                        "s3_dwellings_db": dg["S3"]["dwellings_db"],
                    },
                    "careful": res["r1_conformed_archives"],
                    "thorough": res["r1_conformed_archives"],
                },
            },
            {
                "id": "R2",
                "name": "Habitual primary-residence share (PrimaryShare_r, %)",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "r2_primary_share_pct",
                "depends": [],
                "independent": "e_uprava_signs_of_life_2026.csv, field_residency_audits_2024.csv, field_residency_audits_2025.csv",
                "precedent": ["L08"],
                "golden": res["r2_primary_share_pct"],
                "bands": step_bands["S1"],
                "passes": {
                    "quick": {t: _r2(ref1[t]) for t in analysis.TREASURIES},
                    "careful": {t: _r2(rig1[t]) for t in analysis.TREASURIES},
                    "thorough": res["r2_primary_share_pct"],
                },
            },
            {
                "id": "R3",
                "name": "Leave-out bias-corrected permanent household entitlement (Entitlement_r, EUR/hh)",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "r3_entitlement_eur",
                "depends": [],
                "independent": "linked_household_employer_panel_2025_2026.tsv",
                "precedent": ["L144"],
                "golden": res["r3_entitlement_eur"],
                "bands": step_bands["S2"],
                "passes": {
                    "quick": {t: _r2(ref2[t]) for t in analysis.TREASURIES},
                    "careful": {t: _r2(rig2[t]) for t in analysis.TREASURIES},
                    "thorough": res["r3_entitlement_eur"],
                },
            },
            {
                "id": "R4",
                "name": "ICA-unmixed active residential dwelling occupancy share (ActiveOcc_r, %)",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "r4_active_occupancy_pct",
                "depends": [],
                "independent": "municipal_utility_meters_2026.csv, municipal_meter_registry_2026.sqlite",
                "precedent": ["L08"],
                "golden": res["r4_active_occupancy_pct"],
                "bands": step_bands["S3"],
                "passes": {
                    "quick": {t: _r2(ref3[t]) for t in analysis.TREASURIES},
                    "careful": {t: _r2(rig3[t]) for t in analysis.TREASURIES},
                    "thorough": res["r4_active_occupancy_pct"],
                },
            },
            {
                "id": "R5",
                "name": "Disjoint non-target structural empirical verifications",
                "graded_as": "Supporting validation",
                "figure": "r5_empirical_verifications",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L141"],
                "golden": res["r5_empirical_verifications"],
                "bands": {
                    "s1_arm_rotation_deg": [48.0, 58.0],
                    "s1_bt25_mae_gap_pp": [1.5, 10.0],
                    "s2_var_inflation_ratio_min": [3.0, 8.0],
                    "s2_corr_ap_kss_min": [0.55, 0.99],
                    "s3_delta_ll_ica_vs_gmm2_min": [5000.0, 14000.0],
                    "s3_corr_wh_within_lca_min": [0.50, 0.96],
                },
                "passes": {
                    "quick": {
                        "s1_arm_rotation_deg": 0.0, "s1_bt25_mae_gap_pp": 0.0,
                        "s2_var_inflation_ratio_min": 1.0, "s2_corr_ap_kss_min": -0.10,
                        "s3_delta_ll_ica_vs_gmm2_min": 0.0, "s3_corr_wh_within_lca_min": 0.0,
                    },
                    "careful": {
                        "s1_arm_rotation_deg": 0.0, "s1_bt25_mae_gap_pp": 0.0,
                        "s2_var_inflation_ratio_min": 1.0, "s2_corr_ap_kss_min": -0.10,
                        "s3_delta_ll_ica_vs_gmm2_min": 0.0, "s3_corr_wh_within_lca_min": 0.0,
                    },
                    "thorough": res["r5_empirical_verifications"],
                },
            },
            {
                "id": "R6",
                "name": "CY 2027 multiplicative statutory housing equalization liability and reserve ceiling tier assignment",
                "graded_as": "Recommendation",
                "figure": "r6_ceiling_tier_call",
                "depends": ["R1", "R2", "R3", "R4", "R5"],
                "precedent": ["L140", "L146"],
                "golden": gold_ans,
                "passes": {
                    "quick": ref_ans,
                    "careful": rig_ans,
                    "thorough": gold_ans,
                },
            },
        ],
        "hints": [
            {"sentence": "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) under label shift and require channel-stratified generative prior-shift deconvolution rather than 2025 channel logistic regression or audit-year trend extrapolation.", "rescues": ["R2"]},
            {"sentence": "In the sparse 2-year bipartite household-employer panel with strong positive assortative matching, plug-in two-way fixed effects suffer massive limited-mobility variance inflation from bipartite graph leverage and crossed random effects imposing zero covariance absorb assortative matching into household variance; exact leave-out (Kline-Saggio-Solvsten) or trace (Andrews) AKM bias correction is required.", "rescues": ["R3"]},
            {"sentence": "Unlabelled physical water, district-heating, and electricity meter readings are non-orthogonal linear mixtures of a lower-variance bimodal occupancy source and higher-variance unimodal building-envelope (Gamma) and thermal-load (Laplace) confounders, defeating GMM(K=2,3,4), KMeans, OLS-residual 1D GMM, PCA 1D GMM, and 24-bin discrete LCA in favor of non-Gaussian Independent Component Analysis (FastICA or JADE).", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden (Arm EM + KSS Leave-Out AKM + FastICA Unmixing)", "answer": gold_ans, "golden": True},
            {"name": "reflex (Historical Audit + Raw Annual Income + K-Means Log)", "answer": ref_ans},
            {"name": "rigorous ML (2025 Channel Logit + Plug-In AKM OLS + OLS Log-Water Residual 1D GMM)", "answer": rig_ans},
            {"name": "Step 1 lost alone (2025 Channel Logit)", "answer": d1_ans},
            {"name": "Step 2 lost alone (Plug-In AKM OLS)", "answer": d2_ans},
            {"name": "Step 3 lost alone (OLS Log-Water Residual 1D GMM)", "answer": d3_ans},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "Step 1 2025 channel discriminative logit dropped", "answer": d1_ans},
                {"name": "Step 2 plug-in AKM OLS dropped", "answer": d2_ans},
                {"name": "Step 3 OLS log-water residual 1D GMM dropped", "answer": d3_ans},
            ],
            "perturbations": perturbs,
        },
        "factorial": {
            "golden_answer": gold_ans,
            "reflex_route": {"answer": rig_ans},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "two-channel signs-of-life proxy rotation and label-shift deconvolution (proxy_link_differs_by_arm)",
                    "precedent": ["L08"],
                    "dropped": {"answer": d1_ans, "results_moved": ["R2"]},
                    "alone": {"answer": a1_ans, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "sparse bipartite two-way FE limited-mobility variance inflation & assortative matching correction (twoway_fe_limited_mobility_bias)",
                    "precedent": ["L144"],
                    "dropped": {"answer": d2_ans, "results_moved": ["R3"]},
                    "alone": {"answer": a2_ans, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "non-orthogonal heavy-tailed multi-utility blind source separation (non_gaussian_ica_blind_source_separation)",
                    "precedent": ["L08"],
                    "dropped": {"answer": d3_ans, "results_moved": ["R4"]},
                    "alone": {"answer": a3_ans, "results_rescued": ["R4"]},
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "exact primary-key deduplication, ISO/Slovenian date parsing, SQLite meter join, and exclusion of vineyard/IPPI/library statistical releases",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {"Step1": 25.0, "Step2": 25.0, "Step3": 25.0},
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }

    eff_path = os.path.join(HERE, "effort.json")
    with open(eff_path, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    print(f"Wrote figures.json and effort.json ({gold_ans}, {res['stability']['total_combinations']} combos, flips={res['stability']['tier_flips']}).")


if __name__ == "__main__":
    compute_all()
