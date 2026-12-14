## Tags
Domain: Energy Systems and Utilities (Distribution Losses and Energy Balance)
Task Type: Statutory Tariff Reopener Timing Determination
Analysis Type: Data Extraction and Conformation (ETL / Pipeline Build)

## Final Recommendation
File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, rejecting deferral to FY2030, FY2031, or no reopener. Under Schedule TVEC-ULR-2028, deconvolved medium-voltage feeder conductor Joule heating reaches 73.87 GWh in FY2029 and 106.88 GWh in FY2031 at continuous-time fluctuation correlation time 9.98 minutes. Frequency-dependent harmonic eddy-current loss driven by an unaliased continuous-time current slew rate of 47,829.3 A^2/hr^2 adds 64.83 GWh in FY2030 and 66.81 GWh in FY2031. Three-phase neutral-return conductor loss from recovered 48-lateral phase connectivity reaches 34.27 GWh in FY2029 and 145.78 GWh in FY2031 at FY2031 mean-square neutral current 84,050 A^2.

## Supplementary Questions

### torrens_fy2028_ulr_reopener_model.xlsx
Formula-linked workbook opening on Reopener_Determination with the FY2029 filing determination and FY2028 to FY2031 loss projections across eight tabs.

1. Medium-voltage feeder conductor Joule heating parameters and projections:
a. Continuous-time fluctuation correlation time tau: 9.98 min (0.1664 hr or 599 s; band 9.48 to 10.49 min)
b. FY2029 conductor Joule heating loss E_cond: 73.87 GWh/yr (band 71.28 to 76.45 GWh/yr)
c. FY2031 conductor Joule heating loss E_cond: 106.88 GWh/yr (band 103.14 to 110.62 GWh/yr)

### torrens_fy2028_ulr_regulatory_brief.pptx
Six-slide statutory briefing deck opening on Slide 1 with the FY2029 trigger call and charts for the annual loss profile and each loss driver.

2. Frequency-dependent harmonic eddy-current slew rate and projections:
a. Continuous-time mean-square current slew rate E[(dI/dt)^2]: 47,829.3 A^2/hr^2 (band 46,155 to 49,503 A^2/hr^2)
b. FY2030 harmonic eddy-current loss E_eddy: 64.83 GWh/yr (band 62.56 to 67.10 GWh/yr)
c. FY2031 harmonic eddy-current loss E_eddy: 66.81 GWh/yr (band 64.47 to 69.15 GWh/yr)

### torrens_fy2028_ulr_pipeline.py
Standalone Python reproduction script that invokes torrens_energy_balance_etl.py on the raw operating records and rebuilds all FY2028 to FY2031 figures.

3. Three-phase neutral-return current and conductor loss projections:
a. FY2031 mean-square neutral-return current E[I_N^2]: 84,050 A^2 (band 81,108 to 86,991 A^2)
b. FY2029 three-phase neutral-return loss E_neutral: 34.27 GWh/yr (band 33.07 to 35.47 GWh/yr)
c. FY2031 three-phase neutral-return loss E_neutral: 145.78 GWh/yr (band 140.68 to 150.88 GWh/yr)

## Step-by-Step

Independent step 1: Medium-voltage feeder conductor Joule heating loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `mv_feeder_15min_current_2025_2027.csv` per Schedule TVEC-ULR-2028 Section 1.2, quarantining 2,152 diagnostic frames, aligning South Australian ACST/ACDT timestamps including the April autumn DST fold window, converting kA to A, collapsing alternate-format gateway replays, and conforming 72,000 uniform 15-minute feeder current intervals across 12 rural MV trunks (6,000 intervals per feeder).
2. Removed each feeder's 24-hour and 12-hour periodic diurnal load cycle to separate mean load `E[mu_f^2]` from zero-mean sub-hourly residuals, and checked empirical residual autocorrelation across lags 1 to 6: the detrended 15-minute residuals exhibit lag-1 correlation 0.4184 with lag-2 to lag-1 ratio 0.2354 strictly below lag-1, matching the positive moving-average root of a block-averaged continuous-time Ornstein-Uhlenbeck process and rejecting discrete AR(1) by 2*DeltaLL = 642.3 and Matern-3/2 by 162.9.
3. Fitted the exact block-averaged Ornstein-Uhlenbeck conditional Gaussian ARMA(1,1) maximum likelihood estimator on pooled unit-variance-standardized residuals across the 12 feeders, obtaining continuous-time correlation time `tau = 9.98` minutes (`u = 15 / tau = 1.5024`) and Vanmarcke variance-attenuation factor `gamma(u) = 0.6424` (confirming 15-minute integrating meters remove 35.8% of instantaneous fluctuating Joule variance).
4. Deconvolved instantaneous fluctuating variance `Var_15m / gamma(u)` weighted by each trunk's filed three-phase resistance `r_eff_3ph_ohm` and projected FY2028 to FY2031 conductor Joule loss using `L_y` and `kappa_y` from `tvec_fy2028_2031_network_outlook.xlsx`, yielding 45.92 GWh (FY2028), 73.87 GWh (FY2029), 87.33 GWh (FY2030), and 106.88 GWh (FY2031). Direct 15-minute interval squaring (50.51 GWh in FY2029, 72.19 GWh in FY2031) and linear 15m/30m rollup extrapolation (62.68 GWh in FY2029, 90.26 GWh in FY2031) understate continuous-time heating and are ruled out by Schedule Section 2.1 and the positive-MA block-integration likelihood test.
5. Result: continuous-time correlation time 9.98 min (band 9.48 to 10.49 min), FY2029 conductor Joule loss 73.87 GWh/yr (band 71.28 to 76.45 GWh/yr), and FY2031 conductor Joule loss 106.88 GWh/yr (band 103.14 to 110.62 GWh/yr).

Independent step 2: Frequency-dependent harmonic eddy-current loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `inverter_harmonic_current_polls_2025_2027.ndjson`, quarantining 245 diagnostic frames, rejecting 399 late stale historical backfills, converting kA to A, and conforming 8,400 irregular SCADA current polls with mean sampling interval 1.00 hours (mean Nyquist limit 0.50 cyc/hr).
2. Performed unaliased non-uniform Lomb-Scargle peak detection directly on raw UTC timestamps up to 3.5 cyc/hr, followed by continuous sub-grid variable-projection frequency refinement (minimizing joint multi-sinusoid residual sum of squares to 1e-8 cyc/hr), locating four narrowband periodic current modes at 0.0416668, 0.0833332, 1.4149998, and 2.6849998 cyc/hr, with the upper two sitting well above the 0.50 cyc/hr mean hourly Nyquist limit.
3. Fitted all four continuous-time sinusoidal components simultaneously by ordinary least squares on the raw irregular timestamps at the refined continuous frequencies, recovering variance fit R^2 = 0.9810 (versus R^2 = 0.7052 using only modes below 0.50 cyc/hr) and integrating continuous-time mean-square slew rate `0.5 * sum((2*pi*f_k)^2 * A_k^2)` to 47,829.3 A^2/hr^2.
4. Applied Schedule Section 2.2 with `c_eddy = 0.0074` kW/(A^2/hr^2) and `gamma_y` from `tvec_fy2028_2031_network_outlook.xlsx`, producing 34.29 GWh (FY2028), 43.40 GWh (FY2029), 64.83 GWh (FY2030), and 66.81 GWh (FY2031). Uniform 1-hour resampling plus FFT (0.70 GWh in FY2030), 30-minute cubic spline analytic derivative (1.51 GWh), and shortest-gap finite differences on gaps <= 0.50 hr (5.80 GWh) alias away or sinc-attenuate the two high-frequency modes and are ruled out by the raw irregular-timestamp spectrum.
5. Result: continuous-time mean-square current slew rate 47,829.3 A^2/hr^2 (band 46,155 to 49,503 A^2/hr^2), FY2030 harmonic eddy-current loss 64.83 GWh/yr (band 62.56 to 67.10 GWh/yr), and FY2031 harmonic eddy-current loss 66.81 GWh/yr (band 64.47 to 69.15 GWh/yr).

Independent step 3: Three-phase neutral-return conductor loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `lateral_hourly_current_2025_2027.csv`, `substation_neutral_ct_2025_2027.sqlite`, and `lateral_fy2028_2031_profiles.csv`, quarantining diagnostic frames, collapsing superseded SQLite `-REV2` revisions, unwrapping 16-bit sequence rollovers across FY2031 profiles, converting mA/kA to A, and conforming 23,040 historical 48-lateral hourly readings, 480 synchronized substation neutral-bond CT readings across four seasonal 5-day campaigns, and 18,432 FY2028 to FY2031 forecast rows.
2. Formulated three-phase 120-degree AC current conservation as rank-2 complex phasor matrix sensing `I_N(t)^2 = ||I(t) U||^2` with `U in R^(48x2)` (bypassing the underdetermined 1,176-parameter unstructured quadratic system on `T = 480` hours), solved continuous Burer-Monteiro L-BFGS factorization using fixed NumPy random seed 144101 across three random restarts (verified seed-invariant across independent initializations), and rounded and polished the 48 unit vectors onto three 120-degree phase equivalence classes (exact 16 / 16 / 16 partition), achieving historical neutral-CT fit R^2 = 0.9958 (RMSE = 1.90 A).
3. Evaluated the recovered 48-lateral three-phase matrix across the 96 filed representative seasonal hours of each fiscal year in `lateral_fy2028_2031_profiles.csv` and scaled by `12 * 16.5 Ohm * 8,760 / 1e9` per Schedule Section 2.3, yielding FY2028 to FY2031 mean-square neutral currents of 6,090, 19,759, 40,426, and 84,050 A^2 and annual neutral-return losses of 10.56 GWh (FY2028), 34.27 GWh (FY2029), 70.12 GWh (FY2030), and 145.78 GWh (FY2031).
4. Tested standard regression and heuristic baselines on the same 480 synchronized hours: diagonal `1 + I_m + I_m^2` OLS yields R^2 = 0.2620 (9.45 GWh in FY2029, 12.71 GWh in FY2031), full 1,176-feature degree-2 CV Ridge yields validation R^2 = 0.3406 (24.27 GWh in FY2029, 96.37 GWh in FY2031), and random-start discrete coordinate descent traps at R^2 <= -0.60; all fail to reconcile the neutral-CT archive under Schedule Section 3.2.
5. Result: FY2031 mean-square neutral current 84,050 A^2 (band 81,108 to 86,991 A^2), FY2029 three-phase neutral-return loss 34.27 GWh/yr (band 33.07 to 35.47 GWh/yr), and FY2031 three-phase neutral-return loss 145.78 GWh/yr (band 140.68 to 150.88 GWh/yr).

Combine
1. Assembling total annual unrecovered loss `E_loss(y) = E_cond(y) + E_eddy(y) + E_neutral(y) + 18.00` over total network energy injected `E_billed_sales(y) + E_loss(y)` per Schedule TVEC-ULR-2028 Section 3.1 yields projected statutory ULR of 7.46% in FY2028 (-1.04 pp vs the 8.50% ceiling), 9.02% in FY2029 (+0.52 pp above the ceiling), 10.05% in FY2030, and 10.76% in FY2031.
2. Torrens Valley Energy Co-operative Ltd first breaches the 8.50% statutory reopener ceiling in FY2029. The three unrelated registers in the archive (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, and `sa_streetlighting_luminaire_schedule_2028.xlsx`) sit outside Schedule Sections 2 and 3 and do not affect the determination.
3. Under standard estimation shortcuts (direct 15-minute squaring, cubic-spline harmonic gradients, and diagonal neutral OLS), projected ULR remains at 3.60% to 4.41% through FY2031 and incorrectly returns NO_REOPENER; even omitting any single physical mechanism alone pushes FY2029 ULR below 8.50% (7.88%, 6.92%, or 7.80%) and reverses the trigger year.

## Alternative Answers / Paths
Valid routes:
1. Whittle frequency-domain spectral MLE for block-averaged continuous-time Ornstein-Uhlenbeck fluctuations yields tau = 9.99 min and FY2029 E_cond = 73.86 GWh (FY2031 106.87 GWh), inside the Step 1 band, filing FY2029.
2. Multi-scale Vanmarcke block-averaging variance-scaling NLS (15m through 120m rollups) yields tau = 10.13 min and FY2029 E_cond = 73.50 GWh, inside the Step 1 band, filing FY2029.
3. Huber-robust simultaneous continuous-time harmonic regression on refined irregular-poll modes yields mean-square slew rate 47,812.5 A^2/hr^2 and FY2030 E_eddy = 64.80 GWh, inside the Step 2 band, filing FY2029.
4. Hann-tapered weighted harmonic fit on refined irregular-poll modes yields mean-square slew rate 47,742.1 A^2/hr^2 and FY2030 E_eddy = 64.71 GWh, inside the Step 2 band, filing FY2029.
5. Amplitude-based Wirtinger Flow L-BFGS with 120-degree phase rounding recovers the identical 48-lateral phase partition, yielding FY2031 E[I_N^2] = 84,050 A^2 and FY2031 E_neutral = 145.78 GWh, inside the Step 3 band, filing FY2029.
6. Continuous unsnapped rank-2 Burer-Monteiro factorization directly (without discrete 120-degree rounding) yields FY2031 E[I_N^2] = 83,861 A^2 and FY2031 E_neutral = 145.45 GWh, inside the Step 3 band, filing FY2029.

Tempting wrong approaches:
1. Squaring 15-minute feeder interval averages directly (50.51 GWh in FY2029, shifting the trigger to FY2030 at 7.88% ULR) or linearly extrapolating 15m/30m variance (62.68 GWh), or resampling irregular SCADA polls onto a uniform 1-hour FFT (0.70 GWh in FY2030) or 30-minute cubic spline (1.51 GWh, shifting the trigger to FY2031): ruled out by Schedule TVEC-ULR-2028 Sections 2.1 and 2.2 and internal archive diagnostics (positive-MA block-integration 2*DeltaLL = 642.3 vs discrete AR(1) and 162.9 vs Matern-3/2; unaliased 1.415 and 2.685 cyc/hr spectral modes raising R^2 from 0.7052 to 0.9810).
2. Estimating neutral-return losses via balanced 1/3 phase splits, diagonal `I_m + I_m^2` OLS (9.45 / 12.71 GWh, pulling FY2029 ULR to 7.80% and returning NO_REOPENER), or underdetermined 1,176-feature degree-2 CV Ridge (24.27 / 96.37 GWh): ruled out by historical neutral-CT reconciliation showing R^2 = 0.2620 (diagonal OLS) and validation R^2 = 0.3406 (degree-2 Ridge) versus R^2 = 0.9958 under rank-2 three-phase phasor sensing, per Schedule Section 3.2.
