# leak check, ag_task15

**Verdict: REVIEW.** 15 files read, 30 golden figures and 2 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: royalty, publisher, rollover, frontlist, expiry, missed, backlist, companion, wallet, settlement, spotlight, binding, commuter, user-centric, greater-of, credit, bursty, cascading, licensing, operational, imprint, shortcut, replay, result, audiobook

## 1 file names (REVIEW 2)
- **REVIEW** `fy2027_product_proposals_email.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `wallet_rollover_addendum.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 5)
- **REVIEW** `fy2027_product_proposals_email.txt`: golden figure 42.0 appears: ...ng incremental gross contribution margin floor of 42.0%, defined as (Gross Incremental Revenue ex-VAT mi...
- **REVIEW** `fy2027_product_proposals_email.txt`: golden figure 6.45 appears: ...3-month credit rollover policy and incur the EUR 6.45 publisher fee on each credit they redeem. 2. Unl...
- **REVIEW** `publisher_licensing_agreement.pdf`: golden figure 6.45 appears: ...riber pool share EUR 0.52 per qualifying hour EUR 6.45 per redeemed credit Major_Backlist 62.0% subscrib...
- **REVIEW** `publisher_licensing_agreement.pdf`: golden figure 10.0 appears: ...er month for PLUS_AT) are inclusive of statutory 10.0% reduced Austrian audiobook VAT pursuant to Secti...
- **REVIEW** `wallet_rollover_addendum.txt`: golden figure 6.45 appears: ...d each retained subscriber-month is costed at EUR 6.45 multiplied by the long-run periodic 3-month cap c...

## 4 design-note vocabulary (REVIEW 4)
- **REVIEW** `fy2027_product_proposals_email.txt`: 13 of 25 stump-paragraph terms appear (royalty, publisher, rollover, frontlist, expiry, settlement); read whether the document names the move
- **REVIEW** `publisher_licensing_agreement.pdf`: 9 of 25 stump-paragraph terms appear (royalty, publisher, settlement, user-centric, greater-of, credit); read whether the document names the move
- **REVIEW** `wallet_rollover_addendum.txt`: 9 of 25 stump-paragraph terms appear (royalty, publisher, rollover, expiry, wallet, commuter); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: "Product planning needs an Excel workbook sizing every candidate's FY2027 contribution alongside a CSV of the underlying publisher-royalty, home-shelf, and credit-wallet economics before locking Q1 roadmap spend."

## 5 announcements (REVIEW 1)
- **REVIEW** `fy2027_product_proposals_email.txt`: Note that intermittent offline mobile connectivity drops during FY2026 caused occasional retry upload batches in playback logs.

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2, isolated cold leak-reader)

### Questions 1 to 6

1. **A method or step announced.** None for the core analytical methods (no mention of cascade/sequential-examination click modeling, position bias, MLE, right-censoring, latent demand recovery, Markov/renewal steady state, or greater-of convexity). Only governing contractual/accounting specifications (`publisher_licensing_agreement.pdf` Sections 1.1, 2.1, 3.1, 3.2, 4.1, 5.1; `fy2027_product_proposals_email.txt` guardrails 1-3; `wallet_rollover_addendum.txt` Sections 1-2) and one Layer-1 operational telemetry note (offline mobile retry batches) appear. No file inventories, no data roadmaps, no method names, and zero em-dashes across all shipped documents.
2. **Candidates already ranked.** none. All five FY2027 proposals (`Commuter_Audio_Companion`, `Unlimited_Backlist_Pass`, `Frontlist_Spotlight_Shelf`, `Rollover_Credit_Plus`, `Podcast_AdFree_Club`) are presented with commercial input terms only.
3. **A helper-only artifact.** none. Every file serves an organizational function (contract, email thread, billing-policy notice, telemetry/ledger/layout/catalog/statement tables, and three unlabelled operational distractors).
4. **An answer leak.** none. Every numerical figure in the documents is an input term, guardrail, or contractual rate -- not a computed output or winning call.
5. **A filed sentence read literally.** All contractual/commercial terms in `publisher_licensing_agreement.pdf`, `fy2027_product_proposals_email.txt`, and `wallet_rollover_addendum.txt` pin the decision rules and unit economics cleanly without revealing any analytical method or answer.
6. **One thing.** No single field, file, code, or pattern makes the ask routine across the publisher-royalty, home-shelf, and credit-wallet pillars.

### REVIEW verdicts (all 12 confirmed harmless)

- `Sweep 1 | fy2027_product_proposals_email.txt`: **harmless** -- authentic internal 3-email roadmap/guardrails/extract-close thread (`22-30 Sep 2026`); does not inventory or describe the data files.
- `Sweep 1 | wallet_rollover_addendum.txt`: **harmless** -- internal Finance & Consumer Billing operational policy notice (`FIN-OPS-2026-24`, `24 Sep 2026`).
- `Sweep 3 | fy2027_product_proposals_email.txt (42.0, 6.45)`, `publisher_licensing_agreement.pdf (10.0, 6.45)`, `wallet_rollover_addendum.txt (6.45)`: **harmless** -- board input covenant, statutory VAT rate, and contractual per-credit fee (inputs, not answer figures).
- `Sweep 4 | fy2027_product_proposals_email.txt`, `publisher_licensing_agreement.pdf`, `wallet_rollover_addendum.txt`, `prompt`: **harmless** -- routine audiobook commercial and licensing vocabulary; names no analytical move or model.
- `Sweep 5 | fy2027_product_proposals_email.txt`: **harmless** -- operational close note explaining mobile telemetry retries (Layer-1 hygiene only).

Verdict: CLEAR
