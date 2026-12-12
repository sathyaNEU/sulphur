# ag_task1 (v4): Telok Ayer Endowment Foundation 2027 Volatility-Overlay Mandate Selection

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Equatorial Dynamic Corridor | top-k | -11.58 | 0.204 | -7.255 | -6.85 | -7.131 | S3 |
| Harbour Dispersion Overlay | top-k | -10.03 | 0.38 | -14.11 | -12.27 | -13.73 | S1 |
| Marina Variance Shield | top-k | -12.91 | 0.229 | -8.54 | -8.367 | -8.41 | S2 |
| Shenton Tail Protector | top-k | -11.94 | 0.229 | -10.82 | -10.59 | -10.71 | forced |
| Straits Calendar Collar | top-k | -12.66 | 0.381 | -7.691 | -7.537 | -7.596 | forced |

| Run route | Call | Equatorial Dynamic Corridor | Harbour Dispersion Overlay | Marina Variance Shield | Shenton Tail Protector | Straits Calendar Collar |
|---|---|---|---|---|---|---|
| cutoff | wrong | -10.94 | -12.76 | -9.606 | -11.69 | -8.792 |
| generous | wrong | -35.73 | -22.7 | -15.17 | -16.09 | -20.17 |
| hedge | wrong | -9.442 | -12.08 | -10.73 | -11.39 | -10.33 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Harbour | Step1 | 2.103 | 2.074 to 2.14 | moves | - | - | lost |
| S1_Straits | Step1 | 5.689 | 5.58 to 5.843 | moves | - | - | lost |
| S2_Harbour | Step2 | 0.8605 | 0.8405 to 0.9471 | - | moves | - | lost |
| S2_Marina | Step2 | 7.044 | 6.888 to 7.098 | - | moves | - | lost |
| S3_Equatorial | Step3 | 8.567 | 8.401 to 8.847 | - | - | moves | lost |
| S3_Harbour | Step3 | 2.12 | 1.997 to 2.601 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 22 |
| hedge run route | wrong | 10 |

CORE PASS level 5  ag_task1
```

Unobserved part: Each binding December 2026 volatility-overlay proposal's total projected 2027 economic cost (`Total_Cost = Fixed_Fee + VarCarry + SkewBasis + FeedDrag`, in SGD millions, passed to `corelib` as negative cost so `top_k k=1` picks lowest total cost) on Telok Ayer Endowment Foundation's SGD 480 million equity endowment. No shipped record observes (1) 2027 realized variance over each proposal's contracted 2027 date windows once floating Lunar New Year, MAS Monetary Policy Statement, and semi-annual index-rebalance jump dates shift across the 53-ISO-week 2026 boundary, (2) 2027 portfolio skew-basis cost at Q4 2026 entering dealer-gamma positioning and the 31 Dec 2026 SORA-SOFR forward strip, or (3) total 2027 endowment-wide financial loss from live volatility-surface feed interruptions across all three downstream systems consuming the feed.

Instruments: (1) Daily Singapore equity-index realized variance (`sgx_daily_realized_variance_2021_2026.csv`, ~1,500 trading days) paired with an unlabelled 9-milestone market calendar (`asean_market_holidays_and_settlements_2021_2027.csv`); ISO-week and Fourier calendar grids read `Straits Calendar Collar` Step 1 at SGD 2.48M (vs golden SGD 5.69M) and `Harbour Dispersion Overlay` at SGD 5.01M (vs golden SGD 2.10M). (2) Constituent option skew-basis archive (`constituent_option_basis_2021_2026.csv`, 23,040 rows across 160 constituents x 144 semi-monthly dates) paired with an unmentioned quarterly dealer-gamma inventory ledger (`constituent_dealer_gamma_2021_2026.csv`, 3,840 rows) and 8 macro market curves (`macro_market_curves_2021_2026.csv`); pooled, sleeve-FE, and static-constituent regressions cancel the signed rate-carry slope to `t = -0.31`, reading `Marina Variance Shield` Step 2 at SGD 3.93M (vs golden SGD 7.04M) and `Harbour Dispersion Overlay` at SGD 3.77M (vs golden SGD 0.86M). (3) Market-data feed incident archive (`market_data_feed_incidents_2024_2026.csv`), a clean 2026 randomized shadow fallback pilot run solely on the collar-roll desk (`collar_roll_shadow_pilot_2026.csv`, 400 windows, ATE SGD 16.31k/hr matching natural Reader-1 outages at 16.02k/hr), intraday session delta-hedge fills (`delta_hedge_session_fills_2024_2026.csv`, 24,000 rows, Reader 2 = SGD 32.05k/hr), and T+1 settled clearinghouse variation margin calls (`ccp_variation_margin_ledger_2024_2026.csv`, 2,250 rows, Reader 3 = SGD 41.95k/hr, same-day alignment `t = -0.57`); relying on the RCT reads `Equatorial Dynamic Corridor` Step 3 at SGD 1.55M (vs golden SGD 8.57M).

Referee: Native-unit 2025-2026 held-out archive falsification suite across three observable statistics (`observes_target: false`, zero validation handle on any 2027 target): F1 2025-2026 10-day contract-window summed variance RMSE (golden `0.223` k vol^2 pts vs ISO-week `0.857` [`3.85x`], Fourier K=8 `0.992` [`4.46x`], flat mean `1.343` [`6.03x`]); F2 2025-2026 high-|S| constituent skew-basis RMSE (golden `14.49` bps vs pooled Sleeve-FE `56.85` bps [`3.92x`]); F3 2026 held-out 3-reader outage-day total financial loss RMSE (golden `SGD 13.51k` vs RCT-only `141.02k` [`10.44x`], R1+R2 missing T+1 CCP margin `79.78k` [`5.91x`]).

Strongest standard route: Fits HAR-RV with ISO-week seasonal indicators on daily realized variance (`Straits` 2.38M vs golden 5.69M; `Harbour` 4.63M vs golden 2.10M; refuted by F1 `3.85x`), fits separate per-sleeve OLS regressions on Asia VIX, `|S_t|`, and `S_t` without linking quarterly constituent dealer gamma (`Marina` 3.96M vs golden 7.04M; `Harbour` 3.74M vs golden 0.86M; refuted by F2 `3.92x`), and validates the 2026 collar-roll RCT against natural Reader-1 outages while dropping CCP margin on same-day `t = -0.57` (`Equatorial` 1.55M vs golden 8.57M; refuted by F3 `10.44x`). Places `Equatorial Dynamic Corridor` at SGD 7.13M and `Straits Calendar Collar` at SGD 7.60M while pushing `Harbour Dispersion Overlay` to SGD 13.73M, recommending `Equatorial Dynamic Corridor` (0/6 graded figures in band, 10/100 on the v6 rubric).

Said out loud: (S1) Daily realized variance jumps sit on floating Lunar New Year, MAS policy, and semi-annual rebalance dates rather than fixed ISO weeks; still leaves 4 dependent steps (conform mixed dates and deduplicate the 2021-2026 variance tape; screen all 9 unlabelled calendar milestones across `tau in {-1, 0, +1}` to separate the 3 jump-active events from 6 zero-jump holidays/rolls; decompose continuous diffusive variance from event jump profiles; and sum projected daily variance across each proposal's exact 2027 trading-date coverage windows scaled by variance notional). (S2) Constituent option skew sensitivity to the 12M rate-carry spread flips sign with quarterly net dealer gamma positioning; still leaves 4 dependent steps (deduplicate and unit-conform the 23,040-row constituent option-basis panel; link the 3,840-row quarterly dealer-gamma inventory ledger to compute normalized `g_{c,q}`; fit the signed `g_{c,q}*S_t` interaction alongside common `V_t` and `|S_t|`; and evaluate at Q4 2026 entering-2027 positioning and the 31 Dec 2026 forward strip weighted by each proposal's contracted sleeve weights). (S3) Production volatility-surface outages hit intraday delta-hedging and T+1 CCP variation margin in addition to the collar-roll shadow pilot; still leaves 4 dependent steps (verify Reader 1 RCT vs natural outages; align 24,000 intraday delta-hedge fills to exact `(trade_date, session_window, active_feed_tier)` incidents controlling for `notional * session_vol`; align 2,250 CCP variation margin calls to `T-1` business-day feed incidents controlling for `notional * prior_day_vol`; and apply the summed 3-reader hourly rate to each feed tier's stationary 3-year annual outage hours).

Worth: S1 worth SGD 2.90M on `Harbour Dispersion Overlay` (`7.6x` honest family spread `0.380M`, `S1_Harbour` band `2.04-2.17M`); S2 worth SGD 3.11M on `Marina Variance Shield` (`13.6x` honest spread `0.229M`, `S2_Marina` band `6.83-7.26M`); S3 worth SGD 7.02M on `Equatorial Dynamic Corridor` (`34.4x` honest spread `0.204M`, `S3_Equatorial` band `8.31-8.89M`). Nearest golden clearance of `Harbour Dispersion Overlay` (`SGD 10.03M`) over runner-up `Equatorial Dynamic Corridor` (`SGD 11.58M`) is `+1.55M` (`+1.346M` minimum across all `2,744` Cartesian combinations = `3.54x` max family spread).

Regimes: Three independent stumps on three disjoint axes (`when`, `who`, `what`) open distinct competing mandates and generate three completely distinct wrong Rank-1 calls on single drops: dropping S1 alone recommends `Straits Calendar Collar` (`SGD 9.45M` vs Harbour `12.94M`); dropping S2 alone recommends `Marina Variance Shield` (`SGD 9.80M` vs Harbour `12.95M`); dropping S3 alone recommends `Equatorial Dynamic Corridor` (`SGD 4.56M` vs Harbour `8.30M`); `Shenton Tail Protector` (`SGD 11.94M`) serves as the balanced benchmark enforcing two-sided over-correction bounds on S1 and S3.

Sharp: (S1) Calendar-grid models fit 2021-2026 smoothly and pass annual total backtests while smearing floating jumps across ISO weeks shifted by 2026's 53-week rollover; date-anchored continuous+jump estimation wins F1 by `3.85x-6.03x` and owns `S1_Straits` and `S1_Harbour`. (S2) Flow-blind pooled, sleeve-FE, and static-constituent panels find `t = -0.31` on `S_t` while fitting `V_t` and `|S_t|` smoothly; linking quarterly dealer gamma wins F2 by `3.92x` and owns `S2_Marina` and `S2_Harbour`. (S3) A clean 2026 randomized shadow pilot validated on natural Reader-1 outages (`16.31` vs `16.02k/hr`) plus zero same-day CCP correlation (`t = -0.57`) actively reassures single-reader pricing; multi-consumer session + T+1 estimation wins F3 by `10.44x` and owns `S3_Equatorial` and `S3_Harbour`.

Earns: Golden `100`; Step 1 / Step 2 / Step 3 lost alone `60 / 60 / 60`; any two hard steps lost `35 / 35 / 35` (`<= 45`, strictly under `40`); any single stump fixed alone on reflex `35 / 35 / 35` (`+25 <= 33.3`); reflex route `10`; rigorous standard route `10`; cutoff `10`; hedge `10`; generous `22`.

## Build brief

World: Telok Ayer Endowment Foundation (`org_family: foundation_or_funder`, Singapore, SGD), an independent Singaporean charitable endowment managing an SGD 480 million global-Asian equity portfolio. Ahead of its 1 January 2027 annual volatility-overlay contract renewal (`forcing_event: purchase_order_or_contract`, `forum: trustees_or_governors`), the Director of Endowment Risk and Derivatives evaluates five binding December 2026 dealer overlay proposals (`Harbour Dispersion Overlay`, `Shenton Tail Protector`, `Equatorial Dynamic Corridor`, `Marina Variance Shield`, `Straits Calendar Collar`; one withdrawn October 2026 RFP bid `Keppel Legacy Collar` excluded) to recommend the single lowest total projected 2027 economic cost mandate. Personas drawn with zero corpus overlap: Chandani Garg, Daksha Garde, Dhriti Upadhyay, Dipta Ganguly, Clifford Woodward, Ronald Simpson, Natasha Grant, Leslie Watkins.

Frozen: Seed `4109` and every generative parameter in `ag_task1/generator/core.py`: `MANDATES`, `SLEEVES`, `FEED_TIERS`, `FIXED_FEES`, `MANDATE_FEED`, `VAR_NOTIONAL`, `MANDATE_SLEEVE_WEIGHTS`, `ENDOWMENT_NOTIONAL_M = 480.0`, `PUBLIC_HOLIDAYS`, `build_calendar_events()`, `MANDATE_WINDOWS_2027`, `TRUE_EVENT_JUMPS`, `TRUE_ALPHA_SLEEVE`, `TRUE_GAMMA_V`, `TRUE_BETA_GAMMA = 0.72`, `TRUE_KAPPA_ABS_S = 0.11`, `S_fwd_2027 = 128.0`, `V_fwd_2027 = 18.5`, `TRUE_OUTAGE_HRS`, `TRUE_R1_PER_HR = 16.0`, `TRUE_R2_PER_HR = 32.0`, `TRUE_R3_PER_HR = 42.0`, all three golden estimators, all `2,744` Cartesian variants, the golden recommendation (`Harbour Dispersion Overlay` at `SGD 10.03M`), and the `25/25/25 + 15 REC + 10 IF` v6 rubric shape. Must maintain `0 / 6` house-template tells (zero hyphenated regional codes, zero `2027` Standard/Charter PDF, zero crosswalk, zero `DRAFT_2026` plan XLSX, zero `Step1/2/3` audit workbook).

Files: Pack ships 15 usable files across 3 categories (PDF, XLSX, CSV) including 2 large messy CSVs (`>23,000` rows each) and 3 unlabelled corporate distractors, with ZERO house-template tells:
1. `IC_Mandate_Selection_Brief.pdf` (1-page LibreOffice PDF, `decision_minute`, dated 18 Dec 2026): Investment Committee Mandate Evaluation Memo pinning all WHAT definitions (5 binding proposals vs withdrawn Oct 2026 bid, SGD 480M notional, 1 Jan-31 Dec 2027 window, additive SGD M identity `Fixed_Fee + VarCarry + SkewBasis + FeedDrag`, `Var_Notional * sum RV / 1,000`, Q4 2026 entering constituent positioning at 31 Dec 2026 closing forward strip, full endowment-level direct financial losses from live volatility-surface interruptions excluding IT staff overhead and flat fees already inside fixed fees, unique-ID deduplication, and bps basis). Zero method hints.
2. `Trading_Desk_Architecture_Note.pdf` (1-page LibreOffice PDF, `close_out_summary`, dated 12 Nov 2026): Neutral Quantitative Trading & Clearing Operations Briefing covering market-data pricing bus architecture across the four monitored feed tiers, Q2-Q3 2026 randomized shadow fallback exercise on collar-roll execution, four daily intraday delta-hedging windows (`AM_OPEN`, `MIDDAY`, `PM_EARLY`, `PM_CLOSE`), and T+1 morning CCP variation-margin settlement timing. Zero method hints.
3. `trustee_grant_committee_summary_2026.pdf` (1-page LibreOffice PDF, `unused_distractor`): 2026 philanthropic community grants & scholarships review; unrelated to derivatives pricing.
4. `dealer_overlay_proposals.xlsx` (openpyxl + `postprocess.py`, `shortlist_or_candidates`, NO `2027` in filename, NO `DRAFT_2026`, NO crosswalk): Tabs `Mandate_Terms` (5 `BINDING_DEC_2026` rows + 1 `WITHDRAWN` Oct 2026 row `Keppel Legacy Collar`), `Coverage_Windows` (exact 2027 `[start_date, end_date]` schedules per binding proposal), and `Sleeve_Weights` (contracted 2027 weights across the 8 equity sleeves).
5. `sgx_daily_realized_variance_2021_2026.csv` (~1,515 rows including ~1% duplicate export rows and mixed ISO / `DD-Mon-YYYY` dates, `primary_record`): Daily realized variance (`open_to_close_rv`, `overnight_gap_rv`, `total_rv`, `bipower_rv`, `iso_year`, `iso_week`, `daily_return_pct`, `index_turnover_sgd_m`).
6. `asean_market_holidays_and_settlements_2021_2027.csv` (84 rows, `calendar_or_closures`): 2021-2027 Singapore market holiday reopenings, MAS Monetary Policy Statement dates, semi-annual regional index rebalances, and quarterly futures rolls (9 unlabelled milestone types).
7. `constituent_option_basis_2021_2026.csv` (~23,280 rows including ~240 exact duplicate `obs_id` rows, mixed dates, and ~8% decimal-percentage rows flagged via `basis_unit = DECIMAL_PCT` vs `ANNUALIZED_BPS`, large messy CSV #1, `primary_record`): 160 equity constituents across 8 sleeves x 144 semi-monthly dates (2021-2026).
8. `constituent_dealer_gamma_2021_2026.csv` (3,840 rows, `second_grain_source`): Quarterly constituent dealer call/put open interest, `net_dealer_gamma_sgd_m`, and `market_cap_sgd_m` across 2021Q1-2026Q4 (including Q4 2026 entering-2027 snapshot).
9. `macro_market_curves_2021_2026.csv` (145 rows, `exogenous_long_record`): 144 semi-monthly historical dates (2021-2026) + 1 closing `2026-12-31` `FORWARD_STRIP_2027` row across 8 market series (`sora_overnight_pct`, `sofr_overnight_pct`, `sgs_10y_yield_pct`, `usd_sgd_spot`, `rate_carry_spread_bps`, `asia_equity_vix_idx`, `asean_ig_credit_oas_bps`, `brent_crude_usd`).
10. `market_data_feed_incidents_2024_2026.csv` (~365 rows, `event_timeline`): Monitored 2024-2026 volatility-surface feed interruptions across all 4 feed tiers (`incident_id`, `feed_tier`, `incident_date`, `session_window`, `duration_hours`, `incident_cause`, `feed_bus_status`).
11. `collar_roll_shadow_pilot_2026.csv` (400 rows, `test_or_trial_register`): Q2-Q3 2026 randomized 2-hour fallback shadow exercise on Reader 1 (collar-roll execution desk).
12. `collar_roll_session_executions_2024_2026.csv` (3,000 rows, `second_grain_source`): Natural production collar-roll session executions across 2024-2026 allowing direct cross-validation of the RCT ATE (`16.31` vs `16.02k/hr`).
13. `delta_hedge_session_fills_2024_2026.csv` (~24,220 rows including ~220 exact duplicate `fill_id` rows and mixed dates, large messy CSV #2, `primary_record`): 750 trading days x 4 intraday sessions x 8 equity sleeves recording `fill_id`, `trade_date`, `session_window`, `sleeve_name`, `active_feed_tier`, `hedge_notional_sgd_m`, `session_rv_pct`, `realized_hedge_slippage_sgd_k`.
14. `ccp_variation_margin_ledger_2024_2026.csv` (2,250 rows, `second_grain_source`): 750 business days x 3 clearing accounts settled T+1 morning (`margin_call_id`, `settlement_date`, `clearing_account`, `active_feed_tier`, `portfolio_notional_sgd_m`, `prior_day_vol_pct`, `variation_margin_addon_sgd_k`).
15. `singapore_office_utilities_2026.csv` (~365 rows) and `foundation_grant_disbursements_2026.xlsx` (~120 rows) (`unused_distractor` #2 and #3): Office utility bills and civic grant disbursements unrelated to derivatives pricing.

Never filed: Never mention or hint at ISO-week drift, 53-week rollover, floating event jump decomposition, dealer-gamma sign flip, 50/50 cancellation, single-reader RCT incompleteness, T+1 outage lag, or any statistical estimator (`HAR-RV`, `OLS`, `Huber`, `Bipower`, `WLS`) in any shipped PDF, XLSX, CSV, or prompt. Never rank proposals or file pre-computed 2027 costs in any input artifact. Never ship a README, data dictionary, crosswalk, or `DRAFT_2026` label.

Goldens: Two deliverables matching `prompt.txt` (`pptx+xlsx`, zero house-template tab names):
1. `telok_ayer_2027_overlay_cost_model.xlsx`: 6 authentic quantitative-derivatives tabs (`Mandate_Ranking`, `Variance_Carry_Forecast`, `Skew_Basis_Model`, `Feed_Outage_Cost`, `Backtest_Checks`, `Terms_And_Inputs`; ZERO `Step1/2/3`, ZERO `Falsif/Variant/Sensitiv/Rival/Routes` tab names!), 100% live Calc-cached formulas, zero formula errors, zero null cached values, `postprocess.py` shared-string container clean.
2. `telok_ayer_2027_overlay_ic_deck.pptx`: 6-slide Trustee Investment Committee deck opening on **Harbour Dispersion Overlay** (`SGD 10.03M`) with stacked-bar mandate ranking chart, Step 1 event-date variance decomposition, Step 2 dealer-gamma skew basis reversal, Step 3 three-consumer feed interruption bridge, and 2025-2026 held-out backtest & robustness summary.

Free: Realistic Singapore counterparty/trader IDs, benign operational noise fields (`clearing_member_code`, `quote_venue`, `desk_desk_ref`), visual chart palettes, and typography.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2027 contracted variance-carry cost (SGD M) by mandate | hard | S1 | Projected 2027 VarCarry (SGD M): Straits Calendar Collar 5.69 (band 5.52 to 5.86), Harbour Dispersion Overlay 2.10 (2.04 to 2.17), Marina 2.69, Shenton 2.67, Equatorial 1.55 | 25 |
| Independent step 2: Projected 2027 forward skew-basis cost (SGD M) by mandate | hard | S2 | Projected 2027 SkewBasis (SGD M): Marina Variance Shield 7.04 (band 6.83 to 7.26), Harbour Dispersion Overlay 0.86 (0.83 to 0.95), Straits 3.85, Shenton 3.69, Equatorial 1.06 | 25 |
| Independent step 3: Projected 2027 three-consumer volatility-feed interruption cost (SGD M) by mandate | hard | S3 | Projected 2027 FeedDrag (SGD M): Equatorial Dynamic Corridor 8.57 (band 8.31 to 8.89), Harbour Dispersion Overlay 2.12 (2.00 to 2.61), Straits 2.12, Shenton 0.73, Marina 0.73 | 25 |

Pair test: Every graded figure is strictly block-diagonal in `core.py` (0 cross-step moves): losing S1 alone leaves every Step 2 and Step 3 figure 100% unchanged and flips the winner to `Straits Calendar Collar` (9.45M vs Harbour 12.94M); losing S2 alone leaves every Step 1 and Step 3 figure 100% unchanged and flips the winner to `Marina Variance Shield` (9.80M vs Harbour 12.95M); losing S3 alone leaves every Step 1 and Step 2 figure 100% unchanged and flips the winner to `Equatorial Dynamic Corridor` (4.56M vs Harbour 8.30M). Pairs lost: `S1+S2` -> `Marina Variance Shield` (35/100); `S1+S3` -> `Equatorial Dynamic Corridor` (35/100); `S2+S3` -> `Equatorial Dynamic Corridor` (35/100).

Combine: Sum each mandate's filed fixed structuring fee plus its three independent projected 2027 cost components (`Fixed_Fee + VarCarry + SkewBasis + FeedDrag`, exact arithmetic, not separately graded) to rank all five binding proposals (`Harbour 10.03M`, `Equatorial 11.58M`, `Shenton 11.94M`, `Straits 12.66M`, `Marina 12.91M`) and select the single lowest-cost mandate: **Harbour Dispersion Overlay** (`15 pts` REC, graded on the call and what it rejects only).

Points shape: Three all-hard independent steps at `25 / 25 / 25` (total `75`, each `20 to 30`, 2 criteria per step at `12.5 pts` each, largest item `12.5 < 20`), Final Recommendation `15`, instruction following `10`. One hard step lost alone earns `60`; any two hard steps lost earn `35` (`<= 45`, strictly under `40`); reflex, rigorous, cutoff, and hedge routes earn `10`; generous earns `22`.

## Alternative paths

Valid routes: All `2,744` Cartesian combinations (`14 Step-1 x 14 Step-2 x 14 Step-3`) of defensible estimators reach the exact call (**Harbour Dispersion Overlay**) with `0` flips and `+1.346 SGD M` minimum clearance (`3.54x` max variant spread): (1) Step 1 harmonic/2nd-Fourier/flat/monthly continuous + event OLS, saturated 9-event OLS, Huber, WLS, Ridge, bipower-variation decomposition, iterated HAR-RV-CJ, 4y/5y rolling windows, nonparametric median and trimmed-mean jumps (`Harbour` 2.07-2.14M, `Straits` 5.58-5.84M); (2) Step 2 Sleeve-FE OLS, Constituent-FE within-OLS, per-sleeve slopes on `g*S_t`, quadratic `S^2`, Huber, saturated `S+g+g*S`, `sign(g)*S`, asymmetric `g+/g-`, 3y/4y recent windows, market-cap WLS, Ridge, all-macro controls, and quarterly panel OLS (`Harbour` 0.84-0.95M, `Marina` 6.89-7.10M); (3) Step 3 RCT OLS, RCT diff-in-means, natural Reader-1 OLS, pooled RCT+natural Reader 1, 24k vs session-summed Reader 2, within-day matched Reader 2, account vs day-summed T+1 Reader 3, Huber robust, matched neighbor-day Reader 3, and 2y/3y stationary outage hours (`Harbour` 2.00-2.60M, `Equatorial` 8.40-8.85M).

Wrong approaches: (1) ISO-week seasonal, HAR-RV+ISO-week, plain HAR-RV, calendar-month, Fourier K=8 Prophet, or pooled all-9 holiday variance models underprice `Straits Calendar Collar` (`2.48M` vs `5.69M`) and overprice `Harbour` (`5.01M` vs `2.10M`), recommending `Straits Calendar Collar` (`9.45M` vs `12.94M`); refuted by F1 (`3.85x-6.03x` worse 2025-2026 contract-window RMSE). (2) Pooled Sleeve-FE, per-sleeve no-gamma, static constituent slopes, flow-blind nonlinear, or historical-average-gamma models miss rotating 50/50 dealer-gamma cancellation (`pooled S t = -0.31`), underpricing `Marina Variance Shield` (`3.93M` vs `7.04M`) and overpricing `Harbour` (`3.77M` vs `0.86M`), recommending `Marina Variance Shield` (`9.80M` vs `12.95M`); refuted by F2 (`3.92x` worse 2025-2026 high-|S| RMSE). (3) Pricing volatility-feed outage drag solely from the 2026 collar-roll RCT (`16.31k/hr`), stopping after same-day CCP checks (`t = -0.57`), or adding Reader 2 while missing T+1 Reader 3 (`48.36k/hr`) underprices `Equatorial Dynamic Corridor` (`1.55M` or `4.59M` vs `8.57M`), recommending `Equatorial Dynamic Corridor` (`4.56M` or `7.60M`); refuted by F3 (`10.44x` / `5.91x` worse 2026 3-reader outage-day loss RMSE).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Projected 2027 event-date-anchored variance-carry cost (`Straits` 5.69M, `Harbour` 2.10M, `Marina` 2.69M, `Shenton` 2.67M, `Equatorial` 1.55M) | forecasting | `IC_Mandate_Selection_Brief.pdf` Sec 2.1, `dealer_overlay_proposals.xlsx`, F1 (`3.85x`) | Straits 5.52 to 5.86; Harbour 2.04 to 2.17 (3% floor) | method shortcut: fits HAR-RV + ISO-week or Fourier calendar-grid variance (`N48`, `L85`, `L100`), putting Straits at 2.48M and Harbour at 5.01M | - | Step 1 result (25 pts) |
| R2 | Projected 2027 dealer-gamma-signed forward skew-basis cost (`Marina` 7.04M, `Harbour` 0.86M, `Straits` 3.85M, `Shenton` 3.69M, `Equatorial` 1.06M) | modeling | `IC_Mandate_Selection_Brief.pdf` Sec 2.2, `macro_market_curves_2021_2026.csv`, F2 (`3.92x`) | Marina 6.83 to 7.26; Harbour 0.83 to 0.95 (3% floor) | method shortcut: fits pooled, per-sleeve, or static-constituent panel on macro curves without quarterly dealer gamma (`L130`, `L24`, `L10`), putting Marina at 3.93M and Harbour at 3.77M | independent: constituent_option_basis_2021_2026.csv, constituent_dealer_gamma_2021_2026.csv, macro_market_curves_2021_2026.csv | Step 2 result (25 pts) |
| R3 | Projected 2027 three-consumer volatility-feed interruption cost (`Equatorial` 8.57M, `Harbour` 2.12M, `Straits` 2.12M, `Shenton` 0.73M, `Marina` 0.73M) | causal-reasoning | `IC_Mandate_Selection_Brief.pdf` Sec 2.3, `Trading_Desk_Architecture_Note.pdf`, F3 (`10.44x`) | Equatorial 8.31 to 8.89; Harbour 2.00 to 2.61 (3% floor) | dismissed own evidence: applies validated 2026 collar-roll RCT (16.31k/hr) and drops CCP margin on same-day t=-0.57 (`L03`, `L115`, `L73`), putting Equatorial at 1.55M and Harbour at 0.38M | independent: market_data_feed_incidents_2024_2026.csv, collar_roll_shadow_pilot_2026.csv, delta_hedge_session_fills_2024_2026.csv, ccp_variation_margin_ledger_2024_2026.csv | Step 3 result (25 pts) |
| R4 | Three-consumer per-degraded-hour cost attribution (`R1 Collar-Roll 16.31k/hr`, `R2 Delta-Hedging 32.05k/hr`, `R3 T+1 CCP Margin 41.95k/hr`; total `90.31k/hr`) | decomposition-attribution | `collar_roll_shadow_pilot_2026.csv`, `delta_hedge_session_fills_2024_2026.csv`, `ccp_variation_margin_ledger_2024_2026.csv` | +/- 4% per reader across 14 Step-3 variants | narrow look: inspects only the single-desk 2026 shadow experiment (`16.31k/hr`) or adds R2 while missing T+1 CCP margin | R3 | Step 3 supporting |
| R5 | Held-out 2025-2026 native-unit falsification diagnostics F1 (`0.223` vs `0.857`, `3.85x`), F2 (`14.49` vs `56.85` bps, `3.92x`), F3 (`13.51k` vs `141.02k`, `10.44x`) | validation | Observable 2025-2026 held-out archive statistics (zero 2027 target observation) | F1 >= 3.0x, F2 >= 3.0x, F3 >= 5.0x | self-confirming check: validates ISO-week annual totals, pooled R^2 on V_t/|S_t|, and natural Reader-1 RCT match (`16.31` vs `16.02`) without cross-grain out-of-sample tests | R1, R2, R3 | supporting check |
| R6 | Final 2027 mandate recommendation: **Harbour Dispersion Overlay** (`SGD 10.03M`, lowest total economic cost, `+1.55M` ahead of Equatorial `11.58M`, Shenton `11.94M`, Straits `12.66M`, Marina `12.91M`) | synthesis | `IC_Mandate_Selection_Brief.pdf` Sec 1 additive SGD M lowest-cost rule | exact named option (`Harbour Dispersion Overlay`) | unfinished chain: combines hurried cost streams and recommends `Equatorial Dynamic Corridor` (7.13M vs Harbour 13.73M) | R1, R2, R3 | Final Recommendation (15 pts) |

Carry-forward: Step 1 owns R1 (`S1_Straits`, `S1_Harbour`), moved only by S1; Step 2 owns R2 (`S2_Marina`, `S2_Harbour`), moved only by S2; Step 3 owns R3 (`S3_Equatorial`, `S3_Harbour`) and supporting R4, moved only by S3; R6 is the Final Recommendation (`15 pts`, call only, Combine total never graded); R5 sits in supporting verification.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Step 1 event-date variance-carry forecast | Missed | Missed | Right |
| R2 Step 2 dealer-gamma forward skew-basis forecast | Missed | Missed | Right |
| R3 Step 3 three-consumer feed-interruption cost | Missed | Missed | Right |
| R4 Three-consumer per-hour cost attribution | Missed | Missed | Right |
| R5 Held-out archive falsification F1-F3 | Missed | Partly | Right |
| R6 Final 2027 volatility-overlay recommendation | Missed | Missed | Right |
| Roughly | 0 of 6 | 0.5 of 6 | 6 of 6 |

Measured by: `.claude/skills/stumping/effort.py` on `ag_task1/generator/effort.json`
Largest single hint: Naming any single mechanism rescues at most 1 of 6 results (`<= 25 pts`, total `<= 35/100` and wrong recommendation; every coded 1-step shortcut keeps `0%` of its step and misses the call).
Pair estimate: `10` on the v6 rubric under the reflex/rigorous standard pass (`35` even if a frontier solver cracks one hard step unprompted; target `<= 45`, house goal `< 40`, bar `< 50`).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Proposal perimeter and withdrawn RFP draft | 5 `BINDING_DEC_2026` proposals vs including withdrawn Oct 2026 `Keppel Legacy Collar` | 5 `BINDING_DEC_2026` proposals only | `prompt.txt` limits the award to binding December 2026 proposals; `IC_Mandate_Selection_Brief.pdf` Sec 1 names all five and excludes withdrawn drafts |
| SF2 | Endowment notional base | Fixed `SGD 480.0 million` across all proposals vs historical average NAV | Fixed `SGD 480.0 million` | `prompt.txt` ("on the SGD 480 million equity endowment") and `IC_Mandate_Selection_Brief.pdf` Sec 1 |
| SF3 | Evaluation window and data cutoff | Calendar year `1 Jan-31 Dec 2027` from closed archives through `31 Dec 2026` vs fiscal year | Calendar year 2027, cutoff 31 Dec 2026 | `prompt.txt` and `IC_Mandate_Selection_Brief.pdf` Sec 2 |
| SF4 | Total economic cost combination identity | Additive `Fixed_Fee + VarCarry + SkewBasis + FeedDrag` (undiscounted SGD M) vs discounted PV | Additive undiscounted SGD M | `IC_Mandate_Selection_Brief.pdf` Sec 2 |
| SF5 | Variance-carry scaling convention | `Var_Notional_m * sum_{t in W_m} RV_t / 1,000` over contracted dates vs annual average | Exact contracted-window sum scaled by `Var_Notional_m / 1,000` | `IC_Mandate_Selection_Brief.pdf` Sec 2.1 and `dealer_overlay_proposals.xlsx` |
| SF6 | Entering-2027 constituent positioning and forward strip | Q4 2026 (`2026Q4`) constituent dealer gamma valued at `31 Dec 2026` closing 2027 forward strip vs historical average | Q4 2026 positioning at 31 Dec 2026 forward strip (`S=+128 bps`, `V=18.5`) | `IC_Mandate_Selection_Brief.pdf` Sec 2.2 |
| SF7 | Volatility-surface feed interruption cost scope | Full endowment-level trading, hedging, and clearing direct losses vs single-desk collar-roll only | Full endowment-level direct financial losses (excluding IT staff overhead and flat vendor fees inside fixed fees) | `IC_Mandate_Selection_Brief.pdf` Sec 2.3 |
| SF8 | CCP variation-margin settlement timing | `T+1` business-day morning settlement against prior-day marks vs same-day `T` | `T+1` morning settlement (`incident_date == prev_business_day(settlement_date)`) | `Trading_Desk_Architecture_Note.pdf` Sec 3 (factual clearing timing) + F3 (`same-day t = -0.57` vs `T+1 t > 35`) |
| SF9 | Step 1 continuous+jump estimator family | Harmonic/Fourier/flat/monthly OLS, bipower split, iterated HAR-RV-CJ, Huber, WLS, Ridge, 4y/5y, median/trimmed | Continuous harmonic + screened floating event jumps OLS | All 14 date-anchored variants file `Harbour Dispersion Overlay` (`<= 0.16M` spread); ISO-week/Fourier ruled out by F1 (`3.85x-6.03x`) |
| SF10 | Step 2 dealer-gamma skew estimator family | Sleeve-FE OLS, Constituent-FE, per-sleeve `g*S`, quadratic `S^2`, Huber, saturated, `sign(g)*S`, asymmetric, 3y/4y, WLS, Ridge, macro controls, quarterly panel | Sleeve-FE OLS on `V_t + |S_t| + g_{c,q}*S_t` | All 14 gamma-signed variants file `Harbour Dispersion Overlay` (`<= 0.23M` spread); flow-blind models ruled out by F2 (`3.92x`) |
| SF11 | Step 3 multi-consumer outage rate and hours family | RCT vs natural R1, 24k vs session-summed R2, matched vs OLS/Huber, 2y vs 3y stationary hours | RCT OLS R1 + 24k session OLS R2 + T+1 OLS R3 on 3y stationary hours | All 14 three-reader variants file `Harbour Dispersion Overlay` (`<= 0.45M` spread); RCT-only and R1+R2 ruled out by F3 (`10.44x` / `5.91x`) |
| SF12 | Tie-breaking and rounding path | Unrounded SGD M ranking (display 2 decimals) vs rounded sum | Unrounded SGD M ranking (`Harbour` 10.03M vs `Equatorial` 11.58M) | Same call (`+1.55M` gap = `>150x` display precision; `+1.346M` min Cartesian) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Endowment notional (`ENDOWMENT_NOTIONAL_M`) | SGD 480.0 million | `prompt.txt` and `IC_Mandate_Selection_Brief.pdf` Sec 1 |
| As-of cutoff and evaluation year | 2026-12-31; calendar year 2027 (1 Jan-31 Dec 2027) | `prompt.txt` and `IC_Mandate_Selection_Brief.pdf` Sec 2 |
| Proposal fixed fees (`FIXED_FEES`), variance notionals (`VAR_NOTIONAL`), feed tiers, coverage windows, and sleeve weights | 5 binding proposals (`Harbour` 4.95M, `Shenton` 4.85M, `Equatorial` 0.40M, `Marina` 2.45M, `Straits` 1.00M) | `dealer_overlay_proposals.xlsx` (`Mandate_Terms`, `Coverage_Windows`, `Sleeve_Weights`) |
| 2021-2027 Singapore market holidays and 9 floating calendar milestone dates | 84 calendar rows including 2026 53-ISO-week year and 2027 shifted LNY/MAS/Rebal dates | `asean_market_holidays_and_settlements_2021_2027.csv` |
| 31 Dec 2026 closing 2027 forward strip (`S_fwd_2027`, `V_fwd_2027`) | `rate_carry_spread_bps = +128.0`, `asia_equity_vix_idx = 18.5` | `macro_market_curves_2021_2026.csv` (`FORWARD_STRIP_2027` row) |
| Q4 2026 entering-2027 constituent dealer-gamma inventory (`g_cq[:, 23]`) | 160 constituents across 8 sleeves (long-gamma sleeves `+0.74 to +0.80`, short-gamma `-0.76 to -0.82`) | `constituent_dealer_gamma_2021_2026.csv` (`quarter == 2026Q4`) |
| Step 1 continuous + event-jump parameters | Unconditional continuous ~185 vol^2/day; 3 active jump profiles (`LNY_REOPEN`, `MAS_MPS_RELEASE`, `REGIONAL_INDEX_REBAL`, day-0 `t = 112-153` vs 6 inactive `abs(t) <= 0.7`) | Estimated from `sgx_daily_realized_variance_2021_2026.csv` and `asean_market_holidays_and_settlements_2021_2027.csv`; measured 14-variant spread <= SGD 0.16M |
| Step 2 dealer-gamma skew slopes (`beta_gamma`, `gamma_V`, `kappa_abs_S`) | `beta_gamma = 0.7219` bps/(g*bps), `gamma_V = 3.40`, `kappa_abs_S = 0.11` | Estimated from `constituent_option_basis_2021_2026.csv`, `constituent_dealer_gamma_2021_2026.csv`, and `macro_market_curves_2021_2026.csv`; measured 14-variant spread <= SGD 0.23M |
| Step 3 three-reader hourly outage costs and stationary annual tier hours | `R1 = 16.31k/hr` (nat `16.02k`), `R2 = 32.05k/hr`, `R3 = 41.95k/hr` (total `90.31k/hr`); hours `8.1 / 23.5 / 47.9 / 94.9 h/yr` | Estimated from `collar_roll_shadow_pilot_2026.csv`, `delta_hedge_session_fills_2024_2026.csv`, `ccp_variation_margin_ledger_2024_2026.csv`, and `market_data_feed_incidents_2024_2026.csv`; measured 14-variant spread <= SGD 0.45M |

Variant battery: 2,744 variants across all three modelled layers (14 Step-1 date-anchored variance variants x 14 Step-2 dealer-gamma skew variants x 14 Step-3 three-consumer feed-outage variants), all 2,744 filing one answer (`Harbour Dispersion Overlay`) with 0 call flips and SGD 1.346M minimum clearance vs SGD 0.381M max variant spread (3.54x).

## Tried and rejected

- Architecture v1 (Zurich CHF clearinghouse liquidity stress, Dec 2026): pre-v6 schema with formula-signposted PDFs; retired without platform runs.
- Architecture v2 (Copenhagen EUR 6-sleeve equity deployment, Dec 10-11 2026): platform Response 1 (55m, 189 resources) scored `75/100` by cracking correlated-trial EB and 1D specialness hinge; retired.
- Architecture v3 (Edinburgh GBP 6-sleeve equity deployment, Dec 11 2026): passed Stage 4 locally (`CLEAR` + `DETERMINISTIC/APPROVE`), retired pre-push under the 2026-12-11 rules because Step 3 used closed strategy `OS-19` (`route_pre_emption`), Steps 1-2 overlapped approved-build families, and the pack matched `4/6` house-template tells.
- Candidate v4 prototype with `anchored_second_reading` on OTC IPV marks: rejected at stump screen because a single `groupby('verification_channel')` exposes the 3x gap immediately; replaced with `experiment_reaches_one_reader` (`0` builds in repo) hardened by session-grain delta-hedging vol controls and T+1 CCP margin settlement.

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: A forecast path with bands, plus its drivers (`forecast-bands-drivers`)
Weight: Modeling (`modeling`)
Data-native sentence: Selecting Telok Ayer Endowment Foundation's lowest-cost 2027 volatility-overlay mandate requires rebuilding daily variance across 2027 contract windows from floating event dates rather than 53-week-shifted ISO grids, recovering rotating opposite-signed dealer-gamma skew sensitivities across 160 equity constituents, and pricing live volatility-surface feed interruptions across all three consuming trading, hedging, and T+1 clearing systems rather than a single-desk shadow pilot.
People: Chandani Garg, Daksha Garde, Dhriti Upadhyay, Dipta Ganguly, Clifford Woodward, Ronald Simpson, Natasha Grant, Leslie Watkins (verified zero overlap across corpus).

## Deep reasoning

Task type: `volatility-derivatives-pricing` inside `quantitative-finance`, serving `forecasting` in `vocab.json` (zero prior builds in the entire repository).
Domain test: Every independent step estimates a native Singapore institutional derivatives pricing quantity in SGD millions (floating-event jump variance swaps across Singapore trading calendars, constituent dealer-gamma-signed option skew basis on the SORA-SOFR forward strip, and multi-consumer volatility-surface outage drag across collar rolling, intraday delta-hedging, and T+1 CCP variation margin); swapping derivatives pricing for clinics, farms, or buses destroys every mathematical model.
Swap: Replacing SGX realized variance windows, constituent dealer gamma open interest, SORA-SOFR forward carry, and CCP T+1 variation margin with non-financial nouns makes every pricing calculation incoherent.
Where the weight sits: Structural model specification and held-out validation across three disjoint derivatives archives governing one mandate ranking (`rank_n_name_one`).
Layer 1: Mixed ISO (`YYYY-MM-DD`) and `DD-Mon-YYYY` dates, ~1% exact duplicate export rows, basis-point vs decimal-percentage rows flagged by `basis_unit`, one withdrawn October 2026 RFP draft (`WITHDRAWN`), and three unlabelled corporate distractors (`trustee_grant_committee_summary_2026.pdf`, `singapore_office_utilities_2026.csv`, `foundation_grant_disbursements_2026.xlsx`); strictly non-deciding texture with zero crosswalk and zero `DRAFT_2026`.
Not one thing: Three disjoint archives on three distinct axes (`when`, `who`, `what`) each flip the ranking onto a different wrong mandate (`Straits Calendar Collar`, `Marina Variance Shield`, `Equatorial Dynamic Corridor`) and earn `25/25/25` independent rubric points.
One-fact test: The most helpful single sentence rescues at most 1 of 6 results, and every stump's coded 1-step post-hint shortcut (`one_fact_pooled_holidays`, `one_fact_avg_gamma`, `one_fact_r1_plus_r2_only`) misses the call and keeps `0%` of its own step.
Not semantics: Every business term, SGD 480M notional, 2027 calendar window, additive SGD M identity, Q4 2026 positioning basis, and T+1 CCP margin convention is pinned explicitly in the prompt and 1-page memos.
Not rule application: The memos pin only WHAT definitions and factual infrastructure architecture and never prescribe or hint at any statistical estimator.
Estimand: Single lowest total projected 2027 economic cost mandate among five binding December 2026 volatility-overlay proposals (`Fixed_Fee + VarCarry + SkewBasis + FeedDrag`, SGD M).
No decoy: No shipped file ranks proposals or plants an official-looking flawed formula (`official_decoy: false`, `validated_decoy: false`).
No replay: No 2027 mandate cost or ranking exists anywhere in the pack; all three estimates are forward-facing 2027 forecasts.
Pinned: All 12 semantic forks closed in `## Semantic fork table` and `## Pinning list`; `0 / 2,744` Cartesian flips with `+1.346 SGD M` minimum clearance.
Run forecast: Frontier 90-minute solvers clean all Layer-1 mess and fit HAR-RV/ISO-week or Fourier seasonal variance (`N48`, `L85`, `L100`), fit pooled/per-sleeve/static-constituent panels where rotating 50/50 dealer gamma cancels `S_t` to `t = -0.31` (`L130`, `L24`), and trust the validated 2026 collar-roll shadow pilot after same-day CCP checks show `t = -0.57` (`L03`, `L115`), recommending `Equatorial Dynamic Corridor` (`SGD 7.13M`) and scoring `10/100` (or `35/100` if one hard step is cracked unprompted), strictly below the 40 house goal and 50 bar.
Strategy label: WORKS IN FORM (three genuinely open zero-use lessons off the 55-strategy closed list, `L130`-hardened rotation cancellation, zero Fellow-ID reuse, `0/6` house-template tells).

## Hidden factor record

| Factor | Real or constructed | Deciding units only | How found |
|---|---|---|---|
| Floating Event-Date Jump Variance & 53-ISO-Week Shift (Step 1) | Real (Lunar New Year, MAS policy statements, semi-annual index rebalances) | No (affects all 2021-2027 Singapore trading dates and all 5 mandates) | Screen daily variance residuals against 9 unlabelled calendar milestones (`F1 = 3.85x`) |
| Rotating Opposite-Signed Constituent Dealer-Gamma Skew Beta (Step 2) | Real (options market-maker long/short gamma inventory positioning) | No (present across all 160 constituents and all 8 equity sleeves) | Link quarterly dealer gamma balances to semi-monthly option basis (`F2 = 3.92x`) |
| Multi-Consumer Live Volatility-Surface Outage Losses (Step 3) | Real (shared market-data bus serving collar rolling, delta-hedging, and T+1 CCP margining) | No (all 4 feed tiers and all 3 operational consumers across 2024-2026) | Join feed incidents at intraday session grain and T+1 CCP settlement grain (`F3 = 10.44x`) |

## Data provenance

Source: Generated (`ag_task1/generator/core.py` + `pack.py`, deterministic seed `4109`, byte-identical rebuilds verified).
Behaves like the real thing: Daily realized variance exhibits authentic HAR-RV persistence (`0.80`) with smooth seasonal drift (`~13.6%` annualized vol), separate bipower variation, and discrete event-day jump variance (`12%` CV); 160 equity constituents across 8 authentic Singapore/Asian-Pacific sectors follow quarterly Markov dealer-gamma rotations with SGD 1.8B-6.2B market caps and 8 macro market curves; 24,000 intraday 4-session delta-hedge fills exhibit lognormal daily volatility regimes (`8%-38%`), while 2,250 CCP margin calls settle T+1 morning across 3 clearing accounts.
Genuine patterns: (1) HAR-RV volatility clustering + gentle winter/summer cosine seasonality across 1,500 trading days; (2) positive Asia VIX and `|S_t|` convexity baseline across all 8 sleeves; (3) intraday session volume/volatility scaling in delta-hedge execution slippage; (4) stationary vendor-tier outage reliability hierarchy across 2024-2026.
Problems by process: Duplicate export rows from upstream batch retransmissions (~1%), mixed ISO / `DD-Mon-YYYY` dates across trading vs clearing vendors, decimal-percentage vs annualized-bps reporting in one legacy broker extract, and one withdrawn October RFP bid alongside three non-derivatives foundation administrative files.
Breadth: 160 single-name/ETF equity constituents across 8 regional sleeves, 6 years of daily variance and macro curves, 3 years of intraday 4-session delta-hedging fills (24,000+ rows) and T+1 CCP margin calls across 4 market-data feed tiers.
Calibration: Every parameter reproduces institutional Singapore equity-overlay economics (`SGD 10.03M-12.91M` annual cost = `209-269 bps` on `SGD 480M` endowment NAV).

## Template check

Chain signature: assembly-reconciliation -> forecasting -> modeling -> causal-reasoning -> validation -> synthesis
Question form: which (`Which 2027 volatility-overlay mandate...`)
Nearest build: `skeleton.py check` reports **`severity none`** across every live, approved, and client-library build (nearest partial overlap is `0.10-0.25` file roles on spent builds); `guard.py check` reports `0 BLOCK` and `max driver similarity = 0.04`; `house_frame_audit` target = **`0 / 6` tells**.

## Frontier check

Precedents: Step 1 cites `N48`, `L85`, `L100` (carrying fixed week-of-year or all-years calendar-grid seasonality to a shifted plan year); Step 2 cites `L130`, `L24`, `L10` (discarding an unmentioned second-grain signed balance file when a 50/50 split cancels pooled and group-level signed slopes to near zero); Step 3 cites `L03`, `L115`, `L73` (trusting a validated single-scope experiment and discarding a second-grain log or failing on T+1 settlement alignment).
Shallow path checks: (S1) HAR-RV + ISO-week and Fourier K=8 fit 2021-2026 smoothly and pass annual total backtests, refuted by F1 2025-2026 10-day contract-window RMSE (`0.857` / `0.992` vs golden `0.223`); (S2) Pooled, per-sleeve, and static-constituent panels find `t = -0.31` on `S_t` while fitting `V_t` and `|S_t|` smoothly, refuted by F2 2025-2026 high-|S| RMSE (`56.85` vs golden `14.49` bps); (S3) The 2026 collar-roll RCT (`16.31k/hr`) reconciles tightly to natural Reader-1 outages (`16.02k/hr`) while same-day CCP checks give `t = -0.57`, refuted by F3 2026 3-reader outage-day RMSE (`141.02k` vs golden `13.51k`).
Assumption made false: (S1) Fixed ISO-week variance seasonality refuted by exact event-date alignment in `asean_market_holidays_and_settlements_2021_2027.csv`; (S2) Homogeneous or static constituent skew beta refuted by joining `constituent_dealer_gamma_2021_2026.csv`; (S3) Single-reader RCT completeness refuted by session-matched `delta_hedge_session_fills_2024_2026.csv` and T+1 aligned `ccp_variation_margin_ledger_2024_2026.csv`.
Forcing: All `2,744` Cartesian variants hold `Harbour Dispersion Overlay` (`10.03M` vs `11.58M`, min Cartesian clearance `+1.346M = 3.54x` max family spread `0.381M`); all `21/21` adversarial attacks, single-stump drops, pairs, over-corrections (`sides.over`), and run routes file wrong mandates on both sides.
Noun swap: Swapping nouns against every card in the corpus yields `severity none` on `skeleton.py check` (zero shared mechanisms, distinct decision/pattern/world, driver similarity `0.04`).
Run routes: All four run routes implemented in `core.py`: `generous` (all-9-holiday jump inflation + unsigned gamma penalty + 3.1x full-day outage penalty -> `Marina Variance Shield`, `22/100`); `calibrated` (none: no shipped file observes 2027 total mandate cost directly); `hedge` (50/50 blend between naive and golden across all 3 steps -> `Equatorial Dynamic Corridor`, `10/100`); `cutoff` (plain HAR-RV + flow-blind nonlinear + R1+R2 omitting T+1 CCP -> `Straits Calendar Collar`, `10/100`).
Validation handles: None (`observes_target: false`). No shipped file observes 2027 contract-window realized variance, 2027 forward skew-basis cost, or 2027 mandate outage cost; F1-F3 score strictly historical 2025-2026 archive diagnostics.
Forward window: Calendar year 2027 differs structurally from 2021-2026 historical averages because 2026's 53-ISO-week rollover and floating Lunar/MAS/Rebalance dates move all 5 active jumps into `Straits Calendar Collar`'s windows and out of `Harbour Dispersion Overlay`'s windows, Q4 2026 dealer gamma enters 2027 sharply tilted by sleeve against the `+128 bps` 2027 forward strip (vs `~0 bps` historical mean), and each mandate selects a distinct market-data feed tier (`8.1` to `94.9 h/yr`).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Floating event-date jump variance across 53-ISO-week shift (`calendar_grid_shift`) | Fixed ISO-week or Fourier variance seasonality carries to 2027 (`N48`, `L85`, `L100`) | Unlabelled 9-milestone date calendar `asean_market_holidays_and_settlements_2021_2027.csv` joined to `sgx_daily_realized_variance_2021_2026.csv` (F1 `3.85x`) | none (passes Tests 1-23) | kept |
| S2: Rotating opposite-signed constituent dealer-gamma skew beta (`customer_specific_response`) | Pooled, per-sleeve, or static-constituent skew sensitivity to `S_t` is zero (`L130`, `L24`, `L10`) | Unmentioned quarterly dealer-gamma ledger `constituent_dealer_gamma_2021_2026.csv` joined to `constituent_option_basis_2021_2026.csv` and `macro_market_curves_2021_2026.csv` (F2 `3.92x`) | none (passes Tests 1-23) | kept |
| S3: Multi-consumer live volatility-surface feed outages (`experiment_reaches_one_reader`) | Validated 2026 collar-roll RCT captures full endowment outage cost (`L03`, `L115`, `L73`) | Session-matched `delta_hedge_session_fills_2024_2026.csv` and T+1 aligned `ccp_variation_margin_ledger_2024_2026.csv` joined to `market_data_feed_incidents_2024_2026.csv` (F3 `10.44x`) | none (passes Tests 1-23) | kept |
| C4: Anchored visible vs blind OTC IPV check marks (`anchored_second_reading`) | Pooled mark discrepancy across channels | `groupby(verification_channel)` exposes 3x gap on sight | Fails frontier crack screen | not kept |
| C5: Discontinued internal cross competing-risks short recalls (`route_pre_emption`) | Independent competing-exit censoring | Historical locate durations | Closed strategy (`OS-19`) and Fellow-ID reuse (`ag_task10`) | not kept |

## Stump factorial

Reflex route: Cleans all Layer-1 mixed dates, duplicates, unit flags, withdrawn bid, and distractors, fits ISO-week seasonal variance (`S1`), pooled Sleeve-FE macro skew regression (`S2`), and 2026 collar-roll RCT feed-outage cost (`S3`), placing `Equatorial Dynamic Corridor` at SGD 7.26M, `Straits Calendar Collar` at SGD 7.69M, `Marina Variance Shield` at SGD 8.54M, `Shenton Tail Protector` at SGD 10.82M, and `Harbour Dispersion Overlay` at SGD 14.11M (dead last `#5`), recommending `Equatorial Dynamic Corridor` (`10/100` on the v6 rubric).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (Floating event-date jump variance & 53-week shift) | stump | ISO-week or Fourier HAR-RV seasonal variance | N48, L85, L100 | Straits drops to 9.45M and Harbour rises to 12.94M, flipping call to Straits Calendar Collar | Equatorial 7.27M still beats Harbour 11.21M, still calls Equatorial (35/100) | No (4 dependent steps; 1-step pooled all-9 holidays shortcut keeps 0% of Step 1 and flips call to Straits) |
| S2 (Rotating dealer-gamma constituent skew sensitivity) | stump | Pooled, sleeve-FE, or static-constituent panel without gamma | L130, L24, L10 | Marina drops to 9.80M and Harbour rises to 12.95M, flipping call to Marina Variance Shield | Equatorial 4.55M still beats Harbour 11.20M, still calls Equatorial (35/100) | No (4 dependent steps; 1-step historical-avg gamma shortcut keeps 0% of Step 2 and flips call to Marina) |
| S3 (Three-consumer live volatility-surface outage drag) | stump | Validated 2026 collar-roll RCT only (16.31k/hr) | L03, L115, L73 | Equatorial drops to 4.56M vs Harbour 8.30M, flipping call to Equatorial Dynamic Corridor | Marina 9.14M still beats Harbour 15.85M, still calls Marina (35/100) | No (4 dependent steps; 1-step R1+R2 omitting T+1 CCP keeps 0% of Step 3 and flips call to Equatorial) |
| R1 (Layer-1 archive conformance and scoping) | reflex | Deduplicate IDs, parse mixed dates, scale decimal bps, drop withdrawn bid and distractors | R01, R02 | Same call (non-deciding texture) | Reflex route performs R1 cleanly (10/100 IF only) | Yes (hygiene reflex, never graded as a hard step) |

## Open members

Direct route: Using calendar-month variance averages on Step 1, historical sleeve means on Step 2, and the raw 2026 collar-roll RCT on Step 3 puts `Equatorial Dynamic Corridor` at SGD 6.85M (`#1`, wrong), `Straits Calendar Collar` at SGD 7.54M (`#2`), `Marina Variance Shield` at SGD 8.37M (`#3`), `Shenton Tail Protector` at SGD 10.59M (`#4`), and `Harbour Dispersion Overlay` at SGD 12.27M (`#5`, wrong), recommending `Equatorial Dynamic Corridor` (`10/100`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Harbour Dispersion Overlay | #1 winner at SGD 10.03M (-1.55M below #2) | 0.380 M | 14.11 M (#5, wrong) | 12.27 M (#5, wrong) | S1 |
| Equatorial Dynamic Corridor | +1.55M above winner (SGD 11.58M, #2) | 0.204 M | 7.26 M (#1, wrong) | 6.85 M (#1, wrong) | S3 |
| Shenton Tail Protector | +1.91M above winner (SGD 11.94M, #3) | 0.229 M | 10.82 M (#4, right) | 10.59 M (#4, right) | forced |
| Straits Calendar Collar | +2.63M above winner (SGD 12.66M, #4) | 0.381 M | 7.69 M (#2, wrong) | 7.54 M (#2, wrong) | forced |
| Marina Variance Shield | +2.88M above winner (SGD 12.91M, #5) | 0.229 M | 8.54 M (#3, wrong) | 8.37 M (#3, wrong) | S2 |

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | Five binding December 2026 volatility-overlay proposals (`BINDING_DEC_2026`); withdrawn Oct 2026 RFP bid (`Keppel Legacy Collar`) and 3 corporate distractors excluded by `IC_Mandate_Selection_Brief.pdf` Sec 1; C1 |
| 2 Unit of account | Single volatility-overlay mandate ranked by total projected 2027 annual economic cost in SGD millions; C4 |
| 3 Attribution window | Closed market, trading, and clearing archives through 31 Dec 2026 projected to calendar year 2027 (1 Jan-31 Dec 2027); C1 |
| 4 As-of dating | 31 December 2026 pinned verbatim in `prompt.txt` and `IC_Mandate_Selection_Brief.pdf` Sec 2; C1 |
| 5 Version basis | Single binding December 2026 schedule in `dealer_overlay_proposals.xlsx` (`status == BINDING_DEC_2026`, zero `DRAFT_2026` rows); C1 |
| 6 Denominator | Fixed SGD 480.0 million equity endowment notional base for skew-basis bps conversion; C4 |
| 7 Weighting | Exact additive cost sum `Fixed_Fee + VarCarry + SkewBasis + FeedDrag` using contracted sleeve weights in `dealer_overlay_proposals.xlsx`; C4 |
| 8 Window length | Full 6-year (2021-2026) and 3-year (2024-2026) archives vs 2y/3y/4y/5y rolling subsets tested across all 2,744 Cartesian variants; C1 (0 flips) |
| 9 Boundary inclusivity | Lowest total projected 2027 economic cost (`argmin`); nearest rival is `+1.55M` higher (`+1.346M` min Cartesian); C1 |
| 10 Rounding path | Rank on unrounded SGD millions, display to 2 decimal places; C1 (`1.55M` gap > 150x display precision) |
| 11 Tie-break | No tie possible (`+1.346M` minimum clearance across 2,744 variants); C1 |
| 12 Maturity and censoring | All 2021-2026 daily variance, constituent basis, delta-hedge, and CCP records are fully closed through 31 Dec 2026; C1 |
| 13 Order of operations | Component-level estimation within each independent step before mandate-level additive combine; C4 |
| 14 Row order | Every estimator depends on sorted dates/keys or sufficient statistics; invariant to CSV row permutations; C1 |
| 15 Duplicate resolution | Exact deduplication on primary keys (`trade_date`, `obs_id`, `fill_id`, `incident_id`, `margin_call_id`) per `IC_Mandate_Selection_Brief.pdf` Sec 1; C1 |
| 16 Identity normalisation | Single canonical sleeve names, constituent codes (`EQ001`-`EQ160`), and feed-tier names across all files (zero legacy crosswalk); C1 |
| 17 Netting against gross | Skew-basis carry credits from net-long-gamma sleeves offset baseline skew cost within Step 2; zero cross-step double counting; C4 |
| 18 Dimensional units | Mandate totals in SGD millions, skew basis conformed to annualized bps (`DECIMAL_PCT * 10,000`), outage rates in SGD thousands/hr; C4 |
| 19 Code and status semantics | `BINDING_DEC_2026` vs `WITHDRAWN`, `ANNUALIZED_BPS` vs `DECIMAL_PCT`, and `feed_bus_status` (`LIVE` vs `STANDBY`) defined clearly; never the stump; C1 |
| 20 Integerisation | Continuous SGD millions with zero rounding threshold flips; C1 |
| 21 Clause scope | Full endowment-level trading, hedging, and clearing direct financial costs; internal IT salaries, flat vendor subscriptions inside fixed fees, philanthropic grants, and office utilities excluded per `IC_Mandate_Selection_Brief.pdf` Sec 1-2; C1 |
| 22 Forward window contents | Exact 2027 contract coverage dates, variance notionals, sleeve weights, feed tiers, 2027 calendar milestones, Q4 2026 dealer gamma, and 31 Dec 2026 closing 2027 forward strip filed explicitly; C1 |

## Literal reader

Reading `prompt.txt`, `IC_Mandate_Selection_Brief.pdf`, and `Trading_Desk_Architecture_Note.pdf` word for word without inferring any unstated rule: (1) evaluate all five named binding December 2026 proposals (`Harbour Dispersion Overlay`, `Shenton Tail Protector`, `Equatorial Dynamic Corridor`, `Marina Variance Shield`, `Straits Calendar Collar`) for calendar year 2027 on the SGD 480 million equity endowment using closed archives through 31 Dec 2026, excluding the withdrawn October bid and unrelated corporate files; (2) estimate each proposal's projected 2027 variance-carry cost, forward skew-basis cost at Q4 2026 entering constituent positioning and the 31 Dec 2026 forward strip, and full endowment-level market-data feed-interruption cost across trading, hedging, and T+1 clearing systems in SGD millions; (3) sum `Fixed_Fee + VarCarry + SkewBasis + FeedDrag` and recommend **Harbour Dispersion Overlay** (`SGD 10.03M`) as the lowest-cost mandate; (4) deliver the linked Excel workbook and short Trustee Investment Committee slide deck. Every literal reading lands on `Harbour Dispersion Overlay` with 0 unpinned forks.

## Prompt contract

May not drop on author voice rewrite: the opening question asking which binding December 2026 volatility-overlay proposal gives Telok Ayer Endowment Foundation the lowest projected 2027 economic cost on its SGD 480 million equity portfolio; traceability to the year-end 2026 records; and both deliverables by type (`linked Excel workbook` with each proposal's 2027 cost breakdown and ranking, plus a `short slide deck` for the trustees opening on the recommended proposal and showing why it beats the other bids). May never add: any cost-component checklist or unit mandate already pinned in `IC_Mandate_Selection_Brief.pdf`, any redundant date-window restatement, any method name or hint (ISO week, 53-week, HAR-RV, Lunar New Year, event jump, dealer gamma, sign flip, shadow pilot, T+1, session match, OLS), any warning, any file name, any persona or role, any rounding instruction, any count the data hold, or any em dash.

## Pre-ship check

- **Build & verification:** `ag_task1/generator/make.py` passed byte-identical rebuilds across all 16 pack files and `target.zip` (`SHA256=fcca451524115eac`), `checks.py` asserted SF1-SF12 and 180 live Calc-cached Excel formulas with 0 errors across 6 domain-native tabs plus 6 PPTX slides, and zero-shared-code `verify.py` reproduced all 20 mandate cost figures within `< 1e-3` SGD M (`Harbour Dispersion Overlay` at `SGD 10.03M`, `+1.55M` clearance).
- **Anti-duplicate & anti-template gates:** `skeleton.py check ag_task1` = `PASS (severity none)`, `guard.py surface ag_task1` = `PASS (0 BLOCK, 0/6 house-template tells, max surface similarity 0.102 across 50 builds)`, `guard.py heart ag_task1` = `0 BLOCK`, `audit_containers.py` = `PASS (0 FAIL, 0 WARN)`, `precut.py` = `PASS (0 FAIL, 0 WARN)`, `effort.py --check-note` = `PASS (0 FAIL)`, `voice-check.py` = `PASS (29/29)`, `figures_check.py` = `PASS (228/228, 0 absent)`, `steps_block_check.py` = `PASS`.
- **Stage 4 isolated leak reader (Pass 2):** **`Verdict: CLEAR`** (`ag_task1/leak_check_report.md` `## Solver's-eye read`). Pass 1 tightenings verified cleanly (`Trading_Desk_Architecture_Note.pdf` re-dated to `31 December 2026`, Sec 3 `"and fallback valuation add-ons"` removed, Sec 4 catalog tone trimmed, weekday bid dates, chronological coverage windows and shadow pilot, aligned distractors).
- **Stage 4 isolated determinism judge (Holistic Audit v6, determinism mode, Pass 3):** **`Verdict: DETERMINISTIC`**, **`Disposition: APPROVE`**, **`Must-fix list: None`** (`ag_task1/determinism_check_report_pass3.md`; `mismatches: none`, `decision_reproduces: yes`, `determinism: pinned`, `unpinned_forks: none`, `giveaway_check: clean`, `0 / 2,744` defensible and `0 / 6,336` adversarial Cartesian call flips; prompt tightened on platform prompt-checker feedback with all binding definitions preserved in `IC_Mandate_Selection_Brief.pdf`; final MD5s: `prompt.txt=2e5a337ca048e314d216fd629ba95c17`, `target.zip=58d135bfb016c560e586a58a4a34fafa`, `golden.zip=4d5b1e127104cc490ed4f531b9416fd8`, `submission.md=140453d90f5bacc97e901907dd83450c`).

