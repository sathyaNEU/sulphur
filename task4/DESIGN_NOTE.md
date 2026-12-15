# task4: Stichting Rijnwaard Statistiek 2027 RASE-4 Monitoring Rule and Systemic Escalation Dial

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Dial_Sys | 5.1/7.95 | 6.732 | 0.849 | 2.246 | 8.664 | 12.06 | forced |
| Gate_Cls | 1.55/2.75 | 1.991 | 0.0581 | 0.9795 | 4.234 | 0.9795 | S1 |
| Gate_Nov | 24000/32000 | 3.026e+04 | 2.24e+03 | 2.259e+04 | 3.725e+04 | 3.511e+04 | S2 |
| Gate_Tail | 9.5/21 | 15.61 | 3.28 | 4.799 | 4.799 | 85 | S3 |

| Run route | Call | Dial_Sys | Gate_Cls | Gate_Nov | Gate_Tail |
|---|---|---|---|---|---|
| calibrated | wrong | 5.412 | 0.5045 | 3.317e+04 | 53.67 |
| cutoff | wrong | 1.626 | 0.6384 | 2.259e+04 | 4.352 |
| generous | wrong | 34.12 | 4.234 | 3.511e+04 | 86.91 |
| hedge | wrong | 0.8053 | 0.378 | 1.718e+04 | 1.619 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_beta1 | Step1 | 0.9428 | 0.9245 to 0.9544 | moves | - | - | lost |
| F1_gamma | Step1 | 2.112 | 2.052 to 2.124 | moves | - | - | lost |
| F2_u2 | Step2 | 2.078e+04 | 2.004e+04 to 2.1e+04 | - | moves | - | lost |
| F2_u3 | Step2 | 3.026e+04 | 2.74e+04 to 3.106e+04 | - | moves | - | lost |
| F3_e_dual | Step3 | 15.61 | 11.46 to 16.68 | - | - | moves | lost |
| F3_eta | Step3 | 0.7995 | 0.7608 to 0.8102 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task4
```

Unobserved part: The 2027 RASE-4 monitoring rule determination requires three unobserved population statistical quantities across three separate telemetry archives: (1) the true full-model structural log-odds slope beta_1 and population linear-predictor norm gamma = ||beta||_2 of a moderately high-dimensional binary classifier (n=3,200, p=544, kappa=0.170) where finite-sample MLE inflates and cross-validated L2 regularization shrinks both targets; (2) the expected counts of previously unseen anomaly signature codes U(2.0) and U(3.0) arriving over 60,000 and 90,000 future events beyond the 30,000-event observed archive; and (3) the sub-asymptotic upper-tail residual dependence index eta and simultaneous 1-in-5,000 dual-channel extreme breach rate E_dual per million 2027 clearing windows, which sit far above the empirical sample's rare joint counts.
Instruments: (1) `benchmark_cohort_2026.csv` (3,680 raw rows, 3,200 settled labelled rows x 544 standardized predictors) sees the binary outcome and predictors directly, but unpenalized MLE read raw gives beta_1=1.277, gamma=3.316 (Gate_Cls=4.23, Band-3) while 5-fold CV-winning Ridge (L2=140, cal_slope=0.958) gives beta_1=0.619, gamma=1.581 (Gate_Cls=0.98, Band-1); (2) `signature_event_log_2026.csv` (30,800 raw rows, 30,000 settled events, S_obs=16,820, f1=12,418, f2=2,278) sees historical occurrences directly, but Heaps power-law rarefaction read raw (R^2=0.9993) files U(3.0)=35,106 (Band-3), linear Good-Turing files 37,254 (Band-3), and Chao-2009 files 22,588 (Band-1); (3) `dual_channel_stress_telemetry.sqlite` (60,000 paired windows across 2025 v1 and 2026 v2 tables) sees historical joint stress directly, but Gaussian copula read raw files E_dual=4.80/M (Band-1) while AIC-winning Student-t copula (dLL=+7,868 over Gaussian) files 85.00/M (Band-3; 95.00/M on cut pack).
Referee: Closed-archive composite falsification check (observes_target=False, truth=0.0): averages (i) Step 1 AMP penalty-sweep invariance |gamma_hat(l2=120) - gamma_hat(l2=0)| / gamma_hat(l2=0) (AMP 0.015 vs raw norm drift 0.523), (ii) Step 2 50/50 chronological discovery calibration error at t=1.0 plus higher-order frequency-spectrum fidelity (golden KW 0.035 vs Heaps 0.147 vs Chao 0.238), and (iii) Step 3 empirical upper-tail chi(0.995)=0.1767 consistency against model-implied chi(0.995) (Ledford-Tawn 0.007 error vs Student-t 0.98+ and Gaussian 0.51+). Golden composite error is 0.0191 against rigorous_standard 0.722, generous_over 0.710, direct_raw 0.461, and hedge_ztnb_sg 0.424.
Strongest standard route: Rigorous standard route selects 5-fold CV-winning Ridge logistic regression (L2=140, CV log-loss 0.5338 vs MLE 0.7298, cal_slope 0.958 -> Gate_Cls=0.98, Band-1), rarefaction-curve Heaps power law (R^2=0.9993 -> Gate_Nov=35,106, Band-3), and full-sample AIC-winning Student-t copula (dLL=+7,867.6 over Gaussian -> Gate_Tail=85.00 in core / 95.00 on cut pack, Band-3), yielding Dial_Sys=12.06 (13.00 on cut pack, Dial-C) and earning 10/100; refuted by penalty-sweep invariance in `benchmark_cohort_2026.csv`, multi-order frequency-of-frequencies residuals and 50/50 split error in `signature_event_log_2026.csv`, and monotonically decaying empirical chi(u) in `dual_channel_stress_telemetry.sqlite`.
Said out loud: S1: "At n=3,200 and p=544 (kappa=0.170), unpenalized logistic MLE inflates slopes and predictor norm via the Sur-Candes phase transition while CV-winning Ridge shrinks both downward and univariate or Platt fits attenuate via logistic non-collapsibility" (4 dependent steps left: conform cohort and verify isotropic standardization, fit logistic estimator at one or more L2 levels, solve the 4-equation Gauss-Hermite AMP fixed-point system to invert empirical norm and intercept into (gamma, b0), and debias beta_1 = b1_raw / alpha_* while verifying invariance across penalties). S2: "At forward volumes t=2.0x and t=3.0x over a heterogeneous rare-signature spectrum, Heaps power-law extrapolation overshoots, Chao-2009 and Gamma-Poisson undershoot due to medium-tier f2 contamination, and raw Good-Toulmin explodes" (4 dependent steps left: conform legacy prefixes and exclude shadow replays to obtain 30,000 settled events, extract the frequency-of-frequencies vector phi_1..phi_22, solve the nonparametric Kiefer-Wolfowitz Poisson-mixture NPMLE or Orlitsky-Suresh-Wu Binomial SGT / Efron-Thisted NNLS, and project expected unseen counts at both t=2.0 and t=3.0). S3: "The dual-channel clearing stress copula is asymptotically independent (chi=0) with strong sub-asymptotic tail dependence eta ~ 0.80 decoupled from bulk correlation, so AIC-winning Student-t and Gumbel massively overstate rare joint breaches while Gaussian, Survival-Gumbel, and BIC-winning GMM(3) severely understate them" (4 dependent steps left: conform 2025 basis-point v1 and 2026 native v2 stress tables before ranking, transform to rank-based unit-Frechet or unit-Pareto margins and build T = min(X_F, Y_F), diagnose decaying chi(u) vs stable eta across thresholds q in [0.96, 0.99], and estimate eta and E_dual via Ledford-Tawn Hill/GPD/log-OLS).
Worth: S1 worth 1.012 on Gate_Cls vs family spread 0.0581 (17.4x spread; band 0.915 to 0.971 on beta_1, 2.049 to 2.175 on gamma); S2 worth 7,668 on Gate_Nov vs family spread 2,244 (3.4x spread; band 19,486 to 21,008 on U(2.0), 25,900 to 30,813 on U(3.0)); S3 worth 10.81 on Gate_Tail vs family spread 3.28 (3.3x spread; band 0.754 to 0.823 on eta, 11.50 to 17.00 on E_dual).
Regimes: second stump (three completely independent statistical archives with zero shared rows; each stump acts exclusively on its own archive and opens its own distinct governance control gate while co-driving the non-additive Dial_Sys).
Sharp: S1: (1) yes, finite-sample proportional logistic inflation/shrinkage is a core high-dimensional theorem; (2) no, CV rewards biased Ridge and MLE fails CV; (3) exact 4-equation AMP inversion uniquely pins beta_1 and gamma across all L2 >= 0; (4) one-step Hybrid unpenalized-X1 Ridge keeps 0% of Step 1; (5) double-sided vise puts Ridge/Hybrid/Platt in Band-1 and MLE in Band-3. S2: (1) yes, nonparametric unseen-discovery extrapolation for t > 1 is a classic mathematical-statistics theorem; (2) no, Heaps fits R^2=0.9993 and Chao passes 50/50 split; (3) KKT-converged KW NPMLE, OSW SGT, and Efron-Thisted NNLS all converge cleanly to Band-2 on both horizons; (4) one-step Chao-2009 keeps 0% of Step 2; (5) double-sided vise puts Chao/ZTNB in Band-1 and Heaps/LinGT/RawGT in Band-3. S3: (1) yes, Ledford-Tawn sub-asymptotic tail dependence under chi=0 is a cornerstone extreme-value theorem; (2) no, Student-t wins full-sample copula AIC by +7,868 nats; (3) Frechet-Hill, Pareto-Hill, Frechet-GPD, and Log-OLS converge cleanly across q in [0.95, 0.99]; (4) one-step BIC-winning GMM(3) keeps 0% of Step 3; (5) double-sided vise puts Gaussian/SurvGumb/GMM(3) in Band-1 and Student-t/Gumbel/GMM(2) in Band-3.
Earns: Each hard step lost alone earns 60 (call wrong); any two hard steps lost earn 35 (<= 45); reflex route earns 10 (<= 35); rigorous standard route earns 10; calibrated, cutoff, generous, and hedge run routes each earn 10; each stump fixed alone on the reflex route earns 35 (at most one-third of step weight rescued).

## Build brief

World: Stichting Rijnwaard Statistiek (Utrecht, Netherlands, EUR), an independent quantitative methodology foundation operating the RASE-4 automated interbank payment-anomaly screening engine. Before the January 1, 2027 national rollout at 3x historical volume, the Supervisory Methodology Auditor reviews the 2027 monitoring rule profile under Monitoring Rule Standard MRS-2027 (Rev. 2, December 2026). All records are stamped up to as-of date 2026-12-31. Frozen seeds: SEED_S1=41604 (N1=3,200 settled rows x P1=544 predictors), SEED_S2=41622 (N2=30,000 settled signature events), SEED_S3=41611 (N3=60,000 paired clearing windows).
Frozen: Exact process parameters (N1=3200, P1=544, B0=-0.35, B1=0.96, GAMMA=2.20; N2=30000, T_H1=2.0, T_H2=3.0, 3-tier spectrum 150 core + 7500 medium + 145000 rare; N3=60000, 0.65 SurvGumbel(3.4) + 0.35 Frank(-2.0), P_TAIL_TARGET=0.0002, M_WINDOWS_2027=1,000,000); MRS-2027 band thresholds Gate_Cls [1.55, 2.75], Gate_Nov [24000, 32000], Gate_Tail [9.5, 21.0], Dial_Sys [5.10, 7.95]; non-additive combination formula I_sys = Gate_Cls^0.70 * (Gate_Nov/10000)^0.65 * (1 + Gate_Tail/10)^0.75; golden call Band-2 / Band-2 / Band-2 with Dial-B; all 6 graded figures and bands.
Files: 12 usable files in target/ across 7 formats (.csv, .sqlite, .tsv, .xlsx, .json, .txt, .pdf), zero dictionaries or manifests:
  1. `benchmark_cohort_2026.csv` (large messy CSV #1, 3,680 rows x 549 cols: 3,200 settled labelled rows + 280 unlabelled provisional holdout rows with blank label + 200 superseded earlier-extract duplicate eval_ids resolved by latest `extracted_utc`; features named by registry codes where `VEL_SIG_01` maps to column 0 via `feature_registry_2026.json`).
  2. `signature_event_log_2026.csv` (large messy CSV #2, 30,800 rows: 30,000 settled production events including 1,405 pre-v4 legacy-prefixed codes before the 2026-01-18 06:00 UTC cutover mapped cleanly via `signature_crosswalk_2026.tsv` + 800 `REPLAY_SHADOW` harness rows excluded per `MRS-2027` §2.2).
  3. `dual_channel_stress_telemetry.sqlite` (SQLite DB with two tables: `stress_2025_v1` holding 30,000 2025 windows in basis-point scaled units x100 and `stress_2026_v2` holding 30,000 2026 windows in native units, plus `schema_audit_log` recording the 2026-01-01 scale cutover).
  4. `signature_crosswalk_2026.tsv` (tab-separated canonical crosswalk mapping legacy pre-v4 signature prefixes to 8-character canonical hashes, no glosses).
  5. `feature_registry_2026.json` (JSON metadata registry mapping production predictor codes to deployment blocks, identifying `VEL_SIG_01` as the primary velocity-anomaly indicator and recording standardization basis).
  6. `monitoring_dial_schedule_2027.xlsx` (multi-sheet Excel register with archived `Provisional_Q2_2026` draft sheet and ratified `Ratified_Dec2026` MRS-2027 control-band thresholds and dial formula parameters).
  7. `MRS-2027_monitoring_rule_standard.pdf` (Word-exported PDF via `officepdf.py`, 3 pages: defines exact estimands WHAT, population exclusions, non-additive formula, band thresholds, tie-break `>=`, JSON schema keys, never names any estimation method).
  8. `rase4_retrospective_review_2025.pdf` (Word-exported PDF via `officepdf.py`, 2 pages: retrospective 2025 review context explicitly marked historical and non-binding for 2027 calibration).
  9. `rase4_deployment_notes_2026.txt` (plain-text 2026 engineering release changelog mixing routine platform changes with the 2026-01-01 v2 native stress unit cutover, 2026-01-18 hash migration, shadow mirroring, and year-end backfill staging).
  10. `governance_correspondence_dec2026.txt` (short email thread between Finn Coolen and Emily Timmerman confirming `Ratified_Dec2026` replaces `Provisional_Q2_2026` and confirming 1,000,000 planned 2027 clearing windows).
  11. `clearing_latency_sla_2026.csv` (unlabelled distractor #1: monthly gateway p50/p95/p99 latency telemetry across 18 clearing nodes; never used by golden).
  12. `participant_fee_tiers_2026.xlsx` (unlabelled distractor #2: 2026 clearing participant fee schedule and rebate bands; never used by golden).
Never filed: No mention of Sur-Candes, AMP, phase transition, non-collapsibility, Good-Toulmin, Orlitsky, Efron-Thisted, Kiefer-Wolfowitz, Heaps, Chao, Ledford-Tawn, asymptotic independence, eta, Frechet, Hill, or GPD anywhere in `prompt.txt`, `MRS-2027`, or any pack file; no data dictionary, readme, or field notes; no `TEST`/`CANCELLED`/`SANDBOX` status strings; no answer key or method hint column.
Goldens: (1) `rijnwaard_monitoring_rule_2027.json` (machine-readable production rule profile with `rule_profile`, `systemic_dial`, all three gate evaluations, non-additive `I_sys`, all 6 graded forecasts with exact precision from `figures.json`, and audit provenance); (2) `rijnwaard_statistical_calibration_2027.xlsx` (six domain-native workbook tabs via `postprocess.py`: `Rule Determination`, `Classifier Signal AMP`, `Signature Discovery`, `Dual-Channel Extremes`, `Alternative Methods`, `Definitions & Scope`; live Excel formulas tying every gate and `I_sys` directly to unrounded inputs).
Free: Non-deciding distractor row values, email prose phrasing, visual formatting palette and typography in PDFs and Excel workbook, and non-deciding feature names for columns 2..544.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Full-model structural signal sensitivity and linear-predictor dispersion | hard | S1 | Debiased structural log-odds slope beta_1 = 0.943 (band 0.915 to 0.971) and population linear-predictor norm gamma = 2.112 (band 2.049 to 2.175) | 25.0 |
| Independent step 2: Multi-horizon unseen anomaly-signature discovery forecasts | hard | S2 | Expected unseen distinct anomaly signatures U(2.0) = 20,776 (band 19,486 to 21,008) at 2x volume and U(3.0) = 30,256 (band 25,900 to 30,813) at 3x volume | 25.0 |
| Independent step 3: Sub-asymptotic dual-channel simultaneous extreme breach exposure | hard | S3 | Residual upper-tail dependence coefficient eta = 0.799 (band 0.754 to 0.823) and 2027 simultaneous 1-in-5,000 dual-breach rate E_dual = 15.61 per million windows (band 11.50 to 17.00) | 25.0 |

Pair test: Every figure of Step 1 is invariant to S2 and S3; every figure of Step 2 is invariant to S1 and S3; every figure of Step 3 is invariant to S1 and S2. Dropping S1 alone flips Gate_Cls to Band-1 (0.98) and Dial_Sys to Dial-A (4.10), earning 60; dropping S2 alone flips Gate_Nov to Band-1 (22,588), earning 60; dropping S3 alone flips Gate_Tail to Band-1 (4.80) and Dial_Sys to Dial-A (4.59), earning 60; every pair dropped earns 35 (call wrong).
Combine: MRS-2027 maps Gate_Cls = beta_1 * gamma (1.99 -> Band-2 vs [1.55, 2.75]), Gate_Nov = U(3.0) (30,256 -> Band-2 vs [24,000, 32,000]), Gate_Tail = E_dual (15.61 -> Band-2 vs [9.5, 21.0]), and computes non-additive Dial_Sys = Gate_Cls^0.70 * (Gate_Nov/10000)^0.65 * (1 + Gate_Tail/10)^0.75 = 6.73 (Dial-B vs [5.10, 7.95]); Combine quantities feed the Final Recommendation (15 pts) and are never graded as cross-step figures.
Points shape: Recommendation 15.0, Step 1 25.0 (2 items at 12.5), Step 2 25.0 (2 items at 12.5), Step 3 25.0 (2 items at 12.5), Instruction Following 10.0; total 100.0; largest single item 12.5 (< 20); one hard step lost 60, two lost 35, reflex route 10.

## Alternative paths

Valid routes: (1) Step 1 via Salehi-Abbasi-Hassibi Ridge-AMP inversion at L2=50 (beta_1=0.938, gamma=2.093, Gate_Cls=1.96 -> Band-2) or L2=120 (beta_1=0.935, gamma=2.081, Gate_Cls=1.95 -> Band-2) or column-standardized MLE-AMP (beta_1=0.936, gamma=2.109), all inside band and landing Band-2; (2) Step 2 via Orlitsky-Suresh-Wu Binomial Smoothed Good-Toulmin (k+2: U(2.0)=20,201, U(3.0)=28,012 -> Band-2), canonical OSW Theorem 1 Poisson SGT (U(2.0)=19,725, U(3.0)=26,229 -> Band-2), all-k KW NPMLE (20,835 / 30,430 -> Band-2), or Efron-Thisted weighted NNLS (U(2.0)=20,771, U(3.0)=30,244 -> Band-2), all inside band and landing Band-2; (3) Step 3 via Ledford-Tawn unit-Frechet Hill across q in [0.95, 0.99] (eta=0.794 to 0.808, E_dual=14.90 to 16.81), unit-Pareto Hill (q=0.985: eta=0.783, E_dual=13.97), POT-GPD MLE (q=0.975..0.985: E_dual=11.65 to 12.53), or unit-Frechet log-log survival OLS (E_dual=13.25), all inside band and landing Band-2; all valid combinations yield Dial_Sys in [5.27, 7.08] -> Dial-B.
Wrong approaches: (1) Rigorous CV/AIC standard workflow: 5-fold CV-winning Ridge logistic regression (beta_1=0.619, gamma=1.581, Gate_Cls=0.98 -> Band-1), Heaps power-law rarefaction extrapolation (R^2=0.9993, U(2.0)=24,373, U(3.0)=35,106 -> Band-3), and full-sample AIC-winning Student-t copula (dLL=+7,868 over Gaussian, eta=1.0, E_dual=85.00 in core / 95.00 on cut pack -> Band-3), yielding Dial_Sys=12.06 (13.00 on cut pack, Dial-C); ruled out by AMP penalty-sweep invariance, 50/50 split discovery overshoot (+14.7%) and higher-order frequency-spectrum misfit, and monotonically decaying empirical chi(u) (0.396 at 0.90 down to 0.177 at 0.995) refuting asymptotic dependence; (2) Direct raw workflow: unpenalized logistic MLE (beta_1=1.277, gamma=3.316, Gate_Cls=4.23 -> Band-3; fails 5-fold CV log-loss 0.730 vs 0.534 and cal_slope 0.345), linear Good-Turing / Chao-2009 / exact ZTNB MLE (37,254 Band-3 or 22,588 / 17,182 Band-1), and Gaussian copula (eta=0.735, E_dual=4.80 -> Band-1; understates empirical chi(0.995) by 51%).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed cohort (3,200x544), settled signature log (30,000 events, S_obs=16,820), and unit-conformed dual-channel stress table (60,000 windows) | assembly-reconciliation | MRS-2027 §2, `rase4_deployment_notes_2026.txt`, `signature_crosswalk_2026.tsv`, `feature_registry_2026.json` | exact row and entity counts | method shortcut: skips scale conformation or drops crosswalk/dedup rules | - | Instruction following (ungraded sub-step) |
| R2 | Debiased structural log-odds slope beta_1 = 0.943 and population linear-predictor norm gamma = 2.112 for `VEL_SIG_01` and full 544-feature model | modeling | MRS-2027 §3.1, `benchmark_cohort_2026.csv`, `feature_registry_2026.json` | beta_1 0.915 to 0.971; gamma 2.049 to 2.175 | method shortcut: 5-fold CV-winning Ridge (L2=140, cal_slope 0.958) gives beta_1=0.619, gamma=1.581; unpenalized MLE gives 1.277, 3.316 | R1 | Step 1 result |
| R3 | Expected unseen distinct anomaly signatures U(2.0) = 20,776 at 2x volume and U(3.0) = 30,256 at 3x volume | forecasting | MRS-2027 §3.2, `signature_event_log_2026.csv`, `signature_crosswalk_2026.tsv` | U(2.0) 19,486 to 21,008; U(3.0) 25,900 to 30,813 | dismissed own evidence: Heaps rarefaction power law (R^2=0.9993) gives 24,373 / 35,106; Chao-2009 gives 17,597 / 22,588; ZTNB gives 13,235 / 17,182 | R1 | Step 2 result |
| R4 | Sub-asymptotic upper-tail residual dependence eta = 0.799 and 2027 simultaneous 1-in-5,000 dual-channel breach count E_dual = 15.61 per million windows | uncertainty | MRS-2027 §3.3, `dual_channel_stress_telemetry.sqlite`, `governance_correspondence_dec2026.txt` | eta 0.754 to 0.823; E_dual 11.50 to 17.00 per million | stopped at the first story: AIC-winning Student-t copula gives eta=1.000, E_dual=85.00 (95.00 on cut pack); Gaussian copula gives 0.735, 4.80; BIC-winning GMM(3) gives 4.35 | R1 | Step 3 result |
| R5 | Internal structural verification diagnostics (AMP penalty-sweep invariance, 50/50 split & spectrum residuals, empirical chi(u) decay curve) | validation | MRS-2027 §3.4 | qualitative convergence + composite invariance <= 0.05 | dismissed own evidence: relies on 5-fold CV, R^2, and full-sample copula AIC | R2, R3, R4 | Instruction following (ungraded sub-step) |
| R6 | 2027 RASE-4 monitoring rule determination: Band-2 / Band-2 / Band-2 across Gate_Cls (1.99), Gate_Nov (30,256), Gate_Tail (15.61) and Systemic Reserve Escalation Dial-B (I_sys = 6.73) | synthesis | MRS-2027 §4, `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`) | exact monitoring rule profile and dial | method shortcut: rigorous standard route activates Band-1 / Band-3 / Band-3 and Dial-C (I_sys=13.00) | R2, R3, R4, R5 | Final Recommendation |

Carry-forward: Step 1 owns R2 (F1_beta1, F1_gamma, moved only by S1); Step 2 owns R3 (F2_u2, F2_u3, moved only by S2); Step 3 owns R4 (F3_eta, F3_e_dual, moved only by S3); R6 is the Final Recommendation combining R2, R3, and R4 non-additively (never graded as a cross-step figure).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry and cohort archives | Missed | Right | Right |
| R2 Debiased logistic signal (beta_1, gamma) | Missed | Missed | Right |
| R3 Multi-horizon unseen signatures U(2.0), U(3.0) | Missed | Missed | Right |
| R4 Sub-asymptotic dual-channel tail (eta, E_dual) | Missed | Missed | Right |
| R5 Internal structural invariance diagnostics | Missed | Missed | Right |
| R6 2027 monitoring rule profile and Dial-B call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Disclosing one statistical phenomenon (e.g., high-dimensional logistic AMP inflation, multi-horizon Good-Toulmin smoothing, or Ledford-Tawn sub-asymptotic tail dependence) rescues 0 of 6 results on the coded one-step shortcut and at most 1 of 6 (the named step alone) even after full derivation, leaving 2 hard steps and R6 wrong.
Pair estimate: 10.0 on the v6 rubric for the careful-but-hurried rigorous standard route (35.0 if a frontier run solves one hard step cleanly and misses the remaining two plus the call; both well under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Schedule authority in `monitoring_dial_schedule_2027.xlsx` | `Provisional_Q2_2026` draft thresholds vs `Ratified_Dec2026` thresholds | `Ratified_Dec2026` | `MRS-2027` §1.3 and `governance_correspondence_dec2026.txt` explicitly state `Ratified_Dec2026` supersedes the Q2 provisional draft |
| SF2 | Cohort rows included in Step 1 estimation | All 3,680 raw rows vs deduplicated 3,200 settled labelled rows | 3,200 settled labelled rows (`label_y` non-null, latest `extracted_utc` per `eval_id`) | `MRS-2027` §2.1 and `rase4_deployment_notes_2026.txt` exclude unlabelled `PROVISIONAL_BENCH` rows and supersede earlier extraction batches |
| SF3 | Step 1 estimand definition for `VEL_SIG_01` | Marginal univariate log-odds slope vs full 544-feature conditional structural log-odds slope beta_1 and full-model predictor SD gamma = sqrt(Var(X beta)) | Full 544-feature conditional structural beta_1 and population predictor SD gamma | `MRS-2027` §3.1 defines beta_1 holding all remaining 543 predictors fixed and defines gamma as the population standard deviation of the full 544-covariate linear predictor X beta |
| SF4 | Step 1 AMP penalty level choice | Unpenalized MLE-AMP (l2=0) vs Ridge-AMP (l2=25..180) vs column-standardized AMP | MLE-AMP (l2=0) as primary; all L2 in [0, 180] agree within 1.5% | same call (all 12 AMP variants give Gate_Cls in [1.94, 2.00] -> Band-2 and Dial-B) |
| SF5 | Shadow-mode and legacy-prefix signature events | Keep `REPLAY_SHADOW` or leave `LEGACY_SIG_` unmapped vs exclude `REPLAY_SHADOW` and remap via `signature_crosswalk_2026.tsv` | Exclude 800 `REPLAY_SHADOW` rows and remap 1,405 pre-cutover legacy prefixes to canonical 8-char codes (30,000 settled events) | `MRS-2027` §2.2 and `rase4_deployment_notes_2026.txt` mandate canonical production events only |
| SF6 | Step 2 discovery horizon counting basis | Total cumulative distinct signatures S_obs + U(t) vs strictly NEW previously unseen signatures U(t) arriving in the next t*n events | Strictly newly arriving unseen signatures U(t) not present in the 30,000 historical archive | `MRS-2027` §3.2 explicitly defines U(2.0) and U(3.0) as expected counts of previously unobserved distinct signature codes |
| SF7 | Step 2 nonparametric estimator family | KKT-converged Kiefer-Wolfowitz Poisson NPMLE vs Efron-Thisted weighted NNLS vs Orlitsky-Suresh-Wu Binomial/Poisson SGT | KKT-converged Kiefer-Wolfowitz NPMLE as primary; all 12 core + OSW Thm 1 variants land inside band | same call (all nonparametric variants yield U(3.0) in [25,950, 30,715] -> Band-2 and Dial-B) |
| SF8 | Dual-channel stress unit scale across 2025/2026 tables | Pool raw `stress_2025_v1` (x100 bp) and `stress_2026_v2` unscaled vs divide `stress_2025_v1` by 100 before ranking | Divide `stress_2025_v1` by 100 per schema cutover note before computing empirical ranks | `rase4_deployment_notes_2026.txt` and `schema_audit_log` state 2025 v1 readings are stored in scaled hundredths of native stress units |
| SF9 | Step 3 marginal tail level and annual window denominator | Marginal p* = 0.0002 (99.98th percentile per channel) over 1,000,000 planned 2027 windows vs arbitrary other exceedance level | Exact p* = 0.0002 per channel scaled to 1,000,000 planned 2027 clearing windows | `MRS-2027` §3.3 and `governance_correspondence_dec2026.txt` pin p* = 0.0002 and M_2027 = 1,000,000 |
| SF10 | Step 3 rank plotting position and Ledford-Tawn threshold | Mid-rank (i-0.5)/N vs Weibull i/(N+1); unit-Frechet vs unit-Pareto; Hill vs POT-GPD vs log-OLS across q in [0.95, 0.99] | Mid-rank unit-Frechet Hill at q=0.975 as primary; all 12 + GPD variants agree | same call (all Ledford-Tawn variants yield E_dual in [11.65, 16.81] -> Band-2 and Dial-B) |
| SF11 | Band boundary inclusivity and intermediate rounding | Strict `>` vs `>=` at band cutoffs; rounded vs unrounded inputs into I_sys | Inclusive lower bound `[L1, L2)` (`>=` moves up a band); unrounded inputs into I_sys | `MRS-2027` §4.1-§4.2 specifies `>=` and unrounded assembly; golden sits comfortably inside every band (same call either way) |
| SF12 | 2025 retrospective review PDF and distractor tables | Use 2025 review historical ratios or latency/fee tables vs exclude from 2027 calibration | Exclude 2025 review retrospective numbers and both distractors | `rase4_retrospective_review_2025.pdf` is explicitly retrospective; `MRS-2027` §1.2 scopes 2027 inputs strictly to the three settled telemetry archives in §2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Primary velocity indicator feature code | `VEL_SIG_01` | `feature_registry_2026.json` and `MRS-2027_monitoring_rule_standard.pdf` §3.1 |
| Step 1 cohort size and feature dimension | n=3,200 settled rows, p=544 predictors | `benchmark_cohort_2026.csv` after `MRS-2027` §2.1 exclusions |
| Step 2 forward volume multiples | t_1 = 2.0 (60,000 events), t_2 = 3.0 (90,000 events) | `MRS-2027_monitoring_rule_standard.pdf` §3.2 and `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`) |
| Step 3 marginal extreme exceedance level | p* = 0.0002 (99.98th percentile per channel) | `MRS-2027_monitoring_rule_standard.pdf` §3.3 |
| Planned 2027 annual clearing windows | M_2027 = 1,000,000 windows | `MRS-2027_monitoring_rule_standard.pdf` §3.3 and `governance_correspondence_dec2026.txt` |
| 2025 v1 stress table unit scale factor | 100.0 (divide v1 readings by 100.0) | `dual_channel_stress_telemetry.sqlite` (`schema_audit_log`) and `rase4_deployment_notes_2026.txt` |
| Gate_Cls band thresholds | [1.55, 2.75] (Band-1 / Band-2 / Band-3) | `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`) and `MRS-2027` §4.1 |
| Gate_Nov band thresholds | [24,000, 32,000] unseen signatures | `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`) and `MRS-2027` §4.1 |
| Gate_Tail band thresholds | [9.5, 21.0] dual breaches per million | `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`) and `MRS-2027` §4.1 |
| Dial_Sys band thresholds and exponents | [5.10, 7.95]; exponents (0.70, 0.65, 0.75) | `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`) and `MRS-2027` §4.2 |
| Step 1 AMP estimators | beta_1 0.943 (spread 0.029 across 12 variants), gamma 2.112 (spread 0.068) | Estimator family spread measured in `generator/core.py` |
| Step 2 nonparametric discovery estimators | U(2.0) 20,776 (spread 634), U(3.0) 30,256 (spread 2,244) | Estimator family spread measured in `generator/core.py` |
| Step 3 Ledford-Tawn estimators | eta 0.799 (spread 0.039), E_dual 15.61 (spread 3.28) | Estimator family spread measured in `generator/core.py` |

Variant battery: 12 variants of every modelled transport (AMP penalties l2=0..180, subsampling, and column standardization in Step 1; KKT-converged Kiefer-Wolfowitz NPMLE across k_fit=12..all-k, Efron-Thisted NNLS, and Orlitsky-Suresh-Wu Binomial SGT in Step 2; Ledford-Tawn Frechet/Pareto Hill, Weibull ranks, and log-OLS across q in [0.96, 0.99] in Step 3), all filing one answer (Band-2 / Band-2 / Band-2 and Dial-B).

## Tried and rejected

- Architectures 1-14 (2026-10-20 to 2026-11-25): Earlier physical/logistics/fleet designs retired after platform runs or 2026-12-11/12-13 anti-template and closed-strategy audits (archived in `cards/task4.json` lineage).
- Architecture 15 (2026-12-14 to 2026-12-15, Aldercrest Statistical Systems Inc., MAR(1,1)-t + RMT/BBP + panel ARFIMA): Platform Response 1 scored 75.0/100 (REDESIGN), cracking Step 2 RMT+BBP (`R235`) and Step 3 panel ARFIMA ReML (`R236`) cleanly and approximating Step 1 MAR(1,1)-t via 29-param K=4 MS-AR(2)-t Hamilton EM (`R237`). World and all three mechanisms permanently retired; re-rooted to Architecture 16.
- Arch 16 Candidate A (KSS leave-one-out bipartite variance decomposition): Discarded immediately after checking `skeleton_vocab.json` showed `twoway_fe_limited_mobility_bias` already existed on file.
- Arch 16 Candidate B (Superposed renewal deconvolution / Boolean coverage / Cumulant-cancelling convolution): Discarded immediately after checking `precedents.json` showed `R207`, `R208`, and `R201` had already retired them.
- Arch 16 Candidate C (Nonparametric 3-view BJR spectral mixture at K=3): Prototyped in Python and discarded because overlapping K=3 singular value s_3=0.010 gave wider spectral variance while GMM(K=3) landed within ~8% on class 2.
- Arch 16 Candidate D (Continuous-R BVN copula for Step 3): Prototyped in Python and discarded because Student-t landed within +10.4% and Gaussian slow-variation bent the Hill plot; replaced by 0.65 Survival-Gumbel(3.4) + 0.35 Frank(-2.0), which makes Student-t miss by +445% while winning AIC by +7,868 nats and holds Ledford-Tawn flat across q in [0.96, 0.99].

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: A monitoring rule with its expected alert count (`monitoring-rule`)
Weight: An estimate of a quantity that is hard to measure (`hard-to-measure`)
Data-native sentence: Estimate the population classifier signal sensitivity and dispersion, expected unseen anomaly signatures under the planned volume expansion, and rare dual-channel simultaneous breach exposure defined in the governing standard.
People: Tobias Hoekstra, Finn Coolen, Benthe Gellemeyer, Emily Timmerman, Femke Reijers, Phileine Verbeek (`guard.py names --geo NL --seed 4160`)

## Deep reasoning

Task type: regression-classification-model-diagnostics (`general-statistics-data-science`)
Domain test: Every deciding step turns on a peer-reviewed mathematical-statistics estimator theorem (Sur-Candes / Salehi logistic AMP debiasing, Orlitsky-Suresh-Wu SGT / Kiefer-Wolfowitz Poisson-mixture NPMLE, Ledford-Tawn sub-asymptotic tail dependence); replacing statistical estimation nouns with non-statistical nouns destroys all three mechanisms.
Swap: Swapping Stichting Rijnwaard Statistiek's statistical monitoring quantities to retail or logistics inventory counts breaks proportional logistic phase-transition debiasing, discrete frequency-of-frequencies horizon discovery, and copula residual tail dependence.
One-fact test: Naming any one stump leaves the other two hard steps and the full monitoring rule wrong, and the coded one-step shortcut on the named step (Hybrid unpenalized-X1 Ridge, Chao-2009, or BIC-winning GMM(3)) keeps 0% of its step.

## Data provenance

Source: Pure generative statistical process simulation in `task4/generator/pack.py` (fixed seeds 41604, 41622, 41611)
Behaves like the real thing: Each archive is generated by simulating the underlying statistical process (orthogonal high-dimensional binary outcomes, 3-tier discrete signature stream, asymptotically independent bivariate stress copula with shifted Gamma margins) plus authentic operational ETL traces (afternoon batch re-extractions, legacy prefix migration crosswalk, shadow replay harness, 2025-to-2026 unit cutover).
Genuine patterns: (1) High-dimensional logistic MLE inflation vs L2 shrinkage and non-collapsibility across 544 features; (2) 3-tier Zipf/medium/ultra-rare discrete frequency-of-frequencies saturation across 30,000 events; (3) Moderate bulk rank correlation (Spearman 0.46) decoupled from asymptotically independent upper-tail decay chi(u) -> 0 with eta ~ 0.80 across 60,000 windows; (4) Realistic marginal Gamma skew in both clearing stress channels.
Problems by process: Afternoon re-extraction duplicate batch (`extracted_utc` precedence), unlabelled provisional holdout records (`PROVISIONAL_BENCH`), pre-v4 legacy signature prefix migration (`signature_crosswalk_2026.tsv`), shadow replay harness tagging (`REPLAY_SHADOW`), and 2026-01-01 SQLite unit scale cutover (x100 bp to native).
Breadth: 3,200 labelled cohort records across 544 predictors; 30,000 settled signature events spanning 16,820 distinct observed signatures; 60,000 dual-channel clearing stress windows; 12 usable files across 7 formats.

## Template check

Chain signature: assembly-reconciliation -> modeling -> validation -> forecasting -> uncertainty -> synthesis
Question form: what (opening_move: question-first, second-sentence opener: estimate, deliverables: json+xlsx)
Nearest build: `template_check.py` PASS (0 BLOCK, 0 WARN; nearest structural match 2/6 axes); `guard.py` PASS (0 BLOCK, 0 WARN, nearest driver 0.09); `skeleton.py` PASS (severity none, 0 overlapping lessons/moves).

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C4: `MRS-2027` §2 explicitly pins settled labelled cohort (3,200), settled production signature events (30,000), and paired clearing windows (60,000); unlabelled and shadow rows excluded. |
| 2. Unit of account | C4: Per-predictor standardized log-odds / full-model SD (Step 1), distinct signature codes (Step 2), and simultaneous dual-breach windows per million (Step 3). |
| 3. Attribution window | C1: Historical archives close cleanly on 2026-12-31 23:59 UTC; forward rollout starts 2027-01-01 with zero boundary straddlers. |
| 4. As-of dating | C4: Filed as-of date 2026-12-31 in `MRS-2027` §1 and `metadata.json`; all pack timestamps <= 2026-12-31. |
| 5. Version basis | C4: `Ratified_Dec2026` tab supersedes `Provisional_Q2_2026`; latest `extracted_utc` supersedes earlier cohort extractions. |
| 6. Denominator | C4: `MRS-2027` §3.3 pins M_2027 = 1,000,000 planned 2027 clearing windows; §3.2 pins exact t=2.0 (60,000) and t=3.0 (90,000) forward event volumes. |
| 7. Weighting | C1: Equal observation weight across settled cohort rows, signature events, and clearing windows per `MRS-2027` §3. |
| 8. Window length | C4: Full settled archives (all 3,200 cohort rows, all 30,000 events, all 60,000 windows); subsampling in Step 1 converges (C1). |
| 9. Boundary inclusivity | C1/C4: `MRS-2027` §4.1 specifies `>=` to step up a band; golden values sit comfortably inside every band. |
| 10. Rounding path | C4: `MRS-2027` §4.2 mandates unrounded intermediate quantities into Gate_Cls and Dial_Sys; display rounding applied only at final reporting. |
| 11. Tie-break | C4: Inclusive lower bound `[L1, L2)` assigns exact boundary hits to the higher protection band; no golden value sits near a cutoff. |
| 12. Maturity and censoring | C1: All settled historical observations are fully resolved at 2026-12-31; provisional unlabelled rows explicitly excluded. |
| 13. Order of operations | C4: `MRS-2027` §2-§4 specifies unit conformation before empirical ranking, deduplication before AMP fitting, and unrounded component assembly into Dial_Sys. |
| 14. Row order | C1: All three estimators (AMP, frequency-of-frequencies NPMLE/SGT, rank-based Ledford-Tawn) are permutation-invariant; asserted in `checks.py`. |
| 15. Duplicate resolution | C4: `MRS-2027` §2.1 and `rase4_deployment_notes_2026.txt` specify latest `extracted_utc` per `eval_id` in cohort CSV; signature log and stress DB have unique event/window IDs. |
| 16. Identity normalisation | C4: `signature_crosswalk_2026.tsv` deterministically maps 1,405 pre-cutover legacy prefixes to canonical 8-char codes; `feature_registry_2026.json` maps `VEL_SIG_01`. |
| 17. Netting against gross | C4: Each gate evaluates strictly positive population risk quantities; no cross-gate netting permitted under `MRS-2027` §4. |
| 18. Dimensional units | C4: `stress_2025_v1` basis-point hundredths converted to native units (`/100.0`) before ranking; `I_sys` dimensionless formula specified explicitly in `MRS-2027` §4.2. |
| 19. Code and status semantics | C4: `PROVISIONAL_BENCH` (null label) and `REPLAY_SHADOW` (harness replay) explicitly excluded per `MRS-2027` §2 and `rase4_deployment_notes_2026.txt`. |
| 20. Integerisation | C1: Unseen discovery counts reported to nearest integer in JSON/tables, bands span > 1,500 integers; dials are discrete bands with clear margins. |
| 21. Clause scope | C4: `MRS-2027` applies exclusively to 2027 RASE-4 national rollout; 2025 retrospective review explicitly scoped as non-binding historical context. |
| 22. Forward window contents | C4: `MRS-2027` §3.2-§3.3 and `governance_correspondence_dec2026.txt` fix forward volumes (t=2.0, t=3.0) and M_2027 = 1,000,000 windows. |

## Literal reader

Executing `prompt.txt` alongside `MRS-2027_monitoring_rule_standard.pdf`, `monitoring_dial_schedule_2027.xlsx` (`Ratified_Dec2026`), `feature_registry_2026.json`, `signature_crosswalk_2026.tsv`, `rase4_deployment_notes_2026.txt`, and `governance_correspondence_dec2026.txt` word for word produces: (1) 3,200 settled cohort rows -> beta_1 = 0.943, gamma = 2.112 -> Gate_Cls = 1.99 -> Band-2; (2) 30,000 settled signature events -> U(2.0) = 20,776, U(3.0) = 30,256 -> Gate_Nov = 30,256 -> Band-2; (3) 60,000 unit-conformed dual-channel windows -> eta = 0.799, E_dual = 15.61/M -> Gate_Tail = 15.61 -> Band-2; (4) non-additive Dial_Sys = 6.73 -> Dial-B. Every literal reading lands cleanly on the golden call; no unpinned fork remains.

## Prompt contract

Keep in any voice rewrite: the decision question (2027 monitoring rule profile and systemic escalation dial for RASE-4 at Stichting Rijnwaard Statistiek), the three underlying forecast families (classifier signal sensitivity and dispersion, expected unseen anomaly signatures under planned volume expansion, rare dual-channel simultaneous breach exposure under the governing standard), and both deliverable types (JSON configuration file and Excel calibration workbook). Never add: any method or estimator name, any hint or warning, any rounding instruction, any attached file name, any persona/role/meeting, any data count, or any ampersand/non-ASCII symbol.

## Frontier check

Precedents: Checked `precedents.json` through `R237` (including Arch 15 reflexes `R235`-`R237`) and `skeleton.py closed` (`OS-01`..`OS-55`); zero overlap across all three mechanisms.
Shallow path checks: 5-fold CV logistic regression, rarefaction Heaps power law (`R^2=0.9993`), 50/50 split Chao-2009, full-sample AIC-winning Student-t copula, and BIC-winning GMM(3) all earn 10/100.
Assumption made false: (1) That 5-fold CV calibration slope ~ 1.0 certifies unbiased structural slopes and signal norm in proportional high-dimensional logit; (2) That R^2=0.9993 rarefaction fit or t=1 backtest certifies t=3 unseen discovery; (3) That +7,868 log-likelihood copula AIC dominance certifies asymptotic dependence chi > 0 at p=0.0002.
Forcing: Every golden variant across all 12 full-chain specs holds Band-2 / Band-2 / Band-2 and Dial-B with > 3x family spread margin on every open gate; every shortcut crosses a band boundary in the opposite or lower direction.
Noun swap: Fails swap test (pure mathematical-statistics estimation theorems).
Run routes: All 6 routes (`reflex`, `rigorous`, `calibrated`, `cutoff`, `generous`, `hedge`) plus 2 sub-variants coded in `core.py`; every one misses the call and earns 10/100.
Validation handles: AMP penalty-sweep invariance (`l2=0..180`), multi-order frequency-spectrum residuals + 50/50 split check, and empirical `chi(u)` decay (`0.396 -> 0.177`).
Forward window: 2027 RASE-4 national rollout (t=2.0x and t=3.0x screening volume, M=1,000,000 clearing windows).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| High-dim logistic AMP phase debiasing | 5-fold CV Ridge with cal_slope ~ 1.0 or unpenalized MLE estimates structural beta_1 and gamma (`N05`, `N04`) | Penalty-sweep norm drift across L2 in [0, 180] and subsample kappa invariance inside `benchmark_cohort_2026.csv` | none | yes |
| Multi-horizon Smoothed Good-Toulmin / KW NPMLE | R^2=0.9993 Heaps law or backtest-passing Chao-2009 projects t=3.0 unseen discovery (`N01`, `N02`) | Higher-order frequency spectrum phi_1..phi_18 and 50/50 split residual inside `signature_event_log_2026.csv` | none | yes |
| Ledford-Tawn sub-asymptotic tail dependence | Full-sample AIC-winning Student-t copula (or Gaussian / BIC GMM) projects p=0.0002 joint breaches (`N05`, `N02`) | Monotone empirical chi(u) decay from 0.396 (u=0.90) to 0.177 (u=0.995) vs flat Frechet-Hill eta inside `dual_channel_stress_telemetry.sqlite` | none | yes |
| KSS bipartite leave-out variance | Plug-in AKM OLS / REML variance decomposition | Existing slug collision in `skeleton_vocab.json` | uniqueness | no |
| Nonparametric 3-view BJR mixture (K=3) | GaussianMixture(K=3) on non-Gaussian 3-view data | Small s_3=0.010 variance and ~8% GMM proximity on class 2 | margin | no |

## Stump factorial

Reflex route: RidgeCV (L2=140) + Chao-2009 + Gaussian copula -> Band-1 / Band-1 / Band-1, Dial-A (I_sys=2.25), earns 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | 5-fold CV Ridge (L2=140) (`N05`) | Penalty-sweep AMP invariance | moves call: Gate_Cls=0.98 (Band-1), Dial_Sys=4.10 (Dial-A), 60 pts | still wrong: Gate_Cls=1.99, rest Band-1, Dial-A, 35 pts | no (Hybrid unp-X1 Ridge gives beta_1=0.848, gamma=1.721, Band-1, 0% of Step 1) |
| S2 | stump | Chao-2009 / Heaps R^2=0.9993 (`N01`) | Multi-order phi_k spectrum + 50/50 split | moves call: Gate_Nov=22,588 (Band-1) or 35,106 (Band-3), 60 pts | still wrong: Gate_Nov=30,256, rest Band-1, Dial-A, 35 pts | no (Chao-2009 gives 17,597 / 22,588, Band-1, 0% of Step 2) |
| S3 | stump | Gaussian / AIC Student-t copula (`N02`) | Decaying empirical chi(u) + flat Hill eta | moves call: Gate_Tail=4.80 (Band-1) or 85.00 (Band-3), 60 pts | still wrong: Gate_Tail=15.61, rest Band-1, Dial-A, 35 pts | no (BIC-winning GMM(3) gives E_dual=4.35, Band-1, 0% of Step 3) |

## Open members

Direct route: Unpenalized MLE (Gate_Cls=4.23, Band-3) + Linear Good-Turing (Gate_Nov=37,254, Band-3) + Gaussian copula (Gate_Tail=4.80, Band-1) -> Dial_Sys=8.66 (Dial-C).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Gate_Cls | 0.441 below / 0.759 above | 0.0581 | 0.980 (Band-1) | 4.234 (Band-3) | S1 |
| Gate_Nov | 6,256 below / 1,744 above | 2,244 | 22,588 (Band-1) | 37,254 (Band-3) | S2 |
| Gate_Tail | 6.11 below / 5.39 above | 3.28 | 4.80 (Band-1) | 4.80 (Band-1) | S3 |
| Dial_Sys | 1.63 below / 1.22 above | 0.849 | 2.25 (Dial-A) | 8.66 (Dial-C) | forced (S1, S2, S3) |

## Leak review

All 10 mechanical REVIEW lines in `leak_check_report.md` (0 LEAK) are verified harmless by both the Pass 2 isolated `leak-reader` and main-thread audit:
- Sweep 1 (`governance_correspondence_dec2026.txt`, `rase4_deployment_notes_2026.txt`): Authentic institutional email thread and engineering release changelog (`v4.1.0..v4.3.2`) mixing unrelated platform operations with archive cutovers; neither describes data schemas for an analyst.
- Sweep 3 (`governance_correspondence_dec2026.txt`): Organisation name `Stichting Rijnwaard Statistiek` appears in standard email sign-off beside governance volume confirmation (`1,000,000` windows), with zero answer labels or calibrated figures.
- Sweep 4 (`MRS-2027_monitoring_rule_standard.pdf`, `rase4_deployment_notes_2026.txt`, `rase4_retrospective_review_2025.pdf`): Flagged words are generic domain/problem nouns (`logistic`, `signature`, `stress`, `empirical`, `cohort`, `spread`, `telemetry`, `statistical`); zero estimation methods, theorems, or diagnostic moves are named.
- Sweep 6 (`MRS-2027_monitoring_rule_standard.pdf`): Section 4.1 policy table lists symmetric L1/L2 threshold cutoffs across all bands and dials without scoring or ranking candidates on 2027 data.
- Sweep 9 (`monitoring_dial_schedule_2027.xlsx`): Single post-2026 date is `rollout_effective_date = 2027-01-01`, the prospective 2027 rollout activation date.
- Sweep 12 (`MRS-2027_monitoring_rule_standard.pdf`, `rase4_deployment_notes_2026.txt`): Citing verbatim governance/changelog fields (`VEL_SIG_01`, `eval_id`, `extracted_utc`, `label_y`, `scoring_status`, `stream_mode`) is standard institutional scope specification and release engineering traceability, not an analyst guide.
