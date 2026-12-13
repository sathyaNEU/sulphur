# leak check, ag_task13

**Verdict: REVIEW.** 12 files read, 40 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, result, clearing, schedule, bv-ffr-, repowered, section, margin, simultaneous, structural, inverse, hurried, dropping, method, shortcut, headroom, independent, annual, distinct, reliability, derate, endogeneity, golden, rigorous, reflex

## 1 file names (REVIEW 1)
- **REVIEW** `bow_valley_scada_historian_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 100 appears: ...t tiers (T040: 40 MW, T060: 60 MW, T080: 80 MW, T100: 100 MW, T120: 120 MW, T140: 140 MW) prior to the...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.3 appears: ...8.76 times the 2028 hourly mean clearing price). 2.3 Expected Annual Forced Curtailment Exposure (E_tr...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.1 appears: ...Required Component Estimates and Reporting Basis 2.1 Effective Continuous Fast-Ramp Headroom (C_eff, M...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.2 appears: ...lot modules with independent PMU audit metering. 2.2 Projected 2028 Annual Net Clearing Margin (R_net,...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: 8 of 25 stump-paragraph terms appear (clearing, schedule, bv-ffr-, margin, simultaneous, headroom); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: names 4 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 5)
- **REVIEW** `bank_dispatch_telemetry_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `commissioning_ramp_tests_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `dcs_curtailment_trips_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `lh2_cryo_trailer_boiloff_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `ro_feedwater_conductivity_2027.csv`: columns a generator names and an organisation does not: resin_regen_flag

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 3 file categories: code, document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated read performed on a scratch copy containing only `prompt.txt` (MD5 `3eefd8fe417e28cabc8697a436e5fcd2`) and the 12 files in `target/` (`target.zip` MD5 `e8950f4f896a5a9c3f62cd5088fbf425`), without reading `DESIGN_NOTE.md`, `submission.md`, `generator/`, or `golden/`.

### Questions 1 to 6

1. **A method or step announced.** None. No statistical or econometric estimation method is announced anywhere in `prompt.txt`, `schedule_bv_ffr_2028.pdf`, `plant_dispatch_envelope_2028.xlsx`, `strathmore_utility_water_tariff_2028.xlsx`, or `bow_valley_scada_historian_etl.py`. `prompt.txt` is clean (no methodology hints, no file whitelists, no AI-template phrasing, no ampersands or special characters). `schedule_bv_ffr_2028.pdf` states only operational telemetry hygiene (Section 1.2), asset context and estimands (Sections 2.1-2.3), and the contractual settlement formula and discrete argmax rule (Sections 3.1-3.2).
2. **Candidates already ranked.** None. `schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx` list `T040` through `T140` (`40, 60, 80, 100, 120, 140 MW`) solely as discrete contract block definitions with no scores or rankings.
3. **A helper-only artifact.** None. `bow_valley_scada_historian_etl.py` is an in-fiction Strathmore SCADA/historian staging ETL (`PIPELINE_VERSION = "4.3.0"`, `FACILITY_CODE = "BVHS-STRATHMORE-AB"`) performing row-level conformation on the four raw gateway CSV streams only (no joins, no modeling, no 2028 outlook or intertie ingestion, no bid-tier calculation, no analytical file whitelist).
4. **An answer leak.** None. No figure, variable, comment, CLI help string, or filename reads as the answer rather than contractual or operational context.
5. **A filed sentence read literally.** Schedule BV-FFR-2028 Sections 1.1, 1.2, 2.2, and 3.1-3.2 fix the `8,760`-hour contract basis (excl. Feb 29), excluded diagnostic status tokens and latest-transmission canonical MW/UTC hygiene, `R_net` unit conversion (`8.76` times 2028 hourly mean clearing price), and the contractual valuation formula `V(K)` without leaking any empirical estimation method.
6. **One thing.** None. Running the staging ETL and reading `schedule_bv_ffr_2028.pdf` settles data hygiene and contract arithmetic only; all three empirical components (`C_eff`, `R_net`, `E_trip(K)`) remain genuine open empirical analyses.

### Realism and dates

All historical CSVs end on or before `2027-12-31`, `strathmore_utility_water_tariff_2028.xlsx` is effective `2028-01-01`, `aeso_2028_wind_reserve_outlook.csv` is the forward 2028 outlook, and all 12 ZIP mtimes sit on distinct weekday business hours on or before `2028-01-12` (`2028-01-03` through `2028-01-11`).

### REVIEW verdicts

- `bow_valley_scada_historian_etl.py` (Sec. 1 file names): **harmless** - in-fiction Strathmore SCADA/historian staging ETL performing row-level conformation only.
- `schedule_bv_ffr_2028.pdf` golden figure `100` and section headings `2.1`, `2.2`, `2.3` (Sec. 3 answer figures): **harmless** - `100` appears solely inside the symmetric contractual tier list `T040` through `T140`, and `2.1`/`2.2`/`2.3` are schedule section headings.
- `schedule_bv_ffr_2028.pdf` 8 of 25 stump-paragraph terms (Sec. 4 design-note vocabulary): **harmless** - routine contractual/domain terms only; none of the analytical move terms appear.
- `schedule_bv_ffr_2028.pdf` 4 of 8 answer-set candidates beside numbers (Sec. 6 ranking artifacts): **harmless** - discrete MW block definitions and physical bank/allocation context only; no ranking.
- `ambient_temp_c` across four operational CSVs and `resin_regen_flag` in `ro_feedwater_conductivity_2027.csv` (Sec. 8 column names): **harmless** - standard SCADA outdoor temperature and water-treatment ion-exchange regeneration fields.

Verdict: NO LEAK
