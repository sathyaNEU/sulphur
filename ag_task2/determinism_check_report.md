# Holistic Audit v4 (Determinism Mode) Report: ag_task2

- **Verdict:** `NOT_DETERMINISTIC` (Main 7-district grant-tier recommendation is **PINNED / FORCED** with 0 flips across all defensible rivals; **per-result numeric acceptance bands** fail Gate C and the **`uncertainty ranges` / `count_band_low, count_band_high` definition** fails Gate E, alongside a factual perturbation error in Supplementary Q3 under Gate A.)
- **Disposition:** `FIX_NOW`
- **Audit Scope:** Holistic Audit v4 Step 0, Part A, and Part B (with Gates A to E as house supplement). Pre-platform mode (no model runs yet; Part C/D and difficulty pricing not performed).
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `cec46564330d5684239039a6860d82fa`
  - `target.zip`: `94d07ba9724514924f86c32c0564659c`
  - `submission.md`: `31d2237a70be3ad13198cf91392860ed`
  - Input files verified: `15`
  - Isolated workspace: `/tmp/holistic-ag_task2-determinism-83972r47/`

## Summary Flags

- `preflight_step0`: `PASS`
- `correctness`: `PARTIAL_MISMATCH` (all 28 district register cells, 6 regional control totals, 7 grant tiers, S1/S2/S3 fitted parameters, Direct route, Rigorous route, and all 3 single-stump ablations reproduce exactly; 3 factual/transparency mismatches in Q3, Final Recommendation rejected route, and Step 4)
- `figures_checked`: `78` (28 district register cells + 6 regional totals + 7 grant tiers + 13 band comparisons + 14 diagnostic/parameter figures + 10 shortcut/ablation/perturbation checks)
- `mismatches`: `3` (1 factual error in Q3 `+/-20% component perturbations`, 1 unreproduced rejected-route total `Generous = 99,611`, 1 combined transparency omission on `log1p` in Step 4 and `F2 = 0.85 pp` baseline)
- `decision_reproduces`: `YES` (3 Expansion: `LIEZ-EN`, `GRAZ-ST`, `LEOB-MT`; 3 Maintenance: `WEIZ-OS`, `BRUC-MZ`, `MURT-OB`; 1 Consolidation: `HART-FU`)
- `determinism`: `not_pinned` (Grant-tier call is `pinned`; graded numeric bands and uncertainty-range basis are `not_pinned`)
- `unpinned_forks`: `2` primary unpinned forks affecting graded figures/deliverables (`UF-1`: S1 parametric/semi-parametric survival curve family and estimator weights exiting narrow stated bands without data refutation; `UF-2`: unpinned definition of `"uncertainty ranges"` / `count_band_low, count_band_high` between 95% sampling bootstrap CIs and narrow cross-model envelopes, differing by 1.86x to 14.32x in width)
- `giveaway_check`: `PASS` (zero giveaways; all distinctive terms in Final Recommendation grounded in shipped files)

---

## Step 0: Pre-flight

1. **Golden present:** PASS. Final Recommendation, Supplementary Questions (1 to 3), Critical Components (`C1`, `C2`, `C3`), and Step-by-Step Solution (Steps 1 to 5) are complete and state concrete computed values.
2. **Inputs belong to this task:** PASS. All 15 shipped files match `Landesamt Steiermark-Nord`, Standard `STMK-REG-2027` (`steiermark_register_standard_2027.pdf`, cut-off `18 January 2027`), the 7 Styrian statistical districts (`GRAZ-ST`, `LEOB-MT`, `BRUC-MZ`, `MURT-OB`, `LIEZ-EN`, `WEIZ-OS`, `HART-FU`), grant tier cutoffs (`>= 10,000` Expansion, `>= 7,000 and < 10,000` Maintenance, `< 7,000` Consolidation in both `steiermark_register_standard_2027.pdf` Sec 4.1 and `district_macro_outlook_2027.xlsx`), and the 3 unlabelled non-register distractors (`styria_tourism_bednights_2026.csv`, `municipal_property_tax_receipts_2026.xlsx`, `commercial_vehicle_fleet_report_2026.pdf`).

---

## Part A: Solution Correctness and Internal Consistency (Gate A)

### A.1 Independent Derivation vs Author Figures

Independent inspection of the 15 shipped files confirms:
- `commercial_court_register_2026.csv` has `106,920` raw rows: `4,320` superseded `V1` Q2 draft rows (`10.06.2026` to `28.06.2026`, all duplicate `enterprise_id`s of `ACTIVE` rows with identical attributes) and `102,600` unique `ACTIVE` `V2` year-end rows matching `municipal_trade_license_summary_2026.csv` `raw_court_filings_2026` with zero discrepancy across all 7 districts. Legacy district codes (`ST-02`, `ST-05`) appear on `29,070` total rows (`27,900` active rows) and map cleanly via `district_code_crosswalk.csv`.
- `area_frame_canvass_2026.csv` (`39,898` rows, 100% joining to `ACTIVE` court records with zero district/year mismatches, ~38.8% uniform sampling across ages `0..24`) shows age-0 physical location rates of `48.26%` in `GRAZ-ST` vs `66.42%` to `80.16%` in the other 6 districts, confirming district-specific field visibility `v_d` under `S_d(0) = 1.0`. Controlling for district and age, neither `sector_code`, `legal_form`, nor `inspection_date` month is significant (LRT `chi2 = 7.802, df = 8, p = 0.4530`).
- `verified_fbnr_pairs_2026.csv` (`2,620` rows, `67` conflicts -> pooled `eps_hat = 2.5573%`), `unlinked_distinct_pairs_2026.csv` (`19,600` rows, `1,400` per district x park stratum; `PARK` strongly heterogeneous across districts, `chi2 = 56.398, df = 6, p < 1e-9`; `NON_PARK` homogeneous, `chi2 = 4.333, df = 6, p = 0.6316`), and `linkage_candidate_pairs_2026.csv` (`25,650` rows, where `fs_marginal_prob` has near-zero correlation `-0.035` to `+0.039` with `bic_birth_conflict_flag` within strata) confirm stratified conflict-marker inversion.
- `payroll_spell_transitions_2022_2025.csv` (`25,200` rows across `target_year` `2023..2026`, `12,600` legacy-coded in `2023..2024`) shows strong effects of `sector_code`, `prior_reactivation_spells`, `dormancy_quarters`, and `district_macro_demand_idx`, with zero significant residual district FE (LRT `chi2 = 2.988, df = 6, p = 0.8103`) or year FE (LRT `chi2 = 2.500, df = 3, p = 0.4752`). Notably, `log1p(dormancy_quarters)` outperforms plain `log(dormancy_quarters)` by `17.3` AIC (`23,356.1` vs `23,373.5`).

Deriving the register first by our own preferred estimator (**Binomial MLE Weibull + Pooled/District `eps` + Logit `log(dq)`**) yields `C1 = 72,057`, `C2 = 15,898` (`15,874` with `eps_d`), `C3 = 8,718`, `Total = 64,877` (`64,902` with `eps_d`), `Expansion Subtotal = 34,026` (`34,002` with `eps_d`), agreeing with the author's grant tiers on all 7 districts and within 0.1% of the author's totals. Running the author's Step-by-Step specification (**Sample-Weighted NLS Weibull + Pooled `eps` + Logit `log1p(dq)`**) reproduces every single cell of the author's main table to the exact integer:

| Entity / Control Total | Recomputed Raw (Author Spec) | Recomputed Rounded (Comp-First) | Author Value | Author Band | Agree? |
|---|---:|---:|---:|---:|---|
| `LIEZ-EN` (`N_surv / Dup / React / E_d`) | `8890.61 / 1667.77 / 4252.27 / 11475.11` | `8,891 / 1,668 / 4,252 / 11,475` | `8,891 / 1,668 / 4,252 / 11,475` | `11,364 to 11,941` | Exact (EXP) |
| `GRAZ-ST` (`N_surv / Dup / React / E_d`) | `12561.53 / 1900.59 / 691.67 / 11352.61` | `12,562 / 1,901 / 692 / 11,353` | `12,562 / 1,901 / 692 / 11,353` | `11,038 to 11,489` | Exact (EXP) |
| `LEOB-MT` (`N_surv / Dup / React / E_d`) | `12680.00 / 2250.02 / 826.36 / 11256.34` | `12,680 / 2,250 / 826 / 11,256` | `12,680 / 2,250 / 826 / 11,256` | `11,071 to 11,396` | Exact (EXP) |
| `WEIZ-OS` (`N_surv / Dup / React / E_d`) | `10565.73 / 2580.22 / 821.31 / 8806.82` | `10,566 / 2,580 / 821 / 8,807` | `10,566 / 2,580 / 821 / 8,807` | `8,593 to 8,941` | Exact (MNT) |
| `BRUC-MZ` (`N_surv / Dup / React / E_d`) | `10476.05 / 2652.62 / 888.82 / 8712.25` | `10,476 / 2,653 / 889 / 8,712` | `10,476 / 2,653 / 889 / 8,712` | `8,614 to 8,808` | Exact (MNT) |
| `MURT-OB` (`N_surv / Dup / React / E_d`) | `10242.14 / 2739.16 / 798.19 / 8301.17` | `10,242 / 2,739 / 798 / 8,301` | `10,242 / 2,739 / 798 / 8,301` | `8,265 to 8,383` | Exact (MNT) |
| `HART-FU` (`N_surv / Dup / React / E_d`) | `6711.48 / 2107.97 / 440.20 / 5043.72` | `6,711 / 2,108 / 440 / 5,043` | `6,711 / 2,108 / 440 / 5,043` | `4,994 to 5,189` | Exact (CON) |
| `C1` Surviving Registered 2027 | `72,127.53` | `72,128` | `72,128` | `71,966 to 72,397` | Exact |
| `C2` True Duplicates Removed | `15,898.35` | `15,899` | `15,899` | `15,783 to 16,014` | Exact (sum of rounded) |
| Net Deduplicated Survivors (`C1 - C2`) | `56,229.18` | `56,229` | `56,229` | `56,068 to 56,499` | Exact |
| `C3` Expected Reactivated 2027 | `8,718.83` | `8,718` | `8,718` | `8,700 to 8,786` | Exact (sum of rounded) |
| **Total Official Active 2027** | `64,948.01` | `64,947` | `64,947` | `64,787 to 65,218` | Exact (sum of rounded) |
| **Expansion Grant Tier Subtotal** | `34,084.05` | `34,084` | `34,084` | `33,992 to 34,181` | Exact |

### A.2 Verification of Claimed Parameters, Alternative Routes, and Diagnostics

- **Exact reproductions:**
  - Step 2 parameters: `GRAZ-ST` WLS Weibull `v = 0.4768` (`47.7%`), `lambda = 0.0154`, `gamma = 0.6072`; rural `v = 0.6908` (`69.1%`, `LIEZ-EN`) to `0.7996` (`80.0%`, `MURT-OB`).
  - Step 3 parameters: `eps_hat = 67 / 2,620 = 2.5573%` (`2.56%`); `LEOB-MT PARK` `c_obs = 66.10%` (`66.1%`), `c_rand = 78.36%` (`78.4%`), `pi_hat = 16.16%` (`16.2%`).
  - Step 4 parameters (using `log1p(dormancy_quarters)`): intercept `0.0729`, `CONSTRUCTION -0.5225`, `MANUFACTURING -1.7549`, `RETAIL_SERVICES -1.3998`, `prior_reactivation_spells +0.9085`, `log1p(dormancy_quarters) -0.8364`, `district_macro_demand_idx +0.6487`.
  - Direct canvass-scaled / deterministic dedup / zero reactivation route: `26,310.3` (`26,310`; `LIEZ-EN 3,931`, `GRAZ-ST 3,555`, `LEOB-MT 2,891`).
  - Rigorous standard route (`Joint pooled v = 0.7260 + Exp(lam_d)` + independent `fs_marginal_prob` + pooled return rate `31.98%`): `50,788.8` (`50,789`; `GRAZ-ST 6,862`, `LEOB-MT 7,043`, `LIEZ-EN 7,886`).
  - Single-stump ablations: dropping S1 gives `C1 = 70,263.2` (`70,263`, `GRAZ-ST` understated by `3,524` to `7,829`); dropping S2 gives `C2 = 26,957.8` (`26,958`, `LEOB-MT` over-deducted by `4,353` to `6,903`); dropping S3 gives `C3 = 7,483.4` (`7,483`, `LIEZ-EN` drops to `8,950`).
  - Native-unit diagnostics: `F1` on young (`0..3`) and old (`16..24`) age cells gives `3.52 pp` vs `8.12 pp` (pooled `v + Exp`), `22.11 pp` (raw canvass hit), `63.18 pp` (raw register `1.0`, author `63.17 pp`). `F2` across the 14 district x park strata gives `16.51 pp` (pooled regional conflict rate), `35.04 pp` (independent FS), `39.16 pp` (deterministic dedup), `52.06 pp` (zero unkeyed). `F3` across `district x (prior_spells >= 2)` gives `1.12 pp` (logistic), `18.62 pp` (`dq <= 2` cutoff), `19.08 pp` (pooled rate), `41.39 pp` (zero reactivation), `54.07 pp` (`dq <= 8` broad dormancy).
  - Internal arithmetic consistency: all 7 row identities (`N_surv - Delta_dup + R_react == E_d`), all 5 column sums, `Net = C1 - C2`, `Expansion Subtotal`, and minimum boundary clearance (`10,000 - 8,807 = 1,193` at `WEIZ-OS`) reconcile identically across all four written blocks.

### A.3 Mismatches Found in Part A Step 5

1. **M1 (Author Error in Supplementary Q3: `"component perturbations"` vs `"parameter perturbations"`):**
   - Supplementary Q3 states: `"all 6 independent +/-20% component perturbations file the exact same seven-district grant tier assignment."` (Step 5 writes `"parameter perturbations"`.)
   - Computed literally as **component** perturbations (`+/-20%` on `C1 = N_surv`, `C2 = Delta_dup`, `C3 = R_react`):
     - `C1 x 0.8` (`-20%`) gives `Total = 50,523` and **flips 6 of 7 districts** (`LIEZ-EN 9,697`, `GRAZ-ST 8,840`, `LEOB-MT 8,720` drop Expansion -> Maintenance; `WEIZ-OS 6,694`, `BRUC-MZ 6,617`, `MURT-OB 6,253` drop Maintenance -> Consolidation).
     - `C1 x 1.2` (`+20%`) gives `Total = 79,374` and **flips 3 of 7 districts** (`WEIZ-OS 10,920`, `BRUC-MZ 10,807`, `MURT-OB 10,350` jump Maintenance -> Expansion).
     - `C2 x 0.8/1.2` and `C3 x 0.8/1.2` produce 0 flips.
   - Computed as **model parameter** perturbations (`lambda_d x 0.8/1.2`, `gamma_d x 0.8/1.2`, `eps x 0.8/1.2`, `macro_2027 x 0.8/1.2`): **all 8 produce 0 tier flips**. Q3's `"component perturbations"` is factually incorrect and contradicts Step 5.
2. **M2 (Unreproduced Rejected-Route Number `Generous = 99,611`):**
   - Final Recommendation cites `"Generous over-correction / unadjusted raw register route (99,611 total active)"` (`BRUC-MZ 14,664`, `WEIZ-OS 14,746`, `MURT-OB 14,700`, `HART-FU 9,912`) described as `"Treating uncanvassed registrations as fully active, skipping unkeyed deduplication, or counting multi-year dormant shells as active."`
   - Computing those literal rules yields `104,376` (`uncanvassed active - verif + dq <= 8`; `BRUC-MZ 15,959`, `WEIZ-OS 15,989`, `MURT-OB 16,287`, `HART-FU 11,157`), `98,593` (with `dq <= 4`), or `124,454` (raw court register with no exits - verif + `dq <= 8`). Every variant confirms the qualitative rejection (pushing `BRUC-MZ`, `WEIZ-OS`, `MURT-OB` above `10,000` and `HART-FU` above `7,000`), but the exact `99,611` breakdown is not reproducible from the prose.
3. **M3 (Minor Step 4 & F2 Baseline Transparency Gaps):**
   - Step 4 labels the S3 duration regressor `"log dormancy duration -0.8364"` rather than `log(1 + dormancy_quarters)` (`log1p`); plain `log(dormancy_quarters)` yields `-0.6096` (intercept `-0.4597`), though `C3 = 8,718` is unchanged.
   - Q3 cites `F2 = 0.85 pp` for stratified conflict-marker inversion, whereas exact in-sample plug-in across the 14 strata yields `0.00 pp` by construction (`pi_hat * eps + (1 - pi_hat) * c_rand == c_obs` identically when `pi_hat in (0, 1)`). Evaluating against `eps_dz` gives `0.71 pp`, `eps_d` gives `0.65 pp`, and the RMS binomial sampling SE of `c_obs` is `1.17 pp`. Because `0.85 pp` is the denominator of the `14.12x` to `42.52x` composite ratios, its exact computation basis should be stated or replaced by an explicit held-out/CV RMSE.

---

## Part B: Determinism (Gates B to E)

### B.1 Committed Recommendation and Deciding Steps

- **Committed Grant-Tier Call:** Expansion (`>= 10,000`) = `LIEZ-EN` (`11,475`), `GRAZ-ST` (`11,353`), `LEOB-MT` (`11,256`); Maintenance (`7,000 to < 10,000`) = `WEIZ-OS` (`8,807`), `BRUC-MZ` (`8,712`), `MURT-OB` (`8,301`); Consolidation (`< 7,000`) = `HART-FU` (`5,043`).
- **Three Independent Deciding Steps:**
  1. Separating district-specific field visibility `v_d` from age-cohort silent-exit survival `S_d(a)` (`C1`; prevents `GRAZ-ST` from dropping from Expansion to Maintenance).
  2. Inverting cross-register duplicate share `pi_{d,z}` from `bic_birth_conflict_flag` stratified by district x `PARK/NON_PARK` (`C2`; prevents `LEOB-MT` from dropping from Expansion to Consolidation/Maintenance).
  3. Modeling longitudinal dormant payroll reactivation with sector, prior spells, dormancy duration, and 2027 macro demand (`C3`; prevents `LIEZ-EN` from dropping from Expansion to Maintenance).

### B.2 Unpinned Forks (Gate C and Gate E Findings)

1. **UF-1 (Gate C Per-Result Band Failure on S1 Survival Curve Family & Estimator Weights):**
   - Standard `STMK-REG-2027` Sec 2.1 pins `S_d(0) = 1.0`, aging `a -> a + 1`, and adding projected 2027 new incorporations, without specifying Weibull or sample-weighted NLS (method-vagueness is appropriate).
   - However, the author's stated `"honest bands"` (`C1: 71,966 to 72,397` [width `431`], `TOTAL: 64,787 to 65,218` [width `431`], `EXP_SUB: 33,992 to 34,181` [width `189`], `GRAZ-ST: 11,038 to 11,489`, `MURT-OB: 8,265 to 8,383` [width `118`]) are **violated by standard, statistically indistinguishable or superior S1 survival models that NO shipped document or data diagnostic refutes**:
     - **Piecewise-3 Constant Hazard MLE (`S1-12`):** Beats Author's Weibull on **both AIC (`51,072.4` vs `51,076.8`, delta `-4.4`) and F1 RMSE (`3.39 pp` vs `3.52 pp`)**, yet **9 of 13 graded figures exit band** (`C1 = 72,420` [+23], `TOTAL = 65,240` [+22], `EXP_SUB = 34,526` [+345], `GRAZ-ST = 11,913` [+424]).
     - **Per-District AIC-Optimal Parametric Survival (`Weibull / Gompertz / Log-Logistic / Exponential`):** Beats uniform Weibull by **`10.3` AIC points (`51,066.5` vs `51,076.8`)**, yet exits bands on **`C1 = 72,904` (+507), `TOTAL = 65,725` (+507), `EXP_SUB = 34,685` (+504), `GRAZ-ST = 11,641` (+152), `WEIZ-OS = 9,054` (+113)**.
     - **Uniform Gompertz Binomial MLE (`S1-07`, same 21 parameters as Weibull):** Statistically tied on AIC (`51,077.9` vs `51,076.8`, delta `+1.1`), **beats Weibull on F1 (`3.47 pp` vs `3.52 pp`)**, and beats Weibull individually in `GRAZ-ST` (`8,019.8` vs `8,020.7`) and `BRUC-MZ` (`7,651.7` vs `7,653.1`). Yet exits bands on **`EXP_SUB = 34,524` (+343), `GRAZ-ST = 11,641` (+152), `MURT-OB = 8,191` (-74)**.
     - **Inverse-Variance Weighted NLS Weibull (`S1-02`, same Weibull family with binomial weights `n/(p(1-p))`):** Exits 4 bands (`C1 = 71,955` [-11], `NET = 56,057` [-11], `TOTAL = 64,776` [-11], `EXP_SUB = 33,991` [-1]).
     - **Age-0 Anchored `v_d = p_obs(d,0)` + MLE Weibull (`S1-04`, directly operationalizing `S_d(0) = 1.0`, F1 = `3.52 pp`):** Exits `BRUC-MZ` (`8,462` [-152]) and `HART-FU` (`5,243` [+54]).
     - **Nonparametric PAVA Isotonic (`S1-13`, F1 = `2.50 pp`):** Exits 6 bands (`C1 = 71,840` [-126], `TOTAL = 64,660` [-127], `EXP_SUB = 33,904` [-88], `BRUC-MZ = 8,458` [-156]).
     - **Uniform Log-Logistic MLE (`S1-09`, beats Weibull in `WEIZ-OS` by `4.7` AIC and in `GRAZ-ST`):** Exits 8 bands (`C1 = 73,133` [+736], `TOTAL = 65,954` [+736]).
   - **Important:** **ZERO** of these S1 rivals flip any district's Grant Tier. All 7 tiers remain 100% invariant.
   - **By contrast, S2 and GLM S3 bands hold cleanly:** All 6 defensible S2 variants (`pool_eps`, `dist_eps`, `dz_eps`, `park_eps`, `pool_NON_PARK`, `Bayesian Beta(1,1)`) land 100% inside every author band (0 OOB, 0 flips). All 11 GLM S3 variants (`log1p`, `log`, linear, quadratic, categorical `C(dq)`, categorical `C(prior)`, District FE, Sector interactions, Probit, CLogLog, Sklearn `LogisticRegression(C=1)`) land 100% inside every author band (0 OOB, 0 flips). Only tree models (`HistGradientBoosting` `C3 = 8,547`, `GradientBoosting` `C3 = 8,480`, `RandomForest` `C3 = 8,423`) fall below the `C3` band (`8,700 to 8,786`), which is partially refuted by 5-fold CV log-loss (`0.46339` Logit vs `0.46662` HistGBDT vs `0.47047` RF) because `district_macro_demand_idx` has only 28 unique training values (27 of 28 `<= 1.024`, then one jump to `2.113`), causing step-function tree bias at `LIEZ-EN` 2027 macro = `1.25`.

2. **UF-2 (Gate E Operationalization Fork on `"uncertainty ranges"` / `count_band_low, count_band_high`):**
   - The prompt requests `"district active counts with uncertainty ranges"`, and Standard `STMK-REG-2027` Sec 5.1 mandates CSV columns `count_band_low, count_band_high`, without stating whether these are **95% statistical sampling confidence intervals (bootstrap / delta method)** or **cross-model estimation-variant envelopes**.
   - A 300-draw joint nonparametric bootstrap across all five empirical tables (`area_frame_canvass_2026.csv`, `verified_fbnr_pairs_2026.csv`, `unlinked_distinct_pairs_2026.csv`, `linkage_candidate_pairs_2026.csv`, `payroll_spell_transitions_2022_2025.csv`) proves the 95% sampling CIs are **1.86x to 14.32x wider** than the author's reported bands:
     - `TOTAL`: Author `64,787 to 65,218` (width `431`) vs Bootstrap 95% CI `63,214 to 66,313` (width `3,099`, `7.19x`).
     - `EXP_SUB`: Author `33,992 to 34,181` (width `189`) vs Bootstrap 95% CI `32,564 to 35,270` (width `2,706`, `14.32x`).
     - `C1`: Author `71,966 to 72,397` (width `431`) vs Bootstrap 95% CI `70,350 to 73,577` (width `3,227`, `7.49x`).
     - `C2`: Author `15,783 to 16,014` (width `231`) vs Bootstrap 95% CI `15,678 to 16,126` (width `448`, `1.94x`).
     - `C3`: Author `8,700 to 8,786` (width `86`) vs Bootstrap 95% CI `8,611 to 8,841` (width `230`, `2.67x`).
     - `GRAZ-ST`: Author `11,038 to 11,489` (width `451`) vs Bootstrap 95% CI `10,202 to 12,334` (width `2,132`, `4.73x`).
     - `MURT-OB`: Author `8,265 to 8,383` (width `118`) vs Bootstrap 95% CI `7,882 to 8,657` (width `776`, `6.57x`).
   - Across all 300 joint bootstrap resamples, `296 / 300` (`98.67%`) preserve the exact 7-district grant-tier call (the 4 draws with a flip are `GRAZ-ST` dipping slightly below `10,000` in the lower tail, min `9,800`, 2.5th percentile `10,202 > 10,000`).
   - Without a pin in Standard Sec 5.1 defining what `count_band_low, count_band_high` measure, a competent statistician reporting 95% bootstrap CIs will disagree dramatically with the author's narrow variant-envelope bounds.

### B.3 Data Anomalies Check (Part B Step 6)

- **Superseded `V1` rows (`4,320` rows in `commercial_court_register_2026.csv`):** Cleanly pinned by Standard Sec 3.1 (`ACTIVE` year-end records only). Keeping them adds `+2,890` to `C1` (`75,018`).
- **Legacy district codes (`ST-01..ST-07` in court register and 2023-2024 spells):** Cleanly pinned by Standard Sec 3.1 and `district_code_crosswalk.csv`; zero unmapped codes.
- **Mixed date formatting in `filing_snapshot_date` (`YYYY-MM-DD` vs `DD.MM.YYYY`):** Harmless; `record_status` and `version_tag` separate `V1/SUPERSEDED` and `V2/ACTIVE` 1-to-1 with zero nulls.
- **Heterogeneity of `verified_fbnr_pairs_2026.csv` clerical conflict rate (`GRAZ-ST`):** `GRAZ-ST` has `22 / 440` (`5.00%`) vs `45 / 2,180` (`2.06%`) across the other 6 districts (`chi2 = 13.969, df = 6, p = 0.0300`; Fisher exact `GRAZ-ST` vs others `p = 0.00127`). Both pooled `eps` (`C2 = 15,898`) and district-specific `eps_d` (`C2 = 15,874`) land cleanly inside the author's bands with 0 flips.
- **`raw_municipal_licenses_2026` in `municipal_trade_license_summary_2026.csv`:** Excluded from `N_{d,surv,2027}` by Standard Sec 2.0 and Sec 2.1 (which explicitly base `N_{d,surv,2027}` on Commercial Court filings only).
- **Distractors (`styria_tourism_bednights_2026.csv`, `municipal_property_tax_receipts_2026.xlsx`, `commercial_vehicle_fleet_report_2026.pdf`):** Clearly non-register administrative series excluded by Standard Sec 1.2 and Sec 2.0.

### B.4 Giveaway Check (Part B Step 7) and Gate B Vocabulary Check

- **Giveaway sweep across all 15 files (CSV, XLSX cells/formulas, PDF text/metadata):** Zero hits for any decisive figure (`64,947`, `72,128`, `15,899`, `56,229`, `8,718`, `34,084`, or any district count), zero hits for methodology terms (`Weibull`, `Fellegi-Sunter`, `log1p`, `inversion`, `conflict-marker`, `visibility`), and zero scripts or deliverable copies. (`"logistic"` appears once inside `"forestry logistics"` in `styria_enterprise_register_brief_2026.pdf`; `"silent-exit"` appears once in `steiermark_register_standard_2027.pdf` Sec 2.1 as part of the business definition.)
- **Gate B vocabulary check:** Every distinctive term in Final Recommendation (`STMK-REG-2027`, `Landesamt Steiermark-Nord`, `18 January 2027`, `Official Active Enterprise`, `Surviving Registered`, `True Cross-Register Duplicates`, `Net Deduplicated Survivors`, `Expansion/Maintenance/Consolidation Grant Tier`, `Expansion-Tier Subtotal`, `dormant payroll`, all 7 district IDs, `10,000`, `7,000`) appears verbatim in the shipped documents.

---

## Evidence: Full Fork and Rival Table Run in Code

All 38 forks and combined rivals below were executed in isolated `python3 -I` scripts against `/tmp/holistic-ag_task2-determinism-83972r47/inputs/`.

| # | Dimension | Fork / Rival Specification | C1 / C2 / C3 | Total E | Exp Sub | Diagnostic / Pin Status | Graded Figures Leaving Author Band | Grant Tier Flips |
|---|---|---|---:|---:|---:|---|---|---|
| 0 | Baseline | Author Spec (WLS Weib + Pool `eps` + Logit `log1p`) | `72,128 / 15,898 / 8,719` | `64,948` | `34,084` | `S1 AIC=51076.8, F1=3.52pp; S3 AIC=23356.1, CV_LL=0.46339` | None (0) | 0 |
| 1 | S1 Estimator | Binomial MLE Weibull (`S1-01`) | `72,057 / 15,898 / 8,719` | `64,878` | `34,031` | `AIC=51076.5 (-0.3 vs author), F1=3.48pp` (defensible) | None (0) | 0 |
| 2 | S1 Weights | IVW-NLS Weibull (`n / p(1-p)`) (`S1-02`) | `71,955 / 15,898 / 8,719` | `64,776` | `33,991` | `AIC=51078.0 (+1.2), F1=3.53pp` (**UNPINNED**) | **4 OOB:** `C1(-11), NET(-11), TOT(-11), EXP(-1)` | 0 |
| 3 | S1 Weights | Unweighted OLS Weibull (`S1-03`) | `72,038 / 15,898 / 8,719` | `64,858` | `34,044` | `AIC=51078.7 (+1.9), F1=3.45pp` (defensible) | None (0) | 0 |
| 4 | S1 Anchor | Age-0 Anchored `v_d = p(0)` + MLE Weibull (`S1-04`) | `72,248 / 15,898 / 8,719` | `65,068` | `34,162` | `AIC=51080.8 (+4.0), F1=3.52pp` (**UNPINNED**) | **2 OOB:** `BRUC(-152), HART(+54)` | 0 |
| 5 | S1 Curve Form | Binomial MLE Gompertz (`S1-07`) | `72,173 / 15,898 / 8,719` | `64,993` | `34,524` | `AIC=51077.9 (+1.1), F1=3.47pp` (**UNPINNED**) | **3 OOB:** `EXP(+343), GRAZ(+152), MURT(-74)` | 0 |
| 6 | S1 Curve Form | WLS Gompertz (`S1-08`) | `72,195 / 15,898 / 8,719` | `65,016` | `34,577` | `AIC=51078.3 (+1.5), F1=3.50pp` (**UNPINNED**) | **5 OOB:** `EXP(+396), GRAZ(+172), LEOB(+5), MURT(-74), HART(-8)` | 0 |
| 7 | S1 Curve Form | Piecewise-3 Constant Hazard MLE (`S1-12`) | `72,420 / 15,898 / 8,719` | `65,240` | `34,526` | `AIC=51072.4 (-4.4 BETTER), F1=3.39pp` (**UNPINNED**) | **9 OOB:** `C1(+23), TOT(+22), EXP(+345), GRAZ(+424), ...` | 0 |
| 8 | S1 Curve Form | Per-District AIC-Optimal Survival (4 families) | `72,904 / 15,898 / 8,719` | `65,725` | `34,685` | `AIC=51066.5 (-10.3 BETTER)` (**UNPINNED**) | **5+ OOB:** `C1(+507), TOT(+507), EXP(+504), GRAZ(+152), WEIZ(+113)` | 0 |
| 9 | S1 Curve Form | Binomial MLE Log-Logistic (`S1-09`) | `73,133 / 15,898 / 8,719` | `65,954` | `34,274` | `AIC=51086.6 (+9.8; wins WEIZ by -4.7), F1=3.57pp` (**UNPINNED**) | **8 OOB:** `C1(+736), NET(+736), TOT(+736), EXP(+93), WEIZ(+113), ...` | 0 |
| 10 | S1 Curve Form | Binomial MLE Exponential (`S1-05`) | `72,301 / 15,898 / 8,719` | `65,121` | `35,397` | `AIC=51082.3 (+5.5), BIC=51202.6 (-54.7); LRT vs Weib p=0.0065` | **6 OOB:** `EXP(+1216), GRAZ(+864), WEIZ(-129), BRUC(-208), MURT(-285)` | 0 |
| 11 | S1 Curve Form | Binomial MLE Log-Normal (`S1-11`) | `73,646 / 15,898 / 8,719` | `66,467` | `34,469` | `AIC=51093.1 (+16.3 worse), F1=3.63pp` (weakened by AIC) | **9 OOB:** `C1(+1249), TOT(+1249), EXP(+288), ...` | 0 |
| 12 | S1 Nonparam | Isotonic Regression PAVA (`S1-13`) | `71,840 / 15,898 / 8,719` | `64,660` | `33,904` | `F1=2.50pp` (**UNPINNED**) | **6 OOB:** `C1(-126), NET(-127), TOT(-127), EXP(-88), WEIZ(+7), BRUC(-156)` | 0 |
| 13 | S1 Nonparam | Raw Empirical `p(a)/p(0)` (`S1-14`) | `72,305 / 15,898 / 8,719` | `65,125` | `34,222` | Noisy non-monotone (weakened by sampling noise) | **3 OOB:** `EXP(+41), BRUC(-182), HART(+56)` | 0 |
| 14 | S1 Conditioning | Empirical Bayes Canvass-Conditioned (`S1-15`) | `72,128 / 15,898 / 8,719` | `64,948` | `34,084` | Exact Bayes update on canvassed subset | None (0) | 0 |
| 15 | S1 Time Clock | Continuous Fractional Age via `inspection_date` (`S1-16`) | `71,835 / 15,898 / 8,719` | `64,656` | `33,835` | `LL=-25519.1 vs -25517.3` integer age (`p=0.071` in age 0) | **4 OOB:** `C1(-131), NET(-131), TOT(-131), EXP(-157)` | 0 |
| 16 | S1 Stratification | Sector-Stratified MLE Weibull (`S1-17`) | `71,861 / 15,898 / 8,719` | `64,682` | `33,819` | Refuted by LRT (`p=0.4530`, overparameterized 28 fits) | **4 OOB:** `C1(-105), NET(-105), TOT(-105), EXP(-173)` | 0 |
| 17 | S1 Estimand | No Aging `S(a)` instead of `S(a+1)` (`S1-18`) | `75,273 / 15,898 / 8,719` | `68,093` | `35,106` | **PINNED OUT** by Standard Sec 2.1 (`a -> a + 1`) | 10 OOB | 0 |
| 18 | Population Filter | Keep `SUPERSEDED` `V1` Court Rows (`S1-19`) | `75,018 / 15,898 / 8,719` | `67,838` | `35,433` | **PINNED OUT** by Standard Sec 3.1 (`ACTIVE` only) | 10 OOB | 0 |
| 19 | S2 Calibration | District-Specific `eps_d` (`S2-01`) | `72,128 / 15,874 / 8,719` | `64,972` | `34,060` | Supported by `chi2=13.97, p=0.030` (`GRAZ p=0.0013`) | None (0) | 0 |
| 20 | S2 Calibration | District x Park `eps_{d,z}` (`S2-02`) | `72,128 / 15,881 / 8,719` | `64,966` | `34,056` | Stratified clerical rate | None (0) | 0 |
| 21 | S2 Calibration | Park-Specific `eps_z` (`S2-03`) | `72,128 / 15,901 / 8,719` | `64,946` | `34,083` | Homogeneous (`p=0.544`) | None (0) | 0 |
| 22 | S2 Baseline | Pooled `NON_PARK` `c_rand` + Strat `PARK` (`S2-04`) | `72,128 / 15,899 / 8,719` | `64,947` | `34,083` | `NON_PARK` homogeneous (`p=0.632`), `PARK` hetero (`p<1e-9`) | None (0) | 0 |
| 23 | S2 Smoothing | Bayesian Beta(1,1) Laplace-Smoothed (`S2-06`) | `72,128 / 15,893 / 8,719` | `64,953` | `34,087` | Joint MLE is algebraically identical to plug-in MoM | None (0) | 0 |
| 24 | S2 Stratification | Park-Only `c_rand` (drop district strat) (`S2-05`) | `72,128 / 16,082 / 8,719` | `64,764` | `33,810` | **REFUTED BY DATA** (`PARK` `chi2=56.40, p<1e-9`) | 5 OOB (`C2 +68, LEOB -68`) | 0 |
| 25 | S2 Constant | Ignore Clerical Error `eps = 0` (`S2-07`) | `72,128 / 15,516 / 8,719` | `65,331` | `34,219` | **REFUTED BY DATA** (`67/2,620` verified conflicts) | 4 OOB (`C2 -267`) | 0 |
| 26 | S2 Estimator | Bayes Update of `fs_marginal_prob` Prior (`S2-08`) | `72,128 / 21,362 / 8,719` | `59,484` | `30,959` | **REFUTED BY DATA** (violates observed `c_obs` in `PARK`) | 11 OOB | **1 (`LEOB-MT` EXP->MNT)** |
| 27 | S2 Estimand | Survival-Scaled Duplicates `Delta * S_bar` (`S2-09`) | `72,128 / 10,482 / 8,719` | `70,364` | `35,606` | **PINNED OUT** by Standard Sec 2.0 & Sec 2.2 | 10 OOB | 0 |
| 28 | S3 Functional Form | Logit `log(dq)` / Linear `dq` / Quadratic `dq` / `C(dq)` / `C(prior)` | `72,128 / 15,898 / 8,704-8,721` | `64,933-64,950` | `34,056-34,085` | `CV_LL=0.46332-0.46442, F3=1.09-1.15pp` (all defensible) | None (0 across all 5) | 0 |
| 29 | S3 Covariates | Logit + District FE (`S3-06`) / + Sector Interactions (`S3-07`) | `72,128 / 15,898 / 8,702-8,713` | `64,931-64,942` | `34,054-34,066` | `F3=0.95-1.10pp` (defensible) | None (0) | 0 |
| 30 | S3 Link / Reg | Probit (`S3-08`), CLogLog (`S3-09`), Sklearn `LR(C=1)` (`S3-11/12`) | `72,128 / 15,898 / 8,704-8,772` | `64,933-65,001` | `34,055-34,107` | `CLogLog` AIC worse (+242.5), all 4 still inside band | None (0 across all 4) | 0 |
| 31 | S3 Window | Recent 2 Years `2025-2026` Logit (`S3-10`) | `72,128 / 15,898 / 8,678` | `64,907` | `34,060` | Year FE LRT `p=0.475` (dropping 2023-24 adds variance) | 1 OOB (`C3 -22`) | 0 |
| 32 | S3 Estimator | `HistGradientBoosting` (`S3-13`) / `GBDT` (`S3-14`) / `RF` (`S3-15`) | `72,128 / 15,898 / 8,423-8,547` | `64,652-64,776` | `33,721-33,860` | Worse CV_LL (`0.4666-0.4705` vs `0.4634`); tree step-bias at `macro=1.25` | **4 OOB:** `C3(-153 to -277), TOT(-11 to -135), EXP(-132 to -271), LIEZ(-123 to -206)` | 0 |
| 33 | Combined Rival | MLE Weib + Dist `eps_d` + Logit `log(dq)` (`Combo-3`) | `72,057 / 15,874 / 8,718` | `64,902` | `34,002` | Fully defensible joint rival | None (0) | 0 |
| 34 | Combined Rival | MLE Weib + Bayes S2 + Sklearn `LR(C=1)` (`Combo-8`) | `72,057 / 15,893 / 8,718` | `64,882` | `34,032` | Fully defensible joint rival | None (0) | 0 |
| 35 | Combined Rival | MLE Weib + Pool `eps` + `HistGBDT` (`Combo-4`) | `72,057 / 15,898 / 8,547` | `64,706` | `33,807` | Tree S3 causes OOB | **4 OOB:** `C3(-153), TOT(-81), EXP(-185), LIEZ(-110)` | 0 |
| 36 | Combined Rival | PAVA Isotonic + Pool `eps` + `GBDT` (`Combo-11`) | `71,840 / 15,898 / 8,480` | `64,421` | `33,612` | Fully nonparametric joint rival | **8 OOB:** `C1(-126), C3(-220), TOT(-366), EXP(-380), ...` | 0 |
| 37 | Rounding Order | Sum Unrounded then Round vs Round Districts First | `72,128 / 15,898 / 8,719` | `64,948` | `34,084` | Shift `<= 1` enterprise (`HART 5,044`, `C2 15,898`, `TOT 64,948`) | None (0) | 0 |
| 38 | Uncertainty Basis | 300-Draw Joint Bootstrap 95% Sampling CI (`UF-2`) | `C1: 70,350-73,577`, `C2: 15,678-16,126`, `C3: 8,611-8,841` | `63,214-66,313` | `32,564-35,270` | **UNPINNED BASIS:** `1.86x` to `14.32x` wider than author bands | **13/13 range endpoints disagree** | 4/300 draws (1.33%) |

---

## Fix (Exact Surgical Changes for `FIX_NOW`)

All fixes preserve the existing datasets, the three independent analytical stumps, and the forced seven-district grant-tier call:

1. **Widen the stated estimation acceptance bands in `submission.md` (and any matching bands in golden deliverables) to cover all statistically competitive S1 x S2 x S3 rivals (closes `UF-1`):**
   - Across the competitive S1 (`WLS/MLE/IVW/OLS/Age-0 Weibull`, `MLE/WLS Gompertz`, `MLE Piecewise-3 Hazard`, `Per-District AIC-Optimal`, `PAVA Isotonic`) x defensible S2 (`pool_eps`, `dist_eps`, `dz_eps`) x GLM S3 (`log1p`, `log`, linear, `C(dq)`, District FE, Probit, CLogLog) matrix (and optionally including `Log-Logistic MLE` where it wins `WEIZ-OS` AIC):
     - **Competitive S1 (excl. Log-Logistic) x S2 x S3_GLM envelope:**
       - `C1`: `71,840 to 72,905` (current `71,966 to 72,397`)
       - `C2`: `15,783 to 16,014` (keep; already encloses `15,874 to 15,901`)
       - `C3`: `8,700 to 8,786` (keep for GLMs, or widen low end to `8,540` if accepting `HistGradientBoosting`)
       - `NET`: `55,941 to 57,031` (current `56,068 to 56,499`)
       - `TOTAL`: `64,645 to 65,785` (current `64,787 to 65,218`)
       - `EXP_SUB`: `33,845 to 34,690` (current `33,992 to 34,181`)
       - Districts: `LIEZ-EN` `11,364 to 11,941` (keep), `GRAZ-ST` `11,038 to 11,920`, `LEOB-MT` `11,071 to 11,410`, `WEIZ-OS` `8,580 to 9,060`, `BRUC-MZ` `8,425 to 8,815`, `MURT-OB` `8,190 to 8,385`, `HART-FU` `4,980 to 5,285`.
     - *(If also enclosing uniform `Log-Logistic MLE`, widen `C1` upper bound to `73,135`, `NET` to `57,260`, `TOTAL` to `66,035`, `MURT-OB` upper to `8,535`, `BRUC-MZ` upper to `8,945`.)*
   - Even after widening, every rejected shortcut and single-stump ablation remains far outside every band (`S1 ablation C1 = 70,263 / GRAZ-ST = 7,829`, `S2 ablation C2 = 26,958 / LEOB-MT = 6,903`, `S3 ablation C3 = 7,483 / LIEZ-EN = 8,950`, `Rigorous = 50,789`, `Direct = 26,310`, `Generous > 98,500`).
2. **Pin the business definition of `count_band_low, count_band_high` in `steiermark_register_standard_2027.pdf` Section 5.1 (closes `UF-2`):**
   - Add one concise definitional clause in Section 5.1 specifying what `count_band_low, count_band_high` report (without naming any estimation method): e.g., either *"the 95% statistical sampling confidence bounds for each district's conformed active enterprise count"* (and update the CSV/workbook range columns and `submission.md` accordingly, separating the 95% sampling CI from the cross-method point-estimate acceptance band), **or** *"the cross-specification sensitivity range across alternative conformed estimation specifications"* (matching the widened cross-model envelope above).
3. **Fix the three Part A factual/transparency mismatches in `submission.md`:**
   - **Supplementary Q3:** Change `"all 6 independent +/-20% component perturbations"` to `"all 6 independent +/-20% parameter perturbations"` (and specify the perturbed parameters, e.g., `lambda_d`, `eps`, `macro_2027`), because `+/-20%` on component `C1` flips 6 districts at `-20%` and 3 districts at `+20%`.
   - **Final Recommendation (`Generous = 99,611`):** Replace `99,611` (`BRUC-MZ 14,664`, `WEIZ-OS 14,746`, `MURT-OB 14,700`, `HART-FU 9,912`) with the exact computed figures matching the stated rule (e.g., treating uncanvassed registrations as active + verified-only dedup + `dormancy_quarters <= 8` gives `104,376` total: `BRUC-MZ 15,959`, `WEIZ-OS 15,989`, `MURT-OB 16,287`, `HART-FU 11,157`), or state the exact formula that yields `99,611`.
   - **Step 4 and Q3 (`F2 = 0.85 pp`):** State `log(1 + dormancy_quarters)` explicitly in Step 4 so the `-0.8364` coefficient and `+0.0729` intercept reproduce unambiguously, and clarify the evaluation basis for the `0.85 pp` stratified F2 RMSE (vs `0.00 pp` in-sample plug-in).
