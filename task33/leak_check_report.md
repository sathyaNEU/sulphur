# leak check, task33

**Verdict: REVIEW.** 11 files read, 68 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: yields, missed, cavity, reflex, taltal, atacama, structural, governance, non-separable, heater, dispatches, inversion, spectral, dispersion, fouling, additive, shutter, hurried, result, guard-heater, residuals, checks, quantreg, golden, synoptic

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `AURC_Recalibration_Governance_FY27.pdf`: 11 of 25 stump-paragraph terms appear (cavity, taltal, atacama, governance, heater, dispatches); read whether the document names the move

## 6 ranking artifacts (REVIEW 11)
- **REVIEW** `AURC_Recalibration_Governance_FY27.pdf`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cavity_calibration_certs.json`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cavity_thermal_balance_2022_2026.csv`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `domes_uv_transmittance_coupons.tsv`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `observatory_barometric_precip_2022_2026.csv`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pyranometer_dome_calibration.db`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `radiometry_ops_schedule_FY27.xlsx`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `scada_logger_audit_2022_2026.log`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `spectral_alerts_2022_2026.ndjson`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `spectral_irradiance_residuals_2022_2026.csv`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `station_battery_reserve.tsv`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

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

### Questions 1 to 6

1. **A method or step announced.** No statistical method, estimator, or model equation is named in `prompt.txt` or any file in `target/`. The only explicit procedural rules are governance accounting, window, and SI/UTC archive-conformance rules in `AURC_Recalibration_Governance_FY27.pdf`:
   - Section 2.1: `"Network logistics permit scheduling the next primary reference recalibration campaign in any single calendar quarter from 2027-Q4 through 2030-Q2, corresponding to recurring cycle intervals q = 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, or 12 operating quarters after the 2027-Q2 baseline certification"` and `"In the event of an exact cost tie between candidate quarters, the earlier campaign quarter governs."`
   - Section 2.2: `"All forward parameters rest on the complete five-year historical baseline spanning 2022-01-01 through 2026-12-31 (1,825 observing days; 2024-02-29 was a scheduled 24-hour leap-day telemetry maintenance outage across all stations). Radiometric records must be harmonized to consistent SI units and Coordinated Universal Time (UTC): early-2022 spectral irradiance residuals logged in milliwatts per square centimeter convert to W/m^2 by multiplying by 10; pre-July-2024 pyranometer dome calibration checks recorded in kilowatts combine with post-July-2024 checks in watts (1 kW equals 1,000 W); and early-2022 raw cavity thermopile millivolt block readings convert to W/m^2 using each observatory's latest effective calibration certificate revision prior to 2022 (dividing millivolts by the sensitivity expressed in millivolts per W/m^2, i.e., microvolts per W/m^2 divided by 1,000)."`
   - Section 3.1: `"Each observatory's projected annual exposure equals its five-year attributed primary fault hours divided by 5, multiplied by its FY2027/28 operating duty ratio in the operations schedule workbook."`
   - Section 4: states the closed-form cost accounting objective `J(q) = (4 / q) * [ K_mob + c_bb * sum_s(w_s * Q90_s(d_s)^2) + sum_{k=1..q}( 0.25 * c_spec * (H_up * m_up(k) + H_down * m_down(k)) + c_disp * sum_s(N_cav_s(k)) ) ]`.
   - Separately, `scada_logger_audit_2022_2026.log` does not name any analytical method, but three engineering entries (lines 2, 3, and 9) spell out physical mechanisms that map closely to the structural identification setup for the pyranometer and cavity subsystems (quoted verbatim under Question 6 and REVIEW verdicts).

2. **Candidates already ranked.** none. No file scores, ranks, or compares candidate campaign quarters `2027-Q4` through `2030-Q2` on annualized QA cost `J(q)`.

3. **A helper-only artifact.** none. Every shipped file has an authentic consortium role (governance policy, FY2027/28 operations schedule, SCADA audit log, absolute cavity calibration certificates, radiometric telemetry archives, battery SCADA log, weather archive, and UV-coupon bench QA log). One mild structural tell (not a helper-only cheat sheet): `station_battery_reserve.tsv` has exact 1-to-1 second-level timestamps with `pyranometer_dome_calibration.db` (`12,000` rows each after the `+04:00` CLT-to-UTC shift) and logs a dimensionless index rather than fixed-interval voltage/SoC telemetry.

4. **An answer leak.** none. No optimal campaign quarter, no quarterly cost curve `J(q)`, and no fitted subsystem figures (`H_up`, `H_down`, `Q90_s(d_s)`, `N_cav_s(k)`) appear anywhere in the pack.

5. **A filed sentence read literally.** Six governance sentences in `AURC_Recalibration_Governance_FY27.pdf` literally fix populations, unit conversions, and estimand definitions (all legitimate determinism pins):
   - Section 2.2: `"All forward parameters rest on the complete five-year historical baseline spanning 2022-01-01 through 2026-12-31 (1,825 observing days; 2024-02-29 was a scheduled 24-hour leap-day telemetry maintenance outage across all stations)."` -> literal result: estimation uses the entire 5-year archive (`1,825` days), not a post-cutover subset.
   - Section 2.2: `"early-2022 raw cavity thermopile millivolt block readings convert to W/m^2 using each observatory's latest effective calibration certificate revision prior to 2022 (dividing millivolts by the sensitivity expressed in millivolts per W/m^2, i.e., microvolts per W/m^2 divided by 1,000)."` -> literal result: select each site's 2021 `effective_date` record from the unsorted `calibration_revisions` lists in `cavity_calibration_certs.json` and divide raw `mV` by `uv_per_wm2 / 1000` without subtracting `zero_offset_uv`.
   - Section 3.1: `"Each logged spectral fault episode carries one fixed episode duration in hours that must be credited once to the single observatory where the primary optical-bench fault physically originated, never split or double-counted across multiple responding stations. Each observatory's projected annual exposure equals its five-year attributed primary fault hours divided by 5, multiplied by its FY2027/28 operating duty ratio in the operations schedule workbook."` -> literal result: credit each of the `334` episodes in `spectral_alerts_2022_2026.ndjson` to one originating site, divide 5-year hours by `5`, multiply by `fy27_duty_ratio`, and sum into `H_up` (4 upstream sites) and `H_down` (2 downstream sites).
   - Section 3.2: `"Each observatory's broadband pyranometer stability metric Q90_s(d_s) (in W/m^2) is the 90th-percentile signed clear-sky broadband calibration drift expected when dome-heater power is fixed to that observatory's planned FY2027/28 operating duty level d_s (in Watts, filed in the operations schedule workbook) evaluated at climatological reference sky-cooling conditions (zero sky-cooling index, X_amb = 0)."` -> literal result: signed (not absolute-value) 90th percentile of interventional drift at fixed `d_s` and `X_amb = 0`.
   - Section 3.3: `"across 365 sunlit 3-hour daytime blocks per operating quarter (4 blocks per day times 91.25 days per quarter) as cumulative optical-window exposure K_s(k) advances over cycle quarters k = 1, ..., 12. One field-verification dispatch is triggered on any sunlit block whose cavity thermal-balance drift exits the safe band (-12.2, +12.2) W/m^2 across either the +12.2 W/m^2 or -12.2 W/m^2 limit (two-sided excursions |Y_s| >= 12.2 W/m^2). N_cav_s(k) denotes the expected count of cavity-watchdog field-verification dispatches at observatory s during cycle quarter k under stationary optical-window fouling conditions."` -> literal result: expected two-sided excursion count across `365` blocks/quarter under fixed `L_plan_s`, exposure `K_s(k)`, and stationary fouling.
   - Section 2.1 and Section 4: `J(q)` evaluated over `q in {2, ..., 12}` in nominal FY2027/28 CLP millions/year (no CPI), earlier quarter governing an exact tie.

6. **One thing.** No single file, column, or sentence makes most of the prompt routine. The closest candidate is `scada_logger_audit_2022_2026.log` lines 2, 3, and 9, which supply unusually complete physical-mechanism narratives for Subsystems 2 and 3 (line 2: `"battery banks are housed in ground-level inverter shelters separate from the rooftop radiometer platforms and feed only the DC power bus; the controller throttles pyranometer dome-heater power from available battery reserve, and field technicians also raise heater power by hand on mornings with dew or frost on the quartz dome."`; line 3: `"identical PMO6 Suprasil-300 active cavity control firmware ... across all six observatories: station controllers trim aperture-open shutter duration automatically when optical-window dust or frost builds up ... and the closed-loop electrical-substitution bridge steps up guard-heater milliwatts directly with current window fouling across operating shutter durations and window ages."`; line 9: `"optical-window dust and frost film carries over across consecutive sunlit blocks with fresh deposition governed by passing Andean weather and wind; under higher solar aperture heat load, window fouling magnifies cavity thermal error across all six Suprasil-300 units."`). Noticing those entries establishes the physical causal/proxy mechanisms for Subsystems 2 and 3, but settles neither the estimators nor any quantitative result, and gives zero hint for Subsystem 1. Part by part:
   - **Spectral primary fault exposure (`H_up`, `H_down`)**: turns squarely on multi-site time-series / origination analysis across the `65,700`-row residual archive and `334` alert episodes (alert timestamps and peak residuals alone do not settle physical origination).
   - **Broadband pyranometer drift (`Q90_s(d_s)`)**: turns genuinely on causal quantile estimation under unobserved confounding and extrapolation from ~`37 W` historical means to `18-20 W` and `72-78 W`, though audit log line 2 and the exact timestamp join to `station_battery_reserve.tsv` clearly cue the physical exclusion/confounding setup.
   - **Cavity-watchdog dispatches (`N_cav_s(k)`)**: turns genuinely on dynamic latent-state / proxy counterfactual modeling under continuous-duty shutter loads and two-sided tail risk, though audit log lines 3 and 9 strongly cue the physical components (shared 6-site firmware, shutter curtailment, guard-heater proxy, block-to-block fouling persistence, and heat-load x fouling magnification).
   - **Harmonization and cost scheduling (`J(q)`)**: turns on following the stated SI/UTC conversions and accounting formula in the governance PDF while screening out two unlabelled distractors (`observatory_barometric_precip_2022_2026.csv`, `domes_uv_transmittance_coupons.tsv`).

### Realism and dates

- **Dates and temporal consistency (as of 2027-01-15):** No anachronisms or impossible dates. Document and archive stamps all precede `2027-01-15`: `scada_logger_audit_2022_2026.log` ends `2027-01-06T16:15:00Z`, `AURC_Recalibration_Governance_FY27.pdf` is issued `2027-01-08`, `cavity_calibration_certs.json` is issued `2027-01-09T15:33:18Z`, and `radiometry_ops_schedule_FY27.xlsx` has workbook properties `creator='Maria Bustamante'`, `created=2027-01-11`, `modified=2027-01-12` (zero hidden sheets, zero comments, zero formulas). All telemetry archives span `2022-01-01` through `2026-12-31`, cleanly omit the scheduled `2024-02-29` outage day, and implement every logged firmware/schema cutover (`2022-05-01`, `2024-07-01`, `2025-01-01`) and CLT (`UTC-04:00`) offset consistently.
- **Mild synthetic/realism tells (none leak an answer):**
  - `station_battery_reserve.tsv` vs `pyranometer_dome_calibration.db`: exact `12,000`-to-`12,000` row match at irregular second-level timestamps (after `+04:00` CLT-to-UTC conversion) rather than independent fixed-interval SCADA polling; `battery_reserve_idx` is a centered dimensionless index tightly bounded in `[-1.60, +1.60]` (resembling i.i.d. uniform draws) rather than physical battery voltage or SoC percent.
  - `scada_logger_audit_2022_2026.log`: 19 routine entries are terse ~15-20 word operational lines, whereas lines 2, 3, and 9 are dense ~55-65 word technical paragraphs that read noticeably more structured than surrounding maintenance notes.
  - `pyranometer_dome_calibration.db`: `broadband_drift_wm2` reaches roughly `+/-48 W/m^2`, wider than typical real-world CMP22/SR30 clear-sky dome thermal offsets (normally single-digit `W/m^2`).
  - `radiometry_ops_schedule_FY27.xlsx` (`Heater_Upgrade_Plan`) and `AURC_Recalibration_Governance_FY27.pdf` (§1.1): `historical_mean_duty_w` is tightly clustered (`36.53-37.75 W`) across sites ranging from `320 m` coastal (`Taltal Bluff`) to `4,120 m` Altiplano (`Atacama Crest`), and PDF §1.1 loosely labels all six sites "high-altitude" despite Taltal Bluff sitting at `320 m`.
  - `spectral_alerts_2022_2026.ndjson`: episodes `EP0001`-`EP0334` follow a notably regular, non-overlapping ~4-6 day cadence across all five years.
  - `cavity_thermal_balance_2022_2026.csv`: `shutter_open_hr` shows frequent exact boundary clipping at `0.350000` and `2.950000` (plausible controller min/max stops within a 3-hour block, mildly noticeable).

### REVIEW verdicts

- `AURC_Recalibration_Governance_FY27.pdf` (Sweep 4 and Sweep 6 REVIEW): **harmless** -- authentic consortium governance policy defining the candidate horizon, 5-year SI/UTC archive conformance, subsystem accounting estimands, and `J(q)` cost rates; names no analytical/statistical method, ranks no candidates, and leaks no answers.
- `scada_logger_audit_2022_2026.log` (Sweep 6 REVIEW): **borderline** -- authentic operational/firmware audit log documenting real cutover dates (`2022-05-01`, `2024-02-29`, `2024-07-01`, `2025-01-01`), CLT timestamping, and engineering context with zero statistical method names or answer leaks; flagged borderline solely because lines 2, 3, and 9 are noticeably denser than the other 19 entries and pack the exact physical exclusion/confounding (line 2) and proxy/persistence/heat-load-magnification (lines 3 and 9) premises into three single-sentence narratives. Still requires full independent econometric/statistical methodology to solve and does not warrant a LEAK verdict.
- `radiometry_ops_schedule_FY27.xlsx` (Sweep 6 REVIEW): **harmless** -- authentic operations planning workbook supplying station weights, ISO-9060 miss curves, spectral duty ratios, planned heater duties, and quarterly window exposure schedules; zero hidden sheets, formulas, comments, rankings, or answer leaks.
- `cavity_calibration_certs.json` (Sweep 6 REVIEW): **harmless** -- authentic instrument certificate archive with unsorted 2019-2021 revisions and realistic thermopile sensitivities (`12.3-15.6 uV/(W/m^2)`).
- `cavity_thermal_balance_2022_2026.csv` (Sweep 6 REVIEW): **harmless** -- raw 5-year sunlit-block cavity telemetry (`43,800` rows, `mV` -> `W_m2` cutover on `2022-05-01`, leap-day gap on `2024-02-29`); no latent variables, labels, or leak columns.
- `pyranometer_dome_calibration.db` (Sweep 6 REVIEW): **harmless** -- authentic SQLite archive containing only `station_dome_registry` (`6` rows), `legacy_dome_checks` (`5,991` rows, kW), and `v2_dome_checks` (`6,009` rows, W), with no hidden views, triggers, rankings, or answer columns.
- `station_battery_reserve.tsv` (Sweep 6 REVIEW): **harmless** -- off-grid MPPT battery reserve telemetry in fixed CLT (`12,000` rows, `MPPT-4.1` -> `MPPT-4.3` on `2024-07-01` UTC); despite the mild synthetic realism tell of exact 1-to-1 timestamp coupling to `pyranometer_dome_calibration.db` and `[-1.6, +1.6]` bounds, it leaks no method, ranking, or answer.
- `spectral_irradiance_residuals_2022_2026.csv` (Sweep 6 REVIEW): **harmless** -- raw 5-year hourly daytime spectral residual telemetry (`65,700` rows, `mW_cm2` -> `W_m2` cutover on `2022-05-01`, `CR6-3.4` patch on `2025-01-01`); contains no origination labels or leak fields.
- `spectral_alerts_2022_2026.ndjson` (Sweep 6 REVIEW): **harmless** -- automated `15.0 W/m^2` threshold alert log (`422` records across `EP0001`-`EP0334`); carries no primary-origin flag, no attribution answer, and no candidate ranking.
- `observatory_barometric_precip_2022_2026.csv` (Sweep 6 REVIEW): **harmless** -- authentic daily barometric pressure (physically consistent with each site's elevation) and hyperarid precipitation archive (`10,950` rows); clean unlabelled operational distractor.
- `domes_uv_transmittance_coupons.tsv` (Sweep 6 REVIEW): **harmless** -- authentic quarterly quartz-dome UV transmittance and optical haze coupon log (`120` rows, `2022-Q1`-`2026-Q4`); clean unlabelled QA distractor.

Reader verdict: PASS
