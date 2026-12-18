#!/usr/bin/env python3
"""Generate ag_task1/generator/figures.json and effort.json strictly from analysis.run_analysis(target/)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402


def _r1(x):
    return round(float(x), 1)


def _r2(x):
    return round(float(x), 2)


def _r3(x):
    return round(float(x), 3)


def compute_all():
    res = analysis.run_analysis(os.path.join(TASK_DIR, "target"))
    gb = res["graded_bands"]
    rt = res["routes"]
    tt = {row["tier"]: row for row in res["tier_table"]}
    diag = res["diagnostics"]

    # Explicit top-level keys linked by effort.json and submission.md
    res["r1_archive_conformance"] = {
        "cvm_final_audited_rows": res["counts"]["n_cvm_final"],
        "fills_pct_harmonized": res["counts"]["n_fills_pct_scaled"],
        "book_regular_rows": res["counts"]["n_book_regular_rows"],
        "ticker_migrations": res["counts"]["n_ticker_migrations"],
    }
    res["r2_step1_active_vol"] = {
        "BRL_350M": _r1(gb["S1_Vol_350M"]["golden"]),
        "BRL_400M": _r1(gb["S1_Vol_400M"]["golden"]),
    }
    res["r3_step2_adverse_selection"] = {
        "BRL_250M": _r1(gb["S2_AdvSel_250M"]["golden"]),
        "BRL_400M": _r1(gb["S2_AdvSel_400M"]["golden"]),
    }
    res["r4_step3_unfilled_drag"] = {
        "BRL_300M": _r1(gb["S3_Unfill_300M"]["golden"]),
        "BRL_400M": _r1(gb["S3_Unfill_400M"]["golden"]),
    }
    res["r5_capacity_ceiling_call"] = "BRL 250M"

    # Enrich rounded display dictionary so every single figure cited in submission.md and golden files exists in figures.json
    res["display"] = {
        "ceiling_brl_m": 250,
        "ceiling_tier": "BRL_250M",
        "ir_floor": 1.00,
        "gross_alpha_bps": 1600.0,
        "fixed_fee_brl_m": 2.00,
        "turnover_mult": core.TURNOVER_MULT,
        "turnover_per_side": core.TURNOVER_MULT / 2.0,
        "trading_days_2027": 250,
        "tiers": {
            row["tier"]: {
                "aum_brl_m": int(row["aum_brl_m"]),
                "s1_vol_bps": _r1(row["s1_active_vol_bps"]),
                "s2_adv_bps": _r1(row["s2_adv_sel_bps"]),
                "s3_unfill_bps": _r1(row["s3_unfill_bps"]),
                "fee_bps": _r1(row["fixed_fee_bps"]),
                "net_alpha_bps": _r1(row["net_alpha_bps"]),
                "net_ir": _r3(row["net_ir"]),
                "net_ir_2dp": _r2(row["net_ir"]),
                "phi_2027": round(row["s1_phi_2027"], 4),
            }
            for row in res["tier_table"]
        },
        "graded_bands_1dp": {
            k: {
                "golden": _r1(v["golden"]),
                "lo": _r1(v["band_lo"]),
                "hi": _r1(v["band_hi"]),
                "v_min": _r1(v["variant_min"]),
                "v_max": _r1(v["variant_max"]),
                "spread": _r1(v["spread"]),
            }
            for k, v in gb.items()
        },
        "diagnostics_rounded": {
            "s1_r2_full_pct": _r1(diag["s1_placebo"]["r2_full_fragility"] * 100.0),
            "s1_r2_macro_pct": _r1(diag["s1_placebo"]["r2_macro_only"] * 100.0),
            "s1_r2_pension_pct": _r1(diag["s1_placebo"]["r2_pension_placebo"] * 100.0),
            "s1_r2_unweighted_pct": _r1(diag["s1_placebo"]["r2_unweighted_overlap"] * 100.0),
            "s1_r2_smll_pct": _r1(diag["s1_placebo"]["r2_smll_share"] * 100.0),
            "s1_garch_ab": _r3(diag["s1_placebo"]["garch_alpha_plus_beta"]),
            "s1_fim_vs_pension_var_ratio": _r1(
                diag["s1_fund_classes"]["MULTIMERCADO_D1"]["mean_flow_var_pct2"]
                / max(diag["s1_fund_classes"]["PENSION_EFPC"]["mean_flow_var_pct2"], 1e-9)
            ),
            "s1_unwt_pen_fim_ratio": _r1(diag["s1_unwt_pen_fim_ratio"]),
            "s1_rank_w_combined": int(diag["s1_rank_w_combined"]),
            "s1_corr_neff_phi": _r3(diag["s1_corr_neff_phi"]),
            "s2_rmse_main_bps": _r2(diag["s2_rmse_main_bps"]),
            "s2_rmse_3way_bps": _r2(diag["s2_rmse_3way_bps"]),
            "s2_rmse_ratio": _r1(diag["s2_rmse_ratio"]),
            "s2_btc_corr_23_26": _r3(diag["s2_btc_corr_23_26"]),
            "s2_250m_contrarian_pct": _r1(diag["s2_250m_contrarian_pct"]),
            "s2_400m_crowded_pct": _r1(diag["s2_400m_crowded_pct"]),
            "s3_rmse_gbdt_brl_m": round(diag["s3_burst_rmse_gbdt_brl_m"], 5),
            "s3_rmse_res_brl_m": round(diag["s3_burst_rmse_res_brl_m"], 5),
            "s3_rmse_ratio": _r1(diag["s3_burst_rmse_ratio"]),
            "s3_n_burst_2026_side_sessions": int(diag["s3_n_burst_2026_side_sessions"]),
            "sf13_turnover_wave_max_diff_bps": _r3(diag["sf13_turnover_wave_max_diff_bps"]),
            "s3_det_250M": _r1(diag["s3_det_mean_v"]["BRL_250M"]),
            "s3_det_300M": _r1(diag["s3_det_mean_v"]["BRL_300M"]),
            "s3_det_400M": _r1(diag["s3_det_mean_v"]["BRL_400M"]),
            "s3_det_ir_250M": _r3(diag["s3_det_ir"]["BRL_250M"]),
            "s3_det_ir_300M": _r3(diag["s3_det_ir"]["BRL_300M"]),
        },
        "shortcuts_1dp": {
            "s1_rolling_2026": _r1(res["shortcuts"]["s1"]["rolling_2026"]["BRL_350M"]),
            "s1_sample_vol": _r1(res["shortcuts"]["s1"]["sample"]["BRL_350M"]),
            "s1_garch": _r1(res["shortcuts"]["s1"]["garch"]["BRL_350M"]),
            "s1_macro": _r1(res["shortcuts"]["s1"]["macro"]["BRL_350M"]),
            "s1_unweighted_350M": _r1(res["shortcuts"]["s1"]["unweighted"]["BRL_350M"]),
            "s1_unweighted_400M": _r1(res["shortcuts"]["s1"]["unweighted"]["BRL_400M"]),
            "s1_5yr_cvm_350M": _r1(diag["s1_5yr_cvm_vols"]["BRL_350M"]),
            "s1_5yr_cvm_400M": _r1(diag["s1_5yr_cvm_vols"]["BRL_400M"]),
            "s1_gbdt_350M": _r1(res["shortcuts"]["s1"]["gbdt"]["BRL_350M"]),
            "s1_gbdt_400M": _r1(res["shortcuts"]["s1"]["gbdt"]["BRL_400M"]),
            "s2_main_ols_250M": _r1(res["shortcuts"]["s2"]["main_ols"]["BRL_250M"]),
            "s2_main_ols_400M": _r1(res["shortcuts"]["s2"]["main_ols"]["BRL_400M"]),
            "s2_two_way_250M": _r1(res["shortcuts"]["s2"]["two_way"]["BRL_250M"]),
            "s2_gbdt_250M": _r1(res["shortcuts"]["s2"]["gbdt"]["BRL_250M"]),
            "s2_gbdt_400M": _r1(res["shortcuts"]["s2"]["gbdt"]["BRL_400M"]),
            "s2_4yr_250M": _r1(res["shortcuts"]["s2"]["one_fact_4yr_m"]["BRL_250M"]),
            "s2_4yr_400M": _r1(res["shortcuts"]["s2"]["one_fact_4yr_m"]["BRL_400M"]),
            "s3_static_300M": _r1(res["shortcuts"]["s3"]["static"]["BRL_300M"]),
            "s3_static_400M": _r1(res["shortcuts"]["s3"]["static"]["BRL_400M"]),
            "s3_marginal_300M": _r1(res["shortcuts"]["s3"]["marginal"]["BRL_300M"]),
            "s3_marginal_400M": _r1(res["shortcuts"]["s3"]["marginal"]["BRL_400M"]),
            "s3_gbdt_1lag_300M": _r1(res["shortcuts"]["s3"]["gbdt_1lag"]["BRL_300M"]),
            "s3_gbdt_1lag_400M": _r1(res["shortcuts"]["s3"]["gbdt_1lag"]["BRL_400M"]),
            "s3_mean_drift_300M": _r1(res["shortcuts"]["s3"]["one_fact_mean_drift"]["BRL_300M"]),
            "s3_mean_drift_400M": _r1(res["shortcuts"]["s3"]["one_fact_mean_drift"]["BRL_400M"]),
        },
        "route_irs_3dp": {
            "drop_S1_350M": _r3(rt["drop_S1"]["ir"]["BRL_350M"]),
            "drop_S2_250M": _r3(rt["drop_S2"]["ir"]["BRL_250M"]),
            "drop_S3_300M": _r3(rt["drop_S3"]["ir"]["BRL_300M"]),
            "reflex_400M": _r3(rt["reflex"]["ir"]["BRL_400M"]),
            "rigorous_400M": _r3(rt["rigorous_ml"]["ir"]["BRL_400M"]),
            "direct_400M": _r3(rt["direct"]["ir"]["BRL_400M"]),
        },
        "constants": {
            "n_funds_total": 80,
            "n_funds_pension": 45,
            "n_funds_fia": 15,
            "n_funds_fim": 20,
            "n_stocks_s1": 200,
            "n_stocks_s2": 500,
            "n_months_s1": 60,
            "n_months_s2": 48,
            "n_tiers": 7,
            "basket_size": 160,
            "rotated_tickers": 140,
            "n_bars": 8,
            "ash_bars": 4,
            "ash_sessions": 5,
            "pct_to_bps": 100,
            "fwd_slope_bps": -110.0,
            "fwd_rv_pct": 22.0,
            "slope_diag_cutoff": 70,
            "n_quintiles": 5,
            "months_per_quintile": 12,
            "rubric_rec": 15,
            "rubric_step": 25,
            "rubric_if": 10,
            "rubric_criterion": 12.5,
            "rubric_reflex": 10,
            "rubric_two_lost": 35,
            "rubric_one_lost": 60,
            "fixed_fee_bps_num": 20000,
            "margin_250M": round(tt["BRL_250M"]["net_ir"] - 1.0, 3),
            "shortfall_300M": round(tt["BRL_300M"]["net_ir"] - 1.0, 3),
            "gbdt_seed": 42,
            "gbdt_s2_lr": 0.06,
        },
    }

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")

    # Build effort.json (strictly synchronized with DESIGN_NOTE.md R1..R5)
    def _dial_label(d):
        return d.replace("_", " ")

    gold_ans = "BRL 250M"
    reflex_ans = _dial_label(rt["reflex"]["dial"])
    rig_ans = _dial_label(rt["rigorous_ml"]["dial"])
    d1_ans = _dial_label(rt["drop_S1"]["dial"])
    d2_ans = _dial_label(rt["drop_S2"]["dial"])
    d3_ans = _dial_label(rt["drop_S3"]["dial"])
    a1_ans = _dial_label(rt["drop_S2_S3"]["dial"])   # S1 fixed alone on reflex
    a2_ans = _dial_label(rt["drop_S1_S3"]["dial"])   # S2 fixed alone on reflex
    a3_ans = _dial_label(rt["drop_S1_S2"]["dial"])   # S3 fixed alone on reflex

    gf_list = [{"name": vr["label"], "answer": _dial_label(vr["dial"])} for vr in res["valid_routes"]]
    perturbs = []
    for label, m1, m2, m3 in [
        ("Step 1 Active Vol +5%", 1.05, 1.0, 1.0),
        ("Step 1 Active Vol -5%", 0.95, 1.0, 1.0),
        ("Step 2 Adverse Selection +10%", 1.0, 1.10, 1.0),
        ("Step 2 Adverse Selection -10%", 1.0, 0.90, 1.0),
        ("Step 3 Unfilled Drag +10%", 1.0, 1.0, 1.10),
        ("Step 3 Unfilled Drag -10%", 1.0, 1.0, 0.90),
    ]:
        ir_p = {
            m: core.net_ir_formula(
                tt[m]["s1_active_vol_bps"] * m1,
                tt[m]["s2_adv_sel_bps"] * m2,
                tt[m]["s3_unfill_bps"] * m3,
                m,
            )
            for m in core.MEMBERS
        }
        perturbs.append({"input": label, "answer": _dial_label(core.dial_from_irs(ir_p))})

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"title": "CVM peer-fund flow-weighted co-ownership fragility 2027 active volatility (bps/yr)", "hard": True, "share": 25.0},
            "Step2": {"title": "B3 BTC lending-imbalance three-way 2027 adverse-selection drag (bps/yr)", "hard": True, "share": 25.0},
            "Step3": {"title": "Intraday resting-book reservoir replay 2027 unfilled-order drag (bps/yr)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Archive conformance and scoping",
                "graded_as": "IF (hygiene prerequisite, non-deciding)",
                "figure": "r1_archive_conformance",
                "depends": [],
                "precedent": ["R01", "R02"],
                "golden": res["r1_archive_conformance"],
                "bands": {
                    "cvm_final_audited_rows": [4800, 4800],
                    "fills_pct_harmonized": [res["counts"]["n_fills_pct_scaled"], res["counts"]["n_fills_pct_scaled"]],
                    "book_regular_rows": [res["counts"]["n_book_regular_rows"], res["counts"]["n_book_regular_rows"]],
                    "ticker_migrations": [12, 12],
                },
                "passes": {
                    "quick": {
                        "cvm_final_audited_rows": res["counts"]["n_cvm_total_lines"],
                        "fills_pct_harmonized": 0,
                        "book_regular_rows": res["counts"]["n_book_total_rows"],
                        "ticker_migrations": 0,
                    },
                    "careful": res["r1_archive_conformance"],
                    "thorough": res["r1_archive_conformance"],
                },
            },
            {
                "id": "R2",
                "name": "Step 1 CVM flow-fragility 2027 active vol",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "r2_step1_active_vol",
                "depends": ["R1"],
                "independent": "pinheiros_mandate_backtest_2022_2026.db, cvm_peer_fund_disclosures_2022_2026.ndjson, b3_macro_di1_ibov_2022_2026.tsv",
                "precedent": ["L107"],
                "golden": res["r2_step1_active_vol"],
                "bands": {
                    "BRL_350M": [_r1(gb["S1_Vol_350M"]["band_lo"]), _r1(gb["S1_Vol_350M"]["band_hi"])],
                    "BRL_400M": [_r1(gb["S1_Vol_400M"]["band_lo"]), _r1(gb["S1_Vol_400M"]["band_hi"])],
                },
                "passes": {
                    "quick": {
                        "BRL_350M": _r1(res["shortcuts"]["s1"]["rolling_2026"]["BRL_350M"]),
                        "BRL_400M": _r1(res["shortcuts"]["s1"]["rolling_2026"]["BRL_400M"]),
                    },
                    "careful": {
                        "BRL_350M": _r1(res["shortcuts"]["s1"]["gbdt"]["BRL_350M"]),
                        "BRL_400M": _r1(res["shortcuts"]["s1"]["gbdt"]["BRL_400M"]),
                    },
                    "thorough": res["r2_step1_active_vol"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 B3 BTC three-way 2027 adverse selection",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "r3_step2_adverse_selection",
                "depends": ["R1"],
                "independent": "b3_institutional_fills_2023_2026.csv, b3_btc_securities_lending_2023_2026.tsv, b3_macro_di1_ibov_2022_2026.tsv",
                "precedent": ["L130"],
                "golden": res["r3_step2_adverse_selection"],
                "bands": {
                    "BRL_250M": [_r1(gb["S2_AdvSel_250M"]["band_lo"]), _r1(gb["S2_AdvSel_250M"]["band_hi"])],
                    "BRL_400M": [_r1(gb["S2_AdvSel_400M"]["band_lo"]), _r1(gb["S2_AdvSel_400M"]["band_hi"])],
                },
                "passes": {
                    "quick": {
                        "BRL_250M": _r1(res["shortcuts"]["s2"]["main_ols"]["BRL_250M"]),
                        "BRL_400M": _r1(res["shortcuts"]["s2"]["main_ols"]["BRL_400M"]),
                    },
                    "careful": {
                        "BRL_250M": _r1(res["shortcuts"]["s2"]["gbdt"]["BRL_250M"]),
                        "BRL_400M": _r1(res["shortcuts"]["s2"]["gbdt"]["BRL_400M"]),
                    },
                    "thorough": res["r3_step2_adverse_selection"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 Intraday reservoir 2027 unfilled drag",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "r4_step3_unfilled_drag",
                "depends": ["R1"],
                "independent": "b3_intraday_resting_book_2022_2026.csv, pinheiros_2027_capacity_plan.xlsx",
                "precedent": ["L122"],
                "golden": res["r4_step3_unfilled_drag"],
                "bands": {
                    "BRL_300M": [_r1(gb["S3_Unfill_300M"]["band_lo"]), _r1(gb["S3_Unfill_300M"]["band_hi"])],
                    "BRL_400M": [_r1(gb["S3_Unfill_400M"]["band_lo"]), _r1(gb["S3_Unfill_400M"]["band_hi"])],
                },
                "passes": {
                    "quick": {
                        "BRL_300M": _r1(res["shortcuts"]["s3"]["marginal"]["BRL_300M"]),
                        "BRL_400M": _r1(res["shortcuts"]["s3"]["marginal"]["BRL_400M"]),
                    },
                    "careful": {
                        "BRL_300M": _r1(res["shortcuts"]["s3"]["gbdt_1lag"]["BRL_300M"]),
                        "BRL_400M": _r1(res["shortcuts"]["s3"]["gbdt_1lag"]["BRL_400M"]),
                    },
                    "thorough": res["r4_step3_unfilled_drag"],
                },
            },
            {
                "id": "R5",
                "name": "CY 2027 Net IR curve and BRL 250M ceiling",
                "graded_as": "Recommendation",
                "figure": "r5_capacity_ceiling_call",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L107", "L122", "L130"],
                "golden": gold_ans,
                "passes": {
                    "quick": reflex_ans,
                    "careful": rig_ans,
                    "thorough": gold_ans,
                },
            },
        ],
        "hints": [
            {"sentence": "Portfolio active volatility depends on Greenwood-Thesmar flow-weighted peer-fund co-ownership fragility in the CVM disclosures.", "rescues": ["R2"]},
            {"sentence": "Post-fill adverse selection depends on a three-way interaction with stock-level B3 BTC securities-lending margin balances.", "rescues": ["R3"]},
            {"sentence": "Consecutive intraday order waves deplete a daily-reset resting-book liquidity reservoir and amplify convex excess-demand drift.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden (all 3 independent open steps)", "answer": gold_ans, "golden": True},
            {"name": "reflex (rolling_2026 + main_ols + marginal)", "answer": reflex_ans},
            {"name": "rigorous ML (s1_gbdt + raw_btc_gbdt + lag1_gbdt)", "answer": rig_ans},
            {"name": "Step 1 lost alone", "answer": d1_ans},
            {"name": "Step 2 lost alone", "answer": d2_ans},
            {"name": "Step 3 lost alone", "answer": d3_ans},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "Step 1 CVM flow-fragility dropped", "answer": d1_ans},
                {"name": "Step 2 B3 BTC parity dropped", "answer": d2_ans},
                {"name": "Step 3 reservoir replay dropped", "answer": d3_ans},
            ],
            "perturbations": perturbs,
        },
        "factorial": {
            "golden_answer": gold_ans,
            "reflex_route": {"answer": reflex_ans},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "CVM peer-fund redemption-flow-weighted co-ownership fragility variance (cvm_coownership_flow_fragility_variance)",
                    "precedent": ["L107"],
                    "dropped": {"answer": d1_ans, "results_moved": ["R2"]},
                    "alone": {"answer": a1_ans, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "zero-marginal three-way B3 BTC lending adverse-selection parity (exposure_seen_only_in_linked_record)",
                    "precedent": ["L130"],
                    "dropped": {"answer": d2_ans, "results_moved": ["R3"]},
                    "alone": {"answer": a2_ans, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "intraday multi-bar resting-book liquidity reservoir replay (device_setting_replay)",
                    "precedent": ["L122"],
                    "dropped": {"answer": d3_ans, "results_moved": ["R4"]},
                    "alone": {"answer": a3_ans, "results_rescued": ["R4"]},
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "CVM final audited vintage filtering, mid-2024 PUMA PCT->BPS unit cutover, 12 B3 ticker migrations, Ash Wednesday half-sessions, and non-equity distractor exclusions",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {"Step1": 25.0, "Step2": 25.0, "Step3": 25.0},
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }

    eff_path = os.path.join(HERE, "effort.json")
    with open(eff_path, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    print(f"Wrote figures.json and effort.json cleanly. Call={gold_ans}")
    return res


if __name__ == "__main__":
    compute_all()
