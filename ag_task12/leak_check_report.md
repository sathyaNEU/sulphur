# leak check, ag_task12

**Verdict: REVIEW.** 16 files read, 54 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: waik-dairy, auck-tech, tara-energy, cant-logi, spread, primary, buyout, rigorous, historical, missed, linked, workout, shortcut, checks, credit, closed, hawk-food, direct, out-of-time, overdraft, co-guarantee, excess, spillover, non-buyout, policy

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `sme_workout_resolutions_2020_2026.csv`: golden figure 139.44 appears: ...-010452,WMB-R6,2022-12-23,2023-06-29,CROWN_BUYOUT,139.44,11.29 WKT-2022-010474,WMB-R6,2022-12-23,2023-08-1...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `Waitemata_Capital_Allocation_Policy_2027.pdf`: 10 of 25 stump-paragraph terms appear (spread, primary, buyout, linked, workout, credit); read whether the document names the move
- **REVIEW** `Waitemata_SME_Facility_Operations_Guide_2026.pdf`: 10 of 25 stump-paragraph terms appear (spread, primary, buyout, historical, linked, workout); read whether the document names the move
- **REVIEW** `crown_buyout_winddown_notice_2026.pdf`: 5 of 25 stump-paragraph terms appear (buyout, historical, workout, credit, co-guarantee); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `expansion_proposals_2027.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `historical_book_credit_summary_2020_2026.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `regional_book_crosswalk.csv`: names 6 of 8 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files[8].description shares the design note's stump vocabulary (primary, historical, overdraft): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read (Pass 2, isolated leak-reader)

### Questions 1 to 6

1. **A method or step announced.** No analytical or statistical estimation method (such as regression specification, selection modeling, drawdown saturation modeling, or survival/competing-risks estimation) is announced in any file. Only governance scope, accounting identities, target populations, the pricing tariff, and standard core-banking extract hygiene are stated.
2. **Candidates already ranked.** None. Neither `expansion_proposals_2027.xlsx` nor `historical_book_credit_summary_2020_2026.xlsx` ranks or scores the six books on the 2027 decision question.
3. **A helper-only artifact.** None. All 16 files have legitimate banking purposes.
4. **An answer leak.** None. No document, table, or individual record reads as a 2027 portfolio projection or names a winning regional book.
5. **A filed sentence read literally.** Policy Sec. 1.1, Sec. 2, Sec. 2.1, Sec. 2.2, Sec. 2.3, Operations Guide Sec. 1-2, and Crown Buyout Winddown Notice Sec. 2-3 fix only the binding scope, ECL and Net Return accounting identities, target populations, 36-month post-buyout workout horizon, pricing grid, legacy code crosswalk, and duplicate removal.
6. **One thing.** None. No single file, sentence, column, or planted pattern makes the prompt routine; all three core metrics require substantive microdata modeling.

### Realism and dates

- Matured 2021-2025 12-month offer window (`2021-01-04` through `2025-12-31`) closes cleanly on or before `2026-12-31`.
- Weekend-free workout `default_date` and `resolution_date` confirmed across all inspected slices; NZ public holidays skipped; legacy-to-canonical cutover occurs cleanly between `2023-12-29` and `2024-01-03`.
- Authentic NZ commercial banking status vocabulary (`CURED`, `RECEIVERSHIP_LIQ`, `CROWN_BUYOUT`, `IN_WORKOUT`; `ACCEPTED`/`DECLINED`; `DEFAULT`/`PERFORMING`; `BINDING_2027`/`DRAFT_2026`).
- Three retail banking distractors carry no distractor or out-of-scope banners.

### REVIEW verdicts

- **REVIEW 1 (Sweep 3):** `harmless` (single coincidental loan EAD `139.44` NZD k in a 13,200-row workout ledger).
- **REVIEW 2 (Sweep 4):** `harmless` (standard commercial banking and IFRS 9 capital policy terms in `Waitemata_Capital_Allocation_Policy_2027.pdf`).
- **REVIEW 3 (Sweep 4):** `harmless` (standard operational banking documentation terms in `Waitemata_SME_Facility_Operations_Guide_2026.pdf`).
- **REVIEW 4 (Sweep 4):** `harmless` (standard workout and statutory-scheme terminology in `crown_buyout_winddown_notice_2026.pdf`).
- **REVIEW 5 (Sweep 6):** `harmless` (`expansion_proposals_2027.xlsx` lists binding inputs in proposal ID order only, unranked).
- **REVIEW 6 (Sweep 6):** `harmless` (`historical_book_credit_summary_2020_2026.xlsx` reconciles deduplicated 2020-2026 historical archives in canonical desk order only, unranked).
- **REVIEW 7 (Sweep 13):** `harmless` (`metadata.json` `files[8].description` neutrally describes `primary_overdraft_drawdowns_2022_2026.csv` using ordinary product nouns `primary`, `historical`, and `overdraft`; zero method hint, and `metadata.json` is not inside `target.zip`).

**Verdict: CLEAR**
