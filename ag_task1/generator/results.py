#!/usr/bin/env python3
"""results.py: Emit generator/figures.json and generator/effort.json strictly from pack-only analysis.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import analysis  # noqa: E402


def _call_of(q_dict):
    return [q for q in analysis.QUARTERS_2027 if q_dict[q] >= analysis.HURDLE_QTR_BPS]


def write_results(target_dir=None):
    if target_dir is None:
        target_dir = os.path.join(TASK_DIR, "target")
    res = analysis.run_analysis(target_dir)

    s1 = res["step1"]
    s2 = res["step2"]
    s3 = res["step3"]
    cb = res["combine"]
    bd = res["bands"]
    cnt = res["counts"]

    # 1. figures.json: every single figure cited anywhere in submission.md, CSV, Python, or Excel
    figures = {
        "R1_fills": cnt["fills"],
        "S1_CapAlpha_Qtr": round(s1["alpha_q_bps"], 2),
        "S2_NetCarry_Q3_AUD_M": round(s2["carry_aud_m"]["Q3_2027"], 4),
        "S3_Vol_Q1": round(s3["vol_q_bps"]["Q1_2027"], 2),
        "golden_call": cb["golden_call"],
        "meta": {
            "task": "ag_task1",
            "architecture": "v7.5",
            "as_of": "2026-12-31",
            "currency": "AUD",
            "seed": 7136,
        },
        "contractual_constants": {
            "base_capital_aud_m": analysis.MANDATE_BASE_CAPITAL_M,
            "vol_target_ann_pct": 8.0,
            "vol_target_qtr_bps": analysis.VOL_TARGET_QTR_BPS,
            "max_gross_leverage": analysis.MAX_GROSS_LEVERAGE,
            "fixed_mgmt_fee_ann_pct": 1.50,
            "fixed_mgmt_fee_qtr_bps": analysis.FIXED_MGMT_FEE_QTR_BPS,
            "daily_mgmt_fee_aud": round(analysis.MANDATE_BASE_CAPITAL_M * 1e6 * (analysis.FIXED_MGMT_FEE_QTR_BPS / analysis.QTR_TRADING_DAYS / 10000.0), 2),
            "hurdle_qtr_bps": analysis.HURDLE_QTR_BPS,
            "hurdle_qtr_dec": round(analysis.HURDLE_QTR_BPS / 10000.0, 4),
            "perf_fee_rate_pct": 20.0,
            "full_div_pct": 100.0,
            "asx_index_constituents": 200,
            "nav_tie_tol_aud": 0.01,
            "nav_tie_mixed_unrounded_aud": 0.06,
            "nav_tie_all_unrounded_aud": 0.10,
            "qtr_trading_days": analysis.QTR_TRADING_DAYS,
            "ato_clear_days": analysis.ATO_CLEAR_DAYS,
            "au_corp_tax_rate_pct": 30.0,
            "franking_grossup_num": 30,
            "franking_grossup_den": 70,
            "brokerage_ex_gst_bps": analysis.BROKERAGE_EX_GST_BPS,
            "gst_rate_pct": 10.0,
            "ritc_recovery_pct": 75.0,
            "net_brokerage_bps": round(analysis.NET_BROKERAGE_BPS, 3),
            "stock_loan_fee_ann_bps": analysis.STOCK_LOAN_FEE_ANN_BPS,
            "short_rebate_spread_bps": 150.0,
            "short_rebate_spread_pct": analysis.SHORT_REBATE_SPREAD_PCT,
            "cdi_ratios": [5, 10, 20],
            "history_years": 5,
            "history_quarters": 20,
            "history_months": 60,
        },
        "counts": cnt,
        "step1": {
            "S1_CapAlpha_Qtr": round(s1["alpha_q_bps"], 2),
            "S1_CapPnL_5Yr": round(s1["pnl_5yr_m"], 2),
            "mean_deployed_cap_aud_m": round(s1["mean_dep_m"], 2),
            "band_mean_dep_aud_m": [round(s1["mean_dep_m"] * 0.97, 2), round(s1["mean_dep_m"] * 1.03, 2)],
            "band_alpha_q_bps": [round(bd["S1_CapAlpha_Qtr"][0], 2), round(bd["S1_CapAlpha_Qtr"][1], 2)],
            "band_pnl_5yr_m": [round(bd["S1_CapPnL_5Yr"][0], 2), round(bd["S1_CapPnL_5Yr"][1], 2)],
            "max_nav_tie_err_aud": round(s1["max_nav_tie_err_aud"], 6),
            "max_bs_err_aud": round(s1["max_bs_err_aud"], 6),
            "total_perf_fee_5yr_m": round(s1["total_perf_fee_5yr_m"], 2),
            "topdown_dual_bps": round(s1["topdown_dual_bps"], 2),
            "topdown_dual_pnl_5yr_m": round(s1["topdown_dual_pnl_5yr_m"], 2),
            "variants": {
                k: {"alpha_q_bps": round(v["alpha_q_bps"], 2), "pnl_5yr_m": round(v["pnl_5yr_m"], 2)}
                for k, v in s1["variants"]
            },
            "shortcuts": {
                k: {"alpha_q_bps": round(v["alpha_q_bps"], 2), "pnl_5yr_m": round(v["pnl_5yr_m"], 2)}
                for k, v in s1["shortcuts"].items()
            },
        },
        "step2": {
            "S2_NetCarry_Q1_AUD_M": round(s2["carry_aud_m"]["Q1_2027"], 4),
            "S2_NetCarry_Q2_AUD_M": round(s2["carry_aud_m"]["Q2_2027"], 4),
            "S2_NetCarry_Q3_AUD_M": round(s2["carry_aud_m"]["Q3_2027"], 4),
            "S2_NetCarry_Q4_AUD_M": round(s2["carry_aud_m"]["Q4_2027"], 4),
            "carry_aud_m": {q: round(v, 4) for q, v in s2["carry_aud_m"].items()},
            "carry_1x_bps": {q: round(v, 2) for q, v in s2["carry_1x_bps"].items()},
            "band_q1_aud_m": [round(bd["S2_NetCarry_Q1_AUD_M"][0], 4), round(bd["S2_NetCarry_Q1_AUD_M"][1], 4)],
            "band_q3_aud_m": [round(bd["S2_NetCarry_Q3_AUD_M"][0], 4), round(bd["S2_NetCarry_Q3_AUD_M"][1], 4)],
            "max_fifo_diff_aud_m": round(s2["max_fifo_diff_aud_m"], 6),
            "long_45d_pass_rate_pct": round(s2["long_sh_pass_rate"] * 100.0, 2),
            "long_45d_disqual_rate_pct": round((1.0 - s2["long_sh_pass_rate"]) * 100.0, 2),
            "short_res_super_share_pct": round(s2["short_res_super_share"] * 100.0, 2),
            "variants": {k: {q: round(val, 4) for q, val in v.items()} for k, v in s2["variants"]},
            "shortcuts": {k: {q: round(val, 4) for q, val in v.items()} for k, v in s2["shortcuts"].items()},
            "components_q": {
                q: {ck: round(cv, 4) for ck, cv in cvd.items()}
                for q, cvd in s2["components_q"].items()
            },
        },
        "step3": {
            "S3_Vol_Q1": round(s3["vol_q_bps"]["Q1_2027"], 2),
            "S3_Vol_Q2": round(s3["vol_q_bps"]["Q2_2027"], 2),
            "S3_Vol_Q3": round(s3["vol_q_bps"]["Q3_2027"], 2),
            "S3_Vol_Q4": round(s3["vol_q_bps"]["Q4_2027"], 2),
            "vol_q_bps": {q: round(v, 2) for q, v in s3["vol_q_bps"].items()},
            "vol_q_aud_bps": {q: round(v, 2) for q, v in s3["vol_q_aud_bps"].items()},
            "max_src_diff_bps": round(s3["max_src_diff_bps"], 2),
            "band_q1_bps": [round(bd["S3_Vol_Q1"][0], 2), round(bd["S3_Vol_Q1"][1], 2)],
            "band_q3_bps": [round(bd["S3_Vol_Q3"][0], 2), round(bd["S3_Vol_Q3"][1], 2)],
            "target_counts": s3["target_counts"],
            "est_25_agree": s3["est_25_agree"],
            "est_25_total": len(s3["est_25"]),
            "variants": {k: {q: round(val, 2) for q, val in v.items()} for k, v in s3["variants"]},
            "shortcuts": {k: {q: round(val, 2) for q, val in v.items()} for k, v in s3["shortcuts"].items()},
        },
        "combine": {
            "golden_call": cb["golden_call"],
            "golden_q_bps": {q: round(v, 2) for q, v in cb["golden_q_bps"].items()},
            "lev_q": {q: round(v, 4) for q, v in cb["lev_q"].items()},
            "fam_q_range_bps": {q: [round(r[0], 2), round(r[1], 2)] for q, r in cb["fam_q_range_bps"].items()},
            "compounded_fy27_bps": round(cb["compounded_fy27_bps"], 2),
            "compounded_fy27_pct": round(cb["compounded_fy27_pct"], 2),
            "compounded_range_bps": [round(cb["compounded_range_bps"][0], 2), round(cb["compounded_range_bps"][1], 2)],
            "dq_max_diff_bps": round(cb["dq_max_diff_bps"], 2),
            "dq_max_diff_ceil_bps": math.ceil(cb["dq_max_diff_bps"] * 100.0) / 100.0,
            "flips": cb["flips"],
            "n_combo": cb["n_combo"],
            "lattice": {k: {q: round(v, 2) for q, v in d_.items()} for k, d_ in cb["lattice"].items()},
            "over": {k: {q: round(v, 2) for q, v in d_.items()} for k, d_ in cb["over"].items()},
            "routes": {k: {q: round(v, 2) for q, v in d_.items()} for k, d_ in cb["routes"].items()},
            "one_fact": {k: {q: round(v, 2) for q, v in d_.items()} for k, d_ in cb["one_fact"].items()},
            "margins_vs_hurdle_bps": {q: round(cb["golden_q_bps"][q] - analysis.HURDLE_QTR_BPS, 2) for q in analysis.QUARTERS_2027},
        },
    }

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")

    # 2. effort.json (v6 rubric schema checked by .claude/skills/stumping/effort.py --check-note)
    golden_call = cb["golden_call"]
    reflex_call = _call_of(cb["lattice"]["S1+S2+S3"])

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {
                "title": "Reconciled 1.0x AUD capital-trading alpha via ASX CDI share-ratio linkage, RBA FX translation, local-currency fills, takeover cash exits, and monthly NAV closure",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Contractual quarterly seasonal net franking-credit and manufactured-dividend carry (pure AUD M/qtr) under statutory split-aware cum-dividend ATO 45-day FIFO rule and resident-super lender domicile",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2027 target-portfolio quarterly 1.0x active strategy volatility pricing scheduled GICS sector tilts across the split-adjusted 5-year ASX equity return matrix",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2022-2026 Bennelong ASX unified single-fund operations warehouse excluding 3 Australian non-equity distractors",
                "graded_as": "Instruction following",
                "figure": "R1_fills",
                "depends": [],
                "independent": "Direct active-file scope filtering per ic_year_end_minutes_2026_12.txt",
                "golden": cnt["fills"],
                "band": [cnt["fills"], cnt["fills"]],
                "partly": [cnt["fills"] - 10, cnt["fills"] + 10],
                "passes": {
                    "quick": 0,
                    "careful": cnt["fills"],
                    "thorough": cnt["fills"],
                },
            },
            {
                "id": "R2",
                "name": "Reconciled 1.0x AUD capital-trading alpha (bps/qtr)",
                "graded_as": "Supplementary Question 1",
                "step": "Step1",
                "figure": "S1_CapAlpha_Qtr",
                "depends": ["R1"],
                "independent": "Bottom-up AUD holdings, CDI ratios, daily RBA FX, local fills, takeovers, and 60-month NAV closure",
                "golden": figures["step1"]["S1_CapAlpha_Qtr"],
                "band": figures["step1"]["band_alpha_q_bps"],
                "partly": [round(figures["step1"]["S1_CapAlpha_Qtr"] - 15.0, 2), round(figures["step1"]["S1_CapAlpha_Qtr"] + 15.0, 2)],
                "precedent": ["L01", "L11"],
                "passes": {
                    "quick": figures["step1"]["shortcuts"]["signal_backtest"]["alpha_q_bps"],
                    "careful": figures["step1"]["shortcuts"]["raw_levered_cap"]["alpha_q_bps"],
                    "thorough": figures["step1"]["S1_CapAlpha_Qtr"],
                },
            },
            {
                "id": "R3",
                "name": "Contractual Q3 seasonal net franking-credit and manufactured-dividend carry (pure AUD M/qtr)",
                "graded_as": "Supplementary Question 2",
                "step": "Step2",
                "figure": "S2_NetCarry_Q3_AUD_M",
                "depends": ["R1"],
                "independent": "Pure-AUD statutory s.160APHO split-aware FIFO tax-lot replay, 92 sector-ETF hedge windows, and prime-broker lender domicile (0.0000% Step 1 dependence)",
                "golden": figures["step2"]["S2_NetCarry_Q3_AUD_M"],
                "band": figures["step2"]["band_q3_aud_m"],
                "partly": [round(figures["step2"]["S2_NetCarry_Q3_AUD_M"] - 0.12, 4), round(figures["step2"]["S2_NetCarry_Q3_AUD_M"] + 0.12, 4)],
                "precedent": ["L08", "L11"],
                "passes": {
                    "quick": figures["step2"]["shortcuts"]["symmetric_gross_frank"]["Q3_2027"],
                    "careful": figures["step2"]["shortcuts"]["cash_only"]["Q3_2027"],
                    "thorough": figures["step2"]["S2_NetCarry_Q3_AUD_M"],
                },
            },
            {
                "id": "R4",
                "name": "FY2027 Q1 target-portfolio 63-session quarterly 1.0x active strategy volatility (bps/qtr)",
                "graded_as": "Supplementary Question 3",
                "step": "Step3",
                "figure": "S3_Vol_Q1",
                "depends": ["R1"],
                "independent": "Split-adjusted 5-year ASX daily stock return replay over approved bennelong_fy2027_target_weights.csv",
                "golden": figures["step3"]["S3_Vol_Q1"],
                "band": figures["step3"]["band_q1_bps"],
                "partly": [round(figures["step3"]["S3_Vol_Q1"] - 25.0, 2), round(figures["step3"]["S3_Vol_Q1"] + 25.0, 2)],
                "precedent": ["L58", "L08"],
                "passes": {
                    "quick": figures["step3"]["shortcuts"]["hist_5yr"]["Q1_2027"],
                    "careful": figures["step3"]["shortcuts"]["hist_by_q"]["Q1_2027"],
                    "thorough": figures["step3"]["S3_Vol_Q1"],
                },
            },
            {
                "id": "R5",
                "name": "FY2027 quarterly performance-fee hurdle clearance set (>= +195.0 bps/qtr)",
                "graded_as": "Recommendation",
                "figure": "golden_call",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": golden_call,
                "precedent": ["L11", "L01"],
                "passes": {
                    "quick": _call_of(cb["routes"]["direct"]),
                    "careful": reflex_call,
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Translate home-exchange prices and local fills via ASX CDI share-conversion ratios and daily RBA FX rates while normalizing capital P&L by deployed 1.0x capital to close monthly Fund Admin NAV.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Replay split-aware cum-dividend FIFO tax lots under ATO ITAA 1997 s.207-145 / s.160APHO deducting sector-ETF hedge overlaps alongside AU_RESIDENT_SUPER manufactured franking.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Price FY2027 quarterly active volatility directly from the filed FY2027 quarterly target portfolios over split-adjusted 5-year ASX stock returns instead of historical sector-neutral strategy volatility.",
                "rescues": ["R4"],
            },
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Bottom-up mean + pure-AUD mean + local replay SD (golden)", "answer": golden_call},
                {"name": "Geom daily + pure-AUD median + AUD replay SD", "answer": _call_of(analysis.combine_traj(s1["variants"][1][1], s2["variants"][1][1], s3["variants"][1][1]))},
                {"name": "Cap-weighted + pure-AUD trim20 + Ledoit-Wolf shrinkage", "answer": _call_of(analysis.combine_traj(s1["variants"][3][1], s2["variants"][2][1], s3["variants"][4][1]))},
                {"name": "Avg deployed denom + pure-AUD winsor10 + 8-sector factor model", "answer": _call_of(analysis.combine_traj(s1["variants"][5][1], s2["variants"][3][1], s3["variants"][6][1]))},
                {"name": "Daily scaled + pure-AUD EWMA 0.85 + AUD total-return replay", "answer": _call_of(analysis.combine_traj(s1["variants"][2][1], s2["variants"][6][1], s3["variants"][11][1]))},
            ],
            "perturbations": [
                {"input": "RBA FX +10 bps timing shift", "answer": _call_of(analysis.combine_traj(s1["variants"][7][1], s2["carry_aud_m"], s3["vol_q_bps"]))},
                {"input": "RBA FX -10 bps timing shift", "answer": _call_of(analysis.combine_traj(s1["variants"][8][1], s2["carry_aud_m"], s3["vol_q_bps"]))},
                {"input": "Top-down monthly NAV bridge dual (245.11 bps)", "answer": _call_of(analysis.combine_traj({"alpha_q_bps": s1["topdown_dual_bps"], "mean_dep_m": s1["mean_dep_m"]}, s2["carry_aud_m"], s3["vol_q_bps"]))},
                {"input": "Quarterly D_q Combine normalization vs D_bar_1x", "answer": _call_of(cb["r_dq_bps"])},
                {"input": "AUD total-return volatility replay", "answer": _call_of(analysis.combine_traj(s1["variants"][0][1], s2["carry_aud_m"], s3["variants"][11][1]))},
            ],
        },
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": reflex_call},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Step 1: Bottom-up ASX CDI / RBA FX / local-fill / takeover 1.0x capital alpha closing monthly NAV",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L01", "L11"],
                    "dropped": {"answer": _call_of(cb["lattice"]["S1"]), "results_moved": ["R2"]},
                    "alone": {"answer": _call_of(cb["lattice"]["S2+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Step 2: Pure-AUD statutory s.160APHO split-aware FIFO 45-clear-day & resident-super lender domicile",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L08", "L11"],
                    "dropped": {"answer": _call_of(cb["lattice"]["S2"]), "results_moved": ["R3"]},
                    "alone": {"answer": _call_of(cb["lattice"]["S1+S3"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Step 3: Split-adjusted FY2027 target-portfolio active volatility replay over 5-year ASX stock returns",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L08", "L28"],
                    "dropped": {"answer": _call_of(cb["lattice"]["S3"]), "results_moved": ["R4"]},
                    "alone": {"answer": _call_of(cb["lattice"]["S1+S2"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Exclude 3 unlabelled Australian non-equity distractors per IC minutes",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": _call_of(cb["lattice"]["S1+S2"])},
                {"steps": ["Step1", "Step3"], "answer": _call_of(cb["lattice"]["S1+S3"])},
                {"steps": ["Step2", "Step3"], "answer": _call_of(cb["lattice"]["S2+S3"])},
            ],
        },
        "routes": [
            {"name": "Golden (bottom-up 1.0x CDI/FX NAV closure + pure-AUD s.160APHO FIFO/domicile + FY2027 target-portfolio vol)", "answer": golden_call, "golden": True},
            {"name": "Step 1 dropped (raw levered capital P&L over Base Capital)", "answer": _call_of(cb["lattice"]["S1"])},
            {"name": "Step 2 dropped (cash-only dividend carry)", "answer": _call_of(cb["lattice"]["S2"])},
            {"name": "Step 3 dropped (2022-2026 sector-neutral seasonal strategy vol)", "answer": _call_of(cb["lattice"]["S3"])},
            {"name": "Rigorous standard (monthly NAV + fee + stock-avg 45d + 10-lag GBDT)", "answer": _call_of(cb["routes"]["rigorous"])},
            {"name": "Direct shortcut (signal archive + symmetric franking + 5yr historical vol)", "answer": _call_of(cb["routes"]["direct"])},
            {"name": "Over-corrected hedge route", "answer": _call_of(cb["routes"]["hedge"])},
        ],
        "weights": {"recommendation": 15.0, "steps": 75.0, "instruction": 10.0},
    }

    eff_path = os.path.join(HERE, "effort.json")
    with open(eff_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    return res, figures, effort


if __name__ == "__main__":
    res, figs, eff = write_results()
    print(f"Wrote figures.json and effort.json | Call={figs['combine']['golden_call']} | Flips={figs['combine']['flips']}/1728")
