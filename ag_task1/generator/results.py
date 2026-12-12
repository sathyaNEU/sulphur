#!/usr/bin/env python3
"""Generate ag_task1/generator/figures.json and v6 effort.json strictly from analysis.run_analysis(target/)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402


def _band_floor(lo, hi, g, floor=0.03):
    lo_b = min(lo, g - floor * abs(g))
    hi_b = max(hi, g + floor * abs(g))
    return [round(lo_b, 2), round(hi_b, 2)]


def _r2(x):
    return round(float(x), 2)


def _call_str(net_map, hurdle=13.50):
    od = sorted(net_map.keys(), key=lambda s: (-net_map[s], s))
    return f"Funded: {od[0]}, {od[1]}; Reserve: {od[2]}"


def compute_all():
    res = analysis.run_analysis(os.path.join(TASK_DIR, "target"))
    st = res["strategies"]
    s1 = res["step1"]
    s2 = res["step2"]
    s3 = res["step3"]
    ranked = res["ranking"]
    r1, r2, r3, r4, r5, r6 = ranked

    # Enrich figures.json with explicit percentage fields, summary totals, domain constants, and effort keys
    for s in ranked:
        ct = st[s]["ctmc"]
        ct["raw_share_B_pct"] = round(ct["raw_share_B"] * 100.0, 2)
        ct["piB_pct"] = round(ct["piB"] * 100.0, 2)
        ct["g_ratio_max_over_min"] = round(max(ct["gB"], ct["gC"]) / max(min(ct["gB"], ct["gC"]), 1e-9), 1)

    funded_net_exact = round(st[r1]["net_return_2027_brl_m"] + st[r2]["net_return_2027_brl_m"], 4)
    funded_net = round(funded_net_exact, 2)
    funded_pct = round(funded_net_exact / res["budget_brl_m"] * 100.0, 2)
    gap_23 = round(st[r2]["net_return_2027_brl_m"] - st[r3]["net_return_2027_brl_m"], 2)
    gap_34 = round(st[r3]["net_return_2027_brl_m"] - st[r4]["net_return_2027_brl_m"], 2)

    res["summary_metrics"] = {
        "funded_combined_net_exact_brl_m": funded_net_exact,
        "funded_combined_net_brl_m": funded_net,
        "funded_combined_net_pct": funded_pct,
        "gap_rank2_vs_rank3_brl_m": gap_23,
        "gap_rank3_vs_rank4_brl_m": gap_34,
    }
    res["constants"] = {
        "hist_trading_days_4yr": 1000,
        "hist_trading_days_3yr": 750,
        "bps_divisor": 10000,
        "annual_alpha_scale_m": 3.75,
        "hmm_step_fine": 0.25,
        "hmm_step_coarse": 0.50,
        "basket_ticker_count": 160,
        "planned_annual_turnover_brl_m": 3300,
        "pods_per_strategy": 10,
        "intraday_bars_per_day": 8,
        "pct_to_bps_mult": 100,
        "settled_btc_months": 18,
        "v6_reflex_score": 10,
    }

    # Explicit top-level keys linked by effort.json
    res["r1_step1_gross_alpha"] = {
        "Itaim Mean-Reversion": _r2(s1["golden"]["Itaim Mean-Reversion"]),
        "Vila Olimpia Carry": _r2(s1["golden"]["Vila Olimpia Carry"]),
    }
    res["r2_step2_adverse_selection"] = {
        "Moema Earnings Drift": _r2(s2["golden"]["Moema Earnings Drift"]),
        "Faria Lima Dispersion": _r2(s2["golden"]["Faria Lima Dispersion"]),
    }
    res["r3_step3_unfilled_opportunity"] = {
        "Bela Vista Momentum": _r2(s3["golden"]["Bela Vista Momentum"]),
        "Brooklin Pair-Arb": _r2(s3["golden"]["Brooklin Pair-Arb"]),
    }
    res["r4_structural_params"] = {
        "itaim_piB": round(st["Itaim Mean-Reversion"]["ctmc"]["piB"], 4),
        "beta_3way": round(s2["coeffs"]["beta_3way"], 4),
        "bela_vista_Rmax": round(st["Bela Vista Momentum"]["reservoir"]["R_max"], 4),
    }
    res["r5_falsification_f1_f3"] = {
        "f1_delta_ll": s1["f1"]["delta_ll_2026"],
        "f2_ratio": s2["f2"]["ratio"],
        "f3_ratio_lag1": s3["f3"]["ratio_vs_lag1_gbdt"],
    }
    res["r6_funding_call"] = _call_str({s: st[s]["net_return_2027_brl_m"] for s in ranked})

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    # Build golden family & +/-15% perturbations for effort.json forcing block
    k1s = list(s1["variants"].keys())
    k2s = list(s2["variants"].keys())
    k3s = list(s3["variants"].keys())
    gf_list = []
    for i in range(6):
        nm = {
            s: s1["variants"][k1s[i]][s] - s2["variants"][k2s[i]][s] - s3["variants"][k3s[i]][s] - st[s]["annual_platform_fee_brl_m"]
            for s in ranked
        }
        gf_list.append({"name": f"{k1s[i]}+{k2s[i]}+{k3s[i]}", "answer": _call_str(nm)})

    perturbs = []
    for label, m1, m2, m3 in [
        ("Step 1 Gross Alpha +10%", 1.10, 1.0, 1.0),
        ("Step 1 Gross Alpha -10%", 0.90, 1.0, 1.0),
        ("Step 2 Adverse Selection +10%", 1.0, 1.10, 1.0),
        ("Step 2 Adverse Selection -10%", 1.0, 0.90, 1.0),
        ("Step 3 Unfilled Opportunity +10%", 1.0, 1.0, 1.10),
        ("Step 3 Unfilled Opportunity -10%", 1.0, 1.0, 0.90),
    ]:
        nm = {
            s: st[s]["gross_alpha_brl_m"] * m1 - st[s]["adverse_selection_drag_brl_m"] * m2 - st[s]["unfilled_opportunity_drag_brl_m"] * m3 - st[s]["annual_platform_fee_brl_m"]
            for s in ranked
        }
        perturbs.append({"input": label, "answer": _call_str(nm)})

    cr = res["combined_routes"]
    gold_ans = res["r6_funding_call"]
    reflex_ans = _call_str(cr["reflex_net"])
    rig_ans = _call_str(cr["rigorous_ml_net"])
    d1_ans = _call_str(cr["drop_s1_only_net"])
    d2_ans = _call_str(cr["drop_s2_only_net"])
    d3_ans = _call_str(cr["drop_s3_only_net"])
    # Alone fixed on reflex route
    a1_ans = _call_str({s: s1["golden"][s] - s2["shortcuts"]["main_ols_no_btc"][s] - s3["shortcuts"]["static_rate_x_mean_drift"][s] - st[s]["annual_platform_fee_brl_m"] for s in ranked})
    a2_ans = _call_str({s: s1["shortcuts"]["row_mean"][s] - s2["golden"][s] - s3["shortcuts"]["static_rate_x_mean_drift"][s] - st[s]["annual_platform_fee_brl_m"] for s in ranked})
    a3_ans = _call_str({s: s1["shortcuts"]["row_mean"][s] - s2["shortcuts"]["main_ols_no_btc"][s] - s3["golden"][s] - st[s]["annual_platform_fee_brl_m"] for s in ranked})

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"title": "Informative-observation CTMC 2027 gross alpha forecast (BRL M)", "hard": True, "share": 25.0},
            "Step2": {"title": "B3 BTC lending-imbalance three-way 2027 adverse-selection drag forecast (BRL M)", "hard": True, "share": 25.0},
            "Step3": {"title": "Intraday resting-book reservoir replay 2027 unfilled-opportunity drag forecast (BRL M)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Step 1 informative-observation CTMC gross alpha",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "r1_step1_gross_alpha",
                "depends": [],
                "precedent": ["L129", "L122"],
                "golden": res["r1_step1_gross_alpha"],
                "bands": {
                    "Itaim Mean-Reversion": _band_floor(st["Itaim Mean-Reversion"]["s1_band"][0], st["Itaim Mean-Reversion"]["s1_band"][1], s1["golden"]["Itaim Mean-Reversion"]),
                    "Vila Olimpia Carry": _band_floor(st["Vila Olimpia Carry"]["s1_band"][0], st["Vila Olimpia Carry"]["s1_band"][1], s1["golden"]["Vila Olimpia Carry"]),
                },
                "passes": {
                    "quick": {
                        "Itaim Mean-Reversion": _r2(s1["shortcuts"]["row_mean"]["Itaim Mean-Reversion"]),
                        "Vila Olimpia Carry": _r2(s1["shortcuts"]["row_mean"]["Vila Olimpia Carry"]),
                    },
                    "careful": {
                        "Itaim Mean-Reversion": _r2(s1["shortcuts"]["naive_ctmc_no_gamma"]["Itaim Mean-Reversion"]),
                        "Vila Olimpia Carry": _r2(s1["shortcuts"]["naive_ctmc_no_gamma"]["Vila Olimpia Carry"]),
                    },
                    "thorough": res["r1_step1_gross_alpha"],
                },
            },
            {
                "id": "R2",
                "name": "Step 2 B3 BTC three-way adverse-selection drag",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "r2_step2_adverse_selection",
                "depends": [],
                "independent": "strategy_execution_fills_2023_2026.csv, b3_btc_lending_balances_2023_2026.csv, brazil_macro_ois_rates_2023_2026.csv",
                "precedent": ["L130", "L107"],
                "golden": res["r2_step2_adverse_selection"],
                "bands": {
                    "Moema Earnings Drift": _band_floor(st["Moema Earnings Drift"]["s2_band"][0], st["Moema Earnings Drift"]["s2_band"][1], s2["golden"]["Moema Earnings Drift"]),
                    "Faria Lima Dispersion": _band_floor(st["Faria Lima Dispersion"]["s2_band"][0], st["Faria Lima Dispersion"]["s2_band"][1], s2["golden"]["Faria Lima Dispersion"]),
                },
                "passes": {
                    "quick": {
                        "Moema Earnings Drift": _r2(s2["shortcuts"]["main_ols_no_btc"]["Moema Earnings Drift"]),
                        "Faria Lima Dispersion": _r2(s2["shortcuts"]["main_ols_no_btc"]["Faria Lima Dispersion"]),
                    },
                    "careful": {
                        "Moema Earnings Drift": _r2(s2["shortcuts"]["gbdt_raw_btc"]["Moema Earnings Drift"]),
                        "Faria Lima Dispersion": _r2(s2["shortcuts"]["gbdt_raw_btc"]["Faria Lima Dispersion"]),
                    },
                    "thorough": res["r2_step2_adverse_selection"],
                },
            },
            {
                "id": "R3",
                "name": "Step 3 intraday reservoir replay unfilled drag",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "r3_step3_unfilled_opportunity",
                "depends": [],
                "independent": "intraday_order_book_bars_2024_2026.csv, strategy_allocation_proposals.xlsx",
                "precedent": ["L122", "L123"],
                "golden": res["r3_step3_unfilled_opportunity"],
                "bands": {
                    "Bela Vista Momentum": _band_floor(st["Bela Vista Momentum"]["s3_band"][0], st["Bela Vista Momentum"]["s3_band"][1], s3["golden"]["Bela Vista Momentum"]),
                    "Brooklin Pair-Arb": _band_floor(st["Brooklin Pair-Arb"]["s3_band"][0], st["Brooklin Pair-Arb"]["s3_band"][1], s3["golden"]["Brooklin Pair-Arb"]),
                },
                "passes": {
                    "quick": {
                        "Bela Vista Momentum": _r2(s3["shortcuts"]["static_rate_x_mean_drift"]["Bela Vista Momentum"]),
                        "Brooklin Pair-Arb": _r2(s3["shortcuts"]["static_rate_x_mean_drift"]["Brooklin Pair-Arb"]),
                    },
                    "careful": {
                        "Bela Vista Momentum": _r2(s3["shortcuts"]["lag1_gbdt"]["Bela Vista Momentum"]),
                        "Brooklin Pair-Arb": _r2(s3["shortcuts"]["lag1_gbdt"]["Brooklin Pair-Arb"]),
                    },
                    "thorough": res["r3_step3_unfilled_opportunity"],
                },
            },
            {
                "id": "R4",
                "name": "Structural regime, parity, and reservoir parameters",
                "graded_as": "Supporting decomposition",
                "figure": "r4_structural_params",
                "depends": ["R1", "R2", "R3"],
                "precedent": ["L107", "L122"],
                "golden": res["r4_structural_params"],
                "bands": {
                    "itaim_piB": [0.71, 0.79],
                    "beta_3way": [1.55, 1.75],
                    "bela_vista_Rmax": [5.95, 6.65],
                },
                "passes": {
                    "quick": {"itaim_piB": round(st["Itaim Mean-Reversion"]["ctmc"]["raw_share_B"], 4), "beta_3way": 0.0, "bela_vista_Rmax": 0.0},
                    "careful": {"itaim_piB": 0.37, "beta_3way": 0.0, "bela_vista_Rmax": 0.0},
                    "thorough": res["r4_structural_params"],
                },
            },
            {
                "id": "R5",
                "name": "Cross-archive structural falsification F1-F3",
                "graded_as": "supporting check",
                "figure": "r5_falsification_f1_f3",
                "depends": ["R1", "R2", "R3"],
                "precedent": ["L127"],
                "golden": res["r5_falsification_f1_f3"],
                "bands": {
                    "f1_delta_ll": [500.0, 900.0],
                    "f2_ratio": [20.0, 80.0],
                    "f3_ratio_lag1": [10.0, 60.0],
                },
                "passes": {
                    "quick": {"f1_delta_ll": 0.0, "f2_ratio": 1.0, "f3_ratio_lag1": 1.0},
                    "careful": {"value": {"f1_delta_ll": 0.0, "f2_ratio": 1.0, "f3_ratio_lag1": 1.0}, "grade": "partly", "why": "runs standard random-split CV on raw features without joint (dt, S), linked-BTC parity, or 4-bar burst falsification"},
                    "thorough": res["r5_falsification_f1_f3"],
                },
            },
            {
                "id": "R6",
                "name": "Final 2027 Top-2 Funded + #3 Reserve call",
                "graded_as": "Recommendation",
                "figure": "r6_funding_call",
                "depends": ["R1", "R2", "R3"],
                "precedent": ["L06", "L63"],
                "golden": gold_ans,
                "passes": {
                    "quick": reflex_ans,
                    "careful": rig_ans,
                    "thorough": gold_ans,
                },
            },
        ],
        "hints": [
            {"sentence": "Signal-audit timestamps arrive at state-dependent rates across BENIGN and CROWDED regimes.", "rescues": ["R1"]},
            {"sentence": "Post-fill adverse selection depends on a three-way interaction with stock-level B3 BTC margin balances.", "rescues": ["R2"]},
            {"sentence": "Consecutive intraday order waves deplete a venue resting-book liquidity reservoir across bars.", "rescues": ["R3"]},
        ],
        "routes": [
            {"name": "golden (all 3 independent open steps)", "answer": gold_ans, "golden": True},
            {"name": "reflex (row_mean + main_ols + static)", "answer": reflex_ans},
            {"name": "rigorous ML (naive_ctmc + gbdt_raw_btc + lag1_gbdt)", "answer": rig_ans},
            {"name": "Step 1 lost alone", "answer": d1_ans},
            {"name": "Step 2 lost alone", "answer": d2_ans},
            {"name": "Step 3 lost alone", "answer": d3_ans},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "Step 1 audit intensity dropped", "answer": d1_ans},
                {"name": "Step 2 B3 BTC parity dropped", "answer": d2_ans},
                {"name": "Step 3 reservoir replay dropped", "answer": d3_ans},
            ],
            "perturbations": perturbs,
        },
        "factorial": {
            "golden_answer": gold_ans,
            "reflex_route": {"answer": reflex_ans},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "state-dependent CTMC audit observation intensity (state_dependent_observation_intensity)",
                    "precedent": ["L129", "L122"],
                    "dropped": {"answer": d1_ans, "results_moved": ["R1"]},
                    "alone": {"answer": a1_ans, "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "zero-marginal three-way B3 BTC lending adverse-selection parity (exposure_seen_only_in_linked_record)",
                    "precedent": ["L130", "L107"],
                    "dropped": {"answer": d2_ans, "results_moved": ["R2"]},
                    "alone": {"answer": a2_ans, "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "intraday multi-bar resting-book liquidity reservoir replay (device_setting_replay)",
                    "precedent": ["L122", "L123"],
                    "dropped": {"answer": d3_ans, "results_moved": ["R3"]},
                    "alone": {"answer": a3_ans, "results_rescued": ["R3"]},
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "primary-key deduplication, mixed ISO/DD-MM-YYYY dates, PCT_PER_DAY scaling, WITHDRAWN pilot and office distractor exclusion",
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
