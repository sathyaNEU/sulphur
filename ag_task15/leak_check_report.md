# leak check, ag_task15

**Verdict: REVIEW.** 11 files read, 30 golden figures and 2 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: beyond, causal, quarter, missed, shortcut, post-enrollment, duration, coworking, schedule, physical, pre-enrollment, occupied, reconciliation, reflex, accounts, enrollment, rigorous, cutoff, renewal, one-fact, monthly, episodes, boolean, coverage, forward

## 1 file names (REVIEW 1)
- **REVIEW** `estates_and_telemetry_notes.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 8)
- **REVIEW** `pod_occupancy_episodes_2025_2026.csv`: golden figure 120.51 appears: ...CAM_MIL-POD02,2025-11-07,Friday,13:25:27,15:25:57,120.51,PIR-v4.2 EP-1027810,CAM_MIL,CAM_MIL-POD03,2025-11...
- **REVIEW** `pod_occupancy_episodes_2025_2026.csv`: golden figure 174.82 appears: ...LA_BLY-POD01,2026-08-11,Tuesday,14:24:09,17:18:58,174.82,PIR-v4.3b EP-0907490,GLA_BLY,GLA_BLY-POD02,2026-0...
- **REVIEW** `pod_occupancy_episodes_2025_2026.csv`: golden figure 115.00 appears: ...EXE_QUA-POD03,2026-02-13,Friday,11:01:38,12:56:38,115.00,PIR-v4.3b EP-1006471,EXE_QUA,EXE_QUA-POD03,2026-0...
- **REVIEW** `pod_occupancy_episodes_2025_2026.csv`: golden figure 128.02 appears: ..._AIR-POD04,2026-02-18,Wednesday,09:36:25,11:44:26,128.02,PIR-v4.3 EP-0828022,LEE_AIR,LEE_AIR-POD04,2026-02...
- **REVIEW** `pod_occupancy_episodes_2025_2026.csv`: golden figure 186.90 appears: ...RI_HAR-POD02,2025-11-18,Tuesday,12:25:37,15:32:31,186.90,PIR-v4.3 EP-0805024,BRI_HAR,BRI_HAR-POD02,2025-11...
- **REVIEW** `tenant_monthly_ops_2024_2026.csv`: golden figure 120.51 appears: ...40,31,NOT_ENROLLED,,-4.9065,0.37833,1270.98,35.93,120.51,EXPANSION_WATCH BF-25051,NOT_LAC,2025-01,Engineer...
- **REVIEW** `tenant_monthly_ops_2024_2026.csv`: golden figure 174.82 appears: ...31,11,NOT_ENROLLED,,-2.2526,0.41498,1237.75,35.64,174.82,MULTI_SITE_INTEREST BF-20488,REA_THA,2025-02,Crea...
- **REVIEW** `tenant_monthly_ops_2024_2026.csv`: golden figure 181.45 appears: ...63,50,NOT_ENROLLED,,-4.5656,0.39852,1362.74,37.08,181.45,RENEWAL_PREP BF-22563,NOT_LAC,2026-03,Regional_Se...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `bramley_flexplus_capex_memo_oct2026.docx`: 7 of 25 stump-paragraph terms appear (beyond, quarter, schedule, physical, accounts, renewal); read whether the document names the move
- **REVIEW** `estates_and_telemetry_notes.txt`: 6 of 25 stump-paragraph terms appear (coworking, schedule, physical, occupied, accounts, monthly); read whether the document names the move

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `hub_property_lease_schedule.tsv`: 16 ISO dates after 2026-10-31, e.g. 2030-06-30, 2030-09-30, 2030-12-31, 2031-03-31, 2031-06-30

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No analytical, statistical, geometric, or queueing estimation method is announced in any file. The governing policy memo (`bramley_flexplus_capex_memo_oct2026.docx`) and operational briefing (`estates_and_telemetry_notes.txt`) state only commercial-finance scope, window, population exclusions, P&L charge scope, GBP 8.40 net contribution per distinct pod visit, Wave-1/Wave-2 phasing, and open workday calendar basis. None hints at how to model structural-bay desk overhead, identify causal Flex-Plus subscription uplift and seat expansion, or recover individual pod visits from merged PIR occupancy intervals.
2. **Candidates already ranked.** `none`.
3. **A helper-only artifact.** `none`. `estates_and_telemetry_notes.txt` is an internal Estates & Workplace Operations briefing (28 Oct 2026) conveying operational context unavailable from raw tables without citing filenames, column names, or analytical procedures.
4. **An answer leak.** `none`. No shipped file contains any estimated uplift, expansion rate, floorplate overhead factor, pod visit count, quarterly/cumulative cash flow, or payback quarter.
5. **A filed sentence read literally.** Commercial-policy sentences in `bramley_flexplus_capex_memo_oct2026.docx` (Sec. 2-4) and `estates_and_telemetry_notes.txt` (Sec. 3) pin the undiscounted cumulative payback rule against GBP 1,645,000, the addressable scheduled renewal population (excluding `LOCKED_ANCHOR`, `EXITED_PRIOR`, and `NEW_SIGNUP_FY26`), 85.0% conversion, both recurring physical lease charge components, GBP 8.40/visit, Wave-1/Wave-2 launch timing, and outage-adjusted annualization to `open_workdays_fy26`, without leaking any analytical method or figure.
6. **One thing.** `none`. Each of the three cash-flow drivers requires substantive analysis of raw operational records rather than a single-field lookup or stated recipe.

### Realism and dates

All historical observations stop on or before `2026-10-30`; all 464 surveyor `survey_date` entries and all three distractor files fall on open UK business weekdays avoiding weekends and UK/Scottish bank holidays; all 16 hubs use geographically accurate regional RICS prefixes; `monthly_seat_rate_gbp` carries ~3.2% annual anniversary CPI steps; `EXITED_PRIOR` and `NEW_SIGNUP_FY26` cohorts produce an organic unbalanced panel with incrementing monthly `tenure_months`.

### REVIEW verdicts

- `1 file names` (`estates_and_telemetry_notes.txt`): `harmless` (internal operational briefing, not a dataset readme).
- `3 answer figures in the pack` (8 numeric coincidences in `pod_occupancy_episodes_2025_2026.csv` and `tenant_monthly_ops_2024_2026.csv`): `harmless` (random continuous row values in large operational logs).
- `4 design-note vocabulary` (`bramley_flexplus_capex_memo_oct2026.docx`, `estates_and_telemetry_notes.txt`): `harmless` (ordinary commercial-property and finance terminology).
- `9 dates after the setting` (`hub_property_lease_schedule.tsv` `lease_expiry_date`): `harmless` (future contractual head-lease expiry dates 2030-2033).

Verdict: CLEAR
