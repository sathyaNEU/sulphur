#!/usr/bin/env python3
"""Write generator/figures.json and v6-schema generator/effort.json for ag_task9 v3 (BCRBFA Canada)."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _r(v: float, d: int = 2) -> float:
    return round(float(v), d)


def _fmt_call(tmap: dict[str, str]) -> str:
    req = sorted(k for k, v in tmap.items() if v == "LEVEE_REINFORCEMENT_REQUIRED")
    rtn = sorted(k for k, v in tmap.items() if v == "ROUTINE_SURVEILLANCE")
    return f"REQ:{','.join(req)}|RTN:{','.join(rtn)}"


def build_results() -> dict:
    res = analysis.run_analysis(TARGET_DIR)
    p1 = res["params"]["s1"]
    p2 = res["params"]["s2"]
    p3 = res["params"]["s3"]
    bs = res["basins"]
    rt = res["routes"]
    fal = res["falsification"]
    ctrl = res["controls"]
    cart = res["cartesian"]
    vr = res["variants"]

    res["summary_scalars"] = {
        "bankfull_m3s": 100.0,
        "days_horizon": 6,
        "year_2027": 2027,
        "year_2026": 2026,
        "year_2025": 2025,
        "year_2024": 2024,
        "line_cm_int": 320,
        "thom_hist_bypass_mean": p1["hist_bypass_means"]["THOM-KAM"],
        "thom_naive_slope": p1["naive_slopes"]["THOM-KAM"],
        "thom_nat_slope": p1["basin_params"]["THOM-KAM"]["beta"],
        "skee_s6_ratio": p2["s6"]["SKEE-TER"] / bs["SKEE-TER"]["s0_27"],
        "colu_s3_excess_flow": bs["COLU-REV"]["f27"] - 100.0,
        "nech_s3_excess_flow": bs["NECH-PRG"]["f27"] - 100.0,
        "s1_thom_gap": bs["THOM-KAM"]["s1_h1"] - rt["rigorous"]["s1"]["THOM-KAM"],
        "s2_skee_gap": bs["SKEE-TER"]["s2_h2"] - rt["rigorous"]["s2"]["SKEE-TER"],
        "s3_colu_gap": bs["COLU-REV"]["s3_h3"] - rt["rigorous"]["s3"]["COLU-REV"],
    }

    def _mm(vals):
        return [round(min(vals), 2), round(max(vals), 2)]

    res["alt_ranges"] = {
        "s1_2st_thom": _mm([vr[k]["s1"]["THOM-KAM"] for k in ("V_S1_2stage_gt_int", "V_S1_2stage_gt_med", "V_S1_2stage_huber", "V_S1_2stage_wls")]),
        "s1_2st_peac": _mm([vr[k]["s1"]["PEAC-FSJ"] for k in ("V_S1_2stage_gt_int", "V_S1_2stage_gt_med", "V_S1_2stage_huber", "V_S1_2stage_wls")]),
        "s1_jnt_thom": _mm([vr[k]["s1"]["THOM-KAM"] for k in ("V_S1_joint_ols", "V_S1_joint_huber", "V_S1_joint_basin_gam", "V_S1_yr2526_only")]),
        "s1_jnt_peac": _mm([vr[k]["s1"]["PEAC-FSJ"] for k in ("V_S1_joint_ols", "V_S1_joint_huber", "V_S1_joint_basin_gam", "V_S1_yr2526_only")]),
        "s2_ssm_skee": _mm([vr[k]["s2"]["SKEE-TER"] for k in ("V_S2_ssm_huber", "V_S2_ssm_wls", "V_S2_ssm_ridge10", "V_S2_ssm_basin_dyn")]),
        "s2_ssm_peac": _mm([vr[k]["s2"]["PEAC-FSJ"] for k in ("V_S2_ssm_huber", "V_S2_ssm_wls", "V_S2_ssm_ridge10", "V_S2_ssm_basin_dyn")]),
        "s2_alt_skee": _mm([vr[k]["s2"]["SKEE-TER"] for k in ("V_S2_reduced_koyck", "V_S2_ssm_yr2526", "V_S2_ssm_no_skee_dyn")]),
        "s2_alt_peac": _mm([vr[k]["s2"]["PEAC-FSJ"] for k in ("V_S2_reduced_koyck", "V_S2_ssm_yr2526", "V_S2_ssm_no_skee_dyn")]),
        "s3_hng_colu": _mm([vr[k]["s3"]["COLU-REV"] for k in ("V_S3_profile_knot", "V_S3_hinge100_huber", "V_S3_hinge100_wls", "V_S3_softplus_ols")]),
        "s3_hng_nech": _mm([vr[k]["s3"]["NECH-PRG"] for k in ("V_S3_profile_knot", "V_S3_hinge100_huber", "V_S3_hinge100_wls", "V_S3_softplus_ols")]),
        "s3_slc_colu": _mm([vr[k]["s3"]["COLU-REV"] for k in ("V_S3_overbank_slice", "V_S3_hinge_add_w", "V_S3_yr2526_only")]),
        "s3_slc_nech": _mm([vr[k]["s3"]["NECH-PRG"] for k in ("V_S3_overbank_slice", "V_S3_hinge_add_w", "V_S3_yr2526_only")]),
    }

    tiers_g = rt["golden"]["tiers"]
    call_summary_g = _fmt_call(tiers_g)
    res["call_summary"] = call_summary_g
    res["r1_controls"] = {
        "active_basins": ctrl["active_basins"],
        "drafts_dropped_total": ctrl["drafts_dropped_roster"] + ctrl["drafts_dropped_s1"] + ctrl["drafts_dropped_s2"] + ctrl["drafts_dropped_s3"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_clean_rows": ctrl["s3_clean_rows"],
    }
    res["step1_key"] = {"THOM-KAM": _r(bs["THOM-KAM"]["s1_h1"]), "PEAC-FSJ": _r(bs["PEAC-FSJ"]["s1_h1"])}
    res["step2_key"] = {"SKEE-TER": _r(bs["SKEE-TER"]["s2_h2"]), "PEAC-FSJ": _r(bs["PEAC-FSJ"]["s2_h2"])}
    res["step3_key"] = {"COLU-REV": _r(bs["COLU-REV"]["s3_h3"]), "NECH-PRG": _r(bs["NECH-PRG"]["s3_h3"])}
    res["composite_falsification_golden"] = 1.00

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    # Build golden family & lattice for v6 effort.py
    order = analysis.BASINS
    golden_family = []
    for vn, vd in vr.items():
        if "s1" in vd:
            t_m = {b: vd["s1"][b] + bs[b]["s2_h2"] + bs[b]["s3_h3"] for b in order}
        elif "s2" in vd:
            t_m = {b: bs[b]["s1_h1"] + vd["s2"][b] + bs[b]["s3_h3"] for b in order}
        else:
            t_m = {b: bs[b]["s1_h1"] + bs[b]["s2_h2"] + vd["s3"][b] for b in order}
        golden_family.append({"name": vn, "answer": {b: analysis.classify_basin(t_m[b], res["line_cm"]) for b in order}})

    def _lat_tiers(drop_s1: bool, drop_s2: bool, drop_s3: bool) -> dict[str, str]:
        m1 = rt["rigorous"]["s1"] if drop_s1 else rt["golden"]["s1"]
        m2 = rt["rigorous"]["s2"] if drop_s2 else rt["golden"]["s2"]
        m3 = rt["rigorous"]["s3"] if drop_s3 else rt["golden"]["s3"]
        return {b: analysis.classify_basin(m1[b] + m2[b] + m3[b], res["line_cm"]) for b in order}

    shortcuts = [
        {"name": k, "answer": rt[k]["tiers"]}
        for k in ("direct", "rigorous", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3", "drop_S1", "drop_S2", "drop_S3")
    ]
    r1_quick = {
        "active_basins": ctrl["active_basins"] + ctrl["drafts_dropped_roster"],
        "drafts_dropped_total": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"],
        "s2_clean_rows": ctrl["s2_raw_rows"],
        "s3_clean_rows": ctrl["s3_raw_rows"],
    }

    effort = {
        "task": "ag_task9",
        "rubric": "v6",
        "steps": {
            "step1": {"name": "Naturalized design-storm runoff surge net of 2027 bypass relief H1 (cm)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Dynamic 6-day antecedent catchment storage peak stage H2 (cm)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Overbank floodplain and woody-debris bridge-pier backwater stage H3 (cm)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed 2024-2026 storm-bypass, daily catchment-storage, and overbank pier-backwater archives",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "basin_levee_roster_2027.xlsx and basin_code_crosswalk.csv",
                "golden": res["r1_controls"], "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": res["r1_controls"], "thorough": res["r1_controls"]},
            },
            {
                "id": "R2", "name": "Naturalized design-storm runoff surge net of approved 2027 bypass relief H1 (cm)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key",
                "depends": [], "independent": "daily_storm_gauge_bypass_2024_2026.csv, bypass_channel_rating_log_2024_2026.csv, design_storm_bypass_plan_2027.xlsx",
                "golden": res["step1_key"],
                "bands": {"THOM-KAM": bs["THOM-KAM"]["s1_band"], "PEAC-FSJ": bs["PEAC-FSJ"]["s1_band"]},
                "partly_share": 0.5, "precedent": ["L59", "L32", "L104"],
                "passes": {
                    "quick": {"THOM-KAM": _r(rt["direct"]["s1"]["THOM-KAM"]), "PEAC-FSJ": _r(rt["direct"]["s1"]["PEAC-FSJ"])},
                    "careful": {"THOM-KAM": _r(rt["rigorous"]["s1"]["THOM-KAM"]), "PEAC-FSJ": _r(rt["rigorous"]["s1"]["PEAC-FSJ"])},
                    "thorough": res["step1_key"],
                },
            },
            {
                "id": "R3", "name": "Dynamic 6-day antecedent catchment storage peak stage H2 (cm)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key",
                "depends": [], "independent": "daily_catchment_storage_2024_2026.csv and freshet_inflow_scenario_2027.xlsx",
                "golden": res["step2_key"],
                "bands": {"SKEE-TER": bs["SKEE-TER"]["s2_band"], "PEAC-FSJ": bs["PEAC-FSJ"]["s2_band"]},
                "partly_share": 0.5, "precedent": ["L68", "L98", "L59"],
                "passes": {
                    "quick": {"SKEE-TER": _r(rt["direct"]["s2"]["SKEE-TER"]), "PEAC-FSJ": _r(rt["direct"]["s2"]["PEAC-FSJ"])},
                    "careful": {"SKEE-TER": _r(rt["rigorous"]["s2"]["SKEE-TER"]), "PEAC-FSJ": _r(rt["rigorous"]["s2"]["PEAC-FSJ"])},
                    "thorough": res["step2_key"],
                },
            },
            {
                "id": "R4", "name": "Overbank floodplain and woody-debris bridge-pier backwater stage H3 (cm)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key",
                "depends": [], "independent": "bridge_pier_backwater_log_2024_2026.csv and watershed_debris_outlook_2027.xlsx",
                "golden": res["step3_key"],
                "bands": {"COLU-REV": bs["COLU-REV"]["s3_band"], "NECH-PRG": bs["NECH-PRG"]["s3_band"]},
                "partly_share": 0.5, "precedent": ["L42", "L36", "L17"],
                "passes": {
                    "quick": {"COLU-REV": _r(rt["direct"]["s3"]["COLU-REV"]), "NECH-PRG": _r(rt["direct"]["s3"]["NECH-PRG"])},
                    "careful": {"COLU-REV": _r(rt["rigorous"]["s3"]["COLU-REV"]), "NECH-PRG": _r(rt["rigorous"]["s3"]["NECH-PRG"])},
                    "thorough": res["step3_key"],
                },
            },
            {
                "id": "R5", "name": "Native-unit 2026 out-of-time falsification diagnostics F1-F3 (composite error ratio)",
                "graded_as": "Step-by-Step", "step": "val", "figure": "composite_falsification_golden",
                "depends": ["R2", "R3", "R4"], "independent": "",
                "golden": 1.00, "band": [0.0, 1.80], "precedent": ["L28"],
                "passes": {"quick": _r(fal["composite"]["direct"]), "careful": _r(fal["composite"]["rigorous"]), "thorough": 1.00},
            },
            {
                "id": "R6", "name": "2027 Mandatory Levee Reinforcement designations across all six active sub-basins",
                "graded_as": "Recommendation", "step": "rec", "figure": "call_summary",
                "depends": ["R2", "R3", "R4", "R5"], "independent": "",
                "golden": call_summary_g, "precedent": ["L42"],
                "passes": {
                    "quick": _fmt_call(rt["direct"]["tiers"]),
                    "careful": _fmt_call(rt["rigorous"]["tiers"]),
                    "thorough": call_summary_g,
                },
            },
        ],
        "hints": [
            {"sentence": "Recorded downstream storm gauge stages already embed endogenous emergency bypass drawdowns, so stage must be naturalized using off-storm gate tests before applying 2027 habitat bypass caps for THOM-KAM in H1.", "rescues": ["R2"]},
            {"sentence": "Catchment storage compounds recursively across SKEE-TER's 6-day 2027 atmospheric river, so daily storage must be propagated day-by-day rather than held at Day-0 in H2.", "rescues": ["R3"]},
            {"sentence": "Above the 100 m3/s floodplain bankfull plateau, mobilized woody debris drives a secondary bridge-pier backwater surcharge that lifts high-debris COLU-REV in H3.", "rescues": ["R4"]},
        ],
        "routes": [{"name": "golden", "answer": tiers_g, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "map",
            "golden_answer": tiers_g,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": [],
            "min_margin": _r(res["min_clearance_cm"], 3),
            "cart_flips": cart["n_flips"],
            "cart_n": cart["n_combos"],
            "cart_min_margin": _r(cart["min_margin"], 3),
        },
        "factorial": {
            "golden_answer": tiers_g,
            "reflex_route": {"answer": _lat_tiers(True, True, True)},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "endogenous bypass drawdown naturalization before pricing 2027 habitat caps (outcome_carries_policy_under_review)",
                    "precedent": ["L59", "L32", "L104"],
                    "dropped": {"answer": _lat_tiers(True, False, False), "results_moved": ["R2"]},
                    "alone": {"answer": _lat_tiers(False, True, True), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "recursive 6-day antecedent catchment storage propagation (projection_holds_moving_intermediate)",
                    "precedent": ["L68", "L98", "L59"],
                    "dropped": {"answer": _lat_tiers(False, True, False), "results_moved": ["R3"]},
                    "alone": {"answer": _lat_tiers(True, False, True), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "post-bankfull woody-debris bridge-pier backwater interaction (second_channel_past_plateau)",
                    "precedent": ["L42", "L36", "L17"],
                    "dropped": {"answer": _lat_tiers(False, False, True), "results_moved": ["R4"]},
                    "alone": {"answer": _lat_tiers(True, True, False), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, Canadian slash dates, legacy BC-B1..B6 crosswalk, DRAFT_2026 and distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {"step1": 25.0, "step2": 25.0, "step3": 25.0},
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }
    # Fitted-parameter perturbations (+-5% gamma1, +-0.02 rho, +-5% theta3) confirming 0 call flips
    pert_list = []
    for pname, d_g, d_r, d_t in [
        ("gamma1_plus_5pct", 1.05, 0.0, 1.0),
        ("gamma1_minus_5pct", 0.95, 0.0, 1.0),
        ("rho_plus_0p02", 1.0, 0.02, 1.0),
        ("rho_minus_0p02", 1.0, -0.02, 1.0),
        ("theta3_plus_5pct", 1.0, 0.0, 1.05),
        ("theta3_minus_5pct", 1.0, 0.0, 0.95),
    ]:
        t_pert = {}
        for b in order:
            bp = p1["basin_params"][b]
            h1_p = bp["alpha"] + bp["beta"] * bs[b]["q27"] - (p1["gamma_gt_ols"] * d_g) * bs[b]["d27"]
            s_r = bs[b]["s0_27"]
            for iv in bs[b]["i_seq_27"]:
                s_r = (p2["rho"] + d_r) * s_r + p2["eta"] * iv
            h2_p = p2["mu2"][b] + p2["kappa"] * s_r + p2["phi"] * bs[b]["i_seq_27"][-1]
            exc = max(0.0, bs[b]["f27"] - 100.0)
            h3_p = p3["mu3"][b] + p3["c1"] * min(bs[b]["f27"], 100.0) + p3["c2"] * exc + (p3["theta3"] * d_t) * bs[b]["w27"] * exc
            t_pert[b] = analysis.classify_basin(h1_p + h2_p + h3_p, res["line_cm"])
        pert_list.append({"name": pname, "answer": t_pert})

    effort["forcing"]["perturbations"] = pert_list
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    print(f"Wrote {FIGURES_PATH} and {EFFORT_PATH} (cart_flips={cart['n_flips']}/{cart['n_combos']}).")
    return res


if __name__ == "__main__":
    build_results()
