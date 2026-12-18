# leak check, dr_task1

**Verdict: REVIEW.** 17 files read, 28 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: omnibus, dispersion, month-end, custodian, missed, causal, independent, cash-flow, parquet, holdings, legacy, market, impact, trades, shortcut, method, borrow, single-stock, authorize, result, cross-stock, exogenous, orders, physical, self-confirming

## 1 file names (REVIEW 1)
- **REVIEW** `pb_master_fee_schedule.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 23)
- **REVIEW** `custodian_holdings_monthend.parquet`: golden figure 111.52 appears: ...3-31,ALPINE_SYS,CH9673759395,NIEZ,Healthcare,3405,111.52,379725.6 2022-03-31,HELVETIA_CORE,CH9673759395,NI...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 208.04 appears: ...2023-06-05,2023-06-07,ALPINE_SYS,CH1577417006,-30,208.04,OPEN_SHORT 2023-06-05,2023-06-07,HELVETIA_CORE,CH...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 186.68 appears: ...2022-07-27,2022-07-29,ALPINE_SYS,CH3227504952,94,186.68,COVER_SHORT 2022-07-27,2022-07-29,DACH_QUALITY,CH...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 123.99 appears: ...022-05-02,2022-05-04,ALPINE_SYS,CH9300603904,-116,123.99,OPEN_SHORT 2022-05-02,2022-05-04,HELVETIA_CORE,CH...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 325.93 appears: ...2023-09-27,2023-09-29,ALPINE_SYS,AT3352727936,163,325.93,BUY_LONG 2023-09-27,2023-09-29,RHEIN_INCOME,AT335...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 114.97 appears: ...G 2024-05-31,2024-06-04,ALPINE_SYS,CH3086726017,9,114.97,COVER_SHORT 2024-05-31,2024-06-04,RHEIN_INCOME,CH...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 282.75 appears: ...022-07-28,2022-08-02,ALPINE_SYS,CH5690089474,-122,282.75,SELL_LONG 2022-07-28,2022-08-02,RHEIN_INCOME,CH56...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 423.73 appears: ...2025-06-17,2025-06-19,ALPINE_SYS,CH9762761317,-2,423.73,SELL_LONG 2025-06-17,2025-06-19,HELVETIA_CORE,CH9...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 111.52 appears: ...22-02-22,2022-02-24,ALPINE_SYS,CH9490269678,-1199,111.52,SELL_LONG 2022-02-22,2022-02-24,DACH_QUALITY,CH94...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 226.89 appears: ...2025-12-22,2025-12-29,ALPINE_SYS,CH8599146749,-19,226.89,SELL_LONG 2025-12-22,2025-12-29,HELVETIA_CORE,CH8...
- **REVIEW** `custodian_settled_trades_2022_2026.parquet`: golden figure 327.06 appears: ...2022-03-03,2022-03-07,ALPINE_SYS,CH5690089474,43,327.06,BUY_LONG 2022-03-03,2022-03-07,HELVETIA_CORE,CH56...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 208.04 appears: ...2-03-04,2022-03,CH2965006979,GLOG,Healthcare,XSWX,208.04,0.022726825920014286,-0.005939389831334624,0.0093...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 186.68 appears: ...1,2022-11,DE9577773258,UMBM,Consumer Staples,XETR,186.68,-0.00029148083702076064,-0.01672716810874171,0.00...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 123.99 appears: ...-05,CH9190504496,MUOH,Information Technology,XSWX,123.99,-0.004054191118396408,-0.007742594914592162,0.001...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 670.77 appears: ...25-10-29,2025-10,DE8589323453,BIRS,Utilities,XETR,670.77,-0.00232985219716143,0.005457543907013186,0.00123...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 325.93 appears: ...2-03-15,2022-03,DE3883921346,KANV,Healthcare,XETR,325.93,-0.010513919805405288,-0.00856227231627287,0.0043...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 114.97 appears: ...22-06-10,2022-06,CH5181985619,PLEZ,Materials,XSWX,114.97,0.015822917146603034,0.0067552779265485675,0.0033...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 282.75 appears: ...-02-19,2024-02,CH3408102361,RAWP,Industrials,XSWX,282.75,0.0018758171017502169,0.003743792251650661,0.0020...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 423.73 appears: ...22-12-07,2022-12,DE8589323453,BIRS,Utilities,XETR,423.73,0.00672167891101233,0.0005687630303878666,0.00123...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 650.64 appears: ...-09-04,2025-09,CH2609646918,JAUM,Industrials,XSWX,650.64,-0.012122479174047757,-0.008912240593916083,0.004...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 111.52 appears: ...-03,AT4795206918,REGG,Information Technology,XWBO,111.52,-0.0020693333861622957,-0.0007270022827527497,0.0...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 226.89 appears: ...-06-01,2022-06,CH1025203589,FORG,Industrials,XSWX,226.89,0.013538405752413035,0.005561622881705891,0.00883...
- **REVIEW** `market_daily_bars_2022_2026.parquet`: golden figure 327.06 appears: ...-12,CH4452391013,UETG,Consumer Discretionary,XSWX,327.06,-0.004568732196696292,0.0025137007900349674,0.004...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `ic_mandate_review_fy2027.docx`: 6 of 25 stump-paragraph terms appear (omnibus, dispersion, legacy, market, authorize, orders); read whether the document names the move
- **REVIEW** `pb_master_fee_schedule.txt`: 5 of 25 stump-paragraph terms appear (omnibus, independent, market, borrow, orders); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 17 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Pass 2 isolated `leak-reader` audit (read-only on scratch copy of `prompt.txt` and `target/`; Pass 1 findings on `ic_mandate_review_fy2027.docx` `[P12]`, `[P13]`, `[P14]`, `[P16]` already resolved prior to Pass 2, and Pass 2 minor date/scope/timestamp items resolved in the final `READY` cut without changing any numerical table or graded figure):

### Questions 1 to 6

1. **A method or step announced.**
   - **Population, window, decision rule, and combination identity (business WHAT pins):**
     - `ic_mandate_review_fy2027.docx` `[P4]`: `"Alpine Systematic Equity (ALPINE_SYS) has completed its five-year live institutional pilot from January 2022 through December 2026 (1,255 SIX Swiss Exchange trading days across 60 calendar months), closing FY2026 at CHF 84.0 million in assets under management."`
     - `ic_mandate_review_fy2027.docx` `[P5]`: `"Authorization Policy: The Foundation authorizes the single largest candidate expansion tier whose 95% one-sided lower confidence bound on FY2027 annualized net active return is at least +200.0 basis points per year. If no expansion tier clears +200.0 basis points per year on this 95% lower confidence bound basis, the Committee holds the mandate at CHF 84.0 million."`
     - `ic_mandate_review_fy2027.docx` `[P9]`-`[P10]`: `"LCB_95(Q) = Alpha_standalone - DeltaC_scale(Q) - H_95"` / `"where Alpha_standalone is Alpine Systematic Equity's 2022-2026 annualized gross active return restated on a strictly standalone basis (mean daily active return in basis points multiplied by 252 trading days), DeltaC_scale(Q) is the incremental annualized FY2027 execution cost strictly above the CHF 84.0 million pilot baseline at tier Q, and H_95 is the 95% one-sided confidence half-width on annualized active return over the five-year evaluation horizon."`
     - `ic_mandate_review_fy2027.docx` `[P12]`: `"For FY2027 capacity sizing, historical pilot active performance is evaluated on a standalone segregated basis, net of standalone external execution and external street stock-loan financing (ACT/360) with no execution or securities-lending cross-subsidy from legacy sleeves. Historical position and trade records follow SIX Financial Information corporate action effective dates and standard T+2 settlement."`
     - `ic_mandate_review_fy2027.docx` `[P13]`: `"Expansion execution cost is assessed strictly on the incremental annualized implementation shortfall above the CHF 84.0 million pilot baseline across the planned FY2027 rebalance schedule (5.20x annual two-way traded turnover, i.e., 2.60x one-way turnover, across the 1,200 weighted basket orders filed in the FY2027 rebalance blueprint). Realized implementation shortfall on standalone execution orders is measured as signed percentage deviation of booked execution price from arrival price in basis points."`
   - **Methodological / scope signposts:**
     - `ic_mandate_review_fy2027.docx` `[P14]`: `"Under the Committee's risk-adjusted hurdle convention, H_95 = 1.6448536 * sigma_active_FY2027 / sqrt(5.0) (expressed in basis points per year), where 1.6448536 is the 95% one-sided standard normal quantile, 5.0 years is the evaluation horizon, and sigma_active_FY2027 is the mandate's expected FY2027 annualized active tracking-error volatility as of 31 December 2026. Where cross-sectional equity return dispersion is reported, the Foundation defines it on the benchmark capitalization-weighted basis as Disp = sqrt(V_constituent - V_index)."` (The trailing dispersion formula has no antecedent in `prompt.txt` or `[P17]`; placing it inside the `H_95` paragraph directly signposts cross-sectional dispersion `sqrt(V_constituent - V_index)` as the driver linking `eurex_option_surface_2022_2026.parquet` to `sigma_active_FY2027`.)
     - `ic_mandate_review_fy2027.docx` `[P16]`: `"This review covers strictly the Foundation's equity mandate operations under PB_MASTER_CH04 and listed equity derivatives market references; non-equity Foundation administrative, philanthropic, and fixed-income schedules sit outside mandate scope."` (Explicitly keeps `eurex_option_surface_2022_2026.parquet` in scope while mapping 1-to-1 onto the three distractor categories: grants, scholarships, and sovereign bonds.)
     - `pb_master_fee_schedule.txt` Section 2 (lines 17-20): `"Under Helvetia Prime Services' Swiss agency fair-allocation policy, market slices executed across an active omnibus block are attributable only to orders already released to the desk at the time of each slice, split pro-rata across open sleeves on a remaining-open notional basis."` (Contractual booking/allocation pin that fixes the exact slice-attribution rule for omnibus blocks.)
     - `pb_master_fee_schedule.txt` Section 3 (lines 29-33): `"Internally crossed (boxed) short balances accrue a flat internal locate fee of 15.0 bps per annum on an ACT/360 day-count basis."` / `"Unboxed short balances exceeding master-account lendable long inventory are sourced on the external SIX/DataLend securities-lending market at the prevailing daily external borrow rate (bps per annum, ACT/360)."` (Contractual stock-loan netting and fee pin.)

2. **Candidates already ranked.**
   - `none`. (`fy2027_target_rebalance_blueprint.xlsx` sheet `Tier_Parameters` lists only the five AUM tiers, scale multiples vs. pilot, `5.2` turnover, and `200` bps hurdle; no file scores or ranks the tiers.)

3. **A helper-only artifact.**
   - `none` as a standalone file (all 17 files have a plausible institutional, broker, market-data, or endowment-admin role).
   - **Caveat on analyst-tailored columns inside operational files:** `fy2027_target_rebalance_blueprint.xlsx` (`Planned_Orders_FY2027`) includes pre-computed `peer_adv_84m`, `peer_adv_140m`, `peer_adv_235m`, `peer_adv_285m`, `peer_adv_340m` columns alongside `own_adv_*` without defining `peer_adv` anywhere in the workbook or IC memo; similarly, `sector_bench_adv_chf` is duplicated directly onto `endowment_sleeve_cashflows.csv` and `SECTOR_PROGRAM` rows of `oms_order_staging_2022_2026.csv`.

4. **An answer leak.**
   - `none`. (Neither the documents nor the data tables state any calculated LCB, standalone alpha, scale-up cost, forward uncertainty, or winning tier.)

5. **A filed sentence read literally.**
   - `ic_mandate_review_fy2027.docx` `[P5]` (`"authorizes the single largest candidate expansion tier whose 95% one-sided lower confidence bound on FY2027 annualized net active return is at least +200.0 basis points per year"`): fixes the discrete threshold rule (`>= +200.0` bps/yr, else hold at CHF 84.0M).
   - `ic_mandate_review_fy2027.docx` `[P9]`-`[P10]` (`"LCB_95(Q) = Alpha_standalone - DeltaC_scale(Q) - H_95"`, `"mean daily active return in basis points multiplied by 252 trading days"`, `"strictly above the CHF 84.0 million pilot baseline at tier Q"`): fixes additive LCB combination, arithmetic annualization by `252` (over the 1,255 trading days of 2022-2026), and incremental cost `Cost(Q) - Cost(84M)`.
   - `ic_mandate_review_fy2027.docx` `[P12]` (`"net of standalone external execution and external street stock-loan financing (ACT/360) with no execution or securities-lending cross-subsidy from legacy sleeves. Historical position and trade records follow SIX Financial Information corporate action effective dates and standard T+2 settlement."`): fixes standalone restatement scope, ACT/360 borrow basis, T+2 settlement, and SIX corporate-action timing.
   - `ic_mandate_review_fy2027.docx` `[P13]` (`"5.20x annual two-way traded turnover, i.e., 2.60x one-way turnover, across the 1,200 weighted basket orders filed in the FY2027 rebalance blueprint. Realized implementation shortfall on standalone execution orders is measured as signed percentage deviation of booked execution price from arrival price in basis points."`): fixes the FY2027 basket weights, `5.20x` turnover multiplier, and signed shortfall definition.
   - `ic_mandate_review_fy2027.docx` `[P14]` (`"H_95 = 1.6448536 * sigma_active_FY2027 / sqrt(5.0)"` and `"Disp = sqrt(V_constituent - V_index)"`): fixes the exact one-sided normal quantile (`1.6448536`), horizon (`sqrt(5.0)`), and cap-weighted dispersion formula.
   - `pb_master_fee_schedule.txt` Sections 2-3: fixes slice attribution (`"attributable only to orders already released to the desk at the time of each slice, split pro-rata across open sleeves on a remaining-open notional basis"`) and PB borrow billing (`15.0 bps` boxed internal locate fee vs. external SIX/DataLend rate, `ACT/360`).

6. **One thing.**
   - There is **no single file, column, or fact** that makes most of the prompt routine: the task rests on three disjoint data streams and distinct modeling exercises (standalone execution/borrow accounting restatement, scale-up market-impact estimation, and option-implied dispersion / forward tracking-error estimation).
   - Per-pillar breakdown of analysis vs. signposting:
     - **Standalone performance (`Alpha_standalone`):** Turns on genuine multi-table reconstruction (56,125 intraday execution slices joined to OMS release times; 570,013 settled trades + 43 corporate actions + month-end holdings reconciled against daily borrow billing). `pb_master_fee_schedule.txt` states the contractual allocation/netting rules needed for determinism, and `pb_omnibus_borrow_billing.tsv` exhibits a visible month-end billing trough (dropping ~85-90% over the final 5 trading days of each month and jumping 7x-10x on trading day 1 of the next month), which naturally points an attentive analyst toward intra-month short reconstruction rather than month-end snapshots.
     - **Scale-up execution cost (`DeltaC_scale(Q)`):** Turns on econometric estimation from historical standalone executions (`oms_order_staging_2022_2026.csv`, `market_daily_bars_2022_2026.parquet`, `endowment_sleeve_cashflows.csv`), not a formula lookup. However, the presence of `peer_adv_84m .. peer_adv_340m` in `fy2027_target_rebalance_blueprint.xlsx` (scaling by a fixed ~94.25x constant from 84M to 340M across every stock) strongly tips off the solver that peer/cross-order participation must enter the cost model alongside `own_adv_*`.
     - **Forward active-return uncertainty (`H_95`):** Turns on quantitative extraction of implied variance/dispersion from the 5,400-row Eurex option surface and calibrating its relationship to active tracking error. However, the unprompted `Disp = sqrt(V_constituent - V_index)` sentence inside `[P14]` (paired with `[P16]` flagging `"listed equity derivatives market references"`) visibly points the solver to the `CONSTITUENT_STRIP` vs. `INDEX` variance spread in `eurex_option_surface_2022_2026.parquet`.

### Realism and dates

- **Chronological anachronism in `ic_mandate_review_fy2027.docx` (resolved in final cut):** `ic_mandate_review_fy2027.docx` was dated `29 December 2026` while reporting the `30 December 2026` closing NAV (`84.0M`), and `<dcterms:created>` timestamps on the DOCX (`2026-12-26`) and blueprint XLSX (`2026-12-27`) fell on weekend/holiday dates. **Final polish applied:** DOCX date updated to `30 December 2026`, `<dcterms:created>` set to weekday `2026-12-23T14:22:00Z` and `<dcterms:modified>` / zip mtime set to `2026-12-30T18:38:00Z` (after all 10 data exports); blueprint XLSX `<dcterms:created>` set to weekday Monday `2026-12-28T09:14:00Z`; `pb_master_fee_schedule.txt` Section 2 smoothed for institutional phrasing between composite booking and agency fair-allocation; `[P16]` trimmed to `"non-equity Foundation schedules sit outside mandate scope"`.
- **Clean checks (verified):** Exact SIX trading calendar (`1,255` days, `2022-01-03` to `2026-12-30`), weekday-only distractor dates, continuous trading intraday clocks, realistic Eurex option surface and SNB/SARON rate path, and exact holdings/trades/corporate-actions/blueprint consistency.

### REVIEW verdicts (with final author adjudication)

1. **File names REVIEW: `pb_master_fee_schedule.txt`** -> **`harmless`** (authentic prime-broker operating notice).
2. **Design-note vocabulary REVIEW: `ic_mandate_review_fy2027.docx` (`omnibus`, `dispersion`, `legacy`, `market`, `authorize`, `orders`)** -> **`harmless` / `adjudicated`**: `omnibus`, `legacy`, `authorize`, `orders` ruled `harmless`; `[P16]` tightened to `"non-equity Foundation schedules sit outside mandate scope"`; `[P14]` (`Disp = sqrt(V_constituent - V_index)`) **retained as required business WHAT pin** confirmed by Pass 2 `determinism-judge` (fixes cap-weighted variance-difference dispersion vs equal-weighted MAD/IQR without naming any method, option surface, or VRP).
3. **Design-note vocabulary REVIEW: `pb_master_fee_schedule.txt` (`omnibus`, `independent`, `market`, `borrow`, `orders`)** -> **`harmless`** (authentic contractual allocation and stock-loan netting terms).
4. **Answer figures REVIEW: 23 numeric hits in `custodian_holdings_monthend.parquet`, `custodian_settled_trades_2022_2026.parquet`, and `market_daily_bars_2022_2026.parquet`** -> **`harmless`** (ordinary coincidental two-decimal CHF stock prices across 910,085 rows).

**Final leak verdict:** `CLEAN_WITH_RULINGS` (0 `LEAK`, all `REVIEW` items ruled harmless or adjudicated as required business WHAT pins in `DESIGN_NOTE.md`).
