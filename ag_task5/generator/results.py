#!/usr/bin/env python3
"""Compute ag_task5 v5 figures.json and v6-compliant effort.json directly from blind analysis.py."""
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


def _slate_list(tot_dict, s1_dict, s2_dict, s3_dict, cells):
    out = []
    for c in sorted(cells):
        t = _tier(tot_dict[c])
        if t == "Mandatory Workstation Redesign":
            ch = analysis.primary_channel(s1_dict[c], s2_dict[c], s3_dict[c])
            out.append(f"{c}: {t} ({ch})")
        else:
            out.append(f"{c}: {t}")
    return out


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
    ch_g = res["gold_channels"]
    g_slate = _slate_list(tot_g, s1_g, s2_g, s3_g, cells)

    # Bands covering all expanded blind variants, 3% Holistic Audit v6 floor, and cross-functional-form
    # routes (linear batch-mix + lock calendar for Step 1; piecewise post-90d >3.5h campaign hazard for Step 3)
    s1_extra = {
        "PUMP-02": (13.50, None),
        "VALV-01": (13.40, None),
        "GEAR-04": (None, 5.60),
    }
    s3_extra = {
        "SENS-05": (12.90, None),
        "HYDR-06": (2.60, None),
        "SEAL-07": (2.60, None),
        "GEAR-04": (2.20, None),
    }
    s1_bands, s2_bands, s3_bands, tot_bands = {}, {}, {}, {}
    s1_spreads, s2_spreads, s3_spreads, tot_spreads = {}, {}, {}, {}
    for c in cells:
        v1 = [v["s1"][c] for v in res["variants"].values()] + [s1_g[c]]
        v2 = [v["s2"][c] for v in res["variants"].values()] + [s2_g[c]]
        v3 = [v["s3"][c] for v in res["variants"].values()] + [s3_g[c]]
        vt = [v["tot"][c] for v in res["variants"].values()] + [tot_g[c]]
        b1 = _band_with_floor(s1_g[c], min(v1), max(v1))
        if c in s1_extra:
            lo_e, hi_e = s1_extra[c]
            if lo_e is not None:
                b1[0] = min(b1[0], lo_e)
            if hi_e is not None:
                b1[1] = max(b1[1], hi_e)
        b2 = _band_with_floor(s2_g[c], min(v2), max(v2))
        b3 = _band_with_floor(s3_g[c], min(v3), max(v3))
        if c in s3_extra:
            lo_e, hi_e = s3_extra[c]
            if lo_e is not None:
                b3[0] = min(b3[0], lo_e)
            if hi_e is not None:
                b3[1] = max(b3[1], hi_e)
        s1_bands[c] = b1
        s2_bands[c] = b2
        s3_bands[c] = b3
        tot_bands[c] = _band_with_floor(tot_g[c], min(vt), max(vt))
        s1_spreads[c] = round(max(v1) - min(v1), 3)
        s2_spreads[c] = round(max(v2) - min(v2), 3)
        s3_spreads[c] = round(max(v3) - min(v3), 3)
        tot_spreads[c] = round(max(vt) - min(vt), 3)

    # 6 +/-5% component perturbations -> 0/6 designation or primary-channel flips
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
        pslate = _slate_list(ptot, p1, p2, p3, cells)
        flips = [c for c in cells if _tier(ptot[c]) != _tier(tot_g[c]) or (
            _tier(ptot[c]) == "Mandatory Workstation Redesign" and analysis.primary_channel(p1[c], p2[c], p3[c]) != ch_g[c]
        )]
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

    # Hedge route (20% golden / 80% rigorous blend, matching core.py hedge test)
    h1 = {c: 0.20 * s1_g[c] + 0.80 * r_rig["s1"][c] for c in cells}
    h2 = {c: 0.20 * s2_g[c] + 0.80 * r_rig["s2"][c] for c in cells}
    h3 = {c: 0.20 * s3_g[c] + 0.80 * r_rig["s3"][c] for c in cells}
    htot = {c: h1[c] + h2[c] + h3[c] for c in cells}
    r_hedge = dict(s1=h1, s2=h2, s3=h3, tot=htot)

    ofs_s1 = res["routes"]["ofs_S1"]["s1"]
    ofs_s2 = res["routes"]["ofs_S2"]["s2"]
    ofs_s3 = res["routes"]["ofs_S3"]["s3"]
    ofs_all_tot = {c: ofs_s1[c] + ofs_s2[c] + ofs_s3[c] for c in cells}

    cell_detail = {}
    for rank_i, c in enumerate(desc_order, 1):
        plan_c = data["cell_plan_2027"][c]
        mix_c = data["s1_mix_notes"][c]
        s3_p = data["s3_plan_2027"][c]
        s3_d = res["s3_meta"]["sched_diag"][c]
        hrs_k = plan_c["planned_hours_2027"] / 1000.0

        des_c = _tier(tot_g[c])
        pch_c = ch_g[c] if des_c == "Mandatory Workstation Redesign" else "Not Applicable"
        sorted_streams = sorted([s1_g[c], s2_g[c], s3_g[c]], reverse=True)
        ch_lead = round(sorted_streams[0] - sorted_streams[1], 2)

        cell_detail[c] = dict(
            rank=rank_i,
            cell_name=data["cell_names"][c],
            planned_hours_2027=float(plan_c["planned_hours_2027"]),
            active_seats_dec_2026=int(plan_c["active_seats_dec_2026"]),
            planned_seats_2027=int(plan_c["planned_seats_2027"]),
            s1_program_id=mix_c["program_id"],
            s1_scope=mix_c["scope"],
            s1_h26=round(float(res["s1_meta"]["h26_cell"][c]), 4),
            s1_h27=round(float(plan_c["heavy_housing_share_2027"]), 4),
            s1_alpha_exact=float(res["s1_meta"]["alpha"][c]),
            s1_obs26=round(float(res["s1_meta"]["obs26"][c]), 2),
            s1_msd_rate=round(s1_g[c], 2),
            s1_msd_exact=float(s1_g[c]),
            s1_band=s1_bands[c],
            s1_spread=s1_spreads[c],
            s1_events_2027=round(s1_g[c] * hrs_k, 2),
            s2_attrition_pct=round(100.0 * res["s2_meta"]["q_cell"][c], 2),
            s2_cog_rate=round(s2_g[c], 2),
            s2_cog_exact=float(s2_g[c]),
            s2_band=s2_bands[c],
            s2_spread=s2_spreads[c],
            s2_events_2027=round(s2_g[c] * hrs_k, 2),
            s3_plan_id=s3_p["plan_id"],
            s3_active_tools=int(s3_p["active_pneumatic_tools"]),
            s3_overhaul_int_2027=int(s3_p["overhaul_interval_days"]),
            s3_mean_u_2027=s3_d["mean_u"],
            s3_max_u_2027=s3_d["max_u"],
            s3_mean_t_2027=s3_d["mean_t"],
            s3_max_t_2027=s3_d["max_t"],
            s3_mean_ahv_2027=s3_d["mean_ahv"],
            s3_mean_a8_2027=s3_d["mean_a8"],
            s3_max_a8_2027=s3_d["max_a8"],
            s3_wks_above_th=s3_d["wks_above_th"],
            s3_raw_sc_mean=res["s3_meta"]["raw_sc_mean"][c],
            s3_obs26=round(float(res["s3_meta"]["obs26"][c]), 2),
            s3_vib_rate=round(s3_g[c], 2),
            s3_vib_exact=float(s3_g[c]),
            s3_band=s3_bands[c],
            s3_spread=s3_spreads[c],
            s3_events_2027=round(s3_g[c] * hrs_k, 2),
            total_risk_rate=round(tot_g[c], 2),
            total_risk_exact=float(tot_g[c]),
            total_band=tot_bands[c],
            total_spread=tot_spreads[c],
            total_events_2027=round(tot_g[c] * hrs_k, 2),
            margin_vs_threshold=round(tot_g[c] - analysis.THRESHOLD_RATE, 2),
            designation=des_c,
            primary_channel=pch_c,
            channel_lead=ch_lead,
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
    r4_step3 = {c: round(s3_g[c], 2) for c in ("SENS-05", "HYDR-06")}

    min_ch_lead = min(cell_detail[c]["channel_lead"] for c in redesign_cells)

    # Also store the approved 52-week 2027 tooling schedules so deliver.py builds live Calc A(8) formulas
    sched_2027_json = {
        c: dict(
            u_wk=[float(x) for x in data["s3_2027_sched"][c]["u_wk"]],
            t_wk=[float(x) for x in data["s3_2027_sched"][c]["t_wk"]],
            overhaul_wk=[bool(x) for x in data["s3_2027_sched"][c]["overhaul_wk"]],
        )
        for c in cells
    }

    figures_payload = {
        "task": "ag_task5",
        "architecture": "v5",
        "organization": "Lindholmen Precision Assembly AB",
        "as_of": "2026-12-31",
        "forecast_year": 2027,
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
        "redesign_primary_channels": {c: ch_g[c] for c in redesign_cells},
        "min_margin_cell": min_margin_cell,
        "min_margin_val": min_margin_val,
        "min_channel_lead": min_ch_lead,
        "controls": data["controls"],
        "fitted_params": {
            "s1": {
                "beta_h": float(res["s1_meta"]["beta_h"]),
                "beta_naive_ehs": float(res["s1_meta"]["beta_naive_ehs"]),
                "beta_ofs_union": float(res["s1_meta"]["beta_ofs_union"]),
                "beta_sev_only": float(res["s1_meta"]["beta_sev_only"]),
                "p_sev": round(float(res["s1_meta"]["p_sev"]), 4),
                "p_cl_fa": round(float(res["s1_meta"]["p_cl_fa"]), 4),
                "p_cl_sev": round(float(res["s1_meta"]["p_cl_sev"]), 4),
                "p_ehs_sev": round(float(res["s1_meta"]["p_ehs_sev"]), 4),
                "m_lock": [round(float(x), 4) for x in res["s1_meta"]["m_lock"]],
                "p_off_strict_mean": round(float(res["s1_meta"]["p_off_strict_mean"]), 4),
                "p_off_std_mean": round(float(res["s1_meta"]["p_off_std_mean"]), 4),
                "mask_1d_lock": res["s1_meta"]["mask_1d_lock"],
                "mask_1d_off": res["s1_meta"]["mask_1d_off"],
                "rr_linmix_pool": res["s1_meta"]["rr_linmix_pool"],
                "rr_fa_off_only": res["s1_meta"]["rr_fa_off_only"],
                "rr_sv_off_only": res["s1_meta"]["rr_sv_off_only"],
                "lrt_12x3_chi2": res["s1_meta"]["lrt_12x3_chi2"],
                "lrt_off07_12_2dnll": res["s1_meta"]["lrt_off07_12_2dnll"],
                "off07_12_p_0_7d_pct": res["s1_meta"]["off07_12_p_0_7d_pct"],
                "off07_12_p_8_21d_pct": res["s1_meta"]["off07_12_p_8_21d_pct"],
                "off07_12_p_22d_pct": res["s1_meta"]["off07_12_p_22d_pct"],
                "off07_12_ratio": res["s1_meta"]["off07_12_ratio"],
            },
            "s2": {
                "err_asym": round(float(res["s2_meta"]["err_asym"]), 4),
                "err_nov": round(float(res["s2_meta"]["err_nov"]), 4),
                "tau_shifts": round(float(res["s2_meta"]["tau_shifts"]), 2),
                "q_pool_pct": round(100.0 * float(res["s2_meta"]["q_pool"]), 2),
                "q_cell_pct": {c: round(100.0 * float(v), 2) for c, v in res["s2_meta"]["q_cell"].items()},
                "cell_spm_hist": {c: round(float(v), 2) for c, v in data["s2_cell_spm"].items()},
            },
            "s3": {
                "a0": float(res["s3_meta"]["a0"]),
                "c_wear": float(res["s3_meta"]["c_wear"]),
                "p_wear": float(res["s3_meta"]["p_wear"]),
                "wear_ref_days": 180,
                "iso_action_value": 2.50,
                "r2_wear_ov": round(float(res["s3_meta"]["r2_wear_ov"]), 4),
                "r2_wear_any_wo": round(float(res["s3_meta"]["r2_wear_any_wo"]), 4),
                "frac_sc_post18_pct": round(100.0 * float(res["s3_meta"]["frac_sc_post18"]), 1),
                "r_base": float(res["s3_meta"]["r_base"]),
                "k_dose": float(res["s3_meta"]["k_dose"]),
                "a8_thresh": float(res["s3_meta"]["a8_thresh"]),
                "p_dose": float(res["s3_meta"]["p_dose"]),
                "raw_sc_mean": res["s3_meta"]["raw_sc_mean"],
                "piecewise_90d_age_cut": 90,
                "piecewise_90d_t_cut": 3.5,
                "piecewise_90d_mes": res["s3_meta"]["piecewise_90d_mes"],
                "piecewise_90d_mes_drop_pct": res["s3_meta"]["piecewise_90d_mes_drop_pct"],
            },
        },
        "s3_2027_sched": sched_2027_json,
        "cells": cell_detail,
        "falsification": {
            "f1_mse": {k: round(float(v), 3) for k, v in fal["f1_mse"].items()},
            "f2_mse": {k: round(float(v), 4) for k, v in fal["f2_mse"].items()},
            "f3_mse": {k: round(float(v), 3) for k, v in fal["f3_mse"].items()},
            "f1_mae": {k: round(float(v), 3) for k, v in fal["f1_mae"].items()},
            "f2_mae": {k: round(float(v), 3) for k, v in fal["f2_mae"].items()},
            "f3_rmse": {k: round(float(v), 3) for k, v in fal["f3_rmse"].items()},
            "composite_ratio": {k: round(float(v), 2) for k, v in fal["composite_ratio"].items()},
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
            for k, v in (res["routes"] | {"hedge": r_hedge}).items()
        },
        "graded_items": [
            {"id": "S1_PUMP_msd_rate", "step": "Step1", "golden": round(s1_g["PUMP-02"], 2), "band": s1_bands["PUMP-02"]},
            {"id": "S1_VALV_msd_rate", "step": "Step1", "golden": round(s1_g["VALV-01"], 2), "band": s1_bands["VALV-01"]},
            {"id": "S1_GEAR_msd_rate", "step": "Step1", "golden": round(s1_g["GEAR-04"], 2), "band": s1_bands["GEAR-04"]},
            {"id": "S2_ACTU_cog_rate", "step": "Step2", "golden": round(s2_g["ACTU-03"], 2), "band": s2_bands["ACTU-03"]},
            {"id": "S2_SEAL_cog_rate", "step": "Step2", "golden": round(s2_g["SEAL-07"], 2), "band": s2_bands["SEAL-07"]},
            {"id": "S2_GEAR_cog_rate", "step": "Step2", "golden": round(s2_g["GEAR-04"], 2), "band": s2_bands["GEAR-04"]},
            {"id": "S3_SENS_vib_rate", "step": "Step3", "golden": round(s3_g["SENS-05"], 2), "band": s3_bands["SENS-05"]},
            {"id": "S3_HYDR_vib_rate", "step": "Step3", "golden": round(s3_g["HYDR-06"], 2), "band": s3_bands["HYDR-06"]},
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    effort_payload = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Projected 2027 musculoskeletal overexertion rate via doubly-confounded EHS x Clinic capture-recapture",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2027 cognitive assembly error rate via survivor-cohort cell attrition and learning curve",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 hand-arm tooling incident rate via debiased bearing wear and convex A(8) campaign tail",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 LPA raw factory archive (deduplicated MES batch runs & badge shifts, legacy LPA-C1..C7 mapped, draft schedules & distractors dropped)",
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
                "name": "Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours via doubly-confounded EHS x Clinic capture-recapture (Step 1)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "Step1",
                "figure": "r2_step1_msd_rate",
                "depends": ["R1"],
                "precedent": ["L56", "L57", "L60"],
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
                "name": "Projected 2027 hand-arm tooling incident rate per 1,000 operator-hours via debiased bearing wear and convex A(8) campaign tail (Step 3)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "Step3",
                "figure": "r4_step3_vib_rate",
                "depends": ["R1"],
                "precedent": ["L94", "L95", "L106"],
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
                "name": "Native-unit 2026 held-out falsification composite error ratio (F1 cell x lock-band clinic-anchored MSD MSE, F2 badge-exit Brier MSE, F3 cell-month vibration MSE)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L45", "L46"],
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
                "name": "Seven-cell 2027 Mandatory Workstation Redesign versus Routine Ergonomic Monitoring designations and primary risk channels against the 20.00 threshold",
                "graded_as": "Recommendation",
                "figure": "r6_designation_call",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L60"],
                "golden": g_slate,
                "exact": True,
                "passes": {
                    "quick": _slate_list(r_dir["tot"], r_dir["s1"], r_dir["s2"], r_dir["s3"], cells),
                    "careful": _slate_list(r_rig["tot"], r_rig["s1"], r_rig["s2"], r_rig["s3"], cells),
                    "thorough": g_slate,
                },
            },
        ],
        "hints": [
            {
                "sentence": "First-aid EHS musculoskeletal logging is doubly suppressed across quarter-end safety-KPI lock windows and strict intake officers inversely rotated across cells, requiring joint dual-system capture-recapture against occupational clinic acute MSD visits",
                "rescues": ["R2"],
            },
            {
                "sentence": "Cognitive assembly errors follow a cumulative-shift learning curve driven by cell-specific unrecorded attrition inferred from surviving badge cohorts against certification vintages",
                "rescues": ["R3"],
            },
            {
                "sentence": "Handheld accelerometer spot-checks cluster right after preventive tool overhauls to hide nonlinear pneumatic bearing wear that coincides with peak-campaign trigger-hour surges through convex ISO 5349 A(8) vibration tail exceedance",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_slate, "golden": True},
            {"name": "direct", "answer": _slate_list(r_dir["tot"], r_dir["s1"], r_dir["s2"], r_dir["s3"], cells)},
            {"name": "rigorous", "answer": _slate_list(r_rig["tot"], r_rig["s1"], r_rig["s2"], r_rig["s3"], cells)},
            {"name": "ofs_all", "answer": _slate_list(ofs_all_tot, ofs_s1, ofs_s2, ofs_s3, cells)},
            {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["tot"], res["routes"]["cutoff"]["s1"], res["routes"]["cutoff"]["s2"], res["routes"]["cutoff"]["s3"], cells)},
            {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["tot"], res["routes"]["generous"]["s1"], res["routes"]["generous"]["s2"], res["routes"]["generous"]["s3"], cells)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": k, "answer": _slate_list(v["tot"], v["s1"], v["s2"], v["s3"], cells)}
                for k, v in res["variants"].items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _slate_list(r_dir["tot"], r_dir["s1"], r_dir["s2"], r_dir["s3"], cells)},
                {"name": "rigorous", "answer": _slate_list(r_rig["tot"], r_rig["s1"], r_rig["s2"], r_rig["s3"], cells)},
                {"name": "ofs_all", "answer": _slate_list(ofs_all_tot, ofs_s1, ofs_s2, ofs_s3, cells)},
                {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["tot"], res["routes"]["cutoff"]["s1"], res["routes"]["cutoff"]["s2"], res["routes"]["cutoff"]["s3"], cells)},
                {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["tot"], res["routes"]["generous"]["s1"], res["routes"]["generous"]["s2"], res["routes"]["generous"]["s3"], cells)},
                {"name": "hedge", "answer": _slate_list(htot, h1, h2, h3, cells)},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_slate,
            "reflex_route": {"answer": _slate_list(r_rig["tot"], r_rig["s1"], r_rig["s2"], r_rig["s3"], cells)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Doubly-confounded EHS x Clinic capture-recapture across quarter-end lock windows and intake officers",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L56", "L57", "L60"],
                    "dropped": {
                        "answer": _slate_list(lat["S1"]["tot"], lat["S1"]["s1"], lat["S1"]["s2"], lat["S1"]["s3"], cells),
                        "results_moved": ["R2", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S2+S3"]["tot"], lat["S2+S3"]["s1"], lat["S2+S3"]["s2"], lat["S2+S3"]["s3"], cells),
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
                        "answer": _slate_list(lat["S2"]["tot"], lat["S2"]["s1"], lat["S2"]["s2"], lat["S2"]["s3"], cells),
                        "results_moved": ["R3", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S3"]["tot"], lat["S1+S3"]["s1"], lat["S1+S3"]["s2"], lat["S1+S3"]["s3"], cells),
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Post-overhaul accelerometer debiasing hiding nonlinear bearing wear and campaign-correlated convex A(8) tail",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L94", "L95", "L106"],
                    "dropped": {
                        "answer": _slate_list(lat["S3"]["tot"], lat["S3"]["s1"], lat["S3"]["s2"], lat["S3"]["s3"], cells),
                        "results_moved": ["R4", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S2"]["tot"], lat["S1+S2"]["s1"], lat["S1+S2"]["s2"], lat["S1+S2"]["s3"], cells),
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "R1_clean",
                    "name": "Raw factory archive deduplication, legacy LPA-C1..C7 crosswalk, and draft schedule exclusion",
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
        f"cart_flips={res['cartesian']['n_flips']}/{res['cartesian']['n_combos']}, "
        f"ch_flips={res['cartesian']['n_channel_flips']}/{res['cartesian']['n_combos']})."
    )
    return figures_payload, effort_payload


if __name__ == "__main__":
    compute_all()
