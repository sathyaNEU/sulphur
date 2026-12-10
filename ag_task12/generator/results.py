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
    props = data["proposals"]
    ctrl = data["controls"]
    ctrl_raw = raw_res["data"]["controls"]
    ranked = res["ranked"]
    winner = res["winner"]

    books_out = {}
    for rk_i, bk in enumerate(ranked, start=1):
        p = props[bk]
        s1 = float(res["s1_gold"][bk])
        s2 = float(res["s2_gold"][bk])
        s3 = float(res["s3_gold"][bk])
        ecl = s1 * (s2 / 100.0) * (s3 / 100.0)
        net = p["allocation_nzd_m"] * (p["pre_ecl_margin_pct"] - ecl) / 100.0
        # Raw historical observables
        bi = analysis.BOOK_IDX[bk]
        m1 = data["s1_data"]["book"] == bi
        m1_tk = m1 & (data["s1_data"]["accepted"] == 1)
        m2 = data["s2_data"]["book"] == bi
        m3 = data["s3_data"]["book"] == bi
        m3_nb = m3 & ((data["s3_data"]["event"] == 1) | (data["s3_data"]["event"] == 2))
        m3_cl = m3 & (data["s3_data"]["event"] > 0)

        books_out[bk] = {
            "rank": rk_i,
            "proposal_id": p["proposal_id"],
            "book_code": bk,
            "book_name": p["book_name"],
            "nz_region": p["nz_region"],
            "allocation_nzd_m": _r(p["allocation_nzd_m"], 2),
            "pre_ecl_margin_pct": _r(p["pre_ecl_margin_pct"], 2),
            "offer_spread_2027_bps": _r(p["offer_spread_2027_bps"], 1),
            "s1_pd_pct": _r(s1, 4),
            "s1_band": res["s1_bands"][bk],
            "s2_ead_pct": _r(s2, 4),
            "s2_band": res["s2_bands"][bk],
            "s3_lgd_pct": _r(s3, 4),
            "s3_band": res["s3_bands"][bk],
            "ecl_pct": _r(ecl, 4),
            "net_margin_pct": _r(p["pre_ecl_margin_pct"] - ecl, 4),
            "net_return_nzd_m": _r(net, 4),
            "allocation_status": "AWARD_FLAGSHIP_120M" if rk_i == 1 else "DEFER",
            "hist_offered_pd_pct": _r(100.0 * float(data["s1_data"]["default"][m1].mean()), 2),
            "hist_taker_pd_pct": _r(100.0 * float(data["s1_data"]["default"][m1_tk].mean()), 2),
            "hist_primary_ead_pct": _r(100.0 * float(data["s2_data"]["od_ratio"][m2].mean()), 2),
            "hist_combined_ead_pct": _r(float(data["s2_data"]["ead_mult_pct"][m2].mean()), 2),
            "hist_buyout_share_pct": _r(res["fitted_params"]["s3_books"][bk]["hist_buyout_share_pct"], 2),
            "hist_nonbuyout_lgd_pct": _r(res["r3"]["rigorous"][bk], 2),
            "hist_allclosed_lgd_pct": _r(res["r3"]["direct"][bk], 2),
            "target_2027_u0_mean": _r(float(data["s2_2027"][bk]["u0"].mean()), 4),
            "target_2027_rsub_mean": _r(float(data["s2_2027"][bk]["rsub"].mean()), 4),
            "closed_workouts_n": int(m3_cl.sum()),
            "nonbuyout_workouts_n": int(m3_nb.sum()),
        }

    # Build explicit variant summary for Alternatives Box and Workbook
    def _v_entry(step_label, name, s1m, s2m, s3m):
        net = analysis._combine(props, s1m, s2m, s3m)
        rk = sorted(core.BOOKS, key=lambda b: -net[b])
        return {
            "step": step_label, "name": name, "winner": rk[0],
            "runner_up": rk[1],
            "gap_nzd_m": _r(net[rk[0]] - net[rk[1]], 3),
            "waik_net_nzd_m": _r(net["WAIK-DAIRY"], 3),
            "s1": {bk: _r(s1m[bk], 2) for bk in core.BOOKS},
            "s2": {bk: _r(s2m[bk], 2) for bk in core.BOOKS},
            "s3": {bk: _r(s3m[bk], 2) for bk in core.BOOKS},
            "net": {bk: _r(net[bk], 3) for bk in core.BOOKS},
        }

    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]
    variants_out = {}
    for vn, vm in res["r1"]["variants"].items():
        variants_out[vn] = _v_entry("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items():
        variants_out[vn] = _v_entry("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items():
        variants_out[vn] = _v_entry("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _v_entry(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_cf_imr_logit"],
        res["r2"]["variants"]["V_S2_nonparam_8x4"],
        res["r3"]["variants"]["V_S3_na_exact"],
    )

    # Family spreads
    fam_nets = [v["net"] for v in variants_out.values()]
    fam_spread = {bk: _r(max(abs(fn[bk] - res["gold_net"][bk]) for fn in fam_nets), 4) for bk in core.BOOKS}
    gap_1_2 = _r(res["gold_net"][ranked[0]] - res["gold_net"][ranked[1]], 4)
    top2_spread = _r(max(fam_spread[ranked[0]], fam_spread[ranked[1]]), 4)

    routes_out = {}
    for rk_name, rv in res["routes"].items():
        routes_out[rk_name] = {
            "winner": rv["winner"],
            "s1": {bk: _r(rv["s1"][bk], 2) for bk in core.BOOKS},
            "s2": {bk: _r(rv["s2"][bk], 2) for bk in core.BOOKS},
            "s3": {bk: _r(rv["s3"][bk], 2) for bk in core.BOOKS},
            "net": {bk: _r(rv["net"][bk], 3) for bk in core.BOOKS},
        }

    lattice_out = {
        k: {"winner": max(core.BOOKS, key=lambda b: v[b]), "net": {bk: _r(v[bk], 3) for bk in core.BOOKS}}
        for k, v in res["lattice"].items()
    }

    r1_controls = {
        "clean_offers": ctrl["s1_clean_rows"],
        "clean_obligors": ctrl["s2_clean_obligors"],
        "workouts": ctrl["s3_workouts"],
        "active_books": ctrl["active_books"],
        "drafts_dropped": ctrl["drafts_dropped"],
    }
    r1_quick = {
        "clean_offers": ctrl_raw["s1_clean_rows"],
        "clean_obligors": ctrl_raw["s2_clean_obligors"],
        "workouts": ctrl_raw["s3_workouts"],
        "active_books": ctrl["active_books"] + ctrl["drafts_dropped"],
        "drafts_dropped": 0,
    }

    figures = {
        "task": "ag_task12",
        "architecture": "v4",
        "seed": core.SEED,
        "organization": "Waitemata Mutual Bank Ltd",
        "currency": "NZD",
        "budget_nzd_m": 120.0,
        "as_of": "2026-12-31",
        "call_winner": winner,
        "call_runner_up": ranked[1],
        "ranked_books": ranked,
        "gap_1_2_nzd_m": gap_1_2,
        "top2_max_spread_nzd_m": top2_spread,
        "gap_over_top2_spread": _r(gap_1_2 / max(1e-9, top2_spread), 2),
        "family_spread_nzd_m": fam_spread,
        "cartesian": {
            "total_combos": res["cart_n"],
            "flips": res["cart_flips"],
            "min_gap_nzd_m": _r(res["cart_min_gap"], 4),
        },
        "controls": ctrl,
        "r1_controls": r1_controls,
        "books": books_out,
        "step1_pd_pct": {bk: _r(g1[bk], 2) for bk in core.BOOKS},
        "step2_ead_pct": {bk: _r(g2[bk], 2) for bk in core.BOOKS},
        "step3_lgd_pct": {bk: _r(g3[bk], 2) for bk in core.BOOKS},
        "step1_open_pd_pct": {"CANT-LOGI": _r(g1["CANT-LOGI"], 2), "WAIK-DAIRY": _r(g1["WAIK-DAIRY"], 2)},
        "step2_open_ead_pct": {"AUCK-TECH": _r(g2["AUCK-TECH"], 2), "WAIK-DAIRY": _r(g2["WAIK-DAIRY"], 2)},
        "step3_open_lgd_pct": {"TARA-ENERGY": _r(g3["TARA-ENERGY"], 2), "WAIK-DAIRY": _r(g3["WAIK-DAIRY"], 2)},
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
            "composite": {k: _r(v, 2) for k, v in res["falsification"]["composite"].items()},
        },
        "composite_falsification_golden": 1.00,
        "routes": routes_out,
        "excel_direct_controls": {
            "s3_ead_wt": {
                bk: _r(float(
                    (data["s3_data"]["lgd_pct"][(data["s3_data"]["book"] == analysis.BOOK_IDX[bk]) & (data["s3_data"]["event"] > 0)]
                     * data["s3_data"]["ead_k"][(data["s3_data"]["book"] == analysis.BOOK_IDX[bk]) & (data["s3_data"]["event"] > 0)]).sum()
                    / data["s3_data"]["ead_k"][(data["s3_data"]["book"] == analysis.BOOK_IDX[bk]) & (data["s3_data"]["event"] > 0)].sum()
                ), 2)
                for bk in core.BOOKS
            },
            "net": {
                bk: _r(val, 3)
                for bk, val in analysis._combine(
                    props,
                    res["r1"]["direct"],
                    res["r2"]["direct"],
                    {
                        b2: float(
                            (data["s3_data"]["lgd_pct"][(data["s3_data"]["book"] == analysis.BOOK_IDX[b2]) & (data["s3_data"]["event"] > 0)]
                             * data["s3_data"]["ead_k"][(data["s3_data"]["book"] == analysis.BOOK_IDX[b2]) & (data["s3_data"]["event"] > 0)]).sum()
                            / data["s3_data"]["ead_k"][(data["s3_data"]["book"] == analysis.BOOK_IDX[b2]) & (data["s3_data"]["event"] > 0)].sum()
                        )
                        for b2 in core.BOOKS
                    },
                ).items()
            },
        },
        "lattice": lattice_out,
        "variants": variants_out,
        "perturbations": {
            k: {"winner": v["winner"], "flipped": v["flipped"], "waik_net_nzd_m": _r(v["waik_net"], 3)}
            for k, v in res["perturbations"].items()
        },
        "n_flips_perturbations": sum(1 for v in res["perturbations"].values() if v["flipped"]),
        "dedup_neutral_winner": raw_res["winner"],
        "unit_constants": {
            "budget_nzd_m": 120.0,
            "horizon_months": 36.0,
            "risk_tier_slope_pct_per_100": 0.85,
            "risk_tier_cutoff_score": 700.0,
            "bps_per_pct": 100.0,
            "monthly_benchmark_rows": 432,
            "s1_target_per_book": 1600,
            "s2_target_per_book": 500,
            "days_per_month": 30.4375,
            "s3_duration_floor_m": 0.05,
            "s3_trapz_points": 1000,
            "s3_trapz_lo": 0.001,
            "f1_cut_lo_bps": 50.0,
            "f1_cut_hi_bps": 100.0,
            "f2_cut_u0": 0.68,
            "f2_cut_rsub": 0.28,
            "f3_win_cuts": [0, 4, 8, 14, 36],
        },
    }

    # Build effort.json matching effort.py schema 100%
    golden_family = [
        {"name": vn, "answer": vv["winner"], "waik_net": vv["waik_net_nzd_m"]}
        for vn, vv in variants_out.items()
    ]
    shortcuts = [
        {"name": nm, "answer": routes_out[nm]["winner"], "waik_net": routes_out[nm]["net"]["WAIK-DAIRY"]}
        for nm in ("direct", "rigorous", "cutoff", "cutoff_s2_only", "generous", "hedge",
                   "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3")
    ]
    perturb_list = [
        {"name": k, "answer": v["winner"], "waik_net": v["waik_net_nzd_m"]}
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
            "calibrated": 10.0,
            "cutoff": 10.0,
            "generous": 22.0,
            "hedge": 10.0,
        },
        "steps": {
            "step1": {"title": "2027 marginal 12-month taker PD (%) under proposed pricing", "hard": True, "share": 25.0},
            "step2": {"title": "2027 total obligor EAD multiple (% of primary revolving limit)", "hard": True, "share": 25.0},
            "step3": {"title": "2027 post-buyout economic LGD (% of EAD)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2020-2026 SME credit archives and binding proposal controls",
                "graded_as": "Step-by-Step",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw offer, drawdown, workout, crosswalk, and proposal files",
                "golden": r1_controls,
                "bands": {k: [v * 0.9999, v * 1.0001] for k, v in r1_controls.items()},
                "passes": {
                    "quick": r1_quick,
                    "careful": r1_controls,
                    "thorough": r1_controls,
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 marginal 12-month taker PD (%) for all 6 regional books",
                "graded_as": "Step 1 (Ask 1)",
                "step": "step1",
                "figure": "step1_open_pd_pct",
                "depends": ["R1"],
                "independent": "sme_credit_offer_outcomes_2021_2025.csv, rbnz_sector_wholesale_benchmarks_2021_2026.csv, target_cohort_applicants_2027.csv",
                "golden": figures["step1_open_pd_pct"],
                "bands": {"CANT-LOGI": res["s1_bands"]["CANT-LOGI"], "WAIK-DAIRY": res["s1_bands"]["WAIK-DAIRY"]},
                "partly_share": 0.5,
                "precedent": ["L13", "L14", "L23"],
                "passes": {
                    "quick": {"CANT-LOGI": routes_out["direct"]["s1"]["CANT-LOGI"], "WAIK-DAIRY": routes_out["direct"]["s1"]["WAIK-DAIRY"]},
                    "careful": {"CANT-LOGI": routes_out["rigorous"]["s1"]["CANT-LOGI"], "WAIK-DAIRY": routes_out["rigorous"]["s1"]["WAIK-DAIRY"]},
                    "thorough": figures["step1_open_pd_pct"],
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 total obligor EAD multiple (% of primary revolving limit) for all 6 regional books",
                "graded_as": "Step 2 (Ask 2)",
                "step": "step2",
                "figure": "step2_open_ead_pct",
                "depends": ["R1"],
                "independent": "primary_overdraft_drawdowns_2022_2026.csv, linked_subfacility_drawdowns_2022_2026.csv, target_cohort_facility_profile_2027.csv",
                "golden": figures["step2_open_ead_pct"],
                "bands": {"AUCK-TECH": res["s2_bands"]["AUCK-TECH"], "WAIK-DAIRY": res["s2_bands"]["WAIK-DAIRY"]},
                "partly_share": 0.5,
                "precedent": ["L15", "L17", "L67"],
                "passes": {
                    "quick": {"AUCK-TECH": routes_out["direct"]["s2"]["AUCK-TECH"], "WAIK-DAIRY": routes_out["direct"]["s2"]["WAIK-DAIRY"]},
                    "careful": {"AUCK-TECH": routes_out["rigorous"]["s2"]["AUCK-TECH"], "WAIK-DAIRY": routes_out["rigorous"]["s2"]["WAIK-DAIRY"]},
                    "thorough": figures["step2_open_ead_pct"],
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 post-buyout economic LGD (% of EAD) for all 6 regional books",
                "graded_as": "Step 3 (Ask 3)",
                "step": "step3",
                "figure": "step3_open_lgd_pct",
                "depends": ["R1"],
                "independent": "sme_workout_resolutions_2020_2026.csv and crown_buyout_winddown_notice_2026.pdf",
                "golden": figures["step3_open_lgd_pct"],
                "bands": {"TARA-ENERGY": res["s3_bands"]["TARA-ENERGY"], "WAIK-DAIRY": res["s3_bands"]["WAIK-DAIRY"]},
                "partly_share": 0.5,
                "precedent": ["L21", "L62", "L12"],
                "passes": {
                    "quick": {"TARA-ENERGY": routes_out["direct"]["s3"]["TARA-ENERGY"], "WAIK-DAIRY": routes_out["direct"]["s3"]["WAIK-DAIRY"]},
                    "careful": {"TARA-ENERGY": routes_out["rigorous"]["s3"]["TARA-ENERGY"], "WAIK-DAIRY": routes_out["rigorous"]["s3"]["WAIK-DAIRY"]},
                    "thorough": figures["step3_open_lgd_pct"],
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
                "name": "Single flagship NZD 120 million 2027 SME credit-line allocation call",
                "graded_as": "Recommendation",
                "figure": "call_winner",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": winner,
                "precedent": ["L11"],
                "passes": {
                    "quick": routes_out["direct"]["winner"],
                    "careful": routes_out["rigorous"]["winner"],
                    "thorough": winner,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Higher excess spreads above the contemporaneous RBNZ wholesale benchmark adversely select liquidity-stressed SME takers into the opt-in pool.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Distressed revolving SME obligors spill nonlinearly into linked trade-finance and commercial-card sub-facilities once primary overdraft draw reaches its operational cap.",
                "rescues": ["R3"],
            },
            {
                "sentence": "The discontinued 2020-2026 Crown SME Co-Guarantee Buyout window pre-empted slow industrial receiverships and late seasonal dairy cures, requiring cause-specific competing-risk hazard removal.",
                "rescues": ["R4"],
            },
        ],
        "routes": [{"name": "golden", "answer": winner, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "choice",
            "golden_answer": winner,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturb_list,
        },
        "factorial": {
            "golden_answer": winner,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["winner"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "bivariate probit opt-in excess-spread adverse selection for 2027 marginal taker PD",
                    "precedent": ["L13", "L14", "L23"],
                    "dropped": {"answer": lattice_out["S1"]["winner"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["winner"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "capped primary overdraft plus post-plateau linked sub-facility spillover for 2027 obligor EAD multiple",
                    "precedent": ["L15", "L17", "L67"],
                    "dropped": {"answer": lattice_out["S2"]["winner"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["winner"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "competing-risk cause-specific hazard integration removing discontinued Crown buyout for 2027 economic LGD",
                    "precedent": ["L21", "L62", "L12"],
                    "dropped": {"answer": lattice_out["S3"]["winner"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["winner"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "archive deduplication, WMB-R1..R6 crosswalk mapping, DRAFT_2026 and retail distractor exclusion",
                    "precedent": ["R01", "R02"],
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
        f"Wrote figures.json and effort.json: winner={winner} (NZD {books_out[winner]['net_return_nzd_m']:.3f}M) "
        f"vs #2 {ranked[1]} (NZD {books_out[ranked[1]]['net_return_nzd_m']:.3f}M), "
        f"gap={gap_1_2:.3f}M ({figures['gap_over_top2_spread']:.2f}x top2 spread), "
        f"cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}"
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
