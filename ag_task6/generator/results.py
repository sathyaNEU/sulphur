#!/usr/bin/env python3
"""Generate ag_task6/generator/figures.json and ag_task6/generator/effort.json strictly from blind target/."""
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
    plan, pol, ctrl = data["plan"], data["policy"], data["controls"]
    lt, lr = pol["line_trans"], pol["line_renew"]
    ranked = res["ranked"]
    tiers = res["gold_tiers"]
    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]

    clusters_out = {}
    for rk_i, c in enumerate(ranked, start=1):
        m = plan[c]
        s1, s2, s3 = float(g1[c]), float(g2[c]), float(g3[c])
        tot = s1 + s2 + s3
        t_lbl = tiers[c]
        margin = (tot - lr) if t_lbl == "FULL_RENEWAL" else (min(tot - lt, lr - tot) if t_lbl == "TRANSITION" else (tot - lt))
        mix = data["s1"]["mix_2027"][c]
        clusters_out[c] = {
            "rank": rk_i,
            "proposal_id": m["proposal_id"],
            "cluster_code": c,
            "cluster_name": m["cluster_name"],
            "s1_micro_firms": mix[0], "s1_mid_firms": mix[1], "s1_large_firms": mix[2],
            "s1_grant_m": _r(s1, 4), "s1_band": res["s1_bands"][c],
            "s2_firms_2027": m["s2_firms_2027"],
            "s2_mean_cap_int": _r(float(sum(data["s2"]["sched_2027"][c]) / len(data["s2"]["sched_2027"][c])), 3),
            "s2_stab_m": _r(s2, 4), "s2_band": res["s2_bands"][c],
            "s3_estab_2027": m["s3_estab_2027"],
            "s3_local_share": _r(m["s3_local_share"], 2),
            "s3_voucher_m": _r(s3, 4), "s3_band": res["s3_bands"][c],
            "total_causal_va_m": _r(tot, 4),
            "margin_vs_nearest_line_m": _r(margin, 4),
            "renewal_tier": t_lbl,
            "hist_direct_s1_m": _r(res["r1"]["direct"][c], 2),
            "hist_rigorous_s1_m": _r(res["r1"]["rigorous"][c], 2),
            "hist_ofs_s1_m": _r(res["r1"]["ofs"][c], 2),
            "hist_over_s1_m": _r(res["r1"]["over"][c], 2),
            "hist_direct_s2_m": _r(res["r2"]["direct"][c], 2),
            "hist_rigorous_s2_m": _r(res["r2"]["rigorous"][c], 2),
            "hist_ofs_s2_m": _r(res["r2"]["ofs"][c], 2),
            "hist_over_s2_m": _r(res["r2"]["over"][c], 2),
            "hist_direct_s3_m": _r(res["r3"]["direct"][c], 2),
            "hist_rigorous_s3_m": _r(res["r3"]["rigorous"][c], 2),
            "hist_ofs_s3_m": _r(res["r3"]["ofs"][c], 2),
            "hist_over_s3_m": _r(res["r3"]["over"][c], 2),
        }

    def _v_entry(step_lbl, name, s1m, s2m, s3m):
        nm = analysis.combine_net(s1m, s2m, s3m)
        td = analysis.call_dict(nm, lt, lr)
        clr = min(min(abs(nm[c] - lt), abs(nm[c] - lr)) for c in analysis.CLUSTERS)
        return {
            "step": step_lbl, "name": name, "tiers": td, "min_clearance_m": _r(clr, 3),
            "s1": {c: _r(s1m[c], 2) for c in analysis.CLUSTERS},
            "s2": {c: _r(s2m[c], 2) for c in analysis.CLUSTERS},
            "s3": {c: _r(s3m[c], 2) for c in analysis.CLUSTERS},
            "net": {c: _r(nm[c], 3) for c in analysis.CLUSTERS},
        }

    variants_out = {}
    for vn, vm in res["r1"]["variants"].items(): variants_out[vn] = _v_entry("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items(): variants_out[vn] = _v_entry("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items(): variants_out[vn] = _v_entry("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _v_entry(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_aipw"],
        res["r2"]["variants"]["V_S2_ancova_p3"],
        res["r3"]["variants"]["V_S3_catchment_agg"],
    )

    fam_nets = [v["net"] for v in variants_out.values()]
    fam_spread = {c: _r(max(abs(fn[c] - res["gold_net"][c]) for fn in fam_nets), 4) for c in analysis.CLUSTERS}
    min_clr = min(min(abs(res["gold_net"][c] - lt), abs(res["gold_net"][c] - lr)) for c in analysis.CLUSTERS)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "tiers": rv["tiers"],
            "s1": {c: _r(rv["s1"][c], 2) for c in analysis.CLUSTERS},
            "s2": {c: _r(rv["s2"][c], 2) for c in analysis.CLUSTERS},
            "s3": {c: _r(rv["s3"][c], 2) for c in analysis.CLUSTERS},
            "net": {c: _r(rv["net"][c], 3) for c in analysis.CLUSTERS},
        }

    lattice_out = {}
    for k, nmap in res["lattice"].items():
        lattice_out[k] = {"tiers": analysis.call_dict(nmap, lt, lr), "net": {c: _r(nmap[c], 3) for c in analysis.CLUSTERS}}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    _comp = lambda k: _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)
    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")},
    }

    s1_tot, s2_tot, s3_tot = sum(g1.values()), sum(g2.values()), sum(g3.values())
    r1_controls = {
        "active_clusters": ctrl["active_clusters"],
        "drafts_dropped_proposals": ctrl["drafts_dropped_proposals"],
        "drafts_dropped_firm_mix": ctrl["drafts_dropped_firm_mix"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_clean_rows": ctrl["s3_clean_rows"],
    }
    r1_quick = {
        "active_clusters": ctrl["active_clusters"] + ctrl["drafts_dropped_proposals"],
        "drafts_dropped_proposals": 0, "drafts_dropped_firm_mix": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"], "s2_clean_rows": ctrl["s2_raw_rows"], "s3_clean_rows": ctrl["s3_raw_rows"],
    }

    s1_key_g = {"VERD-FAB": _r(g1["VERD-FAB"], 2), "STEI-AGR": _r(g1["STEI-AGR"], 2)}
    s2_key_g = {"STJO-LOG": _r(g2["STJO-LOG"], 2), "ORDA-MET": _r(g2["ORDA-MET"], 2)}
    s3_key_g = {"NAMS-FOR": _r(g3["NAMS-FOR"], 2), "PORTFOLIO_TOTAL": _r(s3_tot, 2)}

    full_renew = [c for c in ranked if tiers[c] == "FULL_RENEWAL"]
    trans_list = [c for c in ranked if tiers[c] == "TRANSITION"]
    sunset_list = [c for c in ranked if tiers[c] == "SUNSET"]

    def _fmt_call(tmap):
        fr = sorted(c for c, t in tmap.items() if t == "FULL_RENEWAL")
        tr = sorted(c for c, t in tmap.items() if t == "TRANSITION")
        su = sorted(c for c, t in tmap.items() if t == "SUNSET")
        return f"FULL:{','.join(fr)}|TRANS:{','.join(tr)}|SUNSET:{','.join(su)}"

    call_summary_g = _fmt_call(tiers)

    figures = {
        "task": "ag_task6", "architecture": "v2",
        "organization": "Trondelag Regional Enterprise Board", "as_of": "2026-12-31",
        "line_renew_nok_m": lr, "line_trans_nok_m": lt, "nok_k_to_m_divisor": 1000,
        "ranked_clusters": ranked, "call_tiers": tiers, "call_summary": call_summary_g,
        "call_full_renewal": full_renew, "call_transition": trans_list, "call_sunset": sunset_list,
        "dedup_neutral_tiers": raw_res["gold_tiers"],
        "clusters": clusters_out,
        "step1_grant_m": {c: _r(g1[c], 2) for c in analysis.CLUSTERS},
        "step1_total_m": _r(s1_tot, 2), "step1_key_m": s1_key_g,
        "step2_stab_m": {c: _r(g2[c], 2) for c in analysis.CLUSTERS},
        "step2_total_m": _r(s2_tot, 2), "step2_key_m": s2_key_g,
        "step3_voucher_m": {c: _r(g3[c], 2) for c in analysis.CLUSTERS},
        "step3_total_m": _r(s3_tot, 2), "step3_key_m": s3_key_g,
        "portfolio_total_va_m": _r(s1_tot + s2_tot + s3_tot, 2),
        "step_bands": {"S1": res["s1_bands"], "S2": res["s2_bands"], "S3": res["s3_bands"]},
        "family_spread_m": fam_spread, "min_clearance_m": _r(min_clr, 3),
        "r1_controls": r1_controls, "controls": ctrl,
        "n_step_variants": len(res["r1"]["variants"]) + len(res["r2"]["variants"]) + len(res["r3"]["variants"]),
        "s1_n_firms": 6000, "s2_n_quarters": 10, "s2_cutoff": -0.07, "s2_rd_bw": 0.14, "s2_over_const_q": 5.0, "s3_n_months": 48,
        "s3_over_haircut_pct": 78, "s3_ofs_haircut_pct": 48,
        "fitted_params": {
            "s1": {k: _r(v, 4) for k, v in res["r1"]["params"].items()},
            "s2": {k: (_r(v, 3) if isinstance(v, float) else v) for k, v in res["r2"]["params"].items()},
            "s3": {k: _r(v, 3) for k, v in res["r3"]["params"].items()},
        },
        "falsification": falsification, "composite_falsification_golden": 1.00,
        "variants": variants_out, "routes": routes_out, "lattice": lattice_out,
        "cartesian": {"n_combos": res["cart_n"], "n_flips": res["cart_flips"], "min_margin_m": _r(res["cart_min_margin"], 3)},
        "perturbations": res["perturbations"],
        "n_flips_perturbations": sum(1 for p in res["perturbations"] if not p["same_call"]),
    }

    golden_family = [{"name": vn, "answer": vv["tiers"]} for vn, vv in variants_out.items()]
    shortcuts = [
        {"name": k, "answer": routes_out[k]["tiers"]}
        for k in ("direct", "rigorous", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3", "cutoff", "cutoff_pool_all", "generous", "hedge")
    ]
    perturb_list = [{"name": p["name"], "answer": p["answer"]} for p in res["perturbations"]]

    effort = {
        "task": "ag_task6", "rubric": "v6",
        "steps": {
            "step1": {"name": "Projected 2027 SME modernization grant causal value-added (NOK M/yr)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Projected 2027 distress stabilization credit causal value-added (NOK M/yr)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Projected 2027 net catchment export-voucher value-added (NOK M/yr)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed grant, stabilization, and export voucher archives",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "cluster_renewal_proposals_2027.xlsx and cluster_code_crosswalk.csv",
                "golden": r1_controls, "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2", "name": "Projected 2027 SME modernization grant causal value-added (NOK M/yr)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key_m",
                "depends": [], "independent": "sme_modernization_grant_panel_2023_2026.csv and cluster_firm_register_2027.xlsx",
                "golden": s1_key_g,
                "bands": {"VERD-FAB": res["s1_bands"]["VERD-FAB"], "STEI-AGR": res["s1_bands"]["STEI-AGR"]},
                "partly_share": 0.5, "precedent": ["L13", "L14", "L39"],
                "passes": {
                    "quick": {"VERD-FAB": routes_out["direct"]["s1"]["VERD-FAB"], "STEI-AGR": routes_out["direct"]["s1"]["STEI-AGR"]},
                    "careful": {"VERD-FAB": routes_out["rigorous"]["s1"]["VERD-FAB"], "STEI-AGR": routes_out["rigorous"]["s1"]["STEI-AGR"]},
                    "thorough": s1_key_g,
                },
            },
            {
                "id": "R3", "name": "Projected 2027 distress stabilization credit causal value-added (NOK M/yr)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key_m",
                "depends": [], "independent": "stabilization_credit_quarterly_panel_2024_2026.csv and stabilization_eligibility_2027.xlsx",
                "golden": s2_key_g,
                "bands": {"STJO-LOG": res["s2_bands"]["STJO-LOG"], "ORDA-MET": res["s2_bands"]["ORDA-MET"]},
                "partly_share": 0.5, "precedent": ["L11", "L82", "L17"],
                "passes": {
                    "quick": {"STJO-LOG": routes_out["direct"]["s2"]["STJO-LOG"], "ORDA-MET": routes_out["direct"]["s2"]["ORDA-MET"]},
                    "careful": {"STJO-LOG": routes_out["rigorous"]["s2"]["STJO-LOG"], "ORDA-MET": routes_out["rigorous"]["s2"]["ORDA-MET"]},
                    "thorough": s2_key_g,
                },
            },
            {
                "id": "R4", "name": "Projected 2027 net catchment export-voucher value-added (NOK M/yr)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key_m",
                "depends": [], "independent": "export_voucher_establishment_sales_2023_2026.csv and catchment_market_structure_2026.csv",
                "golden": s3_key_g,
                "bands": {"NAMS-FOR": res["s3_bands"]["NAMS-FOR"], "PORTFOLIO_TOTAL": res["s3_bands"]["PORTFOLIO_TOTAL"]},
                "partly_share": 0.5, "precedent": ["L23", "L21", "L03"],
                "passes": {
                    "quick": {"NAMS-FOR": routes_out["direct"]["s3"]["NAMS-FOR"], "PORTFOLIO_TOTAL": _r(sum(routes_out["direct"]["s3"].values()), 2)},
                    "careful": {"NAMS-FOR": routes_out["rigorous"]["s3"]["NAMS-FOR"], "PORTFOLIO_TOTAL": _r(sum(routes_out["rigorous"]["s3"].values()), 2)},
                    "thorough": s3_key_g,
                },
            },
            {
                "id": "R5", "name": "Native-unit historical falsification diagnostics F1-F3 (composite error ratio)",
                "graded_as": "Step-by-Step", "step": "val", "figure": "composite_falsification_golden",
                "depends": ["R2", "R3", "R4"], "independent": "",
                "golden": 1.00, "band": [0.0, 1.80], "precedent": ["L28"],
                "passes": {"quick": falsification["composite"]["direct"], "careful": falsification["composite"]["rigorous"], "thorough": 1.00},
            },
            {
                "id": "R6", "name": "Three-tier 2027 cluster renewal classifications",
                "graded_as": "Recommendation", "step": "rec", "figure": "call_summary",
                "depends": ["R2", "R3", "R4", "R5"], "independent": "",
                "golden": call_summary_g, "precedent": ["L11"],
                "passes": {"quick": _fmt_call(routes_out["direct"]["tiers"]), "careful": _fmt_call(routes_out["rigorous"]["tiers"]), "thorough": call_summary_g},
            },
        ],
        "hints": [
            {"sentence": "SME grant lottery odds rise with firm size while grant CATE falls with firm size, so tier-FE OLS weights mid-sized firms by p(1-p) and misprices LARGE-heavy VERD-FAB and MICRO-heavy STEI-AGR.", "rescues": ["R2"]},
            {"sentence": "Stabilization credit eligibility triggered on a 2-quarter revenue dip creates massive AR(1) regression-to-the-mean in before-after and TWFE DiD, inflating low-capital STJO-LOG while pooled RD underprices high-capital ORDA-MET.", "rescues": ["R3"]},
            {"sentence": "Export vouchers carry cluster pre-trends and steal sales from paired same-catchment non-recipient competitors in proportion to local market share, erasing domestic NAMS-FOR while sparing export-oriented TROND-MAR.", "rescues": ["R4"]},
        ],
        "routes": [{"name": "golden", "answer": tiers, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "map", "golden_answer": tiers, "golden_family": golden_family,
            "shortcuts": shortcuts, "perturbations": perturb_list,
        },
        "factorial": {
            "golden_answer": tiers,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["tiers"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "stratified-odds tier CATE post-stratification (assignment_odds_by_group)",
                    "precedent": ["L13", "L14", "L39"],
                    "dropped": {"answer": lattice_out["S1"]["tiers"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["tiers"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "Ashenfelter-dip cutoff RD / pre-dip dynamic ANCOVA interacted with capital intensity (selection_on_peak_baseline)",
                    "precedent": ["L11", "L82", "L17"],
                    "dropped": {"answer": lattice_out["S2"]["tiers"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["tiers"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "unit-trend catchment DiD netting local-share competitor cannibalization (cannibalisation_with_pretrend)",
                    "precedent": ["L23", "L21", "L03"],
                    "dropped": {"answer": lattice_out["S3"]["tiers"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["tiers"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, European slash dates, legacy TRD-C1..C6 mapping, DRAFT_2026 and distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2); f.write("\n")
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2); f.write("\n")
    print(f"Wrote figures.json and effort.json: full={full_renew}, trans={trans_list}, sunset={sunset_list}, cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}.")
    return figures


if __name__ == "__main__":
    compute_all()
