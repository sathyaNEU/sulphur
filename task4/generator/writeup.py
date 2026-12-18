#!/usr/bin/env python3
"""Stage 3 submission.md generator for task4 v21 (Alouette Geospatial AI Inc.).

Follows submission-writeup SKILL.md strictly:
  - Tags -> Final Recommendation (pure call in Sentence 1, single-step figures only in Sentences 2-3, zero Combine figures)
  - Supplementary Questions grouped by deliverable file (alouette_fy2027_scaling_forecast.xlsx, alouette_fy2027_deployment_brief.pptx)
  - Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step refs), Combine (zero scaffold boilerplate)
  - Alternative Answers / Paths: Valid routes + Tempting wrong approaches
  - Zero markdown tables, zero em-dashes, zero LLM filler words, 100% figures.json parity.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def render_submission(figures):
    verts = {r["vertical"]: r for r in figures["verticals"]}
    ps = figures["panel_stats"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]
    d = figures["diagnostics"]
    sens = figures["sensitivity"]
    routes = figures["routes"]

    pw = verts["Prairie-Wheat"]
    lf = verts["Laurentian-Flood"]
    bt = verts["Boreal-Timber"]
    cd = verts["Coastal-Delta"]

    text = f"""\
## Tags

- Domain: General Statistics & Data Science
- Subdomain: Scaling laws
- Analysis Type: Forecasting & Predictive Modeling
- Answer Shape: Scenarios with the point where the call flips
- Deliverables: `alouette_fy2027_scaling_forecast.xlsx`, `alouette_fy2027_deployment_brief.pptx`

## Final Recommendation

Deploy GeoFormer-v5 for Laurentian-Flood and Coastal-Delta and hold Prairie-Wheat and Boreal-Timber on incumbent GeoFormer-v4 under Alouette Release Standard ALOUETTE-REL-2027-01.

Occupancy-deconvolved unseen-parcel baseline error for GeoFormer-v4 stands at {s1['Prairie_e_base']:.4f} for Prairie-Wheat, {s1['Boreal_e_base']:.4f} for Boreal-Timber, and {s1['Coastal_e_base']:.4f} for Coastal-Delta. Pre-fusion Level-1B radiometry establishes causal SpecFuse-v2 error multipliers of {s2['Laurentian_rho']:.4f} for Laurentian-Flood, {s2['Coastal_rho']:.4f} for Coastal-Delta, and {s2['Boreal_rho']:.4f} for Boreal-Timber. Cross-modality three-block Kruskal deconvolution sets the Boreal-Timber 12B/1.8B scaling ratio at {s3['Boreal_phi']:.4f} with true GeoFormer-v4 errors of {s3['Boreal_v4_true']:.4f} on Boreal-Timber and {s3['Prairie_v4_true']:.4f} on Prairie-Wheat.

## Supplementary Questions

### alouette_fy2027_scaling_forecast.xlsx

Five-sheet workbook holding the four-vertical FY2027 deployment decision table with live formulas (Laurentian-Flood point forecast {lf['fy2027_point_error_pct']:.2f}% and 90% predictive upper bound {lf['fy2027_u90_pct']:.2f}% against {lf['sla_ceiling_pct']:.2f}% ceiling, DEPLOY; Coastal-Delta {cd['fy2027_point_error_pct']:.2f}% and {cd['fy2027_u90_pct']:.2f}% against {cd['sla_ceiling_pct']:.2f}% ceiling, DEPLOY; Prairie-Wheat {pw['fy2027_point_error_pct']:.2f}% and {pw['fy2027_u90_pct']:.2f}% against {pw['sla_ceiling_pct']:.2f}% ceiling, HOLD; Boreal-Timber {bt['fy2027_point_error_pct']:.2f}% and {bt['fy2027_u90_pct']:.2f}% against {bt['sla_ceiling_pct']:.2f}% ceiling, HOLD), unseen-parcel linkage estimates, causal SpecFuse-v2 attribution diagnostics, cross-modality scaling-ladder deconvolution, and estimation-uncertainty sensitivity ranges.

1. Unseen-parcel GeoFormer-v4 baseline segmentation error proportion (`e_base`, 0 to 1 scale):
   a. Prairie-Wheat: {s1['Prairie_e_base']:.4f} (band {s1['Prairie_band'][0]:.4f} to {s1['Prairie_band'][1]:.4f}).
   b. Boreal-Timber: {s1['Boreal_e_base']:.4f} (band {s1['Boreal_band'][0]:.4f} to {s1['Boreal_band'][1]:.4f}).
   c. Coastal-Delta: {s1['Coastal_e_base']:.4f} (band {s1['Coastal_band'][0]:.4f} to {s1['Coastal_band'][1]:.4f}).
   d. Laurentian-Flood: {s1['Laurentian_e_base']:.4f}.

2. Causal SpecFuse-v2 preprocessing error multiplier (`rho_pipe`, dimensionless ratio of mean segmentation error with SpecFuse-v2 active relative to legacy preprocessing):
   a. Laurentian-Flood: {s2['Laurentian_rho']:.4f} (band {s2['Laurentian_band'][0]:.4f} to {s2['Laurentian_band'][1]:.4f}).
   b. Coastal-Delta: {s2['Coastal_rho']:.4f} (band {s2['Coastal_band'][0]:.4f} to {s2['Coastal_band'][1]:.4f}).
   c. Boreal-Timber: {s2['Boreal_rho']:.4f} (band {s2['Boreal_band'][0]:.4f} to {s2['Boreal_band'][1]:.4f}).
   d. Prairie-Wheat: {s2['Prairie_rho']:.4f}.

3. Cross-modality latent-class GeoFormer-v4 true error proportion (`0 to 1` scale) and 12.0B/96.0B vs 1.8B/16.0B scaling ratio (`phi_scale`, dimensionless):
   a. Boreal-Timber 12B/1.8B scaling ratio `phi_scale`: {s3['Boreal_phi']:.4f} (band {s3['Boreal_phi_band'][0]:.4f} to {s3['Boreal_phi_band'][1]:.4f}).
   b. Boreal-Timber GeoFormer-v4 true anchor error: {s3['Boreal_v4_true']:.4f} (band {s3['Boreal_v4_band'][0]:.4f} to {s3['Boreal_v4_band'][1]:.4f}).
   c. Prairie-Wheat GeoFormer-v4 true anchor error: {s3['Prairie_v4_true']:.4f} (band {s3['Prairie_v4_band'][0]:.4f} to {s3['Prairie_v4_band'][1]:.4f}).
   d. Remaining scaling ratios and v4 true errors: Prairie-Wheat `phi_scale` {s3['Prairie_phi']:.4f}, Laurentian-Flood `phi_scale` {s3['Laurentian_phi']:.4f} (v4 true error {s3['Laurentian_v4_true']:.4f}), Coastal-Delta `phi_scale` {s3['Coastal_phi']:.4f} (v4 true error {s3['Coastal_v4_true']:.4f}).

### alouette_fy2027_deployment_brief.pptx

Six-slide executive presentation opening directly on deploying Laurentian-Flood (point {lf['fy2027_point_error_pct']:.2f}%, `U_90` {lf['fy2027_u90_pct']:.2f}% vs {lf['sla_ceiling_pct']:.2f}%) and Coastal-Delta (point {cd['fy2027_point_error_pct']:.2f}%, `U_90` {cd['fy2027_u90_pct']:.2f}% vs {cd['sla_ceiling_pct']:.2f}%) while holding Prairie-Wheat (point {pw['fy2027_point_error_pct']:.2f}%, `U_90` {pw['fy2027_u90_pct']:.2f}% vs {pw['sla_ceiling_pct']:.2f}%) and Boreal-Timber (point {bt['fy2027_point_error_pct']:.2f}%, `U_90` {bt['fy2027_u90_pct']:.2f}% vs {bt['sla_ceiling_pct']:.2f}%), followed by entity-linkage diagnostics, causal radiometry attribution, cross-modality rater-panel scaling checks, and flip-threshold sensitivity ranges.

## Step-by-Step

### Independent step 1: Unseen-parcel GeoFormer-v4 baseline error across cadastral parcel strata

1. Read `v4_swath_ingest_ledger_2024_2026.csv` ({ps['raw_swath_rows']:,} raw ingest rows), canonicalize spaces and hyphens on MGRS tile strings ({ps['drifted_mgrs_rows']:,} drifted rows), retain the latest `ingest_timestamp` per `swath_key` ({ps['superseded_swath_rows']:,} superseded rows removed), exclude {ps['aborted_swath_rows']:,} `ABORTED_CLOUD` passes, and map the {ps['amalgamation_count']} FY2025 legacy municipal codes using `municipal_amalgamations_2025.csv` per Release Standard Section 4, yielding {ps['committed_swath_rows']:,} committed swath passes totaling {ps['total_committed_hits']:,} parcel hits.
2. Join committed stratum hit counts `K_z`, cadastral parcel counts `M_z` from `cadastral_parcel_density_2026.tsv` ({ps['cadastral_strata']:,} strata), and individual evaluated parcels from `v4_eval_parcel_scores_2025_2026.parquet` ({ps['eval_parcel_rows']:,} parcels, {ps['eval_error_total']:,} segmentation errors). Taking raw evaluated parcel averages (the hurried read) gives {pw['e_base_raw']:.4f} on Prairie-Wheat, {bt['e_base_raw']:.4f} on Boreal-Timber, and {cd['e_base_raw']:.4f} on Coastal-Delta, while naively dropping all key-colliding `K_z >= 1` strata gives {pw['e_base_drop_k']:.4f}, {bt['e_base_drop_k']:.4f}, and {cd['e_base_drop_k']:.4f} because dense uniform strata (`M_z >= 35`) almost always record at least one swath hit.
3. Verify the physical overlap gradient inside `K_z >= 1` strata using the exact occupancy probability `p_ov = 1 - (1 - 1/M_z)^K_z`: on Prairie-Wheat, empirical error falls from {d['s1_prairie_low_pov_err']:.4f} where `p_ov < 0.15` to {d['s1_prairie_hi_pov_err']:.4f} where `p_ov >= 0.55`, refuting both raw pooling and collision deletion.
4. Fit the binomial occupancy-deconvolution maximum likelihood model `e_obs,z = expit(x_z' beta) * (1 - (1 - kappa) * p_ov,z)` controlling for `log(M_z)`, land-cover class, area bracket, and quarter, evaluate parcel-weighted unseen-parcel error (`p_ov = 0`), and compute 16-MGRS-tile leave-one-tile-out jackknife log standard errors holding the full-vertical evaluated parcel distribution fixed (`{pw['e_base_se_log']:.4f}` Prairie-Wheat, `{lf['e_base_se_log']:.4f}` Laurentian-Flood, `{bt['e_base_se_log']:.4f}` Boreal-Timber, `{cd['e_base_se_log']:.4f}` Coastal-Delta).
Result: Unseen-parcel GeoFormer-v4 baseline error is {s1['Prairie_e_base']:.4f} for Prairie-Wheat (band {s1['Prairie_band'][0]:.4f} to {s1['Prairie_band'][1]:.4f}), {s1['Boreal_e_base']:.4f} for Boreal-Timber (band {s1['Boreal_band'][0]:.4f} to {s1['Boreal_band'][1]:.4f}), {s1['Coastal_e_base']:.4f} for Coastal-Delta (band {s1['Coastal_band'][0]:.4f} to {s1['Coastal_band'][1]:.4f}), and {s1['Laurentian_e_base']:.4f} for Laurentian-Flood.

### Independent step 2: Causal SpecFuse-v2 preprocessing error multipliers from pre-fusion downlink radiometry

1. Deduplicate `specfuse_shadow_telemetry_2025_2026.csv` ({ps['raw_shadow_rows']:,} raw rows; {ps['superseded_shadow_rows']:,} superseded pulls removed) by latest `pull_timestamp` per `scene_id` per Release Standard Section 4.1, inner-join onto `l1b_raw_downlink_radiometry_2025_2026.tsv` ({ps['total_l1b_rows']:,} rows, excluding {ps['calibration_l1b_rows']:,} unscheduled calibration passes without segmentation outcomes) to form {ps['active_shadow_scenes']:,} paired production scenes, and merge exogenous `fpga_slot_assigned` from `ground_station_fpga_schedule_2025_2026.json` ({ps['fpga_windows_count']:,} reservation windows).
2. Confirm stage execution order directly in the timestamps and `pipeline_stage_audit_2026.html`: `downlink_utc` precedes `telemetry_write_utc` by {ps['min_stage_lag_min']:.1f} to {ps['max_stage_lag_min']:.1f} minutes on every scene, establishing `post_fusion_snr_db` and `post_fusion_cloud_idx` as post-treatment telemetry outputs rather than pre-treatment confounders.
3. Diagnose post-treatment collider distortion and pre-fusion confounding: adjusting for all columns in `specfuse_shadow_telemetry_2025_2026.csv` raises `R^2` to {d['s2_laurentian_r2_ks']:.3f} on Laurentian-Flood (versus {d['s2_laurentian_r2_pre']:.3f} pre-fusion) yet induces a strong negative partial correlation between `specfuse_v2_active` and strictly earlier `raw_l1b_snr_db` (`r = {d['s2_laurentian_berkson_corr']:+.3f}` on Laurentian-Flood, `{d['s2_coastal_berkson_corr']:+.3f}` on Coastal-Delta) and flips kitchen-sink AIPW (with standard propensity clipping) to {lf['rho_pipe_ks_aipw']:.4f} on Laurentian-Flood, {cd['rho_pipe_ks_aipw']:.4f} on Coastal-Delta, and {bt['rho_pipe_ks_aipw']:.4f} on Boreal-Timber (while unadjusted ratios give {lf['rho_pipe_unadjusted']:.4f}, {cd['rho_pipe_unadjusted']:.4f}, and {bt['rho_pipe_unadjusted']:.4f} due to synoptic cloud routing).
4. Estimate each vertical's causal error multiplier `rho_pipe` via doubly-robust AIPW with logistic propensity and log-linear/Poisson outcome regressions adjusting strictly for pre-fusion covariates (`raw_l1b_cloud_frac`, `raw_l1b_snr_db`, `aerosol_haze_idx`, `solar_zenith_deg`, `off_nadir_deg`, and `station_id`), computing influence-function log standard errors (`{lf['rho_pipe_se_log']:.4f}` Laurentian-Flood, `{cd['rho_pipe_se_log']:.4f}` Coastal-Delta, `{bt['rho_pipe_se_log']:.4f}` Boreal-Timber, `{pw['rho_pipe_se_log']:.4f}` Prairie-Wheat), and corroborate independently via exogenous `fpga_slot_assigned` 2SLS IV ({d['s2_laurentian_iv_rho']:.4f} on Laurentian-Flood, {cd['rho_pipe_iv']:.4f} on Coastal-Delta, {bt['rho_pipe_iv']:.4f} on Boreal-Timber).
Result: Causal SpecFuse-v2 error multiplier is {s2['Laurentian_rho']:.4f} for Laurentian-Flood (band {s2['Laurentian_band'][0]:.4f} to {s2['Laurentian_band'][1]:.4f}), {s2['Coastal_rho']:.4f} for Coastal-Delta (band {s2['Coastal_band'][0]:.4f} to {s2['Coastal_band'][1]:.4f}), {s2['Boreal_rho']:.4f} for Boreal-Timber (band {s2['Boreal_band'][0]:.4f} to {s2['Boreal_band'][1]:.4f}), and {s2['Prairie_rho']:.4f} for Prairie-Wheat.

### Independent step 3: Cross-modality latent-class anchor error and 12B/1.8B scaling ratios

1. Load `geoformer_training_benchmarks_2024_2026.csv` ({ps['scaling_ladder_rows']:,} vertical scores across {ps['scaling_runs']} runs) joined to `model_compute_registry_2024_2026.jsonl`, alongside `benchmark_rater_panels_2025_2026.parquet` ({ps['qa_panel_rows']:,} tile reviews across {ps['qa_anchors_per_vertical']} anchor checkpoints per vertical with binary flags from the optical heuristic tagger, SAR specialist, airborne LiDAR/thermal specialist, and model prediction).
2. Test conditional independence on the 4-rater `2^4` contingency tables across the five anchor checkpoints: standard 4-rater conditional-independence Dawid-Skene EM fails goodness-of-fit massively on Boreal-Timber (`G^2 = {d['s3_boreal_g2_ds']:,.1f}` on 30 df) and Prairie-Wheat (`G^2 = {d['s3_prairie_g2_ds']:,.1f}` on 30 df), producing biased GeoFormer-v4 errors of {bt['v4_ds_error']:.4f} and {pw['v4_ds_error']:.4f} and biased Boreal-Timber `phi_scale` of {bt['phi_scale_dawid_skene']:.4f}; direct Chinchilla NLS on raw tagger disagreement yields {bt['phi_scale_direct_obs']:.4f} on Boreal-Timber (and {lf['phi_scale_direct_obs']:.4f} on Laurentian-Flood).
3. Fit the nonparametrically identified three-block Kruskal multinomial MLE pairing optical `(heuristic_tagger_flag, model_pred_flag)` jointly against conditionally independent `sar_reviewer_flag` and `lidar_thermal_flag`, cutting `2^4` deviance to `G^2 = {d['s3_boreal_g2_kruskal']:.1f}` on 20 df on Boreal-Timber and `{d['s3_prairie_g2_kruskal']:.1f}` on 20 df on Prairie-Wheat while recovering true anchor error rates (`{s3['Boreal_v4_true']:.4f}` Boreal-Timber v4, `{s3['Prairie_v4_true']:.4f}` Prairie-Wheat v4, `{s3['Laurentian_v4_true']:.4f}` Laurentian-Flood v4, `{s3['Coastal_v4_true']:.4f}` Coastal-Delta v4).
4. Fit a direct OLS linear observation map regressing each vertical's five Kruskal true anchor errors on its paired 3,200-tile QA-panel disagreement rate `mean(heuristic_tagger_flag != model_pred_flag)`, apply that map to invert all {ps['scaling_runs']} benchmark runs (sorted by `params_billions`, `tokens_billions`, `run_id`) onto the true-error scale, fit the five-parameter Chinchilla scaling law `E + A * N^(-alpha) + B * D^(-beta)` by nonlinear least squares to evaluate `phi_scale = L(12.0B, 96.0B) / L(1.8B, 16.0B)`, and propagate anchor-panel plus benchmark uncertainty via {s3['bootstrap_replicates']} deterministic bootstrap replicates (`numpy.random.default_rng({s3['bootstrap_seed_base']} + 31 * vertical_index)` with vertical order `0=Prairie-Wheat, 1=Laurentian-Flood, 2=Boreal-Timber, 3=Coastal-Delta`; each replicate draws multinomial counts ordered on binary bitmask `(heuristic_tagger_flag<<3)|(sar_reviewer_flag<<2)|(lidar_thermal_flag<<1)|model_pred_flag` for the five anchors in ascending `params_billions` order solved via three-block spectral moments, then draws {ps['scaling_runs']} benchmark run indices with replacement via `rng.integers`; alternate seeds and full Kruskal-EM resamples leave every deployment call and graded band unchanged), giving log standard errors `{pw['phi_scale_se_log']:.4f}` Prairie-Wheat, `{lf['phi_scale_se_log']:.4f}` Laurentian-Flood, `{bt['phi_scale_se_log']:.4f}` Boreal-Timber, and `{cd['phi_scale_se_log']:.4f}` Coastal-Delta.
Result: Boreal-Timber 12B/1.8B scaling ratio `phi_scale` is {s3['Boreal_phi']:.4f} (band {s3['Boreal_phi_band'][0]:.4f} to {s3['Boreal_phi_band'][1]:.4f}), Boreal-Timber GeoFormer-v4 true anchor error is {s3['Boreal_v4_true']:.4f} (band {s3['Boreal_v4_band'][0]:.4f} to {s3['Boreal_v4_band'][1]:.4f}), and Prairie-Wheat GeoFormer-v4 true anchor error is {s3['Prairie_v4_true']:.4f} (band {s3['Prairie_v4_band'][0]:.4f} to {s3['Prairie_v4_band'][1]:.4f}); remaining vertical scaling ratios are {s3['Prairie_phi']:.4f} for Prairie-Wheat, {s3['Laurentian_phi']:.4f} for Laurentian-Flood, and {s3['Coastal_phi']:.4f} for Coastal-Delta.

### Combine

Applying Release Standard ALOUETTE-REL-2027-01 Section 2 (`E_{{m,2027}} = 100 * e_base * rho_pipe * phi_scale` and `U_{{90,m}} = E_{{m,2027}} * exp(1.28155 * SE_log)` at full floating-point precision) yields Laurentian-Flood point forecast {lf['fy2027_point_error_pct']:.2f}% and `U_90` {lf['fy2027_u90_pct']:.2f}% against its {lf['sla_ceiling_pct']:.2f}% ceiling ({lf['ceiling_headroom_pp']:+.2f} pp headroom, DEPLOY), Coastal-Delta point forecast {cd['fy2027_point_error_pct']:.2f}% and `U_90` {cd['fy2027_u90_pct']:.2f}% against its {cd['sla_ceiling_pct']:.2f}% ceiling ({cd['ceiling_headroom_pp']:+.2f} pp headroom, DEPLOY), Prairie-Wheat point forecast {pw['fy2027_point_error_pct']:.2f}% and `U_90` {pw['fy2027_u90_pct']:.2f}% against its {pw['sla_ceiling_pct']:.2f}% ceiling ({pw['ceiling_headroom_pp']:+.2f} pp, HOLD), and Boreal-Timber point forecast {bt['fy2027_point_error_pct']:.2f}% and `U_90` {bt['fy2027_u90_pct']:.2f}% against its {bt['sla_ceiling_pct']:.2f}% ceiling ({bt['ceiling_headroom_pp']:+.2f} pp, HOLD). Operational facility logs (`cluster_power_pue_2025_2026.csv` and `ground_station_antenna_maintenance_2025_2026.xml`) sit outside SLA error qualification per Section 2.1.

## Alternative Answers / Paths

Valid routes:

1. Occupancy-linkage specifications using Poisson occupancy (`1 - exp(-K/M)`), log-link regression, quadratic log-density splines, weighted or Huber nonlinear least squares, or 8-bin/10-bin nonparametric density stratification controlling for land-cover, parcel-area, and seasonal strata: Prairie-Wheat `e_base` spans {s1['Prairie_variant_range'][0]:.4f} to {s1['Prairie_variant_range'][1]:.4f}, Boreal-Timber spans {s1['Boreal_variant_range'][0]:.4f} to {s1['Boreal_variant_range'][1]:.4f}, Coastal-Delta spans {s1['Coastal_variant_range'][0]:.4f} to {s1['Coastal_variant_range'][1]:.4f}, and every specification deploys Laurentian-Flood and Coastal-Delta while holding Prairie-Wheat and Boreal-Timber.
2. Pre-fusion L1B causal estimators across linear or quadratic AIPW, linear or quadratic log-OLS, 4% or 8% trimmed IPW, Poisson GLM, or exogenous FPGA-slot 2SLS IV: Laurentian-Flood `rho_pipe` spans {s2['Laurentian_variant_range'][0]:.4f} to {s2['Laurentian_variant_range'][1]:.4f}, Coastal-Delta spans {s2['Coastal_variant_range'][0]:.4f} to {s2['Coastal_variant_range'][1]:.4f}, Boreal-Timber spans {s2['Boreal_variant_range'][0]:.4f} to {s2['Boreal_variant_range'][1]:.4f}, and every specification preserves the exact rollout slate.
3. Cross-modality latent-class deconvolution using Qu-Tan-Kutner Gaussian random-effects conditional dependence or three-view `(model_pred, sar_reviewer, lidar_thermal)` marginal MLE paired with L2, Huber, soft-L1, log-space, weighted, or coupled-compute Chinchilla fits: Boreal-Timber `phi_scale` spans {s3['Boreal_phi_variant_range'][0]:.4f} to {s3['Boreal_phi_variant_range'][1]:.4f}, while calibrating the observation map against benchmark CSV `observed_tagger_error` rather than paired QA-panel disagreement shifts Laurentian-Flood `phi_scale` to {s3['obs_bm_laurentian_phi']:.4f} and Coastal-Delta to {s3['obs_bm_coastal_phi']:.4f}, and every specification preserves the exact rollout slate.
4. Linear first-order delta-method upper bound `E * (1 + 1.28155 * SE_log)` instead of log-normal `E * exp(1.28155 * SE_log)`: shifts `U_90` by less than 0.05 percentage points and preserves the identical rollout slate across every full-sample covariate-adjusted estimator combination (paired QA-panel single-step `U_90` ranges: Prairie-Wheat {sens['single_step_u90_range']['Prairie-Wheat'][0]:.2f}% to {sens['single_step_u90_range']['Prairie-Wheat'][1]:.2f}%, Laurentian-Flood {sens['single_step_u90_range']['Laurentian-Flood'][0]:.2f}% to {sens['single_step_u90_range']['Laurentian-Flood'][1]:.2f}% and {s3['obs_bm_laurentian_u90_pct']:.2f}% under benchmark-CSV calibration, Boreal-Timber {sens['single_step_u90_range']['Boreal-Timber'][0]:.2f}% to {sens['single_step_u90_range']['Boreal-Timber'][1]:.2f}%, Coastal-Delta {sens['single_step_u90_range']['Coastal-Delta'][0]:.2f}% to {sens['single_step_u90_range']['Coastal-Delta'][1]:.2f}%).

Tempting wrong approaches:

1. Reading raw evaluated GeoFormer-v4 parcel errors ({pw['e_base_raw']:.4f} Prairie-Wheat, flipping Prairie-Wheat to {routes['drop_S1']['u90']['Prairie-Wheat']:.2f}% DEPLOY; or dropping all `K_z >= 1` collisions to {pw['e_base_drop_k']:.4f}, flipping all four verticals to HOLD) alongside controlling for post-fusion telemetry `post_fusion_snr_db` and `post_fusion_cloud_idx` in `specfuse_shadow_telemetry_2025_2026.csv` ({lf['rho_pipe_ks_aipw']:.4f} Laurentian-Flood and {cd['rho_pipe_ks_aipw']:.4f} Coastal-Delta, flipping both to HOLD at {routes['drop_S2']['u90']['Laurentian-Flood']:.2f}% and {routes['drop_S2']['u90']['Coastal-Delta']:.2f}%): ruled out by Release Standard Section 3.1 (unseen-parcel scope), the steep occupancy error gradient inside `K_z >= 1` strata ({d['s1_prairie_low_pov_err']:.4f} vs {d['s1_prairie_hi_pov_err']:.4f}), strict timestamp ordering (`downlink_utc` {ps['min_stage_lag_min']:.1f} to {ps['max_stage_lag_min']:.1f} min before `telemetry_write_utc`), Berkson collider correlation (`r = {d['s2_laurentian_berkson_corr']:+.3f}`), and exogenous FPGA-slot 2SLS IV ({d['s2_laurentian_iv_rho']:.4f}).
2. Fitting Chinchilla scaling directly on automated heuristic-tagger errors ({bt['phi_scale_direct_obs']:.4f} Boreal-Timber, flipping Boreal-Timber to {routes['drop_S3']['u90']['Boreal-Timber']:.2f}% DEPLOY and Laurentian-Flood to {routes['drop_S3']['u90']['Laurentian-Flood']:.2f}% HOLD) or applying standard 4-rater conditional-independence Dawid-Skene EM ({bt['phi_scale_dawid_skene']:.4f} Boreal-Timber, flipping Boreal-Timber to {routes['one_fact_S3']['u90']['Boreal-Timber']:.2f}% DEPLOY): ruled out directly by `benchmark_rater_panels_2025_2026.parquet`, where conditional-independence Dawid-Skene fails goodness-of-fit at `G^2 = {d['s3_boreal_g2_ds']:,.1f}` (30 df) vs `{d['s3_boreal_g2_kruskal']:.1f}` (20 df) under three-block Kruskal MLE.
"""
    return text


def write_submission(figures=None, out_dir=None):
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    if figures is None:
        figures = json.loads((odir / "generator" / "figures.json").read_text(encoding="utf-8"))
    out_path = odir / "submission.md"
    out_path.write_text(render_submission(figures), encoding="utf-8")
    print(f"writeup.py wrote {out_path} ({len(out_path.read_text(encoding='utf-8')):,} chars)")
    return out_path


if __name__ == "__main__":
    write_submission()
