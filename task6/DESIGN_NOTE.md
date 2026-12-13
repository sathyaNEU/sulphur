# task6: Schelde Procesinstallaties NV 2027 quarterly severe-breach covenant compliance forecast

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| 2027-Q1 | 2.4 | 1.119 | 0.115 | 6.709 | 5.864 | 4.221 | S1 |
| 2027-Q2 | 2.4 | 1.96 | 0.0772 | 8.289 | 7.737 | 5.253 | S3 |
| 2027-Q3 | 2.4 | 1.735 | 0.0998 | 7.078 | 10.26 | 4.094 | S2 |
| 2027-Q4 | 2.4 | 3.859 | 0.171 | 6.982 | 17.39 | 3.841 | forced |

| Run route | Call | 2027-Q1 | 2027-Q2 | 2027-Q3 | 2027-Q4 |
|---|---|---|---|---|---|
| calibrated | wrong | 1.304 | 1.882 | 1.317 | 1.189 |
| cutoff | wrong | 4.09 | 5.251 | 5.886 | 10.65 |
| generous | wrong | 5.916 | 7.928 | 7.251 | 8.281 |
| hedge | wrong | 5.864 | 7.737 | 10.26 | 17.39 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| P1_Q1 | Step1 | 6.788 | 6.652 to 7.315 | moves | - | - | lost |
| P1_Q2 | Step1 | 11.67 | 11.57 to 12.02 | moves | - | - | lost |
| P1_Q3 | Step1 | 18.89 | 18.63 to 19.99 | moves | - | - | lost |
| P1_Q4 | Step1 | 83.1 | 82.23 to 83.57 | moves | - | - | lost |
| L2_Q1 | Step2 | 1.124 | 1.11 to 1.141 | - | moves | - | lost |
| L2_Q2 | Step2 | 1.047 | 1.033 to 1.07 | - | moves | - | lost |
| L2_Q3 | Step2 | 0.5352 | 0.5253 to 0.5504 | - | moves | - | lost |
| L2_Q4 | Step2 | 0.3273 | 0.3208 to 0.3432 | - | moves | - | lost |
| P3_Q1 | Step3 | 5.241 | 4.456 to 5.545 | - | - | moves | lost |
| P3_Q2 | Step3 | 5.725 | 5.318 to 5.909 | - | - | moves | lost |
| P3_Q3 | Step3 | 6.13 | 5.683 to 6.303 | - | - | moves | lost |
| P3_Q4 | Step3 | 5.067 | 4.739 to 5.258 | - | - | moves | lost |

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
| cutoff run route | wrong | 22 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task6
```

Unobserved part: Four quarterly 2027 annualized severe-breach exposure figures E_q = 280.0 * lambda_q * p_vuln,q * p_surge,q (EUR M, N = 2,500 active skids x EUR 112,000 per severe shutdown) against the EUR 2.40M covenant ceiling. No archive observes true field core embrittlement Y (only paired lab bench Y, Z1, Z2 and field inline Z1, Z2 exist), no archive observes 2027 steady-state preventive seal-replacement failure rates under the four quarterly intervals T_PM,q = 720, 480, 165, 110 days (only 2022-2026 run-to-failure recurrent lifetimes exist), and no archive observes isolated active incremental thermal surges S (only idle ambient drift B and active total rise W = S + B exist).
Instruments: (1) SQLite laboratory destructive certification bench (3,184 paired Y, Z1, Z2, wall thickness records) plus 40,158 pre-campaign dual-sensor field inspections (raw Z threshold files Q1 19.2%, Q2 23.9%, Q3 29.0%, Q4 70.9% and direct E_q = 5.86, 7.74, 10.26, 17.39 EUR M); (2) 5-year complete right-censored recurrent seal-replacement archive across 2,500 skids (~16,900 spells, flat empirical RTF ignores preventive truncation); (3) 29,925 idle ambient circulation records in TSV plus 40,196 active thermal telemetry records (and 947 outage rows) in CSV (raw covariate-adjusted background subtraction leaves ambient variance inside S_hat and overstates p_surge by +65% to +85%).
Referee: Observable composite archive-closure check (observes_target = false) combining Step 1 2D field-sensor mean and covariance push-forward error (golden 0.182 vs discriminative OLS 2.103, discriminative logit 2.067, algebraic inverse 2.787), Step 2 within-skid consecutive-failure Spearman rank correlation (observed 0.520, golden 0.546 vs non-frailty 0.014), and Step 3 active residual third-cumulant skewness closure (golden mean error 0.03 vs Gaussian deconvolution error 0.39); composite error golden 0.0631 vs rivals S1_only 0.207, S2_only 0.506, S3_only 0.386, rigorous 1.10, calibrated 1.10, generous 1.17 (3.3x to 18.5x separation).
Strongest standard route: Per open member (2027-Q1, 2027-Q2, 2027-Q3), the rigorous standard route (bench-CV quadratic logistic calibration on Step 1, first-spell covariate-adjusted Burr XII renewal on Step 2, covariate-adjusted background subtraction on Step 3) files 4.221, 5.253, 4.094, 3.841 EUR M (all four quarters breaching, 10/100), refuted by all three observable closure checks (1.10 vs 0.0631).
Said out loud: S1: "Invert the forward 2-sensor measurement kernel from the laboratory bench instead of fitting a discriminative calibration regression of Y on Z" -> leaves 4 dependent steps (conformation of FW-3.2 scaling, forward 2D GLS covariance estimation, target marginal noise-variance deconvolution, tail probability integration; algebraic GLS plug-in keeps 0% of Step 1 and flips Q1-Q3 above 2.40M). S2: "Model recurrent seal lifetimes per skid rather than treating spells as independent marginal draws" -> leaves 4 dependent steps (joining skid covariates, joint shared-frailty survival MLE, frailty-distribution integration of conditional per-skid renewal rates across 2,500 skids; pooled Burr XII keeps 0% of Step 2 and flips Q3 above 2.40M). S3: "Deconvolve the active thermal increment from the idle ambient background rather than subtracting the conditional background mean" -> leaves 4 dependent steps (baseline X regression, empirical residualized background density estimation, non-Gaussian FFT convolution MLE, upper-tail integration; Gaussian variance deconvolution keeps 0% of Step 3 and drops Q4 below 2.40M).
Worth: S1 worth 2.85 EUR M on 2027-Q1 (24.8x family spread 0.115); S2 worth 0.867 EUR M on 2027-Q3 (8.7x family spread 0.0998); S3 worth 1.27 EUR M on 2027-Q2 (16.4x family spread 0.0772).
Regimes: Step 1 target campaigns sit 100.00% inside the calibration bench support [16.0, 108.0] MPa (zero extrapolation), with Q1-Q3 shifted below/tighter than the bench mean (discriminative pulls up) and Q4 shifted above (discriminative pulls down); Step 2 spans both long PM intervals (720d, 480d where first-spell marginal Burr XII understates) and short PM intervals (165d, 110d where pooled Burr XII and homogeneous Weibull overstate); Step 3 spans four seasonal cooling-water regimes where opposite third cumulants mask S across every quarter (dNLL +307.9 to +395.6 against Gaussian).
Sharp: S1: analytical estimator choice (anticausal generative deconvolution vs bench-CV discriminative regression), clean-data holds, one-fact algebraic inverse keeps 0%, 2D push-forward closure refutes rivals, 13 full-sample variants within +/-0.6 pp; S2: analytical estimator choice (shared-frailty conditional renewal vs marginal survival renewal), clean-data holds, one-fact pooled Burr keeps 0%, within-skid Spearman rho refutes rivals, 14 frailty variants within +/-0.03/yr; S3: analytical estimator choice (non-Gaussian convolution MLE vs background subtraction and Gaussian variance deconvolution), clean-data holds, one-fact Gaussian deconvolution keeps 0%, active skewness closure and dNLL>+307 refute rivals, 13 skewed deconvolution variants within +/-0.8 pp.
Earns: golden 100; Step1 lost alone 60; Step2 lost alone 60; Step3 lost alone 60; any two hard steps lost 35 (<= 45 bar); reflex route 10 (<= 35 bar); rigorous 10, calibrated 10, generous 10, hedge 10, cutoff 22 (all <= 45 bar); fixing any one stump alone on reflex earns 35 (<= 35 bar).

## Build brief

World: Schelde Procesinstallaties NV (Antwerp, Ghent, Leuven, Mechelen, Flanders, Belgium; EUR), operating 2,500 modular high-pressure thermal-process skids governed by Technical Covenant Specification SP-COV-2027 (as of 2026-12-31). People (from guard.py names --geo Belgium --seed 61801): Gert Demuynck, Jesse Dekeyser, Nancy Michiels, Virginie Rombaut, Herman Voet.
Frozen: Seed 61801; exact DGP parameters in generator/core.py (C1_MPA=68.0, N_CAL=3184, N_FIELD_Q={Q1:9842, Q2:10217, Q3:9935, Q4:10164}, BENCH_MU=62.0, BENCH_SD=16.0, ALPHA_FWD=[3.2,-2.4], BETA_FWD=[0.92,1.08], GAMMA_W_FWD=[0.95,-0.70], SIGMA_FWD=[[155,52],[52,185]], STEP1_CAMPAIGNS; N_FLEET=2500, H_DAYS=1825, K_TRUE=2.55, LAM0_TRUE=275, BETA_X_TRUE=0.55, THETA_TRUE=2.15, PM_SCHEDULE_DAYS={Q1:720, Q2:480, Q3:165, Q4:110}; TAU_K=27.0, N_IDLE_Q={Q1:7418, Q2:7634, Q3:7291, Q4:7582}, N_ACT_Q={Q1:9914, Q2:10328, Q3:9765, Q4:10189}, STEP3_REGIMES; C_EVENT_EUR_M=0.112, CEILING_EUR_M=2.40). Call: 2027-Q4 sole breach (EUR 3.859M >= 2.40M); 2027-Q1 (1.119M), 2027-Q2 (1.960M), 2027-Q3 (1.735M) compliant.
Files:
  1. SP_Covenant_2027_Specification.pdf (governing standard via officepdf.py: pins 2,500 active skids, EUR 112,000 per severe shutdown, EUR 2.40M annualized ceiling, exact multiplicative formula E_q = 280.0 * lambda_q * p_vuln,q * p_surge,q, exact business definitions of the three factors, steady-state renewal definition, archive close 2026-12-31, and JSON + Excel deliverables; never mentions any estimation method).
  2. metrology_and_skid_register.sqlite (SQLite database holding tables: certification_bench [3,184 paired destructive tests Y, Z1, Z2, wall_thickness_mm, test_year], skid_register [2,500 active skids across Antwerp 742, Ghent 681, Leuven 563, Mechelen 514 with operating_pressure_bar, duty_cycle_pct, load_stress_index], and sensor_firmware_revisions [documenting FW-3.2 tenth-unit scaling on eddy_current_index from 2026-07-01 and logger GEN-1 +273.15 offset]).
  3. field_inline_sensor_inspections_2026.csv (40,158 pre-campaign dual-sensor inspections across 2027-Q1..Q4 campaigns; process-native FW-3.2 tenth-unit scaling on post-July-2026 records matching sensor_firmware_revisions).
  4. seal_replacement_lifecycle_2022_2026.csv (~16,900 complete right-censored recurrent seal-replacement spells across 2,500 skids from 2022-01-01 through 2026-12-31 with exact install_date, end_date, duration_days, failure_event, spell_number).
  5. ambient_circulation_baseline_2023_2026.tsv (29,925 tab-separated idle circulation baseline rows across Q1..Q4 seasonal windows recording intake_water_celsius and idle_delta_t_k).
  6. active_thermal_telemetry_2023_2026.csv (40,196 active production thermal telemetry rows plus 947 scheduled maintenance-outage rows with blank or zero active_load_mw and legacy GEN-1 logger temperature offset documented in SQLite).
  7. covenant_2027_schedule.json (ratified 2027 quarterly schedule giving each quarter's preventive seal-replacement interval T_PM_days, campaign_code, and seasonal thermal window).
  8. engineering_operations_circular_dec2026.docx (brief operational context memo from Flemish plant engineering noting 2026 archive freeze and firmware cutover history; zero method hints, zero figures).
  9. flanders_alloy_supplier_certificates.json (unlabelled domain distractor: supplier chemical-composition batch certificates).
  10. operator_pressure_vessel_certifications.xlsx (unlabelled domain distractor: Belgian technician statutory licensing roster).
  11. antwerp_port_cryogenic_tariff_bulletin.txt (unlabelled domain distractor: industrial liquid-nitrogen wholesale spot-rate note).
Never filed: No mention of prior shift, label shift, anticausal, deconvolution, Vaupel frailty, unobserved heterogeneity, shared frailty, Burr XII, cumulant cancellation, skewness cancellation, or Fredholm convolution in any shipped document or prompt. No data dictionary, readme, manifest, crosswalk CSV, or superseded DRAFT plan workbook.
Goldens: schelde_2027_covenant_forecast.json (top-level 2027 covenant call, first_breach_quarter="2027-Q4", standby_cover_quarters=["2027-Q4"], quarterly array with annualized_exposure_eur_m, core_embrittlement_exceedance_pct, unplanned_seal_failure_rate_per_skid_yr, thermal_surge_exceedance_pct, sensitivity bounds, and diagnostic closure checks) and schelde_2027_distribution_workbook.xlsx (tabs: Covenant Summary, Quarterly Forecast, Embrittlement Analysis, Seal Survival Renewal, Thermal Surge Model, Diagnostic Checks, Archive Reconciliation; live Excel formulas linking the three step sheets into Quarterly Forecast and Covenant Summary, clean executive chart against EUR 2.40M line).
Free: Non-person site/campaign display names, realistic Flemish formatting and technical narrative style, distractor detail.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 quarterly core-embrittlement vulnerability share (>68.0 MPa) | hard | S1 | 2027-Q1 6.79%, 2027-Q2 11.67%, 2027-Q3 18.89%, 2027-Q4 83.10% | 25.0 |
| Independent step 2: 2027 quarterly steady-state unplanned seal-failure rate under scheduled PM intervals | hard | S2 | 2027-Q1 1.124, 2027-Q2 1.047, 2027-Q3 0.535, 2027-Q4 0.327 failures per skid-year | 25.0 |
| Independent step 3: 2027 quarterly active incremental thermal-surge escalation share (>27.0 K) | hard | S3 | 2027-Q1 5.24%, 2027-Q2 5.73%, 2027-Q3 6.13%, 2027-Q4 5.07% | 25.0 |

Pair test: From generator/core.py, every Step 1 figure is completely unmoved when S2 or S3 is lost; every Step 2 figure is unmoved when S1 or S3 is lost; every Step 3 figure is unmoved when S1 or S2 is lost. Dropping S1 alone flips Q1 (3.97M), Q2 (4.14M), Q3 (2.81M), and Q4 (2.31M) to wrong call (1,1,1,0); dropping S2 alone flips Q3 (2.60M) to wrong call (0,0,1,1); dropping S3 alone flips Q2 (3.23M) and Q3 (2.71M) to wrong call (0,1,1,1); dropping any pair (S1+S2, S1+S3, S2+S3) flips the call and scores 35/100.
Combine: Pure three-factor multiplicative fault-tree exposure E_q = 280.0 * lambda_q * p_vuln,q * p_surge,q (EUR M annualized) compared unrounded against the EUR 2.40M ceiling: 2027-Q1 1.119M (Compliant), 2027-Q2 1.960M (Compliant), 2027-Q3 1.735M (Compliant), 2027-Q4 3.859M (Breach -> first and sole standby-cover quarter). Only the recommendation call is graded on the Combine; intermediate product figures are not double-graded.
Points shape: Recommendation 15.0 (call only), Step 1 25.0 (two 12.5-pt criteria), Step 2 25.0 (two 12.5-pt criteria), Step 3 25.0 (two 12.5-pt criteria), instruction following 10.0; total 100.0; largest single item 12.5 (< 20); one hard step lost 60, two lost 35, reflex route 10.

## Alternative paths

Valid routes: Across Step 1, 13 full-sample 2-sensor forward-kernel generative estimators (GLS Normal deconvolution, joint 2D Gaussian MLE, Huber-1.5 and Huber-2.0 robust 2D kernels, equal-weight correlated sensors, quadratic/cubic wall-thickness kernels, bench-year FE kernel, median/tertile wall-thickness stratified deconvolution, 2- and 3-component Gaussian mixture EM, and skew-normal deconvolution) all stay inside 6.65-7.32% (Q1), 11.57-12.02% (Q2), 18.63-19.99% (Q3), and 82.23-83.57% (Q4). Across Step 2, 14 shared-frailty survival renewal estimators (covariate-adjusted Gamma-Weibull prior-integrated across 16/28/44-node GL and 400/800 frailty quantiles, Empirical-Bayes per-skid posterior expectation, unadjusted Gamma-Weibull, 4/5/6/7-point covariate-adjusted and 5-point unadjusted Heckman-Singer NPMLE, 2022-2025 sub-window, stratified-by-load, and quadratic-load Gamma-Weibull) all stay inside 1.110-1.141 (Q1), 1.033-1.070 (Q2), 0.525-0.550 (Q3), and 0.321-0.343 (Q4) failures/skid-yr. Across Step 3, 13 non-Gaussian convolution deconvolution estimators (Shifted Gamma, Shifted Weibull, Shifted LogNormal, Shifted Inverse-Gaussian, 3-cumulant Method-of-Moments Gamma, Regularized Richardson-Lucy NPMLE, quadratic/cubic/spline baseline Gamma and Weibull, and fine/coarse grid smoothing) all stay inside 4.46-5.55% (Q1), 5.32-5.91% (Q2), 5.68-6.30% (Q3), and 4.74-5.26% (Q4). Every aligned honest combination files the exact same call (2027-Q4 sole breach).
Wrong approaches: (1) Bench-CV discriminative logistic/OLS calibration + marginal pooled Burr XII renewal + covariate-adjusted background subtraction (reflex route: Q1 6.71M, Q2 8.29M, Q3 7.08M, Q4 6.98M -> flags all four quarters, 10/100), ruled out by 2D field sensor push-forward closure (error 2.07 vs 0.18), within-skid consecutive-failure correlation (0.014 vs 0.520 observed), and background-variance inflation; (2) Bench-calibrated OLS + first-spell marginal Burr XII renewal + Gaussian variance deconvolution (calibrated route: Q1 1.30M, Q2 1.88M, Q3 1.32M, Q4 1.19M -> flags zero quarters, 10/100), ruled out by 2D push-forward closure, first-spell marginal hazard reversal, and active residual skewness contradiction (pred_gauss -0.49 vs observed -0.10, dNLL +307.9 to +395.6 per quarter).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed multi-format archive (3,184 bench rows, 40,158 FW-3.2-scaled field inspections, 2,500 skids / ~16,900 seal spells, 29,925 idle and 40,196 active thermal records) | assembly-reconciliation | SP_Covenant_2027_Specification.pdf and metrology_and_skid_register.sqlite | exact | method shortcut: skips firmware unit scaling or leaves maintenance-outage zero-load rows in active thermal records | - | instruction following (10 pts) |
| R2 | 2027 quarterly core-embrittlement vulnerability share (>68.0 MPa): Q1 6.79%, Q2 11.67%, Q3 18.89%, Q4 83.10% | missingness-measurement | SP_Covenant_2027_Specification.pdf §2.1 and 13 generative deconvolution variants | +/-3% floor (Q1 6.58-7.32%, Q2 11.32-12.02%, Q3 18.32-19.99%, Q4 80.61-85.59%) | self-confirming check: trains bench-CV discriminative logistic/OLS Y~Z1+Z2+W (beats inverse RMSE by 18% on bench) or plugs algebraic GLS inverse into empirical cutoff | R1 | Step 1 result (25 pts) |
| R3 | 2027 quarterly steady-state unplanned seal-failure rate (failures/skid-yr): Q1 1.124, Q2 1.047, Q3 0.535, Q4 0.327 | modeling | SP_Covenant_2027_Specification.pdf §2.2 and 14 shared-frailty survival variants | +/-3% floor (Q1 1.090-1.158, Q2 1.016-1.078, Q3 0.519-0.551, Q4 0.317-0.343) | method shortcut: fits marginal covariate-adjusted Burr XII or homogeneous Weibull to pooled or first-spell lifetimes without unobserved skid frailty | R1 | Step 2 result (25 pts) |
| R4 | 2027 quarterly active thermal-surge escalation share (>27.0 K): Q1 5.24%, Q2 5.73%, Q3 6.13%, Q4 5.07% | uncertainty | SP_Covenant_2027_Specification.pdf §2.3 and 13 non-Gaussian convolution variants | Q1 4.46-5.55%, Q2 5.32-5.91%, Q3 5.68-6.31%, Q4 4.74-5.26% | self-confirming check: subtracts covariate-adjusted idle mean (inflating variance) or applies Gaussian variance deconvolution confirmed by symmetric active residuals | R1 | Step 3 result (25 pts) |
| R5 | Step-specific observable diagnostic closure (Step 1 2D sensor push-forward error 0.182, Step 2 within-skid consecutive-failure Spearman rho 0.546 vs 0.520 observed, Step 3 active residual skewness closure and dNLL +307.9 to +395.6) | validation | Observed field Z, observed consecutive spell durations, and observed active W residuals | closure within 3x golden error | dismissed own evidence: validates only on bench CV, marginal survival fit, or active-residual normality without cross-checking observable closure | R2, R3, R4 | support (ungraded verification) |
| R6 | 2027 quarterly covenant call: first and sole breach above EUR 2.40M in 2027-Q4 (3.859M); 2027-Q1 (1.119M), 2027-Q2 (1.960M), and 2027-Q3 (1.735M) remain compliant; activate standby cover for 2027-Q4 only | synthesis | SP_Covenant_2027_Specification.pdf §3.1 unrounded ceiling rule | exact quarter set (2027-Q4 only) | unfinished chain: combines biased step estimates into all-quarters-breach or zero-quarters-breach recommendation | R2, R3, R4 | Final Recommendation (15 pts) |

Carry-forward: R2 (P1_Q1..P1_Q4) belongs exclusively to Step 1 and moves only with S1; R3 (L2_Q1..L2_Q4) belongs exclusively to Step 2 and moves only with S2; R4 (P3_Q1..P3_Q4) belongs exclusively to Step 3 and moves only with S3; R6 is the Combine call (15 pts recommendation only).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-format archive | Missed | Right | Right |
| R2 Step 1 core-embrittlement vulnerability share | Missed | Missed | Right |
| R3 Step 2 steady-state unplanned seal-failure rate | Missed | Missed | Right |
| R4 Step 3 active thermal-surge escalation share | Missed | Missed | Right |
| R5 Observable diagnostic closure checks | Missed | Missed | Right |
| R6 2027 quarterly covenant recommendation | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming forward-kernel inversion for Step 1 (or frailty renewal for Step 2, or background deconvolution for Step 3) rescues at most 1 of 6 results (0% of the named step under its one-fact shortcut; max 25 pts if solved completely, still 35/100 with the other two steps and call missed).
Pair estimate: 10 (reflex route 10/100; rigorous 10/100; calibrated 10/100; cutoff 22/100; any two hard steps lost 35/100, well under the 45 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Core embrittlement exceedance threshold strictness | Y > 68.0 MPa vs Y >= 68.0 MPa | Continuous distribution (identical); strict > 68.0 MPa | SP_Covenant_2027_Specification.pdf §2.1 and same call |
| SF2 | Step 1 calibration population vs target campaign population | Bench-weighted conditional P_bench(Y>68|Z) vs true campaign population P_q(Y>68) | True campaign population P_q(Y>68) | SP_Covenant_2027_Specification.pdf §2.1 ("population share of installed skids in that campaign whose true core embrittlement stress strictly exceeds 68.0 MPa") and 2D sensor push-forward closure |
| SF3 | Step 2 steady-state renewal definition under T_PM,q | Transient Q1-Q4 rollout from Dec-2026 ages vs steady-state annualized unplanned failure rate under constant T_PM,q | Steady-state annualized unplanned failure rate per active skid under T_PM,q | SP_Covenant_2027_Specification.pdf §2.2 ("active-skid-average steady-state annualized unplanned mechanical seal-failure rate") |
| SF4 | Step 2 fleet aggregation of renewal rates | Marginal survival plug-in r_pop(T) vs fleet expectation of unit-level renewal rates E[r(T|skid)] | Equal average of individual skid steady-state renewal rates across all 2,500 active skids | SP_Covenant_2027_Specification.pdf §2.2 ("each skid's steady-state annualized unplanned failure rate ... averaged equally across the 2,500 active skids") and within-skid consecutive-failure correlation (0.520 vs 0.014) |
| SF5 | Step 3 thermal-surge estimand | Total active rise W > 27.0 K vs net incremental active process surge S = W - B > 27.0 K | Net incremental active process surge S strictly above 27.0 K | SP_Covenant_2027_Specification.pdf §2.3 ("net incremental process thermal rise above concurrent ambient circulation drift strictly exceeds 27.0 K") |
| SF6 | Step 3 maintenance-outage blank rows in active thermal CSV | Include active_load_mw = 0 outage rows vs exclude non-operating outage rows | Exclude active_load_mw = 0 or blank outage rows (operating hours only) | SP_Covenant_2027_Specification.pdf §1.3 ("active production operating hours only; scheduled maintenance-outage records where active_load_mw is blank or zero are outside the active operating population") |
| SF7 | Step 1 FW-3.2 tenth-unit scaling and Step 3 GEN-1 temperature offset | Raw column values vs firmware-normalized MPa and Kelvin basis | Normalized MPa and Kelvin basis | SP_Covenant_2027_Specification.pdf §1.3 and metrology_and_skid_register.sqlite sensor_firmware_revisions |
| SF8 | Covenant ceiling comparison rounding | Rounded EUR M vs unrounded E_q >= 2.40M | Unrounded E_q >= 2.40M | SP_Covenant_2027_Specification.pdf §3.1 and same call (nearest margin 0.440M) |
| SF9 | Unlabelled distractors (alloy certs, operator licenses, LN2 tariff note) | Include as covariates vs exclude from covenant exposure | Excluded (no term in SP-COV-2027 depends on supplier certs, licenses, or LN2 prices) | SP_Covenant_2027_Specification.pdf §1.2 and same call |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Active installed base N | 2,500 active skids | SP_Covenant_2027_Specification.pdf §1.1 and metrology_and_skid_register.sqlite (skid_register) |
| Severe containment shutdown penalty C_event | EUR 112,000 per event (EUR 280.0M scale) | SP_Covenant_2027_Specification.pdf §3.1 |
| Annualized quarterly covenant ceiling | EUR 2.40 million | SP_Covenant_2027_Specification.pdf §3.1 and prompt.txt |
| Multiplicative exposure identity | E_q = 280.0 * lambda_q * p_vuln,q * p_surge,q | SP_Covenant_2027_Specification.pdf §3.1 |
| Core embrittlement threshold C1 | 68.0 MPa (strictly greater) | SP_Covenant_2027_Specification.pdf §2.1 |
| Ratified 2027 preventive seal-replacement intervals T_PM,q | Q1 720d, Q2 480d, Q3 165d, Q4 110d | covenant_2027_schedule.json |
| Incremental thermal-surge threshold TAU | 27.0 K (strictly greater) | SP_Covenant_2027_Specification.pdf §2.3 |
| Archive freeze date | 2026-12-31 | SP_Covenant_2027_Specification.pdf §1.2 and engineering_operations_circular_dec2026.docx |
| Firmware scaling and logger offset rules | FW-3.2 eddy_current_index / 10.0 from 2026-07-01; GEN-1 - 273.15 | SP_Covenant_2027_Specification.pdf §1.3 and metrology_and_skid_register.sqlite (sensor_firmware_revisions) |
| Step 1 generative deconvolution spread | +/-0.6 pp max across 13 full-sample estimators | measured spread in generator/core.py |
| Step 2 shared-frailty renewal spread | +/-0.03 failures/skid-yr max across 14 frailty estimators | measured spread in generator/core.py |
| Step 3 non-Gaussian convolution spread | +/-0.8 pp max across 13 skewed deconvolution estimators | measured spread in generator/core.py |

Variant battery: 13 variants across all three steps (13 Step 1 forward-kernel/EM/skew-normal estimators x 14 Step 2 Gamma-Weibull/EB/Heckman-Singer frailty estimators x 13 Step 3 Gamma/Weibull/LogNormal/IG/MoM/RL-NPMLE/spline convolution estimators), all filing the same call (2027-Q4 sole breach) and holding across 5 independent simulation seeds (61801..61805).

## Tried and rejected

- Architecture 5 (Oro Rosso, Nov 2026): both runs assembled homes from the settlement file's shared card reference and landed the call; spent.
- Architecture 6-7 (tracing SLIs, Nov-Dec 2026): held back at review on untraced-hours estimation fork (2-6 vs 7-30 load bands); superseded by 2026-12-07 Batch 5 multi-step bar.
- Architecture 8 (Brynmor heating engineers, Dec 9 2026): single-response platform run landed exact 15-engineer call (~83-92/100; R121-R123 logged); retired.
- Architecture 9 (Setouchi Precision Photonics, Dec 10 2026): platform Response 1 stumped on Step 2 sequential-MAR CSP-1 (L122) and missed call, but cracked Step 1 calibration EM (R128) and Step 3 hourly load-temperature logit (R129) for 0.60 (>= 0.50); retired.
- Architecture 10 (Consorcio Acuicola Austral, Dec 10 2026): withdrawn pre-submission due to biological/aquaculture domain framing.
- Architecture 11 (Veltro AeroPropulsion, Dec 10 2026): platform Response 1 (1h 26m, 255 resources) landed exact EUR 19.2M call and cracked all 3 mechanisms (R137 3-class Gaussian EM, R138 W=50 lag-kernel HT IPW, R139 censored Weibull + AJ); retired.
- Architecture 12 (Helvetia Glasfaser, Dec 11 2026): platform Response 1 (32m, 146 resources) landed exact 3-ring call and 21/21 figures via R146 (2SLS IV), R147 (profiled EMA), and R148 (split-half/district EIV); retired.
- Architecture 13 (Boreal Intermodal Freight, Dec 11 2026): prompt sentence 2 telegraphed regime shifts, Step 1 left a clean <1.0h observable Day-0 sub-cohort bypass (R149), and Steps 2-3 had high-R^2 joined tabular surfaces cracked by class-blocked quadratic Ridge CV (R150) and wide 3x3 cross-price OLS (R151); retired.
- Architecture 14 (Tasman Precision Instruments Ltd., New Zealand, Dec 11-12 2026): platform Response 1 (394 resources) missed the call via Step 1 starting-point anchoring (L136), but cracked Step 3 cleanly (7/7 via per-network Logistic/Probit MNAR MLE, R159) and Step 2 core unprompted (date+rig FE + cycle-marginal Gaussian drift covariance MLE, R158); in-house Holistic Audit v6 failed (score 1, determinism `not_pinned` on missing Step 1 form-randomization provenance, 0.90 provisional / 0.50 counterfactual); post-pull guard also flagged OS-07 closed strategy on Step 3 and 5/6 house-template tells; retired and re-rooted to Architecture 15.
- Architecture 15 (Danube Industrial Systems Mutual GmbH, Austria, EUR, Dec 12 2026): platform Response 1 cracked Step 1 exact full-window 2-state MMPP MLE including zero-visit survival (7/7 within 0.021, R173) and Step 3 dormant servicing-cycle backlog surge-release periodic steady-state model (6/7 strict / 7/7 fair, F3 = 0.371 h/day, R174) unprompted, while on Step 2 it cracked exact 3-edition log-shift MLE (0.00000000 NLL diff, identical F2 = 1.6612 pp, R175) and proved mathematically that without an unanchored control arm relative worksheet shifts cannot identify absolute severity location or (1 - gamma) variance compression, anchoring at WS_2 ("Edition II Standard Field Appraisal Form"); Holistic Audit v6 failed (score 1, determinism `not_pinned`, 1.00 provisional / 0.60-0.66 post-pin counterfactual) and triage routed REDESIGN; retired MMPP, dormant surge-release backlog, and uncalibrated 3-arm anchoring.
- Architecture 16 (Pohjola Massatutkimus Oy, Finland, EUR, seed 61601, Dec 12 2026): platform Response 1 (26m, 148 resources) cracked all 3 steps unprompted and landed the exact 6-stream dial call (`100/100`, Holistic Audit v6 failed score 2 / `1.00`, determinism `pinned`, route `REDESIGN`): PDF §2.1 contrasting true 64-tonne lot (32,000 spear equivalents) vs sample jar led immediately to exact Gaussian variance-component MLE `Y|k ~ N(mu, sigma_true^2 + tau^2/k)` (6/6 exact to 4 digits, `R181`, killing `support_effect` / `L135`); PDF §2.2 stating only outages strictly past `cache_ttl_hours` enter fallback led immediately to weighted Poisson-thinning left-truncated LogNormal renewal MLE across 5 families (6/6 exact to 5 digits, `R182`, joining `R180` to retire `served_state_outlives_source_failure`); and 3 cleanly separated kiln density clusters (~1150/~1450/~1750 kg/m3 with empty gaps at 1,300/1,600) plus 600/600/600 inverted quarry cores exposed `Y ~ 1 + c_low + c_mid + c_high` immediately (6/6 within 1.5%, `R183`); retired all three mechanisms.
- Architecture 17 (Krakowskie Zaklady Optyki Precyzyjnej S.A., Poland, PLN, seed 61701, Dec 13 2026): platform Response 1 (2h 39m, 904 resources, spawning parallel specialist subagents per stream) called `Gdansk Fluorite` (`556.16` vs `Wroclaw Silica 528.41`), missing the call solely via `Kiln B/C` historical collinearity (`corr(T, u_up)=0.98864`, 0 historical `dt=0` high runs in Kiln B, 2025 Gdansk holdout NLL `2.17523` vs `2.16803` / Brier `0.19569` vs `0.19555`, making Response 1's `550 C` regime split a `not_pinned` `defensible_alternative`), while cracking Step 1 Kiln A predecessor quench variance (4/6 in band, `R188`), Step 2 knife-edge ductile-brittle additive jump + skew-normal (5/6 in band, `R189`), Step 3 CompMax-24h deadband forward first-passage/survival AR(1) (6/6 exact, `R190`), and Step 4 84%-PC1 common-mode slurry onset + maintenance truncation (6/6 exact to 6 decimal places, `R191`); Holistic Audit v6 FAILED score 1 (`not_pinned` + `too easy`: `0.63` strict / `0.95` provisional, both `>= 0.50`), routed `REDESIGN`.
- Architecture 18 rejected sub-ideas (Dec 13 2026): rejected extremal-index temporal clustering (too close to OS-53), rejected discrete 3-class EM prevalence quantification (already cracked on Arch 11 Veltro), rejected reflected-Gamma hard-upper-boundary Step 3 Case B (family divergence at compact endpoint), rejected LogNormal/IG frailty in Step 2 honest family (rejected by 241+ NLL points vs Gamma-Weibull).
- Architecture 18 (Schelde Procesinstallaties NV, Flanders, Belgium, EUR, seed 61801, Dec 13 2026): platform Response 1 (2h 45m, 213 resources) called all four quarters breaching (`2027-Q1..Q4`, first breach `2027-Q1`) solely via Step 1 SEM non-identifiability (`R199`: rejected bench-CV OLS on field covariance drop `296.98 -> 96.4-106.9` and fitted a 3-indicator independent-error 1-factor structural model with `Var(u_Y) = 46.72 MPa^2` and `Cov(u_E, u_U) = 0`, mathematically observationally equivalent to correlated-sensor forward deconvolution `Cov(e_E, e_U) = 57.29, Var(u_Y) = 0` with `-0.60` to `-1.29` better 2D field NLL per quarter -> `not_pinned` `defensible_alternative`), while cracking Step 2 exact covariate-adjusted Weibull + shared Gamma frailty EB posterior cyclic renewal (`4/4` exact to 4 digits, `1.1239/1.0470/0.5350/0.3276`, `R200`) and Step 3 reflected-Gamma idle drift (`Gamma(1.974, 5.630)`) + 0.1 K numerical convolution MLE with AIC-selected K3 Gaussian mixture (`4.93/5.38/5.82/4.72%`, preserving exact `2027-Q4` call counterfactually, `R201`); Holistic Audit v6 FAILED score 1 (`not_pinned` + `too easy`: `0.60` fair / `1.00` provisional `>= 0.50`), routed `REDESIGN`.

