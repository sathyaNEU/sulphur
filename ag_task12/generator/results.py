#!/usr/bin/env python3
"""Compute golden figures, 18-variant & 216-Cartesian bands, falsification, routes, and effort.json for ag_task12."""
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
    return [f"{p}: {analysis.tier_of(m_dict[p])}" for p in sorted(analysis.POOLS)]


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
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {p: analysis.tier_of(mv[p]) for p in analysis.POOLS}}

    gen_m, gen_f = analysis.assemble_figures(data, c1_dir, c2_dir, c3_dir)
    cut_m, cut_f = analysis.assemble_figures(data, c1_ovr, c2_ovr, c3_ovr)
    hdg_m, hdg_f = analysis.assemble_figures(
        data,
        {p: 0.35 * c1_g[p] + 0.65 * c1_rig[p] for p in analysis.POOLS},
        {p: 0.35 * c2_g[p] + 0.65 * c2_rig[p] for p in analysis.POOLS},
        {p: 0.35 * c3_g[p] + 0.65 * c3_rig[p] for p in analysis.POOLS},
    )

    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-5", 0.95), ("C1_+5", 1.05), ("C2_-5", 0.95), ("C2_+5", 1.05), ("C3_-10", 0.90), ("C3_+10", 1.10)]:
        a1 = {p: c1_g[p] * (mult if sname.startswith("C1") else 1.0) for p in analysis.POOLS}
        a2 = {p: c2_g[p] * (mult if sname.startswith("C2") else 1.0) for p in analysis.POOLS}
        a3 = {p: c3_g[p] * (mult if sname.startswith("C3") else 1.0) for p in analysis.POOLS}
        pm, pf = analysis.assemble_figures(data, a1, a2, a3)
        pt = {p: analysis.tier_of(pm[p]) for p in analysis.POOLS}
        flips = [p for p in analysis.POOLS if pt[p] != gold_tiers[p]]
        perturbations[sname] = {
            "flips": flips, "n_flips": len(flips),
            "port_mean_pct": pf["A_portfolio_mean_recovery_pct"],
            "shortfall_pp": pf["A_total_recovery_shortfall_pp"],
            "members": pm,
        }
        pert_rows.append({"input": sname, "answer": _tier_list(pm)})

    desc_order = sorted(analysis.POOLS, key=lambda p: gold_m[p], reverse=True)
    rank_map = {p: i + 1 for i, p in enumerate(desc_order)}
    pool_detail = {}
    for p in analysis.POOLS:
        pm = data["pools"][p]
        mv = gold_m[p]
        fid = f"A_{p.replace('-', '_')}"
        min_marg = min(abs(mv - 35.0), abs(mv - 58.0))
        s1d = res["s1_detail"][p]
        s2d = res["s2_detail"][p]
        s3d = res["s3_detail"][p]
        pool_detail[p] = dict(
            rank=rank_map[p],
            pool_name=pm["pool_name"],
            court_code=pm["court_code"],
            court_name=pm["court_name"],
            region=pm["region"],
            pool_ead_eur_m=pm["pool_ead_eur_m"],
            gross_book_pct=pm["gross_book_pct"],
            garn_base_pct=pm["garn_base_pct"],
            court_share_pct=pm["court_share_pct"],
            c1_lien_haircut_pct=c1_g[p],
            c2_insolvency_loss_pct=c2_g[p],
            c3_velocity_discount_pct=c3_g[p],
            net_recovery_pct=mv,
            band_low_pct=bands[fid][0],
            band_high_pct=bands[fid][1],
            shortfall_below_58_pp=max(0.0, 58.0 - mv),
            workout_channel=gold_tiers[p],
            min_margin_pp=min_marg,
            reflex_recovery_pct=res["routes"]["reflex"]["margins"][p],
            direct_recovery_pct=res["routes"]["direct"]["margins"][p],
            n_active=s1d["n_active"],
            n_liq=s1d["n_liq"],
            n_liq_holdout=s1d["n_liq_holdout"],
            ead_share_clean_pct=s1d["ead_share_clean_pct"],
            ead_share_same_lien_pct=s1d["ead_share_same_lien_pct"],
            ead_share_coob_lien_pct=s1d["ead_share_coob_lien_pct"],
            hc_clean_pct=s1d["hc_clean_pct"],
            hc_same_lien_pct=s1d["hc_same_lien_pct"],
            hc_coob_lien_pct=s1d["hc_coob_lien_pct"],
            f1_holdout_rmse_pp=s1d["f1_holdout_rmse_pp"],
            n_garn_actuals=s2d["n_garn_actuals"],
            n_garn_holdout=s2d["n_garn_holdout"],
            ead_share_solvent_pct=s2d["ead_share_solvent_pct"],
            ead_share_konkurssi_pct=s2d["ead_share_konkurssi_pct"],
            ead_share_saneeraus_pct=s2d["ead_share_saneeraus_pct"],
            loss_solvent_pct=s2d["loss_solvent_pct"],
            loss_konkurssi_pct=s2d["loss_konkurssi_pct"],
            loss_saneeraus_pct=s2d["loss_saneeraus_pct"],
            weighted_garn_loss_rate_pct=s2d["weighted_garn_loss_rate_pct"],
            f2_holdout_rmse_pp=s2d["f2_holdout_rmse_pp"],
            n_months=s3d["n_months"],
            vel_ewma_hl6=s3d["vel_ewma_hl6"],
            vel_ewma_per_1000=s3d["vel_ewma_per_1000"],
            vel_6yr_mean_per_1000=s3d["vel_6yr_mean_per_1000"],
            vel_2021_mean_per_1000=s3d["vel_2021_mean_per_1000"],
            vel_recent12_per_1000=s3d["vel_recent12_per_1000"],
            vel_holdout_6m_per_1000=s3d["vel_holdout_6m_per_1000"],
            pv_24m_factor=s3d["pv_24m_factor"],
            f3_holdout_rmse_per_1000=s3d["f3_holdout_rmse_per_1000"],
            backlog_2021q1=s3d["backlog_2021q1"],
            backlog_2026q3=s3d["backlog_2026q3"],
            med_disp_2026q3_mo=s3d["med_disp_2026q3_mo"],
        )

    r_gold = res["routes"]["golden"]
    r_rig = res["routes"]["reflex"]
    r_dir = res["routes"]["direct"]
    r_ofs = res["routes"]["ofs_all"]
    r_ovr = res["routes"]["over_all"]

    r7_subtotals = {
        "sale_group_mean_pct": round(gold_figs["A_sale_group_mean_pct"], 2),
        "legal_group_mean_pct": round(gold_figs["A_legal_group_mean_pct"], 2),
        "portfolio_mean_recovery_pct": round(gold_figs["A_portfolio_mean_recovery_pct"], 2),
        "total_recovery_shortfall_pp": round(gold_figs["A_total_recovery_shortfall_pp"], 2),
    }

    figures_payload = {
        "task": "ag_task12",
        "r1_ledger_rows": data["controls"]["d1_ledger_rows"],
        "r2_c1_kuop_lien_pct": round(gold_figs["C1_kuop_lien_haircut_pct"], 2),
        "r3_c2_joen_insolv_pct": round(gold_figs["C2_joen_insolvency_loss_pct"], 2),
        "r4_c3_tamp_vel_pct": round(gold_figs["C3_tamp_velocity_discount_pct"], 2),
        "r5_fal_composite": 1.0,
        "r6_pool_recoveries": {p: round(gold_m[p], 2) for p in analysis.POOLS},
        "r7_portfolio_subtotals": r7_subtotals,
        "r8_channel_call": g_ans,
        "desc_order": desc_order,
        "conformance": data["controls"],
        "writeup_metrics": {
            "hurdle_sale": 35.0,
            "hurdle_legal": 58.0,
            "monthly_discount_r": data["monthly_r"],
            "monthly_discount_pct": data["monthly_r"] * 100.0,
            "horizon_months": 24,
            "vel_scale_eur": 1000,
            "n_pools": len(analysis.POOLS),
            "n_variants": len(res["oat_variants"]),
            "n_cart_combos": res["cart_n"],
            "n_cart_flips": res["cart_flips"],
            "n_cart_rank_swaps": res["cart_rank_swaps"],
            "n_perturbations": len(perturbations),
            "n_pert_flips": sum(v["n_flips"] for v in perturbations.values()),
            "hybrid_group_mean_pct": float(np.mean([gold_m["JYVA-KESK"], gold_m["PORI-SATA"]])),
            "hybrid_group_band_low_pct": float(res["hybrid_cart_band"][0]),
            "hybrid_group_band_high_pct": float(res["hybrid_cart_band"][1]),
            "kuop_flat_c1_pct": float(c1_rig["KUOP-SAVO"]),
            "kuop_same_c1_pct": float(res["routes"]["ofs_s1"]["c1"]["KUOP-SAVO"]),
            "joen_flat_c2_pct": float(c2_rig["JOEN-KARJ"]),
            "joen_konk_c2_pct": float(res["routes"]["ofs_s2"]["c2"]["JOEN-KARJ"]),
            "tamp_6yr_c3_pct": float(c3_rig["TAMP-PIRK"]),
            "tamp_drop2122_c3_pct": float(res["routes"]["ofs_s3"]["c3"]["TAMP-PIRK"]),
            "kuop_c1_bias_pp": float(c1_g["KUOP-SAVO"] - c1_rig["KUOP-SAVO"]),
            "joen_c2_bias_pp": float(c2_g["JOEN-KARJ"] - c2_rig["JOEN-KARJ"]),
            "tamp_c3_bias_pp": float(c3_g["TAMP-PIRK"] - c3_rig["TAMP-PIRK"]),
        },
        "pools": pool_detail,
        "golden": gold_figs,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_pool": min(analysis.POOLS, key=lambda p: pool_detail[p]["min_margin_pp"]),
        "min_margin_pp": min(pool_detail[p]["min_margin_pp"] for p in analysis.POOLS),
        "falsification": {
            "F1_golden_pp": r_gold["f1"],
            "F1_reflex_pp": r_rig["f1"],
            "F1_direct_pp": r_dir["f1"],
            "F1_ofs_pp": res["routes"]["ofs_s1"]["f1"],
            "F1_over_pp": r_ovr["f1"],
            "F2_golden_pp": r_gold["f2"],
            "F2_reflex_pp": r_rig["f2"],
            "F2_direct_pp": r_dir["f2"],
            "F2_ofs_pp": res["routes"]["ofs_s2"]["f2"],
            "F2_over_pp": r_ovr["f2"],
            "F3_golden_vel": r_gold["f3"],
            "F3_reflex_vel": r_rig["f3"],
            "F3_direct_vel": r_dir["f3"],
            "F3_ofs_vel": res["routes"]["ofs_s3"]["f3"],
            "F3_over_vel": r_ovr["f3"],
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
            "generous": {"members": gen_m, "figs": gen_f, "tiers": {p: analysis.tier_of(gen_m[p]) for p in analysis.POOLS}},
            "cutoff": {"members": cut_m, "figs": cut_f, "tiers": {p: analysis.tier_of(cut_m[p]) for p in analysis.POOLS}},
            "hedge": {"members": hdg_m, "figs": hdg_f, "tiers": {p: analysis.tier_of(hdg_m[p]) for p in analysis.POOLS}},
        },
        "lattice": lattice,
        "variants": {
            k: {
                "vals": {p: v[f"A_{p.replace('-', '_')}"] for p in analysis.POOLS},
                "figs": v,
                "tiers": {p: analysis.tier_of(v[f"A_{p.replace('-', '_')}"]) for p in analysis.POOLS},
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
            "sale_group_mean_pct": round(fdict["A_sale_group_mean_pct"], 2),
            "legal_group_mean_pct": round(fdict["A_legal_group_mean_pct"], 2),
            "portfolio_mean_recovery_pct": round(fdict["A_portfolio_mean_recovery_pct"], 2),
            "total_recovery_shortfall_pp": round(fdict["A_total_recovery_shortfall_pp"], 2),
        }

    c1_b = [round(bands["C1_kuop_lien_haircut_pct"][0], 2), round(bands["C1_kuop_lien_haircut_pct"][1], 2)]
    c2_b = [round(bands["C2_joen_insolvency_loss_pct"][0], 2), round(bands["C2_joen_insolvency_loss_pct"][1], 2)]
    c3_b = [round(bands["C3_tamp_velocity_discount_pct"][0], 2), round(bands["C3_tamp_velocity_discount_pct"][1], 2)]
    p_bands = {p: [round(bands[f"A_{p.replace('-', '_')}"][0], 2), round(bands[f"A_{p.replace('-', '_')}"][1], 2)] for p in analysis.POOLS}

    rig_f, dir_f = r_rig["figures"], r_dir["figures"]
    rig_m, dir_m = r_rig["margins"], r_dir["margins"]

    effort_payload = {
        "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2021-2026 Savo-Karjala six-table account, collateral, employer, court, audit, and credit-pool mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_ledger_rows",
                "depends": [],
                "golden": data["controls"]["d1_ledger_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["d1_ledger_rows"] - 7000,
                    "careful": data["controls"]["d1_ledger_rows"],
                    "thorough": data["controls"]["d1_ledger_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Kuopio North Savo Cross-Collateralized Co-Obligor Lien Haircut (C1)",
                "graded_as": "Component 1",
                "figure": "r2_c1_kuop_lien_pct",
                "depends": ["R1"],
                "precedent": ["L02", "L09", "L10"],
                "golden": figures_payload["r2_c1_kuop_lien_pct"],
                "band": c1_b,
                "partly": [round(c1_b[0] - 2.5, 2), round(c1_b[1] + 2.5, 2)],
                "passes": {
                    "quick": round(dir_f["C1_kuop_lien_haircut_pct"], 2),
                    "careful": round(rig_f["C1_kuop_lien_haircut_pct"], 2),
                    "thorough": figures_payload["r2_c1_kuop_lien_pct"],
                },
            },
            {
                "id": "R3",
                "name": "Joensuu North Karelia Linked Employer-Insolvency Garnishment Loss (C2)",
                "graded_as": "Component 2",
                "figure": "r3_c2_joen_insolv_pct",
                "depends": ["R1"],
                "precedent": ["N03", "L21", "N12"],
                "golden": figures_payload["r3_c2_joen_insolv_pct"],
                "band": c2_b,
                "partly": [round(c2_b[0] - 2.5, 2), round(c2_b[1] + 2.5, 2)],
                "passes": {
                    "quick": round(dir_f["C2_joen_insolvency_loss_pct"], 2),
                    "careful": round(rig_f["C2_joen_insolvency_loss_pct"], 2),
                    "thorough": figures_payload["r3_c2_joen_insolv_pct"],
                },
            },
            {
                "id": "R4",
                "name": "Tampere Pirkanmaa Recency-Weighted Post-Reform Court Velocity Discount (C3)",
                "graded_as": "Component 3",
                "figure": "r4_c3_tamp_vel_pct",
                "depends": ["R1"],
                "precedent": ["L34", "L39", "N31"],
                "golden": figures_payload["r4_c3_tamp_vel_pct"],
                "band": c3_b,
                "partly": [round(c3_b[0] - 3.0, 2), round(c3_b[1] + 3.0, 2)],
                "passes": {
                    "quick": round(dir_f["C3_tamp_velocity_discount_pct"], 2),
                    "careful": round(rig_f["C3_tamp_velocity_discount_pct"], 2),
                    "thorough": figures_payload["r4_c3_tamp_vel_pct"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit 2025-2026 Liquidation, Garnishment & Court-Velocity Falsification (F1-F3)",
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
                "name": "Seven-Pool Projected 2027 24-Month Net Discounted Cash Recovery Rates (% EAD)",
                "graded_as": "Ask 1",
                "figure": "r6_pool_recoveries",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_pool_recoveries"],
                "bands": p_bands,
                "passes": {
                    "quick": {p: round(dir_m[p], 2) for p in analysis.POOLS},
                    "careful": {p: round(rig_m[p], 2) for p in analysis.POOLS},
                    "thorough": figures_payload["r6_pool_recoveries"],
                },
            },
            {
                "id": "R7",
                "name": "External-Sale/Internal-Legal Means, Portfolio Mean Recovery & Total Shortfall",
                "graded_as": "Ask 2",
                "figure": "r7_portfolio_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "sale_group_mean_pct": [round(bands["A_sale_group_mean_pct"][0], 2), round(bands["A_sale_group_mean_pct"][1], 2)],
                    "legal_group_mean_pct": [round(bands["A_legal_group_mean_pct"][0], 2), round(bands["A_legal_group_mean_pct"][1], 2)],
                    "portfolio_mean_recovery_pct": [round(bands["A_portfolio_mean_recovery_pct"][0], 2), round(bands["A_portfolio_mean_recovery_pct"][1], 2)],
                    "total_recovery_shortfall_pp": [round(bands["A_total_recovery_shortfall_pp"][0], 2), round(bands["A_total_recovery_shortfall_pp"][1], 2)],
                },
                "passes": {"quick": _r7(dir_f), "careful": _r7(rig_f), "thorough": r7_subtotals},
            },
            {
                "id": "R8",
                "name": "2027 Distressed-Credit Pool Workout-Channel Allocation Table",
                "graded_as": "Recommendation",
                "figure": "r8_channel_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {"quick": _tier_list(dir_m), "careful": _tier_list(rig_m), "thorough": g_ans},
            },
        ],
        "hints": [
            {"sentence": "Shared co-obligor master-facility loans carry senior liens on pledged assets in Kuopio North Savo across D1+D2+D6.", "rescues": ["R2"]},
            {"sentence": "Linked regional employer bankruptcies (KONKURSSI) and court restructurings (SANEERAUS) wipe out payroll-garnishment flows in Joensuu North Karelia across D1+D3+D6.", "rescues": ["R3"]},
            {"sentence": "Post-reform urban Pirkanmaa district-court docket backlogs slowed enforcement remittance velocity well below 6-year pooled averages across D5+D6.", "rescues": ["R4"]},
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
            {"name": "ofs_S1_same_borrower_only", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
            {"name": "ofs_S2_konkurssi_only", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
            {"name": "ofs_S3_drop_2021_22", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [
                {"name": k, "answer": _tier_list({p: v[f"A_{p.replace('-', '_')}"] for p in analysis.POOLS})}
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
                {"name": "ofs_S1_same_borrower_only", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
                {"name": "ofs_S2_konkurssi_only", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
                {"name": "ofs_S3_drop_2021_22", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Cross-collateralized co-obligor master-facility senior lien waterfall inheritance",
                    "kind": "stump",
                    "precedent": ["L02", "L09", "L10"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Linked employer Y-tunnus bankruptcy (KONKURSSI) & restructuring (SANEERAUS) garnishment loss",
                    "kind": "stump",
                    "precedent": ["N03", "L21", "N12"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Recency-weighted post-reform district-court enforcement remittance velocity drift",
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
    print("Golden summary:", {p: round(gold_m[p], 2) for p in desc_order})
    print("Min margin:", figures_payload["min_margin_pool"], round(figures_payload["min_margin_pp"], 2))
    print("Perturbation flips:", {k: v["n_flips"] for k, v in perturbations.items()})


if __name__ == "__main__":
    compute_all()
