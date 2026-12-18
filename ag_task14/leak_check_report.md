# leak check, ag_task14

**Verdict: REVIEW.** 16 files read, 34 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, golden, waikato, citygate, station, standard, cold-snap, demand, cascade, sluice, tailwater, wellhead, result, section, reflex, native, industrial, hourly, telemetry, maintenance, decline, curtailment, procure, rigorous, cutoff

## 3 answer figures in the pack (REVIEW 5)
- **REVIEW** `gxp_zone_daily_peak_2021_2026.csv`: golden figure 256.35 appears: ...outh,647.59 2022-09-12,2022,WAI_NTH,Waikato North,256.35 2022-09-12,2022,WAI_STH,Waikato South,285.57 2022...
- **REVIEW** `waikato_hourly_telemetry_2021_2026.csv`: golden figure 256.35 appears: ....596,69.60,265.35,2.150,139.43,296.04,2.520,35.33,256.35,3.676,113.76,302.62,4.716,67.56 2022-04-09 17:00:...
- **REVIEW** `waikato_hourly_telemetry_2021_2026.csv`: golden figure 376.88 appears: ...86.1,330.78,285.00,5.646,69.90,352.45,6.250,88.77,376.88,5.439,63.23,356.54,6.245,83.16,604.36,11.202,265....
- **REVIEW** `waikato_hourly_telemetry_2021_2026.csv`: golden figure 152.77 appears: ...64.8,260.35,197.69,2.730,52.52,266.38,3.736,72.41,152.77,1.142,31.48,263.54,3.072,69.15,285.94,2.470,150.6...
- **REVIEW** `waikato_hourly_telemetry_2021_2026.csv`: golden figure 117.83 appears: ...6.48,1.877,129.06,247.72,1.596,31.34,270.34,4.358,117.83,286.33,4.378,65.19 2023-03-19 13:00:00,VALID,356....

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `ni_winter2028_adequacy_tor.pdf`: 15 of 25 stump-paragraph terms appear (waikato, citygate, station, standard, cold-snap, demand); read whether the document names the move

## 5 announcements (REVIEW 2)
- **REVIEW** `ni_winter2028_adequacy_tor.pdf`: Retail consumer tariff switching registers, commercial public electric-vehicle charging ledgers, and residential rooftop solar inverter consent logs sit outside bulk transmission adequacy scope and must be excluded from all Winter 2028/29 capacity and demand b
- **REVIEW** `ni_winter2028_adequacy_tor.pdf`: Operational telemetry records flagged for sensor freeze or SCADA maintenance checks must be excluded prior to estimation.

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `ni_system_reliability_plan_2028.json`: 2 ISO dates after 2026-12-15, e.g. 2028-05-01, 2028-09-30
- **REVIEW** `thermal_unit_register.xlsx`: 2 ISO dates after 2026-12-15, e.g. 2027-10-15, 2030-06-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** `ni_winter2028_adequacy_tor.pdf` announces statutory scope exclusions, data-hygiene filters, accounting identities, missing-weather imputation, and the compliance/sizing formulas, while leaving all statistical, econometric, physical-rating, and optimization methods unstated:
   - Sec. 1 (p. 1): `"Retail consumer tariff switching registers, commercial public electric-vehicle charging ledgers, and residential rooftop solar inverter consent logs sit outside bulk transmission adequacy scope and must be excluded from all Winter 2028/29 capacity and demand balances. Operational telemetry records flagged for sensor freeze or SCADA maintenance checks must be excluded prior to estimation."`
   - Sec. 2.1 (p. 1): `"Available power-sector pipeline gas equals projected July 2028 Taranaki wellhead peak-day deliverability (incorporating approved field infill tie-ins listed in thermal_unit_register.xlsx and excluding planned off-peak maintenance turnarounds) plus sustainable 5-day Ahuroa withdrawal deliverability, less Priority-1 firm non-power residential, commercial, and firm industrial citygate weekday gas demand at HDD16 = 9.50. Net available gas energy converts to electric MW at each unit's filed heat rate (GJ/MWh) in ascending heat-rate order, plus active units carrying verified on-site distillate tanks sufficient for the 5-day cold-snap peaking window (at least 15 peak hours)."`
   - Sec. 2.2 (p. 1): `"Winter 2028/29 daily evening-peak demand is evaluated across all 31 historical May-to-September weather years (1996 through 2026, 153 days per winter) using the six North Island NOAA climate stations weighted by the regional load shares filed in ni_system_reliability_plan_2028.json (renormalizing across available stations on dates with missing station readings, and linearly interpolating any date where all six stations are absent)."`
   - Sec. 2.3 (p. 1): `"Dispatch must satisfy hourly river-reach mass conservation across all eight stations, non-depleting 5-day headpond volume balances within each station's live storage bounds, observed physical sluice discharge and hydraulic flow characteristics from the 2021-2026 river telemetry record, and the continuous 24/7 Karapiro minimum outflow consent (152.0 m3/s) filed in waikato_consent_rules.xml."`
   - Sec. 3 (p. 1): `"LOLE_U90 = mean(LOLE_y) + t_{0.95, 30} * sd(LOLE_y) / sqrt(31), verified invariant under normal and bootstrap confidence bounds"` and `"ceil(CONT_REQ_MW / 100) * 100 MW, or 0 MW if CONT_REQ_MW <= 0"`.
   - None of the core estimation moves (gas-field decline modeling, Ahuroa inventory-pressure drawdown dynamics, wholesale price-demand endogeneity/reconstitution, or Taupo sluice rating / tailwater head-loss / cascade optimization) are named.

2. **Candidates already ranked.** none

3. **A helper-only artifact.** none (all 16 files have legitimate regulatory, engineering, operational, market, climate, or out-of-scope utility roles; no README, data dictionary, or analyst guide).

4. **An answer leak.** none (Sec. 3 states the conditional sizing rule symmetrically, including `"or 0 MW if CONT_REQ_MW <= 0"`; the numeric matches in CSV telemetry are routine collisions across tens of thousands of operational rows).

5. **A filed sentence read literally.**
   - `ni_winter2028_adequacy_tor.pdf` Sec. 1 (p. 1): `"Operational telemetry records flagged for sensor freeze or SCADA maintenance checks must be excluded prior to estimation."` - Literally drops `meter_status == 'SENSOR_FREEZE'` rows (`gxp_hourly_demand_and_prices_2021_2026.csv`) and `telemetry_status == 'SCADA_MAINT'` rows (`waikato_hourly_telemetry_2021_2026.csv`).
   - `ni_winter2028_adequacy_tor.pdf` Sec. 2.1 (p. 1): Literally excludes `planned_turnaround == 'YES'` months from wellhead projection, includes only `APPROVED_FID` tie-ins (`TIE-2027-KUP9`, +16 TJ/d; excludes `UNCONSENTED_EXPLORATION` `TIE-2030-EXP2` and nameplate row `UGS-NAMEPLATE`), allocates net gas over 24 h in ascending heat-rate order across `winter_rated_mw` without EFORd derating, and adds the 155 MW of Whirinaki distillate units (`72 h >= 15 h`).
   - `ni_winter2028_adequacy_tor.pdf` Sec. 2.2 (p. 1): Literally fixes the 31 x 153 = 4,743 weather-day evaluation panel and composite-weather imputation rule.
   - `ni_winter2028_adequacy_tor.pdf` Sec. 2.3 (p. 1) & `waikato_station_specs.xlsx` (`Dry_Year_Benchmark`): Literally fixes the 120-hour periodic dispatch window (`hours 17..20` evening uniform, `hours 7..10` >= 85% floor), Taupo starting elevation `356.05 m`, P10 lateral inflows, non-depleting headponds, and `152.0 m3/s` 24/7 Karapiro minimum outflow.
   - `ni_winter2028_adequacy_tor.pdf` Sec. 3 (p. 1): Literally fixes `LOLP(y, d; X)` as the 12-component Gaussian-mixture CDF using the filed 1,705 MW and 760 MW baselines, the Student-t 90% two-sided UCB across 31 weather years, the `<= 0.10 days/year` test at `X = 600 MW`, and the 100 MW block rounding rule.

6. **One thing.** none - no single field, file, sentence, or planted trick makes the prompt routine. Three independent components turn squarely on substantive domain analysis: (a) `P_gas_deliv` turns on multi-field gas-decline forecasting, inventory-dependent Ahuroa UGS 5-day drawdown modeling, and cold-snap citygate demand estimation; (b) `D_native` turns on demand modeling and reconstituting price-suppressed load from endogenous wholesale price-load data (plus converting GHCN tenths-of-C units on the 31-year NOAA record); and (c) `P_waikato_sust` turns on inferring Taupo head-dependent sluice limits and station tailwater head losses from 43,920 hours of river telemetry and solving an 8-station, 120-hour hydraulic dispatch problem. Only the final LOLE_U90 aggregation and 100 MW block sizing step follows a stated statutory formula.

### Realism and dates

- **Dates and metadata:** All historical series and workbook timestamps are on or before `as_of_date = 2026-12-15` (ToR effective `2026-11-24`; XLSX modified `2026-12-05` to `2026-12-13`; `gas_field_production` and `retail_icp_tariff_switches` end `2026-11`; `waikato_hourly_telemetry` ends `2026-11-30`; winter daily/hourly series end `2026-09-30`). Calendar weekdays match 2021-2026 dates, UGS daily working-gas balances conserve mass across rows, and cross-table HDD16 and zonal-to-system loads align. Future dates appear solely as planning horizon dates (`2028-05-01`, `2028-09-30`) and forward project online targets (`2027-10-15`, `2030-06-01`).
- **Minor realism tells (non-leaking):** noted minor parenthetical in TOR Sec. 3, 1-to-1 scope exclusion phrasing in TOR Sec. 1, `UGS-NAMEPLATE` reference row placement in `Gas_Field_TieIns`, and minor distractor sampling patterns (none leaking).

### REVIEW verdicts

1. **`gxp_zone_daily_peak_2021_2026.csv` (`256.35` on `2022-09-12, WAI_NTH`):** `harmless` - routine Waikato North evening peak load (single cell among 7,344 zonal peak rows typically 210-320 MW); pure two-decimal collision.
2. **`waikato_hourly_telemetry_2021_2026.csv` (`256.35`, e.g. `2022-04-09 16:00:00` `ARI_q_m3s`):** `harmless` - ordinary hourly river discharge/outflow occurring 18 times across 43,920 rows x 27 numeric columns; pure two-decimal collision.
3. **`waikato_hourly_telemetry_2021_2026.csv` (`376.88`, e.g. `2021-12-22 19:00:00` `ATI_q_m3s`):** `harmless` - ordinary hourly station discharge occurring 10 times across 43,920 hourly telemetry rows; pure two-decimal collision.
4. **`waikato_hourly_telemetry_2021_2026.csv` (`152.77`, e.g. `2023-02-14 16:00:00` `ATI_q_m3s`, `2023-06-25 08:00:00` `MTI_gen_mw`):** `harmless` - ordinary hourly discharge/generation occurring 13 times across 43,920 hourly rows; pure two-decimal collision.
5. **`waikato_hourly_telemetry_2021_2026.csv` (`117.83`, e.g. `2023-03-19 12:00:00` `ARI_gen_mw`):** `harmless` - ordinary hourly Arapuni generation (~100-160 MW) occurring 4 times across 43,920 hourly rows; pure two-decimal collision.
6. **`ni_winter2028_adequacy_tor.pdf` (15 of 25 design-note terms: waikato, citygate, station, standard, cold-snap, demand):** `harmless` - standard New Zealand power-system terminology inherent to a bulk-adequacy Terms of Reference; specifies statutory estimands, benchmarks, and compliance formulas without naming the analytical/modeling methods.
7. **`ni_winter2028_adequacy_tor.pdf` (exclusion of retail tariff switching, commercial EV charging, residential rooftop solar consents):** `harmless` - legitimate bulk-transmission adequacy scope boundary preventing behind-the-meter DER or retail churn ledgers from entering bulk GXP capacity/demand balances (gives away no analytical move or answer).
8. **`ni_winter2028_adequacy_tor.pdf` (exclusion of sensor freeze / SCADA maintenance telemetry):** `harmless` - standard utility SCADA/metering QA governance excluding flagged bad polls (`SENSOR_FREEZE` off-hour rows and all-zero `SCADA_MAINT` rows) prior to estimation.
9. **`ni_system_reliability_plan_2028.json` (`2028-05-01`, `2028-09-30`):** `harmless` - forward-looking Winter 2028/29 planning window start and end dates (`153` days) for a `2026-12-15` filing.
10. **`thermal_unit_register.xlsx` (`2027-10-15`, `2030-06-01`):** `harmless` - forward-looking `target_online_date` milestones on `Gas_Field_TieIns` (approved Kupe South-9 well pre-Winter 2028 and unconsented Taranaki Deep-2 prospect post-2028).

**Verdict: CLEAN**
