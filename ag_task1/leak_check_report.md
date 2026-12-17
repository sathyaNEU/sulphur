# leak check, ag_task1

**Verdict: REVIEW.** 12 files read, 23 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: active, missed, variance, unfill, shortcut, strictly, intraday, fragility, forward, static, single, verified, result, balances, volatility, variant, markout, architecture, platform, rigorous, advsel, policy, method, peer-fund, placebo

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `B3_PUMA_OMS_Release_Note_2024.pdf`: 3 of 25 stump-paragraph terms appear (active, intraday, markout); read whether the document names the move
- **REVIEW** `Mandate_Capacity_Policy_2027.pdf`: 8 of 25 stump-paragraph terms appear (active, unfill, intraday, forward, volatility, markout); read whether the document names the move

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

1. **A method or step announced.**
   - `Mandate_Capacity_Policy_2027.pdf`, Sec. 1 (explicit exclusion of both distractor domains & annualization window): `"The trustees authorize seven discrete AUM capacity tiers: BRL 100M, BRL 150M, BRL 200M, BRL 250M, BRL 300M, BRL 350M, and BRL 400M. All projections are valued as of 31 December 2026 under the official CY 2027 B3 annualization convention of 250 trading sessions."` and `"External Brazilian sovereign fixed-income bulletins (Tesouro Direto) and listed real-estate fund (FII) dividend schedules circulated on the shared research portal lie outside this equity mandate and are excluded from all capacity calculations."`
   - `Mandate_Capacity_Policy_2027.pdf`, Sec. 2 (scoring metric & decision rule): `"Net_IR(K) = [ Gross_Alpha_Charter - Adverse_Selection_Drag(K) - Unfilled_Order_Drag(K) - Fixed_Platform_Fee(K) ] / Active_Volatility_2027(K)"` and `"Binding Ceiling Rule: Commit to the highest authorized tier K* such that projected CY 2027 Net_IR(K) meets or exceeds the inclusive minimum mandate floor of 1.00 at K* and at every lower authorized tier (all K <= K*). Tiers are evaluated on unrounded Net_IR(K) values."`
   - `Mandate_Capacity_Policy_2027.pdf`, Sec. 4 (component list & forward conditioning covariates): `"Each tier's CY 2027 capacity assessment must quantify three forward components in annualized bps/yr of AUM consistent with the target portfolio allocations, execution baskets, and intraday trading schedules filed in the CY 2027 capacity plan: (i) projected 2027 annualized active return volatility sigma_active_2027(K); (ii) projected 2027 post-fill five-minute adverse-selection markout drag c_adv(K) at 6.0x annual gross turnover; and (iii) projected 2027 intraday unfilled-order opportunity drag c_unfill(K) across the tier's scheduled buy and sell execution waves. Fixed platform overhead scales inversely with AUM as 20,000 / K bps/yr. CY 2027 forward active-risk and execution-cost projections evaluate equity volatility and rate-curve slope at the year-end forward benchmarks filed in pinheiros_2027_capacity_plan.xlsx."` *(Pins scoring estimands and year-end forward benchmarks without naming any modeling method.)*
   - `B3_PUMA_OMS_Release_Note_2024.pdf`, Secs. 1-3 (data-cleaning adjustments): `"Downstream analytics combining pre-cutover and post-cutover records must standardize all PCT-tagged entries by multiplying by 100 so every price-move observation is expressed in basis points (BPS)."`, `"On Ash Wednesday half-sessions, the resting-book exporter logs only afternoon intervals 5 through 8, and per Pinheiros desk operating procedure, multi-bar systematic child-order wave schedules are suspended with zero submitted order quantity."`, and `"Following corporate restructurings or share-class conversions, B3 reassigns affected tickers; the authoritative crosswalk from legacy tickers to current canonical equity identifiers is maintained in the internal mandate research database."`

2. **Candidates already ranked.**
   - `none`

3. **A helper-only artifact.**
   - `none` (every file carries a plausible organizational role).

4. **An answer leak.**
   - `none`

5. **A filed sentence read literally.**
   - `Mandate_Capacity_Policy_2027.pdf` Secs. 1-4 literally fix the four-term `Net_IR(K)` formula, the inclusive `>= 1.00` unrounded monotonic ceiling rule across all `K <= K*`, the `250` B3 annualization convention, exact `20,000 / K` bps/yr platform fee, evaluation at the year-end forward benchmarks filed in `pinheiros_2027_capacity_plan.xlsx` (`-110`, `22`, `22`), and exclusion of Tesouro Direto and FII schedules.
   - `B3_PUMA_OMS_Release_Note_2024.pdf` Secs. 1-3 literally fix the `x 100` standardization for pre-`2024-07-01` `PCT`-tagged rows, suspension of multi-bar waves on Ash Wednesday half-sessions, and remapping of legacy tickers via `b3_ticker_migrations` in `pinheiros_mandate_backtest_2022_2026.db`.

6. **One thing.**
   - **No single thing** makes most of the prompt routine: the three required forward components (`sigma_active_2027(K)`, `c_adv(K)`, and `c_unfill(K)`) reside in separate datasets and require independent multi-table empirical modeling rather than a single field, code, or stated formula.

### Realism and dates

- Clean container metadata and distinct authors/timestamps (`LibreOffice 7.6` in 2024 vs. `24.2` in 2026), zero hidden sheets/formulas/comments/template leftovers, authentic B3 Christmas Eve closure, weekday-only CVM/FII dates, and unique same-day ticker `rv_20d_pct`. Minor synthetic-data notes (e.g., Dec 2026 `FINAL_AUDITED` dated `2026-12-30` to stay `<= 2026-12-31` as-of, 249 calendar sessions vs. 250 contractual annualization convention, static `lender_pool_shares` across 48 months) are non-leaking and do not compromise any analytical step.

### REVIEW verdicts

1. `B3_PUMA_OMS_Release_Note_2024.pdf` (`active, intraday, markout`): **`harmless`** - routine Execution Systems Engineering documentation of the July 2024 `PCT`-to-`BPS` cutover, intraday session intervals, and active ticker conventions; does not name any analytical move.
2. `Mandate_Capacity_Policy_2027.pdf` (`active, unfill, intraday, forward, volatility, markout`): **`harmless`** - investment risk governance policy defining the mandate's binding `Net_IR(K)` estimand components and forward valuation benchmarks without naming any underlying econometric mechanism.
3. `Mandate_Capacity_Policy_2027.pdf` (3 of 5 answer-set candidates beside numbers): **`harmless`** - Sec. 1 merely lists the seven authorized AUM tiers (`BRL 100M..400M`) in ascending order without scoring or ranking them.
4. `Tesouro_Direto_Yield_Bulletin_2026.pdf` (5 ISO dates after `2026-12-31`): **`harmless`** - contractual future maturity dates of sovereign bond series quoted in a 15 December 2026 bulletin, not post-2026 observations.
5. `b3_trading_calendar_2022_2027.csv` (249 ISO dates after `2026-12-31`): **`harmless`** - pre-published CY 2027 B3 exchange trading-calendar dates issued prior to year-end for forward planning, not post-2026 realized market data.

**Solver's-eye verdict: CLEAR (0 leaks; 5/5 REVIEW lines ruled harmless).**
