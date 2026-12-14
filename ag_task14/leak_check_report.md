# leak check, ag_task14

**Verdict: REVIEW.** 14 files read, 57 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: capture, textbook, pay-as-bid, commit, structural, overhaul, lewbel, within-auction, statnett, missed, nk-psh-, linear, common, turbine, volatility, nested, standard, shifts, pumping, private, clearing, historical, spread, bellman, calibrated

## 1 file names (REVIEW 1)
- **REVIEW** `nordfjord_legacy_scada_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `term_sheet_nk_psh_2029.pdf`: 13 of 25 stump-paragraph terms appear (capture, pay-as-bid, commit, overhaul, statnett, nk-psh-); read whether the document names the move

## 6 ranking artifacts (REVIEW 2)
- **REVIEW** `nordfjord_legacy_scada_etl.py`: names 3 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `term_sheet_nk_psh_2029.pdf`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `nordfjord_winter2029_contract_schedule.xlsx`: 7 ISO dates after 2028-02-18, e.g. 2028-11-01, 2029-03-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Audited `prompt.txt` and all 14 shipped files in `target/` strictly from the isolated scratch pack (`as_of = 2028-02-18`), without solving the task or computing any graded figures.

### Questions 1 to 6

1. **A method or step announced.** **None** for any analytical, econometric, or structural estimation step (no file names IV/2SLS, endogeneity, bid-shading inversion/GPV, deconvolution/Kotlarski, unobserved heterogeneity, Rust NFXP, Bellman/VFI, CCP/Hotz-Miller, or logit/EV1 shocks). Only operational conformation, population/window scoping, and contractual estimand definitions are stated:
   - `term_sheet_nk_psh_2029.pdf`, Sec. 1.2: `"Storevatn operational dispatch, Statnett NO5 grid telemetry, and Nord Pool NO5 market settlement records span calendar 2025-01-01 through 2027-12-31, while the Storevatn reversible turbine reliability historian retains 350 cumulative operating months per unit since 1996-1998 commissioning (month_idx 0..349 across 24 units), all conformed via the station conformation pipeline (nordfjord_legacy_scada_etl.py, Release 4.2.0)."`
   - `term_sheet_nk_psh_2029.pdf`, Sec. 1.2: `"This schedule applies strictly to Storevatn station (NK_STOREVATN) and NO5 bidding zone records; benchmark exports from other stations, neighboring bidding zones, catchment hydrology surveys, and municipal water concession fee schedules are outside scope."`
   - `term_sheet_nk_psh_2029.pdf`, Sec. 2.1: `"Each 12-hour operating shift block s records net station output equal to turbine generation plus upper-reservoir storage change, Y_s = E_gen,s + Delta_Storage,s (MWh/shift), across all 2,160 conformed Storevatn shift blocks (1,080 operating days x 2 shifts)."`
   - `term_sheet_nk_psh_2029.pdf`, Sec. 2.2: `"The certified capture ratio equals M_capture = E[C_(1:5)] / P_pump_offpeak, where P_pump_offpeak is the conformed mean NOK/MWh price across the 7,200 flagged winter off-peak pumping settlement hours (is_winter_offpeak = 1 across 2025-2027)."`
   - `term_sheet_nk_psh_2029.pdf`, Sec. 2.3: `"The relative economic weighting between scheduled overhaul cost and incremental wear-outage disutility is established by Nordfjord's actual 350-month historical fleet maintenance practice across both cascades (at baseline penalty weight lambda_hist = 1.0 and corporate monthly discount factor beta = 0.96), rather than by scheduled downtime duration (0.76 unit-month) alone. Routine forced outage risk at zero wear (x = 0, forced outage 0.004) is normal operating baseline (zero incremental wear penalty); under Winter 2028/29 bilateral peak-shaving duty, contractual liquidated-damages exposure scales incremental wear disutility (proportional to x) by lambda_W29 = 5.4 ... Certified firm availability A_firm is the steady-state unit availability (1 - expected overhaul downtime - expected forced outage) under forward-looking optimal preventive overhaul scheduling in the Winter 2028/29 duty regime..."` (This pins the contractual estimand and prevents a pure-downtime fork without disclosing any estimation method.)
   - `term_sheet_nk_psh_2029.pdf`, Sec. 3.1 (mirrored in `nordfjord_winter2029_contract_schedule.xlsx`, `Underwriting_Hurdles`): `"The three component estimates multiply into the binding Net Arbitrage Coverage Ratio ACR_2029 = eta_rt * M_capture * A_firm and two diagnostic underwriting hurdle ratios: G1_Energy_Spread_Cov = eta_rt * M_capture and G2_Firm_Capture_Yield = M_capture * A_firm. Band boundaries are inclusive at the lower bound (>=). ACR_2029 is the sole binding band classifier."`

2. **Candidates already ranked.** **none.** Both `term_sheet_nk_psh_2029.pdf` (Sec. 3.1) and `nordfjord_winter2029_contract_schedule.xlsx` (`Underwriting_Hurdles`) contain only static contractual threshold tables for `COMMIT_FULL` (320 MW, `ACR_2029 >= 1.19`), `COMMIT_REDUCED` (200 MW, `1.04 <= ACR_2029 < 1.19`), and `DECLINE_MERCHANT` (0 MW, `ACR_2029 < 1.04`), with no scoring, evaluation, or pre-selection of Storevatn.

3. **A helper-only artifact.** **none.** Every file serves an in-fiction organizational purpose: `term_sheet_nk_psh_2029.pdf` and `nordfjord_winter2029_contract_schedule.xlsx` are Commercial Risk Desk underwriting governance schedules; `nordfjord_legacy_scada_etl.py` is Operations Data Engineering's production conformation pipeline (`Release 4.2.0`, expressly cited in Term Sheet Sec. 1.2); the 7 raw feeds are station/Statnett/Nord Pool/ECB/historian exports; and the 4 out-of-scope files (`aurland_sister_station_benchmark_2025_2027.csv`, `nordpool_no2_spot_clearing_archive_2025_2027.csv`, `sogn_snowpack_lidar_transects_2027.csv`, `vestland_municipal_water_rights_concession_2028.xlsx`) are plausible regional/corporate reference archives.

4. **An answer leak.** **none.** No file states or hardcodes `eta_rt`, `E_nat`, gross pumping GWh, `E[C_(1:5)]`, `E[C_(5:5) - C_(1:5)]`, `M_capture`, `A_firm`, equilibrium overhaul rate, steady-state mean wear, `G1`, `G2`, `ACR_2029`, or the certified commitment band.

5. **A filed sentence read literally.** Five contractual specification sentences literally fix population, accounting, or aggregation rules (without leaking methods or outcomes):
   - `term_sheet_nk_psh_2029.pdf`, Sec. 1.2: pins the 5 conformed Storevatn/NO5 staging tables via `nordfjord_legacy_scada_etl.py` Release 4.2.0 and excludes the 4 regional/benchmark files.
   - `term_sheet_nk_psh_2029.pdf`, Sec. 2.1: pins the 2,160-shift estimation population, the `420.0 m` reference-head evaluation point, `E_nat = 2 * mean_shift_inflow`, and `gross_pumping = 250.0 / eta_rt`.
   - `term_sheet_nk_psh_2029.pdf`, Sec. 2.2: pins `P_pump_offpeak` as the unweighted mean across all 7,200 conformed `is_winter_offpeak = 1` hours and defines `M_capture = E[C_(1:5)] / P_pump_offpeak` and `E[C_(5:5) - C_(1:5)]` over `N = 5` competing bidders.
   - `term_sheet_nk_psh_2029.pdf`, Sec. 2.3 (mirrored in `nordfjord_winter2029_contract_schedule.xlsx`, `Overhaul_Schedule`): pins start-of-month reset dynamics (`x_{t+1} = 0 + dx`), linear-in-`x` incremental wear disutility (scaled `5.4x` excluding the `x = 0` baseline `0.004`), calibration on all 24 units / 350 months across both cascades at `beta = 0.96`, and `A_firm = 1 - 0.76 * P(overhaul) - E[(1 - d) * (0.004 + 0.003 * x)]` in steady state.
   - `term_sheet_nk_psh_2029.pdf`, Sec. 3.1: pins exact multiplicative underwriting formulas (no intermediate rounding per Sec. 1.1) and inclusive lower-bound classification into `COMMIT_FULL` / `COMMIT_REDUCED` / `DECLINE_MERCHANT`.

6. **One thing.** **No single file, sentence, column, or pattern makes the core ask routine.** Running `nordfjord_legacy_scada_etl.py` automates raw data conformation (and produces the denominator `P_pump_offpeak`), and the term sheet / contract schedule fix the underwriting formulas; however, all three analytical stages remain wholly unsolved and turn on genuine structural modeling (Stage 1 conversion efficiency identification separated from unmeasured alpine inflow, Stage 2 strategic Pay-As-Bid auction inversion separating common daily conditions from idiosyncratic plant costs, and Stage 3 forward-looking dynamic overhaul equilibrium under Winter 2028/29 duty).

### Realism and dates

Chronology across all 14 files is clean against `as_of = 2028-02-18`:
- Governance & pipeline stamps: `vestland_municipal_water_rights_concession_2028.xlsx` (`2028-01-30`), `nordpool_no5_settlement_ledger_2025_2027.json` (`extract_date = 2028-02-06`; latest `D+14_FINAL` publication `2028-01-14T11:30:00Z`), `nordfjord_legacy_scada_etl.py` (`2028-02-10`), `nordfjord_winter2029_contract_schedule.xlsx` (`2028-02-12`), `term_sheet_nk_psh_2029.pdf` (Issued `2028-02-14`, Effective `2028-02-18`).
- Historical data spans: all operational/market/FX/benchmark/snowpack/inspection records lie within `2025-01-01`–`2027-12-31` (lifetime turbine panels `month_idx 0..349` since 1996–1998 commissioning). The only dates after `2028-02-18` are prospective Winter 2028/29 contract horizon dates (`2028-11-01` to `2029-03-31`).

### REVIEW verdicts

- **R1 (`file names`, `nordfjord_legacy_scada_etl.py`)**: **harmless** — In-fiction production operational conformation pipeline (`Release 4.2.0`, maintained by Nordfjord Operations Data Engineering and designated in `term_sheet_nk_psh_2029.pdf` Sec. 1.2). Full inspection confirms it performs strictly multi-stream raw ETL conformation and V01–V06 structural health checks, with zero econometric modeling, auction inversion, dynamic optimization, or answer construction.
- **R2 (`design-note vocabulary`, `term_sheet_nk_psh_2029.pdf`)**: **harmless** — Flagged terms (`capture`, `pay-as-bid`, `commit`, `overhaul`, `statnett`, `nk-psh-`) are ordinary Nordic hydropower commercial/contractual vocabulary in the binding underwriting term sheet (`NK-PSH-2029`). The document names zero econometric, statistical, or structural estimation methods or analytical moves.
- **R3 (`ranking artifacts`, `nordfjord_legacy_scada_etl.py`)**: **harmless** — None of the commitment-band candidates (`COMMIT_FULL`, `COMMIT_REDUCED`, `DECLINE_MERCHANT`), coverage ratios (`ACR_2029`, `G1`, `G2`), or underwriting stage metrics appear anywhere in the ETL script; numeric mappings are strictly operational constants/registries with no scoring or ranking on the decision question.
- **R4 (`ranking artifacts`, `term_sheet_nk_psh_2029.pdf`)**: **harmless** — Section 3.1 is a static contractual underwriting threshold table mapping `ACR_2029` (and diagnostic `G1`/`G2`) ranges to `COMMIT_FULL` (320 MW), `COMMIT_REDUCED` (200 MW), and `DECLINE_MERCHANT` (0 MW). It defines the decision rule without evaluating, ranking, or pre-deciding Storevatn's outcome.
- **R5 (`dates after the setting`, `nordfjord_winter2029_contract_schedule.xlsx`)**: **harmless** — All 7 post-`2028-02-18` ISO dates are prospective Winter 2028/29 contract delivery horizon dates (`2028-11-01` and `2029-03-31`). Workbook timestamps (`2028-02-12`) and all operational effective dates (`2028-02-18`, `2026-07-01`) are on or before `as_of = 2028-02-18`, with no historical or outcome leaks.

Solver's-eye verdict: CLEAN
