# leak check, ag_task1

**Verdict: REVIEW.** 12 files read, 23 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, active, variance, unfill, intraday, policy, shortcut, strictly, fragility, forward, static, platform, single, verified, result, balances, volatility, peer-fund, variant, markout, turnover, architecture, rigorous, advsel, raises

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `B3_PUMA_OMS_Release_Note_2024.pdf`: 3 of 25 stump-paragraph terms appear (active, intraday, markout); read whether the document names the move
- **REVIEW** `Mandate_Capacity_Policy_2027.pdf`: 9 of 25 stump-paragraph terms appear (active, unfill, intraday, policy, forward, platform); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `Mandate_Capacity_Policy_2027.pdf`: names 3 of 5 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `Tesouro_Direto_Yield_Bulletin_2026.pdf`: 5 ISO dates after 2026-12-31, e.g. 2028-01-01, 2029-03-01, 2031-01-01, 2035-05-15, 2045-05-15
- **REVIEW** `b3_trading_calendar_2022_2027.csv`: 249 ISO dates after 2026-12-31, e.g. 2027-01-04, 2027-01-05, 2027-01-06, 2027-01-07, 2027-01-08

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 3 file categories: database, document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** Only contractual scope/KPI definitions, accounting/annualization conventions, forward valuation-input pins, and operational data-hygiene rules appear; no analytical, econometric, or statistical modeling method is announced:
   - `Mandate_Capacity_Policy_2027.pdf`, Sec 1: "External Brazilian sovereign fixed-income bulletins (Tesouro Direto) and listed real-estate fund (FII) dividend schedules circulated on the shared research portal lie outside this equity mandate and are excluded from all capacity calculations." (Governance scope boundary excluding the two off-mandate distractors.)
   - `Mandate_Capacity_Policy_2027.pdf`, Sec 2: "Net_IR(K) = [ Gross_Alpha_Charter - Adverse_Selection_Drag(K) - Unfilled_Order_Drag(K) - Fixed_Platform_Fee(K) ] / Active_Volatility_2027(K)" and "Binding Ceiling Rule: Commit to the highest authorized tier K* such that projected CY 2027 Net_IR(K) meets or exceeds the inclusive minimum mandate floor of 1.00 at K* and at every lower authorized tier (all K <= K*). Tiers are evaluated on unrounded Net_IR(K) values." (Contractual objective and decision rule only.)
   - `Mandate_Capacity_Policy_2027.pdf`, Sec 3-4 (updated wording): "Two-way equity rebalancing volume across each tier's target basket (6.0x per side, matching the 250-session daily wave schedule)" and "Each tier's filed daily BUY and SELL wave schedule in pinheiros_2027_capacity_plan.xlsx executes across all 250 CY 2027 B3 trading sessions, aggregating identically to 12.0x planned annual gross two-way turnover (6.0x per side). Fixed platform overhead scales inversely with AUM as 20,000 / K bps/yr. CY 2027 forward active-risk and execution-cost projections evaluate equity volatility and rate-curve slope at the year-end forward benchmarks filed in pinheiros_2027_capacity_plan.xlsx." (Pins contractual WHAT definitions, turnover/session accounting, and the 30 Dec 2026 forward evaluation benchmarks without revealing any functional form, econometric specification, selection correction, or latent mechanism.)
   - `B3_PUMA_OMS_Release_Note_2024.pdf`, Sec 1 and Sec 3: "Downstream analytics combining pre-cutover and post-cutover records must standardize all PCT-tagged entries by multiplying by 100 so every price-move observation is expressed in basis points (BPS)." and "Following corporate restructurings or share-class conversions, B3 reassigns affected tickers; the authoritative crosswalk from legacy tickers to current canonical equity identifiers is maintained in the internal mandate research database." (Standard operational export-cutover and identifier hygiene.)
2. **Candidates already ranked.** none. `Mandate_Capacity_Policy_2027.pdf` Sec 1 lists the seven authorized AUM tiers (`BRL 100M` through `BRL 400M`) neutrally in ascending order, and `pinheiros_2027_capacity_plan.xlsx` (`Authorized_Tiers`) contains only structural tier inputs (`aum_ceiling_brl_m`, `fixed_fee_bps_yr`, `planned_gross_turnover_brl_m`, `smll_extension_gross_share`, `basket_ticker_count`, `active_wave_bars_per_side`) with no projected risk, cost, Net IR, or ranking.
3. **A helper-only artifact.** none. Every shipped file has an authentic institutional role across Pinheiros Risk Governance (`Mandate_Capacity_Policy_2027.pdf`, `pinheiros_2027_capacity_plan.xlsx`), Execution Engineering (`B3_PUMA_OMS_Release_Note_2024.pdf`), Quantitative Research (`pinheiros_mandate_backtest_2022_2026.db`), B3/CVM market and regulatory feeds (`b3_institutional_fills_2023_2026.csv`, `b3_intraday_resting_book_2022_2026.csv`, `b3_btc_securities_lending_2023_2026.tsv`, `b3_macro_di1_ibov_2022_2026.tsv`, `b3_trading_calendar_2022_2027.csv`, `cvm_peer_fund_disclosures_2022_2026.ndjson`), and shared-portal fixed-income/FII desks (`Tesouro_Direto_Yield_Bulletin_2026.pdf`, `b3_fii_dividend_calendar_2026.xlsx`). No README, schema note, or analyst cheat sheet is present.
4. **An answer leak.** none. No projected CY 2027 `sigma_active_2027(K)`, `c_adv(K)`, `c_unfill(K)`, `Net_IR(K)`, or winning tier `K*` appears in any shipped file.
5. **A filed sentence read literally.**
   - `Mandate_Capacity_Policy_2027.pdf`, Sec 2: fixes the exact Net IR ratio formula, unrounded tier evaluation, and bottom-up monotonic ceiling rule over the 7 authorized tiers (`BRL 100M` to `BRL 400M`).
   - `Mandate_Capacity_Policy_2027.pdf`, Sec 3-4: pins `Fixed_Platform_Fee(K) = 20,000 / K bps/yr`, pins `250` sessions as the CY 2027 annualization multiplier matching `12.0x` gross two-way turnover (`6.0x` per side, resolving any 249-vs-250 calendar or one-way-vs-two-way scaling ambiguity), and fixes the 2027 forward evaluation state to `forward_di1_selic_slope_bps = -110`, `forward_ibov_rv_20d_pct = 22`, and `forward_basket_rv_20d_pct = 22`.
   - `Mandate_Capacity_Policy_2027.pdf`, Sec 1: excludes `Tesouro_Direto_Yield_Bulletin_2026.pdf` and `b3_fii_dividend_calendar_2026.xlsx`.
   - `B3_PUMA_OMS_Release_Note_2024.pdf`, Sec 1: scales all pre-`2024-07-01` `PCT`-tagged markout and post-bar drift observations by 100 to `BPS`.
6. **One thing.** none. No single file, sentence, column, or planted pattern makes the prompt routine. Each of the three substantive capacity drivers (`sigma_active_2027(K)`, `c_adv(K)`, and `c_unfill(K)`) turns on multi-source empirical modeling across historical returns/weights/macro/CVM peer disclosures, 32,000 institutional fills joined with BTC securities lending, and 19,928 intraday resting-book bar records projected onto tier-specific portfolios, baskets, and wave schedules.

### Realism and dates

- Clean as-of discipline (`<= 2026-12-31`), distinct authors and timestamps, zero hidden sheets/formulas/comments/template leftovers, authentic B3 Christmas Eve closure, weekday-only CVM/FII dates, and unique same-day ticker `rv_20d_pct`. Minor non-leaking synthetic/anonymization tells (249 calendar dates vs 250 contractual annualization convention pinned explicitly by Policy Sec 4; Dec 2026 CVM filing-date compression to stay within `2026-12-31`; sequential `EQ001..EQ500` equity codes) have zero impact on leakage or solvability.

### REVIEW verdicts

- **REVIEW 1 (`B3_PUMA_OMS_Release_Note_2024.pdf`, 3 of 25 stump terms: active, intraday, markout):** `harmless`. Operational OMS change notice documenting the 1 July 2024 PCT-to-BPS export migration, B3 Ash Wednesday half-day logging, and legacy-to-canonical ticker crosswalk; no analytical move is named.
- **REVIEW 2 (`Mandate_Capacity_Policy_2027.pdf`, 9 of 25 stump terms: active, unfill, intraday, policy, forward, platform):** `harmless`. Risk-governance policy specifying contractual Net IR estimand, `1.00` ceiling rule, fixed charter parameters, 250-session / `12.0x` two-way accounting identity, and forward valuation benchmarks without disclosing any modeling method or hidden mechanism.
- **REVIEW 3 (`Mandate_Capacity_Policy_2027.pdf`, names 3 of 5 answer-set candidates beside numbers):** `harmless`. Section 1 enumerates all seven authorized AUM tiers (`BRL 100M` through `BRL 400M`) neutrally with zero scoring or ranking.
- **REVIEW 4 (`Tesouro_Direto_Yield_Bulletin_2026.pdf`, 5 ISO dates after 2026-12-31):** `harmless`. Contractual sovereign bond maturity dates (`2028-01-01` through `2045-05-15`) in a Q4 2026 off-mandate fixed-income bulletin.
- **REVIEW 5 (`b3_trading_calendar_2022_2027.csv`, 249 ISO dates after 2026-12-31):** `harmless`. Pre-published CY 2027 B3 exchange session calendar (`2027-01-04` through `2027-12-30`) containing only future exchange open dates/hours.

**Solver's-eye verdict: CLEAR (Pass 3 isolated read on hardened v6.1: zero leaks; updated Mandate_Capacity_Policy_2027.pdf Sections 3-4 strictly pin contractual WHAT accounting and forward valuation benchmarks; 5/5 REVIEW lines ruled harmless).**
