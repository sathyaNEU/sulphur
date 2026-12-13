## Tags
Domain: General Statistics & Data Science / Exploratory Data Analysis & Distribution Assessment
Task type: Exploratory Data Analysis & Distribution Assessment
Analysis type: Descriptive & Distribution Analysis

## Final Recommendation
Arrange external standby cover solely for the fourth quarter of the 2027 operating year, when projected annualized severe-breach exposure first breaches the covenant ceiling, and decline full-year standby cover.
True core-embrittlement vulnerability above 68.0 MPa remains low through the first three campaigns at 6.79% in 2027-Q1, 11.67% in 2027-Q2, and 18.89% in 2027-Q3 before surging to 83.10% in 2027-Q4. Tighter preventive seal-replacement intervals bring steady-state unplanned seal failures down from 1.124 failures per skid-year in 2027-Q1 and 1.047 in 2027-Q2 to 0.535 in 2027-Q3 and 0.327 in 2027-Q4. Active incremental thermal surges above 27.0 K stay bounded across all four seasons at 5.24% in 2027-Q1, 5.73% in 2027-Q2, 6.13% in 2027-Q3, and 5.07% in 2027-Q4.

## How is each model stumped?
Triage status: NOT STUMPED (routed REDESIGN; Holistic Audit v6 score 1 / FAILED on both determinism not_pinned and rubric score 0.60 fair / 1.00 provisional >= 0.50). Response 1 missed the final covenant call (calling all four quarters breaching at EUR 3.016M, 3.604M, 2.513M, and 2.785M with first breach in 2027-Q1 instead of 2027-Q4 alone at EUR 3.859M), but cracked Independent step 2 exactly (1.1239, 1.0470, 0.5350, and 0.3276 failures per skid-year vs golden 1.124, 1.047, 0.535, and 0.327) and cracked Independent step 3's reflected-Gamma convolution mechanism (4.93%, 5.38%, 5.82%, and 4.72% vs golden 5.24%, 5.73%, 6.13%, and 5.07%, preserving the exact 2027-Q4 call counterfactually).

Independent step 1: 2027 quarterly core-embrittlement vulnerability share above 68.0 MPa
Where it fails: Response 1 reports vulnerability shares of 19.45% (0.194518476) in 2027-Q1, 22.84% (0.228435925) in 2027-Q2, 28.85% (0.288455931) in 2027-Q3, and 64.37% (0.643721301) in 2027-Q4, missing all four golden bands (6.58% to 7.21%, 11.32% to 12.03%, 18.31% to 19.77%, and 80.61% to 85.60%) and pushing 2027-Q1 through 2027-Q3 above the EUR 2.40M ceiling. Rather than falling for bench-CV OLS, Response 1 rejected fixed-covariance OLS and fitted a three-indicator independent-error one-factor structural model assigning 46.72 MPa^2 (46.718096798) of noise variance to core_embrittlement_mpa with zero cross-sensor error covariance.
Why it's fair: Under Holistic Audit v6 this divergence is NOT a fair stump; it is a blocking not_pinned defensible_alternative. Because the laboratory bench carries positive dual-sensor error covariance (57.29) with zero measurement error on Y, the correlated-sensor forward-kernel model and Response 1's independent-error one-factor structural model are mathematically observationally equivalent on both the 3,184-row bench and all 40,158 field inspections, with Response 1 achieving slightly better 2D field log-likelihood in every quarter. SP-COV-2027 Section 2.1 does not pin correlated sensor noise over an unobserved latent factor with noisy Y.
Why it takes reasoning: Recovering latent target-campaign exceedance under continuous prior shift requires diagnosing field covariance contraction, distinguishing correlated probe measurement noise from destructive-test error, and propagating deconvolved campaign moments into upper-tail probabilities rather than applying bench-fitted regressions. Because Response 1 solved Independent step 2 and Independent step 3 unprompted and diverged on Independent step 1 solely through an unpinned structural equivalence, this architecture does not meet the Sulfur stumping bar and is routed to REDESIGN.

## Supplementary Questions

### schelde_2027_covenant_forecast.json
Machine-readable quarterly covenant decision (first_breach_quarter = 2027-Q4, standby_cover_quarters = [2027-Q4]), annualized exposure forecasts, three quarterly risk-driver rates with sensitivity bands, and observable archive diagnostics.

### schelde_2027_distribution_workbook.xlsx
Formula-linked distribution workbook carrying Covenant Summary (executive call and ceiling comparison chart), Quarterly Forecast, Embrittlement Analysis, Seal Survival Renewal, Thermal Surge Model, Diagnostic Checks, and Archive Reconciliation.

1. Projected 2027 quarterly core-embrittlement vulnerability share strictly above 68.0 MPa (% of installed skids):
a. 2027-Q1: 6.79% (band 6.58% to 7.21%)
b. 2027-Q2: 11.67% (band 11.32% to 12.03%)
c. 2027-Q3: 18.89% (band 18.31% to 19.77%)
d. 2027-Q4: 83.10% (band 80.61% to 85.60%)

2. Projected 2027 quarterly steady-state unplanned mechanical seal-failure rate under ratified preventive replacement intervals (unplanned failures per skid-year):
a. 2027-Q1 (720 days): 1.124 failures per skid-year (band 1.089 to 1.158)
b. 2027-Q2 (480 days): 1.047 failures per skid-year (band 1.016 to 1.079)
c. 2027-Q3 (165 days): 0.535 failures per skid-year (band 0.519 to 0.552)
d. 2027-Q4 (110 days): 0.327 failures per skid-year (band 0.317 to 0.340)

3. Projected 2027 quarterly active incremental thermal-surge share strictly above 27.0 K above ambient circulation drift (% of active operating hours):
a. 2027-Q1: 5.24% (band 4.63% to 5.40%)
b. 2027-Q2: 5.73% (band 5.41% to 5.90%)
c. 2027-Q3: 6.13% (band 5.78% to 6.32%)
d. 2027-Q4: 5.07% (band 4.82% to 5.22%)

## Step-by-Step

Independent step 1: 2027 quarterly core-embrittlement vulnerability share above 68.0 MPa
1. Loaded the 3,184 destructive tests from certification_bench and firmware rules from sensor_firmware_revisions in metrology_and_skid_register.sqlite alongside the 40,158 pre-campaign inspections in field_inline_sensor_inspections_2026.csv, dividing eddy_current_index by 10.0 on the 20,214 FW-3.2 records per SP-COV-2027.
2. Fitted the forward bivariate sensor measurement kernel Z = alpha + beta*Y + gamma*wall_thickness + e on certification_bench (effective GLS measurement variance 115.98 MPa^2, SD 10.77 MPa) and evaluated the wall-adjusted GLS sufficient statistic T on each campaign's field scans. Although discriminative bench regression achieves R^2 = 0.676 and lower bench RMSE (8.85 MPa vs 10.76 MPa for GLS inversion), applying a bench-fitted quadratic logistic classifier directly under campaign prior shift files inflated early shares (24.07%, 26.74%, 31.54%) and an understated 2027-Q4 share (57.76%), while raw algebraic GLS plug-in retains sensor noise (21.23%, 25.58%, 32.31%, 68.51%).
3. Deconvolved each campaign's true embrittlement distribution by subtracting effective measurement variance from sample GLS variance (yielding deconvolved mean / SD in MPa of 57.93 / 6.75 in 2027-Q1, 59.35 / 7.26 in 2027-Q2, 61.95 / 6.86 in 2027-Q3, and 74.12 / 6.39 in 2027-Q4) and confirmed 2D field-sensor push-forward closure error of 0.182 MPa-eq versus 2.067 for discriminative calibration and 2.787 for un-deconvolved GLS inversion.
4. Result: 2027 quarterly core-embrittlement vulnerability share (>68.0 MPa), 2027-Q1 6.79% (band 6.58% to 7.21%), 2027-Q2 11.67% (band 11.32% to 12.03%), 2027-Q3 18.89% (band 18.31% to 19.77%), 2027-Q4 83.10% (band 80.61% to 85.60%).

Independent step 2: 2027 quarterly steady-state unplanned seal-failure rate under scheduled replacement intervals
1. Joined the 16,292 right-censored recurrent spells (13,792 unplanned failures across 2,500 active skids over 1,825 days) in seal_replacement_lifecycle_2022_2026.csv to load_stress_index in skid_register (metrology_and_skid_register.sqlite) and read the ratified 2027 preventive replacement intervals (720, 480, 165, and 110 days) from covenant_2027_schedule.json.
2. Fitted the covariate-adjusted Gamma-Weibull shared-frailty survival likelihood jointly over each skid's complete recurrent history, obtaining wear-out shape k = 2.540, scale 279.5 days, frailty variance theta = 2.129, and load coefficient 0.535. Ignoring skid-level persistence with a pooled covariate Burr XII marginal fit overstates tight-interval failure rates (0.803 in 2027-Q3 and 0.534 in 2027-Q4), homogeneous Weibull flattens shape to k = 1.255 (0.852 and 0.776), and first-spell Burr XII understates long-interval rates (0.737 and 0.745).
3. Verified persistent unit heterogeneity via the observed within-skid consecutive-failure Spearman rank correlation of 0.520 across 2,071 skids with two or more failures, matched by the shared-frailty simulation (0.546, fixed check seed 99901; holds across seeds) while non-frailty renewal collapses to 0.014. Integrated each skid's conditional age-replacement renewal rate over the Gamma frailty distribution (400 midpoint quantiles, 28-node Gauss-Legendre quadrature) per SP-COV-2027.
4. Result: 2027 quarterly steady-state unplanned seal-failure rate, 2027-Q1 1.124 failures per skid-year (band 1.089 to 1.158), 2027-Q2 1.047 (band 1.016 to 1.079), 2027-Q3 0.535 (band 0.519 to 0.552), 2027-Q4 0.327 (band 0.317 to 0.340).

Independent step 3: 2027 quarterly active incremental thermal-surge share above 27.0 K
1. Loaded the 29,925 idle circulation records from ambient_circulation_baseline_2023_2026.tsv and 41,143 records from active_thermal_telemetry_2023_2026.csv, subtracting 273.15 K on the 12,194 active GEN-1 logger rows per sensor_firmware_revisions and excluding 947 scheduled maintenance-outage rows with blank or zero active_load_mw to obtain 40,196 active operating hours per SP-COV-2027.
2. Regressed seasonal idle ambient drift on intake_water_celsius to obtain empirical residualized background densities (negatively skewed at -1.39, -1.31, -1.39, and -1.44) and residualized active rises W|T (near-symmetric at -0.14, -0.12, -0.07, and -0.07 due to opposite third cumulants). Subtracting only the conditional idle mean retains ambient variance and inflates shares to 8.50%, 9.42%, 9.98%, and 8.09%, whereas Gaussian variance deconvolution understates upper-tail mass at 2.60%, 3.35%, 3.19%, and 2.51%.
3. Fitted shifted-Gamma FFT convolution maximum likelihood (0.25 K grid step, 0.40 K kernel bandwidth) convolving each seasonal empirical idle-residual density against active process surge S. The skewed convolution matches observed active residual skewness (mean -0.120 vs -0.101 observed) while Gaussian deconvolution predicts -0.487 and loses 307.9 to 395.6 log-likelihood points per season.
4. Result: 2027 quarterly active incremental thermal-surge share (>27.0 K), 2027-Q1 5.24% (band 4.63% to 5.40%), 2027-Q2 5.73% (band 5.41% to 5.90%), 2027-Q3 6.13% (band 5.78% to 6.32%), 2027-Q4 5.07% (band 4.82% to 5.22%).

Combine
1. Applied the SP-COV-2027 Section 3.1 multiplicative identity E_q = 280.0 x lambda_q x p_vuln,q x p_surge,q (2,500 active skids at EUR 112,000 per severe containment shutdown) to the three independent step outputs: 2027-Q1 EUR 1.119M (range 1.004 to 1.187M), 2027-Q2 EUR 1.960M (range 1.883 to 2.007M), 2027-Q3 EUR 1.735M (range 1.635 to 1.812M), and 2027-Q4 EUR 3.859M (range 3.687 to 4.025M).
2. Compared unrounded quarterly exposures against the EUR 2.40M annualized covenant ceiling: 2027-Q1 clears by EUR 1.281M, 2027-Q2 clears by EUR 0.440M, and 2027-Q3 clears by EUR 0.665M, while 2027-Q4 exceeds the ceiling by EUR 1.459M. Every alternative valid estimator family stays well on the same side of EUR 2.40M in all four quarters, confirming 2027-Q4 as the first and sole quarter requiring external standby cover.
3. Standard shortcuts overturn the quarterly cover decision in both directions: bench-calibrated discriminative embrittlement alone flips 2027-Q1 to EUR 3.969M, 2027-Q2 to EUR 4.490M, and 2027-Q3 to EUR 2.897M while pushing 2027-Q4 down to EUR 2.682M; marginal pooled Burr XII renewal flips 2027-Q3 to EUR 2.602M; and conditional background mean subtraction flips 2027-Q2 to EUR 3.226M and 2027-Q3 to EUR 2.826M, whereas Gaussian thermal deconvolution drops 2027-Q4 to EUR 1.913M.

## Alternative Answers / Paths
Valid routes that reach the same recommendation:
1. Joint 2D Gaussian likelihood deconvolution on wall-adjusted field sensors for embrittlement gives 6.78% (Q1), 11.67% (Q2), 18.88% (Q3), and 83.11% (Q4), keeping all four quarters inside their bands and preserving the 2027-Q4 sole-breach call.
2. Non-parametric 2-component Gaussian mixture EM deconvolution for embrittlement gives 7.17% (Q1), 11.91% (Q2), 19.36% (Q3), and 82.69% (Q4), inside every band with the same 2027-Q4 sole-breach call.
3. Empirical-Bayes per-skid posterior integration under Gamma-Weibull frailty gives steady-state seal failure rates of 1.124 (Q1), 1.047 (Q2), 0.535 (Q3), and 0.327 (Q4) failures per skid-year, inside every band with the same 2027-Q4 sole-breach call.
4. Semi-parametric 5-point covariate-adjusted Heckman-Singer frailty NPMLE gives steady-state seal failure rates of 1.117 (Q1), 1.040 (Q2), 0.532 (Q3), and 0.328 (Q4) failures per skid-year, inside every band with the same 2027-Q4 sole-breach call.
5. Shifted-Weibull FFT convolution MLE for active incremental thermal surge gives 5.20% (Q1), 5.81% (Q2), 6.20% (Q3), and 5.13% (Q4), inside every band with the same 2027-Q4 sole-breach call.
6. Three-cumulant method-of-moments Gamma deconvolution for active incremental thermal surge gives 5.24% (Q1), 5.67% (Q2), 5.79% (Q3), and 5.17% (Q4), inside every band with the same 2027-Q4 sole-breach call.
Tempting wrong approaches:
1. Combining bench-CV quadratic logistic calibration for embrittlement with pooled covariate Burr XII marginal renewal for seals and conditional background mean subtraction for thermal surges yields EUR 6.709M (Q1), EUR 8.289M (Q2), EUR 7.078M (Q3), and EUR 6.982M (Q4), recommending full-year standby cover across all four quarters; ruled out by SP-COV-2027 Sections 2.1 to 2.3 and 3.2 plus observable data checks (2D field sensor push-forward error 2.067 vs 0.182, within-skid consecutive-failure correlation 0.014 vs 0.520 observed, and unremoved idle ambient variance).
2. Combining bench-calibrated OLS for embrittlement with first-spell marginal Burr XII renewal for seals and Gaussian variance deconvolution for thermal surges yields EUR 1.304M (Q1), EUR 1.882M (Q2), EUR 1.317M (Q3), and EUR 1.189M (Q4), recommending zero standby cover in 2027; ruled out by SP-COV-2027 Sections 2.1 to 2.3 and 3.2 plus observable data checks (2D push-forward error 2.103 vs 0.182, ignored recurrent-spell heterogeneity, and active residual skewness -0.487 vs -0.101 observed with 307.9 to 395.6 log-likelihood loss per season).
