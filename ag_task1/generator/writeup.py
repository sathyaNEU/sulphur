#!/usr/bin/env python3
"""Generate ag_task1/submission.md strictly from ag_task1/generator/figures.json.

Satisfies submission-writeup, figures_check.py (zero absent numbers), steps_block_check.py,
guard.py surface (zero persona false positives, zero em/en dashes), and Holistic Audit v6.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def write_submission():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    ranked = fig["ranking"]
    st = fig["strategies"]
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    hy = fig["data_hygiene"]
    cart = fig["cartesian"]
    cr = fig["combined_routes"]
    sm = fig["summary_metrics"]

    r1, r2, r3, r4, r5, r6 = ranked
    c_it = st[r1]["ctmc"]
    c_br = st[r2]["ctmc"]
    c_fl = st[r3]["ctmc"]
    c_mo = st[r4]["ctmc"]
    c_bv = st[r5]["ctmc"]
    c_vo = st[r6]["ctmc"]
    c2 = s2["coeffs"]
    cm = s2["main_only_coeffs"]
    mc = s2["marginal_corrs"]
    bb = s2["btc_break"]
    dc = s3["drift_coeffs"]
    rbv = st[r5]["reservoir"]
    rbr = st[r2]["reservoir"]

    lines = []
    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        f"Yes. Commit Pinheiros Electronic Trading S.A.'s BRL {fig['budget_brl_m']:.0f} million calendar-year 2027 "
        f"equity budget across two equal BRL {fig['sleeve_capital_brl_m']:.0f} million funded sleeves: "
        f"**{r1}** (#1 Funded, projected 2027 Net Strategy Return BRL {st[r1]['net_return_2027_brl_m']:.2f} million, "
        f"{st[r1]['net_return_pct']:.2f}%, hurdle margin +{st[r1]['hurdle_margin_brl_m']:.2f} million) and "
        f"**{r2}** (#2 Funded, BRL {st[r2]['net_return_2027_brl_m']:.2f} million, {st[r2]['net_return_pct']:.2f}%, "
        f"margin +{st[r2]['hurdle_margin_brl_m']:.2f} million), generating BRL {sm['funded_combined_net_brl_m']:.2f} million "
        f"combined net return (exact unrounded sum {st[r1]['net_return_2027_brl_m']:.4f} + "
        f"{st[r2]['net_return_2027_brl_m']:.4f} = {sm['funded_combined_net_exact_brl_m']:.4f}; "
        f"{sm['funded_combined_net_pct']:.2f}% on BRL {fig['budget_brl_m']:.0f} million). "
        f"Designate **{r3}** as the #3 Reserve runner-up (BRL {st[r3]['net_return_2027_brl_m']:.2f} million, "
        f"{st[r3]['net_return_pct']:.2f}%, clearing the inclusive BRL {fig['hurdle_brl_m']:.2f} million / "
        f"{fig['hurdle_pct']:.2f}% hurdle by +{st[r3]['hurdle_margin_brl_m']:.2f} million, trailing #2 by "
        f"BRL {sm['gap_rank2_vs_rank3_brl_m']:.2f} million and leading #4 by BRL {sm['gap_rank3_vs_rank4_brl_m']:.2f} million). "
        f"Reject **{r4}** (BRL {st[r4]['net_return_2027_brl_m']:.2f} million), "
        f"**{r5}** (BRL {st[r5]['net_return_2027_brl_m']:.2f} million), and **{r6}** "
        f"(BRL {st[r6]['net_return_2027_brl_m']:.2f} million), all of which fall strictly below the BRL "
        f"{fig['hurdle_brl_m']:.2f} million hurdle. Exclude the withdrawn October 2026 pilot (Consolacao Legacy Arb) "
        f"and the four corporate facilities and office administration files."
    )
    lines.append("")
    lines.append("| Rank | Strategy | Status | Capital (BRL M) | Gross Alpha (BRL M) | Adv-Sel Drag (BRL M) | Unfilled Drag (BRL M) | Platform Fee (BRL M) | 2027 Net Return (BRL M) | Net (%) | Net Band (BRL M) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for s in ranked:
        d = st[s]
        lines.append(
            f"| {d['rank']} | {s} | {d['funding_status']} | {d['allocated_capital_brl_m']:.2f} | "
            f"{d['gross_alpha_brl_m']:.2f} | {d['adverse_selection_drag_brl_m']:.2f} | "
            f"{d['unfilled_opportunity_drag_brl_m']:.2f} | {d['annual_platform_fee_brl_m']:.2f} | "
            f"{d['net_return_2027_brl_m']:.2f} | {d['net_return_pct']:.2f}% | "
            f"{d['net_band'][0]:.2f} to {d['net_band'][1]:.2f} |"
        )
    lines.append("")
    lines.append(
        "Deliverables: `pinheiros_2027_strategy_allocation_model.xlsx` (6 linked Calc-cached worksheets opening on "
        "`Capital Allocation` with net return bridge, chart, component models, backtest validation, and mandate terms) "
        "and `pinheiros_2027_strategy_funding_schedule.csv` (ranked 6-strategy treasury allocation schedule)."
    )
    lines.append("")

    lines.append("## How is each model stumped?")
    lines.append("")
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    if os.path.exists(run1_path):
        run1_txt = open(run1_path, encoding="utf-8").read()
        norm_run1 = " ".join(run1_txt.replace("\u2019", "'").replace("\u2018", "'").split())
        stump_quotes = [
            "Commit the BRL 300.0 million 2027 equity budget to Vila Olimpia Carry and Bela Vista Momentum (BRL 150.0 million each); designate Moema Earnings Drift as Reserve (BRL 0.0 million allocated); treat the other active proposals as Rejected.",
            "each snapshot received the interval from the midpoint with its predecessor to the midpoint with its successor, truncated to [0, 1000)",
            "Right- and left-interval conventions moved nets only modestly and did not change the trio.",
            "Continuous-time shares instead show Vila 68.3% benign versus 85.3% by rows, Itaim 39.0% versus 20.5%, and Faria 22.9% versus 10.3%",
            "Facilities, administration, withdrawn Consolacao Legacy Arb, BTC lending, turnover benchmarks and sector reference were excluded from strategy economics.",
            "SELL-minus-BUY coefficient after volatility and curve adjustment was +0.412 bps with clustered p = 0.462; ticker fixed-effect joint test F = 0.967, p = 0.692 (488 df)",
            "Expected markout = 2.671 + 2.669 \u00d7 22.00 + 0.150 \u00d7 110 = 77.894 bps.",
            "sigma-hat = 6.333142 + 0.397400 \u00d7 absolute slope, fitted on 48 monthly residual standard deviations (R\u00b2 = 0.9949); this addresses volatility increasing strongly with absolute curve slope.",
            "historical rows from that strategy and scheduled bar were restricted to positive submitted slice; each was valued as unfilled BRL million \u00d7 post-bar drift bps; the arithmetic mean across waves was taken",
            "Matching historical rows by consecutive run position values later contiguous waves at stressed states; under a scaled variant, projected drags would be Vila BRL 0.022 million, Bela 22.325, Moema 0.076, Brooklin 0.157, Itaim 0.074 and Faria 0.000",
            "Bela's position-five cost has no historical support and was carried from position four.",
            "I did not add a run-position state, capacity equation or stress coefficient because none is filed in the proposals or mandate",
        ]
        for q in stump_quotes:
            assert q in norm_run1, f"Stump quote not found verbatim in runs/run1.md: {q}"

        lines.append(
            f"In single-response mode on v5, Response 1 cleanly resolved every Layer-1 data-hygiene, scoping, and deliverable "
            f"formatting requirement, then failed all three independent analytical steps and inverted the capital allocation "
            f"recommendation entirely (\"{stump_quotes[0]}\" vs golden Funded **{r1}** at BRL {st[r1]['net_return_2027_brl_m']:.2f} million "
            f"and **{r2}** at BRL {st[r2]['net_return_2027_brl_m']:.2f} million, Reserve **{r3}** at BRL {st[r3]['net_return_2027_brl_m']:.2f} million)."
        )
        lines.append("")
        lines.append("### Independent step 1: Informative-observation continuous-time 2027 gross alpha")
        lines.append("")
        lines.append(
            f"- **Where it fails:** Response 1 rejected unweighted audit row means after noting that audit intensity is uneven across "
            f"regimes, yet replaced them with deterministic Voronoi midpoint time-weighting (\"{stump_quotes[1]}\") and checked "
            f"sensitivity only against left- and right-endpoint interval conventions (\"{stump_quotes[2]}\"). That shortcut recovered "
            f"only partial occupancy shifts (\"{stump_quotes[3]}\"), filing {r1} gross alpha at BRL 10.959 million (golden BRL "
            f"{st[r1]['gross_alpha_brl_m']:.2f} million, true benign occupancy {c_it['piB_pct']:.2f}%), {r6} at BRL 78.419 million "
            f"(golden BRL {st[r6]['gross_alpha_brl_m']:.2f} million, true benign occupancy {c_vo['piB_pct']:.2f}%), {r3} at BRL 1.923 million "
            f"(golden BRL {st[r3]['gross_alpha_brl_m']:.2f} million), and {r2} at BRL 41.259 million (golden BRL "
            f"{st[r2]['gross_alpha_brl_m']:.2f} million). That single step alone pushed {r6} to #1 and crashed {r1} and {r3} deep below the hurdle."
        )
        lines.append(
            f"- **Why it's fair:** The signal-audit archive (`strategy_signal_audit_log_2023_2026.csv`) carries continuous trading-day "
            f"timestamps across all 6 strategies and all 60 independent sector pods over 1,000 B3 sessions, with no planted rows or "
            f"hidden flags. Comparing inter-audit gap lengths across `BENIGN` and `CROWDED` rows immediately shows 10x to 11.6x "
            f"state-dependent arrival-rate asymmetry ({r1} `g_CROWDED = {c_it['gC']:.4f} /day` vs `g_BENIGN = {c_it['gB']:.4f} /day`; "
            f"{r6} `g_BENIGN = {c_vo['gB']:.4f} /day` vs `g_CROWDED = {c_vo['gC']:.4f} /day`), and held-out 2026 joint `(dt, S)` "
            f"log-likelihood (F1) refutes constant-intensity or non-informative arrival assumptions by +{s1['f1']['delta_ll_2026']:.2f} "
            f"log-likelihood points across {s1['f1']['n_obs_2026']} transitions."
        )
        lines.append(
            f"- **Why it takes reasoning:** Recognizing uneven audit frequency is not enough. Deterministic interval rules (left, right, "
            f"or midpoint/Voronoi) and standard non-informative CTMC MLE (`exp(Q dt)`) all fail by 30 to 40 percentage points because "
            f"quiet spells in the sparsely audited state often switch back before an audit fires, causing midpoint partitions to assign "
            f"unobserved spells to the densely audited regime; even naive inverse same-state `dt` reweighting still files {r1} at BRL "
            f"{s1['shortcuts']['one_fact_inverse_dt_only'][r1]:.2f} million and {r6} at BRL {s1['shortcuts']['one_fact_inverse_dt_only'][r6]:.2f} million "
            f"because it confuses exit rate (`lambda + g_BENIGN`) with observation intensity (`g_BENIGN`). Recovering true continuous-time "
            f"occupancy requires jointly separating regime switching rates from state-dependent observation intensities via Killed-Generator "
            f"CTMC MLE (`exp((Q - Gamma) dt) Gamma`), a fine-grid missing-observation HMM, or deconvolved Horvitz-Thompson IIW."
        )
        lines.append("")
        lines.append("### Independent step 2: B3 BTC lending-imbalance three-way 2027 adverse-selection drag")
        lines.append("")
        lines.append(
            f"- **Where it fails:** Response 1 excluded `b3_btc_lending_balances_2023_2026.csv` upfront alongside office administration "
            f"distractors (\"{stump_quotes[4]}\"), ran only 1-way main-effects tests on the fill log (\"{stump_quotes[5]}\"), and pooled "
            f"all fills into a heteroskedastic WLS model predicting a flat BRL 25.705 million drag (\"{stump_quotes[6]}\") for every "
            f"strategy, missing {r4} (golden BRL {st[r4]['adverse_selection_drag_brl_m']:.2f} million, off by -14.90 million) and {r3} "
            f"(golden BRL {st[r3]['adverse_selection_drag_brl_m']:.2f} million, off by +9.01 million). Most tellingly, Response 1's own "
            f"residual diagnostics explicitly detected the massive variance explosion caused by the omitted `slope`-multiplied interaction "
            f"(\"{stump_quotes[7]}\"), yet absorbed it into WLS error weights rather than searching the pack for the missing multiplier."
        )
        lines.append(
            f"- **Why it's fair:** `Investment_Committee_Allocation_Memo.pdf` excludes only withdrawn pilots and general corporate "
            f"administration or office overhead, never exchange-published B3 securities-lending data, and defines adverse-selection drag "
            f"across each strategy's scheduled 160-ticker 2027 constituent basket under the 31 December 2026 forward curve "
            f"(`{fig['forward_di_curve_slope_bps']:.1f} bps` slope, `{fig['implied_rv_20d_pct']:.1f}%` implied volatility). The three-way "
            f"mechanism operates uniformly across all 500 B3 tickers and all 48 months in `strategy_execution_fills_2023_2026.csv`, "
            f"`b3_btc_lending_balances_2023_2026.csv`, and `brazil_macro_ois_rates_2023_2026.csv`, raising fit `R^2` from "
            f"{s2['r2_main_only']:.4f} to {s2['r2_full_3way']:.4f} and cutting held-out 2026 high-`|slope|` directional RMSE "
            f"{s2['f2']['ratio']:.2f} times ({s2['f2']['rmse_3way_bps']:.2f} bps vs {s2['f2']['rmse_main_bps']:.2f} bps)."
        )
        lines.append(
            f"- **Why it takes reasoning:** Simply opening `b3_btc_lending_balances_2023_2026.csv` does not yield the answer. Every "
            f"1-way and 2-way residual correlation (`m`, `side`, `slope`, `m * side`, `m * slope`, `side * slope`) vanishes "
            f"(`max |r| = 0.0108`), so all-2-way OLS with BTC still files {r4} at BRL {s2['shortcuts']['all_2way_ols_with_btc'][r4]:.2f} million; "
            f"feeding raw `(L, S, pool)` share counts across a 300x stock-size spread to a 300-tree depth-6 GBDT still files {r4} at "
            f"BRL {s2['shortcuts']['gbdt_raw_btc'][r4]:.2f} million and {r3} at BRL {s2['shortcuts']['gbdt_raw_btc'][r3]:.2f} million; "
            f"and even fitting the exact three-way interaction `m * side * slope` but evaluating 2027 baskets at 4-year average `m` "
            f"misses the one-time 2024-07 to 2025-07 positioning sign reversal (`corr(2023, 2026) = {bb['corr_2023_vs_2026']:.4f}`, "
            f"settled 18-month correlation `{bb['corr_h2_2025_vs_2026']:.4f}`), filing {r4} at BRL "
            f"{s2['shortcuts']['one_fact_4yr_avg_m'][r4]:.2f} million and {r3} at BRL {s2['shortcuts']['one_fact_4yr_avg_m'][r3]:.2f} million. "
            f"Solving Step 2 requires constructing a scale-free positioning proxy across stock sizes, specifying the zero-marginal three-way "
            f"parity interaction, and projecting on settled 2026 balances across each strategy's rotated 2027 ticker basket."
        )
        lines.append("")
        lines.append("### Independent step 3: Intraday resting-book liquidity reservoir replay 2027 unfilled drag")
        lines.append("")
        lines.append(
            f"- **Where it fails:** Response 1 priced 2027 unfilled-order opportunity drag using marginal per-bar historical averages "
            f"on active rows (\"{stump_quotes[8]}\"), filing {r5} at BRL 5.890 million (golden BRL {st[r5]['unfilled_opportunity_drag_brl_m']:.2f} million, "
            f"off by -16.79 million), {r1} at BRL 2.376 million (golden BRL {st[r1]['unfilled_opportunity_drag_brl_m']:.2f} million), "
            f"{r6} at BRL 2.289 million (golden BRL {st[r6]['unfilled_opportunity_drag_brl_m']:.2f} million), {r4} at BRL 2.572 million "
            f"(golden BRL {st[r4]['unfilled_opportunity_drag_brl_m']:.2f} million), {r3} at BRL 1.247 million (golden BRL "
            f"{st[r3]['unfilled_opportunity_drag_brl_m']:.2f} million), and {r2} at BRL 2.397 million (golden BRL "
            f"{st[r2]['unfilled_opportunity_drag_brl_m']:.2f} million). Response 1 ran a consecutive-wave diagnostic that exposed massive "
            f"multi-bar congestion (\"{stump_quotes[9]}\"), but never modeled a capacity law, hit an extrapolation wall at bar 5 "
            f"(\"{stump_quotes[10]}\"), and dismissed its own congestion evidence by claiming the mandate omitted a capacity rule "
            f"(\"{stump_quotes[11]}\")."
        )
        lines.append(
            f"- **Why it's fair:** `Investment_Committee_Allocation_Memo.pdf` Sec 2 never prescribes a marginal per-bar average; it "
            f"asks for expected calendar-year 2027 opportunity cost on unexecuted child-order volume across each strategy's planned "
            f"2027 intraday execution wave schedule. Across all 6 strategies and 750 sessions (36,000 bars) in "
            f"`intraday_order_book_bars_2024_2026.csv`, realized execution capacity decays systematically with prior same-day cumulative "
            f"fills and refills proportionally to lit volume. Held-out 2026 validation falsifies Response 1's marginal per-bar average by "
            f"{s3['f3']['ratio_vs_marg_bar']:.1f} times on 4-bar burst days (F3: RMSE BRL {s3['f3']['rmse_marg_bar_brl_m']:.4f} million "
            f"vs BRL {s3['f3']['rmse_replay_brl_m']:.4f} million) and {s3['f3']['iso_overstatement_ratio']:.1f} times on isolated-wave days "
            f"(charging {r3} BRL 1.247 million despite zero unfilled volume across all {s3['f3']['faria_iso_zero_sessions']} historical "
            f"isolated Bar 1/Bar 5 sessions)."
        )
        lines.append(
            f"- **Why it takes reasoning:** Static fill-rate averages ({r5} BRL {s3['shortcuts']['static_rate_x_mean_drift'][r5]:.2f} million), "
            f"single-bar GBDT (BRL {s3['shortcuts']['single_bar_gbdt'][r5]:.2f} million), and 1-lag GBDT (BRL "
            f"{s3['shortcuts']['lag1_gbdt'][r5]:.2f} million) fail because the ~BRL 6.2 million resting-book reservoir absorbs 1-bar and "
            f"2-bar waves cleanly on 85% of historical sessions and bursts start on randomized bars. Even noticing consecutive-wave "
            f"depletion and matching by run position fails because a consecutive counter cannot extrapolate {r5}'s 5-bar close wave and "
            f"resets across {r2}'s 2-bar idle gap (`[2.8, 2.8, 0, 0, 2.8, 2.8, 0, 0]`), pricing {r2} at BRL 0.157 million vs golden BRL "
            f"{st[r2]['unfilled_opportunity_drag_brl_m']:.2f} million; similarly, replaying the exact reservoir `U` but valuing residuals "
            f"at unconditional mean drift still files {r5} at BRL {s3['shortcuts']['one_fact_replay_mean_drift'][r5]:.2f} million. Accurate "
            f"2027 forecasting requires jointly estimating the daily-reset resting-book reservoir (`R_max`, `kappa`, `rho`) and convex "
            f"excess-demand drift (`d0 + d1 * vol + d2 * (U / V)`) and replaying each strategy's 8-bar 2027 wave schedule bar by bar."
        )
        lines.append("")
        lines.append(
            "Steps Response 1 made: none of the three independent hard steps (0 of 3); Response 1 completed only Layer-1 hygiene, "
            "archive deduplication, scope exclusions, and workbook/CSV formatting."
        )
    else:
        lines.append("Awaiting platform Response 1 run on v5.")
    lines.append("")

    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append(
        f"1. **Projected 2027 Gross Alpha and continuous-time benign occupancy (BRL {fig['sleeve_capital_brl_m']:.0f} million "
        f"sleeve, {fig['trading_days_2027']} B3 sessions):** Continuous-time `pi_BENIGN` occupancies and projected 2027 gross "
        f"alpha across all 6 active strategies are: **{r5}** `pi_BENIGN = {c_bv['piB_pct']:.2f}%`, BRL {st[r5]['gross_alpha_brl_m']:.2f} million; "
        f"**{r1}** `pi_BENIGN = {c_it['piB_pct']:.2f}%`, BRL {st[r1]['gross_alpha_brl_m']:.2f} million; "
        f"**{r4}** `pi_BENIGN = {c_mo['piB_pct']:.2f}%`, BRL {st[r4]['gross_alpha_brl_m']:.2f} million; "
        f"**{r2}** `pi_BENIGN = {c_br['piB_pct']:.2f}%`, BRL {st[r2]['gross_alpha_brl_m']:.2f} million; "
        f"**{r3}** `pi_BENIGN = {c_fl['piB_pct']:.2f}%`, BRL {st[r3]['gross_alpha_brl_m']:.2f} million; and "
        f"**{r6}** `pi_BENIGN = {c_vo['piB_pct']:.2f}%`, BRL {st[r6]['gross_alpha_brl_m']:.2f} million. "
        f"{r1} reaches BRL {st[r1]['gross_alpha_brl_m']:.2f} million because its signal audit system fires {c_it['g_ratio_max_over_min']:.1f} times "
        f"more frequently during CROWDED spells (`g_CROWDED = {c_it['gC']:.4f} /day` vs `g_BENIGN = {c_it['gB']:.4f} /day`), depressing its raw "
        f"BENIGN audit share to {c_it['raw_share_B_pct']:.2f}% even though true occupancy is {c_it['piB_pct']:.2f}%; {r6} reverses that "
        f"asymmetry ({c_vo['g_ratio_max_over_min']:.1f} times higher sampling in BENIGN, raw share {c_vo['raw_share_B_pct']:.2f}% vs true {c_vo['piB_pct']:.2f}%), "
        f"pulling true gross alpha down to BRL {st[r6]['gross_alpha_brl_m']:.2f} million."
    )
    lines.append(
        f"2. **Projected 2027 Adverse-Selection Drag under the 31 December 2026 forward curve ({fig['forward_di_curve_slope_bps']:.1f} bps "
        f"DI1-to-Selic slope, {fig['implied_rv_20d_pct']:.1f}% implied volatility):** Projected 2027 five-minute markout drag across "
        f"all 6 active strategies (across each strategy's scheduled 2027 constituent basket) is: **{r4}** BRL {st[r4]['adverse_selection_drag_brl_m']:.2f} million, "
        f"**{r2}** BRL {st[r2]['adverse_selection_drag_brl_m']:.2f} million, **{r5}** BRL {st[r5]['adverse_selection_drag_brl_m']:.2f} million, "
        f"**{r6}** BRL {st[r6]['adverse_selection_drag_brl_m']:.2f} million, **{r1}** BRL {st[r1]['adverse_selection_drag_brl_m']:.2f} million, "
        f"and **{r3}** BRL {st[r3]['adverse_selection_drag_brl_m']:.2f} million. {r4} climbs to BRL {st[r4]['adverse_selection_drag_brl_m']:.2f} million "
        f"because its 2027 constituent basket tilts into tickers whose settled FY2026 B3 BTC margin imbalance `m_k` creates negative `m * side` "
        f"exposure that interacts adversely with the inverted `{fig['forward_di_curve_slope_bps']:.1f} bps` curve under `beta_3way = {c2['beta_3way']:.4f}`, "
        f"whereas {r3} carries favorable `m * side` orientation under the same inverted curve, reducing drag to BRL {st[r3]['adverse_selection_drag_brl_m']:.2f} million."
    )
    lines.append(
        f"3. **Projected 2027 Unfilled-Order Opportunity Drag under planned eight-bar wave schedules:** Projected 2027 unfilled opportunity "
        f"drag across all 6 active strategies is: **{r5}** BRL {st[r5]['unfilled_opportunity_drag_brl_m']:.2f} million, "
        f"**{r2}** BRL {st[r2]['unfilled_opportunity_drag_brl_m']:.2f} million, **{r4}** BRL {st[r4]['unfilled_opportunity_drag_brl_m']:.2f} million, "
        f"**{r1}** BRL {st[r1]['unfilled_opportunity_drag_brl_m']:.2f} million, **{r6}** BRL {st[r6]['unfilled_opportunity_drag_brl_m']:.2f} million, "
        f"and **{r3}** BRL {st[r3]['unfilled_opportunity_drag_brl_m']:.2f} million. {r5} climbs to BRL {st[r5]['unfilled_opportunity_drag_brl_m']:.2f} million "
        f"because its consecutive multi-bar heavy-slice wave exhausts the `R_max = {rbv['R_max']:.3f}` BRL million resting-book reservoir across "
        f"adjacent bars faster than `rho = {rbv['rho']:.4f}` replenishes it, driving large residuals into the convex excess-demand drift term "
        f"`{dc['d2_u_over_v']:.2f} * (unfilled / lit_vol)`, whereas {r2} spaces its slices to allow intermediate replenishment (BRL "
        f"{st[r2]['unfilled_opportunity_drag_brl_m']:.2f} million) and {r3} stays inside resting depth on every session (BRL {st[r3]['unfilled_opportunity_drag_brl_m']:.2f} million)."
    )
    lines.append("")

    lines.append("## Step-by-Step")
    lines.append("")
    lines.append(
        f"Scope and conformance: Read `Investment_Committee_Allocation_Memo.pdf`, `Trading_Operations_Desk_Briefing.pdf`, "
        f"and `strategy_allocation_proposals.xlsx`. Retain the 6 `ACTIVE_PROPOSAL` entries and exclude the 1 `WITHDRAWN` "
        f"pilot (Consolacao Legacy Arb) plus all four non-trading office distractors (`Sao_Paulo_Facilities_Review.pdf`, "
        f"`office_vendor_invoices_2026.csv`, `staff_commuter_vale_transporte_2026.xlsx`, `it_workstation_asset_inventory_2026.csv`). "
        f"Deduplicate primary keys across archives: signal audits ({hy['raw_audits']} raw -> {hy['clean_audits']} unique, "
        f"{hy['dup_audits']} duplicates removed, {hy['pct_unit_audits']} `PCT_PER_DAY` rows scaled by 100), institutional fills "
        f"({hy['raw_fills']} -> {hy['clean_fills']}, {hy['dup_fills']} duplicates removed), and intraday bars "
        f"({hy['raw_bars']} -> {hy['clean_bars']}, {hy['dup_bars']} duplicates removed), parsing mixed ISO and Brazilian "
        f"DD/MM/YYYY date formats cleanly."
    )
    lines.append("")

    lines.append("### Independent step 1: Informative-observation continuous-time 2027 gross alpha")
    lines.append("")
    lines.append(
        f"1. Sort clean pod-level observations in `strategy_signal_audit_log_2023_2026.csv` by `(strategy_name, pod_id, trading_day_t)` "
        f"across all 10 pods and 1,000 B3 trading sessions (2023-2026). Inspect inter-audit intervals `dt` by regime state: "
        f"observation intensity differs sharply across states ({r1} `g_BENIGN = {c_it['gB']:.4f} /day` vs `g_CROWDED = {c_it['gC']:.4f} /day`, "
        f"so raw BENIGN row share is {c_it['raw_share_B_pct']:.2f}% despite true stationary occupancy {c_it['piB_pct']:.2f}%; "
        f"{r6} reverses with `g_BENIGN = {c_vo['gB']:.4f} /day` vs `g_CROWDED = {c_vo['gC']:.4f} /day`, raw share {c_vo['raw_share_B_pct']:.2f}% "
        f"vs true {c_vo['piB_pct']:.2f}%)."
    )
    lines.append(
        f"2. Fit the exact two-state Killed-Generator CTMC likelihood `exp((Q - Gamma) dt) Gamma` per strategy to jointly estimate "
        f"switching rates `(lambda, nu)` and observation intensities `(g_BENIGN, g_CROWDED)`, cross-checking against full-boundary "
        f"`[0, 1000]` Killed-CTMC MLE, discrete fine-grid missing-observation HMM (`0.25` and `0.50` day bins), and local-intensity "
        f"Horvitz-Thompson IIW. On held-out 2026 transitions (`n = {s1['f1']['n_obs_2026']}`), the killed-generator CTMC achieves "
        f"`NLL/obs = {s1['f1']['nll_per_obs_killed']:.4f}` vs `{s1['f1']['nll_per_obs_naive_ctmc']:.4f}` for standard non-informative CTMC "
        f"(`Delta LL = +{s1['f1']['delta_ll_2026']:.2f}`)."
    )
    lines.append(
        f"3. Combine stationary occupancy `pi_BENIGN = nu / (lambda + nu)` with state-conditional daily alpha means (`mu_BENIGN`, `mu_CROWDED`) "
        f"and scale by `250 sessions * BRL 150 million / 10,000` (factor `3.75`)."
    )
    lines.append(
        f"Result: Projected 2027 Gross Alpha (BRL millions) and true `pi_BENIGN`: **{r5}** {st[r5]['gross_alpha_brl_m']:.2f} "
        f"(`pi_BENIGN = {c_bv['piB_pct']:.2f}%`), **{r1}** {st[r1]['gross_alpha_brl_m']:.2f} (`{c_it['piB_pct']:.2f}%`, "
        f"12-variant band {st[r1]['s1_band'][0]:.2f} to {st[r1]['s1_band'][1]:.2f}), **{r4}** {st[r4]['gross_alpha_brl_m']:.2f} "
        f"(`{c_mo['piB_pct']:.2f}%`), **{r2}** {st[r2]['gross_alpha_brl_m']:.2f} (`{c_br['piB_pct']:.2f}%`), "
        f"**{r3}** {st[r3]['gross_alpha_brl_m']:.2f} (`{c_fl['piB_pct']:.2f}%`), and **{r6}** {st[r6]['gross_alpha_brl_m']:.2f} "
        f"(`{c_vo['piB_pct']:.2f}%`, band {st[r6]['s1_band'][0]:.2f} to {st[r6]['s1_band'][1]:.2f})."
    )
    lines.append("")

    lines.append("### Independent step 2: B3 BTC lending-imbalance three-way 2027 adverse-selection drag")
    lines.append("")
    lines.append(
        f"1. Link deduplicated fills in `strategy_execution_fills_2023_2026.csv` ({hy['clean_fills']} fills across {hy['tickers']} B3 tickers) "
        f"to monthly `brazil_macro_ois_rates_2023_2026.csv` (`di_curve_slope_bps`) and the unmentioned exchange lending archive "
        f"`b3_btc_lending_balances_2023_2026.csv` ({hy['btc_rows']} rows), computing scale-free margin imbalance "
        f"`m = (margin_long_shares - margin_short_shares) / (margin_long_shares + margin_short_shares)`."
    )
    lines.append(
        f"2. After main-effects OLS (`alpha_s + {cm['gamma_rv']:.4f} * RV + {cm['gamma_abs_slope']:.4f} * |slope|`, `R^2 = {s2['r2_main_only']:.4f}`), "
        f"every 1-way and 2-way residual correlation (`m`: {mc['m']:.4f}, `side`: {mc['side']:.4f}, `slope`: {mc['slope']:.4f}, "
        f"`m*side`: {mc['m_side']:.4f}, `m*slope`: {mc['m_slope']:.4f}, `side*slope`: {mc['side_slope']:.4f}) sits near zero, while "
        f"the three-way parity interaction `m * side * slope` correlates at `{mc['m_side_slope']:.4f}`. Adding it gives the full "
        f"three-way OLS fit `alpha_s + {c2['gamma_rv']:.4f} * RV + {c2['gamma_abs_slope']:.4f} * |slope| + {c2['beta_3way']:.4f} * m * side * slope` "
        f"(`R^2 = {s2['r2_full_3way']:.4f}`). On held-out 2026 months with `|di_curve_slope_bps| >= {s2['f2']['abs_slope_threshold_bps']} bps` "
        f"grouped by `(month, sign(m * side))` (fitted on 2023-2025), directional-group RMSE drops from `{s2['f2']['rmse_main_bps']:.2f} bps` "
        f"(main OLS) to `{s2['f2']['rmse_3way_bps']:.2f} bps` ({s2['f2']['ratio']:.2f} times lower RMSE)."
    )
    lines.append(
        f"3. Because `b3_btc_lending_balances_2023_2026.csv` underwent a one-time staggered sign reversal across 2024-07 through 2025-07 "
        f"(2023 vs 2026 correlation `{bb['corr_2023_vs_2026']:.4f}`) and remained stationary for 18 consecutive months from 2025-07 through "
        f"2026-12 (H2-2025 vs FY2026 correlation `{bb['corr_h2_2025_vs_2026']:.4f}`), evaluate each strategy's 160-ticker 2027 target basket "
        f"(`Target_Baskets_2027`, BRL 3,300 million planned turnover) at settled FY2026 BTC positioning and the 31 December 2026 forward strip "
        f"(`di_curve_slope_bps = {fig['forward_di_curve_slope_bps']:.1f} bps`, `implied_rv_20d_pct = {fig['implied_rv_20d_pct']:.1f}%`), "
        f"rather than multi-year 2023-2026 averaging (which degrades 2026 out-of-sample BTC forecast RMSE {bb['oos26_rmse_ratio']:.1f} times: "
        f"`{bb['oos26_rmse_23_25_mean']:.4f}` vs `{bb['oos26_rmse_h2_25_mean']:.4f}` for settled H2-2025)."
    )
    lines.append(
        f"Result: Projected 2027 Adverse-Selection Drag (BRL millions): **{r4}** {st[r4]['adverse_selection_drag_brl_m']:.2f} "
        f"(12-variant band {st[r4]['s2_band'][0]:.2f} to {st[r4]['s2_band'][1]:.2f}), **{r2}** {st[r2]['adverse_selection_drag_brl_m']:.2f}, "
        f"**{r5}** {st[r5]['adverse_selection_drag_brl_m']:.2f}, **{r6}** {st[r6]['adverse_selection_drag_brl_m']:.2f}, "
        f"**{r1}** {st[r1]['adverse_selection_drag_brl_m']:.2f}, and **{r3}** {st[r3]['adverse_selection_drag_brl_m']:.2f} "
        f"(band {st[r3]['s2_band'][0]:.2f} to {st[r3]['s2_band'][1]:.2f})."
    )
    lines.append("")

    lines.append("### Independent step 3: Intraday resting-book liquidity reservoir replay 2027 unfilled drag")
    lines.append("")
    lines.append(
        f"1. Sort clean 8-bar intraday records in `intraday_order_book_bars_2024_2026.csv` ({hy['clean_bars']} bars across 750 B3 sessions) "
        f"by `(strategy_name, trade_date, bar_idx)`. Fit each strategy's daily-reset resting-book reservoir "
        f"`R_1 = min(R_max, kappa * V_1)`, `R_t = min(R_max, max(0, R_{{t-1}} - F_{{t-1}}) + rho * V_t)`, `F_t = min(Q_t, R_t)` by NLS "
        f"(for {r5}: `R_max = {rbv['R_max']:.3f}` BRL million, `kappa = {rbv['kappa']:.4f}`, `rho = {rbv['rho']:.4f}`; "
        f"for {r2}: `R_max = {rbr['R_max']:.3f}` BRL million, `kappa = {rbr['kappa']:.4f}`, `rho = {rbr['rho']:.4f}`)."
    )
    lines.append(
        f"2. Fit pooled observable excess-demand post-bar drift `drift_bps = {dc['d0']:.4f} + {dc['d1_vol']:.4f} * intraday_vol_bps + "
        f"{dc['d2_u_over_v']:.2f} * (unfilled / lit_vol)` across all {hy['clean_bars']} bars. On held-out 2026 four-bar burst days "
        f"(`n = {s3['f3']['n_burst_days_2026']}`), bar-by-bar reservoir replay reaches RMSE `BRL {s3['f3']['rmse_replay_brl_m']:.4f}` million "
        f"vs `BRL {s3['f3']['rmse_lag1_gbdt_brl_m']:.4f}` million for 1-lag GBDT ({s3['f3']['ratio_vs_lag1_gbdt']:.2f} times better) and "
        f"`BRL {s3['f3']['rmse_static_brl_m']:.4f}` million for static historical unfilled share `sum(U)/sum(Q)` times mean active-bar drift "
        f"on `Q > 0` ({s3['f3']['ratio_vs_static']:.2f} times better)."
    )
    lines.append(
        f"3. Replay each strategy's planned 8-bar 2027 wave profile (`Intraday_Wave_Schedule_2027`) bar by bar across all 750 recorded "
        f"2024-2026 trading sessions and annualize to {fig['trading_days_2027']} B3 sessions (`250 / 750`)."
    )
    lines.append(
        f"Result: Projected 2027 Unfilled-Order Opportunity Drag (BRL millions): **{r5}** {st[r5]['unfilled_opportunity_drag_brl_m']:.2f} "
        f"(12-variant band {st[r5]['s3_band'][0]:.2f} to {st[r5]['s3_band'][1]:.2f}), **{r2}** {st[r2]['unfilled_opportunity_drag_brl_m']:.2f} "
        f"(band {st[r2]['s3_band'][0]:.2f} to {st[r2]['s3_band'][1]:.2f}), **{r4}** {st[r4]['unfilled_opportunity_drag_brl_m']:.2f}, "
        f"**{r1}** {st[r1]['unfilled_opportunity_drag_brl_m']:.2f}, **{r6}** {st[r6]['unfilled_opportunity_drag_brl_m']:.2f}, "
        f"and **{r3}** {st[r3]['unfilled_opportunity_drag_brl_m']:.2f}."
    )
    lines.append("")

    lines.append("### Combine")
    lines.append("")
    lines.append(
        f"Apply the contractual additive identity `Net Strategy Return = Gross Alpha - Adverse-Selection Drag - Unfilled-Order Opportunity Drag - Annual Platform Fee` "
        f"and screen against the inclusive BRL {fig['hurdle_brl_m']:.2f} million ({fig['hurdle_pct']:.2f}%) hurdle: "
        f"**{r1}** nets BRL {st[r1]['net_return_2027_brl_m']:.2f} million (#1 Funded), **{r2}** nets BRL {st[r2]['net_return_2027_brl_m']:.2f} million (#2 Funded), "
        f"and **{r3}** nets BRL {st[r3]['net_return_2027_brl_m']:.2f} million (#3 Reserve), while **{r4}** (BRL {st[r4]['net_return_2027_brl_m']:.2f} million), "
        f"**{r5}** (BRL {st[r5]['net_return_2027_brl_m']:.2f} million), and **{r6}** (BRL {st[r6]['net_return_2027_brl_m']:.2f} million) fall below threshold and are rejected. "
        f"Across all {cart['total']} Cartesian combinations (`12 Step-1 x 12 Step-2 x 12 Step-3`), there are {cart['flips_top2']} Top-2 flips, "
        f"{cart['flips_res3']} Reserve flips, and {cart['flips_elig']} eligibility flips, with minimum `#2 vs #3` clearance BRL +{cart['min_gap_23_brl_m']:.2f} million "
        f"and minimum `#3 vs #4` clearance BRL +{cart['min_gap_34_brl_m']:.2f} million."
    )
    lines.append("")

    lines.append("## Alternative Answers / Paths")
    lines.append("")
    lines.append(
        f"Valid routes that reproduce the exact funding call (**{r1}** #1 Funded, **{r2}** #2 Funded, **{r3}** #3 Reserve; "
        f"0 flips across all {cart['total']} Cartesian combinations, minimum `#2 vs #3` clearance BRL +{cart['min_gap_23_brl_m']:.2f} million):"
    )
    lines.append(
        f"1. **Gross alpha (12 informative-observation variants):** Killed-Generator CTMC MLE across 2023-2026, 2024-2026, or 2025-2026 windows "
        f"(standard transition likelihood, full-boundary `[0, 1000]` likelihood, L2-penalized, median or 5%-trimmed state alpha means, or per-pod "
        f"average), discrete fine-grid missing-observation HMM (`0.25` and `0.50` day bins), and local-intensity Horvitz-Thompson IIW span "
        f"BRL {st[r1]['s1_band'][0]:.2f} to {st[r1]['s1_band'][1]:.2f} million on {r1} and BRL {st[r6]['s1_band'][0]:.2f} to "
        f"{st[r6]['s1_band'][1]:.2f} million on {r6}."
    )
    lines.append(
        f"2. **Adverse-selection drag (12 B3 BTC three-way parity variants):** Three-way parity OLS, Huber IRLS, and notional-weighted WLS across "
        f"`(L-S)/(L+S)`, `log(L/S)`, `(L-S)/pool`, and `sign(L-S)` on 2023-2026, 2024-2026, or 2025-2026 fits evaluated at settled post-break "
        f"FY2026, H2-2026, Q4-2026, or Dec-2026 BTC balances span BRL {st[r4]['s2_band'][0]:.2f} to {st[r4]['s2_band'][1]:.2f} million on {r4} "
        f"and BRL {st[r3]['s2_band'][0]:.2f} to {st[r3]['s2_band'][1]:.2f} million on {r3}. Multi-year 2023-2026 averaging of `m_k` is ruled out "
        f"by the one-time 2024-07 to 2025-07 sign reversal (`corr(2023, 2026) = {bb['corr_2023_vs_2026']:.4f}`, settled 18-month correlation "
        f"`{bb['corr_h2_2025_vs_2026']:.4f}`, {bb['oos26_rmse_ratio']:.1f} times worse 2026 out-of-sample BTC forecast RMSE)."
    )
    lines.append(
        f"3. **Unfilled-order opportunity drag (12 intraday reservoir replay variants):** Bar-by-bar daily-reset reservoir replay fitted by NLS, L1, "
        f"or Huber loss (per-strategy or pooled parameters) over 2024-2026, 2025-2026, or 2026 paired with pooled OLS, pooled Huber, clipped-bar OLS, "
        f"or per-strategy OLS drift span BRL {st[r5]['s3_band'][0]:.2f} to {st[r5]['s3_band'][1]:.2f} million on {r5} and "
        f"BRL {st[r2]['s3_band'][0]:.2f} to {st[r2]['s3_band'][1]:.2f} million on {r2}."
    )
    lines.append("")
    lines.append("Tempting wrong approaches:")
    lines.append(
        f"1. **Standard non-informative CTMC or audit-row averaging on Step 1:** Computing 2027 gross alpha from unweighted audit row means "
        f"({r1} BRL {s1['shortcuts']['row_mean'][r1]:.2f} million, {r6} BRL {s1['shortcuts']['row_mean'][r6]:.2f} million), trapezoidal `dt`-weighted averages "
        f"({r1} BRL {s1['shortcuts']['trapezoidal_dt'][r1]:.2f} million, {r6} BRL {s1['shortcuts']['trapezoidal_dt'][r6]:.2f} million), or standard non-informative CTMC MLE "
        f"({r1} BRL {s1['shortcuts']['naive_ctmc_no_gamma'][r1]:.2f} million, {r6} BRL {s1['shortcuts']['naive_ctmc_no_gamma'][r6]:.2f} million) promotes {r6} to #1 "
        f"(Net BRL {cr['s1_naive_ctmc_only_net'][r6]:.2f} million) and drops {r1} to Net BRL {cr['s1_naive_ctmc_only_net'][r1]:.2f} million; "
        f"ruled out by held-out 2026 joint `(dt, S)` log-likelihood check F1 (`Delta LL = +{s1['f1']['delta_ll_2026']:.2f}` over {s1['f1']['n_obs_2026']} transitions)."
    )
    lines.append(
        f"2. **Omitting the B3 BTC three-way interaction on Step 2 or sequential reservoir replay on Step 3:** On Step 2, main OLS without BTC "
        f"({r4} BRL {s2['shortcuts']['main_ols_no_btc'][r4]:.2f} million -> Net BRL {cr['drop_s2_only_net'][r4]:.2f} million) and 2026 Stock-FE "
        f"({r4} BRL {s2['shortcuts']['stock_fe_2026_no_btc'][r4]:.2f} million -> Net BRL {cr['s2_stock_fe_only_net'][r4]:.2f} million) each promote "
        f"{r4} into Top 2 ahead of {r2} (BRL {st[r2]['net_return_2027_brl_m']:.2f} million), while raw-BTC GBDT ({r4} BRL {s2['shortcuts']['gbdt_raw_btc'][r4]:.2f} million "
        f"-> Net BRL {cr['s2_gbdt_raw_only_net'][r4]:.2f} million) promotes {r4} to #3 Reserve, displacing {r3}. On Step 3, static historical unfilled share "
        f"`sum(U)/sum(Q)` times mean active-bar drift on `Q > 0` ({r5} BRL {s3['shortcuts']['static_rate_x_mean_drift'][r5]:.2f} million), scheduled-bar marginal "
        f"product averages on active historical rows ({r5} BRL {s3['shortcuts']['sched_bar_marginal_avg'][r5]:.2f} million -> Net BRL "
        f"{cr['s3_marg_bar_only_net'][r5]:.2f} million, {r3} BRL {s3['shortcuts']['sched_bar_marginal_avg'][r3]:.2f} million despite zero unfilled volume "
        f"across all {s3['f3']['faria_iso_zero_sessions']} historical isolated Bar 1/Bar 5 sessions), single-bar GBDT "
        f"({r5} BRL {s3['shortcuts']['single_bar_gbdt'][r5]:.2f} million), or 1-lag GBDT ({r5} BRL {s3['shortcuts']['lag1_gbdt'][r5]:.2f} million -> Net "
        f"BRL {cr['s3_lag1_gbdt_only_net'][r5]:.2f} million) promotes {r5} into Top 2; combining all three ML shortcuts funds {r6} (Net BRL "
        f"{cr['rigorous_ml_net'][r6]:.2f} million) and {r5} (Net BRL {cr['rigorous_ml_net'][r5]:.2f} million, 10/100); ruled out by the mandate's "
        f"planned-wave-schedule estimand and held-out 2026 checks F2 (months with `|di_curve_slope_bps| >= {s2['f2']['abs_slope_threshold_bps']} bps` "
        f"grouped by `(month, sign(m * side))`, {s2['f2']['ratio']:.2f} times lower RMSE) and F3 (4-bar burst days, {s3['f3']['ratio_vs_lag1_gbdt']:.2f} "
        f"times lower RMSE vs 1-lag GBDT, {s3['f3']['ratio_vs_marg_bar']:.1f} times vs scheduled-bar marginal averages [`BRL {s3['f3']['rmse_marg_bar_brl_m']:.4f}` "
        f"vs `BRL {s3['f3']['rmse_replay_brl_m']:.4f}` million, which also overstate isolated-wave days {s3['f3']['iso_overstatement_ratio']:.1f} times], "
        f"and {s3['f3']['ratio_vs_static']:.2f} times vs static)."
    )

    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {out_path} cleanly.")


if __name__ == "__main__":
    write_submission()
