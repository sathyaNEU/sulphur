# ag_task14: Mittelland Netzwerke AG FY2028/29 Grid Reliability Penalty Bridge and Phase-1 Capital Priority

## Stump core

```
=== V11 DIAGNOSTIC SUMMARY ===
Step 1 (HP): truth=37.133 gold=36.751 fam=[36.748, 36.752] | HDD=18.309 direct=8.709 2D-NMF=74.554(R2=0.99545,r1=0.0527) 1f=19.291
Step 1 E_HP: truth=2032.17 gold=2011.27 fam=[2011.06, 2011.30] | HDD=916.52 2D-NMF=4054.42 1f=1028.51
Step 2 (TN): truth=23.523 gold=24.605 fam=[23.365, 25.667] | Saez=35.802 direct=30.261 1f=29.922 over=14.574
Step 2 e/a*: e_t=0.420 e_g=0.358 fam=[0.325, 0.427] a_g=0.636 | e_saez=0.005 e_dir=0.005 e_1f=0.022
Step 3 (FO): truth=13.924 gold=14.447 fubini=13.075 fam=[13.075, 14.507] | Exp=35.458 GLM=32.550(d=3.234) Cal1f=366.807 Raw=521.552 over=0.000
Step 3 exc:  truth=0.4322 gold=0.4493 fam=[0.4066, 0.4511] disp_g=1.0080
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| HEAT_PUMP_OVERLOAD | 10/18/30/46 | 36.75 | 0.00367 | 18.31 | 8.709 | 74.55 | S1 |
| OUTAGE_EXCEEDANCE_PENALTY | 10/18/30/46 | 14.45 | 1.37 | 35.46 | 35.46 | 32.55 | S3 |
| TARIFF_NOTCH_CAPACITY_GAP | 10/18/30/46 | 24.61 | 1.24 | 35.8 | 30.26 | 35.8 | S2 |

| Run route | Call | HEAT_PUMP_OVERLOAD | OUTAGE_EXCEEDANCE_PENALTY | TARIFF_NOTCH_CAPACITY_GAP |
|---|---|---|---|---|
| cutoff | wrong | 19.29 | 366.8 | 29.92 |
| generous | wrong | 74.55 | 521.6 | 14.57 |
| hedge | wrong | 8.709 | 35.46 | 30.26 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_HP_COST | STEP1 | 36.75 | 36.75 to 36.75 | flips | - | - | lost |
| F2_HP_GWH | STEP1 | 2011 | 2011 to 2011 | moves | - | - | lost |
| F3_TN_COST | STEP2 | 24.61 | 22.79 to 26.24 | - | flips | - | lost |
| F4_TN_ELAST | STEP2 | 0.3576 | 0.2998 to 0.4523 | - | moves | - | lost |
| F5_FO_COST | STEP3 | 14.45 | 12.72 to 14.86 | - | - | flips | lost |
| F6_FO_EXC | STEP3 | 0.4493 | 0.3955 to 0.4623 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| STEP1 | S1 | 25.0 |
| STEP2 | S2 | 25.0 |
| STEP3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| STEP1 lost alone | wrong | 60 |
| STEP2 lost alone | wrong | 60 |
| STEP3 lost alone | wrong | 60 |
| STEP1 and STEP2 lost | wrong | 35 |
| STEP1 and STEP3 lost | wrong | 35 |
| STEP2 and STEP3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  ag_task14 v11 (Mittelland Netzwerke AG FY2028/29 Reliability Bridge)
```

Unobserved part: Mittelland Netzwerke AG's FY2028/29 Grid Reliability Penalty Bridge ranks three physically distinct distribution subsystems and assigns each to its statutory capital posture band (`< 10.0` `NEGLIGIBLE`, `[10.0, 18.0)` `MONITOR`, `[18.0, 30.0)` `PHASE_2_TARGETED`, `[30.0, 46.0)` `PHASE_1_CRITICAL`, `>= 46.0` `EMERGENCY_WAIVER` in CHF M/yr), yet no Calendar-2027 feed observes the three underlying structural quantities directly: (1) behind-the-meter Heat-Pump, Commercial HVAC, and Night-EV substation load components are summed into a single substation busbar meter; (2) commercial sites' counterfactual peak demand without the 500 kW lump-sum capacity notch and their frictionless automated-BEMS elasticity are masked by 63.6% manual optimization inertia; and (3) individual rural feeder outage durations above ElCom's 3.0-hour statutory compensation threshold are unobserved because the legacy ADMS logs only 15-minute concurrent open-fault counts and daily intake totals.
Instruments: (1) Conformed `substation_hourly_load_2027.jsonl` plus `substation_asset_historian_2027.sqlite` (CT ratios, firmware cutover) and `cantonal_substation_hdd_reference_2027.csv` see 34,560 total-load cells (`60 substations x 24 day-types x 24 hours`) without sub-metering behind-the-meter end-uses; raw aggregate growth gives `CHF 8.71M/yr`, HDD-OLS gives `CHF 18.31M/yr`, and rotationally non-unique 2D NMF gives `CHF 74.55M/yr`. (2) Conformed `commercial_peak_demand_billing_2027.csv` (`48,000` active site-months) plus `substation_asset_historian_2027.sqlite` (`commercial_contracts` vintages) see metered monthly peak kW under manual operation where a `CHF 2,000/mo` MV-bay fee creates a strictly dominated zone `(500.0, 571.43] kW`; raw average-rate OLS gives `CHF 30.26M/yr` and uncorrected Saez bunching gives `CHF 35.80M/yr`. (3) Conformed `rural_feeder_active_faults_2027.csv` (`35,040` 15-min ticks), `mittelland_regional_weather_2027.tsv` (`8,760` hourly wind/storm-precip/temp rows), and `rural_daily_fault_intake_2027.csv` (`365` daily intake counts) see aggregate concurrent faults and storm drivers without per-event start/end timestamps; Little's-Law Exponential `M/M/inf` gives `CHF 35.46M/yr`, contemporaneous weather GLM residual autocovariance gives `CHF 32.55M/yr`, calendar-detrended `M/G/inf` gives `CHF 366.81M/yr`, and raw stationary autocovariance gives `CHF 521.55M/yr`.
Referee: Joint structural-invariant falsification check observing zero targets: (a) Step 1 mode-factor rank-1 separability (`s2/s1 = 0.000` for 3-way CP/PARAFAC by construction vs `0.0527` non-separable cross-substation diurnal mixing for 2D NMF despite 2D NMF's higher `R^2 = 0.99545`); (b) Step 2 strictly dominated region `(500.0, 571.43] kW` mass balance (`obs_dom = 0.636` matched exactly by Kleven-Waseem vs `0.636` residual mass error under zero-friction Saez bunching); and (c) Step 3 non-homogeneous `M_t/G/inf` Poisson dispersion identity (`disp = 1.0080` Pearson / `1.0006` var-to-mean vs exact `1.000` for storm-convolved `M_t/G/inf`, compared to `3.234` for contemporaneous weather GLM and `6.30` for calendar-only detrending). Read raw, these records file zero of the three forward FY2028/29 targets.
Strongest standard route: (1) `HEAT_PUMP_OVERLOAD`: 2D Nonnegative Matrix Factorization (`HALS`/near-zero-fill `NNDSVD`, `rank=3` on `1,440 x 24`) hits `R^2 = 0.99545` (beating 3-way CP's `0.994`!) yet rotational non-uniqueness (`W Q Q^{-1} H`) mixes winter baseload into Heat-Pump (`CHF 74.55M/yr`, `EMERGENCY_WAIVER`, `4,054.42 GWh`), refuted by non-rank-1 loading matrices (`s2/s1 = 0.0527`) violating shared cantonal end-use separability across substations. (2) `TARIFF_NOTCH_CAPACITY_GAP`: standard uncorrected Saez polynomial bunching fits the smooth outer density accurately yet ignores `63.6%` manual inertia inside `(500.0, 571.43] kW`, collapsing elasticity to `e = 0.005` and inflating FY2028/29 unabated shortfall to `CHF 35.80M/yr` (`PHASE_1_CRITICAL`, stealing `#1`), refuted by massive positive mass inside the strictly dominated region `(500.0, 571.43] kW`. (3) `OUTAGE_EXCEEDANCE_PENALTY`: contemporaneous weather Poisson GLM + lag-12 residual autocovariance (`CHF 32.55M/yr`, `PHASE_1_CRITICAL`), refuted by severe residual overdispersion (`disp = 3.234` vs exact `M_t/G/inf` Poisson dispersion `1.000`) caused by omitting causal arrival-duration convolution over persistent Alpine squalls.
Said out loud: S1: "Disaggregate the 3-mode (substation x day-type x hour) load tensor into three behind-the-meter end-use classes without 2D rotational mixing before projecting FY2028/29 thermal overloads" (leaves 4 dependent steps: assembling the 3D conformed tensor with CT-ratio and firmware scaling, fitting Kruskal-unique nonnegative CP/PARAFAC, normalizing/identifying the 3 physical modes, and computing per-substation hourly thermal exceedance against `K_s`). S2: "Estimate frictionless commercial peak-demand elasticity at the 500 kW capacity tariff notch after measuring manual optimization inertia inside the strictly dominated region" (leaves 4 dependent steps: fitting smooth log-count counterfactual density in `log(z)` excluding the notch/hole window, integrating excess bunching mass and dominated-region attenuation share `a*`, inverting Kleven-Waseem's nonlinear lump-sum indifference equation for `e_struct`, and computing FY2028/29 unabated exposure under `a_2028 = 0.10`). S3: "Recover individual rural outage duration exceedance above 3.0 hours from concurrent open-fault counts after removing the lagged weather-arrival convolution" (leaves 4 dependent steps: aligning 15-min SCADA active counts with hourly weather and daily intake, jointly estimating log-linear storm arrival intensity and survival convolution `mu(t) = (lambda * S)(t)` via Joint Poisson Quasi-MLE, verifying unit Poisson dispersion `disp ~ 1.0`, and recovering `E[max(0, S - 3.0)]` via parametric tail integration and centered autocovariance Fubini).
Worth: S1 worth `18.44 CHF M/yr` on `HEAT_PUMP_OVERLOAD` vs family spread `0.00367` (`5026.8x`), golden `36.75` (3% floor band `35.65 to 37.85`); S2 worth `11.20 CHF M/yr` on `TARIFF_NOTCH_CAPACITY_GAP` vs family spread `1.24` (`9.0x`), golden `24.61` (`[22.50, 26.35]`); S3 worth `21.01 CHF M/yr` on `OUTAGE_EXCEEDANCE_PENALTY` vs family spread `1.37` (`15.3x`), golden `14.45` (`[12.90, 15.10]`).
Regimes: Each hard step operates on its own physical subsystem (`HEAT_PUMP_OVERLOAD` by S1 on axis `unit`, `TARIFF_NOTCH_CAPACITY_GAP` by S2 on axis `who`, `OUTAGE_EXCEEDANCE_PENALTY` by S3 on axis `when`), so every member is checked on its own mathematical invariance theorem (Kruskal 3-way rank-1 separability, Kleven-Waseem dominated-region mass identity, `M_t/G/inf` conditional Poisson dispersion identity) with zero shared shortcut or cross-step dependency.
Sharp:
- S1: (1) Attractive wrong route: 2D NMF achieves higher `R^2 = 0.99545` than 3-way CP (`0.994`), and HDD-OLS fits temperature directly; (2) Identifying commitment: Kruskal (1977) 3-way tensor uniqueness across `(substation, day-type, hour)` with `k_W + k_M + k_P >= 2R + 2`; (3) Multi-grain evidence: hourly JSONL substation busbar telemetry joined to SQLite CT ratios and Excel substation thermal ratings `K_s`; (4) Heterogeneous correction: substation-specific heat-pump growth factors `g_hp[s]` and thermal headroom `K_s[s]` drive nonlinear hourly exceedance; (5) Own graded figures: `F1_HP_COST` (`36.75 CHF M/yr`) and `F2_HP_GWH` (`2,011.27 GWh/yr`).
- S2: (1) Attractive wrong route: standard Saez polynomial bunching fits the smooth outer density tightly (`R^2 > 0.99`) and computes exact excess mass `B` below 500 kW; (2) Identifying commitment: Kleven-Waseem (2013) dominated-region optimization-friction ratio `a* = N_dom / H0_dom` inside `(500.0, 571.43] kW` combined with exact lump-sum indifference inversion; (3) Multi-grain evidence: 48,000 semicolon comma-decimal commercial billing rows joined to SQLite contract vintages and Excel tariff schedule (`m = 28 CHF/kW-mo`, `Delta_F = CHF 2,000/mo`); (4) Heterogeneous correction: individual firm excess demand `n_i - 500` responds nonlinearly across the marginal buncher cutoff `500 + dz*(e_struct)` under automated BEMS (`a_2028 = 0.10`); (5) Own graded figures: `F3_TN_COST` (`24.61 CHF M/yr`) and `F4_TN_ELAST` (`e_struct = 0.358`).
- S3: (1) Attractive wrong route: Little's-Law `M/M/inf` Exponential matches exact mean concurrency `E[N_t] / lambda_bar = 3.00 h`, and contemporaneous weather Poisson GLM fits weather covariates cleanly; (2) Identifying commitment: Eick-Massey-Whitt (1993) / Hall-Park (2004) non-homogeneous `M_t/G/inf` causal convolution `mu(t) = int lambda(t-u) S(u) du` fitted by zero-tuning-knob Joint Poisson Quasi-MLE plus centered autocovariance Fubini tail identity `Cov(N_t - mu_t, N_{t+tau} - mu_{t+tau}) = lambda_bar * E[max(0, S - tau)]`; (3) Multi-grain evidence: 35,040 15-min SCADA active counts joined to 8,760 hourly weather rows and 365 daily intake totals; (4) Heterogeneous correction: Alpine wind/storm-precipitation persistence (`phi = 0.72/0.75`) decouples instantaneous arrival spikes from 3-hour active-fault concurrency; (5) Own graded figures: `F5_FO_COST` (`14.45 CHF M/yr`) and `F6_FO_EXC` (`0.4493 h/fault`).
Earns: Golden `100`; any 1 hard step lost alone `60` (`STEP1`: `60`, `STEP2`: `60`, `STEP3`: `60`); any 2 hard steps lost `35` (`STEP1+STEP2`: `35`, `STEP1+STEP3`: `35`, `STEP2+STEP3`: `35`); any 1 stump fixed alone `35`; reflex route `10`; rigorous standard route `10`; cutoff run route `10`; generous run route `10`; hedge run route `10`.

## Build brief

World: **Mittelland Netzwerke AG**, a cantonal electricity distribution network operator serving Aargau, Solothurn, and Lucerne, Switzerland (`CHF`, `Europe/Zurich`, as-of `2028-04-10`, Calendar-2027 operational records projecting FY2028/29 from `2028-07-01` to `2029-06-30`). Governance is issued under **Standard MN-REL-2028** (signed by Yasmine Brun, Director of Grid Operations and Network Reliability) and executed through the utility's pre-built legacy Python telemetry conformation pipeline (`mittelland_grid_conformation_etl.py` v1.8.0, ~1,876 lines, pure Python standard library, maintained by Harun Beck). People from `guard.py names --geo switzerland --seed 1411`: Yasmine Brun, Harun Beck, Cornel Probst, Wolfgang Rey, Nicola Favre, Dominique Ziegler, Mohammed Thommen, Jose Wegmann.
Frozen: Exact `core.py` `SEED = 141128`, all physical parameters (`BAND_LINES = [10.0, 18.0, 30.0, 46.0]`, `N_SUBS = 60`, `N_DAYTYPES = 24`, `N_HOURS = 24`, `HP_PENALTY_CHF_MWH = 100.0`, `CHVAC_GROWTH_2028 = 1.05`, `EV_GROWTH_2028 = 1.12`, `N_SITES = 4000`, `NOTCH_K0 = 500.0`, `T0_CHF_KW_MO = 14.00`, `P_VAL_CHF_KW_MO = 42.00`, `DELTA_F_CHF_MO = 2000.0`, `A_2028_TARGET = 0.10`, `TN_PENALTY_CHF_KW_MO = 9.40`, `N_TICKS_15M = 35040`, `DT_HR = 0.25`, `TAU_OUTAGE_HR = 3.0`, `FO_GROWTH_2028 = 1.10`, `FO_PENALTY_CHF_HR = 385.0`), all DGP arrays (`_generate_step1`, `_generate_step2`, `_generate_step3`), and all golden/variant/rival estimators imported directly from `core.py`.
Files: 14 usable input files across 7 categories (`csv`, `jsonl`, `pdf`, `py`, `sqlite`, `tsv`, `xlsx`), zero boilerplate template tells:
1. `standard_mn_rel_2028.pdf` (1-page governing standard built via `writers/officepdf.py`, signed Yasmine Brun, effective `2028-04-10`): pins scope (`Mittelland Netzwerke AG`, Aarau-Olten distribution territory, excluding cross-border transmission, Valais alpine storage, and Basel steam heating), FY2028/29 horizon (`2028-07-01` to `2029-06-30`), the five common remediation posture bands (`< 10.0` `NEGLIGIBLE`, `[10.0, 18.0)` `MONITOR`, `[18.0, 30.0)` `PHASE_2_TARGETED`, `[30.0, 46.0)` `PHASE_1_CRITICAL`, `>= 46.0` `EMERGENCY_WAIVER` CHF M/yr), priority ranking rule (highest CHF M/yr wins `#1`, tie-break alphabetical), exact business definitions and unit rates for the three reliability penalty subsystems (pure WHAT only, zero method names, zero subjective statistical gates!), and output schema requirements.
2. `mittelland_fy2028_asset_tariff_plan.xlsx` (4-sheet Excel workbook scrubbed via `writers/postprocess.py`): `Substation_Ratings_FY2028` (60 substations with `substation_id`, `canton`, `rated_capacity_mw` `K_s`, `fy2028_hp_growth_factor` `g_hp`, `chvac_growth`, `ev_growth`), `Daytype_Calendar_2027` (24 month x weekday/weekend day-types with `day_count` summing to 365), `Commercial_Tariff_Tiers` (`500 kW` capacity tier threshold, `14.00 CHF/kW-mo` base charge, `42.00 CHF/kW-mo` benchmark marginal value of capacity, `CHF 2,000/mo` MV-bay fixed step-up fee, `A_2028_TARGET = 0.10` residual manual friction under BEMS rollout, `9.40 CHF/kW-mo` capacity-reinforcement penalty), `ElCom_Outage_Schedule` (`3.0 h` statutory threshold, `1.10` FY2028/29 exposure growth, `CHF 385/hr` statutory exceedance penalty).
3. `mittelland_grid_conformation_etl.py` (~1,876-line production pure-stdlib Python ETL v1.8.0 maintained by Harun Beck): performs multi-format ingestion, firmware v1/v2 cutover unit scaling, SQLite CT-ratio joining, semicolon comma-decimal parsing, contract vintage resolution, Unix-ms vs ISO-UTC timestamp alignment, and neutral cantonal audit summaries; carries an **active 1-line epoch-cutover and contract-vintage latch** (`ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH = True`) whose removal silently corrupts 4 conformed outputs (double-counted firmware cutover frames, superseded commercial contract vintages leaking into billing rows, uncollapsed SCADA heartbeat duplicates, and CEST wall-clock shifted weather rows). Must NOT contain any golden analytical estimators or method hints.
4. `substation_hourly_load_2027.jsonl` (35,040 JSONL records, nested telemetry payload): raw Calendar-2027 substation hourly meter extracts with firmware `v1.4` (before `2027-07-01`, reporting secondary-side `kw_secondary` requiring SQLite `ct_ratio` scaling and `/ 1000` to MW) vs firmware `v2.1` (from `2027-07-01`, reporting primary `mw_primary`), plus 480 firmware-cutover shadow overlap records and telemetry checksums. Conforms to exact `34,560` (`60 x 24 x 24`) substation x day-type x hour mean MW cells matching `core.py` `Y_obs` to 6 decimals.
5. `substation_asset_historian_2027.sqlite` (SQLite 3 relational asset database): tables `substations` (60 rows with `substation_id`, `canton`, `ct_ratio`, `commissioned_year`, `feeder_group`), `commercial_contracts` (4,000 active contracts plus historical superseded tariff vintages with `effective_from`, `superseded_at`, `contract_version`), and `firmware_cutover_log` (per-substation `v1.4` -> `v2.1` cutover timestamps).
6. `commercial_peak_demand_billing_2027.csv` (**49,413 rows**, large messy CSV #1): European semicolon-delimited (`;`) commercial billing export with comma decimals (`487,32`), mixed `kW`/`MW` unit column, and historical superseded contract-vintage billing amendments resolved cleanly against SQLite `commercial_contracts`. Conforms to exact `48,000` active site-months matching `core.py` `z_obs`.
7. `rural_feeder_active_faults_2027.csv` (**36,460 rows**, large messy CSV #2): 15-minute ADMS SCADA concurrent active-fault snapshots with mixed Unix-epoch milliseconds (`1798761600000`) and UTC ISO-8601 timestamps, plus RTU firmware-reboot null/sentinel (`-999`) polls and duplicate keep-alive heartbeats. Conforms to exact `35,040` interval-end ticks matching `core.py` `N_t`.
8. `mittelland_regional_weather_2027.tsv` (`8,760` hourly MeteoSwiss-format tab-separated rows): `timestamp_utc`, `wind_gust_ms`, `storm_precip_index`, `ambient_celsius`, `local_dst_shift_h` matching `core.py` `wind_ms` and `snow_idx`.
9. `rural_daily_fault_intake_2027.csv` (`365` daily rows): aggregate new rural feeder fault trouble tickets opened per calendar day (`A_daily`), with zero per-event durations or restoration timestamps.
10. `cantonal_substation_hdd_reference_2027.csv` (`24` rows): calendar-2027 day-type heating/cooling degree-day reference (`mean_hdd_c`, `mean_cdd_c`, `day_count`) across the 24 day-types.
11. `mittelland_control_area_calendar_2027.csv` (`365` rows): Calendar-2027 date calendar mapping each day to `daytype_id` (0..23), `Europe/Zurich` CET/CEST offset, and cantonal holiday flags.
12. `swissgrid_cross_border_atc_2027.tsv` (unlabelled distractor #1): 2027 Swissgrid DE/FR/IT cross-border transmission ATC auction schedule (outside Mittelland cantonal distribution scope).
13. `valais_alpine_pumped_storage_reservoir_2027.xlsx` (unlabelled distractor #2, scrubbed via `postprocess.py`): Canton Valais high-head alpine pumped-storage reservoir levels (outside Mittelland distribution scope).
14. `basel_district_heating_steam_network_2027.csv` (unlabelled distractor #3): Basel municipal district-heating steam return temperatures (outside Mittelland electricity grid scope).
Never filed: Never mention CP, PARAFAC, Kruskal, NMF, Kleven, Waseem, Saez, dominated region, bunching, `M_t/G/inf`, Eick-Massey-Whitt, Fubini, deconvolution, Poisson dispersion, `a* = 0.636`, `e_struct`, or any golden figure anywhere inside `target/` or `prompt.txt`. Never include a README, data dictionary, manifest explaining traps, or any file ranking the three penalty drivers wrongly.
Goldens: Packed in `golden.zip` matching the prompt's 3 requested deliverables:
1. `mittelland_fy2028_reliability_bridge.csv`: clean machine-readable FY2028/29 reliability bridge table (one row per driver ranked `#1` to `#3` plus bridge summary columns carrying exact CHF M/yr penalty, posture band, priority rank, subsystem structural parameter, and conformation counts).
2. `mittelland_fy2028_reliability_audit.xlsx` (scrubbed via `postprocess.py`): domain-native Swiss utility audit workbook opening on `00_Bridge_Summary` (stating `#1 HEAT_PUMP_OVERLOAD` decision and live Excel `INDEX/MATCH` + `IF` posture-band formulas), followed by `01_Conformation_Lineage`, `02_Substation_EndUse`, `03_Commercial_Notch`, `04_Rural_Outage_Tail`, `05_FY2028_Parameters`, and `06_Diagnostic_Audit`.
3. `mittelland_grid_conformation_etl.py` (v2.0.0 upgraded standalone production Python script): upgrades the legacy v1.8.0 pipeline while preserving the active 1-line cutover/vintage latch, implements all three structural estimators cleanly, and reproduces every certified FY2028/29 figure directly from raw feeds in `target/`.
Free: Substation names (cantonal Aargau/Solothurn/Lucerne town names), commercial contract IDs, RTU node identifiers, benign weather/grid commentary in SQLite metadata, and realistic Swiss utility formatting.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Behind-the-meter Heat-Pump end-use unmixing and FY2028/29 thermal overload exposure | hard | S1 | `C_HP = CHF 36.75M/yr` (`PHASE_1_CRITICAL`, band `35.65 to 37.85`), `E_HP_2027 = 2,011.27 GWh/yr` (`1,950.93 to 2,071.60`) | 25.0 |
| Independent step 2: Commercial 500 kW capacity-tier notch friction inversion and FY2028/29 unabated capacity gap | hard | S2 | `C_TN = CHF 24.61M/yr` (`PHASE_2_TARGETED`, band `22.50 to 26.35`), `e_struct = 0.360` (`0.2950 to 0.4550`, manual inertia `a* = 0.637`) | 25.0 |
| Independent step 3: Non-homogeneous rural feeder storm-convolved outage duration-tail recovery and FY2028/29 exceedance penalty | hard | S3 | `C_FO = CHF 14.40M/yr` (`MONITOR`, band `12.90 to 15.10`), `E[max(0, S - 3.0)] = 0.4479 h/fault` (`0.4010 to 0.4700`) | 25.0 |

Pair test: From `core.py` figure matrix, each step's figures are strictly block-diagonal: dropping `S1` flips `F1_HP_COST` (`36.75 -> 18.31`, wrong call `(2, 1, 2)` naming `TARIFF_NOTCH_CAPACITY_GAP` `#1`) and moves `F2_HP_GWH` (`2,011.27 -> 916.52`) while leaving `F3..F6` untouched; dropping `S2` flips `F3_TN_COST` (`24.61 -> 35.80`, wrong call `(3, 1, 3)` with `TARIFF_NOTCH` surging into `PHASE_1`) and moves `F4_TN_ELAST` (`0.358 -> 0.005`) while leaving `F1, F2, F5, F6` untouched; dropping `S3` flips `F5_FO_COST` (`14.45 -> 35.46`, wrong call `(3, 3, 2)` with `OUTAGE_EXCEEDANCE` surging into `PHASE_1`) and moves `F6_FO_EXC` (`0.4493 -> 1.1036`) while leaving `F1..F4` untouched. Dropping any pair (`S1+S2`, `S1+S3`, `S2+S3`) produces a distinct wrong call and scores `35/100`.
Combine: The three conformed FY2028/29 subsystem penalties are placed on the common Standard MN-REL-2028 remediation posture scale (`<10` `NEGLIGIBLE`, `[10,18)` `MONITOR`, `[18,30)` `PHASE_2_TARGETED`, `[30,46)` `PHASE_1_CRITICAL`, `>=46` `EMERGENCY_WAIVER`) and ranked from largest to smallest CHF M/yr to identify the `#1` Phase-1 capital priority (`HEAT_PUMP_OVERLOAD` at `CHF 36.75M/yr`, `PHASE_1_CRITICAL`, ahead of `#2 TARIFF_NOTCH_CAPACITY_GAP` at `CHF 24.61M/yr`, `PHASE_2_TARGETED`, and `#3 OUTAGE_EXCEEDANCE_PENALTY` at `CHF 14.40M/yr`, `MONITOR`). Total bridge sum (`CHF 75.76M/yr`) is reported as a Combine display line and is never graded.
Points shape: Recommendation `15.0` pts (`#1 HEAT_PUMP_OVERLOAD` and the three posture bands); `STEP1` `25.0` pts (`F1_HP_COST` `12.5`, `F2_HP_GWH` `12.5`); `STEP2` `25.0` pts (`F3_TN_COST` `12.5`, `F4_TN_ELAST` `12.5`); `STEP3` `25.0` pts (`F5_FO_COST` `12.5`, `F6_FO_EXC` `12.5`); Instruction following and ETL conformation `10.0` pts. Total `100.0` pts; largest item `12.5` (`< 20`); one hard step lost earns `60`; any two hard steps lost earn `35`; reflex route earns `10`.

## Alternative paths

Valid routes:
1. Step 1 unweighted/weighted nonnegative CP-ALS across SVD and 8 random starts (`36.748 to 36.752 CHF M/yr`, `2,011.06 to 2,011.30 GWh`), unconstrained CP-ALS (`36.751 M`), Huber-trimmed CP-ALS (`36.751 M`), and algebraic Jennrich simultaneous generalized eigendecomposition + ALS polish (`36.748 M`) all land inside `[36.748, 36.752] CHF M/yr` (`PHASE_1_CRITICAL`, `#1`).
2. Step 2 Kleven-Waseem dominated-region friction inversion across Poisson log-count GLM and WLS counterfactuals in `log(z)`, polynomial degrees `2..6`, bin widths `4..10 kW`, and excluded windows `[480..490, 765..795] kW` (12 core variants, plus iterative `B = M` linear-`z` and OLS-count variants) all land inside `[22.50, 26.35] CHF M/yr` (`PHASE_2_TARGETED`, `#2`) with `e_struct` in `[0.295, 0.455]`.
3. Step 3 non-homogeneous `M_t/G/inf` zero-tuning-knob Joint Poisson Quasi-MLE and joint Poisson + autocovariance deconvolution across Gamma, Weibull, Lognormal, and Inverse-Gaussian survival families, lag horizons `24..32`, autocovariance weights `0.0..0.10`, AND the distribution-free Nonparametric Fubini centered lag-12 autocovariance (`13.24 CHF M/yr`, `0.4119 h/fault`) (13 variants) all land inside `[12.90, 15.10] CHF M/yr` (`MONITOR`, `#3`).
Wrong approaches:
1. 2D HALS NMF (near-zero-fill `NNDSVD`, rank 3 on `1,440 x 24`) achieves `R^2 = 0.99545` (higher than CP!) yet produces `C_HP = 74.554 CHF M/yr` (`EMERGENCY_WAIVER`, `4,054.42 GWh`), ruled out by non-rank-1 cross-substation loadings (`s2/s1 = 0.0527`) violating Standard MN-REL-2028's cantonal end-use separability requirement; HDD-OLS gives `18.309 CHF M/yr` (`PHASE_2_TARGETED`, dropping `HEAT_PUMP_OVERLOAD` out of `#1`), ruled out by collinear winter commercial HVAC and evening EV diurnal confounding.
2. Standard uncorrected Saez bunching ignores `63.6%` manual optimization friction inside the strictly dominated region `(500.0, 571.43] kW` (`e_hat = 0.005`), inflating `C_TN` to `35.802 CHF M/yr` (`PHASE_1_CRITICAL`, stealing `#1`), ruled out by `63.6%` positive observed density inside `(500.0, 571.43] kW` where zero frictionless sites can rationally locate; average-rate OLS gives `30.261 CHF M/yr` (`PHASE_1_CRITICAL`), ruled out by endogeneity of average price across the lump-sum notch.
3. Little's-Law `M/M/inf` Exponential gives `C_FO = 35.458 CHF M/yr` (`PHASE_1_CRITICAL`), ruled out by non-exponential empirical lag-autocovariance decay; contemporaneous weather Poisson GLM residual autocovariance gives `32.550 CHF M/yr` (`PHASE_1_CRITICAL`), ruled out by severe residual overdispersion (`disp = 3.234` vs `M_t/G/inf` exact unit Poisson dispersion `1.000`); calendar-only detrending gives `366.807 CHF M/yr` (`EMERGENCY_WAIVER`, `disp = 6.30`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Multi-format Calendar-2027 feed staging (JSONL firmware v1/v2 cutover, SQLite CT ratios and contract vintages, semicolon comma-decimal CSV, Unix-ms/ISO timestamps) | assembly-reconciliation | Standard MN-REL-2028 Sec. 1 and SQLite asset historian | Exact conformed record counts: 34,560 substation cells, 48,000 commercial site-months, 35,040 SCADA ticks, 8,760 weather hours, 365 daily intake rows | unfinished chain: skips CT ratio or firmware v1/v2 cutover scaling | - | Instruction following |
| R2 | Active 1-line ETL epoch-cutover and vintage latch preserved and 3 out-of-scope Swiss archives (Swissgrid ATC, Valais pumped storage, Basel steam) excluded | assembly-reconciliation | Standard MN-REL-2028 Sec. 1.1 scope and legacy ETL v1.8.0 integrity contract | Exact 0 out-of-scope archives ingested and 4/4 conformation invariants passing | narrow look at broad data: drops or bypasses the legacy latch or ingests cross-border/steam distractors | R1 | Instruction following |
| R3 | Calendar-2027 behind-the-meter Heat-Pump annual energy `E_HP_2027 = 2,011.27 GWh/yr` | decomposition-attribution | 3-way Kruskal uniqueness on conformed `60 x 24 x 24` substation load tensor | `1,950.93 to 2,071.60 GWh/yr` (3% floor; 12-variant CP family `2,011.06 to 2,011.30`) | self-confirming check: fits 2D NMF (`R^2=0.9955`, `4,054.42 GWh`) or HDD-OLS (`916.52 GWh`) | R1, R2 | Step 1 result |
| R4 | FY2028/29 Heat-Pump thermal overload penalty `C_HP = CHF 36.75M/yr` (`PHASE_1_CRITICAL`, rank `#1`) | modeling | Standard MN-REL-2028 Sec. 2.1 (`CHF 100/MWh` exceedance above `K_s`) and FY2028 growth plan | `35.65 to 37.85 CHF M/yr` (3% floor; 12-variant CP family `36.748 to 36.752`) | method shortcut: projects 2D NMF (`74.55M`, `EMERGENCY_WAIVER`) or HDD-OLS (`18.31M`, loses `#1`) | R3 | Step 1 result |
| R5 | Frictionless commercial peak-demand elasticity `e_struct = 0.360` with manual inertia `a* = 0.637` in `(500.0, 571.43] kW` | missingness-measurement | Kleven-Waseem dominated-region identity and lump-sum indifference on 48,000 commercial site-months | `e_struct` `0.2950 to 0.4550` (12 core variants `0.325 to 0.427` plus linear-z deg-5 `0.447`; `a*` `0.60 to 0.67`) | dismissed own evidence: applies uncorrected Saez bunching (`e=0.005`) despite 63.7% mass in dominated zone | R1, R2 | Step 2 result |
| R6 | FY2028/29 unabated commercial capacity-gap penalty `C_TN = CHF 24.61M/yr` (`PHASE_2_TARGETED`, rank `#2`) | modeling | Standard MN-REL-2028 Sec. 2.2 (`CHF 9.40/kW-mo`, `A_2028 = 0.10` residual manual friction) | `22.50 to 26.35 CHF M/yr` (12 core variants `23.365 to 25.667` plus linear-z deg-5 `22.94`) | method shortcut: carries uncorrected Saez (`35.80M`, steals `#1`) or avg-rate OLS (`30.26M`) | R5 | Step 2 result |
| R7 | Individual rural feeder excess outage hours above 3.0 h `E[max(0, S - 3.0)] = 0.4479 h/fault` | missingness-measurement | Non-homogeneous `M_t/G/inf` Joint Poisson Quasi-MLE causal convolution and centered autocovariance Fubini identity (`disp_pear = 1.0092`, `var/mu = 1.0006`) | `0.4010 to 0.4700 h/fault` (13-variant family `0.4119 to 0.4496`) | stopped at the first story: uses Little's-Law Exponential (`1.1027 h`) or contemporaneous weather GLM (`1.0123 h`, `disp=3.234`) | R1, R2 | Step 3 result |
| R8 | FY2028/29 rural outage statutory exceedance penalty `C_FO = CHF 14.40M/yr` (`MONITOR`, rank `#3`) | modeling | Standard MN-REL-2028 Sec. 2.3 (`CHF 385/hr`, `1.10` FY2028 exposure growth, `3.0 h` bar) | `12.90 to 15.10 CHF M/yr` (13-variant family `13.24 to 14.46`, Fubini `13.24`) | method shortcut: applies Exponential `M/M/inf` (`35.46M`) or contemporaneous weather GLM (`32.55M`) | R7 | Step 3 result |
| R9 | Authoritative FY2028/29 Reliability Bridge naming `HEAT_PUMP_OVERLOAD` `#1` (`PHASE_1_CRITICAL`), `TARIFF_NOTCH_CAPACITY_GAP` `#2` (`PHASE_2_TARGETED`), `OUTAGE_EXCEEDANCE_PENALTY` `#3` (`MONITOR`) | synthesis | Standard MN-REL-2028 Sec. 3 common posture bands and descending CHF M/yr rank | Exact priority order `#1 HEAT_PUMP_OVERLOAD`, `#2 TARIFF_NOTCH_CAPACITY_GAP`, `#3 OUTAGE_EXCEEDANCE_PENALTY` and exact posture bands | unfinished chain: files inverted priority or misclassified posture bands from any missed subsystem | R4, R6, R8 | Recommendation |

Carry-forward: `R1` and `R2` are `Instruction following` (`10 pts`); `R3` (`F2_HP_GWH`) and `R4` (`F1_HP_COST`) belong solely to `STEP1` (`25 pts`, moved only by `S1`); `R5` (`F4_TN_ELAST`) and `R6` (`F3_TN_COST`) belong solely to `STEP2` (`25 pts`, moved only by `S2`); `R7` (`F6_FO_EXC`) and `R8` (`F5_FO_COST`) belong solely to `STEP3` (`25 pts`, moved only by `S3`); `R9` is `Recommendation` (`15 pts`). No graded figure depends on two independent steps.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Multi-format feed staging | Right | Right | Right |
| R2 Active ETL guard and archive scope | Missed | Right | Right |
| R3 Heat-Pump annual energy | Missed | Missed | Right |
| R4 Heat-Pump overload penalty | Missed | Missed | Right |
| R5 Commercial notch elasticity | Missed | Missed | Right |
| R6 Commercial capacity-gap penalty | Missed | Missed | Right |
| R7 Rural outage excess hours | Missed | Missed | Right |
| R8 Rural outage exceedance penalty | Missed | Missed | Right |
| R9 Reconciled bridge priority call | Missed | Missed | Right |
| Roughly | 1 of 9 | 2 of 9 | 9 of 9 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one subsystem's structural estimator rescues at most 2 of 9 results (0.22 <= 1/3) and still misses the other two hard steps and the overall recommendation (scoring 35/100).
Pair estimate: 10 (reflex/rigorous careful-but-hurried pass on the v6 rubric; even cracking one hard step lands at 35, well under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Territory and feed scope | Mittelland cantonal electricity distribution only vs including Swissgrid cross-border ATC, Valais pumped storage, or Basel steam | Mittelland cantonal distribution only (60 substations, 4,000 commercial sites, rural feeders) | Standard MN-REL-2028 Sec. 1.1 excludes cross-border transmission, alpine pumped storage, and municipal steam |
| SF2 | Substation load scaling across firmware cutover | Apply SQLite `ct_ratio` and kW-to-MW only to pre-`2027-07-01` firmware `v1.4` records vs applying to all records or ignoring `ct_ratio` | Firmware `v1.4` (`kw_secondary * ct_ratio / 1000`), firmware `v2.1` (`mw_primary` direct), cutover overlap deduplicated by `v2.1` precedence | Standard MN-REL-2028 Sec. 1.2 and `substation_asset_historian_2027.sqlite` `firmware_cutover_log` + legacy ETL guard |
| SF3 | Commercial billing contract vintage selection | Active contract version at billing month vs retaining superseded amendments or latest-only version | Active contract version effective during the billing month (`effective_from <= month_start < superseded_at`) | Standard MN-REL-2028 Sec. 1.2 and SQLite `commercial_contracts` effective-date windows |
| SF4 | SCADA active-fault reboot sentinels and timestamps | Convert Unix-ms and ISO-UTC to exact 15-min interval-end UTC, drop `-999` RTU reboot sentinels and heartbeat duplicates vs treating `-999` as zero or shifting interval boundaries | Exact 35,040 interval-end UTC ticks after sentinel removal and heartbeat deduplication | Standard MN-REL-2028 Sec. 1.2 and legacy ETL v1.8.0 conformation specification |
| SF5 | Step 1 end-use separability and aggregation | 3-way nonnegative/unconstrained CP/PARAFAC (SVD, random starts, weighted, Huber, Jennrich) vs 2D NMF or HDD-OLS | 3-way CP/PARAFAC (`C_HP = 36.751 M`, 12 variants `[36.748, 36.752]`, `same call`) | Standard MN-REL-2028 Sec. 2.1 requires substation-invariant cantonal diurnal/day-type end-use profiles (Kruskal rank-1 separability violated by 2D NMF `s2/s1 = 0.0527`) |
| SF6 | Step 1 day-type weighting in thermal overload sum | Exact 2027 calendar day counts (`DAYTYPE_DAYS`, sum 365) vs uniform 24 day-types | Exact calendar `DAYTYPE_DAYS` from `mittelland_fy2028_asset_tariff_plan.xlsx` `Daytype_Calendar_2027` | Standard MN-REL-2028 Sec. 2.1 defines annual exceedance as sum over all 365 calendar days (`day_count * sum_h max(0, Y28 - K_s)`) |
| SF7 | Step 2 commercial elasticity counterfactual basis | Kleven-Waseem dominated-region friction inversion (Poisson GLM / WLS in `log(z)`, deg 2..6, bw 4..10, excluded bounds varied, plus iterative `B=M` linear-`z` / OLS-count) vs uncorrected Saez or avg-rate OLS | Kleven-Waseem friction-corrected (`C_TN = 24.61 M`, band `[22.50, 26.35]`, `same call`) | Standard MN-REL-2028 Sec. 2.2 defines FY2028/29 peak response under frictionless BEMS automation (`a_2028 = 0.10`), ruled out for Saez by 63.7% observed density inside `(500.0, 571.43] kW` |
| SF8 | Step 2 dominated-region upper boundary | Exact lump-sum indifference cutoff `500 * (1 + 2000 / (28 * 500)) = 571.4286 kW` vs ad-hoc fixed width | Exact `571.4286 kW` derived from `mittelland_fy2028_asset_tariff_plan.xlsx` `Commercial_Tariff_Tiers` (`m = 42 - 14 = 28`, `Delta_F = 2000`) | Standard MN-REL-2028 Sec. 2.2 pins `T0 = 14`, `P_val = 42`, `Delta_F = 2,000` |
| SF9 | Step 3 outage duration survival family and deconvolution | Zero-tuning-knob Joint Poisson Quasi-MLE and joint Poisson + autocovariance `M_t/G/inf` across Gamma/Weibull/Lognormal/InvGauss AND nonparametric Fubini vs `M/M/inf` Exponential or contemporaneous weather GLM | `M_t/G/inf` Gamma Poisson QMLE (`14.40 M`, 13 variants `[13.24, 14.46]`, Fubini `13.24 M`, `same call`) | Standard MN-REL-2028 Sec. 2.3 prices actual individual outage duration above 3.0 h; Exponential and contemporaneous weather GLM fail exact `M_t/G/inf` conditional Poisson dispersion (`disp = 3.234` vs Pearson `1.0092` / var-to-mean `1.0006`) |
| SF10 | Posture band boundary inclusivity and tie-break | Inclusive lower bound `[10, 18)`, `[18, 30)`, `[30, 46)`, `>= 46` and descending CHF M/yr rank (alphabetical tie-break) vs exclusive lower bound | Inclusive lower bound (`36.75` `PHASE_1_CRITICAL`, `24.61` `PHASE_2_TARGETED`, `14.40` `MONITOR`), all values >= 3.6M clear of every boundary (`same call`) | Standard MN-REL-2028 Sec. 3.1 pins inclusive-lower intervals and tie-break; C1 clear of edges |
| SF11 | Rounding path and precision | Full double precision through all intermediate computations, reported to 2 decimals (`CHF M/yr`), 2 decimals (`GWh`), 3 decimals (`e_struct`), 4 decimals (`h/fault`) | Full double precision internally (`same call` under intermediate rounding to 4 decimals) | Standard MN-REL-2028 Sec. 3.2 pins unrounded intermediate arithmetic |
| SF12 | Random initialization and optimization seeds | Fixed seed `141128` for CP-ALS random starts vs SVD deterministic init and Jennrich algebraic init | SVD deterministic init (`36.751 M`); all 5 random starts (`36.748 to 36.752 M`) and Jennrich+ALS (`36.748 M`) give `same call` | `same call` asserted across 12 variants and 8 random seeds |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Posture band thresholds (`NEGLIGIBLE` / `MONITOR` / `PHASE_2_TARGETED` / `PHASE_1_CRITICAL` / `EMERGENCY_WAIVER`) | `10.0 / 18.0 / 30.0 / 46.0 CHF M/yr` | `standard_mn_rel_2028.pdf` Sec. 3.1 |
| Heat-Pump thermal overload penalty rate (`HP_PENALTY_CHF_MWH`) | `100.0 CHF/MWh` | `standard_mn_rel_2028.pdf` Sec. 2.1 and `mittelland_fy2028_asset_tariff_plan.xlsx` (`Substation_Ratings_FY2028`) |
| Substation thermal ratings `K_s` and FY2028 end-use growth factors (`g_hp`, `1.05`, `1.12`) | Per-substation table (60 rows) | `mittelland_fy2028_asset_tariff_plan.xlsx` (`Substation_Ratings_FY2028`) |
| Calendar-2027 day-type counts (`DAYTYPE_DAYS`, sum 365) | 24 day-type counts | `mittelland_fy2028_asset_tariff_plan.xlsx` (`Daytype_Calendar_2027`) and `mittelland_control_area_calendar_2027.csv` |
| Commercial capacity tier (`K_0`), base rate (`T0`), marginal value (`P_val`), MV-bay fee (`Delta_F`) | `500.0 kW`, `14.00 CHF/kW-mo`, `42.00 CHF/kW-mo`, `2,000.0 CHF/mo` | `standard_mn_rel_2028.pdf` Sec. 2.2 and `mittelland_fy2028_asset_tariff_plan.xlsx` (`Commercial_Tariff_Tiers`) |
| FY2028/29 BEMS residual manual friction (`A_2028_TARGET`) and capacity-gap penalty rate | `0.10`, `9.40 CHF/kW-mo` | `standard_mn_rel_2028.pdf` Sec. 2.2 and `mittelland_fy2028_asset_tariff_plan.xlsx` (`Commercial_Tariff_Tiers`) |
| ElCom outage duration bar (`TAU_OUTAGE_HR`), FY2028 exposure growth, statutory penalty rate | `3.0 h`, `1.10`, `385.0 CHF/feeder-hr` | `standard_mn_rel_2028.pdf` Sec. 2.3 and `mittelland_fy2028_asset_tariff_plan.xlsx` (`ElCom_Outage_Schedule`) |
| Substation CT ratios, firmware cutover timestamps, commercial contract vintages | Relational lookup tables | `substation_asset_historian_2027.sqlite` (governed by `standard_mn_rel_2028.pdf` Sec. 1.2) |
| Step 1 3-way CP/PARAFAC end-use decomposition (`C_HP`, `E_HP_2027`) | `36.751 CHF M/yr`, `2,011.27 GWh/yr` | Estimated from conformed tensor; 12-variant CP family spread `0.00367 CHF M/yr` (`[36.748, 36.752]`) |
| Step 2 Kleven-Waseem structural elasticity and manual inertia (`e_struct`, `a*`) | `0.360`, `0.637` | Estimated from 48,000 conformed site-months; 12-variant family spread `1.24 CHF M/yr` (certified band `[22.50, 26.35]`) |
| Step 3 `M_t/G/inf` outage exceedance hours (`E[max(0, S - 3.0)]`) | `0.4493 h/fault` | Estimated from 35,040 SCADA ticks + 8,760 weather + 365 daily intake; 13-variant family spread `1.37 CHF M/yr` (`[13.07, 14.51]`) |

Variant battery: 37 variants across the three independent transports (12 Step-1 CP/PARAFAC variants varying nonnegativity, day-type weighting, initialization/seeds, Huber trimming, and Jennrich algebraic eigendecomposition; 12 Step-2 Kleven-Waseem variants varying Poisson GLM vs WLS, polynomial degree 2..6, bin width 4..10 kW, and excluded windows; 13 Step-3 `M_t/G/inf` variants varying Gamma/Weibull/Lognormal/InvGauss PureMLE and Joint-AC survival families, lag horizons 24..32, autocovariance weights 0.0..0.10, and Nonparametric Fubini centered autocovariance), all filing one answer (`#1 HEAT_PUMP_OVERLOAD` `PHASE_1_CRITICAL`, `#2 TARIFF_NOTCH_CAPACITY_GAP` `PHASE_2_TARGETED`, `#3 OUTAGE_EXCEEDANCE_PENALTY` `MONITOR`).

## Tried and rejected

- v2 (Aotearoa Distributed Flex): Dawid-Skene EM + ADMS switching hold + log-log drift solved cleanly by platform Response 1 (100/100; logged as R202-R204) -> retired and re-rooted.
- v3/v4 (Torrens Valley ULR): Hawkes + Lomb-Scargle + Rainflow / Vanmarcke OU + Burer-Monteiro solved cleanly by platform Response 1 (100/100; logged as R211-R213) -> retired and re-rooted.
- v5/v6 (Nordfjord Pumped Storage): 2SLS + GPV auction + Rust DDC solved cleanly by platform Response 1 (100/100) -> retired and re-rooted.
- v7-v10 (IberRed Meseta Norte): continuous-time OU + UC-UR Kalman MLE + SVJ/SV-HMM + Maddala-Nelson failed holistic robustness or cracked via JAX Kalman/SV when PDF carried model-selection gates (R252, R253) -> wiped completely and freshly re-rooted into v11 (Mittelland Netzwerke AG) with zero subjective PDF model-selection gates and three virgin mathematical identification theorems.

## Draw

Analysis type: etl
Answer shape: ranked-causes
Weight: attribution
Data-native sentence: Ranking Mittelland Netzwerke AG's three FY2028/29 reliability-penalty root causes requires upgrading its legacy telemetry conformation pipeline across three mathematically identified inverse problems (3-way CP/PARAFAC substation end-use unmixing, Kleven-Waseem 500 kW capacity-notch friction inversion, and non-homogeneous `M_t/G/inf` storm-convolved outage tail deconvolution).
People: Yasmine Brun, Harun Beck, Cornel Probst, Wolfgang Rey, Nicola Favre, Dominique Ziegler, Mohammed Thommen, Jose Wegmann.

## Deep reasoning

Task type: grid-reliability-outage-analysis
Domain test: Three-mode substation thermal loading (alpine/valley winter heat pumps vs commercial HVAC and night EVs), Swiss 500 kW Leistungstarif MV-bay lump-sum notch with automated BEMS curtailment, and Alpine storm-driven rural feeder recloser concurrency under ElCom 3-hour outage compensation.
Swap: Replacing substations, kW capacity notches, and feeder outage concurrency with retail stores or hospital clinics destroys the physical thermal exceedance balance, lump-sum MV-bay indifference equation, and storm-convolved `M_t/G/inf` queue identity.
One-fact test: Handing out any single step's identifying insight still leaves 4 dependent modeling steps on that subsystem (scoring 0% on the coded one-fact catch check) and leaves the other two subsystems untouched (35/100 max).
Clean-data test: Even on perfectly conformed arrays (`Y_obs`, `z_obs`, `N_t`) with every rule read literally, standard textbook methods (2D NMF / HDD-OLS, uncorrected Saez bunching, Little's-Law `M/M/inf` / contemporaneous weather GLM) miss all three steps and invert the Phase-1 capital priority.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Behind-the-meter end-use superposition in busbar load | Real Swiss LV/MV metering physics | No (all 60 substations x 24 day-types x 24 hours) | Rank-1 loading test vs 3-mode Kruskal separability | 4-step CP/PARAFAC unmixing + thermal exceedance | PASS |
| Manual optimization inertia inside 500 kW MV-bay dominated zone | Real commercial demand-charge management friction | No (all 4,000 commercial sites across 12 months) | Positive observed density inside `(500.0, 571.43] kW` | 4-step Kleven-Waseem counterfactual + friction inversion | PASS |
| Storm-arrival convolution masking rural outage duration tail | Real ADMS aggregate-counter queuing physics | No (all 35,040 15-min ticks across 365 days) | Residual overdispersion `disp = 3.234` vs `M_t/G/inf` `1.0092` (var/mean `1.0006`) | 4-step Joint Poisson Quasi-MLE storm-arrival convolution + tail deconvolution | PASS |

## Data provenance

Source: Synthetic process-simulated Swiss cantonal distribution telemetry (Mittelland Netzwerke AG, Aargau/Solothurn/Lucerne, Calendar-2027), documented in `metadata.json` with license CC0-1.0.
Behaves like the real thing: Realistic substation SCADA noise (`sigma = 0.32 MW`, `R^2 = 0.994`), lognormal commercial peak demand with exact MV-bay lump-sum notch optimization and 65% manual inertia, and AR(1) Alpine wind/storm-precipitation sequences driving continuous-time Gamma(7.5, 0.40) rural feeder outages polled at exact 15-minute SCADA interval ends.
Genuine patterns: (1) winter morning/evening heat-pump bimodal peaks; (2) weekday midday commercial HVAC load cycles; (3) overnight EV charging cycles; (4) sharp commercial bunching just below 500 kW with persistent dominated-zone mass; (5) lagged Alpine wind and storm-precipitation concurrency waves.
Problems by process: Mid-year RTU firmware v1.4 -> v2.1 unit/CT-scaling cutover, SQLite contract effective-date vintage overlaps, European semicolon/comma-decimal billing exports, Unix-ms vs UTC ISO SCADA timestamps, RTU reboot `-999` sentinels, and 3 unlabelled non-Mittelland Swiss energy archives.
Breadth: 14 usable files across 7 formats (`csv`, `jsonl`, `pdf`, `py`, `sqlite`, `tsv`, `xlsx`), including 2 large messy CSVs (`49,413` and `36,460` rows), a ~1,876-line legacy Python ETL with an active 1-line latch, and 3 unlabelled Swiss grid distractors.

## Template check

Chain signature: `assembly-reconciliation`, `decomposition-attribution`, `modeling`, `missingness-measurement`, `synthesis`.
Question form: `which` (second-sentence opener: `engineering`; deliverables: `csv+py+xlsx`).
Nearest build: `ag_task14` prior lineage (`0.06` driver similarity; `PASS` on both `skeleton.py check` and `guard.py check` with 0 BLOCK and 0 WARN). Uses virgin `root_cause_reconciled_bridge` (`live = 0`) and `ranked_causes_bridge` (`app/sub = 0, live = 0`), three virgin mathematical theorems, non-boilerplate firmware/SQLite/semicolon ETL texture, and purely domain-native workbook tabs.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: All 60 Mittelland cantonal substations, 4,000 active commercial accounts, and rural feeder territory in Standard MN-REL-2028 Sec. 1.1; C1 excludes 3 non-Mittelland Swiss archives. |
| 2 | Unit of account: Annual FY2028/29 CHF M/yr reliability penalty per subsystem driver (`HEAT_PUMP_OVERLOAD`, `TARIFF_NOTCH_CAPACITY_GAP`, `OUTAGE_EXCEEDANCE_PENALTY`); C4 pinned by prompt and Standard Sec. 2. |
| 3 | Attribution window: Calendar-2027 historical telemetry (`2027-01-01` to `2027-12-31` UTC) projecting FY2028/29 (`2028-07-01` to `2029-06-30`); C1 records strictly inside 2027. |
| 4 | As-of dating: `2028-04-10`, filed in Standard MN-REL-2028 header and SQLite `firmware_cutover_log`; C1 no records after 2027-12-31. |
| 5 | Version basis: Active commercial contract vintage effective during each billing month (`effective_from <= month_start < superseded_at`) and firmware `v2.1` precedence on cutover hour; C4 pinned in Standard Sec. 1.2 and SQLite. |
| 6 | Denominator: Exact 365 calendar days / 8,760 hours (2027 non-leap year) and 48,000 active commercial site-months; C4 pinned in `Daytype_Calendar_2027` and Standard Sec. 2. |
| 7 | Weighting: Exact calendar day-type weights `DAYTYPE_DAYS` (Step 1), equal site-month billing weight across 48,000 commercial records (Step 2), uniform 15-min SCADA interval weight across 35,040 ticks (Step 3); C4 pinned in Standard Sec. 2. |
| 8 | Window length: Full Calendar-2027 12-month cycle (`365 days`, `8,760 h`, `35,040` 15-min ticks); C1 no partial-year alternative licensed. |
| 9 | Boundary inclusivity: Posture bands inclusive lower bound (`[10,18)`, `[18,30)`, `[30,46)`, `>=46`), tier threshold `> 500.0 kW`, outage `> 3.0 h`; C1 all golden and variant values sit >= 3.5 CHF M/yr clear of every band edge. |
| 10 | Rounding path: Full IEEE-754 double precision through all intermediate steps, rounded only on display; C1 intermediate 4-decimal rounding yields identical bands and ranking. |
| 11 | Tie-break: Descending CHF M/yr penalty, alphabetical driver code on exact tie; C1 gaps between drivers are 12.14 M and 10.21 M (far from tie). |
| 12 | Maturity and censoring: Calendar-2027 feeds are 100% closed and mature at `2028-04-10`; C1 burn-in handles left-boundary `M_t/G/inf` initial conditions cleanly. |
| 13 | Order of operations: Conformation ETL (firmware/CT scaling, vintage filter, sentinel drop) precedes structural estimation, which precedes FY2028/29 penalty projection and band classification; C4 pinned in Standard Sec. 1-3. |
| 14 | Row order: All three estimators aggregate over keyed cells/histograms/sorted UTC timestamps; C1 invariant to input row permutation. |
| 15 | Duplicate resolution: Cutover overlap keeps firmware `v2.1`; SCADA keep-alive heartbeats deduplicate on exact UTC tick keeping non-sentinel reading; C1/C4 pinned in Standard Sec. 1.2 and legacy ETL. |
| 16 | Identity normalisation: Substation IDs (cantonal station codes across AG/SO/LU) and commercial account IDs (4,000 active accounts across 3 shapes) join deterministically via SQLite primary keys; C4 asserted 100% join rate. |
| 17 | Netting against gross: Thermal overload `max(0, Y28 - K_s)`, commercial unabated excess `max(0, z - 500)`, and outage exceedance `max(0, S - 3.0)` are one-sided positive exceedances (zero offsetting across substations/hours); C4 pinned in Standard Sec. 2. |
| 18 | Dimensional units: All substation loads conformed to `MW` (`MWh/h`), commercial peak demand to `kW`, outage counts to active feeders, penalties to `CHF M/yr`; C4 explicit unit columns and SQLite CT ratios. |
| 19 | Code and status semantics: `-999` SCADA reboot sentinels and `superseded_at` contract statuses are documented operational codes handled by the legacy ETL v1.8.0 (never the stump); C4 pinned in Standard Sec. 1.2. |
| 20 | Integerisation: Continuous physical MWh, kW, and feeder-hours are summed without premature integer truncation; C1 exact continuous arithmetic. |
| 21 | Clause scope: Common posture bands apply independently to each of the three FY2028/29 reliability drivers; C4 pinned in Standard Sec. 3.1. |
| 22 | Forward window contents: All FY2028/29 exogenous drivers (`g_hp`, `1.05`, `1.12`, `K_s`, `A_2028 = 0.10`, `FO_GROWTH = 1.10`) are filed in `mittelland_fy2028_asset_tariff_plan.xlsx`; C4 zero unfiled forward assumptions. |

## Literal reader

Executing `prompt.txt` together with `standard_mn_rel_2028.pdf`, `mittelland_fy2028_asset_tariff_plan.xlsx`, and `mittelland_grid_conformation_etl.py` word for word produces exact conformed counts (`34,560 / 48,000 / 35,040 / 8,760 / 365`), forces 3-way separable end-use unmixing (`36.75 CHF M/yr`, `PHASE_1_CRITICAL`, `#1`), frictionless BEMS notch elasticity (`24.61 CHF M/yr`, `PHASE_2_TARGETED`, `#2`), and non-homogeneous storm-convolved outage tail recovery (`14.40 CHF M/yr`, `MONITOR`, `#3`) across all 37 variants with zero counter-pins.

## Prompt contract

A voice rewrite must preserve: (1) the core question naming `Mittelland Netzwerke AG`, `FY2028/29`, `#1 Phase-1 priority` across its reliability penalty drivers, and each driver's remediation posture band; (2) the three deliverable types (`Python pipeline`, `CSV`, `spreadsheet/workbook`) each anchored to its operational use; (3) plain ASCII English with zero `&`, `&amp;`, or em dashes. A voice rewrite must never add: any method name, file name, column list, prescribed 3-stream inventory, rounding rule, warning, role of who is asking, or record count.

## Frontier check

Precedents: Checked against all `R001-R253` reflexes (including `R252` JAX Kalman UC-UR and `R253` JAX cap-constrained SV-HMM) and all 55 closed strategies (`skeleton.py check` -> `PASS`). Zero overlap with any closed strategy, overused lesson, or prior `ag_task14` `v2-v10` lineage.
Shallow path checks: 2D NMF (`R^2=0.9955`), HDD-OLS, summer subtraction, uncorrected Saez bunching, avg-rate OLS, raw count ratio, Little's-Law `M/M/inf`, INAR(1), contemporaneous weather GLM, calendar-detrended `M/G/inf`, and raw stationary autocovariance all verified in `core.py` to fail their bands and invert/corrupt the call.
Assumption made false: (S1) 2D matrix factorizations recover physical behind-the-meter components without 3-mode Kruskal separability; (S2) raw bunching excess mass below a tariff notch identifies structural elasticity without correcting for manual inertia in the strictly dominated zone; (S3) concurrent active-fault means or contemporaneous weather GLMs identify individual outage tail durations without causal arrival-duration convolution.
Forcing: All 37 defensible variants across Steps 1, 2, and 3 land strictly inside the golden bands (`[36.748, 36.752]`, `[23.365, 25.667]`, `[13.24, 14.46]`) and preserve the exact `#1/#2/#3` ranking and `(3, 2, 1)` posture bands with >= 3.5 CHF M/yr margin to every band line; every shortcut and run route crosses a band line and flips the call.
Noun swap: Swapping power-grid substations, 500 kW MV-bay demand charges, and ElCom 3-hour feeder outages for any non-energy domain breaks every physical and tariff identity.
Run routes: Generous `(4, 4, 1)` (`10/100`), Hedge `(0, 3, 3)` (`10/100`), Cutoff `(2, 4, 2)` (`10/100`), Rigorous standard `(4, 3, 3)` (`10/100`), all filing wrong calls; Calibrated impossible because no validation file holds FY2028/29 targets.
Validation handles: None: zero shipped files contain ground-truth behind-the-meter class loads, frictionless commercial peak demands, or individual rural outage durations.
Forward window: FY2028/29 (`2028-07-01` to `2029-06-30`), projected from closed Calendar-2027 feeds and filed FY2028/29 asset/tariff parameters.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| 3-way CP/PARAFAC substation end-use unmixing (S1) | 2D NMF (`R^2=0.9955`) or HDD-OLS separates behind-the-meter Heat-Pump load (`L28`, `L08`) | Substation x day-type rank-1 loading separability (`s2/s1 = 0.0527` vs `0.000`) and SQLite/Excel `K_s` ratings | None (0/5 failed) | Yes |
| Kleven-Waseem 500 kW lump-sum notch friction inversion (S2) | Uncorrected Saez bunching or tariff-tier OLS recovers automated-BEMS demand elasticity (`L11`, `N01`) | Massive `63.7%` observed billing density inside strictly dominated MV-bay zone `(500.0, 571.43] kW` | None (0/5 failed) | Yes |
| Non-homogeneous `M_t/G/inf` outage duration-tail deconvolution (S3) | Little's-Law `M/M/inf` Exponential or contemporaneous weather GLM recovers >3h tail (`L28`, `L08`) | Severe residual overdispersion (`disp = 3.234` vs exact `M_t/G/inf` Poisson `1.0092`, var/mean `1.0006`) across 8,760 hourly weather + 365 daily intake | None (0/5 failed) | Yes |

## Stump factorial

Reflex route: HDD-OLS (`18.31M`) + Uncorrected Saez (`35.80M`) + Little's-Law Exponential (`35.46M`) -> wrong call `(2, 3, 3)` naming `TARIFF_NOTCH` `#1`, scoring `10/100`.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | hard | HDD-OLS (`18.31M`) or 2D NMF (`74.55M`) | 3-mode `(60x24x24)` Kruskal rank-1 separability (`s2/s1 = 0.0527` refutes 2D NMF) | flips call to wrong `(2, 1, 2)` (`18.31M`, `PHASE_2`, loses `#1`), `60/100` | `36.75M` (`35/100`, S2/S3 still wrong) | No (4 dependent steps; 1-fact summer subtraction gives `19.29M`, `0%` of Step 1) |
| S2 | hard | Uncorrected Saez (`35.80M`) or avg-rate OLS (`30.26M`) | `63.7%` mass inside strictly dominated `(500.0, 571.43] kW` MV-bay zone | flips call to wrong `(3, 1, 3)` (`35.80M`, `PHASE_1`, steals `#1`), `60/100` | `24.61M` (`35/100`, S1/S3 still wrong) | No (4 dependent steps; 1-fact raw ratio gives `29.92M`, `0%` of Step 2) |
| S3 | hard | Exponential `M/M/inf` (`35.46M`) or contemp weather GLM (`32.55M`) | Residual Poisson dispersion Pearson `1.0092` / var-to-mean `1.0006` vs GLM `3.234` | flips call to wrong `(3, 3, 2)` (`35.46M`, `PHASE_1`), `60/100` | `14.40M` (`35/100`, S1/S2 still wrong) | No (4 dependent steps; 1-fact calendar detrend gives `366.81M`, `0%` of Step 3) |

## Open members

Direct route: Aggregate uniform load growth (`8.709M`) + average-rate tariff OLS (`30.261M`) + Little's-Law Exponential (`35.458M`) -> wrong call `(0, 3, 3)`, scoring `10/100`.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| HEAT_PUMP_OVERLOAD | `6.75` above `30.0` (`9.25` below `46.0`) | `0.00367` | `18.31` (`PHASE_2`) | `8.71` (`NEGLIGIBLE`) | S1 |
| TARIFF_NOTCH_CAPACITY_GAP | `6.61` above `18.0` (`5.39` below `30.0`) | `1.24` | `35.80` (`PHASE_1`) | `30.26` (`PHASE_1`) | S2 |
| OUTAGE_EXCEEDANCE_PENALTY | `4.40` above `10.0` (`3.60` below `18.0`) | `1.37` | `35.46` (`PHASE_1`) | `35.46` (`PHASE_1`) | S3 |
