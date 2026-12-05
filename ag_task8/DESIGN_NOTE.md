# ag_task8: Chesapeake Specialty Pharmacy Network 2027 Chronic Therapy Persistence Reconciliation

## Draw

Subdomain: Medication Adherence & Persistence
Analysis type: Descriptive & Distribution Analysis
Answer shape: Distribution-cut (Shape 09)
Weight: Measurement: measuring true 12-month biologically confirmed chronic therapy persistence rates (literal % of initiated specialty patients) across seven Maryland specialty pharmacy hubs by unwinding six interlinked pharmacy-claims, EHR-titration, inpatient-stay, auto-refill/RTS, clinical drug-trough lab, and NDC-dosing datasets without any artificial scoring weights; differs from recent builds (ag_task1 validation, ag_task2 assembly, ag_task3 hard-to-measure, ag_task4 allocation, ag_task5 investigation, ag_task6 modeling, ag_task7 attribution).
Data-native sentence: Nominal dispense claims misclassify dose down-titrations and inpatient hospital supply pauses as therapy discontinuation unless daily patient pill stock-flow balances are replayed across EHR and hospital records, late-cohort post-gap return spells are right-censored before year-end across heterogeneous copay and nurse-navigator outreach strata, and automated mail-order refill streaks suffer declining state-dependent therapeutic trough confirmation whose Day-365 non-consumption rate far exceeds raw early-fill lab sampling averages.
People: Michael Santos, Stacey Clark, Sharon Young, John Ferguson, Carlos Gill, Blake Garcia

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Daily patient pill stock-flow balance across EHR dose titrations & hospital inpatient pauses (`stock_flow_accounting`) | L22, N03, N13: raw claims 60-day gap PDC, simple fill-overlap date shifting, or inpatient-pause adjustment without EHR dose titrations measures true continuous medication supply | `ehr_prescribing_titrations_2026.csv` + `inpatient_ed_admissions_2026.csv` + `ndc_dosing_payer_schedule.xlsx` replayed against `pharmacy_dispense_claims_2025_2026.csv` and verified by `drug_trough_lab_panels_2026.tsv` positivity on nominal claims-gap retail patients | none | kept |
| S2 Right-censored post-gap therapy re-initiation recovery across outreach & copay strata (`stopped_units_return`) | L46, N18, N03: first 60-day refill gap equals permanent discontinuation (`C2=0`), or pooled system-average / uncensored hub return rates measure full 180-day recovery accurately | `post_gap_outreach_register_2026.csv` joined to `pharmacy_dispense_claims_2025_2026.csv` & `ndc_dosing_payer_schedule.xlsx` across early fully-observed cohorts (`mo 1..4`) vs right-censored late cohorts (`mo 5..10`) | none | kept |
| S3 State-dependent phantom auto-refill non-consumption evaluated at Day-365 streak support (`rival_process_by_state_dependence`, `support_effect`) | L09, N32, L44: counting mail-order auto-refill claims at face value (`C3=0`), applying a flat system lab non-detection rate, or scaling by raw hub early-fill lab means (mean streak `k ~ 3.4`) identifies Day-365 silent hoarding | `autorefill_rts_log_2026.json` joined to `drug_trough_lab_panels_2026.tsv` showing state-invariant manual trough positivity (`~96%`) vs exponentially decaying auto-ship trough confirmation by consecutive streak `k=1..12` evaluated at Day-365 (`k=11.5`) | none | kept |
| S4 Seasonal winter shipping courier delay across Maryland counties | N01: winter courier transit delays uniformly depress Q1 persistence | `pharmacy_dispense_claims_2025_2026.csv` | 9, 13, 15 (no open hub) | dropped |

## Deep reasoning

Task type: medication-adherence-persistence (Descriptive & Distribution Analysis)
Domain test: Every decisive quantity is clinical pharmacoepidemiology persistence modeling measured in literal `%` of initiated chronic specialty patients (`4,200` total initiated patients across `7` Maryland hubs, `600` per hub): exact patient-day pill stock-flow accounting reconciling NDC pack counts against outpatient EHR dose down/up-titrations and inpatient hospital supply pauses (`C1`), right-censored survival modeling of 180-day post-gap therapy re-initiation across nurse-navigator outreach and copay tiers (`C2`), and separating genuine biological ingestion from silent auto-refill hoarding via consecutive-fill streak drug-trough lab decay rescaled from early-fill clinical sampling support to Day-365 annual persistence (`C3`).
Swap: Replacing specialty pharmacy NDC dispense fills, EHR dose titrations, inpatient supply pauses, post-gap re-initiation survival curves, and therapeutic drug-trough lab panels with financial portfolios or warehouse inventory breaks every clinical pharmacoepidemiology definition in the pack.
Where the weight sits: Unwinding six interlinked production datasets (`D1..D6`: ~29,000 specialty pharmacy dispense claims across 4,200 initiated patients, ~19,500 EHR prescribing & titration encounters, inpatient/ED hospital stay pauses, post-gap nurse-navigator outreach & return logs, auto-refill/RTS JSON feeds, ~9,400 therapeutic drug-trough clinical lab draws, and active NDC dosing/payer tier schedules) through exact clinical persistence accounting (`TruePersist = C1 + C2 - C3`), validated on three native-unit 2026 diagnostics (F1 retail nominal-gap trough positivity RMSE in pp, F2 early-cohort 180-day recovery RMSE in pp, F3 late-streak `k >= 8` auto-ship trough positivity RMSE in pp), with zero artificial policy weights.
Layer 1: Pre-2026 legacy Maryland branch codes (`MD-BC1`..`MD-RM7`) in 2025/Q1 claims and EHR feeds requiring crosswalk resolution, mixed US `MM/DD/YYYY` and ISO `YYYY-MM-DD` date strings across all files (zero synthetic day-index helpers), superseded `DRAFT_2026` payer schedule rows in `ndc_dosing_payer_schedule.xlsx` (`schedule_status = ACTIVE`), and `units_dispensed` pack-count vs days-supply reconciliation via the NDC dosing table; none decides any hub tier alone.
Not one thing: Even if a run executes exact patient-day pill stock-flow accounting (S1, worth `30.2 pp` on `ANNA-BAY`), it still misclassifies `FRED-VAL` (S2) and `SALI-SHR`/`ROCK-MET` (S3), misses `C2` and `C3`, and scores `27/100` under v4-ECF.
One-fact test: Telling a run that `ANNA-BAY` has heavy EHR dose down-titrations and hospital pauses (S1) rescues only R2 / `C1_annapolis_stockflow_pct` (1 of 8 results) and still leaves 4 analytical steps (harmonizing 29,000 dispense claims against NDC pack doses, merging 19,500 EHR titration events and inpatient hospital stay pauses per patient, replaying patient-day pill carryovers against the 60-day permissible gap cutoff, and validating stock-flow continuity against D5 non-auto-ship trough labs); every coded one-fact shortcut (`ofs_hosp_only`, `ofs_uncensored_hub`, `ofs_early_support`) fails both the tier call and its own component band.
Not semantics: Every figure is literal `%` of initiated chronic specialty patients (`4,200` total, `600` per hub) from exact clinical persistence funnel accounting (`C1 + C2 - C3`). Zero artificial scoring weights exist anywhere.
Not rule application: Star-Rating Circular CSPN-2027-02 states only the clinical definitions (60-day permissible supply gap for continuous therapy, 180-day post-gap re-initiation recovery window, Day-365 biologically confirmed auto-refill evaluation, and payer `66.0%` / `76.0%` Star Bonus hurdles) while prescribing zero stock-flow algorithm, survival model, or streak-decay functional form.
Estimand: True 12-month biologically confirmed chronic therapy persistence rate (`%` of initiated specialty patients) for each of the seven Chesapeake specialty pharmacy hubs (`TruePersist_h = C1_h + C2_h - C3_h`), classified against `[66.0%, 76.0%]`.
No decoy: No shipped document recommends a wrong hub, endorses a flawed metric, or plants an error; every pharmacy claim, EHR encounter, inpatient stay, outreach log, auto-refill feed, lab draw, and NDC schedule reflects one clinically consistent regional specialty pharmacy network.
No replay: No hub's 12-month biologically confirmed persistence rate copies a raw 2026 claims report; every figure replays patient-day pill balances across EHR & hospital feeds, adjusts right-censored late-cohort return spells to full 180-day recovery, and projects state-dependent auto-refill non-consumption to Day-365 (`k = 11.5` consecutive auto-fills).
Pinned: Across 20 blind cross-specification variants spanning S1 (`gap_cutoff` 58/60/62 days, carryover efficiency 0.95/0.98/1.00), S2 (Weibull PH MLE, Exponential PH, Log-Logistic AFT, non-parametric Kaplan-Meier by stratum, complete-case early-cohort logistic), S3 (Exponential Bernoulli MLE all `k` and `k >= 2`, unweighted NLS, weighted bin NLS linear/Huber/soft_l1), and joint combinations, every variant files the exact same 7-hub tier call with zero straddling bands while every rival fails native-unit 2026 falsification F1-F3 by `7.24x` to `14.36x`.
Run forecast: Runs are expected to lose R2 via method shortcut (raw claims PDC, simple fill-overlap shifting, or hospital-pause-only adjustment dropping `ANNA-BAY` below `76.0%`), R3 via dismissed own evidence / method shortcut (treating 60-day gaps as permanent stops, pooled return averages, or uncensored hub return rates dropping `FRED-VAL` below `76.0%`), R4 via method shortcut (accepting auto-ship claims at face value pushing `ROCK-MET` & `BALT-CEN` above `76.0%`, flat lab deductions dropping `SALI-SHR` below `76.0%`, or raw early-fill lab averages ignoring Day-365 support), and R5-R8 via unfinished chain into all 7 hubs and network totals.
Strategy label: WORKS IN FORM (six-table clinical pharmacoepidemiology persistence funnel validated on retail nominal-gap trough labs, early-cohort 180-day return spells, and late-streak auto-ship trough labs)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`what`, `when`, `who`) opening three distinct pharmacy hubs (`ANNA-BAY`, `FRED-VAL`, `SALI-SHR`), with 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops.
Lesson: A model learns to replay daily medication stock-flow balances across clinical dose changes and inpatient supply pauses, estimate post-gap therapy return under late-cohort right-censoring, and separate silent auto-refill hoarding via state-dependent lab decay rescaled from early-fill sampling support to Day-365; all four skeleton lessons (`stock_flow_accounting`, `stopped_units_return`, `rival_process_by_state_dependence`, `support_effect`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2026 Chesapeake six-table pharmacy/clinical mesh: ~29,000 dispense claims (`D1`), ~19,500 EHR prescribing/titration rows (`D2`), inpatient/ED stay pauses (`D3`), post-gap outreach & auto-refill/RTS JSON (`D4`), ~9,400 drug-trough clinical lab draws (`D5`), and active NDC dosing/payer schedule (`D6`) covering 4,200 patients across 7 hubs | assembly-reconciliation | Active NDC/payer workbook & hub crosswalk | exact control totals | method shortcut: leaves pre-2026 `MD-` codes, mixed dates, `DRAFT_2026` payer rows, or unmapped NDC pack sizes unfiltered | - | Step-by-Step |
| R2 | Annapolis Bay (`ANNA-BAY`) Continuous Stock-Flow Supply Rate (`C1 = 74.83%`) via patient-day pill balance replay across dispense claims, EHR dose down/up-titrations, and inpatient hospital supply pauses | missingness-measurement | 60-day permissible supply gap + 20-variant battery | 73.21 to 75.96% | method shortcut (L22, N03, N13): raw claims PDC, fill-overlap date shifting, or hospital-pause-only adjustment, dropping ANNA-BAY below 76.0% | R1 | Component 1 |
| R3 | Frederick Valley (`FRED-VAL`) Post-Gap 180-Day Re-Initiation Recovery Rate (`C2 = 27.17%`) via right-censored survival modeling across nurse-navigator outreach and copay tiers | modeling | 180-day recovery horizon + 20-variant battery | 23.61 to 28.43% | dismissed own evidence (L46, N18, N03): permanent-stop assumption (`C2=0`), pooled return average, or uncensored hub average ignoring late-cohort right-censoring, dropping FRED-VAL below 76.0% | R1 | Component 2 |
| R4 | Mail-Order (`ROCK-MET`/`BALT-CEN` Mean) Minus Salisbury Shore (`SALI-SHR`) Day-365 Phantom Auto-Refill Non-Consumption Spread (`C3 Spread = 23.36 pp`) via state-dependent streak trough-lab decay evaluated at `k = 11.5` | modeling | Day-365 streak support (`k=11.5`) + 20-variant battery | 22.37 to 24.65 pp | method shortcut (L09, N32, L44): zero auto-refill deduction (pushing ROCK-MET & BALT-CEN > 76%), flat system lab deduction (dropping SALI-SHR < 76%), or raw early-fill lab average ignoring support shift | R1 | Component 3 |
| R5 | Native-Unit 2026 Falsification Diagnostics (F1 retail nominal-gap trough positivity RMSE `3.61 pp`, F2 early-cohort `mo <= 5` 180-day return RMSE `2.98 pp`, F3 late-streak `k >= 8` auto-ship trough positivity RMSE `4.80 pp`; composite `1.00x` vs rivals `7.24x-14.36x`) | validation | Retail nominal-gap labs, early-cohort returns, late-streak auto-ship labs | 0.0 to 1.8x composite | self-confirming check (L28): evaluates raw claims PDC overlap or pooled early-fill lab positivity | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Hub True 12-Month Biologically Confirmed Persistence Rates (`ANNA-BAY 92.11%`, `FRED-VAL 89.99%`, `SALI-SHR 82.68%`, `ROCK-MET 71.78%`, `COLU-COR 70.95%`, `BALT-CEN 70.60%`, `HAGE-WST 49.07%`) | synthesis | Exact clinical funnel `C1 + C2 - C3` + 20-variant battery | per-hub bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 hubs | R2, R3, R4, R5 | Ask 1 |
| R7 | Network & Tier Group Persistence Totals (Star Bonus Group Mean `88.26%`, Standard Group Mean `71.11%`, Network Persistence Rate `75.31%`, Network Persistent Patients `3,163` of `4,200`) | synthesis | 4,200 initiated patient roster + 20-variant battery | Star 84.99-89.71; Std 69.01-72.05; Net 72.84-76.39; Pts 3,059-3,208 | unfinished chain (L11, L32, L63): severely distorts cohort means and persistent patient count | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Payer Star-Rating Tier Calls (Star Bonus >= 76.0%: `ANNA-BAY`, `FRED-VAL`, `SALI-SHR`; Standard 66.0-76.0%: `ROCK-MET`, `COLU-COR`, `BALT-CEN`; Remediation < 66.0%: `HAGE-WST`) | synthesis | Payer Star-Rating hurdles (`66.0%`, `76.0%`) | exact tier set | unfinished chain (L11, L32, L63): misclassifies ANNA-BAY, FRED-VAL, SALI-SHR, ROCK-MET, and COLU-COR | R6, R7 | Recommendation |

Carry-forward: 8 of 9 non-ECF ask figures (89%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_annapolis_stockflow_pct` (`74.83%`), S2 owns `C2_frederick_reinit_pct` (`27.17%`), and S3 owns `C3_mailorder_phantom_spread_pct` (`23.36 pp`).

## Hidden factor record

No hidden factor: every mechanism (EHR dose down/up-titrations and inpatient hospital supply pauses, post-gap nurse-navigator outreach and copay re-initiation recovery under late-cohort right-censoring, and auto-refill consecutive-fill trough-lab decay) spans all seven Chesapeake specialty pharmacy hubs as standard specialty pharmacy practice.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table Chesapeake claims/EHR/hospital/auto-refill/lab/NDC conformance | Missed | Right | Right |
| R2 Annapolis Bay pill stock-flow continuous supply rate (C1, S1) | Missed | Missed | Right |
| R3 Frederick Valley right-censored post-gap recovery rate (C2, S2) | Missed | Missed | Right |
| R4 Mail-order vs Salisbury Shore Day-365 non-consumption spread (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-hub true 12-month biologically confirmed persistence rates | Missed | Missed | Right |
| R7 Star Bonus, Standard, and full-network persistence totals | Missed | Missed | Right |
| R8 2027 Payer Star-Rating hub tier decisions | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Annapolis Bay has heavy outpatient EHR dose down-titrations and inpatient supply pauses extending pill supply past nominal claims gaps; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.2 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 42/46/42 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task8/generator/core.py` (Seed 8087, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ANNA-BAY | 66/76 | 92.11 | 3.33 | 43.84 | 42.5 | 43.84 | S1 |
| BALT-CEN | 66/76 | 70.6 | 1.86 | 75.92 | 79.5 | 75.92 | forced |
| COLU-COR | 66/76 | 70.95 | 2.72 | 61.88 | 63.33 | 61.88 | forced |
| FRED-VAL | 66/76 | 89.99 | 3.27 | 56.24 | 51.67 | 56.24 | S2 |
| HAGE-WST | 66/76 | 49.07 | 0.897 | 53.75 | 42.5 | 53.75 | forced |
| ROCK-MET | 66/76 | 71.78 | 2.16 | 84.5 | 91.33 | 84.5 | forced |
| SALI-SHR | 66/76 | 82.68 | 0.866 | 70.77 | 72.83 | 70.77 | S3 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_annapolis_stockflow_pct | components | no | 74.83 | 73.21 to 75.96 | moves | - | - | lost |
| C2_frederick_reinit_pct | components | no | 27.17 | 23.61 to 28.43 | - | moves | - | lost |
| C3_mailorder_phantom_spread_pct | components | no | 23.36 | 22.37 to 24.65 | - | - | moves | lost |
| A_BALT_CEN | asks | no | 70.6 | 68.11 to 71.85 | flips | flips | flips | lost |
| A_ANNA_BAY | asks | no | 92.11 | 87.76 to 93.87 | flips | moves | moves | lost |
| A_FRED_VAL | asks | no | 89.99 | 85.67 to 91.99 | moves | flips | - | lost |
| A_COLU_COR | asks | no | 70.95 | 67.42 to 72.25 | flips | - | flips | lost |
| A_SALI_SHR | asks | no | 82.68 | 81.52 to 83.32 | moves | moves | flips | lost |
| A_HAGE_WST | asks | no | 49.07 | 47.83 to 49.92 | moves | moves | moves | lost |
| A_ROCK_MET | asks | no | 71.78 | 70.48 to 74.63 | - | - | flips | lost |
| A_star_bonus_cohort_mean | asks | no | 88.26 | 84.99 to 89.71 | moves | moves | moves | lost |
| A_standard_cohort_mean | asks | no | 71.11 | 69.01 to 72.05 | moves | moves | moves | lost |
| A_network_persistence_pct | asks | yes | 75.31 | 72.84 to 76.39 | moves | moves | moves | lost |
| A_network_persistent_patients | asks | yes | 3163 | 3059 to 3208 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 27 | 42 |
| S2 lost alone | wrong | 32 | 46 |
| S3 lost alone | wrong | 27 | 42 |
| S1 fixed alone | wrong | 25 | 27 |
| S2 fixed alone | wrong | 20 | 31 |
| S3 fixed alone | wrong | 20 | 31 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 9 | 15 |
| generous run route | wrong | 9 | 15 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task8`

Unobserved part: Three unrecorded 12-month biological persistence components: (1) true patient-day medication possession net of EHR dose down/up-titrations and inpatient hospital supply pauses unseen in raw pharmacy claims, (2) full 180-day post-gap re-initiation recovery among right-censored late-cohort patients (`mo 5..10`), and (3) Day-365 silent auto-refill hoarding (`k = 11.5`) hidden beneath predominantly early-fill (`k = 1..5`) clinical lab sampling.
Instruments: `pharmacy_dispense_claims_2025_2026.csv` joined to `ehr_prescribing_titrations_2026.csv`, `inpatient_ed_admissions_2026.csv`, and `ndc_dosing_payer_schedule.xlsx` replays daily pill balances (`direct` raw claims files `ANNA-BAY 42.50%`, `overlap_shift` files `43.84%`, `ofs_hosp_only` fails both call and C1); `post_gap_outreach_register_2026.csv` tracks late-cohort right-censoring across outreach & copay strata (`direct` permanent-stop files `FRED-VAL 51.67%`, `pooled_return` files `56.24%`, `ofs_uncensored_hub` misses C2); `autorefill_rts_log_2026.json` + `drug_trough_lab_panels_2026.tsv` identifies streak decay `p_man * exp(-lam_h * k)` (`direct` zero deduction pushes `ROCK-MET 91.33%` & `BALT-CEN 79.50%` into Star Bonus, `flat_lab_deduct` drops `SALI-SHR 70.77%`, `ofs_early_support` understates hoarding at Day-365).
Referee: None (no shipped file observes Day-365 biologically confirmed persistence across all 4,200 patients); forcing rests on three native-unit 2026 falsification diagnostics (`observes_target: False`): F1 retail nominal-gap trough positivity RMSE (`3.61 pp`), F2 early-cohort (`mo <= 5`) 180-day return RMSE (`2.98 pp`), and F3 late-streak (`k >= 8`) auto-ship trough positivity RMSE (`4.80 pp`); composite golden `1.00x` vs rigorous `7.24x`, direct `10.14x`, cutoff `10.90x`, over_all `14.36x`.
Strongest standard route: Fill-overlap shifted claims continuity + pooled network return rate + flat system-wide lab non-detection deduction files `ANNA-BAY 43.84%`, `FRED-VAL 56.24%`, `SALI-SHR 70.77%`, `ROCK-MET 84.50%`, `COLU-COR 61.88%` (misclassifying 5 of 7 hubs and failing F1-F3 by `7.24x`).
Said out loud: (S1) Pharmacy claims ignore EHR dose down/up-titrations and inpatient hospital supply pauses across D1+D2+D3+D6, leaving 4 steps (map NDC dispensed units to prescribed dose schedule, overlay EHR titration effective dates and inpatient stay pause days per patient, replay daily pill stock-flow gaps against the 60-day cutoff, validate nominal-gap stock continuity on D5 non-auto-ship trough labs); (S2) Post-gap therapy re-initiation depends on nurse-navigator outreach and copay tier while late cohorts are right-censored before year-end across D1+D2+D4+D6, leaving 4 steps (extract true stock-flow gap spells and available follow-up windows, link nurse outreach & hub copay tier, fit a right-censored survival model for 180-day recovery, predict full 180-day expected recovery per hub); (S3) Auto-refill streaks suffer hub-specific exponential decay in therapeutic drug-trough confirmation evaluated at Day-365 support (`k = 11.5`) despite early-fill lab skew across D4+D5, leaving 4 steps (estimate state-invariant manual baseline trough positivity `p_man`, join auto-ship enrollment & consecutive fill streak `k` to D5 lab results, fit hub-specific streak decay `lam_h` against `p_man`, evaluate Day-365 non-consumption `1 - exp(-lam_h * 11.5)` on auto-ship persistent patients).
Worth: S1 worth `30.2 pp` on `ANNA-BAY` (9.1x family spread `3.33`; band `87.76-93.87`); S2 worth `17.4 pp` on `FRED-VAL` (5.3x family spread `3.27`; band `85.67-91.99`); S3 worth `8.15 pp` on `SALI-SHR` (9.4x family spread `0.866`; band `81.52-83.32`).
Regimes: S1 opens `ANNA-BAY` upward (`>= 76.0%`); S2 opens `FRED-VAL` upward (`>= 76.0%`); S3 opens `SALI-SHR` upward (`>= 76.0%`) while pulling `ROCK-MET` & `BALT-CEN` down below `76.0%`; over-corrections push all 7 hubs above `76.0%` (S1/S2) or drop all Star Bonus hubs below `76.0%` (S3).
Sharp: S1 raw/overlap/hosp-only fails retail nominal-gap trough positivity (F1), owns `C1_annapolis_stockflow_pct`; S2 zero/pooled/uncensored fails early-cohort 180-day recovery (F2), owns `C2_frederick_reinit_pct`; S3 zero/flat/early-support fails late-streak auto-ship trough positivity (F3), owns `C3_mailorder_phantom_spread_pct`.
Earns: Single stump lost alone earns `27/32/27` house and `42/46/42` v4-ECF (all <= 50); two stumps lost earns `25/20/20` house and `27/31/31` v4-ECF (all <= 35); reflex, rigorous, cutoff, generous, and hedge all earn `9` house and `15` v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 specialty pharmacy feeds (resolving pre-2026 `MD-` codes, mixed dates, `DRAFT_2026` payer rows, and NDC pack sizes), then uses simple fill-overlap shifted claims (S1), applies a pooled network return rate (S2), and subtracts a flat system-wide lab non-detection rate (S3); files `ANNA-BAY 43.84%`, `FRED-VAL 56.24%`, `SALI-SHR 70.77%`, `ROCK-MET 84.50%`, `COLU-COR 61.88%` -- misclassifies 5 of 7 hubs and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Daily patient pill stock-flow replay (EHR titrations + hospital pauses) | stump | Raw claims 60-day PDC, simple overlap shift, or hospital-pause-only adjustment | L22, N03, N13 | ANNA-BAY drops 92.11 -> 61.9 (Star Bonus -> Remediation); 42/100 v4-ECF | ANNA-BAY right, FRED-VAL & SALI-SHR wrong; rescues C1 only (27/100 v4-ECF) | no |
| S2 Right-censored 180-day post-gap re-initiation recovery model | stump | First 60-day gap = permanent stop, pooled return average, or uncensored hub return rate | L46, N18, N03 | FRED-VAL drops 89.99 -> 72.6 (Star Bonus -> Standard); 46/100 v4-ECF | FRED-VAL right, ANNA-BAY & SALI-SHR wrong; rescues C2 only (31/100 v4-ECF) | no |
| S3 State-dependent auto-refill streak trough-lab decay at Day-365 support | stump | Zero auto-refill deduction, flat system lab deduction, or raw early-fill lab average | L09, N32, L44 | SALI-SHR drops 82.68 -> 74.5 (Star Bonus -> Standard) & ROCK-MET/BALT-CEN climb > 76%; 42/100 v4-ECF | SALI-SHR right, ANNA-BAY & FRED-VAL wrong; rescues C3 only (31/100 v4-ECF) | no |
| R1 Six-table Chesapeake pharmacy/EHR/hospital/auto-refill/lab/NDC Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct pharmacy hubs with 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ANNA-BAY | +16.11 above 76.0 Star Bonus | 3.33 | 43.84 (wrong: Remediation) | 42.50 (wrong: Remediation) | S1 |
| BALT-CEN | +4.60 above 66.0 / -5.40 below 76.0 | 1.86 | 75.92 (Standard, outside band) | 79.50 (wrong: Star Bonus) | forced |
| COLU-COR | +4.95 above 66.0 / -5.05 below 76.0 | 2.72 | 61.88 (wrong: Remediation) | 63.33 (wrong: Remediation) | forced |
| FRED-VAL | +13.99 above 76.0 Star Bonus | 3.27 | 56.24 (wrong: Remediation) | 51.67 (wrong: Remediation) | S2 |
| HAGE-WST | -16.93 below 66.0 Remediation | 0.897 | 53.75 (Remediation, outside band) | 42.50 (Remediation, outside band) | forced |
| ROCK-MET | +5.78 above 66.0 / -4.22 below 76.0 | 2.16 | 84.50 (wrong: Star Bonus) | 91.33 (wrong: Star Bonus) | forced |
| SALI-SHR | +6.68 above 76.0 Star Bonus | 0.866 | 70.77 (wrong: Standard) | 72.83 (wrong: Standard) | S3 |

Direct route: Uses raw claims 60-day gap PDC without EHR titrations or hospital pauses, treats first 60-day gap as permanent discontinuation (`C2=0`), and counts auto-refill claims at face value (`C3=0`); misclassifies 6 of 7 hubs (falsely awarding Star Bonus to `ROCK-MET 91.33%` & `BALT-CEN 79.50%` while dropping `ANNA-BAY 42.50%`, `FRED-VAL 51.67%`, `SALI-SHR 72.83%`, and `COLU-COR 63.33%`).

## Data provenance

Source: Generated synthetically from a deterministic Maryland specialty pharmacy pharmacoepidemiology simulator (`ag_task8/generator/core.py` and `pack.py`, Seed 8087).
Behaves like the real thing: Simulates 4,200 initiated chronic specialty patients across seven Maryland pharmacy hubs tracking outpatient dispense fills, EHR dose down/up-titrations, inpatient/ED hospital supply pauses, post-gap nurse-navigator outreach and return-to-therapy survival spells under late-cohort right-censoring, and clinical drug-trough laboratory draws across manual vs automated mail-order refill streaks.
Genuine patterns: (1) Heavy EHR dose down-titration (`52%`) and inpatient supply pauses (`26%`) at `ANNA-BAY` creating massive false claims gaps refuted by `~95%` positive retail trough labs; (2) Strong nurse-navigator outreach lift (`+1.52` log-hazard) and copay tier penalty (`-0.58`) governing 180-day post-gap recovery masked by right-censoring of late-year cohorts (`mo 5..10`); (3) State-invariant `~96%` manual trough positivity contrasting with hub-specific exponential decay across auto-ship refill streaks (`lam = 0.032-0.042` at `ROCK-MET`/`BALT-CEN` vs `0.010` at `SALI-SHR`), hidden by early-fill lab sampling (`78%` at `k = 1..5`).
Problems by process: Legacy pre-2026 Maryland hub codes (`MD-BC1`..`MD-RM7`) in 2025/Q1 claims and EHR records; mixed `MM/DD/YYYY` and `YYYY-MM-DD` date strings (zero synthetic day-index helpers); superseded `DRAFT_2026` rows in `ndc_dosing_payer_schedule.xlsx` (`schedule_status = ACTIVE`); JSON nested auto-refill & return-to-stock logs requiring enrollment-status extraction.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 5 formats (CSV, TSV, JSON, XLSX, PDF) across 7 hubs, 4,200 patients, ~29,000 pharmacy dispense claims, ~19,500 EHR prescribing/titration rows, inpatient stay pauses, post-gap outreach register, auto-refill/RTS JSON logs, ~9,400 therapeutic drug-trough lab panels, and active NDC/payer schedules.

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> modeling -> validation -> synthesis
Question form: how-many (asks which Maryland specialty pharmacy hubs clear 76.0% twelve-month chronic therapy persistence for Star Bonus, fall in 66.0%-76.0% Standard, or drop below 66.0% Remediation)
Nearest build: `guard.py check` returns 0 BLOCK across all prior cards and client skeletons (pharmacoepidemiology medication adherence & persistence, daily pill stock-flow replay + right-censored post-gap return + state-dependent phantom auto-refill trough decay, zero artificial pins, CSV+PPTX+XLSX deliverables).

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N18, N03; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Raw claims PDC, fill-overlap shifting, and hospital-pause-only adjustments fail retail nominal-gap trough positivity RMSE (F1); permanent-stop, pooled return, and uncensored hub return averages fail early-cohort (`mo <= 5`) 180-day recovery RMSE (F2); zero deduction, flat system lab deduction, and early-fill hub lab averages fail late-streak (`k >= 8`) auto-ship trough positivity RMSE (F3).
Assumption made false: Nominal claims gaps measuring true pill depletion without EHR titrations or hospital pauses, 60-day refill gaps being permanent or uncensored across cohorts, and auto-ship refill streaks reflecting constant early-fill ingestion rates at Day-365 are waved through by standard adherence analytics; D2+D3+D5, D4+D6, and D4+D5 refute all three simultaneously.
Forcing: Payer Star-Rating hurdles at `66.0%` and `76.0%` persistence; every honest variant (20/20) holds the exact 7-hub call with zero straddling bands (minimum margin `4.22 pp`) while every open hub's stump worth is `5.3x` to `9.4x` its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All four deciding lessons (`stock_flow_accounting`, `stopped_units_return`, `rival_process_by_state_dependence`, `support_effect`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_annapolis_stockflow_pct` (`74.83%`, prompt asks for Annapolis Bay's continuous-supply rate, D1+D2+D3+D6, 4 steps left once named); (2) S2 owns `C2_frederick_reinit_pct` (`27.17%`, prompt asks for Frederick Valley's post-gap recovery rate, D1+D4+D6, 4 steps left); (3) S3 owns `C3_mailorder_phantom_spread_pct` (`23.36 pp`, prompt asks for the mail-order versus Salisbury Shore non-consumption spread, D4+D5, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns `42/46/42` v4-ECF; drop any pair earns `27/31/31` v4-ECF; drop all three earns `15` v4-ECF.
Run routes: `generous` pushes all 7 hubs above `76.0%` (`15` v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops all three Star Bonus hubs below `76.0%` (`15` v4-ECF); `cutoff` drops all 7 hubs below `66.0%` (`15` v4-ECF).
Validation handles: No shipped file observes Day-365 biologically confirmed persistence across all 4,200 patients; forcing rests on F1-F3 (`observes_target: False`).
Forward window: 2027 Payer Star-Rating evaluation projects full 12-month continuous stock-flow persistence, full 180-day post-gap re-initiation recovery net of censoring, and Day-365 consecutive auto-refill streak (`k = 11.5`) biological confirmation.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Clinical persistence funnel identity | Exact `TruePersist = C1 + C2 - C3` (continuous stock-flow + 180-day post-gap recovery - Day-365 phantom auto-refill non-consumption) vs omitting any stream | Full funnel `C1 + C2 - C3` | Clinical persistence accounting & Circular CSPN-2027-02 |
| SF2 | Permissible supply gap threshold | 60-day permissible supply gap (tested across 58/60/62d & 0.95/0.98/1.00 carryover efficiency) | 60-day exact carryover (all 5 in battery) | Circular CSPN-2027-02 Sec 1.1 (`same call`, 0 straddling) |
| SF3 | Post-gap recovery survival family | Weibull PH MLE, Exponential PH, Log-Logistic AFT, stratum Kaplan-Meier, complete-case early-cohort logistic | Weibull PH MLE (all 5 in battery) | `same call` (all inside 23.61-28.43 C2 band) |
| SF4 | Auto-refill streak decay estimator | Exponential Bernoulli MLE (`k >= 1`, `k >= 2`), unweighted bin NLS, weighted bin NLS (linear/Huber/soft_l1) | Exponential Bernoulli MLE (all 6 in battery) | `same call` (all inside 22.37-24.65 C3 spread band) |
| SF5 | Post-gap recovery horizon | 180-day post-gap re-initiation window | 180 days | Circular CSPN-2027-02 Sec 1.1 |
| SF6 | Day-365 auto-refill streak support | `k = 11.5` consecutive 30-day auto-fills at Day-365 vs early-fill lab sampling mean (`k ~ 3.4`) | Day-365 support (`k = 11.5`) | Circular CSPN-2027-02 Sec 1.1 (12-month evaluation horizon) |
| SF7 | Mail-order non-consumption spread definition | `mean(C3_ROCK-MET, C3_BALT-CEN) - C3_SALI-SHR` (two predominantly mail-order hubs minus community-pickup Salisbury Shore) | Exact 2-hub mail-order mean minus SALI-SHR | Circular CSPN-2027-02 Sec 1.2 & `ndc_dosing_payer_schedule.xlsx` |
| SF8 | Initiated patient cohort reconciliation | 4,200 initiated chronic specialty patients (600 per hub) across D1, D2, D4, and D6 | Exact 4,200 patients (600 per hub) | Production roster reconciliation |
| SF9 | Legacy pre-2026 hub codes | Resolve `MD-BC1`..`MD-RM7` via `hub_code_crosswalk.csv` | Harmonized canonical hubs | Crosswalk CSV |
| SF10 | Superseded draft payer schedule rows | Retain `schedule_status = ACTIVE` only in `ndc_dosing_payer_schedule.xlsx` | Active 2027 payer/NDC schedule | Status column in D6 |
| SF11 | Date format harmonization | Parse real `MM/DD/YYYY` and `YYYY-MM-DD` strings across all files (zero `day_idx` helpers) | Normalized calendar dates | Standard parsing |
| SF12 | Star-Rating tier boundary inequality | Inclusive lower bounds (`>= 76.0%` Star Bonus, `66.0% to < 76.0%` Standard, `< 66.0%` Remediation) | Inclusive lower bounds | Payer circular (`same call`: 0 straddling bands, 20/20 variants hold) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Payer Star-Rating tier thresholds | `66.0%` / `76.0%` twelve-month biologically confirmed persistence | `chesapeake_2027_star_rating_circular.pdf` |
| Clinical persistence accounting horizons | 60-day permissible supply gap, 180-day post-gap recovery horizon, Day-365 (`k = 11.5`) auto-refill evaluation | `chesapeake_2027_star_rating_circular.pdf` |
| Active NDC pack quantities, prescribed dosing, & hub copay tiers | Per-NDC & per-hub active schedules | `ndc_dosing_payer_schedule.xlsx` (`ACTIVE`) |
| Initiated chronic patient cohort counts | 600 initiated patients per hub (4,200 total) | `pharmacy_dispense_claims_2025_2026.csv` & `ndc_dosing_payer_schedule.xlsx` |
| Patient-day pill stock-flow continuity (`C1`) | Replayed blindly from D1 + D2 + D3 + D6 | `pharmacy_dispense_claims_2025_2026.csv` + `ehr_prescribing_titrations_2026.csv` + `inpatient_ed_admissions_2026.csv` |
| Post-gap re-initiation survival parameters (`C2`) | Estimated blindly from D1 + D4 + D6 | `post_gap_outreach_register_2026.csv` + `pharmacy_dispense_claims_2025_2026.csv` |
| Manual trough baseline `p_man` & hub auto-ship streak decay `lam_h` (`C3`) | Estimated blindly from D4 + D5 | `autorefill_rts_log_2026.json` + `drug_trough_lab_panels_2026.tsv` |

Variant battery: 20 variants run across S1 (gap cutoff 58/60/62d, carryover efficiency 0.95/0.98/1.00), S2 (Weibull PH, Exponential PH, Log-Logistic AFT, stratum KM, early-cohort logistic), S3 (Exponential Bernoulli MLE all `k` and `k >= 2`, unweighted/weighted/Huber/soft_l1 bin NLS), and joint combinations; every variant files the exact same 7-hub call with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Chesapeake Specialty Pharmacy Network hubs and all 4,200 initiated chronic specialty patients (`600` per hub). |
| 2 | Outcome unit: 12-month biologically confirmed chronic therapy persistence rate in literal percentage points (`%` of initiated patients). |
| 3 | Time window: 2025-2026 dispense claims, EHR encounters, hospital admissions, outreach/auto-refill logs, and drug-trough labs evaluated as-of `2027-01-21`. |
| 4 | Clinical persistence funnel identity: `TruePersist_h = C1_h + C2_h - C3_h` (continuous stock-flow supply + 180-day post-gap recovery - Day-365 phantom auto-refill non-consumption). |
| 5 | Stock-flow continuous supply `C1`: share of initiated patients whose daily pill balance across dispense claims, EHR dose titrations, and inpatient hospital pauses stays below the 60-day permissible supply gap. |
| 6 | Post-gap recovery `C2`: expected 180-day re-initiation recovery among stock-flow gap spells estimated under right-censoring across nurse-navigator outreach and copay tiers, expressed as `%` of initiated hub patients. |
| 7 | Phantom auto-refill non-consumption `C3`: auto-ship persistent share times `(1 - exp(-lam_h * 11.5))` from consecutive-fill streak trough-lab decay relative to state-invariant manual trough positivity `p_man`. |
| 8 | Critical component C1: `C1_annapolis_stockflow_pct` (`74.83%`), Annapolis Bay continuous stock-flow supply rate. |
| 9 | Critical component C2: `C2_frederick_reinit_pct` (`27.17%`), Frederick Valley 180-day post-gap recovery rate. |
| 10 | Critical component C3: `C3_mailorder_phantom_spread_pct` (`23.36 pp`), mail-order (`ROCK-MET`/`BALT-CEN` mean) minus `SALI-SHR` Day-365 non-consumption spread. |
| 11 | Star-Rating tiers: Star Bonus `>= 76.0%`, Standard Network `66.0% to < 76.0%`, Remediation `< 66.0%`. |
| 12 | Group & network totals: Star Bonus mean (`88.26%`), Standard mean (`71.11%`), full-network persistence rate (`75.31%`), persistent patients (`3,163` of `4,200`). |
| 13 | Sensitivity envelopes: cross-specification min-max ranges across the 20-variant battery (Cartesian extremes in `figures.json`; zero straddling bands). |
| 14 | Legacy crosswalk: resolve `MD-BC1`..`MD-RM7` via `hub_code_crosswalk.csv`. |
| 15 | NDC pack/dose harmonization: reconcile dispense pack counts to prescribed daily dose via `ndc_dosing_payer_schedule.xlsx`. |
| 16 | Superseded payer rows: retain `schedule_status = ACTIVE` only in `ndc_dosing_payer_schedule.xlsx`. |
| 17 | Date normalization: parse real `MM/DD/YYYY` and `YYYY-MM-DD` strings uniformly across all files. |
| 18 | Distractor exclusion: OTC front-store sales, delivery courier mileage, and clinic waiting-room surveys sit outside specialty prescription persistence accounting. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 20-variant bands and files the exact same 7-hub call. |
| 21 | Deliverables: `chesapeake_persistence_funnel_2027.csv`, `chesapeake_adherence_briefing_2027.pptx`, and `chesapeake_adherence_reconciliation_2027.xlsx`. |
| 22 | Display rounding: 2-decimal percentages and integer patient counts in tables and slides (never dictated in `prompt.txt`). |

## Literal reader

A reader following clinical pharmacoepidemiology persistence accounting literally computes each Chesapeake hub's 12-month biologically confirmed persistence rate as `C1 + C2 - C3` across the six interlinked production datasets, classifies all seven hubs against `[66.0%, 76.0%]`, reports Annapolis Bay's continuous-supply rate, Frederick Valley's post-gap recovery rate, the mail-order versus Salisbury Shore non-consumption spread, Star Bonus/Standard group means, and full-network totals, and delivers the CSV summary, executive briefing deck, and Excel reconciliation workbook. Because zero artificial scoring weights or statistical prescriptions appear in any filed document, the literal reader must discover and solve S1, S2, and S3 directly from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking which Chesapeake Specialty Pharmacy Network hubs clear 76.0% true twelve-month chronic therapy persistence for Star Bonus eligibility in 2027, which fall between 66.0% and 76.0% in the Standard Network tier, and which drop below 66.0% into Remediation, and (2) the CSV persistence summary, executive briefing deck, and Excel reconciliation workbook giving each hub's twelve-month persistence rate with uncertainty ranges and tier assignment, Star Bonus, Standard, and network totals, Annapolis Bay's continuous-supply rate, Frederick Valley's post-gap recovery rate, and the mail-order versus Salisbury Shore non-consumption spread. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Chesapeake Specialty Pharmacy Network (Maryland, USA, USD, `America/New_York`), 7 hubs (`BALT-CEN`, `ANNA-BAY`, `FRED-VAL`, `COLU-COR`, `SALI-SHR`, `HAGE-WST`, `ROCK-MET`), as-of `2027-01-21`, exact `core.py` Seed 8087 arrays (`TIER_LINES=[66.0, 76.0]`, `TARGET_STREAK_K=11.5`, 600 initiated patients per hub = 4,200 total).
Frozen: All `core.py` generating parameters, Seed 8087 arrays, blind estimators, 20-variant battery, falsification F1-F3, and `figures.json` targets (`ANNA-BAY 92.11%`, `FRED-VAL 89.99%`, `SALI-SHR 82.68%`, `ROCK-MET 71.78%`, `COLU-COR 70.95%`, `BALT-CEN 70.60%`, `HAGE-WST 49.07%`, `C1 74.83%`, `C2 27.17%`, `C3 Spread 23.36 pp`, `Star Mean 88.26%`, `Std Mean 71.11%`, `Net 75.31%`, `3,163` patients).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, json, xlsx, pdf}` in `target/`: `chesapeake_2027_star_rating_circular.pdf`, `specialty_dispensing_systems_note.pdf`, `pharmacy_dispense_claims_2025_2026.csv` (~29,000 fills -> >20k CSV #1), `ehr_prescribing_titrations_2026.csv` (~19,500 rows -> >200 printed pages CSV #2), `inpatient_ed_admissions_2026.csv`, `post_gap_outreach_register_2026.csv`, `hub_code_crosswalk.csv`, `autorefill_rts_log_2026.json`, `drug_trough_lab_panels_2026.tsv` (~9,400 clinical lab draws), `ndc_dosing_payer_schedule.xlsx` (`ACTIVE` + 3 `DRAFT_2026`), plus 3 unlabelled distractors (`otc_front_store_sales_2026.csv`, `delivery_courier_mileage_2026.xlsx`, `clinic_waiting_room_survey_2026.pdf`).
Never filed: Never mention Weibull hazard parameters, exponential decay rates `lam_h`, early-fill lab sampling skew `78%`, or golden hub persistence rates anywhere in `target/` or `prompt.txt`.
Goldens: `chesapeake_persistence_funnel_2027.csv`, `chesapeake_adherence_briefing_2027.pptx` (5-slide executive briefing deck normalized via `postprocess.normalize_pptx`), and `chesapeake_adherence_reconciliation_2027.xlsx` (7-tab live Excel workbook with native chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Maryland clinical pharmacy specialty NDCs, US date formatting, Layer 1 operational feeds, distractor contents, and deck/workbook styling.

## Tried and rejected

- Initial `ag_task8` `core.py` had a wider late-cohort follow-up window that weakened S2 right-censoring separation and left `COLU-COR`'s 25%-padded lower band edge at `65.71%` (straddling `66.0%`). Tightening late-cohort follow-up windows (`mo 5..10`: 20-130d), calibrating Weibull shape `1.38`, and tuning `COLU-COR` (`base_cont = 0.625`), `BALT-CEN` (`down_titr_share = 0.30`), and `SALI-SHR` (`outreach_share = 0.14`) achieved `CORE PASS level 5` (`31/31 PASS`, 0 straddling bands, 0 silent figures, 89% coupled asks, `S1=42/S2=46/S3=42` v4-ECF).
