#!/usr/bin/env python3
"""
writeup.py -- Emits task4/submission.md purely from generator/figures.json
in strict 2026-12-07 v6 answer-block order with zero typed figures, zero
em/en dashes, zero cross-step citations, and zero retired closeout scaffolds.
"""
import json
from pathlib import Path


def write_submission(task_dir, figs):
    task_dir = Path(task_dir)
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    m = figs["mandate"]
    tr = figs["tracks"]
    c1, c2, c3 = figs["counts"]["step1"], figs["counts"]["step2"], figs["counts"]["step3"]
    b1 = s1["basis_spec"]
    fk = s2["fk_spec"]
    nmp = s3["nmp_spec"]

    p1_lo, p1_hi = s1["sync_peak_cu_band"]
    k1_lo, k1_hi = s1["kappa_sync_band"]
    p2_lo, p2_hi = s2["p_stat_band"]
    ex2_lo, ex2_hi = s2["ex_stat_band"]
    p3_lo, p3_hi = s3["p_burst_band"]
    ex3_lo, ex3_hi = s3["ex_burst_band"]

    text = f"""## Tags
Domain: General Statistics & Data Science
Subdomain: Bayesian Modeling & Posterior Inference
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation
Authorize the January 2027 MERIDIAN-9 settlement screening rollout on the Burst-Elastic Compute posture with the Tier-2 Elevated SLA Reserve, rejecting Standard Compute, Dedicated-Peak Compute, Tier-1 Standard Reserve, and Tier-3 Containment or Hold. Under unified 2027 scheduling, synchronized active compute demand peaks at {s1['sync_peak_cu']:.1f} CU for a Compute Peak Factor of {s1['kappa_sync']:.3f} against the ratified {tr['compute_lines'][0]:.2f} to {tr['compute_lines'][1]:.2f} Burst-Elastic interval. Stationary fixed-clock risk exceedance across active clearing streams is {s2['p_stat']:.4f} (expected excess risk {s2['ex_stat']:.4f}), while unbuffered 15-minute streaming settlement incurs a burst breach probability of {s3['p_burst']:.4f} and expected excess burst load of {s3['ex_burst']:.3f} CU, placing unmitigated annual SLA loss exposure squarely in the Tier-2 Elevated SLA Reserve tier (AUD {tr['tier2_fund_m']:.1f}M funded).

## Supplementary Questions

### yarra_2027_meridian9_mandate.json
Machine-readable rollout determination, operating-axis classifications, and six primary 2027 statistical forecasts as of {figs['as_of']}.

1. Synchronized 2027 pipeline compute demand (SAP-2027 Section 3.1):
a. Synchronized peak active compute load P_sync: {s1['sync_peak_cu']:.1f} CU (band {p1_lo:.1f} to {p1_hi:.1f} CU).
b. Compute Peak Factor kappa_sync: {s1['kappa_sync']:.3f} (band {k1_lo:.3f} to {k1_hi:.3f}).

2. Stationary fixed-clock clearing risk exposure (SAP-2027 Section 3.2):
a. Stationary fixed-clock exceedance probability P_stat (X > {tr['c_risk']:.2f}): {s2['p_stat']:.4f} (band {p2_lo:.4f} to {p2_hi:.4f}).
b. Stationary expected excess risk E_stat_excess: {s2['ex_stat']:.4f} (band {ex2_lo:.4f} to {ex2_hi:.4f}).

3. Unbuffered 2027 streaming burst clearing exposure (SAP-2027 Section 3.3):
a. Unbuffered per-interval burst breach probability P_burst (X > {tr['c_burst']:.1f} CU): {s3['p_burst']:.4f} (band {p3_lo:.4f} to {p3_hi:.4f}).
b. Expected per-interval excess unbuffered demand E_burst_excess: {s3['ex_burst']:.3f} CU (band {ex3_lo:.3f} to {ex3_hi:.3f} CU).

### yarra_2027_meridian9_forecast.xlsx
Six-tab live-formula Excel audit workbook opening on Executive_Mandate and linking each primary forecast, archive reconciliation total, empirical diagnostic, and ratified track boundary across Compute_Registration, Adaptive_Risk_Stationary, Buffer_Burst_Deconv, Policy_Tracks_Inputs, and Data_Audit_Notes.

## Step-by-Step

### Independent step 1: Synchronized 2027 peak compute profile and Compute Peak Factor
1. Reconciled `pipeline_cycle_profiles_2026.csv` ({c1['raw_profile_rows']:,} raw rows) against `pipeline_registry_2026.tsv` ({c1['raw_registry_rows']:,} rows) per SAP-2027 Section 2.1, excluding {c1['aborted_runs']} aborted partial runs and {c1['superseded_revisions']} superseded first revisions to isolate {c1['completed_runs']:,} finalized runs ({c1['conformed_profile_rows']:,} observations) and deducting cluster `standby_cu` to obtain grand mean active load {s1['obs_mean_active_cu']:.2f} CU.
2. Evaluated naive functional summaries on the conformed active profiles: cross-sectional timestamp averaging smears timing-jittered peaks down to {s1['rivals']['agg_mean']['peak_cu']:.1f} CU (factor {s1['rivals']['agg_mean']['kappa']:.3f}, leaving residual SD {s1['sigma_agg_resid_cu']:.2f} CU against the model-free second-difference noise floor of {s1['sigma_diff_floor_cu']:.2f} CU), while per-curve GCV smoothing-spline maxima ({s1['rivals']['spline_max']['kappa']:.3f}), rigid cross-correlation shift alignment ({s1['rivals']['rigid_cc']['kappa']:.3f}), single-template elastic warping EM ({s1['rivals']['one_tpl_em']['kappa']:.3f}, residual SD {s1['sigma_1tpl_cu']:.2f} CU), and local Gaussian peak centering ({s1['rivals']['local_peak_reg']['kappa']:.3f}) stack negatively correlated execution bursts onto one synthetic peak.
3. Fitted joint amplitude-phase warped-FPCA EM registration ({b1['n_basis_primary']}-knot penalized RBF basis with bandwidth multiplier {b1['rbf_bw_mult']:.2f} and penalty {b1['rbf_penalty']:.2f}, {b1['em_grid'][0]}x{b1['em_grid'][1]} power-warp and amplitude quadrature grid over [{b1['warp_grid_lo']:.1f}, {b1['warp_grid_hi']:.1f}] x [{b1['amp_grid_lo']:.1f}, {b1['amp_grid_hi']:.1f}], {b1['em_iters']} deterministic EM iterations) separating monotone cycle-timing variation (log-warp SD {s1['sd_log_alpha']:.3f}) from the leading antithetic stage-specialization mode; this raises marginal log-likelihood by {s1['ll_gain_vs_1tpl']:,.0f} nats over single-template elastic warping and brings residual SD to {s1['sigma_golden_cu']:.2f} CU near the {s1['sigma_diff_floor_cu']:.2f} CU noise floor.
4. Result: synchronized peak active compute load P_sync is {s1['sync_peak_cu']:.1f} CU (band {p1_lo:.1f} to {p1_hi:.1f} CU) and Compute Peak Factor kappa_sync is {s1['kappa_sync']:.3f} (band {k1_lo:.3f} to {k1_hi:.3f}).

### Independent step 2: Stationary fixed-clock risk exceedance and expected excess risk
1. Reconciled `adaptive_risk_monitor_2026.csv` ({c2['raw_monitor_rows']:,} raw rows) against `clearing_stream_registry_2026.json` ({c2['total_registry_streams']} total streams) per SAP-2027 Section 2.2, excluding {c2['excluded_streams']} non-production streams ({c2['excluded_stream_rows']} rows) and dropping {c2['duplicate_retransmissions_dropped']} stale duplicate collector retransmissions by latest `ingest_utc` to isolate {c2['active_production_streams']:,} active 160-hour production streams ({c2['conformed_active_events']:,} unique events, {c2['conformed_transitions']:,} inter-event transitions, and {c2['zero_event_active_streams']} zero-event active streams).
2. Diagnosed preferential state-dependent sampling bias across standard estimators: raw empirical exceedance ({s2['rivals']['raw_emp']['p_stat']:.4f}), equal-weighted per-stream mean ({s2['rivals']['stream_mean']['p_stat']:.4f}), LOCF gap-duration weighting ({s2['rivals']['locf_gap']['p_stat']:.4f}), trapezoidal integration ({s2['rivals']['trapezoid']['p_stat']:.4f}), uniform hourly interpolation ({s2['rivals']['hourly_interp']['p_stat']:.4f}), standard non-preferential continuous-time OU transition MLE ({s2['rivals']['naive_ou_mle']['p_stat']:.4f}, biased mean {s2['rivals']['naive_ou_mle']['mu']:.3f}), and naive Exponential/Cox gap-intensity inverse weighting ({s2['rivals']['naive_cox_iiw']['p_stat']:.4f}, attenuated polling elasticity {s2['rivals']['naive_cox_iiw']['gamma_hat']:.3f}) all cluster between {s2['rivals']['hourly_interp']['p_stat']:.4f} and {s2['rivals']['raw_emp']['p_stat']:.4f} because long unobserved gaps traverse mean-reverting calm excursions; even right-censored short-gap IIW at 1.0h ({s2['rivals']['short_gap_iiw_10h']['p_stat']:.4f}), 0.5h ({s2['rivals']['short_gap_iiw_05h']['p_stat']:.4f}), and 0.1h ({s2['rivals']['short_gap_iiw_01h']['p_stat']:.4f}) remains strongly upward-biased due to calm left-tail support depletion.
3. Maximized the exact full-path killed-generator Feynman-Kac Ornstein-Uhlenbeck log-likelihood ({fk['grid_primary']}-point spatial discretization over [{fk['dom_lo']:.1f}, {fk['dom_hi']:.1f}] using symmetric tridiagonal spectral decomposition of the reversible killed semigroup including exact left/right window boundary and zero-event survival terms), recovering stationary mean {s2['mu_hat']:+.4f}, stationary SD {s2['sd_hat']:.3f}, reversion rate {s2['theta_hat']:.3f} per hour, baseline polling rate {s2['lam0_hat']:.4f} per hour, and state elasticity {s2['gamma_hat']:.3f}, improving full-path joint log-likelihood by {s2['ll_gain_vs_ou']:,.1f} nats over non-preferential continuous-time OU ({s2['ll_fk']:.1f} vs {s2['ll_nonpref_ou']:.1f}).
4. Result: stationary fixed-clock risk exceedance probability P_stat is {s2['p_stat']:.4f} (band {p2_lo:.4f} to {p2_hi:.4f}) and stationary expected excess risk E_stat_excess is {s2['ex_stat']:.4f} (band {ex2_lo:.4f} to {ex2_hi:.4f}).

### Independent step 3: Unbuffered streaming burst breach probability and excess load
1. Conformed `buffered_settlement_load_2026.csv` ({c3['raw_load_rows']:,} raw rows) and `clearing_buffer_audit_2026.sqlite` per SAP-2027 Section 2.3 and `meridian9_changelog_2026.txt`, dropping {c3['shadow_replay_dropped']} `SHADOW_REPLAY` rows, dividing {c3['pre_aug_decicu_normalized']:,} pre-August deci-CU observations by {nmp['decicu_divisor']:.1f} (`v9.2.3`), and applying all {c3['restated_intervals_applied']} latest `FINALIZED` SQLite restatements (excluding {c3['superseded_prelim_audits']} `SUPERSEDED_PRELIM` records) to recover the unbroken sequence of {c3['production_intervals']:,} consecutive 15-minute buffered clearing loads.
2. Diagnosed the causal filter order and time-irreversibility directly on the conformed buffered series: sample autocorrelations cut off sharply after lag 3 (lag 1 {s3['acfs']['lag_1']:.4f}, lag 2 {s3['acfs']['lag_2']:.4f}, lag 3 {s3['acfs']['lag_3']:.4f}, lag 4 {s3['acfs']['lag_4']:.4f}, lag 5 {s3['acfs']['lag_5']:.4f}), establishing a {nmp['filter_taps']}-tap moving-average buffer, while direct model-free time-reversibility tests strongly reject time-symmetric and minimum-phase dynamics (lag-1 z = {s3['tr1_z']:.1f}, lag-2 z = {s3['tr2_z']:.1f}). Raw buffered observations ({s3['rivals']['raw_y']['ex_burst']:.3f} CU), Gaussian MA(3) tails ({s3['rivals']['gauss_ma3']['ex_burst']:.3f} CU), causal AR(8) whitening ({s3['rivals']['ar8_whiten']['ex_burst']:.3f} CU), and exact invertible minimum-phase MA(3) deconvolution (`h_min` = {s3['h_min_phase']}, strictly positive minimum {s3['min_x_minphase']:.1f} CU, yet collapsing excess to {s3['rivals']['min_phase_ma3']['ex_burst']:.3f} CU and leaving 3rd-order residual dependence c3z = {s3['c3_min_z']:.1f}) all severely understate unbuffered burst exposure, while naive uniform 4-tap Wiener deconvolution inflates excess to {s3['rivals']['unif4_wiener']['ex_burst']:.3f} CU.
3. Maximized the exact stationary frequency-domain Jacobian non-Gaussian likelihood over unit-sum {nmp['filter_taps']}-tap causal filters (Shifted-Gamma innovation MLE with {nmp['trim_primary']}-interval edge trim, cross-checked against exact backward time-domain recursion), recovering the ramp-up buffer weights `h_hat` = {s3['h_hat']} (all three moving-average zeros outside the unit circle), reducing residual 3rd-order dependence from {s3['c3_min_z']:.1f} to {s3['c3_prim_z']:.1f}, and gaining {s3['ll_ng_gain']:,.1f} nats of Johnson-SU non-Gaussian log-likelihood over the second-order-identical minimum-phase spectral twin.
4. Result: unbuffered per-interval burst breach probability P_burst is {s3['p_burst']:.4f} (band {p3_lo:.4f} to {p3_hi:.4f}) and expected per-interval excess unbuffered demand E_burst_excess is {s3['ex_burst']:.3f} CU (band {ex3_lo:.3f} to {ex3_hi:.3f} CU).

### Combine
Applying SAP-2027 Section 4 against the ratified November 2026 track schedule in `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`, superseding `Provisional_Aug2026` and excluding `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, and `support_ticket_queue_2026.csv`), unrounded Compute Peak Factor {s1['kappa_sync']:.3f} sits cleanly inside [{tr['compute_lines'][0]:.2f}, {tr['compute_lines'][1]:.2f}), selecting Burst-Elastic Compute with ample margin on both sides. Combining unrounded stationary risk exceedance ({s2['p_stat']:.4f}), unbuffered expected excess burst load ({s3['ex_burst']:.3f} CU), {tr['annual_windows']:,} annual peak 15-minute clearing windows, and the ratified AUD {tr['unit_penalty_m']:.4f}M penalty rate (combined multiplier AUD {tr['exposure_mult_m']:.1f}M) yields Annual SLA Loss Exposure of AUD {m['annual_sla_exposure_m']:.3f}M (AUD {m['annual_sla_exposure_m_2dp']:.2f}M), sitting squarely inside [AUD {tr['reserve_lines'][0]:.2f}M, AUD {tr['reserve_lines'][1]:.2f}M) across all defensible modeling variants (AUD {m['family_exposure_min']:.3f}M to AUD {m['family_exposure_max']:.3f}M) to authorize the January 2027 MERIDIAN-9 rollout under Tier-2 Elevated SLA Reserve (AUD {tr['tier2_fund_m']:.1f}M funded).

## Alternative Answers / Paths

Valid routes:
1. Warped-FPCA EM with alternative smooth functional bases, priors, and warp parameterizations (22-knot or 30-knot RBF, 16-knot or 20-knot cubic B-splines, 22-term cosine basis, wider warp grid, correlated amplitude-phase prior, NPMLE free-prior EM, extended-knot RBF, boundary-preserving logit warp, or parametric 2-bump warped EM): P_sync spans {s1['family_peak_min']:.1f} to {s1['family_peak_max']:.1f} CU and kappa_sync spans {s1['family_kappa_min']:.3f} to {s1['family_kappa_max']:.3f}, all selecting Burst-Elastic Compute.
2. Full-path killed-generator Feynman-Kac OU MLE across grid sizes ({fk['grid_variants'][0]}, {fk['grid_variants'][1]}, {fk['grid_variants'][2]}, {fk['grid_variants'][3]}), capped ({fk['cap_variants'][0]:.0f}, {fk['cap_variants'][1]:.0f}, {fk['cap_variants'][2]:.0f} per hour) vs uncapped vs softplus vs log-quadratic polling intensity, wider or narrower state domains, interior-transitions-only likelihood, or short-interval trimming (`dt >= {fk['min_dt_trim']:.3f}` hours): P_stat spans {s2['family_p_min']:.4f} to {s2['family_p_max']:.4f} and E_stat_excess spans {s2['family_ex_min']:.4f} to {s2['family_ex_max']:.4f}, all preserving Tier-2 authorization.
3. Non-minimum-phase causal buffer blind deconvolution via exact backward time-domain recursion, method-of-moments Shifted-Gamma parametric tail, EVT Peaks-Over-Threshold Generalized Pareto tail (above {nmp['pot_threshold_cu']:.1f} CU), Exponentially-Modified Gaussian, Johnson-SU, Weibull, LogNormal, or Inverse-Gaussian free-filter MLE, sample-ACF spectral max-phase root reflection, Lii-Rosenblatt 3rd-order or 2nd+3rd+4th-order cumulant matching, whitened Donoho Minimum Entropy Deconvolution, over-specified {nmp['overspec_taps']}-tap NMP MLE, or {nmp['trim_alt']}-interval edge trimming: P_burst spans {s3['family_p_min']:.4f} to {s3['family_p_max']:.4f} and E_burst_excess spans {s3['family_ex_min']:.3f} to {s3['family_ex_max']:.3f} CU, keeping Annual SLA Loss Exposure within AUD {m['family_exposure_min']:.3f}M to AUD {m['family_exposure_max']:.3f}M (Tier-2 Elevated SLA Reserve).

Tempting wrong approaches:
1. Cross-sectional mean averaging (kappa_sync {s1['rivals']['agg_mean']['kappa']:.3f}) or per-curve GCV-spline / rigid-shift / single-template elastic warping / local Gaussian peak-centering maxima (kappa_sync {s1['rivals']['spline_max']['kappa']:.3f} to {s1['rivals']['local_peak_reg']['kappa']:.3f}) paired with non-preferential CT-OU MLE (P_stat {s2['rivals']['naive_ou_mle']['p_stat']:.4f}), LOCF ({s2['rivals']['locf_gap']['p_stat']:.4f}), or naive Cox gap-intensity IIW ({s2['rivals']['naive_cox_iiw']['p_stat']:.4f}) and invertible minimum-phase MA(3) deconvolution ({s3['rivals']['min_phase_ma3']['ex_burst']:.3f} CU), which yield AUD {figs['routes']['cox_plus_minphase']['exposure_m']:.2f}M to AUD {figs['routes']['rigorous']['exposure_m']:.2f}M exposure and trigger Tier-3 Containment / Hold with Dedicated-Peak Compute (or AUD {figs['routes']['reflex']['exposure_m']:.2f}M Tier-1 Reserve with Standard Compute under raw buffered Y): ruled out by SAP-2027 Section 3.4 empirical consistency checks showing residual SD {s1['sigma_agg_resid_cu']:.2f} CU vs the {s1['sigma_diff_floor_cu']:.2f} CU floor, {s1['ll_gain_vs_1tpl']:,.0f} nats lost by single-template warping, {s2['ll_gain_vs_ou']:,.1f} nats lost by non-preferential CT-OU, buffered time-reversibility z = {s3['tr1_z']:.1f}, and {s3['ll_ng_gain']:,.1f} nats lost by minimum-phase MA(3).
2. Short-gap right-censored IIW ({s2['rivals']['short_gap_iiw_01h']['p_stat']:.4f} at 0.1h) paired with invertible minimum-phase MA(3) ({s3['rivals']['min_phase_ma3']['ex_burst']:.3f} CU, exposure AUD {figs['routes']['iiw01_plus_minphase']['exposure_m']:.2f}M), aggressive over-IIW ({s2['rivals']['over_iiw']['p_stat']:.4f}, exposure AUD {figs['routes']['s2_over_iiw']['exposure_m']:.2f}M), or naive uniform 4-tap Wiener deconvolution ({s3['rivals']['unif4_wiener']['ex_burst']:.3f} CU, exposure AUD {figs['routes']['s3_over_unif4']['exposure_m']:.2f}M), which falsely select Tier-1 Standard Reserve (AUD {tr['tier1_fund_m']:.1f}M) or Tier-3 Containment / Hold: ruled out by full-path killed-OU joint likelihood and non-minimum-phase residual independence checks.
"""
    out_path = task_dir / "submission.md"
    out_path.write_text(text, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    td = Path(__file__).resolve().parent.parent
    figs = json.loads((td / "generator" / "figures.json").read_text(encoding="utf-8"))
    write_submission(td, figs)
    print("Wrote submission.md")
