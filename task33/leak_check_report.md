# leak check, task33

**Verdict: REVIEW.** 12 files read, 104 golden figures and 22 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, architecture, sqlite, result, monitoring, enclosure, ndjson, filing, crossing, huasco, shortcut, physical, atacama, pyranometer, signed, single, reflex, thermal-drift, barometry, method, primary, spectral-tracker, dispatches, rebuild, retired

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `AURC_Watchdog_Governance_FY26_27.pdf`: golden figure 1.2 appears: ...r degradation screening across all six stations. 1.2 In-Scope Radiometric Channels and Excluded Archiv...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `AURC_Watchdog_Governance_FY26_27.pdf`: 10 of 25 stump-paragraph terms appear (enclosure, huasco, physical, atacama, pyranometer, single); read whether the document names the move

## 6 ranking artifacts (REVIEW 11, INFO 1)
- **REVIEW** `AURC_Watchdog_Governance_FY26_27.pdf`: names 9 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `enclosure_qc_archive.db`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `field_calibration_bulletins.log`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pyranometer_acceptance_certs.json`: names 7 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pyranometer_watchdog_hourly_2022_2026.csv`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `radiometry_ops_schedule_FY27.xlsx`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `radiosonde_ozone_profiles_2026.xlsx`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `sky_imager_cloud_index.json`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `spectral_alerts_2022_2026.ndjson`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `spectral_irradiance_residuals_2022_2026.csv`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `station_dc_power_bus.tsv`: names 6 of 22 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `observatory_network_summary.csv`: names 6 of 22 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.**
   - **Out-of-scope archives (`AURC_Watchdog_Governance_FY26_27.pdf`, §1.2):** `"Routine upper-air atmospheric sounding and hemispherical sky-camera climatology records are maintained separately for regional atmospheric reporting and are outside automated watchdog cost accounting."`
   - **Candidate grid, cost objective, and tie-break (`AURC_Watchdog_Governance_FY26_27.pdf`, §2.1-2.2):** `"Automated watchdog firmware accepts eleven integer residual threshold settings spanning 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, and 16 W/m^2. ... The adopted FY2027/28 threshold is the single integer setting in this eleven-point grid minimizing total expected annual quality-assurance cost; in the event of an exact cost tie between adjacent integer thresholds, the tighter (lower) W/m^2 setting governs."` and `"C(tau) = 985,000 * N_FA(tau) + 760,000 * D_encl * m_encl(tau) + 1,060,000 * [H_up * m_up(tau) + H_down * m_down(tau)] (expressed in Chilean Pesos, CLP)."`
   - **Reference window, schema/unit harmonization, timezone alignment, and revision precedence (`AURC_Watchdog_Governance_FY26_27.pdf`, §2.3; operational cutover dates logged in `field_calibration_bulletins.log` `[2022-04-28]`, `[2023-03-29]`, `[2024-06-28]`, `[2026-12-29]`):** `"All forward projections rest on the complete five-year observational baseline spanning 2022-01-01 through 2026-12-31. Historical facility and telemetry records are harmonized across the July 2024 SCADA pressure schema transition, standardized to kilopascals (kPa) for pressure and watts per square metre (W/m^2) for irradiance residuals (1 mW/cm^2 equals 10 W/m^2), and aligned on Coordinated Universal Time (UTC; station DC power bus records are logged in Chilean Standard Time, UTC-04:00). Where an instrument's bench or calibration record contains multiple historical revisions, the certification carrying the latest effective date governs."`
   - **Enclosure active roster, aging step, and climate reference (`AURC_Watchdog_Governance_FY26_27.pdf`, §3.1-3.2):** `"Forward thermal-drift exposure D_encl aggregates expected annual out-of-tolerance thermal-drift hours over the 120 active ventilated pyrheliometer enclosures (20 active enclosures per observatory) scheduled for FY2027/28 under their planned seasonal purge-flow adjustments."` and `"Forward quarterly thermal-drift projections evaluate each active enclosure at its FY2027/28 operating age (advancing by 0.25 years per quarter across four quarters) using each observatory's five-year (2022-2026) quarterly mean ambient temperature and positive normalized dust-soiling index."`
   - **Spectral tiers and single-origin episode accounting (`AURC_Watchdog_Governance_FY26_27.pdf`, §4.1-4.2):** `"The consortium partitions its six observatories into an upstream reference tier (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench) and a downstream receiver tier (Pampa Salar, Taltal Bluff)."` and `"Each logged spectral fault episode carries a single fixed episode duration. That duration is credited once to the single physical originating observatory rather than split or double-counted across multiple responding stations, annualized over the five-year historical window, and scaled by the originating observatory's FY2027/28 duty ratio."`
   - **Archive consistency and pyranometer operating schedule (`AURC_Watchdog_Governance_FY26_27.pdf`, §5.1-5.2):** `"Forward projections for every radiometric channel are required to agree with the full set of 2022-2026 operational instrument, facility, and station records maintained by the consortium."` and `"Expected annual broadband pyranometer false-alarm dispatches N_FA(tau) are projected across all 36 deployed pyranometers (6 per observatory) at 220 scheduled daylight watchdog checks per pyranometer per year under the FY2027/28 station DC power bus float-voltage schedule."` *(No file names or hints at any of the three underlying statistical/physical models: differential pressurization regime heterogeneity, sub-threshold hourly propagation origin, or `fan_hold_v` voltage-dropout bias.)*

2. **Candidates already ranked.**
   none. (`Detector_Miss_Curves` in `radiometry_ops_schedule_FY27.xlsx` lists monotonic ISO-9060 bench miss probabilities across thresholds 6-16 W/m^2 only, with no false-alarm counts or total-cost scoring; `observatory_network_summary.csv` lists historical station baselines at legacy 15 W/m^2 only.)

3. **A helper-only artifact.**
   none. Every shipped file has a genuine consortium governance, operational telemetry, metrology, planning, or regional climatology purpose.

4. **An answer leak.**
   none. (`15 W/m^2` appears solely as the legacy threshold through 2026, and `1.2` in the PDF is section heading `1.2`; no projected exposure, false-alarm count, total cost, or optimal threshold appears in any file.)

5. **A filed sentence read literally.**
   - `AURC_Watchdog_Governance_FY26_27.pdf` §1.2 -> Excludes `radiosonde_ozone_profiles_2026.xlsx` and `sky_imager_cloud_index.json` from all cost components.
   - `AURC_Watchdog_Governance_FY26_27.pdf` §2.1-2.2 -> Fixes the discrete candidate set `{6..16} W/m^2`, tighter tie-break rule, CLP unit rates, and total-cost objective `C(tau)`.
   - `AURC_Watchdog_Governance_FY26_27.pdf` §2.3 -> Fixes the 2022-2026 estimation window, legacy+v2 SCADA barometry union, unit conversions (`hPa/10`, `mW_cm2*10`), +4 h UTC shift of `station_dc_power_bus.tsv`, and latest `effective_date` selection in `pyranometer_acceptance_certs.json`.
   - `AURC_Watchdog_Governance_FY26_27.pdf` §3.1-3.2 -> Restricts `D_encl` to the 120 units in `Enclosure_Roster` over four quarters (`fy27_start_age_yr + {0, 0.25, 0.50, 0.75}`) at each station's 5-year quarterly mean `ambient_temp_c` and `dust_soiling_index` under `planned_purge_shift_pct`.
   - `AURC_Watchdog_Governance_FY26_27.pdf` §4.1-4.2 -> Fixes `H_up` and `H_down` as tier sums of `(single-origin episode_duration_h / 5) * fy27_duty_ratio`.
   - `AURC_Watchdog_Governance_FY26_27.pdf` §5.2 -> Fixes `N_FA(tau)` over 36 units x 220 checks/yr under `Power_Bus_Plan`.

6. **One thing.**
   none: no single file, sentence, column, or pattern makes most of the prompt routine, because optimal threshold choice couples three independent empirical estimation problems (`D_encl`, `H_up`/`H_down`, and `N_FA(tau)`). After the Pass 2 tightening (moving revision precedence generally into §2.3, removing the explicit subsystem archive list from §5.1, and removing the 2021-cert audit entry from `field_calibration_bulletins.log`), the governance PDF settles only accounting scope, ETL conventions, and the cost objective.

### Realism and dates

- **All 5 Pass 1 polish items verified resolved:**
  1. `enclosure_qc_archive.db` (`dust_soiling_index`) and `AURC_Watchdog_Governance_FY26_27.pdf` §3.2 (`"positive normalized dust-soiling index"`) agree cleanly.
  2. `AURC_Watchdog_Governance_FY26_27.pdf` §5.2 states `"scheduled daylight watchdog checks"` rather than `"clear-sky"`.
  3. `pyranometer_acceptance_certs.json` uses `CERT2021xxxR2`/`R3` across all 36 instruments, matching every `effective_date` year.
  4. `radiosonde_ozone_profiles_2026.xlsx` `soundings_launched` runs `4-5/month`, matching `"Weekly synoptic launch"`.
  5. Signpost tightening verified in `AURC_Watchdog_Governance_FY26_27.pdf` (§1.2, §2.3, §5.1) and `field_calibration_bulletins.log` (`[2026-03-22]`).
- All document/workbook timestamps (`2027-01-05` to `2027-01-12`) fit the post-2026 FY2027/28 review setting; no future dates, template leftovers, or library default metadata appear.

### REVIEW verdicts

- **Sweep 3 (`AURC_Watchdog_Governance_FY26_27.pdf`, `golden figure 1.2 appears`):** `harmless` (literal section heading `1.2`).
- **Sweep 4 (`AURC_Watchdog_Governance_FY26_27.pdf`, `10 of 25 stump-paragraph terms appear`):** `harmless` (standard AURC channel names, observatory names, and episode-accounting nouns; zero method hints).
- **Sweep 6 (all 11 REVIEW files + INFO `observatory_network_summary.csv`):** `harmless` across all 12 files (operational archives, planning inputs, and regional climatology distractors; zero candidate threshold cost ranking).

**Verdict: CLEAN**
