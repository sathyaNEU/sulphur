# ag_task14: ERCOT Summer 2028 Bulk-System Resource Adequacy and NERC 13.75% Reference Margin Level Appraisal

## Stump core

```
GOLDEN SUMMARY: Disp=76279.3 MW, BTF=5334.6 MW, QueueAdd=21971.2 MW, Bat=26125.0 MW | NetPeakSol=1606.3 MW (ratio=5.54%), RTE=82.74%, BESS_Eff=51.57% | Peak90_10=98777 MW (Uplift=3741 MW, d24_25=+3618 MW) | EffSup=101971 MW -> PRM=+3.23%, Shortfall=+10.39 GW
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| PRM_2028_PCT | 0/7.5/13.75 | 3.23 | 2.33 | 96.67 | 106.3 | 26.87 | S1, S2 |
| SHORTFALL_VS_RML_GW | 0/6/14 | 10.39 | 2.41 | -75.53 | -80.36 | -12.4 | S3 |

| Run route | Call | PRM_2028_PCT | SHORTFALL_VS_RML_GW |
|---|---|---|---|
| cutoff | wrong | 56.36 | -38.82 |
| generous | wrong | -29.34 | 45.31 |
| hedge | wrong | 31.42 | -16.1 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1 | Step1 | 7.628e+04 | 7.529e+04 to 7.666e+04 | moves | - | - | lost |
| F2 | Step1 | 5335 | 5154 to 5501 | moves | - | - | lost |
| F3 | Step1 | 2.197e+04 | 1.319e+04 to 2.796e+04 | moves | - | - | lost |
| F4 | Step1 | 2.612e+04 | 2.311e+04 to 2.69e+04 | moves | - | - | lost |
| F5 | Step2 | 1606 | 1427 to 2355 | - | moves | - | lost |
| F6 | Step2 | 5.54 | 4.877 to 8.133 | - | moves | - | lost |
| F7 | Step2 | 82.74 | 82.55 to 83.7 | - | moves | - | lost |
| F8 | Step2 | 51.57 | 46.61 to 58.12 | - | moves | - | lost |
| F10 | Step3 | 3741 | 3300 to 4171 | - | - | moves | lost |
| F11 | Step3 | 3618 | 3333 to 3675 | - | - | moves | lost |
| F9 | Step3 | 9.878e+04 | 9.673e+04 to 1.003e+05 | - | - | moves | lost |
| F12 | other | 9.109e+04 | exact | - | - | - | earned |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 35 |
| cutoff run route | wrong | 29 |
| generous run route | wrong | 29 |
| hedge run route | wrong | 35 |

CORE PASS level 5  ag_task14 v14 (ERCOT Summer 2028 Bulk Resource Adequacy on Real Public EIA+NOAA Data)
```

Unobserved part: Summer 2028 ERCOT bulk-system planning reserve margin (`PRM_2028_PCT = +3.23%`, P10-P90 weather uncertainty range `+3.23%` to `+10.87%`, 50/50 normal weather `+7.30%`) and firm capacity shortfall against the 13.75% NERC Reference Margin Level (`SHORTFALL_VS_RML_GW = +10.39 GW`, P10-P90 weather uncertainty range `+2.65 GW` to `+10.39 GW`, 50/50 shortfall `+6.13 GW`), which no file observes because Summer 2028 has not occurred and combines three real unrecorded quantities: (a) how much existing and queued EIA-860M Texas capacity is truly grid-deliverable into ERCOT by June 2028 after non-storage behind-the-fence self-use and empirical interconnection attrition; (b) what fraction of ERCOT solar, wind, and short-duration utility-scale battery capacity actually delivers during post-sunset net-load peak risk hours; and (c) what Summer 2028 50/50 and 90/10 coincident peak load distribution emerges when structural load growth is separated from weather variability and replayed over 31 historical Texas summer weather years.

Instruments:
- Step 1 (`eia860m_oct2026_texas_region_generators.xlsx`, `eia923_2025_schedule7_source_disposition.xlsx`, `eia860_2024_proposed_generators_vintage.xlsx`): sees generator status, nameplate/net summer capacity, plant-level `Direct_Use` disposition, and the 2024 planned vintage. Blind spot if read raw: includes standby `(SB)` units (`82.4 MW`) and non-ERCOT Texas plants (`SWPP`/`EPE`), omits `5,334.6 MW` of non-storage behind-the-fence self-use across Industrial, Commercial, and IPP cogeneration facilities (while a blind Schedule 7 join mistakenly deducts wholesale battery charging losses recorded in `Direct_Use`), and counts `47,185.0 MW` of face-value planned queues that realize empirically at only `21,971.2 MW`. Read raw (`S1` dropped alone): `PRM = +17.40%` (`ADEQUATE / NO_PROCUREMENT`).
- Step 2 (`eia930_balance_jul_sep_2023_2026.csv`, `eia860_2025_schedule34_energy_storage.xlsx`, `eia923_2025_energy_storage_operations.xlsx`): sees 26,496 hourly balance rows across 2023-2026 (including the 2023-to-2024 EIA solar column rename and real federal typo `Solar witho Integrated Battery Storage (Adjusted)`), utility battery MWh/MW duration (`1.5512 hr` operable, `2.2575 hr` proposed, `1.7259 hr` blended), and storage charge/discharge operations (including mixed `BA/MWH` and hybrid `GT/WT/PV` rows). Blind spot if read raw: evaluating solar at midday gross demand peak (`HE 17.4`) yields `29,000.0 MW` (`86.1%` CF) instead of the `1,606.3 MW` (`5.54%` ratio) delivered at post-sunset net-load peak (`HE 20.9`), and crediting short-duration batteries at `100%` nameplate MW ignores chronological evening plateau energy exhaustion (`51.57%` peak-shaving effectiveness). Read raw (`S2` dropped alone): `PRM = +51.28%` (`ADEQUATE / NO_PROCUREMENT`).
- Step 3 (`eia930_subregion_jul_sep_2019_2026.csv`, `noaa_ghcn_texas_daily_1996_2026.csv`, `ercot_weather_zone_station_mapping.json`): sees 141,312 hourly demand rows across the 8 ERCOT weather zones (preserving 21 real missing intervals and the real `4,800 MW` East-zone telemetry spike on `2021-07-12 HE14`) plus 31 summers of NOAA daily TMAX/TMIN across 5 Texas airport stations (in tenths of degree C). Blind spot if read raw: flat Summer 2026 peak (`91,088 MW`) or raw annual peak trends miss `+3,618 MW` of 2024-to-2025 weather-normalized structural load growth (raw peaks fell `-1,682 MW` only because Summer 2025 was cooler) and omit the `+3,741 MW` 90/10 weather-tail uplift. Read raw (`S3` dropped alone, flat 2026): `PRM = +11.95%`, `Shortfall = +1.64 GW` (`MODERATE_DEFICIT / TARGETED_RFP`).

Referee: Cross-agency physical reconciliation on observed historical ERCOT outcomes (`observes_target: False`): comparing chronological water-filling battery peak-shaving effectiveness (`51.57%`) against observed 2026 Top-20 net-load peak battery dispatch fraction in `EIA-930 Balance` (`49.71%`, error `1.86 pp`), alongside observed 2024-to-2026 queue completion in `EIA-860M` and observed 2026 evening net-load solar collapse (`1,606.3 MW` vs `29,000.0 MW` midday). Rivals fail overwhelmingly: nameplate `100%` BESS is off by `50.3 pp`, gross-peak solar equivalent by `36.3 pp`, and face-value queue by `59.2 pp`.

Strongest standard route: A rigorous standard planning script that filters `ERCO` active `(OP)` minus retirements and `TS/U/V` queue (skipping Schedule 7 non-storage BTF), switches to evening net-load solar while leaving BESS at `100%` nameplate MW and unfiltered storage RTE (`209.76%`), and projects a raw linear 2019-2026 annual peak trend files `PRM = +26.87%`, `Shortfall = -12.40 GW` (`ADEQUATE / NO_PROCUREMENT`, rubric score `35/100`). Refuted directly by `eia923_2025_schedule7_source_disposition.xlsx` (showing `5,334.6 MW` industrial/IPP self-use), `eia930_balance_jul_sep_2023_2026.csv` (showing `49.71%` actual evening peak BESS dispatch), `eia923_2025_energy_storage_operations.xlsx` (showing hybrid `GT/WT/PV` rows distorting raw RTE above `200%`), and `noaa_ghcn_texas_daily_1996_2026.csv` (showing cool 2025 temperatures biasing raw annual trends).

Said out loud:
- S1: "Reconcile active ERCOT grid-deliverable capacity by deducting non-storage behind-the-fence Direct_Use from EIA-923 Schedule 7 and weighting planned queue additions by 2024-to-2026 empirical completion rates." Dependent steps still left: 4 (separate ERCO from SWPP/EPE and active OP from SB/retirements, join plant-level Schedule 7 Direct_Use strictly for non-storage plants to avoid penalizing wholesale battery charging losses, match 2024 EIA-860 proposed units to Oct 2026 EIA-860M status to estimate per-code empirical completion rates, and apply those rates across the June 2028 queue window by resource bucket).
- S2: "Measure intermittent coincidence during evening net-load peak hours and run chronological water-filling battery peak-shaving constrained by Schedule 3.4 fleet duration and EIA-923 BA/MWH round-trip efficiency." Dependent steps still left: 4 (reconcile the 2023-to-2024 EIA-930 solar schema rename and federal typo to reconstruct net load across 2023-2026, compute evening net-peak solar/wind coincidence vs gross peak, filter EIA-923 storage strictly to BA/MWH to compute empirical fleet RTE and join Schedule 3.4 MWh/MW fleet duration, and solve chronological daily water-filling storage peak-shaving over summer peak net-load plateaus).
- S3: "Clean and align the eight ERCOT weather zones to hourly coincident demand, estimate weather-normalized structural load growth with NOAA daily temperatures, and replay 31 weather years for 90/10 peak demand." Dependent steps still left: 4 (clean the 2021-07-12 East-zone telemetry spike and 21 real missing values before summing hourly coincident load, convert tenths-of-degree-C NOAA records and map stations to the 8 zones, estimate zone-level piecewise cooling-degree regressions with year fixed effects to uncover true 2024-to-2025 structural growth, and replay all 31 weather years 1996-2026 with hot-weekday residual resampling to extract 50/50 and 90/10 peak demand and P10-P90 uncertainty bounds).

Worth:
- S1 on `PRM_2028_PCT`: worth `14.17 pp` (`6.1x` family spread `2.33 pp`; band `+0.90%` to `+5.04%`).
- S2 on `PRM_2028_PCT`: worth `48.05 pp` (`20.6x` family spread `2.33 pp`; band `+0.90%` to `+5.04%`).
- S3 on `SHORTFALL_VS_RML_GW`: worth `8.75 GW` (`3.6x` family spread `2.41 GW`; band `8.60 GW` to `12.80 GW`).

Regimes: Second stump structure across three disjoint federal agency groups (`S1` on EIA-860M + EIA-923 Schedule 7 + EIA-860 2024; `S2` on EIA-930 Balance + EIA-860 Schedule 3.4 + EIA-923 Storage; `S3` on EIA-930 Subregion + NOAA GHCN-Daily). All 12 cross-step defensible variants (`PRM` in `[+0.90%, +5.04%]`, `Shortfall` in `[8.60, 12.80] GW`) and all 36 single-step variants (`PRM` in `[+0.99%, +4.78%]`, `Shortfall` in `[8.73, 12.60] GW`) stay strictly inside `SEVERE_DEFICIT` (`[0.0%, 7.5%)`) and `EMERGENCY_PROCUREMENT` (`[6.0, 14.0) GW`).

Sharp:
- S1 (who): (1) Failure class: cross-agency entity/status linkage shortcut (`L08`, `L11`); (2) Observable in pack: `eia923_2025_schedule7_source_disposition.xlsx` `Direct_Use` across non-storage vs wholesale battery plants and `eia860_2024_proposed_generators_vintage.xlsx` tracked into `eia860m_oct2026_texas_region_generators.xlsx`; (3) Two-sided: under-discounting flips to `ADEQUATE (+17.40%)`, over-discounting (`0%` queue + drop all Ind/Comm + deduct battery `Direct_Use`) flips to `CRITICAL_EMERGENCY (<0.0%)`; (4) One-fact catch check: filtering OP + retirements alone keeps `0%` of Step 1 and misses the call; (5) Distinct axis: `who` (deliverable supply universe).
- S2 (when): (1) Failure class: gross-peak vs net-load-peak risk definition and nameplate storage shortcut (`L08`, `L09`); (2) Observable in pack: `eia930_balance_jul_sep_2023_2026.csv` hourly solar/wind/battery profiles + `eia860_2025_schedule34_energy_storage.xlsx` + `eia923_2025_energy_storage_operations.xlsx`; (3) Two-sided: midday gross-peak solar + `100%` nameplate BESS flips to `ADEQUATE (+51.28%)`, zeroing intermittent/storage credit flips to `CRITICAL_EMERGENCY (<0.0%)`; (4) One-fact catch check: switching solar to evening net-peak while keeping `100%` nameplate BESS keeps `50%` of Step 2 and misses the call; (5) Distinct axis: `when` (chronological peak risk hour and storage plateau duration).
- S3 (against): (1) Failure class: weather-confounded raw peak trend and missing tail replay (`L01`, `L09`); (2) Observable in pack: `eia930_subregion_jul_sep_2019_2026.csv` + `noaa_ghcn_texas_daily_1996_2026.csv`; (3) Two-sided: flat 2026 peak flips to `MODERATE_DEFICIT (+11.95% / +1.64 GW)`, non-coincident extreme sum flips to `CRITICAL_EMERGENCY (<0.0%)`; (4) One-fact catch check: linear trend on raw peaks keeps `0%` of Step 3 and misses the call; (5) Distinct axis: `against` (reference weather-normalized 90/10 peak distribution).

Earns: Single hard step lost alone earns `60/100`; any two hard steps lost earn `35/100` (<= 45); fixing any single stump alone on the reflex route earns `35/100`; reflex route earns `10/100` (IF only); rigorous standard route earns `35/100`; cutoff run route earns `29/100`; generous run route earns `29/100`; hedge run route earns `35/100`.

## Build brief

World: Texas Bulk Reliability Planning Council (`TBRPC`), conducting its Summer 2028 ERCOT bulk-system resource adequacy appraisal as of December 15, 2026 (`as_of: 2026-12-15`) using 12 lossless official U.S. federal agency files (`EIA-860M`, `EIA-860`, `EIA-923`, `EIA-930 Balance`, `EIA-930 Subregion`, `EIA-861`, `NOAA GHCN-Daily`, `EPA eGRID`) plus one concise 2-page governance PDF (`ercot_summer2028_adequacy_terms_of_reference.pdf`) defining scope, the 13.75% NERC Reference Margin Level, adequacy and procurement bands, and the June 2028 commercial operation horizon (pure business WHAT; zero method hints and zero model-selection contest rules). Planning personnel named in the terms of reference (drawn via `guard.py names --geo US --n 6 --seed 202814`): Colton Herrera, Alejandro Simpson, David Scott, Christine Davis, Maria Taylor, Christopher Smith.

Frozen: All 12 real federal public files in `ag_task14/generator/public_sources/` (zero fabrication, zero alteration of underlying federal records), the exact core estimators and bands proved in `generator/core.py` (`CORE PASS level 5`), the 13.75% NERC RML, PRM bands (`<0.0%` `CRITICAL_EMERGENCY`, `[0.0%, 7.5%)` `SEVERE_DEFICIT`, `[7.5%, 13.75%)` `MODERATE_DEFICIT`, `>=13.75%` `ADEQUATE`), and shortfall procurement bands (`<=0.0 GW` `NO_PROCUREMENT`, `(0.0, 6.0)` `TARGETED_RFP`, `[6.0, 14.0)` `EMERGENCY_PROCUREMENT`, `>=14.0` `SYSTEM_EMERGENCY_INTERVENTION`).

Files:
1. `ercot_summer2028_adequacy_terms_of_reference.pdf` (2-page LibreOffice PDF via `officepdf.py`): pins scope (`ERCO` balancing authority, Summer 2028 July-September peak window, planned units scheduled through June 2028), the 13.75% NERC Reference Margin Level, PRM/shortfall adequacy bands, and deliverable specifications (zero analytical methods, zero contest rules).
2. `eia860m_oct2026_texas_region_generators.xlsx` (U.S. EIA-860M October 2026, TX/ERCO+SWPP+EPE across Operating, Planned, Retired, Canceled tabs; normalized via `postprocess.normalize_ooxml`).
3. `eia923_2025_schedule7_source_disposition.xlsx` (U.S. EIA-923 2025 Schedule 7 Source and Disposition, 1,193 rows TX/OK/LA/NM; preserves real `Direct_Use` on both industrial/IPP plants and wholesale batteries).
4. `eia860_2024_proposed_generators_vintage.xlsx` (U.S. EIA-860 2024 annual release, Plant + Proposed Generators sheets for 2024-to-2026 empirical queue realization tracking).
5. `eia930_balance_jul_sep_2023_2026.csv` (U.S. EIA-930 Hourly Balance, 26,496 rows, 74 cols; preserves genuine 2023-to-2024 solar schema evolution and real EIA typo `Solar witho Integrated Battery Storage (Adjusted)`).
6. `eia860_2025_schedule34_energy_storage.xlsx` (U.S. EIA-860 2025 Schedule 3.4 Energy Storage, 274 operable + 267 proposed Texas units with Nameplate Capacity MW and Nameplate Energy Capacity MWh).
7. `eia923_2025_energy_storage_operations.xlsx` (U.S. EIA-923 2025 Page 1 Energy Storage, 331 rows; preserves real mix of `BA/MWH` battery rows and co-located hybrid `GT/WT/PV` rows).
8. `eia930_subregion_jul_sep_2019_2026.csv` (U.S. EIA-930 Subregion Demand, 141,312 rows across all 8 ERCOT weather zones; preserves 21 real missing intervals and real `2021-07-12 HE14 EAST = 4,800 MW` spike).
9. `noaa_ghcn_texas_daily_1996_2026.csv` (NOAA NCEI GHCN-Daily, 14,075 daily Jul-Sep records across 5 Texas stations over 31 years in tenths of degree C).
10. `ercot_weather_zone_station_mapping.json` (2.2 KB weather-zone-to-NOAA-station mapping).
11. `eia861_2025_texas_distribution_reliability.xlsx` (unlabelled federal distractor: 129 rows of Texas utility IEEE SAIDI/SAIFI distribution reliability).
12. `eia861_2025_texas_retail_bills_pricing.xlsx` (unlabelled federal distractor: 62 average retail bill rows + 69 dynamic pricing rows).
13. `epa_egrid2023_ercot_emissions_summary.csv` (unlabelled federal distractor: 1,177 ERCOT plant emissions rows from EPA eGRID2023).

Never filed: Never write any data dictionary, README, manifest, notes sheet, or helper script naming behind-the-fence exclusions, battery Direct_Use charging losses, queue completion percentages, evening net-load vs midday gross peak, solar schema typo, water-filling storage dispatch, BA/MWH storage filter, telemetry spike date (`2021-07-12`), weather-normalized fixed effects, or any model-selection contest rule (`RMSE`, `BIC`, `CV`, holdout).

Goldens:
- `ercot_summer2028_adequacy_etl.py`: standalone runnable CLI Python ETL script (`--input-dir <dir> --out-dir <dir>`) that ingests the federal archive directly, executes all three independent steps, writes the CSV schedule and Excel workbook, and prints the Summer 2028 adequacy call and P10-P90 weather uncertainty range.
- `ercot_summer2028_adequacy_schedule.csv`: machine-readable Summer 2028 adequacy schedule carrying the certified call, P10/P50/P90/P95 weather-replay distribution, fleet supply decomposition, evening net-load intermittent and BESS effective contributions, and regional weather-zone totals.
- `ercot_summer2028_adequacy_appraisal.xlsx`: six authentic energy-planning tabs (`00 Executive Posture`, `01 Fleet & Queue`, `02 Net-Load & Storage`, `03 Weather & 90-10 Peak`, `04 Adequacy Balance`, `05 Regional Conformation`) normalized via `postprocess.normalize_ooxml(..., excel=True)` with live formulas, cached values, and shared strings.

Free: Authentic formatting, column layout, visual styling of the workbook and PDF terms of reference, and neutral operational phrasing in the governance PDF.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Cross-agency grid-deliverable fleet and multi-vintage empirical queue reconciliation | hard | S1 | 76,279.3 MW net dispatchable supply, 5,334.6 MW non-storage BTF deduction, 21,971.2 MW empirical queue additions, 26,125.0 MW projected battery net summer capability | 25.0 |
| Independent step 2: Evening net-load coincidence and chronological energy-limited battery peak-shaving | hard | S2 | 1,606.3 MW 2026 evening net-peak solar (5.54% of midday gross peak), 82.74% BA/MWH battery fleet RTE, 51.57% chronological water-filling BESS peak-shaving effectiveness | 25.0 |
| Independent step 3: Multi-zone coincident weather-normalized 90/10 Summer 2028 peak demand replay | hard | S3 | 98,777 MW 90/10 peak load (P50 95,036 MW, P10-P90 91,973 to 98,777 MW), +3,741 MW P90-P50 weather-tail uplift, +3,618 MW 2024-to-2025 structural growth | 25.0 |

Pair test: Every graded figure (`F1..F4` in Step 1, `F5..F8` in Step 2, `F9..F11` in Step 3, `F12` in IF) depends strictly on its own step's disjoint federal files and moves zero under every other step's stumps (`core.py` arithmetic pair test PASS). Dropped alone from golden: `S1` flips call to `ADEQUATE / NO_PROCUREMENT` (`PRM +17.40%`, `-3.61 GW`); `S2` flips call to `ADEQUATE / NO_PROCUREMENT` (`PRM +51.28%`, `-37.07 GW`); `S3` flips call to `MODERATE_DEFICIT / TARGETED_RFP` (`PRM +11.95%`, `+1.64 GW`). Dropped in pairs: `S1+S2`, `S1+S3`, and `S2+S3` all flip to `ADEQUATE / NO_PROCUREMENT` and score `35/100`.

Combine: Effective Summer 2028 grid-deliverable supply combines Step 1 fleet capacities with Step 2 evening net-load intermittent coincidence ratios and water-filling storage effectiveness (`EffSup = Disp_2028 + Sol_2028 * (NetPeakSol_2026 / Sol_2026) + Wnd_2028 * (NetPeakWnd_2026 / Wnd_2026) + Bat_2028 * BESS_Eff = 101,970.9 MW`), evaluated against Step 3's 31-year weather-replay peak distribution (`P10 = 91,973 MW`, `P50 = 95,036 MW`, `P90 = 98,777 MW`) to produce `PRM_2028 = (EffSup - Peak_90_10) / Peak_90_10 = +3.23%` (P10-P90 weather uncertainty range `+3.23%` to `+10.87%`) and `Shortfall = (1.1375 * Peak_90_10 - EffSup) / 1000 = +10.39 GW` (P10-P90 shortfall range `+2.65 GW` to `+10.39 GW`). Neither combine number is graded inside any step's 25-point bucket; only the recommendation call (15 pts) depends on the combine.

Points shape: Recommendation `15.0` pts (`SEVERE_DEFICIT` / `EMERGENCY_PROCUREMENT` vs `13.75%` NERC RML), Independent Step 1 `25.0` pts (4 items, `6.25` pts each), Independent Step 2 `25.0` pts (4 items, `6.25` pts each), Independent Step 3 `25.0` pts (3 items, `8.33` pts each), Instruction Following / ETL Conformation `10.0` pts (`F12 = 91,088 MW` cleaned 2026 coincident peak + working ETL script & deliverables). Total `100.0` pts; largest single item `8.33` pts (< 20). One hard step lost earns `60/100`; any two hard steps lost earn `35/100`; reflex route earns `10/100`.

## Alternative paths

Valid routes:
1. Step 1 BTF denominator (`Net_Disp`, `Total_Disp`, or `Net_Gen` in EIA-923 Schedule 7) and ERCO-only queue realization basis (`ERCO` MW-weighted `Current Year <= 2026`, `ERCO` unit-count-weighted, `Current <= Oct 2026`, `ERCO Status x Tech <= 2026`, all ERCO cohorts, or strict `TS/U/V = 100%` cutoff): all ERCO variants hold `Disp_2028` in `73,991.0` to `78,567.7 MW`, `BTF` in `5,174.6` to `5,494.6 MW`, `QueueAdd` in `15,648.4` to `25,497.6 MW`, and keep `PRM_2028` strictly inside `SEVERE_DEFICIT`.
2. Step 2 net-load risk window (`Top-10`, `Top-20`, `Top-30`, or `Top-50` evening net-load hours), BESS energy efficiency treatment (`sqrt(RTE)`, full `RTE`, or lossless water-filling), fleet duration (`blended` `1.7259 hr` or `operable` `1.5512 hr`), equal-per-summer 10-day (`47.71%`) or Top-40 overall (`51.57%`) or 2028-scaled chronological water-filling (`57.98%`), median vs aggregate `BA/MWH` RTE (`83.51%` vs `82.74%`), or direct empirical 2026 net-peak BESS dispatch (`49.71%`): all variants stay inside `45.00%` to `61.50%` and hold `SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`.
3. Step 3 weather-load model (8-zone linear/quadratic piecewise CDD with year FE, load-weighted or equal-weighted ERCOT aggregate linear/quadratic, `2019-2026` or `2021-2026` trend windows, 29-year complete 1998-2026 NOAA replay, deterministic 31-year weather replay vs hot-weekday residual bootstrap): all variants keep `Peak_90_10_2028` in `95,814` to `101,740 MW`, `Weather_Tail_Uplift` in `+3,445` to `+4,026 MW`, and `Struct_Growth_24_25` in `+3,390` to `+3,727 MW`, all holding the exact same call.

Wrong approaches:
1. Hurried unfiltered operating-fleet & midday gross-peak shortcut (`reflex` / `direct`): skips `(OP)` filtering, retirements, Schedule 7 non-storage BTF, and empirical queue attrition, measures solar (`29,000.0 MW`) and wind (`7,524.9 MW`) at midday gross peak and batteries at `100%` capability, and anchors on flat 2026 or 2024-2026 mean peak -> files `PRM = +96.67%` to `+106.28%` (`ADEQUATE / NO_PROCUREMENT`). Ruled out directly by EIA-923 Schedule 7 `Direct_Use`, EIA-860 2024->2026 empirical queue attrition (`2.2%` on `L`, `25.9%` on `T`), EIA-930 evening net-load solar collapse (`1,606.3 MW`) and actual `49.71%` peak battery dispatch, and NOAA 2025 temperature cooling.
2. Rigorous standard planning shortcut (filters OP + retirements + `TS/U/V` queue without BTF, switches to evening net-load solar but keeps `100%` battery capability and unfiltered ERCO storage `Gross/Elec = 338.57%`, fits raw linear peak trend without weather normalization) -> files `PRM = +26.87%`, `Shortfall = -12.40 GW` (`ADEQUATE / NO_PROCUREMENT`). Ruled out by Schedule 7 non-storage BTF (`5,334.6 MW`), `BA/MWH` physical efficiency conservation (`<= 100%` vs `338.57%`), Schedule 3.4 `1.7259 hr` fleet energy limits across 4-hour evening plateaus, and NOAA weather normalization revealing `+3,618 MW` 2024-to-2025 growth.
3. Multiplicative log-linear weather extrapolation (`102,013 MW`, `-0.04%` PRM): forces proportional cooling-slope scaling (`+43.3 MW/(F*yr)`), directly refuted by empirical `CDD75 x year` slope `+14.24 +/- 7.41` (`t = -3.92`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Summer 2026 cleaned 8-zone coincident ERCOT peak load (`91,088 MW`) | assembly-reconciliation | `eia930_subregion_jul_sep_2019_2026.csv` hourly coincident sum after spike/NaN cleaning | exact (`91,088 MW`) | narrow look: sums non-coincident zone maxima (`95,308 MW`) or leaves telemetry spike uncleaned | - | Instruction following (10 pts) |
| R2 | Summer 2028 grid-deliverable ERCOT supply inventory (`Disp 76,279.3 MW`, `BTF 5,334.6 MW`, `QueueAdd 21,971.2 MW`, `Bat 26,125.0 MW`) | assembly-reconciliation | `eia860m_oct2026_texas_region_generators.xlsx`, `eia923_2025_schedule7_source_disposition.xlsx`, `eia860_2024_proposed_generators_vintage.xlsx` | `Disp 73,991.0 to 78,567.7 MW`; `BTF 5,174.6 to 5,494.6 MW`; `QueueAdd 15,648.4 to 25,497.6 MW`; `Bat 23,738.4 to 26,908.7 MW` | method shortcut: omits non-storage Schedule 7 BTF (or blindly deducts wholesale battery charging losses) and counts face-value planned queue (`47,185.0 MW`) | - | Step 1 result (25 pts) |
| R3 | Evening net-load solar coincidence (`1,606.3 MW`, `5.54%` of gross peak), `BA/MWH` BESS fleet RTE (`82.74%`), and chronological water-filling BESS peak-shaving effectiveness (`51.57%`) | missingness-measurement | `eia930_balance_jul_sep_2023_2026.csv`, `eia860_2025_schedule34_energy_storage.xlsx`, `eia923_2025_energy_storage_operations.xlsx` | `NetSol 1,558.1 to 2,200.2 MW`; `Ratio 5.37% to 7.59%`; `RTE 80.25% to 85.22%`; `BESS_Eff 45.00% to 61.50%` | self-confirming check: evaluates solar at midday gross demand peak (`29,000.0 MW`, `100%` ratio), includes hybrid rows in unfiltered ERCO RTE (`338.57%`), and credits batteries at `100%` capability | - | Step 2 result (25 pts) |
| R4 | Summer 2028 90/10 peak load (`98,777 MW`, P50 `95,036 MW`, P10-P90 `91,973 to 98,777 MW`), weather-tail uplift (`+3,741 MW`), and 2024-to-2025 weather-normalized structural growth (`+3,618 MW`) | forecasting | `eia930_subregion_jul_sep_2019_2026.csv`, `noaa_ghcn_texas_daily_1996_2026.csv`, `ercot_weather_zone_station_mapping.json` | `Peak90_10 95,814 to 101,740 MW`; `Uplift 3,445 to 4,026 MW`; `d24_25 3,390 to 3,727 MW` | dismissed own evidence: uses flat 2026 peak (`91,088 MW`) or raw annual trend biased down by cool Summer 2025 (`-1,682 MW` raw drop) with zero tail uplift | - | Step 3 result (25 pts) |
| R5 | Summer 2028 ERCOT bulk-system adequacy posture: `SEVERE_DEFICIT` (`+3.23%` PRM in `[0.0%, 7.5%)`, P10-P90 weather range `+3.23%` to `+10.87%`) and `EMERGENCY_PROCUREMENT` (`+10.39 GW` firm shortfall vs `13.75%` RML in `[6.0, 14.0) GW`) | uncertainty | `ercot_summer2028_adequacy_terms_of_reference.pdf` 13.75% NERC RML & adequacy bands | `PRM +1.35% to +5.89%`; `Shortfall 7.76 to 12.48 GW` (single class across ERCO single-step variants) | unfinished chain: files `ADEQUATE / NO_PROCUREMENT` (`+26.87%` to `+106.28%` PRM) by combining unadjusted supply, gross-peak/nameplate BESS, and unnormalized demand | R2, R3, R4 | Recommendation (15 pts) |

Carry-forward: Step 1 owns `F1` (`Disp_2028`), `F2` (`NonStorage_BTF`), `F3` (`QueueAdd`), `F4` (`Bat_2028`), moved strictly by `S1`. Step 2 owns `F5` (`NetPeakSol`), `F6` (`SolNetToGrossRatio`), `F7` (`BESS_RTE`), `F8` (`BESS_PeakShavingEff`), moved strictly by `S2`. Step 3 owns `F9` (`Peak_90_10_2028`), `F10` (`WeatherTailUplift`), `F11` (`StructGrowth_24_25`), moved strictly by `S3`. Instruction following owns `F12` (`Coinc_2026_Peak`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Coincident 2026 peak | Missed | Right | Right |
| R2 Deliverable fleet and queue | Missed | Missed | Right |
| R3 Evening net-load and BESS shaving | Missed | Missed | Right |
| R4 Weather-normalized 90/10 peak | Missed | Missed | Right |
| R5 Adequacy posture and shortfall | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Reconcile EIA-923 Schedule 7 non-storage behind-the-fence Direct_Use and 2024-to-2026 empirical queue completion rates; rescues 1 of 5 results (Step 1 only; leaves Steps 2, 3, and the call wrong at 35/100).
Pair estimate: 10 / 100 on the v6 rubric (<= 35 reflex target, <= 45 pair target; missing any two hard steps and the call caps score at 35/100, and the full reflex route earns 10/100 IF only).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Geographic scope of Texas generators | All Texas plants (`ERCO` + `SWPP` + `EPE`) vs `ERCO` Balancing Authority only | `ERCO` Balancing Authority only | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 1 pins scope strictly to `ERCO` Balancing Authority |
| SF2 | Commercial operation cutoff for planned additions | All planned projects through 2030 vs planned units scheduled on or before June 2028 | Planned units with `Planned Operation Year/Month <= 2028-06` | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 2 pins Summer 2028 commercial operation cutoff at June 2028 |
| SF3 | Operating status universe (`OP` vs `SB`) | Active operating `(OP)` only vs `(OP)` plus out-of-service standby `(SB)` | Active `(OP)` minus scheduled retirements through June 2028 | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 2 defines active grid-deliverable fleet as `(OP)` excluding standby `(SB)` and retirements through June 2028 |
| SF4 | EIA-923 Schedule 7 `Direct_Use` treatment for batteries | Deduct `Direct_Use` on all plants (including stand-alone wholesale batteries) vs non-storage plants only | Non-storage plants only (`5,334.6 MW`); wholesale battery `Direct_Use` reflects storage charging losses | Verified in `eia923_2025_schedule7_source_disposition.xlsx` where utility IPP batteries (`SMT Ironman`, `Rodeo Ranch`) report ~16% net charging loss in `Direct_Use` while exporting 100% of discharge to the grid |
| SF5 | Schedule 7 denominator (`Net_Disp` vs `Total_Disp` vs `Net_Gen`) | `Direct_Use / Net_Disp` vs `Direct_Use / Total_Disp` vs `Direct_Use / Net_Gen` | `Direct_Use / Net_Disp` (`5,334.6 MW`) | Same call across all three denominators (`5,174.6` to `5,494.6 MW`, PRM shift `< 0.25 pp`) |
| SF6 | Queue realization weighting (ERCO MW, count, Oct-2026, Status x Tech, or strict TS/U/V) | ERCO MW-weighted, ERCO count-weighted, Oct-2026 cohort, Status x Tech, all cohorts, or `TS/U/V = 100%` | ERCO MW-weighted empirical 2024-to-2026 completion rates (`21,971.2 MW`) | Same call across all defensible ERCO Step 1 variants |
| SF7 | EIA-930 solar column rename & federal typo (`Solar witho`) | Read only 2023 `from Solar (Adjusted)` vs unify 2023 + 2024-2026 `without Integrated Battery Storage` + typo column | Sum all three real EIA solar columns across 2023-2026 | Data check in `eia930_balance_jul_sep_2023_2026.csv` shows `from Solar (Adjusted)` goes blank in 2024 when EIA split integrated storage columns |
| SF8 | EIA-923 Energy Storage RTE filter (`BA/MWH` vs all ERCO rows) | Sum all 236 ERCO rows (`Gross/Elec = 338.57%` unphysical) vs filter `Prime Mover == BA` and `Fuel == MWH` (`82.74%`) | `BA/MWH` rows only (`82.74%` aggregate; `83.51%` median) | Physical conservation law (`RTE < 100%`): unfiltered sheet mixes co-located hybrid `GT/WT/PV` thermal/renewable generation into the denominator |
| SF9 | Top-K evening net-load window and storage duration/efficiency assumption | `Top-10/20/30/50`, `sqrt(RTE)` vs `full RTE` vs lossless water-filling, `blended` vs `operable` duration, Top-40 overall vs 10/yr vs 2028-scaled, or direct 2026 dispatch (`49.71%`) | `Top-20` net-load hours, blended `1.7259 hr`, `sqrt(RTE)` Top-40 overall water-filling (`51.57%`) | Same call across all defensible Step 2 variants (`45.00%` to `61.50%`) |
| SF10 | Weather-load specification (8-zone vs aggregate, linear vs quadratic, deterministic vs bootstrap, 2019 vs 2021 trend, 29-yr NOAA) | Defensible multi-zone and aggregate additive weather-normalized specifications over NOAA years | 8-zone piecewise CDD + year FE + 31-year hot-weekday residual bootstrap (`98,777 MW`) | Same call across all defensible Step 3 variants (`95,814` to `101,740 MW`); multiplicative log-linear rejected by `CDD75 x year` test (`t = -3.92`) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| NERC Reference Margin Level (RML) | `13.75%` | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 3 |
| Adequacy PRM classification thresholds | `<0.0%` CRITICAL_EMERGENCY; `[0.0%, 7.5%)` SEVERE_DEFICIT; `[7.5%, 13.75%)` MODERATE_DEFICIT; `>=13.75%` ADEQUATE | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 3 |
| Firm shortfall procurement thresholds | `<=0.0 GW` NO_PROCUREMENT; `(0.0, 6.0)` TARGETED_RFP; `[6.0, 14.0)` EMERGENCY_PROCUREMENT; `>=14.0` SYSTEM_EMERGENCY_INTERVENTION | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 3 |
| Target planning horizon & commercial operation cutoff | Summer 2028 (Jul-Sep 2028); planned additions through `2028-06` | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 2 |
| Planning demand probability level | `90/10` (90th percentile of multi-decade summer peak distribution, alongside `50/50` median and `P10-P90` uncertainty range) | `ercot_summer2028_adequacy_terms_of_reference.pdf` Section 2 |
| Empirical queue completion rates by status code | `L 2.2%`, `P 27.0%`, `T 25.9%`, `TS 50.8%`, `U 83.2%`, `V 84.5%` | Measured from `eia860_2024_proposed_generators_vintage.xlsx` -> `eia860m_oct2026_texas_region_generators.xlsx` (ERCO single-step spread `PRM +1.35% to +5.89%`) |
| Evening net-load solar/wind coincidence & BESS water-filling effectiveness | `NetSol 1,606.3 MW`, `NetWnd 9,700.2 MW`, `RTE 82.74%`, `Duration 1.7259 hr`, `BESS_Eff 51.57%` | Measured from `eia930_balance_jul_sep_2023_2026.csv`, `eia860_2025_schedule34_energy_storage.xlsx`, `eia923_2025_energy_storage_operations.xlsx` (band `45.00% to 61.50%`) |
| Weather-zone-to-NOAA-station mapping | 8 ERCOT weather zones mapped to 5 GHCND stations (`DFW`, `IAH`, `AUS`, `SAT`, `MAF`) | `ercot_weather_zone_station_mapping.json` (band `95,814 to 101,740 MW`) |

Variant battery: 12 variants of the cross-step supply, net-load storage, and weather-load estimators (plus 27+ single-step ERCO perturbations across Step 1 BTF denominator/queue weighting, Step 2 Top-K window/duration/RTE/water-filling/2028-scaled dispatch, and Step 3 8-zone vs aggregate/linear vs quadratic/2019 vs 2021 trend/29-yr NOAA/deterministic vs bootstrap replay), all filing one answer: `SEVERE_DEFICIT` (`PRM` in `[+1.35%, +5.89%]` single-step ERCO) and `EMERGENCY_PROCUREMENT` (`Shortfall` in `[7.76, 12.48] GW`).

## Tried and rejected

- v2 (2026-12-13): Tested on platform Response 1; solved Dawid-Skene EM, ADMS subtraction, and power-law drift unprompted (100/100); retired.
- v3-v11 (2026-12-13 to 2026-12-16): Iterated energy distribution/storage/transmission architectures; retired after platform testing or anti-template screen.
- v12 (2026-12-17): Warta-Baltyk Polish grid reserve escalation dial; platform Response 1 landed exact `DIAL_220MW` call in 43m (inverse-KKT, Borusyak-Hull 2SLS, markup-adjusted heat rate); also flagged by Domains Fit reviewer for certifying administrative tiers rather than estimating reliability margins under uncertainty; retired.
- v13 (2026-12-17): Reseau Sambre-Meuse synthetic 3-stream Wallonian distribution bay sizing; retired prior to upload under the 2026-12-17 planted model race ban and replaced by v14 on 12 real official U.S. federal EIA/NOAA/EPA public datasets with genuine Energy Systems & Utilities bulk-grid reliability adequacy domain fit.

## Draw

- Analysis type: `etl`
- Answer shape: `distribution-cut`
- Weight: `assembly`
- Data-native sentence: Will ERCOT meet the 13.75% NERC Reference Margin Level in Summer 2028 under a 1-in-10 peak load year, and what firm capacity shortfall or surplus should the planning committee act on?
- People: Colton Herrera, Alejandro Simpson, David Scott, Christine Davis, Maria Taylor, Christopher Smith

## Data provenance

- Source: 12 lossless official U.S. federal public datasets pulled December 2026 (Public Domain, 17 U.S.C. 105): U.S. EIA Form 860M (Oct 2026), EIA Form 860 (2024 & 2025 Schedule 3.4), EIA Form 923 (2025 Schedule 7 & Page 1 Energy Storage), EIA Form 930 (Hourly Balance 2023-2026 & Subregion Demand 2019-2026), EIA Form 861 (2025 Reliability & Retail), NOAA NCEI GHCN-Daily (Texas stations 1996-2026), and U.S. EPA eGRID2023.
- Behaves like the real thing: Every single empirical row in the pack is verbatim U.S. federal public agency data; zero outcome rows are fabricated or simulated.
- Genuine patterns: Real ERCOT solar boom driving an 18.1x midday-to-evening solar collapse (`29,000.0 MW` to `1,606.3 MW`), real `1.5512 hr` operable / `2.2575 hr` proposed short-duration battery fleet hitting evening plateau energy limits (`49.71%` observed peak dispatch), real behind-the-fence petrochemical/industrial self-use (`5,334.6 MW`) alongside wholesale battery charging losses in Schedule 7, real multi-vintage interconnection queue attrition (`2.2%` to `84.5%`), and real Texas 2025 summer cooling masking `+3,618 MW` of structural load growth.
- Problems by process: Real EIA-930 2023-to-2024 solar schema evolution and federal typo (`Solar witho`), real mixed `BA/MWH` and hybrid `GT/WT/PV` rows in EIA-923 Energy Storage, real 21 missing subregion demand intervals and the real `2021-07-12 HE14 EAST = 4,800 MW` spike, and NOAA tenths-of-degree-C integer encoding.
- Breadth: 13 total files across 4 formats (`.csv`, `.xlsx`, `.json`, `.pdf`), including two large messy federal CSVs (`141,312` rows and `26,496` rows) and three unlabelled federal Texas energy distractors.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Non-storage behind-the-fence `Direct_Use` vs wholesale battery charging losses + empirical 2024-to-2026 queue attrition | Real (official EIA-923 Schedule 7 & EIA-860/860M) | No (across all 1,193 TX/OK/LA/NM plants and 880 planned units) | Cross-agency plant reconciliation & vintage tracking | Multi-step ETL reconciliation | Keep (Step 1) |
| Post-sunset evening net-load solar collapse + chronological BESS energy-duration peak-shaving & `BA/MWH` RTE filtering | Real (official EIA-930 Balance, EIA-860 Sch 3.4, EIA-923 Storage) | No (across all 26,496 summer hours 2023-2026 and 331 storage records) | Hourly net-load risk identification & chronological water-filling | Multi-step physical modeling | Keep (Step 2) |
| Coincident 8-zone telemetry spike/NaN cleaning + weather-normalized structural growth masked by cool 2025 + 31-year NOAA tail replay | Real (official EIA-930 Subregion & NOAA GHCN-Daily 1996-2026) | No (across all 141,312 subregion hours and 31 weather years) | Multi-zone CDD regression with year FE & 31-year weather replay | Multi-step statistical replay | Keep (Step 3) |

## Prompt contract

- Must ask directly whether ERCOT satisfies the 13.75% NERC Reference Margin Level in Summer 2028 under a 1-in-10 peak load year and what firm capacity shortfall or surplus the planning committee must act on.
- Must request a Python script that rebuilds a CSV schedule and a workbook directly from the archive, without naming any analytical method, trap, or file name.
- Must remain a single plain-ASCII paragraph under 650 characters with zero em dashes and zero templating signals.
