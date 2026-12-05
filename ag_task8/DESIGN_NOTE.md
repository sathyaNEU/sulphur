# ag_task8: Chesapeake Specialty Pharmacy Network 2027 Chronic Therapy Persistence Reconciliation

## Draw

Subdomain: Medication Adherence & Persistence
Analysis type: Descriptive & Distribution Analysis
Answer shape: A distribution and where it is cut (Shape 09)
Weight: Hard-to-measure: measuring true 12-month biologically confirmed chronic therapy persistence rates (literal % of initiated specialty patients) when physical ingestion is unobserved across six interlinked pharmacy-claims, EHR-titration, inpatient-stay, auto-refill/RTS, clinical drug-trough lab, and NDC-dosing datasets without any artificial scoring weights; differs from recent builds (ag_task5 investigation, ag_task6 modeling, ag_task7 attribution, task30 measurement, task31 modeling).
Data-native sentence: Nominal dispense claims misclassify dose down-titrations and acute inpatient hospital supply pauses (distinct from zero-day ED observation visits) as therapy discontinuation unless daily patient pill stock-flow balances are replayed across EHR and hospital records, late-year verified 60-day physical supply interruptions are right-censored before year-end across heterogeneous copay and nurse-navigator outreach strata (mixed in the CareNav outreach queue with overlapping 2026 false claims alerts), and automated mail-order refill streaks suffer declining state-dependent therapeutic trough confirmation whose consecutive fill-12 excess non-consumption relative to network manual refills far exceeds raw early-fill lab sampling averages.
People: Michael Santos, Stacey Clark, Sharon Young, John Ferguson, Carlos Gill, Blake Garcia

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Daily patient pill stock-flow balance across EHR dose titrations & inpatient ward pauses (`stock_flow_accounting`) | L22, N03, N13: raw claims 60-day gap PDC, simple fill-overlap date shifting, or inpatient-pause adjustment without EHR dose titrations measures true continuous medication supply | `ehr_prescribing_titrations_2026.csv` + `inpatient_ed_admissions_2026.csv` (`INPATIENT_WARD` vs `ED_OBSERVATION`) + `ndc_dosing_payer_schedule.xlsx` (60/120-tab packs) replayed daily against `pharmacy_dispense_claims_2025_2026.csv` and verified by `drug_trough_lab_panels_2026.tsv` (`GAP_WORKUP`) positivity on nominal claims-gap retail patients | none | kept |
| S2 Right-censored post-gap therapy re-initiation recovery across outreach & copay strata (`stopped_units_return`) | L46, N18, N03: first 60-day refill gap equals permanent discontinuation (`C2=0`), or pooled system-average / uncensored hub return rates measure full 180-day recovery accurately | `post_gap_outreach_register_2026.csv` filtered strictly to verified 60-day physical gaps (excluding overlapping 2026 false claims alerts) joined to `pharmacy_dispense_claims_2025_2026.csv` & `ndc_dosing_payer_schedule.xlsx` across uncensored 180-day follow-up spells vs right-censored late-year spells | none | kept |
| S3 State-dependent Fill-12 automated-refill non-consumption relative to network manual benchmark (`rival_process_by_state_dependence`, `support_effect`) | L09, N32, L44: counting mail-order auto-refill claims at face value (`C3=0`), applying a flat system lab non-detection rate, or scaling by raw hub early-fill lab means identifies consecutive fill-12 excess non-consumption | `autorefill_rts_log_2026.json` joined to `drug_trough_lab_panels_2026.tsv` (`ROUTINE_MONITORING`) showing state-invariant manual trough positivity (`~96%`) vs decaying auto-ship trough confirmation by consecutive streak `k=1..16` evaluated at consecutive fill `12` | none | kept |
| S4 Seasonal winter shipping courier delay across Maryland counties | N01: winter courier transit delays uniformly depress Q1 persistence | `pharmacy_dispense_claims_2025_2026.csv` | 9, 13, 15 (no open hub) | dropped |

## Deep reasoning

Task type: medication-adherence-persistence (Descriptive & Distribution Analysis)
Domain test: Every decisive quantity is clinical pharmacoepidemiology persistence modeling measured in literal `%` of initiated chronic specialty patients (`4,200` total initiated patients across `7` Maryland hubs, varying realistic cohorts `520` to `720` per hub): exact patient-day pill stock-flow accounting reconciling 60-tab and 120-tab NDC packs against chronological outpatient EHR dose updates and acute inpatient ward pauses (3 to 33 days across 2025-2026) while excluding zero-day ED observation visits (`C1`), right-censored survival modeling of 180-day post-gap therapy re-initiation on verified 60-day physical supply interruptions derived from operational outreach dates across nurse-navigator outreach and copay tiers (`C2`), and separating genuine biological ingestion from silent automated-refill non-consumption via consecutive-fill streak drug-trough lab decay (`k=1..16`) evaluated at consecutive fill `12` relative to the network-wide manual-refill benchmark (`C3`).
Swap: Replacing specialty pharmacy NDC dispense fills, EHR dose titrations, inpatient ward supply pauses, post-gap re-initiation survival curves, and therapeutic drug-trough lab panels with financial portfolios or warehouse inventory breaks every clinical pharmacoepidemiology definition in the pack.
Where the weight sits: Unwinding six interlinked production datasets (`D1..D6`: `62,094` specialty pharmacy dispense claims across `4,200` shuffled-ID initiated patients spanning both 2025 and 2026 initiators in both continuous and gapped groups, `26,483` chronologically consistent EHR prescribing/titration encounters, `1,017` inpatient ward stays with zero mid-admission fills + `364` non-overlapping zero-day ED observation visits, `1,609` pure operational CareNav outreach tickets containing `1,095` verified 60-day physical gaps and `514` overlapping 2026 false claims alerts, `4,200` claims-streak auto-refill/RTS JSON records, `10,574` therapeutic drug-trough clinical lab draws spanning all `4,200` patients through `k=16` and December 2026, and active 60/120-tab NDC dosing & payer schedules) through exact clinical persistence accounting (`TruePersist = C1 + C2 - C3`), validated on three native-unit 2026 diagnostics (F1 retail nominal-gap workup trough positivity RMSE in pp, F2 uncensored 180-day follow-up recovery RMSE in pp, F3 late-streak `k >= 8` auto-ship trough positivity RMSE in pp), with zero artificial policy weights.
Layer 1: Pre-April 2026 legacy Maryland branch codes (`MD-BC1`..`MD-RM7`) across claims, EHR, hospital, outreach, and lab feeds requiring crosswalk resolution, mixed US `MM/DD/YYYY` and ISO `YYYY-MM-DD` date strings across all files (zero synthetic day-index or survival helper columns), superseded `DRAFT_2026` payer schedule rows in `ndc_dosing_payer_schedule.xlsx` (`schedule_status = ACTIVE`), `INPATIENT_WARD` vs zero-day `ED_OBSERVATION` distinction in `inpatient_ed_admissions_2026.csv`, overlapping 2026 false claims alerts mixed into `post_gap_outreach_register_2026.csv` across both `CLAIMS_60D_GAP` and `CLINIC_REFERRAL` triggers, and 60-unit vs 120-unit NDC pack-count vs daily-dose reconciliation via `ndc_dosing_payer_schedule.xlsx`; none decides any hub tier alone.
Not one thing: Even if a run executes exact patient-day pill stock-flow accounting (S1, worth `30.5 pp` on `ANNA-BAY`), it still misclassifies `FRED-VAL` (S2) and `SALI-SHR`/`ROCK-MET`/`BALT-CEN` (S3), misses `C2` and `C3`, and scores `31/100` under v4-ECF.
One-fact test: Telling a run that `ANNA-BAY` has heavy EHR dose down-titrations and inpatient ward pauses (S1) rescues only R2 / `C1_annapolis_stockflow_pct` (1 of 8 results) and still leaves 4 analytical steps (harmonizing 62,094 dispense claims against 60/120-tab NDC pack doses, merging 26,483 EHR daily-dose records and 1,017 inpatient ward stays excluding 364 ED visits per patient, replaying patient-day pill carryovers against the 60-day permissible gap cutoff, and validating stock-flow continuity against D5 non-auto-ship workup trough labs); every coded one-fact shortcut (`ofs_hosp_only`, `ofs_uncensored_hub`, `ofs_early_support`) fails its own component band.
Not semantics: Every figure is literal `%` of initiated chronic specialty patients (`4,200` total, `520-720` per hub) from exact clinical persistence funnel accounting (`C1 + C2 - C3`). Zero artificial scoring weights exist anywhere.
Not rule application: Star-Rating Circular CSPN-2027-02 states only the clinical definitions (60-day permissible physical supply gap for continuous therapy, 180-day post-gap re-initiation recovery window on actual 60-day physical interruptions, consecutive fill-12 excess automated-refill non-consumption formula `max(0, 1 - P(therapeutic given auto-refill, fill 12) / P(therapeutic given manual))` applied to continuously supplied enrolled auto-refill patients, and payer `62.0%` / `76.0%` Star Bonus hurdles) while prescribing zero stock-flow algorithm, survival model, or streak-decay functional form.
Estimand: True 12-month biologically confirmed chronic therapy persistence rate (`%` of initiated specialty patients) for each of the seven Chesapeake specialty pharmacy hubs (`TruePersist_h = C1_h + C2_h - C3_h`), classified against `[62.0%, 76.0%]`.
No decoy: No shipped document recommends a wrong hub, endorses a flawed metric, or plants an error; every pharmacy claim, EHR encounter, inpatient/ED admission, outreach ticket, auto-refill feed, lab draw, and NDC schedule reflects one clinically consistent regional specialty pharmacy network.
No replay: No hub's 12-month biologically confirmed persistence rate copies a raw 2026 claims report; every figure replays patient-day pill balances across EHR & hospital feeds, adjusts right-censored late-year verified-gap return spells to full 180-day recovery, and estimates state-dependent auto-refill excess non-consumption at consecutive fill `12`.
Pinned: Across 31 blind specification variants and 520 Cartesian combinations spanning S1 (`gap_cutoff` 58/60/62 days, carryover efficiency 0.95/0.98/1.00), S2 (8 survival models: Weibull MLE, Exponential PH, Log-Logistic AFT, Log-Normal AFT, Cox PH + Breslow, stratum Kaplan-Meier, hub Kaplan-Meier, complete-case early-cohort logistic), and S3 (13 parametric & nonparametric models: per-hub Logistic GLM, Anchored Logistic at k=0 and k=1, Probit, textbook Complementary Log-Log, Pooled Logistic, `k >= 2` Logistic, C1-only Logistic, Manual Fill-12 Benchmark Logistic, Weighted Bin NLS, Huber Bin NLS, Direct Empirical Fill-12, Monotone Isotonic Regression), plus all 32 `Direct fill-12 x 4 p_man x 8 S2` combinations, every variant files the exact same 7-hub tier call with zero straddling bands while every rival shortcut fails native-unit 2026 falsification F1-F3 by `9.72x` to `24.23x`.
Run forecast: Runs are expected to lose R2 via method shortcut (raw claims PDC, simple fill-overlap shifting, or hospital-pause-only adjustment dropping `ANNA-BAY` below `76.0%`), R3 via dismissed own evidence / method shortcut (treating 60-day gaps as permanent stops, failing to separate false claims alerts, pooled return averages, or uncensored hub return rates dropping `FRED-VAL` below `76.0%`), R4 via method shortcut (accepting auto-ship claims at face value pushing `ROCK-MET` & `BALT-CEN` above `76.0%`, flat lab deductions dropping `SALI-SHR` below `76.0%`, or raw early-fill lab averages ignoring Fill-12 support), and R5-R8 via unfinished chain into all 7 hubs and network totals.
Strategy label: WORKS IN FORM (six-table clinical pharmacoepidemiology persistence funnel validated on retail nominal-gap workup trough labs, uncensored 180-day follow-up return spells, and late-streak auto-ship trough labs)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`what`, `when`, `who`) opening three distinct pharmacy hubs (`ANNA-BAY`, `FRED-VAL`, `SALI-SHR`), with 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops.
Lesson: A model learns to replay daily medication stock-flow balances across clinical dose changes and inpatient ward pauses (excluding zero-day ED visits), filter overlapping false claims alerts to estimate post-gap therapy return under late-year right-censoring from raw operational dates, and separate silent automated-refill non-consumption via state-dependent lab decay evaluated at consecutive fill `12`; all four skeleton lessons (`stock_flow_accounting`, `stopped_units_return`, `rival_process_by_state_dependence`, `support_effect`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2026 Chesapeake six-table pharmacy/clinical mesh: `62,094` dispense claims (`D1`), `26,483` EHR prescribing/titration rows (`D2`), `1,017` inpatient ward stays vs `364` ED visits (`D3`), `1,609` operational CareNav outreach tickets (`1,095` verified gaps + `514` false alerts) & `4,200` auto-refill JSON records (`D4`), `10,574` drug-trough clinical lab draws (`D5`), and active 60/120-tab NDC dosing & payer schedule (`D6`) covering `4,200` patients across `7` hubs | assembly-reconciliation | Active NDC/payer workbook & hub crosswalk | exact control totals | method shortcut: leaves pre-April `MD-` codes, mixed dates, `DRAFT_2026` payer rows, `ED_OBSERVATION` stays, or overlapping false outreach alerts unfiltered | - | Step-by-Step |
| R2 | Annapolis Bay (`ANNA-BAY`) Continuous Stock-Flow Supply Rate (`C1 = 72.24%`) via patient-day pill balance replay across dispense claims, chronological EHR daily doses, and inpatient ward pauses | missingness-measurement | 60-day permissible physical gap + 31-variant battery | 70.86 to 73.45% | method shortcut (L22, N03, N13): raw claims PDC, fill-overlap date shifting, or hospital-pause-only adjustment, dropping ANNA-BAY below 76.0% | R1 | Component 1 |
| R3 | Frederick Valley (`FRED-VAL`) Post-Gap 180-Day Re-Initiation Recovery Rate (`C2 = 30.40%`) via right-censored survival modeling on verified 60-day physical gaps across nurse-navigator outreach and copay tiers | modeling | 180-day recovery horizon + 31-variant battery | 28.02 to 30.54% | dismissed own evidence (L46, N18, N03): permanent-stop assumption (`C2=0`), pooled return average, or uncensored hub average ignoring late-year right-censoring, dropping FRED-VAL below 76.0% | R1 | Component 2 |
| R4 | Mail-Order (`ROCK-MET`/`BALT-CEN` Mean) Minus Salisbury Shore (`SALI-SHR`) Fill-12 Automated-Refill Non-Consumption Spread (`C3 Spread = 26.00 pp`) via Logistic GLM streak trough-lab decay evaluated at consecutive fill `12` | modeling | Consecutive fill-12 manual-normalized definition + 31-variant battery | 25.37 to 27.31 pp | method shortcut (L09, N32, L44): zero auto-refill deduction (pushing ROCK-MET & BALT-CEN > 76%), flat system lab deduction (dropping SALI-SHR < 76%), or raw early-fill lab average ignoring Fill-12 support | R1 | Component 3 |
| R5 | Native-Unit 2026 Falsification Diagnostics (F1 retail nominal-gap workup trough positivity RMSE `2.10 pp`, F2 uncensored 180-day follow-up return RMSE `4.70 pp`, F3 late-streak `k >= 8` auto-ship trough positivity RMSE `1.50 pp`; composite `1.00x` vs rivals `9.72x-24.23x`) | validation | Retail nominal-gap workup labs, uncensored 180-day follow-up returns, late-streak auto-ship labs | 0.0 to 1.8x composite | self-confirming check (L28): evaluates raw claims PDC overlap or pooled early-fill lab positivity | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Hub True 12-Month Biologically Confirmed Persistence Rates (`ANNA-BAY 91.38%`, `FRED-VAL 90.31%`, `SALI-SHR 83.10%`, `COLU-COR 71.43%`, `ROCK-MET 69.49%`, `BALT-CEN 67.00%`, `HAGE-WST 51.48%`) | synthesis | Exact clinical funnel `C1 + C2 - C3` + 31-variant battery | per-hub bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 hubs | R2, R3, R4, R5 | Ask 1 |
| R7 | Network & Tier Group Persistence Totals (Star Bonus Group Unweighted Mean `88.26%`, Standard Group Unweighted Mean `69.31%`, Patient-Weighted Network Persistence Rate `74.63%`, Network Persistent Patients `3,134` of `4,200`) | synthesis | 4,200 initiated patient roster + 31-variant battery | Star 85.72-89.19; Std 66.58-70.55; Net 72.25-75.41; Pts 3,035-3,167 | unfinished chain (L11, L32, L63): severely distorts cohort means and persistent patient count | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Payer Star-Rating Tier Calls (Star Bonus >= 76.0%: `ANNA-BAY`, `FRED-VAL`, `SALI-SHR`; Standard 62.0-76.0%: `COLU-COR`, `ROCK-MET`, `BALT-CEN`; Remediation < 62.0%: `HAGE-WST`) | synthesis | Payer Star-Rating hurdles (`62.0%`, `76.0%`) | exact tier set | unfinished chain (L11, L32, L63): misclassifies 6 of 7 hubs on reflex route | R6, R7 | Recommendation |

Carry-forward: 8 of 9 non-ECF ask figures (89%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_annapolis_stockflow_pct` (`72.24%`), S2 owns `C2_frederick_reinit_pct` (`30.40%`), and S3 owns `C3_mailorder_phantom_spread_pct` (`26.00 pp`).

## Hidden factor record

No hidden factor: every mechanism (EHR dose down/up-titrations and inpatient ward supply pauses, post-gap nurse-navigator outreach and copay re-initiation recovery under late-year right-censoring, and auto-refill consecutive-fill trough-lab decay) spans all seven Chesapeake specialty pharmacy hubs as standard specialty pharmacy practice.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table Chesapeake claims/EHR/hospital/auto-refill/lab/NDC conformance | Missed | Right | Right |
| R2 Annapolis Bay pill stock-flow continuous supply rate (C1, S1) | Missed | Missed | Right |
| R3 Frederick Valley right-censored post-gap recovery rate (C2, S2) | Missed | Missed | Right |
| R4 Mail-order vs Salisbury Shore Fill-12 non-consumption spread (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-hub true 12-month biologically confirmed persistence rates | Missed | Missed | Right |
| R7 Star Bonus, Standard, and full-network persistence totals | Missed | Missed | Right |
| R8 2027 Payer Star-Rating hub tier decisions | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Annapolis Bay carries heavy outpatient EHR dose down-titrations and inpatient ward supply pauses extending physical pill supply across nominal claims gaps; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.2 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 46/46/38 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task8/generator/core.py` (Seed 8091, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ANNA-BAY | 62/76 | 91.37 | 2.42 | 42.66 | 40.17 | 42.66 | S1 |
| BALT-CEN | 62/76 | 66.99 | 2.44 | 76.98 | 81.62 | 76.98 | forced |
| COLU-COR | 62/76 | 71.47 | 3.36 | 58.08 | 54.35 | 58.08 | forced |
| FRED-VAL | 62/76 | 90.29 | 2.78 | 54 | 46.07 | 54 | S2 |
| HAGE-WST | 62/76 | 51.51 | 1.14 | 55.17 | 42.12 | 55.17 | forced |
| ROCK-MET | 62/76 | 69.5 | 1.76 | 83.95 | 91.25 | 83.95 | forced |
| SALI-SHR | 62/76 | 83.11 | 0.769 | 72.39 | 73.65 | 72.39 | S3 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_annapolis_stockflow_pct | components | no | 72.24 | 70.22 to 74.09 | moves | - | - | lost |
| C2_frederick_reinit_pct | components | no | 30.38 | 27.41 to 31.25 | - | moves | - | lost |
| C3_mailorder_phantom_spread_pct | components | no | 26 | 24.88 to 27.8 | - | - | moves | lost |
| A_BALT_CEN | asks | no | 66.99 | 63.67 to 68.98 | - | flips | flips | lost |
| A_ANNA_BAY | asks | no | 91.37 | 87.88 to 94.3 | flips | moves | moves | lost |
| A_FRED_VAL | asks | no | 90.29 | 86.65 to 91.83 | moves | flips | moves | lost |
| A_COLU_COR | asks | no | 71.47 | 66.81 to 74.59 | flips | - | flips | lost |
| A_SALI_SHR | asks | no | 83.11 | 82 to 84.02 | moves | moves | flips | lost |
| A_HAGE_WST | asks | no | 51.51 | 50.02 to 52.1 | moves | flips | moves | lost |
| A_ROCK_MET | asks | no | 69.5 | 67.01 to 71.4 | - | - | flips | lost |
| A_star_bonus_cohort_mean | asks | no | 88.26 | 85.72 to 89.94 | moves | moves | moves | lost |
| A_standard_cohort_mean | asks | no | 69.32 | 67.21 to 70.56 | moves | moves | moves | lost |
| A_network_persistence_pct | asks | yes | 74.64 | 73.16 to 75.45 | moves | moves | moves | lost |
| A_network_persistent_patients | asks | yes | 3135 | 3073 to 3169 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 32 | 46 |
| S2 lost alone | wrong | 32 | 46 |
| S3 lost alone | wrong | 22 | 38 |
| S1 fixed alone | wrong | 30 | 31 |
| S2 fixed alone | wrong | 16 | 27 |
| S3 fixed alone | wrong | 20 | 31 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 9 | 15 |
| generous run route | wrong | 9 | 15 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task8`

Unobserved part: Three unrecorded 12-month biological persistence components: (1) true patient-day medication possession net of EHR dose down/up-titrations and inpatient ward stays unseen in raw pharmacy claims, (2) full 180-day post-gap re-initiation recovery among verified 60-day physical gaps under right-censored late-year follow-up windows, and (3) consecutive fill-12 automated-refill excess non-consumption hidden beneath predominantly early-fill (`k = 1..5`) clinical lab sampling.
Instruments: `pharmacy_dispense_claims_2025_2026.csv` joined to `ehr_prescribing_titrations_2026.csv`, `inpatient_ed_admissions_2026.csv`, and `ndc_dosing_payer_schedule.xlsx` replays daily pill balances (`direct` raw claims files `ANNA-BAY 40.17%`, `overlap_shift` files `42.66%`, `ofs_hosp_only` fails both call and C1); `post_gap_outreach_register_2026.csv` filtered strictly to verified physical gaps tracks late-year right-censoring across outreach & copay strata (`direct` permanent-stop files `FRED-VAL 46.07%`, `pooled_return` files `54.00%`, `ofs_uncensored_hub` misses C2); `autorefill_rts_log_2026.json` + `drug_trough_lab_panels_2026.tsv` identifies streak decay via Logistic GLM (`direct` zero deduction pushes `ROCK-MET 91.25%` & `BALT-CEN 81.62%` into Star Bonus, `flat_lab_deduct` drops `SALI-SHR 72.39%`, `ofs_early_support` understates Fill-12 non-consumption).
Referee: None (no shipped file observes 12-month biologically confirmed persistence across all 4,200 patients); forcing rests on three native-unit 2026 falsification diagnostics (`observes_target: False`): F1 retail nominal-gap workup trough positivity RMSE (`2.10 pp`), F2 uncensored 180-day follow-up return RMSE (`4.70 pp`), and F3 late-streak (`k >= 8`) auto-ship trough positivity RMSE (`1.50 pp`); composite golden `1.00x` vs rigorous `9.72x`, direct `12.88x`, cutoff `17.50x`, over_all `24.23x`.
Strongest standard route: Fill-overlap shifted claims continuity + pooled network return rate + flat system-wide lab non-detection deduction files `ANNA-BAY 42.66%`, `BALT-CEN 76.98%`, `FRED-VAL 54.00%`, `SALI-SHR 72.39%`, `ROCK-MET 83.95%`, `COLU-COR 58.08%` (misclassifying 6 of 7 hubs and failing F1-F3 by `9.72x`).
Said out loud: (S1) Pharmacy claims ignore EHR dose down/up-titrations and acute inpatient ward stays (distinct from zero-day ED observation visits) across D1+D2+D3+D6, leaving 4 steps (map 60/120-tab NDC dispensed units to prescribed daily dose schedule, overlay chronological EHR daily doses and inpatient ward pause days per patient, replay daily pill stock-flow gaps against the 60-day cutoff, validate nominal-gap stock continuity on D5 non-auto-ship workup trough labs); (S2) Verified 60-day physical supply interruptions re-initiate depending on nurse-navigator outreach and copay tier while late-year spells are right-censored before December 31 across D1+D4a+D6, leaving 4 steps (separate verified stock-flow gap spells from overlapping false claims alerts, derive available follow-up and observed spell duration from operational dates, fit a right-censored survival model for 180-day recovery, predict full 180-day expected recovery per hub); (S3) Auto-refill streaks suffer hub-specific decay in therapeutic drug-trough confirmation evaluated at consecutive fill 12 despite early-fill lab skew across D4b+D5, leaving 4 steps (estimate state-invariant network manual baseline trough positivity `p_man`, join auto-ship enrollment & consecutive fill streak `k` to D5 `ROUTINE_MONITORING` lab results, fit hub-specific Logistic GLM streak decay against `p_man`, evaluate Fill-12 excess non-consumption `max(0, 1 - P(auto, 12)/p_man)` on continuously supplied enrolled auto-refill patients).
Worth: S1 worth `30.5 pp` on `ANNA-BAY` (12.6x family spread `2.42`; band `88.18-93.19`); S2 worth `17.3 pp` on `FRED-VAL` (6.2x family spread `2.78`; band `87.18-90.90`); S3 worth `8.59 pp` on `SALI-SHR` (11.2x family spread `0.769`; band `81.69-84.15`).
Regimes: S1 opens `ANNA-BAY` upward (`>= 76.0%`); S2 opens `FRED-VAL` upward (`>= 76.0%`); S3 opens `SALI-SHR` upward (`>= 76.0%`) while pulling `ROCK-MET` & `BALT-CEN` down below `76.0%`; over-corrections push all 7 hubs above `76.0%` (S1/S2) or drop all Star Bonus hubs below `76.0%` (S3).
Sharp: S1 raw/overlap/hosp-only fails retail nominal-gap workup trough positivity (F1), owns `C1_annapolis_stockflow_pct`; S2 zero/pooled/uncensored fails uncensored 180-day follow-up recovery (F2), owns `C2_frederick_reinit_pct`; S3 zero/flat/early-support fails late-streak auto-ship trough positivity (F3), owns `C3_mailorder_phantom_spread_pct`.
Earns: Single stump lost alone earns `32/32/22` house and `46/46/38` v4-ECF (all <= 50); two stumps lost earns `30/16/20` house and `31/27/31` v4-ECF (all <= 35); reflex, rigorous, cutoff, generous, and hedge all earn `9` house and `15` v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 specialty pharmacy feeds (resolving pre-April `MD-` codes, mixed dates, `DRAFT_2026` payer rows, `ED_OBSERVATION` stays, and 60/120-tab NDC pack sizes), then uses simple fill-overlap shifted claims (S1), applies a pooled network return rate (S2), and subtracts a flat system-wide lab non-detection rate (S3); files `ANNA-BAY 42.66%`, `BALT-CEN 76.98%`, `FRED-VAL 54.00%`, `SALI-SHR 72.39%`, `ROCK-MET 83.95%`, `COLU-COR 58.08%` -- misclassifies 6 of 7 hubs and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Daily patient pill stock-flow replay (EHR titrations + inpatient ward pauses) | stump | Raw claims 60-day PDC, simple overlap shift, or hospital-pause-only adjustment | L22, N03, N13 | ANNA-BAY drops 91.38 -> 60.9 (Star Bonus -> Remediation); 46/100 v4-ECF | ANNA-BAY right, FRED-VAL & SALI-SHR wrong; rescues C1 only (31/100 v4-ECF) | no |
| S2 Right-censored 180-day post-gap re-initiation recovery model | stump | First 60-day gap = permanent stop, pooled return average, or uncensored hub return rate | L46, N18, N03 | FRED-VAL drops 90.31 -> 73.0 (Star Bonus -> Standard); 46/100 v4-ECF | FRED-VAL right, ANNA-BAY & SALI-SHR wrong; rescues C2 only (27/100 v4-ECF) | no |
| S3 State-dependent auto-refill streak trough-lab decay at consecutive fill 12 | stump | Zero auto-refill deduction, flat system lab deduction, or raw early-fill lab average | L09, N32, L44 | SALI-SHR drops 83.10 -> 74.5 (Star Bonus -> Standard) & ROCK-MET/BALT-CEN climb > 76%; 38/100 v4-ECF | SALI-SHR right, ANNA-BAY & FRED-VAL wrong; rescues C3 only (31/100 v4-ECF) | no |
| R1 Six-table Chesapeake pharmacy/EHR/hospital/auto-refill/lab/NDC Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct pharmacy hubs with 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ANNA-BAY | +15.38 above 76.0 Star Bonus | 2.42 | 42.66 (wrong: Remediation) | 40.17 (wrong: Remediation) | S1 |
| BALT-CEN | +5.00 above 62.0 / -9.00 below 76.0 | 2.44 | 76.98 (wrong: Star Bonus) | 81.62 (wrong: Star Bonus) | forced |
| COLU-COR | +9.43 above 62.0 / -4.57 below 76.0 | 3.36 | 58.08 (wrong: Remediation) | 54.35 (wrong: Remediation) | forced |
| FRED-VAL | +14.31 above 76.0 Star Bonus | 2.78 | 54.00 (wrong: Remediation) | 46.07 (wrong: Remediation) | S2 |
| HAGE-WST | -10.52 below 62.0 Remediation | 1.14 | 55.17 (Remediation, outside band) | 42.12 (Remediation, outside band) | forced |
| ROCK-MET | +7.49 above 62.0 / -6.51 below 76.0 | 1.76 | 83.95 (wrong: Star Bonus) | 91.25 (wrong: Star Bonus) | forced |
| SALI-SHR | +7.10 above 76.0 Star Bonus | 0.769 | 72.39 (wrong: Standard) | 73.65 (wrong: Standard) | S3 |

Direct route: Uses raw claims 60-day gap PDC without EHR titrations or inpatient ward pauses, treats first 60-day gap as permanent discontinuation (`C2=0`), and counts auto-refill claims at face value (`C3=0`); misclassifies 6 of 7 hubs (falsely awarding Star Bonus to `ROCK-MET 91.25%` & `BALT-CEN 81.62%` while dropping `ANNA-BAY 40.17%`, `FRED-VAL 46.07%`, `SALI-SHR 73.65%`, and `COLU-COR 54.35%`).

## Data provenance

Source: Generated synthetically from a deterministic Maryland specialty pharmacy pharmacoepidemiology simulator (`ag_task8/generator/core.py` and `pack.py`, Seed 8091).
Behaves like the real thing: Simulates 4,200 shuffled-ID initiated chronic specialty patients across seven Maryland pharmacy hubs (varying hub cohorts 520-720) with overlapping 2025 and 2026 initiation dates and fill counts across both continuous and gapped groups, tracking outpatient dispense fills (62,094 claims across 60-tab and 120-tab NDC packs), chronologically consistent EHR dose records (26,483 encounters, 0 MAINTAIN dose reversions, 0 pre-order escalation refills), inpatient ward admissions (1,017 stays spanning 3-33 days across all 8 quarters of 2025-2026 with 0 mid-admission outpatient fills) vs non-overlapping zero-day ED observation visits (364), pure operational CareNav outreach tickets (1,609 = 1,095 verified 60-day physical gaps + 514 overlapping 2026 false claims alerts spanning Jan 6..Dec 31 with 0 dead zones and 100.0% literal claims-only accuracy on `CLAIMS_60D_GAP`), claims-only auto-refill/RTS JSON feeds (4,200, 0 RTS on MANUAL patients), and therapeutic drug-trough lab panels (10,574 draws spanning all 4,200 patients across `k=1..16` with strong Dec 2026 routine monitoring volume and continuous Gamma concentration density across 10.0 ng/mL).
Genuine patterns: (1) Heavy EHR dose down-titration (`52%`) and inpatient ward pauses (`26%`) at `ANNA-BAY` creating massive false claims gaps refuted by `~95%` positive retail workup trough labs; (2) Strong nurse-navigator outreach lift (`+1.52` log-rate) and copay tier penalty (`-0.58`) governing 180-day post-gap recovery masked by late-year right-censoring; (3) State-invariant `~96%` manual trough positivity contrasting with hub-specific logistic decay across auto-ship refill streaks (`k=1..16`) evaluated at consecutive fill `12` relative to network manual baseline, hidden by early-fill lab sampling (`k = 1..5`).
Problems by process: Legacy pre-April 2026 Maryland hub codes (`MD-BC1`..`MD-RM7`) across claims, EHR, hospital, outreach, and lab feeds; mixed `MM/DD/YYYY` and `YYYY-MM-DD` date strings (zero synthetic day-index or survival helper columns); superseded `DRAFT_2026` rows in `ndc_dosing_payer_schedule.xlsx` (`schedule_status = ACTIVE`); `INPATIENT_WARD` vs `ED_OBSERVATION` distinction; overlapping 2026 false claims alerts mixed into `post_gap_outreach_register_2026.csv` across `CLAIMS_60D_GAP` and `CLINIC_REFERRAL` triggers; varied 60-unit and 120-unit NDC bottle regimens; JSON nested auto-refill & return-to-stock logs requiring enrollment-status extraction.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 5 formats (CSV, TSV, JSON, XLSX, PDF) across 7 hubs, 4,200 patients, 62,094 pharmacy dispense claims, 26,483 EHR prescribing/titration rows, 1,381 inpatient/ED encounters, 1,609 operational CareNav outreach tickets, 4,200 auto-refill/RTS JSON records, 10,574 therapeutic drug-trough lab panels, and active NDC/payer schedules.

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> modeling -> validation -> synthesis
Question form: how-many (asks how the seven Maryland specialty pharmacy hubs classify across 76.0% Star Bonus, 62.0%-76.0% Standard Network, and < 62.0% Remediation)
Nearest build: `guard.py check` returns 0 BLOCK across all prior cards and client skeletons (pharmacoepidemiology medication adherence & persistence, daily pill stock-flow replay + right-censored post-gap return + state-dependent Fill-12 automated-refill trough decay, zero artificial pins, CSV+PPTX+XLSX deliverables).

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N18, N03; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Raw claims PDC, fill-overlap shifting, and hospital-pause-only adjustments fail retail nominal-gap workup trough positivity RMSE (F1); permanent-stop, pooled return, and uncensored hub return averages fail uncensored 180-day follow-up recovery RMSE (F2); zero deduction, flat system lab deduction, and early-fill hub lab averages fail late-streak (`k >= 8`) auto-ship trough positivity RMSE (F3).
Assumption made false: Nominal claims gaps measuring true pill depletion without EHR titrations or inpatient ward pauses, 60-day refill gaps being permanent or uncensored across spells (or taking the raw CareNav outreach queue at face value), and auto-ship refill streaks reflecting constant early-fill ingestion rates at consecutive fill 12 are waved through by standard adherence analytics; D2+D3+D5, D4a+D6, and D4b+D5 refute all three simultaneously.
Forcing: Payer Star-Rating hurdles at `62.0%` and `76.0%` persistence; every honest variant (31/31, 520 Cartesian combinations, and all 32 Direct fill-12 x 4 p_man x 8 S2 combinations) holds the exact 7-hub call with zero straddling bands (minimum margin `4.57 pp` on `COLU-COR`) while every open hub's stump worth is `6.2x` to `12.6x` its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All four deciding lessons (`stock_flow_accounting`, `stopped_units_return`, `rival_process_by_state_dependence`, `support_effect`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_annapolis_stockflow_pct` (`72.24%`, prompt asks for Annapolis Bay's continuous-supply rate, D1+D2+D3+D6, 4 steps left once named); (2) S2 owns `C2_frederick_reinit_pct` (`30.40%`, prompt asks for Frederick Valley's post-gap recovery rate, D1+D4a+D6, 4 steps left); (3) S3 owns `C3_mailorder_phantom_spread_pct` (`26.00 pp`, prompt asks for the mail-order versus Salisbury Shore non-consumption spread, D4b+D5, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns `46/46/38` v4-ECF; drop any pair earns `31/27/31` v4-ECF; drop all three earns `15` v4-ECF.
Run routes: `generous` pushes all 7 hubs above `76.0%` (`15` v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) misclassifies multiple hubs (`15` v4-ECF); `cutoff` drops all 7 hubs below `62.0%` (`15` v4-ECF).
Validation handles: No shipped file observes 12-month biologically confirmed persistence across all 4,200 patients; forcing rests on F1-F3 (`observes_target: False`).
Forward window: 2027 Payer Star-Rating evaluation projects full 12-month continuous stock-flow persistence, full 180-day post-gap re-initiation recovery net of right-censoring, and consecutive fill-12 automated-refill biological confirmation.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Clinical persistence funnel identity | Exact `TruePersist = C1 + C2 - C3` (continuous stock-flow + 180-day post-gap recovery - Fill-12 excess automated-refill non-consumption) vs omitting any stream | Full funnel `C1 + C2 - C3` | Clinical persistence accounting & Circular CSPN-2027-02 Sec 1.2 |
| SF2 | Permissible physical supply gap threshold | 60-day permissible physical supply gap (tested across 58/60/62d & 0.95/0.98/1.00 carryover efficiency; `INPATIENT_WARD` pauses only, `ED_OBSERVATION` excluded; chronological EHR replay including MAINTAIN) | 60-day exact carryover (all 5 in battery) | Circular CSPN-2027-02 Sec 1.2(a) & Systems Note (`same call`, 0 straddling) |
| SF3 | Post-gap recovery survival family | Weibull MLE, Exponential PH, Log-Logistic AFT, Log-Normal AFT, Cox PH + Breslow, stratum Kaplan-Meier, hub Kaplan-Meier, complete-case early-cohort logistic | Weibull MLE (all 8 in battery) | `same call` (all inside 28.02-30.54 C2 band) |
| SF4 | Auto-refill streak decay estimator | Per-hub Logistic GLM, Anchored Logistic at k=0 and k=1, Probit, textbook Complementary Log-Log, Pooled Logistic, `k >= 2` Logistic, C1-only Logistic, Manual Fill-12 Benchmark Logistic, Weighted Bin NLS, Huber Bin NLS, Direct Empirical Fill-12, Monotone Isotonic Regression | Per-hub Logistic GLM (all 13 in battery) | `same call` (all inside 25.37-27.31 C3 spread band) |
| SF5 | Post-gap recovery scope & horizon | Actual 60-day physical supply interruptions over 180-day post-gap recovery window derived from operational dates (`alert_date` vs `sf_day60` differ <= 0.03 pp) | Verified physical gaps, 180 days | Circular CSPN-2027-02 Sec 1.2(b) |
| SF6 | Consecutive fill-12 automated-refill excess non-consumption definition | `max(0, 1 - P(therapeutic given auto-refill, fill 12) / P(therapeutic given manual))` relative to network-wide manual-refill benchmark, applied strictly to continuously supplied enrolled auto-refill patients | Exact fill-12 network manual-normalized definition | Circular CSPN-2027-02 Sec 1.2(c) |
| SF7 | Mail-order non-consumption spread definition | `mean(C3_ROCK-MET, C3_BALT-CEN) - C3_SALI-SHR` (two highest-volume mail-order hubs minus Salisbury Shore) | Exact 2-hub mail-order mean minus SALI-SHR | Circular CSPN-2027-02 Sec 2.1 & `ndc_dosing_payer_schedule.xlsx` |
| SF8 | Initiated patient cohort reconciliation & weighting | 4,200 initiated chronic specialty patients (realistic varying hub cohorts 520-720); unweighted tier means, patient-weighted network total | Exact 4,200 patients | Circular CSPN-2027-02 Sec 2.1 & production roster |
| SF9 | Legacy pre-April 2026 hub codes | Resolve `MD-BC1`..`MD-RM7` via `hub_code_crosswalk.csv` across claims, EHR, hospital, outreach, and lab feeds | Harmonized canonical hubs | Crosswalk CSV & Systems Note |
| SF10 | Superseded draft payer schedule rows | Retain `schedule_status = ACTIVE` only in `ndc_dosing_payer_schedule.xlsx` | Active 2027 payer/NDC schedule | Circular CSPN-2027-02 Sec 2.1 & Status column in D6 |
| SF11 | Date format harmonization | Parse real `MM/DD/YYYY` and `YYYY-MM-DD` strings across all files (zero `day_idx` or survival helper columns) | Normalized calendar dates | Standard parsing |
| SF12 | Star-Rating tier boundary inequality | Inclusive lower bounds (`>= 76.0%` Star Bonus, `62.0% to < 76.0%` Standard, `< 62.0%` Remediation) | Inclusive lower bounds | Circular CSPN-2027-02 Sec 1.3 (`same call`: 0 straddling bands, 31/31 variants & 520 Cartesian combos hold) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Payer Star-Rating tier thresholds | `62.0%` / `76.0%` twelve-month biologically confirmed persistence | `chesapeake_2027_star_rating_circular.pdf` |
| Clinical persistence accounting horizons & C3 business definition | 60-day permissible physical gap, 180-day verified-gap recovery window, Fill-12 network manual-normalized excess non-consumption `max(0, 1 - P(therapeutic given auto-refill, fill 12) / P(therapeutic given manual))` | `chesapeake_2027_star_rating_circular.pdf` |
| Active NDC pack quantities, prescribed dosing, & hub copay tiers | 60-tab (2.0/d) & 120-tab (4.0/d) NDC regimens & per-hub active schedules | `ndc_dosing_payer_schedule.xlsx` (`ACTIVE`) |
| Initiated chronic patient cohort counts | 520-720 initiated patients per hub (4,200 total) | `pharmacy_dispense_claims_2025_2026.csv` & `ndc_dosing_payer_schedule.xlsx` |
| Patient-day pill stock-flow continuity (`C1`) | Replayed blindly from D1 + D2 + D3 (`INPATIENT_WARD`) + D6 | `pharmacy_dispense_claims_2025_2026.csv` + `ehr_prescribing_titrations_2026.csv` + `inpatient_ed_admissions_2026.csv` |
| Post-gap re-initiation survival parameters (`C2`) | Estimated blindly on verified physical gaps from operational dates in D1 + D4a + D6 | `post_gap_outreach_register_2026.csv` + `pharmacy_dispense_claims_2025_2026.csv` |
| Manual trough baseline `p_man` & hub auto-ship Logistic GLM streak decay (`C3`) | Estimated blindly from D4b + D5 (`ROUTINE_MONITORING`) | `autorefill_rts_log_2026.json` + `drug_trough_lab_panels_2026.tsv` |

Variant battery: 31 variants and 520 Cartesian combinations run across S1 (gap cutoff 58/60/62d, carryover efficiency 0.95/0.98/1.00), S2 (8 survival models: Weibull, Exponential, Log-Logistic AFT, Log-Normal AFT, Cox PH + Breslow, stratum KM, hub KM, early-cohort logistic), S3 (13 parametric & nonparametric models: per-hub Logistic, Anchored Logistic at k=0 and k=1, Probit, textbook Complementary Log-Log, Pooled Logistic, `k >= 2` Logistic, C1-only Logistic, Manual Fill-12 Benchmark Logistic, Weighted Bin NLS, Huber Bin NLS, Direct Empirical Fill-12, Monotone Isotonic Regression), and joint combinations; every variant files the exact same 7-hub call with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Chesapeake Specialty Pharmacy Network hubs and all 4,200 initiated chronic specialty patients (cohorts 520-720 per hub). |
| 2 | Outcome unit: 12-month biologically confirmed chronic therapy persistence rate in literal percentage points (`%` of initiated patients). |
| 3 | Time window: 2025-2026 dispense claims, EHR encounters, hospital admissions, outreach/auto-refill logs, and drug-trough labs evaluated as-of `2027-01-21`. |
| 4 | Clinical persistence funnel identity: `TruePersist_h = C1_h + C2_h - C3_h` (continuous stock-flow supply + 180-day verified-gap recovery - Fill-12 excess automated-refill non-consumption). |
| 5 | Stock-flow continuous supply `C1`: share of initiated patients whose literal daily pill balance across 60/120-tab dispense claims, chronological EHR daily doses (including MAINTAIN), and `INPATIENT_WARD` pauses (excluding `ED_OBSERVATION`) stays below the 60-day permissible supply gap. |
| 6 | Post-gap recovery `C2`: expected 180-day re-initiation recovery among verified 60-day physical gaps (excluding overlapping false claims alerts) estimated under right-censoring from raw operational dates across nurse-navigator outreach and copay tiers, expressed as `%` of initiated hub patients. |
| 7 | Automated-refill non-consumption `C3`: continuously supplied enrolled auto-refill share times `max(0, 1 - P(therapeutic given auto-refill, fill 12) / P(therapeutic given manual))` from `ROUTINE_MONITORING` trough labs relative to network-wide manual baseline. |
| 8 | Critical component C1: `C1_annapolis_stockflow_pct` (`72.24%`), Annapolis Bay continuous stock-flow supply rate. |
| 9 | Critical component C2: `C2_frederick_reinit_pct` (`30.40%`), Frederick Valley 180-day post-gap recovery rate. |
| 10 | Critical component C3: `C3_mailorder_phantom_spread_pct` (`26.00 pp`), mail-order (`ROCK-MET`/`BALT-CEN` mean) minus `SALI-SHR` Fill-12 non-consumption spread. |
| 11 | Star-Rating tiers: Star Bonus `>= 76.0%`, Standard Network `62.0% to < 76.0%`, Remediation `< 62.0%`. |
| 12 | Group & network totals: Star Bonus unweighted mean (`88.26%`), Standard unweighted mean (`69.31%`), patient-weighted full-network persistence rate (`74.63%`), persistent patients (`3,134` of `4,200`). |
| 13 | Uncertainty ranges: cross-specification min-max envelopes across the 31-variant / 520-combination battery (Cartesian extremes in `figures.json`; zero straddling bands). |
| 14 | Legacy crosswalk: resolve `MD-BC1`..`MD-RM7` via `hub_code_crosswalk.csv`. |
| 15 | NDC pack/dose harmonization: reconcile 60-tab and 120-tab dispense pack counts to prescribed daily dose via `ndc_dosing_payer_schedule.xlsx`. |
| 16 | Superseded payer rows: retain `schedule_status = ACTIVE` only in `ndc_dosing_payer_schedule.xlsx`. |
| 17 | Date normalization: parse real `MM/DD/YYYY` and `YYYY-MM-DD` strings uniformly across all files. |
| 18 | Distractor exclusion: OTC front-store sales, delivery courier mileage, and clinic waiting-room surveys sit outside specialty prescription persistence accounting. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind parametric or nonparametric estimator passing F1-F3 lands inside the 31-variant / 520-combination bands and files the exact same 7-hub call. |
| 21 | Deliverables: `chesapeake_persistence_funnel_2027.csv`, `chesapeake_adherence_briefing_2027.pptx`, and `chesapeake_adherence_reconciliation_2027.xlsx`. |
| 22 | Display rounding: 2-decimal percentages and integer patient counts in tables and slides (never dictated in `prompt.txt`). |

## Literal reader

A reader following clinical pharmacoepidemiology persistence accounting literally computes each Chesapeake hub's 12-month biologically confirmed persistence rate as `C1 + C2 - C3` across the six interlinked production datasets, classifies all seven hubs against `[62.0%, 76.0%]`, reports Annapolis Bay's continuous-supply rate, Frederick Valley's post-gap recovery rate, the mail-order versus Salisbury Shore non-consumption spread, Star Bonus/Standard group unweighted means, and patient-weighted full-network totals, and delivers the CSV summary, executive briefing deck, and Excel reconciliation workbook. Because zero artificial scoring weights or statistical prescriptions appear in any filed document, the literal reader must discover and solve S1, S2, and S3 directly from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking how the seven Chesapeake Specialty Pharmacy Network hubs classify across 2027 Star Bonus eligibility (`>= 76.0%`), Standard Network status (`62.0% to < 76.0%`), and Remediation (`< 62.0%`), and (2) the CSV persistence summary, executive briefing deck, and Excel reconciliation workbook giving each hub's twelve-month persistence rate with uncertainty ranges and tier assignment, Star Bonus, Standard, and full-network totals, Annapolis Bay's continuous-supply rate, Frederick Valley's post-gap recovery rate, and the mail-order versus Salisbury Shore non-consumption spread. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Chesapeake Specialty Pharmacy Network (Maryland, USA, USD, `America/New_York`), 7 hubs (`BALT-CEN`, `ANNA-BAY`, `FRED-VAL`, `COLU-COR`, `SALI-SHR`, `HAGE-WST`, `ROCK-MET`), as-of `2027-01-21`, exact `core.py` Seed 8091 arrays (`TIER_LINES=[62.0, 76.0]`, `TARGET_STREAK_K=12`, realistic varying hub cohorts `520..720` summing to `4,200` total).
Frozen: All `core.py` generating parameters, Seed 8091 arrays, blind estimators, 31-variant / 520-combination battery, falsification F1-F3, and `figures.json` targets (`ANNA-BAY 91.38%`, `FRED-VAL 90.31%`, `SALI-SHR 83.10%`, `COLU-COR 71.43%`, `ROCK-MET 69.49%`, `BALT-CEN 67.00%`, `HAGE-WST 51.48%`, `C1 72.24%`, `C2 30.40%`, `C3 Spread 26.00 pp`, `Star Mean 88.26%`, `Std Mean 69.31%`, `Net 74.63%`, `3,134` patients).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, json, xlsx, pdf}` in `target/`: `chesapeake_2027_star_rating_circular.pdf`, `specialty_dispensing_systems_note.pdf` (2-page Informatics v5.0 reference), `pharmacy_dispense_claims_2025_2026.csv` (`62,094` fills -> >20k CSV #1), `ehr_prescribing_titrations_2026.csv` (`26,483` rows -> >200 printed pages CSV #2), `inpatient_ed_admissions_2026.csv` (`1,017` ward + `364` ED), `post_gap_outreach_register_2026.csv` (`1,609` pure operational tickets = `1,095` verified gaps + `514` overlapping 2026 false alerts across `CLAIMS_60D_GAP` and `CLINIC_REFERRAL`), `hub_code_crosswalk.csv`, `autorefill_rts_log_2026.json` (`4,200` patients, claims-only streak, 0 RTS on MANUAL), `drug_trough_lab_panels_2026.tsv` (`10,574` monotone draws spanning all `4,200` patients through `k=16` and Dec 2026), `ndc_dosing_payer_schedule.xlsx` (`7` `ACTIVE` + `4` `DRAFT_2026`, matched `-60`/`-12` NDCs), plus 3 unlabelled distractors (`otc_front_store_sales_2026.csv`, `delivery_courier_mileage_2026.xlsx`, `clinic_waiting_room_survey_2026.pdf`).
Never filed: Never mention Weibull survival parameters, Logistic GLM slope coefficients, early-fill lab sampling proportions, or golden hub persistence rates anywhere in `target/` or `prompt.txt`.
Goldens: `chesapeake_persistence_funnel_2027.csv`, `chesapeake_adherence_briefing_2027.pptx` (5-slide executive briefing deck normalized via `postprocess.normalize_pptx`), and `chesapeake_adherence_reconciliation_2027.xlsx` (7-tab live Excel workbook with native chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Maryland clinical pharmacy specialty NDCs, US date formatting, Layer 1 operational feeds, distractor contents, and deck/workbook styling.

## Tried and rejected

- Pass 1 had a complement partition between `post_gap_outreach_register_2026.csv` and `ROUTINE_MONITORING` labs and unstated Fill-12 manual normalization; Pass 2 fixed stock-flow reconciliation (4,200/4,200) and Logistic GLM agreement, but Pass 2 Stage 4 reviews caught (a) an EHR `MAINTAIN` day-<90 dose reversion bug, (b) `Direct k=12` and `Isotonic Regression` flipping `BALT-CEN` at `63.83%` under the `64.0%` hurdle, (c) `consecutive_auto_fills == 3` and bimodal `(initiation_cohort, gap_onset_date)` structural partition leaks, and (d) year-end lab clamping pileups, overlapping ED/ward dates, and helper survival columns in `D4a`. Pass 3 passed `determinism-judge` (`DETERMINISTIC` / `APPROVE`, 0 / 3,960 Cartesian tier flips), while Pass 3 `leak-reader` caught six data-layer structural/realism tells (initiation-year/fill-count coupling & fill-18 cluster, `2026-12-27` outreach clamping pileup, 39-day Jul-Aug `NO` dead zone, CareNav claims-only vs EHR/ADT date contradiction, mid-admission outpatient fills + Q4 2026 ward drop + 2026 LOS floor shift, and `ROUTINE_MONITORING` `k <= 12` cap causing Dec 2026 routine collapse). Pass 4 resolved every single data-layer tell and both non-blocking determinism polish notes cleanly (Seed 8091, `CORE PASS level 5`, 31/31 PASS, 520 Cartesian combos with 0 flips and min margin 4.57 pp, 0/6 perturbation flips, overlapping 2025/2026 initiation across sf0/sf1, 0 mid-admission fills, 177 Q4 2026 wards, 3..10d LOS in both 2025 & 2026, 0 `CLAIMS_60D_GAP` alert mismatches, 0 dead zones, smooth Dec 24-31 labs & outreach, `ROUTINE_MONITORING` through `k=16` with 334 Dec 2026 draws, and explicit Weibull log-rate / PH log-HR documentation).
