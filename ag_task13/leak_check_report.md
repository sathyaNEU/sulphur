# leak check, ag_task13

**Verdict: REVIEW.** 14 files read, 36 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, schedule, closed-loop, clearing, bv-ffr-, annual, structural, intertie, dropping, result, staging, margin, metering, gaussian, hurried, reflex, curtailment, shortcut, fast-ramp, headroom, section, independent, supply, open-loop, identification

## 1 file names (REVIEW 1)
- **REVIEW** `bow_valley_scada_historian_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.3 appears: ...8.76 times the 2028 hourly mean clearing price). 2.3 Expected Annual Forced Curtailment Exposure (E_tr...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.2 appears: ...mp capability prior to auxiliary load deduction. 2.2 Projected 2028 Annual Net Clearing Margin (R_net,...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.1 appears: ...Required Component Estimates and Reporting Basis 2.1 Effective Continuous Fast-Ramp Headroom (C_eff, M...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: 8 of 25 stump-paragraph terms appear (schedule, clearing, bv-ffr-, annual, margin, curtailment); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: names 4 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 4)
- **REVIEW** `dcs_curtailment_log_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `lh2_cryo_trailer_boiloff_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `plant_dispatch_telemetry_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `ro_feedwater_conductivity_2027.csv`: columns a generator names and an organisation does not: resin_regen_flag

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

- Audited bundle: `/tmp/leak-ag_task13-v5/` (`prompt.txt` MD5 `3eefd8fe417e28cabc8697a436e5fcd2`, `target.zip` MD5 `5e357e2bbd9d8ca754ef8a5d3b6d25bb`, as-of `2028-01-12`, 14 files in `target/`).

### Questions 1 to 6

1. **A method or step announced.** No shipped file announces any analytical estimation, statistical identification, or physical deconvolution method. Contractual populations, windows, groupings, reporting bases, and the commercial settlement formula are filed in `schedule_bv_ffr_2028.pdf`, and raw-CSV staging is implemented in `bow_valley_scada_historian_etl.py`:
   - `schedule_bv_ffr_2028.pdf` (Sec. 1.1, p. 1): "Bow Valley Hydrogen and Storage Corp. must lock in exactly one binding 2028 AESO Firm Fast Frequency Response (FFR) commitment block from the six discrete contract tiers (T025: 25 MW, T050: 50 MW, T075: 75 MW, T100: 100 MW, T125: 125 MW, T150: 150 MW) prior to the annual bilateral tender deadline. ... Per AESO annual bilateral block convention, contract valuation is standardized on 8,760 hours (excluding leap day February 29)."
   - `schedule_bv_ffr_2028.pdf` (Sec. 1.2, p. 1): "Historical operational archives span calendar years 2025 through 2027 (26,280 continuous UTC hours from 2025-01-01 00:00Z through 2027-12-31 23:00Z). Records flagged DRY_RUN_ABORT, BENCH_DIAG, SIM_TEST_DRILL, or SENSOR_FAULT_DROP represent non-operational drills or meter faults and are excluded from engineering and commercial calculations. Where SCADA or market export feeds contain duplicate transmissions for the same observation key, retain only the latest reconciled gateway transmission expressed in canonical MW and UTC timestamps."
   - `schedule_bv_ffr_2028.pdf` (Sec. 2.1, p. 1): "Gross sustained converter-coupled fast-ramp delivery capability reported by power-conversion bank (Bank_A, Bank_B, Bank_C) and facility aggregate C_eff. ... Because behind-the-meter liquefaction auxiliaries transfer off the converter feeders automatically during an emergency AESO FFR call, contracted headroom C_eff is defined on gross converter fast-ramp capability prior to auxiliary load deduction."
   - `schedule_bv_ffr_2028.pdf` (Sec. 2.2, p. 1): "Expected 2028 hourly AESO FFR clearing prices (CAD/MWh) reported by wind tranche (Low_Wind, Moderate_Wind, High_Wind) across the 8,760 standard contract hours in aeso_2028_wind_reserve_outlook.csv, reflecting the scheduled 2028 Alberta merchant battery storage additions, converted to annual net availability margin per committed MW over the full 8,760-hour firm contract year: R_net = (sum over h=1..8760 of E[clearing_h]) / 1,000, expressed in CAD thousands per MW-year (8.76 times the 2028 hourly mean clearing price)."
   - `schedule_bv_ffr_2028.pdf` (Sec. 2.3, p. 1): "Expected annual plant-wide forced curtailment energy over 8,760 operating hours at each candidate fixed Firm FFR commitment tier K (evaluated at typical historical mean grid harmonic distortion). During 2025-2027 merchant operation, the facility's Energy Management System operated active proportional load-governor firmware modes (logged in the EMS governor schedule database) that automatically backed down plant dispatch in response to curtailment events. Under a binding 2028 AESO Firm FFR contract, merchant governor load-back-off is disabled during firm commitment hours so the plant holds fixed dispatch at tier K MW."
   - `schedule_bv_ffr_2028.pdf` (Sec. 3.1-3.2, p. 2): "V(K) = (K * R_net / 1,000) - (P_pen / 1,000,000) * [ N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K) ]" and "Bow Valley Commercial Dispatch shall elect the single discrete bid tier K* from T025 through T150 that maximizes expected net annual contract value V(K) in CAD millions."
   - `bow_valley_scada_historian_etl.py` (lines 4-8): "Conforms raw 2025-2027 historical operational exports from the Strathmore electrolysis and BESS facility (3-bank bidirectional revenue power meters, AESO clearing feeds, hourly DCS forced curtailment logs, and hourly plant dispatch telemetry archives) into normalized row-level UTC staging tables ready for downstream engineering and commercial analysis." (Implements Layer-1 raw-CSV cleaning only; announces zero analytical methods.)

2. **Candidates already ranked.** none. (`schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx` list `T025` through `T150` only with their definitional MW capacities and contractual terms, without scores or rankings.)

3. **A helper-only artifact.** none. All 14 files serve plausible organizational purposes (bilateral bid terms, bank metering/tier register, raw SCADA/DCS/AESO historian exports, glycol cooling telemetry, EMS governor schedule database, AESO planned intertie maintenance log, 2028 wind/reserve outlook, three unlabelled plant operations/utility distractor files, and an in-fiction SCADA warehouse staging pipeline `bow_valley_scada_historian_etl.py` with schema auditing, yearly partitioning, quarantine logging, and baseline checksum diffing).

4. **An answer leak.** none. No estimated component values (`C_eff`, `R_net`, `E_trip(K)`), tier valuations (`V(K)`), or recommended tier (`K*`) appear anywhere in the shipped pack.

5. **A filed sentence read literally.** Six filed passages in `schedule_bv_ffr_2028.pdf` fix population, basis, or contract valuation definitions:
   - Sec. 1.1: "Per AESO annual bilateral block convention, contract valuation is standardized on 8,760 hours (excluding leap day February 29)." Literal result: fixes the 2028 contract valuation horizon to 8,760 hours (excluding leap day 2028-02-29), matching `aeso_2028_wind_reserve_outlook.csv`.
   - Sec. 1.2: "Records flagged DRY_RUN_ABORT, BENCH_DIAG, SIM_TEST_DRILL, or SENSOR_FAULT_DROP represent non-operational drills or meter faults and are excluded from engineering and commercial calculations. Where SCADA or market export feeds contain duplicate transmissions for the same observation key, retain only the latest reconciled gateway transmission expressed in canonical MW and UTC timestamps." Literal result: fixes the cleaned historical population to the 26,280 continuous UTC hours (78,840 bank-hours) from `2025-01-01T00:00:00Z` through `2027-12-31T23:00:00Z` in MW and UTC.
   - Sec. 2.1: "Because behind-the-meter liquefaction auxiliaries transfer off the converter feeders automatically during an emergency AESO FFR call, contracted headroom C_eff is defined on gross converter fast-ramp capability prior to auxiliary load deduction." Literal result: fixes `C_eff` (by bank and aggregate) to gross converter fast-ramp capability rather than net metered electrical export.
   - Sec. 2.2: "R_net = (sum over h=1..8760 of E[clearing_h]) / 1,000, expressed in CAD thousands per MW-year (8.76 times the 2028 hourly mean clearing price)." Literal result: fixes `R_net` in CAD k/MW-yr as 8.76 times the 2028 hourly mean expected clearing price over the 8,760 hours in `aeso_2028_wind_reserve_outlook.csv`.
   - Sec. 2.3: "Expected annual plant-wide forced curtailment energy over 8,760 operating hours at each candidate fixed Firm FFR commitment tier K (evaluated at typical historical mean grid harmonic distortion). ... Under a binding 2028 AESO Firm FFR contract, merchant governor load-back-off is disabled during firm commitment hours so the plant holds fixed dispatch at tier K MW." Literal result: fixes `E_trip(K)` in MWh/yr to 8,760 hours of expected curtailment at fixed dispatch `K` MW (governor back-off disabled) evaluated at typical historical mean `grid_thd_pct`.
   - Sec. 3.1-3.2: "V(K) = (K * R_net / 1,000) - (P_pen / 1,000,000) * [ N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K) ]" with `P_pen = 6,800`, `N_calls = 1,150`, `sigma_op = 4.6`, `f_coinc = 0.145`, and "Bow Valley Commercial Dispatch shall elect the single discrete bid tier K* from T025 through T150 that maximizes expected net annual contract value V(K) in CAD millions." Literal result: fixes the valuation curve `V(K)` in CAD millions across `T025..T150` and selects the maximizing discrete tier.

6. **One thing.** None. While `bow_valley_scada_historian_etl.py` handles Layer-1 staging of the four raw 2025-2027 CSVs once noticed, it leaves every analytical estimation step untouched. Each core part of the ask turns on genuine analysis rather than reading one field, code, unit, definition, stated procedure, or planted pattern:
   - `C_eff` turns on physical/statistical analysis to separate unobserved gross converter fast-ramp output from behind-the-meter auxiliary load using paired electrical net export and combined glycol manifold heat rejection (no efficiency constants or recovery formulas are stated).
   - `R_net` turns on econometric/market analysis to forecast 2028 clearing prices under large competing battery additions while addressing historical supply-price confounding (the external supply shifter `aeso_intertie_maintenance_2025_2027.csv` is not even referenced in `schedule_bv_ffr_2028.pdf`).
   - `E_trip(K)` turns on structural/causal analysis to recover fixed-dispatch curtailment response from 2025-2027 data generated under simultaneous EMS load-governor feedback (`ems_governor_modes.db` records mode blocks with no numerical damping gains or estimation recipe).
   - `V(K)` and `K*` apply the filed commercial contract formula to those three independent analytical estimates.

### Realism and dates

- **Zip and file timestamps vs as-of date (`2028-01-12`):** All 14 zip entry timestamps are distinct and span `2028-01-03 12:44:12` to `2028-01-11 10:29:50` (all prior to `2028-01-12`). Historical exports cover `2025-01-01T00:00:00Z` through `2027-12-31T23:00:00Z`, 2027 distractor logs end `2027-12-31`, and 2028 outlook/tariff/envelope files are properly forward-dated for the 2028 contract year. Workbook metadata on both `.xlsx` files shows realistic named authors (`William McDonald`, `Mary Martinez`, `Donna Rodriguez`), no hidden sheets/rows/cols/comments, and no library template leftovers.
- **Minor non-leaking observations:** Explicit numeric offsets ensure unambiguous UTC alignment across 2025-2027; minor cycling of technician names, regular 90-day cold-standby check intervals, and isolated `-0.0` signed zeros leak no method or answer.

### REVIEW verdicts

1. `bow_valley_scada_historian_etl.py` (file names): **harmless**. In-fiction Strathmore SCADA/Historian warehouse staging pipeline (`BVHS-STRATHMORE-AB`) that conforms only the four raw 2025-2027 CSV extracts (filtering drills/faults, scaling kW to MW, converting Alberta local timestamps to UTC, unwrapping 16-bit Modbus sequence counters, and deduplicating) with warehouse partitioning and checksum manifests; it touches no auxiliary files and constructs no part of `C_eff`, `R_net`, `E_trip(K)`, `V(K)`, or `K*`.
2. `schedule_bv_ffr_2028.pdf` (answer figures, `2.3`): **harmless**. Matches section heading number `2.3 Expected Annual Forced Curtailment Exposure (E_trip(K), MWh/yr)` in the bilateral bid terms, not a numerical answer figure.
3. `schedule_bv_ffr_2028.pdf` (answer figures, `2.2`): **harmless**. Matches section heading number `2.2 Projected 2028 Annual Net Clearing Margin (R_net, CAD k/MW-yr)` in the bilateral bid terms, not a numerical answer figure.
4. `schedule_bv_ffr_2028.pdf` (answer figures, `2.1`): **harmless**. Matches section heading number `2.1 Effective Continuous Fast-Ramp Headroom (C_eff, MW)` in the bilateral bid terms, not a numerical answer figure.
5. `schedule_bv_ffr_2028.pdf` (design-note vocabulary): **harmless**. The matched terms (`schedule`, `clearing`, `bv-ffr-`, `annual`, `margin`, `curtailment`, etc.) are standard commercial power-market contract vocabulary in `Schedule BV-FFR-2028`; the document defines reporting bases and contract valuation terms without naming any analytical or statistical move.
6. `schedule_bv_ffr_2028.pdf` (ranking artifacts): **harmless**. Sections 1.1 and 3.1 only enumerate the six discrete contract tiers alongside their definitional MW capacities (`T025: 25 MW` through `T150: 150 MW`) and contractual parameters; it never scores or ranks candidates on the decision question.
7. `dcs_curtailment_log_2025_2027.csv` (column names, `ambient_temp_c`): **harmless**. Standard industrial DCS/SCADA historian tag name for outdoor ambient air temperature in degrees Celsius at an Alberta facility; reveals nothing about the answer or method.
8. `lh2_cryo_trailer_boiloff_2027.csv` (column names, `ambient_temp_c`): **harmless**. Routine logistics field recording ambient temperature during cryogenic LH2 trailer transit in an unlabelled operational distractor file.
9. `plant_dispatch_telemetry_2025_2027.csv` (column names, `ambient_temp_c`): **harmless**. Standard plant historian weather tag recorded alongside hourly dispatch and grid harmonic distortion; reveals nothing about the answer or method.
10. `ro_feedwater_conductivity_2027.csv` (column names, `resin_regen_flag`): **harmless**. Standard water-treatment operations log flag (`YES`/`NO`) indicating ion-exchange resin regeneration days on reverse-osmosis skids in an unlabelled operational distractor file.

Verdict: NO LEAK
