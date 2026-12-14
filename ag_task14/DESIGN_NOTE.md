# ag_task14: Torrens Valley Energy Co-operative Ltd FY2028-FY2031 Unrecovered Distribution Loss Ratio Statutory Reopener Trigger

## Stump core

```
=== ag_task14 v4 (Torrens Valley Energy Co-operative Ltd) seed=144028 ===
First Reopener Year: FY2029 | Cartesian flips: 0/216
  FY2028: golden= 7.46% truth= 7.49% | dropS1= 6.58% dropS2= 5.28% dropS3= 7.27% rig= 4.16%
  FY2029: golden= 9.02% truth= 9.06% | dropS1= 7.88% dropS2= 6.92% dropS3= 7.80% rig= 4.41%
  FY2030: golden=10.05% truth=10.09% | dropS1= 8.99% dropS2= 7.60% dropS3= 7.77% rig= 4.01%
  FY2031: golden=10.76% truth=10.79% | dropS1= 9.76% dropS2= 8.86% dropS3= 6.80% rig= 3.60%
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| FY2028 | 8.5 | 7.456 | 0.0429 | 4.159 | 3.141 | 4.159 | forced |
| FY2029 | 8.5 | 9.020 | 0.0553 | 4.415 | 3.034 | 4.415 | S1 |
| FY2030 | 8.5 | 10.05 | 0.0556 | 4.012 | 2.687 | 4.012 | S2 |
| FY2031 | 8.5 | 10.76 | 0.0553 | 3.596 | 2.362 | 3.596 | S3 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Tau_OU_min | 1 | 9.984 | 9.48 to 10.49 | moves | - | - | lost |
| S1_Econd_FY2029_GWh | 1 | 73.87 | 71.28 to 76.45 | moves | - | - | lost |
| S1_Econd_FY2031_GWh | 1 | 106.9 | 103.1 to 110.6 | moves | - | - | lost |
| S2_SlewRate_MS_A2hr2 | 2 | 47829 | 46155 to 49503 | - | moves | - | lost |
| S2_Eeddy_FY2030_GWh | 2 | 64.83 | 62.56 to 67.10 | - | moves | - | lost |
| S2_Eeddy_FY2031_GWh | 2 | 66.81 | 64.47 to 69.15 | - | moves | - | lost |
| S3_MeanIN2_FY2031_A2 | 3 | 84050 | 81108 to 86992 | - | - | moves | lost |
| S3_Eneutral_FY2029_GWh | 3 | 34.27 | 33.07 to 35.47 | - | - | moves | lost |
| S3_Eneutral_FY2031_GWh | 3 | 145.8 | 140.7 to 150.9 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (FY2029) | 100 |
| 1 lost alone | wrong (FY2030) | 60 |
| 2 lost alone | wrong (FY2031) | 60 |
| 3 lost alone | wrong (NO_REOPENER) | 60 |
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

CORE PASS level 5 ag_task14 (5/5 consecutive seeds 144028 to 144032 pass with 0/216 Cartesian flips).

Unobserved part: The decision quantity is the first fiscal year in FY2028 to FY2031 when Torrens Valley Energy Co-operative Ltd breaches its 8.50% statutory Unrecovered Distribution Loss Ratio (ULR) reopener ceiling, defined by the non-linear injected-energy ratio `ULR(y) = E_loss(y) / [E_billed_sales(y) + E_loss(y)] * 100%` where `E_loss(y) = E_cond(y) + E_eddy(y) + E_neutral(y) + 18.00`. Three physical telemetry-acquisition inverse quantities are never tabulated or pre-computed in any file: (1) the true continuous-time instantaneous current variance `sigma_f^2` attenuated inside uniform 15-minute SCADA integrating-meter block averages by the Vanmarcke boxcar factor `gamma(Delta/tau) = 0.6424` (`E_cond(y)`), (2) the true continuous-time current slew power `E[(dI/dt)^2]` carried by narrowband inverter and VFD oscillation modes sitting above the 0.50 cyc/hr mean hourly SCADA Nyquist limit (`E_eddy(y)`), and (3) the unrecorded three-phase electrical wiring partition `{A, B, C}` of 48 single-phase laterals that governs 120-degree complex phasor cancellation in the substation neutral-bond return current `I_N(t)` (`E_neutral(y)`).

Instruments:
- `mv_feeder_15min_current_2025_2027.csv`: 72,000 conformed uniform 15-minute SCADA integrating-register feeder current averages across 12 rural MV feeder trunks (6,000 intervals per feeder). Blind spot: squaring the 15-minute interval means directly (`50.51 GWh` in FY2029, `-31.6%`; `72.19 GWh` in FY2031, `-32.5%`), rolling up to 60-minute hourly averages (`33.3 GWh`), or linearly extrapolating 15m/30m rollup variance to `Delta = 0` (`62.68 GWh` in FY2029, `-15.1%`) all understate continuous-time Joule heating relative to the exact `73.87 / 106.88 GWh` Vanmarcke OU deconvolution.
- `inverter_harmonic_current_polls_2025_2027.ndjson`: 8,400 conformed irregular SCADA harmonic current polls (`dt ~ Uniform(0.38, 1.62) hr`, mean `1.00 hr`, mean Nyquist `0.50 cyc/hr`). Blind spot: sub-Nyquist 24h+12h diurnal fitting (`82.3 A^2/hr^2`, `0.11 GWh` in FY2030, empirically proven `0/25` on v3 Response 1), uniform 1-hour resampling plus FFT (`0.69 GWh`), 30-minute cubic-spline analytic differentiation (`1.51 GWh`), or shortest-gap finite differences (`5.80 GWh`) all alias away or sinc-attenuate the `1.415` and `2.685 cyc/hr` modes against true `64.83 GWh`.
- `lateral_hourly_current_2025_2027.csv`, `substation_neutral_ct_2025_2027.sqlite`, and `lateral_fy2028_2031_profiles.csv`: 48 single-phase laterals across `T = 480` synchronized hourly snapshots (4 seasonal 5-day campaigns, 23,040 long-format rows) paired with scalar substation neutral-bond CT readings `I_N(t)` and FY2028-FY2031 lateral forecast profiles (18,432 rows). Blind spot: because historical phase counts are balanced (16/16/16) and the unstructured quadratic dimension `M(M+1)/2 = 1,176` strictly exceeds `T = 480`, proportional `sum(I_m^2)` scaling, random 1/3 phase splits, diagonal `I_m + I_m^2` OLS (`R^2 = 0.262`, `9.45 GWh` in FY2029, `-72.4%`), full 1,176-feature degree-2 CV Ridge (`val R^2 = 0.341`, `24.27 GWh` in FY2029, `-29.2%`), and random-start discrete phase coordinate descent (`acc ~ 40%`, `R^2 < -1.0`) all fail against rank-2 complex phasor matrix sensing (`48/48 = 100.0%`, `R^2 = 0.9958`, `34.27 / 145.78 GWh`).

Referee: Three strictly internal historical-archive structural checks that never observe FY2028-FY2031 targets: (1) empirical 15-minute detrended positive-MA ARMA(1,1) autocorrelation signature (`rho_1 = 0.418`, `rho_2 / rho_1 = 0.223 < rho_1`, Whittle likelihood beating discrete `AR(1)` by `2*DeltaLL = 642.3` and smoother `Matern-3/2` by `162.9`), (2) raw irregular-poll spectral variance reconstruction (`R^2 = 0.9825` on unaliased continuous-refined modes `[0.0417, 0.0833, 1.4150, 2.6850]` cyc/hr vs `0.7109` below 0.50 cyc/hr), and (3) 48-lateral historical substation neutral-CT `I_N^2` variance explained (`R^2 = 0.9958` under rank-2 120-degree phasor factorization vs `0.262` diagonal OLS and `0.341` degree-2 CV Ridge). Composite falsification error: golden `0.0038` vs hurried `1.07`, rigorous `0.671`, one-fact `0.568`.

Strongest standard route:
- `FY2029`: direct 15-minute conformed interval squaring `sum R_f * I_bar^2` (`50.51 GWh`, ULR `7.73% < 8.50%`), refuted by the positive-MA block-integration ARMA(1,1) autocorrelation signature (`2*DeltaLL = 642.3` vs `AR(1)` and `162.9` vs `Matern-3/2`) in `mv_feeder_15min_current_2025_2027.csv`.
- `FY2030`: 30-min cubic-spline interpolation + derivative squared (`1.51 GWh`, ULR `7.44% < 8.50%`), refuted by `>40-sigma` unaliased `1.415` and `2.685 cyc/hr` spectral lines on raw timestamps in `inverter_harmonic_current_polls_2025_2027.ndjson`.
- `FY2031`: diagonal `I_m + I_m^2` OLS on 48 laterals (`12.71 GWh`, ULR `6.59% < 8.50%`, and `FY2029 = 7.66% < 8.50%`), refuted by `R^2 = 0.262` vs `0.9958` on historical `substation_neutral_ct_2025_2027.sqlite`.

Said out loud:
- `S1`: Uniform 15-minute SCADA integrating-meter block averages attenuate instantaneous Ornstein-Uhlenbeck cloud-ramp current variance by the Vanmarcke factor `gamma(Delta/tau)`, leaving a positive-MA ARMA(1,1) autocorrelation signature that direct 15-min squaring and linear rollup extrapolation both miss (4 dependent steps remain: detrend 12 feeder 15-min series, verify positive-MA block-integration likelihood over AR(1)/Matern-3/2, invert `u = Delta/tau` via ARMA(1,1) or Whittle MLE, and deconvolve instantaneous `sigma_f^2 / gamma(u)` into `E_cond(y)`; linear 15m/30m extrapolation still scores 0% of Step 1).
- `S2`: Irregularly polled SCADA current telemetry contains narrowband inverter oscillations above the mean hourly Nyquist limit that sub-Nyquist scans, uniform FFT, splines, and short-gap finite differences alias away; unfold them via non-uniform spectral estimation with continuous sub-grid refinement (4 dependent steps remain: extract conformed NDJSON irregular timestamps, locate and refine unaliased peaks above 0.50 cyc/hr, fit simultaneous continuous-time sinusoidal amplitudes, integrate `E[(dI/dt)^2]` and scale by `gamma_y^2`; shortest-gap finite differences still score 0% of Step 2).
- `S3`: Unlabelled single-phase lateral currents combine as 120-degree complex phasors into the scalar substation neutral-bond CT current squared with quadratic dimension 1,176 exceeding `T = 480`; balanced phase splits, diagonal OLS, degree-2 Ridge, and greedy discrete flips all fail without continuous rank-2 phasor matrix sensing (4 dependent steps remain: join 23,040 conformed lateral rows to 480 SQLite NCT readings, solve continuous rank-2 Burer-Monteiro or Wirtinger matrix sensing, round and polish 48 vectors to 120-degree phase equivalence classes, and evaluate FY2028-FY2031 forecast profiles through the recovered phasor matrix; full degree-2 CV Ridge still scores 0% of Step 3).

Worth:
- `S1` on `FY2029`: worth `1.24 pp` (`20.5x` family spread `0.0604 pp`), band `S1_Econd_FY2029_GWh = 71.28 to 76.45 GWh` (direct 15-min `50.51 GWh`, outside by `20.8 GWh`; linear 15m/30m `62.68 GWh`, outside by `8.6 GWh`).
- `S2` on `FY2030`: worth `2.66 pp` (`42.9x` family spread `0.0620 pp`), band `S2_Eeddy_FY2030_GWh = 62.56 to 67.10 GWh` (cubic spline `1.51 GWh`, outside by `61.1 GWh`; short-gap FD `5.80 GWh`, outside by `56.8 GWh`).
- `S3` on `FY2031`: worth `4.29 pp` (`68.5x` family spread `0.0626 pp`), band `S3_Eneutral_FY2031_GWh = 140.7 to 150.9 GWh` (diagonal OLS `12.71 GWh`, outside by `128.0 GWh`; degree-2 CV Ridge `96.37 GWh`, outside by `44.3 GWh`).

Regimes: `S1` Vanmarcke OU correlation time `tau = 10.0 min` holds uniformly across all 12 SA rural feeders (pooled and per-feeder separate OU inversion agree within `< 0.4%`); `S2` super-Nyquist modes `[1.415, 2.685]` cyc/hr persist across all 3 years (`2025-2026` split matches full 3-yr archive within `< 0.5%`); `S3` 48-lateral 120-degree phase wiring holds identically across all 4 seasonal campaigns (3-season 360-hour split recovers exact `48/48 = 100.0%` partition).

Sharp:
- `S1`: (1) Continuous-time integrating-filter deconvolution (Vanmarcke OU ARMA(1,1)/Whittle vs direct 15-min squaring/linear rollup), (2) Refuted by `2*DeltaLL = 642.3` vs `AR(1)` and `162.9` vs `Matern-3/2`, (3) Boxcar attenuation `gamma(1.50) = 0.6424` removes 35.8% of fluctuating Joule variance, (4) Six OU inverse estimators span `< 1.5%`, all filing `FY2029`, (5) Over-correction flips `FY2028` early.
- `S2`: (1) Signal-processing operator (non-uniform alias-free Lomb-Scargle + continuous sub-grid refinement vs sub-Nyquist/uniform FFT/splines/FD), (2) Refuted by `>40-sigma` unaliased spectral peaks above `0.50 cyc/hr` lifting `R^2` from `0.7109` to `0.9825`, (3) Frequency-squared weighting `(2*pi*f)^2 * A^2 / 2`, (4) Six non-uniform spectral estimators agree within `< 0.5%`, all filing `FY2029`, (5) Over-estimation flips `FY2028` early.
- `S3`: (1) Rank-2 complex phasor matrix sensing (Burer-Monteiro / Wirtinger Flow vs balanced splits / diagonal OLS / underdetermined degree-2 Ridge / greedy discrete flips), (2) Refuted by `R^2 = 0.9958` vs `0.262-0.341` on historical neutral CT, (3) 120-degree vector cancellation turns asymmetric PV export vs EV draw into `I_N^2` explosion, (4) Six rank-2 matrix-sensing routes (including unsnapped continuous BM and 360-hour split) all recover `48/48` and agree within `< 0.4%`, all filing `FY2029`, (5) Over-polarization flips `FY2028` early.

Earns: Golden `100`; any 1 hard step lost `60`; any 2 hard steps lost `35` (<= 45); reflex route `10` (<= 35); rigorous standard route `10` (<= 45); calibrated `10`, cutoff `10`, generous `10`, hedge `10` (all <= 45).

## Build brief

World: Torrens Valley Energy Co-operative Ltd (South Australia member-owned electricity distribution co-operative covering Adelaide Hills, Barossa, Fleurieu, and Eyre zones; currency AUD; as-of date 2028-02-14). Operations run on `Australia/Adelaide` local time (ACST `+09:30` / ACDT `+10:30` half-hour DST offset) and conform raw CSV, NDJSON, and SQLite extracts through a 1,450+ line stdlib staging ETL (`torrens_energy_balance_etl.py`).

Frozen: `SEED = 144028`; `ULR_LINE_PCT = 8.50`; `E_CORE_FIXED_GWH = 18.00`; `E_BILLED_SALES_GWH = {FY2028: 1350, FY2029: 1710, FY2030: 2150, FY2031: 2800}`; Step 1 `N_FEEDERS = 12`, `S1_N_INTS_PER_FDR = 6000`, `S1_DELTA_MIN = 15.0`, `S1_TAU_TRUE_MIN = 10.0`, `S1_L_SCALE`, `S1_KAPPA`; Step 2 `N_POLLS_HIST = 8400`, `S2_I_DC = 140`, `S2_MODES_TRUE`, `S2_NOISE_SD = 4.5`, `S2_C_EDDY = 0.0074`, `S2_GAMMA`; Step 3 `S3_M_LATERALS = 48`, `S3_T_HIST_HRS = 480`, `S3_T_FY_HRS = 96`, `S3_NOISE_SD_AMPS = 1.8`, `S3_R_NEUTRAL_ZONE_OHM = 16.5`; all 216 variant combinations in `core.py` (0/216 flips).

Files:
1. `schedule_tvec_ulr_2028.pdf` (2-3 pages, LibreOffice Writer via `officepdf.py`, signed by Travis Chavez, 2028-02-10): governing regulatory schedule defining FY2028-FY2031 scope, 8.50% ULR ceiling, telemetry conformation conventions, and pure WHAT physical definitions for `E_cond(y)`, `E_eddy(y)`, `E_neutral(y)`, and `ULR(y)` (zero HOW hints, zero parametric model formulas, zero file inventories).
2. `torrens_energy_balance_etl.py` (~1,450+ lines, pure Python stdlib, Jim Andrade): operational ETL staging CSV, NDJSON, and SQLite exports, handling ACST/ACDT DST alignment, 16-bit sequence wraparound, mixed A/kA/mA unit scaling, diagnostic frame quarantine, and containing a subtle 1-line `EpochWatermarkGuard` whose removal exits 0 silently while triggering 4 silent data-flow failures across the 4 conformed streams (stale backfill overwrite, dropped 16-bit rollover rows, duplicated DST-fold frames, leaked superseded SQLite neutral-CT revisions).
3. `mv_feeder_15min_current_2025_2027.csv` (large messy CSV #1): ~75,600 raw -> 72,000 staged uniform 15-minute SCADA integrating-meter block-averaged feeder current records across 12 rural MV feeders (mixed A/kA units, ACST/ACDT timestamps with April autumn fold, 16-bit sequence wraps, diagnostic bench frames, R1-BF backfill replays).
4. `inverter_harmonic_current_polls_2025_2027.ndjson` (NDJSON): ~9,032 raw -> 8,400 staged irregular SCADA harmonic current polls (`dt ~ Uniform(0.38, 1.62) hr`, ACST/ACDT timestamps, mixed A/kA units, diagnostic frames, same-quarter R1-BF replay backfills).
5. `lateral_hourly_current_2025_2027.csv` (large messy CSV #2): ~24,250 raw -> 23,040 staged long-format hourly currents across 48 unlabelled-phase single-phase laterals (`LAT_01..LAT_48`) over 4 seasonal 5-day synchronized campaigns (480 hours; mixed A/mA units, 16-bit sequence wraps, diagnostic frames, batch replays).
6. `substation_neutral_ct_2025_2027.sqlite` (SQLite DB): `lateral_registry` (48 laterals with feeder zone and meter ID, zero phase labels), `substation_neutral_ct` (~560 raw -> 480 staged synchronized hourly scalar neutral-bond CT readings `neutral_current_amps`, diagnostic frames, superseded batch revisions), `substation_patrol_notes` (routine crew logs).
7. `lateral_fy2028_2031_profiles.csv` (CSV): ~19,400 raw -> 18,432 staged hourly FY2028-FY2031 forecast current profiles for all 48 laterals (4 representative seasonal 24-hour days = 96 forecast hours per FY x 4 fiscal years, mixed A/mA units, diagnostic frames, sequence wraps).
8. `tvec_fy2028_2031_network_outlook.xlsx` (XLSX via `postprocess.py`, Linda Palmer): FY2028-FY2031 net billed sales (`E_billed_sales`), fixed core losses (`18.00 GWh/yr`), ULR ceiling (`8.50%`), 12-feeder effective 3-phase conductor resistance `r_eff_3ph_ohm`, mean-load `L_y` and DER-volatility `kappa_y` factors, harmonic eddy parameters (`c_eddy = 0.0074`, `gamma_y`), and neutral-return zone resistance (`R_neutral_zone = 16.5 Ohm`, 12 zones).
9. `sa_relay_protection_calibration_2027.csv` (unlabelled distractor #1): zone-substation overcurrent and earth-fault protection relay bench-test logs.
10. `co_op_battery_inverter_warranty_2027.csv` (unlabelled distractor #2): community battery inverter firmware and warranty dispatch register.
11. `sa_streetlighting_luminaire_schedule_2028.xlsx` (unlabelled distractor #3, Christine Clements): public unmetered streetlighting LED luminaire tariff schedule.

Never filed: Any mention of "Vanmarcke", "Ornstein-Uhlenbeck", "ARMA(1,1)", "Whittle", "boxcar attenuation", "Lomb-Scargle", "Nyquist", "aliasing", "Shapiro-Silverman", "Burer-Monteiro", "Wirtinger", "rank-2 matrix sensing", "PhaseLift", or "120-degree rounding" in any shipped file; any column holding latent `tau`, `gamma`, `f_3`, `f_4`, true phase labels `{A, B, C}`, or precomputed losses; any data dictionary, readme, or file whitelist.

Goldens:
- `torrens_fy2028_ulr_reopener_model.xlsx`: Formula-linked workbook normalized via `postprocess.py` opening on `Reopener_Determination` (verdict FY2029, live ULR ratio formula, driver breakdown), with domain-native tabs `Regulatory_Parameters`, `Conductor_Joule_Loss`, `Harmonic_Eddy_Loss`, `Neutral_Return_Loss`, `ULR_Trajectory_FY28_31`, `ETL_Staging_Control`, and `Method_Notes` (authentic domain-native tabs only).
- `torrens_fy2028_ulr_regulatory_brief.pptx`: 6-slide trustee regulatory briefing deck normalized via `postprocess.py`, opening on Slide 1 with the single-sentence FY2029 reopener call and embedded matplotlib charts for the ULR trajectory, 15-minute Vanmarcke variance scaling and conductor Joule buildup, irregular SCADA unaliased vs aliased spectrum, and 48-lateral 3-phase neutral-CT phasor reconciliation.
- `torrens_fy2028_ulr_pipeline.py`: Standalone Python reproduction script invoking `torrens_energy_balance_etl.py` directly on the raw exports and recomputing every FY2028-FY2031 component, ULR ratio, and the FY2029 trigger determination.

Free: South Australian feeder/substation names, routine patrol log phrasing, distractor record texture, chart palette, and slide layout polish.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: MV feeder conductor Joule heating loss (FY2028-FY2031) | hard | S1 | Continuous-time correlation time `tau = 9.98 min` (`9.48 to 10.49 min`); `E_cond(FY2029) = 73.87 GWh` (`71.28 to 76.45`), `E_cond(FY2031) = 106.88 GWh` (`103.13 to 110.62`) | 25.0 |
| Independent step 2: Frequency-dependent harmonic eddy-current loss (FY2028-FY2031) | hard | S2 | Continuous-time mean-square slew rate `E[(dI/dt)^2] = 47,829.3 A^2/hr^2` (`46,155 to 49,503`); `E_eddy(FY2030) = 64.83 GWh` (`62.56 to 67.10`), `E_eddy(FY2031) = 66.81 GWh` (`64.47 to 69.15`) | 25.0 |
| Independent step 3: Three-phase neutral-return conductor loss (FY2028-FY2031) | hard | S3 | FY2031 mean-square neutral current `E[I_N^2] = 84,050 A^2` (`81,108 to 86,992`); `E_neutral(FY2029) = 34.27 GWh` (`33.07 to 35.47`), `E_neutral(FY2031) = 145.78 GWh` (`140.68 to 150.88`) | 25.0 |

Pair test: Every step reads completely disjoint raw files (`mv_feeder_15min_current_2025_2027.csv` vs `inverter_harmonic_current_polls_2025_2027.ndjson` vs `lateral_*` + `substation_neutral_ct_2025_2027.sqlite`) and zero figures move when another step's stump is lost (`core.py` independence check PASS). Dropping Step 1 alone moves `FY2029` below `8.50%` (`7.88%`, call `FY2030`); dropping Step 2 alone moves `FY2029` (`6.92%`) and `FY2030` (`7.60%`) below `8.50%` (call `FY2031`); dropping Step 3 alone moves all four years below `8.50%` (`FY2029 = 7.80%`, `FY2031 = 6.80%`, call `NO_REOPENER`); dropping any two lands at `35/100` (`<= 45`).

Combine: The three independent loss trajectories feed the non-linear injected-energy ratio `ULR(y) = E_loss(y) / [E_billed_sales(y) + E_loss(y)] * 100%` where `E_loss(y) = E_cond(y) + E_eddy(y) + E_neutral(y) + 18.00` across `FY2028..FY2031` (`7.46%, 9.02%, 10.05%, 10.76%`), first crossing `8.50%` in `FY2029`. Combine figures are ungraded; only the single-sentence recommendation (`FY2029`, 15 pts) and single-step results are graded.

Points shape: Recommendation 15 pts; Step 1 25.0 pts (3 items, 8.3 pts each); Step 2 25.0 pts (3 items, 8.3 pts each); Step 3 25.0 pts (3 items, 8.3 pts each); Instruction following 10.0 pts; total 100.0 pts. Largest single item 8.3 pts (< 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Whittle frequency-domain spectral MLE for block-averaged continuous-time OU current fluctuations in Step 1 (`tau = 9.98 min`, `E_cond(FY2029) = 73.87 GWh`, `FY2031 = 106.88 GWh`), inside Step 1 band, files `FY2029`.
2. Multi-scale Vanmarcke rollup variance-scaling NLS (`15m, 30m, 45m, 60m, 90m, 120m`) or per-feeder separate lag-1 OU autocorrelation inversion for Step 1 (`E_cond(FY2029) = 73.1 to 73.8 GWh`), inside Step 1 band, files `FY2029`.
3. Huber-robust simultaneous continuous-time harmonic regression or Hann-tapered WLS on refined irregular-poll modes for Step 2 (`E[(dI/dt)^2] = 47,755 to 47,760 A^2/hr^2`, `E_eddy(FY2030) = 64.73 GWh`), inside Step 2 band, files `FY2029`.
4. Sequential CLEAN deconvolution or simultaneous nonlinear multi-sinusoid MLE on raw irregular polls for Step 2 (`E_eddy(FY2030) = 64.55 to 64.83 GWh`), inside Step 2 band, files `FY2029`.
5. Amplitude-based Wirtinger Flow L-BFGS or Huber-robust amplitude matrix sensing with 120-degree phase rounding for Step 3 (recovers exact `48/48` phase partition, `E_neutral(FY2029) = 34.27 GWh`, `FY2031 = 145.78 GWh`), inside Step 3 band, files `FY2029`.
6. Continuous unsnapped rank-2 Burer-Monteiro factorization `U_bm` directly (without discrete 120-degree rounding) or 3-season 360-hour split-window matrix sensing for Step 3 (`E_neutral(FY2031) = 145.4 to 146.1 GWh`), inside Step 3 band, files `FY2029`.

Wrong approaches:
1. Integrating 15-minute block-averaged feeder currents directly (`E_cond(FY2029) = 50.51 GWh`, shifting the call to `FY2030`) or linearly extrapolating 15m/30m rollup variance (`62.68 GWh`, shifting the call to `FY2030`): ruled out by Schedule TVEC-ULR-2028 Section 2.1 (instantaneous continuous-time Joule dissipation) and the exact positive-MA ARMA(1,1) autocorrelation signature (`2*DeltaLL = 642.3` vs discrete `AR(1)`, `162.9` vs `Matern-3/2`).
2. Capping harmonic scans below 0.50 cyc/hr (`82.3 A^2/hr^2`, `0.11 GWh`), uniform 1-hour FFT (`0.69 GWh`), 30-min cubic-spline analytic differentiation (`1.51 GWh`, shifting the call to `FY2031`), or shortest-gap finite differences (`5.80 GWh`): ruled out by `>40-sigma` unaliased spectral lines at `1.415` and `2.685 cyc/hr` on raw irregular timestamps in `inverter_harmonic_current_polls_2025_2027.ndjson`.
3. Projecting neutral-return losses via balanced 1/3 phase splits, diagonal `I_m + I_m^2` OLS (`R^2 = 0.262`, `9.45 / 12.71 GWh`, shifting the call to `NO_REOPENER`), or underdetermined 1,176-feature degree-2 CV Ridge (`val R^2 = 0.341`, `24.27 / 96.37 GWh`, shifting the call to `FY2030`): ruled out by `R^2 = 0.9958` exact three-phase vector-sum reconciliation against `substation_neutral_ct_2025_2027.sqlite`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed telemetry spine across 15-min feeder CSV, irregular NDJSON polls, 48-lateral CSV, and neutral-CT SQLite | assembly-reconciliation | Schedule TVEC-ULR-2028 Section 1.2 & `torrens_energy_balance_etl.py` | exact staged counts | narrow look: skipping staging ETL leaves duplicates, test frames, mixed units, and unaligned ACST/ACDT clocks | - | Instruction following |
| R2 | MV feeder continuous-time fluctuation correlation time `tau` (min) and FY2029/FY2031 `E_cond` (GWh/yr) | modeling | Schedule Section 2.1 & `mv_feeder_15min_current_2025_2027.csv` | `9.48 to 10.49 min`; `71.28 to 76.45 GWh` (FY2029); `103.13 to 110.62 GWh` (FY2031) | method shortcut: integrates 15-min block averages directly (`50.51 / 72.19 GWh`) or linearly extrapolates 15m/30m variance (`62.68 / 90.26 GWh`) ignoring Vanmarcke boxcar attenuation | R1 | Step 1 result |
| R3 | Continuous-time mean-square current slew rate `E[(dI/dt)^2]` (`A^2/hr^2`) and FY2030/FY2031 `E_eddy` (GWh/yr) | missingness-measurement | Schedule Section 2.2 & `inverter_harmonic_current_polls_2025_2027.ndjson` | `46,155 to 49,503 A^2/hr^2`; `62.56 to 67.10 GWh` (FY2030); `64.47 to 69.15 GWh` (FY2031) | dismissed own evidence: stops below 0.50 cyc/hr Nyquist (`82.3 A^2/hr^2`), resamples to uniform hourly/30-min FFT/spline (`0.69 to 1.51 GWh`), or runs short-gap finite differences (`5.80 GWh`) | R1 | Step 2 result |
| R4 | Three-phase FY2031 mean-square neutral current `E[I_N^2]` (`A^2`) and FY2029/FY2031 `E_neutral` (GWh/yr) | uncertainty | Schedule Section 2.3 & `lateral_hourly_current_2025_2027.csv`, `substation_neutral_ct_2025_2027.sqlite`, `lateral_fy2028_2031_profiles.csv` | `81,108 to 86,992 A^2`; `33.07 to 35.47 GWh` (FY2029); `140.68 to 150.88 GWh` (FY2031) | self-confirming check: assumes balanced 1/3 phase splits, diagonal OLS (`R^2 = 0.262`, `9.45 / 12.71 GWh`), or underdetermined degree-2 CV Ridge (`24.27 / 96.37 GWh`) instead of rank-2 phasor sensing | R1 | Step 3 result |
| R5 | First statutory ULR reopener trigger year in FY2028-FY2031 (`FY2029`) | synthesis | Schedule Section 3 (`ULR(y) >= 8.50%`) | exact (`FY2029`) | unfinished chain: combines biased 15-min block, aliased-harmonic, and diagonal-neutral sub-estimates and files `NO_REOPENER` (`ULR = 3.60% to 4.41%`) | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `S1_Tau_OU_min`, `S1_Econd_FY2029_GWh`, `S1_Econd_FY2031_GWh` (moved only by `S1`); Step 2 owns `S2_SlewRate_MS_A2hr2`, `S2_Eeddy_FY2030_GWh`, `S2_Eeddy_FY2031_GWh` (moved only by `S2`); Step 3 owns `S3_MeanIN2_FY2031_A2`, `S3_Eneutral_FY2029_GWh`, `S3_Eneutral_FY2031_GWh` (moved only by `S3`); R5 (`FY2029`) is the 15-pt Recommendation only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry spine | Missed | Right | Right |
| R2 MV feeder Vanmarcke OU conductor loss | Missed | Missed | Right |
| R3 Irregular SCADA sub-Nyquist eddy loss | Missed | Missed | Right |
| R4 Blind 3-phase phasor neutral-return loss | Missed | Missed | Right |
| R5 Statutory ULR reopener trigger year | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming Vanmarcke boxcar deconvolution for Step 1 (or Lomb-Scargle unfolding for Step 2, or rank-2 3-phase phasor matrix sensing for Step 3) rescues at most 1 of 4 analytical results (25% <= 33%), leaving the other two steps and the FY2029 call unresolved.
Pair estimate: 10/100 on the v6 rubric for the careful but hurried pass (and 35/100 even if one hard step is solved while two fail; well below 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Reopener threshold inequality | `ULR(y) >= 8.50%` vs strict `> 8.50%` | `>= 8.50%` (`FY2029 = 9.02%`, `FY2028 = 7.46%`) | Schedule TVEC-ULR-2028 Section 3 pins `>= 8.50%` (`same call` under both, 0.52 pp clearance) |
| SF2 | ULR denominator convention | Total network injected energy `E_billed_sales(y) + E_loss(y)` vs billed sales `E_billed_sales(y)` | Total injected energy `E_billed_sales(y) + E_loss(y)` | Schedule Section 3 explicitly defines `ULR(y) = E_loss(y) / [E_billed_sales(y) + E_loss(y)] * 100%` |
| SF3 | Conductor Joule heating physical basis | Continuous-time instantaneous `integral I_f(t)^2 dt` vs discrete 15-min block average `sum I_bar^2` | Continuous-time instantaneous `I_f(t)^2` | Schedule Section 2.1 explicitly states historian logs record 15-min interval-averaged current whereas conductor Joule dissipation integrates instantaneous `I_f(t)^2` continuously |
| SF4 | Continuous-time fluctuation deconvolution estimator | Exact OU ARMA(1,1) MLE vs Whittle spectral MLE vs MoM `rho_1` vs MoM `rho_2/rho_1` vs Vanmarcke rollup NLS vs per-feeder OU | Exact OU ARMA(1,1) MLE (`tau = 9.98 min`, `E_cond(FY2029) = 73.87 GWh`) | `same call` (`FY2029` across all 6 OU estimators; spread `< 1.5%`; `AR(1)` and `Matern-3/2` refuted by `2*DeltaLL = 642.3` and `162.9`) |
| SF5 | Dynamic eddy-current loss physical basis | Continuous-time `E[(dI/dt)^2]` vs discrete hourly finite differences | Continuous-time `E[(dI/dt)^2]` | Schedule Section 2.2 explicitly defines eddy loss via continuous-time mean-square current slew rate `E[(dI/dt)^2]` |
| SF6 | Non-uniform spectral estimator choice | Lomb-Scargle + continuous sub-grid variable-projection OLS vs Huber vs CLEAN vs Hann WLS vs joint NLS vs 2-yr split | Lomb-Scargle + continuous variable-projection OLS (`47,829.3 A^2/hr^2`) | `same call` (`FY2029` across all 6 alias-free estimators; spread `< 0.5%`) |
| SF7 | Three-phase neutral-return physical basis | 120-degree complex phasor vector sum of 48 single-phase laterals vs balanced 1/3 or diagonal `I_m^2` | 120-degree vector sum `I_N(h) = |sum u_m I_m(h)|` | Schedule Section 2.3 explicitly defines `I_N(h)` as the three-phase 120-degree vector-sum neutral-return current across the 48 single-phase laterals |
| SF8 | Rank-2 phasor sensing algorithm and rounding | Burer-Monteiro IN2 L-BFGS + 120-deg rounding vs Amplitude Wirtinger vs Huber Amplitude vs Unit-Norm Reg BM vs Unsnapped Continuous BM vs 360h split | Burer-Monteiro IN2 L-BFGS + 120-deg rounding (`48/48 = 100%`) | `same call` (`FY2029` across all 6 rank-2 matrix-sensing variants; unsnapped continuous BM agrees `< 0.4%`; diagonal OLS and deg-2 Ridge refuted by `R^2 = 0.26-0.34` vs `0.9958`) |
| SF9 | Step 1 diurnal detrending basis | 24h + 12h diurnal harmonic mean vs 96 quarter-hour slot means | 24h + 12h diurnal harmonic mean | `same call` (96-slot means agree within `1.5%` on `Var(X_bar)` and `0.9% to 1.2%` on `E_cond`, squarely inside the Step 1 band) |
| SF10 | ETL duplicate replay, test-frame quarantine, and ACST/ACDT DST alignment | Conformed tables from `torrens_energy_balance_etl.py` vs raw uncleaned CSV/NDJSON/SQLite | Conformed ETL outputs (latest valid batch/sequence in UTC, diagnostic frames quarantined) | Schedule Section 1.2 pins excluding diagnostic frames, taking latest reconciled batch/sequence, and aligning SA local time to UTC |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory ULR reopener ceiling | `8.50%` (`>= 8.50%`, FY2028-FY2031) | `schedule_tvec_ulr_2028.pdf` Section 3 & `tvec_fy2028_2031_network_outlook.xlsx` |
| Fixed core and station auxiliary loss (`E_core_fixed`) | `18.00 GWh/yr` | `schedule_tvec_ulr_2028.pdf` Section 3 & `tvec_fy2028_2031_network_outlook.xlsx` |
| Net annual billed metered sales (`E_billed_sales`) | `1350, 1710, 2150, 2800 GWh/yr` (FY28-FY31) | `schedule_tvec_ulr_2028.pdf` & `tvec_fy2028_2031_network_outlook.xlsx` (`Fiscal_Sales_and_Conductors`) |
| 12-feeder 3-phase effective resistance `r_eff_3ph_ohm`, mean scale `L_y`, DER volatility `kappa_y` | `r_eff` per feeder (`17.5-25.5 Ohm`), `L = [1.02, 1.08, 1.12, 1.16]`, `kappa = [0.98, 1.28, 1.40, 1.56]` | `tvec_fy2028_2031_network_outlook.xlsx` (`Fiscal_Sales_and_Conductors`, `Feeder_Asset_Register`) |
| Eddy loss coefficient `c_eddy`, feeder count `N_feeders`, scaling `gamma_y` | `c_eddy = 0.0074 kW/(A^2/hr^2)`, `N = 12`, `gamma = [0.96, 1.08, 1.32, 1.34]` | `schedule_tvec_ulr_2028.pdf` Section 2.2 & `tvec_fy2028_2031_network_outlook.xlsx` (`Harmonic_Eddy_Parameters`) |
| Neutral-return zone resistance `R_neutral_zone`, zone count `N_zones` | `R_neutral_zone = 16.5 Ohm`, `N_zones = 12` (fleet `198.0 Ohm`) | `schedule_tvec_ulr_2028.pdf` Section 2.3 & `tvec_fy2028_2031_network_outlook.xlsx` (`Neutral_Return_Parameters`) |
| FY2028-FY2031 48-lateral hourly forecast profiles | `18,432` staged rows (`96` seasonal forecast hours/yr x `48` laterals x `4` FYs) | `lateral_fy2028_2031_profiles.csv` & `schedule_tvec_ulr_2028.pdf` Section 2.3 |
| Continuous-time current correlation time `tau` and Vanmarcke factor `gamma(15m/tau)` | `tau = 9.98 min` (`spread 9.7 to 10.3 min`), `gamma = 0.6424` | Estimated from `mv_feeder_15min_current_2025_2027.csv`, 6-variant spread in Step 1 band |
| Unaliased continuous-time slew rate `E[(dI/dt)^2]` | `47,829.3 A^2/hr^2` (`spread 47,745 to 47,850`) | Estimated from `inverter_harmonic_current_polls_2025_2027.ndjson`, 6-variant spread in Step 2 band |
| Recovered 48-lateral 3-phase partition and FY2031 `E[I_N^2]` | `48/48` exact phase equivalence classes, `E[I_N^2](FY2031) = 84,050 A^2` | Estimated from `lateral_hourly_current_2025_2027.csv` & `substation_neutral_ct_2025_2027.sqlite`, 6-variant spread in Step 3 band |

Variant battery: 216 variants across every modelled transport (6 Step 1 Vanmarcke OU deconvolution estimators x 6 Step 2 non-uniform spectral estimators x 6 Step 3 rank-2 complex phasor matrix-sensing estimators), every variant filing one answer (`FY2029`, 0/216 flips). Internal sweep stays strictly inside `core.py` and `checks.py`, never pasted into `submission.md` or deliverables.

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: timeline
Weight: hard-to-measure
Data-native sentence: Torrens Valley Energy Co-operative Ltd must determine the first fiscal year in FY2028 to FY2031 when its statutory Unrecovered Distribution Loss Ratio breaches 8.50% by conforming heterogeneous South Australian CSV, NDJSON, and SQLite telemetry streams and inverting 15-minute SCADA integrating-meter boxcar attenuation, super-Nyquist irregular-poll spectral aliasing, and blind 48-lateral three-phase phasor connectivity from scalar neutral-bond current readings.
People: Travis Chavez, Linda Palmer, Jim Andrade, Christine Clements, Nicholas Cabrera, Dana Sullivan

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C4: Schedule Sections 1.1 & 2 pin all 12 MV feeders (72,000 15-min intervals), all 8,400 irregular SCADA harmonic polls, and all 48 single-phase laterals across 480 synchronized NCT campaign hours. |
| 2. Unit of account | C4: Annual energy in GWh/yr (`E_cond`, `E_eddy`, `E_neutral`) feeding annual percentage `ULR(y)`. |
| 3. Attribution window | C1: Historical archives close cleanly before 2028-02-14 as-of; forward regulatory window is FY2028-FY2031. |
| 4. As-of dating | C4: Filed as-of date 2028-02-14 in Schedule Section 1.1; all historical records predate as-of. |
| 5. Version basis | C4: Schedule Section 1.2 pins latest reconciled export batch/sequence via staging ETL. |
| 6. Denominator | C4: Schedule Section 3 explicitly pins total network injected energy `E_billed_sales(y) + E_loss(y)`. |
| 7. Weighting | C4: Step 1 weights each feeder by filed `r_eff_3ph_ohm` (pooled and per-feeder `tau` agree `< 0.4%`); Step 2 fits fleet-representative irregular poll stream; Step 3 averages `I_N(h)^2` equally across all 96 seasonal forecast hours per FY. |
| 8. Window length | C1: Sub-window fits (`v_split_first2yr` in Step 2, `v_split_360h` in Step 3) land inside bands and file `FY2029`. |
| 9. Boundary inclusivity | C1: `FY2028 = 7.46%` (-1.04 pp) and `FY2029 = 9.02%` (+0.52 pp) sit far clear of `8.50%`. |
| 10. Rounding path | C1: Unrounded floating-point combination to final ULR percentage; rounding intermediates to 2 decimals yields identical `FY2029` call. |
| 11. Tie-break | C4: Earliest fiscal year in FY2028..FY2031 with `ULR(y) >= 8.50%` (strictly ordered timeline, no tie possible). |
| 12. Maturity and censoring | C4: Complete stationary 15-min feeder blocks, complete 8,400 irregular harmonic polls, and complete 480-hour synchronized 48-lateral NCT blocks (zero open censoring). |
| 13. Order of operations | C4: Stage telemetry via ETL -> estimate each independent component -> evaluate `ULR(y)` formula in Schedule Section 3. |
| 14. Row order | C1: Every estimator sorts by canonical UTC timestamp / slot index and is strictly invariant to raw input row order (asserted in `checks.py`). |
| 15. Duplicate resolution | C4: Schedule Section 1.2 pins latest `(export_batch_rank, unwrapped_seq_16bit)` per natural key. |
| 16. Identity normalisation | C4: Canonical `feeder_id`, `poll_id`, `lateral_id`, and `campaign_hour_idx` keys enforced across CSV, NDJSON, SQLite, and XLSX. |
| 17. Netting against gross | C4: Total annual unrecovered loss divides total network energy injected `E_billed_sales(y) + E_loss(y)` per Schedule Section 3; no negative losses. |
| 18. Dimensional units | C4: Canonical A, Ohm, GWh/yr after `UnitConformationEngine` converts mixed kA/A and mA/A telemetry. |
| 19. Code and status semantics | C4: Diagnostic frames (`COMMISSION_TEST`, `LOOPBACK_DRILL`, `METER_LAB_BENCH`, `SIM_INJECT`, `CAL_CHECK_SKIP`) quarantined per Schedule Section 1.2. |
| 20. Integerisation | C1: Continuous energy and ratio quantities; trigger year is a discrete fiscal year label (`FY2029`). |
| 21. Clause scope | C4: Schedule TVEC-ULR-2028 governs FY2028-FY2031 ULR statutory reopener determination exclusively. |
| 22. Forward window contents | C4: All FY2028-FY2031 driver paths (`E_billed_sales`, `r_eff_3ph_ohm`, `L_y`, `kappa_y`, `gamma_y`, `R_neutral_zone`, and 48-lateral hourly forecast profiles) are filed in `tvec_fy2028_2031_network_outlook.xlsx` and `lateral_fy2028_2031_profiles.csv`. |

## Literal reader

Executing `prompt.txt` together with `schedule_tvec_ulr_2028.pdf`, `tvec_fy2028_2031_network_outlook.xlsx`, and the conformed archives word for word produces: (1) conformed CSV/NDJSON/SQLite tables via `torrens_energy_balance_etl.py`, (2) Step 1 Vanmarcke OU correlation time `9.98 min` and `E_cond = [45.92, 73.87, 87.33, 106.88] GWh`, (3) Step 2 unaliased continuous-time slew rate `47,829.3 A^2/hr^2` and `E_eddy = [34.29, 43.40, 64.83, 66.81] GWh`, (4) Step 3 exact 48-lateral 3-phase recovery (`E[I_N^2](FY2031) = 84,050 A^2`) and `E_neutral = [10.56, 34.27, 70.12, 145.78] GWh`, and (5) `ULR(FY2028..FY2031) = [7.46%, 9.02%, 10.05%, 10.76%]` -> first statutory reopener breach in `FY2029`. Zero alternative literal readings move the call.

## Prompt contract

Must keep on rewrite: Torrens Valley Energy Co-operative Ltd, first fiscal year crossing the 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, annual loss drivers/breakdown, and three deliverables by type tied to purpose (slide deck, workbook, Python script). Must never add: method names, sub-stream inventories, CSV/file names, column lists, stakeholder personal names/titles, rounding instructions, warnings, `&`/`&amp;`, or em dashes.

## Tried and rejected

- v2 architecture (`ag_task14/runs/v2_run1.md`, Aotearoa Distributed Flex Ltd FY2028 NZD 1.40M capital allocation across 5 remediation programmes): tested 2026-12-13 on platform Response 1, which landed `{P1, P2}` and solved all three v2 steps unprompted (`R203` 4-classifier binary Dawid-Skene EM, `R204` direct ADMS-minus-bay subtraction, `R205` clean bivariate log-log power-law drift), scoring 100/100; retired and logged to `precedents.json` (`R203..R205`).
- v3 initial draft Step 1 (`frailty_renewal_hazard_crossover`), Step 2 (`experiment_reaches_one_reader`), and Step 3 (`support_effect`): retired before Stage 3 after pulling `origin/main` (`ceb8c83` / `0cd5f24`) showed frontier models cracked Gamma-Weibull shared-frailty renewal (`R200`) to 4 significant digits on `task6` arch 18 and enacted strict zero cross-task lesson reuse across our corpus; replaced with virgin v3 mechanisms.
- v3 shipped architecture (`ag_task14/runs/v3_run1.md`, triage `ag_task14/runs/triage.md`): tested 2026-12-13 on platform Response 1, which missed the call (`OFF_CALL` `FY2031` vs golden `FY2029`) because Step 2 (`sub_nyquist_aliasing_lomb_scargle_eddy_loss`, logged as `L151`) completely stumped Response 1 (`0/25`, `82.26` vs `47,819.5 A^2/hr^2`, `-99.83%`, dismissing 93.93% super-Nyquist variance as white instrument noise), while Response 1 solved Step 1 (Hawkes MLE cued by Schedule `mu_0/(1-eta)`, logged as `R206`) and Step 3 (ASTM E1049 Rainflow via PyPI `rainflow`, logged as `R207`) unprompted, landing at 60/100 projected (`REDESIGN`). Upgraded to v4 retaining proven undefeated Step 2 and replacing Steps 1 and 3 with continuous-time Vanmarcke OU boxcar deconvolution (`block_integration_vanmarcke_ou_joule_loss`) and blind rank-2 complex 3-phase phasor matrix sensing (`blind_three_phase_phasor_factorization_neutral_loss`), proved at `CORE PASS level 5` across `5/5` consecutive seeds (`144028..144032`, `0/216` Cartesian flips) with zero parametric model formulas in the Schedule.
