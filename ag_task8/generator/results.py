#!/usr/bin/env python3
"""Compute golden figures, 24-variant bands, Cartesian bounds, falsification, routes, and effort.json for ag_task8 (Pass 2)."""
import json
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import core  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def tier_of(v: float) -> str:
    if v >= 76.0:
        return "Star Bonus Eligible"
    if v >= 62.0:
        return "Standard Network Tier"
    return "Remediation Required"


def _tier_list(m_dict):
    return [f"{h}: {tier_of(m_dict[h])}" for h in sorted(core.HUBS)]


def compute_all():
    data, conf = analysis.load_conformed()

    # Golden blind fits on conformed target/ data
    c1_g, p1_g, f1_g = core.fit_s1_golden(data)
    c2_g, p2_g, f2_g = core.fit_s2_golden(data)
    c3_g, p3_g, f3_g = core.fit_s3_golden(data)
    gold_vals, gold_figs = core.assemble(c1_g, c2_g, c3_g)

    # Shortcuts
    s1_sc = core.fit_s1_shortcuts(data)
    s2_sc = core.fit_s2_shortcuts(data)
    s3_sc = core.fit_s3_shortcuts(data)

    c1_dir, f1_dir = s1_sc["direct"]
    c1_ov, f1_ov = s1_sc["overlap_shift"]
    c1_ofs, f1_ofs = s1_sc["ofs_hosp_only"]
    c1_ovr, f1_ovr = s1_sc["over"]

    c2_dir, f2_dir = s2_sc["direct"]
    c2_pl, f2_pl = s2_sc["pooled_return"]
    c2_ofs, f2_ofs = s2_sc["ofs_uncensored_hub"]
    c2_ovr, f2_ovr = s2_sc["over"]

    c3_dir, f3_dir = s3_sc["direct"]
    c3_flt, f3_flt = s3_sc["flat_lab_deduct"]
    c3_ofs, f3_ofs = s3_sc["ofs_early_support"]
    c3_ovr, f3_ovr = s3_sc["over"]

    # 28-variant battery + Cartesian extremes (400 S1 x S2 x S3 combinations including Cox+Breslow, Direct k=12, Isotonic!)
    variants, cart = core.run_variant_battery(data, return_cartesian=True)
    cart_figs = [f for _, f in cart]

    def band_of(fid):
        vals = [f[fid] for f in cart_figs]
        return [float(min(vals)), float(max(vals))]

    def vband_of(fid):
        vals = [v["figs"][fid] for v in variants.values()]
        return [float(min(vals)), float(max(vals))]

    bands = {fid: band_of(fid) for fid in gold_figs}
    vbands = {fid: vband_of(fid) for fid in gold_figs}

    # Lattice & run routes
    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice = {}
    for lk, l1, l2, l3 in lattice_keys:
        mv, fv = core.assemble(c1_ov if l1 else c1_g, c2_pl if l2 else c2_g, c3_flt if l3 else c3_g)
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {h: tier_of(mv[h]) for h in core.HUBS}}

    dir_m, dir_f = core.assemble(c1_dir, c2_dir, c3_dir)
    rig_m, rig_f = lattice["S1+S2+S3"]["members"], lattice["S1+S2+S3"]["figs"]
    ofs1_m, ofs1_f = core.assemble(c1_ofs, c2_g, c3_g)
    ofs2_m, ofs2_f = core.assemble(c1_g, c2_ofs, c3_g)
    ofs3_m, ofs3_f = core.assemble(c1_g, c2_g, c3_ofs)
    cut_m, cut_f = core.assemble(c1_dir, c2_dir, c3_ovr)
    gen_m, gen_f = core.assemble(c1_ovr, c2_ovr, c3_dir)

    def _blend(a):
        return core.assemble(
            {h: a * c1_g[h] + (1.0 - a) * c1_ov[h] for h in core.HUBS},
            {h: a * c2_g[h] + (1.0 - a) * c2_pl[h] for h in core.HUBS},
            {h: a * c3_g[h] + (1.0 - a) * c3_flt[h] for h in core.HUBS},
        )
    hdg_m, hdg_f = _blend(0.35)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    # 6 independent stream perturbations
    gold_tiers = {h: tier_of(gold_vals[h]) for h in core.HUBS}
    g_ans = _tier_list(gold_vals)
    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-5", 0.95), ("C1_+5", 1.05), ("C2_-10", 0.90), ("C2_+10", 1.10), ("C3_-10", 0.90), ("C3_+10", 1.10)]:
        a1 = {h: c1_g[h] * (mult if sname.startswith("C1") else 1.0) for h in core.HUBS}
        a2 = {h: c2_g[h] * (mult if sname.startswith("C2") else 1.0) for h in core.HUBS}
        a3 = {h: c3_g[h] * (mult if sname.startswith("C3") else 1.0) for h in core.HUBS}
        pm, pf = core.assemble(a1, a2, a3)
        pt = {h: tier_of(pm[h]) for h in core.HUBS}
        flips = [h for h in core.HUBS if pt[h] != gold_tiers[h]]
        perturbations[sname] = {
            "flips": flips, "n_flips": len(flips),
            "net_pct": pf["A_network_persistence_pct"],
            "net_pts": pf["A_network_persistent_patients"],
            "members": pm,
        }
        pert_rows.append({"input": sname, "answer": _tier_list(pm)})

    # Per-hub detailed breakdown
    hubs_detail = {}
    for h in core.HUBS:
        pts = data["patients"][h]
        n_p = len(pts)
        raw_c1 = 100.0 * float(np.mean([p["raw_claims_cont"] for p in pts]))
        auto_share = 100.0 * float(np.mean([p["is_auto"] for p in pts]))
        auto_cont = 100.0 * float(np.mean([p["sf_cont"] * p["is_auto"] for p in pts]))
        gap_cnt = sum(1 for p in pts if p["sf_cont"] == 0)
        sp_h = [r for r in data["gap_spells"] if r["hub"] == h]
        outreach_pct = 100.0 * float(np.mean([r["outreach"] for r in sp_h])) if sp_h else 0.0
        obs_ret_pct = 100.0 * float(np.mean([r["reinit_event"] for r in sp_h])) if sp_h else 0.0
        fid = f"A_{h.replace('-', '_')}"
        v_tot = gold_vals[h]
        min_marg = min(abs(v_tot - 62.0), abs(v_tot - 76.0))
        h3 = p3_g["hubs"][h]
        hubs_detail[h] = {
            "n_patients": n_p,
            "copay_tier": int(data["active_hubs"][h]["payer_copay_tier"]),
            "raw_claims_c1_pct": raw_c1,
            "c1_stockflow_pct": c1_g[h],
            "gap_patient_count": gap_cnt,
            "outreach_pct": outreach_pct,
            "obs_uncensored_ret_pct": obs_ret_pct,
            "c2_reinit_pct": c2_g[h],
            "autoship_share_pct": auto_share,
            "auto_cont_share_pct": auto_cont,
            "phantom_b0": h3["b"][0],
            "phantom_b1": h3["b"][1],
            "phantom_beta": h3["beta"],
            "phantom_365_frac_pct": 100.0 * h3["phantom_365"],
            "c3_phantom_pct": c3_g[h],
            "c3_phantom_neg_pct": -c3_g[h],
            "true_persist_pct": v_tot,
            "persistent_patients": n_p * v_tot / 100.0,
            "band": bands[fid],
            "vband": vbands[fid],
            "min_margin": min_marg,
            "tier": gold_tiers[h],
        }

    # Verify zero straddling bands
    for h in core.HUBS:
        lo, hi = hubs_detail[h]["band"]
        assert tier_of(lo) == tier_of(hi) == gold_tiers[h], f"Straddling band on {h}: [{lo}, {hi}]"

    writeup_metrics = {
        "hurdle_rem": 62.0,
        "hurdle_star": 76.0,
        "gap_days": 60,
        "gap_low_days": 58,
        "gap_high_days": 62,
        "horizon_days": 180,
        "day_365": 365,
        "target_streak_k": core.TARGET_STREAK_K,
        "trough_cutoff_ng_ml": 10.0,
        "p_manual_pct": round(100.0 * p3_g["p_manual"], 2),
        "n_patients_min": min(core.HUB_PARAMS[h]["n_patients"] for h in core.HUBS),
        "n_patients_max": max(core.HUB_PARAMS[h]["n_patients"] for h in core.HUBS),
        "n_patients_total": conf["total_patients_4200"],
        "n_hubs": 7,
        "n_variants": len(variants),
        "n_s2_models": 8,
        "n_s3_models": 13,
        "n_cart_combos": len(cart),
        "n_perturbations": 6,
        "early_mo_max": 4,
        "late_streak_min": 8,
        "pack_units_small": 60,
        "pack_units_large": 120,
        "dose_small": 2.0,
        "dose_large": 4.0,
        "dose_up_large": 8.0,
        "weibull_shape": round(p2_g["shape"], 3),
        "weibull_b0": round(p2_g["beta"][0], 3),
        "weibull_outreach": round(p2_g["beta"][1], 3),
        "weibull_copay": round(p2_g["beta"][2], 3),
        "weibull_ph_b0": round(p2_g["shape"] * p2_g["beta"][0], 3),
        "weibull_ph_outreach": round(p2_g["shape"] * p2_g["beta"][1], 3),
        "weibull_ph_copay": round(p2_g["shape"] * p2_g["beta"][2], 3),
        "c3_mailorder_mean": round(0.5 * (c3_g["ROCK-MET"] + c3_g["BALT-CEN"]), 2),
        "pert_5": 5,
        "pert_10": 10,
        "carryover_low": 0.95,
        "carryover_high": 1.00,
    }

    r7_subtotals = {
        "star_bonus_cohort_mean": round(gold_figs["A_star_bonus_cohort_mean"], 2),
        "standard_cohort_mean": round(gold_figs["A_standard_cohort_mean"], 2),
        "network_persistence_pct": round(gold_figs["A_network_persistence_pct"], 2),
        "network_persistent_patients": round(gold_figs["A_network_persistent_patients"], 0),
    }

    figures_payload = {
        "task": "ag_task8",
        "seed": core.SEED,
        "conformance": conf,
        "writeup_metrics": writeup_metrics,
        "r1_claims": conf["d1_claims"],
        "r2_c1_annapolis": round(gold_figs["C1_annapolis_stockflow_pct"], 2),
        "r3_c2_frederick": round(gold_figs["C2_frederick_reinit_pct"], 2),
        "r4_c3_spread": round(gold_figs["C3_mailorder_phantom_spread_pct"], 2),
        "r5_fal_composite": 1.0,
        "r6_hub_rates": {h: round(gold_vals[h], 2) for h in core.HUBS},
        "r7_network_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "parameters": {
            "s2_weibull": p2_g,
            "s3_p_manual": p3_g["p_manual"],
            "s3_hubs": p3_g["hubs"],
        },
        "hubs": hubs_detail,
        "golden": gold_figs,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_hub": min(core.HUBS, key=lambda h: hubs_detail[h]["min_margin"]),
        "min_margin_pp": min(hubs_detail[h]["min_margin"] for h in core.HUBS),
        "falsification": {
            "F1_golden_pp": f1_g, "F1_overlap_pp": f1_ov, "F1_direct_pp": f1_dir, "F1_ofs_pp": f1_ofs, "F1_over_pp": f1_ovr,
            "F2_golden_pp": f2_g, "F2_pooled_pp": f2_pl, "F2_direct_pp": f2_dir, "F2_ofs_pp": f2_ofs, "F2_over_pp": f2_ovr,
            "F3_golden_pp": f3_g, "F3_flat_pp": f3_flt, "F3_direct_pp": f3_dir, "F3_ofs_pp": f3_ofs, "F3_over_pp": f3_ovr,
            "composite_golden": 1.0,
            "composite_rigorous": f_idx(f1_ov, f2_pl, f3_flt),
            "composite_direct": f_idx(f1_dir, f2_dir, f3_dir),
            "composite_over": f_idx(f1_ovr, f2_ovr, f3_ovr),
        },
        "routes": {
            "direct": {"members": dir_m, "figs": dir_f, "tiers": {h: tier_of(dir_m[h]) for h in core.HUBS}},
            "rigorous": {"members": rig_m, "figs": rig_f, "tiers": {h: tier_of(rig_m[h]) for h in core.HUBS}},
            "ofs_s1": {"members": ofs1_m, "figs": ofs1_f, "tiers": {h: tier_of(ofs1_m[h]) for h in core.HUBS}},
            "ofs_s2": {"members": ofs2_m, "figs": ofs2_f, "tiers": {h: tier_of(ofs2_m[h]) for h in core.HUBS}},
            "ofs_s3": {"members": ofs3_m, "figs": ofs3_f, "tiers": {h: tier_of(ofs3_m[h]) for h in core.HUBS}},
            "cutoff": {"members": cut_m, "figs": cut_f, "tiers": {h: tier_of(cut_m[h]) for h in core.HUBS}},
            "generous": {"members": gen_m, "figs": gen_f, "tiers": {h: tier_of(gen_m[h]) for h in core.HUBS}},
            "hedge": {"members": hdg_m, "figs": hdg_f, "tiers": {h: tier_of(hdg_m[h]) for h in core.HUBS}},
        },
        "lattice": lattice,
        "variants": {k: {"vals": v["vals"], "figs": v["figs"], "tiers": {h: tier_of(v["vals"][h]) for h in core.HUBS}} for k, v in variants.items()},
        "perturbations": perturbations,
        "figures": [
            {
                "id": fid,
                "golden": round(gold_figs[fid], 0 if fid == "A_network_persistent_patients" else 2),
                "exact": gold_figs[fid],
                "band": bands[fid],
            }
            for fid in gold_figs
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    # Exact effort.py schema
    def _r7(fdict):
        return {
            "star_bonus_cohort_mean": round(fdict["A_star_bonus_cohort_mean"], 2),
            "standard_cohort_mean": round(fdict["A_standard_cohort_mean"], 2),
            "network_persistence_pct": round(fdict["A_network_persistence_pct"], 2),
            "network_persistent_patients": round(fdict["A_network_persistent_patients"], 0),
        }

    c1_b = [round(bands["C1_annapolis_stockflow_pct"][0], 2), round(bands["C1_annapolis_stockflow_pct"][1], 2)]
    c2_b = [round(bands["C2_frederick_reinit_pct"][0], 2), round(bands["C2_frederick_reinit_pct"][1], 2)]
    c3_b = [round(bands["C3_mailorder_phantom_spread_pct"][0], 2), round(bands["C3_mailorder_phantom_spread_pct"][1], 2)]
    hub_bands = {h: [round(bands[f"A_{h.replace('-', '_')}"][0], 2), round(bands[f"A_{h.replace('-', '_')}"][1], 2)] for h in core.HUBS}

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
                "name": "Conformed 2025-2026 Chesapeake six-table pharmacy/EHR/hospital/auto-refill/lab/NDC mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_claims",
                "depends": [],
                "golden": conf["d1_claims"],
                "exact": True,
                "passes": {
                    "quick": conf["d1_claims"] - conf["d1_legacy_q1"],
                    "careful": conf["d1_claims"],
                    "thorough": conf["d1_claims"],
                },
            },
            {
                "id": "R2",
                "name": "Annapolis Bay Continuous Pill Stock-Flow Supply Rate (C1)",
                "graded_as": "Component 1",
                "figure": "r2_c1_annapolis",
                "depends": ["R1"],
                "precedent": ["L22", "N03", "N13"],
                "golden": figures_payload["r2_c1_annapolis"],
                "band": c1_b,
                "partly": [round(c1_b[0] - 4.0, 2), round(c1_b[1] + 4.0, 2)],
                "passes": {
                    "quick": round(dir_f["C1_annapolis_stockflow_pct"], 2),
                    "careful": round(rig_f["C1_annapolis_stockflow_pct"], 2),
                    "thorough": figures_payload["r2_c1_annapolis"],
                },
            },
            {
                "id": "R3",
                "name": "Frederick Valley 180-Day Post-Gap Re-Initiation Recovery Rate (C2)",
                "graded_as": "Component 2",
                "figure": "r3_c2_frederick",
                "depends": ["R1"],
                "precedent": ["L46", "N18", "N03"],
                "golden": figures_payload["r3_c2_frederick"],
                "band": c2_b,
                "partly": [round(c2_b[0] - 3.5, 2), round(c2_b[1] + 3.5, 2)],
                "passes": {
                    "quick": round(dir_f["C2_frederick_reinit_pct"], 2),
                    "careful": round(rig_f["C2_frederick_reinit_pct"], 2),
                    "thorough": figures_payload["r3_c2_frederick"],
                },
            },
            {
                "id": "R4",
                "name": "Mail-Order vs Salisbury Shore Fill-12 Automated-Refill Non-Consumption Spread (C3)",
                "graded_as": "Component 3",
                "figure": "r4_c3_spread",
                "depends": ["R1"],
                "precedent": ["L09", "N32", "L44"],
                "golden": figures_payload["r4_c3_spread"],
                "band": c3_b,
                "partly": [round(c3_b[0] - 3.0, 2), round(c3_b[1] + 3.0, 2)],
                "passes": {
                    "quick": round(dir_f["C3_mailorder_phantom_spread_pct"], 2),
                    "careful": round(rig_f["C3_mailorder_phantom_spread_pct"], 2),
                    "thorough": figures_payload["r4_c3_spread"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit 2026 Falsification Composite Index (F1-F3)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L28"],
                "golden": 1.0,
                "band": [0.0, 1.8],
                "partly": [0.0, 3.0],
                "passes": {
                    "quick": round(f_idx(f1_dir, f2_dir, f3_dir), 2),
                    "careful": round(f_idx(f1_ov, f2_pl, f3_flt), 2),
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "Seven-Hub True 12-Month Biologically Confirmed Persistence Rates (%)",
                "graded_as": "Ask 1",
                "figure": "r6_hub_rates",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_hub_rates"],
                "bands": hub_bands,
                "passes": {
                    "quick": {h: round(dir_m[h], 2) for h in core.HUBS},
                    "careful": {h: round(rig_m[h], 2) for h in core.HUBS},
                    "thorough": figures_payload["r6_hub_rates"],
                },
            },
            {
                "id": "R7",
                "name": "Star Bonus, Standard, and Full-Network Persistence Totals",
                "graded_as": "Ask 2",
                "figure": "r7_network_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "star_bonus_cohort_mean": [round(bands["A_star_bonus_cohort_mean"][0], 2), round(bands["A_star_bonus_cohort_mean"][1], 2)],
                    "standard_cohort_mean": [round(bands["A_standard_cohort_mean"][0], 2), round(bands["A_standard_cohort_mean"][1], 2)],
                    "network_persistence_pct": [round(bands["A_network_persistence_pct"][0], 2), round(bands["A_network_persistence_pct"][1], 2)],
                    "network_persistent_patients": [round(bands["A_network_persistent_patients"][0], 0), round(bands["A_network_persistent_patients"][1], 0)],
                },
                "passes": {
                    "quick": _r7(dir_f),
                    "careful": _r7(rig_f),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "2027 Payer Star-Rating Hub Tier Decisions",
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
                "sentence": "Annapolis Bay carries heavy outpatient EHR dose down-titrations and inpatient ward supply pauses extending physical pill supply across nominal claims gaps in D1+D2+D3+D6.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Verified 60-day physical supply interruptions re-initiate across nurse-navigator outreach and copay tiers while late cohorts are right-censored before year-end across D1+D4a+D6.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Automated mail-order refill streaks exhibit hub-specific trough-lab decay relative to manual refills evaluated at consecutive fill 12 rather than early-fill lab means in D4b+D5.",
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
            {"name": "ofs_S1_hosp_only", "answer": _tier_list(ofs1_m)},
            {"name": "ofs_S2_uncensored", "answer": _tier_list(ofs2_m)},
            {"name": "ofs_S3_early_support", "answer": _tier_list(ofs3_m)},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [{"name": k, "answer": _tier_list(v["vals"])} for k, v in variants.items()],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _tier_list(lattice["S1"]["members"])},
                {"name": "S2 lost alone", "answer": _tier_list(lattice["S2"]["members"])},
                {"name": "S3 lost alone", "answer": _tier_list(lattice["S3"]["members"])},
                {"name": "reflex route", "answer": _tier_list(rig_m)},
                {"name": "direct route", "answer": _tier_list(dir_m)},
                {"name": "run_generous", "answer": _tier_list(gen_m)},
                {"name": "run_hedge", "answer": _tier_list(hdg_m)},
                {"name": "run_cutoff", "answer": _tier_list(cut_m)},
                {"name": "ofs_S1_hosp_only", "answer": _tier_list(ofs1_m)},
                {"name": "ofs_S2_uncensored", "answer": _tier_list(ofs2_m)},
                {"name": "ofs_S3_early_support", "answer": _tier_list(ofs3_m)},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Daily patient pill stock-flow replay across EHR titrations and inpatient ward pauses",
                    "kind": "stump",
                    "precedent": ["L22", "N03", "N13"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Right-censored 180-day post-gap re-initiation survival recovery model",
                    "kind": "stump",
                    "precedent": ["L46", "N18", "N03"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "State-dependent auto-refill streak trough-lab decay at consecutive fill 12",
                    "kind": "stump",
                    "precedent": ["L09", "N32", "L44"],
                    "dropped": {"answer": _tier_list(lattice["S3"]["members"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S2"]["members"]), "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH}.")
    print("Golden summary:", {h: round(gold_vals[h], 2) for h in core.HUBS})
    print("Min margin:", figures_payload["min_margin_hub"], round(figures_payload["min_margin_pp"], 2))
    print("Perturbation flips:", {k: v["n_flips"] for k, v in perturbations.items()})


if __name__ == "__main__":
    compute_all()
