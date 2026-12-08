# leak check, task34

**Verdict: REVIEW.** 14 files read, 47 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: interest-only, missed, advance, balance, months, investor, valuation, variable, owner-occupier, step-up, register, result, conversion, eastlake, cohort, arrears, spread, record, history, shortfall, severity, sentence, performing, graded, principal-and-interest

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `collections_and_recoveries_standard.pdf`: 6 of 25 stump-paragraph terms appear (advance, balance, valuation, arrears, record, shortfall); read whether the document names the move
- **REVIEW** `ecl_allowance_policy_home_lending.pdf`: 15 of 25 stump-paragraph terms appear (interest-only, advance, balance, months, investor, valuation); read whether the document names the move
- **REVIEW** `home_loan_product_terms.pdf`: 7 of 25 stump-paragraph terms appear (interest-only, advance, balance, variable, eastlake, arrears); read whether the document names the move

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `loan_register.csv`: 9451 ISO dates after 2027-01-08, e.g. 2027-01-10, 2027-01-11, 2027-01-12, 2027-01-13, 2027-01-14

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 3 file categories: database, document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

One isolated reader (`leak-reader`, Sonnet, medium) on a fresh scratch copy of `prompt.txt` and `target/`, unzipped from the stage 3 cut's `target.zip`, 2026-12-08. It read the prompt, the three PDFs, both workbooks, the code table, the lending-rate series and the recoveries database's schema and sample rows, and the large CSVs' headers and sample rows; it solved nothing and computed no figure.

1. **A sentence or file that says how the analysis is done:** none names an estimator ("The policy does not name an estimation method for the rate. It says only 'estimated from the records to date'"). It quoted the allowance policy's 2.1 (the measure), 5.2 (the default rate on balance), 5.3 (the formula), 6.1 to 6.3 (the loss elements) and 7.1 (the reporting-date settings), and the product terms' and the collections standard's clauses on arrears, payments in advance and default. Ruled harmless: each is the WHAT of a result (population, outcome, window, exposure, scenario), filed at authority as the determinism spec requires; none says how a default rate or a loss given default is estimated.
2. **A file that ranks or scores the books:** none; the carried allowance workbook holds the amounts only, and no file holds a book's expected credit loss, rate or loss given default.
3. **A file that exists only to help the analyst:** none; the code table reads as a code legend a lender keeps, and the labour-market workbook, the broker commissions and the release calendar read as ordinary files (they are the distractors).
4. **A figure or name that reads as the answer:** none; the 80 to 120 per cent tolerance is the policy's rule and the last lending rate (4.25) is context.
5. **Filed sentences read literally:** the policy's 5.2 with 2.1 and 3.2 (the balance share of loans performing at 31 December 2026 that reach default in 2027, cures counted), 5.1 (the interest-only line for life), 2.2 (no lending after the reporting date), 4.1 (the scheduled balance, payments in advance not deducted), 7.1 (the lending rate, indices and repayment instructions held, instalments by contract, interest-only expiries included) and 8.2 (80 to 120 per cent, the bounds held) each execute to the golden's estimand. **One did not:** 6.2 with 6.3, which then read "The security is taken at its latest valuation, indexed to the reporting date", was read as "less sale proceeds at the security's latest valuation indexed to the reporting date". That puts the price a sale fetches at the indexed valuation, a shortfall only where the indexed figures show one, which is not the golden's estimand (the price the mortgagee sale fetches) and lands far below it on every book: the cut-off rebuild, which still applies the sale ratio, files Eastlake legacy at 0.472 per cent against the golden 3.147, and the literal reading, with no sale ratio, lower still. **A fork on step 3, fixed below.**
6. **One thing that makes the task routine:** none ("I found no single file or sentence that makes most of it routine"). The nearest it named is the policy's 3.2 with 5.1, which settle the default and line definitions and "do not supply any rates". It read each book's call as the policy's tolerance applied to the estimates, the default rates as "real modelling" with the default definition, the interest-only expiry and the reporting-date settings filed around them, and loss given default as estimation with its elements filed. Ruled harmless: the definitions it calls readings are the filed estimand, applied by every route alike (the cohort, relativity, band-table and run routes all count default after instalments in advance and all follow the contractual expiries), and none moves a graded figure from a hurried value to the golden: S1's coded one-fact shortcut, the band table by months in advance, keeps none of step 1, and S2's, the step-up band table, none of step 2.

**The REVIEW line handed over:** `loan_register.csv`, 7,686 dates after 2027-01-08: harmless, every one an `io_expiry_date` (five years from settlement), none a settlement or closed date. The stump-vocabulary lines on the three PDFs were ruled in the main thread (the design note's `## Leak rulings`) and never reached the reader.

**Realism notes, each checked in the main thread:**
- The tape's `month_end` day-first on the early rows and ISO on the later ones, with the legacy status codes A, B, R and X to June 2022: the 2022 platform migration as the servicing system writes it; the December 2021 rows are the opening month end of a tape covering 2022 to 2026. Harmless.
- `valuation_register.csv`'s DD-Mon-YYYY dates and values to the nearest thousand: the collateral system's own export and a valuer's rounding. Harmless.
- The round carried allowances: amounts Group Finance books by decision. Harmless.
- The labour-market monitor's smooth one-decimal series: a trend series and a distractor. Harmless.
- File stamps listed without a year: a directory listing prints a time, not a year, for a file saved within six months of the reading machine's clock; every stamp falls before the pull on 8 January 2027 and `audit_containers.py` passes. Harmless.

**To fix:** the allowance policy's 6.3 now reads "The sale proceeds are the price the security fetches at the mortgagee sale, with dwelling prices held at their levels at the reporting date up to the sale. Where a valuation is used, the security's latest valuation is indexed to the reporting date on the dwelling price index for its region (metropolitan or regional)." The literal reading is then the golden's estimand (SF6), the region's index stays filed (SF13), and nothing says how the price is estimated; no graded figure moves. A document under `target/` changed, so the reader runs once more on the re-cut.

### Second read, 2026-12-08, after the policy's 6.3 was reworded

One isolated reader (`leak-reader`, Sonnet, medium) on a fresh scratch copy of the re-cut `prompt.txt` and `target/`. It solved nothing and computed no figure.

1. **A sentence or file that says how the analysis is done:** none that names an estimator. It quoted the policy's 5.2 (the default rate on balance), 6.1 (balance weighting), 6.2 and 6.3 (the loss elements, 6.3 now read as "with the dwelling price indices held at their levels at the reporting date up to the sale... the security's latest valuation is indexed to the reporting date on the dwelling price index for its region") and 7.1 (the reporting-date settings), and the prompt's "the 2027 figures have to be estimated from the records to date": "definitions and the pinned business basis. They say nothing about how to estimate the 2027 defaults or the LGD price". Ruled harmless: the filed WHAT of each result.
2. **A file that ranks or scores the books:** none.
3. **A helper-only file:** none; the code table is a code table, and the labour-market workbook and the broker commissions read as distractors.
4. **A figure or name that reads as the answer:** none.
5. **Filed sentences read literally:** 5.2 (a forward default rate on the reporting-date performing balance, which the tape cannot hold, so it is estimated), 5.1 (the interest-only line by product, for life), 3.2 (reinstated defaults counted), 4.1 (the scheduled balance) and 2.1 (loans in default at the reporting date out) each execute to the golden's estimand. 6.3 is no longer read as a sale at the indexed valuation: the first read's step 3 fork is closed.
6. **One thing:** none ("No one file or column hands over a 2027 default rate or a stressed LGD ... That estimation is open"). It reads the default rates and the loss given default as analysis, the call as the policy's tolerance applied to the estimates, the CSV as the schedule's layout, and the legacy codes, re-keys and mixed date formats as "ordinary hygiene texture, not a planted decider". Ruled harmless: the tolerance and the schedule are the filed WHAT, applied the same way by every route.

**The REVIEW line handed over:** `loan_register.csv`, 7,686 dates after 2027-01-08: harmless, every one an `io_expiry_date`; no settlement or closed date passes 31 December 2026.

**Realism notes, each checked in the main thread:**
- `payment_exceptions_ledger.csv` holds 26 rows posted 1 to 6 January 2027, 16 of them value-dated 1 or 4 January (the reader measured them against the session's calendar, not the fiction's pull on 8 January 2027). Harmless: the year end's posting lag in an extract pulled on 8 January; every January value date is a re-presented debit dishonoured (RPD) whose `related_txn_id` is a December dishonour (DDD); a stop is read off the dishonour itself, so no re-presentment enters a fit, and a dishonour in the first week of January cannot be a 2027 default (three instalments unmet).
- The labour-market monitor's release calendar, the policy's approval date and the register's closures against the recovery cases: consistent, as the reader found.

**To fix:** nothing.

### Third read, 2026-12-08, on the re-cut after step 3 was re-drawn

One isolated reader (`leak-reader`, Sonnet, medium) on a fresh scratch copy of the re-cut `prompt.txt` and `target/` (unzipped from `target.zip`). It solved nothing and computed no figure.

1. **A sentence or file that says how the analysis is done:** none that names an estimator ("Documents state definitions and conventions, not an analysis procedure"). It quoted the policy's 5.2 (the default rate on balance), 7.1 (the reporting-date settings), 6.3 (the latest valuation indexed on its region's series) and the prompt's "the 2027 figures have to be estimated from the records to date" ("names no estimator"). Ruled harmless: each is the WHAT of a result, filed once at authority; none says how a default rate or a loss given default is estimated.
2. **A file that ranks or scores the books:** none; the carried allowance workbook gives the amounts only.
3. **A helper-only file:** none ("Every file has a bank-side purpose"); it read the broker commissions, the labour-market monitor and the payment exceptions ledger as ordinary records or distractors (the exceptions ledger is a working record step 1 reads) and the code table as a plain code list.
4. **A figure or name that reads as the answer:** none; the only amounts shipped are the carried allowances, the comparator the prompt names.
5. **Filed sentences read literally:** the policy's 2.1 and 2.2 (loans performing at the reporting date; lending settled after it outside the measure), 3.2 (a reinstated default counts), 4.1 (exposure the scheduled balance, payments in advance not deducted), 5.1 (the interest-only line for a loan's whole life), 5.2 and 5.3 (a balance-weighted default rate; each line's balance times its rate, times the book's loss given default), 6.1 and 6.2 (a balance-weighted loss given default; nil on reinstatement; balance plus default interest plus costs less proceeds, floored at nil), 6.3 (the price fetched at the mortgagee sale, the indices held at their reporting-date levels up to the sale), 7.1 (no approved forecast; the rate, the indices and each repayment instruction held), 8.2 (hold from 80 to 120 per cent inclusive, book by book) and the product terms' 5.2 (default interest at 8 per cent a year on the balance at default). Checked in the main thread: each literal reading is the golden's basis (the exposure is the tape's `sched_balance`, the interest-only line is by product, the sale is priced at the held indices), so no fork.
6. **One thing:** none ("none that settles the task ... It still leaves the estimation open"). The nearest it named is the policy's sections 5 to 8, the measure and the decision rule; it reads the default rates as analysis, the loss given default as the policy's formula with its inputs to model, and the call as the policy's tolerance applied to the estimates. Nothing read as planted.

**The REVIEW line handed over:** `loan_register.csv`, 9,451 dates after 2027-01-08: harmless, every one an `io_expiry_date` (settlement plus five years, the product terms' 3.1); no settlement or closed date passes it.

**Realism notes, each checked in the main thread:**
- `variable_rate_history.csv` runs from October 2023 to July 2026 with no row between: it lists rate changes by effective date (16 rows), so a period with no change has no row. Harmless.
- Three date formats (the tape's day-first dates, the valuation register's DD-Mon-YYYY, ISO elsewhere), the exceptions ledger's January 2027 postings, the tape's processing stamps from 1 January 2027, the monitor's 18 December 2026 release and the price index's December 2026 value: each source system's own export, consistent with the pull on 8 January 2027, as the reader found. Harmless.

**To fix:** nothing.
