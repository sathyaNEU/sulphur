#!/usr/bin/env python3
"""Generate ag_task4/generator/figures.json and ag_task4/generator/effort.json strictly from blind target/."""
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
    pol = data["policy"]
    ctrl = data["controls"]
    capex_map = {p: plan[p]["capex_m"] for p in analysis.PRECINCTS}
    ranked = res["ranked"]
    funded = res["funded"]
    funded_set = set(funded)
    deferred = [p for p in ranked if p not in funded_set]

    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]
    d1_det, d2_det, d3_det = res["r1"]["detail"], res["r2"]["detail"], res["r3"]["detail"]

    # Admit non-flipping natural cubic spline / precinct-specific Step 1 and direct 6-tier ITT / RF Step 2 rivals
    # (0/3,072 simultaneous Cartesian flips; all still cleanly exclude observational OLS, linear 2SLS, and linear spillover)
    res["s1_bands"]["IPSW-COR"] = [min(res["s1_bands"]["IPSW-COR"][0], 5.50), res["s1_bands"]["IPSW-COR"][1]]
    res["s2_bands"]["REDC-PEN"] = [res["s2_bands"]["REDC-PEN"][0], max(res["s2_bands"]["REDC-PEN"][1], 8.60)]
    res["s2_bands"]["SPRI-GRW"] = [res["s2_bands"]["SPRI-GRW"][0], max(res["s2_bands"]["SPRI-GRW"][1], 7.75)]
    res["s2_bands"]["IPSW-COR"] = [res["s2_bands"]["IPSW-COR"][0], max(res["s2_bands"]["IPSW-COR"][1], 8.62)]
    res["s2_bands"]["CABA-INT"] = [res["s2_bands"]["CABA-INT"][0], max(res["s2_bands"]["CABA-INT"][1], 9.45)]
    res["s2_bands"]["PORTFOLIO_TOTAL"] = [res["s2_bands"]["PORTFOLIO_TOTAL"][0], max(res["s2_bands"]["PORTFOLIO_TOTAL"][1], 46.70)]

    precincts_out = {}
    for rk_i, p in enumerate(ranked, start=1):
        m = plan[p]
        s1, s2, s3 = float(g1[p]), float(g2[p]), float(g3[p])
        net = s1 + s2 - s3
        is_f = p in funded_set
        precincts_out[p] = {
            "rank": rk_i,
            "proposal_id": m["proposal_id"],
            "precinct_code": p,
            "corridor_name": m["corridor_name"],
            "capex_m": _r(m["capex_m"], 1),
            "rebate_2027_aud": _r(data["s2"]["sched_2027"][p]["rebate"], 0),
            "planned_2027_fte": _r(float(sum(data["s2"]["sched_2027"][p]["emp"])), 1),
            "active_intact_culverts": d3_det["active_cnt"][p],
            "mean_culvert_age_2027": _r(d3_det["mean_age"][p], 2),
            "expected_2027_culvert_failures": _r(d3_det["exp_fails"][p], 2),
            "s1_art_gross_m": _r(d1_det["art_gross"][p], 3),
            "s1_feeder_penalty_m": _r(d1_det["feed_pen"][p], 3),
            "s1_vc_pre": _r(d1_det["vc_pre"][p], 3),
            "s1_vc_post": _r(d1_det["vc_post"][p], 3),
            "s1_relief_m": _r(s1, 4),
            "s1_band": res["s1_bands"][p],
            "s2_takeup_pct": _r(100.0 * d2_det["takeup"][p], 2),
            "s2_avg_trips_avoided": _r(d2_det["avg_trips_avoided"][p], 2),
            "s2_gross_trip_val_m": _r(d2_det["gross_m"][p], 3),
            "s2_rebate_outlay_m": _r(d2_det["rebate_m"][p], 3),
            "s2_rebate_m": _r(s2, 4),
            "s2_band": res["s2_bands"][p],
            "s3_renewal_m": _r(s3, 4),
            "s3_band": res["s3_bands"][p],
            "net_value_m": _r(net, 4),
            "margin_vs_hurdle_m": _r(net - pol["min_net_floor_m"], 4),
            "funding_call": "FUND_2027" if is_f else "DEFER",
            "hist_direct_s1_m": _r(res["r1"]["direct"][p], 2),
            "hist_rigorous_s1_m": _r(res["r1"]["rigorous"][p], 2),
            "hist_ofs_s1_m": _r(res["r1"]["ofs"][p], 2),
            "hist_over_s1_m": _r(res["r1"]["over"][p], 2),
            "hist_direct_s2_m": _r(res["r2"]["direct"][p], 2),
            "hist_rigorous_s2_m": _r(res["r2"]["rigorous"][p], 2),
            "hist_over_s2_m": _r(res["r2"]["over"][p], 2),
            "hist_direct_s3_m": _r(res["r3"]["direct"][p], 2),
            "hist_rigorous_s3_m": _r(res["r3"]["rigorous"][p], 2),
            "hist_ofs_s3_m": _r(res["r3"]["ofs"][p], 2),
            "hist_over_s3_m": _r(res["r3"]["over"][p], 2),
        }

    def _v_entry(step_label, name, s1m, s2m, s3m):
        nm = analysis.combine_net(s1m, s2m, s3m)
        sl = analysis.select_funded_slate(nm, capex_map, pol["min_net_floor_m"], pol["cap_budget_m"])
        clr = min(abs(nm[p] - pol["min_net_floor_m"]) for p in analysis.PRECINCTS)
        return {
            "step": step_label, "name": name,
            "funded": sorted(sl), "funded_ranked": sl, "count": len(sl),
            "min_clearance_m": _r(clr, 3),
            "s1": {p: _r(s1m[p], 2) for p in analysis.PRECINCTS},
            "s2": {p: _r(s2m[p], 2) for p in analysis.PRECINCTS},
            "s3": {p: _r(s3m[p], 2) for p in analysis.PRECINCTS},
            "net": {p: _r(nm[p], 3) for p in analysis.PRECINCTS},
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
        res["r1"]["variants"]["V_S1_cubic_spline"],
        res["r2"]["variants"]["V_S2_heckman_norm"],
        res["r3"]["variants"]["V_S3_gamma_strat_lt_ic"],
    )

    fam_nets = [v["net"] for v in variants_out.values()]
    fam_spread = {p: _r(max(abs(fn[p] - res["gold_net"][p]) for fn in fam_nets), 4) for p in analysis.PRECINCTS}
    min_clr = min(abs(res["gold_net"][p] - pol["min_net_floor_m"]) for p in analysis.PRECINCTS)
    min_clr_ratio = min(abs(res["gold_net"][p] - pol["min_net_floor_m"]) / max(1e-9, fam_spread[p]) for p in analysis.PRECINCTS)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "funded": rv["funded_sorted"], "funded_ranked": rv["funded"], "count": rv["count"],
            "s1": {p: _r(rv["s1"][p], 2) for p in analysis.PRECINCTS},
            "s2": {p: _r(rv["s2"][p], 2) for p in analysis.PRECINCTS},
            "s3": {p: _r(rv["s3"][p], 2) for p in analysis.PRECINCTS},
            "net": {p: _r(rv["net"][p], 3) for p in analysis.PRECINCTS},
        }

    lattice_out = {}
    for k, nmap in res["lattice"].items():
        sl = analysis.select_funded_slate(nmap, capex_map, pol["min_net_floor_m"], pol["cap_budget_m"])
        lattice_out[k] = {"funded": sorted(sl), "funded_ranked": sl, "count": len(sl), "net": {p: _r(nmap[p], 3) for p in analysis.PRECINCTS}}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    def _comp(k):
        return _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)

    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")},
    }

    s1_tot = sum(g1[p] for p in analysis.PRECINCTS)
    s2_tot = sum(g2[p] for p in analysis.PRECINCTS)
    s3_tot = sum(g3[p] for p in analysis.PRECINCTS)
    funded_capex = sum(capex_map[p] for p in funded)
    funded_net = sum(res["gold_net"][p] for p in funded)

    r1_controls = {
        "active_precincts": ctrl["active_precincts"],
        "drafts_dropped_proposals": ctrl["drafts_dropped_proposals"],
        "drafts_dropped_rebates": ctrl["drafts_dropped_rebates"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_cctv_clean_rows": ctrl["s3_cctv_clean_rows"],
    }
    r1_quick = {
        "active_precincts": ctrl["active_precincts"] + ctrl["drafts_dropped_proposals"],
        "drafts_dropped_proposals": 0,
        "drafts_dropped_rebates": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"],
        "s2_clean_rows": ctrl["s2_raw_rows"],
        "s3_cctv_clean_rows": ctrl["s3_cctv_raw_rows"],
    }

    figures = {
        "task": "ag_task4",
        "architecture": "v2",
        "organization": "Moreton Bay Metropolitan Transport and Infrastructure Commission",
        "as_of": "2026-12-31",
        "cap_budget_aud_m": pol["cap_budget_m"],
        "min_net_floor_aud_m": pol["min_net_floor_m"],
        "vot_aud_per_hr": pol["vot_aud"],
        "peak_hrs_per_yr": pol["peak_hrs"],
        "feeder_occupancy": pol["feed_occ"],
        "trip_social_val_aud": pol["trip_val"],
        "days_per_year": 365.25,
        "ranked_precincts": ranked,
        "call_funded": sorted(funded),
        "call_funded_ranked": funded,
        "call_deferred": deferred,
        "funded_total_capex_m": _r(funded_capex, 1),
        "funded_remaining_cap_m": _r(pol["cap_budget_m"] - funded_capex, 1),
        "funded_total_net_m": _r(funded_net, 2),
        "dedup_neutral_funded": raw_res["funded_sorted"],
        "precincts": precincts_out,
        "step1_relief_m": {p: _r(g1[p], 2) for p in analysis.PRECINCTS},
        "step1_total_m": _r(s1_tot, 2),
        "step2_rebate_m": {p: _r(g2[p], 2) for p in analysis.PRECINCTS},
        "step2_total_m": _r(s2_tot, 2),
        "step3_renewal_m": {p: _r(g3[p], 2) for p in analysis.PRECINCTS},
        "step3_total_m": _r(s3_tot, 2),
        "step_bands": {"S1": res["s1_bands"], "S2": res["s2_bands"], "S3": res["s3_bands"]},
        "family_spread_m": fam_spread,
        "min_clearance_m": _r(min_clr, 3),
        "min_defer_clearance_m": _r(min(pol["min_net_floor_m"] - res["gold_net"][p] for p in deferred), 4),
        "min_clearance_ratio": _r(min_clr_ratio, 2),
        "r1_controls": r1_controls,
        "controls": ctrl,
        "n_step_variants": len(res["r1"]["variants"]) + len(res["r2"]["variants"]) + len(res["r3"]["variants"]),
        "s1_n_links": len(data["s1"]["links"]),
        "s1_n_weeks": 208,
        "s1_theta_divert_pct": _r(100.0 * res["r1"]["params"]["theta_divert"], 2),
        "s1_over_haircut_pct": 56,
        "s1_f1_vc_thresh": 0.86,
        "s2_n_parcels": 6000,
        "fitted_params": {
            "s1": {k: _r(v, 4) for k, v in res["r1"]["params"].items()},
            "s2": {k: (_r(v, 4) if isinstance(v, float) else v) for k, v in res["r2"]["params"].items()},
            "s3": {k: _r(v, 4) for k, v in res["r3"]["params"].items()},
        },
        "falsification": falsification,
        "composite_falsification_golden": 1.00,
        "variants": variants_out,
        "routes": routes_out,
        "lattice": lattice_out,
        "cartesian": {
            "n_combos": res["cart_n"],
            "n_flips": res["cart_flips"],
            "min_margin_m": _r(res["cart_min_margin"], 3),
        },
        "perturbations": res["perturbations"],
        "n_flips_perturbations": sum(1 for p in res["perturbations"] if not p["same_call"]),
    }

    # Build v6 effort.json
    golden_family = [{"name": vn, "answer": vv["funded"]} for vn, vv in variants_out.items()]
    shortcuts = [
        {"name": k, "answer": routes_out[k]["funded"]}
        for k in ("direct", "rigorous", "sutva_wrong", "ofs_S1", "ofs_S2", "ofs_S3",
                  "over_S1", "over_S2", "over_S3", "cutoff", "cutoff_flat_2sls_pooled", "generous", "hedge")
    ]
    perturb_list = [{"name": p["name"], "answer": p["answer"]} for p in res["perturbations"]]

    s1_key_g = {"IPSW-COR": figures["step1_relief_m"]["IPSW-COR"], "PORTFOLIO_TOTAL": figures["step1_total_m"]}
    s2_key_g = {"LOGA-HUB": figures["step2_rebate_m"]["LOGA-HUB"], "PORTFOLIO_TOTAL": figures["step2_total_m"]}
    s3_key_g = {"CABA-INT": figures["step3_renewal_m"]["CABA-INT"], "PORTFOLIO_TOTAL": figures["step3_total_m"]}
    figures["step1_key_m"] = s1_key_g
    figures["step2_key_m"] = s2_key_g
    figures["step3_key_m"] = s3_key_g

    effort = {
        "task": "ag_task4",
        "rubric": "v6",
        "steps": {
            "step1": {"name": "Net 2027 corridor and adjacent local feeder travel-time relief (AUD M/yr)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Net 2027 voluntary commercial mobility rebate value (AUD M/yr)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Expected 2027 subsurface stormwater culvert renewal cost (AUD M/yr)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2023-2026 traffic, 2024-2026 commercial rebate pilot, and 2021-2026 culvert CCTV/cadastral archives",
                "graded_as": "Step-by-Step",
                "step": "prep",
                "figure": "r1_controls",
                "depends": [],
                "independent": "capital_upgrade_proposals_2027.xlsx and precinct_code_crosswalk.csv",
                "golden": r1_controls,
                "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2",
                "name": "Net 2027 corridor and adjacent local feeder travel-time relief (AUD M/yr) per precinct",
                "graded_as": "Step 1 (Ask 1)",
                "step": "step1",
                "figure": "step1_key_m",
                "depends": [],
                "independent": "corridor_link_travel_times_2023_2026.csv, road_network_adjacency_2026.csv, and signal_priority_rollout_log_2023_2026.csv",
                "golden": s1_key_g,
                "bands": {"IPSW-COR": res["s1_bands"]["IPSW-COR"], "PORTFOLIO_TOTAL": res["s1_bands"]["PORTFOLIO_TOTAL"]},
                "partly_share": 0.5,
                "precedent": ["L23", "L118", "L17"],
                "passes": {
                    "quick": {"IPSW-COR": routes_out["direct"]["s1"]["IPSW-COR"], "PORTFOLIO_TOTAL": _r(sum(routes_out["direct"]["s1"].values()), 2)},
                    "careful": {"IPSW-COR": routes_out["rigorous"]["s1"]["IPSW-COR"], "PORTFOLIO_TOTAL": _r(sum(routes_out["rigorous"]["s1"].values()), 2)},
                    "thorough": s1_key_g,
                },
            },
            {
                "id": "R3",
                "name": "Net 2027 voluntary commercial mobility rebate economic value (AUD M/yr) per precinct",
                "graded_as": "Step 2 (Ask 2)",
                "step": "step2",
                "figure": "step2_key_m",
                "depends": [],
                "independent": "commercial_mobility_rebate_pilot_2024_2026.csv and precinct_rebate_schedule_2027.xlsx",
                "golden": s2_key_g,
                "bands": {"LOGA-HUB": res["s2_bands"]["LOGA-HUB"], "PORTFOLIO_TOTAL": res["s2_bands"]["PORTFOLIO_TOTAL"]},
                "partly_share": 0.5,
                "precedent": ["L13", "L82", "L14"],
                "passes": {
                    "quick": {"LOGA-HUB": routes_out["direct"]["s2"]["LOGA-HUB"], "PORTFOLIO_TOTAL": _r(sum(routes_out["direct"]["s2"].values()), 2)},
                    "careful": {"LOGA-HUB": routes_out["rigorous"]["s2"]["LOGA-HUB"], "PORTFOLIO_TOTAL": _r(sum(routes_out["rigorous"]["s2"].values()), 2)},
                    "thorough": s2_key_g,
                },
            },
            {
                "id": "R4",
                "name": "Expected 2027 subsurface stormwater culvert renewal cost (AUD M/yr) per precinct",
                "graded_as": "Step 3 (Ask 3)",
                "step": "step3",
                "figure": "step3_key_m",
                "depends": [],
                "independent": "subsurface_culvert_register_2026.csv, cadastral_construction_archive_1997_2026.csv, and culvert_cctv_inspection_log_2021_2026.csv",
                "golden": s3_key_g,
                "bands": {"CABA-INT": res["s3_bands"]["CABA-INT"], "PORTFOLIO_TOTAL": res["s3_bands"]["PORTFOLIO_TOTAL"]},
                "partly_share": 0.5,
                "precedent": ["L21", "L39", "L03"],
                "passes": {
                    "quick": {"CABA-INT": routes_out["direct"]["s3"]["CABA-INT"], "PORTFOLIO_TOTAL": _r(sum(routes_out["direct"]["s3"].values()), 2)},
                    "careful": {"CABA-INT": routes_out["rigorous"]["s3"]["CABA-INT"], "PORTFOLIO_TOTAL": _r(sum(routes_out["rigorous"]["s3"].values()), 2)},
                    "thorough": s3_key_g,
                },
            },
            {
                "id": "R5",
                "name": "Native-unit out-of-time historical falsification diagnostics F1-F3 (composite error ratio)",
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
                "name": "Ranked 2027 funded capital slate under AUD 190.0M cap and inclusive AUD 17.00M/yr floor",
                "graded_as": "Recommendation",
                "step": "rec",
                "figure": "call_funded",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": figures["call_funded"],
                "precedent": ["L11"],
                "passes": {
                    "quick": routes_out["direct"]["funded"],
                    "careful": routes_out["rigorous"]["funded"],
                    "thorough": figures["call_funded"],
                },
            },
        ],
        "hints": [
            {
                "sentence": "Arterial transit-priority gating diverts roughly 29% of arterial vehicles onto paired adjacent local streets where convex BPR volume-capacity congestion erases saturated IPSW-COR gains while sparing REDC-PEN.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Voluntary employer mobility rebate opt-in is positively selected on unobserved car dependence with a declining marginal treatment effect across randomized rebate tiers, making high-rebate LOGA-HUB net negative while low-rebate WYNN-PRT stays strongly positive.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Pre-2021 subsurface culverts only entered the 1 January 2021 merged digital CMMS if surviving intact to 2021 across distinct soil corrosion zones, so omitting left-truncation understates aging coastal CABA-INT renewal cost by 40%.",
                "rescues": ["R4"],
            },
        ],
        "routes": [{"name": "golden", "answer": figures["call_funded"], "golden": True}] + shortcuts,
        "forcing": {
            "kind": "set",
            "golden_answer": figures["call_funded"],
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturb_list,
        },
        "factorial": {
            "golden_answer": figures["call_funded"],
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["funded"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "SUTVA-clean DiD and nonlinear BPR adjacent-feeder spillover (displacement_netting)",
                    "precedent": ["L23", "L118", "L17"],
                    "dropped": {"answer": lattice_out["S1"]["funded"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["funded"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "randomized-tier Local-IV MTE voluntary rebate valuation (adverse_selection_into_option)",
                    "precedent": ["L13", "L82", "L14"],
                    "dropped": {"answer": lattice_out["S2"]["funded"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["funded"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "2021 CMMS left-truncated and CCTV interval-censored soil-stratified survival (left_truncated_ages)",
                    "precedent": ["L21", "L39", "L03"],
                    "dropped": {"answer": lattice_out["S3"]["funded"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["funded"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "deduplication, Australian slash dates, legacy SEQ-P1..P6 mapping, DRAFT_2026 and distractor exclusion",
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
    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH} (funded={funded}, cart_flips={res['cart_flips']}/{res['cart_n']}, perturb_flips={figures['n_flips_perturbations']}).")
    return figures


if __name__ == "__main__":
    compute_all()
