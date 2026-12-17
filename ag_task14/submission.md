## Tags

Domain: Energy Systems and Utilities
Subdomain: Grid Reliability and Outage Analysis
Analysis Type: Data Extraction and Conformation (ETL / Pipeline Build)

## Final Recommendation

Prioritize HEAT_PUMP_OVERLOAD as Mittelland Netzwerke AG's top Phase-1 critical capital priority for FY2028/29, rather than TARIFF_NOTCH_CAPACITY_GAP or OUTAGE_EXCEEDANCE_PENALTY, assigning HEAT_PUMP_OVERLOAD to PHASE_1_CRITICAL, TARIFF_NOTCH_CAPACITY_GAP to PHASE_2_TARGETED, and OUTAGE_EXCEEDANCE_PENALTY to MONITOR.

HEAT_PUMP_OVERLOAD carries an FY2028/29 thermal overload penalty of CHF 36.75 M/yr (Calendar-2027 behind-the-meter Heat-Pump energy 2011.27 GWh/yr), placing it inside PHASE_1_CRITICAL ([30.0, 46.0) CHF M/yr) and ahead of both competing subsystems. TARIFF_NOTCH_CAPACITY_GAP carries an unabated FY2028/29 capacity-gap penalty of CHF 24.61 M/yr (structural peak-demand elasticity 0.360, Calendar-2027 manual inertia share 0.637), placing it inside PHASE_2_TARGETED ([18.0, 30.0) CHF M/yr). OUTAGE_EXCEEDANCE_PENALTY carries an FY2028/29 rural statutory outage exceedance penalty of CHF 14.45 M/yr (mean individual excess outage duration above 3.0 hours 0.4493 h/fault), placing it inside MONITOR ([10.0, 18.0) CHF M/yr).

## Supplementary Questions

### mittelland_fy2028_reliability_bridge.csv

Ranked 3-row FY2028/29 reliability bridge table for finance budget loading carrying each subsystem's CHF M/yr penalty, posture band, structural estimate, certified band range, and conformation seal.

1. Behind-the-meter Heat-Pump thermal overload exposure and baseline annual energy (HEAT_PUMP_OVERLOAD):
a. FY2028/29 thermal overload penalty: CHF 36.75 M/yr (posture band PHASE_1_CRITICAL, priority rank 1; certified band CHF 35.65 M/yr to CHF 37.85 M/yr).
b. Calendar-2027 behind-the-meter Heat-Pump annual energy: 2011.27 GWh/yr (certified band 1950.93 GWh/yr to 2071.60 GWh/yr).

### mittelland_fy2028_reliability_audit.xlsx

Formula-linked 7-sheet network audit workbook opening on 00_Bridge_Summary and tracing conformed lineage, 60-substation overload math, 500 kW commercial notch inversion, rural outage tail deconvolution, and structural diagnostics.

2. Commercial 500 kW capacity-tier unabated gap and frictionless demand elasticity (TARIFF_NOTCH_CAPACITY_GAP):
a. FY2028/29 unabated commercial capacity-gap penalty: CHF 24.61 M/yr (posture band PHASE_2_TARGETED, priority rank 2; certified band CHF 22.50 M/yr to CHF 26.35 M/yr).
b. Frictionless structural peak-demand elasticity: 0.360 (certified band 0.2950 to 0.4550, with Calendar-2027 manual optimization inertia share 0.637 inside the 500.0 to 571.43 kW strictly dominated region).

### mittelland_grid_conformation_etl.py

Upgraded v2.0.0 standalone Python pipeline preserving the v1.8.0 conformation engine and active boundary guard while reproducing all certified FY2028/29 bridge figures from the raw Calendar-2027 feeds.

3. Rural feeder >3.0-hour statutory outage exceedance exposure and individual excess duration (OUTAGE_EXCEEDANCE_PENALTY):
a. FY2028/29 rural statutory outage exceedance penalty: CHF 14.45 M/yr (posture band MONITOR, priority rank 3; certified band CHF 12.86 M/yr to CHF 15.10 M/yr).
b. Individual rural feeder excess outage hours above 3.0 hours: 0.4493 h/fault (certified band 0.3999 h/fault to 0.4700 h/fault; distribution-free Fubini cross-check 0.4066 h/fault, Pearson Poisson dispersion 1.0080, variance-to-mean ratio 0.9988).

## Step-by-Step

### Independent step 1: Behind-the-meter Heat-Pump end-use unmixing and FY2028/29 thermal overload exposure

1. Conformed `substation_hourly_load_2027.jsonl` (35,040 raw frames) against `substation_asset_historian_2027.sqlite` CT ratios and firmware cutover timestamps per Standard MN-REL-2028 Sec. 1.2, preserving the active boundary latch in `mittelland_grid_conformation_etl.py` to drop 480 post-cutover v1.4 shadow frames and assemble the exact 60 x 24 x 24 (34,560-cell) primary MW load tensor (6931.10 GWh/yr system energy) while excluding the three non-Mittelland Swiss energy archives.
2. Screened standard 2D decompositions and degree-day regressions: substation-by-hour HDD-OLS against `cantonal_substation_hdd_reference_2027.csv` (scaling non-HP residual load by 1.09 blended growth) yields 916.53 GWh/yr and CHF 18.31 M/yr (PHASE_2_TARGETED) due to collinear winter commercial HVAC and evening EV confounding; 2D HALS NMF (rank 3 on the 1,440 x 24 unfolded matrix with near-zero-fill NNDSVD initialization) achieves R^2 = 0.99545 yet rotational non-uniqueness inflates Heat-Pump energy to 4054.42 GWh/yr and CHF 74.55 M/yr (EMERGENCY_WAIVER; mean-fill NNDSVDA likewise lands in EMERGENCY_WAIVER), refuted by non-rank-1 cross-substation loadings (mean s2/s1 = 0.0527 versus exact 0.000 under Standard MN-REL-2028 Sec. 2.1 cantonal end-use separability).
3. Fitted 3-way nonnegative CP/PARAFAC tensor factorization (deterministic SVD initialization; confirmed across random seeds 10 to 14 and Jennrich algebraic eigendecomposition) to recover Kruskal-unique substation bases, cantonal day-type profiles, and diurnal shapes (tensor fit R^2 = 0.99483; Calendar-2027 energy split Heat-Pump 2011.27 GWh/yr, Commercial HVAC 2469.38 GWh/yr, Night EV 2450.38 GWh/yr).
4. Applied the filed FY2028/29 substation growth multipliers (`fy2028_hp_growth_factor`, 1.05 commercial HVAC, 1.12 night EV) and thermal ratings `K_s` from `mittelland_fy2028_asset_tariff_plan.xlsx` (`Substation_Ratings_FY2028` and `Daytype_Calendar_2027`), summing positive hourly exceedance weighted by exact 365-day counts (367,512.14 MWh/yr across 45 substations) at CHF 100.00/MWh.
5. Result: FY2028/29 HEAT_PUMP_OVERLOAD penalty CHF 36.75 M/yr (PHASE_1_CRITICAL; band CHF 35.65 M/yr to CHF 37.85 M/yr) and Calendar-2027 Heat-Pump energy 2011.27 GWh/yr (band 1950.93 to 2071.60 GWh/yr).

### Independent step 2: Commercial 500 kW capacity-tier notch friction inversion and FY2028/29 unabated gap

1. Conformed `commercial_peak_demand_billing_2027.csv` (49,430 raw semicolon comma-decimal rows) against `substation_asset_historian_2027.sqlite` (`commercial_contracts`), dropping 1,430 superseded contract-vintage notices and converting 5,177 MW entries to kW to recover exactly 48,000 active site-months (17,389 above 500.0 kW) per Standard MN-REL-2028 Sec. 1.2.
2. Evaluated standard commercial elasticity shortcuts: log-log average-rate tariff OLS gives elasticity 0.005 and CHF 30.26 M/yr (PHASE_1_CRITICAL) due to endogenous average price across the lump-sum step; standard uncorrected Saez polynomial bunching fits the smooth outer density yet assumes zero inertia despite 4,702 observed site-months inside the strictly dominated MV-bay zone (500.0 to 571.43 kW, derived from K_0 = 500 kW, m = 42 - 14 = 28 CHF/kW-mo, and Delta_F = CHF 2,000/mo in `mittelland_fy2028_asset_tariff_plan.xlsx`), collapsing elasticity to 0.005 and inflating FY2028/29 penalty to CHF 35.80 M/yr (PHASE_1_CRITICAL).
3. Fitted a degree-4 Poisson log-count polynomial counterfactual in log(z) (`u = log(z / 500)`) on 5 kW bins over [200, 1100] kW excluding [485, 780] kW, measured excess bunching mass below 500.0 kW and the empirical manual inertia ratio a* = 0.637 across (500.0, 571.43] kW, scaled bunching mass by 1 / (1 - a*) to find the marginal buncher span dz* = 208.91 kW, and inverted the exact lump-sum indifference equation to recover frictionless structural elasticity e_struct = 0.360.
4. Projected FY2028/29 unabated commercial capacity excess above 500.0 kW under the automated BEMS residual manual inertia A_2028 = 0.10 by integrating counterfactual density h_0(z) over (500, 1100] kW plus empirical observations strictly above 1100 kW, and priced excess demand at CHF 9.40/kW-mo per Standard MN-REL-2028 Sec. 2.2.
5. Result: FY2028/29 TARIFF_NOTCH_CAPACITY_GAP penalty CHF 24.61 M/yr (PHASE_2_TARGETED; band CHF 22.50 M/yr to CHF 26.35 M/yr) and frictionless structural elasticity 0.360 (band 0.2950 to 0.4550; manual inertia share 0.637).

### Independent step 3: Non-homogeneous rural feeder storm-convolved outage tail and FY2028/29 exceedance penalty

1. Conformed `rural_feeder_active_faults_2027.csv` (36,468 raw rows), `mittelland_regional_weather_2027.tsv` (8,760 UTC hours), and `rural_daily_fault_intake_2027.csv` (365 days, 75,927 total new faults, mean arrival rate lambda_bar = 8.6675 faults/hr) per Standard MN-REL-2028 Sec. 1.2, scrubbing 747 RTU reboot sentinels (-999), collapsing 681 keep-alive heartbeats, and locking exact 35,040 interval-end UTC ticks (mean active faults 25.9915, Little's-Law mean duration 2.9987 hours).
2. Tested memoryless and non-convolved outage models: Little's-Law M/M/inf Exponential implies excess duration 1.1027 h/fault and CHF 35.46 M/yr (PHASE_1_CRITICAL); contemporaneous weather Poisson GLM with lag-12 residual autocovariance gives 1.0123 h/fault and CHF 32.55 M/yr (PHASE_1_CRITICAL), refuted by severe conditional overdispersion (Pearson dispersion mean((N - mu)^2 / mu) = 3.234 versus exact M_t/G/inf unit Poisson dispersion 1.000); calendar-only detrending leaves dispersion = 6.302 and inflates penalty to CHF 366.81 M/yr (EMERGENCY_WAIVER).
3. Fitted the zero-tuning-knob Joint Poisson Quasi-MLE for the non-homogeneous M_t/G/inf process by minimizing the sum of Poisson negative log-likelihoods over all 35,040 15-minute SCADA ticks and all 365 daily intake counts via L-BFGS-B, coupling the log-linear storm arrival intensity (wind gust, storm precipitation index, and diurnal UTC harmonics) to a Gamma duration distribution (estimated shape k = 6.890) through midpoint causal survival convolution over L = 56 quarter-hour lags with 24-hour mean-intensity left padding. The converged fit achieves exact unit conditional Poisson dispersion (Pearson mean((N - mu)^2 / mu) = 1.0080, variance-to-mean ratio Var(N - mu) / mean(mu) = 0.9988) and agrees closely with the distribution-free Nonparametric Fubini centered lag-12 autocovariance check (0.4066 h/fault, CHF 13.07 M/yr).
4. Priced FY2028/29 rural statutory >3.0-hour outage exceedance via 385.0 x 1.10 x 8,760 x lambda_bar x E[max(0, S - 3.0)] / 10^6 per Standard MN-REL-2028 Sec. 2.3 and `mittelland_fy2028_asset_tariff_plan.xlsx` (`ElCom_Outage_Schedule`).
5. Result: FY2028/29 OUTAGE_EXCEEDANCE_PENALTY CHF 14.45 M/yr (MONITOR; band CHF 12.86 M/yr to CHF 15.10 M/yr) and excess duration 0.4493 h/fault (band 0.3999 to 0.4700 h/fault).

### Combine

Placing the three conformed FY2028/29 subsystem penalties on Standard MN-REL-2028 Sec. 3.1's common remediation posture scale yields #1 HEAT_PUMP_OVERLOAD at CHF 36.75 M/yr (PHASE_1_CRITICAL, CHF 6.75 M above the 30.0 M Phase-1 floor and CHF 9.25 M below the 46.0 M waiver bar), #2 TARIFF_NOTCH_CAPACITY_GAP at CHF 24.61 M/yr (PHASE_2_TARGETED, CHF 6.61 M above 18.0 M and CHF 5.39 M below 30.0 M), and #3 OUTAGE_EXCEEDANCE_PENALTY at CHF 14.45 M/yr (MONITOR, CHF 4.45 M above 10.0 M and CHF 3.55 M below 18.0 M), for a display-only aggregate reliability bridge of CHF 75.80 M/yr computed from unrounded full-precision values. HEAT_PUMP_OVERLOAD leads runner-up TARIFF_NOTCH_CAPACITY_GAP by CHF 12.15 M/yr, so it takes sole Phase-1 critical capital priority. Every subsystem shortcut moves its penalty across at least one statutory band edge and either strips HEAT_PUMP_OVERLOAD of #1 priority (HDD-OLS drops it to CHF 18.31 M/yr; uncorrected Saez lifts TARIFF_NOTCH to CHF 35.80 M/yr) or misclassifies a secondary subsystem into PHASE_1_CRITICAL or EMERGENCY_WAIVER (2D NMF CHF 74.55 M/yr; Exponential CHF 35.46 M/yr; contemporaneous weather GLM CHF 32.55 M/yr).

## Alternative Answers / Paths

Valid routes:
1. Algebraic Jennrich simultaneous generalized eigendecomposition plus ALS polish for the 3-way substation load tensor gives HEAT_PUMP_OVERLOAD = CHF 36.75 M/yr (2011.26 GWh/yr, PHASE_1_CRITICAL, #1), inside the certified band.
2. Day-type weighted nonnegative CP-ALS across random initializations (seeds 20 to 22) gives HEAT_PUMP_OVERLOAD = CHF 36.75 M/yr (2011.30 GWh/yr, PHASE_1_CRITICAL, #1); unconstrained and Huber-trimmed CP-ALS span CHF 36.748 M/yr to CHF 36.752 M/yr.
3. Weighted least-squares log-count polynomial counterfactual in log(z) (degree 4, 5 kW bins) for Kleven-Waseem notch inversion gives TARIFF_NOTCH_CAPACITY_GAP = CHF 24.77 M/yr (e_struct = 0.359, PHASE_2_TARGETED, #2), inside the certified band.
4. Lower-order degree-2 Poisson GLM counterfactual in log(z) (and bin widths 4 to 10 kW, degrees 2 to 6, excluded windows [480..490, 765..795] kW, plus iterative B = M linear-z and OLS-count variants) gives TARIFF_NOTCH_CAPACITY_GAP = CHF 25.26 M/yr (e_struct = 0.343, PHASE_2_TARGETED, #2), spanning CHF 23.367 M/yr to CHF 25.666 M/yr across the 12 core variants.
5. Non-homogeneous M_t/G/inf Joint Poisson Quasi-MLE with a Weibull duration family gives OUTAGE_EXCEEDANCE_PENALTY = CHF 14.51 M/yr (excess duration 0.4511 h/fault, MONITOR, #3), while joint Poisson plus centered lag-autocovariance Gamma deconvolution gives CHF 13.44 M/yr (0.4179 h/fault, MONITOR, #3); Lognormal and Inverse-Gaussian variants span CHF 13.075 M/yr to CHF 14.507 M/yr across 13 variants.
6. Distribution-free Nonparametric Fubini centered lag-12 autocovariance directly on the storm-convolved M_t/G/inf residuals gives OUTAGE_EXCEEDANCE_PENALTY = CHF 13.07 M/yr (excess duration 0.4066 h/fault, MONITOR, #3), inside the certified band.

Tempting wrong approaches:
1. 2D HALS NMF (NNDSVD near-zero-fill, rank 3) on the unfolded 1,440 x 24 substation load matrix paired with uncorrected Saez commercial bunching and contemporaneous weather Poisson GLM autocovariance files HEAT_PUMP_OVERLOAD = CHF 74.55 M/yr (EMERGENCY_WAIVER), TARIFF_NOTCH_CAPACITY_GAP = CHF 35.80 M/yr (PHASE_1_CRITICAL), and OUTAGE_EXCEEDANCE_PENALTY = CHF 32.55 M/yr (PHASE_1_CRITICAL). Ruled out by three empirical invariants: 2D NMF violates Standard MN-REL-2028 Sec. 2.1 cantonal end-use separability (cross-substation loading rank-1 violation s2/s1 = 0.0527); uncorrected Saez ignores 4,702 commercial site-months (63.7% inertia) inside the 500.0 to 571.43 kW strictly dominated MV-bay zone; and contemporaneous weather GLM leaves conditional overdispersion 3.234 versus exact M_t/G/inf unit Poisson dispersion (Pearson 1.0080, variance-to-mean 0.9988).
2. Substation-hour HDD-OLS (18.31 CHF M/yr, PHASE_2_TARGETED) paired with uncorrected Saez bunching (35.80 CHF M/yr, PHASE_1_CRITICAL) and Little's-Law M/M/inf Exponential (35.46 CHF M/yr, PHASE_1_CRITICAL) wrongly strips HEAT_PUMP_OVERLOAD of #1 priority and assigns top priority to TARIFF_NOTCH_CAPACITY_GAP. Ruled out by collinear winter commercial HVAC and evening EV bias in HDD-OLS, unmeasured manual inertia in the strictly dominated MV-bay zone, and non-exponential empirical lag-autocovariance decay in rural outage counts.
