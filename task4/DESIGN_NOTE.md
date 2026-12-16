# task4: 2027 MERIDIAN-9 Settlement Screening Rollout Authorization, Compute Posture, and SLA Reserve Tier (Yarra Predictive Systems Pty Ltd, Melbourne, AUD)

## Stump core

```
================ ARCH 19 DIAGNOSTIC SUMMARY ================
Step 1 (Warped-FPCA EM, L166): truth=211.34 (2.620x), golden=213.54 (2.647x), family=[204.88, 217.02] (2.540x..2.690x)
   rivals kappa: agg=1.174, spline=3.372, fpca_mp=3.752, local_peak=3.959, rigid_cc=3.560, 1tpl=3.718, raw=3.985
   LL gain vs 1-template EM: +22786 nats; sigma golden=30.25 vs 1tpl=39.51 vs diff_floor=27.12
Step 2 (Killed-OU Feynman-Kac MLE): truth P=0.0808 (Ex=0.0367), golden P=0.0811 (Ex=0.0369), family P=[0.0772, 0.0847], Ex=[0.0357, 0.0387]
   params: mu=+0.0029, th=1.464, sd=1.000, l0=0.0427, g=1.375 | LL gain vs non-pref OU: +2601.9 nats
   rivals P: raw=0.4911, stream=0.4793, locf=0.4118, trap=0.4124, interp=0.3905, ou_mle=0.4293, cox_iiw=0.3956 (g=0.245), iiw1h=0.1939, iiw05h=0.1527, iiw01h=0.1095, dt85=0.4080, over_iiw=0.0168
Step 3 (Causal Ramp-Up NMP Deconv): truth P=0.0111 (emp 0.0114), Ex=0.453 (emp 0.448)
   golden h=[0.052  0.1407 0.2899 0.5175] | P=0.0118, Ex=0.462 | family P=[0.0113, 0.0125], Ex=[0.447, 0.485]
   rivals Ex: raw_y=0.014, gauss=0.000, min_ph=0.111 (minX=86.5), ar8=0.100, var_m=0.264, mix1=0.364, mix2=0.198, bm4=0.055, unif4_over=1.558
   diagnostics: Y time-rev z=(lag1=-17.0, lag2=-14.6), resid c3z (min=-6.1, prim=-1.1), Johnson-SU LL gain=+14710.6 nats
Combine SLA Exposure (AUD M): truth=6.518M, golden=6.673M, family=[6.142, 7.311], lines=[5.4, 7.75]
Cross-product check (S2 rival x S3 min_phase vs [5.40, 7.75]):
   raw      (0.4911) x min_phase (0.111) -> AUD 9.721M
   locf     (0.4118) x min_phase (0.111) -> AUD 8.150M
   ou_mle   (0.4293) x min_phase (0.111) -> AUD 8.499M
   cox_iiw  (0.3956) x min_phase (0.111) -> AUD 7.830M
   iiw1h    (0.1939) x min_phase (0.111) -> AUD 3.838M
   iiw05h   (0.1527) x min_phase (0.111) -> AUD 3.022M
   iiw01h   (0.1095) x min_phase (0.111) -> AUD 2.167M
============================================================

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Annual_SLA_Exposure_M | 5.4/7.75 | 6.673 | 0.638 | 1.005 | 0.04293 | 8.499 | S2, S3 |
| Compute_Peak_Factor | 2/2.95 | 2.647 | 0.107 | 1.174 | 3.985 | 3.372 | S1 |

| Run route | Call | Annual_SLA_Exposure_M | Compute_Peak_Factor |
|---|---|---|---|
| cutoff | wrong | 3.984 | 1.621 |
| generous | wrong | 42.33 | 3.752 |
| hedge | wrong | 1.007 | 1.174 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1a_sync_peak_cu | Step1 | 213.5 | 201.8 to 220.1 | moves | - | - | lost |
| F1b_kappa_sync | Step1 | 2.647 | 2.502 to 2.728 | flips | - | - | lost |
| F2a_p_stat | Step2 | 0.08115 | 0.07534 to 0.08652 | - | moves | - | lost |
| F2b_ex_stat | Step2 | 0.03687 | 0.03498 to 0.03944 | - | moves | - | lost |
| F3a_p_burst | Step3 | 0.01182 | 0.01105 to 0.01276 | - | - | moves | lost |
| F3b_ex_burst | Step3 | 0.4619 | 0.4374 to 0.4947 | - | - | moves | lost |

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

Unobserved part: None of the three 2027 operational quantities is directly observed in the 2026 archives: (1) 2026 pipeline runs suffered individual non-rigid cycle-timing warps across two antithetically specialized stages, so no single 2026 run or cross-sectional timestamp average directly shows the synchronized 2027 population-mean peak P_sync; (2) 2026 adaptive risk telemetry logged stream risk states on an event-driven Poisson clock whose intensity rises exponentially with latent risk (never on a uniform fixed calendar clock), so the stationary fixed-clock risk exceedance probability P_stat and expected excess risk E_stat_excess are unobserved; (3) 2026 clearing loads passed through a legacy short-horizon load-conserving ramp-up release buffer before metering (never logging raw pre-buffer arrivals), so the unbuffered 2027 streaming burst breach probability P_burst and expected excess burst load E_burst_excess cannot be read off the buffered archive.

Instruments: (1) `pipeline_cycle_profiles_2026.csv` + `pipeline_registry_2026.tsv` observe 1,600 completed 60-step noisy compute traces; read raw as the cross-sectional mean they file kappa = 1.174 (Standard), and read raw as mean per-curve maximum they file kappa = 3.985 (Dedicated-Peak). (2) `adaptive_risk_monitor_2026.csv` + `clearing_stream_registry_2026.json` observe 800 active 160-hour event-driven risk streams (~14,100 settled events); read raw they file P_stat = 0.4911, and weighted by LOCF gap duration they file P_stat = 0.4118 (both triggering Tier-3 Containment/Hold if paired with golden Step 3). (3) `buffered_settlement_load_2026.csv` + `clearing_buffer_audit_2026.sqlite` observe 20,000 consecutive 15-minute buffered clearing intervals; read raw they file E_burst_excess = 0.014 CU, and deconvolved by standard invertible minimum-phase MA(3) they file 0.111 CU (tripping Tier-1 Reserve if paired with golden Step 2).

Referee: Each step carries a strictly internal, target-free empirical falsification check directly on settled 2026 observations: (1) Step 1 residual SD against the second-difference noise floor (27.12 CU): Joint Warped-FPCA EM achieves 30.25 CU (off by 3.13) and beats 1-Template Elastic Warping EM by +22,786 nats (1-template residual SD 39.51, off by 12.4; cross-sectional mean residual SD 72.52, off by 45.4; live-observed local peak centering 42.30 CU, -23,873 nats). (2) Step 2 full-path joint log-likelihood across the 800 active streams: exact killed-generator Feynman-Kac OU MLE beats non-preferential CT-OU + constant Poisson rate by +2,601.9 nats, and recovers exact state-dependent gap decay (gamma = 1.375 vs 0.245 attenuated naive Cox gap slope). (3) Step 3 direct model-free time-reversibility test on buffered Y (`lag1 z = -17.0`, `lag2 z = -14.6`, p < 1e-60) plus residual 3rd-order dependence (`c3z = -6.1` on invertible minimum-phase MA(3) vs `-1.1` on primary NMP) and Johnson-SU non-Gaussian log-likelihood gain of +14,710.6 nats over the minimum-phase spectral twin (under identical frequency-domain Jacobian).

Strongest standard route: On `Compute_Peak_Factor`, per-curve GCV smoothing-spline maxima (3.372x), Marchenko-Pastur FPCA denoising maxima (3.752x), rigid cross-correlation shift alignment (3.560x), local Gaussian peak centering (3.959x, the exact failure of Arch 18 Response 1), and even 1-template elastic warping EM (3.718x) all stack Stage-1 and Stage-2 bursts upward into Dedicated-Peak (>= 2.95x), refuted by the +22,786 nat log-likelihood gain and bimodal antithetic residual structure in `pipeline_cycle_profiles_2026.csv`. On `Annual_SLA_Exposure_M`, standard non-preferential continuous-time OU transition MLE (P_stat = 0.4293) paired with exact invertible minimum-phase MA(3) / `ARIMA(0,0,3)` deconvolution (E_burst_excess = 0.111 CU, strictly positive residuals `min(X_min) = +86.5 > 0`, white-noise Ljung-Box p > 0.6) files AUD 8.499M (Tier-3 Containment/Hold), refuted by +2,601.9 nats on `adaptive_risk_monitor_2026.csv` and by time-reversibility z = -17.0 and +14,710.6 nats on `buffered_settlement_load_2026.csv`. Even pairing Cox gap-intensity IIW (0.3956) with minimum-phase MA(3) gives AUD 7.830M (Tier-3 Hold), and pairing short-gap right-censored IIW (0.1939 / 0.1527 / 0.1095) with minimum-phase MA(3) gives AUD 3.838M / 3.022M / 2.167M (Tier-1 Reserve): zero cross-product lands inside `[5.40, 7.75)`.

Said out loud:
- S1: Pipeline execution profiles experience non-rigid boundary-preserving time warping across two negatively correlated execution stages, so cross-sectional averaging smears the peak while per-curve maxima, local peak-centering, and single-template alignment stack both stages together. Dependent steps still left (4): isolate completed latest-revision runs, estimate the joint amplitude-phase warped-FPCA EM likelihood across basis/grid/warp choices, verify residual SD against the second-difference floor and log-likelihood against 1-template warping, and compute P_sync and kappa_sync = P_sync / P_bar_hist.
- S2: Adaptive risk telemetry emits continuous-time readings at a Poisson intensity rising exponentially with the latent Ornstein-Uhlenbeck risk state, so naive empirical rates, time-weighted interpolation, standard OU transition MLE, and even gap-intensity inverse weighting severely overstate stationary fixed-clock risk exposure. Dependent steps still left (4): conform the 800 active production streams and deduplicate collector retransmissions, construct the exact killed-generator semigroup `exp((Q - diag(lam)) * dt)` including left/right boundary and zero-event survival terms, maximize the full-path Feynman-Kac likelihood across grid/intensity specifications, and compute stationary fixed-clock P_stat and E_stat_excess at threshold 1.40.
- S3: Buffered clearing load passes skewed unbuffered arrivals through a load-conserving causal ramp-up release buffer whose moving-average zeros lie outside the unit circle, so raw buffered peaks, Gaussian MA models, and standard invertible minimum-phase MA(3) deconvolution collapse the unbuffered tail excess. Dependent steps still left (4): conform the 20,000 consecutive 15-minute intervals (applying the August deci-CU scale cutover and SQLite finalized restatements), diagnose time-irreversibility and MA(3) ACF cutoff on Y, recover the non-minimum-phase filter h via non-Gaussian frequency-domain Jacobian MLE / spectral root reflection / higher-order cumulants, and deconvolve unbuffered X to compute P_burst and E_burst_excess above 405.0 CU.

Worth: S1 is worth 1.473 on `Compute_Peak_Factor` (13.7x the 16-variant family spread 0.107; band 2.502 to 2.728). S2 is worth AUD 27.2M on `Annual_SLA_Exposure_M` (42.6x the family spread 0.638; P_stat band 0.07534 to 0.08652). S3 is worth AUD 6.47M on `Annual_SLA_Exposure_M` (10.1x the family spread 0.638; E_burst_excess band 0.4374 to 0.4947).

Regimes: second stump. Every step opens its operating member across distinct operator-level statistical regimes: S1 separates the non-rigid warped two-stage peak on `Compute_Peak_Factor`, while S2 (preferential continuous-time killed-OU sampling deconvolution) and S3 (non-minimum-phase causal ramp-up buffer blind deconvolution) independently open `Annual_SLA_Exposure_M` on opposite data grains with zero cross-product cancellation across every rival pair.

Sharp:
- S1: (1) Why standard methods fail: cross-sectional mean smears peaks across random power warps (1.174x), while per-curve spline/FPCA maxima, rigid shift, local Gaussian peak centering (3.959x, Arch 18 live failure L166), and 1-template warping stack antithetic Stage-1 and Stage-2 bursts onto the same phase (3.37x to 3.99x). (2) What makes it unique: joint amplitude-phase warped-FPCA EM with a 1-D amplitude eigenfunction recovers the exact synchronized mean peak (213.5 CU, 2.647x) across 16 RBF, B-spline, cosine, NPMLE free-prior, extended RBF, logit-warp, and parametric bases (family [2.540, 2.690], band [2.502, 2.728]). (3) What rules out rivals: +22,786 nat log-likelihood gain over 1-template EM and residual SD matching the second-difference floor. (4) Why not a catch: 1-template elastic warping EM still lands at 3.718x (0% of Step 1, wrong call). (5) Why clean data stays hard: even with zero aborted runs or revisions, every standard functional summary fails on both sides.
- S2: (1) Why standard methods fail: raw empirical (0.4911), per-stream mean (0.4793), LOCF gap-weighting (0.4118), trapezoidal integration (0.4124), uniform hourly interpolation (0.3905), standard CT-OU transition MLE (0.4293), and naive Cox/Exp IIW (0.3956, gamma attenuated 5.6x to 0.245 because long gaps traverse mean-reverting calm excursions) ALL cluster tightly at 0.39-0.49 (a 5x self-confirming bias trap!), while even ultra-short 0.1h right-censored IIW remains +35% high (0.1095) from calm left-tail support depletion and steep over-IIW collapses to 0.0168. (2) What makes it unique: exact full-path killed-generator Feynman-Kac OU MLE recovers true stationary parameters (mu = +0.0029, theta = 1.464, sd = 1.000, P_stat = 0.0811, E_stat_excess = 0.0369) tightly across all 13 grid, cap, domain, boundary, softplus, quadratic-intensity, and short-dt-trim variants (P_stat [0.0772, 0.0847]). (3) What rules out rivals: +2,601.9 nat full-path joint log-likelihood gain over non-preferential CT-OU. (4) Why not a catch: recognizing state-dependent polling and applying naive Cox/Exp IIW still lands at 0.3956 (0% of Step 2, wrong call). (5) Why clean data stays hard: even with zero retired streams or duplicate heartbeats, every standard time-weighting, diffusion MLE, and IIW estimator fails by +35% to +505%.
- S3: (1) Why standard methods fail: raw buffered Y collapses tail excess by -97% (0.014 CU); Gaussian MA(3) collapses by -99% (0.000 CU); and standard invertible minimum-phase MA(3) / `ARIMA(0,0,3)` / Kalman / AR(8) whitening yields strictly positive residuals (`min(X_min) = +86.5 > 0`), exact white-noise ACF, identical Gaussian likelihood and 5-fold CV RMSE as truth, yet collapses tail excess by -76% (0.111 CU vs 0.462 CU), while naive equal-weight 4-tap Wiener deconvolution inflates excess to 1.558 CU (+237%). (2) What makes it unique: non-minimum-phase blind deconvolution recovers `h = [0.052, 0.141, 0.290, 0.518]`, `P_burst = 0.0118`, and `E_burst_excess = 0.462 CU` identically across 16 genuinely diverse estimators (Shifted-Gamma MLE FFT & exact backward recursion, MOM-Gamma, EVT Peaks-Over-Threshold GPD, EMG/Johnson-SU/Weibull/LogNormal/InvGauss MLEs, spectral max-phase FFT & backward recursion, Lii-Rosenblatt 3rd-order and 2nd+3rd+4th cumulant GMM, whitened Donoho MED, 5-tap over-specification, and trim-250: family [0.447, 0.485]). (3) What rules out rivals: direct model-free time-reversibility test on raw Y (`lag1 z = -17.0`, `lag2 z = -14.6`), residual 3rd-order dependence (`c3z = -6.1` vs `-1.1`), and +14,710.6 nats Johnson-SU non-Gaussian LL gain over minimum-phase MA(3). (4) Why not a catch: fitting exact `ARIMA(0,0,3)` minimum-phase deconvolution still lands at 0.111 CU (0% of Step 3, wrong call). (5) Why clean data stays hard: even with zero scale cutover or SQLite restatements, every standard second-order time-series tool (`ARIMA`, Kalman, `AR(p)`) selects the invertible minimum-phase spectral twin and loses 76% of the tail excess.

Earns: Golden 100; Step1 lost alone 60 (wrong call); Step2 lost alone 60 (wrong call); Step3 lost alone 60 (wrong call); any two hard steps lost 35 (Step1+Step2 35, Step1+Step3 35, Step2+Step3 35); any single stump fixed alone on the reflex route 35; reflex route 10; rigorous standard route 10; cutoff route 10; generous route 10; hedge route 10.

## Build brief

World: Yarra Predictive Systems Pty Ltd (Melbourne, Victoria, Australia; currency AUD) is preparing the January 2027 production rollout of MERIDIAN-9, its automated settlement screening engine, governed by Statistical Assurance Policy SAP-2027 (effective 1 January 2027, valuation as-of 31 December 2026, owner Cynthia Roth, Chief Risk and Statistical Assurance Officer, reviewed by External Risk Assurance Auditor Patrick Tate). Three operational engineering systems generate the 2026 archives: (1) the MERIDIAN-9 Compute Telemetry Collector exporting per-cycle compute-unit profiles (`pipeline_cycle_profiles_2026.csv`) and run lifecycle records (`pipeline_registry_2026.tsv`); (2) the Adaptive Risk Telemetry Monitor logging event-driven continuous-time stream risk readings (`adaptive_risk_monitor_2026.csv`) against the stream roster (`clearing_stream_registry_2026.json`); and (3) the Settlement Clearing Buffer Gateway exporting consecutive 15-minute buffered clearing loads (`buffered_settlement_load_2026.csv`) reconciled against the SQLite interval restatement store (`clearing_buffer_audit_2026.sqlite`).

Frozen: All `core.py` world parameters, exact seeds (`SEED_W1 = 18604`, `SEED_W2 = 19301`, `SEED_W3 = 19302`), exact sample sizes (`N1 = 1600` completed runs x `T1 = 60` steps, `M_streams = 800` active 160h adaptive streams, `T = 20000` consecutive 15-minute buffered intervals), SAP-2027 thresholds (`COMPUTE_LINES = [2.00, 2.95]`, `RESERVE_LINES = [5.40, 7.75]`, `C2_THR = 1.40`, `C3_THR = 405.0`, `EXPOSURE_MULT_M = 178.0` from `20,000` annual peak 15-min windows x `AUD 8,900` per excess CU-window), and all variant family bands and shortcut refutations proved in `core.py`.

Files: 13 realistic files under `target/` spanning 7 formats (CSV, TSV, JSON, SQLite, XLSX, PDF, TXT):
1. `pipeline_cycle_profiles_2026.csv` (~99,754 rows, large messy CSV #1): compute load (CU) across 60 normalized cycle steps (`step_idx` 0..59) for 1,600 completed runs plus 52 aborted mid-cycle runs and 38 superseded retry revisions resolved via `run_revision` and `pipeline_registry_2026.tsv` (`run_status = COMPLETED`).
2. `pipeline_registry_2026.tsv` (1,690 rows): run lifecycle registry (`run_id`, `run_date`, `hub_code`, `run_revision`, `run_status`, `standby_cu`, `engine_build`).
3. `adaptive_risk_monitor_2026.csv` (~15,000 rows, messy CSV #2): continuous-time adaptive event-driven risk monitor readings (`stream_id`, `event_seq`, `obs_hour`, `event_utc`, `risk_index`, `ingest_utc`) across 800 active production streams plus ~620 rows from 36 retired/test streams (`TEST_SHADOW` / `DECOMMISSIONED`) and ~185 duplicate collector heartbeat retransmissions resolved by latest `ingest_utc`.
4. `clearing_stream_registry_2026.json`: operational roster of all 836 clearing streams (800 `ACTIVE_PRODUCTION` + 36 `TEST_SHADOW`/`DECOMMISSIONED`), carrying `stream_id`, `hub_code`, `stream_status`, `window_start_utc`, `window_end_utc`, `window_hours` (`160.0`), `alert_threshold` (`1.40`), and `monitor_mode` (`ADAPTIVE_EVENT_DRIVEN`).
5. `buffered_settlement_load_2026.csv` (20,280 rows, large messy CSV #3): consecutive 15-minute buffered clearing-load telemetry (`interval_idx`, `interval_utc`, `hub_code`, `record_channel`, `buffered_load`, `engine_build`) containing 20,000 settled `PRODUCTION` intervals (`2026-05-20 00:00Z` to `2026-12-14 07:45Z`) plus 280 `SHADOW_REPLAY` rows (excluded) and undergoing an August 1 `v9.2.3` deci-CU (`x10`) to native-CU scale cutover documented in `meridian9_changelog_2026.txt`.
6. `clearing_buffer_audit_2026.sqlite`: SQLite database with tables `clearing_hubs` (4 Australian clearing hubs MEL-01, SYD-02, BNE-03, PER-04) and `interval_load_restatements` (145 restated intervals carrying finalized `audit_version = 2` `settled_buffered_load_cu` superseding `audit_version = 1` `SUPERSEDED_PRELIM` records and correcting meter glitches in `buffered_settlement_load_2026.csv`).
7. `SAP-2027_statistical_assurance_policy.pdf` (2-page Word-exported PDF via `officepdf.py`): governing policy fixing scope, as-of date (31 December 2026), settled-archive eligibility, plain operational definitions of `P_sync`/`kappa_sync`, `P_stat`/`E_stat_excess`, `P_burst`/`E_burst_excess`, empirical consistency requirement, exact combination formula `Annual_SLA_Exposure_M = 20,000 * P_stat * E_burst_excess * AUD 0.0089M = 178.0 * P_stat * E_burst_excess`, inclusive lower bounds, and rollout authorization rule. Contains ZERO textbook statistical equations and ZERO "do not use X" method caveats.
8. `deployment_tracks_2027.xlsx` (postprocessed via `postprocess.py`): two tabs, `Ratified_Nov2026` (authoritative compute postures, SLA reserve tiers, 20,000 annual peak windows, AUD 0.0089M unit penalty, risk threshold 1.40, burst ceiling 405.0 CU) and `Provisional_Aug2026` (archived superseded August draft).
9. `meridian9_changelog_2026.txt`: engineering changelog documenting v9.1.2 initial production schema (pipeline `run_revision`/`run_status`, adaptive monitor `(stream_id, event_seq)` duplicate heartbeat semantics, legacy deci-CU buffered load storage, append-only SQLite `audit_version`), v9.2.3 August 1 deci-CU to native-CU cutover, and routine operational releases.
10. `governance_correspondence_nov2026.txt`: short email thread between Cynthia Roth and Teresa Foster (cc Patrick Tate) confirming November ratification of `Ratified_Nov2026` (superseding `Provisional_Aug2026`) and setting the January launch sign-off sequence.
11. `meridian8_2025_postmortem.pdf` (unlabelled distractor #1, via `officepdf.py`): retrospective 2025 MERIDIAN-8 capacity and incident review (historical context only; excluded under SAP-2027 Section 1.2).
12. `compute_vendor_tariffs_2026.xlsx` (unlabelled distractor #2, via `postprocess.py`): cloud compute instance rate cards and committed-use discount tiers (commercial procurement schedule excluded under SAP-2027 Section 1.2).
13. `support_ticket_queue_2026.csv` (unlabelled distractor #3, ~1,843 rows): operational helpdesk response-time tickets across hubs (service-desk log excluded under SAP-2027 Section 1.2).

Never filed: Never write textbook statistical equations (`exp((Q - diag(lam)) * dt)`, Ornstein-Uhlenbeck SDEs, Feynman-Kac formulas, `MA(3)` polynomials, cumulant formulas, or warped-FPCA EM updates) or "do not use X" warnings anywhere in `SAP-2027_statistical_assurance_policy.pdf` or any other `target/` file. Never include data dictionaries, manifests, READMEs, or column glossaries. Never reveal that Step 1 has two antithetic stages or power-law warping, that Step 2 has exponential state-dependent Poisson polling on an OU diffusion, or that Step 3 has a 4-tap maximum-phase ramp-up filter `[0.05, 0.14, 0.29, 0.52]` or Gamma innovations. Never put golden figures, design-note terms, or em/en dashes under `target/`.

Goldens: Two deliverables in `golden.zip` matching `prompt.txt`:
- `yarra_2027_meridian9_mandate.json`: machine-readable rollout authorization (`AUTHORIZED`, `Burst-Elastic Compute`, `Tier-2 Elevated SLA Reserve (AUD 7.5M)`), both operating axes (`Compute_Peak_Factor = 2.647`, `Annual_SLA_Exposure_M = 6.673`), all six primary 2027 statistical forecasts (`P_sync`, `kappa_sync`, `P_stat`, `E_stat_excess`, `P_burst`, `E_burst_excess`), policy references, and rejected rollout postures.
- `yarra_2027_meridian9_forecast.xlsx` (postprocessed via `postprocess.py`, live formulas with cached results, authentic domain-native tabs): `Executive_Mandate` (opening on the one-sentence rollout determination and operating-axis table), `Compute_Registration` (completed run counts, synchronized peak profile, noise-floor diagnostics, and alternative posture impact), `Adaptive_Risk_Stationary` (conformed active stream counts, killed-generator Feynman-Kac OU parameters, joint-LL diagnostics, and rival comparison), `Buffer_Burst_Deconv` (conformed 20,000 interval counts, recovered causal ramp filter, time-reversibility and non-Gaussian LL diagnostics, and unbuffered burst forecast), `Policy_Tracks_Inputs` (verbatim ratified track boundaries and unit penalty), and `Data_Audit_Notes` (conformation counts, exclusions, and SAP-2027 citations).

Free: Realistic Australian clearing hub codes (MEL-01, SYD-02, BNE-03, PER-04), authentic build tags, benign metadata columns, and Melbourne correspondence texture using `guard.py names --geo AU --seed 1804` personas (Cynthia Roth, Patrick Tate, Joshua Nguyen, Teresa Foster, Edgar Clark, Peggy Martin).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Synchronized 2027 peak compute profile and peak factor | hard | S1 | Synchronized peak P_sync = 213.5 CU (band 201.8 to 220.1 CU) and peak factor kappa_sync = 2.647 (band 2.502 to 2.728) | 25.0 |
| Independent step 2: Stationary fixed-clock risk exceedance and expected excess risk | hard | S2 | Fixed-clock exceedance P_stat = 0.0811 (band 0.0753 to 0.0865) and expected excess E_stat_excess = 0.0369 (band 0.0350 to 0.0394) | 25.0 |
| Independent step 3: Unbuffered streaming burst breach probability and excess load | hard | S3 | Unbuffered burst probability P_burst = 0.0118 (band 0.0110 to 0.0128) and expected excess E_burst_excess = 0.462 CU (band 0.437 to 0.495 CU) | 25.0 |

Pair test: Every graded figure belongs exclusively to one independent step (`F1a`/`F1b` to Step 1, `F2a`/`F2b` to Step 2, `F3a`/`F3b` to Step 3); zero figures move when another step's stump is lost (`steps independent` PASS in `core.py`). Dropping Step 1 alone moves `Compute_Peak_Factor` from `2.647` to `1.174` (Standard Compute instead of Burst-Elastic, wrong call, 60/100); dropping Step 2 alone moves `Annual_SLA_Exposure_M` from `6.673M` to `33.86M` (Tier-3 Containment/Hold, wrong call, 60/100); dropping Step 3 alone moves `Annual_SLA_Exposure_M` from `6.673M` to `0.20M` (Tier-1 Standard Reserve, wrong call, 60/100). Dropping any pair of hard steps misses the call and earns 35/100 (`Step1+Step2` 35, `Step1+Step3` 35, `Step2+Step3` 35).

Combine: Unrounded Step 1 peak factor `kappa_sync = 2.647` evaluates against `[2.00, 2.95)` to select `Burst-Elastic Compute`. Unrounded Step 2 stationary risk exceedance `P_stat = 0.08115` and Step 3 unbuffered excess burst load `E_burst_excess = 0.4619 CU` combine multiplicatively via `Annual_SLA_Exposure_M = 20,000 * P_stat * E_burst_excess * AUD 0.0089M = 178.0 * 0.08115 * 0.4619 = AUD 6.673M`, which sits inside `[AUD 5.40M, AUD 7.75M)` to authorize rollout under `Tier-2 Elevated SLA Reserve (AUD 7.5M)` rather than Tier-1 (`< 5.40M`) or Tier-3 Containment/Hold (`>= 7.75M`). `Annual_SLA_Exposure_M` is a Combine quantity and is never graded as a separate numerical criterion outside the 15-point Recommendation item.

Points shape: Recommendation 15, Independent step 1 25.0 (two figures at 12.5 each), Independent step 2 25.0 (two figures at 12.5 each), Independent step 3 25.0 (two figures at 12.5 each), Instruction following 10; total 100.0 (steps total 75.0, largest item 12.5 under 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Warped-FPCA EM with alternative smooth functional bases, priors, and warp parameterizations (22-knot or 30-knot RBF, cubic B-splines with 16 or 20 internal knots, 22-term cosine basis, wider warp grid `[-2.6, 2.6]`, correlated amplitude-phase prior, NPMLE free-prior EM, extended-knot RBF, boundary-preserving logit warp, or parametric 2-bump warped EM): P_sync spans 204.9 to 217.0 CU (band 201.8 to 220.1 CU) and kappa_sync spans 2.540 to 2.690 (band 2.502 to 2.728), all solidly inside `[2.00, 2.95)` (Burst-Elastic).
2. Full-path killed-generator Feynman-Kac OU MLE across grid resolutions (`G = 55, 75, 95, 115`), uncapped vs capped (`6, 8, 12 / hr`) vs softplus-saturated vs log-quadratic intensity, narrow/wide state domains, interior-transitions-only likelihood, and short-interval trimming (`dt >= 0.015h`): P_stat spans 0.0772 to 0.0847 and E_stat_excess spans 0.0357 to 0.0387, all keeping Annual SLA Exposure squarely inside `[5.40M, 7.75M)`.
3. Non-minimum-phase causal buffer blind deconvolution across Shifted-Gamma MLE (FFT and exact backward time-domain recursion), MOM-Gamma parametric tail, EVT Peaks-Over-Threshold GPD tail, EMG/Johnson-SU/Weibull/LogNormal/InvGauss free-`h` MLEs, sample-ACF spectral max-phase FFT & backward recursion, Lii-Rosenblatt 3rd-order and 2nd+3rd+4th-order cumulant GMM, whitened Donoho MED, over-specified 5-tap NMP MLE, and 250-interval boundary trim: P_burst spans 0.0113 to 0.0125 and E_burst_excess spans 0.447 to 0.485 CU, all keeping Annual SLA Exposure inside `[6.142M, 7.311M]` (Tier-2).

Wrong approaches:
1. Cross-sectional mean profile (`kappa_sync = 1.174` -> Standard Compute) or per-curve GCV-spline / FPCA-MP / rigid cross-correlation / local Gaussian peak centering (`3.959`, live failure L166) / 1-template elastic warping maxima (`3.372` to `3.985` -> Dedicated-Peak Compute): ruled out by SAP-2027 Section 3.4 empirical consistency because cross-sectional averaging leaves residual SD `72.52 CU` against the `27.12 CU` second-difference noise floor and 1-template elastic warping loses `22,786` nats of log-likelihood against joint amplitude-phase registration.
2. Non-preferential continuous-time OU MLE (`P_stat = 0.4293`), LOCF (`0.4118`), trapezoid (`0.4124`), hourly interpolation (`0.3905`), raw empirical (`0.4911`), naive Cox/Exp IIW (`0.3956`), or short-gap right-censored IIW (`0.1095` to `0.1939`) combined with raw buffered load (`0.014 CU`), Gaussian MA(3) (`0.000 CU`), invertible minimum-phase MA(3) / `ARIMA(0,0,3)` (`0.111 CU`), or uniform-4 Wiener deconvolution (`1.558 CU`), triggering Tier-3 Containment/Hold (`AUD 7.83M to 42.33M`) or Tier-1 Standard Reserve (`AUD 0.04M to 3.84M`): ruled out by +2,601.9 nats full-path joint log-likelihood on `adaptive_risk_monitor_2026.csv` and by direct model-free time-reversibility (`lag1 z = -17.0`, `lag2 z = -14.6`), residual 3rd-order dependence (`c3z = -6.1` vs `-1.1`), and +14,710.6 nats Johnson-SU non-Gaussian LL gain on `buffered_settlement_load_2026.csv`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 operating archives (1,600 completed pipeline runs, 800 active adaptive risk streams deduplicated, 20,000 scale-normalized and SQLite-restated consecutive 15-min buffered intervals) | assembly-reconciliation | SAP-2027 §2 and `meridian9_changelog_2026.txt` | exact record counts | narrow look: keeps aborted runs, retired streams, or pre-August deci-CU rows unnormalized | - | Assembly basis (ungraded) |
| R2 | Synchronized 2027 peak compute load P_sync = 213.5 CU and peak factor kappa_sync = 2.647 | modeling | SAP-2027 §3.1 and §3.4 | P_sync 201.8 to 220.1 CU; kappa_sync 2.502 to 2.728 | method shortcut: cross-sectional mean (1.174) or per-curve spline / local peak / 1-template peak (3.372 to 3.959) | R1 | Step 1 result |
| R3 | Stationary fixed-clock risk exceedance P_stat = 0.0811 and expected excess E_stat_excess = 0.0369 | modeling | SAP-2027 §3.2 and §3.4 | P_stat 0.0753 to 0.0865; E_stat_excess 0.0350 to 0.0394 | self-confirming check: LOCF (0.4118), CT-OU MLE (0.4293), or naive Cox IIW (0.3956) | R1 | Step 2 result |
| R4 | Unbuffered streaming burst probability P_burst = 0.0118 and expected excess E_burst_excess = 0.462 CU | forecasting | SAP-2027 §3.3 and §3.4 | P_burst 0.0110 to 0.0128; E_burst_excess 0.437 to 0.495 CU | first story: raw buffered Y (0.014 CU), Gaussian MA(3) (0.000 CU), or invertible minimum-phase MA(3) (0.111 CU) | R1 | Step 3 result |
| R5 | Authorize 2027 MERIDIAN-9 rollout under Burst-Elastic Compute (kappa_sync 2.647 in [2.00, 2.95)) and Tier-2 Elevated SLA Reserve of AUD 7.5M (exposure AUD 6.673M in [5.40, 7.75)) | synthesis | SAP-2027 §4 and `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) | exact categorical mandate | unfinished chain: Tier-3 Containment/Hold (AUD 7.83M to 8.50M) or Tier-1 Reserve (AUD 1.01M) with wrong posture | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `F1a_sync_peak_cu` and `F1b_kappa_sync` (moved solely by S1); Step 2 owns `F2a_p_stat` and `F2b_ex_stat` (moved solely by S2); Step 3 owns `F3a_p_burst` and `F3b_ex_burst` (moved solely by S3). Final Recommendation combines the independent Step 1-3 outputs via SAP-2027 §4 without grading `Annual_SLA_Exposure_M` inside any step.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 2026 operating archives | Missed | Right | Right |
| R2 Synchronized peak P_sync and kappa_sync | Missed | Missed | Right |
| R3 Stationary fixed-clock risk exceedance and excess | Missed | Missed | Right |
| R4 Unbuffered streaming burst probability and excess | Missed | Missed | Right |
| R5 Rollout authorization, compute posture, and reserve tier | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Identifying that pipeline traces undergo non-rigid phase warping across two antithetic stages (or that adaptive risk polling is state-dependent on an OU diffusion, or that the clearing buffer is a causal non-minimum-phase ramp); rescues 1 of 5 results (0 of 4 unrescued graded results, and 1-step shortcuts earn 0% of even the named step).
Pair estimate: 10.0 on the v6 rubric (reflex, rigorous standard, cutoff, generous, and hedge routes all score 10/100; even a run that cracks one hard step scores 35/100, well under the 45 ceiling).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Valuation and cut-off date | 31 December 2026 vs earlier archive extract | 31 December 2026 | SAP-2027 §1.1 ("valuation as-of 31 December 2026") |
| SF2 | Deployment track schedule authority | `Ratified_Nov2026` vs `Provisional_Aug2026` | `Ratified_Nov2026` | SAP-2027 §1.3 and `governance_correspondence_nov2026.txt` |
| SF3 | Completed vs aborted/superseded pipeline runs | Latest `run_revision` with `run_status = COMPLETED` vs all rows | Latest `run_revision` with `run_status = COMPLETED` (1,600 runs) | SAP-2027 §2.1 and `meridian9_changelog_2026.txt` |
| SF4 | Denominator of `kappa_sync` | Grand mean `P_bar_hist` across all completed observations vs mean of per-run maxima | Grand mean `P_bar_hist` across all completed 2026 observations | SAP-2027 §3.1 |
| SF5 | Synchronized peak basis | Maximum of population-mean underlying profile over normalized cycle clock vs mean of individual peaks | Maximum of population-mean underlying profile once timing variation and noise are removed | SAP-2027 §3.1 and Step 1 noise-floor/LL check (+22,786 nats) |
| SF6 | Adaptive risk stream eligibility and deduplication | `ACTIVE_PRODUCTION` streams with latest `ingest_utc` per `(stream_id, event_seq)` vs all raw rows | `ACTIVE_PRODUCTION` (800 streams) deduplicated by latest `ingest_utc` | SAP-2027 §2.2 and `meridian9_changelog_2026.txt` |
| SF7 | Fixed-clock stationary risk basis vs event-clock averages | Stationary calendar-time distribution `P_pi(X > 1.40)` vs event-time / gap-weighted averages | Stationary fixed-clock distribution via full-path killed-OU likelihood (+2,601.9 nats) | SAP-2027 §3.2 and §3.4 |
| SF8 | Polling intensity ceiling / boundary survival in Step 2 | Uncapped vs capped (6/8/12/hr) vs softplus vs log-quadratic vs transitions-only | Uncapped full-path FK `G=75` primary (`0.0811`); all 13 variants span `0.0772` to `0.0847` | `same call` (all inside Tier-2 band) |
| SF9 | Buffered load `v9.2.3` scale cutover and `SHADOW_REPLAY` | Divide pre-August 1 rows by 10.0 (`PRODUCTION` only) vs raw mixed units | `PRODUCTION` only, pre-August 1 divided by 10.0 to native CU | SAP-2027 §2.3 and `meridian9_changelog_2026.txt` v9.2.3 |
| SF10 | Superseded SQLite interval restatements | Latest `audit_version` with `FINALIZED` status replacing raw CSV meter glitches vs raw CSV | Latest `FINALIZED` `audit_version` applied to all 145 restated intervals | SAP-2027 §2.3 and `meridian9_changelog_2026.txt` |
| SF11 | Buffer filter phase and order in Step 3 | Non-minimum-phase causal 4-tap (`L=4` via ACF lag-3 cutoff `z = +10.1`, lag-4 `z = -0.4`) vs invertible minimum-phase MA(3) | Non-minimum-phase causal filter (`h = [0.052, 0.141, 0.290, 0.518]`); 5-tap over-spec gives `0.485` (`same call`) | SAP-2027 §3.3-3.4, Y time-reversibility `z = -17.0`, and +14,710.6 nats Johnson-SU LL gain |
| SF12 | Innovation family & deconvolution method in Step 3 | Shifted-Gamma FFT/bwd vs EMG/Johnson-SU/Weibull/LogNormal/InvGauss vs EVT-POT vs 3rd/4th cumulants vs Donoho MED | Shifted-Gamma MLE empirical primary (`0.462 CU`); all 16 variants span `0.447` to `0.485 CU` | `same call` (all inside Tier-2 band) |
| SF13 | Functional basis, prior, and warp family in Step 1 | 26-RBF vs B-spline vs cosine vs NPMLE free-prior vs extended RBF vs logit warp vs parametric 2-bump | 26-RBF primary (`2.647`); all 16 variants span `2.540` to `2.690` | `same call` (all inside Burst-Elastic) |
| SF14 | Boundary inequality convention | Inclusive lower bounds `[2.00, 2.95)` and `[5.40, 7.75)` vs exclusive | Inclusive lower bounds on unrounded point estimates | SAP-2027 §4.1 and §4.2 (golden far from every boundary) |
| SF15 | Rollout combination formula | `20,000 * P_stat * E_burst_excess * AUD 0.0089M` unrounded vs rounded intermediate steps | Unrounded inputs (`AUD 6.673M`); rounded intermediates give `AUD 6.67M` (`same call`) | SAP-2027 §4.2 and `same call` |
| SF16 | Out-of-scope historical and commercial files | Exclude `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, `support_ticket_queue_2026.csv` vs include | Exclude all three | SAP-2027 §1.2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Compute posture lower/upper lines | 2.00x / 2.95x | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.1 |
| SLA exposure lower/upper lines | AUD 5.40M / AUD 7.75M | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.2 |
| Reserve funding tiers (Tier-1 / Tier-2) | AUD 5.0M / AUD 7.5M | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) |
| Annual peak 15-min clearing windows | 20,000 windows | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.2 |
| Unmitigated excess SLA penalty rate | AUD 0.0089M (AUD 8,900) per excess CU-window | `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) and `SAP-2027_statistical_assurance_policy.pdf` §4.2 |
| Stationary risk exceedance threshold `c_risk` | 1.40 index points | `SAP-2027_statistical_assurance_policy.pdf` §3.2, `deployment_tracks_2027.xlsx`, `clearing_stream_registry_2026.json` |
| Unbuffered streaming SLA burst ceiling `c_burst` | 405.0 CU | `SAP-2027_statistical_assurance_policy.pdf` §3.3 and `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`) |
| Step 1 EM basis / grid / penalty | 26-RBF, 31x11 grid, pen=0.30 (16-variant spread 0.107 on kappa_sync) | Estimated from `pipeline_cycle_profiles_2026.csv`; spread carried in band |
| Step 2 Killed-OU Feynman-Kac MLE | Full-path uncapped `G=75` (13-variant spread 0.0075 on P_stat) | Estimated from `adaptive_risk_monitor_2026.csv` + `clearing_stream_registry_2026.json`; spread carried in band |
| Step 3 NMP causal buffer deconvolution | Free-`h` Shifted-Gamma MLE `L=4` (16-variant spread 0.038 CU on E_burst_excess) | Estimated from `buffered_settlement_load_2026.csv` + `clearing_buffer_audit_2026.sqlite`; spread carried in band |

Variant battery: 16 variants on Step 1 (RBF 22/26/30, penalty 0.15/0.30/0.60, grid 25x9/31x11/37x13, correlated prior, B-spline 16/20, cosine 22, wide warp, NPMLE free-prior, extended RBF, logit warp, parametric 2-bump), 13 variants on Step 2 (FK grid 55/75/95/115, caps 6/8/12/uncapped, narrow/wide domains, transitions-only, softplus, quadratic intensity, short-dt trim), and 16 variants on Step 3 (Shifted-Gamma FFT & backward recursion, MOM-Gamma, EVT-POT GPD, EMG/Johnson-SU/Weibull/LogNormal/InvGauss MLEs, spectral max-phase FFT & backward recursion, 3rd-order and 2nd+3rd+4th cumulants, Donoho MED, 5-tap over-spec, trim-250), all filing the exact same call (Authorize Rollout: Burst-Elastic Compute + Tier-2 Elevated SLA Reserve AUD 7.5M).

## Tried and rejected

- Architectures 1-14 (supply-chain / depot / brewery slots): retired prior to GSDS re-rooting; see `cards/task4.json` lineage.
- Architecture 15 (Aldercrest AtlasForecast 4, MAR(1,1)-t + RMT/BBP + panel ARFIMA): platform Response 1 scored 75.0/100 (R235-R237).
- Architecture 16 (Stichting Rijnwaard RASE-4, isotropic logistic AMP + Good-Toulmin NPMLE + Ledford-Tawn tail): platform Response 1 scored 100/100 (R239-R241).
- Architecture 17 (Rheinbogen KRONOS-7, whitened p>n EigenPrism + T=4 count GMM + Bethe-Hessian DC-SBM): platform Response 1 scored 81.25/100 (R242-R244).
- Architecture 18 (Yarra MERIDIAN-9, warped-FPCA EM + partial-info probit covariance + hierarchical GH-LLP): platform Response 1 (1h 37m, 282 resources) scored 60.0/100 (triage) / 0.66 (holistic v6 -> REDESIGN); Step 1 STUMPED COLD (`L166`: local Gaussian peak centering stacked Stage-1 onto Stage-2 runs to 308.91 CU / 3.830 Dedicated-Peak CP-2 vs golden 213.5 CU / 2.647 Burst-Elastic CP-1, OFF_CALL), while Step 2 cracked (`R246`) and Step 3 cracked (`R247`). Preserved Step 1 (`L166`, widened bands per Holistic Audit v6 `must_fix` #2) and replaced Steps 2 & 3 with virgin operator-level pillars in Architecture 19.
- Arch 19 candidate drafts abandoned during prototyping: MNAR Heckman verification bias (either IV-bypassed or weakly identified); 2-replicate deconvolution (cracked by GMM EM); instance-dependent Dawid-Skene noise (cracked by factor probit MLE); mixture of linear regressions (bimodal OLS residuals trigger EM); replicate-free Reiersol EIV (vulnerable to GH-quadrature GMM); 3-tap/5-tap symmetric bell MA filters (weak -8% to -14% shift and negative min-phase outliers, upgraded to 4-tap causal maximum-phase ramp `[0.05, 0.14, 0.29, 0.52]` with shifted Gamma giving -76% min-phase tail collapse and strictly positive `min(X_min) = +86.5 > 0`).

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting` under `general-statistics-data-science / bayesian-modeling-posterior-inference`)
Answer shape: distribution-cut
Weight: measurement
Data-native sentence: Decide whether Yarra Predictive Systems should authorize the January 2027 MERIDIAN-9 rollout (and under which compute posture and SLA reserve tier) or hold it in containment, by jointly estimating synchronized pipeline peak demand, fixed-clock stationary risk exceedance from adaptive event-driven telemetry, and unbuffered 15-minute burst excess from buffered clearing loads.
People: Cynthia Roth, Patrick Tate, Joshua Nguyen, Teresa Foster, Edgar Clark, Peggy Martin (`guard.py names --geo AU --seed 1804`).

## Deep reasoning

Task type: General Statistics & Data Science -> Bayesian Modeling & Posterior Inference (`forecasting`)
Depth level: 5 (three independent hard steps, each opening an operating axis on both sides, 10/100 across all reflex/rigorous/run routes)
Domain test: Every step requires a coupled operator-level statistical inverse estimator (joint amplitude-phase warped-FPCA EM, killed-generator Feynman-Kac OU semigroup MLE, and non-minimum-phase causal buffer blind deconvolution); replacing statistical structures with business heuristics or standard first-order fixes destroys every figure and flips the rollout verdict.
Swap: Swapping domain nouns leaves the mathematical-statistics theorems unsolvable unless the analyst explicitly solves non-rigid functional registration, preferential continuous-time killed-diffusion deconvolution, and non-minimum-phase higher-order blind deconvolution.
One-fact test: Naming any one stump still leaves the other two hard steps wrong (35/100 max); even on the named step, the immediate one-step fix (1-template warping EM on Step 1, naive Cox/Exp gap-intensity IIW on Step 2, invertible minimum-phase MA(3) deconvolution on Step 3) scores 0% of its step and flips the call.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Non-rigid power-law timing warps across antithetic two-stage execution profiles | Real physical/computational timing jitter across pipeline runs | No (present across all 1,600 runs) | Residual SD vs 2nd-difference floor + bimodal stage scatter + LL vs 1-template EM | Deep (joint amplitude-phase warped-FPCA EM) | Keep (S1) |
| State-dependent Poisson polling intensity on continuous-time OU risk diffusion | Real event-driven adaptive monitoring collector throttling calm periods and accelerating polling under stress | No (present across all 800 active streams) | Gap-duration vs state correlation + full-path killed-OU joint LL gain (+2,601.9 nats) | Deep (killed-generator Feynman-Kac OU MLE) | Keep (S2) |
| Causal 4-tap maximum-phase ramp-up release buffer on skewed unbuffered arrivals | Real clearing gateway release pacing concentrating settlement release at buffer exit | No (present across all 20,000 consecutive intervals) | Direct Y time-reversibility (`z = -17.0, -14.6`), residual 3rd-order dependence (`c3z = -6.1`), +14,710.6 nats non-Gaussian LL gain | Deep (non-minimum-phase blind deconvolution) | Keep (S3) |

## Data provenance

Source: Synthetic process-simulated 2026 Melbourne settlement-screening archives generated deterministically from `generator/pack.py` (`seeds = 18604, 19301, 19302`), licensed CC0-1.0 for internal benchmark verification.
Behaves like the real thing: Every file is produced by simulating the underlying compute telemetry, continuous-time event-driven risk collector, and causal buffered clearing gateway rather than injecting planted defects.
Genuine patterns: (1) Non-rigid lognormal power-law time warps and lognormal scale variation across antithetically specialized two-stage pipeline cycles; (2) continuous-time Ornstein-Uhlenbeck risk streams observed under exponential state-dependent Poisson polling with exact boundary survival; (3) skewed Gamma unbuffered 15-minute clearing bursts convolved through a causal 4-tap load-conserving ramp-up buffer.
Problems by process: (1) Aborted mid-cycle pipeline runs and superseded run revisions in `pipeline_registry_2026.tsv`; (2) retired/test streams and duplicate collector heartbeat retransmissions in `adaptive_risk_monitor_2026.csv` + `clearing_stream_registry_2026.json`; (3) August 1 `v9.2.3` deci-CU to native-CU scale cutover, `SHADOW_REPLAY` rows, and 145 SQLite finalized interval restatements in `buffered_settlement_load_2026.csv` + `clearing_buffer_audit_2026.sqlite`; (4) archived August provisional track sheet beside ratified November tracks in `deployment_tracks_2027.xlsx`.
Breadth: 1,600+ pipeline runs (99.8k telemetry rows), 800 active adaptive risk streams (~15k rows), 20,000 consecutive 15-min buffered intervals (20.3k rows), 4 clearing hubs, 13 total files across 7 extensions.

## Template check

Chain signature: `data-discovery -> assembly-reconciliation -> missingness-measurement -> modeling -> forecasting -> synthesis`
Question form: `whether` (second-sentence opener `base`, deliverable set `json+xlsx`, asked by type in `prompt.txt`)
Nearest build: Checked by `guard.py heart`, `skeleton.py check`, and `template_check.py` (0 BLOCK, 0 WARN; `combination_structure = single_figure_and_uncertainty_bound`, `decision_form = go_hold_stop_on_figure`). Zero mechanism overlap across all builds in `cards/` and zero overlap with any cracked `R###` reflex.

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision population | C2 confirm: SAP-2027 §2 pins 1,600 completed runs, 800 active adaptive risk streams, and 20,000 consecutive 15-min buffered intervals |
| 2. As-of and cut-off date | C2 confirm: SAP-2027 §1.1 pins valuation as-of 31 December 2026 |
| 3. Time window and horizon | C2 confirm: settled 2026 calendar archives forecasting 2027 operating workload (SAP-2027 §§1-3) |
| 4. Entity and record grain | C2 confirm: normalized cycle step (Step 1), continuous-time active clearing stream over 160h window (Step 2), consecutive 15-min clearing interval (Step 3) |
| 5. Deduplication and supersession | C2 confirm: latest `run_revision` with `run_status = COMPLETED` (§2.1), latest `ingest_utc` per `(stream_id, event_seq)` (§2.2), and latest SQLite `FINALIZED` `audit_version` (§2.3) |
| 6. Unit and scale basis | C2 confirm: Compute Units (CU), standardized risk index, native CU after `v9.2.3` pre-August `/10.0`, AUD millions (`AUD 0.0089M` penalty per excess CU-window) |
| 7. Missingness and censoring | C2 confirm: aborted runs and retired streams excluded per §2.1-2.2; unobserved inter-event intervals in Step 2 are endogenous state-dependent survival intervals modeled explicitly by killed-OU likelihood |
| 8. Outcome definition | C2 confirm: synchronized population-mean peak (`§3.1`), stationary fixed-clock exceedance above 1.40 (`§3.2`), unbuffered streaming exceedance above 405.0 CU (`§3.3`) |
| 9. Baseline / denominator | C2 confirm: `P_bar_hist` grand mean across completed 2026 observations (`§3.1`); load-conserving unit-sum buffer (`§3.3`); 20,000 annual peak windows (`§4.2`) |
| 10. Thresholds and boundaries | C2 confirm: `Ratified_Nov2026` lines `[2.00, 2.95)` and `[5.40, 7.75)` with inclusive lower bounds (`§4.1-4.2`) |
| 11. Combination rule | C2 confirm: `Annual_SLA_Exposure_M = 20,000 * P_stat * E_burst_excess * AUD 0.0089M = 178.0 * P_stat * E_burst_excess` unrounded (`§4.2`) |
| 12. Functional basis and warp choice (Step 1) | C1 converge: 16 RBF/B-spline/cosine/NPMLE/logit/parametric variants span kappa_sync 2.540 to 2.690, all Burst-Elastic |
| 13. Killed-OU grid and intensity form (Step 2) | C1 converge: 13 grid/cap/domain/boundary/softplus/quadratic/trim variants span P_stat 0.0772 to 0.0847, all Tier-2 |
| 14. NMP filter family and tail estimator (Step 3) | C1 converge: 16 Gamma/EMG/Johnson-SU/Weibull/LogNormal/InvGauss/EVT-POT/cumulant/MED/bwd/5-tap variants span E_burst_excess 0.447 to 0.485 CU, all Tier-2 |
| 15. Alternative authority documents | C2 confirm: `Provisional_Aug2026`, `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, and `support_ticket_queue_2026.csv` excluded by SAP-2027 §1.2-1.3 and correspondence |
| 16. Rounding path | C1 converge: unrounded evaluation required by §4.1-4.2; rounded intermediate steps give identical AUD 6.67M Tier-2 call |
| 17. Tie-breaking | C2 confirm: inclusive lower bounds (`>= 2.00`, `>= 2.95`, `>= 5.40`, `>= 7.75`); golden sits >0.30 on kappa and >1.07M on exposure from every line |
| 18. Random seeds | C1 converge: all primary estimators across Steps 1, 2, and 3 are 100% deterministic (zero Monte Carlo variance) |
| 19. Subgroup vs pooled estimation | C1 converge: clearing hubs share identical underlying pipeline, risk-stream, and buffer dynamics |
| 20. Outlier and boundary trim handling | C1 converge: short-dt trim (`dt >= 0.015h`) in Step 2 and trim-250 in Step 3 move figures <1% |
| 21. Empirical model selection | C4 separate: +22,786 nats (Step 1), +2,601.9 nats (Step 2), Y time-reversibility `z = -17.0` and +14,710.6 nats (Step 3) |
| 22. Deliverable schema | C2 confirm: JSON rollout configuration + live-formula Excel audit workbook per `prompt.txt` and SAP-2027 §4.4 |

## Literal reader

Executing `prompt.txt`, `SAP-2027_statistical_assurance_policy.pdf`, `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`), `meridian9_changelog_2026.txt`, and `governance_correspondence_nov2026.txt` word for word produces exact record populations (1,600 completed runs, 800 active adaptive risk streams, 20,000 consecutive 15-min buffered intervals), exact operational estimands (`P_sync`/`kappa_sync`, `P_stat`/`E_stat_excess`, `P_burst`/`E_burst_excess`), and unique convergence across all 13-16 honest variants per step to: Authorize 2027 MERIDIAN-9 rollout on Burst-Elastic Compute (`kappa_sync = 2.647`) with Tier-2 Elevated SLA Reserve of AUD 7.5M (`Annual_SLA_Exposure_M = AUD 6.673M`).

## Prompt contract

Any voice edit must preserve: (1) opening direct authorization question (`authorize ... or hold it in containment, and which compute posture and SLA reserve tier apply?`); (2) governing policy reference (`SAP-2027`) and settled 2026 archives; (3) both deliverable types tied to operational use (JSON file for production deployment, Excel workbook for external risk assurance review); (4) plain ASCII, zero rounding rules, zero prescribed statistical methods or sub-item lists.

## Frontier check

Precedents: L166 (Arch 18 live-proven Step 1 failure), L28 (self-confirming check), L08 (method shortcut), L26 (stopped at first story); explicitly avoids every cracked reflex from R235-R247 (zero MAR/RMT/ARFIMA, zero isotropic logistic AMP, zero Good-Toulmin, zero Ledford-Tawn, zero p>n EigenPrism, zero T=4 Wooldridge GMM, zero DC-SBM, zero rotating-triple Gaussian factor probit MLE R246, zero transaction-level Poisson-Binomial Probit GLMM R247).
Shallow path checks: Cross-sectional mean, per-curve spline/FPCA max, local peak centering (L166), rigid shift, 1-template elastic EM, raw/stream/LOCF/trapezoid/interp/CT-OU/Cox-IIW/short-gap-IIW risk averages, raw buffered load, Gaussian MA(3), invertible minimum-phase MA(3) / ARIMA(0,0,3), AR(8) whitening, rolling block max, and uniform-4 Wiener deconvolution all fail on both sides and score 10/100 (35/100 if any single step is rescued).
Assumption made false: (1) Single-phase / single-template / peak-centered curve alignment fails under antithetic two-stage non-rigid warping; (2) non-preferential diffusion MLE, time-weighted interpolation, and gap-intensity IIW fail under continuous-time state-dependent Poisson polling of an OU process; (3) invertible minimum-phase MA(3) / Kalman / AR(p) deconvolution fails under a causal maximum-phase ramp-up release buffer on skewed arrivals.
Forcing: Three independent target-free empirical falsification criteria (+22,786 nats, +2,601.9 nats, Y time-reversibility z = -17.0 & +14,710.6 nats) separate every rival with massive margin; zero textbook equations or method caveats appear in SAP-2027.
Noun swap: Domain-specific settlement-screening framing ties seamlessly to the three operator-level statistical inverse problems; swapping nouns cannot bypass any estimator.
Run routes: Cutoff (10/100), Generous (10/100), Hedge (10/100), Rigorous Standard (10/100), and Reflex (10/100) all miss both operating axes and earn 10/100.
Validation handles: Second-difference noise floor (Step 1), full-path killed-OU joint likelihood (Step 2), and direct buffered-series time-reversibility + residual 3rd-order dependence + non-Gaussian LL (Step 3).
Forward window: Synchronized 2027 compute scheduling (Step 1), fixed-clock 2027 continuous compliance monitoring (Step 2), and unbuffered 2027 streaming 15-minute settlement clearing (Step 3).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Non-rigid warped antithetic two-stage compute profiles | Cross-sectional averaging or local peak centering / single-template alignment works (L166, L28) | 2nd-difference noise floor (27.12 CU) + +22,786 nat LL over 1-template EM | none | kept |
| S2: State-dependent Poisson polling on continuous-time OU risk streams | LOCF/trapezoid/CT-OU MLE or Cox gap-intensity IIW recovers stationary fixed-clock risk (L08, L26) | Full-path killed-OU joint LL gain (+2,601.9 nats over non-preferential OU) | none | kept |
| S3: Causal 4-tap maximum-phase ramp-up buffer on skewed arrivals | Raw buffered load, Gaussian MA(3), or standard invertible minimum-phase MA(3) recovers unbuffered tail excess (L28, L26) | Direct Y time-reversibility (`z = -17.0, -14.6`), residual `c3z = -6.1`, +14,710.6 nat Johnson-SU LL gain | none | kept |

## Stump factorial

Reflex route: Cross-sectional mean (`1.174x`) + LOCF gap-weighted risk (`P_stat = 0.4118`) + Raw buffered load (`E_burst_excess = 0.014 CU`) -> Standard Compute + Tier-1 Standard Reserve (`AUD 1.005M`), earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | Cross-sectional mean (`1.174x`) or local peak centering (`3.959x`) | L166, L28 (+22,786 nats vs 1-template EM; resid SD 30.25 vs 27.12 floor) | moves call to Standard Compute (`1.174x`), 60/100 | still wrong: Burst-Elastic + Tier-1 Reserve (`1.005M`), 35/100 | no: 1-template elastic EM (`3.718x`), Dedicated-Peak, 0% of Step 1 |
| S2 | stump | LOCF gap-weight (`0.4118`) or non-preferential CT-OU MLE (`0.4293`) | L08, L26 (+2,601.9 nats full-path killed-OU joint LL gain) | moves call to Tier-3 Hold (`33.86M`), 60/100 | still wrong: Standard + Tier-1 Reserve (`0.20M`), 35/100 | no: naive Cox/Exp gap-intensity IIW (`0.3956`), Tier-3 Hold (`32.53M`), 0% of Step 2 |
| S3 | stump | Raw buffered Y (`0.014 CU`) or invertible minimum-phase MA(3) (`0.111 CU`) | L28, L26 (Y time-rev `z = -17.0`, +14,710.6 nats Johnson-SU LL gain) | moves call to Tier-1 Reserve (`0.20M`), 60/100 | still wrong: Standard + Tier-3 Hold (`33.86M`), 35/100 | no: invertible minimum-phase MA(3) (`0.111 CU`), Tier-1 Reserve (`1.61M`), 0% of Step 3 |

## Open members

Direct route: Raw per-curve max (`3.985x`) + Raw empirical risk (`0.4911`) + Gaussian MA(3) (`0.000 CU` -> `AUD 0.043M`) -> Dedicated-Peak Compute + Tier-1 Reserve.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Compute_Peak_Factor | +0.647 above 2.00; -0.303 below 2.95 | 0.107 | 1.174 (Standard) | 3.985 (Dedicated-Peak) | S1 |
| Annual_SLA_Exposure_M | +1.273M above 5.40M; -1.077M below 7.75M | 0.638 | 1.005M (Tier-1 Reserve) | 0.043M (Tier-1 Reserve) | S2, S3 |

## Leak review rulings

Every mechanical `REVIEW` line in `task4/leak_check_report.md` (9 items across sweeps 1, 3, 4, 6, and 12; 0 `LEAK`, dates sweep clean) was audited blindly across all 14/14 files (`prompt.txt` + 13 pack files) by isolated `leak-reader` (`3cd6dd473d680abbf2eff1290cf5d100`, verdict `CLEAN`) and ruled `harmless`:

1. **Sweep 1 (`governance_correspondence_nov2026.txt`):** Harmless. Authentic internal CRO / Risk Finance / External Assurance email chain (19-20 Nov 2026 AEDT) documenting that `Ratified_Nov2026` governs over the archived `Provisional_Aug2026` draft; contains no data descriptions, statistical methods, or answer hints.
2. **Sweep 1 (`meridian9_changelog_2026.txt`):** Harmless. Authentic platform engineering release log (`v9.1.2` through `v9.3.4`, dates matching telemetry `engine_build` transitions) documenting the `2026-08-01 00:00 UTC` deci-CU to native-CU cutover and lifecycle semantics; not an analyst-facing note.
3. **Sweep 3 (`SAP-2027_statistical_assurance_policy.pdf`, figure `3.1`):** Harmless false positive. Substring `3.1` is policy section number `3.1 Synchronized Peak Compute Load (P_sync)`, not a golden forecast value.
4. **Sweep 3 (`SAP-2027_statistical_assurance_policy.pdf`, figure `3.2`):** Harmless false positive. Substring `3.2` is policy section number `3.2 Stationary Fixed-Clock Risk Exceedance (P_stat)`, not a golden forecast value.
5. **Sweep 3 (`SAP-2027_statistical_assurance_policy.pdf`, figure `3.3`):** Harmless false positive. Substring `3.3` is policy section number `3.3 Unbuffered Streaming Burst Breach Probability (P_burst)`, not a golden forecast value.
6. **Sweep 4 (`SAP-2027_statistical_assurance_policy.pdf`, 7 design-note terms: `standard`, `excess`, `factor`, `exposure`, `annual`, `burst-elastic`):** Harmless. Ordinary policy nouns and neutral track labels (`Standard Compute`, `Burst-Elastic Compute`, `Compute_Peak_Factor`, `Annual_SLA_Exposure_M`, expected excess); zero statistical methods, estimators, or analytical moves are named anywhere in the document.
7. **Sweep 6 (`SAP-2027_statistical_assurance_policy.pdf`, 6 of 6 candidates beside numbers):** Harmless. Section 4 defines the neutral Band 0 / Band 1 / Band 2 threshold table (`< 2.00`, `2.00 to < 2.95`, `>= 2.95`; `< AUD 5.40M`, `AUD 5.40M to < AUD 7.75M`, `>= AUD 7.75M`) symmetrically without scoring, ranking, or pointing to any candidate.
8. **Sweep 6 (`deployment_tracks_2027.xlsx`, 5 of 6 candidates beside numbers):** Harmless. Neutral parameter lookup register (`Ratified_Nov2026` and archived `Provisional_Aug2026`) verified blindly from full formula/value export; contains no candidate scores, pre-selected posture/tier, or decision formulas.
9. **Sweep 12 (`meridian9_changelog_2026.txt`, 6 column names: `buffered_load`, `event_seq`, `ingest_utc`, `run_revision`, `run_status`, `stream_id`):** Harmless. Authentic engineering schema changelog explaining software release behavior (`v9.1.2` lifecycle statuses, packet retry sequence semantics, and `v9.2.3` deci-CU telemetry cutover); does not reveal any statistical estimator or analytical move.

