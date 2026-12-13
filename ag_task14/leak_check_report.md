# leak check, ag_task14

**Verdict: REVIEW.** 11 files read, 27 golden figures and 3 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: schedule, section, missed, cascade, irregular, branching, result, telemetry, window, hawkes, hurried, regulatory, harmonic, impedance, sqlite, ndjson, dropping, strictly, determination, fatigue, staging, current, historical, community, dispatch

## 1 file names (REVIEW 1)
- **REVIEW** `torrens_energy_balance_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_tvec_ulr_2028.pdf`: 13 of 25 stump-paragraph terms appear (schedule, telemetry, window, regulatory, harmonic, impedance); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `schedule_tvec_ulr_2028.pdf`: Where multiple estimation approaches are evaluated for any loss component, the filing must adopt the specification that reconciles consistently with all internal operational diagnostics and physical conservation properties present in the historical 2025 to 202

## 8 column names (REVIEW 3)
- **REVIEW** `bess_5min_soc_telemetry_2025_2027.csv`: columns a generator names and an organisation does not: rack_temp_c
- **REVIEW** `bess_rack_impedance_tests_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `sa_relay_protection_calibration_2027.csv`: columns a generator names and an organisation does not: pass_flag

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: code, database, document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Overall verdict:** `NO LEAK` (Pass 2 isolated `leak-reader` on `/tmp/leak-ag_task14/`; zero answer leaks, zero candidate rankings, zero announced analytical estimators; all 6 mechanical REVIEW flags ruled `harmless`).

### Questions 1 to 6
1. **A method or step announced.** None. No statistical or analytical estimation algorithm (Hawkes/branching MLE, Lomb-Scargle/spectral regression, rainflow counting, or fatigue functional form) is named in any shipped file. `schedule_tvec_ulr_2028.pdf` states only telemetry-staging rules (Section 1.2), physical estimand definitions and algebraic formulas (Sections 2.1 to 3.1), and a neutral specification-selection principle (Section 3.2).
2. **Candidates already ranked.** None. No file ranks, scores, or projects FY2028 to FY2031 ULR values or identifies a trigger year.
3. **A helper-only artifact.** None out of fiction. `torrens_energy_balance_etl.py` is authentically in-fiction as TVEC's operational SCADA conformation pipeline (`v3.8.1`, Schedule Section 1.2) and performs zero analytical estimation or answer construction.
4. **An answer leak.** None. No figure or label reveals the trigger year, estimated model parameters, component GWh losses, or annual ULR.
5. **A filed sentence read literally.** `schedule_tvec_ulr_2028.pdf` literally pins the decision rule (`ULR(y) >= 8.50%`, earliest fiscal year in FY2028 to FY2031 or `NO_REOPENER`), telemetry staging rules, `MWh_per_fault` arithmetic mean, `c_eddy = 0.0074`, annualization factors `182.5` and `18.25`, cumulative resistance from `R_0 = 3.5 mOhm`, `E_core_fixed = 18.00 GWh/yr`, denominator deduction `E_gross_sales(y) - E_cascade(y)`, and full internal floating-point precision.
6. **One thing.** None. Running `torrens_energy_balance_etl.py` conforms the five raw streams, while all three core analytical mechanisms (exogenous vs secondary cascading fault decomposition, continuous-time slew-rate estimation from irregular harmonic polls, and nonlinear cycle-fatigue estimation from 48-rack 5-minute BESS SoC and EIS archives) require genuine modeling.

### REVIEW verdicts
1. `torrens_energy_balance_etl.py`: `harmless` (in-fiction operational SCADA conformation pipeline, zero analytical estimation or answer construction).
2. `schedule_tvec_ulr_2028.pdf` (recurring domain terms): `harmless` (strictly WHAT statutory quantities and formulas, zero estimator names).
3. `schedule_tvec_ulr_2028.pdf` (Section 3.2 specification-selection criterion): `harmless` (neutral regulatory consistency standard, names no method).
4. `bess_5min_soc_telemetry_2025_2027.csv` (`rack_temp_c`): `harmless` (standard BMS thermal monitoring column).
5. `bess_rack_impedance_tests_2025_2027.csv` (`ambient_temp_c`): `harmless` (standard EIS environmental test metadata column).
6. `sa_relay_protection_calibration_2027.csv` (`pass_flag`): `harmless` (standard QA outcome column in unrelated distractor register).

## Solver's-eye read

**Overall verdict:** `NO LEAK` (Pass 2 isolated `leak-reader` on `/tmp/leak-ag_task14/`; zero answer leaks, zero candidate rankings, zero announced analytical estimators; all 6 mechanical REVIEW flags ruled `harmless`).

### Questions 1 to 6
1. **A method or step announced.** None. No statistical or analytical estimation algorithm (Hawkes/branching MLE, Lomb-Scargle/spectral regression, rainflow counting, or fatigue functional form) is named in any shipped file. `schedule_tvec_ulr_2028.pdf` states only telemetry-staging rules (Section 1.2), physical estimand definitions and algebraic formulas (Sections 2.1 to 3.1), and a neutral specification-selection principle (Section 3.2).
2. **Candidates already ranked.** None. No file ranks, scores, or projects FY2028 to FY2031 ULR values or identifies a trigger year.
3. **A helper-only artifact.** None out of fiction. `torrens_energy_balance_etl.py` is authentically in-fiction as TVEC's operational SCADA conformation pipeline (`v3.8.1`, Schedule Section 1.2) and performs zero analytical estimation or answer construction.
4. **An answer leak.** None. No figure or label reveals the trigger year, estimated model parameters, component GWh losses, or annual ULR.
5. **A filed sentence read literally.** `schedule_tvec_ulr_2028.pdf` literally pins the decision rule (`ULR(y) >= 8.50%`, earliest fiscal year in FY2028 to FY2031 or `NO_REOPENER`), telemetry staging rules, `MWh_per_fault` arithmetic mean, `c_eddy = 0.0074`, annualization factors `182.5` and `18.25`, cumulative resistance from `R_0 = 3.5 mOhm`, `E_core_fixed = 18.00 GWh/yr`, denominator deduction `E_gross_sales(y) - E_cascade(y)`, and full internal floating-point precision.
6. **One thing.** None. Running `torrens_energy_balance_etl.py` conforms the five raw streams, while all three core analytical mechanisms (exogenous vs secondary cascading fault decomposition, continuous-time slew-rate estimation from irregular harmonic polls, and nonlinear cycle-fatigue estimation from 48-rack 5-minute BESS SoC and EIS archives) require genuine modeling.

### REVIEW verdicts
1. `torrens_energy_balance_etl.py`: `harmless` (in-fiction operational SCADA conformation pipeline, zero analytical estimation or answer construction).
2. `schedule_tvec_ulr_2028.pdf` (recurring domain terms): `harmless` (strictly WHAT statutory quantities and formulas, zero estimator names).
3. `schedule_tvec_ulr_2028.pdf` (Section 3.2 specification-selection criterion): `harmless` (neutral regulatory consistency standard, names no method).
4. `bess_5min_soc_telemetry_2025_2027.csv` (`rack_temp_c`): `harmless` (standard BMS thermal monitoring column).
5. `bess_rack_impedance_tests_2025_2027.csv` (`ambient_temp_c`): `harmless` (standard EIS environmental test metadata column).
6. `sa_relay_protection_calibration_2027.csv` (`pass_flag`): `harmless` (standard QA outcome column in unrelated distractor register).
