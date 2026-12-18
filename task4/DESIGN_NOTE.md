# task4: FY2027 Flagship Automated Molecular-Assay Host Selection for Kansai Molecular Diagnostics and Biobank Consortium

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Amagasaki | top-k | 23.03 | 18.5 | 221.2 | 134.7 | 191.5 | forced |
| Himeji | top-k | 105 | 6.35 | 139.3 | 95.63 | 160.9 | forced |
| Kobe-Chuo | top-k | 383.2 | 20.1 | 195.5 | 527 | 195.5 | forced |
| Kyoto-Sakyo | top-k | 418.3 | 6.97 | 116 | 338.8 | 113.6 | S1, S2 |
| Nara-Kashihara | top-k | 340 | 3.92 | 315.4 | 278 | 315.7 | forced |
| Nishinomiya | top-k | 111.1 | 8.76 | 208.3 | 154.7 | 192.6 | forced |
| Osaka-Kita | top-k | 361 | 30.4 | 195.6 | 0 | 196.2 | forced |
| Otsu-Shiga | top-k | 337.2 | 10.2 | 424.7 | 645.8 | 417.7 | forced |
| Sakai-Minami | top-k | 349.5 | 16.8 | 495.7 | 522.9 | 459 | S3 |
| Toyonaka | top-k | 251.1 | 7.72 | 370.1 | 428.5 | 362.4 | forced |
| Wakayama | top-k | 282.6 | 12 | 310.4 | 302.7 | 327.6 | forced |

| Run route | Call | Amagasaki | Himeji | Kobe-Chuo | Kyoto-Sakyo | Nara-Kashihara | Nishinomiya | Osaka-Kita | Otsu-Shiga | Sakai-Minami | Toyonaka | Wakayama |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 128.5 | 138.4 | 198 | 356.6 | 324.2 | 164.7 | 201.1 | 387.4 | 388.7 | 324.5 | 298 |
| generous | wrong | 0 | 0 | 1.453 | 224 | 301.9 | 0 | 0 | 475.1 | 219.7 | 689.9 | 232.4 |
| hedge | wrong | 140.5 | 118.6 | 257.2 | 201.5 | 281.3 | 156.9 | 96.96 | 413.6 | 430.4 | 355.2 | 289.2 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1a_OsakaKita_D27 | Step1 | 3.29e+05 | 3.184e+05 to 3.323e+05 | moves | - | - | lost |
| F1b_Toyonaka_D27 | Step1 | 1.173e+05 | 1.163e+05 to 1.188e+05 | moves | - | - | lost |
| F1c_OsakaKita_T1 | Step1 | 0.6478 | 0.5848 to 0.6685 | moves | - | - | lost |
| F2a_KyotoSakyo_u27 | Step2 | 8535 | 8415 to 8718 | - | moves | - | lost |
| F2b_KobeChuo_u27 | Step2 | 1.571e+04 | 1.51e+04 to 1.646e+04 | - | moves | - | lost |
| F2c_KyotoSakyo_r | Step2 | 0.06519 | 0.05233 to 0.08478 | - | moves | - | lost |
| F3a_SakaiMinami_C27 | Step3 | 9.443e+04 | 8.977e+04 to 1.011e+05 | - | - | moves | lost |
| F3b_Toyonaka_C27 | Step3 | 3.661e+04 | 3.479e+04 to 3.916e+04 | - | - | moves | lost |
| F3c_Assay_Sp | Step3 | 0.9154 | 0.8987 to 0.9297 | - | - | moves | lost |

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
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task4 v20
```

Unobserved part: Which single laboratory among 11 Kansai Molecular Diagnostics and Biobank Consortium (KMDN) sites yields the highest FY2027 avoided external outsourcing spend per JPY 100M of turnkey expansion capital (`Priority_Yield_i = 100 * max(0, D_{i,2027} - C_{i,2027}) * u_{i,2027} / (1e6 * K_i)`) within the JPY 250.0M single-facility capital ceiling. Three decision inputs are unobserved in any single shipped table: (1) each laboratory's unobserved clinical-tier intake shares inside 18 shared municipal districts needed to project FY2027 organic demand `D_{i,2027}` under contracted tier expansion multipliers (`1.62`, `1.06`, `0.91`); (2) each laboratory's drift-free constant-quality commercial tariff inflation rate across 24 entering, continuous, and retiring molecular assay SKUs needed to compound realized FY2026 YTD net outsourcing spread into mid-FY2027 `u_{i,2027}`; and (3) each specimen's unobserved latent positivity probability and the screening assay's imperfect Stage-1 pool sensitivity and specificity `(Se, Sp)` needed to compute optimal risk-ordered two-stage Dorfman effective capacity `C_{i,2027}`.

Instruments: (a) `lab_specimen_intakes_fy24_fy26.csv` and `interlab_courier_transfers_fy24_fy26.csv` observe weekly lab-by-district intakes and multi-hop courier overflow transfers, while `prefectural_clinic_referrals_fy24_fy26.tsv` observes clinic-by-district-by-tier monthly referrals without lab assignment; reading raw YoY intakes gives Otsu-Shiga 645.8 and Kyoto-Sakyo 338.8 (wrong call: Otsu-Shiga). (b) `external_reference_invoices_fy24_fy26.jsonl` and `kmdn_assay_catalog_fy24_fy26.csv` observe line-item external tariffs, internal reagent costs, and volumes across 24 SKUs with quarterly rotating vendor rebate schedules and mid-history multiplex SKU entry; chaining monthly bilateral Fisher indices accumulates -17.9% circularity drift and drops Kyoto-Sakyo to 126.9 (wrong call: Sakai-Minami). (c) `analyzer_screening_batches_fy24_fy26.parquet` observes ~130,000 specimens across ~31,000 variable-size Stage-1 PCR pools (`k in {1, 3, 5, 8}`) with individual pre-test clinical covariates and Stage-1 pool positivity only (no Stage-2 individual positive IDs); reading historical FIFO throughput or homogeneous pooling inflates Sakai-Minami from 349.5 to 473.2-522.9 (wrong call: Sakai-Minami).

Referee: No shipped file observes the target or any stump's true parameter (`observes_target: false`). Empirical closure checks on the members' own records rule between estimators: (a) monthly district-lab intake conservation MAPE is 2.21% under simplex-constrained ecological routing vs 6.56% under proportional district allocation; (b) 24-month matched-SKU circularity gap on continuous core assays (Apr 2024 to Apr 2026) is 0.06% under transitive GEKS-Fisher vs 17.89% under monthly chained Fisher and 17.84% under monthly chained Tornqvist; and (c) low-risk `k=8` Stage-1 pool positivity is 0.1403 predicted under Vansteelandt-Xie imperfect-assay MLE vs 0.1482 observed (error 0.0079), compared with 0.1779 under perfect-assay `Se=Sp=1` MLE and 0.2957 under pool-average cloglog GLM. Combined falsification error: golden 0.00857 vs rivals 0.209 to 0.411 (24x to 48x separation).

Strongest standard route: For Kyoto-Sakyo (Golden 418.3, spread 6.97) and Sakai-Minami (Golden 349.5, spread 16.8), the strongest standard route nets inter-lab courier transfers, applies proportional district-to-lab tier shares, chains monthly superlative Tornqvist tariff indices, and fits a pool-average complementary log-log GLM with `Se=Sp=1`, producing Kyoto-Sakyo 113.6 and Sakai-Minami 459.0 (selecting Sakai-Minami instead of Kyoto-Sakyo, scoring 10/100). Refuted directly by the district-month intake residuals in `lab_specimen_intakes_fy24_fy26.csv` and `prefectural_clinic_referrals_fy24_fy26.tsv`, the 24-month continuous-SKU circularity drift in `external_reference_invoices_fy24_fy26.jsonl`, and the low-risk `k=8` Stage-1 pool positivity excess in `analyzer_screening_batches_fy24_fy26.parquet`.

Said out loud:
- S1 (who): "Municipal districts shared by multiple labs split clinical tiers unequally across labs rather than proportionally to total district intake." Still leaves 4 dependent steps: cleaning weekly snapshots and clinic mergers, closing multi-hop courier transfers to restore district totals, fitting simplex-constrained longitudinal routing per district across 32 months, and transporting tier-specific FY2027 expansion multipliers.
- S2 (unit): "Monthly bilateral chained superlative price indices suffer severe cumulative Szulc chain drift under rotating seasonal multi-SKU tariff schedules." Still leaves 4 dependent steps: aggregating 24-SKU invoice line items with entering multiplex and retiring legacy SKUs, constructing a transitive multilateral index across all 32 months, computing constant-quality annualized drift-free inflation per lab, and compounding realized FY2026 YTD net spreads over the 14-month horizon.
- S3 (what): "Stage-1 pooled PCR outcomes reflect individual nonlinear pool-OR probabilities combined with imperfect pool sensitivity and specificity across varying pool sizes." Still leaves 4 dependent steps: assembling specimen-level covariate matrices inside variable-size pools, jointly maximizing the individual-level imperfect-assay group-testing log-likelihood for `(beta, Se, Sp)`, verifying low-risk `k=8` false-positive floor consistency, and evaluating risk-ordered optimal two-stage Dorfman expected wells per specimen under `max_k=12`.

Worth:
- S1 on Kyoto-Sakyo: worth 46.6 Priority Yield points over family spread 6.97 (6.7x spread); band on Osaka-Kita D_27 is 318,400 to 332,300 (3% floor), on Toyonaka D_27 is 116,300 to 118,800, on Osaka-Kita T1 share is 0.5848 to 0.6685.
- S2 on Kyoto-Sakyo: worth 291.5 Priority Yield points over family spread 6.97 (41.8x spread); band on Kyoto-Sakyo u_27 is JPY 8,415 to 8,718, on Kobe-Chuo u_27 is JPY 15,100 to 16,460, on Kyoto-Sakyo annualized inflation r is 5.23% to 8.48%.
- S3 on Sakai-Minami: worth 123.7 Priority Yield points over family spread 16.8 (7.4x spread); band on Sakai-Minami C_27 is 89,770 to 101,100, on Toyonaka C_27 is 34,790 to 39,160, on consortium assay specificity Sp is 0.8987 to 0.9297.

Regimes: Multi-lab specialization operates across all 18 shared municipal districts (verified across Osaka, Hyogo, Kyoto, Shiga, Nara, and Wakayama clusters, not only deciding labs); rotating seasonal vendor tariff schedules and entering multiplex SKUs operate across all 11 laboratories at varying intensities (`rot_amp` 0.03 to 0.68, `new_share` 0.08 to 0.84); imperfect-assay Stage-1 PCR pools (`Se=0.892, Sp=0.918` true physical chemistry) operate identically across all ~31,000 historical pools at all 11 laboratories.

Sharp:
- S1: What is unobserved: per-district tier-to-lab routing matrix `Pi_d`. What is observed: district-tier monthly referrals and transfer-netted lab-district monthly intakes. Why naive fails: ecological homogeneity proportionality ignores strong oncology/outpatient specialization across shared districts. Why it bites: drops Kyoto-Sakyo by 46.6 points and lifts Otsu-Shiga to #1 (411.2). What rules out wrong routes: district-month conservation residuals (2.21% vs 6.56% MAPE).
- S2: What is unobserved: underlying drift-free constant-quality commercial tariff inflation per lab across entering/exiting SKUs. What is observed: monthly invoice prices, reagent costs, and volumes across 24 SKUs. Why naive fails: monthly bilateral chaining accumulates -17.9% Szulc drift under rotating seasonal rebates; direct core-only indices omit high-inflation entering multiplex SKUs; raw unit-value shifts confound mix upgrading with inflation. Why it bites: collapses Kyoto-Sakyo from 418.3 to 126.9 while raw unit-value shifts lift Kobe-Chuo above Kyoto-Sakyo. What rules out wrong routes: zero matched-SKU 24-month circularity drift (0.06% vs 17.89%).
- S3: What is unobserved: individual specimen positivity risk `p_m` and Stage-1 assay `(Se, Sp)`. What is observed: variable-size Stage-1 pool positivity `Z_g` (`k in {1,3,5,8}`) and individual pre-test clinical triage covariates. Why naive fails: homogeneous Dorfman and pool-average cloglog GLM ignore within-pool nonlinearity and imperfect specificity, understating risk-ordered bimodal throughput on Sakai-Minami. Why it bites: inflates Sakai-Minami from 349.5 to 473.2 (stealing #1). What rules out wrong routes: low-risk `k=8` Stage-1 pool positivity closure (0.1403 vs 0.1482 observed, vs 0.1779 perfect-assay and 0.2957 cloglog GLM).

Earns: Golden 100; Step 1 lost alone 60; Step 2 lost alone 60; Step 3 lost alone 60; any two hard steps lost 35 (all three pairs = 35, strictly under 40); reflex route 10; rigorous standard route 10; cutoff run route 10; generous run route 10; hedge run route 10; any single stump fixed alone on reflex route 35.

## Build brief

World: Kansai Molecular Diagnostics and Biobank Consortium (KMDN), a regional consortium of 11 Japanese hospital molecular diagnostics and biobank laboratories across six Kansai prefectures (Osaka, Kyoto, Hyogo, Nara, Shiga, Wakayama; currency JPY; as-of date 2026-12-04; planning window FY2027: 2027-04-01 to 2028-03-31). One unified coupled operational process (`core.build_kansai_universe(SEED_MASTER = 20270407)`) generates 32 Japanese calendar months (`2024-04` to `2026-11`) of clinic referrals across 18 shared municipal districts and 3 clinical tiers, weekly laboratory specimen intakes, multi-hop inter-lab courier overflow transfers, 24-SKU external reference-lab billing invoices and internal reagent costs scaled to each lab's real monthly intake trajectory, and ~31,000 Stage-1 pooled PCR screening batches (`k in {1, 3, 5, 8}`) with individual pre-test clinical triage covariates.

Frozen: All 11 `LABS` capital quotes (`K_i`), physical FY2027 annual PCR reaction-well budgets (`wells_2027`), 18 `DISTRICTS` routing matrices (`pi`) and scales, 7 `TRANSFER_ROUTES`, 24 `SKUS` launch/retirement schedules and tariff parameters, `TRUE_SE = 0.892`, `TRUE_SP = 0.918`, `TRUE_BETA`, `BUDGET_CAP_M = 250.0`, `TOP_K = 1`, `TIER_FY27_MULT = [1.62, 1.06, 0.91]`, `HORIZON_YEARS = 14/12`, and all three golden/variant/shortcut estimators in `generator/core.py`. The build imports `core.py` directly so pack tables conserve every aggregate of `build_kansai_universe(SEED_MASTER)` exactly.

Files: 13 usable files across 3 categories (`spreadsheet`, `structured`, `document`) and 8 formats (`csv`, `tsv`, `jsonl`, `json`, `parquet`, `xml`, `html`, `txt`), zero PDF, zero SQLite, zero XLSX:
1. `lab_specimen_intakes_fy24_fy26.csv` (large messy CSV #1, ~34,000 weekly lab-district-batch rows, Japanese FY rollover strings, full-width prefecture code drift, restated monthly snapshots resolved by latest `pull_date`, summing cleanly to `N_raw_intake`).
2. `interlab_courier_transfers_fy24_fy26.csv` (large messy CSV #2, ~11,800 multi-hop courier trip rows across 18 districts and 32 months with restated courier closeouts resolved by latest `pull_date`, summing cleanly to `transfers`).
3. `prefectural_clinic_referrals_fy24_fy26.tsv` (~12,384 clinic-month rows across 387 named clinics in 18 districts and 3 clinical tiers, including 18 FY2025 clinic consolidation legacy IDs, summing cleanly to `V_dist`).
4. `prefectural_clinic_mergers_fy25.tsv` (18 FY2025 clinic merger crosswalk rows mapping `legacy_clinic_id` to `surviving_clinic_id` and `effective_month`).
5. `fy2027_tier_contract_schedule.csv` (confirmed prefectural FY2027 tier expansion multipliers: `Tertiary_Oncology_Transplant` 1.62, `Regional_Acute_Inpatient` 1.06, `Community_Outpatient` 0.91).
6. `external_reference_invoices_fy24_fy26.jsonl` (~22,000+ NDJSON external reference-lab billing lines across 11 labs, 24 assay SKUs, and 32 months carrying external unit tariffs, internal reagent costs, and billed specimens aggregating cleanly to `P_inv`, `C_reag`, `Q_inv`).
7. `kmdn_assay_catalog_fy24_fy26.csv` (24 molecular assay SKUs with assay family, launch month, and retirement month).
8. `analyzer_screening_batches_fy24_fy26.parquet` (~130,000+ specimen rows across ~31,000 Stage-1 PCR pools `k in {1, 3, 5, 8}` carrying `pool_id`, `lab_name`, `screen_date`, `pool_size`, `stage1_pool_positive` only, and individual covariates `patient_age_z`, `ward_acuity_score`, `regional_ili_index`, `urgent_triage_flag`).
9. `consortium_equipment_quotes_fy27.json` (JSON turnkey FY2027 buildout quotes `K_i`, physical annual PCR well budgets `W_{i,2027}`, thermocycler bay inventories, and maximum two-stage pool size `12`).
10. `kmdn_fy2027_capital_charter.txt` (authoritative plain-text governance charter pinning every business WHAT definition literally: as-of date `2026-12-04`, FY2027 window `2027-04-01` to `2028-03-31`, JPY 250.0M single-facility ceiling, Priority Yield formula, baseline 12-month window `2025-12` to `2026-11`, FY2026 YTD spread base `2026-04` to `2026-11` compounded 14 months to mid-FY2027, two-stage Dorfman `max_k = 12` protocol, tie-break rule, and required CSV/PPTX outputs; zero method hints and zero model-selection contest rules).
11. `consortium_ops_correspondence_2026.html` (HTML intranet correspondence archive between Kenji Takahashi and Haruka Fujimoto documenting FY2025 clinic mergers, quarterly vendor rebate calendars, and winter courier routing; never ranks labs or suggests methods).
12. `cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv` (unlabelled distractor #1: cryobank LN2 dewar refills across the 11 labs).
13. `biosafety_cabinet_certifications_fy25_fy26.xml` (unlabelled distractor #2: annual BSC HEPA certification logs across the 11 labs).

Never filed: Any data dictionary, schema readme, field guide, or manifest; any sentence announcing ecological homogeneity bias, Szulc chain drift, GEKS/CCDI/WTPD, Vansteelandt-Xie, imperfect `Se`/`Sp`, or Hwang Dorfman sorting; any rule-file holdout RMSE/MAPE/BIC/CV model-selection contest; any ranking or score table of the 11 laboratories; any Stage-2 individual positive identifiers; any true routing matrix `Pi_d` or true `Se`/`Sp` values.

Goldens: Two deliverables matching `prompt.txt` exactly, packaged in `golden.zip` with distinct save stamps after `2026-12-04`:
1. `kansai_fy2027_lab_slate.csv`: 11-row priority-ranked procurement table (`rank`, `lab_name`, `prefecture`, `capex_jpy_m`, `fy2027_organic_demand`, `fy2027_effective_capacity`, `fy2027_overflow_specimens`, `fy2027_net_spread_jpy`, `fy2027_avoided_spend_jpy_m`, `priority_yield_jpy_m_per_100m`, `award_status`, plus diagnostic columns `t1_oncology_share`, `annual_tariff_inflation_pct`, `estimated_assay_specificity`) sorted by descending Priority Yield, all figures emitted from `figures.json`.
2. `kansai_fy2027_capital_brief.pptx`: 6-slide executive briefing deck passing `postprocess.normalize_pptx` (Slide 1 opens directly on the Kyoto-Sakyo flagship host recommendation and rejected runners-up; Slide 2 Priority Yield and gross avoided spend comparison chart across all 11 labs; Slide 3 FY2027 organic demand reconciliation and shared-district specialization; Slide 4 constant-quality multilateral tariff inflation and net outsourcing spread; Slide 5 imperfect-assay screening capacity and risk-ordered Dorfman throughput; Slide 6 methodology comparison across alternative paths and capital charter governance summary).

Free: Realistic Japanese clinic names, courier carrier codes, vendor invoice batch numbers, cryobank and biosafety distractor values, chart color palette, and email wording within the leak-free constraints.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Reconcile inter-lab courier transfers and deconvolve shared-district clinical-tier routing to forecast FY2027 organic assay demand | hard | S1 | Osaka-Kita FY2027 organic demand 329,010 specimens (band 318,400 to 332,300), Toyonaka 117,295 specimens (116,300 to 118,800), Osaka-Kita Tertiary Oncology share 0.648 (0.585 to 0.669) | 25.0 |
| Independent step 2: Measure drift-free multilateral constant-quality commercial tariff inflation across entering and exiting assay SKUs to forecast FY2027 net outsourcing spread | hard | S2 | Kyoto-Sakyo FY2027 net outsourcing spread JPY 8,535/specimen (band 8,415 to 8,718), Kobe-Chuo JPY 15,712/specimen (15,100 to 16,460), Kyoto-Sakyo annualized tariff inflation 6.52%/yr (5.23% to 8.48%) | 25.0 |
| Independent step 3: Estimate imperfect-assay individual positivity risk from Stage-1 variable-size pool outcomes to forecast FY2027 risk-ordered two-stage Dorfman effective capacity | hard | S3 | Sakai-Minami FY2027 effective capacity 94,434 specimens (band 89,770 to 101,100), Toyonaka 36,611 specimens (34,790 to 39,160), consortium Stage-1 assay specificity 0.9154 (0.8987 to 0.9297) | 25.0 |

Pair test: Every step's graded figures depend strictly on that step's own records and estimators: dropping S1 moves only Step 1 figures (Step 2 and Step 3 unmoved, 0.0 drift); dropping S2 moves only Step 2 figures (Step 1 and Step 3 unmoved); dropping S3 moves only Step 3 figures (Step 1 and Step 2 unmoved). Dropped alone from the golden: S1 yields Otsu-Shiga (411.2 vs Kyoto-Sakyo 371.8); S2 yields Sakai-Minami (354.2 vs Kyoto-Sakyo 126.9); S3 yields Sakai-Minami (473.2 vs Kyoto-Sakyo 429.1). Dropped in pairs: S1+S2 yields Otsu-Shiga (35/100); S1+S3 yields Sakai-Minami (35/100); S2+S3 yields Sakai-Minami (35/100).

Combine: Each site's three independent step outputs assemble non-additively under the capital charter's binding single-facility ceiling (`K_i <= JPY 250.0M`) via `Priority_Yield_i = 100 * max(0, D_{i,2027} - C_{i,2027}) * u_{i,2027} / (1e6 * K_i)`. Only the final host selection (`Kyoto-Sakyo`, Priority Yield 418.3, Capex JPY 239.0M, gross avoided spend JPY 999.8M) is graded in the recommendation item (15 points); Priority Yield itself is never graded as a cross-step figure.

Points shape: Recommendation 15.0, Step 1 25.0 (three criteria at 8.33 each), Step 2 25.0 (three criteria at 8.33 each), Step 3 25.0 (three criteria at 8.33 each), Instruction Following 10.0; total 100.0; largest single item 15.0 (under 20); each step share 25.0 (20 to 30, total 75.0). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Step 1 constrained ecological routing via WLS, Huber, L1, Poisson/EM, ridge-regularized QP, quarterly aggregation, or half-sample (odd/even/drop-quarter) fits: Osaka-Kita D_27 spans 328,100 to 330,100, Toyonaka D_27 spans 116,900 to 117,900, and all 12 variants select Kyoto-Sakyo.
2. Step 2 transitive multilateral index measurement via GEKS-Fisher (log-OLS, endpoint, or YoY), CCDI-Tornqvist, GEKS-Walsh, Weighted Time-Product Dummy (WTPD), Geary-Khamis (GK), or rolling-window RYGEKS (19- or 25-month windows): Kyoto-Sakyo u_27 spans JPY 8,452 to 8,690, Kobe-Chuo u_27 spans JPY 15,250 to 16,320, and all 12 variants select Kyoto-Sakyo.
3. Step 3 Vansteelandt-Xie imperfect-assay individual group-testing MLE across Logit, Probit, or Cloglog links, evaluated via pointwise risk ordering, 10/20/40 risk strata, exact Hwang dynamic programming, split-half pools, or regional fits: Sakai-Minami C_27 spans 91,800 to 99,500, assay specificity spans 0.903 to 0.927, and all 12 variants select Kyoto-Sakyo.
4. Ranking criterion under the JPY 250.0M single-facility cap: ranking by Priority Yield (JPY 418.3M per JPY 100M) or by total gross FY2027 avoided outsourcing spend (JPY 999.8M vs Kobe-Chuo JPY 912.1M) converges identically on Kyoto-Sakyo across all 12 variants.

Wrong approaches:
1. Proportional district-tier allocation plus monthly chained superlative Fisher/Tornqvist tariff indices and homogeneous Dorfman pooling (or pool-average cloglog GLM with `Se=Sp=1`): produces Kyoto-Sakyo Priority Yield 113.6 to 116.0 and Sakai-Minami 459.0 to 495.7, selecting Sakai-Minami instead of Kyoto-Sakyo. Ruled out by three empirical closure checks in the records: 6.56% vs 2.21% district-month intake MAPE, 17.84% to 17.89% vs 0.06% 24-month continuous-SKU circularity drift, and 0.2957 vs 0.1482 observed low-risk `k=8` Stage-1 pool positivity.
2. Direct raw unit-value compounding across all SKUs paired with raw YoY intake growth and historical FIFO throughput: produces Otsu-Shiga Priority Yield 645.8 and Kobe-Chuo 527.0 (selecting Otsu-Shiga instead of Kyoto-Sakyo; raw unit-value shift alone lifts Kobe-Chuo to 568+ ahead of Kyoto-Sakyo). Ruled out by the capital charter's constant-quality tariff definition (conflating mid-history multiplex SKU entry with price inflation violates constant-quality indexing), unnetted inter-lab courier transfers violating district conservation, and ignoring the charter's FY2027 risk-ordered two-stage Dorfman capacity basis.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed historical 32-month panel totals: latest `pull_date` intakes, multi-hop transfer-netted catchment conservation, FY2025 clinic mergers, and active 24-SKU invoice panel | data-discovery | `kmdn_fy2027_capital_charter.txt` Section 4 latest `pull_date` rule and `prefectural_clinic_mergers_fy25.tsv` | exact integer conservation across all 18 districts x 32 months | method shortcut: quick pass skips snapshot deduplication and courier transfer netting; careful pass cleans this cleanly by reflex | - | Instruction following (ungraded assembly hygiene) |
| R2 | FY2027 organic assay demand for Osaka-Kita (329,010 specimens), Toyonaka (117,295 specimens), and Osaka-Kita Tertiary Oncology baseline share (0.6478) | assembly-reconciliation | `lab_specimen_intakes_fy24_fy26.csv`, `interlab_courier_transfers_fy24_fy26.csv`, `prefectural_clinic_referrals_fy24_fy26.tsv`, `fy2027_tier_contract_schedule.csv`, and charter baseline window `2025-12` to `2026-11` | Osaka-Kita 318,400 to 332,300; Toyonaka 116,300 to 118,800; T1 share 0.5848 to 0.6685 | method shortcut: allocates shared-district referrals proportionally to total lab intake after transfer netting (ecological homogeneity fallacy) | R1 | Step 1 result |
| R3 | FY2027 net outsourcing spread for Kyoto-Sakyo (JPY 8,535/specimen) and Kobe-Chuo (JPY 15,712/specimen), and Kyoto-Sakyo constant-quality annualized tariff inflation (6.52%/yr) | missingness-measurement | `external_reference_invoices_fy24_fy26.jsonl`, `kmdn_assay_catalog_fy24_fy26.csv`, and charter 14-month compounding from FY2026 YTD (`2026-04` to `2026-11`) to mid-FY2027 | Kyoto-Sakyo JPY 8,415 to 8,718; Kobe-Chuo JPY 15,100 to 16,460; Kyoto-Sakyo r 5.23% to 8.48% | self-confirming check: chains monthly bilateral superlative Fisher or Tornqvist indices accumulating -17.9% Szulc chain drift (or uses direct core-only Fisher omitting entering multiplex SKUs) | R1 | Step 2 result |
| R4 | FY2027 risk-ordered two-stage Dorfman effective capacity for Sakai-Minami (94,434 specimens) and Toyonaka (36,611 specimens), and consortium Stage-1 assay specificity (0.9154) | modeling | `analyzer_screening_batches_fy24_fy26.parquet`, `consortium_equipment_quotes_fy27.json`, and charter 2-stage Dorfman `max_k = 12` protocol | Sakai-Minami 89,770 to 101,100; Toyonaka 34,790 to 39,160; Sp 0.8987 to 0.9297 | narrow look at broad data: fits homogeneous Dorfman pooling or pool-average cloglog GLM with perfect `Se=Sp=1`, missing individual within-pool nonlinearity and false-positive retesting | - | Step 3 result |
| R5 | FY2027 flagship automated molecular-assay host selection under JPY 250.0M cap: Kyoto-Sakyo (Priority Yield 418.3, Capex JPY 239.0M, gross avoided spend JPY 999.8M) | synthesis | `kmdn_fy2027_capital_charter.txt` single-facility JPY 250.0M cap and Priority Yield formula | exact host identity (`Kyoto-Sakyo`) | unfinished chain: assembles biased step forecasts and selects Sakai-Minami (459.0 to 495.7) or Otsu-Shiga (645.8 direct) | R2, R3, R4 | Final Recommendation |

Carry-forward: R1 is reflex assembly hygiene (0 content points; carried in the 10-point instruction-following bucket); R2 (F1a Osaka-Kita D_27, F1b Toyonaka D_27, F1c Osaka-Kita T1 share) belongs solely to Independent step 1 and moves only with S1; R3 (F2a Kyoto-Sakyo u_27, F2b Kobe-Chuo u_27, F2c Kyoto-Sakyo r) belongs solely to Independent step 2 and moves only with S2; R4 (F3a Sakai-Minami C_27, F3b Toyonaka C_27, F3c Assay Sp) belongs solely to Independent step 3 and moves only with S3; R5 is the Combine host selection graded solely on host identity (15 points), never on cross-step arithmetic.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed historical panel and transfer closure | Missed | Right | Right |
| R2 FY2027 organic assay demand and oncology share | Missed | Missed | Right |
| R3 FY2027 net outsourcing spread and tariff inflation | Missed | Missed | Right |
| R4 FY2027 risk-ordered Dorfman capacity and assay specificity | Missed | Missed | Right |
| R5 FY2027 flagship host laboratory selection | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming that monthly chained bilateral indices drift under rotating seasonal rebates still leaves Steps 1 and 3 and the flagship selection wrong (and even a core-only direct Fisher shortcut keeps 0% of Step 2); rescues 1 of 5 results at most.
Pair estimate: 10.0

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Capital ranking metric under JPY 250.0M ceiling | Priority Yield (JPY M avoided per JPY 100M capex) vs total gross FY2027 avoided spend (JPY M) | Priority Yield (`Kyoto-Sakyo` 418.3, gross JPY 999.8M) | `same call`: both rank Kyoto-Sakyo #1 across all 12 variants (`kmdn_fy2027_capital_charter.txt` Section 2 also specifies Priority Yield) |
| SF2 | Baseline demand window for FY2027 tier multipliers | Trailing 12 months (`2025-12` to `2026-11`) vs FY2025 (`2025-04` to `2026-03`) vs annualized FY2026 YTD | Trailing 12 months (`2025-12` to `2026-11`) | `kmdn_fy2027_capital_charter.txt` Section 3 pins the trailing 12 completed calendar months `2025-12` through `2026-11` |
| SF3 | Inter-lab courier overflow transfers attribution | Net out received transfers and restore sent transfers to originating catchment vs leave at processing lab | Restore to originating catchment before demand projection | `kmdn_fy2027_capital_charter.txt` Section 3 pins organic catchment demand prior to temporary inter-lab overflow routing |
| SF4 | Clinic merger legacy IDs (`FY2025`) | Re-map legacy clinic IDs via `prefectural_clinic_mergers_fy25.tsv` vs drop legacy IDs | Re-map legacy IDs (preserves exact district-tier totals) | `prefectural_clinic_referrals_fy24_fy26.tsv` and `prefectural_clinic_mergers_fy25.tsv` carry surviving district keys (`same call` when aggregated by district-tier) |
| SF5 | Intake and transfer restated monthly snapshots | Latest `pull_date` per lab-district-week/trip vs earliest vs sum all snapshots | Latest `pull_date` | `kmdn_fy2027_capital_charter.txt` Section 4 pins latest `pull_date` snapshot per key |
| SF6 | Outsourcing spread compounding horizon | 14 months (`14/12` yr from Apr-Nov 2026 YTD midpoint Aug 2026 to mid-FY2027 Oct 2027) vs 12 months | `14/12` years | `kmdn_fy2027_capital_charter.txt` Section 3 pins FY2026 YTD (`2026-04` to `2026-11`) compounded 14 months (`14/12` yr) to mid-FY2027 |
| SF7 | Outsourcing net spread definition | External reference tariff minus internal in-house reagent cost vs gross external tariff | Net spread (`external_tariff - internal_reagent_cost`) | `kmdn_fy2027_capital_charter.txt` Section 3 pins net marginal outsourcing spread (`unit_tariff_jpy - reagent_cost_jpy`) |
| SF8 | Multilateral price index family | GEKS-Fisher vs CCDI-Tornqvist vs GEKS-Walsh vs WTPD vs Geary-Khamis vs RYGEKS | GEKS-Fisher (log-OLS) | `same call`: all 12 multilateral transitive variants stay within band and select Kyoto-Sakyo |
| SF9 | Stage-1 group-testing link function and stratification | Logit vs Probit vs Cloglog; pointwise vs 10/20/40 strata vs Hwang DP | Logit + pointwise optimal 2-stage Dorfman | `same call`: all 12 imperfect-assay variants stay within band and select Kyoto-Sakyo |
| SF10 | Maximum Dorfman pool size in FY2027 | `max_k = 12` vs `max_k = 8` vs uncapped | `max_k = 12` | `consortium_equipment_quotes_fy27.json` and `kmdn_fy2027_capital_charter.txt` Section 3 pin two-stage Dorfman screening with maximum pool size 12 |
| SF11 | Tie-break rule on Priority Yield | Lower turnkey capital quote `K_i`, then alphabetical lab name | Lower `K_i` then alphabetical | `kmdn_fy2027_capital_charter.txt` Section 2 pins tie-break; margin is +35.1 points so tie-break never fires |
| SF12 | Unlabelled distractors (`cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv`, `biosafety_cabinet_certifications_fy25_fy26.xml`) | Exclude vs adjust quotes or capacity | Excluded | `kmdn_fy2027_capital_charter.txt` Section 2 pins turnkey quotes in `consortium_equipment_quotes_fy27.json` as complete capital basis |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Single-facility FY2027 capital ceiling | JPY 250.0M | `kmdn_fy2027_capital_charter.txt` Section 2 and `prompt.txt` |
| Per-laboratory turnkey capital quotes `K_i` (11 sites) | JPY 216.0M to 241.5M (Kyoto-Sakyo 239.0M) | `consortium_equipment_quotes_fy27.json` (`capex_jpy_m`) |
| Per-laboratory FY2027 annual PCR well budgets `W_{i,2027}` | 11,500 to 175,000 wells (Kyoto-Sakyo 62,500) | `consortium_equipment_quotes_fy27.json` (`annual_reaction_wells_fy27`) |
| Maximum FY2027 two-stage Dorfman pool size `max_k` | 12 specimens | `consortium_equipment_quotes_fy27.json` (`max_dorfman_pool_size`) and `kmdn_fy2027_capital_charter.txt` Section 3 |
| Confirmed FY2027 clinical-tier expansion multipliers | Tertiary Oncology 1.62, Regional Acute 1.06, Community Outpatient 0.91 | `fy2027_tier_contract_schedule.csv` |
| Baseline demand window | `2025-12` through `2026-11` (trailing 12 completed months) | `kmdn_fy2027_capital_charter.txt` Section 3 |
| Realized outsourcing spread base and compounding horizon | FY2026 YTD `2026-04` to `2026-11`, compounded `14/12` years to mid-FY2027 | `kmdn_fy2027_capital_charter.txt` Section 3 |
| As-of date and FY2027 planning window | As-of `2026-12-04`; FY2027 `2027-04-01` to `2028-03-31` | `kmdn_fy2027_capital_charter.txt` Section 1 |
| District-by-tier routing shares `Pi_d` | Estimated from data (Osaka-Kita T1 = 0.6478) | Simplex-constrained ecological QP family across 12 variants (measured spread on Kyoto-Sakyo yield 6.97) |
| Constant-quality annualized tariff inflation `r_i` | Estimated from data (Kyoto-Sakyo 6.52%/yr) | Multilateral transitive GEKS/CCDI/WTPD/GK/RYGEKS family across 12 variants (measured spread on Kyoto-Sakyo u_27 JPY 238) |
| Individual positivity slopes `beta` and Stage-1 assay `(Se, Sp)` | Estimated from data (`Se = 0.9054`, `Sp = 0.9154`) | Vansteelandt-Xie imperfect-assay group-testing MLE family across 12 variants (measured spread on Sp 0.024) |

Variant battery: 12 variants of every modelled transport across Step 1 (L2/WLS/Huber/L1/Poisson/Ridge/EM/Quarterly/Drop-Q1/Drop-Q2/Odd/Even), Step 2 (GEKS-Fisher OLS/End/YoY, CCDI-Tornqvist OLS/End, GEKS-Walsh, WTPD OLS/End, Geary-Khamis, RYGEKS-19/25, RYGEKS-CCDI-25), and Step 3 (Logit/Probit/Cloglog x Pointwise/10-20-40 Strata/Hwang DP/Odd/Even/Regional), every variant filing one answer (`Kyoto-Sakyo`) on both Priority Yield and gross avoided spend.

## Tried and rejected

- Architecture 19 (Yarra Predictive Systems MERIDIAN-9 rollout mandate): returned 2026-12-17 at Review 1 (`Duplicate: failed`, Reward 38, `Rebuild the task`) for repeating the Gen-2 policy-PDF + 3 simulated estimator-trick streams + ratified tier-table recipe of `task6`/`task22`/`task23`. Retired permanently.
- Fellegi-Sunter probabilistic record linkage (candidate Step 1): rejected at draw screen because `guard.py slots` showed an in-flight build using `fellegi`/`linkage`.
- Kline-Saggio-Solvsten (KSS) / AKM limited-mobility bias (candidate Step 2): rejected immediately because `guard.py slots` showed approved `ag_task2` already used `twoway_fe_limited_mobility_bias`.
- Pooled PCR Ct-value limit-of-detection truncation (candidate Step 3): rejected because LoD truncation risks touching closed truncation strategies (`OS-08`/`OS-22`).
- Four-lab ranked slate under JPY 980.0M cap (`ranked_list_under_cap` / `allocation_under_budget`): rejected at Stage 2 because `skeleton.py check` flagged `ranked_list_under_cap` and `allocation_under_budget` as saturated house shells across approved builds (`ag_task10`, `task457`, `task22`); pivoted cleanly to `rank_n_name_one` (single flagship host under JPY 250.0M ceiling, 0 `skeleton.py` BLOCKs and 0 `guard.py` BLOCKs).
- Disjoint `uniform()` clinical age-risk strata in `core.py`: caught by `construction_tells.py` (`4 FAIL: dead-zone split`) and replaced immediately with smooth overlapping normal distributions (`0 construction tells`).

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: An allocation plus its sensitivity (`allocation-sensitivity`; single flagship host selection with full 11-site ranking and sensitivity)
Weight: Allocation under constraints (`allocation`)
Data-native sentence: KMDN's FY2027 flagship automated molecular-assay installation sits at Kyoto-Sakyo (Priority Yield 418.3 JPY M avoided per JPY 100M capex, JPY 999.8M avoided spend on JPY 239.0M turnkey capital) once shared-district oncology routing, multilateral constant-quality tariff inflation, and imperfect-assay risk-ordered Dorfman capacity are jointly recovered from the consortium's coupled FY2024 to FY2026 operating archives.
People: Kenji Takahashi, Haruka Fujimoto, Daichi Morita, Naoko Watanabe, Shinji Kuroda, Mayumi Hasegawa (verified 0 collisions across all 338 people on file).

## Deep reasoning

Task type: General Statistics & Data Science -- Regression, classification & model diagnostics (`regression-classification-model-diagnostics`)
Domain test: Every deciding step turns on a distinct statistical identification and diagnostic principle: constrained ecological regression deconvolution across shared catchment zones with multi-hop flow conservation; multilateral price-index transitivity diagnostics eliminating non-transitive bilateral chain drift across entering and exiting items; and individual-level imperfect-assay binary classification MLE from variable-size pooled group-testing responses evaluated via optimal two-stage Dorfman throughput.
Swap: Replacing clinical laboratory nouns with retail stores or power feeders breaks the multi-hop specimen transfer conservation, clinical referral tier routing, molecular assay SKU multiplex turnover, and variable-size two-stage Dorfman PCR screening physics that jointly identify `(Pi_d, r_i, beta, Se, Sp)`.
Where the weight sits: Evenly across three independent all-hard steps (25 / 25 / 25) plus the flagship host selection (15) and instruction following (10).
Layer 1: Authentic Japanese fiscal-year rollover codes, full-width prefecture code drift, restated monthly `pull_date` snapshots, and 18 FY2025 clinic merger crosswalks across 33,500+ weekly intake rows and 11,800+ courier transfer rows; neutral texture resolved identically by every careful run.
Not one thing: Three independent hard steps on disjoint axes (`who`, `unit`, `what`), disjoint step kinds (`reconciliation_or_entity_linkage`, `definition_or_measurement_judgment`, `model_or_estimator_choice`), and distinct records; fixing any one stump alone on the reflex route earns at most 35/100 and misses the host selection.
One-fact test: Coded `one_fact_shortcut` checks in `core.py` prove that even once a step's mechanism is named, the obvious single-step fix (district-proportional allocation after netting transfers, direct core-only Fisher index, or perfect-assay `Se=Sp=1` group-testing MLE) keeps 0% of its step's graded figures.
Not semantics: Every business definition (window, multipliers, spread formula, `max_k = 12`, capex quotes, tie-break) is pinned literally in `kmdn_fy2027_capital_charter.txt` and `consortium_equipment_quotes_fy27.json`; with every rule read literally, hurried statistical methods still score 10/100.
Not rule application: No lookup, join, or stated formula yields any of the three step results; all three require constrained deconvolution, multilateral index construction, or nonlinear imperfect-assay likelihood maximization.
Estimand: Forward FY2027 (2027-04-01 to 2028-03-31) Priority Yield per site and flagship host selection (`Kyoto-Sakyo`).
No decoy: Zero decoy memos, zero candidate-ranking files, zero planted rows; the two unlabelled distractors (`cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv`, `biosafety_cabinet_certifications_fy25_fy26.xml`) are authentic biobank compliance logs never touching any calculation.
No replay: Forward FY2027 projection under contracted tier expansion multipliers, compounded tariff spreads, and optimal risk-ordered two-stage Dorfman screening never replays historical throughput raw.
Pinned: Every WHAT constant is pinned once at authority in `kmdn_fy2027_capital_charter.txt`, `fy2027_tier_contract_schedule.csv`, and `consortium_equipment_quotes_fy27.json`; zero model-selection contest rules are filed.
Run forecast: Careless or standard frontier workflows score 10/100 (`reflex 10`, `rigorous 10`, `cutoff 10`, `generous 10`, `hedge 10`); even cracking one hard step unprompted leaves 35/100 (< 40 target, < 50 gate) and misses Kyoto-Sakyo.
Strategy label: own
Lesson: `longitudinal_ecological_routing_reconciliation` (Step 1), `multilateral_geks_chain_drift_transitivity` (Step 2), and `imperfect_assay_group_testing_dorfman_capacity` (Step 3) -- all three virgin lessons with zero prior occurrences in the repository or client library.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Shared-district tier specialization across labs (`Pi_d`) | Real operational clinic-referral specialization across all 18 districts | No (all 11 labs across 18 districts) | District-month intake residual mismatch (6.56% vs 2.21% MAPE) after transfer netting | Simplex-constrained longitudinal ecological deconvolution per district across 32 months | Keep |
| Rotating quarterly vendor tariff rebate cycles and entering multiplex SKUs | Real commercial reference-lab contract dynamics across all 11 labs and 24 SKUs | No (all 11 labs, varying `rot_amp` and `new_share`) | 24-month continuous-SKU circularity test (17.89% drift vs 0.06% transitive) | Full 32-month transitive multilateral GEKS/CCDI/WTPD/GK index construction | Keep |
| Imperfect Stage-1 rapid-extraction PCR assay sensitivity and specificity (`Se=0.892, Sp=0.918`) across variable pool sizes | Real physical diagnostic assay chemistry identical across all ~31,000 screening pools | No (all 11 labs share identical physical chemistry) | Low-risk `k=8` Stage-1 positivity floor excess (0.1482 observed vs 0.04 under `Sp=1`) | Joint individual-level Vansteelandt-Xie imperfect-assay group-testing MLE + risk-ordered 2-stage Dorfman optimization | Keep |

## Data provenance

Source: generated (real-world-mirroring unified operational simulation `core.build_kansai_universe(SEED_MASTER = 20270407)` calibrated to Japanese clinical reference-laboratory and molecular screening benchmarks; zero disjoint per-step simulators, zero `N(0,1)` round grids).
Behaves like the real thing: Single coupled 11-laboratory, 18-district, 387-clinic, 24-SKU operational history over 32 real Japanese calendar months (`2024-04` to `2026-11`), conserving integer specimen flows across clinics, lab intakes, and multi-hop courier transfers, coupling invoice billing volumes to monthly lab specimen flows, and preserving smooth overlapping clinical covariate distributions across ~130,000 screened specimens.
Genuine patterns: (1) Japanese fiscal-year seasonality (winter respiratory/outpatient peaks, March fiscal close, Golden Week operating-day dips) and staggered prefectural oncology ward expansions; (2) asymmetric quarterly vendor bulk-rebate contract schedules alongside FY2025-FY2026 multiplex assay launches and legacy single-plex retirements; (3) heterogeneous site clinical case-mix (bimodal blood-donor/ER screening at Sakai-Minami vs narrow high-acuity oncology screening at Kyoto-Sakyo and Kobe-Chuo) under uniform physical assay chemistry.
Problems by process: Restated monthly intake and courier snapshots (`pull_date`), full-width Japanese ASCII prefecture code drift in regional hospital exports, 18 FY2025 municipal clinic mergers requiring ID crosswalk resolution, and Stage-1-only anonymized pooling extracts.
Breadth: 13 usable files across 3 categories and 8 formats (`csv`, `tsv`, `jsonl`, `json`, `parquet`, `xml`, `html`, `txt`), including two large messy CSVs (~34,000 rows and ~11,800 rows) and two unlabelled biobank compliance distractors.

## Template check

Chain signature: `assembly-reconciliation -> decomposition-attribution -> missingness-measurement -> modeling -> forecasting -> synthesis`
Question form: `where`
Nearest build: `ag_task14` (v11 lineage, driver similarity `0.03`) and `handbook:3` (skeleton severity `none`); zero `skeleton.py` BLOCKs, zero `guard.py` BLOCKs, 0/6 Gen-2 tells, `csv+pptx` deliverables (0 builds in repo).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All 11 KMDN member laboratories in `consortium_equipment_quotes_fy27.json`, all 18 districts, all 24 SKUs, all active Stage-1 pools; C1 verified |
| 2 Unit of account | Laboratory site (`lab_name`) for capital allocation; specimen for demand/capacity/spread; JPY millions for capex and avoided spend; C4 |
| 3 Attribution window | 32 completed calendar months `2024-04` to `2026-11` for estimation; `2025-12` to `2026-11` baseline for FY2027 demand; `2026-04` to `2026-11` YTD for spread base; C1 |
| 4 As-of dating | `2026-12-04` pinned in `kmdn_fy2027_capital_charter.txt` Section 1; zero records dated after `2026-12-04`; C1 |
| 5 Version basis | Latest `pull_date` snapshot per intake/transfer key pinned in charter Section 4; C1 |
| 6 Denominator | Priority Yield denominator is turnkey capital quote `K_i` in JPY 100M units; C4 (also C1-convergent with gross avoided JPY M) |
| 7 Weighting | Expenditure-share weighted multilateral indices (Step 2) and specimen-weighted optimal Dorfman expected wells (Step 3); C4 |
| 8 Window length | Full 32-month history (`2024-04` to `2026-11`); odd/even/drop-quarter sensitivity holds Kyoto-Sakyo across all 12 variants; C1 |
| 9 Boundary inclusivity | Inclusive closed calendar month intervals (`2025-12` through `2026-11`, `2026-04` through `2026-11`); `K_i <= JPY 250.0M` satisfied strictly by all 11 labs (`max K_i = 241.5M`); C1 |
| 10 Rounding path | Unrounded double-precision through Priority Yield and ranking; display rounding only on final CSV/PPTX outputs; pinned in charter Section 4 |
| 11 Tie-break | Lower turnkey capital quote `K_i`, then alphabetical `lab_name` pinned in charter Section 2; margin +35.1 points so tie-break inactive |
| 12 Maturity and censoring | All 32 historical months completed prior to `2026-12-04` as-of; no right-censored months; C1 |
| 13 Order of operations | Net courier transfers before ecological routing (Step 1); compute multilateral index before compounding YTD net spread (Step 2); fit imperfect-assay MLE before Dorfman optimization (Step 3); assemble `max(0, D_27 - C_27) * u_27 / K_i`; pinned in charter Section 3 |
| 14 Row order | Every estimator invariant to file row permutation; C1 asserted in `checks.py` |
| 15 Duplicate resolution | Latest `pull_date` snapshot supersedes earlier monthly extract snapshots; pinned in charter Section 4 |
| 16 Identity normalisation | Strip whitespace and normalize full-width Japanese prefecture codes to ASCII; map 18 FY2025 merged clinic IDs via `prefectural_clinic_mergers_fy25.tsv`; C4 |
| 17 Netting against gross | Overflow floored at zero (`max(0, D_{i,2027} - C_{i,2027})`); net outsourcing spread equals external tariff minus internal reagent cost; pinned in charter Section 3 |
| 18 Dimensional units | Specimens/year (`D_27`, `C_27`), JPY/specimen (`u_27`), JPY millions (`K_i`, avoided spend), JPY M per JPY 100M capex (Priority Yield); C4 |
| 19 Code and status semantics | Clinical tier codes and assay catalog groups mapped directly by shipped files (`fy2027_tier_contract_schedule.csv`, `kmdn_assay_catalog_fy24_fy26.csv`); never a stump |
| 20 Integerisation | Single whole facility selected (`TOP_K = 1`, full turnkey quote committed); C1 by construction |
| 21 Clause scope | Capital charter governs all 11 member laboratories uniformly for FY2027; C1 |
| 22 Forward window contents | FY2027 demand expansion multipliers shipped in `fy2027_tier_contract_schedule.csv`; FY2027 well budgets and capex quotes shipped in `consortium_equipment_quotes_fy27.json`; 14-month tariff compounding pinned in charter Section 3 |

## Literal reader

Executing `prompt.txt` together with `kmdn_fy2027_capital_charter.txt`, `fy2027_tier_contract_schedule.csv`, and `consortium_equipment_quotes_fy27.json` word for word fixes the 11-lab population, FY2027 window, trailing 12-month baseline, transfer-netted organic demand basis, 14-month constant-quality net spread compounding, two-stage Dorfman `max_k = 12` capacity basis, JPY 250.0M cap, and Priority Yield ranking, landing unambiguously on `Kyoto-Sakyo` (418.3) across all 12 defensible estimator variants.

## Prompt contract

May not drop: the single flagship host siting question (`Where across the Kansai Molecular Diagnostics and Biobank Consortium...`), the FY2027 planning horizon, the JPY 250.0 million capital ceiling, the full-quote single-facility award rule under the consortium capital charter, and the two requested deliverables by type (a CSV ranking every member site with forecast components and award decision, and a short slide deck opening on the selected host laboratory and ranking figures). May not add: any method name or hint, any rounding instruction, any warning, any file name, any role/persona, any candidate count (`11`), or any ampersand/em-dash/non-ASCII character.

## Frontier check

Precedents: R2 cites `N01`, `L01` (dismissed own evidence / method shortcut on cross-grain conservation); R3 cites `N02`, `L02` (self-confirming check / dismissed own evidence on bilateral superlative chaining); R4 cites `N03`, `L03` (narrow look / method shortcut on pooled imperfect-assay screening).
Shallow path checks: Hurried proportional allocation preserves district sums exactly yet leaves 6.56% district-month intake MAPE; monthly chained Fisher/Tornqvist uses textbook superlative weights yet fails 24-month continuous-SKU circularity by 17.89%; homogeneous Dorfman and pool-average cloglog GLM match marginal pool positivity yet overpredict low-risk `k=8` pool positivity by 2x (0.2957 vs 0.1482).
Assumption made false: Ecological homogeneity across shared municipal districts (refuted by `lab_specimen_intakes_fy24_fy26.csv` vs `prefectural_clinic_referrals_fy24_fy26.tsv`), bilateral index transitivity under rotating rebates (refuted by `external_reference_invoices_fy24_fy26.jsonl`), and perfect Stage-1 pool specificity / linear pool-mean risk (refuted by `analyzer_screening_batches_fy24_fy26.parquet`).
Forcing: All 12 coupled golden variants select Kyoto-Sakyo (minimum margin over #2 > 14 points on Priority Yield and > JPY 35M on gross avoided spend); every single shortcut, paired shortcut, over-correction, and run route (`reflex`, `rigorous`, `cutoff`, `generous`, `hedge`) lands on a wrong host (`Sakai-Minami`, `Otsu-Shiga`, `Kobe-Chuo`, `Toyonaka`, or `Nara-Kashihara`).
Noun swap: Nearest build on file (`handbook:3`, `ag_task14` v11 lineage, driver similarity 0.03) shares zero lessons, zero mechanisms, zero resolving moves, and zero decision structure; swapping nouns breaks all three statistical identification steps.
Run routes: `generous` (`Toyonaka`, 10/100), `calibrated` (`none`: no validation file observes true tier routing, underlying inflation, or Stage-2 individual positive IDs), `hedge` (`Sakai-Minami`, 10/100), `cutoff` (`Sakai-Minami`, 10/100).
Validation handles: None; no shipped table observes any stump's true parameter or the forward FY2027 target.
Forward window: FY2027 (`2027-04-01` to `2028-03-31`) strictly after `2026-12-04` as-of; history-mean/direct route selects `Otsu-Shiga` (645.8) instead of `Kyoto-Sakyo` (338.8).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Fellegi-Sunter record linkage | Independent field match probabilities | Cross-source linkage audit | Slot collision with in-flight build | No |
| KSS / AKM limited-mobility bias | Plug-in two-way FE variance unbiased | Leave-out quadratic form | Approved `ag_task2` collision | No |
| Pooled PCR Ct LoD truncation | Observed Ct distribution unclipped | Dilution curve | Closed truncation family (`OS-08`/`OS-22`) | No |
| Longitudinal ecological catchment-to-tier routing (`S1`) | Shared districts split tiers proportionally across labs (`N01`, `L01`) | District-month clinic referral totals vs transfer-netted lab intakes | None (worth 6.7x spread, 0% one-fact shortcut) | Yes |
| Multilateral GEKS/CCDI chain drift transitivity (`S2`) | Chained monthly superlative Fisher/Tornqvist is drift-free (`N02`, `L02`) | 24-month matched continuous-SKU circularity test | None (worth 41.8x spread, 0% one-fact shortcut) | Yes |
| Imperfect-assay group-testing MLE + risk-ordered Dorfman (`S3`) | Homogeneous pooling or pool-average cloglog GLM with `Se=Sp=1` (`N03`, `L03`) | Low-risk `k=8` Stage-1 pool positivity floor | None (worth 7.4x spread, 0% one-fact shortcut) | Yes |

## Stump factorial

Reflex route: Cleans all intake/transfer `pull_date` snapshots, normalizes full-width prefecture codes, maps FY2025 clinic mergers, nets multi-hop inter-lab courier transfers, and reads every charter definition literally, then takes proportional district-tier allocation (`S1`), monthly chained Fisher inflation (`S2`), and homogeneous Dorfman capacity (`S3`), selecting `Sakai-Minami` (495.7 vs `Kyoto-Sakyo` 116.0) and earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| Snapshot deduplication, prefecture normalization, merger crosswalk, and multi-hop transfer netting | reflex | Applied cleanly by every careful run | R44 | Same call (reflex) | Same call (reflex) | Yes |
| S1: Shared-district clinical-tier ecological routing deconvolution | stump | District-proportional tier split | N01, L01 | Otsu-Shiga (411.2 vs Kyoto-Sakyo 371.8) | Sakai-Minami (still misses; 35/100) | No (4 dependent steps; 0% shortcut) |
| S2: Transitive multilateral GEKS/CCDI constant-quality tariff index | stump | Monthly bilateral chained Fisher | N02, L02 | Sakai-Minami (354.2 vs Kyoto-Sakyo 126.9) | Sakai-Minami (still misses; 35/100) | No (4 dependent steps; 0% shortcut) |
| S3: Imperfect-assay individual group-testing MLE and risk-ordered Dorfman capacity | stump | Homogeneous Dorfman / pool-average cloglog GLM | N03, L03 | Sakai-Minami (473.2 vs Kyoto-Sakyo 429.1) | Otsu-Shiga (still misses; 35/100) | No (4 dependent steps; 0% shortcut) |

## Open members

Direct route: Raw YoY intake extrapolation without transfer netting, raw unit-value shift, and historical FIFO throughput yields `Otsu-Shiga` (645.8) and `Sakai-Minami` (522.9) ahead of `Kyoto-Sakyo` (338.8).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Kyoto-Sakyo | +35.1 above #2 Kobe-Chuo (418.3 vs 383.2) | 6.97 | 116.0 (wrong: out) | 338.8 (wrong: out) | S1, S2 |
| Sakai-Minami | -68.8 below #1 Kyoto-Sakyo (349.5 vs 418.3) | 16.8 | 495.7 (wrong: #1) | 522.9 (wrong: #2 > reflex #2) | S3 |
