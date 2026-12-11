#!/usr/bin/env python3
"""Generate ag_task12/generator/figures.json and ag_task12/generator/effort.json strictly from blind target/."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _r(val, nd=4):
    return round(float(val), nd)


def compute_all(target_dir=None):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    res = analysis.solve_all(target_dir, dedup=True)
    raw_res = analysis.solve_all(target_dir, dedup=False)

    data = res["data"]
    sched = data["schedule"]
    ctrl = data["controls"]
    ctrl_raw = raw_res["data"]["controls"]
    ranked = res["ranked"]
    qualifying = res["qualifying"]
    qual_set = set(qualifying)
    retained = [r for r in ranked if r not in qual_set]

    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]

    regions_out = {}
    for rk_i, rc in enumerate(ranked, start=1):
        m = sched[rc]
        s1 = float(g1[rc])
        s2 = float(g2[rc])
        s3 = float(g3[rc])
        c1 = m["w1_flow_m"] * (s1 / 100.0)
        c2 = m["w2_plan_m"] * ((s2 - m["dca_bench_pct"]) / 100.0)
        c3 = m["w3_enf_m"] * (s3 / 100.0)
        sur = c1 + c2 - c3
        conv = rc in qual_set

        regions_out[rc] = {
            "rank": rk_i,
            "mandate_id": m["mandate_id"],
            "region_code": rc,
            "jurisdiction_name": m["jurisdiction_name"],
            "tribunal_name": m["tribunal_name"],
            "w1_flow_m": _r(m["w1_flow_m"], 1),
            "w2_plan_m": _r(m["w2_plan_m"], 1),
            "dca_bench_pct": _r(m["dca_bench_pct"], 2),
            "w3_enf_m": _r(m["w3_enf_m"], 1),
            "s1_lift_pp": _r(s1, 4),
            "s1_band": res["s1_bands"][rc],
            "s2_yield_pct": _r(s2, 4),
            "s2_band": res["s2_bands"][rc],
            "s3_cost_pct": _r(s3, 4),
            "s3_band": res["s3_bands"][rc],
            "comp1_restruct_eur_m": _r(c1, 4),
            "comp2_plan_eur_m": _r(c2, 4),
            "comp3_enf_eur_m": _r(c3, 4),
            "net_surplus_eur_m": _r(sur, 4),
            "margin_vs_hurdle_eur_m": _r(sur - analysis.HURDLE_EUR_M, 4),
            "conversion_call": "CONVERT_IN_HOUSE" if conv else "RETAIN_EXTERNAL_DCA",
            "hist_raw_s1_lift_pp": _r(res["r1"]["direct"][rc], 2),
            "hist_aipw_s1_lift_pp": _r(res["r1"]["rigorous"][rc], 2),
            "hist_raw_s2_yield_pct": _r(res["r2"]["direct"][rc], 2),
            "hist_zero_break_s2_yield_pct": _r(res["r2"]["rigorous"][rc], 2),
            "hist_raw_s3_cost_pct": _r(res["r3"]["direct"][rc], 2),
            "hist_pooled_glm_s3_cost_pct": _r(res["r3"]["rigorous"][rc], 2),
            "reform_date": ctrl["reform_dates"][rc],
        }

    def _v_entry(step_label, name, s1m, s2m, s3m):
        sur = analysis._combine(sched, s1m, s2m, s3m)
        qs = analysis._qualifying_set(sur)
        clr = min(abs(sur[r] - analysis.HURDLE_EUR_M) for r in analysis.REGIONS)
        return {
            "step": step_label,
            "name": name,
            "qualifying": qs,
            "count": len(qs),
            "min_clearance_eur_m": _r(clr, 3),
            "s1": {r: _r(s1m[r], 2) for r in analysis.REGIONS},
            "s2": {r: _r(s2m[r], 2) for r in analysis.REGIONS},
            "s3": {r: _r(s3m[r], 2) for r in analysis.REGIONS},
            "surplus": {r: _r(sur[r], 3) for r in analysis.REGIONS},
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
        res["r1"]["variants"]["V_S1_weibull_tv"],
        res["r2"]["variants"]["V_S2_isotonic_pava"],
        res["r3"]["variants"]["V_S3_uniform_2025Q4"],
    )

    fam_surs = [v["surplus"] for v in variants_out.values()]
    fam_spread = {r: _r(max(abs(fs[r] - res["gold_surplus"][r]) for fs in fam_surs), 4) for r in analysis.REGIONS}
    min_clr = min(abs(res["gold_surplus"][r] - analysis.HURDLE_EUR_M) for r in analysis.REGIONS)
    min_clr_ratio = min(abs(res["gold_surplus"][r] - analysis.HURDLE_EUR_M) / max(1e-9, fam_spread[r]) for r in analysis.REGIONS)

    routes_out = {}
    for rk_name, rv in res["routes"].items():
        routes_out[rk_name] = {
            "qualifying": rv["qualifying"],
            "count": rv["count"],
            "s1": {r: _r(rv["s1"][r], 2) for r in analysis.REGIONS},
            "s2": {r: _r(rv["s2"][r], 2) for r in analysis.REGIONS},
            "s3": {r: _r(rv["s3"][r], 2) for r in analysis.REGIONS},
            "surplus": {r: _r(rv["surplus"][r], 3) for r in analysis.REGIONS},
        }

    lattice_out = {}
    for k, smap in res["lattice"].items():
        qs = analysis._qualifying_set(smap)
        lattice_out[k] = {
            "qualifying": qs,
            "count": len(qs),
            "surplus": {r: _r(smap[r], 3) for r in analysis.REGIONS},
        }

    r1_controls = {
        "clean_workouts": ctrl["s1_clean_rows"],
        "clean_dockets_approved": ctrl["s1_dockets_approved"],
        "drafts_dropped": ctrl["drafts_dropped"],
        "active_regions": ctrl["active_regions"],
        "active_plans_dec26": ctrl["s2_active_dec26"],
        "target_2027_cases": ctrl["s3_target_cases"],
    }
    r1_quick = {
        "clean_workouts": ctrl_raw["s1_clean_rows"],
        "clean_dockets_approved": ctrl["s1_dockets_approved"] + ctrl["s1_dockets_nonapproved"],
        "drafts_dropped": 0,
        "active_regions": ctrl["active_regions"],
        "active_plans_dec26": ctrl["s2_active_dec26"],
        "target_2027_cases": ctrl["s3_target_cases"],
    }

    figures = {
        "task": "ag_task12",
        "architecture": "v5",
        "seed": core.SEED,
        "organization": "Valois Credit Recouvrement SAS",
        "country": "France",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "hurdle_eur_m": analysis.HURDLE_EUR_M,
        "cap_regions": analysis.CAP_REGIONS,
        "call_count": len(qualifying),
        "call_qualifying": qualifying,
        "call_qualifying_ranked": [r for r in ranked if r in qual_set],
        "call_retained": retained,
        "ranked_regions": ranked,
        "total_converted_surplus_eur_m": _r(sum(res["gold_surplus"][r] for r in qualifying), 3),
        "min_hurdle_clearance_eur_m": _r(min_clr, 3),
        "min_clearance_over_spread": _r(min_clr_ratio, 2),
        "family_spread_eur_m": fam_spread,
        "cartesian": {
            "total_combos": res["cart_n"],
            "flips": res["cart_flips"],
            "min_clearance_eur_m": _r(res["cart_min_clearance"], 3),
        },
        "controls": ctrl,
        "r1_controls": r1_controls,
        "regions": regions_out,
        "step1_lift_pp": {r: _r(g1[r], 2) for r in analysis.REGIONS},
        "step2_yield_pct": {r: _r(g2[r], 2) for r in analysis.REGIONS},
        "step3_cost_pct": {r: _r(g3[r], 2) for r in analysis.REGIONS},
        "step_bands": {
            "S1": res["s1_bands"],
            "S2": res["s2_bands"],
            "S3": res["s3_bands"],
        },
        "fitted_params": res["fitted_params"],
        "falsification": {
            "f1": {k: _r(v, 3) for k, v in res["falsification"]["f1"].items()},
            "f2": {k: _r(v, 3) for k, v in res["falsification"]["f2"].items()},
            "f3": {k: _r(v, 3) for k, v in res["falsification"]["f3"].items()},
            "f3_all3": {k: _r(v, 3) for k, v in res["falsification"]["f3_all3"].items()},
            "composite": {k: _r(v, 2) for k, v in res["falsification"]["composite"].items()},
            "composite_all3": {k: _r(v, 2) for k, v in res["falsification"]["composite_all3"].items()},
        },
        "composite_falsification_golden": 1.00,
        "routes": routes_out,
        "lattice": lattice_out,
        "variants": variants_out,
        "perturbations": {
            k: {
                "qualifying": v["qualifying"],
                "count": v["count"],
                "flipped": v["flipped"],
                "min_clearance_m": _r(v["min_clearance_m"], 3),
            }
            for k, v in res["perturbations"].items()
        },
        "n_flips_perturbations": sum(1 for v in res["perturbations"].values() if v["flipped"]),
        "dedup_neutral_qualifying": raw_res["qualifying"],
        "unit_constants": {
            "hurdle_eur_m": 1.80,
            "cap_regions": 3,
            "pct_scale": 100,
            "eur_per_k": 1000,
            "s1_horizon_months": 24.0,
            "days_per_month": round(analysis.DAYS_PER_MONTH, 6),
            "s1_bin_width_m": 1.0,
            "s1_f1_lo_m": 2.0,
            "s1_f1_hi_m": 18.0,
            "s2_age_bins": [[0, 12], [12, 24], [24, 36], [36, 60]],
            "s3_f3_train_max_yr": 2025,
            "s3_f3_test_yr": 2026,
            "s3_inv_prin_scale": 85.0,
        },
    }

    golden_family = [
        {"name": vn, "answer": vv["qualifying"]}
        for vn, vv in variants_out.items()
    ]
    shortcuts = [
        {"name": nm, "answer": routes_out[nm]["qualifying"]}
        for nm in (
            "direct", "rigorous", "cutoff", "cutoff_s1_only", "cutoff_s2_only", "cutoff_s3_only",
            "generous", "hedge", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3",
        )
    ]
    perturb_list = [
        {"name": k, "answer": v["qualifying"]}
        for k, v in figures["perturbations"].items()
    ]

    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 60.0,
            "S2": 60.0,
            "S3": 60.0,
            "S1+S2": 35.0,
            "S1+S3": 35.0,
            "S2+S3": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "cutoff": 10.0,
            "generous": 10.0,
            "hedge": 10.0,
        },
        "steps": {
            "step1": {"title": "2027 Consensual Restructuring Recovery Lift (pp)", "hard": True, "share": 25.0},
            "step2": {"title": "2027 Active Payment-Plan Realizable Collection Yield (%)", "hard": True, "share": 25.0},
            "step3": {"title": "2027 Direct Judicial & Bailiff Enforcement Cost Rate (%)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Clean reconciled operational archives and binding 2027 mandate schedule controls",
                "graded_as": "Step-by-Step",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw workout, docket, origination, payment, enforcement, and schedule files",
                "golden": r1_controls,
                "bands": {k: [v * 0.9999, v * 1.0001] for k, v in r1_controls.items()},
                "partly_share": 0.5,
                "passes": {
                    "quick": r1_quick,
                    "careful": r1_controls,
                    "thorough": r1_controls,
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 regional consensual restructuring 24-month recovery lift (pp)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "step1",
                "figure": "step1_lift_pp",
                "depends": ["R1"],
                "independent": "sme_workout_outcomes_2021_2026.csv and restructuring_committee_dockets_2021_2026.csv",
                "golden": figures["step1_lift_pp"],
                "bands": res["s1_bands"],
                "partly_share": 0.5,
                "precedent": ["L23", "L14", "L121"],
                "passes": {
                    "quick": routes_out["direct"]["s1"],
                    "careful": routes_out["rigorous"]["s1"],
                    "thorough": figures["step1_lift_pp"],
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 active payment-plan book gross realizable collection yield (%)",
                "graded_as": "Step 2 (Ask 2)",
                "step": "step2",
                "figure": "step2_yield_pct",
                "depends": [],
                "independent": "active_arrangement_payments_2024_2026.csv and arrangement_origination_register_2021_2026.csv",
                "golden": figures["step2_yield_pct"],
                "bands": res["s2_bands"],
                "partly_share": 0.5,
                "precedent": ["L03", "L70", "L14", "L21", "L97"],
                "passes": {
                    "quick": routes_out["direct"]["s2"],
                    "careful": routes_out["rigorous"]["s2"],
                    "thorough": figures["step2_yield_pct"],
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 direct judicial & bailiff enforcement cost rate (%)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "step3",
                "figure": "step3_cost_pct",
                "depends": [],
                "independent": "judicial_enforcement_costs_2021_2026.csv, regional_court_registry_log_2021_2026.csv, and target_2027_enforcement_roster.csv",
                "golden": figures["step3_cost_pct"],
                "bands": res["s3_bands"],
                "partly_share": 0.5,
                "precedent": ["L28", "L93", "L10", "L100", "L120"],
                "passes": {
                    "quick": routes_out["direct"]["s3"],
                    "careful": routes_out["rigorous"]["s3"],
                    "thorough": figures["step3_cost_pct"],
                },
            },
            {
                "id": "R5",
                "name": "Native-unit out-of-time falsification diagnostics F1-F3 (composite error ratio)",
                "graded_as": "Step-by-Step",
                "figure": "composite_falsification_golden",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": 1.00,
                "band": [0.0, 1.80],
                "precedent": ["L28"],
                "passes": {
                    "quick": figures["falsification"]["composite"]["direct"],
                    "careful": figures["falsification"]["composite"]["rigorous"],
                    "thorough": 1.00,
                },
            },
            {
                "id": "R6",
                "name": "Final 2027 regional SME mandate conversion call (3 qualifying portfolios)",
                "graded_as": "Recommendation",
                "figure": "call_qualifying",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": qualifying,
                "precedent": ["L11"],
                "passes": {
                    "quick": routes_out["direct"]["qualifying"],
                    "careful": routes_out["rigorous"]["qualifying"],
                    "thorough": qualifying,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Accounts enter consensual restructuring only if they survive in default until regional committee approval, so static ever-restructured comparisons absorb opposite-signed early self-cures and early write-offs into immortal pre-approval time.",
                "rescues": ["R2"],
            },
            {
                "sentence": "The live 2024-2026 active payment-plan tape retains only December 2026 survivors, so 2027 cash yield requires modeling age- and tier-specific breakage hazards from unmatured originations in the permanent origination register excluding naturally matured plans.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Late-2025 regional commercial-court tariff reforms moved filing-date enforcement costs sharply in opposite directions across jurisdictions while right-censoring of slow contested cases and carryover closures conceal the shift on pooled averages.",
                "rescues": ["R4"],
            },
        ],
        "routes": [{"name": "golden", "answer": qualifying, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "set",
            "golden_answer": qualifying,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturb_list,
        },
        "factorial": {
            "golden_answer": qualifying,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["qualifying"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "time-varying cause-specific hazard modeling of restructuring approval timing (immortal_time_exposure)",
                    "precedent": ["L23", "L14", "L121"],
                    "dropped": {"answer": lattice_out["S1"]["qualifying"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["qualifying"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "unmatured current-status breakage survival modeling against permanent origination register (survivor_selected_sample)",
                    "precedent": ["L14", "L21", "L97"],
                    "dropped": {"answer": lattice_out["S2"]["qualifying"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["qualifying"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "filing-date post-reform case-type-stratified enforcement cost modeling under right-censoring (old_basis_restated_to_target)",
                    "precedent": ["L10", "L100", "L120"],
                    "dropped": {"answer": lattice_out["S3"]["qualifying"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["qualifying"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "extract deduplication, legacy VCR-R1..R6 crosswalk mapping, DRAFT_2026 and distractor exclusion",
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
        f"Wrote figures.json and effort.json: qualifying={qualifying} (count={len(qualifying)}), "
        f"min_clearance=EUR {min_clr:.3f}M ({min_clr_ratio:.2f}x spread), "
        f"cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}"
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
