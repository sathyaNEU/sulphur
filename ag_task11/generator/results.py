#!/usr/bin/env python3
"""Write generator/figures.json and v6-schema generator/effort.json for ag_task11 v3 (Solterra Iberica Spain)."""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _r(v: float, d: int = 2) -> float:
    return round(float(v), d)


def _fmt_call(tmap: dict[str, str]) -> str:
    au = sorted(k for k, v in tmap.items() if v == "AUTHORIZE_ROLLOUT")
    ho = sorted(k for k, v in tmap.items() if v == "HOLD_CAMPAIGN")
    return f"AUTH:{','.join(au)}|HOLD:{','.join(ho)}"


def build_results() -> dict:
    res = analysis.run_analysis(TARGET_DIR)
    rg = res["regions"]
    rt = res["routes"]
    fal = res["falsification"]
    ctrl = res["controls"]
    cart = res["cartesian"]
    vr = res["variants"]
    p1 = res["params"]["s1"]
    p2 = res["params"]["s2"]

    def _mm(vals):
        return [round(min(vals), 2), round(max(vals), 2)]

    res["alt_ranges"] = {
        "s1_cs_barc": _mm([vr[k]["s1"]["BARC-CAT"] for k in ("V_S1_cs_notyet_q", "V_S1_cs_never_exact", "V_S1_cs_never_4bin", "V_S1_cs_never_med")]),
        "s1_cs_vigo": _mm([vr[k]["s1"]["VIGO-GAL"] for k in ("V_S1_cs_notyet_q", "V_S1_cs_never_exact", "V_S1_cs_never_4bin", "V_S1_cs_never_med")]),
        "s1_sa_barc": _mm([vr[k]["s1"]["BARC-CAT"] for k in ("V_S1_sun_abraham", "V_S1_piecewise_lin", "V_S1_poly3_curve", "V_S1_twfe_es_4bin")]),
        "s1_sa_vigo": _mm([vr[k]["s1"]["VIGO-GAL"] for k in ("V_S1_sun_abraham", "V_S1_piecewise_lin", "V_S1_poly3_curve", "V_S1_twfe_es_4bin")]),
        "s2_rob_vale": _mm([vr[k]["s2"]["VALE-LEV"] for k in ("V_S2_loglog_huber", "V_S2_loglog_wls", "V_S2_loglog_sym", "V_S2_loglog_noseas")]),
        "s2_rob_bilb": _mm([vr[k]["s2"]["BILB-EUS"] for k in ("V_S2_loglog_huber", "V_S2_loglog_wls", "V_S2_loglog_sym", "V_S2_loglog_noseas")]),
        "s2_sub_vale": _mm([vr[k]["s2"]["VALE-LEV"] for k in ("V_S2_no_joint_ols", "V_S2_yr2425_only", "V_S2_yr2526_only", "V_S2_loglog_ridge")]),
        "s2_sub_bilb": _mm([vr[k]["s2"]["BILB-EUS"] for k in ("V_S2_no_joint_ols", "V_S2_yr2425_only", "V_S2_yr2526_only", "V_S2_loglog_ridge")]),
        "s3_em_sevi": _mm([vr[k]["s3"]["SEVI-AND"] for k in ("V_S3_gmm_em_pool", "V_S3_gmm_unlab_arm", "V_S3_pooled_cov_arm", "V_S3_saerens_arm")]),
        "s3_em_vigo": _mm([vr[k]["s3"]["VIGO-GAL"] for k in ("V_S3_gmm_em_pool", "V_S3_gmm_unlab_arm", "V_S3_pooled_cov_arm", "V_S3_saerens_arm")]),
        "s3_bb_sevi": _mm([vr[k]["s3"]["SEVI-AND"] for k in ("V_S3_moment_both_arm", "V_S3_bbse_soft_arm", "V_S3_bbse_lda_arm", "V_S3_saerens_pool")]),
        "s3_bb_vigo": _mm([vr[k]["s3"]["VIGO-GAL"] for k in ("V_S3_moment_both_arm", "V_S3_bbse_soft_arm", "V_S3_bbse_lda_arm", "V_S3_saerens_pool")]),
    }

    tiers_g = rt["golden"]["tiers"]
    call_summary_g = _fmt_call(tiers_g)
    res["call_summary"] = call_summary_g
    res["summary_scalars"] = {
        "line_eurk_int": 180,
        "n_clusters_total": 180,
        "n_months_panel": 36,
        "n_weeks_panel": 156,
        "n_weeks_campaign": 12,
        "vale_joint_disc_pct": 25.0,
        "sevi_true_lift_pp": 100.0 * rg["SEVI-AND"]["pi_lift"],
        "sevi_lab_lift_pp": 100.0 * (rg["SEVI-AND"]["lab_trt"] - rg["SEVI-AND"]["lab_ctrl"]),
        "sevi_scan_ctrl_pct": 100.0 * rg["SEVI-AND"]["scan_ctrl"],
        "sevi_scan_trt_pct": 100.0 * rg["SEVI-AND"]["scan_trt"],
        "sevi_lab_ctrl_pct": 100.0 * rg["SEVI-AND"]["lab_ctrl"],
        "sevi_lab_trt_pct": 100.0 * rg["SEVI-AND"]["lab_trt"],
        "e_cap_own": p2["E_matrix"][0][0],
        "e_bean_own": p2["E_matrix"][1][1],
        "e_rtd_own": p2["E_matrix"][2][2],
        "e_cap_cross_bean": p2["E_matrix"][0][1],
        "e_cap_cross_rtd": p2["E_matrix"][0][2],
        "e_cap_net": p2["row_sums"][0],
        "e_own_mean": float(np.mean(np.diag(p2["E_matrix"]))),
        "e_net_mean": float(np.mean(p2["row_sums"])),
    }

    res["r1_controls"] = {
        "active_regions": ctrl["active_regions"],
        "drafts_dropped_total": ctrl["drafts_dropped_roster"] + ctrl["drafts_dropped_s1"] + ctrl["drafts_dropped_s2"] + ctrl["drafts_dropped_sku"] + ctrl["drafts_dropped_s3"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_clean_rows": ctrl["s3_clean_rows"],
    }
    res["step1_key"] = {"BARC-CAT": _r(rg["BARC-CAT"]["s1_c1"]), "VIGO-GAL": _r(rg["VIGO-GAL"]["s1_c1"])}
    res["step2_key"] = {"VALE-LEV": _r(rg["VALE-LEV"]["s2_c2"]), "BILB-EUS": _r(rg["BILB-EUS"]["s2_c2"])}
    res["step3_key"] = {"SEVI-AND": _r(rg["SEVI-AND"]["s3_c3"]), "VIGO-GAL": _r(rg["VIGO-GAL"]["s3_c3"])}
    res["composite_falsification_golden"] = 1.00

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    order = analysis.REGIONS
    golden_family = []
    for vn, vd in vr.items():
        if "s1" in vd:
            tm = {r: vd["s1"][r] + rg[r]["s2_c2"] + rg[r]["s3_c3"] for r in order}
        elif "s2" in vd:
            tm = {r: rg[r]["s1_c1"] + vd["s2"][r] + rg[r]["s3_c3"] for r in order}
        else:
            tm = {r: rg[r]["s1_c1"] + rg[r]["s2_c2"] + vd["s3"][r] for r in order}
        golden_family.append({"name": vn, "answer": {r: analysis.classify_region(tm[r], res["line_eurk"]) for r in order}})

    def _lat_tiers(d1: bool, d2: bool, d3: bool) -> dict[str, str]:
        m1 = rt["rigorous"]["s1"] if d1 else rt["golden"]["s1"]
        m2 = rt["rigorous"]["s2"] if d2 else rt["golden"]["s2"]
        m3 = rt["rigorous"]["s3"] if d3 else rt["golden"]["s3"]
        return {r: analysis.classify_region(m1[r] + m2[r] + m3[r], res["line_eurk"]) for r in order}

    shortcuts = [
        {"name": k, "answer": rt[k]["tiers"]}
        for k in ("direct", "rigorous", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3", "drop_S1", "drop_S2", "drop_S3")
    ]
    r1_quick = {
        "active_regions": ctrl["active_regions"] + ctrl["drafts_dropped_roster"],
        "drafts_dropped_total": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"],
        "s2_clean_rows": ctrl["s2_raw_rows"],
        "s3_clean_rows": ctrl["s3_raw_rows"],
    }

    # 6 fitted-parameter perturbations (+-5% CTV curve, +-5% E matrix, +-5% pi lift)
    pert_list = []
    for pname, m1f, m2f, m3f in [
        ("ctv_lift_plus_5pct", 1.05, 1.00, 1.00),
        ("ctv_lift_minus_5pct", 0.95, 1.00, 1.00),
        ("elast_plus_5pct", 1.00, 1.05, 1.00),
        ("elast_minus_5pct", 1.00, 0.95, 1.00),
        ("prior_lift_plus_5pct", 1.00, 1.00, 1.05),
        ("prior_lift_minus_5pct", 1.00, 1.00, 0.95),
    ]:
        E_p = np.array(p2["E_matrix"]) * m2f
        p0_v = np.array(p2["p0"])
        c_v = np.array(p2["cost"])
        tp = {}
        for r in order:
            c1_p = (rg[r]["s1_c1"] + rg[r]["media_fee"]) * m1f - rg[r]["media_fee"]
            pr_r = np.array(rg[r]["pr"])
            q0_r = np.array(rg[r]["q0"])
            pnew_r = np.array(rg[r]["p27"])
            lpr_r = np.log(pr_r)
            c2_p = float(sum(q0_r[j] * math.exp(float(E_p[j] @ lpr_r)) * (pnew_r[j] - c_v[j]) for j in range(3)))
            c3_p = rg[r]["s3_c3"] * m3f
            tp[r] = analysis.classify_region(c1_p + c2_p + c3_p, res["line_eurk"])
        pert_list.append({"name": pname, "answer": tp})

    effort = {
        "task": "ag_task11",
        "rubric": "v6",
        "steps": {
            "step1": {"name": "Staggered Connected-TV brand-equity incremental margin C1 (EUR k)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Coordinated multi-line price-campaign 12-week gross margin C2 (EUR k)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Unlabelled-adjusted digital-conversion incremental margin C3 (EUR k)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed 2024-2026 CTV panel, weekly SKU price-volume log, and household digital conversion panel",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "commercial_region_roster_2027.xlsx and region_code_crosswalk.csv",
                "golden": res["r1_controls"], "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": res["r1_controls"], "thorough": res["r1_controls"]},
            },
            {
                "id": "R2", "name": "Staggered Connected-TV brand-equity incremental margin C1 (EUR k)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key",
                "depends": [], "independent": "ctv_regional_panel_2024_2026.csv and ctv_rollout_plan_2027.xlsx",
                "golden": res["step1_key"],
                "bands": {"BARC-CAT": rg["BARC-CAT"]["s1_band"], "VIGO-GAL": rg["VIGO-GAL"]["s1_band"]},
                "partly_share": 0.5, "precedent": ["L21", "L23", "L39"],
                "passes": {
                    "quick": {"BARC-CAT": _r(rt["direct"]["s1"]["BARC-CAT"]), "VIGO-GAL": _r(rt["direct"]["s1"]["VIGO-GAL"])},
                    "careful": {"BARC-CAT": _r(rt["rigorous"]["s1"]["BARC-CAT"]), "VIGO-GAL": _r(rt["rigorous"]["s1"]["VIGO-GAL"])},
                    "thorough": res["step1_key"],
                },
            },
            {
                "id": "R3", "name": "Coordinated multi-line price-campaign 12-week gross margin C2 (EUR k)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key",
                "depends": [], "independent": "weekly_sku_price_volume_2024_2026.csv and sku_campaign_pricing_plan_2027.xlsx",
                "golden": res["step2_key"],
                "bands": {"VALE-LEV": rg["VALE-LEV"]["s2_band"], "BILB-EUS": rg["BILB-EUS"]["s2_band"]},
                "partly_share": 0.5, "precedent": ["L118", "L14", "L11"],
                "passes": {
                    "quick": {"VALE-LEV": _r(rt["direct"]["s2"]["VALE-LEV"]), "BILB-EUS": _r(rt["direct"]["s2"]["BILB-EUS"])},
                    "careful": {"VALE-LEV": _r(rt["rigorous"]["s2"]["VALE-LEV"]), "BILB-EUS": _r(rt["rigorous"]["s2"]["BILB-EUS"])},
                    "thorough": res["step2_key"],
                },
            },
            {
                "id": "R4", "name": "Unlabelled-adjusted digital-conversion incremental margin C3 (EUR k)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key",
                "depends": [], "independent": "shopper_campaign_panel_2025_2026.csv and digital_audience_plan_2027.xlsx",
                "golden": res["step3_key"],
                "bands": {"SEVI-AND": rg["SEVI-AND"]["s3_band"], "VIGO-GAL": rg["VIGO-GAL"]["s3_band"]},
                "partly_share": 0.5, "precedent": ["L53", "L82", "L56"],
                "passes": {
                    "quick": {"SEVI-AND": _r(rt["direct"]["s3"]["SEVI-AND"]), "VIGO-GAL": _r(rt["direct"]["s3"]["VIGO-GAL"])},
                    "careful": {"SEVI-AND": _r(rt["rigorous"]["s3"]["SEVI-AND"]), "VIGO-GAL": _r(rt["rigorous"]["s3"]["VIGO-GAL"])},
                    "thorough": res["step3_key"],
                },
            },
            {
                "id": "R5", "name": "Native-unit 2026 out-of-time falsification diagnostics F1-F3 (composite error ratio)",
                "graded_as": "Step-by-Step", "step": "val", "figure": "composite_falsification_golden",
                "depends": ["R2", "R3", "R4"], "independent": "",
                "golden": 1.00, "band": [0.0, 1.80], "precedent": ["L28"],
                "passes": {"quick": _r(fal["composite"]["direct"]), "careful": _r(fal["composite"]["rigorous"]), "thorough": 1.00},
            },
            {
                "id": "R6", "name": "2027 Regional Brand Campaign Rollout Authorizations across all six active regions",
                "graded_as": "Recommendation", "step": "rec", "figure": "call_summary",
                "depends": ["R2", "R3", "R4", "R5"], "independent": "",
                "golden": call_summary_g, "precedent": ["L118"],
                "passes": {
                    "quick": _fmt_call(rt["direct"]["tiers"]),
                    "careful": _fmt_call(rt["rigorous"]["tiers"]),
                    "thorough": call_summary_g,
                },
            },
        ],
        "hints": [
            {"sentence": "Connected-TV brand equity builds over event time since staggered launch, so static TWFE negative weights collapse mature BARC-CAT lift unless estimated against never- and not-yet-treated clusters in C1.", "rescues": ["R2"]},
            {"sentence": "Historical single-line coffee promos absorb cross-line switching into own-price slopes, so simultaneous 3-line discounts on VALE-LEV require the full 3x3 cross-price elasticity matrix in C2.", "rescues": ["R3"]},
            {"sentence": "Receipt-scan conversion labels are volunteered at rates depending on both adoption and the treatment arm's QR scan prompt, so true arm adoption rates must be re-estimated on the full panel via universal behavioral scores in C3.", "rescues": ["R4"]},
        ],
        "routes": [{"name": "golden", "answer": tiers_g, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "map",
            "golden_answer": tiers_g,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": pert_list,
            "min_margin": _r(res["min_clearance_eurk"], 3),
            "cart_flips": cart["n_flips"],
            "cart_n": cart["n_combos"],
            "cart_min_margin": _r(cart["min_margin"], 3),
        },
        "factorial": {
            "golden_answer": tiers_g,
            "reflex_route": {"answer": _lat_tiers(True, True, True)},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "staggered CTV dynamic event-time brand-equity lift vs static TWFE (staggered_onset_effect_builds)",
                    "precedent": ["L21", "L23", "L39"],
                    "dropped": {"answer": _lat_tiers(True, False, False), "results_moved": ["R2"]},
                    "alone": {"answer": _lat_tiers(False, True, True), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "full 3x3 cross-price substitute demand matrix for simultaneous discounts (joint_change_across_substitutes)",
                    "precedent": ["L118", "L14", "L11"],
                    "dropped": {"answer": _lat_tiers(False, True, False), "results_moved": ["R3"]},
                    "alone": {"answer": _lat_tiers(True, False, True), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "unlabelled prior-shift re-estimation under volunteered receipt-scan selection (label_observed_by_outcome)",
                    "precedent": ["L53", "L82", "L56"],
                    "dropped": {"answer": _lat_tiers(False, False, True), "results_moved": ["R4"]},
                    "alone": {"answer": _lat_tiers(True, True, False), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, European slash dates, legacy ES-R1..R6 crosswalk, DRAFT_2026 and distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {"step1": 25.0, "step2": 25.0, "step3": 25.0},
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH} (cart_flips={cart['n_flips']}/{cart['n_combos']}).")
    return res


if __name__ == "__main__":
    build_results()
