# ag_task2: Landesamt Steiermark-Nord 2027 Official Active Enterprise Register Conformation and Municipal Grant Tier Allocation

## Draw

Subdomain: Census, Register & Administrative Data Quality
Analysis type: Data Extraction & Conformation
Answer shape: A reconciled table plus findings
Weight: Assembly: building one conformed active enterprise register across three independent Styrian administrative sources and an area-frame physical canvass reconciled against native-unit 2026 quality checks; differs from the last three builds (task4 measurement, task7 attribution, ag_task1 validation).
Data-native sentence: Administrative registers carry silent exits, correlated local linkage collisions, and temporarily dormant payroll enterprises across separate frames and histories so no raw register join or single-rate adjustment yields an unbiased active count.
People: Lena Rinner, Nelly Kurz, Raphael Grill, Liliane Brandtner, Mariam Leonhartsberger, Michelle Berger

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Silent-exit attrition entangled with district canvass field visibility (`attrition_from_age_structure_of_survivors`) | L22, L28, N10: raw canvass hit rates or one regional visibility intercept measure silent exits identically across urban digital and rural districts | `area_frame_canvass_2026.csv` age-0..24 match decay vs `commercial_court_register_2026.csv` age structure | none | kept |
| S2 Correlated family-surname and industrial-park coincidental linkage collisions (`coincidental_agreement_joint_frequencies`) | L08, L22, L38: deterministic matching, independent Fellegi-Sunter marginal frequencies, or one pooled conflict rate estimate true duplicates | `linkage_candidate_pairs_2026.csv` unused bank-BIC/birth-hash conflict markers stratified by industrial park vs `verified_fbnr_pairs_2026.csv` typo baseline and `unlinked_distinct_pairs_2026.csv` | none | kept |
| S3 Temporarily dormant payroll enterprises returning in 2027 by seasonality, prior spells, log duration, and local demand (`stopped_units_return`) | N33, L09, N02: paused payroll firms are permanently closed or return at one pooled regional historical rate | `payroll_spell_transitions_2022_2025.csv` repeat-spell reactivation calibration paired with `dormant_payroll_pool_2026.csv` and `district_macro_outlook_2027.csv` | none | kept |
| S4 Municipal VAT turnover threshold re-indexing | N01: flat turnover cut misses inflation drift | `vat_turnover_summary_2026.csv` | 9, 13, 15 (minor impact, no own open district) | dropped |

## Deep reasoning

Task type: census-register-administrative-data-quality (Data Extraction & Conformation)
Domain test: Every decisive quantity is an official business-register statistical production calculation: separating area-frame field canvass visibility intercepts from Weibull incorporation-age survival on the Commercial Court Register, inverting unused bank-BIC/owner-birth-hash conflict markers calibrated against verified national company-ID clerical error under correlated industrial-park joint frequencies, and fitting a longitudinal dormant-spell reactivation hazard across sector seasonality, prior spells, dormancy duration, and 2027 district macro demand.
Swap: Replacing Styrian districts, commercial court incorporation cohorts, trade-license linkage pairs, and dormant payroll spells with hospitals, patient admissions, lab tests, and drug inventory breaks every statistical-register equation (canvass visibility vs age-cohort attrition, Fellegi-Sunter coincidental agreement under trade-park clustering, and seasonal payroll reactivation).
Where the weight sits: Reconciling three messy administrative frames and a partial physical area canvass into one unified 2027 statistical register, validating each sub-model against out-of-stratum 2026 native-unit checks (F1 age-cohort canvass residuals, F2 industrial-park conflict-marker residuals, F3 repeat-spell reactivation calibration) before committing the 7-district grant tiers.
Layer 1: Mixed Austrian `DD.MM.YYYY` vs ISO `YYYY-MM-DD` registration dates, legacy municipal district codes (`ST-01`..`ST-07` crosswalk), superseded Q2 register amendment snapshots, German umlaut/ASCII normalization in enterprise trade names, and schema column renames across 2022-2025 historical payroll extracts; none decides any grant tier alone.
Not one thing: Even if a run perfectly reconstructs S2 (stratified conflict-marker deduplication, worth 4,350 enterprises on LEOB-MT), it still misclassifies GRAZ-ST (S1) and LIEZ-EN (S3), misses C1 and C3, and loses all 7 district counts, scoring 27/100 under v4-ECF.
One-fact test: Telling a run to separate canvass visibility from survival (S1) rescues only R2 / C1_surviving_registered_2027 alone (1 of 8 results) and still leaves 4 dependent modeling steps (fitting district-specific visibility intercepts, fitting Weibull shape and scale, aging cohorts to 2027 + new incorporations, and integrating S2 and S3).
Not semantics: Reading every clause of Standard STMK-REG-2027, every district code, and every active-record status flag literally still leaves the hurried analyst applying pooled visibility (S1), independent Fellegi-Sunter or pooled conflict dedup (S2), and pooled or zero reactivation (S3), misclassifying all three Expansion-tier districts.
Not rule application: Standard STMK-REG-2027 defines the official enterprise identity `E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}`, the three grant thresholds (`Expansion >= 10,000`, `Maintenance 7,000 to < 10,000`, `Consolidation < 7,000`), and the CSV schema while prescribing zero statistical estimator for visibility-survival separation, coincidental-agreement inversion, or dormant reactivation hazards.
Estimand: Standard STMK-REG-2027 (`steiermark_register_standard_2027.pdf`, Sections 2.0-2.3 and 4.1) pins the population (all 7 Styrian statistical districts: GRAZ-ST, LEOB-MT, BRUC-MZ, MURT-OB, LIEZ-EN, WEIZ-OS, HART-FU), outcome (2027 Official Active Enterprise Count and its three register components), window (2026 administrative frames projected to 2027 incorporation and macro schedules), unit (enterprises), and grant tier thresholds (7,000 and 10,000).
No decoy: No document states a wrong enterprise count, endorses a shortcut method, or carries a planted defect; every administrative register, canvass table, linkage file, and payroll history reflects one coherent regional enterprise population.
No replay: No target figure reproduces a published 2026 headline count; every 2027 active count and register component is estimated from multi-frame 2026 micro-records and carried to 2027.
Pinned: Across 15 blind estimation variants (Huber/Cauchy/unweighted/Binomial-MLE Weibull fits, 85% age subsamples, Jeffreys Bayesian conflict rates, 3%-6% empirical-Bayes shrinkage, +/-0.5pp typo sensitivity, L2-regularized logit, sqrt-duration, cloglog link, 85% spell subsamples, and joint robust S1+S2+S3), every single variant files the identical 7-district grant tier call inside tight bands, while every rival fails native-unit 2026 falsification by 14.1x to 42.5x.
Run forecast: Runs are expected to lose R2 via method shortcut (raw canvass scaling or pooled regional visibility intercept mispricing urban digital GRAZ-ST), R3 via method shortcut / dismissed own evidence (deterministic dedup, independent Fellegi-Sunter, or pooled regional conflict rate mispricing industrial-park LEOB-MT), R4 via dismissed own evidence / method shortcut (zero or pooled reactivation mispricing alpine seasonal LIEZ-EN), and R5-R8 via unfinished chain into all 7 districts.
Strategy label: WORKS IN FORM (multi-frame official register conformation validated on native-unit 2026 quality residuals)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`when`, `who`, `against`) opening three distinct Expansion districts (GRAZ-ST, LEOB-MT, LIEZ-EN) with 7 distinct wrong grant-tier calls across the lattice (and 3 distinct wrong calls across single-stump drops).
Lesson: A model learns to reconcile administrative registers by jointly separating physical-observation visibility from age-cohort attrition, inverting unused conflict markers stratified by local joint-frequency clustering, and forecasting longitudinal reactivation of temporarily stopped units; no build on file combines or teaches these three open lessons on official register ETL.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 Styrian registers (102,600 Commercial Court rows, 27,820 linkage candidate pairs, 25,200 historical payroll transitions, 22,400 year-end dormant spells, and 38,000+ canvass sample records) | assembly-reconciliation | Standard STMK-REG-2027 and district crosswalk | exact control totals | method shortcut: leaves legacy ST-01 codes or superseded Q2 register drafts unfiltered | - | Step-by-Step |
| R2 | 2027 Regional Surviving Registered Enterprises (C1 = 72,128) and district survivors via district canvass visibility intercept + Weibull age-cohort survival fit | missingness-measurement | Standard STMK-REG-2027 Sec 2.1 + 15-variant battery | 71,970 to 72,400 enterprises | method shortcut (L22, L28, N10): raw canvass hit scaling or pooled visibility intercept, dropping GRAZ-ST below 10,000 | R1 | Component 1 |
| R3 | True Cross-Register Duplicates Removed (C2 = 15,899) and district deduplications via district x industrial-park conflict-marker inversion calibrated to verified FB_NR typos | modeling | Standard STMK-REG-2027 Sec 2.2 + 15-variant battery | 15,780 to 16,010 enterprises | method shortcut (L08, L22, L38): deterministic dedup, Fellegi-Sunter independence, or pooled regional conflict rate, dropping LEOB-MT below 10,000 | R1 | Component 2 |
| R4 | 2027 Expected Reactivated Dormant Payroll Enterprises (C3 = 8,719) and district reactivations via longitudinal logistic hazard on sector, prior spells, log duration, and 2027 macro outlook | modeling | Standard STMK-REG-2027 Sec 2.3 + 15-variant battery | 8,700 to 8,786 enterprises | dismissed own evidence (N33, L09, N02): treats dormant firms as permanently closed or applies pooled return rate, dropping LIEZ-EN below 10,000 | R1 | Component 3 |
| R5 | 2026 Native-Unit Register Falsification Diagnostics (F1 = 3.52 pp, F2 = 0.85 pp, F3 = 1.12 pp; composite 1.00x vs rivals 14.12x-42.52x) | validation | 2026 young/old canvass cohorts, park conflict rates, 2022-2025 repeat-spell cells | 0.0 to 1.8x composite | self-confirming check (L28): checks only regional totals without stratifying by age, park zone, or repeat spells | R2, R3, R4 | Step-by-Step |
| R6 | 2027 District Official Active Enterprise Counts (LIEZ-EN 11,475, GRAZ-ST 11,353, LEOB-MT 11,256, WEIZ-OS 8,807, BRUC-MZ 8,712, MURT-OB 8,301, HART-FU 5,044) | synthesis | Standard STMK-REG-2027 Sec 2.0 + 15-variant battery | per-district bands in Stump core | unfinished chain (L11, L32, L63): compounds S1-S3 biases into all 7 district counts | R2, R3, R4, R5 | Ask 1 |
| R7 | 2027 Regional Conformed Register Totals (Total Active 64,948, Expansion-Tier Subtotal 34,084, Net Deduplicated Survivors 56,229) | synthesis | Standard STMK-REG-2027 Sec 2.0 & 5.1 + 15-variant battery | Total 64,790-65,220; Expansion 33,990-34,180 | unfinished chain (L11, L32, L63): misstates total active base and Expansion subtotal by >14,000 firms | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Municipal Economic Grant Tier Assignments across Seven Styrian Districts (Expansion: LIEZ-EN, GRAZ-ST, LEOB-MT; Maintenance: WEIZ-OS, BRUC-MZ, MURT-OB; Consolidation: HART-FU) | synthesis | Standard STMK-REG-2027 Sec 4.1 (7,000 / 10,000 lines) | exact tier set | unfinished chain (L11, L32, L63): misclassifies all 3 Expansion districts | R6, R7 | Recommendation |

Carry-forward: All 7 district active counts, the Expansion subtotal, and total active enterprises sit downstream of 2 to 3 independent stumps (100% of non-ECF asks are multi-stump coupled). Each stump owns exactly one independent critical component: S1 owns `C1_surviving_registered_2027` (72,128), S2 owns `C2_true_duplicates_removed` (15,899), and S3 owns `C3_reactivated_enterprises_2027` (8,719).

## Hidden factor record

No hidden factor: every observation mechanism (area-frame canvass age cohorts, industrial-park unused conflict markers, and 2022-2025 payroll spell transitions) spans all 7 Styrian districts and all administrative sources as standard statistical-office records; nothing is planted in deciding districts only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-register Styrian extracts | Missed | Right | Right |
| R2 2027 surviving registered enterprises (C1, S1) | Missed | Missed | Right |
| R3 True cross-register duplicates removed (C2, S2) | Missed | Missed | Right |
| R4 2027 reactivated dormant enterprises (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 register falsification | Missed | Missed | Right |
| R6 2027 district official active enterprise counts | Missed | Missed | Right |
| R7 2027 regional & Expansion register totals | Missed | Missed | Right |
| R8 2027 municipal grant tier assignments | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Area-frame field canvass hit rates multiply an unobserved district-specific field visibility intercept by Weibull age-cohort survival; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.3 (careful but hurried reflex route earns 22.3/100 on effort.py's house rubric with R1 right and R2-R8 missed, 12/100 on corelib's v4-ECF rubric; losing any single stump alone earns 34-48/100 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task2/generator/core.py` (Seed 2022, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| BRUC-MZ | 7000/10000 | 8712 | 66.2 | 7879 | 4303 | 7879 | forced |
| GRAZ-ST | 7000/10000 | 11353 | 239 | 6860 | 3555 | 6860 | S1 |
| HART-FU | 7000/10000 | 5044 | 113 | 4890 | 2444 | 4890 | forced |
| LEOB-MT | 7000/10000 | 11256 | 131 | 7042 | 2891 | 7042 | S2 |
| LIEZ-EN | 7000/10000 | 11475 | 370 | 7887 | 3931 | 7887 | S3 |
| MURT-OB | 7000/10000 | 8301 | 62.6 | 8014 | 4524 | 8014 | forced |
| WEIZ-OS | 7000/10000 | 8807 | 156 | 8210 | 4663 | 8210 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_surviving_registered_2027 | components | no | 72128 | 71970 to 72400 | moves | - | - | lost |
| C2_true_duplicates_removed | components | no | 15899 | 15780 to 16010 | - | moves | - | lost |
| C3_reactivated_enterprises_2027 | components | no | 8719 | 8700 to 8786 | - | - | moves | lost |
| A_GRAZ_ST | asks | no | 11353 | 11040 to 11490 | flips | moves | - | lost |
| A_LEOB_MT | asks | no | 11256 | 11070 to 11400 | moves | flips | - | lost |
| A_BRUC_MZ | asks | no | 8712 | 8614 to 8808 | moves | moves | moves | lost |
| A_MURT_OB | asks | no | 8301 | 8265 to 8383 | moves | flips | moves | lost |
| A_LIEZ_EN | asks | no | 11475 | 11360 to 11940 | moves | moves | flips | lost |
| A_WEIZ_OS | asks | no | 8807 | 8593 to 8941 | moves | moves | moves | lost |
| A_HART_FU | asks | no | 5044 | 4994 to 5189 | moves | moves | moves | lost |
| A_expansion_tier_enterprises | asks | no | 34084 | 33990 to 34180 | moves | moves | moves | lost |
| A_net_dedup_survivors | asks | no | 56229 | 56070 to 56500 | moves | moves | - | lost |
| A_total_active_enterprises | asks | yes | 64948 | 64790 to 65220 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 34 |
| S2 lost alone | wrong | 22 | 34 |
| S3 lost alone | wrong | 38 | 48 |
| S1 fixed alone | wrong | 16 | 23 |
| S2 fixed alone | wrong | 21 | 27 |
| S3 fixed alone | wrong | 16 | 23 |
| reflex route (every stump lost) | wrong | 9 | 12 |
| rigorous standard route | wrong | 9 | 12 |
| cutoff run route | wrong | 9 | 12 |
| generous run route | wrong | 9 | 12 |
| hedge run route | wrong | 9 | 12 |

`CORE PASS level 5  ag_task2`

Unobserved part: Three unrecorded 2027 business-register quantities: (1) true active survival of uncanvassed and non-visible home/digital firms in the Commercial Court Register, (2) true duplicate status of 27,820 unkeyed cross-register candidate pairs lacking a national `FB_NR` key, and (3) 2027 return-to-active payroll outcomes among 22,400 year-end 2026 dormant payroll enterprises.
Instruments: `area_frame_canvass_2026.csv` observes only physically visible survivors (`direct` canvass scaling files 3,555 on GRAZ-ST); `commercial_court_register_2026.csv` retains silent exits indefinitely (raw register files >14,400 on Maintenance districts); `linkage_candidate_pairs_2026.csv` sees surname/sector/postal matches plus unused bank-BIC/birth-hash conflicts (`fellegi_sunter` files 7,042 on LEOB-MT); `dormant_payroll_pool_2026.csv` sees only paused 2026 payroll flags (zero-reactivation files 3,931 on LIEZ-EN).
Referee: None (no shipped file observes true active status of uncanvassed firms, ground-truth linkage labels on unkeyed pairs, or 2027 payroll reactivations); forcing rests on three native-unit 2026 falsification checks (`observes_target: False`): F1 young/old age-cohort canvass match RMSE (golden 3.52 pp vs rigorous 8.12 pp, cutoff 22.11 pp, direct 63.18 pp), F2 district x industrial-park unused conflict-marker RMSE (golden 0.85 pp vs cutoff 16.51 pp, rigorous 35.05 pp, direct 39.16 pp, over 52.06 pp), and F3 2022-2025 district x repeat-spell reactivation calibration RMSE (golden 1.12 pp vs cutoff 18.62 pp, rigorous 19.08 pp, direct 41.39 pp, over 54.07 pp); composite golden 1.00x vs rivals 14.12x to 42.52x.
Strongest standard route: Pooled regional visibility intercept + exponential attrition + independent Fellegi-Sunter linkage + pooled historical reactivation rate files GRAZ-ST 6,860 (wrong: Consolidation), LEOB-MT 7,042 (wrong: Maintenance), LIEZ-EN 7,887 (wrong: Maintenance), missing all three Expansion districts and failing F1-F3 by 20.20x.
Said out loud: (S1) Field canvass hit rates confound district visibility with age survival, still leaving 4 steps (bin register and canvass by district x age, fit district-specific visibility and Weibull shape/scale, divide out visibility, age cohorts a->a+1 and add 2027 incorporations); (S2) Correlated local surname/park frequencies inflate coincidental matches, still leaving 4 steps (measure verified FB_NR clerical typo rate, estimate unlinked distinct random conflict rates per district x park stratum, invert stratum conflict mixtures, sum keyed + unkeyed true duplicates); (S3) Dormant payroll firms reactivate heterogeneously, still leaving 4 steps (join 2022-2025 transitions with macro demand, fit logistic hazard on sector/prior spells/log duration/macro, score 2026 dormant pool on 2027 district macro outlook, sum expected returns).
Worth: S1 worth 3,520 enterprises on GRAZ-ST (14.7x family spread 239; band 11,040-11,490); S2 worth 4,350 enterprises on LEOB-MT (33.2x family spread 131; band 11,070-11,400); S3 worth 2,530 enterprises on LIEZ-EN (6.8x family spread 370; band 11,360-11,940).
Regimes: Each stump opens its own Expansion district (S1 opens GRAZ-ST, S2 opens LEOB-MT, S3 opens LIEZ-EN) while moving all 7 districts; over-corrections push Maintenance districts BRUC-MZ, WEIZ-OS, MURT-OB above 10,000 (and OVER_S1 pushes HART-FU above 7,000).
Sharp: S1 pooled visibility passes aggregate Styria canvass balance yet fails GRAZ-ST age-0 intercept (F1 8.12 vs 3.52 pp), right route fits per-district `(v_d, lambda_d, gamma_d)`, evidence in `area_frame_canvass_2026.csv`, visibility varies 0.44-0.80 across districts, owns `C1_surviving_registered_2027`; S2 Fellegi-Sunter & pooled conflict pass aggregate match counts yet fail industrial-park conflict rates (F2 16.51-35.05 vs 0.85 pp), right route inverts district x park conflict rates, evidence in `linkage_candidate_pairs_2026.csv` + `verified_fbnr_pairs_2026.csv` + `unlinked_distinct_pairs_2026.csv`, true dup share varies 0.14-0.80 across strata, owns `C2_true_duplicates_removed`; S3 pooled reactivation matches regional historical mean yet fails repeat-spell seasonal calibration (F3 19.08 vs 1.12 pp), right route fits multivariate longitudinal reactivation logit, evidence in `payroll_spell_transitions_2022_2025.csv` + `district_macro_outlook_2027.csv`, reactivation differs sharply by sector and prior spells, owns `C3_reactivated_enterprises_2027`.
Earns: Single stump lost alone earns 22/22/38 house rubric and 34/34/48 v4-ECF (all <= 50); two stumps lost (one fixed alone) earns 16/21/16 house and 23/27/23 v4-ECF (all <= 35); reflex, rigorous, cutoff, generous, and hedge all earn 9 house and 12 v4-ECF (<= 25); zero silent figures survive the reflex route.

## Stump factorial

Reflex route: Cleans all Layer 1 register mess, resolves district crosswalks and active snapshot versions, fits pooled regional visibility + exponential survival, independent Fellegi-Sunter linkage, and pooled historical reactivation rate; files GRAZ-ST 6,860 (Consolidation), LEOB-MT 7,042 (Maintenance), LIEZ-EN 7,887 (Maintenance), BRUC-MZ 7,879, MURT-OB 8,014, WEIZ-OS 8,210, HART-FU 4,890 -- misses all 3 Expansion districts and earns 12/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 District canvass visibility + Weibull age survival | stump | Pooled regional visibility intercept or raw canvass hit rate | L22, L28, N10 | GRAZ-ST drops 11,353 -> 7,829 (Expansion -> Maintenance); 34/100 v4-ECF | GRAZ-ST right, LEOB-MT & LIEZ-EN still wrong; rescues C1 only (23/100 v4-ECF) | no |
| S2 Stratified industrial-park conflict-marker dedup inversion | stump | Independent Fellegi-Sunter or pooled regional conflict rate | L08, L22, L38 | LEOB-MT drops 11,256 -> 6,906 (Expansion -> Consolidation); 34/100 v4-ECF | LEOB-MT right, GRAZ-ST & LIEZ-EN still wrong; rescues C2 only (27/100 v4-ECF) | no |
| S3 Longitudinal multi-factor dormant payroll reactivation | stump | Zero reactivation or pooled historical return rate | N33, L09, N02 | LIEZ-EN drops 11,475 -> 8,950 (Expansion -> Maintenance); 48/100 v4-ECF | LIEZ-EN right, GRAZ-ST & LEOB-MT still wrong; rescues C3 only (23/100 v4-ECF) | no |
| R1 Multi-register Layer 1 cleaning, crosswalks, superseded drafts | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct Expansion districts, producing 7 distinct wrong grant-tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| LIEZ-EN | +1,475 above 10,000 Expansion | 370 | 7,887 (wrong: Maintenance) | 3,931 (wrong: Consolidation) | S3 |
| GRAZ-ST | +1,353 above 10,000 Expansion | 239 | 6,860 (wrong: Consolidation) | 3,555 (wrong: Consolidation) | S1 |
| LEOB-MT | +1,256 above 10,000 Expansion | 131 | 7,042 (wrong: Maintenance) | 2,891 (wrong: Consolidation) | S2 |
| WEIZ-OS | +1,807 above 7,000 / -1,193 below 10,000 | 156 | 8,210 (right tier, wrong count) | 4,663 (wrong: Consolidation) | forced |
| BRUC-MZ | +1,712 above 7,000 / -1,288 below 10,000 | 66 | 7,879 (right tier, wrong count) | 4,303 (wrong: Consolidation) | forced |
| MURT-OB | +1,301 above 7,000 / -1,699 below 10,000 | 63 | 8,014 (right tier, wrong count) | 4,524 (wrong: Consolidation) | forced |
| HART-FU | -1,956 below 7,000 Consolidation | 113 | 4,890 (right tier, wrong count) | 2,444 (right tier, wrong count) | forced |

Direct route: Scales Commercial Court registrations by each district's raw area-frame canvass hit rate, deducts 100% of deterministic `(surname, sector, postal)` linkage candidates, and counts zero dormant payroll reactivations (`direct_asm` in `core.py`); misclassifies 6 of 7 districts (all 3 Expansion and all 3 Maintenance districts).

## Data provenance

Source: Generated synthetically from a deterministic Styrian enterprise-register statistical simulation (`ag_task2/generator/core.py` and `pack.py`, Seed 2022).
Behaves like the real thing: Simulates Austrian provincial statistical-register production matching Eurostat Statistical Business Register (SBR) dynamics: silent exits accumulating across 25 annual incorporation cohorts, urban home-office non-visibility in physical area canvassing, correlated surname/sector/industrial-park linkage collisions in regional trade zones, and seasonal Alpine tourism/construction payroll dormancy and repeat reactivation cycles.
Genuine patterns: (1) Monotonic incorporation-age survival decay modulated by district urban/rural field visibility; (2) Sharply elevated coincidental identifier collisions inside shared municipal industrial parks versus non-park zones; (3) Multi-year seasonal reactivation persistence among repeat-dormant Alpine tourism and construction enterprises sensitive to local demand.
Problems by process: Legacy municipal district codes (`ST-01`..`ST-07`) in Q1-Q2 trade-license extracts; superseded mid-year Commercial Court amendment snapshots requiring latest-version selection; mixed Austrian `DD.MM.YYYY` vs ISO `YYYY-MM-DD` date strings; historical column renames in 2022-2025 payroll spell archives.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 16 usable files + 3 unlabelled distractors spanning 3 formats (CSV, XLSX, PDF) across 7 districts, 102,600 Commercial Court records, 38,000+ area-frame canvass checks, 27,820 unkeyed linkage candidate pairs, 2,620 verified `FB_NR` pairs, 19,600 unlinked distinct pairs, 25,200 historical payroll transitions, and 22,400 year-end dormant payroll spells.

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> modeling -> validation -> synthesis
Question form: how many (asks how many active enterprises belong on each Styrian district's 2027 official register and which municipal grant tier each district falls into)
Nearest build: Nearest by driver TF-IDF is task26 v3 (0.03 cosine similarity); nearest by skeleton is task16 v4 (`severity none`). Differs in domain (`survey-research-official-statistics`), answer shape (`reconciled-table`), weight (`assembly`), decision type (`conformed_dataset`), and all three open lessons (`stopped_units_return`, `attrition_from_age_structure_of_survivors`, `coincidental_agreement_joint_frequencies`).

## Frontier check

Precedents: R2 uses L22, L28, N10; R3 uses L08, L22, L38; R4 uses N33, L09, N02; R5 uses L28; R6, R7, and R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Pooled visibility passes aggregate Styria canvass hit-rate totals yet fails GRAZ-ST age-0 intercept (F1 8.12 vs 3.52 pp); independent Fellegi-Sunter and pooled conflict rates pass regional match volumes yet fail district x industrial-park conflict rates (F2 16.51-35.05 vs 0.85 pp); pooled historical reactivation matches aggregate 2022-2025 return rate yet fails repeat-spell seasonal calibration (F3 19.08 vs 1.12 pp).
Assumption made false: Equal physical canvass visibility across urban digital and rural districts, statistical independence of surname/sector/postal-zone identifiers in industrial parks, and uniform/zero reactivation of stopped payroll firms are waved through by standard register ETL scripts; Styrian area-frame cohorts, unused bank-BIC/birth-hash conflict markers, and 2022-2025 spell histories refute all three simultaneously.
Forcing: Grant tier thresholds at 7,000 and 10,000 active enterprises; golden nearest margin to any line is 1,193 enterprises (WEIZ-OS 8,807 vs 10,000; LEOB-MT 11,256 vs 10,000 = +1,256; GRAZ-ST 11,353 vs 10,000 = +1,353; LIEZ-EN 11,475 vs 10,000 = +1,475), while widest honest-family spread is 370 (ratio >= 3.9x). Shortcuts land 442 to 7,109 enterprises on the wrong side of the lines; +/-20% perturbations on fitted survival hazard `lam`, unkeyed duplicate share `pi`, and reactivation propensity hold the exact 7-district grant tier call.
Noun swap: Nearest skeleton on file by `skeleton.py check` is `task16 v4` (`severity none`); swapping nouns carries over neither decision form (`reconciled_record_or_table` vs `pick_one_of_few_options`) nor mechanisms (0 overlap); PASS skeleton `ag_task2`.
Closed strategies: Deciding lessons (`stopped_units_return`, `attrition_from_age_structure_of_survivors`, `coincidental_agreement_joint_frequencies`) are all 100% OPEN with zero closed-card overlap across all 45 closed cards in `overused-strategies-2026-11-21.md`; nearest closed cards (`survivor_selected_sample`, `unit_identity_across_systems`) handle simple missing-exit weighting or key parsing, whereas S1-S3 jointly deconvolve field visibility from Weibull cohort survival, invert stratified conflict markers calibrated to verified clerical error, and model repeat-spell seasonal reactivation into a forward macro year.
Decisive steps: (1) S1 owns `C1_surviving_registered_2027` (72,128 enterprises, in `steiermark_register_conformation_2027.xlsx` and `steiermark_active_enterprise_register_2027.csv`, evidence in `commercial_court_register_2026.csv` + `area_frame_canvass_2026.csv`, 4 steps left once named); (2) S2 owns `C2_true_duplicates_removed` (15,899 enterprises, in `steiermark_register_conformation_2027.xlsx` and CSV, evidence in `linkage_candidate_pairs_2026.csv` + `verified_fbnr_pairs_2026.csv` + `unlinked_distinct_pairs_2026.csv`, 4 steps left once named); (3) S3 owns `C3_reactivated_enterprises_2027` (8,719 enterprises, in `steiermark_register_conformation_2027.xlsx` and CSV, evidence in `payroll_spell_transitions_2022_2025.csv` + `dormant_payroll_pool_2026.csv` + `district_macro_outlook_2027.csv`, 4 steps left once named). Independence lattice: drop S1 alone loses C1 & GRAZ-ST (34 v4-ECF); drop S2 alone loses C2 & LEOB-MT (34 v4-ECF); drop S3 alone loses C3 & LIEZ-EN (48 v4-ECF); drop any pair earns 23-27 v4-ECF; drop all three earns 12 v4-ECF.
Run routes: `generous` (partial raw register + zero unkeyed dedup + broad 8Q dormancy inclusion) files `(2, 2, 1, 2, 2, 2, 2)` pushing BRUC-MZ, WEIZ-OS, MURT-OB above 10,000 and HART-FU above 7,000 (12 v4-ECF); `calibrated` is `none` (no shipped file observes true uncanvassed survival, ground-truth unkeyed linkage labels, or 2027 payroll returns); `hedge` (20/80, 35/65, 50/50 blends of canvass-direct and golden) drops all 3 Expansion districts below 10,000 (12 v4-ECF); `cutoff` (raw canvass hit + pooled conflict + <=2Q dormancy cutoff, plus raw-register cutoff) files wrong calls on both sides of the lines (12 v4-ECF).
Validation handles: Matrix of all 16 usable files x 3 stumps: no single file or pair observes true active status of uncanvassed enterprises, ground-truth match flags on unkeyed pairs, or 2027 payroll reactivation outcomes (`no` across every target cell); every parameter is identified via native-unit 2026 falsification checks F1-F3 (`observes_target: False`).
Forward window: 2027 is never a restatement of 2026 register counts: existing incorporation cohorts age one full year (`a -> a+1`) plus scheduled 2027 new incorporations (`district_macro_outlook_2027.csv`), and dormant 2026 payroll enterprises reactivate under district-specific 2027 macro demand growth (`+1.25` in alpine LIEZ-EN vs `-0.25` in HART-FU), moving direct 2026 canvass-dedup counts (25,711) to 64,948 active enterprises.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active enterprise register identity | `N_surv - Delta_dup + R_react` vs ignoring dormant returners | Full 3-term identity per Standard Sec 2.0 | Standard STMK-REG-2027 Sec 2.0 explicitly pins all three terms |
| SF2 | Cohort aging for 2027 survivors | Evaluate survival at `age + 1` plus 2027 new incorporations vs 2026 age | `S_d(age + 1) + new_2027` | Standard STMK-REG-2027 Sec 2.1 pins 2027 cohort aging and scheduled entries |
| SF3 | Canvass age-0 visibility anchor | `S_d(0) = 1.0` so `p_obs(d, 0) = v_d` vs assuming `v_d = 1` | Jointly fitted `(v_d, lambda_d, gamma_d)` | `v_d = 1` refuted by F1 (63.18 vs 3.52 pp) |
| SF4 | Verified `FB_NR` clerical typo rate | Measure `eps_typo` empirically from `verified_fbnr_pairs_2026.csv` vs assuming `eps = 0` | Empirically measured `eps_hat` | `same call` (+/-0.5pp typo variants in battery hold call & tight band) |
| SF5 | Conflict-marker stratification | Stratify by `district x park_zone` vs single regional rate | District x `PARK`/`NON_PARK` strata | Regional pooling refuted by F2 (16.51 vs 0.85 pp) |
| SF6 | Unlinked random conflict baseline | Empirical district x stratum `c_rand` from `unlinked_distinct_pairs_2026.csv` vs global constant | District x stratum empirical `c_rand` | Standard Sec 2.2 + `unlinked_distinct_pairs_2026.csv` |
| SF7 | Verified `FB_NR` duplicates inclusion | Include verified keyed duplicates alongside unkeyed expected duplicates | Keyed + unkeyed expected true duplicates | Standard STMK-REG-2027 Sec 2.2 explicitly includes both |
| SF8 | Dormancy duration functional form | `log(1 + dorm_q)` vs `sqrt(dorm_q)` in logistic reactivation model | `log(1 + dorm_q)` | `same call` (both in 15-variant battery, identical call & tight band) |
| SF9 | Reactivation link function | Logistic vs complementary log-log (`cloglog`) | Logistic MLE | `same call` (both in 15-variant battery, identical call & tight band) |
| SF10 | Superseded Q2 Commercial Court drafts | Keep only `2026-12-31` `ACTIVE` snapshot vs all rows | Latest `ACTIVE` snapshot | Standard STMK-REG-2027 Sec 3.1 pins year-end active filings |
| SF11 | Legacy district code crosswalk | Map `ST-01`..`ST-07` to canonical codes via `district_code_crosswalk.csv` | Canonical 7-district codes | Explicit crosswalk table in `target/` |
| SF12 | Grant tier boundary inequality | Inclusive lower bounds `>= 10,000` Expansion, `[7,000, 10,000)` Maintenance | Inclusive lower bounds | Standard Sec 4.1 (`same call`: nearest district is 1,193 from any line) |
| SF13 | Rounding of expected counts | Round district expected counts to nearest integer in CSV after full-precision summation | Full precision in model, rounded display in CSV | `same call` (< 1 enterprise rounding difference vs > 1,190 margin) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Municipal Grant Tier thresholds | 7,000 / 10,000 active enterprises | `steiermark_register_standard_2027.pdf` Section 4.1 |
| Register identity | `E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}` | `steiermark_register_standard_2027.pdf` Section 2.0 |
| 2027 new incorporations & macro demand index | Per-district table | `district_macro_outlook_2027.xlsx` |
| Verified `FB_NR` clerical conflict rate `eps_hat` | Estimated blindly from `verified_fbnr_pairs_2026.csv` | Empirical data ratio (family +/-0.5pp spread <= 156) |
| Unlinked distinct random conflict rate `c_rand` | Estimated blindly per district x park stratum | `unlinked_distinct_pairs_2026.csv` |
| S1 visibility & Weibull `(v_d, lambda_d, gamma_d)` | Estimated blindly per district | Fitted from `area_frame_canvass_2026.csv` (family spread <= 239) |
| S2 stratum true-duplicate shares `pi_{d,s}` | Inverted blindly per district x park stratum | `linkage_candidate_pairs_2026.csv` (family spread <= 131) |
| S3 reactivation logistic coefficients `beta` | Estimated blindly by MLE on 2022-2025 transitions | `payroll_spell_transitions_2022_2025.csv` (family spread <= 370) |

Variant battery: 15 variants of every modelled transport were run across S1 (Huber, Cauchy, unweighted, Binomial MLE, 85% age subsample), S2 (Jeffreys Bayes, 3% and 6% empirical-Bayes shrinkage, +/-0.5pp typo bounds), S3 (L2 regularization, sqrt duration, cloglog link, 85% spell subsample), and joint robust S1+S2+S3; every variant files the same call inside tight bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Styrian statistical districts listed in `district_macro_outlook_2027.xlsx` (Standard Sec 1.1). |
| 2 | Outcome unit: official active enterprise counts (integers for filing, full precision internally). |
| 3 | Time window: 2026 administrative frames (with 2022-2025 payroll history), projected to 2027 as-of `2027-01-18`. |
| 4 | Register identity: `E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}` (Standard Sec 2.0). |
| 5 | Cohort age range: incorporation ages `0..24` years in 2026, aged `a -> a+1` for 2027 survival plus `new_2027` entries. |
| 6 | Canvass visibility: district-specific `v_d` estimated jointly with survival anchored at `S_d(0) = 1.0`. |
| 7 | Keyed duplicates: all verified `FB_NR` cross-register matches deducted at 100% (`verified_fbnr_pairs_2026.csv`). |
| 8 | Unkeyed duplicates: candidate pairs stratified by `district x park_zone` (`PARK` vs `NON_PARK`), inverted via unused conflict marker. |
| 9 | Clerical typo rate: estimated directly from conflict rate among verified `FB_NR` duplicate pairs. |
| 10 | Random conflict baseline: estimated directly from `unlinked_distinct_pairs_2026.csv` per district x park stratum. |
| 11 | Dormant reactivation scope: all year-end 2026 dormant payroll enterprises in `dormant_payroll_pool_2026.csv`. |
| 12 | Reactivation training history: 2022-2025 dormant-to-next-year transitions in `payroll_spell_transitions_2022_2025.csv`. |
| 13 | Macro outlook link: join `macro_growth_index` by district x target year (`district_macro_outlook_2027.xlsx`). |
| 14 | Grant tier lines: Expansion `>= 10,000`, Maintenance `7,000 to < 10,000`, Consolidation `< 7,000` (Standard Sec 4.1). |
| 15 | Legacy crosswalk: resolve `ST-01`..`ST-07` via `district_code_crosswalk.csv`. |
| 16 | Superseded records: retain only `record_status = ACTIVE` (`2026-12-31`) in Commercial Court and Trade License registers. |
| 17 | Date normalization: parse both Austrian `DD.MM.YYYY` and ISO `YYYY-MM-DD` strings uniformly. |
| 18 | Distractor exclusion: municipal tourism bed-nights, property tax receipts, and commercial vehicle registrations sit outside Standard STMK-REG-2027. |
| 19 | Component independence: C1 = sum `N_surv`, C2 = sum `Delta_dup`, C3 = sum `R_react` across all 7 districts. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 15-variant band and files the exact same call. |
| 21 | Deliverables: `steiermark_active_enterprise_register_2027.csv`, `steiermark_register_conformation_2027.xlsx`, `steiermark_grant_tier_briefing_2027.pptx`. |
| 22 | Display rounding: integer active counts in CSV upload per Standard Section 5 (never dictated in `prompt.txt`). |

## Literal reader

A reader executing Standard STMK-REG-2027 literally computes `E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}` across all 7 Styrian districts, checks each against `[7,000, 10,000]`, reports C1, C2, C3 and regional subtotals, and populates the CSV, workbook, and briefing deck. Because the standard specifies the WHAT without naming any statistical estimator, the literal reader still faces all three analytical modeling judgments (S1-S3) and reaches the golden call only by validating against F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking how many active enterprises belong on each Styrian district's 2027 official register and which grant tier (expansion, maintenance, consolidation) each district falls into, (2) the workbook with tier assignments, district counts with ranges, regional totals, chart, and reconciliation tabs, and (3) the district CSV upload and brief slide deck leading with the call. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Landesamt Steiermark-Nord (Graz/Styria, Austria, EUR), 7 districts (`GRAZ-ST`, `LEOB-MT`, `BRUC-MZ`, `MURT-OB`, `LIEZ-EN`, `WEIZ-OS`, `HART-FU`), as-of `2027-01-18`, exact `core.py` Seed 2022 arrays and dials (`TIER_LINES=[7000, 10000]`, `AGES=0..24`, 4 sectors, `PARK`/`NON_PARK` zones).
Frozen: All `core.py` generating parameters, Seed 2022 arrays, blind estimators (`fit_s1_golden`, `fit_s2_golden`, `fit_s3_golden`), 15-variant battery, falsification F1-F3, and `figures.json` targets (`LIEZ-EN 11,475`, `GRAZ-ST 11,353`, `LEOB-MT 11,256`, `WEIZ-OS 8,807`, `BRUC-MZ 8,712`, `MURT-OB 8,301`, `HART-FU 5,044`, `C1 72,128`, `C2 15,899`, `C3 8,719`, `Total 64,948`).
Files: 13 usable data/doc files + 3 unlabelled distractors in `target/`: (1) `steiermark_register_standard_2027.pdf` (Standard STMK-REG-2027 via `officepdf.py`); (2) `styria_enterprise_register_brief_2026.pdf` (context published-series note via `officepdf.py`); (3) `commercial_court_register_2026.csv` (~106,000 rows including 102,600 active + ~7,400 superseded Q2 amendment drafts -> >20,000 rows!); (4) `area_frame_canvass_2026.csv` (~39,000 physical block canvass inspection records -> second >20,000 row CSV!); (5) `linkage_candidate_pairs_2026.csv` (27,820 unkeyed candidate pairs with `park_zone`, `fs_indep_score`, and unused `bank_bic_birth_conflict` marker!); (6) `verified_fbnr_pairs_2026.csv` (2,620 verified national-ID duplicate pairs carrying clerical `bank_bic_birth_conflict` rate); (7) `unlinked_distinct_pairs_2026.csv` (19,600 unlinked distinct enterprise pairs per district x park stratum measuring random conflict baseline); (8) `payroll_spell_transitions_2022_2025.csv` (25,200 historical dormant-to-next-year spell outcomes); (9) `dormant_payroll_pool_2026.csv` (22,400 year-end 2026 dormant payroll enterprises); (10) `district_code_crosswalk.csv` (legacy `ST-01`..`ST-07` mappings); (11) `district_macro_outlook_2027.xlsx` (2022-2027 district macro demand index, 2027 projected new incorporations, grant tier lines via `postprocess.normalize_ooxml`); (12) `municipal_trade_license_summary_2026.csv` (published raw district license totals); plus 3 unlabelled distractors (`styria_tourism_bednights_2026.csv`, `municipal_property_tax_receipts_2026.xlsx`, `commercial_vehicle_fleet_report_2026.pdf`).
Never filed: Never mention visibility-intercept trap, Weibull exponent, Fellegi-Sunter failure, conflict-marker inversion formula, reactivation logit coefficients, or golden counts anywhere in `target/` or `prompt.txt`.
Goldens: `steiermark_active_enterprise_register_2027.csv`, `steiermark_register_conformation_2027.xlsx` (live Excel formulas + comparison bar chart + 7 tabs), and `steiermark_grant_tier_briefing_2027.pptx` (5-slide executive deck with embedded chart & native tables via `postprocess.normalize_pptx`).
Free: Authentic Austrian enterprise names, postal codes, Layer 1 formatting details, distractor details, and executive slide/workbook styling.

## Tried and rejected

- Initial `direct` route using raw unadjusted Commercial Court registrations allowed S1 silent-exit overcount to cancel S2 over-deduplication on LEOB-MT and S3 omitted reactivations on LIEZ-EN; aligning `direct` to raw canvass-scaled active counts (keeping raw register as `cutoff:raw_reg`) broke the cancellation cleanly.
- Including a fixed increasing-hazard Gompertz variant on decreasing-hazard GRAZ-ST widened its band to 1,150; using Cauchy robust Weibull tightened GRAZ-ST spread to 239 (S1 worth/spread 14.7x).
