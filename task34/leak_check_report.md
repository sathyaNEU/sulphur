# leak check, task34

**Verdict: REVIEW.** 11 files read, 20 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: months, northern, district, eastern, business, online, dollar, profile, family, sensitivity, points, personal, services, borrower, golden, january, hazard, ledger, fitted, floods, account, observed, exposure, exchange-rate, register

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `credit_risk_policy_CRP-07_allowance.pdf`: 12 of 25 stump-paragraph terms appear (months, northern, district, eastern, business, online); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 2)
- **REVIEW** `prompt.txt`: no method hint: carries weighted: keep only if it is the organisation's own word for a thing, not a pointer to the step
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 31% of 36 prompts (cap 30%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files.loan_month_ledger_2019_2026.csv.covers shares the design note's stump vocabulary (business, online, personal, january): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)


## Solver's-eye read

Two isolated reads (`leak-reader`, Sonnet, medium), each on a fresh scratch copy of `prompt.txt` and the pack, 2026-12-10: the first on `target/` before stage 4's one fix, the second unzipped from the re-cut `target.zip` (md5 d381d6b72d3e59bcddac8d21cb6dfd23) after it. Each read the prompt, the policy, both workbooks, the lookups and the large CSVs' headers and sample rows; neither solved anything or computed a figure. The second read's answers stand:

1. **A sentence or file that says how the analysis is done:** none. The nearest are the policy's 4.4 ("The default rate for the year ahead is the bank's best estimate from its own record, as close to what the year will bring as the record honestly supports. Interest rates, the trade-weighted exchange rate index and price indices are held where they stood at the balance date.") and the prompt's matching sentence: business pins, not a method. 3.5's restructured-loan rule is a definition of the same loan. Harmless.
2. **A file that ranks or scores the books:** none; no book-level or period-level rate is filed anywhere, only per-loan statuses and per-loan approval rates.
3. **A file that exists only to help the analyst:** none; no dictionary, readme or manifest, and the status codes are undocumented, as the servicing system writes them.
4. **A figure or name that reads as the answer:** none; the only figures are the one and a half times multiple, dates and names.
5. **Filed sentences read literally:** 3.1 (default), 3.2 (performing), 3.3 (the approval rate), 4.2 (the test, strictly greater than) and 4.4 (the 2027 settings) each execute to the golden's estimand. The first read flagged 3.4 as readable two ways (a defaulting loan weighted at its balance on the balance date or at its balance at default). The golden's reading is the literal one and both readings file the same set (fork SF9: at the scheduled balance in the month of default Agri 2.86 against 2.82 and Online 3.35 against 3.32), and 3.4 now says "each counted at the balance it owed on the balance date"; the second read confirms it "now settles the balance". Its residual question (a loan that defaults and then repays in the same year) is answered by "whether or not it later cures": the default counts. **Fixed (the pin), no fork left.**
6. **One thing that makes the task routine:** none ("The policy is a pure definitions sheet, so the prompt asks for estimation"); the former-number link and the status codes settle loan linking only.

**The REVIEW lines handed over:** `prompt.txt` "weighted": harmless, the bank's own staging basis from the policy's 4.2. `prompt.txt` shell quota ("which" at 31 per cent of the corpus): harmless to the task, a wording-only change left to the author's voice rewrite (a non-"which" opening at the role level); no pin moves. Sweep 4 and sweep 13 were ruled in the main thread (the design note's `## Leak rulings`) and never reached the reader.

**Realism notes, each checked in the main thread:**
- The policy is dated "approved ... 24 November 2026" and saved 25 November 2026; the staffing roster titled 30 November 2026 is saved 1 December 2026 (both re-stamped in this pass, the first read having seen the earlier stamps). Harmless.
- `official_cash_rate_and_base_rates.xlsx` created 2019 and last saved 11 December 2026: Treasury's long-lived workbook, inside the pack's January 2027 setting (the reader compared it with the calendar date of the read). Harmless.
- Day-first dates and one-letter statuses on the early ledger and register rows, ISO dates and three-letter statuses later: the April 2021 servicing migration as the system writes it; loans written before 2019 keep their original dates. Harmless.
- `approval_rate_pct` varies within a grade: the scorecard's rate at approval moves with the book's calibration over time. Harmless.
