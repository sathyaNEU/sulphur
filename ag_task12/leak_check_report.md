# leak check, ag_task12

**Verdict: REVIEW.** 16 files read, 61 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: luik-maas, leuv-brab, brug-kust, char-samb, gent-leie, namu-arde, missed, staleness, shortcut, active, policy, interval-censored, workflow, cached, antw-noord, reflex, portfolios, native-unit, reactivation, guarantee, regression, checks, spread, rigorous, belgian

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `BSK_Collections_Operations_Charter_2026.pdf`: 11 of 25 stump-paragraph terms appear (luik-maas, leuv-brab, brug-kust, char-samb, gent-leie, namu-arde); read whether the document names the move
- **REVIEW** `BSK_Credit_Recovery_Valuation_Policy_2027.pdf`: 4 of 25 stump-paragraph terms appear (active, policy, portfolios, guarantee); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `collections_budget_allocation_2026.xlsx`: names 6 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `portfolio_bids_and_schedules_2027.xlsx`: names 6 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `book_code_crosswalk.csv`: names 6 of 7 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `loan_guarantee_register_2026.csv`: 2176 ISO dates after 2026-12-31, e.g. 2027-03-20, 2027-03-21, 2027-03-22, 2027-03-23, 2027-03-24
- **REVIEW** `portfolio_bids_and_schedules_2027.xlsx`: 7 ISO dates after 2026-12-31, e.g. 2027-01-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files[5].description shares the design note's stump vocabulary (active, portfolios, belgian): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read (Pass 2, isolated /tmp/leak-ag_task12_p2/)

### Questions 1 to 6

1. **A method or step announced.** None; no analytical estimation method, modeling step, or adjustment procedure is announced in `prompt.txt` or any shipped file. `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` states only the evaluation scope (`schedule_status = BINDING_2027`), horizon (Jan-Dec 2027 undiscounted), denominator (31 Dec 2026 active distressed face balance), net economic recovery identity, and `>= External Binding Bid + 2.50 pp` Retain hurdle.
2. **Candidates already ranked (Gate G).** none.
3. **A helper-only artifact.** none.
4. **An answer leak.** none.
5. **A filed sentence read literally.** `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.1-1.3 and 2.1 literally pin the 7 `BINDING_2027` portfolios, 31 Dec 2026 active face denominator, undiscounted Jan-Dec 2027 net identity, `>= Bid + 2.50 pp` Retain cutoff, and workbook columns; `BSK_Collections_Operations_Charter_2026.pdf` Sec 1.2 pins `RUNOFF-KEM` as excluded from 2027 external sale while sharing `CC-ANTWERP` historical expense.
6. **One thing, and realism.** No single file, sentence, field, or code settles most of the prompt; all three 2027 streams require independent empirical modeling across distinct raw logs. Distractors (`BSK_Branch_Cash_Vault_Audit_2026.pdf`, `retail_branch_atm_uptime_2026.csv`, `mortgage_escrow_tax_disbursements_2026.xlsx`) are realistic and coherent across Belgian retail operations and provinces.

### REVIEW verdicts

- `collections_budget_allocation_2026.xlsx` (regional portfolio codes beside numbers): **harmless** - Finance 2026 stock allocation and 2027 operational driver schedule; does not project 2027 net recovery or rank portfolios.
- `portfolio_bids_and_schedules_2027.xlsx` (regional portfolio codes beside numbers): **harmless** - external debt-buyer bid schedule supplying binding market benchmarks rather than valuation answers.
- `loan_guarantee_register_2026.csv` (2027 ISO dates after 2026-12-31): **harmless** - forward `scheduled_claim_filing_date_2027` values scheduled as of 2026-12-31.
- `portfolio_bids_and_schedules_2027.xlsx` (2027-01-31 ISO dates after 2026-12-31): **harmless** - contractual `bid_expiry_date` for `BINDING_2027` offers submitted 2026-12-15.

**Verdict: CLEAR** (0 answer leaks, 0 method announcements, 0 Gate G rankings, all REVIEW items harmless).
