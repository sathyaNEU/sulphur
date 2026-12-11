# Determinism Check Report (Holistic Audit v6 - Determinism Mode): ag_task2 (v2)

Audit run: 2026-12-11 (pre-platform determinism mode: Step 0, Part A, Part B only; no difficulty pricing, no Part C/D).
Workspace: `/tmp/det-ag_task2-v2/` (strict isolation; 15 unpacked files under `inputs/`, `prompt.txt`, `submission.md`).
MD5 hashes:
- `prompt.txt`: `1450e5abe45eaeddad6b1d89f68563a0` (verified in workspace)
- `submission.md`: `a60cfa856bf560c85d013eef771030d5` (verified in workspace)
- `target.zip`: `c9729472886d892a0c2ee6c7e417d8f7` (brief-supplied; all 15 unpacked files verified under `inputs/`)

---

## Summary Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; `prompt.txt` and `target.zip` / `inputs/` require zero changes)
- **correctness:** `passed` (all committed deciding figures, totals, EUR 300M allocations, all 6 statutory grant tiers, all 18 block estimates, all data hygiene counts, all Alternatives Box valid routes, and primary F1-F3 falsification RMSEs reproduce cleanly; 3 non-deciding prose/shortcut rounding slips logged under `FIX_NOW`)
- **decision_reproduces:** `yes`
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0/6 statutory grant tier flips across 49 defensible single-step variants and 4,352/4,352 simultaneous Cartesian `S1 x S2 x S3` combinations; minimum Cartesian tier clearance 6.31 thousand FTE. Three defensible Step 2 nonparametric 2025-Q3/Q4 overlap ratio estimators clip stated `submission.md` E2 band edges by 0.06 to 0.76 thousand FTE while preserving all 6 tiers, settled via `FIX_NOW` band adjustment in `submission.md`)
- **giveaway_check:** `clean` (0 text or table giveaways across all 15 input files; 100% Gate B vocabulary grounding)
- **reproducibility:** `no random step` (all models are deterministic closed-form / IRLS MLE / exact ratios; verified 0.00e+00 max abs difference under random CSV row permutations with seeds 42 and 2027)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `submission.md` contains complete, populated `Final Recommendation`, `Supplementary Questions` (deliverable descriptions plus numbered answers 1 to 3 with point estimates and bands across all 6 districts and national totals), `Step-by-Step` (with explicit `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine` labels), and `Alternative Answers / Paths` (6 valid-route bullets covering 11 named variants plus 2 tempting wrong approaches with explicit figures and pins).
2. **Inputs belong to this task:** PASS. All 15 input files under `/tmp/det-ag_task2-v2/inputs/` belong to the Finnish Municipal Statistics and Register Office (FMSRO) 2027 Municipal Register Equalization task:
   - Governing PDFs: `FMSRO_Register_Equalization_Standard_2027.pdf` (FMSRO-REG-2027, Approved 14 Dec 2026) and `FMSRO_Administrative_Register_Guide_2026.pdf` (FMSRO-OPS-2026, Rev. 4, 29 Dec 2026).
   - Core Excel frames and summaries: `equalization_district_plan_2027.xlsx` (6 `APPROVED_2027` + 2 `DRAFT_2026` rows), `household_frame_2027.xlsx` (12 `APPROVED_2027` + 2 `DRAFT_2026` rows), `historical_register_monitoring_summary_2024_2026.xlsx` (6 district surface monitoring rows).
   - Core CSV extracts: `district_code_crosswalk.csv` (6 rows), `incomes_register_payroll_2024_2026.csv` (8,090 raw / 7,950 unique), `workplace_establishment_directory_2024_2026.csv` (11,315 raw / 11,230 unique), `site_workforce_reconciliation_2025_2026.csv` (5,357 unique rows, 616 employers), `micro_labour_panel_survey_2024_2026.csv` (29,010 raw / 28,800 unique), `municipal_treasury_headcount_totals_2024_2026.csv` (288 unique rows), `public_hr_detailed_subregister_2024_2026.csv` (15,380 raw / 15,220 unique).
   - Excluded municipal service distractors (named in Standard Section 1.2): `finnish_public_library_circulation_2026.pdf`, `municipal_winter_road_salt_tonnage_2026.csv` (56 rows), `archipelago_commuter_ferry_fuel_2026.xlsx` (72 data rows).
   - Excel metadata check confirmed zero hidden sheets across all 4 workbooks.

---

## Part A: Independent Derivation and Solution Correctness

### Independent First-Principles Derivation (Before Reading `submission.md`)

Working strictly from `prompt.txt`, `FMSRO_Register_Equalization_Standard_2027.pdf`, `FMSRO_Administrative_Register_Guide_2026.pdf`, and the raw data tables before inspecting `submission.md`:
- **Step 1 (E1):** Exact deduplication, filtering to `ACTIVE` premises, direct attribution for 1,550 single-site employers and 616 audited multi-site employers, and a rich fractional-logit HQ-share model (`sector + log_n_br + log_hq_area + log_br_area + log_fte`) plus within-firm active-branch floor-area elasticity (`gamma = 0.8468`) for the 484 un-audited multi-site employers produced `E1` = `PIRK-TAM` 53.14, `POHJ-OUL` 39.55, `KESK-JYV` 49.44, `LAPL-ROV` 36.25, `UUSI-HEL` 48.08, `VARS-TUR` 21.50 (total 247.97 k FTE). Every single figure landed within 0.08 k FTE of the author's figure and 100% inside the author's bands.
- **Step 2 (E2):** Log-link Poisson GLM (`district + stratum + district:t + quarter + is_web*stratum + is_web*wave`, offset `log(hh)`; Pearson chi2/df = 0.9983) evaluated at counterfactual 2026 4-quarter average `CAPI_4WK, rotation_wave = 1` times `APPROVED_2027` working-age households reproduced all 6 districts and the national total (`207.46` k FTE) to the second decimal place identically.
- **Step 3 (E3):** Cell-stratified `(district x institution_group)` product of 2026 4-quarter average Treasury headcount and 2026 headcount-weighted e-HR core-statutory share reproduced all 6 districts and the national total (`194.05` k FTE) to the second decimal place identically.
- **Combine:** Total conformed active employment (`649.48` k FTE), EUR 300M allocations (within EUR 0.04M), and all 6 statutory grant tiers matched `submission.md` 6/6 on the first pass.

### figures_checked (Replaying Author Method + Independent Comparison)

Every deciding figure in `Final Recommendation`, `Supplementary Questions`, and `Step-by-Step`:

| Figure | Independent / Author-Method Value | Author Value (`submission.md`) | Status | Notes |
|---|---|---|---|---|
| National Total Active Employment (k FTE) | 649.4801 | 649.48 | agree | Exact |
| National EUR Equalization Fund (EUR M) | 300.0000 | 300.00 | agree | Exact |
| `PIRK-TAM` Total / Alloc / Share / Tier | 132.7517 / EUR 61.3190M / 20.4397% / `TIER_1_EXPANSION` | 132.75 / EUR 61.32M / 20.44% / `TIER_1_EXPANSION` | agree | Exact (+12.75 k above 120k) |
| `POHJ-OUL` Total / Alloc / Share / Tier | 129.6368 / EUR 59.8802M / 19.9601% / `TIER_1_EXPANSION` | 129.64 / EUR 59.88M / 19.96% / `TIER_1_EXPANSION` | agree | Exact (+9.64 k above 120k) |
| `KESK-JYV` Total / Alloc / Share / Tier | 128.2298 / EUR 59.2304M / 19.7435% / `TIER_1_EXPANSION` | 128.23 / EUR 59.23M / 19.74% / `TIER_1_EXPANSION` | agree | Exact (+8.23 k above 120k) |
| `LAPL-ROV` Total / Alloc / Share / Tier | 102.3310 / EUR 47.2675M / 15.7558% / `TIER_2_STANDARD` | 102.33 / EUR 47.27M / 15.76% / `TIER_2_STANDARD` | agree | Exact (+17.33 k above 85k) |
| `UUSI-HEL` Total / Alloc / Share / Tier | 96.7149 / EUR 44.6734M / 14.8911% / `TIER_2_STANDARD` | 96.71 / EUR 44.67M / 14.89% / `TIER_2_STANDARD` | agree | Exact (+11.71 k above 85k) |
| `VARS-TUR` Total / Alloc / Share / Tier | 59.8159 / EUR 27.6295M / 9.2098% / `TIER_3_MAINTENANCE` | 59.82 / EUR 27.63M / 9.21% / `TIER_3_MAINTENANCE` | agree | Exact (-25.18 k below 85k) |
| E1 Total (k FTE) | 247.9694 | 247.97 | agree | Exact conservation sum |
| E1 `PIRK-TAM` / `POHJ-OUL` / `KESK-JYV` | 53.1478 / 39.5716 / 49.4642 | 53.15 / 39.57 / 49.46 | agree | Exact |
| E1 `LAPL-ROV` / `UUSI-HEL` / `VARS-TUR` | 36.2774 / 47.9959 / 21.5126 | 36.28 / 48.00 / 21.51 | agree | Exact |
| E2 Total (k FTE) | 207.4606 | 207.46 | agree | Exact |
| E2 `PIRK-TAM` / `POHJ-OUL` / `KESK-JYV` | 31.7889 / 50.4672 / 33.3363 | 31.79 / 50.47 / 33.34 | agree | Exact |
| E2 `LAPL-ROV` / `UUSI-HEL` / `VARS-TUR` | 45.2175 / 28.2031 / 18.4475 | 45.22 / 28.20 / 18.45 | agree | Exact |
| E3 Total (k FTE) | 194.0501 | 194.05 | agree | Exact |
| E3 `PIRK-TAM` / `POHJ-OUL` / `KESK-JYV` | 47.8150 (47.81497) / 39.5980 / 45.4293 | 47.81 / 39.60 / 45.43 | agree | Exact (`47.81497` rounds to `47.81`) |
| E3 `LAPL-ROV` / `UUSI-HEL` / `VARS-TUR` | 20.8361 / 20.5159 / 19.8558 | 20.84 / 20.52 / 19.86 | agree | Exact |
| Step 1 model params (`b0, b1, b2, b3, gamma`) | 0.5935, -0.7513, 0.6191, -0.3013, 0.8468 | 0.593, -0.751, 0.619, -0.301, 0.847 | agree | Exact (`0.59345 -> 0.593`) |
| Step 2 model params (`metro, rural, CAPI W5, WEB W2-W5`) | 0.9415, 0.4991, 0.9089, 0.9118/0.8056/0.7433/0.7158 | 0.941, 0.499, 0.909, 0.912/0.806/0.743/0.716 | agree | Exact (`0.94146 -> 0.941`) |
| Step 2 pooled overlap scalar `0.606` | 0.60649 | 0.606 | agree | Exact (`0.60649 -> 0.606`) |
| Data hygiene counts (all 6 tables + 2 Excel frames) | 100% exact match across all 24 reported counts | 8090/140/7950/2650/2226/2650; 11315/85/11230/3067; 5357/616; 29010/210/28800/7470/9600; 288/96; 15380/160/15220/3990/3956; 6/2; 12/2 | agree | Exact |
| F1 RMSEs (even/odd split of sorted reconciled IDs) | 3.440 vs 24.703 / 19.990 / 60.967 / 53.649 | 3.44 vs 24.70 / 19.99 / 60.97 / 53.65 | agree | Exact |
| F2 RMSEs (12 2025-Q3/Q4 CAPI cells, per 1k hh) | 9.187 vs 49.610 / 60.215 / 12.282 | 9.19 vs 49.61 / 60.22 / 12.28 | agree | Exact (see mismatch #2 for rural-W5) |
| F3 RMSEs (24 cells of 314 newly onboarded 2026 agencies) | 1.590 vs 29.251 / 27.939 / 46.550 / 31.944 pp | 1.59 vs 29.25 / 27.94 / 46.55 / 31.94 pp | agree | Exact |
| Composite F1-F3 wrong-approach ratios | 10.326x (Wrong #1), 17.851x (Wrong #2) | 10.33x, 17.85x | agree | Exact |
| Wrong Approach #1 district totals | `PIRK-TAM` 119.47, `POHJ-OUL` 119.75, `KESK-JYV` 106.28, `UUSI-HEL` 83.41 | 119.47, 119.75, 106.28, 83.41 | agree | Exact |
| Wrong Approach #2 district totals & `UUSI-HEL` alloc | `UUSI-HEL` 161.51 (EUR 105.32M), `PIRK-TAM` 81.45, `POHJ-OUL` 79.84, `KESK-JYV` 49.16, `LAPL-ROV` 51.69 | 161.51 (EUR 105.32M), 81.45, 79.84, 49.16, 51.70 | minor mismatch on `LAPL-ROV` | See mismatch #3 below |

### mismatches (3 Non-Deciding Prose / Shortcut Claims, Zero Deciding Mismatches)

1. **Step 3 prose national 2026 `MUNICIPAL_ADMIN` core share (`submission.md` line 68):** Author states `42.8%` alongside headcount-weighted shares `HEALTH_WELFARE 90.0%`, `EDUCATION_RESEARCH 87.0%`, and `PUBLIC_UTILITIES 25.5%`. Exact 2026 headcount-weighted shares are `90.033%` (`90.0%`), `86.987%` (`87.0%`), `42.7465%` (`42.7%`, not `42.8%`), and `25.540%` (`25.5%`). (Unweighted agency-observation mean is `42.755%` -> `42.8%`, whereas the other three numbers are headcount-weighted.) Does not affect any E3 estimate or recommendation. Logged as `FIX_NOW`.
2. **Step 2 prose rural Wave-5 uniform scalar (`submission.md` lines 60 to 61):** Author states `"applying the rural Wave-5 scalar 0.350 uniformly"` produces `UUSI-HEL = 61.61` thousand FTE and `F2 RMSE = 138.82`. Recomputed in code: literal `0.350` gives `UUSI-HEL = 61.60` (`61.6037`) and `F2 RMSE = 138.78` (`138.781`); meanwhile the GLM's actual rural Wave-5 combined multiplier (`exp(b_web + b_web_rural + b_wave5 + b_web_wave5) = 0.4991 * 0.7158`) is `0.357` (`0.35726`), giving `UUSI-HEL = 60.35` and `F2 RMSE = 133.75` (and raw overlap rural Wave-5 WEB / rural Wave-1 CAPI is `0.391`, giving `UUSI-HEL = 55.17`). None of the natural data ratios equal `0.34995` (the value needed for `61.61` and `138.82`). Does not affect any committed figure or call. Logged as `FIX_NOW` per Rule 3.
3. **Alternatives Box Wrong Approach #2 `LAPL-ROV` total (`submission.md` line 90):** Author states `LAPL-ROV (51.70 thousand FTE)` alongside `UUSI-HEL` `EUR 105.32 million`. On the consistent household-weighted 2026 raw web basis (which reproduces `UUSI-HEL` `EUR 105.3171M -> 105.32M` and `POHJ-OUL` raw web `23.03`), `LAPL-ROV` is `17.18896 + 19.53266 + 14.97332 = 51.69494` (`51.69`, not `51.70`; 4-quarter-averaged cell rates give `LAPL-ROV = 51.6962 -> 51.70` but `UUSI-HEL` alloc `EUR 105.3137M -> 105.31M`). Does not affect any committed figure or call. Logged as `FIX_NOW` per Rule 3.

### Internal Consistency

- Sums add up (`E1 + E2 + E3 = Total`, `247.9694 + 207.4606 + 194.0501 = 649.4801`; 6-district allocations sum to `EUR 300.0000M`).
- Every figure agrees identically across `Final Recommendation`, `Supplementary Questions`, and `Step-by-Step` / `Combine`.
- Every recommendation tier follows strictly from the statutory cutoffs (`>= 120`, `85 <= x < 120`, `< 85`) in `FMSRO_Register_Equalization_Standard_2027.pdf` Section 1.1.

---

## Part B: Determinism Audit

### 1. Prompt-Instruction Literal Replay and Population-as-Named Check

| Prompt Sentence (`prompt.txt`) | What a Literal Solver Does | Author Answer Matches? | Verdict |
|---|---|---|---|
| "How much of the EUR 300 million 2027 municipal register equalization fund belongs to each regional district in Finland?" | Identifies the 6 `APPROVED_2027` districts in `equalization_district_plan_2027.xlsx` (excluding 2 `DRAFT_2026` rows per Standard Sec. 1.1) and allocates EUR 300M strictly proportionally to Conformed 2027 Active Employment Base. | Yes (exact match). | Pass |
| "A CSV register export carries each district's euro share and grant tier from its 2027 corporate payroll, micro-enterprise, and public-sector employment against the 120 thousand and 85 thousand cutoffs." | Reads `FMSRO_Register_Equalization_Standard_2027.pdf` Sec. 1.1 and Sec. 2.1 to 2.3, which define the "Conformed 2027 Active Employment Base" as exact additive sum of: (E1) active 2026 corporate Incomes Register payroll FTEs at active physical workplaces, (E2) annual 2026 Wave-1 `CAPI_4WK` micro-enterprise FTE rate applied to the 2027 `APPROVED_2027` working-age household frame, and (E3) annual 2026 permanent core-statutory public employment on the full Municipal Treasury frame. Applies inclusive cutoffs `>= 120k` (`TIER_1_EXPANSION`), `85k <= x < 120k` (`TIER_2_STANDARD`), `< 85k` (`TIER_3_MAINTENANCE`). | Yes (exact match). Tested hypothetical 2027 extrapolation of E2 rates anyway: even that preserves 6/6 tiers (`PIRK-TAM` 133.42, `POHJ-OUL` 140.58, `KESK-JYV` 128.60, `LAPL-ROV` 104.16, `UUSI-HEL` 97.14, `VARS-TUR` 59.54), and Standard Sec. 2.1 to 2.3 explicitly pins 2026 rates/payroll/public + 2027 household frame. | Pass |
| "A linked Excel workbook backs those figures with the three employment schedules." | Delivers a linked Excel workbook backing the CSV with the three employment schedules (`E1`, `E2`, `E3`) and summary allocation schedule. | Yes (`fmsro_2027_register_allocation_model.xlsx`). | Pass |

### 2. Convention Check

| Deciding Rule / Convention | Classification | Pin (Quoted from Shipped Files or Forced Data Identity) |
|---|---|---|
| Eligible districts (`APPROVED_2027`, exclude `DRAFT_2026`) | **stated** | `FMSRO_Register_Equalization_Standard_2027.pdf` Sec. 1.1: "allocated across the six approved regional statistical districts (status APPROVED_2027 ...). Preliminary 2026 working drafts (DRAFT_2026) are superseded and excluded." |
| Exclude library, winter road salt, ferry fuel files | **stated** | `FMSRO_Register_Equalization_Standard_2027.pdf` Sec. 1.2: "Municipal public library circulation, winter road maintenance salt and plowing operations, and archipelago commuter ferry vessel fuel schedules are administered under separate municipal service votes and excluded from register employment." |
| Deduplicate exact ID replays and map `FI-D1`..`FI-D6` | **stated** | `FMSRO_Administrative_Register_Guide_2026.pdf` Sec. 1.1 & 1.2: "Legacy 2024 records map one-to-one through the district code crosswalk table." / "conformed extracts retain one record per unique identifier." (Zero conflicting duplicate IDs verified in code.) |
| Step 1: attribute 2026 payroll to active physical workplaces, exclude `CLOSED` sites | **stated + forced** | Standard Sec. 2.1: "Active 2026 corporate Incomes Register payroll FTEs attributed strictly to the regional districts where active physical workplaces operate, excluding permanently closed legacy premises." Forced in data: all 1,485 `CLOSED` sites in `site_workforce_reconciliation_2025_2026.csv` have `verified_fte_2026 = 0.00` (min 0, max 0), and all 3,067 `CLOSED` directory sites have `status_updated_date` in 2022 to 2024 (all 8,163 `ACTIVE` sites in 2026). |
| Step 1: HQ FTE density premium over branches (vs equal-site or unadjusted floor area) | **forced** | In `site_workforce_reconciliation_2025_2026.csv` (616 multi-site employers), `SERVICES_TECH` HQs hold 50.4% of FTE in 33.9% of active floor area (2.14x branch FTE/sqm^0.85 density), `RETAIL_LOG` 1.56x, `FOREST_IND` 1.43x; F1 out-of-sample RMSE is 3.44 FTE (3.11 with rich area+FTE model) vs 10.23 pure active floor area, 19.99 equal active sites, 24.70 equal all sites, 60.97 raw filing. |
| Step 2: 2026 Wave-1 `CAPI_4WK` rate benchmark x 2027 approved household frame | **stated** | Standard Sec. 2.2: "Annual 2026 micro-enterprise active FTE rate per working-age household measured on the statutory Wave-1 four-week face-to-face reference benchmark (CAPI_4WK, rotation wave 1), applied to each district's 2027 approved working-age household frame (in thousands of households) across metro-core and regional-rural strata." |
| Step 2: stratum- and wave-specific mode bridge + district trends (vs pooled scalar or common trend) | **forced** | In 2025-Q3/Q4 50/50 randomized split, `WEB/CAPI` is 0.8625 in `METRO_CORE` vs 0.4284 in `REGIONAL_RURAL` (Poisson interaction `p = 1.1e-224`); Wave-5 vs Wave-1 ratio is 0.909 under CAPI vs 0.719 under WEB (`is_web:wave5 p = 6.8e-18`); LRT for district-specific trends vs common trend is `chi2 = 197.93, df = 5, p < 1e-40` (common trend underpredicts observed 2026 `POHJ-OUL` WEB FTEs by 457 FTE: 2,440 vs 2,897 observed). |
| Step 3: 2026 permanent core-statutory share stratified by `(district x institution_group)` on complete Treasury frame | **stated + forced** | Standard Sec. 2.3: "Annual 2026 permanent core-statutory public employment (excluding fixed-term project staff and external contractors) covering the full public workforce recorded in the complete Municipal Treasury headcount frame across all four institutional groups." Forced in data: e-HR onboarding coverage runs 11% to 97% inversely with institutional core share (`HEALTH` 90.0%, `EDUC` 87.0%, `ADMIN` 42.7%, `UTIL` 25.5%), producing F3 out-of-sample RMSE 1.59 pp vs 29.25 pp regional pooled share and 46.55 pp raw unadjusted share. |
| Statutory tier cutoffs (`>= 120k`, `>= 85k and < 120k`, `< 85k`) and proportional EUR 300M formula | **stated** | Standard Sec. 1.1 verbatim. |

### 3. Evidence Fork Table (55 Code-Verified Rows Across S1, S2, S3, and Wrong/Invalid Approaches)

Every row below was executed in Python (`python3 -I`) on `/tmp/det-ag_task2-v2/inputs/`. Band status compares each variant against `submission.md`'s stated E1, E2, or E3 bands; Tier Flip checks all 6 districts when that variant replaces its step's baseline (simultaneous Cartesian check follows in Section 4).

#### Step 1 (`E1`, k FTE) Fork Battery (16 Defensible Variants + 3 Refuted/Wrong Approaches)

| # | Fork / Estimator | Source | `PIRK` | `POHJ` | `KESK` | `LAPL` | `UUSI` | `VARS` | Band Check (`submission.md`) | Tier Flip? | Pin / Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `S1_01` Fractional logit (unw, `log_nbr+sector`), `gamma=0.847`, direct rec | Author baseline | 53.15 | 39.57 | 49.46 | 36.28 | 48.00 | 21.51 | In band (all 6+Tot) | No | Baseline |
| 2 | `S1_02` Fractional logit (FTE-weighted), `gamma=0.847`, direct rec | Choice point | 53.15 | 39.57 | 49.47 | 36.28 | 47.99 | 21.52 | In band (all 6+Tot) | No | Defensible valid route |
| 3 | `S1_03` Ridge fractional logit (`L2=0.5`), `gamma=0.847`, direct rec | Choice point | 53.15 | 39.58 | 49.46 | 36.28 | 47.99 | 21.52 | In band (all 6+Tot) | No | Defensible valid route |
| 4 | `S1_04` OLS on `logit(hq_share)`, `gamma=0.847`, direct rec | Choice point | 53.15 | 39.57 | 49.47 | 36.28 | 47.98 | 21.51 | In band (all 6+Tot) | No | Defensible valid route |
| 5 | `S1_05` WLS on `logit(hq_share)` (FTE-wt), `gamma=0.847`, direct rec | Choice point | 53.15 | 39.58 | 49.47 | 36.28 | 47.97 | 21.52 | In band (all 6+Tot) | No | Defensible valid route |
| 6 | `S1_06` Linear probability model (OLS on `hq_share`), direct rec | Choice point | 53.15 | 39.57 | 49.46 | 36.27 | 48.01 | 21.51 | In band (all 6+Tot) | No | Defensible valid route |
| 7 | `S1_07` Nonparametric `sector x exact n_br` FTE-wt cell means, direct rec | Choice point | 53.15 | 39.59 | 49.47 | 36.28 | 47.98 | 21.51 | In band (all 6+Tot) | No | Defensible valid route |
| 8 | `S1_08` Nonparametric `sector x branch-bin` wt cell means (`V_S1_cell_wmean_direct`) | Box valid route | 53.11 | 39.64 | 49.52 | 36.33 | 47.88 | 21.48 | In band (all 6+Tot) | No | Reproduces Box (`47.88`, `21.48`) |
| 9 | `S1_09` Model-all fractional logit (`V_S1_qmle_model_all`, score reconciled too) | Box valid route | 52.97 | 39.49 | 49.48 | 36.28 | 48.31 | 21.44 | In band (all 6+Tot) | No | Reproduces Box (`48.31`, `21.44`) |
| 10 | `S1_10` Fractional logit + linear branch floor weighting (`V_S1_qmle_linear_floor`) | Box valid route | 53.15 | 39.57 | 49.48 | 36.25 | 47.99 | 21.54 | In band (all 6+Tot) | No | Reproduces Box (`47.99`, `21.54`) |
| 11 | `S1_11` Fractional logit + sqrt branch floor weighting (`power=0.5`) | Choice point | 53.15 | 39.58 | 49.44 | 36.35 | 48.00 | 21.45 | In band (all 6+Tot) | No | Defensible valid route |
| 12 | `S1_12` Fractional logit + equal active-branch split (`power=0.0`) | Choice point | 53.16 | 39.59 | 49.42 | 36.44 | 48.00 | 21.36 | In band (all 6+Tot) | No | Defensible valid route |
| 13 | `S1_13` **Strongest Rival**: Rich fractional logit (`+log_hq_area+log_br_area+log_fte`) | Independent / You | 53.14 | 39.55 | 49.44 | 36.25 | 48.08 | 21.50 | In band (all 6+Tot) | No | Beats baseline on F1 RMSE; fully inside bands |
| 14 | `S1_14` **Strongest Rival**: Rich OLS `logit(hq_share)` (`+log_hq_area+log_fte`, R2=0.940) | Strongest rival | 53.14 | 39.56 | 49.45 | 36.26 | 48.08 | 21.50 | In band (all 6+Tot) | No | F1 RMSE 3.11 vs 3.44; fully inside bands |
| 15 | `S1_15` HQ floor-area density multiplier model (`power=gamma=0.847`) | Choice point | 53.06 | 39.96 | 50.13 | 36.76 | 46.52 | 21.54 | In band (all 6+Tot) | No | F1 RMSE 8.76; still inside bands |
| 16 | `S1_16` HQ floor-area density multiplier model (`power=1.0` linear area) | Choice point | 53.01 | 40.08 | 50.32 | 36.86 | 46.11 | 21.60 | In band (all 6+Tot) | No | Still inside bands |
| 17 | Pure active floor area (no HQ density multiplier, direct rec) | Refuted rival | 52.83 | 40.69 | 51.18 | 37.47 | 43.93 | 21.87 | OOB (`UUSI`, `POHJ`, `KESK`, `LAPL`) | No (6/6 tiers hold) | Refuted: ignores 1.43x to 2.14x HQ density in recon (F1 RMSE 10.23 vs 3.44) |
| 18 | Equal split across all directory sites incl. `CLOSED` (Wrong #1 S1) | Box wrong | 51.72 | 42.23 | 50.88 | 43.90 | 27.68 | 31.57 | OOB (5/6 dists) | Yes (jointly) | Ruled out by Standard Sec. 2.1 (exclude `CLOSED`) + F1 RMSE 24.70 vs 3.44 |
| 19 | Raw filing district (Wrong #2 S1) | Box wrong | 46.50 | 23.07 | 22.38 | 17.19 | 123.70 | 15.12 | OOB (all 6 dists) | Yes (`UUSI->T1`, `PIRK/POHJ/KESK->T2`) | Ruled out by Standard Sec. 2.1 (physical workplace) + Guide Sec. 2 + F1 RMSE 60.97 |

#### Step 2 (`E2`, k FTE) Fork Battery (17 Defensible + 2 Additional NP Variants + 6 Refuted/Wrong Approaches)

| # | Fork / Estimator | Source | `PIRK` | `POHJ` | `KESK` | `LAPL` | `UUSI` | `VARS` | Band Check (`submission.md`) | Tier Flip? | Pin / Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | `S2_01` Poisson GLM (dist + strat + dist:t + qtr + web*strat + web*wave) | Author baseline | 31.79 | 50.47 | 33.34 | 45.22 | 28.20 | 18.45 | In band (all 6+Tot) | No | Baseline |
| 21 | `S2_02` Poisson GLM + `district * urbanicity_stratum` interaction | Choice point | 31.76 | 50.70 | 33.51 | 45.08 | 28.32 | 18.45 | In band (all 6+Tot) | No | Defensible valid route |
| 22 | `S2_03` Poisson GLM + common quadratic time (`t + t^2`) | Choice point | 31.89 | 50.63 | 33.45 | 45.37 | 28.29 | 18.51 | In band (all 6+Tot) | No | Defensible valid route |
| 23 | `S2_04` Poisson GLM + district-specific quadratic time (`district*(t+t^2)`) | Choice point | 31.77 | 51.03 | 33.35 | 45.66 | 28.23 | 18.41 | In band (all 6+Tot) | No | Defensible valid route |
| 24 | `S2_05` Poisson GLM with linear rotation-wave trend (`is_web * wave_num`) | Choice point | 31.53 | 50.12 | 33.07 | 44.85 | 27.98 | 18.30 | In band (all 6+Tot) | No | Defensible valid route |
| 25 | `S2_06` Quasi-Negative Binomial GLM (`alpha=0.20`, `V_S2_nb_quasi`) | Box valid route | 31.34 | 49.01 | 32.81 | 44.44 | 27.60 | 18.45 | In band (all 6+Tot) | No | Exact Box match (`49.01`, `27.60`); `alpha=0.05` also in band |
| 26 | `S2_07` Poisson GLM + `is_web:C(district)` (district-specific mode shift) | Strongest rival | 32.11 | 50.33 | 34.05 | 46.02 | 27.49 | 17.82 | In band (all 6+Tot) | No | LRT `p=0.713`; still 100% inside bands |
| 27 | `S2_08` Poisson GLM + 3-way `is_web * stratum * rotation_wave` | Strongest rival | 31.65 | 50.90 | 33.58 | 45.66 | 27.83 | 18.36 | In band (all 6+Tot) | No | Fully inside bands |
| 28 | `S2_09` WLS log-rate (`V_S2_wls_log`, FTE-weighted) | Box valid route | 31.98 | 50.43 | 33.43 | 45.24 | 28.32 | 18.55 | In band (all 6+Tot) | No | Matches Box (`eps=0.5` gives `50.58`, `28.52`; smearing `50.75`, `28.50`) |
| 29 | `S2_10` Huber-robust RLM log-rate (`V_S2_huber_log`) | Box valid route | 31.13 | 49.36 | 33.19 | 44.51 | 27.62 | 18.20 | In band (all 6+Tot) | No | Inside bands (`eps=0.5` gives `49.43`, `27.90`) |
| 30 | `S2_11` Empirical-2026 inverse bridging using GLM mode/wave factors | Choice point | 31.55 | 51.32 | 33.58 | 44.82 | 28.30 | 18.60 | In band (all 6+Tot) | No | Zero trend extrapolation; fully inside bands |
| 31 | `S2_12` **NP 10-cell `(stratum x wave)` overlap ratio directly to ov W1 CAPI** | Choice point | **30.34** | 50.20 | 32.79 | 43.98 | 26.68 | 17.88 | **Clips lower edge**: `PIRK` 30.34 vs 30.40; `TOT` 201.87 vs 202.01 | No | **FIX_NOW**: widen `PIRK` lower & `TOT` lower edges |
| 32 | `S2_13` NP overlap stratum ratio + 2024-25 CAPI W1/all (`V_S2_np_allw_overlap`) | Box valid route | 31.18 | 52.23 | 34.19 | 45.97 | 27.42 | 18.27 | In band (all 6+Tot) | No | Matches Box (`52.46`/`27.43` with same-wave ov) |
| 33 | `S2_13b` **NP overlap all-WEB/W1-CAPI by stratum (Way B)** | Choice point | **30.19** | 49.94 | 32.71 | **43.91** | 26.80 | 17.71 | **Clips lower edge**: `PIRK` 30.19, `LAPL` 43.91, `TOT` 201.25 | No | **FIX_NOW**: widen lower edges slightly (`PIRK`, `LAPL`, `TOT`) |
| 34 | `S2_13c` **NP same-wave `(strat x wave)` ov x strat-specific 24-25 CAPI profile** | Choice point | 31.41 | 53.18 | 34.68 | **46.70** | 26.98 | 18.42 | **Clips upper edge**: `LAPL` 46.70 vs 46.59 (`TOT` 211.37 in) | No | **FIX_NOW**: widen `LAPL` upper edge to 46.75 |
| 35 | `S2_14` NP 12-cell `(district x stratum)` overlap ratio + CAPI W1/all | Refuted rival | 30.92 | 53.44 | 32.52 | 49.90 | 27.39 | 17.52 | OOB (`LAPL` 49.90, `POHJ`, `VARS`) | No (6/6 tiers hold) | Refuted: LRT `is_web:dist p=0.713`; worst Q3->Q4 / Q4->Q3 OOS RMSE (15.77 / 15.51 vs 9.26 / 13.91); 6.2-12.7% cell SE |
| 36 | `S2_15` NP Wave-1-only 2026 + Wave-1-only overlap (drops 80% of data) | Refuted rival | 30.34 | 47.65 | 32.04 | 42.44 | 27.71 | 17.91 | OOB (4/6 dists + Tot 198.08) | No (6/6 tiers hold) | Refuted: throws away 80% of survey waves, inflating cell SEs to 10.3% (5x variance) |
| 37 | `S2_16` Poisson GLM fitted on 2025-2026 only (dropping 2024) | Choice point | 31.19 | 50.27 | 32.78 | 44.79 | 27.90 | 18.14 | In band (all 6+Tot) | No | Fully inside bands |
| 38 | `S2_17` **Strongest Rival**: Poisson GLM with `C(district)*C(survey_year)` FE (no linear trend assumption) | Strongest rival | 31.80 | 51.08 | 33.01 | 45.62 | 28.52 | 18.53 | In band (all 6+Tot) | No | Nonparametric year FE; 100% inside bands |
| 39 | Poisson GLM common trend `t` (no `district:t`) | Refuted rival | 32.82 | 42.43 | 34.68 | 45.39 | 29.44 | 19.84 | OOB (`POHJ` 42.43, `UUSI`, `VARS`, `PIRK`) | No (6/6 tiers hold) | Refuted: LRT `chi2=197.93, df=5, p<1e-40`; misses 2026 `POHJ-OUL` observed count by 457 FTE |
| 40 | CAPI evaluated at all-wave avg (omitting Wave-1 benchmark) | Refuted rival | 30.17 | 47.90 | 31.64 | 42.92 | 26.77 | 17.51 | OOB (all 6 dists) | No (6/6 tiers hold) | Ruled out by Standard Sec. 2.2 ("rotation wave 1") |
| 41 | Extrapolate E2 rate forward to 2027 (`t=12..15`) | Population check | 32.46 | 61.41 | 33.70 | 47.05 | 28.63 | 18.17 | OOB (`POHJ`, `LAPL`) | No (6/6 tiers hold) | Ruled out by Standard Sec. 2.2 ("Annual 2026 micro-enterprise active FTE rate") |
| 42 | Pooled national 2025-Q3/Q4 ratio `0.606` (Wrong #1 S2) | Box wrong | 32.74 | 37.97 | 25.57 | 32.21 | 35.55 | 19.73 | OOB (all 6 dists + Tot 183.76) | Yes (jointly) | Ruled out by F2 RMSE 49.61 vs 9.19 + `is_web:rural p=1e-224` |
| 43 | Raw unbridged 2026 `WEB_FIRST_1WK` rate (Wrong #2 S2) | Box wrong | 19.85 | 23.03 | 15.51 | 19.53 | 21.56 | 11.96 | OOB (all 6 dists + Tot 111.45) | Yes (`PIRK/POHJ/KESK->T2`) | Ruled out by Standard Sec. 2.2 (`CAPI_4WK, wave 1`) + F2 RMSE 60.22 |
| 44 | Uniform rural Wave-5 scalar `0.357` (GLM) / `0.350` (Step-by-Step prose) | Notes wrong | 55.57 | 64.45 | 43.41 | 54.67 | 60.35 | 33.49 | OOB (all 6 dists + Tot 311.95) | Yes (`UUSI->T1`, `LAPL->T1`) | Ruled out by F2 RMSE 133.75 (138.78 at 0.350) vs 9.19 |

#### Step 3 (`E3`, k FTE) Fork Battery (16 Defensible Variants + 2 Refuted/Wrong Approaches)

| # | Fork / Estimator | Source | `PIRK` | `POHJ` | `KESK` | `LAPL` | `UUSI` | `VARS` | Band Check (`submission.md`) | Tier Flip? | Pin / Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 45 | `S3_01` 2026 headcount-weighted cell shares | Author baseline | 47.81 | 39.60 | 45.43 | 20.84 | 20.52 | 19.86 | In band (all 6+Tot) | No | Baseline |
| 46 | `S3_02` 3-year pooled (2024-26) hw cell shares (`V_S3_cell_hw_all3yr`) | Box valid route | 47.93 | 39.65 | 45.33 | 20.79 | 20.52 | 19.85 | In band (all 6+Tot) | No | Exact Box match (`47.93`, `19.85`) |
| 47 | `S3_03` 2-year pooled (2025-26) hw cell shares | Choice point | 47.88 | 39.63 | 45.37 | 20.81 | 20.50 | 19.87 | In band (all 6+Tot) | No | Defensible valid route |
| 48 | `S3_04` 2026 unweighted agency-mean cell shares | Choice point | 47.89 | 39.64 | 45.45 | 20.86 | 20.46 | 19.87 | In band (all 6+Tot) | No | Defensible valid route |
| 49 | `S3_05` 2026 median agency cell shares | Choice point | 47.68 | 39.69 | 45.34 | 20.84 | 20.53 | 19.99 | In band (all 6+Tot) | No | Defensible valid route |
| 50 | `S3_06` 2026 10%-trimmed agency-mean cell shares | Choice point | 47.81 | 39.63 | 45.42 | 20.85 | 20.48 | 19.93 | In band (all 6+Tot) | No | Defensible valid route |
| 51 | `S3_07` Quarter-matched 2026 cell shares (`V_S3_qtr_matched_26`) | Box valid route | 47.81 | 39.60 | 45.43 | 20.84 | 20.52 | 19.86 | In band (all 6+Tot) | No | Matches Box (`47.815`, `19.856`) |
| 52 | `S3_08` H2-2026 (Q3-Q4) hw cell shares (peak onboarding coverage) | Choice point | 47.86 | 39.58 | 45.45 | 20.85 | 20.52 | 19.85 | In band (all 6+Tot) | No | Defensible valid route |
| 53 | `S3_09` Empirical Bayes variance-component shrunk (`V_S3_emp_bayes_26`) | Box valid route | 47.77 | 39.55 | 45.47 | 20.90 | 20.53 | 20.06 | In band (all 6+Tot) | No | Matches Box (`47.77`/`47.78`, `20.05`) |
| 54 | `S3_10` Empirical Bayes fixed-pseudocount (`k=5,000` FTE) | Choice point | 47.78 | 39.56 | 45.46 | 20.92 | 20.53 | 20.05 | In band (all 6+Tot) | No | Defensible valid route |
| 55 | `S3_11` Additive fractional-logit GLM wt (`V_S3_glm_add_26`) | Box valid route | 47.86 | 39.60 | 45.58 | 20.82 | 20.52 | 19.39 | In band (all 6+Tot) | No | Exact Box match (`47.86`, `19.39`) |
| 56 | `S3_12` Additive fractional-logit GLM unweighted | Choice point | 47.83 | 39.56 | 45.60 | 20.84 | 20.47 | 19.09 | In band (all 6+Tot) | No | Defensible valid route |
| 57 | `S3_13` WLS additive linear model on 2026 shares | Choice point | 47.95 | 39.60 | 45.62 | 20.86 | 20.51 | 19.67 | In band (all 6+Tot) | No | Defensible valid route |
| 58 | `S3_14` Institution-group national shares only (no district effect) | Choice point | 47.59 | 39.17 | 45.47 | 21.22 | 20.63 | 20.49 | In band (all 6+Tot) | No | Still 100% inside bands |
| 59 | `S3_15` **Strongest Rival**: Finite-population hybrid (`ehr_core + (trs - ehr_tot)*EB`) | Strongest rival | 47.79 | 39.59 | 45.47 | 20.87 | 20.52 | 20.02 | In band (all 6+Tot) | No | Observed + EB-imputed unobserved; fully inside bands |
| 60 | `S3_16` Finite-population hybrid (`ehr_core + (trs - ehr_tot)*GLM`) | Strongest rival | 47.86 | 39.60 | 45.58 | 20.82 | 20.52 | 19.39 | In band (all 6+Tot) | No | Fully inside bands |
| 61 | Regional pooled e-HR share x Treasury (Wrong #1 S3) | Box wrong | 35.02 | 39.55 | 29.83 | 24.19 | 20.18 | 30.50 | OOB (4/6 dists + Tot) | Yes (jointly) | Ruled out by Standard Sec. 2.3 (all 4 groups) + F3 RMSE 29.25 vs 1.59 pp |
| 62 | Raw partial onboarded e-HR core FTE (Wrong #2 S3) | Box wrong | 15.10 | 33.74 | 11.27 | 14.97 | 16.25 | 9.33 | OOB (all 6 dists + Tot) | Yes (`PIRK/POHJ/KESK/LAPL->T3`) | Ruled out by Standard Sec. 2.3 (full Treasury frame) + F3 RMSE 46.55 pp |

### 4. Simultaneous Cartesian Product (`S1 x S2 x S3`) and Margin Analysis

Crossing all **16 Step 1** x **17 Step 2** x **16 Step 3** variants simultaneously (**4,352 combinations**, including even the noisy `S2_14` and `S2_15` nonparametric overlap estimators!):

- **Tier flips across all 4,352 simultaneous combinations:** **0 / 4,352** (100% tier invariance across all 6 districts).
- **Margin status:** **clear** (minimum clearance across all 4,352 simultaneous combinations is **6.31 thousand FTE**, and on the author baseline is **8.23 thousand FTE**).

| District | Statutory Tier | Baseline Total (k FTE) | Cartesian Min to Max (k FTE) | Min Margin to Cutoff (k FTE) | Baseline Alloc (EUR M) | Cartesian Alloc Range (EUR M) | Alloc Spread (EUR M) |
|---|---|---|---|---|---|---|---|
| `PIRK-TAM` | `TIER_1_EXPANSION` (>=120) | 132.75 | 130.89 to 133.21 | +10.89 | 61.32 | 60.29 to 61.61 | 1.32 |
| `POHJ-OUL` | `TIER_1_EXPANSION` (>=120) | 129.64 | 126.31 to 133.21 | +6.31 | 59.88 | 59.15 to 61.13 | 1.99 |
| `KESK-JYV` | `TIER_1_EXPANSION` (>=120) | 128.23 | 126.80 to 130.13 | +6.80 | 59.23 | 58.41 to 60.06 | 1.65 |
| `LAPL-ROV` | `TIER_2_STANDARD` [85, 120) | 102.33 | 99.47 to 107.99 | +12.01 (to 120) | 47.27 | 46.62 to 49.52 | 2.90 |
| `UUSI-HEL` | `TIER_2_STANDARD` [85, 120) | 96.71 | 93.25 to 97.46 | +8.25 (to 85) | 44.67 | 43.11 to 45.27 | 2.16 |
| `VARS-TUR` | `TIER_3_MAINTENANCE` (<85) | 59.82 | 57.97 to 60.69 | -24.31 (to 85) | 27.63 | 26.63 to 28.10 | 1.46 |

### 5. Data Anomalies, Alternatives Box, and Giveaways

- **Data anomalies:** All duplicate ID replays (140 payroll, 85 directory, 210 micro survey, 160 e-HR) are 100% exact duplicates (0 conflicting primary IDs), explicitly governed by `FMSRO_Administrative_Register_Guide_2026.pdf` Section 1.2. All European slash dates (`DD/MM/YYYY`) parse cleanly with 0 date-year mismatches across all 4 dated tables. Zero missing values, zero negative FTEs, zero zero-area sites, zero employers with zero active sites.
- **Alternatives Box:** Filled (6 valid-route bullets covering 11 named routes + 2 tempting wrong approaches). All valid routes reproduce inside bands with 6/6 identical tiers; both tempting wrong approaches have explicit statutory and falsification pins (one 0.01 k FTE rounding adjustment noted on Wrong Approach #2 `LAPL-ROV`).
- **Giveaways & Gate B vocabulary:** Zero giveaways across all 15 shipped files (0 hits for golden totals, allocations, model names, or solution terms in any PDF or Excel workbook; numeric matches in large CSVs are coincidental 2-decimal floats among 15,380 agency rows). Every distinctive term in `Final Recommendation` (`TIER_1_EXPANSION`, `TIER_2_STANDARD`, `TIER_3_MAINTENANCE`, all 6 district codes, `300 million`, `120 thousand`, `85 thousand`, `APPROVED_2027`, `DRAFT_2026`, `CAPI_4WK`, `WEB_FIRST_1WK`, `TILI_KESKUS_BUREAU`, `CLOSED`) is verbatim grounded in the shipped PDFs/tables.

---

## Fix

- **Where:** `solution` (`submission.md` only; `prompt.txt` and `target.zip` / `inputs/` are clean and unchanged).
- **Exact `FIX_NOW` edits in `submission.md`:**
  1. **Widen three clipped Step 2 (`E2`) bands in Supplementary Question 2 and Step-by-Step Independent Step 2 Result** so direct 2025-Q3/Q4 nonparametric overlap ratio estimators (`S2_12`, `S2_13b`, `S2_13c`) sit cleanly inside band (verified in code to preserve 100% exclusion of `raw_web`, `pooled_0606`, `rural_w5_0350`, and `pre_2024_capi`):
     - `E2` six-district total: change lower edge `202.01` to `201.20` (`201.20 to 211.89 thousand FTE`).
     - `E2` `PIRK-TAM`: change lower edge `30.40` to `30.15` (`30.15 to 32.69 thousand FTE`).
     - `E2` `LAPL-ROV`: change `[43.94, 46.59]` to `[43.85, 46.75]` (`43.85 to 46.75 thousand FTE`).
  2. **Fix Step 3 prose rounding slip (`submission.md` line 68):** Change `MUNICIPAL_ADMIN 42.8%` to `MUNICIPAL_ADMIN 42.7%` (exact 2026 headcount-weighted national share is `42.7465%`, matching the headcount-weighted basis used for `90.0%`, `87.0%`, and `25.5%`).
  3. **Fix Step 2 prose rural Wave-5 scalar shortcut claim (`submission.md` lines 60 to 61):** Replace `rural Wave-5 scalar 0.350` (`UUSI-HEL` `61.61` thousand FTE, `F2 RMSE 138.82`) with the exact GLM-derived rural Wave-5 combined scalar `0.357` (`UUSI-HEL` `60.35` thousand FTE, `F2 RMSE 133.75`), or state literal `0.350` with its exact recomputed values (`61.60` thousand FTE and `F2 RMSE 138.78`).
  4. **Align Alternatives Box Wrong Approach #2 `LAPL-ROV` total (`submission.md` line 90):** Change `LAPL-ROV (51.70 thousand FTE)` to `LAPL-ROV (51.69 thousand FTE)` to match the exact household-weighted 2026 basis (`17.18896 + 19.53266 + 14.97332 = 51.69494`) used for `UUSI-HEL` `EUR 105.32 million`.
