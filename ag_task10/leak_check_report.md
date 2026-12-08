# leak check, ag_task10

**Verdict: REVIEW.** 18 files read, 58 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: parent-group, stop-loss, branches, lyon-chim, nant-nava, toul-aero, switch, mars-port, lill-text, claims, cluster, missed, shortcut, industrial-corridor, machinery-breakdown, stras-mach, gren-elec, retain, held-out, compound, method, standard, volatility, compliance, reflex

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `MAIR_Reinsurance_Capital_Standard_2027.pdf`: 14 of 25 stump-paragraph terms appear (stop-loss, branches, lyon-chim, toul-aero, switch, mars-port); read whether the document names the move
- **REVIEW** `MAIR_Underwriting_Operations_Charter_2026.pdf`: 12 of 25 stump-paragraph terms appear (stop-loss, branches, lyon-chim, nant-nava, toul-aero, mars-port); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: "For each Mutuelle d'Assurance Industrielle du Rhone underwriting branch, does switching to the proposed 2027 reinsurance program beat retaining the existing treaty?"

## 5 announcements (REVIEW 1)
- **REVIEW** `MAIR_Reinsurance_Capital_Standard_2027.pdf`: The accompanying board renewal Excel workbook must reconcile every branch figure dynamically via live formulas alongside historical experience exhibits and renewal assumptions.

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `branch_endorsement_rollout_2027.xlsx`: names 8 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `reinsurance_program_quotes_2027.xlsx`: names 8 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `branch_code_crosswalk.csv`: names 8 of 9 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `branch_endorsement_rollout_2027.xlsx`: 7 ISO dates after 2026-12-31, e.g. 2027-01-01
- **REVIEW** `mair_real_estate_office_leases_2026.csv`: 84 ISO dates after 2026-12-31, e.g. 2028-09-30, 2028-12-31, 2029-06-30, 2029-12-31, 2030-03-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 18 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read (isolated leak-reader, 2026-12-08)

- **Scope:** Isolated read of `/tmp/leak-ag_task10/` (`prompt.txt` MD5 `29528feaf4df52cd5a11235c74c0ed5b`, all 18 files unzipped from `target.zip` MD5 `d60021053eed36603a6de152ce3c461b`, plus CSV sheet previews of all 3 XLSXs). Zero access to repository build files; solver never run.
- **Leak verdict:** Zero answer leaks, zero Gate G branch rankings, zero statistical method prescriptions, zero helper-only leaks, and zero anachronistic post-2026 historical dates. All five mechanical `leak.py` REVIEW categories (domain vocabulary in the two PDFs and prompt, MR-B1..MR-B7 operational input tables in `branch_endorsement_rollout_2027.xlsx` and `reinsurance_program_quotes_2027.xlsx`, forward `2027-01-01` treaty effective dates, future `2028-2031` lease expiries in the real-estate distractor, and the Capital Standard's linked workbook filing rule) are confirmed `harmless` practitioner content.
- **Non-blocking realism notes recorded (kept unchanged so `prompt.txt` and `target.zip` remain bit-for-bit identical across Stage 4 audits):** Charter Section 4 says "regional installation-subsidy vouchers" while `pilot_subsidy_waves_2021_2026.csv` tags plant-level vouchers (`RANDOMIZED_PLANT_VOUCHER_50PCT` / `STANDARD_VOLUNTARY_CONTROL`), and `group_captive_terms_2026.csv` includes post-divestiture `GRP-19..24` terms prepared for 2027 renewal placement. Neither leaks any method or answer.
