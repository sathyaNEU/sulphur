#!/usr/bin/env python3
"""Emit ag_task10/generator/figures.json and ag_task10/generator/effort.json from pack-native analysis.py."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
sys.path.insert(0, HERE)

import analysis  # noqa: E402


def build_results():
    res = analysis.run_all(TARGET_DIR)
    d = res["data"]
    r_gold = res["routes"]["golden"]
    r_ref = res["routes"]["reflex"]
    r_rig = res["routes"]["rigorous"]
    r_dir = res["routes"]["direct"]
    r_d1 = res["routes"]["drop_S1"]
    r_d2 = res["routes"]["drop_S2"]
    r_d3 = res["routes"]["drop_S3"]
    r_f1 = res["routes"]["fix_S1"]
    r_f2 = res["routes"]["fix_S2"]
    r_f3 = res["routes"]["fix_S3"]

    desc_order = sorted(analysis.ZONES, key=lambda z: -r_gold["margins"][z])
    gold_m = r_gold["margins"]
    gold_f = r_gold["figures"]
    gold_tiers = r_gold["tiers"]

    bands = {}
    for k, vals in res["cart_figs"].items():
        bands[k] = [float(min(vals)), float(max(vals))]

    zone_detail = {}
    for z in analysis.ZONES:
        m = gold_m[z]
        lo, hi = bands[f"A_{z.replace('-', '_')}"]
        min_dist = min(abs(m - analysis.HURDLE_INJ), abs(m - analysis.HURDLE_ADQ))
        ew = res["est_w"][z]
        cw = d["cadastre_w"][z]
        zone_detail[z] = {
            "zone_name": d["zone_names"][z],
            "gauge_code": d["zone_gauges"][z],
            "active_policies": int(d["pol_active_counts"][z]),
            "insured_floor_ksqm": round(d["insured_ksqm"][z], 3),
            "active_sum_insured_nok_m": round(d["active_si_m"][z], 3),
            "allocated_capital_nok_m": float(d["alloc_cap"][z]),
            "design_h200_m": float(d["design_h200"][z]),
            "est_w0_pct": round(100.0 * float(ew[0]), 2),
            "est_w1_pct": round(100.0 * float(ew[1]), 2),
            "est_w2_pct": round(100.0 * float(ew[2]), 2),
            "cad_w0_pct": round(100.0 * float(cw[0]), 2),
            "cad_w1_pct": round(100.0 * float(cw[1]), 2),
            "cad_w2_pct": round(100.0 * float(cw[2]), 2),
            "dmg_200_ksqm": float(r_gold["dmg200"][z]),
            "unit_cost_200_k": float(r_gold["uc200"][z]),
            "base_cost_k": float(res["s2_params"][analysis.Z_IDX[z]]),
            "gross_loss_200_m": float(r_gold["gross"][z]),
            "treaty_recovery_200_m": float(r_gold["treaty_z"][z]),
            "net_margin_m": float(m),
            "band_low_m": float(lo),
            "band_high_m": float(hi),
            "shortfall_m": float(max(0.0, -m)),
            "min_margin_m": float(min_dist),
            "adequacy_tier": gold_tiers[z],
            "rigorous_margin_m": float(r_rig["margins"][z]),
            "reflex_margin_m": float(r_ref["margins"][z]),
        }

    s2p = res["s2_params"]
    K_hat = float(s2p[analysis.N_ZONES])
    beta_hat = float(s2p[analysis.N_ZONES + 1])
    ds_mult_200 = 1.0 + beta_hat * max(0.0, res["R200_g"] - K_hat) / K_hat

    fl = res["falsification"]
    g_call = [f"{z}: {gold_tiers[z]}" for z in analysis.ZONES]

    payload = {
        "task": "ag_task10",
        "architecture": "v2",
        "r1_pol_active_total": d["controls"]["pol_active_total"],
        "r2_c1_sogn_dmg_ksqm": round(gold_f["C1_sogn_dmg_ksqm"], 2),
        "r3_c2_bergen_unit_cost_k": round(gold_f["C2_bergen_unit_cost_k"], 2),
        "r4_c3_remaining_treaty_m": round(gold_f["C3_remaining_treaty_m"], 2),
        "r5_falsification_sum": round(fl["golden"]["sum"], 2),
        "r6_zone_margins": {z: round(gold_m[z], 2) for z in analysis.ZONES},
        "r7_portfolio_subtotals": {
            "portfolio_mean_margin_m": round(gold_f["A_portfolio_mean_margin_m"], 2),
            "total_shortfall_m": round(gold_f["A_total_shortfall_m"], 2),
        },
        "r8_adequacy_call": g_call,
        "desc_order": desc_order,
        "conformance": d["controls"],
        "fitted_params": {
            "K_contractor_ksqm": round(K_hat, 2),
            "beta_demand_surge": round(beta_hat, 4),
            "ds_multiplier_200": round(ds_mult_200, 4),
            "R200_total_ksqm": round(res["R200_g"], 2),
            "total_gross_surge_m": round(r_gold["tot_gross"], 2),
            "e_inland_cond_m": round(r_gold["e_inland"], 2),
            "e_inland_uncond_m": round(r_ref["e_inland"], 2),
            "e_inland_linear_m": round(r_rig["e_inland"], 2),
            "inland_consumed_m": round(max(0.0, r_gold["e_inland"] - d["treaty_attach"]), 2),
            "base_cost_by_zone": {z: round(float(s2p[analysis.Z_IDX[z]]), 3) for z in analysis.ZONES},
        },
        "writeup_metrics": {
            "hurdle_inj": analysis.HURDLE_INJ,
            "hurdle_adq": analysis.HURDLE_ADQ,
            "treaty_attach": d["treaty_attach"],
            "treaty_limit": d["treaty_limit"],
            "design_nao": d["design_nao"],
            "n_zones": analysis.N_ZONES,
            "n_variants": len(res["oat_variants"]),
            "n_cart_combos": res["cart_n"],
            "n_cart_flips": res["cart_flips"],
            "n_cart_rank_swaps": res["cart_rank_swaps"],
            "n_perturbations": len(res["perturbations"]),
            "n_pert_flips": sum(v["n_flips"] for v in res["perturbations"].values()),
            "snapshot_year": 2026,
            "f1_surge_cut_m": 2.30,
            "f2_basin_cut_ksqm": 55,
            "f3_nao_cut": 1.70,
            "band_edges": [0, 1.5, 3.0, 5.0],
            "sogn_rig_c1_ksqm": float(r_rig["dmg200"]["SOGN-YTRE"]),
            "sogn_ref_c1_ksqm": float(r_ref["dmg200"]["SOGN-YTRE"]),
            "sogn_ofs_c1_ksqm": float(res["routes"]["ofs_S1"]["dmg200"]["SOGN-YTRE"]),
            "bergen_rig_c2_k": float(r_rig["uc200"]["BERGEN-S"]),
            "bergen_ref_c2_k": float(r_ref["uc200"]["BERGEN-S"]),
            "bergen_ofs_c2_k": float(res["routes"]["ofs_S2"]["uc200"]["BERGEN-S"]),
            "treaty_rig_c3_m": float(r_rig["rem_pool"]),
            "treaty_ref_c3_m": float(r_ref["rem_pool"]),
            "treaty_ofs_c3_m": float(res["routes"]["ofs_S3"]["rem_pool"]),
        },
        "zones": zone_detail,
        "golden": gold_f,
        "bands": bands,
        "tiers": gold_tiers,
        "min_margin_zone": min(analysis.ZONES, key=lambda z: zone_detail[z]["min_margin_m"]),
        "min_margin_m": min(zone_detail[z]["min_margin_m"] for z in analysis.ZONES),
        "falsification": {
            "F1_gold": fl["golden"]["f1"], "F1_rig": fl["rigorous"]["f1"], "F1_ref": fl["reflex"]["f1"], "F1_ofs": fl["ofs"]["f1"],
            "F2_gold": fl["golden"]["f2"], "F2_rig": fl["rigorous"]["f2"], "F2_ref": fl["reflex"]["f2"], "F2_ofs": fl["ofs"]["f2"],
            "F3_gold": fl["golden"]["f3"], "F3_rig": fl["rigorous"]["f3"], "F3_ref": fl["reflex"]["f3"], "F3_ofs": fl["ofs"]["f3"],
            "sum_golden": fl["golden"]["sum"], "sum_rigorous": fl["rigorous"]["sum"],
            "sum_reflex": fl["reflex"]["sum"], "sum_ofs": fl["ofs"]["sum"],
            "sum_cutoff": fl["cutoff"]["sum"], "sum_over": fl["over"]["sum"],
        },
        "routes": {
            k: {"members": v["margins"], "figs": v["figures"], "tiers": v["tiers"]}
            for k, v in res["routes"].items()
        },
        "variants": {
            k: {"margins": {z: round(v["margins"][z], 2) for z in analysis.ZONES}, "tiers": v["tiers"]}
            for k, v in res["oat_variants"].items()
        },
        "perturbations": res["perturbations"],
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    def _call_of(rt):
        return [f"{z}: {rt['tiers'][z]}" for z in analysis.ZONES]

    def _r7(fdict):
        return {
            "portfolio_mean_margin_m": round(fdict["A_portfolio_mean_margin_m"], 2),
            "total_shortfall_m": round(fdict["A_total_shortfall_m"], 2),
        }

    c1_b = [round(bands["C1_sogn_dmg_ksqm"][0], 2), round(bands["C1_sogn_dmg_ksqm"][1], 2)]
    c2_b = [round(bands["C2_bergen_unit_cost_k"][0], 2), round(bands["C2_bergen_unit_cost_k"][1], 2)]
    c3_b = [round(bands["C3_remaining_treaty_m"][0], 2), round(bands["C3_remaining_treaty_m"][1], 2)]
    z_bands = {z: [round(bands[f"A_{z.replace('-', '_')}"][0], 2), round(bands[f"A_{z.replace('-', '_')}"][1], 2)] for z in analysis.ZONES}
    hdg_m = {z: 0.5 * gold_m[z] + 0.5 * r_ref["margins"][z] for z in analysis.ZONES}
    hdg_call = [f"{z}: {analysis.tier_name(hdg_m[z])}" for z in analysis.ZONES]
    pert_rows = [
        {"name": k, "answer": [f"{z}: {analysis.tier_name(v['margins'][z])}" for z in analysis.ZONES]}
        for k, v in res["perturbations"].items()
    ]

    effort = {
        "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
        "results": [
            {
                "id": "R1", "name": "Conformed 2008-2026 Six-Table Coastal Catastrophe Archive",
                "graded_as": "Step-by-Step", "figure": "r1_pol_active_total", "depends": [],
                "golden": d["controls"]["pol_active_total"], "exact": True,
                "passes": {"quick": d["controls"]["pol_active_total"] - 950, "careful": d["controls"]["pol_active_total"], "thorough": d["controls"]["pol_active_total"]},
            },
            {
                "id": "R2", "name": "Ytre Sogn Blind Elevation-Band Deconvolved 1-in-200 Inundated Area (C1)",
                "graded_as": "Component 1", "figure": "r2_c1_sogn_dmg_ksqm", "depends": ["R1"], "precedent": ["L02", "L09", "L58"],
                "golden": payload["r2_c1_sogn_dmg_ksqm"], "band": c1_b,
                "partly": [round(c1_b[0] - 1.5, 2), round(c1_b[1] + 1.5, 2)],
                "passes": {"quick": round(r_dir["figures"]["C1_sogn_dmg_ksqm"], 2), "careful": round(r_ref["figures"]["C1_sogn_dmg_ksqm"], 2), "thorough": payload["r2_c1_sogn_dmg_ksqm"]},
            },
            {
                "id": "R3", "name": "Bergen South Simultaneous Regional Contractor Unit Repair Cost (C2)",
                "graded_as": "Component 2", "figure": "r3_c2_bergen_unit_cost_k", "depends": ["R1"], "precedent": ["N03", "L21", "L57"],
                "golden": payload["r3_c2_bergen_unit_cost_k"], "band": c2_b,
                "partly": [round(c2_b[0] - 0.35, 2), round(c2_b[1] + 0.35, 2)],
                "passes": {"quick": round(r_dir["figures"]["C2_bergen_unit_cost_k"], 2), "careful": round(r_ref["figures"]["C2_bergen_unit_cost_k"], 2), "thorough": payload["r3_c2_bergen_unit_cost_k"]},
            },
            {
                "id": "R4", "name": "Positive-NAO Regime Remaining Coastal-Surge Aggregate Treaty Pool (C3)",
                "graded_as": "Component 3", "figure": "r4_c3_remaining_treaty_m", "depends": ["R1"], "precedent": ["L34", "L39", "L48"],
                "golden": payload["r4_c3_remaining_treaty_m"], "band": c3_b,
                "partly": [round(c3_b[0] - 8.0, 2), round(c3_b[1] + 8.0, 2)],
                "passes": {"quick": round(r_dir["figures"]["C3_remaining_treaty_m"], 2), "careful": round(r_ref["figures"]["C3_remaining_treaty_m"], 2), "thorough": payload["r4_c3_remaining_treaty_m"]},
            },
            {
                "id": "R5", "name": "Indirect Stratified Storm, Cyclone-Cost, and High-NAO Falsification (F1-F3)",
                "graded_as": "Step-by-Step", "figure": "r5_falsification_sum", "depends": ["R2", "R3", "R4"], "precedent": ["L28"],
                "golden": payload["r5_falsification_sum"], "band": [0.0, 8.0], "partly": [0.0, 18.0],
                "passes": {"quick": round(fl["reflex"]["sum"] * 1.8, 2), "careful": round(fl["reflex"]["sum"], 2), "thorough": payload["r5_falsification_sum"]},
            },
            {
                "id": "R6", "name": "Seven-Zone Projected 2027 Net Catastrophe Capital Margins",
                "graded_as": "Ask 1", "figure": "r6_zone_margins", "depends": ["R2", "R3", "R4", "R5"], "precedent": ["L11", "L32", "L63"],
                "golden": payload["r6_zone_margins"], "bands": z_bands,
                "passes": {
                    "quick": {z: round(r_dir["margins"][z], 2) for z in analysis.ZONES},
                    "careful": {z: round(r_ref["margins"][z], 2) for z in analysis.ZONES},
                    "thorough": payload["r6_zone_margins"],
                },
            },
            {
                "id": "R7", "name": "Portfolio Unweighted Mean Margin and Total Solvency Capital Shortfall",
                "graded_as": "Ask 2", "figure": "r7_portfolio_subtotals", "depends": ["R2", "R3", "R4", "R6"], "precedent": ["L11", "L32", "L63"],
                "golden": payload["r7_portfolio_subtotals"],
                "bands": {
                    "portfolio_mean_margin_m": [round(bands["A_portfolio_mean_margin_m"][0], 2), round(bands["A_portfolio_mean_margin_m"][1], 2)],
                    "total_shortfall_m": [round(bands["A_total_shortfall_m"][0], 2), round(bands["A_total_shortfall_m"][1], 2)],
                },
                "passes": {"quick": _r7(r_dir["figures"]), "careful": _r7(r_ref["figures"]), "thorough": payload["r7_portfolio_subtotals"]},
            },
            {
                "id": "R8", "name": "2027 Pre-Winter Solvency Adequacy Tier Allocation Slate",
                "graded_as": "Recommendation", "figure": "r8_adequacy_call", "depends": ["R6", "R7"], "precedent": ["L11", "L32", "L63"],
                "ordered": True, "golden": g_call,
                "passes": {"quick": _call_of(r_dir), "careful": _call_of(r_ref), "thorough": g_call},
            },
        ],
        "hints": [
            {"sentence": "Mutual coastal policy exposures diverge sharply from all-insurer municipal cadastre footprints and must be deconvolved per zone across historical multi-height storms.", "rescues": ["R2"]},
            {"sentence": "Post-catastrophe contractor unit repair costs surge nonlinearly with simultaneous seven-zone regional damaged floor area rather than single-zone damage.", "rescues": ["R3"]},
            {"sentence": "Positive-NAO winter atmospheric regimes elevate pre-winter autumn inland windstorm and landslide losses that erode the shared annual aggregate catastrophe treaty before winter surge hits.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden", "answer": g_call, "golden": True},
            {"name": "S1 lost alone", "answer": _call_of(r_d1)},
            {"name": "S2 lost alone", "answer": _call_of(r_d2)},
            {"name": "S3 lost alone", "answer": _call_of(r_d3)},
            {"name": "S1 fixed alone", "answer": _call_of(r_f1)},
            {"name": "S2 fixed alone", "answer": _call_of(r_f2)},
            {"name": "S3 fixed alone", "answer": _call_of(r_f3)},
            {"name": "rigorous linear route", "answer": _call_of(r_rig)},
            {"name": "reflex cadastre route", "answer": _call_of(r_ref)},
            {"name": "direct raw mean route", "answer": _call_of(r_dir)},
            {"name": "run_cutoff", "answer": _call_of(res["routes"]["cutoff"])},
            {"name": "run_hedge", "answer": hdg_call},
            {"name": "run_generous", "answer": _call_of(res["routes"]["generous"])},
            {"name": "ofs_S1_pooled_deconv", "answer": _call_of(res["routes"]["ofs_S1"])},
            {"name": "ofs_S2_local_reg", "answer": _call_of(res["routes"]["ofs_S2"])},
            {"name": "ofs_S3_linear_nao", "answer": _call_of(res["routes"]["ofs_S3"])},
        ],
        "forcing": {
            "kind": "set", "golden_answer": g_call,
            "golden_family": [{"name": k, "answer": _call_of(v)} for k, v in res["oat_variants"].items()],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _call_of(r_d1)},
                {"name": "S2 lost alone", "answer": _call_of(r_d2)},
                {"name": "S3 lost alone", "answer": _call_of(r_d3)},
                {"name": "rigorous linear route", "answer": _call_of(r_rig)},
                {"name": "reflex cadastre route", "answer": _call_of(r_ref)},
                {"name": "direct raw mean route", "answer": _call_of(r_dir)},
                {"name": "run_cutoff", "answer": _call_of(res["routes"]["cutoff"])},
                {"name": "run_hedge", "answer": hdg_call},
                {"name": "run_generous", "answer": _call_of(res["routes"]["generous"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_call,
            "reflex_route": {"answer": _call_of(r_ref)},
            "judgments": [
                {
                    "id": "S1", "name": "Blind per-zone coastal elevation-band exposure deconvolution",
                    "kind": "stump", "precedent": ["L02", "L09", "L58"],
                    "dropped": {"answer": _call_of(r_d1), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _call_of(r_f1), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "name": "Simultaneous cross-zone regional contractor demand surge",
                    "kind": "stump", "precedent": ["N03", "L21", "L57"],
                    "dropped": {"answer": _call_of(r_d2), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _call_of(r_f2), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "name": "Positive-NAO synoptic-regime pre-winter inland treaty erosion",
                    "kind": "stump", "precedent": ["L34", "L39", "L48"],
                    "dropped": {"answer": _call_of(r_d3), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _call_of(r_f3), "results_rescued": ["R4"]},
                },
            ],
        },
    }
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)

    print(f"Wrote {os.path.join(HERE, 'figures.json')} and {os.path.join(HERE, 'effort.json')}.")
    print("Golden:", {z: round(gold_m[z], 2) for z in desc_order})
    print("Min margin:", payload["min_margin_zone"], round(payload["min_margin_m"], 2))
    print("Pert flips:", {k: v["n_flips"] for k, v in res["perturbations"].items()})


if __name__ == "__main__":
    build_results()
