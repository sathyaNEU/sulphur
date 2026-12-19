# leak check, dr_task2

**Verdict: REVIEW.** 12 files read, 47 golden figures and 21 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: golden, roster, missed, multivariate, standard, certified, reflex, rigorous, compliant, falsely, turnaround, missing, curved, physical, result, operational, viesr-, linkage, advection, crossings, priority-flood, variants, fast-mcd, off-stoichiometric, regression

## 1 file names (REVIEW 2)
- **REVIEW** `antwerp_lock_barge_transits_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `viesr_permit_compliance_memos_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `viesr_facility_permit_register.html`: golden figure 10.0 appears: ...>26</td><td class='num'>15.0%</td><td class='num'>10.0%</td><td>VLAREM-ANT-2021-0118</td></tr><tr><td>FA...
- **REVIEW** `viesr_facility_permit_register.html`: golden figure 15.0 appears: ...ASS_1A</td><td class='num'>26</td><td class='num'>15.0%</td><td class='num'>10.0%</td><td>VLAREM-ANT-202...
- **REVIEW** `viesr_permit_compliance_memos_2026.txt`: golden figure 10.0 appears: ...n off-regime shift share greater than or equal to 10.0% breaches Gate 3. 3. 2027 MANDATORY CONTINUO...
- **REVIEW** `viesr_permit_compliance_memos_2026.txt`: golden figure 15.0 appears: ...TION_INLET). A share greater than or equal to 15.0% uncontained (equivalently less than 85.0% lined...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `viesr_permit_compliance_memos_2026.txt`: 5 of 25 stump-paragraph terms appear (roster, certified, turnaround, physical, viesr-); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `viesr_facility_permit_register.html`: names 19 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 5)
- **REVIEW** `ambient_perimeter_exceedances_2026.csv`: columns a generator names and an organisation does not: qa_flag
- **REVIEW** `facility_multiparameter_cems_2026.csv`: columns a generator names and an organisation does not: qa_flag
- **REVIEW** `facility_storm_sump_logs_2026.csv`: columns a generator names and an organisation does not: qa_flag
- **REVIEW** `flanders_met_10min_2026.csv`: columns a generator names and an organisation does not: ambient_temp_c, qa_flag
- **REVIEW** `scheldt_berth_dredging_permits_2026.xlsx`: columns a generator names and an organisation does not: dredged_actual_m3

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `viesr_facility_permit_register.html`: names 4 column(s) of the data files verbatim (facility_id, qa_flag, status_code, zone_class): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Cold read of isolated scratch copy (`prompt.txt` and `target/*` only, 12 files, `target.zip` md5 `312744c76732f3c5414fa19b38afc848`):

- **1. Method or step announced:** None. Governing memo and email thread define statutory windows (`2026-12-31 23:59:59 CET`), regulated universe (`FAC-01`..`FAC-14`), QA exclusions (`CAL_SPAN`, `MAINT_TURNAROUND`, `TELEM_DROP`, `AUDIT_HOLD`), episode deduplication (`corridor_episode_id` anchored on peak-concentration arrival), active chemical yard footprint (`PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`), Gate 3 `99%` chi-square `df = 5` (`15.086`) boundary conditioned on `steam_load_pct` and `ambient_temp_c`, and logical-OR MCCO certification without announcing any advection, topographic routing, or high-breakdown multivariate regression method.
- **2. Candidates already ranked:** None. All 14 facilities listed neutrally in ID order across all tables and files.
- **3. Helper-only artifact:** None. All 12 files serve authentic institutional or regional record roles, including two unlabelled waterway records (`scheldt_berth_dredging_permits_2026.xlsx`, `antwerp_lock_barge_transits_2026.txt`).
- **4. Answer leak:** None. Zero breaching labels, zero graded metrics, zero generator/design vocabulary.
- **5. Filed sentence read literally:** All statutory cutoff, counting, footprint, covariate, and inclusive `>=` logical-OR sentences match operational rules verbatim.
- **6. One thing:** None. All three gates require genuine independent quantitative domain analysis.
- **Realism and dates:** All 2026 operational data strictly within `2026-01-01`..`2026-12-31`; post-close documents `2026-12-31`..`2027-01-04` (calendar-exact weekdays, strictly <= `2027-01-05` setting). Proactive REVIEW checks all **harmless**.

**Verdict: CLEAR**
