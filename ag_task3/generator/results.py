"""Compute figures.json and effort.json strictly from ag_task3/target/ via analysis.py."""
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


def _tier_list(asm):
    return [f"{c}: {AN.tier_label(asm['members'][c])}" for c in sorted(C.CATCHMENTS)]


def run(target_dir):
    res = AN.run_from_pack(target_dir)
    g = res["gold_asm"]
    m_g, w_g, u_g = res["m_g"], res["w_g"], res["u_g"]
    variants = res["named_variants"]
    env_v = res["env_variants"]
    lat = res["lattice_asm"]
    fal = res["falsification"]

    catch_bands = {
        c: _band([v["members"][c] for v in env_v], g["members"][c])
        for c in C.CATCHMENTS
    }
    c1_band = _band([v["C1_clinical_incidence"] for v in env_v], g["C1_clinical_incidence"])
    c2_band = _band([v["C2_wastewater_incidence"] for v in env_v], g["C2_wastewater_incidence"])
    c3_band = _band([v["C3_serology_incidence"] for v in env_v], g["C3_serology_incidence"])
    reg_band = _band([v["A_regional_mean_incidence"] for v in env_v], g["A_regional_mean_incidence"])
    alert_band = _band([v["A_alert_mean_incidence"] for v in env_v], g["A_alert_mean_incidence"])
    alert_cases_band = _band([v["A_alert_weekly_cases"] for v in env_v], g["A_alert_weekly_cases"], ndig=1)
    cases_band = _band([v["A_weekly_community_cases"] for v in env_v], g["A_weekly_community_cases"], ndig=1)

    # +/-15% independent parameter forcing perturbations (all hold exact 7-catchment tier call)
    g_ans = _tier_list(g)
    pert_rows = []
    for name, idx in [("S1_clinical", 1), ("S2_wastewater", 2), ("S3_serology", 3)]:
        for delta in (-0.15, 0.15):
            mult = 1.0 + delta
            mp = {c: m_g[c] * mult for c in C.CATCHMENTS} if idx == 1 else m_g
            wp = {c: w_g[c] * mult for c in C.CATCHMENTS} if idx == 2 else w_g
            up = {c: u_g[c] * mult for c in C.CATCHMENTS} if idx == 3 else u_g
            ap = C.assemble(mp, wp, up)
            ans_p = _tier_list(ap)
            pert_rows.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": ans_p == g_ans,
                "answer": ans_p,
                "regional_mean": round(ap["A_regional_mean_incidence"], 2),
            })

    catch_rows = []
    for c in sorted(C.CATCHMENTS, key=lambda x: -g["members"][x]):
        cm = round(m_g[c], 2)
        cw = round(w_g[c], 2)
        cu = round(u_g[c], 2)
        tot = round(g["members"][c], 2)
        catch_rows.append({
            "catchment_id": c,
            "catchment_name": PK.CATCH_META[c][1],
            "pop_k": float(C.POP_K[c]),
            "pop_weight": round(C.POP_W[c], 6),
            "serology_lab": PK.CATCH_META[c][3],
            "wastewater_plant": PK.CATCH_META[c][2],
            "clinical_incidence_2027": cm,
            "wastewater_incidence_2027": cw,
            "serology_incidence_2027": cu,
            "total_incidence_2027": tot,
            "weekly_cases_2027": round(g["members"][c] * (C.POP_K[c] / 100.0), 1),
            "band_low": catch_bands[c][0],
            "band_high": catch_bands[c][1],
            "intervention_tier": AN.tier_label(g["members"][c]),
            "direct_incidence": round(res["direct_asm"]["members"][c], 2),
            "rigorous_incidence": round(res["rigorous_asm"]["members"][c], 2),
            "generous_incidence": round(res["generous_asm"]["members"][c], 2),
            "over_all_incidence": round(res["over_all_asm"]["members"][c], 2),
            "cutoff_incidence": round(res["cutoff_asm"]["members"][c], 2),
            "hedge_incidence": round(res["hedge_asm"]["members"][c], 2),
        })

    alert_c = [r["catchment_id"] for r in catch_rows if r["intervention_tier"] == "Outbreak Alert"]
    watch_c = [r["catchment_id"] for r in catch_rows if r["intervention_tier"] == "Elevated Watch"]
    base_c = [r["catchment_id"] for r in catch_rows if r["intervention_tier"] == "Baseline"]

    routes_out = {}
    for rname, rasm in [
        ("golden", g), ("S1_lost", lat["S1"]), ("S2_lost", lat["S2"]), ("S3_lost", lat["S3"]),
        ("S1_S2_lost", lat["S1+S2"]), ("S1_S3_lost", lat["S1+S3"]), ("S2_S3_lost", lat["S2+S3"]),
        ("reflex", lat["S1+S2+S3"]), ("direct", res["direct_asm"]), ("rigorous", res["rigorous_asm"]),
        ("generous", res["generous_asm"]), ("over_all", res["over_all_asm"]),
        ("hedge", res["hedge_asm"]), ("cutoff", res["cutoff_asm"]),
        ("over_S1", res["over"]["S1"]), ("over_S2", res["over"]["S2"]), ("over_S3", res["over"]["S3"]),
        ("ofs_S1", res["ofs"]["S1"]), ("ofs_S2", res["ofs"]["S2"]), ("ofs_S3", res["ofs"]["S3"]),
    ]:
        routes_out[rname] = {
            "tier_call": _tier_list(rasm),
            "members": {c: round(rasm["members"][c], 2) for c in C.CATCHMENTS},
            "c1": round(rasm["C1_clinical_incidence"], 2),
            "c2": round(rasm["C2_wastewater_incidence"], 2),
            "c3": round(rasm["C3_serology_incidence"], 2),
            "regional_mean": round(rasm["A_regional_mean_incidence"], 2),
            "alert_mean": round(rasm["A_alert_mean_incidence"], 2),
            "alert_weekly_cases": round(rasm["A_alert_weekly_cases"], 1),
            "weekly_cases": round(rasm["A_weekly_community_cases"], 1),
        }

    variants_out = [
        {
            "name": vn,
            "answer": _tier_list(va),
            "members": {c: round(va["members"][c], 2) for c in C.CATCHMENTS},
            "c1": round(va["C1_clinical_incidence"], 2),
            "c2": round(va["C2_wastewater_incidence"], 2),
            "c3": round(va["C3_serology_incidence"], 2),
            "regional_mean": round(va["A_regional_mean_incidence"], 2),
            "alert_weekly_cases": round(va["A_alert_weekly_cases"], 1),
            "weekly_cases": round(va["A_weekly_community_cases"], 1),
        }
        for vn, va in variants
    ]

    min_margin = min(min(abs(r["total_incidence_2027"] - ln) for ln in C.TIER_LINES) for r in catch_rows)
    writeup_metrics = {
        "min_boundary_margin": round(float(min_margin), 2),
        "variant_count": len(variants_out),
        "perturbation_count": len(pert_rows),
        "perturbation_pct": 15,
        "alert_count": len(alert_c),
        "watch_count": len(watch_c),
        "baseline_count": len(base_c),
        "total_catchments": len(C.CATCHMENTS),
        "season_days": int(C.N_DAYS),
        "peak_top_days": 14,
        "sero_cutoff_iu_ml": float(C.SERO_CUTOFF_REF),
        "unit_scale_divisor": 1000,
        "pop_rate_denom_k": 100,
        "tier_alert_min": float(C.TIER_LINES[1]),
        "tier_watch_min": float(C.TIER_LINES[0]),
        "f1_rig_ratio": round(fal["rigorous"]["f1_pp"] / fal["golden"]["f1_pp"], 1),
        "f2_rig_ratio": round(fal["rigorous"]["f2_pct"] / fal["golden"]["f2_pct"], 1),
        "f3_rig_ratio": round(fal["rigorous"]["f3_iu100"] / fal["golden"]["f3_iu100"], 1),
    }

    catch_inc_map = {r["catchment_id"]: r["total_incidence_2027"] for r in catch_rows}
    r7_subtotals = {
        "regional_mean_incidence": round(g["A_regional_mean_incidence"], 2),
        "alert_mean_incidence": round(g["A_alert_mean_incidence"], 2),
        "alert_weekly_cases": round(g["A_alert_weekly_cases"], 1),
        "weekly_community_cases": round(g["A_weekly_community_cases"], 1),
    }

    fig = {
        "task": "ag_task3",
        "architecture": "v1",
        "as_of": PK.AS_OF,
        "seed": C.SEED,
        "organisation": PK.ORG,
        "tier_lines": list(C.TIER_LINES),
        "catchments": list(C.CATCHMENTS),
        "writeup_metrics": writeup_metrics,
        "r1_final_swab_rows": res["data"]["pack_stats"]["final_swab_rows"],
        "r5_fal_composite": 1.0,
        "r7_regional_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "catchment_incidence_2027": catch_inc_map,
        "catchment_bands": catch_bands,
        "c1_clinical_incidence": round(g["C1_clinical_incidence"], 2),
        "c2_wastewater_incidence": round(g["C2_wastewater_incidence"], 2),
        "c3_serology_incidence": round(g["C3_serology_incidence"], 2),
        "regional_mean_incidence": round(g["A_regional_mean_incidence"], 2),
        "alert_mean_incidence": round(g["A_alert_mean_incidence"], 2),
        "alert_weekly_cases": round(g["A_alert_weekly_cases"], 1),
        "weekly_community_cases": round(g["A_weekly_community_cases"], 1),
        "c1_band": c1_band,
        "c2_band": c2_band,
        "c3_band": c3_band,
        "regional_band": reg_band,
        "alert_band": alert_band,
        "alert_cases_band": alert_cases_band,
        "cases_band": cases_band,
        "tier_call": g_ans,
        "tier_groups": {"alert": alert_c, "watch": watch_c, "baseline": base_c},
        "catchment_rows": catch_rows,
        "s1_params": res["s1_par"],
        "s2_params": res["s2_par"],
        "s3_params": res["s3_par"],
        "pack_stats": res["data"]["pack_stats"],
        "falsification": {
            k: {mk: round(float(mv), 3) for mk, mv in v.items()}
            for k, v in fal.items()
        },
        "routes": routes_out,
        "variants": variants_out,
        "forcing": pert_rows,
    }

    def _r7(asm):
        return {
            "regional_mean_incidence": round(asm["A_regional_mean_incidence"], 2),
            "alert_mean_incidence": round(asm["A_alert_mean_incidence"], 2),
            "weekly_community_cases": round(asm["A_weekly_community_cases"], 1),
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
                "name": "Conformed 2026 Otago-Southland clinical swab, tripartite, wastewater, and serology registers",
                "graded_as": "Step-by-Step",
                "figure": "r1_final_swab_rows",
                "depends": [],
                "golden": res["data"]["pack_stats"]["final_swab_rows"],
                "exact": True,
                "passes": {
                    "quick": res["data"]["pack_stats"]["final_swab_rows"] + res["data"]["pack_stats"]["interim_swab_rows"],
                    "careful": res["data"]["pack_stats"]["final_swab_rows"],
                    "thorough": res["data"]["pack_stats"]["final_swab_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Regional Population-Weighted Clinical Incidence (C1)",
                "graded_as": "Component 1",
                "figure": "c1_clinical_incidence",
                "depends": ["R1"],
                "precedent": ["L22", "L28", "N10"],
                "golden": fig["c1_clinical_incidence"],
                "band": c1_band,
                "partly": [round(c1_band[0] - 0.5, 2), round(c1_band[1] + 0.5, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c1"],
                    "careful": routes_out["rigorous"]["c1"],
                    "thorough": fig["c1_clinical_incidence"],
                },
            },
            {
                "id": "R3",
                "name": "Regional Population-Weighted Subclinical Wastewater Incidence (C2)",
                "graded_as": "Component 2",
                "figure": "c2_wastewater_incidence",
                "depends": ["R1"],
                "precedent": ["L08", "L22", "L38"],
                "golden": fig["c2_wastewater_incidence"],
                "band": c2_band,
                "partly": [round(c2_band[0] - 1.5, 2), round(c2_band[1] + 1.5, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c2"],
                    "careful": routes_out["rigorous"]["c2"],
                    "thorough": fig["c2_wastewater_incidence"],
                },
            },
            {
                "id": "R4",
                "name": "Regional Population-Weighted Unreported Serology Incidence (C3)",
                "graded_as": "Component 3",
                "figure": "c3_serology_incidence",
                "depends": ["R1"],
                "precedent": ["N33", "L09", "N02"],
                "golden": fig["c3_serology_incidence"],
                "band": c3_band,
                "partly": [round(c3_band[0] - 1.5, 2), round(c3_band[1] + 1.5, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c3"],
                    "careful": routes_out["rigorous"]["c3"],
                    "thorough": fig["c3_serology_incidence"],
                },
            },
            {
                "id": "R5",
                "name": "2026 Native-Unit Surveillance Falsification Composite Ratio (F1-F3)",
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
                "name": "Catchment Peak Winter 2027 True Incident Rates (7 Catchments)",
                "graded_as": "Ask 1",
                "figure": "catchment_incidence_2027",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": catch_inc_map,
                "bands": catch_bands,
                "passes": {
                    "quick": routes_out["direct"]["members"],
                    "careful": routes_out["rigorous"]["members"],
                    "thorough": catch_inc_map,
                },
            },
            {
                "id": "R7",
                "name": "Regional Network & Alert-Group Surveillance Totals",
                "graded_as": "Ask 2",
                "figure": "r7_regional_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "regional_mean_incidence": reg_band,
                    "alert_mean_incidence": alert_band,
                    "weekly_community_cases": cases_band,
                },
                "passes": {
                    "quick": _r7(res["direct_asm"]),
                    "careful": _r7(res["rigorous_asm"]),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "Winter 2027 Catchment Intervention Tier Designations",
                "graded_as": "Recommendation",
                "figure": "r8_tier_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {
                    "quick": _tier_list(res["direct_asm"]),
                    "careful": _tier_list(res["rigorous_asm"]),
                    "thorough": g_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Symptomatic clinic swabs come from three imperfect diagnostic platforms whose sensitivities and specificities are identified blindly from the tripartite paired swab panel.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Municipal wastewater RNA convolves an 11-day biological fecal shedding kernel under nonlinear storm-water inflow dilution (Q_obs/Q_dry)^gamma.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Regional DBS IgG serology laboratories drift in both additive offset and multiplicative slope relative to the national reference standard, requiring affine inter-lab transfer-aliquot calibration.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_ans, "golden": True},
            {"name": "S1 lost alone", "answer": _tier_list(lat["S1"])},
            {"name": "S2 lost alone", "answer": _tier_list(lat["S2"])},
            {"name": "S3 lost alone", "answer": _tier_list(lat["S3"])},
            {"name": "S1+S2 lost", "answer": _tier_list(lat["S1+S2"])},
            {"name": "S1+S3 lost", "answer": _tier_list(lat["S1+S3"])},
            {"name": "S2+S3 lost", "answer": _tier_list(lat["S2+S3"])},
            {"name": "reflex route", "answer": _tier_list(lat["S1+S2+S3"])},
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
                    "name": "Blind Hui-Walter tripartite swab EM and platform-aware catchment inversion",
                    "kind": "stump",
                    "precedent": ["L22", "L28", "N10"],
                    "dropped": {"answer": _tier_list(lat["S1"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S2+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Nonlinear storm-water inflow dilution and 11-day biological shedding deconvolution",
                    "kind": "stump",
                    "precedent": ["L08", "L22", "L38"],
                    "dropped": {"answer": _tier_list(lat["S2"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S3"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Per-laboratory affine inter-lab transfer-aliquot DBS IgG calibration",
                    "kind": "stump",
                    "precedent": ["N33", "L09", "N02"],
                    "dropped": {"answer": _tier_list(lat["S3"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S2"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "name": "Surveillance Layer 1 cleaning (legacy DHB codes, INTERIM filtering, copies/L unit fix)",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return res, fig, E
