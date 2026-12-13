## Tags

Domain: Energy Systems and Utilities / Grid Reliability and Outage Analysis
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block (100 MW), rejecting tiers T040, T060, T080, T120, and T140. Repowered facility continuous fast-ramp headroom stands at 121.19 MW (Bank A 47.58 MW, Bank B 48.42 MW, Bank C 25.18 MW), and projected 2028 annual net AESO clearing margin after scheduled Alberta battery additions reaches 1,381.7 CAD k/MW-yr (Low-Wind 195.4, Moderate-Wind 156.4, High-Wind 124.5 CAD/MWh). Under simultaneous equal-bank Firm FFR dispatch across the shared Strathmore rectifier bus, expected annual forced curtailment reaches 40,893 MWh/yr at T080, 62,955 MWh/yr at T100, and 89,880 MWh/yr at T120, giving T100 peak net annual contract value of CAD 76.10 million (CAD 5.88 million above T080 and CAD 9.09 million above T120).

## Supplementary Questions

Deliverables are requested by file type (JSON bid summary, linked Excel workbook, and reproducible Python script); the filenames below are the illustrative golden deliverable filenames.

### bow_valley_2028_ffr_bid.json
Commercial JSON bid summary reporting the recommended tier, six-tier valuation curve, and underlying Schedule BV-FFR-2028 Section 2 ramp headroom, clearing margin, and simultaneous curtailment risk estimates.

1. Effective continuous fast-ramp headroom across the power-conversion banks (Schedule BV-FFR-2028 Section 2.1, MW):
a. Repowered Bank A continuous fast-ramp headroom: 47.58 MW (band 45.92 to 49.25 MW).
b. Repowered Bank B continuous fast-ramp headroom: 48.42 MW (band 46.73 to 50.12 MW).
c. Unmodified pilot Bank C continuous fast-ramp headroom (PMU audit): 25.18 MW (band 24.30 to 26.06 MW).
d. Total facility effective fast-ramp headroom C_eff: 121.19 MW (band 116.95 to 125.43 MW).

2. Projected 2028 AESO Firm FFR clearing prices by wind tranche and annual net bilateral margin (Schedule BV-FFR-2028 Section 2.2):
a. Projected 2028 Low-Wind clearing price: 195.4 CAD/MWh (band 188.3 to 202.6 CAD/MWh).
b. Projected 2028 Moderate-Wind clearing price: 156.4 CAD/MWh (band 150.9 to 161.9 CAD/MWh); High-Wind clearing price: 124.5 CAD/MWh (band 120.1 to 128.8 CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: 1,381.7 CAD k/MW-yr (band 1,333.3 to 1,430.0 CAD k/MW-yr).

3. Expected annual forced curtailment exposure under simultaneous symmetric three-bank dispatch (Schedule BV-FFR-2028 Section 2.3, MWh/yr):
a. Expected annual forced curtailment at T080 simultaneous dispatch E_trip(T080): 40,893 MWh/yr (band 39,400 to 42,400 MWh/yr).
b. Expected annual forced curtailment at T100 simultaneous dispatch E_trip(T100): 62,955 MWh/yr (band 58,500 to 65,500 MWh/yr).
c. Expected annual forced curtailment at T120 simultaneous dispatch E_trip(T120): 89,880 MWh/yr (band 79,500 to 93,500 MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Ramp_Commissioning, Market_Clearing_Model, Bank_Curtailment_Model, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the raw files.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `commissioning_ramp_tests_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, yielding 6,720 valid tests across 24 modules (8 per bank against the legacy 3.15 MW per module template, 75.6 MW legacy total in `plant_dispatch_envelope_2028.xlsx`) after quarantining 455 excluded non-acceptance rows, deduplicating 684 replays, and converting 1181 raw kW packets (1074 retained after replay deduplication) to MW.
2. Compared the 2,240 dual-measured Bank C pilot tests (`verified_mw` vs `pmu_audit_mw`) around the legacy 3.15 MW workbench pre-fill: module-level forward regression of `(verified - legacy_nominal)` on `(pmu_audit - legacy_nominal)` yields structural anchoring slope 0.3502, confirming that operator workbench readings compress strongly toward the legacy template while carrying a 0.356 reliability ratio.
3. Evaluated raw face-value workbench sums (91.54 MW, with Bank A 33.04 MW and Bank B 33.33 MW) and pilot-trained inverse OLS `pmu_audit ~ verified` (92.20 MW, with Bank A 33.36 MW and Bank B 33.66 MW); the data rule out inverse OLS because reverse slope 1.0385 suffers severe errors-in-variables attenuation relative to `1 / k_hat = 2.86` and shrinks repowered Bank A (109.1 sigma above Bank C) and Bank B (113.2 sigma above Bank C) uprating back toward the legacy setpoint under prior shift.
4. Inverted repowered Bank A and Bank B mean workbench deviations through structural forward slope 0.3502 and retained direct Bank C PMU audit verification (25.18 MW).
5. Result: Effective continuous fast-ramp headroom is Bank A 47.58 MW (band 45.92 to 49.25 MW), Bank B 48.42 MW (band 46.73 to 50.12 MW), Bank C 25.18 MW (band 24.30 to 26.06 MW), and facility total C_eff 121.19 MW (band 116.95 to 125.43 MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all 26,280 continuous UTC settlement hours across Low_Wind (8,400 hr), Moderate_Wind (9,600 hr), and High_Wind (8,280 hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone alignment intact.
2. Expanded the 205 scheduled multi-day HVDC intertie maintenance blocks in `aeso_intertie_maintenance_2025_2027.csv` across BC, MATL, and Saskatchewan corridors (13,325 active derate hours) to hourly UTC planned derates `Z_t` and joined them on UTC `hour_index` to historical clearing and competing supply.
3. Tested standard OLS on `competing_ffr_supply_mw` with `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction slopes (yielding plausible negative slope -0.0982 CAD/MWh per MW, R-squared 0.575, and 2028 R_net 2,222.9 CAD k/MW-yr) and historical tranche means (2028 R_net 2,463.3 CAD k/MW-yr) against two-stage least squares using the same `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction controls instrumented by `Z_t`: scheduled intertie maintenance lowers competing FFR supply strongly in the first stage (-0.7933 MW per MW derate, partial F = 4,981.2) and lifts clearing prices in the reduced form (+0.3504 CAD/MWh per MW derate), yielding structural supply slope -0.4417 CAD/MWh per MW (magnitude 0.4417) and Wu-Hausman endogeneity t = 146.0 that decisively rejects OLS attenuation caused by unobserved real-time frequency stress.
4. Scored all 8,760 hours of `aeso_2028_wind_reserve_outlook.csv` (Low_Wind 2,628 hr, Moderate_Wind 3,285 hr, High_Wind 2,847 hr, reflecting mean competing supply rising from 253.8 MW to 534.5 MW) with the 2SLS model over the full 8,760-hour contract year per Schedule BV-FFR-2028 Section 2.2.
5. Result: Projected 2028 clearing prices are Low-Wind 195.4 CAD/MWh (band 188.3 to 202.6), Moderate-Wind 156.4 CAD/MWh (band 150.9 to 161.9), High-Wind 124.5 CAD/MWh (band 120.1 to 128.8), and projected 2028 annual net bilateral margin R_net is 1,381.7 CAD k/MW-yr (band 1,333.3 to 1,430.0 CAD k/MW-yr).

### Independent step 3: Simultaneous 3-bank forced curtailment exposure (MWh/yr)
1. Conformed `dcs_curtailment_trips_2025_2027.csv` (1,329 valid bank-tagged `FAST_TRIP_CURTAIL` events, mean severity 45.79 MWh/trip) and `bank_dispatch_telemetry_2025_2027.csv` (78,840 continuous bank-hours across 3 banks and 26,280 UTC hours) through `bow_valley_scada_historian_etl.py`, joining every bank trip on `(hour_index, bank_id)` and computing concurrent sibling-bank load `L_-i = L_tot - L_i`.
2. Verified the historical dispatch pattern and shared-bus interaction: historically banks rotated across single-train and dual-train operating profiles (`Corr(L_i, L_-i) = -0.332`), and within the matched 45 to 66 MW plant-total load band, three-bank active hours (every bank at least 10 MW, 4,424 hours) trip at 52.4 plant trips per thousand hours versus 16.7 plant trips per thousand hours in one- or two-bank hours (minimum bank below 10 MW, 777 hours).
3. Evaluated pooled DCS trip rates (20,284 MWh/yr at T120), a per-bank own-load spline (`bank intercepts, linear and quadratic own-bank load L_i and L_i^2, truncated quadratic knot max(0, L_i - 30)^2, plus grid THD and ambient temperature controls`, yielding 34,636 MWh/yr at T120), a plant-aggregate linear model (56,916 MWh/yr at T120), and a plant-aggregate quadratic model (61,079 MWh/yr at T120); all four are ruled out by the three-bank vs one/two-bank contrast at matched total load and the bilinear cross-bank coupling statistic (`t = 19.0`).
4. Fitted the joint bank-hour bilinear rate equation (`lam_0 = 1.0691` per 10^3 bank-hr, `b_own = 0.0217` per 10^3 MW-bank-hr, and cross-bank coupling `22.74` per 10^6 MW^2-bank-hr) and evaluated simultaneous symmetric three-bank dispatch (`L_A = L_B = L_C = K / 3 MW` over 8,760 hours per Schedule BV-FFR-2028 Section 2.3 and `plant_dispatch_envelope_2028.xlsx`) across all candidate tiers.
5. Result: Expected simultaneous forced curtailment exposure is 40,893 MWh/yr at T080 (band 39,400 to 42,400 MWh/yr), 62,955 MWh/yr at T100 (band 58,500 to 65,500 MWh/yr), and 89,880 MWh/yr at T120 (band 79,500 to 93,500 MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD 6,800/MWh`, `N_calls = 1,150 hr/yr`, `sigma_op = 4.6 MW`, `f_coinc = 0.145`) yields expected 2028 net annual contract values of CAD 44.06 million at T040, CAD 59.54 million at T060, CAD 70.21 million at T080, CAD 76.10 million at T100, CAD 67.00 million at T120, and CAD -73.63 million at T140. Tier T100 maximizes expected net annual contract value by CAD 5.88 million over runner-up T080 and CAD 9.09 million over T120. Replacing structural Step 1 headroom with pilot-trained inverse OLS (92.20 MW) flips the selection down to T080 (CAD 70.17 million vs T100 CAD 14.45 million), and raw face-value workbench sums (91.54 MW) similarly flip to T080 (CAD 70.14 million vs T100 CAD 9.46 million); using standard OLS on competing supply overstates projected 2028 clearing margin and pushes the selection up to T120 (CAD 167.94 million vs T100 CAD 160.21 million); and omitting cross-bank thermal coupling understates simultaneous curtailment penalties and pushes the selection up to T120 (CAD 121.47 million vs T100 CAD 107.98 million).

## Alternative Answers / Paths

Valid routes:
1. Row-level forward anchoring OLS on Bank C pilot pairs gives facility C_eff = 122.20 MW and selects T100.
2. Deming errors-in-variables forward slope, row-level EIV, or forward OLS with free intercept on Bank C gives facility C_eff = 121.18 to 121.35 MW and selects T100.
3. Overidentified three-corridor 2SLS using BC, MATL, and Saskatchewan maintenance derates separately gives R_net = 1,381.80 CAD k/MW-yr and selects T100.
4. Alternative 2SLS specifications give R_net = 1,381.12 to 1,383.26 CAD k/MW-yr (demeaned year-FE 2SLS 1,381.12, per-tranche 2SLS 1,382.18, binary outage Wald IV 1,382.56, 1-step Huber 2SLS 1,383.26) and all select T100.
5. Joint bank-pair OLS adding quadratic own-load, free sibling-load main effect, bank fixed effects, or weather controls gives T120 curtailment exposure = 89,713 to 89,882 MWh/yr and selects T100.
6. Plant-level pairwise load-product OLS (87,936 MWh/yr) and identity-link Poisson IRLS on bank-hour trip counts (90,327 MWh/yr) give T120 curtailment exposure = 87,936 to 90,327 MWh/yr and select T100.
7. Power-law Poisson GLM (`log(rate) = b_0 + b_1 * log(L_i) + b_2 * log(L_-i)`) gives simultaneous curtailment exposure = 40,278 MWh/yr at T080, 58,916 MWh/yr at T100, and 80,385 MWh/yr at T120, and still selects T100 (CAD 80.08 million vs T120 CAD 76.36 million).

Tempting wrong approaches:
1. Taking HMI commissioning readings at face value (91.54 MW), applying historical tranche-mean AESO clearing prices (2,463.3 CAD k/MW-yr), and using pooled DCS trip rates (20,284 MWh/yr at T120) selects T080 (CAD 176.99 million vs T100 CAD 159.70 million); ruled out by the 0.3502 Bank C anchoring slope and 109.1/113.2 sigma repowering shift, the 146.0 Wu-Hausman endogeneity statistic, and the 52.4 vs 16.7 three-bank vs one/two-bank matched-load trip contrast.
2. Fitting pilot-trained inverse OLS for commissioning (92.20 MW), standard tranche-and-load OLS on competing supply (2,222.9 CAD k/MW-yr), and a per-bank own-load spline (34,636 MWh/yr) or plant-aggregate quadratic trip curve (61,079 MWh/yr, which alone flips to T120 at CAD 95.40 million vs T100 CAD 92.28 million) selects T080 (CAD 150.52 million vs T100 CAD 130.45 million); ruled out by pilot EIV reliability (0.356) under repowered prior shift, scheduled intertie first-stage F = 4,981.2 and Wu-Hausman t = 146.0, and cross-bank thermal coupling t = 19.0.
