# leak check, ag_task14

**Verdict: REVIEW.** 14 files read, 91 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: bipower, missed, coupled, smooth, continuous-time, discrete, deconvolution, short-side, shortcut, diffusion, minute, generator, submerged, stochastic, feeder, embedding, two-sided, golden, misses, reflex, method, curtailment, thermal, lyapunov, maddala-nelson

## 1 file names (REVIEW 1)
- **REVIEW** `iberred_telemetry_conformation_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 3 answer figures in the pack (REVIEW 10)
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 10.6064 appears: ...ES_PENINSULA,2027-04-20T02:30:00Z,0,-17.503207,MW,10.6064,145.058,EXP-2027Q2-R2,85711,FINAL REE_ES_PENINSUL...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 1.2124 appears: ...PENINSULA,06/05/2027 18:30:00 CEST,0,9.452891,MW,-1.2124,121.804,EXP-2027Q2-R2,88099,FINAL REE_ES_PENINSUL...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 2.2830 appears: ...ENINSULA,04/06/2027 04:20:00 CEST,0,10.574124,MW,-2.2830,169.528,EXP-2027Q2-R2,92190,FINAL REE_ES_PENINSUL...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 0.9105 appears: ...ES_PENINSULA,2027-11-05T02:50:00Z,0,17.961059,MW,-0.9105,172.304,EXP-2027Q4-R2,114369,FINAL REE_ES_PENINSU...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 3.3364 appears: ...E_ES_PENINSULA,2027-08-31T08:30:00Z,0,3187.042,KW,3.3364,181.425,EXP-2027Q3-R2,104899,FINAL REE_ES_PENINSU...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 2.2 appears: ...LOW (< 155), MID ([155, 245)), or HIGH (>= 245). 2.2 Contingency Jump Risk Scale (sigma_jump). Using t...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 1.1 appears: ...1. Portfolio Scope and Raw Telemetry Conformation 1.1 Portfolio Scope. This schedule governs the 2028/2...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 2.1 appears: ...Input Definitions (Calendar-2027 Conformed Feeds) 2.1 Merchant Opportunity Cost Rate (c_opp). Using the...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 3.1 appears: ...Reserve-Dial Optimization Rule and Filing Package 3.1 Objective and Lock-In. For each candidate fast-re...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 2.3 appears: ...scale is sigma_jump = sqrt(JV_ann / 20,500) (MW). 2.3 Distributed VPP Firm Accreditation (R_vpp). Acros...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_ir_bal_2028.pdf`: 7 of 25 stump-paragraph terms appear (continuous-time, discrete, diffusion, minute, feeder, curtailment); read whether the document names the move

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `iberred_reserve_schedule_2028.xlsx`: names 4 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `iberred_telemetry_conformation_etl.py`: names 4 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `schedule_ir_bal_2028.pdf`: names 4 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `dso_substation_dr_events_2027.csv`: columns a generator names and an organisation does not: transformer_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.**
   - **Analytical/statistical estimation methods announced:** **none.** Neither `schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`, nor `iberred_telemetry_conformation_etl.py` names or prescribes how to estimate the continuous-time covariation rate (`Sigma_WP`), how to decompose ACE squared variation into continuous diffusion (`IV_ann`) vs. discrete jumps (`JV_ann`), or how to recover pre-curtailment structural marginal VPP capability (`beta_DR`).
   - **Contractual scope, conformation rules, windows, and objective formulas stated (governing specification, not estimation moves):**
     - `schedule_ir_bal_2028.pdf` Sec. 1.1: *"Out-of-scope reference archives present in the shared data room (neighboring Portugal REN imbalance records, Ebro Valley sister-facility benchmarks, Pyrenees hydro snowpack surveys, and Madrid municipal grid tariffs) are excluded from every certification calculation."*
     - `schedule_ir_bal_2028.pdf` Sec. 1.2: *"Raw station exports must be conformed before estimation: convert mixed power, energy, and price flags to canonical MW, kW, kWh, and EUR/MWh; align mixed ISO-8601 and Spanish DD/MM/YYYY timestamps to UTC preserving Europe/Madrid autumn DST fold transitions; retain only the highest export batch revision and sequence per logical key; quarantine DIAGNOSTIC_TEST, SIM_LOOPBACK, RETRACTED, RETIRED, BENCH_CALIB, and SUPERSEDED_VOID packets; and prune SUBSTATION_SUMMARY / PORTFOLIO_ROLLUP headers to active DER_UNIT_LEAF units. Production staging script iberred_telemetry_conformation_etl.py (v2.4.0, seal SEAL-IBERRED-MESETA-2028-03-10) implements these conformation rules; its legacy v2.4 staging views are baseline exports only."*
     - `schedule_ir_bal_2028.pdf` Sec. 2.1–2.3 and 3.1 specify the exact calendar-2027 populations/windows (35,040 15-min intervals / 8,760 h; 52,560 10-min intervals / 8,760 h; 4,800 DSO activations joined to 480 active DER units across 48 substations) and the commercial conversion/objective formulas (`c_opp`, `sigma_jump`, `R_vpp`, `C(R)`), mirrored in `iberred_reserve_schedule_2028.xlsx`.
   - **Boundary note (non-leak):** `iberred_telemetry_conformation_etl.py` contains three explicitly labeled baseline modules (`LegacyDiff15WindPriceStager` — *"first-difference covariation scaled by 1/0.25 hr"*, `LegacyAceStaticTagger` — *"global static 3.0 * SD alarm threshold"*, `LegacyVppOlsJoiner` — *"pooled univariate OLS slope peak_shave_kw ~ battery_kwh"*). Together with Sec. 1.2's *"its legacy v2.4 staging views are baseline exports only"*, this prevents a solver from mistaking the v2.4 baseline numbers for certified outputs, without disclosing what replacement statistical estimators to use.

2. **Candidates already ranked.**
   - **none.** Both `schedule_ir_bal_2028.pdf` (Sec. 2.1, 2.3, 3.1, parameter table) and `iberred_reserve_schedule_2028.xlsx` (`FCR_Block_Schedule`, `VPP_and_Opp_Tiers`) list the discrete candidate reserve blocks (`FCR_20MW`–`FCR_80MW` with contractual MW and lower-MW tie-break priority `1`–`7`), VPP tranches (`VPP_10MW`–`VPP_50MW`), and opportunity bands (`LOW`, `MID`, `HIGH`) strictly as contractual menus and threshold definitions, with zero evaluated costs, realized estimates, scores, or rankings. `iberred_telemetry_conformation_etl.py` does not reference any FCR blocks, VPP tiers, or opportunity bands at all.

3. **A helper-only artifact.**
   - **none.** Every shipped file has an in-fiction organisational purpose: `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx` are IberRed's governing commercial balancing schedule and parameter register; `iberred_telemetry_conformation_etl.py` is the existing v2.4.0 production conformation ETL pipeline that `prompt.txt` explicitly instructs telemetry engineering to upgrade; `substation_asset_historian_2027.sqlite` and `iberia_fx_settlement_calendar_2027.csv` are asset-master/watermark and calendar reference stores; the five `*_2027.*` Meseta Norte feeds are raw operational archives; and the four out-of-scope files (`portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`) are realistic shared regional data-room archives explicitly scoped out by Sec. 1.1.

4. **An answer leak.**
   - **none.** No file contains any certified structural estimate (`Sigma_WP`, `beta_imb`, `c_opp`, `IV_ann`, `JV_ann`, `sigma_jump`, `beta_DR`, `R_vpp`), any candidate block cost `C(R)`, continuous minimizer `R*`, runner-up margin, or recommended FCR block / VPP tier / opportunity band.

5. **A filed sentence read literally.**
   - **Scope & exclusions (`schedule_ir_bal_2028.pdf`, Sec. 1.1):** Restricts all estimation strictly to `ES_MESETA_NORTE` / `ES_MIBEL` / `REE_ES_PENINSULA` in EUR and excludes the four reference files (`portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`).
   - **Conformation & baseline boundary (`schedule_ir_bal_2028.pdf`, Sec. 1.2):** Fixes the conformed calendar-2027 datasets (under active seal `SEAL-IBERRED-MESETA-2028-03-10`) and establishes that the v2.4 legacy staging tables are non-certified baseline exports only.
   - **Opportunity cost estimand & bands (`schedule_ir_bal_2028.pdf`, Sec. 2.1):** Fixes population to the 35,040 conformed calendar-2027 15-min intervals (`8,760 h`, `dt = 0.25 h`), targets the true instantaneous continuous-time covariation rate `Sigma_WP` and hedge ratio `beta_imb = (-Sigma_WP) / Sigma_WW`, fixes `c_opp = 1.65 * (-Sigma_WP)` (EUR k/MW-yr), and fixes inclusive-lower-bound bands `LOW (< 155)`, `MID ([155, 245))`, `HIGH (>= 245)`.
   - **Contingency jump scale (`schedule_ir_bal_2028.pdf`, Sec. 2.2):** Fixes population to the 52,560 conformed calendar-2027 10-min ACE intervals (`8,760 h`), defines the variance split `IV_ann` vs. `JV_ann` and hourly rates divided by `8,760`, and fixes `sigma_jump = sqrt(JV_ann / 20,500)` MW.
   - **VPP firm accreditation & tiers (`schedule_ir_bal_2028.pdf`, Sec. 2.3):** Fixes sample to the 4,800 conformed activations joined to the 480 active DER units by `unit_id` across 48 substations, targets the structural pre-curtailment marginal capability `beta_DR` (kW/kWh), fixes fleet scaling `R_vpp = 105.0 * beta_DR` MW (`105.0 MWh` portfolio constant), and fixes discrete inclusive-lower-bound VPP tiers (`[0, 15)`, `[15, 25)`, `[25, 35)`, `[35, 45)`, `[45, +inf)`).
   - **Reserve-dial cost objective & lock-in (`schedule_ir_bal_2028.pdf`, Sec. 3.1):** Fixes the 7 candidate blocks `{20, 30, 40, 50, 60, 70, 80}` MW, exact `R_bess(R) = max(0, R - R_vpp)`, exact `C(R)` in EUR million/yr (`kappa = 6.20`, `P_pen = 4.00`, `N_yr = 400`), lower-MW exact tie-break, required continuous minimizer `R*` and runner-up margin, and the three deliverable types. All constants match `iberred_reserve_schedule_2028.xlsx` identically.

6. **One thing.**
   - **Is there one thing that makes most of what the prompt asks routine?** **No** for the core analytical decision; **yes only for raw-feed conformation**, which `iberred_telemetry_conformation_etl.py` already automates cleanly once verified against `SEAL-IBERRED-MESETA-2028-03-10`, leaving all three structural statistical estimation problems completely unresolved.
   - **Part-by-part breakdown:**
     - *Raw feed conformation & scope filtering:* Following stated Sec. 1.1–1.2 rules and auditing/extending `iberred_telemetry_conformation_etl.py`.
     - *Opportunity cost rate (`Sigma_WP`, `beta_imb`, `c_opp`, band):* Genuine continuous-time statistical/econometric analysis from discrete 15-minute wind-SCADA and MIBEL price trajectories.
     - *Contingency jump risk scale (`IV_ann`, `JV_ann`, `sigma_jump`):* Genuine high-frequency jump-diffusion analysis separating continuous wind-ramp diffusion variance from discrete contingency-trip jump variance in 52,560 10-minute ACE intervals.
     - *Distributed VPP accreditation (`beta_DR`, `R_vpp`, VPP tier):* Genuine empirical diagnostics and structural econometric analysis recovering pre-curtailment marginal capability with no curtailment indicator or explicit cap column.
     - *Fast-reserve block lock-in & deliverables (`C(R)`, `R*`, runner-up margin, CSV/XLSX/PY):* Evaluating the filed Sec. 3.1 objective over the three analytically estimated inputs and delivering CSV, linked Excel workbook, and upgraded Python pipeline.

### Realism and dates

- **Chronology vs. `as_of = 2028-03-15`:** Completely clean and internally consistent across all 14 files (calendar-2027 telemetry, true EU 2027 DST transitions `2027-03-28` and `2027-10-31`, `exported_utc = 2028-02-18`, watermark seals ending `2028-03-10`, `Issued: 2028-03-11`, `Effective: 2028-03-15`).
- **Benchmark tells / template leftovers:** **none.** Zero occurrences of `target.zip`, `Layer-1`, `golden`, `stump`, `rubric`, `benchmark`, `task14`, `DESIGN_NOTE`, or `submission.md`.
- **Column names, units, and physical plausibility:** Authentic Iberian power-grid domain conventions throughout; `transformer_temp_c` (`35.2`–`67.5 °C`, typed `"degC"`) is realistic distribution-transformer top-oil temperature telemetry, not a generator variable.

### REVIEW verdicts

- **1 file names — `iberred_telemetry_conformation_etl.py`:** `harmless` — In-fiction v2.4.0 production conformation ETL explicitly referenced by `schedule_ir_bal_2028.pdf` Sec. 1.2 and required as the upgrade baseline by `prompt.txt`; implements only raw-feed cleaning, QA diagnostics, and three explicitly non-certified legacy baseline summaries.
- **3 answer figures — `ree_ace_10min_telemetry_2027.csv` (`10.6064`, `1.2124`, `2.2830`, `0.9105`, `3.3364`):** `harmless` — Coincidental `freq_dev_mhz` telemetry readings among 55,387 raw 10-minute rows; `freq_dev_mhz` is unused in `sigma_jump` and `C(R)`.
- **3 answer figures — `schedule_ir_bal_2028.pdf` (`1.1`, `2.1`, `2.2`, `2.3`, `3.1`):** `harmless` — Standard document section numbers in IberRed's governing balancing schedule.
- **4 design-note vocabulary — `schedule_ir_bal_2028.pdf` (7 of 25 terms: `continuous-time`, `discrete`, `diffusion`, `minute`, `feeder`, `curtailment`, `thermal`):** `harmless` — Standard power-system and estimand-definition terms specifying sampling cadence, target estimands, and discrete contractual tiers; zero analytical estimation moves appear.
- **6 ranking artifacts — `iberred_reserve_schedule_2028.xlsx`, `iberred_telemetry_conformation_etl.py`, `schedule_ir_bal_2028.pdf`:** `harmless` — Contractual schedules enumerate candidate menus/thresholds only without scoring or ranking; the ETL never references candidate blocks or `C(R)`.
- **8 column names — `dso_substation_dr_events_2027.csv` (`transformer_temp_c`):** `harmless` — Authentic substation SCADA field measuring distribution transformer temperature in degrees Celsius (`35.2`–`67.5 °C`), false-flagged mechanically on the substring `temp`.

Solver's-eye verdict: CLEAN
