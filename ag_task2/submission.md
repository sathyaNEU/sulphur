## Tags

Domain: Survey Research & Official Statistics (census, register, administrative data quality)
Task type: Census, Register & Administrative Data Quality
Analysis type: ETL, Data Integration & Conformation

## Final Recommendation

Allocate Finland's EUR 300 million 2027 Municipal Register Equalization Fund across the six approved regional districts proportionally to conformed active employment (649.48 thousand FTE total): place `PIRK-TAM` (EUR 61.32 million, 132.75 thousand FTE), `POHJ-OUL` (EUR 59.88 million, 129.64 thousand FTE), and `KESK-JYV` (EUR 59.23 million, 128.23 thousand FTE) in `TIER_1_EXPANSION`; place `LAPL-ROV` (EUR 47.27 million, 102.33 thousand FTE) and `UUSI-HEL` (EUR 44.67 million, 96.71 thousand FTE) in `TIER_2_STANDARD`; and place `VARS-TUR` (EUR 27.63 million, 59.82 thousand FTE) in `TIER_3_MAINTENANCE`.

## Supplementary Questions

### fmsro_2027_municipal_register_conformed.csv

Conformed six-district statutory equalization register export carrying each approved regional district's physical-workplace corporate payroll (`E1`), harmonized micro-enterprise household (`E2`), and cell-stratified public core-statutory (`E3`) employment in thousands of FTE, total active employment, proportional EUR 300 million allocation share and euro amount, and 2027 statutory grant tier.

### fmsro_2027_register_allocation_model.xlsx

Linked seven-tab Excel register conformation workbook connecting independent corporate payroll, rotating-panel micro-enterprise survey bridge, and two-source public core-statutory schedules into the 2027 EUR 300 million allocation summary, statutory tier chart, 44-variant sensitivity battery, and historical out-of-sample falsification diagnostics.

1. **Conformed 2027 corporate payroll physical-workplace active employment `E1` (thousands of FTE) across all six districts (six-district total 247.97 thousand FTE, band 246.97 to 248.97 thousand FTE):**
   a. PIRK-TAM (Pirkanmaa): 53.15 thousand FTE (band 52.39 thousand FTE to 53.65 thousand FTE).
   b. POHJ-OUL (North Ostrobothnia): 39.57 thousand FTE (band 38.99 thousand FTE to 40.63 thousand FTE).
   c. KESK-JYV (Central Finland): 49.46 thousand FTE (band 48.94 thousand FTE to 50.78 thousand FTE).
   d. LAPL-ROV (Lapland): 36.28 thousand FTE (band 35.75 thousand FTE to 37.34 thousand FTE).
   e. UUSI-HEL (Uusimaa Metro): 48.00 thousand FTE (band 45.42 thousand FTE to 48.89 thousand FTE).
   f. VARS-TUR (Southwest Finland): 21.51 thousand FTE (band 20.94 thousand FTE to 22.14 thousand FTE).

2. **Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise household employment `E2` (thousands of FTE) across all six districts (six-district total 207.46 thousand FTE, band 198.72 to 213.90 thousand FTE):**
   a. PIRK-TAM (Pirkanmaa): 31.79 thousand FTE (band 29.68 thousand FTE to 32.69 thousand FTE).
   b. POHJ-OUL (North Ostrobothnia): 50.47 thousand FTE (band 47.97 thousand FTE to 54.23 thousand FTE).
   c. KESK-JYV (Central Finland): 33.34 thousand FTE (band 32.21 thousand FTE to 35.18 thousand FTE).
   d. LAPL-ROV (Lapland): 45.22 thousand FTE (band 43.21 thousand FTE to 47.40 thousand FTE).
   e. UUSI-HEL (Uusimaa Metro): 28.20 thousand FTE (band 26.30 thousand FTE to 29.01 thousand FTE).
   f. VARS-TUR (Southwest Finland): 18.45 thousand FTE (band 17.21 thousand FTE to 19.16 thousand FTE).

3. **Two-source cell-stratified 2027 public core-statutory employment `E3` (thousands of FTE) across all six districts (six-district total 194.05 thousand FTE, band 192.76 to 195.56 thousand FTE):**
   a. PIRK-TAM (Pirkanmaa): 47.81 thousand FTE (band 47.09 thousand FTE to 48.47 thousand FTE).
   b. POHJ-OUL (North Ostrobothnia): 39.60 thousand FTE (band 38.67 thousand FTE to 40.19 thousand FTE).
   c. KESK-JYV (Central Finland): 45.43 thousand FTE (band 44.82 thousand FTE to 46.12 thousand FTE).
   d. LAPL-ROV (Lapland): 20.84 thousand FTE (band 20.29 thousand FTE to 21.72 thousand FTE).
   e. UUSI-HEL (Uusimaa Metro): 20.52 thousand FTE (band 19.96 thousand FTE to 21.13 thousand FTE).
   f. VARS-TUR (Southwest Finland): 19.86 thousand FTE (band 18.89 thousand FTE to 20.99 thousand FTE).

## Step-by-Step

### Independent step 1: Conformed 2027 corporate payroll physical-workplace active employment (E1)

1. Load `equalization_district_plan_2027.xlsx` (`District_Equalization_Plan`) and filter strictly on `status = APPROVED_2027` to retain the 6 approved regional districts while dropping 2 superseded `DRAFT_2026` rows per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 1.1; set aside the three municipal service distractors (`finnish_public_library_circulation_2026.pdf`, `municipal_winter_road_salt_tonnage_2026.csv`, and `archipelago_commuter_ferry_fuel_2026.xlsx`) per Section 1.2.
2. Load `incomes_register_payroll_2024_2026.csv` (8,090 raw rows), drop 140 exact `payroll_obs_id` replays to retain 7,950 unique employer-year filings across 2,650 employers (1,550 single-site and 1,100 multi-site), standardize 2,226 European slash (`DD/MM/YYYY`) dates, and map 2,650 pre-2025 legacy codes (`FI-D1` through `FI-D6`) via `district_code_crosswalk.csv`. Load `workplace_establishment_directory_2024_2026.csv` (11,315 raw rows), drop 85 exact `site_id` replays to keep 11,230 unique premises (identifying 3,067 `CLOSED` legacy branches to exclude), and load `site_workforce_reconciliation_2025_2026.csv` (5,357 audited site rows covering 616 multi-site employers).
3. On the 616 reconciled multi-site employers' `ACTIVE` premises, fit a fractional-logit quasi-MLE model for head-office FTE share on `log(active_branch_count)` and industry sector indicators (`b0 = 0.593`, `b1_log_nbr = -0.751`, `b2_tech = 0.619`, `b3_forest = -0.301`) alongside the within-firm active-branch log-FTE on log-floor-area elasticity (`gamma = 0.847`). Attribute 2026 payroll FTEs to single-site physical districts directly, use exact audited `ACTIVE` shares for the 616 reconciled multi-site employers, and allocate non-reconciled multi-site employers across `ACTIVE` head offices and `floor_area_sqm^gamma`-weighted `ACTIVE` branches (strictly excluding `CLOSED` sites), dividing by 1,000 per Section 2.1.
4. Confirm distortion magnitude and out-of-sample fit: raw filing district books `UUSI-HEL` at 123.70 thousand FTE (versus 48.00 conformed) because of centralized HQ and `TILI_KESKUS_BUREAU` remitting, whereas equal splitting across all directory addresses (including `CLOSED` branches) drags `UUSI-HEL` down to 27.68 thousand FTE and inflates `VARS-TUR` to 31.57 thousand FTE (versus 21.51 conformed). Validate on a deterministic 50/50 even/odd split of sorted reconciled `employer_id` values predicting held-out firm-district active FTEs (F1 RMSE 3.44 FTE versus 24.70 equal all sites, 19.99 equal active sites, 60.97 raw filing district, and 53.65 dropping bureau filers).

Result: Conformed 2027 corporate payroll physical-workplace active employment `E1` is `PIRK-TAM` 53.15 thousand FTE (band 52.39 to 53.65), `POHJ-OUL` 39.57 thousand FTE (band 38.99 to 40.63), `KESK-JYV` 49.46 thousand FTE (band 48.94 to 50.78), `LAPL-ROV` 36.28 thousand FTE (band 35.75 to 37.34), `UUSI-HEL` 48.00 thousand FTE (band 45.42 to 48.89), and `VARS-TUR` 21.51 thousand FTE (band 20.94 to 22.14) (six-district total 247.97 thousand FTE, band 246.97 to 248.97).

### Independent step 2: Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise employment (E2)

1. Load `micro_labour_panel_survey_2024_2026.csv` (29,010 raw rows), drop 210 exact `segment_obs_id` replays to retain 28,800 unique enumeration-area segments across 12 quarters (`2024-Q1` through `2026-Q4`), standardize 7,470 European slash dates, and map 9,600 pre-2025 legacy codes (`FI-D1` through `FI-D6`). Load `household_frame_2027.xlsx` (`Household_Frame_2027`) filtering strictly on `status = APPROVED_2027` while dropping 2 superseded `DRAFT_2026` rows.
2. Aggregate segment counts (`households_interviewed` offset and `active_micro_fte_count`) by `(quarter, district, urbanicity_stratum, collection_mode, rotation_wave)` and fit a log-link Poisson GLM with district intercepts, rural stratum shift, district-specific linear time trends, calendar-quarter seasonality, separate `WEB_FIRST_1WK` mode shifts for `METRO_CORE` (`0.941`) and `REGIONAL_RURAL` (`0.499`), and separate rotation-wave profiles for `CAPI_4WK` (`W5 = 0.909`) and `WEB_FIRST_1WK` (`W2 = 0.912`, `W3 = 0.806`, `W4 = 0.743`, `W5 = 0.716`), identified by the 2025-Q3 and 2025-Q4 50/50 randomized parallel split.
3. Evaluate each district and stratum's counterfactual 2026 four-quarter average Wave-1 `CAPI_4WK` rate (`collection_mode = CAPI_4WK`, `rotation_wave = 1`) and multiply by approved 2027 `working_age_households_k_2027` per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 2.2: rural-heavy `POHJ-OUL` (`225.0` thousand rural vs `25.0` thousand metro) reaches 50.47 thousand FTE (versus 23.03 raw 2026 web and 37.97 under one pooled national parallel-run bridge scalar `0.606`), while metro-heavy `UUSI-HEL` (`215.0` thousand metro) sits at 28.20 thousand FTE (versus 35.55 under the pooled national scalar and 60.35 under applying the rural Wave-5 scalar `0.357` uniformly).
4. Validate on the 12 `(district x urbanicity_stratum)` 2025-Q3/Q4 randomized parallel `CAPI_4WK` ground-truth cells by bridging the concurrent `WEB_FIRST_1WK` observations back to `CAPI_4WK` (F2 RMSE 9.19 per 1,000 households versus 49.61 pooled national bridge, 60.22 raw web, 12.28 pre-2024 CAPI only, and 133.75 uniform rural-W5 scalar).

Result: Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise household employment `E2` is `PIRK-TAM` 31.79 thousand FTE (band 29.68 to 32.69), `POHJ-OUL` 50.47 thousand FTE (band 47.97 to 54.23), `KESK-JYV` 33.34 thousand FTE (band 32.21 to 35.18), `LAPL-ROV` 45.22 thousand FTE (band 43.21 to 47.40), `UUSI-HEL` 28.20 thousand FTE (band 26.30 to 29.01), and `VARS-TUR` 18.45 thousand FTE (band 17.21 to 19.16) (six-district total 207.46 thousand FTE, band 198.72 to 213.90).

### Independent step 3: Two-source cell-stratified 2027 public core-statutory employment (E3)

1. Load `municipal_treasury_headcount_totals_2024_2026.csv` (288 complete quarterly frame rows; map 96 pre-2025 legacy codes) and `public_hr_detailed_subregister_2024_2026.csv` (15,380 raw rows), drop 160 exact `ehr_obs_id` replays to keep 15,220 unique agency-quarter records, standardize 3,990 European slash dates, and map 3,956 pre-2025 legacy codes.
2. Compute each `(district x institution_group)` cell's 2026 annual average complete Treasury public headcount in thousands of FTE (averaging all 4 quarters of 2026 and dividing by 1,000, i.e., dividing 2026 summed quarterly FTEs by 4,000) and pair it with the 2026 headcount-weighted `core_statutory_fte / agency_total_fte` share observed inside that exact `(district x institution_group)` cell in the e-HR sub-register. National 2026 core-statutory shares diverge sharply across institutional groups (`HEALTH_WELFARE` 90.0%, `EDUCATION_RESEARCH` 87.0%, `MUNICIPAL_ADMIN` 42.7%, `PUBLIC_UTILITIES` 25.5%), while e-HR onboarding coverage runs in opposite directions (`VARS-TUR` Health 95.8% vs Utilities 16.8%; `PIRK-TAM` Health 19.6% vs Utilities 92.6%).
3. Multiply each cell's complete 2026 Treasury headcount by its cell-specific e-HR core-statutory share and sum across all four institutional groups per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 2.3: `PIRK-TAM` reaches 47.81 thousand FTE and `KESK-JYV` reaches 45.43 thousand FTE (versus 35.02 and 29.83 under unstratified regional pooled shares and 15.10 / 11.27 raw partial e-HR counts), while `VARS-TUR` sits at 19.86 thousand FTE (versus 30.50 under regional pooled shares that overweight its high-coverage Health/Education agencies).
4. Validate out-of-sample on public agencies newly onboarded to e-HR in 2026 (absent in 2025), predicting their observed 2026 core-statutory share in percentage points strictly from 2025 cell shares (F3 RMSE 1.59 pp versus 29.25 pp regional pooled share, 27.94 pp national pooled share `60.8%`, 46.55 pp coverage-unadjusted raw share, and 31.94 pp 1.25x regional extrapolation).

Result: Two-source cell-stratified 2027 public core-statutory employment `E3` is `PIRK-TAM` 47.81 thousand FTE (band 47.09 to 48.47), `POHJ-OUL` 39.60 thousand FTE (band 38.67 to 40.19), `KESK-JYV` 45.43 thousand FTE (band 44.82 to 46.12), `LAPL-ROV` 20.84 thousand FTE (band 20.29 to 21.72), `UUSI-HEL` 20.52 thousand FTE (band 19.96 to 21.13), and `VARS-TUR` 19.86 thousand FTE (band 18.89 to 20.99) (six-district total 194.05 thousand FTE, band 192.76 to 195.56).

### Combine

Sum each district's three conformed employment blocks (`Total = E1 + E2 + E3` in thousands of FTE) at full floating-point precision, allocate the fixed EUR 300 million fund strictly proportionally (`300 * Total_r / 649.48`), and assign statutory 2027 grant tiers against inclusive 120 thousand FTE (`TIER_1_EXPANSION`) and 85 thousand FTE (`TIER_2_STANDARD`, else `TIER_3_MAINTENANCE`) per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 1.1: `PIRK-TAM` 132.75 thousand FTE -> EUR 61.32 million (20.44%, TIER_1_EXPANSION; E1 53.15, E2 31.79, E3 47.81), `POHJ-OUL` 129.64 thousand FTE -> EUR 59.88 million (19.96%, TIER_1_EXPANSION; E1 39.57, E2 50.47, E3 39.60), `KESK-JYV` 128.23 thousand FTE -> EUR 59.23 million (19.74%, TIER_1_EXPANSION; E1 49.46, E2 33.34, E3 45.43), `LAPL-ROV` 102.33 thousand FTE -> EUR 47.27 million (15.76%, TIER_2_STANDARD; E1 36.28, E2 45.22, E3 20.84), `UUSI-HEL` 96.71 thousand FTE -> EUR 44.67 million (14.89%, TIER_2_STANDARD; E1 48.00, E2 28.20, E3 20.52), `VARS-TUR` 59.82 thousand FTE -> EUR 27.63 million (9.21%, TIER_3_MAINTENANCE; E1 21.51, E2 18.45, E3 19.86). Minimum clearance from any statutory tier cutoff is 8.23 thousand FTE; across all 3,136 Cartesian combinations of the 14 Step 1, 16 Step 2, and 14 Step 3 blind estimators, 0 flip any district's grant tier (minimum Cartesian margin 7.48 thousand FTE).

## Alternative Answers / Paths

Valid routes:
- Nonparametric sector-by-branch-bin weighted cell means for Step 1 (`V_S1_cell_wmean_direct`) and linear active-branch floor weighting (`V_S1_qmle_linear_floor`): place `UUSI-HEL` at 47.88 to 47.99 thousand FTE and `VARS-TUR` at 21.48 to 21.54 thousand FTE, preserving every statutory grant tier unchanged.
- Full model-allocated fractional logit for Step 1 (`V_S1_qmle_model_all`, scoring even reconciled firms from fitted HQ/floor equations): places `UUSI-HEL` at 48.31 thousand FTE and `VARS-TUR` at 21.44 thousand FTE with identical tiers.
- Nonparametric 2025-Q3/Q4 parallel-overlap stratum-and-wave ratio bridge for Step 2 (`V_S2_np_allw_overlap`) and quasi-negative-binomial GLM (`V_S2_nb_quasi`): place `POHJ-OUL` at 52.42 to 49.01 thousand FTE and `UUSI-HEL` at 27.20 to 27.60 thousand FTE, preserving every grant tier.
- Weighted log-rate least squares (`V_S2_wls_log`) and Huber-robust log-rate bridge (`V_S2_huber_log`) for Step 2: place `POHJ-OUL` at 50.48 to 50.54 thousand FTE and `UUSI-HEL` at 28.47 to 28.51 thousand FTE, preserving every tier.
- Three-year pooled cell-stratified e-HR shares (`V_S3_cell_hw_all3yr`) and empirical Bayes shrunk cell shares (`V_S3_emp_bayes_26`) for Step 3: place `PIRK-TAM` at 47.93 to 47.78 thousand FTE and `VARS-TUR` at 19.85 to 20.00 thousand FTE, keeping every tier unchanged.
- Additive logistic GLM cell shares (`V_S3_glm_add_26`) and quarter-matched 2026 cell stratification (`V_S3_qtr_matched_26`) for Step 3 (matching `V_JOINT_robust` with zero flips across all 3,136 Cartesian combinations): place `PIRK-TAM` at 47.86 to 47.82 thousand FTE and `VARS-TUR` at 19.39 to 19.86 thousand FTE, filing identical statutory tiers across all six districts.

Tempting wrong approaches:
- Standard rigorous shortcut splitting multi-site payroll equally across all directory premises including `CLOSED` branches (Step 1), applying one pooled national 2025-Q3/Q4 parallel-run ratio `0.606` across all strata and waves (Step 2), and multiplying complete regional Treasury totals by unstratified regional pooled e-HR core shares (Step 3): drops `PIRK-TAM` (119.47 thousand FTE), `POHJ-OUL` (119.75 thousand FTE), and `KESK-JYV` (106.28 thousand FTE) out of `TIER_1_EXPANSION` and demotes `UUSI-HEL` (83.41 thousand FTE) into `TIER_3_MAINTENANCE`, ruled out by composite out-of-sample falsification F1-F3 (10.33x versus 1.00x golden; `F1` 24.70 vs 3.44 FTE, `F2` 49.61 vs 9.19 per 1,000 households, `F3` 29.25 vs 1.59 pp).
- Raw administrative extract workflow using unadjusted payroll filing districts (Step 1), unbridged 2026 `WEB_FIRST_1WK` survey rates (Step 2), and raw partial e-HR onboarded core counts (Step 3): inflates `UUSI-HEL` to 161.51 thousand FTE (`TIER_1_EXPANSION`, EUR 105.32 million) while collapsing `PIRK-TAM` (81.45 thousand FTE), `POHJ-OUL` (79.84 thousand FTE), `KESK-JYV` (49.16 thousand FTE), and `LAPL-ROV` (51.69 thousand FTE) into `TIER_3_MAINTENANCE`, ruled out by composite falsification F1-F3 (17.85x versus 1.00x golden).
