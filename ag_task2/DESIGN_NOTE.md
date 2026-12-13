# ag_task2: Reconciling Slovenia's 2027 municipal housing equalization register and statutory reserve ceiling tiers

## Stump core

```
=== ag_task2 v6 SLOVENIA 2027 HOUSING EQUALIZATION RESERVE TIER (OFF-CLOSED-LIST 3-STEP CORE) ===
CEILING BANDS (EUR M): Tier I < 205 | Tier II 205-235 | Tier III 235-265 | Tier IV >= 265

Treasury           | D_k   | Prim%  | Occ%   | EUR/hh | GoldM   | TrueM   | RigM    | RefM    | Tier
Zahodna Slovenija  | 420.0 |  95.91 |  91.25 |  687.0 |  252.53 |  251.00 |  132.01 |   39.83 | Tier III [band 244.49-257.76]
Vzhodna Slovenija  | 440.0 |  77.83 |  60.84 | 1069.5 |  222.82 |  227.98 |  236.07 |  244.06 | Tier II [band 216.51-226.10]

National Total Liability: Golden = EUR 475.35M | Rigorous ML = EUR 368.08M | Reflex = EUR 283.89M

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Vzhodna Slovenija | 205/235/265 | 222.8 | 5.25 | 236.1 | 244.1 | 236.1 | S2 |
| Zahodna Slovenija | 205/235/265 | 252.5 | 7.24 | 132 | 39.83 | 132 | S1, S3 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| PrimaryShare_Vzhodna | Step1 | 77.83 | 77.28 to 78.09 | moves | - | - | lost |
| PrimaryShare_Zahodna | Step1 | 95.91 | 95.51 to 96.23 | moves | - | - | lost |
| Entitlement_Vzhodna_EUR | Step2 | 1069 | 1065 to 1078 | - | moves | - | lost |
| Entitlement_Zahodna_EUR | Step2 | 687 | 679.4 to 690.7 | - | moves | - | lost |
| ActiveOcc_Vzhodna | Step3 | 60.84 | 59.16 to 61.73 | - | - | moves | lost |
| ActiveOcc_Zahodna | Step3 | 91.25 | 88.52 to 93.54 | - | - | moves | lost |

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
| hedge run route | wrong | 35 |

AUDIT PASS: flips=0/1728, stumped=18/18, min_margin=EUR 7.24M
CORE PASS level 5
```

- **Unobserved part:** Projected CY 2027 statutory municipal housing equalization liability `Liability_r = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) * Entitlement_r / 1000` (EUR millions) and required parliamentary reserve ceiling tier (`Tier I < EUR 205M`, `Tier II EUR 205M to <235M`, `Tier III EUR 235M to <265M`, `Tier IV >= EUR 265M`) for Slovenia's two Eurostat NUTS-2 cohesion treasuries (`Zahodna Slovenija` and `Vzhodna Slovenija`). None of the three structural quantities is directly observed in any shipped archive: (1) `PrimaryShare_r` (%) habitual primary-residence share among registered dwellings, (2) `Entitlement_r` (EUR/household) individual-household annual statutory housing entitlement under the `EUR 1,650 * I(X_i < EUR 35,000)` rule, and (3) `ActiveOcc_r` (%) active dwelling occupancy share across Slovenia's three independent municipal utility systems.
- **Instruments:** (1) `e_uprava_signs_of_life_2026.csv` (100,000 deduplicated 2026 unlabeled dwelling signs-of-life records across `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL`) paired with `field_residency_audits_2024.csv` and `field_residency_audits_2025.csv` (48,000 verified physical residency audits); channel-stratified audit-year trend extrapolation (exact v5 2h 12m platform run failure) misestimates both treasuries and pooled EM distorts Zahodna's 90% digital filers. (2) `household_income_survey_blocks_2026.tsv` (24,000 deduplicated GDPR k-anonymized residential building blocks across sizes `n_b in {4, 6, 8, 12, 16, 24, 36, 48}` with zero single-household rows); naive block plug-in, smallest-block `n_b = 4` subsamples, raw block Gaussian fits, and linear `1/n_b` or `1/sqrt(n_b)` extrapolations all fail in opposite directions across Zahodna and Vzhodna. (3) `municipal_utility_meters_2026.csv` (108,000 deduplicated annual readings) joined to `municipal_meter_registry_2026.sqlite` (36,000 dwellings x 3 independent municipal utilities: `WATER_SUPPLY`, `DISTRICT_HEATING`, `ELECTRIC_GRID`), strictly unimodal `[1, 1, 1]` with zero occupancy labels; k-means, diagonal/full Gaussian mixtures, Yeo-Johnson + GMM, and even marginal `QuantileTransformer(normal)` + GMM collapse active occupancy by 20 to 65 percentage points.
- **Referee:** Three disjoint non-target empirical verifications (`observes_target: false`, zero calibration handle): (1) 2024->2025 held-out signs-of-life transfer MAE (`< 0.5 pp` for channel-stratified EM vs `> 9 pp` pooled EM) plus `~51.5 deg` proxy-vector rotation between `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL`; (2) empirical binned block-mean variance scaling `S^2(n_b)` vs `1/n_b` (`R^2 = 0.99811` Zahodna, `0.99529` Vzhodna) and smallest-block (`n_b = 4`) skewness (`-0.0324` / `+0.0027`), confirming symmetric normal individual household dispersion and directly refuting block plug-in; (3) bivariate joint-rank matrix SVD singular-value cliff (`s2/s3 = 4.11` Zahodna, `13.83` Vzhodna) proving exact rank-2 binary conditional-independence structure, plus the exact observed 3rd-order cross-moment ratio `kappa = m123 / sqrt(c12*c13*c23)` refuting parametric Gaussian mixtures.
- **Strongest standard route:** Channel-stratified discriminative logistic regression with `audit_year` trend extrapolation (exact v5 2h 12m platform run failure), smallest-block (`n_b = 4`) direct threshold plug-in on GDPR building blocks, and marginal `QuantileTransformer(normal)` + 2-component diagonal Gaussian mixture on the unlabelled three-utility readings. Combined rigorous ML route projects `Zahodna EUR 132.01M` (Tier I) and `Vzhodna EUR 236.07M` (Tier III), missing both treasuries' statutory reserve tiers and scoring `10/100` on the v6 rubric.
- **Said out loud:**
  - `S1` (`proxy_link_differs_by_arm`): "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) and require arm-specific prior-shift deconvolution rather than discriminative classification or audit-year trend extrapolation." Still leaves 4 dependent steps: deduplicate and align 2024-2025 physical audits with 2026 unlabeled records, quantify channel-specific class-conditional proxy shifts, fit arm-specific likelihood ratios on verified audits, and solve prior-shift EM/MLLS per treasury on 2026 records.
  - `S2` (`support_effect`, `L144`): "GDPR building-block mean incomes attenuate within-block household dispersion by `1/n_b`, reversing threshold eligibility in opposite directions across Zahodna and Vzhodna and requiring Matheron change-of-support variance deconvolution rather than block plug-in, small-block subsamples, or linear `1/n_b` extrapolation." Still leaves 4 dependent steps: parse and deduplicate the TSV building-block survey, fit the multi-scale variance law `Var(Xbar_b | n_b) = sigma_B^2 + sigma_W^2 / n_b` per treasury, verify individual-household symmetry via `n_b = 4` skewness and `R^2`, and evaluate `EUR 1,650 * P(X_i < 35,000)` at individual household support `sigma_tot = sqrt(sigma_B^2 + sigma_W^2)`.
  - `S3` (`nonparametric_three_view_spectral_mixture_deconvolution`, `L141`): "Unlabelled water, district-heating, and electric-grid meter readings are conditionally independent given binary occupancy yet strongly non-Gaussian and skewed while marginally unimodal, defeating k-means, Gaussian mixtures, and marginal power or quantile-normal Gaussian mixtures in favor of distribution-free rank-2 three-view deconvolution." Still leaves 4 dependent steps: deduplicate the 108k meter readings CSV and join to the SQLite dwelling/meter registry, verify rank-2 bivariate SVD structure across the three independent utilities, rank-transform the three views to `[0, 1]`, and solve the distribution-free three-view model (nonparametric binned/KDE EM, spectral SVD tensor, or exact 3rd-order cross-moment ratio).
- **Worth:** `S1` worth `EUR 28.6M` on `Zahodna` (`4.0x` honest family spread `EUR 7.24M`), `S2` worth `EUR 38.7M` on `Vzhodna` (`7.4x` honest family spread `EUR 5.25M`), `S3` worth `EUR 69.2M` on `Zahodna` (`9.6x` honest family spread `EUR 7.24M`); every graded band encloses all 12 step variants with `>= 3%` floor.
- **Regimes:** Three distinct 100% off-closed-list mechanisms on three distinct axes (`when`, `unit`, `what`) across disjoint multi-format archives (`CSV`, `TSV`, `SQLITE+CSV`, `XLSX`, `JSON`), opening both NUTS-2 cohesion treasuries via different subsets (`Zahodna` by `S1+S3`, `Vzhodna` by `S2`).
- **Sharp:** Every stump is strictly analytical/methodological (zero planted tricks, zero closed strategies from OS-01..OS-55), defeated on clean data, fails both under-correction and over-correction (`two-sided PASS`), fails all three coded one-fact catch checks (`S1` pooled prior-shift EM, `S2` linear `1/n_b` block-eligibility extrapolation, `S3` marginal `QuantileTransformer(normal)` + GMM — all three keep `0%` of their step!), and holds across all `1,728` variant combinations (`0/1,728` flips, `min_margin = EUR 7.24M`).
- **Earns:** Golden `100`; each hard step lost alone `60`; **every pair of hard steps lost `35` (strictly `< 40%` quality bar!)**; every single stump fixed alone on reflex `35`; reflex route `10`; rigorous standard ML route `10`; cutoff `10`; generous `10`; hedge `35`.

## Build brief

- **World:** Statistical Office of Slovenia, Register Transition Directorate (`SURS-RTD`), Ljubljana, Slovenia (**EUR**), Slovenia's two Eurostat NUTS-2 cohesion treasuries (`Zahodna Slovenija` and `Vzhodna Slovenija`), CY 2027 Municipal Housing Equalization Appropriation Filing as of `2026-12-31`. People drawn cleanly with zero corpus overlap: Mojca Kolar, Borut Zupan, Spela Vodopivec, Rok Vidmar, Tjasa Hribar, Matej Kovacic, Branka Mlakar, Damjan Kosir, Alenka Rozman, Ursa Krajnc, Gregor Potocnik, Darja Koren, Anze Golob, Vesna Zagar, Tomaz Oblak.
- **Frozen:** `SEED = 9421`, exact 3-factor multiplicative statutory formula `Eligible_Households_r = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)`, `Liability_r = Eligible_Households_r * Entitlement_r / 1000` (EUR M), statutory individual-household grant `EUR 1,650 * I(X_i < EUR 35,000)`, four EUR 30M reserve ceiling tiers (`Tier I < 205M`, `Tier II 205M to <235M`, `Tier III 235M to <265M`, `Tier IV >= 265M`; caps `205 / 235 / 265 / 305`), calls `Zahodna Slovenija -> Tier III (Expanded Reserve, EUR 252.53M)` and `Vzhodna Slovenija -> Tier II (Enhanced Reserve, EUR 222.82M)`, and `core.py` Level 5 audit (`0/1,728` flips, `18/18` attacks stumped, `min_margin = EUR 7.24M`).
- **Files:** 12 multi-format domain-native files under `ag_task2/target/` packed into `ag_task2/target.zip` (0/8 house-template tells, `entity_or_schema_conformance_audit` combination structure):
  1. `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (1-page LibreOffice Writer PDF stating pure statutory identity, household grant rule, scope, and ceiling schedule; zero methodology hints)
  2. `statutory_appropriation_bands_2027.json` (official Tier I-IV reserve schedule, grant threshold, and treasury metadata)
  3. `cadastral_dwelling_frame_2027.xlsx` (normalized OOXML official 2027 municipal and NUTS-2 dwelling stock: `420.0k` Zahodna, `440.0k` Vzhodna)
  4. `e_uprava_signs_of_life_2026.csv` (large CSV #1, `100,320` raw -> `100,000` deduplicated 2026 unlabeled dwelling signs-of-life records across `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL`)
  5. `field_residency_audits_2024.csv` (`24,070` raw -> `24,000` deduplicated CY 2024 verified physical residency audits)
  6. `field_residency_audits_2025.csv` (`24,070` raw -> `24,000` deduplicated CY 2025 verified physical residency audits)
  7. `household_income_survey_blocks_2026.tsv` (tab-separated `24,080` raw -> `24,000` deduplicated GDPR k-anonymized residential building blocks across sizes `4..48`)
  8. `municipal_utility_meters_2026.csv` (large CSV #2, `108,360` raw -> `108,000` deduplicated annual utility meter readings across water supply, district heating, and electric grid)
  9. `municipal_meter_registry_2026.sqlite` (SQLite relational database linking `meters` to `dwellings` (36,000 rows) and `utility_operators` (12 municipal utility operators))
  10-12. Three unlabelled Slovenian official-statistics distractors (never mentioned in PDF): `slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, `public_library_circulation_2025.json`.
- **Never filed:** No precomputed `prior_shift_weight`, no `sigma_W` or individual household income rows, no occupancy ground-truth labels in 2026, no statistical method names or hints in the resolution PDF, no numeric `_flag` columns, no bimodal continuous columns, and zero em/en dashes.
- **Goldens:** `slovenia_2027_housing_equalization_model.xlsx` (5 authentic domain-native tabs: `Equalization Summary` with native BarChart, `Cadastral Frame & Ceilings`, `Primary Residence Model`, `Household Entitlement Model`, `Utility Occupancy Model`; Calc-cached live formulas, scrubbed via `postprocess.normalize_ooxml`) and `slovenia_2027_equalization_filing.json` (parliamentary budget submission manifest) in `ag_task2/golden/` and `ag_task2/golden.zip`, plus `ag_task2/submission.md`.
- **Free:** Estimator choice inside each step's 12-variant consistent family, visual layout of workbook sheets, and benign distractor values.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Habitual primary-residence share by NUTS-2 treasury (`PrimaryShare_r`, %) | hard | S1 | Two-channel signs-of-life prior-shift deconvolved primary-residence share (`Zahodna 95.91%`, `Vzhodna 77.83%`) | 25.0 |
| Independent step 2: Change-of-support annual household entitlement (`Entitlement_r`, EUR/hh) | hard | S2 | Matheron multi-scale GDPR building-block change-of-support annual household entitlement (`Zahodna EUR 686.99`, `Vzhodna EUR 1,069.51`) | 25.0 |
| Independent step 3: Distribution-free three-view active dwelling occupancy share (`ActiveOcc_r`, %) | hard | S3 | Rank-2 distribution-free three-utility spectral/nonparametric EM active dwelling occupancy (`Zahodna 91.25%`, `Vzhodna 60.84%`) | 25.0 |

- **Pair test:** From `core.py`, every step's graded figures live on disjoint input archives (`CSV`, `TSV`, `CSV+SQLITE`) and move ONLY when that step's own stump is dropped (`PrimaryShare` moves only with `S1`; `Entitlement` only with `S2`; `ActiveOcc` only with `S3`). Any single hard step lost alone earns `60/100`; every one of the 3 pairs of hard steps lost earns `35/100` (strictly `< 40%` bar).
- **Combine:** For each cohesion treasury `r` in `{Zahodna Slovenija, Vzhodna Slovenija}`, eligible housing stock is `Eligible_Households_r (k) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)`, and projected 2027 statutory liability is `Liability_r (EUR M) = Eligible_Households_r * Entitlement_r / 1000`. `Zahodna Slovenija` (`420.0 * 0.9591 * 0.9125 = 367.57k hh x EUR 686.99 / 1000 = EUR 252.53M`) requires **Tier III (Expanded Reserve, EUR 235.0M to < EUR 265.0M)**, and `Vzhodna Slovenija` (`440.0 * 0.7783 * 0.6084 = 208.34k hh x EUR 1,069.51 / 1000 = EUR 222.82M`) requires **Tier II (Enhanced Reserve, EUR 205.0M to < EUR 235.0M)**; combined national liability is `EUR 475.35M`. Combine feeds the Recommendation item (15 points, call only) and is never graded inside any step.
- **Points shape:** Recommendation `15.0`, Step 1 `25.0` (two items at `12.5`), Step 2 `25.0` (two items at `12.5`), Step 3 `25.0` (two items at `12.5`), Instruction Following `10.0` = `100.0` exact (largest single item `12.5 < 20`).

## Alternative paths

- **Valid routes:** All 12 Step-1 channel-stratified prior-shift deconvolution estimators (Gaussian QDA/LDA/10%-shrunk EM, Saerens logistic/probit EM, soft/hard BBSE, split-channel EM, 2024-only and 2025-only calibration EM, L2 MLLS Newton, 1D LDA-projected histogram EM), all 12 Step-2 multi-scale change-of-support estimators (heteroscedastic Gaussian MLE, REML, IRWLS squared-residual scaling, binned variance OLS/WLS/Huber, MAD/IQR robust scaling, semiparametric Empirical Bayes conditional block posterior, split-size MLE, Student-t df=30 CoS, data-driven 3rd-cumulant Gram-Charlier CoS), and all 12 Step-3 distribution-free three-view mixture estimators (nonparametric 5/6/8/10/12/16-bin EM, rank-2 spectral tensor SVD at B=6 and B=8, reflected-kernel smooth KDE EM, exact 3rd-order cross-moment ratio on ranks and tanh, and Lazarsfeld median binary inversion) assign the exact same statutory ceiling tiers (`Zahodna Tier III`, `Vzhodna Tier II`) across every combination (`0/1,728` flips, `min_margin = EUR 7.24M`).
- **Wrong approaches:**
  1. *Discriminative channel-year trend extrapolation + small-block threshold plug-in + QuantileTransformer(normal) GMM*: Audit-year trend extrapolation (exact v5 2h 12m platform run failure) misreads Zahodna's digital shift and Vzhodna's non-resident surge (`Zahodna Tier II`, `Vzhodna Tier III`); smallest-block (`n_b = 4`) plug-in omits 75% of within-block household variance (`Zahodna Tier I`, `Vzhodna Tier III`); and marginal `QuantileTransformer(normal)` + GMM collapses active occupancy (`Zahodna Tier I`, `Vzhodna Tier I`). Combined rigorous ML route projects `Zahodna EUR 132.01M` (Tier I) and `Vzhodna EUR 236.07M` (Tier III), failing both tiers (`10/100`).
  2. *Partial single-factor shortcuts*: Pooled prior-shift EM without separating `eUprava` vs `municipal desk`, linear `1/n_b` extrapolation of block eligibility shares (which overshoots Zahodna into Tier IV and collapses Vzhodna into Tier I due to normal CDF curvature), and Yeo-Johnson/raw GMM or any-nonzero utility rules each flip one or both statutory ceiling tiers and earn `0%` of their step's graded points.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Slovenian multi-format 2024-2026 archives (2 NUTS-2 cadastral frames totaling `860.0k` dwellings, `100,000` signs-of-life records, `48,000` physical audits, `24,000` GDPR income blocks, `108,000` utility readings joined to `36,000` SQLite dwellings) | assembly-reconciliation | Exact primary-key deduplication, ISO and Slovenian `DD.MM.YYYY` date parsing, SQLite meter join, and active 2027 dwelling frame in Parliamentary_Resolution_2027_Housing_Equalization.pdf | Exact (`420.0k` Zahodna, `440.0k` Vzhodna) | Method shortcut: drops dot-formatted dates, retains replay duplicates, or skips SQLite/TSV conformance | - | Instruction following / supporting |
| R2 | Habitual primary-residence share `PrimaryShare_r` (`Zahodna 95.91%`, `Vzhodna 77.83%`) | missingness-measurement | Arm-stratified class-conditional signs-of-life models (`MUNICIPAL_DESK` vs `EUPRAVA_DIGITAL`) calibrated on 2024-2025 audits and deconvolved for 2026 treasury prior shift | 12-variant spread with 3% floor (`Zahodna 93.03-98.78%`, `Vzhodna 75.49-80.16%`) | Method shortcut: fits discriminative channel logit with `audit_year` trend extrapolation or pooled classifiers/EM without channel-stratified prior shift | - | Step 1 result |
| R3 | Change-of-support annual household entitlement `Entitlement_r` (`Zahodna EUR 687.01/hh`, `Vzhodna EUR 1,069.50/hh`) | uncertainty | Multi-scale variance-component change-of-support `Var(Xbar_b given n_b) = sigma_B^2 + sigma_W^2 / n_b` fitted on `household_income_survey_blocks_2026.tsv` and evaluated at individual household support `EUR 1,650 * P(X_i < 35,000)` | 12-variant spread with 3% floor (`Zahodna EUR 666.40-707.62`, `Vzhodna EUR 1,037.42-1,101.59`) | Method shortcut: evaluates `I(Xbar_b < 35,000)` directly on GDPR block averages (`EUR 376.71`/`1,458.20`), smallest `n_b=4` blocks (`EUR 557.84`/`1,255.43`), or linear `1/n_b` extrapolation | - | Step 2 result |
| R4 | Distribution-free three-view active dwelling occupancy share `ActiveOcc_r` (`Zahodna 91.25%`, `Vzhodna 60.84%`) | modeling | Distribution-free rank-2 three-view conditional-independence deconvolution (`npEM`, spectral SVD tensor, exact 3rd-order cross-moment ratio) on `municipal_utility_meters_2026.csv` joined to `municipal_meter_registry_2026.sqlite` | 12-variant spread with 3% floor (`Zahodna 88.51-93.99%`, `Vzhodna 59.01-62.66%`) | Method shortcut: runs k-means, diagonal/full Gaussian mixture models, Yeo-Johnson + GMM, or marginal QuantileTransformer(normal) + GMM on skewed unimodal utility readings | - | Step 3 result |
| R5 | Three disjoint non-target empirical verifications (channel rotation `53.86 deg` & 2024->2025 transfer MAE `0.240` vs `2.420`/`2.877 pp`; binned variance vs `1/n_b` `R^2 = 0.99811`/`0.99529` & `n_b=4` skewness `-0.0324`/`+0.0027`; bivariate rank-2 SVD cliff `s2/s3 = 4.11`/`13.83`) | validation | Held-out 2025 audits, multi-scale GDPR block variance curve, and 3-utility rank-2 SVD/cross-moment structure | Exact per diagnostic | Self-confirming check: verifies 2024-2025 audit AUC, block-level income summaries, or GMM BIC without testing prior-shift transfer, `1/n_b` variance scaling, or rank-2 non-Gaussian cross-moments | R2, R3, R4 | Supporting validation |
| R6 | CY 2027 multiplicative statutory housing equalization liability and reserve ceiling tier filing (`Zahodna Slovenija EUR 252.53M -> Tier III Expanded Reserve [EUR 235-265M]`; `Vzhodna Slovenija EUR 222.82M -> Tier II Enhanced Reserve [EUR 205-235M]`; national total `EUR 475.35M`) | synthesis | Statutory 3-factor multiplicative identity and Tier I-IV schedule in Parliamentary_Resolution_2027_Housing_Equalization.pdf and statutory_appropriation_bands_2027.json | Zero flips across all `1,728` variant combinations (`min_margin = EUR 7.25M`) | Unfinished chain: feeds distorted components into the statutory formula, misclassifying one or both cohesion treasuries | R1, R2, R3, R4, R5 | Recommendation |

Carry-forward: `R2` (`PrimaryShare_Zahodna`, `PrimaryShare_Vzhodna`) belongs solely to Step 1 (`S1`); `R3` (`Entitlement_Zahodna_EUR`, `Entitlement_Vzhodna_EUR`) belongs solely to Step 2 (`S2`); `R4` (`ActiveOcc_Zahodna`, `ActiveOcc_Vzhodna`) belongs solely to Step 3 (`S3`); `R6` is the multiplicative Combine recommendation (`15` points, call only).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-format Slovenian archives | Missed | Right | Right |
| R2 Habitual primary-residence share (`PrimaryShare_r`, %) | Missed | Missed | Right |
| R3 Change-of-support annual household entitlement (`Entitlement_r`, EUR/hh) | Missed | Missed | Right |
| R4 Distribution-free three-view active occupancy (`ActiveOcc_r`, %) | Missed | Missed | Right |
| R5 Non-target empirical verifications | Missed | Missed | Right |
| R6 2027 statutory reserve ceiling tier assignment | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on ag_task2/generator/effort.json
Largest single hint: Naming one step's structural distortion (e.g., GDPR block variance scaling in Step 2) rescues 1 of 6 results
Pair estimate: 10.0 out of 100 on the v6 rubric for both the reflex route and the rigorous standard ML route (35.0 out of 100 when any 2 of 3 hard steps are missed; strictly under the 40% quality bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active cohesion treasury dwelling frame and valuation window | Official CY 2027 cadastral dwelling stock (`420.0k` Zahodna, `440.0k` Vzhodna = `860.0k` total) evaluated for CY 2027 from archives closed `2026-12-31` vs partial municipal subsets | Official 2027 cadastral dwelling frame (`860.0k` dwellings across Slovenia's 2 Eurostat NUTS-2 cohesion treasuries) closed `2026-12-31` | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 1 |
| SF2 | Statutory 3-factor multiplicative equalization identity and physical units | Exact formula `Eligible_k = D_k * (PrimaryShare/100) * (ActiveOcc/100)`; `Liability_EUR_M = Eligible_k * Entitlement_EUR / 1000` vs additive or unadjusted approximations | Exact 3-factor multiplicative demographic-fiscal formula yielding undiscounted CY 2027 liability in EUR millions per treasury | Filed verbatim in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF3 | Appropriation ceiling tier boundary inclusivity | Strict `>` vs left-inclusive intervals (`Tier I < 205`, `Tier II 205 to <235`, `Tier III 235 to <265`, `Tier IV >= 265` EUR M) | Left-inclusive intervals (`min_margin = EUR 7.25M` from nearest boundary across all 1,728 combinations, so boundary convention cannot flip the call) | Filed in statutory_appropriation_bands_2027.json and `same call` |
| SF4 | Exact primary-key replay duplicates and mixed date strings | Keep raw rows vs exact primary-key deduplication and format-aware parsing of ISO `YYYY-MM-DD` and Slovenian `DD.MM.YYYY` dates | Deduplicate exact primary keys (`record_id`, `audit_id`, `block_id`, `reading_id`) and parse both ISO and `DD.MM.YYYY` dates without dropping valid records | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 3 |
| SF5 | Step 1 primary-residence classification target | 2024-2025 historical audit average or year-trend extrapolation vs 2026 habitual primary-residence share estimated from 2026 signs-of-life records | 2026 treasury primary-residence share `100% - P_2026(non_resident in treasury)` accounting for filing-channel proxy rotation and 2026 prior shift | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF6 | Step 2 household entitlement unit of eligibility | Block-average threshold plug-in `I(Xbar_b < 35,000)` vs individual-household statutory eligibility `EUR 1,650 * P(X_i < 35,000)` recovered from multi-scale GDPR building-block variance scaling | Expected annual grant per individual resident household (`EUR 1,650` if individual household equivalized net income `< EUR 35,000`, else `EUR 0`) | Filed verbatim in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 and statutory_appropriation_bands_2027.json |
| SF7 | Step 3 active dwelling occupancy regime definition | Arbitrary clustering/nonzero threshold vs higher-consumption occupied regime across the three independent municipal utility systems (`WATER_SUPPLY`, `DISTRICT_HEATING`, `ELECTRIC_GRID`) | Proportion of registered dwellings in the higher-consumption occupied regime across the three independent utility systems, pinned by rank-2 conditional independence | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF8 | Unrelated Slovenian statistical releases in archive | Include vineyard census, industrial producer prices, or public library circulation as covariates vs exclude | Excluded: housing equalization reserve tiers rest solely on the dwelling frame, residency/signs-of-life, household income block survey, and municipal utility meter archives | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 1 |
| SF9 | Estimator choice inside each step's well-specified family | QDA/LDA/10%-shrunk/Saerens/BBSE/probit/MLLS/histogram (S1); het-MLE/REML/IRWLS/OLS-WLS-Huber-MAD-IQR/Empirical-Bayes/split-size/t30/Gram-Charlier (S2); 5-16 bin npEM/SVD B=6,8/reflected-KDE npEM/rank-tanh 3rd cross-moment/Lazarsfeld q50 (S3) | All `1,728` combinations across 12 variants per step assign `Zahodna -> Tier III` and `Vzhodna -> Tier II` | `same call` (`0/1,728` flips, `min_margin = EUR 7.24M`) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory appropriation ceiling schedule (EUR M) | Tier I `< 205.0`, Tier II `205.0 to <235.0`, Tier III `235.0 to <265.0`, Tier IV `>= 265.0` (caps `205 / 235 / 265 / 305`) | statutory_appropriation_bands_2027.json + Parliamentary_Resolution_2027_Housing_Equalization.pdf |
| Official 2027 NUTS-2 dwelling stock (`D_r`) | `Zahodna Slovenija 420.0k`, `Vzhodna Slovenija 440.0k` (national `860.0k`) | cadastral_dwelling_frame_2027.xlsx |
| Individual household statutory grant rule | `EUR 1,650` per year if individual household equivalized net income `< EUR 35,000`, else `EUR 0` | Parliamentary_Resolution_2027_Housing_Equalization.pdf + statutory_appropriation_bands_2027.json |
| Step 1 habitual primary-residence share (`S1_v01_arm_gauss_em`) | `Zahodna 95.91%`, `Vzhodna 77.83%` (12-variant spreads `<= 0.60 pp`) | e_uprava_signs_of_life_2026.csv + field_residency_audits_2024.csv + field_residency_audits_2025.csv |
| Step 2 change-of-support annual household entitlement (`S2_v01_cos_het_mle`) | `Zahodna EUR 687.01/hh`, `Vzhodna EUR 1,069.50/hh` | household_income_survey_blocks_2026.tsv (measured 12-variant spread <= EUR 10/hh) |
| Step 3 distribution-free three-view active occupancy (`S3_v01_np3v_bin8_em`) | `Zahodna 91.25%`, `Vzhodna 60.84%` (12-variant spreads `<= 2.5 pp`) | municipal_utility_meters_2026.csv + municipal_meter_registry_2026.sqlite |

Variant battery: 36 variants of every modelled transport (12 Step-1 channel-stratified prior-shift deconvolution estimators, 12 Step-2 multi-scale change-of-support estimators, 12 Step-3 distribution-free three-view mixture estimators; 1,728 full combinations) run blindly, filing the same statutory reserve tiers under every variant (`0/1,728` flips, `min_margin = EUR 7.24M`).

## Tried and rejected

- `ag_task2 v1` (Landesamt Steiermark-Nord, Austria EUR build, 2026-12-04): retired before platform runs and redesigned under the 2026-12-07 v6 independent-steps doctrine.
- `ag_task2 v2` (Finland EUR 300M grant allocation, 2026-12-11): rejected on platform Domains Fit as formulaic grant-tier allocation and retired under 2026-12-11 closed strategies.
- `ag_task2 v3` (Denmark JILRO labour register, 2026-12-12): tested on platform Response 1 (`49m`, `188` resources, `runs/v3_run1.md`) and not stumped (`0/3` stumps).
- `ag_task2 v4` (Estonia EMPDRO dwelling register, 2026-12-13): tested on platform Response 1 (`45m`, `222` resources, `runs/v4_run1.md`) and not stumped (`0/3` stumps).
- `ag_task2 v5` (Slovenia 4-step multiplicative `17.5 x 4`, 2026-12-13): tested on platform Response 1 (`2h 12m`, `219` resources, `runs/v5_run1.md`): stumped on main recommendation (both tiers wrong) and Step 1 `PrimaryShare` (`-13.0 / +9.5 pp` via discriminative `audit_year` trend extrapolation), but cracked Steps 2-4 (`~66/100`). Rebuilt into `ag_task2 v6` (`25 / 25 / 25` -> `35/100 < 40%` bar on any 2 hard steps missed), keeping proven frontier-killer Step 1 and introducing two 100% off-closed-list deep mathematical stumps (`support_effect` GDPR building-block change-of-support + `nonparametric_three_view_spectral_mixture_deconvolution` unlabelled skewed 3-utility spectral deconvolution).

## Template check

- `combination_structure`: `entity_or_schema_conformance_audit` (0 other builds in repo; strictly distinct from retired `additive_channels_vs_unit_threshold` and from the last 3 draws `task6`, `task22`, `ag_task13`).
- `deliverables`: `slovenia_2027_housing_equalization_model.xlsx` (5 domain-native tabs with BarChart) + `slovenia_2027_equalization_filing.json` (parliamentary budget entry manifest).
- `lessons`: `nonparametric_three_view_spectral_mixture_deconvolution` (0 uses across all 54 cards), `support_effect` (0 approved/submitted/RUNS, certified open in `skeleton.py open`), `proxy_link_differs_by_arm` (0 approved/submitted/RUNS, proven 2h 12m frontier killer from v5) — 0 of 55 closed strategies OS-01..OS-55.

## Pre-ship check

- **Core proof (`generator/core.py`):** `CORE PASS level 5` (`35/35` checks, `SEED=9421`, `0/1,728` flips, `min_margin = EUR 7.25M`, `18/18` attacks stumped; any 2 hard steps lost = `35/100 < 40%`; reflex/rigorous/cutoff/generous = `10/100`; every coded one-fact catch check keeps `0%` of its step).
- **Stage 3 build & independent verification (`generator/make.py`):** Byte-identical pack rebuild PASS (`12` multi-format files across `6` formats, `target.zip` SHA256 `38e18dbe39fba075`, MD5 `1df4a88b5152920480378a7fbc3d62c4`); `checks.py` PASS (`SF1-SF9`, all continuous columns strictly unimodal, 46 LibreOffice Calc-cached formulas with `0` errors, JSON+XLSX reconciled, distractor-deletion invariance, `0` em/en dashes); `verify.py` PASS (zero-shared-code recomputation from `target.zip`); visual inspection of 1-page Resolution PDF and all 5 golden Excel sheets PASS.
- **Stage 4 isolated `leak-reader` (Pass 2, `a452fdb606bfd12685c64499e4121c2f`):** `Verdict: CLEAR` on `/tmp/leak-ag_task2-v6-pass2/` (`0` mechanical leaks in `leak.py --asof 2026-12-31`, all 13 `REVIEW` lines explicitly ruled `harmless`, zero method/mechanism/distractor/cleaning announcements, chronology clean `<= 2026-12-31`).
- **Stage 4 isolated `determinism-judge-pre` (Holistic Audit v6 Determinism mode, `7ae76987c5edd0aa7987eb43b0188b6a`):** `Verdict: DETERMINISTIC`, `Disposition: APPROVE`, `Must-fix list: none` (`42/42` deciding figures and diagnostic controls independently reproduced in `python3 -I` from `target.zip`; `22` adversarial forks tested with `0` tier flips; `19/19` Gate B vocabulary grounded; `0` Rule 8 boilerplate hits). Subsequent formatting-only alignment of `Alternative Answers / Paths` headings in `submission.md` (`24b3ffd5` -> `be0d2a63`) changed zero numbers, bands, or decisions and passed `steps_block_check.py` + `figures_check.py`.
- **Fingerprint, anti-template, container, and full gate sweep (`gates.py ag_task2 --full`):** `0 FAIL` across all 16 gates (`precut` 102/102 `0 FAIL 0 WARN`, `effort` PASS, `tells` PASS, `voice` PASS `0/9` signals, `figures` PASS `221/221`, `stump` PASS, `steps` PASS, `containers` PASS `0 FAIL 0 WARN`, `surface` PASS `0/8` tells, `template` PASS `0 BLOCK 0 WARN`, `checks` PASS, `verify` PASS, `rebuild` PASS, `cut` PASS; only benign `heart` WARN `repeat.deliverables` and `leak` REVIEW cleared by `Verdict: CLEAR`).

