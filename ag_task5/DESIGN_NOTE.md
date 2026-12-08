# ag_task5 (v2): Lindholmen Precision Assembly AB 2027 Ergonomic Workstation Redesign Designations

## Draw

Subdomain: Human Factors & Ergonomics (safety incident and error analysis)
Analysis type: Root-Cause Analysis
Answer shape: A monitoring rule (`monitoring-rule`)
Weight: Investigation: linking raw MES execution records to SKU geometry and operator anthropometry, reconstructing unrecorded cell-level operator turnover from badge-log survivor cohorts against training certifications, and modeling interlock-conditioned tooling commissioning slippage across seven Gothenburg electromechanical assembly cells.
Data-native sentence: Trailing 2026 safety logs, cell-level tonnage regressions, zero-attrition roster aging, and scheduled commissioning dates misclassify six of seven Gothenburg assembly cells because musculoskeletal overexertion spikes convexly on individual operator-to-SKU overhead lift torque (shifted by 2027 workstation fixture heights), cognitive assembly errors depend on cell-specific unrecorded attrition inferred from surviving certification cohorts feeding a cumulative-shift learning curve, and DC nutrunner retrofits with electrical safety interlocks and multiple PLC revalidation steps slip nearly nine months past schedule.
People: Maria Berglund, Sven Eklund, Sami Wallin, Frida Claesson, Anneli Torstensson, Cecilia Westerlund, Anders Lindquist

## Stump screen

Three strictly independent raw-operations human-factors estimation subsystems screened against all 22 tests (off the 45 closed cards of 2026-11-21, not a reflex in `precedents.json` R01-R112, nothing filed in policy, clean-data test, two records, waved-through assumption with precedent, plausible shallower story passing within-file checks, spans all 7 cells, worth >= 3x family spread, rival refuted by 2026 native-unit checks, golden fits blindly, no easier route, own open member, said out loud leaves >= 4 steps, rigorous standard route wrong, zero 2027 target observed, one-fact shortcut keeps 0%/0%/0%, two-sided over-correction fails, four run routes miss on both sides, forward window moves past history mean, zero construction tells).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Individual operator-to-SKU overhead lift torque & 2027 fixture elevations (`exposure_seen_only_in_linked_record`) | L09, L39, N14: trailing EHS rates, cell-level part-mass Poisson GLMs, or cell-average mount-minus-shoulder height accurately price 2027 musculoskeletal overexertion | 140k-row `mes_work_order_executions_2024_2026.csv` linked per operator-SKU to `part_sku_engineering_specs.csv`, `operator_anthropometry_roster_2026.csv`, `ehs_ergonomic_incident_log_2024_2026.csv`, and `production_schedule_and_staffing_2027.xlsx` (F1 2026 cell x stature-group MAE 0.65 vs 1.72 trailing, 1.94 tonnage-only, 1.44 cell-average) | none | kept |
| S2 Cell-specific unrecorded operator attrition from survivor cohort ages driving a cumulative-shift learning curve (`attrition_from_age_structure_of_survivors`) | L14, L12, L60: trailing QA error rates, zero-attrition Dec-2026 roster aging, or a single flat plant-wide attrition rate forecast 2027 cognitive assembly errors | 127k-row `badge_shift_attendance_log_2024_2026.csv` compared against `training_qualification_register_2026.csv` vintages and `qa_assembly_defect_log_2024_2026.csv` (F2 2026 held-out cell MAE 0.37 vs 1.83 trailing, 1.80 zero-attrition, 1.55 pooled attrition) | none | kept |
| S3 Electrical-interlock and PLC-revalidation tooling retrofit commissioning slippage (`scheduled_completion_slippage`) | N03, N22, L46: approved 2027 DC nutrunner commissioning dates, plant-wide mean delay, or work-type average delay accurately time 2027 legacy pneumatic exposure | 192-project `past_tooling_retrofit_log_2022_2026.csv` joined with `cell_tooling_exposure_2024_2026.csv`, `tool_vibration_incident_log_2024_2026.csv`, and `capital_ergonomics_plan_2027.xlsx` (F3 2026 held-out commissioning RMSE 0.82 mo vs 5.33 scheduled, 3.74 plant-mean, 4.01 work-type mean) | none | kept |
| S4 Seasonal ambient shop-floor temperature effect on hand-arm vibration | N12: cold Gothenburg winter shifts raise pneumatic trigger vibration incidents | `tool_vibration_incident_log_2024_2026.csv` | 9, 13 (immaterial < 0.25/1k, no open cell) | dropped |

## Deep reasoning

Task type: safety-incident-error-analysis (Root-Cause Analysis)
Domain test: Every graded quantity is industrial human-factors and occupational ergonomics engineering in events per 1,000 planned 2027 operator-hours: biomechanical musculoskeletal overexertion from individual operator shoulder height versus part SKU mounting geometry and workstation fixture height changes, human cognitive assembly errors driven by cumulative-shift skill acquisition and cell-specific operator turnover, and hand-arm tooling vibration exposure governed by legacy pneumatic versus zero-reaction DC nutrunner commissioning schedules.
Swap: Replacing assembly cells, operator shoulder heights, CAD mounting elevations, cumulative shift learning curves, and CE safety-interlock PLC validation gates with retail stores or credit portfolios destroys every biomechanical, skill-acquisition, and machinery-commissioning mechanism in the records.
Where the weight sits: Reconstructing three un-pre-digested human-factors operational exposures across raw factory systems (`mes_work_order_executions_2024_2026.csv`, `badge_shift_attendance_log_2024_2026.csv`, `past_tooling_retrofit_log_2022_2026.csv`) and forcing the winning estimators with native-unit 2026 out-of-time falsification checks (F1-F3) without a single structural equation or precomputed exposure column anywhere in the pack.
Layer 1: Q1-2024 legacy assembly-cell codes (`LPA-C1` through `LPA-C7`) mapped via `cell_code_crosswalk.csv`, mid-batch exact duplicate replay rows in the MES work-order and badge shift-attendance logs, 3 superseded `DRAFT_2026` rows in `capital_ergonomics_plan_2027.xlsx` (`plan_status = APPROVED_2027`), and 3 unlabelled Gothenburg manufacturing distractors (`plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `LPA_Facility_Energy_Audit_2026.pdf`); all dates are uniform ISO `YYYY-MM-DD` and no cleaning item flips any cell designation.
Not one thing: Three completely disjoint subsystems on distinct axes (`who`, `what`, `when`) open distinct cells (`VALV-01` and `PUMP-02` by S1, `ACTU-03` by S2, `SEAL-07` by S3); fixing any one stump alone on the reflex route lifts v6 score from 10 to only 35/100 and still misclassifies two to three of four redesign cells.
One-fact test: The single most helpful hint ("individual operator-to-SKU overhead height above shoulder height drives musculoskeletal overexertion") rescues only Step 1 (1 of 3 hard steps, 25 points) while leaving Steps 2 and 3 wrong; moreover, the coded one-fact shortcut on every step (`ofs_S1` cell-average overhang, `ofs_S2` pooled plant-wide attrition, `ofs_S3` work-type average retrofit slip) misses the overall designation call and keeps 0%, 0%, and 0% of its step figures respectively.
Not semantics: Every term in `LPA_Ergonomic_Safety_Standard_2027.pdf` is a literal workplace safety accounting definition (`Total_Risk_Rate_2027 = MSD_Overexertion_Rate_2027 + Cognitive_Error_Rate_2027 + Tooling_Incident_Rate_2027`, all logged musculoskeletal overexertion severity tiers included per Sec 1.2(a), Mandatory Workstation Redesign iff `>= 20.00` events per 1,000 planned 2027 operator-hours); zero synthetic policy clauses or ambiguous rules exist.
Not rule application: The governing ergonomics standard defines only the three risk streams, the shared planned 2027 operator-hours denominator, and the 20.00 threshold; it states zero overhead torque equation, zero learning-curve formula, zero attrition survival estimator, and zero commissioning slippage regression.
Estimand: For each of Lindholmen Precision Assembly's seven Gothenburg assembly cells across Jan-Dec 2027, expected musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling vibration incident rate, combined total ergonomic risk rate (all per 1,000 planned 2027 operator-hours), and designation as Mandatory Workstation Redesign (`>= 20.00`) versus Routine Ergonomic Monitoring (`< 20.00`) per `LPA_Ergonomic_Safety_Standard_2027.pdf` Sections 1-2.
No decoy: No shipped file advocates a wrong method or plants a flawed formula; historical 2024-2026 EHS, QA, and vibration logs are genuine operational extracts whose trailing averages simply reflect 2026 workstation fixtures, staffing waves, and pre-retrofit tooling rather than 2027 conditions.
No replay: Every 2027 figure is an out-of-sample forward projection onto the 2027 production work-allocation schedule, 2027 fixture height offsets, 2027 cell staffing headcounts, and 2027 approved DC nutrunner commissioning plans.
Pinned: Across 31 blind cross-specification variants (Poisson MLE, Negative Binomial MLE, WLS, Huber, L1/LAD, free-power MLE, non-parametric overhang-torque bins, recent-24m, daily operator-day Id-Poisson, daily exact-order-sum Log-Poisson S1; certification-vintage survival, badge-exit KM hazard, joint survival-exit, Wright power-law curve, non-parametric tenure bins, Huber curve, L1/LAD curve, recent-24m, end-of-month discrete exit, cubic spline S2; OLS interaction, log-OLS with Duan smearing, Huber, L1/LAD, Gamma GLM, stratum empirical mean, recent-36m, full-covariate OLS, Empirical Bayes cell shrinkage, cell-FE Poisson S3; plus 4 joint cross-combinations; 1,000 Cartesian combinations), all 1,000 combinations produce the exact same 7-cell designation (`REDESIGN`: `PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03`; `MONITORING`: `GEAR-04`, `SENS-05`, `HYDR-06`), clearing 20.00 by >= 1.15 events per 1,000 operator-hours while every rival fails native-unit 2026 falsification F1-F3 by 3.75x to 6.93x.
Run forecast: Frontier runs are expected to lose Step 1 via method shortcut (using trailing 2026 EHS rates, part-mass-only Poisson GLMs, or cell-average overhang ignoring individual operator-SKU pairing convexity), Step 2 via method shortcut / unfinished chain (using trailing QA rates, zero-attrition Dec-2026 roster aging, or flat plant-wide turnover), and Step 3 via dismissed own evidence (taking approved 2027 commissioning dates at face value or applying uniform plant/work-type mean delays ignoring electrical interlock and PLC revalidation step counts).
Strategy label: WORKS IN FORM (three-subsystem raw industrial human-factors workflow validated by 2026 held-out stature-stratified MSD rates, 2026 held-out cell QA error rates, and 2026 completed retrofit commissioning delays)
Depth level: 5 on the client depth scale: three strictly independent hard steps on distinct axes (`who`, `what`, `when`) opening three distinct cells (`VALV-01` by S1, `ACTU-03` by S2, `SEAL-07` by S3, plus `PUMP-02` by S1) with 6 distinct wrong calls across the lattice and 3 distinct wrong calls across single-step drops.
Lesson: A model learns to link individual worker anthropometry to task CAD geometry across execution logs instead of pooling cell averages, infer unrecorded cell-specific operator attrition from surviving attendance cohorts against cumulative certification registers to project learning-curve defects, and condition capital retrofit commissioning delays on safety-interlock and PLC validation complexity; all three deciding lessons (`exposure_seen_only_in_linked_record`, `attrition_from_age_structure_of_survivors`, `scheduled_completion_slippage`) are 100% open off the 45 closed cards of 2026-11-21 with zero accepted tasks on file.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 LPA raw factory archive (140,975 clean MES work orders, 127,147 clean badge shifts, 42 SKUs, 192 historical retrofits, legacy `LPA-C1..C7` mapped, 3 `DRAFT_2026` rows & 3 industrial distractors dropped) | assembly-reconciliation | Ergonomic standard & crosswalk | exact control totals | method shortcut: leaves duplicate replay rows or draft retrofits in scope | - | Step-by-Step |
| R2 | Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours for all 7 cells via individual operator-SKU overhead torque and 2027 fixture offsets (`PUMP-02 13.70`, `VALV-01 12.31`, `GEAR-04 7.53`, `SENS-05 6.76`, `HYDR-06 6.60`, `SEAL-07 6.48`, `ACTU-03 3.72`) | modeling | 31-variant battery & F1 2026 check | VALV 11.78-12.69; PUMP 13.28-14.11; GEAR 7.30-7.80 | method shortcut (L09, L39, N14): trailing EHS or mass-only GLM puts VALV at 4.02-6.77, PUMP at 3.99-6.94, and GEAR at 8.85-14.79 | R1 | Step 1 (Ask 1) |
| R3 | Projected 2027 cognitive assembly error rate per 1,000 operator-hours for all 7 cells via survivor-cohort cell attrition and cumulative-shift learning curve (`ACTU-03 14.17`, `SENS-05 9.12`, `SEAL-07 7.11`, `GEAR-04 6.64`, `VALV-01 5.58`, `PUMP-02 5.47`, `HYDR-06 5.46`) | modeling | 31-variant battery & F2 2026 check | ACTU 13.74-14.60; SENS 8.79-9.39 | method shortcut (L14, L12, L60): zero-attrition roster aging or trailing QA puts ACTU at 10.82-11.63, SENS at 6.24-9.52, and HYDR at 11.02 | R1 | Step 2 (Ask 2) |
| R4 | Projected 2027 hand-arm tooling vibration incident rate per 1,000 operator-hours for all 7 cells via interlock x PLC commissioning slippage (`SEAL-07 8.04`, `HYDR-06 5.46`, `VALV-01 4.78`, `PUMP-02 4.55`, `GEAR-04 4.09`, `ACTU-03 3.26`, `SENS-05 2.35`) | forecasting | 31-variant battery & F3 2026 check | SEAL 7.79-8.28; SENS 2.28-2.60 | dismissed own evidence (N03, N22, L46): scheduled commissioning date or plant/work-type mean delay puts SEAL at 2.31-4.54 and SENS at 2.02-4.25 | R1 | Step 3 (Ask 3) |
| R5 | Native-unit 2026 held-out falsification diagnostics (F1 stature-stratified MSD MAE 0.65, F2 cell QA MAE 0.37, F3 retrofit slippage RMSE 0.82 mo; composite 1.00x vs rivals 3.75x-6.93x) | validation | 2026 held-out EHS, QA & retrofit logs | composite <= 1.80x | dismissed own evidence (L46): evaluates aggregate cell totals without stature pairing, 2026 hiring/attrition rollout, or interlock-stratified slippage | R2, R3, R4 | Step-by-Step |
| R6 | Seven-cell 2027 ergonomic workstation designations (`REDESIGN`: `PUMP-02 23.72`, `VALV-01 22.67`, `SEAL-07 21.62`, `ACTU-03 21.15`; `MONITORING`: `GEAR-04 18.26`, `SENS-05 18.23`, `HYDR-06 17.52`) | synthesis | `Total = S1 + S2 + S3` vs `20.00` | exact designation slate | unfinished chain (L60): direct route misclassifies 6 of 7 cells; rigorous route misses all 4 redesign cells | R2, R3, R4, R5 | Recommendation |

Carry-forward: Zero graded figures sit across steps. Step 1 (25 pts) owns `S1_VALV_msd_rate`, `S1_PUMP_msd_rate`, `S1_GEAR_msd_rate` (moved solely by S1); Step 2 (25 pts) owns `S2_ACTU_cog_rate`, `S2_SENS_cog_rate` (moved solely by S2); Step 3 (25 pts) owns `S3_SEAL_vib_rate`, `S3_SENS_vib_rate` (moved solely by S3); Final Recommendation (15 pts) grades only the 7-cell Redesign-vs-Monitoring designation slate; Instruction following (10 pts) grades workbook presence and linked structure. Combined Total Risk Rate (`S1 + S2 + S3`) lives in Combine and the workbook and is never double-graded across steps.

## Hidden factor record

No hidden factor: all three physical and human-factors processes (individual operator-to-SKU overhead torque MSD hazard, cumulative-shift learning curve under stationary cell-specific attrition, and safety-interlock x PLC-step commissioning delay) operate uniformly across all seven cells and historical tooling projects under single universal laws with realistic operational overdispersion (`F1` MAE 0.65, `F2` MAE 0.37, `F3` RMSE 0.82 mo, `slip_log_sig = 0.145`).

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
Largest single hint: Musculoskeletal overexertion hazard spikes convexly with individual operator-to-SKU overhead lift torque above each operator's shoulder height, shifted by 2027 workstation fixture elevations; rescues 1 of 6 results (R2 / Step 1 alone, +25 pts).
Pair estimate: 10.0 (careful but hurried reflex route earns 10.0/100 on the 2026-12-07 Holistic Audit v6 rubric: 10 instruction following and 0 across all three hard steps and Recommendation; missing any two hard steps earns 35/100, strictly under the bar of 50).

## Stump core

All figures below come directly from `python3 ag_task5/generator/core.py` (Seed 1547, `rubric="v6"`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ACTU-03 | 20.00 | 21.16 | 0.254 | 19.26 | 18.31 | 19.26 | S2 |
| GEAR-04 | 20.00 | 18.26 | 0.306 | 18.23 | 23.88 | 18.23 | forced |
| HYDR-06 | 20.00 | 17.52 | 0.288 | 17.99 | 22.34 | 17.99 | forced |
| PUMP-02 | 20.00 | 23.72 | 0.233 | 16.25 | 12.37 | 16.25 | forced |
| SEAL-07 | 20.00 | 21.62 | 0.288 | 16.23 | 16.84 | 16.23 | S3 |
| SENS-05 | 20.00 | 18.23 | 0.148 | 17.08 | 18.00 | 17.08 | forced |
| VALV-01 | 20.00 | 22.67 | 0.377 | 16.58 | 13.08 | 16.58 | S1 |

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
| cutoff run route | wrong | 22 |
| generous run route | wrong | 22 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  ag_task5`

Unobserved part: Three unrecorded 2027 ergonomic exposure quantities: (1) 2027 operator-to-SKU overhead lift strain after 2027 assortative operator reassignments and workstation fixture elevation shifts, (2) 2027 cell-level novice operator-hour mix generated by unrecorded cell-specific workforce attrition combined with 2027 headcount expansion, and (3) 2027 realized DC nutrunner commissioning months under safety-interlock and PLC revalidation queues.
Instruments: Trailing 2026 EHS, QA, and vibration rates (`direct` misclassifies 6 of 7 cells: puts `VALV-01` 13.08, `PUMP-02` 12.37, `ACTU-03` 18.31, `SEAL-07` 16.84 Monitoring, and `GEAR-04` 23.88, `HYDR-06` 22.34 Redesign); cell-level tonnage GLM + zero-attrition roster aging + plant-mean retrofit slip (`rigorous` misses all 4 Redesign cells: puts `VALV-01` 16.58, `PUMP-02` 16.25, `ACTU-03` 19.26, `SEAL-07` 16.23 Monitoring).
Referee: None (no shipped file observes 2027 outcomes); forcing rests solely on three native-unit 2026 held-out falsification checks (`observes_target: False`): F1 out-of-time 2026 cell x operator-stature-group MSD MAE (0.654 vs 1.432-1.936), F2 out-of-time 2026 cell cognitive error MAE (0.368 vs 1.533-2.685), and F3 out-of-time 2026 completed tooling retrofit slippage RMSE (0.796 mo vs 3.741-8.614 mo); composite golden 1.00x vs cutoff 3.77x, ofs 3.82x, rigorous 4.18x, direct 4.79x, over_all 7.01x.
Strongest standard route: Part-mass-only Poisson GLM (S1) + learning-curve rollout aging Dec-2026 active rosters with zero attrition (S2) + uniform plant-wide mean retrofit delay (S3) misses all four Redesign cells (`VALV-01 16.58`, `PUMP-02 16.25`, `ACTU-03 19.26`, `SEAL-07 16.23`), earns 10/100 v6, and fails F1-F3 by 4.18x.
Said out loud: (S1) Individual operator-to-SKU overhead lift torque above operator shoulder height shifted by 2027 workstation fixtures drives MSD overexertion, leaving 4 steps (join 140k MES executions to SKU CAD dimensions and operator anthropometry, compute per-order overhead torque and fit Poisson/robust hazard against EHS MSD incidents, validate on held-out 2026 cell x stature-group rates, project onto 2027 operator-SKU allocations and fixture offsets); (S2) Cell-specific unrecorded attrition from surviving certification cohorts feeds a cumulative-shift cognitive learning curve, leaving 4 steps (reconcile 127k badge shifts against cumulative certification vintages to fit per-cell survival hazards, reconstruct cumulative shifts per operator including pre-2024 tenure, fit the learning curve on QA defects and validate on 2026 held-out cells, propagate Dec-2026 rosters plus 2027 headcount targets under each cell's attrition hazard); (S3) Safety-interlock and PLC revalidation step counts drive tooling retrofit commissioning delays, leaving 4 steps (fit empirical legacy pneumatic vs DC nutrunner vibration hazards from 2024-2026 exposure and incidents, model historical retrofit slippage on electrical interlock x PLC step interaction, validate on 2026 completed retrofits, apply expected commissioning dates to approved 2027 retrofits while dropping superseded drafts).
Worth: S1 worth 5.56 on `VALV-01` (14.7x family spread 0.377); S2 worth 3.35 on `ACTU-03` (13.2x family spread 0.254); S3 worth 3.91 on `SEAL-07` (13.6x family spread 0.288).
Regimes: S1 opens `VALV-01` and `PUMP-02` upward (Monitoring -> Redesign) and clears `GEAR-04` downward while over-correction pushes `SENS-05` upward into Redesign; S2 opens `ACTU-03` upward (Monitoring -> Redesign) and clears `HYDR-06` downward while over-correction pushes `GEAR-04` and `HYDR-06` upward into Redesign; S3 opens `SEAL-07` upward (Monitoring -> Redesign) while over-correction pushes `SENS-05` upward into Redesign.
Sharp: S1 mass-only GLM fits aggregate cell tonnage yet fails 2026 stature-stratified MAE F1 (1.94 vs 0.65) and owns Step 1 (`VALV-01 12.31`, `PUMP-02 13.70`, `GEAR-04 7.53`); S2 zero-attrition aging fits static learning-curve bins yet fails 2026 held-out cell MAE F2 (1.80 vs 0.37) and owns Step 2 (`ACTU-03 14.17`, `SENS-05 9.12`); S3 scheduled/plant-mean delay matches simple pneumatic swaps yet fails 2026 completed slippage RMSE F3 (3.74-5.33 vs 0.82 mo) and owns Step 3 (`SEAL-07 8.04`, `SENS-05 2.35`).
Earns: Under Holistic Audit v6: Step 1, Step 2, or Step 3 lost alone earns 60/60/60; any two hard steps lost earns 35/35/35 (<= 45, bar 50); reflex, rigorous, and hedge all earn 10; cutoff and generous earn 22; fixing one stump alone on reflex earns 35 (+25); every coded `one_fact_shortcut` misses the call and keeps 0%/0%/0% of its step.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours via individual operator-SKU overhead torque | hard | S1 | Per-cell 2027 MSD overexertion rate: `VALV-01 12.31` (band 11.78 to 12.69), `PUMP-02 13.70` (13.28 to 14.11), `GEAR-04 7.53` (7.30 to 7.80) | 25.0 |
| Independent step 2: Projected 2027 cognitive assembly error rate per 1,000 operator-hours via survivor-cohort attrition and learning curve | hard | S2 | Per-cell 2027 cognitive error rate: `ACTU-03 14.17` (band 13.74 to 14.60), `SENS-05 9.12` (8.79 to 9.39) | 25.0 |
| Independent step 3: Projected 2027 hand-arm tooling vibration incident rate per 1,000 operator-hours via interlock-driven commissioning slippage | hard | S3 | Per-cell 2027 tooling vibration incident rate: `SEAL-07 8.04` (band 7.79 to 8.28), `SENS-05 2.35` (2.28 to 2.60) | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Losing any two steps drops score to 35/100 (strictly under 50).
Combine: Evaluates `Total_Risk_Rate_2027 = MSD_Rate_2027 + Cog_Error_Rate_2027 + Tool_Vib_Rate_2027` against the 20.00 Mandatory Workstation Redesign threshold to produce the 15-point designation slate (`REDESIGN`: `PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03`; `MONITORING`: `GEAR-04`, `SENS-05`, `HYDR-06`); combined totals live in Combine and the workbook and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest single item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three steps reach the exact same 7-cell designation inside every band: (1) Daily operator-day identity-link Poisson MLE (`V_S1_daily_id_poisson`), (2) Daily exact-order-sum Log-Poisson MLE (`V_S1_daily_log_poisson`), (3) Pure badge-log exit hazard Kaplan-Meier attrition (`V_S2_badge_exit_km`), (4) End-of-month discrete attrition propagation (`V_S2_end_of_month_exit`), (5) Empirical Bayes cell-level tooling vibration shrinkage (`V_S3_eb_cell_shrinkage`), and (6) Joint L1/LAD robust cross-specification across all three steps (`V_J3_lad_lad_lad`).
Wrong approaches: (1) Part-mass-only Poisson GLM + zero-attrition Dec-2026 roster aging + uniform plant-wide mean retrofit delay (`rigorous` route) misses all 4 Redesign cells (`VALV-01 16.58`, `PUMP-02 16.25`, `ACTU-03 19.25`, `SEAL-07 16.23`), ruled out by 2026 native-unit checks (`F1 = 1.94` vs `0.65`, `F2 = 1.80` vs `0.37`, `F3 = 3.74` vs `0.82` mo, composite `4.12x`); (2) Trailing 2026 EHS/QA rates + scheduled 2027 retrofit dates (`direct` route) misclassifies 6 of 7 cells (`VALV-01 13.08`, `PUMP-02 12.37`, `ACTU-03 18.31`, `SEAL-07 16.84` Monitoring; `GEAR-04 23.88`, `HYDR-06 22.34` Redesign), ruled out by 2026 checks (`F1 = 1.72`, `F2 = 1.83`, `F3 = 5.33` mo, composite `4.69x`).

## Stump factorial

Reflex route: Cleans all Layer 1 logs, maps legacy `LPA-C1..C7` codes, drops duplicates and `DRAFT_2026` rows, then fits a part-mass-only Poisson GLM (S1), zero-attrition learning-curve roster aging (S2), and uniform plant-mean retrofit delay (S3); misses all 4 Redesign cells and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Individual operator-SKU overhead lift torque & 2027 fixture offsets | stump | Trailing 2026 EHS rate or part-mass-only Poisson GLM | L09, L39, N14 | VALV-01 drops 22.67 -> 17.13 (Monitoring), PUMP-02 drops 23.72 -> 16.96 (Monitoring); 60/100 v6 | VALV/PUMP fixed, ACTU/SEAL still wrong; 35/100 v6 | no |
| S2 Cell-specific survivor-cohort attrition feeding cumulative-shift learning curve | stump | Trailing 2026 QA rate or zero-attrition Dec-2026 roster aging | L14, L12, L60 | ACTU-03 drops 21.15 -> 17.80 (Monitoring), SEAL-07 drops 21.62 -> 19.39 (Monitoring); 60/100 v6 | ACTU fixed, VALV/PUMP/SEAL still wrong; 35/100 v6 | no |
| S3 Electrical-interlock x PLC-revalidation tooling retrofit commissioning slippage | stump | Scheduled 2027 commissioning date or plant/work-type mean delay | N03, N22, L46 | SEAL-07 drops 21.62 -> 17.71 (Monitoring); 60/100 v6 | SEAL fixed, VALV/PUMP/ACTU still wrong; 35/100 v6 | no |
| R1 Raw factory archive deduplication & legacy code mapping | reflex | Uncleaned join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent hard steps on distinct axes opening four of seven cells with 6 distinct wrong calls across the lattice and 3 across single drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ACTU-03 | +1.15 above 20.00 (Redesign) | 0.254 | 19.25 (wrong: Monitoring) | 18.31 (wrong: Monitoring) | S2 |
| GEAR-04 | -1.74 below 20.00 (Monitoring) | 0.306 | 18.23 (right class, wrong S1) | 23.88 (wrong: Redesign) | forced |
| HYDR-06 | -2.48 below 20.00 (Monitoring) | 0.288 | 17.99 (right class, wrong S2) | 22.34 (wrong: Redesign) | forced |
| PUMP-02 | +3.72 above 20.00 (Redesign) | 0.233 | 16.25 (wrong: Monitoring) | 12.37 (wrong: Monitoring) | forced |
| SEAL-07 | +1.62 above 20.00 (Redesign) | 0.288 | 16.23 (wrong: Monitoring) | 16.84 (wrong: Monitoring) | S3 |
| SENS-05 | -1.77 below 20.00 (Monitoring) | 0.148 | 17.07 (right class, wrong S2/S3) | 18.00 (right class, wrong S3) | forced |
| VALV-01 | +2.67 above 20.00 (Redesign) | 0.377 | 16.58 (wrong: Monitoring) | 13.08 (wrong: Monitoring) | S1 |

Direct route: Trailing 2026 EHS/QA rates + scheduled 2027 tooling commissioning dates misclassifies 6 of 7 cells (`VALV-01 13.08`, `PUMP-02 12.37`, `ACTU-03 18.31`, `SEAL-07 16.84` Monitoring; `GEAR-04 23.88`, `HYDR-06 22.34` Redesign).

## Data provenance

Source: Generated deterministically in-house from `ag_task5/generator/core.py` and `pack.py` (Seed 1547), simulating Lindholmen Precision Assembly AB Gothenburg electromechanical assembly operations.
Behaves like the real thing: Produces realistic Poisson-Gamma overdispersed EHS MSD incidents (`gamma_shape = 24.0`, conditionally thinned across daily work orders by exact biomechanical hazard so daily-grain and monthly-grain regressions agree within 0.09), QA cognitive assembly defects (`gamma_shape = 26.0`), and tool vibration incidents (`gamma_shape = 28.0`) alongside log-normally dispersed historical commissioning delays (`sigma = 0.145`, CV ~ 14.6%, zero `r >= 0.99`) across 140,975 clean MES executions (shift-bounded <= 8.9 h/day) and 127,147 clean badge shift records on authentic Swedish working days.
Genuine patterns: (1) Biomechanical overhead shoulder abduction torque scaling quadratically above operator acromion height; (2) Wright/exponential operator skill acquisition across cumulative cell shifts compounded by cell-specific turnover; (3) CE Machinery Directive safety-interlock and PLC revalidation queues lengthening DC nutrunner retrofit lead times.
Problems by process: Legacy Q1-2024 cell codes (`LPA-C1..C7`) in MES, badge, and incident extracts, mid-batch exact duplicate event replays in MES and badge feeds, and 3 superseded `DRAFT_2026` rows in `capital_ergonomics_plan_2027.xlsx`; all dates clean ISO `YYYY-MM-DD`.
License: Synthetic (in-house CC0).
Used as is: Synthetic raw operational human-factors manufacturing simulation; no external files altered.
Breadth: 15 usable files + 3 unlabelled Swedish manufacturing distractors = 18 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large operational CSVs (`mes_work_order_executions_2024_2026.csv` 141,165 rows and `badge_shift_attendance_log_2024_2026.csv` 127,362 rows).

## Template check

Chain signature: assembly-reconciliation -> data-discovery -> modeling -> validation -> forecasting -> decomposition-attribution -> synthesis
Question form: what ("What 2027 workstation designation does each Lindholmen Precision Assembly Gothenburg cell earn...")
Nearest build: `ag_task2` (0.04 max driver similarity) and `ag_task5 v1` (this slot, retired after Run 1 cracked all three v1 mechanisms); differs in geography (Sweden), organisation family (`manufacturer`), subdomain (`safety-incident-error-analysis`), forum (`regulator_or_inspector`), forcing event (`audit_or_inspection`), and all three open mechanisms (`exposure_seen_only_in_linked_record`, `attrition_from_age_structure_of_survivors`, `scheduled_completion_slippage`).

## Frontier check

Precedents: S1 cites L09 (decided on pooled figure ignoring split heterogeneity), L39 (pooled average carried across decision window), N14 (second record set aside rather than linked); S2 cites L14 (priced survivors on population tables), L12 (pooled drifting cohorts), L60 (stream extrapolated without cohort state); S3 cites N03 (scheduled works taken as planned), N22 (planned additions taken to start on schedule with no slip), L46 (pending works closed on expected dates despite historical slip register).
Shallow path checks: S1 mass-only GLM fits aggregate cell tonnage yet fails 2026 stature-stratified MAE F1 (1.94 vs 0.65); S2 zero-attrition aging fits static learning-curve bins yet fails 2026 held-out cell MAE F2 (1.80 vs 0.37); S3 scheduled/plant-mean delay matches non-interlocked swaps yet fails 2026 completed slippage RMSE F3 (3.74-5.33 vs 0.82 mo).
Assumption made false: (1) ergonomic overexertion scales with cell-level part mass or cell-average overhang rather than individual operator-to-SKU overhead torque; (2) active Dec-2026 cell rosters age forward with zero or plant-uniform attrition rather than cell-specific turnover; (3) approved 2027 DC nutrunner retrofits commission on schedule or at plant/work-type mean delay regardless of electrical safety interlocks and PLC validation step counts.
Forcing: All 1,000 Cartesian combinations across 31 blind variants hold the exact 7-cell Redesign-vs-Monitoring call with >= 1.15 boundary margin (4.5x-16.0x family spread); composite 2026 falsification F1-F3 rejects every rival by 3.75x to 6.93x.
Noun swap: Swapping assembly cells, operator shoulder heights, CAD mounting heights, shift learning curves, and CE safety-interlock PLC validation gates to banking or retail breaks every biomechanical, human-reliability, and industrial-commissioning mechanism in the data.
Closed strategies: None of the 45 closed cards (2026-11-21) decides any step or the call. All three deciding lessons (`exposure_seen_only_in_linked_record`, `attrition_from_age_structure_of_survivors`, `scheduled_completion_slippage`) are 100% open on `skeleton.py open` (0 accepted tasks). Nearest cards: `exposure_seen_only_in_linked_record` differs from `omitted_variable` because exposure exists only via individual pair-level linkage across four factory systems with Jensen convexity; `attrition_from_age_structure_of_survivors` differs from `survivor_selected_sample` because the estimand is the cell exit hazard itself inferred from surviving certification vintages; `scheduled_completion_slippage` differs from `reporting_lag_nowcast` because slippage governs future capital commissioning dates as an interaction of physical safety interlocks and PLC validation steps.
Decisive steps: Step 1 owns 2027 musculoskeletal overexertion rate (asked as "projected 2027 musculoskeletal overexertion rate", evidence in `mes_work_order_executions_2024_2026.csv` + SKU/anthropometry/EHS logs, dropping alone flips `VALV-01` 22.67->17.13 and `PUMP-02` 23.72->16.96); Step 2 owns 2027 cognitive assembly error rate (asked as "cognitive assembly error rate", evidence in `badge_shift_attendance_log_2024_2026.csv` + cert register/QA log, dropping alone flips `ACTU-03` 21.15->17.80 and `SEAL-07` 21.62->19.39); Step 3 owns 2027 hand-arm tooling vibration incident rate (asked as "hand-arm tooling incident rate", evidence in `past_tooling_retrofit_log_2022_2026.csv` + tool exposure/vibration logs, dropping alone flips `SEAL-07` 21.62->17.71). Any pair dropped leaves score at 35/100 (strictly under 50).
Run routes: All four frontier run routes implemented in `core.py` fail the call and earn 10-22/100 v6: `generous` flags all 7 cells Redesign (1,1,1,1,1,1,1); `calibrated` has none (zero 2027 outcomes observed); `hedge` and `hedge:45_55` miss Redesign cells (0,0,0,0,0,0,0); `cutoff` misclassifies 6 of 7 cells (0,1,0,0,0,1,0).
Validation handles: None; zero shipped files observe 2027 EHS MSD incidents, 2027 QA assembly defects, or 2027 tooling commissioning dates; F1-F3 test solely on 2026 held-out history (`observes_target: False`).
Forward window: Every open cell moves past its 2026 trailing mean in 2027: `VALV-01` MSD surges from 4.02 to 12.31 (total 22.67 vs 20.00), `PUMP-02` MSD surges from 3.99 to 13.70 (total 23.72), `GEAR-04` MSD drops from 14.79 to 7.53 (total 18.26), `ACTU-03` cognitive error rises from 11.63 to 14.17 (total 21.15), `HYDR-06` cognitive error drops from 11.02 to 5.46 (total 17.52), and `SEAL-07` tool vibration lands at 8.04 vs 2.31 scheduled (total 21.62).

## Semantic fork table

| Fork | Alternative reading | Pin or resolution |
|---|---|---|
| SF1 | Denominator & severity scope of 2027 incident rates: planned 2027 cell operator-hours & all logged EHS severity tiers (`FIRST_AID_MODIFIED`, `MEDICAL_TREATMENT`, `RESTRICTED_DUTY`) | Pinned in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 & 1.2(a) |
| SF2 | Include vs exclude `DRAFT_2026` rows in `capital_ergonomics_plan_2027.xlsx` | Pinned in Sec 1.1: retain `plan_status = APPROVED_2027` rows only (3 `DRAFT_2026` rows dropped) |
| SF3 | Mandatory Workstation Redesign boundary inclusive (`>= 20.00`) vs strict (`> 20.00`) | Pinned in Sec 1.2: inclusive (`>= 20.00`); minimum clearance across all 7 cells is 1.15 |
| SF4 | Step 1 functional estimator & grain: monthly vs daily operator-day Poisson MLE vs daily exact-order-sum Log-Poisson vs NB MLE vs WLS vs Huber vs L1/LAD vs free-power vs non-parametric bins vs recent-24m | Convergent: all 10 S1 variants (including daily-grain Id-Poisson matching within 0.09 and daily Log-Poisson) preserve 7/7 designations |
| SF5 | Step 1 2027 fixture height offsets (`GEAR-04 -11 cm`, `VALV-01 +8 cm`): applied to effective mount height in 2027 | Pinned in `production_schedule_and_staffing_2027.xlsx` (`2027_Cell_Fixtures`) and `LPA_Plant_Operations_Charter_2026.pdf` |
| SF6 | Step 2 attrition estimation source & exit timing: certification-vintage survival MLE vs badge-log exit Kaplan-Meier vs joint survival-exit vs recent-24m vs end-of-month discrete exit | Convergent: all attrition & exit-timing estimators agree cleanly and preserve 7/7 designations |
| SF7 | Step 2 learning-curve shape: exponential vs Wright power-law vs cubic spline vs non-parametric tenure bins vs Huber/L1 curve | Convergent: all 6 learning-curve variants preserve 7/7 designations inside bands |
| SF8 | Step 2 pre-2024 cumulative shifts for 2022-2023 certified operators: accrued from `cert_issue_date` at observed plant shift cadence | Pinned by `training_qualification_register_2026.csv` (`cert_issue_date`) and `badge_shift_attendance_log_2024_2026.csv` monthly cadence (~18.37 shifts/mo) |
| SF9 | Step 3 slippage regression & cell heterogeneity: OLS interaction vs log-OLS Duan smearing vs Huber vs L1/LAD vs Gamma GLM vs stratum mean vs recent-36m vs full covariates vs Empirical Bayes cell shrinkage vs cell-FE Poisson | Convergent: all 10 S3 variants preserve 7/7 designations inside bands |
| SF10 | Step 3 2027 commissioning year-fraction conversion: `(planned_doy + slip_days) / 365` clipped to `[0, 1]` | Standard calendar-year fraction for Jan-Dec 2027 (365 days in non-leap year 2027) |
| SF11 | Exact duplicate replay rows in MES work-order and badge shift logs: deduplicate on primary key (`order_id` / `shift_id`) | Standard primary-key deduplication; zero ambiguity |
| SF12 | Unlabelled manufacturing distractors (`plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `LPA_Facility_Energy_Audit_2026.pdf`) | Excluded by scope (`LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1) |

## Closure table

| Axis | Status | Closure |
|---|---|---|
| 1. Population | Closed | Seven active Gothenburg electromechanical assembly cells (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`) per `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 |
| 2. Outcome definition | Closed | `Total_Risk_Rate_2027 = MSD_Overexertion_Rate_2027 + Cognitive_Error_Rate_2027 + Tooling_Incident_Rate_2027` per 1,000 planned 2027 operator-hours, all logged EHS MSD severity tiers included (Sec 1.2) |
| 3. Forecast horizon | Closed | Jan-Dec 2027 (365 calendar days, 12 monthly staffing steps per Sec 1.2) |
| 4. Threshold & tie-break | Closed | Mandatory Workstation Redesign iff `Total_Risk_Rate_2027 >= 20.00` (Sec 1.2); min clearance 1.15 |
| 5. Units & scale | Closed | Events per 1,000 planned 2027 operator-hours; capex in kSEK; dimensions in cm and kg |
| 6. Date convention | Closed | Uniform ISO `YYYY-MM-DD` across every file (zero mixed date formats) |
| 7. Legacy IDs | Closed | Q1-2024 legacy cell codes `LPA-C1..LPA-C7` mapped via `cell_code_crosswalk.csv` |
| 8. Duplicate rows | Closed | Deduplicated on primary keys `order_id` and `shift_id` |
| 9. Superseded versions | Closed | Filter `capital_ergonomics_plan_2027.xlsx` to `plan_status = APPROVED_2027` (3 `DRAFT_2026` rows dropped) |
| 10. Distractors | Closed | 3 non-ergonomics plant utilities/logistics files excluded by Sec 1.1 scope |
| 11. Step 1 anthropometric linkage | Closed | Every `operator_id` and `part_sku` maps 100% cleanly across MES, SKU specs, anthropometry, EHS log, and 2027 work allocations (shift-bounded daily MES <= 8.9 h, hazard-weighted daily EHS dates) |
| 12. Step 1 estimator family | Closed | 10 blind estimators (monthly & daily grain, Id-Poisson, Log-Poisson, NB, WLS, Huber, L1, power-free, bins, recent-24m) all preserve 7/7 designations |
| 13. Step 1 fixture offsets | Closed | Exact 2027 workstation fixture elevation shifts filed in `production_schedule_and_staffing_2027.xlsx` (`2027_Cell_Fixtures`) |
| 14. Step 2 certification integrity | Closed | Every operator's `cert_issue_date <= first_shift_date` and `hire_year <= year(cert_issue_date)` |
| 15. Step 2 rollout determinism | Closed | Exact deterministic expected cohort-age distribution across Jan-Dec 2027 (start-of-month & end-of-month exit timing both inside bands) |
| 16. Step 2 estimator family | Closed | 10 blind attrition + learning-curve estimators (including end-of-month exit & cubic spline) all preserve 7/7 designations |
| 17. Step 3 slippage definition | Closed | `(handover_date - planned_commission_date) / 30.4375` calendar months across 192 completed retrofits on Swedish business days |
| 18. Step 3 tool hazard rates | Closed | Empirical legacy pneumatic vs DC nutrunner incident rates per 1,000 tool-hours from 2024-2026 exposure & vibration logs |
| 19. Step 3 estimator family | Closed | 10 blind slippage & heterogeneity specifications (including Empirical Bayes shrinkage & cell-FE Poisson) all preserve 7/7 designations |
| 20. Calendar realism | Closed | Authentic Swedish working days (skipping weekends and Swedish public holidays) across 2024-2026 |
| 21. Deliverable scope | Closed | Single linked Excel workbook `lpa_ergonomic_redesign_2027.xlsx` with live formulas |
| 22. Independence & rubric | Closed | 3 strictly disjoint steps (`25/25/25`), figure-free Rec (`15`), IF (`10`), zero cross-step Combine grading |

## Literal reader

A literal reader who cleans all 15 operational files, drops the 3 `DRAFT_2026` retrofit rows and 3 plant distractors, and reads `LPA_Ergonomic_Safety_Standard_2027.pdf` word for word finds every ergonomic accounting definition (`MSD_Overexertion_Rate_2027` across all logged severity tiers, `Cognitive_Error_Rate_2027`, `Tooling_Incident_Rate_2027`, `Total_Risk_Rate_2027`, and the `20.00` redesign line) pinned with zero ambiguity and zero method hints. Taking trailing 2026 incident rates and scheduled retrofit dates misclassifies 6 of 7 cells (`direct` F1-F3 composite 4.69x); upgrading to a part-mass Poisson GLM, zero-attrition learning-curve aging, and plant-mean retrofit delay still misses all 4 Redesign cells (`rigorous` F1-F3 composite 4.12x); only reconstructing paired operator-to-SKU overhead torque, survivor-cohort cell attrition, and interlock-driven commissioning slippage closes all three 2026 checks and lands the uniquely forced 7-cell designation across all 31 blind variants and all 1,000 Cartesian combinations.

## Prompt contract

One plain paragraph, 446 characters (61 words), question-first (`what`), zero rounding rules, zero attached filenames, zero method or comparison hints. Names Lindholmen Precision Assembly, the 2027 Gothenburg cell workstation designation decision (mandatory workstation redesign versus routine ergonomic monitoring), the single linked Excel workbook for the 2027 workplace ergonomics inspection, and the three independent step outputs (`projected 2027 musculoskeletal overexertion rate`, `cognitive assembly error rate`, and `hand-arm tooling incident rate`) alongside total risk rate against the redesign line.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Mandatory Workstation Redesign line | >= 20.00 total ergonomic events per 1,000 planned 2027 operator-hours | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.2 |
| Forecast horizon | Jan-Dec 2027 (365 calendar days, 12 monthly steps) | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.2 |
| Evaluation denominator | Planned 2027 cell operator-hours | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 & `production_schedule_and_staffing_2027.xlsx` |
| Approved 2027 capital retrofit scope | `plan_status = APPROVED_2027` | Filed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 & `capital_ergonomics_plan_2027.xlsx` |
| Step 1 overhead torque MSD hazard | Fitted blindly on 2024-2026 MES + SKU + anthropometry + EHS logs | Estimated blindly (12-variant family spread <= 0.65, including daily-grain models) |
| Step 2 cell attrition & learning curve | Fitted blindly on 2024-2026 badge + cert register + QA logs | Estimated blindly (11-variant family spread <= 0.45, including badge-KM + end-of-month exit & spline) |
| Step 3 interlock x PLC slippage & tool hazards | Fitted blindly on 192 retrofits & 2024-2026 tool exposure/vibration logs | Estimated blindly (13-variant family spread <= 0.75, including 0.9590 duty scaling, EB shrinkage & cell-FE) |

Variant battery: 37 variants across all three modelled subsystems (11 S1 overhead-torque/daily-grain/robust/nonparametric estimators, 10 S2 attrition/exit-timing/learning-curve estimators, 12 S3 slippage/duty-scaling/cell-heterogeneity estimators, plus 4 joint cross-combinations; 1,716 Cartesian combinations) run blindly; every variant files one answer (`REDESIGN`: `PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03`; `MONITORING`: `GEAR-04`, `SENS-05`, `HYDR-06`) with >= 1.15 boundary clearance.

## Tried and rejected

- `ag_task5 v1` (Tasman Rail Operations Control Centre Victorian train-control alarm overruns: LOESS gateway-queue latency + right-censored 12.0s `AUTO_SUPPRESS` lognormal deconvolution, varying-pairing amalgamated night-console Poisson MLE with `m3`, and 4-cell backward rotation/swap logit; archived under `runs/arch1_run1.md`): a single 26-minute frontier platform run cracked all three v1 mathematical mechanisms and classified 6 of 7 desks right (`GIPP-REG` missed 18.0 by only 0.20 solely from omitting desk fixed effects). Root causes eliminated in v2: v1 used clean textbook statistical models with synthetic round clamp `12.0 s` and narrow operational noise that modern frontier models reconstruct directly. All three v1 mechanisms are logged as reflexes `R110-R112` in `precedents.json`.

## Build brief

World: Lindholmen Precision Assembly AB (`LPA`, Gothenburg, Sweden, SEK), 7 electromechanical assembly cells (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`), as of `2026-12-31`, Seed `1547`.
Frozen: `core.py` mathematical laws (`S1_TRUE`, `S2_TRUE`, `S3_TRUE`, `CELL_META`, `THRESHOLD_RATE = 20.00`), golden 7-cell designation (`REDESIGN`: `PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03`; `MONITORING`: `SENS-05`, `GEAR-04`, `HYDR-06`), and v6 rubric shares (`25/25/25 + 15 + 10`).
Files: 15 usable operational files (`LPA_Ergonomic_Safety_Standard_2027.pdf`, `LPA_Plant_Operations_Charter_2026.pdf`, `cell_code_crosswalk.csv`, `part_sku_engineering_specs.csv`, `operator_anthropometry_roster_2026.csv`, `mes_work_order_executions_2024_2026.csv`, `ehs_ergonomic_incident_log_2024_2026.csv`, `training_qualification_register_2026.csv`, `badge_shift_attendance_log_2024_2026.csv`, `qa_assembly_defect_log_2024_2026.csv`, `past_tooling_retrofit_log_2022_2026.csv`, `cell_tooling_exposure_2024_2026.csv`, `tool_vibration_incident_log_2024_2026.csv`, `production_schedule_and_staffing_2027.xlsx`, `capital_ergonomics_plan_2027.xlsx`) + 3 unlabelled Swedish industrial distractors (`plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `LPA_Facility_Energy_Audit_2026.pdf`) = 18 files in `target.zip` across 3 categories (document, spreadsheet, structured).
Never filed: No structural overhead-torque, learning-curve, attrition-survival, or commissioning-slippage equations in any PDF; no data dictionary, readme, or extract note describing pack schemas (H9); no pre-computed `overhang_cm`, `overhead_torque`, `cum_shifts`, `attrition_rate`, or `slip_months` columns; no hint of assortative operator-SKU pairing, cell turnover divergence, or safety-interlock commissioning queues.
Goldens: Single linked workbook `ag_task5/golden/lpa_ergonomic_redesign_2027.xlsx` (bundled into `ag_task5/golden.zip`) with live Excel formulas (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Overhead_Torque`, `S2_Cognitive_Attrition`, `S3_Tooling_Slippage`, `Falsification_2026`, `Sensitivity_Variants`) scrubbed via `postprocess.py`, plus `ag_task5/submission.md` in the clean 2026-12-07 house style.
Free: Narrative wording of `LPA_Plant_Operations_Charter_2026.pdf`, distractor row details, workbook visual palette/layout, and exact Excel cell coordinates (verified via LibreOffice Calc recalculation in `checks.py`).
