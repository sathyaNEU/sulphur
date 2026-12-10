## Tags

Domain: Banking, Credit & Financial Risk (collections and recovery)
Task type: Collections & Recovery
Analysis type: Opportunity Sizing & Decision Support

## Final Recommendation

Convert three regional SME default portfolios (`BORD-NAQ`, `LYON-ARA`, and `TOUL-OCC`) to Valois Credit Recouvrement in-house workout servicing while retaining external debt collection agency servicing on `NANT-PDL`, `STRA-GES`, and `LILL-HDF`. Across the three independent regional servicing models, the three converted portfolios post strong consensual restructuring recovery lifts (`BORD-NAQ` 13.52 pp, `LYON-ARA` 14.15 pp, `TOUL-OCC` 12.39 pp versus `LILL-HDF` 6.02 pp), durable active payment-plan collection yields (`BORD-NAQ` 78.77%, `LYON-ARA` 77.68%, `TOUL-OCC` 77.04% versus `STRA-GES` 65.67%), and low post-reform judicial enforcement cost rates (`BORD-NAQ` 4.22%, `LYON-ARA` 4.10%, `TOUL-OCC` 4.58% versus `NANT-PDL` 14.99%).

## Supplementary Questions

### valois_mandate_conversion_2027.xlsx

Linked seven-tab valuation workbook connecting independent regional schedules for consensual restructuring recovery lift, active payment-plan collection yield, and direct judicial enforcement cost rate into the 2027 regional mandate conversion bridge and sensitivity tables.

1. **Projected 2027 consensual restructuring 24-month recovery lift (percentage points of defaulted principal) across all six regional portfolios:**
   a. BORD-NAQ (Bordeaux / Nouvelle-Aquitaine): 13.52 pp (band 11.65 pp to 14.29 pp).
   b. LYON-ARA (Lyon / Auvergne-Rhone-Alpes): 14.15 pp (band 11.21 pp to 15.39 pp).
   c. TOUL-OCC (Toulouse / Occitanie): 12.39 pp (band 9.53 pp to 14.28 pp).
   d. NANT-PDL (Nantes / Pays de la Loire): 6.87 pp (band 5.84 pp to 8.50 pp).
   e. STRA-GES (Strasbourg / Grand Est): 8.10 pp (band 6.69 pp to 10.03 pp).
   f. LILL-HDF (Lille / Hauts-de-France): 6.02 pp (band 4.45 pp to 8.19 pp).

2. **Projected 2027 active payment-plan realizable collection yield (% of scheduled 2027 principal) across all six regional portfolios:**
   a. BORD-NAQ (Bordeaux / Nouvelle-Aquitaine): 78.77% (band 76.40% to 81.14%).
   b. LYON-ARA (Lyon / Auvergne-Rhone-Alpes): 77.68% (band 75.35% to 80.02%).
   c. TOUL-OCC (Toulouse / Occitanie): 77.04% (band 74.73% to 79.36%).
   d. NANT-PDL (Nantes / Pays de la Loire): 73.96% (band 71.74% to 76.18%).
   e. STRA-GES (Strasbourg / Grand Est): 65.67% (band 63.14% to 67.65%).
   f. LILL-HDF (Lille / Hauts-de-France): 73.56% (band 71.34% to 75.77%).

3. **Projected 2027 principal-weighted direct judicial and bailiff enforcement cost rate (% of defaulted principal) across all six regional portfolios:**
   a. BORD-NAQ (Bordeaux / Nouvelle-Aquitaine): 4.22% (band 4.09% to 4.39%).
   b. LYON-ARA (Lyon / Auvergne-Rhone-Alpes): 4.10% (band 3.75% to 4.37%).
   c. TOUL-OCC (Toulouse / Occitanie): 4.58% (band 4.44% to 4.73%).
   d. NANT-PDL (Nantes / Pays de la Loire): 14.99% (band 14.54% to 15.45%).
   e. STRA-GES (Strasbourg / Grand Est): 13.72% (band 12.97% to 14.14%).
   f. LILL-HDF (Lille / Hauts-de-France): 12.87% (band 12.48% to 13.26%).

### valois_conversion_schedule_2027.csv

Six-row regional mandate conversion schedule ordered by descending net conversion surplus carrying each jurisdiction's conversion call, three headline model rates with bands, DCA benchmark, and projected 2027 net conversion surplus.

## Step-by-Step

### Independent step 1: 2027 consensual restructuring 24-month recovery lift

1. Load `sme_workout_outcomes_2021_2026.csv` (27,312 raw rows), deduplicate 312 exact `workout_account_id` extract replays to keep 27,000 unique defaulted SME accounts (14,099 on `CONSENSUAL_RESTRUCTURING`), trim incidental whitespace, parse `EUR` / comma currency strings, and map 9,831 pre-2023 legacy branch aliases via the `Regional_Crosswalk` sheet of `mandate_conversion_schedule_2027.xlsx` per `Valois_Collections_Operations_Manual_2026.pdf` Sections 1.2 and 1.3.
2. Join `restructuring_committee_dockets_2021_2026.csv` (18,793 raw rows; 194 duplicate `docket_id` rows removed; 4,500 `REJECTED` and `WITHDRAWN` dockets filtered out) strictly on `decision_status = APPROVED` (14,099 dockets matching approved workouts 1-to-1) to recover each restructured account's exact `committee_date` elapsed approval time (median 3.85 months in `LYON-ARA` and 3.75 months in `LILL-HDF`).
3. Split each account's 24-month post-default observation interval at `committee_date` so pre-approval waiting time contributes person-time to standard collection (`Z(t) = 0`) and post-approval time contributes to consensual restructuring (`Z(t) = 1`), and fit regional 1-month time-varying piecewise-exponential cause-specific hazards for `CURED` and `WRITTEN_OFF` adjusting for standardized `bureau_score` and `collateral_ratio` (`LYON-ARA` cure HR 2.060, write-off HR 0.509; `LILL-HDF` cure HR 1.338, write-off HR 0.820). By contrast, static covariate-balanced AIPW on `workout_track` absorbs early self-cures (44.93% under 4 months in `LYON-ARA`) and early write-offs (40.24% under 4 months in `LILL-HDF`) into immortal pre-approval waiting time, filing `LYON-ARA` at -3.18 pp and `LILL-HDF` at 26.45 pp (raw static averages -4.46 pp and 30.99 pp; dropping exits under 3 months 6.48 pp and 23.51 pp), all ruled out on held-out 2024-2025 active-risk-set exits between months 2 and 18 (active-risk-set MAE 6.443 pp for static AIPW, 9.035 pp direct, 2.160 pp 3-month drop versus 1.180 pp for time-varying PWE).
4. Integrate each account's counterfactual 24-month cumulative cure, write-off, and open-at-24-month probabilities under `Z = 1` versus `Z = 0` weighted by empirical collateral-adjusted conditional recovery severities (baseline `CURED` 83.95%, `WRITTEN_OFF` 17.88%, `OPEN` at month 24 44.04% per `Valois_2027_Mandate_Conversion_Charter.pdf` Section 2.1) and average across each region's defaulted SME population.

Result: Projected 2027 consensual restructuring 24-month recovery lifts are `BORD-NAQ` 13.52 pp (band 11.65 pp to 14.29 pp), `LYON-ARA` 14.15 pp (band 11.21 pp to 15.39 pp), `TOUL-OCC` 12.39 pp (band 9.53 pp to 14.28 pp), `NANT-PDL` 6.87 pp (band 5.84 pp to 8.50 pp), `STRA-GES` 8.10 pp (band 6.69 pp to 10.03 pp), and `LILL-HDF` 6.02 pp (band 4.45 pp to 8.19 pp).

### Independent step 2: 2027 active payment-plan realizable collection yield

1. Load `active_arrangement_payments_2024_2026.csv` (108,851 raw monthly rows), deduplicate 465 exact `payment_id` replay rows to keep 108,386 monthly payment observations across 6,022 installment plans active on 31 December 2026, and fit the active-survivor monthly paying ratio (`cash_collected_eur / scheduled_installment_eur`) on regional intercept, elapsed plan age, borrower tier (`TIER_A`, `TIER_B`, `TIER_C`), and calendar-month seasonality.
2. Load `arrangement_origination_register_2021_2026.csv` (15,128 raw rows; 128 duplicate `arrangement_plan_id` rows removed to keep 15,000 permanent historical originations; 4,998 legacy branch aliases mapped via `Regional_Crosswalk`), and exclude the 5,772 naturally matured paid-off plans whose `origination_date + plan_tenor_months <= 2026-12-31` per `Valois_Collections_Operations_Manual_2026.pdf` Section 2.1, isolating the 9,228 unmatured origination risk set (`BORD-NAQ` 1,303 unmatured vs 1,197 matured; `STRA-GES` 1,755 unmatured vs 745 matured).
3. Fit regional tier-specific Weibull current-status survival curves `S(a | region, tier)` on whether each unmatured plan remains active on 31 December 2026 (`STRA-GES` `k = 1.619`, scale `25.56` months, unmatured survival 37.95%; `BORD-NAQ` `k = 1.021`, scale `138.62` months, unmatured survival 83.73%). By contrast, projecting the live survivor payment-ratio curve with zero 2027 breakage files `STRA-GES` at 89.38% and `BORD-NAQ` at 82.53% (live tape mean 90.58% and 83.46%), while taking raw `active / all originated` without removing matured plans crushes `BORD-NAQ` to 64.59% (`raw active / all` 43.64%). Held-out even-month unmatured survival across four age bins (`0-12`, `12-24`, `24-36`, `36-60` months) rules out every shortcut (MAE 31.719 pp zero-breakage, 33.581 pp raw active/all, 14.463 pp national pooled breakage versus 2.714 pp regional current-status Weibull).
4. Project each active December 2026 plan over its remaining 2027 contractual tenor months `u = 1..min(12, ceil(tenor - age_0))`, multiplying scheduled installment by conditional survival `S(age_0 + u - 0.5 | tier) / S(age_0 | tier)` and expected monthly paying ratio, and divide total projected 2027 cash by total scheduled 2027 installments per `Valois_2027_Mandate_Conversion_Charter.pdf` Section 2.2.

Result: Projected 2027 active payment-plan realizable collection yields are `BORD-NAQ` 78.77% (band 76.40% to 81.14%), `LYON-ARA` 77.68% (band 75.35% to 80.02%), `TOUL-OCC` 77.04% (band 74.73% to 79.36%), `NANT-PDL` 73.96% (band 71.74% to 76.18%), `STRA-GES` 65.67% (band 63.14% to 67.65%), and `LILL-HDF` 73.56% (band 71.34% to 75.77%).

### Independent step 3: 2027 direct judicial and bailiff enforcement cost rate

1. Load `judicial_enforcement_costs_2021_2026.csv` (21,824 raw rows), deduplicate 224 exact `litigation_case_id` replays to retain 21,600 unique enforcement cases (19,442 `CLOSED` with finalized disbursements and 2,158 `IN_LITIGATION` carrying interim progress advances only per `Valois_Collections_Operations_Manual_2026.pdf` Section 3.2), and map 7,315 pre-2023 legacy branch aliases through `Regional_Crosswalk`.
2. Align each case's `filing_date` against the regional commercial-tribunal `TARIFF_SCHEDULE_UPDATE` circular effective dates in `regional_court_registry_log_2021_2026.csv` (54 notices: `TOUL-OCC` `2025-08-01`, `BORD-NAQ` / `LYON-ARA` / `LILL-HDF` / `NANT-PDL` `2025-09-01`, `STRA-GES` `2025-10-01`) per Operations Manual Section 3.1 ("tariffs follow the regional schedule in effect on the case filing date"), identifying 2,672 closed post-reform filings across all six regions.
3. Fit a Gamma log-link GLM on finalized closed cases modeling `billed_legal_cost_eur / (principal_eur_k * 1000)` on `case_type` (`ORDER_TO_PAY`, `ASSET_SEIZURE`, `CONTESTED_COURT`), `85 / principal_eur_k` interacted with `case_type`, `collateral_status`, regional base effects, and `region x post_reform` filing-date shifts (recovering fitted regional tariff multipliers `TOUL-OCC` 0.383x, `BORD-NAQ` 0.536x, `LYON-ARA` 0.554x versus `LILL-HDF` 1.737x, `STRA-GES` 1.794x, `NANT-PDL` 2.237x). By contrast, national closed cost averages trended downward across filing years (8.17% in 2021 to 5.20% in 2026) and raw `NANT-PDL` closed averages appeared muted (6.79% in 2021 to 7.82% in 2026) because slow `CONTESTED_COURT` filings remained open in December 2026, causing a pooled 2021-2026 Gamma GLM with global year trend to file `TOUL-OCC` at 10.74% and `NANT-PDL` at 7.63% (raw 2021-2026 mean 10.29% and 6.93%; raw 2026 closed-year mean 7.64% and 9.26%; unstratified post-reform closed mean 3.43% and 9.92%). Held-out 2026 closed filings evaluated by `(region, case_type)` rule out every alternative (MAE 3.599 pp pooled GLM, 3.656 pp raw mean, 3.780 pp 2026 closed-year, 0.400 pp unstratified post-reform versus 0.171 pp post-reform stratified GLM).
4. Score all 3,600 projected 2027 enforcement cases in `target_2027_enforcement_roster.csv` under `post_reform = 1` and compute each region's principal-weighted average enforcement cost rate per `Valois_2027_Mandate_Conversion_Charter.pdf` Section 2.3.

Result: Projected 2027 principal-weighted direct judicial and bailiff enforcement cost rates are `BORD-NAQ` 4.22% (band 4.09% to 4.39%), `LYON-ARA` 4.10% (band 3.75% to 4.37%), `TOUL-OCC` 4.58% (band 4.44% to 4.73%), `NANT-PDL` 14.99% (band 14.54% to 15.45%), `STRA-GES` 13.72% (band 12.97% to 14.14%), and `LILL-HDF` 12.87% (band 12.48% to 13.26%).

### Combine: 2027 regional SME workout mandate conversion decision

1. Filter `mandate_conversion_schedule_2027.xlsx` to `schedule_status = BINDING_2027` (6 binding regional mandates, dropping 2 superseded `DRAFT_2026` rows) and exclude all three corporate and context files (`paris_headquarters_it_licensing_budget_2027.xlsx`, `france_banque_sme_insolvency_index_2019_2026.csv`, `external_dca_call_center_sla_2024_2026.csv`) per Charter Sections 1.2 and 1.3.
2. Evaluate Charter Section 2's additive EUR millions identity (`Flow_Vol * Lift / 100 + Plan_Vol * (Yield - DCA_Benchmark) / 100 - Enf_Vol * Cost_Rate / 100`) across all six jurisdictions: `BORD-NAQ` EUR +6.024M (flow EUR +5.625M, plan EUR +2.020M, enforcement cost EUR 1.621M), `LYON-ARA` EUR +5.984M (flow EUR +6.297M, plan EUR +1.289M, enforcement cost EUR 1.601M), `TOUL-OCC` EUR +4.163M (flow EUR +4.983M, plan EUR +1.389M, enforcement cost EUR 2.209M), `NANT-PDL` EUR +0.055M (flow EUR +2.913M, plan EUR +4.309M, enforcement cost EUR 7.167M), `STRA-GES` EUR -2.743M (flow EUR +3.192M, plan EUR -0.241M, enforcement cost EUR 5.694M), `LILL-HDF` EUR -3.031M (flow EUR +2.635M, plan EUR -0.493M, enforcement cost EUR 5.173M).
3. Under Charter Section 1.1's EUR 1.80M annual hurdle and 3-region cap, exactly 3 regional portfolios qualify and convert in descending surplus order (`BORD-NAQ` EUR +6.024M, `LYON-ARA` EUR +5.984M, `TOUL-OCC` EUR +4.163M; combined surplus EUR 16.171M), while `NANT-PDL` (EUR +0.055M, EUR -1.745M below hurdle), `STRA-GES` (EUR -2.743M), and `LILL-HDF` (EUR -3.031M) remain outsourced. Independence lattice: dropping Step 1 alone flips the call to `LILL-HDF, NANT-PDL, STRA-GES` (`LYON-ARA` EUR -1.727M); dropping Step 2 alone flips to `BORD-NAQ, LYON-ARA, STRA-GES` (`STRA-GES` EUR +8.115M); dropping Step 3 alone flips to `BORD-NAQ, LYON-ARA, NANT-PDL` (`TOUL-OCC` EUR +1.197M, `NANT-PDL` EUR +3.574M); dropping any two steps flips to `LILL-HDF, NANT-PDL, STRA-GES` or `BORD-NAQ, NANT-PDL, STRA-GES`. Across all 2,744 blind cross-specification combinations (`14 x 14 x 14`), 0 flips occur with worst-case hurdle clearance EUR 0.898M (2.85x max family spread), and all six +/-10% single-stream perturbations keep the exact same 3 conversions.

## Alternative Answers / Paths

Valid routes:
1. **Parametric time-varying Weibull competing-risks hazard for restructuring lift (`V_S1_weibull_tv`):** Replacing 1-month PWE with continuous time-varying Weibull cause-specific hazards yields `LYON-ARA` 13.55 pp and `LILL-HDF` 6.36 pp (`BORD-NAQ` EUR +5.878M, `LYON-ARA` EUR +5.719M, `TOUL-OCC` EUR +3.758M), converting the exact same 3 regions.
2. **Discrete-time monthly logistic or complementary log-log hazard for restructuring lift (`V_S1_disc_logit` / `V_S1_disc_cloglog`):** Modeling monthly active-risk-set cure and write-off hazards via logistic regression yields `LYON-ARA` 12.04 pp and `LILL-HDF` 6.83 pp (cloglog 11.91 pp and 6.91 pp), converting the exact same 3 regions.
3. **Nonparametric isotonic PAVA current-status survival for payment-plan yield (`V_S2_isotonic_pava`):** Replacing parametric Weibull breakage with pool-adjacent-violators monotone survival over 3-month age bins yields `STRA-GES` 65.50% and `BORD-NAQ` 78.70% (worst hurdle clearance EUR 1.896M), converting the exact same 3 regions.
4. **Piecewise-exponential or Log-Logistic current-status survival for payment-plan yield (`V_S2_pwe_6m` / `V_S2_loglogistic`):** Fitting 6-month PWE yields `STRA-GES` 65.42% and `BORD-NAQ` 78.70% (Log-Logistic 65.16% and 78.74%), converting the exact same 3 regions.
5. **Uniform Q4-2025 or 2026 filing-date cutoff or IPCW post-reform GLM for enforcement cost (`V_S3_uniform_2025Q4` / `V_S3_uniform_2026` / `V_S3_ipcw_post_gamma`):** Applying a uniform `2025-10-01` filing cut without reading individual tribunal circular dates yields `TOUL-OCC` 4.59% and `NANT-PDL` 15.03% (`2026-01-01` cut 4.62% and 14.71%; IPCW strictly post-reform GLM 4.62% and 14.91%), converting the exact same 3 regions.
6. **Joint alternative specification (`V_JOINT_robust`):** Combining time-varying Weibull (`V_S1_weibull_tv`), nonparametric isotonic PAVA (`V_S2_isotonic_pava`), and uniform Q4-2025 stratified GLM (`V_S3_uniform_2025Q4`) simultaneously yields `BORD-NAQ` EUR +5.847M, `LYON-ARA` EUR +5.637M, and `TOUL-OCC` EUR +3.718M (worst hurdle clearance EUR 1.877M), converting the exact same 3 regions across all 2,744 Cartesian combinations.

Tempting wrong approaches:
1. **Static covariate-balanced AIPW on `workout_track` + zero-breakage live-tape payment curve + pooled 2021-2026 Gamma GLM with global year trend (Rigorous Standard route):** Balancing baseline bureau score and collateral on static `workout_track` files `LYON-ARA` at -3.18 pp and `LILL-HDF` at 26.45 pp; modeling live survivor payment ratios with zero 2027 breakage files `STRA-GES` at 89.38% and `BORD-NAQ` at 82.53%; fitting a pooled 2021-2026 Gamma GLM with a global year trend files `TOUL-OCC` at 10.74% and `NANT-PDL` at 7.63%. This completely inverts all six regions, wrongly converting `LILL-HDF, NANT-PDL, STRA-GES` (`STRA-GES` EUR +16.903M, `NANT-PDL` EUR +16.614M, `LILL-HDF` EUR +13.154M) while rejecting `BORD-NAQ` (EUR -0.666M), `LYON-ARA` (EUR -1.307M), and `TOUL-OCC` (EUR -4.117M). It is ruled out by standard practice against immortal-time and survivor selection biases, Operations Manual Section 3.1's filing-date tariff rule, and out-of-time data checks across all three archives (composite error 12.75x golden: active-risk-set MAE 6.443 vs 1.180 pp, unmatured survival MAE 31.719 vs 2.714 pp, 2026 filing cost MAE 3.599 vs 0.171 pp).
2. **Raw archive averages or one-step calendar/ratio shortcuts:** Taking raw averages across all three archives converts `LILL-HDF, NANT-PDL, STRA-GES` (composite error 13.59x); applying a one-step `<3m` drop for restructuring lift puts `LYON-ARA` at 6.48 pp and `LILL-HDF` at 23.51 pp (converting `LILL-HDF, NANT-PDL, STRA-GES`); applying raw `active / all originated` without excluding naturally matured plans crushes `BORD-NAQ` to 64.59% (converting 0 regions); taking raw 2026 closed-year enforcement costs or unstratified post-reform closed filings puts `NANT-PDL` at 9.26% or 9.92% (wrongly converting `NANT-PDL` at EUR +2.794M or EUR +2.479M). Each shortcut is ruled out by Charter Section 2's forward definitions, Operations Manual Section 2.1's maturity rule and Section 3.1's filing-date tariff rule, and out-of-time data checks across all three archives (composite error 12.12x for one-step shortcuts and 3.50x for cutoff shortcuts).
