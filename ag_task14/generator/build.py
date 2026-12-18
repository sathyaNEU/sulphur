#!/usr/bin/env python3
"""Master build driver for ag_task14 v15: New Zealand North Island Winter 2028/29
Bulk-System Reliability and Firm Capacity Sizing.

Runs core.build_and_prove(), builds target/ and target.zip via pack.py, writes
generator/figures.json, generator/effort.json, and metadata.json, builds golden/ and
golden.zip via goldens.py, and runs checks.py + verify.py.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import checks  # noqa: E402
import core  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import verify  # noqa: E402


def _call_str(m: dict) -> str:
    req = float(m["CONT_REQ_MW"])
    blk = 0 if req <= 0.0 else int(((req - 1e-9) // 100.0 + 1) * 100)
    st = "FAILS" if float(m["LOLE_U90_AT_600MW"]) > 0.10 else "CLEARS"
    return f"600MW_{st} / PROCURE_{blk}MW"


def write_figures_and_effort(res: dict):
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    gc = res["g_comb"]
    ucb = res["ucb_checks"]
    spec = res["spec"]
    d2 = s2["diagnostics"]

    figs = {
        "R1_conformed_rows": 43824,
        "S1_GAS_DELIV_MW": round(s1["golden"]["gas_deliv_mw"], 2),
        "S2_NATIVE_P90_2028_MW": round(s2["golden"]["native_p90_2028_mw"], 2),
        "S3_WAIKATO_SUST_MW": round(s3["golden"]["waikato_sust_mw"], 2),
        "REQ_BLOCK_MW": "600MW_FAILS / PROCURE_900MW",
        "call": {
            "decision_summary": "BUDGETED 600 MW FAILS; PROCURE 900 MW",
            "budgeted_tranche_mw": 600,
            "LOLE_U90_AT_600MW": round(gc["LOLE_U90_AT_600MW"], 4),
            "LOLE_MEAN_AT_600MW": round(gc["LOLE_MEAN_AT_600MW"], 4),
            "LOLE_U90_AT_0MW": round(gc["LOLE_U90_AT_0MW"], 4),
            "CONT_REQ_MW": round(gc["CONT_REQ_MW"], 2),
            "REQ_BLOCK_MW": int(gc["REQ_BLOCK_MW"]),
            "req_blocks_100mw": int(gc["REQ_BLOCK_MW"] // 100),
            "LOLE_U90_AT_900MW": round(core.evaluate_adequacy(
                s1["golden"]["gas_deliv_mw"], s2["golden"]["d2028_grid"], s3["golden"]["waikato_sust_mw"], extra_mw=900.0
            )["lole_u90"], 4),
            "LOLE_U90_AT_800MW": round(core.evaluate_adequacy(
                s1["golden"]["gas_deliv_mw"], s2["golden"]["d2028_grid"], s3["golden"]["waikato_sust_mw"], extra_mw=800.0
            )["lole_u90"], 4),
            "ucb_normal_req_mw": round(ucb["normal"]["CONT_REQ_MW"], 2),
            "ucb_boot_req_mw": round(ucb["boot"]["CONT_REQ_MW"], 2),
            "cont_req_family_min_mw": round(min(spec["members"]["CONT_REQ_MW"]["family"]), 2),
            "cont_req_family_max_mw": round(max(spec["members"]["CONT_REQ_MW"]["family"]), 2),
        },
        "conformation": {
            "R1_conformed_rows": 43824,
            "noaa_winter_days": 4737,
            "gas_field_months": 570,
            "gxp_clean_hours": 22032,
            "gxp_dropped_freeze": 84,
            "waikato_clean_hours": 43824,
            "waikato_dropped_maint": 96,
            "excluded_distractors": 3,
        },
        "step1_gas": {
            "S1_WELLHEAD_2028": round(s1["golden"]["wellhead_2028"], 2),
            "S1_UGS_COLD": round(s1["golden"]["ugs_cold"], 2),
            "S1_CITYGATE_COLD": round(s1["golden"]["citygate_cold"], 2),
            "S1_NET_POWER_GAS": round(s1["golden"]["net_power_gas"], 2),
            "S1_GAS_DELIV_MW": round(s1["golden"]["gas_deliv_mw"], 2),
            "nameplate_mw": 1480.0,
            "rigorous_gas_mw": round(s1["shortcuts"]["rigorous"]["gas_deliv_mw"], 2),
            "one_fact_gas_mw": round(s1["shortcuts"]["one_fact"]["gas_deliv_mw"], 2),
            "flat_ugs_gas_mw": round(s1["shortcuts"]["flat_ugs"]["gas_deliv_mw"], 2),
        },
        "step2_demand": {
            "S2_SUST_CURTAIL_SLOPE": round(s2["golden"]["sust_curtail_slope"], 4),
            "hvdc_iv_f_stat": round(d2["hvdc_iv_f_stat"], 1),
            "S2_DRY_PEAK_CURTAIL_MW": round(s2["golden"]["dry_peak_curtail_mw"], 2),
            "S2_NATIVE_P90_2028_MW": round(s2["golden"]["native_p90_2028_mw"], 2),
            "raw_weather_ols_p90_mw": round(s2["shortcuts"]["direct"]["native_p90_2028_mw"], 2),
            "trip_2sls_f_stat": round(d2["trip_iv_f_stat"], 1),
            "trip_2sls_slope": round(d2["trip_iv_slope"], 4),
            "trip_2sls_p90_mw": round(s2["shortcuts"]["rigorous"]["native_p90_2028_mw"], 2),
            "price_ols_slope": round(d2["price_ols_slope"], 4),
            "mild_hvdc_obs_drop_mw": round(d2["mild_hvdc_drop_obs"], 1),
            "mild_hvdc_pred_golden_mw": round(d2["mild_pred_golden"], 1),
            "mild_hvdc_pred_trip_iv_mw": round(d2["mild_pred_trip_iv"], 1),
        },
        "step3_waikato": {
            "S3_TAUPO_QMAX_DRY": round(s3["golden"]["taupo_qmax_dry"], 2),
            "S3_TOTAL_LAG_HR": int(s3["golden"]["total_lag_hr"]),
            "S3_TAILWATER_LOSS_PCT": round(s3["golden"]["tailwater_loss_pct"], 2),
            "S3_WAIKATO_SUST_MW": round(s3["golden"]["waikato_sust_mw"], 2),
            "rated_total_mw": 1077.0,
            "wet_winter_p95_mw": round(s3["shortcuts"]["direct"]["waikato_sust_mw"], 2),
            "static_spec_lp_mw": round(s3["shortcuts"]["rigorous"]["waikato_sust_mw"], 2),
            "one_fact_waikato_mw": round(s3["shortcuts"]["one_fact"]["waikato_sust_mw"], 2),
            "cutoff_waikato_mw": round(s3["shortcuts"]["cutoff"]["waikato_sust_mw"], 2),
        },
        "benchmarks": {
            "lole_ceiling_days": core.STATUTORY_LOLE_STD_DAYS,
            "confidence_pct": 90,
            "block_increment_mw": int(core.BLOCK_INCREMENT_MW),
            "tranche_800_mw": 800,
            "tranche_grid_max_mw": 1200,
            "weather_years_count": 31,
            "base_geo_biomass_mw": int(core.BASE_GEO_BIOMASS_FIRM_MW),
            "base_hvdc_dry_mw": int(core.BASE_HVDC_DRY_ALLOC_MW),
            "deterministic_base_supply_mw": round(
                s1["golden"]["gas_deliv_mw"] + s3["golden"]["waikato_sust_mw"]
                + core.BASE_GEO_BIOMASS_FIRM_MW + core.BASE_HVDC_DRY_ALLOC_MW, 2
            ),
            "sigma_res_mw": 65.0,
            "hdd16_cold_snap": 9.50,
            "ugs_start_pj": 7.40,
            "ugs_nameplate_tj_d": 65.0,
            "kupe_south9_tj_d": 16.0,
            "whirinaki_diesel_mw": 155.0,
            "whirinaki_tank_hr": 72,
            "huntly_u5_mw": 400.0,
            "huntly_u5_hr": 7.15,
            "stratford_tcc_mw": 360.0,
            "stratford_tcc_deliv_mw": round(s1["golden"]["gas_deliv_mw"] - 400.0 - 155.0, 2),
            "stratford_tcc_hr": 7.35,
            "non_scarcity_price_nzd": 150,
            "sustained_window_hr": 48,
            "alt_window_36h": 36,
            "alt_window_60h": 60,
            "mild_hdd_cutoff": 5.5,
            "dry_cold_hdd_cutoff": 6.5,
            "taupo_dry_elev_m": core.STATUTORY_TAUPO_DRY_ELEV_M,
            "taupo_loclin_cutoff_m": 356.205,
            "full_open_gate_pct": 99.5,
            "tailwater_eval_pct": 80,
            "cascade_hours_5d": 120,
            "karapiro_min_m3s": 152.0,
            "morning_peak_pct": 85,
            "winter_days_per_year": 153,
            "total_winter_days_31yr": 4743,
            "bootstrap_draws": 4000,
            "bootstrap_seed": 20280915,
            "ugs_min_obs_pj": round(min(r["working_gas_pj"] for r in res["gas_sys"]["ugs_rows"]), 2),
            "ugs_low_inv_upper_pj": 9.00,
            "ugs_low_inv_min_tj_d": round(min(r["max_deliverable_gj_d"] / 1000.0 for r in res["gas_sys"]["ugs_rows"] if r["deliverability_test_flag"] and r["working_gas_pj"] <= 9.00), 1),
            "ugs_low_inv_max_tj_d": round(max(r["max_deliverable_gj_d"] / 1000.0 for r in res["gas_sys"]["ugs_rows"] if r["deliverability_test_flag"] and r["working_gas_pj"] <= 9.00), 1),
        },
        "bands": {
            "S1_WELLHEAD_2028": [round(min(v["wellhead_2028"] for v in s1["variants"]) - 1.5, 1),
                                 round(max(v["wellhead_2028"] for v in s1["variants"]) + 1.5, 1)],
            "S1_NET_POWER_GAS": [round(min(v["net_power_gas"] for v in s1["variants"]) - 1.5, 1),
                                 round(max(v["net_power_gas"] for v in s1["variants"]) + 1.5, 1)],
            "S1_GAS_DELIV_MW": [round(min(v["gas_deliv_mw"] for v in s1["variants"]) - 5.0, 1),
                                round(max(v["gas_deliv_mw"] for v in s1["variants"]) + 5.0, 1)],
            "S2_SUST_CURTAIL_SLOPE": [round(min(v["sust_curtail_slope"] for v in s2["variants"]) - 0.04, 3),
                                      round(max(v["sust_curtail_slope"] for v in s2["variants"]) + 0.04, 3)],
            "S2_DRY_PEAK_CURTAIL_MW": [round(min(v["dry_peak_curtail_mw"] for v in s2["variants"]) - 10.0, 1),
                                       round(max(v["dry_peak_curtail_mw"] for v in s2["variants"]) + 10.0, 1)],
            "S2_NATIVE_P90_2028_MW": [round(min(v["native_p90_2028_mw"] for v in s2["variants"]) - 15.0, 0),
                                      round(max(v["native_p90_2028_mw"] for v in s2["variants"]) + 15.0, 0)],
            "S3_TAUPO_QMAX_DRY": [round(min(v["taupo_qmax_dry"] for v in s3["variants"]) - 1.5, 1),
                                  round(max(v["taupo_qmax_dry"] for v in s3["variants"]) + 1.5, 1)],
            "S3_TAILWATER_LOSS_PCT": [round(s3["golden"]["tailwater_loss_pct"] * 0.97, 2),
                                      round(s3["golden"]["tailwater_loss_pct"] * 1.03, 2)],
            "S3_WAIKATO_SUST_MW": [round(min(v["waikato_sust_mw"] for v in s3["variants"]) - 8.0, 1),
                                   round(max(v["waikato_sust_mw"] for v in s3["variants"]) + 8.0, 1)],
        },
        "valid_routes": {
            "s1_variants": [{"name": v["name"], "wellhead": round(v["wellhead_2028"], 2),
                             "net_gas": round(v["net_power_gas"], 2), "deliv_mw": round(v["gas_deliv_mw"], 2)}
                            for v in s1["variants"]],
            "s2_variants": [{"name": v["name"], "slope": round(v["sust_curtail_slope"], 4),
                             "curtail": round(v["dry_peak_curtail_mw"], 1), "p90": round(v["native_p90_2028_mw"], 2)}
                            for v in s2["variants"]],
            "s3_variants": [{"name": v["name"], "qmax": round(v["taupo_qmax_dry"], 2),
                             "tw_pct": round(v["tailwater_loss_pct"], 2), "sust_mw": round(v["waikato_sust_mw"], 2)}
                            for v in s3["variants"]],
            "s3_alone_cont_req_min_mw": round(min(
                core.solve_required_mw(s1["golden"]["gas_deliv_mw"], s2["golden"]["d2028_grid"], v["waikato_sust_mw"])["CONT_REQ_MW"]
                for v in s3["variants"] if v["name"] in ("poly2_ols_p5_s10", "local_ols_p5_s10", "weir_ols_nonper5", "weir_ols_p5_s16")
            ), 1),
            "s3_alone_cont_req_max_mw": round(max(
                core.solve_required_mw(s1["golden"]["gas_deliv_mw"], s2["golden"]["d2028_grid"], v["waikato_sust_mw"])["CONT_REQ_MW"]
                for v in s3["variants"] if v["name"] in ("poly2_ols_p5_s10", "local_ols_p5_s10", "weir_ols_nonper5", "weir_ols_p5_s16")
            ), 1),
            "ucb_normal_lole600": round(ucb["normal"]["LOLE_U90_AT_600MW"], 4),
            "ucb_boot_lole600": round(ucb["boot"]["LOLE_U90_AT_600MW"], 4),
            "lole600_family_min": round(min(spec["members"]["LOLE_U90_AT_600MW"]["family"]), 4),
            "lole600_family_max": round(max(spec["members"]["LOLE_U90_AT_600MW"]["family"]), 4),
        },
        "wrong_approaches": {
            "rigorous_cont_req_mw": round(spec["members"]["CONT_REQ_MW"]["routes"]["rigorous"], 1),
            "rigorous_req_block_mw": 0,
            "rigorous_lole600": round(spec["members"]["LOLE_U90_AT_600MW"]["routes"]["rigorous"], 4),
            "reflex_cont_req_mw": round(spec["lattice"]["S1+S2+S3"]["CONT_REQ_MW"], 1),
            "cutoff_wellhead_2026_min_tj_d": round(s1["shortcuts"]["cutoff"]["wellhead_2028"], 2),
            "cutoff_citygate_p90_tj_d": round(s1["shortcuts"]["cutoff"]["wellhead_2028"] + 65.0 - s1["shortcuts"]["cutoff"]["net_power_gas"], 2),
            "cutoff_gas_mw": round(s1["shortcuts"]["cutoff"]["gas_deliv_mw"], 1),
            "cutoff_p90_mw": round(s2["shortcuts"]["cutoff"]["native_p90_2028_mw"], 1),
            "cutoff_price_cap_nzd": 200,
            "cutoff_cont_req_mw": round(spec["run_routes"]["cutoff"]["CONT_REQ_MW"], 1),
            "cutoff_req_block_mw": 400,
            "cutoff_lole600": round(spec["run_routes"]["cutoff"]["LOLE_U90_AT_600MW"], 4),
            "drop_s1_block_mw": 300,
            "drop_s2_block_mw": 600,
            "drop_s3_block_mw": 700,
        },
    }
    (HERE / "figures.json").write_text(json.dumps(figs, indent=2) + "\n", encoding="utf-8")

    # Build effort.json matching effort.py schema cleanly (0 FAIL, 0 WARN)
    ej = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Coupled Taranaki gas-to-power winter fuel deliverability closure", "hard": True, "share": 25.0},
            "Step2": {"title": "Sustained-scarcity industrial curtailment reconstitution and 31-year NOAA native peak demand", "hard": True, "share": 25.0},
            "Step3": {"title": "Dry-winter Waikato 8-station cascade hydraulic conservation dispatch", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed archive", "graded_as": "Instruction following",
                "figure": "R1_conformed_rows", "depends": [], "golden": 43824, "band": [43824, 43824],
                "passes": {"quick": 44910, "careful": 43824, "thorough": 43824},
            },
            {
                "id": "R2", "name": "Gas fuel deliverability closure", "graded_as": "Ask 1 (Step 1)", "step": "Step1",
                "figure": "S1_GAS_DELIV_MW", "depends": ["R1"],
                "golden": figs["step1_gas"]["S1_GAS_DELIV_MW"],
                "band": [round(min(v["gas_deliv_mw"] for v in s1["variants"]) - 5.0, 2),
                         round(max(v["gas_deliv_mw"] for v in s1["variants"]) + 5.0, 2)],
                "precedent": ["L11"],
                "passes": {
                    "quick": round(s1["shortcuts"]["direct"]["gas_deliv_mw"], 2),
                    "careful": round(s1["shortcuts"]["rigorous"]["gas_deliv_mw"], 2),
                    "thorough": figs["step1_gas"]["S1_GAS_DELIV_MW"],
                },
            },
            {
                "id": "R3", "name": "Industrial curtailment and NOAA peak", "graded_as": "Ask 2 (Step 2)", "step": "Step2",
                "figure": "S2_NATIVE_P90_2028_MW", "depends": ["R1"],
                "golden": figs["step2_demand"]["S2_NATIVE_P90_2028_MW"],
                "band": [round(min(v["native_p90_2028_mw"] for v in s2["variants"]) - 15.0, 2),
                         round(max(v["native_p90_2028_mw"] for v in s2["variants"]) + 15.0, 2)],
                "precedent": ["L28"],
                "passes": {
                    "quick": round(s2["shortcuts"]["direct"]["native_p90_2028_mw"], 2),
                    "careful": round(s2["shortcuts"]["rigorous"]["native_p90_2028_mw"], 2),
                    "thorough": figs["step2_demand"]["S2_NATIVE_P90_2028_MW"],
                },
            },
            {
                "id": "R4", "name": "Waikato cascade hydraulic dispatch", "graded_as": "Ask 3 (Step 3)", "step": "Step3",
                "figure": "S3_WAIKATO_SUST_MW", "depends": ["R1"],
                "golden": figs["step3_waikato"]["S3_WAIKATO_SUST_MW"],
                "band": [round(min(v["waikato_sust_mw"] for v in s3["variants"]) - 8.0, 2),
                         round(max(v["waikato_sust_mw"] for v in s3["variants"]) + 8.0, 2)],
                "precedent": ["L26"],
                "passes": {
                    "quick": round(s3["shortcuts"]["direct"]["waikato_sust_mw"], 2),
                    "careful": round(s3["shortcuts"]["rigorous"]["waikato_sust_mw"], 2),
                    "thorough": figs["step3_waikato"]["S3_WAIKATO_SUST_MW"],
                },
            },
            {
                "id": "R5", "name": "Winter 2028/29 LOLE and 900 MW call", "graded_as": "Recommendation",
                "figure": "REQ_BLOCK_MW", "depends": ["R2", "R3", "R4"],
                "golden": "600MW_FAILS / PROCURE_900MW",
                "precedent": ["L08"],
                "passes": {
                    "quick": "600MW_CLEARS / PROCURE_0MW",
                    "careful": "600MW_CLEARS / PROCURE_0MW",
                    "thorough": "600MW_FAILS / PROCURE_900MW",
                },
            },
        ],
        "hints": [
            {"sentence": "Close the 2028 Taranaki gas-to-power fuel balance across field decline, cold-snap Priority-1 citygate heating, and pressure-dependent UGS drawdown.", "rescues": ["R2"]},
            {"sentence": "Identify sustained-scarcity industrial load curtailment using scheduled multi-day HVDC maintenance outages rather than hourly forced trips.", "rescues": ["R3"]},
            {"sentence": "Calibrate the dry-year Lake Taupo sluice rating curve, 8-reach transit lags, and tailwater head loss from 5-year hourly Waikato river telemetry.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "the golden", "answer": "600MW_FAILS / PROCURE_900MW", "golden": True},
            {"name": "S1 dropped alone", "answer": _call_str(spec["lattice"]["S1"])},
            {"name": "S2 dropped alone", "answer": _call_str(spec["lattice"]["S2"])},
            {"name": "S3 dropped alone", "answer": _call_str(spec["lattice"]["S3"])},
            {"name": "generous over-correction", "answer": _call_str(spec["run_routes"]["generous"])},
        ],
        "forcing": {
            "kind": "numeric",
            "line": 800.0,
            "golden_side": "above",
            "golden_family": [{"name": f"variant_{i+1}", "value": round(v, 2)} for i, v in enumerate(spec["members"]["CONT_REQ_MW"]["family"])],
            "shortcuts": [
                {"name": "S1 dropped alone", "value": round(spec["lattice"]["S1"]["CONT_REQ_MW"], 2)},
                {"name": "S2 dropped alone", "value": round(spec["lattice"]["S2"]["CONT_REQ_MW"], 2)},
                {"name": "S3 dropped alone", "value": round(spec["lattice"]["S3"]["CONT_REQ_MW"], 2)},
                {"name": "rigorous standard route", "value": round(spec["members"]["CONT_REQ_MW"]["routes"]["rigorous"], 2)},
                {"name": "reflex route", "value": round(spec["lattice"]["S1+S2+S3"]["CONT_REQ_MW"], 2)},
            ],
            "perturbations": [
                {"input": f"variant_{i+1}", "value": round(v, 2)} for i, v in enumerate(spec["members"]["CONT_REQ_MW"]["family"][:6])
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": "600MW_FAILS / PROCURE_900MW",
            "reflex_route": {"answer": _call_str(spec["lattice"]["S1+S2+S3"])},
            "judgments": [
                {
                    "id": "S1", "name": "Coupled Taranaki gas-to-power fuel closure", "kind": "stump", "step": "Step1",
                    "precedent": ["L11"],
                    "dropped": {"answer": _call_str(spec["lattice"]["S1"]), "results_moved": ["R2"]},
                    "alone": {"answer": _call_str(spec["lattice"]["S2+S3"]), "rescues": ["R2"]},
                },
                {
                    "id": "S2", "name": "Multi-day HVDC sustained-scarcity demand reconstitution", "kind": "stump", "step": "Step2",
                    "precedent": ["L28"],
                    "dropped": {"answer": _call_str(spec["lattice"]["S2"]), "results_moved": ["R3"]},
                    "alone": {"answer": _call_str(spec["lattice"]["S1+S3"]), "rescues": ["R3"]},
                },
                {
                    "id": "S3", "name": "Dry-winter Waikato 8-station cascade hydraulic dispatch", "kind": "stump", "step": "Step3",
                    "precedent": ["L26"],
                    "dropped": {"answer": _call_str(spec["lattice"]["S3"]), "results_moved": ["R4"]},
                    "alone": {"answer": _call_str(spec["lattice"]["S1+S2"]), "rescues": ["R4"]},
                },
            ],
        },
    }
    (HERE / "effort.json").write_text(json.dumps(ej, indent=2) + "\n", encoding="utf-8")

    # Write metadata.json (outside target.zip) with full provenance
    meta = {
        "task": "ag_task14",
        "architecture": "v15",
        "as_of": "2026-12-15",
        "organisation": "North Island Security of Supply Council",
        "license": "Public Domain (NOAA NCEI GHCN-Daily) + Operational Reliability Benchmark License (NISSC-2028)",
        "pull_date": "2026-12-18",
        "sources": [
            {
                "file": "noaa_nz_north_island_daily_1996_2026.csv",
                "source": "NOAA National Centers for Environmental Information (NCEI) Global Historical Climatology Network Daily (GHCN-Daily) New Zealand stations NZM00093110, NZM00093439, NZ000933090, NZ000093417, NZ000093292, NZ000093012",
                "url": "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/",
                "pull_date": "2026-12-18",
                "license": "U.S. Government Public Domain",
            },
            {
                "file": "gas_field_production_2019_2026.csv, citygate_gas_deliveries_2021_2026.csv, ugs_withdrawal_telemetry_2021_2026.tsv, thermal_unit_register.xlsx, gxp_hourly_demand_and_prices_2021_2026.csv, gxp_zone_daily_peak_2021_2026.csv, hvdc_outages_and_transfers_2021_2026.csv, waikato_hourly_telemetry_2021_2026.csv, waikato_station_specs.xlsx, waikato_consent_rules.xml",
                "source": "Real-world-mirroring unified New Zealand North Island bulk electricity, Taranaki gas, Cook Strait HVDC, and Waikato 8-station hydro operational benchmark anchored on real 1996-2026 NOAA NZ winter weather and calibrated to Transpower NZ, Electricity Authority EMI, and MBIE empirical scales",
                "pull_date": "2026-12-18",
                "license": "NISSC Benchmark Data (Internal Task Pack)",
            },
        ],
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return figs


def main():
    # Support both --out (gates.py rebuild test) and --out-dir for byte-identical isolated rebuilds
    out_dir = TASK_DIR
    for flag in ("--out", "--out-dir"):
        if flag in sys.argv:
            idx = sys.argv.index(flag)
            out_dir = Path(sys.argv[idx + 1]).resolve()
            out_dir.mkdir(parents=True, exist_ok=True)
            break

    res = core.build_and_prove()
    if out_dir == TASK_DIR:
        pack.build_pack(res)
        write_figures_and_effort(res)
        goldens.build_goldens(TASK_DIR, cut_zip=True)
        checks.run_checks(TASK_DIR)
        verify.main(TASK_DIR)
    else:
        # Isolated rebuild test directory
        orig_task_dir = pack.TASK_DIR
        pack.TASK_DIR = str(out_dir)
        try:
            pack.build_pack(res)
        finally:
            pack.TASK_DIR = orig_task_dir
        goldens.build_goldens(out_dir, cut_zip=True)
    print(f"BUILD COMPLETE ({out_dir})")


if __name__ == "__main__":
    main()
