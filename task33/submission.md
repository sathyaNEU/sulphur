## Tags

Domain: Physical & Environmental Sciences
Subdomain: Sensor Calibration & Measurement Uncertainty
Analysis type: Data Quality, Monitoring & Alerting

## Final Recommendation

Suspend Class-A certification for four AURCC solar radiometry observatories (Atacama Crest, Pampa Salar, Elqui Ridge, and Huasco Bench) for the upcoming observing season under the consortium accreditation terms and retain active Class-A certification for three observatories (Vallenar Basin, Taltal Bluff, and Copiapo Mesa), rejecting the standard-pipeline determination that suspends Atacama Crest, Copiapo Mesa, Taltal Bluff, and Vallenar Basin while certifying Elqui Ridge, Huasco Bench, and Pampa Salar. Continuous-time broadband pyranometer availability separates Pampa Salar (fault-suppressed check arrivals) at 303.76 h from Vallenar Basin (fault-accelerated check arrivals) at 94.01 h. Manifold-pressure-conditioned ventilated pyrheliometer enclosure thermal drift separates positively pressurized Elqui Ridge at 265.83 h from relieved Copiapo Mesa at 115.13 h. De-synopted own-norm primary spectral-tracker fault attribution separates quiet upstream Huasco Bench at 270.82 h from high-gain downstream Taltal Bluff at 71.97 h.

## Supplementary Questions

### aurcc_observatory_status.csv
Seven-row accreditation registry export sorted descending by combined annual out-of-tolerance hours, listing observatory, region, elevation, three subsystem expectations, total hours, margin against 420.0 h, and certification status.

1. Expected 2027/28 broadband pyranometer out-of-tolerance daylight hours per year by observatory:
a. Atacama Crest: 266.60 h (admissible band 258.60 h to 274.60 h)
b. Copiapo Mesa: 118.40 h (admissible band 114.85 h to 121.96 h)
c. Elqui Ridge: 135.18 h (admissible band 131.12 h to 139.24 h)
d. Huasco Bench: 120.27 h (admissible band 116.66 h to 123.87 h)
e. Pampa Salar: 303.76 h (admissible band 294.65 h to 312.87 h)
f. Taltal Bluff: 138.84 h (admissible band 134.68 h to 143.60 h)
g. Vallenar Basin: 94.01 h (admissible band 91.19 h to 96.83 h)

2. Expected 2027/28 ventilated pyrheliometer enclosure thermal-drift out-of-tolerance hours per year by observatory:
a. Atacama Crest: 247.20 h (admissible band 239.78 h to 254.62 h)
b. Copiapo Mesa: 115.13 h (admissible band 111.68 h to 118.59 h)
c. Elqui Ridge: 265.83 h (admissible band 257.86 h to 273.81 h)
d. Huasco Bench: 85.01 h (admissible band 82.46 h to 87.56 h)
e. Pampa Salar: 101.46 h (admissible band 98.42 h to 104.51 h)
f. Taltal Bluff: 125.97 h (admissible band 122.19 h to 129.75 h)
g. Vallenar Basin: 140.41 h (admissible band 136.19 h to 144.62 h)

3. Expected 2027/28 primary spectral-tracker fault hours per year originating at each observatory:
a. Atacama Crest: 226.19 h (admissible band 217.74 h to 236.28 h)
b. Copiapo Mesa: 98.39 h (admissible band 94.72 h to 101.34 h)
c. Elqui Ridge: 116.89 h (admissible band 108.48 h to 120.40 h)
d. Huasco Bench: 270.82 h (admissible band 258.39 h to 280.54 h)
e. Pampa Salar: 122.82 h (admissible band 115.54 h to 128.88 h)
f. Taltal Bluff: 71.97 h (admissible band 69.81 h to 81.92 h)
g. Vallenar Basin: 109.30 h (admissible band 106.02 h to 113.50 h)

4. Combined 2027/28 annual out-of-tolerance hours, margin versus the 420.0 h suspension ceiling, and Class-A certification status by observatory (sorted descending):
a. Atacama Crest: 739.99 h (margin +319.99 h; status SUSPEND)
b. Pampa Salar: 528.04 h (margin +108.04 h; status SUSPEND)
c. Elqui Ridge: 517.91 h (margin +97.91 h; status SUSPEND)
d. Huasco Bench: 476.10 h (margin +56.10 h; status SUSPEND)
e. Vallenar Basin: 343.71 h (margin -76.29 h; status CERTIFY)
f. Taltal Bluff: 336.78 h (margin -83.22 h; status CERTIFY)
g. Copiapo Mesa: 331.93 h (margin -88.07 h; status CERTIFY)

### aurcc_accreditation_workbook.xlsx
Five-sheet metrology verification workbook opening on Accreditation_Summary with live cross-sheet sum, margin, status, and count formulas backed by Pyranometer_Occupancy, Enclosure_Thermal_Drift, Spectral_Tracker_Faults, and Archive_Diagnostics.

### aurcc_accreditation_briefing.pptx
Six-slide auditor briefing opening on Slide 1 with the suspension call and site-level burden chart, followed by subsystem decomposition, empirical findings for each instrument stream, and the verification summary table.

## Step-by-Step

### Independent step 1: 2027/28 broadband pyranometer out-of-tolerance daylight hours by observatory
1. Conform pyranometer_check_events.csv per AURCC-ACC-2627 Section 2.2 by normalizing mixed ISO-8601 and DD-MM-YYYY dates and removing 967 exact upload-retry duplicates on check_id from 83,207 raw records, recovering 82,240 unique timestamped verification checks across all seven observatories ordered by cumulative daylight operating hour, paired with scheduled annual daylight hours from solar_observing_calendar.csv (Pampa Salar 4520.0 h, Vallenar Basin 4320.0 h).
2. Test whether verification check arrivals are independent of latent calibration status by comparing mean inter-check gaps immediately preceding OUT_OF_TOLERANCE checks versus IN_TOLERANCE checks. At Pampa Salar, inter-check gaps lengthen during faulted spells (2.481 h vs 0.951 h, log gap ratio +0.959, fault-suppressed check arrivals), whereas at Vallenar Basin gaps compress sharply during faults (2.260 h vs 5.958 h, log gap ratio -0.970, fault-accelerated check arrivals), yielding closed-archive contrast F1 = +1.929 and proving bidirectional state-dependent observation intensity.
3. Fit a 4-parameter continuous-time 2-state Markov-Modulated Poisson Process (MMPP) by maximum likelihood on each observatory's full 5-year joint inter-check gaps and outcomes using Palm initial-state weighting p_init(s) = (pi_s * mu_s) / (pi_0 * mu_0 + pi_1 * mu_1), recovering latent occupancy pi_1 = lam01 / (lam01 + lam10) and observation-intensity ratios (Pampa Salar pi_1 = 6.720%, mu1/mu0 = 0.125; Vallenar Basin pi_1 = 2.176%, mu1/mu0 = 7.288), then multiply by scheduled 2027/28 daylight hours per AURCC-ACC-2627 Section 3.1. Raw check-fail shares (reflex) file Pampa Salar 40.35 h and Vallenar Basin 600.69 h, midpoint duration weighting files Pampa Salar 104.96 h and Vallenar Basin 248.31 h, and a non-informative 2-state CTMC MLE (rigorous) files Pampa Salar 81.59 h and Vallenar Basin 267.03 h; all three predict 0.000 on F1 against observed +1.929 (MMPP predicts +2.012).
4. Result: Expected 2027/28 broadband pyranometer out-of-tolerance hours are Atacama Crest 266.60 h (band 258.60 h to 274.60 h), Copiapo Mesa 118.40 h (114.85 h to 121.96 h), Elqui Ridge 135.18 h (131.12 h to 139.24 h), Huasco Bench 120.27 h (116.66 h to 123.87 h), Pampa Salar 303.76 h (294.65 h to 312.87 h), Taltal Bluff 138.84 h (134.68 h to 143.60 h), and Vallenar Basin 94.01 h (91.19 h to 96.83 h).

### Independent step 2: 2027/28 ventilated pyrheliometer enclosure thermal-drift hours by observatory
1. Conform enclosure_drift_quarterly.csv and manifold_barometry_weekly.csv per AURCC-ACC-2627 Section 2.2, removing 71 duplicate drift rows to recover 5,040 unique enclosure-quarters across 252 enclosures (36 per observatory across 2022 to 2026, preserving continuity on enclosure_id across optical mount replacements logged in instrument_mount_history.csv), removing 665 duplicate SCADA rows to recover 65,520 weekly pressure rows across 260 Mondays, converting 15,709 hPa readings to kPa by dividing by 10, and loading the 140 unique active enclosures (20 per observatory) from purge_operating_roster.csv.
2. Subtract local station barometric pressure from manifold supply pressure per enclosure across all 260 weeks to remove the 36.10 kPa Andean elevation gradient (deduped archive station means from 61.67 kPa at Atacama Crest to 97.77 kPa at Taltal Bluff). Every enclosure maintains one constant physical gauge-pressure polarity (mean |dP| = 1.25 kPa), splitting exactly 18 positive and 18 negative per observatory historically so pooled signed purge shifts cancel near zero (pooled signed t = +0.32) while symmetric unsigned |purge_flow_shift_pct| and climate covariates yield R^2 = 0.647. On the 2027/28 active roster, Elqui Ridge retains 18 positive and 2 negative enclosures under a +25.0% shift, whereas Copiapo Mesa retains 2 positive and 18 negative enclosures under a +25.0% shift.
3. Fit a log-link Gamma GLM on observatory intercepts, ambient temperature (slope 0.0922), dust index (slope 0.5597), housing age (slope 0.0922), unsigned |purge_flow_shift_pct| (slope 0.0240), and the directional gauge-pressure interaction sgn(dP) * purge_flow_shift_pct (slope 0.0520), then sum predicted quarterly drift hours over Q1 to Q4 for each observatory's 20 active enclosures using 5-year quarterly climatology and quarterly age progression (+0.25 yr per quarter) per AURCC-ACC-2627 Section 4.2. An unsigned |purge_shift| GLM (reflex) files Elqui Ridge 137.13 h and Copiapo Mesa 304.26 h, a pooled signed GLM (rigorous) files Elqui Ridge 138.20 h and Copiapo Mesa 306.66 h, and splitting on raw supply pressure above median files Elqui Ridge 116.13 h and Copiapo Mesa 258.21 h; all three are ruled out by closed-archive 2025 to 2026 stress-vs-relief contrast F2 (observed +1.723 vs golden +1.726, against unsigned 0.000 and pooled signed 0.000).
4. Result: Expected 2027/28 ventilated pyrheliometer enclosure thermal-drift hours are Atacama Crest 247.20 h (band 239.78 h to 254.62 h), Copiapo Mesa 115.13 h (111.68 h to 118.59 h), Elqui Ridge 265.83 h (257.86 h to 273.81 h), Huasco Bench 85.01 h (82.46 h to 87.56 h), Pampa Salar 101.46 h (98.42 h to 104.51 h), Taltal Bluff 125.97 h (122.19 h to 129.75 h), and Vallenar Basin 140.41 h (136.19 h to 144.62 h).

### Independent step 3: 2027/28 primary spectral-tracker fault hours by observatory
1. Conform spectral_residuals_hourly.csv and spectral_alert_events.csv per AURCC-ACC-2627 Section 2.2 by normalizing mixed dates and removing 793 duplicate telemetry rows and 8 duplicate alert rows, recovering 76,650 unique daylight hourly clear-sky residuals across seven observatories (10,950 hours per station) and 383 unique alert rows grouped into 322 unique episodes (261 single-alert and 61 multi-alert) paired with 2027/28 duty ratios in spectral_duty_schedule.csv (Huasco Bench 1.0400, Taltal Bluff 0.9700).
2. Strip the shared regional Andean synoptic aerosol field at every daylight hour using the cross-observatory median residual, then compute each observatory's quiet-period idiosyncratic noise floor via MAD after masking [-10, +22] daylight hours around every episode's earliest alert. Quiet noise floors differ sharply between quiet upstream benches (Huasco Bench 0.89 W/m^2 vs raw SD 14.95 W/m^2) and noisy high-gain downstream receivers (Taltal Bluff 3.16 W/m^2 vs raw SD 17.16 W/m^2), so downstream receivers cross the uniform 15.0 W/m^2 alarm threshold earlier than their quiet upstream origin (same-sign dual-alert timestamp lead -1.04 h) even though de-synopted own-norm departures start earlier at Huasco Bench (same-sign own-norm lead +3.88 h; de-synopted lag-3 CCF asymmetry F3 = +0.229).
3. Standardize each observatory's de-synopted hourly series by its quiet-period median and MAD, attribute each episode's single fixed duration strictly once to the observatory showing the earliest sustained own-norm departure (two consecutive hours with |z| >= 3.5 inside the [-9, +10] daylight-hour onset window around the episode's earliest alert) per AURCC-ACC-2627 Section 5.2, average over 5 years, and scale by 2027/28 duty ratio per Section 5.1. Peak-residual attribution (reflex) files Huasco Bench 64.48 h and Taltal Bluff 252.78 h, earliest-alert attribution (rigorous) files Huasco Bench 67.81 h and Taltal Bluff 249.68 h, raw un-deduplicated alert sums (direct) file Huasco Bench 180.13 h and Taltal Bluff 252.78 h, and assigning every multi-alert episode blindly to the smaller-peak observatory files Huasco Bench 180.13 h and Taltal Bluff 144.92 h; all four are ruled out by closed-archive F3 using the causal transfer prediction u_T(t) = g_hat * u_H(t - 3) (fitted gain g_hat = 0.821 over Huasco/Taltal episode windows [-9, +20]): observed lag-3 CCF asymmetry is +0.229 vs golden +0.190, against alert/peak rival -0.190 and direct 0.000.
4. Result: Expected 2027/28 primary spectral-tracker fault hours are Atacama Crest 226.19 h (band 217.74 h to 236.28 h), Copiapo Mesa 98.39 h (94.72 h to 101.34 h), Elqui Ridge 116.89 h (108.48 h to 120.40 h), Huasco Bench 270.82 h (258.39 h to 280.54 h), Pampa Salar 122.82 h (115.54 h to 128.88 h), Taltal Bluff 71.97 h (69.81 h to 81.92 h), and Vallenar Basin 109.30 h (106.02 h to 113.50 h).

### Combine
1. Sum the three disjoint subsystem expectations without weighting per AURCC-ACC-2627 Section 2.1 (excluding geomagnetic_magnetometer_hourly.csv and seismic_microtremor_survey.csv per Section 1.2) and test each observatory against the 420.0 h suspension ceiling: Atacama Crest 739.99 h (+319.99 h, SUSPEND), Pampa Salar 528.04 h (+108.04 h, SUSPEND), Elqui Ridge 517.91 h (+97.91 h, SUSPEND), Huasco Bench 476.10 h (+56.10 h, SUSPEND), Vallenar Basin 343.71 h (-76.29 h, CERTIFY), Taltal Bluff 336.78 h (-83.22 h, CERTIFY), and Copiapo Mesa 331.93 h (-88.07 h, CERTIFY).
2. Step independence and two-sided forcing: dropping Step 1 alone (raw fail share) drops Pampa Salar to 264.63 h and lifts Vallenar Basin to 850.40 h (wrong call Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Vallenar Basin); dropping Step 2 alone (unsigned GLM) drops Elqui Ridge to 389.20 h and lifts Copiapo Mesa to 521.05 h (wrong call Atacama Crest, Copiapo Mesa, Huasco Bench, Pampa Salar); dropping Step 3 alone (peak residual) drops Huasco Bench to 269.76 h and lifts Taltal Bluff to 517.59 h (wrong call Atacama Crest, Elqui Ridge, Pampa Salar, Taltal Bluff, Vallenar Basin). Over-correcting any single step also flips the call (Step 1 3.45x log-odds overshoot files Atacama Crest, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff; Step 2 2.10x majority-sign overshoot files Atacama Crest, Elqui Ridge, Huasco Bench, Pampa Salar, Vallenar Basin; Step 3 1.45x blind upstream reassignment files Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench).
3. Margins and archive verification: the thinnest decision margin sits at Huasco Bench (476.10 h, +56.10 h vs 420.0 h, 6.35x its 96-variant spread of 8.84 h; minimum margin-to-spread ratio across all seven sites is 6.35x at Huasco Bench). Across all 96 Cartesian estimator combinations (4 x 4 x 6 variants) there are 0 call flips and minimum clearance stays 47.26 h; all six +/-20% step-effect forcing perturbations hold the identical four-suspended call (minimum margin 15.49 h); and composite closed-archive normalized RMS discrepancy across F1, F2, and F3 is 0.101 for the golden against 1.000 direct (9.9x) and 1.335 for rigorous and reflex pipelines (13.2x).

## Alternative Answers / Paths

Valid routes:
1. Conditional 2-state MMPP MLE (omitting the Palm initial-state term) on Step 1: files Pampa Salar 303.77 h and Vallenar Basin 93.17 h, sitting inside Step 1 bands and holding the exact four-suspended call (Atacama Crest, Elqui Ridge, Huasco Bench, Pampa Salar).
2. Seasonal-stratified Austral Summer/Winter MMPP MLE or weakly regularized MAP MMPP (l2 = 0.02) on Step 1: seasonal MMPP files Pampa Salar 308.13 h and Vallenar Basin 94.23 h; MAP MMPP files Pampa Salar 303.94 h and Vallenar Basin 94.09 h; both stay inside bands and hold the call.
3. Log-OLS with Duan smearing or continuous normalized dP * purge_flow_shift_pct Gamma GLM on Step 2: log-OLS Duan smearing files Elqui Ridge 265.20 h and Copiapo Mesa 114.85 h; continuous normalized dP Gamma GLM files Elqui Ridge 266.09 h and Copiapo Mesa 115.27 h; both sit inside Step 2 bands and hold the call.
4. Observatory-specific directional interaction slopes in the log-link Gamma GLM on Step 2: files Elqui Ridge 266.92 h and Copiapo Mesa 115.09 h, inside Step 2 bands and holding the call.
5. Cross-observatory trimmed-mean synoptic stripping with IQR scaling (|z| >= 3.0), Huber M-estimator synoptic stripping with trimmed-SD scaling (|z| >= 4.0), or leave-one-out median synoptic stripping with MAD scaling (LOO-Med/MAD) on Step 3: trimmed-mean/IQR files Huasco Bench 262.08 h and Taltal Bluff 75.85 h; Huber/trimmed-SD files Huasco Bench 262.08 h and Taltal Bluff 75.85 h; LOO-Med/MAD files Huasco Bench 262.08 h and Taltal Bluff 75.85 h; all stay inside Step 3 bands and hold the call.
6. CUSUM change-point onset detection (slack 1.5, trigger 5.5) or alternative [-10, +6] onset window on median/MAD de-synopted residuals for Step 3, combined with all 96 Cartesian combinations: CUSUM files Huasco Bench 276.85 h and Taltal Bluff 74.11 h; [-10, +6] files Huasco Bench 270.82 h and Taltal Bluff 79.93 h; every Cartesian combination clears 420.0 h by at least 47.26 h and calls Atacama Crest, Elqui Ridge, Huasco Bench, Pampa Salar.

Tempting wrong approaches:
1. Standard textbook and reflex pipelines (raw check-fail shares or non-informative 2-state CTMC MLE on Step 1, unsigned |purge_shift| or pooled signed Gamma GLM omitting weekly barometry on Step 2, and earliest-alert-timestamp or peak-residual attribution on Step 3): reflex files Pampa Salar 40.35 h, Vallenar Basin 600.69 h, Elqui Ridge 137.13 h, Copiapo Mesa 304.26 h, Huasco Bench 64.48 h, and Taltal Bluff 252.78 h (wrong call Atacama Crest, Copiapo Mesa, Taltal Bluff, Vallenar Basin); rigorous textbook files Pampa Salar 81.59 h, Vallenar Basin 267.03 h, Elqui Ridge 138.20 h, Copiapo Mesa 306.66 h, Huasco Bench 67.81 h, and Taltal Bluff 249.68 h (wrong call Atacama Crest, Copiapo Mesa, Taltal Bluff, Vallenar Basin). Both are ruled out by AURCC-ACC-2627 Section 6.1 ('empirically consistent with the complete 2022 to 2026 observational archives') and closed-archive data checks F1, F2, and F3 (composite normalized RMS 1.335 vs 0.101 golden).
2. Direct raw historical averages, gap/threshold cutoffs, or single-step heuristic repairs (midpoint duration weighting giving Pampa Salar 104.96 h and wrong call Atacama Crest, Elqui Ridge, Huasco Bench, Vallenar Basin; raw supply_pressure > median split confounded by elevation giving Elqui Ridge 116.13 h and wrong call Atacama Crest, Copiapo Mesa, Huasco Bench, Pampa Salar; assigning every multi-alert episode blindly to the smaller-peak observatory giving Huasco Bench 180.13 h and Taltal Bluff 144.92 h and wrong call Atacama Crest, Elqui Ridge, Pampa Salar; 12h/12%/12 W/m^2 cutoff filters giving wrong call Atacama Crest, Copiapo Mesa, Vallenar Basin [3 suspended]; direct raw averages giving wrong call Atacama Crest, Copiapo Mesa, Taltal Bluff, Vallenar Basin): every shortcut fails its subsystem bands and misses the certification call, ruled out by AURCC-ACC-2627 Section 6.1 and closed-archive data checks F1, F2, and F3 (direct composite normalized RMS 1.000 vs 0.101 golden).
