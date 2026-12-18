# leak check, task33

**Verdict: REVIEW.** 11 files read, 62 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, synoptic, reflex, yields, spectral, discrete, governance, continuous-time, atacama, cavity, taltal, hurried, result, structural, heater, quantreg, smooth, standard, aerosol, cascades, thermal, crossings, timing, sqlite, calibration

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `AURC_Recalibration_Governance_FY27.pdf`: 13 of 25 stump-paragraph terms appear (synoptic, spectral, governance, continuous-time, atacama, cavity); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: 'Build an Excel workbook with primary spectral-tracker fault hours by originating site, planned-schedule 90th-percentile broadband pyranometer drift by site, and quarterly live cavity-watchdog dispatches.'

## 6 ranking artifacts (REVIEW 11)
- **REVIEW** `AURC_Recalibration_Governance_FY27.pdf`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cavity_calibration_certs.json`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cavity_thermal_balance_2022_2026.csv`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `domes_uv_transmittance_coupons.tsv`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `observatory_barometric_precip_2022_2026.csv`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pyranometer_dome_calibration.db`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `radiometry_ops_schedule_FY27.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `scada_logger_audit_2022_2026.log`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `spectral_alerts_2022_2026.ndjson`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `spectral_irradiance_residuals_2022_2026.csv`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `station_battery_reserve.tsv`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Reader verdict: PASS** (no answer leaks, no analytical method announcements, no candidate rankings, and no helper-only artifacts across `prompt.txt` and all 11 files in `target/`; minor synthetic realism tells and two literal-wording precision notes are recorded below).

### Questions 1 to 6

1. **A method or step announced.** No analytical or statistical estimation method is announced anywhere in `prompt.txt` or `target/`. Only the decision horizon, historical archive window, SI/certificate unit conversions, tier grouping, estimand definitions, timezone convention, and accounting objective are filed:
   - `AURC_Recalibration_Governance_FY27.pdf`, Section 2.1 (p. 1): *"Network logistics permit scheduling the next primary reference recalibration campaign in any single calendar quarter from 2027-Q4 through 2030-Q2, corresponding to recurring cycle intervals q = 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, or 12 operating quarters after the 2027-Q2 baseline certification (cycle quarter k = 1 is 2027-Q3, k = 2 is 2027-Q4, through k = 12 in 2030-Q2). The adopted schedule is the single campaign quarter minimizing annualized equivalent quality-assurance cost J(q) in nominal FY2027/28 Chilean Pesos (CLP millions per year, with no consumer price indexing). In the event of an exact cost tie between candidate quarters, the earlier campaign quarter governs."*
   - `AURC_Recalibration_Governance_FY27.pdf`, Section 2.2 (p. 1): *"All forward parameters rest on the complete five-year historical baseline spanning 2022-01-01 through 2026-12-31 (1,825 observing days; 2024-02-29 was a scheduled 24-hour leap-day telemetry maintenance outage across all stations). Radiometric records must be harmonized to consistent SI units and Coordinated Universal Time (UTC): early-2022 spectral irradiance residuals logged in milliwatts per square centimeter convert to W/m^2 by multiplying by 10; pre-July-2024 pyranometer dome calibration checks recorded in kilowatts combine with post-July-2024 checks in watts (1 kW equals 1,000 W); and early-2022 raw cavity thermopile millivolt snapshots convert to W/m^2 using each observatory's latest effective calibration certificate revision prior to 2022 (dividing millivolts by sensitivity in microvolts per W/m^2 divided by 1,000)."*
   - `AURC_Recalibration_Governance_FY27.pdf`, Section 3.1 (p. 1): *"The six observatories are partitioned into an upstream reference backbone (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench) and a downstream receiver tier (Pampa Salar, Taltal Bluff)."* and *"Each observatory's projected annual exposure equals its five-year attributed primary fault hours divided by 5, multiplied by its FY2027/28 operating duty ratio in the operations schedule workbook. Tier totals H_up and H_down sum the projected annual primary fault hours across upstream and downstream observatories respectively."*
   - `AURC_Recalibration_Governance_FY27.pdf`, Section 4 (p. 2): *"J(q) = (4 / q) * [ K_mob + c_bb * sum_s(w_s * Q90_s(d_s)^2) + sum_{k=1..q}( 0.25 * c_spec * (H_up * m_up(k) + H_down * m_down(k)) + c_disp * sum_s(N_up_s(k)) ) ]"*
   - `scada_logger_audit_2022_2026.log`, line 12: *"solar-battery SCADA logs remain stamped in fixed Chilean Standard Time (UTC-04:00, no daylight saving shift)."*
   - Crucially, none of the three analytical estimation procedures is stated or hinted at: Section 3.1 does not specify how to identify the physically originating site in multi-station spectral alerts; Section 3.2 does not mention endogeneity, instrumental variables, control functions, quantile estimation, or `station_battery_reserve.tsv`; Section 3.3 does not specify any stochastic-process model or continuous-time crossing formula to bridge 4-hour SCADA snapshots to 1-Hz comparator exits.

2. **Candidates already ranked.** none. Neither the 11 candidate campaign quarters (`2027-Q4` through `2030-Q2`) nor the 6 observatories are scored or ranked on `J(q)` or on the decision question in any shipped file.

3. **A helper-only artifact.** none. Every file in `target/` has a clear organizational purpose (governance policy, FY2027/28 operations schedule workbook, calibration certificate registry, SCADA maintenance/cutover audit log, raw telemetry and calibration archives, and two routine QA/meteorological logs). There is no README, data dictionary, schema guide, or analyst summary.

4. **An answer leak.** none. No computed subsystem output (`H_up`, `H_down`, site-level attributed fault hours, `Q90_s(d_s)`, `N_up_s(k)`), no annualized QA cost `J(q)`, and no preferred campaign quarter appears in `prompt.txt` or any file in `target/`.

5. **A filed sentence read literally.** Six filed passages in `AURC_Recalibration_Governance_FY27.pdf` directly fix how graded figures are defined or over which population:
   - Section 2.1 (p. 1): *"Network logistics permit scheduling the next primary reference recalibration campaign in any single calendar quarter from 2027-Q4 through 2030-Q2, corresponding to recurring cycle intervals q = 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, or 12 operating quarters after the 2027-Q2 baseline certification... in nominal FY2027/28 Chilean Pesos (CLP millions per year, with no consumer price indexing). In the event of an exact cost tie between candidate quarters, the earlier campaign quarter governs."* Literal result: fixes the candidate set to `q = 2..12` in nominal CLP M/yr with no inflation adjustment and earlier-quarter tie-breaking.
   - Section 2.2 (p. 1): *"All forward parameters rest on the complete five-year historical baseline spanning 2022-01-01 through 2026-12-31 (1,825 observing days; 2024-02-29 was a scheduled 24-hour leap-day telemetry maintenance outage across all stations)... early-2022 raw cavity thermopile millivolt snapshots convert to W/m^2 using each observatory's latest effective calibration certificate revision prior to 2022 (dividing millivolts by sensitivity in microvolts per W/m^2 divided by 1,000)."* Literal result: fixes the estimation window to all 1,825 observing days in 2022-2026 and converts early-2022 cavity mV values using each station's 2021 PMOD/WRC Davos revision (`uv_per_wm2`) via `mV / (uv_per_wm2 / 1,000)` without subtracting `zero_offset_uv`. (Minor wording note: adding parentheses around `(sensitivity in microvolts per W/m^2 divided by 1,000)` would prevent any literal misparse as `(mV / uv_per_wm2) / 1,000`, though dimensional analysis resolves it unambiguously.)
   - Section 3.1 (p. 1): *"Each logged spectral fault episode carries one fixed episode duration in hours that must be credited once to the single observatory where the primary optical-bench fault physically originated, never split or double-counted across multiple responding stations. Each observatory's projected annual exposure equals its five-year attributed primary fault hours divided by 5, multiplied by its FY2027/28 operating duty ratio in the operations schedule workbook."* Literal result: each of the 334 unique `episode_id`s contributes its `episode_duration_h` once to a single originating site, divided by exactly 5 (not `1,825 / 365.25`) and scaled by `fy27_duty_ratio`.
   - Section 3.2 (p. 1): *"Each observatory's broadband pyranometer stability metric Q90_s(d_s) (in W/m^2) is the 90th-percentile clear-sky broadband calibration-drift excursion expected when dome-heater power is fixed to that observatory's planned FY2027/28 operating duty level d_s (in Watts, filed in the operations schedule workbook) evaluated at climatological reference sky-cooling conditions (zero sky-cooling index, X_amb = 0)."* Literal result: defines `Q90_s(d_s)` as the interventional 90th percentile of drift under fixed `d_s` at `X_amb = 0`. (Minor wording note: because `broadband_drift_wm2` in `pyranometer_dome_calibration.db` takes both negative and positive values, the word *"excursion"* does not explicitly state signed drift vs absolute magnitude `|broadband_drift_wm2|`.)
   - Section 3.3 (p. 1): *"continuously monitors r_s(t) = mu_s(k) + X_s(t) across 2,190 continuous operating hours per quarter (8,760 / 4)... One field-verification dispatch is triggered each time the live continuous-time 1-Hz comparator signal exits the safe band (-12.2, +12.2) W/m^2 across either the +12.2 W/m^2 or -12.2 W/m^2 limit (two-sided continuous-time outward crossings into |r_s(t)| >= 12.2 W/m^2)"*. Literal result: fixes quarter length at exactly 2,190 hours, symmetric two-sided limits at `+/-12.2 W/m^2`, and continuous-time outward crossings (not 4-hour SCADA snapshot exceedance counts).
   - Section 4 (p. 2): *"J(q) = (4 / q) * [ K_mob + c_bb * sum_s(w_s * Q90_s(d_s)^2) + sum_{k=1..q}( 0.25 * c_spec * (H_up * m_up(k) + H_down * m_down(k)) + c_disp * sum_s(N_up_s(k)) ) ]"* with approved rates `K_mob = 1,480.0`, `c_bb = 1.32`, `c_spec = 2.02`, `c_disp = 1.04` CLP M. Literal result: fixes the exact annualization factor `(4 / q)`, quarterly spectral scaling `0.25 * H`, and per-campaign amortization of `K_mob` and broadband uncertainty cost.

6. **One thing.** none that makes most of the prompt routine. The three subsystems entering `J(q)` are structurally independent, and no single file, column, or pattern resolves more than one piece. The only noticeable structural seam is that `station_battery_reserve.tsv` has 12,000 rows whose timestamps (after converting `local_ts_clt` UTC-04:00 to UTC) align 1-to-1 to the exact second with the 12,000 combined rows of `legacy_dome_checks` (5,991) and `v2_dome_checks` (6,009) in `pyranometer_dome_calibration.db`. Noticing that 1-to-1 match identifies `station_battery_reserve.tsv` as paired with the pyranometer dome checks rather than as a distractor, but it still does not specify how to handle endogeneity or estimate an interventional 90th percentile, and it settles nothing for spectral attribution or cavity dispatches.
   - **Primary spectral-tracker fault hours by originating site:** turns on analysis (early-2022 `mW_cm2` unit conversion plus empirical separation of common-mode background and multi-station fault origination in `spectral_irradiance_residuals_2022_2026.csv`, since `spectral_alerts_2022_2026.ndjson` carries no originator field and naive onset/peak orderings are confounded).
   - **Planned-schedule 90th-percentile broadband pyranometer drift by site:** turns on analysis (merging kW and W SQLite tables, leveraging the paired battery-reserve series after UTC-04:00 conversion, and estimating an interventional 90th percentile at `X_amb = 0` and planned heater duty `d_s` far from historical means, though the exact 1-to-1 timestamp match makes the cross-file join easy to notice).
   - **Quarterly live cavity-watchdog dispatches:** turns on analysis (selecting the latest pre-2022 revision from unsorted `cavity_calibration_certs.json` for early-2022 `mV` conversion, then modeling continuous-time two-sided outward crossings of `r_s(t)` from 4-hour synoptic SCADA samples).
   - **Quarterly QA cost trajectory and optimal campaign quarter:** follows the stated Section 4 accounting formula `J(q)` and tie-breaker once the three independent analytical estimates are obtained.

### Realism and dates

- **Dates and chronology:** Clean and internally consistent. Historical archives span `2022-01-01` through `2026-12-31` (1,825 days) with `2024-02-29` uniformly omitted across all telemetry tables, matching the scheduled leap-day outage in `AURC_Recalibration_Governance_FY27.pdf` Section 2.2 and `scada_logger_audit_2022_2026.log` line 10. All three firmware/schema cutovers (`2022-05-01T00:00:00Z`, `2024-07-01T00:00:00Z`, `2025-01-01T00:00:00Z`) align to the exact timestamp across the data files and audit log (including `MPPT-4.1` -> `MPPT-4.3` at `2024-06-30 20:00 CLT` = `2024-07-01T00:00Z`). Issuance dates (`scada_logger_audit_2022_2026.log` closeout `2027-01-06`, governance PDF `2027-01-08`, calibration certs JSON `2027-01-09`) sit logically between archive close (`2026-12-31`) and the `2027-Q2` baseline certification / `2027-Q4`..`2030-Q2` decision horizon. Chilean regions, observatory elevations, and station barometric pressures (`~620 hPa` at 4,120 m to `~978 hPa` at 320 m) are physically plausible, and calibration revisions in `cavity_calibration_certs.json` are realistically unsorted by date.
- **Minor synthetic realism tells:**
  1. `station_battery_reserve.tsv` records entries exclusively at the exact second-level timestamps of the 12,000 dome calibration checks in `pyranometer_dome_calibration.db` (after UTC-04:00 to UTC conversion) with no polling at other times, whereas a standalone solar-battery SCADA log would normally run on a fixed polling interval.
  2. `battery_reserve_idx` in `station_battery_reserve.tsv` appears sharply bounded in `[-1.6, +1.6]` with near-zero serial autocorrelation between consecutive timestamps at the same station, giving a uniform-noise look rather than a smoothly evolving battery state-of-charge series.
  3. The 334 episodes in `spectral_alerts_2022_2026.ndjson` arrive on a quasi-regular ~3-to-7-day spacing across all five years with no overlapping episodes or extended quiet intervals.
  4. `broadband_drift_wm2` in `pyranometer_dome_calibration.db` spans roughly `-48` to `+38 W/m^2` on `CMP22-S` / `SR30-D1` pyranometers, wider than typical ISO 9060 Class A thermal zero-offset magnitudes.
  5. Outside the single planned `2024-02-29` outage, all three large telemetry tables (`cavity_thermal_balance_2022_2026.csv`, `spectral_irradiance_residuals_2022_2026.csv`, and `observatory_barometric_precip_2022_2026.csv`) have zero unplanned dropouts, missing timestamps, or NaNs over five full years.

### REVIEW verdicts

1. `AURC_Recalibration_Governance_FY27.pdf`: **harmless** - Lists the six observatories in the Section 5.1 scope table beside static site metadata and planned heater wattages, and defines the `q = 2..12` campaign grid and symbolic `J(q)` cost formula; contains no subsystem estimates, annualized QA costs, or candidate rankings.
2. `cavity_calibration_certs.json`: **harmless** - Official PMO6 absolute-cavity certificate registry storing 2019-2021 thermopile sensitivities (`uv_per_wm2`) and zero offsets (`zero_offset_uv`) per observatory for raw millivolt conversion; does not reference or rank candidates on the decision question.
3. `cavity_thermal_balance_2022_2026.csv`: **harmless** - Raw 4-hourly WMO synoptic SCADA telemetry archive (65,700 rows across 2022-2026) recording cavity thermal-balance snapshots by observatory; contains no dispatch projections, costs, or candidate rankings.
4. `domes_uv_transmittance_coupons.tsv`: **harmless** - Routine quarterly optical-lab coupon QA table (120 rows across 2022-Q1..2026-Q4) logging UV transmittance and optical haze by observatory (unlabelled distractor); does not score or rank decision candidates.
5. `observatory_barometric_precip_2022_2026.csv`: **harmless** - Routine daily meteorological archive (10,950 rows across 2022-2026) logging station pressure, precipitation, and WMO sensor grade by observatory (unlabelled distractor); contains no QA costs or candidate rankings.
6. `pyranometer_dome_calibration.db`: **harmless** - Operational SQLite calibration database holding `station_dome_registry` (6 sites), `legacy_dome_checks` (5,991 pre-July-2024 checks in kW), and `v2_dome_checks` (6,009 post-July-2024 checks in W); raw historical measurements only, with no fitted `Q90_s(d_s)` values or candidate rankings.
7. `radiometry_ops_schedule_FY27.xlsx`: **harmless** - FY2027/28 operations planning workbook providing exogenous schedule inputs (`Station_Weights`, `Cycle_Miss_Curves`, `Spectral_Duty`, `Heater_Upgrade_Plan`, `Cavity_Drift_Schedule`); although candidate quarters appear beside ISO-9060 miss curves and cavity drift offsets, these are input parameters rather than total costs `J(q)` or a ranking of campaign quarters.
8. `scada_logger_audit_2022_2026.log`: **harmless** - Chronological 20-entry SCADA maintenance, outage, firmware, and schema-cutover audit log (`2021-12-20` to `2027-01-06`) naming sites alongside routine maintenance and firmware IDs; contains no scores or rankings on the decision question.
9. `spectral_alerts_2022_2026.ndjson`: **harmless** - Raw automated 15.0 W/m^2 spectral alert log (422 records across 334 episodes in 2022-2026) with no originator label on multi-station alerts and no attributed annual fault totals or campaign-quarter rankings.
10. `spectral_irradiance_residuals_2022_2026.csv`: **harmless** - Raw daytime hourly SCADA archive (65,700 rows across 2022-2026) logging spectral irradiance residuals and firmware versions by observatory; contains no attributed fault hours, costs, or candidate rankings.
11. `station_battery_reserve.tsv`: **harmless** - Off-grid solar-battery SCADA log (12,000 rows in fixed CLT UTC-04:00) recording dimensionless battery reserve indices and MPPT firmware revisions by observatory; contains no drift projections, costs, or candidate rankings.
