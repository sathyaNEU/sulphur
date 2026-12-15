# leak check, task22

**Verdict: REVIEW.** 13 files read, 28 golden figures and 19 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: plains, dynamic, expansion, standard, golden, pooled, restoration, chronological, simultaneous, linear, initial-conditions, missed, coastal, strictly, stage-, collider-confounder, sequential, backlog, positive, tickets, exogenous, wooldridge, unobserved, two-stage, circuits

## 1 file names (REVIEW 1)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: golden figure 8.0 appears: ...lized DPP4 capital charge = NZD 1.20M/yr per NZD 8.0M Base Tranche, representing a 15.0% capital recov...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: 3 of 25 stump-paragraph terms appear (restoration, strictly, tickets); read whether the document names the move
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: 9 of 25 stump-paragraph terms appear (plains, expansion, standard, restoration, coastal, strictly); read whether the document names the move

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: names 8 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `wcgl_fy2029_workstream_parameters.xlsx`: names 6 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `wcgl_network_assets.sqlite`: names 5 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 2)
- **REVIEW** `feeder_control_switching_log_2021_2026.csv`: columns a generator names and an organisation does not: switch_device_id
- **REVIEW** `regional_restoration_tickets_2022_2026.csv`: columns a generator names and an organisation does not: ambient_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: names 7 column(s) of the data files verbatim (asset_code, bay_code, duration_unit, energy_unit, fy_year, load_unit): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Verdict: `CLEAN`**

All 13 files in `target/`, `prompt.txt`, and the four plain-text helper dumps inside `/tmp/task22_sf11_leak/` were read in strict isolation. Neither the newly added 13th file (`feeder_control_switching_log_2021_2026.csv`) nor the updated `scada_cutover_notice_fy2024.txt` announces any statistical method, econometric estimator, or analytical trap; both function cleanly as authentic Waitaki-Canterbury Grid Lines Ltd operational records. All 10 `leak.py` REVIEW lines are `harmless`.

### Questions 1 to 6

1. **A method or step announced.** No statistical estimator, econometric strategy, causal identification move, or analytical trap is announced anywhere in the pack (including in `feeder_control_switching_log_2021_2026.csv` and `scada_cutover_notice_fy2024.txt`). Two governing/OT records explicitly state scope populations, archive windows, regulatory exclusions, ETL conformation steps, target counterfactual definitions, valuation formulas, and tranche allocation rules:
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 1): `"Scope covers WCGL's 240 operated 11 kV distribution feeders (120 Plains Rural, 120 Coastal Mixed; closed archive FY2021/22 to FY2025/26, 60 months), 6,000 operated 33/11 kV zone-substation transformer bays (3,000 Industrial Baseload, 3,000 Suburban Mixed; closed archive FY2019/20 to FY2025/26, 7 financial years), and unplanned contingency restoration across WCGL's 160 regional 66 kV/11 kV circuits (80 Canterbury Plains, 80 Foothills and Coastal; closed archive FY2022/23 to FY2025/26). Scheduled planned-maintenance tickets (PLANNED_MAINTENANCE) are excluded from unplanned restoration accounting per DPP4 quality-path rules. Bulk wholesale Grid Exit Point (GXP) electricity market spot prices and upstream South Island hydro-catchment storage sit outside WCGL's 66/33/11 kV distribution reliability accounting and are excluded. All pre-1 April 2024 CanterGrid v2 records must be conformed to canonical identifiers, MWh, MW, minutes, and latest settled peak-load revisions per Change Notice CHG-2024-0401-GCNZ."`
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 2): states the business/DPP4 target estimand and benefit/BCR formula for each workstream (`Benefit_1 = (Avoided_MWh_Plains + Avoided_MWh_Coastal) x 0.024 (NZD M/yr); BCR_1 = Benefit_1 / 1.20`; `Benefit_2 = (Avoided_MWh_Industrial + Avoided_MWh_Suburban) x 0.024 (NZD M/yr); BCR_2 = Benefit_2 / 1.20`; `Benefit_3 = (Saved_Min_Plains x 0.0298 + Saved_Min_Foothills x 0.0284) (NZD M/yr); BCR_3 = Benefit_3 / 1.20`) without naming any statistical estimation method.
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 3): `"WCGL's FY2028/29 reliability capital budget is capped at NZD 32.0M, deployed strictly in integer NZD 8.0M tranches (maximum four tranches total). Each workstream qualifies for tranches based on its Base Tranche BCR_k as defined below; eligible tranches are funded in descending order of marginal BCR until the NZD 32.0M cap is reached, and any unallocated balance remains in Contingency Reserve"` (with tiers `DEFER: BCR_k < 1.25`, `BASE TRANCHE: 1.25 <= BCR_k < 2.25`, `FULL EXPANSION: BCR_k >= 2.25` at `55.56%` marginal productivity).
   - `scada_cutover_notice_fy2024.txt` (lines 9 to 38): `"Effective 00:00 NZDT on 1 April 2024 (start of FY2024/25), Waitaki-Canterbury Grid Lines Ltd transitions all 11 kV feeder historians and feeder switching logs, 33/11 kV transformer-bay thermal trip logs, annual bay peak-load settlement journals, and regional restoration dispatch logging from CanterGrid v2 to the GridCore-NZ enterprise platform."` (divide pre-1 April 2024 `kWh` and `kW` by 1,000, divide `seconds` by 60 while `_min` milestone columns remain in minutes, map `CG2-F*` and `CG2-B*` through `wcgl_network_assets.sqlite`, and take strictly the highest `revision_no` per `(bay_id, fy_year)`). `feeder_control_switching_log_2021_2026.csv` is neither singled out by filename nor tied to any analytical instruction.
2. **Candidates already ranked.** `none`.
3. **A helper-only artifact.** `none`. Every file in `target/` has a clear utility or sector purpose across all 13 files.
4. **An answer leak.** `none`. No estimated avoided MWh, minutes saved, annualized benefit, Base BCR, tranche allocation, or Contingency Reserve amount appears anywhere in the pack.
5. **A filed sentence read literally.** `wcgl_amp_fy2029_capital_standard.pdf` Sections 1 to 3 and `scada_cutover_notice_fy2024.txt` Sections 1 to 3 literally pin populations, archive windows, `PLANNED_MAINTENANCE` and bulk-market exclusions, 1 April 2024 unit/crosswalk/revision conformation, target estimands, valuation tariffs, and integer NZD 8.0M tranche funding without naming or fixing any statistical estimator.
6. **One thing.** `none`. No single file, sentence, column, or pattern makes most of the prompt routine. In `feeder_control_switching_log_2021_2026.csv`, noticing that `UNPLANNED_OUTAGE_LOAD_CURTAILMENT` events drop transfer load while `PLANNED_TIE_RECONFIGURATION` shifts around zero documents operational curtailment without supplying any formula or direct shortcut to the causal slope; W2 dynamic state dependence and W3 sequential two-stage backlog feedback likewise turn purely on unannounced statistical identification.

### Realism and dates

- **Date ceiling (`<= 2026-06-30`):** Clean across all 13 files (operational archives end `2026-03-31`, settlement postings through `2026-04-17T23:22:00Z`, extracts stamped `2026-04-12` to `2026-04-22`, OT notice `14 March 2024`, AMP standard `18 May 2026` effective `1 June 2026` cutoff `30 June 2026`).
- **Newly added `feeder_control_switching_log_2021_2026.csv`:** High operational realism using authentic NZ EDB 11 kV switchgear codes (`RCL`, `LBS`, `ABSW`) matched to district codes and preserving the same physical `switch_device_id` across the 1 April 2024 `CG2-F*` / `kW` -> canonical / `MW` transition.
- **Minor non-blocking realism observations (no leak, no determinism impact):** UTC-midnight vs NZDT cutover alignment on three 31 March 2024 switching rows (100% internally consistent across `fy_month`, `asset_code`, `load_unit`, and `scada_system`), `0.90 MW` lower drop clamp on a few curtailment rows, stylized fleet/load scaling, station-level weather dispersion, and staggered April 2026 export dates.

### REVIEW verdicts

- `## 1 file names` - `scada_cutover_notice_fy2024.txt`: **harmless** - Authentic pre-cutover OT engineering notice (`CHG-2024-0401-GCNZ`) governing unit scaling, legacy crosswalks, and settlement revisions with zero analytical hints.
- `## 3 answer figures in the pack` - `wcgl_amp_fy2029_capital_standard.pdf` (`8.0`): **harmless** - Statutory integer capital tranche size (`NZD 8.0M`) under the `NZD 32.0M` budget cap, not a solved allocation.
- `## 4 design-note vocabulary` - `scada_cutover_notice_fy2024.txt` (`restoration`, `strictly`, `tickets`): **harmless** - Ordinary operational terms for dispatch tickets and max-revision accounting.
- `## 4 design-note vocabulary` - `wcgl_amp_fy2029_capital_standard.pdf` (`plains`, `expansion`, `standard`, `restoration`, `coastal`, `strictly`): **harmless** - Ordinary territory names, governance header, funding tier, and integer-tranche cap wording.
- `## 6 ranking artifacts` - `wcgl_amp_fy2029_capital_standard.pdf`, `wcgl_fy2029_workstream_parameters.xlsx`, `wcgl_network_assets.sqlite`: **harmless** - Exogenous inputs, asset inventory, and statutory DPP4 tariffs with zero rankings or modeled outputs.
- `## 8 column names` - `feeder_control_switching_log_2021_2026.csv` (`switch_device_id`): **harmless** - Standard utility DMS/control-room field identifier recording the physical 11 kV switch operated (`RCL`, `LBS`, `ABSW`).
- `## 8 column names` - `regional_restoration_tickets_2022_2026.csv` (`ambient_temp_c`): **harmless** - Standard dispatch-ticket seasonal ambient air temperature in degrees Celsius.
- `## 12 describing content` - `scada_cutover_notice_fy2024.txt`: **harmless** - Organisational OT migration change notice governing routine SCADA field conformation with zero analytical instructions or method leaks.

