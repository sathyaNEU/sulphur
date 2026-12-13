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


def _call_str(c1, c2, c3):
    re_list = [c for c in analysis.COUNTIES if (c1[c] + c2[c] + c3[c]) >= analysis.CEILING_PCT]
    dp_list = [c for c in analysis.COUNTIES if (c1[c] + c2[c] + c3[c]) < analysis.CEILING_PCT]
    return f"ReEnum:[{','.join(re_list)}]|DirectPub:[{','.join(dp_list)}]"


def compute_all():
    res = analysis.run_full_analysis(os.path.join(TASK_DIR, "target"))
    g = res["golden"]
    v = res["variants"]
    rv = res["rivals"]
    dg = res["diagnostics"]

    k1s, k2s, k3s = list(v["s1"].keys()), list(v["s2"].keys()), list(v["s3"].keys())
    extra_s1 = dg["s1"].get("extra_valid", {})
    bands = {"c1": {}, "c2": {}, "c3": {}, "total": {}}
    for c in analysis.COUNTIES:
        s1_vals = [v["s1"][k][c] for k in k1s] + [extra_s1[ek][c] for ek in extra_s1]
        b1 = _band_floor(s1_vals, g["c1"][c])
        # Ensure upper bound has >= 0.02 pp rounding headroom over max defensible rival (covers Binomial logit B-spline/deg-4 at ~0.93%)
        b1[1] = round(max(b1[1], max(s1_vals) + 0.02), 2)
        bands["c1"][c] = b1
        bands["c2"][c] = _band_floor([v["s2"][k][c] for k in k2s], g["c2"][c])
        bands["c3"][c] = _band_floor([v["s3"][k][c] for k in k3s], g["c3"][c])
        bands["total"][c] = res["cartesian"]["county_total_range_pct"][c]
        g["counties"][c]["c1_band"] = bands["c1"][c]
        g["counties"][c]["c2_band"] = bands["c2"][c]
        g["counties"][c]["c3_band"] = bands["c3"][c]
        g["counties"][c]["total_band"] = bands["total"][c]
    res["bands"] = bands

    def _route_summary(name, c1, c2, c3):
        ctys = {}
        for c in analysis.COUNTIES:
            tot = c1[c] + c2[c] + c3[c]
            ctys[c] = {
                "c1_pct": round(c1[c], 2),
                "c2_pct": round(c2[c], 2),
                "c3_pct": round(c3[c], 2),
                "total_pct": round(tot, 2),
                "designation": analysis.classify_county(tot),
            }
        re_list = [c for c in analysis.COUNTIES if ctys[c]["designation"] == "Mandatory Field Re-Enumeration"]
        return {
            "name": name,
            "reenumeration_count": len(re_list),
            "reenumeration_counties": re_list,
            "call": _call_str(c1, c2, c3),
            "counties": ctys,
        }

    s1_ref, s2_ref, s3_ref = rv["s1"]["mean_only"], rv["s2"]["smooth_v_no_cap"], rv["s3"]["alert_log_primary"]
    s1_rig, s2_rig, s3_rig = rv["s1"]["linear_ols_pooled_floor"], rv["s2"]["poisson_loglink_crossing"], rv["s3"]["alert_log_primary"]

    res["route_summaries"] = {
        "golden": _route_summary("Golden (Nonlinear Canvass + Additive Crossing + Synoptic Quiet-MAD)", g["c1"], g["c2"], g["c3"]),
        "reflex": _route_summary("Reflex (County Mean + Smooth V No Cap + Formal Bulletins)", s1_ref, s2_ref, s3_ref),
        "rigorous_ml": _route_summary("Rigorous ML (Pooled Linear Ramp + Poisson Log-Link + Formal Bulletins)", s1_rig, s2_rig, s3_rig),
        "drop_s1_mean": _route_summary("Drop Step 1 (County Mean)", s1_ref, g["c2"], g["c3"]),
        "drop_s1_lin_pool": _route_summary("Drop Step 1 (Linear OLS Pooled Floor)", s1_rig, g["c2"], g["c3"]),
        "drop_s1_lin_unpool": _route_summary("One-Fact S1 (Linear OLS Unpooled)", rv["s1"]["linear_ols_unpooled"], g["c2"], g["c3"]),
        "drop_s2_smooth": _route_summary("Drop Step 2 (Smooth V No Cap)", g["c1"], s2_ref, g["c3"]),
        "drop_s2_gbdt": _route_summary("Drop Step 2 (GBDT No Cap)", g["c1"], rv["s2"]["gbdt_no_cap"], g["c3"]),
        "drop_s2_poisson": _route_summary("Drop Step 2 (Poisson Log-Link Crossing)", g["c1"], s2_rig, g["c3"]),
        "drop_s2_log_ols": _route_summary("One-Fact S2 (Log-OLS Crossing)", g["c1"], rv["s2"]["log_ols_crossing"], g["c3"]),
        "drop_s3_bulletins": _route_summary("Drop Step 3 (Formal Incident Bulletins)", g["c1"], g["c2"], s3_ref),
        "drop_s3_peak_unstd": _route_summary("Drop Step 3 (Unstandardized Peak Residual)", g["c1"], g["c2"], rv["s3"]["peak_residual_unstd"]),
        "drop_s3_raw15": _route_summary("One-Fact S3 (Synoptic-Stripped Raw 15/10k)", g["c1"], g["c2"], rv["s3"]["raw_threshold_15_no_z"]),
        "drop_s1_s2": _route_summary("Drop Steps 1 & 2 (Pooled Linear + Poisson Log-Link)", s1_rig, s2_rig, g["c3"]),
    }

    # Named figure keys linked by effort.json
    res["r1_conformed_spine"] = {
        "active_dwellings_total_k": res["cleaning"]["active_dwellings_total_k"],
        "s1_dedup_rows": res["cleaning"]["s1_dedup_rows"],
        "s2_dedup_rows": res["cleaning"]["s2_dedup_rows"],
        "s3_dedup_rows": res["cleaning"]["s3_dedup_rows"],
    }
    res["r2_step1_c1"] = {
        "Tartu": _r2(g["c1"]["Tartu"]),
        "Laane-Viru": _r2(g["c1"]["Laane-Viru"]),
    }
    res["r3_step2_c2"] = {
        "Harju Rural": _r2(g["c2"]["Harju Rural"]),
        "Parnu": _r2(g["c2"]["Parnu"]),
    }
    res["r4_step3_c3"] = {
        "Saare": _r2(g["c3"]["Saare"]),
        "Ida-Viru": _r2(g["c3"]["Ida-Viru"]),
    }
    res["r5_falsification"] = {
        "f1_q2_min_abs_t": dg["s1"]["q2_min_abs_t"],
        "f2_log_ratio_collapse_x": dg["s2"]["log_ratio_collapse_x"],
        "f3_ccf_asym": dg["s3"]["ccf_asym"],
    }
    gold_ans = res["route_summaries"]["golden"]["call"]
    res["r6_certification_call"] = gold_ans

    res["constants"] = {
        "ceiling_pct": 10.00,
        "seed": 7409,
        "county_count": 8,
        "municipality_count": 96,
        "tax_district_count": 120,
        "registry_district_count": 40,
        "s3_archive_years": 5,
        "s3_archive_days": 1825,
        "s3_alert_threshold_10k": 15.0,
        "step_variants_each": 12,
        "total_step_variants": 36,
        "cartesian_combos": 1728,
        "attacks_stumped": res["cartesian"]["attacks_stumped"],
        "v6_reflex_score": 10,
        "v6_rigorous_score": 10,
        "v6_two_lost_score": 35,
        "v6_one_lost_score": 60,
        "reenumeration_count": len(g["reenumeration_counties"]),
        "direct_publication_count": len(g["direct_publication_counties"]),
        "z_thresh_gold": 4.5,
        "lookback_days_gold": 5,
    }

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    # Build v6 effort.json synchronized with DESIGN_NOTE.md
    gf_list = [
        {
            "name": f"{k1s[i]}+{k2s[i]}+{k3s[i]}",
            "answer": _call_str(v["s1"][k1s[i]], v["s2"][k2s[i]], v["s3"][k3s[i]]),
        }
        for i in range(6)
    ]
    perturbs = []
    for label, m1, m2, m3 in [
        ("Step 1 Address-Frame Drift +10%", 1.10, 1.0, 1.0),
        ("Step 1 Address-Frame Drift -10%", 0.90, 1.0, 1.0),
        ("Step 2 Tax-Crossing Misclassification +10%", 1.0, 1.10, 1.0),
        ("Step 2 Tax-Crossing Misclassification -10%", 1.0, 0.90, 1.0),
        ("Step 3 Duplicate Cascade Burden +10%", 1.0, 1.0, 1.10),
        ("Step 3 Duplicate Cascade Burden -10%", 1.0, 1.0, 0.90),
    ]:
        c1p = {c: g["c1"][c] * m1 for c in analysis.COUNTIES}
        c2p = {c: g["c2"][c] * m2 for c in analysis.COUNTIES}
        c3p = {c: g["c3"][c] * m3 for c in analysis.COUNTIES}
        perturbs.append({"input": label, "answer": _call_str(c1p, c2p, c3p)})

    reflex_ans = res["route_summaries"]["reflex"]["call"]
    rig_ans = res["route_summaries"]["rigorous_ml"]["call"]
    d1_ans = res["route_summaries"]["drop_s1_lin_pool"]["call"]
    d2_ans = res["route_summaries"]["drop_s2_poisson"]["call"]
    d3_ans = res["route_summaries"]["drop_s3_bulletins"]["call"]
    a1_ans = _call_str(g["c1"], s2_rig, s3_rig)
    a2_ans = _call_str(s1_rig, g["c2"], s3_rig)
    a3_ans = _call_str(s1_rig, s2_rig, g["c3"])

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"title": "Nonlinear canvass-cycle address-frame drift (C1)", "hard": True, "share": 25.0},
            "Step2": {"title": "Additive tax-threshold crossing misclassification (C2)", "hard": True, "share": 25.0},
            "Step3": {"title": "Synoptic-stripped duplicate-registration cascade source attribution (C3)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed Estonian dwelling register spine",
                "graded_as": "Instruction following / supporting",
                "figure": "r1_conformed_spine",
                "depends": [],
                "golden": res["r1_conformed_spine"],
                "bands": {
                    "active_dwellings_total_k": [583.9, 584.1],
                    "s1_dedup_rows": [23999, 24001],
                    "s2_dedup_rows": [47999, 48001],
                    "s3_dedup_rows": [72999, 73001],
                },
                "passes": {
                    "quick": {
                        "active_dwellings_total_k": 1158.0,
                        "s1_dedup_rows": res["cleaning"]["s1_raw_rows"],
                        "s2_dedup_rows": res["cleaning"]["s2_raw_rows"],
                        "s3_dedup_rows": res["cleaning"]["s3_raw_rows"],
                    },
                    "careful": res["r1_conformed_spine"],
                    "thorough": res["r1_conformed_spine"],
                },
            },
            {
                "id": "R2",
                "name": "Nonlinear canvass-cycle address drift (C1)",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "r2_step1_c1",
                "depends": [],
                "independent": "municipal_canvass_audit_history_2020_2026.csv, municipal_field_canvass_register_2016_2026.csv, county_canvass_schedule_2026.xlsx",
                "precedent": ["L139"],
                "golden": res["r2_step1_c1"],
                "bands": {
                    "Tartu": bands["c1"]["Tartu"],
                    "Laane-Viru": bands["c1"]["Laane-Viru"],
                },
                "passes": {
                    "quick": {"Tartu": _r2(s1_ref["Tartu"]), "Laane-Viru": _r2(s1_ref["Laane-Viru"])},
                    "careful": {"Tartu": _r2(s1_rig["Tartu"]), "Laane-Viru": _r2(s1_rig["Laane-Viru"])},
                    "thorough": res["r2_step1_c1"],
                },
            },
            {
                "id": "R3",
                "name": "Additive tax-crossing misclassification (C2)",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "r3_step2_c2",
                "depends": [],
                "independent": "dwelling_exemption_audits_2022_2026.csv, municipal_tax_parameters_2022_2026.csv, parcel_valuation_roll_2026.csv",
                "precedent": ["L142"],
                "golden": res["r3_step2_c2"],
                "bands": {
                    "Harju Rural": bands["c2"]["Harju Rural"],
                    "Parnu": bands["c2"]["Parnu"],
                },
                "passes": {
                    "quick": {"Harju Rural": _r2(s2_ref["Harju Rural"]), "Parnu": _r2(s2_ref["Parnu"])},
                    "careful": {"Harju Rural": _r2(s2_rig["Harju Rural"]), "Parnu": _r2(s2_rig["Parnu"])},
                    "thorough": res["r3_step2_c2"],
                },
            },
            {
                "id": "R4",
                "name": "Synoptic-stripped duplicate cascade attribution (C3)",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "r4_step3_c3",
                "depends": [],
                "independent": "daily_district_duplicate_telemetry_2022_2026.csv, duplication_incident_bulletins_2022_2026.csv",
                "precedent": ["L137"],
                "golden": res["r4_step3_c3"],
                "bands": {
                    "Saare": bands["c3"]["Saare"],
                    "Ida-Viru": bands["c3"]["Ida-Viru"],
                },
                "passes": {
                    "quick": {"Saare": _r2(s3_ref["Saare"]), "Ida-Viru": _r2(s3_ref["Ida-Viru"])},
                    "careful": {"Saare": _r2(s3_rig["Saare"]), "Ida-Viru": _r2(s3_rig["Ida-Viru"])},
                    "thorough": res["r4_step3_c3"],
                },
            },
            {
                "id": "R5",
                "name": "Falsification diagnostics (F1-F3)",
                "graded_as": "Supporting validation",
                "figure": "r5_falsification",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L28", "L29"],
                "golden": res["r5_falsification"],
                "bands": {
                    "f1_q2_min_abs_t": [10.0, 35.0],
                    "f2_log_ratio_collapse_x": [2.2, 5.0],
                    "f3_ccf_asym": [0.35, 0.70],
                },
                "passes": {
                    "quick": {"f1_q2_min_abs_t": 0.0, "f2_log_ratio_collapse_x": 1.0, "f3_ccf_asym": 0.0},
                    "careful": {"f1_q2_min_abs_t": 0.0, "f2_log_ratio_collapse_x": 1.0, "f3_ccf_asym": 0.0},
                    "thorough": res["r5_falsification"],
                },
            },
            {
                "id": "R6",
                "name": "County 2026 census certification call",
                "graded_as": "Recommendation",
                "figure": "r6_certification_call",
                "depends": ["R1", "R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32"],
                "golden": gold_ans,
                "passes": {
                    "quick": reflex_ans,
                    "careful": rig_ans,
                    "thorough": gold_ans,
                },
            },
        ],
        "hints": [
            {"sentence": "Address-frame drift between staggered municipal field canvasses is nonlinear (concave saturation vs convex acceleration) rather than a linear sawtooth ramp.", "rescues": ["R2"]},
            {"sentence": "False-primary misclassification jumps when parcel assessments cross municipal exemption thresholds, and the jump is scale-invariant additive rather than multiplicative on log-rate.", "rescues": ["R3"]},
            {"sentence": "Inter-county duplicate-registration cascades originate 3 days earlier as sub-15/10k spikes in quiet-floor counties masked by a shared national synoptic wave.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden (Nonlinear Canvass + Additive Crossing + Synoptic Quiet-MAD)", "answer": gold_ans, "golden": True},
            {"name": "reflex (County Mean + Smooth V No Cap + Formal Bulletins)", "answer": reflex_ans},
            {"name": "rigorous ML (Linear Pooled + Poisson Log-Link + Formal Bulletins)", "answer": rig_ans},
            {"name": "Step 1 lost alone (Linear OLS Pooled)", "answer": d1_ans},
            {"name": "Step 2 lost alone (Poisson Log-Link Crossing)", "answer": d2_ans},
            {"name": "Step 3 lost alone (Formal Bulletins)", "answer": d3_ans},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "Step 1 linear ramp dropped", "answer": d1_ans},
                {"name": "Step 2 Poisson log-link dropped", "answer": d2_ans},
                {"name": "Step 3 formal bulletins dropped", "answer": d3_ans},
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
                    "name": "concave vs convex nonlinear canvass-cycle drift curvature (state_reset_at_inspection)",
                    "precedent": ["L139"],
                    "dropped": {"answer": d1_ans, "results_moved": ["R2"]},
                    "alone": {"answer": a1_ans, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "additive vs multiplicative municipal tax-threshold crossing jump (response_at_crossing_point)",
                    "precedent": ["L142"],
                    "dropped": {"answer": d2_ans, "results_moved": ["R3"]},
                    "alone": {"answer": a2_ans, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "synoptic-stripped quiet-floor sub-threshold cascade onset attribution (propagation_source_vs_victim)",
                    "precedent": ["L137"],
                    "dropped": {"answer": d3_ans, "results_moved": ["R4"]},
                    "alone": {"answer": a3_ans, "results_rescued": ["R4"]},
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "primary-key deduplication, mixed ISO/DD.MM.YYYY Estonian dates, 2025 preliminary frame and facilities/lighting/port distractor exclusion",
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
    print(f"Wrote figures.json and effort.json cleanly. Call={gold_ans}")
    return res


if __name__ == "__main__":
    compute_all()
