# ag_task14: Torrens Valley Energy Co-operative Ltd FY2028-FY2031 Unrecovered Distribution Loss Ratio Statutory Reopener Trigger

## Stump core

```
=== ag_task14 v3 VIRGIN (Torrens Valley Energy Co-operative Ltd) seed=143028 ===
First Reopener Year: FY2029 | Cartesian flips: 0/216
  FY2028: golden= 6.73% truth= 6.82% | dropS1= 6.67% dropS2= 4.58% dropS3= 6.71% rig= 4.50%
  FY2029: golden= 9.03% truth= 9.05% | dropS1= 7.82% dropS2= 6.82% dropS3= 8.47% rig= 5.08%
  FY2030: golden=10.80% truth=10.79% | dropS1= 9.34% dropS2= 8.07% dropS3= 9.17% rig= 5.05%
  FY2031: golden=10.93% truth=10.88% | dropS1= 9.56% dropS2= 8.93% dropS3= 7.84% rig= 4.53%
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| FY2028 | 8.5 | 6.729 | 0.0532 | 4.496 | 4.398 | 4.496 | forced |
| FY2029 | 8.5 | 9.035 | 0.124 | 5.079 | 4.708 | 5.079 | S1 |
| FY2030 | 8.5 | 10.80 | 0.269 | 5.055 | 5.014 | 5.055 | S2 |
| FY2031 | 8.5 | 10.93 | 0.447 | 4.527 | 4.940 | 4.527 | S3 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_BranchingRatio_eta | 1 | 0.6277 | 0.6057 to 0.6497 | moves | - | - | lost |
| S1_Ecascade_FY2029_GWh | 1 | 75.79 | 73.14 to 78.45 | moves | - | - | lost |
| S1_Ecascade_FY2031_GWh | 1 | 101.7 | 98.12 to 105.2 | moves | - | - | lost |
| S2_SlewRate_MS_A2hr2 | 2 | 46737 | 45100 to 48370 | - | moves | - | lost |
| S2_Eeddy_FY2030_GWh | 2 | 63.35 | 61.13 to 65.56 | - | moves | - | lost |
| S2_Eeddy_FY2031_GWh | 2 | 65.28 | 63.00 to 67.57 | - | moves | - | lost |
| S3_DeltaR_FY2031_mOhm | 3 | 32.78 | 28.67 to 36.89 | - | - | moves | lost |
| S3_Ebess_FY2030_GWh | 3 | 75.17 | 67.72 to 82.62 | - | - | moves | lost |
| S3_Ebess_FY2031_GWh | 3 | 162.5 | 144.6 to 180.5 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (FY2029) | 100 |
| 1 lost alone | wrong (FY2030) | 60 |
| 2 lost alone | wrong (FY2031) | 60 |
| 3 lost alone | wrong (FY2030) | 60 |
| 1 and 2 lost | wrong | 35 |
| 1 and 3 lost | wrong | 35 |
| 2 and 3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong (NO_REOPENER) | 10 |
| rigorous standard route | wrong (NO_REOPENER) | 10 |
| calibrated run route | wrong (NO_REOPENER) | 10 |
| cutoff run route | wrong (NO_REOPENER) | 10 |
| generous run route | wrong (FY2028) | 10 |
| hedge run route | wrong (NO_REOPENER) | 10 |

CORE PASS level 5 ag_task14 (5/5 consecutive seeds 143028 to 143032 pass with 0/216 Cartesian flips).

Unobserved part: The decision quantity is the first fiscal year in FY2028 to FY2031 when Torrens Valley Energy Co-operative Ltd breaches its 8.50% statutory Unrecovered Distribution Loss Ratio (ULR) reopener ceiling, defined by the non-additive ratio `ULR(y) = [E_cascade(y) + E_eddy(y) + E_bess(y) + 18.00] / [E_gross_sales(y) - E_cascade(y)] * 100%`. Three physical mechanisms are never pre-computed or directly tabulated in any file: (1) the decomposition of timestamped MV feeder faults into exogenous primary arrivals `mu_0` versus endogenous self-exciting cascade branching ratio `eta`, whose equilibrium intensity scales nonlinearly through `1/(1 - eta * phi_y)` (`E_cascade(y)`), (2) the true continuous-time current slew power `E[(dI/dt)^2]` carried by narrowband inverter/ripple oscillation modes sitting above the 0.50 cyc/hr mean hourly SCADA Nyquist limit (`E_eddy(y)`), and (3) the non-local closed-loop hysteresis fatigue-to-resistance law governing cumulative community BESS internal-resistance growth under multi-cycle cloud-staircase dispatch (`E_bess(y)`).

Instruments:
- `mv_fault_events_2025_2027.sqlite`: exact second-level timestamped MV feeder fault events across 12 feeders over 2025-2027. Blind spot: aggregate count models or linear fault-infeed scaling (`Lambda_hist * L_y * phi_y`) treat all faults as exogenous, filing `E_cascade(FY2029) = 54.80 GWh` (`-27.7%`) and `FY2031 = 61.80 GWh` (`-39.2%`); naive 1-generation burst splits file `49.98 / 55.20 GWh` (`-34% / -46%`).
- `inverter_harmonic_current_polls_2025_2027.ndjson`: 8,400 irregular SCADA harmonic current polls (`dt ~ Uniform(0.38, 1.62) hr`, mean `1.00 hr`, mean Nyquist `0.50 cyc/hr`). Blind spot: resampling onto a uniform 1-hour grid for FFT (`1.0 GWh`), cubic-spline interpolation + gradient (`1.53 GWh`), or shortest-gap finite differences (`6.16 GWh`) aliases away the `1.415` and `2.685 cyc/hr` modes and misses `E_eddy(FY2030) = 63.35 GWh` by `-90% to -98%`.
- `bess_5min_soc_telemetry_2025_2027.csv`, `bess_rack_impedance_tests_2025_2027.csv`, and `bess_fy2028_2031_dispatch_profiles.csv`: 5-minute NEM State-of-Charge trajectories across 48 community BESS racks paired with 3 annual EIS impedance-growth tests, plus FY2028-FY2031 5-minute fleet dispatch profiles. Blind spot: linear EFC throughput (`R^2 = 0.41`), daily max-min DoD (`R^2 = 0.40`, `FY2031 = 64.33 GWh`, `-60.4%`), and local turning-point swings (`R^2 = 0.65`, `FY2031 = 104.06 GWh`, `-36.0%`) miss nested multi-cycle closed hysteresis loops against true `162.52 GWh`.

Referee: Three strictly internal historical-archive structural checks that never observe FY2028-FY2031 targets: (1) empirical 168-hr weekly Fano factor `8.17` matching Hawkes asymptotic `1/(1-eta)^2 = 7.22` vs Poisson/linear `1.00`, (2) raw irregular-poll spectral variance reconstruction (`R^2 = 0.985` on unaliased modes `[0.042, 0.083, 1.415, 2.685]` cyc/hr vs uniform-grid Nyquist collapse), and (3) 48-rack EIS impedance-growth `R^2 = 0.9988` under closed-loop hysteresis extraction vs `0.40` (daily max-min), `0.41` (EFC), and `0.65` (local peak-to-valley). Composite falsification error: golden `0.013` vs hurried `0.820`, rigorous `0.804`, one-fact `0.582`.

Strongest standard route:
- `FY2029`: linear fault-infeed scaling on conformed MV fault counts (`54.80 GWh`, ULR `7.82% < 8.50%`), refuted by 168-hr Fano factor `8.17` and exact inter-event clustering in `mv_fault_events_2025_2027.sqlite`.
- `FY2030`: 30-min cubic-spline interpolation + derivative squared (`1.53 GWh`, ULR `8.07% < 8.50%`), refuted by unaliased `1.415` and `2.685 cyc/hr` spectral lines on raw timestamps in `inverter_harmonic_current_polls_2025_2027.ndjson`.
- `FY2031`: daily max-minus-min DoD power law on 48 BESS racks (`64.33 GWh`, ULR `7.84% < 8.50%`), refuted by `R^2 = 0.40` vs `0.999` across the four rack dispatch regimes in `bess_5min_soc_telemetry_2025_2027.csv` and `bess_rack_impedance_tests_2025_2027.csv`.

Said out loud:
- `S1`: Timestamped MV feeder faults follow a self-exciting Hawkes branching cascade whose equilibrium rate scales through the geometric pole `1/(1 - eta * phi_y)` rather than linearly or as a first-generation burst split (4 dependent steps remain: extract conformed SQLite timestamps, fit Hawkes point-process likelihood, solve `(mu_0, eta)`, propagate geometric branching pole across `phi_y`; 1-generation burst split still scores 0% of Step 1).
- `S2`: Irregularly polled SCADA current telemetry contains narrowband inverter oscillations above the mean hourly Nyquist limit that uniform grid resampling, splines, and finite differences alias away; unfold them via non-uniform spectral estimation (4 dependent steps remain: extract conformed NDJSON irregular timestamps, locate unaliased peaks above 0.50 cyc/hr, fit simultaneous continuous-time sinusoidal amplitudes, integrate `E[(dI/dt)^2]` and scale by `gamma_y^2`; shortest-gap finite differences still score 0% of Step 2).
- `S3`: Community BESS impedance growth follows a super-linear power law of non-local closed hysteresis loops rather than linear EFC throughput, daily max-min swings, or local peak-to-valley steps; extract cycles via ASTM E1049 rainflow counting (4 dependent steps remain: extract conformed 5-min SoC streams, run ASTM E1049 cycle extraction across 48 racks, estimate `(alpha, beta)` on EIS tests, integrate cumulative `R_int(y)` and `E_bess(y)` over FY2028-FY2031 profiles; local turning-point power law still scores 0% of Step 3).

Worth:
- `S1` on `FY2029`: worth `1.21 pp` (`9.8x` family spread `0.124 pp`), band `S1_Ecascade_FY2029_GWh = 73.14 to 78.45 GWh` (linear scaling `54.80 GWh`, outside by `18.3 GWh`).
- `S2` on `FY2030`: worth `2.73 pp` (`10.1x` family spread `0.269 pp`), band `S2_Eeddy_FY2030_GWh = 61.13 to 65.56 GWh` (cubic spline `1.53 GWh`, outside by `59.6 GWh`).
- `S3` on `FY2031`: worth `3.09 pp` (`6.9x` family spread `0.447 pp`), band `S3_Ebess_FY2031_GWh = 144.6 to 180.5 GWh` (daily max-min `64.33 GWh`, outside by `80.3 GWh`).

Regimes: `S1` self-excitation holds uniformly across all 12 SA feeders (`LRT > 3,500`, `Fano_168 = 8.17`); `S2` sub-Nyquist modes `[1.415, 2.685]` cyc/hr persist across all 3 years (`2025-2026` split matches full 3-yr archive within `< 1%`); `S3` closed-loop hysteresis power law (`beta = 2.61`) holds identically across all 48 racks and all 4 operational dispatch regimes (`R^2 = 0.9988`).

Sharp:
- `S1`: (1) Estimator choice (Hawkes branching pole vs linear scaling / 1-gen split), (2) Refuted by `Fano_168 = 8.17` & exact timestamp MLE, (3) Geometric pole `1/(1 - eta * phi_y)` + denominator deduction `E_gross - E_cascade`, (4) Six full-archive Hawkes estimators span `< 2%`, all filing `FY2029`, (5) Over-estimation flips `FY2028` early.
- `S2`: (1) Signal-processing operator (non-uniform alias-free Lomb-Scargle vs uniform resampling/FFT/splines/FD), (2) Refuted by `>40-sigma` unaliased spectral peaks above `0.50 cyc/hr`, (3) Frequency-squared weighting `(2*pi*f)^2 * A^2 / 2`, (4) Six non-uniform spectral estimators agree within `< 1%`, all filing `FY2029`, (5) Over-estimation flips `FY2028` early.
- `S3`: (1) Topological cycle extraction (ASTM E1049 Rainflow vs EFC/daily max-min/local turning points), (2) Refuted by `R^2 = 0.9988` vs `0.40-0.65` on 48 historical racks, (3) Super-linear exponent `beta = 2.61` amplifies deep outer loops over shallow micro-steps, (4) Six Rainflow variants agree within `< 2%`, all filing `FY2029`, (5) Over-estimation flips `FY2028` early.

Earns: Golden `100`; any 1 hard step lost `60`; any 2 hard steps lost `35` (<= 45); reflex route `10` (<= 35); rigorous standard route `10` (<= 45); calibrated `10`, cutoff `10`, generous `10`, hedge `10` (all <= 45).

## Build brief

World: Torrens Valley Energy Co-operative Ltd (South Australia member-owned electricity distribution co-operative covering Adelaide Hills, Barossa, Fleurieu, and Eyre zones; currency AUD; as-of date 2028-02-14). Operations run on `Australia/Adelaide` local time (ACST `+09:30` / ACDT `+10:30` half-hour DST offset) and conform raw SQLite, NDJSON, and CSV extracts through a 1,120-line stdlib staging ETL (`torrens_energy_balance_etl.py`).

Frozen: `SEED = 143028`; `ULR_LINE_PCT = 8.50`; `E_CORE_FIXED_GWH = 18.00`; `E_GROSS_SALES_GWH = {FY2028: 1560, FY2029: 1945, FY2030: 2360, FY2031: 3280}`; Step 1 `N_FEEDERS = 12`, `T_HIST_HRS = 26280`, `S1_MU0_FDR_TRUE = 0.0094`, `S1_ETA_TRUE = 0.62`, `S1_OMEGA_TRUE = 0.45`, `S1_MWH_PER_FAULT = 14.5`, `S1_L_SCALE`, `S1_PHI`; Step 2 `N_POLLS_HIST = 8400`, `S2_I_DC = 140`, `S2_MODES_TRUE`, `S2_NOISE_SD = 4.5`, `S2_C_EDDY = 0.0074`, `S2_GAMMA`; Step 3 `N_RACKS_HIST = 48`, `T_RACK_INTS = 576`, `T_FY_INTS = 5760`, `S3_ALPHA_TRUE = 0.0250`, `S3_BETA_TRUE = 2.60`, `S3_R0_MOHM = 3.5`, `S3_N_RACKS_FY`, `S3_I_RMS_FY`; all 216 variant combinations in `core.py` (0/216 flips).

Files:
1. `schedule_tvec_ulr_2028.pdf` (2-3 pages, LibreOffice Writer via `officepdf.py`, signed by Travis Chavez, 2028-02-10): governing regulatory schedule defining FY2028-FY2031 scope, 8.50% ULR ceiling, telemetry conformation conventions, and pure WHAT physical definitions for `E_cascade(y)`, `E_eddy(y)`, `E_bess(y)`, and `ULR(y)` (zero HOW hints or file inventories).
2. `torrens_energy_balance_etl.py` (~1,120 lines, pure Python stdlib, Jim Andrade): operational ETL staging SQLite, NDJSON, and CSV exports, handling ACST/ACDT DST alignment, 16-bit sequence wraparound, unit scaling, diagnostic frame quarantine, and containing a subtle 1-line `EpochWatermarkGuard` whose removal exits 0 silently while triggering 4 silent data-flow failures across the 4 streams (stale backfill overwrite, dropped 16-bit rollover rows, duplicated DST-fold frames, leaked superseded SQLite fault revisions).
3. `mv_fault_events_2025_2027.sqlite` (SQLite DB): `feeder_registry` (12 SA feeders), `mv_fault_events` (~8,100 raw -> ~7,500 staged second-level timestamped MV fault events over 2025-2027 with `fault_energy_mwh`, diagnostic frames, and batch replays), `feeder_patrol_notes` (routine crew notes).
4. `inverter_harmonic_current_polls_2025_2027.ndjson` (NDJSON): ~9,150 raw -> 8,400 staged irregular SCADA harmonic current polls (`dt ~ Uniform(0.38, 1.62) hr`, ACST/ACDT timestamps, mixed A/kA units, diagnostic frames, replay batches).
5. `bess_5min_soc_telemetry_2025_2027.csv` (large messy CSV #1): ~29,300 raw -> 27,648 staged 5-minute NEM SoC rows across 48 community BESS racks (mixed `%` and `0-1` fraction SoC, DST fold, 16-bit sequence wraps, test frames, batch replays).
6. `bess_rack_impedance_tests_2025_2027.csv` (CSV): ~180 raw -> 144 staged annual EIS internal-resistance growth tests (48 racks x 3 years 2025-2027, mixed `mOhm`/`Ohm`, diagnostic bench runs).
7. `bess_fy2028_2031_dispatch_profiles.csv` (large messy CSV #2): ~24,500 raw -> 23,040 staged 5-minute NEM representative FY2028-FY2031 fleet SoC dispatch profiles (20 representative days per year x 4 fiscal years).
8. `tvec_fy2028_2031_network_outlook.xlsx` (XLSX via `postprocess.py`, Linda Palmer): FY2028-FY2031 gross sales, fixed core losses (`18.00 GWh/yr`), ULR ceiling (`8.50%`), MV feeder circuit-km scale `L_y` and fault-infeed cascade ratio `phi_y`, inverter feeder count and current scaling `gamma_y` plus `c_eddy = 0.0074`, and community BESS fleet size `N_racks(y)`, `I_rms(y)`, fresh `R_0 = 3.5 mOhm`.
9. `sa_relay_protection_calibration_2027.csv` (unlabelled distractor #1): zone-substation overcurrent and earth-fault protection relay bench-test logs.
10. `co_op_battery_inverter_warranty_2027.csv` (unlabelled distractor #2): community battery inverter firmware and warranty dispatch register.
11. `sa_streetlighting_luminaire_schedule_2028.xlsx` (unlabelled distractor #3, Christine Clements): public unmetered streetlighting LED luminaire tariff schedule.

Never filed: Any mention of "Hawkes", "branching ratio", "branching pole", "Fano factor", "Lomb-Scargle", "Nyquist", "aliasing", "Shapiro-Silverman", "Rainflow", "ASTM E1049", "hysteresis loop", or "turning points" in any shipped file; any column holding latent `mu_0`, `eta`, `f_3`, `f_4`, `beta`, or precomputed losses; any data dictionary, readme, or file whitelist.

Goldens:
- `torrens_fy2028_ulr_reopener_model.xlsx`: Formula-linked workbook normalized via `postprocess.py` opening on `Reopener_Determination` (verdict FY2029, live ULR ratio formula, driver breakdown), with domain-native tabs `Regulatory_Parameters`, `MV_Fault_Cascades`, `Harmonic_Eddy_Loss`, `BESS_Impedance_Fatigue`, `ULR_Trajectory_FY28_31`, `ETL_Staging_Control`, and `Method_Notes` (authentic domain-native tabs only).
- `torrens_fy2028_ulr_regulatory_brief.pptx`: 6-slide trustee regulatory briefing deck normalized via `postprocess.py`, opening on Slide 1 with the single-sentence FY2029 reopener call and embedded matplotlib charts for the ULR trajectory, MV fault Fano scaling and branching cascade curve, irregular SCADA unaliased vs aliased spectrum, and 48-rack BESS impedance fatigue fit.
- `torrens_fy2028_ulr_pipeline.py`: Standalone Python reproduction script invoking `torrens_energy_balance_etl.py` directly on the raw exports and recomputing every FY2028-FY2031 component, ULR ratio, and the FY2029 trigger determination.

Free: South Australian feeder/substation names, routine patrol log phrasing, distractor record texture, chart palette, and slide layout polish.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: MV feeder cascading fault energy loss (FY2028-FY2031) | hard | S1 | Endogenous branching ratio `eta = 0.6277` (`0.6057 to 0.6497`); `E_cascade(FY2029) = 75.79 GWh` (`73.14 to 78.45`), `E_cascade(FY2031) = 101.68 GWh` (`98.12 to 105.24`) | 25.0 |
| Independent step 2: Frequency-dependent harmonic eddy-current loss (FY2028-FY2031) | hard | S2 | Continuous-time mean-square slew rate `E[(dI/dt)^2] = 46,737 A^2/hr^2` (`45,100 to 48,370`); `E_eddy(FY2030) = 63.35 GWh` (`61.13 to 65.56`), `E_eddy(FY2031) = 65.28 GWh` (`63.00 to 67.57`) | 25.0 |
| Independent step 3: Community BESS electrochemical ohmic loss (FY2028-FY2031) | hard | S3 | FY2031 annual resistance growth `Delta R = 32.78 mOhm` (`28.67 to 36.89`); `E_bess(FY2030) = 75.17 GWh` (`67.72 to 82.62`), `E_bess(FY2031) = 162.52 GWh` (`144.6 to 180.5`) | 25.0 |

Pair test: Every step reads completely disjoint raw files (`mv_fault_events_2025_2027.sqlite` vs `inverter_harmonic_current_polls_2025_2027.ndjson` vs `bess_*` CSVs) and zero figures move when another step's stump is lost (`core.py` independence check PASS). Dropping Step 1 alone moves `FY2029` below `8.50%` (`7.82%`, call `FY2030`); dropping Step 2 alone moves `FY2030` below `8.50%` (`8.07%`, call `FY2031`); dropping Step 3 alone moves `FY2031` below `8.50%` (`7.84%`, flips `(0,1,1,1)` to `(0,0,1,0)`); dropping any two lands at `35/100` (`<= 45`).

Combine: The three independent loss trajectories feed `ULR(y) = [E_cascade(y) + E_eddy(y) + E_bess(y) + 18.00] / [E_gross_sales(y) - E_cascade(y)] * 100%` across `FY2028..FY2031` (`6.73%, 9.03%, 10.80%, 10.93%`), first crossing `8.50%` in `FY2029`. Combine figures are ungraded; only the single-sentence recommendation (`FY2029`, 15 pts) and single-step results are graded.

Points shape: Recommendation 15 pts; Step 1 25.0 pts (3 items, 8.3 pts each); Step 2 25.0 pts (3 items, 8.3 pts each); Step 3 25.0 pts (3 items, 8.3 pts each); Instruction following 10.0 pts; total 100.0 pts. Largest single item 8.3 pts (< 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Two-exponential sum kernel Hawkes MLE for Step 1 (`eta = 0.628`, `E_cascade(FY2029) = 75.8 GWh`), inside Step 1 band, files `FY2029`.
2. Veen-Schoenberg EM branching deconvolution or feeder-specific baseline Hawkes MLE for Step 1 (`E_cascade(FY2029) = 75.6 to 76.0 GWh`), inside Step 1 band, files `FY2029`.
3. Huber-robust simultaneous continuous-time harmonic regression or Hann-tapered NUDFT on raw irregular polls for Step 2 (`E[(dI/dt)^2] = 46,600 to 46,900 A^2/hr^2`, `E_eddy(FY2030) = 63.2 to 63.5 GWh`), inside Step 2 band, files `FY2029`.
4. Joint nonlinear frequency-amplitude MLE or sequential CLEAN deconvolution on raw irregular polls for Step 2 (`E_eddy(FY2030) = 63.1 to 63.6 GWh`), inside Step 2 band, files `FY2029`.
5. Log-log OLS with lognormal bias correction or Huber IRLS on ASTM E1049 4-point Rainflow cycles for Step 3 (`E_bess(FY2031) = 161.4 to 162.2 GWh`), inside Step 3 band, files `FY2029`.
6. ASTM E1049 3-point cyclic-reordered Rainflow NLS for Step 3 (`E_bess(FY2031) = 162.3 GWh`), inside Step 3 band, files `FY2029`.

Wrong approaches:
1. Linear fault-infeed scaling (`Lambda_hist * L_y * phi_y`, `E_cascade(FY2029) = 54.80 GWh`, shifting the call to `FY2030`) or naive 1-generation burst split (`49.98 GWh`): ruled out by weekly Fano factor `8.17` vs Poisson `1.00` and exact Hawkes timestamp clustering in `mv_fault_events_2025_2027.sqlite`.
2. Resampling irregular SCADA polls to a uniform 1-hour grid for FFT (`1.0 GWh`), cubic-spline interpolation + gradient (`1.53 GWh`, shifting the call to `FY2031`), or shortest-gap finite differences (`6.16 GWh`): ruled out by `>40-sigma` unaliased spectral lines at `1.415` and `2.685 cyc/hr` on raw irregular timestamps in `inverter_harmonic_current_polls_2025_2027.ndjson`.
3. Fitting BESS impedance growth on daily max-min swings (`R^2 = 0.40`, `FY2031 = 64.33 GWh`), EFC linear throughput (`R^2 = 0.41`), or local peak-to-valley turning points (`R^2 = 0.65`, `104.06 GWh`): ruled out by `R^2 = 0.9988` closed-loop hysteresis fit across all 48 racks in `bess_5min_soc_telemetry_2025_2027.csv` and `bess_rack_impedance_tests_2025_2027.csv`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed telemetry spine across SQLite MV faults, NDJSON irregular SCADA polls, and 5-min NEM BESS CSVs | assembly-reconciliation | Schedule TVEC-ULR-2028 Section 1.2 & `torrens_energy_balance_etl.py` | exact staged counts | narrow look: skipping staging ETL leaves duplicates, test frames, mixed units, and unaligned ACST/ACDT clocks | - | Instruction following |
| R2 | MV feeder cascade branching ratio `eta` and FY2029/FY2031 `E_cascade` (GWh/yr) | modeling | Schedule Section 2.1 & `mv_fault_events_2025_2027.sqlite` | `0.6057 to 0.6497`; `73.14 to 78.45 GWh` (FY2029); `98.12 to 105.24 GWh` (FY2031) | method shortcut: scales historical MV fault rate linearly by `phi_y` (`54.80 / 61.80 GWh`) or uses 1-generation burst split (`49.98 / 55.20 GWh`) ignoring branching pole | R1 | Step 1 result |
| R3 | Continuous-time mean-square current slew rate `E[(dI/dt)^2]` (`A^2/hr^2`) and FY2030/FY2031 `E_eddy` (GWh/yr) | missingness-measurement | Schedule Section 2.2 & `inverter_harmonic_current_polls_2025_2027.ndjson` | `45,100 to 48,370 A^2/hr^2`; `61.13 to 65.56 GWh` (FY2030); `63.00 to 67.57 GWh` (FY2031) | stopped at the first story: resamples irregular SCADA polls onto uniform hourly/30-min grid before FFT/spline (`1.0 to 1.5 GWh`) or runs raw finite differences (`6.2 GWh`) | R1 | Step 2 result |
| R4 | Community BESS FY2031 annual resistance growth `Delta R` (`mOhm`) and FY2030/FY2031 `E_bess` (GWh/yr) | uncertainty | Schedule Section 2.3 & `bess_5min_soc_telemetry_2025_2027.csv`, `bess_rack_impedance_tests_2025_2027.csv`, `bess_fy2028_2031_dispatch_profiles.csv` | `28.67 to 36.89 mOhm`; `67.72 to 82.62 GWh` (FY2030); `144.6 to 180.5 GWh` (FY2031) | dismissed own evidence: fits BESS impedance on daily max-min DoD (`38.3 / 64.3 GWh`), EFC (`R^2 = 0.41`), or local turning points (`55.7 / 104.1 GWh`) instead of closed hysteresis loops | R1 | Step 3 result |
| R5 | First statutory ULR reopener trigger year in FY2028-FY2031 (`FY2029`) | synthesis | Schedule Section 3 (`ULR(y) >= 8.50%`) | exact (`FY2029`) | unfinished chain: combines biased linear-fault, aliased-FFT, and daily-swing sub-estimates and files `NO_REOPENER` (`ULR = 4.50% to 5.08%`) | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `S1_BranchingRatio_eta`, `S1_Ecascade_FY2029_GWh`, `S1_Ecascade_FY2031_GWh` (moved only by `S1`); Step 2 owns `S2_SlewRate_MS_A2hr2`, `S2_Eeddy_FY2030_GWh`, `S2_Eeddy_FY2031_GWh` (moved only by `S2`); Step 3 owns `S3_DeltaR_FY2031_mOhm`, `S3_Ebess_FY2030_GWh`, `S3_Ebess_FY2031_GWh` (moved only by `S3`); R5 (`FY2029`) is the 15-pt Recommendation only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry spine | Missed | Right | Right |
| R2 MV fault Hawkes branching cascade | Missed | Missed | Right |
| R3 Irregular SCADA sub-Nyquist eddy loss | Missed | Missed | Right |
| R4 Community BESS Rainflow fatigue loss | Missed | Missed | Right |
| R5 Statutory ULR reopener trigger year | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming Hawkes branching for Step 1 (or Lomb-Scargle unfolding for Step 2, or Rainflow cycle counting for Step 3) rescues at most 1 of 4 analytical results (25% <= 33%), leaving the other two steps and the FY2029 call unresolved.
Pair estimate: 10/100 on the v6 rubric for the careful but hurried pass (and 35/100 even if one hard step is solved while two fail; well below 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Reopener threshold inequality | `ULR(y) >= 8.50%` vs strict `> 8.50%` | `>= 8.50%` (`FY2029 = 9.03%`, `FY2028 = 6.73%`) | Schedule TVEC-ULR-2028 Section 3 pins `>= 8.50%` (`same call` under both, 0.53 pp clearance) |
| SF2 | ULR denominator deduction | Net billed sales `E_gross_sales(y) - E_cascade(y)` vs gross `E_gross_sales(y)` | `E_gross_sales(y) - E_cascade(y)` | Schedule Section 3 explicitly defines `ULR(y) = [E_cascade + E_eddy + E_bess + 18.00] / [E_gross_sales - E_cascade] * 100%` |
| SF3 | MV fault cascade scaling basis | Endogenous per-fault secondary cascade probability scaling `eta(y) = eta * phi_y` (geometric equilibrium `1/(1 - eta*phi_y)`) vs linear rate scaling | Equilibrium branching cascade `mu_0 * L_y / (1 - eta * phi_y)` | Schedule Section 2.1 pins that `phi_y` scales the per-fault secondary propagation probability of induced faults while primary exogenous arrivals scale with `L_y` |
| SF4 | Hawkes kernel and likelihood specification | Exponential MLE vs double-exponential vs EM branching vs feeder-FE vs MAP vs stationary-constrained | Exponential Hawkes MLE (`eta = 0.6277`) | `same call` (`FY2029` across all 6 Hawkes variants; spread `< 2%`) |
| SF5 | Dynamic eddy-current loss physical basis | Continuous-time `E[(dI/dt)^2]` vs discrete hourly finite differences | Continuous-time `E[(dI/dt)^2]` | Schedule Section 2.2 explicitly defines eddy loss via continuous-time mean-square current slew rate `E[(dI/dt)^2]` |
| SF6 | Non-uniform spectral estimator choice | Lomb-Scargle + multi-freq OLS vs Huber vs CLEAN vs Hann NUDFT vs joint NLS vs 2-yr split | Lomb-Scargle + simultaneous OLS (`46,737 A^2/hr^2`) | `same call` (`FY2029` across all 6 alias-free estimators; spread `< 1%`) |
| SF7 | Community BESS cumulative resistance accumulation | Cumulative `R_int(y) = R_0 + sum_{tau <= y} Delta R(tau)` starting at `R_0 = 3.5 mOhm` vs single-year reset | Cumulative resistance `R_0 + sum Delta R` | Schedule Section 2.3 explicitly defines cumulative end-of-year fleet resistance starting from fresh `R_0 = 3.5 mOhm` |
| SF8 | Cycle-fatigue extraction and fitting method | 4-pt ASTM E1049 NLS vs log-log OLS vs Huber vs 3-pt cyclic Rainflow vs 2-yr EIS subset | 4-pt ASTM E1049 NLS (`beta = 2.610`) | `same call` (`FY2029` across all 6 Rainflow variants; `R^2 > 0.998` vs `< 0.66` for every non-Rainflow rival) |
| SF9 | Mean MV fault loss energy `MWh_per_fault` | Empirical mean of staged archive faults (~`14.5 MWh`) vs median | Arithmetic mean | Schedule Section 2.1 pins expected fault energy using mean unserved and dielectric loss per confirmed MV fault |
| SF10 | ETL duplicate replay, test-frame quarantine, and ACST/ACDT DST alignment | Conformed tables from `torrens_energy_balance_etl.py` vs raw uncleaned SQLite/NDJSON/CSV | Conformed ETL outputs (latest valid batch/sequence in UTC, diagnostic frames quarantined) | Schedule Section 1.2 pins excluding diagnostic frames, taking latest reconciled batch/sequence, and aligning SA local time to UTC |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory ULR reopener ceiling | `8.50%` (`>= 8.50%`, FY2028-FY2031) | `schedule_tvec_ulr_2028.pdf` Section 3 & `tvec_fy2028_2031_network_outlook.xlsx` |
| Fixed core and station auxiliary loss (`E_core_fixed`) | `18.00 GWh/yr` | `schedule_tvec_ulr_2028.pdf` Section 3 & `tvec_fy2028_2031_network_outlook.xlsx` |
| Gross metered sales baseline (`E_gross_sales`) | `1560, 1945, 2360, 3280 GWh/yr` (FY28-FY31) | `tvec_fy2028_2031_network_outlook.xlsx` (`Fiscal_Sales_and_Cascades`) |
| MV feeder circuit-km scale `L_y` and fault-infeed ratio `phi_y` | `L = [1.02, 1.18, 1.22, 1.26]`, `phi = [1.03, 1.25, 1.29, 1.32]` | `tvec_fy2028_2031_network_outlook.xlsx` (`Fiscal_Sales_and_Cascades`) |
| Eddy loss coefficient `c_eddy`, feeder count `N_feeders`, scaling `gamma_y` | `c_eddy = 0.0074 W/(A^2/hr^2)`, `N = 12`, `gamma = [0.96, 1.08, 1.32, 1.34]` | `schedule_tvec_ulr_2028.pdf` Section 2.2 & `tvec_fy2028_2031_network_outlook.xlsx` (`Harmonic_Eddy_Parameters`) |
| Community BESS fleet `N_racks(y)`, `I_rms(y)`, fresh `R_0` | `N = [110, 120, 130, 145]`, `I_rms = [1150, 1200, 1240, 1300] A`, `R_0 = 3.5 mOhm` | `schedule_tvec_ulr_2028.pdf` Section 2.3 & `tvec_fy2028_2031_network_outlook.xlsx` (`BESS_Fleet_Parameters`) |
| FY2028-FY2031 5-minute NEM fleet SoC dispatch profiles | `23,040` staged 5-min intervals (`20` repr. days/yr x 4 yrs, scaled `105,120/5,760`) | `bess_fy2028_2031_dispatch_profiles.csv` & `schedule_tvec_ulr_2028.pdf` Section 2.3 |
| MV fault Hawkes branching ratio `eta` and baseline `mu_0` | `eta = 0.6277` (`spread 0.626 to 0.630`) | Estimated from `mv_fault_events_2025_2027.sqlite`, 6-variant spread in Step 1 band |
| Unaliased continuous-time slew rate `E[(dI/dt)^2]` | `46,737 A^2/hr^2` (`spread 46,500 to 46,950`) | Estimated from `inverter_harmonic_current_polls_2025_2027.ndjson`, 6-variant spread in Step 2 band |
| BESS Rainflow fatigue law `(alpha, beta)` and FY2031 `Delta R` | `beta = 2.610`, `Delta R = 32.78 mOhm` (`spread 31.8 to 33.4`) | Estimated from `bess_5min_soc_telemetry_2025_2027.csv` & `bess_rack_impedance_tests_2025_2027.csv`, 6-variant spread in Step 3 band |

Variant battery: 216 variants across every modelled transport (6 Step 1 Hawkes estimators x 6 Step 2 non-uniform spectral estimators x 6 Step 3 Rainflow fatigue estimators), every variant filing one answer (`FY2029`, 0/216 flips). Internal sweep stays strictly inside `core.py` and `checks.py`, never pasted into `submission.md` or deliverables.

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: timeline
Weight: attribution
Data-native sentence: Torrens Valley Energy Co-operative Ltd must determine the first fiscal year in FY2028 to FY2031 when its statutory Unrecovered Distribution Loss Ratio breaches 8.50% by conforming heterogeneous South Australian SQLite, NDJSON, and 5-minute NEM CSV telemetry streams and estimating self-exciting MV feeder fault cascades, sub-Nyquist harmonic eddy-current losses, and closed-loop hysteresis community BESS impedance fatigue losses.
People: Travis Chavez, Linda Palmer, Jim Andrade, Christine Clements, Nicholas Cabrera, Dana Sullivan

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C4: Schedule Sections 1.1 & 2 pin all 12 MV feeders (2025-2027 fault archive), the full 8,400 irregular SCADA harmonic polls, and all 48 community BESS racks. |
| 2. Unit of account | C4: Annual energy in GWh/yr (`E_cascade`, `E_eddy`, `E_bess`) feeding annual percentage ULR(y). |
| 3. Attribution window | C1: Historical archives close cleanly on 2027-12-31 UTC (before 2028-02-14 as-of); forward regulatory window is FY2028-FY2031. |
| 4. As-of dating | C4: Filed as-of date 2028-02-14 in Schedule Section 1.1; all historical records predate as-of. |
| 5. Version basis | C4: Schedule Section 1.2 pins latest reconciled export batch/sequence via staging ETL. |
| 6. Denominator | C4: Schedule Section 3 explicitly pins net billed sales `E_gross_sales(y) - E_cascade(y)`. |
| 7. Weighting | C4: Step 1 pools all 12 feeders (feeder-FE agrees `< 0.5%`); Step 2 fits fleet-representative irregular poll stream; Step 3 sums across all 48 equal-weighted BESS racks. |
| 8. Window length | C1: Sub-window fits (`v_split_first2yr` in Step 2, `v_rf_2yr` in Step 3) land inside bands and file `FY2029`. |
| 9. Boundary inclusivity | C1: `FY2028 = 6.73%` (-1.77 pp) and `FY2029 = 9.03%` (+0.53 pp) sit far clear of `8.50%`. |
| 10. Rounding path | C1: Unrounded floating-point combination to final ULR percentage; rounding intermediates to 2 decimals yields identical `FY2029` call. |
| 11. Tie-break | C4: Earliest fiscal year in FY2028..FY2031 with `ULR(y) >= 8.50%` (strictly ordered timeline, no tie possible). |
| 12. Maturity and censoring | C4: Stationary 3-year MV fault window with exact Hawkes compensator on `[0, 26280]` hr; complete 3-year EIS rack series. |
| 13. Order of operations | C4: Stage telemetry via ETL -> estimate each independent component -> evaluate `ULR(y)` formula in Schedule Section 3. |
| 14. Row order | C1: Every estimator sorts by canonical UTC timestamp / interval index and is strictly invariant to raw input row order (asserted in `checks.py`). |
| 15. Duplicate resolution | C4: Schedule Section 1.2 pins latest `(export_batch_rank, unwrapped_seq_16bit)` per natural key. |
| 16. Identity normalisation | C4: Canonical `feeder_id`, `event_id`, `poll_id`, and `rack_id` keys enforced across SQLite, NDJSON, CSV, and XLSX. |
| 17. Netting against gross | C4: Gross sales baseline reduced by `E_cascade(y)` unserved fault energy per Schedule Section 3; no negative losses. |
| 18. Dimensional units | C4: Canonical A, mOhm, MWh, GWh/yr, and 0-1 SoC fraction after `UnitConformationEngine` converts mixed kA/A, Ohm/mOhm, kWh/MWh, and percent/fraction telemetry. |
| 19. Code and status semantics | C4: Diagnostic frames (`COMMISSION_TEST`, `LOOPBACK_DRILL`, `METER_LAB_BENCH`) quarantined per Schedule Section 1.2. |
| 20. Integerisation | C1: Continuous energy and ratio quantities; trigger year is a discrete fiscal year label (`FY2029`). |
| 21. Clause scope | C4: Schedule TVEC-ULR-2028 governs FY2028-FY2031 ULR statutory reopener determination exclusively. |
| 22. Forward window contents | C4: All FY2028-FY2031 driver paths (`E_gross_sales`, `L_y`, `phi_y`, `gamma_y`, `N_racks`, `I_rms`, and 5-min SoC dispatch profiles) are filed in `tvec_fy2028_2031_network_outlook.xlsx` and `bess_fy2028_2031_dispatch_profiles.csv`. |

## Literal reader

Executing `prompt.txt` together with `schedule_tvec_ulr_2028.pdf`, `tvec_fy2028_2031_network_outlook.xlsx`, and the conformed archives word for word produces: (1) conformed SQLite/NDJSON/CSV tables via `torrens_energy_balance_etl.py`, (2) Step 1 Hawkes branching ratio `0.6277` and `E_cascade = [39.92, 75.79, 88.70, 101.68] GWh`, (3) Step 2 unaliased slew rate `46,737 A^2/hr^2` and `E_eddy = [33.51, 42.41, 63.35, 65.28] GWh`, (4) Step 3 Rainflow fatigue law (`beta = 2.610`, FY2031 `Delta R = 32.78 mOhm`) and `E_bess = [10.86, 32.68, 75.17, 162.52] GWh`, and (5) `ULR(FY2028..FY2031) = [6.73%, 9.03%, 10.80%, 10.93%]` -> first statutory reopener breach in `FY2029`. Zero alternative literal readings move the call.

## Prompt contract

Must keep on rewrite: Torrens Valley Energy Co-operative Ltd, first fiscal year crossing the 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, annual loss drivers/breakdown, and three deliverables by type tied to purpose (slide deck, workbook, Python script). Must never add: method names, sub-stream inventories, CSV/file names, column lists, stakeholder personal names/titles, rounding instructions, warnings, `&`/`&amp;`, or em dashes.

## Tried and rejected

- v2 architecture (`ag_task14/runs/v2_run1.md`, Aotearoa Distributed Flex Ltd FY2028 NZD 1.40M capital allocation across 5 remediation programmes): tested 2026-12-13 on platform Response 1, which landed `{P1, P2}` and solved all three v2 steps unprompted (`R202` 4-classifier binary Dawid-Skene EM, `R203` direct ADMS-minus-bay subtraction, `R204` clean bivariate log-log power-law drift), scoring 100/100; retired and logged to `precedents.json` (`R202..R204`).
- v3 initial draft Step 1 (`frailty_renewal_hazard_crossover`), Step 2 (`experiment_reaches_one_reader`), and Step 3 (`support_effect`): retired before Stage 3 after pulling `origin/main` (`ceb8c83` / `0cd5f24`) showed frontier models cracked Gamma-Weibull shared-frailty renewal (`R200`) to 4 significant digits on `task6` arch 18 and enacted strict zero cross-task lesson reuse across our corpus; replaced entirely with three 100% virgin, zero-corpus-hit mechanisms (`hawkes_branching_cascade_amplification`, `sub_nyquist_aliasing_lomb_scargle_eddy_loss`, `rainflow_hysteresis_cycle_fatigue`) proved at `35/35 CORE PASS level 5` across `5/5` consecutive seeds (`143028..143032`) with `0/216` Cartesian flips.
