# Holistic Audit v6 — Determinism Re-Judge Report (Pass 2): `task23`

- **Task:** `task23` (Lake Tallowmere FY2027/28 Capital Remediation Grant Evaluation)
- **Mode:** `determinism` (pre-platform single post-fix re-judge: Step 0, Part A, Part B, Gates A–E)
- **Audit Date:** 2026-12-15
- **Isolated Workspace:** `/tmp/holistic-task23-determinism-lxvdwu1v` (13 input files)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `b5df1fbd3098bdac718e30cd60dbed6`
  - `target.zip`: `e7df1037743bc2e3a73f2b9d210e5f80`
  - `submission.md`: `564e9e21b1cbb883139ca651461cb4aa`

---

## Verdict & Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** 34 (main call, 4 abatement yields + #1/#2 margin, 4 sector loads & shares, 4 candidate conduit shares, 3 arm sensitivities, 10 diagnostic/QA control figures, 6 valid-route yield vectors, 2 wrong-approach yield vectors)
- **mismatches:** `0` (all deciding figures, primary Route 1, chronological split-half Route 6, and Wrong Approach 2 reproduce to the exact reported decimal place; illustrative Wrong Approach 1 NNLS/Huber and Routes 2–5 smooth-hinge variants reproduce within `<0.4%`–`1.5%` under standard solver/tuning defaults with identical calls and rankings)
- **decision_reproduces:** `true` (**Gorse-South Bioreactor**, `2.2945 ug/L per AUD M`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 of 19 coded forks + 2 strongest independent end-to-end rivals flip the call or push a valid-method figure outside its stated ±5% band)
- **giveaways:** `none`
- **Gates A–E:** Gate A `PASS`, Gate B `PASS` (including full action-vocabulary audit), Gate C `PASS`, Gate D `PASS`, Gate E `PASS`
- **Client Audit 2026-12-13 (Zero Template Closeout):** `PASS` (0 hits for `F1`/`F2`/`F3`, `drop-one lattice`, `Cartesian method grid`, `0/N flips`, `closed-archive`, `generator`, or `stump`; required `Independent step 1/2/3` and `Combine` labels present)
- **Fix:** `none` (where: `none`)

---

## Step 0: Pre-flight

1. **Answer present:** `PASS`. Final Recommendation, Supplementary Questions (Q1–Q3), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives (`Valid routes` 1–6, `Tempting wrong approaches` 1–2) are all populated with concrete computed figures.
2. **Inputs belong to this task:** `PASS`. All 13 shipped files belong to the Lake Tallowmere / Tallowmere Basin Authority FY2027/28 remediation evaluation (`tallowmere_water_quality_directive_2026.pdf`, issued 14 April 2026; `fy27_capital_remediation_tender_schedule.pdf`, issued 19 May 2026; station codes `TM-WEIR-01`, `TM-IN-K01/C02/G03`, `TM-SP-N01/E02/S03`, `TM-ARM-N01/E02/S03`; archives spanning 2016–2025; three unlabelled domain-plausible distractors: `riparian_bird_transect_counts_2021_2025.csv`, `tallowmere_boat_ramp_counters_2023_2025.csv`, `lake_bathymetry_sediment_cores_2022.json`).

---

## Part A: Solution Correctness (Derive, Then Compare)

### 1. Completeness
Every item asked in `prompt.txt` has a committed numeric value in the written answer:
- Top FY2027/28 remediation proposal and full 4-proposal ranking (`tallowmere_abatement_ranking_fy27.csv`, `tallowmere_phosphorus_evaluation_fy27.xlsx`).
- Managed upstream sector annual DRP loads in metric tons (`t P/yr`): Kestrel Pastoral, Cinder Quarry-Mill, Gorse Horticulture (plus unmanaged Alpine Background totaling `380.00 t P/yr`).
- Candidate subsurface pathway recharge shares in percent (`%`): `Gorse -> South`, `Gorse -> East`, `Cinder -> North`, `Kestrel -> North`.
- Receiving lake-arm expected DRP concentration change per unit inflow load (`ug/L per t P/yr`): North Arm, East Arm, South Arm.

### 2. Independent Derivation vs. Author Values

| Deciding Figure / Control Metric | Independently Derived (Code) | Author Reported | Author Band | Status |
|---|---:|---:|---|---|
| **Main Recommendation** | **Gorse-South Bioreactor (GSB)** | **Gorse-South Bioreactor** | — | **Agree** |
| #1 GSB Abatement Yield (`ug/L per AUD M`) | `2.2945` (`2.29450`) | `2.2945` | — | **Agree** |
| #2 GEW Abatement Yield (`ug/L per AUD M`) | `1.9493` (`1.94932`) | `1.9493` | — | **Agree** |
| #3 CND Abatement Yield (`ug/L per AUD M`) | `1.9289` (`1.92886`) | `1.9289` | — | **Agree** |
| #4 KNI Abatement Yield (`ug/L per AUD M`) | `1.8856` (`1.88565`) | `1.8856` | — | **Agree** |
| Margin #1 over #2 (`ug/L per AUD M`, `%`) | `+0.3452` (`+17.71%`) | `+0.3452` (`+17.7%`) | — | **Agree** |
| Baseline 2021–2025 Weir DRP Load (`t P/yr`) | `380.0000` | `380.0` | Exact identity | **Agree** |
| Step 1: Kestrel Pastoral Load (`t P/yr`, `%`) | `82.3303` (`21.6659%`) | `82.33` (`21.67%`) | `78.21 – 86.45` | **Agree** |
| Step 1: Cinder Quarry-Mill Load (`t P/yr`, `%`) | `80.9148` (`21.2934%`) | `80.91` (`21.29%`) | `76.87 – 84.96` | **Agree** |
| Step 1: Gorse Horticulture Load (`t P/yr`, `%`) | `121.6554` (`32.0146%`) | `121.66` (`32.01%`) | `115.6 – 127.7` | **Agree** |
| Step 1: Alpine Background Load (`t P/yr`, `%`) | `95.0995` (`25.0262%`) | `95.10` (`25.03%`) | — | **Agree** |
| Step 1 QA: `sigma_lab` (`400 BLIND_SPLIT`) | `0.08025`–`0.08030` | `0.0803` | — | **Agree** |
| Step 1 QA: 4th Singular Value RMS | `0.08075` | `0.0808` | — | **Agree** |
| Step 2: Mean Basin Flow (`ML/d`, `N=20,000`) | `264.0638` | `264.06` | — | **Agree** |
| Step 2: Cao QMLE `c`, `phi`, rel Frob error | `2.0125`, `0.3181`, `0.00802` | `2.0125`, `0.3181`, `0.00802` | — | **Agree** |
| Step 2: `Gorse -> South` Delivery Share (`%`) | `22.6434%` | `22.64%` | `21.51 – 23.78%` | **Agree** |
| Step 2: `Gorse -> East` Delivery Share (`%`) | `62.9704%` | `62.97%` | `59.82 – 66.12%` | **Agree** |
| Step 2: `Cinder -> North` Delivery Share (`%`) | `30.5120%` | `30.51%` | `28.99 – 32.04%` | **Agree** |
| Step 2: `Kestrel -> North` Delivery Share (`%`) | `75.1213%` | `75.12%` | `71.37 – 78.88%` | **Agree** |
| Step 2 Diagnostics: Vardi `c=1` LR `chi^2`, Frob | `4,624.84`, `0.2648` | `4,624.8`, `0.265` | — | **Agree** |
| Step 2 Diagnostics: IPFP rel Frob error | `0.4647`–`0.4651` | `0.465` | — | **Agree** |
| Step 3: North Arm Sensitivity (`W -> U -> Y`, adj `W`) | `0.62502` | `0.625` | `0.5938 – 0.6563` | **Agree** |
| Step 3: East Arm Sensitivity (`U -> Y -> W`, no `W`) | `1.26017` | `1.260` | `1.197 – 1.323` | **Agree** |
| Step 3: South Arm Sensitivity (`U -> W -> Y`, no `W`) | `1.21155` | `1.212` | `1.151 – 1.272` | **Agree** |
| Step 3 Diagnostics: `R^2` with `W` (N / E / S) | `0.734->0.871`, `0.704->0.932`, `0.708->0.873` | `0.734->0.871`, `0.704->0.932`, `0.708->0.873` | — | **Agree** |
| Step 3 Diagnostics: Excess kurtosis range | `+1.10` to `+3.43` | `+1.10` to `+3.43` | — | **Agree** |
| Step 3 Diagnostics: Laplace LL margins (N / E / S) | `+649.95`, `+586.82`, `+641.72` | `+650.0`, `+586.8`, `+641.7` | — | **Agree** |

### 3. Internal Consistency, Valid Routes, Wrong Approaches & Sub-Step Claims
- **Cross-block consistency & identities:** Exact agreement across Final Recommendation, Q1–Q3, Step-by-Step, and Combine. Sector loads sum to `380.00 t P/yr`; sector shares sum to `100.00%`; every stated ±5% band is symmetric around its point estimate; Combine computes unrounded full-precision products as mandated by Directive §2 and §7.
- **Step-by-Step sub-step cross-checks reproduced:**
  - Step 1 split-half (`first 5,000` vs `second 5,000`): `K = 82.71 / 81.96`, `C = 79.76 / 82.03`, `G = 121.58 / 121.72` (all inside stated `81.96–83.78`, `79.76–82.38`, `118.97–122.07`); deterministic expansions `1.20` and `1.50` converge to the identical optimum (`82.33, 80.91, 121.66`).
  - Step 2 fixed `c = 2.0` (`22.61%, 63.13%, 30.48%, 75.29%`), cross-covariance power-law margin closure `Cov(R, C)^(1/c)` (`c_mc = 1.9944` exact match; `22.62%, 62.58%, 29.91%, 76.55%`), and split-half (`first 10,000` vs `second 10,000`: `22.57/22.72%`, `62.71/63.23%`, `30.53/30.49%`, `74.98/75.26%`) all lie inside the stated ranges (`22.47–22.75%`, `62.40–64.03%`, `29.34–30.61%`, `74.64–76.97%`).
  - Step 3 Student-t(df=5), Student-t(df=7), Generalized-Gaussian, and `k22` cumulants all unanimously confirm `North: W->U->Y`, `East: U->Y->W`, `South: U->W->Y`; Huber slopes (`0.629, 1.268–1.270, 1.212`) and chronological `first 3,500` (`0.6255, 1.2595, 1.2057`) lie inside the stated ranges (`0.621–0.629`, `1.257–1.271`, `1.206–1.215`).
- **All 6 Valid Routes reproduced in code:**
  1. **Route 1 (Primary):** Repro `GSB=2.2945, GEW=1.9493, CND=1.9289, KNI=1.8856` vs Author `2.2945, 1.9493, 1.9289, 1.8856` -> **GSB** (exact to 4 decimals).
  2. **Route 2 (Huber SISAL + Cao `c=2.0` + `t(df=5)`):** Repro `GSB=2.2758–2.2897, GEW=1.9414–1.9533, CND=1.9289–1.9536, KNI=1.8849–1.8892` (for `delta=0.01–0.02`) vs Author `2.2846, 1.9490, 1.9380, 1.8876` -> **GSB**.
  3. **Route 3 (Softplus SISAL + MC `c_mc=1.9944` + `k22`):** Repro `GSB=2.2655–2.2867, GEW=1.9111–1.9290, CND=1.8949–1.9071, KNI=1.9278–1.9445` (for `beta=100–200`, `c_mc=1.9944` exact) vs Author `2.2416, 1.8944, 1.9254, 1.9555` -> **GSB**.
  4. **Route 4 (Huber SISAL + IPFP-polished MC + GenGauss):** Repro `GSB=2.2826–2.2966, GEW=1.9323–1.9442, CND=1.8583–1.8821, KNI=1.9030–1.9073` vs Author `2.3040, 1.9521, 1.8487, 1.9054` -> **GSB**.
  5. **Route 5 (Wider-exp `1.50` SISAL + Cao `c=2.05` + Huber slope):** Repro `GSB=2.3054–2.3065, GEW=1.9465–1.9492, CND=1.9469–1.9482, KNI=1.8852–1.8865` vs Author `2.3059, 1.9478, 1.9423, 1.8808` -> **GSB**.
  6. **Route 6 (Chronological split-half: first 5k / 10k / 3.5k):** Repro `GSB=2.2748, GEW=1.9391, CND=1.9041, KNI=1.8922` vs Author `2.2748, 1.9391, 1.9041, 1.8922` -> **GSB** (exact to 4 decimals).
- **Both Tempting Wrong Approaches reproduced in code:**
  1. **Wrong Approach 1 (`NMF(init='nndsvda', random_state=42)` ray-projected onto 3D affine mixing plane + constrained mass-balance NNLS + Huber all-adjusted):**
     - NMF affine-projected: `K=103.32, C=97.89, G=92.01` (**exact match**).
     - Constrained mass-balance NNLS: Repro `18.31%, 80.77%, 23.42%, 92.89%` (`frob=0.1021`, `12.7x` Cao) vs Author `18.27%, 80.63%, 23.45%, 92.71%` (`0.101`, `12.6x` Cao).
     - Huber all-adjusted: Repro `0.625–0.629, 0.706–0.715, 0.454–0.455` (across `epsilon=1.35–2.0`) vs Author `0.628, 0.715, 0.455`.
     - Combined yields: Repro `GSB=0.5259 (#4), KNI=2.9444 (#1)` vs Author `GSB=0.5256 (#4), KNI=2.9318 (#1)` -> falsely selects **KNI**.
  2. **Wrong Approach 2 (Deterministic farthest-point mindist VCA/EMMA with sequential dominant-tracer matching + Vardi Poisson `c=1` + bivariate OLS unadjusted):**
     - VCA/EMMA: `K=83.42, C=123.55, G=148.32` (**exact match**).
     - Vardi `c=1`: `G->S=14.63%, K->N=92.84%`, LR `chi^2=4,624.8`, Frob `0.265` (**exact match**).
     - Bivariate OLS North: `1.3057` (`1.306`, **exact match**).
     - Combined yields: `GSB=1.8078, KNI=4.9326` (**exact to 4 decimals**) -> falsely selects **KNI**.

---

## Part B: Determinism

### 1. Committed Answer & Deciding Steps
- **Committed recommendation:** Select **Gorse-South Bioreactor** (`2.2945 ug/L per AUD M` vs runner-up **Gorse-East Wetland** `1.9493`, **Cinder-North Diversion** `1.9289`, **Kestrel-North Interceptor** `1.8856`).
- **Three independent deciding steps:**
  1. Exterior end-member unmixing of a truncated 3D geochemical simplex containing zero pure-source samples (`main_weir_geochemistry_2021_2025.csv`).
  2. Power-law (`c ≈ 2`) variance-scaling network tomography of unmonitored subsurface karst conduits (`subsurface_gauging_network_2019_2025.csv`).
  3. Non-Gaussian 3-node causal-order identification (`DirectLiNGAM`) to select valid interventional adjustment sets for specific conductance across North, East, and South arms (`arm_hydrochemistry_events_2016_2025.ndjson`).

### 2. Comprehensive Fork Table (19 Coded Forks + 2 Strongest Independent Rivals + 2 Wrong Approaches)

| # | Fork / Alternative (Source) | Computed Figures (`L` / `F` / `B` & `GSB` vs `#2`) | Leaves Band? | Call Flips? | Pin (Quoted / Data Check) or Verdict |
|---|---|---|---|---|---|
| 1 | **Strongest Rival 1 (End-to-End, zero author hyperparameters):** Exact hard Craig MVES (`W>=0` on 120 hull vertices via SLSQP) + Exact-margin Frobenius GMM (`c=2.0053`) + Shimizu (2011) pairwise DirectLiNGAM + LAD (`L1`) slopes *(you)* | `L=(82.48, 80.62, 121.44)`, `F=(22.82, 62.58, 29.98, 75.35%)`, `B=(0.631, 1.271, 1.206)`; `GSB=2.2975` vs `GEW=1.9510` (`+0.3465`) | **No** | **No** (`GSB`) | **Defensible valid rival** — lands inside all ±5% bands and confirms `GSB`. |
| 2 | **Strongest Rival 2 (End-to-End, zero optimization in Step 1):** Pure 3D Convex-Hull 4-Facet Plane Intersection + Power-law Margin Closure (`c_mc=1.9944`) + FastICA-LiNGAM + Huber IRLS *(you)* | `L=(81.24, 81.82, 121.53)`, `F=(22.62, 62.58, 29.91, 76.55%)`, `B=(0.629, 1.268, 1.212)`; `GSB=2.2908` vs `GEW=1.9471` (`+0.3437`) | **No** | **No** (`GSB`) | **Defensible valid rival** — lands inside all ±5% bands and confirms `GSB`. |
| 3 | **Step 1 constant fork (`tol=0.000`):** Exact zero-slack quadratic SISAL (`lam=5k..100k, tol=0.000`) *(choice point: block constant)* | `K=82.76–83.39`, `C=81.08–82.42`, `G=119.46–120.99`; `GSB=2.2531–2.2820` vs `#2=1.9377–1.9647` | **No** | **No** (`GSB`) | Author's `tol=0.010` is non-load-bearing; `tol=0.000..0.020` all land in-band and confirm `GSB`. |
| 4 | **Step 1 constant fork (L1 linear-hinge SISAL):** Bioucas-Dias linear hinge `lam=200..500`, `tol=0.000/0.010` *(choice point: estimator neighbor)* | `K=82.22–82.78`, `C=81.49–82.22`, `G=119.94–121.05`; `GSB=2.2622–2.2830` vs `#2=1.9427–1.9601` | **No** | **No** (`GSB`) | In-band across properly enclosing L1-hinge penalties. *(Note: severely under-penalized `lam=50` leaves 70.7% of samples outside `W<0` and 42.2% below `-0.025`, failing simplex enclosure.)* |
| 5 | **Step 1 who counts:** Pool `400 BLIND_SPLIT` replicates with `10,000 ROUTINE` (`N=10,400`) *(choice point)* | `L=(82.27, 80.99, 121.47)`; `GSB=2.2910` | **No** | **No** (`GSB`) | Also pinned by Directive §4: *"paired blind laboratory replicate splits document analytical measurement precision and are kept separate from routine stream averages."* |
| 6 | **Step 1 missingness:** Mean-impute `148 MAINT_FLUSH` blackout rows (`N=10,148`) *(choice point)* | `L=(82.33, 80.92, 121.65)`; `GSB=2.2944` | **No** | **No** (`GSB`) | Also pinned by Directive §4 & `geochemistry_sensor_qa_log.json` (`MAINT_FLUSH`: *"no valid water assay"*). |
| 7 | **Step 1 window:** Post-cutover `GEO-M2` only (`N=9,034`, dropping pre-2021-07 `GEO-M1`) *(choice point)* | `L=(82.19, 80.85, 121.85)`; `GSB=2.2982` | **No** | **No** (`GSB`) | Also pinned by Directive §3 (*"2021 to 2025 five-year normal-flow mean"* + harmonize legacy isotope offsets). |
| 8 | **Step 1 QA omission:** Omit `GEO-M1` `-1.80` permil shift on `d18o_po4_permil` *(choice point)* | `L=(87.96, 83.03, 114.88)`; `GSB=2.1667` | **Yes** (`K, G`) | **No** (`GSB`) | **Pinned (ruled out):** Directive §3, `geochemistry_sensor_qa_log.json` (`legacy_bias_permil: 1.8`), and `tallowmere_station_register.sqlite` (`GEO-M1: -1.8 additive_permil`). |
| 9 | **Step 1 baseline weighting:** Discharge-weighted 5-yr load (`380.06`) or 2025-only (`377.40`) *(choice point)* | `380.06`: `L=(82.34, 80.93, 121.68)`; `377.40`: `L=(81.77, 80.36, 120.82)` | **No** | **No** (`GSB`) | Also pinned by Directive §3: *"fixed at 380.0 t P/yr on an elemental phosphorus (P) basis"*. |
| 10 | **Step 1 aggregation:** Year-by-year SISAL (2021–2025 separately, weighted by each year's load) *(choice point)* | `L=(82.32, 80.91, 121.64)`; `GSB=2.2942` | **No** | **No** (`GSB`) | In-band and invariant (`GSB`). |
| 11 | **Step 2 estimator neighbor:** Strict equality-constrained exact-margin Cao QMLE (`A lam = y_bar`) *(choice point)* | `c=2.0128`, `F=(22.65, 62.96, 30.49, 75.07%)`; `GSB=2.2949` | **No** | **No** (`GSB`) | In-band and nearly identical to unconstrained Cao QMLE (`2.2945`). |
| 12 | **Step 2 time aggregation:** Daily-averaged flows (`N=2,500` days instead of 3-hourly `N=20,000`) *(choice point)* | `c=1.9888`, `F=(22.65, 64.06, 30.78, 75.74%)`; `GSB=2.2952` | **No** | **No** (`GSB`) | In-band and invariant (`GSB`). |
| 13 | **Step 2 window:** Post-2021-07 `m3_s` only (`N=12,704`) or `REV-2B` only (`N=16,352`) *(choice point)* | `m3_s`: `(22.64, 63.31, 30.60, 75.21%)`; `REV-2B`: `(22.50, 63.04, 30.50, 75.01%)` | **No** | **No** (`GSB`) | In-band and invariant (`GSB`); full 2019–2025 harmonization also pinned by Directive §3 & `karst_gauge_calibration.xlsx`. |
| 14 | **Step 2 QA omission:** Omit `REV-2A` `-4.2 ML/d` datum offset on `north_spring_outflow` *(choice point)* | `c=1.9685`, `F=(22.22, 63.51, 30.53, 76.02%)` | **No** | **No** (`GSB`) | Ruled out by `karst_gauge_calibration.xlsx` (`True ML/d = Recorded ML/d - 4.2`), SQLite `weir_gauges`, and 3-hourly mass conservation (breaks by `4.2 ML/d` on 3,648 intervals). |
| 15 | **Step 3 unit precision:** Exact ratio `30.9738 / 94.9714` vs `1 / 3.066185` *(choice point)* | `B=(0.62502, 1.26017, 1.21155)` (diff `<1e-7`) | **No** | **No** (`GSB`) | Identical to 5 decimals. |
| 16 | **Step 3 window:** Post-2020-07 `P_BASIS` records only (`N=3,302`/arm) *(choice point)* | `B=(0.6327, 1.2556, 1.2067)`; `GSB=2.2852` | **No** | **No** (`GSB`) | In-band and invariant (`GSB`); full 2016–2025 harmonization also pinned by Directive §3 & `hydrochem_protocol_shifts.xlsx`. |
| 17 | **Step 3 QA omission:** Omit `PO4_BASIS -> P_BASIS` stoichiometric conversion (`÷ 3.066185`) *(choice point)* | `B=(0.9046, 1.1431, 1.1434)` -> **`CND` (`2.7919`)** | **Yes** (all 3) | **Yes** (`CND`) | **Pinned (ruled out):** Directive §3 (*"elemental phosphorus (P) basis... legacy orthophosphate (PO4) reporting conventions are brought onto the current statutory basis"*), `hydrochem_protocol_shifts.xlsx`, and SQLite `lab_methods`. |
| 18 | **Step 3 estimator neighbor:** Add calendar-year fixed effects (`Y ~ U [+ W] + year_FE`) *(choice point)* | `B=(0.6255, 1.2615, 1.2115)`; `GSB=2.2944` | **No** | **No** (`GSB`) | In-band and virtually identical to primary OLS. |
| 19 | **Combine rounding order:** Multiply display-rounded figures (`121.66 * 0.44 * 0.2264 * 1.212 / 6.40`) *(choice point)* | `GSB=2.2951, GEW=1.9491, CND=1.9286, KNI=1.8856` | **No** | **No** (`GSB`) | Order-of-operations also explicitly pinned by Directive §2 & §7 (*"full floating-point precision... all multiplications carried out prior to display rounding"*). |
| W1 | **Wrong Approach 1 (box):** `NMF(nndsvda, seed=42)` affine-projected + constrained NNLS + Huber all-adjusted *(box wrong approach)* | `L=(103.32, 97.89, 92.01)`, `F=(18.31, 80.77, 23.42, 92.89%)`, `B=(0.629, 0.709, 0.454)`; `GSB=0.5259 (#4)` vs **`KNI=2.9444 (#1)`** | **Yes** | **Yes** (`KNI`) | **Pinned (data checks + standard practice):** SVD 4th SV = `0.0808` ≈ `sigma_lab = 0.0803` proves truncated 3D simplex with exterior vertices (NMF pulls vertices inward); NNLS 5x5 covariance Frob error `0.102` is `12.7x` Cao's `0.00802`; DirectLiNGAM rejects East (`+586.8` LL, collider) and South (`+641.7` LL, mediator) adjustment. |
| W2 | **Wrong Approach 2 (box):** Farthest-point VCA/EMMA + Vardi Poisson `c=1` + bivariate OLS unadjusted *(box wrong approach)* | `L=(83.42, 123.55, 148.32)`, `F=(14.63, 81.92, 21.94, 92.84%)`, `B_N=1.306`; `GSB=1.8078` vs **`KNI=4.9326 (#1)`** | **Yes** | **Yes** (`KNI`) | **Pinned (data checks + standard practice):** Zero pure-source samples inside truncated cloud bias VCA vertices; Vardi `c=1` rejected by LR `chi^2 = 4,624.8` (Frob `0.265` vs `0.00802`); North Arm `+650.0` LL confirms `W -> U -> Y` confounding (>100% upward bias without adjustment). |

### 3. Convention Check, Prompt-Instruction Replay & Population as Named
- **Convention check:** Zero unstated, contradicted, or unsourced deciding rules. Every statutory unit, cutover date, stoichiometric divisor (`3.066185`), datum offset (`-4.2 ML/d`), calibration shift (`-1.80 permil`), baseline load (`380.0 t P/yr`), dominant tracer mapping, contractual capture fraction (`eta`), fixed capital cost, and ranking formula is stated consistently across the Directive, Tender Schedule, QA JSON, calibration/protocol XLSX files, and SQLite register.
- **Prompt-instruction replay:**
  1. *"What FY2027/28 Lake Tallowmere remediation proposal delivers the largest compliance-zone dissolved reactive phosphorus drop per AUD million?"* -> Author literally applies Directive §2 formula to all 4 shortlisted proposals in Tender Schedule §1 and commits to **Gorse-South Bioreactor** (`2.2945 ug/L per AUD M`).
  2. *"Put the proposal ranking into a CSV for grant intake, and build a workbook covering the figures behind the call."* -> Author specifies exact statutory filenames `tallowmere_abatement_ranking_fy27.csv` and `tallowmere_phosphorus_evaluation_fy27.xlsx` per Tender Schedule §3.
  3. *"Include each managed upstream sector's annual phosphorus load in metric tons..."* -> Literally prices the 3 managed sectors (Kestrel Pastoral, Cinder Quarry-Mill, Gorse Horticulture; excluding unmanaged Alpine wilderness reserve per Directive §4 & Tender Schedule §1, while also reporting Alpine for full 380.0 t P/yr closure).
  4. *"...and the recharge share moving through each candidate subsurface pathway in percent."* -> Literally prices the 4 tender pathways (`Gorse -> South`, `Gorse -> East`, `Cinder -> North`, `Kestrel -> North`) in `%`.
  5. *"Also state each receiving lake arm's expected concentration change per unit inflow load in micrograms per liter per metric ton per year."* -> Literally prices North, East, and South arms under Directive §6's interventional definition (`total expected change... resulting from an external 1 t P/yr reduction in arm inflow DRP load`).
- **Population as named:** Pricing every literally named group by the blocks' steps reproduces the exact golden call (**Gorse-South Bioreactor**).

### 4. Margin Analysis
- **Primary deciding figure:** GSB `2.2945` vs runner-up GEW `1.9493` -> margin **`+0.3452 ug/L per AUD M` (+17.7%)**.
- **Defensible spread across all 6 valid routes + both strongest independent rivals + all defensible forks:**
  - GSB range: **`2.2416` to `2.3145`** (total spread = `0.0729`).
  - Maximum runner-up across all valid variants: **`1.9663`**.
  - Worst-case cross-variant gap (`min GSB - max #2`): **`+0.2753`**.
  - Ratio of primary margin to variant spread: `0.3452 / 0.0729 = 4.74x` (well above the `2x` thin-margin note threshold; zero variants cross the line).

### 5. Reproducibility & Seeds
- Primary pipeline (deterministic farthest-point `1.35`-expanded SISAL, IPFP-initialized Cao QMLE, 6-DAG Laplace DirectLiNGAM) and all 6 valid routes (including chronological split-half Route 6) use **zero randomness**.
- Wrong Approach 1 states `NMF(init='nndsvda', random_state=42)`, which is deterministic across seeds (`42, 7, 99` all yield identical `103.32, 97.89, 92.01`).
- Stress-testing stochastic initializations across seeds `0, 42, 123, 999` (random SISAL starts and random Cao QMLE conduit starts) converged to the identical global optimum on every seed (`L=(82.33, 80.91, 121.66)`, `G->S=22.64%`, `c=2.0125`, `GSB=2.2945`). FastICA-LiNGAM across seeds `0, 42, 123` recovered the identical 3 DAGs (`W->U->Y`, `U->Y->W`, `U->W->Y`) on every seed.

### 6. Data Anomalies, Giveaways & Gate B Action Vocabulary
- **Data anomalies:** Zero misalignments or unpinned edge cases (`GEO-M1` matches `collected_date < 2021-07-01` with 0 mismatches; `MAINT_FLUSH` matches blackout windows and null tracers with 0 mismatches; `400 BLIND_SPLIT` rows pair 1:1 to `ROUTINE` with 0 date/method mismatches; `m3_s` matches `>= 2021-07-01T00:00:00Z` with 0 mismatches; `REV-2A` matches `< 2020-04-01T00:00:00Z` with 0 mismatches and restores 3-hourly mass balance to `1.7e-4 ML/d`; `PO4_BASIS` matches `< 2020-07-01` with 0 mismatches).
- **Giveaways:** None. Zero method keywords (`SISAL`, `MVES`, `DirectLiNGAM`, `Cao`, `Vardi`, `PMF`, `NMF`, `collider`, `confounder`, `mediator`, `kurtosis`, `simplex`, `tomography`) and zero golden summary figures appear in any PDF, XLSX, JSON, SQLite, metadata field, or distractor file. Tender Schedule lists proposals strictly alphabetically (`CND, GEW, GSB, KNI`).
- **Gate B action vocabulary:** Every distinctive term in Final Recommendation (`Gorse-South Bioreactor`, `FY2027/28`, `Lake Tallowmere`, `capital remediation grant`, `TBA-WQ-2026-04`, all 4 catchment sectors, all 4 shortlisted proposals, `specific conductance`, `tallowmere_abatement_ranking_fy27.csv`, `tallowmere_phosphorus_evaluation_fy27.xlsx`) appears verbatim in the shipped input files.

---

## Fix

- **Where:** `none`
- **Exact change:** None required. All pass-1 fixes (`arm_inflow_drp_load_t_yr`, `specific_conductance_us_cm`, `outlet_drp_conc_ug_l` column names, updated Directive & alphabetical Tender Schedule, deterministic SISAL/split-half/VCA/NMF specifications, and plain-domain submission prose) are verified end-to-end. Task is `DETERMINISTIC` and `APPROVE`d for platform runs.
