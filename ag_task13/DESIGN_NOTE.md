# ag_task13: Bow Valley Hydrogen and Storage Corp. 2028 AESO Firm FFR Bid Tier Optimization (v5)

## Stump core

Proved in `ag_task13/generator/core.py` (seed `132028`, confirmed `35/35 CORE PASS level 5` across `5/5` seeds `132028..132032`, `0/1,152` internal Cartesian variant flips across `12 S1 x 8 S2 x 12 S3` defensible estimators; seed `132028` golden margins `T100 - T075 = +CAD 9.28M`, `T100 - T125 = +CAD 9.01M`; worst-case Cartesian margins across all `1,152` combinations `min(T100 - T075) = +CAD 8.14M`, `min(T100 - T125) = +CAD 3.34M`, flip threshold `C_flip = 126.50 MW`, `+2.43 MW` above golden `124.07 MW`).

| Tier | Truth (CAD M) | Golden (CAD M) | Family spread | Drop S1 | Drop S2 | Drop S3 | Direct | Rigorous / Reflex | Opened by |
|---|---|---|---|---|---|---|---|---|---|
| T025 (25 MW) | 4.18 | 3.97 | 2.82 | 3.97 | 27.40 | -37.52 | -13.25 | -14.18 | forced |
| T050 (50 MW) | 14.41 | 13.25 | 1.92 | 13.25 | 59.98 | -10.39 | 37.76 | 36.29 | forced |
| T075 (75 MW) | 24.64 | 22.53 | 1.10 | 22.14 | 92.56 | 18.25 | 86.69 | 87.87 | S2 |
| T100 (100 MW) | 34.87 | 31.81 | 2.15 | -95.55 | 125.14 | 47.92 | -13.06 | 13.95 | S1 |
| T125 (125 MW) | 24.00 | 22.80 | 7.84 | -281.81 | 139.43 | 55.87 | -157.6 | -132.0 | S3 |
| T150 (150 MW) | -152.11 | -152.43 | 12.90 | -468.07 | -12.49 | -106.90 | -302.0 | -282.4 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_BankA_MW | 1 | 40.76 | 39.33 to 42.19 | moves | - | - | lost |
| S1_BankB_MW | 1 | 43.44 | 41.92 to 44.96 | moves | - | - | lost |
| S1_BankC_MW | 1 | 39.87 | 38.48 to 41.27 | moves | - | - | lost |
| S1_Ceff_MW | 1 | 124.07 | 119.73 to 128.41 | moves | - | - | lost |
| S2_LowWind_CAD | 2 | 187.2 | 180.7 to 193.8 | - | moves | - | lost |
| S2_ModWind_CAD | 2 | 148.1 | 142.9 to 153.3 | - | moves | - | lost |
| S2_Rnet_kMWyr | 2 | 1307.1 | 1261.4 to 1352.9 | - | moves | - | lost |
| S3_Etrip025_MWh | 3 | 29,115 | 26,043 to 32,575 | - | - | moves | lost |
| S3_Etrip100_MWh | 3 | 100,308 | 95,795 to 104,822 | - | - | moves | lost |
| S3_Etrip125_MWh | 3 | 124,040 | 118,458 to 129,621 | - | - | moves | lost |

`CORE PASS level 5 ag_task13`

Unobserved part: Bow Valley's true 2028 expected net annual AESO Firm Fast Frequency Response (FFR) contract value across six uniform 25 MW discrete bid blocks (`25, 50, 75, 100, 125, 150 MW`) under a non-additive Newsvendor shortfall-penalty and forced-curtailment valuation equation (`stochastic_newsvendor_contract_sizing`), combining three unobserved physical and commercial quantities in distinct units: (1) true gross continuous fast-ramp capability `C_eff` (MW) across all three power-conversion banks (`Bank_A`, `Bank_B`, `Bank_C`) when behind-the-meter liquefaction and cryo-compression auxiliary loads transfer off the bank feeders during an emergency FFR call, unobserved directly because bank revenue meters record only net bidirectional export (`P_net = s_FFR - s_aux`) while shared glycol loop calorimeters record combined waste heat rejection (`H_cool = k1*s_FFR + k2*s_aux`); (2) true 2028 annual net AESO FFR clearing margin `R_net` (CAD k/MW-yr) after `+240 MW` of new Alberta merchant BESS supply enters, behind endogenous historical supply-stress correlation; and (3) true open-loop annual forced curtailment exposure `E_trip(K)` (MWh/yr) under fixed binding firm dispatch `L_t = K`, behind active 2025-2027 closed-loop proportional EMS load-governor feedback across four scheduled firmware damping profiles.

Instruments: (1) `bank_power_metering_2025_2027.csv` (`78,840` staged bank-hours across `Bank_A`, `Bank_B`, `Bank_C`) paired with `cooling_manifold_telemetry_2025_2027.jsonl` (NDJSON glycol calorimeter telemetry + `36` scheduled zero-load cold-standby checks verifying `0 MWth` standby offset, `zero_mean_h = +0.0011 MWth`): face-value net feeder export reads `80.46 MW` (`26.62 / 27.50 / 26.33 MW`) and orthogonal PCA on `(P_net, H_cool)` reads `83.72 MW` vs golden SOBI `124.07 MW` (`40.76 / 43.44 / 39.87 MW`), both flipping `T100` down to `T075`; (2) `aeso_ffr_clearing_hourly_2025_2027.csv` (`26,280` staged hours) joined to `aeso_intertie_maintenance_2025_2027.csv` (scheduled multi-day BC/MATL/Sask HVDC intertie maintenance derates approved 35 to 115 days ahead): historical tranche mean reads `2,473.2` and OLS reads `2,240.7` vs golden 2SLS `1,307.1 CAD k/MW-yr`, both flipping `T100` up to `T125`; (3) `dcs_curtailment_log_2025_2027.csv` (`26,280` staged hours) and `plant_dispatch_telemetry_2025_2027.csv` (`26,280` staged hours, with `4,051` hours `>= 100 MW` and `299` hours `>= 125 MW`) joined to `ems_governor_modes.db` (SQLite schedule of multi-day proportional governor firmware modes `G1_SOFT`, `G2_STANDARD`, `G3_FIRM`, `G4_TIGHT` with zero numerical gains filed): pooled mean reads `81,459 MWh/yr` flat, flexible spline/OLS reads `90,499 MWh/yr` at T125, and gentlest Mode-0 OLS reads `98,186 MWh/yr` at T125 vs golden Ljung FIML `124,040 MWh/yr`, all flipping `T100` up to `T125`.

Referee: Three distinct domain-native structural diagnostics (no file observes the 2028 target, individual behind-the-meter subsystem loads, or numerical governor gains): (1) multi-lag SOBI eigenvector thermodynamic ratios (`k1 = +0.1432`, `k2 = +0.6690`, opposite-signed `dH/dP` slopes `+0.143` vs `-0.669`, minimum temporal persistence gap `phi2 - phi1 = 0.438`, lag-1 cross-covariance symmetry error `0.0016`, and cold-standby zero-load check `+0.0011 MWth`) refuting face-value net metering, bivariate OLS (`slope = +0.0776`, `R^2 = 0.110`), orthogonal PCA (`83.72 MW`), and equal-factor `std(H)/std(P)` (`139.88 MW`); (2) strong scheduled intertie derate first stage (`F = 4,289.7`, first-stage `-0.7432 MW/MW`, reduced-form `+0.3511 CAD/MWh per MW derate`) and Wu-Hausman endogeneity statistic (`t = 150.0`) refuting OLS (`b_OLS = -0.0942` vs structural `b_IV = -0.4724 CAD/MWh/MW`); (3) 4-mode Ljung closed-loop Gaussian FIML overidentification LRT (`2.32` on 5 df, `p = 0.81`) vs zero-mean-shift mode-dummy 2SLS failure (`F = 0.39`), constant-gain heteroskedastic Rigobon/Lewbel 7-parameter LRT rejection (`49.5` on 5 df, `p = 2.2e-9`, wrong `beta = 18.35`), and varying-slope dual 7-parameter LRT rejection (`6,004.5` on 5 df). Composite structural violation: golden `0.005` vs hurried `1.50`, rigorous `1.38`, one-fact `0.729` (`> 145x` separation).

Strongest standard route: Fits orthogonal PCA on `(P_net, H_cool)` (`83.72 MW`, forcing orthogonal axes `v1'v2 = 0` on a non-orthogonal physical mixing matrix `A = [[1, -1], [k1, k2]]`, L143), fits standard tranche-and-load OLS on `competing_ffr_supply_mw` without instrumenting via scheduled HVDC intertie maintenance derates (`b_OLS = -0.0942`, plausible negative sign, clean `R^2 = 0.560`, overstating 2028 `R_net` at `2,240.7 CAD k/MW-yr`, L147), and fits a flexible cubic spline plus grid harmonic THD and ambient temperature controls on `curtailment_mwh` vs `plant_dispatch_mw` (`R^2 = 0.502`, clean Gaussian white residuals, flat chronological holdout CV, understating `E_trip(T125)` at `90,499 MWh/yr`, L147). Lands on `T075` (`CAD 87.87M` vs `T100` `13.95M`), scoring `10/100`.

Said out loud:
- S1: Net bank feeder export deducts behind-the-meter liquefaction draw while both subsystems reject positive heat into the glycol manifold; unmix the two Gaussian AR(1) subsystems via multi-lag temporal covariance joint diagonalization (SOBI) rather than net metering, OLS, PCA, or equal thermal factors. Dependent steps left: 4 (conform 78,840 bank-hour net export records through the staging ETL, join NDJSON glycol calorimeter logs and verify zero standby offset on turnaround checks, estimate non-orthogonal subsystem heat ratios via multi-lag SOBI and label by opposite-signed dH/dP eigenvectors, invert the 2x2 mixing matrix on sample means across all three banks).
- S2: Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress; estimate the structural merit-order slope via 2SLS instrumented by scheduled multi-day HVDC intertie maintenance derates before pricing 2028 BESS supply additions. Dependent steps left: 4 (conform DST/re-pulled AESO clearing logs, expand scheduled multi-day HVDC intertie outage blocks to hourly UTC derates, fit first-stage and 2SLS merit-order slope with Wu-Hausman diagnostic, integrate over the 8,760-hour 2028 supply outlook).
- S3: Historical merchant plant dispatch operated under active closed-loop proportional load-governor feedback across four scheduled firmware damping profiles with zero cross-mode mean shift; identify the open-loop load-curtailment slope via Ljung (1974) multi-mode closed-loop Gaussian FIML rather than pooled/per-mode OLS, spline, 2SLS, or constant-gain heteroskedastic IV. Dependent steps left: 4 (conform 26,280 hourly DCS curtailment and plant dispatch logs via ETL, join multi-day governor firmware schedule blocks from SQLite ems_governor_modes.db, partial out shared THD/ambient controls and solve the 7-parameter 12-moment Ljung closed-loop FIML/GMM system verifying overidentification against Rigobon and dual-slope rivals, evaluate open-loop curtailment at every 2028 commitment tier).

Worth: S1 worth `127.3 CAD M` on T100 (`59.1x` family spread `2.15`); S2 worth `70.0 CAD M` on T075 (`63.9x` family spread `1.10`); S3 worth `33.1 CAD M` on T125 (`4.2x` family spread `7.84`). Every step band exceeds the `3%` floor (`+/-3.5%` on S1/S2, `+/-4.5%` side-aware on S3).

Regimes: Three orthogonal mathematical axes with zero observational equivalence: S1 `what` (Gaussian multi-lag temporal SOBI unmixing on net electrical export and thermal rejection), S2 `against` (external-instrument 2SLS causal market equilibrium), and S3 `who` (Ljung 1974 multi-mode closed-loop controller gain-switching FIML where 2SLS, Rigobon/Lewbel IV, non-Gaussian ICA, and SOBI all fail).

Sharp:
- S1: (1) Net feeder export `P_net` looks clean and stationary at `80.46 MW`, while joint `(P_net, H_cool)` is a pure unimodal zero-kurtosis Gaussian ellipse with a plausible positive OLS slope (`+0.0776 MWth/MW`), killing OLS, PCA, FastICA/JADE, GMM, and univariate spectral filtering; (2) commits to multi-lag temporal SOBI joint diagonalization with thermodynamic-sign labeling (`+k1` vs `-k2`); (3) glycol calorimeter logs sit in a separate NDJSON operational file alongside zero-load turnaround checks; (4) behind-the-meter liquefaction draw depresses net export by `-43.6 MW` across all three banks (no un-stumped control bank); (5) owns 4 graded MW figures (`Bank_A`, `Bank_B`, `Bank_C`, `C_eff`), all moving by `13-44 MW` when S1 is missed.
- S2: (1) Standard OLS/GAM on `competing_ffr_supply_mw` yields a statistically significant negative merit-order slope (`-0.0942 CAD/MWh/MW`) with realistic `R^2 = 0.560` and clean chronological holdout CV; (2) commits to 2SLS causal identification via exogenous supply shocks; (3) multi-day scheduled HVDC intertie maintenance blocks sit in a separate operational schedule CSV; (4) endogenous frequency stress biases OLS by `+0.3782 CAD/MWh/MW` across `+240 MW` of 2028 BESS entry; (5) owns 3 graded CAD figures (`Low_Wind`, `Moderate_Wind`, `R_net`).
- S3: (1) Standard OLS/spline on `curtailment_mwh ~ plant_dispatch_mw + grid_thd_pct` passes clean Gaussian residual checks with realistic `R^2 = 0.502`, positive load slope (`+1.806`), direct support up to `145+ MW` (`4,051` hours `>= 100 MW`, `299` hours `>= 125 MW`), and flat chronological holdout CV; (2) commits to Ljung (1974) 4-mode closed-loop controller gain-switching FIML/GMM; (3) multi-day EMS governor firmware mode schedules sit in a separate SQLite `.db` table with zero numerical gain constants filed; (4) active closed-loop feedback attenuates pooled OLS by `83%` and even gentlest Mode-0 OLS by `61%`, while mode-dummy 2SLS fails (`F = 0.39`) and constant-gain Rigobon IV fails (`LRT = 49.0`, wrong `beta = 18.35`); (5) owns 3 graded MWh/yr figures (`T025`, `T100`, `T125`) all far from the `80 MW` historical mean so all 3 move `15-150%` when S3 is missed.

Earns: Golden `100`; any 1 hard step lost alone `60` (call flips to T075 or T125); any 2 hard steps lost `35` (`<= 35`); any 1 stump fixed alone on reflex `35`; reflex `10`; rigorous `10`; calibrated `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Bow Valley Hydrogen and Storage Corp. (Strathmore corridor, Alberta, Canada, CAD), grid-coupled green hydrogen electrolysis and LFP battery storage campus connected to the AESO 240 kV Strathmore transmission tie. Three sister 34.5 kV converter banks (`Bank_A`, `Bank_B`, `Bank_C`) each sit behind a bidirectional revenue meter (`net_export_mw`, recording gross converter fast-ramp export less co-located behind-the-meter liquefaction and cryo-compression auxiliary load) and share a bank glycol cooling manifold (`heat_rejection_mwth`, recording net combined thermal rejection above cold-standby baseline). Plant-wide continuous converter curtailment energy responds open-loop to active dispatch load, while historical 2025-2027 merchant dispatch ran under four scheduled proportional EMS load-governor firmware modes (`G1_SOFT`, `G2_STANDARD`, `G3_FIRM`, `G4_TIGHT`). As-of date `2028-01-12`. People strictly from `cards/ag_task13.json`.

Frozen: Seed `132028`; all parameters and RNG streams in `ag_task13/generator/core.py` (`TIERS=T025..T150`, `P_PEN_CAD_PER_MWH=6800`, `N_CALLS_HR=1150`, `SIGMA_OP_MW=4.6`, `F_COINC=0.145`, `SETTLE_SHARE=1.00`, `S1_BANK_PARAMS`, `S1_SIGMA_NU_P=0.04`, `S1_SIGMA_NU_H=0.02`, `S2_BETA_SUPPLY_TRUE=-0.46`, `S2_PLAN_ADD_MW=240`, `S3_ALPHA_TRUE=0.70`, `S3_BETA_TRUE=10.75`, `S3_C_MODES=[0.78, 1.32, 2.05, 3.10]`); optimal tier `T100` (`100 MW`, CAD `31.81M`); all 10 graded figures and bands.

Files:
1. `schedule_bv_ffr_2028.pdf` (2-page commercial AESO 2028 FFR Bilateral Tariff and Operating Schedule via `officepdf.py` pinning the 6 discrete uniform 25 MW bid tiers `T025..T150`, the exact non-additive valuation formula, penalty rate CAD 6,800/MWh, 1,150 annual dispatch call hours, 4.6 MW operational SD, 0.145 trip coincidence factor, full 8,760-hr annual settlement basis excl. Feb 29, gross converter-coupled fast-ramp headroom basis when behind-the-meter liquefaction auxiliaries transfer off the bank feeders during emergency FFR calls, net glycol heat-rejection meter basis zero at cold standby, open-loop binding firm-dispatch curtailment basis without merchant governor load-backing-off, and `DRY_RUN_ABORT`/`BENCH_DIAG` exclusion; zero method wording, zero mention of SOBI/AR(1)/lags/2SLS/IV/Ljung/closed-loop/gain-switching, zero file whitelist, zero ampersands).
2. `bow_valley_scada_historian_etl.py` (~1,650-line pure-stdlib production staging ETL pipeline reading ONLY the 4 raw messy historical CSV extracts, stripping re-pulls/aborts, conforming mixed Canadian `YYYY/MM/DD` and ISO-8601 timestamps in IANA `America/Edmonton` and kW/MW bank-power units, guarded by a 1-line Modbus/DST sequence-clock realignment call whose naive removal exits 0 silently and induces 4 silent data-flow failures).
3. `bank_power_metering_2025_2027.csv` (large messy SCADA CSV staged by ETL: `78,840` valid bank-hours across `Bank_A`, `Bank_B`, `Bank_C` x 26,280 contiguous UTC hours recording `net_export_mw` + Modbus sequence rollovers, Alberta DST transitions, mixed kW/MW units, and `DRY_RUN_ABORT`/`BENCH_DIAG` equipment faults).
4. `cooling_manifold_telemetry_2025_2027.jsonl` (clean NDJSON / JSON Lines 3rd data format: `78,840` bank-hour records of `heat_rejection_mwth` keyed on `(bank_id, hour_index)` plus `36` scheduled cold-standby `ZERO_LOAD_CHECK` calorimeter baseline rows verifying `0 MWth` at zero load).
5. `aeso_ffr_clearing_hourly_2025_2027.csv` (large messy spine staged by ETL: `26,280` valid hourly rows with `wind_tranche`, `load_index_z`, `competing_ffr_supply_mw`, `ffr_clearing_cad_mwh` + DST/re-pull duplicates, aborts, and mixed dates).
6. `aeso_intertie_maintenance_2025_2027.csv` (clean AESO operational schedule of multi-day planned HVDC intertie maintenance derates across `BC_500KV_TIE`, `MATL_230KV_TIE`, and `SASK_HVDC_TIE` approved 35 to 115 days ahead).
7. `aeso_2028_wind_reserve_outlook.csv` (clean 8,760-hour 2028 AESO wind-tranche, load index, and projected competing FFR supply table reflecting scheduled `+240 MW` 2028 BESS additions).
8. `dcs_curtailment_log_2025_2027.csv` (messy hourly DCS forced curtailment energy export staged by ETL: `26,280` valid hourly rows recording `curtailment_mwh` + sequence-wrapped replays, aborts, and mixed timestamps).
9. `plant_dispatch_telemetry_2025_2027.csv` (messy hourly plant active dispatch and substation telemetry staged by ETL: `26,280` valid hourly rows recording `plant_dispatch_mw`, `grid_thd_pct`, and `ambient_temp_c` + replays, aborts, and mixed dates).
10. `ems_governor_modes.db` (clean SQLite `.db` 4th data format: table `governor_schedule_blocks` recording multi-day scheduled EMS proportional load-governor firmware blocks with `block_id`, `mode_code` in `{G1_SOFT, G2_STANDARD, G3_FIRM, G4_TIGHT}`, `start_hour`, `end_hour`, and `firmware_rev`; zero numerical gain constants filed).
11. `plant_dispatch_envelope_2028.xlsx` (clean 2028 6-tier discrete `T025..T150` bid schedule and bank metering tag register via `postprocess.py`; zero crosswalk, zero lookup table of hidden constants).
12. `ro_feedwater_conductivity_2027.csv` (unlabelled industrial distractor: reverse-osmosis feedwater conductivity daily logs).
13. `lh2_cryo_trailer_boiloff_2027.csv` (unlabelled industrial distractor: liquid-hydrogen trailer boil-off logs).
14. `strathmore_utility_water_tariff_2028.xlsx` (unlabelled distractor workbook via `postprocess.py`: municipal industrial water-intake schedule).

Never filed: Never write "SOBI", "blind source separation", "AR(1)", "autocorrelation", "lagged covariance", "eigenvector", "endogeneity", "instrumental variable", "2SLS", "Wu-Hausman", "Ljung", "closed-loop gain switching", "Rigobon", "heteroskedastic IV", or numerical values of `k1`, `k2`, `phi1`, `phi2`, `beta`, or `K_m` in any PDF, prompt, SQLite metadata, or ETL comment; never ship a data dictionary, readme, manifest, crosswalk, or auxiliary diagnostic tabs in the golden workbook.

Goldens:
- `bow_valley_2028_ffr_bid.json` (clean commercial bid specification: optimal tier `T100`, 6-tier net valuation table, and Steps 1-3 estimates).
- `bow_valley_2028_ffr_sizing.xlsx` (domain-native linked workbook via `postprocess.py` with strictly operational tabs `Bid_Recommendation`, `Bank_Headroom_Analysis`, `Market_Clearing_Model`, `Curtailment_Risk_Model`, `Contract_Valuation_Curve`, and `Basis_Notes`; zero internal diagnostic or harness tabs).
- `bow_valley_2028_ffr_pipeline.py` (clean reproducible Python script invoking the staging ETL and reproducing every 2028 output directly from `target/`).

Free: Exact realistic SCADA tag IDs, technician/operator names strictly from `world.people`, realistic distractor series, and neutral commercial PDF typography.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Effective continuous fast-ramp headroom (MW) | hard | S1 | Bank A 40.76 MW (39.33 to 42.19), Bank B 43.44 MW (41.92 to 44.96), Bank C 39.87 MW (38.48 to 41.27), Facility C_eff 124.07 MW (119.73 to 128.41) | 25 |
| Independent step 2: Projected 2028 annual net AESO FFR clearing margin (CAD/MWh and CAD k/MW-yr) | hard | S2 | Low-Wind 187.2 CAD/MWh (180.7 to 193.8), Moderate-Wind 148.1 CAD/MWh (142.9 to 153.3), High-Wind 115.4 CAD/MWh, R_net 1,307.1 CAD k/MW-yr (1,261.4 to 1,352.9) | 25 |
| Independent step 3: Open-loop annual forced curtailment exposure (MWh/yr) | hard | S3 | T025 curtailment 29,115 MWh/yr (26,043 to 32,575), T100 curtailment 100,308 MWh/yr (95,795 to 104,822), T125 curtailment 124,040 MWh/yr (118,458 to 129,621) | 25 |

Pair test: Every step reads disjoint files and emits distinct physical/commercial units (MW, CAD k/MW-yr, MWh/yr); `core.py` verifies 0/10 graded figures move when another step's stump is dropped. Dropping S1 alone flips the bid dial from T100 to T075 (CAD 22.14M vs -95.55M under PCA; 20.46M vs -121.06M under raw net export; equal-factor `std(H)/std(P)` flips to T125 at CAD 41.01M vs 31.81M); dropping S2 alone flips to T125 (CAD 139.43M vs 125.14M); dropping S3 alone flips to T125 (CAD 55.87M vs 47.92M under spline/OLS; 48.29M vs 43.00M under gentlest Mode-0 OLS; 64.78M vs 50.39M under pooled mean).

Combine: Evaluates the non-additive AESO Schedule BV-FFR-2028 net valuation curve `V(K) = K * R_net / 1000 - P_pen * [N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K)]` across the six uniform 25 MW tiers (`T025: 3.97M`, `T050: 13.25M`, `T075: 22.53M`, `T100: 31.81M`, `T125: 22.80M`, `T150: -152.43M`), peaking at `T100 (100 MW)` by `+CAD 9.28M` over `T075` and `+CAD 9.01M` over `T125`. Combine figures are ungraded.

Points shape: Recommendation 15, Step 1 25 (largest item 12.5), Step 2 25 (largest item 12.5), Step 3 25 (largest item 12.5), Instruction Following 10. One hard step lost earns 60; any two hard steps lost earn 35; reflex, rigorous, calibrated, cutoff, generous, and hedge routes all earn 10.

## Alternative paths

Valid routes:
1. All 12 defensible multi-lag temporal SOBI and spectral/state-space unmixing variants for Step 1 agree within `123.90 to 125.05 MW` (`VAR(1)` eigendecomposition `124.07`, noise-free lag-2/lag-1 `125.05`, lag-3/lag-1 `124.50`, symmetric generalized eigendecomposition `123.90`, multi-lag Cardoso-Souloumiac JAD lags 1..6 `124.04`, noise-free JAD lags 2..8 `124.00`, frequency-domain Welch PSD `124.46`, 2-factor Gaussian Whittle state-space MLE `123.92`, pooled-sister-bank SOBI `123.91`, 1%-Winsorized Huber SOBI `124.01`, 2026-2027 subsample SOBI `124.41`, lag-2/0 generalized eigendecomposition `124.00`), all selecting `T100`.
2. Overidentified three-corridor 2SLS (`1,307.79 CAD k/MW-yr`), exact 3-corridor Anderson-Rubin LIML (`1,307.15`), and two-step heteroskedasticity-robust 3-corridor GMM (`1,307.86`) all select `T100`.
3. Per-tranche 2SLS (`1,306.74`), Huber-weighted 2SLS (`1,305.36`), year-fixed-effect 2SLS (`1,306.99`), and binary outage Wald IV (`1,318.67 CAD k/MW-yr`) all select `T100`.
4. Step 3 Ljung (1974) 4-mode within-mode-FWL FIML (`124,040 MWh/yr` at T125), two-step optimal 12-moment closed-loop GMM (`124,063`), equally-weighted minimum distance (`123,673`), pooled-FWL FIML (`126,038`), and unconditional FIML ignoring `w_thd` (`124,531`) all agree inside the band and select `T100`.
5. All four leave-one-mode-out 3-mode Ljung FIMLs (`123,006 to 125,660 MWh/yr` at T125), 1%-Winsorized Huber covariance FIML (`121,788`), and 2026-2027 subsample FIML (`123,445`) all select `T100`.
6. Open-loop quadratic-load extension using Ljung-recovered exogenous dispatch shocks `eta_hat = dx + K_hat_m * dY` (`27,966 / 100,364 / 123,434 MWh/yr` at T025/T100/T125) confirms linear open-loop load scaling and selects `T100`.

Wrong approaches:
1. Face-value net bank export (`80.46 MW`), historical tranche-mean AESO clearing prices (`2,473.2 CAD k/MW-yr`), and pooled mean curtailment (`81,459 MWh/yr` flat): selects `T075` (`CAD 103.09M` vs `T100` `14.16M`). Ruled out by the non-zero glycol heat rejection at positive `dH/dP` / `-k2` SOBI eigenvector separation, the `5.0x` 2SLS vs OLS supply slope gap (`WH t = 150.0`), and the 4-mode Ljung covariance closure (`LRT = 2.32` vs pooled/Rigobon/varying-slope rejections).
2. Orthogonal PCA on `(P_net, H_cool)` (`83.72 MW`), standard tranche-and-load OLS on competing supply (`2,240.7 CAD k/MW-yr`, `R^2 = 0.560`), and flexible cubic spline plus THD/ambient controls (`90,499 MWh/yr` at T125, `R^2 = 0.502`): selects `T075` (`CAD 87.87M` vs `T100` `13.95M`; dropping S2 or S3 alone flips to `T125`, and applying constant-gain Rigobon IV to Step 3 overstates `beta = 18.35` and flips `T100` down to `T050`). Ruled out by non-orthogonal lag-1/lag-0 covariance eigenvectors, first-stage `F = 4,289.7` with Wu-Hausman `t = 150.0`, and Ljung vs Rigobon LRT (`49.5`) and Ljung vs varying-slope LRT (`6,004.5`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2027 bank power metering, AESO clearing, DCS hourly curtailment, and plant dispatch staging tables | assembly-reconciliation | Schedule BV-FFR-2028 record definitions | exact | method shortcut: naive removal of ETL guard drops post-rollover rows and leaks DST duplicates | - | Instruction following |
| R2 | Effective continuous fast-ramp headroom for Bank A, Bank B, Bank C, and Facility C_eff (MW) | missingness-measurement | Schedule BV-FFR-2028 Section 2.1 gross converter fast-ramp capability definition | +/-3.5% (119.73 to 128.41 MW) | self-confirming check: reads net export at face value or applies orthogonal PCA to the clean unimodal Gaussian `(P_net, H_cool)` ellipse instead of multi-lag SOBI | R1 | Independent step 1 result |
| R3 | Projected 2028 Low-Wind and Moderate-Wind clearing prices and annual net margin R_net (CAD k/MW-yr) | causal-reasoning | Schedule BV-FFR-2028 Section 2.2 annual clearing margin basis | +/-3.5% (1,261.4 to 1,352.9 CAD k/MW-yr) | method shortcut: standard OLS/GAM on competing supply yields negative slope and R^2=0.560 while missing supply endogeneity | R1 | Independent step 2 result |
| R4 | Open-loop annual forced curtailment exposure at T025, T100, and T125 (MWh/yr) | modeling | Schedule BV-FFR-2028 Section 2.3 binding open-loop firm dispatch basis | +/-4.5% side-aware (118,458 to 129,621 MWh/yr at T125) | method shortcut: pooled or per-mode OLS/spline passes R^2=0.502 and chronological CV while missing 4-mode closed-loop governor feedback | R1 | Independent step 3 result |
| R5 | Optimal 2028 AESO Firm FFR bid tier (T100, 100 MW) | synthesis | Schedule BV-FFR-2028 Section 3 Newsvendor net annual value maximization | exact tier (T100) | unfinished chain: combines understated net/PCA headroom, overstated OLS clearing margin, and understated closed-loop OLS curtailment to land on T075 | R2, R3, R4 | Final Recommendation |

Carry-forward: R2 (`S1_BankA_MW`, `S1_BankB_MW`, `S1_BankC_MW`, `S1_Ceff_MW`) belongs solely to Step 1 (`S1`); R3 (`S2_LowWind_CAD`, `S2_ModWind_CAD`, `S2_Rnet_kMWyr`) belongs solely to Step 2 (`S2`); R4 (`S3_Etrip025_MWh`, `S3_Etrip100_MWh`, `S3_Etrip125_MWh`) belongs solely to Step 3 (`S3`); R5 is the ungraded-formula Recommendation (`T100`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed staging tables | Missed | Right | Right |
| R2 Effective fast-ramp headroom (MW) | Missed | Missed | Right |
| R3 Projected 2028 clearing margin (CAD k/MW-yr) | Missed | Missed | Right |
| R4 Open-loop forced curtailment exposure (MWh/yr) | Missed | Missed | Right |
| R5 Optimal 2028 FFR bid tier (T100) | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Net bank feeder export deducts behind-the-meter liquefaction draw while both subsystems reject positive heat into the glycol loop; unmix the two Gaussian AR(1) subsystems via multi-lag SOBI; rescues 1 of 5 results (Step 1 only; T100 still missed because S2+S3 lost lands on T125).
Pair estimate: 10.0 on the v6 rubric (reflex 10.0, rigorous 10.0, any two hard steps lost 35.0, all strictly under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Equipment fault rows (`DRY_RUN_ABORT` / `BENCH_DIAG`) | Include all rows vs exclude non-operational fault exports | Exclude non-operational fault rows | Schedule BV-FFR-2028 Section 1.2 (valid operational telemetry only) |
| SF2 | Step 1 behind-the-meter headroom estimator | Multi-lag Gaussian SOBI unmixing vs raw net feeder export vs orthogonal PCA vs equal-factor `std(H)/std(P)` | Multi-lag VAR(1) SOBI (`124.07 MW`) | Named data: opposite-signed thermodynamic eigenvectors (`+0.143` vs `-0.669`), non-orthogonal mixing matrix, lag-1 cross-covariance symmetry error `0.0016`, and cold-standby zero offset `+0.0011 MWth` |
| SF3 | Step 1 SOBI estimator family variants | VAR(1) eigendecomposition vs lag-2/1 noise-free SOBI vs lag-3/1 vs symmetric geig vs Cardoso-Souloumiac JAD (1..6 and 2..8) vs Welch PSD vs 2-factor Whittle MLE vs pooled-sister-bank SOBI vs Huber vs 2026-27 subsample | VAR(1) eigendecomposition (`124.07 MW`) | `same call` (`T100`, all 12 variants agree within `123.90 to 125.05 MW`, `< 1%` spread) |
| SF4 | Step 2 AESO supply elasticity estimator | 2SLS instrumented by scheduled HVDC intertie derates vs standard OLS/GAM on `competing_ffr_supply_mw` | 2SLS (`-0.4724 CAD/MWh/MW`, `R_net = 1,307.1`) | Named data: scheduled intertie first-stage `F = 4,289.7` and Wu-Hausman endogeneity `t = 150.0` |
| SF5 | Step 2 causal IV specification variants | Pooled total-derate 2SLS vs 3-corridor 2SLS vs per-tranche 2SLS vs Huber 2SLS vs binary Wald IV vs year-FE 2SLS vs 3-corridor LIML vs 2-step 3-corridor GMM | Pooled total-derate 2SLS (`1,307.1`) | `same call` (`T100`, all 8 IV variants agree within `1,305.4 to 1,318.7 CAD k/MW-yr`, `< 1%` spread) |
| SF6 | Step 3 open-loop curtailment estimator | Ljung (1974) 4-mode closed-loop Gaussian FIML vs pooled/per-mode OLS/spline vs mode-dummy 2SLS vs constant-gain Rigobon IV vs varying-slope dual model | Ljung 4-mode within-mode FWL FIML (`E_trip(T125) = 124,040 MWh/yr`) | Named data: Ljung overidentification LRT `2.32` (5 df, `p = 0.81`) vs mode-dummy 2SLS `F = 0.39`, Rigobon LRT `49.5` (`p = 2.2e-9`), and varying-slope LRT `6,004.5` |
| SF7 | Step 3 Ljung estimation variants | Within-mode FWL FIML vs pooled-FWL FIML vs unconditional FIML vs 2-step optimal 12-moment GMM vs EW minimum distance vs four 3-mode leave-one-out FIMLs vs Huber FIML vs 2026-27 subsample vs open-loop quadratic extension | Within-mode FWL FIML (`124,040 MWh/yr`) | `same call` (`T100`, all 12 variants agree within `121,788 to 126,038 MWh/yr` at T125 while excluding every shortcut `<= 98,186`) |
| SF8 | Newsvendor shortfall penalty valuation | Closed-form normal integral (`sigma_op = 4.6 MW`) vs Monte Carlo replay | Closed-form Gaussian Newsvendor integral | Schedule BV-FFR-2028 Section 3.1 pins normal headroom uncertainty `sigma_op = 4.6 MW` (`same call` across 50k MC seeds) |
| SF9 | Bid tier optimization objective | Maximize expected net annual value `V(K)` across `{25..150}` MW vs zero-shortfall ceiling | Maximize expected net annual value `V(K)` (`T100 = CAD 31.81M`) | Schedule BV-FFR-2028 Section 3.2 explicitly pins maximizing expected net annual contract value |
| SF10 | ETL duplicate replay handling | Keep latest valid canonical sequence per observation vs keep first raw row | Latest valid canonical sequence via staging ETL | Schedule BV-FFR-2028 Section 1.2 (latest reconciled telemetry transmission) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Discrete bid tiers (`K`) | `25, 50, 75, 100, 125, 150 MW` | `schedule_bv_ffr_2028.pdf` Section 1.1 and `plant_dispatch_envelope_2028.xlsx` |
| Non-delivery penalty rate (`P_pen`) | `CAD 6,800 / MWh` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Annual FFR dispatch call hours (`N_calls`) | `1,150 hr/yr` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Operational headroom delivery SD (`sigma_op`) | `4.6 MW` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Trip-to-FFR-call coincidence share (`f_coinc`) | `0.145` | `schedule_bv_ffr_2028.pdf` Section 3.1 |
| Annual availability settlement basis | `8,760 hr/yr` (`1.00` full-year firm settlement excl. Feb 29) | `schedule_bv_ffr_2028.pdf` Section 2.2 |
| Cold-standby glycol calorimeter zero offset (`c_0`) | `0.000 MWth` (`+0.0011 MWth` measured across 36 turnaround checks) | `schedule_bv_ffr_2028.pdf` Section 2.1 and `cooling_manifold_telemetry_2025_2027.jsonl` |
| Bank thermal-rejection slopes (`k1`, `k2`) | `k1 = 0.1432`, `k2 = 0.6690 MWth/MW` (`12-variant C_eff spread 123.90 to 125.05 MW`) | Estimated from `bank_power_metering_2025_2027.csv` + `cooling_manifold_telemetry_2025_2027.jsonl`, Step 1 band |
| Structural AESO supply slope (`beta_IV`) | `-0.4724 CAD/MWh/MW` (`8-variant R_net spread 1,305.4 to 1,318.7 CAD k/MW-yr`) | Estimated from `aeso_ffr_clearing_hourly_2025_2027.csv` + `aeso_intertie_maintenance_2025_2027.csv`, Step 2 band |
| Open-loop curtailment slope (`beta_curtail`) | `10.836 MWh/hr per 100 MW` (`12-variant E_trip(T125) spread 121,788 to 126,038 MWh/yr`) | Estimated from `dcs_curtailment_log_2025_2027.csv` + `plant_dispatch_telemetry_2025_2027.csv` + `ems_governor_modes.db`, Step 3 band |

Variant battery: 1,152 variants across every modelled transport (12 Step 1 SOBI/spectral/Whittle variants x 8 Step 2 2SLS/LIML/GMM variants x 12 Step 3 Ljung FIML/GMM/leave-one-mode-out/quadratic variants), every variant filing one answer (`T100`, 0 flips, min `T100 - T075 = +CAD 8.14M`, min `T100 - T125 = +CAD 3.34M`, confirmed 5/5 seeds `132028..132032` with `0/1,152` flips). Internal sweep stays inside `core.py` and `checks.py`, never shipped in `submission.md` or deliverables.

## Draw

Analysis type: etl
Answer shape: schedule-capacity
Weight: modeling
Depth level: 5 (three independent hard steps on orthogonal axes with disjoint multi-format inputs and non-additive Newsvendor dial optimization)
Data-native sentence: Bow Valley's binding 2028 AESO Firm FFR tier turns on unmixing gross converter capability from behind-the-meter liquefaction draw via multi-lag Gaussian SOBI on net export and glycol heat rejection, instrumenting endogenous AESO clearing supply via scheduled HVDC intertie derates, and identifying open-loop curtailment sensitivity across four closed-loop EMS governor firmware modes.
People: Mary Martinez, William McDonald, Patricia Young, Donna Rodriguez, Krystal Robbins, Jessica Simmons, Richard Bentley, Andrew Castillo, Trevor Patel, Hannah Brooks, Colin Fraser, Nadia Kowalski.

## Deep reasoning

Task type: Grid reliability and industrial flexibility contract dial optimization from conformed SCADA, market, thermal, and governor-schedule records.
Domain test: Every mechanism is native Alberta electrolysis and grid-forming BESS power engineering: behind-the-meter bidirectional revenue metering vs glycol heat-rejection thermodynamics, AESO HVDC intertie maintenance derates as merchant FFR supply shifters, and EMS proportional load-governor firmware damping modes.
Swap: Swapping Bow Valley for retail, banking, or healthcare breaks bidirectional net metering with shared glycol heat rejection, AESO 240 kV HVDC intertie maintenance blocks, and proportional converter load-governor damping firmware.
Where the weight sits: Modeling and structural identification across three independent non-closed statistical mechanisms after clean staging through a 1,650-line SCADA ETL pipeline.
Layer 1: 16-bit Modbus sequence wrap across Alberta America/Edmonton DST transitions guarded by a 1-line staging ETL realignment call, mixed YYYY/MM/DD and ISO-8601 dates, mixed kW/MW power units, DRY_RUN_ABORT/BENCH_DIAG equipment faults, and 5-format pack diversity (CSV, NDJSON, SQLite, XLSX, PDF) with 3 unlabelled plant distractors.
Not one thing: Three completely disjoint hard steps on separate files and distinct units (MW, CAD k/MW-yr, MWh/yr), where dropping S1 alone flips to T075 and dropping S2 or S3 alone flips to T125, and fixing any one stump alone on reflex still misses T100 and scores 35/100.
One-fact test: Coded in `core.py` for all three stumps: equal-factor `std(H)/std(P)` shortcut on S1 (`139.88 MW`, flips to `T125`, keeps 0% of Step 1), adding intertie derates as an OLS control on S2 (`2,236.0`, flips to `T125`, keeps 0% of Step 2), and taking the gentlest Mode-0 OLS slope on S3 (`98,186 MWh/yr`, flips to `T125`, keeps 0% of Step 3).
Not semantics: Schedule BV-FFR-2028 pins every contractual WHAT definition (gross fast-ramp headroom basis, zero standby thermal offset, 8,760-hr annual clearing margin basis, open-loop binding firm dispatch basis, Newsvendor valuation constants) with zero ambiguity; the work is pure mathematical-statistical identification.
Not rule application: Zero equations or statistical methods for SOBI, 2SLS, or Ljung closed-loop FIML appear in any shipped file; every estimator must be discovered from the physics and cross-file structure.
Estimand: Optimal 2028 discrete Firm FFR bid tier `K*` maximizing expected net annual value `V(K)` across `{25, 50, 75, 100, 125, 150} MW`, fed by `C_eff` (MW), `R_net` (CAD k/MW-yr), and `E_trip(K)` (MWh/yr).
No decoy: Zero planted summary memos, zero conflicting executive numbers, and zero rigged distractors.
No replay: Zero historical replay of a 2028 contract curve; every 2028 quantity requires structural estimation and counterfactual evaluation.
Pinned: Every contractual constant is filed in `schedule_bv_ffr_2028.pdf` or `plant_dispatch_envelope_2028.xlsx`; every estimated parameter is overidentified in data with zero observational equivalence and tight 12/8/12-variant convergence.
Run forecast: Frontier solver lands `R1` (`10/10` IF), misses at least two of `S1` (SOBI), `S2` (2SLS, already missed twice live on v3/v4), and `S3` (Ljung closed-loop gain switching), misses `T100`, and scores `10-35/100` (`< 40` target).
Strategy label: Three genuinely open, non-closed mechanisms (`0/55` Closed Strategies): `gaussian_temporal_sobi_unmixing`, `endogenous_supply_instrument`, and `closed_loop_controller_gain_switching`.
Lesson: Gaussian multi-lag SOBI temporal unmixing, external-instrument 2SLS supply-demand causal identification, and Ljung (1974) multi-mode closed-loop controller-gain-switching identification.

## Hidden factor record

No hidden factor: Every physical and market variable is recorded transparently in authentic industrial SCADA, calorimeter NDJSON, AESO market/intertie CSV, and EMS SQLite firmware tables with zero planted defects, zero biased-sensor calibration subsamples, and zero concealed decoys.

## Data provenance

Source: generated (seeded deterministic simulation in `ag_task13/generator/core.py` seed `132028`).
Behaves like the real thing: Stationary Gaussian AR(1) behind-the-meter converter and liquefaction dynamics with Class 0.2 metering noise, realistic Alberta wind-tranche AESO clearing spreads (`R^2 = 0.560`) with multi-day scheduled intertie maintenance blocks, and continuous hourly converter curtailment (`R^2 = 0.502`) spanning `20-145 MW` across contiguous multi-day EMS governor firmware blocks.
Genuine patterns: (1) Distinct sub-hourly converter (`phi ~ 0.40`) vs slow thermal liquefaction (`phi ~ 0.88`) autocorrelation spectra with opposite-signed `dH/dP` thermal signatures; (2) real-time grid frequency stress simultaneously raising AESO clearing prices and emergency merchant supply while multi-day scheduled intertie maintenance shifts supply exogenously; (3) four scheduled proportional governor firmware profiles tracing a non-collinear hyperbola in `(Var(L), Var(Y), Cov(L, Y))` with invariant open-loop innovation variances.
Problems by process: 16-bit Modbus gateway sequence rollover across Alberta `America/Edmonton` DST transitions, mixed `YYYY/MM/DD` and ISO-8601 historian exports, mixed kW/MW power units, and `DRY_RUN_ABORT`/`BENCH_DIAG` equipment test aborts, all resolved by the 1,650-line staging ETL.
Breadth: 14 shipped files across 5 formats (CSV, NDJSON, SQLite, XLSX, PDF) plus a 1,650-line Python ETL script, spanning `78,840` bank-hours of power/thermal metering, `26,280` hourly AESO clearing rows, `26,280` hourly curtailment/dispatch rows, 3 years of intertie and governor schedules, an 8,760-hour 2028 outlook, and 3 unlabelled industrial distractors.

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> causal-reasoning -> modeling -> synthesis.
Question form: which (`Which 2028 firm Fast Frequency Response commitment tier should Bow Valley Hydrogen and Storage lock in with AESO?`).
Nearest build: `ag_task13` v4 (lineage, replaced Step 1 and Step 3 completely); across all other tasks `skeleton.py check` confirms `severity none` against every build on file.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Step 1A: Bank C PMU calibration (v4) | Pilot inverse OLS equals structural forward anchoring (`L143`) | Unmodified Bank C PMU subsample | Closed Strategy #36 (platform audit ban) | no |
| Step 1B: Gaussian temporal SOBI unmixing (`S1`) | Net feeder export or orthogonal PCA on unimodal Gaussian `(P_net, H_cool)` recovers gross FFR headroom (`L143`) | `cooling_manifold_telemetry_2025_2027.jsonl` multi-lag cross-covariance eigenvectors & cold-standby checks | none (`0/55` closed, `0` obs. equiv.) | yes |
| Step 2: HVDC intertie maintenance 2SLS (`S2`) | OLS/GAM on `competing_ffr_supply_mw` with negative slope and `R^2 = 0.560` recovers causal merit-order slope (`L147`) | `aeso_intertie_maintenance_2025_2027.csv` scheduled multi-day derates (`F = 4,289.7`, `WH t = 150.0`) | none (live-proven unbanned on v4) | yes |
| Step 3A: Shared-bus 3-bank bilinear coupling (v4) | Own-load spline captures simultaneous 3-bank curtailment (`L118`) | Sibling bank loads in `bank_dispatch_telemetry` | Solved in-file (`R257`, `+240 nat` LL jump) & near Strategy #29 | no |
| Step 3B: Type-II paralyzable lockout timer change | Linear scaling of historical lockout duration to 2028 60-min rule | Historical DCS outage durations | Vulnerable to `R180/R182` PDF-rule reflex & near Strategy #50/#52 | no |
| Step 3C: Ljung (1974) 4-mode closed-loop controller gain switching (`S3`) | Pooled/per-mode OLS or spline (`R^2 = 0.502`, clean Gaussian residuals) recovers open-loop curtailment slope (`L147`) | `ems_governor_modes.db` 4-mode firmware schedule (`LRT_oid = 2.32` vs `F_2sls = 0.39`, `LRT_rig = 49.5`, `LRT_dual = 6,015`) | none (`0/55` closed, `0` obs. equiv.) | yes |

## Frontier check

Precedents: R2 (`S1`) backed by cognitive failure class `L143` (self-confirming check on clean unimodal Gaussian ellipse); R3 (`S2`) backed by `L147` (method shortcut on endogenous market supply); R4 (`S3`) backed by `L147` (method shortcut on active closed-loop feedback where 2SLS and Rigobon IV both fail); R5 backed by `L63`.
Shallow path checks: Every shallow route passes clean in-file diagnostics (`S1` unimodal zero-kurtosis Gaussian `(P_net, H_cool)` with positive OLS slope `+0.0776`; `S2` OLS negative slope `-0.0942`, `R^2 = 0.560`, flat chronological CV; `S3` OLS/spline positive slope `+1.806`, `R^2 = 0.502`, Gaussian white residuals, flat chronological CV) and is refuted strictly by cross-file structural invariants (multi-lag SOBI eigenvectors, scheduled intertie 2SLS `F = 4,289.7` / `WH t = 150.0`, and 4-mode Ljung overidentification `LRT = 2.32` vs Rigobon `49.0` and dual-slope `6,005`).
Assumption made false: (1) S1 falsifies that metered net bank export or orthogonal PCA separates behind-the-meter liquefaction draw (`cooling_manifold_telemetry_2025_2027.jsonl`); (2) S2 falsifies that historical competing FFR supply is exogenous to unobserved real-time frequency stress (`aeso_intertie_maintenance_2025_2027.csv`); (3) S3 falsifies that historical merchant dispatch is open-loop or that mode variation is variance-driven rather than controller-gain-driven (`ems_governor_modes.db`).
Forcing: All `1,152` honest Cartesian variants (`12 S1 x 8 S2 x 12 S3`) file `T100` with `0` flips (`min(T100 - T075) = +CAD 8.14M`, `min(T100 - T125) = +CAD 3.34M`); every single-step drop, pair drop, reflex, rigorous, and run route files `T075` or `T125`.
Noun swap: Swapping Alberta green-hydrogen/BESS FFR nouns into any nearest task on file carries zero mechanisms (`severity none` across the entire corpus in `skeleton.py check`).
Run routes: All four frontier run routes implemented in `core.py` miss `T100` and score `10/100`: `generous` (`T075`, `CAD 87.87M`), `calibrated` (`T125`, `CAD 183.3M`), `hedge` (`T075`, `CAD 103.1M`), and `cutoff` (`T075`, `CAD 86.67M`).
Validation handles: Zero shipped files observe the 2028 target `V(K)`, individual subsystem loads `s_FFR`/`s_aux`, 2028 post-BESS clearing prices, or numerical governor gains `K_m`; `cooling_manifold_telemetry_2025_2027.jsonl` cold-standby checks verify only the zero-load intercept (`0 MWth`), never `k1` or `k2`.
Forward window: The 2028 contract valuation is not a historical mean because (a) 2028 adds `+240 MW` of scheduled Alberta merchant BESS supply shifting clearing margin from historical `2,473.2` down to `1,307.1 CAD k/MW-yr`, (b) Firm FFR emergency transfer removes `-43.6 MW` of behind-the-meter liquefaction draw, and (c) binding 2028 firm commitment holds plant load open-loop at `K` MW without merchant governor back-off.

## Stump factorial

Reflex route: All ETL staging clean, S1 hurried/PCA (`83.72 MW`), S2 OLS (`2,240.7 CAD k/MW-yr`), S3 spline/OLS (`90,499 MWh/yr` at T125) -> files `T075` (`10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1: Multi-lag Gaussian SOBI unmixing of net bank export and glycol heat rejection | stump | Face-value net export (`80.46 MW`) or orthogonal PCA (`83.72 MW`) | L63, L143 | Flips `T100` to `T075` (`-95.55M` vs `22.14M`) | Still misses (`T125`, `35/100`) | No: equal-factor `std(H)/std(P)` gives `139.88 MW` (flips to `T125`, 0% of Step 1) |
| S2: 2SLS AESO merit-order elasticity via scheduled HVDC intertie derates | stump | Tranche-and-load OLS on competing supply (`2,240.7`) | L63, L147 | Flips `T100` to `T125` (`139.43M` vs `125.14M`) | Still misses (`T075`, `35/100`) | No: adding intertie derates as OLS control gives `2,236.0` (flips to `T125`, 0% of Step 2) |
| S3: Ljung (1974) 4-mode closed-loop controller gain-switching FIML | stump | Flexible spline/OLS on curtailment vs load (`90,499 MWh/yr`) | L63, L147 | Flips `T100` to `T125` (`55.87M` vs `47.92M`) | Still misses (`T075`, `35/100`) | No: gentlest Mode-0 OLS gives `98,186 MWh/yr` (flips to `T125`, 0% of Step 3) |
| R1: Staging ETL conformance of 4 raw messy SCADA/market extracts | reflex | Naive raw read or guard removal | R01, R14 | Same call once analytical steps hold | Lands on `T075` (`10/100`) | Yes: run `bow_valley_scada_historian_etl.py` unmodified |

## Open members

Direct route: Face-value net export (`80.46 MW`) + OLS supply (`2,240.7`) + bivariate curtailment OLS -> files `T075` (`CAD 86.69M` vs `T100` `-13.06M`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| T025 | -27.72 | 2.82 | -14.18 | -13.25 | forced |
| T050 | -18.48 | 1.92 | 36.29 | 37.76 | forced |
| T075 | -9.28 | 1.10 | 87.87 | 86.69 | S2 |
| T100 | +9.01 | 2.15 | 13.95 | -13.06 | S1 |
| T125 | -9.01 | 7.84 | -132.0 | -157.6 | S3 |
| T150 | -184.31 | 12.90 | -282.4 | -302.0 | forced |

## Closure table

| Axis | Closure |
|---|---|
| 1 | Decision question and candidate tier set (`T025..T150`) filed verbatim in `schedule_bv_ffr_2028.pdf` Sec 1.1 |
| 2 | Optimization criterion (maximize expected net annual value `V(K)` in CAD M) filed in `schedule_bv_ffr_2028.pdf` Sec 3.2 |
| 3 | Population priced (all three converter banks `Bank_A`, `Bank_B`, `Bank_C` at Strathmore facility) filed in Sec 2.1 |
| 4 | Forward evaluation window (8,760 hours of 2028 excluding Feb 29) filed in Sec 2.2 |
| 5 | Historical record horizon (2025-01-01 to 2027-12-31 UTC, 26,280 hours) aligned via ETL |
| 6 | Non-operational fault exclusion (`DRY_RUN_ABORT`/`BENCH_DIAG`) filed in Sec 1.2 |
| 7 | Duplicate replay resolution (latest canonical Modbus sequence) filed in Sec 1.2 |
| 8 | Timezone convention (`America/Edmonton` MST/MDT conformed to UTC) filed in Sec 1.2 |
| 9 | Unit conventions (MW, MWth, CAD/MWh, CAD k/MW-yr, MWh/yr, CAD M) pinned in Sec 2-3 |
| 10 | Step 1 headroom estimand (gross converter-coupled fast-ramp capability excluding behind-the-meter liquefaction draw) pinned in Sec 2.1 |
| 11 | Step 1 calorimeter zero-load intercept (`0 MWth` at cold standby) pinned in Sec 2.1 and verified in NDJSON |
| 12 | Step 1 SOBI estimator invariance verified across 12 lag/JAD/PSD/Whittle/pooled/Huber variants (`< 1%` spread) |
| 13 | Step 2 clearing price basis (expected 2028 annual net margin `R_net` across 8,760 outlook hours) pinned in Sec 2.2 |
| 14 | Step 2 causal IV estimator invariance verified across 8 2SLS/LIML/GMM/Wald/Huber variants (`< 1%` spread) |
| 15 | Step 3 curtailment estimand (open-loop annual forced curtailment energy at binding firm dispatch `K` MW) pinned in Sec 2.3 |
| 16 | Step 3 Ljung estimator invariance verified across 12 FIML/GMM/MD/leave-one-mode-out/quadratic variants (`< 2%` spread) |
| 17 | Newsvendor shortfall uncertainty (`sigma_op = 4.6 MW` normal) pinned in Sec 3.1 |
| 18 | Penalty rate (`CAD 6,800/MWh`), annual call hours (`1,150 hr/yr`), and coincidence share (`0.145`) pinned in Sec 3.1 |
| 19 | Rounding conventions applied only at final presentation (`core.py` exact double precision throughout) |
| 20 | Currency (Canadian dollars, CAD) pinned uniformly across all records and tariff |
| 21 | Deliverable schemas (`json`, `xlsx`, `py`) requested by operational type in `prompt.txt` |
| 22 | Zero observational equivalence verified mathematically across all three steps (`0/1,152` Cartesian flips, `5/5` seeds) |

## Literal reader

A literal reader executes `schedule_bv_ffr_2028.pdf` word for word: conforms the four raw CSV exports through `bow_valley_scada_historian_etl.py` excluding `DRY_RUN_ABORT`/`BENCH_DIAG` rows; estimates gross converter fast-ramp headroom (`C_eff = 124.07 MW`) across `Bank_A`, `Bank_B`, and `Bank_C` net of behind-the-meter liquefaction draw; projects 2028 annual net AESO FFR clearing margin (`R_net = 1,307.1 CAD k/MW-yr`) over the 8,760-hour 2028 outlook under scheduled `+240 MW` merchant BESS additions; estimates open-loop annual forced curtailment exposure `E_trip(K)` at binding firm dispatch `K`; evaluates `V(K)` across `{25, 50, 75, 100, 125, 150} MW`; and recommends `T100 (100 MW, CAD 31.81M)`.

## Prompt contract

Any voice rewrite of `prompt.txt` must keep: (1) question-first single plain-text paragraph under 600 characters; (2) the exact decision (which 2028 firm Fast Frequency Response commitment tier Bow Valley Hydrogen and Storage should lock in with AESO); (3) all three deliverables requested strictly by operational type (JSON bid summary, audit workbook, reproducible Python script); and (4) zero file names, zero dates/constants/equations, zero method hints, and zero persona or AI-hedging tells.

## Tried and rejected

- Architecture v1 (2026-12-13, Nordfjord Kraftsamvirke BA, Western Norway): reached READY (`NO LEAK`, `DETERMINISTIC`), then retired before upload after the 2026-12-13 client structural-template audit banned 6-unit x 3 additive same-unit channels vs threshold + uniform closed-archive F1-F3 backtests + drop-one/Cartesian method-grid closeout (`surface.house_template` BLOCK 3/8); re-rooted to v2 single-facility non-additive policy dial optimization (`policy_dial_or_rule_optimization`, 0/8 tells).
- Architecture v2 (2026-12-13, Bow Valley Hydrogen and Storage Corp.): reached READY (`NO LEAK`, `DETERMINISTIC`) and tested on platform Response 1, which missed Step 1 (`anchored_second_reading`, `L143`, flipping call to `T140`) cleanly (`0/25`), but solved Step 2 (clean 450 MW reserve gap with `R^2 = 0.995`, logged as `R194`) and Step 3 (bimodal 1.80 bar split cued by Schedule Sec 2.3 and `w_highP`, logged as `R195`), scoring `0.57` holistic / `60.0` triage (`REDESIGN`). Redesigned to v3 preserving live-proven Step 1 and replacing Steps 2 and 3 with `endogenous_supply_instrument` (`L147`) and `joint_change_across_substitutes` (`L118`).
- Architecture v3 (2026-12-14, Bow Valley Hydrogen and Storage Corp., `{40..140}` MW tiers): passed Review 1 (`Reward 36`), then returned at Review 2 because noisy pilot PMU (`0.12 MW`) and zero historical 3-bank high-load support flipped `T100` to `T120`. Rebuilt to v4 with Class 0.2 PMU precision, direct 3-bank high-load support, and uniform 25 MW blocks (`T025..T150`).
- Architecture v4 (2026-12-17, Bow Valley Hydrogen and Storage Corp.): resolved Review 2 determinism (`0/896` flips) and passed automated stumping (`0.08` strict / `0.47` credited, OFF_CALL `T075` vs `T100`, Step 2 HVDC 2SLS stumped `0/19` unbanned), but platform audit disqualified Step 1 (Bank C PMU calibration) as hard-banned Closed Strategy #36 ("calibrate a biased source on checked cases"), noted Step 3 (shared-bus 3-bank curtailment) was solved (`R257`, `24/24`) and near Closed Strategy #29 ("pooled effect does not transfer to a target with a different mix"), and awarded 7 free points to standalone Bank C ask `1c`. Superseded by v5 (`gaussian_temporal_sobi_unmixing`, `endogenous_supply_instrument`, `closed_loop_controller_gain_switching`).
- Step 1 rejected v5 candidates: IEEE C57.91 2-node Cauer thermal transient-to-steady-state extrapolation (risked Strategy #17/#23/#52); passive series-string minimum order-statistic inversion (cracked by single-table MLE + risked Strategy #29/#52); AC Thevenin P-V nose curve (cracked by 1D curve fit + risked Strategy #50/#52); Blanchard-Quah long-run SVAR (exact observational equivalence with Cholesky SVAR on bivariate Gaussian likelihood, violating Hard Ban #5).
- Step 3 rejected v5 candidates: Type-II paralyzable resetting hold-timer shift from 15 min to 60 min (vulnerable to `R180/R182` PDF-rule reflex + risked Strategy #50/#52); Daniels (1945) equal-load-sharing parallel N-k cascade (risked Strategy #49/#53 + cracked once rule filed); finite-source machine-repairman crew bottleneck (explicitly Strategy #49 queue waiting times); Leadbetter temporal extremal index (risked Strategy #11/#53); masked competing risks (risked Strategy #8/#19).

## Leak review dispositions

All 10 mechanical `REVIEW` lines in `leak_check_report.md` were audited by the isolated v5 `leak-reader` (`Verdict: NO LEAK`, `prompt.txt` MD5 `3eefd8fe417e28cabc8697a436e5fcd2`, `target.zip` MD5 `5e357e2bbd9d8ca754ef8a5d3b6d25bb`):
- `bow_valley_scada_historian_etl.py`: harmless; in-fiction Strathmore SCADA staging ETL conforming only the four raw 2025-2027 CSV extracts with zero analytical logic.
- `schedule_bv_ffr_2028.pdf` answer figures (`2.1`, `2.2`, `2.3`): harmless; Section 2 heading numbers only.
- `schedule_bv_ffr_2028.pdf` vocabulary and candidate mentions: harmless; routine commercial contract terminology and neutral ascending enumeration of `T025..T150` with zero ranking or method hints.
- `ambient_temp_c` (`dcs_curtailment_log_2025_2027.csv`, `lh2_cryo_trailer_boiloff_2027.csv`, `plant_dispatch_telemetry_2025_2027.csv`) and `resin_regen_flag` (`ro_feedwater_conductivity_2027.csv`): harmless; standard SCADA outdoor air temperature and water-treatment regeneration tags.
