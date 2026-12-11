# Design Note -- ag_task2 (v2): Finnish Municipal Statistics and Register Office 2027 Equalization Register

## Draw

- **Task:** `ag_task2` (`v2`, redesigned from retired pre-platform `v1` Styria build under the 2026-12-07 v6 independent-steps doctrine)
- **Domain / Subdomain / Objective:** `survey-research-official-statistics` / `census-register-administrative-data-quality` / `etl`
- **World:** Finnish Municipal Statistics and Register Office (`FMSRO`), Finland (**EUR**), six regional statistical districts (`UUSI-HEL`, `PIRK-TAM`, `VARS-TUR`, `POHJ-OUL`, `KESK-JYV`, `LAPL-ROV`), as of `2026-12-31`, compiling the verified 2027 Active Employment Register and proportional allocation of Finland's **EUR 300.0 million** 2027 Municipal Register Equalization Fund.
- **Shape / Decision / Deliverables:** Shape `05` (`allocation-to-a-fixed-total`, `allocation-sensitivity`), `decision_type: allocation_to_total`, `weight: measurement`, deliverables `fmsro_2027_municipal_register_conformed.csv` and `fmsro_2027_register_allocation_model.xlsx`.
- **Source:** generated (deterministic seeded process simulation in `ag_task2/generator/core.py` and `pack.py` with Layer 1 administrative mess).
- **Depth level:** 5 (3 strictly independent all-hard steps on 3 zero-build open lessons across 3 distinct axes, 0/2,744 Cartesian flips, 12/12 ae23e84 PASS, composite falsification 10.33x rigorous / 17.85x direct).
- **Personas (`guard.py names --geo Finland --seed 202`):** Liisa Niskanen, Samu Ikonen, Jasmin Viitala, Tapani Salonen, Antti Liukkonen, Juhani Leinonen, Eveliina Savolainen, Anna Silvennoinen.
- **Three zero-build open lessons on three distinct axes:**
  1. **Step 1 (`who` -> `recorded_at_billing_location`):** Corporate Incomes Register payroll filings book multi-site employers at headquarters or centralized payroll bureau districts (`TILI-KESKUS` migrated 28% to `UUSI-HEL` in 2025), while establishment directories keep `CLOSED` legacy branches alongside `ACTIVE` head offices and branches whose headcount split follows nonlinear HQ concentration and active floor area calibrated on `site_workforce_reconciliation_2025_2026.csv` (opens `UUSI-HEL`).
  2. **Step 2 (`when` -> `survey_design_change`):** Quarterly micro-enterprise rotating-panel enumeration-area survey (`micro_labour_panel_survey_2024_2026.csv`, 28,800 segments) shifted in `2025-Q3` from `CAPI_4WK` to `WEB_FIRST_1WK` with strongly heterogeneous stratum mode drops (`METRO_CORE` 0.94 vs `REGIONAL_RURAL` 0.50) and steeper web rotation-group fatigue (`W1..W5` down to 0.70), bridged back to statutory Wave-1 `CAPI_4WK` via the 2025Q3-Q4 50/50 randomized parallel bridge (opens `POHJ-OUL`).
  3. **Step 3 (`against` -> `level_and_mix_from_two_sources`):** Complete Municipal Treasury aggregate headcount frame (`municipal_treasury_headcount_totals_2024_2026.csv`) paired with partial e-HR detailed sub-register (`public_hr_detailed_subregister_2024_2026.csv`) whose asynchronous onboarding coverage correlates in opposite directions with institution-group core-statutory shares (`VARS-TUR` Health/Edu 95% vs Utilities 14%; `PIRK-TAM` and `KESK-JYV` Utilities/Admin 94% vs Health/Edu 17%), creating severe Simpson coverage bias under unstratified regional pooling (opens `KESK-JYV`).
- **Golden Call:** Under `FMSRO-REG-2027` (`Total = E1 + E2 + E3` k FTE; `TIER_1_EXPANSION >= 120.0k`, `TIER_2_STANDARD 85.0k to < 120.0k`, `TIER_3_MAINTENANCE < 85.0k`; proportional split of EUR 300.00M):
  - **Tier 1 Expansion:** `PIRK-TAM` (`132.75k`, EUR 61.32M), `POHJ-OUL` (`129.59k`, EUR 59.86M), `KESK-JYV` (`128.23k`, EUR 59.24M)
  - **Tier 2 Standard:** `LAPL-ROV` (`102.33k`, EUR 47.27M), `UUSI-HEL` (`96.71k`, EUR 44.67M)
  - **Tier 3 Maintenance:** `VARS-TUR` (`59.82k`, EUR 27.63M)

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed Finnish corporate payroll, workplace directory, micro-enterprise survey, Treasury frame, and e-HR sub-register extracts | assembly-reconciliation | Step-by-Step | Exact dedup of replayed IDs, Finnish/ISO date standardization, pre-2025 legacy `FI-D1..D6` crosswalk, exclusion of `DRAFT_2026` schedules and 3 administrative distractors | Exact clean row counts and 6 active districts | method shortcut: leaves duplicate replays, legacy codes, or `DRAFT_2026` schedules in feed totals | - | `equalization_district_plan_2027.xlsx` and `district_code_crosswalk.csv` |
| R2 | Conformed 2027 corporate payroll physical-workplace active employment `E1` (k FTE) across all six districts | missingness-measurement | Step 1 (Ask 1) | Physical workplace FTE excluding `CLOSED` sites, using verified reconciliation shares where observed and calibrated HQ-share + branch-floor allocation for unverified multi-site firms | `UUSI-HEL` 45.42-48.89k; `VARS-TUR` 20.94-22.14k | method shortcut: books raw filing district (`UUSI-HEL` 123.7k) or splits multi-site payroll equally across all directory addresses (`UUSI-HEL` 27.7k, `VARS-TUR` 38.6k) | - | `incomes_register_payroll_2024_2026.csv`, `workplace_establishment_directory_2024_2026.csv`, `site_workforce_reconciliation_2025_2026.csv` |
| R3 | Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise household employment `E2` (k FTE) across all six districts | modeling | Step 2 (Ask 2) | 2026 four-quarter harmonized Wave-1 `CAPI_4WK` micro-enterprise rate times 2027 district household frame across both strata | `POHJ-OUL` 48.13-53.42k; `UUSI-HEL` 26.49-29.01k | method shortcut: uses raw 2026 `WEB_FIRST_1WK` survey rates (`POHJ-OUL` 23.0k) or one pooled national bridge scalar (`POHJ-OUL` 38.0k, `UUSI-HEL` 35.6k) | - | `micro_labour_panel_survey_2024_2026.csv` and `household_frame_2027.xlsx` |
| R4 | Two-source cell-stratified 2027 public core-statutory employment `E3` (k FTE) across all six districts | decomposition-attribution | Step 3 (Ask 3) | Complete 2026 Municipal Treasury `(district x institution_group)` headcount level times cell-stratified e-HR core-statutory share | `PIRK-TAM` 47.09-48.47k; `VARS-TUR` 18.89-20.99k | dismissed own evidence: sums raw partial e-HR core counts (`PIRK-TAM` 15.1k) or multiplies Treasury totals by unstratified regional pooled shares (`PIRK-TAM` 35.0k, `VARS-TUR` 30.5k) | - | `municipal_treasury_headcount_totals_2024_2026.csv` and `public_hr_detailed_subregister_2024_2026.csv` |
| R5 | Native-unit historical falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | Held-out 50% workplace-reconciliation firms (F1 site FTE RMSE), 2025Q3-Q4 parallel CAPI bridge cells across district x stratum (F2 per-1k rate RMSE), and 2026 newly onboarded e-HR agencies predicted from 2025 shares (F3 core pp RMSE) | Golden 1.00x vs >=8.24x rivals | self-confirming check: verifies raw register sums without testing held-out site reconciliation, parallel-run stratum-mode discrepancies, or newly onboarded institution shares | R2, R3, R4 | Held-out reconciliation firms, 2025Q3-Q4 parallel CAPI subsample, 2026 newly onboarded e-HR agencies |
| R6 | Conformed 2027 district active employment totals, EUR 300.0M proportional equalization fund allocations, and statutory three-tier grant classifications | synthesis | Recommendation | `Total = E1 + E2 + E3` k FTE; `Alloc_r = 300.0 * Total_r / sum Total`; inclusive `>= 120.0k` Tier 1 and `>= 85.0k` Tier 2 | Exact 3-tier classification across 2,744 variants (`min_margin = 7.574k`) | unfinished chain: sums biased blocks flipping `UUSI-HEL`, `POHJ-OUL`, `KESK-JYV`, and `PIRK-TAM` across statutory grant tiers | R2, R3, R4, R5 | `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`step1_key_k`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`step2_key_k`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`step3_key_k`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Step 1 | hard | S1 (`recorded_at_billing_location`) | R2: Corporate payroll physical-workplace active employment `E1` (`S1_UUSI_e1_k` 48.00k, `S1_VARS_e1_k` 21.51k) | 25.0 |
| Step 2 | hard | S2 (`survey_design_change`) | R3: Harmonized Wave-1 CAPI-equivalent micro-enterprise employment `E2` (`S2_POHJ_e2_k` 50.47k, `S2_UUSI_e2_k` 28.20k) | 25.0 |
| Step 3 | hard | S3 (`level_and_mix_from_two_sources`) | R4: Two-source cell-stratified public core-statutory employment `E3` (`S3_PIRK_e3_k` 47.81k, `S3_VARS_e3_k` 19.86k) | 25.0 |

- **Pair test:** Dropping S1 moves only R2 (`step1_key_k`); dropping S2 moves only R3 (`step2_key_k`); dropping S3 moves only R4 (`step3_key_k`); zero cross-step leakage across the 8-cell factorial lattice.
- **Combine:** `Total_r = E1_r + E2_r + E3_r` k FTE; `Alloc_r = 300.0 * Total_r / sum_k Total_k`; inclusive `>= 120.0k` Tier 1 Expansion (`PIRK-TAM`, `POHJ-OUL`, `KESK-JYV`), `85.0k to < 120.0k` Tier 2 Standard (`LAPL-ROV`, `UUSI-HEL`), `< 85.0k` Tier 3 Maintenance (`VARS-TUR`).
- **Points shape:** Recommendation 15.0, Step 1 25.0, Step 2 25.0, Step 3 25.0 (75.0 across 3 independent hard steps, largest single sub-criterion 12.5), Instruction Following 10.0; 1 hard step lost earns 60/100; 2 hard steps lost earn 35/100; reflex/rigorous/cutoff/generous/hedge earn 10/100.

## Effort test

| Result | Quick | Careful but hurried | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed Finnish register extracts | Missed | Right | Right | R01, R06 |
| R2 Corporate payroll physical-workplace E1 (k FTE) | Missed | Missed | Right | L13, L14, L39 |
| R3 Micro-enterprise survey redesign bridge E2 (k FTE) | Missed | Missed | Right | L11, L82, L17 |
| R4 Two-source stratified public core E3 (k FTE) | Missed | Missed | Right | L23, L21, L03 |
| R5 Native-unit falsification diagnostics F1-F3 | Missed | Missed | Right | L28 |
| R6 Conformed totals, EUR 300.0M split, and grant tiers | Missed | Missed | Right | L11 |

Measured by: `python3 .claude/skills/stumping/effort.py ag_task2` on `ag_task2/generator/effort.json` (generated at Stage 3 from `results.py`).
Largest single hint: Naming centralized billing re-attribution, Q3-2025 survey redesign mode-by-stratum bridging, or complete-frame x partial-subregister institution stratification rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the tier classifications missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).

## Stump core

Proved in `ag_task2/generator/core.py` (`SEED = 2021`, `CORE PASS level 5`, `AUDIT PASS`, `0/2,744` Cartesian flips across `14 x 14 x 14` blind variants, `12/12 ae23e84 PASS`, min golden margin `8.230k FTE`, min Cartesian margin `7.574k FTE`).
- **Unobserved part:** True physical-workplace headcount distribution of unverified multi-site corporate filers (Step 1), counterfactual Wave-1 `CAPI_4WK` micro-enterprise prevalence in 2026 after the `WEB_FIRST_1WK` redesign (Step 2), and core-statutory workforce share among non-onboarded public agencies in each `(district x institution_group)` cell (Step 3).
- **Instruments:** Stratified `site_workforce_reconciliation_2025_2026.csv` verified site counts (616 multi-site firms) and `workplace_establishment_directory_2024_2026.csv` active/closed status and floor area (Step 1); 2025Q3-Q4 50/50 randomized parallel `CAPI_4WK` vs `WEB_FIRST_1WK` bridge across strata and waves `W1..W5` (Step 2); 100% complete `municipal_treasury_headcount_totals_2024_2026.csv` crossed with partial `public_hr_detailed_subregister_2024_2026.csv` by institution group (Step 3).
- **Referee:** Out-of-sample held-out reconciliation firms (`F1` site FTE RMSE 3.44 vs 24.70 rigorous / 60.97 direct), 2025Q3-Q4 parallel CAPI ground-truth cells (`F2` per-1k rate RMSE 9.19 vs 49.61 rigorous / 60.22 direct), and 2026 newly onboarded agencies predicted from 2025 shares (`F3` core pp RMSE 1.59 vs 29.25 rigorous / 46.55 direct); composite 1.00x vs 10.33x rigorous / 17.85x direct.
- **Strongest standard route:** Splitting multi-site payroll equally across all directory addresses (S1), applying one pooled national 2025Q3-Q4 parallel-run bridge ratio across all strata and waves (S2), and multiplying complete regional Treasury totals by unstratified regional pooled e-HR core shares (S3) -> earns 10/100 on the v6 rubric and flips 4 districts (`UUSI-HEL`, `POHJ-OUL`, `KESK-JYV`, `PIRK-TAM`).
- **Said out loud:** Each stump's plain-English discovery still leaves 4 modeling steps unworked (`core.py` one-fact catch check passes on S1, S2, and S3).
- **Worth:** Dropping S1 alone moves `UUSI-HEL` by 20.3k FTE (10.2x family spread); dropping S2 alone moves `POHJ-OUL` by 12.5k FTE (6.0x family spread); dropping S3 alone moves `KESK-JYV` by 15.6k FTE (16.2x family spread).
- **Regimes:** Two-sided on all three steps (`direct` and `over` land on opposite sides of the 85k and 120k thresholds).
- **Sharp:** Minimum golden margin `8.230k FTE`, minimum Cartesian margin `7.574k FTE`, `0/2,744` flips across 14x14x14 blind variants, `0/6` perturbation flips.
- **Earns:** Golden 100; 1 hard step lost 60/60/60; 2 hard steps lost 35/35/35; reflex/rigorous/cutoff/generous/hedge 10.

## Alternative paths

- **Valid routes:** (1) Weighted/ridge fractional logit or nonparametric sector-x-branch-bin cell means with linear or sqrt active-branch floor weighting for Step 1 (`UUSI-HEL` 46.00-48.31k, `VARS-TUR` 21.45-21.64k); (2) Region-x-stratum Poisson, quasi-NB, WLS/Huber log-rate, or nonparametric 2025Q3-Q4 parallel-overlap cell-wave ratio bridge for Step 2 (`POHJ-OUL` 48.92-52.63k, `UUSI-HEL` 27.15-28.48k); (3) 3-year pooled cell ratio, unweighted/trimmed agency means, empirical Bayes, additive logistic GLM, or Horvitz-Thompson inverse-coverage weighting for Step 3 (`PIRK-TAM` 47.59-47.97k, `VARS-TUR` 19.38-20.49k). All 2,744 Cartesian combinations file the exact same tier assignments and EUR 300.0M split within `< 1.1M`.
- **Wrong approaches:** (1) Rigorous shortcut (equal split across all directory sites + single pooled national parallel-run bridge + unstratified regional pooled e-HR core share on complete Treasury totals) drops `PIRK-TAM` (119.5k), `POHJ-OUL` (119.7k), and `KESK-JYV` (106.3k) out of Tier 1 and `UUSI-HEL` (83.4k) into Tier 3 (composite falsification 10.33x); (2) Raw administrative shortcut (filing district payroll + unbridged 2026 web-first survey + raw partial e-HR core counts) inflates `UUSI-HEL` to 161.5k Tier 1 while collapsing `PIRK-TAM` (81.5k), `POHJ-OUL` (79.8k), `KESK-JYV` (49.2k), and `LAPL-ROV` (51.7k) (composite falsification 17.85x).

## Semantic fork table

| Fork | Ambiguity in naive read | Resolution pinned in pack | Tested in battery? |
|---|---|---|---|
| SF1 | Corporate payroll district: raw `filing_district` vs active physical workplace | `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 2.1 defines `E1` strictly on physical workplace location of active 2026 corporate FTEs | Yes (14 S1 variants; 0 flips) |
| SF2 | Unverified multi-site firms: direct verified shares vs model-all vs HQ/floor functional form | Direct verified shares where reconciled + modeled active-site shares for non-reconciled; tested pure model-all and 13 functional forms | Yes (all 14 inside S1 band; 0 flips) |
| SF3 | Micro-enterprise statutory benchmark: raw `WEB_FIRST_1WK` vs Wave-1 `CAPI_4WK` harmonized basis | `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 2.2 mandates harmonized Wave-1 `CAPI_4WK` annual 2026 rate times 2027 district household frame | Yes (14 S2 variants; 0 flips) |
| SF4 | Survey bridge functional form: log-link Poisson vs NB vs WLS/Huber vs nonparametric parallel-overlap ratios | Left open to solver; all 14 parametric and nonparametric bridge estimators agree within `< 2.1k FTE` | Yes (all 14 inside S2 band; 0 flips) |
| SF5 | Public core statutory scope: raw e-HR vs complete Treasury total vs cell-stratified core statutory FTE | `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 2.3 defines `E3` strictly as `CORE_STATUTORY` FTE (excluding short-term grant temps and non-resident contractors) scaled to complete Treasury headcount | Yes (14 S3 variants; 0 flips) |
| SF6 | `DRAFT_2026` schedules and administrative distractors | Sec 1.1 restricts to `APPROVED_2027` districts (`DRAFT_2026` excluded); Sec 1.2 excludes municipal cultural/library, winter road maintenance, and coastal vessel operational records | Yes (R1 verified) |

## Build brief

- **World:** Finnish Municipal Statistics and Register Office (`FMSRO`), Finland (**EUR**), six regional statistical districts (`UUSI-HEL`, `PIRK-TAM`, `VARS-TUR`, `POHJ-OUL`, `KESK-JYV`, `LAPL-ROV`), as of `2026-12-31`, allocating Finland's EUR 300.0M 2027 Municipal Register Equalization Fund.
- **Frozen:** `SEED = 2021` DGP parameters, 6 regional tiers (`PIRK-TAM`, `POHJ-OUL`, `KESK-JYV` Tier 1; `LAPL-ROV`, `UUSI-HEL` Tier 2; `VARS-TUR` Tier 3), EUR 300.0M proportional rule, `120.0k` and `85.0k` inclusive tier thresholds, and `core.py` Level 5 audit (`0/2,744` Cartesian flips, `12/12 ae23e84 PASS`).
- **Files:** 15 usable files under `ag_task2/target/` packed deterministically into `ag_task2/target.zip` (3 LibreOffice PDFs, 4 normalized `.xlsx` workbooks, 8 `.csv` tables, including 2 large messy CSVs > 25k rows and 3 unlabelled administrative distractors: `finnish_public_library_circulation_2026.pdf`, `municipal_winter_road_salt_tonnage_2026.csv`, `archipelago_commuter_ferry_fuel_2026.xlsx`). Layer 1 mess: exact duplicate ID replays, mixed ISO + `DD/MM/YYYY` slash dates, pre-2025 legacy codes `FI-D1..FI-D6`, and 2 superseded `DRAFT_2026` schedules.
- **Never filed:** No method names, estimator formulas, hidden-truth flags, or rankings on the decision question in any shipped file; zero `_flag` binary numeric CSV columns; zero post-2026-12-31 dates.
- **Goldens:** `fmsro_2027_municipal_register_conformed.csv` and `fmsro_2027_register_allocation_model.xlsx` (7 live-formula Calc-verified sheets + chart, scrubbed via `postprocess.normalize_ooxml`) in `ag_task2/golden/` and `ag_task2/golden.zip`, plus `ag_task2/submission.md`.
- **Free:** Exact parametric/nonparametric estimator choice inside each step's blind family, workbook layout aesthetics, and distractor realistic noise seeds.

## Prompt contract

One plain desk-spoken paragraph, question-first (`how-much`), 3 sentences, passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, zero template signals. Do not drop: Finnish Municipal Statistics and Register Office, EUR 300 million 2027 municipal register equalization fund, the three active employment blocks (`corporate payroll`, `micro-enterprise`, `public-sector`) against the `120 thousand` and `85 thousand` tier cutoffs, or the CSV export and linked Excel workbook deliverables by type. Never add: method names, file names, rounding rules, warnings, or stacked questions.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Equalization fund & tier thresholds | EUR 300.00M proportional allocation; inclusive `>= 120.0k` Tier 1 Expansion, `85.0k to < 120.0k` Tier 2 Standard, `< 85.0k` Tier 3 Maintenance | Filed in `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 1.1 |
| Active districts & 2027 household frame | 6 `APPROVED_2027` Finnish districts (`UUSI-HEL`, `PIRK-TAM`, `VARS-TUR`, `POHJ-OUL`, `KESK-JYV`, `LAPL-ROV`) with 2027 `METRO_CORE` / `REGIONAL_RURAL` household frames | Filed in `equalization_district_plan_2027.xlsx` and `household_frame_2027.xlsx` |
| Step 1 physical-workplace payroll (`V_S1_qmle_direct_gam`) | Fitted blindly on 2,650 employers + 616 reconciled multi-site firms (`UUSI-HEL` 48.00k, `VARS-TUR` 21.51k, 6-district total 247.97k) | Estimated blindly (14-variant S1 spread <= 2.0k) |
| Step 2 harmonized micro-enterprise panel (`V_S2_full_poisson`) | Fitted blindly on 28,800 EA segments (`POHJ-OUL` 50.47k, `UUSI-HEL` 28.20k, 6-district total 207.47k) | Estimated blindly (14-variant S2 spread <= 2.1k) |
| Step 3 two-source public core FTE (`V_S3_cell_hw_2026`) | Fitted blindly on 288 complete Treasury frame cells + ~21k partial e-HR rows (`PIRK-TAM` 47.81k, `VARS-TUR` 19.86k, 6-district total 194.00k) | Estimated blindly (14-variant S3 spread <= 1.0k) |

Variant battery: 42 step-level variants across every modelled transport (14 S1 HQ-concentration/floor-area/cell-mean estimators, 14 S2 parametric/nonparametric parallel-run survey bridge estimators, 14 S3 headcount-weighted/unweighted/GLM/EB/HT stratified two-source estimators; 2,744 full Cartesian combinations) run blindly, every combination filing the exact same statutory grant tier assignments (`PIRK-TAM`, `POHJ-OUL`, `KESK-JYV` Tier 1; `LAPL-ROV`, `UUSI-HEL` Tier 2; `VARS-TUR` Tier 3; `0/2,744` flips, min golden margin `8.230k`, min Cartesian margin `7.574k`).

## Pre-ship check

- **Stage 3 build (`make.py`):** Byte-identical double rebuild PASS across 15 files (`target.zip` MD5 `c9729472886d892a0c2ee6c7e417d8f7`, `prompt.txt` MD5 `1450e5abe45eaeddad6b1d89f68563a0`), deliverables `fmsro_2027_municipal_register_conformed.csv` and `fmsro_2027_register_allocation_model.xlsx` (7 live-formula Calc-verified tabs + chart), `checks.py` PASS (634 assertions, 133 Calc-verified formulas, 0 errors), `verify.py` PASS.
- **Stage 4 isolated audits (Pass 1):**
  - `leak-reader`: `Verdict: CLEAR` across all 15 files and 12 REVIEW items (all `harmless`); logged in `ag_task2/leak_check_report.md`.
  - `determinism-judge-pre` (Holistic Audit v6 Determinism Mode): `Verdict: DETERMINISTIC` (`correctness: passed`, `decision_reproduces: yes`, `determinism: pinned`, `0 / 4,352` simultaneous Cartesian flips across 49 tested single-step estimators, min worst-case Cartesian margin `6.31` thousand FTE); answer-block-only `FIX_NOW` items closed mechanically via direct 2025-Q3/Q4 nonparametric overlap variants (`V_S2_np_ov_stratum_w1`, `V_S2_np_ov_strat_capi`, `44` variants, `0 / 3,136` flips), GLM rural Wave-5 scalar (`0.357`), and 4-decimal rounding parity (`MUNICIPAL_ADMIN 42.7%`, `LAPL-ROV 51.69`); `target.zip` and `prompt.txt` MD5s unchanged; logged in `ag_task2/determinism_check_report.md`.
- **Stage 5 gates (`gates.py ag_task2 --full`):** 15/15 gates PASS (`0 FAIL`, `audit_containers.py` `0 FAIL / 0 WARN`, `tells PASS`, `figures PASS`, `effort PASS`, `surface PASS`, `rebuild PASS`). Stage set to `READY`.

## Tried and rejected

- `ag_task2 v1` (Landesamt Steiermark-Nord, Graz/Styria, Austria EUR build from 2026-12-04 under pre-1207 schema; never run on platform): retired and replaced with `v2` Finnish Municipal Statistics and Register Office (Finland, EUR) under the 2026-12-07 v6 independent-steps doctrine across three zero-build open lessons (`recorded_at_billing_location`, `survey_design_change`, `level_and_mix_from_two_sources`).
