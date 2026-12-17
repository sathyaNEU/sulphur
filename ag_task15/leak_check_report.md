# leak check, ag_task15

**Verdict: REVIEW.** 14 files read, 63 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: overflow, unreachable, missed, golden, save-desk, baseline, variance, single, rigorous, standard, cutoff, workspaces, replay, reflex, counterfactual, telemetry, pre-cutoff, balance, flagged-day, posterior, recommendation, workspace, metering, dropping, ndjson

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `cairndesk_fy27_retention_operating_plan.pdf`: 8 of 25 stump-paragraph terms appear (save-desk, baseline, single, standard, workspaces, telemetry); read whether the document names the move

## 6 ranking artifacts (REVIEW 2)
- **REVIEW** `cairndesk_fy27_retention_operating_plan.pdf`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `fy2027_package_tiers_and_arr_book.xlsx`: names 5 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No file announces a statistical estimator, adjustment formula, or analytical solution step. `cairndesk_fy27_retention_operating_plan.pdf` defines the commercial valuation identity, populations, windows, input feed, and operational queue mechanics:
   - Section 1: *"Finance and Product Operations adopt the single tier maximizing expected FY2027 Net Economic Value (expected incremental retained ARR minus annual operating cost), evaluated under the planning identity: Net Economic Value(K) = Vulnerable FY2027 ARR x Renewal Lift per Completed Contact x (q_K x Capture(tau_K)) - Cost_K"*
   - Section 2: *"The in-scope renewal book consists of every active Mid-Market and Enterprise workspace scheduled for annual renewal during FY2027 in the commercial renewal book workbook, with zero account exclusions. A workspace is classified as vulnerable when its underlying weekly active-seat utilization rate lies strictly below 55.0% of licensed seats."* and *"Calendar weeks absent from the metering extract represent unmonitored audit weeks rather than zero-usage weeks. Pre-July v2 metering records express weekly utilization as a decimal proportion (0.00 to 1.00), whereas July-onward v3 metering records express weekly utilization in percentage points (0.00 to 100.00)."*
   - Section 3: *"The unit of intervention priced in Section 1 is one completed live Save-Desk rescue session (disposition CONTACTED_RESCUE_COMPLETE). The target outcome is confirmed 12-month contract renewal recorded in the corporate billing renewal ledger across the historical operating archive from January 2024 through October 2026."* Also states the operational queue rules (without naming an estimator or comparison): *"Save-Desk pods staff fixed daily shift capacities recorded in the shift calendar. Tickets enter the daily Save-Desk queue in arrival order independent of account health, and pods process queued tickets strictly in FIFO arrival sequence until daily shift capacity expires. Queued tickets receive operational dispositions reflecting whether a live rescue session completed, whether the workspace's administrative contact could not be reached, whether the ticket remained unworked when daily shift capacity expired, or whether a pod manually deferred a visibly healthy account during slack-day triage."*
   - Section 4: *"PulseGuard monitors daily workspace workflow engagement across enrolled production accounts after an initial 20-business-day baseline warm-up period."* and *"A documented severe churn spiral from the 2026 incident register is counted as captured under a candidate dial tau_K if PulseGuard fires at least one alert at threshold -tau_K for that workspace on any business day within its dated 11-business-day spiral window (from onset date through collapse date inclusive). Candidate tier capture rates are evaluated on the live production telemetry intake feed rather than downstream operations triage adjustments."*

2. **Candidates already ranked.** none

3. **A helper-only artifact.** none (All 14 files represent plausible CairnDesk operational records, schedules, databases, logs, or policy documents; no README, data dictionary, or solver-only guide is shipped.)

4. **An answer leak.** none (Section 1's *"e.g., 0.0500 for +5.00 percentage points"* is explicitly a unit-formatting illustration, and Section 5 / `Package_Tiers` list only commercial catalog inputs.)

5. **A filed sentence read literally.**
   - `cairndesk_fy27_retention_operating_plan.pdf`, Section 1: *"Net Economic Value(K) = Vulnerable FY2027 ARR x Renewal Lift per Completed Contact x (q_K x Capture(tau_K)) - Cost_K"* and *"No secondary discount rates, multi-year compounding, or ad-hoc multipliers apply. Exact ties are broken in favor of lower annual operating cost."* - Literal result: fixes expected FY2027 retained ARR to `Vulnerable FY2027 ARR * overall_lift * q_K * Capture(tau_K)` and net surplus to that value minus `Cost_K` across `Tier_A` through `Tier_E`, with lower annual cost breaking exact ties.
   - `cairndesk_fy27_retention_operating_plan.pdf`, Section 2: *"The in-scope renewal book consists of every active Mid-Market and Enterprise workspace scheduled for annual renewal during FY2027 in the commercial renewal book workbook, with zero account exclusions. A workspace is classified as vulnerable when its underlying weekly active-seat utilization rate lies strictly below 55.0% of licensed seats."* and *"Calendar weeks absent from the metering extract represent unmonitored audit weeks rather than zero-usage weeks."* - Literal result: fixes the book population to all 900 rows in `FY2027_Renewal_Book` (no exclusions, no zero-imputation for missing weeks) evaluated at strict `< 55.0%` underlying utilization after unifying `v2_ratio` and `v3_pct`.
   - `cairndesk_fy27_retention_operating_plan.pdf`, Section 3: *"The unit of intervention priced in Section 1 is one completed live Save-Desk rescue session (disposition CONTACTED_RESCUE_COMPLETE). The target outcome is confirmed 12-month contract renewal recorded in the corporate billing renewal ledger across the historical operating archive from January 2024 through October 2026."* - Literal result: fixes the treatment unit to completed live rescues (`CONTACTED_RESCUE_COMPLETE`), the outcome to `renewed_12m` in `billing_renewal_outcomes.db`, and the window to Jan 2024 through Oct 2026 (overall lift enters Section 1; Mid-Market and Enterprise lifts are reported alongside).
   - `cairndesk_fy27_retention_operating_plan.pdf`, Section 4: *"A documented severe churn spiral from the 2026 incident register is counted as captured under a candidate dial tau_K if PulseGuard fires at least one alert at threshold -tau_K for that workspace on any business day within its dated 11-business-day spiral window (from onset date through collapse date inclusive). Candidate tier capture rates are evaluated on the live production telemetry intake feed rather than downstream operations triage adjustments."* - Literal result: fixes the denominator to the 150 incidents in `severe_churn_incidents_2026.csv`, defines capture as `>= 1` alert at `-tau_K` on `[onset_date, collapse_date]` inclusive post-warmup, and selects `workspace_telemetry_daily_2026.csv` over `telemetry_post_triage_cleaned.csv`.

6. **One thing.** none - no single field, sentence, or file collapses the prompt into routine work. Every core ask turns on distinct upstream analysis rather than a single lookup or planted shortcut:
   - *Vulnerable FY2027 renewal book:* Schema harmonization (`v2_ratio` vs `v3_pct`) and ignoring unmonitored weeks are stated definitions, but estimating expected vulnerable count and ARR on underlying weekly utilization from small, unequal weekly samples turns on statistical modeling of measurement noise vs latent utilization.
   - *Renewal lift per completed Save-Desk contact:* Section 3 describes the operational independence of queue arrival order, the FIFO shift-capacity cutoff, and slack-day manual deferral of healthy accounts without naming a statistical estimator; recovering the causal lift per completed contact turns on econometric/causal estimation rather than raw or naive group comparisons.
   - *Severe churn capture rates:* Section 4 specifies the warm-up length, spiral window, and live intake feed, but does not state PulseGuard's internal baseline update mechanics; recovering counterfactual capture across candidate dials `tau_K != 1.85` turns on reverse-engineering the engine's adaptive state update from `alert_engine_audit_2026.ndjson` (including baseline freezing on alerted days) and simulating each dial on `workspace_telemetry_daily_2026.csv`.
   - *Tier recommendation and RevOps CSV:* Arithmetic application of Section 1's identity once the three independent analytical components are estimated.

### Realism and dates

- **Dates and cutoff consistency:** All historical records and pull dates (`2026-12-23` through `2026-12-30`) fall on or before the policy anchor (`Effective As Of: 31 December 2026`; approved `29 December 2026`), and `FY2027_Renewal_Book` appropriately lists planned `2027-01` through `2027-12` renewals.
- **Warm-up lookahead:** None. Spot checks of `alert_engine_audit_2026.ndjson` across Days 1 to 3 and the Day 20 to 21 transition (`WARMUP` to `MONITORING`) confirm strictly causal baseline accumulation (`logged_baseline_sd = null` on Day 1, floored at `2.0` from Day 2, `logged_z_score = null` throughout `WARMUP`, Day 21 scored against Day 20's cumulative mean/SD). `ts_ms` matches the 180 weekdays (`2026-04-17` through `2026-12-24`) in both telemetry CSVs.
- **Naming, sorting, distractors, and template leftovers:** No outcome-sorted tables and no template leftovers. Account IDs appear in shuffled order (`FY2027_Renewal_Book`, `seat_agent_v3_rollout_dates.json`, and the 360-account telemetry/audit files). All three unlabelled distractors (`feature_flag_rollouts_2026.json`, `marketing_web_funnel_2026.tsv`, `nps_quarterly_verbatims_2026.csv`) are coherent for CairnDesk and leak-free.

### REVIEW verdicts

- Sweep 4 (`cairndesk_fy27_retention_operating_plan.pdf`, main-thread review): **harmless** - The six matched words (`save-desk`, `baseline`, `single`, `standard`, `workspaces`, `telemetry`) are ordinary CairnDesk institutional nouns and operational scope terms (`Save-Desk` pod name, `baseline` warm-up, `single` tier commitment, selection `standard`, active `workspaces`, live `telemetry` intake). Zero statistical methods, estimators, or analytical moves are named.
- Sweep 6 (`cairndesk_fy27_retention_operating_plan.pdf`, isolated leak-reader): **harmless** - Internal FY2027 operating policy (`CD-OPS-2027-04`) whose Section 5 ("Commercial Tier Summary Reference") lists the five candidate packages (`Tier_A` through `Tier_E`) solely with contractual input parameters (alert dial `tau`, coverage factor `q`, annual cost, target SLA) required for Finance/RevOps budgeting. Confirmed it does not score, compare, or rank candidates on the decision question (alert dials are non-monotonic across the catalog order).
- Sweep 6 (`fy2027_package_tiers_and_arr_book.xlsx`, isolated leak-reader): **harmless** - Finance/RevOps commercial schedule workbook containing the same five candidate tier definitions on `Package_Tiers` alongside the 900-account `FY2027_Renewal_Book`. Confirmed both sheets are visible with zero comments, zero ranking/scoring columns, and no capture rates, retained ARR, or net surplus calculations.
