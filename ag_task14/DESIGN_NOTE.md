# ag_task14: North Island Winter 2028/29 Bulk-System Reliability and Firm Peaking Capacity Sizing

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| CONT_REQ_MW | 0/100/200/300/400/500/600/700/800/900/1000/1100/1200/1300/1400 | 832.0 | 26.7 | -151.0 | -151.0 | -298.1 | S2, S3 |
| LOLE_U90_AT_600MW | 0.10 | 0.9041 | 0.198 | 1.47e-15 | 1.47e-15 | 1.18e-23 | S1 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (BUDGETED 600 MW FAILS; PROCURE 900 MW) | 100 |
| Step1 lost alone | wrong (600 MW CLEARS; 300 MW) | 60 |
| Step2 lost alone | wrong (600 MW CLEARS; 600 MW) | 60 |
| Step3 lost alone | wrong (600 MW FAILS; 700 MW) | 60 |
| Step1 and Step2 lost | wrong (0 MW) | 35 |
| Step1 and Step3 lost | wrong (0 MW) | 35 |
| Step2 and Step3 lost | wrong (400 MW) | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong (0 MW) | 10 |
| rigorous standard route | wrong (0 MW) | 10 |
| cutoff run route | wrong (400 MW) | 18 |
| generous run route | wrong (1500+ MW) | 27 |
| hedge run route | wrong (400 MW) | 18 |

CORE PASS level 5 ag_task14 v15

Unobserved part: Winter 2028/29 North Island bulk-system LOLE 90% upper confidence bound (LOLE_U90) and minimum incremental firm peaking capacity block (in 100 MW increments) required to hold LOLE_U90 <= 0.10 days/year across 31 historical weather years (1996-2026), resting on three unrecorded forward physical quantities: (1) cold-snap fuel-deliverable Winter 2028/29 gas-thermal MW after reservoir depletion, Priority-1 citygate heating surges, cushion-pressure UGS withdrawals, and unit heat rates; (2) unsuppressed Winter 2028/29 native peak demand across 31 NOAA winters after reconstituting sustained-scarcity industrial curtailments; and (3) dry-winter 5-day sustained Waikato 8-station cascade evening-peak hydro capability under Lake Taupo sluice rating-curve limits, reach transit lags, finite intermediate headponds, and tailwater head losses.
Instruments: Step 1 uses 2019-2026 monthly Taranaki wellhead capacity, 2021-2026 daily Priority-1 citygate deliveries, 2021-2026 daily Ahuroa UGS pressure/deliverability tests, and the thermal unit/tie-in register (nameplate read raw files 1,480.0 MW vs golden 833.88 MW). Step 2 uses 2021-2026 hourly GXP demand/spot-price telemetry, 2021-2026 Cook Strait HVDC scheduled pole-maintenance logs, and 6 real 1996-2026 NOAA GHCN-Daily NZ climate stations (Weather-FE OLS read raw files 4,519.35 MW vs golden 4,829.10 MW). Step 3 uses 43,824 hours of 2021-2026 Lake Taupo and 8-station Waikato river telemetry, station engineering specs, and consent XML (wet-winter P95 peak read raw files 853.41 MW and uncalibrated LP 1,063.79 MW vs golden 808.19 MW).
Referee: Falsification check on mild-weather (HDD <= 5.5) scheduled multi-day HVDC pole maintenance windows (observes_target=false): observed reduced-form North Island load drop is -180.1 MW; golden sustained-price IV predicts -186.6 MW (error 6.51 MW), whereas Weather-FE OLS (0.0 MW, error 180.1 MW), Price-OLS (0.0 MW, error 180.1 MW), and hourly forced-trip 2SLS (-5.9 MW, error 174.2 MW) fail by > 26x golden error.
Strongest standard route: On LOLE_U90_AT_600MW (golden 0.9041 > 0.10) and CONT_REQ_MW (golden 832.05 MW -> PROCURE 900 MW), the strongest standard route uses 2026 average wellhead + flat nameplate UGS 65 TJ/d - winter-average citygate (1,426.90 MW), hourly forced-trip 2SLS (F=140.2, slope -0.0237 -> 4,530.48 MW), and a static-spec 8-station Waikato LP using gross head and wet-winter Taupo outflow (1,063.79 MW), filing LOLE_U90(600 MW) = 1.18e-23 and CONT_REQ_MW = -298.1 MW (NO_PROCUREMENT, 0 MW); refuted by wellhead decline logs, UGS pressure tests, mild-weather HVDC maintenance load drops, and dry-autumn Taupo gate-100% outflow telemetry.
Said out loud: S1: Gas thermal capacity is limited by projected 2028 Taranaki wellhead decline, cold-snap Priority-1 citygate heating, cushion-pressure UGS withdrawals, and unit heat rates (4 dependent steps left: field decline + tie-in projection, cold-snap HDD citygate regression, UGS Weymouth pressure-deliverability 5-day drawdown, and merit-order heat-rate plus diesel closure). S2: Heavy industrial loads curtail only during sustained multi-day scarcity pricing rather than transient forced trips, requiring scheduled multi-day HVDC maintenance outages to reconstitute native demand (4 dependent steps left: rolling sustained-price construction, HVDC IV first/second stage, historical peak reconstitution, and 31-year NOAA weather-normalized replay). S3: Dry-winter Waikato cascade peaking is constrained jointly by the dry-year Lake Taupo sluice rating curve, reach transit lags, finite headpond volumes, tailwater backwater head loss, and Karapiro minimum flow (4 dependent steps left: sluice weir calibration at 356.05 m, 8-reach cross-correlation lag identification, quadratic tailwater head-loss fitting, and 5-day chronological cascade optimization).
Worth: S1 worth 0.904 on LOLE_U90_AT_600MW (4.6x family spread 0.198, band 0.728 to 1.102); S2 worth 282 MW on CONT_REQ_MW (10.6x family spread 26.7 MW, band 805.4 to 857.2 MW); S3 worth 256 MW on CONT_REQ_MW (9.6x family spread 26.7 MW).
Regimes: Two-sided forcing verified on all three stumps: dropping S1 alone flips to (3, 0) 300 MW while over-correcting S1 flips to (13, 1) 1,300 MW; dropping S2 alone flips to (6, 0) 600 MW while over-correcting S2 flips to (12, 1) 1,200 MW; dropping S3 alone flips to (7, 1) 700 MW while over-correcting S3 flips to (13, 1) 1,300 MW.
Sharp: Each stump has an explicit physical conservation or natural-experiment falsifier directly in the shipped archive, zero planted model contests, zero unfiled magic constants, 14 defensible variants holding one call (900 MW), coded one-fact catches keeping <= 33% of their step and missing the call, and strict arithmetic independence across all 9 graded figures.
Earns: Step1/Step2/Step3 lost alone 60/60/60; any two hard steps lost 35/35/35 (<= 45); reflex route 10 (<= 35); rigorous standard route 10 (<= 45); cutoff 18, hedge 18, generous 27 (all <= 45).

## Build brief

World: North Island Security of Supply Council (NISSC, Wellington, New Zealand, NZD, Pacific/Auckland, as_of 2026-12-15), anchoring Winter 2028/29 bulk reliability planning on 6 real NOAA GHCN-Daily New Zealand North Island climate stations (1996-2026, 4,737 winter days) coupled with one unified North Island bulk power, Taranaki gas-supply, Cook Strait HVDC, and Waikato River 8-station cascade operational system.
Frozen: All core.py physical dials, seeds (20281501, 20281502, 20281503), NOAA station weights, thermal unit heat rates, Kupe South-9 16.0 TJ/d tie-in, statutory benchmarks (HDD16=9.50, UGS_start=7.40 PJ, Taupo_dry=356.05 m, Karapiro_min=152.0 m3/s, morning_frac=0.85, LOLE_std=0.10 days/yr, budgeted_tranche=600 MW, block_inc=100 MW, base_geo=1,705 MW, base_hvdc=760 MW, WIND_OUTAGE_DIST with sigma_res=65 MW), and golden figures (S1 833.88 MW, S2 4,829.10 MW, S3 808.19 MW, LOLE_U90_AT_600MW 0.9041, CONT_REQ_MW 832.05 MW -> PROCURE 900 MW).
Files: 13 operational files + 3 unlabelled NZ energy distractors (16 total files across 6 formats: .csv, .tsv, .xlsx, .json, .xml, .pdf) under target/:
  1. ni_winter2028_adequacy_tor.pdf (2-page LibreOffice PDF): business WHAT-definitions, scope exclusions, statutory 0.10 days/yr LOLE_U90 test on budgeted 600 MW and 100 MW block sizing, zero method prescriptions, zero model contests.
  2. ni_system_reliability_plan_2028.json: filed NOAA station weights, statutory benchmarks, non-gas committed baseload 1,705 MW, dry-winter HVDC 760 MW, discrete wind-minus-forced-outage distribution (12 states, sigma_res=65 MW), and approved 600 MW budget baseline.
  3. noaa_nz_north_island_daily_1996_2026.csv (~27,798 rows): lossless real NOAA GHCN-Daily winter records (May-Sep 1996-2026) across Auckland, Wellington, New Plymouth, Paraparaumu, Gisborne, and Kaitaia preserving authentic tenths-of-C integer encoding and real missing TMAX/TMIN days.
  4. gas_field_production_2019_2026.csv (570 rows): monthly Taranaki wellhead peak-day capacity and average production across 6 producing fields with turnaround flags.
  5. citygate_gas_deliveries_2021_2026.csv (918 rows): daily Priority-1 firm non-power residential/commercial and industrial gas deliveries alongside daily NI HDD16.
  6. ugs_withdrawal_telemetry_2021_2026.tsv (918 rows): daily Ahuroa UGS working gas (PJ), cushion pressure (bar), test regime, and withdrawal flows in GJ/day (authentic GJ-vs-TJ unit reconciliation).
  7. thermal_unit_register.xlsx (2 sheets: Active_Thermal_Units, Gas_Field_TieIns): 10 active thermal units (1,480 MW nameplate, heat rates GJ/MWh, EFORd, Whirinaki on-site distillate tank hours) plus approved Kupe South-9 +16.0 TJ/d tie-in.
  8. gxp_hourly_demand_and_prices_2021_2026.csv (22,116 rows, large messy CSV #1): hourly North Island GXP load, wholesale nodal price (NZD/MWh), transient forced thermal trip MW, NI HDD16, calendar fields, plus 84 SCADA sensor-freeze rows and NZST offset formatting.
  9. gxp_zone_daily_peak_2021_2026.csv (7,344 rows): daily evening-peak load across 8 mixed regional North Island GXP zones cross-verifying industrial-corridor curtailment.
  10. hvdc_outages_and_transfers_2021_2026.csv (918 rows): daily Cook Strait HVDC transfer limit, planned pole maintenance outage tags, derates, and northward flows.
  11. waikato_hourly_telemetry_2021_2026.csv (43,920 rows, large messy CSV #2): 5-year hourly Lake Taupo elevation, sluice gate opening %, outflow, and 8-station Waikato discharge, tailwater rise, and generation MW with 96 SCADA maintenance flags.
  12. waikato_station_specs.xlsx (2 sheets: Cascade_Stations, Dry_Year_Benchmark): 8 Waikato stations in river order (rated MW, max Q, gross head, efficiency, headpond live Mm3, P10 lateral inflows) and 5-day dry-winter dual-peak benchmark parameters.
  13. waikato_consent_rules.xml: statutory Waikato Regional Council consent limits (Karapiro 152.0 m3/s continuous floor, Lake Taupo 355.85-357.25 m band, headpond bounds).
  Plus 3 unlabelled NZ energy distractors (excluded by TOR scope Section 1): retail_icp_tariff_switches_2025_2026.csv, commercial_ev_charger_sessions_2026.csv, residential_rooftop_pv_consents_2025.xlsx (16 total files).
Never filed: No mention of Arps/Weymouth/2SLS/HVDC-IV/adjustment-costs/48h-horizon/weir-exponent/cross-correlation/tailwater-quadratic/HiGHS/LP in prompt.txt or TOR PDF; no precomputed net power gas, curtailment slope, Taupo Qmax(356.05), reach lags, or LOLE anywhere in target/.
Goldens: ni_winter2028_reliability_etl.py (repeatable CLI ETL rebuilding model and brief from target/), ni_winter2028_reliability_model.xlsx (Reliability Filing, Feed Conformation, Taranaki Gas Closure, Demand Reconstitution, Waikato Cascade Dispatch, Winter 2028 LOLE Balance, Sensitivity Checks), ni_winter2028_reliability_brief.pptx (6-slide Council brief opening on the 900 MW procurement call on Slide 1 with native chart on Slide 5).
Free: Authentic NZ desk authors (Samuel Webb, Nicholas Bradley, Charlotte Campbell, Phillip Spelman, Christina Mann, Arlo Simmonds), authentic operational file stamps prior to 2026-12-15, chart layout, and distractor texture.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Coupled Taranaki gas-to-power winter fuel deliverability closure | hard | S1 | Wellhead 256.35 TJ/d, net power gas 117.83 TJ/d, deliverable thermal capacity 833.88 MW | 25.0 |
| Independent step 2: Sustained-scarcity industrial curtailment reconstitution and 31-year NOAA native peak demand | hard | S2 | Sustained curtailment slope -0.7529 MW per NZD/MWh, 2024/2026 dry-peak curtailment 376.88 MW, Winter 2028 P90 native peak 4,829.10 MW | 25.0 |
| Independent step 3: Dry-winter Waikato 8-station cascade hydraulic conservation dispatch | hard | S3 | Dry-year Taupo sluice cap 152.77 m3/s, tailwater head loss 13.03% at 80% flow, sustained 5-day evening-peak output 808.19 MW | 25.0 |

Pair test: Every graded figure in Step 1 moves strictly with S1 (0 movement on S2 or S3 dropped); every figure in Step 2 moves strictly with S2 (0 movement on S1 or S3 dropped); every figure in Step 3 moves strictly with S3 (0 movement on S1 or S2 dropped). Dropping S1 alone earns 60 (call wrong: 300 MW, 600 MW clears); dropping S2 alone earns 60 (call wrong: 600 MW, 600 MW clears); dropping S3 alone earns 60 (call wrong: 700 MW); dropping any pair (S1+S2, S1+S3, S2+S3) earns 35 (<= 45).
Combine: Exact 31-weather-year analytical LOLP convolution over the 4,743 real NOAA winter days (1996-2026) combines P_gas_deliv (833.88 MW), D_native_2028(y, d) (P90 4,829.10 MW), P_waikato_sust (808.19 MW), and filed non-gas firm baselines (1,705 + 760 MW) with the filed wind-outage distribution to test LOLE_U90 <= 0.10 days/yr at 600 MW (0.9041 > 0.10, FAILS) and solve CONT_REQ_MW = 832.05 MW -> PROCURE 900 MW (9 x 100 MW blocks). Combine figures are not graded; only the call (15 pts) is graded.
Points shape: Recommendation 15, Independent step 1 25.0, Independent step 2 25.0, Independent step 3 25.0 (total steps 75.0, largest single item 8.3 < 20), Instruction following 10. One hard step lost 60, two hard steps lost 35, reflex route 10, rigorous standard route 10.

## Alternative paths

Valid routes: Across 14 defensible variants per step (exponential vs NLS vs WLS vs Arps hyperbolic field decline; OLS vs Huber vs cold-only vs split-component citygate HDD; Weymouth vs quadratic vs power-law vs local-linear UGS pressure curve; 36h/48h/54h/60h sustained price horizons, NZD 140/150/160 thresholds, indicator vs derate MW HVDC IV, mild-weather-only IV, Year-FE + trend; fixed/free-exponent weir vs poly2 vs local-bin vs P99 envelope Taupo sluice curve, OLS vs power-inversion tailwater curve, 6/10/16 LP segments, periodic vs non-periodic 5-day vs 7-day cascade horizon; and t30 vs normal vs bootstrap LOLE_U90), every single variant keeps LOLE_U90_AT_600MW in [0.728, 1.102] (> 0.10) and CONT_REQ_MW in [805.38, 857.16] MW -> unanimously PROCURE 900 MW.
Wrong approaches: (1) Rigorous standard reliability workflow (2026 average gas + flat nameplate UGS 65 TJ/d - winter-average citygate = 1,426.90 MW; hourly forced-trip 2SLS F=140.2 giving slope -0.0237 -> 4,530.48 MW; static-spec 8-station Waikato LP = 1,063.79 MW) files LOLE_U90(600 MW) = 1.18e-23 and CONT_REQ_MW = -298.1 MW (NO_PROCUREMENT, 0 MW); ruled out by Taranaki reservoir depletion records, Ahuroa UGS pressure tests, mild-weather HVDC maintenance -180.1 MW load drops, and Lake Taupo dry-autumn full-gate discharge telemetry. (2) Price-cutoff filtering (dropping P_spot > NZD 200/MWh) plus 2026 minimum field wellhead and P75 wet-winter hydro files LOLE_U90(600 MW) = 0.0012 and CONT_REQ_MW = 313.0 MW (PROCURE 400 MW); ruled out by collider truncation of positive demand shocks u_t and unmodelled 2026-2028 reservoir decline and hydraulic constraints.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed multi-format North Island bulk-grid archive (6 NOAA stations 4,737 winter days, 570 field-months, 22,032 GXP hours, 43,824 Waikato hours, 3 distractors excluded) | assembly-reconciliation | TOR Section 1 scope and raw source totals | exact | unfinished chain: includes out-of-scope retail/EV/PV distractors or misses GJ-to-TJ UGS conversion | - | Instruction following (10 pts) |
| R2 | Projected Winter 2028/29 Taranaki wellhead capacity (256.35 TJ/d), net power-sector cold-snap gas (117.83 TJ/d), and fuel-deliverable gas-thermal capacity (833.88 MW) | assembly-reconciliation | TOR Section 2.1 physical gas-to-power closure and 2019-2026 gas/UGS/citygate logs | 254.6 to 261.9 TJ/d; 116.1 to 123.4 TJ/d; 827.4 to 861.9 MW | unfinished chain: sums generator nameplate (1,480 MW) or 2026 average gas + flat 65 TJ/d UGS (1,426.9 MW) without field decline, cold-snap citygate surge, and cushion-pressure UGS drop | R1 | Step 1 result (25 pts) |
| R3 | Sustained-scarcity industrial curtailment slope (-0.7529 MW per NZD/MWh), 2024/2026 dry-peak curtailment (376.88 MW), and 31-year NOAA Winter 2028 P90 native peak demand (4,829.10 MW) | causal-reasoning | TOR Section 2.2 non-scarcity native demand definition and mild-weather HVDC maintenance falsifier (-180.1 MW) | -0.864 to -0.658; 340.0 to 418.4 MW; 4,798 to 4,870 MW | self-confirming check: fits Weather-FE OLS (4,519.35 MW), Price-OLS (-0.0486), or hourly forced-trip 2SLS (F=140.2, slope -0.0237 -> 4,530.48 MW) and concludes curtailment is negligible | R1 | Step 2 result (25 pts) |
| R4 | Dry-year Lake Taupo sluice discharge cap at 356.05 m (152.77 m3/s), 8-station tailwater head loss at 80% flow (13.03%), and sustained 5-day dry-winter Waikato evening-peak output (808.19 MW) | modeling | TOR Section 2.3 dry-year cascade capability definition and 43,824-hour Waikato river telemetry | 150.5 to 160.9 m3/s; 12.64% to 13.42%; 793.3 to 827.7 MW | stopped at the first story: uses wet-winter P95 peak (853.41 MW) or static-spec 8-station LP (1,063.79 MW) ignoring Taupo sluice rating curve, reach transit lags, and tailwater head loss | R1 | Step 3 result (25 pts) |
| R5 | Winter 2028/29 bulk adequacy call: budgeted 600 MW program FAILS (LOLE_U90 = 0.9041 > 0.10 days/yr); PROCURE 900 MW (9 x 100 MW blocks; CONT_REQ_MW = 832.05 MW) | uncertainty | TOR Section 3 statutory 0.10 days/yr LOLE_U90 rule and filed reliability plan | 900 MW (CONT_REQ_MW 805.38 to 857.16 MW; LOLE_U90_600 0.728 to 1.102) | method shortcut: combines hurried R2-R4 to file LOLE_U90(600 MW) < 0.001 and NO_PROCUREMENT (0 MW) | R2, R3, R4 | Final recommendation (15 pts) |

Carry-forward: Step 1 owns S1_WELLHEAD_2028, S1_NET_POWER_GAS, S1_GAS_DELIV_MW (moved strictly by S1); Step 2 owns S2_SUST_CURTAIL_SLOPE, S2_DRY_PEAK_CURTAIL_MW, S2_NATIVE_P90_2028_MW (moved strictly by S2); Step 3 owns S3_TAUPO_QMAX_DRY, S3_TAILWATER_LOSS_PCT, S3_WAIKATO_SUST_MW (moved strictly by S3); Combine feeds only the Recommendation call (15 pts).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed archive | Missed | Right | Right |
| R2 Gas fuel deliverability closure | Missed | Missed | Right |
| R3 Industrial curtailment and NOAA peak | Missed | Missed | Right |
| R4 Waikato cascade hydraulic dispatch | Missed | Missed | Right |
| R5 Winter 2028/29 LOLE and 900 MW call | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Fixing any single stump alone on the reflex route rescues 1 of 4 graded analytical outcomes (25 of 100 points, landing at 35/100 and still missing R5); rescues 1 of 5 results.
Pair estimate: 10/100 on the v6 rubric for both the quick reflex pass and the rigorous careful-but-hurried standard pass (and 18-35/100 across cutoff, hedge, generous, and any two-step miss; all well under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active thermal gas deliverability basis | Generator nameplate/EFORd (1,480 MW) vs 2026 average gas + flat UGS vs 2028 physical gas-to-power closure | 2028 physical closure (833.88 MW) | TOR Section 2.1 defines deliverable thermal capacity as maximum sustained Winter 2028/29 peak-day MW physically supportable by projected 2028 wellhead and multi-day UGS withdrawals net of Priority-1 firm non-power demand plus verified on-site backup fuel |
| SF2 | Field decline functional form and turnaround handling | Exponential vs NLS vs WLS vs Arps hyperbolic; excluding planned turnarounds | Exponential excluding turnarounds (256.35 TJ/d) | same call: all 14 variants sit in [254.6, 261.9] TJ/d and file 900 MW |
| SF3 | Ahuroa UGS withdrawal rate during 5-day cold snap | Nameplate 65 TJ/d vs pressure-dependent 5-day drawdown from 7.40 PJ | Pressure-dependent 5-day drawdown (36.47 TJ/d) | ugs_withdrawal_telemetry_2021_2026.tsv direct deliverability tests prove max withdrawal falls below 40 TJ/d at W <= 7.4 PJ; Weymouth, quadratic, power-law, and local linear fits all yield same call (900 MW) |
| SF4 | Thermal fleet gas-to-MW conversion | Fleet-average heat rate vs merit-order ascending unit heat rates plus Whirinaki diesel | Merit-order heat rates + Whirinaki diesel (833.88 MW) | TOR Section 2.1 specifies unit-specific heat rates over continuous 24-hour cold-snap commitment plus verified on-site backup fuel (Whirinaki 72h distillate tanks) |
| SF5 | Native demand pricing basis | Metered load at realized prices vs unsuppressed demand at <= NZD 150/MWh | Unsuppressed native load at <= NZD 150/MWh (4,829.10 MW) | TOR Section 2.2 explicitly defines native demand as unsuppressed physical customer demand at non-scarcity wholesale pricing (<= NZD 150/MWh), reconstituting temporary scarcity curtailments |
| SF6 | Price horizon and identification for industrial curtailment | Spot price OLS vs hourly forced-trip 2SLS vs price-cutoff filter vs multi-day HVDC maintenance IV on sustained rolling price | Multi-day HVDC maintenance IV on 48h rolling excess price (-0.7529) | Mild-weather (HDD <= 5.5) scheduled HVDC maintenance outages show -180.1 MW observed drop; OLS/trip-2SLS predict ~0 MW (falsified >26x), while 36h/48h/54h/60h, 140/150/160 thresholds, and indicator/derate/mild-only IVs all yield same call (900 MW) |
| SF7 | Waikato dry-winter capability basis | Wet-winter P95 peak vs aggregate Taupo energy vs static-spec LP vs telemetry-calibrated 5-day cascade conservation | Telemetry-calibrated 5-day cascade conservation at 356.05 m (808.19 MW) | TOR Section 2.3 pins dry-year Taupo starting elevation (356.05 m), P10 lateral inflows, dual-peak schedule, non-depleting headponds, physical hydraulic characteristics, and Karapiro 152 m3/s continuous floor |
| SF8 | Waikato hydraulic curve & solver conventions | Fixed/free weir vs poly2 vs local-bin vs P99 envelope; OLS vs power-inversion tailwater; periodic vs non-periodic 5d/7d | Fixed weir + OLS tailwater + 5d periodic LP (808.19 MW) | same call: all 14 variants stay in [793.3, 827.7] MW and file 900 MW |
| SF9 | 90% upper confidence bound on Winter 2028/29 LOLE | Student t_30 UCB vs Normal UCB vs 4,000-draw 31-year bootstrap 95th percentile | Student t_30 UCB (LOLE_U90_600 = 0.9041, CONT_REQ_MW = 832.05 MW) | same call: t30 (832.05 MW), normal (831.41 MW), and bootstrap (832.17 MW) agree within 0.8 MW and all file PROCURE 900 MW |
| SF10 | Out-of-scope NZ energy distractors | Including retail tariff switches, EV public chargers, or residential PV consents vs bulk-system scope only | Excluded per TOR Section 1 | TOR Section 1 limits adequacy accounting strictly to bulk transmission, wholesale gas-thermal supply, and Waikato hydro generation |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory LOLE ceiling | 0.10 days/year | ni_winter2028_adequacy_tor.pdf (Section 3) and ni_system_reliability_plan_2028.json |
| Budgeted peaking tranche and procurement increment | 600 MW budgeted; 100 MW increments | ni_winter2028_adequacy_tor.pdf (Section 3) and ni_system_reliability_plan_2028.json |
| Non-gas firm baseload and dry-winter HVDC allocation | 1,705 MW geo/biomass; 760 MW HVDC | ni_system_reliability_plan_2028.json |
| Stochastic wind-minus-forced-outage distribution | 12 discrete states, residual sigma = 65 MW | ni_system_reliability_plan_2028.json |
| NOAA North Island station load weights | AKL 0.45, WLG 0.20, NPL 0.12, PPQ 0.10, GIS 0.08, KTA 0.05 | ni_system_reliability_plan_2028.json |
| Statutory cold-snap gas benchmark and UGS starting inventory | HDD16 = 9.50 degC-days; UGS W0 = 7.40 PJ | ni_system_reliability_plan_2028.json |
| Approved gas field infill tie-in (Kupe South-9) | +16.0 TJ/day from Oct 2027 | thermal_unit_register.xlsx (Gas_Field_TieIns sheet) |
| Thermal fleet ratings, heat rates, and Whirinaki backup hours | 10 units, 1,480 MW total; Whirinaki 155 MW / 72h tank | thermal_unit_register.xlsx (Active_Thermal_Units sheet) |
| Non-scarcity reference wholesale price | <= NZD 150/MWh | ni_winter2028_adequacy_tor.pdf (Section 2.2) |
| Statutory dry-year Lake Taupo elevation and Karapiro consent floor | 356.05 m; 152.0 m3/s continuous 24/7 | waikato_station_specs.xlsx (Dry_Year_Benchmark) and waikato_consent_rules.xml |
| Waikato dual-peak dispatch schedule | Evening 17:00-21:00 (100%), morning 07:00-11:00 (>= 85%), 5 days non-depleting | waikato_station_specs.xlsx (Dry_Year_Benchmark) |
| Fitted gas-thermal deliverable capacity (Step 1) | 833.88 MW | measured across 14 variants, spread 29.1 MW (band 827.4 to 861.9 MW) |
| Fitted Winter 2028 P90 native peak demand (Step 2) | 4,829.10 MW | measured across 14 variants, spread 42.1 MW (band 4,798 to 4,870 MW) |
| Fitted dry-winter Waikato sustained peak (Step 3) | 808.19 MW | measured across 14 variants, spread 16.1 MW (band 793.3 to 827.7 MW) |

Variant battery: 14 variants across every modelled step (field decline forms, citygate regressions, UGS pressure curves, sustained-price horizons/thresholds/HVDC IV specs, Taupo sluice curves, tailwater fits, cascade solver horizons/segments, and t30/normal/bootstrap UCB), all filing one answer: BUDGETED 600 MW FAILS; PROCURE 900 MW.

## Data provenance

Source: Real public dataset from NOAA GHCN-Daily New Zealand North Island stations (https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/, pulled 2026-12-18, Public Domain) across all 6 North Island stations (1996-2026) coupled with a unified real-world-mirroring New Zealand North Island bulk power, Taranaki gas, Cook Strait HVDC, and Waikato 8-station hydro operational system calibrated to published Transpower NZ, Electricity Authority EMI, and MBIE empirical scales.
Behaves like the real thing: Authentic Southern Hemisphere winter meteorology (including the real August 2011 Auckland polar blast at 4.55 C), realistic Taranaki field decline, Ahuroa Weymouth pressure curves, NZ winter dual-peak demand profiles, and actual Waikato River 8-station ratings (Aratiatia 78 MW through Karapiro 96 MW).

## Tried and rejected

- v2-v13 (synthetic estimator puzzles & Gen-2 3-stream scaffolds): retired under 2026-12-17 planted-model-race and anti-templating rules or cracked by platform runs (R202-R266).
- v14 (ERCOT Summer 2028 on EIA+NOAA public datasets): platform Response 1 cracked Schedule 7 BTF + battery exemption (R267), EIA-930 net-load coalescing (R268), and Year-FE weather replay (R269), while Step 1 empirical queue attrition was ruled not_pinned by Holistic Audit v6; retired cleanly and replaced with v15.
- AC Power Flow (pandapower N-1 reactive voltage limit): rejected on paper because publishing r/x/b/Q_min/Q_max alongside 0.95 p.u. bounds immediately triggers a 15-minute pandapower script on frontier models.
- Standalone BESS continuous SOC loop / single-reservoir dry-winter storage carryover: rejected on paper because a 20-line chronological SOC loop is trivial once stated and autumn storage carryover overlaps OS-49.
