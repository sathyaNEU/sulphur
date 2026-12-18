#!/usr/bin/env python3
"""Master build entry point for ag_task14 v14.

Usage:
    python3 ag_task14/generator/build.py               # full in-place build into ag_task14/
    python3 ag_task14/generator/build.py --out <dir>   # clean scratch rebuild (byte-identical test)
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import core  # noqa: E402
import deliverable_etl  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402


def _write_json(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=False)
        f.write("\n")


def emit_figures_and_effort(out_dir: Path, in_place: bool):
    target_dir = out_dir / "target"
    core_res = core.compute_all(data_dir=target_dir)
    etl_res = deliverable_etl.compute_adequacy(target_dir)

    g1, g2, g3, gc = core_res["g1"], core_res["g2"], core_res["g3"], core_res["gc"]
    s1_d, s2_d, s3_d = core_res["s1_d"], core_res["s2_d"], core_res["s3_d"]
    spec = core_res["spec"]
    p10, p50, p90, p95 = etl_res["p10"], etl_res["p50"], etl_res["p90"], etl_res["p95"]

    # Helper for 3%-floor vs family-spread band
    def _band(val, fam, nd=1):
        lo = min(val * 0.97, min(fam))
        hi = max(val * 1.03, max(fam))
        return [round(lo, nd), round(hi, nd)]

    v1, v2, v3 = core_res["v1_list"], core_res["v2_list"], core_res["v3_list"]
    fig_by_id = {f["id"]: f for f in spec["figures"]}

    # Exhaustive figures.json covering every number emitted in submission.md and golden files
    figures = {
        "call": {
            "adequacy_posture_90_10": p90["posture"],
            "procurement_tier_90_10": p90["procurement"],
            "nerc_rml_pct": 13.75,
            "prm_bands_pct": [0.0, 7.5, 13.75],
            "shortfall_bands_gw": [0.0, 6.0, 14.0],
            "prm_2028_90_10_pct": round(p90["prm_pct"], 2),
            "shortfall_vs_rml_90_10_gw": round(p90["shortfall_gw"], 2),
            "eff_supply_2028_mw": round(etl_res["eff_supply_mw"], 1),
            "eff_supply_2028_mw_int": round(etl_res["eff_supply_mw"]),
            "prm_family_range_pct": [
                round(min(c["prm_pct"] for c in core_res["fam_comb"]), 2),
                round(max(c["prm_pct"] for c in core_res["fam_comb"]), 2),
            ],
            "shortfall_family_range_gw": [
                round(min(c["shortfall_gw"] for c in core_res["fam_comb"]), 2),
                round(max(c["shortfall_gw"] for c in core_res["fam_comb"]), 2),
            ],
            "prm_single_step_range_pct": [
                round(min(c["prm_pct"] for c in core_res["all_single"]), 2),
                round(max(c["prm_pct"] for c in core_res["all_single"]), 2),
            ],
            "shortfall_single_step_range_gw": [
                round(min(c["shortfall_gw"] for c in core_res["all_single"]), 2),
                round(max(c["shortfall_gw"] for c in core_res["all_single"]), 2),
            ],
        },
        "weather_distribution": {
            "weather_years": etl_res["s3"]["weather_years"],
            "boot_seed": deliverable_etl.BOOT_SEED,
            "n_boot_draws": deliverable_etl.N_BOOT_DRAWS,
            "total_simulated_summers": etl_res["s3"]["weather_years"] * deliverable_etl.N_BOOT_DRAWS,
            "p10_peak_mw": round(p10["peak_mw"]),
            "p10_prm_pct": round(p10["prm_pct"], 2),
            "p10_shortfall_gw": round(p10["shortfall_gw"], 2),
            "p25_peak_mw": round(etl_res["s3"]["peak_p25_2028_mw"]),
            "p50_peak_mw": round(p50["peak_mw"]),
            "p50_prm_pct": round(p50["prm_pct"], 2),
            "p50_shortfall_gw": round(p50["shortfall_gw"], 2),
            "p75_peak_mw": round(etl_res["s3"]["peak_p75_2028_mw"]),
            "p90_peak_mw": round(p90["peak_mw"]),
            "p90_prm_pct": round(p90["prm_pct"], 2),
            "p90_shortfall_gw": round(p90["shortfall_gw"], 2),
            "p95_peak_mw": round(p95["peak_mw"]),
            "p95_prm_pct": round(p95["prm_pct"], 2),
            "p95_shortfall_gw": round(p95["shortfall_gw"], 2),
        },
        "step1": {
            "disp_2028_mw": round(g1["disp_2028_mw"], 1),
            "disp_2028_band_mw": _band(g1["disp_2028_mw"], [x["disp_2028_mw"] for x in v1], 1),
            "nonstorage_btf_mw": round(g1["nonstorage_btf_mw"], 1),
            "nonstorage_btf_band_mw": _band(g1["nonstorage_btf_mw"], [x["nonstorage_btf_mw"] for x in v1], 1),
            "exp_queue_add_mw": round(g1["exp_queue_add_mw"], 1),
            "exp_queue_add_band_mw": _band(g1["exp_queue_add_mw"], [x["exp_queue_add_mw"] for x in v1], 1),
            "bat_2028_mw": round(g1["bat_2028_mw"], 1),
            "bat_2028_band_mw": _band(g1["bat_2028_mw"], [x["bat_2028_mw"] for x in v1], 1),
            "sol_2028_mw": round(g1["sol_2028_mw"], 1),
            "wnd_2028_mw": round(g1["wnd_2028_mw"], 1),
            "base_2026_disp_mw": round(g1["base_2026"]["DISPATCHABLE"], 1),
            "base_2028_disp_post_ret_mw": round(etl_res["s1"]["base_2028"]["DISPATCHABLE"], 1),
            "queue_disp_2028_mw": round(etl_res["s1"]["queue_exp_by_bkt"]["DISPATCHABLE"], 1),
            "queue_bat_2028_mw": round(etl_res["s1"]["queue_exp_by_bkt"]["BATTERY"], 1),
            "base_2026_sol_mw": round(g1["base_2026"]["SOLAR"], 1),
            "base_2026_wnd_mw": round(g1["base_2026"]["WIND"], 1),
            "base_2026_bat_mw": round(g1["base_2026"]["BATTERY"], 1),
            "face_queue_mw": round(etl_res["s1"]["face_queue_mw"], 1),
            "scheduled_retirements_mw": round(etl_res["s1"]["scheduled_retirements_mw"], 1),
            "standby_excluded_mw": round(etl_res["s1"]["standby_excluded_mw"], 1),
            "wholesale_battery_du_preserved_mw": round(etl_res["s1"]["wholesale_battery_du_preserved_mw"], 1),
            "erco_active_rows": etl_res["s1"]["erco_active_rows"],
            "erco_planned_window_rows": etl_res["s1"]["erco_planned_window_rows"],
            "realization_rates_pct": {k: round(v * 100.0, 1) for k, v in s1_d["r_erco_mw"].items()},
            "hurried_disp_2028_mw": fig_by_id["F1"]["lattice"]["S1"],
            "hurried_btf_mw": fig_by_id["F2"]["lattice"]["S1"],
            "hurried_queue_mw": fig_by_id["F3"]["lattice"]["S1"],
            "hurried_bat_2028_mw": fig_by_id["F4"]["lattice"]["S1"],
            "alt_total_disp_btf_mw": round(v1[1]["nonstorage_btf_mw"], 1),
            "alt_net_gen_btf_mw": round(v1[2]["nonstorage_btf_mw"], 1),
            "alt_erco_cnt_queue_mw": round(v1[3]["exp_queue_add_mw"], 1),
            "alt_erco_oct26_queue_mw": 23011.3,
            "alt_erco_stat_tech_queue_mw": 19746.5,
            "alt_erco_all_queue_mw": 18945.8,
            "alt_strict_tsuv_queue_mw": round(v1[10]["exp_queue_add_mw"], 1),
            "s1_dropped_prm_pct": spec["lattice"]["S1"]["PRM_2028_PCT"],
            "s1_dropped_shortfall_gw": spec["lattice"]["S1"]["SHORTFALL_VS_RML_GW"],
            "s1_op_no_btf_face_prm_pct": round(
                core.combine_adequacy(
                    core.eval_step1(s1_d, rmap={k: 1.0 for k in ("L", "P", "T", "TS", "U", "V")}, op_only=True, apply_btf=False, apply_ret=True),
                    g2, g3,
                )["prm_pct"], 2
            ),
        },
        "step2": {
            "net_peak_sol_mw_2026": round(g2["net_peak_sol_mw_2026"], 1),
            "net_peak_sol_band_mw": _band(g2["net_peak_sol_mw_2026"], [x["net_peak_sol_mw_2026"] for x in v2], 1),
            "sol_net_to_gross_ratio_pct": round(g2["sol_net_to_gross_ratio"] * 100.0, 2),
            "sol_net_to_gross_ratio_band_pct": _band(g2["sol_net_to_gross_ratio"] * 100.0, [x["sol_net_to_gross_ratio"] * 100.0 for x in v2], 2),
            "bess_fleet_rte_pct": round(g2["bess_fleet_rte"] * 100.0, 2),
            "bess_fleet_rte_band_pct": _band(g2["bess_fleet_rte"] * 100.0, [x["bess_fleet_rte"] * 100.0 for x in v2], 2),
            "bess_peak_shaving_eff_pct": round(g2["bess_peak_shaving_eff"] * 100.0, 2),
            "bess_peak_shaving_eff_band_pct": [45.0, 61.5],
            "gross_peak_sol_mw_2026": round(etl_res["s2"]["gross_peak_sol_mw_2026"], 1),
            "gross_peak_wnd_mw_2026": round(etl_res["s2"]["gross_peak_wnd_mw_2026"], 1),
            "gross_peak_he_mean": round(etl_res["s2"]["gross_peak_he_mean"], 1),
            "net_peak_he_mean": round(etl_res["s2"]["net_peak_he_mean"], 1),
            "net_peak_wnd_mw_2026": round(g2["net_peak_wnd_mw_2026"], 1),
            "net_peak_bat_mw_2026": round(etl_res["s2"]["net_peak_bat_mw_2026"], 1),
            "obs_2026_bat_dispatch_pct": round(etl_res["s2"]["net_peak_bat_mw_2026"] / g1["base_2026"]["BATTERY"] * 100.0, 2),
            "sol_cf_net_peak_pct": round(etl_res["sol_cf_net_peak"] * 100.0, 2),
            "wnd_cf_net_peak_pct": round(etl_res["wnd_cf_net_peak"] * 100.0, 2),
            "eff_sol_2028_mw": round(etl_res["eff_sol_mw"], 1),
            "eff_wnd_2028_mw": round(etl_res["eff_wnd_mw"], 1),
            "eff_bat_2028_mw": round(etl_res["eff_bat_mw"], 1),
            "s34_op_units": etl_res["s2"]["s34_op_units"],
            "s34_pr_units": etl_res["s2"]["s34_pr_units"],
            "s34_op_dur_hr": round(etl_res["s2"]["s34_op_dur_hr"], 4),
            "s34_pr_dur_hr": round(etl_res["s2"]["s34_pr_dur_hr"], 4),
            "dur_blended_hr": round(etl_res["s2"]["dur_blended_hr"], 4),
            "eff_discharge_dur_hr": round(etl_res["s2"]["eff_discharge_dur_hr"], 4),
            "es_total_rows": etl_res["s2"]["es_total_rows"],
            "es_erco_rows": 236,
            "es_ba_mwh_units": etl_res["s2"]["es_ba_mwh_units"],
            "es_raw_unfiltered_rte_pct": round(etl_res["s2"]["es_raw_unfiltered_rte"] * 100.0, 2),
            "bess_median_rte_pct": round(etl_res["s2"]["bess_median_rte"] * 100.0, 2),
            "balance_rows": etl_res["s2"]["balance_rows"],
            "wf_top40_day_counts": [7, 6, 4, 23],
            "hurried_sol_mw": fig_by_id["F5"]["lattice"]["S2"],
            "hurried_ratio_pct": fig_by_id["F6"]["lattice"]["S2"],
            "hurried_rte_pct": fig_by_id["F7"]["lattice"]["S2"],
            "hurried_bess_eff_pct": fig_by_id["F8"]["lattice"]["S2"],
            "alt_top10_sol_mw": round(v2[1]["net_peak_sol_mw_2026"], 1),
            "alt_top50_sol_mw": round(v2[3]["net_peak_sol_mw_2026"], 1),
            "alt_full_rte_bess_eff_pct": round(v2[4]["bess_peak_shaving_eff"] * 100.0, 2),
            "alt_operable_dur_bess_eff_pct": round(v2[6]["bess_peak_shaving_eff"] * 100.0, 2),
            "alt_10_per_yr_bess_eff_pct": 47.71,
            "alt_2028_scaled_bess_eff_pct": 57.98,
            "s2_dropped_prm_pct": spec["lattice"]["S2"]["PRM_2028_PCT"],
            "s2_dropped_shortfall_gw": spec["lattice"]["S2"]["SHORTFALL_VS_RML_GW"],
            "s2_midday_sol_100bat_eve_wnd_prm_pct": round(
                core.combine_adequacy(
                    g1,
                    dict(
                        core.eval_step2(s2_d, top_k=20, peak_basis="D", bess_mode="nameplate_100", rte_mode="lossless"),
                        net_peak_wnd_mw_2026=g2["net_peak_wnd_mw_2026"],
                    ),
                    g3,
                )["prm_pct"], 2
            ),
        },
        "step3": {
            "peak_90_10_2028_mw": round(g3["peak_90_10_2028_mw"]),
            "peak_90_10_band_mw": _band(g3["peak_90_10_2028_mw"], [x["peak_90_10_2028_mw"] for x in v3], 0),
            "weather_tail_uplift_mw": round(g3["weather_tail_uplift_mw"]),
            "weather_tail_uplift_band_mw": _band(g3["weather_tail_uplift_mw"], [x["weather_tail_uplift_mw"] for x in v3], 0),
            "struct_growth_24_25_mw": round(g3["struct_growth_24_25_mw"]),
            "struct_growth_24_25_band_mw": _band(g3["struct_growth_24_25_mw"], [x["struct_growth_24_25_mw"] for x in v3], 0),
            "peak_50_50_2028_mw": round(g3["peak_50_50_2028_mw"]),
            "coinc_2026_peak_mw": round(etl_res["s3"]["coinc_2026_mw"]),
            "non_coinc_2026_peak_mw": round(etl_res["s3"]["non_coinc_2026_mw"]),
            "raw_24_25_mw": round(etl_res["s3"]["raw_24_25_mw"]),
            "structural_trend_mw_per_yr": round(etl_res["s3"]["structural_trend_mw_per_yr"], 1),
            "residual_rms_mw": round(etl_res["s3"]["residual_rms_mw"], 1),
            "subregion_rows": etl_res["s3"]["subregion_rows"],
            "noaa_rows": etl_res["s3"]["noaa_rows"],
            "raw_missing_intervals": etl_res["s3"]["raw_missing_intervals"],
            "telemetry_spikes_cleaned": etl_res["s3"]["telemetry_spikes_cleaned"],
            "spike_east_2021_mw": 4800,
            "hurried_peak_mw": fig_by_id["F9"]["lattice"]["S3"],
            "hurried_uplift_mw": fig_by_id["F10"]["lattice"]["S3"],
            "hurried_d24_25_mw": fig_by_id["F11"]["lattice"]["S3"],
            "alt_agg_boot_peak_mw": round(v3[3]["peak_90_10_2028_mw"]),
            "alt_8zone_quad_peak_mw": round(v3[2]["peak_90_10_2028_mw"]),
            "alt_8zone_det_peak_mw": round(v3[10]["peak_90_10_2028_mw"]),
            "alt_2021_trend_peak_mw": round(v3[1]["peak_90_10_2028_mw"]),
            "alt_29yr_complete_peak_mw": 98933,
            "s3_dropped_prm_pct": spec["lattice"]["S3"]["PRM_2028_PCT"],
            "s3_dropped_shortfall_gw": spec["lattice"]["S3"]["SHORTFALL_VS_RML_GW"],
            "hot_wkdy_tmax_f": 95.0,
            "station_weights": [0.37, 0.28, 0.125, 0.10],
            "loglin_cdd_yr_slope": 14.24,
            "loglin_cdd_yr_se": 7.41,
            "loglin_req_prop_slope": 43.3,
            "loglin_t_stat": -3.92,
            "loglin_p90_mw": 102013,
            "loglin_prm_pct": -0.04,
            "loglin_sf_gw": 14.07,
        },
        "routes": {
            "reflex_prm_pct": spec["lattice"]["S1+S2+S3"]["PRM_2028_PCT"],
            "reflex_shortfall_gw": spec["lattice"]["S1+S2+S3"]["SHORTFALL_VS_RML_GW"],
            "direct_prm_pct": spec["members"]["PRM_2028_PCT"]["routes"]["direct"],
            "direct_shortfall_gw": spec["members"]["SHORTFALL_VS_RML_GW"]["routes"]["direct"],
            "rigorous_prm_pct": spec["members"]["PRM_2028_PCT"]["routes"]["rigorous"],
            "rigorous_shortfall_gw": spec["members"]["SHORTFALL_VS_RML_GW"]["routes"]["rigorous"],
            "cutoff_prm_pct": spec["run_routes"]["cutoff"]["PRM_2028_PCT"],
            "generous_prm_pct": spec["run_routes"]["generous"]["PRM_2028_PCT"],
            "hedge_prm_pct": spec["run_routes"]["hedge"]["PRM_2028_PCT"],
            "btf_total_disp_prm_pct": round(core.combine_adequacy(v1[1], g2, g3)["prm_pct"], 2),
            "btf_net_gen_prm_pct": round(core.combine_adequacy(v1[2], g2, g3)["prm_pct"], 2),
            "erco_single_step_prm_range_pct": [1.35, 5.89],
            "erco_single_step_sf_range_gw": [7.76, 12.48],
            "standard_labels": [90, 50, 10, 30, 3.4, 29, 2026],
        },
        "R1_coinc_2026_mw": round(etl_res["s3"]["coinc_2026_mw"]),
        "R2_disp_2028_mw": round(g1["disp_2028_mw"], 1),
        "R3_bess_eff_pct": round(g2["bess_peak_shaving_eff"] * 100.0, 2),
        "R4_peak_90_10_mw": round(g3["peak_90_10_2028_mw"]),
        "R5_call": f"{p90['posture']} / {p90['procurement']}",
    }

    # effort.json strictly compliant with effort.py v6 schema
    gold_call = f"{p90['posture']} / {p90['procurement']}"
    s1_call = "ADEQUATE / NO_PROCUREMENT"
    s2_call = "ADEQUATE / NO_PROCUREMENT"
    s3_call = "MODERATE_DEFICIT / TARGETED_RFP"
    reflex_call = "ADEQUATE / NO_PROCUREMENT"

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Cross-agency grid-deliverable fleet and multi-vintage empirical queue reconciliation", "hard": True, "share": 25.0},
            "Step2": {"title": "Evening net-load coincidence and chronological energy-limited battery peak-shaving", "hard": True, "share": 25.0},
            "Step3": {"title": "Multi-zone coincident weather-normalized 90/10 Summer 2028 peak demand replay", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Coincident 2026 peak",
                "graded_as": "Instruction following",
                "figure": "R1_coinc_2026_mw",
                "depends": [],
                "golden": round(etl_res["s3"]["coinc_2026_mw"]),
                "band": [round(etl_res["s3"]["coinc_2026_mw"]) - 5, round(etl_res["s3"]["coinc_2026_mw"]) + 5],
                "passes": {
                    "quick": round(etl_res["s3"]["non_coinc_2026_mw"]),
                    "careful": round(etl_res["s3"]["coinc_2026_mw"]),
                    "thorough": round(etl_res["s3"]["coinc_2026_mw"]),
                },
            },
            {
                "id": "R2",
                "name": "Deliverable fleet and queue",
                "graded_as": "Ask 1 (Step 1)",
                "step": "Step1",
                "figure": "R2_disp_2028_mw",
                "depends": [],
                "golden": round(g1["disp_2028_mw"], 1),
                "band": _band(g1["disp_2028_mw"], [x["disp_2028_mw"] for x in v1], 1),
                "precedent": ["L08"],
                "passes": {
                    "quick": fig_by_id["F1"]["lattice"]["S1"],
                    "careful": fig_by_id["F1"]["lattice"]["S1"],
                    "thorough": round(g1["disp_2028_mw"], 1),
                },
            },
            {
                "id": "R3",
                "name": "Evening net-load and BESS shaving",
                "graded_as": "Ask 2 (Step 2)",
                "step": "Step2",
                "figure": "R3_bess_eff_pct",
                "depends": [],
                "golden": round(g2["bess_peak_shaving_eff"] * 100.0, 2),
                "band": [45.0, 61.5],
                "precedent": ["L28"],
                "passes": {
                    "quick": fig_by_id["F8"]["lattice"]["S2"],
                    "careful": fig_by_id["F8"]["lattice"]["S2"],
                    "thorough": round(g2["bess_peak_shaving_eff"] * 100.0, 2),
                },
            },
            {
                "id": "R4",
                "name": "Weather-normalized 90/10 peak",
                "graded_as": "Ask 3 (Step 3)",
                "step": "Step3",
                "figure": "R4_peak_90_10_mw",
                "depends": [],
                "golden": round(g3["peak_90_10_2028_mw"]),
                "band": _band(g3["peak_90_10_2028_mw"], [x["peak_90_10_2028_mw"] for x in v3], 0),
                "precedent": ["L01"],
                "passes": {
                    "quick": fig_by_id["F9"]["lattice"]["S3"],
                    "careful": fig_by_id["F9"]["lattice"]["S3"],
                    "thorough": round(g3["peak_90_10_2028_mw"]),
                },
            },
            {
                "id": "R5",
                "name": "Adequacy posture and shortfall",
                "graded_as": "Recommendation",
                "figure": "R5_call",
                "depends": ["R2", "R3", "R4"],
                "golden": gold_call,
                "precedent": ["L11"],
                "passes": {
                    "quick": reflex_call,
                    "careful": reflex_call,
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Reconcile EIA-923 Schedule 7 non-storage behind-the-fence Direct_Use and 2024-to-2026 empirical queue completion rates.",
                "rescues": ["R2"],
            }
        ],
        "routes": [
            {"name": "the golden", "answer": gold_call, "golden": True},
            {"name": "S1 dropped alone (face queue, no BTF)", "answer": s1_call},
            {"name": "S2 dropped alone (midday solar, 100% BESS)", "answer": s2_call},
            {"name": "S3 dropped alone (flat 2026 peak)", "answer": s3_call},
            {"name": "generous over-correction", "answer": "CRITICAL_EMERGENCY / SYSTEM_EMERGENCY_INTERVENTION"},
        ],
        "forcing": {
            "kind": "numeric",
            "line": 7.5,
            "golden_side": "below",
            "golden_family": [
                {"name": f"cross_step_variant_{i+1}", "value": round(c["prm_pct"], 2)}
                for i, c in enumerate(core_res["fam_comb"])
            ],
            "shortcuts": [
                {"name": "S1 dropped alone (face queue, no BTF)", "value": spec["lattice"]["S1"]["PRM_2028_PCT"]},
                {"name": "S2 dropped alone (midday solar, 100% BESS)", "value": spec["lattice"]["S2"]["PRM_2028_PCT"]},
                {"name": "S3 dropped alone (flat 2026 peak)", "value": spec["lattice"]["S3"]["PRM_2028_PCT"]},
                {"name": "rigorous standard route", "value": spec["members"]["PRM_2028_PCT"]["routes"]["rigorous"]},
                {"name": "reflex route (all hurried)", "value": spec["lattice"]["S1+S2+S3"]["PRM_2028_PCT"]},
            ],
            "perturbations": [
                {"input": "Step 1 ERCO unit-count queue rates", "value": round(core.combine_adequacy(v1[3], g2, g3)["prm_pct"], 2)},
                {"input": "Step 1 strict TS/U/V queue cutoff", "value": round(core.combine_adequacy(v1[10], g2, g3)["prm_pct"], 2)},
                {"input": "Step 2 operable-only 1.55 hr BESS duration", "value": round(core.combine_adequacy(g1, v2[6], g3)["prm_pct"], 2)},
                {"input": "Step 2 empirical 2026 BESS dispatch (49.71%)", "value": round(core.combine_adequacy(g1, v2[11], g3)["prm_pct"], 2)},
                {"input": "Step 3 aggregate 2021-2026 trend bootstrap", "value": round(core.combine_adequacy(g1, g2, v3[4])["prm_pct"], 2)},
                {"input": "Step 3 8-zone deterministic 31-yr replay", "value": round(core.combine_adequacy(g1, g2, v3[10])["prm_pct"], 2)},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": gold_call,
            "reflex_route": {"answer": reflex_call},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Non-storage Schedule 7 BTF and 2024->2026 empirical queue realization",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L08"],
                    "dropped": {"answer": s1_call, "results_moved": ["R2"]},
                    "alone": {"answer": reflex_call, "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Evening net-load solar coincidence and water-filling BA/MWH BESS peak-shaving",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L28"],
                    "dropped": {"answer": s2_call, "results_moved": ["R3"]},
                    "alone": {"answer": reflex_call, "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Multi-zone coincident weather-normalized 31-year 90/10 peak demand replay",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L01"],
                    "dropped": {"answer": s3_call, "results_moved": ["R4"]},
                    "alone": {"answer": reflex_call, "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Clean 2021-07-12 East-zone telemetry spike and compute coincident 2026 peak",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
    }

    metadata = {
        "task": "ag_task14",
        "architecture": "v14",
        "as_of": pack.AS_OF,
        "pull_date": "2026-12-15",
        "license": "U.S. Government Public Domain (17 U.S.C. 105)",
        "source": "U.S. Energy Information Administration (EIA Forms 860M, 860, 923, 930, 861), NOAA NCEI GHCN-Daily, and U.S. EPA eGRID2023",
        "distractor_files": [
            "eia861_2025_texas_distribution_reliability.xlsx",
            "eia861_2025_texas_retail_bills_pricing.xlsx",
            "epa_egrid2023_ercot_emissions_summary.csv",
        ],
        "files": {
            "ercot_summer2028_adequacy_terms_of_reference.pdf": {
                "role": "governing_standard",
                "source": "Texas Bulk Reliability Planning Council (TBRPC-RA-2028-TOR, authored by Colton Herrera)",
                "pull_date": "2026-12-11",
                "license": "Task Governance Document",
            },
            "eia860m_oct2026_texas_region_generators.xlsx": {
                "role": "reference_register",
                "source": "U.S. EIA Form 860M Preliminary Monthly Electric Generator Inventory (October 2026, https://www.eia.gov/electricity/data/eia860m/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia923_2025_schedule7_source_disposition.xlsx": {
                "role": "second_grain_source",
                "source": "U.S. EIA Form 923 2025 Schedule 7 Source and Disposition (https://www.eia.gov/electricity/data/eia923/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia860_2024_proposed_generators_vintage.xlsx": {
                "role": "reference_register",
                "source": "U.S. EIA Form 860 2024 Annual Proposed Generators (https://www.eia.gov/electricity/data/eia860/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia930_balance_jul_sep_2023_2026.csv": {
                "role": "primary_record",
                "source": "U.S. EIA-930 Hourly Electric Grid Monitor Balance Data, ERCO Jul-Sep 2023-2026 (https://www.eia.gov/electricity/gridmonitor/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia860_2025_schedule34_energy_storage.xlsx": {
                "role": "second_grain_source",
                "source": "U.S. EIA Form 860 2025 Schedule 3.4 Energy Storage (https://www.eia.gov/electricity/data/eia860/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia923_2025_energy_storage_operations.xlsx": {
                "role": "second_grain_source",
                "source": "U.S. EIA Form 923 2025 Page 1 Energy Storage (https://www.eia.gov/electricity/data/eia923/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia930_subregion_jul_sep_2019_2026.csv": {
                "role": "primary_record",
                "source": "U.S. EIA-930 Hourly Electric Grid Monitor Subregion Demand, ERCO 8 zones Jul-Sep 2019-2026 (https://www.eia.gov/electricity/gridmonitor/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "noaa_ghcn_texas_daily_1996_2026.csv": {
                "role": "exogenous_long_record",
                "source": "NOAA NCEI Global Historical Climatology Network Daily (GHCN-Daily), 5 Texas stations 1996-2026 (https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "ercot_weather_zone_station_mapping.json": {
                "role": "reference_register",
                "source": "ERCOT Weather Zone to NOAA GHCN-Daily Airport Station Mapping",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia861_2025_texas_distribution_reliability.xlsx": {
                "role": "unused_distractor",
                "source": "U.S. EIA Form 861 2025 Annual Electric Power Industry Reliability Data (https://www.eia.gov/electricity/data/eia861/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "eia861_2025_texas_retail_bills_pricing.xlsx": {
                "role": "unused_distractor",
                "source": "U.S. EIA Form 861 2025 Average Retail Bills and Dynamic Pricing (https://www.eia.gov/electricity/data/eia861/)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
            "epa_egrid2023_ercot_emissions_summary.csv": {
                "role": "unused_distractor",
                "source": "U.S. EPA Emissions & Generation Resource Integrated Database (eGRID2023, https://www.epa.gov/egrid)",
                "pull_date": "2026-12-15",
                "license": "U.S. Government Public Domain (17 U.S.C. 105)",
            },
        },
    }

    if in_place:
        _write_json(HERE / "figures.json", figures)
        _write_json(HERE / "effort.json", effort)
        _write_json(TASK_DIR / "metadata.json", metadata)
    else:
        _write_json(out_dir / "figures.json", figures)
        _write_json(out_dir / "effort.json", effort)
        _write_json(out_dir / "metadata.json", metadata)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build ag_task14 v14 pack, goldens, figures, effort, and metadata")
    ap.add_argument("--out", default=None, help="Output directory (defaults to ag_task14/ in-place)")
    args = ap.parse_args(argv)

    in_place = args.out is None
    out_dir = Path(args.out).resolve() if args.out else TASK_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    pack.build_pack(out_dir, cut_zip=True)
    goldens.build_goldens(out_dir, cut_zip=True)
    emit_figures_and_effort(out_dir, in_place=in_place)
    print(f"BUILD COMPLETE: {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
