# leak check, ag_task6

**Verdict: REVIEW.** 13 files read, 94 golden figures and 45 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: backup-dx, tenant, jurong-w, missed, tariff, chiller, subbills, tuas-sth, tamp-waf, pooled, singapore, subbill, shortcut, staggered, gazetted, noncompliance, central, rebound, pung-dig, schedule, two-sided, meters, split-half, elevated-pressure, variant

## 1 file names (REVIEW 1)
- **REVIEW** `loop_bypass_valve_inspections_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `sipa_cooling_program_board_memo_2027.pdf`: carries 5 of 5 distinctive words of the committed call: 'Full Portfolio 2027 Annual Net Utility Savings of SGD 28.00 M'

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `district_cooling_network_ops_note.pdf`: 9 of 25 stump-paragraph terms appear (tenant, chiller, subbills, singapore, subbill, staggered); read whether the document names the move
- **REVIEW** `loop_bypass_valve_inspections_2026.txt`: 4 of 25 stump-paragraph terms appear (jurong-w, tuas-sth, tamp-waf, pung-dig); read whether the document names the move
- **REVIEW** `sipa_cooling_program_board_memo_2027.pdf`: 11 of 25 stump-paragraph terms appear (tenant, jurong-w, tariff, chiller, tuas-sth, tamp-waf); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `sipa_2027_tariff_and_dr_schedule.xlsx`: names 11 of 45 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `sipa_cooling_program_board_memo_2027.pdf`: names 11 of 45 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `estate_code_crosswalk.csv`: names 11 of 45 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Verdict:** `CLEAR` (all 14 shipped files inspected; zero answer leaks, zero method announcements, zero Gate G ranking artifacts, zero helper-only artifacts, zero hidden sheets, zero post-`2027-01-19` dates; all 4 mechanical REVIEW items adjudicated `harmless`).

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation method (no IV/2SLS/Wald procedure, no hydraulic threshold or functional form, no 14-day subbill deconvolution regression) is announced. Governing business definitions and Layer 1 conventions appear in:
   - `sipa_cooling_program_board_memo_2027.pdf`, Section 1.1: "Annual net utility savings equal: (a) full-rollout district chilled-water commodity savings across each estate's active metered tenants at the gazetted commodity tariff, minus (b) total full-deployment central chiller plant bypass electricity penalty above zero-bypass operating baseline applied to baseline annual central plant chilled-water output at the gazetted plant electricity tariff, plus (c) net annual coincident-peak electricity demand savings across 12 months on registered 2027 EMA peak curtailment capacity (RT), reflecting central chiller substation peak reduction net of tenant backup DX electricity draw over the daily EMA peak window, priced at the gazetted EMA demand and interruptible-load capacity rate."
   - `sipa_cooling_program_board_memo_2027.pdf`, Section 2.1: "All valuations rest on gazetted 2027 schedule terms rather than preliminary 2026 working drafts, with pre-2026 park identifiers reconciled to current estate codes and all metered electric energy expressed consistently in kWh across consistent calendar dates."
   - `district_cooling_network_ops_note.pdf`, Section 2: "industrial tenants' rooftop supplemental direct-expansion (DX) backup chillers are separately sub-metered on staggered 14-day billing cycles starting in mid-January (with early-year Woodlands and Changi subbills recorded in MWh prior to a meter-unit standardization update)." (Already tagged explicitly in the `elec_unit` column; hygiene context only.)
   - `grant_lottery_enrolment_log_2026.csv` (filename): Uses "lottery" in the file name while `district_cooling_network_ops_note.pdf` Section 1 refers only to "a phased priority grant queue", signalling randomized assignment (institutional context rather than a method announcement).
2. **Candidates already ranked (Gate G).** none. (`sipa_2027_tariff_and_dr_schedule.xlsx` lists estates in standard estate-ID order matching `estate_code_crosswalk.csv`, with input tariffs, tenant counts, and registered EMA curtailment RT only; no savings figures, scores, or tier calls.)
3. **A helper-only artifact.** none. All 13 shipped files in `target/` serve plausible SIPA investment-review, engineering, tariff, billing, telemetry, or distractor roles (`rooftop_solar_lease_notice_2026.pdf`, `tuas_port_gate_volumes_2026.csv`, `industrial_shuttle_bus_logs_2026.xlsx`).
4. **An answer leak.** none. (No answer figures or tier calls appear in any file. Both `prompt.txt` and `sipa_cooling_program_board_memo_2027.pdf` Section 2.2 specify "the Woodlands plus Changi minus Tuas South bypass plant electricity penalty spread", which names a required contrast aligning with the two high-dp estates vs a low-dp estate without leaking any figure or rollout tier.)
5. **A filed sentence read literally.**
   - `sipa_cooling_program_board_memo_2027.pdf`, Section 1.1: "Each of the seven Straits Industrial Park estates (JURONG-W, TUAS-STH, WOODL-IND, CHANG-BIZ, PUNG-DIG, TAMP-WAF, SELET-AERO) is evaluated for full 2027 estate-wide deployment (complete tenant valve adoption and full active balancing dispatch) on annual net utility savings in SGD millions per year under the gazetted 2027 industrial tariff schedule (sipa_2027_tariff_and_dr_schedule.xlsx)." -> Fixes the 7-estate population, 100% adoption and full balancing dispatch counterfactual, SGD M/yr reporting unit, and gazetted 2027 tariff basis.
   - `sipa_cooling_program_board_memo_2027.pdf`, Section 1.1: "Annual net utility savings equal: (a) full-rollout district chilled-water commodity savings across each estate's active metered tenants at the gazetted commodity tariff, minus (b) total full-deployment central chiller plant bypass electricity penalty above zero-bypass operating baseline applied to baseline annual central plant chilled-water output at the gazetted plant electricity tariff, plus (c) net annual coincident-peak electricity demand savings across 12 months on registered 2027 EMA peak curtailment capacity (RT), reflecting central chiller substation peak reduction net of tenant backup DX electricity draw over the daily EMA peak window, priced at the gazetted EMA demand and interruptible-load capacity rate." -> Fixes the exact three-stream accounting identity `(a) - (b) + (c)`, tenant population (active metered tenants matching `tenants_2027` in the `GAZETTED` schedule), zero-bypass baseline applied to baseline annual central plant RT-hr output, and 12-month EMA peak demand valuation net of tenant DX backup draw.
   - `sipa_cooling_program_board_memo_2027.pdf`, Section 1.2: "Estates are assigned independently to 2027 rollout tiers using inclusive lower hurdles: Full Estate Expansion SGD 4.50 M or more; Targeted Sub-Loop Pilot SGD 2.50 M to under SGD 4.50 M; Hold at Current Tariff Under SGD 2.50 M." -> Fixes independent estate tier cutoffs at `>= 4.50`, `[2.50, 4.50)`, and `< 2.50` SGD M/yr.
   - `sipa_cooling_program_board_memo_2027.pdf`, Section 2.1: "All valuations rest on gazetted 2027 schedule terms rather than preliminary 2026 working drafts, with pre-2026 park identifiers reconciled to current estate codes and all metered electric energy expressed consistently in kWh across consistent calendar dates." -> Excludes the 3 `DRAFT_2026` rows in `sipa_2027_tariff_and_dr_schedule.xlsx` and pins crosswalk reconciliation, kWh standardization, and unified date parsing.
   - `district_cooling_network_ops_note.pdf`, Section 2: "Under Singapore's EMA demand-response dispatch schedule, afternoon chilled-water curtailment events operate across the daily four-hour peak window from 14:00 to 18:00 SGT, logged as average curtailed cooling load in refrigeration tons (RT)." -> Fixes the 4-hour daily peak window for converting curtailed RT and backup DX energy into coincident-peak kW/RT.
6. **One thing, and realism.** No single file, sentence, column, or planted defect makes the prompt routine. The valuation turns on three independent empirical analyses: (a) estimating the causal per-tenant chilled-water savings under two-sided grant noncompliance across 52 weeks (`estate_chilled_water_meters_2025_2026.csv` + `grant_lottery_enrolment_log_2026.csv`), (b) modeling the central-plant bypass electricity penalty across differing loop differential pressure regimes (`chiller_plant_daily_dispatch_2026.csv` + `loop_bypass_valve_inspections_2026.txt`), and (c) estimating net coincident-peak kW/RT combining daily central substation peak reduction (`chiller_plant_daily_dispatch_2026.csv` + `estate_curtailment_events_2026.csv`) with tenant backup DX draw from 14-day aggregated subbills (`tenant_electric_subbills_2026.csv`). Data-hygiene differences (3 `DRAFT_2026` tariff rows, legacy estate codes, MWh subbill rows, mixed dates) are routine preprocessing rather than deciding catches. Realism tells are listed below.

### Realism and dates

- **Dates vs setting (`2027-01-19`):** No out-of-setting dates across all 14 files (`2027-01-19`, `2027-01-16`, `2027-01-13` on PDFs; `2025-07-07` through `2026-12-31` in CSV/TXT/shuttle logs; forward 2027 tariff schedule in `sipa_2027_tariff_and_dr_schedule.xlsx`).
- **Synthetic bounded-walk pattern in `active_valve_dispatch_share`** (`chiller_plant_daily_dispatch_2026.csv`, duplicated in `loop_bypass_valve_inspections_2026.txt`): All 7 estates start on `2026-01-01` at exact `0.22000`; all hard-clip at exact `0.06000` and `0.96000` producing flat plateaus (notably `TAMP-WAF` stuck at `0.06000` for 25 consecutive days `2026-04-05` to `2026-04-29`, and `TUAS-STH` for 11 straight days `2026-01-09` to `2026-01-19`); and single-day swings reach `-0.627` (`SELET-AERO` `2026-04-11` to `2026-04-12`) and `+0.515` (`JURONG-W` `2026-02-01` to `2026-02-02`).
- **Contradictory seasonal phase in ambient wet-bulb temperatures across Jan-Jun 2026:** `estate_chilled_water_meters_2025_2026.csv` (`weekly_wetbulb_c`, identical across all 7 estates) peaks in Dec (`28.02 C`) and troughs in May-Jun (`23.77 C` on `2026-05-25`), whereas `chiller_plant_daily_dispatch_2026.csv` (`ambient_wetbulb_c`) has the opposite (Singapore-realistic) phase: coolest in Jan/Dec (~`24.5 C`) and warmest in May-Jun (~`27.3 C`), creating a ~`3.5 C` contradiction on the same estate and week (`JURONG-W`, week of `2026-05-25`). Likewise, `tenant_electric_subbills_2026.csv` (`backup_dx_elec`) peaks in Dec-Jan and troughs ~35% lower in June across all 7 estates.
- **Identical `400.000`-`7500.000` RT curtailment clipping vs estate capacities** (`estate_curtailment_events_2026.csv` vs `sipa_2027_tariff_and_dr_schedule.xlsx`): All 7 estates hit the exact same `7500.000` RT ceiling repeatedly across all 365 days including holidays (`01/01/2026`, `2026-12-25`), even though `SELET-AERO` has only `3,400 RT` registered 2027 EMA curtailment capacity (and ~7,300 RT 24-hr mean cooling load) while `TAMP-WAF` has `8,400 RT` registered capacity.
- **Field inspection log artificialities** (`loop_bypass_valve_inspections_2026.txt`): Exactly `260` rows per estate for all 7 estates (`BPV-0001`..`BPV-0260` `JURONG-W`, etc., numbered by estate block rather than chronologically), includes public holidays (`2026-01-01` on 6 estates, `2026-12-25` on 4 estates) and weekends, and reproduces the exact 5-decimal SCADA `active_valve_dispatch_share`.
- **Minor workbook/narrative tells:** `sipa_2027_tariff_and_dr_schedule.xlsx` includes `DRAFT_2026` rows for only 3 of the 7 estates inside the `Gazetted_2027_Schedule` sheet (scaled by exact `0.78` on `registered_ema_curtail_rt` and `0.80` on `peak_demand_sgd_kw_mo`). `grant_lottery_enrolment_log_2026.csv` issues `wave_notice_date` uniformly across `2025-12-15` to `2025-12-28` including weekends and Christmas Day (`2025-12-25`), uses `"lottery"` in its filename vs `"priority grant queue"` in `district_cooling_network_ops_note.pdf`, and maps to a clean uniform `2026-01-05` `PRE_GRANT`/`POST_GRANT` cutover. `tenant_electric_subbills_2026.csv` uses identical 14-day dates across all 7 estates (`2026-01-12` to `2026-12-27`), vs `"staggered 14-day billing cycles"` in the ops note.

### REVIEW verdicts

- `loop_bypass_valve_inspections_2026.txt`: **harmless** -- Operational Utilities Engineering field inspection log of distribution loop bypass relief valves; contains only noisy observational telemetry with no method announcements, thresholds, rankings, or answer figures.
- `sipa_cooling_program_board_memo_2027.pdf` (domain words): **harmless** -- SIPA Investment Review Circular defining the 2027 rollout tiers, three-stream utility accounting basis, governing register conventions, and deliverable scope; all Pass 1 leak phrases removed.
- `district_cooling_network_ops_note.pdf` (domain words): **harmless** -- Utilities Engineering Division metering and pilot operations note documenting grant rollout, plant telemetry, EMA peak window (`14:00`-`18:00` SGT), and tenant DX sub-metering (including the Woodlands/Changi MWh unit history); all Pass 1 leak phrases removed and no estimation method announced.
- `sipa_2027_tariff_and_dr_schedule.xlsx` (estate schedules): **harmless** -- Official single-sheet (`Gazetted_2027_Schedule`, visible) tariff and EMA DR capacity schedule supplying input rates, tenant counts, and registered curtailment RT for all 7 estates (plus 3 superseded `DRAFT_2026` rows explicitly excluded by Memo Section 2.1); zero hidden sheets, zero helper columns, no rankings or answer leaks.
