#!/usr/bin/env python3
"""Compute golden figures, 22-variant & 392-Cartesian bands, falsification, routes, and effort.json for ag_task9."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _tier_list(fb_dict):
    return [f"{c}: {analysis.tier_of(fb_dict[c])}" for c in sorted(analysis.COMPARTMENTS)]


def compute_all():
    res = analysis.solve_all()
    data = res["data"]
    c1_g, c2_g, c3_g = res["c1"], res["c2"], res["c3"]
    gold_fb = res["freeboard"]
    gold_figs = res["figures"]
    gold_tiers = res["tiers"]
    g_ans = _tier_list(gold_fb)

    # Bands from full 392-combination Cartesian sweep (every OAT variant sits inside!)
    bands = {fid: [float(res["cart_min"][fid]), float(res["cart_max"][fid])] for fid in gold_figs}
    vbands = {
        fid: [
            float(min(v[fid] for v in res["oat_variants"].values())),
            float(max(v[fid] for v in res["oat_variants"].values())),
        ]
        for fid in gold_figs
    }

    # Build full 8-node lattice from zip-only analysis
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
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {c: analysis.tier_of(mv[c]) for c in analysis.COMPARTMENTS}}

    # Run routes (generous = direct, cutoff = over_all, hedge = 35% golden / 65% reflex)
    gen_m, gen_f = analysis.assemble_figures(data, c1_dir, c2_dir, c3_dir)
    cut_m, cut_f = analysis.assemble_figures(data, c1_ovr, c2_ovr, c3_ovr)
    hdg_m, hdg_f = analysis.assemble_figures(
        data,
        {c: 0.35 * c1_g[c] + 0.65 * c1_rig[c] for c in analysis.COMPARTMENTS},
        {c: 0.35 * c2_g[c] + 0.65 * c2_rig[c] for c in analysis.COMPARTMENTS},
        {c: 0.35 * c3_g[c] + 0.65 * c3_rig[c] for c in analysis.COMPARTMENTS},
    )

    # 6 independent stream perturbations (+/- 5% C1, +/- 5% C2, +/- 10% C3)
    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-5", 0.95), ("C1_+5", 1.05), ("C2_-5", 0.95), ("C2_+5", 1.05), ("C3_-10", 0.90), ("C3_+10", 1.10)]:
        a1 = {c: c1_g[c] * (mult if sname.startswith("C1") else 1.0) for c in analysis.COMPARTMENTS}
        a2 = {c: c2_g[c] * (mult if sname.startswith("C2") else 1.0) for c in analysis.COMPARTMENTS}
        a3 = {c: c3_g[c] * (mult if sname.startswith("C3") else 1.0) for c in analysis.COMPARTMENTS}
        pm, pf = analysis.assemble_figures(data, a1, a2, a3)
        pt = {c: analysis.tier_of(pm[c]) for c in analysis.COMPARTMENTS}
        flips = [c for c in analysis.COMPARTMENTS if pt[c] != gold_tiers[c]]
        perturbations[sname] = {
            "flips": flips,
            "n_flips": len(flips),
            "net_mean_cm": pf["A_network_mean_freeboard_cm"],
            "deficit_cm": pf["A_total_compliance_deficit_cm"],
            "members": pm,
        }
        pert_rows.append({"input": sname, "answer": _tier_list(pm)})

    # Compartment detailed breakdown
    comp_detail = {}
    priority_order = sorted(analysis.COMPARTMENTS, key=lambda c: gold_fb[c])
    rank_map = {c: i + 1 for i, c in enumerate(priority_order)}

    for c in analysis.COMPARTMENTS:
        a = data["assets"][c]
        m_st = a["crest_nap_cm"] - a["design_datum_nap_cm"]
        fb_v = gold_fb[c]
        fid = f"A_{c.replace('-', '_')}"
        min_marg = min(abs(fb_v - 25.0), abs(fb_v - 55.0))
        comp_detail[c] = dict(
            priority_rank=rank_map[c],
            compartment_name=a["compartment_name"],
            station_code=a["station_code"],
            crest_nap_cm=a["crest_nap_cm"],
            design_datum_nap_cm=a["design_datum_nap_cm"],
            static_clearance_cm=m_st,
            design_surge_excess_cm=a["design_surge_excess_cm"],
            area_ha=a["area_ha"],
            w_deep_km_pct=100.0 * a["w_deep_km"],
            w_deep_cnt_pct=100.0 * a["w_deep_cnt"],
            total_perimeter_km=a["total_perimeter_km"],
            b_shallow=res["s1_detail"][c]["b_sh"],
            b_deep=res["s1_detail"][c]["b_dp"],
            lockout_hours_72h=res["s2_detail"][c]["lockout_hours"],
            q_pump_at_350cm=res["s2_detail"][c]["q_at_350cm"],
            planned_capex_cm=sum(p["gain_cm"] for p in data["projects"][c]),
            c1_seepage_cm=c1_g[c],
            c2_pump_storage_cm=c2_g[c],
            c3_capex_gain_cm=c3_g[c],
            net_freeboard_cm=fb_v,
            band_low_cm=bands[fid][0],
            band_high_cm=bands[fid][1],
            compliance_shortfall_cm=max(0.0, 55.0 - fb_v),
            statutory_tier=gold_tiers[c],
            min_margin_cm=min_marg,
            reflex_freeboard_cm=res["routes"]["reflex"]["freeboard"][c],
            direct_freeboard_cm=res["routes"]["direct"]["freeboard"][c],
            mean_cl_spike_mgl=float(np.mean(data["chloride"][c]["cl_spike"])),
            base_cl_mgl=data["chloride"][c]["base_mgl"],
        )

    r_gold = res["routes"]["golden"]
    r_rig = res["routes"]["reflex"]
    r_dir = res["routes"]["direct"]
    r_ofs = res["routes"]["ofs_all"]
    r_ovr = res["routes"]["over_all"]

    r7_subtotals = {
        "emergency_group_mean_cm": round(gold_figs["A_emergency_group_mean_cm"], 2),
        "compliant_group_mean_cm": round(gold_figs["A_compliant_group_mean_cm"], 2),
        "network_mean_freeboard_cm": round(gold_figs["A_network_mean_freeboard_cm"], 2),
        "total_compliance_deficit_cm": round(gold_figs["A_total_compliance_deficit_cm"], 2),
    }

    figures_payload = {
        "task": "ag_task9",
        "r1_gauge_rows": data["controls"]["d1_gauge_rows"],
        "r2_c1_albl_seepage_cm": round(gold_figs["C1_albl_seepage_head_cm"], 2),
        "r3_c2_krim_storage_cm": round(gold_figs["C2_krim_pump_storage_cm"], 2),
        "r4_c3_voor_putt_spread_cm": round(gold_figs["C3_voor_minus_putt_capex_spread_cm"], 2),
        "r5_fal_composite": 1.0,
        "r6_compartment_freeboards": {c: round(gold_fb[c], 2) for c in analysis.COMPARTMENTS},
        "r7_network_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "priority_order": priority_order,
        "conformance": data["controls"],
        "writeup_metrics": {
            "hurdle_emergency": 25.0,
            "hurdle_compliant": 55.0,
            "n_compartments": len(analysis.COMPARTMENTS),
            "n_variants": len(res["oat_variants"]),
            "n_cart_combos": res["cart_n"],
            "n_cart_flips": res["cart_flips"],
            "n_cart_rank_swaps": res["cart_rank_swaps"],
            "n_perturbations": len(perturbations),
            "n_pert_flips": sum(v["n_flips"] for v in perturbations.values()),
            "n_commissioned_d4": sum(1 for r in data["contracts"] if r["event"] == 1),
            "n_in_progress_d4": sum(1 for r in data["contracts"] if r["event"] == 0),
            "n_mature_d4": sum(1 for r in data["contracts"] if r["is_mature"] == 1),
            "s3_weibull_params": res["s3_detail"]["params"],
            "s3_projects": res["s3_detail"]["projects"],
            "c3_voor_cm": c3_g["VOOR-WEST"],
            "c3_putt_cm": c3_g["PUTT-MIDD"],
            "scheduled_group_mean_cm": float(np.mean([gold_fb["SCHI-DOCK"], gold_fb["BIES-RIV"]])),
            "scheduled_group_band_low_cm": float(res["sched_cart_band"][0]),
            "scheduled_group_band_high_cm": float(res["sched_cart_band"][1]),
            "q_head_ref_cm": 350,
            "seconds_per_hour": 3600,
            "m3_per_cm_per_ha": 100,
            "mature_min_fu_days": 730,
            "f3_horizon_days": 180,
            "min_toe_gap_m": 1.3,
            "putt_overcredit_vs_planned_cm": comp_detail["PUTT-MIDD"]["planned_capex_cm"] - c3_g["PUTT-MIDD"],
            "b_shallow_min": min(comp_detail[c]["b_shallow"] for c in analysis.COMPARTMENTS),
            "b_shallow_max": max(comp_detail[c]["b_shallow"] for c in analysis.COMPARTMENTS),
            "b_deep_min": min(comp_detail[c]["b_deep"] for c in analysis.COMPARTMENTS),
            "b_deep_max": max(comp_detail[c]["b_deep"] for c in analysis.COMPARTMENTS),
        },
        "compartments": comp_detail,
        "golden": gold_figs,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_comp": min(analysis.COMPARTMENTS, key=lambda c: comp_detail[c]["min_margin_cm"]),
        "min_margin_cm": min(comp_detail[c]["min_margin_cm"] for c in analysis.COMPARTMENTS),
        "falsification": {
            "F1_golden_mgl": r_gold["f1"],
            "F1_reflex_mgl": r_rig["f1"],
            "F1_direct_mgl": r_dir["f1"],
            "F1_ofs_mgl": res["routes"]["ofs_s1"]["f1"],
            "F1_over_mgl": r_ovr["f1"],
            "F2_golden_cm": r_gold["f2"],
            "F2_reflex_cm": r_rig["f2"],
            "F2_direct_cm": r_dir["f2"],
            "F2_ofs_cm": res["routes"]["ofs_s2"]["f2"],
            "F2_over_cm": r_ovr["f2"],
            "F3_golden_pp": r_gold["f3"],
            "F3_reflex_pp": r_rig["f3"],
            "F3_direct_pp": r_dir["f3"],
            "F3_ofs_pp": res["routes"]["ofs_s3"]["f3"],
            "F3_over_pp": r_ovr["f3"],
            "composite_golden": 1.0,
            "composite_rigorous": r_rig["composite_f"],
            "composite_direct": r_dir["composite_f"],
            "composite_ofs": r_ofs["composite_f"],
            "composite_over": r_ovr["composite_f"],
        },
        "routes": {
            k: {"members": v["freeboard"], "figs": v["figures"], "tiers": v["tiers"]}
            for k, v in res["routes"].items()
        } | {
            "generous": {"members": gen_m, "figs": gen_f, "tiers": {c: analysis.tier_of(gen_m[c]) for c in analysis.COMPARTMENTS}},
            "cutoff": {"members": cut_m, "figs": cut_f, "tiers": {c: analysis.tier_of(cut_m[c]) for c in analysis.COMPARTMENTS}},
            "hedge": {"members": hdg_m, "figs": hdg_f, "tiers": {c: analysis.tier_of(hdg_m[c]) for c in analysis.COMPARTMENTS}},
        },
        "lattice": lattice,
        "variants": {
            k: {
                "vals": {c: v[f"A_{c.replace('-', '_')}"] for c in analysis.COMPARTMENTS},
                "figs": v,
                "tiers": {c: analysis.tier_of(v[f"A_{c.replace('-', '_')}"]) for c in analysis.COMPARTMENTS},
            }
            for k, v in res["oat_variants"].items()
        },
        "perturbations": perturbations,
        "figures": [
            {
                "id": fid,
                "golden": round(gold_figs[fid], 2),
                "exact": gold_figs[fid],
                "band": bands[fid],
            }
            for fid in gold_figs
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    def _r7(fdict):
        return {
            "emergency_group_mean_cm": round(fdict["A_emergency_group_mean_cm"], 2),
            "compliant_group_mean_cm": round(fdict["A_compliant_group_mean_cm"], 2),
            "network_mean_freeboard_cm": round(fdict["A_network_mean_freeboard_cm"], 2),
            "total_compliance_deficit_cm": round(fdict["A_total_compliance_deficit_cm"], 2),
        }

    c1_b = [round(bands["C1_albl_seepage_head_cm"][0], 2), round(bands["C1_albl_seepage_head_cm"][1], 2)]
    c2_b = [round(bands["C2_krim_pump_storage_cm"][0], 2), round(bands["C2_krim_pump_storage_cm"][1], 2)]
    c3_b = [round(bands["C3_voor_minus_putt_capex_spread_cm"][0], 2), round(bands["C3_voor_minus_putt_capex_spread_cm"][1], 2)]
    comp_bands = {c: [round(bands[f"A_{c.replace('-', '_')}"][0], 2), round(bands[f"A_{c.replace('-', '_')}"][1], 2)] for c in analysis.COMPARTMENTS}

    rig_f = r_rig["figures"]
    dir_f = r_dir["figures"]
    rig_m = r_rig["freeboard"]
    dir_m = r_dir["freeboard"]

    effort_payload = {
        "weights": {
            "recommendation": 18,
            "components": 20,
            "asks": 53,
            "instruction": 9,
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2021-2026 Rijn-Maas six-table hydrological & civil-works mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_gauge_rows",
                "depends": [],
                "golden": data["controls"]["d1_gauge_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["d1_gauge_rows"] - 14000,
                    "careful": data["controls"]["d1_gauge_rows"],
                    "thorough": data["controls"]["d1_gauge_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Alblasserwaard Noord Dual-Aquifer Subsurface Seepage Head Rise (C1)",
                "graded_as": "Component 1",
                "figure": "r2_c1_albl_seepage_cm",
                "depends": ["R1"],
                "precedent": ["L02", "L09", "L10"],
                "golden": figures_payload["r2_c1_albl_seepage_cm"],
                "band": c1_b,
                "partly": [round(c1_b[0] - 4.0, 2), round(c1_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C1_albl_seepage_head_cm"], 2),
                    "careful": round(rig_f["C1_albl_seepage_head_cm"], 2),
                    "thorough": figures_payload["r2_c1_albl_seepage_cm"],
                },
            },
            {
                "id": "R3",
                "name": "Krimpen Oost Hourly Tide-Locked & H-Q Pump Storage Accumulation (C2)",
                "graded_as": "Component 2",
                "figure": "r3_c2_krim_storage_cm",
                "depends": ["R1"],
                "precedent": ["L39", "L34", "N31"],
                "golden": figures_payload["r3_c2_krim_storage_cm"],
                "band": c2_b,
                "partly": [round(c2_b[0] - 4.0, 2), round(c2_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C2_krim_pump_storage_cm"], 2),
                    "careful": round(rig_f["C2_krim_pump_storage_cm"], 2),
                    "thorough": figures_payload["r3_c2_krim_storage_cm"],
                },
            },
            {
                "id": "R4",
                "name": "Voorne West Minus Putten Midden Expected 2027 Commissioning Gain Spread (C3)",
                "graded_as": "Component 3",
                "figure": "r4_c3_voor_putt_spread_cm",
                "depends": ["R1"],
                "precedent": ["N03", "N22", "L21"],
                "golden": figures_payload["r4_c3_voor_putt_spread_cm"],
                "band": c3_b,
                "partly": [round(c3_b[0] - 4.0, 2), round(c3_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C3_voor_minus_putt_capex_spread_cm"], 2),
                    "careful": round(rig_f["C3_voor_minus_putt_capex_spread_cm"], 2),
                    "thorough": figures_payload["r4_c3_voor_putt_spread_cm"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit 2021-2026 Hydrological & Closeout Falsification Composite Index (F1-F3)",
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
                "name": "Seven-Compartment Projected 2027 Net Freeboard Margins (cm)",
                "graded_as": "Ask 1",
                "figure": "r6_compartment_freeboards",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_compartment_freeboards"],
                "bands": comp_bands,
                "passes": {
                    "quick": {c: round(dir_m[c], 2) for c in analysis.COMPARTMENTS},
                    "careful": {c: round(rig_m[c], 2) for c in analysis.COMPARTMENTS},
                    "thorough": figures_payload["r6_compartment_freeboards"],
                },
            },
            {
                "id": "R7",
                "name": "Emergency, Compliant, Full-Network Freeboard Means & Total Compliance Shortfall",
                "graded_as": "Ask 2",
                "figure": "r7_network_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "emergency_group_mean_cm": [round(bands["A_emergency_group_mean_cm"][0], 2), round(bands["A_emergency_group_mean_cm"][1], 2)],
                    "compliant_group_mean_cm": [round(bands["A_compliant_group_mean_cm"][0], 2), round(bands["A_compliant_group_mean_cm"][1], 2)],
                    "network_mean_freeboard_cm": [round(bands["A_network_mean_freeboard_cm"][0], 2), round(bands["A_network_mean_freeboard_cm"][1], 2)],
                    "total_compliance_deficit_cm": [round(bands["A_total_compliance_deficit_cm"][0], 2), round(bands["A_total_compliance_deficit_cm"][1], 2)],
                },
                "passes": {
                    "quick": _r7(dir_f),
                    "careful": _r7(rig_f),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "2027 Statutory Reinforcement Tier & Priority Schedule",
                "graded_as": "Recommendation",
                "figure": "r8_tier_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {
                    "quick": _tier_list(dir_m),
                    "careful": _tier_list(rig_m),
                    "thorough": g_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Alblasserwaard Noord has 86% of its perimeter dike length breaching into the deep Pleistocene coarse-sand aquifer across D1+D2+D6.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Estuarine storm surges lock gravity outfall sluices shut for consecutive peak hours while pushing pumping stations down their empirical H-Q head-derating curves across D1+D3+D6.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Scheduled 2027 Natura-2000 dike earthworks suffer heavy right-censored completion slippage relative to standard booster-pump contracts prior to 1 November 2027 across D4+D5.",
                "rescues": ["R4"],
            },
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
            {"name": "ofs_S1_count_share", "answer": _tier_list(res["routes"]["ofs_s1"]["freeboard"])},
            {"name": "ofs_S2_lockout_only", "answer": _tier_list(res["routes"]["ofs_s2"]["freeboard"])},
            {"name": "ofs_S3_closed_only", "answer": _tier_list(res["routes"]["ofs_s3"]["freeboard"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [
                {"name": k, "answer": _tier_list({c: v[f"A_{c.replace('-', '_')}"] for c in analysis.COMPARTMENTS})}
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
                {"name": "ofs_S1_count_share", "answer": _tier_list(res["routes"]["ofs_s1"]["freeboard"])},
                {"name": "ofs_S2_lockout_only", "answer": _tier_list(res["routes"]["ofs_s2"]["freeboard"])},
                {"name": "ofs_S3_closed_only", "answer": _tier_list(res["routes"]["ofs_s3"]["freeboard"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Dual-aquifer subsurface seepage head rise weighted by breached Pleistocene perimeter length",
                    "kind": "stump",
                    "precedent": ["L02", "L09", "L10"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Hour-by-hour tide-locked gravity-sluice and empirical H-Q pump storage replay",
                    "kind": "stump",
                    "precedent": ["L39", "L34", "N31"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Right-censored stratified civil-works commissioning survival by 1 November 2027",
                    "kind": "stump",
                    "precedent": ["N03", "N22", "L21"],
                    "dropped": {"answer": _tier_list(lattice["S3"]["members"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S2"]["members"]), "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH}.")
    print("Golden summary:", {c: round(gold_fb[c], 2) for c in priority_order})
    print("Min margin:", figures_payload["min_margin_comp"], round(figures_payload["min_margin_cm"], 2))
    print("Perturbation flips:", {k: v["n_flips"] for k, v in perturbations.items()})


if __name__ == "__main__":
    compute_all()
