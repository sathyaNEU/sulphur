# Submission Blocks: ag_task1 (Telok Ayer Endowment Foundation 2027 Volatility-Overlay Mandate Selection)

## Final Recommendation

Recommend **Harbour Dispersion Overlay** for Telok Ayer Endowment Foundation's 2027 equity volatility-overlay renewal on the SGD 480 million equity endowment. Among the five binding December 2026 dealer submissions (excluding the withdrawn October 2026 preliminary RFP draft, Keppel Legacy Collar), Harbour Dispersion Overlay delivers the lowest total projected 2027 economic cost at **SGD 10.03 million** (209.1 bps of NAV), beating second-ranked **Equatorial Dynamic Corridor** (SGD 11.58 million) by **SGD 1.55 million** and clearing the remaining three proposals (**Shenton Tail Protector** SGD 11.94 million, **Straits Calendar Collar** SGD 12.66 million, **Marina Variance Shield** SGD 12.91 million) by SGD 1.90 million to SGD 2.88 million.

| Rank | Binding mandate proposal | Fixed fee (SGD M) | 2027 variance-carry (SGD M) | 2027 forward skew-basis (SGD M) | 2027 feed-interruption (SGD M) | Total 2027 cost (SGD M) | Cost (bps NAV) | Spread vs #1 (SGD M) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Harbour Dispersion Overlay | 4.95 | 2.10 | 0.86 | 2.12 | 10.03 | 209.1 | 0.00 |
| 2 | Equatorial Dynamic Corridor | 0.40 | 1.55 | 1.06 | 8.57 | 11.58 | 241.3 | +1.55 |
| 3 | Shenton Tail Protector | 4.85 | 2.67 | 3.69 | 0.73 | 11.94 | 248.7 | +1.90 |
| 4 | Straits Calendar Collar | 1.00 | 5.69 | 3.85 | 2.12 | 12.66 | 263.8 | +2.63 |
| 5 | Marina Variance Shield | 2.45 | 2.69 | 7.04 | 0.73 | 12.91 | 269.1 | +2.88 |

This recommendation is strictly robust across all 2744 Cartesian combinations of 14 defensible variance-carry, 14 skew-basis, and 14 feed-interruption estimators (0 call flips; minimum clearance +SGD 1.346 million) and is carried directly in `telok_ayer_2027_overlay_cost_model.xlsx` (`Mandate_Ranking` rows 7-11) and `telok_ayer_2027_overlay_ic_deck.pptx` (Slide 1).

## How is each model stumped?

Pending platform run (to be populated from saved platform Response 1 during Stage 6 triage via `/triage-runs`). Pre-platform design target: three independent all-hard open-lesson steps (`calendar_grid_shift`, `customer_specific_response`, `experiment_reaches_one_reader`) scoring 10/100 on the reflex/rigorous pass and 35/100 if any single hard step is cracked unprompted.

## Supplementary Questions

1. **Projected 2027 contracted variance-carry cost by mandate (SGD million):**
   - **Straits Calendar Collar:** SGD 5.69 million (band SGD 5.52 to 5.86 million) across 49 scheduled trading days capturing all five active 2027 floating event jumps (Lunar New Year reopening, both MAS Monetary Policy Statements, and both semi-annual regional index rebalances).
   - **Harbour Dispersion Overlay:** SGD 2.10 million (band SGD 2.04 to 2.17 million) across 54 scheduled trading days covering historical ISO-week hotspots that contain zero active 2027 jump events.
   - **Marina Variance Shield:** SGD 2.69 million; **Shenton Tail Protector:** SGD 2.67 million; **Equatorial Dynamic Corridor:** SGD 1.55 million. (Workbook: `Variance_Carry_Forecast` column G.)

2. **Projected 2027 forward skew-basis cost by mandate (SGD million):**
   - **Marina Variance Shield:** SGD 7.04 million (band SGD 6.83 to 7.26 million), driven by heavy Q4 2026 short-gamma sleeve exposure (weighted gamma -0.695) priced against the 31 Dec 2026 forward rate-carry strip (+128.0 bps, Asia VIX 18.5).
   - **Harbour Dispersion Overlay:** SGD 0.86 million (band SGD 0.83 to 0.95 million), benefiting from net-long-gamma Q4 2026 sleeve exposure (weighted gamma +0.653).
   - **Straits Calendar Collar:** SGD 3.85 million; **Shenton Tail Protector:** SGD 3.69 million; **Equatorial Dynamic Corridor:** SGD 1.06 million. (Workbook: `Skew_Basis_Model` column F.)

3. **Projected 2027 market-data feed-interruption cost by mandate (SGD million):**
   - **Equatorial Dynamic Corridor (`Dealer-Polled Composite`, 94.9 h/yr):** SGD 8.57 million (band SGD 8.32 to 8.84 million).
   - **Harbour Dispersion Overlay (`Dual-Feed Redundant`, 23.5 h/yr):** SGD 2.12 million (band SGD 2.02 to 2.60 million).
   - **Straits Calendar Collar (`Dual-Feed Redundant`):** SGD 2.12 million; **Shenton Tail Protector (`Direct SGX Multicast`, 8.1 h/yr):** SGD 0.73 million; **Marina Variance Shield (`Direct SGX Multicast`):** SGD 0.73 million.
   - **Three-consumer hourly cost attribution:** collar-roll desk SGD 16.31 thousand/hr (2026 RCT, cross-checked against natural production sessions at SGD 16.02 thousand/hr), intraday delta-hedging router SGD 32.05 thousand/hr, T+1 CCP variation-margin optimizer SGD 41.95 thousand/hr; total SGD 90.31 thousand/hr. (Workbook: `Feed_Outage_Cost` rows 6-9 and 13-17.)

4. **Held-out 2025-2026 validation and deliverables:**
   - Out-of-sample referees confirm all three structural specifications: F1 10-day window variance RMSE 0.223 vs ISO-week 0.857 (3.85x) and Fourier K=8 0.992 (4.46x); F2 high-|S| constituent skew (|S| >= 60 bps, n = 4,320) RMSE 14.49 vs pooled 56.85 bps (3.92x); F3 2026 outage-day three-consumer loss RMSE SGD 13.51 thousand vs RCT-only SGD 141.02 thousand (10.44x).
   - Deliverables shipped: `telok_ayer_2027_overlay_cost_model.xlsx` (6 linked formula tabs plus chart) and `telok_ayer_2027_overlay_ic_deck.pptx` (6-slide Trustee IC presentation opening on Harbour Dispersion Overlay).

## Step-by-Step

### Independent step 1: Projected 2027 contracted variance-carry cost (SGD million)

1. Read `IC_Mandate_Selection_Brief.pdf` and `dealer_overlay_proposals.xlsx` to filter to the 5 `BINDING_DEC_2026` proposals (excluding the 1 `WITHDRAWN` October RFP bid, Keppel Legacy Collar), extract each proposal's `variance_notional_mult`, exact 2027 `[start_date, end_date]` windows (`Coverage_Windows`), and the 11 SGX exchange closures (`SGX_2027_Closures`).
2. Parse mixed ISO (`YYYY-MM-DD`) and `DD-Mon-YYYY` dates and deduplicate `sgx_daily_realized_variance_2021_2026.csv` on `var_obs_id` (1517 raw rows to 1499 unique daily observations).
3. Join all 9 unlabelled calendar milestones from `asean_market_holidays_and_settlements_2021_2027.csv` across relative trading days `tau in {-1, 0, +1}`. Screen day-0 jumps to separate the three active floating jump milestones (`MAS_MPS_RELEASE` t=152.9, `REGIONAL_INDEX_REBAL` t=147.3, `LNY_REOPEN` t=112.4) from the six zero-jump milestones (`|t| <= 0.7`), and fit continuous harmonic diffusion plus screened jump profiles.
4. Validate on held-out 2025-2026 10-day contract windows (RMSE 0.223 vs ISO-week 0.857, 3.85x), project daily variance across every 2027 Singapore trading date, sum over each proposal's contracted coverage dates, and multiply by `variance_notional_mult / 1,000`.
Result: Projected 2027 variance-carry cost is **Straits Calendar Collar** SGD 5.69 million (band 5.52 to 5.86), **Marina Variance Shield** SGD 2.69 million, **Shenton Tail Protector** SGD 2.67 million, **Harbour Dispersion Overlay** SGD 2.10 million (band 2.04 to 2.17), and **Equatorial Dynamic Corridor** SGD 1.55 million.

### Independent step 2: Projected 2027 forward skew-basis cost (SGD million)

1. Conform mixed dates and deduplicate `constituent_option_basis_2021_2026.csv` on `obs_id` (23280 raw rows to 23040 unique constituent-date rows), multiplying the 1892 `DECIMAL_PCT` records by 10,000 to annualized bps.
2. Merge the cleaned option-basis panel with `constituent_dealer_gamma_2021_2026.csv` (3840 quarterly rows, computing normalized `g = net_dealer_gamma_sgd_m / market_cap_sgd_m`) and `macro_market_curves_2021_2026.csv` (`rate_carry_spread_bps` S_t and `asia_equity_vix_idx` V_t).
3. Verify that rotating 50/50 within-sleeve long/short gamma cancels the pooled rate-carry slope to near zero (t=-0.31), then fit the signed equation `skew_bps = alpha_s - 0.7219 * g * S_t + 3.3943 * (V_t - 17.5) + 0.1075 * |S_t|` (slope on `g * S_t` is `-0.7219` bps/(g*bps)), validating on held-out 2025-2026 high-|S| observations (|S| >= 60 bps, n = 4,320; RMSE 14.49 vs pooled 56.85 bps, 3.92x). Omitting the unsigned convexity term `|S_t|` (or `S_t^2`) leaves strong V-shaped residual curvature (t = 44.56, delta-AIC = 1,903) and shifts all five proposals down uniformly by -0.33 million (Harbour 0.53 million, Marina 6.72 million, leaving Harbour #1 by +1.55 million).
4. Evaluate each sleeve's Q4 2026 mean dealer gamma at the 31 Dec 2026 closing 2027 forward strip (`S_fwd = +128.0 bps`, `V_fwd = 18.5`), weight by each binding proposal's contracted 2027 sleeve weights in `dealer_overlay_proposals.xlsx`, and scale by SGD 480 million / 10,000.
Result: Projected 2027 forward skew-basis cost is **Marina Variance Shield** SGD 7.04 million (band 6.83 to 7.26), **Straits Calendar Collar** SGD 3.85 million, **Shenton Tail Protector** SGD 3.69 million, **Equatorial Dynamic Corridor** SGD 1.06 million, and **Harbour Dispersion Overlay** SGD 0.86 million (band 0.83 to 0.95).

### Independent step 3: Projected 2027 market-data feed-interruption cost (SGD million)

1. Read `Trading_Desk_Architecture_Note.pdf`, deduplicate `market_data_feed_incidents_2024_2026.csv` (358 raw rows to 352 unique incidents) and `delta_hedge_session_fills_2024_2026.csv` (24252 raw rows to 24032 unique session fills), and exclude the three non-derivatives corporate files (`trustee_grant_committee_summary_2026.pdf`, `singapore_office_utilities_2026.csv`, `foundation_grant_disbursements_2026.xlsx`).
2. Estimate hourly outage loss across all three downstream consumers sharing the live volatility-surface bus: (a) collar-roll execution desk from `collar_roll_shadow_pilot_2026.csv` controlling for `notional * session_rv` (SGD 16.31 thousand/hr, cross-checked against natural sessions in `collar_roll_session_executions_2024_2026.csv` at SGD 16.02 thousand/hr); (b) automated delta-hedging router by joining live production incidents (`feed_bus_status == LIVE`) onto `delta_hedge_session_fills_2024_2026.csv` at exact `(trade_date, session_window, active_feed_tier)` grain controlling for `notional * session_rv` (SGD 32.05 thousand/hr summed across 8 sleeves); and (c) CCP variation-margin optimizer by joining prior-business-day live incidents onto T+1 morning settlements in `ccp_variation_margin_ledger_2024_2026.csv` controlling for `portfolio_notional * prior_day_vol` (SGD 41.95 thousand/hr; same-day alignment yields t=-0.57).
3. Sum all three consumers (SGD 90.31 thousand/hr) and validate on 2026 held-out outage days (RMSE SGD 13.51 thousand vs RCT-only SGD 141.02 thousand, 10.44x).
4. Compute each designated feed tier's 3-year stationary monitored annual outage hours (`Direct SGX Multicast` 8.09 h/yr, `Dual-Feed Redundant` 23.49 h/yr, `Consolidated Vendor A` 47.88 h/yr, `Dealer-Polled Composite` 94.95 h/yr) and multiply by total hourly loss / 1,000. Homogeneity tests between `LIVE` and `STANDBY` outage rates (p = 0.083 to 0.739 across all four tiers) confirm continuous 3-year telemetry avoids small-sample noise (`LIVE`-only leaves Direct SGX Multicast with 1 incident while still placing Harbour #1 by +1.66 million).
Result: Projected 2027 feed-interruption cost is **Equatorial Dynamic Corridor** SGD 8.57 million (band 8.32 to 8.84), **Harbour Dispersion Overlay** SGD 2.12 million (band 2.02 to 2.60), **Straits Calendar Collar** SGD 2.12 million, **Shenton Tail Protector** SGD 0.73 million, and **Marina Variance Shield** SGD 0.73 million.

### Combine

1. For each of the five binding proposals, add the filed `fixed_structuring_fee_sgd_m` plus the three independent projected 2027 cost components (`Fixed_Fee + VarCarry + SkewBasis + FeedDrag`) in SGD millions and rank lowest to highest.
2. Confirm zero call flips across all 2744 Cartesian estimator combinations (+SGD 1.346 million minimum clearance) and populate `telok_ayer_2027_overlay_cost_model.xlsx` and `telok_ayer_2027_overlay_ic_deck.pptx` opening on **Harbour Dispersion Overlay** (SGD 10.03 million).

## Alternative Answers / Paths

Valid routes that reach the same recommendation (all 2744 Cartesian combinations recommend **Harbour Dispersion Overlay**, 0 flips, min clearance +SGD 1.346 million):
1. **Variance-carry (14 date-anchored continuous+jump variants):** Continuous 1st/2nd harmonic, flat, monthly, bipower-variation split, iterated HAR-RV-CJ, Huber robust, WLS, Ridge, 4-year/5-year rolling windows, saturated 9-milestone OLS, and nonparametric median/trimmed jump estimators span SGD 2.08 to 2.13 million on Harbour and SGD 5.62 to 5.80 million on Straits.
2. **Forward skew-basis (14 dealer-gamma-signed variants):** Sleeve-FE OLS, Constituent-FE within-OLS, per-sleeve `g*S` slopes, quadratic `S^2`, Huber robust, saturated `S+g+g*S`, `sign(g)*S`, asymmetric `g+/g-`, 3-year/4-year recent windows, market-cap WLS, Ridge, all-macro controls, and quarterly panel aggregation span SGD 0.86 to 0.93 million on Harbour and SGD 6.92 to 7.06 million on Marina.
3. **Feed-interruption (14 three-consumer variants):** RCT OLS, RCT difference-in-means, natural collar-roll OLS, pooled RCT+natural collar-roll, 24k vs session-summed delta-hedging, within-day matched delta-hedging, account vs day-summed T+1 CCP margin, Huber robust, matched neighbor-day CCP margin, and 2-year vs 3-year stationary outage hours span SGD 2.11 to 2.50 million on Harbour and SGD 8.55 to 8.78 million on Equatorial.

Tempting wrong approaches:
1. **Calendar-grid variance (ISO-week / HAR-RV+ISO-week / Fourier K=8) or flow-blind skew regression without dealer gamma:** ISO-week variance drops Straits Calendar Collar to SGD 9.45 million and lifts Harbour to SGD 12.94 million (wrong call: **Straits Calendar Collar**), while pooled/per-sleeve no-gamma skew drops Marina Variance Shield to SGD 9.80 million and lifts Harbour to SGD 12.95 million (wrong call: **Marina Variance Shield**); ruled out by held-out 2025-2026 data checks F1 (3.85x to 4.46x worse RMSE) and F2 (|S| >= 60 bps, 3.92x worse RMSE).
2. **Single-reader 2026 collar-roll RCT only (or combining all three shortcuts on the reflex route):** Applying the 2026 shadow pilot alone drops Equatorial Dynamic Corridor to SGD 4.56 million vs Harbour SGD 8.30 million, while combining ISO-week + pooled FE + RCT-only puts Equatorial at SGD 7.26 million vs Harbour #5 at SGD 14.11 million (wrong call: **Equatorial Dynamic Corridor**); ruled out by the full endowment-level scope pinned in `IC_Mandate_Selection_Brief.pdf` and held-out 2026 outage-day data check F3 (10.44x worse RMSE).
