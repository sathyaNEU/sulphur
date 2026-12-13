## Tags

Domain: Engineering and Physical Sciences / Energy Systems & Utilities
Task type: Distribution Losses & Energy Balance
Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)

## Final Recommendation

Certify Norddal, Stryn, and Volda as compliant for the 2028 Elhub 15-minute settlement transition, and place Aurland, Gloppen, and Sunnylven on statutory reserve hold. Across the three independent 2028 settlement exposure streams, technical line losses run Aurland 3533.3 MWh, Gloppen 2436.1 MWh, Norddal 3248.5 MWh, Stryn 2115.5 MWh, Sunnylven 2284.9 MWh, and Volda 2084.8 MWh; unbilled revenue-meter harmonic drift runs Aurland 652.5 MWh, Gloppen 1258.2 MWh, Norddal 609.2 MWh, Stryn 574.0 MWh, Sunnylven 577.2 MWh, and Volda 532.8 MWh; and 15-minute settlement imbalance overshoot runs Aurland 1806.6 MWh, Gloppen 1348.6 MWh, Norddal 86.7 MWh, Stryn 112.8 MWh, Sunnylven 2078.7 MWh, and Volda 173.6 MWh.

## Supplementary Questions

### nordfjord_2028_loss_reserve_schedule.csv

One row per balancing district carrying conformed 2028 E1, E2, E3, combined total exposure, Schedule A ceiling, margin, and compliance status (Protocol wording Compliant or Statutory Reserve Hold is equivalent to CERTIFY or RESERVE_HOLD, and either Margin sign convention Total minus Ceiling or Ceiling minus Total is acceptable when clearly labelled).

1. Projected 2028 calendar-aligned quadratic technical line losses (E1, MWh) by balancing district:
   a. Aurland: 3533.3 MWh (band 3427.3 to 3639.3 MWh)
   b. Gloppen: 2436.1 MWh (band 2363.0 to 2509.1 MWh)
   c. Norddal: 3248.5 MWh (band 3151.0 to 3346.0 MWh)
   d. Stryn: 2115.5 MWh (band 2052.0 to 2178.9 MWh)
   e. Sunnylven: 2284.9 MWh (band 2216.4 to 2353.5 MWh)
   f. Volda: 2084.8 MWh (band 2022.3 to 2147.4 MWh)

2. Projected 2028 unbilled revenue-meter CT harmonic-drift losses (E2, MWh) by balancing district:
   a. Aurland: 652.5 MWh (band 633.0 to 672.1 MWh)
   b. Gloppen: 1258.2 MWh (band 1220.4 to 1295.9 MWh)
   c. Norddal: 609.2 MWh (band 590.9 to 627.5 MWh)
   d. Stryn: 574.0 MWh (band 556.8 to 591.2 MWh)
   e. Sunnylven: 577.2 MWh (band 559.9 to 594.5 MWh)
   f. Volda: 532.8 MWh (band 516.9 to 548.8 MWh)

3. Projected 2028 15-minute Elhub settlement imbalance overshoot exposure (E3, MWh) by balancing district:
   a. Aurland: 1806.6 MWh (band 1670.0 to 1915.0 MWh)
   b. Gloppen: 1348.6 MWh (band 1215.0 to 1455.0 MWh)
   c. Norddal: 86.7 MWh (band 67.5 to 110.4 MWh)
   d. Stryn: 112.8 MWh (band 86.8 to 141.5 MWh)
   e. Sunnylven: 2078.7 MWh (band 1895.0 to 2170.0 MWh)
   f. Volda: 173.6 MWh (band 165.0 to 200.5 MWh)

### nordfjord_2028_settlement_conformation.xlsx

Six-sheet analytical workbook opening on Compliance_Summary with the certification verdict, followed by Technical_Losses_2028, Meter_Drift_Replay, Imbalance_Support, Cross_Archive_Checks, and Protocol_Notes.

### nordfjord_2028_conformation_pipeline.py

Runnable Python conformation script invoking nordfjord_elhub_staging_etl.py on raw operational exports and reproducing all 2028 district figures and the output CSV with control assertions.

## Step-by-Step

### Independent step 1: 2028 calendar-aligned quadratic technical line losses by district

1. Ingest `elhub_feeder_daily_telemetry_2021_2026.csv`, `fjord_maritime_dispatch_log_2021_2026.csv`, and `fjord_maritime_contracts_2028.csv` through `nordfjord_elhub_staging_etl.py` intact (retaining its base-pull watermark deduplication fence, resolving formal market amendments over base transfers, excluding CANCELLED_TEST rows, and normalizing kWh to MWh) to obtain 2,191 clean historical days per district (2021-01-01 to 2026-12-31) and 366 contracted days for leap year 2028.
2. Compute the hurried ISO-week loss template on 2024-2026 (`Aurland` 3280.0, `Gloppen` 2291.9, `Norddal` 3759.0, `Stryn` 2377.2, `Sunnylven` 2151.1, `Volda` 2319.3 MWh) and the smooth Gregorian Fourier-6 spline on raw losses (`Aurland` 3366.6, `Norddal` 3635.0 MWh). Both fail the held-out 2026 pulse-day cross-check F1 (`0.6277` and `0.5937` mean relative error vs `0.0066` for the deconvolved quadratic model) because 2026 includes ISO week 53 and 2028 is a leap year shifting Gregorian maritime campaigns by two to three weekdays against weekday residential base load.
3. For each district across 2021-2026, regress daily feeder load on weekday indicators, four annual Fourier harmonics (`cos` and `sin` of `2*pi*h*doy/365.25` for `h=1..4`), weekend-by-season interactions (`weekend * cos(2*pi*doy/365.25)` and `weekend * sin(2*pi*doy/365.25)`), and daily maritime berth tonnage to separate weekday-anchored base demand from calendar-date dispatch load (preserving residual load variance), then fit the district quadratic resistive loss curve (`loss = beta*L + alpha*L^2`) via OLS.
4. Evaluate the fitted load and quadratic loss equations across all 366 days of 2028 using exact 2028 Gregorian weekdays and scheduled 2028 berth tonnage from `fjord_maritime_contracts_2028.csv`, including the daily weather load variance Jensen term `alpha*sigma^2` where `sigma^2` is the unbiased OLS residual variance `RSS / (n - p)` from the first-stage load regression.
5. Result: 2028 technical line losses E1 are Aurland 3533.3 MWh (band 3427.3 to 3639.3), Gloppen 2436.1 MWh (2363.0 to 2509.1), Norddal 3248.5 MWh (3151.0 to 3346.0), Stryn 2115.5 MWh (2052.0 to 2178.9), Sunnylven 2284.9 MWh (2216.4 to 2353.5), and Volda 2084.8 MWh (2022.3 to 2147.4).

### Independent step 2: 2028 unbilled revenue-meter CT harmonic-drift losses by district

1. Ingest `ci_meter_monthly_reconciliation_2023_2026.csv`, `ct_calibration_field_register_2023_2026.csv`, and `calibration_schedule_2028.csv` through `nordfjord_elhub_staging_etl.py` intact, restricting to the 420 active 2028 meters (70 per district, 20,160 balanced meter-months across 2023-01 to 2026-12).
2. Reconstruct each meter's exact integer months elapsed since its prior CT calibration (`tau`) from `last_pre2023_cal_date` and completed calibration visits in `ct_calibration_field_register_2023_2026.csv`, resetting `tau` to 0 at every completed visit. Carrying 2026 trailing discrepancies flat (`Gloppen` 726.4, `Stryn` 1596.6 MWh) or fitting district-month demeaned cross-sectional OLS without meter fixed effects (`gammas`: EV_FAST_HUB 0.00293, AQUA_INVERTER 0.00176, COMMERCIAL_HV 0.00057 /mo; `Gloppen` 1121.4 MWh) fails the historical calibration-reset drop cross-check F2 (`1.0000` and `0.1319` error vs `0.0363` for within-meter TWFE) because persistent sub-bus meter offsets confound cross-sectional age and recent 2026 calibrations in Gloppen invert against Q1-2028 resets in Stryn.
3. Fit fractional monthly discrepancy (`discrepancy_mwh / billed_mwh`) on elapsed months since reset interacted with harmonic class using exact two-way within-meter and district-month fixed effects, recovering per-month harmonic drift rates EV_FAST_HUB 0.00320, AQUA_INVERTER 0.00201, and COMMERCIAL_HV 0.00078.
4. Replay all 420 active meters month-by-month through the 2027 Elhub migration calibration moratorium (+12 months with zero field calibrations per Protocol NK-2028-B4) and all twelve months of 2028, resetting `tau` to 0 on each meter's scheduled 2028 calibration month in `calibration_schedule_2028.csv`, and multiply by each meter's 2023-2026 seasonal monthly billed throughput.
5. Result: 2028 unbilled revenue-meter harmonic-drift losses E2 are Aurland 652.5 MWh (band 633.0 to 672.1), Gloppen 1258.2 MWh (1220.4 to 1295.9), Norddal 609.2 MWh (590.9 to 627.5), Stryn 574.0 MWh (556.8 to 591.2), Sunnylven 577.2 MWh (559.9 to 594.5), and Volda 532.8 MWh (516.9 to 548.8).

### Independent step 3: 2028 15-minute settlement imbalance overshoot exposure by district

1. Ingest `hourly_imbalance_settlement_2025_2026.csv` (17,520 hourly observations per district) and `substation_pq_5min_samples_2025_2026.csv` (72 complete 24-hour 5-minute PQ monitoring campaigns per district) through `nordfjord_elhub_staging_etl.py` intact.
2. Evaluating overshoot directly at 60-minute hourly grain (`Sunnylven` 1.2, `Volda` 129.6 MWh), applying textbook i.i.d. sqrt(4) = 2.0 variance scaling (`Sunnylven` 493.2, `Volda` 2451.7 MWh), downscaling hourly autocorrelation via continuous-time OU (`Sunnylven` 2.7, `Volda` 159.5 MWh), or pooling a single network PQ support ratio (`kappa_pooled` = 1.854; `Sunnylven` 323.5, `Volda` 1943.2 MWh) all fail the PQ 15-minute 1.5-SD tail reproduction cross-check F3 (`0.7106` hourly, `1.9447` iid, `0.6168` OU, `1.6265` pooled vs `0.0147` district-specific PQ support).
3. For each district, remove each 24-hour campaign's mean and the district's 5-minute time-of-day diurnal profile from `substation_pq_5min_samples_2025_2026.csv`, aggregate residuals into exact 15-minute (3-slot) and 60-minute (12-slot) blocks, and compute the empirical 15-min/60-min variance support ratio `kappa = SD(15-min) / SD(60-min)` using sample `ddof=1` PQ SDs: Aurland 2.346, Gloppen 2.355, Norddal 1.253, Stryn 1.329, Sunnylven 2.775, and Volda 1.067.
4. Integrate `0.25 * 35,136 * E[max(0, X_15 - B)]` under `X_15 ~ Normal(mu_hi, (kappa * sd_hi)^2)` using each district's observed 2025-2026 hourly mean imbalance `mu_hi` and sample `ddof=1` hourly standard deviation `sd_hi` from `hourly_imbalance_settlement_2025_2026.csv` against Schedule A tolerance bands B (`Aurland` 5.05, `Gloppen` 5.40, `Norddal` 4.45, `Stryn` 4.75, `Sunnylven` 6.05, `Volda` 3.65 MW).
5. Result: 2028 15-minute imbalance overshoot E3 is Aurland 1806.6 MWh (band 1670.0 to 1915.0), Gloppen 1348.6 MWh (1215.0 to 1455.0), Norddal 86.7 MWh (67.5 to 110.4), Stryn 112.8 MWh (86.8 to 141.5), Sunnylven 2078.7 MWh (1895.0 to 2170.0), and Volda 173.6 MWh (165.0 to 200.5).

### Combine

1. Summing `E1 + E2 + E3` per Protocol NK-2028-B4 Section 3.0 and comparing against Schedule A ceilings (`E_total <= C` certifies): Aurland 5992.4 vs 5840.0 (+152.4, RESERVE_HOLD), Gloppen 5042.8 vs 4780.0 (+262.8, RESERVE_HOLD), Norddal 3944.4 vs 4120.0 (-175.6, CERTIFY), Stryn 2802.3 vs 3180.0 (-377.7, CERTIFY), Sunnylven 4940.9 vs 3950.0 (+990.9, RESERVE_HOLD), and Volda 2791.3 vs 2940.0 (-148.7, CERTIFY).
2. Independence verified by single-step drops: omitting Step 1 flips Aurland, Norddal, and Volda (certifying Aurland, Stryn); omitting Step 2 flips Aurland, Gloppen, and Stryn (certifying Aurland, Gloppen, Norddal, Volda); omitting Step 3 flips all six districts (certifying Aurland, Gloppen, Sunnylven); omitting all three inverts all six districts (certifying Aurland, Gloppen, Sunnylven).
3. All 1728 Cartesian combinations of the 12 x 12 x 12 core variant batteries keep the exact golden certification call with zero flips (min margin 120.7 MWh on Volda); expanding Step 3 to include unbiased DF-corrected, additive-orthogonal, empirical-convolution, 2026-only, and hour-of-day heteroskedastic rivals also yields zero flips across all joint combinations (thinnest margin +43.5 MWh single-step and +34.5 MWh joint worst-case on Aurland).

## Alternative Answers / Paths

Valid routes:
1. Step 1 fitted on 2022-2026 with six Fourier harmonics and Huber robust quadratic loss regression yields Aurland 3526.3, Gloppen 2436.1, Norddal 3248.5, Stryn 2116.3, Sunnylven 2277.1, Volda 2080.4 MWh (OLS with unconstrained intercept on 2021-2026 yields Aurland 3533.6, Norddal 3248.4 MWh; same certification call).
2. Step 2 within-meter first-differences net of district-month means yields Aurland 659.2, Gloppen 1269.9, Norddal 616.2, Stryn 578.5, Sunnylven 585.3, Volda 539.3 MWh (throughput-weighted WLS TWFE on 2024-2026 yields Gloppen 1256.7, Stryn 573.6 MWh; same certification call).
3. Step 3 Fourier-4 PQ diurnal detrending with empirical rescaled hourly residuals yields Aurland 1805.6, Gloppen 1327.7, Sunnylven 2095.9, Volda 194.0 MWh (median-detrended PQ ramps with Student-t df=40 yields Sunnylven 2096.8, Volda 192.8 MWh; same certification call).
4. Step 3 additive orthogonal variance decomposition (`Var(X_60_hourly) + Var_unbiased(PQ_15 - PQ_60)`) yields Aurland 1787.0, Gloppen 1255.9, Norddal 82.9, Stryn 113.8, Sunnylven 1963.1, Volda 170.9 MWh (same certification call).
5. Step 3 exact non-parametric empirical convolution (`X_60_hourly + (PQ_15 - PQ_60)`, achieving F3 = 0.0098) yields Aurland 1712.5, Gloppen 1238.5, Norddal 77.5, Stryn 108.7, Sunnylven 1896.9, Volda 185.6 MWh (same certification call).
6. Step 3 ANOVA degrees-of-freedom corrected support ratio (`71*23` df for 60-min and `71*96` df for intra-hour PQ residuals) yields Aurland 1697.7, Gloppen 1258.8, Norddal 82.1, Stryn 106.0, Sunnylven 1944.2, Volda 171.2 MWh (same certification call).

Tempting wrong approaches:
1. Legacy ISO-week loss template + 2026 trailing meter discrepancy + textbook i.i.d. sqrt(4) 15-minute imbalance scaling (reflex route) yields Aurland 4636.7, Gloppen 3678.4, Norddal 5551.6, Stryn 4992.3, Sunnylven 3031.8, Volda 5391.0 MWh, certifying Aurland, Gloppen, Sunnylven and inverting all six districts. Ruled out by Protocol NK-2028-B4 Section 5.1 ("estimates shall rest on the specification that best reproduces historical out-of-sample cross-check diagnostics across the archived operating periods") because its closed-archive cross-check error is 1.1908 vs 0.0192 (62x worse across F1, F2, and F3).
2. Smooth Gregorian Fourier-6 plus day-of-week spline on daily losses + district-month demeaned cross-sectional OLS on meter calibration age without meter fixed effects and without 2028 reset replay + continuous-time OU hourly autocorrelation downscaling yields Aurland 4278.4, Gloppen 3533.9, Norddal 4874.6, Stryn 4794.9, Sunnylven 2979.7, Volda 3542.8 MWh, certifying Aurland, Gloppen, Sunnylven and inverting all six districts. Ruled out by Protocol NK-2028-B4 Section 5.1 and standard panel/support econometrics because its closed-archive cross-check error is 0.4474 vs 0.0192 (23x worse, with F3 OU error 0.6168).
