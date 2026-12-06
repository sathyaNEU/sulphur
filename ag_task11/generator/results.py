#!/usr/bin/env python3
"""Compute golden figures, 18-variant & 216-Cartesian bands, falsification, routes, and effort.json for ag_task11."""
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
    return [f"{b}: {analysis.tier_of(m_dict[b])}" for b in sorted(analysis.BANNERS)]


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
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {b: analysis.tier_of(mv[b]) for b in analysis.BANNERS}}

    gen_m, gen_f = analysis.assemble_figures(data, c1_dir, c2_dir, c3_dir)
    cut_m, cut_f = analysis.assemble_figures(data, c1_ovr, c2_ovr, c3_ovr)
    hdg_m, hdg_f = analysis.assemble_figures(
        data,
        {b: 0.35 * c1_g[b] + 0.65 * c1_rig[b] for b in analysis.BANNERS},
        {b: 0.35 * c2_g[b] + 0.65 * c2_rig[b] for b in analysis.BANNERS},
        {b: 0.35 * c3_g[b] + 0.65 * c3_rig[b] for b in analysis.BANNERS},
    )

    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-5", 0.95), ("C1_+5", 1.05), ("C2_-5", 0.95), ("C2_+5", 1.05), ("C3_-10", 0.90), ("C3_+10", 1.10)]:
        a1 = {b: c1_g[b] * (mult if sname.startswith("C1") else 1.0) for b in analysis.BANNERS}
        a2 = {b: c2_g[b] * (mult if sname.startswith("C2") else 1.0) for b in analysis.BANNERS}
        a3 = {b: c3_g[b] * (mult if sname.startswith("C3") else 1.0) for b in analysis.BANNERS}
        pm, pf = analysis.assemble_figures(data, a1, a2, a3)
        pt = {b: analysis.tier_of(pm[b]) for b in analysis.BANNERS}
        flips = [b for b in analysis.BANNERS if pt[b] != gold_tiers[b]]
        perturbations[sname] = {
            "flips": flips, "n_flips": len(flips),
            "chain_mean_eur_k": pf["A_chain_mean_margin_eur_k"],
            "pos_profit_eur_k": pf["A_authorized_chain_profit_eur_k"],
            "members": pm,
        }
        pert_rows.append({"input": sname, "answer": _tier_list(pm)})

    desc_order = sorted(analysis.BANNERS, key=lambda b: gold_m[b], reverse=True)
    rank_map = {b: i + 1 for i, b in enumerate(desc_order)}
    banner_detail = {}
    for b in analysis.BANNERS:
        bm = data["banners"][b]
        mv = gold_m[b]
        fid = f"A_{b.replace('-', '_')}"
        min_marg = min(abs(mv - 0.0), abs(mv - 120.0))
        s1d = res["s1_detail"][b]
        s2d = res["s2_detail"][b]
        s3d = res["s3_detail"][b]
        banner_detail[b] = dict(
            rank=rank_map[b],
            banner_name=bm["banner_name"],
            depot_code=bm["depot_code"],
            region=bm["region"],
            fixed_fee_eur_k=bm["fixed_fee_k"],
            planned_disc=bm["planned_disc"],
            unit_margin_eur=bm["unit_margin_eur"],
            promo_weeks=bm["promo_weeks"],
            base_wk_cases=bm["base_wk_cases"],
            sh_app=bm["sh_app"],
            sh_loy=bm["sh_loy"],
            sh_cash=bm["sh_cash"],
            phys_cap_pallets=bm["phys_cap"],
            penalty_per_pallet_k=bm["penalty_k"],
            c1_iv_promo_margin_eur_k=c1_g[b],
            c2_shelftag_dilution_eur_k=c2_g[b],
            c3_staging_shortfall_eur_k=c3_g[b],
            net_promo_margin_eur_k=mv,
            band_low_eur_k=bands[fid][0],
            band_high_eur_k=bands[fid][1],
            positive_profit_eur_k=max(0.0, mv),
            authorization_tier=gold_tiers[b],
            min_margin_eur_k=min_marg,
            reflex_margin_eur_k=res["routes"]["reflex"]["margins"][b],
            direct_margin_eur_k=res["routes"]["direct"]["margins"][b],
            n_store_weeks=s1d["n_store_weeks"],
            beta_iv=s1d["beta_iv"],
            beta_ols=s1d["beta_ols"],
            beta_ols_fe=s1d["beta_ols_fe"],
            first_stage_f=s1d["first_stage_f"],
            r2_ols=s1d["r2_ols"],
            n_basket_events=s2d["n_events"],
            rate_app=s2d["rate_app"],
            rate_loy=s2d["rate_loy"],
            rate_cash=s2d["rate_cash"],
            blend_infra_rate=s2d["blend_rate"],
            f2_pred_eur=s2d["f2_pred"],
            f2_obs_eur=s2d["f2_obs"],
            total_shortfall_pallets=s3d["total_shortfall_pallets"],
            peak_export_pallets=s3d["peak_export_pallets"],
            binding_weeks=s3d["binding_weeks"],
        )

    r_gold = res["routes"]["golden"]
    r_rig = res["routes"]["reflex"]
    r_dir = res["routes"]["direct"]
    r_ofs = res["routes"]["ofs_all"]
    r_ovr = res["routes"]["over_all"]

    r7_subtotals = {
        "hold_group_mean_eur_k": round(gold_figs["A_hold_group_mean_eur_k"], 2),
        "authorize_group_mean_eur_k": round(gold_figs["A_authorize_group_mean_eur_k"], 2),
        "chain_mean_margin_eur_k": round(gold_figs["A_chain_mean_margin_eur_k"], 2),
        "authorized_chain_profit_eur_k": round(gold_figs["A_authorized_chain_profit_eur_k"], 2),
    }

    figures_payload = {
        "task": "ag_task11",
        "r1_pos_scan_rows": data["controls"]["d1_pos_scan_rows"],
        "r2_c1_wien_iv_eur_k": round(gold_figs["C1_wien_iv_promo_margin_eur_k"], 2),
        "r3_c2_graz_dilution_eur_k": round(gold_figs["C2_graz_shelftag_dilution_eur_k"], 2),
        "r4_c3_inns_staging_eur_k": round(gold_figs["C3_inns_staging_shortfall_eur_k"], 2),
        "r5_fal_composite": 1.0,
        "r6_banner_margins": {b: round(gold_m[b], 2) for b in analysis.BANNERS},
        "r7_chain_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "desc_order": desc_order,
        "conformance": data["controls"],
        "writeup_metrics": {
            "hurdle_hold": 0.0,
            "hurdle_authorize": 120.0,
            "c1_scale": analysis.C1_SCALE,
            "c2_scale": analysis.C2_SCALE,
            "n_banners": len(analysis.BANNERS),
            "n_variants": len(res["oat_variants"]),
            "n_cart_combos": res["cart_n"],
            "n_cart_flips": res["cart_flips"],
            "n_cart_rank_swaps": res["cart_rank_swaps"],
            "n_perturbations": len(perturbations),
            "n_pert_flips": sum(v["n_flips"] for v in perturbations.values()),
            "pilot_group_mean_eur_k": float(np.mean([gold_m["LINZ-DON"], gold_m["SALZ-ALP"]])),
            "pilot_group_band_low_eur_k": float(res["pilot_cart_band"][0]),
            "pilot_group_band_high_eur_k": float(res["pilot_cart_band"][1]),
            "wien_ols_c1_eur_k": float(c1_rig["WIEN-OST"]),
            "wien_ols_bias_eur_k": float(c1_rig["WIEN-OST"] - c1_g["WIEN-OST"]),
            "graz_app_c2_eur_k": float(c2_rig["GRAZ-STEI"]),
            "graz_app_bias_eur_k": float(c2_g["GRAZ-STEI"] - c2_rig["GRAZ-STEI"]),
            "graz_nonapp_share_pct": float((1.0 - data["banners"]["GRAZ-STEI"]["sh_app"]) * 100.0),
            "graz_sh_app_pct": float(data["banners"]["GRAZ-STEI"]["sh_app"] * 100.0),
            "graz_sh_loy_pct": float(data["banners"]["GRAZ-STEI"]["sh_loy"] * 100.0),
            "graz_sh_cash_pct": float(data["banners"]["GRAZ-STEI"]["sh_cash"] * 100.0),
            "graz_rate_app_pct": float(res["s2_detail"]["GRAZ-STEI"]["rate_app"] * 100.0),
            "graz_rate_loy_pct": float(res["s2_detail"]["GRAZ-STEI"]["rate_loy"] * 100.0),
            "graz_rate_cash_pct": float(res["s2_detail"]["GRAZ-STEI"]["rate_cash"] * 100.0),
            "inns_phys_c3_eur_k": float(c3_rig["INNS-TIR"]),
            "inns_weekly_trace": res["s3_detail"]["INNS-TIR"]["weekly_trace"],
            "all_weekly_traces": {b: res["s3_detail"][b]["weekly_trace"] for b in analysis.BANNERS},
        },
        "banners": banner_detail,
        "golden": gold_figs,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_banner": min(analysis.BANNERS, key=lambda b: banner_detail[b]["min_margin_eur_k"]),
        "min_margin_eur_k": min(banner_detail[b]["min_margin_eur_k"] for b in analysis.BANNERS),
        "falsification": {
            "F1_golden_lift": r_gold["f1"],
            "F1_reflex_lift": r_rig["f1"],
            "F1_direct_lift": r_dir["f1"],
            "F1_ofs_lift": res["routes"]["ofs_s1"]["f1"],
            "F1_over_lift": r_ovr["f1"],
            "F2_golden_eur": r_gold["f2"],
            "F2_reflex_eur": r_rig["f2"],
            "F2_direct_eur": r_dir["f2"],
            "F2_ofs_eur": res["routes"]["ofs_s2"]["f2"],
            "F2_over_eur": r_ovr["f2"],
            "F3_golden_pallets": r_gold["f3"],
            "F3_reflex_pallets": r_rig["f3"],
            "F3_direct_pallets": r_dir["f3"],
            "F3_ofs_pallets": res["routes"]["ofs_s3"]["f3"],
            "F3_over_pallets": r_ovr["f3"],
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
            "generous": {"members": gen_m, "figs": gen_f, "tiers": {b: analysis.tier_of(gen_m[b]) for b in analysis.BANNERS}},
            "cutoff": {"members": cut_m, "figs": cut_f, "tiers": {b: analysis.tier_of(cut_m[b]) for b in analysis.BANNERS}},
            "hedge": {"members": hdg_m, "figs": hdg_f, "tiers": {b: analysis.tier_of(hdg_m[b]) for b in analysis.BANNERS}},
        },
        "lattice": lattice,
        "variants": {
            k: {
                "vals": {b: v[f"A_{b.replace('-', '_')}"] for b in analysis.BANNERS},
                "figs": v,
                "tiers": {b: analysis.tier_of(v[f"A_{b.replace('-', '_')}"]) for b in analysis.BANNERS},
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
            "hold_group_mean_eur_k": round(fdict["A_hold_group_mean_eur_k"], 2),
            "authorize_group_mean_eur_k": round(fdict["A_authorize_group_mean_eur_k"], 2),
            "chain_mean_margin_eur_k": round(fdict["A_chain_mean_margin_eur_k"], 2),
            "authorized_chain_profit_eur_k": round(fdict["A_authorized_chain_profit_eur_k"], 2),
        }

    c1_b = [round(bands["C1_wien_iv_promo_margin_eur_k"][0], 2), round(bands["C1_wien_iv_promo_margin_eur_k"][1], 2)]
    c2_b = [round(bands["C2_graz_shelftag_dilution_eur_k"][0], 2), round(bands["C2_graz_shelftag_dilution_eur_k"][1], 2)]
    c3_b = [round(bands["C3_inns_staging_shortfall_eur_k"][0], 2), round(bands["C3_inns_staging_shortfall_eur_k"][1], 2)]
    b_bands = {b: [round(bands[f"A_{b.replace('-', '_')}"][0], 2), round(bands[f"A_{b.replace('-', '_')}"][1], 2)] for b in analysis.BANNERS}

    rig_f, dir_f = r_rig["figures"], r_dir["figures"]
    rig_m, dir_m = r_rig["margins"], r_dir["margins"]

    effort_payload = {
        "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 Alpenmilch & Feinkost six-table retail POS, commodity-cost, multi-channel, cold-store, and banner mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_pos_scan_rows",
                "depends": [],
                "golden": data["controls"]["d1_pos_scan_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["d1_pos_scan_rows"] - 7200,
                    "careful": data["controls"]["d1_pos_scan_rows"],
                    "thorough": data["controls"]["d1_pos_scan_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Wien Ost 2SLS Causal Incremental Promotional Volume Margin (C1)",
                "graded_as": "Component 1",
                "figure": "r2_c1_wien_iv_eur_k",
                "depends": ["R1"],
                "precedent": ["L09", "L10", "N12"],
                "golden": figures_payload["r2_c1_wien_iv_eur_k"],
                "band": c1_b,
                "partly": [round(c1_b[0] - 8.0, 2), round(c1_b[1] + 8.0, 2)],
                "passes": {
                    "quick": round(dir_f["C1_wien_iv_promo_margin_eur_k"], 2),
                    "careful": round(rig_f["C1_wien_iv_promo_margin_eur_k"], 2),
                    "thorough": figures_payload["r2_c1_wien_iv_eur_k"],
                },
            },
            {
                "id": "R3",
                "name": "Graz Steiermark Multi-Channel Shelf-Tag Margin Dilution (C2)",
                "graded_as": "Component 2",
                "figure": "r3_c2_graz_dilution_eur_k",
                "depends": ["R1"],
                "precedent": ["L02", "N03", "L21"],
                "golden": figures_payload["r3_c2_graz_dilution_eur_k"],
                "band": c2_b,
                "partly": [round(c2_b[0] - 4.0, 2), round(c2_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C2_graz_shelftag_dilution_eur_k"], 2),
                    "careful": round(rig_f["C2_graz_shelftag_dilution_eur_k"], 2),
                    "thorough": figures_payload["r3_c2_graz_dilution_eur_k"],
                },
            },
            {
                "id": "R4",
                "name": "Innsbruck Tirol Weekly Chilled Cold-Store Staging Shortfall Cost (C3)",
                "graded_as": "Component 3",
                "figure": "r4_c3_inns_staging_eur_k",
                "depends": ["R1"],
                "precedent": ["L34", "L39", "N31"],
                "golden": figures_payload["r4_c3_inns_staging_eur_k"],
                "band": c3_b,
                "partly": [round(c3_b[0] - 8.0, 2), round(c3_b[1] + 8.0, 2)],
                "passes": {
                    "quick": round(dir_f["C3_inns_staging_shortfall_eur_k"], 2),
                    "careful": round(rig_f["C3_inns_staging_shortfall_eur_k"], 2),
                    "thorough": figures_payload["r4_c3_inns_staging_eur_k"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit 2024-2026 IV, Channel & Stockout Falsification Diagnostics (F1-F3)",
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
                "name": "Seven-Banner Projected 2027 Net Trade-Promotion Contribution Margins (EUR k)",
                "graded_as": "Ask 1",
                "figure": "r6_banner_margins",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_banner_margins"],
                "bands": b_bands,
                "passes": {
                    "quick": {b: round(dir_m[b], 2) for b in analysis.BANNERS},
                    "careful": {b: round(rig_m[b], 2) for b in analysis.BANNERS},
                    "thorough": figures_payload["r6_banner_margins"],
                },
            },
            {
                "id": "R7",
                "name": "Hold, Authorize, Full-Chain Mean Margins & Total Positive-Banner Profit",
                "graded_as": "Ask 2",
                "figure": "r7_chain_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "hold_group_mean_eur_k": [round(bands["A_hold_group_mean_eur_k"][0], 2), round(bands["A_hold_group_mean_eur_k"][1], 2)],
                    "authorize_group_mean_eur_k": [round(bands["A_authorize_group_mean_eur_k"][0], 2), round(bands["A_authorize_group_mean_eur_k"][1], 2)],
                    "chain_mean_margin_eur_k": [round(bands["A_chain_mean_margin_eur_k"][0], 2), round(bands["A_chain_mean_margin_eur_k"][1], 2)],
                    "authorized_chain_profit_eur_k": [round(bands["A_authorized_chain_profit_eur_k"][0], 2), round(bands["A_authorized_chain_profit_eur_k"][1], 2)],
                },
                "passes": {"quick": _r7(dir_f), "careful": _r7(rig_f), "thorough": r7_subtotals},
            },
            {
                "id": "R8",
                "name": "2027 Retail Partner Banner Rollout Authorization Table",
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
            {"sentence": "Account managers deepen off-invoice discounts during positive demand spikes in Wien Ost, requiring raw-milk and packaging cost instruments to identify causal lift across D1+D2+D6.", "rescues": ["R2"]},
            {"sentence": "Store-wide shelf-tag promotions subsidize loyalty and anonymous cash shoppers omitted in the brand-app cashback pilot across D3+D4+D6.", "rescues": ["R3"]},
            {"sentence": "Regional chilled cold stores ring-fence staging bays for pre-booked seasonal exports capping peak-week promo fulfillment across D5+D6.", "rescues": ["R4"]},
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
            {"name": "ofs_S1_ols_fe", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
            {"name": "ofs_S2_no_cash", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
            {"name": "ofs_S3_annual_avg_export", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [
                {"name": k, "answer": _tier_list({b: v[f"A_{b.replace('-', '_')}"] for b in analysis.BANNERS})}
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
                {"name": "ofs_S1_ols_fe", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
                {"name": "ofs_S2_no_cash", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
                {"name": "ofs_S3_annual_avg_export", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "2SLS commodity-cost-instrumented trade-promotion demand elasticity",
                    "kind": "stump",
                    "precedent": ["L09", "L10", "N12"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Multi-channel shelf-tag inframarginal margin dilution across app, loyalty, and cash",
                    "kind": "stump",
                    "precedent": ["L02", "N03", "L21"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Weekly regional chilled cold-store staging shortfall net of ring-fenced seasonal export bays",
                    "kind": "stump",
                    "precedent": ["L34", "L39", "N31"],
                    "dropped": {"answer": _tier_list(lattice["S3"]["members"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S2"]["members"]), "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH}.")
    print("Golden summary:", {b: round(gold_m[b], 2) for b in desc_order})
    print("Min margin:", figures_payload["min_margin_banner"], round(figures_payload["min_margin_eur_k"], 2))
    print("Perturbation flips:", {k: v["n_flips"] for k, v in perturbations.items()})


if __name__ == "__main__":
    compute_all()
