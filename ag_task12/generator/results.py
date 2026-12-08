#!/usr/bin/env python3
"""Compute ag_task12 v2 figures.json and effort.json directly from blind analysis.py."""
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
    gold_m, gold_f, gold_tiers = res["margins"], res["figures"], res["tiers"]
    g_ans = _tier_list(gold_m)

    bands = {fid: [float(res["cart_min"][fid]), float(res["cart_max"][fid])] for fid in gold_f}
    vbands = {
        fid: [
            float(min(v[fid] for v in res["oat_variants"].values())),
            float(max(v[fid] for v in res["oat_variants"].values())),
        ]
        for fid in gold_f
    }

    r_gold = res["routes"]["golden"]
    r_rig = res["routes"]["rigorous"]
    r_ref = res["routes"]["reflex"]
    r_dir = res["routes"]["direct"]
    r_ofs = res["routes"]["ofs_all"]
    r_cut = res["routes"]["cutoff"]
    r_ovr = res["routes"]["over_all"]

    # Lattice uses the STRONGEST standard route (rigorous: linear net-equity OLS, competing-creditor no-ETUOIK OLS, recent 2026 1-stage EWMA)
    c1_r, c2_r, c3_r = r_rig["c1"], r_rig["c2"], r_rig["c3"]
    lattice = {}
    for lk, l1, l2, l3 in [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]:
        mv, fv = analysis.assemble(c1_r if l1 else c1_g, c2_r if l2 else c2_g, c3_r if l3 else c3_g)
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {p: analysis.tier_of(mv[p]) for p in analysis.POOLS}}

    hdg_m, hdg_f = analysis.assemble(
        {p: 0.35 * c1_g[p] + 0.65 * r_ref["c1"][p] for p in analysis.POOLS},
        {p: 0.35 * c2_g[p] + 0.65 * r_ref["c2"][p] for p in analysis.POOLS},
        {p: 0.35 * c3_g[p] + 0.65 * r_ref["c3"][p] for p in analysis.POOLS},
    )

    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-5", 0.95), ("C1_+5", 1.05), ("C2_-10", 0.90), ("C2_+10", 1.10), ("C3_-5", 0.95), ("C3_+5", 1.05)]:
        a1 = {p: c1_g[p] * (mult if sname.startswith("C1") else 1.0) for p in analysis.POOLS}
        a2 = {p: c2_g[p] * (mult if sname.startswith("C2") else 1.0) for p in analysis.POOLS}
        a3 = {p: min(1.0, c3_g[p] * (mult if sname.startswith("C3") else 1.0)) for p in analysis.POOLS}
        pm, pf = analysis.assemble(a1, a2, a3)
        pt = {p: analysis.tier_of(pm[p]) for p in analysis.POOLS}
        flips = [p for p in analysis.POOLS if pt[p] != gold_tiers[p]]
        perturbations[sname] = {
            "flips": flips, "n_flips": len(flips),
            "port_mean_pct": pf["A_portfolio_mean_recovery_pct"],
            "shortfall_pp": pf["A_total_shortfall_pp"],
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
        s1d = res["s1_meta"]["detail"][p]
        s2d = res["s2_meta"]["detail"][p]
        s3d = res["s3_det"][p]
        pool_detail[p] = dict(
            rank=rank_map[p],
            pool_name=pm["pool_name"],
            court_code=pm["court_code"],
            court_name=pm["court_name"],
            region=pm["region"],
            active_accounts=pm["active_accounts"],
            active_ead_eur_m=pm["active_ead_eur_m"],
            coll_realization_pct=c1_g[p],
            court_pv_24m_pct=100.0 * c3_g[p],
            court_pv_24m_factor=c3_g[p],
            discounted_coll_pct=c1_g[p] * c3_g[p],
            garn_pv_24m_pct=c2_g[p],
            net_recovery_pct=mv,
            band_low_pct=bands[fid][0],
            band_high_pct=bands[fid][1],
            shortfall_below_52_pp=max(0.0, analysis.HURDLE_LEGAL - mv),
            workout_channel=gold_tiers[p],
            min_margin_pp=min(abs(mv - analysis.HURDLE_SALE), abs(mv - analysis.HURDLE_LEGAL)),
            rigorous_recovery_pct=r_rig["margins"][p],
            reflex_recovery_pct=r_ref["margins"][p],
            direct_recovery_pct=r_dir["margins"][p],
            prior_encumbered_ead_pct=s1d["prior_encumbered_ead_pct"],
            mean_ltv=s1d["mean_ltv"],
            mean_prior_to_appraised_pct=s1d["mean_prior_to_appraised_pct"],
            etuoik_active_pct=s2d["etuoik_active_pct"],
            mean_savo_ord_share_pct=s2d["mean_savo_ord_share_pct"],
            mean_monthly_remit_eur=s2d["mean_monthly_remit_eur"],
            mu_a=s3d["mu_a"],
            mu_b=s3d["mu_b"],
            qa_init=s3d["qa_init"],
            qb_init=s3d["qb_init"],
            qa_oct2026=s3d["qa_oct2026"],
            qb_oct2026=s3d["qb_oct2026"],
            qtot_oct2026=s3d["qtot_oct2026"],
            mean_a2b_2026=s3d["mean_a2b_2026"],
            mean_bout_2026=s3d["mean_bout_2026"],
        )

    r7_sub = {
        "portfolio_mean_recovery_pct": round(gold_f["A_portfolio_mean_recovery_pct"], 2),
        "total_shortfall_pp": round(gold_f["A_total_shortfall_pp"], 2),
    }

    figures_payload = {
        "task": "ag_task12",
        "architecture": "v2",
        "r1_ledger_rows": data["controls"]["ledger_rows"],
        "r2_c1_kuop_coll_pct": round(gold_f["C1_kuop_coll_realization_pct"], 2),
        "r3_c2_joen_garn_pct": round(gold_f["C2_joen_garn_pv_pct"], 2),
        "r4_c3_tamp_pv_pct": round(gold_f["C3_tamp_court_pv_pct"], 2),
        "r5_fal_sum": round(r_gold["fal_sum"], 2),
        "r6_pool_recoveries": {p: round(gold_m[p], 2) for p in analysis.POOLS},
        "r7_portfolio_subtotals": r7_sub,
        "r8_channel_call": g_ans,
        "desc_order": desc_order,
        "conformance": data["controls"],
        "fitted_params": {
            "alpha_by_class": {c: round(v, 4) for c, v in zip(analysis.ASSET_CLASSES, res["s1_meta"]["alpha"])},
            "unsec_rate": round(res["s1_meta"]["unsec"], 4),
            "gamma_by_sector": {s: round(v, 4) for s, v in zip(analysis.SECTORS, res["s2_meta"]["gamma"])},
        },
        "writeup_metrics": {
            "hurdle_sale": analysis.HURDLE_SALE,
            "hurdle_legal": analysis.HURDLE_LEGAL,
            "monthly_discount_r": data["monthly_r"],
            "annuity_24m": data["annuity_24m"],
            "horizon_months": analysis.HORIZON_M,
            "n_pools": len(analysis.POOLS),
            "n_variants": len(res["oat_variants"]),
            "n_cart_combos": res["cart_n"],
            "n_cart_flips": res["cart_flips"],
            "n_cart_rank_swaps": res["cart_rank_swaps"],
            "n_perturbations": len(perturbations),
            "n_pert_flips": sum(v["n_flips"] for v in perturbations.values()),
            "kuop_rig_c1_pct": float(r_rig["c1"]["KUOP-SAVO"]),
            "kuop_ref_c1_pct": float(r_ref["c1"]["KUOP-SAVO"]),
            "kuop_ofs_c1_pct": float(res["routes"]["ofs_s1"]["c1"]["KUOP-SAVO"]),
            "joen_rig_c2_pct": float(r_rig["c2"]["JOEN-KARJ"]),
            "joen_ref_c2_pct": float(r_ref["c2"]["JOEN-KARJ"]),
            "joen_ofs_c2_pct": float(res["routes"]["ofs_s2"]["c2"]["JOEN-KARJ"]),
            "tamp_rig_c3_pct": float(100.0 * r_rig["c3"]["TAMP-PIRK"]),
            "tamp_ref_c3_pct": float(100.0 * r_ref["c3"]["TAMP-PIRK"]),
            "tamp_ofs_c3_pct": float(100.0 * res["routes"]["ofs_s3"]["c3"]["TAMP-PIRK"]),
            "fee_writ_eur": 270,
            "fee_auction_eur": 540,
            "fee_admin_eur": 45,
            "snapshot_year": 2026,
        },
        "pools": pool_detail,
        "golden": gold_f,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_pool": min(analysis.POOLS, key=lambda p: pool_detail[p]["min_margin_pp"]),
        "min_margin_pp": min(pool_detail[p]["min_margin_pp"] for p in analysis.POOLS),
        "falsification": {
            "F1_gold_bias_pp": r_gold["f1_bias"], "F1_rig_bias_pp": r_rig["f1_bias"],
            "F1_ref_bias_pp": r_ref["f1_bias"], "F1_ofs_bias_pp": res["routes"]["ofs_s1"]["f1_bias"],
            "F1_gold_rmse_pp": r_gold["f1_rmse"], "F1_rig_rmse_pp": r_rig["f1_rmse"],
            "F2_gold_bias_pct": r_gold["f2_bias"], "F2_rig_bias_pct": r_rig["f2_bias"],
            "F2_ref_bias_pct": r_ref["f2_bias"], "F2_ofs_bias_pct": res["routes"]["ofs_s2"]["f2_bias"],
            "F3_gold_err_pct": r_gold["f3_err"], "F3_rig_err_pct": r_rig["f3_err"],
            "F3_ref_err_pct": r_ref["f3_err"], "F3_ofs_err_pct": res["routes"]["ofs_s3"]["f3_err"],
            "sum_golden": r_gold["fal_sum"], "sum_rigorous": r_rig["fal_sum"],
            "sum_reflex": r_ref["fal_sum"], "sum_ofs": r_ofs["fal_sum"],
            "sum_cutoff": r_cut["fal_sum"], "sum_direct": r_dir["fal_sum"], "sum_over": r_ovr["fal_sum"],
        },
        "routes": {
            k: {"members": v["margins"], "figs": v["figures"], "tiers": v["tiers"]}
            for k, v in res["routes"].items()
        } | {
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
            {"id": fid, "golden": round(gold_f[fid], 2), "exact": gold_f[fid], "band": bands[fid]}
            for fid in gold_f
        ],
    }
    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    def _r7(fdict):
        return {
            "portfolio_mean_recovery_pct": round(fdict["A_portfolio_mean_recovery_pct"], 2),
            "total_shortfall_pp": round(fdict["A_total_shortfall_pp"], 2),
        }

    c1_b = [round(bands["C1_kuop_coll_realization_pct"][0], 2), round(bands["C1_kuop_coll_realization_pct"][1], 2)]
    c2_b = [round(bands["C2_joen_garn_pv_pct"][0], 2), round(bands["C2_joen_garn_pv_pct"][1], 2)]
    c3_b = [round(bands["C3_tamp_court_pv_pct"][0], 2), round(bands["C3_tamp_court_pv_pct"][1], 2)]
    p_bands = {p: [round(bands[f"A_{p.replace('-', '_')}"][0], 2), round(bands[f"A_{p.replace('-', '_')}"][1], 2)] for p in analysis.POOLS}

    rig_f, dir_f = r_rig["figures"], r_dir["figures"]
    rig_m, dir_m = r_rig["margins"], r_dir["margins"]

    effort_payload = {
        "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
        "results": [
            {
                "id": "R1", "name": "Conformed 2021-2026 Savo-Karjala eight-table distressed-credit, deed, bundle, batch, docket, court, and fee mesh",
                "graded_as": "Step-by-Step", "figure": "r1_ledger_rows", "depends": [],
                "golden": data["controls"]["ledger_rows"], "exact": True,
                "passes": {"quick": data["controls"]["ledger_rows"] - 7000, "careful": data["controls"]["ledger_rows"], "thorough": data["controls"]["ledger_rows"]},
            },
            {
                "id": "R2", "name": "Kuopio North Savo Nonlinear Parcel-Waterfall Collateral Realization Rate (C1)",
                "graded_as": "Component 1", "figure": "r2_c1_kuop_coll_pct", "depends": ["R1"], "precedent": ["L02", "L09", "L58"],
                "golden": figures_payload["r2_c1_kuop_coll_pct"], "band": c1_b,
                "partly": [round(c1_b[0] - 2.0, 2), round(c1_b[1] + 2.0, 2)],
                "passes": {"quick": round(dir_f["C1_kuop_coll_realization_pct"], 2), "careful": round(rig_f["C1_kuop_coll_realization_pct"], 2), "thorough": figures_payload["r2_c1_kuop_coll_pct"]},
            },
            {
                "id": "R3", "name": "Joensuu North Karelia Nonlinear Super-Priority ETUOIK Payroll-Garnishment PV Recovery (C2)",
                "graded_as": "Component 2", "figure": "r3_c2_joen_garn_pct", "depends": ["R1"], "precedent": ["N03", "L21", "L57"],
                "golden": figures_payload["r3_c2_joen_garn_pct"], "band": c2_b,
                "partly": [round(c2_b[0] - 2.0, 2), round(c2_b[1] + 2.0, 2)],
                "passes": {"quick": round(dir_f["C2_joen_garn_pv_pct"], 2), "careful": round(rig_f["C2_joen_garn_pv_pct"], 2), "thorough": figures_payload["r3_c2_joen_garn_pct"]},
            },
            {
                "id": "R4", "name": "Tampere Pirkanmaa Two-Stage District-Court Stock-Flow 24-Month PV Factor (C3)",
                "graded_as": "Component 3", "figure": "r4_c3_tamp_pv_pct", "depends": ["R1"], "precedent": ["L34", "L39", "L48"],
                "golden": figures_payload["r4_c3_tamp_pv_pct"], "band": c3_b,
                "partly": [round(c3_b[0] - 2.5, 2), round(c3_b[1] + 2.5, 2)],
                "passes": {"quick": round(dir_f["C3_tamp_court_pv_pct"], 2), "careful": round(rig_f["C3_tamp_court_pv_pct"], 2), "thorough": figures_payload["r4_c3_tamp_pv_pct"]},
            },
            {
                "id": "R5", "name": "Indirect Stratified Bundle, Employer-Batch, and Stage-A->B Fee Conservation Falsification (F1-F3)",
                "graded_as": "Step-by-Step", "figure": "r5_fal_sum", "depends": ["R2", "R3", "R4"], "precedent": ["L28"],
                "golden": figures_payload["r5_fal_sum"], "band": [0.0, 8.0], "partly": [0.0, 18.0],
                "passes": {"quick": round(r_dir["fal_sum"], 2), "careful": round(r_rig["fal_sum"], 2), "thorough": figures_payload["r5_fal_sum"]},
            },
            {
                "id": "R6", "name": "Seven-Pool Projected 2027 24-Month Net Discounted Cash Recovery Rates (% EAD)",
                "graded_as": "Ask 1", "figure": "r6_pool_recoveries", "depends": ["R2", "R3", "R4", "R5"], "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_pool_recoveries"], "bands": p_bands,
                "passes": {"quick": {p: round(dir_m[p], 2) for p in analysis.POOLS}, "careful": {p: round(rig_m[p], 2) for p in analysis.POOLS}, "thorough": figures_payload["r6_pool_recoveries"]},
            },
            {
                "id": "R7", "name": "Full-Portfolio Mean Recovery and Total Shortfall Below 52% Hurdle",
                "graded_as": "Ask 2", "figure": "r7_portfolio_subtotals", "depends": ["R2", "R3", "R4", "R6"], "precedent": ["L11", "L32", "L63"],
                "golden": r7_sub,
                "bands": {
                    "portfolio_mean_recovery_pct": [round(bands["A_portfolio_mean_recovery_pct"][0], 2), round(bands["A_portfolio_mean_recovery_pct"][1], 2)],
                    "total_shortfall_pp": [round(bands["A_total_shortfall_pp"][0], 2), round(bands["A_total_shortfall_pp"][1], 2)],
                },
                "passes": {"quick": _r7(dir_f), "careful": _r7(rig_f), "thorough": r7_sub},
            },
            {
                "id": "R8", "name": "2027 Distressed-Credit Pool Workout-Channel Allocation Table",
                "graded_as": "Recommendation", "figure": "r8_channel_call", "depends": ["R6", "R7"], "precedent": ["L11", "L32", "L63"],
                "ordered": True, "golden": g_ans,
                "passes": {"quick": _tier_list(dir_m), "careful": _tier_list(rig_m), "thorough": g_ans},
            },
        ],
        "hints": [
            {"sentence": "Multi-loan settlement bundles clip each parcel's gross auction value by prior bearer deeds before Savo-Karjala collects.", "rescues": ["R2"]},
            {"sentence": "Employer payroll-garnishment batches pool workers whose surplus pays super-priority ETUOIK orders before ordinary creditors split the residual.", "rescues": ["R3"]},
            {"sentence": "District-court enforcement runs as a two-stage queue whose Stage A->B flow is visible only through AUCTION_ORDER statutory fees.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden", "answer": g_ans, "golden": True},
            {"name": "S1 lost alone", "answer": _tier_list(lattice["S1"]["members"])},
            {"name": "S2 lost alone", "answer": _tier_list(lattice["S2"]["members"])},
            {"name": "S3 lost alone", "answer": _tier_list(lattice["S3"]["members"])},
            {"name": "S1+S2 lost", "answer": _tier_list(lattice["S1+S2"]["members"])},
            {"name": "S1+S3 lost", "answer": _tier_list(lattice["S1+S3"]["members"])},
            {"name": "S2+S3 lost", "answer": _tier_list(lattice["S2+S3"]["members"])},
            {"name": "rigorous linear route", "answer": _tier_list(rig_m)},
            {"name": "reflex pooled route", "answer": _tier_list(r_ref["margins"])},
            {"name": "direct face route", "answer": _tier_list(dir_m)},
            {"name": "run_cutoff", "answer": _tier_list(r_cut["margins"])},
            {"name": "run_hedge", "answer": _tier_list(hdg_m)},
            {"name": "run_over", "answer": _tier_list(r_ovr["margins"])},
            {"name": "ofs_S1_no_prior", "answer": _tier_list(res["routes"]["ofs_s1"]["margins"])},
            {"name": "ofs_S2_prorata_etuoik", "answer": _tier_list(res["routes"]["ofs_s2"]["margins"])},
            {"name": "ofs_S3_recent_1stage", "answer": _tier_list(res["routes"]["ofs_s3"]["margins"])},
        ],
        "forcing": {
            "kind": "set", "golden_answer": g_ans,
            "golden_family": [
                {"name": k, "answer": _tier_list({p: v[f"A_{p.replace('-', '_')}"] for p in analysis.POOLS})}
                for k, v in res["oat_variants"].items()
            ],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _tier_list(lattice["S1"]["members"])},
                {"name": "S2 lost alone", "answer": _tier_list(lattice["S2"]["members"])},
                {"name": "S3 lost alone", "answer": _tier_list(lattice["S3"]["members"])},
                {"name": "rigorous linear route", "answer": _tier_list(rig_m)},
                {"name": "reflex pooled route", "answer": _tier_list(r_ref["margins"])},
                {"name": "direct face route", "answer": _tier_list(dir_m)},
                {"name": "run_cutoff", "answer": _tier_list(r_cut["margins"])},
                {"name": "run_hedge", "answer": _tier_list(hdg_m)},
                {"name": "run_over", "answer": _tier_list(r_ovr["margins"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1", "name": "Nonlinear multi-loan bundle parcel mortgage-deed waterfall deconvolution",
                    "kind": "stump", "precedent": ["L02", "L09", "L58"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "name": "Nonlinear employer-batch super-priority ETUOIK garnishment deconvolution",
                    "kind": "stump", "precedent": ["N03", "L21", "L57"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "name": "Two-stage district-court queue stock-flow conservation from statutory AUCTION_ORDER fees",
                    "kind": "stump", "precedent": ["L34", "L39", "L48"],
                    "dropped": {"answer": _tier_list(lattice["S3"]["members"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S2"]["members"]), "results_rescued": ["R4"]},
                },
            ],
        },
    }
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)
    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH}.")
    print("Golden:", {p: round(gold_m[p], 2) for p in desc_order})
    print("Min margin:", figures_payload["min_margin_pool"], round(figures_payload["min_margin_pp"], 2))
    print("Pert flips:", {k: v["n_flips"] for k, v in perturbations.items()})


if __name__ == "__main__":
    compute_all()
