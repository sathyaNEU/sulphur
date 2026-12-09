# leak check, ag_task5

**Verdict: REVIEW.** 18 files read, 62 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: attrition, survival, removal, missed, shortcut, wear-out, operator-hours, shifts, hazard, exponential, right-censored, standard, vibration, pneumatic, method, trailing, held-out, reflex, native-unit, rigorous, biomechanical, carryover, recovery, serialized, tonnage

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: 4 of 25 stump-paragraph terms appear (missed, operator-hours, standard, vibration); read whether the document names the move
- **REVIEW** `LPA_Plant_Operations_Charter_2026.pdf`: 6 of 25 stump-paragraph terms appear (removal, wear-out, shifts, standard, vibration, pneumatic); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 2)
- **REVIEW** `production_schedule_and_staffing_2027.xlsx`: names 8 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `LPA_Plant_Operations_Charter_2026.pdf`: names 8 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `cell_code_crosswalk.csv`: names 8 of 11 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `production_schedule_and_staffing_2027.xlsx`: 1686 ISO dates after 2026-12-31, e.g. 2027-01-02, 2027-01-03, 2027-01-04, 2027-01-05, 2027-01-07

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 18 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

---

## Isolated Leak Reader Clearance (Pass 2, 2026-12-08)

- **Audit workspace**: `/tmp/leak-ag_task5/` (`prompt.txt` `3a8ccc6cf72726526e937197b245ffd9`, 18 files matching `target.zip` `7f9914d1bd40e7c9dd3a89a28a234ad0`).
- **Q1 (Answer/ranking/golden-figure leaks)**: None. Zero answers, rankings, cutoff margins, or golden figures appear in `prompt.txt` or any of the 18 input files.
- **Q2 (Governance PDFs operational WHAT only)**: Clean. `LPA_Ergonomic_Safety_Standard_2027.pdf` and `LPA_Plant_Operations_Charter_2026.pdf` define review scope, additive risk accounting, the 20.00 threshold, the 1 April 2024 cell-code migration, and the `REPLACE_ON_REMOVAL` program without quoting filter tokens (`plan_status`, `DRAFT_2026`, `APPROVED_2027`), naming distractors, listing H9 column catalogs, or hinting at any analytical model or stump.
- **Q3 (Pre-computed columns, hidden content, toolchain tells)**: Clean. Zero pre-computed exposure/model columns across all 12 CSVs; zero hidden sheets, comments, or formulas across all 3 XLSXs; container gate PASS (`0 FAIL, 0 WARN`).
- **Q4-Q5 (Dates, metadata, realism)**: All historical logs end on or before `2026-12-31`; distinct PDF/XLSX metadata timestamps through `2026-12-31`; zero `-0.00`; exact 2027 schedule and tool-fleet reconciliations (`448,480` planned hours, 560 active tools); pre-2024-04-01 legacy cell codes verified; max 1 `RESTRICTED_DUTY` per operator-day.
- **Q6 (Mechanical REVIEW rulings)**: All 4 mechanical REVIEW lines ruled **harmless** (`LPA_Ergonomic_Safety_Standard_2027.pdf` ordinary safety-standard definitions; `LPA_Plant_Operations_Charter_2026.pdf` ordinary plant operations governance; `production_schedule_and_staffing_2027.xlsx` canonical cell-order 2027 inputs and 1,686 forward 2027 crew shift calendar dates).
- **Verdict**: `CLEAR`
