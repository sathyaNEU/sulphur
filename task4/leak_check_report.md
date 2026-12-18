# leak check, task4

**Verdict: REVIEW.** 13 files read, 138 golden figures and 19 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: kyoto-sakyo, prefectural, monthly, pinned, dorfman, commitments, rebate, capital, section, window, missed, clinic, referral, reflex, ecological, specimens, shortcut, netting, tariff, sakai-minami, quotes, priority, conservation, routing, district

## 1 file names (REVIEW 1)
- **REVIEW** `kmdn_fy2027_capital_charter.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 6)
- **REVIEW** `analyzer_screening_batches_fy24_fy26.parquet`: golden figure 0.9317 appears: ...K-0048386,1,Osaka-Kita,2024-07-01,8,0,51,0.515682,0.9317,0 PCR-OSK-0048386,2,Osaka-Kita,2024-07-01,8,0,43,...
- **REVIEW** `analyzer_screening_batches_fy24_fy26.parquet`: golden figure 0.1914 appears: ...K-0053103,2,Osaka-Kita,2025-02-08,3,1,77,0.731845,0.1914,1 PCR-OSK-0053103,3,Osaka-Kita,2025-02-08,3,1,92,...
- **REVIEW** `analyzer_screening_batches_fy24_fy26.parquet`: golden figure 0.2982 appears: ...0.02,0 PCR-HYG-0104195,5,Himeji,2024-09-11,5,0,42,0.2982,0.303445,0 PCR-HYG-0104198,1,Himeji,2024-09-11,5,...
- **REVIEW** `analyzer_screening_batches_fy24_fy26.parquet`: golden figure 0.0816 appears: ...0081538,2,Sakai-Minami,2024-04-05,3,0,19,0.026328,0.0816,0 PCR-OSK-0081538,3,Sakai-Minami,2024-04-05,3,0,1...
- **REVIEW** `analyzer_screening_batches_fy24_fy26.parquet`: golden figure 0.1607 appears: ...R-HYG-0103642,3,Himeji,2024-04-30,8,0,28,0.088248,0.1607,0 PCR-HYG-0103642,4,Himeji,2024-04-30,8,0,29,0.06...
- **REVIEW** `kmdn_fy2027_capital_charter.txt`: candidate 'Priority Yield' sits beside decision vocabulary: ...s committed for FY2027 to the eligible laboratory (K_i <= 250.0) with the highest Priority Yield. In the event of an exact tie in Priority Yield, preference goes first to the lower t...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `consortium_ops_correspondence_2026.html`: 9 of 25 stump-paragraph terms appear (prefectural, monthly, commitments, rebate, capital, clinic); read whether the document names the move
- **REVIEW** `kmdn_fy2027_capital_charter.txt`: 18 of 25 stump-paragraph terms appear (kyoto-sakyo, prefectural, monthly, dorfman, commitments, rebate); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `kmdn_fy2027_capital_charter.txt`: names 3 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `kmdn_fy2027_capital_charter.txt`: 2 ISO dates after 2026-12-04, e.g. 2027-04-01, 2028-03-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Pass 2 isolated `leak-reader` (`5262754cb6a41640bcea2e728efa6f0f`) blindly audited all 13 files in an isolated scratch copy of `prompt.txt` (`md5 9d4cdcec607d784b0a6c0f6090f63d3f`) and `target.zip` (`md5 2217515396f11bc6484e26dcc40df9b6`), including the neutral read-only Parquet readout. **Verdict: CLEAN (0 leaks, 11/11 mechanical REVIEW items harmless).** Subsequent Domains Fit and naturalness prompt tightening updated `prompt.txt` only (`md5 8b11beb054f7bc87d359888735d0daac`, 463 chars, `voice-check.py` 31/31 PASS, Sweep 11 prompt gate clean, zero method/answer hints) with `target.zip` (`2217515396f11bc6484e26dcc40df9b6`) unchanged bit-for-bit.

### Questions 1 to 6

1. **A method or step announced:** None. No statistical estimator, econometric index formula, pooled-deconvolution model, or optimization algorithm is named anywhere in the pack. `kmdn_fy2027_capital_charter.txt` pins only business-basis definitions (JPY 250.0M ceiling, Priority Yield formula, multi-hop courier netting, 32-month catchment routing over 54 FY2027 commitments, trailing-12m baseline shares, monthly vendor rebate credit netting, 32-month constant-quality billing window compounded 14/12 yr, and two-stage Dorfman `max_k = 12` protocol).
2. **Candidates already ranked:** None. `consortium_equipment_quotes_fy27.json` gives only turnkey capex quotes, reaction-well ceilings, and thermocycler bays (no scores, forecasts, or ranks).
3. **A helper-only artifact:** None that leaks or solves the task. `kmdn_fy2027_capital_charter.txt` serves the consortium's governance purpose; `consortium_ops_correspondence_2026.html` provides operational staging context (shared Stage-1 PCR chemistry, promotional campaigns, clinic consolidations) without naming any statistical method or ranking any laboratory.
4. **An answer leak:** None. All 11 laboratories appear once in a flat unranked scope list in `kmdn_fy2027_capital_charter.txt` Section 1.5 and never elsewhere in narrative documents; zero computed answer figures appear.
5. **A filed sentence read literally:** Charter Sections 2.1-2.4, 3.1-3.3, and 4.1-4.3 literally fix eligibility (`K_i <= 250.0`), zero-floored overflow, single `AWARDED` site, latest `pull_date` deduplication, multi-hop courier unwinding, `UNASSIGNED_LEGACY` merger tier mapping, monthly rebate netting, 14/12 yr compounding from FY2026 YTD over the full 32-month ledger, and pooled Stage-1 assay behavior up to `k = 12`.
6. **One thing:** None. No single file, sentence, column, or planted pattern makes the task routine or settles the host laboratory. All three forecast pillars turn genuinely on non-trivial analysis (deconvolving shared-district tier routing, estimating constant-quality tariff growth across entering/discontinued assays and promotional swings, and estimating specimen-level positivity and imperfect Stage-1 assay behavior from pooled flags alone).

### Realism and dates

Clean overall: every historical date across intakes (`pull_date <= 2026-12-02`), couriers (`<= 2026-12-02`), referrals, invoices, screening batches (`<= 2026-11-30`), cryobank deliveries (`<= 2026-11-30`), and biosafety certifications (`<= 2026-11-17`) is on or before the `2026-12-04` as-of date; Japanese April-March fiscal quarters and calendar Monday `reporting_week_start` values are consistent; the only dates after `2026-12-04` are the prospective FY2027 planning horizon (`2027-04-01` through `2028-03-31`) in Charter Section 1.2.

### REVIEW verdicts

1. `kmdn_fy2027_capital_charter.txt` (text file in pack): **harmless** -- authoritative consortium Capital Charter (`KMDN-CAP-2027-01`), not a data dictionary or schema README.
2. `analyzer_screening_batches_fy24_fy26.parquet` (`0.9317` in `regional_ili_index`): **harmless** -- coincidental 4-decimal float collision inside 139,479 continuous specimen covariates.
3. `analyzer_screening_batches_fy24_fy26.parquet` (`0.2982` in `ward_acuity_score`): **harmless** -- coincidental 4-decimal float collision inside 139,479 continuous specimen covariates.
4. `analyzer_screening_batches_fy24_fy26.parquet` (`0.1607` in `regional_ili_index`): **harmless** -- coincidental 4-decimal float collision inside 139,479 continuous specimen covariates.
5. `analyzer_screening_batches_fy24_fy26.parquet` (`0.0816` in `regional_ili_index`): **harmless** -- coincidental 4-decimal float collision inside 139,479 continuous specimen covariates.
6. `analyzer_screening_batches_fy24_fy26.parquet` (`0.1914` in `regional_ili_index`): **harmless** -- coincidental 4-decimal float collision inside 139,479 continuous specimen covariates.
7. `kmdn_fy2027_capital_charter.txt` (`'Priority Yield'` beside decision vocabulary in Section 2.4): **harmless** -- charter's own ranking metric in the award and tie-break rule.
8. `consortium_ops_correspondence_2026.html` (9 of 25 domain terms): **harmless** -- standard consortium domain nouns with zero statistical method hints.
9. `kmdn_fy2027_capital_charter.txt` (18 of 25 domain terms): **harmless** -- flat unranked scope list and necessary business-basis definitions with zero estimator hints.
10. `kmdn_fy2027_capital_charter.txt` (names 3 of 19 answer-set candidates beside numbers): **harmless** -- unranked Section 1.5 scope list adjacent only to section numbering and capital ceiling, zero site-specific figures.
11. `kmdn_fy2027_capital_charter.txt` (2 ISO dates after `2026-12-04`: `2027-04-01`, `2028-03-31`): **harmless** -- prospective FY2027 planning window governed by the `2026-12-04` charter.
