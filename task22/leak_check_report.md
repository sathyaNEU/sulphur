# leak check, task22

**Verdict: REVIEW.** 12 files read, 33 golden figures and 10 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: mandate, panelols, adequacy, missed, feeder, pooled, standard, interval, corridor, coastal, feedback, baseline, strict-exogeneity, county, result, misses, transfer, burden, estimators, shortcut, interactive, slopes, passes, reflex, single

## 1 file names (REVIEW 1)
- **REVIEW** `gridpulse_migration_release_note.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `grid_110kv_corridor_contingencies_2022_2025.csv`: golden figure 0.0201 appears: ...0+02:00,CORR_OLD_50267,173433,kWh/yr,110947.7,kW,-0.0201,DMS-Legacy,2026-02-21 CCT-384375,2024-11,2024-11-...
- **REVIEW** `gridpulse_migration_release_note.txt`: candidate 'Baltijos Tinklo Operavimas AB' sits beside decision vocabulary: ...rev_seq record per substation and calendar month. Signed, Ignas Kairys OT Systems Lead, Baltijos Tinklo Operavimas AB...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0227 appears: ...MRJ-923,2024-09,W3,2024-09-15,2024-09-21,7.1,MWh,-0.0227,GridPulse v4,2026-02-15 TLM-514011,PS.MRJ.652,202...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0201 appears: ...S-7941,2023-06,W2,2023-06-08,2023-06-14,8269,kWh,-0.0201,DMS-Legacy,2026-02-12 TLM-113097,DMS-S-5065,2022-...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: 10 of 25 stump-paragraph terms appear (mandate, adequacy, feeder, standard, interval, corridor); read whether the document names the move
- **REVIEW** `gridpulse_migration_release_note.txt`: 5 of 25 stump-paragraph terms appear (feeder, standard, corridor, county, transfer); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: Each component estimate must reconcile empirically against the closed 2021-2025 operational archives, and estimation uncertainty across the three disjoint grid layers propagates independently into the two-sided 95 percent confidence interval [LCB_95, UCB_95].

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: names 5 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question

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

_Isolated `leak-reader` run on fresh scratch copy of `prompt.txt` (`b471648bc94a8587e011cc7b40ad193e`) and all 12 files in `target/` unzipped from `target.zip` (`3790cf636e03e8d132de4b3313ac076e`), 2026-12-14._

**Overall verdict: WARNING** (No answer leaks, method announcements, ranking artifacts, helper-only files, or single-fact shortcuts were found, and all 9 mechanical REVIEW items are `harmless`. The warning reflects two concrete timestamp inconsistencies and minor domain-realism seams noted under `Realism and dates`.)

### Questions 1 to 6

1. **A method or step announced.** No econometric estimator, statistical model family, variance formula, or analytical move is announced anywhere in the prompt or the 12 shipped files. The files do state statutory scope, windows, groupings, data-conformation procedures, institutional dispatch timing, and estimand definitions:
   - `bto_2028_adequacy_standard.pdf` (Sec 1): `"The certification covers all operated 110 kV transmission corridors, 110/10 kV primary substations, and 10 kV overhead distribution feeders across BTO's eight served counties using closed operational archives through 31 December 2025. Bulk cross-border subsea electricity market exchanges and municipal thermal district-heating generation sit outside 110/10 kV electric adequacy accounting and are excluded."`
   - `bto_2028_adequacy_standard.pdf` (Sec 2, `F_dist`): `"Under regional dispatch rules, each feeder's annual backup-transfer commitment is locked during the prior Q4 planning cycle before the coming calendar year's outage contingencies unfold, with dispatch engineers adjusting future transfer schedules after severe prior-year outage seasons. For each class c, beta_c (MWh/yr per MW) measures the incremental annual outage energy caused by an additional MW of Q4-committed transfer load holding each feeder's baseline condition, calendar-year conditions, and winter wind-icing severity fixed."`
   - `bto_2028_adequacy_standard.pdf` (Sec 2, `m_DER`): `"Monthly substation telemetry from 2022 through 2025 is evaluated at the balanced substation-month grain (summing weekly settlement energy within each calendar month and averaging weekly weather-load severity). The filed 2028 DER shifts (Delta_X_ring = 2.00, Delta_X_hub = 1.80) represent scheduled local, substation-specific inverter interconnection additions, not system-wide export swings; accordingly, marginal_DER_impact_c measures a substation's outage response to its own local interconnection increase while holding shared cross-substation and regional operating swings fixed."`
   - `bto_2028_adequacy_standard.pdf` (Sec 2, `T_2028`): `"Because individual corridors differ in conductor metallurgy, splice aging, and thermal sag clearance, each corridor i carries its own thermal outage sensitivity beta_i (MWh/yr per MW of peak load, holding corridor baseline condition, common monthly grid conditions, and weather severity fixed). Projected 2028 class contingency burden sums each corridor's own incremental burden across all scheduled corridors in that class: T_c = sum_{i in c} (beta_i x Delta_P_i) (MWh/yr, directly on the annualized contingency basis with no extra 12x factor), and total 110 kV transmission burden is T_2028 = T_trunk + T_loop."`
   - `bto_2028_adequacy_standard.pdf` (Sec 3): `"All pre-migration records must be conformed to canonical asset identifiers, MWh energy and MW power scales, settled monthly inverter export revisions, and unified UTC timestamps in accordance with BTO's OT migration documentation before estimation. Each component estimate must reconcile empirically against the closed 2021-2025 operational archives, and estimation uncertainty across the three disjoint grid layers propagates independently into the two-sided 95 percent confidence interval [LCB_95, UCB_95]."`
   - `bto_2028_adequacy_plan.xlsx` (`04_Statutory_Deadband`, R8): `"Two-sided 95% confidence interval (z = 1.96)"`.
   - `gridpulse_migration_release_note.txt` (Secs 1, 3, 4): `"All DMS-Legacy exports carrying energy_unit = kWh or kWh/yr ... report energy in kilowatt-hours and must be divided by 1,000 to express MWh (or MWh/yr) on the GridPulse v4 scale. Likewise, DMS-Legacy records carrying load_unit = kW ... report power in kilowatts and must be divided by 1,000 to express MW on the GridPulse v4 scale."`; `"Pre-cutover timestamps must be converted to UTC."`; `"Closed operational accounting uses strictly the highest rev_seq record per substation and calendar month."`
   - None of these passages names an estimation procedure (no mention of dynamic-panel IV/GMM, interactive fixed effects or CCE, heterogeneous-slope estimation, or bus-level uncertainty clustering).

2. **Candidates already ranked.** none. (`bto_2028_adequacy_standard.pdf` Sec 1 and `bto_2028_adequacy_plan.xlsx` Sheet `04_Statutory_Deadband` only define the statutory deadband thresholds and four verdict labels without scoring or ranking outcomes.)

3. **A helper-only artifact.** none. All 12 files represent authentic utility governance, planning, asset registry, OT migration, operational telemetry, weather, or adjacent energy-sector records (`nordbalt_hvdc_market_flows_2022_2025.json` and `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` are unlabelled adjacent-sector files excluded by the statutory scope rule).

4. **An answer leak.** none. No empirical estimates, standard errors, projected `E_2028`, confidence bounds, or verdict calls appear anywhere in the prompt, documents, workbook cells/formulas, or database tables.

5. **A filed sentence read literally.**
   - `bto_2028_adequacy_standard.pdf` (Sec 1): `"The certification covers all operated 110 kV transmission corridors, 110/10 kV primary substations, and 10 kV overhead distribution feeders across BTO's eight served counties using closed operational archives through 31 December 2025. Bulk cross-border subsea electricity market exchanges and municipal thermal district-heating generation sit outside 110/10 kV electric adequacy accounting and are excluded."` Literal result: restricts the population to BTO's 320 corridors, 160 primary substations, and 2,400 overhead feeders across 8 counties through 2025-12-31, excluding the NordBalt HVDC JSON and Vilnius/Kaunas CHP XLSX files.
   - `bto_2028_adequacy_standard.pdf` (Sec 1) and `bto_2028_adequacy_plan.xlsx` (`04_Statutory_Deadband`, R4-R9): `"Projected 2028 compound grid adequacy exposure E_2028 (in MWh/yr) is defined as the product of three physically disjoint reliability streams: E_2028 = T_2028 x m_DER x F_dist"` and `"Two-sided 95% confidence interval (z = 1.96)"` evaluated against `1,450.0` and `2,250.0 MWh/yr`. Literal result: fixes the multiplicative identity `E_2028 = T_2028 * m_DER * F_dist`, pins the normal critical multiplier to `z = 1.96`, and maps `[LCB_95, UCB_95]` deterministically to `RELEASE_STANDBY`, `HOLD_BASELINE`, `MANDATE_EXPANSION`, or `AUDIT_FLOOR / AUDIT_CEILING`.
   - `bto_2028_adequacy_standard.pdf` (Sec 2, `F_dist`): `"Under BTO's 2028 switching plan, annual backup-transfer loading rises by +7.05 MW per feeder across all 1,200 Baltic Coastal overhead feeders and by +6.00 MW per feeder across all 1,200 Inland Forest overhead feeders."` and `"Projected 2028 class transfer burden is C_c = N_c x beta_c x Delta_X_c (MWh/yr), and F_dist = 1 + (C_coast + C_forest) / E_dist_ref, where E_dist_ref = 6,000.0 MWh/yr is the Commission's fixed statutory scaling reference filed in the 2028 adequacy plan (held fixed as filed and never replaced by raw historical feeder outage totals)."` Literal result: evaluates `F_dist` over all 1,200 coastal (`+7.05 MW`) and 1,200 inland (`+6.00 MW`) feeders using the fixed denominator `6,000.0 MWh/yr` rather than empirical baseline outage totals.
   - `bto_2028_adequacy_standard.pdf` (Sec 2, `m_DER`): `"Monthly substation telemetry from 2022 through 2025 is evaluated at the balanced substation-month grain (summing weekly settlement energy within each calendar month and averaging weekly weather-load severity)."` and `"For each class c, m_c = 1 + (marginal_DER_impact_c x Delta_X_c) / Y0_c, using the Commission's fixed statutory pre-DER protection reference Y0_ring = Y0_hub = 2.00 MWh/substation-month (held fixed as filed and never replaced by raw monthly outage means), and m_DER = 0.55 x m_ring + 0.45 x m_hub."` Literal result: aggregates weekly substation rows to balanced 2022-2025 substation-months by summing energy and averaging `weather_load_idx`, applies `Delta_X_ring = 2.00` and `Delta_X_hub = 1.80` over the fixed denominator `2.00 MWh/substation-month`, and weights classes `0.55 / 0.45`.
   - `bto_2028_adequacy_standard.pdf` (Sec 2, `T_2028`): `"Projected 2028 class contingency burden sums each corridor's own incremental burden across all scheduled corridors in that class: T_c = sum_{i in c} (beta_i x Delta_P_i) (MWh/yr, directly on the annualized contingency basis with no extra 12x factor), and total 110 kV transmission burden is T_2028 = T_trunk + T_loop."` Literal result: computes `T_trunk` and `T_loop` as corridor-specific `Delta_P_i`-weighted sums over the 160 Coastal Trunk and 160 Inland Loop corridors without an extra `12x` annualization multiplier.
   - `gridpulse_migration_release_note.txt` (Secs 1, 4) and `bto_2028_adequacy_standard.pdf` (Sec 3): `"must be divided by 1,000 to express MWh (or MWh/yr) ... must be divided by 1,000 to express MW"`, `"Closed operational accounting uses strictly the highest rev_seq record per substation and calendar month"`, and `"estimation uncertainty across the three disjoint grid layers propagates independently into the two-sided 95 percent confidence interval [LCB_95, UCB_95]."`. Literal result: converts legacy `kWh`/`kWh/yr`/`kW` records by dividing by `1,000`, retains only max `rev_seq` per `(substation_id, year_month)` in the JSONL journal, and sets cross-layer covariance to zero when propagating component standard errors into `[LCB_95, UCB_95]`.

6. **One thing.** No single file, sentence, column, or planted pattern makes the prompt routine.
   - **Data conformation and exclusions** (legacy ID crosswalks in `bto_asset_registry.sqlite`, corridor classes in `grid_110kv_corridor_register.xml`, kWh/kW unit conversion, UTC conversion, highest `rev_seq` settlement, weekly-to-monthly aggregation, and excluding the two out-of-scope files) follow stated operational procedures.
   - **Distribution layer (`F_dist`)** turns on analysis: identifying the causal effect of Q4-committed transfer load in a short 5-year panel (`N = 2,400`) where dispatch engineers adjust future schedules in response to prior-year outage seasons requires handling predetermined regressors / feedback bias and valid inference without any estimator stated.
   - **Primary-substation DER layer (`m_DER`)** turns on analysis: isolating a substation's local DER interconnection response over 48 months (`N = 160`) while holding shared cross-substation and regional operating swings fixed requires diagnosing and controlling cross-sectional dependence / common shocks with valid inference rather than reading a field or following a recipe.
   - **110 kV transmission corridor layer (`T_2028`)** turns on analysis: estimating corridor-specific thermal sensitivities `beta_i` across 320 corridors (48 months each) under common monthly grid conditions and weather severity, aggregating `sum_{i in c} (beta_i * Delta_P_i)`, and properly accounting for uncertainty (including unannounced parent-bus structure across 96 buses) requires genuine econometric modeling.
   - **Compound projection (`E_2028`), 95% interval, and statutory verdict** apply the stated statutory product and deadband rule, but the resulting bounds and verdict depend directly on all three analytical layers and their standard errors.

### Realism and dates

- **Cutoff compliance (2026-06-15):** All internal document dates, export/pull dates, posted timestamps, PDF/XLSX metadata timestamps, and filesystem mtimes fall on or before `2026-06-15` (latest operational data end `2025-12-31`; latest JSONL settlement `posted_utc` is `2026-01-19T13:06:00Z`; CSV export/pull dates span `2026-02-10` to `2026-02-25`; distractors compiled `2026-03-06` and `2026-03-14`; PDF issued `2026-05-18`; adequacy plan modified `2026-06-04`). Pre-/post-cutover units, IDs, and Lithuanian DST offsets (`+02:00` EET vs `+03:00` EEST) align cleanly with the `2023-07-01` migration date, and PDF/XLSX metadata show normal authoring tools (`LibreOffice 24.2` Writer, realistic authors, no hidden sheets, comments, or template leftovers).
- **Timestamp inconsistency 1 (mtime precedes internal `export_stamp`):** `feeder_annual_outages_2021_2025.csv` has filesystem `mtime_utc = 1771594030.0` (`2026-02-20 13:27:10 UTC`), which is one day earlier than rows inside the same file carrying `export_stamp = 2026-02-21` (e.g., lines 13, 23, 11999).
- **Timestamp inconsistency 2 (future `effective_to` relative to SQLite mtime):** `bto_asset_registry.sqlite` has filesystem `mtime_utc = 1770635672.0` (`2026-02-09 11:14:32 UTC`), yet its `schema_cutover_log` table already records `GridPulse v4` with `effective_to = '2026-06-15'`, more than four months after the database's modification time and exactly matching the archive cutoff later published in the May 2026 directive.
- **Minor realism seams:**
  - `county_winter_weather_2021_2025.tsv` is named `county_winter_weather` yet is stored at the feeder-year grain (`12,000` rows), and `station_network` frequently mismatches `county` (e.g., coastal Klaipeda feeders paired with `LHMT-Vilnius` or `LHMT-Utena`, and Marijampole paired with `LHMT-Panevezys`).
  - Asset class labels do not align geographically with Lithuanian counties (`BALTIC_COASTAL` feeders and `COAST_TRUNK` corridors appear in inland Vilnius and Alytus, while coastal Klaipeda includes `INLAND_LOOP` corridors).
  - `gridpulse_migration_release_note.txt` (dated `19 June 2023`) refers specifically to `"annual feeder logs for calendar years 2021 and 2022"` and `"2021-2022 feeder backup-transfer schedules"` even though `schema_cutover_log` dates DMS-Legacy back to `2016-01-01`.
  - Filesystem mtimes for `bto_2028_adequacy_standard.pdf`, `bto_2028_adequacy_plan.xlsx`, and `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` sit exactly +3h (May/June) or +2h (March) ahead of their internal metadata timestamps, and two feminine Lithuanian names use masculine surname endings (`Jolanta Jankauskas`, `Marija Kalvaitis`).

### REVIEW verdicts

1. **Sweep 1 - `gridpulse_migration_release_note.txt`:** `harmless`. Genuine OT Systems Architecture Bulletin (`CHG-2023-0701-GP4`, dated 19 June 2023) explaining unit, crosswalk, timezone, and settlement-revision conventions for BTO's GridPulse v4 cutover; it does not catalog pack filenames or name any analytical method.
2. **Sweep 3 - `grid_110kv_corridor_contingencies_2022_2025.csv` (`0.0201`):** `harmless`. Coincidental 4-decimal values (`-0.0201` on L6868, `0.0201` on L11146) in the continuous `monthly_weather_idx` column across 15,360 operational contingency rows; carries no answer signal.
3. **Sweep 3 - `gridpulse_migration_release_note.txt` (`Baltijos Tinklo Operavimas AB`):** `harmless`. Standard corporate header and sign-off naming the utility already given in the opening sentence of `prompt.txt`.
4. **Sweep 3 - `substation_weekly_der_outages_2022_2025.csv` (`0.0227`):** `harmless`. Coincidental 4-decimal values (`-0.0227` on L7293; `0.0227` on L9913, L21584, L29011) in the continuous `weather_load_idx` column across 30,720 weekly telemetry rows; carries no answer signal.
5. **Sweep 3 - `substation_weekly_der_outages_2022_2025.csv` (`0.0201`):** `harmless`. Coincidental 4-decimal value (`-0.0201` on L10447) in the continuous `weather_load_idx` column across 30,720 weekly telemetry rows; carries no answer signal.
6. **Sweep 4 - `bto_2028_adequacy_standard.pdf` (`mandate, adequacy, feeder, standard, interval, corridor`):** `harmless`. Routine power-grid and regulatory compliance vocabulary defining statutory scope, estimands, and deadband criteria; the directive names no econometric estimator or analytical move.
7. **Sweep 4 - `gridpulse_migration_release_note.txt` (`feeder, standard, corridor, county, transfer`):** `harmless`. Routine OT asset-management and grid terminology describing pre-/post-cutover data conventions; names no estimator or analytical move.
8. **Sweep 5 - `bto_2028_adequacy_standard.pdf` (Sec 3 empirical reconciliation and independent cross-layer uncertainty propagation):** `harmless`. States the statutory audit requirement to reconcile against the closed 2021-2025 archives and the physical disjoint-layer independence assumption (zero cross-layer covariance) for `[LCB_95, UCB_95]`, without naming any within-layer estimator, standard-error formula, or propagation technique.
9. **Sweep 6 - `bto_2028_adequacy_standard.pdf` (Sec 1 deadband threshold table):** `harmless`. Symmetrically defines the four statutory certification verdicts and operating dispositions against the 1,450.0 and 2,250.0 MWh/yr deadband thresholds; it does not score, forecast, or rank outcomes.

**Overall verdict:** `WARNING` (0 leaks, 9/9 REVIEW items harmless)
