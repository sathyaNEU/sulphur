# leak check, ag_task1

**Verdict: REVIEW.** 15 files read, 92 golden figures and 18 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: olimpia, allocation, missed, brooklin, intraday, reservoir, replay, single, reflex, shortcut, lending, independent, forward, non-informative, parity, withdrawn, refuted, result, trapezoidal, stock-fe, raw-btc, balances, static, single-bar, variants

## 3 answer figures in the pack (REVIEW 7)
- **REVIEW** `Investment_Committee_Allocation_Memo.pdf`: golden figure 150 appears: ...tive proposals. The budget supports two equal BRL 150 million live strategy sleeves designated as Fund...
- **REVIEW** `Investment_Committee_Allocation_Memo.pdf`: golden figure 250 appears: ...evaluated independently over calendar year 2027 (250 B3 regular trading sessions) on an undiscounted...
- **REVIEW** `intraday_order_book_bars_2024_2026.csv`: golden figure 1.6504 appears: ...an-Reversion,2,15.9014,16.7429,2.8353,2.8353,0.0,-1.6504 BAR-000723,2024-01-23,Itaim Mean-Reversion,3,15.3...
- **REVIEW** `intraday_order_book_bars_2024_2026.csv`: golden figure 0.0908 appears: ...ela Vista Momentum,1,19.4943,26.4298,0.0,0.0,0.0,-0.0908 BAR-027018,2026-03-31,Bela Vista Momentum,2,16.56...
- **REVIEW** `intraday_order_book_bars_2024_2026.csv`: golden figure 1.0569 appears: ...ria Lima Dispersion,8,13.3482,29.3546,0.0,0.0,0.0,1.0569 BAR-023641,18/12/2025,Vila Olimpia Carry,1,13.700...
- **REVIEW** `intraday_order_book_bars_2024_2026.csv`: golden figure 0.0521 appears: ...ela Vista Momentum,7,15.9207,16.6255,0.0,0.0,0.0,-0.0521 BAR-021888,2025-10-27,Bela Vista Momentum,8,13.32...
- **REVIEW** `strategy_signal_audit_log_2023_2026.csv`: golden figure 0.0908 appears: ...35:35,82.513294,Itaim Mean-Reversion,P06,CROWDED,-0.0908,PCT_PER_DAY AUD-001848,2023-04-28 13:58:26,82.567...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `Investment_Committee_Allocation_Memo.pdf`: 5 of 25 stump-paragraph terms appear (allocation, intraday, independent, forward, withdrawn); read whether the document names the move
- **REVIEW** `Trading_Operations_Desk_Briefing.pdf`: 3 of 25 stump-paragraph terms appear (allocation, intraday, independent); read whether the document names the move

## 5 announcements (REVIEW 2)
- **REVIEW** `Investment_Committee_Allocation_Memo.pdf`: Evaluation is restricted strictly to active December 2026 strategy proposals; withdrawn prior pilots and general corporate administration or office overhead fall outside trading strategy economics and must be excluded.
- **REVIEW** `Trading_Operations_Desk_Briefing.pdf`: Prior to a 2024 reporting standardization, a subset of 2023 audit rows logged daily alpha in percentage points per day rather than basis points per day; every row carries an explicit unit field.

## 6 ranking artifacts (REVIEW 5)
- **REVIEW** `Investment_Committee_Allocation_Memo.pdf`: names 5 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `intraday_order_book_bars_2024_2026.csv`: names 6 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `strategy_allocation_proposals.xlsx`: names 8 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `strategy_execution_fills_2023_2026.csv`: names 6 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `strategy_signal_audit_log_2023_2026.csv`: names 6 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `b3_trading_calendar_2023_2027.csv`: 250 ISO dates after 2026-12-31, e.g. 2027-01-04, 2027-01-05, 2027-01-06, 2027-01-07, 2027-01-08

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated solver's-eye leak read of `ag_task1` v5 (`Pinheiros Electronic Trading S.A.`, Sao Paulo, Brazil, CY 2027, BRL) run exclusively on `/tmp/leak-ag_task1-v5/` (`prompt.txt`, all 3 shipped PDFs, all 3 shipped XLSX workbooks, and all 9 CSV files; zero access to `DESIGN_NOTE.md`, `submission.md`, `generator/`, or `golden/`).

1. **Method or step announced:** None. No analytical or statistical estimation method, model family, covariate selection, or unmentioned table join is announced anywhere in `prompt.txt` or the 15 shipped files. `Investment_Committee_Allocation_Memo.pdf` states only the contractual budget (`BRL 300 million`), two equal `BRL 150 million` Funded sleeves plus one Reserve runner-up, inclusive `9%` hurdle (`BRL 13.50M` in `Mandate_Terms`), 250 B3 sessions, additive undiscounted net-return identity, and exclusion of withdrawn pilots and general corporate administration/office overhead. `Trading_Operations_Desk_Briefing.pdf` states only the B3 session clock, 8-bar grid, and factual Layer-1 archive conventions (`PCT_PER_DAY` unit field in 2023, mixed ISO / `DD/MM/YYYY` dates, exact duplicate batch retries) without mentioning `b3_btc_lending_balances_2023_2026.csv`, `brazil_macro_ois_rates_2023_2026.csv`, or `equity_sector_reference_2026.csv`.
2. **Candidates already ranked:** None. No file scores, ranks, or projects returns for any strategy; `Mandate_Terms` carries only static proposal metadata.
3. **Helper-only artifact:** None. Zero cheat sheets or solver-only guides.
4. **Answer leak:** None. No projected net return, component bridge value, strategy rank, or Funded/Reserve/Rejected call appears anywhere in `prompt.txt` or the 15 shipped files.
5. **Literal rules & distractors:** All four corporate office distractors (`Sao_Paulo_Facilities_Review.pdf`, `staff_commuter_vale_transporte_2026.xlsx`, `office_vendor_invoices_2026.csv`, `it_workstation_asset_inventory_2026.csv`) are genuinely unlabelled with zero self-announcing exclusion wording.
6. **Dates & hidden content:** PASS. Every historical operational, market, macro, and corporate archive ends on or before `2026-12-30` / `2026-12`. The only 2027 dates sit in `b3_trading_calendar_2023_2027.csv` (`period_scope = FORECAST_2027`, 250 scheduled 2027 B3 trading days starting `2027-01-04`) and forward 2027 proposal schedules. Zero author vocabulary, hidden sheets, comments, or house-template leftovers across all 16 inspected files.
7. **REVIEW lines disposition:** All `leak.py` REVIEW lines (`150` sleeve capital, `250` trading sessions, ordinary financial terms in the 2 governing PDFs, static candidate names in operational tables, and 250 scheduled 2027 sessions in the trading calendar) are benign governing/structural inputs with zero leakage.

Verdict: CLEAR
