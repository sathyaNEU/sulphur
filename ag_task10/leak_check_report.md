# leak check, ag_task10

**Verdict: REVIEW.** 18 files read, 63 golden figures and 16 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: mazo-dist, wiel-agri, commercial, slas-haul, lodz-tran, multi-unit, endorsement, pomo-port, actuarial, renewal, missed, shortcut, mid-term, competing-risks, doln-cons, incurred, reflex, policy, operational-time, elasticity, distinct, disposal, method, malo-cold, out-of-time

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `WTI_2027_Capital_Allocation_Standard.pdf`: 11 of 25 stump-paragraph terms appear (mazo-dist, wiel-agri, commercial, slas-haul, lodz-tran, pomo-port); read whether the document names the move
- **REVIEW** `WTI_Underwriting_Charter_2026.pdf`: 13 of 25 stump-paragraph terms appear (mazo-dist, wiel-agri, commercial, slas-haul, lodz-tran, multi-unit); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 1)
- **REVIEW** `tariff_and_capital_plan_2027.xlsx`: names 14 of 16 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `regional_book_crosswalk.csv`: names 14 of 16 answer-set candidates; confirm it does not rank them on the decision question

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

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated Pass 2 `leak-reader` pass (2026-12-09, scratch copy `/tmp/leak-ag_task10/`, `prompt.txt` md5 `4c32a2d7b0bb9e08a523569c6ec28c0c`, `target.zip` md5 `b2571e749762f29939f444ae7d9cbffa`, as-of `2026-12-31`): **CLEAR (0 leaks, 0 Gate G rankings, 0 helper-only artifacts, 0 method announcements)**.

### Questions 1 to 6

1. **A method or step announced.** No file prescribes actuarial or statistical estimation methods for the three core modeling pillars (loss reserving under settlement-speed shifts, tariff-driven retention and mid-term exposure elasticity, or competing-risks/right-censored subrogation recovery). Governing PDFs state accounting identities, target populations/windows, data-hygiene conventions, and the sequential capital-allocation rule verbatim (`WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1, 1.2, 1.2(a)-(c), 2.1; `WTI_Underwriting_Charter_2026.pdf` Sec 1.1, 2.1-2.3, 3.1).
2. **Candidates already ranked (Gate G).** none. Every file lists the seven regional books in canonical regional-office order (`SLAS-HAUL` through `LODZ-TRAN`, matching `WTI-R1` through `WTI-R7`) with no RoAC, margin, priority rank, or admission status.
3. **A helper-only artifact.** none. All 18 files are realistic governance standards, operations charters, underwriting/claims/subrogation ledgers, KRZ court-notice feeds, reference crosswalks, or corporate facilities distractors.
4. **An answer leak.** none. No file states any projected 2027 ultimate loss cost, retained EVY, subrogation recovery offset, underwriting margin, RoAC, priority rank, or recommended admission slate.
5. **A filed sentence read literally.** Literal execution of `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1, 1.2, 1.2(a)-(c), 2.1-2.2 and `WTI_Underwriting_Charter_2026.pdf` Sec 1.1, 2.1-2.3 pins the exact scope (`APPROVED_2027` only, corporate facilities excluded, Q1 2024 crosswalk, primary-ID dedup), accounting identities, target populations/windows, 365/366-day endorsement pro-ration, 4-year claim maturity, 36-month art. 819 KC subrogation bar, inclusive 12.0% RoAC hurdle, and sequential PLN 60.0M cap stop rule, matching the golden valuation with zero ambiguity.
6. **One thing, and realism.** No single file, sentence, column, or planted shortcut makes the prompt routine; all three analytical deliverables turn on genuine actuarial reserving, exposure elasticity, and competing-risks survival analysis.

### Realism and dates

All transaction dates, filing dates, court notice dates, policy dates, and PDF/XLSX metadata timestamps (`2026-12-11`, `2026-12-16`, `2026-12-30`, `2026-12-31`) sit on or before `2026-12-31` with zero post-setting leakage and zero toolchain/template leftovers. Pass 1 signpost and realism tells (`office_status_note`, `2026-12-22` sustainability date, `+17` KNF licenses, `Bałtyk` diacritic, `#0001` templated fleet names, inverted cutover backfill note, missing KRZ court docket/KRS fields) were all resolved prior to Pass 2.

### REVIEW verdicts

- `tariff_and_capital_plan_2027.xlsx` (Sweep 6, isolated reader ruling): **harmless** - Official 2027 tariff and Solvency II capital plan listing the seven books in canonical regional order (`FIL-2027-01` to `FIL-2027-07`) beside exogenous rate, commission, fixed overhead, and capital inputs; contains no projections, RoAC, rankings, or admission decisions.
- `WTI_2027_Capital_Allocation_Standard.pdf` (Sweep 4, main-thread ruling): **harmless** - Matched words are ordinary domain and candidate nouns (`mazo-dist`, `wiel-agri`, `commercial`, `slas-haul`, `lodz-tran`, `pomo-port`, `policy`, `renewal`, `endorsement`); zero method names or analytical moves appear (confirmed independently by both Pass 2 `leak-reader` and `determinism-judge-pre` `giveaway_check: clean`).
- `WTI_Underwriting_Charter_2026.pdf` (Sweep 4, main-thread ruling): **harmless** - Matched words are ordinary operational nouns (`mazo-dist`, `wiel-agri`, `commercial`, `slas-haul`, `lodz-tran`, `multi-unit`, `policy`, `renewal`, `endorsement`); describes calendar terms, migration cutover, and statutory closure rules without naming any reserving, elasticity, or survival estimator.

