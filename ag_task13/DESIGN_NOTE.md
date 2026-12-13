# ag_task13: Bow Valley Hydrogen and Storage Corp. 2028 AESO Firm FFR Bid Tier Optimization (v3)

## Stump core

Proved in `ag_task13/generator/core.py` (seed `132028`, confirmed `35/35 CORE PASS level 5`, `0/336` internal Cartesian variant flips including Power-law Poisson GLM).

| Tier | Truth (CAD M) | Golden (CAD M) | Family spread | Drop S1 | Drop S2 | Drop S3 | Plant-Quad Rival | Direct | Rigorous / Reflex | Opened by |
|---|---|---|---|---|---|---|---|---|---|---|
| T040 (40 MW) | 42.12 | 44.06 | 1.010 | 44.06 | 77.71 | 38.00 | 46.82 | 74.21 | 71.65 | forced |
| T060 (60 MW) | 57.28 | 59.54 | 0.993 | 59.54 | 110.01 | 59.82 | 62.90 | 113.14 | 110.29 | forced |
| T080 (80 MW) | 67.95 | 70.21 | 0.732 | 70.17 | 137.51 | 83.27 | 78.05 | 152.01 | 150.52 | S2 |
| T100 (100 MW) | 74.12 | 76.10 | 4.140 | 14.45 | 160.21 | 107.98 | 92.28 | 124.51 | 130.45 | S1 |
| T120 (120 MW) | 69.11 | 67.00 | 12.400 | -140.20 | 167.94 | 121.47 | 95.40 | 7.51 | 15.21 | S3 |
| T140 (140 MW) | -64.02 | -73.63 | 25.000 | -300.31 | 44.13 | 6.81 | -29.15 | -109.95 | -102.10 | forced |

`CORE PASS level 5 ag_task13`

Unobserved part: Bow Valley's true 2028 expected net annual AESO Firm Fast Frequency Response (FFR) contract value across six discrete MW bid blocks (`40, 60, 80, 100, 120, 140 MW`) under a non-additive Newsvendor shortfall-penalty and simultaneous-bank curtailment valuation equation (`policy_dial_or_rule_optimization`), combining three unobserved physical and commercial quantities in distinct units: (1) true fast-ramp capacity of repowered Banks A and B (MW) behind HMI-anchored commissioning checks against unmodified pilot Bank C; (2) true 2028 annual net AESO FFR clearing margin (CAD k/MW-yr) after `+240 MW` of new Alberta merchant BESS supply enters, behind endogenous historical supply-stress correlation; and (3) true simultaneous 3-bank forced curtailment exposure (MWh/yr) under bilinear shared 240 kV bus and cooling-manifold thermal coupling behind rotated historical partial-plant bank dispatch.

Instruments: (1) `commissioning_ramp_tests_2025_2027.csv` (6,720 staged tests across 24 modules; raw face-value workbench readings understate repowered facility headroom at `91.54 MW` vs golden `121.19 MW`, flipping T100 down to T080); (2) `aeso_ffr_clearing_hourly_2025_2027.csv` (26,280 hourly clearing rows) joined to `aeso_intertie_maintenance_2025_2027.csv` (scheduled multi-day BC/MATL/Sask HVDC intertie maintenance derates approved 35 to 115 days ahead; naive OLS reads `2,222.86 CAD k/MW-yr` vs golden `1,381.68 CAD k/MW-yr`, flipping T100 up to T120); (3) `bank_dispatch_telemetry_2025_2027.csv` (78,840 bank-hours across 3 banks) joined to `dcs_curtailment_trips_2025_2027.csv` (bank-tagged forced trip log; per-bank own-load spline reads `34,636 MWh/yr` at T120, plant-aggregate linear reads `56,916 MWh/yr`, and plant-aggregate quadratic reads `61,079 MWh/yr` vs golden `89,880 MWh/yr`, all flipping T100 up to T120).

Referee: Three distinct domain-native non-backtest structural diagnostics (no file observes the 2028 target or repowered Bank A/B PMU audit truth): (1) EIV forward-regression reliability on unmodified Bank C pilot (`k_hat = 0.350`, `b_rev = 1.039`, reliability `0.356`) plus `+109.1` and `+113.2 sigma` repowered Bank A/B shift invalidating zero-centered pilot inverse OLS; (2) strong scheduled intertie derate first stage (`F = 4,981.2`, first-stage `-0.793 MW/MW`, reduced-form `+0.350 CAD/MWh per MW derate`) and Wu-Hausman endogeneity statistic (`t = 146.0`) rejecting OLS attenuation (`b_OLS = -0.098` vs structural `b_IV = -0.442 CAD/MWh/MW`); (3) matched-total-load 3-bank vs 1/2-bank dispatch contrast (`52.4` vs `16.7 plant trips/1,000 hr` inside `45-66 MW`, cross-bank coupling `t = 19.0`, `Corr(L_i, L_{-i}) = -0.332`). Composite structural violation: golden `0.005` vs hurried `1.285`, rigorous `1.176`, one-fact `1.261` (`> 230x` separation).

Strongest standard route: Fits pilot-trained inverse OLS `pmu_audit_mw ~ verified` on unmodified Bank C (`92.20 MW`, shrinking repowered Bank A/B uprating toward the legacy `3.15 MW/module` setpoint under prior shift, L143), fits standard tranche-and-load OLS on `competing_ffr_supply_mw` without instrumenting via scheduled HVDC intertie maintenance derates (`b_OLS = -0.098`, plausible negative sign, clean `R^2 = 0.575`, overstating 2028 `R_net` at `2,222.86 CAD k/MW-yr`, L147), and fits a per-bank flexible spline/GAM on own-bank load `L_i`, grid THD, and ambient temperature (`34,636 MWh/yr` at T120, missing cross-bank shared-bus coupling `L_i * L_{-i}`, L116). Lands on `T080` (`CAD 150.52M` vs `T100` `130.45M`), scoring `10/100`.

Said out loud:
- S1: Commissioning workbench readings anchor toward the legacy pre-populated nameplate; invert repowered Bank A and B uprating via structural forward anchoring slope rather than unshifted pilot inverse OLS. Dependent steps left: 4 (conform multi-unit commissioning extracts, estimate forward module-level EIV slope on Bank C pilot, verify repowered prior shift vs pilot, invert Bank A/B means and total C_eff).
- S2: Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress; estimate the structural merit-order slope via 2SLS instrumented by scheduled multi-day HVDC intertie maintenance derates before pricing 2028 BESS supply additions. Dependent steps left: 4 (conform DST/re-pulled AESO clearing logs, expand scheduled multi-day HVDC intertie outage blocks to hourly UTC derates, fit first-stage and 2SLS merit-order slope with Wu-Hausman diagnostic, integrate over the 8,760-hour 2028 supply outlook).
- S3: Three power-conversion banks share a 240 kV rectifier bus and cooling manifold so simultaneous sibling-bank load multiplies bank trip rates; fit a joint bank-pair model rather than per-bank own-load or plant-aggregate curves. Dependent steps left: 4 (conform 78,840 bank-hour dispatch telemetry and bank-tagged DCS trips, construct sibling-bank load L_{-i} per bank-hour, verify matched-total-load balanced-vs-skewed contrast and fit joint bank-pair rate model, evaluate simultaneous equal-bank L_i = K/3 curtailment across all six tiers).

Worth: S1 worth `61.6 CAD M` on T100 (`51.2x` family spread `1.20`); S2 worth `67.3 CAD M` on T080 (`113.8x` family spread `0.592`); S3 worth `54.5 CAD M` on T120 (`11.1x` family spread `4.92`). Every step band exceeds the `3%` floor (`+/-3.5%` to `+/-7.5%`).

Regimes: Three orthogonal axes (S1 `what` measurement anchoring on repowered modules, S2 `against` endogenous supply IV on market hours, S3 `who` simultaneous cross-bank externality on shared plant infrastructure).

Sharp:
- S1: (1) Pilot inverse OLS passes unshifted Bank C CV and looks well-calibrated (`b_rev = 1.04`); (2) commits to structural forward EIV inversion across repowered prior shift; (3) blind PMU audit sits on unmodified Bank C while repowering sits on Banks A and B; (4) attenuation flips from mild on Bank C to `-29.0 MW` on Banks A and B; (5) owns 3 graded MW figures in Step 1.
- S2: (1) Standard OLS/GAM on `competing_ffr_supply_mw` yields a statistically significant negative merit-order slope (`-0.098 CAD/MWh/MW`) with realistic `R^2 = 0.575` and clean 5-fold CV; (2) commits to 2SLS causal identification via exogenous supply shocks; (3) multi-day scheduled HVDC intertie maintenance blocks sit in a separate operational schedule CSV; (4) endogenous frequency stress biases OLS by `+0.344 CAD/MWh/MW` across `+240 MW` of 2028 BESS entry; (5) owns 3 graded CAD figures in Step 2.
- S3: (1) Per-bank own-load spline and plant-aggregate linear/quadratic models fit historical partial-plant trips cleanly on in-sample CV; (2) commits to joint cross-bank bilinear coupling (`L_i * L_{-i}`); (3) historical dispatch rotated 1-2 active trains (`Corr(L_i, L_{-i}) = -0.332`) while 2028 Firm FFR commits all 3 banks simultaneously (`L_i = K/3`); (4) cross-share rises from `0.43` at historical peaking loads to `0.667` under simultaneous 3-bank dispatch; (5) owns 3 graded trip/MWh figures in Step 3.

Earns: Golden `100`; any 1 hard step lost alone `60` (call flips to T080 or T120); any 2 hard steps lost `35` (`<= 35`); any 1 stump fixed alone on reflex `35`; reflex `10`; rigorous `10`; calibrated `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Bow Valley Hydrogen and Storage Corp. (Strathmore corridor, Alberta, Canada, CAD), grid-coupled green hydrogen electrolysis and LFP battery campus (24 power-conversion modules across 3 banks of 8 sharing one 240 kV rectifier bus and cooling-water manifold; legacy HMI nameplate `3.15 MW/module` = `25.2 MW/bank`, `75.6 MW` legacy total; Banks A and B repowered in late 2024 with higher-current stacks while Bank C retained unmodified pilot modules with blind PMU metering). As-of date `2028-01-12`.

Frozen: Seed `132028`; all parameters in `ag_task13/generator/core.py` (`P_PEN_CAD_PER_MWH=6800`, `N_CALLS_HR=1150`, `SIGMA_OP_MW=4.6`, `F_COINC=0.145`, `SETTLE_SHARE=1.00`, `NOMINAL_MW_PER_MOD=3.15`, `K_ANCHOR_TRUE=0.34`, `S2_BETA_SUPPLY_TRUE=-0.46`, `S2_PLAN_ADD_MW=240`, `S3_B_CROSS_TRUE=0.0212`); optimal tier `T100` (`100 MW`, CAD `76.10M`); all graded figures and bands.

Files:
1. `schedule_bv_ffr_2028.pdf` (2-page commercial AESO 2028 FFR Bilateral Tariff and Operating Schedule via `officepdf.py` pinning the 6 discrete MW bid tiers, the exact non-additive valuation formula, penalty rate CAD 6,800/MWh, 1,150 annual dispatch call hours, 4.6 MW operational SD, 0.145 trip coincidence factor, full 8,760-hr annual settlement basis excl. Feb 29, symmetric 3-bank `K/3` firm commitment allocation across shared plant bus, and `DRY_RUN_ABORT`/`BENCH_DIAG` exclusion; zero method wording, zero file whitelist, zero cueing of IV or cross-bank coupling, zero ampersands).
2. `bow_valley_scada_historian_etl.py` (~1,650-line pure-stdlib production staging ETL pipeline reading ONLY the 4 raw messy historical extracts, stripping re-pulls/aborts, handling mixed Canadian/ISO timestamps in IANA `America/Edmonton` and kW/MW units, guarded by a 1-line realignment call whose naive removal exits 0 silently and induces 4 silent data-flow failures: excess duplicate poll-jitter hours, dropped post-rollover valid hours, cross-stream DCS-to-Dispatch UTC hour misalignment, and unscaled kW commissioning rows).
3. `commissioning_ramp_tests_2025_2027.csv` (messy extract of 6,720 valid tests across 24 modules + replays + kW/MW mixed units + `DRY_RUN_ABORT`/`BENCH_DIAG` rows).
4. `aeso_ffr_clearing_hourly_2025_2027.csv` (large messy spine, 26,280 valid hourly rows with `wind_tranche`, `load_index_z`, `competing_ffr_supply_mw`, `ffr_clearing_cad_mwh` + DST/re-pull duplicates and aborts + mixed dates).
5. `aeso_intertie_maintenance_2025_2027.csv` (clean AESO operational schedule of multi-day planned HVDC intertie maintenance derates across `BC_500KV_TIE`, `MATL_230KV_TIE`, and `SASK_HVDC_TIE` with approval lead days 35 to 115 days ahead).
6. `aeso_2028_wind_reserve_outlook.csv` (clean 8,760-hour 2028 AESO wind-tranche, load index, and projected competing FFR supply table reflecting scheduled 2028 BESS additions).
7. `dcs_curtailment_trips_2025_2027.csv` (messy bank-tagged DCS `FAST_TRIP_CURTAIL` event export + replays, aborts, and mixed timestamps).
8. `bank_dispatch_telemetry_2025_2027.csv` (large messy second-grain SCADA bank-hour dispatch archive, 78,840 valid rows across 26,280 hours x 3 banks with `bank_load_mw`, `grid_thd_pct`, `ambient_temp_c` + sequence-wrapped re-pulls and aborts).
9. `plant_dispatch_envelope_2028.xlsx` (clean 2028 module legacy-nameplate inventory + 6-tier discrete bid schedule via `postprocess.py`; zero `w_highP` lookup table, zero `DRAFT_202X` rows, zero crosswalk).
10. `ro_feedwater_conductivity_2027.csv` (unlabelled industrial distractor: reverse-osmosis feedwater conductivity daily logs).
11. `lh2_cryo_trailer_boiloff_2027.csv` (unlabelled industrial distractor: liquid-hydrogen trailer boil-off logs).
12. `strathmore_utility_water_tariff_2028.xlsx` (unlabelled distractor workbook via `postprocess.py`: municipal industrial water-intake schedule).

Never filed: Never write "anchoring", "prior shift", "errors-in-variables", "endogeneity", "instrumental variable", "2SLS", "Wu-Hausman", "cross-bank coupling", "bilinear", "sibling load", or "simultaneous externality" in any PDF, prompt, or ETL comment; never ship a data dictionary, crosswalk, second Charter PDF, or `w_highP` lookup table; never add auxiliary route-grid or backtest sheets to the golden workbook or `Combine`.

Goldens:
- `bow_valley_2028_ffr_bid.json` (clean commercial bid specification: optimal tier `T100`, 6-tier net valuation table, and Steps 1-3 estimates).
- `bow_valley_2028_ffr_sizing.xlsx` (domain-native linked workbook via `postprocess.py` with tabs `Bid_Recommendation`, `Ramp_Commissioning`, `Market_Clearing_Model`, `Bank_Curtailment_Model`, `Contract_Valuation_Curve`, `Basis_Notes`; zero `Step1/2/3` or audit-harness tabs).
- `bow_valley_2028_ffr_pipeline.py` (clean reproducible Python script invoking the staging ETL and reproducing every 2028 output directly from `target/`).

Free: Exact realistic plant bay tags, technician names strictly from `world.people`, realistic distractor time series, and neutral commercial PDF typography.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Effective continuous fast-ramp headroom (MW) | hard | S1 | Bank A 47.58 MW (45.92 to 49.25), Bank B 48.42 MW (46.73 to 50.12), Facility C_eff 121.19 MW (116.95 to 125.43) | 25 |
| Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD/MWh and CAD k/MW-yr) | hard | S2 | Low-Wind 195.4 CAD/MWh (188.3 to 202.6), Moderate-Wind 156.4 CAD/MWh (150.9 to 161.9), High-Wind 124.5 CAD/MWh (120.1 to 128.9), R_net 1,381.7 CAD k/MW-yr (1,333.3 to 1,430.0) | 25 |
| Independent step 3: Simultaneous 3-bank forced curtailment exposure (MWh/yr) | hard | S3 | T080 curtailment 40,893 MWh/yr (39,400 to 42,400), T100 curtailment 62,955 MWh/yr (58,500 to 65,500), T120 curtailment 89,880 MWh/yr (79,500 to 93,500) | 25 |

Pair test: Every step reads disjoint files and emits distinct physical/commercial units (MW, CAD k/MW-yr, MWh/yr); `core.py` verifies 0/9 figures move when another step's stump is dropped. Dropping S1 alone flips the bid dial from T100 to T080 (CAD 70.17M vs 14.45M under inverse OLS; 70.14M vs 9.46M under face value); dropping S2 alone flips to T120 (CAD 167.94M vs 160.21M); dropping S3 alone flips to T120 (CAD 121.47M vs 107.98M).

Combine: Evaluates the non-additive AESO Schedule BV-FFR-2028 net valuation curve `V(K) = K * R_net / 1000 - P_pen * [N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K)]` across the six discrete tiers (`T040: 44.06M`, `T060: 59.54M`, `T080: 70.21M`, `T100: 76.10M`, `T120: 67.00M`, `T140: -73.63M`), peaking at `T100 (100 MW)` by `+CAD 5.88M` over `T080` and `+CAD 9.09M` over `T120`. Combine figures are ungraded.

Points shape: Recommendation 15, Step 1 25 (largest item 12.5), Step 2 25 (largest item 12.5), Step 3 25 (largest item 12.5), Instruction Following 10. One hard step lost earns 60; any two hard steps lost earn 35; reflex and rigorous routes earn 10.

## Alternative paths

Valid routes:
1. Row-level forward anchoring OLS on Bank C (`C_eff = 122.20 MW`, commits `T100`).
2. Forward anchoring with free intercept, Deming EIV slope, row-level EIV, or per-module median forward slope (`C_eff = 120.98 to 121.54 MW`, commits `T100`).
3. Three-corridor overidentified 2SLS using `BC_500KV_TIE`, `MATL_230KV_TIE`, and `SASK_HVDC_TIE` separately (`R_net = 1,381.80 CAD k/MW-yr`, commits `T100`).
4. Per-tranche 2SLS, Huber-weighted 2SLS, binary outage Wald IV, or year-fixed-effect 2SLS (`R_net = 1,381.12 to 1,383.26 CAD k/MW-yr`, commits `T100`).
5. Joint bank-pair OLS with quadratic own-load term, free sibling-load main effect, bank fixed effects, or weather controls (`E_trip(T120) = 89,713 to 89,882 MWh/yr`, commits `T100`).
6. Plant-level pairwise load-product OLS (`87,936 MWh/yr`) and identity-link Poisson IRLS on bank-hour trip counts (`90,327 MWh/yr`, both commit `T100`).
7. Power-law Poisson GLM `log(rate) = b_0 + b_1 log(L_i) + b_2 log(L_-i)` (`E_trip(T080) = 40,278`, `E_trip(T100) = 58,916`, `E_trip(T120) = 80,385 MWh/yr`, commits `T100` at `CAD 80.08M` vs `T120 CAD 76.36M`).

Wrong approaches:
1. Face-value HMI commissioning (`91.54 MW`), historical tranche-mean AESO clearing prices (`2,463.3 CAD k/MW-yr`), and pooled DCS trip rate (`20,284 MWh/yr` at T120): selects `T080` (`CAD 176.99M` vs `T100` `159.70M`). Ruled out by the `+109.1/+113.2 sigma` repowering shift behind Bank C anchoring, the `4.5x` 2SLS vs OLS supply elasticity gap (`WH t = 146.0`), and the `52.4 vs 16.7` three-bank vs one/two-bank matched-load trip contrast (`[45, 66] MW`).
2. Pilot-trained inverse OLS for commissioning (`92.20 MW`), standard tranche-and-load OLS on competing supply (`2,222.9 CAD k/MW-yr`), and per-bank own-load spline or plant-aggregate linear/quadratic trip regression (`34,636` to `61,079 MWh/yr`): selects `T080` (`CAD 150.52M` vs `T100` `130.45M`; dropping S2 or S3 alone selects `T120`). Ruled out by Bank C pilot EIV reliability `0.356` under repowered prior shift, first-stage `F = 4,981.2` and Wu-Hausman `t = 146.0`, and cross-bank coupling `t = 19.0`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2027 commissioning, AESO clearing, DCS bank trips, and 3-bank dispatch staging tables | assembly-reconciliation | Schedule BV-FFR-2028 record definitions | exact | method shortcut: naive removal of ETL guard drops post-rollover rows and leaks DST duplicates | - | Instruction following |
| R2 | Effective continuous fast-ramp headroom for Bank A, Bank B, and Facility C_eff (MW) | missingness-measurement | Schedule BV-FFR-2028 Section 2.1 continuous ramp capability definition | +/-3.5% (116.95 to 125.43 MW) | self-confirming check: pilot-trained inverse OLS passes unshifted pilot CV while shrinking repowered Bank A/B uprating toward zero | R1 | Independent step 1 result |
| R3 | Projected 2028 Low-Wind and Moderate-Wind clearing prices and annual net margin R_net (CAD k/MW-yr) | causal-reasoning | Schedule BV-FFR-2028 Section 2.2 annual clearing margin basis | +/-3.5% (1,333.3 to 1,430.0 CAD k/MW-yr) | method shortcut: standard OLS/GAM on competing supply yields negative slope and R^2=0.575 while missing supply endogeneity | R1 | Independent step 2 result |
| R4 | Simultaneous 3-bank forced curtailment exposure at T080, T100, and T120 (MWh/yr) | modeling | Schedule BV-FFR-2028 Section 2.3 simultaneous equal-bank dispatch rule | 79,500 to 93,500 MWh/yr at T120 (admitting Power-law Poisson) | method shortcut: per-bank own-load spline or plant-aggregate linear/quadratic regression misses simultaneous sibling-bank thermal interaction | R1 | Independent step 3 result |
| R5 | Optimal 2028 AESO Firm FFR bid tier (T100, 100 MW) | synthesis | Schedule BV-FFR-2028 Section 3 Newsvendor net annual value maximization | exact tier (T100) | unfinished chain: combines understated repowered headroom, overstated OLS clearing margin, and understated own-load trip curve to land on T080 | R2, R3, R4 | Final Recommendation |

Carry-forward: R2 (`S1_BankA_MW`, `S1_BankB_MW`, `S1_Ceff_MW`) belongs solely to Step 1 (`S1`); R3 (`S2_LowWind_CAD`, `S2_ModWind_CAD`, `S2_Rnet_kMWyr`) belongs solely to Step 2 (`S2`); R4 (`S3_Etrip080_MWh`, `S3_Etrip100_MWh`, `S3_Etrip120_MWh`) belongs solely to Step 3 (`S3`); R5 is the ungraded-formula Recommendation (`T100`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed staging tables | Missed | Right | Right |
| R2 Effective fast-ramp headroom (MW) | Missed | Missed | Right |
| R3 Projected 2028 clearing margin (CAD k/MW-yr) | Missed | Missed | Right |
| R4 Simultaneous 3-bank curtailment exposure (MWh/yr) | Missed | Missed | Right |
| R5 Optimal 2028 FFR bid tier (T100) | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Invert repowered Bank A/B commissioning anchoring via Bank C forward regression; rescues 1 of 5 results (Step 1 only; T100 still missed because S2+S3 lost lands on T120).
Pair estimate: 10.0 on the v6 rubric (reflex 10.0, rigorous 10.0, any two hard steps lost 35.0, all strictly under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Commissioning abort rows (`DRY_RUN_ABORT` / `BENCH_DIAG`) | Include all rows vs exclude non-acceptance runs | Exclude non-acceptance runs | Schedule BV-FFR-2028 Section 1.2 (valid commissioning tests only) |
| SF2 | Step 1 Bank C calibration estimator | Forward module-level OLS vs row-level forward OLS vs Deming EIV vs inverse pilot OLS | Forward module-level OLS (`121.19 MW`) | Forward/Deming/row/median variants give `same call` (`T100`); inverse OLS ruled out by pilot EIV reliability `0.356` under `+109.1/+113.2 sigma` repowered shift |
| SF3 | Step 1 Bank C headroom basis | Direct Bank C PMU audit mean vs inverted Bank C workbench | Direct Bank C PMU audit mean (`25.18 MW`) | `same call` (`T100`, differs by `< 0.08 MW`) |
| SF4 | Step 2 AESO supply elasticity estimator | 2SLS instrumented by scheduled HVDC intertie derates vs standard OLS/GAM on `competing_ffr_supply_mw` | 2SLS (`-0.4417 CAD/MWh/MW`, `R_net = 1,381.7`) | Named data: scheduled intertie first-stage `F = 4,981.2` and Wu-Hausman endogeneity `t = 146.0` |
| SF5 | Step 2 2SLS specification variants | Pooled total-derate 2SLS vs 3-corridor 2SLS vs per-tranche 2SLS vs Huber 2SLS vs binary Wald IV vs year-FE 2SLS | Pooled total-derate 2SLS | `same call` (`T100`, spread `< 2.2 CAD k/MW-yr`) |
| SF6 | Step 3 simultaneous curtailment functional form | Joint bank-pair bilinear/power-law coupling vs per-bank own-load spline vs plant-aggregate linear/quadratic | Joint bank-pair bilinear OLS (`E_trip(T120) = 89,880 MWh/yr`) | Named data: matched-total-load 3-bank vs 1/2-bank contrast (`52.4` vs `16.7 trips/1,000 hr` in `[45, 66] MW`) and coupling `t = 19.0` |
| SF7 | Step 3 joint specification variants | Bank-hour bilinear OLS vs quadratic own-load vs free `L_{-i}` main effect vs bank FE vs Poisson IRLS vs plant-pair OLS vs weather controls vs Power-law Poisson GLM | Bank-hour bilinear OLS | `same call` (`T100`, all 8 variants inside Step 3 bands `39,400-42,400`, `58,500-65,500`, `79,500-93,500 MWh/yr`) |
| SF8 | Newsvendor shortfall penalty valuation | Closed-form normal integral (`sigma_op = 4.6 MW`) vs Monte Carlo replay | Closed-form Gaussian Newsvendor integral | Schedule BV-FFR-2028 Section 3.1 pins normal headroom uncertainty `sigma_op = 4.6 MW` (`same call` across 50k MC seeds) |
| SF9 | Bid tier optimization objective | Maximize expected net annual value `V(K)` across `{40..140}` MW vs zero-shortfall ceiling | Maximize expected net annual value `V(K)` (`T100 = CAD 76.10M`) | Schedule BV-FFR-2028 Section 3.2 explicitly pins maximizing expected net annual contract value |
| SF10 | ETL duplicate replay handling | Keep latest valid canonical sequence per observation vs keep first raw row | Latest valid canonical sequence via staging ETL | Schedule BV-FFR-2028 Section 1.2 (latest reconciled telemetry transmission) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Discrete bid tiers (`K`) | `40, 60, 80, 100, 120, 140 MW` | `schedule_bv_ffr_2028.pdf` Section 1.1 and `plant_dispatch_envelope_2028.xlsx` |
| Non-delivery penalty rate (`P_pen`) | `CAD 6,800 / MWh` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Annual FFR dispatch call hours (`N_calls`) | `1,150 hr/yr` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Operational headroom delivery SD (`sigma_op`) | `4.6 MW` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Trip-to-FFR-call coincidence share (`f_coinc`) | `0.145` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Annual availability settlement basis | `8,760 hr/yr` (`1.00` full-year firm settlement excl. Feb 29) | `schedule_bv_ffr_2028.pdf` Section 2.2 |
| Simultaneous 3-bank firm dispatch split | `L_A = L_B = L_C = K / 3 MW` across 8,760 hr | `schedule_bv_ffr_2028.pdf` Section 2.3 and `plant_dispatch_envelope_2028.xlsx` |
| Legacy HMI module nominal rating | `3.15 MW` (24 modules, `75.6 MW` legacy facility) | `plant_dispatch_envelope_2028.xlsx` sheet `Module_Inventory` |
| Structural anchoring slope (`k_hat`) | `0.3502` (`7-variant spread 0.3426 to 0.3518`) | Estimated from `commissioning_ramp_tests_2025_2027.csv` (Bank C pilot), Step 1 band |
| Structural AESO supply slope (`beta_IV`) | `-0.4417 CAD/MWh/MW` (`6-variant spread -0.4425 to -0.4413`) | Estimated from `aeso_ffr_clearing_hourly_2025_2027.csv` + `aeso_intertie_maintenance_2025_2027.csv`, Step 2 band |
| Cross-bank thermal coupling (`b_cross`) | `22.74 per 10^6 MW^2-bank-hr` (bilinear; Power-law Poisson admitted in Step 3 MWh bands) | Estimated from `bank_dispatch_telemetry_2025_2027.csv` + `dcs_curtailment_trips_2025_2027.csv`, Step 3 band |

Variant battery: 336 variants across every modelled transport (7 Step 1 x 6 Step 2 x 8 Step 3 defensible estimator forms including Power-law Poisson GLM), every variant filing one answer (`T100`, 0 flips). Internal sweep stays inside `core.py` and `checks.py`, never shipped in `submission.md` or deliverables.

## Tried and rejected

- Architecture v1 (2026-12-13, Nordfjord Kraftsamvirke BA, Western Norway): reached READY (`NO LEAK`, `DETERMINISTIC`), then retired before upload after the 2026-12-13 client structural-template audit banned 6-unit x 3 additive same-unit channels vs threshold + uniform closed-archive F1-F3 backtests + drop-one/Cartesian method-grid closeout (`surface.house_template` BLOCK 3/8); re-rooted to v2 single-facility non-additive policy dial optimization (`policy_dial_or_rule_optimization`, 0/8 tells).
- Architecture v2 (2026-12-13, Bow Valley Hydrogen and Storage Corp.): reached READY (`NO LEAK`, `DETERMINISTIC`) and tested on platform Response 1, which missed Step 1 (`anchored_second_reading`, `L143`, flipping call to `T140`) cleanly (`0/25`), but solved Step 2 (clean 450 MW reserve gap with `R^2 = 0.995`, logged as `R194`) and Step 3 (bimodal 1.80 bar split cued by Schedule Sec 2.3 and `w_highP`, logged as `R195`), scoring `0.57` holistic / `60.0` triage (`REDESIGN`). Redesigned to v3 preserving live-proven Step 1 (flipped to repowered Bank A/B uprating so S1 flips T100 down to T080 with zero squeeze) and replacing Steps 2 and 3 with `endogenous_supply_instrument` (`L147`, 2SLS via scheduled HVDC intertie maintenance derates, `R^2 = 0.575`) and `joint_change_across_substitutes` (`L116`, bilinear 3-bank thermal coupling with zero lookup table or PDF cueing).
- Initial v3 draft with degraded Banks A/B + thermal retirement (`dropS1 -> T140`, `dropS3 -> T120`): both S1 and S3 pushed upward simultaneously on equally-spaced `{100, 120, 140}` tiers under convex `E_trip(K)`, squeezing `Short(T120)` into a `1.5 MW` band across seeds; flipping Step 1 to repowered Banks A/B uprating (`dropS1 -> T080`) and Step 2 to `+240 MW` 2028 Alberta BESS entry (`dropS2 -> T120`) eliminated the squeeze completely and achieved `5/5` consecutive seeds `35/35 CORE PASS level 5` with `0/294` Cartesian flips.
