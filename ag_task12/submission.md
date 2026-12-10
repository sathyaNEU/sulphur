## Tags

Domain: Banking, Credit & Financial Risk (expected credit loss provisioning)
Task type: Expected Credit Loss Provisioning
Analysis type: Opportunity Sizing & Decision Support

## Final Recommendation

Allocate Waitemata Mutual Bank's entire flagship regional SME revolving credit-line expansion to WAIK-DAIRY (Waikato Dairy & Pastoral), deferring BOPL-HORT, AUCK-TECH, HAWK-FOOD, TARA-ENERGY, and CANT-LOGI and rejecting holding the funds unallocated. Under Waitemata's binding regional pricing, facility-mix, and post-buyout schedules, WAIK-DAIRY projects a marginal taker default rate of 6.20% (versus 16.42% for `CANT-LOGI`), a total obligor exposure-at-default multiple of 57.17% of primary revolving limit (versus 143.75% for `AUCK-TECH`), and a post-buyout economic loss given default of 30.55% (versus 45.17% for `TARA-ENERGY`). Together these three independent credit-loss advantages put WAIK-DAIRY clearly above every rival regional book and the unallocated hold baseline.

## Supplementary Questions

### waitemata_sme_expansion_2027.xlsx

Linked seven-tab valuation workbook connecting independent regional schedules for marginal taker default rate, total obligor exposure-at-default multiple, and post-buyout economic loss given default into the flagship capital allocation table.

1. **Projected 2027 marginal 12-month taker default rate (%) under proposed 2027 pricing across all six regional books:**
   a. WAIK-DAIRY (Waikato Dairy & Pastoral): 6.20% (band 5.85% to 7.76%).
   b. BOPL-HORT (Bay of Plenty Horticulture): 3.76% (band 3.45% to 4.01%).
   c. AUCK-TECH (Auckland Commercial Services): 10.98% (band 10.00% to 11.67%).
   d. HAWK-FOOD (Hawke Bay Food Processing): 2.81% (band 2.60% to 3.09%).
   e. TARA-ENERGY (Taranaki Energy & Engineering): 9.75% (band 9.19% to 10.42%).
   f. CANT-LOGI (Canterbury Freight & Logistics): 16.42% (band 13.07% to 17.24%).

2. **Projected 2027 total obligor exposure-at-default multiple (% of primary committed revolving limit) across all six regional books:**
   a. WAIK-DAIRY (Waikato Dairy & Pastoral): 57.17% (band 52.44% to 59.60%).
   b. BOPL-HORT (Bay of Plenty Horticulture): 69.48% (band 67.40% to 71.57%).
   c. AUCK-TECH (Auckland Commercial Services): 143.75% (band 139.44% to 148.07%).
   d. HAWK-FOOD (Hawke Bay Food Processing): 72.20% (band 70.04% to 74.37%).
   e. TARA-ENERGY (Taranaki Energy & Engineering): 80.26% (band 77.86% to 82.67%).
   f. CANT-LOGI (Canterbury Freight & Logistics): 80.59% (band 78.17% to 83.00%).

3. **Projected 2027 post-buyout economic loss given default (% of EAD) across all six regional books:**
   a. WAIK-DAIRY (Waikato Dairy & Pastoral): 30.55% (band 28.09% to 32.32%).
   b. BOPL-HORT (Bay of Plenty Horticulture): 19.07% (band 18.39% to 21.92%).
   c. AUCK-TECH (Auckland Commercial Services): 35.97% (band 34.89% to 37.83%).
   d. HAWK-FOOD (Hawke Bay Food Processing): 17.77% (band 17.05% to 20.90%).
   e. TARA-ENERGY (Taranaki Energy & Engineering): 45.17% (band 43.19% to 48.40%).
   f. CANT-LOGI (Canterbury Freight & Logistics): 29.30% (band 28.07% to 31.45%).

### waitemata_flagship_credit_decision_2027.pptx

Five-slide credit committee briefing opening on the recommended `WAIK-DAIRY` allocation on Slide 1 and presenting the same six-book taker PD, obligor EAD multiple, and post-buyout LGD schedules alongside out-of-time validations.

## Step-by-Step

### Independent step 1: Projected 2027 marginal 12-month taker default rate

1. Load `sme_credit_offer_outcomes_2021_2025.csv` (36,240 raw rows covering matured 2021-2025 offer cohorts whose 12-month bureau windows closed on or before 31 December 2026), drop 240 exact duplicate `offer_id` batch-replay records to retain 36,000 unique offers (20,422 accepted takers), and map 21,529 pre-2024 legacy regional identifiers through `regional_book_crosswalk.csv`, reconciling exactly to `historical_book_credit_summary_2020_2026.xlsx`.
2. Join each offer's calendar month and canonical book to `rbnz_sector_wholesale_benchmarks_2021_2026.csv` (432 monthly rows covering 2021-2026) and subtract both the contemporaneous RBNZ OCR plus regional sector wholesale benchmark and Waitemata's published risk-tier credit grid add-on (`0.85%` per 100 bureau points below 700, `0.00%` at 700 or higher, per `Waitemata_SME_Facility_Operations_Guide_2026.pdf` and `expansion_proposals_2027.xlsx`) from `offered_rate_pct` to recover each historical offer's exact excess pricing spread in basis points.
3. Fit a joint bivariate probit selection model across all 36,000 matured SME offers (offer acceptance on excess spread, bureau score, and debt-to-EBITDA leverage; 12-month commercial bureau default on book intercept, bureau score, and leverage, linked by unobserved selection correlation `rho = 0.827` and spread sensitivity `alpha_s = 1.220` per 100 bps). By contrast, a hurried raw-rate Basel taker scorecard confounded by the 2021-2025 RBNZ OCR cycle and scored at the December 2026 wholesale benchmark projects `CANT-LOGI` at 7.76% and `WAIK-DAIRY` at 10.78% (or historical offered-pool averages 5.95% and 5.13%), which the out-of-time validation trained on 2021-2023 offers and evaluated on 2024-2025 book-standardized excess-spread bands (`<= 50`, `50-100`, `> 100` bps) rules out at 2.591 pp MAE (and 4.958 pp direct, 2.891 pp book taker average) against 0.399 pp for the excess-spread selection model.
4. Score all 9,600 pre-qualified 2027 regional applicants in `target_cohort_applicants_2027.csv` (1,600 per book) at each book's filed `BINDING_2027` excess spread in `expansion_proposals_2027.xlsx` (`WAIK-DAIRY` 15.0 bps, `HAWK-FOOD` 30.0 bps, `BOPL-HORT` 38.0 bps, `TARA-ENERGY` 62.0 bps, `AUCK-TECH` 70.0 bps, `CANT-LOGI` 118.0 bps, excluding 2 superseded `DRAFT_2026` rows) and take each book's acceptance-weighted marginal taker PD `sum(P(accept=1, default=1)) / sum(P(accept=1))`.

Result: Projected 2027 marginal 12-month taker default rates are `WAIK-DAIRY` 6.20% (band 5.85% to 7.76%), `BOPL-HORT` 3.76% (band 3.45% to 4.01%), `AUCK-TECH` 10.98% (band 10.00% to 11.67%), `HAWK-FOOD` 2.81% (band 2.60% to 3.09%), `TARA-ENERGY` 9.75% (band 9.19% to 10.42%), and `CANT-LOGI` 16.42% (band 13.07% to 17.24%).

### Independent step 2: Projected 2027 total obligor exposure-at-default multiple

1. Load `primary_overdraft_drawdowns_2022_2026.csv` (7,380 raw rows), drop 180 exact duplicate `drawdown_record_id` replay rows, map 2,938 pre-2024 legacy regional book codes via `regional_book_crosswalk.csv`, and join 1-to-1 on `obligor_id` to `linked_subfacility_drawdowns_2022_2026.csv` (7,200 defaulted revolving obligors), confirming exact control totals against `historical_book_credit_summary_2020_2026.xlsx`.
2. Express each defaulted obligor's primary overdraft draw (`primary_drawn_at_default_nzd_k / primary_limit_nzd_k`), linked sub-facility limit (`r_sub = subfacility_limit_nzd_k / primary_limit_nzd_k`), and linked sub-facility draw (`subfacility_drawn_at_default_nzd_k / primary_limit_nzd_k`) as multiples of primary committed revolving limit alongside 12-month prior utilization `baseline_util_12m`.
3. Fit a joint two-channel capped drawdown and post-plateau spillover model via 9-point Gauss-Hermite quadrature across all 7,200 obligors, separating primary overdraft capping near `cap1 = 0.960` from distress overflow past `tau = 0.911` (mean liquidity shock `mu_z = 0.270`, SD `sd_z = 0.070`) spilling at pass-through `kappa = 2.534` into linked trade-finance and commercial-card sub-facilities up to `cap2 = 0.965` of `r_sub`. Hurried historical book combined EAD averages put `AUCK-TECH` at 72.99% and `WAIK-DAIRY` at 86.45% (primary-only averages 70.49% and 80.57%; additive linear OLS 126.55% and 59.90%), all ruled out on the out-of-time check trained on 2022-2024 defaults and evaluated on 2025-2026 defaults across the four quadrants cut at `baseline_util_12m = 0.68` and `r_sub = 0.28` (20.755 pp book mean, 20.833 pp primary-only, 9.630 pp flat CCF, 2.596 pp additive OLS versus 0.970 pp for the capped spillover model).
4. Evaluate the fitted dual-channel expectation across all 3,000 target 2027 SME accounts in `target_cohort_facility_profile_2027.csv` (500 per book, where `AUCK-TECH` averages `baseline_util_12m = 0.867` and `r_sub = 0.548` versus `WAIK-DAIRY` `baseline_util_12m = 0.278` and `r_sub = 0.558`).

Result: Projected 2027 total obligor exposure-at-default multiples are `WAIK-DAIRY` 57.17% (band 52.44% to 59.60%), `BOPL-HORT` 69.48% (band 67.40% to 71.57%), `AUCK-TECH` 143.75% (band 139.44% to 148.07%), `HAWK-FOOD` 72.20% (band 70.04% to 74.37%), `TARA-ENERGY` 80.26% (band 77.86% to 82.67%), and `CANT-LOGI` 80.59% (band 78.17% to 83.00%).

### Independent step 3: Projected 2027 post-buyout economic loss given default

1. Load `sme_workout_resolutions_2020_2026.csv` (13,200 workout spells across 2020-2026: 7,005 `CURED`, 3,015 `RECEIVERSHIP_LIQ`, 2,555 `CROWN_BUYOUT`, and 625 `IN_WORKOUT`), map 7,646 pre-2024 legacy regional book codes via `regional_book_crosswalk.csv`, compute workout durations in months (`max(0.05, (resolution_date - default_date) / 30.4375)`, or right-censored at `min(36.0, max(0.05, (2026-12-31 - default_date) / 30.4375))` for `IN_WORKOUT` files), and reconcile EAD-weighted closed-workout LGD controls against `historical_book_credit_summary_2020_2026.xlsx`.
2. Estimate cause-specific Weibull hazard parameters separately for borrower cure (`k1, lam1`) and forced receivership liquidation (`k2, lam2`) in each regional book while treating both `CROWN_BUYOUT` and `IN_WORKOUT` spells as right-censored competing exits at their observed exit times (`TARA-ENERGY` shows early cures `k1 = 0.57` against steep late receiverships `k2 = 3.74, lam2 = 10.08m`; `WAIK-DAIRY` shows early unviable-farm liquidations `k2 = 0.73` against strong mid-workout seasonal cures `k1 = 3.12, lam1 = 13.38m`). By contrast, hurried EAD-weighted closed non-buyout averages in `historical_book_credit_summary_2020_2026.xlsx` drop buyout rows and put `TARA-ENERGY` at 31.17% and `WAIK-DAIRY` at 44.07% (EAD-weighted all-closed averages in that workbook are 22.89% and 27.16%; unweighted all-closed CSV averages across `sme_workout_resolutions_2020_2026.csv` are 22.58% and 26.90%), all ruled out on the out-of-time validation trained on 2020-2023 defaults and evaluated on 2024-2026 conditional receivership shares across four duration windows (`[0, 4]`, `(4, 8]`, `(8, 14]`, `(14, 36]` months on `WAIK-DAIRY` and `TARA-ENERGY`: 36.922 pp MAE non-buyout and 33.670 pp all-closed versus 3.105 pp for cause-specific hazards).
3. Set the discontinued Crown SME Co-Guarantee Buyout hazard to zero effective 1 January 2027 (per `crown_buyout_winddown_notice_2026.pdf` and `Waitemata_Capital_Allocation_Policy_2027.pdf` Section 2.3), integrate post-buyout 36-month cumulative cure and receivership exit shares on a 1,000-point trapezoid grid over `[0.001, 36.0]` months (`TARA-ENERGY` receivership 59.4% vs cure 40.6%; `WAIK-DAIRY` cure 64.3% vs receivership 35.7%), and weight by empirical conditional route severities (`CURED` 8.50%, `RECEIVERSHIP_LIQ` 70.23%).

Result: Projected 2027 post-buyout economic loss given default rates are `WAIK-DAIRY` 30.55% (band 28.09% to 32.32%), `BOPL-HORT` 19.07% (band 18.39% to 21.92%), `AUCK-TECH` 35.97% (band 34.89% to 37.83%), `HAWK-FOOD` 17.77% (band 17.05% to 20.90%), `TARA-ENERGY` 45.17% (band 43.19% to 48.40%), and `CANT-LOGI` 29.30% (band 28.07% to 31.45%).

### Combine: 2027 Flagship NZD 120.0 Million Capital Allocation

1. Filter `expansion_proposals_2027.xlsx` to `schedule_status = BINDING_2027` (6 active books, dropping 2 `DRAFT_2026` rows) and exclude all three non-SME retail files (`retail_term_deposit_rollovers_2026.csv`, `branch_atm_cash_replenishments_2026.xlsx`, `Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf`) per `Waitemata_Capital_Allocation_Policy_2027.pdf` Sections 1.1 and 1.2.
2. Combine each book's three independent 2027 loss parameters under Policy Section 2 (`ECL_Pct = PD_Pct * (EAD_Multiple_Pct / 100) * (LGD_Pct / 100)` and `Net_Return_NZD_M = 120.0 * (Pre_ECL_Margin_Pct - ECL_Pct) / 100`): WAIK-DAIRY NZD 3.188M (pre-ECL 3.74% minus ECL 1.08%), BOPL-HORT NZD 2.450M (pre-ECL 2.54% minus ECL 0.50%), AUCK-TECH NZD 2.426M (pre-ECL 7.70% minus ECL 5.68%), HAWK-FOOD NZD 2.400M (pre-ECL 2.36% minus ECL 0.36%), TARA-ENERGY NZD 2.297M (pre-ECL 5.45% minus ECL 3.54%), CANT-LOGI NZD 1.707M (pre-ECL 5.30% minus ECL 3.88%).
3. Allocate the indivisible NZD 120.0 million flagship 2027 expansion to `WAIK-DAIRY` (NZD 3.188M, beating runner-up `BOPL-HORT` at NZD 2.450M by NZD 0.738M, or 4.25x the top-2 family spread of NZD 0.174M; note that deferred books `#2` through `#4` cluster closely between NZD 2.400M and NZD 2.450M well behind `#1`, so the flagship decision turns strictly on `#1 WAIK-DAIRY` and the 18 regional loss schedules). Independence check: dropping Step 1 alone flips the call to `CANT-LOGI` (NZD 4.161M vs `WAIK-DAIRY` NZD 2.227M); dropping Step 2 alone flips to `AUCK-TECH` (NZD 5.780M vs `WAIK-DAIRY` NZD 2.522M); dropping Step 3 alone flips to `TARA-ENERGY` (NZD 3.612M vs `WAIK-DAIRY` NZD 2.612M); dropping any two steps flips to `AUCK-TECH` or `CANT-LOGI`. Across all 2,744 Cartesian cross-specification combinations (`14 x 14 x 14`), 0 flips occur (thinnest #1-#2 margin NZD 0.359M), and all six +/-10% single-stream perturbations keep `WAIK-DAIRY` #1.

## Alternative Answers / Paths

Valid routes:
1. **Taker-only Heckman inverse Mills ratio control-function logit (`V_S1_cf_imr_logit`):** Fitting offer acceptance by probit and a taker-only logistic default model with the inverse Mills ratio yields `CANT-LOGI` 16.12% and `WAIK-DAIRY` 6.30% PD (`WAIK-DAIRY` net NZD 3.168M, margin NZD 0.717M), selecting `WAIK-DAIRY`.
2. **Taker-only reduced-form quadratic excess-spread logit (`V_S1_rf_quad_logit`):** Regressing taker defaults directly on excess spread and squared excess spread with score, leverage, and book intercepts gives `CANT-LOGI` 15.43% and `WAIK-DAIRY` 6.70% PD (`WAIK-DAIRY` net NZD 3.084M), selecting `WAIK-DAIRY`.
3. **Cubic interaction regression on `(baseline_util_12m, r_sub)` (`V_S2_cubic_inter`):** Replacing the structural Gauss-Hermite model with a full cubic polynomial interaction surface gives `AUCK-TECH` 143.76% and `WAIK-DAIRY` 55.38% EAD (`WAIK-DAIRY` net NZD 3.228M), selecting `WAIK-DAIRY`.
4. **Nonparametric fixed-width uniform 8x4 binned `(baseline_util_12m, r_sub)` surface (`V_S2_nonparam_8x4`):** Averaging realized total obligor EAD inside fixed-width uniform utilization-by-sublimit grid cells (not coarse quantile bins, which pool high-utilization spillover accounts across the threshold) yields `AUCK-TECH` 143.94% and `WAIK-DAIRY` 57.69% EAD (`WAIK-DAIRY` net NZD 3.176M), selecting `WAIK-DAIRY`.
5. **Nonparametric Nelson-Aalen competing-risks cumulative hazard (`V_S3_na_exact`):** Replacing parametric Weibull hazards with exact nonparametric Nelson-Aalen cause-specific increments (with Crown buyout jumps removed) yields `TARA-ENERGY` 46.75% and `WAIK-DAIRY` 30.50% LGD (`WAIK-DAIRY` net NZD 3.190M), selecting `WAIK-DAIRY`.
6. **Joint nonparametric and reduced-form specification (`V_JOINT_nonparam`):** Combining `V_S1_cf_imr_logit`, `V_S2_nonparam_8x4`, and `V_S3_na_exact` simultaneously yields `WAIK-DAIRY` net NZD 3.158M (margin NZD 0.711M over #2 `BOPL-HORT`), confirming `WAIK-DAIRY` across all 2,744 Cartesian combinations.

Tempting wrong approaches:
1. **Standard Basel raw-rate taker scorecard + historical book combined EAD average + EAD-weighted closed non-buyout workout LGD:** Fitting a taker logistic scorecard on raw `offered_rate_pct` (confounded by the 2021-2025 RBNZ OCR hump and scored at the December 2026 benchmark) puts `CANT-LOGI` PD at 7.76% and `WAIK-DAIRY` at 10.78%; taking historical book combined EAD puts `AUCK-TECH` at 72.99% and `WAIK-DAIRY` at 86.45%; dropping `CROWN_BUYOUT` rows and taking EAD-weighted closed non-buyout LGD from `historical_book_credit_summary_2020_2026.xlsx` puts `TARA-ENERGY` at 31.17% and `WAIK-DAIRY` at 44.07%. This allocates NZD 120.0 million to `AUCK-TECH` (NZD 6.265M) while ranking `WAIK-DAIRY` last at NZD -0.443M. It is ruled out by commercial credit standard practice (macro funding rates cannot proxy borrower spread selection, primary overdraft caps force nonlinear sub-facility spillover, and dropping a finite-window competing exit biases residual cure/receivership ratios) and by out-of-time data checks (spread-band PD MAE 2.591 vs 0.399 pp, quadrant EAD MAE 20.755 vs 0.970 pp, time-window receivership share MAE 36.922 vs 3.105 pp; composite 13.26x).
2. **Historical summary averages (offered-pool PD + primary-only EAD + all-closed LGD) or additive linear EAD OLS:** Reading EAD-weighted historical book controls directly from `historical_book_credit_summary_2020_2026.xlsx` puts `CANT-LOGI` PD at 5.95%, `AUCK-TECH` EAD at 70.49%, and `TARA-ENERGY` all-closed LGD at 22.89% (`WAIK-DAIRY` 27.16%), awarding `AUCK-TECH` at NZD 7.431M (unweighted CSV all-closed averages across `sme_workout_resolutions_2020_2026.csv` put `TARA-ENERGY` at 22.58% and `WAIK-DAIRY` at 26.90%, awarding `AUCK-TECH` at NZD 7.440M; both ruled out by Policy Section 2 forward scope and out-of-time data checks at composite error 14.92x); similarly, using accurate PD and LGD estimates alongside an additive linear OLS on `(baseline_util_12m, r_sub)` puts `AUCK-TECH` EAD at 126.55% (versus 143.75%) and still wrongly allocates NZD 120.0 million to `AUCK-TECH` (NZD 3.241M vs `WAIK-DAIRY` NZD 3.126M), ruled out by the 2025-2026 quadrant EAD data check (2.596 vs 0.970 pp).
