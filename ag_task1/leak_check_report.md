# leak check, ag_task1

**Verdict: REVIEW.** 16 files read, 70 golden figures and 14 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, margin, dealer, golden, iso-week, pooled, constituent, refuted, result, architecture, variation, strictly, single, selection, har-rv, independent, three-consumer, validated, collar-roll, shadow, held-out, validation, reflex, cutoff, generous

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `IC_Mandate_Selection_Brief.pdf`: candidate "Telok Ayer Endowment Foundation's" sits beside decision vocabulary: ...Trustee Investment Committee will select a single annual volatility-overlay mandate for Telok Ayer Endowment Foundation's SGD 480 million global-Asian equity portfolio. Only the five binding December 2026 deale...
- **REVIEW** `IC_Mandate_Selection_Brief.pdf`: carries 3 of 3 distinctive words of the committed call: 'Harbour Dispersion Overlay'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `IC_Mandate_Selection_Brief.pdf`: 4 of 25 stump-paragraph terms appear (dealer, constituent, single, selection); read whether the document names the move
- **REVIEW** `Trading_Desk_Architecture_Note.pdf`: 7 of 25 stump-paragraph terms appear (margin, dealer, architecture, variation, single, collar-roll); read whether the document names the move

## 5 announcements (REVIEW 2)
- **REVIEW** `IC_Mandate_Selection_Brief.pdf`: Data Governance and Reporting Deliverables All operational records must be deduplicated on unique primary identifiers, conformed to a common calendar date format, and aligned to annualized basis points prior to modeling.
- **REVIEW** `Trading_Desk_Architecture_Note.pdf`: TELOK AYER ENDOWMENT FOUNDATION | QUANTITATIVE TRADING OPERATIONS Trading Floor Infrastructure and Clearing Operations Note Operations Note: TAEF-OPS-1231 | Date: 31 December 2026 | Prepared by: Clifford Woodward, Head of Quantitative Trading Operations 1.

## 6 ranking artifacts (REVIEW 2, INFO 4)
- **REVIEW** `IC_Mandate_Selection_Brief.pdf`: names 6 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `dealer_overlay_proposals.xlsx`: names 10 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `ccp_variation_margin_ledger_2024_2026.csv`: names 3 of 14 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `collar_roll_session_executions_2024_2026.csv`: names 3 of 14 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `delta_hedge_session_fills_2024_2026.csv`: names 3 of 14 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `market_data_feed_incidents_2024_2026.csv`: names 3 of 14 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `asean_market_holidays_and_settlements_2021_2027.csv`: 12 ISO dates after 2026-12-31, e.g. 2027-02-10, 2027-03-11, 2027-03-19, 2027-03-29, 2027-04-12
- **REVIEW** `dealer_overlay_proposals.xlsx`: 75 ISO dates after 2026-12-31, e.g. 2027-01-01, 2027-01-11, 2027-01-22, 2027-02-05, 2027-02-08

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Verdict: CLEAR** (isolated `leak-reader` Pass 2 on `/tmp/leak-ag_task1-v4/` after Pass 1 tightenings).

### Questions 1 to 6
1. **A method or step announced:** None for any analytical/statistical method or stump. Only standard Layer 1 data-hygiene governance is stated in `IC_Mandate_Selection_Brief.pdf` Sec 3 (`"All operational records must be deduplicated on unique primary identifiers, conformed to a common calendar date format, and aligned to annualized basis points prior to modeling."`).
2. **Candidates already ranked (Gate G):** None.
3. **A helper-only artifact:** None (`Trading_Desk_Architecture_Note.pdf` Sec 4 tightened to a single-sentence year-end close governance statement).
4. **An answer leak:** None.
5. **A filed sentence read literally:**
   - `IC_Mandate_Selection_Brief.pdf` Sec 1 excludes withdrawn October 2026 RFP submission `TAEF-RFP-2610-99` (`Keppel Legacy Collar`, `WITHDRAWN`).
   - `IC_Mandate_Selection_Brief.pdf` Sec 2 pins the additive four-component economic cost identity in SGD millions (fixed structuring fee, variance-carry multiplier times summed daily realized variance across scheduled 2027 coverage windows `/ 1,000`, SGD 480M times contracted 2027 sleeve weights valued at Q4 2026 close constituent positioning and 31 Dec 2026 closing 2027 forward strip `/ 10,000`, and full endowment-level direct feed-interruption losses across trading, hedging, and clearing while excluding staff overhead, utilities, grants, and embedded vendor fees).
   - `Trading_Desk_Architecture_Note.pdf` Sec 3 states standard Singapore clearinghouse T+1 business-day morning settlement for daily variation-margin calls without hinting at fallback add-ons or regression lags.
6. **One thing, and realism:** No single file, sentence, or column makes most of the prompt routine; all three cost pillars require independent quantitative modeling across the closed 2021-2026 / 2024-2026 archives.

### Realism and dates
- All document dates (`31 December 2026` ops note `TAEF-OPS-1231`, `18 December 2026` IC memo, `4 December 2026` grants summary), weekday bid submission dates (`2026-12-09` to `2026-12-15`), chronological `Coverage_Windows` and `collar_roll_shadow_pilot_2026.csv`, aligned distractor grant dates/pillars, and public-holiday office utility loads are internally consistent; zero post-2026 realized data leaks.

### REVIEW verdicts
- `IC_Mandate_Selection_Brief.pdf` (SGD 480M portfolio & 5 binding proposals): `harmless` (proposal-ref ordering `01`-`05`; no ranking or spotlighting).
- `IC_Mandate_Selection_Brief.pdf` & `Trading_Desk_Architecture_Note.pdf` (generic terms): `harmless` (no analytical estimator, ISO-week drift, 53-week rollover, floating event jump, dealer-gamma sign reversal, 50/50 cancellation, RCT incompleteness, or T+1 regression lag hinted).
- `IC_Mandate_Selection_Brief.pdf` Sec 3 Data Governance sentence: `harmless` (routine Layer 1 hygiene and unit governance).
- `dealer_overlay_proposals.xlsx`: `harmless` (filed schedule workbook only; zero ranking or embedded 2027 cost answers).
- `asean_market_holidays_and_settlements_2021_2027.csv` & `dealer_overlay_proposals.xlsx` (2027 dates): `harmless` (future 2027 calendar milestones, SGX-ST closures, and contracted coverage windows known on 31 Dec 2026; zero realized 2027 data).

