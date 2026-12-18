## Tags

Domain: Engineering and Physical Sciences - Energy Systems & Utilities
Task type: Grid reliability & outage analysis / Grid resource adequacy analysis
Analysis type: ETL

## Final Recommendation

Expand North Island Winter 2028/29 firm peaking procurement to 900 MW (nine 100 MW blocks) rather than maintaining the budgeted 600 MW program or halting expansion, because the budgeted 600 MW program fails the statutory reliability ceiling across the 90 percent weather uncertainty interval. Projected July 2028 Taranaki wellhead supply of 256.35 TJ/day and Ahuroa cold-snap withdrawal of 36.47 TJ/day leave 117.83 TJ/day of net power-sector gas after Priority-1 citygate heating demand, limiting deliverable gas-thermal plus verified diesel capacity to 833.88 MW against the 1,480.0 MW nameplate fleet. Reconstituting 376.88 MW of dry-winter industrial load curtailment identified at a sustained-scarcity slope of -0.7529 MW per NZD/MWh raises the 31-year Winter 2028/29 P90 unsuppressed native peak demand to 4,829.10 MW. Under the statutory dry-year Lake Taupo operating elevation, a 152.77 m3/s sluice discharge cap, 13 hours of reach transit lag, and 13.03% tailwater head loss constrain sustained 5-day Waikato cascade evening-peak delivery to 808.19 MW.

## Supplementary Questions

### ni_winter2028_reliability_model.xlsx

Seven-sheet live-formula Council filing workbook covering feed conformation, upstream Taranaki gas closure, 31-year NOAA demand reconstitution, 8-station Waikato cascade dispatch, the 0 to 1,200 MW Winter 2028/29 LOLE schedule, and sensitivity checks.

1. What are the projected Winter 2028/29 Taranaki peak-day wellhead supply, net power-sector cold-snap pipeline gas, and physically fuel-deliverable thermal capacity?
   a. Projected July 2028 Taranaki wellhead peak-day supply (including approved Kupe South-9): 256.35 TJ/day (accepted band 254.6 to 261.9 TJ/day).
   b. Net power-sector cold-snap pipeline gas available after Priority-1 weekday citygate demand: 117.83 TJ/day (accepted band 116.1 to 123.4 TJ/day).
   c. Physically fuel-deliverable Winter 2028/29 gas-thermal plus verified backup diesel capacity: 833.88 MW (accepted band 827.4 to 861.9 MW).

2. What are the sustained-scarcity industrial curtailment response slope, mean 2024/2026 dry-winter cold-snap peak suppression, and 31-year NOAA Winter 2028/29 P90 unsuppressed native peak demand?
   a. Sustained-scarcity industrial curtailment slope (48-hour rolling excess wholesale price above the non-scarcity reference price): -0.7529 MW per NZD/MWh (accepted band -0.864 to -0.658 MW per NZD/MWh).
   b. Mean 2024/2026 dry-winter cold-snap evening-peak industrial curtailment (HDD16 at least 6.5): 376.88 MW (accepted band 340.0 to 418.4 MW).
   c. Winter 2028/29 P90 unsuppressed native evening-peak demand across 31 NOAA winters: 4,829.10 MW (accepted band 4,798 to 4,870 MW).

3. What are the dry-year Lake Taupo sluice discharge ceiling, 8-station tailwater backwater head loss, and sustained 5-day dry-winter Waikato cascade evening-peak output?
   a. Dry-year Lake Taupo gravity-sluice maximum discharge at the dry-year elevation benchmark: 152.77 m3/s (accepted band 150.5 to 160.9 m3/s).
   b. Head-weighted 8-station tailwater backwater head loss at 80% maximum turbine discharge: 13.03% (accepted band 12.64% to 13.42%).
   c. Sustained 5-day dry-winter Waikato cascade evening-peak capability: 808.19 MW (accepted band 793.3 to 827.7 MW).

### ni_winter2028_reliability_brief.pptx

Six-slide Council presentation opening with the 900 MW procurement determination on Slide 1, summarizing each physical balance on Slides 2 to 4, plotting the Winter 2028/29 LOLE uncertainty curve on Slide 5, and documenting scope exclusions and audit sign-off on Slide 6.

### ni_winter2028_reliability_etl.py

Standalone CLI Python pipeline conforming the operational archive, excluding out-of-scope retail, EV, and residential PV files per Terms of Reference Section 1, recomputing every certified figure, and rebuilding both the Excel model and PowerPoint brief deterministically.

## Step-by-Step

### Independent step 1: Coupled Taranaki gas-to-power winter fuel deliverability closure

1. Audited `thermal_unit_register.xlsx` (`Active_Thermal_Units` and `Gas_Field_TieIns`), `gas_field_production_2019_2026.csv` (570 field-month rows), `citygate_gas_deliveries_2021_2026.csv`, and `ugs_withdrawal_telemetry_2021_2026.tsv`, converting Ahuroa underground storage flows from GJ/day to TJ/day and excluding the 3 out-of-scope retail, EV charger, and residential PV files per `ni_winter2028_adequacy_tor.pdf` Section 1.
2. Fitted field-by-field exponential reservoir decline curves to clean non-turnaround months across all 6 Taranaki fields through July 2028 and added the approved Kupe South-9 infill tie-in (16.0 TJ/day), yielding 256.35 TJ/day of wellhead peak-day capacity; a hurried pass taking nameplate thermal capacity (1,480.0 MW) or 2026 average gas with flat 65.0 TJ/day storage (1,426.9 MW) ignores ongoing field depletion documented across 2019-2026 production logs.
3. Estimated weekday Priority-1 firm non-power citygate demand at the statutory cold-snap benchmark (HDD16 = 9.50) via all-days OLS with a weekday indicator (174.99 TJ/day) and fitted the Weymouth cushion-pressure deliverability curve to `TESTED` rows in `ugs_withdrawal_telemetry_2021_2026.tsv` over a 5-day drawdown from 7.40 PJ (36.47 TJ/day vs 65.0 TJ/day full-inventory nameplate, which test telemetry directly disproves at low mid-winter inventory of 8.20 to 9.00 PJ, where tested deliverability already drops to 39.5 to 45.7 TJ/day), leaving 117.83 TJ/day of net power-sector pipeline gas.
4. Converted 117.83 TJ/day across a 24-hour cold-snap commitment in ascending heat-rate order per Terms of Reference Section 2.1, fully fueling Huntly Unit 5 (400.0 MW at 7.15 GJ/MWh), partially fueling Stratford TCC (278.88 MW of 360.0 MW at 7.35 GJ/MWh), leaving higher-heat-rate OCGTs unserved, and adding Whirinaki's verified 72-hour on-site diesel capacity (155.0 MW) for 833.88 MW total.
5. Result: July 2028 Taranaki wellhead supply 256.35 TJ/day (band 254.6 to 261.9 TJ/day), net power-sector cold-snap gas 117.83 TJ/day (band 116.1 to 123.4 TJ/day), and deliverable gas-thermal plus diesel capacity 833.88 MW (band 827.4 to 861.9 MW).

### Independent step 2: Sustained-scarcity industrial curtailment reconstitution and 31-year NOAA native peak demand

1. Conformed `gxp_hourly_demand_and_prices_2021_2026.csv` by excluding 84 `SENSOR_FREEZE` rows (leaving 22,032 clean winter hours), joined daily scheduled Cook Strait pole outages from `hvdc_outages_and_transfers_2021_2026.csv`, and built the 31-winter (1996-2026) weighted North Island HDD16 series from `noaa_nz_north_island_daily_1996_2026.csv` (4,737 observed winter days across 6 stations, using weights filed in `ni_system_reliability_plan_2028.json` with the standard daily midpoint of `TMAX` and `TMIN` when `TAVG` is blank).
2. Checked standard regressions on evening-peak GXP load: raw Weather-FE OLS projects 4,519.35 MW, spot-price OLS gives -0.0486 MW per NZD/MWh due to demand-surge simultaneity, and hourly forced-trip 2SLS yields a strong first stage (F = 140.2) yet estimates -0.0237 MW per NZD/MWh (4,530.48 MW P90) because heavy industrial furnaces do not shut down for 1-to-2-hour forced trips; all three are refuted directly by mild-weather (HDD16 <= 5.5) scheduled HVDC maintenance days, where observed North Island load drops -180.1 MW while hourly-trip 2SLS predicts only -5.9 MW.
3. Constructed the causal 48-hour rolling excess wholesale price above the non-scarcity reference of NZD 150/MWh per Terms of Reference Section 2.2 and instrumented it with exogenous scheduled multi-day Cook Strait HVDC pole maintenance outages (first-stage F = 252.0), recovering a sustained-scarcity curtailment slope of -0.7529 MW per NZD/MWh that matches the mild-weather HVDC drop within 6.5 MW (-186.6 MW predicted vs -180.1 MW observed).
4. Reconstituted historical 2021-2026 evening peaks linearly to non-scarcity pricing (`max(0, -slope) * max(0, P_48h - 150)`, restoring 376.88 MW average curtailment across 2024 and 2026 cold-snap days with HDD16 >= 6.5), fitted the native load weather-and-growth model, and replayed all 31 NOAA winters (153 days per winter) into Winter 2028/29.
5. Result: sustained-scarcity curtailment slope -0.7529 MW per NZD/MWh (band -0.864 to -0.658 MW per NZD/MWh), 2024/2026 dry-peak curtailment 376.88 MW (band 340.0 to 418.4 MW), and Winter 2028/29 P90 unsuppressed native peak demand 4,829.10 MW (band 4,798 to 4,870 MW).

### Independent step 3: Dry-winter Waikato 8-station cascade hydraulic conservation dispatch

1. Conformed `waikato_hourly_telemetry_2021_2026.csv` by filtering out 96 `SCADA_MAINT` rows (retaining 43,824 valid river hours across Lake Taupo and all 8 stations rated at 1,077.0 MW combined), joined `waikato_station_specs.xlsx`, and loaded the statutory 24/7 Karapiro minimum outflow floor (152.0 m3/s) from `waikato_consent_rules.xml`.
2. Calibrated the Lake Taupo gravity-sluice discharge curve on full-open gate releases (`taupo_gate_open_pct >= 99.5`) across dry autumn and wet winter levels, fixing physical dry-year maximum outflow at 356.05 m ASL at 152.77 m3/s; a hurried wet-winter empirical P95 read (853.41 MW) or uncalibrated static-spec LP using gross head and wet-winter inflows (1,063.79 MW) violates the open-channel sluice rating and telemetry physics.
3. Identified exact hourly reach transit lags by first-differenced cross-correlation across the 8 consecutive reaches (total cascade travel time 13 hours) and fitted each station's quadratic tailwater backwater head loss (`h_tail = c_k * Q^2`), giving a 13.03% head-weighted head loss at 80% maximum turbine flow.
4. Solved the 5-day (120-hour) hourly mass-conservation cascade linear program with piecewise-linear concave head-loss curves, non-depleting finite headpond volumes, P10 reach lateral inflows, the continuous 152.0 m3/s Karapiro consent floor, and the 85% morning-peak duty requirement per Terms of Reference Section 2.3.
5. Result: dry-year Lake Taupo sluice discharge cap 152.77 m3/s (band 150.5 to 160.9 m3/s), 8-station tailwater head loss 13.03% (band 12.64% to 13.42%), and sustained 5-day dry-winter Waikato cascade evening-peak capability 808.19 MW (band 793.3 to 827.7 MW).

### Combine

Assembling the three independent physical assessments with the non-gas firm baselines in `ni_system_reliability_plan_2028.json` (1,705 MW geothermal/biomass/cogeneration plus 760 MW dry-winter HVDC allocation) gives 4,107.07 MW of committed base supply before incremental peaking procurement. Evaluating exact daily analytical LOLP across all 4,743 winter days (31 NOAA winters of 153 days each) over the filed 12-state wind-minus-forced-outage distribution (intra-state residual sigma 65.0 MW) yields an unexpanded 90% upper confidence bound (Student t with 30 degrees of freedom) of 23.9764 days/year. At the budgeted 600 MW peaking tranche, LOLE_U90 is 0.9041 days/year (expected LOLE 0.7629 days/year), breaching the statutory 0.10 days/year ceiling by more than nine times. Exact continuous breakeven at LOLE_U90 = 0.10 days/year occurs at 832.05 MW (800 MW still breaches at 0.1427 days/year), requiring nine 100 MW firm peaking blocks (900 MW, bringing LOLE_U90 down to 0.0436 days/year). Normal (831.41 MW continuous, 0.8997 at 600 MW) and 4,000-draw 31-year block bootstrap (seed 20280915, 832.17 MW continuous, 0.9006 at 600 MW) bounds confirm the 900 MW procurement call with wide margin above the 800 MW block threshold.

## Alternative Answers / Paths

Valid routes:
1. Using Arps hyperbolic reservoir decline (fixed b = 0.10) instead of exponential decline across Taranaki fields projects 260.41 TJ/day wellhead supply, 121.89 TJ/day net power gas, and 856.87 MW deliverable thermal capacity, inside the Step 1 band and maintaining the 900 MW procurement call.
2. Modeling Ahuroa UGS pressure deliverability with a quadratic polynomial (836.25 MW), power-law curve (835.67 MW), or local linear fit (838.34 MW) and fitting Priority-1 citygate demand with Huber loss (834.84 MW) stays inside the Step 1 band and leaves the 900 MW call unchanged.
3. Estimating sustained-scarcity industrial curtailment over a 36-hour rolling window (-0.6982 MW per NZD/MWh; 4,812.50 MW P90) or 60-hour rolling window (-0.8243 MW per NZD/MWh; 4,854.57 MW P90), or restricting HVDC maintenance 2SLS strictly to mild-weather days (-0.7267; 4,818.22 MW P90), stays inside the Step 2 band and preserves the 900 MW procurement block.
4. Calibrating Lake Taupo dry-year discharge with a quadratic weir polynomial (151.97 m3/s; 806.78 MW Waikato peak) or local linear boundary regression at 356.05 m (H <= 356.205 m; 152.18 m3/s; 807.15 MW) and solving a non-periodic 5-day horizon (802.48 MW) or 16-segment cascade LP (808.45 MW) keeps every Waikato estimate inside the Step 3 band and keeps continuous required capacity in 831.8 to 837.8 MW varying Step 3 alone (805.38 to 857.16 MW across paired cross-step valid routes), all requiring 900 MW.
5. Replacing the Student-t 90% upper confidence bound with a Normal approximation (0.8997 days/year at 600 MW; 831.41 MW continuous) or a 4,000-draw 31-year bootstrap 95th percentile using seed 20280915 (0.9006 days/year at 600 MW; 832.17 MW continuous) yields the identical 900 MW call.

Tempting wrong approaches:
1. Standard reliability shortcut combining 2026 average gas plus flat 65.0 TJ/day UGS nameplate less winter-average citygate (1,426.90 MW thermal), hourly forced-trip 2SLS with F = 140.2 (slope -0.0237; 4,530.48 MW P90 peak), and an uncalibrated static-spec Waikato LP (1,063.79 MW) files LOLE_U90 = 0.0000 at 600 MW and continuous requirement -298.1 MW, calling for 0 MW procurement and certifying 600 MW as compliant; this is ruled out by 2019-2026 wellhead decline records, Ahuroa UGS pressure tests at low mid-winter inventory (8.20 to 9.00 PJ, where tested deliverability already drops to 39.5 to 45.7 TJ/day), the mild-weather HVDC maintenance data check (-180.1 MW observed drop vs -5.9 MW predicted by hourly-trip IV), and Lake Taupo full-open dry-autumn sluice telemetry pinned by Terms of Reference Section 2.
2. Price-cutoff filtering (dropping days with spot price above NZD 200/MWh -> 4,608.2 MW P90 peak) paired with 2026 minimum field gas including turnarounds plus Kupe South-9 (258.42 TJ/day), 65.0 TJ/day nameplate UGS, and empirical P90 citygate demand (144.93 TJ/day) yielding 1,104.5 MW thermal and empirical P75 hydro capability (849.29 MW) files LOLE_U90 = 0.0012 at 600 MW and continuous requirement 313.0 MW, calling for 400 MW procurement and falsely certifying the budgeted 600 MW program; this is ruled out by collider truncation of positive demand shocks on high-price days and by Terms of Reference Section 2.1 and Section 2.3 requiring forward July 2028 gas deliverability and dry-year 356.05 m cascade conservation.
