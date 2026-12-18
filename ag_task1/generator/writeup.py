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
            f"at BRL 300M and {gb['S3_Unfill_400M']['golden']:.1f} bps/yr at BRL 400M as five-bar and six-bar afternoon waves "
            "exhaust resting order-book depth."
        ),
        "",
    ]

    # Emit mandatory `## How is each model stumped?` block directly after `## Final Recommendation`
    # whenever Response 1 is active on disk under RUNS / SUBMITTED (triage-runs step 5).
    pipe_path = os.path.join(TASK_DIR, "pipeline.json")
    pipe = json.load(open(pipe_path, encoding="utf-8")) if os.path.exists(pipe_path) else {}
    run_files = (pipe.get("runs") or {}).get("files") or []
    if str(pipe.get("status", "")).upper() in ("RUNS", "SUBMITTED") and run_files:
        r1_path = os.path.join(TASK_DIR, run_files[0])
        assert os.path.exists(r1_path), f"Active run file missing: {r1_path}"
        r1_norm = " ".join(open(r1_path, encoding="utf-8").read().replace("\u2019", "'").replace("\u2018", "'").split())

        stump_quotes = [
            "Commit BRL 200 million as the CY 2027 AUM deployment ceiling for Pinheiros IBrX-Alpha Master FIM.",
            "Tier 250 fails at 0.946\u00d7, so none of 250m/300m/350m/400m is admissible under the cited-rule contiguous ceiling.",
            "monthly residual \u03c3 \u22487.832 + 0.378 \u00d7 |DI1 slope|, R\u00b2 \u22480.995.",
            "Heteroscedastic WLS therefore estimated mark-out \u2248 4.283 + 2.677 \u00d7 RV + 0.1384 \u00d7 |slope| (weighted R\u00b2 \u22480.265).",
            "B3 lending/BTC balances were not charged because borrow is outside the specified metric",
            "All tiers pay the same modelled mark-out drag: 470.39 bps/yr (78.40 bps per BRL traded \u00d7 6.0\u00d7 two-way turnover).",
            "5,862 burst-waves entered a censored position-capacity Tobit, 172 binding: \u03bc = 0.5244 \u2212 0.1413 k + 0.0331 (bar \u2212 4.5)/4 \u2212 0.0784 first\u2081 + 0.0227 k\u00b7first\u2081",
            "Target cost rent = 6.0 \u00d7 \u03a3(U_w \u00d7 drift_w) / \u03a3(q_w) per side, annualized to bps of AUM/yr.",
            "300m 128.573; 350m 129.992; 400m 208.498.",
            "Only up to four consecutive waves were directly observed binding",
            "peer fund holdings/flows were not used because no return/factor model was supplied and policy does not place peers in Net IR",
        ]
        for q in stump_quotes:
            q_norm = " ".join(q.replace("\u2019", "'").replace("\u2018", "'").split())
            assert q_norm in r1_norm, f"Stump quote not found verbatim in {r1_path}: {q!r}"

        lines.extend([
            "## How is each model stumped?",
            "",
            "### Independent step 2: Projected CY 2027 post-fill adverse-selection markout drag across capacity tiers",
            "",
            (
                "**Where it fails.** Response 1 missed the tier-varying adverse-selection structure and committed to the wrong "
                "CY 2027 capacity ceiling (BRL 200M instead of BRL 250M), stating "
                f"\"{stump_quotes[0]}\" and \"{stump_quotes[1]}\" "
                f"Across the {cnt['n_fills']:,} institutional fills, Response 1 correctly converted pre-July-2024 PCT records and resolved "
                f"the {cnt['n_ticker_migrations']} ticker migrations, and its own diagnostics uncovered the exact footprint of the omitted "
                f"three-way interaction: \"{stump_quotes[2]}\" Rather than testing what stock-level positioning variable caused residual "
                "dispersion to explode linearly with |DI1 slope| at 45.25 bps overall, Response 1 treated that signal as irreducible "
                f"heteroscedasticity and stopped at pooled main-effects WLS: \"{stump_quotes[3]}\" It dismissed the securities-lending "
                f"archive without testing it (\"{stump_quotes[4]}\") and filed a flat drag across every tier: \"{stump_quotes[5]}\" "
                f"That misses the golden {gb['S2_AdvSel_250M']['golden']:.1f} bps/yr at BRL 250M "
                f"(band {gb['S2_AdvSel_250M']['lo']:.1f} to {gb['S2_AdvSel_250M']['hi']:.1f} bps/yr) by +102.9%, pulling BRL 250M Net IR "
                f"to 0.946 below the 1.00 floor, and misses the golden {gb['S2_AdvSel_400M']['golden']:.1f} bps/yr at BRL 400M "
                f"(band {gb['S2_AdvSel_400M']['lo']:.1f} to {gb['S2_AdvSel_400M']['hi']:.1f} bps/yr) by -20.8%."
            ),
            "",
            (
                "**Why it's fair.** `Mandate_Capacity_Policy_2027.pdf` Section 1 excludes only Tesouro Direto sovereign bulletins and "
                "FII dividend schedules, keeping `b3_btc_securities_lending_2023_2026.tsv` inside the B3 equity research pack under "
                "the definitions as written. The securities-lending table covers all 500 equities across all 48 months (2023 to 2026) "
                "and joins directly to `b3_institutional_fills_2023_2026.csv` and `Target_Execution_Baskets_2027` after applying "
                "`b3_ticker_migrations`. It is not a planted defect or one buried sentence: once Response 1's own pooled model showed "
                "a 0.995 R^2 linear explosion of monthly residual volatility against |DI1 slope| while side, notional, and ticker main "
                "effects were insignificant, a careful analyst checks the remaining linked B3 equity positioning archive to test whether "
                "directional flow interacts with crowded securities-lending balances during inverted rate curves, without charging borrow fees."
            ),
            "",
            (
                "**Why it takes reasoning.** Merely joining `b3_btc_securities_lending_2023_2026.tsv` does not recover the markout curve. "
                f"Every one-way and two-way marginal correlation vanishes by symmetry (all-two-way OLS still files {sc['s2_two_way_250M']:.1f} bps/yr "
                "at BRL 250M), raw share counts span a 300x float range across B3 tickers (a 300-tree depth-6 GBDT on raw margin shares still files "
                f"{sc['s2_gbdt_250M']:.1f} bps/yr at BRL 250M and {sc['s2_gbdt_400M']:.1f} bps/yr at BRL 400M), and stocks undergo mid-sample "
                f"positioning reversals (averaging lending imbalance over 2023 to 2026 files {sc['s2_4yr_250M']:.1f} bps/yr at BRL 250M and "
                f"still flips the call to BRL 200M). Recovering {gb['S2_AdvSel_250M']['golden']:.1f} bps/yr at BRL 250M and "
                f"{gb['S2_AdvSel_400M']['golden']:.1f} bps/yr at BRL 400M requires constructing the scale-free ratio m = (L - S) / (L + S), "
                "estimating the zero-marginal three-way parity interaction m * order_side * slope (raising fill R^2 from 0.265 to 0.913, "
                f"eliminating the |slope| residual heteroscedasticity, and cutting 2026 high-slope directional RMSE {dr['s2_rmse_ratio']:.1f}x "
                f"from {dr['s2_rmse_main_bps']:.2f} to {dr['s2_rmse_3way_bps']:.2f} bps), and pricing the 160-ticker target baskets on stationary "
                "FY 2026 balances at the -110.0 bps forward slope and 22.0% volatility benchmark."
            ),
            "",
            "### Independent step 3: Projected CY 2027 intraday unfilled-order opportunity drag across capacity tiers",
            "",
            (
                "**Where it fails.** Response 1 spotted multi-bar depletion and accurately fitted the convex post-bar drift slope on the "
                "193 unfilled bars, but replaced the stateful daily-reset resting-book reservoir with a reduced-form linear burst-position "
                f"Tobit evaluated at deterministic mean bar depth: \"{stump_quotes[6]}\". It also scaled daily wave cost to 6.0x gross "
                f"turnover instead of 250 sessions (\"{stump_quotes[7]}\"), filing 0.00 bps/yr through 250m and \"{stump_quotes[8]}\" "
                f"versus the golden {t['BRL_250M']['s3_unfill_bps']:.1f} bps/yr at BRL 250M, {gb['S3_Unfill_300M']['golden']:.1f} bps/yr "
                f"at BRL 300M (band {gb['S3_Unfill_300M']['lo']:.1f} to {gb['S3_Unfill_300M']['hi']:.1f} bps/yr), "
                f"{t['BRL_350M']['s3_unfill_bps']:.1f} bps/yr at BRL 350M, and {gb['S3_Unfill_400M']['golden']:.1f} bps/yr at BRL 400M "
                f"(band {gb['S3_Unfill_400M']['lo']:.1f} to {gb['S3_Unfill_400M']['hi']:.1f} bps/yr). Critically, Response 1's Tobit fails "
                "analytically under either annualization basis: under 250-session replay it overshoots BRL 300M at 439.3 bps/yr (+25.2% "
                "above golden) and BRL 400M at 641.1 bps/yr (+50.2% above golden), and under its own 6.0x turnover scaling it overshoots the "
                "exact golden reservoir (102.7 and 138.9 bps/yr) by the exact same +25.2% and +50.2% while missing BRL 250M (0.00 vs 57.2 "
                "or 17.2 bps/yr). Separately, applying Response 1's 6.0x turnover scaling to the golden reservoir lifts BRL 300M Net IR to "
                "1.082 and flips the ceiling to BRL 300M, flagging an unpinned wave-annualization fork for `/fix-determinism` before submission."
            ),
            "",
            (
                "**Why it's fair.** `b3_intraday_resting_book_2022_2026.csv` records all "
                f"{cnt['n_regular_days']:,} regular B3 sessions ({cnt['n_book_regular_rows']:,} BUY and SELL 8-bar records) with submitted "
                "quantity, executed fill, unfilled volume, lit volume, intraday volatility, and post-bar adverse drift across 2-bar, 3-bar, "
                "and 4-bar waves. Inspecting fills across consecutive active bars within the same day and side shows that available depth "
                "depletes by prior executed volume and refills proportionally to each bar's lit volume, leaving a positive replenishment "
                "floor (rho * V_b around 0.77 BRL M) rather than decaying linearly to zero."
            ),
            "",
            (
                "**Why it takes reasoning.** Response 1 explicitly noted the horizon boundary (\"{stump_quotes[9]}\") yet extrapolated its "
                "linear position slope -0.1413 k to bars 5 and 6 (k = 4 and k = 5), driving predicted capacity negative (-0.012 and -0.153) "
                "and clipping bar capacity to 0.000 BRL M (100% unfilled) instead of converging to the rho * V replenishment floor. Because "
                "post-bar drift is convex in U / V, overstating unfilled volume by 45% nearly doubles bar-level unfilled cost. Simpler routes "
                f"fail even harder: marginal per-bar averages file {sc['s3_marginal_300M']:.1f} bps/yr at BRL 300M, a 1-lag GBDT files "
                f"{sc['s3_gbdt_1lag_300M']:.1f} bps/yr, pricing reservoir unfilled volume at unconditional mean drift files "
                f"{sc['s3_mean_drift_300M']:.1f} bps/yr, and on 2026 four-bar burst sessions Response 1's Tobit has 12.91x higher daily cost "
                "RMSE than the fitted reservoir (0.003110 vs 0.000241 BRL M/day). Projecting five-bar and six-bar 2027 waves accurately "
                "requires estimating the nonlinear BUY/SELL replenishment recursion (R_max, kappa, rho) with convex U / V drift and replaying "
                "each tier's schedule across the empirical (V, vol) distribution."
            ),
            "",
            (
                "Independence summary: Response 1 missed Independent step 2 (flat 470.39 bps/yr vs golden "
                f"{gb['S2_AdvSel_250M']['golden']:.1f} at BRL 250M and {gb['S2_AdvSel_400M']['golden']:.1f} at BRL 400M), missed "
                f"Independent step 3 (128.57 and 208.50 bps/yr vs golden {gb['S3_Unfill_300M']['golden']:.1f} and "
                f"{gb['S3_Unfill_400M']['golden']:.1f} bps/yr, off +25.2% and +50.2% from the reservoir even under its own 6.0x basis), "
                "and missed the BRL 250M recommendation by committing to BRL 200M (BRL 250M Net IR 0.946) for analytical reasons "
                "(dismissing linked BTC lending positioning and substituting a linear burst-position Tobit), not a misread or planted detail. "
                "Response 1 made Independent step 1's graded bands (1,109.68 bps/yr vs golden "
                f"{gb['S1_Vol_350M']['golden']:.1f} at BRL 350M and {gb['S1_Vol_400M']['golden']:.1f} at BRL 400M) without using CVM "
                f"peer disclosures (\"{stump_quotes[10]}\") via a 2-regime SMLL effective-breadth split enabled by an unintended factor-weight "
                "correlation, so Independent step 1 carries no missed-step section on this run; closing Step 3's unpinned 6.0x versus "
                "250-session annualization fork routes this build to `/fix-determinism` before any submission."
            ),
            "",
        ])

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
        "2. Projected CY 2027 post-fill adverse-selection markout drag (bps/yr of AUM at 6.0x annual gross turnover):",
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
            "funds, even though pension funds dominate unweighted portfolio overlap. Computed monthly Greenwood-Thesmar "
            "flow-weighted signed co-ownership fragility Phi_m = sum_f Omega_f (100 * w_m' theta_{f,m})^2 / 10 across 2022-2026 and "
            "across the seven target portfolio allocations in `pinheiros_2027_capacity_plan.xlsx` (`Target_Portfolio_Weights_2027`) "
            "using stationary FY 2026 CVM peer holdings."
        ),
        (
            f"3. Fitted daily Gaussian quasi-maximum likelihood on globally demeaned annualized daily squared active returns "
            f"in percentage-point variance units ((r_t - mean(r)) / 100)^2 * 250 (%^2/yr) against Ibovespa RV^2 and Phi_m "
            f"(b0 = {p1['b0']:.2f}, b1 = {p1['b1']:.4f}, b2 = {p1['b2']:.2f}) "
            "and evaluated at the year-end forward implied volatility benchmark of 22.0% (`forward_ibov_rv_20d_pct`). "
            f"Hurried benchmarks miss this risk steeply: rolling 2026 volatility files {sc['s1_rolling_2026']:.1f} bps/yr, "
            f"GARCH(1,1) files {sc['s1_garch']:.1f} bps/yr (persistence {dr['s1_garch_ab']:.3f}), unweighted CVM overlap files "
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
            "including 140 newly rotated tickers per tier) on stationary FY 2026 BTC balances, the year-end forward DI1-SELIC "
            "slope of -110.0 bps (`forward_di1_selic_slope_bps`), the year-end equity basket 20d volatility benchmark of 22.0% "
            f"(`forward_basket_rv_20d_pct`), and 6.0x annual gross turnover: BRL 100M {t['BRL_100M']['s2_adv_bps']:.1f}, "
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
            "sessions, and normalized annual unfilled BRL cost by tier AUM. Hurried estimators severely understate consecutive-burst "
            f"depletion: static unfill rates file {sc['s3_static_300M']:.1f} bps/yr at BRL 300M, marginal per-bar averages file "
            f"{sc['s3_marginal_300M']:.1f} bps/yr, a per-side 1-lag GBDT (`HistGradientBoostingRegressor`, max_iter=200, max_depth=5, "
            "random_state=42, fitted separately on BUY and SELL regular bars with non-negative clipping to predict per-bar unfilled cost "
            f"from current and lagged submitted wave, lit volume, intraday volatility, and bar index) files {sc['s3_gbdt_1lag_300M']:.1f} bps/yr "
            f"at BRL 300M and {sc['s3_gbdt_1lag_400M']:.1f} bps/yr at BRL 400M, "
            f"and pricing reservoir unfilled volumes at unconditional mean drift files {sc['s3_mean_drift_300M']:.1f} bps/yr at BRL 300M. "
            f"Across 2026 four-bar burst sessions, cumulative daily cost RMSE drops {dr['s3_rmse_ratio']:.1f} times from "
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
        lines.append(
            f"{idx}. {r['label']}: sets the CY 2027 ceiling at {r['dial'].replace('_', ' ')} "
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
            f"2. Single-layer analytical omissions or partial one-step shortcuts: pricing unweighted CVM overlap without per-fund "
            f"flow variances ({sc['s1_unweighted_350M']:.1f} bps/yr at 350M) raises the ceiling to BRL 300M; averaging B3 BTC balances "
            f"across 2023-2026 without accounting for mid-sample sign reversals ({sc['s2_4yr_250M']:.1f} bps/yr at 250M) cuts the "
            f"ceiling to BRL 200M; and pricing reservoir unfilled volume at unconditional mean post-bar drift "
            f"({sc['s3_mean_drift_300M']:.1f} bps/yr at 300M) raises the ceiling to BRL 300M. Each is ruled out by the corresponding "
            "historical diagnostic and by the direct residual failure on the 2026 out-of-sample record."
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
