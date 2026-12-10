# task6: Consorcio Acuicola Austral S.A. 2027 Statutory Biosecurity Reserve Allocation (Architecture 10)

## Draw
- Analysis type: Descriptive & Distribution Analysis (`descriptive-distribution`)
- Answer shape: An allocation plus its sensitivity (`allocation-sensitivity`, shape `05`)
- Weight: An estimate of a quantity that is hard to measure (`hard-to-measure`)
- Data-native sentence: Three independent 2027 biological-loss risk distributions sit behind disjoint observation distortions across seven Patagonian fjord salmonid production zones (`CAL-01` Calbuco, `ANC-02` Ancud, `QUE-03` Quellon, `CHA-04` Chaiten, `MEL-05` Melinka, `CIS-06` Cisnes, `AYS-07` Aysen) and sum via statutory unit indemnity weights (`CAA-BIO-2027` Sec 1.3) into expected reserve burden per stocked cage placed against USD 75.00 and USD 125.00 reserve-tier thresholds (Standard USD 0.8M, Enhanced USD 2.0M, Intensive USD 3.8M; total USD 15.2M).
- People: Rodrigo Fuentes (Director of Biosecurity & Risk Operations), Camila Paredes (Valdivia Pathology & Bioscreening Lead), Matias Contreras (Marine Harvest Quality & Audit Coordinator), Valentina Rojas (Oceanographic Stress & Fleet Operations Lead), Ignacio Valenzuela (Consortium Reserve & Actuarial Planning Lead).

## Stump core

```text
=== PER-ZONE COMPONENT BREAKDOWN (GOLDEN vs RIGOROUS vs FRONTIER TRAPS) ===
Zone   | S1_g%  S1_rig S1_ofs | S2_g   S2_rig S2_hmm S2_np  S2_ofs | S3_g%  S3_rig S3_ofs | Tot_g  Tier      Sprd  Mrg/S
CAL-01 |   4.47  17.79  19.81 |  21.03  23.47   7.68   7.99  22.00 |  26.83  20.54  22.09 |  62.16 Standard   3.76  3.41x
ANC-02 |   5.82  17.41   4.57 |  41.20 107.10  31.03  29.00  82.73 |  28.96  43.53  43.58 |  87.58 Enhanced   3.47  3.62x
QUE-03 |  15.88  19.19  11.85 |  11.22  11.88   3.78   3.85  12.01 |  39.41  17.67  21.92 |  90.26 Enhanced   3.89  3.92x
CHA-04 |  36.28  22.09  18.32 |  23.95  32.16  10.22  10.50  29.56 |  33.93  47.42  46.70 | 137.23 Intensive  1.74  7.05x
MEL-05 |  16.09  19.88  30.67 |  30.97  37.47  12.06  13.44  36.63 |  38.48  59.04  57.55 | 109.33 Enhanced   4.86  3.23x
CIS-06 |   6.98  18.10  17.75 |  16.91  16.72   6.32   6.57  16.34 |  16.55  10.80  12.19 |  50.73 Standard   4.56  5.32x
AYS-07 |  35.81  22.06  20.02 |  44.58  85.78  25.21  24.12  68.82 |  30.85  18.19  21.53 | 153.22 Intensive  7.37  3.83x

Cartesian 12x12x12 = 1,728 combinations: flips=0, worst_margin=7.46 (CAL-01), nearest_margin/spread=3.23x (MEL-05)
Frontier L122 Day-HMM graded S2 hits: 0/3 ([]), Day-Nonparam hits: 0/3 ([])
Frontier S2-only Day-HMM call: (1, 2, 0, 1, 0, 1, 1) vs gold=(1, 2, 0, 2, 0, 1, 1) (flips=True)
Frontier combined (P_ref + Day-HMM + CC-del) v6 rubric score: 10/100 (call=(1, 1, 0, 1, 0, 1, 0) vs gold=(1, 2, 0, 2, 0, 1, 1))
Setting grids max graded hits (of 3): S1_mult=1, S2_gapK=1, S2_mult=1, S3_tcut=0, S3_mult=1
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ANC-02 | 75/125 | 87.58 | 3.47 | 194.2 | 179.7 | 194.2 | S2 |
| AYS-07 | 75/125 | 153.2 | 7.37 | 151.7 | 117.9 | 151.7 | forced |
| CAL-01 | 75/125 | 62.16 | 3.76 | 83.69 | 108.6 | 83.69 | S1 |
| CHA-04 | 75/125 | 137.2 | 1.74 | 133.2 | 79.52 | 133.2 | forced |
| CIS-06 | 75/125 | 50.73 | 4.56 | 65.88 | 85.82 | 65.88 | forced |
| MEL-05 | 75/125 | 109.3 | 4.86 | 148.1 | 134.1 | 148.1 | forced |
| QUE-03 | 75/125 | 90.26 | 3.89 | 71.47 | 59.06 | 71.47 | S3 |

| Run route | Call | ANC-02 | AYS-07 | CAL-01 | CHA-04 | CIS-06 | MEL-05 | QUE-03 |
|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 194.2 | 151.7 | 83.69 | 133.2 | 65.88 | 148.1 | 71.47 |
| cutoff | wrong | 101 | 79.32 | 50.45 | 105.8 | 39.76 | 121.5 | 44.57 |
| generous | wrong | 143.7 | 157.9 | 84.98 | 177.1 | 83.65 | 160.8 | 129.4 |
| hedge | wrong | 177 | 153.3 | 79.13 | 135.3 | 62.49 | 141.9 | 73.96 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_CAL-01 | Step1 | 4.465 | 3.37 to 5.559 | moves | - | - | lost |
| S1_CHA-04 | Step1 | 36.28 | 35.29 to 37.52 | moves | - | - | lost |
| S1_QUE-03 | Step1 | 15.88 | 14.44 to 17.65 | moves | - | - | lost |
| S2_ANC-02 | Step2 | 41.2 | 40.32 to 45.54 | - | moves | - | lost |
| S2_AYS-07 | Step2 | 44.58 | 42.73 to 49.94 | - | moves | - | lost |
| S2_MEL-05 | Step2 | 30.97 | 28.18 to 35.02 | - | moves | - | lost |
| S3_CAL-01 | Step3 | 26.83 | 25.48 to 30.86 | - | - | moves | lost |
| S3_MEL-05 | Step3 | 38.48 | 35.89 to 40.58 | - | - | moves | lost |
| S3_QUE-03 | Step3 | 39.41 | 36.25 to 41.74 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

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
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 22 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |
| frontier combined (P_ref + Day-HMM + CC-del) | wrong | 10 |

`CORE PASS level 5  task6 architecture 10 (seed 60999)`

Unobserved part: Each zone's projected 2027 composite biosecurity reserve burden per stocked cage (`USD/cage` = `2.0 * pi_g_pct + 1.0 * r_g_per_1k + 1.2 * m_g_pct`) depends on three unobserved 2027 biological-loss distributions that no shipped file holds: (1) true destructive qPCR pathogen status `D` on the 7 commercial production zones (never destructively tested; only non-destructive 3-channel optical/eDNA bio-screenings `Z = (z_1, z_2, z_3)` and hydrographic regime `C` are recorded commercially, while destructive qPCR exists only at 3 disjoint Valdivia Pathology sentinel stations `SENT-NOR/CEN/SUR`); (2) true population-wide visual bio-audit rejection status across ~85% of calm-regime production batches that skip manual grading under stochastic Dodge CSP-1 adaptive sampling; and (3) counterfactual 2027 post-closure acute-stress mortality-loss probabilities `P_no_W(MORTALITY_LOSS | alert)` after the temporary 2024-2026 `EMERGENCY_WELLBOAT_DIVERSION` coastal permit expires on 31 December 2026.

Instruments: (1) `cage_bioscreening_2024_2026.csv` (147,000 commercial cage screenings with `(z_1, z_2, z_3, hydrographic_regime)`) paired with `sentinel_pcr_reference_2024_2026.csv` (10,800 destructive qPCR records at 3 disjoint sentinel stations with baseline prevalences 7.5%, 20.0%, 34.5%; pooled prior ~20.7%); blind spot: commercial zones have different true pathogen prevalences (4.5% to 36.3%) and shifted oceanic/estuarine mixes, so raw optical threshold (`direct`) files CAL-01 at USD 108.60 and calibrated discriminative `P_ref(D|Z,C)` (`rigorous`/`calibrated`) inflates CAL-01 from 4.47% to 17.79% while compressing CHA-04 from 36.28% to 22.09%; (2) `harvest_batch_roster_2024_2026.csv` (199,472 sequential batches across 1,096 days, 26/day/zone) paired with `visual_bioaudit_log_2024_2026.csv`; blind spot: inspection probability jumps 9.6x (0.085 to 0.82) for 6 clean checks after any detected rejection during autocorrelated excursions, so raw/strain-stratified rates inflate ANC-02 from 41.20/1k to 107.10/1k while day-level 2-state Binomial HMMs (`frontier_day_hmm`) collapse every graded zone by -25% to -61%; (3) `stress_episode_ledger_2024_2026.csv` (42,000 resolved acute-stress episodes across 2024-2026); blind spot: `EMERGENCY_WELLBOAT_DIVERSION` (`W`) pre-empted ~30%-45% of mid-spell open episodes completely independently of baseline covariates (`min p = 0.155` across all 21 KS/chi2 tests), so counting `W` as non-loss (`direct`) drops QUE-03 to 11.7% and deleting `W` (`rigorous`) collapses Late-Loss QUE-03 from 39.41% to 17.67% while inflating Early-Loss MEL-05 from 38.48% to 59.04%.

Referee: Three-part held-out 2026 native-unit falsification suite (`observes_target: False`, fitted on 2024-2025, scored on observable 2026 records; never observing target commercial qPCR, uninspected batch defects, or 2027 post-closure outcomes): `F1` leave-one-sentinel-station-out prevalence RMSE (golden 2.61% vs rigorous discriminative 14.00%, direct 12.95%) plus 2026 commercial unlabeled `E[z_1 | g, C]` cell RMSE (golden 0.0373 vs rigorous 0.1025, direct 0.1998, unconditional OFS 0.9331); `F2` 2026 clean-streak `0..6+` propensity/rejection calibration RMSE (golden 0.1441 vs flat strain GLM 0.6772, day-level Binomial HMM 0.4263, 1-step OFS 0.6059) plus same-day pre-first-reject vs post-first-reject inspection jump (`0.0733 -> 0.8114`, 11.08x vs exchangeable day-HMM 1.00x); `F3` 2026 duration-quartile conditional mortality share `P(LOSS | exit in {REC, LOSS}, T in Q_k)` RMSE (golden 2.94% vs complete-case deletion 23.69%, direct 29.74%, 2-bin OFS 9.73%). Composite normalized falsification error ratio: golden 1.00 vs frontier combined 4.59, rigorous 5.17, direct 6.72, one-fact shortcuts 10.85. Read raw, the sentinel calibration file (`calibrated` route) files the wrong call `(2, 2, 1, 2, 0, 2, 0)` (earning 10/100).

Strongest standard route: Per open member, the strongest careful standard route (calibrated interacted discriminative classifier `P_ref(D|Z,C)` with AUC ~0.81 and ECE <0.005 on S1; strain-stratified GLM OR day-level 2-state Binomial HMM on S2; complete-case deletion / covariate-adjusted GLM after confirming covariate balance `p >= 0.155` on S3) files: `CAL-01` USD 83.69 Enhanced (golden USD 62.16 Standard; refuted by F1 sentinel LOSO 14.00% vs 2.61% and 2026 unlabeled `Z|C` RMSE 0.1025 vs 0.0373); `ANC-02` USD 194.16 Intensive under strain GLM or `CHA-04` USD 123.50 Enhanced under day-level HMM (golden ANC-02 USD 87.58 Enhanced, CHA-04 USD 137.23 Intensive; refuted by F2 2026 clean-streak RMSE 0.6772 / 0.4263 vs 0.1441 and 11.08x within-day pre/post-reject jump); `QUE-03` USD 71.47 Standard and `MEL-05` USD 148.08 Intensive (golden QUE-03 USD 90.26 Enhanced, MEL-05 USD 109.33 Enhanced; refuted by F3 2026 duration-quartile conditional mortality RMSE 23.69% vs 2.94%). Both rigorous standard and frontier combined (`P_ref + Day-HMM + CC-del`) earn 10/100.

Said out loud: (S1) "The 3-channel optical and eDNA bio-screenings are generated by latent pathogen status and water-column hydrographic regime, so sentinel discriminative probabilities misstate commercial zones whose true prevalence differs from the sentinel prior"; still leaves 4 dependent modeling steps (fit per-regime sentinel likelihoods/classifiers separating direct `C` shift from `D` shift; verify `P(Z|D,C)` invariance via sentinel LOSO; solve per-`(zone, C)` prior-shift EM / BBSE / generative mixture MLE; weight by approved 2027 mooring mix); 1-step unconditional SLD-EM ignoring `C` keeps 0% of Step 1 and misses the call. (S2) "Visual bio-audit sampling surges immediately after any rejected batch for six consecutive clean checks during autocorrelated excursions, inflating raw and strain-stratified rates while causing day-level exchangeable HMMs to under-count every zone"; still leaves 4 dependent steps (reconstruct sequential lot-level clearing streaks from `lot_seq`; fit clean-streak propensity or lot-level MAR-HMM across uninspected gaps; verify 2026 streak calibration and 11.08x within-day jump; project onto approved 2027 strain mix); 1-step `prev_reject` IPW keeps 0% of Step 2 and misses the call. (S3) "Emergency wellboat diversions permanently end before 2027 and pre-empted open stress episodes mid-spell while recovery and mortality hazards follow opposite-signed non-proportional duration shapes across zones"; still leaves 4 dependent steps (treat `W` as independent right-censoring at `t_W` rather than row deletion; estimate cause-specific hazards `h_REC(t)` and `h_LOSS(t)` per zone without proportionality; integrate `S_noW(t^-) h_LOSS(t)` with `h_W = 0`; validate against 2026 duration-quartile conditional mortality shares); 1-step 2-bin median-duration split keeps 0% of Step 3 and misses the call.

Worth: `S1` on `CAL-01`: worth USD 26.65/cage (62.16 -> 88.81, flipping Standard -> Enhanced), 7.1x the honest family spread of USD 3.76 (S1 graded bands: CAL-01 3.37%-5.56%, QUE-03 14.44%-17.65%, CHA-04 35.29%-37.52%). `S2` on `ANC-02`: worth USD 65.90/cage (87.58 -> 153.48, flipping Enhanced -> Intensive; and -13.73 on CHA-04 under Day-HMM flipping Intensive -> Enhanced), 19.0x the honest family spread of USD 3.47 (S2 graded bands: ANC-02 40.32-45.54/1k, MEL-05 28.18-35.02/1k, AYS-07 42.73-49.94/1k). `S3` on `QUE-03`: worth USD 26.08/cage (90.26 -> 64.18, flipping Enhanced -> Standard; and +24.68 on MEL-05 flipping Enhanced -> Intensive), 6.7x the honest family spread of USD 3.89 (S3 graded bands: QUE-03 36.25%-41.74%, CAL-01 25.48%-30.86%, MEL-05 35.89%-40.58%).

Regimes: `S1` conditional label-shift invariance `P(Z|D,C)` is checked directly on the 3 sentinel stations (`SENT-NOR` 7.5%, `SENT-CEN` 20.0%, `SENT-SUR` 34.5%, LOSO RMSE 2.61% vs discriminative 14.00%), cannot be directly verified against `D` on the 7 commercial zones (no commercial qPCR exists), and fails when hydrography `C` is pooled (`ofs_uncond_sld` 2026 cell RMSE 0.9331 vs 0.0373). `S2` sequential-MAR clearing-streak invariance is checked on 2026 held-out streak bins across all 7 zones (RMSE 0.1441 vs 0.6772 GLM / 0.4263 Day-HMM), cannot be verified on uninspected batches directly, and breaks under day-level aggregation (`11.08x` within-day jump refutes exchangeable day HMM) or forward-gap conditioning (`over_fwd_gap` reverses bias to -50%). `S3` cause-specific non-proportional hazard structure is checked on 2026 held-out duration-quartile conditional mortality shares across all 7 zones (RMSE 2.94% vs 23.69% deletion), cannot be verified against unobserved 2027 post-closure outcomes directly, and reverses sign between Late-Loss (`QUE-03`, `CAL-01`, `AYS-07`) and Early-Loss (`MEL-05`, `ANC-02`, `CHA-04`) zones under deletion.

Sharp: (S1) Unobserved: commercial qPCR status `D`; Shortcut: calibrated `P_ref(D|Z,C)` / GLMM `u=0` (`L86`, `N49`) flips CAL-01 UP and CHA-04 DOWN; Over-correction: `Se`-only gross-up (`Sp=1`) flips CAL-01, CIS-06, MEL-05 UP; One-fact shortcut: unconditional SLD-EM ignoring `C` keeps 0% of Step 1 and flips 4 zones; Setting grid: scalar multiplier grid lands <=1/3 graded figures. (S2) Unobserved: uninspected calm-mode batches (~85%); Shortcut: strain GLM (`+160%` on ANC-02) AND arch-9 frontier Day-HMM / Day-Nonparam (`L122`, `-25%` to `-61%` on all 3 graded zones, flipping CHA-04); Over-correction: forward-gap weighting flips ANC-02, CHA-04, AYS-07 DOWN; One-fact shortcut: 1-step `prev_reject` IPW keeps 0% of Step 2 and flips ANC-02; Setting grid: `gap>=K` (`K=2..12`) and scalar multiplier grids each land <=1/3. (S3) Unobserved: counterfactual post-closure outcome of `W`-diverted episodes; Shortcut: covariate-balanced complete-case deletion (`L121`, `min p = 0.155`) flips QUE-03 DOWN and MEL-05 UP; Over-correction: Manski upper bound flips ANC-02 and MEL-05 UP; One-fact shortcut: 2-bin median-duration split keeps 0% of Step 3 and flips QUE-03 and MEL-05; Setting grid: `t<=Tcut` (`0/3`) and scalar multiplier (`1/3`) grids land <=1/3.

Earns: Golden 100; Step 1 lost alone 60 (wrong call); Step 2 lost alone 60 (wrong call); Step 3 lost alone 60 (wrong call); any two hard steps lost 35 (all three pairs <= 45); any single stump fixed alone on reflex 35 (all three wrong call); reflex route 10 (<= 35); rigorous standard route 10 (<= 45); frontier combined (`P_ref + Day-HMM + CC-del`) 10 (<= 45); calibrated 10, generous 10, hedge 10, cutoff 22 (all <= 45, all wrong call).

## Build brief

World: Consorcio Acuicola Austral S.A. (`CAA`), a Chilean marine salmonid aquaculture and biosecurity cooperative operating seven fjord production zones across Los Lagos and Aysen (`CAL-01` Calbuco, `ANC-02` Ancud, `QUE-03` Quellon, `CHA-04` Chaiten, `MEL-05` Melinka, `CIS-06` Cisnes, `AYS-07` Aysen) plus three independent Valdivia Reference Pathology Institute sentinel research stations (`SENT-NOR`, `SENT-CEN`, `SENT-SUR`). Three disjoint 2024-2026 operational systems (optical/eDNA bio-screening + sentinel pathology, harvest batch visual bio-audit, acute environmental stress episode ledger) feed the 2027 Statutory Biosecurity Reserve Allocation under Charter `CAA-BIO-2027` (`USD/cage = 2.0 * pi_pct + 1.0 * r_per_1k + 1.2 * m_pct`, placed against USD 75.00 and USD 125.00 tier thresholds: Standard USD 0.8M, Enhanced USD 2.0M, Intensive USD 3.8M). All frozen simulation streams and estimators import directly from `task6/generator/core.py` (`SEED = 60999`).

Frozen: Never modify `task6/generator/core.py` (`SEED = 60999`, `S1_ZONES`, `S2_ZONES`, `S3_ZONES`, `S1_MU0/DELTA/COV`, `S2_PI_CALM=0.085`, `S2_PI_ALERT=0.82`, `S2_K_CLEAR=6`, `S2_DAYS=1096`, `S2_LOTS_PER_DAY=26`, `S3_N_EP=6000`, `COST_S1_PER_PCT=2.0`, `COST_S2_PER_1K=1.0`, `COST_S3_PER_PCT=1.2`, `TIER_LINES=[75.0, 125.0]`, `TIER_ALLOC_M={0:0.8, 1:2.0, 2:3.8}`). Every golden figure, 12-variant band per step, 1,728-cross Cartesian zero-flip property, 2026 falsification score, and v6 rubric figure (`effort.json`, `figures.json`) must reproduce `core.py` verbatim. Delete stale Architecture 9 files in `task6/generator/` (`effort.json`, `figures.json`, `world.py`, `pack.py`, `docs.py`, `results.py`, `deliver.py`, `writeup.py`, `verify.py`, `checks.py`, `metadata.py`) and rebuild them cleanly for Architecture 10.

Files: Ship 12+ clean realistic files across 3+ categories under `task6/target/`:
1. `CAA_BIO_2027_Reserve_Charter.pdf` (governing standard; Word-to-PDF via LibreOffice/document pipeline so `audit_containers.py` passes!): pins the exact WHAT definitions; the 7 commercial zones, the 3 biological-loss streams, the exact reserve burden formula (`USD 200` per PCR-positive stocked cage, `USD 1,000` per visual bio-audit rejected batch per 1,000 batches, `USD 1,200` per acute-stress mortality loss times the statutory 0.10 alert-exposure factor per stocked cage), the exact tier thresholds (`Standard < USD 75.00 -> USD 0.8M`; `Enhanced USD 75.00 to < USD 125.00 -> USD 2.0M`; `Intensive >= USD 125.00 -> USD 3.8M`, unrounded), the 31 December 2026 permanent expiry of the `EMERGENCY_WELLBOAT_DIVERSION` coastal permit, and the instruction to apply `APPROVED_2027` schedules in `deployment_plan_2027.xlsx`. Never names any statistical method, label shift, CSP-1 rule, or competing-risks formula.
2. `zone_code_crosswalk.csv` (~14 rows): maps legacy Q1-2024 zone codes (e.g., `LL-CALB`, `AY-MELK`) to canonical `CAL-01..AYS-07` codes and station metadata.
3. `sentinel_pcr_reference_2024_2026.csv` (10,800 rows from `core.simulate_step1(SEED+1)["sent"]`): `specimen_id`, `station_id` (`SENT-NOR/CEN/SUR`), `sample_date`, `year`, `hydrographic_regime`, `mucus_reflectance_z1`, `swim_dispersion_z2`, `edna_fluor_z3`, `pcr_status` (`POSITIVE`, `NEGATIVE`).
4. `cage_bioscreening_2024_2026.csv` (~147,500 rows = 147,000 canonical from `core.simulate_step1(SEED+1)["comm"]` + ~500 exact duplicate ingestion rows & legacy Q1-2024 zone codes): `screening_id`, `zone_code`, `screen_date`, `year`, `hydrographic_regime`, `mucus_reflectance_z1`, `swim_dispersion_z2`, `edna_fluor_z3`. Never carries `pcr_status` (`POSITIVE`, `NEGATIVE`)!
5. `harvest_batch_roster_2024_2026.csv` (~200,100 rows = 199,472 canonical from `core.simulate_step2(SEED+2)` + ~628 exact duplicate rows & legacy Q1-2024 zone codes): `batch_id`, `zone_code`, `production_date`, `year`, `lot_seq` (`1..28496`), `stock_strain` (`ATLANTIC_STD`, `COHO_HIGH_SENS`).
6. `visual_bioaudit_log_2024_2026.csv` (~38,500 rows = inspected subset `insp==1` from `core.simulate_step2(SEED+2)` + ~150 exact duplicate rows): `audit_id`, `batch_id`, `zone_code`, `audit_date`, `audit_outcome` (`PASS`, `REJECT`), `inspector_team`. Never carries `streak_clean`, `pi_t`, `z_state`, or `CSP-1` tags!
7. `stress_episode_ledger_2024_2026.csv` (~45,200 rows = 42,000 terminal episodes from `core.simulate_step3(SEED+3)` + ~3,200 non-terminal interim `MONITORING_HOLD` log entries that precede terminal exits on the same `episode_id` and must be filtered to terminal resolution rows + legacy Q1-2024 zone codes): `episode_id`, `zone_code`, `onset_date`, `resolution_date`, `year`, `duration_days` (0.1-day precision from `t_cont`), `biomass_tonnes`, `water_depth_m`, `cage_class`, `record_status` (`TERMINAL_EXIT` vs `MONITORING_HOLD`), `exit_outcome` (`RECOVERED`, `MORTALITY_LOSS`, `EMERGENCY_WELLBOAT_DIVERSION`, `IN_PROGRESS`).
8. `deployment_plan_2027.xlsx` (multi-sheet workbook with `APPROVED_2027` and superseded `DRAFT_2026` sheets): per-zone 2027 planned `hydrographic_regime` shares (`plan_c`), 2027 planned `stock_strain` shares (`w_2027`), planned stocked cages, and statutory 0.10 stress-alert exposure factor.
9. `board_biosecurity_minutes_nov2026.docx` (realistic operational memo from Rodrigo Fuentes & Ignacio Valenzuela noting the expiry of coastal wellboat diversion permits on 31 Dec 2026, Valdivia Pathology's continued sentinel qPCR program, and the upcoming Trustees' reserve appropriation; zero method hints or pre-computed figures!).
10. Unlabelled distractor #1: `feed_conversion_and_pellet_prices_2024_2026.csv` (~5,000 rows: monthly zone feed vendor prices and FCR; realistic domain table, unused).
11. Unlabelled distractor #2: `fjord_surface_weather_buoys_2024_2026.csv` (~7,672 rows: daily wind speed, wave height, and surface precipitation from coastal buoys; realistic domain table, unused).
12. Unlabelled distractor #3: `wellboat_charter_tariff_schedule_2024_2026.xlsx` (historical vessel charter day-rates and fuel surcharges; realistic domain file, unused).

Never filed: Never file any true simulation parameters (`S1_MU0`, `S1_DELTA`, `S1_COV`, `pi_c`, `q0_s/h`, `q1_s/h`, `p01`, `p10`, `pi_calm`, `pi_alert`, `k_clear`, `k_r/l/w`, `l_r/l/w`), any latent column (`d_latent`, `z_state`, `streak_clean`, `pi_t`, `t_r/l/w`), any `CSP-1` / `label shift` / `prior shift` / `Saerens` / `BBSE` / `Aalen-Johansen` / `Weibull` / `competing risks` vocabulary in any pack file, any data dictionary or README explaining the pack, or any commercial zone qPCR label.

Goldens: Deliver two clean analyst-grade deliverables matching `prompt.txt`: (1) `caa_2027_reserve_allocation.csv` (one row per zone plus consortium total row: `zone_code`, `zone_name`, `s1_pcr_prevalence_pct`, `s2_bioaudit_reject_per_1k`, `s3_postclosure_mortality_pct`, `burden_s1_usd`, `burden_s2_usd`, `burden_s3_usd`, `total_burden_usd_per_cage`, `reserve_tier`, `reserve_allocation_usd_m`), and (2) `caa_2027_biosecurity_reserve_model.xlsx` (multi-sheet dynamic Excel workbook with shared strings, live Excel formulas, clean formatting, embedded charts, and tabs: `Executive_Summary`, `Step1_Pathogen_Prevalence`, `Step2_BioAudit_Rejects`, `Step3_Stress_Mortality`, `Verification_2026`, `Sensitivity_and_Rivals`, `Routes_Comparison`). Every number asserted against `figures.json` via `figures_check.py`.

Free: Non-persona operational names (vessels, buoy codes, inspector team codes, feed vendors), document typography and prose tone, Layer 1 date-format / whitespace realism, and chart layout in the golden workbook.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 subclinical qPCR pathogen prevalence (%) across zones via conditional label-shift deconvolution (`P(Z given D, C)` invariant) | hard | S1 | CAL-01 4.47% [3.37%, 5.56%], QUE-03 15.88% [14.44%, 17.65%], CHA-04 36.28% [35.29%, 37.52%] (and full 7-zone vector) | 25.0 |
| Independent step 2: 2027 visual bio-audit rejection rate (per 1,000 batches) via sequential-MAR lot-level IPW/AIPW/MAR-HMM | hard | S2 | ANC-02 41.20/1k [40.32, 45.54], MEL-05 30.97/1k [28.18, 35.02], AYS-07 44.58/1k [42.73, 49.94] (and full 7-zone vector) | 25.0 |
| Independent step 3: 2027 post-closure acute-stress mortality probability (%) per alert episode via non-proportional competing-risks cause-specific hazards | hard | S3 | QUE-03 39.41% [36.25%, 41.74%], CAL-01 26.83% [25.48%, 30.86%], MEL-05 38.48% [35.89%, 40.58%] (and full 7-zone vector) | 25.0 |

Pair test: From `core.py` (`PASS steps independent`): every Step 1 figure (`S1_CAL-01`, `S1_QUE-03`, `S1_CHA-04`) is completely unmoved when `S2` or `S3` is lost; every Step 2 figure (`S2_ANC-02`, `S2_MEL-05`, `S2_AYS-07`) is completely unmoved when `S1` or `S3` is lost; every Step 3 figure (`S3_QUE-03`, `S3_CAL-01`, `S3_MEL-05`) is completely unmoved when `S1` or `S2` is lost. Dropping Step 1 alone moves CAL-01 to USD 88.81 (Enhanced) and CHA-04 to USD 108.84 (Enhanced), call `(1,2,1,1,0,1,1)` wrong (60/100); dropping Step 2 alone moves ANC-02 to USD 153.48 (Intensive), call `(2,2,0,2,0,1,1)` wrong (60/100); dropping Step 3 alone moves QUE-03 to USD 64.18 (Standard) and MEL-05 to USD 134.01 (Intensive), call `(1,2,0,2,0,2,0)` wrong (60/100); dropping any two hard steps gives calls `S1+S2: (2,2,1,1,0,1,1)`, `S1+S3: (2,1,1,2,0,2,0)`, `S2+S3: (2,2,0,2,0,2,0)`; all wrong and all earning 35/100.

Combine: Each zone's projected 2027 composite reserve burden per stocked cage combines the three independent step outputs additively under `CAA-BIO-2027` Sec 1.3 (`B_g = 2.0 * pi_g_pct + 1.0 * r_g_per_1k + 1.2 * m_g_pct`) and assigns the statutory reserve tier against USD 75.00 and USD 125.00 (`Standard USD 0.8M`: CAL-01, CIS-06; `Enhanced USD 2.0M`: ANC-02, QUE-03, MEL-05; `Intensive USD 3.8M`: CHA-04, AYS-07; total USD 15.2M). Combine totals (`B_g`) are never graded as step items; only the Final Recommendation (15 pts) and each step's own native figures (25 pts each) are graded.

Points shape: Three all-hard independent steps at 25.0 pts each (total 75.0 pts, each within 20 to 30; two criteria per step at 12.5 pts each, largest item 12.5 < 20), plus Final Recommendation 15.0 pts and Instruction Following 10.0 pts = 100.0 pts. One hard step lost earns 60; any two hard steps lost earn 35 (<= 45); reflex route, rigorous standard route, and frontier combined (`P_ref + Day-HMM + CC-del`) each earn 10 (<= 35).

## Alternative paths

Valid routes: Every step has 12 distinct, mathematically sound estimators that all land inside its tight band and produce zero call flips across all `12 x 12 x 12 = 1,728` Cartesian combinations (worst Cartesian margin USD 7.46 on CAL-01):
- Step 1 (6 representative valid routes of 12): (1) Conditional Saerens-Latinne-Decaestecker (2002) EM with logistic base per `C` (golden: CAL-01 4.47%, QUE-03 15.88%, CHA-04 36.28%); (2) Conditional SLD-EM with quadratic/interacted logistic base (4.79%, 15.93%, 36.20%); (3) Conditional Lipton-Wang-Smola (2018) soft BBSE (4.45%, 15.87%, 37.15%); (4) Conditional 8-bin overdetermined GLS BBSE (3.89%, 15.90%, 35.82%); (5) Conditional 3D Multivariate-Gaussian Mixture MLE (4.67%, 15.89%, 36.20%); (6) Conditional nonparametric Fisher-score KDE Mixture MLE (3.74%, 14.97%, 35.93%).
- Step 2 (6 representative valid routes of 12): (1) Sequential-MAR Hajek IPW on `(zone, strain, streak_clean 0..6+)` (golden: ANC-02 41.20/1k, MEL-05 30.97/1k, AYS-07 44.58/1k); (2) Unnormalized Horvitz-Thompson IPW (41.19, 31.08, 43.93); (3) Direct sequential post-stratification over `(strain, streak_clean)` (41.19, 30.98, 44.40); (4) Logistic propensity-score IPW (42.45, 31.23, 45.16); (5) Doubly-robust AIPW (42.26, 31.23, 45.09); (6) Batch-sequence ignorable-MAR 2-state HMM stepping `P^gap` across uninspected gaps (41.63, 33.88, 44.37).
- Step 3 (6 representative valid routes of 12): (1) Exact 0.1-day event-time Aalen-Johansen cause-specific integration with `W` right-censored and `h_W=0` (golden: QUE-03 39.41%, CAL-01 26.83%, MEL-05 38.48%); (2) Daily discrete product-limit cause-specific integration (39.98%, 26.93%, 38.20%); (3) Weekly 7-day piecewise-constant cause-specific hazards (40.27%, 29.97%, 36.67%); (4) Equal-event 12-bin quantile piecewise-exponential (37.16%, 26.52%, 39.80%); (5) Per-zone parametric Weibull cause-specific MLE (38.99%, 26.39%, 39.55%); (6) Person-period smooth log-time spline Poisson hazard GLM (40.36%, 27.35%, 38.30%).

Wrong approaches:
1. Rigorous standard / calibrated discriminative + strain GLM + complete-case deletion (`rigorous` / `calibrated`): fits calibrated `P_ref(D|Z,C)` (CAL-01 17.79%, CHA-04 22.09%), strain-stratified visual GLM (ANC-02 107.10/1k, AYS-07 85.78/1k), and deletes discontinued `W` rows after verifying covariate balance `p >= 0.155` (QUE-03 17.67%, MEL-05 59.04%), mis-tiering 4 of 7 zones (`CAL-01` Enhanced, `ANC-02` Intensive, `MEL-05` Intensive, `QUE-03` Standard; total USD 16.0M vs USD 15.2M; earns 10/100). Ruled out by 2026 falsification: F1 sentinel LOSO RMSE 14.00% vs 2.61%, F2 streak RMSE 0.6772 vs 0.1441, F3 duration-quartile RMSE 23.69% vs 2.94% (composite 5.17x worse).
2. Frontier-solver combined trap (`P_ref(D|Z,C)` + day-level 2-state Binomial HMM + complete-case deletion): mirrors the exact arch-9 (`L122`) and ag_task12 (`L121`) frontier failures; aggregates sequential bio-audit logs to production-day grain (`Binomial(N_insp, q_state)`) corroborated by day-weighted `E[R_d/N_insp,d]`, collapsing all three graded Step 2 zones by -25% to -61% (`ANC-02` 31.03/1k, `MEL-05` 12.06/1k, `AYS-07` 25.21/1k) and flipping `CHA-04` to Enhanced (`123.50`) even on its own; combined with S1/S3 shortcuts it mis-tiers 3 zones (`QUE-03` Standard, `CHA-04` Enhanced, `AYS-07` Enhanced; total USD 11.2M vs USD 15.2M; earns 10/100). Ruled out by the 11.08x same-day pre-first-reject vs post-first-reject inspection jump (`0.0733 -> 0.8114`) directly contradicting day-level exchangeability (1.00x), plus F1/F2/F3 composite 4.59x worse.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 archives: 10,800 sentinel qPCR rows, 147,000 deduplicated commercial bio-screenings, 199,472 deduplicated sequential batches, 42,000 terminal stress episodes (excluding interim MONITORING_HOLD rows), legacy zone codes mapped, APPROVED_2027 mixes loaded | assembly-reconciliation | CAA-BIO-2027 Sec 1.2 and exact primary-key deduplication / crosswalk tables | exact | narrow look: leaves duplicate rows, interim MONITORING_HOLD records, or DRAFT_2026 mixes in place | - | Step-by-Step only (0 pts; archive conformance inside IF 10 pts) |
| R2 | Step 1 expected 2027 subclinical qPCR-positive prevalence (%): CAL-01 4.47%, QUE-03 15.88%, CHA-04 36.28% (full 7-zone vector: 4.47, 5.82, 15.88, 36.28, 16.09, 6.98, 35.81) | missingness-measurement | CAA-BIO-2027 Sec 2.1 (`APPROVED_2027` hydrographic mix) and F1 sentinel LOSO / 2026 unlabeled `Z given C` fit | CAL-01 3.37%-5.56%, QUE-03 14.44%-17.65%, CHA-04 35.29%-37.52% (12 conditional label-shift variants) | method shortcut: applies calibrated discriminative `P_ref(D given Z, C)` / GLMM `u=0` directly to commercial zones (17.79%, 19.19%, 22.09%), or runs unconditional SLD-EM ignoring hydrography `C` (19.81%, 11.85%, 18.32%) | R1 | Step 1 result (25.0 pts: S1_CAL-01 12.5; S1_QUE-03 + S1_CHA-04 12.5) |
| R3 | Step 2 expected 2027 visual bio-audit rejection rate (per 1,000 batches): ANC-02 41.20/1k, MEL-05 30.97/1k, AYS-07 44.58/1k (full 7-zone vector: 21.03, 41.20, 11.22, 23.95, 30.97, 16.91, 44.58) | modeling | CAA-BIO-2027 Sec 2.2 (`APPROVED_2027` strain mix) and F2 2026 clean-streak propensity calibration | ANC-02 40.32-45.54, MEL-05 28.18-35.02, AYS-07 42.73-49.94 (12 sequential-MAR variants) | method shortcut: fits strain-stratified GLM on inspected batches (107.10, 37.47, 85.78/1k) or aggregates to day-level 2-state Binomial HMM + day-weighted ratio (31.03, 12.06, 25.21/1k) | R1 | Step 2 result (25.0 pts: S2_ANC-02 12.5; S2_MEL-05 + S2_AYS-07 12.5) |
| R4 | Step 3 expected 2027 post-closure acute-stress mortality probability (%) per alert episode: QUE-03 39.41%, CAL-01 26.83%, MEL-05 38.48% (full 7-zone vector: 26.83, 28.96, 39.41, 33.93, 38.48, 16.55, 30.85) | modeling | CAA-BIO-2027 Sec 2.3 (31 Dec 2026 expiry of `EMERGENCY_WELLBOAT_DIVERSION`) and F3 2026 duration-quartile fit | QUE-03 36.25%-41.74%, CAL-01 25.48%-30.86%, MEL-05 35.89%-40.58% (12 cause-specific competing-risks variants) | method shortcut: deletes discontinued `W` rows after verifying covariate balance (`min p=0.155`), filing complete-case / baseline-covariate GLM (17.67%, 20.54%, 59.04%), or applies coarse 2-bin median split (21.92%, 22.09%, 57.55%) | R1 | Step 3 result (25.0 pts: S3_QUE-03 12.5; S3_CAL-01 + S3_MEL-05 12.5) |
| R5 | Held-out 2026 native-unit verification suite: F1 LOSO 2.61% & `Z given C` RMSE 0.0373; F2 streak RMSE 0.1441 & within-day jump 11.08x (`0.0733 -> 0.8114`); F3 duration-quartile RMSE 2.94% (composite ratio 1.00 vs 4.59 frontier combined, 5.17 rigorous) | validation | 2024-2025 fit evaluated strictly on observable 2026 data (zero target leakage) | F1 <0.06, F2 <0.25 & jump >8x, F3 <4.5% | self-confirming check: checks pooled sentinel CV AUC/ECE, corroborates day-HMM with day-weighted `E[R_d/N_insp,d]`, and checks baseline covariate balance on `W` without testing cross-station prior shift, within-day clean-streak jumps, or duration-quartile hazard crossings | R2, R3, R4 | Verification check (supporting R2-R4; 0 separate rubric pts) |
| R6 | Final 2027 Statutory Biosecurity Reserve Tier Allocation: USD 15.2M total; Standard (USD 0.8M each, <USD 75): CAL-01 (USD 62.16), CIS-06 (USD 50.73); Enhanced (USD 2.0M each, USD 75-<125): ANC-02 (USD 87.58), QUE-03 (USD 90.26), MEL-05 (USD 109.33); Intensive (USD 3.8M each, >=USD 125): CHA-04 (USD 137.23), AYS-07 (USD 153.22) | synthesis | CAA-BIO-2027 Sec 1.3 statutory weights (`2.0*S1 + 1.0*S2 + 1.2*S3`) and unrounded tier cuts (`75.0`, `125.0`) | exact 7-zone tier vector (0 flips across 1,728 Cartesian variants; nearest margin 3.23x spread) | unfinished chain: combines shortcut rates into mis-tiered allocations (rigorous USD 16.0M mis-tiering 4 zones; frontier combined USD 11.2M mis-tiering 3 zones) | R2, R3, R4 | Final Recommendation (15.0 pts) |

Carry-forward: Step 1 (`R2`: `S1_CAL-01`, `S1_QUE-03`, `S1_CHA-04`) moves only with `S1`; Step 2 (`R3`: `S2_ANC-02`, `S2_MEL-05`, `S2_AYS-07`) moves only with `S2`; Step 3 (`R4`: `S3_QUE-03`, `S3_CAL-01`, `S3_MEL-05`) moves only with `S3`. Zero cross-step grading exists; `R6` combines `R2`, `R3`, `R4` strictly at the Final Recommendation (15 pts).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 2024-2026 archives | Missed | Right | Right |
| R2 Step 1 conditional label-shift qPCR prevalence | Missed | Missed | Right |
| R3 Step 2 sequential-MAR visual bio-audit rate | Missed | Missed | Right |
| R4 Step 3 post-closure competing-risks mortality | Missed | Missed | Right |
| R5 2026 native-unit verification suite | Missed | Missed | Right |
| R6 2027 reserve tier allocation (USD 15.2M) | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "Visual bio-audit sampling surges immediately after any rejected batch for six consecutive clean checks during autocorrelated excursions, inflating raw and strain-stratified rates while causing day-level exchangeable HMMs to under-count every zone"; rescues 1 of 6 results (each stump alone rescues at most 1 of 6 results, moving v6 score from 10 to 35, strictly under a third of points).
Pair estimate: 10.0

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Composite reserve burden formula (`USD/cage`) | (a) Statutory weighted sum `200*pi + 1000*(r/1000) + 1200*0.10*m`; (b) Unweighted sum of raw exception rates; (c) Zone-variable historical alert rate instead of statutory 0.10 allowance | Statutory formula `2.0*pi_pct + 1.0*r_per_1k + 1.2*m_pct` | Filed literally in `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3 and `deployment_plan_2027.xlsx` (`APPROVED_2027` statutory 0.10 stress exposure) |
| SF2 | Tier boundary rounding (`USD 75.00`, `USD 125.00`) | (a) Unrounded comparison (`< 75.00`, `75.00 <= x < 125.00`, `>= 125.00`); (b) Rounded to nearest dollar | Unrounded comparison | Filed literally in `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3; also `same call` because worst Cartesian margin across all 1,728 variants is USD 7.46 (CAL-01) |
| SF3 | 2027 deployment mix schedule | (a) `APPROVED_2027` tab; (b) `DRAFT_2026` tab; (c) Historical 2024-2026 empirical mix | `APPROVED_2027` tab in `deployment_plan_2027.xlsx` | Filed literally in `CAA_BIO_2027_Reserve_Charter.pdf` Sec 2.1-2.2 and `board_biosecurity_minutes_nov2026.docx` |
| SF4 | Step 1 transport assumption (Label Shift vs Covariate Shift) | (a) Conditional label shift `P(Z given D, C)` invariant; (b) Discriminative covariate shift `P(D given Z, C)` invariant; (c) Unconditional label shift `P(Z given D)` invariant | Conditional label shift `P(Z given D, C)` invariant | Ruled out by named data: F1 sentinel LOSO RMSE (2.61% vs 14.00% discriminative) and 2026 commercial unlabeled `E[z_1 given g, C]` cell RMSE (0.0373 vs 0.1025 discriminative, 0.9331 unconditional) |
| SF5 | Step 1 conditional label-shift estimator family | SLD-EM (logit/quad/ridge/recent), hard/soft/4/8/12-bin BBSE, 3D MVN MLE, Fisher-KDE MLE, moment-matching | Conditional SLD-EM (logit base) | `same call` across all 12 estimators (max S1 spread 0.91 pp on CAL-01, 1.24 pp on QUE-03, 0.87 pp on CHA-04; all inside bands) |
| SF6 | Step 2 sampling-bias correction grain | (a) Sequential lot-level MAR (`streak_clean` IPW/AIPW/lot-HMM); (b) Day-level 2-state Binomial HMM; (c) Strain-stratified inspected GLM | Sequential lot-level MAR Hajek IPW | Ruled out by named data: F2 2026 streak calibration RMSE (0.1441 vs 0.6772 GLM, 0.4263 Day-HMM) and 11.08x within-day pre/post-reject inspection jump (`0.0733 -> 0.8114`) refuting day-level exchangeability |
| SF7 | Step 2 sequential-MAR estimator family | Hajek IPW, HT IPW, pooled-pi IPW, streak-7/8 IPW, recent IPW, post-stratification, logistic IPW, AIPW, lot-level MAR-HMM, strain-cell IPW, year-stratified IPW | Sequential-MAR Hajek IPW (`streak_clean 0..6+`) | `same call` across all 12 estimators (max spread 3.47/1k on ANC-02, 2.91/1k on MEL-05, 4.16/1k on AYS-07; all inside bands) |
| SF8 | Step 3 treatment of expired `EMERGENCY_WELLBOAT_DIVERSION` (`W`) | (a) Independent right-censoring at `t_W` in non-proportional cause-specific hazard integration (`h_W=0`); (b) Complete-case row deletion (`LOSS/(REC+LOSS)`); (c) Count `W` as non-loss (`LOSS/all`); (d) Manski upper bound (`(LOSS+W)/all`) | Non-proportional cause-specific hazard integration (`W` right-censored at `t_W`) | Filed policy (`CAA_BIO_2027_Reserve_Charter.pdf` Sec 2.3 closes `W` on 31 Dec 2026) plus named data: `min p = 0.155` covariate balance confirms conditional independence given duration, while F3 2026 duration-quartile RMSE (2.94% vs 23.69% deletion, 29.74% direct) proves opposite-signed non-proportional hazards |
| SF9 | Step 3 cause-specific survival estimator family | Exact 0.1-day Aalen-Johansen, daily PL, daily exp-hazard, 3d/5d/7d piecewise-constant, 12-bin quantile piecewise-exp, Weibull MLE, Log-logistic MLE, spline Poisson GLM, covariate-adjusted Weibull, recent window | Exact 0.1-day event-time Aalen-Johansen | `same call` across all 12 estimators (max spread 2.25 pp on QUE-03, 3.14 pp on CAL-01, 1.81 pp on MEL-05; all inside bands) |
| SF10 | Non-terminal `MONITORING_HOLD` rows in stress ledger | (a) Filter to `record_status == TERMINAL_EXIT` (1 row per episode); (b) Count interim rows as episodes | Filter to terminal resolution rows (`TERMINAL_EXIT`, 42,000 episodes) | Filed literally in `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.2 (each stress episode counted once at terminal resolution) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Subclinical PCR unit reserve cost | USD 200 per PCR-positive cage (`2.0 * pi_pct`) | `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3 |
| Visual bio-audit rejection unit reserve cost | USD 1,000 per rejected batch (`1.0 * r_per_1k`) | `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3 |
| Acute-stress mortality unit reserve cost & statutory alert exposure | USD 1,200 per loss x 0.10 episodes/cage (`1.2 * m_pct`) | `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3 and `deployment_plan_2027.xlsx` (`APPROVED_2027`) |
| Reserve tier thresholds & statutory allocations | `< USD 75.00` Standard (USD 0.8M); `USD 75.00 to < USD 125.00` Enhanced (USD 2.0M); `>= USD 125.00` Intensive (USD 3.8M), unrounded | `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3 |
| Wellboat diversion permit expiry date | 31 December 2026 (`h_W = 0` in 2027) | `CAA_BIO_2027_Reserve_Charter.pdf` Sec 2.3 and `board_biosecurity_minutes_nov2026.docx` |
| Approved 2027 hydrographic regime & stock-strain mixes | Per-zone `plan_c` and `w_2027` vectors | `deployment_plan_2027.xlsx` (`APPROVED_2027` sheet) |
| Step 1 conditional sensor distributions `P(Z given D, C)` and commercial prevalences `pi_{g,c}` | Estimated from data (CAL-01 4.47%, QUE-03 15.88%, CHA-04 36.28%) | 12-estimator conditional label-shift family on `sentinel_pcr_reference_2024_2026.csv` and `cage_bioscreening_2024_2026.csv` (measured max spread 1.24 pp) |
| Step 2 adaptive propensity `pi(streak_clean)` & batch rejection rates | Estimated from data (ANC-02 41.20/1k, MEL-05 30.97/1k, AYS-07 44.58/1k) | 12-estimator sequential-MAR family on `harvest_batch_roster_2024_2026.csv` and `visual_bioaudit_log_2024_2026.csv` (measured max spread 4.16/1k) |
| Step 3 non-proportional cause-specific hazards `h_REC(t), h_LOSS(t)` | Estimated from data (QUE-03 39.41%, CAL-01 26.83%, MEL-05 38.48%) | 12-estimator competing-risks survival family on `stress_episode_ledger_2024_2026.csv` (measured max spread 3.14 pp) |

Variant battery: 1,728 Cartesian variants (12 variants of every modelled transport, 48 structured variants in `core.py`, varying S1 base classifier / BBSE binning / MVN / KDE / moment-matching / window, S2 Hajek / HT / pooled-pi / streak depth / post-stratification / logistic IPW / AIPW / lot-level MAR-HMM / window, and S3 exact AJ / daily PL / piecewise bin width / quantile bins / Weibull / Log-logistic / spline Poisson / covariate Weibull / window), all filing one answer (flips = 0, worst Cartesian margin USD 7.46 on CAL-01, nearest golden margin 3.23x spread on MEL-05).

## Deep reasoning
- Task type: `robustness-analysis` in `general-statistics-data-science` serving `descriptive-distribution`.
- Domain test: Every graded step is a pure statistical distribution-shift and robustness-analysis problem (conditional label-shift prior adaptation `P(Z|D,C)` vs covariate-shift discriminative shrinkage; sequential-MAR adaptive sampling inverse-propensity/state-space estimation vs post-outcome block-level HMM collider bias; non-proportional competing-risks cause-specific hazard integration under route pre-emption) grounded in Patagonian marine aquaculture pathology, bio-audit, and acute-stress physics.
- Swap: Swapping nouns to another domain breaks the hydrographic salinity/turbidity shifts on optical/eDNA channels (`ESTUARINE_LOW_SAL / OCEANIC_HIGH_SAL`), the sequential harvest bio-audit strain-campaign protocol, and the expired coastal live-wellboat diversion permit.
- Where the weight sits: `hard-to-measure`; estimating three unobserved 2027 risk distributions where standard ML/GLM/HMM/complete-case tools pass every single-file diagnostic yet fail catastrophically.
- Layer 1: Legacy Q1-2024 zone codes (`zone_code_crosswalk.csv`), exact duplicate rows in bio-screening and batch archives, interim `MONITORING_HOLD` rows in the stress ledger, superseded `DRAFT_2026` tab in `deployment_plan_2027.xlsx`.
- Not one thing: Three independent all-hard steps on three distinct axes (`what`, `who`, `when`), each opening a different zone (`CAL-01`, `ANC-02`, `QUE-03`), with 7 distinct wrong calls across the 7 lattice subsets and 10/100 on reflex/rigorous/frontier-combined.
- One-fact test: Coded and proved in `core.py`: all three 1-step post-hint shortcuts (unconditional SLD-EM ignoring `C`, 1-step `prev_reject` IPW, 2-bin median-duration split) miss the call AND keep 0% of their step.
- Not semantics: Every definition, unit weight, threshold, expiry date, and schedule tab is pinned literally in `CAA_BIO_2027_Reserve_Charter.pdf` and `deployment_plan_2027.xlsx`.
- Not rule application: Applying every written rule in `CAA_BIO_2027_Reserve_Charter.pdf` verbatim on clean data still leaves all three statistical distribution-shift estimation problems unsolved.
- Estimand: Expected 2027 per-cage reserve burden (`2.0*pi_pct + 1.0*r_per_1k + 1.2*m_pct`) placed against USD 75.00 and USD 125.00 under `CAA_BIO_2027_Reserve_Charter.pdf` Sec 1.3.
- No decoy: Zero planted decoys, zero conflicting memos, zero hidden rules.
- No replay: No shipped file reveals target commercial qPCR status, uninspected batch defects, or 2027 post-closure outcomes.
- Pinned: All 6 statutory WHAT constants are filed literally; all 3 modelled transports are pinned by 12-variant convergent estimator families (`0/1,728` flips).
- Run forecast: A 2-hour frontier solver falls into calibrated discriminative `P_ref(D|Z,C)` / GLMM `u=0` on Step 1 (`L86`), day-level 2-state Binomial HMM + nonparametric day-weighted check on Step 2 (`L122`), and covariate-balanced complete-case deletion on Step 3 (`L121`), scoring 10/100 (or 35/100 if it miraculously solves one of the three).
- Strategy label: `composition_mix` (with `route_pre_emption`, `competing_risks`, `source_bias_calibrated_on_checked_cases`, `label_observed_by_outcome`).
- Lesson: Conditional label-shift prior adaptation, hardened sequential-MAR adaptive sampling, and non-proportional competing-risks hazard integration under discontinued exit route.
- Depth level: 5 (three independent all-hard analytical steps on three distinct axes, zero shallow hidden factors, 10/100 on reflex/rigorous/frontier-combined).

## Hidden factor record
No hidden factor: every distortion (conditional sensor label shift across hydrographic regimes, sequential-MAR adaptive bio-audit sampling, and non-proportional competing-risks pre-emption under an expired wellboat permit) is a real, universal statistical property across all seven fjord zones with zero planted defects or single-unit catches.

## Frontier check
- Precedents: `L86`, `N49` (Step 1: prevalence-dependent discriminative posterior transferred across shifted priors instead of invariant class-conditional likelihood); `L122`, `L97` (Step 2: sequential lot-level CSP-1 aggregated to day-level exchangeable Binomial HMM + day-weighted check, collapsing all graded zones); `L121`, `L56` (Step 3: discontinued competing exit deleted after verifying baseline covariate balance while ignoring opposite-signed non-proportional duration hazards).
- Shallow path checks: Step 1 calibrated `P_ref(D|Z,C)` passes 5-fold CV AUC ~0.81 and ECE <0.005 on sentinel data (refuted by sentinel LOSO RMSE 14.00% vs 2.61% and 2026 unlabeled `Z|C` RMSE 0.1025 vs 0.0373); Step 2 day-level Binomial HMM is self-corroborated by nonparametric day-weighted `E[R_d/N_insp,d]` (refuted by 11.08x within-day pre/post-reject jump and 2026 clean-streak RMSE 0.4263 vs 0.1441); Step 3 complete-case deletion passes all 21 covariate balance KS/chi2 tests across biomass, depth, and year (`min p = 0.155`, refuted by 2026 duration-quartile RMSE 23.69% vs 2.94%).
- Assumption made false: (S1) Covariate shift (`P(D|Z,C)` invariant) is false while conditional label shift (`P(Z|D,C)` invariant) holds, tested on `sentinel_pcr_reference_2024_2026.csv` and `cage_bioscreening_2024_2026.csv`; (S2) Day-level exchangeability of `(N_insp,d, R_d)` given latent day state is false because `N_insp,d` is an endogenous post-outcome descendant of within-day rejects, tested on `harvest_batch_roster_2024_2026.csv` + `visual_bioaudit_log_2024_2026.csv`; (S3) Conditional independence of `W` from latent standard outcome ignoring duration (or proportional cause-specific hazards) is false because `h_REC(t)` and `h_LOSS(t)` cross non-proportionally, tested on `stress_episode_ledger_2024_2026.csv`.
- Forcing: Golden `(1, 2, 0, 2, 0, 1, 1)` holds across all 48 structured variants and all 1,728 Cartesian crosses with worst Cartesian margin USD 7.46 (CAL-01) and nearest golden margin 3.23x spread (MEL-05); every single stump drop, pair drop, reflex, rigorous, frontier-combined, over-correction, one-fact shortcut, and all 10 run routes file wrong calls.
- Noun swap: Nearest task on `skeleton.py` is `task38` (`severity none`: different decision form `allocation_under_budget` vs `ranked_list_under_cap`, 0 shared mechanism slugs, only 1 of 4 lessons shared `route_pre_emption` in a completely different competing-risks survival world).
- Run routes: All four required run routes + 6 further settings implemented in `core.py`: `calibrated` (10/100, wrong), `generous` (10/100, wrong), `hedge` (10/100, wrong), `cutoff` (22/100, wrong), `cutoff:s1_035_s2_gap4_s3_t30` (wrong), `cutoff:s1_065_s2_gap8_s3_t60` (wrong), `generous:frontier_day_hmm_comb` (10/100, wrong), `generous:frontier_s2_hmm_only` (wrong; flips CHA-04 alone), `generous:frontier_s2_nonparam_only` (wrong), `calibrated:s1_only_disc` (wrong).
- Validation handles: Zero shipped files observe target commercial qPCR `D`, uninspected harvest batches, or post-closure 2027 stress exits; `sentinel_pcr_reference_2024_2026.csv` covers 3 disjoint sentinel stations only, and applying its calibrated `P_ref(D|Z,C)` directly to commercial zones IS the failing `calibrated` route (10/100).
- Forward window: 2027 carries approved hydrographic mooring mix shifts (`plan_c` in `deployment_plan_2027.xlsx`), approved stock-strain mix shifts (`w_2027`), and permanent regulatory closure of `EMERGENCY_WELLBOAT_DIVERSION` (`h_W = 0` after 31 Dec 2026), so historical means (`direct`: USD 108.60 CAL-01, 179.70 ANC-02, 59.06 QUE-03) miss 5 of 7 zones.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Conditional Label-Shift Quantification (`P(Z given D, C)` invariant vs `P_ref(D given Z, C)`) | Calibrated discriminative classifier / GLMM (`u=0`) trained on sentinel qPCR transfers to commercial zones with different prior prevalence (`L86`, `N49`) | Leave-one-sentinel-station-out validation on `sentinel_pcr_reference_2024_2026.csv` (14.00% vs 2.61%) + 2026 commercial unlabeled `E[z_1 given g, C]` cell fit on `cage_bioscreening_2024_2026.csv` | None (clears all 23 tests; survives 2-hour JAX/SciPy solver) | kept |
| S2 Hardened Sequential-MAR Adaptive Bio-Audit (`L122` class, zero `KYO-02` masking) | Strain GLM on inspected batches OR day-level 2-state Binomial HMM + day-weighted ratio removes adaptive sampling bias (`L122`, `L97`) | Lot-level sequential clearing streak `0..6+` reconstruction across `harvest_batch_roster_2024_2026.csv` + `visual_bioaudit_log_2024_2026.csv` showing 11.08x within-day jump | None (proven 0/25 killer on 2026-12-10; 0/3 Day-HMM hits) | kept |
| S3 Non-Proportional Competing-Exit Duration Hazards Under Discontinued Route `W` (`L121` class) | Covariate-balanced discontinued exit `W` (`min p=0.155`) can be deleted as ignorable (`L121`, `L56`) | Held-out 2026 duration-quartile conditional mortality share `P(LOSS given REC or LOSS, T in Q_k)` on `stress_episode_ledger_2024_2026.csv` (23.69% vs 2.94% RMSE) | None (proven 0/25 killer on 2026-12-10) | kept |
| Rejected candidate: Dual-system capture-recapture with site blackout calendar (`L120`) | Pooled Lincoln-Petersen ignores temporal capture correlation | Site freeze schedule CSV | Fails Test 14/22 catch check once named (`LP_normal + LP_lock` is a 1-step formula) | dropped |
| Rejected candidate: Cross-sectional periodic audit snapshots (`length_biased_sampling`) | Deduplicated snapshot episodes form a random sample | Monthly completed volume CSV | At risk on Test 23 (2-hour solver spots `open_ts <= snap_date <= close_ts` vs volume gap) | dropped |

## Stump factorial
Reflex route: Calibrated discriminative `P_ref(D|Z,C)` on S1 + strain-stratified GLM on S2 + complete-case `W`-deletion on S3 files `(2, 2, 1, 2, 0, 2, 0)` (USD 16.0M; mis-tiers CAL-01, ANC-02, MEL-05, QUE-03; 10/100).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Conditional label-shift deconvolution | stump | Calibrated discriminative `P_ref(D given Z, C)` / GLMM `u=0` | L86, N49 | Wrong call `(1,2,1,1,0,1,1)`: CAL-01 flips Standard->Enhanced (88.81), CHA-04 flips Intensive->Enhanced (108.84) | Wrong call `(2,2,0,2,0,2,0)` (35/100) | Unconditional SLD-EM ignoring `C` keeps 0% of Step 1 and files wrong call `(1,1,1,1,0,2,1)` |
| S2 Sequential-MAR adaptive bio-audit IPW/HMM | stump | Strain-stratified GLM (or day-level Binomial HMM) | L122, L97 | Wrong call `(2,2,0,2,0,1,1)`: ANC-02 flips Enhanced->Intensive (153.48); Day-HMM flips CHA-04 Intensive->Enhanced (123.50) | Wrong call `(2,1,1,2,0,2,0)` (35/100) | 1-step `prev_reject` IPW keeps 0% of Step 2 and files wrong call `(2,2,0,2,0,1,1)` |
| S3 Non-proportional competing-risks cause-specific hazards | stump | Complete-case deletion of discontinued `W` after covariate balance check | L121, L56 | Wrong call `(1,2,0,2,0,2,0)`: QUE-03 flips Enhanced->Standard (64.18), MEL-05 flips Enhanced->Intensive (134.01) | Wrong call `(2,2,1,1,0,1,1)` (35/100) | Coarse 2-bin median-duration split keeps 0% of Step 3 and files wrong call `(1,2,0,2,0,2,0)` |

## Open members
Direct route: Raw optical threshold `z_1 > z1_ref` on S1 + raw inspected rejection rate on S2 + raw `LOSS / all` on S3 files `(2, 1, 1, 1, 1, 2, 0)` (mis-tiers 6 of 7 zones including every open member).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| CAL-01 | 12.84 below 75 | 3.76 (3.41x) | 83.69 (Enhanced, wrong) | 108.60 (Enhanced, wrong) | S1 |
| ANC-02 | 12.58 above 75 | 3.47 (3.62x) | 194.16 (Intensive, wrong) | 179.70 (Intensive, wrong) | S2 |
| QUE-03 | 15.26 above 75 | 3.89 (3.92x) | 71.47 (Standard, wrong) | 59.06 (Standard, wrong) | S3 |
| MEL-05 | 15.67 below 125 | 4.86 (3.23x) | 148.08 (Intensive, wrong) | 134.10 (Intensive, wrong) | S3 (and S2+S3) |

## Data provenance
- Source: Generated from seeded simulator `task6/generator/core.py` (`SEED = 60999`, streams `SEED+1`, `SEED+2`, `SEED+3`).
- Behaves like the real thing: Correlated 3-channel optical/eDNA Gaussian sensor readings shifted by hydrographic salinity/turbidity regimes and Bernoulli PCR status; sequential lot-level Markov process excursions with strain campaigns and binary CSP-1 inspection draws; continuous 0.1-day Weibull competing-risks stress spell durations with independent lognormal biomass and Gaussian depth covariates.
- Genuine patterns: (1) Strong direct hydrographic shift across estuarine/mixed/oceanic moorings coupled with invariant class-conditional pathogen signal (`AUC ~ 0.81`); (2) Short autocorrelated sea-lice/gill-lesion excursions superimposed on non-zero calm baseline rates with 9.6x adaptive audit intensification for 6 clean checks; (3) Opposite-signed Weibull recovery vs mortality duration hazards across Patagonian fjords masked by covariate-balanced mid-spell emergency live-wellboat diversions.
- Problems by process: Legacy Q1-2024 zone codes from a regional ERP migration, occasional duplicate ingestion batches, interim `MONITORING_HOLD` status updates before terminal stress resolution, and superseded `DRAFT_2026` planning tabs.
- Breadth: 12 files across CSV, XLSX, PDF, and DOCX; >440,000 total rows across 3 large messy CSVs (`147.5k`, `200.1k`, `45.2k`) plus 3 unlabelled distractors.

## Template check
- Chain signature: `assembly-reconciliation -> missingness-measurement -> modeling -> validation -> uncertainty -> synthesis`
- Question form: `how-much` (`How much 2027 statutory biosecurity reserve funding...`)
- Nearest build: `skeleton.py check task6` returns `PASS` (`severity: none` against every build and client task; nearest `task38` differs on decision form `allocation_under_budget` vs `ranked_list_under_cap`, 0 shared mechanisms, and domain/setting). `guard.py check task6` returns 0 BLOCK, max driver similarity `0.06`.

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision & options | Exact 7-zone tier assignment (`Standard/Enhanced/Intensive`) and USD 15.2M total reserve allocation (`CAA-BIO-2027` Sec 1.3) |
| 2. Target population | All 7 commercial Patagonian fjord zones (`CAL-01..AYS-07`), excluding the 3 Valdivia Pathology sentinel stations (`SENT-NOR/CEN/SUR`) |
| 3. Reference period | 2024-2026 historical archives (1 Jan 2024 to 31 Dec 2026) |
| 4. Forward window | Calendar year 2027 under `APPROVED_2027` mixes and expired wellboat permit |
| 5. Denominators & units | `%` (0..100) for S1 and S3; rate per 1,000 batches for S2; USD per stocked cage (`2.0*S1 + 1.0*S2 + 1.2*S3`) for tiering |
| 6. Rounding & thresholds | Unrounded comparison against USD 75.00 and USD 125.00 (`CAA-BIO-2027` Sec 1.3); worst Cartesian margin USD 7.46 |
| 7. Duplicate records | Exact primary-key deduplication on `screening_id`, `batch_id`, `audit_id` (`CAA-BIO-2027` Sec 1.2) |
| 8. Legacy identifiers | Mapped via `zone_code_crosswalk.csv` |
| 9. Interim status rows | `stress_episode_ledger` filtered to `record_status == TERMINAL_EXIT` (1 row per episode) |
| 10. Forward schedule version | `APPROVED_2027` tab in `deployment_plan_2027.xlsx` (`DRAFT_2026` explicitly superseded) |
| 11. Step 1 transport regime | Conditional label shift `P(Z given D, C)` invariant; pinned by F1 LOSO (2.61% vs 14.00%) & 2026 `Z given C` fit |
| 12. Step 1 estimator choice | 12 conditional label-shift estimators agree inside tight band (0 flips) |
| 13. Step 2 sampling regime | Sequential lot-level MAR (`streak_clean`); pinned by F2 2026 streak fit & 11.08x within-day jump |
| 14. Step 2 estimator choice | 12 sequential-MAR estimators agree inside tight band (0 flips) |
| 15. Step 3 closure assumption | `EMERGENCY_WELLBOAT_DIVERSION` permanently closes 31 Dec 2026 (`h_W = 0`); filed in `CAA-BIO-2027` Sec 2.3 |
| 16. Step 3 competing-risks assumption | `W` conditionally independent of latent outcome given duration (`min p = 0.155`), non-proportional `h_REC(t)` vs `h_LOSS(t)` pinned by F3 (2.94% vs 23.69%) |
| 17. Step 3 estimator choice | 12 cause-specific survival estimators agree inside tight band (0 flips) |
| 18. Statutory alert exposure | Fixed 0.10 alert episodes per stocked cage (`CAA-BIO-2027` Sec 1.3 & `deployment_plan_2027.xlsx`) |
| 19. Currency & prices | Nominal 2027 USD statutory indemnity rates (`$200`, `$1,000`, `$1,200`) |
| 20. Distractor exclusion | Feed prices, surface weather buoys, and historical charter tariffs carry no reserve-formula inputs |
| 21. Deliverables | CSV summary (`caa_2027_reserve_allocation.csv`) and multi-sheet Excel workbook (`caa_2027_biosecurity_reserve_model.xlsx`) |
| 22. Precision in answer blocks | 2 decimals in prose/tables; bands span all 12 variants per step + 3% floor |

## Literal reader
A literal reader executes `CAA_BIO_2027_Reserve_Charter.pdf` word for word: maps legacy zone codes, deduplicates exact rows, filters terminal stress exits, takes `APPROVED_2027` schedules, estimates each zone's 2027 subclinical PCR prevalence (Step 1), visual bio-audit rejection rate (Step 2), and post-closure acute-stress mortality probability (Step 3) validated against 2026 historical behavior, computes `B_g = 2.0*S1 + 1.0*S2 + 1.2*S3`, and assigns Standard (`< 75`, USD 0.8M), Enhanced (`75 to < 125`, USD 2.0M), or Intensive (`>= 125`, USD 3.8M), yielding USD 15.2M total.

## Prompt contract
A voice rewrite of `prompt.txt` must keep: (1) question-first `how-much` lead asking for total 2027 statutory biosecurity reserve funding and each zone's reserve tier under `CAA-BIO-2027`; (2) all three step quantities in business words (2027 subclinical pathogen prevalence, visual bio-audit rejection rate, post-closure acute-stress mortality probability per alert episode) plus per-cage reserve burden, 2026 verification checks, and tier sensitivity; (3) deliverables by type (CSV summary + Excel workbook); and must NEVER add counts, methods, traps, file names, rounding rules, personas, or warnings.

## Tried and rejected
- **Architectures 1–6 (2026-10-18 to 2026-11-09):** Spent across stage-4 reader passes (arch 1–2), portal determinism return on single-step heart-failure survival (arch 3), reflex screen on motor claim lag channel join (arch 4), card-token household linkage landed by both runs (arch 5), and final review shallow-hidden-factor return on single-step Rotalinha trace keep-share weighting (arch 6).
- **Architecture 7 (Rotalinha latency budgets, 2026-11-09 to 2026-12-08):** Spent on re-root to the 2026-12-07 Batch 5 independent-steps spec after the 12-07 bucket-boundary repair turned the early hours into a deterministic count rather than an independent hard analytical step.
- **Architecture 8 (Brynmor County Borough Council heating engineers, seed 60801, 2026-12-09):** Spent on platform Response 1 (~83 to 92/100; exact 15-engineer call landed via reflexes R121-R123: left-truncated two-Weibull + `q^2` MLE, joint employer + list-length thinning, cohort decay).
- **Architecture 9 (Setouchi Precision Photonics K.K. Kansai wafer lines, seed 60901, 2026-12-10):** Spent on platform Response 1 (Holistic Audit v6 score 0.60, verdict failed / too easy): Response 1 cracked Step 1 cross-classified calibration-reset EM (`R128`, 25/25) and Step 3 hourly load-temperature threshold logit (`R129`, 25/25) cleanly, while failing Step 2 sequential-MAR Dodge CSP-1 cold (`L122`, 0/25, via production-day 2/3-state Binomial HMM + nonparametric day-weighted check) and missing the final recommendation (`HIM-04` 59.59 RENEW vs 68.57 REMEDIATE). Also revealed the `KYO-02` near-zero calm-rate masking pitfall (`q0=0.40/1k` with multi-day excursions allowed day-HMM to slip -12.8% inside band).
- **Architecture 10 candidate screens & dialing (2026-12-10):**
  - Rejected dual-system capture-recapture with blackout calendar (`L120` class) because binary lock-window stratification risks failing the one-fact catch check (`LP_normal + LP_lock`), and rejected cross-sectional periodic snapshot length-bias (`open_ts <= snap_date <= close_ts`) because a 2-hour solver comparing snapshot counts against monthly volume can deduce the snapshot inclusion formula directly.
  - Replaced arch-9's `R128`/`R129` steps with Conditional Label-Shift Quantification (`P(Z|D,C)` invariant vs calibrated discriminative `P_ref(D|Z,C)` / GLMM `u=0` and unconditional SLD-EM) and Non-Proportional Competing-Exit Duration Hazards Under Discontinued Route (`L121`, proven 0/25 killer on `ag_task12`), paired with hardened Sequential-MAR CSP-1 (`L122`, proven 0/25 killer on arch 9, keeping `q0 >= 10/1k` on every zone so 0/3 graded zones survive day-HMM).
  - Dialed Step 3 Weibull shapes from `k_early=0.60` (which caused Day-1 truncation artifacts on `v6_weibull_mle` and `a0` clip bug in `v9_cov_weibull`) to `k_early=0.74..0.82` with 0.1-day resolution and `log_lam` AFT parameterization, shrinking 12-variant S3 spreads to 1.8–3.1 pp.
  - Dialed Step 2 graded zone burst profiles (`MEL-05` 1.21x, `AYS-07` 1.92x, `ANC-02` 2.60x GLM-to-golden) and `MEL-05`'s outer-island oceanic mooring mix so `MEL-05` Direct clears 125 (`134.1`), Day-HMM misses 3/3 graded S2 figures AND flips `CHA-04` alone, all 5 setting grids land `<= 1/3`, all 21 Step 3 covariate balance tests have `p >= 0.155`, all 1,728 Cartesian crosses produce 0 call flips (worst margin USD 7.46, nearest golden margin 3.23x spread), and `core.py` exits 0 at `CORE PASS level 5`.
