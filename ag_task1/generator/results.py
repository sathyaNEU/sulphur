#!/usr/bin/env python3
"""Compute figures.json and effort.json from the cut pack in ag_task1/target/."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def compute_all():
    res = analysis.run_analysis(TARGET_DIR)
    m = res["mandates"]

    # Compute exact weighted Q4 2026 dealer gamma per mandate for figures.json completeness
    import openpyxl
    wb_p = openpyxl.load_workbook(os.path.join(TARGET_DIR, "dealer_overlay_proposals.xlsx"), data_only=True)
    ws_sw = wb_p["Sleeve_Weights"]
    h_sw = [c.value for c in ws_sw[1]]
    sw_map = {}
    for row in ws_sw.iter_rows(min_row=2):
        rr = dict(zip(h_sw, [c.value for c in row]))
        sw_map.setdefault(rr["mandate_name"], {})[rr["sleeve_name"]] = float(rr["contracted_weight_2027"])
    q4_g = res["step2"]["q4_sleeve_gamma"]
    for mn in analysis.MANDATE_ORDER:
        m[mn]["weighted_q4_gamma"] = round(sum(sw_map[mn][sl] * q4_g[sl] for sl in analysis.SLEEVE_ORDER), 4)

    res["constants"] = {
        "bps_scale": 10000,
        "var_scale": 1000,
        "iso_weeks_2026": 53,
        "f2_hi_s_threshold_bps": 60,
        "f2_hi_s_n_obs": 4320,
        "step2_linear_omit_tstat": 44.56,
        "step2_linear_omit_delta_aic": 1903,
        "step2_linear_omit_shift_sgd_m": -0.33,
        "step2_linear_omit_harbour_sgd_m": 0.53,
        "step2_linear_omit_marina_sgd_m": 6.72,
        "step3_live_homog_p_min": 0.083,
        "step3_live_homog_p_max": 0.739,
        "step3_live_only_margin_sgd_m": 1.66,
        "vix_center": 17.5,
        "beta_gamma_signed_slope": round(-res["step2"]["beta_gamma_hat"], 6),
    }

    # Add top-level flat keys matching effort.json "figure" references
    res["r1_step1_var_carry"] = {
        "Straits Calendar Collar": round(m["Straits Calendar Collar"]["var_carry_2027_sgd_m"], 2),
        "Harbour Dispersion Overlay": round(m["Harbour Dispersion Overlay"]["var_carry_2027_sgd_m"], 2),
    }
    res["r2_step2_skew_basis"] = {
        "Marina Variance Shield": round(m["Marina Variance Shield"]["skew_basis_2027_sgd_m"], 2),
        "Harbour Dispersion Overlay": round(m["Harbour Dispersion Overlay"]["skew_basis_2027_sgd_m"], 2),
    }
    res["r3_step3_feed_drag"] = {
        "Equatorial Dynamic Corridor": round(m["Equatorial Dynamic Corridor"]["feed_drag_2027_sgd_m"], 2),
        "Harbour Dispersion Overlay": round(m["Harbour Dispersion Overlay"]["feed_drag_2027_sgd_m"], 2),
    }
    res["r4_three_reader_rates"] = {
        "Collar_Roll_R1": round(res["step3"]["r1_rct_k_hr"], 2),
        "Delta_Hedge_R2": round(res["step3"]["r2_sess_k_hr"], 2),
        "CCP_Margin_R3": round(res["step3"]["r3_t1_k_hr"], 2),
    }
    res["r5_falsification_ratios"] = {
        "F1_iso_ratio": round(res["step1"]["ratio_iso"], 2),
        "F2_pooled_ratio": round(res["step2"]["ratio_pooled"], 2),
        "F3_rct_ratio": round(res["step3"]["ratio_rct"], 2),
    }
    res["r6_recommendation"] = res["recommended_mandate"]

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    # Build effort.json matching DESIGN_NOTE.md R1-R6 and Holistic Audit v6
    s1_b_str = [round(x, 2) for x in m["Straits Calendar Collar"]["var_carry_band"]]
    s1_b_har = [round(x, 2) for x in m["Harbour Dispersion Overlay"]["var_carry_band"]]
    s2_b_mar = [round(x, 2) for x in m["Marina Variance Shield"]["skew_basis_band"]]
    s2_b_har = [round(x, 2) for x in m["Harbour Dispersion Overlay"]["skew_basis_band"]]
    s3_b_equ = [round(x, 2) for x in m["Equatorial Dynamic Corridor"]["feed_drag_band"]]
    s3_b_har = [round(x, 2) for x in m["Harbour Dispersion Overlay"]["feed_drag_band"]]

    # Exact "alone" answers: fix one stump onto the reflex route (keeping the other two on reflex shortcuts)
    alone_s1_tots = {
        mn: m[mn]["fixed_fee_sgd_m"] + m[mn]["var_carry_2027_sgd_m"] + m[mn]["skew_basis_pooled_shortcut"] + m[mn]["feed_drag_rct_shortcut"]
        for mn in analysis.MANDATE_ORDER
    }
    alone_s2_tots = {
        mn: m[mn]["fixed_fee_sgd_m"] + m[mn]["var_carry_iso_shortcut"] + m[mn]["skew_basis_2027_sgd_m"] + m[mn]["feed_drag_rct_shortcut"]
        for mn in analysis.MANDATE_ORDER
    }
    alone_s3_tots = {
        mn: m[mn]["fixed_fee_sgd_m"] + m[mn]["var_carry_iso_shortcut"] + m[mn]["skew_basis_pooled_shortcut"] + m[mn]["feed_drag_2027_sgd_m"]
        for mn in analysis.MANDATE_ORDER
    }
    alone_s1_win = min(alone_s1_tots, key=alone_s1_tots.get)
    alone_s2_win = min(alone_s2_tots, key=alone_s2_tots.get)
    alone_s3_win = min(alone_s3_tots, key=alone_s3_tots.get)

    # Collect golden family winners and perturbation checks for forcing block
    s1_v = list(res["cartesian"]["s1_variants"].items())
    s2_v = list(res["cartesian"]["s2_variants"].items())
    s3_v = list(res["cartesian"]["s3_variants"].items())
    gf_list = []
    for i in range(6):
        k1, v1 = s1_v[i]
        k2, v2 = s2_v[i]
        k3, v3 = s3_v[i]
        tots = {
            mn: m[mn]["fixed_fee_sgd_m"] + v1[mn] + v2[mn] + v3[mn]
            for mn in analysis.MANDATE_ORDER
        }
        gf_list.append({"name": f"{k1}+{k2}+{k3}", "answer": min(tots, key=tots.get)})

    # +/- 15% forcing perturbations on each step's estimated stream independently
    perturbs = []
    for label, mult1, mult2, mult3 in [
        ("Step 1 event jumps +15%", 1.15, 1.0, 1.0),
        ("Step 1 event jumps -15%", 0.85, 1.0, 1.0),
        ("Step 2 gamma slope +15%", 1.0, 1.15, 1.0),
        ("Step 2 gamma slope -15%", 1.0, 0.85, 1.0),
        ("Step 3 3-reader rate +15%", 1.0, 1.0, 1.15),
        ("Step 3 3-reader rate -15%", 1.0, 1.0, 0.85),
    ]:
        tots = {
            mn: (
                m[mn]["fixed_fee_sgd_m"]
                + m[mn]["var_carry_2027_sgd_m"] * mult1
                + m[mn]["skew_basis_2027_sgd_m"] * mult2
                + m[mn]["feed_drag_2027_sgd_m"] * mult3
            )
            for mn in analysis.MANDATE_ORDER
        }
        perturbs.append({"input": label, "answer": min(tots, key=tots.get)})

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"title": "Projected 2027 event-date-anchored variance-carry cost (SGD M)", "hard": True, "share": 25.0},
            "Step2": {"title": "Projected 2027 dealer-gamma-signed forward skew-basis cost (SGD M)", "hard": True, "share": 25.0},
            "Step3": {"title": "Projected 2027 three-consumer volatility-feed interruption cost (SGD M)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Step 1 event-date variance-carry forecast",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "r1_step1_var_carry",
                "depends": [],
                "precedent": ["N48", "L85", "L100"],
                "golden": res["r1_step1_var_carry"],
                "bands": {
                    "Straits Calendar Collar": s1_b_str,
                    "Harbour Dispersion Overlay": s1_b_har,
                },
                "passes": {
                    "quick": {
                        "Straits Calendar Collar": round(res["shortcuts"]["s1_month"]["Straits Calendar Collar"], 2),
                        "Harbour Dispersion Overlay": round(res["shortcuts"]["s1_month"]["Harbour Dispersion Overlay"], 2),
                    },
                    "careful": {
                        "Straits Calendar Collar": round(res["shortcuts"]["s1_har_iso"]["Straits Calendar Collar"], 2),
                        "Harbour Dispersion Overlay": round(res["shortcuts"]["s1_har_iso"]["Harbour Dispersion Overlay"], 2),
                    },
                    "thorough": res["r1_step1_var_carry"],
                },
            },
            {
                "id": "R2",
                "name": "Step 2 dealer-gamma forward skew-basis forecast",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "r2_step2_skew_basis",
                "depends": [],
                "independent": "constituent_option_basis_2021_2026.csv, constituent_dealer_gamma_2021_2026.csv, macro_market_curves_2021_2026.csv",
                "precedent": ["L130", "L24", "L10"],
                "golden": res["r2_step2_skew_basis"],
                "bands": {
                    "Marina Variance Shield": s2_b_mar,
                    "Harbour Dispersion Overlay": s2_b_har,
                },
                "passes": {
                    "quick": {
                        "Marina Variance Shield": round(res["shortcuts"]["s2_hist_mean"]["Marina Variance Shield"], 2),
                        "Harbour Dispersion Overlay": round(res["shortcuts"]["s2_hist_mean"]["Harbour Dispersion Overlay"], 2),
                    },
                    "careful": {
                        "Marina Variance Shield": round(res["shortcuts"]["s2_per_sleeve_nog"]["Marina Variance Shield"], 2),
                        "Harbour Dispersion Overlay": round(res["shortcuts"]["s2_per_sleeve_nog"]["Harbour Dispersion Overlay"], 2),
                    },
                    "thorough": res["r2_step2_skew_basis"],
                },
            },
            {
                "id": "R3",
                "name": "Step 3 three-consumer feed-interruption cost",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "r3_step3_feed_drag",
                "depends": [],
                "independent": "market_data_feed_incidents_2024_2026.csv, collar_roll_shadow_pilot_2026.csv, delta_hedge_session_fills_2024_2026.csv, ccp_variation_margin_ledger_2024_2026.csv",
                "precedent": ["L03", "L115", "L73"],
                "golden": res["r3_step3_feed_drag"],
                "bands": {
                    "Equatorial Dynamic Corridor": s3_b_equ,
                    "Harbour Dispersion Overlay": s3_b_har,
                },
                "passes": {
                    "quick": {
                        "Equatorial Dynamic Corridor": round(m["Equatorial Dynamic Corridor"]["feed_drag_rct_shortcut"], 2),
                        "Harbour Dispersion Overlay": round(m["Harbour Dispersion Overlay"]["feed_drag_rct_shortcut"], 2),
                    },
                    "careful": {
                        "Equatorial Dynamic Corridor": round(m["Equatorial Dynamic Corridor"]["feed_drag_rct_shortcut"], 2),
                        "Harbour Dispersion Overlay": round(m["Harbour Dispersion Overlay"]["feed_drag_rct_shortcut"], 2),
                    },
                    "thorough": res["r3_step3_feed_drag"],
                },
            },
            {
                "id": "R4",
                "name": "Three-consumer per-hour cost attribution",
                "graded_as": "Step 3 supporting",
                "step": "Step3",
                "figure": "r4_three_reader_rates",
                "depends": ["R3"],
                "precedent": ["L58", "L107"],
                "golden": res["r4_three_reader_rates"],
                "bands": {
                    "Collar_Roll_R1": [round(res["step3"]["r1_rct_k_hr"] * 0.94, 2), round(res["step3"]["r1_rct_k_hr"] * 1.06, 2)],
                    "Delta_Hedge_R2": [round(res["step3"]["r2_sess_k_hr"] * 0.94, 2), round(res["step3"]["r2_sess_k_hr"] * 1.06, 2)],
                    "CCP_Margin_R3": [round(res["step3"]["r3_t1_k_hr"] * 0.94, 2), round(res["step3"]["r3_t1_k_hr"] * 1.06, 2)],
                },
                "passes": {
                    "quick": {"Collar_Roll_R1": round(res["step3"]["r1_rct_k_hr"], 2), "Delta_Hedge_R2": 0.0, "CCP_Margin_R3": 0.0},
                    "careful": {"Collar_Roll_R1": round(res["step3"]["r1_rct_k_hr"], 2), "Delta_Hedge_R2": 0.0, "CCP_Margin_R3": 0.0},
                    "thorough": res["r4_three_reader_rates"],
                },
            },
            {
                "id": "R5",
                "name": "Held-out archive falsification F1-F3",
                "graded_as": "supporting check",
                "figure": "r5_falsification_ratios",
                "depends": ["R1", "R2", "R3"],
                "precedent": ["L84", "L93"],
                "golden": res["r5_falsification_ratios"],
                "bands": {
                    "F1_iso_ratio": [3.0, 5.0],
                    "F2_pooled_ratio": [3.0, 5.0],
                    "F3_rct_ratio": [6.0, 14.0],
                },
                "passes": {
                    "quick": {"F1_iso_ratio": 1.0, "F2_pooled_ratio": 1.0, "F3_rct_ratio": 1.0},
                    "careful": {"value": {"F1_iso_ratio": 1.0, "F2_pooled_ratio": 1.0, "F3_rct_ratio": 1.0}, "grade": "partly", "why": "runs internal R^2 and Reader-1 RCT cross-check but omits cross-grain F1-F3 out-of-sample tests"},
                    "thorough": res["r5_falsification_ratios"],
                },
            },
            {
                "id": "R6",
                "name": "Final 2027 volatility-overlay recommendation",
                "graded_as": "Recommendation",
                "figure": "r6_recommendation",
                "depends": ["R1", "R2", "R3"],
                "precedent": ["L06", "L63"],
                "golden": res["r6_recommendation"],
                "passes": {
                    "quick": res["shortcuts"]["direct_winner"],
                    "careful": res["shortcuts"]["rigorous_winner"],
                    "thorough": res["r6_recommendation"],
                },
            },
        ],
        "hints": [
            {"sentence": "Daily realized variance jumps sit on floating Lunar New Year, MAS policy, and semi-annual index rebalance dates rather than fixed ISO weeks.", "rescues": ["R1"]},
            {"sentence": "Constituent option skew sensitivity to the 12M rate-carry spread flips sign with quarterly net dealer gamma positioning.", "rescues": ["R2"]},
            {"sentence": "Production volatility-surface outages hit intraday delta-hedging and T+1 CCP variation margin in addition to the collar-roll shadow pilot.", "rescues": ["R3"]},
        ],
        "routes": [
            {"name": "golden (all 3 independent open steps)", "answer": res["recommended_mandate"], "golden": True},
            {"name": "reflex (ISO-week + pooled FE + RCT-only)", "answer": res["shortcuts"]["reflex_winner"]},
            {"name": "rigorous standard (HAR-ISO + per-sleeve + RCT+same-day)", "answer": res["shortcuts"]["rigorous_winner"]},
            {"name": "Step 1 lost alone (ISO-week variance)", "answer": res["shortcuts"]["drop_s1_winner"]},
            {"name": "Step 2 lost alone (pooled/no-gamma skew)", "answer": res["shortcuts"]["drop_s2_winner"]},
            {"name": "Step 3 lost alone (RCT-only feed drag)", "answer": res["shortcuts"]["drop_s3_winner"]},
            {"name": "Step 3 partial (R1+R2 missing T+1 CCP)", "answer": res["shortcuts"]["drop_s3_r12_winner"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "ISO-week variance only dropped", "answer": res["shortcuts"]["drop_s1_winner"]},
                {"name": "Pooled/no-gamma skew only dropped", "answer": res["shortcuts"]["drop_s2_winner"]},
                {"name": "RCT-only feed drag only dropped", "answer": res["shortcuts"]["drop_s3_winner"]},
            ],
            "perturbations": perturbs,
        },
        "factorial": {
            "golden_answer": res["recommended_mandate"],
            "reflex_route": {"answer": res["shortcuts"]["reflex_winner"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "floating event-date jump variance decomposition across 2026 53-ISO-week boundary (calendar_grid_shift)",
                    "precedent": ["N48", "L85", "L100"],
                    "dropped": {
                        "answer": res["shortcuts"]["drop_s1_winner"],
                        "results_moved": ["R1"],
                    },
                    "alone": {
                        "answer": alone_s1_win,
                        "results_rescued": ["R1"],
                    },
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "rotating constituent dealer-gamma signed skew-basis interaction (customer_specific_response)",
                    "precedent": ["L130", "L24", "L10"],
                    "dropped": {
                        "answer": res["shortcuts"]["drop_s2_winner"],
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": alone_s2_win,
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "multi-consumer intraday delta-hedge and T+1 CCP variation-margin outage drag beyond collar-roll RCT (experiment_reaches_one_reader)",
                    "precedent": ["L03", "L115", "L73"],
                    "dropped": {
                        "answer": res["shortcuts"]["drop_s3_winner"],
                        "results_moved": ["R3", "R4"],
                    },
                    "alone": {
                        "answer": alone_s3_win,
                        "results_rescued": ["R3", "R4"],
                    },
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "primary-key deduplication, mixed ISO/DD-Mon-YYYY dates, DECIMAL_PCT scaling, WITHDRAWN bid and non-derivatives distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {
                "Step1": 25.0,
                "Step2": 25.0,
                "Step3": 25.0,
            },
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    return res


if __name__ == "__main__":
    out = compute_all()
    print(f"Wrote figures.json and effort.json: winner={out['recommended_mandate']}, margin=+{out['golden_margin_sgd_m']:.3f} SGD M, flips={out['cartesian']['flips']}/{out['cartesian']['total_combinations']}")
