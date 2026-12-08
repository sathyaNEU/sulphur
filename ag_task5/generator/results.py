#!/usr/bin/env python3
"""Compute ag_task5 v2 figures.json and v6-compliant effort.json directly from blind analysis.py."""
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

    # Bands covering all 25 blind variants AND obeying the 3% Holistic Audit v6 floor (outward 2-dp rounding!)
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

    # 6 +/-5% component perturbations (> 2.5x variant family spread -> 0/6 flips!)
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

    cell_detail = {}
    for rank_i, c in enumerate(desc_order, 1):
        plan_c = data["cell_plan_2027"][c]
        s3_p = data["s3_plan_2027"][c]
        hrs_k = plan_c["planned_hours_2027"] / 1000.0
        # 2027 cell mean overhang & torque summary
        allocs_c = [a for a in data["s1_plan_2027"] if a["cell_id"] == c]
        th_c = sum(a["hours"] for a in allocs_c)
        mean_ml = sum(a["hours"] * a["mass_load"] for a in allocs_c) / th_c
        mean_ot = sum(a["hours"] * a["ovh_torque"] for a in allocs_c) / th_c
        mean_mh = sum(a["hours"] * a["eff_mh"] for a in allocs_c) / th_c
        mean_sh = sum(a["hours"] * a["shoulder"] for a in allocs_c) / th_c

        cell_detail[c] = dict(
            rank=rank_i,
            cell_name=data["cell_names"][c],
            planned_hours_2027=float(plan_c["planned_hours_2027"]),
            active_seats_dec_2026=int(plan_c["active_seats_dec_2026"]),
            planned_seats_2027=int(plan_c["planned_seats_2027"]),
            fixture_offset_2027_cm=float(data["fixtures_2027"][c]),
            mean_eff_mount_cm_2027=round(mean_mh, 2),
            mean_shoulder_cm_2027=round(mean_sh, 2),
            mean_mass_load_2027=round(mean_ml, 4),
            mean_ovh_torque_2027=round(mean_ot, 4),
            s1_msd_rate=round(s1_g[c], 2),
            s1_msd_exact=float(s1_g[c]),
            s1_band=s1_bands[c],
            s1_events_2027=round(s1_g[c] * hrs_k, 2),
            s2_attrition_pct=round(100.0 * res["s2_meta"]["q_cell"][c], 2),
            s2_cog_rate=round(s2_g[c], 2),
            s2_cog_exact=float(s2_g[c]),
            s2_band=s2_bands[c],
            s2_events_2027=round(s2_g[c] * hrs_k, 2),
            s3_work_type=s3_p["work_type"],
            s3_interlock=int(s3_p["interlock"]),
            s3_plc_steps=int(s3_p["plc_steps"]),
            s3_planned_date=s3_p["planned_date"],
            s3_slip_months=round(res["s3_meta"]["slips"].get(c, 0.0), 2),
            s3_legacy_share_2027=round(res["s3_meta"]["leg_fracs"][c], 4),
            s3_legacy_share_2027_pct=round(res["s3_meta"]["leg_fracs"][c] * 100.0, 2),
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

    r2_step1 = {c: round(s1_g[c], 2) for c in ("VALV-01", "PUMP-02", "GEAR-04")}
    r3_step2 = {c: round(s2_g[c], 2) for c in ("ACTU-03", "SENS-05")}
    r4_step3 = {c: round(s3_g[c], 2) for c in ("SEAL-07", "SENS-05")}

    # Build combined ofs_all route for effort.json routes/shortcuts table
    ofs_all_tot = {
        c: res["routes"]["ofs_S1"]["s1"][c] + res["routes"]["ofs_S2"]["s2"][c] + res["routes"]["ofs_S3"]["s3"][c]
        for c in cells
    }

    figures_payload = {
        "task": "ag_task5",
        "architecture": "v2",
        "organization": "Lindholmen Precision Assembly AB",
        "as_of": "2026-12-31",
        "threshold_rate": analysis.THRESHOLD_RATE,
        "days_per_month": analysis.DAYS_PER_MO,
        "days_in_2027": 365,
        "formula_constants": {"overhang_scale_cm": 10, "reach_ref_cm": 35, "cadence_ref_uph": 4, "mass_scale": 20, "rate_scale_hours": 1000},
        "s1_daily_max_diff": round(max(abs(res["variants"]["V_S1_daily_id_poisson"]["s1"][c] - s1_g[c]) for c in cells), 2),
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
                "beta_0": round(res["s1_meta"]["beta"][0], 4),
                "beta_m": round(res["s1_meta"]["beta"][1], 4),
                "beta_t": round(res["s1_meta"]["beta"][2], 4),
                "oot_med_shoulder_cm": round(data["controls"]["oot_med_shoulder_cm"], 1),
            },
            "s2": {
                "err_asym": round(res["s2_meta"]["curve"]["err_asym"], 4),
                "err_nov": round(res["s2_meta"]["curve"]["err_nov"], 4),
                "tau_shifts": round(res["s2_meta"]["curve"]["tau_shifts"], 2),
                "obs_shifts_per_month": round(res["s2_meta"]["obs_spm"], 2),
                "q_pool_pct": round(100.0 * res["s2_q_pool"], 2),
                "q_cell_pct": {c: round(100.0 * v, 2) for c, v in res["s2_meta"]["q_cell"].items()},
            },
            "s3": {
                "r_legacy": round(res["s3_meta"]["r_legacy"], 2),
                "r_dc": round(res["s3_meta"]["r_dc"], 2),
                "tooling_duty_ratio": round(data["controls"]["tooling_duty_ratio"], 4),
                "coef_intercept": round(res["s3_meta"]["coef"][0], 4),
                "coef_interlock": round(res["s3_meta"]["coef"][1], 4),
                "coef_plc": round(res["s3_meta"]["coef"][2], 4),
                "coef_interlock_plc": round(res["s3_meta"]["coef"][3], 4),
                "slip_seal_mo": round(res["s3_meta"]["slips"]["SEAL-07"], 2),
                "slip_sens_mo": round(res["s3_meta"]["slips"]["SENS-05"], 2),
                "plant_mean_slip_mo": round(res["s3_sh_meta"]["mean_all"], 2),
                "dc_worktype_mean_slip_mo": round(res["s3_sh_meta"]["wt_means"]["DC_NUTRUNNER_LINE"], 2),
            },
        },
        "cells": cell_detail,
        "falsification": {
            "f1_mae": {k: round(v, 2) for k, v in fal["f1_mae"].items()},
            "f2_mae": {k: round(v, 2) for k, v in fal["f2_mae"].items()},
            "f3_rmse_mo": {k: round(v, 2) for k, v in fal["f3_rmse_mo"].items()},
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
            {"id": "S1_VALV_msd_rate", "step": "Step1", "golden": round(s1_g["VALV-01"], 2), "band": s1_bands["VALV-01"]},
            {"id": "S1_PUMP_msd_rate", "step": "Step1", "golden": round(s1_g["PUMP-02"], 2), "band": s1_bands["PUMP-02"]},
            {"id": "S1_GEAR_msd_rate", "step": "Step1", "golden": round(s1_g["GEAR-04"], 2), "band": s1_bands["GEAR-04"]},
            {"id": "S2_ACTU_cog_rate", "step": "Step2", "golden": round(s2_g["ACTU-03"], 2), "band": s2_bands["ACTU-03"]},
            {"id": "S2_SENS_cog_rate", "step": "Step2", "golden": round(s2_g["SENS-05"], 2), "band": s2_bands["SENS-05"]},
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
                "title": "Projected 2027 musculoskeletal overexertion rate via individual operator-SKU overhead torque",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2027 cognitive assembly error rate via survivor-cohort attrition and learning curve",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 hand-arm tooling vibration incident rate via interlock-driven commissioning slippage",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 LPA raw factory archive (deduplicated MES & badge logs, legacy LPA-C1..C7 mapped, draft retrofits & distractors dropped)",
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
                "name": "Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours via individual operator-SKU overhead torque (Step 1)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "Step1",
                "figure": "r2_step1_msd_rate",
                "depends": ["R1"],
                "precedent": ["L09", "L39", "N14"],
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
                "name": "Projected 2027 hand-arm tooling vibration incident rate per 1,000 operator-hours via interlock x PLC commissioning slippage (Step 3)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "Step3",
                "figure": "r4_step3_vib_rate",
                "depends": ["R1"],
                "precedent": ["N03", "N22", "L46"],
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
                "name": "Native-unit 2026 held-out falsification composite error ratio (F1 stature-stratified MSD, F2 cell QA error, F3 retrofit slippage)",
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
                "sentence": "Musculoskeletal overexertion hazard spikes convexly with individual operator-to-SKU overhead lift torque above each operator's shoulder height, shifted by 2027 fixture elevations",
                "rescues": ["R2"],
            },
            {
                "sentence": "Cognitive assembly errors follow a cumulative-shift learning curve driven by cell-specific unrecorded attrition inferred from surviving badge cohorts against certification vintages",
                "rescues": ["R3"],
            },
            {
                "sentence": "Approved 2027 DC nutrunner commissioning dates slip steeply when electrical safety interlocks and multiple PLC revalidation steps are required",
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
                    "name": "Individual operator-to-SKU overhead lift torque and 2027 workstation fixture offsets",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L09", "L39", "N14"],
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
                    "name": "Electrical-interlock x PLC-revalidation tooling retrofit commissioning slippage",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["N03", "N22", "L46"],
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
                    "name": "Raw factory archive deduplication, legacy LPA-C1..C7 crosswalk, and draft project exclusion",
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
