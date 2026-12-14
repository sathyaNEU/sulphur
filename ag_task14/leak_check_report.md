# leak check, ag_task14

**Verdict: REVIEW.** 13 files read, 56 golden figures and 10 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: commit, overhaul, capture, historical, pay-as-bid, missed, nk-psh-, bellman, clearing, turbine, winning, structural, nested, inflow, pumping, marginal, outage, statnett, weather-controlled, markov, spread, golden, reflex, standard, alpine

## 1 file names (REVIEW 1)
- **REVIEW** `nordfjord_legacy_scada_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `statnett_grid_dispatch_telemetry_2025_2027.csv`: golden figure 0.7124 appears: ....523,50.0198,542.6448,81.080630,0.000000,0.000000,0.7124,175.886 21.05.2026 17:00,0,MW,ACTIVE,1,2026051,23...
- **REVIEW** `statnett_grid_dispatch_telemetry_2025_2027.csv`: golden figure 0.3519 appears: ...49,49.9992,458.4586,87.294625,550.851363,0.000000,0.3519,155.922 2027-12-08T18:00:00+01:00,0,MW,ACTIVE,1,2...
- **REVIEW** `statnett_grid_dispatch_telemetry_2025_2027.csv`: golden figure 0.6913 appears: ...325,49.9192,531.1125,110.116166,0.000000,0.000000,0.6913,165.045 2026-01-14T19:00:00+01:00,0,MW,ACTIVE,1,2...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `term_sheet_nk_psh_2029.pdf`: 14 of 25 stump-paragraph terms appear (commit, overhaul, capture, historical, pay-as-bid, nk-psh-); read whether the document names the move

## 6 ranking artifacts (REVIEW 2)
- **REVIEW** `nordfjord_legacy_scada_etl.py`: names 3 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `term_sheet_nk_psh_2029.pdf`: names 5 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `nordfjord_winter2029_contract_schedule.xlsx`: 7 ISO dates after 2028-02-18, e.g. 2028-11-01, 2029-03-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No statistical, econometric, or structural estimation method (e.g., IV/2SLS, instrument selection, GPV/first-price bid inversion, KDE, Rust NFXP, Hotz-Miller CCP, Bellman fixed point, or Type-I EV logit) is announced in any file. Conformation steps, scope/populations, windows, and contract accounting definitions are filed in `term_sheet_nk_psh_2029.pdf` (mirrored in `nordfjord_winter2029_contract_schedule.xlsx`), covering Sec 1.2 conformation authority, Sec 2.1 daily energy identity at 420.0 m head on active pumping days, Sec 2.2 Uniform Marginal Clearing against N = 5 rivals over 7,200 flagged winter off-peak hours, Sec 2.3 start-of-month overhaul reset timing (`x_{t+1} = 0 + dx`) and baseline `x = 0` wear-penalty normalization at `beta = 0.96` and `lambda_W29 = 5.4`, and Sec 3.1 multiplicative ratios and lower-inclusive commitment bands.
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. (`nordfjord_legacy_scada_etl.py` is Nordfjord Kraftsamband AS's in-fiction production conformation pipeline cited in Term Sheet Sec 1.2 performing zero statistical or structural modeling.)
4. **An answer leak.** none.
5. **A filed sentence read literally.** Sec 1.1, Sec 2.1, Sec 2.2, Sec 2.3, and Sec 3.1 literally fix unrounded multiplicative aggregation, `Y_t` on `E_pump,t > 0` days at 420.0 m head, `M_capture = E[C_(1:5)] / P_pump_offpeak` across `is_winter_offpeak = 1` hours, start-of-month overhaul reset (`x_{t+1} = 0 + dx`), baseline `x = 0` wear-penalty normalization, `beta = 0.96`, `dt_oh = 0.76`, `0.004 + 0.003 * x`, `lambda_W29 = 5.4`, and sole band classification on `ACR_2029`.
6. **One thing.** No single file, sentence, column, or planted pattern makes the core analysis routine. Running `nordfjord_legacy_scada_etl.py` automates Layer-1 conformation, while all three analytical stages turn on genuine structural methodology (causal/IV identification in Stage 1, auction cost inversion in Stage 2, and dynamic discrete choice equilibrium in Stage 3).

### Realism and dates

Chronology against `as_of = 2028-02-18` is clean and internally consistent across all 13 files; the only dates after `2028-02-18` are the prospective Winter 2028/29 contract delivery window (`2028-11-01` to `2029-03-31`).

### REVIEW verdicts

- **R1 (`file names`, `nordfjord_legacy_scada_etl.py`):** `harmless` (in-fiction production conformation pipeline v4.1.2, zero modeling or band logic).
- **R2a (`answer figures`, `statnett_grid_dispatch_telemetry_2025_2027.csv`, `0.7124`):** `harmless` (ordinary hourly summer hydro-spillage reading; pure numeric coincidence).
- **R2b (`answer figures`, `statnett_grid_dispatch_telemetry_2025_2027.csv`, `0.3519`):** `harmless` (ordinary hourly summer hydro-spillage reading; pure numeric coincidence).
- **R2c (`answer figures`, `statnett_grid_dispatch_telemetry_2025_2027.csv`, `0.6913`):** `harmless` (ordinary hourly summer hydro-spillage reading; pure numeric coincidence).
- **R3 (`design-note vocabulary`, `term_sheet_nk_psh_2029.pdf`):** `harmless` (commercial contract terms only; names no econometric, statistical, or structural estimation method).
- **R4 (`ranking artifacts`, `nordfjord_legacy_scada_etl.py`):** `harmless` (benign ETL metadata bounds only; zero commitment bands or candidate ranking).
- **R5 (`ranking artifacts`, `term_sheet_nk_psh_2029.pdf`):** `harmless` (static contractual cutoff table in Sec 3.1; does not score or rank candidates).
- **R6 (`dates after the setting`, `nordfjord_winter2029_contract_schedule.xlsx`):** `harmless` (prospective Winter 2028/29 delivery dates `2028-11-01`..`2029-03-31`).

Solver's-eye verdict: CLEAN


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No statistical, econometric, or structural estimation method (e.g., IV/2SLS, instrument selection, GPV/first-price bid inversion, KDE, Rust NFXP, Hotz-Miller CCP, Bellman fixed point, or Type-I EV logit) is announced in any file. Conformation steps, scope/populations, windows, and contract accounting definitions are filed in `term_sheet_nk_psh_2029.pdf` (mirrored in `nordfjord_winter2029_contract_schedule.xlsx`), covering Sec 1.2 conformation authority, Sec 2.1 daily energy identity at 420.0 m head on active pumping days, Sec 2.2 Uniform Marginal Clearing against N = 5 rivals over 7,200 flagged winter off-peak hours, Sec 2.3 start-of-month overhaul reset timing (`x_{t+1} = 0 + dx`) and baseline `x = 0` wear-penalty normalization at `beta = 0.96` and `lambda_W29 = 5.4`, and Sec 3.1 multiplicative ratios and lower-inclusive commitment bands.
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. (`nordfjord_legacy_scada_etl.py` is Nordfjord Kraftsamband AS's in-fiction production conformation pipeline cited in Term Sheet Sec 1.2 performing zero statistical or structural modeling.)
4. **An answer leak.** none.
5. **A filed sentence read literally.** Sec 1.1, Sec 2.1, Sec 2.2, Sec 2.3, and Sec 3.1 literally fix unrounded multiplicative aggregation, `Y_t` on `E_pump,t > 0` days at 420.0 m head, `M_capture = E[C_(1:5)] / P_pump_offpeak` across `is_winter_offpeak = 1` hours, start-of-month overhaul reset (`x_{t+1} = 0 + dx`), baseline `x = 0` wear-penalty normalization, `beta = 0.96`, `dt_oh = 0.76`, `0.004 + 0.003 * x`, `lambda_W29 = 5.4`, and sole band classification on `ACR_2029`.
6. **One thing.** No single file, sentence, column, or planted pattern makes the core analysis routine. Running `nordfjord_legacy_scada_etl.py` automates Layer-1 conformation, while all three analytical stages turn on genuine structural methodology (causal/IV identification in Stage 1, auction cost inversion in Stage 2, and dynamic discrete choice equilibrium in Stage 3).

### Realism and dates

Chronology against `as_of = 2028-02-18` is clean and internally consistent across all 13 files; the only dates after `2028-02-18` are the prospective Winter 2028/29 contract delivery window (`2028-11-01` to `2029-03-31`).

### REVIEW verdicts

- **R1 (`file names`, `nordfjord_legacy_scada_etl.py`):** `harmless` (in-fiction production conformation pipeline v4.1.2, zero modeling or band logic).
- **R2a (`answer figures`, `statnett_grid_dispatch_telemetry_2025_2027.csv`, `0.7124`):** `harmless` (ordinary hourly summer hydro-spillage reading; pure numeric coincidence).
- **R2b (`answer figures`, `statnett_grid_dispatch_telemetry_2025_2027.csv`, `0.3519`):** `harmless` (ordinary hourly summer hydro-spillage reading; pure numeric coincidence).
- **R2c (`answer figures`, `statnett_grid_dispatch_telemetry_2025_2027.csv`, `0.6913`):** `harmless` (ordinary hourly summer hydro-spillage reading; pure numeric coincidence).
- **R3 (`design-note vocabulary`, `term_sheet_nk_psh_2029.pdf`):** `harmless` (commercial contract terms only; names no econometric, statistical, or structural estimation method).
- **R4 (`ranking artifacts`, `nordfjord_legacy_scada_etl.py`):** `harmless` (benign ETL metadata bounds only; zero commitment bands or candidate ranking).
- **R5 (`ranking artifacts`, `term_sheet_nk_psh_2029.pdf`):** `harmless` (static contractual cutoff table in Sec 3.1; does not score or rank candidates).
- **R6 (`dates after the setting`, `nordfjord_winter2029_contract_schedule.xlsx`):** `harmless` (prospective Winter 2028/29 delivery dates `2028-11-01`..`2029-03-31`).

Solver's-eye verdict: CLEAN
