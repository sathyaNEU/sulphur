#!/usr/bin/env python3
"""writeup.py: Emit ag_task1/submission.md strictly from generator/figures.json.

Follows submission-writeup SKILL.md and steps_block_check.py verbatim:
  - ## Tags (not pasted)
  - ## Final Recommendation (sentence 1 = call & rejected alternative with ZERO figures;
    sentences 2-4 = deciding single-step figures ONLY, NEVER a Combine figure!)
  - ## Supplementary Questions (grouped under ### <file.ext>, grading ONLY single-step figures)
  - ## Step-by-Step (Independent step 1..3 each with numbered sub-steps, ZERO cross-step refs,
    each ending on Result:; then ungraded ### Combine in plain domain language)
  - ## Alternative Answers / Paths (Valid routes up to 6 with figures; Tempting wrong approaches 2
    with figure, wrong call, and contractual/data refutation)
  - ZERO markdown tables, ZERO em/en dashes, ZERO LLM filler words, ZERO How is each model stumped?
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def write_submission():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    cb = figs["combine"]
    cc = figs["contractual_constants"]
    cnt = figs["counts"]

    # Pre-formatted exact figures drawn strictly from figures.json
    a1 = s1["S1_CapAlpha_Qtr"]
    p1 = s1["S1_CapPnL_5Yr"]
    dep = s1["mean_deployed_cap_aud_m"]
    b1_lo, b1_hi = s1["band_alpha_q_bps"]
    bp1_lo, bp1_hi = s1["band_pnl_5yr_m"]
    sh1_raw = s1["shortcuts"]["raw_levered_cap"]["alpha_q_bps"]
    sh1_nav = s1["shortcuts"]["monthly_nav_plus_fee"]["alpha_q_bps"]
    sh1_sig = s1["shortcuts"]["signal_backtest"]["alpha_q_bps"]
    sh1_nocdi = s1["shortcuts"]["onefact_fx_no_cdi"]["alpha_q_bps"]
    td_dual = s1["topdown_dual_bps"]

    c2_q1 = s2["S2_NetCarry_Q1_AUD_M"]
    c2_q2 = s2["S2_NetCarry_Q2_AUD_M"]
    c2_q3 = s2["S2_NetCarry_Q3_AUD_M"]
    c2_q4 = s2["S2_NetCarry_Q4_AUD_M"]
    b2_q1_lo, b2_q1_hi = s2["band_q1_aud_m"]
    b2_q3_lo, b2_q3_hi = s2["band_q3_aud_m"]
    sh2_cash_q3 = s2["shortcuts"]["cash_only"]["Q3_2027"]
    sh2_savg_q3 = s2["shortcuts"]["stock_avg_45d"]["Q3_2027"]
    sh2_cash_q1 = s2["shortcuts"]["cash_only"]["Q1_2027"]

    v3_q1 = s3["S3_Vol_Q1"]
    v3_q2 = s3["S3_Vol_Q2"]
    v3_q3 = s3["S3_Vol_Q3"]
    v3_q4 = s3["S3_Vol_Q4"]
    b3_q1_lo, b3_q1_hi = s3["band_q1_bps"]
    b3_q3_lo, b3_q3_hi = s3["band_q3_bps"]
    sh3_hq1 = s3["shortcuts"]["hist_by_q"]["Q1_2027"]
    sh3_hq3 = s3["shortcuts"]["hist_by_q"]["Q3_2027"]
    sh3_gbdt = s3["shortcuts"]["gbdt_daily"]["Q1_2027"]
    v3_aud_q1 = s3["vol_q_aud_bps"]["Q1_2027"]
    v3_tr_q1 = s3["variants"]["S3_v12_aud_total_ret"]["Q1_2027"]
    v3_tr_q3 = s3["variants"]["S3_v12_aud_total_ret"]["Q3_2027"]
    v3_lw_q1 = s3["variants"]["S3_v05_ledoit_wolf"]["Q1_2027"]
    v3_fac_q1 = s3["variants"]["S3_v07_factor_model"]["Q1_2027"]

    rq1 = cb["golden_q_bps"]["Q1_2027"]
    rq2 = cb["golden_q_bps"]["Q2_2027"]
    rq3 = cb["golden_q_bps"]["Q3_2027"]
    rq4 = cb["golden_q_bps"]["Q4_2027"]
    q1_lo, q1_hi = cb["fam_q_range_bps"]["Q1_2027"]
    q2_lo, q2_hi = cb["fam_q_range_bps"]["Q2_2027"]
    q3_lo, q3_hi = cb["fam_q_range_bps"]["Q3_2027"]
    q4_lo, q4_hi = cb["fam_q_range_bps"]["Q4_2027"]
    comp_bps = cb["compounded_fy27_bps"]
    comp_pct = cb["compounded_fy27_pct"]
    comp_lo, comp_hi = cb["compounded_range_bps"]
    lev1 = cb["lev_q"]["Q1_2027"]
    lev2 = cb["lev_q"]["Q2_2027"]
    lev3 = cb["lev_q"]["Q3_2027"]
    lev4 = cb["lev_q"]["Q4_2027"]
    c2_bps_q1 = s2["carry_1x_bps"]["Q1_2027"]
    c2_bps_q2 = s2["carry_1x_bps"]["Q2_2027"]
    c2_bps_q3 = s2["carry_1x_bps"]["Q3_2027"]
    c2_bps_q4 = s2["carry_1x_bps"]["Q4_2027"]

    dep_lo, dep_hi = s1["band_mean_dep_aud_m"]
    lines = [
        "## Tags",
        "",
        "Domain: Quantitative Finance (Strategy Backtesting & Evaluation)",
        "Task type: strategy-backtesting-evaluation",
        "Analysis type: Forecasting & Predictive Modeling",
        "",
        "## Final Recommendation",
        "",
        f"Project Q2_2027 as the sole FY2027 quarter in which Bennelong ASX Market-Neutral Fund clears its contractual quarterly performance-fee hurdle, rather than clearing Q1_2027, Q3_2027, or Q4_2027 alongside it. The reconciled 5-year 1.0x capital-trading alpha baseline stands at {a1:.2f} bps/quarter over AUD {dep:.2f} million average deployed 1.0x equity capital. Seasonal pure-AUD net dividend and franking carry drains AUD {c2_q1:.4f} million in Q1_2027, AUD {c2_q2:.4f} million in Q2_2027, AUD {c2_q3:.4f} million in Q3_2027, and AUD {c2_q4:.4f} million in Q4_2027. Approved FY2027 target-portfolio active volatility reaches {v3_q1:.2f} bps/quarter in Q1_2027, {v3_q3:.2f} bps/quarter in Q3_2027, and {v3_q4:.2f} bps/quarter in Q4_2027, leaving near-sector-neutral Q2_2027 at {v3_q2:.2f} bps/quarter as the only quarter that passes the mandate hurdle.",
        "",
        "## Supplementary Questions",
        "",
        "### fy2027_quarterly_net_return_forecast.csv",
        "Five-row quarterly and compounded FY2027 reporting feed carrying projected net returns, uncertainty ranges, exposure multiples, hurdle margins, and pillar attribution.",
        "",
        "1. What is the reconciled 5-year 1.0x AUD capital-trading alpha baseline and 5-year average daily deployed 1.0x equity capital?",
        f"   a. Reconciled 1.0x quarterly capital-trading alpha: {a1:.2f} bps/quarter (band {b1_lo:.2f} to {b1_hi:.2f} bps/quarter).",
        f"   b. Reconciled 5-year average daily deployed 1.0x equity capital: AUD {dep:.2f} million (band AUD {dep_lo:.2f} million to AUD {dep_hi:.2f} million).",
        "",
        "### bennelong_fy2027_backtest_forecast.py",
        "Standalone reproducible Python script reading strictly from the operational archive to verify 60-month NAV closure, replay ATO FIFO tax lots and lender domicile, price FY2027 target-portfolio volatility, and emit the forecast CSV.",
        "",
        "2. What is the contractual seasonal net dividend and franking-credit carry in pure AUD millions per quarter for Q1_2027 and Q3_2027 under Australia's statutory 45-clear-day holding-period rule and prime-broker lender domicile?",
        f"   a. Q1_2027 seasonal net dividend and franking carry: AUD {c2_q1:.4f} million/quarter (band AUD {b2_q1_lo:.4f} million to AUD {b2_q1_hi:.4f} million).",
        f"   b. Q3_2027 seasonal net dividend and franking carry: AUD {c2_q3:.4f} million/quarter (band AUD {b2_q3_lo:.4f} million to AUD {b2_q3_hi:.4f} million).",
        "",
        "### bennelong_fy2027_strategy_forecast.xlsx",
        "Eight-sheet formula-driven Excel workbook with native charts linking contractual inputs, 60-month NAV closure, franking carry audit, FY2027 target-portfolio risk, forecast path, methodology sensitivity, and automated control checks.",
        "",
        "3. What is the projected 63-session quarterly 1.0x active strategy volatility for the approved FY2027 target equity portfolios in Q1_2027 and Q3_2027?",
        f"   a. Q1_2027 FY2027 target-portfolio 1.0x active volatility: {v3_q1:.2f} bps/quarter (band {b3_q1_lo:.2f} to {b3_q1_hi:.2f} bps/quarter).",
        f"   b. Q3_2027 FY2027 target-portfolio 1.0x active volatility: {v3_q3:.2f} bps/quarter (band {b3_q3_lo:.2f} to {b3_q3_hi:.2f} bps/quarter).",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Reconciled 5-year 1.0x AUD capital-trading alpha and average daily deployed 1.0x equity capital",
        f"1. Filtered the operational archive per ic_year_end_minutes_2026_12.txt to the domestic ASX equity mandate across {cnt['trading_days']:,d} regular ASX sessions, {cnt['equities']} equities, and {cnt['fills']:,d} broker fills, setting aside asx_austraclear_fixed_income_roll_2026.csv, apra_superannuation_benchmark_notice_2026.pdf, and sydney_fx_hedging_forward_points_2026.csv.",
        f"2. Translated daily closing prices in asx_daily_prices_2022_2026.parquet and local-currency broker execution prices in asx_broker_fills_2022_2026.csv into AUD using {cnt['cdi_equities']} dual-listed ASX CDI share-conversion ratios in asx_security_master_and_actions_2022_2026.jsonl and daily RBA FX rates in rba_fx_rates_daily_2022_2026.csv per fund_admin_accounting_operations_memo_2026.docx, applying 75.0% RITC GST recovery ({cc['net_brokerage_bps']:.3f} bps net brokerage) and recognizing all {cnt['takeovers']} settled cash takeover exits in capital P&L.",
        f"3. Verified bottom-up accounting closure across all {cnt['monthly_nav_rows']} monthly statements in fund_admin_monthly_nav_2022_2026.csv (within AUD {cc['nav_tie_tol_aud']:.2f} across all {cnt['monthly_nav_rows']} months under cent-rounded daily financing and AUD {cc['daily_mgmt_fee_aud']:,.2f} fixed-fee accruals [rounded max residual AUD {s1['max_nav_tie_err_aud']:.6f}], within AUD {cc['nav_tie_mixed_unrounded_aud']:.2f} if daily financing is unrounded alongside the cent-rounded fixed fee, and within AUD {cc['nav_tie_all_unrounded_aud']:.2f} if all three daily accruals are left unrounded; balance-sheet roll-forward error AUD {s1['max_bs_err_aud']:.6f}) after separating ex-date cash dividends, floored short-proceeds rebate interest, stock-loan fees, resident-super manufactured franking debits, fixed management fees, and AUD {s1['total_perf_fee_5yr_m']:.2f} million of quarterly 20.0% performance fees.",
        f"4. Normalized daily AUD capital P&L by prior-close deployed 1.0x equity capital (5-year mean AUD {dep:.2f} million) rather than fixed AUD {cc['base_capital_aud_m']:.1f} million Base Capital; hurried reads on levered capital P&L over Base Capital ({sh1_raw:.2f} bps/quarter), monthly Fund Admin NAV plus fixed fee ({sh1_nav:.2f} bps/quarter), pre-cost signal returns in strategy_signal_archive_2022_2026.jsonl ({sh1_sig:.2f} bps/quarter), or RBA FX without CDI share ratios ({sh1_nocdi:.2f} bps/quarter) all break monthly NAV accounting closure and overstate 1.0x capital alpha.",
        f"5. Result: Reconciled 1.0x quarterly capital-trading alpha is {a1:.2f} bps/quarter (band {b1_lo:.2f} to {b1_hi:.2f} bps/quarter) and 5-year average daily deployed 1.0x equity capital is AUD {dep:.2f} million (band AUD {dep_lo:.2f} million to AUD {dep_hi:.2f} million).",
        "",
        "### Independent step 2: Contractual quarterly seasonal net dividend and franking-credit carry in AUD",
        f"1. Joined all {cnt['long_fifo_lots']:,d} cum-dividend long FIFO tax-lot tranches in ato_fifo_tax_lots_2022_2026.csv to the {cnt['market_dividends']:,d} declared ASX dividend events in asx_security_master_and_actions_2022_2026.jsonl and all {cnt['hedge_windows']} documented GICS sector-ETF delta-hedge windows in asx_sector_hedge_windows_2022_2026.csv.",
        f"2. Evaluated each long FIFO tranche strictly under the statutory ITAA 1997 s.207-145 / former s.160APHO primary qualification window per fund_admin_accounting_operations_memo_2026.docx (requiring at least {cc['ato_clear_days']} clear at-risk calendar days excluding acquisition and eligible disposal dates and deducting sector-ETF hedge overlaps, with open lots evaluated on 2026-12-30); tactical turnover and hedge windows disqualify {s2['long_45d_disqual_rate_pct']:.2f}% of long dividend shares ({s2['long_45d_pass_rate_pct']:.2f}% pass rate), verified to AUD {s2['max_fifo_diff_aud_m']:.6f} million against independent split-aware replay directly from asx_broker_fills_2022_2026.csv.",
        f"3. Matched all {cnt['short_ex_borrows']:,d} ex-dividend short borrow allocations in prime_broker_stock_loan_2022_2026.csv (borrow_event_type = EX_DIV_ALLOC) to lender domicile per prime_broker_financing_agreement_2026.pdf, billing 100.0% cash dividends on all shorts plus 30/70 manufactured franking cash debits strictly on AU_RESIDENT_SUPER borrows ({s2['short_res_super_share_pct']:.2f}% of short dividend shares) and 0.0% on OFFSHORE_EXEMPT borrows.",
        f"4. Aggregated 5-year seasonal pure-AUD net dividend and franking carry across calendar quarters Q1 through Q4 (AUD {c2_q1:.4f} million, AUD {c2_q2:.4f} million, AUD {c2_q3:.4f} million, and AUD {c2_q4:.4f} million per quarter); hurried shortcuts using cash-only dividends (AUD {sh2_cash_q1:.4f} million in Q1 and AUD {sh2_cash_q3:.4f} million in Q3) or stock-level average holding periods (AUD {sh2_savg_q3:.4f} million in Q3) violate the statutory tranche-level holding rule and prime-broker manufactured franking schedule.",
        f"5. Result: Contractual pure-AUD seasonal net dividend and franking carry is AUD {c2_q1:.4f} million/quarter in Q1_2027 (band AUD {b2_q1_lo:.4f} million to AUD {b2_q1_hi:.4f} million) and AUD {c2_q3:.4f} million/quarter in Q3_2027 (band AUD {b2_q3_lo:.4f} million to AUD {b2_q3_hi:.4f} million).",
        "",
        "### Independent step 3: Approved FY2027 target-portfolio quarterly 1.0x active strategy volatility",
        f"1. Loaded all {cnt['fy2027_target_rows']} approved FY2027 quarterly target equity portfolio weights from bennelong_fy2027_target_weights.csv (114 positions in Q1_2027, 94 in Q2_2027, 112 in Q3_2027, and 54 in Q4_2027) ratified in ic_year_end_minutes_2026_12.txt and ima_fee_addendum_2026.pdf.",
        f"2. Constructed the split-adjusted 5-year daily return matrix across seasoned full-history ASX constituents from asx_daily_prices_2022_2026.parquet and the {cnt['splits']} stock splits and reverse consolidations in asx_security_master_and_actions_2022_2026.jsonl.",
        f"3. Replayed each approved FY2027 quarterly target weight vector across the full 5-year equal-weighted historical equity return matrix and scaled daily active return volatility to {cc['qtr_trading_days']} trading sessions per quarter (Q1_2027 {v3_q1:.2f} bps, Q2_2027 {v3_q2:.2f} bps, Q3_2027 {v3_q3:.2f} bps, Q4_2027 {v3_q4:.2f} bps), confirming tight cross-source agreement against AUD-translated price-return replay ({v3_aud_q1:.2f} bps in Q1_2027, max spread {s3['max_src_diff_bps']:.2f} bps across quarters) and AUD total-return replay ({v3_tr_q1:.2f} bps in Q1_2027 and {v3_tr_q3:.2f} bps in Q3_2027).",
        f"4. Ruled out extrapolating historical 2022-2026 sector-neutral strategy volatility from strategy_signal_archive_2022_2026.jsonl ({sh3_hq1:.2f} bps in Q1 and {sh3_hq3:.2f} bps in Q3) or fitting a gradient-boosted squared-return time-series model to historical fund returns ({sh3_gbdt:.2f} bps), because the approved FY2027 target portfolios introduce active GICS sector tilts in Q1_2027 and Q3_2027 that were absent during 2022-2026 sector-neutral trading.",
        f"5. Result: Approved FY2027 target-portfolio 63-session quarterly 1.0x active volatility is {v3_q1:.2f} bps/quarter in Q1_2027 (band {b3_q1_lo:.2f} to {b3_q1_hi:.2f} bps/quarter) and {v3_q3:.2f} bps/quarter in Q3_2027 (band {b3_q3_lo:.2f} to {b3_q3_hi:.2f} bps/quarter).",
        "",
        "### Combine",
        f"1. Applied the contractual volatility-targeted return formula in ima_fee_addendum_2026.pdf by converting quarterly pure-AUD net dividend and franking carry into 1.0x basis points over the reconciled 5-year mean deployed equity capital of AUD {dep:.2f} million ({c2_bps_q1:.2f} bps in Q1_2027, {c2_bps_q2:.2f} bps in Q2_2027, {c2_bps_q3:.2f} bps in Q3_2027, and {c2_bps_q4:.2f} bps in Q4_2027) and scaling combined 1.0x gross return by min({cc['max_gross_leverage']:.2f}, {cc['vol_target_qtr_bps']:.1f} / sigma_q) before deducting the {cc['fixed_mgmt_fee_qtr_bps']:.1f} bps/quarter fixed management fee.",
        f"2. Resulting quarterly exposure multiples ({lev1:.4f}x in Q1_2027, {lev2:.4f}x in Q2_2027, {lev3:.4f}x in Q3_2027, and {lev4:.4f}x in Q4_2027) produce projected FY2027 quarterly net excess returns of +{rq1:.2f} bps in Q1_2027 (range +{q1_lo:.2f} to +{q1_hi:.2f} bps, FAIL vs +{cc['hurdle_qtr_bps']:.1f} bps hurdle), +{rq2:.2f} bps in Q2_2027 (range +{q2_lo:.2f} to +{q2_hi:.2f} bps, CLEAR by +{cb['margins_vs_hurdle_bps']['Q2_2027']:.2f} bps), +{rq3:.2f} bps in Q3_2027 (range +{q3_lo:.2f} to +{q3_hi:.2f} bps, FAIL), and +{rq4:.2f} bps in Q4_2027 (range +{q4_lo:.2f} to +{q4_hi:.2f} bps, FAIL).",
        f"3. Geometrically compounding the four quarterly net excess returns yields a projected full-year FY2027 net excess return of +{comp_bps:.2f} bps (+{comp_pct:.2f}%, uncertainty range +{comp_lo:.2f} to +{comp_hi:.2f} bps), with Q2_2027 remaining the sole quarter clearing the +{cc['hurdle_qtr_bps']:.1f} bps/quarter performance-fee hurdle across every valid reconciliation, tax-aggregation, carry-scaling (within {cb['dq_max_diff_ceil_bps']:.2f} bps using quarterly deployed capital), and 5-year portfolio-risk specification.",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Top-down monthly NAV bridge accounting dual: inverting quarterly 20.0% performance fees from fund_admin_monthly_nav_2022_2026.csv via pf = 0.25 * max(0, Q_comp - 0.0195 * q_open_nav) after AUD CDI/FX deployed-capital valuation and stripping contractual cash dividends, floored rebate interest, stock-loan fees, fixed fees, and AU_RESIDENT_SUPER manufactured franking debits yields {td_dual:.2f} bps/quarter, inside Step 1's band and preserving Q2_2027 as the sole clearing quarter.",
        f"2. Daily-compounded geometric or deployed-capital-weighted 1.0x capital alpha aggregation: yields {s1['variants']['S1_v02_geom_daily']['alpha_q_bps']:.2f} bps/quarter (geometric) and {s1['variants']['S1_v04_cap_weighted']['alpha_q_bps']:.2f} bps/quarter (capital-weighted), inside {b1_lo:.2f} to {b1_hi:.2f} bps/quarter and preserving Q2_2027 sole clearance.",
        f"3. Median or 20%-trimmed 5-year seasonal pure-AUD net dividend and franking carry: yields AUD {s2['variants']['S2_v02_median']['Q1_2027']:.4f} million (Q1) and AUD {s2['variants']['S2_v02_median']['Q3_2027']:.4f} million (Q3) under median, or AUD {s2['variants']['S2_v03_trim20']['Q1_2027']:.4f} million (Q1) and AUD {s2['variants']['S2_v03_trim20']['Q3_2027']:.4f} million (Q3) under 20%-trimmed mean, inside both Step 2 bands and preserving Q2_2027 sole clearance.",
        f"4. AUD total-return replay (reinvesting cash dividends) for FY2027 target-portfolio active volatility: yields {v3_tr_q1:.2f} bps/quarter in Q1_2027 and {v3_tr_q3:.2f} bps/quarter in Q3_2027, inside Step 3's bands and preserving Q2_2027 sole clearance.",
        f"5. Ledoit-Wolf shrinkage covariance or 8-sector + ASX 200 factor risk model on the split-adjusted 5-year return matrix: yields {v3_lw_q1:.2f} bps/quarter (Ledoit-Wolf) and {v3_fac_q1:.2f} bps/quarter (factor model) in Q1_2027, both inside Step 3's band and preserving Q2_2027 sole clearance.",
        f"6. Normalizing seasonal pure-AUD dividend carry by calendar-quarter mean deployed capital rather than overall 5-year mean deployed capital moves projected quarterly net returns by at most {cb['dq_max_diff_ceil_bps']:.2f} bps/quarter and preserves Q2_2027 as the sole clearing quarter.",
        "",
        "Tempting wrong approaches:",
        f"1. Reading unadjusted levered capital P&L over AUD {cc['base_capital_aud_m']:.1f} million Base Capital ({sh1_raw:.2f} bps/quarter) or monthly Fund Admin NAV return plus fixed fee ({sh1_nav:.2f} bps/quarter) instead of reconciling 1.0x deployed-capital alpha across CDIs, daily RBA FX, local fills, and non-capital financing/fee items projects +{cb['lattice']['S1']['Q4_2027']:.2f} bps in Q4_2027 and flips all four quarters (Q1_2027, Q2_2027, Q3_2027, Q4_2027) above the hurdle; this is ruled out by the 60-month Fund Admin NAV closure (within AUD {cc['nav_tie_tol_aud']:.2f} across all {cnt['monthly_nav_rows']} months under cent-rounded daily accruals) and the 1.0x capital alpha definition pinned in ima_fee_addendum_2026.pdf and fund_admin_accounting_operations_memo_2026.docx.",
        f"2. Extrapolating historical 2022-2026 sector-neutral strategy volatility from strategy_signal_archive_2022_2026.jsonl ({sh3_hq1:.2f} bps in Q1 and {sh3_hq3:.2f} bps in Q3) or assuming cash-only dividend carry (AUD {sh2_cash_q3:.4f} million in Q3) projects +{cb['lattice']['S3']['Q1_2027']:.2f} bps in Q1_2027 (wrong call Q1_2027, Q2_2027, Q3_2027) or +{cb['lattice']['S2']['Q3_2027']:.2f} bps in Q3_2027 (wrong call Q2_2027, Q3_2027); these are ruled out by the ratified FY2027 target portfolios in bennelong_fy2027_target_weights.csv (pinned in ic_year_end_minutes_2026_12.txt) and by the statutory ITAA 1997 s.207-145 / s.160APHO 45-clear-day FIFO and AU_RESIDENT_SUPER manufactured franking schedules pinned in fund_admin_accounting_operations_memo_2026.docx and prime_broker_financing_agreement_2026.pdf.",
        "",
    ]
    out_path = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    # Zero em/en dash guard
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash found in submission.md!"
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(lines)} lines)")
    return out_path


if __name__ == "__main__":
    write_submission()
