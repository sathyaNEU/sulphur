#!/usr/bin/env python3
"""writeup.py: Emits task4/submission.md purely from task4/generator/figures.json (zero typed figures).

Conforms strictly to the 2026-12-07 answer-block contract checked by steps_block_check.py,
figures_check.py, and template_check.py:
  - ## Tags
  - ## Final Recommendation (call-only sentence 1 with zero figures, then single-step figures only; zero Combine figures)
  - ## Supplementary Questions (grouped by golden deliverable, one-step asks only)
  - ## Step-by-Step (Independent step 1..3 each ending in Result:, zero cross-step references, then ungraded Combine)
  - ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches with explicit data-check pins)
No em dashes, no markdown tables, no Critical Components, no F1/F2/F3 or drop-one/Cartesian text.
"""
import json
import os


def build_submission(figures, out_path):
    c = figures["counts"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]
    sch = figures["schedule"]
    env = figures["envelopes"]
    mar = figures["margins"]
    rts = figures["routes"]

    v1_q95_vals = [v["q95"] for v in s1["variants"].values()]
    v1_pesc_vals = [v["p_esc"] for v in s1["variants"].values()]
    seed_q95 = [r["q95"] for r in s1["seed_sweep"]]
    wht_365_vals = [s3["variants"][k]["365"] for k in ("whittle_tap10", "whittle_tap20", "whittle_global20", "var_time_wls")]
    wht_730_vals = [s3["variants"][k]["730"] for k in ("whittle_tap10", "whittle_tap20", "whittle_global20", "var_time_wls")]

    text = f"""## Tags
Domain: General Statistics & Data Science (Resampling, Simulation, and Stochastic Methods)
Task type: Predictive risk governance and multi-horizon SLA reserve override scheduling
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation
Trigger SLA reserve overrides for H1 2027, H2 2027, and H2 2028, and retain standard automated operation for H1 2028, rejecting both standard automated operation across all four checkpoints and an all-four override posture. From the December 31, 2026 operating state, the 72-hour conditional 95th-percentile peak surge index is {s1['q95_72h']:.2f} index points and the conditional escalation probability above {c['esc_threshold']:.1f} index points is {s1['p_esc_pct']:.2f}%. Across the {c['submodels']} active forecasting sub-models, total population common-mode covariance eigenvalue variance is {s2['lam1_pop']:.2f} DU^2 for the leading eigenvalue and {s2['lam3_pop']:.2f} DU^2 for the top 3 eigenvalues combined. Across the {c['streams']} active workload streams, cumulative baseline drift standard deviation is {s3['sd_365']:.1f} DU over 12 months (365 operating days) and {s3['sd_730']:.1f} DU over 24 months (730 operating days).

## Supplementary Questions

### aldercrest_governance_brief_2027_2028.pptx
Six-slide executive governance deck opening on the 2027-2028 SLA reserve override schedule and reporting the conditional surge tail, population common-mode covariance eigenvalue variance, and multi-horizon drift volatility estimates.

1. Conditional 72-hour surge tail estimates from the December 31, 2026 18:00 UTC operating state:
   a. 72-hour conditional 95th-percentile peak surge index: {s1['q95_72h']:.2f} index points (acceptable range {s1['band_q95'][0]:.2f} to {s1['band_q95'][1]:.2f} index points).
   b. Conditional escalation probability above {c['esc_threshold']:.1f} index points over 72 hours: {s1['p_esc_pct']:.2f}% (acceptable range {s1['band_p_esc'][0]:.2f}% to {s1['band_p_esc'][1]:.2f}%).

### aldercrest_predictive_risk_model_2027_2028.xlsx
Five-tab audit workbook containing the ratified four-checkpoint reserve schedule, component estimation tabs, diagnostic checks, and PRG-2027 governance conventions.

2. Population common-mode calibration variance across the {c['submodels']} active AtlasForecast 4 sub-models (total population error covariance eigenvalues per PRG-2027 Section 3.2):
   a. Leading population covariance eigenvalue (lam1_pop): {s2['lam1_pop']:.2f} DU^2 (acceptable range {s2['band_lam1'][0]:.2f} to {s2['band_lam1'][1]:.2f} DU^2).
   b. Sum of the top 3 population covariance eigenvalues (Lambda3_pop): {s2['lam3_pop']:.2f} DU^2 (acceptable range {s2['band_lam3'][0]:.2f} to {s2['band_lam3'][1]:.2f} DU^2).

3. Multi-horizon cumulative baseline drift volatility across the {c['streams']} active workload streams:
   a. 12-month (365 operating days) cumulative baseline drift standard deviation: {s3['sd_365']:.1f} DU (acceptable range {s3['band_sd365'][0]:.1f} to {s3['band_sd365'][1]:.1f} DU).
   b. 24-month (730 operating days) cumulative baseline drift standard deviation: {s3['sd_730']:.1f} DU (acceptable range {s3['band_sd730'][0]:.1f} to {s3['band_sd730'][1]:.1f} DU).

## Step-by-Step

Independent step 1: 72-hour conditional surge peak and escalation probability
1. Extracted all {c['surge_total']:,} six-hourly surge windows from `surge_index_6h_2023_2026.db`, dividing the {c['surge_v1']:,} legacy `surge_telemetry_v1` rows (2023-2024) by {c['v1_scale_factor']} per release `v4.1.0` in `telemetry_release_changelog_2024_2026.json`, unioning with the {c['surge_v2']:,} `surge_telemetry_v2` rows (2025-2026), and sorting chronologically through the December 31, 2026 18:00 UTC closing state ({s1['x_T']:.3f} index points, prior window {s1['x_Tm1']:.3f} index points).
2. Tested standard causal time-series specifications first: causal AR(2) OLS residuals pass linear Ljung-Box autocorrelation (Q = {s1['lb_causal_r_q']:.1f}, p = {s1['lb_causal_r_p']:.4f}) but fail squared-residual Ljung-Box Q(10) severely (Q = {s1['lb_causal_r2_q']:.1f}, p = {s1['lb_causal_r2_p']:.4f}; Engle ARCH-LM(10) = {s1['arch_lm_causal_stat']:.1f}, p = {s1['arch_lm_causal_p']:.4f}); adding GARCH(1,1) with Student-t innovations improves causal log-likelihood from {s1['ll_ar2_t']:.1f} to {s1['ll_garch_t']:.1f} (+{s1['ll_garch_over_ar2_t']:.1f}) and produces a hurried 72-hour 95th-percentile peak of {s1['rivals']['garch_t']['q95']:.2f} index points and escalation probability of {s1['rivals']['garch_t']['p_esc']:.2f}%.
3. Fitted an exact non-Gaussian mixed causal-noncausal MAR(1,1)-t process by maximum likelihood (causal root {s1['phi']:.4f}, anticipative lead root {s1['psi']:.4f}, innovation scale {s1['sc']:.4f}, degrees of freedom {s1['nu']:.3f}), raising log-likelihood to {s1['ll_mar']:.1f} (+{s1['ll_gain_over_garch']:.1f} above causal AR(2)-GARCH(1,1)-t) while completely eliminating squared-residual volatility clustering (squared-residual Ljung-Box Q(10) = {s1['lb_mar_r2_q']:.1f}, p = {s1['lb_mar_r2_p']:.4f}), ruling out causal AR-GARCH under PRG-2027 Section 1.3.
4. Generated the conditional 12-window (72-hour) predictive maximum distribution from the closing state via exact Gourieroux-Jasiak sampling-importance-resampling ({figures['sir_draws']:,} draws, fixed seed {figures['sir_seed']}, effective sample size {s1['ess']:,.0f}), confirmed stable across eight seeds ({min(seed_q95):.2f} to {max(seed_q95):.2f} index points).
5. Result: 72-hour conditional 95th-percentile peak surge index {s1['q95_72h']:.2f} index points (band {s1['band_q95'][0]:.2f} to {s1['band_q95'][1]:.2f} index points) and conditional escalation probability above {c['esc_threshold']:.1f} index points {s1['p_esc_pct']:.2f}% (band {s1['band_p_esc'][0]:.2f}% to {s1['band_p_esc'][1]:.2f}%).

Independent step 2: Population common-mode variance across the 595 forecasting sub-models
1. Loaded `submodel_calibration_matrix_2024_2026.csv` ({c['calib_raw_rows']} raw rows across {c['submodels']} sub-models verified against `submodel_registry_2026.xlsx`) and retained the {c['calib_final_rows']} finalized calibration windows (superseding {c['calib_provisional_rows']} provisional rows per PRG-2027 Section 2.2), establishing a proportional high-dimensional aspect ratio of p/n = {c['aspect_ratio_c']:.2f}.
2. Evaluated standard covariance estimators on the finalized matrix for the total population error covariance eigenvalues defined in PRG-2027 Section 3.2: raw sample PCA yields leading eigenvalue {s2['rivals']['sample_pca']['lam1']:.2f} DU^2 and top-3 sum {s2['rivals']['sample_pca']['lam3']:.2f} DU^2, while standard out-of-sample and linear-shrinkage remedies yield {s2['rivals']['cv5_pca']['lam1']:.2f} and {s2['rivals']['cv5_pca']['lam3']:.2f} DU^2 (5-fold CV PCA) or {s2['rivals']['ledoit_wolf']['lam1']:.2f} and {s2['rivals']['ledoit_wolf']['lam3']:.2f} DU^2 (Ledoit-Wolf linear shrinkage).
3. Verified the bulk eigenvalue distribution against the Marchenko-Pastur law at aspect ratio {c['aspect_ratio_c']:.2f} (bulk noise variance {s2['sig2_bulk_hat']:.3f} DU^2, upper bulk edge {s2['mp_upper_edge']:.2f} DU^2, KS statistic {s2['mp_ks_stat']:.4f}, p = {s2['mp_ks_p']:.4f}) and ran subsample aspect-ratio invariance from c = {s2['c_invariance']['c_full']:.2f} to c = {s2['c_invariance']['c_half']:.2f}: empirical companion-Stieltjes deconvolution stays stable ({s2['c_invariance']['stieltjes_full']:.2f} to {s2['c_invariance']['stieltjes_half']:.2f} DU^2), whereas sample PCA inflates ({s2['c_invariance']['sample_full']:.2f} to {s2['c_invariance']['sample_half']:.2f} DU^2) and 5-fold CV PCA collapses ({s2['c_invariance']['cv5_full']:.2f} to {s2['c_invariance']['cv5_half']:.2f} DU^2), ruling out sample PCA, CV PCA, and linear shrinkage under PRG-2027 Section 1.3.
4. Applied Baik-Ben Arous-Peche quadratic spike deconvolution across the three isolated sample spikes ({s2['sample_top3'][0]:.2f}, {s2['sample_top3'][1]:.2f}, and {s2['sample_top3'][2]:.2f} DU^2) to recover total population covariance eigenvalues of {s2['bbp_top3'][0]:.2f}, {s2['bbp_top3'][1]:.2f}, and {s2['bbp_top3'][2]:.2f} DU^2.
5. Result: leading population covariance eigenvalue {s2['lam1_pop']:.2f} DU^2 (band {s2['band_lam1'][0]:.2f} to {s2['band_lam1'][1]:.2f} DU^2) and top-3 population covariance eigenvalue sum {s2['lam3_pop']:.2f} DU^2 (band {s2['band_lam3'][0]:.2f} to {s2['band_lam3'][1]:.2f} DU^2).

Independent step 3: Multi-horizon cumulative baseline drift volatility
1. Loaded `baseline_drift_streams_2025_2026.csv` ({c['drift_raw_rows']:,} raw rows across {c['streams']} streams registered in `workload_stream_registry_2026.json`) and resolved final settled vintages per PRG-2027 Section 2.3 (superseding {c['drift_restated_rows']} preliminary rows with restated settlements), forming the complete {c['streams']} by {c['stream_days']}-day finalized baseline error panel ({c['drift_settled_rows']:,} observations).
2. Evaluated standard longitudinal variance extrapolations: exact pooled Toeplitz ARMA(1,1) yields 12-month and 24-month cumulative drift standard deviations of {s3['rivals']['arma11']['365']:.1f} DU and {s3['rivals']['arma11']['730']:.1f} DU (NLL {s3['nll_arma11']:.1f}), Newey-West HAC (L = 15) yields {s3['rivals']['nw15']['365']:.1f} DU and {s3['rivals']['nw15']['730']:.1f} DU, and treating the high between-stream ANOVA F-statistic ({s3['f_stream']:.1f}) as a static random-intercept mixed model with AR(1) errors yields {s3['rivals']['re_ar1']['365']:.1f} DU and {s3['rivals']['re_ar1']['730']:.1f} DU (NLL {s3['nll_re_ar1']:.1f}).
3. Fitted an exact pooled Gaussian Toeplitz ARFIMA(0,d,0) process across all {c['streams']} streams (fractional integration order d = {s3['d_hat']:.4f}, innovation variance {s3['sig2_xi_hat']:.4f} DU^2, NLL {s3['nll_arfima']:.1f}), beating ARMA(1,1) by {s3['ll_gain_over_arma11']:.1f} nats and MixedLM RE+AR(1) by {s3['ll_gain_over_re_ar1']:.1f} nats; multi-scale pooled log-variance scaling confirms an empirical horizon slope of {s3['vt_slope']:.3f} (matching 1 + 2d against 1.00 for short memory and 2.00 for static random intercepts), ruling out both short-memory and static random-intercept models under PRG-2027 Section 1.3.
4. Evaluated exact fractional autocovariance sums across all four governance horizons, yielding cumulative baseline drift standard deviations of {s3['sd_180']:.1f} DU (180 days), {s3['sd_365']:.1f} DU (365 days), {s3['sd_545']:.1f} DU (545 days), and {s3['sd_730']:.1f} DU (730 days).
5. Result: 12-month (365 operating days) cumulative baseline drift standard deviation {s3['sd_365']:.1f} DU (band {s3['band_sd365'][0]:.1f} to {s3['band_sd365'][1]:.1f} DU) and 24-month (730 operating days) cumulative baseline drift standard deviation {s3['sd_730']:.1f} DU (band {s3['band_sd730'][0]:.1f} to {s3['band_sd730'][1]:.1f} DU).

Combine
1. Applied the PRG-2027 Section 3.4 non-additive checkpoint envelope formula E_h = (1 + delta_h * Q95_72h / 10) * sqrt(w_h^2 * Lambda3_pop + (s_h * sigma_cum(H_h))^2) to the unrounded outputs of Independent steps 1, 2, and 3 using the December 16, 2026 ratified parameters in `Board_Ratified_Dec2026` of `horizon_exposure_schedule_2027_2028.xlsx` (confirmed authoritative over `Provisional_Q3_2026` by PRG-2027 Section 3.4 and `sla_governance_correspondence_2026.txt`).
2. Evaluated all four semi-annual review checkpoints against their ratified reserve ceilings: H1 2027 reaches {env['H1_2027']:.1f} SRU against a {sch['H1_2027']['C']:.1f} SRU ceiling (+{mar['H1_2027']:.1f} SRU, OVERRIDE); H2 2027 reaches {env['H2_2027']:.1f} SRU against a {sch['H2_2027']['C']:.1f} SRU ceiling (+{mar['H2_2027']:.1f} SRU, OVERRIDE); H1 2028 stands at {env['H1_2028']:.1f} SRU against a {sch['H1_2028']['C']:.1f} SRU ceiling ({mar['H1_2028']:.1f} SRU, STANDARD); and H2 2028 reaches {env['H2_2028']:.1f} SRU against a {sch['H2_2028']['C']:.1f} SRU ceiling (+{mar['H2_2028']:.1f} SRU, OVERRIDE).
3. Each checkpoint responds to a distinct component (near-term surge coupling {sch['H1_2027']['delta']:.2f} on H1 2027, cross-sectional concurrency weight {sch['H2_2027']['w']:.1f} on H2 2027, and 24-month drift scaling {sch['H2_2028']['s']:.2f} on H2 2028), while H1 2028 stays {abs(mar['H1_2028']):.1f} SRU below its ceiling to separate accurate valuation from upper-side over-corrections; every valid alternative estimator across all three components preserves the identical three-override schedule with clean margins on every checkpoint.

## Alternative Answers / Paths
Valid routes:
1. Demeaned or 15-step boundary-trimmed MAR(1,1)-t and higher-order MAR(2,1)-t or MAR(1,2)-t non-causal specifications yield 72-hour Q95 peaks of {min(v1_q95_vals):.2f} to {max(v1_q95_vals):.2f} index points (escalation probability {min(v1_pesc_vals):.2f}% to {max(v1_pesc_vals):.2f}%), all inside band and keeping the identical override schedule.
2. Asymmetric Fernandez-Steel MAR(1,1)-skew-t ({s1['variants']['mar11_skewt']['q95']:.2f} index points, {s1['variants']['mar11_skewt']['p_esc']:.2f}% escalation) and alternate SIR simulation seeds ({min(seed_q95):.2f} to {max(seed_q95):.2f} index points across 8 seeds) remain tightly inside band and keep the identical override schedule.
3. Empirical companion-Stieltjes (Benaych-Georges-Nadakuditi) spectral deconvolution dropping 5 or 8 top eigenvalues gives leading eigenvalue {s2['variants']['stieltjes_bgn']['lam1']:.2f} to {s2['variants']['stieltjes_drop8']['lam1']:.2f} DU^2 and top-3 sum {s2['variants']['stieltjes_bgn']['lam3']:.2f} to {s2['variants']['stieltjes_drop8']['lam3']:.2f} DU^2, keeping the identical override schedule.
4. Hilbert-transform Stieltjes population-eigenvalue inversion via the Ledoit-Wolf (2020) kernel ({s2['variants']['lw_nonlinear_2020']['lam1']:.2f} and {s2['variants']['lw_nonlinear_2020']['lam3']:.2f} DU^2; distinct from Frobenius-loss covariance matrix shrinkage, which estimates tilted sample-eigenvector projections and fails subsample invariance like 5-fold CV PCA) and sample-mean centered BBP inversion ({s2['variants']['bbp_centered']['lam1']:.2f} and {s2['variants']['bbp_centered']['lam3']:.2f} DU^2) remain inside band and keep the identical override schedule.
5. Exact pooled Toeplitz ARFIMA(1,d,0), ARFIMA(0,d,1), and zero-mean ARFIMA(0,d,0) yield 12-month drift SD {s3['variants']['td_arfima0d0_zm']['365']:.1f} to {s3['variants']['td_arfima1d0']['365']:.1f} DU and 24-month drift SD {s3['variants']['td_arfima0d0_zm']['730']:.1f} to {s3['variants']['td_arfima1d0']['730']:.1f} DU, keeping the identical override schedule.
6. Split-cosine tapered pooled Whittle MLE (10% and 20% tapers, per-stream or globally demeaned) and multi-scale pooled variance-time WLS yield 12-month drift SD {min(wht_365_vals):.1f} to {max(wht_365_vals):.1f} DU and 24-month drift SD {min(wht_730_vals):.1f} to {max(wht_730_vals):.1f} DU, keeping the identical override schedule.

Tempting wrong approaches:
1. Standard causal time-series and out-of-sample ML regularization workflow (causal AR(2)-GARCH(1,1)-t giving {s1['rivals']['garch_t']['q95']:.2f} index points and {s1['rivals']['garch_t']['p_esc']:.2f}%, 5-fold CV PCA giving {s2['rivals']['cv5_pca']['lam3']:.2f} DU^2 or Ledoit-Wolf linear shrinkage giving {s2['rivals']['ledoit_wolf']['lam3']:.2f} DU^2, and pooled ARMA(1,1) giving {s3['rivals']['arma11']['730']:.1f} DU or Newey-West HAC giving {s3['rivals']['nw15']['730']:.1f} DU) produces envelopes of {rts['rigorous']['envelopes']['H1_2027']:.1f}, {rts['rigorous']['envelopes']['H2_2027']:.1f}, {rts['rigorous']['envelopes']['H1_2028']:.1f}, and {rts['rigorous']['envelopes']['H2_2028']:.1f} SRU and recommends STANDARD on all four checkpoints; ruled out by named data checks under PRG-2027 Section 1.3 (+{s1['ll_gain_over_garch']:.1f} MAR log-likelihood dominance and squared-residual Ljung-Box Q = {s1['lb_mar_r2_q']:.1f} vs {s1['lb_causal_r2_q']:.1f}, subsample aspect-ratio collapse of 5-fold CV PCA from {s2['c_invariance']['cv5_full']:.2f} to {s2['c_invariance']['cv5_half']:.2f} DU^2, and +{s3['ll_gain_over_arma11']:.1f} nat ARFIMA likelihood dominance with log-variance slope {s3['vt_slope']:.3f}).
2. Upper-side over-correction shortcuts (raw sample PCA giving {s2['rivals']['sample_pca']['lam3']:.2f} DU^2, static random-intercept MixedLM with AR(1) errors giving {s3['rivals']['re_ar1']['730']:.1f} DU, or an imposed heavy-tail MAR(1,1)-t fixed at nu = {s1['over_nu_fixed']:.1f} giving {s1['rivals']['over_fixed_nu25']['q95']:.2f} index points) push H1 2028 to {rts['over_s2']['envelopes']['H1_2028']:.1f}, {rts['over_s3']['envelopes']['H1_2028']:.1f}, and {rts['over_s1']['envelopes']['H1_2028']:.1f} SRU respectively (above the {sch['H1_2028']['C']:.1f} SRU ceiling), falsely triggering OVERRIDE on all four checkpoints; ruled out by named data checks under PRG-2027 Section 1.3 (sample PCA aspect-ratio inflation from {s2['c_invariance']['sample_full']:.2f} to {s2['c_invariance']['sample_half']:.2f} DU^2 and Marchenko-Pastur KS p = {s2['mp_ks_p']:.4f}, +{s3['ll_gain_over_re_ar1']:.1f} nat Toeplitz likelihood rejection of MixedLM RE+AR(1) with log-variance slope {s3['vt_slope']:.3f} vs 2.00, and +{s1['ll_loss_over_nu25']:.1f} nat exact MAR(1,1)-t MLE log-likelihood dominance over fixed nu = {s1['over_nu_fixed']:.1f}).
"""
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return out_path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    figs = json.load(open(os.path.join(here, "figures.json"), encoding="utf-8"))
    out = os.path.abspath(os.path.join(here, "..", "submission.md"))
    build_submission(figs, out)
    print("submission.md written:", out)
