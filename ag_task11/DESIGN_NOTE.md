# DESIGN_NOTE -- ag_task11 (v3): Solterra Iberica Spain 2027 Brand Campaign Rollout Authorization

## Intake

- **Assigned slot:** `ag_task11` (re-drawn from retired v2 Alpenmilch Austria build under the 2026-12-07 v6 independent-steps doctrine on three zero-build, non-reflex marketing causal-inference lessons).
- **Domain / Subdomain / Objective:** `marketing-consumer-research` / `brand-campaign-ad-effectiveness-measurement` / `experiment-causal`.
- **World:** **Solterra Iberica de Bebidas S.A.**, Spain (`EUR` thousands; as-of cutoff `2026-12-31`, operating evaluation window `2027`). Personas drawn via `guard.py names --geo Spain --seed 1111`: `Isaac Figueroa`, `Omar Cifuentes`, `Prudencio Salvador`, `Celso Varela`, `Glauco Bueno`, `Soledad Neira`, `Genoveva Campillo`, `Valentin Coloma`.
- **Decision:** Should Solterra Iberica authorize (`AUTHORIZE_ROLLOUT`, inclusive `>= 180 EUR k` Projected 2027 Net Incremental Campaign Contribution) or hold (`HOLD_CAMPAIGN`, `< 180 EUR k`) the 2027 regional brand campaign rollout for each of the six `ACTIVE_2027` Spanish commercial regions (`MADR-CEN`, `BARC-CAT`, `VALE-LEV`, `SEVI-AND`, `BILB-EUS`, `VIGO-GAL`; excluding superseded `DRAFT_2026` rows) on the Combined 2027 Net Campaign Contribution (`Total = C1_CTV_Brand + C2_Price_Campaign + C3_Digital_Conversion`)?
- **Deliverables:** Linked Excel workbook (`solterra_2027_campaign_eval_model.xlsx`) and short executive slide deck (`solterra_2027_brand_board_deck.pptx`).

## Draw

- **Answer shape / Decision form:** Shape `05` (`flagged-set` / `go_hold_or_stop`); `gate_g: signal_vs_noise_or_hold`; `role_family: product_manager`; `stump_strategy: decomposition_attribution`; `weight: synthesis`; `shell: whether | the | pptx+xlsx`.
- **Three zero-build non-reflex open lessons on three distinct axes (zero R-precedent overlaps):**
  1. **Step 1 (`when` -> `staggered_onset_effect_builds`):** Regional Connected-TV brand campaigns launched in staggered store-cluster waves (Wave 1 Apr 2024, Wave 2 Apr 2025, Wave 3 Jan 2026, plus Never-Treated controls) whose monthly brand-equity margin builds steeply over event time (`tau = 0..24+` months). Static two-way fixed-effects (`TWFE`) DiD uses still-ramping early waves as controls for later waves, producing negative Goodman-Bacon weights that collapse the estimated lift and drop mature-cohort `BARC-CAT` (`-44.3 EUR k` vs `116.6 EUR k`) far below `180 EUR k`. Event-time / Callaway-Sant'Anna / Sun-Abraham estimation against never- and not-yet-treated clusters recovers the true maturity path, while over-applying mature lift to brand-new `VIGO-GAL` clusters (`tau = 0`) over-authorizes `VIGO-GAL`.
  2. **Step 2 (`against` -> `joint_change_across_substitutes`, precedent L118):** Historical 2024-2026 weekly promotions discounted one coffee line at a time (`CAPSULE_ESPRESSO`, `WHOLE_BEAN_ROAST`, `COLD_BREW_RTD`), displaying large own-price elasticities (`-2.35`) driven heavily by cross-line switching (`+0.80`). When `VALE-LEV` discounts all three substitute lines by 25% simultaneously in 2027, cross-price cannibalization offsets two-thirds of the own-price volume surge (`94.3 EUR k` true vs `143.1 EUR k` own-price), so own-price regressions wrongly authorize `VALE-LEV` (`209.1 EUR k >= 180`). Assuming zero net expansion (`over`) wipes out targeted `BILB-EUS` and wrongly holds it.
  3. **Step 3 (`who` -> `label_observed_by_outcome`, precedents L53, L82):** Post-campaign household brand-adoption labels are recorded only when shoppers volunteer receipt scans, where volunteering depends BOTH on true adoption (`Y = 1` scans far more than `Y = 0` in Control) AND on the Treatment arm's QR scan prompt (boosting `Y = 0` scans in Treatment). Labelled-only Treatment-minus-Control comparisons and labelled logistic regressions (`Y ~ arm + x1 + x2`) yield severely attenuated or negative lifts and clear `SEVI-AND` (`57.2 EUR k` total vs `242.5 EUR k`). Re-estimating arm-specific true adoption priors on the full household panel via universal behavioral scores (`x1`, `x2`) using GMM-EM, Saerens prior adjustment, moment matching, or BBSE recovers `SEVI-AND` (`96.2 EUR k`), while taking raw labelled Treatment adoption over-authorizes `VIGO-GAL`.

## Deep reasoning

- **Task type:** `brand-campaign-ad-effectiveness-measurement` (`experiment-causal`)
- **Domain test:** Every decisive calculation is quantitative brand-campaign econometrics in `EUR` thousands: staggered CTV adstock maturity curves across retail store-clusters, 3x3 own- and cross-price substitute demand elasticity matrices across coffee lines, and volunteered receipt-scan outcome-selection prior-shift re-estimation.
- **Swap:** Replacing staggered CTV media waves, substitute coffee-line cross-price matrices, and volunteered receipt-scan conversion panels with hydrology or finance breaks every commercial identification structure.
- **Where the weight sits:** `synthesis` (three independent causal mechanisms in disjoint commercial archives combined into a unified 2027 rollout authorization decision and executive board recommendation).
- **Layer 1:** Pre-2025 legacy Spanish commercial region codes (`ES-R1..ES-R6`), mixed ISO (`YYYY-MM-DD`) and European slash (`DD/MM/YYYY`) dates, exact duplicate warehouse export replays, and superseded `DRAFT_2026` rows in 2027 campaign planning workbooks.
- **Not one thing:** Three completely disjoint commercial archives (`ctv_regional_panel_2024_2026.csv`; `weekly_sku_price_volume_2024_2026.csv`; `shopper_campaign_panel_2025_2026.csv`) carry three orthogonal causal identification problems opening three different Spanish regions (`BARC-CAT`, `VALE-LEV`, `SEVI-AND`).
- **One-fact test:** Using a coarse binary `tau < 6` vs `>= 6` CTV step (`S1`), taking a 30% haircut off own-price elasticity without cross-price estimation (`S2`), or fitting arm-specific labelled logistic scorers without prior-shift re-estimation (`S3`) each fails its step band and statutory call.
- **Not semantics:** All authorization thresholds (`180 EUR k` inclusive), currency units (`EUR` thousands), and `ACTIVE_2027` scope rules are filed explicitly in `SOLT_Brand_Campaign_Standard_2027.pdf`; standard econometric shortcuts still fail after reading every rule literally.
- **Not rule application:** Comparing `C1 + C2 + C3 >= 180` is trivial once estimated; the entire challenge is recovering unbiased causal parameters under dynamic staggered adoption, multi-substitute cross-price interference, and outcome-and-arm-dependent label volunteering.
- **Estimand:** Each active Spanish region's Projected 2027 Net Incremental Campaign Contribution (`Total = C1 + C2 + C3` in `EUR k`) and rollout call (`AUTHORIZE_ROLLOUT >= 180 EUR k`).
- **No decoy:** Zero misleading memos, zero official-looking wrong elasticity sheets, and zero ranking tables; `annual_commercial_activity_2024_2026.xlsx` reports purely factual regional store counts and distributor deliveries.
- **No replay:** Every causal parameter is estimated blindly from noisy historical 2024-2026 commercial records with zero shipped 2027 campaign outcomes (`observes_target: False`).
- **Pinned:** Every accounting definition and `180 EUR k` inclusive line is filed in `SOLT_Brand_Campaign_Standard_2027.pdf`; all 42 blind estimators across 2,744 Cartesian combinations file identical rollout calls (`0/2,744` flips, `min_margin = 19.72 EUR k`, `cart_min_margin = 14.02 EUR k`).
- **Run forecast:** Standard rigorous marketing analytics workflow (static TWFE DiD + own-price log-log elasticity + labelled covariate-adjusted logistic regression) earns `10/100` on v6 (misses all 3 open regions and all 3 hard steps); any single hard step missed earns `60/100`, any two missed earn `35/100`.
- **Strategy label:** `UNTESTED`
- **Lesson:** `staggered_onset_effect_builds` (`S1`), `joint_change_across_substitutes` (`S2`), `label_observed_by_outcome` (`S3`).
- **Depth level:** `5` (three strictly independent all-hard steps on distinct axes `when`, `against`, `who`, two-sided under/over traps on every step, and `12/12` `ae23e84` PASS).

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 CTV panel, weekly SKU price-volume log, and household digital conversion panel | assembly-reconciliation | Step-by-Step | Deduplicated primary IDs, ISO/EU dates, `ES-R1..R6` mapped, `ACTIVE_2027` only | Exact counts | unfinished chain: retains duplicate export replays or `DRAFT_2026` rows | - | `commercial_region_roster_2027.xlsx` and `region_code_crosswalk.csv` |
| R2 | Staggered Connected-TV brand-equity incremental margin `C1` (EUR k) across all six regions | causal-reasoning | Step 1 (Ask 1) | 12-month event-time CTV lift across planned 2027 cluster cohorts net of annual media fees | `BARC-CAT` 103.5-122.5; `VIGO-GAL` 15.29-29.77 | method shortcut: static TWFE (`BARC-CAT` -44.3) or pooled DiD ignoring maturity curve | - | `ctv_regional_panel_2024_2026.csv`, `ctv_rollout_plan_2027.xlsx` |
| R3 | Coordinated multi-line price-campaign 12-week gross margin `C2` (EUR k) across all six regions | modeling | Step 2 (Ask 2) | Full 3x3 own- and cross-price demand matrix evaluated at approved 2027 regional SKU prices | `VALE-LEV` 88.06-98.50; `BILB-EUS` 125.32-135.50 | method shortcut: own-price log-log regression (`VALE-LEV` 143.1) ignoring cross-line substitution | - | `weekly_sku_price_volume_2024_2026.csv`, `sku_campaign_pricing_plan_2027.xlsx` |
| R4 | Unlabelled-adjusted digital-conversion incremental margin `C3` (EUR k) across all six regions | causal-reasoning | Step 3 (Ask 3) | Arm-specific prior-shift adoption lift estimated across all households via universal behavioral scores | `SEVI-AND` 89.00-105.9; `VIGO-GAL` 6.35-18.46 | method shortcut: labelled-only lift or labelled covariate-adjusted logistic regression (`SEVI-AND` -12.0) | - | `shopper_campaign_panel_2025_2026.csv`, `digital_audience_plan_2027.xlsx` |
| R5 | Native-unit 2026 out-of-time falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | 2026 CTV wave-month lift RMSE (F1), 2026 joint all-3-SKU price-test RMSE (F2), 2026 all-household behavioral signal RMSE (F3) | Golden 1.00x vs >=3.70x rivals | self-confirming check: evaluates pooled aggregate fit without testing 2026 wave maturity, joint price tests, or unlabelled covariate balance | R2, R3, R4 | Held-out 2026 CTV waves, 2026 joint SKU price tests, 2026 full-panel signal distributions |
| R6 | 2027 Regional Brand Campaign Rollout Authorizations (`MADR-CEN`, `BARC-CAT`, `SEVI-AND`, `BILB-EUS` Authorize; `VALE-LEV`, `VIGO-GAL` Hold) | synthesis | Recommendation | `Total = C1 + C2 + C3 >= 180 EUR k` (inclusive) | Exact authorization slate across 2,744 variants | method shortcut: combines static TWFE, own-price elasticity, and labelled logit failing BARC-CAT, VALE-LEV, and SEVI-AND | R2, R3, R4, R5 | `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`S1_BARC_c1`, `S1_VIGO_c1`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`S2_VALE_c2`, `S2_BILB_c2`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`S3_SEVI_c3`, `S3_VIGO_c3`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Hidden factor record

No hidden factor: every causal identification ingredient (staggered wave start months and never-treated clusters, historical single-line and 2026 joint-line SKU prices, universal store-panel behavioral covariates across both labelled and unlabelled shoppers) sits openly in the primary commercial archives, and the 180 EUR k statutory line is filed explicitly in the standard.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed commercial archives | Missed | Right | Right | R01, R06 |
| R2 Staggered CTV brand-equity margin C1 | Missed | Missed | Right | L21, L23, L39 |
| R3 Multi-substitute cross-price margin C2 | Missed | Missed | Right | L118, L14, L11 |
| R4 Unlabelled prior-shift digital margin C3 | Missed | Missed | Right | L53, L82, L56 |
| R5 Historical 2026 falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 Regional campaign rollout calls | Missed | Missed | Right | L118 |

Largest single hint: Naming dynamic event-time CTV estimation, cross-price substitute demand estimation, or unlabelled prior-shift re-estimation rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the regional authorization slate missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task11` against `ag_task11/generator/effort.json` (generated by `ag_task11/generator/results.py`).

## Stump core

Unobserved part: (1) Dynamic event-time Connected-TV brand-equity ramp across staggered cluster waves masked by negative Goodman-Bacon weights in static TWFE (`staggered_onset_effect_builds`); (2) Positive cross-price substitution elasticities across Solterra's three coffee lines masked when pricing a simultaneous all-3-line discount from single-SKU own-price regressions (`joint_change_across_substitutes`); (3) True unlabelled household brand-adoption rates per arm masked by outcome- and QR-prompt-dependent receipt-scan volunteering (`label_observed_by_outcome`).
Instruments: (1) 6,480 store-cluster-month CTV panel records across 180 clusters (Waves 1-3 plus Never-Treated controls) and 36 months paired with 2027 regional cohort rollout schedules; (2) 8,424 region-tier-week-SKU price-volume rows spanning 2024-2026 single-line promotions and held-out 2026 16-week joint-discount tests paired with 2027 regional SKU pricing plans; (3) 30,000 household campaign records carrying universal behavioral covariates (`basket_affinity_z`, `category_velocity_z`) and volunteered receipt-scan conversion flags paired with 2027 regional audience scale factors.
Referee: Native-unit 2026 out-of-time falsification F1 (2026 CTV wave-month RMSE `0.184` vs `0.902` static TWFE / `0.543` pooled / `0.362` binary step / `0.505` mature-applied), F2 (2026 joint all-3-SKU price-test log-volume RMSE `4.46` vs `43.14` own-price / `23.28` haircut / `17.48` zero-expansion), and F3 (2026 all-household behavioral signal mean RMSE `3.13` vs `19.42` labelled logit / `55.88` raw labelled / `15.49` arm-labelled scorer / `19.74` raw-treatment over); composite error ratio `1.00x` golden versus `6.65x` rigorous, `7.98x` direct, `3.70x` ofs, and `4.08x` over (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then runs static TWFE DiD (S1), own-price log-log elasticity regressions (S2), and labelled covariate-adjusted logistic regression (S3) -> wrongly holds `BARC-CAT`, `SEVI-AND`, `MADR-CEN`, `BILB-EUS` and mis-prices `VALE-LEV`, earning `10/100` v6.
Said out loud: (S1) Connected-TV brand equity builds across event-time months since each cluster's staggered launch, so static TWFE uses still-ramping early waves as controls and collapses mature `BARC-CAT` lift unless estimated dynamically against never/not-yet-treated clusters; (S2) Historical single-line coffee promos absorb cross-line cannibalization into own-price slopes, so simultaneous 3-line discounts in `VALE-LEV` require the full 3x3 cross-price matrix; (S3) Receipt-scan conversion labels are volunteered at rates depending on both true adoption and the treatment arm's QR scan prompt, so true arm adoption rates must be recovered from universal covariates across all households via prior-shift estimation.
Worth: Dropping S1 moves `BARC-CAT` by `-161.0 EUR k` (`16.2x` family spread `9.9`); dropping S2 moves `VALE-LEV` by `+48.8 EUR k` (`9.4x` spread `5.18`); dropping S3 moves `SEVI-AND` by `-108.0 EUR k` (`15.7x` spread `6.88`); every single drop flips its region's rollout call.
Regimes: Two-sided on all three steps: under-correction flips `BARC-CAT` (S1), `VALE-LEV` (S2), and `SEVI-AND` (S3); over-correction (applying mature CTV lift to new `VIGO-GAL` launches on S1, assuming zero price-cut volume expansion on `BILB-EUS` on S2, using raw labelled treatment adoption on `VIGO-GAL` on S3) flips `VIGO-GAL` (S1, S3) and `BILB-EUS` (S2).
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task11/generator/core.py` (Seed `11031`): `0/2,744` Cartesian flips across 42 blind variants, `min_margin = 19.72 EUR k`, `cart_min_margin = 14.02 EUR k`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Solterra Iberica de Bebidas S.A., Spain (`EUR` thousands, as-of `2026-12-31`, evaluation window `2027`, personas `Isaac Figueroa`, `Omar Cifuentes`, `Prudencio Salvador`, `Celso Varela`, `Glauco Bueno`, `Soledad Neira`, `Genoveva Campillo`, `Valentin Coloma`).
Frozen: Seed `11031` DGP parameters, six `ACTIVE_2027` Spanish commercial regions (`MADR-CEN`, `BARC-CAT`, `SEVI-AND`, `BILB-EUS` `AUTHORIZE_ROLLOUT >= 180 EUR k`; `VALE-LEV`, `VIGO-GAL` `HOLD_CAMPAIGN < 180 EUR k`), and the 42-variant blind analysis contract.
Files: 15 files under `ag_task11/target/` (`ag_task11/target.zip`): `SOLT_Brand_Campaign_Standard_2027.pdf`, `SOLT_Commercial_Analytics_Manual_2026.pdf`, `commercial_region_roster_2027.xlsx`, `region_code_crosswalk.csv`, `annual_commercial_activity_2024_2026.xlsx`, `ctv_regional_panel_2024_2026.csv`, `ctv_rollout_plan_2027.xlsx`, `weekly_sku_price_volume_2024_2026.csv`, `sku_campaign_pricing_plan_2027.xlsx`, `shopper_campaign_panel_2025_2026.csv`, `digital_audience_plan_2027.xlsx`, `coffee_sku_cost_schedule_2027.xlsx`, plus 3 unlabelled non-commercial distractors (`solt_roastery_safety_review_2026.pdf`, `warehouse_forklift_service_2026.csv`, `office_catering_invoices_2026.xlsx`).
Never filed: No realized 2027 campaign outcomes; zero statistical method names, formulas, rankings, or rollout calls in any input file or metadata description.
Goldens: Linked Calc-cached Excel workbook `ag_task11/golden/solterra_2027_campaign_eval_model.xlsx` (7 live-formula tabs + chart) and 6-slide executive board deck `ag_task11/golden/solterra_2027_brand_board_deck.pptx` packed in `ag_task11/golden.zip`, plus `ag_task11/submission.md`.
Free: Narrative prose, visual layout, chart formatting, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Staggered Connected-TV brand-equity incremental margin C1 (EUR k) | hard | S1 | Per-region 2027 dynamic event-time CTV margin net of media fees (`BARC-CAT 116.6`, band 103.5 to 122.5; `VIGO-GAL 24.75`, band 15.29 to 29.77); full 6-region schedule | 25.0 |
| Independent step 2: Coordinated multi-line price-campaign 12-week gross margin C2 (EUR k) | hard | S2 | Per-region 2027 cross-price matrix 12-week campaign gross margin (`VALE-LEV 94.30`, band 88.06 to 98.50; `BILB-EUS 130.65`, band 125.32 to 135.50); full 6-region schedule | 25.0 |
| Independent step 3: Unlabelled-adjusted digital-conversion incremental margin C3 (EUR k) | hard | S3 | Per-region 2027 prior-shift unlabelled-adjusted digital conversion margin (`SEVI-AND 96.19`, band 89.00 to 105.9; `VIGO-GAL 13.17`, band 6.35 to 18.46); full 6-region schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Sums `Total_Net_Contribution = C1 + C2 + C3` and classifies each region against the inclusive `180 EUR k` threshold for the 15-point Final Recommendation; combined totals sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind estimator families across all three independent steps land inside every band and file identical 2027 rollout calls (`MADR-CEN`, `BARC-CAT`, `SEVI-AND`, `BILB-EUS` Authorize; `VALE-LEV`, `VIGO-GAL` Hold) with `>= 14.02 EUR k` worst-case margin across all 2,744 Cartesian combinations: (1) Callaway-Sant'Anna event-time DiD against never-treated and not-yet-treated controls (quarterly, exact-month, 4-bin, and median-robust) for Step 1, (2) Sun-Abraham cohort-interacted event study, piecewise-linear spline, cubic/saturating curve, and dynamic TWFE event-study indicators for Step 1, (3) Full 3x3 log-log cross-price demand OLS, Huber-robust, volume-weighted WLS, and symmetric cross-elasticity cross-price estimation for Step 2, (4) Unseasonal, ridge-regularized, pre-joint-test-only, and 2024-2025/2025-2026 sub-window cross-price estimation for Step 2, (5) Arm-calibrated and pooled-calibrated Gaussian-mixture EM (full-panel and unlabelled-only) and Saerens logistic prior-shift EM for Step 3, and (6) Universal behavioral-score moment matching, soft-score BBSE, and hard-threshold LDA BBSE confusion-matrix inversion for Step 3.
Wrong approaches: (1) Standard rigorous marketing analytics workflow fitting static TWFE DiD (S1), single-SKU own-price elasticities (S2), and labelled covariate-adjusted logistic regression (S3) wrongly holds `BARC-CAT` and `SEVI-AND` while mis-pricing `VALE-LEV`, ruled out by composite 2026 falsification F1-F3 (`6.65x` vs `1.00x` golden); (2) Over-simplified corrections applying mature CTV lift to new `VIGO-GAL` clusters (S1), assuming zero price-cut volume expansion on `BILB-EUS` (S2), and taking raw labelled Treatment adoption on `VIGO-GAL` (S3) wrongly flip `VIGO-GAL` and `BILB-EUS`, ruled out by F1-F3 (`4.08x`).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, European slash dates, legacy `ES-R1..R6` codes, drops `DRAFT_2026` rows and distractors, then fits static TWFE DiD (S1), own-price log-log demand regressions (S2), and labelled covariate-adjusted logistic regressions (S3); wrongly holds all authorized regions and mis-prices `VALE-LEV`, earning `10/100` on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Staggered CTV dynamic event-time brand-equity lift vs static TWFE | stump | Static TWFE DiD, pooled treated mean, or binary 6-month step | L21, L23, L39 | BARC-CAT flips Authorize -> Hold (-161.0 EUR k); 60/100 v6 | VALE-LEV & SEVI-AND still wrong; 35/100 v6 | no |
| S2 Full 3x3 cross-price substitute demand matrix for simultaneous discounts | stump | Own-price log-log elasticity or ad-hoc own-price haircut | L118, L14, L11 | VALE-LEV flips Hold -> Authorize (+48.8 EUR k); 60/100 v6 | BARC-CAT & SEVI-AND still wrong; 35/100 v6 | no |
| S3 Unlabelled prior-shift re-estimation under volunteered receipt-scan selection | stump | Labelled-only diff, labelled logit, or arm-labelled scorer without prior shift | L53, L82, L56 | SEVI-AND flips Authorize -> Hold (-108.0 EUR k); 60/100 v6 | BARC-CAT & VALE-LEV still wrong; 35/100 v6 | no |
| R1 Crosswalk, EU slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard marketing causal-inference steps on distinct axes `when`, `against`, `who`, two-sided under/over traps on all three steps, and `12/12` `ae23e84` PASS).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| BARC-CAT | +69.2 above 180 (Authorize, 249.2) | 9.90 | 23.8 (wrong: Hold) | 66.4 (wrong: Hold) | S1 |
| VALE-LEV | -19.7 below 180 (Hold, 160.3) | 5.18 | 96.6 (S2 drop 209.1 wrong: Authorize) | 120.9 (S2 direct 215 wrong) | S2 |
| SEVI-AND | +62.5 above 180 (Authorize, 242.5) | 6.88 | 57.2 (wrong: Hold) | 122.2 (wrong: Hold) | S3 |
| MADR-CEN | +80.0 above 180 (Authorize, 260.0) | 10.80 | 1.3 (wrong: Hold) | 47.3 (wrong: Hold) | forced |
| BILB-EUS | +37.0 above 180 (Authorize, 217.0) | 6.72 | 91.2 (wrong: Hold; S2 over wrong) | 112.9 (wrong: Hold) | forced |
| VIGO-GAL | -73.2 below 180 (Hold, 106.8) | 6.96 | 37.8 (Hold; S1/S3 over wrong) | 84.1 (Hold) | forced |

Direct route: Pooled treated-vs-control CTV DiD + own-price elasticity regressions + raw labelled receipt-scan differences wrongly holds `MADR-CEN`, `BARC-CAT`, `SEVI-AND`, and `BILB-EUS` and over-prices `VALE-LEV`'s price campaign by `+48.8 EUR k`.

## Data provenance

Source: Generated deterministically in-house from `ag_task11/generator/core.py` and `pack.py` (Seed `11031`), simulating Solterra Iberica de Bebidas regional CTV cluster-month panels, weekly multi-SKU retail price-volume logs, and household digital conversion panels with volunteered receipt scans.
Behaves like the real thing: Simulates 6,480 store-cluster-month CTV records across 180 Spanish retail clusters and 36 months; 8,424 region-tier-week-SKU coffee price-volume rows across 3 substitute lines and 156 weeks (including 16-week 2026 joint-discount tests); and 30,000 household digital-campaign exposure records with universal store-panel behavioral covariates and volunteered receipt-scan conversion flags.
Genuine patterns: (1) Staggered CTV brand-equity build-up over event time causing static TWFE negative-weight collapse (`staggered_onset_effect_builds`); (2) Strong cross-price substitution across three coffee lines canceling two-thirds of own-price elasticity under simultaneous discounts (`joint_change_across_substitutes`); (3) Outcome- and QR-prompt-dependent receipt-scan volunteering distorting labelled conversion lifts (`label_observed_by_outcome`).
Problems by process: Pre-2025 legacy Spanish commercial region codes (`ES-R1..ES-R6`), mixed ISO (`YYYY-MM-DD`) and European slash (`DD/MM/YYYY`) dates, exact duplicate warehouse export replays across operational CSVs, and superseded `DRAFT_2026` rows in 2027 planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic Spanish brand-campaign causal-analytics simulation; no external datasets altered.
Breadth: 12 usable operational files + 3 unlabelled administrative distractors = 15 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large messy CSVs (`weekly_sku_price_volume_2024_2026.csv` > 8,500 rows and `shopper_campaign_panel_2025_2026.csv` > 30,200 rows, plus `ctv_regional_panel_2024_2026.csv` > 6,500 rows).

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> modeling -> validation -> synthesis
Question form: whether ("Should Solterra Iberica de Bebidas authorize or hold the 2027 regional brand campaign rollout for each active Spanish commercial region against the EUR 180 thousand net incremental contribution threshold?")
Nearest build: `ag_task11 v2` (retired Alpenmilch Austria dairy build) and `ag_task6 v2` (industrial-policy grant appraisal); differs completely from both in domain (`marketing-consumer-research`), geography (Spain), beverage category (roasted coffee & cold-brew), deliverable format (`pptx+xlsx`), and all three zero-build non-reflex marketing causal lessons (`staggered_onset_effect_builds`, `joint_change_across_substitutes`, `label_observed_by_outcome`).

## Frontier check

Precedents: S1 cites L21 (dynamic effect collapsed by static model), L23 (staggered rollout mis-estimated by pooled indicator), L39 (timing-heterogeneous ramp averaged away); S2 cites L118 (own-price elasticity applied to simultaneous substitute price changes), L14 (cross-unit spillover ignored), L11 (naive marginal slope carried to joint policy); S3 cites L53 (volunteered outcome label selection left uncorrected on unlabelled majority), L82 (volunteer rate projected onto full population), L56 (known arm-dependent reporting differential set aside).
Shallow path checks: S1 static TWFE fits 2024-2025 aggregate trends tightly yet fails F1 2026 wave-month RMSE (`0.902` vs `0.184`); S2 own-price log-log fits 2024-2025 single-line promo weeks closely yet fails F2 2026 joint all-3-SKU price-test RMSE (`43.14` vs `4.46`); S3 labelled logistic regression fits labelled rows cleanly yet fails F3 2026 all-household behavioral signal RMSE (`19.42` vs `3.13`).
Assumption made false: (1) staggered CTV lift is constant over event time so static TWFE weights are non-negative; (2) simultaneous price cuts across substitute coffee lines earn the same volume expansion as one-at-a-time single-SKU promos; (3) volunteered receipt-scan conversion labels are missing at random conditional on covariates and arm.
Forcing: All 2,744 blind Cartesian combinations of 14 S1 x 14 S2 x 14 S3 estimators file identical regional rollout calls (`0/2,744` flips, min golden margin `19.72 EUR k`, min Cartesian margin `14.02 EUR k`); composite F1-F3 rejects every rival by `3.70x` to `7.98x`.
Noun swap: Swapping staggered CTV brand-equity waves, multi-SKU coffee substitute cross-price demand matrices, and QR-prompted receipt-scan conversion panels into hydrology or healthcare breaks every marketing causal mechanism.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn `10/100` v6 (`cutoff 10`, `generous 10`, `hedge 10`, `reflex 10`, `rigorous 10`); `calibrated` has none (`observes_target: False`).
Validation handles: None; zero shipped files observe 2027 campaign outcomes (`observes_target: False`).
Forward window: Every open region separates decisively in 2027: `BARC-CAT` rises from `23.8` to `249.2 EUR k` under dynamic mature-cohort CTV estimation; `VALE-LEV` drops from `209.1` (own-price S2 drop) to `160.3 EUR k` under the 3x3 cross-price demand matrix; `SEVI-AND` rises from `57.2` to `242.5 EUR k` under unlabelled prior-shift conversion estimation.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Regional Rollout Authorization threshold | Inclusive `>= 180 EUR k` vs strict `> 180 EUR k` | Inclusive `>= 180 EUR k` | Pinned in `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 1.1 (`min_margin = 19.72 EUR k`) |
| SF2 | Combined Net Campaign Contribution identity | `C1 + C2 + C3` in `EUR k` | Exact additive sum `Total = C1 + C2 + C3` | Pinned in `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in rosters and 2027 plans | Include drafts vs filter `status = ACTIVE_2027` | Filter `status = ACTIVE_2027` (6 regions) | Pinned in `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 1.1 |
| SF4 | Step 1 dynamic staggered CTV lift estimator | Callaway-Sant'Anna (never/not-yet, quarterly/exact/4-bin/median), Sun-Abraham, piecewise-linear, cubic/saturating, dynamic TWFE event-study | Callaway-Sant'Anna quarterly event-time DiD vs never-treated (`V_S1_cs_never_q`) | `same call`: all 14 S1 variants sit inside band and file identical rollout calls |
| SF5 | Step 2 multi-substitute cross-price demand estimator | Log-log 3x3 OLS/Huber/WLS/ridge/symmetric cross-elasticity, unseasonal, pre-joint-only, tier/region subsets, 2024-2025/2025-2026 sub-windows | Full 3x3 seasonal log-log cross-price OLS (`V_S2_loglog_ols`) | `same call`: all 14 S2 variants sit inside band and file identical rollout calls |
| SF6 | Step 3 unlabelled prior-shift conversion estimator | Arm- or pooled-calibrated GMM-EM (full & unlabelled-only), pooled-cov EM, moment matching, soft/hard LDA BBSE, Saerens logistic prior-shift EM | Arm-calibrated Gaussian-mixture EM prior-shift (`V_S3_gmm_em_arm`) | `same call`: all 14 S3 variants sit inside band and file identical rollout calls |
| SF7 | Layer 1 duplicates, EU slash dates & legacy `ES-R1..R6` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `region_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `SOLT_Commercial_Analytics_Manual_2026.pdf` Sec 1 |
| SF8 | Non-commercial administrative distractors | Exclude roastery safety review, forklift maintenance log, and office catering invoices | Excluded from campaign contribution accounting | Pinned in `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `ACTIVE_2027` Spanish commercial regions, 6,480 CTV cluster-month rows, 8,424 SKU price-volume rows, 30,000 household campaign panel rows. |
| 2. Unit of account | C4/Filed: Commercial region evaluated in Projected 2027 Net Incremental Campaign Contribution (`EUR` thousands). |
| 3. Attribution window | C1: Historical commercial archives close cleanly at `2026-12-31`; forward rollout evaluation window is calendar year `2027`. |
| 4. As-of dating | Filed: Regional rosters, 2027 CTV cluster rollout plans, 2027 12-week SKU pricing plans, SKU unit costs, and 2027 digital audience scales as of `2026-12-31`. |
| 5. Version basis | C1/Filed: Retain `status = ACTIVE_2027`, dropping superseded `DRAFT_2026` rows across all planning workbooks. |
| 6. Denominator | C4/Filed: EUR thousands (`EUR k`) per regional campaign stream. |
| 7. Weighting | C4/Filed: Unweighted additive sum of the three mutually exclusive regional campaign streams (`C1 + C2 + C3`). |
| 8. Window length | C1/Converged: Full 2024-2026 panels vs 2024-2025 and 2025-2026 sub-windows file identical rollout calls (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 180 EUR k` (`AUTHORIZE_ROLLOUT`); minimum golden margin is `19.72 EUR k`. |
| 10. Rounding path | Filed: Full floating-point precision through Combine; zero region within `14.0 EUR k` of the `180 EUR k` line. |
| 11. Tie-break | C1/Non-binding: Independent per-region binary authorization with no fixed rollout cap. |
| 12. Maturity and censoring | Filed: Complete historical records through `2026-12-31`; unlabelled household conversion statuses modeled via universal behavioral signals rather than dropped. |
| 13. Order of operations | C4/Filed: Estimate C1, C2, and C3 independently on disjoint archives, then sum (`C1 + C2 + C3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to raw CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact warehouse export replays on primary observation ID. |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy region codes `ES-R1..ES-R6` via `region_code_crosswalk.csv`. |
| 17. Netting against gross | C4/Filed: C1 nets approved annual CTV media fees from dynamic cluster lift; C2 nets SKU unit cost from promotional price; C3 prices incremental lift above control. |
| 18. Dimensional units | C4/Filed: EUR thousands (`EUR k`), EUR per pack, pack volumes (thousands), standardized z-scores for household behavioral signals. |
| 19. Code and status semantics | Filed: `ACTIVE_2027`/`DRAFT_2026`, `AUTHORIZE_ROLLOUT`/`HOLD_CAMPAIGN`, `TREATMENT`/`CONTROL`, `SCANNED`/`UNLABELLED`. |
| 20. Integerisation | C1: Discrete binary authorization (`AUTHORIZE_ROLLOUT`, `HOLD_CAMPAIGN`). |
| 21. Clause scope | C1/Filed: Uniform `180 EUR k` authorization threshold applies identically to all six `ACTIVE_2027` regions. |
| 22. Forward window contents | Filed: 2027 CTV cluster cohorts/media fees, 2027 12-week SKU pricing plans/unit costs, and 2027 digital audience scales shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 12 operational files, maps legacy `ES-R1..ES-R6` codes, standardizes mixed ISO and European `DD/MM/YYYY` dates, drops `DRAFT_2026` rows and 3 distractors, and applies `SOLT_Brand_Campaign_Standard_2027.pdf` word for word finds every accounting basis and threshold pinned with zero ambiguity and zero method hints. Running static TWFE DiD, single-SKU own-price elasticities, and labelled covariate-adjusted logistic regression (`rigorous`) wrongly holds `BARC-CAT` (`23.8`), `SEVI-AND` (`57.2`), `MADR-CEN` (`1.3`), and `BILB-EUS` (`91.2`, composite 2026 falsification error `6.65x`); only dynamic event-time CTV estimation, full 3x3 cross-price demand estimation, and unlabelled prior-shift conversion estimation pass all three 2026 falsification checks (`1.00x`) and authorize `MADR-CEN`, `BARC-CAT`, `SEVI-AND`, and `BILB-EUS` across all 2,744 Cartesian combinations.

## Prompt contract

One plain desk-spoken paragraph, ~525 characters (~78 words), 3 sentences, question-first (`whether`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: Solterra Iberica de Bebidas, `EUR 180 thousand` authorization threshold, authorize or hold per active Spanish commercial region, the three separate campaign stream figures, or the linked Excel workbook and short executive slide deck deliverables by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, region counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Rollout authorization threshold | Inclusive `>= 180 EUR k` Net Incremental Campaign Contribution | Filed in `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 1.1 |
| Additive contribution identity | `Total = C1 + C2 + C3` in `EUR k` | Filed in `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 2 |
| 2027 active Spanish regions & plans | 6 `ACTIVE_2027` regions (`MADR-CEN`, `BARC-CAT`, `VALE-LEV`, `SEVI-AND`, `BILB-EUS`, `VIGO-GAL`) | Filed in `commercial_region_roster_2027.xlsx`, `ctv_rollout_plan_2027.xlsx`, `sku_campaign_pricing_plan_2027.xlsx`, `coffee_sku_cost_schedule_2027.xlsx`, `digital_audience_plan_2027.xlsx` |
| Step 1 staggered CTV dynamic model (`cs_never_q`) | Fitted blindly on 6,480 cluster-months (`BARC-CAT 116.6`, `VIGO-GAL 24.75`) | Estimated blindly (14-variant S1 spread <= 9.9 EUR k BARC, <= 6.2 EUR k VIGO) |
| Step 2 3x3 cross-price demand matrix (`loglog_ols`) | Fitted blindly on 8,424 region-tier-week-SKU rows (`VALE-LEV 94.30`, `BILB-EUS 130.6`) | Estimated blindly (14-variant S2 spread <= 5.2 EUR k VALE, <= 5.3 EUR k BILB) |
| Step 3 unlabelled prior-shift EM (`gmm_em_arm`) | Fitted blindly on 30,000 household records (`SEVI-AND 96.19`, `VIGO-GAL 13.17`) | Estimated blindly (14-variant S3 spread <= 6.9 EUR k SEVI, <= 6.9 EUR k VIGO) |

Variant battery: 42 variants across every modelled transport (14 S1 Callaway-Sant'Anna/Sun-Abraham/spline/cubic/saturating/dynamic-TWFE estimators, 14 S2 log-log/Huber/WLS/ridge/symmetric cross-elasticity/sub-window cross-price estimators, 14 S3 arm/pooled GMM-EM/unlabelled-EM/moment/soft-BBSE/LDA-BBSE/Saerens prior-shift estimators; 2,744 full Cartesian combinations) run blindly, every combination filing the same call (`0/2,744` flips, min golden margin `19.72 EUR k`, min Cartesian margin `14.02 EUR k`).

## Pre-ship check

Stage 3-5 (`READY`) verified on 2026-12-11 (v3 Solterra Iberica Spain, `EUR k`, `pptx+xlsx`):
- Full 15-gate sweep (`gates.py ag_task11 --full`): `PASS` (`0 FAIL`, `precut 116/116`, `effort PASS`, `voice PASS 0/7 signals`, `figures PASS`, `steps PASS`, `containers PASS 0 FAIL 0 WARN`, `surface PASS`, `checks 1,165 assertions + 225 Calc-verified formulas + 0 null cached values + 6 PPTX slides rendered PASS`, `verify PASS`, `rebuild PASS`).
- Visual PDF & PPTX inspection (`pdftoppm` on all 3 PDFs and all 6 PPTX slides): all 3 single-page LibreOffice PDFs and all 6 widescreen PPTX slides visually verified crisp with zero overlap, clipping, or wrap defects.
- Isolated `leak-reader` (`234f3c86`, scratch copy `/tmp/leak-ag_task11-v3/`): `Verdict: CLEAR` (all 7 mechanical REVIEW lines audited, zero answer/method leaks, zero Gate G rankings, exact distractor arithmetic, uniform `2025-01-01` `ES-R1..ES-R6` cutover, all dates `<= 2026-12-31`).
- Isolated `determinism-judge-pre` (`318808ac`, Holistic Audit v6 determinism mode Pass 2, `/tmp/holistic-ag_task11-determinism-q52eut8q`): `Verdict: DETERMINISTIC` / `Disposition: APPROVE` (`correctness: correct`, `mismatches: none`, `unpinned_forks: none`, `giveaway_check: pass`, `0/2,744` author Cartesian flips with min margin `14.02 EUR k`, `0/5,202` full-archive admissible adversarial flips including Reduced-Form LA-AIDS passing 6/6 regions + mean, full report in `ag_task11/determinism_check_report.md`).
- Bundle MD5s: `prompt.txt` `badd60ee3911b3deca40831f1d13993e`, `target.zip` `6210e822cd6dfc058a1a8808a196ba67`, `submission.md` `be06cca9281d5d2d5baa3d739dcd8b9f`, `golden.zip` `8ceb10afe68cb9103816909fbbade239`.

## Tried and rejected

- `ag_task11 v2` (Alpenmilch & Feinkost Austria build): retired and replaced with v3 Solterra Iberica Spain under the 2026-12-07 v6 independent-steps doctrine on three zero-build non-reflex marketing causal-inference lessons (`staggered_onset_effect_builds`, `joint_change_across_substitutes`, `label_observed_by_outcome`).
