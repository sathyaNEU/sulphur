# leak check, ag_task12

**Verdict: REVIEW.** 18 files read, 59 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: reflex, misses, routes, missed, golden, rigorous, standard, family, independent, careful, calibrated, cutoff, generous, member, strongest, result, stumps, history, another, disposals, members, dropped, spread, single, two-sided

## 1 file names (REVIEW 1)
- **REVIEW** `data_room_qa_thread_april2027.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 6)
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: golden figure 1.15 appears: ...WA 2.17 Lot 2 Port Botany Import Distributors NSW 1.15 Lot 3 Southbank and Docklands Professional Firms...
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: golden figure 2.17 appears: ...M) Lot 1 Pilbara and Goldfields Trade Services WA 2.17 Lot 2 Port Botany Import Distributors NSW 1.15 Lo...
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: golden figure 2.85 appears: ...D 2.75 Lot 5 Adelaide and Hunter Manufacturers SA 2.85 Lot 6 Moreton Bay Retail Wholesalers QLD 2.55 Nor...
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: golden figure 2.75 appears: ...5 Lot 4 Darling Downs Agribusiness Processors QLD 2.75 Lot 5 Adelaide and Hunter Manufacturers SA 2.85 L...
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: golden figure 2.55 appears: ...SA 2.85 Lot 6 Moreton Bay Retail Wholesalers QLD 2.55 Nordbrandt SME Portfolio Sale | Term sheet NBA/PS...
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: golden figure 3.45 appears: ...3 Southbank and Docklands Professional Firms VIC 3.45 Lot 4 Darling Downs Agribusiness Processors QLD 2...

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `forward_contract_register_20270331.csv`: 14807 ISO dates after 2027-04-16, e.g. 2027-06-21, 2027-06-22, 2027-06-23, 2027-06-24, 2027-06-25

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 18 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 4 design-note vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated leak reader (stage 4, 2026-12-12), on a scratch copy of prompt.txt and target/ only. Verdict: **no leak**; every REVIEW line harmless.

### Questions 1 to 6
1. **Method announced.** Term sheet 2.2, 3.1, 3.3, 3.4 and 4.1 define WHAT each figure is (ECL = PD x LGD x EAD; limit-weighted lot PD and LGD; sale 12 months after default, costs 3.5% plus AUD 15,000, Schedule B index path; EAD = drawn plus expected further drawdown, capped at limit; record rules). They pin the estimand, not the estimator. 3.2 and 3.5 state the FY2028 regime (no new hedging; no LedgerLink data reaches any Coralhaven system); the pilot memo's "changed what the collections queue received and nothing else" is the organisation's own description of its test. They signal direction, not size.
2. **Candidates ranked.** None. Schedule A lists lots in lot order with contributions only.
3. **Helper-only artifact.** No whole file. Clause 4.1 record rules and the thread's export-duplicate remark are data-room hygiene, a normal part of a sale offer's data room rules.
4. **Answer leak.** None. Schedule A figures are the comparison thresholds the prompt names; no PD, LGD, EAD, ECL or bid outcome appears anywhere.
5. **Filed sentence read literally.** 2.2/3.x give lot ECL as product of lot aggregates; LGD against limit with sale months Jul 2028 to Jun 2029; EAD capped at limit; nine-month FY2027 block. All consistent with the golden's reading.
6. **One thing.** No single shortcut settles the call. PD needs the default model on TWI, cover and LedgerLink projected through the hedge run-off and the full feed loss (the pilot measures only part); EAD needs drawdown to default estimated across a different horizon; LGD is the most procedural of the three on its face (the reader's flag; the stump is the revaluation anchoring, which no sentence names). The bid call follows rule 2.1 once the figures exist.

### Realism and dates
- Main tell raised: the term sheet read as a seller document carrying the buyer's private bid rule and Schedule A. **Fixed**: it is now Coralhaven's internal bid term sheet (CBF/ACQ/27-04, prepared by its Head of Portfolio Acquisitions, for its Board and Credit Risk Committee, "Not for circulation outside Coralhaven"; clauses 1, 3.2, 3.5 and 4 restate Nordbrandt's sale offer), and the thread's last email no longer says Schedule A goes to the seller.
- Complaints register named 2025_2026 with rows to March 2027. **Fixed**: renamed business_banking_complaints_register_fy2026_fy2027.csv.
- Angela Jensen authoring the 2025 pilot readout and running the 2027 data room: plausible (same bank, Business Banking), kept.
- Dates otherwise consistent (PDF and docx stamps match their date lines; no CSV dated after the cut-off except forward maturities; projection joins the history smoothly).

### REVIEW verdicts
1. `data_room_qa_thread_april2027.txt`: **harmless**. A real buyer-seller data room thread; it answers scope questions (FY2027 block, revenue vintage, uploads) and gives away hygiene only, no result or method.
2. Term sheet Schedule A figures 2.17, 1.15, 3.45, 2.75, 2.85, 2.55: **harmless**. The per-lot contributions the bid rule compares against, named by the prompt; no ECL or outcome.
3. Term sheet names the six lots beside numbers: **harmless**. Lot-number order, contributions only; nothing ranks them on credit loss or bidding.
4. `forward_contract_register_20270331.csv` maturity dates after the setting: **harmless**. Maturities of forwards outstanding at the cut-off (latest 2028-03-31), as any register at a date carries; they give no figure.
