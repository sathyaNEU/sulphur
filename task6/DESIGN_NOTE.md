# task6: Danube Industrial Systems Mutual FY2028 Austrian Process-Equipment Retention vs Reinsurance Cession Call (Architecture 15)

## Stump core

CORE PASS level 5  task6 architecture 15 (seed 61501)

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Centrifugal Pumps | 265/365 | 417.7 | 14.9 | 188.8 | 219.6 | 188.8 | S3 |
| Compressor Trains | 265/365 | 211.9 | 14.5 | 345.2 | 325.1 | 345.2 | forced |
| Cryogenic Valves | 265/365 | 433.4 | 42.5 | 302.3 | 359.1 | 302.3 | S2 |
| Hydraulic Actuators | 265/365 | 426.1 | 22.4 | 271.3 | 238.2 | 271.3 | S1 |
| Optical Encoders | 265/365 | 228.7 | 15.3 | 248.1 | 261.4 | 248.1 | forced |
| Pressure Manifolds | 265/365 | 320.7 | 18.6 | 241.5 | 249.3 | 241.5 | forced |
| Switchgear Breakers | 265/365 | 209.7 | 8.46 | 279.8 | 317 | 279.8 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Hydraulic_Actuators | Step1 | 405 | 387.1 to 413.8 | moves | - | - | lost |
| S1_Pressure_Manifolds | Step1 | 202.4 | 187.8 to 227.8 | moves | - | - | lost |
| S1_Switchgear_Breakers | Step1 | 102 | 101 to 104.8 | moves | - | - | lost |
| S2_Cryogenic_Valves | Step2 | 320.6 | 275.3 to 332 | - | moves | - | lost |
| S2_Optical_Encoders | Step2 | 38.16 | 28.48 to 43.82 | - | moves | - | lost |
| S2_Pressure_Manifolds | Step2 | 140.5 | 124.5 to 147.5 | - | moves | - | lost |
| S3_Centrifugal_Pumps | Step3 | 380.7 | 368.9 to 395 | - | - | moves | lost |
| S3_Compressor_Trains | Step3 | 40.77 | 40.47 to 40.84 | - | - | moves | lost |
| S3_Pressure_Manifolds | Step3 | 103 | 99.54 to 106.1 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (Cede: Cryogenic Valves, Hydraulic Actuators, Centrifugal Pumps; Co-Insure: Pressure Manifolds; Retain: Optical Encoders, Compressor Trains, Switchgear Breakers) | 100 |
| Step1 lost alone | wrong (Hydraulic Actuators drops to Co-Insure; Switchgear Breakers jumps to Co-Insure) | 60 |
| Step2 lost alone | wrong (Cryogenic Valves drops to Co-Insure; Optical Encoders jumps to Co-Insure) | 60 |
| Step3 lost alone | wrong (Centrifugal Pumps drops to Retain; Compressor Trains jumps to Cede) | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong (0 Cede, 4 Co-Insure, 3 Retain; 6 of 7 classes misclassified) | 10 |
| rigorous standard route | wrong (0 Cede, 4 Co-Insure, 3 Retain) | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong (all 7 Retain) | 18 |
| generous run route | wrong (5 Cede, 2 Co-Insure, 0 Retain) | 18 |
| hedge run route | wrong | 27 |

Unobserved part: Each of Danube Industrial Systems Mutual's seven Austrian process-equipment classes has an unobserved FY2028 expected composite reliability loss burden per 1,000 unit-years (EUR thousand) combining three disjoint statistical distributions that no shipped file directly observes: (1) continuous-time degraded-state occupancy per 1,000 active unit-days (unobserved between irregular field diagnostic visits and on active units with zero visits, where visit arrival intensity varies strongly by latent state in opposite directions across classes); (2) underlying unanchored severe repair-claim tail exceedance above EUR 85,000 per 1,000 claims (never observed unanchored because every preliminary field valuation is recorded on one of three independently rotated opening-reference worksheet editions that pull log-severity toward the edition header and compress within-edition dispersion by 1 - gamma_g); and (3) FY2028 expected annual SLA-breach excess disruption hours above the 2.0-hour daily tolerance per fleet-block under the ratified FY2028 servicing timetable (driven by an uncounted dormant servicing-cycle residual backlog deposited during compressed servicing windows that sits silent on normal operating days and discharges with physical depletion only on high-load surge days).

Instruments: (1) `installed_unit_register.csv` (5,464 registered active units across 7 non-uniform equipment classes) joined to `field_diagnostic_inspections_2024_2026.csv` (~48,500 irregular timestamped diagnostic visits recording `NORMAL` or `DEGRADED`); blind spot is opposite-signed state-dependent arrival intensity (`nu_1 / nu_0` from `0.20x` on Hydraulic Actuators to `4.65x` on Switchgear Breakers), so raw visit shares (Hydraulic Actuators 123.9 vs 405.0; Switchgear Breakers 342.0 vs 102.0), Voronoi half-intervals (191.8; 274.2), LOCF (188.2; 275.9), observed-window time weighting (178.8; 272.3), and non-informative 2-state CTMC (165.6; 285.6) agree closely with one another while inverting both classes. (2) `field_appraisal_brackets_2024_2026.csv` (47,440 preliminary bracketed loss appraisals across 6 fixed EUR brackets) joined via `claim_id` to `intake_worksheet_assignments.csv` and `worksheet_reference_schedule.csv` (`WS_1 = EUR 16k`, `WS_2 = EUR 42k`, `WS_3 = EUR 126k`); blind spot is that neither balanced 3-edition pooling nor any single edition is unbiased (empirical >85k share files Cryogenic Valves 234.4 vs 320.6 and Optical Encoders 100.8 vs 38.2; pooled interval LogNormal MLE files 183.8 and 85.0; middle-edition `WS_2` files 16.7 and 0.0; arm fixed effects and location-only debiasing without `1/(1 - gamma_g)` variance decompression collapse Cryogenic Valves to 18.4 and 133.8). (3) `daily_load_exceedances_2024_2026.csv` (7,672 class-days plus unit-level operational event spine `unit_disruption_events_2024_2026.csv`, ~145,000 rows) joined to `service_batch_log_2024_2026.csv` (345 scheduled servicing cycles with `clearance_ratio`) and `fy2028_servicing_timetable.csv`; blind spot is that compressed servicing saves immediate in-window hours (`alpha_in + beta_in * q`) while depositing dormant residual backlog that sits silent on normal days (`L <= 70`) and dumps >2.0h SLA spikes on surge days (`L > 70`), so historical empirical SLA excess (Centrifugal Pumps 97.2 vs 380.7; Compressor Trains 296.9 vs 40.8) and high-CV in-window ramp plus per-class non-service load splines (54.2; 326.8) invert both classes when FY2028 schedules reverse.

Referee: Chronological 2024-2025 -> 2026 three-part native archive verification suite (observes zero FY2028 targets): F1 held-out 2026 90-day next-inspection hazard contrast `P(visit <= 90d | S=1) - P(visit <= 90d | S=0)` RMSE in pp across all seven classes (golden 3.39 pp vs direct 15.03, rigorous Voronoi/CTMC 15.03, pooled-ratio one-fact 15.03, over-correction 12.60 pp); F2 held-out 2026 `WS_3` (EUR 126k) 6-bracket proportion RMSE in pp predicted from 2024-2025 `WS_1` and `WS_2` (golden 1.66 pp vs direct 25.91, rigorous pooled IC MLE 26.09, pooled-gamma 8.35, over-correction 9.33 pp); F3 held-out 2026 non-service surge-day (`L > 70`) disruption-hour RMSE in h/day (golden 0.308 h/day vs direct pooled load 5.812, rigorous per-class load spline 4.905, calendar-EMA one-fact 5.842, over-correction 7.208 h/day). Composite normalized error ratio (golden = 1.00): direct 12.96x, rigorous 12.02x, one-fact all 9.47x, over-correction all 10.91x.

Strongest standard route: On Hydraulic Actuators, Voronoi half-intervals bounded by panel edges (corroborated within 2% by LOCF and observed-window time-weighting) files 191.8 per 1,000 unit-days (dropping Hydraulic Actuators composite burden from 426.1 Cede to 308.8 Co-Insure and lifting Switchgear Breakers from 209.7 Retain to 304.4 Co-Insure; refuted by F1 15.03 vs 3.39 pp on `field_diagnostic_inspections_2024_2026.csv` and `installed_unit_register.csv`). On Cryogenic Valves, pooled interval-censored LogNormal MLE files 183.8 (empirical balanced share files 234.4, dropping Cryogenic Valves composite burden from 433.4 Cede to 289.8 or 359.1 Co-Insure and lifting Optical Encoders from 228.7 Retain to 277.9 Co-Insure; refuted by F2 26.09 vs 1.66 pp on `field_appraisal_brackets_2024_2026.csv` and `intake_worksheet_assignments.csv`). On Centrifugal Pumps, in-window linear servicing ramp plus per-class flexible load hinge-spline files 54.2 annual SLA-excess hours (dropping Centrifugal Pumps from 417.7 Cede to 221.8 Retain and lifting Compressor Trains from 211.9 Retain to 383.5 Cede; refuted by F3 4.905 vs 0.308 h/day on `daily_load_exceedances_2024_2026.csv` and `service_batch_log_2024_2026.csv`).

Said out loud: S1: "Irregular field diagnostic inspection arrivals follow opposite-signed state-dependent Poisson intensities across equipment classes, including zero-visit registered units" (4 dependent steps still left: reconcile active register including zero-visit units, build per-unit continuous-time interval arrays, jointly optimize exact 2x2 matrix-exponential MMPP likelihood `Q - diag(nu_0, nu_1)` per class, compute stationary occupancy `q_01 / (q_01 + q_10)`; pooling one shared arrival ratio across classes or applying inverse-visit-frequency weighting keeps 0% of Step 1 and drops Hydraulic Actuators). S2: "Bracketed field loss appraisals recorded on three independently rotated opening-reference worksheet editions pull reported log-severity toward the opening reference and compress within-edition dispersion by one minus the class anchoring pull" (4 dependent steps still left: join worksheet assignments and reference benchmarks, build 3x6 contingency tables per class, jointly estimate class-specific `(mu_g, sigma_g, gamma_g)` decompressing both location and `1/(1 - gamma_g)` log-SD, evaluate upper tail > EUR 85k; location-only debiasing without variance decompression keeps 0% of Step 2 and collapses Cryogenic Valves from 320.6 to 133.8). S3: "Compressed scheduled servicing cycles deposit an unobserved dormant residual backlog that sits silent on normal operating days and releases with depletion only during high-load surge days above the daily SLA tolerance" (4 dependent steps still left: join servicing batch ratios to daily load and disruption series, fit in-window linear disruption separately from joint dormant-backlog deposition and nonlinear surge-release parameters, burn in steady-state backlog under ratified FY2028 timetables across historical load years, integrate expected daily SLA-breach excess above 2.0 hours/day; calendar-time exponential decay without surge gating smears backlog below 2.0h/day, keeps 0% of Step 3, and collapses Centrifugal Pumps from 380.7 to 104.5).

Worth: S1 on Hydraulic Actuators worth 117.3 EUR k (5.2x honest family spread 22.4; Step 1 band 387.1 to 413.8); S2 on Cryogenic Valves worth 143.6 EUR k (3.4x honest family spread 42.5 including heavy-tailed Log-Logistic; Step 2 band 275.3 to 332.0); S3 on Centrifugal Pumps worth 195.9 EUR k (13.2x honest family spread 14.9; Step 3 band 368.9 to 395.0). All 1,728 Cartesian valid-family crosses yield 0 flips (worst margin 24.18 EUR k on Optical Encoders); all 5 consecutive seeds (61501 to 61505) hold exact golden tiers with 0/1,728 Cartesian flips (worst margin 16.51 to 25.95 EUR k).

Regimes: Second-stump opposite-direction regime structure across all seven Austrian equipment classes (every mechanism operates across all seven classes at non-zero intensity rather than only in deciding classes; Pressure Manifolds sits cleanly mid-band in 50% Quota-Share Co-Insurance at EUR 320.7k and guards over-correction on all three steps, while Hydraulic Actuators/Switchgear Breakers, Cryogenic Valves/Optical Encoders, and Centrifugal Pumps/Compressor Trains flip in opposite directions under S1, S2, and S3 respectively).

Sharp: S1: When=continuous-time degraded occupancy per 1,000 unit-days; Default=Voronoi half-intervals, LOCF, observed-window weighting, or non-informative CTMC; Refutation=F1 held-out 2026 90-day next-visit contrast RMSE (15.03 vs 3.39 pp); Route=per-class 2-state continuous-time MMPP MLE including unvisited active units; Margin=5.2x. S2: What=unanchored severe repair-claim exceedance > EUR 85k per 1,000 claims; Default=empirical balanced 3-edition share, pooled interval MLE, middle edition, arm-FE, or location-only debiasing; Refutation=F2 held-out 2026 Edition-3 6-bracket RMSE (26.09 vs 1.66 pp); Route=per-class joint 3-edition anchoring mean-and-SD decompression MLE; Margin=3.4x. S3: Against=FY2028 expected annual SLA-breach excess disruption hours above 2.0 h/day per fleet-block; Default=historical SLA excess or in-window ramp plus per-class non-service load spline; Refutation=F3 held-out 2026 surge-day RMSE (4.905 vs 0.308 h/day); Route=joint in-window ramp plus dormant cycle-backlog surge-release depletion model; Margin=13.2x.

Earns: Golden 100; Step 1 lost alone 60; Step 2 lost alone 60; Step 3 lost alone 60; any two hard steps lost 35 (<= 45); any single stump fixed alone on reflex 35; reflex route 10 (<= 35); rigorous standard route 10 (<= 45); calibrated 10, cutoff 18, generous 18, hedge 27 (all <= 45).

## Build brief

World: Danube Industrial Systems Mutual GmbH (Linz and Vienna, Austria; currency EUR; archives closed 31 December 2026; treaty underwriting period FY2028 running 1 July 2027 to 30 June 2028), covering seven plain-named Austrian industrial process-equipment classes: Hydraulic Actuators, Switchgear Breakers, Cryogenic Valves, Optical Encoders, Centrifugal Pumps, Compressor Trains, and Pressure Manifolds. ZERO hyphenated regional codes anywhere in files, prompt, or deliverables.

Frozen: `task6/generator/core.py` (SEED = 61501), exact parameters (`S1_PARAMS`, `S2_ARMS`, `S2_EDGES`, `S2_THRESH`, `S2_PARAMS`, `SLA_TOL = 2.0`, `S3_PHYS`, `S3_PARAMS`, `W1 = 0.55`, `W2 = 1.05`, `W3 = 0.60`, `LINES = [265.0, 365.0]`), all 12 valid statistical estimators per step (1,728 Cartesian crosses, 0 flips, worst margin 24.18 EUR k), and the exact golden FY2028 underwriting call (Cede: Cryogenic Valves 433.4, Hydraulic Actuators 426.1, Centrifugal Pumps 417.7; Co-Insure: Pressure Manifolds 320.7; Retain: Optical Encoders 228.7, Compressor Trains 211.9, Switchgear Breakers 209.7).

Files (strictly 0/6 house-template tells: NO hyphenated regional codes, NO `2027_*_standard.pdf`, NO crosswalk file/sheet, NO `DRAFT_2026` 2027 plan XLSX, NO `Step1/2/3` boilerplate golden tabs):
1. `danube_fy2028_underwriting_basis.pdf` (governing 2-page PDF built via `officepdf.py` from LibreOffice Writer: states archive freeze 31 December 2026, exact retention lines < EUR 265k Retain / EUR 265k to < EUR 365k 50% Quota-Share Co-Insurance / >= EUR 365k Full Reinsurance Cession, composite burden formula `L_g = 0.55*R1 + 1.05*R2 + 0.60*R3`, exact business estimands for R1/R2/R3, 2026 archive verification requirement, and the THREE factual operational provenance sentences pinning Holistic Audit v6 Part B without naming any bias or statistical method: (a) units in `installed_unit_register.csv` operate continuously throughout 2024 to 2026 while `field_diagnostic_inspections_2024_2026.csv` logs irregular event-driven and scheduled field visits recording instantaneous `NORMAL` or `DEGRADED` status, with unvisited active units remaining in scope; (b) `field_appraisal_brackets_2024_2026.csv` records preliminary bracketed field adjuster appraisals rather than finalized settlement invoices, and central intake assigns every incoming claim independently of claim attributes to one of three printed worksheet editions (`WS_1`, `WS_2`, `WS_3`) whose header reference benchmarks sit in `worksheet_reference_schedule.csv`, while the target metric is underlying claim-severity exceedance above EUR 85,000 independent of edition; (c) `service_batch_log_2024_2026.csv` logs scheduled periodic servicing runs with actual-to-nominal `clearance_ratio` alongside daily operating load and disruption hours in `daily_load_exceedances_2024_2026.csv`, and the FY2028 target metric is expected annual SLA-breach excess disruption hours above 2.0 hours/day across both scheduled servicing days and non-service days under the ratified FY2028 timetable and historical load distribution).
2. `trustees_treaty_briefing_note_dec2026.docx` (committee briefing note via `postprocess.py`: confirms Mutual Trustees treaty vote timing, 31 December 2026 data freeze, exclusion of superseded timetable revisions prior to final ratification date `2026-12-10`, and archive folder inventory; zero numbers or method hints).
3. `installed_unit_register.csv` (5,464 active registered units across the 7 equipment classes with commissioning date, Austrian plant province, and class name; includes all zero-visit active units).
4. `field_diagnostic_inspections_2024_2026.csv` (~48,900 raw rows -> ~48,500 deduplicated irregular diagnostic inspection visits with `visit_id`, `unit_id`, `equipment_class`, `visit_timestamp` including non-zero seconds, and `condition_status` in `NORMAL`/`DEGRADED`; Layer 1 mess: ~0.8% asynchronous EDI duplicate rows spaced 20-85 rows apart and trailing spaces on class strings).
5. `field_appraisal_brackets_2024_2026.csv` (~47,950 raw rows -> 47,440 deduplicated preliminary field claim appraisals across 6 fixed EUR brackets `<22k`, `22k-45k`, `45k-85k`, `85k-135k`, `135k-200k`, `>=200k`, with `claim_id`, `equipment_class`, `assessment_date`, and `appraisal_bracket_eur`; Layer 1 mess: ~1.1% asynchronous duplicate rows and UTF-8 BOM).
6. `intake_worksheet_assignments.csv` (47,440 rows keyed by `claim_id`, recording assigned `worksheet_code` in `WS_1`/`WS_2`/`WS_3` and mixed Austrian `DD.MM.YYYY` / ISO `YYYY-MM-DD` dispatch date).
7. `worksheet_reference_schedule.csv` (small operational lookup table listing `WS_1`, `WS_2`, `WS_3`, printed opening reference figure EUR 16k / 42k / 126k, and effective cycle).
8. `daily_load_exceedances_2024_2026.csv` (7,672 class-day records across 7 classes x 1,096 days with `obs_date`, `equipment_class`, `daily_load_index`, `is_service_day`, and `disruption_hours`, closing exactly to the unit-level event spine).
9. `unit_disruption_events_2024_2026.csv` (~145,000 raw rows -> large messy secondary spine logging sub-daily operational disruption tickets per fleet-block summing exactly to `daily_load_exceedances_2024_2026.csv`, with ~0.9% voided duplicate tickets marked `record_status = VOID_DUP`).
10. `service_batch_log_2024_2026.csv` (~350 scheduled servicing cycle logs with `batch_id`, `equipment_class`, `service_date`, `nominal_window_hrs`, `actual_window_hrs`, and `clearance_ratio = actual / nominal`).
11. `fy2028_servicing_timetable.csv` (ratified FY2028 servicing timetable with `revision_date = 2026-12-10` active rows plus superseded preliminary `2026-09-18` revision rows excluded under the Trustees' briefing note; ZERO `DRAFT_2026` XLSX pattern).
12. `austrian_industrial_wage_index_2024_2026.csv` (unlabelled distractor: quarterly Austrian metalworking and plant-maintenance wage index, unused in the underwriting basis).
13. `vienna_office_energy_and_lease_ledger.xlsx` (unlabelled distractor workbook: administrative branch lease and electricity billing, unused in the underwriting basis).
14. `spare_parts_customs_tariff_schedule.csv` (unlabelled distractor: EU CN-code spare-parts customs duty rates, unused in the underwriting basis).

Never filed: Never use words such as "MMPP", "Markov-modulated", "state-dependent intensity", "informative observation", "Voronoi", "LOCF", "anchoring", "variance compression", "decompression", "Herriges-Shogren", "dormant backlog", "carryover stock", "surge release", "calendar EMA", "true_rate", or any data dictionary/README explaining the mechanisms. Never include em dashes or en dashes (`\u2014`, `\u2013`). Never warn in `prompt.txt` or any governing document that simple averages or splines fail.

Goldens: `danube_fy2028_reliability_model.xlsx` (formula-linked multi-sheet workbook with domain-native tabs: `Underwriting Call` opening with embedded summary chart, `Inspection Occupancy`, `Appraisal Severity`, `Cycle Load Carryover`, `2026 Archive Backtest`, `Model Sensitivity`, and `Archive Reconciliation`) and `danube_fy2028_committee_briefing.pptx` (4-slide executive briefing deck for the Mutual Trustees opening with the FY2028 three-tier retention/cession call and embedded matplotlib chart).

Free: Authentic Austrian industrial process-equipment nomenclature (Linz, Graz, Vienna, Steyr, Bregenz plant provinces), realistic non-deciding texture (non-zero seconds on timestamps, Austrian `DD.MM.YYYY` dates in one auxiliary CSV, asynchronous duplicates, realistic seasonal load harmonics, benign distractor tables), and personas strictly from `guard.py names --geo "Austria" --seed 61501` (`Markus Eberl`, `Anja Pock`, `Marvin Stock`, `Veronika Amon`, `Paulina Oberndorfer`, `Max Jungwirth`, `Patrik Walder`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Continuous-time degraded-state occupancy rate (per 1,000 unit-days) by equipment class | hard | S1 | Hydraulic Actuators 405.0 (band 387.1 to 413.8), Switchgear Breakers 102.0 (101.0 to 104.8), Pressure Manifolds 202.4 (187.8 to 227.8) per 1,000 unit-days (all 7 classes reported) | 25.0 |
| Independent step 2: Unanchored severe repair-claim tail exceedance rate (> EUR 85k per 1,000 claims) by equipment class | hard | S2 | Cryogenic Valves 320.6 (band 275.3 to 332.0), Optical Encoders 38.2 (28.5 to 43.8), Pressure Manifolds 140.5 (124.5 to 147.5) per 1,000 claims (all 7 classes reported) | 25.0 |
| Independent step 3: FY2028 expected annual SLA-breach excess disruption hours (> 2.0 h/day per fleet-block) by equipment class | hard | S3 | Centrifugal Pumps 380.7 (band 368.9 to 395.0), Compressor Trains 40.8 (40.5 to 40.8, 3% floor 39.5 to 42.0), Pressure Manifolds 103.0 (99.5 to 106.1) excess hours/year (all 7 classes reported) | 25.0 |

Pair test: Every step executes on strictly disjoint input files (`installed_unit_register` + `field_diagnostic_inspections` for Step 1; `field_appraisal_brackets` + `intake_worksheet_assignments` + `worksheet_reference_schedule` for Step 2; `daily_load_exceedances` + `unit_disruption_events` + `service_batch_log` + `fy2028_servicing_timetable` for Step 3) and zero graded figures move when another step's stump is lost. Dropping Step 1 alone flips Hydraulic Actuators (426.1 -> 308.8 Co-Insure) and Switchgear Breakers (209.7 -> 304.4 Co-Insure) for 60/100; dropping Step 2 alone flips Cryogenic Valves (433.4 -> 289.8 Co-Insure) and Optical Encoders (228.7 -> 277.9 Co-Insure) for 60/100; dropping Step 3 alone flips Centrifugal Pumps (417.7 -> 221.8 Retain) and Compressor Trains (211.9 -> 383.5 Cede) for 60/100; dropping any two earns 35/100 and a wrong call; dropping all three flips six of seven classes (0 Cede, 4 Co-Insure, 3 Retain) for 10/100.

Combine: Each equipment class's unrounded FY2028 expected composite reliability loss burden per 1,000 unit-years (EUR thousand) is `L_g = 0.55*R1_g + 1.05*R2_g + 0.60*R3_g` under the Danube FY2028 Underwriting Basis, assigned against EUR 265.0k and EUR 365.0k retention lines: Full Reinsurance Cession (`>= 365.0`) for Cryogenic Valves (433.4), Hydraulic Actuators (426.1), and Centrifugal Pumps (417.7); 50% Quota-Share Co-Insurance (`265.0 to < 365.0`) for Pressure Manifolds (320.7); and Self-Insured Retention (`< 265.0`) for Optical Encoders (228.7), Compressor Trains (211.9), and Switchgear Breakers (209.7). Combine burdens depend on all three steps and are never graded independently; the 15-point Final Recommendation criterion grades only the seven-class retention/cession call.

Points shape: Final Recommendation 15.0 (call only), Independent step 1 25.0 (3 items at 8.33), Independent step 2 25.0 (3 items at 8.33), Independent step 3 25.0 (3 items at 8.33), Instruction following and archive hygiene 10.0; total 100.0; largest single item 8.33 (< 20); one hard step lost earns 60, any two hard steps lost earn 35, reflex route earns 10.

## Alternative paths

Valid routes:
1. Step 1 free-initial-state `p0` MMPP MLE or weakly L2-penalized (`lambda = 0.05 to 0.15`) continuous-time MMPP MLE (Hydraulic Actuators 396.2 to 406.5, Switchgear Breakers 101.6 to 103.5, Pressure Manifolds 198.4 to 206.8; identical seven-class underwriting call).
2. Step 1 discrete-time 1-day, 3-day, or 7-day grid Markov-modulated Poisson approximation, 90-day burn-in landmark MMPP, or top-2%-visit-trimmed MMPP (Hydraulic Actuators 391.5 to 409.3, Switchgear Breakers 101.6 to 104.1, Pressure Manifolds 194.5 to 221.1; identical call).
3. Step 2 Student-t(12), Student-t(20), or heavy-tailed Log-Logistic joint 3-edition anchoring decompression MLE (Cryogenic Valves 284.8 to 309.7, Optical Encoders 31.0 to 39.4, Pressure Manifolds 128.3 to 136.8; identical call).
4. Step 2 Minimum-chi-square, Huberized bin-count MLE, weighted/unweighted two-step per-edition interval fit with linear inversion, outer-editions-only (`WS_1` and `WS_3`), 5-bracket collapse, or probit-CDF WLS (Cryogenic Valves 315.5 to 322.6, Optical Encoders 36.2 to 41.3, Pressure Manifolds 138.2 to 143.6; identical call).
5. Step 3 Michaelis-Menten saturating surge-release or capped-linear surge-release dormant-backlog models under OLS, Huber, or Charbonnier robust loss (Centrifugal Pumps 373.3 to 390.7, Compressor Trains 40.5 to 40.8, Pressure Manifolds 100.6 to 105.0; identical call).
6. Step 3 free initial-backlog `B_0`, zero-`B_0` with 60-day burn-in exclusion, class-specific baseline intercepts, or nonparametric empirical residual-smearing SLA excess (Centrifugal Pumps 380.1 to 381.0, Compressor Trains 40.5 to 40.8, Pressure Manifolds 101.8 to 104.2; identical call).

Wrong approaches:
1. Textbook Voronoi half-intervals / LOCF / observed-window / non-informative CTMC on Step 1, pooled interval LogNormal MLE or empirical balanced shares on Step 2, and in-window linear ramp plus per-class non-service load spline on Step 3 (reflex and rigorous routes): assigns zero classes to Full Cession and misclassifies six of seven equipment classes (10/100), ruled out by the 2026 chronological backtest suite F1-F3 (composite error ratio 12.02x to 12.96x worse than golden).
2. One-fact partial repairs (pooled national arrival-rate ratio or inverse-multiplicity weighting on Step 1, location-only anchoring debiasing without `1/(1 - gamma_g)` variance decompression on Step 2, or calendar-time exponential decay without surge-gated release on Step 3): every single one misses the underwriting call, keeps 0% of its own step, and fails F1-F3 by 9.47x.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Reconciled 2024-2026 Danube archives (5,464 active units, ~48,500 deduplicated inspections, 47,440 appraisals, 7,672 class-days reconciled to unit spine, ratified 2026-12-10 FY2028 timetable, 3 distractors excluded) | assembly-reconciliation | Danube FY2028 Underwriting Basis and Trustees briefing note | exact counts | narrow look: retaining asynchronous duplicates, VOID_DUP rows, or superseded 2026-09-18 timetable | - | IF / Supporting |
| R2 | Continuous-time degraded-state occupancy rate per 1,000 unit-days (Hydraulic Actuators 405.0, Switchgear Breakers 102.0, Pressure Manifolds 202.4) | uncertainty | Underwriting Basis Sec 2.1 and register + inspections | 12-variant family span (>= 3% floor) | self-confirming check: Voronoi half-intervals, LOCF, observed-window weighting, or non-informative CTMC ignoring state-dependent arrival rates | R1 | Step 1 result |
| R3 | Unanchored severe repair-claim exceedance above EUR 85k per 1,000 claims (Cryogenic Valves 320.6, Optical Encoders 38.2, Pressure Manifolds 140.5) | missingness-measurement | Underwriting Basis Sec 2.2 and brackets + worksheet assignments | 12-variant family span (>= 3% floor) | dismissed own evidence: empirical balanced pooling, pooled interval MLE, middle edition, or location-only debiasing omitting (1 - gamma_g) SD decompression | R1 | Step 2 result |
| R4 | FY2028 expected annual SLA-breach excess disruption hours above 2.0 h/day per fleet-block (Centrifugal Pumps 380.7, Compressor Trains 40.8, Pressure Manifolds 103.0) | modeling | Underwriting Basis Sec 2.3 and load + batch log + FY2028 timetable | 12-variant family span (>= 3% floor) | method shortcut: CV-winning in-window ramp plus per-class non-service load spline or calendar-time EMA omitting surge-gated dormant backlog release | R1 | Step 3 result |
| R5 | Chronological 2024-2025 -> 2026 archive backtest suite F1 (3.39 pp), F2 (1.66 pp), F3 (0.308 h/day) | validation | Underwriting Basis Sec 3.1 held-out 2026 slices | <= 2x golden composite ratio | dismissed own evidence: checks only passive full-sample CV or Voronoi-vs-LOCF agreement rather than held-out 2026 next-visit contrasts, Edition-3 proportions, and surge-day errors | R2, R3, R4 | Supporting check |
| R6 | FY2028 retention vs cession underwriting call (Cede: Cryogenic Valves, Hydraulic Actuators, Centrifugal Pumps; Co-Insure: Pressure Manifolds; Retain: Optical Encoders, Compressor Trains, Switchgear Breakers) | synthesis | Underwriting Basis Sec 1.3 and Sec 2.4 | exact 7-class tier assignment | unfinished chain: assigns 0 Cede, 4 Co-Insure, 3 Retain (6 of 7 classes misclassified) | R2, R3, R4 | Final Recommendation |

Carry-forward: S1_Hydraulic_Actuators, S1_Switchgear_Breakers, and S1_Pressure_Manifolds belong exclusively to Independent step 1 and move only with S1; S2_Cryogenic_Valves, S2_Optical_Encoders, and S2_Pressure_Manifolds belong exclusively to Independent step 2 and move only with S2; S3_Centrifugal_Pumps, S3_Compressor_Trains, and S3_Pressure_Manifolds belong exclusively to Independent step 3 and move only with S3. Zero graded items cross steps.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive reconciliation | Missed | Right | Right |
| R2 Step 1 degraded-state occupancy | Missed | Missed | Right |
| R3 Step 2 severe-claim tail exceedance | Missed | Missed | Right |
| R4 Step 3 FY2028 SLA-excess disruption | Missed | Missed | Right |
| R5 2026 chronological backtest suite | Missed | Missed | Right |
| R6 FY2028 three-tier underwriting call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Explaining continuous-time state-dependent MMPP arrivals (or 3-edition starting-point anchoring mean-and-SD decompression, or dormant servicing-cycle surge-release backlog) in one sentence rescues at most 1 of 6 results (0/3 graded figures under the coded one-fact partial repair, or at most 25 pts if solved completely from scratch) and leaves the seven-class underwriting call wrong.
Pair estimate: 10.0 on the v6 rubric (reflex 10.0, rigorous 10.0, calibrated 10.0, cutoff 18.0, generous 18.0, hedge 27.0; all strictly <= 35 and far below the 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Duplicate record handling across diagnostic visits, appraisals, and unit disruption events | Keep duplicates vs deduplicate on primary ID and exclude `VOID_DUP` | Deduplicate once on primary key (`visit_id`, `claim_id`) and exclude `record_status = VOID_DUP` | Danube FY2028 Underwriting Basis Sec 1.2 |
| SF2 | Superseded FY2028 servicing timetable revisions | Include `2026-09-18` draft vs ratified `2026-12-10` timetable | Use ratified `2026-12-10` revision rows exclusively | Trustees briefing note Dec 2026 and Underwriting Basis Sec 1.2 |
| SF3 | Unlabelled distractor files (Austrian wage index, office lease/energy ledger, customs tariff schedule) | Include in loss burden vs exclude | Exclude; Underwriting Basis Sec 2.4 defines burden strictly from R1, R2, and R3 | Danube FY2028 Underwriting Basis Sec 2.4 |
| SF4 | Unvisited active equipment units in `installed_unit_register.csv` | Drop zero-visit units vs include all active registered units | Include all 5,464 active registered units over 2024 to 2026 | Underwriting Basis Sec 2.1 and F1 90-day contrast (3.39 vs 15.03 pp) |
| SF5 | Step 1 continuous-time vs discrete-grid MMPP specification | Continuous-time stationary vs free `p0` vs L2-penalized vs 1d/3d/7d grid vs 90d burn-in | Continuous-time stationary 2-state MMPP primary; all 12 valid variants produce the identical call | same call (0/1,728 Cartesian flips) |
| SF6 | Step 2 target severity distribution basis | Observed bracketed appraisals vs underlying unanchored claim severity independent of worksheet edition | Underlying unanchored claim-severity exceedance P(X > EUR 85k) per 1,000 claims | Underwriting Basis Sec 2.2 (factual rotation provenance) and F2 (1.66 vs 26.09 pp) |
| SF7 | Step 2 parametric severity family | LogNormal vs Student-t(12/20) vs Log-Logistic vs Min-Chi2 vs Huber vs two-step WLS vs probit-WLS | LogNormal joint 3-edition MLE primary; all 12 valid anchoring families produce the identical call | same call (0/1,728 Cartesian flips) |
| SF8 | Step 3 FY2028 SLA-excess disruption scope | Non-service days only vs scheduled servicing days plus non-service operating days | Full 365-day annual expected SLA excess above 2.0 h/day covering both servicing and non-service days | Underwriting Basis Sec 2.3 and F3 surge-day check (0.308 vs 4.905 h/day) |
| SF9 | Step 3 surge-release functional form and loss metric | Exponential vs Michaelis-Menten vs capped-linear release; OLS vs Huber vs Charbonnier; analytical vs empirical residual smearing | Exponential release OLS primary; all 12 valid surge-release variants produce the identical call | same call (0/1,728 Cartesian flips) |
| SF10 | Underwriting retention line classification basis | Rounded display totals vs unrounded composite burden `L_g` | Unrounded `L_g = 0.55*R1 + 1.05*R2 + 0.60*R3` against EUR 265.0k and EUR 365.0k lines | Danube FY2028 Underwriting Basis Sec 1.3 and Sec 2.4 |
| SF11 | Out-of-sample model validation rule | Passive full-sample CV or Voronoi-vs-LOCF stability vs held-out 2026 chronological backtest | Held-out 2026 archive verification accuracy across F1, F2, and F3 | Danube FY2028 Underwriting Basis Sec 3.1 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Historical observation horizon | 2024-01-01 to 2026-12-31 (1,096 days; 2024-2025 train 731 days) | `danube_fy2028_underwriting_basis.pdf` Sec 1.2 and `prompt.txt` |
| Severe repair-claim threshold | EUR 85.0 thousand | `danube_fy2028_underwriting_basis.pdf` Sec 2.2, `field_appraisal_brackets_2024_2026.csv`, and `prompt.txt` |
| Appraisal worksheet opening reference benchmarks | WS_1 EUR 16k, WS_2 EUR 42k, WS_3 EUR 126k | `worksheet_reference_schedule.csv` |
| Daily operational disruption SLA tolerance | 2.0 hours/day | `danube_fy2028_underwriting_basis.pdf` Sec 2.3 |
| Ratified FY2028 servicing timetable | `revision_date = 2026-12-10` (batch counts 15 to 20/yr; `clearance_ratio` 0.38 to 0.96) | `fy2028_servicing_timetable.csv` and `trustees_treaty_briefing_note_dec2026.docx` |
| Composite reliability burden weights (W1, W2, W3) | 0.55, 1.05, 0.60 EUR k per point per 1,000 unit-years | `danube_fy2028_underwriting_basis.pdf` Sec 2.4 |
| Underwriting retention and cession lines | Retain < EUR 265.0k; Co-Insure EUR 265.0k to < EUR 365.0k; Cede >= EUR 365.0k | `danube_fy2028_underwriting_basis.pdf` Sec 1.3 |
| Step 1 MMPP occupancy family spread | 12 valid variants (Hydraulic Actuators 387.1 to 413.8, Switchgear Breakers 101.0 to 104.8, Pressure Manifolds 187.8 to 227.8) | measured spread in `generator/core.py` and `generator/figures.json` |
| Step 2 anchoring decompression family spread | 12 valid variants (Cryogenic Valves 275.3 to 332.0, Optical Encoders 28.5 to 43.8, Pressure Manifolds 124.5 to 147.5) | measured spread in `generator/core.py` and `generator/figures.json` |
| Step 3 dormant cycle surge-release family spread | 12 valid variants (Centrifugal Pumps 368.9 to 395.0, Compressor Trains 40.5 to 40.8 [3% floor 39.5 to 42.0], Pressure Manifolds 99.5 to 106.1) | measured spread in `generator/core.py` and `generator/figures.json` |

Variant battery: 1,728 variants across the 12 x 12 x 12 Cartesian cross (12 Step 1 MMPP variants x 12 Step 2 anchoring decompression families x 12 Step 3 dormant cycle surge-release variants); every variant files the identical seven-class retention/cession call (0 flips, worst margin 24.18 EUR k on Optical Encoders; 5 of 5 seeds 61501 to 61505 yield 0/1,728 flips).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Candidate A (Arch 15): 2-state MMPP state-dependent inspection occupancy (`S1`) + 3-edition randomized anchoring mean-and-SD decompression (`S2`) + dormant cycle-backlog surge-release SLA excess (`S3`) | Voronoi/LOCF/CTMC state-independent visit arrivals (`L133`); empirical balanced pooling / location-only debiasing without `(1-gamma)` decompression (`L136`, `N40`); CV-winning in-window ramp + per-class load splines treating carryover as fixed class heterogeneity (`L132`) | `installed_unit_register.csv` + 2026 90-day next-visit contrasts (`F1`: 3.39 vs 15.03 pp); `worksheet_reference_schedule.csv` + 2026 `WS_3` proportions (`F2`: 1.66 vs 26.09 pp); `service_batch_log_2024_2026.csv` + 2026 surge-day errors (`F3`: 0.308 vs 4.905 h/day) | None (0/23; 0 closed strategies, 0/6 house-template tells, 35/35 corelib PASS) | Yes |
| Candidate B: 2-state MMPP (`L133`) + 3-edition anchoring (`L136`) + opposite-polarity second-grain balance cancellation (`L130`) | Same S1/S2 + unsigned load GLM ignoring opposite-polarity balance ledger (`L130`) | Second-grain balance ledger | Shares 2 of 3 lessons simultaneously with live `READY` sibling `task33` | No |
| Candidate C: Sighted-vs-masked replicate check pairs (`anchored_second_reading`) + bipartite rater-lab proficiency graph (`local_standards_linked_by_shared_raters`) + contract-maturity turnover (`turnover_not_stock_driver`) | Pooled replicate EIV, unadjusted lab means, static rate per active stock | Console display mode flag, rater check log, contract maturity dates | Fails Item 23 (90-min JAX/SciPy solver cracks all three on sight via `groupby(mode)`, `ols(C ~ lab + rater)`, and `Poisson(y ~ stock + churn)`) | No |

## Template check

Chain signature: `assembly-reconciliation -> uncertainty -> missingness-measurement -> modeling -> validation -> synthesis`.
Question form: `what`, second-sentence opener `under`, deliverable set `pptx+xlsx`.
Nearest build: `task6 (v14)` sits at text similarity 0.10 (zero BLOCKs); `skeleton.py check` exits 0 with `severity none` against every live build, dead lineage entry, approved build, and client example (`max 1 of 3` shared lessons with any build in the corpus, 0 closed strategies, 0 approved/submitted/RUNS collisions, and 0/6 house-template tells).

## Tried and rejected

- Architecture 5 (Oro Rosso, Nov 2026): both runs assembled homes from the settlement file's shared card reference and landed the call; spent.
- Architecture 6-7 (tracing SLIs, Nov-Dec 2026): held back at review on untraced-hours estimation fork (2-6 vs 7-30 load bands); superseded by 2026-12-07 Batch 5 multi-step bar.
- Architecture 8 (Brynmor heating engineers, Dec 9 2026): single-response platform run landed exact 15-engineer call (~83-92/100; R121-R123 logged); retired.
- Architecture 9 (Setouchi Precision Photonics, Dec 10 2026): platform Response 1 stumped on Step 2 sequential-MAR CSP-1 (L122) and missed call, but cracked Step 1 calibration EM (R128) and Step 3 hourly load-temperature logit (R129) for 0.60 (>= 0.50); retired.
- Architecture 10 (Consorcio Acuicola Austral, Dec 10 2026): withdrawn pre-submission due to biological/aquaculture domain framing.
- Architecture 11 (Veltro AeroPropulsion, Dec 10 2026): platform Response 1 (1h 26m, 255 resources) landed exact EUR 19.2M call and cracked all 3 mechanisms (R137 3-class Gaussian EM, R138 W=50 lag-kernel HT IPW, R139 censored Weibull + AJ); retired.
- Architecture 12 (Helvetia Glasfaser, Dec 11 2026): platform Response 1 (32m, 146 resources) landed exact 3-ring call and 21/21 figures via R146 (2SLS IV), R147 (profiled EMA), and R148 (split-half/district EIV); retired.
- Architecture 13 (Boreal Intermodal Freight, Dec 11 2026): prompt sentence 2 telegraphed regime shifts, Step 1 left a clean <1.0h observable Day-0 sub-cohort bypass (R149), and Steps 2-3 had high-R^2 joined tabular surfaces cracked by class-blocked quadratic Ridge CV (R150) and wide 3x3 cross-price OLS (R151); retired.
- Architecture 14 (Tasman Precision Instruments Ltd., New Zealand, Dec 11-12 2026): platform Response 1 (394 resources) missed the call via Step 1 starting-point anchoring (L136), but cracked Step 3 cleanly (7/7 via per-network Logistic/Probit MNAR MLE, R159) and Step 2 core unprompted (date+rig FE + cycle-marginal Gaussian drift covariance MLE, R158); in-house Holistic Audit v6 failed (score 1, determinism `not_pinned` on missing Step 1 form-randomization provenance, 0.90 provisional / 0.50 counterfactual); post-pull guard also flagged OS-07 closed strategy on Step 3 and 5/6 house-template tells; retired and re-rooted to Architecture 15 with 0 closed strategies, 0/6 house-template tells, explicit factual operational provenance pins across all three steps, and three proven open statistical distribution mechanisms (`L133` MMPP occupancy, `L136`/`N40` 3-edition anchoring decompression, and `L132` dormant servicing-cycle surge-release SLA excess).
