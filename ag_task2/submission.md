## Tags

Domain: Survey Research & Official Statistics
Subdomain: Census, Register & Administrative Data Quality
Analysis Type: Data Extraction & Conformation (ETL / Pipeline Build)

## Final Recommendation

Designate Harju Urban, Harju Rural, Tartu, and Saare for Mandatory Field Re-Enumeration rather than Direct Register Publication, and certify Ida-Viru, Parnu, Laane-Viru, and Viljandi for Direct Register Publication for Estonia's CY 2026 occupied dwelling census. Year-end address-frame drift drives Tartu to 10.24% while keeping recently canvassed Laane-Viru at 0.51%. Primary-residence tax-threshold crossing misclassification lifts Harju Rural to 5.48% and holds Parnu at 5.22%. Origin-attributed inter-county duplicate-registration cascades lift Saare to 5.23% while lowering Ida-Viru to 1.67%.

## Supplementary Questions

### empdro_2026_dwelling_register_audit.xlsx

Linked six-sheet workbook opening on Certification Summary with all eight counties' C1, C2, C3, and total error rates against the statutory ceiling, plus component schedules and route comparisons.

1. County CY 2026 year-end address-frame drift rate (C1, % of occupied dwellings) at the 31 December 2026 certification date:
a. Tartu: 10.24% (band 9.93% to 10.55%).
b. Laane-Viru: 0.51% (band 0.34% to 0.95%).
2. County CY 2026 valuation-roll primary-residence misclassification rate (C2, % of occupied dwellings) under 2026 municipal exemption caps:
a. Harju Rural: 5.48% (band 5.32% to 5.65%).
b. Parnu: 5.22% (band 5.06% to 5.37%).
3. County annual origin-attributed inter-county duplicate-registration error rate (C3, % per year over 2022-2026):
a. Saare: 5.23% (band 5.07% to 5.38%).
b. Ida-Viru: 1.67% (band 1.62% to 1.77%).

### empdro_2026_census_certification_briefing.pptx

Six-slide executive deck opening on the eight county designations and primary drivers, followed by C1, C2, and C3 diagnostic slides and variant stability.

## Step-by-Step

### Independent step 1: Nonlinear canvass-cycle address-frame drift (C1)

1. Read `county_canvass_schedule_2026.xlsx` (96 municipalities), `municipal_field_canvass_register_2016_2026.csv` (400 FULL_CANVASS completions, excluding 1061 interim desk SPOT_CHECK events per the operations circular), and `municipal_canvass_audit_history_2020_2026.csv` (24096 raw rows, dropping 96 exact replays to keep 24000 unique audits across 16687 ISO and 7313 Estonian dates). Reconstruct each audit's elapsed cycle fraction `q(t)` and each county's 31 December 2026 phase (Tartu 0.9851, Laane-Viru 0.0100).
2. Test linear versus curved drift across cycle phase. Linear OLS intercepts collapse across all 8 counties around 2.748% (homogeneity chi-squared per degree of freedom 1.057), tempting a pooled-intercept linear ramp (substituting the inverse-variance-pooled OLS intercept 2.748% into unpooled county slopes; joint constrained OLS flips the same two counties) that reads Tartu 7.80% and Laane-Viru 2.77% (county historical mean reads 5.41% and 3.97%). Adding `q^2` rejects linearity in every county (minimum |t| = 10.5; Tartu +24.8, Laane-Viru -17.0), and 2026 held-out RMSE favors nonlinear curves (1.697 vs 1.806 percentage points).
3. Fit county-specific weighted nonlinear power/exponential curves (`S1_v01_nls_wls`) and evaluate at each municipality's 31 December 2026 cycle phase (identical to county-mean phase evaluation within 0.00001 percentage points). All 8 county estimates: Harju Urban 4.35%, Harju Rural 2.58%, Tartu 10.24%, Ida-Viru 4.29%, Parnu 1.68%, Laane-Viru 0.51%, Viljandi 3.28%, Saare 3.65%.
Result: Year-end address-frame drift C1 equals Tartu 10.24% (band 9.93% to 10.55%) and Laane-Viru 0.51% (band 0.34% to 0.95%).

### Independent step 2: Additive tax-threshold crossing misclassification (C2)

1. Deduplicate `dwelling_exemption_audits_2022_2026.csv` (48192 raw rows, removing 192 exact replays to keep 48000 unique batches across 33479 ISO and 14521 Estonian dates) and join annual `primary_exemption_cap_eur` from `municipal_tax_parameters_2022_2026.csv` (600 district-year rows) onto both historical audits and the 24000 active 2026 parcels in `parcel_valuation_roll_2026.csv` (2026 parcels above cap: Harju Rural 97.5%, Parnu 53.2%).
2. Test additive versus multiplicative crossing response across the six-fold county baseline range. Smooth valuation models omitting tax caps read Harju Rural 0.62% when fit on pre-2026 (2022-2025) audits (1.60% on 2022-2026 audits), while standard multiplicative Poisson log-link GLMs read Harju Rural 3.87% and Parnu 6.09% (Log-OLS reads 3.02% and 11.67%). Local jumps across the cap stay flat additive (2.87 to 3.41 percentage points) while log-ratios collapse 3.23 times (0.70 to 2.26), and additive crossing dominates 2026 held-out RMSE in both linear percentage points (1.277 vs Poisson 1.897 and Log-OLS 3.661) and log space (0.9394 vs Log-OLS 1.0883).
3. Fit the weighted identity-scale crossing model (step jump 3.100 percentage points plus 0.314 per EUR 10 thousand excess) and average predictions across each county's 2026 valuation roll: Harju Urban 5.91%, Harju Rural 5.48%, Tartu 0.47%, Ida-Viru 2.20%, Parnu 5.22%, Laane-Viru 4.94%, Viljandi 0.57%, Saare 2.57%.
Result: Primary-residence misclassification C2 equals Harju Rural 5.48% (band 5.32% to 5.65%) and Parnu 5.22% (band 5.06% to 5.37%).

### Independent step 3: Synoptic-stripped duplicate-registration cascade source attribution (C3)

1. Deduplicate `daily_district_duplicate_telemetry_2022_2026.csv` (73240 raw rows, dropping 240 exact replays to keep 73000 district-day rows across 40 districts and 1825 days) and average the five districts per county into daily county series alongside the 248 certified episodes in `duplication_incident_bulletins_2022_2026.csv`.
2. Remove each county's baseline median and the daily cross-county median synoptic wave (standard deviation 13.52 per 10 thousand dwellings), then standardize each county's residual by its own quiet-day MAD dispersion scale computed on the 337 quiet days outside the four days before through one day after any certified bulletin (quiet counties: Saare 0.85, Laane-Viru 0.82, Viljandi 0.86, Parnu 0.85; noisy counties: Ida-Viru 2.87, Harju Urban 2.37; full-series MAD yields identical Saare 5.23% and Ida-Viru 1.67%, inside the band). Tabulating bulletins directly by alert county reads Ida-Viru 5.20% and Saare 1.74% (100.0% alert-day match), and a raw 15.0/10k residual search still misses Saare (1.74%). Standardized lag-3 cross-correlation from Saare to Ida-Viru is +0.521 versus +0.019 reverse (asymmetry +0.503).
3. Re-attribute each bulletin to the earliest upstream county clearing z >= 4.5 within 5 days prior to alert date (71 Saare to Ida-Viru cascades and 16 Laane-Viru to Harju Urban cascades) and divide each county's five-year cumulative impact by 5 per the certification notice: Harju Urban 3.29%, Harju Rural 2.99%, Tartu 1.02%, Ida-Viru 1.67%, Parnu 1.60%, Laane-Viru 3.47%, Viljandi 1.24%, Saare 5.23%.
Result: Origin-attributed duplicate-registration burden C3 equals Saare 5.23% (band 5.07% to 5.38%) and Ida-Viru 1.67% (band 1.62% to 1.77%).

### Combine

Load the active 2026 dwelling frame from `county_dwelling_frame_2026.xlsx` (`Active_2026_Frame`, 584.0 thousand occupied dwellings; 8 Preliminary_2025_Frame rows and unrelated facilities, street-lighting, and port-cargo records excluded per the notice). Sum `Total = C1 + C2 + C3` against the inclusive 10.00% Mandatory Field Re-Enumeration ceiling: Harju Urban 13.55%, Tartu 11.73%, Harju Rural 11.05%, and Saare 11.45% require Mandatory Field Re-Enumeration (4 counties); Laane-Viru 8.92%, Parnu 8.50%, Ida-Viru 8.15%, and Viljandi 5.10% qualify for Direct Register Publication (4 counties). Each independent step alone moves the certification call when dropped: dropping Step 1 flips Tartu to 9.29% and Laane-Viru to 11.18%; dropping Step 2 alone flips Harju Rural below the ceiling to 9.44% (while lifting Parnu to 9.38%, still below 10.00%, with Parnu breaching at 10.57% when Step 1 is also dropped alongside Step 2, and 10.42% when Steps 1 and 3 are both dropped alongside Step 2); dropping Step 3 flips Saare to 7.97% and Ida-Viru to 11.68%. Across all 1728 full Cartesian combinations of 12 defensible estimators per step, there are 0/1728 call flips with a worst-case ceiling margin of 0.661 percentage points (simulation seed 7409; all file-based estimators deterministic).

## Alternative Answers / Paths

Valid routes:
1. Alternative Step 1 nonlinear canvass-decay models (12 core variants plus cubic WLS, natural/B-splines, LOESS, and Binomial logit deg-4) stay inside Tartu 9.93% to 10.55% and Laane-Viru 0.34% to 0.95% and preserve all eight county calls.
2. Alternative Step 2 additive tax-crossing estimators (12 variants including OLS, Huber IRLS, ridge, per-county slopes, 2022-2025 / 2024-2026 / 2026-only windows, identity-link binomial IRLS, quadratic excess, and 120-district fixed effects) stay inside Harju Rural 5.32% to 5.65% and Parnu 5.06% to 5.37% and preserve all eight calls.
3. Alternative Step 3 synoptic-stripped quiet-baseline onset estimators (12 variants varying median/trimmed/Huber/PCA1 synoptic stripping, quiet MAD/SD/IQR or full MAD dispersion, z thresholds 4.0 to 5.5, and 3-to-5-day lookbacks) stay inside Saare 5.07% to 5.38% and Ida-Viru 1.62% to 1.77% and preserve all eight calls.

Tempting wrong approaches:
1. Rigorous standard-ML route (pooled-intercept linear canvass ramp + multiplicative Poisson log-link crossing GLM + formal incident-bulletin county attribution): misclassifies six counties, flipping Tartu down to 9.30% (Direct Publication), Harju Rural down to 9.92% (Direct Publication), Saare down to 8.01% (Direct Publication), Laane-Viru up to 10.41% (Re-Enumeration), Parnu up to 10.42% (Re-Enumeration), and Ida-Viru up to 11.11% (Re-Enumeration). Ruled out by data checks: quadratic curvature minimum |t| = 10.5 and 2026 RMSE (1.697 vs 1.806 pp), 2026 additive vs Poisson RMSE (1.277 vs 1.897 pp) with 3.23 times log-ratio collapse, and the notice's origin-attribution rule backed by lag-3 CCF asymmetry (+0.503).
2. Reflex and partial one-fact fixes (county historical means, unpooled linear canvass slopes, smooth valuation models without caps or multiplicative Log-OLS crossing, and synoptic-stripped raw 15.0/10k threshold searches without quiet-MAD standardization): reflex misclassifies five counties (Tartu 6.90%, Harju Rural 7.57%, Saare 8.63%, Ida-Viru 11.42%, Laane-Viru 11.47%), and each partial one-fact fix (unpooled linear Tartu 9.37%, Log-OLS Parnu 14.95%, raw 15/10k Saare 7.97%) flips county calls. Ruled out by the same pinned certification definitions and 2026 held-out and directed lag-3 CCF data checks.
