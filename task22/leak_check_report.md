# leak check, task22

**Verdict: REVIEW.** 12 files read, 29 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: ordered, mandate, mundlak, adequacy, missed, pooled, unconditional, standard, county, interval, neyman-scott, misses, dynamic, probit, baseline, comfac, result, estimators, shortcut, nickell, additive, interactive, short-panel, factor, reflex

## 1 file names (REVIEW 1)
- **REVIEW** `gridpulse_migration_release_note.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 8)
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0222 appears: ...T-Panevezys WX-251026 BTO.KNS.MV3668 Kaunas 2023 -0.0222 22.8 13.7 LHMT-Panevezys WX-230551 BTO.SIA.MV7317...
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0202 appears: ...HMT-Lazdijai WX-798219 BTO.ALY.MV3834 Alytus 2022 0.0202 19.5 8.2 LHMT-Klaipeda WX-743826 LT-MRJ-10K-1188...
- **REVIEW** `der_inverter_reverse_flow_2022_2025.jsonl`: golden figure 0.0222 appears: ..."settlement_status":"SETTLED","der_export_index":-0.0222,"active_inverters":23,"posted_utc":"2022-09-03T14...
- **REVIEW** `grid_110kv_bay_contingencies_2023_2025.csv`: golden figure 0.0222 appears: ...2025-01-18T15:15:00Z,LT-110B-PNV-54529,99.894,MW,-0.0222,0,NONE,GridPulse v4,2026-02-23 BCT-935248,2023,20...
- **REVIEW** `grid_110kv_bay_contingencies_2023_2025.csv`: golden figure 0.0202 appears: ...4,2024-02-13T14:15:00Z,BTO.BAY.MRJ42466,82.663,MW,0.0202,0,NONE,GridPulse v4,2026-02-16 BCT-114848,2025,20...
- **REVIEW** `gridpulse_migration_release_note.txt`: candidate 'Baltijos Tinklo Operavimas AB' sits beside decision vocabulary: ...rev_seq record per substation and calendar month. Signed, Ignas Kairys OT Systems Lead, Baltijos Tinklo Operavimas AB...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0222 appears: ...-S-4095,2022-01,W4,2022-01-22,2022-01-31,9106,kWh,0.0222,DMS-Legacy,2026-02-23 TLM-136545,LT-SUB-SIA-411,2...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0202 appears: ...LP.731,2023-07,W3,2023-07-15,2023-07-21,9.86,MWh,-0.0202,GridPulse v4,2026-02-11 TLM-954767,LT-SUB-SIA-411...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: 6 of 25 stump-paragraph terms appear (mandate, adequacy, standard, interval, baseline, factor); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: Each component estimate must reconcile empirically against the closed 2021-2025 operational archives, and estimation uncertainty across the three disjoint grid layers propagates independently into the two-sided 95 percent confidence interval [LCB_95, UCB_95].

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

_Isolated `leak-reader` run on fresh scratch copy of `prompt.txt` (`b471648bc94a8587e011cc7b40ad193e`) and all 12 files in `target/` unzipped from `target.zip` (`04ee898583e0b968d17738c387feb204`), 2026-12-14._

**Overall verdict: CLEAN**

No file reveals an answer, ranks or scores the verdicts, exists solely as an analyst helper, or names any statistical estimator, regression model, bias correction, or inference procedure. All 12 mechanical REVIEW lines from `leak.py` are `harmless`. One wording caution is noted under Question 1 and Realism regarding the `T_2028` paragraph in `bto_2028_adequacy_standard.pdf`, which states the physical confounding rationale ("unobserved bay-specific insulation and dual-pilot relay hardening") and "within-bay" comparison to pin the causal estimand without naming any nonlinear fixed-effects ordinal estimator.

### Questions 1 to 6

1. **A method or step announced.** No file names a statistical estimator, link function, dynamic panel correction, factor model, or within-layer standard-error method. Shipped documents specify only populations, windows, groupings, OT data-conformation steps, aggregation grain, and causal estimands (`bto_2028_adequacy_standard.pdf` Sections 1 to 3; `prompt.txt`; `gridpulse_migration_release_note.txt` Sections 1, 3, and 4).
2. **Candidates already ranked.** none. Neither `bto_2028_adequacy_standard.pdf`, `bto_2028_adequacy_plan.xlsx`, nor any archive scores or ranks the statutory verdicts or asset classes on the prompt's question.
3. **A helper-only artifact.** none. Every shipped file serves an authentic organizational role (`bto_2028_adequacy_standard.pdf`, `bto_2028_adequacy_plan.xlsx`, `gridpulse_migration_release_note.txt`, `bto_asset_registry.sqlite`, six operational/telemetry/weather/protection archives, and two unlabelled out-of-scope bulk-energy distractors).
4. **An answer leak.** none. No estimated parameter, standard error, component total, projected `E_2028`, confidence bound, or statutory call appears anywhere in the bundle.
5. **A filed sentence read literally.** Seven statutory/OT provisions fix scope exclusions (`nordbalt` JSON and `vilnius_kaunas_chp` XLSX excluded), multiplicative compound formula (`E_2028 = T_2028 * m_DER * F_carry`, `z = 1.96`, `[1,450.0, 2,250.0]` decision rule), `F_carry` fixed denominator `6,000.0 MWh/yr`, `m_DER` balanced substation-month rollup with fixed `Y0 = 2.00` and `0.55 / 0.45` weights, `T_2028` bay-level pre-addition baseline `P_0(S >= 1, 2, 3)` evaluated directly without re-averaging across heterogeneous historical bays at tier energies `0.0, 0.5, 2.5, 12.0 MWh/event`, cross-layer uncertainty independence, and latest `max(rev_seq)` DER revision precedence.
6. **One thing.** none. No single file, sentence, column, or built-in pattern makes the task routine: each of the three layers turns on genuine panel econometric analysis (`F_carry` short-panel dynamic persistence; `m_DER` isolating local own-substation response from shared cross-substation swings; `T_2028` short-`T` fixed-effects ordinal severity estimation).

### Realism and dates

All dates sit cleanly on or before the `2026-06-15` archive cutoff (closed archives through `2025-12-31`; DER JSONL restatements through `2026-01-18`; CSV pull stamps `2026-02-10` to `2026-02-25`; NordBalt `2026-03-06`; Directive issued `18 May 2026`, effective `1 June 2026`, cutoff `15 June 2026`; plan `2026-06-04`; OT bulletin `19 June 2023`; EET `+02:00` winter 2023 timestamps align cleanly with UTC 2024-2025 timestamps). Minor non-leaking realism tells noted (station-county pairing in weather TSV, bay-to-bus density, defensive statutory parentheticals in Directive Sec 2, masculine surname endings on distractor compilers); none leaks any estimator, figure, or verdict.

### REVIEW verdicts

1. **Sweep 1 - `gridpulse_migration_release_note.txt`:** `harmless`. Legitimate June 2023 OT Systems Architecture Bulletin (`CHG-2023-0701-GP4`) documenting DMS-Legacy to GridPulse v4 cutover rules.
2. **Sweep 3 - `county_winter_weather_2021_2025.tsv` (`0.0202`, `-0.0222`):** `harmless`. Coincidental 4-decimal continuous covariate draws across 12,000 winter weather rows.
3. **Sweep 3 - `der_inverter_reverse_flow_2022_2025.jsonl` (`-0.0222`):** `harmless`. Coincidental 4-decimal value across 9,859 continuous inverter export telemetry records.
4. **Sweep 3 - `grid_110kv_bay_contingencies_2023_2025.csv` (`0.0202`, `-0.0222`):** `harmless`. Coincidental 4-decimal continuous covariate draws across 24,000 winter bay records.
5. **Sweep 3 - `substation_weekly_der_outages_2022_2025.csv` (`-0.0202`, `0.0222`):** `harmless`. Coincidental 4-decimal continuous covariate draws across 30,720 weekly substation records.
6. **Sweep 3 - `gridpulse_migration_release_note.txt` (`Baltijos Tinklo Operavimas AB`):** `harmless`. Standard corporate sign-off in bulletin signature block.
7. **Sweep 4 - `bto_2028_adequacy_standard.pdf` (6 generic terms `mandate, adequacy, standard, interval, baseline, factor`):** `harmless`. Ordinary regulatory compliance vocabulary with zero method or estimator hints.
8. **Sweep 5 - `bto_2028_adequacy_standard.pdf` (Sec 3 empirical reconciliation and cross-layer independence):** `harmless`. Statutory scope boundary fixing empirical auditability and zero cross-layer covariance without naming within-layer estimators or SE formulas.
9. **Sweep 6 - `bto_2028_adequacy_standard.pdf` (Sec 1 deadband threshold table):** `harmless`. Symmetric statutory threshold criteria mapping `[LCB_95, UCB_95]` against `1,450.0` and `2,250.0 MWh/yr` without ranking any outcome.

**Overall verdict:** `CLEAN`
