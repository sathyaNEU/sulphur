#!/usr/bin/env python3
"""Generate ag_task2/generator/figures.json and v6 effort.json strictly from analysis.run_full_analysis(target/)."""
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
    tr = res["treasuries"]
    v = res["variants"]
    rv = res["rivals"]
    dg = res["diagnostics"]
    bands = res["bands"]
    frame_k = res["frame_k"]

    k1s, k2s, k3s, k4s = list(v["S1"].keys()), list(v["S2"].keys()), list(v["S3"].keys()), list(v["S4"].keys())
    g1 = v["S1"]["S1_v01_arm_gauss_em"]
    g2 = v["S2"]["S2_v01_mode_struct_inv"]
    g3 = v["S3"]["S3_v01_discrete_cr_mle"]
    g4 = v["S4"]["S4_v01_logit_rebuilt"]

    step_bands = {"S1": {}, "S2": {}, "S3": {}, "S4": {}}
    for t in analysis.TREASURIES:
        step_bands["S1"][t] = _band_floor([v["S1"][k][t] for k in k1s], g1[t])
        step_bands["S2"][t] = _band_floor([v["S2"][k][t] for k in k2s], g2[t])
        step_bands["S3"][t] = _band_floor([v["S3"][k][t] for k in k3s], g3[t])
        step_bands["S4"][t] = _band_floor([v["S4"][k][t] for k in k4s], g4[t])
    res["step_bands"] = step_bands

    def _liab(p1, e2, l3, o4):
        return {
            t: float((frame_k[t] * (p1[t] / 100.0) * (o4[t] / 100.0) - l3[t]) * e2[t] / 1000.0)
            for t in analysis.TREASURIES
        }

    rig1, rig2, rig3, rig4 = rv["S1"]["pooled_logit_raw"], rv["S2"]["pilot_cv_ols"], rv["S3"]["nominal_expiry_rollout"], rv["S4"]["usnap_plus_static_agg"]
    ref1, ref2, ref3, ref4 = rv["S1"]["hist_2425_audit_mean"], rv["S2"]["raw_interview_mean"], rv["S3"]["static_2026_snapshot"], rv["S4"]["raw_usnap_logit"]

    gold_liab = _liab(g1, g2, g3, g4)
    gold_ans = _call_str(gold_liab, bands)
    rig_ans = _call_str(_liab(rig1, rig2, rig3, rig4), bands)
    ref_ans = _call_str(_liab(ref1, ref2, ref3, ref4), bands)

    d1_ans = _call_str(_liab(rig1, g2, g3, g4), bands)
    d2_ans = _call_str(_liab(g1, rig2, g3, g4), bands)
    d3_ans = _call_str(_liab(g1, g2, rig3, g4), bands)
    d4_ans = _call_str(_liab(g1, g2, g3, rig4), bands)

    a1_ans = _call_str(_liab(g1, rig2, rig3, rig4), bands)
    a2_ans = _call_str(_liab(rig1, g2, rig3, rig4), bands)
    a3_ans = _call_str(_liab(rig1, rig2, g3, rig4), bands)
    a4_ans = _call_str(_liab(rig1, rig2, rig3, g4), bands)

    # Named figure keys linked by effort.json
    res["r1_conformed_archives"] = {
        "frame_total_k": round(sum(frame_k.values()), 1),
        "s1_audits_dedup": dg["S1"]["aud_dedup_rows"],
        "s1_signs_dedup": dg["S1"]["reg_dedup_rows"],
        "s2_interviews_dedup": dg["S2"]["int_dedup_rows"],
        "s3_permits_total": dg["S3"]["n_permits"],
        "s4_postings_dedup": dg["S4"]["post_dedup_rows"],
    }
    res["r2_primary_share_pct"] = {
        "Zahodna Slovenija": _r2(g1["Zahodna Slovenija"]),
        "Vzhodna Slovenija": _r2(g1["Vzhodna Slovenija"]),
    }
    res["r3_entitlement_eur"] = {
        "Zahodna Slovenija": _r2(g2["Zahodna Slovenija"]),
        "Vzhodna Slovenija": _r2(g2["Vzhodna Slovenija"]),
    }
    res["r4_permit_lapse_k"] = {
        "Zahodna Slovenija": _r2(g3["Zahodna Slovenija"]),
        "Vzhodna Slovenija": _r2(g3["Vzhodna Slovenija"]),
    }
    res["r5_active_occupancy_pct"] = {
        "Zahodna Slovenija": _r2(g4["Zahodna Slovenija"]),
        "Vzhodna Slovenija": _r2(g4["Vzhodna Slovenija"]),
    }
    res["r6_empirical_verifications"] = {
        "s1_arm_rotation_deg": dg["S1"]["arm_rotation_deg"],
        "s2_outer_bias_gap_eur": round(abs(dg["S2"]["outer_hi_bias_ols_eur"]) - abs(dg["S2"]["outer_hi_bias_inv_eur"]), 2),
        "s3_cohort_mae_gap_k": round(dg["S3"]["bt26_mae_nom_k"] - dg["S3"]["bt26_mae_surv_k"], 3),
        "s4_rebuilt_logloss_gain": dg["S4"]["rebuilt_gain"],
    }
    res["r7_ceiling_tier_call"] = gold_ans
    res["national_weighted_primary_pct"] = _r2((420.0 * g1["Zahodna Slovenija"] + 440.0 * g1["Vzhodna Slovenija"]) / 860.0)
    res["national_weighted_occupancy_pct"] = _r2((420.0 * g4["Zahodna Slovenija"] + 440.0 * g4["Vzhodna Slovenija"]) / 860.0)
    res["national_permit_lapse_k"] = _r2(g3["Zahodna Slovenija"] + g3["Vzhodna Slovenija"])
    res["national_weighted_entitlement_eur"] = _r2(res["national_liability_eur_m"] * 1000.0 / res["national_eligible_k"])

    res["constants"] = {
        "seed": 8317,
        "treasury_count": 2,
        "municipality_count": 16,
        "ceiling_tier_bounds_eur_m": [205.0, 230.0, 255.0],
        "permit_households_per_record": 15,
        "permit_row_weight_k": 0.015,
        "archive_years": [2024, 2025, 2026],
        "pct_scale": 100,
        "eur_m_scale": 1000,
        "s4_audits_2025_rows": 16000,
        "s4_target_2026_rows": 24000,
        "s1_digital_pct_2026": {t: round(dg["S1"]["digital_share_2026"][t] * 100.0, 1) for t in analysis.TREASURIES},
        "s2_cati_pct_2026": {t: round(dg["S2"]["cati_share_2026"][t] * 100.0, 1) for t in analysis.TREASURIES},
        "s3_h_early_std_pct": round(dg["S3"]["h_early_std_mo"] * 100.0, 3),
        "s3_h_early_blue_pct": round(dg["S3"]["h_early_blue_mo"] * 100.0, 3),
        "s3_p_lapse_std_pct": round(dg["S3"]["p_lapse_std"] * 100.0, 2),
        "s3_p_lapse_blue_pct": round(dg["S3"]["p_lapse_blue"] * 100.0, 2),
        "s3_p_grace_std_pct": round(dg["S3"]["p_grace_by_class"]["STANDARD_WORK"] * 100.0, 1),
        "s3_p_grace_blue_pct": round(dg["S3"]["p_grace_by_class"]["EU_BLUE_CARD"] * 100.0, 1),
        "step_variants_each": 12,
        "total_step_variants": 48,
        "total_combinations": res["stability"]["total_combinations"],
        "tier_flips": res["stability"]["tier_flips"],
        "min_margin_eur_m": res["stability"]["min_margin_eur_m"],
        "v6_reflex_score": 10,
        "v6_rigorous_score": 10,
        "v6_two_lost_score": 45,
        "v6_one_lost_score": 62,
    }

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    # Build v6 effort.json synchronized with DESIGN_NOTE.md
    gf_list = [
        {
            "name": f"{k1s[i]}+{k2s[i]}+{k3s[i]}+{k4s[i]}",
            "answer": _call_str(_liab(v["S1"][k1s[i]], v["S2"][k2s[i]], v["S3"][k3s[i]], v["S4"][k4s[i]]), bands),
        }
        for i in range(6)
    ]
    perturbs = []
    for label, m1, m2, m3, m4 in [
        ("Primary-residence share +1.5%", 1.015, 1.0, 1.0, 1.0),
        ("Primary-residence share -1.5%", 0.985, 1.0, 1.0, 1.0),
        ("Annual household entitlement +1.5%", 1.0, 1.015, 1.0, 1.0),
        ("Annual household entitlement -1.5%", 1.0, 0.985, 1.0, 1.0),
        ("Temporary-permit overcoverage +4.0%", 1.0, 1.0, 1.04, 1.0),
        ("Utility-verified active occupancy -1.5%", 1.0, 1.0, 1.0, 0.985),
    ]:
        p1p = {t: min(100.0, g1[t] * m1) for t in analysis.TREASURIES}
        e2p = {t: g2[t] * m2 for t in analysis.TREASURIES}
        l3p = {t: g3[t] * m3 for t in analysis.TREASURIES}
        o4p = {t: min(100.0, g4[t] * m4) for t in analysis.TREASURIES}
        perturbs.append({"input": label, "answer": _call_str(_liab(p1p, e2p, l3p, o4p), bands)})

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 70, "instruction": 10},
        "steps": {
            "Step1": {"title": "Habitual primary-residence share by NUTS-2 treasury (%)", "hard": True, "share": 17.5},
            "Step2": {"title": "Unanchored annual housing-support entitlement (EUR/household)", "hard": True, "share": 17.5},
            "Step3": {"title": "Competing-risk temporary-permit overcoverage (thousands of households)", "hard": True, "share": 17.5},
            "Step4": {"title": "Utility-verified active dwelling occupancy share (%)", "hard": True, "share": 17.5},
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
                    "s2_interviews_dedup": [27999, 28001],
                    "s3_permits_total": [dg["S3"]["n_permits"] - 1, dg["S3"]["n_permits"] + 1],
                    "s4_postings_dedup": [159999, 160001],
                },
                "passes": {
                    "quick": {
                        "frame_total_k": 860.0,
                        "s1_audits_dedup": dg["S1"]["aud_raw_rows"],
                        "s1_signs_dedup": dg["S1"]["reg_raw_rows"],
                        "s2_interviews_dedup": dg["S2"]["int_raw_rows"],
                        "s3_permits_total": dg["S3"]["n_permits"],
                        "s4_postings_dedup": dg["S4"]["post_raw_rows"],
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
                "independent": "e_uprava_signs_of_life_2026.csv, field_residency_audits_2024_2025.csv",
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
                "name": "Unanchored housing entitlement (Entitlement_r, EUR/hh)",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "r3_entitlement_eur",
                "depends": [],
                "independent": "housing_entitlement_interviews_2026.tsv, tax_verification_calibration_2025.csv",
                "precedent": ["L143"],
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
                "name": "Competing-risk permit overcoverage (PermitLapse_r, k)",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "r4_permit_lapse_k",
                "depends": [],
                "independent": "slovenia_permit_registry_2024_2026.sqlite",
                "precedent": ["L137"],
                "golden": res["r4_permit_lapse_k"],
                "bands": step_bands["S3"],
                "passes": {
                    "quick": {t: _r2(ref3[t]) for t in analysis.TREASURIES},
                    "careful": {t: _r2(rig3[t]) for t in analysis.TREASURIES},
                    "thorough": res["r4_permit_lapse_k"],
                },
            },
            {
                "id": "R5",
                "name": "Utility-rebuilt active occupancy (ActiveOcc_r, %)",
                "graded_as": "Step 4 result",
                "step": "Step4",
                "figure": "r5_active_occupancy_pct",
                "depends": [],
                "independent": "utility_occupancy_snapshots_2025_2026.csv, municipal_utility_postings_2025_2026.csv",
                "precedent": ["L01"],
                "golden": res["r5_active_occupancy_pct"],
                "bands": step_bands["S4"],
                "passes": {
                    "quick": {t: _r2(ref4[t]) for t in analysis.TREASURIES},
                    "careful": {t: _r2(rig4[t]) for t in analysis.TREASURIES},
                    "thorough": res["r5_active_occupancy_pct"],
                },
            },
            {
                "id": "R6",
                "name": "Non-target empirical verifications",
                "graded_as": "Supporting validation",
                "figure": "r6_empirical_verifications",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L141"],
                "golden": res["r6_empirical_verifications"],
                "bands": {
                    "s1_arm_rotation_deg": [40.0, 65.0],
                    "s2_outer_bias_gap_eur": [90.0, 160.0],
                    "s3_cohort_mae_gap_k": [8.0, 18.0],
                    "s4_rebuilt_logloss_gain": [0.008, 0.025],
                },
                "passes": {
                    "quick": {"s1_arm_rotation_deg": 0.0, "s2_outer_bias_gap_eur": 0.0, "s3_cohort_mae_gap_k": 0.0, "s4_rebuilt_logloss_gain": 0.0},
                    "careful": {"s1_arm_rotation_deg": 0.0, "s2_outer_bias_gap_eur": 0.0, "s3_cohort_mae_gap_k": 0.0, "s4_rebuilt_logloss_gain": 0.0},
                    "thorough": res["r6_empirical_verifications"],
                },
            },
            {
                "id": "R7",
                "name": "2027 statutory ceiling tier assignment",
                "graded_as": "Recommendation",
                "figure": "r7_ceiling_tier_call",
                "depends": ["R1", "R2", "R3", "R4", "R5", "R6"],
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
            {"sentence": "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) and require arm-specific prior-shift deconvolution rather than pooled scoring or discriminative classification.", "rescues": ["R2"]},
            {"sentence": "Unfolding-bracket housing-need interviews are anchored strongly on CATI telephone scripts relative to CAPI tablet visits, and prior-shifted 2026 treasury means defeat pilot-trained supervised CV regressions.", "rescues": ["R3"]},
            {"sentence": "Temporary-residency permit overcoverage diverges from nominal expiry schedules because Standard Work permits exit early mid-term while EU Blue Cards defer renewals under statutory grace.", "rescues": ["R4"]},
            {"sentence": "Year-end municipal utility snapshots cover only bills posted through each municipality's shifted billing cutoff and omit unbilled water and heating accruals since the last posting date.", "rescues": ["R5"]},
        ],
        "routes": [
            {"name": "golden (Arm EM + Mode Inversion + Competing-Risk Permit + Accrual Rebuild)", "answer": gold_ans, "golden": True},
            {"name": "reflex (Historical Audit + Raw Interview + 2026 Snapshot + Raw Utility)", "answer": ref_ans},
            {"name": "rigorous ML (Pooled Logit + Pilot-CV OLS + Nominal Expiry + Static Utility Agg)", "answer": rig_ans},
            {"name": "Step 1 lost alone (Pooled Signs-of-Life Logit)", "answer": d1_ans},
            {"name": "Step 2 lost alone (Pilot-CV Supervised OLS)", "answer": d2_ans},
            {"name": "Step 3 lost alone (Nominal 2027 Permit Expiry)", "answer": d3_ans},
            {"name": "Step 4 lost alone (Static Utility Aggregates)", "answer": d4_ans},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "Step 1 pooled logit dropped", "answer": d1_ans},
                {"name": "Step 2 pilot-CV OLS dropped", "answer": d2_ans},
                {"name": "Step 3 nominal expiry dropped", "answer": d3_ans},
                {"name": "Step 4 static utility aggregate dropped", "answer": d4_ans},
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
                    "name": "two-channel signs-of-life proxy rotation and prior-shift deconvolution (proxy_link_differs_by_arm)",
                    "precedent": ["L08"],
                    "dropped": {"answer": d1_ans, "results_moved": ["R2"]},
                    "alone": {"answer": a1_ans, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "CATI vs CAPI unfolding-bracket anchoring inversion under population prior shift (starting_point_anchoring)",
                    "precedent": ["L143"],
                    "dropped": {"answer": d2_ans, "results_moved": ["R3"]},
                    "alone": {"answer": a2_ans, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "temporary-residency permit class competing-risk early-exit and grace-deferral survival (scheduled_completion_slippage)",
                    "precedent": ["L146"],
                    "dropped": {"answer": d3_ans, "results_moved": ["R4"]},
                    "alone": {"answer": a3_ans, "results_rescued": ["R4"]},
                },
                {
                    "id": "S4",
                    "kind": "stump",
                    "step": "Step4",
                    "name": "municipal utility billing-cutoff unbilled water and heating accrual conservation (observation_window_coverage)",
                    "precedent": ["L140"],
                    "dropped": {"answer": d4_ans, "results_moved": ["R5"]},
                    "alone": {"answer": a4_ans, "results_rescued": ["R5"]},
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "exact primary-key deduplication, ISO/Slovenian date parsing, and exclusion of vineyard/IPPI/library statistical releases",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {"Step1": 17.5, "Step2": 17.5, "Step3": 17.5, "Step4": 17.5},
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }

    eff_path = os.path.join(HERE, "effort.json")
    with open(eff_path, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    print(f"Wrote figures.json and effort.json cleanly. Call={gold_ans}")
    return res


if __name__ == "__main__":
    compute_all()
