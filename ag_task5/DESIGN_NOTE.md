# ag_task5 (v3): Lindholmen Precision Assembly AB 2027 Ergonomic Workstation Redesign Designations

## Draw

Subdomain: Human Factors & Ergonomics (safety incident and error analysis)
Analysis type: Root-Cause Analysis
Answer shape: A monitoring rule (`monitoring-rule`)
Weight: Hard-to-measure: reconstructing multi-day biomechanical fatigue carryover across rotating shift calendars and lifted SKU tonnage logs, estimating unrecorded cell-specific operator attrition from badge-log survivor cohorts against cumulative training certifications, and fitting right-censored Weibull wear-out survival to project replace-on-removal DC nutrunner conversion across seven Gothenburg electromechanical assembly cells.
Data-native sentence: Trailing 2026 safety averages, static single-shift lifted-mass regressions, zero-attrition roster aging, and constant-hazard tool replacement models misclassify Gothenburg assembly cells because musculoskeletal overexertion accumulates convexly from residual biomechanical fatigue carried across compressed shift blocks under flat daily tonnage, cognitive assembly errors depend on cell-specific unrecorded attrition inferred from surviving certification cohorts feeding a cumulative-shift learning curve, and replace-on-removal DC nutrunner conversion is governed by right-censored Weibull wear-out over each active pneumatic wrench's cumulative operating hours and 2027 station duty.
People: Maria Berglund, Sven Eklund, Sami Wallin, Frida Claesson, Anneli Torstensson, Cecilia Westerlund, Anders Lindquist

## Stump screen

Three strictly independent raw-operations human-factors estimation subsystems screened against all 22 tests (off the 45 closed cards of 2026-11-21, not a reflex in `precedents.json` R01-R112, nothing filed in policy, clean-data test, two records, waved-through assumption with precedent, plausible shallower story passing within-file checks, spans all 7 cells, worth >= 3x family spread, rival refuted by 2026 native-unit checks, golden fits blindly, no easier route, own open member, said out loud leaves >= 4 steps, rigorous standard route wrong, zero 2027 target observed, one-fact shortcut keeps 0%/33%/0%, two-sided over-correction fails, four run routes miss on both sides, forward window moves past history mean, zero construction tells, and `ae23e84` multi-unit setting-grid proof confirming no single shortcut setting lands >= 2 graded units of any step).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Multi-day exponential-recovery biomechanical fatigue carryover across rotating shift blocks (`repeated_exposure_response`) | L60, N03, L39: trailing 2026 EHS rates, static single-shift lifted-tonnage Poisson GLMs, or unweighted consecutive-shift streak counts accurately price 2027 musculoskeletal overexertion when daily tonnage stays flat | 172k-row `mes_work_order_executions_2024_2026.csv` joined to `part_sku_engineering_specs.csv`, 119k-row `badge_shift_attendance_log_2024_2026.csv`, `ehs_ergonomic_incident_log_2024_2026.csv`, and `production_schedule_and_staffing_2027.xlsx` (`2027_Crew_Shift_Calendar` + `2027_SKU_Production_Mix`); F1 2026 cell x prior-5d-load MAE 0.44 vs 1.64 trailing, 1.92 static-mass, 1.99 streak | none | kept |
| S2 Cell-specific unrecorded operator attrition from survivor cohort ages driving a cumulative-shift learning curve (`attrition_from_age_structure_of_survivors`) | L14, L12, L60: trailing QA error rates, zero-attrition Dec-2026 roster aging, or a single flat plant-wide attrition rate forecast 2027 cognitive assembly errors | 119k-row `badge_shift_attendance_log_2024_2026.csv` compared against `training_qualification_register_2026.csv` vintages and `qa_assembly_defect_log_2024_2026.csv` (F2 2026 held-out cell MAE 0.54 vs 1.86 trailing, 2.20 zero-attrition, 1.73 pooled attrition) | none | kept |
| S3 Right-censored Weibull wear-out survival governing replace-on-removal DC nutrunner conversion (`staggered_conversion_at_renewal`) | N11, N13, L46: trailing 2026 vibration rates, constant-hazard exponential removal rates, or uncensored failure-log-only averages accurately time 2027 replace-on-removal pneumatic-to-DC conversion | 560-tool `cell_tool_fleet_register_2026.csv` (256 right-censored active legacy wrenches) combined with 75-event `tool_overhaul_and_failure_log_2022_2026.csv`, `cell_tooling_exposure_2024_2026.csv`, `tool_vibration_incident_log_2024_2026.csv`, and `capital_ergonomics_plan_2027.xlsx` (F3 2026 age-quartile removal RMSE 0.094 vs 0.240 trailing, 0.119 const-hazard, 0.197 uncensored Weibull) | none | kept |
| S4 Seasonal ambient shop-floor temperature effect on hand-arm vibration | N12: cold Gothenburg winter shifts raise pneumatic trigger vibration incidents | `tool_vibration_incident_log_2024_2026.csv` | 9, 13 (immaterial < 0.25/1k, no open cell) | dropped |

## Deep reasoning

Task type: safety-incident-error-analysis (Root-Cause Analysis)
Domain test: Every graded quantity is industrial human-factors and occupational ergonomics engineering in events per 1,000 planned 2027 operator-hours: biomechanical tissue-fatigue carryover across consecutive heavy-load assembly shifts with rest-day recovery, human cognitive assembly errors driven by cumulative-shift skill acquisition and cell-specific operator turnover, and hand-arm vibration hazard governed by wear-out survival of serialized pneumatic impact wrenches replaced by zero-reaction DC nutrunners upon overhaul removal.
Swap: Replacing assembly cells, lifted part tonnage across rotating crew calendars, cumulative-shift operator learning curves, and serialized pneumatic-wrench wear-out removal logs with retail stores or financial accounts destroys every biomechanical recovery, human skill-acquisition, and industrial tooling-wear mechanism in the records.
Where the weight sits: Reconstructing three un-pre-digested human-factors operational exposures across raw factory systems (`mes_work_order_executions_2024_2026.csv`, `badge_shift_attendance_log_2024_2026.csv`, `cell_tool_fleet_register_2026.csv`, `tool_overhaul_and_failure_log_2022_2026.csv`) and forcing the winning estimators with native-unit 2026 out-of-time falsification checks (F1-F3) without a single structural equation or precomputed exposure column anywhere in the pack.
Layer 1: Q1-2024 legacy assembly-cell codes (`LPA-C1` through `LPA-C7`) mapped via `cell_code_crosswalk.csv`, mid-batch exact duplicate replay rows in the MES work-order (190) and badge shift-attendance (215) logs, 3 superseded `DRAFT_2026` immediate-scrap rows in `capital_ergonomics_plan_2027.xlsx` (`plan_status = APPROVED_2027`), and 3 unlabelled Gothenburg manufacturing distractors (`plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `LPA_Facility_Energy_Audit_2026.pdf`); all dates are uniform ISO `YYYY-MM-DD` and no cleaning item flips any cell designation.
Not one thing: Three completely disjoint subsystems on distinct axes (`when`, `who`, `unit`) open distinct cells (`PUMP-02` and `VALV-01` by S1, `ACTU-03` by S2, `SENS-05` by S3); fixing any one stump alone on the reflex route lifts v6 score from 10 to only 35/100 and still misclassifies two to three cells.
One-fact test: The single most helpful hint ("musculoskeletal overexertion accumulates convexly from multi-day biomechanical fatigue carried across consecutive heavy-load shifts with exponential rest-day recovery") rescues only Step 1 (1 of 3 hard steps, 25 points) while leaving Steps 2 and 3 wrong; moreover, the coded one-fact shortcut on every step (`ofs_S1` unweighted consecutive-shift streak count, `ofs_S2` pooled plant-wide attrition, `ofs_S3` uncensored failure-log-only Weibull ignoring right-censored survivors) keeps 0%, 33%, and 0% of its step figures respectively, and the `ae23e84` full setting-grid sweep confirms no single streak cutoff, flat attrition setting, constant exponential hazard, or deterministic age cutoff lands >= 2 graded units of any step.
Not semantics: Every term in `LPA_Ergonomic_Safety_Standard_2027.pdf` is a literal workplace safety accounting definition (`Total_Risk_Rate_2027 = MSD_Overexertion_Rate_2027 + Cognitive_Error_Rate_2027 + Tooling_Incident_Rate_2027`, all logged musculoskeletal overexertion severity tiers included per Sec 1.2(a), Mandatory Workstation Redesign iff `>= 20.00` events per 1,000 planned 2027 operator-hours); zero synthetic policy clauses or ambiguous rules exist.
Not rule application: The governing ergonomics standard defines only the three risk streams, the shared planned 2027 operator-hours denominator, and the 20.00 threshold; it states zero fatigue-carryover equation, zero learning-curve formula, zero attrition survival estimator, and zero Weibull wear-out formula.
Estimand: For each of Lindholmen Precision Assembly's seven Gothenburg assembly cells across Jan-Dec 2027, expected musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, combined total ergonomic risk rate (all per 1,000 planned 2027 operator-hours), and designation as Mandatory Workstation Redesign (`>= 20.00`) versus Routine Ergonomic Monitoring (`< 20.00`) per `LPA_Ergonomic_Safety_Standard_2027.pdf` Sections 1-2.
No decoy: No shipped file advocates a wrong method or plants a flawed formula; historical 2024-2026 EHS, QA, and vibration logs are genuine operational extracts whose trailing averages reflect 2026 shift rotations, staffing waves, and pre-replacement tool fleets rather than 2027 operating plans.
No replay: Every 2027 figure is an out-of-sample forward projection onto the 2027 crew shift calendars, 2027 SKU build schedules, 2027 staffing seat targets, and 2027 replace-on-removal station duty hours.
Pinned: Across 43 named blind cross-specification variants (Poisson MLE periodic steady-state and zero-fatigue Jan-1 boundary initialization, Negative Binomial MLE, exact daily-shift Log-Poisson, additive linear-plus-quadratic carryover, canonical log-link `log_lin_f` and `log_lin_f_init0`, 7-day log-link distributed lag `dlag7_log`, free-power MLE, unconstrained 7-day calendar-lag quadratic distributed lag, WLS, Huber, L1/LAD, non-parametric 2D lookup table, recent-24m S1; certification-vintage survival, badge-exit KM hazard, 35-month product-limit KM start and end-of-month, exact-day continuous badge hazard + EOM, joint survival-exit start and EOM, joint exact-plus-interval survival MLE + EOM, exact-day continuous joint survival + natural cubic spline + EOM, Wright power-law curve, non-parametric tenure bins, piecewise-linear spline, Huber curve, L1/LAD curve, recent-24m, end-of-month discrete exit, joint badge-KM + end-of-month S2; right-censored Weibull, Gamma, Log-Normal, Log-Logistic, Kaplan-Meier, Nelson-Aalen, piecewise-exponential, Empirical Bayes cell shrinkage, cell-FE Poisson, recent-36m S3; plus 4 joint cross-combinations; 2,550 full Cartesian combinations), all 2,550 combinations produce the exact same 7-cell designation (`REDESIGN`: `SEAL-07`, `VALV-01`, `PUMP-02`, `ACTU-03`; `MONITORING`: `SENS-05`, `GEAR-04`, `HYDR-06`), clearing 20.00 by >= 2.09 events per 1,000 operator-hours on the golden estimate (worst-case Cartesian clearance 0.46) while every rival fails native-unit 2026 falsification F1-F3 by 3.24x to 9.13x.
Run forecast: Frontier runs are expected to lose Step 1 via method shortcut (using trailing 2026 EHS rates, static single-shift lifted-tonnage regressions, or unweighted consecutive-shift streaks that miss `VALV-01`'s 3-on/1-off carryover and `HYDR-06`'s low-mass 5-on/2-off trap), Step 2 via method shortcut / unfinished chain (proven on BOTH v2 platform runs which scored 0/25 by aging Dec-2026 rosters with zero ongoing attrition), and Step 3 via method shortcut / censoring bias (projecting replace-on-removal DC conversion via trailing rates, constant-hazard fleet averages, or uncensored failure-log-only averages ignoring 256 right-censored active wrenches).
Strategy label: WORKS IN FORM (three-subsystem raw industrial human-factors workflow validated by 2026 held-out prior-load-stratified MSD rates, 2026 held-out cell QA error rates, and 2026 age-quartile fleet removal fractions)
Depth level: 5 on the client depth scale: three strictly independent hard steps on distinct axes (`when`, `who`, `unit`) opening distinct cells (`PUMP-02` and `VALV-01` by S1, `ACTU-03` by S2, `SENS-05` by S3) with 6 distinct wrong calls across the lattice and 3 distinct wrong calls across single-step drops.
Lesson: A model learns to integrate multi-day exponential-recovery tissue fatigue across rotating shift schedules under flat daily tonnage, infer unrecorded cell-specific operator attrition from surviving attendance cohorts against cumulative certification registers to project learning-curve defects, and fit right-censored wear-out survival across active and removed serialized tools to project staggered replace-on-removal modernization; all three deciding lessons (`repeated_exposure_response`, `attrition_from_age_structure_of_survivors`, `staggered_conversion_at_renewal`) are 100% open off the 45 closed cards of 2026-11-21 with zero accepted tasks on file (and Step 1 & Step 3 have 0 live builds on file).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 LPA raw factory archive (172,352 clean MES work orders, 118,853 clean badge shifts, 42 SKUs, 425 certifications, 560 active tools, 75 removals, legacy `LPA-C1..C7` mapped, 3 `DRAFT_2026` rows & 3 industrial distractors dropped) | assembly-reconciliation | Ergonomic standard & crosswalk | exact control totals | method shortcut: leaves duplicate replay rows or draft immediate-scrap proposals in scope | - | Step-by-Step |
| R2 | Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours for all 7 cells via multi-day fatigue carryover across 2027 crew shift calendars (`VALV-01 13.10`, `PUMP-02 12.47`, `SENS-05 7.49`, `GEAR-04 5.87`, `SEAL-07 4.25`, `HYDR-06 3.46`, `ACTU-03 2.51`) | modeling | 43-variant battery & F1 2026 check | PUMP 11.51-12.85; VALV 12.08-13.50; GEAR 5.69-6.12 | method shortcut (L60, N03, L39): trailing EHS or static-mass GLM puts PUMP at 6.64-8.57, VALV at 8.31-9.20, and GEAR at 8.20-10.83 | R1 | Step 1 (Ask 1) |
| R3 | Projected 2027 cognitive assembly error rate per 1,000 operator-hours for all 7 cells via survivor-cohort cell attrition and cumulative-shift learning curve (`ACTU-03 17.82`, `SEAL-07 12.35`, `GEAR-04 6.67`, `HYDR-06 6.28`, `VALV-01 5.83`, `PUMP-02 5.45`, `SENS-05 5.02`) | modeling | 43-variant battery & F2 2026 check | ACTU 17.23-18.36; SEAL 11.74-12.73; GEAR 6.25-7.05 | method shortcut (L14, L12, L60): zero-attrition roster aging or trailing QA puts ACTU at 13.55-15.60, SEAL at 9.51-11.62, and GEAR at 4.80-7.30 | R1 | Step 2 (Ask 2) |
| R4 | Projected 2027 hand-arm tooling incident rate per 1,000 operator-hours for all 7 cells via right-censored Weibull wear-out DC conversion (`SEAL-07 6.44`, `SENS-05 5.13`, `HYDR-06 4.75`, `PUMP-02 4.23`, `GEAR-04 4.05`, `VALV-01 3.26`, `ACTU-03 1.76`) | forecasting | 43-variant battery & F3 2026 check | SEAL 6.25-6.64; SENS 4.97-6.23 | dismissed own evidence (N11, N13, L46): trailing vibration or constant-hazard exponential puts SENS at 8.60-9.64 and SEAL at 7.24-7.41 | R1 | Step 3 (Ask 3) |
| R5 | Native-unit 2026 held-out falsification diagnostics (F1 prior-load MSD MAE 0.44, F2 cell QA MAE 0.54, F3 age-quartile removal RMSE 0.094; composite 1.00x vs rivals 3.24x-9.13x) | validation | 2026 held-out EHS, QA & fleet removal logs | composite <= 1.80x | dismissed own evidence (L46): evaluates static cell totals without prior-load stratification, 2026 attrition rollout, or age-quartile removal validation | R2, R3, R4 | Step-by-Step |
| R6 | Seven-cell 2027 ergonomic workstation designations (`REDESIGN`: `SEAL-07 23.05`, `VALV-01 22.20`, `PUMP-02 22.15`, `ACTU-03 22.09`; `MONITORING`: `SENS-05 17.65`, `GEAR-04 16.60`, `HYDR-06 14.49`) | synthesis | `Total = S1 + S2 + S3` vs `20.00` | exact designation slate | unfinished chain (L60): direct route misclassifies 6 of 7 cells; rigorous route misses all 3 open Redesign cells | R2, R3, R4, R5 | Recommendation |

Carry-forward: Zero graded figures sit across steps. Step 1 (25 pts) owns `S1_PUMP_msd_rate`, `S1_VALV_msd_rate`, `S1_GEAR_msd_rate` (moved solely by S1); Step 2 (25 pts) owns `S2_ACTU_cog_rate`, `S2_SEAL_cog_rate`, `S2_GEAR_cog_rate` (moved solely by S2); Step 3 (25 pts) owns `S3_SEAL_vib_rate`, `S3_SENS_vib_rate` (moved solely by S3); Final Recommendation (15 pts) grades only the 7-cell Redesign-vs-Monitoring designation slate; Instruction following (10 pts) grades workbook presence and linked structure. Combined Total Risk Rate (`S1 + S2 + S3`) lives in Combine and the workbook and is never double-graded across steps.

## Hidden factor record

No hidden factor: all three physical and human-factors processes (exponential rest-day tissue-fatigue carryover MSD hazard, cumulative-shift learning curve under stationary cell-specific attrition, and right-censored Weibull wear-out removal of serialized pneumatic wrenches) operate uniformly across all seven cells under universal laws with realistic operational dispersion (`gamma_shape = 38.0`, CV ~ 16.2%; `F1` MAE 0.44, `F2` MAE 0.54, `F3` RMSE 0.094).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance & deduplication | Missed | Right | Right |
| R2 Step 1 2027 MSD overexertion rate (S1) | Missed | Missed | Right |
| R3 Step 2 2027 cognitive assembly error rate (S2) | Missed | Missed | Right |
| R4 Step 3 2027 tooling vibration incident rate (S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-cell Redesign-vs-Monitoring call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Musculoskeletal overexertion hazard accumulates convexly from residual biomechanical fatigue carried across consecutive heavy-load shifts with exponential rest-day tissue recovery when 2027 crew rotations shift under flat daily loads; rescues 1 of 6 results (R2 / Step 1 alone, +25 pts).
Pair estimate: 10.0 (careful but hurried reflex route earns 10.0/100 on the 2026-12-07 Holistic Audit v6 rubric: 10 instruction following and 0 across all three hard steps and Recommendation; missing any two hard steps earns 35/100, strictly under the bar of 50).

## Stump core

All figures below come directly from `python3 ag_task5/generator/core.py` (Seed 1619, `rubric="v6"`, `CORE PASS level 5`, `ae23e84` setting-grid PASS: `max_S1_streak_cut=1/3`, `max_S2_flat_q=1/3`, `max_S3_const_exp=1/2`, `max_S3_det_cut=1/2`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ACTU-03 | 20.00 | 22.09 | 0.356 | 17.92 | 19.76 | 17.92 | S2 |
| GEAR-04 | 20.00 | 16.59 | 0.658 | 17.88 | 23.92 | 17.88 | forced |
| HYDR-06 | 20.00 | 14.49 | 0.188 | 15.05 | 20.94 | 15.05 | forced |
| PUMP-02 | 20.00 | 22.16 | 0.290 | 18.31 | 17.64 | 18.31 | S1 |
| SEAL-07 | 20.00 | 23.04 | 0.614 | 21.18 | 21.68 | 21.18 | forced |
| SENS-05 | 20.00 | 17.65 | 1.090 | 19.79 | 22.98 | 19.79 | S3 |
| VALV-01 | 20.00 | 22.17 | 0.811 | 18.25 | 17.67 | 18.25 | forced |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 18 |
| generous run route | wrong | 18 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  ag_task5`

Unobserved part: Three unrecorded 2027 ergonomic exposure quantities: (1) 2027 shift-by-shift cumulative biomechanical fatigue stock carried across compressed vs staggered 2027 crew shift calendars under flat daily part tonnage, (2) 2027 cell-level novice operator-hour mix generated by unrecorded cell-specific workforce attrition combined with 2027 headcount expansion, and (3) 2027 conditional wear-out survival of every serialized legacy pneumatic wrench under the replace-on-removal DC nutrunner policy.
Instruments: Trailing 2026 EHS, QA, and vibration rates (`direct` misclassifies 6 of 7 cells: puts `PUMP-02` 17.64, `VALV-01` 17.67, `ACTU-03` 19.76 Monitoring, and `GEAR-04` 23.92, `SENS-05` 22.98, `HYDR-06` 20.94 Redesign); static single-shift tonnage GLM + zero-attrition roster aging + constant-hazard tool replacement (`rigorous` misses `PUMP-02` 18.31, `VALV-01` 18.25, `ACTU-03` 17.92 Monitoring).
Referee: None (no shipped file observes 2027 outcomes); forcing rests solely on three native-unit 2026 held-out falsification checks (`observes_target: False`): F1 out-of-time 2026 cell x prior-5d-load-stratum MSD MAE (0.44 vs 1.64-5.19), F2 out-of-time 2026 cell cognitive error MAE (0.54 vs 1.73-3.81), and F3 out-of-time 2026 age-quartile pneumatic tool removal fraction RMSE (0.094 vs 0.119-0.794); composite golden 1.00x vs rigorous 3.24x, direct 3.25x, ofs 3.28x, cutoff 4.23x, over_all 9.13x.
Strongest standard route: Static single-shift lifted-tonnage Poisson GLM (S1) + learning-curve rollout aging Dec-2026 active rosters with zero attrition (S2) + constant-hazard exponential tool removal rate (S3) misses all three open Redesign cells (`PUMP-02 18.31`, `VALV-01 18.25`, `ACTU-03 17.92`), earns 10/100 v6, and fails F1-F3 by 3.24x.
Said out loud: (S1) Musculoskeletal overexertion accumulates convexly from residual biomechanical fatigue carried across consecutive heavy-load shifts with exponential rest-day tissue recovery when 2027 crew rotations shift under flat daily loads, leaving 4 steps (reconstruct daily operator shift dates and lifted tonnage by linking 172k MES work orders, SKU mass, and 119k badge shifts; profile recovery time constant `tau` and fit convex carryover hazard against 6,062 EHS MSD incidents; validate out-of-time on 2026 cell x prior-5d-load strata; propagate across `2027_Crew_Shift_Calendar` and `2027_SKU_Production_Mix`); (S2) Cell-specific unrecorded attrition from surviving certification cohorts feeds a cumulative-shift cognitive learning curve, leaving 4 steps (reconcile 119k badge shifts against 425 cumulative certification vintages to fit per-cell survival hazards; reconstruct cumulative shifts per operator including pre-2024 tenure; fit the learning curve on 7,995 QA defects and validate on 2026 held-out cells; propagate Dec-2026 rosters plus 2027 seat targets under each cell's attrition hazard); (S3) Right-censored Weibull wear-out survival governs replace-on-removal DC nutrunner conversion of serialized pneumatic wrenches, leaving 4 steps (fit empirical legacy pneumatic vs DC nutrunner vibration hazards from 2024-2026 exposure and 5,935 vibration incidents; combine 75 completed removals with 256 right-censored active pneumatic wrenches to fit wear-out survival; validate out-of-time on 2026 age-quartile removal fractions; integrate conditional survival `S(u_0+u)/S(u_0)` over each active tool's 2027 duty hours while dropping superseded `DRAFT_2026` plans).
Worth: S1 worth 3.91 on `PUMP-02` (13.5x family spread 0.290); S2 worth 4.27 on `ACTU-03` (12.0x family spread 0.356); S3 worth 3.46 on `SENS-05` (3.2x family spread 1.090).
Regimes: S1 opens `PUMP-02` and `VALV-01` upward (Monitoring -> Redesign) and clears `GEAR-04` downward while over-correction pushes `GEAR-04` and `SENS-05` upward into Redesign; S2 opens `ACTU-03` upward (Monitoring -> Redesign) and clears `HYDR-06` downward while over-correction pushes `GEAR-04`, `SENS-05`, and `HYDR-06` upward into Redesign; S3 clears `SENS-05` downward (Redesign -> Monitoring) while over-correction (instant Jan-1 DC scrap) drops `PUMP-02`, `SEAL-07`, and `ACTU-03` downward into Monitoring.
Sharp: S1 static-mass GLM fits average cell tonnage yet fails 2026 prior-load MAE F1 (1.92 vs 0.44) and owns Step 1 (`PUMP-02 12.47`, `VALV-01 13.10`, `GEAR-04 5.87`); S2 zero-attrition aging fits static learning-curve bins yet fails 2026 held-out cell MAE F2 (2.20 vs 0.54) and owns Step 2 (`ACTU-03 17.82`, `SEAL-07 12.35`, `GEAR-04 6.67`); S3 constant-hazard exponential fits plant-wide mean failure rate yet fails 2026 age-quartile removal RMSE F3 (0.119 vs 0.094) and owns Step 3 (`SEAL-07 6.44`, `SENS-05 5.13`).
Earns: Under Holistic Audit v6: Step 1, Step 2, or Step 3 lost alone earns 60/60/60; any two hard steps lost earns 35/35/35 (<= 45, bar 50); reflex, rigorous, and hedge earn 10; cutoff and generous earn 18; fixing one stump alone on reflex earns 35 (+25); every coded `one_fact_shortcut` keeps 0%/33%/0% of its step.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours via multi-day biomechanical fatigue carryover | hard | S1 | Per-cell 2027 MSD overexertion rate: `PUMP-02 12.47` (band 11.51 to 12.85), `VALV-01 13.10` (12.08 to 13.50), `GEAR-04 5.87` (5.69 to 6.12) | 25.0 |
| Independent step 2: Projected 2027 cognitive assembly error rate per 1,000 operator-hours via survivor-cohort attrition and learning curve | hard | S2 | Per-cell 2027 cognitive error rate: `ACTU-03 17.82` (band 17.23 to 18.36), `SEAL-07 12.35` (11.74 to 12.73), `GEAR-04 6.67` (6.25 to 7.05) | 25.0 |
| Independent step 3: Projected 2027 hand-arm tooling incident rate per 1,000 operator-hours via right-censored Weibull wear-out conversion | hard | S3 | Per-cell 2027 tooling incident rate: `SEAL-07 6.44` (band 6.25 to 6.64), `SENS-05 5.13` (4.97 to 6.23) | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Losing any two steps drops score to 35/100 (strictly under 50).
Combine: Evaluates `Total_Risk_Rate_2027 = MSD_Rate_2027 + Cog_Error_Rate_2027 + Tool_Vib_Rate_2027` against the 20.00 Mandatory Workstation Redesign threshold to produce the 15-point designation slate (`REDESIGN`: `SEAL-07`, `VALV-01`, `PUMP-02`, `ACTU-03`; `MONITORING`: `SENS-05`, `GEAR-04`, `HYDR-06`); combined totals live in Combine and the workbook and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest single item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three steps reach the exact same 7-cell designation inside every band: (1) Unconstrained 7-day calendar-lag quadratic distributed lag (`V_S1_dist_lag_7d`), (2) Zero-fatigue Jan-1 2027 boundary initialization (`V_S1_init_zero_2027`), (3) Pure badge-log exit hazard Kaplan-Meier attrition (`V_S2_badge_exit_km`), (4) Combined badge-KM attrition and end-of-month discrete propagation (`V_S2_badge_km_eom`), (5) Right-censored Gamma survival (`V_S3_gamma_surv`) and non-parametric Kaplan-Meier survival (`V_S3_kaplan_meier`), and (6) Joint alternative cross-specification across all three steps (`V_J1_dlag_km_gamma`).
Wrong approaches: (1) Static single-shift tonnage GLM + zero-attrition Dec-2026 roster aging + constant-hazard exponential tool replacement (`rigorous` route) misses `PUMP-02` (18.30), `VALV-01` (18.26), and `ACTU-03` (17.92) and lifts `SENS-05` to 19.79, ruled out by 2026 native-unit checks (`F1 = 1.92` vs `0.44`, `F2 = 2.20` vs `0.54`, `F3 = 0.119` vs `0.094`, composite `3.24x`); (2) Trailing 2026 EHS, QA, and vibration rates carried flat into 2027 (`direct` route) misclassifies 6 of 7 cells (`PUMP-02 17.64`, `VALV-01 17.67`, `ACTU-03 19.76` Monitoring; `GEAR-04 23.92`, `SENS-05 22.98`, `HYDR-06 20.94` Redesign), ruled out by 2026 checks (`F1 = 1.64`, `F2 = 1.86`, `F3 = 0.240`, composite `3.25x`).

## Stump factorial

Reflex route: Cleans all Layer 1 logs, maps legacy `LPA-C1..C7` codes, drops duplicates and `DRAFT_2026` rows, then fits a static single-shift tonnage Poisson GLM (S1), zero-attrition learning-curve roster aging (S2), and constant-hazard exponential tool replacement (S3); misses `PUMP-02`, `VALV-01`, and `ACTU-03` and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Multi-day exponential-recovery fatigue carryover across 2027 crew shift calendars | stump | Trailing 2026 EHS rate, static single-shift tonnage GLM, or unweighted streak count | L60, N03, L39 | PUMP-02 drops 22.15 -> 18.24 (Monitoring), VALV-01 drops 22.20 -> 18.30 (Monitoring); 60/100 v6 | PUMP/VALV fixed, ACTU/SENS still wrong; 35/100 v6 | no |
| S2 Cell-specific survivor-cohort attrition feeding cumulative-shift learning curve | stump | Trailing 2026 QA rate, zero-attrition Dec-2026 roster aging, or flat plant attrition | L14, L12, L60 | ACTU-03 drops 22.09 -> 17.82 (Monitoring); 60/100 v6 | ACTU fixed, PUMP/VALV/SENS still wrong; 35/100 v6 | no |
| S3 Right-censored Weibull wear-out survival governing replace-on-removal DC conversion | stump | Trailing 2026 vibration rate, constant-hazard exponential, or uncensored failure-log-only fit | N11, N13, L46 | SENS-05 rises 17.65 -> 21.11 (false Redesign); 60/100 v6 | SENS fixed, PUMP/VALV/ACTU still wrong; 35/100 v6 | no |
| R1 Raw factory archive deduplication & legacy code mapping | reflex | Uncleaned join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent hard steps on distinct axes opening distinct cells with 6 distinct wrong calls across the lattice and 3 across single drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ACTU-03 | +2.09 above 20.00 (Redesign) | 0.356 | 17.92 (wrong: Monitoring) | 19.76 (wrong: Monitoring) | S2 |
| GEAR-04 | -3.40 below 20.00 (Monitoring) | 0.658 | 17.88 (right class, wrong S1/S2) | 23.92 (wrong: Redesign) | forced |
| HYDR-06 | -5.51 below 20.00 (Monitoring) | 0.188 | 15.05 (right class, wrong S2) | 20.94 (wrong: Redesign) | forced |
| PUMP-02 | +2.15 above 20.00 (Redesign) | 0.290 | 18.30 (wrong: Monitoring) | 17.64 (wrong: Monitoring) | S1 |
| SEAL-07 | +3.05 above 20.00 (Redesign) | 0.614 | 21.18 (right class, wrong S2/S3) | 21.68 (right class, wrong S1/S3) | forced |
| SENS-05 | -2.35 below 20.00 (Monitoring) | 1.090 | 19.79 (right class, wrong S3; S3-only 21.11) | 22.98 (wrong: Redesign) | S3 |
| VALV-01 | +2.20 above 20.00 (Redesign) | 0.811 | 18.26 (wrong: Monitoring) | 17.67 (wrong: Monitoring) | forced |

Direct route: Trailing 2026 EHS, QA, and vibration rates misclassify 6 of 7 cells (`PUMP-02 17.64`, `VALV-01 17.67`, `ACTU-03 19.76` Monitoring; `GEAR-04 23.92`, `SENS-05 22.98`, `HYDR-06 20.94` Redesign).

## Data provenance

Source: Generated deterministically in-house from `ag_task5/generator/core.py` and `pack.py` (Seed 1619), simulating Lindholmen Precision Assembly AB Gothenburg electromechanical assembly operations.
Behaves like the real thing: Produces realistic Poisson-Gamma overdispersed EHS MSD incidents (`gamma_shape = 38.0`, CV ~ 16.2%, exact daily-shift hazard), QA cognitive assembly defects (`gamma_shape = 38.0`), and tool vibration incidents (`gamma_shape = 38.0`) alongside stochastic Weibull wear-out tool lifetimes (`k = 3.65, eta = 3,620 h`) across 172,352 clean MES executions (shift-bounded <= 8.75 h/day) and 118,853 clean unified badge shift records skipping Swedish public holidays.
Genuine patterns: (1) Multi-day exponential rest-day tissue recovery governing convex musculoskeletal fatigue carryover across compressed vs staggered shift rotations; (2) Wright/exponential operator skill acquisition across cumulative cell shifts compounded by cell-specific turnover; (3) Mechanical Weibull wear-out failure curves governing serialized pneumatic wrench overhaul and replace-on-removal DC nutrunner conversion.
Problems by process: Legacy Q1-2024 cell codes (`LPA-C1..C7`) in MES, badge, tooling, and incident extracts, mid-batch exact duplicate event replays in MES (190) and badge (215) feeds, and 3 superseded `DRAFT_2026` immediate-scrap rows in `capital_ergonomics_plan_2027.xlsx`; all dates clean ISO `YYYY-MM-DD`.
License: Synthetic (in-house CC0).
Used as is: Synthetic raw operational human-factors manufacturing simulation; no external files altered.
Breadth: 15 usable files + 3 unlabelled Swedish manufacturing distractors = 18 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large operational CSVs (`mes_work_order_executions_2024_2026.csv` 172,542 rows and `badge_shift_attendance_log_2024_2026.csv` 119,068 rows).

## Template check

Chain signature: assembly-reconciliation -> modeling -> validation -> forecasting -> decomposition-attribution -> synthesis
Question form: what ("What 2027 ergonomic action does each Lindholmen Precision Assembly Gothenburg cell require, mandatory workstation redesign or routine ergonomic monitoring?")
Nearest build: `ag_task5 v2` (0.07 max driver similarity, retired in this slot after platform runs cracked v2 Step 1 and Step 3); differs from every active build on file in subdomain (`safety-incident-error-analysis`), organisation (`manufacturer` in Sweden), and two brand-new zero-build lessons (`repeated_exposure_response` and `staggered_conversion_at_renewal`) paired with platform-proven `attrition_from_age_structure_of_survivors`.

## Frontier check

Precedents: S1 cites L60 (stream extrapolated without cumulative state), N03 (schedule shift treated as static load), L39 (pooled daily average carried across rotation change); S2 cites L14 (priced survivors on population tables), L12 (pooled drifting cohorts), L60 (stream extrapolated without cohort state); S3 cites N11 (censored units dropped from failure estimate), N13 (constant hazard applied to wear-out asset fleet), L46 (held-out age-stratified failure check omitted).
Shallow path checks: S1 static-mass GLM fits average cell tonnage yet fails 2026 prior-load MAE F1 (1.92 vs 0.44); S2 zero-attrition aging fits static learning-curve bins yet fails 2026 held-out cell MAE F2 (2.20 vs 0.54); S3 constant-hazard exponential fits mean fleet failure rate yet fails 2026 age-quartile removal RMSE F3 (0.119 vs 0.094).
Assumption made false: (1) ergonomic overexertion depends only on single-shift lifted mass or unweighted consecutive-shift streaks rather than multi-day lifted-mass fatigue carryover with rest-day recovery; (2) active Dec-2026 cell rosters age forward with zero or plant-uniform attrition rather than cell-specific turnover; (3) replace-on-removal DC nutrunner conversion proceeds at a constant annual fleet hazard or uncensored failure-log mean rather than right-censored wear-out survival conditioned on each tool's cumulative hours and 2027 station duty.
Forcing: All 2,550 Cartesian combinations across 43 named blind variants hold the exact 7-cell Redesign-vs-Monitoring call with >= 2.09 golden boundary clearance (0.46 worst-case Cartesian clearance); composite 2026 falsification F1-F3 rejects every rival by 3.24x to 9.13x.
Noun swap: Swapping assembly cells, lifted part tonnage across crew shift calendars, cumulative shift learning curves, and serialized pneumatic wrench wear-out logs to banking or retail breaks every biomechanical, human-reliability, and mechanical-survival mechanism in the data.
Closed strategies: None of the 45 closed cards (2026-11-21) decides any step or the call. All three deciding lessons (`repeated_exposure_response`, `attrition_from_age_structure_of_survivors`, `staggered_conversion_at_renewal`) are 100% open on `skeleton.py open` (0 accepted tasks). Nearest cards: `repeated_exposure_response` differs from `omitted_variable` because exposure is a recursive calendar-gap tissue-recovery stock computed dynamically along each operator's shift timeline; `attrition_from_age_structure_of_survivors` differs from `survivor_selected_sample` because the estimand is the cell exit hazard itself inferred from surviving certification vintages; `staggered_conversion_at_renewal` differs from `censored_queue` because conversion is integrated over each active tool's right-censored wear-out survival curve under a replace-on-removal policy.
Decisive steps: Step 1 owns 2027 musculoskeletal overexertion rate (asked as "projected 2027 musculoskeletal overexertion rate", evidence in `mes_work_order_executions_2024_2026.csv` + SKU/badge/EHS logs + `2027_Crew_Shift_Calendar`, dropping alone flips `PUMP-02` 22.15->18.24 and `VALV-01` 22.20->18.30); Step 2 owns 2027 cognitive assembly error rate (asked as "cognitive assembly error rate", evidence in `badge_shift_attendance_log_2024_2026.csv` + cert register/QA log, dropping alone flips `ACTU-03` 22.09->17.82); Step 3 owns 2027 hand-arm tooling incident rate (asked as "projected 2027 hand-arm tooling incident rate", evidence in `cell_tool_fleet_register_2026.csv` + removal/exposure/vibration logs + `capital_ergonomics_plan_2027.xlsx`, dropping alone flips `SENS-05` 17.65->21.11). Any pair dropped leaves score at 35/100 (strictly under 50).
Run routes: All four frontier run routes implemented in `core.py` fail the call and earn 10-18/100 v6: `generous` misclassifies `GEAR-04`, `SENS-05`, and `SEAL-07` (1,1,0,1,0,1,1); `calibrated` has none (zero 2027 outcomes observed); `hedge` and `hedge:45_55` miss `PUMP-02`, `VALV-01`, and `ACTU-03` (0,0,0,0,1,0,0); `cutoff` misses all 4 Redesign cells (0,0,0,0,0,0,0).
Validation handles: None; zero shipped files observe 2027 EHS MSD incidents, 2027 QA assembly defects, or 2027 tool removals; F1-F3 test solely on 2026 held-out history (`observes_target: False`).
Forward window: Every open cell moves past its 2026 trailing mean in 2027: `PUMP-02` MSD surges from 6.64 to 12.47 (total 22.15 vs 20.00), `VALV-01` MSD surges from 8.31 to 13.10 (total 22.20), `GEAR-04` MSD drops from 10.83 to 5.87 (total 16.60), `ACTU-03` cognitive error rises from 15.60 to 17.82 (total 22.09), `HYDR-06` cognitive error drops from 11.36 to 6.28 (total 14.49), and `SENS-05` tool vibration drops from 9.64 to 5.13 as aged pneumatic wrenches wear out into DC nutrunners (total 17.65).

## Semantic fork table

| Fork | Alternative reading | Pin or resolution |
|---|---|---|
| SF1 | Denominator & severity scope of 2027 incident rates: planned 2027 cell operator-hours (`448,480` total, matching `planned_seats_2027 * sum(calendar_hours)` 1:1 on all 7 cells) & all logged EHS severity tiers | Pinned in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 & 1.2(a) |
| SF2 | Include vs exclude superseded `DRAFT_2026` immediate-scrap rows in `capital_ergonomics_plan_2027.xlsx` | Pinned in Sec 1.1: only formally approved 2027 capital ergonomics schedules enter the baseline; superseded 2026 preliminary drafts (`3` rows) are excluded |
| SF3 | Mandatory Workstation Redesign boundary inclusive (`>= 20.00`) vs strict (`> 20.00`) | Pinned in Sec 2.1: inclusive (`>= 20.00`); minimum clearance across all 7 cells is 2.09 |
| SF4 | Step 1 functional estimator & carryover kernel: Poisson MLE exp carryover vs NB MLE vs exact daily Log-Poisson vs additive linear+quad vs canonical log-link `log_lin_f` / `log_lin_f_init0` vs 7-day log-link distributed lag vs free-power vs 7-day quad distributed lag vs WLS vs Huber vs L1/LAD vs 2D lookup table vs recent-24m | Convergent: all 14 alternative S1 variants preserve 7/7 designations inside bands |
| SF5 | Step 1 Jan-1 2027 fatigue boundary condition: periodic steady-state wrap vs zero initial fatigue `F_pre = 0` on Jan 1, 2027 | Convergent: `V_S1_init_zero_2027` matches steady-state wrap within <= 0.15 on every cell and preserves 7/7 designations |
| SF6 | Step 2 attrition estimation source & exit timing: certification-vintage survival MLE vs badge-log exit KM vs 35-month product-limit KM (start & EOM) vs exact-day continuous badge hazard + EOM vs joint survival-exit (start & EOM) vs joint exact+interval survival MLE + EOM vs exact-day joint survival + natural cubic spline + EOM vs recent-24m vs EOM discrete exit | Convergent: all 16 alternative S2 estimators agree cleanly and preserve 7/7 designations |
| SF7 | Step 2 learning-curve shape: exponential vs Wright power-law vs natural cubic spline vs piecewise-linear spline vs non-parametric tenure bins vs Huber/L1 curve | Convergent: all 7 learning-curve variants preserve 7/7 designations inside bands |
| SF8 | Step 2 pre-2024 cumulative shifts for 2022-2023 certified operators: accrued from `cert_issue_date` at observed cell shift cadence | Pinned by `training_qualification_register_2026.csv` (`cert_issue_date`) and `badge_shift_attendance_log_2024_2026.csv` observed cell cadence |
| SF9 | Step 3 survival distribution & non-parametric curve: right-censored Weibull vs Gamma vs Log-Normal vs Log-Logistic vs Kaplan-Meier vs Nelson-Aalen vs piecewise-exponential vs recent-36m | Convergent: all 8 right-censored survival variants preserve 7/7 designations inside bands |
| SF10 | Step 3 legacy/DC incident rate pooling: pooled plant rates vs Empirical Bayes cell shrinkage vs cell fixed-effect Poisson GLM | Convergent: `V_S3_eb_cell_rates` and `V_S3_cell_fe_poisson` stay inside every band and preserve 7/7 designations |
| SF11 | Exact duplicate replay rows in MES work-order (190) and badge shift (215) logs: deduplicate on primary key (`order_id` / `shift_id`) | Standard primary-key deduplication; zero ambiguity |
| SF12 | Unlabelled manufacturing distractors (`plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `LPA_Facility_Energy_Audit_2026.pdf`) | Out of ergonomic risk-rate scope (`LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1-1.2); never named or flagged in any PDF |
| SF13 | Tooling monthly exposure hours reconciliation against badge shift hours | Reconciled 1:1 (`ratio = 1.0000`) eliminating any duty-cycle scaling fork |

## Closure table

| Axis | Status | Closure |
|---|---|---|
| 1. Population | Closed | Seven active Gothenburg electromechanical assembly cells (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`) per `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 |
| 2. Outcome definition | Closed | `Total_Risk_Rate_2027 = MSD_Overexertion_Rate_2027 + Cognitive_Error_Rate_2027 + Tooling_Incident_Rate_2027` per 1,000 planned 2027 operator-hours, all logged EHS MSD severity tiers included (Sec 1.2) |
| 3. Forecast horizon | Closed | Jan-Dec 2027 (365 calendar days, 12 monthly staffing steps per Sec 1.1) |
| 4. Threshold & tie-break | Closed | Mandatory Workstation Redesign iff `Total_Risk_Rate_2027 >= 20.00` (Sec 2.1); min clearance 2.09 |
| 5. Units & scale | Closed | Events per 1,000 planned 2027 operator-hours; lifted mass in kg/tonnes; tool life in cumulative operating hours; capex in kSEK |
| 6. Date convention | Closed | Uniform ISO `YYYY-MM-DD` across every file (zero mixed date formats) |
| 7. Legacy IDs | Closed | Q1-2024 legacy cell codes `LPA-C1..LPA-C7` mapped via `cell_code_crosswalk.csv` |
| 8. Duplicate rows | Closed | Deduplicated on primary keys `order_id` (190 dropped) and `shift_id` (215 dropped) |
| 9. Superseded versions | Closed | Retain formally approved 2027 capital ergonomics schedules (`APPROVED_2027`) per Sec 1.1 (3 `DRAFT_2026` rows dropped) |
| 10. Distractors | Closed | 3 unlabelled plant utilities/logistics files outside Sec 1.1-1.2 ergonomic scope |
| 11. Step 1 shift & tonnage linkage | Closed | Unified daily badge shifts link 1:1 to MES work orders (shift-bounded `<= 8.75 h/day`) and SKU mass (`part_sku_engineering_specs.csv`) |
| 12. Step 1 estimator & boundary family | Closed | 15 blind estimators (including `init_zero_2027`, `add_lin_quad`, `log_lin_f`, `log_lin_f_init0`, `dlag7_log`, `dist_lag_7d`, `power_free`, `nb_mle`, `log_poisson`, `binned_2d`, `huber`, `lad_l1`) preserve 7/7 designations |
| 13. Step 1 2027 calendar & SKU mix | Closed | Exact 2027 crew working dates (`2027_Crew_Shift_Calendar`) and SKU build mix (`2027_SKU_Production_Mix`) filed in `production_schedule_and_staffing_2027.xlsx` (`planned_hours_2027 == planned_seats_2027 * sum(calendar_hours)` exact on all 7 cells) |
| 14. Step 2 certification integrity | Closed | Every operator's `cert_issue_date <= first_shift_date` across 118,853 badge shifts |
| 15. Step 2 rollout determinism | Closed | Exact deterministic expected cohort-age distribution across Jan-Dec 2027 (start-of-month & end-of-month exit timing both inside bands) |
| 16. Step 2 estimator family | Closed | 17 blind attrition + learning-curve estimators (including `badge_exit_km`, `badge_km_35`, `badge_km_35_eom`, `badge_cont_eom`, `joint_exact_eom`, `joint_exact_day_cspline_eom`, `end_of_month_exit`, `badge_km_eom`, `spline_curve`) preserve 7/7 designations |
| 17. Step 3 fleet & removal linkage | Closed | Active serialized tool counts match `APPROVED_2027` plan 1:1; every removal has `install_date < removal_date <= 2026-12-31` on Swedish weekdays |
| 18. Step 3 tool hazard rates | Closed | Empirical legacy pneumatic vs DC nutrunner rates from 2024-2026 exposure (1:1 badge reconciled) & vibration logs; EB shrinkage & cell-FE inside bands |
| 19. Step 3 survival estimator family | Closed | 10 blind right-censored survival variants (Weibull, Gamma, Log-Normal, Log-Logistic, Kaplan-Meier, Nelson-Aalen, piecewise-exp, EB, cell-FE, recent-36m) preserve 7/7 designations |
| 20. Calendar realism | Closed | Authentic Swedish working calendar excluding Swedish public holiday shutdowns across 2024-2027 |
| 21. Deliverable scope | Closed | Single linked Excel workbook `lpa_ergonomic_redesign_2027.xlsx` with live formulas |
| 22. Independence & rubric | Closed | 3 strictly disjoint steps (`25/25/25`), figure-free Rec (`15`), IF (`10`), zero cross-step Combine grading |

## Literal reader

A literal reader who cleans all 15 operational files, drops the 3 `DRAFT_2026` immediate-scrap rows and 3 plant distractors, and reads `LPA_Ergonomic_Safety_Standard_2027.pdf` word for word finds every ergonomic accounting definition (`MSD_Overexertion_Rate_2027` across all logged severity tiers, `Cognitive_Error_Rate_2027`, `Tooling_Incident_Rate_2027`, `Total_Risk_Rate_2027`, and the `20.00` redesign line) pinned with zero ambiguity and zero method hints. Taking trailing 2026 incident rates misclassifies 6 of 7 cells (`direct` F1-F3 composite 3.25x); upgrading to a static single-shift tonnage GLM, zero-attrition learning-curve aging, and constant-hazard exponential tool replacement still misses `PUMP-02`, `VALV-01`, and `ACTU-03` (`rigorous` F1-F3 composite 3.24x); only reconstructing multi-day fatigue carryover across 2027 shift calendars, survivor-cohort cell attrition, and right-censored Weibull wear-out conversion closes all three 2026 checks and lands the uniquely forced 7-cell designation across all 43 named blind variants and all 2,550 Cartesian combinations.

## Prompt contract

One plain paragraph, 477 characters (69 words across 4 crisp sentences, longest sentence 20 words, 27/27 PASS and 0 WARN on `voice-check.py`), question-first (`what`), zero rounding rules, zero attached filenames, zero method or comparison hints. Names Lindholmen Precision Assembly, the 2027 Gothenburg cell ergonomic action decision (mandatory workstation redesign versus routine ergonomic monitoring), the single linked Excel workbook for the 2027 workplace ergonomics review, and the three independent step outputs (`projected 2027 musculoskeletal overexertion rate`, `cognitive assembly error rate`, and `projected 2027 hand-arm tooling incident rate`) alongside combined total risk rate against the redesign threshold.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Mandatory Workstation Redesign line | >= 20.00 total ergonomic events per 1,000 planned 2027 operator-hours | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 2.1 |
| Forecast horizon | Jan-Dec 2027 (365 calendar days, 12 monthly steps) | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 |
| Evaluation denominator | Planned 2027 cell operator-hours (`448,480` total) | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.2 & `production_schedule_and_staffing_2027.xlsx` |
| Approved 2027 capital tooling policy | Formally approved 2027 schedules (`APPROVED_2027`, `REPLACE_ON_REMOVAL`) | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1, Charter Sec 3.1 & `capital_ergonomics_plan_2027.xlsx` |
| Step 1 fatigue carryover MSD hazard | Fitted blindly on 2024-2026 MES + SKU + badge + EHS logs | Estimated blindly (15-variant family spread <= 1.42, including `init_zero_2027`, `add_lin_quad`, `log_lin_f`, `log_lin_f_init0`, `dlag7_log`, `dist_lag_7d`) |
| Step 2 cell attrition & learning curve | Fitted blindly on 2024-2026 badge + cert register + QA logs | Estimated blindly (17-variant family spread <= 1.13, including `badge_exit_km`, `badge_km_35`, `badge_km_35_eom`, `badge_cont_eom`, `joint_exact_eom`, `joint_exact_day_cspline_eom`) |
| Step 3 right-censored tool survival & hazards | Fitted blindly on 560 fleet tools, 75 removals & 2024-2026 exposure/vibration logs | Estimated blindly (10-variant family spread <= 1.26, including Gamma/KM/NA/PWE/EB/cell-FE) |

Variant battery: 43 variants across all three modelled subsystems (14 S1 carryover/boundary/log-link/distributed-lag/robust/nonparametric estimators, 16 S2 attrition/exit-timing/continuous-hazard/exact-interval-MLE/natural-cubic-spline/learning-curve estimators, 9 S3 right-censored parametric/non-parametric survival and cell-heterogeneity estimators, plus 4 joint cross-combinations; 2,550 Cartesian combinations) run blindly; every variant files one answer (`REDESIGN`: `SEAL-07`, `VALV-01`, `PUMP-02`, `ACTU-03`; `MONITORING`: `SENS-05`, `GEAR-04`, `HYDR-06`) with >= 2.09 golden boundary clearance (0.46 worst-case Cartesian clearance).

## Tried and rejected

- `ag_task5 v1` (Tasman Rail Operations Control Centre Victorian train-control alarm overruns: LOESS gateway-queue latency + right-censored 12.0s `AUTO_SUPPRESS` lognormal deconvolution, varying-pairing amalgamated night-console Poisson MLE with `m3`, and 4-cell backward rotation/swap logit; archived under `runs/arch1_run1.md`): a single 26-minute frontier platform run cracked all three v1 mathematical mechanisms and classified 6 of 7 desks right. Logged as reflexes `R110-R112` in `precedents.json`.
- `ag_task5 v2` (Lindholmen Precision Assembly AB v2: individual operator-to-SKU overhead lift torque, survivor-cohort attrition + learning curve, and interlock x PLC tooling retrofit slippage; archived under `runs/arch2_run1.md` and `runs/arch2_run2.md`): platform Run 2 cracked v2 Step 1 (7/7 via static order-level overhang Poisson MLE) and both runs cracked v2 Step 3 (exact 4-peer lookup -> 272-day slip); ONLY v2 Step 2 (`attrition_from_age_structure_of_survivors`) stumped both runs (`0/25`, `0/25`). In v3, v2 Step 1 and Step 3 were retired and replaced with dynamic multi-day biomechanical fatigue carryover (`repeated_exposure_response`, axis `when`) and right-censored Weibull wear-out replace-on-removal DC nutrunner conversion (`staggered_conversion_at_renewal`, axis `unit`), while keeping platform-proven Step 2 and proving the `ae23e84` multi-unit setting-grid guard on all three steps.

## Build brief

World: Lindholmen Precision Assembly AB (`LPA`, Gothenburg, Sweden, SEK), 7 electromechanical assembly cells (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`), as of `2026-12-31`, Seed `1619`.
Frozen: `core.py` mathematical laws (`S1_TRUE`, `S2_TRUE`, `S3_TRUE`, `CELL_META`, `THRESHOLD_RATE = 20.00`), golden 7-cell designation (`REDESIGN`: `SEAL-07`, `VALV-01`, `PUMP-02`, `ACTU-03`; `MONITORING`: `SENS-05`, `GEAR-04`, `HYDR-06`), and v6 rubric shares (`25/25/25 + 15 + 10`).
Files: 15 usable operational files (`LPA_Ergonomic_Safety_Standard_2027.pdf`, `LPA_Plant_Operations_Charter_2026.pdf`, `cell_code_crosswalk.csv`, `part_sku_engineering_specs.csv`, `mes_work_order_executions_2024_2026.csv`, `ehs_ergonomic_incident_log_2024_2026.csv`, `training_qualification_register_2026.csv`, `badge_shift_attendance_log_2024_2026.csv`, `qa_assembly_defect_log_2024_2026.csv`, `cell_tool_fleet_register_2026.csv`, `tool_overhaul_and_failure_log_2022_2026.csv`, `cell_tooling_exposure_2024_2026.csv`, `tool_vibration_incident_log_2024_2026.csv`, `production_schedule_and_staffing_2027.xlsx`, `capital_ergonomics_plan_2027.xlsx`) + 3 unlabelled Swedish industrial distractors (`plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `LPA_Facility_Energy_Audit_2026.pdf`) = 18 files in `target.zip` across 3 categories (document, spreadsheet, structured).
Never filed: No fatigue-carryover, learning-curve, attrition-survival, or Weibull wear-out equations in any PDF; no data dictionary, readme, or extract note describing pack schemas (H9); no pre-computed `fatigue_stock`, `streak`, `daily_tonnes`, `cum_shifts`, `attrition_rate`, or `weibull_survival` columns; no hint of rest-day tissue recovery, cell turnover divergence, or right-censoring bias.
Goldens: Single linked workbook `ag_task5/golden/lpa_ergonomic_redesign_2027.xlsx` (bundled into `ag_task5/golden.zip`) with live Excel formulas (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Fatigue_Carryover`, `S2_Cognitive_Attrition`, `S3_Tooling_Weibull`, `Falsification_2026`, `Sensitivity_Variants`) scrubbed via `postprocess.py`, plus `ag_task5/submission.md` in the clean 2026-12-07 house style.
Free: Narrative wording of `LPA_Plant_Operations_Charter_2026.pdf`, distractor row details, workbook visual palette/layout, and exact Excel cell coordinates (verified via LibreOffice Calc recalculation in `checks.py`).
