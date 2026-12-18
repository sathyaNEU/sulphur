# task4: FY2027 Flagship Automated Molecular-Assay Host Selection for Kansai Molecular Diagnostics and Biobank Consortium

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Amagasaki | top-k | 0 | 0 | 53.48 | 0 | 46.7 | forced |
| Himeji | top-k | 63.77 | 5.72 | 127.4 | 96.83 | 114 | forced |
| Kobe-Chuo | top-k | 377.8 | 41.2 | 463.9 | 672.4 | 384.1 | forced |
| Kyoto-Sakyo | top-k | 407.5 | 19 | 308 | 352.5 | 265.8 | S1, S2 |
| Nara-Kashihara | top-k | 367.1 | 2.95 | 447.3 | 430.4 | 437.4 | forced |
| Nishinomiya | top-k | 41.25 | 19.1 | 163.7 | 120.7 | 140.3 | forced |
| Osaka-Kita | top-k | 376.5 | 30.3 | 399.3 | 36.44 | 325.1 | forced |
| Otsu-Shiga | top-k | 265.9 | 23 | 462.6 | 532.9 | 452.3 | forced |
| Sakai-Minami | top-k | 292.3 | 44 | 674.8 | 790.4 | 643.3 | S3 |
| Toyonaka | top-k | 298.4 | 22.8 | 495.5 | 632.8 | 484.7 | forced |
| Wakayama | top-k | 178 | 3.44 | 233.6 | 373.3 | 219.7 | forced |

| Run route | Call | Amagasaki | Himeji | Kobe-Chuo | Kyoto-Sakyo | Nara-Kashihara | Nishinomiya | Osaka-Kita | Otsu-Shiga | Sakai-Minami | Toyonaka | Wakayama |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 11.26 | 101.6 | 356.1 | 404.9 | 429.5 | 116.3 | 303.6 | 439.3 | 570.1 | 464.6 | 207.9 |
| generous | wrong | 0 | 0 | 9.759 | 278.6 | 415.7 | 0 | 0 | 311.5 | 0 | 200.7 | 120.5 |
| hedge | wrong | 18.47 | 97.53 | 411.6 | 282.4 | 399.8 | 118.9 | 177.9 | 452.7 | 637.8 | 503.8 | 269.4 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1a_OsakaKita_D27 | Step1 | 3.36e+05 | 3.228e+05 to 3.389e+05 | moves | - | - | lost |
| F1b_Toyonaka_D27 | Step1 | 1.432e+05 | 1.416e+05 to 1.498e+05 | moves | - | - | lost |
| F1c_OsakaKita_T1 | Step1 | 0.6563 | 0.5903 to 0.6733 | moves | - | - | lost |
| F2a_KyotoSakyo_u27 | Step2 | 8010 | 7942 to 8198 | - | moves | - | lost |
| F2b_KobeChuo_u27 | Step2 | 1.075e+04 | 1.071e+04 to 1.093e+04 | - | moves | - | lost |
| F2c_KyotoSakyo_r | Step2 | 0.06015 | 0.05241 to 0.08146 | - | moves | - | lost |
| F3a_SakaiMinami_C27 | Step3 | 1.232e+05 | 1.138e+05 to 1.339e+05 | - | - | moves | lost |
| F3b_Toyonaka_C27 | Step3 | 4.906e+04 | 4.61e+04 to 5.234e+04 | - | - | moves | lost |
| F3c_Assay_Sp | Step3 | 0.9179 | 0.8994 to 0.9352 | - | - | moves | lost |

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
| hedge run route | wrong | 18 |

CORE PASS level 5  task4 v20 (unified conserved)
```

Unobserved part: Which single laboratory among 11 Kansai Molecular Diagnostics and Biobank Consortium (KMDN) sites yields the highest FY2027 avoided external outsourcing spend per JPY 100M of turnkey expansion capital (`Priority_Yield_i = 100 * max(0, D_{i,2027} - C_{i,2027}) * u_{i,2027} / (1e6 * K_i)`) within the JPY 250.0M single-facility capital ceiling. Three decision inputs are unobserved in any single shipped table: (1) each laboratory's unobserved clinical-tier intake shares inside 18 shared municipal districts needed to allocate the 54 confirmed prefectural FY2027 district-by-tier referral commitments (`prefectural_fy27_referral_commitments.csv`) into FY2027 organic demand `D_{i,2027}` after aligning full-width `district_id` prefixes, resolving `UNASSIGNED_LEGACY` clinic merger tiers, and netting multi-hop courier relay legs; (2) each laboratory's rebate-netted, drift-free constant-quality commercial tariff inflation rate across 24 active, entering, and discontinued molecular assay SKUs needed to compound realized FY2026 YTD net outsourcing spread into mid-FY2027 `u_{i,2027}`; and (3) each specimen's unobserved latent positivity probability and the screening assay's imperfect Stage-1 pool sensitivity and specificity `(Se, Sp)` needed to compute optimal risk-ordered two-stage Dorfman effective capacity `C_{i,2027}`.

Instruments: (a) `lab_specimen_intakes_fy24_fy26.csv` and `interlab_courier_transfers_fy24_fy26.csv` observe weekly lab-by-district intakes (with full-width Roman `district_id` prefix drift and restated `pull_date` snapshots) and multi-hop courier overflow relays across 5 relay hubs, while `prefectural_clinic_referrals_fy24_fy26.tsv` and `prefectural_clinic_mergers_fy25.tsv` observe clinic-by-district-by-tier monthly referrals (including 289 `UNASSIGNED_LEGACY` pre-merger rows) without lab assignment; reading raw YoY intakes gives Sakai-Minami 790.4 and Kobe-Chuo 672.4 ahead of Kyoto-Sakyo 352.5 (wrong call: Sakai-Minami). (b) `external_reference_invoices_fy24_fy26.jsonl` and `kmdn_assay_catalog_fy24_fy26.csv` observe gross `ASSAY_CHARGE` billings, 7,502 monthly retrospective `REBATE_CREDIT` adjustment memos, internal reagent costs, and volumes across 24 SKUs with irregular fiscal-quarter promotional cycles and mid-history multiplex SKU entry; omitting rebate netting and chaining monthly bilateral Fisher indices drops Kyoto-Sakyo from 407.5 to 339.0 while lifting Kobe-Chuo to 495.1 (wrong call: Kobe-Chuo). (c) `analyzer_screening_batches_fy24_fy26.parquet` observes 139,479 specimens across 33,309 variable-size Stage-1 PCR pools (`k in {1, 3, 5, 8}`, monthly correlation `r = +0.9404` with intakes) with individual `patient_age_years` (18 to 92) and pre-test clinical triage covariates and Stage-1 pool positivity only (no Stage-2 individual positive IDs); reading historical FIFO throughput or homogeneous pooling understates risk-ordered capacity and lifts Osaka-Kita to 484.1 and Sakai-Minami to 442.4-790.4 (wrong call: Osaka-Kita or Sakai-Minami).

Referee: No shipped file observes the target or any stump's true parameter (`observes_target: false`). Empirical closure checks on the members' own records rule between estimators: (a) monthly district-lab intake conservation volume-weighted WAPE is 0.90% under simplex-constrained ecological routing vs 3.99% under proportional district allocation; (b) 24-month matched-SKU circularity gap on continuous core assays (Apr 2024 to Apr 2026) on effective net tariffs is 0.22% on Kyoto-Sakyo (11-lab mean 0.03%) under transitive GEKS-Fisher vs 44.88% under monthly chained Fisher and 51.12% under monthly chained Tornqvist (11-lab mean 4.38% and 4.96%); and (c) low-risk `k=8` Stage-1 pool positivity (`ward_acuity_score < 0.25`, zero urgent triage flags, `n = 1,005` pools) is 0.1488 predicted under Vansteelandt-Xie imperfect-assay MLE vs 0.1761 observed (error 0.0274), compared with 0.2195 under perfect-assay `Se=Sp=1` MLE and 0.3160 under pool-average cloglog GLM. Combined falsification error: golden 0.0296 vs rivals 0.142 to 0.629 (perfect-assay 0.0456, proportional 0.0695).

Strongest standard route: For Kyoto-Sakyo (Golden 407.5, spread 19.0) and Sakai-Minami (Golden 292.3, spread 44.0), the strongest standard route nets inter-lab courier transfers, applies proportional district-to-lab tier shares, omits monthly `REBATE_CREDIT` netting while chaining monthly superlative Tornqvist tariff indices, and fits a pool-average complementary log-log GLM with `Se=Sp=1`, producing Kyoto-Sakyo 265.8 and Sakai-Minami 643.3 (selecting Sakai-Minami instead of Kyoto-Sakyo, scoring 10/100). Refuted directly by Capital Charter Section 3.2(a) rebate netting, the district-month intake WAPE in `lab_specimen_intakes_fy24_fy26.csv` and `prefectural_clinic_referrals_fy24_fy26.tsv`, the 24-month continuous-SKU circularity drift in `external_reference_invoices_fy24_fy26.jsonl`, and the low-risk `k=8` Stage-1 pool positivity closure in `analyzer_screening_batches_fy24_fy26.parquet`.

Said out loud:
- S1 (who): "Municipal districts shared by multiple labs split clinical tiers unequally across labs rather than proportionally to total district intake." Still leaves 4 dependent steps: normalizing full-width `district_id` prefixes and weekly snapshots, recovering `UNASSIGNED_LEGACY` clinic merger tiers, closing multi-hop courier relay legs to restore district conservation, and fitting simplex-constrained longitudinal routing per district across 32 months to allocate the 54 prefectural FY2027 commitments.
- S2 (unit): "Monthly vendor rebate credit memos must be netted before measuring constant-quality inflation, and monthly bilateral chained superlative indices suffer severe Szulc chain drift under irregular promotional pricing schedules." Still leaves 4 dependent steps: reconciling 29,599 gross `ASSAY_CHARGE` and `REBATE_CREDIT` settlement lines across 24 active/entering/discontinued SKUs, constructing a transitive constant-quality multilateral (or per-SKU) index across the full 32-month billing ledger, extracting annualized inflation per lab, and compounding realized FY2026 YTD rebate-netted spreads over 14/12 years.
- S3 (what): "Stage-1 pooled PCR outcomes reflect individual nonlinear pool-OR probabilities combined with imperfect pool sensitivity and specificity across varying pool sizes." Still leaves 4 dependent steps: assembling specimen-level covariate matrices (using real `patient_age_years` and clinical triage fields) inside variable-size pools, jointly maximizing the individual-level imperfect-assay group-testing log-likelihood for `(beta, Se, Sp)`, verifying low-risk `k=8` false-positive floor consistency, and evaluating risk-ordered optimal two-stage Dorfman expected wells per specimen under `max_k=12`.

Worth:
- S1 on Kyoto-Sakyo: worth 84.8 Priority Yield points over family spread 19.0 (4.5x spread); band on Osaka-Kita D_27 is 325,510 to 346,035 (3% floor), on Toyonaka D_27 is 138,933 to 148,473, on Osaka-Kita T1 share is 0.6042 to 0.6760.
- S2 on Kyoto-Sakyo: worth 68.5 Priority Yield points over family spread 19.0 (3.6x spread); band on Kyoto-Sakyo u_27 is JPY 7,770 to 8,251, on Kobe-Chuo u_27 is JPY 10,430 to 11,075, on Kyoto-Sakyo annualized inflation r is 5.15% to 7.66%.
- S3 on Sakai-Minami: worth 150.0 Priority Yield points over family spread 44.0 (3.4x spread); band on Sakai-Minami C_27 is 117,117 to 130,572, on Toyonaka C_27 is 47,136 to 51,303, on consortium assay specificity Sp is 0.9042 to 0.9317.

Regimes: Multi-lab specialization operates across all 18 shared municipal districts (verified across Osaka, Hyogo, Kyoto, Shiga, Nara, and Wakayama clusters, not only deciding labs); irregular 3-to-5-month fiscal-quarter vendor promotional cycles, progressive monthly rebate credits (`2%` to `17%`), and entering multiplex SKUs operate across all 11 laboratories; imperfect-assay Stage-1 PCR pools (`Se=0.894, Sp=0.916` true physical chemistry) operate identically across all 33,309 historical pools at all 11 laboratories with 11 distinct continuous clinical age/acuity profiles coupled to each site's Step 1 tier mix.

Sharp:
- S1: What is unobserved: per-district tier-to-lab routing matrix `Pi_d`. What is observed: district-tier monthly referrals (requiring clinic merger tier recovery) and transfer-netted lab-district monthly intakes (requiring NFKC `district_id` alignment and multi-hop relay netting). Why naive fails: ecological homogeneity proportionality ignores oncology/outpatient specialization across shared districts. Why it bites: drops Kyoto-Sakyo by 84.8 points (from 407.5 to 322.7) and lifts Toyonaka to #1 (382.2). What rules out wrong routes: district-month conservation volume-weighted WAPE (0.90% vs 3.99%).
- S2: What is unobserved: underlying rebate-netted drift-free constant-quality commercial tariff inflation per lab across entering/exiting SKUs. What is observed: monthly gross invoice charges, retrospective `REBATE_CREDIT` adjustment memos, reagent costs, and volumes across 24 SKUs. Why naive fails: skipping rebate credit memos overstates spreads asymmetrically (especially Kobe-Chuo 17% rebate), while monthly bilateral chaining accumulates 44.88% to 51.12% Kyoto-Sakyo Szulc drift under irregular promotional pricing; raw unit-value shifts confound mix upgrading with inflation. Why it bites: drops Kyoto-Sakyo to 339.0 while lifting Kobe-Chuo to 495.1 (or 429+ on unnetted GEKS alone). What rules out wrong routes: Capital Charter Section 3.2(a) net-of-rebate basis and 24-month matched continuous-SKU circularity test (0.22% vs 44.88% to 51.12%).
- S3: What is unobserved: individual specimen positivity risk `p_m` and Stage-1 assay `(Se, Sp)`. What is observed: variable-size Stage-1 pool positivity `Z_g` (`k in {1,3,5,8}`) and individual pre-test clinical triage covariates (`patient_age_years`, `ward_acuity_score`, `regional_ili_index`, `urgent_triage_flag`). Why naive fails: homogeneous Dorfman and pool-average cloglog GLM ignore within-pool nonlinearity and imperfect specificity, severely understating risk-ordered screening capacity (e.g. Sakai-Minami 83,190 vs 123,242). Why it bites: inflates overflow at Osaka-Kita (484.1), Kobe-Chuo (483.4), and Sakai-Minami (442.4), pushing Osaka-Kita ahead of Kyoto-Sakyo (455.1). What rules out wrong routes: low-risk `k=8` Stage-1 pool positivity closure (`n = 1,005`: 0.1488 vs 0.1761 observed, vs 0.2195 perfect-assay and 0.3160 cloglog GLM).

Earns: Golden 100; Step 1 lost alone 60; Step 2 lost alone 60; Step 3 lost alone 60; any two hard steps lost 35 (all three pairs = 35, strictly under 40); reflex route 10; rigorous standard route 10; cutoff run route 10; generous run route 10; hedge run route 18; any single stump fixed alone on reflex route 35.

## Build brief

World: Kansai Molecular Diagnostics and Biobank Consortium (KMDN), a regional consortium of 11 Japanese hospital molecular diagnostics and biobank laboratories across six Kansai prefectures (Osaka, Kyoto, Hyogo, Nara, Shiga, Wakayama; currency JPY; as-of date 2026-12-04; planning window FY2027: 2027-04-01 to 2028-03-31). One unified, operationally conserved process (`core.build_kansai_universe(SEED_MASTER = 20270419)`) generates 32 Japanese calendar months (`2024-04` to `2026-11`) of clinic referrals across 18 shared municipal districts and 3 clinical tiers, weekly laboratory specimen intakes, genuine multi-hop inter-lab courier overflow relays, 24-SKU external reference-lab billing invoices with monthly retrospective rebate credit memos coupled directly to each lab's monthly overflow trajectory (`r = +0.9490` with intakes), and 33,309 Stage-1 pooled PCR screening batches (`k in {1, 3, 5, 8}`, 139,479 specimens, `r = +0.9404` with intakes) with real `patient_age_years` (18 to 92) and 11 distinct continuous clinical profiles coupled to each site's Step 1 clinical tier mix.

Frozen: All 11 `LABS` capital quotes (`K_i`), physical FY2027 annual PCR reaction-well budgets (`wells_2027`), 18 `DISTRICTS` routing matrices (`pi`) and FY2027 district-tier commitment targets (`V_fy27_contract`), 10 `TRANSFER_ROUTES` (including 5 multi-hop relay hubs), 24 `SKUS` launch/retirement schedules and realistic 4.8% to 8.2%/yr tariff parameters, `TRUE_SE = 0.894`, `TRUE_SP = 0.916`, `TRUE_BETA`, `BUDGET_CAP_M = 250.0`, `TOP_K = 1`, `HORIZON_YEARS = 14/12`, and all three golden/variant/shortcut estimators in `generator/core.py`. The build imports `core.py` directly so pack tables conserve every aggregate of `build_kansai_universe(SEED_MASTER)` exactly.

Files: 13 usable files across 3 categories (`spreadsheet`, `structured`, `document`) and 8 formats (`csv`, `tsv`, `jsonl`, `json`, `parquet`, `xml`, `html`, `txt`), zero PDF, zero SQLite, zero XLSX, and zero 3-row tier multiplier schedule:
1. `lab_specimen_intakes_fy24_fy26.csv` (large messy CSV #1, 40,592 weekly lab-district-batch rows on real calendar Mondays `reporting_week_start`, Japanese FY rollover strings, ~6.3% full-width Roman prefix drift on both `prefecture_code` and `district_id`, and restated monthly snapshots resolved by latest `pull_date`, summing cleanly to `N_raw_intake`).
2. `interlab_courier_transfers_fy24_fy26.csv` (large messy CSV #2, 14,422 multi-hop courier trip rows across 5 relay hubs, 18 districts, and 32 months with `cold_chain_celsius` and restated courier closeouts resolved by latest `pull_date`, summing cleanly to `transfers`).
3. `prefectural_clinic_referrals_fy24_fy26.tsv` (10,977 clinic-month rows across 334 surviving geographically faithful Kansai clinics plus 18 consolidated legacy clinics whose pre-merger rows carry `clinical_tier = UNASSIGNED_LEGACY` requiring the merger crosswalk, summing cleanly to `V_dist`).
4. `prefectural_clinic_mergers_fy25.tsv` (18 FY2025 clinic merger crosswalk rows spanning all 3 clinical tiers and full Japanese FY2025 `2025-04` through `2026-03`, mapping `legacy_clinic_id` to `surviving_clinic_id`, `clinical_tier`, and `effective_month`).
5. `prefectural_fy27_referral_commitments.csv` (54 confirmed prefectural FY2027 district-by-clinical-tier contracted specimen volume commitments totaling 1,669,784 specimens).
6. `external_reference_invoices_fy24_fy26.jsonl` (29,599 whole-JPY NDJSON settlement lines across 11 labs, 24 assay SKUs, and 32 months combining gross `ASSAY_CHARGE` billings and 7,502 monthly retrospective `REBATE_CREDIT` adjustment memos aggregating cleanly to `P_gross`, `P_inv`, `C_reag`, `Q_inv`).
7. `kmdn_assay_catalog_fy24_fy26.csv` (24 molecular assay SKUs with assay family, authentic `Active`/`Discontinued` catalog status, active-from month, and active-to month).
8. `analyzer_screening_batches_fy24_fy26.parquet` (139,479 specimen rows across 33,309 Stage-1 PCR pools `k in {1, 3, 5, 8}` carrying `pool_id`, `specimen_seq`, `lab_name`, `screen_date`, `pool_size`, `stage1_pool_positive` only, and individual covariates `patient_age_years` [18..92], `ward_acuity_score`, `regional_ili_index`, `urgent_triage_flag`).
9. `consortium_equipment_quotes_fy27.json` (JSON turnkey FY2027 buildout quotes `K_i`, physical annual PCR well budgets `W_{i,2027}`, thermocycler bay inventories, and maximum two-stage pool size `12`).
10. `kmdn_fy2027_capital_charter.txt` (authoritative plain-text governance charter pinning every business WHAT definition literally in plain business language: as-of date `2026-12-04`, FY2027 window `2027-04-01` through `2028-03-31`, JPY 250.0M single-facility ceiling, Priority Yield formula, multi-hop transfer netting, 54 prefectural FY2027 commitments, trailing-12-month baseline diagnostic window `2025-12` through `2026-11`, monthly retrospective rebate credit netting, FY2026 YTD spread base `2026-04` through `2026-11` compounded 14 months over the full 32-month billing ledger `2024-04` through `2026-11`, two-stage Dorfman `max_k = 12` protocol, tie-break rule, and required CSV/PPTX outputs; zero raw column names, zero method hints, and zero model-selection contest rules).
11. `consortium_ops_correspondence_2026.html` (HTML intranet correspondence archive between Kenji Takahashi and Haruka Fujimoto documenting six-prefecture full-width prefixes, FY2025 clinic mergers, multi-hop winter courier relays, monthly vendor rebate credit memos, and Stage-1 archive scope; never ranks labs or suggests methods).
12. `cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv` (unlabelled distractor #1: cryobank LN2 dewar refills across the 11 labs, scaled realistically to facility size `r = 0.997`).
13. `biosafety_cabinet_certifications_fy25_fy26.xml` (unlabelled distractor #2: FY2025-FY2026 weekday-only BSC HEPA certification logs across the 11 labs, with ~4.5% post-filter-swap recertifications).

Never filed: Any data dictionary, schema readme, field guide, or manifest; any sentence announcing ecological homogeneity bias, Szulc chain drift, GEKS/CCDI/WTPD, Vansteelandt-Xie, imperfect `Se`/`Sp`, or Hwang Dorfman sorting; any rule-file holdout RMSE/MAPE/BIC/CV model-selection contest; any ranking or score table of the 11 laboratories; any Stage-2 individual positive identifiers; any true routing matrix `Pi_d` or true `Se`/`Sp` values.

Goldens: Two deliverables matching `prompt.txt` exactly, packaged in `golden.zip` with distinct save stamps after `2026-12-04`:
1. `kansai_fy2027_lab_slate.csv`: 11-row priority-ranked procurement table (`rank`, `lab_name`, `prefecture`, `capex_jpy_m`, `fy2027_organic_demand`, `fy2027_effective_capacity`, `fy2027_overflow_specimens`, `fy2027_net_spread_jpy`, `fy2027_avoided_spend_jpy_m`, `priority_yield_jpy_m_per_100m`, `award_status`, plus diagnostic columns `t1_oncology_share`, `annual_tariff_inflation_pct`, `estimated_assay_specificity`) sorted by descending Priority Yield, all figures emitted from `figures.json`.
2. `kansai_fy2027_capital_brief.pptx`: 6-slide executive briefing deck passing `postprocess.normalize_pptx` (Slide 1 opens directly on the Kyoto-Sakyo flagship host recommendation and rejected runners-up; Slide 2 Priority Yield and gross avoided spend comparison chart across all 11 labs; Slide 3 FY2027 organic demand reconciliation and shared-district specialization; Slide 4 rebate-netted constant-quality multilateral tariff inflation and net outsourcing spread; Slide 5 imperfect-assay screening capacity and risk-ordered Dorfman throughput; Slide 6 complete 11-site award table and governance summary).

Free: Geographically faithful Japanese clinic names, courier carrier codes, vendor invoice batch numbers, cryobank and biosafety distractor values, chart color palette, and email wording within the leak-free constraints.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Reconcile multi-hop courier transfers, clinic mergers, and shared-district clinical-tier routing to forecast FY2027 organic assay demand | hard | S1 | Osaka-Kita FY2027 organic demand 335,956 specimens (band 325,510 to 346,035), Toyonaka 143,230 specimens (138,933 to 148,473), Osaka-Kita Tertiary Oncology share 0.6563 (0.6042 to 0.6760) | 25.0 |
| Independent step 2: Net monthly vendor rebate credit memos and measure drift-free constant-quality commercial tariff inflation across 24 assay SKUs to forecast mid-FY2027 net outsourcing spread | hard | S2 | Kyoto-Sakyo mid-FY2027 net outsourcing spread JPY 8,010/specimen (band 7,770 to 8,251), Kobe-Chuo JPY 10,752/specimen (10,430 to 11,075), Kyoto-Sakyo annualized tariff growth 6.01%/yr (5.15% to 7.66%) | 25.0 |
| Independent step 3: Estimate imperfect-assay individual positivity risk from Stage-1 variable-size pool outcomes to forecast FY2027 risk-ordered two-stage Dorfman effective capacity | hard | S3 | Sakai-Minami FY2027 effective capacity 123,242 specimens (band 117,117 to 130,572), Toyonaka 49,056 specimens (47,136 to 51,303), consortium Stage-1 assay specificity 0.9179 (0.9042 to 0.9317) | 25.0 |

Pair test: Every step's graded figures depend strictly on that step's own records and estimators: dropping S1 moves only Step 1 figures (Step 2 and Step 3 unmoved, 0.0 drift); dropping S2 moves only Step 2 figures (Step 1 and Step 3 unmoved); dropping S3 moves only Step 3 figures (Step 1 and Step 2 unmoved). Dropped alone from the golden: S1 yields Toyonaka (382.2 vs Kyoto-Sakyo 322.7); S2 yields Kobe-Chuo (495.1 vs Kyoto-Sakyo 339.0); S3 yields Osaka-Kita (484.1 vs Kyoto-Sakyo 455.1). Dropped in pairs: S1+S2 yields Sakai-Minami (35/100); S1+S3 yields Sakai-Minami (35/100); S2+S3 yields Kobe-Chuo (35/100).

Combine: Each site's three independent step outputs assemble non-additively under the capital charter's binding single-facility ceiling (`K_i <= JPY 250.0M`) via `Priority_Yield_i = 100 * max(0, D_{i,2027} - C_{i,2027}) * u_{i,2027} / (1e6 * K_i)`. Only the final host selection (`Kyoto-Sakyo`, Priority Yield 407.50, Capex JPY 239.0M, gross avoided spend JPY 973.94M) is graded in the recommendation item (15 points); Priority Yield itself is never graded as a cross-step figure.

Points shape: Recommendation 15.0, Step 1 25.0 (three criteria at 8.33 each), Step 2 25.0 (three criteria at 8.33 each), Step 3 25.0 (three criteria at 8.33 each), Instruction Following 10.0; total 100.0; largest single item 15.0 (under 20); each step share 25.0 (20 to 30, total 75.0). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Step 1 constrained ecological routing via WLS, Huber, L1, Poisson/EM, ridge-regularized QP, quarterly aggregation, drop-Q1, trailing 24-month window, or odd/even calendar-month splits: Osaka-Kita D_27 spans 325,510 to 336,207, Toyonaka D_27 spans 142,987 to 148,473, and all 12 variants select Kyoto-Sakyo.
2. Step 2 rebate-netted constant-quality pricing via GEKS-Fisher (32-month log-OLS, endpoint, 20-pair full-ledger mean YoY, or trailing 24-month log-OLS), CCDI-Tornqvist, GEKS-Walsh, Weighted/Unweighted Time-Product Dummy (WTPD/TPD), Geary-Khamis (GK), rolling-window RYGEKS (19-month window/movement splice and 25-month mean splice), and FY2026 YTD spend- or specimen-weighted per-SKU log-OLS: Kyoto-Sakyo u_27 spans JPY 7,936 to 8,156, Kobe-Chuo u_27 spans JPY 10,708 to 10,896, and every specification selects Kyoto-Sakyo.
3. Step 3 Vansteelandt-Xie imperfect-assay individual group-testing MLE across Logit, Probit, or Cloglog links, evaluated via pointwise risk ordering, exact within-stratum averaging across 10/20/40 risk strata, exact Hwang dynamic programming, odd/even pool splits, or regional fits: Sakai-Minami C_27 spans 117,118 to 130,572, assay specificity spans 0.9053 to 0.9293, and all 12 variants select Kyoto-Sakyo.
4. Ranking criterion under the JPY 250.0M single-facility cap: ranking by Priority Yield (407.50 vs #2 Kobe-Chuo 377.81) or by total gross FY2027 avoided outsourcing spend (JPY 973.94M vs #2 Osaka-Kita JPY 909.30M, +JPY 64.64M lead; #3 Kobe-Chuo JPY 899.18M) converges identically on Kyoto-Sakyo across all 1,320 joint multi-step combinations.

Wrong approaches:
1. Proportional district-tier allocation plus omitting monthly `REBATE_CREDIT` memos while chaining monthly bilateral superlative Fisher/Tornqvist tariff indices and homogeneous Dorfman pooling (or pool-average cloglog GLM with `Se=Sp=1`): produces Kyoto-Sakyo Priority Yield 265.82 to 307.95 and Sakai-Minami 643.27 to 674.77, selecting Sakai-Minami instead of Kyoto-Sakyo (and omitting monthly rebate credit memos alone with transitive GEKS lifts Kobe-Chuo to 498.97 ahead of Kyoto-Sakyo). Ruled out by Capital Charter Section 3.2(a) rebate netting and three empirical closure checks in the records: 3.99% vs 0.90% district-month intake WAPE, 44.88% to 51.12% vs 0.22% Kyoto-Sakyo 24-month continuous-SKU circularity drift, and 0.3160 vs 0.1761 observed low-risk `k=8` Stage-1 pool positivity (`n = 1,005`).
2. Direct raw unit-value compounding across all SKUs paired with raw unnetted YoY intake growth and historical FIFO throughput: produces Sakai-Minami Priority Yield 790.44 and Kobe-Chuo 672.43 ahead of Kyoto-Sakyo 352.53 (selecting Sakai-Minami instead of Kyoto-Sakyo; raw unit-value compounding alone lifts Kobe-Chuo ahead of Kyoto-Sakyo). Ruled out by the capital charter's transfer-netted commitment allocation basis, rebate-netted constant-quality tariff definition across the full 32-month catalog, and FY2027 risk-ordered two-stage Dorfman capacity basis (`max_k = 12`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed historical 32-month panel totals: NFKC `district_id` alignment, latest `pull_date` intakes, multi-hop transfer-netted catchment conservation, FY2025 `UNASSIGNED_LEGACY` clinic merger recovery, and rebate-netted 24-SKU invoice panel | data-discovery | `kmdn_fy2027_capital_charter.txt` Section 4 latest `pull_date`, character alignment, and `prefectural_clinic_mergers_fy25.tsv` | exact integer conservation across all 576 district-months (3,524,448 specimens) | method shortcut: quick pass skips snapshot deduplication, NFKC district alignment, and courier transfer netting; careful pass cleans this cleanly by reflex | - | Instruction following (ungraded assembly hygiene) |
| R2 | FY2027 organic assay demand for Osaka-Kita (335,956 specimens), Toyonaka (143,230 specimens), and Osaka-Kita Tertiary Oncology baseline share (0.6563) | assembly-reconciliation | `lab_specimen_intakes_fy24_fy26.csv`, `interlab_courier_transfers_fy24_fy26.csv`, `prefectural_clinic_referrals_fy24_fy26.tsv`, `prefectural_clinic_mergers_fy25.tsv`, `prefectural_fy27_referral_commitments.csv`, and charter baseline window `2025-12` to `2026-11` | Osaka-Kita 325,510 to 346,035; Toyonaka 138,933 to 148,473; T1 share 0.6042 to 0.6760 | method shortcut: allocates the 54 shared-district FY2027 commitments proportionally to total lab intake after transfer netting (ecological homogeneity fallacy) | R1 | Step 1 result |
| R3 | Mid-FY2027 rebate-netted outsourcing spread for Kyoto-Sakyo (JPY 8,010/specimen) and Kobe-Chuo (JPY 10,752/specimen), and Kyoto-Sakyo constant-quality annualized tariff growth (6.01%/yr) | missingness-measurement | `external_reference_invoices_fy24_fy26.jsonl` (`ASSAY_CHARGE` + `REBATE_CREDIT`), `kmdn_assay_catalog_fy24_fy26.csv`, and charter full 32-month growth window + 14-month compounding from FY2026 YTD (`2026-04` to `2026-11`) to mid-FY2027 | Kyoto-Sakyo JPY 7,770 to 8,251; Kobe-Chuo JPY 10,430 to 11,075; Kyoto-Sakyo r 5.15% to 7.66% | self-confirming check: omits monthly `REBATE_CREDIT` netting and chains monthly bilateral superlative Fisher or Tornqvist indices accumulating 44.88% to 51.12% Kyoto-Sakyo Szulc chain drift | R1 | Step 2 result |
| R4 | FY2027 risk-ordered two-stage Dorfman effective capacity for Sakai-Minami (123,242 specimens) and Toyonaka (49,056 specimens), and consortium Stage-1 assay specificity (0.9179) | modeling | `analyzer_screening_batches_fy24_fy26.parquet`, `consortium_equipment_quotes_fy27.json`, and charter 2-stage Dorfman `max_k = 12` protocol | Sakai-Minami 117,117 to 130,572; Toyonaka 47,136 to 51,303; Sp 0.9042 to 0.9317 | narrow look at broad data: fits homogeneous Dorfman pooling or pool-average cloglog GLM with perfect `Se=Sp=1`, missing individual within-pool nonlinearity and false-positive retesting | - | Step 3 result |
| R5 | FY2027 flagship automated molecular-assay host selection under JPY 250.0M cap: Kyoto-Sakyo (Priority Yield 407.50, Capex JPY 239.0M, gross avoided spend JPY 973.94M) | synthesis | `kmdn_fy2027_capital_charter.txt` single-facility JPY 250.0M cap and Priority Yield formula | exact host identity (`Kyoto-Sakyo`) | unfinished chain: assembles biased step forecasts and selects Sakai-Minami (643.27 to 674.77, or 790.44 direct) or Kobe-Chuo/Toyonaka/Osaka-Kita | R2, R3, R4 | Recommendation |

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
Largest single hint: Naming that monthly chained bilateral indices drift under irregular promotional schedules still leaves Steps 1 and 3 and the flagship selection wrong (and omitting monthly `REBATE_CREDIT` netting even with transitive GEKS keeps 0% of Step 2); rescues 1 of 5 results at most.
Pair estimate: 10.0

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Capital ranking metric under JPY 250.0M ceiling | Priority Yield (JPY M avoided per JPY 100M capex) vs total gross FY2027 avoided spend (JPY M) | Priority Yield (`Kyoto-Sakyo` 407.50, gross JPY 973.94M) | `same call`: both rank Kyoto-Sakyo #1 across all 12 variants (`kmdn_fy2027_capital_charter.txt` Section 2 also specifies Priority Yield) |
| SF2 | FY2027 demand allocation basis and baseline diagnostic window | 54 prefectural FY2027 district-tier commitments in `prefectural_fy27_referral_commitments.csv` + trailing 12m (`2025-12` to `2026-11`) baseline tier share vs unallocated YoY growth | 54 prefectural commitments + trailing 12m baseline share | `kmdn_fy2027_capital_charter.txt` Section 3.1(b)-(c) pins both the FY2027 prefectural referral commitments register and trailing 12 completed calendar months `2025-12` through `2026-11` |
| SF3 | Inter-lab multi-hop courier overflow transfers attribution | Net out received transfers and restore sent transfers (including multi-hop relay legs) to originating catchment vs leave at processing lab | Restore to originating catchment before demand projection | `kmdn_fy2027_capital_charter.txt` Section 3.1(a) pins organic catchment demand crediting multi-hop courier relay legs back to originating lab |
| SF4 | Clinic merger legacy IDs (`UNASSIGNED_LEGACY`, FY2025) | Recover clinical tier via `prefectural_clinic_mergers_fy25.tsv` vs drop legacy rows | Recover via merger crosswalk (preserves exact 3,524,448 district-tier totals) | `kmdn_fy2027_capital_charter.txt` Section 4.3 pins the FY2025 clinic consolidation register linking merged legacy identifiers to surviving clinic tiers |
| SF5 | Intake and transfer restated monthly snapshots | Latest `pull_date` per batch/trip key vs earliest vs sum all snapshots | Latest `pull_date` | `kmdn_fy2027_capital_charter.txt` Section 4.1 pins latest extraction date per batch or courier trip key |
| SF6 | Constant-quality growth window and spread compounding horizon | Full 32-month ledger (`2024-04` to `2026-11`) compounded 14 months (`14/12` yr) vs trailing 24m or 12m | Full 32m ledger, `14/12` years (all 12 variants incl. trailing 24m converge within +/-1.1%) | `kmdn_fy2027_capital_charter.txt` Section 3.2(c) pins both the full 32-month historical billing ledger (`2024-04` through `2026-11`) and `14/12` years compounding; trailing 24m also stays strictly inside band (`same call`) |
| SF7 | Effective net external tariff and outsourcing spread definition | Gross `ASSAY_CHARGE` + monthly `REBATE_CREDIT` minus internal reagent cost vs gross invoice tariff | Rebate-netted external tariff minus internal reagent cost | `kmdn_fy2027_capital_charter.txt` Section 3.2(a)-(b) pins effective net external tariff net of monthly retrospective vendor volume-rebate credit adjustments minus internal reagent cost |
| SF8 | Constant-quality tariff index family | GEKS-Fisher (OLS/End/YoY/last24) vs CCDI-Tornqvist vs GEKS-Walsh vs WTPD vs Geary-Khamis vs RYGEKS (19m window / 25m mean) vs per-SKU YTD log-OLS (spend/specimen) | GEKS-Fisher (32m log-OLS) | `same call`: all 12 constant-quality variants stay within band (JPY 7,985..8,156 on Kyoto-Sakyo, 2.1% span) and select Kyoto-Sakyo |
| SF9 | Stage-1 group-testing link function and stratification | Logit vs Probit vs Cloglog; pointwise vs exact within-stratum 10/20/40 strata vs Hwang DP vs odd/even/regional | Logit + pointwise optimal 2-stage Dorfman | `same call`: all 12 imperfect-assay variants stay within band and select Kyoto-Sakyo |
| SF10 | Maximum Dorfman pool size in FY2027 | `max_k = 12` vs `max_k = 8` vs uncapped | `max_k = 12` | `consortium_equipment_quotes_fy27.json` and `kmdn_fy2027_capital_charter.txt` Section 3.3(b) pin two-stage Dorfman screening with maximum pool size 12 |
| SF11 | Tie-break rule on Priority Yield | Lower turnkey capital quote `K_i`, then alphabetical lab name | Lower `K_i` then alphabetical | `kmdn_fy2027_capital_charter.txt` Section 2.4 pins tie-break; margin is +29.69 points so tie-break never fires |
| SF12 | Unlabelled distractors (`cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv`, `biosafety_cabinet_certifications_fy25_fy26.xml`) | Exclude vs adjust quotes or capacity | Excluded | `kmdn_fy2027_capital_charter.txt` Section 2.2 pins turnkey quotes in `consortium_equipment_quotes_fy27.json` as complete sole capital cost basis |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Single-facility FY2027 capital ceiling | JPY 250.0M | `kmdn_fy2027_capital_charter.txt` Section 2.1 and `prompt.txt` |
| Per-laboratory turnkey capital quotes `K_i` (11 sites) | JPY 216.0M to 241.5M (Kyoto-Sakyo 239.0M) | `consortium_equipment_quotes_fy27.json` (`capex_jpy_m`) |
| Per-laboratory FY2027 annual PCR well budgets `W_{i,2027}` | 13,500 to 162,000 wells (Kyoto-Sakyo 58,000) | `consortium_equipment_quotes_fy27.json` (`annual_reaction_wells_fy27`) |
| Maximum FY2027 two-stage Dorfman pool size `max_k` | 12 specimens | `consortium_equipment_quotes_fy27.json` (`max_dorfman_pool_size`) and `kmdn_fy2027_capital_charter.txt` Section 3.3(b) |
| Confirmed FY2027 prefectural district-by-tier commitments | 54 district-tier volume rows totaling 1,669,784 specimens | `prefectural_fy27_referral_commitments.csv` and `kmdn_fy2027_capital_charter.txt` Section 3.1(b) |
| Baseline tier-share diagnostic window | `2025-12` through `2026-11` (trailing 12 completed months) | `kmdn_fy2027_capital_charter.txt` Section 3.1(c) |
| Rebate-netted spread base, 32-month growth ledger, and compounding horizon | Net of `REBATE_CREDIT` memos; FY2026 YTD `2026-04` to `2026-11`; compounded `14/12` yr at 32m (`2024-04` to `2026-11`) growth rate | `kmdn_fy2027_capital_charter.txt` Section 3.2(a)-(c) |
| As-of date and FY2027 planning window | As-of `2026-12-04`; FY2027 `2027-04-01` through `2028-03-31` | `kmdn_fy2027_capital_charter.txt` Section 1.2 & 1.4 |
| District-by-tier routing shares `Pi_d` | Estimated from data (Osaka-Kita T1 = 0.6563) | Simplex-constrained ecological QP family across 12 variants (measured spread on Kyoto-Sakyo yield 19.0) |
| Constant-quality annualized tariff inflation `r_i` | Estimated from data (Kyoto-Sakyo 6.01%/yr) | Rebate-netted GEKS/CCDI/WTPD/GK/RYGEKS/per-SKU OLS family across 12 variants (measured spread on Kyoto-Sakyo u_27 JPY 171) |
| Individual positivity slopes `beta` and Stage-1 assay `(Se, Sp)` | Estimated from data (`Se = 0.8978`, `Sp = 0.9179`) | Vansteelandt-Xie imperfect-assay group-testing MLE family across 12 variants (measured spread on Sp 0.024) |

Variant battery: 12 variants of every modelled transport across Step 1 (L2/WLS/Huber/L1/Poisson/Ridge-small/Ridge-med/EM/Quarterly/Drop-Q1/Trailing-24m/Odd/Even), Step 2 (GEKS-Fisher OLS/End/YoY/Last24, CCDI-Tornqvist OLS/End, GEKS-Walsh, WTPD OLS, Geary-Khamis, RYGEKS-19 window splice, RYGEKS-25 mean splice, per-SKU YTD spend/specimen log-OLS), and Step 3 (Logit/Probit/Cloglog x Pointwise/10-20-40 exact within-stratum/Hwang DP/Odd/Even/Regional), every variant filing one answer (`Kyoto-Sakyo`) on both Priority Yield and gross avoided spend.

## Tried and rejected

- Architecture 19 (Yarra Predictive Systems MERIDIAN-9 rollout mandate): returned 2026-12-17 at Review 1 (`Duplicate: failed`, Reward 38, `Rebuild the task`) for repeating the Gen-2 policy-PDF + 3 simulated estimator-trick streams + ratified tier-table recipe of `task6`/`task22`/`task23`. Retired permanently.
- Fellegi-Sunter probabilistic record linkage (candidate Step 1): rejected at draw screen because `guard.py slots` showed an in-flight build using `fellegi`/`linkage`.
- Kline-Saggio-Solvsten (KSS) / AKM limited-mobility bias (candidate Step 2): rejected immediately because `guard.py slots` showed approved `ag_task2` already used `twoway_fe_limited_mobility_bias`.
- Pooled PCR Ct-value limit-of-detection truncation (candidate Step 3): rejected because LoD truncation risks touching closed truncation strategies (`OS-08`/`OS-22`).
- Four-lab ranked slate under JPY 980.0M cap (`ranked_list_under_cap` / `allocation_under_budget`): rejected at Stage 2 because `skeleton.py check` flagged `ranked_list_under_cap` and `allocation_under_budget` as saturated house shells across approved builds (`ag_task10`, `task457`, `task22`); pivoted cleanly to `rank_n_name_one` (single flagship host under JPY 250.0M ceiling, 0 `skeleton.py` BLOCKs and 0 `guard.py` BLOCKs).
- Architecture 20 Pass 1 first cut (pre-conservation draft): Stage 4 `determinism-judge` (`SEND_BACK`) and `leak-reader` caught Gate A diagnostic attribution mismatches (11-lab vs Kyoto-Sakyo circularity, WAPE vs MAPE label, low-risk `k=8` filter parity), Gate C Step 2 U-dipped `24%–35%/yr` entering-SKU index window sensitivity (`last24`/`RYGEKS`/`per-SKU OLS`), Rule 8 template closeout boilerplate, and Rule 10 Gen-2/toy tells (3-row `fy2027_tier_contract_schedule.csv`, uncorrelated monthly intakes vs screening/invoices `r = -0.1186`, `patient_age_z`, 4 cloned lab archetypes, `mod 4` sawtooth, no-op ETL, prefecture-scrambled clinics). Rebuilt cleanly from `core.py` up into the Unified Conserved Edition: `r = +0.9404 / +0.9490` cross-table monthly conservation, 54-row `prefectural_fy27_referral_commitments.csv`, genuine multi-hop relays across 5 hubs, non-zero NFKC `district_id` + `UNASSIGNED_LEGACY` merger tier ETL, realistic `4.8%–8.2%/yr` tariff inflation + monthly `REBATE_CREDIT` accounting netting (zero U-dip, all 12 Step 2 variants within 2.1% span), real `patient_age_years` (`18..92`) across 11 distinct clinical profiles, calendar Mondays, geographically authentic clinics, scale-proportional LN2 (`r = 0.985`), and weekday-only FY2025-FY2026 BSC certifications.
- Architecture 20 (KMDN Unified Conserved Edition, 2026-12-18 platform Response 1, 202 resources, `runs/arch20/run1.md`): landed exact Kyoto-Sakyo call (PY 401.99 vs golden 407.50) and all 3 hard steps cleanly (100/100, REDESIGN): Step 1 cracked to 0.00% error via unconstrained no-intercept OLS on `32 x 3` district-tier counts (`R270`), Step 2 cracked cleanly via 24-SKU FE + BIC `K=1..3` Gaussian mixture log-tariff regression (`R271`), Step 3 cracked via joint `(Se, FP)` penalized 7-knot spline GAM pool-likelihood MLE + 200-bin optimal Dorfman (`R272`, aided by Charter Section 3.3(c) "observed physical screening assay behavior"). Architecture 20 spent; re-rooting to Architecture 21 in a brand-new world and decision structure.

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: An allocation plus its sensitivity (`allocation-sensitivity`; single flagship host selection with full 11-site ranking and sensitivity)
Weight: Allocation under constraints (`allocation`)
Data-native sentence: KMDN's FY2027 flagship automated molecular-assay installation sits at Kyoto-Sakyo (Priority Yield 407.50 JPY M avoided per JPY 100M capex, JPY 973.94M avoided spend on JPY 239.0M turnkey capital) once multi-hop courier relays, shared-district oncology routing, rebate-netted constant-quality tariff inflation, and imperfect-assay risk-ordered Dorfman capacity are jointly recovered from the consortium's unified FY2024 to FY2026 operating archives.
People: Kenji Takahashi, Haruka Fujimoto, Daichi Morita, Naoko Watanabe, Shinji Kuroda, Mayumi Hasegawa (verified 0 collisions across all 338 people on file).

## Deep reasoning

Task type: General Statistics & Data Science -- Regression, classification & model diagnostics (`regression-classification-model-diagnostics`)
Domain test: Every deciding step turns on a distinct statistical identification, accounting-measurement, and diagnostic principle: real operational ETL plus constrained ecological regression deconvolution across shared catchment zones with multi-hop relay conservation; rebate-netted multilateral price-index transitivity diagnostics eliminating non-transitive bilateral chain drift across entering and exiting assays; and individual-level imperfect-assay binary classification MLE from variable-size pooled group-testing responses evaluated via optimal two-stage Dorfman throughput.
Swap: Replacing clinical laboratory nouns with retail stores or power feeders breaks the multi-hop specimen transfer conservation, clinical referral tier routing across 54 prefectural commitments, molecular assay SKU multiplex turnover with vendor rebate credits, and variable-size two-stage Dorfman PCR screening physics that jointly identify `(Pi_d, r_i, beta, Se, Sp)`.
Where the weight sits: Evenly across three independent all-hard steps (25 / 25 / 25) plus the flagship host selection (15) and instruction following (10).
Layer 1: Authentic Japanese fiscal-year rollover codes, full-width Roman prefix drift inside `district_id` and `prefecture_code` (2,541 rows), restated monthly `pull_date` snapshots, 18 FY2025 clinic consolidations with `UNASSIGNED_LEGACY` tiers across all 3 tiers and full FY2025, and 7,502 monthly vendor `REBATE_CREDIT` settlement memos; real non-zero ETL resolved identically by every thorough run.
Not one thing: Three independent hard steps on disjoint axes (`who`, `unit`, `what`), disjoint step kinds (`reconciliation_or_entity_linkage`, `definition_or_measurement_judgment`, `model_or_estimator_choice`, max 1 model-choice step), and distinct operational slices of one unified conserved system; fixing any one stump alone on the reflex route earns at most 35/100 and misses the host selection.
One-fact test: Coded `one_fact_shortcut` checks in `core.py` prove that even once a step's mechanism is named, the obvious single-step fix (district-proportional allocation after netting transfers on Step 1, transitive GEKS omitting monthly `REBATE_CREDIT` memos on Step 2, or perfect-assay `Se=Sp=1` group-testing MLE on Step 3) keeps 0% of its step's graded figures.
Not semantics: Every business definition (54 prefectural commitments, trailing 12m diagnostic window, monthly rebate netting, 32-month billing growth window, 14-month compounding, `max_k = 12`, capex quotes, tie-break) is pinned literally in `kmdn_fy2027_capital_charter.txt`, `prefectural_fy27_referral_commitments.csv`, and `consortium_equipment_quotes_fy27.json`; with every rule read literally, hurried analytical methods still score 10/100.
Not rule application: No lookup, join, or stated formula yields any of the three step results; all three require constrained deconvolution, rebate-netted constant-quality index construction, or nonlinear imperfect-assay likelihood maximization.
Estimand: Forward FY2027 (2027-04-01 through 2028-03-31) Priority Yield per site and flagship host selection (`Kyoto-Sakyo`).
No decoy: Zero decoy memos, zero candidate-ranking files, zero planted rows; the two unlabelled distractors (`cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv`, `biosafety_cabinet_certifications_fy25_fy26.xml`) are authentic facility-scaled biobank compliance logs never touching any calculation.
No replay: Forward FY2027 projection under 54 prefectural referral commitments, rebate-netted compounded tariff spreads, and optimal risk-ordered two-stage Dorfman screening never replays historical throughput raw.
Pinned: Every WHAT constant is pinned once at authority in `kmdn_fy2027_capital_charter.txt`, `prefectural_fy27_referral_commitments.csv`, and `consortium_equipment_quotes_fy27.json`; zero model-selection contest rules are filed.
Run forecast: Careless or standard frontier workflows score 10/100 to 18/100 (`reflex 10`, `rigorous 10`, `cutoff 10`, `generous 10`, `hedge 18`); even cracking one hard step unprompted leaves 35/100 (< 40 target, < 50 gate) and misses Kyoto-Sakyo.
Strategy label: own
Lesson: `longitudinal_ecological_routing_reconciliation` (Step 1), `multilateral_geks_chain_drift_transitivity` (Step 2), and `imperfect_assay_group_testing_dorfman_capacity` (Step 3) -- all three virgin lessons with zero prior occurrences in the repository or client library.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Shared-district tier specialization across labs (`Pi_d`) plus real NFKC/merger/relay linkage | Real operational clinic-referral specialization across all 18 districts | No (all 11 labs across 18 districts) | District-month intake conservation volume-weighted WAPE (3.99% vs 0.90%) after transfer netting | Real ETL + simplex-constrained longitudinal ecological deconvolution per district across 32 months | Keep |
| Monthly vendor `REBATE_CREDIT` settlements plus irregular fiscal-quarter promotional pricing cycles across entering/discontinued SKUs | Real commercial reference-lab contract accounting and pricing across all 11 labs and 24 SKUs | No (all 11 labs, progressive rebates 2% to 17%, varying promo intensity) | Charter Section 3.2(a) net-of-rebate basis + 24-month continuous-SKU circularity test (44.88% to 51.12% Kyoto-Sakyo drift vs 0.22% transitive) | Monthly rebate credit netting + full 32-month transitive constant-quality GEKS/CCDI/WTPD/GK/per-SKU index | Keep |
| Imperfect Stage-1 rapid-extraction PCR assay sensitivity and specificity (`Se=0.894, Sp=0.916`) across variable pool sizes | Real physical diagnostic assay chemistry identical across all 33,309 screening pools | No (all 11 labs share identical physical chemistry) | Low-risk `k=8` Stage-1 positivity closure (`n = 1,005`: 0.1761 observed vs 0.1488 imperfect MLE, vs 0.2195 perfect-assay and 0.3160 cloglog GLM) | Joint individual-level Vansteelandt-Xie imperfect-assay group-testing MLE on real age/triage covariates + risk-ordered 2-stage Dorfman optimization | Keep |

## Data provenance

Source: generated (real-world-mirroring unified operational simulation `core.build_kansai_universe(SEED_MASTER = 20270419)` calibrated to Japanese hospital clinical reference-laboratory and molecular screening benchmarks; zero disjoint per-step simulators, zero `N(0,1)` round grids, zero 3-row tier multiplier tables).
Behaves like the real thing: Single coupled 11-laboratory, 18-district, 334-surviving-clinic, 24-SKU operational history over 32 real Japanese calendar months (`2024-04` through `2026-11`), conserving exact integer specimen flows across clinics, lab intakes, and 5-hub multi-hop courier relays, coupling monthly screening volumes (`r = +0.9404`) and monthly external overflow billing volumes (`r = +0.9490`) directly to lab specimen flows, preserving 11 distinct continuous clinical age/acuity distributions (`patient_age_years` 18 to 92) coupled to Step 1 tier shares, and scaling facility LN2 cryobank deliveries (`r = +0.997`) and weekday-only FY2025-FY2026 BSC certifications organically.
Genuine patterns: (1) Japanese fiscal-year seasonality (winter respiratory/outpatient peaks, March fiscal close, Golden Week operating-day dips) and staggered prefectural oncology ward expansions materialized as 54 concrete FY2027 district-tier commitments; (2) realistic 4.8% to 8.2%/yr Japan healthcare tariff growth with irregular 3-to-5-month vendor promotional campaigns, monthly retrospective rebate credit memos (`2%` to `17%`), six targeted NGS/multiplex launches, and four legacy single-plex discontinuations; (3) heterogeneous site clinical case-mix (bimodal blood-donor/outpatient screening at Sakai-Minami vs higher-acuity oncology screening at Kyoto-Sakyo, Osaka-Kita, and Kobe-Chuo) under uniform physical assay chemistry.
Problems by process: Restated monthly intake and courier snapshots (`pull_date`), full-width Roman prefecture prefixes inside `prefecture_code` and `district_id` (2,541 rows), 18 FY2025 municipal clinic consolidations leaving 289 `UNASSIGNED_LEGACY` tier rows across all 3 tiers requiring crosswalk recovery, monthly retrospective vendor rebate credit memos requiring accounting netting, and Stage-1-only anonymized pooling extracts.
Breadth: 13 usable files across 3 categories and 8 formats (`csv`, `tsv`, `jsonl`, `json`, `parquet`, `xml`, `html`, `txt`), including two large messy CSVs (40,592 rows and 14,422 rows) and two unlabelled facility-scaled biobank compliance distractors.

## Template check

Chain signature: `assembly-reconciliation -> decomposition-attribution -> missingness-measurement -> modeling -> forecasting -> synthesis`
Question form: `where`
Nearest build: `ag_task14` (v11 lineage, driver similarity `0.03`) and `handbook:3` (skeleton severity `none`); zero `skeleton.py` BLOCKs, zero `guard.py` BLOCKs, 0/6 Gen-2 tells, `csv+pptx` deliverables (0 builds in repo).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All 11 KMDN member laboratories in `consortium_equipment_quotes_fy27.json`, all 18 districts, all 24 SKUs, all 33,309 Stage-1 pools; C1 verified |
| 2 Unit of account | Laboratory site (`lab_name`) for capital allocation; specimen for demand/capacity/spread; whole JPY yen on invoice lines; JPY millions for capex and avoided spend; C4 |
| 3 Attribution window | Full 32 completed calendar months `2024-04` through `2026-11` for ecological routing and constant-quality tariff growth; `2025-12` through `2026-11` trailing 12m for diagnostic tier share; `2026-04` through `2026-11` YTD for spread base; C1 |
| 4 As-of dating | `2026-12-04` pinned in `kmdn_fy2027_capital_charter.txt` Section 1.4; zero records dated after `2026-12-04`; C1 |
| 5 Version basis | Latest `pull_date` snapshot per intake/transfer key pinned in charter Section 4.1; C1 |
| 6 Denominator | Priority Yield denominator is turnkey capital quote `K_i` in JPY 100M units; C4 (also C1-convergent with gross avoided JPY M) |
| 7 Weighting | Expenditure-share weighted multilateral indices (or FY2026 YTD weighted per-SKU log-OLS) on Step 2 and specimen-weighted optimal Dorfman expected wells on Step 3; C4 |
| 8 Window length | Full 32-month history (`2024-04` through `2026-11`) pinned in charter Sections 3.1(b) & 3.2(c); odd/even/drop-Q1/trailing-24m sensitivity holds Kyoto-Sakyo across all 12 variants; C1 |
| 9 Boundary inclusivity | Inclusive closed calendar month intervals (`2024-04` through `2026-11`, `2025-12` through `2026-11`, `2026-04` through `2026-11`); `K_i <= JPY 250.0M` satisfied strictly by all 11 labs (`max K_i = 241.5M`); C1 |
| 10 Rounding path | Unrounded double-precision through Priority Yield and ranking; display rounding only on final CSV/PPTX outputs; C4 |
| 11 Tie-break | Lower turnkey capital quote `K_i`, then alphabetical `lab_name` pinned in charter Section 2.4; margin +29.69 points so tie-break inactive |
| 12 Maturity and censoring | All 32 historical months completed prior to `2026-12-04` as-of; no right-censored months; C1 |
| 13 Order of operations | Align NFKC + latest `pull_date` + recover clinic mergers + net multi-hop courier relays before ecological routing (Step 1); net monthly `REBATE_CREDIT` memos before multilateral index and YTD spread compounding (Step 2); fit imperfect-assay MLE before Dorfman optimization (Step 3); assemble `max(0, D_27 - C_27) * u_27 / K_i`; pinned in charter Section 3 |
| 14 Row order | Every estimator invariant to file row permutation; C1 asserted in `checks.py` |
| 15 Duplicate resolution | Latest `pull_date` snapshot supersedes earlier monthly extract snapshots; pinned in charter Section 4.1 |
| 16 Identity normalisation | Normalize full-width Japanese Roman prefecture prefixes inside `prefecture_code` and `district_id` via NFKC; recover `UNASSIGNED_LEGACY` clinical tiers on 18 FY2025 merged clinics via `prefectural_clinic_mergers_fy25.tsv`; pinned in charter Sections 4.2 & 4.3 |
| 17 Netting against gross | Overflow floored at zero (`max(0, D_{i,2027} - C_{i,2027})`); effective net external tariff equals `(gross assay charges + monthly rebate credit memos) / billed specimens`, and net outsourcing spread equals effective net external tariff minus internal reagent cost; pinned in charter Sections 2.3 & 3.2(a) |
| 18 Dimensional units | Specimens/year (`D_27`, `C_27`), JPY/specimen (`u_27`), JPY millions (`K_i`, avoided spend), JPY M per JPY 100M capex (Priority Yield), patient age in years (`18..92`); C4 |
| 19 Code and status semantics | Clinical tier codes and `Active`/`Discontinued` assay catalog statuses mapped directly by shipped files (`prefectural_fy27_referral_commitments.csv`, `kmdn_assay_catalog_fy24_fy26.csv`); never a stump |
| 20 Integerisation | Single whole facility selected (`TOP_K = 1`, full turnkey quote committed); C1 by construction |
| 21 Clause scope | Capital charter governs all 11 member laboratories uniformly for FY2027; C1 |
| 22 Forward window contents | 54 prefectural FY2027 contracted referral commitments shipped in `prefectural_fy27_referral_commitments.csv`; FY2027 well budgets and capex quotes shipped in `consortium_equipment_quotes_fy27.json`; full 32-month growth window and 14-month tariff compounding pinned in charter Section 3.2(c) |

## Literal reader

Executing `prompt.txt` together with `kmdn_fy2027_capital_charter.txt`, `prefectural_fy27_referral_commitments.csv`, and `consortium_equipment_quotes_fy27.json` word for word fixes the 11-lab population, FY2027 window, multi-hop transfer-netted catchment allocation of the 54 prefectural commitments, monthly rebate-netted 32-month constant-quality tariff compounding over 14/12 years, two-stage Dorfman `max_k = 12` capacity basis, JPY 250.0M cap, and Priority Yield ranking, landing unambiguously on `Kyoto-Sakyo` (407.50) across all 12 defensible estimator variants.

## Prompt contract

May not drop: the statistical-forecast siting question (`Where do statistical forecasts place the FY2027 flagship molecular-assay installation for the Kansai Molecular Diagnostics and Biobank Consortium...`), the FY2027 planning horizon, the JPY 250.0 million capital ceiling, estimating each site's FY2027 projections and model diagnostics from past operations, and the two requested deliverables by type (a CSV carrying the full charter ranking, and a short slide deck opening on the selected host with empirical model-fit checks and sensitivity ranges for estimation uncertainty across the ranking). May not add: any method name or hint, any rounding instruction, any warning, any file name or archive inventory, any role/persona, any candidate count (`11`), or any ampersand/em-dash/non-ASCII character.

## Frontier check

Precedents: R2 cites `N01`, `L01` (dismissed own evidence / method shortcut on cross-grain conservation); R3 cites `N02`, `L02` (self-confirming check / dismissed own evidence on rebate netting and bilateral superlative chaining); R4 cites `N03`, `L03` (narrow look / method shortcut on pooled imperfect-assay screening).
Shallow path checks: Hurried proportional allocation preserves district sums exactly yet leaves 3.99% vs 0.90% district-month intake volume-weighted WAPE; omitting rebate credits and chaining monthly Fisher/Tornqvist fails Charter Section 3.2(a) and exhibits 44.88% to 51.12% Kyoto-Sakyo 24-month continuous-SKU circularity drift; homogeneous Dorfman and pool-average cloglog GLM match marginal pool positivity yet overpredict low-risk `k=8` pool positivity (`n = 1,005`: 0.3160 vs 0.1761 observed).
Assumption made false: Ecological homogeneity across shared municipal districts (refuted by `lab_specimen_intakes_fy24_fy26.csv` vs `prefectural_clinic_referrals_fy24_fy26.tsv`), gross-invoice bilateral index transitivity under irregular promotional rebates (refuted by `external_reference_invoices_fy24_fy26.jsonl` and Charter Section 3.2(a)), and perfect Stage-1 pool specificity / linear pool-mean risk (refuted by `analyzer_screening_batches_fy24_fy26.parquet`).
Forcing: All 12 coupled golden variants select Kyoto-Sakyo (minimum margin over #2 is +23.56 points on Priority Yield and +JPY 60.10M on gross avoided spend); every single shortcut, paired shortcut, over-correction, and run route (`reflex`, `rigorous`, `cutoff`, `generous`, `hedge`) lands on a wrong host (`Sakai-Minami`, `Kobe-Chuo`, `Toyonaka`, `Osaka-Kita`, or `Nara-Kashihara`).
Noun swap: Nearest build on file (`handbook:3`, `ag_task14` v11 lineage, driver similarity 0.03) shares zero lessons, zero mechanisms, zero resolving moves, and zero decision structure; swapping nouns breaks all three statistical identification steps.
Run routes: `generous` (`Nara-Kashihara`, 10/100), `calibrated` (`none`: no validation file observes true tier routing, underlying inflation, or Stage-2 individual positive IDs), `hedge` (`Sakai-Minami`, 18/100), `cutoff` (`Sakai-Minami`, 10/100).
Validation handles: None; no shipped table observes any stump's true parameter or the forward FY2027 target.
Forward window: FY2027 (`2027-04-01` through `2028-03-31`) strictly after `2026-12-04` as-of; history-mean/direct route selects `Sakai-Minami` (790.4) instead of `Kyoto-Sakyo` (352.5).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Fellegi-Sunter record linkage | Independent field match probabilities | Cross-source linkage audit | Slot collision with in-flight build | No |
| KSS / AKM limited-mobility bias | Plug-in two-way FE variance unbiased | Leave-out quadratic form | Approved `ag_task2` collision | No |
| Pooled PCR Ct LoD truncation | Observed Ct distribution unclipped | Dilution curve | Closed truncation family (`OS-08`/`OS-22`) | No |
| Longitudinal ecological catchment-to-tier routing + real ETL (`S1`) | Shared districts split tiers proportionally across labs (`N01`, `L01`) | District-month clinic referral totals vs transfer-netted lab intakes | None (worth 4.5x spread, 0% one-fact shortcut) | Yes |
| Rebate-netted multilateral GEKS/CCDI chain drift transitivity (`S2`) | Gross invoices and chained monthly superlative Fisher/Tornqvist are unbiased (`N02`, `L02`) | Monthly `REBATE_CREDIT` settlement lines + 24-month matched continuous-SKU circularity test | None (worth 3.6x spread, 0% one-fact shortcut) | Yes |
| Imperfect-assay group-testing MLE + risk-ordered Dorfman (`S3`) | Homogeneous pooling or pool-average cloglog GLM with `Se=Sp=1` (`N03`, `L03`) | Low-risk `k=8` Stage-1 pool positivity closure (`n = 1,005`) | None (worth 3.4x spread, 0% one-fact shortcut) | Yes |

## Stump factorial

Reflex route: Normalizes full-width `district_id` prefixes, cleans intake/transfer `pull_date` snapshots, recovers `UNASSIGNED_LEGACY` FY2025 clinic mergers, nets multi-hop inter-lab courier transfers, and reads every charter deadline literally, then takes proportional district-tier allocation (`S1`), omits monthly rebate netting while chaining monthly Fisher inflation (`S2`), and uses homogeneous Dorfman capacity (`S3`), selecting `Sakai-Minami` (674.8 vs `Kyoto-Sakyo` 308.0) and earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| Snapshot deduplication, NFKC district alignment, merger tier recovery, and multi-hop relay netting | reflex | Applied cleanly by every careful run | R44 | Same call (reflex) | Same call (reflex) | Yes |
| S1: Shared-district clinical-tier ecological routing deconvolution | stump | District-proportional tier split | N01, L01 | Toyonaka (382.2 vs Kyoto-Sakyo 322.7) | Sakai-Minami (still misses; 35/100) | No (4 dependent steps; 0% shortcut) |
| S2: Monthly vendor rebate credit netting + transitive constant-quality tariff index | stump | Unnetted monthly bilateral chained Fisher | N02, L02 | Kobe-Chuo (495.1 vs Kyoto-Sakyo 339.0) | Sakai-Minami (still misses; 35/100) | No (4 dependent steps; 0% shortcut) |
| S3: Imperfect-assay individual group-testing MLE and risk-ordered Dorfman capacity | stump | Homogeneous Dorfman / pool-average cloglog GLM | N03, L03 | Osaka-Kita (484.1 vs Kyoto-Sakyo 455.1) | Sakai-Minami (still misses; 35/100) | No (4 dependent steps; 0% shortcut) |

## Open members

Direct route: Raw YoY intake extrapolation without transfer netting, unnetted raw unit-value shift, and historical FIFO throughput yields `Sakai-Minami` (790.4) and `Kobe-Chuo` (672.4) ahead of `Kyoto-Sakyo` (352.5).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Kyoto-Sakyo | +29.7 above #2 Kobe-Chuo (407.5 vs 377.8) | 19.0 | 308.0 (wrong: out) | 352.5 (wrong: out) | S1, S2 |
| Sakai-Minami | -115.2 below #1 Kyoto-Sakyo (292.3 vs 407.5) | 44.0 | 674.8 (wrong: #1) | 790.4 (wrong: #1) | S3 |
