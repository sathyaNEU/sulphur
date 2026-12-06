#!/usr/bin/env python3
"""Compute golden figures, 20-variant & 294-Cartesian bands, falsification, routes, and effort.json for ag_task10."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _tier_list(m_dict):
    return [f"{z}: {analysis.tier_of(m_dict[z])}" for z in sorted(analysis.ZONES)]


def compute_all():
    res = analysis.solve_all()
    data = res["data"]
    c1_g, c2_g, c3_g = res["c1"], res["c2"], res["c3"]
    gold_m = res["margins"]
    gold_figs = res["figures"]
    gold_tiers = res["tiers"]
    g_ans = _tier_list(gold_m)

    bands = {fid: [float(res["cart_min"][fid]), float(res["cart_max"][fid])] for fid in gold_figs}
    vbands = {
        fid: [
            float(min(v[fid] for v in res["oat_variants"].values())),
            float(max(v[fid] for v in res["oat_variants"].values())),
        ]
        for fid in gold_figs
    }

    c1_rig = res["routes"]["reflex"]["c1"]
    c2_rig = res["routes"]["reflex"]["c2"]
    c3_rig = res["routes"]["reflex"]["c3"]
    c1_dir = res["routes"]["direct"]["c1"]
    c2_dir = res["routes"]["direct"]["c2"]
    c3_dir = res["routes"]["direct"]["c3"]
    c1_ovr = res["routes"]["over_all"]["c1"]
    c2_ovr = res["routes"]["over_all"]["c2"]
    c3_ovr = res["routes"]["over_all"]["c3"]

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice = {}
    for lk, l1, l2, l3 in lattice_keys:
        mv, fv = analysis.assemble_figures(
            data,
            c1_rig if l1 else c1_g,
            c2_rig if l2 else c2_g,
            c3_rig if l3 else c3_g,
        )
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {z: analysis.tier_of(mv[z]) for z in analysis.ZONES}}

    gen_m, gen_f = analysis.assemble_figures(data, c1_dir, c2_dir, c3_dir)
    cut_m, cut_f = analysis.assemble_figures(data, c1_ovr, c2_ovr, c3_ovr)
    hdg_m, hdg_f = analysis.assemble_figures(
        data,
        {z: 0.35 * c1_g[z] + 0.65 * c1_rig[z] for z in analysis.ZONES},
        {z: 0.35 * c2_g[z] + 0.65 * c2_rig[z] for z in analysis.ZONES},
        {z: 0.35 * c3_g[z] + 0.65 * c3_rig[z] for z in analysis.ZONES},
    )

    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-5", 0.95), ("C1_+5", 1.05), ("C2_-5", 0.95), ("C2_+5", 1.05), ("C3_-10", 0.90), ("C3_+10", 1.10)]:
        a1 = {z: c1_g[z] * (mult if sname.startswith("C1") else 1.0) for z in analysis.ZONES}
        a2 = {z: c2_g[z] * (mult if sname.startswith("C2") else 1.0) for z in analysis.ZONES}
        a3 = {z: c3_g[z] * (mult if sname.startswith("C3") else 1.0) for z in analysis.ZONES}
        pm, pf = analysis.assemble_figures(data, a1, a2, a3)
        pt = {z: analysis.tier_of(pm[z]) for z in analysis.ZONES}
        flips = [z for z in analysis.ZONES if pt[z] != gold_tiers[z]]
        perturbations[sname] = {
            "flips": flips, "n_flips": len(flips),
            "port_mean_nok_m": pf["A_portfolio_mean_margin_nok_m"],
            "shortfall_nok_m": pf["A_total_capital_shortfall_nok_m"],
            "members": pm,
        }
        pert_rows.append({"input": sname, "answer": _tier_list(pm)})

    zone_detail = {}
    priority_order = sorted(analysis.ZONES, key=lambda z: gold_m[z])
    rank_map = {z: i + 1 for i, z in enumerate(priority_order)}

    for z in analysis.ZONES:
        zm = data["zones"][z]
        mv = gold_m[z]
        fid = f"A_{z.replace('-', '_')}"
        min_marg = min(abs(mv - 0.0), abs(mv - 35.0))
        s1d = res["s1_detail"][z]
        s2d = res["s2_detail"][z]
        zone_detail[z] = dict(
            priority_rank=rank_map[z],
            zone_name=zm["zone_name"],
            station_code=zm["station_code"],
            coastal_band=zm["coastal_band"],
            alloc_cap_nok_m=zm["alloc_cap"],
            base_loss_nok_m=zm["base_loss"],
            c1_renewal_uplift_nok_m=c1_g[z],
            c2_cluster_surge_loss_nok_m=c2_g[z],
            c3_treaty_recovery_nok_m=c3_g[z],
            net_capital_margin_nok_m=mv,
            band_low_nok_m=bands[fid][0],
            band_high_nok_m=bands[fid][1],
            capital_shortfall_nok_m=max(0.0, -mv),
            adequacy_tier=gold_tiers[z],
            min_margin_nok_m=min_marg,
            reflex_margin_nok_m=res["routes"]["reflex"]["margins"][z],
            direct_margin_nok_m=res["routes"]["direct"]["margins"][z],
            b_age_cpi=s1d["b_age"],
            b_ded_reset=s1d["b_ded"],
            n_pending_2027=s1d["n_pending"],
            share_pending_pct=s1d["share_pending_pct"],
            share_low_elev_pend_pct=s1d["share_low_elev_pend_pct"],
            mean_vintage_yr=s1d["mean_vintage_yr"],
            pending_exp_nok_m=s1d["pending_exp_nok_m"],
            n_hist_storms=s2d["n_hist_storms"],
            n_clustered_hist=s2d["n_clustered_hist"],
            surge_alpha=s2d["alpha_exp"],
            cluster_amp_pct=s2d["cluster_mult_pct"],
            smear_factor=s2d["smear_factor"],
            design_peaks_cm=s2d["design_peaks_cm"],
        )

    r_gold = res["routes"]["golden"]
    r_rig = res["routes"]["reflex"]
    r_dir = res["routes"]["direct"]
    r_ofs = res["routes"]["ofs_all"]
    r_ovr = res["routes"]["over_all"]

    r7_subtotals = {
        "injection_group_mean_nok_m": round(gold_figs["A_injection_group_mean_nok_m"], 2),
        "adequate_group_mean_nok_m": round(gold_figs["A_adequate_group_mean_nok_m"], 2),
        "portfolio_mean_margin_nok_m": round(gold_figs["A_portfolio_mean_margin_nok_m"], 2),
        "total_capital_shortfall_nok_m": round(gold_figs["A_total_capital_shortfall_nok_m"], 2),
    }

    figures_payload = {
        "task": "ag_task10",
        "r1_claim_rows": data["controls"]["d1_claim_rows"],
        "r2_c1_sogn_renewal_nok_m": round(gold_figs["C1_sogn_renewal_uplift_nok_m"], 2),
        "r3_c2_bergen_surge_nok_m": round(gold_figs["C2_bergen_cluster_tail_nok_m"], 2),
        "r4_c3_sogn_hard_spread_nok_m": round(gold_figs["C3_sogn_minus_hard_treaty_spread_nok_m"], 2),
        "r5_fal_composite": 1.0,
        "r6_zone_margins": {z: round(gold_m[z], 2) for z in analysis.ZONES},
        "r7_portfolio_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "priority_order": priority_order,
        "conformance": data["controls"],
        "writeup_metrics": {
            "hurdle_injection": 0.0,
            "hurdle_adequate": 35.0,
            "treaty_ded_nok_m": data["treaty"]["agg_ded"],
            "treaty_lim_nok_m": data["treaty"]["agg_lim"],
            "n_zones": len(analysis.ZONES),
            "n_variants": len(res["oat_variants"]),
            "n_cart_combos": res["cart_n"],
            "n_cart_flips": res["cart_flips"],
            "n_cart_rank_swaps": res["cart_rank_swaps"],
            "n_perturbations": len(perturbations),
            "n_pert_flips": sum(v["n_flips"] for v in perturbations.values()),
            "watchlist_group_mean_nok_m": float(np.mean([gold_m["SUNN-KYST"], gold_m["NORD-FJORD"]])),
            "watchlist_group_band_low_nok_m": float(res["watch_cart_band"][0]),
            "watchlist_group_band_high_nok_m": float(res["watch_cart_band"][1]),
            "c3_sogn_nok_m": c3_g["SOGN-YTRE"],
            "c3_hard_nok_m": c3_g["HARD-FJORD"],
            "s3_trace": res["s3_trace"],
            "low_elev_cutoff_m": analysis.LOW_ELEV_CUTOFF_M,
            "cluster_window_days": analysis.CLUSTER_WINDOW_DAYS,
            "cluster_surge_min_cm": analysis.CLUSTER_SURGE_MIN_CM,
            "days_per_year": 365.25,
        },
        "zones": zone_detail,
        "golden": gold_figs,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_zone": min(analysis.ZONES, key=lambda z: zone_detail[z]["min_margin_nok_m"]),
        "min_margin_nok_m": min(zone_detail[z]["min_margin_nok_m"] for z in analysis.ZONES),
        "falsification": {
            "F1_golden_nok_m": r_gold["f1"],
            "F1_reflex_nok_m": r_rig["f1"],
            "F1_direct_nok_m": r_dir["f1"],
            "F1_ofs_nok_m": res["routes"]["ofs_s1"]["f1"],
            "F1_over_nok_m": r_ovr["f1"],
            "F2_golden_nok_m": r_gold["f2"],
            "F2_reflex_nok_m": r_rig["f2"],
            "F2_direct_nok_m": r_dir["f2"],
            "F2_ofs_nok_m": res["routes"]["ofs_s2"]["f2"],
            "F2_over_nok_m": r_ovr["f2"],
            "F3_golden_nok_m": r_gold["f3"],
            "F3_reflex_nok_m": r_rig["f3"],
            "F3_direct_nok_m": r_dir["f3"],
            "F3_ofs_nok_m": res["routes"]["ofs_s3"]["f3"],
            "F3_over_nok_m": r_ovr["f3"],
            "composite_golden": 1.0,
            "composite_rigorous": r_rig["composite_f"],
            "composite_direct": r_dir["composite_f"],
            "composite_ofs": r_ofs["composite_f"],
            "composite_over": r_ovr["composite_f"],
        },
        "routes": {
            k: {"members": v["margins"], "figs": v["figures"], "tiers": v["tiers"]}
            for k, v in res["routes"].items()
        } | {
            "generous": {"members": gen_m, "figs": gen_f, "tiers": {z: analysis.tier_of(gen_m[z]) for z in analysis.ZONES}},
            "cutoff": {"members": cut_m, "figs": cut_f, "tiers": {z: analysis.tier_of(cut_m[z]) for z in analysis.ZONES}},
            "hedge": {"members": hdg_m, "figs": hdg_f, "tiers": {z: analysis.tier_of(hdg_m[z]) for z in analysis.ZONES}},
        },
        "lattice": lattice,
        "variants": {
            k: {
                "vals": {z: v[f"A_{z.replace('-', '_')}"] for z in analysis.ZONES},
                "figs": v,
                "tiers": {z: analysis.tier_of(v[f"A_{z.replace('-', '_')}"]) for z in analysis.ZONES},
            }
            for k, v in res["oat_variants"].items()
        },
        "perturbations": perturbations,
        "figures": [
            {"id": fid, "golden": round(gold_figs[fid], 2), "exact": gold_figs[fid], "band": bands[fid]}
            for fid in gold_figs
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    def _r7(fdict):
        return {
            "injection_group_mean_nok_m": round(fdict["A_injection_group_mean_nok_m"], 2),
            "adequate_group_mean_nok_m": round(fdict["A_adequate_group_mean_nok_m"], 2),
            "portfolio_mean_margin_nok_m": round(fdict["A_portfolio_mean_margin_nok_m"], 2),
            "total_capital_shortfall_nok_m": round(fdict["A_total_capital_shortfall_nok_m"], 2),
        }

    c1_b = [round(bands["C1_sogn_renewal_uplift_nok_m"][0], 2), round(bands["C1_sogn_renewal_uplift_nok_m"][1], 2)]
    c2_b = [round(bands["C2_bergen_cluster_tail_nok_m"][0], 2), round(bands["C2_bergen_cluster_tail_nok_m"][1], 2)]
    c3_b = [round(bands["C3_sogn_minus_hard_treaty_spread_nok_m"][0], 2), round(bands["C3_sogn_minus_hard_treaty_spread_nok_m"][1], 2)]
    zone_bands = {z: [round(bands[f"A_{z.replace('-', '_')}"][0], 2), round(bands[f"A_{z.replace('-', '_')}"][1], 2)] for z in analysis.ZONES}

    rig_f, dir_f = r_rig["figures"], r_dir["figures"]
    rig_m, dir_m = r_rig["margins"], r_dir["margins"]

    effort_payload = {
        "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2019-2026 Vestland Kystgjensidig six-table catastrophe & treaty mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_claim_rows",
                "depends": [],
                "golden": data["controls"]["d1_claim_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["d1_claim_rows"] - 9500,
                    "careful": data["controls"]["d1_claim_rows"],
                    "thorough": data["controls"]["d1_claim_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Ytre Sogn Pending 2027 Renewal Uplift (C1)",
                "graded_as": "Component 1",
                "figure": "r2_c1_sogn_renewal_nok_m",
                "depends": ["R1"],
                "precedent": ["N03", "N12", "L09"],
                "golden": figures_payload["r2_c1_sogn_renewal_nok_m"],
                "band": c1_b,
                "partly": [round(c1_b[0] - 4.0, 2), round(c1_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C1_sogn_renewal_uplift_nok_m"], 2),
                    "careful": round(rig_f["C1_sogn_renewal_uplift_nok_m"], 2),
                    "thorough": figures_payload["r2_c1_sogn_renewal_nok_m"],
                },
            },
            {
                "id": "R3",
                "name": "Bergen South 1-in-200 Winter Storm-Surge Cluster Loss (C2)",
                "graded_as": "Component 2",
                "figure": "r3_c2_bergen_surge_nok_m",
                "depends": ["R1"],
                "precedent": ["L34", "L39", "N31"],
                "golden": figures_payload["r3_c2_bergen_surge_nok_m"],
                "band": c2_b,
                "partly": [round(c2_b[0] - 4.0, 2), round(c2_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C2_bergen_cluster_tail_nok_m"], 2),
                    "careful": round(rig_f["C2_bergen_cluster_tail_nok_m"], 2),
                    "thorough": figures_payload["r3_c2_bergen_surge_nok_m"],
                },
            },
            {
                "id": "R4",
                "name": "Ytre Sogn Minus Hardanger Inner Fjord 2027 Aggregate Treaty Recovery Spread (C3)",
                "graded_as": "Component 3",
                "figure": "r4_c3_sogn_hard_spread_nok_m",
                "depends": ["R1"],
                "precedent": ["L21", "N22", "L02"],
                "golden": figures_payload["r4_c3_sogn_hard_spread_nok_m"],
                "band": c3_b,
                "partly": [round(c3_b[0] - 3.5, 2), round(c3_b[1] + 3.5, 2)],
                "passes": {
                    "quick": round(dir_f["C3_sogn_minus_hard_treaty_spread_nok_m"], 2),
                    "careful": round(rig_f["C3_sogn_minus_hard_treaty_spread_nok_m"], 2),
                    "thorough": figures_payload["r4_c3_sogn_hard_spread_nok_m"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit 2019-2026 Renewal, Storm-Cluster & Treaty Falsification Index (F1-F3)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L28"],
                "golden": 1.0,
                "band": [0.0, 1.8],
                "partly": [0.0, 3.0],
                "passes": {
                    "quick": round(r_dir["composite_f"], 2),
                    "careful": round(r_rig["composite_f"], 2),
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "Seven-Zone Projected 2027 Solvency-II Net Catastrophe Capital Margins (NOK M)",
                "graded_as": "Ask 1",
                "figure": "r6_zone_margins",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_zone_margins"],
                "bands": zone_bands,
                "passes": {
                    "quick": {z: round(dir_m[z], 2) for z in analysis.ZONES},
                    "careful": {z: round(rig_m[z], 2) for z in analysis.ZONES},
                    "thorough": figures_payload["r6_zone_margins"],
                },
            },
            {
                "id": "R7",
                "name": "Capital Injection, Adequate, Full-Portfolio Means & Total Capital Shortfall",
                "graded_as": "Ask 2",
                "figure": "r7_portfolio_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "injection_group_mean_nok_m": [round(bands["A_injection_group_mean_nok_m"][0], 2), round(bands["A_injection_group_mean_nok_m"][1], 2)],
                    "adequate_group_mean_nok_m": [round(bands["A_adequate_group_mean_nok_m"][0], 2), round(bands["A_adequate_group_mean_nok_m"][1], 2)],
                    "portfolio_mean_margin_nok_m": [round(bands["A_portfolio_mean_margin_nok_m"][0], 2), round(bands["A_portfolio_mean_margin_nok_m"][1], 2)],
                    "total_capital_shortfall_nok_m": [round(bands["A_total_capital_shortfall_nok_m"][0], 2), round(bands["A_total_capital_shortfall_nok_m"][1], 2)],
                },
                "passes": {"quick": _r7(dir_f), "careful": _r7(rig_f), "thorough": r7_subtotals},
            },
            {
                "id": "R8",
                "name": "2027 Zonal Solvency-II Adequacy Tier & Pre-Winter Capital Injection Slate",
                "graded_as": "Recommendation",
                "figure": "r8_tier_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {"quick": _tier_list(dir_m), "careful": _tier_list(rig_m), "thorough": g_ans},
            },
        ],
        "hints": [
            {"sentence": "Pending 2027 coastal policies in Ytre Sogn reset both multi-year CPI inflation and low-elevation (<3.50m NN2000) storm-surge deductibles at maturity across D3+D6.", "rescues": ["R2"]},
            {"sentence": "Winter North Sea cyclones amplify losses nonlinearly across convex surge heights and 14-day Rossby-wave storm-cluster saturation across D1+D4+D5.", "rescues": ["R3"]},
            {"sentence": "Early-winter outer-coast storms exhaust the shared 85M deductible / 185M regional aggregate treaty chronologically before late-winter inner-fjord storms arrive across D2+D5+D6.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden", "answer": g_ans, "golden": True},
            {"name": "S1 lost alone", "answer": _tier_list(lattice["S1"]["members"])},
            {"name": "S2 lost alone", "answer": _tier_list(lattice["S2"]["members"])},
            {"name": "S3 lost alone", "answer": _tier_list(lattice["S3"]["members"])},
            {"name": "S1+S2 lost", "answer": _tier_list(lattice["S1+S2"]["members"])},
            {"name": "S1+S3 lost", "answer": _tier_list(lattice["S1+S3"]["members"])},
            {"name": "S2+S3 lost", "answer": _tier_list(lattice["S2+S3"]["members"])},
            {"name": "reflex route", "answer": _tier_list(rig_m)},
            {"name": "direct route", "answer": _tier_list(dir_m)},
            {"name": "run_generous", "answer": _tier_list(gen_m)},
            {"name": "run_hedge", "answer": _tier_list(hdg_m)},
            {"name": "run_cutoff", "answer": _tier_list(cut_m)},
            {"name": "ofs_S1_cpi_only", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
            {"name": "ofs_S2_unclustered_power", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
            {"name": "ofs_S3_severity_desc", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [
                {"name": k, "answer": _tier_list({z: v[f"A_{z.replace('-', '_')}"] for z in analysis.ZONES})}
                for k, v in res["oat_variants"].items()
            ],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _tier_list(lattice["S1"]["members"])},
                {"name": "S2 lost alone", "answer": _tier_list(lattice["S2"]["members"])},
                {"name": "S3 lost alone", "answer": _tier_list(lattice["S3"]["members"])},
                {"name": "reflex route", "answer": _tier_list(rig_m)},
                {"name": "direct route", "answer": _tier_list(dir_m)},
                {"name": "run_generous", "answer": _tier_list(gen_m)},
                {"name": "run_hedge", "answer": _tier_list(hdg_m)},
                {"name": "run_cutoff", "answer": _tier_list(cut_m)},
                {"name": "ofs_S1_cpi_only", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
                {"name": "ofs_S2_unclustered_power", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
                {"name": "ofs_S3_severity_desc", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Staggered pending 2027 renewal CPI inflation & low-elevation deductible reset uplift",
                    "kind": "stump",
                    "precedent": ["N03", "N12", "L09"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Convex power-law storm-surge damage & 14-day Rossby-wave storm-cluster saturation amplification",
                    "kind": "stump",
                    "precedent": ["L34", "L39", "N31"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Chronological cross-zone shared aggregate catastrophe treaty exhaustion replay",
                    "kind": "stump",
                    "precedent": ["L21", "N22", "L02"],
                    "dropped": {"answer": _tier_list(lattice["S3"]["members"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S2"]["members"]), "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH}.")
    print("Golden summary:", {z: round(gold_m[z], 2) for z in priority_order})
    print("Min margin:", figures_payload["min_margin_zone"], round(figures_payload["min_margin_nok_m"], 2))
    print("Perturbation flips:", {k: v["n_flips"] for k, v in perturbations.items()})


if __name__ == "__main__":
    compute_all()
