# leak check, task40

**Verdict: REVIEW.** 17 files read, 42 golden figures and 18 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, result, dropping, enterprise, cumulative, spread, reflex, cutoff, generous, single, provisioning, rigorous, calibrated, profile, shortcut, honest, account, stripped, variant, parent-child, closure, shadow-shell, series, golden, standard

## 1 file names (REVIEW 1)
- **REVIEW** `billing_v2_migration_engineering_notice.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `billing_v2_migration_engineering_notice.txt`: 3 of 25 stump-paragraph terms appear (enterprise, account, standard); read whether the document names the move
- **REVIEW** `enterprise_order_form_terms_extract.pdf`: 5 of 25 stump-paragraph terms appear (enterprise, single, provisioning, series, standard); read whether the document names the move
- **REVIEW** `series_c_covenant_and_arr_memo.pdf`: 7 of 25 stump-paragraph terms appear (enterprise, cumulative, single, provisioning, account, series); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `series_c_covenant_and_arr_memo.pdf`: Legacy v1 subsidiary billing records whose seats are already covered under a consolidated parent MSA seat pool with zero separate recurring cash settlement must be excluded from B0 so parent-subsidiary recurring revenue is never double-counted.

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `series_c_covenant_and_arr_memo.pdf`: names 4 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: deliverable formats: asks for a written document (memo.docx): the house set is a CSV, a workbook and at most a deck; keep one only where the decision's reader needs it, with the reason in the design note

## 12 client quality check (INFO 2)
- **INFO** `-`: 17 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## Solver's-eye read

**Verdict: CLEAN** (isolated Pass 2 read on scratch copy of `prompt.txt` and all 17 unzipped files from `target.zip` MD5 `0b2e876b255fe6d545bf1e3b695ecd74`).

### Questions 1 to 6

1. **A method or step announced:** none. No file prescribes an analytical or statistical method, feature set, model family, or cross-table detection recipe. The rules in `series_c_covenant_and_arr_memo.pdf` and `enterprise_order_form_terms_extract.pdf` state contractual accounting definitions (what counts in ARR and when) rather than how to estimate retention, model provisioning lead times, or forensically identify unlogged consolidations.
2. **Candidates already ranked:** none. `series_c_covenant_and_arr_memo.pdf` lists `{2027-Q1, 2027-Q2, 2027-Q3, 2027-Q4}` and `No FY2027 Trigger` strictly as the Clause 6.4 reporting outcomes; no file scores, ranks, or projects quarter-end ARR or the milestone quarter.
3. **A helper-only artifact:** none. All 17 files in `target/` serve authentic organisational purposes (covenant/legal governance, billing engineering release notice, RevOps closeout handoff email, SRE outage log, ERP/bank/CRM/amendment/telemetry exports, plus two unlabelled operational distractors in `engineering_sprint_velocity_2026.csv` and `relayops_webinar_pipeline_2026.csv`).
4. **An answer leak:** none. The GBP 42.00 million figure is the covenant threshold given in `prompt.txt` and Clause 6.4; no reconciled `B0`, `R_net(q)`, `N_contracted(q)`, projected `ARR(q)`, or winning quarter appears anywhere in the pack.
5. **A filed sentence read literally:** Contractual clauses in `series_c_covenant_and_arr_memo.pdf` (Sections 1, 2.1-2.3, 3.1-3.4, 4) and `enterprise_order_form_terms_extract.pdf` (Sections 1-4) cleanly fix the graded estimands, accounting rules, populations, and combine identity while leaving all empirical modeling and forensic reconciliation open.
6. **One thing:** none. No single file, column, or sentence makes most of the prompt routine; each pillar turns on distinct work (cross-table bank-wire + seat-pool + outage reconciliation for `B0`, contractual rule replay + empirical provisioning-lag forecasting for `N_contracted`, and survival + post-renewal expansion modeling for `R_net`).

### REVIEW verdicts (Sweeps 1, 4, 5, 6, 9, 11)

- **Sweep 1 (`billing_v2_migration_engineering_notice.txt`):** `harmless` - authentic 16 October 2026 Billing Engineering release notice summarizing the May-September 2026 v1-to-v2 cutover and noting that manual Deal Desk consolidations bypassed the automated batch log; names no pack files and narrates no analytical traps.
- **Sweep 4 (design-note vocabulary across `billing_v2_migration_engineering_notice.txt`, `enterprise_order_form_terms_extract.pdf`, `series_c_covenant_and_arr_memo.pdf` - author ruling):** `harmless` - every flagged word (`enterprise`, `account`, `standard`, `single`, `provisioning`, `series`, `cumulative`) is generic B2B SaaS / Series C covenant terminology; none names a stump, statistical model, or reconciliation algorithm.
- **Sweep 5 (`series_c_covenant_and_arr_memo.pdf` Section 2.1):** `harmless` - standard contractual ARR accounting rule pinning WHAT counts in `B0`, not a methodological HOW-to.
- **Sweep 6 (`series_c_covenant_and_arr_memo.pdf` naming `2027-Q1`..`2027-Q4`):** `harmless` - enumerates the four Clause 6.4 reporting quarters without ranking or revealing the crossing quarter.
- **Sweep 9 (`crm_order_forms_2024_2027.csv`, `signed_enterprise_amendments.jsonl` 2027 dates):** `harmless` - all observed `signed_date` entries are `<= 2026-12-31`; 2027 dates are forward contractual scheduled starts and 90-day break-clause notice deadlines.
- **Sweep 11 (`prompt.txt` deliverable formats):** `harmless` - requests a short written memo and Excel workbook matching the lender covenant brief (`written_brief_pack`); leaks no method, trap, or answer.
