# leak check, task39

**Verdict: REVIEW.** 15 files read, 64 golden figures and 2 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: tranches, retail, operational, wholesale, corporate, spread, reflex, reserve, return, stopped, archive, shortcut, business, sight-deposit, placements, fixed-term, standard, regression, leaves, giving, recency, scenario, composite, independent, section

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `ALCO_LCR_2027_liquidity_stress_standard.pdf`: 13 of 25 stump-paragraph terms appear (tranches, retail, operational, corporate, reserve, archive); read whether the document names the move
- **REVIEW** `treasury_it_platform_budget_2027.pdf`: 4 of 25 stump-paragraph terms appear (retail, corporate, archive, standard); read whether the document names the move

## 9 dates after the setting (REVIEW 4)
- **REVIEW** `alco_liquidity_policy_2027.xlsx`: 7 ISO dates after 2027-01-08, e.g. 2027-01-11, 2027-01-15, 2027-01-18, 2027-01-22, 2027-01-25
- **REVIEW** `alco_stress_scenario_2027.csv`: 25 ISO dates after 2027-01-08, e.g. 2027-01-11, 2027-01-12, 2027-01-13, 2027-01-14, 2027-01-15
- **REVIEW** `branch_network_lease_obligations_2027.xlsx`: 49 ISO dates after 2027-01-08, e.g. 2028-07-31, 2028-08-31, 2028-11-30, 2029-01-15, 2029-06-15
- **REVIEW** `retail_term_active_book_dec2026.csv`: 18610 ISO dates after 2027-01-08, e.g. 2027-01-11, 2027-01-12, 2027-01-13, 2027-01-14, 2027-01-15

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 3)
- **REVIEW** `metadata.json`: files.alco_stress_scenario_2027.csv.covers shares the design note's stump vocabulary (wholesale, business, scenario): say what the task decides, not how
- **REVIEW** `metadata.json`: files.retail_term_monthly_book_summary_2022_2026.csv.covers shares the design note's stump vocabulary (retail, placements, fixed-term): say what the task decides, not how
- **REVIEW** `metadata.json`: files.retail_term_lifecycle_events_2022_2026.csv.covers shares the design note's stump vocabulary (retail, placements, fixed-term): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

---

## Solver's-eye read (Isolated `leak-reader` Pass 2 + REVIEW Adjudication)

**Overall Leak Verdict: CLEAN** (0 LEAK; all 9 mechanical REVIEW items cleared as benign domain terminology or forward contractual/scenario schedules).

1. **Prompt and documents giving away the method**: **None.** Neither `prompt.txt` nor `ALCO_LCR_2027_liquidity_stress_standard.pdf` names any estimation family, lag structure, coupling model, or hazard curve; Section 4.1 explicitly leaves modeling choices open to out-of-time forecast accuracy on closed 2022 to 2026 archives. Sections 1.2 to 1.4 and 2.1 to 3.3 pin scope exclusions, `APPROVED_2027` policy supersession, Layer-1 archive conformance, accounting estimands (`ExternalOutflow = dU - dD`), and the discrete EUR 25M tranche sizing rule without telegraphing any analytical stump.
2. **Ranking or answer giveaways**: **None.** Both `prompt.txt` and `ALCO_LCR_2027_liquidity_stress_standard.pdf` stay strictly neutral (explicitly accommodating a 0-tranche outcome); no sheet name, filename, header, or note hints at regional rankings, breaching books, or funding totals.
3. **Helper-only files or planted-trick pointers**: **None.** `wholesale_anchor_sweeps_daily_2022_2026.csv` is never even named in the standard PDF, and no document mentions distributed lags, draw-and-park recycling, or off-balance-sheet stopped-customer recency.
4. **Golden figures or hidden content in inputs**: **None.** Verified across all 15 files (PDFs, XLSX workbooks, CSVs) alongside `audit_containers.py` PASS (0 FAIL, 0 WARN) and zero hidden sheets/comments/metadata.
5. **Mechanical REVIEW adjudication**:
   - **Sweep 4 (2 REVIEWs)**: `ALCO_LCR_2027_liquidity_stress_standard.pdf` (`tranches, retail, operational, corporate, reserve, archive`) and `treasury_it_platform_budget_2027.pdf` (`retail, corporate, archive, standard`) share only ordinary commercial-banking perimeter nouns; neither names any analytical move or method. **CLEARED.**
   - **Sweep 9 (4 REVIEWs)**: All dates after `as_of = 2027-01-08` are legitimate forward schedules or future contractual maturities known prior to `2027-01-08`: `alco_liquidity_policy_2027.xlsx` (approved Jan-2027 stress horizon weeks `2027-01-11..25`), `alco_stress_scenario_2027.csv` (approved 30-business-day forward stress scenario `2027-01-11..2027-02-12`), `branch_network_lease_obligations_2027.xlsx` (contractual branch lease expiry dates `2028..2033`), and `retail_term_active_book_dec2026.csv` (contractual maturity dates `2027..2029` of active 31 Dec 2026 deposits). Zero post-as-of realized observations exist in any archive. **CLEARED.**
   - **Sweep 13 (3 REVIEWs)**: `metadata.json` sits outside `target.zip` and uses plain factual descriptions (`wholesale`, `business`, `scenario`, `retail`, `placements`, `fixed-term`) describing file contents without stating any method or answer. **CLEARED.**
6. **Realism polish verified**: Pass 2 `leak-reader` confirmed Pass 1 fixes (issue date `15 December 2026` post 11 Dec ALCO approval, locally interleaved `B02`/`P02` retransmissions, no Christmas/weekend postings, chronological bank-wide retail lifecycle log, `original_tenor_months >= remaining_months` on 100% of active contracts). Three remaining non-leak realism blemishes surfaced in Pass 2 (`branch_network_lease_obligations_2027.xlsx` IFRS 16 PV and hub floor areas, `residential_mortgage_prepayment_panel_2022_2026.csv` 2022-2026 Dutch mortgage rate trajectory, and `retail_term_active_book_dec2026.csv` hard-clip principal spikes & uniform ~EUR 180k contract sizing) were resolved cleanly in `pack.py` with zero impact on any core estimate and mechanically asserted in `checks.py` (`99/99` PASS).

