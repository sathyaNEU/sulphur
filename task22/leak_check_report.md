# leak check, task22

**Verdict: REVIEW.** 15 files read, 72 golden figures and 2 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: kamenice, bystrice, dolina, hradiste, slatina, reflex, missed, conversion, pumping, golden, shortcut, skalka, independent, burden, staggered, register, scaling, distinct, thermal, hydraulic, renewal, verified, telemetry, supply, crosswalk

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `schedule_dh7_capital_standard.pdf`: candidate 'Schedule DH' sits beside decision vocabulary: ...e ranked in descending order of projected 2027 distribution energy burden B_i against the Schedule DH-7 modernization efficiency screen of 1,710.0 thousand CZK per route kilometer-year (incl...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `mts_telemetry_and_dispatch_protocol.pdf`: 5 of 25 stump-paragraph terms appear (conversion, thermal, hydraulic, telemetry, supply); read whether the document names the move
- **REVIEW** `schedule_dh7_capital_standard.pdf`: 7 of 25 stump-paragraph terms appear (conversion, pumping, independent, burden, thermal, hydraulic); read whether the document names the move

## 8 column names (REVIEW 4)
- **REVIEW** `chmi_moravia_hydro_1997_2026.csv`: columns a generator names and an organisation does not: air_temp_c, soil_temp_c
- **REVIEW** `scada_hydraulic_halfday_2021_2026.csv`: columns a generator names and an organisation does not: outdoor_temp_c, supply_temp_c, return_temp_c, plant_derate_flag, telemetry_flag
- **REVIEW** `supply_temp_schedule_2027.xlsx`: columns a generator names and an organisation does not: forecast_outdoor_temp_c, filed_supply_temp_c
- **REVIEW** `trunk_branch_thermal_telemetry_2019_2026.csv`: columns a generator names and an organisation does not: mean_water_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Pass 2 isolated read on fresh scratch copy `/tmp/leak-task22/` (`prompt.txt` and all 15 files from `target.zip`, after Pass 1 realism and helper-artifact polish):

### Questions 1 to 6

1. **A method or step announced:** None for the three core physical/statistical models (hydrological moisture-transmittance, low-temperature hydraulic pinch/pumping, and competing-risk valve renewal). Governance rules, scope exclusions, burden identity, evaluation windows, ETL cleaning rules, and SI conversion constants (`0.6048`, `860.01`) are filed in `schedule_dh7_capital_standard.pdf` and `mts_telemetry_and_dispatch_protocol.pdf`.
2. **Candidates already ranked:** `none`. All loop tables are sorted alphabetically (or by `JM-01`..`JM-08` pre-2023) and neither PDF names any individual loop.
3. **A helper-only artifact:** `none`. Every file serves a plausible utility, financial-control, or meteorological operational role (including `historical_operating_summary_2021_2026.xlsx` carrying delivered heat, billed revenue, makeup water, and operating volumes, and `mts_telemetry_and_dispatch_protocol.pdf` carrying EN 1434 meter accuracy, 1.6 MPa header limits, and lock-out safety SOPs).
4. **An answer leak:** `none`. Zero projected 2027 losses, burdens, winners, hidden sheets, comments, or formulas in any shipped input file.
5. **A filed sentence read literally:** Every filed governance sentence in `schedule_dh7_capital_standard.pdf` Sec. 1-4 and `mts_telemetry_and_dispatch_protocol.pdf` Sec. 2-4 executes literally to the golden specification (active networks only; `B_i` formula and `1,710.0` inclusive screen; 30-yr 1997-2026 CHMI normal over 52 weeks; 730 half-days of 2027 schedule; 365-day seasonal active-substation valve bypass with 2026-end state and continued 2027 GEN1->GEN2 conversions).
6. **One thing:** No single file, sentence, column, or pattern makes most of the prompt routine. All three asked 2027 projections turn on genuine quantitative analysis; only scope filtering, ETL cleaning, and the final Schedule DH-7 burden formula follow stated definitions.

### Realism and dates

- **Dates after 2027-01-08:** `none`. All mtimes (`2026-11-18` to `2027-01-07`), internal Office timestamps, PDF effective dates, and historical records (`<= 2026-12-31`) precede `as_of = 2027-01-08`. All Pass 1 mechanical/helper tells (helper-only operating summary, PDF orphan pages, alphabetical `JM-01..JM-08`, trailing high-ID test/cancelled blocks, Sunday arrears stamp, fixed `10:00:00` decommissioned timestamps, modulo-5 van depots) were resolved in the Pass 1 generator rebuild. Remaining benign synthetic-simulation textures (8 branches / 300 active substations per loop, continuous-time 24/7 valve arrivals) are inherent to the frozen `core.py` stochastic simulator and carry zero answer or method signal.

### REVIEW verdicts

- Sweep 3 `schedule_dh7_capital_standard.pdf`: **harmless** (formal regulatory standard defining scope, `B_i`, `1,710.0` screen, windows, and July 2025 directive; zero loop names or answers).
- Sweep 4 `mts_telemetry_and_dispatch_protocol.pdf` & `schedule_dh7_capital_standard.pdf` (ruled by main thread): **harmless** (`conversion`, `telemetry`, `tariff`, `independent` are native Schedule DH-7 regulatory/utility domain nouns, never method instructions).
- Sweep 8 `chmi_moravia_hydro_1997_2026.csv` (`air_temp_c`, `soil_temp_c`): **harmless** (standard CHMI meteorological station columns).
- Sweep 8 `scada_hydraulic_halfday_2021_2026.csv` (`outdoor_temp_c`, `supply_temp_c`, `return_temp_c`, `plant_derate_flag`, `telemetry_flag`): **harmless** (standard district-heating SCADA header measurements and audit status indicators).
- Sweep 8 `supply_temp_schedule_2027.xlsx` (`forecast_outdoor_temp_c`, `filed_supply_temp_c`): **harmless** (required filed 2027 supply schedule columns).
- Sweep 8 `trunk_branch_thermal_telemetry_2019_2026.csv` (`mean_water_temp_c`): **harmless** (standard buried trunk thermal metering column).
