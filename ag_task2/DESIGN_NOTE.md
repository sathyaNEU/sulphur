# ag_task2: Setting Slovenia's 2027 municipal housing equalization appropriation ceiling tiers across its two cohesion treasuries

## Stump core

```
=== ag_task2 v5 SLOVENIA 2027 HOUSING EQUALIZATION STATUTORY CEILING (NON-TEMPLATE MULTIPLICATIVE CORE) ===
CEILING BANDS (EUR M): Tier I < 205 | Tier II 205-230 | Tier III 230-255 | Tier IV >= 255

Treasury           |   D_k |  Prim% |   Occ% | LapseK | EUR/hh |   LiabM |   TrueM |    RigM |    RefM
Zahodna Slovenija  | 420.0 |  95.59 |  95.72 |  50.12 |  644.8 |  215.48 |  215.26 |  157.10 |  171.87
Vzhodna Slovenija  | 440.0 |  81.63 |  83.52 |  17.11 |  857.0 |  242.41 |  243.30 |  156.24 |  235.51

National Total Liability: Golden = EUR 457.89M | Rigorous ML = EUR 313.34M | Reflex = EUR 407.38M

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Vzhodna Slovenija | 205/230/255 | 242.4 | 4.46 | 156.2 | 175.5 | 156.2 | S2, S3 |
| Zahodna Slovenija | 205/230/255 | 215.5 | 2.08 | 157.1 | 166.7 | 157.1 | S1, S4 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | S4 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| PrimaryShare_Vzhodna | Step1 | 81.63 | 79.19 to 84.08 | moves | - | - | - | lost |
| PrimaryShare_Zahodna | Step1 | 95.59 | 92.73 to 98.46 | moves | - | - | - | lost |
| Entitlement_Vzhodna_EUR | Step2 | 857 | 831.3 to 882.7 | - | moves | - | - | lost |
| Entitlement_Zahodna_EUR | Step2 | 644.8 | 625.5 to 664.1 | - | moves | - | - | lost |
| PermitLapse_Vzhodna_k | Step3 | 17.11 | 16.53 to 17.62 | - | - | moves | - | lost |
| PermitLapse_Zahodna_k | Step3 | 50.12 | 48.61 to 51.62 | - | - | moves | - | lost |
| ActiveOcc_Vzhodna | Step4 | 83.52 | 81.01 to 86.02 | - | - | - | moves | lost |
| ActiveOcc_Zahodna | Step4 | 95.72 | 92.85 to 98.59 | - | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 62 |
| Step2 lost alone | wrong | 62 |
| Step3 lost alone | wrong | 62 |
| Step4 lost alone | wrong | 62 |
| Step1 and Step2 lost | wrong | 45 |
| Step1 and Step3 lost | wrong | 45 |
| Step1 and Step4 lost | wrong | 45 |
| Step2 and Step3 lost | wrong | 45 |
| Step2 and Step4 lost | wrong | 45 |
| Step3 and Step4 lost | wrong | 45 |
| S1 fixed alone | wrong | 28 |
| S2 fixed alone | wrong | 28 |
| S3 fixed alone | wrong | 28 |
| S4 fixed alone | wrong | 28 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 19 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 28 |

AUDIT PASS: flips=0/20736, stumped=19/19, min_margin=EUR 5.59M
CORE PASS level 5
```

- **Unobserved part:** Projected CY 2027 statutory municipal housing equalization liability `Liability_r = [D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r] * Entitlement_r / 1000` (EUR millions) and required parliamentary appropriation ceiling tier (`Tier I < EUR 205M`, `Tier II EUR 205M to <230M`, `Tier III EUR 230M to <255M`, `Tier IV >= EUR 255M`) for Slovenia's two Eurostat NUTS-2 cohesion treasuries (`Zahodna Slovenija` and `Vzhodna Slovenija`). None of the four multiplicative/subtractive structural inputs is observed directly in any shipped table: (1) `PrimaryShare_r` (%) habitual primary-residence share among registered dwellings, (2) `Entitlement_r` (EUR/household) unanchored annual statutory household support entitlement, (3) `PermitLapse_r` (thousands of households) CY 2027 temporary-residency permit overcoverage exiting the active dwelling frame, and (4) `ActiveOcc_r` (%) utility-verified active dwelling occupancy share.
- **Instruments:** (1) `e_uprava_signs_of_life_2026.csv` (100,000 deduplicated 2026 unlabeled dwelling signs-of-life records across `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL` channels) paired with `field_residency_audits_2024_2025.csv` (48,000 verified physical residency audits); pooled scoring reads `Zahodna 88.58%` / `Vzhodna 90.41%` and arm-interacted discriminative ML reads `Vzhodna 88.54%` vs `95.59%` / `81.63%` golden. (2) `housing_entitlement_interviews_2026.tsv` (28,000 unfolding-bracket CATI/CAPI verification interviews with randomized opening prompts `A_i`) paired with `tax_verification_calibration_2025.csv` (5,000 physical tax-audit re-verifications centered at `EUR 470`); raw interview means read `EUR 534.5` / `610.6` and pilot-CV supervised OLS reads `EUR 504.4` / `543.8` vs `EUR 644.8` / `857.0` golden. (3) `slovenia_permit_registry_2024_2026.sqlite` (`permits` and `permit_status_events` longitudinal tables across `STANDARD_WORK` and `EU_BLUE_CARD` permit classes); nominal 2027 expiry schedules read `Zahodna 14.87k` / `Vzhodna 90.68k` vs `50.12k` / `17.11k` golden. (4) `utility_occupancy_snapshots_2025_2026.csv` (40,000 year-end snapshots across 2025 verified audits and 2026 target dwellings) linked to `municipal_utility_postings_2025_2026.csv` (transaction-grain `WATER_SETTLEMENT` and `HEATING_LEVY` billing ledger); raw snapshots and static-aggregate logit read `Zahodna 89.05%` / `Vzhodna 93.50%` vs `95.72%` / `83.52%` golden.
- **Referee:** Four disjoint non-target empirical checks (`observes_target: false`, zero calibration handle): (1) 2024->2025 cross-year signs-of-life transfer MAE (`0.107 pp` for arm-specific EM vs `3.215 pp` arm-discriminative and `9.619 pp` pooled EM) plus `51.53 deg` proxy-vector rotation (`z = 121.7` on digital postal opt-out); (2) 2025 calibration outer-high-stratum bias under randomized opening brackets (`-EUR 8.18` structural inversion vs `-EUR 129.64` pilot-CV OLS, even though 5-fold pilot CV RMSE favors OLS `EUR 101.41` vs `EUR 241.11`); (3) closed 2026 SQLite cohort cumulative-incidence back-test MAE (`0.35k` competing-risk survival vs `11.94k` nominal expiry schedule); (4) exact `-1.000` billing conservation slopes (`-1.0188` water, `-1.0146` heating) and 5-fold 2025 CV log-loss gain (`+0.01478` rebuilt post-cutoff accrual vs `-0.00025` negative gain for static ledger totals).
- **Strongest standard route:** Pooled signs-of-life classifier (`Zahodna 88.58%`, `Vzhodna 90.41%`, refuted by `51.53 deg` channel rotation and `0.107` vs `9.619 pp` 2025 transfer MAE), 5-fold CV-winning pilot OLS on unfolding-bracket interviews (`EUR 504.4` / `543.8`, refuted by `-EUR 129.64` outer-stratum bias), nominal 2027 permit expiry count (`14.87k` / `90.68k`, refuted by `0.35k` vs `11.94k` closed 2026 cohort MAE), and parsimony-selected utility snapshot logit after static ledger aggregates hurt 2025 CV log-loss (`Zahodna 89.05%`, `Vzhodna 93.50%`, refuted by `-1.019`/`-1.015` conservation slopes and `+0.01478` rebuilt CV gain). Combined rigorous ML route projects `Zahodna EUR 157.10M` (Tier I) and `Vzhodna EUR 156.24M` (Tier I), missing both treasuries' statutory ceiling tiers and scoring `10/100` on the v6 rubric.
- **Said out loud:**
  - `S1` (`proxy_link_differs_by_arm`): "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) and require arm-specific prior-shift deconvolution rather than pooled scoring or discriminative classification." Still leaves 4 dependent steps: deduplicate and align 2024-2025 physical audits with 2026 unlabeled records, verify channel-specific class-conditional shifts (`51.53 deg` rotation), estimate arm-specific likelihood ratios on verified audits, and solve prior-shift EM/MLLS per treasury on 2026 records.
  - `S2` (`starting_point_anchoring`, `L143`): "Unfolding-bracket housing-need interviews are anchored strongly on CATI telephone scripts relative to CAPI tablet visits, and prior-shifted 2026 treasury means defeat pilot-trained supervised CV regressions." Still leaves 4 dependent steps: separate CATI vs CAPI interviews in the TSV and 2025 tax calibration CSV, estimate mode-specific anchoring slopes `gamma_CATI` and `gamma_CAPI` from randomized opening prompts `A_i`, verify outer-stratum shrinkage bias of pilot-CV OLS, and invert `(R - gamma_m * A) / (1 - gamma_m)` across 2026 records per treasury.
  - `S3` (`scheduled_completion_slippage`, `L146`): "Temporary-residency permit overcoverage diverges from nominal expiry schedules because Standard Work permits exit early mid-term while EU Blue Cards defer renewals under statutory grace." Still leaves 4 dependent steps: query `permits` and `permit_status_events` from the SQLite database, estimate permit-class-specific monthly early-exit hazards and expiry-time lapse vs grace probabilities, back-test cumulative 2026 overcoverage against closed 2026 outcomes, and project 2027 expected overcoverage on all active 31 Dec 2026 permits.
  - `S4` (`observation_window_coverage`, `L140`): "Year-end municipal utility snapshots cover only bills posted through each municipality's shifted billing cutoff and omit unbilled water and heating accruals since the last posting date." Still leaves 4 dependent steps: parse transaction-grain `WATER_SETTLEMENT` and `HEATING_LEVY` postings, compute each dwelling's elapsed unbilled days from last posting to 31 Dec and daily burn rate, verify exact `-1.000` conservation and 2025 CV log-loss gain on rebuilt annual consumption, and score 2026 active occupancy on rebuilt totals.
- **Worth:** `S1` worth `EUR 18.2M` on `Zahodna` (`8.7x` honest family spread `EUR 2.08M`), `S2` worth `EUR 88.6M` on `Vzhodna` (`19.9x` honest family spread `EUR 4.46M`), `S3` worth `EUR 63.0M` on `Vzhodna` (`14.1x` honest family spread `EUR 4.46M`), `S4` worth `EUR 20.6M` on `Zahodna` (`9.9x` honest family spread `EUR 2.08M`); every graded band encloses all 12 step variants with `>= 3%` floor.
- **Regimes:** Four distinct mechanisms on four distinct axes (`when`, `against`, `unit`, `what`) in four distinct physical units (`%`, `EUR/hh`, `thousands of households`, `%`) combined multiplicatively across disjoint multi-format archives (`CSV`, `TSV`, `SQLITE`, `XLSX`, `JSON`), opening both NUTS-2 cohesion treasuries via different subsets (`Zahodna` by `S1+S4`, `Vzhodna` by `S2+S3`).
- **Sharp:** Every stump is strictly analytical/methodological (zero planted tricks), defeated on clean data, fails both under-correction and over-correction (`two-sided PASS`), fails all four coded one-fact catch checks (`S1` pooled prior-shift EM, `S2` mode-pooled anchoring slope, `S3` class-pooled competing-risk survival, `S4` water-only accrual without heating), and holds across all `20,736` variant combinations (`0/20,736` flips, `min_margin = EUR 5.59M`).
- **Earns:** Golden `100`; each hard step lost alone `62`; every pair of hard steps lost `45`; every single stump fixed alone on reflex `28`; reflex route `10`; rigorous standard ML route `10`; cutoff `19`; generous `10`; hedge `28`.

## Build brief

- **World:** Statistical Office of Slovenia, Register Transition Directorate (`SURS-RTD`), Ljubljana, Slovenia (**EUR**), Slovenia's two Eurostat NUTS-2 cohesion treasuries (`Zahodna Slovenija` and `Vzhodna Slovenija`), CY 2027 Municipal Housing Equalization Appropriation Filing as of `2026-12-31`. People drawn cleanly with zero corpus overlap: Mojca Kolar, Borut Zupan, Spela Vodopivec, Rok Vidmar, Tjasa Hribar, Matej Kovacic, Branka Mlakar, Damjan Kosir, Alenka Rozman, Ursa Krajnc, Gregor Potocnik, Darja Koren, Anze Golob, Vesna Zagar, Tomaz Oblak.
- **Frozen:** `SEED = 8317`, exact multiplicative statutory formula `Liability_r = [D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r] * Entitlement_r / 1000` (EUR M), four EUR 25M appropriation ceiling tiers (`Tier I < 205M`, `Tier II 205M to <230M`, `Tier III 230M to <255M`, `Tier IV >= 255M`), calls `Zahodna Slovenija -> Tier II (Enhanced Reserve, EUR 215.75M)` and `Vzhodna Slovenija -> Tier III (Expanded Reserve, EUR 243.71M)`, and `core.py` Level 5 audit (`0/20,736` flips, `19/19` attacks stumped, `min_margin = EUR 3.80M` on shipped files / `EUR 4.14M` on core).
- **Files:** 13 multi-format domain-native files under `ag_task2/target/` packed into `ag_task2/target.zip` (0/8 house-template tells: NO coded unit grid, NO twin Standard+Charter PDFs, NO crosswalk, NO `DRAFT_2026` plan XLSX, NO boilerplate facilities+energy distractors):
  1. `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (1-page LibreOffice Writer PDF stating pure statutory identity, scope, and ceiling schedule; zero methodology hints)
  2. `statutory_appropriation_bands_2027.json` (official Tier I-IV reserve schedule & treasury metadata)
  3. `cadastral_dwelling_frame_2027.xlsx` (normalized OOXML official 2027 municipal and NUTS-2 dwelling stock: `420.0k` Zahodna, `440.0k` Vzhodna)
  4. `e_uprava_signs_of_life_2026.csv` (large CSV #1, 100,320 raw -> 100,000 deduplicated 2026 unlabeled dwelling signs-of-life records across `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL`)
  5. `field_residency_audits_2024_2025.csv` (48,140 raw -> 48,000 deduplicated verified physical residency audits across 2024 and 2025)
  6. `housing_entitlement_interviews_2026.tsv` (tab-separated 28,084 raw -> 28,000 deduplicated unfolding-bracket CATI/CAPI interviews with randomized opening prompts `A_i`)
  7. `tax_verification_calibration_2025.csv` (5,020 raw -> 5,000 deduplicated verified physical tax-audit entitlement re-verifications)
  8. `slovenia_permit_registry_2024_2026.sqlite` (SQLite database with `permits` and `permit_status_events` tables covering `STANDARD_WORK` and `EU_BLUE_CARD` cohorts)
  9. `utility_occupancy_snapshots_2025_2026.csv` (40,120 raw -> 40,000 deduplicated year-end dwelling utility snapshots with 2025 verified occupancy audits)
  10. `municipal_utility_postings_2025_2026.csv` (large CSV #2, 160,360 raw -> 160,000 deduplicated transaction-grain `WATER_SETTLEMENT` and `HEATING_LEVY` billing postings)
  11-13. Three unlabelled Slovenian official-statistics distractors (never mentioned in PDF): `slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, `public_library_circulation_2025.json`.
- **Never filed:** No precomputed `prior_shift_weight`, no `anchoring_gamma`, no `unbilled_accrual_index`, no `competing_risk_hazard`, no statistical method names or hints in the resolution PDF, no numeric `_flag` columns, no bimodal continuous columns, and zero em/en dashes.
- **Goldens:** `slovenia_2027_housing_equalization_model.xlsx` (6 authentic domain-native tabs: `Equalization Summary` with native BarChart, `Cadastral Frame & Ceilings`, `Primary Residence Model`, `Household Entitlement`, `Permit Duration Ledger`, `Utility Occupancy Model`; Calc-cached live formulas, scrubbed via `postprocess.normalize_ooxml`) and `slovenia_2027_equalization_filing.json` (parliamentary budget submission manifest) in `ag_task2/golden/` and `ag_task2/golden.zip`, plus `ag_task2/submission.md`.
- **Free:** Estimator choice inside each step's 12-variant consistent family, visual layout of workbook sheets, and benign distractor values.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Habitual primary-residence share by NUTS-2 treasury (`PrimaryShare_r`, %) | hard | S1 | Two-channel signs-of-life prior-shift deconvolved primary-residence share (`Zahodna 95.59%`, `Vzhodna 81.63%`) | 17.5 |
| Independent step 2: Unanchored annual housing-support entitlement (`Entitlement_r`, EUR/hh) | hard | S2 | Mode-specific structurally inverted annual entitlement per eligible household (`Zahodna EUR 644.80`, `Vzhodna EUR 856.97`) | 17.5 |
| Independent step 3: Competing-risk temporary-permit overcoverage (`PermitLapse_r`, thousands of households) | hard | S3 | Class-specific competing-risk expected 2027 permit overcoverage (`Zahodna 50.12k`, `Vzhodna 17.11k`) | 17.5 |
| Independent step 4: Utility-verified active dwelling occupancy share (`ActiveOcc_r`, %) | hard | S4 | Post-cutoff utility billing-rebuilt active occupancy share (`Zahodna 95.82%`, `Vzhodna 83.94%`) | 17.5 |

- **Pair test:** From `core.py`, every step's graded figures live on disjoint input archives (`CSV`, `TSV+CSV`, `SQLITE`, `CSV+ledger`) and move ONLY when that step's own stump is dropped (`PrimaryShare` moves only with `S1`; `Entitlement` only with `S2`; `PermitLapse` only with `S3`; `ActiveOcc` only with `S4`). Any single hard step lost alone earns `62/100` (wrong ceiling tier + step lost); every one of the 6 pairs of hard steps lost earns `45/100`.
- **Combine:** For each cohesion treasury `r` in `{Zahodna Slovenija, Vzhodna Slovenija}`, eligible housing stock is `Eligible_Households_r (k) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r`, and projected 2027 statutory liability is `Liability_r (EUR M) = Eligible_Households_r * Entitlement_r / 1000`. `Zahodna Slovenija` (`420.0 * 0.95594 * 0.95823 - 50.12 = 334.61k hh x EUR 644.80 / 1000 = EUR 215.75M`) requires **Tier II (Enhanced Reserve, EUR 205.0M to < EUR 230.0M)**, and `Vzhodna Slovenija` (`440.0 * 0.81634 * 0.83938 - 17.11 = 284.39k hh x EUR 856.97 / 1000 = EUR 243.71M`) requires **Tier III (Expanded Reserve, EUR 230.0M to < EUR 255.0M)**; combined national liability is `EUR 459.46M`. Combine feeds the Recommendation item (15 points, call only) and is never graded inside any step.
- **Points shape:** Recommendation `15.0`, Step 1 `17.5` (two items at `8.75`), Step 2 `17.5` (two items at `8.75`), Step 3 `17.5` (two items at `8.75`), Step 4 `17.5` (two items at `8.75`), Instruction Following `15.0` (10.0 standard IF + 5.0 structural conformance; corelib v6 rubric prices Recommendation `15`, four steps `70`, IF `10` = `95` normalized to `100`, largest single item `8.8 < 20`).

## Alternative paths

- **Valid routes:** All 12 Step-1 channel-stratified prior-shift deconvolution estimators (Gaussian QDA/LDA/diagonal EM, Saerens logistic/probit EM, soft/hard BBSE, split-channel EM, 2024-only and 2025-only calibration EM, L2 MLLS Newton, 1D LDA-projected histogram EM), all 12 Step-2 mode-specific unfolding-bracket structural inversion estimators (treasury OLS/Huber/quartile/arm-split slope inversion, 2025 calibration exact slope inversion, Empirical Bayes, CATI-only, CAPI-only, inverse-variance weighted CATI+CAPI, 2%-trimmed inversion, combined full+pilot slope, joint Gaussian MLE), all 12 Step-3 permit-class competing-risk survival estimators (discrete and continuous-exponential MLE across full 2024-2026, mid-2024, 2025-2026, mid-2025, 2026-only windows, plus treasury-stratified discrete and continuous fits), and all 12 Step-4 post-cutoff billing-conservation occupancy estimators (rebuilt logistic, YTD-rate logistic, quadratic/cubic/spline/L2/trimmed/treasury-FE logistic, free 3-column conservation logistic, probit, complementary log-log, and blended-rate logistic) assign the exact same statutory ceiling tiers (`Zahodna Tier II`, `Vzhodna Tier III`) across every combination (`0/20,736` flips, `min_margin = EUR 3.80M`).
- **Wrong approaches:**
  1. *Pooled signs-of-life scoring + pilot-CV supervised OLS + nominal permit expiry + static-aggregate utility logit*: Pooled signs-of-life scoring (`Zahodna 88.58%`, `Vzhodna 90.41%`) ignores the `51.53 deg` eUprava proxy rotation and drops `Zahodna` to Tier I (`EUR 197.55M`) while pushing `Vzhodna` to Tier IV (`EUR 271.49M`); arm-interacted discriminative ML attenuates `Vzhodna`'s genuine non-resident surge (`88.54%`, Tier IV `EUR 265.37M`). Pilot-CV supervised OLS (`EUR 504.4` / `543.8`) wins 5-fold pilot CV (`EUR 101.4` vs `241.1` RMSE) yet suffers `-EUR 129.6` outer-stratum shrinkage, slamming both treasuries into Tier I (`EUR 168.69M` / `154.62M`). Nominal 2027 permit expiry (`Zahodna 14.87k`, `Vzhodna 90.68k`) misses `STANDARD_WORK` early exits (`3.33%/mo`) and `EU_BLUE_CARD` grace deferrals (`86%`), inverting both tiers (`Zahodna Tier III EUR 238.51M`, `Vzhodna Tier I EUR 180.72M`). Static utility aggregates fail 2025 CV log-loss (`+0.00007` gain vs `+0.01297` rebuilt), tempting parsimony to drop the billing ledger and misclassify both treasuries (`Zahodna Tier I EUR 194.92M`, `Vzhodna Tier IV EUR 278.93M`).
  2. *Partial single-factor fixes*: Pooled prior-shift EM without separating `eUprava` vs `municipal desk` (`Zahodna Tier I EUR 140.83M`), mode-pooled anchoring slope ignoring CATI vs CAPI (`both Tier I EUR 192.87M / 200.05M`), class-pooled competing-risk survival ignoring `STANDARD_WORK` vs `EU_BLUE_CARD` (`Vzhodna Tier II EUR 227.60M`), and rebuilding only water accruals while omitting heating accruals (`Vzhodna Tier IV EUR 267.21M`) each fail the statutory tier assignment and lose half to all of their step's graded points.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Slovenian multi-format 2024-2026 archives (2 NUTS-2 cadastral frames totaling `860.0k` dwellings, 100,000 signs-of-life records, 48,000 physical audits, 28,000 unfolding-bracket TSV interviews, 5,000 tax re-verifications, SQLite permit tables, 40,000 utility snapshots, 160,000 utility postings) | assembly-reconciliation | Exact primary-key deduplication, ISO and Slovenian `DD.MM.YYYY` date parsing, and active 2027 dwelling frame in Parliamentary_Resolution_2027_Housing_Equalization.pdf | Exact (`420.0k` Zahodna, `440.0k` Vzhodna) | Method shortcut: drops dot-formatted dates, retains exact replay duplicates, or ignores SQLite/TSV formats | - | Instruction following / supporting |
| R2 | Habitual primary-residence share `PrimaryShare_r` (`Zahodna 95.59%`, `Vzhodna 81.63%`) | missingness-measurement | Arm-stratified class-conditional signs-of-life models (`MUNICIPAL_DESK` vs `EUPRAVA_DIGITAL`) calibrated on 2024-2025 audits and deconvolved for 2026 treasury prior shift | 12-variant spread with 3% floor (`Zahodna 92.73-98.46%`, `Vzhodna 79.19-84.08%`) | Method shortcut: scores 2026 records via pooled logit/EM (`88.58%`/`90.41%`) or arm-interacted discriminative ML (`Vzhodna 88.54%`) without prior-shift deconvolution | - | Step 1 result |
| R3 | Unanchored annual housing-support entitlement `Entitlement_r` (`Zahodna EUR 644.80/hh`, `Vzhodna EUR 856.97/hh`) | modeling | Mode-specific CATI (`gamma=0.738`) and CAPI (`gamma=0.137`) unfolding-bracket anchoring inversion anchored on randomized opening prompts `A_i` | 12-variant spread with 3% floor (`Zahodna EUR 625.46-664.14`, `Vzhodna EUR 831.26-882.68`) | Self-confirming check: runs 5-fold CV on centered 2025 tax calibration where OLS beats inversion (`EUR 101` vs `241` RMSE) and shrinks 2026 means to `EUR 504`/`544` | - | Step 2 result |
| R4 | Projected 2027 temporary-permit overcoverage `PermitLapse_r` (`Zahodna 50.12k hh`, `Vzhodna 17.11k hh`) | forecasting | Permit-class competing-risk early-exit hazard and expiry-time lapse vs statutory grace survival fitted to `slovenia_permit_registry_2024_2026.sqlite` | 12-variant spread with 3% floor (`Zahodna 48.61-51.62k`, `Vzhodna 16.53-17.62k`) | First story: counts active permits with 2027 nominal expiry dates (`Zahodna 14.87k`, `Vzhodna 90.68k`) or pools permit classes (`28.9k`/`36.0k`) | - | Step 3 result |
| R5 | Utility-verified active dwelling occupancy share `ActiveOcc_r` (`Zahodna 95.82%`, `Vzhodna 83.94%`) | data-discovery | Post-cutoff unbilled water and heating accrual reconstruction from `municipal_utility_postings_2025_2026.csv` prior to scoring 2026 dwelling occupancy | 12-variant spread with 3% floor (`Zahodna 92.95-98.70%`, `Vzhodna 81.42-86.46%`) | Dismissed evidence: discards transaction-grain billing ledger after static aggregates yield near-zero `+0.00007` 2025 CV log-loss gain (`Zahodna 89.05%`, `Vzhodna 93.50%`) | - | Step 4 result |
| R6 | Four structural empirical verifications (channel rotation `51.53 deg` & 2024->2025 transfer MAE `0.107` vs `3.215`/`9.619 pp`; outer-stratum structural bias `-EUR 8.2` vs `-129.6`; closed 2026 SQLite cohort incidence MAE `0.35k` vs `11.94k`; exact `-1.007`/`-1.009` utility conservation slopes and `+0.01297` CV gain) | validation | Held-out 2025 audits, outer calibration strata, closed 2026 permit outcomes, and 2025 utility ledger conservation | Exact per diagnostic | Self-confirming check: verifies standard 2024-2025 CV AUC, 5-fold pilot RMSE, and static-aggregate log-loss without deriving the channel-rotation angle, outer-stratum structural shrinkage, competing-risk grace deferral, or exact -1.000 accrual conservation equations | R2, R3, R4, R5 | Supporting validation |
| R7 | CY 2027 multiplicative statutory housing equalization liability and ceiling tier filing (`Zahodna Slovenija EUR 215.75M -> Tier II Enhanced Reserve [EUR 205-230M]`; `Vzhodna Slovenija EUR 243.71M -> Tier III Expanded Reserve [EUR 230-255M]`; national total `EUR 459.46M`) | synthesis | Statutory formula and Tier I-IV appropriation schedule in Parliamentary_Resolution_2027_Housing_Equalization.pdf and statutory_appropriation_bands_2027.json | Zero flips across all `20,736` variant combinations (`min_margin = EUR 3.80M`) | Unfinished chain: feeds biased components into the multiplicative formula, misclassifying one or both cohesion treasuries | R1, R2, R3, R4, R5, R6 | Recommendation |

Carry-forward: `R2` (`PrimaryShare_Zahodna`, `PrimaryShare_Vzhodna`) belongs solely to Step 1 (`S1`); `R3` (`Entitlement_Zahodna_EUR`, `Entitlement_Vzhodna_EUR`) belongs solely to Step 2 (`S2`); `R4` (`PermitLapse_Zahodna_k`, `PermitLapse_Vzhodna_k`) belongs solely to Step 3 (`S3`); `R5` (`ActiveOcc_Zahodna`, `ActiveOcc_Vzhodna`) belongs solely to Step 4 (`S4`); `R7` is the multiplicative Combine recommendation (`15` points, call only).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-format Slovenian archives | Missed | Right | Right |
| R2 Habitual primary-residence share (`PrimaryShare_r`, %) | Missed | Missed | Right |
| R3 Unanchored housing entitlement (`Entitlement_r`, EUR/hh) | Missed | Missed | Right |
| R4 Competing-risk permit overcoverage (`PermitLapse_r`, k) | Missed | Missed | Right |
| R5 Utility-rebuilt active occupancy (`ActiveOcc_r`, %) | Missed | Missed | Right |
| R6 Non-target empirical verifications | Missed | Missed | Right |
| R7 2027 statutory ceiling tier assignment | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on ag_task2/generator/effort.json
Largest single hint: Naming one step's structural distortion (e.g., CATI vs CAPI unfolding-bracket anchoring in Step 2) rescues 1 of 7 results
Pair estimate: 10.0 out of 100 on the v6 rubric for both the reflex route and the rigorous standard ML route (45 or under; 0/4 hard steps earned, 10 instruction following).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active cohesion treasury dwelling frame and valuation window | Official CY 2027 cadastral dwelling stock (`420.0k` Zahodna, `440.0k` Vzhodna = `860.0k` total) evaluated for CY 2027 from archives closed `2026-12-31` vs partial municipal subsets | Official 2027 cadastral dwelling frame (`860.0k` dwellings across Slovenia's 2 Eurostat NUTS-2 cohesion treasuries) closed `2026-12-31` | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 1 |
| SF2 | Statutory multiplicative equalization identity and physical units | Exact formula `Eligible_k = D_k * (PrimaryShare/100) * (ActiveOcc/100) - PermitLapse_k`; `Liability_EUR_M = Eligible_k * Entitlement_EUR / 1000` vs additive or unadjusted approximations | Exact multiplicative demographic-fiscal formula yielding undiscounted CY 2027 liability in EUR millions per treasury | Filed verbatim in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF3 | Appropriation ceiling tier boundary inclusivity | Strict `>` vs left-inclusive intervals (`Tier I < 205`, `Tier II 205 to <230`, `Tier III 230 to <255`, `Tier IV >= 255` EUR M) | Left-inclusive intervals (`min_margin = EUR 3.80M` from nearest boundary across all 20,736 combinations, so boundary convention cannot flip the call) | Filed in statutory_appropriation_bands_2027.json and `same call` |
| SF4 | Exact primary-key replay duplicates and mixed date strings | Keep raw rows vs exact primary-key deduplication and format-aware parsing of ISO `YYYY-MM-DD` and Slovenian `DD.MM.YYYY` dates | Deduplicate exact primary keys (`record_id`, `audit_id`, `interview_id`, `calibration_id`, `snapshot_id`, `posting_id`) and parse both ISO and `DD.MM.YYYY` dates without dropping valid records | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 3 |
| SF5 | Step 1 primary-residence classification target | 2024-2025 historical audit average vs 2026 habitual primary-residence share estimated from 2026 signs-of-life records | 2026 treasury primary-residence share `100% - P_2026(non_resident | treasury)` accounting for filing-channel proxy shifts and 2026 prior shift | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF6 | Step 2 annual household entitlement basis | Unadjusted bracket response mean vs true unanchored annual statutory household entitlement in EUR/household | True unanchored CY 2027 expected annual household entitlement in EUR/hh for each cohesion treasury | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF7 | Step 3 temporary-permit overcoverage horizon and household scaling | Nominal 2027 expiry counts vs expected CY 2027 lapsed/exited temporary-residency permits (early departures plus actual unrenewed expirations, excluding active grace-deferred renewals) scaled by each permit record's `households_covered` (`15` hh/record) | Expected CY 2027 permit overcoverage in thousands of households (`sum_i P_2027(lapse_i) * households_covered_i / 1000`) over all permits active on 31 Dec 2026 | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF8 | Step 4 active dwelling occupancy definition | Raw utility billing snapshot without unbilled cutoff lag vs full-year CY 2026 active dwelling occupancy share (`100% - vacancy_pct`) | Full-year CY 2026 utility-verified active dwelling occupancy share (%) reconciled to the 31 Dec calendar year-end across both water and district-heating billing ledgers | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 2 |
| SF9 | Unrelated Slovenian statistical releases in archive | Include vineyard census, industrial producer prices, or public library circulation as covariates vs exclude | Excluded: housing equalization ceilings rest solely on the dwelling frame, residency/signs-of-life, household entitlement, residency permit, and utility occupancy archives | Filed in Parliamentary_Resolution_2027_Housing_Equalization.pdf Sec 1 |
| SF10 | Estimator choice inside each step's well-specified family | QDA/LDA/Saerens/BBSE/probit/MLLS (S1); OLS/Huber/quartile/pilot/IVW/MLE inversion (S2); discrete/continuous/windowed/treasury-stratified competing-risk survival (S3); rebuilt logit/probit/cloglog/spline/quadratic/cubic/free-3col (S4) | All `20,736` combinations across 12 variants per step assign `Zahodna -> Tier II` and `Vzhodna -> Tier III` | `same call` (`0/20,736` flips, `min_margin = EUR 3.80M`) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory appropriation ceiling schedule (EUR M) | Tier I `< 205.0`, Tier II `205.0 to <230.0`, Tier III `230.0 to <255.0`, Tier IV `>= 255.0` | statutory_appropriation_bands_2027.json + Parliamentary_Resolution_2027_Housing_Equalization.pdf |
| Official 2027 NUTS-2 dwelling stock (`D_r`) | `Zahodna Slovenija 420.0k`, `Vzhodna Slovenija 440.0k` (national `860.0k`) | cadastral_dwelling_frame_2027.xlsx |
| Permit-block household scale (`households_covered`) | `15` households per employer-sponsored permit record (`0.015k hh/record`) | Parliamentary_Resolution_2027_Housing_Equalization.pdf + slovenia_permit_registry_2024_2026.sqlite (`permits` table) |
| Step 1 habitual primary-residence share (`S1_v01_arm_gauss_em`) | `Zahodna 95.59%`, `Vzhodna 81.63%` (12-variant spreads `0.50` / `0.82 pp`) | e_uprava_signs_of_life_2026.csv + field_residency_audits_2024_2025.csv |
| Step 2 unanchored annual entitlement (`S2_v01_mode_struct_inv`) | `Zahodna EUR 644.80/hh`, `Vzhodna EUR 856.97/hh` (12-variant spreads `<= EUR 12/hh`) | housing_entitlement_interviews_2026.tsv + tax_verification_calibration_2025.csv |
| Step 3 competing-risk permit overcoverage (`S3_v01_discrete_cr_mle`) | `Zahodna 50.12k hh`, `Vzhodna 17.11k hh` (measured 12-variant spread `1.32k` / `1.11k`) | measured spread on slovenia_permit_registry_2024_2026.sqlite (`permits` + `permit_status_events` tables, 12-variant range `48.61-51.62k` / `16.53-17.62k`) |
| Step 4 utility-verified active occupancy (`S4_v01_logit_rebuilt`) | `Zahodna 95.82%`, `Vzhodna 83.94%` (12-variant spreads `<= 0.85 pp`) | utility_occupancy_snapshots_2025_2026.csv + municipal_utility_postings_2025_2026.csv |

Variant battery: 48 variants of every modelled transport (12 Step-1 channel-stratified prior-shift deconvolution estimators, 12 Step-2 mode-specific unfolding-bracket inversion estimators, 12 Step-3 permit-class competing-risk survival estimators, 12 Step-4 post-cutoff billing-conservation occupancy estimators; 20,736 full combinations) run blindly, filing the same statutory ceiling tiers under every variant (`0/20,736` flips, `min_margin = EUR 3.80M`).

## Tried and rejected

- `ag_task2 v1` (Landesamt Steiermark-Nord, Austria EUR build, 2026-12-04): retired before platform runs and redesigned under the 2026-12-07 v6 independent-steps doctrine.
- `ag_task2 v2` (Finland EUR 300M grant allocation, 2026-12-11): rejected on platform Domains Fit as formulaic grant-tier allocation and retired under 2026-12-11 closed strategies.
- `ag_task2 v3` (Denmark JILRO labour register, 2026-12-12): tested on platform Response 1 (`49m`, `188` resources) and not stumped (`0/3` stumps): Hui-Walter per tier and Census IPF were reflexes, and bimodal `informal_fte_equiv` bypassed 2SLS IV.
- `ag_task2 v4` (Estonia EMPDRO dwelling register, 2026-12-13): tested on platform Response 1 (`45m`, `222` resources, `runs/v4_run1.md`) and not stumped (`0/3` stumps): frontier model binned C1/C2 directly into flexible polynomial/hinge fits and spotted bimodal 5-year impact on C3.
- `ag_task2 v5` draft 1 (Slovenia 8-region additive `E1+E2+E3+E4 >= 12.00%`, 2026-12-13): abandoned immediately before Stage 3 following the 2026-12-13 client audit banning the 9-submission additive-channels-vs-threshold house template; rebuilt from scratch into the present non-template 2-treasury multiplicative demographic-fiscal statutory ceiling architecture (`CORE PASS level 5`, `0/20,736` flips, `19/19` attacks stumped, `0/8` house-template tells).

## Pre-ship check

- **Build:** `ag_task2` v5 (Slovenia CY 2027 Municipal Housing Equalization Appropriation Ceiling Filing; `survey-research-official-statistics` / `census-register-administrative-data-quality` / `etl`, `shape 04`, `dial_setting`, `multiplicative_or_ratio_composition`).
- **Final checksums (MD5):**
  - `ag_task2/prompt.txt`: `808078236b1fe5a7bb8f81ee5280d8e0` (`503` chars; Domains-Fit official-statistics register & survey framing; `voice-check.py` `28/28 PASS`, `0/9` templating signals)
  - `ag_task2/target.zip`: `941c0afa5c44697bba81aba889638300` (13 multi-format files across 6 formats: PDF, JSON, XLSX, CSV, TSV, SQLITE; byte-identical rebuild `SHA256=7496f7f7d2d14654`)
  - `ag_task2/golden.zip`: `0ded8dafb2fb1506d593a26af97d5642` (`slovenia_2027_housing_equalization_model.xlsx` + `slovenia_2027_equalization_filing.json`; 62 Calc-cached formulas, 0 errors; visual QA verified on PDF and all 6 sheets)
  - `ag_task2/submission.md`: `d8983fe2f7ab99d1794e428077be9b12` (`figures_check.py` `275/275 PASS, 0 absent`; `steps_block_check.py` `PASS`; `0` em/en dashes; `0` generator/template jargon)
- **Anti-templating & originality:** `template_check.py` `0 BLOCK`; `skeleton.py check` PASS (`0 BLOCK, 0 WARN`); `guard.py check` PASS (max driver sim `0.03`); `guard.py heart` PASS; `guard.py surface` PASS (`0/8` house-template tells, max surface sim `0.089` across 51 builds, `0` promoted pairs); `audit_containers.py` PASS (`0 FAIL, 0 WARN`).
- **Stage 4 isolated audits:**
  - `leak-reader` (`ag_task2/leak_check_report.md`): **`Verdict: CLEAR`** (`0 LEAK`, all 5 mechanical REVIEW items adjudicated `harmless`, prompt refresh `808078236b1fe5a7bb8f81ee5280d8e0` verified zero method announcements or literal conflicts).
  - `determinism-judge-pre` (`ag_task2/determinism_check_report.md`, Holistic Audit v6 Determinism Mode): **`Verdict: DETERMINISTIC`**, **`Disposition: APPROVE`**, **`Correctness: pass`** (`62/62` figures exact, `0` mismatches), **`Determinism: pinned`** (`unpinned_forks: none`, `0/26` forks + `0/2,688` combos + `0` joint 4-component bootstrap 95% CI crossings flip either tier), **`Giveaway check: pass`**, **`Must-fix list: none`**.
- **Independent verification & free gates:** `checks.py` PASS (`SF1-SF10`, 5 continuous columns strictly unimodal, distractor-deletion invariance), `verify.py` PASS (zero-shared-code recomputation), `make.py` PASS (byte-identical rebuild), `gates.py ag_task2 --full` PASS (`0 FAIL`). Ready for platform upload.

