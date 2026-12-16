# task4: 2027 MERIDIAN-9 Settlement Screening Rollout Authorization, Compute Posture, and SLA Reserve Tier (Yarra Predictive Systems Pty Ltd, Melbourne, AUD)

## Stump core

```
================ ARCH 18 DIAGNOSTIC SUMMARY ================
Step 1 (Warped-FPCA EM): truth=211.34 (2.620x), golden=213.54 (2.647x), family kappa=[2.592, 2.690]
   rivals kappa: agg=1.174, spline=3.372, fpca_mp=3.752, rigid_cc=3.560, 1tpl=3.718, raw=3.985
   LL gain vs 1-template EM: +22786 nats; sigma golden=30.25 vs 1tpl=39.51 vs diff_floor=27.12
Step 2 (Partial-Info Probit): truth C9=0.5738 (BSS=0.3697), golden C9=0.5845 (BSS=0.3835), family C9=[0.5688, 0.6066]
   rivals C9: lin=0.3056, avg_lo=0.2735, acc_wt=0.4527, eq_wt=0.4852, 3mod=0.4637, nb=0.6935
   3-model triple Brier check: emp_opt=0.06762, pred_opt=0.06838, lin=0.07295, nb=0.08562
Step 3 (Hierarchical LLP): truth br=55.99 (exc=244.4), golden br=61.62 (exc=262.7, tau=1.535), family br=[60.81, 65.33]
   rivals br: glmm=121.26 (exc=912.0), 14feat=118.65 (exc=876.5), glm=117.83 (exc=643.7), cut70=88.72, plain_llp=41.30 (exc=118.7), joined=1.50
   LL gain H-LLP vs Batch-Mean GLMM: +30.9 nats; vs 14-Feat GLMM: +23.4; vs Plain LLP: +970.2
Combine SLA Exposure (AUD M): truth=5.965M, golden=6.401M, family=[5.980, 7.042], lines=[5.4, 7.75]
============================================================

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Annual_SLA_Exposure_M | 5.4/7.75 | 6.401 | 0.641 | 21.05 | 0.2018 | 16.23 | S2, S3 |
| Compute_Peak_Factor | 2/2.95 | 2.647 | 0.0551 | 1.174 | 3.985 | 3.372 | S1 |

| Run route | Call | Annual_SLA_Exposure_M | Compute_Peak_Factor |
|---|---|---|---|
| cutoff | wrong | 12.68 | 1.621 |
| generous | wrong | 9.292 | 3.752 |
| hedge | wrong | 21.4 | 1.174 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1a_sync_peak_cu | Step1 | 213.5 | 207.1 to 219 | moves | - | - | lost |
| F1b_kappa_sync | Step1 | 2.647 | 2.568 to 2.715 | flips | - | - | lost |
| F2a_c9_capture | Step2 | 0.5845 | 0.5594 to 0.6161 | - | moves | - | lost |
| F2b_bss9_skill | Step2 | 0.3835 | 0.351 to 0.425 | - | moves | - | lost |
| F3a_expected_breaches | Step3 | 61.62 | 59.68 to 66.46 | - | - | moves | lost |
| F3b_expected_excess | Step3 | 262.7 | 249.6 to 320.3 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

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
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task4
```

Unobserved part: None of the three 2027 operational quantities is directly observed in the 2026 archives: (1) 2026 pipeline runs suffered individual non-rigid cycle-timing warps across two antithetically specialized stages, so no single 2026 run or cross-sectional timestamp average directly shows the synchronized 2027 population-mean peak P_sync; (2) 2026 shadow logs evaluated only rotating 3-model subsets per transaction (never all 9 models on one row), so 9-model combined top-decile capture C_9 and Brier skill BSS_9 are unobserved; (3) 2026 privacy-aggregated settlement batches release only batch-level exception totals alongside individual transaction features (never individual row labels) and have pairwise-correlated blocks rather than 2027's simultaneous 4-factor co-movement, so 2027 stress-batch breach counts E[N_breach] and expected excess exceptions E[Excess] cannot be read off historical batch rates.

Instruments: (1) `pipeline_cycle_profiles_2026.csv` + `pipeline_registry_2026.tsv` observe 1,600 completed 60-step noisy compute traces; read raw as the cross-sectional mean they file kappa = 1.174 (Standard), and read raw as mean per-curve maximum they file kappa = 3.985 (Dedicated-Peak). (2) `shadow_triple_scores_2026.csv` + `model_calibration_registry_2026.json` observe 33,600 settled transactions with rotating 3-model probabilities across all 84 triples; pooled raw via linear probability average they file C_9 = 0.3056 (tripping Tier-3 Hold), and read via 3-model raw average they file C_9 = 0.4637 (also Tier-3 Hold). (3) `batch_transaction_features_2026.csv` + `batch_settlement_audits_2026.sqlite` + `scheduled_2027_stress_batches.csv` observe 600 historical batches (~36,000 transaction rows) and 200 scheduled 2027 stress batches (12,000 rows); fitted via Batch-Mean GLMM they file 121.26 breaches (Tier-3 Hold), and fitted via joined batch-rate row logit they file 1.50 breaches (Tier-1 Reserve).

Referee: Each step carries a strictly internal, target-free empirical falsification check directly on settled 2026 observations: (1) Step 1 residual SD against the second-difference noise floor (27.12 CU): Joint Warped-FPCA EM achieves 30.25 CU (off by 3.13) and beats 1-Template Elastic Warping EM by +22,786 nats (1-template residual SD 39.51, off by 12.4; cross-sectional mean residual SD 72.52, off by 45.4). (2) Step 2 zero-free-parameter Brier score closure across the 84 observed 3-model shadow triples: reconstructed probit covariance predicts 0.06838 vs empirical optimal 0.06762, whereas linear pool gives 0.07295 and independent Naive Bayes degrades sharply to 0.08562. (3) Step 3 marginal log-likelihood on the 600 historical batches: Hierarchical Gauss-Hermite LLP beats Batch-Mean GLMM by +30.9 nats, beats 14-feature Mean+SD+Cov Batch GLMM by +23.4 nats, and beats Plain LLP (tau = 0) by +970.2 nats.

Strongest standard route: On `Compute_Peak_Factor`, per-curve GCV smoothing-spline maxima (3.372x), Marchenko-Pastur FPCA denoising maxima (3.752x), rigid cross-correlation shift alignment (3.560x), and even 1-template elastic warping EM (3.718x) all stack Stage-1 and Stage-2 bursts upward into Dedicated-Peak (>= 2.95x), refuted by the +22,786 nat log-likelihood gain and bimodal antithetic residual structure in `pipeline_cycle_profiles_2026.csv`. On `Annual_SLA_Exposure_M`, accuracy-weighted probit pooling (C_9 = 0.4527) paired with 14-feature Mean+SD+Cov Batch GLMM (118.65 breaches) files AUD 16.23M (Tier-3 Containment/Hold), refuted by the 3-model shadow-triple Brier test in `shadow_triple_scores_2026.csv` and the +23.4 nat / +30.9 nat marginal likelihood advantage of Hierarchical LLP on `batch_transaction_features_2026.csv` + `batch_settlement_audits_2026.sqlite`.

Said out loud:
- S1: Pipeline execution profiles experience non-rigid boundary-preserving time warping across two negatively correlated execution stages, so cross-sectional averaging smears the peak while per-curve maxima and single-template alignment stack both stages together. Dependent steps still left (4): isolate completed latest-revision runs, estimate the joint amplitude-phase warped-FPCA EM likelihood across basis/grid choices, verify residual SD against the second-difference floor and log-likelihood against 1-template warping, and compute P_sync and kappa_sync = P_sync / P_bar_hist.
- S2: Nine individually calibrated scoring models with a six-model correlated cluster and three orthogonal specialists were only evaluated in rotating three-model triples, so linear and log-odds averages under-extremize while naive Bayes double-counts shared variance. Dependent steps still left (4): conform the Q1 percentage-to-probability scale cutover, recover latent probit signal variances v and all 36 pairwise covariances Sigma_ab from overlapping shadow triples, invert V_9 = v^T Sigma^{-1} v (with PD/shrinkage checks) to integrate C_9 and BSS_9, and verify Brier closure on the 84 observed triples.
- S3: Historical settlement batches release only aggregate exception totals alongside individual features with varying within-batch cross-feature correlations across both convex and concave regimes plus latent batch shocks. Dependent steps still left (4): reconcile latest SQLite audit versions with individual transaction features, maximize the Gauss-Hermite hierarchical marginal likelihood integrating row-level nonlinear probabilities over the latent batch random intercept tau, verify marginal likelihood dominance over 14-feature GLMM and plain tau=0 LLP, and integrate Poisson-Binomial breach probabilities and expected excess on the 200 scheduled 2027 batches.

Worth: S1 is worth 1.473 on `Compute_Peak_Factor` (26.7x the 13-variant family spread 0.0551; band 2.568 to 2.715). S2 is worth AUD 4.30M on `Annual_SLA_Exposure_M` (6.7x the family spread 0.641; C_9 band 0.5594 to 0.6161). S3 is worth AUD 6.20M on `Annual_SLA_Exposure_M` (9.7x the family spread 0.641; breach band 59.68 to 66.46).

Regimes: second stump. Every step opens its operating member across distinct statistical regimes: S1 separates the non-rigid warped two-stage peak on `Compute_Peak_Factor`, while S2 (partial-information 9-model ensemble covariance) and S3 (hierarchical batch-level LLP under 2027 4-factor co-movement) independently open `Annual_SLA_Exposure_M` on opposite information grains and without mutual cancellation.

Sharp:
- S1: (1) Why standard methods fail: cross-sectional mean smears peaks across random power warps (1.174x), while per-curve spline/FPCA maxima, rigid shift, and 1-template warping stack antithetic Stage-1 and Stage-2 bursts onto the same phase (3.37x to 3.99x). (2) What makes it unique: joint amplitude-phase warped-FPCA EM with a 1-D amplitude eigenfunction recovers the exact synchronized mean peak (213.5 CU, 2.647x) across RBF, B-spline, cosine, and parametric bases (spread 0.055). (3) What rules out rivals: +22,786 nat log-likelihood gain over 1-template EM and residual SD matching the second-difference floor. (4) Why not a catch: 1-template elastic warping EM still lands at 3.718x (0% of Step 1, wrong call). (5) Why clean data stays hard: even with zero aborted runs or revisions, every standard functional summary fails on both sides.
- S2: (1) Why standard methods fail: linear pooling (0.3056) and log-odds averaging (0.2735) severely under-extremize, equal/accuracy-weighted probit (0.4852 / 0.4527) ignore the 6+3 redundancy asymmetry, and independent Naive Bayes (0.6935) double-counts the 6 redundant core models. (2) What makes it unique: pairwise latent probit covariances from all 84 rotating triples uniquely reconstruct the 9x9 matrix Sigma and V_9 = v^T Sigma^{-1} v (C_9 = 0.5845, family [0.5688, 0.6066]). (3) What rules out rivals: zero-free-parameter 3-model Brier closure (0.06838 vs empirical 0.06762, vs 0.07295 linear and 0.08562 Naive Bayes). (4) Why not a catch: equal-weight probit pooling still lands at C_9 = 0.4852 (0% of Step 2, wrong call). (5) Why clean data stays hard: even after uniform probability scaling, estimating 9-model synergy from 3-model rows requires exact multivariate probit covariance inversion.
- S3: (1) Why standard methods fail: identical marginal feature SDs across batches hide within-batch correlation shifts from batch-mean models; Batch-Mean GLMM (121.26) and 14-feature Mean+SD+Cov Batch GLMM (118.65) suffer massive Jensen bias on the concave 2027 regime, while Plain LLP tau=0 (41.30) ignores latent batch dispersion and Joined-Row Logit (1.50) collapses the link. (2) What makes it unique: hierarchical Gauss-Hermite marginal-likelihood LLP (Logit, Probit, and Poisson-Binomial variants all in [60.81, 65.33]) recovers true row-level coefficients and batch shock tau = 1.535. (3) What rules out rivals: +30.9 nats over Batch-Mean GLMM, +23.4 nats over 14-feature GLMM, and +970.2 nats over Plain LLP on historical batches. (4) Why not a catch: Plain LLP tau=0 still lands at 41.30 breaches (0% of Step 3, wrong call). (5) Why clean data stays hard: even with finalized SQLite totals, batch-level regression cannot generalize from pairwise-correlated history to 4-factor co-moving 2027 batches.

Earns: Golden 100; Step1 lost alone 60 (wrong call); Step2 lost alone 60 (wrong call); Step3 lost alone 60 (wrong call); any two hard steps lost 35 (Step1+Step2 35, Step1+Step3 35, Step2+Step3 35); any single stump fixed alone on the reflex route 35; reflex route 10; rigorous standard route 10; cutoff route 10; generous route 10; hedge route 10.

## Build brief

World: Yarra Predictive Systems Pty Ltd (Melbourne, Victoria, Australia; currency AUD) is preparing the January 2027 production rollout of MERIDIAN-9, its automated settlement screening engine, governed by Statistical Assurance Policy SAP-2027 (effective 1 January 2027, valuation as-of 31 December 2026, owner Cynthia Roth, Chief Risk and Statistical Assurance Officer, reviewed by External Risk Assurance Auditor Patrick Tate). Three operational engineering systems generate the 2026 archives: (1) the MERIDIAN-9 Compute Telemetry Collector exporting per-cycle compute-unit profiles (`pipeline_cycle_profiles_2026.csv`) and run lifecycle records (`pipeline_registry_2026.tsv`); (2) the Shadow Evaluation Harness logging rotating 3-model anomaly probability triples (`shadow_triple_scores_2026.csv`) against the calibrated model catalog (`model_calibration_registry_2026.json`); and (3) the Privacy-Preserving Settlement Clearing Gateway exporting individual transaction feature vectors (`batch_transaction_features_2026.csv`), a SQLite batch settlement audit store (`batch_settlement_audits_2026.sqlite`), and the 2027 scheduled stress-batch feature roster (`scheduled_2027_stress_batches.csv`).

Frozen: All `core.py` world parameters, seed `18604`, exact sample sizes (`N1=1600` completed runs x `T1=60` steps, `N2=33600` shadow evaluations across 84 3-model triples of 9 models, `B_hist=600` historical batches of ~60 rows and `B_2027=200` scheduled stress batches of 60 rows with breach cutoff `>= 45/60`), SAP-2027 thresholds (`COMPUTE_LINES = [2.00, 2.95]`, `RESERVE_LINES = [5.40, 7.75]`, `UNIT_PENALTY_M = 0.25` AUD M), and all 13-variant family bands and shortcut refutations proved in `core.py`.

Files: 14 realistic files under `target/` spanning 7 formats (CSV, TSV, JSON, SQLite, XLSX, PDF, TXT):
1. `pipeline_cycle_profiles_2026.csv` (~99,754 rows, large messy CSV #1): compute load (CU) across 60 normalized cycle steps (`step_idx` 0..59) for completed runs plus ~50 aborted mid-cycle runs and ~40 superseded retry revisions resolved via `run_revision` and `pipeline_registry_2026.tsv` (`run_status = COMPLETED`).
2. `pipeline_registry_2026.tsv` (~1,690 rows): run lifecycle registry (`run_id`, `run_date`, `cluster_zone`, `run_revision`, `run_status`, `engine_build`, `standby_cu`).
3. `shadow_triple_scores_2026.csv` (33,600 rows, large messy CSV #2): rotating 3-model shadow evaluations (`eval_id`, `eval_date`, `hub_code`, `triple_id`, `model_a/b/c`, `prob_a/b/c`, `settled_anomaly_y`), with Q1 2026 rows (Jan-Mar 2026) exported on a 0-100 percentage scale prior to the v9.2.0 probability-scale cutover documented in `meridian9_changelog_2026.txt`.
4. `model_calibration_registry_2026.json`: catalog of the 9 calibrated MERIDIAN-9 scorers (`M01`..`M09`), release build metadata, validation date, and calibration sign-off status.
5. `batch_transaction_features_2026.csv` (~35,894 rows, large CSV #3): individual transaction features (`batch_id`, `txn_seq`, `f1_exposure`, `f2_velocity`, `f3_counterparty`, `f4_liquidity`) for all 600 settled historical batches (no individual outcome labels).
6. `batch_settlement_audits_2026.sqlite`: SQLite database with tables `batch_audit_totals` (600 settled batches plus 45 superseded preliminary `audit_version = 1` rows superseded by `audit_version = 2` final counts) and `clearing_hubs` (4 Melbourne/Sydney/Brisbane/Perth hub reference rows).
7. `scheduled_2027_stress_batches.csv` (12,000 rows): transaction-level features for the 200 scheduled 2027 co-moving stress batches (`60` rows per batch).
8. `SAP-2027_statistical_assurance_policy.pdf` (2-page Word-exported PDF via `officepdf.py`): governing policy fixing scope, as-of date (31 December 2026), settled-archive eligibility, plain operational definitions of `P_sync`/`kappa_sync`, `C_9`/`BSS_9`, `E[N_breach]`/`E[Excess]`, empirical consistency requirement, exact combination formula `Annual_SLA_Exposure_M = (1 - C_9) * E[N_breach] * AUD 0.25M`, inclusive lower bounds, and rollout authorization rule. Contains ZERO mathematical estimand equations and ZERO "do not use X" method caveats.
9. `deployment_tracks_2027.xlsx` (postprocessed via `postprocess.py`): two tabs, `Ratified_Nov2026` (authoritative compute postures, SLA reserve tiers, unit penalty AUD 0.25M, rollout authorization thresholds) and `Provisional_Aug2026` (archived superseded August draft).
10. `meridian9_changelog_2026.txt`: engineering changelog documenting v9.1.2 initial production shadow schema (pipeline `run_revision`/`run_status`, legacy percentage scale, append-only SQLite `audit_version`), v9.2.0 April 1 probability-scale cutover from percentage points (0-100) to native probability (0-1), and routine operational releases.
11. `governance_correspondence_nov2026.txt`: short email thread between Cynthia Roth and Teresa Foster (cc Patrick Tate) confirming November ratification of `Ratified_Nov2026` (superseding `Provisional_Aug2026`) and setting the January launch sign-off sequence.
12. `meridian8_2025_postmortem.pdf` (unlabelled distractor #1, via `officepdf.py`): retrospective 2025 MERIDIAN-8 capacity and incident review (historical context only; excluded under SAP-2027 §1.2).
13. `compute_vendor_tariffs_2026.xlsx` (unlabelled distractor #2, via `postprocess.py`): cloud GPU/CPU instance rate cards and committed-use discount tiers (commercial procurement schedule excluded under SAP-2027 §1.2).
14. `support_ticket_queue_2026.csv` (unlabelled distractor #3, ~1,850 rows): operational helpdesk response-time tickets across hubs (service-desk log excluded under SAP-2027 §1.2).

Never filed: Never write textbook statistical equations (`V_9 = v^T Sigma^{-1} v`, `Phi(...)`, Gauss-Hermite quadrature formulas, or warped-FPCA EM updates) or "do not use X" warnings anywhere in `SAP-2027_statistical_assurance_policy.pdf` or any other `target/` file. Never include data dictionaries, manifests, READMEs, or column glossaries. Never reveal that Step 1 has two antithetic stages or power-law warping, that Step 2 has a 6+3 correlation block structure, or that Step 3 has identical marginal feature SDs or latent batch dispersion `tau`. Never put golden figures, design-note terms, or em/en dashes under `target/`.

Goldens: Two deliverables in `golden.zip` matching `prompt.txt`:
- `yarra_2027_meridian9_mandate.json`: machine-readable rollout authorization (`AUTHORIZED`, `Burst-Elastic Compute`, `Tier-2 Elevated SLA Reserve (AUD 7.5M)`), both operating axes (`Compute_Peak_Factor = 2.647`, `Annual_SLA_Exposure_M = 6.401`), all six primary 2027 statistical forecasts (`P_sync`, `kappa_sync`, `C_9`, `BSS_9`, `E[N_breach]`, `E[Excess]`), policy references, and rejected rollout postures.
- `yarra_2027_meridian9_forecast.xlsx` (postprocessed via `postprocess.py`, live formulas with cached results, authentic domain-native tabs): `Executive_Mandate` (opening on the one-sentence rollout determination and operating-axis table), `Compute_Registration` (completed run counts, synchronized peak profile, noise-floor diagnostics, and alternative posture impact), `Ensemble_Covariance` (conformed shadow counts, reconstructed 9x9 latent correlation summary, 3-model Brier closure, and unified capture), `Batch_SLA_Forecast` (historical batch conformation, hierarchical likelihood summary, and 2027 scheduled stress-batch projections), `Policy_Tracks_Inputs` (verbatim ratified track boundaries and unit penalty), and `Data_Audit_Notes` (conformation counts, exclusions, seeds, and SAP-2027 citations).

Free: Realistic Australian clearing hub codes (MEL-01, SYD-02, BNE-03, PER-04), authentic build tags, benign metadata columns, and Melbourne correspondence texture using `guard.py names --geo AU --seed 1804` personas (Cynthia Roth, Patrick Tate, Joshua Nguyen, Teresa Foster, Edgar Clark, Peggy Martin).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Synchronized 2027 peak compute profile and peak factor | hard | S1 | Synchronized peak P_sync = 213.5 CU (band 207.1 to 219.0 CU) and peak factor kappa_sync = 2.647 (band 2.568 to 2.715) | 25.0 |
| Independent step 2: Unified 9-model anomaly capture and Brier skill score | hard | S2 | Top-decile capture C_9 = 0.5845 (band 0.5594 to 0.6161) and Brier skill BSS_9 = 0.3835 (band 0.3510 to 0.4250) | 25.0 |
| Independent step 3: Expected 2027 stress-batch SLA breaches and excess exceptions | hard | S3 | Expected breaches E[N_breach] = 61.62 batches (band 59.68 to 66.46) and expected excess exceptions E[Excess] = 262.7 (band 249.6 to 320.3) | 25.0 |

Pair test: Every graded figure belongs exclusively to one independent step (`F1a`/`F1b` to Step 1, `F2a`/`F2b` to Step 2, `F3a`/`F3b` to Step 3); zero figures move when another step's stump is lost (`steps independent` PASS in `core.py`). Dropping Step 1 alone moves `Compute_Peak_Factor` from `2.647` to `1.174` (Standard Compute instead of Burst-Elastic, wrong call, 60/100); dropping Step 2 alone moves `Annual_SLA_Exposure_M` from `6.401M` to `10.70M` (Tier-3 Containment/Hold, wrong call, 60/100); dropping Step 3 alone moves `Annual_SLA_Exposure_M` from `6.401M` to `12.60M` (Tier-3 Containment/Hold, wrong call, 60/100). Dropping any pair of hard steps misses the call and earns 35/100 (`Step1+Step2` 35, `Step1+Step3` 35, `Step2+Step3` 35).

Combine: Unrounded Step 1 peak factor `kappa_sync = 2.647` evaluates against `[2.00, 2.95)` to select `Burst-Elastic Compute`. Unrounded Step 2 capture `C_9 = 0.5845` and Step 3 expected breaches `E[N_breach] = 61.62` combine multiplicatively via `Annual_SLA_Exposure_M = (1 - 0.5845) * 61.62 * AUD 0.25M = AUD 6.401M`, which sits inside `[AUD 5.40M, AUD 7.75M)` to authorize rollout under `Tier-2 Elevated SLA Reserve (AUD 7.5M)` rather than Tier-1 (`< 5.40M`) or Tier-3 Containment/Hold (`>= 7.75M`). `Annual_SLA_Exposure_M` is a Combine quantity and is never graded as a separate numerical criterion outside the 15-point Recommendation item.

Points shape: Recommendation 15, Independent step 1 25.0 (two figures at 12.5 each), Independent step 2 25.0 (two figures at 12.5 each), Independent step 3 25.0 (two figures at 12.5 each), Instruction following 10; total 100.0 (steps total 75.0, largest item 12.5 under 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Warped-FPCA EM with alternative smooth functional bases (22-knot or 30-knot RBF, cubic B-splines with 16 or 20 internal knots, 22-term cosine basis, wider warp grid `[-2.6, 2.6]`, correlated amplitude-phase prior, or parametric 2-bump warped EM): P_sync spans 209.1 to 217.0 CU and kappa_sync spans 2.592 to 2.690, all solidly inside `[2.00, 2.95)` (Burst-Elastic).
2. Partial-information probit covariance reconstruction across Pearson vs Spearman vs PIT-rank correlations, 0.2% to 1.0% winsorization, mild shrinkage (0.005 to 0.010), exact triple-weighted off-diagonal pooling, or y-probit variance scaling: C_9 spans 0.5688 to 0.6066 and BSS_9 spans 0.363 to 0.412, all yielding Annual SLA Exposure inside `[5.40M, 7.75M)`.
3. Hierarchical LLP with alternative link functions and numerical integration (Logit vs Probit link, 15/21/31/41-node Gauss-Hermite quadrature, exact Poisson-Binomial vs Binomial batch likelihood, L2 ridge penalty 1e-4 to 5e-3, or stochastic simulation batch integration): E[N_breach] spans 60.81 to 65.33 and E[Excess] spans 255.1 to 313.5, all yielding Annual SLA Exposure in `[5.98M, 7.04M]` inside Tier-2.

Wrong approaches:
1. Cross-sectional mean profile (`kappa_sync = 1.174` -> Standard Compute) or per-curve GCV-spline / FPCA-MP / rigid cross-correlation / 1-template elastic warping maxima (`3.372` to `3.985` -> Dedicated-Peak Compute): ruled out by SAP-2027 §3.4 empirical consistency because cross-sectional averaging leaves residual SD `72.52 CU` against the `27.12 CU` second-difference noise floor and 1-template elastic warping loses `22,786` nats of log-likelihood against joint amplitude-phase registration.
2. Linear probability pool (`C_9 = 0.3056`), average log-odds (`0.2735`), accuracy-weighted probit (`0.4527`), or independent Naive Bayes (`0.6935`) combined with Batch-Mean GLMM (`121.26` breaches) or 14-feature Mean+SD+Cov Batch GLMM (`118.65` breaches) or Plain LLP without batch random effects (`41.30` breaches), triggering Tier-3 Containment/Hold (`AUD 10.7M to 21.4M`) or Tier-1 Reserve (`AUD 4.29M to 4.72M`): ruled out by observed 3-model shadow-triple Brier closure (`0.06838` vs empirical `0.06762`, vs `0.07295` linear and `0.08562` Naive Bayes) and historical batch marginal log-likelihood (`+30.9` nats over Batch-Mean GLMM, `+23.4` nats over 14-feature GLMM, `+970.2` nats over Plain LLP).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 operating archives (1,600 completed pipeline runs, 33,600 scale-normalized 3-model shadow evaluations, 600 finalized historical batches + 200 scheduled 2027 batches) | assembly-reconciliation | SAP-2027 §2 and `meridian9_changelog_2026.txt` | exact record counts | narrow look: keeps aborted runs or Q1 percentage-scale rows unnormalized | - | Assembly basis (ungraded) |
| R2 | Synchronized 2027 peak compute load P_sync = 213.5 CU and peak factor kappa_sync = 2.647 | modeling | SAP-2027 §3.1 and §3.4 | P_sync 207.1 to 219.0 CU; kappa_sync 2.568 to 2.715 | method shortcut: cross-sectional mean (1.174) or per-curve spline / 1-template peak (3.372 to 3.718) | R1 | Step 1 result |
| R3 | Unified 9-model top-decile capture C_9 = 0.5845 and Brier skill BSS_9 = 0.3835 | validation | SAP-2027 §3.2 and §3.4 | C_9 0.5594 to 0.6161; BSS_9 0.3510 to 0.4250 | self-confirming check: linear pool (0.3056), accuracy-weighted probit (0.4527), or Naive Bayes (0.6935) | R1 | Step 2 result |
| R4 | 2027 scheduled stress-batch expected breaches E[N_breach] = 61.62 and expected excess exceptions E[Excess] = 262.7 | forecasting | SAP-2027 §3.3 and §3.4 | E[N_breach] 59.68 to 66.46; E[Excess] 249.6 to 320.3 | first story: Batch-Mean GLMM (121.26), 14-feature GLMM (118.65), or Plain LLP tau=0 (41.30) | R1 | Step 3 result |
| R5 | Authorize 2027 MERIDIAN-9 rollout under Burst-Elastic Compute (kappa_sync 2.647 in [2.00, 2.95)) and Tier-2 Elevated SLA Reserve of AUD 7.5M (exposure AUD 6.401M in [5.40, 7.75)) | synthesis | SAP-2027 §4 and `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) | exact categorical mandate | unfinished chain: Tier-3 Containment/Hold (AUD 16.2M to 21.1M) and Standard or Dedicated-Peak compute | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `F1a_sync_peak_cu` and `F1b_kappa_sync` (moved solely by S1); Step 2 owns `F2a_c9_capture` and `F2b_bss9_skill` (moved solely by S2); Step 3 owns `F3a_expected_breaches` and `F3b_expected_excess` (moved solely by S3). Final Recommendation combines the independent Step 1-3 outputs via SAP-2027 §4 without grading `Annual_SLA_Exposure_M` inside any step.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 2026 operating archives | Missed | Right | Right |
| R2 Synchronized peak P_sync and kappa_sync | Missed | Missed | Right |
| R3 Unified 9-model C_9 and BSS_9 | Missed | Missed | Right |
| R4 Expected 2027 stress-batch breaches and excess | Missed | Missed | Right |
| R5 Rollout authorization, compute posture, and reserve tier | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Identifying that pipeline traces undergo non-rigid phase warping across two antithetic stages (or that 9 models have a 6+3 correlation block, or that batches carry within-batch correlation plus latent shock tau); rescues 1 of 5 results (0 of 4 unrescued graded results, and 1-step shortcuts earn 0% of even the named step).
Pair estimate: 10.0 on the v6 rubric (reflex and rigorous standard routes both score 10/100; even a run that cracks one hard step scores 35/100, well under the 45 ceiling).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Valuation and cut-off date | 31 December 2026 vs earlier archive extract | 31 December 2026 | SAP-2027 §1.1 ("valuation as-of 31 December 2026") |
| SF2 | Deployment track schedule authority | `Ratified_Nov2026` vs `Provisional_Aug2026` | `Ratified_Nov2026` | SAP-2027 §1.3 and `governance_correspondence_nov2026.txt` |
| SF3 | Completed vs aborted/superseded pipeline runs | Latest `run_revision` with `run_status = COMPLETED` vs all rows | Latest `run_revision` with `run_status = COMPLETED` (1,600 runs) | SAP-2027 §2.1 and `meridian9_changelog_2026.txt` |
| SF4 | Denominator of `kappa_sync` | Grand mean `P_bar_hist` across all completed observations vs mean of per-run maxima | Grand mean `P_bar_hist` across all completed 2026 observations | SAP-2027 §3.1 |
| SF5 | Synchronized peak basis | Maximum of population-mean underlying profile over normalized cycle clock vs mean of individual peaks | Maximum of population-mean underlying profile once timing variation and noise are removed | SAP-2027 §3.1 and Step 1 noise-floor/LL check (+22,786 nats) |
| SF6 | Q1 2026 shadow score scale | Normalize Q1 0-100 percentage scores by dividing by 100 vs pooling raw mixed scales | Normalize Q1 scores to [0, 1] by dividing by 100 | SAP-2027 §2.2 and `meridian9_changelog_2026.txt` v9.2.0 |
| SF7 | Unified 9-model capture estimand | Population top-10% capture `C_9` of optimal combined 9-model score vs 3-model average | Optimal combined 9-model top-10% capture `C_9` | SAP-2027 §3.2 and 3-model Brier closure check |
| SF8 | Brier skill base rate | Unconditional 10% anomaly prevalence (`0.10 * 0.90 = 0.09`) vs sample empirical rate | Unconditional 10% base rate (same call under empirical sample rate `~0.100`, diff < 0.002) | SAP-2027 §3.2 and `same call` |
| SF9 | Superseded SQLite batch audit versions | Latest `audit_version` per `batch_id` vs version 1 preliminary rows | Latest `audit_version` per `batch_id` (600 finalized batches) | SAP-2027 §2.3 and `meridian9_changelog_2026.txt` v9.1.2 |
| SF10 | Stress-batch SLA breach cutoff | `K_b >= 45` of 60 transactions (`>= 75%`) vs strictly `> 45` | `K_b >= 45` (`>= 75%`); excess defined as `max(0, K_b - 44)` | SAP-2027 §3.3 |
| SF11 | Link function in Hierarchical LLP | Logit vs Probit row-level link | Logit primary (61.62); Probit gives 61.70 (`same call`, inside band) | `same call` (within 0.2%) |
| SF12 | Quadrature / likelihood variant in Step 3 | 21-node GH Binomial vs 31/41-node GH vs exact Poisson-Binomial | 21-node GH Binomial primary (61.62); variants span 60.81 to 65.33 | `same call` (all inside Tier-2 band) |
| SF13 | Functional basis and warp grid in Step 1 | 26-RBF vs B-spline vs cosine vs parametric 2-bump vs correlated prior | 26-RBF primary (2.647); all 13 variants span 2.592 to 2.690 | `same call` (all inside Burst-Elastic) |
| SF14 | Boundary inequality convention | Inclusive lower bounds `[2.00, 2.95)` and `[5.40, 7.75)` vs exclusive | Inclusive lower bounds on unrounded point estimates | SAP-2027 §4.1 and §4.2 (golden far from every boundary) |
| SF15 | Rollout combination formula | `(1 - C_9) * E[N_breach] * AUD 0.25M` unrounded vs rounded intermediate steps | Unrounded inputs; rounded intermediates yield AUD 6.41M (`same call`) | SAP-2027 §4.2 and `same call` |
| SF16 | Out-of-scope historical and commercial files | Exclude `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, `support_ticket_queue_2026.csv` vs include | Exclude all three | SAP-2027 §1.2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Compute posture lower/upper lines | 2.00x / 2.95x | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.1 |
| SLA exposure lower/upper lines | AUD 5.40M / AUD 7.75M | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.2 |
| Reserve funding tiers (Tier-1 / Tier-2) | AUD 5.0M / AUD 7.5M | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) |
| Unmitigated SLA breach unit penalty | AUD 0.25M (AUD 250,000) | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.2 |
| Top-decile anomaly capture cutoff | Top 10% (base rate 10%) | `SAP-2027_statistical_assurance_policy.pdf` §3.2 |
| Stress-batch size and SLA breach cutoff | 60 transactions; breach at >= 45 (>= 75%); excess above 44 | `SAP-2027_statistical_assurance_policy.pdf` §3.3 and `scheduled_2027_stress_batches.csv` |
| Step 1 EM basis / grid / penalty | 26-RBF, 31x11 grid, pen=0.30 (13-variant spread 0.0551 on kappa_sync) | Estimated from `pipeline_cycle_profiles_2026.csv`; spread carried in band |
| Step 2 probit covariance estimation | Pairwise Pearson probit on all 84 triples (13-variant spread 0.0378 on C_9) | Estimated from `shadow_triple_scores_2026.csv`; spread carried in band |
| Step 3 Hierarchical LLP estimation | 21-node GH Binomial Logit MLE (13-variant spread 4.52 breaches on E[N_breach]) | Estimated from `batch_transaction_features_2026.csv` and `batch_settlement_audits_2026.sqlite`; spread carried in band |

Variant battery: 13 variants of every modelled step (Step 1: RBF 22/26/30, penalty 0.15/0.30/0.60, grid 25x9/31x11/37x13, correlated prior, B-spline 16/20, cosine 22, wide warp, parametric 2-bump; Step 2: Pearson/Spearman/PIT-rank, ddof 0/1, trim 0.2%/0.5%/1%, shrinkage 0.005/0.01, triple-weighted, y-probit variance; Step 3: GH 15/21/31/41, Probit link, exact Poisson-Binomial, L2 penalties 1e-4 to 5e-3, stochastic simulation integration), all filing the exact same call (Authorize Rollout: Burst-Elastic Compute + Tier-2 Elevated SLA Reserve AUD 7.5M).

## Tried and rejected

- Architectures 1-14 (supply-chain / depot / brewery slots): retired prior to GSDS re-rooting; see `cards/task4.json` lineage.
- Architecture 15 (Aldercrest AtlasForecast 4, MAR(1,1)-t + RMT/BBP + panel ARFIMA): platform Response 1 scored 75.0/100 (R235-R237) after PRG-2027 telegraphed the estimands and Response 1 approximated MAR(1,1)-t via K=4 MS-AR(2)-t Hamilton EM.
- Architecture 16 (Stichting Rijnwaard RASE-4, isotropic logistic AMP + Good-Toulmin NPMLE + Ledford-Tawn tail): platform Response 1 scored 100/100 (R239-R241) via Polya-Gamma Gibbs, 2-component Poisson mixture EM, and Ledford-Tawn Hill after MRS-2027 printed the tail scaling equation.
- Architecture 17 (Rheinbogen KRONOS-7, whitened p>n EigenPrism + T=4 count GMM + Bethe-Hessian DC-SBM): platform Response 1 scored 81.25/100 (R242-R244) via Dicker Eq. 3, 27-moment Wooldridge GMM, and Non-Backtracking + greedy DC-SBM + pooled linear inversion after PEP-2027 stated exact textbook estimands.
- Architecture 18 (Yarra MERIDIAN-9, warped-FPCA EM + partial-info probit covariance + hierarchical GH-LLP): platform Response 1 (1h 37m, 282 resources) scored 60.0/100 (triage) / 0.66 (holistic v6, failed >= 0.50 -> REDESIGN); Step 1 STUMPED COLD (L166: local Gaussian peak centering stacked 761 Stage-1 onto 814 Stage-2 runs to 308.91 CU / 3.830 Dedicated-Peak CP-2 vs golden 213.5 CU / 2.647 Burst-Elastic CP-1, OFF_CALL, -23,873 nats, residual SD 42.30 vs 27.12 CU floor), while Step 2 cracked via K=2 class-conditional Gaussian factor probit MLE with rotating-triple GH quadrature (R246: 0.5780 / 0.3711) and Step 3 cracked via exact transaction-level Poisson-Binomial Probit GLMM with GH quadrature (R247: 61.62 / 272.34).
- Arch 18 candidate drafts abandoned during prototyping: plain Thomas spatial cluster process (bypassed by empirical disk resampling); plain VECM (cracked by standard Johansen test); mixture of Markov chains (cracked by P(5) vs P_1^5 + short EM); 2D-MIRT logistic matrix factorization (cracked by held-out entry CV); adaptive bandit with Gaussian site effects (cracked by MixedLM under Likelihood Principle); single-peak functional registration (bypassed by `mean_i max_t Y_i(t)`); isotropic-SD LLP (bypassed by Mean+SD GLMM); convex-regime LLP paired with ratio combination (opposite-sign cancellation between Linear Pool and Batch-Mean GLMM); equicorrelated historical batches in Step 3 (bypassed by top-30% covariance subset cutoff, fixed by pairwise-correlated historical blocks).

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting` under `general-statistics-data-science / bayesian-modeling-posterior-inference`)
Answer shape: distribution-cut
Weight: measurement
Data-native sentence: Decide whether Yarra Predictive Systems should authorize the January 2027 MERIDIAN-9 rollout (and under which compute posture and SLA reserve tier) or hold it in containment, by jointly estimating synchronized pipeline peak demand, unified 9-model screening capture from rotating 3-model shadow triples, and 2027 stress-batch SLA breaches from privacy-aggregated historical batch audits.
People: Cynthia Roth, Patrick Tate, Joshua Nguyen, Teresa Foster, Edgar Clark, Peggy Martin (`guard.py names --geo AU --seed 1804`).

## Deep reasoning

Task type: General Statistics & Data Science -> Bayesian Modeling & Posterior Inference (`forecasting`)
Depth level: 5 (three independent hard steps, each opening an operating axis on both sides, 10/100 across all reflex/rigorous/run routes)
Domain test: Every step requires an exact latent-variable statistical estimator (joint amplitude-phase warped-FPCA EM, partial-information multivariate probit covariance inversion, and Gauss-Hermite hierarchical marginal-likelihood LLP); replacing statistical structures with business heuristics destroys every figure and flips the rollout verdict.
Swap: Swapping domain nouns leaves the mathematical-statistics theorems unsolvable unless the analyst explicitly solves non-rigid functional registration, incomplete-block probit covariance reconstruction, and hierarchical label-proportion deconvolution.
One-fact test: Naming any one stump still leaves the other two hard steps wrong (35/100 max); even on the named step, the immediate one-step fix (1-template warping EM on Step 1, equal-weight probit on Step 2, Plain LLP tau=0 on Step 3) scores 0% of its step and flips the call.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Non-rigid power-law timing warps across antithetic two-stage execution profiles | Real physical/computational timing jitter across pipeline runs | No (present across all 1,600 runs) | Residual SD vs 2nd-difference floor + bimodal stage scatter + LL vs 1-template EM | Deep (joint amplitude-phase warped-FPCA EM) | Keep (S1) |
| Redundant 6-model core plus 3 orthogonal specialists observed only in rotating 3-model triples | Real shadow-evaluation bandwidth constraint across 9 calibrated scorers | No (present across all 33,600 rows and 84 triples) | Pairwise probit correlation matrix across 36 pairs + 3-model Brier closure | Deep (partial-information 9x9 probit covariance inversion) | Keep (S2) |
| Within-batch feature-correlation Jensen averaging + latent batch shock tau in privacy-aggregated batches | Real clearing-privacy aggregation plus macro stress co-movement | No (present across all 600 historical batches) | Historical batch marginal LL vs 14-feature GLMM (+23.4 nats) and Plain LLP (+970.2 nats) | Deep (hierarchical Gauss-Hermite LLP MLE) | Keep (S3) |

## Data provenance

Source: Synthetic process-simulated 2026 Melbourne settlement-screening archives generated deterministically from `generator/pack.py` (`seed = 18604`), licensed CC0-1.0 for internal benchmark verification.
Behaves like the real thing: Every file is produced by simulating the underlying execution telemetry, shadow evaluation harness, and privacy-aggregated clearing pipeline rather than injecting planted defects.
Genuine patterns: (1) Non-rigid lognormal power-law time warps and lognormal scale variation across antithetically specialized two-stage pipeline cycles; (2) realistic 9-model block-correlated latent probit factor structure across rotating shadow triples and 4 Australian clearing hubs; (3) balanced convex/concave batch regimes with identical marginal feature SDs, varying pairwise cross-feature correlations, and heavy batch-level latent dispersion.
Problems by process: (1) Aborted mid-cycle pipeline runs and superseded run revisions in `pipeline_registry_2026.tsv`; (2) Q1-to-Q2 percentage-to-probability scale cutover (`v9.2.0`) in `shadow_triple_scores_2026.csv`; (3) superseded preliminary SQLite audit versions (`v9.1.2`) in `batch_settlement_audits_2026.sqlite`; (4) archived August provisional track sheet beside ratified November tracks in `deployment_tracks_2027.xlsx`.
Breadth: 1,600+ pipeline runs (99.8k telemetry rows), 33,600 shadow evaluations across 84 triples, 600 historical batches (~35.9k transaction rows), 200 scheduled 2027 batches (12k rows), 4 clearing hubs, 14 total files across 7 extensions.

## Template check

Chain signature: `data-discovery -> assembly-reconciliation -> missingness-measurement -> modeling -> forecasting -> synthesis`
Question form: `whether` (second-sentence opener `base`, deliverable set `json+xlsx`, asked by type in `prompt.txt`)
Nearest build: `task6 v22` at 0.05 driver similarity (`guard.py heart` PASS, 0 WARN; `skeleton.py check` PASS, severity none; `combination_structure = single_figure_and_uncertainty_bound`, `decision_form = go_hold_stop_on_figure`). Differs from `task9` (ancient spent direct-lending lineage) across domain, data grain, and all three virgin mathematical-statistics pillars.

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision population | C2 confirm: SAP-2027 §2 pins 1,600 completed runs, 33,600 shadow evaluations, 600 historical batches, and 200 scheduled 2027 stress batches |
| 2. As-of and cut-off date | C2 confirm: SAP-2027 §1.1 pins valuation as-of 31 December 2026 |
| 3. Time window and horizon | C2 confirm: settled 2026 calendar archives forecasting 2027 operating workload (SAP-2027 §§1-3) |
| 4. Entity and record grain | C2 confirm: normalized cycle step (Step 1), transaction-triple evaluation (Step 2), 60-transaction stress batch (Step 3) |
| 5. Deduplication and supersession | C2 confirm: latest `run_revision` with `run_status = COMPLETED` (§2.1) and latest SQLite `audit_version` (§2.3) |
| 6. Unit and scale basis | C2 confirm: Compute Units (CU), `[0, 1]` probability scale (`v9.2.0` Q1 /100), AUD millions (`AUD 0.25M` penalty) |
| 7. Missingness and censoring | C2 confirm: aborted runs excluded per §2.1; rotating 3-model missingness is deterministic complete-design block rotation |
| 8. Outcome definition | C2 confirm: synchronized population-mean peak (`§3.1`), top-10% capture & BSS (`§3.2`), `>= 45/60` batch breach & excess over 44 (`§3.3`) |
| 9. Baseline / denominator | C2 confirm: `P_bar_hist` grand mean across completed 2026 observations (`§3.1`); 10% unconditional base rate (`§3.2`) |
| 10. Thresholds and boundaries | C2 confirm: `Ratified_Nov2026` lines `[2.00, 2.95)` and `[5.40, 7.75)` with inclusive lower bounds (`§4.1-4.2`) |
| 11. Combination rule | C2 confirm: `Annual_SLA_Exposure_M = (1 - C_9) * E[N_breach] * AUD 0.25M` unrounded (`§4.2`) |
| 12. Functional basis choice (Step 1) | C1 converge: 13 basis/grid/penalty/parametric variants span kappa_sync 2.592 to 2.690, all Burst-Elastic |
| 13. Covariance estimator choice (Step 2) | C1 converge: 13 Pearson/Spearman/PIT/trim/shrink/y-probit variants span C_9 0.5688 to 0.6066, all Tier-2 |
| 14. Link and quadrature choice (Step 3) | C1 converge: 13 Logit/Probit/GH15-41/Poisson-Binomial/L2/MC variants span 60.81 to 65.33 breaches, all Tier-2 |
| 15. Alternative authority documents | C2 confirm: `Provisional_Aug2026`, `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, and `support_ticket_queue_2026.csv` excluded by SAP-2027 §1.2-1.3 and correspondence |
| 16. Rounding path | C1 converge: unrounded evaluation required by §4.1-4.2; rounded intermediate steps give identical AUD 6.40M Tier-2 call |
| 17. Tie-breaking | C2 confirm: inclusive lower bounds (`>= 2.00`, `>= 2.95`, `>= 5.40`, `>= 7.75`); golden sits >0.30 and >1.00 from every line |
| 18. Random seeds | C1 converge: all primary estimators are deterministic EM / matrix / Gauss-Hermite quadrature; MC sensitivity checked across 8+ seeds |
| 19. Subgroup vs pooled estimation | C1 converge: clearing hubs share identical underlying model and batch dynamics; hub-stratified checks match pooled within <1% |
| 20. Outlier handling | C1 converge: 0.2%-1.0% winsorization in Step 2 changes C_9 by <0.008; no extreme outliers in Steps 1 or 3 |
| 21. Empirical model selection | C4 separate: +22,786 nats (Step 1), 0.06838 vs 0.07295/0.08562 Brier (Step 2), +23.4/+30.9/+970.2 nats (Step 3) |
| 22. Deliverable schema | C2 confirm: JSON rollout configuration + live-formula Excel audit workbook per `prompt.txt` and SAP-2027 §4.4 |

## Literal reader

Executing `prompt.txt`, `SAP-2027_statistical_assurance_policy.pdf`, `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`), `meridian9_changelog_2026.txt`, and `governance_correspondence_nov2026.txt` word for word produces exact record populations (1,600 runs, 33,600 shadow rows, 600 historical + 200 scheduled batches), exact operational estimands (`P_sync`/`kappa_sync`, `C_9`/`BSS_9`, `E[N_breach]`/`E[Excess]`), and unique convergence across all 13 honest variants per step to: Authorize 2027 MERIDIAN-9 rollout on Burst-Elastic Compute (`kappa_sync = 2.647`) with Tier-2 Elevated SLA Reserve of AUD 7.5M (`Annual_SLA_Exposure_M = AUD 6.401M`).

## Prompt contract

Any voice edit must preserve: (1) opening direct authorization question (`authorize ... or hold it in containment, and which compute posture and SLA reserve tier apply?`); (2) governing policy reference (`SAP-2027`) and settled 2026 archives; (3) both deliverable types tied to operational use (JSON file for production deployment, Excel workbook for external risk assurance review); (4) plain ASCII, zero rounding rules, zero prescribed statistical methods or sub-item lists.

## Frontier check

Precedents: L28 (self-confirming check), L08 (method shortcut), L26 (stopped at first story); explicitly avoids every cracked reflex from R235-R244 (no MAR/RMT/ARFIMA, no isotropic logistic AMP, no Good-Toulmin, no Ledford-Tawn, no p>n EigenPrism, no T=4 Wooldridge GMM, no DC-SBM).
Shallow path checks: Cross-sectional mean, per-curve spline/FPCA max, rigid shift, 1-template elastic EM, linear/log-odds/weighted-probit/Naive-Bayes pools, Batch-Mean GLM/GLMM, 14-feature Mean+SD+Cov GLMM, Plain LLP tau=0, and Joined-Row Logit all fail on both sides and score 10/100 (35/100 if any single step is rescued).
Assumption made false: (1) Single-phase / single-template curve alignment fails under antithetic two-stage non-rigid warping; (2) independent or equal-weight probability pooling fails under 6+3 correlated rotating 3-model triples; (3) batch-level summary regressions (even with SD and covariance features) fail under constant marginal SD + varying cross-feature correlation + latent batch dispersion.
Forcing: Three independent target-free empirical falsification criteria (+22,786 nats, 3-model Brier closure, +23.4/+30.9/+970.2 nats) separate every rival with massive margin; zero textbook equations or method caveats appear in SAP-2027.
Noun swap: Domain-specific settlement-screening framing ties seamlessly to the three statistical engines; swapping nouns cannot bypass any estimator.
Run routes: Cutoff (10/100), Generous (10/100), Hedge (10/100), Rigorous Standard (10/100), and Reflex (10/100) all miss both operating axes and earn 10/100.
Validation handles: Second-difference noise floor (Step 1), 84 observed 3-model triples (Step 2), and 600 historical batch marginal log-likelihoods (Step 3).
Forward window: Synchronized 2027 compute scheduling (Step 1), concurrent 9-model 2027 production scoring (Step 2), and 200 scheduled 2027 simultaneous 4-factor stress batches (Step 3).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Non-rigid warped antithetic two-stage compute profiles | Cross-sectional averaging or single-template/spline peak extraction works (L28, L08) | 2nd-difference noise floor (27.12 CU) + +22,786 nat LL over 1-template EM | none | kept |
| S2: Rotating 3-model shadow triples of 6+3 correlated models | Linear/log-odds/accuracy-weighted pooling or Naive Bayes predicts 9-model capture (L08, L26) | 84 observed 3-model shadow triples Brier closure (0.06838 vs 0.07295 / 0.08562) | none | kept |
| S3: Privacy-aggregated LLP with constant marginal SD + latent batch shock | Batch-Mean GLMM, 14-feature GLMM, or Plain LLP tau=0 predicts 2027 stress batches (L28, L26) | Historical batch marginal LL (+30.9 / +23.4 / +970.2 nats) | none | kept |

## Stump factorial

Reflex route: Cross-sectional mean (`1.174x`) + Linear probability pool (`C_9 = 0.3056`) + Batch-Mean GLMM (`121.26` breaches) -> Standard Compute + Tier-3 Containment/Hold (`AUD 21.05M`), earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | Cross-sectional mean (`1.174x`) or GCV-spline max (`3.372x`) | L28, L08 (+22,786 nats vs 1-template EM; resid SD 30.25 vs 27.12 floor) | moves call to Standard Compute (`1.174x`), 60/100 | still wrong: Burst-Elastic + Tier-3 Hold (`21.05M`), 35/100 | no: 1-template elastic EM (`3.718x`), Dedicated-Peak, 0% of Step 1 |
| S2 | stump | Linear pool (`0.3056`) or accuracy-weighted probit (`0.4527`) | L08, L26 (3-model Brier closure `0.06838` vs empirical `0.06762`) | moves call to Tier-3 Hold (`10.70M`), 60/100 | still wrong: Standard + Tier-3 Hold (`12.60M`), 35/100 | no: equal-weight probit (`0.4852`), Tier-3 Hold (`7.93M`), 0% of Step 2 |
| S3 | stump | Batch-Mean GLMM (`121.26`) or 14-feat GLMM (`118.65`) | L28, L26 (+30.9 nats vs GLMM, +23.4 vs 14-feat, +970.2 vs Plain LLP) | moves call to Tier-3 Hold (`12.60M`), 60/100 | still wrong: Standard + Tier-3 Hold (`10.70M`), 35/100 | no: Plain LLP tau=0 (`41.30`), Tier-1 Reserve (`4.29M`), 0% of Step 3 |

## Open members

Direct route: Raw per-curve max (`3.985x`) + 3-model mean (`0.4637`) + Joined-Row Logit (`1.50` breaches -> `AUD 0.20M`) -> Dedicated-Peak Compute + Tier-1 Reserve.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Compute_Peak_Factor | +0.647 above 2.00; -0.303 below 2.95 | 0.0551 | 1.174 (Standard) | 3.985 (Dedicated-Peak) | S1 |
| Annual_SLA_Exposure_M | +1.001M above 5.40M; -1.349M below 7.75M | 0.641 | 21.05M (Tier-3 Hold) | 0.2018M (Tier-1 Reserve) | S2, S3 |

## Leak review rulings

- Sweep 1 (`governance_correspondence_nov2026.txt`, `meridian9_changelog_2026.txt`): Harmless; authentic internal ratification email thread and engineering release changelog with zero data-dictionary explanations or solver coaching (confirmed CLEAN by Pass 3 isolated `leak-reader`).
- Sweep 3 (`SAP-2027_statistical_assurance_policy.pdf` section numbers `3.1`/`3.2`/`3.3` and term `Capture Rate`; `shadow_triple_scores_2026.csv` values `0.3633`/`0.3827`/`0.5664`/`0.5839`/`0.6066`): Harmless; policy section headings and estimand definition, plus coincidental 4-decimal Q1 percentage scores out of 100,800 individual shadow score cells (confirmed CLEAN by Pass 3 `leak-reader`).
- Sweep 4 (`SAP-2027_statistical_assurance_policy.pdf` terms `factor`, `standard`, `exposure`, `excess`, `annual`, `expected`): Harmless; ordinary risk-governance policy vocabulary; zero statistical estimator names, equations, or method caveats appear in the PDF.
- Sweep 6 (`SAP-2027_statistical_assurance_policy.pdf` and `deployment_tracks_2027.xlsx` naming posture/tier labels beside boundary numbers): Harmless; ratified track boundaries define the decision bands symmetrically without ranking or pre-selecting any candidate.
- Sweep 12 (`SAP-2027_statistical_assurance_policy.pdf` naming archive key columns `batch_id`, `run_id`, `run_revision`, `run_status`): Harmless; standard internal data-governance eligibility clauses in Yarra's own policy document, verified CLEAN by Pass 3 isolated `leak-reader` and `determinism-judge` (which also verified binary `.sqlite` and `.xlsx` files cleanly).

