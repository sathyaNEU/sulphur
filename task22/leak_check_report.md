# leak check, task22

**Verdict: REVIEW.** 12 files read, 29 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, standard, county, mandate, single, system-wide, structural, result, substation, estimators, shortcut, dynamic, network, anselin, migration, post-storm, coastal, consistent, nickell, additive, equilibrium, multiplier, non-spatial, strictly, interactive

## 1 file names (REVIEW 1)
- **REVIEW** `gridpulse_migration_release_note.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 10)
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0249 appears: ...Panevezys WX-945342 LT-SIA-10K-7832 Siauliai 2025 0.0249 18.4 37.7 LHMT-Utena WX-361824 FD-KLP2982 Klaiped...
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0346 appears: ....2 LHMT-Vilnius WX-957791 FD-KNS1707 Kaunas 2021 -0.0346 21.9 14.9 LHMT-Vilnius WX-402263 LT-KLP-10K-3557...
- **REVIEW** `county_winter_weather_2021_2025.tsv`: golden figure 0.0229 appears: ...LHMT-Lazdijai WX-429839 FD-KLP7827 Klaipeda 2021 0.0229 24.8 20.3 LHMT-Klaipeda WX-929684 LT-MRJ-10K-6285...
- **REVIEW** `grid_110kv_bus_contingency_2021_2025.csv`: golden figure 0.0249 appears: ...-26 14:00:00+03:00,BUS_LT_OLD_863,16.244,40.4554,-0.0249,DMS-Legacy,2026-02-20 SNP-2023-123,2023-05-08 14:...
- **REVIEW** `grid_110kv_bus_contingency_2021_2025.csv`: golden figure 0.0346 appears: ...1-11 14:45:00+02:00,BUS_LT_OLD_679,14.964,40.9989,0.0346,DMS-Legacy,2026-02-20 SNP-2022-059,2022-02-14 15:...
- **REVIEW** `grid_110kv_bus_contingency_2021_2025.csv`: golden figure 0.0229 appears: ...025-06-05T13:30:00Z,BTO-110-ALY-317,12.23,39.6725,0.0229,GridPulse v4,2026-02-24 SNP-2021-015,2021-04-13 1...
- **REVIEW** `gridpulse_migration_release_note.txt`: candidate 'Baltijos Tinklo Operavimas AB' sits beside decision vocabulary: ...rev_seq record per substation and calendar month. Signed, Ignas Kairys OT Systems Lead, Baltijos Tinklo Operavimas AB...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0249 appears: ...LY407,2025-11,W3,2025-11-15,2025-11-21,10.796,MWh,0.0249,GridPulse v4,2026-02-12 TLM-215648,BTO-PS-VNO981,...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0346 appears: ...-S-2114,2023-06,W4,2023-06-22,2023-06-30,8912,kWh,0.0346,DMS-Legacy,2026-02-23 TLM-303322,BTO-PS-KLP187,20...
- **REVIEW** `substation_weekly_der_outages_2022_2025.csv`: golden figure 0.0229 appears: ...-S-6521,2022-11,W4,2022-11-22,2022-11-30,5296,kWh,0.0229,DMS-Legacy,2026-02-20 TLM-942264,LT-SUB-UTN-579,2...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `bto_2028_adequacy_standard.pdf`: 12 of 25 stump-paragraph terms appear (standard, mandate, system-wide, substation, network, migration); read whether the document names the move
- **REVIEW** `gridpulse_migration_release_note.txt`: 5 of 25 stump-paragraph terms appear (standard, county, substation, network, strictly); read whether the document names the move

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

_Isolated `leak-reader` run on fresh scratch copy of `prompt.txt` (`e6ad549803c2bd79557df4a812822702`) and `target/` unzipped from `target.zip` (`e2fe046b00465ddb8c215c9236f27725`), 2026-12-13. Read `prompt.txt`, `target/bto_2028_adequacy_standard.pdf`, `target/gridpulse_migration_release_note.txt`, `target/grid_110kv_intertie_topology.xml`, and head/tail samples of the six readable CSV/TSV/JSON/JSONL files; binary `.sqlite`/`.xlsx` files were verified mechanically by `leak.py` with zero findings._

### Questions 1 to 6

1. **A method or step announced.** No statistical or econometric estimator, bias correction, or within-layer standard-error method is announced. Only statutory accounting formulas, scope/window definitions, cross-layer independence, and ETL data-conformation steps are stated (`bto_2028_adequacy_standard.pdf` Secs. 1-3 and `gridpulse_migration_release_note.txt` Secs. 1-4).
2. **Candidates already ranked.** `none` (the Section 1 table defines statutory deadband thresholds without scoring or ranking any outcome).
3. **A helper-only artifact.** `none` as a leak or tour-guide file (`gridpulse_migration_release_note.txt` is framed as BTO's OT bulletin `CHG-2023-0701-GP4`, names no filenames or analytical methods, and leaks no answer).
4. **An answer leak.** `none` (only statutory deadband lines `1,450.0` / `2,250.0`, filed load addition total `430.0 MW`, and statutory scaling/weighting constants appear).
5. **A filed sentence read literally.** All statutory definitions in `bto_2028_adequacy_standard.pdf` Secs. 1-3 (exclusion of cross-border subsea HVDC and municipal thermal CHP, `E_2028 = T_2028 x m_DER x F_carry`, `[1,450.0, 2,250.0]` interval rule, 2026-2028 3-year average carryover over 2022-2024 baseline scaled by fixed `E_dist_ref = 6,000.0`, balanced substation-month sum/average scaled by fixed `Y0 = 2.00` and `0.55 / 0.45` weights, symmetric row-normalized admittance shares `W_ij = Y_ij / sum_k Y_ik`, independent cross-layer uncertainty propagation) and `gridpulse_migration_release_note.txt` Sec. 4 (highest `rev_seq` per substation-month) execute literally to the golden.
6. **One thing.** `none` (no single file, column, or planted pattern makes the core task routine; core empirical estimation of `C_coast`, `C_forest`, `marginal_DER_impact_c`, `M_net`, `T_2028`, and valid standard errors turns genuinely on statistical/econometric analysis across three distinct empirical structures).

### Realism and dates

All inspected dates are on or before the `2026-06-15` as-of cutoff (`bto_2028_adequacy_standard.pdf` issued `18 May 2026`, effective `1 June 2026`; `gridpulse_migration_release_note.txt` dated `19 June 2023`; operational archives through `2025-12-31`; EET/EEST offsets match Lithuanian DST transitions). Minor non-leaking realism notes observed (`der_inverter_reverse_flow_2022_2025.jsonl` carries canonical IDs on 2022 postings, `station_network` random county pairing in weather TSV, short tie-line length vs reactance ratio in XML, feminine given name with masculine surname ending in NordBalt distractor). None leaks any method or answer.

### REVIEW verdicts

- **Sweep 1 (`gridpulse_migration_release_note.txt`):** `harmless` (BTO's own OT Systems Architecture Bulletin `CHG-2023-0701-GP4` documenting the 1 July 2023 DMS-Legacy to GridPulse v4 cutover; names no filenames or analytical methods).
- **Sweep 3 (`gridpulse_migration_release_note.txt`, `'Baltijos Tinklo Operavimas AB'`):** `harmless` (organization name in bulletin header and signature block beside 2023 migration verbs).
- **Sweep 3 (raw CSV/TSV 4-decimal weather/wind columns matching small SE figures `0.0346`, `0.0229`, `0.0249`, main-thread ruling):** `harmless` (pure random coincidence in 12,000-row to 30,720-row continuous `N(0, 1)` weather/wind index columns rounded to four decimals; unrelated to standard errors and zero leakage).
- **Sweep 4 (`bto_2028_adequacy_standard.pdf` and `gridpulse_migration_release_note.txt`, main-thread ruling):** `harmless` (matched words are ordinary utility/regulatory nouns `standard, mandate, system-wide, substation, network, migration, county, strictly`; zero econometric or stump vocabulary appears anywhere in `target/`).
- **Sweep 5 (`bto_2028_adequacy_standard.pdf`, Sec. 3 empirical reconciliation & independent cross-layer uncertainty):** `harmless` (legitimate statutory filing scope and cross-layer independence boundary; announces no statistical estimator, within-layer SE method, or result).
- **Sweep 6 (`bto_2028_adequacy_standard.pdf`, Sec. 1 deadband threshold table):** `harmless` (defines statutory deadband thresholds without scoring or ranking any outcome).

**Overall verdict:** `CLEAN`
