# leak check, ag_task13

**Verdict: REVIEW.** 20 files read, 27 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: filing, distinct, hurried, missed, settlement, reflex, statutory, golden, rate-class, calendarization, uniform, spread, single, retail, export, billing, determinations, result, independent, tariff, composition, rigorous, incremental, scalar, telemetry

## 1 file names (REVIEW 1)
- **REVIEW** `wbmpa_metering_operations_memo.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `iurc_cause_46182_filing_order.pdf`: 10 of 25 stump-paragraph terms appear (filing, settlement, statutory, single, retail, export); read whether the document names the move
- **REVIEW** `wbmpa_metering_operations_memo.txt`: 6 of 25 stump-paragraph terms appear (filing, settlement, export, billing, result, telemetry); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `iurc_cause_46182_filing_order.pdf`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `substation_69kv_bus_loads_2027.csv`: columns a generator names and an organisation does not: substation_temp_f

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 20 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files[0].how_made shares the design note's stump vocabulary (filing, statutory, tariff): say what the task decides, not how

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

*(Cold isolated `leak-reader` Pass 2 on `/tmp/leak-ag_task13/` — 2026-12-18; verdict: **CLEAR**, 0 leaks, all 5 REVIEW lines ruled `harmless`.)*

### Questions 1 to 6

1. **A method or step announced.** `iurc_cause_46182_filing_order.pdf` sets the binding window, population, tariff rules, counterfactual estimand, and ratio formulas, without prescribing the underlying analytical methods (load-shape calendarization, composite rider deconvolution, AC power-flow solving, or RTU-gap handling):
   - Section 1.1: `"The H2 2027 statutory reporting window runs from 2027-07-01 00:00 through 2027-12-31 23:59 Eastern Standard Time (fixed EST, UTC-5, without daylight-saving adjustment), spanning exactly 184 calendar days and 4,416 operating hours. All wholesale energy statements, hourly substation telemetry, and retail service-date boundaries shall be conformed to fixed EST prior to aggregation."`
   - Section 1.3: `"Final MISO S105 settlement statements govern hourly bulk injections, net native wholesale supply (MWh), wholesale energy cost (USD), and metered third-party co-op wheeling volumes (MWh) across the 4,416 H2 2027 EST hours, superseding preliminary S7 and intermediate S55 revisions."`
   - Section 2.1: `"Staggered multi-month billing routes straddling July 1 or December 31 must be attributed to actual H2 2027 calendar-period consumption. Standard retail revenue is evaluated by applying the approved FY2027-FY2028 retail energy tariff rates below to each rate class's reconciled H2 2027 calendar-period MWh."`
   - Section 2.2(c): `"Under Instantaneous EDG, WBMPA bills gross hourly energy imports and credits gross hourly energy exports at 1.25 times the monthly average MISO Zone 6 Lafayette North CPNode Locational Marginal Price (1.25 x monthly CPNode LMP, $/MWh). Participating DER accounts may also hold separate non-export financial rider agreements covering Interruptible Demand-Response curtailment ($8.40/kW-month x contracted kW x monthly event-tier multiplier) and Reactive Power-Factor compliance bonuses; non-export financial rider credits do not reflect energy exported to the grid and are excluded from EDG export energy accounting and DER cost-shift calculations."`
   - Section 2.3: `"Technical distribution losses on WBMPA's 12.47 kV radial feeders are certified for FY2027-FY2028 at 3.42% of Net Native Wholesale Supply (Certified_12kV_Loss_MWh = 0.0342 x Net_Native_Wholesale_Supply_MWh)."` and `"hourly incremental co-op wheeling losses equal total 69 kV network losses under actual operating flows minus counterfactual 69 kV network losses with Wildcat Creek Co-op wheeling absent (Incremental_Coop_Loss(t) = Loss_69kV_Full(t) - Loss_69kV_Without_Coop(t)). Incremental co-op loss recovery cost (Coop_Incremental_Wheeling_Loss_Cost_USD) is valued hour by hour at the hourly MISO Lafayette North CPNode LMP ($/MWh)."`
   - `wbmpa_metering_operations_memo.txt` (lines 44–47) adds only a historian export convention, not a calculation method: `"all timestamps stay in local Eastern time with explicit UTC offsets across the November DST fallback, and brief RTU telemetry gaps during storm or cold-snap events are simply omitted from the historian rows rather than padded with zeros."`

2. **Candidates already ranked.** `none`

3. **A helper-only artifact.** `none` (every file maps to a plausible WBMPA regulatory, operational, market, or archive record).

4. **An answer leak.** `none`

5. **A filed sentence read literally.** Sections 1.1, 1.3, 2.2(a)–(d), 2.3, and 3.1 of `iurc_cause_46182_filing_order.pdf` literally fix the 4,416-hour fixed-EST window, MISO S105 vintage precedence, SEA 309 forfeiture predicates effective in the event billing month, PURPA QF exclusion from retail export deductions, EDG net-delivery and Legacy NEM credit-bank formulas, 3.42% 12.47 kV loss factor, FERC Order 888 without-co-op counterfactual valued at hourly CPNode LMP, and the four statutory ratios and trigger bands.

6. **One thing.** `none` — no single file, column, sentence, or planted shortcut makes the task routine; standard retail calendarization, DER tariff/rider deconvolution, and 7-bus 69 kV AC power-flow/wheeling loss analysis each turn on genuine domain analysis.

### Realism and dates

- As-of date `2028-04-21`, DST fallback (`2027-11-07`), weekday email/file timestamps, and cached Excel formula values across all three target workbooks are clean and internally consistent. Non-blocking operational notes (weekend BPM-005 dates, conservative bus transformer nameplate pairs, minor H1/H2 NEM smoothness) carry zero leaks and zero effect on determinism.

### REVIEW verdicts

- **Sweep 1 (`wbmpa_metering_operations_memo.txt`)**: `harmless` — authentic two-message internal WBMPA closeout thread confirming departmental compliance exports after MISO S105 finalization and noting routine PI historian timestamp/gap behavior; does not describe schemas, formulas, or analytical steps.
- **Sweep 4 (`iurc_cause_46182_filing_order.pdf`)**: `harmless` — standard regulatory and electric-utility terms defining statutory Cause No. 46182 tariffs, populations, and FERC Order 888 estimands without naming or revealing analytical methods.
- **Sweep 4 (`wbmpa_metering_operations_memo.txt`)**: `harmless` — routine operational IT/compliance language confirming uploaded archive contents; none announce an analytical move.
- **Sweep 6 (`iurc_cause_46182_filing_order.pdf`)**: `harmless` — Section 3.1 lists all mutually exclusive FY2028 regulatory actions symmetrically beside pre-established statutory threshold bands with no realized H2 2027 figures or candidate rankings.
- **Sweep 8 (`substation_69kv_bus_loads_2027.csv`)**: `harmless` — routine utility SCADA/PI historian substation ambient temperature telemetry logged alongside hourly bus MW/MVAR; leaks nothing about the analysis or answer.

## Solver's-eye read

*(Cold isolated `leak-reader` Pass 2 on `/tmp/leak-ag_task13/` — 2026-12-18; verdict: **CLEAR**, 0 leaks. Shipped `target.zip` unchanged; `prompt.txt` rewritten for Energy Systems & Utilities Domains Fit with `## 11 prompt gate (clean)`. Sweep 13 REVIEW on non-shipped `metadata.json` reflects ordinary regulatory nouns `filing, statutory, tariff` outside `target.zip`.)*

### Questions 1 to 6
1. **A method or step announced.** `iurc_cause_46182_filing_order.pdf` states binding reporting window, tariff definitions, counterfactual estimand, and ratio formulas without prescribing analytical methods. `wbmpa_metering_operations_memo.txt` records only PI historian timestamp/gap conventions.
2. **Candidates already ranked.** `none`
3. **A helper-only artifact.** `none`
4. **An answer leak.** `none`
5. **A filed sentence read literally.** Sections 1.1, 1.3, 2.2(a)–(d), 2.3, and 3.1 of `iurc_cause_46182_filing_order.pdf` fix the 4,416-hour EST window, S105 vintage precedence, SEA 309 forfeiture predicates, PURPA QF exclusion, EDG/NEM formulas, 3.42% 12.47 kV loss factor, FERC without-co-op counterfactual, and statutory trigger bands.
6. **One thing.** `none` — each of the three steps requires genuine domain analysis (weather-driven load profiling, DER tariff/rider deconvolution, 7-bus 69 kV AC power-flow loss modeling).

### REVIEW verdicts
- **Sweep 1 (`wbmpa_metering_operations_memo.txt`)**: `harmless` — authentic internal handover email thread; does not describe schemas, formulas, or analytical steps.
- **Sweep 4 (`iurc_cause_46182_filing_order.pdf`)**: `harmless` — standard regulatory/utility estimand terms; does not name analytical methods.
- **Sweep 4 (`wbmpa_metering_operations_memo.txt`)**: `harmless` — routine departmental export terminology.
- **Sweep 6 (`iurc_cause_46182_filing_order.pdf`)**: `harmless` — symmetric pre-established FY2028 threshold bands with no H2 2027 actuals or rankings.
- **Sweep 8 (`substation_69kv_bus_loads_2027.csv`)**: `harmless` — routine SCADA substation ambient temperature telemetry.
- **Sweep 13 (`metadata.json`)**: `harmless` — non-shipped authoring metadata referencing `iurc_cause_46182_filing_order.pdf` with plain regulatory nouns (`filing, statutory, tariff`).
