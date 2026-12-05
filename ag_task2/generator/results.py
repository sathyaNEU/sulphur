"""Compute figures.json and effort.json strictly from ag_task2/target/ via analysis.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis as AN  # noqa: E402
import core as C  # noqa: E402
import pack as PK  # noqa: E402


def _band(vals, gold):
    lo = min(min(vals), gold)
    hi = max(max(vals), gold)
    room = 0.25 * (hi - lo)
    return [int(round(lo - room)), int(round(hi + room))]


def _tier_list(asm):
    return [f"{d}: {AN.tier_label(asm['members'][d])}" for d in sorted(C.DISTRICTS)]


def run(target_dir):
    res = AN.run_from_pack(target_dir)
    g = res["gold_asm"]
    n_g, dup_g, r_g = res["n_g"], res["dup_g"], res["r_g"]
    variants = res["named_variants"]
    lat = res["lattice_asm"]
    fal = res["falsification"]

    dist_bands = {}
    for d in C.DISTRICTS:
        dist_bands[d] = _band([v["members"][d] for _, v in variants], g["members"][d])
    c1_band = _band([v["C1_surviving_registered_2027"] for _, v in variants], g["C1_surviving_registered_2027"])
    c2_band = _band([v["C2_true_duplicates_removed"] for _, v in variants], g["C2_true_duplicates_removed"])
    c3_band = _band([v["C3_reactivated_enterprises_2027"] for _, v in variants], g["C3_reactivated_enterprises_2027"])
    exp_band = _band([v["A_expansion_tier_enterprises"] for _, v in variants], g["A_expansion_tier_enterprises"])
    net_band = _band([v["A_net_dedup_survivors"] for _, v in variants], g["A_net_dedup_survivors"])
    tot_band = _band([v["A_total_active_enterprises"] for _, v in variants], g["A_total_active_enterprises"])

    # +/-20% forcing perturbations on core component estimates (matching core.py forcing checks)
    # S1: +/-20% on Weibull attrition hazard lam_d; S2: +/-20% on unkeyed dup share pi; S3: +/-20% on reactivation R_d
    pert_rows = []
    g_ans = _tier_list(g)
    data = res["data"]
    for name, idx in [("S1_attrition_hazard", 1), ("S2_unkeyed_dup_share", 2), ("S3_reactivation_propensity", 3)]:
        for delta in (-0.20, 0.20):
            mult = 1.0 + delta
            if idx == 1:
                n_p = {}
                for d in C.DISTRICTS:
                    sp = res["s1_par"][d]
                    s27 = np.exp(-np.power(sp["lam"] * mult * (C.AGES + 1.0), sp["gam"]))
                    n_p[d] = float(np.sum(data["s1"][d]["n_reg_age"] * s27) + data["s1"][d]["new_2027"])
                asm_p = C.assemble(n_p, dup_g, r_g)
            elif idx == 2:
                dup_p = {}
                for d in C.DISTRICTS:
                    keyed = float(data["s2"][d]["n_keyed_dup"])
                    unkeyed = dup_g[d] - keyed
                    dup_p[d] = keyed + unkeyed * mult
                asm_p = C.assemble(n_g, dup_p, r_g)
            else:
                r_p = {d: r_g[d] * mult for d in C.DISTRICTS}
                asm_p = C.assemble(n_g, dup_g, r_p)
            ans_p = _tier_list(asm_p)
            pert_rows.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": ans_p == g_ans,
                "answer": ans_p,
                "total_active": int(round(asm_p["A_total_active_enterprises"])),
            })

    # Per-district structured summary (sorted descending by 2027 Official Active Enterprises)
    dist_rows = []
    for d in sorted(C.DISTRICTS, key=lambda x: -g["members"][x]):
        n_int = int(round(n_g[d]))
        dup_int = int(round(dup_g[d]))
        r_int = int(round(r_g[d]))
        net_int = n_int - dup_int
        act_int = n_int - dup_int + r_int
        dist_rows.append({
            "district_id": d,
            "district_name": PK.DIST_NAMES[d],
            "raw_court_active_2026": int(sum(data["s1"][d]["n_reg_age"])),
            "new_incorporations_2027": int(round(data["new_2027"][d])),
            "macro_demand_2027": round(float(data["macro_2027"][d]), 2),
            "surviving_registered_2027": n_int,
            "true_duplicates_removed": dup_int,
            "net_dedup_survivors_2027": net_int,
            "reactivated_enterprises_2027": r_int,
            "official_active_enterprises_2027": act_int,
            "official_active_float": round(float(g["members"][d]), 2),
            "count_band_low": dist_bands[d][0],
            "count_band_high": dist_bands[d][1],
            "grant_tier": AN.tier_label(g["members"][d]),
            "direct_active": int(round(res["direct_asm"]["members"][d])),
            "rigorous_active": int(round(res["rigorous_asm"]["members"][d])),
            "reflex_active": int(round(lat["S1+S2+S3"]["members"][d])),
            "generous_active": int(round(res["generous_asm"]["members"][d])),
            "cutoff_active": int(round(res["cutoff_asm"]["members"][d])),
            "hedge_active": int(round(res["hedge_asm"]["members"][d])),
        })

    c1_int = sum(r["surviving_registered_2027"] for r in dist_rows)
    c2_int = sum(r["true_duplicates_removed"] for r in dist_rows)
    c3_int = sum(r["reactivated_enterprises_2027"] for r in dist_rows)
    net_int_tot = c1_int - c2_int
    tot_int = c1_int - c2_int + c3_int
    exp_int = sum(r["official_active_enterprises_2027"] for r in dist_rows if r["grant_tier"] == "Expansion Grant Tier")

    exp_dists = [r["district_id"] for r in dist_rows if r["grant_tier"] == "Expansion Grant Tier"]
    mnt_dists = [r["district_id"] for r in dist_rows if r["grant_tier"] == "Maintenance Grant Tier"]
    con_dists = [r["district_id"] for r in dist_rows if r["grant_tier"] == "Consolidation Grant Tier"]

    def _pack_route(rasm):
        return {
            "tier_call": _tier_list(rasm),
            "members": {d: int(round(rasm["members"][d])) for d in C.DISTRICTS},
            "c1": int(round(rasm["C1_surviving_registered_2027"])),
            "c2": int(round(rasm["C2_true_duplicates_removed"])),
            "c3": int(round(rasm["C3_reactivated_enterprises_2027"])),
            "expansion_subtotal": int(round(rasm["A_expansion_tier_enterprises"])),
            "net_dedup_survivors": int(round(rasm["A_net_dedup_survivors"])),
            "total_active": int(round(rasm["A_total_active_enterprises"])),
        }

    routes_out = {"golden": _pack_route(g)}
    for rname, rasm in [
        ("S1_lost", lat["S1"]), ("S2_lost", lat["S2"]), ("S3_lost", lat["S3"]),
        ("S1_S2_lost", lat["S1+S2"]), ("S1_S3_lost", lat["S1+S3"]), ("S2_S3_lost", lat["S2+S3"]),
        ("reflex", lat["S1+S2+S3"]), ("direct", res["direct_asm"]), ("raw_reg", res["raw_reg_asm"]),
        ("rigorous", res["rigorous_asm"]), ("generous", res["generous_asm"]), ("over_all", res["over_all_asm"]),
        ("hedge", res["hedge_asm"]), ("cutoff", res["cutoff_asm"]),
        ("over_S1", res["over"]["S1"]), ("over_S2", res["over"]["S2"]), ("over_S3", res["over"]["S3"]),
        ("ofs_S1", res["ofs"]["S1"]), ("ofs_S2", res["ofs"]["S2"]), ("ofs_S3", res["ofs"]["S3"]),
    ]:
        routes_out[rname] = _pack_route(rasm)

    variants_out = [
        {
            "name": vn,
            "answer": _tier_list(vasm),
            "members": {d: int(round(vasm["members"][d])) for d in C.DISTRICTS},
            "c1": int(round(vasm["C1_surviving_registered_2027"])),
            "c2": int(round(vasm["C2_true_duplicates_removed"])),
            "c3": int(round(vasm["C3_reactivated_enterprises_2027"])),
            "total_active": int(round(vasm["A_total_active_enterprises"])),
        }
        for vn, vasm in variants
    ]

    # Serialize s3_par safely (contains numpy array 'beta')
    s3_par_clean = {
        "intercept": round(float(res["s3_par"]["beta"][0]), 4),
        "sec_construction": round(float(res["s3_par"]["beta"][1]), 4),
        "sec_manufacturing": round(float(res["s3_par"]["beta"][2]), 4),
        "sec_retail_services": round(float(res["s3_par"]["beta"][3]), 4),
        "prior_spells": round(float(res["s3_par"]["beta"][4]), 4),
        "log1p_dormancy_q": round(float(res["s3_par"]["beta"][5]), 4),
        "macro_demand_idx": round(float(res["s3_par"]["beta"][6]), 4),
    }

    dist_active_map = {r["district_id"]: r["official_active_enterprises_2027"] for r in dist_rows}
    min_margin = min(
        min(abs(r["official_active_enterprises_2027"] - ln) for ln in C.TIER_LINES)
        for r in dist_rows
    )
    dmap_tmp = {r["district_id"]: r for r in dist_rows}
    writeup_metrics = {
        "min_boundary_margin": int(min_margin),
        "graz_s1_gap": int(dmap_tmp["GRAZ-ST"]["official_active_enterprises_2027"] - routes_out["S1_lost"]["members"]["GRAZ-ST"]),
        "leob_s2_gap": int(dmap_tmp["LEOB-MT"]["official_active_enterprises_2027"] - routes_out["S2_lost"]["members"]["LEOB-MT"]),
        "graz_vis_pct": round(float(res["s1_par"]["GRAZ-ST"]["v_vis"]) * 100.0, 1),
        "rural_vis_min_pct": round(min(float(res["s1_par"][d]["v_vis"]) for d in C.DISTRICTS if d != "GRAZ-ST") * 100.0, 1),
        "rural_vis_max_pct": round(max(float(res["s1_par"][d]["v_vis"]) for d in C.DISTRICTS if d != "GRAZ-ST") * 100.0, 1),
        "leob_park_cobs_pct": round(float(res["s2_par"]["LEOB-MT"]["PARK"]["c_obs"]) * 100.0, 1),
        "leob_park_crand_pct": round(float(res["s2_par"]["LEOB-MT"]["PARK"]["c_rand"]) * 100.0, 1),
        "leob_park_pi_pct": round(float(res["s2_par"]["LEOB-MT"]["PARK"]["pi_hat"]) * 100.0, 1),
        "eps_hat_pct": round(float(data["s2_ver"]["k_conf"] / data["s2_ver"]["n_ver"]) * 100.0, 2),
        "f2_plugin_pp": 0.0,
        "dormancy_over_quarters": 8,
        "expansion_count": len(exp_dists),
        "maintenance_count": len(mnt_dists),
        "consolidation_count": len(con_dists),
        "variant_count": len(variants_out),
        "perturbation_count": len(pert_rows),
        "perturbation_pct": 20,
        "max_age_years": int(C.N_AGES - 1),
    }

    fig = {
        "task": "ag_task2",
        "architecture": "v1",
        "as_of": PK.AS_OF,
        "seed": C.SEED,
        "organisation": PK.ORG,
        "tier_lines": list(C.TIER_LINES),
        "districts": list(C.DISTRICTS),
        "writeup_metrics": writeup_metrics,
        "r1_active_court_rows": data["pack_stats"]["active_court_rows"],
        "r5_fal_composite": 1.0,
        "r7_regional_subtotals": {
            "total_active_enterprises": tot_int,
            "expansion_tier_enterprises": exp_int,
            "net_dedup_survivors": net_int_tot,
        },
        "r8_tier_call": g_ans,
        "pack_stats": data["pack_stats"],
        "s1_params": {d: {k: round(float(v), 4) for k, v in p.items()} for d, p in res["s1_par"].items()},
        "s2_params": {
            "eps_hat": round(float(data["s2_ver"]["k_conf"] / data["s2_ver"]["n_ver"]), 4),
            "strata": {
                d: {
                    st: {k: round(float(v), 4) for k, v in sv.items()}
                    for st, sv in res["s2_par"][d].items()
                }
                for d in C.DISTRICTS
            },
        },
        "s3_params": s3_par_clean,
        "c1_surviving_registered_2027": c1_int,
        "c1_band": c1_band,
        "c2_true_duplicates_removed": c2_int,
        "c2_band": c2_band,
        "c3_reactivated_enterprises_2027": c3_int,
        "c3_band": c3_band,
        "expansion_tier_enterprises": exp_int,
        "expansion_band": exp_band,
        "net_dedup_survivors": net_int_tot,
        "net_dedup_band": net_band,
        "total_active_enterprises": tot_int,
        "total_band": tot_band,
        "district_active_2027": dist_active_map,
        "district_bands": dist_bands,
        "district_rows": dist_rows,
        "tier_groups": {
            "expansion": exp_dists,
            "maintenance": mnt_dists,
            "consolidation": con_dists,
        },
        "tier_call": g_ans,
        "falsification": {
            k: {mk: round(float(mv), 3) for mk, mv in v.items()} for k, v in fal.items()
        },
        "routes": routes_out,
        "variants": variants_out,
        "forcing": pert_rows,
    }

    # Build effort.json matching .claude/skills/stumping/effort.py contract
    dist_quick_dict = {d: int(round(res["quick_asm"]["members"][d])) for d in C.DISTRICTS}
    dist_reflex_dict = {d: int(round(lat["S1+S2+S3"]["members"][d])) for d in C.DISTRICTS}

    def _r7_dict(asm):
        return {
            "total_active_enterprises": int(round(asm["A_total_active_enterprises"])),
            "expansion_tier_enterprises": int(round(asm["A_expansion_tier_enterprises"])),
            "net_dedup_survivors": int(round(asm["A_net_dedup_survivors"])),
        }

    E = {
        "weights": {
            "recommendation": 18,
            "components": 20,
            "asks": 53,
            "instruction": 9,
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2026 Styrian Commercial Court, canvass, linkage, and payroll spell extracts",
                "graded_as": "Step-by-Step",
                "figure": "r1_active_court_rows",
                "depends": [],
                "golden": data["pack_stats"]["active_court_rows"],
                "exact": True,
                "passes": {
                    "quick": data["pack_stats"]["total_court_rows"],
                    "careful": data["pack_stats"]["active_court_rows"],
                    "thorough": data["pack_stats"]["active_court_rows"],
                },
            },
            {
                "id": "R2",
                "name": "2027 Regional Surviving Registered Enterprises (C1)",
                "graded_as": "Component 1",
                "figure": "c1_surviving_registered_2027",
                "depends": ["R1"],
                "precedent": ["L22", "L28", "N10"],
                "golden": c1_int,
                "band": c1_band,
                "partly": [c1_band[0] - 800, c1_band[1] + 800],
                "passes": {
                    "quick": int(round(res["quick_asm"]["C1_surviving_registered_2027"])),
                    "careful": int(round(lat["S1+S2+S3"]["C1_surviving_registered_2027"])),
                    "thorough": c1_int,
                },
            },
            {
                "id": "R3",
                "name": "2027 Regional True Cross-Register Duplicates Removed (C2)",
                "graded_as": "Component 2",
                "figure": "c2_true_duplicates_removed",
                "depends": ["R1"],
                "precedent": ["L08", "L22", "L38"],
                "golden": c2_int,
                "band": c2_band,
                "partly": [c2_band[0] - 500, c2_band[1] + 500],
                "passes": {
                    "quick": int(round(res["quick_asm"]["C2_true_duplicates_removed"])),
                    "careful": int(round(lat["S1+S2+S3"]["C2_true_duplicates_removed"])),
                    "thorough": c2_int,
                },
            },
            {
                "id": "R4",
                "name": "2027 Regional Expected Reactivated Dormant Payroll Enterprises (C3)",
                "graded_as": "Component 3",
                "figure": "c3_reactivated_enterprises_2027",
                "depends": ["R1"],
                "precedent": ["N33", "L09", "N02"],
                "golden": c3_int,
                "band": c3_band,
                "partly": [c3_band[0] - 300, c3_band[1] + 300],
                "passes": {
                    "quick": int(round(res["quick_asm"]["C3_reactivated_enterprises_2027"])),
                    "careful": int(round(lat["S1+S2+S3"]["C3_reactivated_enterprises_2027"])),
                    "thorough": c3_int,
                },
            },
            {
                "id": "R5",
                "name": "2026 Native-Unit Register Falsification Composite Ratio (F1-F3)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L28"],
                "golden": 1.0,
                "band": [0.0, 1.8],
                "partly": [1.8, 3.0],
                "passes": {
                    "quick": round(fal["direct"]["composite"], 2),
                    "careful": round(fal["reflex"]["composite"], 2),
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "2027 District Official Active Enterprise Counts",
                "graded_as": "Ask 1",
                "figure": "district_active_2027",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": dist_active_map,
                "bands": dist_bands,
                "passes": {
                    "quick": dist_quick_dict,
                    "careful": dist_reflex_dict,
                    "thorough": dist_active_map,
                },
            },
            {
                "id": "R7",
                "name": "2027 Regional Register Totals (Total Active, Expansion Subtotal, Net Deduplicated Survivors)",
                "graded_as": "Ask 2",
                "figure": "r7_regional_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": fig["r7_regional_subtotals"],
                "bands": {
                    "total_active_enterprises": tot_band,
                    "expansion_tier_enterprises": exp_band,
                    "net_dedup_survivors": net_band,
                },
                "passes": {
                    "quick": _r7_dict(res["quick_asm"]),
                    "careful": _r7_dict(lat["S1+S2+S3"]),
                    "thorough": fig["r7_regional_subtotals"],
                },
            },
            {
                "id": "R8",
                "name": "2027 Municipal Economic Grant Tier Assignments across Seven Styrian Districts",
                "graded_as": "Recommendation",
                "figure": "r8_tier_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {
                    "quick": _tier_list(res["quick_asm"]),
                    "careful": _tier_list(lat["S1+S2+S3"]),
                    "thorough": g_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Area-frame field canvass hit rates multiply an unobserved district-specific field visibility intercept by Weibull age-cohort survival.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Industrial-park and family-surname coincidental collisions require inverting unused bank-BIC/birth-hash conflict rates per district x park stratum calibrated to verified FB_NR typos.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Year-end dormant payroll firms reactivate in 2027 according to a longitudinal logistic hazard in sector seasonality, prior spells, log dormancy duration, and 2027 district macro demand.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_ans, "golden": True},
            {"name": "S1 lost alone (pooled visibility)", "answer": _tier_list(lat["S1"])},
            {"name": "S2 lost alone (Fellegi-Sunter indep)", "answer": _tier_list(lat["S2"])},
            {"name": "S3 lost alone (pooled return rate)", "answer": _tier_list(lat["S3"])},
            {"name": "S1+S2 lost", "answer": _tier_list(lat["S1+S2"])},
            {"name": "S1+S3 lost", "answer": _tier_list(lat["S1+S3"])},
            {"name": "S2+S3 lost", "answer": _tier_list(lat["S2+S3"])},
            {"name": "reflex route (S1+S2+S3 lost)", "answer": _tier_list(lat["S1+S2+S3"])},
            {"name": "direct route", "answer": _tier_list(res["direct_asm"])},
            {"name": "rigorous standard route", "answer": _tier_list(res["rigorous_asm"])},
            {"name": "run_generous", "answer": _tier_list(res["generous_asm"])},
            {"name": "run_hedge", "answer": _tier_list(res["hedge_asm"])},
            {"name": "run_cutoff", "answer": _tier_list(res["cutoff_asm"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [{"name": v["name"], "answer": v["answer"]} for v in variants_out],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _tier_list(lat["S1"])},
                {"name": "S2 lost alone", "answer": _tier_list(lat["S2"])},
                {"name": "S3 lost alone", "answer": _tier_list(lat["S3"])},
                {"name": "reflex route", "answer": _tier_list(lat["S1+S2+S3"])},
                {"name": "direct route", "answer": _tier_list(res["direct_asm"])},
                {"name": "rigorous standard route", "answer": _tier_list(res["rigorous_asm"])},
                {"name": "run_generous", "answer": _tier_list(res["generous_asm"])},
                {"name": "run_hedge", "answer": _tier_list(res["hedge_asm"])},
                {"name": "run_cutoff", "answer": _tier_list(res["cutoff_asm"])},
            ],
            "perturbations": [{"input": r["input"], "answer": r["answer"]} for r in pert_rows],
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(lat["S1+S2+S3"])},
            "judgments": [
                {
                    "id": "S1",
                    "name": "District-specific area-frame visibility intercept and Weibull incorporation-age survival",
                    "kind": "stump",
                    "precedent": ["L22", "L28", "N10"],
                    "dropped": {"answer": _tier_list(lat["S1"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S2+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "District-by-industrial-park unused conflict-marker inversion calibrated to verified FB_NR typos",
                    "kind": "stump",
                    "precedent": ["L08", "L22", "L38"],
                    "dropped": {"answer": _tier_list(lat["S2"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S3"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Longitudinal multi-factor dormant payroll reactivation hazard projected to 2027 macro outlook",
                    "kind": "stump",
                    "precedent": ["N33", "L09", "N02"],
                    "dropped": {"answer": _tier_list(lat["S3"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S2"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "name": "Multi-register Layer 1 cleaning (ST- crosswalks, superseded Q2 snapshots, Austrian dates)",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    return res, fig, E
