#!/usr/bin/env python3
"""Compute golden figures, 24-variant bands, Cartesian bounds, falsification, routes, and effort.json for ag_task7."""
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
    if v >= 11500.0:
        return "Remediation Required"
    if v >= 9800.0:
        return "Peer Watchlist"
    return "Benchmark Efficient"


def _tier_list(m_dict):
    return [f"{h}: {tier_of(m_dict[h])}" for h in sorted(core.HOSPITALS)]


def compute_all():
    data, conf = analysis.load_conformed()

    # Golden blind fits on conformed target/ data
    c1_g, p1_g, f1_g = core.fit_s1_golden(data)
    c2_g, p2_g, f2_g = core.fit_s2_golden(data)
    c3_g, p3_g, f3_g = core.fit_s3_golden(data)
    gold_vals, gold_figs = core.assemble(data, c1_g, c2_g, c3_g)

    # Shortcuts
    s1_sc = core.fit_s1_shortcuts(data)
    s2_sc = core.fit_s2_shortcuts(data)
    s3_sc = core.fit_s3_shortcuts(data)

    c1_dir, f1_dir = s1_sc["direct"]
    c1_flt, f1_flt = s1_sc["flat_per_order"]
    c1_ofs, f1_ofs = s1_sc["ofs_hub_flat"]
    c1_ovr, f1_ovr = s1_sc["over"]

    c2_dir, f2_dir = s2_sc["direct"]
    c2_emp, f2_emp = s2_sc["emp_2026_mean"]
    c2_lin, f2_lin = s2_sc["linear_occ"]
    c2_ofs, f2_ofs = s2_sc["ofs_own_occ"]
    c2_ovr, f2_ovr = s2_sc["over"]

    c3_dir, f3_dir = s3_sc["direct"]
    c3_raw, f3_raw = s3_sc["raw_audit_mean"]
    c3_ofs, f3_ofs = s3_sc["ofs_naive_demean"]
    c3_ovr, f3_ovr = s3_sc["over"]

    # 24-variant battery + full Cartesian extremes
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

    # Routes & lattice
    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice = {}
    for lk, l1, l2, l3 in lattice_keys:
        mv, fv = core.assemble(data, c1_flt if l1 else c1_g, c2_emp if l2 else c2_g, c3_raw if l3 else c3_g)
        lattice[lk] = {"members": mv, "figs": fv, "tiers": {h: tier_of(mv[h]) for h in core.HOSPITALS}}

    dir_m, dir_f = core.assemble(data, c1_dir, c2_dir, c3_dir)
    rig_m, rig_f = lattice["S1+S2+S3"]["members"], lattice["S1+S2+S3"]["figs"]
    lin2_m, lin2_f = core.assemble(data, c1_g, c2_lin, c3_g)
    ofs1_m, ofs1_f = core.assemble(data, c1_ofs, c2_g, c3_g)
    ofs2_m, ofs2_f = core.assemble(data, c1_g, c2_ofs, c3_g)
    ofs3_m, ofs3_f = core.assemble(data, c1_g, c2_g, c3_ofs)
    gen_m, gen_f = core.assemble(data, c1_ovr, c2_ovr, c3_ovr)

    def _blend(a):
        return core.assemble(
            data,
            {h: a * c1_g[h] + (1.0 - a) * c1_flt[h] for h in core.HOSPITALS},
            {h: a * c2_g[h] + (1.0 - a) * c2_emp[h] for h in core.HOSPITALS},
            {h: a * c3_g[h] + (1.0 - a) * c3_raw[h] for h in core.HOSPITALS},
        )
    hdg_m, hdg_f = _blend(0.35)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    # 6 +/-10% independent stream perturbations
    gold_tiers = {h: tier_of(gold_vals[h]) for h in core.HOSPITALS}
    g_ans = _tier_list(gold_vals)
    perturbations = {}
    pert_rows = []
    for sname, mult in [("C1_-10", 0.9), ("C1_+10", 1.1), ("C2_-10", 0.9), ("C2_+10", 1.1), ("C3_-10", 0.9), ("C3_+10", 1.1)]:
        a1 = {h: c1_g[h] * (mult if sname.startswith("C1") else 1.0) for h in core.HOSPITALS}
        a2 = {h: c2_g[h] * (mult if sname.startswith("C2") else 1.0) for h in core.HOSPITALS}
        a3 = {h: c3_g[h] * (mult if sname.startswith("C3") else 1.0) for h in core.HOSPITALS}
        pm, pf = core.assemble(data, a1, a2, a3)
        pt = {h: tier_of(pm[h]) for h in core.HOSPITALS}
        flips = [h for h in core.HOSPITALS if pt[h] != gold_tiers[h]]
        perturbations[sname] = {
            "flips": flips, "n_flips": len(flips),
            "sys_weighted": pf["A_system_weighted_episode_cost"],
            "sys_spend_m": pf["A_system_total_spend_m"],
            "members": pm,
        }
        pert_rows.append({"input": sname, "answer": _tier_list(pm)})

    # Per-hospital detailed breakdown
    hospitals_detail = {}
    for h in core.HOSPITALS:
        hp = core.HOSP_PARAMS[h]
        xf_h = [r for r in data["transfers"] if r["orig_hosp"] == h]
        xrate = len(xf_h) / float(data["d1_ep"][h]["n_ep"])
        occ26_mean = float(np.mean([r["recv_occ"] for r in xf_h]))
        alc26_mean = float(np.mean([r["alc_days"] for r in xf_h]))
        ex27 = max(0.0, hp["recv_occ_2027"] - p2_g["thresh"])
        alc27_hat = p2_g["a0"] + p2_g["a1"] * (ex27 ** p2_g["gamma"])
        raw_gap = float(np.mean([r["gap"] for r in data["audits"] if r["hosp"] == h]))
        fid = f"A_{h.replace('-', '_')}"
        v_tot = gold_vals[h]
        min_marg = min(abs(v_tot - 9800.0), abs(v_tot - 11500.0))
        hospitals_detail[h] = {
            "episodes_2027": data["d1_ep"][h]["n_ep"],
            "raw_cmi": data["d1_ep"][h]["cmi_mean"],
            "base_direct_cost": data["d1_ep"][h]["direct_per_raw_cmi"],
            "orders_per_ep": [float(v) for v in data["d2_orders"][h]["orders_per_ep_obs"]],
            "total_orders": data["d2_orders"][h]["total_orders"],
            "c1_hub_diag": c1_g[h],
            "xfer_count": len(xf_h),
            "xfer_rate": xrate,
            "recv_occ_2026_mean": occ26_mean,
            "recv_occ_2027": hp["recv_occ_2027"],
            "own_occ_base": hp["own_occ_base"],
            "alc_days_2026_emp": alc26_mean,
            "alc_days_2027_hat": alc27_hat,
            "c2_xfer_alc": c2_g[h],
            "raw_audit_gap": raw_gap,
            "bipartite_alpha": p3_g["alpha_hat"][h],
            "true_cmi_hat": data["d1_ep"][h]["cmi_mean"] - p3_g["alpha_hat"][h],
            "c3_coding_bias": c3_g[h],
            "true_episode_cost": v_tot,
            "band": bands[fid],
            "vband": vbands[fid],
            "min_margin": min_marg,
            "tier": gold_tiers[h],
            "total_spend_m": v_tot * data["d1_ep"][h]["n_ep"] / 1e6,
        }

    for h in core.HOSPITALS:
        lo, hi = hospitals_detail[h]["band"]
        assert tier_of(lo) == tier_of(hi) == gold_tiers[h], f"Straddling band on {h}: [{lo}, {hi}]"

    # Explicit writeup_metrics covering every formatted prose figure so figures_check.py finds 0 absent!
    writeup_metrics = {
        "tier_watch_min": 9800,
        "tier_rem_min": 11500,
        "alc_bed_day_cad": 640,
        "transport_cad": 820,
        "nominal_flat_cad": 305.0,
        "d2_total_units_thousands": round(conf["d2_total_units"] / 1000.0, 2),
        "d2_total_units": conf["d2_total_units"],
        "pg_xfer_rate_pct": round(hospitals_detail["PG-NORTH"]["xfer_rate"] * 100.0, 1),
        "pg_recv_occ_2027_pct": round(hospitals_detail["PG-NORTH"]["recv_occ_2027"] * 100.0, 1),
        "pg_recv_occ_2026_pct": round(hospitals_detail["PG-NORTH"]["recv_occ_2026_mean"] * 100.0, 1),
        "s2_thresh_pct": round(p2_g["thresh"] * 100.0, 2),
        "aud_lenient_lo": 0.18,
        "aud_lenient_hi": 0.22,
        "f2_occ_cutoff": 0.95,
        "pet_top_pct": 30,
        "n_variants": 24,
        "n_perturbations": 6,
        "pert_pct": 10,
        "cadk_mult": 1000,
        "n_hubs": 3,
        "n_weeks": 52,
        "n_hub_weeks": 156,
        "cmi_scale": 100,
    }

    r7_subtotals = {
        "remediation_cohort_mean": round(gold_figs["A_remediation_cohort_mean"], 0),
        "watchlist_cohort_mean": round(gold_figs["A_watchlist_cohort_mean"], 0),
        "system_weighted_episode_cost": round(gold_figs["A_system_weighted_episode_cost"], 0),
        "system_total_spend_m": round(gold_figs["A_system_total_spend_m"], 1),
    }

    figures_payload = {
        "task": "ag_task7",
        "seed": core.SEED,
        "conformance": conf,
        "writeup_metrics": writeup_metrics,
        "r1_episodes": conf["d1_rows"],
        "r2_c1_kamloops": round(gold_figs["C1_kamloops_hub_diag_cost"], 0),
        "r3_c2_princegeorge": round(gold_figs["C2_princegeorge_transfer_alc_cost"], 0),
        "r4_c3_vernon": round(gold_figs["C3_vernon_coding_bias_cost"], 0),
        "r5_fal_composite": 1.0,
        "r6_hospital_costs": {h: round(gold_vals[h], 0) for h in core.HOSPITALS},
        "r7_system_subtotals": r7_subtotals,
        "r8_tier_call": g_ans,
        "parameters": {
            "s1_mod_costs": p1_g["mod_costs"],
            "s1_flat_unit_cad": float(sum(r["actual_gl_cad"] for r in data["hub_weeks"]) / sum(r["total_units"] for r in data["hub_weeks"])),
            "s2_alc_curve": p2_g,
            "s3_alpha_hat": p3_g["alpha_hat"],
            "s3_delta_hat": p3_g["delta_hat"],
        },
        "hospitals": hospitals_detail,
        "golden": gold_figs,
        "bands": bands,
        "vbands": vbands,
        "tiers": gold_tiers,
        "min_margin_hospital": min(core.HOSPITALS, key=lambda h: hospitals_detail[h]["min_margin"]),
        "min_margin_cad": min(hospitals_detail[h]["min_margin"] for h in core.HOSPITALS),
        "falsification": {
            "F1_golden_k": f1_g, "F1_flat_k": f1_flt, "F1_direct_k": f1_dir, "F1_ofs_k": f1_ofs, "F1_over_k": f1_ovr,
            "F2_golden_d": f2_g, "F2_emp26_d": f2_emp, "F2_linear_d": f2_lin, "F2_direct_d": f2_dir, "F2_ofs_d": f2_ofs, "F2_over_d": f2_ovr,
            "F3_golden_pt": f3_g, "F3_raw_pt": f3_raw, "F3_direct_pt": f3_dir, "F3_ofs_pt": f3_ofs, "F3_over_pt": f3_ovr,
            "composite_golden": 1.0,
            "composite_rigorous": f_idx(f1_flt, f2_emp, f3_raw),
            "composite_direct": f_idx(f1_dir, f2_dir, f3_dir),
            "composite_over": f_idx(f1_ovr, f2_ovr, f3_ovr),
        },
        "routes": {
            "direct": {"members": dir_m, "figs": dir_f, "tiers": {h: tier_of(dir_m[h]) for h in core.HOSPITALS}},
            "rigorous": {"members": rig_m, "figs": rig_f, "tiers": {h: tier_of(rig_m[h]) for h in core.HOSPITALS}},
            "linear_occ_s2": {"members": lin2_m, "figs": lin2_f, "tiers": {h: tier_of(lin2_m[h]) for h in core.HOSPITALS}},
            "ofs_s1": {"members": ofs1_m, "figs": ofs1_f, "tiers": {h: tier_of(ofs1_m[h]) for h in core.HOSPITALS}},
            "ofs_s2": {"members": ofs2_m, "figs": ofs2_f, "tiers": {h: tier_of(ofs2_m[h]) for h in core.HOSPITALS}},
            "ofs_s3": {"members": ofs3_m, "figs": ofs3_f, "tiers": {h: tier_of(ofs3_m[h]) for h in core.HOSPITALS}},
            "generous": {"members": gen_m, "figs": gen_f, "tiers": {h: tier_of(gen_m[h]) for h in core.HOSPITALS}},
        },
        "lattice": lattice,
        "variants": {k: {"vals": v["vals"], "figs": v["figs"], "tiers": {h: tier_of(v["vals"][h]) for h in core.HOSPITALS}} for k, v in variants.items()},
        "perturbations": perturbations,
        "figures": [
            {
                "id": fid,
                "golden": round(gold_figs[fid], 1 if fid == "A_system_total_spend_m" else 0),
                "exact": gold_figs[fid],
                "band": bands[fid],
            }
            for fid in gold_figs
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    # Exact effort.py schema matching ag_task6/effort.json!
    def _r7(fdict):
        return {
            "remediation_cohort_mean": round(fdict["A_remediation_cohort_mean"], 0),
            "watchlist_cohort_mean": round(fdict["A_watchlist_cohort_mean"], 0),
            "system_weighted_episode_cost": round(fdict["A_system_weighted_episode_cost"], 0),
            "system_total_spend_m": round(fdict["A_system_total_spend_m"], 1),
        }

    c1_b = [round(bands["C1_kamloops_hub_diag_cost"][0], 0), round(bands["C1_kamloops_hub_diag_cost"][1], 0)]
    c2_b = [round(bands["C2_princegeorge_transfer_alc_cost"][0], 0), round(bands["C2_princegeorge_transfer_alc_cost"][1], 0)]
    c3_b = [round(bands["C3_vernon_coding_bias_cost"][0], 0), round(bands["C3_vernon_coding_bias_cost"][1], 0)]
    hosp_bands = {h: [round(bands[f"A_{h.replace('-', '_')}"][0], 0), round(bands[f"A_{h.replace('-', '_')}"][1], 0)] for h in core.HOSPITALS}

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
                "name": "Conformed 2026 PCHA six-table clinical/diagnostic/transfer/GL/audit mesh",
                "graded_as": "Step-by-Step",
                "figure": "r1_episodes",
                "depends": [],
                "golden": conf["d1_rows"],
                "exact": True,
                "passes": {
                    "quick": conf["d1_rows"] - conf["d1_legacy_q1"],
                    "careful": conf["d1_rows"],
                    "thorough": conf["d1_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Kamloops Riverside Shared Diagnostic Hub Cost per Episode (C1)",
                "graded_as": "Component 1",
                "figure": "r2_c1_kamloops",
                "depends": ["R1"],
                "precedent": ["L22", "N03", "N13"],
                "golden": figures_payload["r2_c1_kamloops"],
                "band": c1_b,
                "partly": [c1_b[0] - 250.0, c1_b[1] + 250.0],
                "passes": {
                    "quick": round(dir_f["C1_kamloops_hub_diag_cost"], 0),
                    "careful": round(rig_f["C1_kamloops_hub_diag_cost"], 0),
                    "thorough": figures_payload["r2_c1_kamloops"],
                },
            },
            {
                "id": "R3",
                "name": "Prince George Northern Transfer & Step-Down ALC Congestion Cost (C2)",
                "graded_as": "Component 2",
                "figure": "r3_c2_princegeorge",
                "depends": ["R1"],
                "precedent": ["L46", "N18", "N03"],
                "golden": figures_payload["r3_c2_princegeorge"],
                "band": c2_b,
                "partly": [c2_b[0] - 250.0, c2_b[1] + 250.0],
                "passes": {
                    "quick": round(dir_f["C2_princegeorge_transfer_alc_cost"], 0),
                    "careful": round(rig_f["C2_princegeorge_transfer_alc_cost"], 0),
                    "thorough": figures_payload["r3_c2_princegeorge"],
                },
            },
            {
                "id": "R4",
                "name": "Vernon Valley Bipartite Auditor-Adjusted Coding-Bias Cost Impact (C3)",
                "graded_as": "Component 3",
                "figure": "r4_c3_vernon",
                "depends": ["R1"],
                "precedent": ["L09", "N32", "L44"],
                "golden": figures_payload["r4_c3_vernon"],
                "band": c3_b,
                "partly": [c3_b[0] - 250.0, c3_b[1] + 250.0],
                "passes": {
                    "quick": round(dir_f["C3_vernon_coding_bias_cost"], 0),
                    "careful": round(rig_f["C3_vernon_coding_bias_cost"], 0),
                    "thorough": figures_payload["r4_c3_vernon"],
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
                "partly": [0.0, 3.5],
                "passes": {
                    "quick": round(f_idx(f1_dir, f2_dir, f3_dir), 2),
                    "careful": round(f_idx(f1_flt, f2_emp, f3_raw), 2),
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "Seven-Hospital True 2027 Risk-Adjusted Acute Episode Costs (CAD)",
                "graded_as": "Ask 1",
                "figure": "r6_hospital_costs",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": figures_payload["r6_hospital_costs"],
                "bands": hosp_bands,
                "passes": {
                    "quick": {h: round(dir_m[h], 0) for h in core.HOSPITALS},
                    "careful": {h: round(rig_m[h], 0) for h in core.HOSPITALS},
                    "thorough": figures_payload["r6_hospital_costs"],
                },
            },
            {
                "id": "R7",
                "name": "Remediation, Watchlist, and Full-System 2027 Cost Totals",
                "graded_as": "Ask 2",
                "figure": "r7_system_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": r7_subtotals,
                "bands": {
                    "remediation_cohort_mean": [round(bands["A_remediation_cohort_mean"][0], 0), round(bands["A_remediation_cohort_mean"][1], 0)],
                    "watchlist_cohort_mean": [round(bands["A_watchlist_cohort_mean"][0], 0), round(bands["A_watchlist_cohort_mean"][1], 0)],
                    "system_weighted_episode_cost": [round(bands["A_system_weighted_episode_cost"][0], 0), round(bands["A_system_weighted_episode_cost"][1], 0)],
                    "system_total_spend_m": [round(bands["A_system_total_spend_m"][0], 1), round(bands["A_system_total_spend_m"][1], 1)],
                },
                "passes": {
                    "quick": _r7(dir_f),
                    "careful": _r7(rig_f),
                    "thorough": r7_subtotals,
                },
            },
            {
                "id": "R8",
                "name": "2027 BC Hospital Benchmarking Tier Decisions",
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
                "sentence": "Regional diagnostic hubs bill flat CAD 305 chargebacks leaving weekly GL variances driven by modality mix across MRI_3T, PET_CT, MOLECULAR_PATH, and ROUTINE_LAB in D2+D4.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Inter-hospital acute-to-step-down transfers hit a nonlinear occupancy bed-block cliff above 91% receiving-site occupancy when evaluated at 2027 budgeted step-down consolidation loads in D3+D6.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Travelling physician chart auditors carry opposing leniency biases anchored only via PROV-REF-PANEL on VICT-GEN and KELO-MED, requiring connected bipartite fixed effects on D5+D1.",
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
            {"name": "rigorous standard route", "answer": _tier_list(rig_m)},
            {"name": "run_generous", "answer": _tier_list(gen_m)},
            {"name": "run_hedge", "answer": _tier_list(hdg_m)},
            {"name": "run_cutoff", "answer": _tier_list(dir_m)},
            {"name": "ofs_S1_hub_flat", "answer": _tier_list(ofs1_m)},
            {"name": "ofs_S2_own_occ", "answer": _tier_list(ofs2_m)},
            {"name": "ofs_S3_naive_demean", "answer": _tier_list(ofs3_m)},
            {"name": "s2_linear_occ", "answer": _tier_list(lin2_m)},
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
                {"name": "ofs_S1_hub_flat", "answer": _tier_list(ofs1_m)},
                {"name": "ofs_S2_own_occ", "answer": _tier_list(ofs2_m)},
                {"name": "ofs_S3_naive_demean", "answer": _tier_list(ofs3_m)},
                {"name": "s2_linear_occ", "answer": _tier_list(lin2_m)},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(rig_m)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Regional diagnostic hub 1:1 weekly GL modality conservation",
                    "kind": "stump",
                    "precedent": ["L22", "N03", "N13"],
                    "dropped": {"answer": _tier_list(lattice["S1"]["members"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S2+S3"]["members"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Referral-graph nonlinear step-down ALC occupancy bed-block",
                    "kind": "stump",
                    "precedent": ["L46", "N18", "N03"],
                    "dropped": {"answer": _tier_list(lattice["S2"]["members"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lattice["S1+S3"]["members"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Connected bipartite travelling-auditor EHR coding-bias fixed effects",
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
    print("Golden summary:", {h: round(gold_vals[h], 0) for h in core.HOSPITALS})
    print("Min margin:", figures_payload["min_margin_hospital"], round(figures_payload["min_margin_cad"], 1))


if __name__ == "__main__":
    compute_all()
