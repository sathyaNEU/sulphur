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
        r1_path = os.path.join(TASK_DIR, run_files[0])
        assert os.path.exists(r1_path), f"Active run file missing: {r1_path}"
        r1_raw = open(r1_path, encoding="utf-8").read()
        r1_norm = " ".join(r1_raw.split())

        def _q(text):
            assert " ".join(text.split()) in r1_norm, f"Stale Response 1 quote: {text!r}"
            return f'"{text}"'

        for tok in ("809.81", "811.25", "457.20", "458.06", "8.88", "5.47", "12.46", "7.41", "455.57", "458.06"):
            assert tok in r1_raw, f"Response 1 figure missing from saved run: {tok}"

        q_s1_scope = _q("External sovereign fixed-income/FII material, peer disclosures and securities lending are not Net IR terms and were excluded")
        q_s1_mle = _q("The primary model is normal maximum likelihood on conditional variance: log sigma_day = beta0 + beta1*RV + beta2*slope_100 + beta3*(RV x slope_100) + beta4*S + beta5*(RV x S)")
        q_s1_flat = _q("Tier volatility is 805.53, 806.96, 808.38, 808.38, 809.81, 809.81 and 811.25 bps/yr for 100-400M, a 5.71 bps/yr (0.71%) total range.")
        q_s1_reg = _q("Monthly realized volatility ranged 440.06-1,521.35 bps/yr and residual month z-squared dispersion 0.35-2.73, so regimes are real")
        q_s1_cv = _q("Blocked five-year CV log-loss favored RV-only (4.4818) over the full specification (4.5067)")

        q_s2_rej = _q("Peer-relative, lending, Tesouro or FII capacity terms. Rejected because these files are outside the filed mandate components or contain no Net IR term")
        q_s2_ols = _q("Pooled OLS of normalized fill markout on RV (percentage points) and BUY indicator, HC3 covariance: markout = 8.0541 + 1.3333*RV + 1.4433*BUY; R2 0.147; residual sigma about 23.01 bps")
        q_s2_var = _q("after RV and side adjustment a method-of-moments ticker variance component was zero, so sparse basket-line means were not treated as capacity parameters")
        q_s2_side = _q("side premium is pooled despite year volatility (BUY premium -2.25 to +6.11 bps across years)")

        q_s3_mod = _q("Historical regular-session submitted waves were used to fit (i) logistic P(at least one unfilled order) on participation (wave/cell lit volume), SELL and bar group (early bars 1-2, mid bar 3, peak bar 5, late reference bars 4/6/7/8), and (ii) gamma log-link expected cost (unfilled fraction x post-bar adverse drift, bps per traded BRL) on participation, bar - 5 and SELL.")
        q_s3_nonm = _q("Tier drag is non-monotone because wave size and intraday bars change: 1.81, 3.77, 7.80, 6.08, 8.88, 6.84 and 5.47 bps/yr.")
        q_s3_concl = _q("This component cannot drive the ceiling under any tested treatment.")
        q_rec_r1 = _q("Commit BRL 400M of 2027 assets under management as the capacity ceiling for Pinheiros IBrX-Alpha Master FIM.")

        lines.extend([
            "## How is each model stumped?",
            "",
            "### Independent step 1: Projected CY 2027 annualized active return volatility across capacity tiers",
            "",
            (
                f"**Where it fails.** Response 1 missed this step completely, projecting flat active return volatility of "
                f"809.81 bps/yr at BRL 350M and 811.25 bps/yr at BRL 400M against the golden figures of "
                f"{gb['S1_Vol_350M']['golden']:.1f} bps/yr (band {gb['S1_Vol_350M']['lo']:.1f} to {gb['S1_Vol_350M']['hi']:.1f} bps/yr) "
                f"and {gb['S1_Vol_400M']['golden']:.1f} bps/yr (band {gb['S1_Vol_400M']['lo']:.1f} to {gb['S1_Vol_400M']['hi']:.1f} bps/yr), "
                f"missing by -29.2% and -31.4%. During scoping, Response 1 discarded `cvm_peer_fund_disclosures_2022_2026.ndjson` without "
                f"empirical testing: {q_s1_scope}. It instead modeled active volatility solely from macro variables and SMLL sleeve weight "
                f"share: {q_s1_mle}. That specification produced almost no cross-tier risk slope: {q_s1_flat} Crucially, Response 1 saw "
                f"direct statistical evidence that its model missed major variance drivers, writing {q_s1_reg} and {q_s1_cv}, yet stopped "
                "rather than testing peer-fund co-ownership fragility."
            ),
            "",
            (
                "**Why it's fair.** `Mandate_Capacity_Policy_2027.pdf` Section 1 explicitly excludes only Tesouro Direto sovereign "
                "bulletins and FII dividend calendars, never CVM equity peer-fund disclosures, and Section 4 requires projecting "
                "`sigma_active_2027(K)` consistent with the target portfolio allocations filed in `pinheiros_2027_capacity_plan.xlsx`. "
                f"The co-ownership crowding variance operates across all 60 historical months, {cnt['n_daily_returns']} regular B3 sessions, "
                "200 equities, and 80 CVM peer funds in `cvm_peer_fund_disclosures_2022_2026.ndjson` paired with `monthly_portfolio_weights` "
                "in `pinheiros_mandate_backtest_2022_2026.db`, not on any single planted row. Comparing realized monthly active variance "
                "against `cvm_peer_fund_disclosures_2022_2026.ndjson` immediately resolves the exact regime dispersion Response 1 noticed: "
                "Response 1's own unexplained monthly z-squared residuals correlate with flow-weighted peer fragility at r = 0.7888, while "
                "replacing its 6-parameter macro/SMLL model with the 3-parameter CVM flow-fragility QMLE cuts AIC by 93.10 points "
                "(11017.40 vs 11110.49), improves 5-fold blocked-year out-of-sample log-loss by 93.28 nats (4.4320 vs 4.5070 per day), "
                f"and raises five-quintile active-variance R-squared from 23.2% to {dr['s1_r2_full_pct']:.1f}%."
            ),
            "",
            (
                "**Why it takes reasoning.** Even after recognizing that `cvm_peer_fund_disclosures_2022_2026.ndjson` governs mandate "
                f"active risk, obvious one-step repairs fail completely. Computing unweighted CVM peer overlap produces {sc['s1_unweighted_350M']:.1f} bps/yr "
                "at BRL 350M and flips the ceiling to BRL 300M because the 45 low-flow-volatility PENSION_EFPC funds dominate unweighted "
                f"overlap {dr['s1_unwt_pen_fim_ratio']:.1f} to 1 while carrying {dr['s1_fim_vs_pension_var_ratio']:.1f} times lower flow variance "
                f"than the 20 daily-liquidity MULTIMERCADO_D1 funds; five-quintile R-squared stays at {dr['s1_r2_unweighted_pct']:.1f}% for "
                f"unweighted overlap and {dr['s1_r2_pension_pct']:.1f}% for pension placebo fragility. Averaging CVM peer holdings across "
                f"2022 to 2026 ignores multi-year peer factor rotation and drops BRL 350M volatility to {sc['s1_5yr_cvm_350M']:.1f} bps/yr, "
                f"while a gradient-boosted baseline on aggregate ownership and SMLL share files {sc['s1_gbdt_350M']:.1f} bps/yr. Solving the "
                f"step requires four linked operations: filtering strictly to the {cnt['n_cvm_final']} FINAL_AUDITED CVM snapshots with "
                "legacy tickers remapped, estimating per-fund monthly net-flow variance across 80 funds, computing monthly "
                "Greenwood-Thesmar quadratic signed co-ownership fragility across all 60 months, and fitting conditional active variance "
                "(QMLE or GLM) projected onto stationary FY 2026 peer holdings at the 22.0% year-end volatility benchmark."
            ),
            "",
            "### Independent step 2: Projected CY 2027 post-fill adverse-selection markout drag across capacity tiers",
            "",
            (
                "**Where it fails.** Response 1 missed this step completely, filing 457.20 bps/yr at BRL 250M and 458.06 bps/yr at "
                f"BRL 400M against the golden figures of {gb['S2_AdvSel_250M']['golden']:.1f} bps/yr "
                f"(band {gb['S2_AdvSel_250M']['lo']:.1f} to {gb['S2_AdvSel_250M']['hi']:.1f} bps/yr) and "
                f"{gb['S2_AdvSel_400M']['golden']:.1f} bps/yr "
                f"(band {gb['S2_AdvSel_400M']['lo']:.1f} to {gb['S2_AdvSel_400M']['hi']:.1f} bps/yr), missing by +100.3% at BRL 250M "
                "and -23.0% at BRL 400M. After cleaning `b3_institutional_fills_2023_2026.csv`, Response 1 dismissed "
                f"`b3_btc_securities_lending_2023_2026.tsv` on the mistaken assumption that lending data could only enter as a borrow charge: "
                f"{q_s2_rej}. It instead fit a pooled side-and-volatility regression: {q_s2_ols}. Response 1 checked unconditional ticker "
                f"random effects and concluded {q_s2_var}, and noted that {q_s2_side}, leaving all seven tiers nearly flat at 455.57 to "
                "458.06 bps/yr."
            ),
            "",
            (
                "**Why it's fair.** `Mandate_Capacity_Policy_2027.pdf` Section 1 excludes only Tesouro Direto and FII files, and the "
                "golden solution never charges a securities-lending borrow fee; it uses B3 BTC margin balances solely to explain equity "
                "post-fill five-minute markout across each tier's 160-ticker planned execution basket in `pinheiros_2027_capacity_plan.xlsx`. "
                f"The omitted interaction leaves an unmistakable footprint across all {cnt['n_fills']} institutional fills and 48 months: "
                "the monthly standard deviation of Response 1's own pooled OLS residuals correlates with the absolute DI1-to-SELIC curve "
                "slope in `b3_macro_di1_ibov_2022_2026.tsv` at r = 0.9905, exploding from 7.34 bps in flat-curve months to 32.95 bps in "
                "steep-curve months. Linking `b3_btc_securities_lending_2023_2026.tsv` by canonical ticker and month raises fill-level "
                "R-squared from 0.147 to 0.915, collapses residual standard deviation from 23.01 bps to 7.29 bps, eliminates the slope "
                f"heteroscedasticity (r = 0.148), and cuts 2026 out-of-sample high-slope directional markout RMSE by {dr['s2_rmse_ratio']:.1f} "
                f"times from {dr['s2_rmse_main_bps']:.2f} bps to {dr['s2_rmse_3way_bps']:.2f} bps."
            ),
            "",
            (
                "**Why it takes reasoning.** Standard diagnostics and one-step repairs fail because the true interaction is zero-marginal "
                f"across every one-way and two-way projection and stocks rotate positioning mid-sample (2023 vs 2026 correlation {dr['s2_btc_corr_23_26']:.3f}). "
                "Unconditional ticker ANOVA vanishes (F = 0.948, variance component negative), and 52 to 53 of the 160 planned basket "
                "tickers at BRL 250M and BRL 400M have zero historical fills in 2026 (120 to 124 have two or fewer), ruling out per-ticker "
                "fill regressions. Even after linking `b3_btc_securities_lending_2023_2026.tsv`, fitting all two-way interactions files "
                f"{sc['s2_two_way_250M']:.1f} bps/yr at BRL 250M, a 300-tree depth-6 GBDT on raw margin long, short, and pool shares is "
                f"defeated by the 300-fold float-scale dispersion across 500 equities and files {sc['s2_gbdt_250M']:.1f} bps/yr at BRL 250M "
                f"and {sc['s2_gbdt_400M']:.1f} bps/yr at BRL 400M, and averaging BTC imbalance across all four years instead of using "
                f"stationary FY 2026 balances files {sc['s2_4yr_250M']:.1f} bps/yr at BRL 250M and cuts the ceiling to BRL 200M. Resolving "
                "the step requires standardizing PUMA units and 12 ticker migrations, constructing the scale-free margin imbalance ratio "
                "`(L - S)/(L + S)`, estimating the three-way parity product `m * order_side * slope`, and scoring each tier's 160-ticker "
                "basket on stationary FY 2026 BTC balances at the -110.0 bps forward slope and 22.0% forward volatility benchmark."
            ),
            "",
            "### Independent step 3: Projected CY 2027 intraday unfilled-order opportunity drag across capacity tiers",
            "",
            (
                "**Where it fails.** Response 1 missed this step completely, filing 8.88 bps/yr at BRL 300M and 5.47 bps/yr at "
                f"BRL 400M against the golden figures of {gb['S3_Unfill_300M']['golden']:.1f} bps/yr "
                f"(band {gb['S3_Unfill_300M']['lo']:.1f} to {gb['S3_Unfill_300M']['hi']:.1f} bps/yr) and "
                f"{gb['S3_Unfill_400M']['golden']:.1f} bps/yr "
                f"(band {gb['S3_Unfill_400M']['lo']:.1f} to {gb['S3_Unfill_400M']['hi']:.1f} bps/yr), understating unfilled-order drag "
                "by -97.3% and -98.8%. Although Response 1 cleaned `b3_intraday_resting_book_2022_2026.csv` properly and verified the exact "
                f"250-session, {d['turnover_mult']:.1f}x gross turnover identity across all seven tiers, it modeled each wave bar independently: "
                f"{q_s3_mod} Without state memory across consecutive bars, Response 1 predicted lower drag for 7 consecutive bars than for "
                f"5 consecutive bars or 3 dispersed bars: {q_s3_nonm} It consequently concluded that {q_s3_concl}"
            ),
            "",
            (
                "**Why it's fair.** All evidence sits directly inside `b3_intraday_resting_book_2022_2026.csv` across "
                f"{cnt['n_book_regular_rows']} regular 8-bar records ({cnt['n_regular_days']} B3 sessions) and `Intraday_Wave_Schedules_2027` "
                "in `pinheiros_2027_capacity_plan.xlsx`, both of which Response 1 loaded and cleaned. Inspecting which sessions produce the "
                "209 historical unfilled waves immediately exposes the state-depletion mechanism: 208 of the 209 unfilled bars (99.5%) "
                "occur on four-wave side-sessions (169 on consecutive four-bar bursts and 39 on four-bar gap schedules), versus zero on "
                "1269 three-bar dispersed side-sessions and one on 781 two-bar side-sessions. Historical unfill rates appear highest at "
                "bar 5 (5.92% vs 0.00% at bar 1) strictly because four-bar bursts reach their depleted late bars in the middle of the day, "
                "not because bar 5 has intrinsically thinner liquidity. Tested out of sample on 2026 four-bar side-sessions "
                f"(n = {dr['s3_n_burst_2026_side_sessions']}, trained on 2022 to 2025), Response 1's bar-independent Logistic and Gamma model "
                f"produces 13.41 times worse daily cost RMSE than the resting-book reservoir replay (0.002588 vs {dr['s3_rmse_res_brl_m']:.5f} BRL M/day) "
                "and underpredicts mean daily burst cost by 4.1 times."
            ),
            "",
            (
                "**Why it takes reasoning.** Because historical schedules never exceed four active bars while the CY 2027 schedules at "
                "BRL 300M, BRL 350M, and BRL 400M run five, six, and seven consecutive waves, reduced-form and shallow sequential estimators "
                "cannot extrapolate the depletion cliff. Integrating Response 1's bar-independent model over the historical lit-volume "
                f"distribution still files only 12.46 bps/yr at BRL 300M and 7.41 bps/yr at BRL 400M; marginal per-bar averages file "
                f"{sc['s3_marginal_300M']:.1f} bps/yr at BRL 300M; and a per-side 1-lag GBDT files {sc['s3_gbdt_1lag_300M']:.1f} bps/yr at "
                f"BRL 300M and {sc['s3_gbdt_1lag_400M']:.1f} bps/yr at BRL 400M ({dr['s3_rmse_ratio']:.1f} times worse 2026 burst RMSE than "
                "the reservoir). Even fitting the reservoir recursion correctly and pricing unfilled volume at per-side active-bar mean drift "
                f"misses the convex excess-demand drift amplification and files only {sc['s3_mean_drift_300M']:.1f} bps/yr at BRL 300M, still "
                "flipping the ceiling to BRL 300M. Accurate sizing requires fitting the daily-reset resting-book depth and replenishment "
                "recursion separately for BUY and SELL books, estimating convex excess-demand drift on unfilled volume divided by lit volume, "
                f"and replaying each tier's planned CY 2027 8-bar schedule across all {cnt['n_regular_days']} empirical daily volume and volatility paths."
            ),
            "",
            (
                "**Steps made.** Response 1 made none of the three independent hard steps (0 of 3: missed Independent steps 1, 2, and 3) "
                f"and missed the final capacity ceiling recommendation ({q_rec_r1} vs golden BRL 250M), completing only baseline archive "
                "hygiene and policy-parameter conformance."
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
