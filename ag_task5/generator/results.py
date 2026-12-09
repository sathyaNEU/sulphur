#!/usr/bin/env python3
"""Compute ag_task5 v3 figures.json and v6-compliant effort.json directly from blind analysis.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _tier(rate):
    return "Mandatory Workstation Redesign" if rate >= analysis.THRESHOLD_RATE else "Routine Ergonomic Monitoring"


def _slate_list(tot_dict, cells):
    return [f"{c}: {_tier(tot_dict[c])}" for c in sorted(cells)]


def _band_with_floor(gold_val, vmin, vmax, floor_frac=0.03):
    fl = abs(gold_val) * floor_frac
    lo = min(vmin, gold_val - fl)
    hi = max(vmax, gold_val + fl)
    return [math.floor(float(lo) * 100.0) / 100.0, math.ceil(float(hi) * 100.0) / 100.0]


def compute_all(target_dir=None):
    res = analysis.run_all(target_dir or analysis.TARGET_DIR)
    data = res["data"]
    cells = data["cells"]
    s1_g, s2_g, s3_g, tot_g = res["s1_gold"], res["s2_gold"], res["s3_gold"], res["gold_tot"]
    g_slate = _slate_list(tot_g, cells)

    # Bands covering all blind variants AND obeying the 3% Holistic Audit v6 floor (outward 2-dp rounding!)
    s1_bands, s2_bands, s3_bands, tot_bands = {}, {}, {}, {}
    for c in cells:
        v1 = [v["s1"][c] for v in res["variants"].values()] + [s1_g[c]]
        v2 = [v["s2"][c] for v in res["variants"].values()] + [s2_g[c]]
        v3 = [v["s3"][c] for v in res["variants"].values()] + [s3_g[c]]
        vt = [v["tot"][c] for v in res["variants"].values()] + [tot_g[c]]
        s1_bands[c] = _band_with_floor(s1_g[c], min(v1), max(v1))
        s2_bands[c] = _band_with_floor(s2_g[c], min(v2), max(v2))
        s3_bands[c] = _band_with_floor(s3_g[c], min(v3), max(v3))
        tot_bands[c] = _band_with_floor(tot_g[c], min(vt), max(vt))

    # 6 +/-5% component perturbations -> 0/6 call flips
    perturbations = {}
    pert_rows = []
    for pname, mult in [
        ("S1_msd_-5pct", 0.95), ("S1_msd_+5pct", 1.05),
        ("S2_cog_-5pct", 0.95), ("S2_cog_+5pct", 1.05),
        ("S3_vib_-5pct", 0.95), ("S3_vib_+5pct", 1.05),
    ]:
        p1 = {c: s1_g[c] * (mult if pname.startswith("S1") else 1.0) for c in cells}
        p2 = {c: s2_g[c] * (mult if pname.startswith("S2") else 1.0) for c in cells}
        p3 = {c: s3_g[c] * (mult if pname.startswith("S3") else 1.0) for c in cells}
        ptot = {c: p1[c] + p2[c] + p3[c] for c in cells}
        pslate = _slate_list(ptot, cells)
        flips = [c for c in cells if _tier(ptot[c]) != _tier(tot_g[c])]
        perturbations[pname] = dict(flips=flips, n_flips=len(flips), tot={c: round(ptot[c], 2) for c in cells})
        pert_rows.append({"input": pname, "answer": pslate})

    desc_order = sorted(cells, key=lambda c: tot_g[c], reverse=True)
    redesign_cells = [c for c in desc_order if tot_g[c] >= analysis.THRESHOLD_RATE]
    monitoring_cells = [c for c in desc_order if tot_g[c] < analysis.THRESHOLD_RATE]
    min_margin_cell = min(cells, key=lambda c: abs(tot_g[c] - analysis.THRESHOLD_RATE))
    min_margin_val = round(abs(tot_g[min_margin_cell] - analysis.THRESHOLD_RATE), 2)

    r_dir = res["routes"]["direct"]
    r_rig = res["routes"]["rigorous"]
    lat = res["lattice"]
    fal = res["falsification"]
    tau_s1 = res["s1_meta"]["tau"]

    cell_detail = {}
    for rank_i, c in enumerate(desc_order, 1):
        plan_c = data["cell_plan_2027"][c]
        s1_p = data["s1_plan_2027"][c]
        s3_p = data["s3_plan_2027"][c]
        hrs_k = plan_c["planned_hours_2027"] / 1000.0
        f27_ss = analysis._plan_f_pre(s1_p, tau_s1, init_zero=False)
        mean_f2 = float(sum(x * x for x in f27_ss) / len(f27_ss))
        mean_f = float(sum(f27_ss) / len(f27_ss))

        leg_tools_c = [t for t in data["s3_active_fleet"] if t["cell_id"] == c and t["tool_generation"] == "LEGACY_PNEUMATIC"]
        mean_u0 = float(sum(t["cum_hours"] for t in leg_tools_c) / max(len(leg_tools_c), 1)) if leg_tools_c else 0.0

        cell_detail[c] = dict(
            rank=rank_i,
            cell_name=data["cell_names"][c],
            planned_hours_2027=float(plan_c["planned_hours_2027"]),
            active_seats_dec_2026=int(plan_c["active_seats_dec_2026"]),
            planned_seats_2027=int(plan_c["planned_seats_2027"]),
            planned_rotation_2027=plan_c["planned_rotation_code"],
            planned_workdays_2027=int(len(s1_p["days"])),
            daily_tonnes_2027=round(float(s1_p["w_target"]), 4),
            mean_f_pre_2027=round(mean_f, 4),
            mean_f_pre_sq_2027=round(mean_f2, 5),
            s1_msd_rate=round(s1_g[c], 2),
            s1_msd_exact=float(s1_g[c]),
            s1_band=s1_bands[c],
            s1_events_2027=round(s1_g[c] * hrs_k, 2),
            s2_attrition_pct=round(100.0 * res["s2_meta"]["q_cell"][c], 2),
            s2_cog_rate=round(s2_g[c], 2),
            s2_cog_exact=float(s2_g[c]),
            s2_band=s2_bands[c],
            s2_events_2027=round(s2_g[c] * hrs_k, 2),
            s3_policy=s3_p["policy"],
            s3_duty_2027=float(s3_p["duty_2027"]),
            s3_legacy_tools_dec26=int(s3_p["legacy_dec_2026"]),
            s3_dc_tools_dec26=int(s3_p["dc_dec_2026"]),
            s3_mean_legacy_u0_dec26=round(mean_u0, 1),
            s3_legacy_share_2027=round(res["s3_meta"]["leg_shares"][c], 5),
            s3_legacy_share_2027_pct=round(res["s3_meta"]["leg_shares"][c] * 100.0, 2),
            s3_vib_rate=round(s3_g[c], 2),
            s3_vib_exact=float(s3_g[c]),
            s3_band=s3_bands[c],
            s3_events_2027=round(s3_g[c] * hrs_k, 2),
            total_risk_rate=round(tot_g[c], 2),
            total_risk_exact=float(tot_g[c]),
            total_band=tot_bands[c],
            total_events_2027=round(tot_g[c] * hrs_k, 2),
            margin_vs_threshold=round(tot_g[c] - analysis.THRESHOLD_RATE, 2),
            designation=_tier(tot_g[c]),
            direct_s1=round(r_dir["s1"][c], 2),
            rigorous_s1=round(r_rig["s1"][c], 2),
            direct_s2=round(r_dir["s2"][c], 2),
            rigorous_s2=round(r_rig["s2"][c], 2),
            direct_s3=round(r_dir["s3"][c], 2),
            rigorous_s3=round(r_rig["s3"][c], 2),
            direct_total=round(r_dir["tot"][c], 2),
            rigorous_total=round(r_rig["tot"][c], 2),
        )

    r2_step1 = {c: round(s1_g[c], 2) for c in ("PUMP-02", "VALV-01", "GEAR-04")}
    r3_step2 = {c: round(s2_g[c], 2) for c in ("ACTU-03", "SEAL-07", "GEAR-04")}
    r4_step3 = {c: round(s3_g[c], 2) for c in ("SEAL-07", "SENS-05")}

    ofs_all_tot = {
        c: res["routes"]["ofs_S1"]["s1"][c] + res["routes"]["ofs_S2"]["s2"][c] + res["routes"]["ofs_S3"]["s3"][c]
        for c in cells
    }

    figures_payload = {
        "task": "ag_task5",
        "architecture": "v3",
        "organization": "Lindholmen Precision Assembly AB",
        "as_of": "2026-12-31",
        "threshold_rate": analysis.THRESHOLD_RATE,
        "rate_scale_hours": 1000,
        "days_in_2027": 365,
        "r1_mes_clean_rows": data["controls"]["mes_clean_rows"],
        "r2_step1_msd_rate": r2_step1,
        "r3_step2_cog_rate": r3_step2,
        "r4_step3_vib_rate": r4_step3,
        "r5_fal_composite": round(fal["composite_ratio"]["golden"], 2),
        "r6_designation_call": g_slate,
        "desc_order": desc_order,
        "redesign_cells": redesign_cells,
        "monitoring_cells": monitoring_cells,
        "min_margin_cell": min_margin_cell,
        "min_margin_val": min_margin_val,
        "controls": data["controls"],
        "fitted_params": {
            "s1": {
                "tau_days": round(float(res["s1_meta"]["tau"]), 2),
                "beta_0": round(float(res["s1_meta"]["beta"][0]), 4),
                "beta_w": round(float(res["s1_meta"]["beta"][1]), 4),
                "beta_f2": round(float(res["s1_meta"]["beta"][2]), 4),
                "f1_med_r5": fal["f1_med_r5"],
            },
            "s2": {
                "err_asym": round(res["s2_meta"]["curve"]["err_asym"], 4),
                "err_nov": round(res["s2_meta"]["curve"]["err_nov"], 4),
                "tau_shifts": round(res["s2_meta"]["curve"]["tau_shifts"], 2),
                "q_pool_pct": round(100.0 * res["s2_q_pool"], 2),
                "q_cell_pct": {c: round(100.0 * v, 2) for c, v in res["s2_meta"]["q_cell"].items()},
                "cell_spm_hist": {c: round(v, 2) for c, v in data["s2_cell_spm"].items()},
            },
            "s3": {
                "r_legacy": round(res["s3_meta"]["r_leg"], 3),
                "r_dc": round(res["s3_meta"]["r_dc"], 3),
                "weibull_k": round(res["s3_meta"]["k"], 3),
                "weibull_eta": round(res["s3_meta"]["eta"], 1),
                "const_lam_per_1k": round(res["s3_sh_meta"]["lam_const"] * 1000.0, 4),
                "uncensored_k": round(res["s3_sh_meta"]["ku"], 3),
                "uncensored_eta": round(res["s3_sh_meta"]["etau"], 1),
                "uncensored_mean_fail_h": round(res["s3_sh_meta"]["mean_fail_u"], 1),
                "f3_fleet25_n": fal["f3_fleet25_n"],
            },
        },
        "cells": cell_detail,
        "falsification": {
            "f1_mae": {k: round(v, 2) for k, v in fal["f1_mae"].items()},
            "f2_mae": {k: round(v, 2) for k, v in fal["f2_mae"].items()},
            "f3_rmse": {k: round(v, 3) for k, v in fal["f3_rmse"].items()},
            "composite_ratio": {k: round(v, 2) for k, v in fal["composite_ratio"].items()},
        },
        "cartesian": res["cartesian"],
        "perturbations_5pct": {
            "n_tests": 6,
            "n_flips": sum(p["n_flips"] for p in perturbations.values()),
            "detail": perturbations,
        },
        "n_variants": len(res["variants"]),
        "variants": {
            k: {
                "s1": {c: round(v["s1"][c], 2) for c in cells},
                "s2": {c: round(v["s2"][c], 2) for c in cells},
                "s3": {c: round(v["s3"][c], 2) for c in cells},
                "tot": {c: round(v["tot"][c], 2) for c in cells},
            }
            for k, v in res["variants"].items()
        },
        "lattice": {
            k: {"tot": {c: round(v["tot"][c], 2) for c in cells}}
            for k, v in lat.items()
        },
        "routes": {
            k: {
                "s1": {c: round(v["s1"][c], 2) for c in cells},
                "s2": {c: round(v["s2"][c], 2) for c in cells},
                "s3": {c: round(v["s3"][c], 2) for c in cells},
                "tot": {c: round(v["tot"][c], 2) for c in cells},
            }
            for k, v in res["routes"].items()
        },
        "graded_items": [
            {"id": "S1_PUMP_msd_rate", "step": "Step1", "golden": round(s1_g["PUMP-02"], 2), "band": s1_bands["PUMP-02"]},
            {"id": "S1_VALV_msd_rate", "step": "Step1", "golden": round(s1_g["VALV-01"], 2), "band": s1_bands["VALV-01"]},
            {"id": "S1_GEAR_msd_rate", "step": "Step1", "golden": round(s1_g["GEAR-04"], 2), "band": s1_bands["GEAR-04"]},
            {"id": "S2_ACTU_cog_rate", "step": "Step2", "golden": round(s2_g["ACTU-03"], 2), "band": s2_bands["ACTU-03"]},
            {"id": "S2_SEAL_cog_rate", "step": "Step2", "golden": round(s2_g["SEAL-07"], 2), "band": s2_bands["SEAL-07"]},
            {"id": "S2_GEAR_cog_rate", "step": "Step2", "golden": round(s2_g["GEAR-04"], 2), "band": s2_bands["GEAR-04"]},
            {"id": "S3_SEAL_vib_rate", "step": "Step3", "golden": round(s3_g["SEAL-07"], 2), "band": s3_bands["SEAL-07"]},
            {"id": "S3_SENS_vib_rate", "step": "Step3", "golden": round(s3_g["SENS-05"], 2), "band": s3_bands["SENS-05"]},
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    effort_payload = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Projected 2027 musculoskeletal overexertion rate via multi-day biomechanical fatigue carryover",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2027 cognitive assembly error rate via survivor-cohort attrition and learning curve",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 hand-arm tooling incident rate via right-censored Weibull wear-out conversion",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 LPA raw factory archive (deduplicated MES & badge logs, legacy LPA-C1..C7 mapped, draft plans & distractors dropped)",
                "graded_as": "Step-by-Step",
                "figure": "r1_mes_clean_rows",
                "depends": [],
                "golden": data["controls"]["mes_clean_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["mes_raw_rows"],
                    "careful": data["controls"]["mes_clean_rows"],
                    "thorough": data["controls"]["mes_clean_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours via multi-day biomechanical fatigue carryover (Step 1)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "Step1",
                "figure": "r2_step1_msd_rate",
                "depends": ["R1"],
                "precedent": ["L60", "N03", "L39"],
                "golden": r2_step1,
                "bands": {c: s1_bands[c] for c in r2_step1},
                "passes": {
                    "quick": {c: round(r_dir["s1"][c], 2) for c in r2_step1},
                    "careful": {c: round(r_rig["s1"][c], 2) for c in r2_step1},
                    "thorough": r2_step1,
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 cognitive assembly error rate per 1,000 operator-hours via survivor-cohort cell attrition and learning curve (Step 2)",
                "graded_as": "Step 2 (Ask 2)",
                "step": "Step2",
                "figure": "r3_step2_cog_rate",
                "depends": ["R1"],
                "precedent": ["L14", "L12", "L60"],
                "golden": r3_step2,
                "bands": {c: s2_bands[c] for c in r3_step2},
                "passes": {
                    "quick": {c: round(r_dir["s2"][c], 2) for c in r3_step2},
                    "careful": {c: round(r_rig["s2"][c], 2) for c in r3_step2},
                    "thorough": r3_step2,
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 hand-arm tooling incident rate per 1,000 operator-hours via right-censored Weibull wear-out DC conversion (Step 3)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "Step3",
                "figure": "r4_step3_vib_rate",
                "depends": ["R1"],
                "precedent": ["N11", "N13", "L46"],
                "golden": r4_step3,
                "bands": {c: s3_bands[c] for c in r4_step3},
                "passes": {
                    "quick": {c: round(r_dir["s3"][c], 2) for c in r4_step3},
                    "careful": {c: round(r_rig["s3"][c], 2) for c in r4_step3},
                    "thorough": r4_step3,
                },
            },
            {
                "id": "R5",
                "name": "Native-unit 2026 held-out falsification composite error ratio (F1 cell x prior-load MSD, F2 cell QA error, F3 tool age-quartile removal)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L46"],
                "golden": round(fal["composite_ratio"]["golden"], 2),
                "band": [0.0, 1.80],
                "partly": [1.80, 2.50],
                "passes": {
                    "quick": round(fal["composite_ratio"]["direct"], 2),
                    "careful": round(fal["composite_ratio"]["rigorous"], 2),
                    "thorough": round(fal["composite_ratio"]["golden"], 2),
                },
            },
            {
                "id": "R6",
                "name": "Seven-cell 2027 Mandatory Workstation Redesign versus Routine Ergonomic Monitoring designations against the 20.00 threshold",
                "graded_as": "Recommendation",
                "figure": "r6_designation_call",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L60"],
                "golden": g_slate,
                "exact": True,
                "passes": {
                    "quick": _slate_list(r_dir["tot"], cells),
                    "careful": _slate_list(r_rig["tot"], cells),
                    "thorough": g_slate,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Musculoskeletal overexertion hazard accumulates convexly from residual biomechanical fatigue carried across consecutive heavy-load shifts with exponential rest-day tissue recovery when 2027 crew rotations shift under flat daily loads",
                "rescues": ["R2"],
            },
            {
                "sentence": "Cognitive assembly errors follow a cumulative-shift learning curve driven by cell-specific unrecorded attrition inferred from surviving badge cohorts against certification vintages",
                "rescues": ["R3"],
            },
            {
                "sentence": "Under replace-on-removal DC nutrunner modernization, each serialized pneumatic wrench converts upon wear-out failure governed by right-censored Weibull survival over cumulative operating hours and 2027 station duty",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_slate, "golden": True},
            {"name": "direct", "answer": _slate_list(r_dir["tot"], cells)},
            {"name": "rigorous", "answer": _slate_list(r_rig["tot"], cells)},
            {"name": "ofs_all", "answer": _slate_list(ofs_all_tot, cells)},
            {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["tot"], cells)},
            {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["tot"], cells)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": k, "answer": _slate_list(v["tot"], cells)}
                for k, v in res["variants"].items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _slate_list(r_dir["tot"], cells)},
                {"name": "rigorous", "answer": _slate_list(r_rig["tot"], cells)},
                {"name": "ofs_all", "answer": _slate_list(ofs_all_tot, cells)},
                {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["tot"], cells)},
                {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["tot"], cells)},
                {"name": "hedge", "answer": _slate_list(res["routes"]["hedge"]["tot"], cells)},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_slate,
            "reflex_route": {"answer": _slate_list(r_rig["tot"], cells)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Multi-day exponential-recovery biomechanical fatigue carryover across 2027 crew shift calendars",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L60", "N03", "L39"],
                    "dropped": {
                        "answer": _slate_list(lat["S1"]["tot"], cells),
                        "results_moved": ["R2", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S2+S3"]["tot"], cells),
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Cell-specific survivor-cohort attrition feeding cumulative-shift learning curve",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L14", "L12", "L60"],
                    "dropped": {
                        "answer": _slate_list(lat["S2"]["tot"], cells),
                        "results_moved": ["R3", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S3"]["tot"], cells),
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Right-censored Weibull wear-out survival governing replace-on-removal DC nutrunner conversion",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["N11", "N13", "L46"],
                    "dropped": {
                        "answer": _slate_list(lat["S3"]["tot"], cells),
                        "results_moved": ["R4", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S2"]["tot"], cells),
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "R1_clean",
                    "name": "Raw factory archive deduplication, legacy LPA-C1..C7 crosswalk, and draft plan exclusion",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(
        f"Wrote {FIGURES_PATH} and {EFFORT_PATH} "
        f"(REDESIGN={redesign_cells}, MONITORING={monitoring_cells}, min_margin={min_margin_cell} {min_margin_val:.2f}, "
        f"cart_flips={res['cartesian']['n_flips']}/{res['cartesian']['n_combos']})."
    )
    return figures_payload, effort_payload


if __name__ == "__main__":
    compute_all()
