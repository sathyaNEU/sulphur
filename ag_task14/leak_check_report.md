# leak check, ag_task14

**Verdict: REVIEW.** 13 files read, 84 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, standard, spread, physical, method, result, shortcut, strategic, rigorous, cutoff, multi-unit, statutory, linear, single-unit, uniform-price, reflex, checks, profile, capacity, all-cycle, convex, inverse, offset, permutation, recentering

## 1 file names (REVIEW 1)
- **REVIEW** `warta_baltyk_capacity_conformation_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `standard_wb_cap_2028.pdf`: 7 of 25 stump-paragraph terms appear (standard, physical, strategic, statutory, profile, capacity); read whether the document names the move

## 6 ranking artifacts (REVIEW 2)
- **REVIEW** `standard_wb_cap_2028.pdf`: names 6 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `warta_baltyk_capacity_conformation_etl.py`: names 3 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.**
   - **Window and asset scope** (`standard_wb_cap_2028.pdf`, Section 1.1): `"All certified adequacy parameters derive from closed Calendar-2027 operational archives (2027-01-01 through 2027-12-31) together with the forward capacity schedules filed in wb_fy2028_capacity_plan.xlsx."` and `"Archives originating from external Polish energy facilities outside these three asset groups are outside the Pomerania-Wielkopolska adequacy filing scope."`
   - **Operational feed conformation rules** (`standard_wb_cap_2028.pdf`, Section 1.2, and implemented verbatim in `warta_baltyk_capacity_conformation_etl.py`): defines Europe/Warsaw CET/CEST UTC parsing, `DISPATCH` vs `HEARTBEAT`, `kW` to `MW` scaling, `FINAL` vs `PROVISIONAL_REVERSED` monthly legs, and European semicolon/comma-decimal highest-revision active bid filtering.
   - **Statutory definitions, accounting formulas, and dial schedule** (`standard_wb_cap_2028.pdf`, Sections 2.1-2.3 and 3.1; `wb_fy2028_capacity_plan.xlsx`): defines the BESS conservation law, Baltic Clean-Corridor Access Index (`D0 = 40.0 ohm`), `G_offset = |beta_grid| * (sum_{i=1..360} dz_{2028,i}) / C_peaker`, FY2028/29 forward benchmark `(108.0, 240.0, 0.75)`, half-open tier bands, and `DIAL_MW = 100 + 55 * s_A + 45 * (2 - s_B) + 20 * (s_C ^ 2)`.
   - **Econometric / structural estimation methods:** none. Neither `standard_wb_cap_2028.pdf`, `warta_baltyk_capacity_conformation_etl.py`, nor `wb_fy2028_capacity_plan.xlsx` announces how to estimate `MC80`/`c2` (Gate A), `beta_grid` (Gate B), or `c_res`/`HR_phys` (Gate C).

2. **Candidates already ranked.** none. (`standard_wb_cap_2028.pdf` Section 3.1 and `wb_fy2028_capacity_plan.xlsx` `Statutory_Gate_Bands` tabulate the nine statutory tier labels and dial schedule endpoints beside threshold cutoffs with zero empirical scores or rankings.)

3. **A helper-only artifact.** none. All 13 shipped files serve an in-fiction regulatory, operational, market-settlement, or external-facility archive role.

4. **An answer leak.** none. No file reports an estimated Gate A/B/C parameter, certified gate tier, or certified escalation dial value.

5. **A filed sentence read literally.** All filed scope, conformation, operating-point, formula, half-open interval, and IEEE-754 precision clauses in `standard_wb_cap_2028.pdf` Sections 1.1-3.1 execute literally to the golden population, control totals, gate definitions, and `DIAL_220MW` schedule.

6. **One thing.** No single file, sentence, column, or planted pattern settles the core analytical asks. Running `warta_baltyk_capacity_conformation_etl.py` automates Layer-1 conformation and sealing (stated procedure), while all three adequacy gates (`MC80`/`c2`, `|beta_grid|`/`G_offset`, `c_res`/`HR_phys`) require genuine structural analysis.

### Realism and dates

- **Dates and timestamps vs. 2028-04-12 setting:** Clean (2027 archives, accurate 2027 Poland DST transitions, distinct file mtimes in `2028-03-19`..`2028-04-12`, internal XLSX properties prior to `2028-04-12`).
- **Realism polish applied in generator after read:** Fixed `submitted_at_utc` minute wrap-around in `wholesale_day_ahead_bids_2027.csv` using monotonic `dt.timedelta` arithmetic; tightened `standard_wb_cap_2028.pdf` Section 3.1 table layout (`6.8pt`, rebalanced column widths) so zero enum codes wrap mid-word; randomized `PROVISIONAL_REVERSED` months across `2..11` at 8-decimal precision in `nodal_congestion_settlements_2027.jsonl`; replaced fixed 19-day LNG cargo reset in `gdansk_lng_regasification_sendout_2027.csv` with stochastic 14-23 day arrivals and drawdown. Zero text or graded figures changed; conformation seal unchanged (`SEAL-WARTABALTYK-2027-075ECEA3E77C`).

### REVIEW verdicts

- `warta_baltyk_capacity_conformation_etl.py` (shipped code): **harmless** - in-fiction Warta-Baltyk Sieci S.A. v2.3.0 conformation pipeline slated for upgrade in `prompt.txt`; carries no gate estimators or answer construction.
- `gdansk_lng_regasification_sendout_2027.csv` (sweep 3 numeric match): **harmless** - out-of-scope Polish LNG terminal telemetry excluded by `Standard WB-CAP-2028` Section 1.1; coincidental float value.
- `standard_wb_cap_2028.pdf` (sweep 4 vocabulary, main-thread ruling): **harmless** - ordinary Polish power-sector domain nouns (`thermal`, `physical`, `strategic`, `statutory`, `marginal`, `capacity`); names zero estimation methods or moves.
- `standard_wb_cap_2028.pdf` (6 of 9 answer-set candidates beside numbers): **harmless** - statutory tier classification threshold table in Section 3.1; reports no empirical estimates or rankings.
- `warta_baltyk_capacity_conformation_etl.py` (3 of 9 answer-set candidates beside numbers): **harmless** - operational schema/operator metadata only; zero tier labels, dial codes, or rankings.
