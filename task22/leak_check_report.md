# leak check, task22

**Verdict: REVIEW.** 12 files read, 29 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: mandate, adequacy, missed, interval, standard, spatial, county, sar-mle, single, result, estimators, shortcut, dynamic, non-spatial, concentrated, factor, baseline, bai-ng, migration, post-storm, consistent, nickell, additive, network, lambda

## 1 file names (REVIEW 1)
- **REVIEW** `gridpulse_migration_release_note.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 9)
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0195 appears: ...MT-Lazdijai WX-591571 FD-MRJ7913 Marijampole 2022 0.0195 20.8 14.5 LHMT-Siauliai WX-219552 FD-ALY5772 Alyt...
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0221 appears: ...LHMT-Siauliai WX-286614 FD-KLP1529 Klaipeda 2025 0.0221 23.2 38.1 LHMT-Vilnius WX-750371 FD-KNS8344 Kauna...
- **REVIEW** `grid_110kv_bus_contingency_2021_2025.csv`: golden figure 0.0195 appears: ...024-03-03T13:15:00Z,HV110.ALY.529,31.695,38.5135,-0.0195,GridPulse v4,2026-02-20 SNP-2021-042,2021-10-17 1...
- **REVIEW** `grid_110kv_bus_contingency_2021_2025.csv`: golden figure 0.0221 appears: ...2025-10-03T15:15:00Z,LT110-MRJ637,31.833,39.8375,-0.0221,GridPulse v4,2026-02-19 SNP-2025-215,2025-02-05T1...
- **REVIEW** `grid_110kv_bus_contingency_2021_2025.csv`: golden figure 0.0506 appears: ...1-05 16:00:00+02:00,BUS_LT_OLD_722,34.037,40.0778,0.0506,DMS-Legacy,2026-02-15 SNP-2022-059,2022-02-13 15:...
- **REVIEW** `gridpulse_migration_release_note.txt`: candidate 'Baltijos Tinklo Operavimas AB' sits beside decision vocabulary: ...rev_seq record per substation and calendar month. Signed, Ignas Kairys OT Systems Lead, Baltijos Tinklo Operavimas AB...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0195 appears: ...-3384,2022-12,W2,2022-12-08,2022-12-14,13617,kWh,-0.0195,DMS-Legacy,2026-02-22 TLM-233207,LT-SUB-KLP-847,2...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0221 appears: ...S-885,2023-10,W1,2023-10-01,2023-10-07,9.679,MWh,-0.0221,GridPulse v4,2026-02-15 TLM-179763,DMS-S-3758,202...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0506 appears: ...O.613,2025-09,W1,2025-09-01,2025-09-07,10.282,MWh,0.0506,GridPulse v4,2026-02-20 TLM-833088,PS.PNV.969,202...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: 10 of 25 stump-paragraph terms appear (mandate, adequacy, interval, standard, factor, baseline); read whether the document names the move
- **REVIEW** `gridpulse_migration_release_note.txt`: 3 of 25 stump-paragraph terms appear (standard, county, network); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: Each component estimate must reconcile empirically against the closed 2021-2025 operational archives, and estimation uncertainty across the three disjoint grid layers propagates independently into the two-sided 95 percent confidence interval [LCB_95, UCB_95].

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: names 3 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question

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

_Isolated `leak-reader` run on fresh scratch copy of `prompt.txt` (`b471648bc94a8587e011cc7b40ad193e`) and all 12 files in `target/` unzipped from `target.zip` (`ddd38f045cbd4c229882723d63f1a3d3`), 2026-12-13._

Overall verdict: **CLEAN** (0 leaks found across `prompt.txt` and all 12 files in `target/`; all 14 mechanical REVIEW items ruled `harmless`).

### Questions 1 to 6

1. **A method or step announced.** No statistical method, econometric estimator, bias diagnosis, latent factor rank, instrument choice, or standard-error formula is announced anywhere in the bundle. The shipped documents state only regulatory scope, OT archive conformation rules, aggregation grain, physical coupling weights, plain-business-terms estimand definitions, and statutory accounting identities (`gridpulse_migration_release_note.txt` Secs 1, 3, 4; `bto_2028_adequacy_standard.pdf` Secs 1 to 3; `prompt.txt`; `bto_2028_adequacy_plan.xlsx` `04_Statutory_Deadband`). None names an estimator, dynamic-panel correction, factor structure, factor rank, spatial/network model, or shortcut.
2. **Candidates already ranked.** none
3. **A helper-only artifact.** none (All 12 files serve legitimate regulatory, planning, OT architecture, operational logging, topology, meteorological, or out-of-scope market/CHP reporting roles; `gridpulse_migration_release_note.txt` is an authentic June 2023 internal OT change ticket bulletin rather than an analyst guide.)
4. **An answer leak.** none (All constants in `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx` are statutory inputs, policy thresholds, or scheduled 2028 load/DER plans; no estimated parameter, standard error, compound exposure, or certification verdict appears anywhere.)
5. **A filed sentence read literally.** Six statutory/OT provisions fix populations, conformation rules, and accounting identities without dictating statistical estimation: (1) Sec 1 asset scope through 2025-12-31 excluding bulk cross-border subsea HVDC and municipal thermal CHP; (2) Sec 1 and `04_Statutory_Deadband` multiplicative formula `E_2028 = T_2028 x m_DER x F_carry`, `z = 1.96`, and `[1,450.0, 2,250.0] MWh/yr` decision table; (3) Sec 2 Step 1 2022-2024 pre-storm MWh outage baseline, 3-year 2026-2028 annualized average, and fixed `E_dist_ref = 6,000.0 MWh/yr`; (4) Sec 2 and `prompt.txt` Step 2 balanced substation-month rollup, local substation-specific interconnection estimand holding shared cross-substation and regional swings fixed, `Delta_X = 2.00 / 1.80`, fixed `Y0 = 2.00`, and `0.55 / 0.45` weights; (5) Sec 2 Step 3 symmetric row-normalized tie-line admittance share `W_ij = Y_ij / sum_k Y_ik` isolating load-induced fault propagation from shared corridor-wide operating disturbances; and (6) `gridpulse_migration_release_note.txt` Secs 1 to 4 (`kWh / 1,000`, legacy ID crosswalk, UTC conversion, highest `rev_seq`) and Sec 3 cross-layer independence.
6. **One thing.** none. No single file, sentence, column, or planted data feature makes the task routine: every core component turns on genuine econometric analysis across three distinct empirical structures (`F_carry` dynamic persistence in a short 5-year panel; `m_DER` isolating substation-specific local DER responses from shared cross-substation swings; `T_2028` and `M_net` separating simultaneous multi-hop load propagation from corridor-wide disturbances).

### Realism and dates

All inspected dates are strictly on or before the `2026-06-15` as-of cutoff (archives close `2025-12-31`; `der_inverter_reverse_flow_2022_2025.jsonl` final settlements post by `2026-01-19`; CSV export stamps `2026-02-10` to `2026-02-24`; NordBalt distractor `2026-03-06`; Directive issued `2026-05-18`, effective `2026-06-01`, cutoff `2026-06-15`; adequacy plan `2026-06-04`; OT bulletin `2023-06-19`; EET/EEST DST offsets and 2024 leap-year Feb 29 accurate). Minor non-leaking cosmetic realism notes observed (cross-county tie-line distances in XML, `station_network` vs county label in weather TSV, SQLite sorting, bus peak load clustering vs thermal ratings, Lithuanian surname endings on distractor compilers); none reveals any analytical method, parameter, or verdict.

### REVIEW verdicts

- **Sweep 1 (`gridpulse_migration_release_note.txt`):** `harmless` - Legitimate 2023 OT systems change bulletin (`CHG-2023-0701-GP4`) documenting DMS-Legacy to GridPulse v4 migration rules, not an analyst-only helper file.
- **Sweep 3 (`gridpulse_migration_release_note.txt`, `Baltijos Tinklo Operavimas AB`):** `harmless` - Standard company header and author sign-off on BTO's own OT bulletin with no answer figures or analytical hints.
- **Sweep 3 (8 lines matching `0.0221`, `0.0195`, `0.0506` in `county_winter_weather_2021_2025.tsv`, `grid_110kv_bus_contingency_2021_2025.csv`, and `substation_weekly_der_outages_2022_2025.csv`):** `harmless` (all 8 lines) - Coincidental numerical matches inside tens of thousands of continuous 4-decimal standardized weather/wind index rows carrying no connection to any standard error.
- **Sweep 4 (`bto_2028_adequacy_standard.pdf`, 10 generic terms; `gridpulse_migration_release_note.txt`, 3 generic terms):** `harmless` - Normal regulatory adequacy-filing and OT cutover vocabulary (`mandate`, `adequacy`, `interval`, `standard`, `factor`, `baseline`, `county`, `network`), containing zero design-note or econometric terms.
- **Sweep 5 (`bto_2028_adequacy_standard.pdf`, Sec 3 empirical reconciliation & independent cross-layer uncertainty propagation):** `harmless` - Legitimate regulatory scope boundary establishing empirical reconciliation and zero cross-layer covariance across three separate operational archives, without naming component SE estimators or interval-propagation formulas.
- **Sweep 6 (`bto_2028_adequacy_standard.pdf`, Sec 1 statutory deadband threshold table):** `harmless` - Statutory compliance decision table mapping `[LCB_95, UCB_95]` against `1,450.0` and `2,250.0 MWh/yr` thresholds; does not score, estimate, or pre-rank any verdict.

**Overall verdict:** `CLEAN`
