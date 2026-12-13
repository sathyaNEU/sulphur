# ag_task13: Bow Valley Hydrogen & Storage Corp. 2028 AESO Firm FFR Bid Tier Optimization (v2)

## Stump core

Proved in `ag_task13/generator/core.py` (seed `132028`, confirmed 5/5 consecutive seeds `132028-132032` at `35/35 CORE PASS level 5`, `0/252` internal Cartesian variant flips).

| Tier | Truth (CAD M) | Golden (CAD M) | Family spread | Drop S1 | Drop S2 | Drop S3 | Reflex / Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|---|---|
| T040 (40 MW) | 17.62 | 17.62 | 0.203 | 17.62 | 10.10 | 13.56 | 6.04 | 5.88 | forced |
| T060 (60 MW) | 26.07 | 26.09 | 0.304 | 26.09 | 14.81 | 23.15 | 11.87 | 11.64 | forced |
| T080 (80 MW) | 33.77 | 33.82 | 0.405 | 33.82 | 18.78 | 32.74 | 17.71 | 17.39 | forced |
| T100 (100 MW) | 36.97 | 37.07 | 0.506 | 37.07 | 18.28 | 42.33 | 23.54 | 23.15 | S2 |
| T120 (120 MW) | 33.76 | 35.22 | 0.608 | 35.86 | 12.67 | 51.28 | 29.37 | 28.90 | S3 |
| T140 (140 MW) | 11.82 | 18.00 | 2.870 | 42.23 | -8.31 | 37.04 | 34.97 | 34.59 | S1 |

`CORE PASS level 5 ag_task13`

Unobserved part: Bow Valley's true 2028 expected net annual AESO Firm Fast Frequency Response (FFR) contract value across six discrete MW bid blocks (`40, 60, 80, 100, 120, 140 MW`) under a non-additive Newsvendor shortfall-penalty and state-dependent curtailment valuation equation (`policy_dial_or_rule_optimization`), combining three unobserved physical and commercial quantities in distinct units: (1) true degraded fast-ramp capacity of legacy Banks A and B (MW) behind HMI-anchored commissioning checks; (2) true 2028 annual net AESO FFR clearing margin (CAD k/MW-yr) under wind/solar expansion across the 450 MW reserve-margin scarcity crossing; and (3) true high-pressure electrolyzer hydrogen-crossover purge trip intensity (trips/1,000 hr and MWh/yr) concealed inside generic DCS `FAST_TRIP_CURTAIL` logs.

Instruments: (1) `commissioning_ramp_tests_2025_2027.csv` (960 tests across 24 modules; raw workbench readings overstate facility headroom at 148.71 MW vs golden 126.17 MW, picking T140); (2) `aeso_ffr_clearing_hourly_2025_2027.csv` (26,280 hourly clearing rows; pooled historical mean reads 291.63 CAD k/MW-yr vs golden 479.56 CAD k/MW-yr, dropping S2 to T080); (3) `dcs_curtailment_trips_2025_2027.csv` (generic `FAST_TRIP_CURTAIL` alarm log, 578 staged rows) joined to `process_historian_pressure_2025_2027.csv` (26,280 hourly differential-pressure rows; pooled DCS rate reads 7,460 MWh/yr at T120 vs golden 28,764 MWh/yr, dropping S3 to T120).

Referee: Three distinct domain-native non-backtest structural diagnostics (no file observes the 2028 target or legacy Bank A/B PMU audit truth): (1) EIV forward-regression reliability on Bank C pilot (`k_hat = 0.370`, `b_rev = 0.834`) plus `-28.8` and `-34.3 sigma` legacy-vs-pilot prior shift invalidating zero-centered pilot shrinkage; (2) cross-quartile scale-invariance of the 450 MW crossing jump across baseline price quartiles Q1-Q4 (`0.41 CAD/MWh` additive spread vs `4.04x` multiplicative log-jump collapse); (3) Process Historian normal-pressure invariance below `1.80 bar` (`9.6` vs `8.8 trips/1,000 hr` across `< 1.20` and `1.20-1.80 bar`) against the `109.2 trips/1,000 hr` surge and `15.8 -> 59.2 min` bimodal purge duration jump at `>= 1.80 bar`. Composite structural violation: golden `0.0046` vs hurried `0.641`, rigorous `0.746`, one-fact `0.506` (`> 100x` separation).

Strongest standard route: Fits pilot-trained inverse OLS `pmu_audit_mw ~ verified` on unshifted Bank C (`151.27 MW`, shrinking legacy Bank A/B thermal degradation toward zero under prior shift, L143), fits market-wide `log(spread)` crossing OLS with Duan smearing (`287.73 CAD k/MW-yr`, compressing low-base High-Wind 2028 crossings, L142), and fits a SCADA-only Poisson/OLS model on `grid_thd_pct` and `ambient_temp_c` (`7,460 MWh/yr` at T120, missing differential pressure). Lands on `T140` (`CAD 34.59M` vs `T100` `23.15M`), scoring `10/100`.

Said out loud:
- S1: Commissioning workbench readings anchor toward pre-populated nominal ratings; invert Bank A and B degradation via structural forward anchoring slope rather than unshifted pilot inverse OLS. Dependent steps left: 4 (conform multi-unit commissioning extracts, estimate forward module-level EIV slope on Bank C pilot, verify legacy prior shift vs pilot, invert Bank A/B means and total C_eff).
- S2: Below 450 MW reserve margin, AESO FFR clearing spreads jump additively in CAD/MWh rather than proportionally in log-price space; project 2028 evening crossings on the additive scale. Dependent steps left: 4 (conform DST/re-pulled AESO clearing logs, test cross-quartile CAD vs log scale invariance across Q1-Q4, fit additive piecewise crossing model, integrate over the 8,760-hour 2028 wind/reserve outlook).
- S3: DCS `FAST_TRIP_CURTAIL` mixes state-invariant grid trips with high-pressure electrolyzer purge interlocks; isolate Process G below 1.80 bar and price excess Process P at or above 1.80 bar. Dependent steps left: 4 (conform DCS trip and Process Historian timestamp streams, isolate Process G rate/severity below 1.80 bar, recover excess Process P rate/severity at or above 1.80 bar, evaluate expected 2028 curtailment across the filed dispatch envelope).

Worth: S1 worth `24.2 CAD M` on T140 (`8.4x` family spread `2.87`); S2 worth `18.8 CAD M` on T100 (`37.2x` family spread `0.506`); S3 worth `16.1 CAD M` on T120 (`26.4x` family spread `0.608`). Every step band exceeds the `3%` floor (`+/-3.5%` to `+/-6.0%`).

Regimes: Second stump structure across three orthogonal axes (S1 `what` measurement anchoring on modules, S2 `unit` additive vs log scale on market hours, S3 `against` state-dependent rival process on pressure regimes).

Sharp:
- S1: (1) Pilot inverse OLS beats row-level inversion on unshifted pilot CV; (2) commits to structural forward EIV inversion across legacy prior shift; (3) pilot PMU audit sits on Bank C while degradation sits on Banks A/B; (4) attenuation bias varies sharply across unshifted vs degraded banks; (5) owns 3 graded MW figures in Step 1.
- S2: (1) Log-price crossing OLS is standard power-market practice and fits historical Low-Wind crossings smoothly; (2) commits to additive CAD/MWh scarcity scale; (3) 2028 wind/solar shift sits in `aeso_2028_wind_reserve_outlook.csv`; (4) log distortion varies 4x across Q1-Q4 price quartiles; (5) owns 3 graded CAD figures in Step 2.
- S3: (1) SCADA-only THD/temperature GLM fits generic `FAST_TRIP_CURTAIL` rows cleanly; (2) commits to two-process state-dependent decomposition; (3) differential pressure lives in the separate Process Historian archive; (4) high-pressure standby share rises nonlinearly from 2% (T040) to 64% (T140); (5) owns 3 graded trip/MWh figures in Step 3.

Earns: Golden `100`; any 1 hard step lost alone `60` (call flips to T140, T080, or T120); any 2 hard steps lost `35` (`<= 35`); any 1 stump fixed alone on reflex `35`; reflex `10`; rigorous `10`; calibrated `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Bow Valley Hydrogen & Storage Corp. (Strathmore corridor, Alberta, Canada, CAD), 180 MW grid-coupled green hydrogen electrolysis and LFP battery campus (24 power-conversion modules in 3 banks of 8 at 6.75 MW nominal FFR ramp each, 162.0 MW nominal total; Banks A/B legacy 2024 stacks, Bank C 2024-Q4 upgraded pilot modules). As-of date `2028-01-12`.

Frozen: Seed `132028`; all parameters in `ag_task13/generator/core.py` (`P_PEN_CAD_PER_MWH=5200`, `N_CALLS_HR=340`, `SIGMA_OP_MW=5.5`, `F_COINC=0.145`, `CROSSING_RM_MW=450`, `W_HIGH_P`, `K_ANCHOR_TRUE=0.34`, `TRUE_JUMP_CAD=68`, `TRUE_SLOPE_CAD=0.34`, `LAMBDA_G_TRUE=8.5`, `LAMBDA_P_TRUE=98.0`); optimal tier `T100` (`100 MW`, CAD `37.07M`); all graded figures and bands.

Files:
1. `schedule_bv_ffr_2028.pdf` (2-page commercial AESO 2028 FFR Bilateral Tariff & Operating Envelope Schedule via `officepdf.py` pinning the 6 discrete MW bid tiers, the exact non-additive valuation formula, penalty rate CAD 5,200/MWh, 340 annual call hours, 5.5 MW operational SD, 0.145 trip coincidence factor, 0.50 settlement share, `W_HIGH_P` operating envelope, 8,760-hr contract convention excl. Feb 29, and `DRY_RUN_ABORT` exclusion; zero method wording, zero file whitelist, zero second Charter PDF!).
2. `bow_valley_scada_historian_etl.py` (~1,600-line pure-stdlib production staging ETL pipeline reading ONLY the 4 raw messy historical extracts, stripping re-pulls/aborts, handling mixed Canadian/ISO timestamps in IANA `America/Edmonton` and kW/MW units, guarded by a 1-line realignment call whose naive removal exits 0 silently and induces 4 silent data-flow failures: excess duplicate poll-jitter hours, dropped post-rollover valid hours, cross-stream DCS-to-Historian UTC hour misalignment, and unscaled kW commissioning rows).
3. `commissioning_ramp_tests_2025_2027.csv` (messy extract of 960 valid tests + replays + kW/MW mixed units + `DRY_RUN_ABORT` rows).
4. `aeso_ffr_clearing_hourly_2025_2027.csv` (large messy spine, 26,280 valid hourly rows + ~2,266 DST/re-pull duplicates & aborts + mixed dates).
5. `dcs_curtailment_trips_2025_2027.csv` (messy DCS `FAST_TRIP_CURTAIL` event export, 578 valid rows + replays and mixed timestamps).
6. `process_historian_pressure_2025_2027.csv` (large messy second-grain Process Historian CSV, 26,280 valid hourly differential-pressure rows + ~1,964 sequence-wrapped re-pulls & aborts).
7. `aeso_2028_wind_reserve_outlook.csv` (clean 8,760-hour 2028 AESO wind-tranche and reserve-margin outlook table).
8. `plant_dispatch_envelope_2028.xlsx` (clean 2028 module nominal inventory + 6-tier high-pressure standby envelope via `postprocess.py`; zero `DRAFT_202X` rows, zero crosswalk!).
9. `ro_feedwater_conductivity_2027.csv` (unlabelled industrial distractor: reverse-osmosis feedwater conductivity daily logs).
10. `lh2_cryo_trailer_boiloff_2027.csv` (unlabelled industrial distractor: liquid-hydrogen trailer boil-off logs).
11. `strathmore_utility_water_tariff_2028.xlsx` (unlabelled distractor workbook via `postprocess.py`: municipal industrial water-intake schedule).

Never filed: Never write "anchoring", "prior shift", "errors-in-variables", "log-price bias", "additive vs multiplicative", "rival process", "purge interlock", "1.50 bar", "1.80 bar", or "450 MW" in any PDF, prompt, or ETL comment; never ship a data dictionary, crosswalk, second Charter PDF, or facilities/lease distractor; never include Drop-One, Cartesian Grid, `Archive_Cross_Checks`, or `Falsification` sheets in the golden workbook or `Combine`.

Goldens:
- `bow_valley_2028_ffr_bid.json` (clean commercial bid specification: optimal tier `T100`, 6-tier net valuation table, and Steps 1-3 estimates).
- `bow_valley_2028_ffr_sizing.xlsx` (domain-native linked workbook via `postprocess.py` with tabs `Bid_Recommendation`, `Ramp_Commissioning`, `Market_Clearing_Spread`, `Trip_Risk_Envelope`, `Contract_Valuation_Curve`, `Basis_Notes`; zero `Step1/2/3` or audit-harness tabs!).
- `bow_valley_2028_ffr_pipeline.py` (clean reproducible Python script invoking the staging ETL and reproducing every 2028 output directly from `target/`).

Free: Exact realistic plant bay tags, technician names strictly from `world.people`, realistic distractor time series, and neutral commercial PDF typography.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Effective continuous fast-ramp headroom (MW) | hard | S1 | Bank A 36.70 MW (35.42 to 37.99), Bank B 35.34 MW (34.10 to 36.57), Facility C_eff 126.17 MW (121.8 to 130.6) | 25 |
| Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD/MWh & CAD k/MW-yr) | hard | S2 | Low-Wind 157.0 CAD/MWh (151.5 to 162.4), Moderate-Wind 106.2 CAD/MWh (102.5 to 109.9), R_net 479.6 CAD k/MW-yr (462.8 to 496.3) | 25 |
| Independent step 3: State-dependent forced curtailment risk envelope (trips/1,000 hr & MWh/yr) | hard | S3 | Grid-harmonic rate 9.09 trips/1,000 hr (8.77 to 9.40), high-pressure purge rate 100.12 trips/1,000 hr (96.62 to 103.63), 120 MW standby exposure 28,764 MWh/yr (27,757 to 29,771) | 25 |

Pair test: Every step reads disjoint files and emits distinct physical/commercial units (MW, CAD k/MW-yr, trips/1,000 hr & MWh/yr); `core.py` verifies 0/9 figures move when another step's stump is dropped. Dropping S1 alone flips the bid dial from T100 to T140 (CAD 42.23M vs 37.07M); dropping S2 alone flips to T080 (CAD 18.78M vs 18.28M); dropping S3 alone flips to T120 (CAD 51.28M vs 42.33M).

Combine: Evaluates the non-additive AESO Schedule BV-FFR-2028 net valuation curve `V(K) = K * R_net / 1000 - P_pen * [N_calls * E[max(0, K - C_eff + eta)] + f_coinc * 8.760 * (lam_G * d_G + w_highP(K) * lam_P * d_P)]` across the six discrete tiers (`T040: 17.62M`, `T060: 26.09M`, `T080: 33.82M`, `T100: 37.07M`, `T120: 35.22M`, `T140: 18.00M`), peaking at `T100 (100 MW)` by `+CAD 1.85M` over `T120` and `+CAD 3.26M` over `T080`. Combine figures are ungraded.

Points shape: Recommendation 15, Step 1 25 (largest item 12.5), Step 2 25 (largest item 12.5), Step 3 25 (largest item 12.5), Instruction Following 10. One hard step lost earns 60; any two hard steps lost earn 35; reflex and rigorous routes earn 10.

## Alternative paths

Valid routes:
1. Row-level forward anchoring OLS on Bank C (`C_eff = 127.4 MW`, `T100 = 37.07M` vs `T120 = 35.35M`, commits `T100`).
2. Forward anchoring with free intercept / Deming EIV slope (`C_eff = 125.1 to 126.9 MW`, commits `T100`).
3. Per-tranche separate additive CAD/MWh crossing OLS (`R_net = 479.0 CAD k/MW-yr`, commits `T100`).
4. Huber-robust IRLS additive crossing fit or 10 MW non-parametric reserve-margin bin averages (`R_net = 474.5 to 479.6 CAD k/MW-yr`, commits `T100`).
5. Safe-pressure baseline tightened to `< 1.35` or `< 1.50 bar` or high-pressure cutoff shifted to `>= 1.75` or `>= 1.90 bar` (`lam_P = 97.6 to 100.1`, commits `T100`).
6. Two-component pressure-and-duration purge split (`> 32 min` at `>= 1.80 bar`, `E_trip_120 = 28,310 MWh/yr`, commits `T100`).

Wrong approaches:
1. Face-value HMI commissioning (`148.71 MW`), pooled historical AESO mean spread (`291.63 CAD k/MW-yr`), and pooled DCS trip rate (`7,460 MWh/yr` at T120): selects `T140` (`CAD 34.97M` vs `T100` `23.54M`). Ruled out by the `-28.8/-34.3 sigma` legacy anchoring shift on Bank A/B, the `+68 CAD/MWh` scarcity discontinuity below 450 MW, and the `12.0x` Process Historian trip-rate jump at `>= 1.80 bar`.
2. Pilot-trained inverse OLS for commissioning (`151.27 MW`), multiplicative `log(spread)` crossing OLS with Duan smearing (`287.73 CAD k/MW-yr`), and SCADA-only grid-THD/temperature trip regression (`7,460 MWh/yr`): selects `T140` (`CAD 34.59M` vs `T100` `23.15M`). Ruled out by Bank C pilot EIV reliability attenuation (`k_fwd * b_rev = 0.31`) under legacy prior shift, the `4.04x` Q1-to-Q4 log-jump collapse vs `0.41 CAD/MWh` additive stability, and the Process Historian normal-pressure invariance (`9.6` vs `8.8 / 1,000 hr`) against the `109.2 / 1,000 hr` purge surge.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2027 commissioning, AESO clearing, DCS trip, and Process Historian staging tables | assembly-reconciliation | Schedule BV-FFR-2028 record definitions | exact | method shortcut: naive removal of ETL guard drops post-rollover rows and leaks DST duplicates | - | Instruction following |
| R2 | Effective continuous fast-ramp headroom for Bank A, Bank B, and Facility C_eff (MW) | missingness-measurement | Schedule BV-FFR-2028 Section 2.1 continuous ramp capability definition | +/-3.5% (121.8 to 130.6 MW) | self-confirming check: pilot-trained inverse OLS passes unshifted pilot CV while shrinking legacy Bank A/B degradation toward zero | R1 | Independent step 1 result |
| R3 | Projected 2028 AESO wind-tranche clearing spreads and annual net margin R_net (CAD k/MW-yr) | modeling | Schedule BV-FFR-2028 Section 2.2 bilateral settlement conversion | +/-3.5% (462.8 to 496.3 CAD k/MW-yr) | method shortcut: pooled historical spread or multiplicative log-price OLS distorts 2028 low-base crossings | R1 | Independent step 2 result |
| R4 | Grid-harmonic trip rate, high-pressure purge trip rate, and 120 MW standby curtailment exposure | causal-reasoning | Schedule BV-FFR-2028 Section 2.3 forced curtailment risk definition | +/-3.5% (27,757 to 29,771 MWh/yr) | first story that fits: pooled DCS rate or SCADA-only THD GLM ignores Process Historian differential-pressure state | R1 | Independent step 3 result |
| R5 | Optimal 2028 AESO Firm FFR bid tier (T100, 100 MW) | synthesis | Schedule BV-FFR-2028 Section 3 Newsvendor net annual value maximization | exact tier (T100) | unfinished chain: combines distorted headroom, log-compressed spread, and pooled trip rates to over-commit to T140 | R2, R3, R4 | Final Recommendation |

Carry-forward: R2 (`S1_BankA_MW`, `S1_BankB_MW`, `S1_Ceff_MW`) belongs solely to Step 1 (`S1`); R3 (`S2_LowWind_CAD`, `S2_ModWind_CAD`, `S2_Rnet_kMWyr`) belongs solely to Step 2 (`S2`); R4 (`S3_LamG_per1k`, `S3_LamP_per1k`, `S3_Etrip120_MWh`) belongs solely to Step 3 (`S3`); R5 is the ungraded-formula Recommendation (`T100`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed staging tables | Missed | Right | Right |
| R2 Effective fast-ramp headroom (MW) | Missed | Missed | Right |
| R3 Projected 2028 clearing margin (CAD k/MW-yr) | Missed | Missed | Right |
| R4 State-dependent curtailment risk envelope | Missed | Missed | Right |
| R5 Optimal 2028 FFR bid tier (T100) | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Invert legacy Bank A/B commissioning anchoring via Bank C forward regression; rescues 1 of 5 results (Step 1 only; T100 still missed because S2+S3 lost lands on T120).
Pair estimate: 10.0 on the v6 rubric (reflex 10.0, rigorous 10.0, any two hard steps lost 35.0, all strictly under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Commissioning dry-run rows (`DRY_RUN_ABORT`) | Include all rows vs exclude aborted dry runs | Exclude `DRY_RUN_ABORT` | Schedule BV-FFR-2028 Section 1.2 (valid commissioning tests only) |
| SF2 | Step 1 Bank C calibration estimator | Forward module-level OLS vs row-level forward OLS vs Deming EIV vs inverse pilot OLS | Forward module-level OLS (`126.17 MW`) | Forward/Deming/row variants give `same call` (`T100`); inverse OLS ruled out by pilot EIV reliability `0.31` under `-28.8/-34.3 sigma` legacy shift |
| SF3 | Step 1 Bank C headroom basis | Direct Bank C PMU audit mean vs inverted Bank C workbench | Direct Bank C PMU audit mean (`54.13 MW`) | `same call` (`T100`, differs by `< 0.15 MW`) |
| SF4 | Step 2 450 MW scarcity crossing functional form | Additive CAD/MWh crossing vs multiplicative log-price crossing | Additive CAD/MWh crossing (`479.56 CAD k/MW-yr`) | Named data: cross-quartile scale-invariance (`0.41 CAD/MWh` spread vs `4.04x` log collapse across Q1-Q4) |
| SF5 | Step 2 additive specification variants | Pooled tranche-intercept OLS vs per-tranche OLS vs Huber IRLS vs 10 MW bins | Pooled tranche-intercept OLS | `same call` (`T100`, spread `< 5.1 CAD k/MW-yr`) |
| SF6 | Step 3 Process G normal-pressure cutoff | `< 1.80 bar` vs `< 1.50 bar` vs `< 1.35 bar` | `< 1.80 bar` (`9.09 / 1,000 hr`) | `same call` (`T100`, trip rate flat at `9.6` vs `8.8 / 1,000 hr` across `< 1.20` and `1.20-1.80 bar`) |
| SF7 | Step 3 Process P high-pressure cutoff | `>= 1.80 bar` vs `>= 1.75 bar` vs `>= 1.90 bar` vs duration-filtered `> 32 min` | `>= 1.80 bar` moment subtraction (`100.12 / 1,000 hr`) | `same call` (`T100`, all variants inside +/-3.5% band) |
| SF8 | Newsvendor shortfall penalty valuation | Closed-form normal integral (`sigma_op = 5.5 MW`) vs Monte Carlo replay | Closed-form Gaussian Newsvendor integral | Schedule BV-FFR-2028 Section 3.1 pins normal headroom uncertainty `sigma_op = 5.5 MW` (`same call` across 50k MC seeds) |
| SF9 | Bid tier optimization objective | Maximize expected net annual value `V(K)` across `{40..140}` MW vs zero-shortfall ceiling | Maximize expected net annual value `V(K)` (`T100 = CAD 37.07M`) | Schedule BV-FFR-2028 Section 3.2 explicitly pins maximizing expected net annual contract value |
| SF10 | ETL duplicate replay handling | Keep latest valid canonical sequence per observation vs keep first raw row | Latest valid canonical sequence via staging ETL | Schedule BV-FFR-2028 Section 1.2 (latest reconciled telemetry transmission) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Discrete bid tiers (`K`) | `40, 60, 80, 100, 120, 140 MW` | `schedule_bv_ffr_2028.pdf` Section 1.1 & `plant_dispatch_envelope_2028.xlsx` |
| Shortfall penalty rate (`P_pen`) | `CAD 5,200 / MWh` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Annual FFR dispatch call hours (`N_calls`) | `340 hr/yr` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Operational headroom delivery SD (`sigma_op`) | `5.5 MW` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Trip-to-FFR-call coincidence share (`f_coinc`) | `0.145` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Bilateral availability settlement factor | `0.50` (`4.38 k-eq-hr/yr`, 8,760-hr basis excl. Feb 29) | `schedule_bv_ffr_2028.pdf` Section 2.2 |
| 2028 tier high-pressure standby shares (`W_HIGH_P`) | `0.02, 0.05, 0.10, 0.27, 0.56, 0.64` | `plant_dispatch_envelope_2028.xlsx` sheet `Dispatch_Envelope_2028` |
| Module nominal FFR ramp rating | `6.75 MW` (24 modules, 162.0 MW) | `plant_dispatch_envelope_2028.xlsx` sheet `Module_Inventory` |
| Structural anchoring slope (`k_hat`) | `0.370` (`spread 0.340 to 0.378`) | Estimated from `commissioning_ramp_tests_2025_2027.csv` (Bank C pilot), 7-variant spread in Step 1 band |
| Additive scarcity jump & below-450 slope | `68 CAD/MWh`, `0.34 CAD/MWh/MW` | Estimated from `aeso_ffr_clearing_hourly_2025_2027.csv`, 6-variant spread in Step 2 band |
| Process G & Process P trip rates | `9.09`, `100.12 trips/1,000 hr` | Estimated from `dcs_curtailment_trips_2025_2027.csv` + `process_historian_pressure_2025_2027.csv`, 6-variant spread in Step 3 band |

Variant battery: 252 variants across every modelled transport (7 Step 1 x 6 Step 2 x 6 Step 3 defensible estimator forms), every variant filing one answer (`T100`, 0 flips). Internal sweep stays inside `core.py` and `checks.py`, never shipped in `submission.md` or deliverables.

## Tried and rejected

- Architecture v1 (2026-12-13, Nordfjord Kraftsamvirke BA, Western Norway): reached READY (`NO LEAK`, `DETERMINISTIC`), then retired before upload after the 2026-12-13 client structural-template audit banned 6-unit x 3 additive same-unit channels vs threshold + uniform closed-archive F1-F3 backtests + drop-one/Cartesian method-grid closeout (`surface.house_template` BLOCK 3/8); re-rooted completely to v2 single-facility non-additive policy dial optimization (`policy_dial_or_rule_optimization`, 0/8 tells).
- Initial v2 dial with `N_CALLS_HR=140` and `C_eff=115.6 MW` let `S1` fixed alone recover `T100` (`50/100`) and left `V_rig(T100) > V_reflex(T140)`; dialed `C_eff ~ 122.8 MW`, `N_CALLS_HR=340`, and realistic Alberta wind-tranche historical weights so all 8 lattice vertices, all 4 run routes, and all 3 over-corrections separate cleanly on 5/5 consecutive seeds (`35/35 CORE PASS level 5`).
