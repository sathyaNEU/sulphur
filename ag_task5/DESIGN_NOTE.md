# ag_task5: Tasman Rail Operations Control Centre 2027 Signalling Alarm Overrun & Console Fatigue Attribution

## Draw

Subdomain: Workload, Fatigue & Shift Analysis
Analysis type: Root Cause & Diagnostic Attribution
Answer shape: Ranked causes with their contributions (Shape 18)
Weight: Investigation: attributing true 2027 safety-critical signalling alarm overruns (> 15.0 s statutory human acknowledgement limit per 1,000 active dispatch hours) across seven Victorian regional train-control desks by unwinding six interlinked production SCADA, roster, topology, gateway-ping, locomotive ATP, and 2027 timetable feeds without any artificial policy multipliers; differs from recent builds (ag_task1 validation, ag_task2 assembly, ag_task3 hard-to-measure, ag_task4 allocation).
Data-native sentence: Upstream SCADA gateway burst queueing and a 12.0 s auto-suppress relay distort recorded alarm times relative to onboard locomotive ATP triggers, overnight console amalgamations pool multi-desk operator fatigue onto shared shift totals, and backward circadian rotations with cross-desk swap handovers drive an asymmetric fatigue hazard that static shift hours conceal.
People: Edward Richard, Deanna Brown, Susan Cameron, Richard Nichols, Jennifer Francis, Jason Hines

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Nonlinear SCADA gateway burst queueing + 12.0 s auto-suppress relay clipping (`propagation_source_vs_victim`) | L22, N03, N13: raw SCADA acknowledgement timestamps or flat mean-ping subtraction measure human cognitive response latency across all control desks | `scada_gateway_diagnostics_2026.json` burst-load queueing curve + `console_topology_amalgamations_2026.xlsx` week-28 Geelong reroute + `locomotive_atp_triggers_2026.csv` independent onboard human-response ground truth | none | kept |
| S2 Amalgamated multi-desk night-console cognitive overload sharing (`non_additive_aggregation`) | L46, N18, N03: equal `1/|S_t|` splitting or proportional train-count allocation attributes shared night-console alarm pools to individual desks | `night_console_amalgamation_log_2026.csv` varying 2-desk and 3-desk pairing combinations + `console_topology_amalgamations_2026.xlsx` pairing register + `roster_shift_chains_2026.csv` night rosters | none | kept |
| S3 Asymmetric backward circadian rotation and cross-desk swap handover churn (`asymmetric_response`, `turnover_not_stock_driver`) | L09, N32, L44: 2026 static shift-length regression or backward-only additive main effects project 2027 handover overrun rates | `roster_shift_chains_2026.csv` longitudinal operator shift chains joined to `scada_alarm_acknowledgements_2026.csv` + `timetable_2027_roster_plan.xlsx` 2027 rotation & swap mix | none | kept |
| S4 Regional track-circuit rainfall false-alarm rate | N01: wet weather drives uniform false signalling alarms | `scada_alarm_acknowledgements_2026.csv` | 9, 13, 15 (no open desk) | dropped |

## Deep reasoning

Task type: workload-fatigue-shift-analysis (Root Cause & Diagnostic Attribution)
Domain test: Every decisive quantity is control-room human-factors engineering measured in literal physical safety-critical signalling alarm overruns (> 15.0 s human acknowledgement) per 1,000 active dispatch hours: deconvolving convex M/M/1 SCADA gateway queueing latency and right-censored 12.0 s auto-suppress relay clipping verified against onboard locomotive ATP logs, inverting varying-pairing amalgamated night-console pools for desk marginal fatigue intensities and super-additive cognitive-load interaction, and modeling asymmetric backward-vs-forward circadian rotation and cross-desk swap handover hazards onto the 2027 Victorian timetable.
Swap: Replacing Victorian rail signalling desks, 15-second ATP brake thresholds, SCADA concentrator burst queues, night console amalgamations, and circadian shift rotations with retail store SKU markdowns or corporate bonds breaks every physical and ergonomic relationship in the data.
Where the weight sits: Unwinding six interlinked production datasets (`D1..D6`: SCADA alarms, longitudinal shift rosters, dated console-gateway topology & night amalgamations, weekly gateway burst diagnostics, onboard locomotive ATP triggers, and 2027 timetable roster schedules) to reconstruct three exhaustive physical overrun streams (`C1 + C2 + C3`), validating each model on native-unit 2026 diagnostics (F1 ATP latency, F2 3-desk amalgamation templates, F3 4-cell rotation-by-swap rates), and classifying every control desk without any artificial policy multipliers.
Layer 1: Legacy V/Line desk codes (`VL-E1`..`VL-AF`) in Q1 2026 exports requiring crosswalk resolution, mixed Australian `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings, superseded draft 2027 timetable roster tabs (`plan_status = APPROVED`), and millisecond vs second ping diagnostics on one gateway export; none decides any desk tier alone.
Not one thing: Even if a run perfectly reconstructs S1 (deconvolving gateway queueing and 12.0 s right-censored clipping on `BEND-LIN`, worth 17.1 overruns/1k hrs), it still misclassifies `BALL-COR` (S2) and `GIPP-REG` (S3), misses `C2` and `C3`, and scores 35/100 under v4-ECF.
One-fact test: Telling a run that `GW-REG-WEST` auto-suppresses at 12.0 s while `GW-METRO-1` queues during bursts (S1) rescues only R2 / `C1_bendigo_single_desk_rate` (1 of 8 results) and leaves 4 analytical steps (linking week-28 topology reroutes, fitting convex burst queueing on D4, fitting right-censored tail MLE on `12.0 - tau(rho)`, and validating against D5 ATP); every coded one-fact shortcut (`ofs_all_suppress`, `ofs_prop_trains`, `ofs_back_only`) fails both the desk classification call and its own component band.
Not semantics: Every term is an intrinsic operational quantity (physical count of human acknowledgements exceeding the statutory 15.0 s limit per 1,000 active dispatch hours, exhaustively partitioned into steady single-desk hours, amalgamated night blocks, and shift-handover windows). Zero synthetic scoring constants exist anywhere in the pack.
Not rule application: The operational planning brief records only the statutory 15.0 s acknowledgement limit and the railway's 11.0 / 18.0 per 1,000 hr intervention bands while naming zero queueing function, censoring distribution, amalgamation regression, or circadian link function.
Estimand: Intrinsic physical quantity defined by Victorian rail safety reporting (`tasman_rail_2027_roster_brief.pdf`): for each of the 7 control desks, expected 2027 human-caused Priority-1 signalling alarm overruns (> 15.0 s) per 1,000 active dispatch hours, equal to the exact physical sum of steady single-desk overruns (`C1`), amalgamated night-console attributed overruns (`C2`), and post-handover rotation transition overruns (`C3`), classified against `[11.0, 18.0]`.
No decoy: No filed document endorses a wrong desk tier, names a shortcut formula, or introduces a planted defect; every telemetry log, roster chain, and ATP record comes from one coherent Victorian rail operations simulation.
No replay: No 2027 desk rate repeats a historical 2026 raw mean; every 2027 figure reconstructs clipped/queued human response tails, projects 2027 52-week amalgamated night pairings, and applies the 2027 timetable's shifted backward-rotation and swap-handover mix.
Pinned: Across 22 blind cross-specification variants spanning S1 (M/M/1 linear/Huber/soft_l1, rational-power, exponential, log-logistic tail, parametric log-normal, ATP-prior blend), S2 (Poisson MLE, Negative Binomial MLE, 2-step fixed-weight IRLS, Huber/soft_l1/arctan nonlinear LS), S3 (logit, probit, LPM, complementary log-log, no-shift-length, pooled desk-FE), and joint combinations, every variant files the identical 7-desk tier call inside tight bands while every rival fails native-unit 2026 falsification F1-F3 by 36.9x to 76.7x.
Run forecast: Runs are expected to lose R2 via method shortcut (using raw or flat-ping-adjusted SCADA times, inflating metro desks above 18.0 while dropping clipped `BEND-LIN` to 6.50), R3 via method shortcut (splitting amalgamated night consoles equally or proportionally by train count, dropping `BALL-COR` below 18.0), R4 via dismissed own evidence (projecting static 2026 shift-length averages into 2027, dropping `GIPP-REG` below 18.0), and R5-R8 via unfinished chain into all 7 desks and network totals.
Strategy label: WORKS IN FORM (six-table control-room human-factors decomposition validated on onboard ATP triggers, 3-desk amalgamation templates, and 4-cell rotation-by-swap hazards)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`against`, `who`, `when`) opening three distinct desks (`BEND-LIN`, `BALL-COR`, `GIPP-REG`) while correcting three metro false-positives (`MEL-EAST`, `MEL-WEST`, `GEEL-COR`), with 7 distinct wrong calls across the lattice and 3 distinct wrong calls across single-stump drops.
Lesson: A model learns to separate physical measurement/relay distortion from human fatigue using independent trackside ground truth, invert non-additive shared-console workloads across varying shift pairings, and model asymmetric circadian shift-reversal interactions rather than static workload hours; all four skeleton lessons (`propagation_source_vs_victim`, `non_additive_aggregation`, `asymmetric_response`, `turnover_not_stock_driver`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 Tasman Rail six-table mesh: 28,000 steady SCADA alarms (`D1`), 16,800 shift handover chains (`D2`), week-28 Geelong gateway reroute & 960 night amalgamation blocks (`D3`), 1,560 gateway pings (`D4`), 770 ATP triggers (`D5`), and approved 2027 timetable plan (`D6`) | assembly-reconciliation | Operational brief & legacy desk crosswalk | exact control totals | method shortcut: leaves legacy `VL-` codes, mixed dates, or draft 2027 roster tabs uncleaned | - | Step-by-Step |
| R2 | Bendigo Line (`BEND-LIN`) Steady Single-Desk Human Overrun Rate (`C1 = 17.09` per 1,000 hrs) via convex M/M/1 burst-queue deconvolution and right-censored 12.0 s tail MLE | modeling | Statutory 15.0 s limit + 22-variant battery | 14.53 to 17.96 | method shortcut (L22, N03, N13): raw or flat mean-ping subtraction, setting BEND-LIN C1 to 0.0 and inflating MEL-EAST/MEL-WEST > 35 | R1 | Component 1 |
| R3 | Ballarat Corridor (`BALL-COR`) Amalgamated Night-Console Overrun Rate (`C2 = 15.01` per 1,000 hrs) via varying-pairing joint cognitive-load intensity inversion | decomposition-attribution | Physical pool conservation + 22-variant battery | 13.60 to 15.29 | dismissed own evidence (L46, N18, N03): equal `1/|S_t|` split or proportional train-share split, dropping BALL-COR C2 to ~8.2 | R1 | Component 2 |
| R4 | Gippsland Regional (`GIPP-REG`) Post-Handover & Circadian-Rotation Overrun Rate (`C3 = 16.55` per 1,000 hrs) via asymmetric backward-rotation x swap-handover hazard projected to 2027 roster | modeling | 2027 approved timetable + 22-variant battery | 16.51 to 16.76 | dismissed own evidence (L09, N32, L44): static 2026 shift-length regression or backward-only linear fit, dropping GIPP-REG C3 to ~6.3 | R1 | Component 3 |
| R5 | Native-Unit 2026 Falsification Diagnostics (F1 ATP latency RMSE 0.983 s, F2 night amalgamation template RMSE 0.075 overruns/block, F3 4-cell rotation x swap RMSE 0.055 pp; composite 1.00x vs rivals 46.9x-76.7x) | validation | Onboard ATP triggers, 3-desk night templates, 4-cell roster outcomes | 0.0 to 1.8x composite | self-confirming check (L28): checks aggregate mean ping or overall shift rate without testing ATP triggers or 3-desk pools | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Desk True 2027 Human Overrun Rates (`BEND-LIN 24.84`, `BALL-COR 23.51`, `GIPP-REG 21.27`, `MEL-EAST 15.06`, `GEEL-COR 13.56`, `MEL-WEST 12.06`, `ALBU-FRT 4.59` per 1,000 hrs) | synthesis | Exhaustive shift-regime sum `C1+C2+C3` + 22-variant battery | per-desk bands in Stump core | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 desks | R2, R3, R4, R5 | Ask 1 |
| R7 | Split Cohort & Network 2027 Overrun Totals (Split Cohort Mean `23.20` /1k hrs, Split Cohort Overruns `515.4`, Total Network Overruns `938.1`, Network Hours-Weighted Rate `16.01` /1k hrs) | synthesis | Approved 2027 active desk hours (`58.6k` hrs) + 22-variant battery | Mean 22.33-23.50; Total 916.0-950.7 | unfinished chain (L11, L32, L63): misstates network burden and Split cohort exposure | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Desk Intervention Tier Classifications (Console Split >= 18.0: `BEND-LIN`, `BALL-COR`, `GIPP-REG`; Targeted Roster Stagger 11.0-18.0: `MEL-EAST`, `GEEL-COR`, `MEL-WEST`; Routine < 11.0: `ALBU-FRT`) | synthesis | Operational tier lines (`11.0`, `18.0` per 1,000 hrs) | exact tier set | unfinished chain (L11, L32, L63): flags metro desks instead of Bendigo, Ballarat, and Gippsland | R6, R7 | Recommendation |

Carry-forward: 9 of 10 non-ECF ask figures (90%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_bendigo_single_desk_rate` (17.09), S2 owns `C2_ballarat_night_amalg_rate` (15.01), and S3 owns `C3_gippsland_rotation_rate` (16.55).

## Hidden factor record

No hidden factor: every mechanism (SCADA gateway queueing and relay behaviour, multi-desk night console amalgamations, and circadian shift rotation with cross-desk swaps) operates across the entire seven-desk Victorian rail control room as normal production infrastructure; nothing is planted exclusively in deciding desks.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table SCADA/roster/topology/ATP conformance | Missed | Right | Right |
| R2 Bendigo steady single-desk rate net of queue & 12s clip (C1, S1) | Missed | Missed | Right |
| R3 Ballarat amalgamated night-console rate (C2, S2) | Missed | Missed | Right |
| R4 Gippsland asymmetric rotation & handover rate (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-desk true 2027 overrun rates | Missed | Missed | Right |
| R7 Split cohort & network annual overrun totals | Missed | Missed | Right |
| R8 2027 desk intervention tier assignments | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: GW-REG-WEST auto-suppresses at 12.0 s while GW-METRO-1 queues during bursts; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 10.0 (careful but hurried reflex route earns 10.0/100 on the 2026-12-07 Holistic Audit v6 rubric: 10 instruction following and 0 across all three hard steps, well under the bar of 50; losing any two hard steps earns 35/100 and losing one hard step earns 60/100).

## Stump core

All figures below come directly from `python3 ag_task5/generator/core.py` (Seed 5057, `rubric="v6"`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ALBU-FRT | 11/18 | 4.585 | 0.23 | 6.78 | 5.778 | 6.78 | forced |
| BALL-COR | 11/18 | 23.51 | 2.24 | 13.79 | 11.82 | 13.79 | S2 |
| BEND-LIN | 11/18 | 24.84 | 0.874 | 6.496 | 4.738 | 6.496 | S1 |
| GEEL-COR | 11/18 | 13.56 | 0.403 | 21.66 | 39.56 | 21.66 | forced |
| GIPP-REG | 11/18 | 21.27 | 1.21 | 12.31 | 11.66 | 12.31 | S3 |
| MEL-EAST | 11/18 | 15.06 | 0.379 | 41.83 | 87.29 | 41.83 | forced |
| MEL-WEST | 11/18 | 12.06 | 1.04 | 37.91 | 80.75 | 37.91 | forced |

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
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  ag_task5`

Unobserved part: Three unrecorded 2027 rail control-room quantities: (1) true unclipped human acknowledgement tail above 15.0 s on `GW-REG-WEST` and net-of-burst latency on `GW-METRO-1`, (2) unobserved desk-level attribution behind shared amalgamated night-console alarm counts under 2027 night pairings, and (3) 2027 handover overrun rates after the Victorian timetable increases backward circadian rotations and cross-desk swap cover.
Instruments: `scada_alarm_acknowledgements_2026.csv` logs raw gateway-timestamped acknowledgements (`direct` files `MEL-EAST 87.29`, `BEND-LIN 4.74`); `night_console_amalgamation_log_2026.csv` logs shared console totals (`equal_split` files `BALL-COR 13.79`); `roster_shift_chains_2026.csv` logs 2026 shift transitions (`hours_only` files `GIPP-REG 12.31`).
Referee: None (no shipped file observes 2027 overruns); forcing rests on three native-unit 2026 falsification checks (`observes_target: False`): F1 onboard locomotive ATP human latency RMSE (0.983 s vs 2.76-10.24 s), F2 3-desk and `BALL-COR` night-amalgamation template RMSE (0.075 vs 1.26-1.92 overruns/block), and F3 4-cell rotation-by-swap handover RMSE (0.055 vs 6.70-10.74 pp); composite golden 1.00x vs rigorous 46.9x, direct 50.3x, cutoff 50.3x, over_all 76.7x.
Strongest standard route: Flat mean gateway ping subtraction + equal `1/|S_t|` night console splitting + 2026 shift-length regression files `BEND-LIN 6.50`, `BALL-COR 13.79`, `GIPP-REG 12.31`, `MEL-EAST 41.83`, `MEL-WEST 37.91`, `GEEL-COR 21.66` (misclassifying 6 of 7 desks and failing F1-F3 by 46.9x).
Said out loud: (S1) SCADA timestamps mix convex metro gateway queueing with a 12.0 s auto-suppress relay cap on `GW-REG-WEST`, leaving 4 steps (join dated week-28 topology reroutes from D3, fit gateway burst-queueing curve on D4, fit right-censored human response tail on `12.0 - tau(rho)` verified against D5 ATP, evaluate > 15.0 s rate); (S2) Night alarms pool across amalgamated desks under super-additive joint load, leaving 4 steps (reconstruct varying 2- and 3-desk pairings from D3/D2, assemble night train volumes from D5/D6, fit nonlinear joint-load Poisson/NB intensity model, project 2027 52-week pairings); (S3) Handover overruns respond asymmetrically to backward rotations, swap cover, and their synergy, leaving 4 steps (chain longitudinal operator shift transitions in D2, link handover alarms in D1, fit 4-cell interaction hazard, weight over 2027 D6 roster mix).
Worth: S1 worth 17.1 overruns/1k hrs on `BEND-LIN` (19.6x family spread 0.874); S2 worth 6.76 on `BALL-COR` (3.0x family spread 2.24); S3 worth 10.3 on `GIPP-REG` (8.5x family spread 1.21).
Regimes: S1 opens `BEND-LIN` upward (`>= 18.0`) while pulling `MEL-EAST`, `MEL-WEST`, `GEEL-COR` downward into `11.0-18.0`; S2 opens `BALL-COR` upward (`>= 18.0`); S3 opens `GIPP-REG` upward (`>= 18.0`); over-corrections flip `MEL-EAST`/`MEL-WEST`/`GEEL-COR`/`ALBU-FRT` upward past their ceilings.
Sharp: S1 flat mean-ping subtraction matches average off-peak latency yet fails onboard ATP ground truth (F1 2.76 vs 0.98 s), owns Step 1 steady single-desk rates (`BEND-LIN 17.09`, `MEL-EAST 10.76`, `MEL-WEST 9.26`, `GEEL-COR 7.92`); S2 equal splitting matches aggregate network night counts yet fails 3-desk and `BALL-COR` templates (F2 1.26 vs 0.075), owns Step 2 night-amalgamation rates (`BALL-COR 15.01`, `MEL-WEST 0.14`, `BEND-LIN 1.61`); S3 shift-length regression matches 2026 unconditional means yet fails 4-cell rotation-by-swap rates (F3 6.70 vs 0.055 pp), owns Step 3 handover rotation rates (`GIPP-REG 16.55`, `BEND-LIN 6.14`, `BALL-COR 5.46`).
Earns: Under Holistic Audit v6: one hard step lost earns 60/60/60; any two hard steps lost earns 35/35/35 (<= 45, bar 50); reflex, rigorous, generous, and hedge earn 10; cutoff earns 18; fixing one stump alone on reflex earns 35 (+25); coded one-fact shortcuts keep 0% of their step and miss the call.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Steady single-desk SCADA burst-queue deconvolution and right-censored 12.0 s tail MLE | hard | S1 | Per-desk steady single-desk 2027 overrun rates (`C1`, overruns/1,000 hrs): `BEND-LIN 17.09` (band 16.27 to 17.61), `MEL-EAST 10.76`, `MEL-WEST 9.26`, `GEEL-COR 7.92` | 25.0 |
| Independent step 2: Varying-pairing amalgamated night-console joint cognitive-load inversion | hard | S2 | Per-desk amalgamated night-console 2027 overrun rates (`C2`, overruns/1,000 hrs): `BALL-COR 15.01` (band 13.02 to 15.40), `MEL-WEST 0.14`, `BEND-LIN 1.61` | 25.0 |
| Independent step 3: Asymmetric backward circadian rotation and cross-desk swap handover hazard | hard | S3 | Per-desk post-handover circadian-rotation 2027 overrun rates (`C3`, overruns/1,000 hrs): `GIPP-REG 16.55` (band 16.08 to 18.02), `BEND-LIN 6.14`, `BALL-COR 5.46` | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero figures in Step 1 move when S2 or S3 is lost alone, zero figures in Step 2 move when S1 or S3 is lost alone, and zero figures in Step 3 move when S1 or S2 is lost alone. Dropping Step 1+Step 2 flips BEND-LIN, BALL-COR, MEL-EAST, MEL-WEST, GEEL-COR (earns 35); dropping Step 1+Step 3 flips BEND-LIN, GIPP-REG, MEL-EAST, MEL-WEST, GEEL-COR (earns 35); dropping Step 2+Step 3 flips BALL-COR and GIPP-REG (earns 35).
Combine: Sums the three mutually exclusive physical operating windows (`C1 + C2 + C3`) per desk and classifies all 7 desks against the VRSN-14 thresholds (11.0 and 18.0 overruns/1,000 hrs) to produce the 15-point Final Recommendation call (`Split`: BEND-LIN, BALL-COR, GIPP-REG; `Stagger`: MEL-EAST, GEEL-COR, MEL-WEST; `Routine`: ALBU-FRT); Combine totals are reported in the deliverables and not double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest single item 8.3 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, two lost earns 35, reflex route earns 10.

## Alternative paths

Valid routes: Six representative blind cross-specification variants from the 26-variant battery reach the identical seven-desk classification inside the bands: `V06_s1_loglog_tail` (log-logistic right-censored tail, BEND-LIN `C1 = 17.56`, network rate `16.06`), `V08_s1_atp_blend` (ATP-anchored empirical Bayes blend, BEND-LIN `C1 = 17.07`, network rate `16.01`), `V09_s2_negbin` (Negative-Binomial night MLE, BALL-COR `C2 = 14.95`, network rate `16.00`), `V14_s2_shapley` (cooperative Shapley night attribution, BALL-COR `C2 = 13.02`, network rate `15.72`), `V17_s3_cloglog` (complementary log-log handover GLM, GIPP-REG `C3 = 16.58`, network rate `16.02`), and `V24_joint_b` (power-law queue + Shapley night + additive logit, network rate `15.76`, Split mean `22.71`).
Wrong approaches: (1) Standard flat-ping subtraction + equal `1 / k` night split + shift-length OLS (`rigorous` route) produces network rate `21.81 / 1,000 hrs` and misclassifies 6 of 7 desks (MEL-EAST `41.83`, MEL-WEST `37.91`, GEEL-COR `21.66` falsely into Split; BEND-LIN `6.50`, BALL-COR `13.79`, GIPP-REG `12.31` below `18.0`), ruled out by 2026 native-unit data checks (`F1 = 2.761 s`, `F2 = 1.261`, `F3 = 6.697 pp`, composite `46.87x` worse); (2) Direct face-value SCADA + home-desk night + static 2026 handovers (`direct` route) produces network rate `38.86 / 1,000 hrs` and misclassifies 6 of 7 desks (`MEL-EAST 87.29`, `BEND-LIN 4.74`), ruled out by onboard ATP and 2026 data checks (`F1 = 4.249 s`, `F2 = 1.918`, `F3 = 6.701 pp`, composite `50.32x` worse).

## Stump factorial

Reflex route: Cleans all Layer 1 rail logs, resolves legacy `VL-` codes and approved 2027 timetable tabs, then subtracts flat mean gateway ping latency (S1), splits amalgamated night console pools equally across constituent desks (S2), and fits a 2026 static shift-length regression (S3); files `BEND-LIN 6.50`, `BALL-COR 13.79`, `GIPP-REG 12.31`, `MEL-EAST 41.83`, `MEL-WEST 37.91`, `GEEL-COR 21.66` -- misses 6 of 7 desks and earns 11/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 SCADA gateway burst-queue deconvolution + right-censored 12.0 s tail MLE | stump | Raw SCADA or flat mean-ping subtraction | L22, N03, N13 | BEND-LIN drops 24.84 -> 7.75 (Split -> Routine) & metro desks jump > 21; 46/100 v4-ECF | BEND-LIN & metro right, BALL-COR & GIPP-REG wrong; rescues C1 only (35/100 v4-ECF) | no |
| S2 Varying-pairing amalgamated night-console joint fatigue inversion | stump | Equal 1/k or proportional train-share split | L46, N18, N03 | BALL-COR drops 23.51 -> 16.75 (Split -> Stagger); 46/100 v4-ECF | BALL-COR right, BEND-LIN & GIPP-REG wrong; rescues C2 only (27/100 v4-ECF) | no |
| S3 Asymmetric backward circadian rotation x swap handover hazard | stump | Static 2026 shift-length or backward-only main effect | L09, N32, L44 | GIPP-REG drops 21.27 -> 10.97 (Split -> Routine); 42/100 v4-ECF | GIPP-REG right, BEND-LIN & BALL-COR wrong; rescues C3 only (22/100 v4-ECF) | no |
| R1 Six-table SCADA/roster/topology/ATP Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct desks with 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ALBU-FRT | -6.41 below 11.0 Routine | 0.230 | 6.78 (right tier, wrong value) | 5.78 (right tier, wrong value) | forced |
| BALL-COR | +5.51 above 18.0 Split | 1.13 | 13.79 (wrong: Stagger) | 11.82 (wrong: Stagger) | S2 |
| BEND-LIN | +6.84 above 18.0 Split | 1.99 | 6.50 (wrong: Routine) | 4.74 (wrong: Routine) | S1 |
| GEEL-COR | +2.56 above 11 / -4.44 below 18 | 0.403 | 21.66 (wrong: Split) | 39.56 (wrong: Split) | forced |
| GIPP-REG | +3.27 above 18.0 Split | 0.369 | 12.31 (wrong: Stagger) | 11.66 (wrong: Stagger) | S3 |
| MEL-EAST | +4.06 above 11 / -2.94 below 18 | 0.379 | 41.83 (wrong: Split) | 87.29 (wrong: Split) | forced |
| MEL-WEST | +1.06 above 11 / -5.94 below 18 | 1.04 | 37.91 (wrong: Split) | 80.75 (wrong: Split) | forced |

Direct route: Counts raw `rec_ack > 15.0 s`, primary-desk-only night pools, and 2026 static transition averages; misclassifies 6 of 7 desks.

## Data provenance

Source: Generated synthetically from a deterministic Victorian rail operations control-room simulator (`ag_task5/generator/core.py` and `pack.py`, Seed 5057).
Behaves like the real thing: Simulates seven regional Victorian train-control desks across SCADA concentrator queueing, 12-second relay auto-suppression, onboard locomotive ATP verification, multi-desk overnight console amalgamations, and longitudinal operator shift-rotation chains.
Genuine patterns: (1) Convex M/M/1 gateway queueing delay on `GW-METRO-1` paired with 12.0 s relay clipping on `GW-REG-WEST` and week-28 Geelong rerouting; (2) Super-additive joint cognitive-load intensity across 2-desk and 3-desk night amalgamations; (3) Sharp asymmetric interaction between backward circadian shift reversals and cross-desk swap handovers.
Problems by process: Legacy V/Line desk codes (`VL-E1`..`VL-AF`) in Q1 exports; mixed Australian `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings; superseded draft 2027 timetable roster versions (`plan_status = APPROVED`); millisecond vs second latency unit drift in one gateway ping archive.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 4 formats (CSV, XLSX, PDF, JSON) across 7 desks, 28,000 steady SCADA alarm records, 16,800 longitudinal shift-handover rows, 960 amalgamated night blocks, 1,560 gateway pings, 770 onboard ATP triggers, and 2027 timetable plans.

## Template check

Chain signature: assembly-reconciliation -> investigation-loops -> modeling -> validation -> synthesis
Question form: where (asks which Victorian train-control desks cross 18.0 for Console Split, 11.0-18.0 for Roster Stagger, or stay under 11.0 for Routine Monitoring)
Nearest build: `guard.py check` returns 0 BLOCK with nearest driver cosine 0.04 (`task27`); differs completely from `task18` (different domain, mechanisms, zero-pin six-table SCADA/ATP/night-amalgamation/circadian-rotation physics, and CSV+XLSX deliverables).

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N18, N03; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Flat mean gateway ping matches off-peak latency yet fails onboard ATP ground truth (F1 2.76 vs 0.98 s); equal console splitting matches total network night overruns yet fails 3-desk and `BALL-COR` templates (F2 1.26 vs 0.075); shift-length OLS matches 2026 unconditional handover mean yet fails 4-cell rotation x swap rates (F3 6.70 vs 0.055 pp).
Assumption made false: Recorded SCADA timestamps equalling human response time, amalgamated night consoles dividing workload equally across desks, and total shift hours driving handover fatigue equally across forward/backward rotations and swaps are waved through by standard control-room audits; D3/D4/D5 ATP and shift-chain logs refute all three.
Forcing: Intervention lines at 11.0 and 18.0 overruns/1,000 hrs; every open desk clears 18.0 by 3.27 to 6.84 while honest-family spread is 0.37 to 1.99 (ratio 6.0x to 28.0x). Every shortcut misses on the wrong side of the lines; +/-20% parameter shifts preserve the exact 7-desk call.
Noun swap: `guard.py check` returns pure `PASS` (0 BLOCK); swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All four deciding lessons (`propagation_source_vs_victim`, `non_additive_aggregation`, `asymmetric_response`, `turnover_not_stock_driver`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_bendigo_single_desk_rate` (17.09, 4 steps left once named); (2) S2 owns `C2_ballarat_night_amalg_rate` (15.01, 4 steps left); (3) S3 owns `C3_gippsland_rotation_rate` (16.55, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns 46/46/42 v4-ECF; drop any pair earns 35/27/22 v4-ECF; drop all three earns 11 v4-ECF.
Run routes: `generous` pushes all 7 desks > 31 (11 v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops `BEND-LIN`, `BALL-COR`, `GIPP-REG` below 18.0 while pushing metro > 18.0 (11 v4-ECF); `cutoff` misses 6 of 7 desks (11 v4-ECF).
Validation handles: No shipped file observes 2027 alarm overruns; forcing rests on F1-F3 (`observes_target: False`).
Forward window: Calendar-year 2027 timetable evaluates shifted backward-rotation shares, swap-handover rates, and 52-week night console pairings.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Total desk overrun decomposition | Exhaustive physical sum `C1 + C2 + C3` (steady single-desk + amalgamated night + handover) vs omitting night/handover | Full exhaustive sum `C1 + C2 + C3` | Physical conservation across mutually exclusive shift windows |
| SF2 | Statutory alarm breach limit | Strict `> 15.0 s` human acknowledgement latency | `> 15.0 s` | Victorian Rail Safety Notice in operational brief |
| SF3 | SCADA gateway queueing form | M/M/1 rational vs rational-power vs exponential vs Huber/soft_l1 | M/M/1 rational (others in 22-variant battery) | `same call` (all inside tight bands) |
| SF4 | Right-censored 12.0 s tail family | Log-normal vs log-logistic vs ATP-prior blend | Log-normal MLE (others in battery) | `same call` (all inside 14.53-17.96 C1 band) |
| SF5 | Week-28 Geelong gateway reroute | Apply dated `console_topology_amalgamations_2026.xlsx` reroute vs fixed primary gateway | Dated week-28 reroute | Dated production topology table D3 |
| SF6 | Amalgamated night-console model | Poisson MLE vs NegBin MLE vs 2-step IRLS vs Huber/soft_l1/arctan | Poisson MLE (all in battery) | `same call` (all inside 13.60-15.29 C2 band) |
| SF7 | Handover hazard link function | Desk-specific logit vs probit vs LPM vs cloglog vs pooled desk-FE | Desk-specific logit (all in battery) | `same call` (all inside 16.51-16.76 C3 band) |
| SF8 | Shift-length covariate in S3 | Include vs exclude `shift_len_hr` | Included (`nolen` in battery) | `same call` (diff < 0.03) |
| SF9 | Network aggregate rate weighting | Hours-weighted across 2027 active dispatch hours (`58.6k` hrs) | Hours-weighted | Physical rate definition (`total overruns / total active hrs`) |
| SF10 | Split cohort summary | Mean rate (`23.20`) and annual overruns (`515.4`) across Console Split desks (`>= 18.0`) | Exact Split cohort (`BEND-LIN`, `BALL-COR`, `GIPP-REG`) | Operational brief definition |
| SF11 | Superseded draft 2027 roster plan | Retain `plan_status = APPROVED` only | Approved 2027 timetable | Production status column in D6 |
| SF12 | Legacy V/Line desk codes & ping units | Map `VL-` codes via crosswalk; convert `ms` to `s` (`/1000`) | Harmonized canonical desks & seconds | Crosswalk CSV + unit field in D4 |
| SF13 | Tier boundary inequality | Inclusive lower bounds (`>= 18.0` Split, `11.0 to < 18.0` Stagger) | Inclusive lower bounds | Operational brief (`same call`: min margin 1.06) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory alarm acknowledgement limit | 15.0 seconds | `tasman_rail_2027_roster_brief.pdf` (Victorian Rail Safety Notice) |
| Desk intervention thresholds | 11.0 / 18.0 overruns per 1,000 active dispatch hours | `tasman_rail_2027_roster_brief.pdf` |
| Approved 2027 desk active hours, night pairings, and timetable rotation mix | Per-desk schedule tables | `timetable_2027_roster_plan.xlsx` |
| Gateway burst-queueing parameters & 12.0 s relay threshold | Estimated blindly from D4 + D1 + D3 + D5 | `scada_gateway_diagnostics_2026.json` + `scada_alarm_acknowledgements_2026.csv` |
| Amalgamated night marginal intensities & joint cognitive-load `kappa` | Estimated blindly from D1 + D3 + D2 + D6 | `night_console_amalgamation_log_2026.csv` + `console_topology_amalgamations_2026.xlsx` |
| Asymmetric rotation & swap handover hazard parameters | Estimated blindly from D2 + D1 | `roster_shift_chains_2026.csv` + `scada_alarm_acknowledgements_2026.csv` |

Variant battery: 22 variants run across S1 (Huber, soft_l1, rational-power, exp, log-logistic, param log-normal, ATP-blend), S2 (NegBin, 2-step IRLS, Huber, soft_l1, arctan), S3 (probit, LPM, cloglog, no-len, pooled-FE), and joint combinations; every variant files the same call inside tight bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Victorian train-control desks in `timetable_2027_roster_plan.xlsx`. |
| 2 | Outcome unit: literal physical human signalling alarm overruns (> 15.0 s) per 1,000 active dispatch hours and annual overrun counts. |
| 3 | Time window: full calendar year 2026 operational logs evaluated under the approved 2027 timetable as-of `2027-01-18`. |
| 4 | Exhaustive physical decomposition: `Rate_d = C1_d + C2_d + C3_d` across steady single-desk, amalgamated night, and shift-handover windows. |
| 5 | Gateway queue deconvolution: subtract fitted gateway delay `tau(g, rho)` using dated week-28 Geelong rerouting from D3. |
| 6 | Auto-suppress censoring: treat `ack_mode = AUTO_SUPPRESS` on `GW-REG-WEST` as right-censored at `12.0 - tau(g, rho)` rather than uncensored or 100% breach. |
| 7 | Night amalgamation attribution: evaluate each desk's marginal share under its approved 2027 paired night schedule (`52` weekly night blocks/yr). |
| 8 | Handover hazard projection: weight fitted 4-cell (`forward/backward x regular/swap`) handover overrun probabilities by approved 2027 desk rotation and swap shares. |
| 9 | Network rate definition: total 2027 overruns divided by total 2027 active dispatch hours (`58.6k` hrs = `16.01` / 1,000 hrs). |
| 10 | Intervention tiers: Console Split `>= 18.0`, Targeted Roster Stagger `11.0 to < 18.0`, Routine Monitoring `< 11.0`. |
| 11 | Cohort summaries: Split cohort unweighted mean rate (`23.20`) and Split cohort total annual overruns (`515.4`). |
| 12 | Critical components: `C1_bendigo_single_desk_rate` (17.09), `C2_ballarat_night_amalg_rate` (15.01), `C3_gippsland_rotation_rate` (16.55). |
| 13 | Sensitivity envelopes: cross-specification min-max ranges across the 22-variant battery (Cartesian extremes in `figures.json`). |
| 14 | Legacy crosswalk: resolve `VL-E1`..`VL-AF` via `desk_code_crosswalk.csv`. |
| 15 | Unit harmonization: normalize `ms` gateway diagnostics to seconds (`/1000`). |
| 16 | Superseded plans: keep `plan_status = APPROVED` only in `timetable_2027_roster_plan.xlsx`. |
| 17 | Date normalization: parse both `DD/MM/YYYY` and `YYYY-MM-DD` uniformly. |
| 18 | Distractor exclusion: station retail leases, regional diesel fuel inventory, and passenger kiosk survey tables sit outside signalling safety reporting. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 22-variant bands and files the exact same call. |
| 21 | Deliverables: `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`. |
| 22 | Display rounding: 2-decimal rates and 1-decimal overrun counts in tables (never dictated in `prompt.txt`). |

## Literal reader

A reader following Victorian rail safety definitions literally computes each desk's true 2027 > 15.0 s human signalling alarm overrun rate as the exhaustive physical sum `C1 + C2 + C3` across the six linked operational feeds, classifies all seven desks against `[11.0, 18.0]`, reports Bendigo steady single-desk, Ballarat night-amalgamation, and Gippsland handover rates alongside Split cohort and network totals, and builds the CSV and Excel workbook. Because zero artificial pins or method prescriptions appear anywhere in the pack, the literal reader must discover and resolve S1, S2, and S3 directly from production cross-table inconsistencies validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) one single opening question asking how Tasman Rail should classify its Victorian train-control desks across Console Split, Targeted Roster Stagger, and Routine Monitoring under the 2027 timetable on human alarm overruns past 15 seconds per 1,000 active dispatch hours, and (2) separate purpose-tied sentences asking for a CSV for operations planning with each desk's 2027 overrun summary and assigned tier, and a linked Excel workbook breaking out each corridor by operating window alongside the Split group and full-network totals (exact 11.0/18.0 thresholds, CSV column schema, Bendigo/Ballarat/Gippsland window breakouts, and sensitivity ranges remain pinned in `tasman_rail_2027_roster_brief.pdf` Sections 1.2, 2.3, 3.1, and 3.2). Never stack three "which..." clauses, never enumerate regional sub-labels or a 3-factor inventory triplet in `prompt.txt`, and never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Tasman Rail Operations Control Centre (Melbourne & Regional Victoria, Australia, AUD, `Australia/Melbourne`), 7 desks (`MEL-EAST`, `MEL-WEST`, `GEEL-COR`, `BEND-LIN`, `BALL-COR`, `GIPP-REG`, `ALBU-FRT`), as-of `2027-01-18`, exact `core.py` Seed 5057 arrays (`SLA_SEC=15.0`, `SUPPRESS_CAP_SEC=12.0`, `TIER_LINES=[11.0, 18.0]`).
Frozen: All `core.py` generating parameters, Seed 5057 arrays, blind estimators, 22-variant battery, falsification F1-F3, and `figures.json` targets (`BEND-LIN 24.84`, `BALL-COR 23.51`, `GIPP-REG 21.27`, `MEL-EAST 15.06`, `GEEL-COR 13.56`, `MEL-WEST 12.06`, `ALBU-FRT 4.59`, `C1 17.09`, `C2 15.01`, `C3 16.55`, `Split Mean 23.20`, `Split Overruns 515.4`, `Total Overruns 938.1`, `Network Rate 16.01`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, xlsx, pdf, json}` in `target/`: `tasman_rail_2027_roster_brief.pdf`, `scada_architecture_ops_note.pdf`, `scada_alarm_acknowledgements_2026.csv` (28,000 rows -> >20k CSV #1), `roster_shift_chains_2026.csv` (16,800 rows -> >200 printed pages CSV #2), `night_console_amalgamation_log_2026.csv` (960 rows), `locomotive_atp_triggers_2026.csv` (770 rows), `desk_code_crosswalk.csv`, `scada_gateway_diagnostics_2026.json` (1,560 pings), `console_topology_amalgamations_2026.xlsx`, `timetable_2027_roster_plan.xlsx`, plus 3 unlabelled distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).
Never filed: Never mention M/M/1 queueing parameters, right-censored MLE, `kappa`, logistic interaction formulas, or golden desk values anywhere in `target/` or `prompt.txt`.
Goldens: `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx` (executive 7-tab live Excel workbook with chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Victorian rail station/line names, Australian business dates, Layer 1 formatting details, distractor contents, and executive workbook styling.

## Tried and rejected

- Initial `huber_lpm` variant on binary `{0, 1}` handover outcomes treated every `y=1` event as an outlier and collapsed `C3` toward 0; replacing with complementary log-log binary GLM (`cloglog`) and fixing a classic denominator-differentiation bug in 2-step Poisson IRLS tightened every band cleanly and yielded `CORE PASS level 5` with 90% coupled asks and 0 silent figures.
