# leak check, ag_task5

**Verdict: REVIEW.** 13 files read, 114 golden figures and 55 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: ball-cor, missed, bend-lin, gipp-reg, gateway, amalgamated, mel-east, mel-west, physical, handover, shortcut, rotation, network, geel-cor, queueing, latency, onboard, circadian, amalgamation, steady, variant, independent, reflex, falsification, right-censored

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `tasman_rail_2027_roster_brief.pdf`: golden figure 11.0 appears: ...edesign 2027 shift lines Targeted Roster Stagger 11.0 to under 18.0 Stagger peak relief handovers and m...
- **REVIEW** `tasman_rail_2027_roster_brief.pdf`: golden figure 15.0 appears: ...must be acknowledged by a human signaller within 15.0 seconds. For the 2027 timetable roster review, ea...
- **REVIEW** `tasman_rail_2027_roster_brief.pdf`: golden figure 18.0 appears: ...perational Action Console Split & Roster Redesign 18.0 or more Split desk console workload and redesign...
- **REVIEW** `tasman_rail_2027_roster_brief.pdf`: carries 10 of 11 distinctive words of the committed call: 'Full-Network Hours-Weighted Human Overrun Rate of 16.01 overruns per 1,000 active dispatch hours'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `scada_architecture_ops_note.pdf`: 6 of 25 stump-paragraph terms appear (gateway, amalgamated, handover, onboard, amalgamation, independent); read whether the document names the move
- **REVIEW** `tasman_rail_2027_roster_brief.pdf`: 13 of 25 stump-paragraph terms appear (ball-cor, bend-lin, gipp-reg, gateway, amalgamated, mel-west); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `tasman_rail_2027_roster_brief.pdf`: names 9 of 55 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `timetable_2027_roster_plan.xlsx`: names 13 of 55 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `desk_code_crosswalk.csv`: names 13 of 55 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `scada_architecture_ops_note.pdf`: names 3 of 55 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Verdict: CLEAR** (isolated `leak-reader` inspection on `/tmp/leak-ag_task5/`; `prompt.txt` MD5 `a65882fb90571136384eb00f283b2572` and `target.zip` MD5 `6f95ba6ea1d0d7fe07df805384716c7c`, byte-identical across Pass 2 solution-only refinement; `FIX_NOW: none`).

- **No method or step announced:** Both `tasman_rail_2027_roster_brief.pdf` and `scada_architecture_ops_note.pdf` read as authentic Victorian rail operations notices specifying safety compliance definitions (`15.0` second VRSN-14 threshold, `11.0` and `18.0` tier thresholds, `2027-01-18` review date) and hardware architecture without naming deconvolution, right-censored LogNormal MLE, Poisson joint load attribution, or circadian interaction logit models.
- **No Gate G ranking artifact:** `timetable_2027_roster_plan.xlsx`, `desk_code_crosswalk.csv`, and `tasman_rail_2027_roster_brief.pdf` present desks in neutral operational order with static shift schedules and definitions only; zero computed rates, rankings, or tier assignments appear anywhere in `target/` or `prompt.txt`.
- **All 7 mechanical REVIEW lines adjudicated `harmless`:** Sweep 3 `15.0` is the VRSN-14 safety SLA threshold and the metric phrase names the definition of the reported metric; Sweep 4 operational rail terms (`gateway`, `amalgamated`, `handover`, `onboard`) reflect authentic control-room vocabulary; Sweep 6 tables carry static roster inputs without rankings.
