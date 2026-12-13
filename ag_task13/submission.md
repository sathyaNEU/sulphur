## Tags

Domain: Energy Systems and Utilities / Distribution Losses and Energy Balance
Task type: Conforming operational telemetry and market archives to optimize a discrete bilateral reserve commitment
Analysis type: Data Extraction, Conformation, and ETL (Pipeline Build)

## Final Recommendation

Commit Bow Valley Hydrogen and Storage Corp. to the T100 annual AESO Firm Fast Frequency Response bid block (100 MW), rejecting tiers T040, T060, T080, T120, and T140. Facility continuous fast-ramp headroom stands at 126.17 MW (Bank A 36.70 MW, Bank B 35.34 MW), and projected 2028 annual net AESO clearing margin reaches 479.6 CAD k/MW-yr (Low-Wind 157.0 CAD/MWh, Moderate-Wind 106.2 CAD/MWh). Pushing commitment into extended high-pressure standby exposes Bow Valley to 100.12 incremental elevated-pressure forced trips per thousand standby hours on top of 9.09 baseline normal-pressure forced trips per thousand hours, lifting T120 standby forced curtailment exposure to 28,764 MWh/yr.

## How is each model stumped?

**Independent step 1: Effective continuous fast-ramp headroom (MW)**

**Where it fails:** Response 1 fails to correct legacy Bank A and Bank B commissioning readings for operator workbench anchoring toward the 6.75 MW nominal firmware pre-fill, overstating continuous fast-ramp headroom across both legacy banks and the facility total. After staging all 960 commissioning tests, Response 1 sets "effective reading = pmu_audit_mw when present (all 320 staged Bank_C tests) else verified_mw" and reports Bank A at 47.60 MW (golden 36.70 MW, band 35.42 to 37.99 MW), Bank B at 47.09 MW (golden 35.34 MW, band 34.10 to 36.57 MW), and facility C_eff at 148.82 MW (golden 126.17 MW, band 121.75 to 130.58 MW). Even more tellingly, Response 1 inspects the 320 paired Bank C tests and logs the exact two-sided compression signature in its own output ("Bank_C PMU splits: M01-M04 PMU exceed verified by 0.205-0.385 MW; M05-M08 fall short by 0.141-0.494 MW; net bank effect +0.112250 MW"), yet stops at the near-zero net sum and asserts that "verified C-M05..M08 readings sit above PMU by up to 0.494 MW; Banks A/B have no PMU channel, so verified is the only evidence". Inflating facility C_eff wipes out expected delivery shortfall penalties at 140 MW ("does not beat T140 because C_eff 148.822 MW makes the 140 MW block nearly shortfall-free"), flipping the committed recommendation from T100 (CAD 37.07 million) to "Lock in T140 - 140 MW firm Fast Frequency Response for 2028" (reported CAD 42.23 million vs true CAD 18.00 million).

**Why it's fair:** All evidence required to detect and quantify workbench anchoring sits openly across the 960 staged rows of `commissioning_ramp_tests_2025_2027.csv` and the 6.75 MW nominal per-module rating in `plant_dispatch_envelope_2028.xlsx`. Rather than a planted defect or hidden outlier, anchoring operates uniformly across all 24 modules and all 320 dual-measured Bank C pilot tests: every above-nominal Bank C module (C-M01 through C-M04) is compressed downward toward 6.75 MW on `verified_mw`, while every below-nominal Bank C module (C-M05 through C-M08) is pulled upward toward 6.75 MW on `verified_mw`. Comparing `(verified - 6.75)` against `(pmu_audit - 6.75)` across Bank C yields structural forward slope 0.370, while every one of the 16 legacy Bank A and Bank B modules sits strictly below 6.75 MW (-28.8 and -34.3 sigma below Bank C), meaning the bias does not cancel on legacy banks as it fortuitously did on centered Bank C.

**Why it takes reasoning:** Recognizing that Bank C's PMU and verified readings disagree does not by itself recover the answer. Two standard repairs still fail completely: applying a Bank C bank-level ratio yields nearly face-value headroom and still selects T140 because Bank C's positive and negative module deviations cancel around 6.75 MW; and fitting a standard supervised inverse regression (`pmu_audit ~ verified`) on Bank C yields 151.27 MW and still selects T140 because measurement noise in `verified_mw` (reliability ratio 0.30) attenuates the reverse slope to 0.834 (versus structural `1 / k_hat = 2.70`), shrinking legacy Bank A and B degradation back toward zero under prior shift. Recovering true ramp headroom requires modeling the forward physical reporting mechanism `(verified - nominal) = k * (true - nominal) + noise` on Bank C, recognizing the legacy prior shift relative to Bank C, and inverting Bank A and B mean deviations through the structural forward slope `k_hat = 0.370`.

Steps made by Response 1 (single-response mode; no Response 2 on file): Response 1 made Independent step 2 (Low-Wind 157.0 CAD/MWh, Moderate-Wind 106.2 CAD/MWh, R_net 479.6 CAD k/MW-yr), Independent step 3 (lambda_G 9.09 trips per thousand hours, lambda_P 100.12 trips per thousand hours, E_trip(T120) 28,764 MWh/yr), and R1 ETL staging conformance unprompted; only Independent step 1 stumped Response 1.

## Supplementary Questions

### bow_valley_2028_ffr_bid.json
Commercial JSON bid specification reporting the recommended tier, six-tier valuation curve, and underlying ramp headroom, clearing margin, and forced curtailment risk estimates.

1. Effective continuous fast-ramp headroom across the power-conversion banks (MW):
a. Legacy Bank A continuous fast-ramp headroom: 36.70 MW (band 35.42 to 37.99 MW).
b. Legacy Bank B continuous fast-ramp headroom: 35.34 MW (band 34.10 to 36.57 MW).
c. Total facility effective fast-ramp headroom C_eff: 126.17 MW (band 121.75 to 130.58 MW).

2. Projected 2028 AESO Firm FFR clearing spreads and annual net bilateral margin:
a. Projected 2028 Low-Wind clearing spread: 157.0 CAD/MWh (band 151.5 to 162.4 CAD/MWh).
b. Projected 2028 Moderate-Wind clearing spread: 106.2 CAD/MWh (band 102.5 to 109.9 CAD/MWh).
c. Projected 2028 annual net bilateral margin R_net: 479.6 CAD k/MW-yr (band 462.8 to 496.3 CAD k/MW-yr).

3. State-dependent forced curtailment risk envelope across the 2028 contract year:
a. Baseline normal-pressure forced trip intensity lambda_G: 9.09 trips per thousand hours (band 8.77 to 9.40 trips per thousand hours).
b. Incremental elevated-pressure standby forced trip intensity lambda_P: 100.12 trips per thousand hours (band 96.62 to 103.63 trips per thousand hours).
c. Expected annual forced curtailment energy at T120 standby exposure E_trip(T120): 28,764 MWh/yr (band 27,757 to 29,771 MWh/yr).

### bow_valley_2028_ffr_sizing.xlsx
Linked six-tab sizing workbook opening on Bid_Recommendation with live Excel valuation formulas across Ramp_Commissioning, Market_Clearing_Spread, Trip_Risk_Envelope, Contract_Valuation_Curve, and Basis_Notes.

### bow_valley_2028_ffr_pipeline.py
Standalone Python script invoking bow_valley_scada_historian_etl.py on the raw exports and reproducing bow_valley_2028_ffr_bid.json and all three component estimates directly from the raw files.

## Step-by-Step

### Independent step 1: Effective continuous fast-ramp headroom (MW)
1. Conformed `commissioning_ramp_tests_2025_2027.csv` through `bow_valley_scada_historian_etl.py` per Schedule BV-FFR-2028 Section 1.2, yielding 960 valid tests across 24 modules (8 per bank at 6.75 MW nominal each, 162.0 MW total in `plant_dispatch_envelope_2028.xlsx`) after quarantining 105 DRY_RUN_ABORT rows, deduplicating 148 replays, and converting 195 raw kW packets (167 retained after replay deduplication) to MW.
2. Compared the 320 dual-measured Bank C pilot tests (`verified_mw` vs `pmu_audit_mw`) against the 6.75 MW nominal workbench pre-fill: module-level forward regression of `(verified - nominal)` on `(pmu_audit - nominal)` yields structural anchoring slope 0.370, confirming that operator workbench checks pull strongly toward nominal while carrying a 0.30 reliability ratio.
3. Evaluated raw face-value workbench sums (148.71 MW, with Bank A 47.60 MW and Bank B 47.09 MW) and pilot-trained inverse OLS `pmu_audit ~ verified` (151.27 MW, with Bank A 48.78 MW and Bank B 48.36 MW); the data rule out inverse OLS because reverse slope 0.834 suffers severe errors-in-variables attenuation relative to `1 / k_hat = 2.70` and shrinks legacy Bank A (-28.8 sigma below Bank C) and Bank B (-34.3 sigma below Bank C) thermal degradation back toward zero under prior shift.
4. Inverted legacy Bank A and Bank B mean workbench deviations through the forward slope 0.370 and retained direct Bank C PMU audit verification (54.13 MW).
5. Result: Effective continuous fast-ramp headroom is Bank A 36.70 MW (band 35.42 to 37.99 MW), Bank B 35.34 MW (band 34.10 to 36.57 MW), and facility total C_eff 126.17 MW (band 121.75 to 130.58 MW).

### Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)
1. Conformed `aeso_ffr_clearing_hourly_2025_2027.csv` through `bow_valley_scada_historian_etl.py` to recover all 26,280 continuous UTC settlement hours across Low_Wind (8,400 hr), Moderate_Wind (9,600 hr), and High_Wind (8,280 hr) tranches, keeping the 16-bit gateway sequence wraparound and Alberta timezone offset alignment intact.
2. Tested the crossing response below the 450 MW system reserve-margin threshold across baseline pool price quartiles Q1 through Q4 comparing hours in [390, 450) MW against hours at or above 450 MW: the excess CAD/MWh crossing jump stays flat across quartiles (80.12, 80.53, 80.52, 80.26 CAD/MWh, max-minus-min spread 0.41 CAD/MWh), whereas the relative log-ratio jump `log(spread / base)` collapses by 4.04x from low-base to high-base hours (2.37 down to 0.59 log points).
3. Evaluated pooled historical average clearing spreads (66.58 CAD/MWh, yielding 291.63 CAD k/MW-yr) and multiplicative `log(spread)` crossing OLS on `log(base_pool_cad_mwh)` with Duan smearing (287.73 CAD k/MW-yr); the cross-quartile scale-invariance test rules out both because 2028 wind build-out shifts reserve crossings heavily into low-base High_Wind (5,081 hr) and Moderate_Wind (2,628 hr) hours in `aeso_2028_wind_reserve_outlook.csv`, where multiplicative log pricing severely understates additive CAD scarcity jumps.
4. Fitted the pooled additive CAD/MWh piecewise crossing regression including `wind_tranche` intercepts and `base_pool_cad_mwh` (`+67.89 CAD/MWh` step plus `0.341 CAD/MWh` per MW below 450 MW), integrated expected spreads across all 8,760 hours of `aeso_2028_wind_reserve_outlook.csv` (High_Wind 101.4 CAD/MWh), and applied the 0.50 bilateral settlement share per Schedule BV-FFR-2028 Section 2.2 (4.38 k-eq-hr/yr).
5. Result: Projected 2028 clearing spreads are Low-Wind 157.0 CAD/MWh (band 151.5 to 162.4 CAD/MWh), Moderate-Wind 106.2 CAD/MWh (band 102.5 to 109.9 CAD/MWh), and annual net bilateral margin R_net 479.6 CAD k/MW-yr (band 462.8 to 496.3 CAD k/MW-yr).

### Independent step 3: State-dependent forced curtailment risk envelope (trips per thousand hours and MWh/yr)
1. Conformed `dcs_curtailment_trips_2025_2027.csv` (578 valid `FAST_TRIP_CURTAIL` events) and `process_historian_pressure_2025_2027.csv` (26,280 continuous UTC hours) through `bow_valley_scada_historian_etl.py`, joining every DCS alarm on UTC `hour_index` to stack differential pressure.
2. Profiled trip rates and event durations across Process Historian differential-pressure bands: trip intensity stays flat across the entire normal-pressure regime below 1.80 bar (9.6 trips/1,000 hr below 1.20 bar and 8.8 trips/1,000 hr from 1.20 to 1.80 bar, mean duration 15.8 min across 22,892 hours), then jumps 12.0x to 109.2 trips/1,000 hr with mean duration 59.2 min at or above 1.80 bar (3,388 hours).
3. Evaluated pooled DCS trip rates (21.99 trips/1,000 hr, giving 7,460 MWh/yr at T120) and a SCADA-only grid THD and ambient temperature regression (7,460 MWh/yr at T120); both are ruled out by the 12.0x surge and bimodal duration jump once stack differential pressure reaches or exceeds 1.80 bar.
4. Isolated baseline normal-pressure forced trips below 1.80 bar (9.09 trips/1,000 hr, mean 13.67 MWh/trip), recovered incremental elevated-pressure standby trip intensity (100.12 trips/1,000 hr) and severity (56.35 MWh/trip) by moment subtraction at or above 1.80 bar, and evaluated expected 8,760-hour forced curtailment across the filed standby shares in `plant_dispatch_envelope_2028.xlsx` (0.27 at T100 giving 14,432 MWh/yr; 0.56 at T120 giving 28,764 MWh/yr).
5. Result: Baseline normal-pressure forced trip rate is 9.09 trips per thousand hours (band 8.77 to 9.40), incremental elevated-pressure standby trip rate is 100.12 trips per thousand hours (band 96.62 to 103.63), and T120 standby forced curtailment exposure is 28,764 MWh/yr (band 27,757 to 29,771 MWh/yr).

### Combine
Substituting the three conformed component inputs into the Schedule BV-FFR-2028 Section 3.1 contract valuation equation (`P_pen = CAD 5,200/MWh`, `N_calls = 340 hr/yr`, `sigma_op = 5.5 MW`, `f_coinc = 0.145`) yields expected 2028 net annual contract values of CAD 17.62 million at T040, CAD 26.09 million at T060, CAD 33.82 million at T080, CAD 37.07 million at T100, CAD 35.22 million at T120, and CAD 18.00 million at T140. Tier T100 maximizes expected net annual contract value by CAD 1.85 million over runner-up T120 and CAD 3.26 million over T080. Leaving out the commissioning anchoring correction overstates physical ramp headroom and flips the selection to T140 (CAD 42.23 million vs T100 CAD 37.07 million); leaving out the additive scarcity crossing model depresses projected clearing margin and drops the selection to T080 (CAD 18.78 million vs T100 CAD 18.28 million); and ignoring elevated-pressure standby trips understates standby curtailment penalties and pushes the selection to T120 (CAD 51.28 million vs T100 CAD 42.33 million).

## Alternative Answers / Paths

Valid routes:
1. Row-level forward anchoring OLS on Bank C pilot pairs gives facility C_eff = 124.58 MW and selects T100.
2. Deming errors-in-variables forward slope or forward OLS with free intercept on Bank C gives facility C_eff = 126.65 to 124.76 MW and selects T100.
3. Fitting separate per-tranche additive CAD/MWh crossing regressions gives R_net = 479.0 CAD k/MW-yr and selects T100.
4. Huber-weighted additive crossing regression or 25 MW non-parametric reserve-margin bin averages give R_net = 479.5 to 474.5 CAD k/MW-yr and select T100.
5. Shifting the normal-pressure baseline cutoff to below 1.50 bar or tightening the elevated-pressure standby cutoff to at or above 1.90 bar gives lambda_P = 100.18 to 99.00 trips per thousand hours and selects T100.
6. Separating elevated-pressure standby trips jointly by pressure at or above 1.80 bar and duration above 32 min gives T120 standby exposure = 28,310 MWh/yr and selects T100.

Tempting wrong approaches:
1. Taking HMI commissioning readings at face value (148.71 MW), applying pooled 2025-2027 historical AESO spreads (291.63 CAD k/MW-yr), and using pooled DCS trip rates (7,460 MWh/yr at T120) selects T140 (CAD 34.97 million vs T100 CAD 23.54 million); ruled out by the 0.370 Bank C anchoring slope and -28.8/-34.3 sigma legacy shift, the +67.89 CAD/MWh scarcity jump below 450 MW, and the 12.0x Process Historian trip jump at or above 1.80 bar.
2. Fitting pilot-trained inverse OLS for commissioning (151.27 MW), multiplicative log(spread) crossing OLS with Duan smearing (287.73 CAD k/MW-yr), and a SCADA-only grid THD and ambient temperature trip regression (7,460 MWh/yr at T120) selects T140 (CAD 34.59 million vs T100 CAD 23.15 million); ruled out by pilot errors-in-variables reliability attenuation (0.30) under legacy Bank A/B prior shift, the 4.04x cross-quartile log-jump collapse vs 0.41 CAD/MWh additive stability, and the Process Historian normal-pressure invariance (9.6 vs 8.8 trips per thousand hours) against the 109.2 trips per thousand hours elevated-pressure surge.
