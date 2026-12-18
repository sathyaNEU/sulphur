## Tags

Domain: Quantitative Finance (Strategy Backtesting & Evaluation)
Task type: strategy-backtesting-evaluation
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation

Project Q2_2027 as the sole FY2027 quarter in which Bennelong ASX Market-Neutral Fund clears its contractual quarterly performance-fee hurdle, rather than clearing Q1_2027, Q3_2027, or Q4_2027 alongside it. The reconciled 5-year 1.0x capital-trading alpha baseline stands at 247.87 bps/quarter over AUD 358.73 million average deployed 1.0x equity capital. Seasonal pure-AUD net dividend and franking carry drains AUD -1.0435 million in Q1_2027, AUD -0.8293 million in Q2_2027, AUD -1.7419 million in Q3_2027, and AUD -0.2807 million in Q4_2027. Approved FY2027 target-portfolio active volatility reaches 478.31 bps/quarter in Q1_2027, 422.60 bps/quarter in Q3_2027, and 450.70 bps/quarter in Q4_2027, leaving near-sector-neutral Q2_2027 at 349.84 bps/quarter as the only quarter that passes the mandate hurdle.

## Supplementary Questions

### fy2027_quarterly_net_return_forecast.csv
Five-row quarterly and compounded FY2027 reporting feed carrying projected net returns, uncertainty ranges, exposure multiples, hurdle margins, and pillar attribution.

1. What is the reconciled 5-year 1.0x AUD capital-trading alpha baseline and 5-year average daily deployed 1.0x equity capital?
   a. Reconciled 1.0x quarterly capital-trading alpha: 247.87 bps/quarter (band 240.43 to 255.30 bps/quarter).
   b. Reconciled 5-year average daily deployed 1.0x equity capital: AUD 358.73 million (band AUD 347.97 million to AUD 369.49 million).

### bennelong_fy2027_backtest_forecast.py
Standalone reproducible Python script reading strictly from the operational archive to verify 60-month NAV closure, replay ATO FIFO tax lots and lender domicile, price FY2027 target-portfolio volatility, and emit the forecast CSV.

2. What is the contractual seasonal net dividend and franking-credit carry in pure AUD millions per quarter for Q1_2027 and Q3_2027 under Australia's statutory 45-clear-day holding-period rule and prime-broker lender domicile?
   a. Q1_2027 seasonal net dividend and franking carry: AUD -1.0435 million/quarter (band AUD -1.0748 million to AUD -1.0122 million).
   b. Q3_2027 seasonal net dividend and franking carry: AUD -1.7419 million/quarter (band AUD -1.7942 million to AUD -1.6897 million).

### bennelong_fy2027_strategy_forecast.xlsx
Eight-sheet formula-driven Excel workbook with native charts linking contractual inputs, 60-month NAV closure, franking carry audit, FY2027 target-portfolio risk, forecast path, methodology sensitivity, and automated control checks.

3. What is the projected 63-session quarterly 1.0x active strategy volatility for the approved FY2027 target equity portfolios in Q1_2027 and Q3_2027?
   a. Q1_2027 FY2027 target-portfolio 1.0x active volatility: 478.31 bps/quarter (band 463.96 to 492.66 bps/quarter).
   b. Q3_2027 FY2027 target-portfolio 1.0x active volatility: 422.60 bps/quarter (band 409.92 to 435.28 bps/quarter).

## Step-by-Step

### Independent step 1: Reconciled 5-year 1.0x AUD capital-trading alpha and average daily deployed 1.0x equity capital
1. Filtered the operational archive per ic_year_end_minutes_2026_12.txt to the domestic ASX equity mandate across 1,264 regular ASX sessions, 258 equities, and 27,775 broker fills, setting aside asx_austraclear_fixed_income_roll_2026.csv, apra_superannuation_benchmark_notice_2026.pdf, and sydney_fx_hedging_forward_points_2026.csv.
2. Translated daily closing prices in asx_daily_prices_2022_2026.parquet and local-currency broker execution prices in asx_broker_fills_2022_2026.csv into AUD using 31 dual-listed ASX CDI share-conversion ratios in asx_security_master_and_actions_2022_2026.jsonl and daily RBA FX rates in rba_fx_rates_daily_2022_2026.csv per fund_admin_accounting_operations_memo_2026.docx, applying 75.0% RITC GST recovery (4.305 bps net brokerage) and recognizing all 13 settled cash takeover exits in capital P&L.
3. Verified bottom-up accounting closure across all 60 monthly statements in fund_admin_monthly_nav_2022_2026.csv (within AUD 0.01 across all 60 months under cent-rounded daily financing and AUD 14,880.95 fixed-fee accruals [rounded max residual AUD 0.010000], within AUD 0.06 if daily financing is unrounded alongside the cent-rounded fixed fee, and within AUD 0.10 if all three daily accruals are left unrounded; balance-sheet roll-forward error AUD 0.000000) after separating ex-date cash dividends, floored short-proceeds rebate interest, stock-loan fees, resident-super manufactured franking debits, fixed management fees, and AUD 23.76 million of quarterly 20.0% performance fees.
4. Normalized daily AUD capital P&L by prior-close deployed 1.0x equity capital (5-year mean AUD 358.73 million) rather than fixed AUD 250.0 million Base Capital; hurried reads on levered capital P&L over Base Capital (351.32 bps/quarter), monthly Fund Admin NAV plus fixed fee (319.12 bps/quarter), pre-cost signal returns in strategy_signal_archive_2022_2026.jsonl (361.16 bps/quarter), or RBA FX without CDI share ratios (426.97 bps/quarter) all break monthly NAV accounting closure and overstate 1.0x capital alpha.
5. Result: Reconciled 1.0x quarterly capital-trading alpha is 247.87 bps/quarter (band 240.43 to 255.30 bps/quarter) and 5-year average daily deployed 1.0x equity capital is AUD 358.73 million (band AUD 347.97 million to AUD 369.49 million).

### Independent step 2: Contractual quarterly seasonal net dividend and franking-credit carry in AUD
1. Joined all 1,697 cum-dividend long FIFO tax-lot tranches in ato_fifo_tax_lots_2022_2026.csv to the 2,059 declared ASX dividend events in asx_security_master_and_actions_2022_2026.jsonl and all 92 documented GICS sector-ETF delta-hedge windows in asx_sector_hedge_windows_2022_2026.csv.
2. Evaluated each long FIFO tranche strictly under the statutory ITAA 1997 s.207-145 / former s.160APHO primary qualification window per fund_admin_accounting_operations_memo_2026.docx (requiring at least 45 clear at-risk calendar days excluding acquisition and eligible disposal dates and deducting sector-ETF hedge overlaps, with open lots evaluated on 2026-12-30); tactical turnover and hedge windows disqualify 92.71% of long dividend shares (7.29% pass rate), verified to AUD 0.000000 million against independent split-aware replay directly from asx_broker_fills_2022_2026.csv.
3. Matched all 1,775 ex-dividend short borrow allocations in prime_broker_stock_loan_2022_2026.csv (borrow_event_type = EX_DIV_ALLOC) to lender domicile per prime_broker_financing_agreement_2026.pdf, billing 100.0% cash dividends on all shorts plus 30/70 manufactured franking cash debits strictly on AU_RESIDENT_SUPER borrows (71.00% of short dividend shares) and 0.0% on OFFSHORE_EXEMPT borrows.
4. Aggregated 5-year seasonal pure-AUD net dividend and franking carry across calendar quarters Q1 through Q4 (AUD -1.0435 million, AUD -0.8293 million, AUD -1.7419 million, and AUD -0.2807 million per quarter); hurried shortcuts using cash-only dividends (AUD -0.0031 million in Q1 and AUD 0.0066 million in Q3) or stock-level average holding periods (AUD -1.5841 million in Q3) violate the statutory tranche-level holding rule and prime-broker manufactured franking schedule.
5. Result: Contractual pure-AUD seasonal net dividend and franking carry is AUD -1.0435 million/quarter in Q1_2027 (band AUD -1.0748 million to AUD -1.0122 million) and AUD -1.7419 million/quarter in Q3_2027 (band AUD -1.7942 million to AUD -1.6897 million).

### Independent step 3: Approved FY2027 target-portfolio quarterly 1.0x active strategy volatility
1. Loaded all 374 approved FY2027 quarterly target equity portfolio weights from bennelong_fy2027_target_weights.csv (114 positions in Q1_2027, 94 in Q2_2027, 112 in Q3_2027, and 54 in Q4_2027) ratified in ic_year_end_minutes_2026_12.txt and ima_fee_addendum_2026.pdf.
2. Constructed the split-adjusted 5-year daily return matrix across seasoned full-history ASX constituents from asx_daily_prices_2022_2026.parquet and the 7 stock splits and reverse consolidations in asx_security_master_and_actions_2022_2026.jsonl.
3. Replayed each approved FY2027 quarterly target weight vector across the full 5-year equal-weighted historical equity return matrix and scaled daily active return volatility to 63 trading sessions per quarter (Q1_2027 478.31 bps, Q2_2027 349.84 bps, Q3_2027 422.60 bps, Q4_2027 450.70 bps), confirming tight cross-source agreement against AUD-translated price-return replay (478.01 bps in Q1_2027, max spread 6.30 bps across quarters) and AUD total-return replay (477.18 bps in Q1_2027 and 419.25 bps in Q3_2027).
4. Ruled out extrapolating historical 2022-2026 sector-neutral strategy volatility from strategy_signal_archive_2022_2026.jsonl (236.82 bps in Q1 and 214.49 bps in Q3) or fitting a gradient-boosted squared-return time-series model to historical fund returns (316.56 bps), because the approved FY2027 target portfolios introduce active GICS sector tilts in Q1_2027 and Q3_2027 that were absent during 2022-2026 sector-neutral trading.
5. Result: Approved FY2027 target-portfolio 63-session quarterly 1.0x active volatility is 478.31 bps/quarter in Q1_2027 (band 463.96 to 492.66 bps/quarter) and 422.60 bps/quarter in Q3_2027 (band 409.92 to 435.28 bps/quarter).

### Combine
1. Applied the contractual volatility-targeted return formula in ima_fee_addendum_2026.pdf by converting quarterly pure-AUD net dividend and franking carry into 1.0x basis points over the reconciled 5-year mean deployed equity capital of AUD 358.73 million (-29.09 bps in Q1_2027, -23.12 bps in Q2_2027, -48.56 bps in Q3_2027, and -7.83 bps in Q4_2027) and scaling combined 1.0x gross return by min(1.25, 400.0 / sigma_q) before deducting the 37.5 bps/quarter fixed management fee.
2. Resulting quarterly exposure multiples (0.8363x in Q1_2027, 1.1434x in Q2_2027, 0.9465x in Q3_2027, and 0.8875x in Q4_2027) produce projected FY2027 quarterly net excess returns of +145.46 bps in Q1_2027 (range +139.28 to +149.78 bps, FAIL vs +195.0 bps hurdle), +219.47 bps in Q2_2027 (range +212.10 to +232.62 bps, CLEAR by +24.47 bps), +151.15 bps in Q3_2027 (range +142.25 to +157.02 bps, FAIL), and +175.54 bps in Q4_2027 (range +168.65 to +182.61 bps, FAIL).
3. Geometrically compounding the four quarterly net excess returns yields a projected full-year FY2027 net excess return of +709.59 bps (+7.10%, uncertainty range +683.10 to +739.95 bps), with Q2_2027 remaining the sole quarter clearing the +195.0 bps/quarter performance-fee hurdle across every valid reconciliation, tax-aggregation, carry-scaling (within 0.41 bps using quarterly deployed capital), and 5-year portfolio-risk specification.

## Alternative Answers / Paths

Valid routes:
1. Top-down monthly NAV bridge accounting dual: inverting quarterly 20.0% performance fees from fund_admin_monthly_nav_2022_2026.csv via pf = 0.25 * max(0, Q_comp - 0.0195 * q_open_nav) after AUD CDI/FX deployed-capital valuation and stripping contractual cash dividends, floored rebate interest, stock-loan fees, fixed fees, and AU_RESIDENT_SUPER manufactured franking debits yields 245.11 bps/quarter, inside Step 1's band and preserving Q2_2027 as the sole clearing quarter.
2. Daily-compounded geometric or deployed-capital-weighted 1.0x capital alpha aggregation: yields 251.18 bps/quarter (geometric) and 247.55 bps/quarter (capital-weighted), inside 240.43 to 255.30 bps/quarter and preserving Q2_2027 sole clearance.
3. Median or 20%-trimmed 5-year seasonal pure-AUD net dividend and franking carry: yields AUD -1.0531 million (Q1) and AUD -1.7520 million (Q3) under median, or AUD -1.0644 million (Q1) and AUD -1.7724 million (Q3) under 20%-trimmed mean, inside both Step 2 bands and preserving Q2_2027 sole clearance.
4. AUD total-return replay (reinvesting cash dividends) for FY2027 target-portfolio active volatility: yields 477.18 bps/quarter in Q1_2027 and 419.25 bps/quarter in Q3_2027, inside Step 3's bands and preserving Q2_2027 sole clearance.
5. Ledoit-Wolf shrinkage covariance or 8-sector + ASX 200 factor risk model on the split-adjusted 5-year return matrix: yields 477.06 bps/quarter (Ledoit-Wolf) and 484.31 bps/quarter (factor model) in Q1_2027, both inside Step 3's band and preserving Q2_2027 sole clearance.
6. Normalizing seasonal pure-AUD dividend carry by calendar-quarter mean deployed capital rather than overall 5-year mean deployed capital moves projected quarterly net returns by at most 0.41 bps/quarter and preserves Q2_2027 as the sole clearing quarter.

Tempting wrong approaches:
1. Reading unadjusted levered capital P&L over AUD 250.0 million Base Capital (351.32 bps/quarter) or monthly Fund Admin NAV return plus fixed fee (319.12 bps/quarter) instead of reconciling 1.0x deployed-capital alpha across CDIs, daily RBA FX, local fills, and non-capital financing/fee items projects +264.34 bps in Q4_2027 and flips all four quarters (Q1_2027, Q2_2027, Q3_2027, Q4_2027) above the hurdle; this is ruled out by the 60-month Fund Admin NAV closure (within AUD 0.01 across all 60 months under cent-rounded daily accruals) and the 1.0x capital alpha definition pinned in ima_fee_addendum_2026.pdf and fund_admin_accounting_operations_memo_2026.docx.
2. Extrapolating historical 2022-2026 sector-neutral strategy volatility from strategy_signal_archive_2022_2026.jsonl (236.82 bps in Q1 and 214.49 bps in Q3) or assuming cash-only dividend carry (AUD 0.0066 million in Q3) projects +235.97 bps in Q1_2027 (wrong call Q1_2027, Q2_2027, Q3_2027) or +197.28 bps in Q3_2027 (wrong call Q2_2027, Q3_2027); these are ruled out by the ratified FY2027 target portfolios in bennelong_fy2027_target_weights.csv (pinned in ic_year_end_minutes_2026_12.txt) and by the statutory ITAA 1997 s.207-145 / s.160APHO 45-clear-day FIFO and AU_RESIDENT_SUPER manufactured franking schedules pinned in fund_admin_accounting_operations_memo_2026.docx and prime_broker_financing_agreement_2026.pdf.
