## Tags
Domain: Energy Systems and Utilities (Distribution Losses and Energy Balance)
Task Type: Statutory Tariff Reopener Timing Determination
Analysis Type: Data Extraction and Conformation (ETL / Pipeline Build)

## Final Recommendation
File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, rejecting deferral to FY2030, FY2031, or no reopener. Under Schedule TVEC-ULR-2028, medium-voltage feeder cascading fault energy loss reaches 75.79 GWh in FY2029 and 101.68 GWh in FY2031 at an endogenous branching ratio of 0.6277. Frequency-dependent harmonic eddy-current loss driven by an unaliased continuous-time current slew rate of 47,819.5 A^2/hr^2 adds 64.81 GWh in FY2030 and 66.79 GWh in FY2031. Community battery storage electrochemical ohmic loss driven by 32.82 mOhm of FY2031 annual resistance growth reaches 76.33 GWh in FY2030 and 164.03 GWh in FY2031.

## Supplementary Questions

### torrens_fy2028_ulr_reopener_model.xlsx
Formula-linked workbook opening on Reopener_Determination with the FY2029 filing determination and FY2028 to FY2031 loss projections across eight tabs.

1. Medium-voltage feeder cascading fault energy loss parameters and projections:
a. Endogenous cascade branching ratio eta: 0.6277 (band 0.6057 to 0.6497)
b. FY2029 cascading fault energy loss E_cascade: 75.79 GWh/yr (band 73.14 to 78.45 GWh/yr)
c. FY2031 cascading fault energy loss E_cascade: 101.68 GWh/yr (band 98.12 to 105.23 GWh/yr)

### torrens_fy2028_ulr_regulatory_brief.pptx
Six-slide statutory briefing deck opening on Slide 1 with the FY2029 trigger call and charts for the annual loss profile and each loss driver.

2. Frequency-dependent harmonic eddy-current slew rate and projections:
a. Continuous-time mean-square current slew rate E[(dI/dt)^2]: 47,819.5 A^2/hr^2 (band 46,146 to 49,493 A^2/hr^2)
b. FY2030 harmonic eddy-current loss E_eddy: 64.81 GWh/yr (band 62.55 to 67.08 GWh/yr)
c. FY2031 harmonic eddy-current loss E_eddy: 66.79 GWh/yr (band 64.46 to 69.13 GWh/yr)

### torrens_fy2028_ulr_pipeline.py
Standalone Python reproduction script that invokes torrens_energy_balance_etl.py on the raw operating records and rebuilds all FY2028 to FY2031 figures.

3. Community battery storage cycle-fatigue resistance growth and ohmic loss projections:
a. FY2031 annual internal resistance growth Delta R: 32.82 mOhm/yr (band 28.72 to 36.93 mOhm/yr)
b. FY2030 community BESS ohmic loss E_bess: 76.33 GWh/yr (band 68.69 to 83.96 GWh/yr)
c. FY2031 community BESS ohmic loss E_bess: 164.03 GWh/yr (band 145.86 to 182.20 GWh/yr)

## Step-by-Step

Independent step 1: Medium-voltage feeder cascading fault energy loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `mv_fault_events_2025_2027.sqlite` per Schedule TVEC-ULR-2028 Section 1.2, quarantining 243 diagnostic frames, resolving superseded amendment revisions, converting mixed energy units, and conforming 7,695 MV fault events across 12 feeders over 26,280 hours with mean energy 14.4857 MWh per fault.
2. Tested historical inter-event dispersion across weekly 168-hour windows: the empirical Fano factor across the 12 feeders is 8.17 versus 1.00 under a memoryless Poisson process, matching the theoretical self-exciting Hawkes asymptotic value 7.22.
3. Fitted a stationary exponential-kernel Hawkes point process by maximum likelihood to exact UTC event timestamps, obtaining primary arrival rate 0.009084 faults per feeder-hour, endogenous branching ratio 0.6277, and decay rate 0.4628 per hour.
4. Projected equilibrium fault arrivals through `mu_0 * L_y / (1 - eta * phi_y)` using `L_y` and `phi_y` from `tvec_fy2028_2031_network_outlook.xlsx`, yielding 39.92 GWh (FY2028), 75.79 GWh (FY2029), 88.70 GWh (FY2030), and 101.68 GWh (FY2031). Scaling historical fault rates linearly by `L_y * phi_y` gives 54.80 GWh in FY2029 and 61.80 GWh in FY2031, and a single-generation 3-hour burst split gives 49.98 GWh and 55.20 GWh; both are ruled out by Schedule Section 2.1 and the empirical Fano factor of 8.17.
5. Result: endogenous branching ratio 0.6277 (band 0.6057 to 0.6497), FY2029 cascading fault energy loss 75.79 GWh/yr (band 73.14 to 78.45 GWh/yr), and FY2031 cascading fault energy loss 101.68 GWh/yr (band 98.12 to 105.23 GWh/yr).

Independent step 2: Frequency-dependent harmonic eddy-current loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `inverter_harmonic_current_polls_2025_2027.ndjson`, quarantining 265 diagnostic frames, rejecting 367 late stale historical backfills, converting kA to A, and conforming 8,400 irregular SCADA current polls with mean sampling interval 1.00 hours (mean Nyquist limit 0.50 cyc/hr).
2. Performed unaliased non-uniform Lomb-Scargle peak detection directly on raw UTC timestamps up to 3.5 cyc/hr, followed by continuous sub-grid variable-projection frequency refinement (minimizing joint multi-sinusoid residual sum of squares to 1e-8 cyc/hr), locating four narrowband periodic current modes at 0.0416666, 0.0833331, 1.4150000, and 2.6849992 cyc/hr, with the upper two sitting well above the 0.50 cyc/hr mean hourly Nyquist limit.
3. Fitted all four continuous-time sinusoidal components simultaneously by ordinary least squares on the raw irregular timestamps at the refined continuous frequencies, recovering variance fit R^2 = 0.9825 (versus R^2 = 0.7109 using only modes below 0.50 cyc/hr) and integrating continuous-time mean-square slew rate `0.5 * sum((2*pi*f_k)^2 * A_k^2)` to 47,819.5 A^2/hr^2.
4. Applied Schedule Section 2.2 with `c_eddy = 0.0074` W/(A^2/hr^2) and `gamma_y` from `tvec_fy2028_2031_network_outlook.xlsx`, producing 34.28 GWh (FY2028), 43.39 GWh (FY2029), 64.81 GWh (FY2030), and 66.79 GWh (FY2031). Uniform 1-hour resampling plus FFT (0.69 GWh in FY2030), 30-minute cubic spline analytic derivative (1.53 GWh), and shortest-gap finite differences on gaps <= 0.50 hr (6.16 GWh) alias away or sinc-attenuate the two high-frequency modes and are ruled out by the raw irregular-timestamp spectrum.
5. Result: continuous-time mean-square current slew rate 47,819.5 A^2/hr^2 (band 46,146 to 49,493 A^2/hr^2), FY2030 harmonic eddy-current loss 64.81 GWh/yr (band 62.55 to 67.08 GWh/yr), and FY2031 harmonic eddy-current loss 66.79 GWh/yr (band 64.46 to 69.13 GWh/yr).

Independent step 3: Community BESS electrochemical ohmic loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `bess_5min_soc_telemetry_2025_2027.csv`, `bess_rack_impedance_tests_2025_2027.csv`, and `bess_fy2028_2031_dispatch_profiles.csv`, aligning South Australian ACST/ACDT clocks including the April autumn DST fold window, unwrapping 16-bit sequence rollovers, and conforming 27,648 historical 5-minute SoC rows (48 racks), 144 annual EIS tests, and 23,040 FY2028 to FY2031 dispatch rows.
2. Extracted closed-loop State-of-Charge hysteresis ranges from each rack's 5-minute SoC trajectory via ASTM E1049 4-point Rainflow counting (weighting closed full cycles at 1.0 and residual half-cycles at 0.5) and fitted nonlinear least squares against the three-year mean annual EIS resistance growth per rack, yielding coefficient `alpha = 0.02526`, super-linear exponent `beta = 2.610`, and 48-rack fit R^2 = 0.9988.
3. Evaluated the fitted Rainflow fatigue law across the four annual 5-minute dispatch profiles, accumulating end-of-year fleet resistance from fresh `R_0 = 3.5` mOhm up to 76.41 mOhm by FY2031 (FY2031 annual increment 32.82 mOhm) and computing `N_racks(y) * R_int(y) * I_rms(y)^2 * 8,760` from `tvec_fy2028_2031_network_outlook.xlsx` to obtain 10.90 GWh (FY2028), 33.39 GWh (FY2029), 76.33 GWh (FY2030), and 164.03 GWh (FY2031).
4. Tested alternative cycle summaries on the same 48 historical racks: daily max-minus-min Depth-of-Discharge yields R^2 = 0.3996 (66.82 GWh in FY2031), linear Equivalent Full Cycles throughput yields R^2 = 0.4069, and local peak-to-valley turning-point swings yield R^2 = 0.6515 (105.60 GWh in FY2031); all three fail to reconcile the 48-rack EIS archive and are ruled out under Schedule Section 3.2.
5. Result: FY2031 annual internal resistance growth 32.82 mOhm/yr (band 28.72 to 36.93 mOhm/yr), FY2030 community BESS ohmic loss 76.33 GWh/yr (band 68.69 to 83.96 GWh/yr), and FY2031 community BESS ohmic loss 164.03 GWh/yr (band 145.86 to 182.20 GWh/yr).

Combine
1. Assembling the three independent loss trajectories with fixed core and station auxiliary loss of 18.00 GWh/yr over net billed metered sales `E_gross_sales(y) - E_cascade(y)` per Schedule TVEC-ULR-2028 Section 3.1 gives projected statutory ULR of 6.78% in FY2028 (-1.72 pp vs the 8.50% ceiling), 8.96% in FY2029 (+0.46 pp above the ceiling), 10.91% in FY2030, and 11.03% in FY2031.
2. Torrens Valley Energy Co-operative Ltd first crosses the 8.50% statutory reopener ceiling in FY2029. The three unrelated registers in the archive (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, and `sa_streetlighting_luminaire_schedule_2028.xlsx`) sit outside Schedule Sections 2 and 3 and do not affect the determination.
3. Under standard estimation shortcuts (linear fault scaling, cubic-spline harmonic gradients, and daily max-min BESS swings), projected ULR remains at 4.50% to 5.11% through FY2031 and incorrectly returns NO_REOPENER; even losing any single physical mechanism alone pushes FY2029 ULR below 8.50% (7.77%, 6.73%, or 8.39%) and reverses the trigger year.

## Alternative Answers / Paths
Valid routes:
1. Two-exponential sum kernel Hawkes MLE (with cascade decay rates bounded at omega >= 0.05 /hr) for MV fault cascades yields eta = 0.6316 and FY2029 E_cascade = 76.75 GWh (FY2031 103.75 GWh), inside the Step 1 band, filing FY2029.
2. Veen-Schoenberg EM branching deconvolution for MV fault cascades yields eta = 0.6277 and FY2029 E_cascade = 75.79 GWh, inside the Step 1 band, filing FY2029.
3. Huber-robust simultaneous continuous-time harmonic regression on refined irregular-poll modes yields mean-square slew rate 47,755.2 A^2/hr^2 and FY2030 E_eddy = 64.73 GWh, inside the Step 2 band, filing FY2029.
4. Hann-tapered weighted harmonic fit on refined irregular-poll modes yields mean-square slew rate 47,746.9 A^2/hr^2 and FY2030 E_eddy = 64.72 GWh, inside the Step 2 band, filing FY2029.
5. Log-log OLS with lognormal bias correction on ASTM E1049 4-point Rainflow cycles yields FY2031 Delta R = 32.54 mOhm and FY2031 E_bess = 162.85 GWh, inside the Step 3 band, filing FY2029.
6. ASTM E1049 3-point cyclic-reordered Rainflow NLS yields FY2031 Delta R = 30.74 mOhm and FY2031 E_bess = 154.75 GWh, inside the Step 3 band, filing FY2029.

Tempting wrong approaches:
1. Scaling historical MV fault rates linearly by `L_y * phi_y` (54.80 GWh in FY2029, shifting the trigger to FY2030 at 7.77% ULR) or resampling irregular SCADA polls onto a uniform 30-minute cubic spline or 1-hour FFT (1.53 or 0.69 GWh in FY2030, shifting the trigger to FY2031 or NO_REOPENER): ruled out by Schedule TVEC-ULR-2028 Sections 2.1 and 2.2 and internal archive data checks (weekly Fano factor 8.17 vs Poisson 1.00 and unaliased 1.415 and 2.685 cyc/hr spectral modes raising R^2 from 0.7109 to 0.9825).
2. Estimating community BESS impedance growth from daily max-minus-min DoD swings (66.82 GWh in FY2031, pulling FY2029 ULR to 8.39% and shifting the trigger to FY2030) or local peak-to-valley turning points (105.60 GWh in FY2031): ruled out by the 48-rack EIS archive data check showing R^2 = 0.3996 (daily max-min) and R^2 = 0.6515 (local turning points) versus R^2 = 0.9988 under ASTM E1049 closed-loop hysteresis counting, per Schedule Section 3.2.
