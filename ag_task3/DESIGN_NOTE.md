# ag_task3: Otago & Southland Public Health Directorate Winter 2027 Respiratory Surveillance & Intervention Tier Classification

## Draw

Subdomain: Disease Surveillance & Outbreak Anomaly Detection
Analysis type: Anomaly Detection
Answer shape: A flagged set of anomalous catchments with peak incidence projections and validation record
Weight: Hard-to-measure: reconstructing three unobservable epidemiological incidence streams (blind tripartite swab accuracy, storm-diluted fecal shedding deconvolution, and transfer-aliquot-linked regional serology calibration) across southern New Zealand; differs from recent builds (ag_task1 validation, ag_task2 assembly).
Data-native sentence: Clinical swabs span imperfect assays without gold-standard labels, municipal wastewater RNA convolves multi-day shedding under nonlinear storm-water dilution, and regional DBS serology laboratories drift in slope and offset so no single raw indicator identifies outbreak catchments.
People: Andrew Enright, Hamish Godfrey, Tessa Carter, Steven Kennedy, Paul Doyle, Maddison Russell

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Three imperfect clinic swab platforms with zero truth column (`noisy_label_information`) | L22, L28, N10: raw positivity or pooled-platform Rogan-Gladen recovers clinical prevalence equally across rapid-antigen and sentinel PCR mixes | `tripartite_paired_swabs_2026.csv` 8-cell tripartite concordance vs `clinical_swab_register_2026.csv` platform mixes | none | kept |
| S2 Multi-day biological fecal shedding convolved under nonlinear storm-water pipe infiltration (`served_state_outlives_source_failure`) | L08, L22, L38: raw wastewater RNA or linear flow-ratio averages measure incident subclinical shedding across dry and wet alpine catchments | `wastewater_daily_surveillance_2026.csv` wet-weather inflow vs log-RNA curvature and 11-day post-wave shedding tails | none | kept |
| S3 Regional DBS IgG serology labs drifting in both slope and offset (`local_standards_linked_by_shared_raters`) | N33, L09, N02: raw lab assay cutoffs or additive lab-mean offsets calibrate regional IgG readings at the 1.65 IU/mL reference cutoff | `interlab_transfer_aliquots_2026.csv` 36 blinded transfer aliquots across [0.15, 1.85] IU/mL vs `serology_dbs_survey_2026.csv` | none | kept |
| S4 Regional clinic holiday testing-day drop adjustment | N01: holiday clinic hours shift single-week swab volume | `clinic_testing_summary_2026.csv` | 9, 13, 15 (minor impact, no own open catchment) | dropped |

## Deep reasoning

Task type: disease-surveillance-outbreak-anomaly-detection (Anomaly Detection)
Domain test: Every decisive quantity is a public-health infectious-disease surveillance calculation: recovering sensitivity and specificity of three respiratory diagnostic platforms via blind Hui-Walter/Dawid-Skene latent-class EM on tripartite paired swabs, estimating nonlinear storm-water pipe infiltration dilution and deconvolving an 11-day biological fecal viral shedding kernel on daily municipal wastewater readings, and harmonizing drifting regional dried-blood-spot IgG optical densities onto a National Reference IU/mL scale through blinded inter-laboratory transfer aliquots.
Swap: Replacing southern New Zealand health catchments, clinical respiratory swabs, fecal viral shedding kernels, and IgG serology aliquots with retail stores, unit sales, shipping containers, and invoices destroys every epidemiological model (latent-class diagnostic accuracy, storm-diluted biological shedding deconvolution, and ELISA optical-density transfer calibration).
Where the weight sits: Reconstructing three partially observed epidemiological incidence streams without ground-truth labels and validating every sub-model against native-unit 2026 surveillance diagnostics (F1 tripartite 8-cell concordance, F2 wet-weather wastewater consistency, F3 high-titer aliquot calibration) before assigning winter 2027 intervention tiers.
Layer 1: Mixed NZ `DD/MM/YYYY` vs ISO `YYYY-MM-DD` collection dates, legacy District Health Board catchment codes (`OT-01`..`SL-07` crosswalk), superseded interim swab/serology batch records (`record_status = FINAL`), and `copies/mL` vs `copies/L` wastewater plant unit drift; none decides any catchment tier alone.
Not one thing: Even if a run perfectly reconstructs S1 (blind tripartite EM + platform-aware inversion, worth 17.7/100k on QUEE-03), it still misclassifies FIOR-07 (S2) and CLUT-05 (S3), misses C2 and C3, and loses all 7 catchment incidence projections, scoring 32/100 under v4-ECF.
One-fact test: Telling a run that the three diagnostic platforms have unequal sensitivity and specificity (S1) rescues only R2 / `C1_clinical_incidence` alone (1 of 8 results) and still leaves 4 dependent modeling steps (fitting tripartite EM, inverting platform-weighted catchment prevalence, projecting 2027 swab rates, and integrating S2 and S3); every coded one-fact shortcut fails both the tier call and its own component.
Not semantics: Reading every clause of Standard OSPH-SURV-2027, every catchment code, and every test readout literally still leaves the hurried analyst computing raw positivity or pooled-platform Rogan-Gladen (S1), raw RNA or linear flow-ratio averages (S2), and raw IgG cutoffs or additive lab-mean offsets (S3), misclassifying all three Outbreak Alert catchments.
Not rule application: Standard OSPH-SURV-2027 defines the additive three-stream incidence identity `I_c = M_{c,clin,2027} + W_{c,ww,2027} + U_{c,sero,2027}`, the intervention thresholds (60.0 and 95.0/100k), and summary reporting lines while prescribing zero latent-class EM solver, deconvolution regularizer, or laboratory calibration model.
Estimand: Standard OSPH-SURV-2027 (`osph_surveillance_standard_2027.pdf`, Sections 2.0-2.3 and 4.1) pins the population (all 7 Otago-Southland catchments and fixed resident populations), outcome (Peak Winter 2027 weekly true incident respiratory cases per 100,000 residents and three regional population-weighted components), window (180-day 2026 surveillance records projected to winter 2027), unit (cases per 100,000 residents), and thresholds (60.0 and 95.0).
No decoy: No shipped document states a wrong catchment rate, endorses a shortcut method, or carries a planted defect; every swab register, wastewater log, and transfer-aliquot table reflects one coherent southern New Zealand surveillance network.
No replay: No 2027 incidence projection copies a published 2026 headline number; every 2027 rate combines estimated latent clinical prevalence, deconvolved subclinical shedding, and calibrated serology with 2027 catchment outlook parameters.
Pinned: Across 15 blind cross-specification variants (Dirichlet MAP EM, variance-weighted Rogan-Gladen, tripartite stratum subsamples, Tikhonov lambda sweep, parametric Gamma kernel, Huber dilution loss, wet-day subsamples, OLS/Huber/Theil-Sen/log-scale affine serology calibration, aliquot subsamples, and joint combinations), every variant files the identical 7-catchment tier call inside tight bands, while every rival fails native-unit 2026 falsification F1-F3 by 6.20x to 16.06x.
Run forecast: Runs are expected to lose R2 via method shortcut (raw swab positivity or pooled-platform Rogan-Gladen mispricing antigen-heavy QUEE-03), R3 via method shortcut / dismissed own evidence (raw RNA or linear flow-ratio scaling mispricing alpine FIOR-07), R4 via method shortcut / dismissed own evidence (raw IgG cutoff or additive lab-mean offset mispricing slope-compressed CLUT-05), and R5-R8 via unfinished chain into all 7 catchments.
Strategy label: WORKS IN FORM (multi-instrument epidemiological surveillance reconstruction validated on native-unit 2026 concordance, wet-weather RNA, and transfer-aliquot residuals)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`who`, `when`, `against`) opening three distinct Outbreak Alert catchments (QUEE-03, FIOR-07, CLUT-05) with 7 distinct wrong tier calls across the lattice (and 3 distinct wrong calls across single-stump drops).
Lesson: A model learns to reconstruct latent respiratory incidence without truth labels via tripartite latent-class EM, joint nonlinear dilution-exponent estimation and biological shedding deconvolution, and affine inter-laboratory calibration via blinded transfer aliquots; no build on file combines these three open lessons in epidemiology.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 Otago-Southland clinical swab (29,400 FINAL rows), tripartite paired swab (4,500 rows), daily wastewater (1,260 rows), and DBS serology (21,000+ rows + 36 transfer aliquots) registers | assembly-reconciliation | Standard OSPH-SURV-2027 and catchment crosswalk | exact control totals | method shortcut: leaves legacy DHB codes, `copies/mL` units, or superseded interim amendments unfiltered | - | Step-by-Step |
| R2 | Regional Population-Weighted Clinical Incidence (C1 = 40.84/100k) and catchment clinical rates via blind Hui-Walter tripartite EM + platform-aware inversion | missingness-measurement | Standard OSPH-SURV-2027 Sec 2.1 + 15-variant battery | 39.33 to 41.31 /100k | method shortcut (L22, L28, N10): raw positivity or pooled-platform Rogan-Gladen, dropping QUEE-03 below 95.0 | R1 | Component 1 |
| R3 | Regional Population-Weighted Subclinical Wastewater Incidence (C2 = 26.96/100k) via nonlinear storm-water dilution fit + regularized 11-day shedding deconvolution | modeling | Standard OSPH-SURV-2027 Sec 2.2 + 15-variant battery | 26.91 to 27.22 /100k | method shortcut (L08, L22, L38): raw RNA or linear flow-ratio averages, dropping FIOR-07 below 95.0 | R1 | Component 2 |
| R4 | Regional Population-Weighted Unreported Serology Incidence (C3 = 16.15/100k) via affine inter-lab transfer-aliquot calibration | modeling | Standard OSPH-SURV-2027 Sec 2.3 + 15-variant battery | 15.95 to 16.29 /100k | dismissed own evidence (N33, L09, N02): raw IgG cutoff or additive lab-mean offset, dropping CLUT-05 below 95.0 | R1 | Component 3 |
| R5 | 2026 Native-Unit Surveillance Falsification Diagnostics (F1 tripartite 8-cell RMSE, F2 wet-day wastewater RMSE, F3 high-titer aliquot RMSE; composite 1.00x vs rivals 6.20x-16.06x) | validation | 2026 tripartite cells, wet-inflow days, high-titer transfer aliquots | 0.0 to 1.8x composite | self-confirming check (L28): validates only dry-day means or aggregate positivity without wet days or high-titer aliquots | R2, R3, R4 | Step-by-Step |
| R6 | Catchment Peak Winter 2027 True Incident Rates (CLUT-05 108.5, FIOR-07 107.9, QUEE-03 107.6, INVE-02 79.1, DUNE-01 76.9, OAMA-04 75.9, GORE-06 42.0 /100k) | synthesis | Standard OSPH-SURV-2027 Sec 2.0 + 15-variant battery | per-catchment bands in Stump core | unfinished chain (L11, L32, L63): compounds S1-S3 biases into all 7 catchment rates | R2, R3, R4, R5 | Ask 1 |
| R7 | Regional Network & Alert-Group Surveillance Totals (Regional Mean 83.95/100k, Alert-Group Mean 108.0/100k, Total Weekly Community Cases 261.1) | synthesis | Standard OSPH-SURV-2027 Sec 2.0 & 5.1 + 15-variant battery | Regional 82.42-84.51; Cases 256.3-262.8 | unfinished chain (L11, L32, L63): understates weekly community burden by >45 cases/week | R2, R3, R4, R6 | Ask 2 |
| R8 | Winter 2027 Intervention Tier Designations (Outbreak Alert: CLUT-05, FIOR-07, QUEE-03; Elevated Watch: INVE-02, DUNE-01, OAMA-04; Baseline: GORE-06) | synthesis | Standard OSPH-SURV-2027 Sec 4.1 (60.0 / 95.0 lines) | exact tier set | unfinished chain (L11, L32, L63): misses all three Outbreak Alert catchments | R6, R7 | Recommendation |

Carry-forward: 8 of 9 non-ECF ask figures (89%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_clinical_incidence` (40.84), S2 owns `C2_wastewater_incidence` (26.96), and S3 owns `C3_serology_incidence` (16.15).

## Hidden factor record

No hidden factor: every observation mechanism (tripartite multi-platform swab concordance, storm-water infiltration and multi-day fecal shedding, and regional DBS IgG laboratory calibration via transfer aliquots) spans all seven Otago-Southland catchments as routine surveillance infrastructure; nothing is planted in deciding catchments only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-stream surveillance registers | Missed | Right | Right |
| R2 Regional clinical incidence (C1, S1) | Missed | Missed | Right |
| R3 Regional wastewater shedding incidence (C2, S2) | Missed | Missed | Right |
| R4 Regional serology incidence (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 surveillance falsification | Missed | Missed | Right |
| R6 Catchment 2027 peak incidence rates | Missed | Missed | Right |
| R7 Regional mean incidence & weekly cases | Missed | Missed | Right |
| R8 Winter 2027 catchment intervention tiers | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Symptomatic clinic swabs span three imperfect platforms whose sensitivity and specificity are identified by tripartite paired swabs; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.3 (careful but hurried reflex route earns 22.3/100 on effort.py's house rubric with R1 right and R2-R8 missed, 12/100 on corelib's v4-ECF rubric; losing any single stump alone earns 34-43/100 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task3/generator/core.py` (Seed 3033, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| CLUT-05 | 60/95 | 108.5 | 0.982 | 73.91 | 41.11 | 73.91 | S3 |
| DUNE-01 | 60/95 | 76.93 | 1.01 | 83.96 | 69.51 | 83.96 | forced |
| FIOR-07 | 60/95 | 107.9 | 0.977 | 87.22 | 48.77 | 87.22 | S2 |
| GORE-06 | 60/95 | 42.00 | 0.791 | 33.79 | 22.90 | 33.79 | forced |
| INVE-02 | 60/95 | 79.13 | 1.15 | 72.30 | 50.49 | 72.30 | forced |
| OAMA-04 | 60/95 | 75.87 | 1.06 | 64.16 | 43.74 | 64.16 | forced |
| QUEE-03 | 60/95 | 107.6 | 1.93 | 90.07 | 72.66 | 90.07 | S1 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_clinical_incidence | components | no | 40.84 | 39.33 to 41.31 | moves | - | - | lost |
| C2_wastewater_incidence | components | no | 26.96 | 26.91 to 27.22 | - | moves | - | lost |
| C3_serology_incidence | components | no | 16.15 | 15.95 to 16.29 | - | - | moves | lost |
| A_DUNE_01 | asks | no | 76.93 | 75.57 to 77.63 | moves | moves | moves | lost |
| A_INVE_02 | asks | no | 79.13 | 77.62 to 79.77 | moves | moves | moves | lost |
| A_QUEE_03 | asks | no | 107.6 | 105.0 to 109.0 | flips | - | - | lost |
| A_OAMA_04 | asks | no | 75.87 | 74.46 to 76.56 | moves | moves | moves | lost |
| A_CLUT_05 | asks | no | 108.5 | 107.2 to 109.1 | moves | - | flips | lost |
| A_GORE_06 | asks | no | 42.00 | 40.95 to 42.48 | moves | moves | moves | lost |
| A_FIOR_07 | asks | no | 107.9 | 106.5 to 108.7 | moves | flips | moves | lost |
| A_alert_mean_incidence | asks | no | 108.0 | 106.3 to 108.7 | moves | moves | moves | lost |
| A_weekly_community_cases | asks | no | 261.1 | 256.3 to 262.8 | moves | moves | moves | lost |
| A_regional_mean_incidence | asks | yes | 83.95 | 82.42 to 84.51 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 34 |
| S2 lost alone | wrong | 33 | 43 |
| S3 lost alone | wrong | 28 | 39 |
| S1 fixed alone | wrong | 26 | 32 |
| S2 fixed alone | wrong | 32 | 32 |
| S3 fixed alone | wrong | 32 | 32 |
| reflex route (every stump lost) | wrong | 9 | 12 |
| rigorous standard route | wrong | 9 | 12 |
| cutoff run route | wrong | 9 | 12 |
| generous run route | wrong | 9 | 12 |
| hedge run route | wrong | 9 | 12 |

`CORE PASS level 5  ag_task3`

Unobserved part: Three unrecorded 2027 epidemiological quantities: (1) true infection status behind imperfect rapid-antigen/multiplex/sentinel clinic swab results, (2) latent daily subclinical viral shedding incidence hidden inside storm-diluted, kernel-convolved municipal wastewater RNA readings, and (3) national-reference IgG titers of community blood-spot specimens processed at drifting regional laboratories.
Instruments: `clinical_swab_register_2026.csv` records noisy binary swab outcomes across three platforms (`direct` positivity files 72.66 on QUEE-03); `wastewater_daily_surveillance_2026.csv` records storm-diluted, 11-day shedding-convolved RNA (`direct` raw RNA files 48.77 on FIOR-07); `serology_dbs_survey_2026.csv` records raw lab-local optical densities (`direct` cutoff files 41.11 on CLUT-05).
Referee: None (no shipped file carries gold-standard swab diagnoses, true daily incident shedding, or national-reference IgG titers on catchment residents); forcing rests on three native-unit 2026 falsification checks (`observes_target: False`): F1 tripartite paired-swab 8-cell joint concordance RMSE, F2 wet-weather daily wastewater log-concentration consistency RMSE, and F3 high-titer inter-laboratory transfer-aliquot calibration RMSE; composite golden 1.00x vs rigorous 6.20x, cutoff 10.8x, direct 14.8x, over_all 16.1x.
Strongest standard route: Pooled-platform Rogan-Gladen swab inversion + linear flow-ratio wastewater scaling + additive lab-mean serology offset files QUEE-03 90.07, FIOR-07 87.22, CLUT-05 73.91, missing all three Outbreak Alert catchments and failing F1-F3 by 6.20x.
Said out loud: (S1) Three diagnostic swab platforms differ in Se and Sp, leaving 4 steps (fit Hui-Walter latent-class EM on tripartite swabs, invert catchment prevalence by platform mix, apply 2027 swab rates, aggregate population-weighted C1); (S2) Wastewater RNA convolves 11-day fecal shedding under nonlinear storm-water infiltration, leaving 4 steps (estimate dilution exponent gamma_dil jointly with shedding kernel, deconvolve daily catchment incidence via Tikhonov regularization, project peak winter 2027 wet-inflow load, aggregate C2); (S3) Regional IgG labs drift in both slope and offset, leaving 4 steps (fit affine calibration per lab on 36 blinded transfer aliquots, invert community DBS specimens onto reference IU/mL scale, evaluate seropositivity above 1.65 IU/mL, aggregate C3).
Worth: S1 worth 17.7/100k on QUEE-03 (9.2x family spread 1.93; band 105.0-109.0); S2 worth 21.2/100k on FIOR-07 (21.7x family spread 0.977; band 106.5-108.7); S3 worth 37.1/100k on CLUT-05 (37.8x family spread 0.982; band 107.2-109.1).
Regimes: Each stump opens its own Outbreak Alert catchment (S1 opens QUEE-03, S2 opens FIOR-07, S3 opens CLUT-05); over-corrections push Elevated Watch catchments DUNE-01, INVE-02, and OAMA-04 above 95.0/100k.
Sharp: S1 pooled Rogan-Gladen matches regional swab volume yet fails tripartite 8-cell concordance and rapid-antigen-heavy QUEE-03, right route runs tripartite EM + platform-specific inversion, owns `C1_clinical_incidence`; S2 linear flow-ratio matches dry-weather means yet fails wet-weather pipe dilution and post-wave shedding tails, right route estimates nonlinear dilution exponent and deconvolves 11-day shedding kernel, owns `C2_wastewater_incidence`; S3 additive lab-mean offset matches panel midpoint yet fails high-titer `1.65 IU/mL` cutoff where slope compression dominates, right route fits affine `(a_L, b_L)` per lab via transfer aliquots, owns `C3_serology_incidence`.
Earns: Single stump lost alone earns 22/33/28 house and 34/43/39 v4-ECF (all <= 50); two stumps lost earns 26/32/32 house and 32/32/32 v4-ECF (all <= 35); reflex, rigorous, cutoff, generous, and hedge all earn 9 house and 12 v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 surveillance extracts, maps legacy DHB codes, drops superseded interim amendments, then applies pooled-platform Rogan-Gladen (S1), linear flow-ratio scaling (S2), and additive lab-mean serology offset (S3); files QUEE-03 90.07, FIOR-07 87.22, CLUT-05 73.91 -- misses all three Outbreak Alert catchments and earns 12/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Blind Hui-Walter tripartite swab EM & platform-aware inversion | stump | Raw positivity or pooled-platform Rogan-Gladen | L22, L28, N10 | QUEE-03 drops 107.6 -> 89.9 (Alert -> Watch); 34/100 v4-ECF | QUEE-03 right, FIOR-07 & CLUT-05 still wrong; rescues C1 only (32/100 v4-ECF) | no |
| S2 Nonlinear storm-water dilution & 11-day shedding deconvolution | stump | Raw RNA or linear flow-ratio average | L08, L22, L38 | FIOR-07 drops 107.9 -> 86.7 (Alert -> Watch); 43/100 v4-ECF | FIOR-07 right, QUEE-03 & CLUT-05 still wrong; rescues C2 only (32/100 v4-ECF) | no |
| S3 Affine inter-lab transfer-aliquot DBS IgG calibration | stump | Raw IgG cutoff or additive lab-mean offset | N33, L09, N02 | CLUT-05 drops 108.5 -> 71.4 (Alert -> Watch); 39/100 v4-ECF | CLUT-05 right, QUEE-03 & FIOR-07 still wrong; rescues C3 only (32/100 v4-ECF) | no |
| R1 Surveillance Layer 1 cleaning, legacy DHB crosswalks, unit fixes | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct Outbreak Alert catchments, producing 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| CLUT-05 | +13.5 above 95.0 Alert | 0.982 | 73.91 (wrong: Watch) | 41.11 (wrong: Baseline) | S3 |
| FIOR-07 | +12.9 above 95.0 Alert | 0.977 | 87.22 (wrong: Watch) | 48.77 (wrong: Baseline) | S2 |
| QUEE-03 | +12.6 above 95.0 Alert | 1.93 | 90.07 (wrong: Watch) | 72.66 (wrong: Watch) | S1 |
| INVE-02 | +19.1 above 60 / -15.9 below 95 | 1.15 | 72.30 (right tier, wrong rate) | 50.49 (wrong: Baseline) | forced |
| DUNE-01 | +16.9 above 60 / -18.1 below 95 | 1.01 | 83.96 (right tier, wrong rate) | 69.51 (right tier, wrong rate) | forced |
| OAMA-04 | +15.9 above 60 / -19.1 below 95 | 1.06 | 64.16 (right tier, wrong rate) | 43.74 (wrong: Baseline) | forced |
| GORE-06 | -18.0 below 60.0 Baseline | 0.791 | 33.79 (right tier, wrong rate) | 22.90 (right tier, wrong rate) | forced |

Direct route: Uses raw clinic swab positivity, raw wastewater viral RNA concentration, and raw regional lab IgG positivity (`direct_asm` in `core.py`); misclassifies 5 of 7 catchments (all 3 Alert catchments plus INVE-02 and OAMA-04).

## Data provenance

Source: Generated synthetically from a deterministic Otago-Southland respiratory surveillance simulator (`ag_task3/generator/core.py` and `pack.py`, Seed 3033).
Behaves like the real thing: Simulates regional New Zealand respiratory surveillance matching ESR wastewater and clinical virology networks: imperfect multi-platform clinical diagnostics, storm-water pipe infiltration diluting fecal viral shedding over an 11-day biological tail, and drifting regional DBS serology ELISA optical densities harmonized via blinded inter-laboratory transfer panels.
Genuine patterns: (1) Consistent 8-cell tripartite concordance across prevalence strata identifying platform Se/Sp without truth labels; (2) Power-law storm-water dilution and 11-day asymmetric shedding lag across 180 daily wastewater records; (3) Affine slope-plus-intercept drift between regional serology labs across the full `[0.15, 1.85]` IU/mL transfer-aliquot range.
Problems by process: Legacy DHB catchment identifiers (`OT-01`..`SL-07`) in Q1 clinic archives; superseded interim lab batch revisions; mixed NZ `DD/MM/YYYY` vs ISO `YYYY-MM-DD` date strings; `copies/mL` vs `copies/L` wastewater unit drift on two regional plants.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 12+ usable files plus 3 unlabelled distractors spanning 3 formats (CSV, XLSX, PDF) across 7 catchments, 29,400+ clinical swabs, 4,500 tripartite paired swabs, 1,260 daily wastewater records, 21,000+ DBS serology survey specimens, and 36 blinded transfer aliquots.

## Template check

Chain signature: missingness-measurement -> modeling -> validation -> uncertainty -> synthesis
Question form: which (asks which catchments cross winter 2027 Outbreak Alert and Elevated Watch thresholds and what peak weekly incidence to plan for)
Nearest build: Nearest by driver TF-IDF is task26 v3 (0.04 cosine similarity); nearest by skeleton shares `chain_near` lightly with task6 v7 (different domain `epidemiology-public-health`, different decision form `per_unit_diagnosis`, different answer shape `flagged-set`, and zero shared lessons or mechanisms).

## Frontier check

Precedents: R2 uses L22, L28, N10; R3 uses L08, L22, L38; R4 uses N33, L09, N02; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Pooled Rogan-Gladen passes aggregate swab positivity yet fails tripartite 8-cell concordance (F1); linear flow-ratio matches dry-weather means yet fails wet-inflow wastewater days (F2); additive lab-mean offset matches panel midpoint yet fails high-titer transfer aliquots (F3).
Assumption made false: Equal assay sensitivity across rapid-antigen and sentinel PCR swabs, linear storm-water dilution with instantaneous zero-lag shedding, and purely additive inter-lab optical-density offsets are waved through by standard surveillance pipelines; 2026 tripartite cells, wet-day wastewater gauges, and transfer aliquots refute all three simultaneously.
Forcing: Intervention thresholds at 60.0 and 95.0/100k; golden nearest margin is 12.6/100k (QUEE-03 107.6 vs 95.0), while widest honest-family spread is 1.93 (ratio >= 6.5x). Shortcuts land 4.9 to 53.9/100k on the wrong side of the lines; +/-20% parameter perturbations hold the exact 7-catchment tier call.
Noun swap: Zero skeleton severity match (`guard.py check` 0 BLOCK); swapping nouns carries over zero lessons, zero mechanisms, and zero file roles from any approved or live build.
Closed strategies: All three deciding lessons (`noisy_label_information`, `served_state_outlives_source_failure`, `local_standards_linked_by_shared_raters`) are 100% OPEN with zero overlap across the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_clinical_incidence` (40.84/100k, in `osph_winter_surveillance_model_2027.xlsx` and `osph_winter_preparedness_briefing_2027.pptx`, 4 steps left once named); (2) S2 owns `C2_wastewater_incidence` (26.96/100k, in workbook & deck, 4 steps left); (3) S3 owns `C3_serology_incidence` (16.15/100k, in workbook & deck, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns 34/43/39 v4-ECF; drop any pair earns 32/32/32 v4-ECF; drop all three earns 12 v4-ECF.
Run routes: `generous` pushes DUNE-01, INVE-02, OAMA-04 above 95.0 (12 v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops all 3 Alert catchments below 95.0 (12 v4-ECF); `cutoff` drops all 3 Alert catchments and Watch catchments below thresholds (12 v4-ECF).
Validation handles: No shipped file observes ground-truth clinical swab diagnoses, true daily subclinical shedding incidence, or national-reference IgG titers on catchment residents; forcing rests on F1-F3 (`observes_target: False`).
Forward window: Winter 2027 applies catchment-specific 2027 projected clinical swab volumes, winter 2027 wet-inflow multipliers, and 2027 community serology scaling factors filed in `winter_surveillance_outlook_2027.xlsx`.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Community incidence identity | `M_clin + W_ww + U_sero` vs clinical swabs alone | Full 3-stream additive identity | Standard OSPH-SURV-2027 Sec 2.0 |
| SF2 | Regional component weighting | Population-weighted across 7 catchments vs simple arithmetic mean | Fixed catchment population weights | Standard OSPH-SURV-2027 Sec 2.0-2.3 |
| SF3 | Tripartite EM conditional independence | Standard Hui-Walter conditional independence vs Dirichlet MAP prior | Standard EM (Dirichlet MAP in battery) | `same call` (both inside tight band) |
| SF4 | Platform prevalence inversion | Per-platform weighted MLE vs unweighted average across platforms | Sample-weighted platform MLE | `same call` (both in 15-variant battery) |
| SF5 | Wastewater unit harmonization | Normalize `copies/L` regional plants to `copies/mL` (`/1000`) vs raw mixed units | Harmonized `copies/mL` | Standard Sec 2.2 + 1000x plant jump |
| SF6 | Shedding kernel support | 11-day biological kernel (lags 0..10) vs parametric Gamma kernel | Nonparametric Tikhonov (Gamma in battery) | `same call` (both in 20-variant battery) |
| SF7 | Regularization penalty lambda | Cross-validated Tikhonov penalty vs fixed low/high lambda | CV Tikhonov (low/high in battery) | `same call` (all inside 0.50/100k band) |
| SF8 | Storm-water dilution functional form | Power-law `(Q_obs/Q_dry)^gamma` vs linear ratio `gamma=1` | Estimated `gamma_dil` | `gamma=1` refuted by F2 (>5x worse) |
| SF9 | Regional serology lab calibration | Affine `(a_L, b_L)` via transfer aliquots vs additive offset `b_L=1` | Affine per lab | `b_L=1` refuted by F3 (>8x worse) |
| SF10 | Transfer aliquot regression estimator | OLS vs Huber vs Deming orthogonal vs inverse OLS | OLS (Huber/Deming/inverse in battery) | `same call` (all in 20-variant battery) |
| SF11 | Superseded interim swab records | Retain `record_status = FINAL` vs all rows | Latest `FINAL` records | Standard Sec 3.1 |
| SF12 | Legacy DHB catchment codes | Map `OT-01`..`SL-07` via crosswalk | Canonical 7-catchment codes | Explicit crosswalk in `target/` |
| SF13 | Tier boundary inequality | Inclusive lower bounds (`>= 95.0` Alert, `60.0 to < 95.0` Watch) | Inclusive lower bounds | Standard Sec 4.1 (`same call`: min margin 12.6/100k) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Intervention tier thresholds | 60.0 / 95.0 cases per 100k | `osph_surveillance_standard_2027.pdf` Sec 4.1 |
| National Reference IgG seropositivity threshold | 1.65 IU/mL | `osph_surveillance_standard_2027.pdf` Sec 2.3 |
| Catchment resident populations & 2027 outlook factors | Per-catchment table | `winter_surveillance_outlook_2027.xlsx` |
| Platform `(Se_k, Sp_k)` | Estimated blindly by Hui-Walter EM | `tripartite_paired_swabs_2026.csv` |
| Inflow dilution exponent `gamma_dil` & shedding kernel | Estimated blindly from daily wastewater | `wastewater_daily_surveillance_2026.csv` |
| Regional lab affine parameters `(a_L, b_L)` | Estimated blindly from blinded transfer aliquots | `interlab_transfer_aliquots_2026.csv` |

Variant battery: 20 estimand-faithful blind estimation variants run across S1 (Dirichlet MAP EM, variance-weighted Rogan-Gladen, tripartite subsamples), S2 (Tikhonov lambda sweep, parametric Gamma kernel, first-difference dilution, Huber/Cauchy dilution, fixed kernel), S3 (Huber, trimmed, normal CDF, Deming orthogonal, inverse OLS, aliquot subsamples), and joint combinations; every variant files the same call inside tight bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Otago-Southland catchments with fixed resident populations (`winter_surveillance_outlook_2027.xlsx`). |
| 2 | Outcome unit: peak winter 2027 weekly true incident respiratory cases per 100,000 residents. |
| 3 | Time window: 2026 winter surveillance season (180 days) projected to winter 2027 as-of `2027-02-01`. |
| 4 | Incidence identity: `I_c = M_{c,clin,2027} + W_{c,ww,2027} + U_{c,sero,2027}` (Standard Sec 2.0). |
| 5 | Clinical stream: blind tripartite Hui-Walter EM + platform-aware inversion x 2027 projected swab rate. |
| 6 | Wastewater stream: joint power-law inflow dilution exponent + regularized 11-day shedding kernel deconvolution x 2027 multiplier. |
| 7 | Peak wastewater metric: arithmetic mean of the top 14 daily deconvolved incident shedding days x `ww_mult_2027` (Standard Sec 2.2). |
| 8 | Serology stream: affine inter-lab transfer-aliquot calibration to National Reference IU/mL above `1.65 IU/mL` x `sero_scale_2027`. |
| 9 | Regional components: fixed population-weighted averages across all 7 catchments (`sum_c (Pop_c / Pop_tot) * Comp_c`). |
| 10 | Alert-group average: simple unweighted mean incidence across the Outbreak Alert (`>= 95.0/100k`) catchments. |
| 11 | Weekly community cases: `sum_c (I_c * Pop_k_c / 100.0)` summed across all 7 catchments (Standard Sec 2.0). |
| 12 | Intervention tiers: Outbreak Alert `>= 95.0`, Elevated Watch `60.0 to < 95.0`, Baseline `< 60.0` (Standard Sec 4.1). |
| 13 | Uncertainty ranges: cross-specification estimation sensitivity envelope across defensible latent-class, deconvolution, and affine calibration models (Standard Sec 5.1). |
| 14 | Legacy crosswalk: resolve `OT-01`..`SL-07` via `catchment_code_crosswalk.csv`. |
| 15 | Superseded rows: keep `record_status = FINAL` in clinic swab and serology registers (Standard Sec 3.1). |
| 16 | Unit harmonization: divide `copies/L` wastewater readings by 1,000 to normalize all plants to `copies/mL` before dilution and deconvolution (Standard Sec 2.2). |
| 17 | Date normalization: parse both NZ `DD/MM/YYYY` and ISO `YYYY-MM-DD` strings uniformly. |
| 18 | Distractor exclusion: hospital bed-occupancy summaries, ambulance response logs, and regional immunization clinic hours sit outside Standard OSPH-SURV-2027. |
| 19 | Component independence: C1 = population-weighted clinical, C2 = population-weighted wastewater, C3 = population-weighted serology. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 15-variant band and files the exact same call. |
| 21 | Deliverables: `osph_winter_surveillance_model_2027.xlsx` and `osph_winter_preparedness_briefing_2027.pptx`. |
| 22 | Display rounding: 2-decimal incidence rates and 1-decimal case counts in workbook/deck summary views (never dictated in `prompt.txt`). |

## Literal reader

A reader executing Standard OSPH-SURV-2027 literally computes `I_c = M_{c,clin,2027} + W_{c,ww,2027} + U_{c,sero,2027}` across all 7 Otago-Southland catchments, assigns each catchment against `[60.0, 95.0]`, reports C1, C2, C3, Alert-group mean, weekly cases, and regional mean, and delivers the working workbook and briefing deck. Because the standard specifies the WHAT without naming any statistical estimator, the literal reader still faces all three analytical modeling judgments (S1-S3) and reaches the golden call only by validating against F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking which southern public health catchments cross the winter 2027 Outbreak Alert and Elevated Watch thresholds and what peak weekly true respiratory infection rate per 100,000 residents to plan for, (2) the working workbook carrying catchment projections with uncertainty ranges, tier designations, regional incidence, weekly community cases, and historical validation record, and (3) the short executive briefing deck summarizing the winter 2027 intervention picture. Never add rounding rules, attached filenames, count disclosures, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Otago & Southland Public Health Directorate (Dunedin, New Zealand, NZD), 7 catchments (`DUNE-01`, `INVE-02`, `QUEE-03`, `OAMA-04`, `CLUT-05`, `GORE-06`, `FIOR-07`), as-of `2027-02-01`, exact `core.py` Seed 3033 arrays and dials (`TIER_LINES=[60.0, 95.0]`, `SERO_CUTOFF_REF=1.65`, 3 swab platforms, 11-day shedding kernel, 3 regional serology labs).
Frozen: All `core.py` generating parameters, Seed 3033 arrays, blind estimators (`fit_s1_golden`, `fit_s2_golden`, `fit_s3_golden`), 15-variant battery, falsification F1-F3, and `figures.json` targets (`CLUT-05 108.5`, `FIOR-07 107.9`, `QUEE-03 107.6`, `INVE-02 79.13`, `DUNE-01 76.93`, `OAMA-04 75.87`, `GORE-06 42.00`, `C1 40.84`, `C2 26.96`, `C3 16.15`, `Regional 83.95`, `Cases 261.1`).
Files: 10 usable data/doc files + 3 unlabelled distractors in `target/`: `osph_surveillance_standard_2027.pdf`, `osph_winter_preparedness_brief_2027.pdf`, `clinical_swab_register_2026.csv` (~30,700 rows -> >20k CSV #1), `serology_dbs_survey_2026.csv` (12,600 active + ~8,500 archived/QC rows OR 21,000+ rows -> >20k CSV #2), `tripartite_paired_swabs_2026.csv` (4,500 rows), `wastewater_daily_surveillance_2026.csv` (1,260 rows), `interlab_transfer_aliquots_2026.csv` (108 rows), `catchment_code_crosswalk.csv`, `clinic_testing_summary_2026.csv`, `winter_surveillance_outlook_2027.xlsx`, plus 3 unlabelled distractors (`hospital_bed_occupancy_2026.xlsx`, `ambulance_response_times_2026.csv`, `immunization_clinic_schedule_2026.pdf`).
Never filed: Never mention Hui-Walter EM, platform Se/Sp values, shedding kernel coefficients, dilution exponent, affine lab drift parameters, or golden rates anywhere in `target/` or `prompt.txt`.
Goldens: `osph_winter_surveillance_model_2027.xlsx` (live Excel formulas + comparison chart + 7 tabs) and `osph_winter_preparedness_briefing_2027.pptx` (5-slide widescreen deck with matplotlib chart & native tables via `postprocess.normalize_pptx`).
Free: Authentic southern New Zealand clinic/plant names, postal blocks, Layer 1 formatting details, distractor contents, and executive workbook/deck styling.

## Tried and rejected

- Initial `LAB_SOUTH` calibration `(a=-0.05, b=0.92)` barely shifted `INVE-02` and allowed S1/S3 sign cancellation on `GORE-06`; updating `LAB_SOUTH` to `(0.12, 0.78)` and assigning `GORE-06` to `LAB_ALPINE` eliminated all silent figures and drove all single-stump v4-ECF scores to 34/43/39 and 2-stump scores to 32/32/32.
