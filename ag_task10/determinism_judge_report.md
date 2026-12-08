# Holistic Audit v4 Determinism Check Report (Pass 2): ag_task10

## Summary Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (single Step 2 prose wording correction in `submission.md`; zero changes to `prompt.txt` or `target.zip`)
- **Audit Scope:** Holistic Audit v4 Step 0, Part A, and Part B ONLY (plus Gates A-E house supplement); no difficulty pricing (Parts C-D / Gates F-H omitted in determinism mode)
- **Workspace Audited:** `/tmp/holistic-ag_task10-determinism-i85ec4iu`
- **Manifest MD5s:**
  - `prompt.txt`: `c71e4bc8e89ae21977b83541c971f3dd`
  - `target.zip`: `01e8655cc34e019a14c198a094dba0a0`
  - `submission.md`: `baf181126fea865bb49e1f1b62310b68`
- **correctness:** `pass_with_prose_defect` (all deciding figures, tables, bands, rivals, and F1/F2/F3 values reproduce; one Step 2 rival-consequence clause is factually inaccurate as written)
- **figures_checked:** `62` (all 7 zone capital/area/cost/gross/recovery/margin/tier figures, 3 critical components and bands, 3 portfolio aggregates and bands, 6 data-conformation counts, 10 rival figures, 9 falsification metrics)
- **mismatches:** `0` on deciding figures; `1` non-decisive Step-by-Step prose misstatement (Step 2 claims single-zone linear `H` OLS `18.85 ksqm` flips `SOGN-YTRE` above Capital Injection, whereas `18.85 > 18.56` moves `SOGN-YTRE` deeper into Capital Injection at `-31.28 NOK M` when substituted alone)
- **decision_reproduces:** `yes` (exact 7-zone descending rank order, exact 2 Adequate / 2 Watchlist / 3 Capital Injection tier slate, `61.66 NOK M` shortfall, `20.50 NOK M` unweighted mean margin)
- **determinism:** `pinned`
- **unpinned_forks:** `0`
- **giveaway check:** `PASS` (zero golden answers, zero methodology keywords, zero deliverable copies or solver scripts in any of the 12 shipped input files)

---

## Step 0: Pre-Flight Checks

1. **Golden present:** PASS. All four written answer fields (`Final recommendation`, `Answers to the supplementary questions`, `Critical components`, `Step-by-step solution`) contain concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 staged input files match `audit_prompt.md` and ground every entity (`Vestland Kystgjensidig Forsikring`, `VKF-2027-02`, `VKF-AGG-2027`, `Norsk Naturskadepool`, `Finanstilsynet`, 7 canonical zones `BERGEN-S` through `SUNN-KYST`, legacy codes `VK-Z1` through `VK-Z7`, 2014-2025 coastal storms, 2008/09-2025/26 NAO and inland claims, active 2026-10-31 policies).

---

## Part A: Solution Correctness & Gate A

### 1. Independent Derivation vs. Author Values

All figures were independently derived in Python (`python3 -I`) from `/tmp/holistic-ag_task10-determinism-i85ec4iu/inputs/` prior to comparison.

#### Data Conformation (Step 1)
- `active_policy_register_2026.csv`: `23,240` rows total, `5,810` active (`policy_status == 'ACTIVE'`, `snapshot_date == '2026-10-31'`), `5,810` legacy-coded (`VK-Z*`, `31-10-2023`) rows. Active insured floor area sums match `Zone_Capital_Register` (`active_insured_floor_ksqm`) to `3.55e-15`. **Exact match.**
- `historical_storm_claims_2014_2025.csv`: `40,252` closed claims (`CLOSED_PAID`), `64` storms, `32,948` legacy rows. **Exact match.**
- `coastal_storm_surge_gauges_2014_2025.csv`: `448` storm-zone readings (`64 x 7`), `231` active (`peak_surge_m > 0.7 m`, `dmg_ksqm > 0`), `217` zero-surge (`peak_surge_m == 0`, `dmg_ksqm == 0`). **Exact match.**
- `municipal_cadastre_elevation_2026.csv`: `84` rows (`7 zones x 4 municipalities x 3 elevation bands`). **Exact match.**
- `north_atlantic_nao_monthly_2008_2026.tsv`: `216` rows (`18` underwriting years `2008/09`-`2025/26`). **Exact match.**
- `inland_peril_claims_2008_2026.csv`: `5,022` closed claims (`CLOSED_PAID`), all in Sep-Dec across 3 listed inland perils. **Exact match.**
- `zone_underwriting_register.xlsx`: `7` `ACTIVE` 2027 zone rows (`4` `DRAFT_2026` dropped) and `1` `ACTIVE` treaty `VKF-AGG-2027` (`A = 155.0`, `L = 175.0 NOK M`; `1` `EXPIRED` 2026 dropped). Three corporate administration files (`branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, `bergen_hq_fleet_mileage_2026.json`) properly excluded. **Exact match.**

#### Critical Components & Portfolio Aggregates

| Quantity | Independent Derivation | Author Value | Author Band | Status |
|---|---:|---:|---|---|
| C1: `SOGN-YTRE` 1-in-200 Inundated Area (`ksqm`) | `18.5581` -> `18.56` (SLSQP simplex OLS) | `18.56` | `18.53` to `18.67` | Agree (exact) |
| Total 7-Zone Inundated Area `R_200` (`ksqm`) | `82.1516` -> `82.15` | `82.15` | - | Agree (exact) |
| `SOGN-YTRE` Elevation Shares (`w_0`, `w_1`) | `52.14%`, `41.64%` (`w_2 = 6.22%`) | `52.1%`, `41.6%` | - | Agree (exact) |
| C2: Regional Hinge `K`, `beta`, `mult_200`, `base_BERGEN` | `22.898`, `0.23648`, `1.61195x`, `5.3900` | `22.90`, `0.2365`, `1.6119x`, `5.390` | - | Agree (exact) |
| C2: `BERGEN-S` Unit Repair Cost (`NOK k/sqm`) | `8.6884` -> `8.69` | `8.69` | `8.67` to `8.72` | Agree (exact) |
| Total 7-Zone Gross Surge Loss (`NOK M`) | `643.5585` -> `643.56` | `643.56` | - | Agree (exact) |
| C3: Pre-Winter Inland Loss at `NAO_200 = 2.40` (`NOK M`) | `264.65` (`quad_hinge`), `265.02` (`pos_quad`), `264.62` (`LOWESS 0.5`), 9-model mean `264.27` / median `264.65` | `264.47` | - | Agree (within nonlinear consensus) |
| C3: Remaining Coastal-Surge Treaty Pool (`NOK M`) | `65.35` (`quad_hinge`), `64.98` (`pos_quad`), 9-model range `59.91` to `71.43` | `65.53` | `59.91` to `72.65` | Agree (center of band) |
| Portfolio Unweighted Mean Net Margin (`NOK M`) | `20.50` (`20.4959` at `Rem=65.53`; `20.47` at `quad_hinge`) | `20.50` | `19.29` to `21.74` | Agree (exact) |
| Total Solvency Capital Shortfall (`NOK M`) | `61.66` (`61.6570` at `Rem=65.53`; `61.77` at `quad_hinge`) | `61.66` | `55.16` to `67.56` | Agree (exact) |

#### Zone-by-Zone Schedule (Supplementary Q1)

| Rank | Zone | Cap (NOK M) | Area (Indep / Auth) | Unit Cost (Indep / Auth) | Gross Loss (Indep / Auth) | Recovery (Indep @65.53 / Auth) | Net Margin (Indep @65.53 / @65.35 / Auth) | Author 216-Combo Band | Tier |
|---:|---|---:|---|---|---|---|---|---|---|
| 1 | `ROMS-BUKT` | 146.00 | 5.83 / 5.83 | 7.20 / 7.20 | 41.96 / 41.96 | 4.27 / 4.27 | 108.31 / 108.30 / 108.31 | 107.62 to 109.00 | Adequate |
| 2 | `HAUG-NES` | 106.00 | 6.67 / 6.67 | 7.48 / 7.48 | 49.94 / 49.94 | 5.08 / 5.08 | 61.15 / 61.13 / 61.15 | 60.24 to 61.74 | Adequate |
| 3 | `NORD-FJORD` | 81.00 | 8.00 / 8.00 | 7.23 / 7.23 | 57.79 / 57.79 | 5.88 / 5.88 | 29.09 / 29.07 / 29.09 | 28.32 to 30.07 | Watchlist |
| 4 | `SUNN-KYST` | 81.50 | 10.99 / 10.99 | 7.59 / 7.59 | 83.41 / 83.41 | 8.49 / 8.49 | 6.58 / 6.56 / 6.58 | 5.14 to 7.97 | Watchlist |
| 5 | `HARD-FJORD` | 122.00 | 18.47 / 18.47 | 7.97 / 7.97 | 147.17 / 147.17 | 14.98 / 14.98 | -10.19 / -10.23 / -10.19 | -12.52 to -7.55 | Capital Injection |
| 6 | `BERGEN-S` | 86.00 | 13.63 / 13.63 | 8.69 / 8.69 | 118.40 / 118.40 | 12.06 / 12.06 | -20.35 / -20.38 / -20.35 | -21.87 to -17.72 | Capital Injection |
| 7 | `SOGN-YTRE` | 99.00 | 18.56 / 18.56 | 7.81 / 7.81 | 144.87 / 144.87 | 14.75 / 14.75 | -31.12 / -31.16 / -31.12 | -33.72 to -29.13 | Capital Injection |

### 2. Internal Consistency & Verification of Rival/Falsification Claims (Part A Step 5)

- **Cross-block consistency:** Every deciding figure, band, and tier matches identically across Final Recommendation, Supplementary Q1/Q2, Critical Components, and Step-by-Step.
- **Arithmetic additivity:** Rounded areas sum to `82.15`; unrounded gross losses sum to `643.56` (`643.54` rounded sum, `0.02` rounding diff); unrounded recoveries sum to `65.53` (`65.51` rounded sum, `0.02` rounding diff); unweighted mean margin = `20.50`; shortfall `10.19 + 20.35 + 31.12 = 61.66`; nearest hurdle margin = `NORD-FJORD` (`35.0 - 29.09 = 5.91 NOK M`).
- **Rival & falsification numbers verified in code:**
  - Reflex route (`cadastre + dmg-weighted zone mean + unconditional inland`): `SOGN-YTRE = 67.27`, `BERGEN-S = 44.47`, `HARD-FJORD = 57.45`, `0` Capital Injection. **Exact match.**
  - Standard route (`linear H + non-negative-slope local-damage reg + linear NAO`): `SOGN-YTRE = 17.30`, `BERGEN-S = 28.70`, `HARD-FJORD = 31.96`, `0` Capital Injection. **Exact match.**
  - C1 rival areas (`SOGN-YTRE`): cadastre `9.17 ksqm`, pooled deconvolution `12.47 ksqm`, single-zone linear `H` OLS `18.85 ksqm`. **Exact match on values.**
  - C2 rival unit costs (`BERGEN-S`): damage-weighted historical zone mean `5.97 NOK k/sqm`, non-negative-slope single-zone local-damage regression `6.24 NOK k/sqm` (raw slope is `-0.15165`, so non-negative clipping yields unweighted storm-zone mean `6.2443 -> 6.24`). Both flip `BERGEN-S` above `0.0 NOK M` (`+16.11` and `+12.36`). **Exact match.**
  - C3 rival inland projections: unconditional 18-yr mean `117.34 NOK M` -> `175.00 NOK M` remaining (`HARD-FJORD = +14.85`); linear NAO OLS `211.46 NOK M` -> `118.54 NOK M` remaining (`HARD-FJORD = +1.93`). Both flip `HARD-FJORD` above `0.0 NOK M`. **Exact match.**
  - Falsification metrics:
    - F1 (WAPE on `SOGN-YTRE`, `H >= 2.30 m`, `n=19`): golden `1.32%`, linear `H` `2.64%`, pooled `38.99%`, cadastre `64.83%`. **Exact match.**
    - F2 (MAPE on `R_s >= 55 ksqm`, `n=35`): golden `1.64%`, non-negative local-damage reg `12.76%`, dmg-weighted zone mean `14.76%`. **Exact match.**
    - F3 (WAPE on `NAO_DJF >= 1.70`, `n=5`): linear NAO `13.22%`, unconditional mean `46.50%`, golden nonlinear `~0.8%-1.2%` (`1.13%` reported). Composite sums: golden `1.32 + 1.64 + 1.13 = 4.09%`, linear `2.64 + 12.76 + 13.22 = 28.62%`, one-fact `38.99 + 12.76 + 13.22 = 64.97%`, reflex `64.83 + 14.76 + 46.50 = 126.09%`. **Exact match.**
- **Prose defect caught (`FIX_NOW` in `submission.md` Step 2):**
  Step 2 states: *"By contrast, municipal cadastre weighting understates `SOGN-YTRE` at `9.17 ksqm`, pooled all-zone deconvolution yields `12.47 ksqm`, and single-zone linear `H` OLS yields `18.85 ksqm`, flipping `SOGN-YTRE` above Capital Injection."*
  In code:
  - Municipal cadastre (`9.17 ksqm`) alone moves `SOGN-YTRE` to `+34.81 NOK M` (flips above Capital Injection).
  - Pooled deconvolution (`12.47 ksqm`) alone moves `SOGN-YTRE` to `+16.54 NOK M` (flips above Capital Injection).
  - Single-zone linear `H` OLS (`18.85 ksqm`) alone moves `SOGN-YTRE` to **`-31.28 NOK M`** (deeper INTO Capital Injection, since `18.85 > 18.56` increases gross loss; it swaps ranks 5-6 between `BERGEN-S` at `-7.98` and `HARD-FJORD` at `-8.82`, violates the mandated `Stage_Damage_Schedule`, and falls outside the `18.53-18.67` ksqm band, while flipping `SOGN-YTRE` above `0.0` only when combined with local C2 and linear C3 in the full standard route). Attaching `, flipping SOGN-YTRE above Capital Injection` directly after `single-zone linear H OLS yields 18.85 ksqm` is factually false as written and should be repaired in `submission.md` Step 2.

---

## Part B: Determinism, Fork Battery, Anomalies, Giveaway Check & Gates B-E

### 1. Gates B-E Assessment
- **Gate B (Every decisive fact & vocabulary grounded):** PASS. Every parameter (`Allocated_Capital`, `A_z`, `H_200`, `NAO_200 = 2.40`, stage-damage `threshold`/`slope`/`cap` and formula, treaty `A = 155.0`, `L = 175.0`, incremental recovery formula, pro-rata allocation, hurdles `0.0` and `35.0 NOK M`, unweighted mean, shortfall, descending rank, legacy zone crosswalk, mixed date cutover) is explicitly filed in `VKF_ORSA_Catastrophe_Standard_2027.pdf`, `Actuarial_Data_Cutover_Note_2024.pdf`, and `zone_underwriting_register.xlsx`. Full-pack grep confirms every distinctive term in Final Recommendation appears verbatim in shipped inputs.
- **Gate C (Uniquely forced & margin robustness):** PASS. Across 33 coded forks (all 10 required dimensions) and 10 parameter perturbations, zero defensible forks flip any adequacy tier or rank order. Nearest zone to any hurdle is `NORD-FJORD` (`5.91 NOK M` below `35.0`), followed by `SUNN-KYST` (`6.58 NOK M` above `0.0`) and `HARD-FJORD` (`10.19 NOK M` below `0.0`).
- **Gate D (Analytical hardness, not semantic ambiguity):** PASS. Every model choice (per-zone stage-damage deconvolution, simultaneous regional demand surge, nonlinear positive-NAO inland loss) is pinned empirically by massive goodness-of-fit and stratified falsification margins, not interpretive wording.
- **Gate E (Prompt unambiguous on decision, method-open):** PASS. Prompt pins the decision question, exact output metrics, deliverables, and organization while keeping methodology open.

### 2. Evidence: Full 33-Row Coded Fork Table

All 33 forks were executed in `/tmp/holistic-ag_task10-determinism-i85ec4iu/work/full_fork_audit.py`.

| # | Category | Fork Specification | SOGN Area | BERGEN UC | Rem Pool | Mean Margin | Shortfall | Tier Flips | Rank Swap | Band Check & Pin / Refutation |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 0 | Baseline | Golden (C1 Simplex OLS, C2 Mult Hinge OLS, C3 264.47) | 18.56 | 8.69 | 65.53 | 20.50 | 61.66 | 0 | No | All in band |
| 1 | Estimand | C1 unconstrained NNLS (`BERGEN-S` `w_2=0`) | 18.52 | 8.64 | 65.53 | 22.14 | 51.83 | 0 | No | `BERGEN-S` max `H=2.80 < 3.00`; other 6 zones prove `sum(w)=0.992` & cadastre sums 100% across Bands 0-2; 0 flips |
| 2 | Estimand | C3 peril-by-peril `quad_hinge` sum (`E_in=264.74`) | 18.56 | 8.69 | 65.26 | 20.46 | 61.83 | 0 | No | All in band |
| 3 | Estimand | C3 `SON+DJF` NAO instead of `DJF_WINTER` | 18.56 | 8.69 | 0.00 | 11.13 | 105.37 | 1 | No | Refuted by Std 1.2 (`winter NAO_200=2.40`), `design_winter_nao`, `DJF_WINTER` tag, and `R^2` (`0.9888` vs `0.9336`); `SON+DJF` max `2.01` vs `DJF` max `2.48` |
| 4 | Window | C1 matched 2023-2025 historical snapshot `A_z` | 18.58 | 8.69 | 65.53 | 20.32 | 62.17 | 0 | No | All in band |
| 5 | Window | C1 recent storms `year >= 2018` | 18.52 | 8.69 | 65.53 | 20.44 | 61.35 | 0 | No | Only `SOGN_AREA` `0.01` below `18.53`; all margins/mean/SF in band; no C1 time trend (`p > 0.10` Bonferroni); 0 flips |
| 6 | Window | C1 recent storms `UY >= 2018/19` | 18.51 | 8.70 | 65.53 | 20.06 | 63.49 | 0 | No | `SOGN_AREA=18.51`, `HARD=-12.66`; no structural break motivates truncating 2014-2017; 0 flips |
| 7 | Window | C2 recent storms `year >= 2018` | 18.56 | 8.68 | 65.53 | 20.63 | 60.78 | 0 | No | All in band |
| 8 | Comp. Unit | C1 municipality-level deconvolution | 18.36 | 8.68 | 65.53 | 20.84 | 59.60 | 0 | No | 6 of 7 zones identical to 4dp; `SOGN` drops via small-sample `w_2=0` clip (`6x` worse RMSE `0.055` vs `0.008`); gauges are zone-grain; 0 flips |
| 9 | Comp. Unit | C2 claim-level OLS (`n=40,252`) | 18.56 | 8.68 | 65.53 | 20.46 | 61.69 | 0 | No | All in band |
| 10 | Comp. Unit | C2 zone-specific surge slope `beta_z` (`k=15`) | 18.56 | 8.67 | 65.53 | 20.54 | 60.83 | 0 | No | All in band; F-test vs common `beta` gives `F=0.275, p=0.948` |
| 11 | Estimator | C1 Huber + C2 Huber + C3 `quad_hinge` | 18.56 | 8.68 | 65.35 | 20.50 | 61.69 | 0 | No | All in band |
| 12 | Estimator | C1 LAD + C2 LAD + C3 cubic | 18.59 | 8.70 | 62.24 | 19.69 | 65.26 | 0 | No | All in band |
| 13 | Estimator | C2 log-space OLS (`log(uc)`) | 18.56 | 8.69 | 65.53 | 20.50 | 61.73 | 0 | No | All in band |
| 14 | Curve Form | C2 additive hinge (`base_z + alpha*(R-K)_+`) | 18.56 | 8.41 | 65.53 | 20.96 | 56.16 | 0 | No | Statistically refuted: `delta AIC = +27.3` (`p < 1e-6`), zone-baseline bias on `R>=45` (`r=-0.354, p=0.0010`); 0 flips |
| 15 | Curve Form | C2 exponential hinge (`base_z * exp(beta*(R-K)_+/K)`) | 18.56 | 9.06 | 65.53 | 16.60 | 79.12 | 0 | No | Statistically refuted: `delta AIC = +10.5` (`p < 0.01`), upward `F2_bias = +0.35%`; 0 flips |
| 16 | Curve Form | C2 free-power hinge (`p=1.019`) | 18.56 | 8.72 | 65.53 | 20.18 | 63.06 | 0 | No | All in band (data confirm linear exponent `p ~ 1.0`) |
| 17 | Curve Form | C2 smooth softplus hinge | 18.56 | 8.71 | 65.53 | 20.31 | 62.51 | 0 | No | All in band |
| 18 | Curve Form | C2 multiplicative linear in `R_s` (no kink) | 18.56 | 8.24 | 65.53 | 25.72 | 38.01 | 0 | No | Massively refuted: `delta AIC = +323.5`; misses flat plateau for `R <= 22.9`; 0 flips |
| 19 | Curve Form | C2 multiplicative quadratic in `R_s` (no kink) | 18.56 | 9.66 | 65.53 | 10.46 | 109.01 | 1 | No | Massively refuted: `delta AIC = +97.9`; misses flat plateau `uc_rel ~ 1.000` for `R <= 20` (`SUNN-KYST = -2.54`) |
| 20 | Curve Form | C3 ordinary quadratic (`E_in=258.70`) | 18.56 | 8.69 | 71.30 | 21.32 | 57.97 | 0 | No | All in band |
| 21 | Curve Form | C3 shifted exponential `a+b*e^(cx)` (`E_in=270.09`) | 18.56 | 8.69 | 59.91 | 19.69 | 65.24 | 0 | No | All in band |
| 22 | Weights | C1 WLS(`H`) + C2 WLS(`dmg_ksqm`) | 18.56 | 8.69 | 65.53 | 20.49 | 61.47 | 0 | No | All in band |
| 23 | Rounding | Intermediate 2dp rounding at every step | 18.56 | 8.69 | 65.53 | 20.47 | 61.79 | 0 | No | All in band |
| 24 | Allocation | Equal 1/7 treaty split (violates Std 1.2(b)) | 18.56 | 8.69 | 65.53 | 20.50 | 75.37 | 0 | No | Contradicts Std 1.2(b) and `Treaty_Layer_Terms` (`pro rata by gross coastal surge loss`); 0 flips |
| 25 | Rival C1 | Municipal cadastre weights alone | 9.17 | 8.69 | 65.53 | 21.77 | 5.12 | 2 | Yes | Refuted empirically: F1 error `64.83%` vs `1.32%` |
| 26 | Rival C1 | Pooled all-zone deconvolution alone | 12.47 | 8.33 | 65.53 | 32.08 | 0.00 | 3 | Yes | Refuted empirically: F1 error `38.99%` vs `1.32%` |
| 27 | Rival C1 | Single-zone linear `H` OLS alone | 18.85 | 8.60 | 65.53 | 23.41 | 48.08 | 0 | Yes | Violates mandated `Stage_Damage_Schedule` (Std 1.2(a)); F1 error `2.64%` vs `1.32%` |
| 28 | Rival C2 | Non-negative local-damage regression alone | 18.56 | 6.24 | 65.53 | 42.90 | 0.00 | 4 | No | Refuted empirically: F2 error `12.76%` vs `1.64%` |
| 29 | Rival C2 | Historical zone-mean unit cost alone | 18.56 | 5.97 | 65.53 | 46.12 | 0.00 | 4 | No | Refuted empirically: F2 error `14.76%` vs `1.64%` |
| 30 | Rival C3 | Linear NAO OLS alone | 18.56 | 8.69 | 118.54 | 28.07 | 29.78 | 1 | No | Refuted empirically: F3 error `13.22%` vs `1.13%` (`R^2=0.811` vs `0.996`) |
| 31 | Rival C3 | Unconditional 18-yr inland mean alone | 18.56 | 8.69 | 175.00 | 36.13 | 6.69 | 2 | No | Refuted empirically: F3 error `46.50%` vs `1.13%` |
| 32 | Rival All | Full Reflex (cadastre + zmean + uncond) | 9.17 | 5.97 | 175.00 | 62.47 | 0.00 | 5 | Yes | Composite falsification error `126.09%` vs `4.09%` |
| 33 | Rival All | Full Standard (linH + locNN + linNAO) | 18.85 | 6.24 | 118.54 | 51.96 | 0.00 | 5 | No | Composite falsification error `28.62%` vs `4.09%` |

#### Parameter Perturbation Stress Tests (10 runs)
All 10 perturbations (`H_200 +/- 0.05 m`, `NAO_200 +/- 0.05`, `NAO_200 +/- 0.10`, `Treaty A +/- 5 NOK M`, `Treaty L +/- 10 NOK M`) yielded **`0` tier flips and `0` rank swaps** (`NORD-FJORD` `26.15` to `31.94`, `SUNN-KYST` `3.27` to `9.78`, `HARD-FJORD` `-15.14` to `-5.39`, `BERGEN-S` `-24.80` to `-16.04`, `SOGN-YTRE` `-35.33` to `-27.04`).

### 3. Data Anomaly & Giveaway Checks
- **Data anomalies:** Zero NaNs, zero duplicate keys, zero unmapped legacy codes, zero `underwriting_year` vs date mismatches, zero `gauge_code` vs `zone_code` mismatches, zero claims-vs-gauges date mismatches, exact `2024-01-01` cutover on both zone codes and date formats across all tables, zero hidden sheets/comments/formulas in `zone_underwriting_register.xlsx`.
- **Giveaway check:** PASS. No input file states the recommendation, any golden figure, or any solver method (`deconvolution`, `demand surge`, `hinge`, `simplex`, `over-corrected`), nor contains a deliverable copy or script.

---

## Fix List

### FIX_NOW (1 item, `submission.md` only; zero changes to `prompt.txt` or `target.zip`)
- **Location:** `submission.md`, Step-by-Step Solution, Step 2 (`### Step 2: Blind Per-Zone Elevation-Band Exposure Deconvolution (R2 / Component 1)`).
- **Issue:** The sentence *"By contrast, municipal cadastre weighting understates `SOGN-YTRE` at `9.17 ksqm`, pooled all-zone deconvolution yields `12.47 ksqm`, and single-zone linear `H` OLS yields `18.85 ksqm`, flipping `SOGN-YTRE` above Capital Injection."* incorrectly implies that single-zone linear `H` OLS (`18.85 ksqm`) flips `SOGN-YTRE` above Capital Injection. In code, `18.85 ksqm` is higher than `18.56 ksqm` and deepens `SOGN-YTRE` to `-31.28 NOK M` when substituted alone (while causing a rank swap between `BERGEN-S` at `-7.98` and `HARD-FJORD` at `-8.82` and falling outside the `18.53-18.67 ksqm` band); only municipal cadastre (`+34.81`) and pooled deconvolution (`+16.54`) flip `SOGN-YTRE` above Capital Injection on their own.
- **Exact change:** Rewrite that sentence to:
  > By contrast, municipal cadastre weighting (`9.17 ksqm`) and pooled all-zone deconvolution (`12.47 ksqm`) severely understate `SOGN-YTRE` and flip it above Capital Injection (`+34.81` and `+16.54 NOK M`, respectively), while single-zone linear `H` OLS ignores the mandated stage-damage schedule, overstates `SOGN-YTRE` at `18.85 ksqm` (outside the `18.53` to `18.67 ksqm` band), doubles high-surge F1 error (`2.64%` vs `1.32%`), and swaps the `BERGEN-S`/`HARD-FJORD` ranking.

### NOTE (Informational only; do not block approval)
1. **Step 4 central C3 estimator naming:** Step 4 reports `"Fitting all six nonlinear NAO specifications projects 264.47 NOK M"` without naming which single nonlinear specification produces `264.47 NOK M` (`F3 = 1.13%`). All 10+ independent nonlinear specifications (`quad_hinge 264.65`, `pos_quad 265.02`, `LOWESS 264.62`, `cubic 267.76`, `quadratic 258.70`, `exp_shift 270.09`, `hinge_flat 258.57`, `piecewise_2slope 262.23`, `softplus 266.81`) sit tightly inside the author's `59.91` to `72.65 NOK M` band with `0` tier flips and `0` rank swaps. Naming the central C3 specification in Step 4 alongside the Step 2 sentence edit is recommended for transparency.
2. **Step 5 composite labels:** `"cutoff (63.90%)"` and `"over-corrected (158.53%)"` are cited in Step 5 without naming their component error breakdowns (unlike golden `4.09%`, linear `28.62%`, one-fact `64.97%`, and reflex `126.09%`, which all verify cleanly from F1+F2+F3).
3. **C1 `year >= 2018` band edge:** Truncating C1 to `year >= 2018` yields `SOGN-YTRE = 18.52 ksqm` (`18.5167`, `0.01 ksqm` below `18.53`), with `0` tier flips, `0` rank swaps, and all 7 net margins and portfolio mean/shortfall remaining inside band. Not a determinism defect because C1 exhibits no time trend across zones (`p > 0.10` Bonferroni-adjusted).

---

## Post-Audit Closure (Pass 2 Step 2 Prose Fix Applied)
- Applied the exact Pass 2 Step 2 rival-consequence rewrite and Step 4 central estimator naming (`positive-NAO quadratic hinge`) in `ag_task10/generator/writeup.py`.
- Re-ran `python3 ag_task10/generator/writeup.py` and `python3 .claude/skills/build-pipeline/gates.py ag_task10 --full` -> **`13/13 PASS (0 FAIL, 3 WARN)`** (`figures` PASS, `verify` PASS, `rebuild` PASS).
- Unchanged input/prompt MD5s (`prompt.txt`: `c71e4bc8e89ae21977b83541c971f3dd`, `target.zip`: `01e8655cc34e019a14c198a094dba0a0`); updated `submission.md`: `e8d11d206364498e0008ddbcb7301599`. Final disposition: **`DETERMINISTIC / APPROVE`**.
