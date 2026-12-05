"""Compute figures.json and effort.json strictly from ag_task6/target/ via analysis.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis as AN  # noqa: E402
import core as C  # noqa: E402
import pack as PK  # noqa: E402


def _band(vals, gold, ndig=2):
    lo = min(min(vals), gold)
    hi = max(max(vals), gold)
    room = 0.25 * (hi - lo)
    return [round(lo - room, ndig), round(hi + room, ndig)]


def _tier_list(vals):
    return [f"{e}: {AN.tier_label(vals[e])}" for e in sorted(C.ESTATES)]


def run(target_dir):
    res = AN.run_from_pack(target_dir)
    gv, gf = res["gold"]["vals"], res["gold"]["figs"]
    c1_g, c2_g, c3_g = res["c1_g"], res["c2_g"], res["c3_g"]
    variants = res["named_variants"]
    env_v = res["env_variants"]
    lat = res["lattice_asm"]
    fal = res["falsification"]
    sched = res["data"]["schedule"]

    estate_bands = {
        e: _band([v[e] for v, _ in env_v], gv[e])
        for e in C.ESTATES
    }
    c1_band = _band([f["C1_jurong_commodity_m"] for _, f in env_v], gf["C1_jurong_commodity_m"])
    c2_band = _band([f["C2_highpress_bypass_m"] for _, f in env_v], gf["C2_highpress_bypass_m"])
    c3_band = _band([f["C3_tampines_peak_m"] for _, f in env_v], gf["C3_tampines_peak_m"])
    exp_band = _band([f["A_expansion_cohort_savings_m"] for _, f in env_v], gf["A_expansion_cohort_savings_m"])
    pilot_band = _band([f["A_pilot_cohort_savings_m"] for _, f in env_v], gf["A_pilot_cohort_savings_m"])
    port_band = _band([f["A_portfolio_net_savings_m"] for _, f in env_v], gf["A_portfolio_net_savings_m"])

    # +/-5% independent component forcing perturbations (verify exact 7-estate rollout call)
    g_ans = _tier_list(gv)
    pert_rows = []
    for name, idx in [("S1_commodity_iv", 1), ("S2_bypass_cop", 2), ("S3_coincident_peak", 3)]:
        for delta in (-0.05, 0.05):
            mult = 1.0 + delta
            p1 = {e: c1_g[e] * mult for e in C.ESTATES} if idx == 1 else c1_g
            p2 = {e: c2_g[e] * mult for e in C.ESTATES} if idx == 2 else c2_g
            p3 = {e: c3_g[e] * mult for e in C.ESTATES} if idx == 3 else c3_g
            vp, fp = C.assemble(p1, p2, p3)
            ans_p = _tier_list(vp)
            pert_rows.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": ans_p == g_ans,
                "answer": ans_p,
                "portfolio_net_savings_m": round(fp["A_portfolio_net_savings_m"], 2),
            })

    estate_rows = []
    for e in sorted(C.ESTATES, key=lambda x: -gv[x]):
        tier = AN.tier_label(gv[e])
        estate_rows.append({
            "estate_id": e,
            "estate_name": PK.ESTATE_META[e][1],
            "planning_region": PK.ESTATE_META[e][2],
            "tenants_2027": sched[e]["n_tenants_2027"],
            "commodity_savings_sgd_m": round(c1_g[e], 2),
            "bypass_penalty_sgd_m": round(c2_g[e], 2),
            "peak_demand_savings_sgd_m": round(c3_g[e], 2),
            "net_utility_savings_sgd_m": round(gv[e], 2),
            "band_low_sgd_m": estate_bands[e][0],
            "band_high_sgd_m": estate_bands[e][1],
            "rollout_decision": tier,
            "direct_sgd_m": round(res["direct"]["vals"][e], 2),
            "rigorous_sgd_m": round(res["rigorous"]["vals"][e], 2),
            "generous_sgd_m": round(res["generous"]["vals"][e], 2),
            "cutoff_sgd_m": round(res["cutoff"]["vals"][e], 2),
        })

    exp_e = [r["estate_id"] for r in estate_rows if r["rollout_decision"].startswith("Full Estate")]
    pil_e = [r["estate_id"] for r in estate_rows if r["rollout_decision"].startswith("Targeted")]
    hld_e = [r["estate_id"] for r in estate_rows if r["rollout_decision"].startswith("Hold")]

    routes_out = {}
    for rname, robj in [
        ("golden", res["gold"]), ("S1_lost", lat["S1"]), ("S2_lost", lat["S2"]), ("S3_lost", lat["S3"]),
        ("S1_S2_lost", lat["S1+S2"]), ("S1_S3_lost", lat["S1+S3"]), ("S2_S3_lost", lat["S2+S3"]),
        ("reflex", lat["S1+S2+S3"]), ("direct", res["direct"]), ("rigorous", res["rigorous"]),
        ("generous", res["generous"]), ("over_all", res["over_all"]),
        ("hedge", res["hedge"]), ("cutoff", res["cutoff"]),
        ("over_S1", res["over"]["S1"]), ("over_S2", res["over"]["S2"]), ("over_S3", res["over"]["S3"]),
        ("ofs_S1", res["ofs"]["S1"]), ("ofs_S2", res["ofs"]["S2"]), ("ofs_S3", res["ofs"]["S3"]),
    ]:
        rv, rf = robj["vals"], robj["figs"]
        routes_out[rname] = {
            "tier_call": _tier_list(rv),
            "members": {e: round(rv[e], 2) for e in C.ESTATES},
            "c1": round(rf["C1_jurong_commodity_m"], 2),
            "c2": round(rf["C2_highpress_bypass_m"], 2),
            "c3": round(rf["C3_tampines_peak_m"], 2),
            "expansion_total": round(rf["A_expansion_cohort_savings_m"], 2),
            "pilot_total": round(rf["A_pilot_cohort_savings_m"], 2),
            "portfolio_total": round(rf["A_portfolio_net_savings_m"], 2),
        }

    variants_out = [
        {
            "name": vn,
            "answer": _tier_list(vv),
            "members": {e: round(vv[e], 2) for e in C.ESTATES},
            "c1": round(vf["C1_jurong_commodity_m"], 2),
            "c2": round(vf["C2_highpress_bypass_m"], 2),
            "c3": round(vf["C3_tampines_peak_m"], 2),
            "expansion_total": round(vf["A_expansion_cohort_savings_m"], 2),
            "pilot_total": round(vf["A_pilot_cohort_savings_m"], 2),
            "portfolio_total": round(vf["A_portfolio_net_savings_m"], 2),
        }
        for vn, vv, vf in variants
    ]

    min_margin = min(min(abs(r["net_utility_savings_sgd_m"] - ln) for ln in C.TIER_LINES) for r in estate_rows)
    s1p = res["s1_p"]
    s2p = res["s2_p"]
    s3p = res["s3_p"]
    writeup_metrics = {
        "min_boundary_margin": round(float(min_margin), 2),
        "min_estate_compliance_pct": 50.0,
        "variant_count": len(variants_out),
        "perturbation_count": len(pert_rows),
        "perturbation_pct": 5,
        "expansion_count": len(exp_e),
        "pilot_count": len(pil_e),
        "hold_count": len(hld_e),
        "total_estates": len(C.ESTATES),
        "tier_exp_min": float(C.TIER_LINES[1]),
        "tier_pilot_min": float(C.TIER_LINES[0]),
        "tariff_rt_hr": float(C.TARIFF_RT_HR_SGD),
        "tariff_plant_kwh": float(C.TARIFF_PLANT_KWH_SGD),
        "tariff_peak_kw_mo": float(C.TARIFF_PEAK_KW_MO_SGD),
        "months_per_year": 12,
        "weeks_per_year": 52,
        "kwh_per_mwh": 1000,
        "cycle_days": 14,
        "peak_window_hr": int(C.EMA_PEAK_WINDOW_HR),
        "dp_hi_cut": 2.8,
        "jurong_fs_pct": round(100.0 * s1p["JURONG-W"]["fs"], 1),
        "jurong_frac_red_pct": round(100.0 * s1p["JURONG-W"]["frac_red"], 1),
        "jurong_f_first": round(s1p["JURONG-W"]["f_first"], 1),
        "f1_rig_ratio": round(fal["rigorous"]["f1_pp"] / fal["golden"]["f1_pp"], 1),
        "f2_rig_ratio": round(fal["rigorous"]["f2_cop"] / fal["golden"]["f2_cop"], 1),
        "f3_rig_ratio": round(fal["rigorous"]["f3_kwh"] / fal["golden"]["f3_kwh"], 1),
    }

    estate_val_map = {r["estate_id"]: r["net_utility_savings_sgd_m"] for r in estate_rows}
    r7_subtotals = {
        "expansion_cohort_savings_m": round(gf["A_expansion_cohort_savings_m"], 2),
        "pilot_cohort_savings_m": round(gf["A_pilot_cohort_savings_m"], 2),
        "portfolio_net_savings_m": round(gf["A_portfolio_net_savings_m"], 2),
    }

    fig = {
        "task": "ag_task6",
        "architecture": "v1",
        "as_of": PK.AS_OF,
        "seed": C.SEED,
        "organisation": PK.ORG,
        "tier_lines": list(C.TIER_LINES),
        "estates": list(C.ESTATES),
        "writeup_metrics": writeup_metrics,
        "r1_meter_rows": res["data"]["pack_stats"]["meter_rows"],
        "r5_fal_composite": 1.0,
        "r7_portfolio_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "estate_savings_2027": estate_val_map,
        "estate_bands": estate_bands,
        "c1_jurong_commodity_m": round(gf["C1_jurong_commodity_m"], 2),
        "c2_highpress_bypass_m": round(gf["C2_highpress_bypass_m"], 2),
        "c3_tampines_peak_m": round(gf["C3_tampines_peak_m"], 2),
        "expansion_cohort_savings_m": round(gf["A_expansion_cohort_savings_m"], 2),
        "pilot_cohort_savings_m": round(gf["A_pilot_cohort_savings_m"], 2),
        "portfolio_net_savings_m": round(gf["A_portfolio_net_savings_m"], 2),
        "c1_band": c1_band,
        "c2_band": c2_band,
        "c3_band": c3_band,
        "expansion_band": exp_band,
        "pilot_band": pilot_band,
        "portfolio_band": port_band,
        "tier_call": g_ans,
        "tier_groups": {"expansion": exp_e, "pilot": pil_e, "hold": hld_e},
        "estate_rows": estate_rows,
        "s1_params": s1p,
        "s2_params": s2p,
        "s3_params": s3p,
        "pack_stats": res["data"]["pack_stats"],
        "falsification": fal,
        "routes": routes_out,
        "variants": variants_out,
        "forcing": pert_rows,
    }

    def _r7(robj):
        rf = robj["figs"]
        return {
            "expansion_cohort_savings_m": round(rf["A_expansion_cohort_savings_m"], 2),
            "pilot_cohort_savings_m": round(rf["A_pilot_cohort_savings_m"], 2),
            "portfolio_net_savings_m": round(rf["A_portfolio_net_savings_m"], 2),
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
                "name": "Conformed 2025-2026 SIPA six-table chilled-water, chiller-plant, lottery, bypass, subbill, and tariff mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_meter_rows",
                "depends": [],
                "golden": res["data"]["pack_stats"]["meter_rows"],
                "exact": True,
                "passes": {
                    "quick": res["data"]["pack_stats"]["meter_rows"] - res["data"]["pack_stats"]["legacy_meter_rows"],
                    "careful": res["data"]["pack_stats"]["meter_rows"],
                    "thorough": res["data"]["pack_stats"]["meter_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Jurong West Causal 2027 Chilled-Water Commodity Savings (C1)",
                "graded_as": "Component 1",
                "figure": "c1_jurong_commodity_m",
                "depends": ["R1"],
                "precedent": ["L22", "N03", "N13"],
                "golden": fig["c1_jurong_commodity_m"],
                "band": c1_band,
                "partly": [round(c1_band[0] - 0.8, 2), round(c1_band[1] + 0.8, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c1"],
                    "careful": routes_out["rigorous"]["c1"],
                    "thorough": fig["c1_jurong_commodity_m"],
                },
            },
            {
                "id": "R3",
                "name": "High-Pressure Legacy vs Tuas South Bypass Plant Energy Penalty Spread (C2)",
                "graded_as": "Component 2",
                "figure": "c2_highpress_bypass_m",
                "depends": ["R1"],
                "precedent": ["L46", "N18", "N03"],
                "golden": fig["c2_highpress_bypass_m"],
                "band": c2_band,
                "partly": [round(c2_band[0] - 0.8, 2), round(c2_band[1] + 0.8, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c2"],
                    "careful": routes_out["rigorous"]["c2"],
                    "thorough": fig["c2_highpress_bypass_m"],
                },
            },
            {
                "id": "R4",
                "name": "Tampines Wafer Coincident-Peak Electricity Demand Savings (C3)",
                "graded_as": "Component 3",
                "figure": "c3_tampines_peak_m",
                "depends": ["R1"],
                "precedent": ["L09", "N32", "L44"],
                "golden": fig["c3_tampines_peak_m"],
                "band": c3_band,
                "partly": [round(c3_band[0] - 0.6, 2), round(c3_band[1] + 0.6, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c3"],
                    "careful": routes_out["rigorous"]["c3"],
                    "thorough": fig["c3_tampines_peak_m"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit 2026 Falsification Composite Ratio (F1-F3)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L28"],
                "golden": 1.0,
                "band": [0.0, 1.8],
                "partly": [1.8, 3.0],
                "passes": {
                    "quick": round(fal["direct"]["composite"], 2),
                    "careful": round(fal["rigorous"]["composite"], 2),
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "Seven-Estate True 2027 Annual Net Utility Savings (SGD M/yr)",
                "graded_as": "Ask 1",
                "figure": "estate_savings_2027",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": estate_val_map,
                "bands": estate_bands,
                "passes": {
                    "quick": routes_out["direct"]["members"],
                    "careful": routes_out["rigorous"]["members"],
                    "thorough": estate_val_map,
                },
            },
            {
                "id": "R7",
                "name": "Expansion, Pilot, and Portfolio 2027 Net Utility Savings Totals (SGD M/yr)",
                "graded_as": "Ask 2",
                "figure": "r7_portfolio_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "expansion_cohort_savings_m": exp_band,
                    "pilot_cohort_savings_m": pilot_band,
                    "portfolio_net_savings_m": port_band,
                },
                "passes": {
                    "quick": _r7(res["direct"]),
                    "careful": _r7(res["rigorous"]),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "2027 Singapore Industrial Estate Rollout Tier Decisions",
                "graded_as": "Recommendation",
                "figure": "r8_tier_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {
                    "quick": _tier_list(res["direct"]["vals"]),
                    "careful": _tier_list(res["rigorous"]["vals"]),
                    "thorough": g_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Grant-lottery wave Z suffers estate-heterogeneous two-sided noncompliance and positive endogenous self-selection into D, requiring estate-specific 2SLS Wald IV on pre-post differenced tenant chilled-water meters.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Full-estate valve penetration pushes narrow-bore legacy loops above bypass-valve cracking pressure and degrades central chiller plant COP, requiring nonlinear pressure-bypass replay rather than zero or flat losses.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Backup-DX electric subbills run on staggered 14-day cycles asynchronous with calendar chilled-water weeks, requiring exact date-aligned cross-meter peak kW regression net of backup-DX offset.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_ans, "golden": True},
            {"name": "S1 lost alone", "answer": _tier_list(lat["S1"]["vals"])},
            {"name": "S2 lost alone", "answer": _tier_list(lat["S2"]["vals"])},
            {"name": "S3 lost alone", "answer": _tier_list(lat["S3"]["vals"])},
            {"name": "S1+S2 lost", "answer": _tier_list(lat["S1+S2"]["vals"])},
            {"name": "S1+S3 lost", "answer": _tier_list(lat["S1+S3"]["vals"])},
            {"name": "S2+S3 lost", "answer": _tier_list(lat["S2+S3"]["vals"])},
            {"name": "reflex route", "answer": _tier_list(lat["S1+S2+S3"]["vals"])},
            {"name": "direct route", "answer": _tier_list(res["direct"]["vals"])},
            {"name": "rigorous standard route", "answer": _tier_list(res["rigorous"]["vals"])},
            {"name": "run_generous", "answer": _tier_list(res["generous"]["vals"])},
            {"name": "run_hedge", "answer": _tier_list(res["hedge"]["vals"])},
            {"name": "run_cutoff", "answer": _tier_list(res["cutoff"]["vals"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [{"name": v["name"], "answer": v["answer"]} for v in variants_out],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _tier_list(lat["S1"]["vals"])},
                {"name": "S2 lost alone", "answer": _tier_list(lat["S2"]["vals"])},
                {"name": "S3 lost alone", "answer": _tier_list(lat["S3"]["vals"])},
                {"name": "reflex route", "answer": _tier_list(lat["S1+S2+S3"]["vals"])},
                {"name": "direct route", "answer": _tier_list(res["direct"]["vals"])},
                {"name": "rigorous standard route", "answer": _tier_list(res["rigorous"]["vals"])},
                {"name": "run_generous", "answer": _tier_list(res["generous"]["vals"])},
                {"name": "run_hedge", "answer": _tier_list(res["hedge"]["vals"])},
                {"name": "run_cutoff", "answer": _tier_list(res["cutoff"]["vals"])},
            ],
            "perturbations": [{"input": r["input"], "answer": r["answer"]} for r in pert_rows],
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(lat["S1+S2+S3"]["vals"])},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Estate-specific two-sided noncompliance 2SLS Wald IV chilled-water commodity savings",
                    "kind": "stump",
                    "precedent": ["L22", "N03", "N13"],
                    "dropped": {"answer": _tier_list(lat["S1"]["vals"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S2+S3"]["vals"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Nonlinear bypass-valve cracking pressure and central chiller plant COP replay",
                    "kind": "stump",
                    "precedent": ["L46", "N18", "N03"],
                    "dropped": {"answer": _tier_list(lat["S2"]["vals"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S3"]["vals"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Exact date-aligned asynchronous cross-meter coincident-peak kW covariance",
                    "kind": "stump",
                    "precedent": ["L09", "N32", "L44"],
                    "dropped": {"answer": _tier_list(lat["S3"]["vals"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S2"]["vals"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "name": "Six-table SIPA utility, plant, lottery, bypass, subbill, and tariff conformance",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return res, fig, E
