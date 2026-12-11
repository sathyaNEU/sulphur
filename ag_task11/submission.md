## Tags

Domain: Marketing & Consumer Research (brand, campaign & ad effectiveness measurement)
Task type: Regional Brand Campaign Rollout Authorization
Analysis type: Experiment / Causal Inference

## Final Recommendation

Authorize the 2027 regional brand campaign rollout (`AUTHORIZE_ROLLOUT`, inclusive `>= 180` EUR k Projected 2027 Net Incremental Campaign Contribution under `SOLT-MKT-2027`) in `MADR-CEN` (259.98 EUR k), `BARC-CAT` (249.25 EUR k), `SEVI-AND` (242.55 EUR k), and `BILB-EUS` (217.03 EUR k), and hold (`HOLD_CAMPAIGN`, `< 180` EUR k) in `VALE-LEV` (160.28 EUR k) and `VIGO-GAL` (106.78 EUR k). Across the three independent commercial streams, estimating dynamic event-time Connected-TV brand equity against never-treated clusters recovers mature Wave 1 lift for `BARC-CAT` (`C1 = 116.59` EUR k) while restraining newly launched `VIGO-GAL` (`C1 = 24.75` EUR k), fitting the full 3x3 coffee cross-price demand matrix accounts for cross-line switching under `VALE-LEV`'s simultaneous 25% three-line discount (`C2 = 94.30` EUR k) while preserving `BILB-EUS`'s targeted promo lift (`C2 = 130.65` EUR k), and re-estimating true digital adoption across unlabelled households via universal behavioral scores recovers `SEVI-AND`'s QR-masked lift (`C3 = 96.19` EUR k) while keeping `VIGO-GAL` at `C3 = 13.17` EUR k.

## Supplementary Questions

### solterra_2027_campaign_eval_model.xlsx

Linked seven-tab commercial analytics workbook connecting independent schedules for dynamic staggered Connected-TV brand-equity margin (`C1`), coordinated 3x3 cross-price coffee campaign gross margin (`C2`), and unlabelled-adjusted digital-conversion margin (`C3`) into the 2027 regional rollout authorization table, threshold chart, 42-variant sensitivity battery, and native-unit 2026 falsification audit.

### solterra_2027_brand_board_deck.pptx

Six-slide executive board presentation opening on the four authorized Spanish regions (`MADR-CEN`, `BARC-CAT`, `SEVI-AND`, `BILB-EUS`) and two held regions (`VALE-LEV`, `VIGO-GAL`) against the EUR 180 thousand authorization line alongside each stream's causal diagnostics and cross-specification robustness audit.

1. **Staggered Connected-TV brand-equity incremental margin `C1` (EUR k) across all six regions (six-region mean 68.12 EUR k, band 58.62 to 72.62 EUR k):**
   a. MADR-CEN (Madrid Central Region): 111.92 EUR k (band 97.66 to 118.41 EUR k).
   b. BARC-CAT (Barcelona Catalonia Region): 116.59 EUR k (band 103.52 to 122.54 EUR k).
   c. SEVI-AND (Seville Andalusia Region): 65.83 EUR k (band 57.86 to 70.11 EUR k).
   d. BILB-EUS (Bilbao Basque Country Region): 48.43 EUR k (band 41.24 to 52.45 EUR k).
   e. VALE-LEV (Valencia Levante Region): 41.21 EUR k (band 33.53 to 45.06 EUR k).
   f. VIGO-GAL (Vigo Galicia Region): 24.75 EUR k (band 15.29 to 29.77 EUR k).

2. **Coordinated multi-line price-campaign 12-week gross margin `C2` (EUR k) across all six regions (six-region mean 92.67 EUR k, band 89.24 to 95.00 EUR k):**
   a. MADR-CEN (Madrid Central Region): 95.85 EUR k (band 91.75 to 98.44 EUR k).
   b. BARC-CAT (Barcelona Catalonia Region): 85.81 EUR k (band 82.24 to 88.38 EUR k).
   c. SEVI-AND (Seville Andalusia Region): 80.53 EUR k (band 76.99 to 83.07 EUR k).
   d. BILB-EUS (Bilbao Basque Country Region): 130.65 EUR k (band 125.32 to 135.50 EUR k).
   e. VALE-LEV (Valencia Levante Region): 94.30 EUR k (band 88.06 to 98.50 EUR k).
   f. VIGO-GAL (Vigo Galicia Region): 68.86 EUR k (band 65.05 to 71.42 EUR k).

3. **Unlabelled-adjusted digital-conversion incremental margin `C3` (EUR k) across all six regions (six-region mean 45.19 EUR k, band 39.83 to 52.05 EUR k):**
   a. MADR-CEN (Madrid Central Region): 52.20 EUR k (band 44.61 to 57.84 EUR k).
   b. BARC-CAT (Barcelona Catalonia Region): 46.85 EUR k (band 42.81 to 55.75 EUR k).
   c. SEVI-AND (Seville Andalusia Region): 96.19 EUR k (band 89.00 to 105.89 EUR k).
   d. BILB-EUS (Bilbao Basque Country Region): 37.96 EUR k (band 33.86 to 47.18 EUR k).
   e. VALE-LEV (Valencia Levante Region): 24.76 EUR k (band 18.49 to 31.46 EUR k).
   f. VIGO-GAL (Vigo Galicia Region): 13.17 EUR k (band 6.35 to 18.46 EUR k).

## Step-by-Step

### Independent step 1: Staggered Connected-TV brand-equity incremental margin (C1)

1. Load `commercial_region_roster_2027.xlsx` (`Region_Roster_2027`) and `ctv_rollout_plan_2027.xlsx` (`CTV_Rollout_2027`), retaining strictly `status = ACTIVE_2027` to keep the 6 active Spanish commercial regions while dropping 2 roster and 2 CTV-plan `DRAFT_2026` rows per `SOLT_Brand_Campaign_Standard_2027.pdf` Section 1.1; exclude the three non-commercial administrative files (`solt_roastery_safety_review_2026.pdf`, `warehouse_forklift_service_2026.csv`, and `office_catering_invoices_2026.xlsx`) per Section 1.2.
2. Load `ctv_regional_panel_2024_2026.csv` (6,600 raw rows), deduplicate 120 exact `ctv_obs_id` export replays to retain 6,480 balanced store-cluster-month observations (180 retail clusters across 36 months), parse 1,425 European slash (`DD/MM/YYYY`) dates, and map 2,160 pre-2025 legacy region codes via `region_code_crosswalk.csv`.
3. Infer each store cluster's first active CTV month (`t0`) from `ctv_active_flag` and estimate event-time brand-equity lift using a Q1-2024 (`m < 3`) pre-treatment baseline relative to never-treated control clusters (`Callaway-Sant'Anna` quarterly event-time bins `tau = 0-2` through `21+` months), recovering a steep maturity ramp from 0.11 EUR k/cluster-month in months 0-2 to 0.63 in months 9-11 and 1.30 at months 21+. Summing each region's 12 monthly 2027 event-time lifts across its planned cluster cohort net of approved annual CTV media fees per Section 2 puts mature Wave 1 `BARC-CAT` (`age0 = 18` months) at `C1 = 116.59` EUR k (versus `-43.91` EUR k under static two-way fixed-effects DiD, where negative Goodman-Bacon weights collapse `beta_twfe = 0.061`, and `49.95` EUR k under pooled DiD) and newly launched `VIGO-GAL` (`age0 = 0` months) at `C1 = 24.75` EUR k (versus `134.59` EUR k applying mature lift uniformly).
4. Validate chronologically by training on 2024-2025 and predicting 2026 wave-month incremental margins across Waves 1, 2, and 3: dynamic event-time estimation achieves F1 RMSE 0.184 versus 0.902 static TWFE, 0.543 pooled DiD, 0.362 binary 6-month split, and 0.505 mature-lift extrapolation.

Result: Staggered Connected-TV brand-equity incremental margin `C1` is `MADR-CEN` 111.92 (band 97.66 to 118.41), `BARC-CAT` 116.59 (band 103.52 to 122.54), `SEVI-AND` 65.83 (band 57.86 to 70.11), `BILB-EUS` 48.43 (band 41.24 to 52.45), `VALE-LEV` 41.21 (band 33.53 to 45.06), and `VIGO-GAL` 24.75 (band 15.29 to 29.77) EUR k (six-region mean 68.12 EUR k, band 58.62 to 72.62 EUR k).

### Independent step 2: Coordinated multi-line price-campaign 12-week gross margin (C2)

1. Load `weekly_sku_price_volume_2024_2026.csv` (8,584 raw rows), drop 160 exact `pos_row_id` export replays to retain 8,424 weekly region-tier-SKU records across 156 weeks, parse 1,895 European slash dates, and map 2,808 pre-2025 legacy codes via `region_code_crosswalk.csv`. Load `sku_campaign_pricing_plan_2027.xlsx` (`Pricing_Plan_2027`) and `coffee_sku_cost_schedule_2027.xlsx` (`SKU_Cost_Schedule_2027`), retaining strictly `ACTIVE_2027` rows while dropping 6 pricing and 1 cost `DRAFT_2026` rows.
2. Estimate the full 3x3 seasonal log-log own- and cross-price demand elasticity matrix across `CAPSULE_ESPRESSO`, `WHOLE_BEAN_ROAST`, and `COLD_BREW_RTD` with region-by-tier fixed effects and annual Fourier seasonality, recovering large own-price diagonal elasticities (mean `-2.31`, with Capsules `-2.40`, Whole Bean `-2.31`, and Cold-Brew `-2.23`) offset by strong positive cross-price substitution (Capsules cross-elasticities `+0.85` from Whole Bean and `+0.80` from Cold-Brew, leaving a net simultaneous elasticity of `-0.74` and portfolio mean `-0.72`).
3. Evaluate each region's approved 12-week 2027 SKU pricing plan (`Q_j = Q0_j * exp(sum_k E_jk * ln(P_k / P0_k))`) net of approved unit variable costs per Section 2: `VALE-LEV`'s simultaneous 25% all-3-line cut delivers `C2 = 94.30` EUR k (versus `143.07` EUR k under single-SKU own-price regression, which wrongly authorizes `VALE-LEV` at `209.05` EUR k), while `BILB-EUS`'s targeted 2-SKU promo delivers `C2 = 130.65` EUR k (versus `90.68` EUR k under a zero-expansion over-correction).
4. Validate chronologically by training strictly on single-line promotion weeks (2024-2025) and predicting realized 2026 `BUNDLE_TRIAL_2026` simultaneous 3-line discount weeks: the full 3x3 cross-price matrix achieves F2 RMSE 4.46 versus 43.14 single-SKU own-price regression, 23.28 30% own-price haircut, and 17.48 zero-expansion assumption.

Result: Coordinated multi-line price-campaign 12-week gross margin `C2` is `MADR-CEN` 95.85 (band 91.75 to 98.44), `BARC-CAT` 85.81 (band 82.24 to 88.38), `SEVI-AND` 80.53 (band 76.99 to 83.07), `BILB-EUS` 130.65 (band 125.32 to 135.50), `VALE-LEV` 94.30 (band 88.06 to 98.50), and `VIGO-GAL` 68.86 (band 65.05 to 71.42) EUR k (six-region mean 92.67 EUR k, band 89.24 to 95.00 EUR k).

### Independent step 3: Unlabelled-adjusted digital-conversion incremental margin (C3)

1. Load `shopper_campaign_panel_2025_2026.csv` (30,220 raw rows), drop 220 exact `panel_record_id` export replays to retain 30,000 household exposure records (7,609 `SCANNED` and 22,391 `UNLABELLED`), parse 6,578 European slash dates, and map 0 legacy codes if present. Load `digital_audience_plan_2027.xlsx` (`Digital_Audience_2027`), retaining the 6 `ACTIVE_2027` rows while dropping 2 `DRAFT_2026` rows.
2. Verify differential receipt-scan volunteering across arms: in `SEVI-AND`, the Treatment QR scan prompt raises scan rates to 35.0% versus 10.6% in Control, selectively drawing in non-adopting Treatment shoppers so raw labelled conversion rates fall from 57.1% in Control to 54.9% in Treatment (`-2.2` pp). Calibrate class-conditional bivariate Gaussian densities over the universal syndicated behavioral signals (`basket_affinity_z`, `category_velocity_z`) separately by campaign arm (`CONTROL` and `TREATMENT`) on `SCANNED` rows and estimate each arm's true population adoption prevalence via expectation-maximization (`GMM-EM`) across all households.
3. Multiply each region's recovered population incremental adoption lift (`pi_trt - pi_ctrl`) by its approved 2027 addressable household base and unit adoption margin per Section 2: `SEVI-AND` recovers a true lift of `+21.9` pp and `C3 = 96.19` EUR k (versus `-11.60` EUR k under labelled covariate-adjusted logistic regression and `-9.78` EUR k under raw labelled difference), while `VIGO-GAL` lands at `C3 = 13.17` EUR k (versus `90.98` EUR k when pairing raw labelled Treatment adoption against the EM Control baseline).
4. Validate chronologically by calibrating class-conditional behavioral densities on 2025 scanned households and predicting 2026 full-panel regional behavioral signal means across both arms: prior-shift EM achieves F3 RMSE 3.13 versus 19.42 labelled logistic regression, 55.88 raw labelled difference, 19.69 arm-specific labelled logistic scorer, and 19.74 raw labelled treatment adoption.

Result: Unlabelled-adjusted digital-conversion incremental margin `C3` is `MADR-CEN` 52.20 (band 44.61 to 57.84), `BARC-CAT` 46.85 (band 42.81 to 55.75), `SEVI-AND` 96.19 (band 89.00 to 105.89), `BILB-EUS` 37.96 (band 33.86 to 47.18), `VALE-LEV` 24.76 (band 18.49 to 31.46), and `VIGO-GAL` 13.17 (band 6.35 to 18.46) EUR k (six-region mean 45.19 EUR k, band 39.83 to 52.05 EUR k).

### Combine

Sum each region's three independent campaign streams at full precision per `SOLT_Brand_Campaign_Standard_2027.pdf` Section 2 (`Total = C1 + C2 + C3`) and classify against the inclusive `180` EUR k authorization line: `MADR-CEN` 259.98 EUR k (C1 111.92, C2 95.85, C3 52.20, AUTHORIZE_ROLLOUT), `BARC-CAT` 249.25 EUR k (C1 116.59, C2 85.81, C3 46.85, AUTHORIZE_ROLLOUT), `SEVI-AND` 242.55 EUR k (C1 65.83, C2 80.53, C3 96.19, AUTHORIZE_ROLLOUT), `BILB-EUS` 217.03 EUR k (C1 48.43, C2 130.65, C3 37.96, AUTHORIZE_ROLLOUT), `VALE-LEV` 160.28 EUR k (C1 41.21, C2 94.30, C3 24.76, HOLD_CAMPAIGN), `VIGO-GAL` 106.78 EUR k (C1 24.75, C2 68.86, C3 13.17, HOLD_CAMPAIGN). Six-region unweighted mean equals 205.98 EUR k (authorized four-region mean 242.20 EUR k; held two-region mean 133.53 EUR k), with minimum clearance from 180 equal to 19.72 EUR k (`VALE-LEV`). Across all 2,744 Cartesian combinations of the 14 Step 1, 14 Step 2, and 14 Step 3 blind estimators, 0 flip any region's authorization call (minimum Cartesian margin 14.02 EUR k).

## Alternative Answers / Paths

Valid routes:
- Step 1 Callaway-Sant'Anna dynamic event-time DiD against not-yet-treated or never-treated clusters (exact-month, 4-bin, and median-robust estimators): place `BARC-CAT` at 115.85 to 119.05 EUR k and `VIGO-GAL` at 21.42 to 25.93 EUR k, keeping all six authorization calls unchanged.
- Step 1 Sun-Abraham cohort-interacted event study, piecewise-linear spline, cubic polynomial, and dynamic event-study TWFE indicators: place `BARC-CAT` at 106.69 to 117.23 EUR k and `VIGO-GAL` at 17.79 to 24.80 EUR k, keeping all six authorization calls unchanged.
- Step 2 full 3x3 cross-price demand estimation via Huber-robust regression, volume-weighted WLS, symmetric cross-elasticity (`E_ij = E_ji`) constrained least squares, and unseasonal log-log OLS: place `VALE-LEV` at 90.56 to 94.36 EUR k and `BILB-EUS` at 127.82 to 130.64 EUR k, keeping all six authorization calls unchanged.
- Step 2 pre-joint-trial single-line cross-price OLS, 2024-2025 or 2025-2026 sub-window fits, and ridge-regularized 3x3 cross-price estimation: place `VALE-LEV` at 93.93 to 94.45 EUR k and `BILB-EUS` at 129.42 to 130.63 EUR k, keeping all six authorization calls unchanged.
- Step 3 pooled-calibrated Gaussian-mixture EM, unlabelled-only EM, pooled-covariance EM, and arm-calibrated Saerens logistic prior-shift EM: place `SEVI-AND` at 94.95 to 98.02 EUR k and `VIGO-GAL` at 11.42 to 14.97 EUR k, keeping all six authorization calls unchanged.
- Step 3 universal behavioral-score moment matching, soft-score BBSE, hard-threshold LDA BBSE confusion-matrix inversion, and pooled Saerens prior-shift EM: place `SEVI-AND` at 91.82 to 100.61 EUR k and `VIGO-GAL` at 8.85 to 14.67 EUR k, filing identical authorizations across all 2,744 Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous marketing analytics workflow using static TWFE DiD on the staggered CTV panel (Step 1), single-SKU own-price log-log elasticities on simultaneous multi-line cuts (Step 2), and labelled covariate-adjusted logistic regression on QR-biased receipt scans (Step 3): wrongly holds `BARC-CAT` (23.83 EUR k), `SEVI-AND` (57.15 EUR k), `MADR-CEN` (1.35 EUR k), and `BILB-EUS` (91.19 EUR k) while wrongly authorizing `VALE-LEV` at 209.05 EUR k on Step 2 alone, ruled out by composite 2026 falsification F1-F3 (6.65x versus 1.00x golden; `F1` 0.902 vs 0.184, `F2` 43.14 vs 4.46, `F3` 19.42 vs 3.13).
- Over-simplified uniform corrections applying mature CTV lift to brand-new `VIGO-GAL` launches (Step 1), assuming zero volume expansion on price cuts in `BILB-EUS` (Step 2), and taking raw labelled Treatment adoption in `VIGO-GAL` (Step 3): wrongly authorize `VIGO-GAL` (216.63 EUR k under Step 1 over-correction and 184.59 EUR k under Step 3 over-correction) and hold `BILB-EUS` (177.07 EUR k under Step 2 over-correction), ruled out by composite 2026 falsification F1-F3 (4.08x versus 1.00x golden).
