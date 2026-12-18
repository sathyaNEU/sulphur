#!/usr/bin/env python3
"""Generate ag_task1/submission.md strictly from ag_task1/generator/figures.json.
Follows submission-writeup skill, v6 rubric shape, zero markdown tables, zero em dashes,
zero F1/F2/F3 or drop-one/Cartesian closeout boilerplate, and 100% figures.json coverage.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def write_submission():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)

    d = fig["display"]
    t = d["tiers"]
    gb = d["graded_bands_1dp"]
    dr = d["diagnostics_rounded"]
    sc = d["shortcuts_1dp"]
    rir = d["route_irs_3dp"]
    cnt = fig["counts"]
    p1 = fig["params"]["s1_qmle"]
    p2 = fig["params"]["s2_ols"]
    p3r = fig["params"]["s3_reservoir"]
    p3d = fig["params"]["s3_drift"]
    vr = fig["valid_routes"]

    lines = [
        "## Tags",
        "",
        "Domain: Quantitative Finance",
        "Subdomain: Strategy Backtesting & Evaluation",
        "Analysis Type: Forecasting & Predictive Modeling",
        "",
        "## Final Recommendation",
        "",
        (
            "Commit Pinheiros Asset Management's CY 2027 assets under management capacity ceiling for "
            "Pinheiros IBrX-Alpha Master FIM at BRL 250 million, rejecting the BRL 300 million, BRL 350 million, "
            "and BRL 400 million deployment tiers. "
            f"Projected CY 2027 annualized active return volatility rises to {gb['S1_Vol_350M']['golden']:.1f} bps/yr "
            f"at BRL 350M and {gb['S1_Vol_400M']['golden']:.1f} bps/yr at BRL 400M once high-flow-volatility daily-liquidity "
            "peer-fund co-ownership is priced. "
            f"Projected CY 2027 post-fill adverse-selection markout drag stays at {gb['S2_AdvSel_250M']['golden']:.1f} bps/yr "
            f"at BRL 250M under contrarian positioning before climbing to {gb['S2_AdvSel_400M']['golden']:.1f} bps/yr at BRL 400M. "
            f"Projected CY 2027 intraday unfilled-order opportunity drag jumps to {gb['S3_Unfill_300M']['golden']:.1f} bps/yr "
            f"at BRL 300M and {gb['S3_Unfill_400M']['golden']:.1f} bps/yr at BRL 400M as five-bar, six-bar, and seven-bar "
            "waves exhaust resting order-book depth."
        ),
        "",
    ]

    # Emit mandatory `## How is each model stumped?` block directly after `## Final Recommendation`
    # whenever Response 1 is active on disk under RUNS / SUBMITTED (triage-runs step 5).
    pipe_path = os.path.join(TASK_DIR, "pipeline.json")
    pipe = json.load(open(pipe_path, encoding="utf-8")) if os.path.exists(pipe_path) else {}
    run_files = (pipe.get("runs") or {}).get("files") or []
    if str(pipe.get("status", "")).upper() in ("RUNS", "SUBMITTED") and run_files:
        raise RuntimeError("RUNS status active: populate fresh stump block from current active run before emitting.")

    lines.extend([
        "## Supplementary Questions",
        "",
        "### pinheiros_2027_capacity_model.xlsx",
        "Five-sheet linked Excel capacity model covering the seven authorized tiers, CVM flow-fragility active volatility, B3 BTC three-way markout drag, intraday resting-book reservoir replay, and CY 2027 policy inputs.",
        "",
        "1. Projected CY 2027 annualized active return volatility (bps/yr) for the high-crowding expansion tiers:",
        f"a. BRL 350M tier: {gb['S1_Vol_350M']['golden']:.1f} bps/yr (acceptable range {gb['S1_Vol_350M']['lo']:.1f} to {gb['S1_Vol_350M']['hi']:.1f} bps/yr).",
        f"b. BRL 400M tier: {gb['S1_Vol_400M']['golden']:.1f} bps/yr (acceptable range {gb['S1_Vol_400M']['lo']:.1f} to {gb['S1_Vol_400M']['hi']:.1f} bps/yr).",
        "",
        f"2. Projected CY 2027 post-fill adverse-selection markout drag (bps/yr of AUM at {d['turnover_mult']:.1f}x annual gross turnover):",
        f"a. BRL 250M tier: {gb['S2_AdvSel_250M']['golden']:.1f} bps/yr (acceptable range {gb['S2_AdvSel_250M']['lo']:.1f} to {gb['S2_AdvSel_250M']['hi']:.1f} bps/yr).",
        f"b. BRL 400M tier: {gb['S2_AdvSel_400M']['golden']:.1f} bps/yr (acceptable range {gb['S2_AdvSel_400M']['lo']:.1f} to {gb['S2_AdvSel_400M']['hi']:.1f} bps/yr).",
        "",
        "3. Projected CY 2027 intraday unfilled-order opportunity drag (bps/yr of AUM across 250 B3 sessions):",
        f"a. BRL 300M tier: {gb['S3_Unfill_300M']['golden']:.1f} bps/yr (acceptable range {gb['S3_Unfill_300M']['lo']:.1f} to {gb['S3_Unfill_300M']['hi']:.1f} bps/yr).",
        f"b. BRL 400M tier: {gb['S3_Unfill_400M']['golden']:.1f} bps/yr (acceptable range {gb['S3_Unfill_400M']['lo']:.1f} to {gb['S3_Unfill_400M']['hi']:.1f} bps/yr).",
        "",
        "### pinheiros_2027_capacity_committee_deck.pptx",
        "Seven-slide trustee briefing deck presenting the BRL 250M CY 2027 capacity ceiling recommendation, Net Information Ratio curve across all seven authorized tiers, risk and execution cost drivers, specification sensitivity, and CY 2027 risk guardrails.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Projected CY 2027 annualized active return volatility across capacity tiers",
        (
            f"1. Loaded {cnt['n_daily_returns']} regular B3 sessions of daily active returns, {cnt['n_monthly_weights']} monthly "
            f"dollar-neutral portfolio weights across 200 equities, and {cnt['n_ticker_migrations']} B3 ticker migrations from "
            "`pinheiros_mandate_backtest_2022_2026.db`, paired with `b3_macro_di1_ibov_2022_2026.tsv` (60 months) and "
            f"`cvm_peer_fund_disclosures_2022_2026.ndjson` after filtering strictly to the {cnt['n_cvm_final']} FINAL_AUDITED "
            f"disclosures (excluding {cnt['n_cvm_provisional']} superseded PROVISIONAL snapshots) and remapping legacy tickers."
        ),
        (
            f"2. Estimated each of the 80 CVM peer funds' monthly net-flow variance across 60 months: the 20 daily-liquidity "
            f"MULTIMERCADO_D1 funds carry {dr['s1_fim_vs_pension_var_ratio']:.1f} times higher mean flow variance than the 45 PENSION_EFPC "
            f"funds, even though pension funds dominate unweighted portfolio overlap {dr['s1_unwt_pen_fim_ratio']:.1f} to 1. "
            "Computed monthly Greenwood-Thesmar flow-weighted signed co-ownership fragility "
            "Phi_m = sum_f Omega_f (100 * w_m' theta_{f,m})^2 / 10 across 2022-2026 and evaluated the seven target portfolio "
            "allocations in `pinheiros_2027_capacity_plan.xlsx` (`Target_Portfolio_Weights_2027`) against stationary FY 2026 CVM "
            "peer holdings (accounting for peer-fund factor rotation across 2022-2025; using 5-year-average peer holdings drops "
            f"BRL 350M volatility to {sc['s1_5yr_cvm_350M']:.1f} bps/yr)."
        ),
        (
            f"3. Fitted daily Gaussian quasi-maximum likelihood on globally demeaned annualized daily squared active returns "
            f"in percentage-point variance units ((r_t - mean(r)) / 100)^2 * 250 (%^2/yr) against Ibovespa RV^2 and Phi_m "
            f"(b0 = {p1['b0']:.2f}, b1 = {p1['b1']:.4f}, b2 = {p1['b2']:.2f}) "
            "and evaluated at the year-end forward implied volatility benchmark of 22.0% (`forward_ibov_rv_20d_pct`). "
            f"Hurried benchmarks miss this risk steeply: rolling 2026 volatility files {sc['s1_rolling_2026']:.1f} bps/yr, "
            f"250-day horizon GARCH(1,1) (persistence capped at {dr['s1_garch_ab']:.3f}) files {sc['s1_garch']:.1f} bps/yr, unweighted CVM overlap files "
            f"{sc['s1_unweighted_350M']:.1f} bps/yr at BRL 350M, and a gradient-boosted baseline (`HistGradientBoostingRegressor`, "
            f"max_iter=150, max_depth=4, min_samples_leaf=5, random_state=42) on monthly Ibovespa 20d RV, aggregate CVM net and "
            f"gross ownership, unweighted overlap, and SMLL gross weight share files {sc['s1_gbdt_350M']:.1f} bps/yr at BRL 350M. "
            f"Across five equal 12-month historical fragility quintiles, flow-weighted fragility explains "
            f"{dr['s1_r2_full_pct']:.1f}% of quintile active-variance variation versus {dr['s1_r2_macro_pct']:.1f}% for macro-only OLS, "
            f"{dr['s1_r2_pension_pct']:.1f}% for pension-only placebo fragility, and {dr['s1_r2_unweighted_pct']:.1f}% for unweighted overlap."
        ),
        (
            f"4. Projected annualized active return volatility across all seven authorized tiers: BRL 100M {t['BRL_100M']['s1_vol_bps']:.1f}, "
            f"BRL 150M {t['BRL_150M']['s1_vol_bps']:.1f}, BRL 200M {t['BRL_200M']['s1_vol_bps']:.1f}, BRL 250M {t['BRL_250M']['s1_vol_bps']:.1f}, "
            f"BRL 300M {t['BRL_300M']['s1_vol_bps']:.1f}, BRL 350M {t['BRL_350M']['s1_vol_bps']:.1f}, and BRL 400M {t['BRL_400M']['s1_vol_bps']:.1f} bps/yr."
        ),
        (
            f"Result: CY 2027 annualized active return volatility is {gb['S1_Vol_350M']['golden']:.1f} bps/yr for BRL 350M "
            f"(band {gb['S1_Vol_350M']['lo']:.1f} to {gb['S1_Vol_350M']['hi']:.1f} bps/yr) and "
            f"{gb['S1_Vol_400M']['golden']:.1f} bps/yr for BRL 400M "
            f"(band {gb['S1_Vol_400M']['lo']:.1f} to {gb['S1_Vol_400M']['hi']:.1f} bps/yr)."
        ),
        "",
        "### Independent step 2: Projected CY 2027 post-fill adverse-selection markout drag across capacity tiers",
        (
            f"1. Loaded {cnt['n_fills']} institutional fills from `b3_institutional_fills_2023_2026.csv`, standardized all "
            f"{cnt['n_fills_pct_scaled']} pre-July-2024 PCT rows by multiplying by 100 per `B3_PUMA_OMS_Release_Note_2024.pdf`, "
            f"and resolved {cnt['n_ticker_migrations']} B3 corporate-action ticker migrations via `b3_ticker_migrations` in "
            f"`pinheiros_mandate_backtest_2022_2026.db` across fills ({cnt['n_fills_ticker_migrated']} rows) and "
            f"`b3_btc_securities_lending_2023_2026.tsv` ({cnt['n_btc_rows']} stock-months across 500 equities)."
        ),
        (
            "2. Linked each fill by canonical ticker and month to `b3_btc_securities_lending_2023_2026.tsv` and "
            "`b3_macro_di1_ibov_2022_2026.tsv`, computing the scale-free securities-lending margin imbalance ratio "
            "m_{k,t} = (margin_long_shares - margin_short_shares) / (margin_long_shares + margin_short_shares) to remove "
            "the blue-chip-to-small-cap share-float scale distortion across the 500-ticker B3 universe."
        ),
        (
            f"3. Fitted five-minute post-fill markout (bps) on 20-day realized volatility, absolute DI1-to-SELIC curve slope, "
            f"and the zero-marginal three-way parity product m * order_side * slope (intercept = {p2['alpha0']:.2f}, "
            f"RV slope = {p2['gamma_rv']:.2f}, |slope| = {p2['gamma_absslp']:.4f}, three-way beta = {p2['beta_3way']:.3f}). "
            f"Hurried routes miss this interaction completely: flat main-effects OLS files {sc['s2_main_ols_250M']:.1f} bps/yr "
            f"at BRL 250M and {sc['s2_main_ols_400M']:.1f} bps/yr at BRL 400M, all-two-way OLS files {sc['s2_two_way_250M']:.1f} bps/yr "
            f"at BRL 250M, a raw-BTC GBDT (`HistGradientBoostingRegressor`, max_iter=300, max_depth=6, learning_rate=0.06, "
            f"random_state=42, on 20d RV, curve slope, side, and raw margin long/short/pool shares) files {sc['s2_gbdt_250M']:.1f} bps/yr "
            f"at BRL 250M and {sc['s2_gbdt_400M']:.1f} bps/yr at BRL 400M, and averaging BTC balances across all four years (ignoring mid-sample "
            f"positioning reversals) files {sc['s2_4yr_250M']:.1f} bps/yr at BRL 250M. Across 2026 out-of-sample fills with |slope| >= 70 bps, "
            f"directional markout residual RMSE drops {dr['s2_rmse_ratio']:.1f} times from {dr['s2_rmse_main_bps']:.2f} bps under "
            f"main-effects OLS to {dr['s2_rmse_3way_bps']:.2f} bps under three-way BTC parity."
        ),
        (
            f"4. Evaluated each tier's 160-ticker planned basket in `pinheiros_2027_capacity_plan.xlsx` (`Target_Execution_Baskets_2027`, "
            "including 140 sparsely traded newly rotated tickers per tier, EQ361 to EQ500) on stationary FY 2026 BTC balances, the year-end forward DI1-SELIC "
            "slope of -110.0 bps (`forward_di1_selic_slope_bps`), the year-end equity basket 20d volatility benchmark of 22.0% "
            f"(`forward_basket_rv_20d_pct`), and {d['turnover_mult']:.1f}x annual gross turnover: BRL 100M {t['BRL_100M']['s2_adv_bps']:.1f}, "
            f"BRL 150M {t['BRL_150M']['s2_adv_bps']:.1f}, BRL 200M {t['BRL_200M']['s2_adv_bps']:.1f}, BRL 250M {t['BRL_250M']['s2_adv_bps']:.1f}, "
            f"BRL 300M {t['BRL_300M']['s2_adv_bps']:.1f}, BRL 350M {t['BRL_350M']['s2_adv_bps']:.1f}, and BRL 400M {t['BRL_400M']['s2_adv_bps']:.1f} bps/yr."
        ),
        (
            f"Result: CY 2027 post-fill adverse-selection markout drag is {gb['S2_AdvSel_250M']['golden']:.1f} bps/yr for BRL 250M "
            f"(band {gb['S2_AdvSel_250M']['lo']:.1f} to {gb['S2_AdvSel_250M']['hi']:.1f} bps/yr) and "
            f"{gb['S2_AdvSel_400M']['golden']:.1f} bps/yr for BRL 400M "
            f"(band {gb['S2_AdvSel_400M']['lo']:.1f} to {gb['S2_AdvSel_400M']['hi']:.1f} bps/yr)."
        ),
        "",
        "### Independent step 3: Projected CY 2027 intraday unfilled-order opportunity drag across capacity tiers",
        (
            f"1. Loaded {cnt['n_book_total_rows']} intraday resting-book bar records from `b3_intraday_resting_book_2022_2026.csv`, "
            f"converted all {cnt['n_book_pct_scaled']} pre-July-2024 PCT drift rows to BPS per `B3_PUMA_OMS_Release_Note_2024.pdf`, "
            f"and separated the {cnt['n_book_regular_rows']} REGULAR 8-bar session records ({cnt['n_regular_days']} B3 sessions) "
            f"from the {cnt['n_book_ash_rows']} Ash Wednesday afternoon half-session bars (5 half-days with zero submitted wave volume)."
        ),
        (
            "2. Fitted the daily-reset intraday resting-book liquidity reservoir (opening depth R_1 = min(R_max, kappa * V_1), "
            "bar execution F_b = min(Q_b, R_b), and replenishment R_b = min(R_max, max(0, R_{b-1} - F_{b-1}) + rho * V_b)) "
            f"separately for BUY and SELL books via nonlinear least squares over active wave bars (BUY: R_max = {p3r['BUY']['R_max']:.3f} BRL M, "
            f"kappa = {p3r['BUY']['kappa']:.4f}, rho = {p3r['BUY']['rho']:.4f}; SELL: R_max = {p3r['SELL']['R_max']:.3f} BRL M, "
            f"kappa = {p3r['SELL']['kappa']:.4f}, rho = {p3r['SELL']['rho']:.4f}) and estimated the convex post-bar drift equation "
            f"drift_bps = {p3d['d0']:.2f} + {p3d['d1']:.4f} * intraday_vol + {p3d['d2']:.1f} * (unfilled / lit_volume)."
        ),
        (
            f"3. Replayed each tier's planned CY 2027 8-bar BUY and SELL wave schedule from `pinheiros_2027_capacity_plan.xlsx` "
            f"(`Intraday_Wave_Schedules_2027`) across all {cnt['n_regular_days']} historical daily (V, vol) paths, scaled to 250 B3 "
            f"sessions, and normalized annual unfilled BRL cost by tier AUM. Because every tier's daily schedule sums identically to "
            f"{d['turnover_mult']:.1f}x planned annual gross two-way turnover ({d['turnover_per_side']:.1f}x per side) across 250 sessions "
            "per `Mandate_Capacity_Policy_2027.pdf` Sections 3 and 4, direct 250-session annualization and turnover-normalized wave "
            f"scaling agree to {dr['sf13_turnover_wave_max_diff_bps']:.3f} bps/yr across all seven tiers. Hurried estimators severely "
            f"understate consecutive-burst depletion: static unfill rates file {sc['s3_static_300M']:.1f} bps/yr at BRL 300M, marginal "
            f"per-bar averages file {sc['s3_marginal_300M']:.1f} bps/yr, a per-side 1-lag GBDT (`HistGradientBoostingRegressor`, "
            "max_iter=200, max_depth=5, random_state=42, fitted separately on BUY and SELL regular bars with non-negative clipping to "
            f"predict per-bar unfilled cost from current and lagged submitted wave, lit volume, intraday volatility, and bar index) files "
            f"{sc['s3_gbdt_1lag_300M']:.1f} bps/yr at BRL 300M and {sc['s3_gbdt_1lag_400M']:.1f} bps/yr at BRL 400M, "
            f"and pricing reservoir unfilled volumes at per-side active-bar mean drift files {sc['s3_mean_drift_300M']:.1f} bps/yr at BRL 300M. "
            f"Across 2026 four-bar burst side-sessions (n = {dr['s3_n_burst_2026_side_sessions']}), cumulative daily cost RMSE drops {dr['s3_rmse_ratio']:.1f} times from "
            f"{dr['s3_rmse_gbdt_brl_m']:.5f} BRL M/day under 1-lag GBDT to {dr['s3_rmse_res_brl_m']:.5f} BRL M/day under bar-by-bar reservoir replay."
        ),
        (
            f"4. Projected CY 2027 intraday unfilled-order opportunity drag across all seven authorized tiers: BRL 100M "
            f"{t['BRL_100M']['s3_unfill_bps']:.1f}, BRL 150M {t['BRL_150M']['s3_unfill_bps']:.1f}, BRL 200M {t['BRL_200M']['s3_unfill_bps']:.1f}, "
            f"BRL 250M {t['BRL_250M']['s3_unfill_bps']:.1f}, BRL 300M {t['BRL_300M']['s3_unfill_bps']:.1f}, "
            f"BRL 350M {t['BRL_350M']['s3_unfill_bps']:.1f}, and BRL 400M {t['BRL_400M']['s3_unfill_bps']:.1f} bps/yr."
        ),
        (
            f"Result: CY 2027 intraday unfilled-order opportunity drag is {gb['S3_Unfill_300M']['golden']:.1f} bps/yr for BRL 300M "
            f"(band {gb['S3_Unfill_300M']['lo']:.1f} to {gb['S3_Unfill_300M']['hi']:.1f} bps/yr) and "
            f"{gb['S3_Unfill_400M']['golden']:.1f} bps/yr for BRL 400M "
            f"(band {gb['S3_Unfill_400M']['lo']:.1f} to {gb['S3_Unfill_400M']['hi']:.1f} bps/yr)."
        ),
        "",
        "### Combine",
        (
            "Applying the Net Information Ratio standard in `Mandate_Capacity_Policy_2027.pdf` (1,600.0 bps/yr charter gross alpha "
            "less adverse-selection drag, unfilled-order drag, and fixed platform fee 20,000 / K bps/yr, divided by projected CY 2027 "
            "annualized active volatility, excluding out-of-scope Tesouro Direto and FII files) produces Net IR values of "
            f"{t['BRL_100M']['net_ir']:.3f} at BRL 100M (Net Alpha {t['BRL_100M']['net_alpha_bps']:.1f} bps/yr), "
            f"{t['BRL_150M']['net_ir']:.3f} at BRL 150M ({t['BRL_150M']['net_alpha_bps']:.1f} bps/yr), "
            f"{t['BRL_200M']['net_ir']:.3f} at BRL 200M ({t['BRL_200M']['net_alpha_bps']:.1f} bps/yr), and "
            f"{t['BRL_250M']['net_ir']:.3f} at BRL 250M ({t['BRL_250M']['net_alpha_bps']:.1f} bps/yr) clearing the inclusive 1.00 floor, "
            f"before dropping sharply below 1.00 at BRL 300M ({t['BRL_300M']['net_ir']:.3f}, Net Alpha {t['BRL_300M']['net_alpha_bps']:.1f} bps/yr), "
            f"BRL 350M ({t['BRL_350M']['net_ir']:.3f}), and BRL 400M ({t['BRL_400M']['net_ir']:.3f}). "
            f"The binding CY 2027 capacity ceiling is therefore BRL 250 million, holding a +{d['constants']['margin_250M']:.3f} Net IR "
            f"margin above 1.00 at BRL 250M against a {d['constants']['shortfall_300M']:.3f} shortfall at BRL 300M. "
            "Missing any single analytical layer shifts the ceiling onto a different wrong tier: "
            f"omitting CVM peer-fund flow fragility lifts BRL 350M to Net IR {rir['drop_S1_350M']:.3f} (committing to BRL 350M); "
            f"omitting B3 BTC lending parity pulls BRL 250M down to Net IR {rir['drop_S2_250M']:.3f} (cutting prematurely to BRL 200M); "
            f"and omitting intraday resting-book reservoir replay lifts BRL 300M to Net IR {rir['drop_S3_300M']:.3f} (over-allocating to BRL 300M)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
    ])

    for idx, r in enumerate(vr, start=1):
        extra = (
            f" (direct 250-session annualization and {d['turnover_mult']:.1f}x turnover-normalized wave scaling are "
            f"algebraically identical to {dr['sf13_turnover_wave_max_diff_bps']:.3f} bps/yr across all seven tiers "
            f"under `Mandate_Capacity_Policy_2027.pdf` Sections 3 and 4)"
            if idx == 1 else ""
        )
        lines.append(
            f"{idx}. {r['label']}{extra}: sets the CY 2027 ceiling at {r['dial'].replace('_', ' ')} "
            f"(BRL 250M Net IR {r['ir_250M']:.3f}, BRL 300M Net IR {r['ir_300M']:.3f}; "
            f"active vol 350M {r['S1_Vol_350M']:.1f} bps, adverse selection 250M {r['S2_AdvSel_250M']:.1f} bps, "
            f"unfilled drag 300M {r['S3_Unfill_300M']:.1f} bps, every figure inside its band)."
        )

    lines.extend([
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard volatility, markout, and intraday execution shortcuts (rolling 2026 volatility {sc['s1_rolling_2026']:.1f} bps/yr "
            f"or aggregate-CVM GBDT {sc['s1_gbdt_350M']:.1f} bps/yr; main-effects OLS {sc['s2_main_ols_250M']:.1f} bps/yr or "
            f"raw-BTC GBDT {sc['s2_gbdt_250M']:.1f} bps/yr at 250M; marginal per-bar average {sc['s3_marginal_300M']:.1f} bps/yr or "
            f"1-lag GBDT {sc['s3_gbdt_1lag_300M']:.1f} bps/yr at 300M): leaves every tier above 1.00 (BRL 400M Net IR "
            f"{rir['reflex_400M']:.3f} reflex / {rir['rigorous_400M']:.3f} ML) and wrongly recommends BRL 400M. Ruled out directly "
            f"by three historical empirical checks: CVM fund-class placebo quintile R^2 ({dr['s1_r2_full_pct']:.1f}% vs "
            f"{dr['s1_r2_unweighted_pct']:.1f}% unweighted and {dr['s1_r2_macro_pct']:.1f}% macro-only), 2026 out-of-sample directional "
            f"high-slope markout residual RMSE ({dr['s2_rmse_3way_bps']:.2f} vs {dr['s2_rmse_main_bps']:.2f} bps), and 2026 "
            f"four-bar burst-day cumulative cost RMSE ({dr['s3_rmse_res_brl_m']:.5f} vs {dr['s3_rmse_gbdt_brl_m']:.5f} BRL M/day)."
        ),
        (
            f"2. Single-layer analytical omissions, partial one-step shortcuts, or deterministic mean-depth replay: pricing unweighted "
            f"CVM overlap without per-fund flow variances ({sc['s1_unweighted_350M']:.1f} bps/yr at 350M) or averaging CVM peer holdings "
            f"across 2022-2026 despite factor rotation ({sc['s1_5yr_cvm_350M']:.1f} bps/yr at 350M) raises the ceiling to BRL 300M; "
            f"averaging B3 BTC balances across 2023-2026 without accounting for mid-sample sign reversals ({sc['s2_4yr_250M']:.1f} bps/yr "
            f"at 250M) cuts the ceiling to BRL 200M; pricing reservoir unfilled volume at per-side active-bar mean post-bar drift "
            f"({sc['s3_mean_drift_300M']:.1f} bps/yr at 300M) raises the ceiling to BRL 300M; and evaluating the fitted Step 3 "
            "reservoir deterministically at mean bar depth E[V] instead of replaying empirical daily (V, vol) paths understates "
            f"unfilled drag by Jensen's inequality on convex excess demand (BRL 250M {dr['s3_det_250M']:.1f} vs "
            f"{t['BRL_250M']['s3_unfill_bps']:.1f} bps/yr, BRL 300M {dr['s3_det_300M']:.1f} vs {t['BRL_300M']['s3_unfill_bps']:.1f} bps/yr, "
            f"BRL 400M {dr['s3_det_400M']:.1f} vs {t['BRL_400M']['s3_unfill_bps']:.1f} bps/yr, though even deterministic replay rejects "
            f"BRL 300M at Net IR {dr['s3_det_ir_300M']:.3f} and preserves BRL 250M at Net IR {dr['s3_det_ir_250M']:.3f}). Each shortcut "
            "is ruled out by the corresponding historical diagnostic (CVM placebo quintiles, 2026 BTC rotation sign tests, and 2026 "
            "four-bar burst RMSE plus empirical depth dispersion across 1,243 regular sessions)."
        ),
        "",
    ])

    out = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {out} ({len(text):,} chars).")
    return out


if __name__ == "__main__":
    write_submission()
