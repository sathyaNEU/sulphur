## Tags

Domain: General Statistics & Data Science
Subdomain / Task Type: Regression & Classification Model Diagnostics
Analysis Type: Forecasting & Predictive Modeling

## Final Recommendation

Activate Monitoring Rule Profile Band-2 (Elevated) for Gate_Cls, Band-2 (Expanded) for Gate_Nov, and Band-2 (Active-Breaker) for Gate_Tail with Systemic Reserve Escalation Dial-B (Elevated Monitoring) for the January 2027 RASE-4 national rollout, rejecting both the Band-1/Dial-A under-provisioning profile and the Band-3/Dial-C over-escalation profile. For the full-model population logistic regression, the debiased conditional log-odds slope of VEL_SIG_01 is 0.943 per standard deviation and the population linear-predictor standard deviation gamma is 2.112. Across the planned screening volume expansion, Stichting Rijnwaard Statistiek should expect 20,776 previously unseen canonical anomaly signatures during Phase 1 (double historical volume) and 30,256 unseen signatures across the full 2027 rollout (triple historical volume). In the dual-channel clearing stress archive, the upper-tail joint survival scaling exponent eta is 0.799, projecting 15.61 simultaneous extreme dual-channel breaches per million planned clearing windows.

## Supplementary Questions

### rijnwaard_monitoring_rule_2027.json

Production gateway configuration JSON holding the committed 2027 monitoring rule profile, systemic reserve escalation dial, all six population forecasts with bands, and rejected alternative profiles.

1. Population classifier structural signal parameters for the full-model logistic specification:
a. Conditional structural log-odds slope beta_1 of VEL_SIG_01: 0.943 log-odds per SD (band 0.915 to 0.971).
b. Population full-model linear-predictor standard deviation gamma: 2.112 log-odds SD (band 2.049 to 2.175).

2. Forward unseen canonical anomaly-signature discovery counts beyond the settled 2026 production archive:
a. Phase 1 expansion (double historical volume): 20,776 unseen signature codes (band 19,486 to 21,008).
b. Full 2027 rollout (triple historical volume): 30,256 unseen signature codes (band 25,900 to 30,813).

3. Dual-channel simultaneous extreme breach exposure at the MRS-2027 marginal tail level across the planned 2027 clearing windows:
a. Upper-tail joint survival scaling exponent eta: 0.799 (band 0.754 to 0.823).
b. Expected annual simultaneous dual-channel breaches E_dual: 15.61 breaches per million clearing windows (band 11.50 to 17.00).

### rijnwaard_statistical_calibration_2027.xlsx

Six-tab calibration audit workbook opening on the committed monitoring rule determination with live Excel formulas reconciling all six forecasts, gate indices, I_sys, and alternative specifications.

1. Tab Rule Determination carries the committed Band-2 / Band-2 / Band-2 profile and Dial-B classification linked via live formulas to all three component calibration sheets.
2. Tabs Classifier Signal AMP, Signature Discovery, Dual-Channel Extremes, Alternative Methods, and Definitions & Scope reconcile every conformation count, diagnostic check, and rejected alternative.

## Step-by-Step

### Independent step 1: Full-model structural signal sensitivity and linear-predictor dispersion

1. Read benchmark_cohort_2026.csv (3,680 raw rows) and feature_registry_2026.json (544 deployed standardized predictors, primary velocity indicator VEL_SIG_01); excluded 280 unlabelled PROVISIONAL_BENCH rows and superseded 200 earlier duplicate extractions by retaining the latest extracted_utc per eval_id, leaving 3,200 settled labelled records (aspect ratio p/n = 0.170).
2. Evaluated standard logistic specifications on the conformed cohort using 5-fold cross-validation (shuffled KFold, seed 4160 on eval_id-sorted rows): unpenalized logistic MLE converged cleanly but inflated raw coefficients to beta_1 = 1.277 and ||beta||_2 = 3.316 while failing cross-validation (log-loss 0.7298, calibration slope 0.345); CV-winning Ridge logistic regression (L2 = 140, log-loss 0.5338, calibration slope 0.958) attracted the hurried standard route yet shrank the structural estimates downward to beta_1 = 0.619 and ||beta||_2 = 1.581, while univariate logit attenuated beta_1 to 0.615 through logistic non-collapsibility.
3. Solved the exact 4-equation Sur-Candes (2019) and Salehi-Abbasi-Hassibi (2019) logistic approximate message passing fixed-point system via 45-node Gauss-Hermite quadrature, inverting empirical norm (3.316) and intercept (-0.469) into unbiased population parameters (alpha* = 1.354 at L2 = 0); verified invariance across L2 penalties from 0 to 180 (debiased beta_1 spanning 0.934 to 0.943 and gamma spanning 2.075 to 2.112).
4. Result: structural log-odds slope beta_1 = 0.943 log-odds per SD (band 0.915 to 0.971) and population linear-predictor standard deviation gamma = 2.112 log-odds SD (band 2.049 to 2.175).

### Independent step 2: Multi-horizon unseen anomaly-signature discovery forecasts

1. Read signature_event_log_2026.csv (30,800 raw rows) and signature_crosswalk_2026.tsv per MRS-2027 and rase4_deployment_notes_2026.txt; excluded 800 REPLAY_SHADOW harness rows and mapped 1,405 early-January LEG4-XXXXX tokens to canonical RW-XXXXXX hashes, yielding 30,000 settled production events covering 16,820 distinct signatures (singletons phi_1 = 12,418, doubletons phi_2 = 2,278, phi_3 = 1,218, phi_4 = 524).
2. Tested standard extrapolation approaches and ruled each out against empirical diagnostics: Heaps power law fitted the rarefaction curve with R^2 = 0.99927 yet overshot the 50/50 chronological split (8,101 vs actual 7,063) and projected U(2.0) = 24,373 and U(3.0) = 35,106; Chao-2009 finite-horizon extrapolation undershot at U(2.0) = 17,597 and U(3.0) = 22,588 due to medium-tier doubleton contamination; exact all-k zero-truncated Negative Binomial MLE converged toward the logarithmic-series boundary and collapsed to 17,182; and raw alternating Good-Toulmin diverged past 679,332 at t = 3.0.
3. Solved the exact KKT-converged Kiefer-Wolfowitz zero-truncated Poisson-mixture NPMLE over phi_1 through phi_18 (160 log-spaced rate nodes from 0.01 to 20.0) to project over 60,000 events (2.0x volume) and 90,000 events (3.0x volume), and corroborated it against all-k NPMLE (U(3.0) = 30,447), Orlitsky-Suresh-Wu (2016) Binomial Smoothed Good-Toulmin (U(3.0) = 28,012), and Efron-Thisted weighted NNLS (U(3.0) = 30,244); on the 50/50 split the nonparametric estimators tracked actual discoveries (6,813 and 6,800 vs 7,063).
4. Result: expected unseen canonical anomaly signatures of 20,776 (band 19,486 to 21,008) for Phase 1 expansion (double historical volume) and 30,256 (band 25,900 to 30,813) for the full 2027 rollout (triple historical volume).

### Independent step 3: Sub-asymptotic dual-channel simultaneous extreme breach exposure

1. Read dual_channel_stress_telemetry.sqlite per MRS-2027 and schema_audit_log: divided all 30,000 readings in stress_2025_v1 by 100.0 to conform to native units and pooled with 30,000 native windows in stress_2026_v2 for 60,000 paired windows (normal-score correlation 0.469, Kendall tau 0.353).
2. Diagnosed upper-tail dependence directly from empirical chi(u) = P(U > u, V > u) / (1 - u): chi(u) declined monotonically from 0.3960 at u = 0.90 to 0.3240 at u = 0.95, 0.2683 at u = 0.98, and 0.1767 at u = 0.995, refuting positive asymptotic dependence (chi > 0). Full-sample Student-t copula MLE (nu >= 2.0) won global copula log-likelihood (15,336.1 vs Gaussian 7,468.4) yet imposed chi > 0 and overstated 1-in-5,000 concurrent breaches at E_dual = 95.00 per million (deterministic MC seed 41688, 600,000 draws; Kendall-tau Gumbel gave 86.91), whereas Gaussian copula (4.80), Kendall-tau Survival-Gumbel (1.62), and BIC-winning 3-component GMM (4.35) severely understated joint tails.
3. Transformed conformed channels to mid-rank unit-Frechet margins and applied Ledford-Tawn (1996) upper-tail Hill estimation to the structure variable T = min(-1/log U, -1/log V) at threshold q = 0.975 (1,500 tail exceedances) evaluated at marginal tail level p* = 0.0002 over 1,000,000 planned 2027 windows, verified for flat threshold stability across q = 0.960 to 0.990 (eta = 0.794 to 0.802, E_dual = 14.90 to 15.81) and across unit-Pareto Hill, POT-GPD MLE, and log-log survival OLS.
4. Result: residual upper-tail dependence exponent eta = 0.799 (band 0.754 to 0.823) and 2027 simultaneous extreme dual-channel breach count E_dual = 15.61 breaches per million clearing windows (band 11.50 to 17.00).

### Combine

Using unrounded estimates under MRS-2027 and the ratified Ratified_Dec2026 schedule in monitoring_dial_schedule_2027.xlsx (ignoring the archived Provisional_Q2_2026 draft, the historical 2025 retrospective review, and non-scoped latency/fee extracts): Gate_Cls = beta_1 * gamma = 1.99 sits inside [1.55, 2.75), assigning Band-2 (Elevated); Gate_Nov = U(3.0) = 30,256 sits inside [24,000, 32,000), assigning Band-2 (Expanded); Gate_Tail = E_dual = 15.61 sits inside [9.5, 21.0), assigning Band-2 (Active-Breaker). Combining non-additively yields I_sys = (1.99)^0.70 * (30,256/10,000)^0.65 * (1 + 15.61/10)^0.75 = 6.73, comfortably inside [5.10, 7.95), assigning Dial-B (Elevated Monitoring) with clear margins to every gate and dial cutoff. By contrast, the CV/R^2/AIC standard workflow activates Band-1 / Band-3 / Band-3 and Dial-C (I_sys = 13.00).

## Alternative Answers / Paths

Valid routes:
1. Salehi-Abbasi-Hassibi Ridge-AMP inversion at L2 = 50 yields beta_1 = 0.938 and gamma = 2.093 (Gate_Cls = 1.96, Band-2), and at L2 = 120 yields beta_1 = 0.935 and gamma = 2.081 (Gate_Cls = 1.95, Band-2), both inside band and keeping Dial-B.
2. Column-standardized MLE-AMP (sample column SD = 1) yields beta_1 = 0.936 and gamma = 2.109, inside band and keeping Band-2 and Dial-B.
3. Orlitsky-Suresh-Wu Binomial Smoothed Good-Toulmin (k+2, q = 1/(t+1)) yields U(2.0) = 20,201 and U(3.0) = 28,012 (Band-2), and Efron-Thisted weighted NNLS yields U(2.0) = 20,771 and U(3.0) = 30,244 (Band-2), both inside band and keeping Dial-B.
4. Canonical Orlitsky-Suresh-Wu (2016) Theorem 1 Poisson Smoothed Good-Toulmin (r = (1/(2t)) log(n(t+1)^2/(t-1)), giving r = 3.127 at t = 2.0 and r = 2.065 at t = 3.0) yields U(2.0) = 19,725 and U(3.0) = 26,229 (Band-2), keeping Dial-B.
5. Ledford-Tawn unit-Pareto Hill (q = 0.985) yields eta = 0.783 and E_dual = 13.97 (Band-2), and Weibull plotting positions i/(N+1) at q = 0.975 yield E_dual = 15.51 (Band-2), both keeping Dial-B.
6. Ledford-Tawn unit-Frechet log-log survival OLS (q = 0.975) yields eta = 0.779 and E_dual = 13.25 (Band-2), keeping Dial-B.

Tempting wrong approaches:
1. Standard cross-validation, rarefaction R^2, and copula AIC workflow (5-fold CV-winning Ridge L2 = 140 giving beta_1 = 0.619, gamma = 1.581, Gate_Cls = 0.98 Band-1; Heaps rarefaction power law giving U(3.0) = 35,106 Band-3; AIC-winning Student-t copula giving E_dual = 95.00 Band-3) selects Band-1 / Band-3 / Band-3 and Dial-C (I_sys = 13.00). Ruled out by MRS-2027 Section 3.1 requiring underlying population parameters rather than regularized predictive weights, by 50/50 split discovery overshoot (8,101 vs actual 7,063), and by empirical chi(u) decaying from 0.3960 to 0.1767 refuting Student-t asymptotic dependence.
2. Direct raw estimation (unpenalized logistic MLE giving beta_1 = 1.277, gamma = 3.316, Gate_Cls = 4.23 Band-3; linear Good-Turing t * f_1 giving U(3.0) = 37,254 Band-3 or Chao-2009 giving 22,588 Band-1; Gaussian copula giving E_dual = 4.80 Band-1) activates Band-3 / Band-3 / Band-1 and Dial-C (I_sys = 8.66). Ruled out by severe high-dimensional MLE calibration failure (CV slope 0.345), neglect of multi-tier re-discovery overlap, and Gaussian copula understatement of empirical upper-tail exceedance by 51.0% at u = 0.995.
