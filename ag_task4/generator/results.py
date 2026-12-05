"""Compute figures.json and effort.json strictly from ag_task4/target/ via analysis.py."""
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
    return [f"{r}: {AN.tier_label(vals[r])}" for r in sorted(C.CORRIDORS)]


def run(target_dir):
    res = AN.run_from_pack(target_dir)
    gv, gf = res["gold"]["vals"], res["gold"]["figs"]
    g_g, e_g, m_g = res["g_g"], res["e_g"], res["m_g"]
    variants = res["named_variants"]
    env_v = res["env_variants"]
    lat = res["lattice_asm"]
    fal = res["falsification"]

    corr_bands = {
        r: _band([v[r] for v, _ in env_v], gv[r])
        for r in C.CORRIDORS
    }
    c1_band = _band([f["C1_cycle_deficit_value"] for _, f in env_v], gf["C1_cycle_deficit_value"])
    c2_band = _band([f["C2_slippage_adjusted_elec"] for _, f in env_v], gf["C2_slippage_adjusted_elec"])
    c3_band = _band([f["C3_all_channel_mode_value"] for _, f in env_v], gf["C3_all_channel_mode_value"])
    tier2_capex_band = _band([f["A_tier2_capex_sek_m"] for _, f in env_v], gf["A_tier2_capex_sek_m"])
    full_val_band = _band([f["A_full_conv_value_m"] for _, f in env_v], gf["A_full_conv_value_m"])
    total_val_band = _band([f["A_total_network_value_m"] for _, f in env_v], gf["A_total_network_value_m"])

    # +/-10% independent parameter forcing perturbations (all 6 preserve exact 7-corridor tier call)
    g_ans = _tier_list(gv)
    pert_rows = []
    for name, idx in [("S1_battery_cycle", 1), ("S2_substation_slip", 2), ("S3_fare_mode_shift", 3)]:
        for delta in (-0.10, 0.10):
            mult = 1.0 + delta
            gp = {r: g_g[r] * mult for r in C.CORRIDORS} if idx == 1 else g_g
            ep = {r: e_g[r] * mult for r in C.CORRIDORS} if idx == 2 else e_g
            mp = {r: m_g[r] * mult for r in C.CORRIDORS} if idx == 3 else m_g
            vp, fp = C.combine_eval(gp, ep, mp)
            ans_p = _tier_list(vp)
            pert_rows.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": ans_p == g_ans,
                "answer": ans_p,
                "total_network_value_m": round(fp["A_total_network_value_m"], 2),
            })

    funded_sum = sum(gv[r] for r in C.CORRIDORS if gv[r] >= C.TIER_LINES[0])
    corr_rows = []
    for r in sorted(C.CORRIDORS, key=lambda x: -gv[x]):
        tier = AN.tier_label(gv[r])
        alloc = C.BUDGET_SEK_M * (gv[r] / funded_sum) if gv[r] >= C.TIER_LINES[0] else 0.0
        share_pct = 100.0 * (alloc / C.BUDGET_SEK_M)
        corr_rows.append({
            "corridor_id": r,
            "corridor_name": PK.CORR_META[r][1],
            "depot_zone": PK.CORR_META[r][2],
            "battery_relief_sek_m": round(g_g[r], 2),
            "substation_elec_sek_m": round(e_g[r], 2),
            "fare_mode_shift_sek_m": round(m_g[r], 2),
            "total_relief_value_sek_m": round(gv[r], 2),
            "band_low_sek_m": corr_bands[r][0],
            "band_high_sek_m": corr_bands[r][1],
            "funding_tier": tier,
            "capex_allocation_sek_m": round(alloc, 2),
            "budget_share_pct": round(share_pct, 1),
            "direct_value_sek_m": round(res["direct"]["vals"][r], 2),
            "rigorous_value_sek_m": round(res["rigorous"]["vals"][r], 2),
            "generous_value_sek_m": round(res["generous"]["vals"][r], 2),
            "cutoff_value_sek_m": round(res["cutoff"]["vals"][r], 2),
        })

    full_c = [r["corridor_id"] for r in corr_rows if r["funding_tier"].startswith("Full")]
    std_c = [r["corridor_id"] for r in corr_rows if r["funding_tier"].startswith("Standard")]
    def_c = [r["corridor_id"] for r in corr_rows if r["funding_tier"].startswith("Defer")]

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
            "members": {r: round(rv[r], 2) for r in C.CORRIDORS},
            "c1": round(rf["C1_cycle_deficit_value"], 2),
            "c2": round(rf["C2_slippage_adjusted_elec"], 2),
            "c3": round(rf["C3_all_channel_mode_value"], 2),
            "tier2_capex": round(rf["A_tier2_capex_sek_m"], 2),
            "full_conv_value": round(rf["A_full_conv_value_m"], 2),
            "total_value": round(rf["A_total_network_value_m"], 2),
        }

    variants_out = [
        {
            "name": vn,
            "answer": _tier_list(vv),
            "members": {r: round(vv[r], 2) for r in C.CORRIDORS},
            "c1": round(vf["C1_cycle_deficit_value"], 2),
            "c2": round(vf["C2_slippage_adjusted_elec"], 2),
            "c3": round(vf["C3_all_channel_mode_value"], 2),
            "tier2_capex": round(vf["A_tier2_capex_sek_m"], 2),
            "total_value": round(vf["A_total_network_value_m"], 2),
        }
        for vn, vv, vf in variants
    ]

    min_margin = min(min(abs(r["total_relief_value_sek_m"] - ln) for ln in C.TIER_LINES) for r in corr_rows)
    std_capex = C.BUDGET_SEK_M - gf["A_tier2_capex_sek_m"]
    writeup_metrics = {
        "min_boundary_margin": round(float(min_margin), 2),
        "variant_count": len(variants_out),
        "perturbation_count": len(pert_rows),
        "perturbation_pct": 10,
        "budget_sek_m": int(round(C.BUDGET_SEK_M)),
        "std_upgrade_capex_sek_m": round(float(std_capex), 2),
        "full_count": len(full_c),
        "std_count": len(std_c),
        "defer_count": len(def_c),
        "total_corridors": len(C.CORRIDORS),
        "tier_full_min": float(C.TIER_LINES[1]),
        "tier_std_min": float(C.TIER_LINES[0]),
        "winter_temp_c": float(C.S1_TEMP_2027),
        "soc_dep_pct": float(C.S1_SOC_DEP),
        "buffer_pp": 30.0,
        "rollout_disc_pct": 25.0,
        "months_per_year": 12,
        "weeks_per_year": 52,
        "meters_divisor": 1000,
        "phi_min": 0.05,
        "phi_max": 0.88,
        "f1_phi_cut": 0.72,
        "f1_temp_cut": 4.0,
        "f2_trench_pctl": 70,
        "f1_rig_ratio": round(fal["rigorous"]["f1_pp"] / fal["golden"]["f1_pp"], 1),
        "f2_rig_ratio": round(fal["rigorous"]["f2_mo"] / fal["golden"]["f2_mo"], 1),
        "f3_rig_ratio": round(fal["rigorous"]["f3_dlogq"] / fal["golden"]["f3_dlogq"], 1),
    }

    corr_val_map = {r["corridor_id"]: r["total_relief_value_sek_m"] for r in corr_rows}
    r7_subtotals = {
        "tier2_capex_sek_m": round(gf["A_tier2_capex_sek_m"], 2),
        "full_conv_value_m": round(gf["A_full_conv_value_m"], 2),
        "total_network_value_m": round(gf["A_total_network_value_m"], 2),
    }

    fig = {
        "task": "ag_task4",
        "architecture": "v1",
        "as_of": PK.AS_OF,
        "seed": C.SEED,
        "organisation": PK.ORG,
        "tier_lines": list(C.TIER_LINES),
        "corridors": list(C.CORRIDORS),
        "writeup_metrics": writeup_metrics,
        "r1_telemetry_polls": res["data"]["pack_stats"]["telemetry_polls"],
        "r5_fal_composite": 1.0,
        "r7_network_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "corridor_values_2027": corr_val_map,
        "corridor_bands": corr_bands,
        "c1_cycle_deficit_value": round(gf["C1_cycle_deficit_value"], 2),
        "c2_slippage_adjusted_elec": round(gf["C2_slippage_adjusted_elec"], 2),
        "c3_all_channel_mode_value": round(gf["C3_all_channel_mode_value"], 2),
        "tier2_capex_sek_m": round(gf["A_tier2_capex_sek_m"], 2),
        "full_conv_value_m": round(gf["A_full_conv_value_m"], 2),
        "total_network_value_m": round(gf["A_total_network_value_m"], 2),
        "c1_band": c1_band,
        "c2_band": c2_band,
        "c3_band": c3_band,
        "tier2_capex_band": tier2_capex_band,
        "full_val_band": full_val_band,
        "total_val_band": total_val_band,
        "tier_call": g_ans,
        "tier_groups": {"full": full_c, "standard": std_c, "defer": def_c},
        "corridor_rows": corr_rows,
        "s1_params": res["s1_par"],
        "s2_params": res["s2_par"],
        "s3_params": res["s3_par"],
        "pack_stats": res["data"]["pack_stats"],
        "falsification": {
            k: {mk: round(float(mv), 5 if mk == "f3_dlogq" else 3) for mk, mv in v.items()}
            for k, v in fal.items()
        },
        "routes": routes_out,
        "variants": variants_out,
        "forcing": pert_rows,
    }

    def _r7(robj):
        rf = robj["figs"]
        return {
            "tier2_capex_sek_m": round(rf["A_tier2_capex_sek_m"], 2),
            "full_conv_value_m": round(rf["A_full_conv_value_m"], 2),
            "total_network_value_m": round(rf["A_total_network_value_m"], 2),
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
                "name": "Conformed 2026 Gothenburg telemetry, 2021-2026 works, and daily fare clearing registers",
                "graded_as": "Step-by-Step",
                "figure": "r1_telemetry_polls",
                "depends": [],
                "golden": res["data"]["pack_stats"]["telemetry_polls"],
                "exact": True,
                "passes": {
                    "quick": res["data"]["pack_stats"]["telemetry_polls"] - res["data"]["pack_stats"]["telemetry_legacy_rows"],
                    "careful": res["data"]["pack_stats"]["telemetry_polls"],
                    "thorough": res["data"]["pack_stats"]["telemetry_polls"],
                },
            },
            {
                "id": "R2",
                "name": "Network End-of-Cycle Winter Battery Deficit Relief Value (C1)",
                "graded_as": "Component 1",
                "figure": "c1_cycle_deficit_value",
                "depends": ["R1"],
                "precedent": ["L22", "N03", "N13"],
                "golden": fig["c1_cycle_deficit_value"],
                "band": c1_band,
                "partly": [round(c1_band[0] - 4.0, 2), round(c1_band[1] + 4.0, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c1"],
                    "careful": routes_out["rigorous"]["c1"],
                    "thorough": fig["c1_cycle_deficit_value"],
                },
            },
            {
                "id": "R3",
                "name": "Network Slippage-Adjusted 2027 Depot Electrification Value (C2)",
                "graded_as": "Component 2",
                "figure": "c2_slippage_adjusted_elec",
                "depends": ["R1"],
                "precedent": ["L46", "N03", "N18"],
                "golden": fig["c2_slippage_adjusted_elec"],
                "band": c2_band,
                "partly": [round(c2_band[0] - 3.0, 2), round(c2_band[1] + 3.0, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c2"],
                    "careful": routes_out["rigorous"]["c2"],
                    "thorough": fig["c2_slippage_adjusted_elec"],
                },
            },
            {
                "id": "R4",
                "name": "Network All-Channel 2027 Fare-Integration Mode-Shift Value (C3)",
                "graded_as": "Component 3",
                "figure": "c3_all_channel_mode_value",
                "depends": ["R1"],
                "precedent": ["L09", "N32", "L44"],
                "golden": fig["c3_all_channel_mode_value"],
                "band": c3_band,
                "partly": [round(c3_band[0] - 4.0, 2), round(c3_band[1] + 4.0, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c3"],
                    "careful": routes_out["rigorous"]["c3"],
                    "thorough": fig["c3_all_channel_mode_value"],
                },
            },
            {
                "id": "R5",
                "name": "Native-Unit Historical Falsification Composite Ratio (F1-F3)",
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
                "name": "Corridor 2027 Annualized Electrification Relief Values (7 Corridors)",
                "graded_as": "Ask 1",
                "figure": "corridor_values_2027",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": corr_val_map,
                "bands": corr_bands,
                "passes": {
                    "quick": routes_out["direct"]["members"],
                    "careful": routes_out["rigorous"]["members"],
                    "thorough": corr_val_map,
                },
            },
            {
                "id": "R7",
                "name": "Proportional SEK 420.0M Capital Envelope Allocation & Full-Conversion Cohort Totals",
                "graded_as": "Ask 2",
                "figure": "r7_network_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "tier2_capex_sek_m": tier2_capex_band,
                    "full_conv_value_m": full_val_band,
                    "total_network_value_m": total_val_band,
                },
                "passes": {
                    "quick": _r7(res["direct"]),
                    "careful": _r7(res["rigorous"]),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "2027 Corridor Funding Tier Designations",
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
                "sentence": "Clock-hour fleet telemetry polls sample buses mid-cycle before convex uphill winter discharge peaks, requiring cycle-phase trajectory reconstruction to phi=1.0 at -6 C.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Municipal substation commissioning slips systematically with trenching distance, heritage permits, voltage tier, and queue depth under right-censoring of ongoing 2026 works.",
                "rescues": ["R3"],
            },
            {
                "sentence": "The 2026 transfer-fare pilot discounted SMART_CARD readers only, requiring SMART_CARD pilot lift to be bridged to MOBILE_APP and EMPLOYER_PASS via 2024-2025 regional tariff elasticity multipliers.",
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
                    "name": "End-of-cycle winter battery discharge reconstruction to phi=1.0 at -6 C",
                    "kind": "stump",
                    "precedent": ["L22", "N03", "N13"],
                    "dropped": {"answer": _tier_list(lat["S1"]["vals"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S2+S3"]["vals"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Right-censored covariate AFT substation commissioning slippage",
                    "kind": "stump",
                    "precedent": ["L46", "N03", "N18"],
                    "dropped": {"answer": _tier_list(lat["S2"]["vals"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S3"]["vals"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Single-reader SMART_CARD pilot bridged via historical channel tariff elasticities",
                    "kind": "stump",
                    "precedent": ["L09", "N32", "L44"],
                    "dropped": {"answer": _tier_list(lat["S3"]["vals"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S2"]["vals"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "name": "Fleet telemetry, municipal works, and fare clearing Layer 1 conformance",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return res, fig, E
