# leak check, task22

**Verdict: REVIEW.** 12 files read, 28 golden figures and 18 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: dynamic, pooled, plains, conditional, golden, unconditional, standard, substation, restoration, counterfactual, missed, simultaneous, coastal, circuits, substations, canterbury, structural, textbook, industrial, suburban, quantile, exogenous, variant, reflex, outages

## 1 file names (REVIEW 1)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: golden figure 8.0 appears: ...lized DPP4 capital charge = NZD 1.20M/yr per NZD 8.0M Base Tranche, representing a 15.0% capital recov...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: 3 of 25 stump-paragraph terms appear (substation, restoration, canterbury); read whether the document names the move
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: 10 of 25 stump-paragraph terms appear (plains, standard, substation, restoration, coastal, circuits); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: 'Capital tranches for feeder hardening, zone-substation upgrades, and fault-isolation automation depend on expected FY2028/29 avoided outage energy or system-wide P90 restoration-time savings against annualized cost.'

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: names 8 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `wcgl_fy2029_workstream_parameters.xlsx`: names 6 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `wcgl_network_assets.sqlite`: names 5 of 18 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `regional_restoration_tickets_2022_2026.csv`: columns a generator names and an organisation does not: ambient_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: names 7 column(s) of the data files verbatim (asset_code, duration_unit, energy_unit, fy_month, load_unit, restoration_duration): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Isolated 12/12 Audit Verdict: CLEAN.** All 12 files in `target/` plus `prompt.txt` inspected after replacing `(Unconditional P90 Saved)` with `(Zone-Wide P90 Saved)` in `wcgl_fy2029_workstream_parameters.xlsx` and polishing data realism (`ambient_temp_c` seasonal Canterbury Celsius, `rated_mva` 45-75 MVA, `ST66.*` 66 kV consistency, shared daily HVDC flow). Zero method leaks, zero answer leaks, zero ranking artifacts; all 10 mechanical `REVIEW` lines adjudicate as **harmless**.

### Questions 1 to 6

1. **A method or step announced.** No statistical estimator, econometric model, or analytical trick is announced in `prompt.txt` or any of the 12 shipped files. Governing records specify scope, ETL conformation, conditioning sets, and valuation arithmetic only, leaving the statistical modeling completely open:
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 1: `"Scheduled planned-maintenance tickets (PLANNED_MAINTENANCE) are excluded from unplanned P90 restoration accounting per DPP4 quality-path rules. Bulk wholesale Grid Exit Point (GXP) electricity market spot prices and upstream South Island hydro-catchment storage sit outside WCGL's 66/33/11 kV distribution reliability accounting and are excluded."`
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 2 (W1): `"holding feeder baseline conditions, calendar period, and regional wind severity fixed."`
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 2 (W2): `"Semi-monthly thermal outage logs are summed to balanced monthly totals (MWh/month) and paired with latest settled monthly base load (MW) and monthly regional wind severity. For each class, avoided annual unplanned thermal outage energy (MWh/yr) measures the permanent steady-state annual reduction across all 120 substations (12 months/yr) after monthly load adjustments have fully run through the fleet, holding substation baseline conditions and wind severity fixed."`
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 2 (W3): `"reduction in the zone-wide system-level 90th-percentile (P90) unplanned restoration duration (minutes saved, Q_0.90 baseline minus Q_0.90 post-rollout across the full regional distribution of unplanned events, holding baseline circuit overhead exposure and storm gust severity distribution fixed)."`
   - `scada_cutover_notice_fy2024.txt`, lines 12-42: specifies unit conversions (`/1,000` for kWh and kW, `/60` for seconds), ID crosswalk via `wcgl_network_assets.sqlite`, H1+H2 semi-monthly summation, and keeping the highest `revision_no` per `(substation_id, fy_month)`.
2. **Candidates already ranked.** none. All three workstreams appear in numerical order (`W1_Feeder`, `W2_Substation`, `W3_Automation`) beside input operating levers, fleet counts, statutory tariffs, and generic BCR thresholds across `wcgl_amp_fy2029_capital_standard.pdf`, `wcgl_fy2029_workstream_parameters.xlsx`, and `wcgl_network_assets.sqlite`; no file scores or ranks candidates on the funding decision.
3. **A helper-only artifact.** none outright, though `scada_cutover_notice_fy2024.txt` partially reads like a consolidated ETL sheet: its 14 March 2024 OT migration cover story (CanterGrid v2 to GridCore-NZ cutover on 1 April 2024) is plausible, while line 12 (`"Analysts querying multi-year operational extracts..."`), line 29 (naming `wcgl_network_assets.sqlite`), and Sections 3-4 (semi-monthly H1/H2 summation and JSONL `revision_no` deduplication, which are general archive formats rather than April 2024 cutover changes) feel somewhat analyst-facing. It leaks no analytical method or result.
4. **An answer leak.** none. Every figure in `prompt.txt`, `wcgl_amp_fy2029_capital_standard.pdf`, and `wcgl_fy2029_workstream_parameters.xlsx` is a statutory tariff, uniform operating lever, fleet size, capital recovery charge, or tranche hurdle.
5. **A filed sentence read literally.**
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 1: `"Scope covers WCGL's 240 operated 11 kV distribution feeders (120 Plains Rural, 120 Coastal Mixed; closed archive FY2021/22 to FY2025/26, 60 months), 240 operated 33/11 kV zone substations (120 Industrial Baseload, 120 Suburban Mixed; closed archive FY2018/19 to FY2025/26, 96 months), and unplanned contingency restoration across WCGL's 160 regional 66 kV/11 kV circuits (80 Canterbury Plains, 80 Foothills and Coastal; closed archive FY2022/23 to FY2025/26)."` Literal result: fixes the exact six asset populations, closed FY archive windows, and exclusions (`PLANNED_MAINTENANCE`, GXP spot prices, hydro storage).
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 2: `Benefit_1 = (Avoided_MWh_Plains + Avoided_MWh_Coastal) x 0.024 (NZD M/yr); BCR_1 = Benefit_1 / 1.20`; `Benefit_2 = (Avoided_MWh_Industrial + Avoided_MWh_Suburban) x 0.024 (NZD M/yr); BCR_2 = Benefit_2 / 1.20` (permanent steady-state annual reduction across 120 substations x 12 months/yr); `Benefit_3 = (Saved_Min_Plains x 0.088 + Saved_Min_Foothills x 0.080) (NZD M/yr); BCR_3 = Benefit_3 / 1.20` (zone-wide system-level P90 minutes saved). Literal result: converts the six estimated reliability gains deterministically into annual NZD benefits and Base Tranche BCRs.
   - `wcgl_amp_fy2029_capital_standard.pdf`, Sec. 3: `"WCGL's FY2028/29 reliability capital budget is capped at NZD 32.0M, deployed strictly in integer NZD 8.0M tranches (maximum four tranches total). Each workstream qualifies for tranches based on its Base Tranche BCR_k as defined below; eligible tranches are funded in descending order of marginal BCR until the NZD 32.0M cap is reached, and any unallocated balance remains in Contingency Reserve"` (with `DEFER < 1.25`, `BASE TRANCHE [1.25, 2.25)`, `FULL EXPANSION >= 2.25` with expansion marginal BCR `BCR_k x 1.25/2.25`). Literal result: deterministically maps `(BCR_1, BCR_2, BCR_3)` to integer NZD 8.0M workstream allocations and Contingency Reserve.
6. **One thing.** none. No single file, sentence, column, or pattern makes the core task routine. Layer 1 ETL conformation (unit scaling, legacy ID crosswalk, H1+H2 sums, JSONL revisions, `PLANNED_MAINTENANCE` exclusion, ignoring the two excluded distractors) and downstream valuation/tranche allocation follow stated procedures in the PDF and OT notice; each of the three workstream reliability estimates (W1 transfer-load outage response holding feeder, calendar period, and wind fixed; W2 permanent steady-state dynamic load response; W3 zone-wide system-level P90 duration shift) turns genuinely on empirical statistical analysis with no method prescribed.

### Realism and dates

- **Dates:** Internally coherent across all 12 files (`scada_cutover_notice_fy2024.txt` dated `14 March 2024` for `1 April 2024`; operational archives close `2026-03-31` with April 2026 extracts/settlements posted `2026-04-12` to `2026-04-22`; `wcgl_amp_fy2029_capital_standard.pdf` issued `18 May 2026`, effective `1 June 2026`, archive cutoff `30 June 2026`, governing `FY2028/29`).
- **Fixes verified in confirmation pass:** `wcgl_fy2029_workstream_parameters.xlsx` updated to `(Zone-Wide P90 Saved)`; `ambient_temp_c` updated to realistic seasonal Canterbury Celsius (`2.50` to `23.40` C); substation `rated_mva` updated to `45.0` to `75.0` MVA; `ST66.*` circuits carry `voltage_kv = 66`; daily `hvdc_northward_flow_gwh` reconciled across all 3 GXPs.

### REVIEW verdicts

- `1 file names` (`scada_cutover_notice_fy2024.txt`): **harmless** - authentic internal OT SCADA migration notice for the 1 April 2024 cutover; no analytical method or answer is leaked.
- `3 answer figures` (`wcgl_amp_fy2029_capital_standard.pdf`, `8.0` in `NZD 1.20M/yr per NZD 8.0M Base Tranche`): **harmless** - statutory/policy input tranche size (NZD 8.0M per integer tranche out of the NZD 32.0M cap), not a leaked solution figure.
- `4 design-note vocabulary` (`scada_cutover_notice_fy2024.txt`: `substation, restoration, canterbury`): **harmless** - standard utility asset/event nouns and the company name; hints at no analytical move.
- `4 design-note vocabulary` (`wcgl_amp_fy2029_capital_standard.pdf`: `plains, standard, substation, restoration, coastal, circuits`): **harmless** - ordinary regulatory, geographic zone, and grid-asset nouns; hints at no analytical move.
- `4 design-note vocabulary` (`prompt` sentence on capital tranches depending on avoided outage energy or P90 restoration-time savings): **harmless** - plain business framing of the regulatory valuation basis; leaks no statistical method.
- `6 ranking artifacts` (`wcgl_amp_fy2029_capital_standard.pdf`): **harmless** - lists W1, W2, W3 in numerical order beside uniform operating levers, fleet counts, tariffs, and generic BCR thresholds; does not score or rank candidates on the decision question.
- `6 ranking artifacts` (`wcgl_fy2029_workstream_parameters.xlsx`): **harmless** - lists W1, W2, W3 in numerical order beside uniform input levers, asset counts, and statutory DPP4 tariffs (`Zone-Wide P90 Saved` for W3); does not score or rank candidates and contains no econometric method jargon.
- `6 ranking artifacts` (`wcgl_network_assets.sqlite`): **harmless** - contains only operational reference tables (`feeders`, `substations`, `zones`, `scada_cutover_log`) for asset attributes, legacy ID crosswalk, and cutover unit metadata; does not score or rank workstreams.
- `8 column names` (`regional_restoration_tickets_2022_2026.csv`, `ambient_temp_c`): **harmless** - normal utility weather column carrying realistic seasonal Canterbury temperatures in degrees Celsius (2 decimal places); leaks no method or answer.
- `12 describing content` (`scada_cutover_notice_fy2024.txt` mentioning `asset_code, duration_unit, energy_unit, fy_month, load_unit, restoration_duration`): **harmless** - citing legacy vs new field names and unit flags is natural in an OT SCADA migration bulletin and reveals no statistical method or answer.
