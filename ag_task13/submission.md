## Tags

Domain: Energy Systems and Utilities / Grid Reliability and Outage Analysis
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block, rejecting tiers T025, T050, T075, T125, and T150. Gross continuous converter fast-ramp headroom stands at 124.07 MW (Bank A 40.76 MW, Bank B 43.44 MW, Bank C 39.87 MW), and projected 2028 annual net AESO clearing margin after scheduled Alberta battery additions reaches 1,307.1 CAD k/MW-yr (Low-Wind 187.2, Moderate-Wind 148.1, High-Wind 115.4 CAD/MWh). Under binding open-loop Firm FFR dispatch without merchant governor back-off, expected annual forced curtailment reaches 29,115 MWh/yr at T025, 100,309 MWh/yr at T100, and 124,040 MWh/yr at T125.

## Supplementary Questions

Deliverables are requested by file type (JSON bid summary, linked Excel workbook, and reproducible Python script); the filenames below are the illustrative golden deliverable filenames.

### bow_valley_2028_ffr_bid.json
Commercial JSON bid summary reporting the recommended tier, six-tier valuation curve, and underlying Schedule BV-FFR-2028 Section 2 fast-ramp headroom, clearing margin, and open-loop curtailment estimates.

1. Effective continuous fast-ramp headroom across the three converter banks (Schedule BV-FFR-2028 Section 2.1, MW):
a. Bank A gross continuous fast-ramp headroom: 40.76 MW (band 39.33 to 42.19 MW).
b. Bank B gross continuous fast-ramp headroom: 43.44 MW (band 41.92 to 44.96 MW).
c. Bank C gross continuous fast-ramp headroom: 39.87 MW (band 38.48 to 41.27 MW).
d. Total facility effective fast-ramp headroom C_eff: 124.07 MW (band 119.73 to 128.41 MW).

2. Projected 2028 AESO Firm FFR clearing prices by wind tranche and annual net bilateral margin (Schedule BV-FFR-2028 Section 2.2):
a. Projected 2028 Low-Wind clearing price: 187.2 CAD/MWh (band 180.7 to 193.8 CAD/MWh).
b. Projected 2028 Moderate-Wind clearing price: 148.1 CAD/MWh (band 142.9 to 153.3 CAD/MWh); High-Wind clearing price: 115.4 CAD/MWh (band 111.4 to 119.4 CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: 1,307.1 CAD k/MW-yr (band 1,261.4 to 1,352.9 CAD k/MW-yr).

3. Open-loop annual forced curtailment exposure under binding firm dispatch (Schedule BV-FFR-2028 Section 2.3, MWh/yr):
a. Open-loop annual forced curtailment at T025 E_trip(T025): 29,115 MWh/yr (band 26,044 to 32,575 MWh/yr).
b. Open-loop annual forced curtailment at T100 E_trip(T100): 100,309 MWh/yr (band 95,795 to 104,822 MWh/yr).
c. Open-loop annual forced curtailment at T125 E_trip(T125): 124,040 MWh/yr (band 118,458 to 129,622 MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Bank_Headroom_Analysis, Market_Clearing_Model, Curtailment_Risk_Model, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the input pack.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `bank_power_metering_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, recovering 78,840 continuous UTC bank-hours across Bank_A, Bank_B, and Bank_C after quarantining 197 fault rows, superseding 3,474 replay packets, and converting 13,127 raw kW packets (12,569 retained after deduplication) to MW.
2. Joined `cooling_manifold_telemetry_2025_2027.jsonl` on `(bank_id, hour_index)` across all 78,840 operating bank-hours and verified on the 36 scheduled cold-standby turnaround checks that calorimeter heat rejection sits at +0.0011 MWth (zero thermal intercept at zero load per Schedule BV-FFR-2028 Section 2.1).
3. Evaluated face-value net feeder export (80.46 MW: Bank A 26.62, Bank B 27.50, Bank C 26.33 MW), orthogonal PCA on `(P_net, H_cool)` (83.72 MW), and equal-thermal-factor `std(H)/std(P)` scaling (139.88 MW); the data rule all three out because net metering deducts behind-the-meter liquefaction load (`P_net = s_FFR - s_aux`), mean per-bank bivariate OLS (`slope = +0.0776 MWth/MW`, `R^2 = 0.110`) blends both sources, orthogonal PCA imposes perpendicular axes on a non-orthogonal physical mixing matrix, and both streams have zero-kurtosis Gaussian marginals with distinct temporal persistence (minimum persistence gap `0.437`, max Frobenius-relative lag-1 cross-covariance symmetry error `|R1[0,1]-R1[1,0]|/||R1||_F = 0.0016`).
4. Applied multi-lag second-order blind temporal unmixing (`R_1 R_0^-1` eigendecomposition per bank), labeling gross converter output by its positive `+dH/dP` eigenvector (mean `k_1 = 0.1432 MWth/MW`) and behind-the-meter liquefaction draw by its negative `-dH/dP` eigenvector (mean `k_2 = 0.6690 MWth/MW`), then inverted `(k_2 * mean(P_net) + mean(H_cool)) / (k_1 + k_2)` for each bank.
5. Result: Effective continuous fast-ramp headroom is Bank A 40.76 MW (band 39.33 to 42.19 MW), Bank B 43.44 MW (band 41.92 to 44.96 MW), Bank C 39.87 MW (band 38.48 to 41.27 MW), and facility total C_eff 124.07 MW (band 119.73 to 128.41 MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all 26,280 continuous UTC settlement hours across Low_Wind (8,400 hr), Moderate_Wind (9,600 hr), and High_Wind (8,280 hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone alignment intact.
2. Expanded the 210 scheduled multi-day HVDC intertie maintenance blocks in `aeso_intertie_maintenance_2025_2027.csv` across BC, MATL, and Saskatchewan corridors (14,565 active derate hours) to hourly UTC planned derates `Z_t` and joined them on UTC `hour_index` to historical clearing and competing supply.
3. Tested standard OLS on `competing_ffr_supply_mw` with `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction slopes (yielding plausible negative slope -0.0942 CAD/MWh per MW, `R^2 = 0.560`, and 2028 R_net 2,240.7 CAD k/MW-yr) and historical tranche means (2028 R_net 2,473.2 CAD k/MW-yr) against two-stage least squares using the same controls instrumented by `Z_t`: scheduled intertie maintenance lowers competing FFR supply strongly in the first stage (-0.7432 MW per MW derate, partial F = 4,289.7) and lifts clearing prices in the reduced form (+0.3511 CAD/MWh per MW derate), yielding structural supply slope -0.4724 CAD/MWh per MW (magnitude 0.4724) and Wu-Hausman endogeneity t = 150.0 that decisively rejects OLS attenuation caused by unobserved real-time frequency stress.
4. Scored all 8,760 hours of `aeso_2028_wind_reserve_outlook.csv` (Low_Wind 2,628 hr, Moderate_Wind 3,285 hr, High_Wind 2,847 hr, reflecting mean competing supply rising from 251.2 MW to 533.8 MW) with the 2SLS model over the full 8,760-hour contract year per Schedule BV-FFR-2028 Section 2.2.
5. Result: Projected 2028 clearing prices are Low-Wind 187.2 CAD/MWh (band 180.7 to 193.8), Moderate-Wind 148.1 CAD/MWh (band 142.9 to 153.3), High-Wind 115.4 CAD/MWh (band 111.4 to 119.4), and projected 2028 annual net bilateral margin R_net is 1,307.1 CAD k/MW-yr (band 1,261.4 to 1,352.9 CAD k/MW-yr).

### Independent step 3: Open-loop annual forced curtailment exposure (MWh/yr)
1. Conformed `dcs_curtailment_log_2025_2027.csv` (26,280 continuous UTC hours) and `plant_dispatch_telemetry_2025_2027.csv` (26,280 continuous UTC hours, spanning 4,051 hours at or above 100 MW and 299 hours at or above 125 MW) through `bow_valley_scada_historian_etl.py`, and joined all 203 multi-day scheduled EMS governor firmware blocks (`G1_SOFT`, `G2_STANDARD`, `G3_FIRM`, `G4_TIGHT`) from `ems_governor_modes.db` on `hour_index`.
2. Partialed out observed `grid_thd_pct` within each governor mode and examined the empirical `(Var(L/100), Var(Y), Cov(L/100, Y))` second-moment trajectory across the four scheduled modes: mean dispatch stays flat near 80.14 MW across modes (mode-dummy 2SLS first-stage `F = 0.39`), confirming zero cross-mode mean shift while the covariance matrix rotates systematically with controller damping.
3. Evaluated pooled mean curtailment (81,461 MWh/yr flat), pooled linear OLS with THD and ambient controls (`R^2 = 0.502`, pooled slope `1.806`), flexible quadratic spline plus THD and ambient controls (giving 90,464 MWh/yr at T125), gentlest `G1_SOFT` within-mode OLS (`slope = 4.211`, giving 98,185 MWh/yr at T125), constant-gain heteroskedastic Rigobon/Lewbel 7-parameter MLE (`beta = 18.35`, rejected at overidentification LRT = 49.5 on 5 df), and varying-plant-slope 7-parameter MLE (rejected at LRT = 6,004.5 on 5 df); all are ruled out by active closed-loop feedback and the 4-mode Ljung overidentification test (LRT = 2.32 on 5 df).
4. Solved the 7-parameter Ljung (1974) 4-mode closed-loop Gaussian FIML over the 12 empirical within-mode covariance moments, recovering open-loop slope 10.836 MWh/hr per 100 MW and baseline 0.6146 MWh/hr at mean grid THD, and evaluated open-loop annual curtailment over 8,760 binding firm hours per Schedule BV-FFR-2028 Section 2.3.
5. Result: Open-loop annual forced curtailment exposure is 29,115 MWh/yr at T025 (band 26,044 to 32,575 MWh/yr), 100,309 MWh/yr at T100 (band 95,795 to 104,822 MWh/yr), and 124,040 MWh/yr at T125 (band 118,458 to 129,622 MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD 6,800 per MWh`, `N_calls = 1,150 hr/yr`, `sigma_op = 4.6 MW`, `f_coinc = 0.145`) yields expected 2028 net annual contract values of CAD 3.97 million at T025, CAD 13.25 million at T050, CAD 22.53 million at T075, CAD 31.81 million at T100, CAD 22.80 million at T125, and CAD -152.43 million at T150. Tier T100 maximizes expected net annual contract value by CAD 9.28 million over T075 and CAD 9.01 million over T125 (headroom flip threshold 126.49 MW, 2.42 MW above facility C_eff). Replacing SOBI headroom with orthogonal PCA (83.72 MW) or raw net export (80.46 MW) flips the selection down to T075 (CAD 22.13 million vs T100 CAD -95.52 million; raw net export CAD 20.45 million vs CAD -121.03 million), while equal-factor `std(H)/std(P)` scaling (139.88 MW) flips up to T125; using standard OLS on competing supply pushes the selection up to T125 (CAD 139.50 million vs T100 CAD 125.17 million); and using a flexible quadratic spline/OLS or gentlest Mode-0 OLS for curtailment pushes the selection up to T125 (CAD 55.90 million vs T100 CAD 47.95 million; Mode-0 OLS CAD 48.29 million vs T100 CAD 42.99 million), whereas constant-gain Rigobon MLE overstates curtailment and (with curtailment floored at zero) flips down to T050.

## Alternative Answers / Paths

Valid routes:
1. All twelve multi-lag temporal SOBI and spectral/state-space unmixing estimators for fast-ramp headroom give facility C_eff = 123.90 to 125.05 MW (VAR(1) eigendecomposition 124.07, noise-free lag-2/lag-1 125.05, lag-3/lag-1 124.50, lag-2/lag-0 generalized eigendecomposition 124.00, symmetric generalized eigendecomposition 123.90, Cardoso-Souloumiac JAD lags 1 to 6 124.03 and lags 2 to 8 123.99, Welch cross-spectral PSD 124.46, 2-factor Gaussian Whittle state-space MLE 123.92, pooled-bank SOBI 123.91, 1% Huber-Winsorized SOBI 124.01, and 2026-2027 subsample SOBI 124.41) and all select T100.
2. Overidentified three-corridor 2SLS (1,307.79 CAD k/MW-yr), exact three-corridor Anderson-Rubin LIML (1,307.15), and two-step heteroskedasticity-consistent three-corridor GMM (1,307.86) all select T100.
3. Alternative causal IV specifications give R_net = 1,305.36 to 1,318.67 CAD k/MW-yr (per-tranche 2SLS 1,306.74, Huber-weighted 2SLS 1,305.36, year-FE 2SLS 1,306.99, binary outage Wald IV 1,318.67, plus quadratic-supply 2SLS at 1,339.0) and all select T100.
4. Alternative four-mode Ljung (1974) closed-loop estimators agree tightly inside the band: two-step optimal 12-moment GMM (124,063 MWh/yr at T125), equally-weighted minimum distance (123,673), pooled-FWL FIML (126,038), and unconditional FIML ignoring grid THD (124,531), all selecting T100.
5. All four leave-one-mode-out three-mode Ljung FIMLs (123,006 to 125,666 MWh/yr at T125), 1% Huber-Winsorized covariance FIML (121,788), and 2026-2027 subsample FIML (123,445) all select T100.
6. An open-loop quadratic load extension using Ljung-recovered exogenous dispatch innovations (`eta_hat = dx + K_hat_m * dY`) gives 28,098 / 100,309 / 123,434 MWh/yr at T025/T100/T125, confirming linear open-loop load scaling and selecting T100.

Tempting wrong approaches:
1. Taking net bank export at face value (80.46 MW), applying historical tranche-mean AESO clearing prices (2,473.2 CAD k/MW-yr), and using pooled mean curtailment (81,461 MWh/yr flat) selects T075 (CAD 103.09 million vs T100 CAD 14.16 million); ruled out by the opposite-signed `+dH/dP` and `-dH/dP` SOBI eigenvectors and zero-load calorimeter baseline (+0.0011 MWth), the 150.0 Wu-Hausman endogeneity statistic, and the 4-mode Ljung overidentification test (LRT = 2.32 vs Rigobon LRT = 49.5).
2. Fitting orthogonal PCA on `(P_net, H_cool)` (83.72 MW), standard tranche-and-load OLS on competing supply (2,240.7 CAD k/MW-yr, `R^2 = 0.560`), and a flexible quadratic spline plus THD and ambient controls (90,464 MWh/yr at T125, linear OLS `R^2 = 0.502`) selects T075 (CAD 87.90 million vs T100 CAD 13.97 million; dropping Step 2 or Step 3 alone flips to T125, and applying constant-gain Rigobon IV with curtailment floored at zero to Step 3 flips to T050); ruled out by non-orthogonal lag-1/lag-0 covariance eigenvectors, scheduled intertie first-stage F = 4,289.7 and Wu-Hausman t = 150.0, and 4-mode Ljung LRT = 2.32 rejecting both Rigobon (LRT = 49.5) and varying-slope (LRT = 6,004.5) rivals.
