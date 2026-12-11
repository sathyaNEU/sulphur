# leak check, ag_task3

**Verdict: REVIEW.** 15 files read, 69 golden figures and 1 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: lisb-tej, alga-far, beir-vis, weekly, dropped, sentinel, pooled, exposure, evidence, surveillance, equalisation, replicate, misclassified, hurried, clinic, syndromic, patient, encounter, step-by-step, unfinished, crosswalk, directed, nort-por, method, shortcut

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `IRVEP_Surveillance_Response_Standard_2027.pdf`: 11 of 25 stump-paragraph terms appear (lisb-tej, alga-far, weekly, sentinel, exposure, surveillance); read whether the document names the move
- **REVIEW** `IRVEP_Surveillance_Systems_Guide_2026.pdf`: 15 of 25 stump-paragraph terms appear (lisb-tej, alga-far, beir-vis, weekly, sentinel, exposure); read whether the document names the move

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 4)
- **REVIEW** `metadata.json`: files[1].description shares the design note's stump vocabulary (sentinel, clinic, syndromic): say what the task decides, not how
- **REVIEW** `metadata.json`: files[3].description shares the design note's stump vocabulary (weekly, sentinel, clinic, syndromic): say what the task decides, not how
- **REVIEW** `metadata.json`: files[8].description shares the design note's stump vocabulary (sentinel, surveillance, syndromic, patient): say what the task decides, not how
- **REVIEW** `metadata.json`: files[12].description shares the design note's stump vocabulary (weekly, sentinel, exposure): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated Pass 2 `leak-reader` (`46780112`, read-only on `/tmp/leak-ag_task3-v2/`, `prompt.txt` MD5 `ad7012386b37eda5015240edb2c13a45`, `target.zip` MD5 `232650bcbc72f267d425e9a3c23be6d4`):

- **REVIEW resolutions (6/6 harmless):**
  - `IRVEP_Surveillance_Response_Standard_2027.pdf` (design-note vocabulary): harmless. Defines active scope, the inclusive 90 excess episodes per 100,000 resident-months threshold, and the three statutory components without naming any statistical estimator, anti-shortcut coaching clause, or distractor filename.
  - `IRVEP_Surveillance_Systems_Guide_2026.pdf` (design-note vocabulary): harmless. Documents legacy code cutover, mixed dates, duplicate retry handling, clinic registry structure, EHR platform cutover dates, and dual-assay lab workflows without naming any estimation move, spillover direction/lag, or platform dispersion comparison.
  - `metadata.json` (`files[1]`, `files[3]`, `files[8]`, `files[12]` descriptions): harmless. Factual archive descriptions of shipped files with zero method or answer disclosure.
- **Gates & realism:** Zero method or answer leaks, zero ranking artifacts, zero helper-only artifacts, container gate PASS (`0 FAIL, 0 WARN`), reconciled `historical_surveillance_bulletin_2024_2026.xlsx`, neutral `CLN-001..144` IDs, realistic workshop visits and supplier/date spread.

Verdict: CLEAR
