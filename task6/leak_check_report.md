# leak check, task6

**Verdict: REVIEW.** 15 files read, 65 golden figures and 4 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: golden, service, missed, architecture, hourly, journey-search, accounts, reading, survey, services, points, gullhaven, partner-gateway, export, graded, dropped, record, default, payments, notifications, standard, places, counts, margin, decisive

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `SPP-QA-2027_Line_Qualification_Standard.pdf`: 6 of 25 stump-paragraph terms appear (service, hourly, export, record, standard, counts); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated `leak-reader` pass (2026-12-10) on fresh scratch copy of `prompt.txt` (`8bfa1ec5daab6028479aa6f51be49034`) and `target.zip` (`febf5ea3452dedb171193487ecd765fe`).

### Questions 1 to 6

1. **A method or step announced.** No analytical/statistical method is announced for any of the three component models (no drift/measurement-error adjustment, no sampling-bias correction, no hourly/nonlinear burn-in specification). Only estimand definitions, planning-table filters, grade-mix weighting, and data-hygiene steps are stated:
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 2.2): `"The 2027 visual-inspection rejection rate is the expected count of visually non-conforming lots per 1,000 total produced wafer lots across all planned 2027 production batches, weighted by each line's approved 2027 STANDARD and HIGH_DENSITY product-grade mix (plan_status = APPROVED_2027 in the 2027 production plan workbook)."`
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 2.3): `"The 2027 burn-in stress fault rate is the expected count of burn-in stress fault lots per 1,000 planned 2027 wafer lots evaluated under each line's approved 2027 shift schedule (plan_status = APPROVED_2027 in the 2027 operating schedules workbook) and the Kansai Reference Meteorological Year ambient temperature profile."`
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 3.1): `"Historical exports from Q1 2024 carrying legacy line identifiers map to canonical Kansai line codes through the line code crosswalk. Exact duplicate ingestion records in telemetry, assay, or inspection extracts are removed once on primary record keys, and superseded DRAFT_2026 planning rows are excluded. Qualification workbooks shall document 2026 historical verification checks supporting the 2027 projections."`
   - `Q4_2026_Pre_Audit_Closeout_Summary.docx` (para. 2): `"Two routine operational housekeeping notes apply to the raw exports. First, early Q1 2024 plant historian records retain pre-consolidation site-letter line codes prior to our April 2024 ERP migration; the master crosswalk maps every legacy code and campus identifier to its active Kansai line code. Second, preliminary October 2026 planning sheets remain archived in the workbooks under status DRAFT_2026 alongside the signed-off APPROVED_2027 tables for version history traceability."`
   - Borderline factual pointer (not a method): `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 2.1) notes `"Production lots are assayed across central Kansai metrology laboratory analyzers with multiple replicate measurements per lot"` and `"Central Kansai metrology laboratory analyzers undergo scheduled preventive maintenance and periodic calibration resets recorded in the laboratory equipment service log."` This identifies relevant inputs without announcing any drift or variance-deconvolution method.

2. **Candidates already ranked.** none

3. **A helper-only artifact.** No analyst-only README or data dictionary exists. `Q4_2026_Pre_Audit_Closeout_Summary.docx` is a 227-word data-freeze memo whose housekeeping paragraph reinforces the Q1 2024 crosswalk and `DRAFT_2026` archiving already stated in `SPP-QA-2027` Sec 3.1, and `production_plan_2027.xlsx` includes a reference `Site_Crosswalk` tab mirroring `line_code_crosswalk.csv`. Neither states any analytical method or answer.

4. **An answer leak.** none

5. **A filed sentence read literally.**
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 1.2): additive sum `(a) + (b) + (c)` per 1,000 planned 2027 wafer lots across the seven active Kansai lines.
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 1.3): exact unrounded cutoff at `60.0` (`>= 60.0` Mandatory Line Remediation; `< 60.0` Full Grade-1 Renewal).
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 2.1): assay OOS is true underlying trace-impurity concentration `> 20.0 ppm` (tightened from 2024-2026 legacy `25.0 ppm`).
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 2.2): visual-QC denominator is all produced wafer lots weighted by `APPROVED_2027` grade mix in `production_plan_2027.xlsx`.
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 2.3): burn-in fault rate evaluated under `APPROVED_2027` shift schedule in `operating_schedules_2027.xlsx` and `reference_ambient_2027.csv`.
   - `SPP-QA-2027_Line_Qualification_Standard.pdf` (Sec 3.1): Q1 2024 crosswalk remap, primary-key exact deduplication, `DRAFT_2026` exclusion, and 2026 historical verification checks.

6. **One thing.** none: no single file, sentence, column, or planted pattern settles most of the prompt, because the three component rates draw from disjoint operational groups with independent analytical problems (assay calibration/repeatability variance separation, adaptive visual inspection sampling correction, and daily-to-hourly ambient-load phase modeling).

### Realism and dates

- Dates and OOXML/PDF metadata are consistent (all historical extracts close 2026-12-31, before the 2027-01-08 memo; leap day 2024-02-29 handled cleanly; no template/library leftovers).
- Minor synthetic-world observations noted by reader (no leak or determinism impact): Dec 2023 opening calibration resets (one per analyzer), cross-campus ambient spread across Kansai sites, equal 30,000-lot roster lengths per line, 7-day `DRAFT_2026` preview in hourly schedules, post-migration canonical prefix on Q1 2024 batch/lot IDs, Jan 1 ESD cert rows, and 3-line Sec 3.2 on Page 2 of PDF.

### REVIEW verdicts

- **Sweep 4 (`SPP-QA-2027_Line_Qualification_Standard.pdf`: `service, hourly, export, record, standard, counts`)**: **harmless**. Standard institutional quality-protocol terminology defining scope, grain, and archive conformance; neither `SPP-QA-2027` nor `Q4_2026_Pre_Audit_Closeout_Summary.docx` announces any analytical or statistical method.
- **Non-sweep-4 REVIEW lines**: none (sweeps 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, and 12 are all clean/PASS).
