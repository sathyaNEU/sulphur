# ag_task7: Pacific Cascade Health Authority 2027 Risk-Adjusted Acute Inpatient Cost Benchmarking

## Draw

Subdomain: Provider Quality & Risk Adjustment
Analysis type: Comparative Explanation
Answer shape: Ranked causes or bridge (Shape 03)
Weight: Attribution: decomposing true 2027 risk-adjusted acute inpatient cost per episode (literal CAD/episode from double-entry hospital cost accounting) across seven British Columbia hospitals by unwinding six interlinked clinical, diagnostic-hub, transfer-chain, regional GL, travelling-auditor, and capacity datasets without any artificial scoring multipliers; differs from recent builds (ag_task1 validation, ag_task2 assembly, ag_task3 hard-to-measure, ag_task4 allocation, ag_task5 investigation, ag_task6 modeling).
Data-native sentence: Regional diagnostic hubs bill flat CAD 305 chargebacks that leave weekly GL cost variances driven by hospital modality mix across PET_CT, MRI_3T, MOLECULAR_PATH, and ROUTINE_LAB, acute-to-step-down transfers incur nonlinear bed-block ALC days above 91% receiving-site occupancy when evaluated at budgeted 2027 step-down consolidation loads, and travelling physician chart auditors carry opposing leniency fixed effects that mask Vernon Valley upcoding while inflating Victoria and Kelowna raw audit gaps unless solved jointly against the Provincial Reference Consensus Panel.
People: Nicole Rose, Elizabeth Keller, Dennis Wells, Douglas Jordan, Colton Price, Robert Benton

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Regional diagnostic hub GL conservation attribution across modality mix (`conservation_residual_attribution`) | L22, N03, N13: nominal flat internal chargebacks (`CAD 305/test`) or flat per-order hub GL allocation (network-wide or hub-level) prices every hospital's diagnostic hub consumption fairly | `regional_diagnostic_hub_gl_2026.csv` (156 weekly hub GL statements with total units & actual GL cost, zero modality columns) closed 1:1 against `shared_diagnostic_orders_2026.csv` joined via `inpatient_episode_abstracts_2026.csv` & crosswalk | none | kept |
| S2 Referral-network transfer chains & nonlinear step-down ALC occupancy bed-block (`position_on_network_effect`) | L46, N18, N03: ignoring inter-hospital transfers (`C2=0`), projecting 2026 empirical hospital mean ALC days into 2027, fitting a linear occupancy slope, or plugging each hospital's own acute occupancy prices 2027 ALC congestion accurately | `interhospital_transfer_chains_2026.csv` joined to `pcha_2027_hospital_gl_and_capacity.xlsx` (`Stepdown_Daily_Occupancy_2026` + `Hospital_Budget_2027` where `PG-NORTH` receiving step-down rises from 2026 ~0.888 to 2027 `0.972`) | none | kept |
| S3 Connected bipartite travelling-auditor EHR coding-bias fixed effects (`local_standards_linked_by_shared_raters`) | L09, N32, L44: trusting raw coded CMI (`C3=0`), using raw unadjusted hospital audit mean gaps, or subtracting global auditor means without solving bipartite hospital-auditor fixed effects identifies true hospital EHR upcoding | `travelling_auditor_chart_reviews_2026.tsv` (1,940 audits across 12 travelling auditors + `PROV-REF-PANEL` on `VICT-GEN` & `KELO-MED`) joined by `episode_id` to `inpatient_episode_abstracts_2026.csv` | none | kept |
| S4 Emergency department weekend triage acuity drift | N01: weekend admissions inflate acute episode costs uniformly across hospitals | `inpatient_episode_abstracts_2026.csv` | 9, 13, 15 (no open hospital) | dropped |

## Deep reasoning

Task type: provider-quality-risk-adjustment (Comparative Explanation)
Domain test: Every decisive quantity is hospital health-economics cost accounting and clinical risk adjustment measured in literal `CAD` per acute episode using Pacific Cascade Health Authority's published 2027 BC step-down bed-day rate (`CAD 640/day`) and inter-facility ambulance rate (`CAD 820/transfer`): exact 1:1 weekly hub GL conservation across four diagnostic modalities (`MRI_3T`, `PET_CT`, `MOLECULAR_PATH`, `ROUTINE_LAB`), referral-graph acute-to-step-down nonlinear ALC bed-block modeling projected onto 2027 budgeted step-down facility occupancy, and connected bipartite hospital-by-travelling-auditor fixed-effects risk adjustment anchored to the Provincial Reference Consensus Panel.
Swap: Replacing British Columbia hospitals, acute CMI episodes, diagnostic imaging/pathology modalities, ALC step-down occupancy bed-block curves, and physician chart-auditor panels with retail stores or software accounts breaks every hospital accounting and clinical risk-adjustment equation in the pack.
Where the weight sits: Unwinding six interlinked production datasets (`D1..D6`: 26,000 inpatient discharge abstracts, ~52,000 shared diagnostic order requisitions reconciling 1:1 into 156 weekly regional diagnostic hub GL statements, ~3,900 inter-hospital transfer chains linked to 365 daily step-down facility occupancy logs and 2027 budgeted capacities, 1,940 travelling-auditor chart reviews linked by `episode_id`, and the approved 2027 hospital GL & capacity workbook) through exact double-entry CAD episode cost conservation (`TrueCost = Base + C1 + C2 + C3`), validated on three native-unit 2026 diagnostics (F1 top-30% PET_CT hub-week GL RMSE in CAD k, F2 high-occupancy >= 0.95 ALC wait RMSE in days, F3 bipartite audit cell RMSE in CMI pts x 100), with zero invented scoring multipliers.
Layer 1: Legacy pre-2026 BC facility codes (`BC-VG1`..`BC-CB7`) in Q1 inpatient abstracts and diagnostic orders requiring crosswalk resolution, mixed Canadian `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings across all files (zero synthetic day-index helpers), superseded `DRAFT_REV1` budget rows in `pcha_2027_hospital_gl_and_capacity.xlsx` (`budget_status = APPROVED`), and `CAD_K` vs `CAD` unit drift in Q1 regional hub GL statements; none decides any hospital tier alone.
Not one thing: Even if a run solves exact 1:1 regional hub GL modality conservation (S1, worth CAD 2,140/ep on `KAML-RIV`), it still misclassifies `PG-NORTH` (S2) and `VERN-VAL` (S3), misses `C2` and `C3`, and scores 27/100 under v4-ECF.
One-fact test: Telling a run that `KAML-RIV` consumes heavy PET_CT and molecular pathology (S1) rescues only R2 / `C1_kamloops_hub_diag_cost` (1 of 8 results) and still leaves 4 analytical steps (linking D2 requisitions to D1 episodes and crosswalk hubs, aggregating exact weekly modality counts across 156 hub-weeks, inverting D4 weekly GL statements for the 4 modality unit costs, and pricing each hospital's modality mix per episode); every coded one-fact shortcut (`ofs_hub_flat`, `ofs_own_occ`, `ofs_naive_demean`) fails both the tier classification and its own component band.
Not semantics: Every figure is literal `CAD` per acute episode from exact double-entry hospital cost accounting (`BaseDirectCost + C1 + C2 + C3`, where D1 direct inpatient costs exclude shared regional diagnostic hubs, inter-facility transfers/step-down ALC, and EHR coding-intensity restatement). Zero synthetic weights exist anywhere.
Not rule application: Benchmarking Circular PCHA-2027-04 states only the double-entry CAD episode cost definition, approved 2027 BC step-down bed-day and transport rates, and the trustees' `CAD 9,800` / `CAD 11,500` tier thresholds while prescribing zero GL inversion method, ALC curve functional form, or auditor fixed-effects estimator.
Estimand: True 2027 risk-adjusted acute inpatient cost per episode (`CAD/episode`) for each of the seven Pacific Cascade hospitals defined by double-entry episode accounting (`TrueCost_h = BaseDirectCost_h + C1_h + C2_h + C3_h`), classified against `[9,800, 11,500]` CAD/episode.
No decoy: No shipped document recommends a wrong hospital, endorses a flawed method, or plants an error; every clinical abstract, diagnostic requisition, transfer chain, hub GL, chart audit, and capacity table reflects one physically consistent BC regional health authority.
No replay: No 2027 hospital total episode cost copies a 2026 summary; every 2027 figure evaluates recovered modality unit costs, 2027 budgeted step-down facility occupancy (including Northern Health's 2027 transitional ward consolidation raising `PG-NORTH`'s receiving step-down occupancy to `0.972`), and reference-anchored EHR coding-bias adjustments.
Pinned: Across 24 blind cross-specification variants spanning S1 (OLS, WLS, Huber, soft_l1, 3% trim, free-intercept GL), S2 (power linear/Huber/soft_l1/fixed-thresh/2% trim, quadratic hinge, cubic hinge, shifted exponential), S3 (bipartite OLS, Huber, soft_l1, 2%/5% trim, Ridge L2=0.05), and joint combinations, every variant files the exact same 7-hospital tier call with zero straddling bands while every rival fails native-unit 2026 falsification F1-F3 by 44.06x to 101.81x.
Run forecast: Runs are expected to lose R2 via method shortcut (nominal CAD 305 chargebacks or flat network/hub per-order GL allocation dropping `KAML-RIV` below CAD 11,500 and pushing `VICT-GEN`/`KELO-MED` above 11,500), R3 via dismissed own evidence / method shortcut (ignoring transfers, projecting 2026 empirical mean ALC days, linear occupancy OLS, or own-acute occupancy dropping `PG-NORTH` below CAD 11,500), R4 via method shortcut (ignoring EHR audits, using raw hospital audit means, or global auditor demeaning that pushes `VICT-GEN`/`KELO-MED` above 11,500 and masks `VERN-VAL` below 11,500), and R5-R8 via unfinished chain into all 7 hospitals and system totals.
Strategy label: WORKS IN FORM (six-table BC hospital cost-accounting and clinical risk-adjustment bridge validated on top-PET_CT hub-week GL CAD k, high-occupancy ALC wait days, and bipartite hospital-auditor cell gaps)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`what`, `against`, `who`) opening three distinct BC hospitals (`KAML-RIV`, `PG-NORTH`, `VERN-VAL`), with 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops.
Lesson: A model learns to close unallocated shared-facility GL cost pools by time-varying modality mix conservation, project nonlinear network-congestion costs along a hospital referral graph under forward capacity shifts, and disentangle hospital coding intensity from travelling-auditor severity via bipartite fixed effects anchored on a sparse reference panel; all three skeleton lessons (`conservation_residual_attribution`, `position_on_network_effect`, `local_standards_linked_by_shared_raters`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 PCHA six-table clinical/cost mesh: 26,000 inpatient discharge abstracts (`D1`), ~52,000 shared diagnostic requisitions (`D2`, reconciling 1:1 to `D4`), ~3,900 inter-hospital transfers (`D3`), 156 weekly regional hub GL statements (`D4`), 1,940 travelling-auditor chart reviews (`D5`), and approved 2027 hospital GL & step-down occupancy workbook (`D6`) | assembly-reconciliation | Approved 2027 hospital workbook & facility crosswalk | exact control totals | method shortcut: leaves Q1 `BC-` codes, mixed dates, Q1 `CAD_K` GL rows, or `DRAFT_REV1` budget rows unfiltered | - | Step-by-Step |
| R2 | Kamloops Riverside (`KAML-RIV`) True Shared Diagnostic Hub Cost per Episode (`C1 = CAD 2,996`) via 1:1 weekly hub GL modality conservation (`MRI_3T 689`, `PET_CT 1,539`, `MOLECULAR_PATH 520`, `ROUTINE_LAB 26`) | decomposition-attribution | Exact 1:1 D2->D4 weekly GL conservation + 24-variant battery | 2,994 to 3,002 CAD | method shortcut (L22, N03, N13): flat CAD 305 chargebacks or flat per-order hub GL allocation, dropping KAML-RIV below CAD 11,500 | R1 | Component 1 |
| R3 | Prince George Northern (`PG-NORTH`) Attributed Transfer & Step-Down ALC Congestion Cost per Episode (`C2 = CAD 2,830`) via nonlinear >91.2% receiving-site occupancy bed-block curve evaluated at 2027 budgeted `0.972` occupancy | decomposition-attribution | Approved CAD 640/day & CAD 820/transfer rates + 24-variant battery | 2,600 to 2,912 CAD | dismissed own evidence (L46, N18, N03): zero transfer cost, 2026 empirical hospital mean ALC days, linear occupancy OLS, or own acute occupancy, dropping PG-NORTH below CAD 11,500 | R1 | Component 2 |
| R4 | Vernon Valley (`VERN-VAL`) Bipartite Auditor-Adjusted EHR Coding-Bias Cost Impact per Episode (`C3 = CAD 2,233`) via connected hospital-by-auditor fixed effects anchored to `PROV-REF-PANEL = 0` | decomposition-attribution | Connected bipartite D5 audit graph + 24-variant battery | 2,193 to 2,241 CAD | method shortcut (L09, N32, L44): zero audit adjustment, raw hospital audit means, or naive global auditor demeaning, masking VERN-VAL below CAD 11,500 and falsely flagging VICT-GEN & KELO-MED | R1 | Component 3 |
| R5 | Native-Unit 2026 Falsification Diagnostics (F1 top-30% PET_CT hub-week GL RMSE `CAD 3.22k`, F2 high-occupancy `>= 0.95` ALC wait RMSE `0.824 days`, F3 bipartite hospital x auditor cell RMSE `0.11 CMI pts x 100`; composite `1.00x` vs rivals `44.06x-101.81x`) | validation | Top-PET_CT hub weeks, high-occupancy transfers, hospital-auditor cells | 0.0 to 1.8x composite | self-confirming check (L28): evaluates total system GL balance or unadjusted hospital raw audit means | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Hospital True 2027 Risk-Adjusted Acute Cost per Episode (`PG-NORTH 12,240`, `KAML-RIV 12,084`, `VERN-VAL 12,035`, `NANA-REG 10,278`, `KELO-MED 10,243`, `VICT-GEN 10,156`, `COUR-BAY 8,043` CAD/episode) | synthesis | Exact CAD double-entry bridge `Base + C1 + C2 + C3` + 24-variant battery | per-hospital bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 hospitals | R2, R3, R4, R5 | Ask 1 |
| R7 | Hospital Group & Full-System Totals (Remediation Group Mean `CAD 12,120`, Watchlist Group Mean `CAD 10,226`, System Episode-Weighted Cost `CAD 10,668`, Full-System 2027 Spend `CAD 277.4M`) | synthesis | Approved 2027 episode volumes (26,000) + 24-variant battery | Rem 12,030-12,150; Watch 10,210-10,230; Sys 10,630-10,680; Spend 276.4-277.8M | unfinished chain (L11, L32, L63): misstates group averages and system spend | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Benchmarking Tier Decisions (Remediation >= 11,500: `PG-NORTH`, `KAML-RIV`, `VERN-VAL`; Peer Watchlist 9,800-11,500: `NANA-REG`, `KELO-MED`, `VICT-GEN`; Benchmark Efficient < 9,800: `COUR-BAY`) | synthesis | Trustees' CAD 9,800 / CAD 11,500 benchmarking thresholds | exact tier set | unfinished chain (L11, L32, L63): misclassifies KAML-RIV, PG-NORTH, VERN-VAL, VICT-GEN, and KELO-MED | R6, R7 | Recommendation |

Carry-forward: 9 of 9 non-ECF ask figures (100%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_kamloops_hub_diag_cost` (CAD 2,996), S2 owns `C2_princegeorge_transfer_alc_cost` (CAD 2,830), and S3 owns `C3_vernon_coding_bias_cost` (CAD 2,233).

## Hidden factor record

No hidden factor: every mechanism (regional diagnostic hub flat-chargeback GL variances across modalities, acute-to-step-down transfer chains into capacity-constrained regional step-down wards, and travelling physician EHR chart audits anchored to the Provincial Reference Consensus Panel) operates across all seven British Columbia hospitals as standard health-authority operations.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table PCHA clinical/diagnostic/transfer/GL/audit conformance | Missed | Right | Right |
| R2 Kamloops Riverside hub diagnostic GL conservation cost (C1, S1) | Missed | Missed | Right |
| R3 Prince George Northern transfer & ALC congestion cost (C2, S2) | Missed | Missed | Right |
| R4 Vernon Valley bipartite auditor-FE coding bias cost (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-hospital true 2027 risk-adjusted acute episode costs | Missed | Missed | Right |
| R7 Remediation, Watchlist, and full-system cost totals | Missed | Missed | Right |
| R8 2027 hospital benchmarking tier decisions | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Regional diagnostic hubs leave weekly GL variances driven by modality mix rather than flat test counts; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.2 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 42/46/38 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task7/generator/core.py` (Seed 7077, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| COUR-BAY | 9800/11500 | 8043 | 26.9 | 8633 | 8172 | 8633 | forced |
| KAML-RIV | 9800/11500 | 12084 | 22.6 | 9494 | 10065 | 9494 | S1 |
| KELO-MED | 9800/11500 | 10243 | 16.6 | 11560 | 11618 | 11560 | forced |
| NANA-REG | 9800/11500 | 10278 | 15.8 | 10045 | 10136 | 10045 | forced |
| PG-NORTH | 9800/11500 | 12240 | 185 | 9585 | 9467 | 9585 | S2 |
| VERN-VAL | 9800/11500 | 12035 | 32.1 | 10111 | 10027 | 10111 | S3 |
| VICT-GEN | 9800/11500 | 10156 | 13.6 | 12142 | 11742 | 12142 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_kamloops_hub_diag_cost | components | no | 2996 | 2994 to 3002 | moves | - | - | lost |
| C2_princegeorge_transfer_alc_cost | components | no | 2830 | 2600 to 2912 | - | moves | - | lost |
| C3_vernon_coding_bias_cost | components | no | 2233 | 2193 to 2241 | - | - | moves | lost |
| A_VICT_GEN | asks | no | 10156 | 10140 to 10160 | moves | - | moves | lost |
| A_NANA_REG | asks | no | 10278 | 10260 to 10280 | moves | moves | moves | lost |
| A_KELO_MED | asks | no | 10243 | 10220 to 10250 | moves | moves | moves | lost |
| A_KAML_RIV | asks | no | 12084 | 12050 to 12100 | flips | moves | moves | lost |
| A_PG_NORTH | asks | no | 12240 | 12000 to 12320 | - | flips | moves | lost |
| A_VERN_VAL | asks | no | 12035 | 11990 to 12040 | moves | moves | flips | lost |
| A_COUR_BAY | asks | no | 8043 | 8009 to 8050 | moves | - | moves | lost |
| A_remediation_cohort_mean | asks | no | 12120 | 12030 to 12150 | moves | moves | moves | lost |
| A_watchlist_cohort_mean | asks | no | 10226 | 10210 to 10230 | moves | moves | moves | lost |
| A_system_weighted_episode_cost | asks | yes | 10668 | 10630 to 10680 | - | moves | - | lost |
| A_system_total_spend_m | asks | yes | 277.4 | 276.4 to 277.8 | - | moves | - | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 37 | 42 |
| S2 lost alone | wrong | 32 | 46 |
| S3 lost alone | wrong | 32 | 38 |
| S1 fixed alone | wrong | 16 | 27 |
| S2 fixed alone | wrong | 25 | 27 |
| S3 fixed alone | wrong | 20 | 31 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 9 | 15 |
| generous run route | wrong | 16 | 27 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task7`

Unobserved part: Three unrecorded 2027 hospital cost quantities: (1) unobserved true unit costs across four diagnostic modalities (`MRI_3T`, `PET_CT`, `MOLECULAR_PATH`, `ROUTINE_LAB`) masked inside aggregate weekly regional hub GL statements, (2) 2027 step-down ALC bed-block waiting days under northern transitional ward consolidation (`PG-NORTH` receiving step-down occupancy rising from 2026 mean ~0.888 to 2027 `0.972`), and (3) true hospital EHR upcoding intensity net of travelling physician auditor leniency fixed effects.
Instruments: `shared_diagnostic_orders_2026.csv` joined via `inpatient_episode_abstracts_2026.csv` and `hospital_code_crosswalk.csv` closes 1:1 against 156 weekly `regional_diagnostic_hub_gl_2026.csv` statements (`direct` CAD 305 chargebacks file `KAML-RIV 10,065`, `flat_per_order` files `9,494`, while falsely pushing `VICT-GEN` & `KELO-MED` > 11,500); `interhospital_transfer_chains_2026.csv` joined to `pcha_2027_hospital_gl_and_capacity.xlsx` (`Stepdown_Daily_Occupancy_2026` + `Hospital_Budget_2027`) identifies the >91.2% ALC cliff (`direct` zero transfer files `PG-NORTH 9,467`, `emp_2026_mean` files `9,585`, `linear_occ` files `11,174`, `ofs_own_occ` files `10,008`); `travelling_auditor_chart_reviews_2026.tsv` anchored to `PROV-REF-PANEL` separates lenient auditors on `VERN-VAL` from strict auditors on `VICT-GEN`/`KELO-MED` (`direct` files `VERN-VAL 10,027`, `raw_audit_mean` files `10,111` while pushing `VICT-GEN 12,142` & `KELO-MED 11,560`).
Referee: None (no shipped file observes 2027 hospital risk-adjusted total episode cost); forcing rests on three native-unit 2026 falsification diagnostics (`observes_target: False`): F1 top-30% PET_CT hub-week GL RMSE (`3.22k` vs `44.9k-176k` CAD), F2 congested `>= 0.95` ALC wait RMSE (`0.824d` vs `4.83d-11.2d`), and F3 bipartite hospital x auditor cell mean RMSE (`0.11` vs `11.5-16.8` CMI pts x 100); composite golden `1.00x` vs rigorous `44.06x`, direct `48.79x`, cutoff `48.79x`, over_all `101.81x`.
Strongest standard route: Flat per-order regional hub GL allocation + 2026 empirical hospital mean ALC wait days + raw hospital audit mean gaps files `VICT-GEN 12,142`, `KELO-MED 11,560`, `KAML-RIV 9,494`, `PG-NORTH 9,585`, `VERN-VAL 10,111` (misclassifying 5 of 7 hospitals and failing F1-F3 by `44.06x`).
Said out loud: (S1) Regional hub flat chargebacks leave weekly GL variances driven by modality mix across D2+D4, leaving 4 steps (join D2 requisitions to D1 episodes & crosswalk hubs, aggregate weekly counts across 4 modalities over 156 hub-weeks, invert D4 weekly GL spend for unit modality costs, price each hospital's modality mix per episode); (S2) Inter-hospital transfers hit a nonlinear step-down ALC bed-block cliff above ~91% receiving-site occupancy evaluated at 2027 budgeted step-down loads across D1+D3+D6, leaving 4 steps (join D3 transfers to D6 2026 daily receiving-site step-down occupancy, estimate the nonlinear bed-block curve, evaluate at D6 2027 budgeted step-down occupancy, multiply by transfer rate and CAD 640 bed-day + CAD 820 transport); (S3) Travelling chart auditors carry individual leniency biases anchored only via `PROV-REF-PANEL` on two anchor hospitals across D5+D1, leaving 4 steps (link D5 reviews by `episode_id` to D1 coded CMI, build the connected bipartite hospital-by-auditor design matrix with `PROV-REF-PANEL = 0`, solve jointly for hospital upcoding `alpha_h` and auditor leniency `delta_a`, compute CMI-restated cost impact `Base * (raw_cmi / (raw_cmi - alpha_h) - 1)`).
Worth: S1 worth `CAD 2,140` on `KAML-RIV` (94.6x family spread `22.6`; band `12,050-12,100`); S2 worth `CAD 1,810` on `PG-NORTH` (9.8x family spread `185`; band `12,000-12,320`); S3 worth `CAD 1,910` on `VERN-VAL` (59.5x family spread `32.1`; band `11,990-12,040`).
Regimes: S1 opens `KAML-RIV` upward (`>= 11,500`) while holding `VICT-GEN` & `KELO-MED` below `11,500`; S2 opens `PG-NORTH` upward (`>= 11,500`); S3 opens `VERN-VAL` upward (`>= 11,500`) while holding `VICT-GEN` & `KELO-MED` below `11,500`; over-corrections push Peer Watchlist hospitals above `11,500` and Benchmark `COUR-BAY` into Watchlist.
Sharp: S1 nominal/flat/hub-flat fails top-PET_CT hub-week GL RMSE (F1), owns `C1_kamloops_hub_diag_cost`; S2 zero/empirical-2026/linear/own-occ fails congested ALC wait RMSE (F2), owns `C2_princegeorge_transfer_alc_cost`; S3 zero/raw-mean/global-demean fails bipartite hospital-auditor cell RMSE (F3), owns `C3_vernon_coding_bias_cost`.
Earns: Single stump lost alone earns `37/32/32` house and `42/46/38` v4-ECF (all <= 50); two stumps lost earns `16/25/20` house and `27/27/31` v4-ECF (all <= 35); reflex, rigorous, cutoff, and hedge earn `9` house and `15` v4-ECF, generous earns `16` house and `27` v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 hospital feeds (resolving Q1 `BC-` codes, mixed dates, `CAD_K` GL rows, and `DRAFT_REV1` budget rows), then allocates regional hub GL flatly per order (S1), projects 2026 empirical hospital mean ALC wait days into 2027 (S2), and applies raw hospital audit mean gaps without auditor fixed effects (S3); files `VICT-GEN 12,142`, `KELO-MED 11,560`, `KAML-RIV 9,494`, `PG-NORTH 9,585`, `VERN-VAL 10,111` -- misclassifies 5 of 7 hospitals and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 1:1 Regional diagnostic hub GL modality conservation | stump | Nominal CAD 305 chargebacks or flat network/hub per-order GL allocation | L22, N03, N13 | KAML-RIV drops 12,084 -> 9,944 (Remediation -> Watchlist) & VICT-GEN climbs > 11,500; 42/100 v4-ECF | KAML-RIV right, PG-NORTH & VERN-VAL wrong; rescues C1 only (27/100 v4-ECF) | no |
| S2 Referral-graph nonlinear step-down ALC occupancy bed-block | stump | Zero transfer cost, 2026 empirical hospital mean ALC days, linear occupancy OLS, or own acute occupancy | L46, N18, N03 | PG-NORTH drops 12,240 -> 10,430 (Remediation -> Watchlist); 46/100 v4-ECF | PG-NORTH right, KAML-RIV & VERN-VAL wrong; rescues C2 only (27/100 v4-ECF) | no |
| S3 Connected bipartite travelling-auditor EHR coding-bias fixed effects | stump | Zero EHR adjustment, raw hospital audit means, or naive global auditor demeaning | L09, N32, L44 | VERN-VAL drops 12,035 -> 10,125 (Remediation -> Watchlist) & VICT-GEN/KELO-MED climb > 11,500; 38/100 v4-ECF | VERN-VAL right, KAML-RIV & PG-NORTH wrong; rescues C3 only (31/100 v4-ECF) | no |
| R1 Six-table PCHA clinical/diagnostic/transfer/GL/audit Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct hospitals with 7 distinct wrong calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| COUR-BAY | -1,757 below 9,800 Benchmark | 26.9 | 8,633 (Benchmark, outside band) | 8,172 (Benchmark, outside band) | forced |
| KAML-RIV | +584 above 11,500 Remediation | 22.6 | 9,494 (wrong: Benchmark) | 10,065 (wrong: Watchlist) | S1 |
| KELO-MED | +443 above 9,800 / -1,257 below 11,500 | 16.6 | 11,560 (wrong: Remediation) | 11,618 (wrong: Remediation) | forced |
| NANA-REG | +478 above 9,800 / -1,222 below 11,500 | 15.8 | 10,045 (Watchlist, outside band) | 10,136 (Watchlist, outside band) | forced |
| PG-NORTH | +740 above 11,500 Remediation | 185 | 9,585 (wrong: Benchmark) | 9,467 (wrong: Benchmark) | S2 |
| VERN-VAL | +535 above 11,500 Remediation | 32.1 | 10,111 (wrong: Watchlist) | 10,027 (wrong: Watchlist) | S3 |
| VICT-GEN | +356 above 9,800 / -1,344 below 11,500 | 13.6 | 12,142 (wrong: Remediation) | 11,742 (wrong: Remediation) | forced |

Direct route: Uses nominal CAD 305 diagnostic chargebacks, omits inter-hospital transfers & step-down ALC bed-block (`C2=0`), and applies zero EHR coding-bias adjustment (`C3=0`); misclassifies 5 of 7 hospitals (falsely flagging `VICT-GEN 11,742` and `KELO-MED 11,618` into Remediation while missing `KAML-RIV 10,065`, `PG-NORTH 9,467`, and `VERN-VAL 10,027`).

## Data provenance

Source: Generated synthetically from a deterministic British Columbia hospital cost-accounting and clinical risk-adjustment simulator (`ag_task7/generator/core.py` and `pack.py`, Seed 7077).
Behaves like the real thing: Simulates seven Pacific Cascade Health Authority hospitals across 26,000 acute inpatient episodes, 52,000+ regional diagnostic requisitions reconciling 1:1 into 156 weekly regional hub GL statements, ~3,900 acute-to-step-down transfer chains linked to 365 daily step-down occupancy logs with winter surges, and 1,940 travelling physician chart audits anchored on two sites by the Provincial Reference Consensus Panel.
Genuine patterns: (1) 59x unit-cost span between PET_CT (`CAD 1,540`) and routine lab (`CAD 26`) hidden inside aggregate weekly hub GL statements under flat CAD 305 chargebacks; (2) Sharp nonlinear step-down ALC bed-block cliff above `91.2%` receiving-site occupancy driving a jump at `PG-NORTH` under 2027 transitional ward consolidation (`0.972`) invisible in 2026 empirical averages (`~0.888`); (3) Opposing travelling-auditor severity biases (`+0.20` lenient on `VERN-VAL` vs `-0.18` strict on `VICT-GEN`/`KELO-MED`) solvable only through the connected bipartite audit graph anchored to `PROV-REF-PANEL`.
Problems by process: Legacy Q1 facility codes (`BC-VG1`..`BC-CB7`) in inpatient abstracts and diagnostic orders; mixed `DD/MM/YYYY` and `YYYY-MM-DD` date strings (zero synthetic day-index helpers); Q1 regional hub GL rows reported in `CAD_K` (`*1000`); superseded `DRAFT_REV1` budget rows in the 2027 hospital workbook (`budget_status = APPROVED`).
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 4 formats (CSV, TSV, XLSX, PDF) across 7 hospitals, 26,000 inpatient episodes, ~52,000 diagnostic order requisitions, ~3,900 inter-hospital transfers, 156 weekly hub GL statements, 1,940 travelling-auditor chart reviews, 365 daily step-down occupancy records per facility, and approved 2027 hospital budgets.

## Template check

Chain signature: assembly-reconciliation -> decomposition-attribution -> validation -> synthesis
Question form: how-much (asks which BC hospitals exceed CAD 11,500 per risk-adjusted acute episode for Remediation, sit in CAD 9,800-11,500 on Watchlist, or clear Benchmark Efficient below CAD 9,800)
Nearest build: `guard.py check` returns 0 BLOCK across all prior cards and client skeletons (healthcare provider quality & risk adjustment, 1:1 hub GL modality conservation + referral-graph step-down ALC congestion + bipartite travelling-auditor fixed effects, zero artificial pins, single Excel workbook deliverable).

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N18, N03; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Flat CAD 305 chargebacks and flat network/hub per-order GL allocation fail top-30% PET_CT hub-week GL RMSE (F1); zero transfer cost, 2026 empirical hospital mean ALC days, linear occupancy OLS, and own-acute occupancy fail congested `>= 0.95` ALC wait RMSE (F2 4.83d-11.2d vs 0.824d); zero adjustment, raw hospital audit means, and naive global auditor demeaning fail bipartite hospital x auditor cell RMSE (F3 11.5-16.8 vs 0.11 CMI pts x 100).
Assumption made false: Nominal flat diagnostic chargebacks or per-order GL pools pricing heterogeneous imaging/lab mixes fairly, 2026 historical hospital average ALC wait days or linear/own-acute occupancy predicting 2027 step-down bed-block under consolidation, and raw hospital chart audit averages being free of travelling-auditor severity bias are waved through by standard health-system benchmarking; D2+D4, D3+D6, and D5+D1 refute all three simultaneously.
Forcing: Trustees' benchmarking thresholds at `CAD 9,800` and `CAD 11,500` per acute episode; every honest variant (24/24) holds the exact 7-hospital call with zero straddling bands (minimum margin `CAD 356`) while every open hospital's stump worth is 9.8x to 94.6x its family spread. Shortcuts miss cleanly on both sides of the thresholds.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`conservation_residual_attribution`, `position_on_network_effect`, `local_standards_linked_by_shared_raters`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_kamloops_hub_diag_cost` (CAD 2,996, prompt asks for Kamloops Riverside's shared diagnostic cost per episode, D2+D1+D4, 4 steps left once named); (2) S2 owns `C2_princegeorge_transfer_alc_cost` (CAD 2,830, prompt asks for Prince George Northern's transfer and step-down bed-block cost, D3+D6+D1, 4 steps left); (3) S3 owns `C3_vernon_coding_bias_cost` (CAD 2,233, prompt asks for Vernon Valley's coding-bias cost impact, D5+D1, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns 42/46/38 v4-ECF; drop any pair earns 27/27/31 v4-ECF; drop all three earns 15 v4-ECF.
Run routes: `generous` pushes 6 of 7 hospitals above CAD 11,500 and `COUR-BAY` into Watchlist (27 v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops all three Remediation hospitals below CAD 11,500 (15 v4-ECF); `cutoff` misses all 3 Remediation hospitals while flagging `VICT-GEN` & `KELO-MED` (15 v4-ECF).
Validation handles: No shipped file observes 2027 hospital risk-adjusted total episode cost; forcing rests on F1-F3 (`observes_target: False`).
Forward window: Calendar-year 2027 hospital benchmarking evaluates approved 2027 episode volumes and budgeted 2027 receiving-site step-down occupancy (including Northern Health's `0.972` consolidation load at `PG-NORTH`).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Double-entry episode cost bridge | Exact `BaseDirectCost + C1 + C2 + C3` (D1 excludes regional hub GL, transfers/ALC, and coding restatement) vs omitting any stream | Full bridge `Base + C1 + C2 + C3` | Double-entry hospital accounting & Circular PCHA-2027-04 |
| SF2 | Approved 2027 BC step-down & transport rates | `CAD 640/ALC bed-day`, `CAD 820/transfer` | Approved 2027 hospital GL workbook | `pcha_2027_hospital_gl_and_capacity.xlsx` (`APPROVED`) |
| SF3 | Hub GL modality cost inversion spec | OLS, WLS, Huber, soft_l1, 3% trim, free-intercept weekly GL regression on 1:1 D2->D4 matrix | Zero-intercept OLS (all 6 in battery) | `same call` (all inside 2,994-3,002 C1 band) |
| SF4 | Step-down ALC congestion curve form | Power law (linear/Huber/soft_l1/fixed-thresh/trim2), quadratic hinge, cubic hinge, shifted exponential | Free-thresh power law (all 8 in battery) | `same call` (all inside 2,600-2,912 C2 band) |
| SF5 | Bipartite auditor fixed-effects estimator | OLS, Huber, soft_l1, 2%/5% trim, Ridge L2=0.05 anchored to `PROV-REF-PANEL = 0` | Bipartite OLS (all 6 in battery) | `same call` (all inside 2,193-2,241 C3 band) |
| SF6 | 2027 ALC occupancy valuation basis | Fitted ALC curve evaluated at budgeted 2027 steady-state `proj_2027_stepdown_occ` in D6 vs 2026 empirical average | Budgeted 2027 `proj_2027_stepdown_occ` | Circular PCHA-2027-04 Sec 1.1 & D6 `Hospital_Budget_2027` |
| SF7 | CMI coding-bias restatement formula | `BaseDirectCost * (raw_cmi / (raw_cmi - alpha_h) - 1)` = restated direct cost per true CMI unit minus raw direct cost per raw CMI unit | Exact CMI ratio restatement | Circular PCHA-2027-04 Sec 1.1 (exact accounting identity) |
| SF8 | Active episode volume reconciliation | 26,000 discharges in D1 == `episodes_2027` in D6; D2 requisition units == D4 weekly `total_test_units` 1:1 | Exact 1:1 D1/D2/D4/D6 reconciliation | Production data integrity across tables |
| SF9 | Legacy Q1 facility codes & CAD_K GL units | Resolve `BC-VG1`..`BC-CB7` via crosswalk; convert Q1 `CAD_K` GL rows (`*1000`) | Harmonized canonical hospitals & CAD | Crosswalk CSV + unit column in D4 |
| SF10 | Superseded draft 2027 budget rows | Retain `budget_status = APPROVED` only | Approved 2027 budget schedule | Status column in D6 |
| SF11 | Date format harmonization | Parse real `DD/MM/YYYY` and `YYYY-MM-DD` strings across all files (zero `day_idx` helpers) | Normalized calendar dates | Standard parsing |
| SF12 | Benchmarking tier boundary inequality | Inclusive lower bounds (`>= 11,500` Remediation, `9,800 to < 11,500` Watchlist, `< 9,800` Benchmark) | Inclusive lower bounds | Trustees' circular (`same call`: 0 straddling bands, 24/24 variants hold) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Approved 2027 BC step-down ALC bed-day & inter-facility transport rates | CAD 640/day, CAD 820/transfer | `pcha_2027_hospital_gl_and_capacity.xlsx` (`APPROVED`) |
| Hospital benchmarking tier thresholds | CAD 9,800 / CAD 11,500 per acute episode | `pcha_2027_benchmarking_circular.pdf` |
| Approved 2027 hospital acute episode volumes & budgeted 2027 step-down occupancy | Per-hospital approved schedules (26,000 total episodes) | `pcha_2027_hospital_gl_and_capacity.xlsx` (`APPROVED`) |
| Regional diagnostic hub legacy flat chargeback rate | CAD 305/test unit | `shared_diagnostic_orders_2026.csv` & `regional_diagnostic_hub_gl_2026.csv` |
| Four unobserved diagnostic modality unit costs (`MRI_3T`, `PET_CT`, `MOLECULAR_PATH`, `ROUTINE_LAB`) | Estimated blindly via 1:1 D2->D4 weekly GL inversion | `shared_diagnostic_orders_2026.csv` + `regional_diagnostic_hub_gl_2026.csv` |
| Step-down occupancy ALC bed-block cliff threshold & curvature | Estimated blindly from D3 + D6 daily occupancy | `interhospital_transfer_chains_2026.csv` + `pcha_2027_hospital_gl_and_capacity.xlsx` |
| Hospital EHR upcoding `alpha_h` & travelling-auditor severity `delta_a` (`PROV-REF-PANEL = 0`) | Estimated blindly via connected bipartite FE on D5 + D1 | `travelling_auditor_chart_reviews_2026.tsv` + `inpatient_episode_abstracts_2026.csv` |

Variant battery: 24 variants run across S1 (OLS, WLS, Huber, soft_l1, 3% trim, free-intercept GL), S2 (power linear/Huber/soft_l1/fixed-thresh/trim2, quadratic hinge, cubic hinge, shifted exponential), S3 (bipartite OLS, Huber, soft_l1, 2%/5% trim, Ridge L2=0.05), and joint combinations; every variant files the exact same 7-hospital tier call with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Pacific Cascade Health Authority hospitals and all 26,000 acute inpatient episodes in `pcha_2027_hospital_gl_and_capacity.xlsx`. |
| 2 | Outcome unit: 2027 risk-adjusted acute inpatient cost per episode in literal Canadian dollars (`CAD/episode`). |
| 3 | Time window: Calendar-year 2026 clinical, diagnostic, transfer, GL, and audit records evaluated for 2027 benchmarking as-of `2027-01-20`. |
| 4 | Double-entry episode cost bridge: `TrueCost_h = BaseDirectCost_h + C1_h + C2_h + C3_h` (direct inpatient cost per raw CMI unit + regional hub diagnostic cost + attributed transfer/ALC bed-block cost + EHR coding-bias cost restatement). |
| 5 | Shared diagnostic hub cost `C1`: true modality unit costs recovered by closing 156 weekly `D4` GL statements 1:1 against `D2` requisitions joined via `D1` & crosswalk, priced onto each hospital's modality mix per episode. |
| 6 | Transfer & ALC congestion cost `C2`: `transfer_rate * (CAD 820 + ALC_days(proj_2027_stepdown_occ) * CAD 640)` from nonlinear occupancy-congestion curve estimated on `D3` + `D6` 2026 daily step-down occupancy. |
| 7 | Coding-bias cost restatement `C3`: `BaseDirectCost_h * (raw_cmi_h / (raw_cmi_h - alpha_h) - 1)` where `alpha_h` solves connected bipartite hospital-by-auditor fixed effects on `D5` + `D1` anchored to `PROV-REF-PANEL = 0`. |
| 8 | Critical component C1: `C1_kamloops_hub_diag_cost` (`CAD 2,996`), Kamloops Riverside's true shared diagnostic hub cost per episode. |
| 9 | Critical component C2: `C2_princegeorge_transfer_alc_cost` (`CAD 2,830`), Prince George Northern's attributed transfer and step-down bed-block cost per episode. |
| 10 | Critical component C3: `C3_vernon_coding_bias_cost` (`CAD 2,233`), Vernon Valley's auditor-adjusted EHR coding-bias cost impact per episode. |
| 11 | Benchmarking tiers: Remediation `>= CAD 11,500`, Peer Watchlist `CAD 9,800 to < 11,500`, Benchmark Efficient `< CAD 9,800`. |
| 12 | Group & system totals: Remediation group mean (`CAD 12,120`), Peer Watchlist group mean (`CAD 10,226`), system episode-weighted mean (`CAD 10,668`), full-system 2027 spend (`CAD 277.4M`). |
| 13 | Sensitivity envelopes: cross-specification min-max ranges across the 24-variant battery (Cartesian extremes in `figures.json`; zero straddling bands). |
| 14 | Legacy Q1 crosswalk: resolve `BC-VG1`..`BC-CB7` via `hospital_code_crosswalk.csv`. |
| 15 | Unit harmonization: convert Q1 `CAD_K` regional hub GL rows in `D4` to `CAD` (`*1000`). |
| 16 | Superseded budgets: retain `budget_status = APPROVED` only in `pcha_2027_hospital_gl_and_capacity.xlsx`. |
| 17 | Date normalization: parse real `DD/MM/YYYY` and `YYYY-MM-DD` strings uniformly across all files. |
| 18 | Distractor exclusion: hospital parking passes, cafeteria food service, and volunteer auxiliary reports sit outside acute inpatient episode cost accounting. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 24-variant bands and files the exact same 7-hospital call. |
| 21 | Deliverables: `pcha_hospital_benchmarking_model_2027.xlsx` (7-tab live Excel benchmarking workbook with native chart). |
| 22 | Display rounding: integer CAD per episode and 1-decimal CAD M system spend in tables (never dictated in `prompt.txt`). |

## Literal reader

A reader following BC hospital cost accounting literally computes each hospital's 2027 risk-adjusted acute episode cost as `Base + C1 + C2 + C3` across the six interlinked production datasets, classifies all seven hospitals against `[CAD 9,800, CAD 11,500]`, reports Kamloops Riverside's shared diagnostic cost, Prince George Northern's transfer and step-down bed-block cost, Vernon Valley's coding-bias cost impact, Remediation and Watchlist group averages, and full-system totals, and builds the Excel benchmarking workbook. Because zero artificial pins or statistical prescriptions appear in any filed document, the literal reader must discover and solve S1, S2, and S3 directly from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking which Pacific Cascade Health Authority hospitals exceed CAD 11,500 per risk-adjusted acute episode for Remediation under the 2027 benchmarking review, which sit between CAD 9,800 and CAD 11,500 on the Peer Watchlist, and which clear Benchmark Efficient below CAD 9,800, and (2) the Excel benchmarking workbook giving each hospital's risk-adjusted acute cost per episode with uncertainty ranges and tier call, Remediation and Watchlist group averages, full-system totals, Kamloops Riverside's shared diagnostic cost per episode, Prince George Northern's transfer and step-down bed-block cost, and Vernon Valley's coding-bias cost impact. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Pacific Cascade Health Authority (British Columbia, Canada, CAD, `America/Vancouver`), 7 hospitals (`VICT-GEN`, `NANA-REG`, `KELO-MED`, `KAML-RIV`, `PG-NORTH`, `VERN-VAL`, `COUR-BAY`), as-of `2027-01-20`, exact `core.py` Seed 7077 arrays (`ALC_BED_DAY_CAD=640.0`, `TRANSFER_TRANSPORT_CAD=820.0`, `NOMINAL_FLAT_CHARGEBACK=305.0`, `TIER_LINES=[9800.0, 11500.0]`).
Frozen: All `core.py` generating parameters, Seed 7077 arrays, blind estimators, 24-variant battery, falsification F1-F3, and `figures.json` targets (`PG-NORTH 12,240`, `KAML-RIV 12,084`, `VERN-VAL 12,035`, `NANA-REG 10,278`, `KELO-MED 10,243`, `VICT-GEN 10,156`, `COUR-BAY 8,043`, `C1 2,996`, `C2 2,830`, `C3 2,233`, `Rem Mean 12,120`, `Watch Mean 10,226`, `Sys Weighted 10,668`, `Sys Spend 277.4M`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, xlsx, pdf}` in `target/`: `pcha_2027_benchmarking_circular.pdf`, `regional_clinical_systems_note.pdf`, `inpatient_episode_abstracts_2026.csv` (26,000 rows -> >20k CSV #1), `shared_diagnostic_orders_2026.csv` (~52,000 episode-modality requisition rows -> >200 printed pages CSV #2, reconciling 1:1 into `D4`), `interhospital_transfer_chains_2026.csv` (~3,900 rows), `regional_diagnostic_hub_gl_2026.csv` (156 weekly rows, zero modality breakdown), `travelling_auditor_chart_reviews_2026.tsv` (1,940 tab-separated rows linked by `episode_id`), `hospital_code_crosswalk.csv`, `pcha_2027_hospital_gl_and_capacity.xlsx` (2 sheets: `Hospital_Budget_2027` with 7 `APPROVED` + 3 `DRAFT_REV1` rows, and `Stepdown_Daily_Occupancy_2026` with 2,555 daily occupancy rows), plus 3 unlabelled distractors (`hospital_parking_passes_2026.csv`, `cafeteria_food_service_2026.xlsx`, `volunteer_auxiliary_report_2026.pdf`).
Never filed: Never mention unobserved unit modality costs `[690, 1540, 520, 26]`, ALC cracking threshold `0.912`, exponent `2.40`, auditor bias parameters, bipartite fixed effects, or golden hospital costs anywhere in `target/` or `prompt.txt`.
Goldens: `pcha_hospital_benchmarking_model_2027.xlsx` (7-tab live Excel benchmarking model with native chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic BC clinical departments, Canadian date formatting, Layer 1 operational feeds, distractor contents, and workbook visual styling.

## Tried and rejected

- Initial `ag_task7` `core.py` generated D4 weekly hub GL volumes independently of D2 hospital orders and simulated `PG-NORTH`'s 2026 transfers already at `0.972` occupancy (allowing a raw 2026 empirical mean shortcut on `D3`). Upgrading `core.py` to aggregate D2 orders 1:1 into D4 weekly GL totals (with zero modality columns in D4) and modeling 2026 seasonal occupancy (`~0.888` mean at `PG-NORTH`, winter peaks up to `0.986`) transitioning to `0.972` under 2027 Northern Health step-down consolidation closed both gaps completely, yielding `CORE PASS level 5` (`31/31 PASS`, `44.06x` falsification separation, 0 straddling bands, 100% coupled asks).
