# leak check, ag_task14

**Verdict: REVIEW.** 14 files read, 87 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, hungarian, misses, asynchronous, rolling, shortcut, covariation, smooth, submerged, effects, deconvolution, conformed, method, discrete, golden, legacy, leaves, independent, volatility, permutation, irreducible, optimal, substation, verified, bipartite

## 1 file names (REVIEW 1)
- **REVIEW** `iberred_telemetry_conformation_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 3 answer figures in the pack (REVIEW 8)
- **REVIEW** `iberia_fx_settlement_calendar_2027.csv`: golden figure 1.0737 appears: ...2027-04-27,2,FALSE,SEAL-IBERRED-MESETA-2028-03-10,1.0737 2027-04-28,2,FALSE,SEAL-IBERRED-MESETA-2028-03-10...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 29.1041 appears: ...ES_PENINSULA,2027-09-25T19:50:00Z,0,20.991712,MW,-29.1041,431.708,EXP-2027Q4-R3,98567,FINAL REE_ES_PENINSUL...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 28.6106 appears: ...ES_PENINSULA,2027-10-07T03:50:00Z,0,-5.462446,MW,-28.6106,426.944,EXP-2027Q4-R3,100199,FINAL REE_ES_PENINSU...
- **REVIEW** `ree_ace_10min_telemetry_2027.csv`: golden figure 2.3637 appears: ...ES_PENINSULA,2027-07-06T04:10:00Z,0,-1.769474,MW,-2.3637,409.086,EXP-2027Q4-R3,86809,FINAL REE_ES_PENINSUL...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 2.1 appears: ...Input Definitions (Calendar-2027 Conformed Feeds) 2.1 Merchant Opportunity Cost Rate (c_opp). Using con...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 1.1 appears: ...1. Portfolio Scope and Raw Telemetry Conformation 1.1 Portfolio Scope. This schedule governs the 2028/2...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 2.2 appears: ...LOW (< 155), MID ([155, 245)), or HIGH (>= 245). 2.2 Contingency Jump Risk Scale (sigma_jump). Using t...
- **REVIEW** `schedule_ir_bal_2028.pdf`: golden figure 3.1 appears: ...Reserve-Dial Optimization Rule and Filing Package 3.1 Objective and Lock-In. For each candidate fast-re...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_ir_bal_2028.pdf`: 6 of 25 stump-paragraph terms appear (asynchronous, covariation, conformed, discrete, legacy, substation); read whether the document names the move

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `iberred_reserve_schedule_2028.xlsx`: names 4 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `iberred_telemetry_conformation_etl.py`: names 4 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `schedule_ir_bal_2028.pdf`: names 4 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Audited `prompt.txt` and all 14 shipped files in `target/` strictly from the isolated scratch pack (`as_of = 2028-03-15`), without solving the task or computing any graded figures.

### Questions 1 to 6

1. **A method or step announced.**
   - **Certified statistical/econometric estimation methods:** `none` — no file names or announces the replacement estimators for `Sigma_WP`, `IV_ann`/`JV_ann`, or `beta_DR`.
   - **Governing scope, conformation rules, populations, windows, and baseline status (domain specification only):**
     - `schedule_ir_bal_2028.pdf` (Sec. 1.1): `"Out-of-scope reference archives present in the shared data room (neighboring Portugal REN imbalance records, Ebro Valley sister-facility benchmarks, Pyrenees hydro snowpack surveys, and Madrid municipal grid tariffs) are excluded from every certification calculation."` (Mirrored in `iberred_reserve_schedule_2028.xlsx`, `Hub_Scope_Register`.)
     - `schedule_ir_bal_2028.pdf` (Sec. 1.2): `"Raw station exports must be conformed before estimation: convert mixed power and energy flags to canonical MW, kW, kWh, and EUR/MWh; align mixed ISO-8601 and Spanish DD/MM/YYYY timestamps to UTC preserving Europe/Madrid autumn DST fold transitions; retain only the highest export batch revision and sequence per logical key; quarantine DIAGNOSTIC_TEST, SIM_LOOPBACK, RETRACTED, RETIRED, BENCH_CALIB, and SUPERSEDED_VOID packets; and prune SUBSTATION_SUMMARY / PORTFOLIO_ROLLUP headers to active DER_UNIT_LEAF units. Production staging script iberred_telemetry_conformation_etl.py (v2.4.0, seal SEAL-IBERRED-MESETA-2028-03-10) implements these conformation rules; its legacy v2.4 staging views are baseline exports only."`
     - `iberred_telemetry_conformation_etl.py` implements three existing v2.4 baseline staging modules — `LegacyAsyncResampler` (30-second ASOF forward-fill grid), `LegacyAceStaticTagger` (global static `2.4 * MAD` alarm threshold), and `LegacyGreedyBlockLinker` (row-order greedy nearest-neighbor Euclidean matching within each substation block) — which Sec. 1.2 explicitly designates as `"baseline exports only"`. While this identifies what the existing v2.4 pipeline does (consistent with upgrading v2.4), it never names or hints at the certified replacement estimators.

2. **Candidates already ranked.**
   - `none`. `iberred_reserve_schedule_2028.xlsx` (`FCR_Block_Schedule` and `VPP_and_Opp_Tiers`) and `schedule_ir_bal_2028.pdf` enumerate only the contractual block menu (`FCR_20MW`–`FCR_80MW`, ascending MW tie-break priority `1..7`), VPP tranches (`VPP_10MW`–`VPP_50MW`), and opportunity bands (`LOW`/`MID`/`HIGH`) with no costs, scores, or decision rankings. `iberred_telemetry_conformation_etl.py` never evaluates `C(R)` or compares candidates.

3. **A helper-only artifact.**
   - `none`. Every shipped file serves an authentic organizational role: the five calendar-2027 operational feeds, the SQLite historian (`substation_asset_historian_2027.sqlite`), the Iberian FX/DST settlement calendar (`iberia_fx_settlement_calendar_2027.csv`), IberRed's signed balancing schedule PDF (`schedule_ir_bal_2028.pdf`) and companion contractual parameter workbook (`iberred_reserve_schedule_2028.xlsx` with `Contract_Parameters`, `FCR_Block_Schedule`, `VPP_and_Opp_Tiers`, and `Hub_Scope_Register`), IberRed's existing v2.4 conformation script (`iberred_telemetry_conformation_etl.py`), and the four excluded out-of-scope reference archives.

4. **An answer leak.**
   - `none`. No certified structural estimate (`Sigma_WP`, `beta_imb`, `c_opp`, `IV_ann`, `JV_ann`, `IV_hr`, `JV_hr`, `sigma_jump`, `beta_DR`, `R_vpp`), optimal block (`FCR_20MW`–`FCR_80MW`), continuous minimizer `R*`, annual cost `C(R)`, or runner-up margin appears in any shipped file.

5. **A filed sentence read literally.**
   - **Scope exclusion (`schedule_ir_bal_2028.pdf`, Sec. 1.1):** `"Out-of-scope reference archives present in the shared data room (neighboring Portugal REN imbalance records, Ebro Valley sister-facility benchmarks, Pyrenees hydro snowpack surveys, and Madrid municipal grid tariffs) are excluded from every certification calculation."` -> Literally limits all certification calculations to the five Meseta Norte 2027 feeds and historian/calendar reference tables.
   - **Conformation precedence (`schedule_ir_bal_2028.pdf`, Sec. 1.2):** `"convert mixed power and energy flags to canonical MW, kW, kWh, and EUR/MWh; align mixed ISO-8601 and Spanish DD/MM/YYYY timestamps to UTC preserving Europe/Madrid autumn DST fold transitions; retain only the highest export batch revision and sequence per logical key; quarantine DIAGNOSTIC_TEST, SIM_LOOPBACK, RETRACTED, RETIRED, BENCH_CALIB, and SUPERSEDED_VOID packets; and prune SUBSTATION_SUMMARY / PORTFOLIO_ROLLUP headers to active DER_UNIT_LEAF units."` -> Literally pins the exact conformed population across all five feeds.
   - **Merchant opportunity cost rate (`schedule_ir_bal_2028.pdf`, Sec. 2.1):** `"Using conformed asynchronous wind-SCADA output W(t) (MW) and MIBEL imbalance price P(t) (EUR/MWh) across the 36 active 12-hour high-wind sessions (432.0 operating hours), define Sigma_WP (MW * EUR/MWh per operating hour) as the true continuous-time instantaneous quadratic covariation rate between wind output and imbalance price, and beta_imb = (-Sigma_WP) / Sigma_WW as the instantaneous wind-imbalance hedge ratio. The annualized opportunity shadow rate is c_opp = 1.65 * (-Sigma_WP) (EUR k/MW-yr), classified with inclusive lower bounds as LOW (< 155), MID ([155, 245)), or HIGH (>= 245)."` -> Literally pins the 432.0-hour population, estimands `Sigma_WP` and `Sigma_WW`, exact formulas for `beta_imb` and `c_opp`, and exact half-open regime intervals.
   - **Contingency jump risk scale (`schedule_ir_bal_2028.pdf`, Sec. 2.2):** `"Using the conformed continuous 52,560-interval calendar-2027 10-minute REE Area Control Error series (8,760 hours), decompose total realized squared ACE variation into continuous wind-ramp diffusion variance (IV_ann, MW^2/yr) and discrete contingency-trip jump variance (JV_ann, MW^2/yr), reporting hourly rates JV_hr = JV_ann / 8,760 and IV_hr = IV_ann / 8,760. The actuarial contingency risk scale is sigma_jump = sqrt(JV_ann / 17,800) (MW)."` -> Literally pins the 52,560-tick / 8,760-hour ACE population, hourly division by `8,760`, and exact actuarial scaling `sigma_jump = sqrt(JV_ann / 17,800)`.
   - **Distributed VPP accreditation (`schedule_ir_bal_2028.pdf`, Sec. 2.3):** `"Across the 480 anonymized Meseta Norte substations (2,400 active premises; customer UUIDs are stripped between DSO and OEM exports under GDPR rules), define beta_DR (kW/kWh) as the true within-substation marginal peak-shaving response per kWh of installed premise battery capacity, holding substation-specific baseline differences constant. Fleet firm accreditation across the 105.0 MWh installed VPP portfolio is R_vpp = 105.0 * beta_DR (MW), mapped to discrete 10 MW inclusive lower-bound tiers: VPP_10MW [5, 15), VPP_20MW [15, 25), VPP_30MW [25, 35), VPP_40MW [35, 45), VPP_50MW [45, +inf)."` -> Literally pins the 480-substation / 2,400-active-premise population, within-substation slope estimand `beta_DR`, exact scaling `105.0 * beta_DR`, and inclusive-lower-bound 10 MW tiers.
   - **Reserve-dial lock-in rule (`schedule_ir_bal_2028.pdf`, Sec. 3.1):** `"For each candidate fast-reserve block R in {20, 30, 40, 50, 60, 70, 80} MW (FCR_20MW through FCR_80MW), required grid-scale BESS lock-up is R_bess(R) = max(0, R - R_vpp). Expected annual net reserve cost (EUR million/yr) is: C(R) = [ c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 4.00 * 400 * sigma_jump * exp(-R / sigma_jump) ] / 1,000. Lock the discrete 10 MW block minimizing C(R) (lower MW block breaks exact ties), report the continuous minimizer R* and runner-up margin"` -> Literally pins the seven discrete candidates, cost function in EUR M/yr, lower-MW tie-break rule, and continuous minimizer/margin definitions.

6. **One thing.**
   - **Does one thing make the task routine?** `none` for the analytical core. Running `iberred_telemetry_conformation_etl.py` streamlines raw feed conformation (by design, as the existing v2.4 ETL to be upgraded), and reading Sec. 1.2 + the three `Legacy*` staging modules shows which naive baseline views are uncertified, but nothing in the pack settles or makes routine any of the three statistical estimation problems.
   - **Part-by-part breakdown:**
     - *Raw feed conformation & scope filtering:* **Following a stated procedure / existing ETL code** (`schedule_ir_bal_2028.pdf` Secs. 1.1–1.2 and `iberred_telemetry_conformation_etl.py`).
     - *Merchant opportunity cost (`Sigma_WP`, `beta_imb`, `c_opp`, band):* **Genuine analysis** (asynchronous continuous-time quadratic covariation estimation across 36 sessions without forward-fill attenuation), followed by filed formula/band lookup.
     - *Contingency jump risk (`IV_ann`, `JV_ann`, `IV_hr`, `JV_hr`, `sigma_jump`):* **Genuine analysis** (continuous diffusion vs. discrete jump variance separation across 52,560 10-minute ACE intervals under time-varying volatility), followed by filed divisor scaling.
     - *Distributed VPP accreditation (`beta_DR`, `R_vpp`, VPP tier):* **Genuine analysis** (unbiased within-substation marginal response estimation across 480 anonymized substation blocks with stripped customer UUIDs), followed by filed fleet scaling and tier lookup.
     - *Reserve-dial lock-in & deliverables (`C(R)`, locked block, `R*`, runner-up margin, CSV/XLSX/upgraded Python ETL):* **Applying a stated closed-form optimization** to the three analytical outputs plus engineering delivery.

### Realism and dates

- **Chronology vs. `as_of = 2028-03-15`:** Clean. All operational feeds span calendar-2027 (non-leap year; EU DST transitions `2027-03-28` and `2027-10-31` are true last Sundays, and `ree_ace_10min_telemetry_2027.csv` preserves both `dst_fold=0` and `dst_fold=1` on `2027-10-31`). Downstream stamps are ordered strictly prior to `2028-03-15`: `vpp_oem_battery_registry_2027.json` `exported_utc = 2028-02-18T11:15:00Z`; `substation_asset_historian_2027.sqlite` `etl_watermark_audit` active seal `SEAL-IBERRED-MESETA-2028-03-10` at `2028-03-10T14:22:00Z` (preceded by two superseded 2027/early-2028 seals); `schedule_ir_bal_2028.pdf` `Issued: 2028-03-11 | Effective: 2028-03-15` aligned with `iberred_reserve_schedule_2028.xlsx` (`Effective: 2028-03-15`); `madrid_municipal_grid_tariff_2028.xlsx` FY2028 reference effective `2028-01-01`.
- **Realism checks & phrasing cleanup:** All previously flagged tells (`target.zip`, `Layer-1`, `Pure descriptive diagnostics only.`) are verified removed from `schedule_ir_bal_2028.pdf` and `iberred_telemetry_conformation_etl.py`, and `iberred_reserve_schedule_2028.xlsx` cleanly uses four domain-authentic sheets (`Contract_Parameters`, `FCR_Block_Schedule`, `VPP_and_Opp_Tiers`, `Hub_Scope_Register`) with no benchmark terminology. Verified: strictly positive DSO (2,599 rows) and OEM (3,089 records) premise attributes with zero negatives; 840 REE diagnostic/retracted/loopback packets evenly interleaved across lines `5..55,368` with nonzero `freq_dev_mhz` residuals (`840/840`); full 365-day / 1,460-row Portugal REN archive (`2027-01-01T00:00:00Z` to `2027-12-31T18:00:00Z`); non-cyclic SQLite metadata across `substations` (480), `session_calendar` (36), and `field_patrol_notes` (144); and exact VPP tier range parity (`[5, 15)` through `[45, +inf)`) between PDF and workbook.

### REVIEW verdicts

- **R1 (`file names`, `iberred_telemetry_conformation_etl.py`):** `harmless` — legitimate in-fiction v2.4.0 production conformation ETL owned by IberRed telemetry engineering (`Maintainer: Magdalena Jover`), referenced in `schedule_ir_bal_2028.pdf` Sec. 1.2 and `iberred_reserve_schedule_2028.xlsx` (`Hub_Scope_Register`) as the baseline script to upgrade. Performs raw feed conformation, structural QA (`V01`–`V06`), and non-certified legacy v2.4 baseline staging only; contains no certified estimators, no `C(R)` calculation, and no answer construction.
- **R2 (`answer figures in the pack`, `iberia_fx_settlement_calendar_2027.csv`: `1.0737` on `2027-04-27`):** `harmless` — routine daily EUR/USD reference rate (`1.0737`, line 118) inside a 365-day settlement calendar for an all-EUR Spain hub (`eur_usd_ref` is unused in every calculation); coincidental numeric collision.
- **R3 (`answer figures in the pack`, `ree_ace_10min_telemetry_2027.csv`: `29.1041` — `freq_dev_mhz = -29.1041` on `2027-09-25T19:50:00Z`):** `harmless` — ordinary single-interval grid frequency deviation reading (`-29.1041` mHz, line 40782) out of 52,560 10-minute REE telemetry intervals; `freq_dev_mhz` is unused in `sigma_jump` and `C(R)`.
- **R4 (`answer figures in the pack`, `ree_ace_10min_telemetry_2027.csv`: `28.6106` — `freq_dev_mhz = -28.6106` on `2027-10-07T03:50:00Z`):** `harmless` — ordinary single-interval grid frequency deviation reading (`-28.6106` mHz, line 42472) out of 52,560 10-minute REE telemetry intervals; coincidental numeric collision in an unused column.
- **R5 (`answer figures in the pack`, `ree_ace_10min_telemetry_2027.csv`: `2.3637` — `freq_dev_mhz = -2.3637` on `2027-07-06T04:10:00Z`):** `harmless` — ordinary single-interval grid frequency deviation reading (`-2.3637` mHz, line 28191) out of 52,560 10-minute REE telemetry intervals; coincidental numeric collision in an unused column.
- **R6 (`answer figures in the pack`, `schedule_ir_bal_2028.pdf`: section number `2.1`):** `harmless` — structural document section number (`2.1 Merchant Opportunity Cost Rate (c_opp)`) in IberRed's governing balancing schedule; carries no answer content.
- **R7 (`answer figures in the pack`, `schedule_ir_bal_2028.pdf`: section number `1.1`):** `harmless` — structural document section number (`1.1 Portfolio Scope`) in IberRed's governing balancing schedule; carries no answer content.
- **R8 (`answer figures in the pack`, `schedule_ir_bal_2028.pdf`: section number `2.2`):** `harmless` — structural document section number (`2.2 Contingency Jump Risk Scale (sigma_jump)`) in IberRed's governing balancing schedule; carries no answer content.
- **R9 (`answer figures in the pack`, `schedule_ir_bal_2028.pdf`: section number `3.1`):** `harmless` — structural document section number (`3.1 Objective and Lock-In`) in IberRed's governing balancing schedule; carries no answer content.
- **R10 (`design-note vocabulary`, `schedule_ir_bal_2028.pdf`: `asynchronous`, `covariation`, `conformed`, `discrete`, `legacy`, `substation`):** `harmless` — standard power-systems, SCADA telemetry, and contractual estimand terminology required to specify feed structure (`asynchronous` SCADA/market ticks, `conformed` feeds, `substation` grouping), mathematical estimands (`covariation`, `discrete` jumps/10 MW blocks), and the uncertified v2.4 staging baseline (`legacy`). None name or hint at a statistical estimation method.
- **R11 (`ranking artifacts`, `iberred_reserve_schedule_2028.xlsx`):** `harmless` — contractual schedule workbook defining the eligible FCR blocks (`FCR_20MW`–`FCR_80MW`, with capacity MW and ascending MW tie-break priority `1..7`), VPP accreditation tranches (`VPP_10MW`–`VPP_50MW`), and opportunity bands (`LOW`/`MID`/`HIGH`); contains zero cost calculations, scores, or rankings on the decision question.
- **R12 (`ranking artifacts`, `iberred_telemetry_conformation_etl.py`):** `harmless` — raw telemetry conformation and QA script that never references, scores, or ranks `FCR_20MW`–`FCR_80MW`, `VPP_10MW`–`VPP_50MW`, or `LOW`/`MID`/`HIGH` and never evaluates `C(R)`; any token proximity to numbers is coincidental code/schema content with zero ranking on the decision question.
- **R13 (`ranking artifacts`, `schedule_ir_bal_2028.pdf`):** `harmless` — governing balancing schedule enumerating the contractual candidate blocks (`FCR_20MW`–`FCR_80MW`), VPP tier intervals (`[5, 15)`..`[45, +inf)`), and opportunity band thresholds (`155`, `245`) as definitional inputs; contains no scoring or ranking on the decision question.

Solver's-eye verdict: CLEAN
