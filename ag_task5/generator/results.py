"""Compute figures.json and effort.json strictly from ag_task5/target/ via analysis.py."""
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
    return [f"{d}: {AN.tier_label(vals[d])}" for d in sorted(C.DESKS)]


def run(target_dir):
    res = AN.run_from_pack(target_dir)
    gv, gf = res["gold"]["vals"], res["gold"]["figs"]
    c1_g, c2_g, c3_g = res["c1_g"], res["c2_g"], res["c3_g"]
    variants = res["named_variants"]
    env_v = res["env_variants"]
    lat = res["lattice_asm"]
    fal = res["falsification"]
    tt = res["data"]["timetable"]

    desk_bands = {
        d: _band([v[d] for v, _ in env_v], gv[d])
        for d in C.DESKS
    }
    c1_band = _band([f["C1_bendigo_single_desk_rate"] for _, f in env_v], gf["C1_bendigo_single_desk_rate"])
    c2_band = _band([f["C2_ballarat_night_amalg_rate"] for _, f in env_v], gf["C2_ballarat_night_amalg_rate"])
    c3_band = _band([f["C3_gippsland_rotation_rate"] for _, f in env_v], gf["C3_gippsland_rotation_rate"])
    split_mean_band = _band([f["A_split_cohort_mean"] for _, f in env_v], gf["A_split_cohort_mean"])
    split_ov_band = _band([f["A_split_cohort_overruns"] for _, f in env_v], gf["A_split_cohort_overruns"], ndig=1)
    tot_ov_band = _band([f["A_total_annual_overruns"] for _, f in env_v], gf["A_total_annual_overruns"], ndig=1)
    net_rate_band = _band([f["A_network_overrun_rate"] for _, f in env_v], gf["A_network_overrun_rate"])

    # +/-10% independent stream forcing perturbations (all 6 preserve exact 7-desk tier call)
    g_ans = _tier_list(gv)
    pert_rows = []
    for name, idx in [("S1_scada_steady", 1), ("S2_night_amalg", 2), ("S3_handover_rot", 3)]:
        for delta in (-0.10, 0.10):
            mult = 1.0 + delta
            p1 = {d: c1_g[d] * mult for d in C.DESKS} if idx == 1 else c1_g
            p2 = {d: c2_g[d] * mult for d in C.DESKS} if idx == 2 else c2_g
            p3 = {d: c3_g[d] * mult for d in C.DESKS} if idx == 3 else c3_g
            vp, fp = C.assemble(p1, p2, p3)
            ans_p = _tier_list(vp)
            pert_rows.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": ans_p == g_ans,
                "answer": ans_p,
                "network_overrun_rate": round(fp["A_network_overrun_rate"], 2),
                "total_annual_overruns": round(fp["A_total_annual_overruns"], 1),
            })

    desk_rows = []
    for d in sorted(C.DESKS, key=lambda x: -gv[x]):
        hrs_k = tt[d]["hours_2027_k"]
        tier = AN.tier_label(gv[d])
        ann_ov = gv[d] * hrs_k
        desk_rows.append({
            "desk_id": d,
            "corridor_name": PK.DESK_META[d][1],
            "control_zone": PK.DESK_META[d][2],
            "active_dispatch_hours_k": round(hrs_k, 2),
            "steady_single_desk_rate": round(c1_g[d], 2),
            "night_amalgamation_rate": round(c2_g[d], 2),
            "handover_rotation_rate": round(c3_g[d], 2),
            "total_overrun_rate_2027": round(gv[d], 2),
            "band_low": desk_bands[d][0],
            "band_high": desk_bands[d][1],
            "annual_overruns_2027": round(ann_ov, 1),
            "intervention_tier": tier,
            "direct_rate": round(res["direct"]["vals"][d], 2),
            "rigorous_rate": round(res["rigorous"]["vals"][d], 2),
            "generous_rate": round(res["generous"]["vals"][d], 2),
            "cutoff_rate": round(res["cutoff"]["vals"][d], 2),
        })

    split_d = [r["desk_id"] for r in desk_rows if r["intervention_tier"].startswith("Console Split")]
    stag_d = [r["desk_id"] for r in desk_rows if r["intervention_tier"].startswith("Targeted Roster")]
    rout_d = [r["desk_id"] for r in desk_rows if r["intervention_tier"].startswith("Routine")]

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
            "members": {d: round(rv[d], 2) for d in C.DESKS},
            "c1": round(rf["C1_bendigo_single_desk_rate"], 2),
            "c2": round(rf["C2_ballarat_night_amalg_rate"], 2),
            "c3": round(rf["C3_gippsland_rotation_rate"], 2),
            "split_mean": round(rf["A_split_cohort_mean"], 2),
            "split_overruns": round(rf["A_split_cohort_overruns"], 1),
            "total_overruns": round(rf["A_total_annual_overruns"], 1),
            "network_rate": round(rf["A_network_overrun_rate"], 2),
        }

    variants_out = [
        {
            "name": vn,
            "answer": _tier_list(vv),
            "members": {d: round(vv[d], 2) for d in C.DESKS},
            "c1": round(vf["C1_bendigo_single_desk_rate"], 2),
            "c2": round(vf["C2_ballarat_night_amalg_rate"], 2),
            "c3": round(vf["C3_gippsland_rotation_rate"], 2),
            "split_mean": round(vf["A_split_cohort_mean"], 2),
            "split_overruns": round(vf["A_split_cohort_overruns"], 1),
            "total_overruns": round(vf["A_total_annual_overruns"], 1),
            "network_rate": round(vf["A_network_overrun_rate"], 2),
        }
        for vn, vv, vf in variants
    ]

    min_margin = min(min(abs(r["total_overrun_rate_2027"] - ln) for ln in C.TIER_LINES) for r in desk_rows)
    writeup_metrics = {
        "min_boundary_margin": round(float(min_margin), 2),
        "variant_count": len(variants_out),
        "perturbation_count": len(pert_rows),
        "perturbation_pct": 10,
        "split_count": len(split_d),
        "stagger_count": len(stag_d),
        "routine_count": len(rout_d),
        "total_desks": len(C.DESKS),
        "tier_split_min": float(C.TIER_LINES[1]),
        "tier_stagger_min": float(C.TIER_LINES[0]),
        "sla_sec": float(C.SLA_SEC),
        "suppress_cap_sec": float(C.SUPPRESS_CAP_SEC),
        "hours_divisor": 1000,
        "ms_divisor": 1000,
        "weeks_per_year": 52,
        "f1_rig_ratio": round(fal["rigorous"]["f1_s"] / fal["golden"]["f1_s"], 1),
        "f2_rig_ratio": round(fal["rigorous"]["f2_pool"] / fal["golden"]["f2_pool"], 1),
        "f3_rig_ratio": round(fal["rigorous"]["f3_pp"] / fal["golden"]["f3_pp"], 1),
        "bendigo_p15_pct": round(100.0 * res["s1_p"]["desks"]["BEND-LIN"]["p15"], 2),
        "ball_lam_per10": round(res["s2_p"]["lam_hat"][C.DESKS.index("BALL-COR")] * 10.0 / C.S2_SCALE_DIV, 3),
    }

    desk_rate_map = {r["desk_id"]: r["total_overrun_rate_2027"] for r in desk_rows}
    r7_subtotals = {
        "split_group_mean_rate": round(gf["A_split_cohort_mean"], 2),
        "split_group_annual_overruns": round(gf["A_split_cohort_overruns"], 1),
        "total_network_annual_overruns": round(gf["A_total_annual_overruns"], 1),
        "network_overrun_rate": round(gf["A_network_overrun_rate"], 2),
    }

    fig = {
        "task": "ag_task5",
        "architecture": "v1",
        "as_of": PK.AS_OF,
        "seed": C.SEED,
        "organisation": PK.ORG,
        "tier_lines": list(C.TIER_LINES),
        "desks": list(C.DESKS),
        "writeup_metrics": writeup_metrics,
        "r1_scada_alarms": res["data"]["pack_stats"]["scada_alarm_rows"],
        "r5_fal_composite": 1.0,
        "r7_network_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "desk_rates_2027": desk_rate_map,
        "desk_bands": desk_bands,
        "c1_bendigo_single_desk_rate": round(gf["C1_bendigo_single_desk_rate"], 2),
        "c2_ballarat_night_amalg_rate": round(gf["C2_ballarat_night_amalg_rate"], 2),
        "c3_gippsland_rotation_rate": round(gf["C3_gippsland_rotation_rate"], 2),
        "split_group_mean_rate": round(gf["A_split_cohort_mean"], 2),
        "split_group_annual_overruns": round(gf["A_split_cohort_overruns"], 1),
        "total_network_annual_overruns": round(gf["A_total_annual_overruns"], 1),
        "network_overrun_rate": round(gf["A_network_overrun_rate"], 2),
        "c1_band": c1_band,
        "c2_band": c2_band,
        "c3_band": c3_band,
        "split_mean_band": split_mean_band,
        "split_ov_band": split_ov_band,
        "tot_ov_band": tot_ov_band,
        "net_rate_band": net_rate_band,
        "tier_call": g_ans,
        "tier_groups": {"split": split_d, "stagger": stag_d, "routine": rout_d},
        "desk_rows": desk_rows,
        "s1_params": res["s1_p"],
        "s2_params": res["s2_p"],
        "s3_params": res["s3_p"],
        "pack_stats": res["data"]["pack_stats"],
        "falsification": fal,
        "routes": routes_out,
        "variants": variants_out,
        "forcing": pert_rows,
    }

    def _r7(robj):
        rf = robj["figs"]
        return {
            "split_group_mean_rate": round(rf["A_split_cohort_mean"], 2),
            "split_group_annual_overruns": round(rf["A_split_cohort_overruns"], 1),
            "total_network_annual_overruns": round(rf["A_total_annual_overruns"], 1),
            "network_overrun_rate": round(rf["A_network_overrun_rate"], 2),
        }

    E = {
        "rubric": "v6",
        "steps": {
            "Step1": {
                "title": "Steady single-desk SCADA burst-queue deconvolution and right-censored 12.0 s tail MLE",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Varying-pairing amalgamated night-console joint cognitive-load inversion",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Asymmetric backward circadian rotation and cross-desk swap handover hazard",
                "hard": True,
                "share": 25.0,
            },
        },
        "weights": {
            "recommendation": 15,
            "steps": 75,
            "instruction": 10,
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2026 Tasman Rail six-table SCADA, roster, topology, gateway, ATP, and 2027 timetable mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_scada_alarms",
                "depends": [],
                "golden": res["data"]["pack_stats"]["scada_alarm_rows"],
                "exact": True,
                "passes": {
                    "quick": res["data"]["pack_stats"]["scada_alarm_rows"] - res["data"]["pack_stats"]["s1_legacy_rows"],
                    "careful": res["data"]["pack_stats"]["scada_alarm_rows"],
                    "thorough": res["data"]["pack_stats"]["scada_alarm_rows"],
                },
            },
            {
                "id": "R2",
                "step": "Step1",
                "name": "Bendigo Line Steady Single-Desk Human Overrun Rate (C1)",
                "graded_as": "Step 1",
                "figure": "c1_bendigo_single_desk_rate",
                "depends": ["R1"],
                "precedent": ["L22", "N03", "N13"],
                "golden": fig["c1_bendigo_single_desk_rate"],
                "band": c1_band,
                "partly": [round(c1_band[0] - 2.5, 2), round(c1_band[1] + 2.5, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c1"],
                    "careful": routes_out["rigorous"]["c1"],
                    "thorough": fig["c1_bendigo_single_desk_rate"],
                },
            },
            {
                "id": "R3",
                "step": "Step2",
                "name": "Ballarat Corridor Amalgamated Night-Console Overrun Rate (C2)",
                "graded_as": "Step 2",
                "figure": "c2_ballarat_night_amalg_rate",
                "depends": ["R1"],
                "precedent": ["L46", "N18", "N03"],
                "golden": fig["c2_ballarat_night_amalg_rate"],
                "band": c2_band,
                "partly": [round(c2_band[0] - 2.0, 2), round(c2_band[1] + 2.0, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c2"],
                    "careful": routes_out["rigorous"]["c2"],
                    "thorough": fig["c2_ballarat_night_amalg_rate"],
                },
            },
            {
                "id": "R4",
                "step": "Step3",
                "name": "Gippsland Regional Post-Handover & Circadian-Rotation Overrun Rate (C3)",
                "graded_as": "Step 3",
                "figure": "c3_gippsland_rotation_rate",
                "depends": ["R1"],
                "precedent": ["L09", "N32", "L44"],
                "golden": fig["c3_gippsland_rotation_rate"],
                "band": c3_band,
                "partly": [round(c3_band[0] - 2.0, 2), round(c3_band[1] + 2.0, 2)],
                "passes": {
                    "quick": routes_out["direct"]["c3"],
                    "careful": routes_out["rigorous"]["c3"],
                    "thorough": fig["c3_gippsland_rotation_rate"],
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
                "name": "Seven-Desk True 2027 Human Overrun Rates (per 1,000 Active Dispatch Hours)",
                "graded_as": "Ask 1",
                "figure": "desk_rates_2027",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": desk_rate_map,
                "bands": desk_bands,
                "passes": {
                    "quick": routes_out["direct"]["members"],
                    "careful": routes_out["rigorous"]["members"],
                    "thorough": desk_rate_map,
                },
            },
            {
                "id": "R7",
                "name": "Console Split Group & Full-Network 2027 Overrun Totals",
                "graded_as": "Ask 2",
                "figure": "r7_network_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "split_group_mean_rate": split_mean_band,
                    "split_group_annual_overruns": split_ov_band,
                    "total_network_annual_overruns": tot_ov_band,
                    "network_overrun_rate": net_rate_band,
                },
                "passes": {
                    "quick": _r7(res["direct"]),
                    "careful": _r7(res["rigorous"]),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "2027 Victorian Train-Control Desk Intervention Tier Classifications",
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
                "sentence": "GW-REG-WEST auto-suppresses alarms at 12.0 s while GW-METRO-1 experiences convex burst queueing latency, requiring gateway deconvolution and right-censored tail reconstruction verified against onboard ATP triggers.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Amalgamated night consoles combine multi-desk alarm pools under super-additive joint cognitive load, requiring varying-pairing Poisson intensity inversion rather than equal or proportional train-count splitting.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Shift handovers respond asymmetrically to backward circadian rotations, cross-desk swap cover, and their interaction under the shifted 2027 timetable rather than static shift length.",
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
                    "step": "Step1",
                    "name": "Convex SCADA gateway burst-queue deconvolution and right-censored 12.0 s tail MLE",
                    "kind": "stump",
                    "precedent": ["L22", "N03", "N13"],
                    "dropped": {"answer": _tier_list(lat["S1"]["vals"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S2+S3"]["vals"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "step": "Step2",
                    "name": "Varying-pairing amalgamated night-console joint cognitive-load intensity inversion",
                    "kind": "stump",
                    "precedent": ["L46", "N18", "N03"],
                    "dropped": {"answer": _tier_list(lat["S2"]["vals"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S3"]["vals"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "step": "Step3",
                    "name": "Asymmetric backward circadian rotation and cross-desk swap handover hazard",
                    "kind": "stump",
                    "precedent": ["L09", "N32", "L44"],
                    "dropped": {"answer": _tier_list(lat["S3"]["vals"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S2"]["vals"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "name": "Six-table SCADA, roster, topology, gateway, ATP, and timetable conformance",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return res, fig, E
