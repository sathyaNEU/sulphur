# leak check, ag_task4

**Verdict: REVIEW.** 12 files read, 99 golden figures and 36 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, slippage, battery, tariff, telemetry, shortcut, schedule, channel, municipal, winter, substation, commissioning, end-of-cycle, clock-hour, right-censored, gothenburg, late-phase, pooled, independent, native-unit, non-card, all-channel, variant, method, family

## 3 answer figures in the pack (REVIEW 7)
- **REVIEW** `fleet_battery_telemetry_2026.csv`: golden figure 15.532 appears: ...026-117216,2026-06-02,ANGE-05,EB-ANGE-122,31.2550,15.532,4.8444,79.8247 TEL-2026-114706,2026-05-02,ANGE-05...
- **REVIEW** `fleet_battery_telemetry_2026.csv`: golden figure 15.636 appears: ...2026-116691,2026-08-01,ANGE-05,EB-ANGE-104,7.1205,15.636,4.4819,89.1141 TEL-2026-105782,2026-11-02,LIND-02...
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: golden figure 25.0 appears: ...inclusive lower thresholds; funded corridors (SEK 25.0 M or more) share the fixed SEK 420 M capital env...
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: golden figure 42.0 appears: ...location Action Full Depot & E-Bus Conversion SEK 42.0 M or more Proportional share of SEK 420 M (full d...
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: golden figure 0.0 appears: ...elief Value, while Deferred corridors receive SEK 0.0 M in 2027: Funding Tier 2027 Relief Value 2027 Ca...
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: golden figure 4.1 appears: ...iers and Proportional Capital Envelope Allocation 4.1 Corridors are classified independently using incl...
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: carries 4 of 5 distinctive words of the committed call: 'Total Network 2027 Annualized Electrification Relief Value of SEK 265.01 M'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: 11 of 25 stump-paragraph terms appear (slippage, battery, channel, municipal, winter, substation); read whether the document names the move
- **REVIEW** `kmma_electrification_board_brief_2027.pdf`: 9 of 25 stump-paragraph terms appear (battery, tariff, telemetry, channel, municipal, substation); read whether the document names the move

## 6 ranking artifacts (REVIEW 3, INFO 1)
- **REVIEW** `capital_works_schedule_2027.xlsx`: names 8 of 36 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `kmma_capital_allocation_standard_2027.pdf`: names 9 of 36 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `kmma_electrification_board_brief_2027.pdf`: names 7 of 36 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `corridor_code_crosswalk.csv`: names 4 of 36 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 4)
- **REVIEW** `capital_works_schedule_2027.xlsx`: columns a generator names and an organisation does not: heritage_permit_flag, high_voltage_tier_flag
- **REVIEW** `daily_fare_channel_boardings_2026.csv`: columns a generator names and an organisation does not: pilot_active_flag
- **REVIEW** `fleet_battery_telemetry_2026.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `municipal_substation_works_2021_2026.csv`: columns a generator names and an organisation does not: heritage_permit_flag, high_voltage_tier_flag, completed_flag

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Verdict: CLEAR** (Pass 2 isolated `leak-reader` re-verification on `/tmp/leak-ag_task4/` after fixing Pass 1 Section 5.1 wording; `prompt.txt` MD5 `fb45284d4bb9033b1883f76856de8a26`, `target.zip` MD5 `dd3b352fea861c35bf5dd56fd7618822`, `FIX_NOW: none`).

- **No method or step announced:** Pass 2 removed `"channel-elasticity specifications"` from Standard `KMMA-CAP-2027` Section 5.1, restored the bold `5. Sensitivity Reporting and Cohort Totals` heading, sealed Section 2.1 (`"uncapped energy-equivalent"`), tightened Section 2.2 cutoff wording, fixed `"Valuation Date"` and `"Head of Capital Analytics"`, and replaced `"four municipal operations records"` in the Board Brief Section 3 with `"municipal operations archives including:"`. Both rebuilt PDFs render cleanly on a single page with zero method naming.
- **No Gate G ranking artifact:** All tables list corridors strictly in Corridor ID order (`HAGA-01` through `TORSL-07`) with physical attributes, raw engineering/budget inputs, or static policy thresholds only.
- **No answer leak:** Zero computed relief values, stream totals, network totals, capital allocation shares, or tier designations appear anywhere in `prompt.txt` or `target/`.
- **All 16 mechanical REVIEW lines adjudicated `harmless`:** Sweep 3 telemetry float coincidences (`15.636`, `15.532`) and static policy cutoffs/labels (`42.0`, `25.0`, `0.0`, `4.1`, metric title); Sweep 4 neutral domain definitions across both rebuilt PDFs; Sweep 6 unranked ID-ordered schedules and static cutoffs; Sweep 8 authentic municipal/telematics operational columns (`heritage_permit_flag`, `high_voltage_tier_flag`, `completed_flag`, `pilot_active_flag`, `ambient_temp_c`).
