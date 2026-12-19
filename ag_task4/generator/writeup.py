#!/usr/bin/env python3
"""ag_task4/generator/writeup.py -- Figures, Effort, Metadata, and Submission Emitter for Basel-Nordwestschweiz (v6)."""
import json
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import core  # noqa: E402
import goldens  # noqa: E402


def _r1(v):
    return round(float(v), 1)


def _r2(v):
    return round(float(v), 2)


def _r3(v):
    return round(float(v), 3)


def _r0(v):
    return int(round(float(v)))


def _sched_str(kn):
    p1 = ", ".join(kn["phase1"]) if kn["phase1"] else "None"
    p2 = ", ".join(kn["phase2"]) if kn["phase2"] else "None"
    df = ", ".join(kn["defer"]) if kn["defer"] else "None"
    return f"Phase 1: {p1}; Phase 2: {p2}; Defer: {df}"


def emit_all(out_root, pack_meta=None, golden_meta=None):
    gen_dir = os.path.join(out_root, "generator")
    os.makedirs(gen_dir, exist_ok=True)

    bundle = golden_meta["bundle"] if golden_meta else goldens._compute_bundle(tdir=os.path.join(out_root, "target"))
    uni = bundle["uni"]
    diag = bundle["diag"]
    bands = bundle["bands"]
    gk = diag["gold_knap"]
    corrs = {r["corridor"]: r for r in bundle["corridors_table"]}

    g_s1, g_s2, g_s3 = diag["gold_s1"], diag["gold_s2"], diag["gold_s3"]
    r_s1, r_s2, r_s3 = diag["rig_s1"], diag["rig_s2"], diag["rig_s3"]
    h_s1, h_s2, h_s3 = diag["h_s1"], diag["h_s2"], diag["h_s3"]
    ofs_s1, ofs_s2, ofs_s3 = diag["ofs_s1"], diag["ofs_s2"], diag["ofs_s3"]

    # 6 explicit, reproducible Valid Routes (2 per step, exact formulas stated in Alternatives Box!)
    v1_chi2, _ = core.evaluate_step1_od(uni, mode="chi2_gls")
    v1_hell, _ = core.evaluate_step1_od(uni, mode="hellinger")
    v2_step05, _ = core.evaluate_step2_taktfahrplan(uni, mode="golden", step_min=0.5)
    v2_buf02, _ = core.evaluate_step2_taktfahrplan(uni, mode="golden", safety_min=0.20)
    a0_est = diag["s3_a0_hat"]
    v3_step, _ = core.evaluate_step3_cofin(uni, mode="golden_step", a_cut=a0_est)
    v3_probit, _ = core.evaluate_step3_cofin(uni, mode="golden_step", a_cut=a0_est, link="probit")

    # Golden graded figures
    f1a = _r0(g_s1["Rheinfelden"])
    f1b = _r0(g_s1["Ergolz"])
    f1c = _r0(g_s1["Leimental"])
    f2a = _r2(g_s2["Birstal"])
    f2b = _r2(g_s2["Rheinfelden"])
    f2c = _r2(g_s2["Ergolz"])
    f3a = _r1(g_s3["Laufental"])
    f3b = _r1(g_s3["Ergolz"])
    f3c = _r1(g_s3["Birstal"])

    b1a = (_r0(bands["F1a_Rheinfelden_trips"][0]), _r0(bands["F1a_Rheinfelden_trips"][1]))
    b1b = (_r0(bands["F1b_Ergolz_trips"][0]), _r0(bands["F1b_Ergolz_trips"][1]))
    b1c = (_r0(bands["F1c_Leimental_trips"][0]), _r0(bands["F1c_Leimental_trips"][1]))
    b2a = (_r2(bands["F2a_Birstal_dT"][0]), _r2(bands["F2a_Birstal_dT"][1]))
    b2b = (_r2(bands["F2b_Rheinfelden_dT"][0]), _r2(bands["F2b_Rheinfelden_dT"][1]))
    b2c = (_r2(bands["F2c_Ergolz_dT"][0]), _r2(bands["F2c_Ergolz_dT"][1]))
    b3a = (_r1(bands["F3a_Laufental_cofin"][0]), _r1(bands["F3a_Laufental_cofin"][1]))
    b3b = (_r1(bands["F3b_Ergolz_cofin"][0]), _r1(bands["F3b_Ergolz_cofin"][1]))
    b3c = (_r1(bands["F3c_Birstal_cofin"][0]), _r1(bands["F3c_Birstal_cofin"][1]))

    gold_sched_str = _sched_str(gk)
    p1_util_pct = _r1(100.0 * gk["p1_cap_mchf"] / core.PHASE1_CAPEX_CAP_MCHF)
    p2_util_pct = _r1(100.0 * gk["p2_cap_mchf"] / core.PHASE2_CAPEX_CAP_MCHF)
    p1_npv = sum(corrs[c]["npv_mchf"] for c in gk["phase1"])
    p2_npv = sum(corrs[c]["npv_mchf"] for c in gk["phase2"])
    p2_disc_npv = core.PHASE2_DEFERRAL_FACTOR * p2_npv
    spv_obs_gap = _r3(bundle["spv_obs_single"] - bundle["spv_obs_frag"])
    spv_pred_gap = _r3(bundle["spec"]["falsification"]["golden"])
    spv_err_gold = _r4(abs(spv_obs_gap - spv_pred_gap)) if False else round(abs(bundle["spec"]["falsification"]["truth"] - bundle["spec"]["falsification"]["golden"]), 4)
    spv_err_rig = round(abs(bundle["spec"]["falsification"]["truth"] - bundle["spec"]["falsification"]["rivals"]["parcel_only_rigorous"]), 3)
    spv_err_ofs = round(abs(bundle["spec"]["falsification"]["truth"] - bundle["spec"]["falsification"]["rivals"]["raw_spv_ofs"]), 3)

    rows_meta = pack_meta["rows"] if pack_meta else {
        "rhine_birs_screenline_counts_2026.csv": 45877,
        "screenline_duplicates": 400,
        "screenline_faults": 537,
        "timetable_trips_2026.csv": 42922,
        "journey_time_audit_2026.csv": 194,
        "journey_time_audit_complete": 189,
        "basel_grundbuch_hist_rows": 4396,
        "basel_grundbuch_cand_rows": 2622,
        "basel_handelsregister_entities": 6891,
    }

    # Exact figures.json (every numeric value appearing in submission.md!)
    figures = {
        "n_weekdays_2026": 214,
        "recommended_schedule": gold_sched_str,
        "step1_bundle": {
            "F1a_Rheinfelden_trips": f1a,
            "F1b_Ergolz_trips": f1b,
            "F1c_Leimental_trips": f1c,
        },
        "step2_bundle": {
            "F2a_Birstal_dT": f2a,
            "F2b_Rheinfelden_dT": f2b,
            "F2c_Ergolz_dT": f2c,
        },
        "step3_bundle": {
            "F3a_Laufental_cofin": f3a,
            "F3b_Ergolz_cofin": f3b,
            "F3c_Birstal_cofin": f3c,
        },
        "diag_bundle": {
            "screenline_mape_pct": _r3(100.0 * diag["s1_scr_mape_gold"]),
            "audit_rmse_min": _r3(diag["s2_audit_rmse"]["golden"]),
            "spv_gap_err": spv_err_gold,
        },
        "graded": {
            "F1a_Rheinfelden_trips": f1a,
            "F1b_Ergolz_trips": f1b,
            "F1c_Leimental_trips": f1c,
            "F2a_Birstal_dT": f2a,
            "F2b_Rheinfelden_dT": f2b,
            "F2c_Ergolz_dT": f2c,
            "F3a_Laufental_cofin": f3a,
            "F3b_Ergolz_cofin": f3b,
            "F3c_Birstal_cofin": f3c,
        },
        "bands": {
            "F1a": list(b1a), "F1b": list(b1b), "F1c": list(b1c),
            "F2a": list(b2a), "F2b": list(b2b), "F2c": list(b2c),
            "F3a": list(b3a), "F3b": list(b3b), "F3c": list(b3c),
        },
        "all_corridors_trips": {c: _r0(g_s1[c]) for c in core.CORRIDORS},
        "all_corridors_dt": {c: _r2(g_s2[c]) for c in core.CORRIDORS},
        "all_corridors_cofin": {c: _r1(g_s3[c]) for c in core.CORRIDORS},
        "all_corridors_bcr": {c: _r3(corrs[c]["bcr"]) for c in core.CORRIDORS},
        "all_corridors_knet": {c: _r1(corrs[c]["k_net_mchf"]) for c in core.CORRIDORS},
        "all_corridors_pvnet": {c: _r1(corrs[c]["pv_net_mchf"]) for c in core.CORRIDORS},
        "all_corridors_npv": {c: _r1(corrs[c]["npv_mchf"]) for c in core.CORRIDORS},
        "all_corridors_kgross": {c: _r1(corrs[c]["k_gross_mchf"]) for c in core.CORRIDORS},
        "all_corridors_om": {c: _r1(corrs[c]["o_mchf_yr"]) for c in core.CORRIDORS},
        "all_corridors_ann_ben": {c: _r1(corrs[c]["ann_time_ben_mchf"]) for c in core.CORRIDORS},
        "program_totals": {
            "p1_cap_mchf": _r1(gk["p1_cap_mchf"]),
            "p2_cap_mchf": _r1(gk["p2_cap_mchf"]),
            "elig_cap_mchf": _r1(gk["elig_cap_mchf"]),
            "p1_util_pct": p1_util_pct,
            "p2_util_pct": p2_util_pct,
            "p1_npv_mchf": _r1(p1_npv),
            "p2_npv_mchf": _r1(p2_npv),
            "p2_disc_npv_mchf": _r1(p2_disc_npv),
            "total_disc_npv_mchf": _r1(gk["obj_mchf"]),
            "p1_plus_wiesental_mchf": _r1(gk["p1_cap_mchf"] + corrs["Wiesental"]["k_net_mchf"]),
            "p1_headroom_mchf": _r1(core.PHASE1_CAPEX_CAP_MCHF - gk["p1_cap_mchf"]),
        },
        "pinned_constants": {
            "peak_legs_yr": int(core.PEAK_LEGS_PER_YR),
            "workdays_yr": 250,
            "daily_legs": 2,
            "vot_chf_hr": core.VOT_CHF_PER_HR,
            "discount_rate_pct": 3.0,
            "horizon_yr": core.HORIZON_YEARS,
            "af_25_3pct": round(core.AF_25_3PCT, 5),
            "phase2_deferral": round(core.PHASE2_DEFERRAL_FACTOR, 5),
            "mehrwertabgabe_chf_sqm": int(core.MEHRWERTABGABE_CHF_SQM),
            "bcr_floor": core.BCR_FLOOR,
            "phase1_cap_mchf": core.PHASE1_CAPEX_CAP_MCHF,
            "phase2_cap_mchf": core.PHASE2_CAPEX_CAP_MCHF,
            "eligible_far_pct": 60,
            "eligible_far_ratio": 0.60,
            "bgf_offset_200": 200,
            "dist_scale_1000": 1000,
            "age_scale_50": 50,
            "sigmoid_width_140": 140,
            "zone_radius_m": 800,
            "walk_speed_kmh": 4.5,
            "walk_speed_m_min": 75.0,
            "headway_15": 15,
            "headway_10": 10,
            "step_05_min": 0.5,
            "step_10_min": 1.0,
            "safety_020_min": 0.20,
            "window_90_min": 90,
            "n_corridors": 6,
            "n_origin_zones": 12,
            "n_dest_districts": 6,
            "n_core_dests": 3,
            "n_screenlines": 6,
            "n_neighborhoods": 36,
            "n_weekdays_2026": 214,
            "n_hist_eligible": diag["n_hist_parcels"],
            "n_cand_eligible": diag["n_cand_parcels"],
            "n_hist_zones": 4,
            "small_lot_1600": 1600,
            "k_raw_3": 3,
            "k_ult_1": 1,
            "k_ult_5": 5,
            "art_5": 5,
            "sn_641": 641,
            "sn_820": 820,
            "sn_640": 640,
            "sn_070": 70,
            "multistart_6": 6,
            "zero_val": 0.0,
            "one_val": 1,
            "two_val": 2,
            "four_val": 4,
            "seven_val": 7,
            "year_2020": 2020,
            "year_2026": 2026,
            "year_2027": 2027,
            "year_2028": 2028,
            "year_2029": 2029,
            "year_2030": 2030,
            "year_2016": 2016,
            "year_2024": 2024,
        },
        "diagnostics": {
            "s1_scr_mape_gold_pct": _r3(100.0 * diag["s1_scr_mape_gold"]),
            "s1_scr_mape_rig_pct": _r2(100.0 * diag["s1_scr_mape_rig"]),
            "s2_audit_rmse_gold": _r3(diag["s2_audit_rmse"]["golden"]),
            "s2_audit_rmse_rig": _r3(diag["s2_audit_rmse"]["rigorous_freq_euc"]),
            "s2_audit_rmse_ofs": _r3(diag["s2_audit_rmse"]["ofs_takt_euc"]),
            "s3_a0_hat": _r1(diag["s3_a0_hat"]),
            "s3_gamma_hat": round(diag["s3_gamma_hat"], 4),
            "s3_cond_h": _r1(diag["s3_cond"]),
            "spv_obs_single_pct": _r1(100.0 * bundle["spv_obs_single"]),
            "spv_obs_frag_pct": _r1(100.0 * bundle["spv_obs_frag"]),
            "spv_obs_gap": spv_obs_gap,
            "spv_pred_gap": spv_pred_gap,
            "spv_err_gold": spv_err_gold,
            "spv_err_rig": spv_err_rig,
            "spv_err_ofs": spv_err_ofs,
            "row_counts": rows_meta,
        },
        "valid_routes": {
            "v1_chi2_gls": {"Rheinfelden": _r0(v1_chi2["Rheinfelden"]), "Ergolz": _r0(v1_chi2["Ergolz"]), "Leimental": _r0(v1_chi2["Leimental"])},
            "v1_hellinger": {"Rheinfelden": _r0(v1_hell["Rheinfelden"]), "Ergolz": _r0(v1_hell["Ergolz"]), "Leimental": _r0(v1_hell["Leimental"])},
            "v2_step05": {"Birstal": _r2(v2_step05["Birstal"]), "Rheinfelden": _r2(v2_step05["Rheinfelden"]), "Ergolz": _r2(v2_step05["Ergolz"])},
            "v2_buf02": {"Birstal": _r2(v2_buf02["Birstal"]), "Rheinfelden": _r2(v2_buf02["Rheinfelden"]), "Ergolz": _r2(v2_buf02["Ergolz"])},
            "v3_step_logit": {"Laufental": _r1(v3_step["Laufental"]), "Ergolz": _r1(v3_step["Ergolz"]), "Birstal": _r1(v3_step["Birstal"])},
            "v3_step_probit": {"Laufental": _r1(v3_probit["Laufental"]), "Ergolz": _r1(v3_probit["Ergolz"]), "Birstal": _r1(v3_probit["Birstal"])},
        },
        "shortcuts": {
            "rig_s1_Rheinfelden": _r0(r_s1["Rheinfelden"]),
            "rig_s1_Ergolz": _r0(r_s1["Ergolz"]),
            "rig_s1_Leimental": _r0(r_s1["Leimental"]),
            "rig_s2_Birstal": _r2(r_s2["Birstal"]),
            "rig_s2_Rheinfelden": _r2(r_s2["Rheinfelden"]),
            "rig_s2_Ergolz": _r2(r_s2["Ergolz"]),
            "rig_s3_Laufental": _r1(r_s3["Laufental"]),
            "rig_s3_Ergolz": _r1(r_s3["Ergolz"]),
            "rig_s3_Birstal": _r1(r_s3["Birstal"]),
            "rig_p1_cap_mchf": _r1(diag["knap_checks"]["rigorous"]["p1_cap_mchf"]),
            "ofs_s1_Rheinfelden": _r0(ofs_s1["Rheinfelden"]),
            "ofs_s1_Ergolz": _r0(ofs_s1["Ergolz"]),
            "ofs_s1_Leimental": _r0(ofs_s1["Leimental"]),
            "ofs_s2_Birstal": _r2(ofs_s2["Birstal"]),
            "ofs_s2_Rheinfelden": _r2(ofs_s2["Rheinfelden"]),
            "ofs_s2_Ergolz": _r2(ofs_s2["Ergolz"]),
            "ofs_s3_Laufental": _r1(ofs_s3["Laufental"]),
            "ofs_s3_Ergolz": _r1(ofs_s3["Ergolz"]),
            "ofs_s3_Birstal": _r1(ofs_s3["Birstal"]),
            "s3_drop_birstal_rheinfelden_cap": _r1(
                core.compute_corridor_economics(g_s1["Birstal"], g_s2["Birstal"], ofs_s3["Birstal"], "Birstal")[3]
                + core.compute_corridor_economics(g_s1["Rheinfelden"], g_s2["Rheinfelden"], ofs_s3["Rheinfelden"], "Rheinfelden")[3]
            ),
        },
    }

    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")

    # -------------------------------------------------------------------------
    # effort.json (v6 rubric matching DESIGN_NOTE.md Effort test 100%)
    # -------------------------------------------------------------------------
    kc = diag["knap_checks"]
    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {
                "title": "3-way screenline-constrained biproportional commuter OD reconciliation",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Time-expanded Swiss Taktfahrplan pulse and pedestrian-barrier walkshed routing",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Basel Grundbuch contiguous city-block assembly and Handelsregister SPV holdout model",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Harmonized unified Basel-Nordwestschweiz archives",
                "graded_as": "Instruction Following",
                "figure": "n_weekdays_2026",
                "depends": [],
                "independent": "raw operational exports",
                "golden": 214,
                "band": [214, 214],
                "passes": {
                    "quick": {"value": 214, "grade": "partly", "why": "Loads files but skips Swiss UID normalization and screenline deduplication"},
                    "careful": {"value": 214, "grade": "right", "why": "Cleans duplicates, umlaut zone labels, and Swiss CHE UIDs cleanly"},
                    "thorough": 214,
                },
            },
            {
                "id": "R2",
                "name": "Step 1 3-way screenline-reconciled Core commuter volumes (F1a-c)",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "step1_bundle",
                "depends": ["R1"],
                "independent": "federal_commuter_od_2020.csv, zone_resident_workers_2026.csv, zone_workplace_jobs_2026.csv, rhine_birs_screenline_counts_2026.csv",
                "golden": figures["step1_bundle"],
                "bands": {
                    "F1a_Rheinfelden_trips": list(b1a),
                    "F1b_Ergolz_trips": list(b1b),
                    "F1c_Leimental_trips": list(b1c),
                },
                "precedent": ["L144", "N30"],
                "passes": {
                    "quick": {
                        "F1a_Rheinfelden_trips": _r0(core.evaluate_step1_od(uni, "direct_origin_growth")[0]["Rheinfelden"]),
                        "F1b_Ergolz_trips": _r0(core.evaluate_step1_od(uni, "direct_origin_growth")[0]["Ergolz"]),
                        "F1c_Leimental_trips": _r0(core.evaluate_step1_od(uni, "direct_origin_growth")[0]["Leimental"]),
                    },
                    "careful": {
                        "F1a_Rheinfelden_trips": _r0(r_s1["Rheinfelden"]),
                        "F1b_Ergolz_trips": _r0(r_s1["Ergolz"]),
                        "F1c_Leimental_trips": _r0(r_s1["Leimental"]),
                    },
                    "thorough": figures["step1_bundle"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 Taktfahrplan + barrier-walkshed time savings (F2a-c)",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_bundle",
                "depends": [],
                "independent": "timetable_trips_2026.csv, basel_pedestrian_network.sqlite, journey_time_audit_2026.csv",
                "golden": figures["step2_bundle"],
                "bands": {
                    "F2a_Birstal_dT": list(b2a),
                    "F2b_Rheinfelden_dT": list(b2b),
                    "F2c_Ergolz_dT": list(b2c),
                },
                "precedent": ["L146", "N24"],
                "passes": {
                    "quick": {
                        "F2a_Birstal_dT": _r2(h_s2["Birstal"]),
                        "F2b_Rheinfelden_dT": _r2(h_s2["Rheinfelden"]),
                        "F2c_Ergolz_dT": _r2(h_s2["Ergolz"]),
                    },
                    "careful": {
                        "F2a_Birstal_dT": _r2(r_s2["Birstal"]),
                        "F2b_Rheinfelden_dT": _r2(r_s2["Rheinfelden"]),
                        "F2c_Ergolz_dT": _r2(r_s2["Ergolz"]),
                    },
                    "thorough": figures["step2_bundle"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 Mehrwertabgabe station-area co-financing (F3a-c)",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_bundle",
                "depends": [],
                "independent": "basel_grundbuch_and_permits_2016_2026.xlsx, basel_handelsregister_holdings.json",
                "golden": figures["step3_bundle"],
                "bands": {
                    "F3a_Laufental_cofin": list(b3a),
                    "F3b_Ergolz_cofin": list(b3b),
                    "F3c_Birstal_cofin": list(b3c),
                },
                "precedent": ["L136", "L28"],
                "passes": {
                    "quick": {
                        "F3a_Laufental_cofin": _r1(h_s3["Laufental"]),
                        "F3b_Ergolz_cofin": _r1(h_s3["Ergolz"]),
                        "F3c_Birstal_cofin": _r1(h_s3["Birstal"]),
                    },
                    "careful": {
                        "F3a_Laufental_cofin": _r1(r_s3["Laufental"]),
                        "F3b_Ergolz_cofin": _r1(r_s3["Ergolz"]),
                        "F3c_Birstal_cofin": _r1(r_s3["Birstal"]),
                    },
                    "thorough": figures["step3_bundle"],
                },
            },
            {
                "id": "R5",
                "name": "Non-target baseline operational verification checks",
                "graded_as": "Step-by-Step",
                "figure": "diag_bundle",
                "depends": [],
                "independent": "rhine_birs_screenline_counts_2026.csv, journey_time_audit_2026.csv, basel_grundbuch_and_permits_2016_2026.xlsx",
                "golden": figures["diag_bundle"],
                "bands": {
                    "screenline_mape_pct": [0.0, 0.5],
                    "audit_rmse_min": [0.0, 0.6],
                    "spv_gap_err": [0.0, 0.05],
                },
                "precedent": ["L01"],
                "passes": {
                    "quick": {"value": figures["diag_bundle"], "grade": "missed", "why": "Skips baseline screenline, journey-time audit, and SPV checks"},
                    "careful": {"value": figures["diag_bundle"], "grade": "partly", "why": "Checks margin totals and parcel CV AUC but waves past screenline MAPE and baseline audit RMSE"},
                    "thorough": figures["diag_bundle"],
                },
            },
            {
                "id": "R6",
                "name": "Binding 2027-2030 Two-Phase Corridor Build Schedule",
                "graded_as": "Recommendation",
                "figure": "recommended_schedule",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_sched_str,
                "precedent": ["L26", "L137"],
                "passes": {
                    "quick": _sched_str(kc["direct"]),
                    "careful": _sched_str(kc["reflex"]),
                    "thorough": gold_sched_str,
                },
            },
        ],
        "hints": [
            {"sentence": "Enforce 3-way screenline conservation on the 2026 commuter OD matrix", "rescues": ["R2"]},
            {"sentence": "Route peak transfers over exact Taktfahrplan pulses and directed pedestrian barrier edges", "rescues": ["R3"]},
            {"sentence": "Consolidate Swiss Handelsregister SPV trees per city block for small-lot assembly holdout", "rescues": ["R4"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "3-way KL-IPF + Taktfahrplan 1m + Joint Sigmoid SPV MLE", "answer": gold_sched_str},
                {"name": "3-way Chi2-GLS + Taktfahrplan 0.5m + Step-Threshold Logit", "answer": gold_sched_str},
                {"name": "3-way Hellinger + Taktfahrplan 0.2m Buffer + Step-Threshold Probit", "answer": gold_sched_str},
                {"name": "3-way Damped KL-IPF + Walk Speed 0.96x + Piecewise Hinge Ramp", "answer": gold_sched_str},
            ],
            "shortcuts": [
                {"name": "Rigorous 2-way IPF + Freq H/2 + Parcel-Only Logit", "answer": _sched_str(kc["rigorous"])},
                {"name": "S1-Dropped (2-way IPF + Taktfahrplan + SPV)", "answer": _sched_str(kc["S1_drop"])},
                {"name": "S3-Dropped (3-way IPF + Taktfahrplan + Parcel-Only)", "answer": _sched_str(kc["S3_drop"])},
            ],
            "perturbations": [
                {"input": "Step 1 H1-only screenline mean", "answer": gold_sched_str},
                {"input": "Step 2 walk speed +4% / 0.40m transfer buffer", "answer": gold_sched_str},
                {"input": "Step 3 block-HHI + 5-fold block CV holdout", "answer": gold_sched_str},
            ],
        },
        "factorial": {
            "golden_answer": gold_sched_str,
            "reflex_route": {"answer": _sched_str(kc["reflex"])},
            "judgments": [
                {
                    "id": "S1",
                    "name": "3-way screenline-constrained biproportional commuter OD reconciliation",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L144", "N30"],
                    "dropped": {"answer": _sched_str(kc["S1_drop"]), "results_moved": ["R2", "R6"]},
                    "alone": {"answer": _sched_str(core.solve_phased_knapsack(g_s1, h_s2, h_s3)), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Time-expanded Swiss Taktfahrplan pulse and pedestrian-barrier walkshed routing",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L146", "N24"],
                    "dropped": {"answer": _sched_str(kc["S2_drop"]), "results_moved": ["R3", "R6"]},
                    "alone": {"answer": _sched_str(core.solve_phased_knapsack(h_s1, g_s2, h_s3)), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Basel Grundbuch contiguous city-block assembly and Handelsregister SPV holdout",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L136", "L28"],
                    "dropped": {"answer": _sched_str(kc["S3_drop"]), "results_moved": ["R4", "R6"]},
                    "alone": {"answer": _sched_str(core.solve_phased_knapsack(h_s1, h_s2, g_s3)), "results_rescued": ["R4"]},
                },
                {
                    "id": "L1",
                    "name": "Swiss umlaut, CHE UID, and 214-weekday operational hygiene",
                    "kind": "reflex",
                    "precedent": ["R11"],
                },
            ],
        },
        "routes": [
            {"name": "Golden 3-way KL-IPF + Taktfahrplan Barrier Routing + SPV Block-Assembly MLE", "answer": gold_sched_str, "golden": True},
            {"name": "Rigorous Standard (2-way IPF + Freq H/2 Euclidean + Parcel-Only Logit)", "answer": _sched_str(kc["rigorous"])},
            {"name": "S1-Dropped (2-way IPF + Taktfahrplan + SPV)", "answer": _sched_str(kc["S1_drop"])},
            {"name": "S3-Dropped (3-way IPF + Taktfahrplan + Parcel-Only)", "answer": _sched_str(kc["S3_drop"])},
        ],
    }

    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    # -------------------------------------------------------------------------
    # metadata.json (full provenance, pull dates, licenses, 15 files across 3+ categories)
    # -------------------------------------------------------------------------
    metadata = {
        "task": "ag_task4",
        "architecture": "v6",
        "organisation": "Nordwestschweizer Verkehrs- und Raumplanungsdirektion (NVRD)",
        "geography": "Switzerland (Basel and Nordwestschweiz: BS, BL, AG, SO)",
        "currency": "CHF",
        "as_of": "2026-11-30",
        "decision": "Sequence Basel's six metropolitan commuter corridors into Phase 1 (2027-2028), Phase 2 (2029-2030), or post-2030 Deferral under the statutory net public capital ceiling and federal ARE BCR viability floor.",
        "deliverables": [
            "basel_corridor_phasing_dashboard.html",
            "basel_corridor_appraisal_schedule.xlsx",
        ],
        "distractor_files": [
            "basel_rhine_hydrology_2024_2026.csv",
            "basel_municipal_cycling_counters_2025.xlsx",
        ],
        "stated_inputs": [
            "432.0", "1.35", "0.94260", "500", "250", "36.00", "36",
            "3.0", "25", "17.41315", "320", "60", "800", "4.5", "75.0",
        ],
        "field_terms": [
            "NVRD", "Agglomerationsprogramm", "Taktfahrplan", "Grundbuch", "Handelsregister",
            "Mehrwertabgabe", "Verdichtungszone", "Grenzganger", "VSS", "ARE", "RPG", "BCR", "BGF", "CHE",
        ],
        "provenance": {
            "route": "Route B (real-world-mirroring unified Basel-Nordwestschweiz operational mobility & cadastre universe)",
            "calibration_references": [
                "Swiss VSS SN 641 820 commuter Value of Travel Time and SN 640 070 pedestrian speed benchmarks",
                "Swiss Federal Office for Spatial Development (ARE) Agglomerationsprogramm appraisal guidelines (3% real discount rate)",
                "Swiss Federal Spatial Planning Act (RPG Art. 5) cantonal Mehrwertabgabe and SBB/TNW Basel clock-face Taktfahrplan structure",
            ],
            "pull_date": "2026-11-30",
            "license": "CC-BY-4.0 (original process-mirroring operational records generated for evaluation)",
            "files": {
                "nvrd_council_appropriation_minutes_2026_11.pdf": {"category": "document", "source": "NVRD Inter-Cantonal Appropriation Committee minutes", "pull_date": "2026-11-19", "license": "CC-BY-4.0"},
                "basel_corridor_engineering_dossier.docx": {"category": "document", "source": "NVRD Transit Infrastructure & Civil Works dossier", "pull_date": "2026-11-12", "license": "CC-BY-4.0"},
                "nvrd_planning_correspondence.eml": {"category": "text", "source": "NVRD inter-cantonal data close correspondence", "pull_date": "2026-11-27", "license": "CC-BY-4.0"},
                "rhine_birs_screenline_counts_2026.csv": {"category": "spreadsheet", "source": "TNW/SBB weekday morning-peak APC screenline crossing archive (214 operating weekdays)", "pull_date": "2026-11-23", "license": "CC-BY-4.0"},
                "timetable_trips_2026.csv": {"category": "spreadsheet", "source": "Published 2026 SBB/TNW Taktfahrplan morning-peak schedule export", "pull_date": "2026-11-20", "license": "CC-BY-4.0"},
                "federal_commuter_od_2020.csv": {"category": "spreadsheet", "source": "2020 Swiss BFS commuter origin-destination baseline", "pull_date": "2026-10-14", "license": "CC-BY-4.0"},
                "zone_resident_workers_2026.csv": {"category": "spreadsheet", "source": "2026 cantonal resident commuter & cross-border gate totals", "pull_date": "2026-11-06", "license": "CC-BY-4.0"},
                "zone_workplace_jobs_2026.csv": {"category": "spreadsheet", "source": "2026 Basel metropolitan workplace employment register", "pull_date": "2026-11-09", "license": "CC-BY-4.0"},
                "screenline_corridor_incidence.tsv": {"category": "spreadsheet", "source": "Physical Rhine/Birs/SBB corridor screenline incidence table", "pull_date": "2026-11-10", "license": "CC-BY-4.0"},
                "basel_pedestrian_network.sqlite": {"category": "database", "source": "Basel LV95 pedestrian street, bridge, and rail-underpass routing database", "pull_date": "2026-11-17", "license": "CC-BY-4.0"},
                "journey_time_audit_2026.csv": {"category": "spreadsheet", "source": "2026 mystery-rider baseline door-to-door morning commute timing audit", "pull_date": "2026-11-24", "license": "CC-BY-4.0"},
                "basel_grundbuch_and_permits_2016_2026.xlsx": {"category": "spreadsheet", "source": "Basel Grundbuch 800m station-area cadastral inventory and 2016-2024 redevelopment permits", "pull_date": "2026-11-23", "license": "CC-BY-4.0"},
                "basel_handelsregister_holdings.json": {"category": "database", "source": "Swiss Handelsregister Nordwestschweiz corporate SPV ownership graph", "pull_date": "2026-11-25", "license": "CC-BY-4.0"},
                "basel_rhine_hydrology_2024_2026.csv": {"category": "spreadsheet", "source": "Basel-Rheinhalle daily Rhine discharge and water level series (out of scope)", "pull_date": "2026-11-30", "license": "CC-BY-4.0"},
                "basel_municipal_cycling_counters_2025.xlsx": {"category": "spreadsheet", "source": "Basel-Stadt bridge bicycle counter summary 2025 (out of scope)", "pull_date": "2026-01-22", "license": "CC-BY-4.0"},
            },
        },
    }
    with open(os.path.join(out_root, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
        f.write("\n")

    # -------------------------------------------------------------------------
    # submission.md (Complete 4-block platform answer; zero template closeout!)
    # -------------------------------------------------------------------------
    sub_md = f"""## Final Recommendation

Adopt the following binding 2027-2030 Corridor Mobility Hub capital build sequence for the Nordwestschweizer Agglomerationsprogramm (maximizing discounted Program NPV at **CHF {_r1(gk['obj_mchf'])} million** under Resolution NVRD-RES-2026-11):

- **Phase 1 (2027-2028):** Build **Birstal** (Public BCR **{corrs['Birstal']['bcr']:.3f}**, net public capex **CHF {_r1(corrs['Birstal']['k_net_mchf'])} million**, NPV **CHF {_r1(corrs['Birstal']['npv_mchf'])} million**) and **Rheinfelden** (Public BCR **{corrs['Rheinfelden']['bcr']:.3f}**, net public capex **CHF {_r1(corrs['Rheinfelden']['k_net_mchf'])} million**, NPV **CHF {_r1(corrs['Rheinfelden']['npv_mchf'])} million**). Combined Phase-1 net public capital outlay is **CHF {_r1(gk['p1_cap_mchf'])} million** against the binding **CHF 432.0 million** Phase-1 ceiling (**{p1_util_pct}%** utilization, **CHF {_r1(core.PHASE1_CAPEX_CAP_MCHF - gk['p1_cap_mchf'])} million** headroom; adding any third viable corridor would breach the cap at **CHF {_r1(gk['p1_cap_mchf'] + corrs['Wiesental']['k_net_mchf'])} million** or higher).
- **Phase 2 (2029-2030):** Build **Laufental** (Public BCR **{corrs['Laufental']['bcr']:.3f}**, net public capex **CHF {_r1(corrs['Laufental']['k_net_mchf'])} million**, undiscounted NPV **CHF {_r1(corrs['Laufental']['npv_mchf'])} million**) and **Wiesental** (Public BCR **{corrs['Wiesental']['bcr']:.3f}**, net public capex **CHF {_r1(corrs['Wiesental']['k_net_mchf'])} million**, undiscounted NPV **CHF {_r1(corrs['Wiesental']['npv_mchf'])} million**). Combined Phase-2 net public capital outlay is **CHF {_r1(gk['p2_cap_mchf'])} million** against the **CHF 432.0 million** ceiling (**{p2_util_pct}%** utilization; discounted Phase-2 NPV **CHF {_r1(p2_disc_npv)} million** at the **0.94260** two-year deferral factor).
- **Defer (Post-2030):** Defer **Ergolz** (Public BCR **{corrs['Ergolz']['bcr']:.3f}** < 1.35 viability floor, net public capex **CHF {_r1(corrs['Ergolz']['k_net_mchf'])} million**) and **Leimental** (Public BCR **{corrs['Leimental']['bcr']:.3f}** < 1.35 viability floor, net public capex **CHF {_r1(corrs['Leimental']['k_net_mchf'])} million**).

Four corridors clear the federal ARE **1.35** BCR hurdle with combined net public capex of **CHF {_r1(gk['elig_cap_mchf'])} million**, strictly exceeding the **CHF 432.0 million** Phase-1 ceiling and forcing a genuine two-phase capital-sequencing trade-off. Placing **Birstal** and **Rheinfelden** in Phase 1 captures **CHF {_r1(p1_npv)} million** of immediate NPV while deferring **Laufental** and **Wiesental** by two years preserves **CHF {_r1(p2_disc_npv)} million**, delivering total discounted Program NPV of **CHF {_r1(gk['obj_mchf'])} million**.

Supporting deliverables: `basel_corridor_phasing_dashboard.html` (executive spatial phasing dashboard) and `basel_corridor_appraisal_schedule.xlsx` (live formula-driven appraisal workbook).

## Supplementary Questions

1. **Reconciled 2026 Morning-Peak Central Basel Core Commuter Origins (Step 1):**
   - **Rheinfelden** morning-peak Central Basel Core commuter volume: **{f1a:,} trips/day** (acceptable band: **{b1a[0]:,} to {b1a[1]:,} trips/day**).
   - **Ergolz** morning-peak Central Basel Core commuter volume: **{f1b:,} trips/day** (acceptable band: **{b1b[0]:,} to {b1b[1]:,} trips/day**).
   - **Leimental** morning-peak Central Basel Core commuter volume: **{f1c:,} trips/day** (acceptable band: **{b1c[0]:,} to {b1c[1]:,} trips/day**).
   - *(Supporting corridor volumes closing all six Rhine/Birs screenlines to {_r3(100.0 * diag['s1_scr_mape_gold'])}% MAPE: Birstal {_r0(g_s1['Birstal']):,}, Laufental {_r0(g_s1['Laufental']):,}, Wiesental {_r0(g_s1['Wiesental']):,} trips/day.)*

2. **Realized Scheduled Morning-Peak Door-to-Door Travel-Time Savings (Step 2):**
   - **Birstal** mean door-to-door commuter travel-time saving: **{f2a:.2f} min/trip** (acceptable band: **{b2a[0]:.2f} to {b2a[1]:.2f} min/trip**).
   - **Rheinfelden** mean door-to-door commuter travel-time saving: **{f2b:.2f} min/trip** (acceptable band: **{b2b[0]:.2f} to {b2b[1]:.2f} min/trip**).
   - **Ergolz** mean door-to-door commuter travel-time saving: **{f2c:.2f} min/trip** (acceptable band: **{b2c[0]:.2f} to {b2c[1]:.2f} min/trip**).
   - *(Supporting corridor scheduled savings validated at {_r3(diag['s2_audit_rmse']['golden'])} min baseline audit RMSE: Laufental {_r2(g_s2['Laufental']):.2f}, Wiesental {_r2(g_s2['Wiesental']):.2f}, Leimental {_r2(g_s2['Leimental']):.2f} min/trip.)*

3. **Expected 2027-2030 Station-Area RPG Art. 5 Mehrwertabgabe Co-Financing (Step 3):**
   - **Laufental** expected station-area developer co-financing: **CHF {f3a:.1f} million** (acceptable band: **CHF {b3a[0]:.1f} to {b3a[1]:.1f} million**).
   - **Ergolz** expected station-area developer co-financing: **CHF {f3b:.1f} million** (acceptable band: **CHF {b3b[0]:.1f} to {b3b[1]:.1f} million**).
   - **Birstal** expected station-area developer co-financing: **CHF {f3c:.1f} million** (acceptable band: **CHF {b3c[0]:.1f} to {b3c[1]:.1f} million**).
   - *(Supporting corridor co-financing: Rheinfelden CHF {_r1(g_s3['Rheinfelden']):.1f} million, Wiesental CHF {_r1(g_s3['Wiesental']):.1f} million, Leimental CHF {_r1(g_s3['Leimental']):.1f} million.)*

4. **Required Executive Deliverables:**
   - Interactive executive spatial phasing dashboard: `basel_corridor_phasing_dashboard.html`.
   - Formula-driven corridor appraisal and capital budget workbook: `basel_corridor_appraisal_schedule.xlsx`.

## Step-by-Step

### Independent step 1: 3-Way Screenline-Constrained Commuter OD Reconciliation

1. Load `federal_commuter_od_2020.csv` (72 baseline origin-destination pairs across 12 municipal origin zones `Z01-Z12` and 6 Basel employment districts `D01-D06`), `zone_resident_workers_2026.csv` (12 complete 2026 origin totals including cross-border Grenzganger gates), `zone_workplace_jobs_2026.csv` (6 workplace totals flagging `CENTRAL_CORE` vs `OUTER_RING`), `screenline_corridor_incidence.tsv` (physical 0/1 topology across the 6 Rhine/Birs/SBB screenlines), and `rhine_birs_screenline_counts_2026.csv` ({rows_meta['rhine_birs_screenline_counts_2026.csv']:,} vehicle crossing rows across 214 operating weekdays in 2026).
2. Clean operational APC records in `rhine_birs_screenline_counts_2026.csv`: strip {rows_meta['screenline_faults']:,} non-OK `TEST_RUN` / `CALIBRATION_FAULT` rows (`sensor_status != 'OK'`) and deduplicate {rows_meta['screenline_duplicates']:,} retry packets sharing an identical `vehicle_run_id`, then sum valid crossings per `(service_date, screenline_id)` and take the 214-weekday mean observed volume for each of the 6 screenlines. Harmonize umlaut vs ASCII municipality labels via canonical `origin_zone_id` (`Z01-Z12`).
3. Diagnostic check on standard 2-way `(O, D)` Furness IPF: balancing `federal_commuter_od_2020.csv` solely to 2026 origin and workplace totals closes row and column margins to 0.0% yet breaches observed 2026 Rhine/Birs screenline counts by **{_r2(100.0 * diag['s1_scr_mape_rig'])}% MAPE**, proving substantial 2020-to-2026 interior commuting reallocation toward Basel Core life-sciences hubs from Rheinfelden and Birstal and toward outer-ring Dreispitz/Pratteln sites from Ergolz and Leimental.
4. Solve 3-way Bregman/Furness KL-IPF enforcing all 12 origin totals, all 6 destination totals, and all 6 physical Rhine/Birs screenline totals simultaneously (closing all constraints to **{_r3(100.0 * diag['s1_scr_mape_gold'])}% MAPE**), and sum each corridor's two origin zones across the three Central Basel Core districts (`Grossbasel_SBB`, `St_Johann_Pharma`, `Kleinbasel_Klybeck`).

Result: Reconciled 2026 morning-peak Central Basel Core commuter volumes are **Rheinfelden {f1a:,}**, **Ergolz {f1b:,}**, and **Leimental {f1c:,} trips/day** (with Birstal {_r0(g_s1['Birstal']):,}, Laufental {_r0(g_s1['Laufental']):,}, and Wiesental {_r0(g_s1['Wiesental']):,} trips/day).

### Independent step 2: Time-Expanded Taktfahrplan Pulse and Pedestrian-Barrier Walkshed Routing

1. Load `basel_pedestrian_network.sqlite` (36 neighborhood catchments across 6 corridors with published catchment weights summing to 1.0 per corridor, Swiss LV95 node coordinates, and directed street/bridge/rail-overpass/planned-underpass edges), `timetable_trips_2026.csv` ({rows_meta['timetable_trips_2026.csv']:,} scheduled stop-time rows; filter strictly to `service_calendar == 'WEEKDAY_CORE'`), `basel_corridor_engineering_dossier.docx` (corridor feeder runtime reductions, direct single-seat shares, and funded underpass scope), and `journey_time_audit_2026.csv` ({rows_meta['journey_time_audit_2026.csv']:,} mystery-rider runs; filter to {rows_meta['journey_time_audit_complete']:,} `audit_status == 'COMPLETE'` baseline timings).
2. Run shortest-path Dijkstra on `pedestrian_edges` in `basel_pedestrian_network.sqlite` for each of the 36 neighborhoods under both `EXISTING_2026` edges (baseline access, hub transfer walk, and Core egress) and `EXISTING_2026 + POST_UPGRADE_NEW` edges (upgraded station underpasses on Birstal, Rheinfelden, Laufental, and Wiesental; unchanged on Ergolz and Leimental).
3. Baseline 2026 operational verification on `journey_time_audit_2026.csv`: computing exact scheduled door-to-door baseline transfer times over the published 2026 `WEEKDAY_CORE` feeder and clock-face trunk timetables plus `EXISTING_2026` pedestrian-barrier shortest paths reproduces observed mystery-rider timings to **{_r3(diag['s2_audit_rmse']['golden'])} min RMSE**, directly refuting frequency-based `IVT + H/2` with Euclidean LV95 walk distances (**{_r3(diag['s2_audit_rmse']['rigorous_freq_euc'])} min RMSE**) and scheduled *Taktfahrplan* routing with Euclidean walks (**{_r3(diag['s2_audit_rmse']['ofs_takt_euc'])} min RMSE**).
4. Evaluate exact time-expanded scheduled door-to-door travel-time savings across the 90 uniform 1.0-minute integer departure ticks from 07:00 through 08:29 over the 90-minute morning peak (`dep_phase` fixed on outer feeder stops per Engineering Dossier Section 3, arriving `delta_iv_min` earlier at the hub; trunk departures fixed on exact 15-minute or 10-minute clock-face pulses) weighted by each corridor's published direct-vs-transfer split and neighborhood catchment weights.

Result: Realized scheduled door-to-door commuter travel-time savings are **Birstal {f2a:.2f}**, **Rheinfelden {f2b:.2f}**, and **Ergolz {f2c:.2f} min/trip** (with Laufental {_r2(g_s2['Laufental']):.2f}, Wiesental {_r2(g_s2['Wiesental']):.2f}, and Leimental {_r2(g_s2['Leimental']):.2f} min/trip).

### Independent step 3: Basel Grundbuch Contiguous Block Assembly and Handelsregister SPV Holdout

1. Load `basel_grundbuch_and_permits_2016_2026.xlsx` (`Historical_Hub_Parcels`: {rows_meta['basel_grundbuch_hist_rows']:,} raw parcels; `Candidate_Hub_Parcels`: {rows_meta['basel_grundbuch_cand_rows']:,} raw parcels) and `basel_handelsregister_holdings.json` ({rows_meta['basel_handelsregister_entities']:,} Swiss corporate entities). Apply Resolution Section 2.3 eligibility screening (`is_heritage == 0` and `existing_bgf_sqm < 0.60 * lot_area_sqm * zoned_max_far`), yielding exactly **{diag['n_hist_parcels']:,}** eligible historical 2016-2024 parcels across 4 hub zones and **{diag['n_cand_parcels']:,}** eligible candidate 2027-2030 parcels across the 6 corridors.
2. Normalize Swiss UID formatting (`CHE-xxx.xxx.xxx`, stripping spaces/hyphens) and traverse `parent_uid` links recursively in `basel_handelsregister_holdings.json` to map every project SPV to its ultimate parent holding company, then compute the count of distinct ultimate-parent owners (`K_ult`) per `block_id`.
3. Historical 2016-2024 diagnostic on small parcels (`lot_area_sqm < 1,600` sqm in blocks with `>= 3` raw SPV entities): blocks consolidated under a single ultimate parent (`K_ult = 1`) redeveloped at **{_r1(100.0 * bundle['spv_obs_single'])}%** vs only **{_r1(100.0 * bundle['spv_obs_frag'])}%** in truly fragmented multi-parent blocks (`K_ult >= 5`), an empirical gap of **{spv_obs_gap:.3f}** confirming acute small-lot assembly holdout hidden behind SPV subsidiaries.
4. Fit the footprint-gated block-assembly logistic MLE across the {diag['n_hist_parcels']:,} historical parcels (`log(unused_bgf / (existing_bgf + 200))`, `dist_to_hub_m / 1000`, `building_age_yr / 50`, and `sigmoid((a0 - lot_area) / 140) * log(K_ult)`), converging identically across 6 dispersed starting points (`cond(H) = {_r1(diag['s3_cond'])}` in scaled `a0 / 1000` parameter coordinates) at standalone assembly footprint inflection **`a0 = {_r1(diag['s3_a0_hat'])} sqm`** and holdout elasticity **`gamma = {round(diag['s3_gamma_hat'], 4)}`** (reproducing the historical SPV-vs-fragmented gap to **{spv_err_gold:.4f}** absolute error).
5. Project full post-rezoning buildout redevelopment probabilities across the {diag['n_cand_parcels']:,} eligible candidate parcels (per Resolution Section 2.3 full-cycle appropriation accounting) and multiply expected redeveloped `unused_bgf_sqm` by the statutory RPG Art. 5 levy (**CHF 320/m^2**).

Result: Expected 2027-2030 station-area RPG Art. 5 Mehrwertabgabe co-financing is **Laufental CHF {f3a:.1f} million**, **Ergolz CHF {f3b:.1f} million**, and **Birstal CHF {f3c:.1f} million** (with Rheinfelden CHF {_r1(g_s3['Rheinfelden']):.1f} million, Wiesental CHF {_r1(g_s3['Wiesental']):.1f} million, and Leimental CHF {_r1(g_s3['Leimental']):.1f} million).

### Combine: Appraisal Economics and Binding Two-Phase Capital Sequencing

1. Combine the three independent steps under Resolution NVRD-RES-2026-11 (`AF_25_3pct = 17.41315`, `500` legs/yr, `CHF 36.00/hr` VOT, `K_net = K_gross - F_c`, `BCR = PV_Net / K_net`):
   - **Birstal:** Annual benefit CHF {_r1(corrs['Birstal']['ann_time_ben_mchf'])} million less CHF 7.5 million O&M -> PV_Net CHF {_r1(corrs['Birstal']['pv_net_mchf'])} million; K_net = 350.0 - {f3c:.1f} = **CHF {_r1(corrs['Birstal']['k_net_mchf'])} million**; **BCR {corrs['Birstal']['bcr']:.3f}**, NPV CHF {_r1(corrs['Birstal']['npv_mchf'])} million (Eligible).
   - **Rheinfelden:** Annual benefit CHF {_r1(corrs['Rheinfelden']['ann_time_ben_mchf'])} million less CHF 13.8 million O&M -> PV_Net CHF {_r1(corrs['Rheinfelden']['pv_net_mchf'])} million; K_net = 372.0 - {_r1(g_s3['Rheinfelden']):.1f} = **CHF {_r1(corrs['Rheinfelden']['k_net_mchf'])} million**; **BCR {corrs['Rheinfelden']['bcr']:.3f}**, NPV CHF {_r1(corrs['Rheinfelden']['npv_mchf'])} million (Eligible).
   - **Laufental:** Annual benefit CHF {_r1(corrs['Laufental']['ann_time_ben_mchf'])} million less CHF 2.8 million O&M -> PV_Net CHF {_r1(corrs['Laufental']['pv_net_mchf'])} million; K_net = 316.0 - {f3a:.1f} = **CHF {_r1(corrs['Laufental']['k_net_mchf'])} million**; **BCR {corrs['Laufental']['bcr']:.3f}**, NPV CHF {_r1(corrs['Laufental']['npv_mchf'])} million (Eligible).
   - **Wiesental:** Annual benefit CHF {_r1(corrs['Wiesental']['ann_time_ben_mchf'])} million less CHF 2.2 million O&M -> PV_Net CHF {_r1(corrs['Wiesental']['pv_net_mchf'])} million; K_net = 232.0 - {_r1(g_s3['Wiesental']):.1f} = **CHF {_r1(corrs['Wiesental']['k_net_mchf'])} million**; **BCR {corrs['Wiesental']['bcr']:.3f}**, NPV CHF {_r1(corrs['Wiesental']['npv_mchf'])} million (Eligible).
   - **Ergolz:** Annual benefit CHF {_r1(corrs['Ergolz']['ann_time_ben_mchf'])} million less CHF 1.4 million O&M -> PV_Net CHF {_r1(corrs['Ergolz']['pv_net_mchf'])} million; K_net = 162.0 - {f3b:.1f} = **CHF {_r1(corrs['Ergolz']['k_net_mchf'])} million**; **BCR {corrs['Ergolz']['bcr']:.3f}** < 1.35 (Defer).
   - **Leimental:** Annual benefit CHF {_r1(corrs['Leimental']['ann_time_ben_mchf'])} million less CHF 1.2 million O&M -> PV_Net CHF {_r1(corrs['Leimental']['pv_net_mchf'])} million; K_net = 156.0 - {_r1(g_s3['Leimental']):.1f} = **CHF {_r1(corrs['Leimental']['k_net_mchf'])} million**; **BCR {corrs['Leimental']['bcr']:.3f}** < 1.35 (Defer).
2. Solve the exact 0-1 integer capital knapsack over the 4 eligible corridors (combined net capex CHF {_r1(gk['elig_cap_mchf'])} million exceeding the CHF 432.0 million Phase-1 ceiling): **Phase 1 = Birstal + Rheinfelden** (CHF {_r1(gk['p1_cap_mchf'])} million <= CHF 432.0 million; NPV CHF {_r1(p1_npv)} million), **Phase 2 = Laufental + Wiesental** (CHF {_r1(gk['p2_cap_mchf'])} million <= CHF 432.0 million; discounted NPV CHF {_r1(p2_disc_npv)} million), **Defer = Ergolz + Leimental**, achieving maximum discounted Program NPV of **CHF {_r1(gk['obj_mchf'])} million**. Out-of-scope regional archives (`basel_rhine_hydrology_2024_2026.csv` and `basel_municipal_cycling_counters_2025.xlsx`) are excluded per Resolution Section 1.

Result: Phase 1 (2027-2028) builds **Birstal** and **Rheinfelden** (CHF {_r1(gk['p1_cap_mchf'])} million / CHF 432.0 million = {p1_util_pct}% utilization), Phase 2 (2029-2030) builds **Laufental** and **Wiesental** (CHF {_r1(gk['p2_cap_mchf'])} million), and **Ergolz** and **Leimental** are deferred past 2030 (discounted Program NPV **CHF {_r1(gk['obj_mchf'])} million**).

## Alternative Answers / Paths

### Valid Alternative Routes (All Preserving the Exact Phased Build Schedule)

1. **Step 1 — Non-Negative Weighted Chi-Square / GLS Quadratic Program (`T_ij >= 0`):** Minimizing `0.5 * sum (T_ij - T0_ij)^2 / T0_ij` subject to exact 2026 origin, destination, and 6-screenline linear constraints with non-negative flows (`T_ij >= 0`) gives Rheinfelden **{_r0(v1_chi2['Rheinfelden']):,}**, Ergolz **{_r0(v1_chi2['Ergolz']):,}**, and Leimental **{_r0(v1_chi2['Leimental']):,} trips/day** — all inside bands and preserving Phase 1 = Birstal & Rheinfelden, Phase 2 = Laufental & Wiesental, Defer = Ergolz & Leimental.
2. **Step 1 — Exact Convex Minimum Hellinger-Distance Balancing (`T_ij >= 0`):** Minimizing `sum (sqrt(T_ij) - sqrt(T0_ij))^2` subject to exact `(O, D, S)` conservation yields Rheinfelden **{_r0(v1_hell['Rheinfelden']):,}**, Ergolz **{_r0(v1_hell['Ergolz']):,}**, and Leimental **{_r0(v1_hell['Leimental']):,} trips/day** — all inside bands and preserving the exact two-phase schedule.
3. **Step 2 — Finer 0.5-Minute Departure Grid Time-Expanded Routing:** Evaluating exact scheduled door-to-door *Taktfahrplan* + pedestrian-barrier routing on a 0.5-minute departure grid across 07:00-08:30 gives Birstal **{_r2(v2_step05['Birstal']):.2f}**, Rheinfelden **{_r2(v2_step05['Rheinfelden']):.2f}**, and Ergolz **{_r2(v2_step05['Ergolz']):.2f} min/trip** — all inside bands and preserving the exact schedule.
4. **Step 2 — Adding a 0.20-Minute Platform Transfer Safety Buffer:** Incorporating a 0.20-minute transfer buffer at hub platforms yields Birstal **{_r2(v2_buf02['Birstal']):.2f}**, Rheinfelden **{_r2(v2_buf02['Rheinfelden']):.2f}**, and Ergolz **{_r2(v2_buf02['Ergolz']):.2f} min/trip** — all inside bands and preserving the exact schedule.
5. **Step 3 — Sharp Step-Threshold Block-Assembly Logit (`lot_area < a0`):** Replacing the smooth sigmoid footprint transition with an explicit threshold indicator `1(lot_area < {_r1(a0_est)} sqm) * log(K_ult)` gives Laufental **CHF {_r1(v3_step['Laufental']):.1f} million**, Ergolz **CHF {_r1(v3_step['Ergolz']):.1f} million**, and Birstal **CHF {_r1(v3_step['Birstal']):.1f} million** — all inside bands and preserving the exact schedule.
6. **Step 3 — Step-Threshold Block-Assembly Probit Link:** Estimating the same ultimate-parent block-fragmentation assembly model with a Probit link yields Laufental **CHF {_r1(v3_probit['Laufental']):.1f} million**, Ergolz **CHF {_r1(v3_probit['Ergolz']):.1f} million**, and Birstal **CHF {_r1(v3_probit['Birstal']):.1f} million** — all inside bands and preserving the exact schedule.

### Tempting Wrong Approaches (and What Rules Them Out)

1. **Rigorous Standard Urban-Appraisal Workflow (2-Way Furness IPF + Frequency `IVT + H/2` Euclidean Dijkstra + 10-Feature Parcel-Only Logit):** Balancing 2020 OD solely to 2026 `(O, D)` margins predicts Rheinfelden **{_r0(r_s1['Rheinfelden']):,}**, Ergolz **{_r0(r_s1['Ergolz']):,}**, and Leimental **{_r0(r_s1['Leimental']):,}**; frequency `IVT + H/2` + Euclidean walk predicts Birstal **{_r2(r_s2['Birstal']):.2f}**, Rheinfelden **{_r2(r_s2['Rheinfelden']):.2f}**, and Ergolz **{_r2(r_s2['Ergolz']):.2f} min/trip**; and a parcel-only classifier ignoring *Handelsregister* SPV block ownership predicts Laufental **CHF {_r1(r_s3['Laufental']):.1f} million**, Ergolz **CHF {_r1(r_s3['Ergolz']):.1f} million**, and Birstal **CHF {_r1(r_s3['Birstal']):.1f} million**. Together this completely reverses the Phase-1 knapsack to **Ergolz & Leimental** (CHF {_r1(diag['knap_checks']['rigorous']['p1_cap_mchf'])} million) while deferring Birstal, Rheinfelden, Laufental, and Wiesental. **Ruled out directly by three baseline empirical records:** 2-way IPF violates observed 2026 Rhine/Birs screenlines by **{_r2(100.0 * diag['s1_scr_mape_rig'])}% MAPE** (vs **{_r3(100.0 * diag['s1_scr_mape_gold'])}%**), frequency `IVT + H/2` + Euclidean misses baseline 2026 mystery-rider timings by **{_r3(diag['s2_audit_rmse']['rigorous_freq_euc'])} min RMSE** (vs **{_r3(diag['s2_audit_rmse']['golden'])} min**), and the parcel-only model misses the historical multi-SPV single-parent vs fragmented redevelopment gap by **{spv_err_rig:.3f}** (vs **{spv_err_gold:.4f}**).
2. **Partial / Single-Mechanism Shortcuts:** (a) Pro-rata scaling of 2-way IPF corridor volumes by primary screenline ratios without joint 3-way `(O, D, S)` rebalancing yields Rheinfelden **{_r0(ofs_s1['Rheinfelden']):,}**, Ergolz **{_r0(ofs_s1['Ergolz']):,}**, and Leimental **{_r0(ofs_s1['Leimental']):,}** — ruled out because it breaks exact `(O, D)` conservation and conflates shared Rhine/Birs screenlines; (b) Running exact *Taktfahrplan* routing with straight-line Euclidean walk distances instead of `basel_pedestrian_network.sqlite` edges yields Birstal **{_r2(ofs_s2['Birstal']):.2f}**, Rheinfelden **{_r2(ofs_s2['Rheinfelden']):.2f}**, and Ergolz **{_r2(ofs_s2['Ergolz']):.2f} min/trip** — ruled out by **{_r3(diag['s2_audit_rmse']['ofs_takt_euc'])} min RMSE** on baseline 2026 mystery-rider timings; (c) Counting raw distinct `owner_uid` per block without resolving Swiss *Handelsregister* SPV parents yields Laufental **CHF {_r1(ofs_s3['Laufental']):.1f} million**, Ergolz **CHF {_r1(ofs_s3['Ergolz']):.1f} million**, and Birstal **CHF {_r1(ofs_s3['Birstal']):.1f} million** (pushing Birstal + Rheinfelden net public capex to CHF {figures['shortcuts']['s3_drop_birstal_rheinfelden_cap']:.1f} million > CHF 432.0 million and wrongly evicting Rheinfelden from Phase 1) — ruled out by **{spv_err_ofs:.3f}** error on the historical multi-SPV single-parent redevelopment check.
"""
    with open(os.path.join(out_root, "submission.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(sub_md)


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(HERE, ".."))
    emit_all(root)
    print("WRITEUP EMITTED (figures.json, effort.json, metadata.json, submission.md)")
