# task22: When in 2028 does Steiermark Netzbetrieb GmbH breach its 85.0% monthly restoration-capacity ceiling and require mutual-aid crew mobilization?

## Stump core

```
=== ARCH 12 SEED 22121 SUMMARY ===
Full 12-month golden U(m)%: [47.31, 44.87, 36.33, 32.15, 36.62, 49.04, 91.01, 57.99, 43.12, 81.36, 108.24, 103.06]
Full 12-month truth  U(m)%: [46.79, 42.91, 35.8, 32.77, 34.86, 48.61, 93.27, 58.13, 40.84, 78.52, 108.31, 102.2]
First breach month: 2028-07 | 343 full-battery flips: 0 | min margins (pp): jul 4.21, oct 2.04, nov 20.36, dec 17.40
Step 2 IV diagnostics: ALPINE_OVERHEAD fs_pi=0.4160 (F=1194.7, Wu-Hausman t=-20.45); VALLEY_OVERHEAD fs_pi=0.4277 (F=1256.0, Wu-Hausman t=-20.37)

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| 2028-02 | 85 | 44.87 | 0.937 | 31.73 | 35.64 | 31.73 | forced |
| 2028-07 | 85 | 91.01 | 0.794 | 64.94 | 69.88 | 64.94 | S1 |
| 2028-10 | 85 | 81.36 | 1.33 | 44.91 | 50.91 | 44.91 | forced |
| 2028-11 | 85 | 108.2 | 2.54 | 45.91 | 50.67 | 45.91 | S3 |
| 2028-12 | 85 | 103.1 | 1.1 | 58.8 | 64.59 | 58.8 | S2 |

| Run route | Call | 2028-02 | 2028-07 | 2028-10 | 2028-11 | 2028-12 |
|---|---|---|---|---|---|---|
| calibrated | wrong | 31.73 | 64.94 | 44.91 | 45.91 | 58.8 |
| cutoff | wrong | 31.06 | 59.97 | 45.21 | 40.61 | 53.94 |
| generous | wrong | 80.85 | 147.1 | 179.2 | 577.3 | 162.8 |
| hedge | wrong | 42.14 | 81.33 | 66.35 | 65.74 | 83.62 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Ann_Alpine | Step1 | 3015 | 3000 to 3035 | moves | - | - | lost |
| S1_Ann_Urban | Step1 | 1774 | 1724 to 1824 | moves | - | - | lost |
| S1_Jul_Urban | Step1 | 335.5 | 331.4 to 343 | moves | - | - | lost |
| S1_Nov_Alpine | Step1 | 448.6 | 445.7 to 463.2 | moves | - | - | lost |
| S2_D_Alpine | Step2 | 13.53 | 13.44 to 13.73 | - | moves | - | lost |
| S2_D_Valley | Step2 | 9.198 | 9.099 to 9.26 | - | moves | - | lost |
| S2_Sav_Alpine | Step2 | 3.185 | 2.924 to 3.301 | - | moves | - | lost |
| S2_Sav_Valley | Step2 | 2.3 | 2.144 to 2.446 | - | moves | - | lost |
| S3_Cap_Dec | Step3 | 11173 | 11020 to 11210 | - | - | moves | lost |
| S3_Cap_Nov | Step3 | 8060 | 7979 to 8309 | - | - | moves | lost |
| S3_Cap_Oct | Step3 | 10148 | 10100 to 10360 | - | - | moves | lost |
| S3_Q4_Drag | Step3 | 10431 | 10080 to 10560 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 28.0 |
| Step2 | S2 | 27.0 |
| Step3 | S3 | 20.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 57 |
| Step2 lost alone | wrong | 58 |
| Step3 lost alone | wrong | 65 |
| Step1 and Step2 lost | wrong | 30 |
| Step1 and Step3 lost | wrong | 37 |
| Step2 and Step3 lost | wrong | 38 |
| S1 fixed alone | wrong | 38 |
| S2 fixed alone | wrong | 37 |
| S3 fixed alone | wrong | 30 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task22 architecture 12: Steiermark Netzbetrieb 2028 Mutual-Aid Mobilization Timeline (seed 22121)
```

Unobserved part: The 2028 monthly system-wide restoration workload-to-capacity load share `U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100` combines three unobserved 2028 quantities in three distinct physical units (`faults/month`, `crew-hours/fault`, and `available crew-hours/month`): (1) true monthly fault arrivals `Lambda_c(m)` by feeder class (`ALPINE_OVERHEAD`, `VALLEY_OVERHEAD`, `URBAN_CABLE`), which no single dispatch archive records completely because ADMS tickets drop unevenly across terrain and storms; (2) mandatory 100%-deployment 2028 RFI-Kit restoration duration `D_c` per fault, never observed under 100% compliance because 2024-2026 field crews selectively deployed RFI-Kits on less severe faults; and (3) 2028 monthly net available emergency restoration crew-hours `Cap_avail(m)` under an autumn generational retirement and apprentice onboarding surge far sharper than routine 2022-2026 turnover.
Instruments: (1) `stnb_grid_operations.sqlite` holds 100%-complete substation SCADA monthly circuit-breaker trip totals (`scada_monthly_trips`, blind to feeder class) beside incomplete OMS/ADMS class-tagged fault tickets (`oms_adms_fault_tickets`, blind to unlogged mountain/valley trips; raw ADMS implies 970 Alpine and 3,609 Urban faults/yr); (2) `work_order_dispatch_archive_2022_2023.csv` + `work_order_dispatch_revisions_2024_2026.jsonl` hold 28,000 field work orders with depot procurement wave assignments (`WAVE_1_2024..WAVE_4_2028`, blind to exact individual compliance) and observed `rfi_kit_used` (confounded by unobserved storm damage severity; raw As-Treated implies 10.92 hr Alpine / 7.32 hr Valley); (3) `field_crew_timesheets_2022_2026.csv` and `depot_roster_transfers_2022_2026.tsv` hold monthly active headcount, hires, exits, and available emergency crew-hours across 60 months (blind to 2028's unprecedented Q4 retirement wave unless onboarding/lag-1 mentoring/handover flow slopes are separated from stock; raw per-FTE implies 12,180 crew-hrs in Nov 2028).
Referee: Composite cross-archive structural check (never observing 2028 targets, `observes_target=False`): (a) Nov-Dec substation SCADA conservation RMSE vs theoretical Poisson noise floor `5.067` (golden `4.838`, pro-rata `10.558`, raw ADMS `12.871`, static-q one-fact `6.669`; plus pro-rata yields an impossible `+1.91 faults/100km/mo` Urban rate gap between high-Alpine and low-Alpine substations); (b) reduced-form staggered-wave ITT consistency on Alpine overhead faults (`obs_itt = 1.325 hr`, golden `fs_pi * 3.185 = 1.325 hr`, covariate+FE As-Treated implies `3.258 hr` = `2.46x` overstatement, unscaled ITT implies `0.551 hr`); (c) spiky-churn historical months (`hires >= 16` or `exits >= 12`) available-hours RMSE (golden `41.7 crew-hrs`, FTE+month-FE+trend `660.6`, flat per-FTE `696.8`, hires-only one-fact `412.3`). Composite normalized error: golden `0.0846` vs one-fact `0.987` (`11.7x`), rigorous `1.949` (`23.0x`), raw `2.125` (`25.1x`).
Strongest standard route: For `2028-07` (`S1`), substation-month pro-rata ADMS gross-up (reconciling 100% to every substation's SCADA total) files `80.32%` (golden `91.01%`), refuted by the cross-substation Urban rate gap (`+1.91`) and Nov-Dec SCADA RMSE (`10.56` vs `4.84`). For `2028-12` (`S2`), depot/month-FE + wind/snow/customer covariate As-Treated OLS (passing 5-fold CV with higher R^2 than 2SLS) files `77.75%` (golden `103.06%`), refuted by Wu-Hausman endogeneity (`t = -20.45`) and reduced-form Wave ITT consistency (`3.26` vs observed `1.32 hr`). For `2028-11` (`S3`), `Cap_avail ~ FTE + month_FE + time_trend` (R^2 ~ 0.96 on 2022-2026 history) files `66.87%` (golden `108.24%`), refuted by spiky-churn historical residuals (`660.6` vs `41.7 crew-hrs` RMSE). All three rigorous routes combined file `64.94%` Jul, `45.91%` Nov, `58.80%` Dec (zero breaches).
Said out loud: S1: "ADMS ticket logging completeness differs by feeder class and drops during November-December mountain storms, so class-specific monthly fault rates must be recovered from complete substation SCADA totals against substation circuit-km mixes" (4 dependent steps left: cross-substation SCADA conservation regression per calendar month across all 32 substations, weighting/regularization robustness, projection onto 2028 circuit-km mix, and verification against SCADA Nov-Dec totals; a static-q one-fact fix still misses the call and keeps 50% of Step 1). S2: "RFI-Kit deployment in 2024-2026 suffered two-sided noncompliance correlated with unobserved field damage severity, so mandatory 2028 overhead restoration duration must be estimated via staggered depot delivery-wave instrumental variables scaled by first-stage compliance" (4 dependent steps left: reconstruct latest settled work-order revisions across pre/post-2024 archives, verify depot wave assignment & underground cable placebo, run two-way FE 2SLS first-stage/reduced-form/Wald scaling per overhead class, and project 100%-compliance baseline+delta; unscaled Wave DiD ITT misses the call by pushing October to `91.37%` and keeps 0% of Step 2). S3: "Monthly available fault-restoration crew capacity is dragged down by new-hire induction, lag-1 senior mentoring, and retirement handovers rather than scaling strictly with headline FTE headcount" (4 dependent steps left: aggregate weekly depot timesheets and transfer ledgers to monthly stock/flow series, separate contemporaneous hires, lag-1 mentoring hires, and retirement exits alongside seasonal leave patterns, validate on spiky-churn months, and project onto the 2028 monthly roster plan; a hires-only one-fact fix keeps 0% of Step 3).
Worth: S1 dropped alone moves `2028-07` by `10.7 pp` (`13.5x` family spread `0.794 pp`, band `90.22%` to `91.80%`); S2 dropped alone moves `2028-12` by `25.3 pp` (`22.9x` family spread `1.10 pp`, band `101.96%` to `104.16%`); S3 dropped alone moves `2028-11` by `41.4 pp` (`16.3x` family spread `2.54 pp`, band `105.70%` to `110.78%`).
Regimes: Each step's structural check covers historical 2022-2026 regimes across all 32 substations, 16 depots, and 60 calendar months, while 2028's combined monthly utilization ratio `U(m)` is purely forward-facing (never observed in history). Underground cable (`URBAN_CABLE`) provides an in-archive physical placebo for Step 2 (`delta = 0.00 hr`, untouched by overhead RFI-Kits), and spiky historical turnover months (`hires >= 16` or `exits >= 12`) identify the Step 3 flow slopes outside the deciding 2028 Q4 retirement wave.
Sharp: (1) Why each stump is analytical: all three turn on estimator/identification choices (deconvolving class mix from aggregate totals, instrumental-variables causal scaling under two-sided noncompliance, and stock-vs-flow distributed-lag capacity modeling) that fail on perfectly clean data under textbook defaults. (2) No validation handle scores the 2028 target: no file contains true class-level fault counts, true 100%-deployment 2028 durations, or 2028 monthly capacity realizations. (3) Both sides forced: dropping S1/S2/S3 alone yields three distinct wrong calls (`Nov+Dec`, `None`, `Dec only`) while over-correcting any single stump pushes `2028-10` above `85.0%` (`91.37%` to `123.24%`). (4) Five consecutive seeds (`22121..22125`) all clear `CORE PASS level 5` with `0/343` estimator-combination flips on every seed. (5) Zero closed strategies (`skeleton.py` 0 BLOCK, 0 WARN) and zero house-template framing (`multi_period_trajectory_or_timing` / `timing_or_schedule_choice`, non-additive product/ratio combination).
Earns: Golden `100`; Step 1 lost alone `57`; Step 2 lost alone `58`; Step 3 lost alone `65`; Step 1 + Step 2 lost `30` (target `0.30` even if a strong solver cracks Step 3!); Step 1 + Step 3 lost `37`; Step 2 + Step 3 lost `38`; reflex route `10`; rigorous standard route `10`; calibrated `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Steiermark Netzbetrieb GmbH (`Styria, Austria`, `EUR`, as-of `2027-06-18`, closed operational archives `2022-01-01` through `2026-12-31`, planning year `2028`), serving 32 mixed-class 110/20 kV substations (`Graz-West` through `Wildon`) and 16 regional field depots (`Graz-Nord` through `Radkersburg-Mur`) across `30,800` planned 2028 circuit-km (`10,800` Alpine Overhead, `10,400` Valley Overhead, `9,600` Urban Cable) and `308 -> 360` lineworker FTE. Personas (from `guard.py names --geo austria --seed 22121`): Eda Steinlechner, Marc Martin, Michaela Hagen, Carlo Reichmann, Ajna Grassl, Sandro Heinz, Amelie Boeck, Lilli Heindl.
Frozen: Seed `22121`; exact `core.py` simulation parameters (`TRUE_RATE_PER_100KM`, `BASE_KM_TOTALS_2022`, `PLAN_KM_TOTALS_2028`, `TRUE_D0`, `TRUE_DELTA_RFI`, `TRUE_BETA_FTE`, `TRUE_C_H0`, `TRUE_C_H1`, `TRUE_C_EX`, `SEASON_CAP_ADJ`, `PLAN_FTE_2028`, `PLAN_HIRES_2028`, `PLAN_EXITS_2028`, `PLAN_HIRES_DEC2027`, `THRESHOLD_PCT = 85.0`); 32 substations, 16 depots, 28,000 work orders; exact golden estimators (Step 1 Poisson-variance WLS cross-substation SCADA conservation, Step 2 two-way FE 2SLS using depot procurement wave assignment, Step 3 monthly stock + contemporaneous hires + lag-1 hires + exits OLS with calendar-month indicators); 2028 call = first breach `2028-07`, breaching months `2028-07`, `2028-11`, `2028-12`.
Files: Twelve usable files across eight formats under `target/` (zero boilerplate mixed-date/batch-retry/TEST-CANCELLED opening):
  1. `stnb_grid_operations.sqlite` (SQLite database, 3 tables: `scada_monthly_trips` 1,920 rows of 100%-complete substation monthly breaker trips; `oms_adms_fault_tickets` ~41k rows of incomplete class-tagged fault tickets spanning the July 2024 OMS->ADMS cutover where pre-cutover `duration_val` is local-time minutes and post-cutover is UTC seconds; `substation_circuit_inventory` 1,920 substation-month rows of `ALPINE_OVERHEAD`, `VALLEY_OVERHEAD`, `URBAN_CABLE` circuit-km).
  2. `field_crew_timesheets_2022_2026.csv` (large messy CSV #1, ~32,400 depot-week-shift rows summing to monthly active lineworker FTE and net available emergency restoration crew-hours, with Austrian shift-code transitions and retroactive payroll restatement rows keyed by `entry_revision`).
  3. `feeder_hourly_weather_load_2022_2026.csv` (large messy CSV #2, 43,824 hourly Styrian weather & feeder load rows 2022-2026, spanning a Jan 2025 `kVA` apparent-power to `MW` real-power telemetry header/unit cutover with `power_factor`).
  4. `stnb_2028_network_and_roster_plan.xlsx` (4-sheet Excel workbook: `2028 Substation Circuit Plan`, `2028 Monthly Roster Plan`, `Depot Procurement Waves`, `Threshold Schedule`).
  5. `work_order_dispatch_revisions_2024_2026.jsonl` (append-only NDJSON stream of 2024-2026 work-order closures with `revision_seq` updates where latest settled revision carries final crew-hours, `rfi_kit_used`, depot, class, and storm covariates).
  6. `work_order_dispatch_archive_2022_2023.csv` (pre-rollout 2022-2023 closed work orders in legacy flat schema).
  7. `depot_roster_transfers_2022_2026.tsv` (tab-separated monthly depot hires, exits, internal transfers, and apprentice cohort start dates across 16 depots x 60 months; internal depot-to-depot transfers net to zero system-wide and must not be double-counted as external hires/exits).
  8. `stnb_2028_mutual_aid_trigger_standard.pdf` (1-page governing standard `STNB-OPS-2028-MA`, built via LibreOffice Writer `officepdf.py`, pinning WHAT each quantity means, exact 2022-2026 archive window, as-of `2027-06-18`, 2028 100% mandatory RFI-Kit policy, `U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100`, `85.0%` mobilization ceiling, strict exclusions of commercial feed-in tariff settlements and preventive lab assays, and required CSV/workbook outputs; NEVER naming any statistical method or trap).
  9. `control_room_cutover_notes_2024.txt` (plain-text IT/SCADA operations changeover note from Michaela Hagen documenting the July 2024 OMS->ADMS schema cutover, `revision_seq` latest-settled convention in NDJSON dispatches, and Jan 2025 kVA->MW weather-logger cutover, without ever mentioning statistical biases or estimation methods).
  10. `austrian_shift_calendar_2022_2028.csv` (Austrian public holidays, Styrian standby shift tiers, and monthly calendar working-day counts).
  11. `pv_feedin_tariff_settlements_2026.xlsx` (unlabelled distractor #1: 2026 EAG/OeMAG residential PV feed-in tariff payout settlements across Styrian districts, outside restoration capacity).
  12. `transformer_dissolved_gas_lab_assays_2026.json` (unlabelled distractor #2: 2026 biennial 110 kV power transformer oil dissolved-gas chromatography assays across the 32 substations, outside emergency fault dispatch).
Never filed: Never mention class-specific ADMS capture rates, severity confounding, instrumental variables, 2SLS, Wu-Hausman, compliance scaling, onboarding/mentoring drag coefficients, or any shortcut name in `prompt.txt`, `stnb_2028_mutual_aid_trigger_standard.pdf`, `control_room_cutover_notes_2024.txt`, or `metadata.json`. Never ship any data dictionary, readme, or pre-computed rate/duration/capacity summary.
Goldens: Two authentic deliverables under `golden/` (zipped cleanly into `golden.zip`):
  - `stnb_2028_monthly_utilization_timeline.csv`: 12 monthly rows (`2028-01`..`2028-12`) with `month`, `mobilization_call`, `capacity_load_pct`, `margin_vs_85_pct`, `required_crew_hours`, `available_crew_hours`, `alpine_faults`, `valley_faults`, `urban_faults`, `first_breach_month`, `portfolio_recommendation`.
  - `stnb_2028_mobilization_schedule_model.xlsx`: opens on `Mobilization Timeline` (call sentence in row 2, 12-month live formula table linked to calculation sheets, embedded matplotlib utilization-trajectory chart showing the `85.0%` ceiling), followed by domain-native tabs `Substation Fault Conservation`, `RFI-Kit Wave Analysis`, `Lineworker Capacity Plan`, `Operating Plan Inputs`, and `Method & Archive Notes` (zero internal scaffold tabs). Every number emitted from `generator/figures.json`.
Free: Realistic Styrian substation coordinates/voltages, realistic work-order note strings, authentic Austrian shift codes, exact layout/styling of the Excel workbook and chart, and non-deciding benign metadata texture.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2028 monthly fault arrivals by feeder class (`Lambda_c`) | hard | S1 | 2028 annual Alpine Overhead `3,015` faults (`3,000` to `3,035`), annual Urban Cable `1,774` faults (`1,724` to `1,824`), November Alpine `448.6` faults (`445.7` to `463.2`), July Urban `335.5` faults (`331.4` to `343.0`) | 28.0 |
| Independent step 2: Mandatory 2028 100%-deployment RFI-Kit restoration duration per fault (`D_c`) | hard | S2 | Post-rollout Alpine Overhead `13.53` crew-hrs/fault (`13.44` to `13.73`), Valley Overhead `9.20` crew-hrs/fault (`9.099` to `9.260`), Alpine causal saving `3.18` hrs (`2.924` to `3.301`), Valley causal saving `2.30` hrs (`2.144` to `2.446`), Urban Cable `8.41` hrs (0.00 placebo) | 27.0 |
| Independent step 3: Projected 2028 monthly net available emergency restoration crew-hours (`Cap_avail`) | hard | S3 | 2028 Oct `10,148` crew-hrs (`10,100` to `10,360`), Nov `8,060` crew-hrs (`7,979` to `8,309`), Dec `11,173` crew-hrs (`11,020` to `11,210`), and Q4 turnover capacity drag `10,431` crew-hrs (`10,080` to `10,560`) | 20.0 |

Pair test: Every graded figure belongs exclusively to one step and is mathematically invariant (`0.0000` shift) when any other step's stump is lost (`core.py` Pair Test PASS). Dropping Step 1 alone delays the first breach from `2028-07` to `2028-11` (`Jul 80.32%`, `Nov 93.35%`, `Dec 86.75%`); dropping Step 2 alone collapses all twelve months below `85.0%` (`Jul 73.39%`, `Nov 81.78%`, `Dec 77.75%`, zero breaches); dropping Step 3 alone leaves only `2028-12` above `85.0%` (`Jul 84.75%`, `Nov 66.87%`, `Dec 87.09%`). Every pair lost fails both the call and at least 47 points of step weight (`Step1+Step2 = 30`, `Step1+Step3 = 37`, `Step2+Step3 = 38`).
Combine: For each 2028 calendar month `m`, multiply projected class fault arrivals `Lambda_c(m)` (`faults/month`, Step 1) by mandatory 100%-deployment restoration duration `D_c` (`crew-hours/fault`, Step 2), sum required restoration workload across all three feeder classes (`crew-hours/month`), and divide by projected net available emergency crew-hours `Cap_avail(m)` (`crew-hours/month`, Step 3) times `100` to obtain `U(m)`. Months with `U(m) >= 85.0%` (`2028-07` at `91.01%`, `2028-11` at `108.24%`, `2028-12` at `103.06%`) trigger mutual-aid mobilization; `2028-07` is the first breach month. Monthly `U(m)` is a Combine figure and is never graded as a step item.
Points shape: Step 1 `28.0` (two 14.0-pt items), Step 2 `27.0` (two 13.5-pt items), Step 3 `20.0` (two 10.0-pt items), total step share `75.0` (every step 20 to 30, largest item `14.0 < 20`), Recommendation `15.0`, Instruction Following `10.0` (`100.0` exact). One hard step lost earns `57 / 58 / 65`; any two hard steps lost earn `30 / 37 / 38` (`<= 45`); reflex and rigorous standard routes earn `10` (`<= 35`).

## Alternative paths

Valid routes:
1. Step 1 Poisson MLE / unweighted OLS / light Ridge / Huber IRLS / Trimmed WLS / 2023-2026 window on cross-substation SCADA conservation: all six land inside Step 1's tight bands (`Alpine 3,005..3,029`, `Urban 1,741..1,807`, `Nov Alpine 448.6..460.3`, `Jul Urban 333.4..341.0`) and preserve the exact 2028 call (`Jul, Nov, Dec`; `0` flips).
2. Step 2 Post-2024 Wald ratio / covariate-augmented 2SLS / cohort-specific IV / Huber-trimmed 2SLS / LIML / 2023-2026 2SLS using depot procurement waves: all six land inside Step 2's bands (`D_Alpine 13.49..13.68`, `D_Valley 9.13..9.23`, `Sav_Alpine 2.99..3.24`, `Sav_Valley 2.19..2.40`) and preserve the exact 2028 call (`0` flips).
3. Step 3 Seasonal-Ridge / Huber IRLS / Tukey Biweight / churn-WLS / 3-harmonic seasonal / 2023-2026 window including contemporaneous hires, lag-1 hires, and exits: all six land inside Step 3's bands (`Oct 10,141..10,317`, `Nov 8,034..8,254`, `Dec 11,054..11,177`, `Q4 drag 10,163..10,481`) and preserve the exact 2028 call (`0` flips).

Wrong approaches:
1. Substation-month pro-rata ADMS gross-up (Step 1) combined with covariate+FE As-Treated OLS (Step 2) and FTE+month-FE+trend stock regression (Step 3): predicts zero 2028 breaches (`Jul 64.94%`, `Oct 44.91%`, `Nov 45.91%`, `Dec 58.80%`; `Alpine 1,387`, `D_Alpine 9.94`, `Cap_Nov 13,047`). Ruled out by three cross-archive checks: pro-rata produces an impossible `+1.91` Urban fault-rate gap between alpine and urban substations and `10.56` Nov-Dec SCADA RMSE (`vs 4.84`); As-Treated OLS fails Wu-Hausman endogeneity (`t = -20.45`) and overshoots reduced-form Wave ITT by `2.46x` (`3.26` vs `1.32 hr`); stock FTE regression fails historical high-turnover months (`660.6` vs `41.7 crew-hrs` RMSE).
2. Staggered-wave DiD ITT without first-stage compliance scaling (Step 2 alone): understates mandatory 100%-deployment RFI-Kit savings (`1.32 hr` Alpine, `0.98 hr` Valley -> `D_Alpine 15.31`, `D_Valley 10.56`), pushing `2028-10` to `91.37% >= 85.0%` and triggering an unwarranted October mobilization. Ruled out by `STNB-OPS-2028-MA` Section 3 (requiring expected duration under mandatory 100% 2028 deployment rather than partial ~42% pilot compliance) and direct first-stage compliance measurement (`fs_pi = 0.416` Alpine, `0.428` Valley).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2022-2026 Steiermark operational archives (`1,920` SCADA substation-months, `28,000` latest-revision work orders across pre/post-2024 archives, `60` monthly net-external roster and crew-hour totals) | assembly-reconciliation | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 1-2 & `control_room_cutover_notes_2024.txt` | exact (`0` drift on active conformed totals) | method shortcut: treats raw OMS minutes and ADMS seconds on one scale or sums unrevised NDJSON append rows and internal depot transfers | - | Instruction following (10 pts) |
| R2 | Projected 2028 monthly system fault arrivals by feeder class (`Alpine 3,015/yr`, `Urban 1,774/yr`, `Nov Alpine 448.6`, `Jul Urban 335.5`) | missingness-measurement | Complete substation SCADA monthly breaker totals (`scada_monthly_trips`) vs `substation_circuit_inventory` & `stnb_2028_network_and_roster_plan.xlsx` | `Alpine 3,000..3,035`, `Urban 1,724..1,824`, `Nov Alp 445.7..463.2`, `Jul Urb 331.4..343.0` (`>= 3%` floor on grading) | self-confirming check: pro-rata scales each substation-month's ADMS class mix to match SCADA totals 100%, masking differential class capture and cutting Alpine by 54% (`1,387`) | R1 | Step 1 result (28.0 pts) |
| R3 | Mandatory 2028 100%-deployment RFI-Kit restoration duration & causal savings (`D_Alpine 13.53 hr`, `D_Valley 9.20 hr`, `Sav_Alpine 3.18 hr`, `Sav_Valley 2.30 hr`, `D_Urban 8.41 hr`) | causal-reasoning | Randomized depot procurement waves (`WAVE_1_2024..WAVE_4_2028`) in `stnb_2028_network_and_roster_plan.xlsx` & `STNB-OPS-2028-MA` Sec 3 | `D_Alp 13.44..13.73`, `D_Val 9.10..9.26`, `Sav_Alp 2.92..3.30`, `Sav_Val 2.14..2.45` (`>= 3%` floor) | method shortcut: fits covariate + depot/month-FE As-Treated OLS (`D_Alp 9.94`, `Sav_Alp 7.83`) that beats 2SLS in 5-fold CV while ignoring unobserved severity selection, or stops at unscaled Wave ITT (`D_Alp 15.31`) | R1 | Step 2 result (27.0 pts) |
| R4 | Projected 2028 monthly net available emergency restoration crew-hours & Q4 turnover drag (`Oct 10,148`, `Nov 8,060`, `Dec 11,173`, `Q4 drag 10,431` crew-hrs) | modeling | Monthly net available emergency hours in `field_crew_timesheets_2022_2026.csv`, external hires/exits in `depot_roster_transfers_2022_2026.tsv`, & `2028 Monthly Roster Plan` | `Oct 10,100..10,360`, `Nov 7,979..8,309`, `Dec 11,020..11,210`, `Q4 drag 10,080..10,560` (`>= 3%` floor) | stopped at the first story: fits `Cap_avail ~ FTE + month_FE + trend` (`R^2 ~ 0.96`), projecting `Nov 13,047` crew-hrs (`+62%`) and missing the generational retirement/mentoring trough | R1 | Step 3 result (20.0 pts) |
| R5 | 2028 mutual-aid mobilization timeline: first breach `2028-07`, breaching months `2028-07` (`91.01%`), `2028-11` (`108.24%`), and `2028-12` (`103.06%`); all nine other months including `2028-10` (`81.36%`) below `85.0%` | synthesis | `STNB-OPS-2028-MA` Sec 1 workload-to-capacity ratio & `85.0%` statutory mobilization ceiling | exact calendar month set (`2028-07`, `2028-11`, `2028-12`; `0/343` variant flips) | unfinished chain: combines distorted fault mix, overstated RFI savings, or stock-only capacity to predict zero breaches (`calibrated`), delay first breach to November (`S1`), or mobilize prematurely in October (`S2 ITT`) | R2, R3, R4 | Final recommendation (15.0 pts) |

Carry-forward: Step 1 owns `S1_Ann_Alpine`, `S1_Ann_Urban`, `S1_Nov_Alpine`, `S1_Jul_Urban` (moved solely by `S1`); Step 2 owns `S2_D_Alpine`, `S2_D_Valley`, `S2_Sav_Alpine`, `S2_Sav_Valley` (moved solely by `S2`); Step 3 owns `S3_Cap_Oct`, `S3_Cap_Nov`, `S3_Cap_Dec`, `S3_Q4_Drag` (moved solely by `S3`). No graded figure combines two steps.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed Styrian archives | Missed | Right | Right |
| R2 Projected 2028 fault arrivals by class (S1) | Missed | Missed | Right |
| R3 Mandatory 2028 RFI-Kit durations (S2) | Missed | Missed | Right |
| R4 Projected 2028 available crew-hours (S3) | Missed | Missed | Right |
| R5 2028 mutual-aid mobilization call (REC) | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming S1 (differential ADMS capture) or S2 (RFI-Kit compliance selection) or S3 (turnover capacity drag) rescues at most 1 of 5 results (`<= 28` pts on top of IF `10` -> `<= 38/100`, still missing the call)
Pair estimate: 10.0 on the v6 rubric under the rigorous standard route (and 30.0 if a frontier run cracks Step 3 while missing Steps 1 and 2, well below 45)

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Reference window and as-of cutoff | Include partial 2027 entries vs closed 2022-2026 archives as of `2027-06-18` | Closed `2022-01-01` through `2026-12-31` archives evaluated as of `2027-06-18` | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 1 |
| SF2 | Mobilization threshold boundary (`85.0%`) | Strictly greater (`> 85.0%`) vs greater-or-equal (`>= 85.0%`) | `U(m) >= 85.0%` triggers mutual-aid mobilization (`same call`: nearest month is `81.36%` vs `91.01%`) | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 1 & `same call` |
| SF3 | Workload-to-capacity combination formula | Additive index vs exact physical ratio `U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100` | Exact physical ratio `U(m)` in percent | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 1 |
| SF4 | OMS-to-ADMS July 2024 schema cutover units | Treat raw `duration_val` uniformly vs convert pre-cutover minutes and post-cutover seconds to hours | Convert pre-2024-07-01 minutes (`/60`) and post-2024-07-01 seconds (`/3600`) | `control_room_cutover_notes_2024.txt` Sec 1 |
| SF5 | NDJSON work-order revisions (`revision_seq`) | Include all append rows vs keep highest `revision_seq` per `work_order_id` | Keep highest settled `revision_seq` per `work_order_id` | `control_room_cutover_notes_2024.txt` Sec 2 |
| SF6 | Internal depot transfers in roster TSV | Count depot-to-depot transfers as hires/exits vs count only external hires and external departures | System-wide external hires and external departures only (internal transfers net to zero) | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 4 & `depot_roster_transfers_2022_2026.tsv` `transfer_type` |
| SF7 | Excluded non-restoration records | Include PV tariff settlements or transformer DGA assays vs exclude them | Exclude `pv_feedin_tariff_settlements_2026.xlsx` and `transformer_dissolved_gas_lab_assays_2026.json` | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 1 exclusions |
| SF8 | Fault-arrival source basis (Step 1) | Raw ADMS tickets or substation pro-rata gross-up vs total physical substation faults by class | Total physical faults recovered from complete SCADA breaker totals across 32 substations | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 2 ("all physical 110/20 kV faults") & SCADA Nov-Dec conservation RMSE (`4.84` vs `10.56`) |
| SF9 | Step 1 conservation estimator choice | Poisson-variance WLS vs OLS vs Poisson MLE vs Ridge vs Huber vs Trimmed WLS vs 2023-2026 | Poisson-variance WLS (`same call` across all 7 variants, max spread `0.79 pp` on Jul) | `same call` |
| SF10 | 2028 RFI-Kit duration estimand (Step 2) | Observed pilot mean / As-Treated OLS / unscaled Wave ITT vs expected duration under mandatory 100% 2028 deployment | Expected restoration duration under mandatory 100% overhead deployment (`D0 + delta_IV`) | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 3 ("mandatory 100% RFI-Kit deployment on all overhead feeders starting 1 January 2028") & Wu-Hausman (`t=-20.45`) / ITT consistency |
| SF11 | Step 2 IV estimator choice | 2SLS two-way FE vs Wald post-2024 vs covariate-augmented 2SLS vs cohort IV vs Huber 2SLS vs LIML vs 2023-2026 | 2SLS two-way FE (`same call` across all 7 variants, max spread `1.10 pp` on Dec) | `same call` |
| SF12 | Step 3 capacity model choice | OLS vs seasonal-Ridge vs Huber vs Tukey biweight vs churn-WLS vs 3-harmonic vs 2023-2026 (all with FTE + h0 + h1 + exits) | OLS with FTE, hires, lag-1 hires, exits, and month indicators (`same call` across all 7 variants, max spread `2.54 pp` on Nov) | `same call` |
| SF13 | Step 3 stock-only vs turnover-flow specification | Stock `FTE + month_FE + trend` vs stock + turnover flows (`h0, h1, exits`) | Stock + turnover flows (`h0, h1, exits`) | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 4 ("net available emergency crew-hours after induction, mentoring, and departure handover commitments") & spiky-churn RMSE (`41.7` vs `660.6`) |
| SF14 | Step 2 urban underground cable treatment | Apply overhead RFI-Kit saving to underground cables vs zero RFI-Kit effect on `URBAN_CABLE` | Zero RFI-Kit effect on `URBAN_CABLE` (`8.41` crew-hrs/fault) | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 3 ("overhead feeders only") & zero observed `rfi_kit_used` on underground faults |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory mutual-aid utilization ceiling | `85.0%` (`U(m) >= 85.0%`) | `stnb_2028_mutual_aid_trigger_standard.pdf` Sec 1 & `stnb_2028_network_and_roster_plan.xlsx` (`Threshold Schedule`) |
| 2028 planned circuit-km by feeder class | `10,800` Alpine Overhead, `10,400` Valley Overhead, `9,600` Urban Cable (`30,800` km total) | `stnb_2028_network_and_roster_plan.xlsx` (`2028 Substation Circuit Plan`) |
| 2028 monthly roster plan (`FTE`, `external_hires`, `external_exits`, `Dec 2027 hires = 6`) | `FTE 308..360`, Nov peak `34` hires / `44` retirements | `stnb_2028_network_and_roster_plan.xlsx` (`2028 Monthly Roster Plan`) |
| Staggered depot RFI-Kit procurement wave dates (`Waves 1-4`) | `2024-01-01`, `2025-01-01`, `2026-01-01`, `2028-01-01` across 16 depots | `stnb_2028_network_and_roster_plan.xlsx` (`Depot Procurement Waves`) |
| Monthly class fault rates per 100 circuit-km (Step 1) | Estimated via cross-substation SCADA conservation (`scada_monthly_trips`) | Measured across 7-variant conservation battery (spread `0.79 pp` on `2028-07`) |
| Mandatory 100% RFI-Kit durations and causal savings (Step 2) | `D_Alpine 13.53`, `D_Valley 9.20`, `D_Urban 8.41` crew-hrs/fault | Measured across 7-variant staggered-wave IV battery (spread `1.10 pp` on `2028-12`) |
| Lineworker stock and turnover drag coefficients (Step 3) | `beta_FTE ~ 38`, `h0 ~ -64`, `h1 ~ -44`, `exits ~ -40` crew-hrs/person | Measured across 7-variant turnover battery (spread `2.54 pp` on `2028-11`) |
| Pre/post-cutover time and power unit conversions | `60 min = 1 hr`, `3,600 s = 1 hr`, `MW = kVA * power_factor / 1,000` | `control_room_cutover_notes_2024.txt` Sec 1 & Sec 3 |

Variant battery: 20 primary variants (plus all `7 x 7 x 7 = 343` cross-step estimator combinations across Step 1 conservation, Step 2 staggered-wave IV, and Step 3 turnover-drag models), all filing one answer (`first breach 2028-07`; breaching months `2028-07`, `2028-11`, `2028-12`; `0` flips across all 343 combinations and across 5/5 consecutive seeds `22121..22125`).

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: timeline
Weight: modeling
Data-native sentence: Determining which 2028 calendar months require Steiermark Netzbetrieb GmbH to mobilize mutual-aid emergency restoration crews hinges on conforming multi-format SCADA/OMS/ADMS, work-order revision, and roster ledgers to estimate class fault arrivals from aggregate SCADA totals, causal 100%-deployment RFI-Kit restoration duration from staggered procurement waves under severity-selected noncompliance, and net emergency crew capacity under autumn retirement and apprentice onboarding drag.
People: Eda Steinlechner, Marc Martin, Michaela Hagen, Carlo Reichmann, Ajna Grassl, Sandro Heinz, Amelie Boeck, Lilli Heindl (`guard.py names --geo austria --seed 22121`).

## Data provenance

Source: Synthetic generator (`task22/generator/`) simulating Steiermark Netzbetrieb GmbH's 2022-2026 operational systems (SQLite SCADA/OMS/ADMS databases, append-only NDJSON dispatch revisions, weekly depot timesheets, hourly weather/load loggers, and TSV roster transfers).
Behaves like the real thing: Yes; every archive is generated forward from physical Styrian grid faults, storm weather, depot procurement waves, and lineworker staffing dynamics with no generator constant leaked or target-specific effect planted.
Genuine patterns: Alpine winter wet-snow and summer convective lightning seasonality, urban July cable thermal peak, cross-substation geographic class heterogeneity, depot-level baseline duration heterogeneity, and historical hiring/retirement cohort cycles across all 60 months.
Problems by process: July 2024 OMS-to-ADMS cutover (local minutes -> UTC seconds), append-only NDJSON work-order revision trails (`revision_seq`), Jan 2025 feeder weather logger transition (`kVA` -> `MW`), internal depot-to-depot transfers netting to zero system-wide, and uneven ADMS ticket drop during mountain storms.
Breadth: 32 Styrian substations, 16 field depots, 60 historical months, 28,000 work orders, ~32,400 depot-week-shift timesheet rows, 43,824 hourly weather/load rows, and 12 forward 2028 calendar months.

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> causal-reasoning -> modeling -> synthesis
Question form: when
Nearest build: `ag_task2 v3` (spent) / `task7 v13` (on file), `severity none` on `skeleton.py`, max driver similarity `0.04` (`0 BLOCK` on `template_check.py`). Unlike the retired house template (coded regional units + boilerplate CSV cleaning + additive channels summed vs threshold + uniform closeout grid), Arch 12 asks a `when` timeline question (`multi_period_trajectory_or_timing` / `timing_or_schedule_choice`), combines three distinct physical units via a non-additive workload/capacity ratio, uses 8 distinct file formats with schema-cutover/revision-stream hygiene, and ships domain-native workbook tabs.

## Tried and rejected

- Architecture 1 (2026-11-12, Delmont Power and Light): spent on first platform round; both runs landed exact call and all priced judgments unprompted (`runs/arch1_triage.md`).
- Architecture 2 (2026-11-13, Brandvold Public Utilities gas balance): returned at review (reward 71.0, stumped type match failed); only unauthorized-use screen held (`L47`), one hard step carried the call.
- Architecture 3 (2026-12-08, draft gas balance): withdrawn at architect Part D audit before card registration; repaired-leak walk-back catch failed.
- Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI): spent on first single-response run (`runs/arch4_run1_unfinished.md`); cracked Steps 1 and 2 unprompted, missing only Step 3 (`57.5/100`).
- Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7): spent on first run (`runs/v5_run1.md`, `runs/v5_triage.md`); cracked Steps 1 (`R130`) and 2 (`R131`), losing only Step 3 (`~60/100`).
- Architecture 6 (2026-12-11, Sjeverojadranska Distribucija 2027 commercial-loss cover): spent on first run (`runs/v6_run1.md`, `runs/triage.md`); cracked Steps 1 (`R141`) and 2 (`R142`), missing only Step 3 (`L129`, `~75/100`, Holistic Audit v6 score 2).
- Architecture 7 (2026-12-11, Red Austral de Transmision S.A., Chile): retired before submission after 2026-12-11 closed-strategy and house-template audit (OS-21, OS-03, 5/6 house-template tells).
- Architecture 8 (2026-12-12, Caledonian Grid Transmission Ltd, Scotland): spent on first run (`runs/arch8_run1.md`, `runs/arch8_triage.md`); cracked all 3 mechanisms unprompted (`R160-R162`, `80/100`, Holistic Audit v6 score 2).
- Architecture 9 (2026-12-12, Rete Elettrica Padana S.A., Northern Italy): spent on first run (`runs/arch9_run1.md`, `runs/arch9_triage.md`); 44m stdlib rollout cracked S1 (`R179`) and S2 (`R180`), while S3 (`L143`, `anchored_second_reading` under legacy prior shift) held 0/5 (`75/100`, Holistic Audit v6 score 2).
- Architecture 10 (2026-12-12, Pohjanmaa Alueverkko Oy, Finland): reached READY (`NO LEAK`, `DETERMINISTIC / APPROVE`), then replaced 2026-12-13 before upload after sibling draw pushed its lessons onto `skeleton.house_lesson` warnings.
- Architecture 11 (2026-12-13, Redes Eletricas do Tejo e Norte, S.A., Portugal): spent on first single-response run (`runs/arch11_run1.md`, `runs/arch11_triage.md`, `runs/arch11_holistic_check_v6.md`); Response 1 missed the Coimbra award solely via Step 2 (`E2`, `L147`, 1/6 in band) while cracking Step 1 (`R184` pooled-suffix Tobit MLE bypassing busbar metering), Step 3 (`R185` GHI=0 CLPU + direct reclose division), and Step 4 core segment floor (`R186`); Holistic Audit v6 failed (score 2, `0.66`, correctness passed, determinism pinned); run-triage `REDESIGN` (`57.0` strict / `66.0` corelib). Re-rooted to Architecture 12 on a completely non-templated multi-period timeline shape (`multi_period_trajectory_or_timing` / `timing_or_schedule_choice`) per Michael's 2026-12-13 anti-templating ruling.
