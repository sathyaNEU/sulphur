## Tags

- Domain: General Statistics & Data Science
- Subdomain: Scaling laws
- Analysis Type: Forecasting & Predictive Modeling
- Answer Shape: Scenarios with the point where the call flips
- Deliverables: `alouette_fy2027_scaling_forecast.xlsx`, `alouette_fy2027_deployment_brief.pptx`

## Final Recommendation

Deploy GeoFormer-v5 for Laurentian-Flood and Coastal-Delta and hold Prairie-Wheat and Boreal-Timber on incumbent GeoFormer-v4 under Alouette Release Standard ALOUETTE-REL-2027-01.

Occupancy-deconvolved unseen-parcel baseline error for GeoFormer-v4 stands at 0.1072 for Prairie-Wheat, 0.1113 for Boreal-Timber, and 0.1173 for Coastal-Delta. Pre-fusion Level-1B radiometry establishes causal SpecFuse-v2 error multipliers of 0.6790 for Laurentian-Flood, 0.7217 for Coastal-Delta, and 0.8334 for Boreal-Timber. Cross-modality three-block Kruskal deconvolution sets the Boreal-Timber 12B/1.8B scaling ratio at 0.9043 with true GeoFormer-v4 errors of 0.2525 on Boreal-Timber and 0.1863 on Prairie-Wheat.

## Supplementary Questions

### alouette_fy2027_scaling_forecast.xlsx

Five-sheet workbook holding the four-vertical FY2027 deployment decision table with live formulas (Laurentian-Flood point forecast 5.21% and 90% predictive upper bound 5.70% against 6.20% ceiling, DEPLOY; Coastal-Delta 5.75% and 6.18% against 6.85% ceiling, DEPLOY; Prairie-Wheat 7.65% and 7.95% against 5.40% ceiling, HOLD; Boreal-Timber 8.39% and 8.77% against 7.50% ceiling, HOLD), unseen-parcel linkage estimates, causal SpecFuse-v2 attribution diagnostics, cross-modality scaling-ladder deconvolution, and estimation-uncertainty sensitivity ranges.

1. Unseen-parcel GeoFormer-v4 baseline segmentation error proportion (`e_base`, 0 to 1 scale):
   a. Prairie-Wheat: 0.1072 (band 0.0994 to 0.1155).
   b. Boreal-Timber: 0.1113 (band 0.1046 to 0.1166).
   c. Coastal-Delta: 0.1173 (band 0.1080 to 0.1264).
   d. Laurentian-Flood: 0.1204.

2. Causal SpecFuse-v2 preprocessing error multiplier (`rho_pipe`, dimensionless ratio of mean segmentation error with SpecFuse-v2 active relative to legacy preprocessing):
   a. Laurentian-Flood: 0.6790 (band 0.6543 to 0.7260).
   b. Coastal-Delta: 0.7217 (band 0.6915 to 0.7685).
   c. Boreal-Timber: 0.8334 (band 0.8037 to 0.8598).
   d. Prairie-Wheat: 0.8557.

3. Cross-modality latent-class GeoFormer-v4 true error proportion (`0 to 1` scale) and 12.0B/96.0B vs 1.8B/16.0B scaling ratio (`phi_scale`, dimensionless):
   a. Boreal-Timber 12B/1.8B scaling ratio `phi_scale`: 0.9043 (band 0.8614 to 0.9469).
   b. Boreal-Timber GeoFormer-v4 true anchor error: 0.2525 (band 0.2187 to 0.2919).
   c. Prairie-Wheat GeoFormer-v4 true anchor error: 0.1863 (band 0.1775 to 0.2081).
   d. Remaining scaling ratios and v4 true errors: Prairie-Wheat `phi_scale` 0.8334, Laurentian-Flood `phi_scale` 0.6379 (v4 true error 0.1055), Coastal-Delta `phi_scale` 0.6790 (v4 true error 0.1204).

### alouette_fy2027_deployment_brief.pptx

Six-slide executive presentation opening directly on deploying Laurentian-Flood (point 5.21%, `U_90` 5.70% vs 6.20%) and Coastal-Delta (point 5.75%, `U_90` 6.18% vs 6.85%) while holding Prairie-Wheat (point 7.65%, `U_90` 7.95% vs 5.40%) and Boreal-Timber (point 8.39%, `U_90` 8.77% vs 7.50%), followed by entity-linkage diagnostics, causal radiometry attribution, cross-modality rater-panel scaling checks, and flip-threshold sensitivity ranges.

## Step-by-Step

### Independent step 1: Unseen-parcel GeoFormer-v4 baseline error across cadastral parcel strata

1. Read `v4_swath_ingest_ledger_2024_2026.csv` (34,663 raw ingest rows), canonicalize spaces and hyphens on MGRS tile strings (2,145 drifted rows), retain the latest `ingest_timestamp` per `swath_key` (1,142 superseded rows removed), exclude 940 `ABORTED_CLOUD` passes, and map the 14 FY2025 legacy municipal codes using `municipal_amalgamations_2025.csv` per Release Standard Section 4, yielding 32,581 committed swath passes totaling 65,600 parcel hits.
2. Join committed stratum hit counts `K_z`, cadastral parcel counts `M_z` from `cadastral_parcel_density_2026.tsv` (2,304 strata), and individual evaluated parcels from `v4_eval_parcel_scores_2025_2026.parquet` (220,419 parcels, 18,567 segmentation errors). Taking raw evaluated parcel averages (the hurried read) gives 0.0565 on Prairie-Wheat, 0.0860 on Boreal-Timber, and 0.0978 on Coastal-Delta, while naively dropping all key-colliding `K_z >= 1` strata gives 0.2561, 0.2155, and 0.2244 because dense uniform strata (`M_z >= 35`) almost always record at least one swath hit.
3. Verify the physical overlap gradient inside `K_z >= 1` strata using the exact occupancy probability `p_ov = 1 - (1 - 1/M_z)^K_z`: on Prairie-Wheat, empirical error falls from 0.1189 where `p_ov < 0.15` to 0.0306 where `p_ov >= 0.55`, refuting both raw pooling and collision deletion.
4. Fit the binomial occupancy-deconvolution maximum likelihood model `e_obs,z = expit(x_z' beta) * (1 - (1 - kappa) * p_ov,z)` controlling for `log(M_z)`, land-cover class, area bracket, and quarter, evaluate parcel-weighted unseen-parcel error (`p_ov = 0`), and compute 16-MGRS-tile leave-one-tile-out jackknife log standard errors holding the full-vertical evaluated parcel distribution fixed (`0.0244` Prairie-Wheat, `0.0300` Laurentian-Flood, `0.0326` Boreal-Timber, `0.0263` Coastal-Delta).
Result: Unseen-parcel GeoFormer-v4 baseline error is 0.1072 for Prairie-Wheat (band 0.0994 to 0.1155), 0.1113 for Boreal-Timber (band 0.1046 to 0.1166), 0.1173 for Coastal-Delta (band 0.1080 to 0.1264), and 0.1204 for Laurentian-Flood.

### Independent step 2: Causal SpecFuse-v2 preprocessing error multipliers from pre-fusion downlink radiometry

1. Deduplicate `specfuse_shadow_telemetry_2025_2026.csv` (48,522 raw rows; 1,412 superseded pulls removed) by latest `pull_timestamp` per `scene_id` per Release Standard Section 4.1, inner-join onto `l1b_raw_downlink_radiometry_2025_2026.tsv` (49,547 rows, excluding 2,437 unscheduled calibration passes without segmentation outcomes) to form 47,110 paired production scenes, and merge exogenous `fpga_slot_assigned` from `ground_station_fpga_schedule_2025_2026.json` (1,106 reservation windows).
2. Confirm stage execution order directly in the timestamps and `pipeline_stage_audit_2026.html`: `downlink_utc` precedes `telemetry_write_utc` by 14.0 to 48.0 minutes on every scene, establishing `post_fusion_snr_db` and `post_fusion_cloud_idx` as post-treatment telemetry outputs rather than pre-treatment confounders.
3. Diagnose post-treatment collider distortion and pre-fusion confounding: adjusting for all columns in `specfuse_shadow_telemetry_2025_2026.csv` raises `R^2` to 0.902 on Laurentian-Flood (versus 0.403 pre-fusion) yet induces a strong negative partial correlation between `specfuse_v2_active` and strictly earlier `raw_l1b_snr_db` (`r = -0.466` on Laurentian-Flood, `-0.439` on Coastal-Delta) and flips kitchen-sink AIPW (with standard propensity clipping) to 1.2988 on Laurentian-Flood, 1.2765 on Coastal-Delta, and 1.0731 on Boreal-Timber (while unadjusted ratios give 0.8457, 0.8858, and 0.9575 due to synoptic cloud routing).
4. Estimate each vertical's causal error multiplier `rho_pipe` via doubly-robust AIPW with logistic propensity and log-linear/Poisson outcome regressions adjusting strictly for pre-fusion covariates (`raw_l1b_cloud_frac`, `raw_l1b_snr_db`, `aerosol_haze_idx`, `solar_zenith_deg`, `off_nadir_deg`, and `station_id`), computing influence-function log standard errors (`0.0094` Laurentian-Flood, `0.0093` Coastal-Delta, `0.0048` Boreal-Timber, `0.0045` Prairie-Wheat), and corroborate independently via exogenous `fpga_slot_assigned` 2SLS IV (0.7056 on Laurentian-Flood, 0.7469 on Coastal-Delta, 0.8305 on Boreal-Timber).
Result: Causal SpecFuse-v2 error multiplier is 0.6790 for Laurentian-Flood (band 0.6543 to 0.7260), 0.7217 for Coastal-Delta (band 0.6915 to 0.7685), 0.8334 for Boreal-Timber (band 0.8037 to 0.8598), and 0.8557 for Prairie-Wheat.

### Independent step 3: Cross-modality latent-class anchor error and 12B/1.8B scaling ratios

1. Load `geoformer_training_benchmarks_2024_2026.csv` (1,272 vertical scores across 318 runs) joined to `model_compute_registry_2024_2026.jsonl`, alongside `benchmark_rater_panels_2025_2026.parquet` (64,000 tile reviews across 5 anchor checkpoints per vertical with binary flags from the optical heuristic tagger, SAR specialist, airborne LiDAR/thermal specialist, and model prediction).
2. Test conditional independence on the 4-rater `2^4` contingency tables across the five anchor checkpoints: standard 4-rater conditional-independence Dawid-Skene EM fails goodness-of-fit massively on Boreal-Timber (`G^2 = 1,158.2` on 30 df) and Prairie-Wheat (`G^2 = 580.2` on 30 df), producing biased GeoFormer-v4 errors of 0.0729 and 0.1094 and biased Boreal-Timber `phi_scale` of 0.6578; direct Chinchilla NLS on raw tagger disagreement yields 0.7016 on Boreal-Timber (and 0.8694 on Laurentian-Flood).
3. Fit the nonparametrically identified three-block Kruskal multinomial MLE pairing optical `(heuristic_tagger_flag, model_pred_flag)` jointly against conditionally independent `sar_reviewer_flag` and `lidar_thermal_flag`, cutting `2^4` deviance to `G^2 = 17.8` on 20 df on Boreal-Timber and `13.9` on 20 df on Prairie-Wheat while recovering true anchor error rates (`0.2525` Boreal-Timber v4, `0.1863` Prairie-Wheat v4, `0.1055` Laurentian-Flood v4, `0.1204` Coastal-Delta v4).
4. Fit a direct OLS linear observation map regressing each vertical's five Kruskal true anchor errors on its paired 3,200-tile QA-panel disagreement rate `mean(heuristic_tagger_flag != model_pred_flag)`, apply that map to invert all 318 benchmark runs (sorted by `params_billions`, `tokens_billions`, `run_id`) onto the true-error scale, fit the five-parameter Chinchilla scaling law `E + A * N^(-alpha) + B * D^(-beta)` by nonlinear least squares to evaluate `phi_scale = L(12.0B, 96.0B) / L(1.8B, 16.0B)`, and propagate anchor-panel plus benchmark uncertainty via 36 deterministic bootstrap replicates (`numpy.random.default_rng(20271294 + 31 * vertical_index)` with vertical order `0=Prairie-Wheat, 1=Laurentian-Flood, 2=Boreal-Timber, 3=Coastal-Delta`; each replicate draws multinomial counts ordered on binary bitmask `(heuristic_tagger_flag<<3)|(sar_reviewer_flag<<2)|(lidar_thermal_flag<<1)|model_pred_flag` for the five anchors in ascending `params_billions` order solved via three-block spectral moments, then draws 318 benchmark run indices with replacement via `rng.integers`; alternate seeds and full Kruskal-EM resamples leave every deployment call and graded band unchanged), giving log standard errors `0.0169` Prairie-Wheat, `0.0615` Laurentian-Flood, `0.0106` Boreal-Timber, and `0.0499` Coastal-Delta.
Result: Boreal-Timber 12B/1.8B scaling ratio `phi_scale` is 0.9043 (band 0.8614 to 0.9469), Boreal-Timber GeoFormer-v4 true anchor error is 0.2525 (band 0.2187 to 0.2919), and Prairie-Wheat GeoFormer-v4 true anchor error is 0.1863 (band 0.1775 to 0.2081); remaining vertical scaling ratios are 0.8334 for Prairie-Wheat, 0.6379 for Laurentian-Flood, and 0.6790 for Coastal-Delta.

### Combine

Applying Release Standard ALOUETTE-REL-2027-01 Section 2 (`E_{m,2027} = 100 * e_base * rho_pipe * phi_scale` and `U_{90,m} = E_{m,2027} * exp(1.28155 * SE_log)` at full floating-point precision) yields Laurentian-Flood point forecast 5.21% and `U_90` 5.70% against its 6.20% ceiling (+0.50 pp headroom, DEPLOY), Coastal-Delta point forecast 5.75% and `U_90` 6.18% against its 6.85% ceiling (+0.67 pp headroom, DEPLOY), Prairie-Wheat point forecast 7.65% and `U_90` 7.95% against its 5.40% ceiling (-2.55 pp, HOLD), and Boreal-Timber point forecast 8.39% and `U_90` 8.77% against its 7.50% ceiling (-1.27 pp, HOLD). Operational facility logs (`cluster_power_pue_2025_2026.csv` and `ground_station_antenna_maintenance_2025_2026.xml`) sit outside SLA error qualification per Section 2.1.

## Alternative Answers / Paths

Valid routes:

1. Occupancy-linkage specifications using Poisson occupancy (`1 - exp(-K/M)`), log-link regression, quadratic log-density splines, weighted or Huber nonlinear least squares, or 8-bin/10-bin nonparametric density stratification controlling for land-cover, parcel-area, and seasonal strata: Prairie-Wheat `e_base` spans 0.1026 to 0.1123, Boreal-Timber spans 0.1079 to 0.1133, Coastal-Delta spans 0.1115 to 0.1229, and every specification deploys Laurentian-Flood and Coastal-Delta while holding Prairie-Wheat and Boreal-Timber.
2. Pre-fusion L1B causal estimators across linear or quadratic AIPW, linear or quadratic log-OLS, 4% or 8% trimmed IPW, Poisson GLM, or exogenous FPGA-slot 2SLS IV: Laurentian-Flood `rho_pipe` spans 0.6746 to 0.7056, Coastal-Delta spans 0.7132 to 0.7469, Boreal-Timber spans 0.8287 to 0.8348, and every specification preserves the exact rollout slate.
3. Cross-modality latent-class deconvolution using Qu-Tan-Kutner Gaussian random-effects conditional dependence or three-view `(model_pred, sar_reviewer, lidar_thermal)` marginal MLE paired with L2, Huber, soft-L1, log-space, weighted, or coupled-compute Chinchilla fits: Boreal-Timber `phi_scale` spans 0.8886 to 0.9198, while calibrating the observation map against benchmark CSV `observed_tagger_error` rather than paired QA-panel disagreement shifts Laurentian-Flood `phi_scale` to 0.5802 and Coastal-Delta to 0.6993, and every specification preserves the exact rollout slate.
4. Linear first-order delta-method upper bound `E * (1 + 1.28155 * SE_log)` instead of log-normal `E * exp(1.28155 * SE_log)`: shifts `U_90` by less than 0.05 percentage points and preserves the identical rollout slate across every full-sample covariate-adjusted estimator combination (paired QA-panel single-step `U_90` ranges: Prairie-Wheat 7.60% to 8.32%, Laurentian-Flood 5.33% to 6.01% and 5.18% under benchmark-CSV calibration, Boreal-Timber 8.50% to 8.93%, Coastal-Delta 5.83% to 6.48%).

Tempting wrong approaches:

1. Reading raw evaluated GeoFormer-v4 parcel errors (0.0565 Prairie-Wheat, flipping Prairie-Wheat to 4.18% DEPLOY; or dropping all `K_z >= 1` collisions to 0.2561, flipping all four verticals to HOLD) alongside controlling for post-fusion telemetry `post_fusion_snr_db` and `post_fusion_cloud_idx` in `specfuse_shadow_telemetry_2025_2026.csv` (1.2988 Laurentian-Flood and 1.2765 Coastal-Delta, flipping both to HOLD at 10.89% and 10.94%): ruled out by Release Standard Section 3.1 (unseen-parcel scope), the steep occupancy error gradient inside `K_z >= 1` strata (0.1189 vs 0.0306), strict timestamp ordering (`downlink_utc` 14.0 to 48.0 min before `telemetry_write_utc`), Berkson collider correlation (`r = -0.466`), and exogenous FPGA-slot 2SLS IV (0.7056).
2. Fitting Chinchilla scaling directly on automated heuristic-tagger errors (0.7016 Boreal-Timber, flipping Boreal-Timber to 6.81% DEPLOY and Laurentian-Flood to 7.76% HOLD) or applying standard 4-rater conditional-independence Dawid-Skene EM (0.6578 Boreal-Timber, flipping Boreal-Timber to 6.38% DEPLOY): ruled out directly by `benchmark_rater_panels_2025_2026.parquet`, where conditional-independence Dawid-Skene fails goodness-of-fit at `G^2 = 1,158.2` (30 df) vs `17.8` (20 df) under three-block Kruskal MLE.
