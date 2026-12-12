# leak check, task22

**Verdict: REVIEW.** 16 files read, 47 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: calendar, reflex, missed, cutoff, routes, golden, rigorous, generous, profile, corridors, adequacy, single, shortcut, distinct, co-generator, validation, standard, battery, misses, dropped, member, spread, careful, result, weekly

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `caledonian_winter28_adequacy_brief.pdf`: 5 of 25 stump-paragraph terms appear (calendar, corridors, adequacy, standard, weekly); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `caledonian_winter28_adequacy_brief.pdf`: names 3 of 5 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `operating_calendar_fy24_fy28.csv`: 93 ISO dates after 2027-05-10, e.g. 2027-05-16, 2027-05-17, 2027-05-23, 2027-05-24, 2027-05-30

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2, 2026-12-12, isolated leak-reader)

**Verdict: PASS (0 leaks; all 3 mechanical REVIEW lines ruled harmless).**

### Questions 1 to 6
1. **A method or step announced:** none. No analytical model, functional form, causal estimator, or data-cleaning procedure is announced anywhere in `prompt.txt` or `target/`. `caledonian_winter28_adequacy_brief.pdf` states only commercial valuation rules, accounting boundaries, populations, windows, and the out-of-time accuracy criterion.
2. **Candidates already ranked:** none. Table 1 lists `P08_Nov` through `P12_Mar` chronologically with operating week numbers, date ranges, and 28-day lengths only.
3. **A helper-only artifact:** none. All 16 shipped files serve plausible utility operational, register, calendar, planning, or routine maintenance functions; no README, data dictionary, or analyst helper file is present.
4. **An answer leak:** none. No computed E1, E2, E3, Net VoLL figure, commitment total, or call-off decision appears anywhere in `target/`.
5. **A filed sentence read literally:** Sections 2 through 6 of `caledonian_winter28_adequacy_brief.pdf` pin flat GB VoLL (`GBP 17,000/MWh`), `Net_VoLL(p) = E1(p) + E2(p) - E3(p)`, inclusive `>= GBP 12.00M` call-off threshold, circuit-age anchor (`2027-04-04` + 1yr), 30-year 1997-2027 unweighted 4-zone daily climate normal including 29 February 2028, incremental TSO-DNO net relief, and active deduplicated records through `2027-04-04`, leaving all three empirical estimators open.
6. **One thing:** none. Each stream turns on multi-table empirical estimation rather than a single field, code, unit, definition, or stated procedure.

### Realism and dates
All 16 file mtimes are distinct and on or before `2027-05-10`, PDF metadata (`LibreOffice 24.2` / `Writer`, author `Rhys Brown`, `2027-05-10`) and XLSX metadata (`Microsoft Excel`, author `Kevin Fraser`, no hidden sheets/comments) are clean, historical archives close cleanly on `2027-04-04`, and `scotland_met_daily_1997_2027.csv` is chronologically interleaved.

### REVIEW verdicts
1. `caledonian_winter28_adequacy_brief.pdf` (domain terms `calendar`, `corridors`, `adequacy`, `standard`, `weekly`): **harmless** (ordinary Scottish transmission-operations prose; confirms zero method hints, zero distractor mentions, and zero Layer-1 cleaning checklists).
2. `caledonian_winter28_adequacy_brief.pdf` (period codes beside numbers): **harmless** (chronological Table 1 operating weeks and 28-day lengths only, unranked).
3. `operating_calendar_fy24_fy28.csv` (93 ISO dates after `2027-05-10`): **harmless** (pre-published FY2027/28 Monday-to-Sunday operating-week schedule boundaries with zero forward realized data).

