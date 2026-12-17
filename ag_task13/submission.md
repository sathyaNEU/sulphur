## Tags

Domain: Energy Systems and Utilities / Grid Reliability and Outage Analysis
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block (100 MW), rejecting tiers T025, T050, T075, T125, and T150. Repowered facility continuous fast-ramp headroom stands at 123.75 MW (Bank A 48.89 MW, Bank B 49.68 MW, Bank C 25.18 MW), and projected 2028 annual net AESO clearing margin after scheduled Alberta battery additions reaches 1,381.7 CAD k/MW-yr (Low-Wind 195.4, Moderate-Wind 156.4, High-Wind 124.5 CAD/MWh). Under simultaneous equal-bank Firm FFR dispatch across the shared Strathmore rectifier bus, expected annual forced curtailment reaches 32,311 MWh/yr at T075, 56,564 MWh/yr at T100, and 87,809 MWh/yr at T125, giving T100 peak net annual contract value of CAD 82.40 million (CAD 10.63 million above runner-up T075 and CAD 16.05 million above T125).

## Supplementary Questions

Deliverables are requested by file type (JSON bid summary, linked Excel workbook, and reproducible Python script); the filenames below are the illustrative golden deliverable filenames.

### bow_valley_2028_ffr_bid.json
Commercial JSON bid summary reporting the recommended tier, six-tier valuation curve, and underlying Schedule BV-FFR-2028 Section 2 ramp headroom, clearing margin, and simultaneous curtailment risk estimates.

1. Effective continuous fast-ramp headroom across the power-conversion banks (Schedule BV-FFR-2028 Section 2.1, MW):
a. Repowered Bank A continuous fast-ramp headroom: 48.89 MW (band 47.18 to 50.60 MW).
b. Repowered Bank B continuous fast-ramp headroom: 49.68 MW (band 47.94 to 51.42 MW).
c. Unmodified pilot Bank C continuous fast-ramp headroom (PMU audit): 25.18 MW (band 24.30 to 26.06 MW).
d. Total facility effective fast-ramp headroom C_eff: 123.75 MW (band 119.41 to 128.08 MW).

2. Projected 2028 AESO Firm FFR clearing prices by wind tranche and annual net bilateral margin (Schedule BV-FFR-2028 Section 2.2):
a. Projected 2028 Low-Wind clearing price: 195.4 CAD/MWh (band 188.3 to 202.6 CAD/MWh).
b. Projected 2028 Moderate-Wind clearing price: 156.4 CAD/MWh (band 150.9 to 161.9 CAD/MWh); High-Wind clearing price: 124.5 CAD/MWh (band 120.1 to 128.8 CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: 1,381.7 CAD k/MW-yr (band 1,333.3 to 1,430.0 CAD k/MW-yr).

3. Expected annual forced curtailment exposure under simultaneous symmetric three-bank dispatch (Schedule BV-FFR-2028 Section 2.3, MWh/yr):
a. Expected annual forced curtailment at T075 simultaneous dispatch E_trip(T075): 32,311 MWh/yr (band 30,857 to 33,765 MWh/yr).
b. Expected annual forced curtailment at T100 simultaneous dispatch E_trip(T100): 56,564 MWh/yr (band 54,018 to 59,109 MWh/yr).
c. Expected annual forced curtailment at T125 simultaneous dispatch E_trip(T125): 87,809 MWh/yr (band 83,857 to 91,760 MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Ramp_Commissioning, Market_Clearing_Model, Bank_Curtailment_Model, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the raw files.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `commissioning_ramp_tests_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, yielding 6,720 valid tests across 24 modules (8 per bank against the legacy 3.15 MW per module template, 75.6 MW legacy total in `plant_dispatch_envelope_2028.xlsx`) after quarantining 455 excluded non-acceptance rows, deduplicating 684 replays, and converting 1181 raw kW packets (1074 retained after replay deduplication) to MW.
2. Compared the 2,240 dual-measured Bank C pilot tests (`verified_mw` vs `pmu_audit_mw`) around the legacy 3.15 MW workbench pre-fill: module-level forward regression of `(verified - legacy_nominal)` on `(pmu_audit - legacy_nominal)` yields structural anchoring slope 0.3002 (closely matched by row-level forward slope 0.2996), confirming that operator workbench readings compress strongly toward the legacy template while carrying a 0.294 reliability ratio.
3. Evaluated raw face-value workbench sums (90.03 MW, with Bank A 32.31 MW and Bank B 32.55 MW) and pilot-trained inverse OLS `pmu_audit ~ verified` (89.79 MW, with Bank A 32.19 MW and Bank B 32.42 MW); the data rule out inverse OLS because reverse slope 0.9815 suffers severe errors-in-variables attenuation relative to `1 / k_hat = 3.33` and shrinks repowered Bank A (104.1 sigma above Bank C) and Bank B (107.6 sigma above Bank C) uprating back toward the legacy setpoint under prior shift.
4. Inverted repowered Bank A and Bank B mean workbench deviations through structural forward slope 0.3002 and retained direct Bank C PMU audit verification (25.18 MW).
5. Result: Effective continuous fast-ramp headroom is Bank A 48.89 MW (band 47.18 to 50.60 MW), Bank B 49.68 MW (band 47.94 to 51.42 MW), Bank C 25.18 MW (band 24.30 to 26.06 MW), and facility total C_eff 123.75 MW (band 119.41 to 128.08 MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all 26,280 continuous UTC settlement hours across Low_Wind (8,400 hr), Moderate_Wind (9,600 hr), and High_Wind (8,280 hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone alignment intact.
2. Expanded the 205 scheduled multi-day HVDC intertie maintenance blocks in `aeso_intertie_maintenance_2025_2027.csv` across BC, MATL, and Saskatchewan corridors (13,325 active derate hours) to hourly UTC planned derates `Z_t` and joined them on UTC `hour_index` to historical clearing and competing supply.
3. Tested standard OLS on `competing_ffr_supply_mw` with `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction slopes (yielding plausible negative slope -0.0982 CAD/MWh per MW, R-squared 0.575, and 2028 R_net 2,222.9 CAD k/MW-yr) and historical tranche means (2028 R_net 2,463.3 CAD k/MW-yr) against two-stage least squares using the same `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction controls instrumented by `Z_t`: scheduled intertie maintenance lowers competing FFR supply strongly in the first stage (-0.7933 MW per MW derate, partial F = 4,981.2) and lifts clearing prices in the reduced form (+0.3504 CAD/MWh per MW derate), yielding structural supply slope -0.4417 CAD/MWh per MW (magnitude 0.4417) and Wu-Hausman endogeneity t = 146.0 that decisively rejects OLS attenuation caused by unobserved real-time frequency stress.
4. Scored all 8,760 hours of `aeso_2028_wind_reserve_outlook.csv` (Low_Wind 2,628 hr, Moderate_Wind 3,285 hr, High_Wind 2,847 hr, reflecting mean competing supply rising from 253.8 MW to 534.5 MW) with the 2SLS model over the full 8,760-hour contract year per Schedule BV-FFR-2028 Section 2.2.
5. Result: Projected 2028 clearing prices are Low-Wind 195.4 CAD/MWh (band 188.3 to 202.6), Moderate-Wind 156.4 CAD/MWh (band 150.9 to 161.9), High-Wind 124.5 CAD/MWh (band 120.1 to 128.8), and projected 2028 annual net bilateral margin R_net is 1,381.7 CAD k/MW-yr (band 1,333.3 to 1,430.0 CAD k/MW-yr).

### Independent step 3: Simultaneous 3-bank forced curtailment exposure (MWh/yr)
1. Conformed `dcs_curtailment_trips_2025_2027.csv` (1,857 valid bank-tagged `FAST_TRIP_CURTAIL` events, mean severity 46.03 MWh/trip) and `bank_dispatch_telemetry_2025_2027.csv` (78,840 continuous bank-hours across 3 banks and 26,280 UTC hours) through `bow_valley_scada_historian_etl.py`, joining every bank trip on `(hour_index, bank_id)` and computing concurrent sibling-bank load `L_-i = L_tot - L_i`.
2. Verified the historical dispatch pattern, high-load operating support, and shared-bus interaction: historically banks rotated predominantly across single-train and dual-train profiles (`Corr(L_i, L_-i) = -0.171`), while still logging 1,905 simultaneous three-bank hours at or above T100 balanced loading and 556 hours at or above T125 balanced loading; within the matched 45 to 66 MW plant-total load band, three-bank active hours (every bank at least 10 MW, 3,174 hours) trip at 51.7 plant trips per thousand hours versus 15.0 plant trips per thousand hours in one- or two-bank hours (minimum bank below 10 MW, 1,596 hours).
3. Evaluated pooled DCS trip rates (28,490 MWh/yr at T125), a per-bank linear own-load model (47,751 MWh/yr at T125), a per-bank own-load spline (`bank intercepts, linear and quadratic own-bank load L_i and L_i^2, truncated quadratic knot max(0, L_i - 30)^2, plus grid THD and ambient temperature controls`, yielding 53,320 MWh/yr at T125), and plant-aggregate total-load regressions (67,014 MWh/yr linear and 79,622 MWh/yr quadratic at T125); all are ruled out by the three-bank vs one/two-bank contrast at matched total load and the bilinear cross-bank coupling statistic (`t = 24.8`).
4. Fitted the joint bank-hour bilinear rate equation (`lam_0 = 1.2415` per 10^3 bank-hr, `b_own = -0.0216` per 10^3 MW-bank-hr, and cross-bank coupling `20.81` per 10^6 MW^2-bank-hr) and evaluated simultaneous symmetric three-bank dispatch (`L_A = L_B = L_C = K / 3 MW` over 8,760 hours per Schedule BV-FFR-2028 Section 2.3 and `plant_dispatch_envelope_2028.xlsx`) across all candidate tiers.
5. Result: Expected simultaneous forced curtailment exposure is 32,311 MWh/yr at T075 (band 30,857 to 33,765 MWh/yr), 56,564 MWh/yr at T100 (band 54,018 to 59,109 MWh/yr), and 87,809 MWh/yr at T125 (band 83,857 to 91,760 MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD 6,800/MWh`, `N_calls = 1,150 hr/yr`, `sigma_op = 4.6 MW`, `f_coinc = 0.145`) yields expected 2028 net annual contract values of CAD 29.83 million at T025, CAD 54.25 million at T050, CAD 71.77 million at T075, CAD 82.40 million at T100, CAD 66.35 million at T125, and CAD -122.34 million at T150. Tier T100 maximizes expected net annual contract value by CAD 10.63 million over runner-up T075 and CAD 16.05 million over T125. Replacing structural Step 1 headroom with pilot-trained inverse OLS (89.79 MW) flips the selection down to T075 (CAD 71.76 million vs T100 CAD 2.36 million), and raw face-value workbench sums (90.03 MW) similarly flip to T075 (CAD 71.76 million vs T100 CAD 4.24 million); using standard OLS on competing supply overstates projected 2028 clearing margin and pushes the selection up to T125 (CAD 171.49 million vs T100 CAD 166.51 million); and omitting cross-bank thermal coupling via a per-bank own-load spline understates simultaneous curtailment penalties and pushes the selection up to T125 (CAD 100.35 million vs T100 CAD 95.74 million; linear own-load similarly flips to T125 at CAD 105.84 million vs T100 CAD 100.17 million).

## Alternative Answers / Paths

Valid routes:
1. Alternative Bank C forward-anchoring estimators give facility C_eff = 123.10 to 124.79 MW (including row-level forward OLS 123.84 MW, differing by 0.10 MW from module-mean 123.75 MW, Deming EIV 123.75 MW, row-level EIV 123.79 MW, free-intercept forward OLS 123.92 MW, and module-mean inverse slope 123.10 MW) and all select T100.
2. Overidentified three-corridor 2SLS using BC, MATL, and Saskatchewan maintenance derates separately gives R_net = 1,381.80 CAD k/MW-yr and selects T100.
3. Alternative 2SLS specifications give R_net = 1,381.12 to 1,383.26 CAD k/MW-yr (demeaned year-FE 2SLS 1,381.12, per-tranche 2SLS 1,382.18, binary outage Wald IV 1,382.56, 1-step Huber 2SLS 1,383.26) and all select T100.
4. Joint bank-pair OLS and direct-MWh linear/quadratic specifications (direct bilinear MWh 88,362, quadratic own-load, free sibling-load main effect, bank fixed effects, weather controls, or full 2D quadratic direct MWh 87,736) give T125 curtailment exposure = 87,736 to 88,362 MWh/yr and all select T100.
5. Plant-level pairwise load-product OLS (87,104 MWh/yr) and identity-link Poisson IRLS on bank-hour trip counts (90,775 MWh/yr) give T125 curtailment exposure = 87,104 to 90,775 MWh/yr and select T100.
6. Log-link count and direct-MWh power-law GLMs (supported by 1,905 hours at or above T100 balanced loading and 556 hours at or above T125 balanced loading) give T125 curtailment exposure = 86,062 to 88,674 MWh/yr (direct log-link MWh power-law GLM: 33,162 MWh/yr at T075, 57,703 MWh/yr at T100, and 88,674 MWh/yr at T125, selecting T100 at CAD 81.27 million vs T125 CAD 65.49 million; log-product plus THD Poisson GLM 86,062 MWh/yr at T125); even combining row-level Bank C calibration (123.84 MW) with direct log-link MWh curtailment keeps T100 ahead by CAD 15.32 million (CAD 81.27 million vs T125 CAD 65.95 million, with headroom flip threshold at 128.88 MW, 5.13 MW above facility C_eff).

Tempting wrong approaches:
1. Taking HMI commissioning readings at face value (90.03 MW), applying historical tranche-mean AESO clearing prices (2,463.3 CAD k/MW-yr), and using pooled DCS trip rates (28,490 MWh/yr at T125) selects T075 (CAD 156.65 million vs T100 CAD 140.08 million); ruled out by the 0.3002 Bank C anchoring slope and 104.1/107.6 sigma repowering shift, the 146.0 Wu-Hausman endogeneity statistic, and the 51.7 vs 15.0 three-bank vs one/two-bank matched-load trip contrast.
2. Fitting pilot-trained inverse OLS for commissioning (89.79 MW), standard tranche-and-load OLS on competing supply (2,222.9 CAD k/MW-yr), and a per-bank own-load spline (53,320 MWh/yr at T125) selects T075 (CAD 138.85 million vs T100 CAD 99.82 million; dropping Step 2 or Step 3 alone flips to T125); ruled out by pilot EIV reliability (0.294) under repowered prior shift, scheduled intertie first-stage F = 4,981.2 and Wu-Hausman t = 146.0, and cross-bank thermal coupling t = 24.8.
