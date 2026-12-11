#!/usr/bin/env python3
"""Generate ag_task1/generator/figures.json and ag_task1/generator/effort.json strictly from blind target/."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _r(val, nd=4):
    return round(float(val), nd)


def compute_all(target_dir=None):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    res = analysis.solve_all(target_dir, dedup=True)
    raw_res = analysis.solve_all(target_dir, dedup=False)

    data = res["data"]
    plan = data["plan"]
    ctrl = data["controls"]
    ranked = res["ranked"]
    approved = res["approved"]
    app_set = set(approved)
    held = [sl for sl in ranked if sl not in app_set]

    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]

    sleeves_out = {}
    for rk_i, sl in enumerate(ranked, start=1):
        m = plan[sl]
        s1 = float(g1[sl])
        s2 = float(g2[sl])
        s3 = float(g3[sl])
        net = s1 - s2 - s3
        is_app = sl in app_set
        sleeves_out[sl] = {
            "rank": rk_i,
            "proposal_id": m["proposal_id"],
            "sleeve_id": sl,
            "sleeve_name": m["sleeve_name"],
            "pilot_aum_eur_m": _r(m["pilot_aum_eur_m"], 1),
            "target_aum_eur_m": _r(m["target_aum_eur_m"], 1),
            "turnover_2027": _r(m["turnover_2027"], 1),
            "target_short_gross_eur_m": _r(m["target_short_gross_eur_m"], 1),
            "hurdle_pct": _r(m["hurdle_pct"], 2),
            "s1_alpha_pct": _r(s1, 4),
            "s1_band": res["s1_bands"][sl],
            "s2_exec_pct": _r(s2, 4),
            "s2_band": res["s2_bands"][sl],
            "s3_borrow_pct": _r(s3, 4),
            "s3_band": res["s3_bands"][sl],
            "net_active_return_pct": _r(net, 4),
            "margin_vs_hurdle_pp": _r(net - analysis.HURDLE_NET_PCT, 4),
            "deployment_call": "APPROVE_LIVE_2027" if is_app else "HOLD_IN_RESEARCH",
            "hist_raw_s1_alpha_pct": _r(res["r1"]["direct"][sl], 2),
            "hist_wins_s1_alpha_pct": _r(res["r1"]["rigorous"][sl], 2),
            "hist_indep_dsr_s1_alpha_pct": _r(res["r1"]["ofs"][sl], 2),
            "hist_pilot_s2_exec_pct": _r(res["r2"]["direct"][sl], 2),
            "hist_ols_s2_exec_pct": _r(res["r2"]["rigorous"][sl], 2),
            "hist_liniv_s2_exec_pct": _r(res["r2"]["ofs"][sl], 2),
            "hist_pilot_s3_borrow_pct": _r(res["r3"]["direct"][sl], 2),
            "hist_invonly_s3_borrow_pct": _r(res["r3"]["rigorous"][sl], 2),
            "hist_flatrec_s3_borrow_pct": _r(res["r3"]["ofs"][sl], 2),
            "hist_linear_s3_borrow_pct": _r(res["r3"]["cutoff"][sl], 2),
        }

    def _v_entry(step_label, name, s1m, s2m, s3m):
        nm = analysis.combine_net(s1m, s2m, s3m)
        ap = analysis.approved_set(nm)
        clr = min(abs(nm[sl] - analysis.HURDLE_NET_PCT) for sl in analysis.SLEEVES)
        return {
            "step": step_label,
            "name": name,
            "approved": ap,
            "count": len(ap),
            "min_clearance_pp": _r(clr, 3),
            "s1": {sl: _r(s1m[sl], 2) for sl in analysis.SLEEVES},
            "s2": {sl: _r(s2m[sl], 2) for sl in analysis.SLEEVES},
            "s3": {sl: _r(s3m[sl], 2) for sl in analysis.SLEEVES},
            "net": {sl: _r(nm[sl], 3) for sl in analysis.SLEEVES},
        }

    variants_out = {}
    for vn, vm in res["r1"]["variants"].items():
        variants_out[vn] = _v_entry("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items():
        variants_out[vn] = _v_entry("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items():
        variants_out[vn] = _v_entry("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _v_entry(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_cv_cpcv10_5"],
        res["r2"]["variants"]["V_S2_gmm_subred"],
        res["r3"]["variants"]["V_S3_joint_profile_hinge"],
    )

    fam_nets = [v["net"] for v in variants_out.values()]
    fam_spread = {sl: _r(max(abs(fn[sl] - res["gold_net"][sl]) for fn in fam_nets), 4) for sl in analysis.SLEEVES}
    min_clr = min(abs(res["gold_net"][sl] - analysis.HURDLE_NET_PCT) for sl in analysis.SLEEVES)
    min_clr_ratio = min(abs(res["gold_net"][sl] - analysis.HURDLE_NET_PCT) / max(1e-9, fam_spread[sl]) for sl in analysis.SLEEVES)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "approved": rv["approved"],
            "count": rv["count"],
            "s1": {sl: _r(rv["s1"][sl], 2) for sl in analysis.SLEEVES},
            "s2": {sl: _r(rv["s2"][sl], 2) for sl in analysis.SLEEVES},
            "s3": {sl: _r(rv["s3"][sl], 2) for sl in analysis.SLEEVES},
            "net": {sl: _r(rv["net"][sl], 3) for sl in analysis.SLEEVES},
        }

    lattice_out = {}
    for k, nmap in res["lattice"].items():
        ap = analysis.approved_set(nmap)
        lattice_out[k] = {"approved": ap, "count": len(ap), "net": {sl: _r(nmap[sl], 3) for sl in analysis.SLEEVES}}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    def _comp(k):
        return _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)

    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")},
    }

    figures = {
        "task": "ag_task1",
        "architecture": "v2",
        "organization": "Nordhavn Systematic Capital A/S",
        "as_of": "2026-12-31",
        "hurdle_net_pct": analysis.HURDLE_NET_PCT,
        "target_aum_eur_m": analysis.TARGET_AUM_EUR_M,
        "ranked_sleeves": ranked,
        "call_approved": approved,
        "call_approved_ranked": [sl for sl in ranked if sl in app_set],
        "call_held": held,
        "dedup_neutral_approved": raw_res["approved"],
        "sleeves": sleeves_out,
        "step1_alpha_pct": {sl: _r(g1[sl], 2) for sl in analysis.SLEEVES},
        "step2_exec_pct": {sl: _r(g2[sl], 2) for sl in analysis.SLEEVES},
        "step3_borrow_pct": {sl: _r(g3[sl], 2) for sl in analysis.SLEEVES},
        "step3_port_avg_borrow_pct": _r(res["s3_port_gold"], 2),
        "step3_port_avg_band": res["s3_port_band"],
        "step_bands": {
            "S1": res["s1_bands"],
            "S2": res["s2_bands"],
            "S3": res["s3_bands"],
        },
        "family_spread_pp": fam_spread,
        "min_clearance_pp": _r(min_clr, 3),
        "min_hold_clearance_pp": _r(min(analysis.HURDLE_NET_PCT - res["gold_net"][sl] for sl in held), 3),
        "min_clearance_ratio": _r(min_clr_ratio, 2),
        "s3_kink_pct": 78.0,
        "s3_f3_thresh_pct": 75.0,
        "s1_boot_mbb3_n": 300,
        "s1_boot_seed_base": 17,
        "s1_nord_noise_share_pct": _r(100.0 * (1.0 - res["r1"]["params"]["NORD-MOM"]["shrinkage_B"]), 1),
        "over_s1_s2_mean": _r(0.5 * (f1["over"] / f1["golden"] + f2["over"] / f2["golden"]), 2),
        "controls": ctrl,
        "fitted_params": {
            "s1": {
                sl: {k: (_r(v, 4) if isinstance(v, float) else v) for k, v in p.items()}
                for sl, p in res["r1"]["params"].items()
            },
            "s2": res["r2"]["params"],
            "s3": res["r3"]["params"],
        },
        "falsification": falsification,
        "composite_falsification_golden": 1.00,
        "variants": variants_out,
        "routes": routes_out,
        "lattice": lattice_out,
        "cartesian": {
            "n_combos": res["cart_n"],
            "n_flips": res["cart_flips"],
            "min_margin_pp": _r(res["cart_min_margin"], 3),
        },
        "perturbations": res["perturbations"],
        "n_flips_perturbations": sum(1 for p in res["perturbations"] if not p["same_call"]),
    }

    # Build v6 effort.json
    golden_family = [
        {"name": vn, "answer": vv["approved"]}
        for vn, vv in variants_out.items()
    ]
    shortcuts = [
        {"name": k, "answer": routes_out[k]["approved"]}
        for k in ("direct", "rigorous", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3", "cutoff", "cutoff_indep_liniv", "generous", "hedge")
    ]
    perturb_list = [
        {"name": p["name"], "answer": p["answer"]}
        for p in res["perturbations"]
    ]

    r1_controls = {
        "active_sleeves": ctrl["active_sleeves"],
        "drafts_dropped": ctrl["drafts_dropped"],
        "s1_trial_rows": ctrl["s1_trial_rows"],
        "s2_clean_orders": ctrl["s2_clean_orders"],
        "s3_inv_clean": ctrl["s3_inv_clean"],
    }
    r1_quick = {
        "active_sleeves": ctrl["active_sleeves"] + ctrl["drafts_dropped"],
        "drafts_dropped": 0,
        "s1_trial_rows": ctrl["s1_trial_rows"],
        "s2_clean_orders": ctrl["s2_raw_orders"],
        "s3_inv_clean": ctrl["s3_inv_raw"],
    }
    figures["r1_controls"] = r1_controls

    effort = {
        "task": "ag_task1",
        "rubric": "v6",
        "steps": {
            "step1": {"name": "Selection-adjusted 2027 gross active return (%)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Causal EUR 250M 2027 execution and market-impact cost (%)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Post-footprint 2027 short-leg borrow and recall cost (%)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed research trial, parent execution, LP flow, and prime-broker archives",
                "graded_as": "Step-by-Step",
                "step": "prep",
                "figure": "r1_controls",
                "depends": [],
                "independent": "sleeve_deployment_plan_2027.xlsx and sleeve_code_crosswalk.csv",
                "golden": r1_controls,
                "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2",
                "name": "Selection-adjusted 2027 expected gross active return (%) per sleeve",
                "graded_as": "Step 1 (Ask 1)",
                "step": "step1",
                "figure": "step1_alpha_pct",
                "depends": [],
                "independent": "research_backtest_trials_2017_2026.csv and sleeve_champion_registry_2026.csv",
                "golden": figures["step1_alpha_pct"],
                "bands": res["s1_bands"],
                "partly_share": 0.5,
                "precedent": ["L13", "L14", "L39"],
                "passes": {
                    "quick": routes_out["direct"]["s1"],
                    "careful": routes_out["rigorous"]["s1"],
                    "thorough": figures["step1_alpha_pct"],
                },
            },
            {
                "id": "R3",
                "name": "Causal EUR 250M 2027 expected execution and market-impact cost (%) per sleeve",
                "graded_as": "Step 2 (Ask 2)",
                "step": "step2",
                "figure": "step2_exec_pct",
                "depends": [],
                "independent": "execution_parent_orders_2024_2026.csv, fund_capital_flows_2024_2026.csv, and sleeve_deployment_plan_2027.xlsx",
                "golden": figures["step2_exec_pct"],
                "bands": res["s2_bands"],
                "partly_share": 0.5,
                "precedent": ["L17", "L64", "L82"],
                "passes": {
                    "quick": routes_out["direct"]["s2"],
                    "careful": routes_out["rigorous"]["s2"],
                    "thorough": figures["step2_exec_pct"],
                },
            },
            {
                "id": "R4",
                "name": "Post-footprint 2027 expected short-leg borrow and recall cost (%) per sleeve",
                "graded_as": "Step 3 (Ask 3)",
                "step": "step3",
                "figure": "step3_borrow_pct",
                "depends": [],
                "independent": "prime_broker_borrow_invoices_2024_2026.csv, prime_broker_recall_notices_2024_2026.csv, stock_loan_availability_2026.csv, and target_short_baskets_2027.csv",
                "golden": figures["step3_borrow_pct"],
                "bands": res["s3_bands"],
                "partly_share": 0.5,
                "precedent": ["L21", "L03", "L118"],
                "passes": {
                    "quick": routes_out["direct"]["s3"],
                    "careful": routes_out["rigorous"]["s3"],
                    "thorough": figures["step3_borrow_pct"],
                },
            },
            {
                "id": "R5",
                "name": "Native-unit out-of-time falsification diagnostics F1-F3 (composite error ratio)",
                "graded_as": "Step-by-Step",
                "step": "val",
                "figure": "composite_falsification_golden",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": 1.00,
                "band": [0.0, 1.80],
                "precedent": ["L28"],
                "passes": {
                    "quick": falsification["composite"]["direct"],
                    "careful": falsification["composite"]["rigorous"],
                    "thorough": 1.00,
                },
            },
            {
                "id": "R6",
                "name": "2027 EUR 250M live-deployment approval set (3 Approve / 3 Hold)",
                "graded_as": "Recommendation",
                "step": "rec",
                "figure": "call_approved",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": approved,
                "precedent": ["L11"],
                "passes": {
                    "quick": routes_out["direct"]["approved"],
                    "careful": routes_out["rigorous"]["approved"],
                    "thorough": approved,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Each sleeve's champion was selected by maximizing 2017-2026 return across M_s correlated configurations, inflating low-correlation high-M grids like NORD-MOM while high-correlation grids like OREN-VAL keep genuine alpha.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Smart-router throttling on toxic liquidity days attenuates observational slippage regressions until instrumented with external LP capital flows and integrated concavely over skewed EUR 250M clips.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Deploying EUR 250M short books pushes crowded mid-cap shorts across the prime-broker specialness cliff where mandatory recalls censor ongoing borrow invoices and add forced buy-in losses.",
                "rescues": ["R4"],
            },
        ],
        "routes": [{"name": "golden", "answer": approved, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "set",
            "golden_answer": approved,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturb_list,
        },
        "factorial": {
            "golden_answer": approved,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["approved"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "covariance-aware post-selection alpha shrinkage across correlated backtest grids (scored_on_selection_data)",
                    "precedent": ["L13", "L14", "L39"],
                    "dropped": {"answer": lattice_out["S1"]["approved"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["approved"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "LP-flow-instrumented concave square-root market-impact scaling to EUR 250M (marginal_not_average)",
                    "precedent": ["L17", "L64", "L82"],
                    "dropped": {"answer": lattice_out["S2"]["approved"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["approved"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "post-footprint lendable-supply specialness crossing and recall buy-in censoring (response_at_crossing_point)",
                    "precedent": ["L21", "L03", "L118"],
                    "dropped": {"answer": lattice_out["S3"]["approved"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["approved"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "extract deduplication, mixed date parsing, legacy NSC-S1..S6 mapping, DRAFT_2026 and distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    print(
        f"Wrote figures.json and effort.json: approved={approved} ({len(approved)}/6), "
        f"min_clearance={min_clr:.3f}pp ({min_clr_ratio:.2f}x spread), "
        f"cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}"
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
