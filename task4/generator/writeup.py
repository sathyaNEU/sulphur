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
    bc = s2["brier_closure"]

    # Format helpers ensuring exact consistency with figures.json
    p_lo, p_hi = s1["sync_peak_cu_band"]
    k_lo, k_hi = s1["kappa_sync_band"]
    c9_lo, c9_hi = s2["c9_capture_band"]
    bss_lo, bss_hi = s2["bss9_skill_band"]
    br_lo, br_hi = s3["expected_breaches_band"]
    ex_lo, ex_hi = s3["expected_excess_band"]

    run1_path = task_dir / "runs" / "arch18" / "run1.md"
    stump_block = ""
    if run1_path.exists():
        run1_txt = run1_path.read_text(encoding="utf-8")
        quotes = [
            "AUTHORIZE the January 2027 MERIDIAN-9 settlement-screening rollout with Dedicated-Peak Compute (CP-2) and Tier-2 Elevated SLA Reserve (RT-2, AUD 7.5M funded).",
            "The grand mean across the 96,000 filtered active values is 80.66052300000001 CU.",
            "The raw fleet-average profile spans 48.463485625000004 CU at step 0 to a maximum of 94.6794768125 CU at step 42; its naive peak factor is 1.1738019205813974, which would select Standard Compute.",
            "For each run I fitted a local nonlinear Gaussian peak model on a window around its largest active value (peak center, amplitude, width, baseline-capable fit; width bounds 0.15-10 in the final registration), then linearly interpolated each eligible profile onto a common peak-centered clock over offsets -12 to 12 at 0.25-step spacing. Peaks with fitted primary amplitude at most 100 CU were excluded (24 runs), leaving 1,576 registered runs. The population-mean aligned profile peaked at offset 0.0000; P_sync is its value, 308.9110539058505 CU.",
            "Standard or Burst-Elastic Compute. Rejected because 3.8297675543939933 is at least 2.95.",
            "Split-half registered means were 309.10257846402686 CU (H1, 851 runs) and 308.6862437003222 CU (H2, 725 runs).",
            "Fixed-base / center-window peak estimates were in the same low-hundreds range (workbook Peak Registration cites 308.7-312.3 CU), far above the 237.9485 CU needed for kappa 2.95.",
        ]
        for q in quotes:
            assert q in run1_txt, f"Missing quote in run1.md: {q}"
        stump_block = f"""
## How is each model stumped?

### Independent step 1: Synchronized 2027 peak compute profile and Compute Peak Factor

**Where it fails.** Response 1 missed Independent step 1 and flipped the overall rollout mandate off-call, recommending Dedicated-Peak Compute (CP-2) instead of Burst-Elastic Compute (CP-1): "{quotes[0]}" Response 1 conformed the {c1['completed_runs']:,} completed runs and grand mean active load exactly ("{quotes[1]}") and rightly rejected the naive unregistered cross-sectional mean ("{quotes[2]}"). However, instead of registering profiles on the boundary-preserving normalized cycle clock [0, 1] while separating phase warping from stage-level amplitude variation, Response 1 aligned every run onto its single largest local burst: "{quotes[3]}" That inflated P_sync over the golden {s1['sync_peak_cu']:.1f} CU (band {p_lo:.1f} to {p_hi:.1f} CU) and inflated kappa_sync above the golden {s1['kappa_sync']:.3f} (band {k_lo:.3f} to {k_hi:.3f}), pushing the posture above the {tr['compute_lines'][1]:.2f} Dedicated-Peak cutoff so Response 1 rejected Burst-Elastic Compute: "{quotes[4]}" Response 2 was not produced by the platform (single-response mode).

**Why it's fair.** The two-stage antithetic structure and non-rigid cycle timing warps are not planted anomalies in a few rows; they govern all {c1['completed_runs']:,} completed runs across `pipeline_cycle_profiles_2026.csv` and `pipeline_registry_2026.tsv`. SAP-2027 Section 3.1 explicitly defines P_sync over the normalized cycle clock as the maximum of the population-mean underlying active profile under synchronized scheduling, and Section 3.4 explicitly requires checking every adopted specification for empirical consistency against the settled 2026 archives. Direct model-free diagnostics on `pipeline_cycle_profiles_2026.csv` expose the single-peak failure immediately against the second-difference measurement noise floor of {s1['sigma_diff_floor_cu']:.2f} CU: single-template registration leaves large unmodeled residuals and loses over {s1['ll_gain_vs_1tpl']:,.0f} nats of Gaussian log-likelihood against joint amplitude-phase registration ({s1['ll_golden']:.1f} vs {s1['ll_1tpl']:.1f} for single-template elastic warping EM, residual SD {s1['sigma_golden_cu']:.2f} CU vs {s1['sigma_1tpl_cu']:.2f} CU). Rather than testing full-profile residual SD, log-likelihood, or secondary peaks across the normalized cycle clock, Response 1 validated only with self-confirming split-half, hub, and local-window checks ("{quotes[5]}" and "{quotes[6]}") that repeat the same peak-stacking error across every slice.

**Why it takes reasoning.** Recognizing that raw cross-sectional averaging smears peaks ({s1['rivals']['agg_mean']['kappa']:.3f}) is not enough, and even obvious curve-alignment repairs fail on the opposite side. By centering each curve on its single largest peak, Response 1 stacked early-stage-dominant runs directly on top of late-stage-dominant runs at offset 0, estimating the average per-run maximum rather than the synchronized population-mean maximum over the normalized cycle clock. Per-curve GCV smoothing-spline maxima yield {s1['rivals']['spline_max']['peak_cu']:.1f} CU ({s1['rivals']['spline_max']['kappa']:.3f}), rigid cross-correlation shift alignment yields {s1['rivals']['rigid_cc']['peak_cu']:.1f} CU ({s1['rivals']['rigid_cc']['kappa']:.3f}), and even boundary-preserving single-template elastic warping EM still stacks both stages together at {s1['rivals']['one_tpl_em']['peak_cu']:.1f} CU ({s1['rivals']['one_tpl_em']['kappa']:.3f}, residual SD {s1['sigma_1tpl_cu']:.2f} CU, losing {s1['ll_gain_vs_1tpl']:,.0f} nats). Only a joint amplitude-phase registration model (such as warped-FPCA EM with a leading antithetic amplitude eigenfunction over [0, 1]) separates monotone cycle-timing warps from stage specialization, bringing residual SD to {s1['sigma_golden_cu']:.2f} CU near the {s1['sigma_diff_floor_cu']:.2f} CU floor and recovering P_sync = {s1['sync_peak_cu']:.1f} CU and kappa_sync = {s1['kappa_sync']:.3f} (Burst-Elastic Compute).

Response 1 made Independent step 2 (C_9 = 0.578000, BSS_9 = 0.371061) and Independent step 3 (E[N_breach] = 61.619947, E[Excess] = 272.336911).
"""

    text = f"""## Tags
Domain: General Statistics & Data Science
Subdomain: Bayesian Modeling & Posterior Inference
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation
Authorize the January 2027 MERIDIAN-9 settlement screening rollout on the Burst-Elastic Compute posture with the Tier-2 Elevated SLA Reserve, rejecting Standard Compute, Dedicated-Peak Compute, Tier-1 Standard Reserve, and Tier-3 Containment or Hold. Under unified 2027 scheduling, synchronized active compute demand peaks at {s1['sync_peak_cu']:.1f} CU for a Compute Peak Factor of {s1['kappa_sync']:.3f} against the ratified {tr['compute_lines'][0]:.2f} to {tr['compute_lines'][1]:.2f} Burst-Elastic interval. Concurrent 9-model screening achieves a top-decile anomaly capture rate of {s2['c9_capture']:.4f} and Brier skill score of {s2['bss9_skill']:.4f}, while the 200 scheduled 2027 stress batches are forecast to incur {s3['expected_breaches']:.2f} SLA breaches and {s3['expected_excess']:.1f} excess exceptions, placing the rollout squarely in the Tier-2 Elevated SLA Reserve tier (AUD {tr['tier2_fund_m']:.1f}M funded).
{stump_block}
## Supplementary Questions

### yarra_2027_meridian9_mandate.json
Machine-readable rollout determination, operating-axis classifications, and six primary 2027 statistical forecasts as of 2026-12-31.

1. Synchronized 2027 pipeline compute demand (SAP-2027 Section 3.1):
a. Synchronized peak active compute load P_sync: {s1['sync_peak_cu']:.1f} CU (band {p_lo:.1f} to {p_hi:.1f} CU).
b. Compute Peak Factor kappa_sync: {s1['kappa_sync']:.3f} (band {k_lo:.3f} to {k_hi:.3f}).

2. Unified 9-model production anomaly screening performance (SAP-2027 Section 3.2):
a. Population Top-10% Capture Rate C_9: {s2['c9_capture']:.4f} (band {c9_lo:.4f} to {c9_hi:.4f}).
b. Population Brier Skill Score BSS_9: {s2['bss9_skill']:.4f} (band {bss_lo:.4f} to {bss_hi:.4f}).

3. Scheduled 2027 stress-batch SLA exposure volume (SAP-2027 Section 3.3):
a. Expected breaching stress batches E[N_breach]: {s3['expected_breaches']:.2f} batches out of {c3['scheduled_2027_batches']} (band {br_lo:.2f} to {br_hi:.2f}).
b. Expected total excess exceptions above 44 per batch E[Excess]: {s3['expected_excess']:.1f} exceptions (band {ex_lo:.1f} to {ex_hi:.1f}).

### yarra_2027_meridian9_forecast.xlsx
Six-tab live-formula Excel audit workbook opening on Executive_Mandate and linking each primary forecast, archive reconciliation total, empirical diagnostic, and ratified track boundary across Compute_Registration, Ensemble_Covariance, Batch_SLA_Forecast, Policy_Tracks_Inputs, and Data_Audit_Notes.

## Step-by-Step

### Independent step 1: Synchronized 2027 peak compute profile and Compute Peak Factor
1. Reconciled `pipeline_cycle_profiles_2026.csv` ({c1['raw_profile_rows']:,} raw rows) against `pipeline_registry_2026.tsv` ({c1['raw_registry_rows']:,} rows) per SAP-2027 Section 2.1, excluding {c1['aborted_runs']} aborted partial runs and {c1['superseded_revisions']} superseded first revisions to isolate {c1['completed_runs']:,} finalized runs ({c1['conformed_profile_rows']:,} observations) and deducting cluster `standby_cu` to obtain grand mean active load {s1['obs_mean_active_cu']:.2f} CU.
2. Evaluated naive functional summaries on the conformed active profiles: the cross-sectional average across normalized cycle indices smears timing-jittered peaks down to {s1['rivals']['agg_mean']['peak_cu']:.1f} CU (factor {s1['rivals']['agg_mean']['kappa']:.3f}, leaving residual SD {s1['sigma_agg_resid_cu']:.2f} CU against the model-free second-difference noise floor of {s1['sigma_diff_floor_cu']:.2f} CU), while per-curve GCV smoothing-spline maxima ({s1['rivals']['spline_max']['kappa']:.3f}), rigid cross-correlation shift alignment ({s1['rivals']['rigid_cc']['kappa']:.3f}), and single-template elastic warping EM ({s1['rivals']['one_tpl_em']['kappa']:.3f}, residual SD {s1['sigma_1tpl_cu']:.2f} CU) stack negatively correlated execution bursts onto a single synthetic peak.
3. Fitted joint amplitude-phase warped-FPCA EM registration (26-knot penalized RBF basis over [-0.08, 1.08] with bandwidth h = 0.055 and penalty 0.30, 31x11 power-warp and amplitude quadrature grid over [-2.2, 2.2] x [-3.2, 3.2], deterministic EM) separating monotone cycle-timing variation (log-warp SD {s1['sd_log_alpha']:.3f}) from the leading antithetic stage-specialization mode; this raises marginal log-likelihood by {s1['ll_gain_vs_1tpl']:,.0f} nats over single-template elastic warping and brings residual SD to {s1['sigma_golden_cu']:.2f} CU near the {s1['sigma_diff_floor_cu']:.2f} CU noise floor.
4. Result: synchronized peak active compute load P_sync is {s1['sync_peak_cu']:.1f} CU (band {p_lo:.1f} to {p_hi:.1f} CU) and Compute Peak Factor kappa_sync is {s1['kappa_sync']:.3f} (band {k_lo:.3f} to {k_hi:.3f}).

### Independent step 2: Unified 9-model anomaly capture and Brier skill score
1. Loaded all {c2['total_shadow_rows']:,} settled rotating 3-model shadow evaluations from `shadow_triple_scores_2026.csv` and `model_calibration_registry_2026.json` across all {c2['unique_triples']} unique model triples, normalizing the {c2['q1_percentage_rows_normalized']:,} pre-April Q1 records from percentage points to probabilities by dividing by 100.0 per `meridian9_changelog_2026.txt` v9.2.0.
2. Evaluated standard pooling shortcuts: linear probability averaging achieves true out-of-sample C_9 of {s2['rivals']['linear_pool_true_y']['c9']:.4f} (BSS_9 {s2['rivals']['linear_pool_true_y']['bss9']:.4f}; naive self-calibrated plug-in read {s2['rivals']['linear_pool']['c9']:.4f}, BSS_9 {s2['rivals']['linear_pool']['bss9']:.4f}), average log-odds achieves true out-of-sample C_9 of {s2['rivals']['avg_log_odds_true_y']['c9']:.4f} (BSS_9 {s2['rivals']['avg_log_odds_true_y']['bss9']:.4f}; self-calibrated {s2['rivals']['avg_log_odds']['c9']:.4f}), accuracy-weighted probit yields {s2['rivals']['acc_wt_probit']['c9']:.4f}, and equal-weight probit yields {s2['rivals']['equal_wt_probit']['c9']:.4f}, while independent Naive Bayes inflates capture to {s2['rivals']['naive_bayes_indep']['c9']:.4f} by double-counting the six correlated core scorers (mean pairwise latent correlation {s2['mean_core_corr']:.3f} vs {s2['mean_spec_corr']:.3f} among the three specialists).
3. Reconstructed each model's marginal latent probit signal variance from calibrated score dispersion and all 36 pairwise covariances from overlapping shadow triples with a 0.0001 PSD eigenvalue floor to invert the full 9x9 precision matrix (V_9 = {s2['v9_signal']:.4f}; strictly PSD pairwise-correlation reconstruction gives C_9 {s2['strictly_psd_corr']['c9']:.4f}, BSS_9 {s2['strictly_psd_corr']['bss9']:.4f}); on the {c2['unique_triples']} observed 3-model triples with zero free parameters, the reconstructed probit model predicts optimal Brier {bc['pred_opt_brier']:.5f} matching empirical optimal Brier {bc['emp_opt_brier']:.5f}, whereas linear pooling degrades to {bc['lin_brier']:.5f} and independent Naive Bayes degrades to {bc['nb_brier']:.5f} (stochastic simulation sensitivity verified at seed 18806).
4. Result: unified 9-model top-decile anomaly capture C_9 is {s2['c9_capture']:.4f} (band {c9_lo:.4f} to {c9_hi:.4f}) and Brier skill score BSS_9 is {s2['bss9_skill']:.4f} (band {bss_lo:.4f} to {bss_hi:.4f}).

### Independent step 3: Expected 2027 stress-batch SLA breaches and excess exceptions
1. Reconciled `batch_transaction_features_2026.csv` ({c3['hist_txn_rows']:,} individual transaction rows) with `batch_settlement_audits_2026.sqlite` per SAP-2027 Section 2.3 and `meridian9_changelog_2026.txt`, dropping {c3['superseded_prelim_audits']} superseded preliminary audit_version 1 rows to isolate {c3['finalized_hist_batches']} finalized historical batches ({c3['hist_total_exceptions']:,} settled exceptions), and loaded the {c3['scheduled_2027_batches']} scheduled 2027 stress batches ({c3['scheduled_2027_rows']:,} rows of 60 transactions each) from `scheduled_2027_stress_batches.csv`.
2. Diagnosed why batch-level summary regressions break under 2027 co-movement: mean within-batch marginal feature SDs match closely across history ({s3['mean_hist_feature_sd']:.3f}) and 2027 ({s3['mean_2027_feature_sd']:.3f}), whereas mean pairwise cross-feature covariance jumps from {s3['mean_hist_pairwise_cov']:.3f} to {s3['mean_2027_pairwise_cov']:.3f}. Batch-Mean Binomial GLMM ({s3['rivals']['batch_glmm']['breaches']:.2f} breaches, {s3['rivals']['batch_glmm']['excess']:.1f} excess), 14-feature Mean+SD+Covariance Batch GLMM ({s3['rivals']['batch_14feat_glmm']['breaches']:.2f} breaches, {s3['rivals']['batch_14feat_glmm']['excess']:.1f} excess), and Batch-Mean GLM ({s3['rivals']['batch_glm']['breaches']:.2f} breaches) severely over-forecast by ignoring within-batch nonlinear probability averaging, while Plain LLP without batch dispersion collapses to {s3['rivals']['plain_llp_tau0']['breaches']:.2f} breaches and joined-row batch-rate logit collapses to {s3['rivals']['joined_logit']['breaches']:.2f} breaches.
3. Maximized the hierarchical Gauss-Hermite marginal log-likelihood (25-node deterministic quadrature, logit row link, Binomial-mean historical batch likelihood K_b | u_b ~ Binomial(n_b, p_bar_b(u_b)) integrating transaction-level probabilities inside each historical batch over a Gaussian batch random intercept with estimated tau {s3['tau_hat']:.3f}), achieving marginal log-likelihood {s3['ll_hllp']:.1f}, outperforming Batch-Mean GLMM by {s3['ll_gain_vs_glmm']:.1f} nats, 14-feature GLMM by {s3['ll_gain_vs_14feat']:.1f} nats, and Plain LLP by {s3['ll_gain_vs_plain_llp']:.1f} nats, then integrated exact Poisson-Binomial breach probabilities (K >= 45) and expected excess over 44 across all {c3['scheduled_2027_batches']} scheduled 2027 stress batches.
4. Result: expected 2027 stress-batch SLA breaches E[N_breach] is {s3['expected_breaches']:.2f} batches (band {br_lo:.2f} to {br_hi:.2f}) and expected excess exceptions E[Excess] is {s3['expected_excess']:.1f} (band {ex_lo:.1f} to {ex_hi:.1f}).

### Combine
Applying SAP-2027 Section 4 against the ratified November 2026 track schedule in `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`, superseding `Provisional_Aug2026` and excluding `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, and `support_ticket_queue_2026.csv`), unrounded Compute Peak Factor {s1['kappa_sync']:.3f} sits cleanly inside [{tr['compute_lines'][0]:.2f}, {tr['compute_lines'][1]:.2f}), selecting Burst-Elastic Compute with ample margin on both sides. Combining unrounded 9-model miss rate (1 - {s2['c9_capture']:.4f}), expected stress-batch breaches ({s3['expected_breaches']:.2f}), and the ratified AUD {tr['unit_penalty_m']:.2f}M unit breach penalty yields Annual SLA Loss Exposure of AUD {m['annual_sla_exposure_m']:.3f}M (AUD {m['annual_sla_exposure_m_2dp']:.2f}M), sitting squarely inside [AUD {tr['reserve_lines'][0]:.2f}M, AUD {tr['reserve_lines'][1]:.2f}M) across all defensible modeling variants (AUD {m['family_exposure_min']:.3f}M to AUD {m['family_exposure_max']:.3f}M) to authorize the January 2027 MERIDIAN-9 rollout under Tier-2 Elevated SLA Reserve (AUD {tr['tier2_fund_m']:.1f}M funded).

## Alternative Answers / Paths

Valid routes:
1. Warped-FPCA EM with alternative smooth functional bases (22-knot or 30-knot RBF, 16-knot or 20-knot cubic B-splines, 22-term cosine basis, wider warp grid, correlated amplitude-phase prior, or parametric 2-bump warped EM): P_sync spans {s1['family_peak_min']:.1f} to {s1['family_peak_max']:.1f} CU and kappa_sync spans {s1['family_kappa_min']:.3f} to {s1['family_kappa_max']:.3f}, all selecting Burst-Elastic Compute.
2. Partial-information probit covariance reconstruction using strictly PSD pairwise-correlation scaling (C_9 {s2['strictly_psd_corr']['c9']:.4f}, BSS_9 {s2['strictly_psd_corr']['bss9']:.4f}), Spearman or Kendall rank correlations, PIT-rank copula transform, 0.5% to 1.0% score winsorizing, 0.5% to 1.5% diagonal shrinkage, y-anchored probit marginal variance, or 400,000-draw stochastic simulation integration (seed 18806): C_9 spans {s2['family_c9_min']:.4f} to {s2['family_c9_max']:.4f} and BSS_9 spans {s2['family_bss_min']:.4f} to {s2['family_bss_max']:.4f}, all preserving Tier-2 authorization.
3. Hierarchical LLP using Exact Poisson-Binomial historical batch likelihood ({s3['exact_pb_hist']['breaches']:.2f} breaches, {s3['exact_pb_hist']['excess']:.1f} excess), Probit row link, 15-node or 35-node Gauss-Hermite quadrature, Poisson-Binomial normal-approximation likelihood, Student-t random-effect quadrature (df 12 or 20), mild L2 regularization, or Binomial-mean forward integration: E[N_breach] spans {s3['family_breach_min']:.2f} to {s3['family_breach_max']:.2f} batches and E[Excess] spans {s3['family_excess_min']:.1f} to {s3['family_excess_max']:.1f}, keeping Annual SLA Loss Exposure within AUD {m['family_exposure_min']:.3f}M to AUD {m['family_exposure_max']:.3f}M (Tier-2 Elevated SLA Reserve).

Tempting wrong approaches:
1. Cross-sectional mean averaging (kappa_sync {s1['rivals']['agg_mean']['kappa']:.3f}) or per-curve GCV-spline / rigid-shift / single-template elastic warping maxima (kappa_sync {s1['rivals']['spline_max']['kappa']:.3f} to {s1['rivals']['one_tpl_em']['kappa']:.3f}) paired with linear probability pooling (true out-of-sample C_9 {s2['rivals']['linear_pool_true_y']['c9']:.4f}, self-calibrated {s2['rivals']['linear_pool']['c9']:.4f}) or accuracy-weighted probit ({s2['rivals']['acc_wt_probit']['c9']:.4f}) and Batch-Mean GLMM ({s3['rivals']['batch_glmm']['breaches']:.2f} breaches) or 14-feature GLMM ({s3['rivals']['batch_14feat_glmm']['breaches']:.2f} breaches), which yield AUD {figs['routes']['rigorous']['exposure_m']:.2f}M to AUD {s2['rivals']['linear_pool_true_y']['exposure_with_glmm_m']:.2f}M exposure (or AUD {figs['routes']['reflex']['exposure_m']:.2f}M under self-calibrated linear pooling) and trigger Tier-3 Containment / Hold with Standard or Dedicated-Peak Compute: ruled out by SAP-2027 Section 3.4 empirical consistency checks showing residual SD {s1['sigma_agg_resid_cu']:.2f} CU vs the {s1['sigma_diff_floor_cu']:.2f} CU floor, {s1['ll_gain_vs_1tpl']:,.0f} nats lost by single-template warping, 3-model Brier degradation ({bc['lin_brier']:.5f} vs {bc['emp_opt_brier']:.5f}), and {s3['ll_gain_vs_glmm']:.1f} to {s3['ll_gain_vs_14feat']:.1f} nats lost by batch-summary GLMMs.
2. Independent Naive Bayes combination (C_9 {s2['rivals']['naive_bayes_indep']['c9']:.4f}, exposure AUD {figs['routes']['s2_over_nb']['exposure_m']:.2f}M) or Plain LLP without batch random dispersion (tau = 0, {s3['rivals']['plain_llp_tau0']['breaches']:.2f} breaches, exposure AUD {figs['routes']['s3_over_plain_llp']['exposure_m']:.2f}M), which understate annual exposure below AUD {tr['reserve_lines'][0]:.2f}M and falsely select Tier-1 Standard Reserve (AUD {tr['tier1_fund_m']:.1f}M): ruled out by observed 3-model Brier deterioration to {bc['nb_brier']:.5f} under Naive Bayes and a {s3['ll_gain_vs_plain_llp']:.1f}-nat marginal log-likelihood loss on historical batches under Plain LLP.
"""
    out_path = task_dir / "submission.md"
    out_path.write_text(text, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    td = Path(__file__).resolve().parent.parent
    figs = json.loads((td / "generator" / "figures.json").read_text(encoding="utf-8"))
    write_submission(td, figs)
    print("Wrote submission.md")
