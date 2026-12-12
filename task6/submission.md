## Tags
Domain: General Statistics & Data Science
Subdomain: Exploratory Data Analysis & Distribution Assessment
Task type: Industrial Bulk-Mineral Quality Distribution Modeling and Surcharge Dial Setting
Analysis type: Descriptive & Distribution

## Final Recommendation
For 2026 under the Pohjola 2026 Bulk-Mineral Quality Tariff Specification, set quality-guarantee surcharge dials to EUR 30 per kilotonne for Dolomite Gravel and Talc Powder, EUR 24 per kilotonne for Quartz Sand, and EUR 18 per kilotonne for Apatite Concentrate, Olivine Grit, and Feldspar Fines, with no mineral stream placed on the EUR 12 per kilotonne level. True 64-tonne commercial barge-lot impurity rejection above 14.0 reaches 213.93 per 1,000 lots on Quartz Sand, 176.94 on Dolomite Gravel, and 122.73 on Feldspar Fines. Expected 2026 stale-certificate fallback exposure reaches 295.45 hours per 1,000 analyzer operating hours on Dolomite Gravel and 139.75 on Apatite Concentrate, dropping to 48.88 on Olivine Grit under its lengthened 14.5-hour cache validity timer. Expected 2026 silo-chute off-grade discharge reaches 317.37 per 1,000 kilotonnes on Talc Powder and 169.95 on Olivine Grit, while falling to 79.41 on Apatite Concentrate under the 2026 quarry bench feed.

## Supplementary Questions

### pohjola_2026_surcharge_dials.json
Machine-readable billing feed carrying the six mineral streams' 2026 surcharge dials, unrounded composite exposures, component 2026 distribution forecasts, specification bands, and 2025 chronological verification summary.

1. Expected 2026 commercial 64-tonne barge-lot impurity rejection rate (true barge-lot impurity strictly above 14.0 per 1,000 shipped lots):
   a. Quartz Sand: 213.93 per 1,000 lots (band 207.51 to 220.35).
   b. Feldspar Fines: 122.73 per 1,000 lots (band 104.38 to 142.23).
   c. Dolomite Gravel: 176.94 per 1,000 lots (band 171.63 to 185.12).
   d. Olivine Grit: 67.81 per 1,000 lots (band 46.76 to 86.27).
   e. Talc Powder: 61.96 per 1,000 lots (band 57.17 to 77.04).
   f. Apatite Concentrate: 87.61 per 1,000 lots (band 81.33 to 105.51).

2. Expected 2026 stale-certificate fallback hours (per 1,000 active inline analyzer operating hours under ratified 2026 cache timers):
   a. Quartz Sand (ratified 2026 timer 6.4 hours): 44.74 hours per 1,000 operating hours (band 43.40 to 46.57).
   b. Feldspar Fines (ratified 2026 timer 5.8 hours): 41.93 hours per 1,000 operating hours (band 40.32 to 43.32).
   c. Dolomite Gravel (ratified 2026 timer 2.0 hours): 295.45 hours per 1,000 operating hours (band 286.59 to 309.30).
   d. Olivine Grit (ratified 2026 timer 14.5 hours): 48.88 hours per 1,000 operating hours (band 43.94 to 61.23).
   e. Talc Powder (ratified 2026 timer 4.8 hours): 118.91 hours per 1,000 operating hours (band 115.31 to 123.05).
   f. Apatite Concentrate (ratified 2026 timer 2.8 hours): 139.75 hours per 1,000 operating hours (band 135.56 to 143.94).

### pohjola_2026_distribution_workbook.xlsx
Eight-sheet formula-linked Excel review workbook linking the Surcharge Dials decision sheet, Archive Audit reconciliation, Barge Lot Impurity, Analyzer Cache Fallback, Silo Chute Discharge, 2025 Holdout Checks, Specification Sensitivity across 36 defensible estimators and 14 routes, and Method Notes.

3. Expected 2026 full-year silo-chute off-grade discharge rate (per 1,000 kilotonnes under the 2026 quarry bench feed profile):
   a. Quartz Sand: 177.44 per 1,000 kilotonnes (band 172.11 to 182.76).
   b. Feldspar Fines: 129.29 per 1,000 kilotonnes (band 125.42 to 134.12).
   c. Dolomite Gravel: 64.48 per 1,000 kilotonnes (band 62.55 to 66.42).
   d. Olivine Grit: 169.95 per 1,000 kilotonnes (band 163.20 to 183.67).
   e. Talc Powder: 317.37 per 1,000 kilotonnes (band 294.00 to 332.66).
   f. Apatite Concentrate: 79.41 per 1,000 kilotonnes (band 74.05 to 88.71).

4. Chronological 2023 to 2024 trained (first 731 archive days), 2025 held-out (remaining 273 days) validation checks across observable archive slices:
   a. Barge-lot 8-spear exceedance check (F1, trained on 2023 to 2024 1-to-4 spear grabs, six-stream RMSE per 1,000 lots): selected variance-component model 15.06 versus raw empirical 90.86, 3-lot block-resampling 56.95 (seed 61601), and pooled ICC 32.36.
   b. Cache-timer 4.0-hour fallback check (F2, trained on 2023 to 2024 windows at 6.0 hours or higher, six-stream RMSE hours per 1,000 operating hours): selected left-truncated renewal model 13.01 versus pooled raw average 151.61, linear timer regression 54.25, and untruncated spell duration fit 77.66.
   c. Divergent density-layer chute check (F3, pooled six-stream RMSE on top 30 percent of 2025 days by absolute light-minus-dense stratum spread departure from 2023 to 2024 mean, per 1,000 kilotonnes): selected stratified receptor model 15.66 versus raw mean 41.04, daily bulk seasonal OLS 27.15, bulk plus density OLS 25.97, and pooled cross-stream layers 28.28.

## Step-by-Step

### Independent step 1: Commercial 64-tonne barge-lot impurity rejection rates
1. Read lot_impurity_assays_2023_2025.csv (54,420 raw rows) and remove 420 exact duplicate lot_id rows once, retaining 54,000 unique shipped barge lots (9,000 per stream across January 2023 through September 2025). Read field_sampling_logs_2023_2025.csv (54,260 raw rows), strip the UTF-8 byte-order mark and trailing whitespace, normalize 15,171 Finnish DD.MM.YYYY date strings to ISO format, remove 260 duplicate lot_id rows, and join 1-to-1 on lot_id.
2. Audit impurity_index across probe_spears (v in 1, 2, 4, 8 standard 2-kilogram spears per composite jar). Linear regressions of impurity_index on probe_spears confirm zero mean shift across all streams (for example Feldspar Fines t-statistic -0.31 and Quartz Sand 0.18), whereas sample variance falls sharply with 1 divided by v (Feldspar Fines empirical variance drops from 27.693 at 1 spear to 5.588 at 8 spears; Quartz Sand drops from 22.989 to 9.825).
3. Fit a per-stream heteroskedastic Normal variance-component model Var(Y given v) = tau_g squared + sigma_g squared divided by v by maximum likelihood, separating irreducible between-lot standard deviation tau_g from single-spear sampling standard deviation sigma_g. Fitted parameters confirm distinct stream intraclass correlations: Feldspar Fines mu 12.252, tau 1.504, sigma 5.007 (ICC 0.083); Quartz Sand mu 11.764, tau 2.821, sigma 3.914 (ICC 0.342); Dolomite Gravel mu 11.555, tau 2.637, sigma 4.227 (ICC 0.280).
4. Verify specification accuracy on chronological 2025 held-out 8-spear lots from 2023 to 2024 1-to-4 spear fits (RMSE 15.06 per 1,000 lots versus 90.86 raw empirical, 56.95 lot block-resampling, and 32.36 pooled ICC), then evaluate upper-tail exceedance above 14.0 at commercial 64-tonne barge support (32,000 2-kilogram spear equivalents, matching the infinite-support tau_g limit to within 0.04 per 1,000).
Result: Quartz Sand 213.93, Dolomite Gravel 176.94, Feldspar Fines 122.73, Apatite Concentrate 87.61, Olivine Grit 67.81, and Talc Powder 61.96 expected rejected commercial barge lots per 1,000 shipped lots.

### Independent step 2: Expected 2026 stale-certificate fallback hours
1. Read operating_schedule_2026.csv (12 raw rows), retain only the 6 RATIFIED (2025-10-14) stream rows, and exclude the 6 superseded PRELIMINARY (2025-08-29) rows. Read controller_cache_config_history_2023_2025.csv (720 contiguous UTC windows across 4 active parallel analyzers per stream, 96,384.0 analyzer operating hours per stream) and controller_fallback_spells_2023_2025.csv (11,846 raw rows), removing 180 exact duplicate spell_id rows to retain 11,666 unique fallback spells matched by spell_start_utc to their active cache_ttl_hours window.
2. Because each blending controller serves cached quality certificates across the configured cache_ttl_hours window L_p (4.0, 6.0, 9.0, or 12.0 hours) before entering fallback, an observed spell duration W_i equals D_i minus L_p strictly conditioned on upstream outage duration D_i exceeding L_p, leaving shorter outages unlogged. Reconstruct full outage durations D_i = W_i + L_p alongside window exposure H_p and count N_p.
3. Fit a per-stream left-truncated Poisson-LogNormal renewal likelihood jointly over window counts N_p with effective exposure H_p * S_D(L_p) and truncated spell densities f_D(W_i + L_p). Key fitted parameters: Dolomite Gravel arrival rate 56.92 per 1,000 hours, log-duration mean 1.875, SD 0.441; Olivine Grit arrival rate 76.05, mu 2.213, SD 0.450; Apatite Concentrate arrival rate 32.90, mu 1.860, SD 0.428.
4. Verify chronological out-of-regime extrapolation by fitting on 2023 to 2024 windows with L at least 6.0 hours and predicting 2025 4.0-hour fallback rates (RMSE 13.01 hours per 1,000 hours versus 151.61 pooled average, 54.25 linear TTL OLS, and 77.66 untruncated duration fit), then integrate expected 2026 fallback hours lambda_g * E[(D - L_2026)+] at each stream's ratified 2026 timer.
Result: Dolomite Gravel 295.45 (at 2.0 hours), Apatite Concentrate 139.75 (2.8 hours), Talc Powder 118.91 (4.8 hours), Olivine Grit 48.88 (14.5 hours), Quartz Sand 44.74 (6.4 hours), and Feldspar Fines 41.93 (5.8 hours) expected stale-certificate fallback hours per 1,000 analyzer operating hours.

### Independent step 3: Expected 2026 silo-chute off-grade discharge rates
1. Read silo_discharge_quality_2023_2025.csv (6,099 raw rows) and remove 75 duplicate discharge_day_id rows to obtain 6,024 unique stream-days (1,004 days per stream). Read kiln_discharge_batches_2023_2025.csv (54,768 raw rows), remove 310 duplicate batch_id rows to retain 54,458 kiln discharge batches, and confirm daily batch means reconcile to daily_bulk_contaminant_ppm and daily_bulk_density_kg_m3. Read quarry_2026_bench_assays.csv (10,800 cores, 1,800 per stream).
2. Compare 2023 to 2025 kiln-batch distributions against 2026 quarry bench cores. One-dimensional marginal distributions are unchanged (for example Talc Powder historical contaminant mean 23.92 ppm SD 12.16 versus 2026 mean 24.02 ppm SD 12.13, and historical density 1451.2 versus 2026 1450.6 kg/m3), but joint density-contaminant correlation reverses from +0.788 in 2023 to 2025 to -0.795 in 2026.
3. Construct daily density-stratum feed concentrations across three vertical silo density bands (below 1,300, 1,300 to 1,600, and 1,600 kg/m3 or above) from kiln_discharge_batches_2023_2025.csv and fit per-stream non-negative least squares with annual Fourier seasonal terms. Stratified receptor models lift explanatory R-squared sharply over bulk-only seasonal regressions: Talc Powder 0.871 vs 0.608 (light-stratum slope 7.465), Apatite Concentrate 0.809 vs 0.558 (dense-stratum slope 4.296), and Olivine Grit 0.787 vs 0.599 (light-stratum slope 3.750).
4. Verify chronological predictive power on 2025 divergent-layer days trained on 2023 to 2024 (RMSE 15.66 per 1,000 kilotonnes versus 27.15 bulk OLS, 25.97 bulk plus density OLS, and 28.28 pooled cross-stream layers), then evaluate annualized 2026 expected chute off-grade rates against the 2026 quarry bench density strata.
Result: Talc Powder 317.37, Quartz Sand 177.44, Olivine Grit 169.95, Feldspar Fines 129.29, Apatite Concentrate 79.41, and Dolomite Gravel 64.48 expected off-grade discharge units per 1,000 kilotonnes.

### Combine: 2026 composite exposure and surcharge dial assignment
1. Apply the tariff specification's additive exposure formula E_g = 0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g (unrounded EUR per kilotonne) independently to each stream and map against the boundary cuts 12.0, 18.0, and 24.0 EUR per kilotonne, excluding finnish_rail_freight_tariffs_2023_2025.csv and tampere_turku_energy_and_barge_costs_2023_2025.xlsx as separate logistics records.
2. Resulting 2026 composite exposures and surcharge dials: Dolomite Gravel EUR 27.23/kt -> EUR 30/kt (margin 3.23); Talc Powder EUR 26.60/kt -> EUR 30/kt (margin 2.60); Quartz Sand EUR 21.20/kt -> EUR 24/kt (margin 2.80); Apatite Concentrate EUR 15.73/kt -> EUR 18/kt (margin 2.27); Olivine Grit EUR 14.88/kt -> EUR 18/kt (margin 2.88); Feldspar Fines EUR 14.57/kt -> EUR 18/kt (margin 2.57). All 1,728 Cartesian crosses across the 12x12x12 specification battery preserve the exact six-stream call with 0 dial flips and worst boundary margin 1.00 EUR per kilotonne.

## Alternative Answers / Paths

### Valid routes (all filing the identical six-stream 2026 dial vector)
1. Infinite-support and REML variance components on Step 1: using exact infinite-spear support (tau_g only) yields Feldspar Fines 122.69, Quartz Sand 213.92, and Dolomite Gravel 176.93 per 1,000 lots (REML yields 122.79, 213.96, 176.96); every stream keeps its exact dial.
2. Method-of-moments WLS variance regression and Student-t MLE (df=25) on Step 1: WLS MoM yields Feldspar Fines 121.45 and Quartz Sand 213.97 per 1,000 lots; Student-t MLE yields 120.70 and 208.98; zero dial flips.
3. Gamma and Inverse-Gaussian left-truncated renewal MLEs on Step 2: Gamma yields Dolomite Gravel 301.75, Apatite Concentrate 140.26, and Olivine Grit 47.20 hours per 1,000 hours; Inverse-Gaussian yields 295.60, 139.62, and 48.63; zero dial flips.
4. Weibull, Log-Logistic, and joint Poisson-count plus excess-rate GMM on Step 2: Weibull yields Dolomite Gravel 308.04 and Olivine Grit 50.14; joint GMM yields 290.27 and 48.47; zero dial flips.
5. Empirical density-quantile bins (4, 5, or 6 bins) on Step 3: 4-bin quantile NNLS yields Talc Powder 309.05, Olivine Grit 167.28, and Apatite Concentrate 84.41; 6-bin NNLS yields 314.44, 172.01, and 79.08; zero dial flips.
6. Binless continuous Gaussian density kernel and smooth 3-center RBF density basis on Step 3: Gaussian kernel yields Talc Powder 331.27, Olivine Grit 182.43, and Apatite Concentrate 74.53; smooth RBF yields 315.73, 169.70, and 79.43; zero dial flips.

### Tempting wrong approaches (ruled out by data and 2025 chronological checks)
1. Rigorous single-file standard suite (20-lot block-resampling with seed 61601 on Step 1, linear TTL OLS on Step 2, and daily bulk contaminant plus seasonal OLS on Step 3): collapses Feldspar Fines R1 to 25.83 and Quartz Sand to 7.00, understates Dolomite Gravel R2 at 205.15 and Olivine Grit at 0.00, and predicts zero 2026 shift on Step 3 (Talc Powder 145.12, Apatite Concentrate 180.49), producing a wrong dial vector (EUR 18/kt: Quartz Sand, Dolomite Gravel, Talc Powder, Apatite Concentrate; EUR 12/kt: Feldspar Fines, Olivine Grit) that misprices five of six streams. Ruled out by all three 2025 chronological checks: F1 RMSE 56.95 vs 15.06, F2 RMSE 54.25 vs 13.01, and F3 RMSE 27.15 vs 15.66 (composite normalized error ratio 3.23 versus 1.00).
2. Direct empirical archive rates and untruncated spell fits: raw assay exceedance inflates Feldspar Fines R1 to 307.89 and Quartz Sand to 281.56; pooled historical fallback rates understate Dolomite Gravel at 64.21 while inflating Olivine Grit to 247.23 (untruncated LogNormal still collapses Dolomite Gravel to 148.24); and historical bulk means miss the 2026 quarry stratification reversal entirely, filing a wrong call (EUR 30/kt: Quartz Sand, Olivine Grit; EUR 24/kt: Feldspar Fines, Dolomite Gravel, Talc Powder, Apatite Concentrate) that misprices all six streams. Ruled out by 2025 checks F1 (90.86), F2 (151.61), and F3 (41.04; composite error ratio 6.77 versus 1.00).
