# Holistic Audit v6 — Determinism Mode Report (Pass 3): `ag_task14`

- **Workspace:** `/tmp/holistic-ag_task14-determinism-rqysqe0h/` (isolated, read-only on `inputs/`, all scripts run via `python3 -I` inside `work/`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `633333f45899dd06b1d695e3a8d93a28`
  - `submission.md`: `fcc0aa2c938f0007032a2f7415917b32`
- **Model runs:** None yet (pre-platform determinism pass: Step 0, Part A, and Part B in full).

---

## Executive Verdict & Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only; zero changes required to `prompt.txt` or `inputs/`)
- **correctness:** `PASS` on the final recommendation and every golden structural/combine figure; **2 minor answer-block `must_fix` items** (1 factual/typo inconsistency in wrong-approach block-flip commentary across Supplementary Answer 2 and the Alternatives Box; 1 missing implementation clarification in Step 2 sub-step 3 needed for exact standalone rebuildability)
- **figures_checked:** 58 deciding & supporting figures independently derived in Python/C from the 14 raw files in `inputs/` (plus 180+ rival models across Steps 1–3 and 2,300 cross-route corner combinations)
- **mismatches:** 1 internal-consistency error in wrong-approach commentary (`ARDL(3,3)` / `plain OLS` / `15-min diff` / `DL(12)` / `naive forward OLS` flip `MID -> LOW` only, NOT `FCR_50MW -> FCR_60MW`, and Alternatives Box contains literal typo `"flipping FCR_50MW to FCR_50MW alone"`); 0 errors in any golden figure or recommendation (minor `0.036%` Step 2 grid-edge precision delta `29.7115` vs `29.7223 MW` and minor `1e-6` Step 3 BFGS tolerance delta `0.311530` vs `0.311529` are within rounding/numerical tolerance)
- **decision_reproduces:** `true` (`FCR_50MW|VPP_30MW|MID`, `C(50) = EUR 13.1516 M/yr`, `R* = 49.677 MW`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 defensible alternatives cross any decision boundary or push a graded figure outside a fair band once Schedule IR-BAL-2028's explicit acceptance gates and numerical convergence rules are enforced)
- **giveaways:** `none` (0 giveaways across all 14 input files, metadata, properties, comments, annotations, SQLite tables, and ETL script)

---

## Step 0: Pre-Flight & Giveaway Audit

| Check | Status | Evidence |
|---|---|---|
| 1. Answer present | **PASS** | Final recommendation, 5 supplementary answers, labeled Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid-route bullets, 2 wrong-approach bullets) all present with actual computed figures. |
| 2. Inputs belong to this task | **PASS** | All 14 files in `inputs/` match IberRed Grid Storage and Balancing S.A., Meseta Norte Balancing Hub (`ES_MESETA_NORTE`), Spain (`ES_MIBEL` / `REE_ES_PENINSULA`), calendar-2027 telemetry, Schedule IR-BAL-2028 (`schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`), active seal `SEAL-IBERRED-MESETA-2028-03-10` in `substation_asset_historian_2027.sqlite` and `iberia_fx_settlement_calendar_2027.csv`, 48 substations (`SUB_MN_01..48`), 480 DER batteries, 4,800 DR events, and the 4 excluded out-of-scope archives (Portugal REN, Ebro sister BESS, Pyrenees snowpack, Madrid municipal tariffs). |
| 3. Giveaways across all 14 files | **PASS (NONE)** | Full keyword, numeric, PDF metadata/annotations, XLSX properties/hidden-sheets/defined-names/comments, SQLite all-table (including all 144 `field_patrol_notes`), CSV/JSON/JSONL/PY scan found **0 giveaways**. The only 2 substring matches were benign (`"RESOLUTION"` comment header in `iberred_telemetry_conformation_etl.py` and wind telemetry value `149.677574` in `wind_scada_15min_telemetry_2027.jsonl`). `iberred_telemetry_conformation_etl.py` v2.4.0 implements only raw telemetry conformation and the legacy v2.4 baselines (`ols_slope = -2.450647`, static `3.5*SD = 101.83 MW`, pooled OLS `0.095634 kW/kWh`)—never the structural estimators or recommendation. |

---

## Part A: Independent Verification of Solution Correctness

### A.1 Telemetry Conformation Accounting (From-Scratch Python vs Shipped ETL v2.4.0 vs Author)

Built an independent from-scratch conformer (`work/partA_conform.py`) implementing Schedule IR-BAL-2028 Section 1.2 without calling the shipped ETL, then cross-checked row-for-row against `iberred_telemetry_conformation_etl.py` v2.4.0 (`6/6` integrity QA checks passing under `SEAL-IBERRED-MESETA-2028-03-10`). All 5 conformed tables matched **100% identically** (`0` ties, `0` timeline gaps, exact `wind == mibel` timestamp alignment, exact `480/480` DSO-OEM unit join parity):

| Stream | Raw | Conformed | Duplicates | Quarantined | Unit Conv. | DST Folds | Pruned Rollups | Author Match |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Wind SCADA 15-min (`jsonl`) | 37,460 | 35,040 | 1,921 | 499 | 5,590 (`kW->MW`) | 4 | 0 | **EXACT** |
| MIBEL Imbalance 15-min (`csv`) | 37,561 | 35,040 | 1,988 | 533 | 6,151 (`cEUR->EUR`) | 5 | 0 | **EXACT** |
| REE ACE 10-min (`csv`) | 55,466 | 52,560 | 2,062 | 844 | 7,915 (`kW->MW`) | 6 | 0 | **EXACT** |
| DSO DR Events (`csv`) | 5,184 | 4,800 | 285 | 99 | 760 (`W->kW`) | 0 | 0 | **EXACT** |
| OEM VPP Registry (`json`) | 604 | 480 | 28 | 48 | 70 (`Wh->kWh`) | 0 | 48 | **EXACT** |

### A.2 Deciding & Supporting Figures: Independent Derivation vs Author

| Step | Figure / Conclusion | Independent Derivation | Author Value | Status |
|---|---|---:|---:|---|
| **Step 1** | Granger `W_(t+1)` on `P_t` (ctrl `W_t..W_(t-3)`) | `-0.100145` (`t = -52.89`) | `-0.100145` (`t = -52.89`) | **EXACT** |
| Step 1 | Two-Step HAC GMM (`lags=4`) `beta_fund` | `-0.758575` EUR/MWh/MW | `-0.758575` | **EXACT** |
| Step 1 | Two-Step HAC GMM `delta` | `0.798320` | `0.798320` | **EXACT** |
| Step 1 | Hansen J (`df=3`) | `1.3108` (`p = 0.7266`) | `1.31` (`p = 0.7266`) | **EXACT** |
| Step 1 | Permanent sensitivity `beta_perm` | `3.761281` EUR/MWh/MW | `3.761281` | **EXACT** |
| Step 1 | Opportunity shadow rate `c_opp = 52 * beta_perm` | `195.5866` EUR k/MW-yr (**MID**) | `195.5866` (**MID**) | **EXACT** |
| Step 1 | Held-out Q4 orthogonality (75/25: `26,280 / 8,760`) | `Wald = 5.1255` (`p = 0.4008`) | `Wald = 5.13` (`p = 0.4008`) | **EXACT** |
| Step 1 | Held-out Q4 orthogonality (Calendar: `26,208 / 8,832`) | `Wald = 4.6468` (`p = 0.4605`) | `Wald = 4.65` (`p = 0.4605`) | **EXACT** |
| **Step 2** | Realized ACE variation `RV_ann` / `RV_hr` | `44,492,291.26` / `5079.0287` | `44,492,291.26` / `5079.0287` | **EXACT** |
| Step 2 | Kitagawa HMM-SVJ (`K=21, B=6`) `p_jump` | `0.1040` (`10.40% <= 15%`) | `0.1040` (`10.40%`) | **EXACT** |
| Step 2 | Kitagawa params `(m_j, v_j, phi, tau)` | `(2.4498, 0.2151, 0.9247, 0.2020)` | `(2.4496, 0.2149, 0.9244, 0.2024)` | **AGREE** (`<0.2%` grid-edge diff) |
| Step 2 | Continuous `IV_hr` / Jump `JV_hr` (MW^2/hr) | `3214.7301` / `1864.2986` (`36.71%`) | `3213.3645` / `1865.6641` (`36.73%`) | **AGREE** (`0.04%`–`0.07%`) |
| Step 2 | Contingency scale `sigma_jump = sqrt(JV_ann/18500)` | `29.7115 MW` (med-ctr) / `29.6979` (0-ctr) | `29.7223 MW` | **AGREE** (`-0.036%`) |
| Step 2 | Q4 PIT calibration (`var, kurt, JB p, ZDR`) | `(0.9794, -0.0453, 0.5856, 0.7635)` | `(0.9796, -0.0441, 0.5998, 0.7632)` | **AGREE** (all PASS) |
| Step 2 | Calendar Q4 PIT calibration (`39,312 / 13,248`) | `(0.9778, -0.0407, 0.6403, 0.7662)` | (consistent) | **PASS** |
| **Step 3** | Minimum observed `peak_shave_kw` | `17.421605 kW` (strictly positive) | `17.4216 kW` | **EXACT** |
| Step 3 | Maddala-Nelson MLE `logLik` | `-13579.9257` | `-13579.9257` | **EXACT** |
| Step 3 | Maddala-Nelson `sigma_vpp` / `sigma_grid` | `4.2479 kW` / `4.5873 kW` | `4.2480` / `4.5873` | **EXACT** |
| Step 3 | Structural slope `beta_DR` | `0.311530 kW/kWh` (`0.311529` seed 33) | `0.311529 kW/kWh` | **EXACT** |
| Step 3 | Fleet firm accreditation `R_vpp = 105 * beta_DR` | `32.7106 MW` (**VPP_30MW**) | `32.7105 MW` (**VPP_30MW**) | **EXACT** |
| Step 3 | Posterior feeder binding share `feeder_bind_rate` | `0.672208` (`67.22%`) | `0.672208` (`67.22%`) | **EXACT** |
| **Combine** | Optimal lock-in code | **`FCR_50MW\|VPP_30MW\|MID`** | **`FCR_50MW\|VPP_30MW\|MID`** | **EXACT** |
| Combine | Continuous optimum `R*` / `R_bess(R*)` | `49.6773 MW` / `16.9667 MW` | `49.677 MW` / `16.967 MW` | **EXACT** |
| Combine | `FCR_50MW` BESS lock-up `R_bess(50)` | `17.2895 MW` | `17.2895 MW` | **EXACT** |
| Combine | `C(50)` total (opp + cong + pen) | `13.1516` (`3.3816 + 0.9267 + 8.8434`) M | `13.1516` (`3.3816 + 0.9267 + 8.8434`) M | **EXACT** |
| Combine | Runner-up `FCR_60MW` & savings margin | `13.9629 M` (`+0.8113 M/yr`) | `13.9629 M` (`+0.8113 M/yr`) | **EXACT** |
| Combine | Full ranking `FCR_40/70/30/80/20MW` (EUR M/yr) | `13.9708 / 16.1160 / 17.3321 / 19.4047 / 24.2643` | `13.9708 / 16.1160 / 17.3321 / 19.4047 / 24.2643` | **EXACT** |
| Combine | `sigma_jump` `FCR_50MW` interval (at golden S1, S3) | `[25.2913, 35.0169] MW` | `(25.29, 35.02) MW` | **EXACT** |
| Combine | Author 216 core / 324 ext valid `R*` ranges | `[48.771, 51.713]` / `[46.665, 53.858] MW` (0 flips) | `[48.771, 51.713]` / `[46.665, 53.858] MW` | **EXACT** |

### A.3 Internal Consistency & Claim Verification (Part A Step 6)

1. **MISMATCH #1 (Must-Fix in Answer Blocks Only — Step 1 Wrong-Approach Block-Flip Claim & Typo):**
   - Holding golden `sigma_jump = 29.7223 MW` and `R_vpp = 32.7105 MW`, the indifference threshold where `FCR_50MW` flips to `FCR_60MW` is **`c_opp = 114.4568 EUR k/MW-yr`**.
   - **Recomputed single-step counterfactuals:**
     - `Plain OLS` (`127.4336`), `15-min diff` (`123.4081`), `ARDL(3,3)` (`124.9172`), `DL(12)` (`125.1690`), and `Naive Forward OLS` (`131.3017`) all yield `R* = 53.79–54.31 MW` with `C(50) < C(60)` by `EUR 0.09–0.17 M/yr`. They flip the merchant band (`MID -> LOW`, yielding **`FCR_50MW|VPP_30MW|LOW`**), **NOT** the discrete reserve block `FCR_50MW -> FCR_60MW`.
     - Only `VAR(3)` cumulative IRF (`98.0632 < 114.46`, `R* = 56.05 MW`, `C(60) = 11.3015 < C(50) = 11.4655`) and `2-step VAR(3)` plug-in with `P_t` (`77.3066 < 114.46`, `R* = 57.51 MW`, `C(60) = 10.7351 < C(50) = 11.1066`) actually flip the discrete block to **`FCR_60MW|VPP_30MW|LOW`**.
   - **Where the written blocks err:**
     - *Supplementary Answer 2* states that *every* backward-looking and non-IV forward route `"understates permanent lock-up in the LOW band, and flips the reserve block from FCR_50MW to FCR_60MW."` (Overstated for 5 of the 7 listed routes.)
     - *Alternatives Box — Tempting wrong approaches #2* contains the garbled typo `"(both LOW, flipping FCR_50MW to FCR_50MW alone; ...)"`—which is both nonsensical and wrong for `VAR(3)` IRF (`98.06`, which flips to `FCR_60MW`).
2. **REBUILDABILITY NOTE #2 (Must-Fix in Answer Blocks Only — Step 2 Sub-Step 3):**
   - Step 2 sub-step 3 specifies `v_j = 0.04` (fitted `0.2149`) and `Sheppard dh^2/12 cell-variance correction` without explicitly stating that: (i) jump variance is parameterized as excess standardized variance `(1 + v_j) * sigma_k^2` (whereas `v_j * sigma_k^2` yields `22.77 MW` and fails Q4); (ii) `dh^2/12` is added solely to the AR(1) transition residual variance `tau^2` (not `Var(h_t)` in `phi`'s denominator); and (iii) `MAD109` is median-centered rolling MAD. Adding one parenthetical sentence makes Step 2 sub-step 3 completely self-contained.
3. **All Other Author Valid-Route & Wrong-Approach Claims Verified:**
   - **Step 1 Valid Routes:** `LIML` (`195.8846`), `4-Lag Wind-Only HAC GMM` (`195.6040`), `Split-Half Avg HAC GMM` (`195.2737`), `Predetermined-Wind 2SLS` (`195.8188 / 195.7639` vs `195.8239`), `Lagged-State CS-VAR` (`195.8137` vs `195.8155`). All verified.
   - **Step 2 Valid & Wrong Routes:** `Bipower Variation` (`16.7538 MW`), `MedRV` (`19.3802`), `MinRV` (`21.3699`), `Tripower` (`19.3486`), `25-tick MAD 4.0-sigma` (`14.7319`), `Static 3.5*SD` (`25.1873`, Q4 `kurt = +2.3376`, `JB p = 0.0000`), `Unconstrained Tick Raw GARCH(1,1)-Merton` (`35.5286 MW`, `p = 30.38%`), `Sparse-capped Raw GARCH(1,1)-Merton` (`kurt = +0.2059`, `JB p = 0.0001`), `Hourly Log-GARCH(1,1)-Bimodal` (`33.7516` vs `33.7104 MW`, `JB p = 0.4492` vs `0.4403`), `Kitagawa K=17/25` (`29.2256/30.0358` vs `29.2482/30.0599`), `Kitagawa Merton-Scaled` (`27.757` / `27.089` vs `27.2623`), `LOO bw=12/16/24` (`30.09–30.55` vs `30.78–31.54`). All verified.
   - **Step 3 Valid & Wrong Routes:** `Truncated-Normal EM` (`0.311530 / 32.7106 MW`, matches MLE at convergence vs author's earlier-stopped `32.7039`), `Student-t15` (`0.309350 / 32.4818`), `Logistic` (`0.306123 / 32.1429`), `Correlated BVN` (`0.301559`, `rho = 0.1094`, `31.6637`), `4-Corridor Stratified` (`0.315533 / 33.1310`), `Poly2 @ p05` (`15.6622`, `Delta BIC = +173.39`, `skew = -0.0942`), `Deterministic-Kink NLLS` (`0.234670`, `24.6404 MW`, `2,843/4,800 = 59.23%`, `Delta BIC = +130.76`, BIC-adjusted `Vuong z = +5.86`, tight-kink `n = 932`, `-0.6787 kW`, `t = -5.55`, `skew = -0.1562`, `Levene F = 26.12`), `Clark-Expectation NLLS` (`SSE_drop = 1016.15`, `F = 59.45`, `0.295304`, `31.0069 MW`), `Ordinary 2-comp MoE` (`24.08 MW`, `Delta BIC = +124.58`), `SFA` (`10.15–10.29 MW`, `Delta BIC = +597.98` to `+1096.04`). Legacy v2.4 combined (`40.72 MW`, `FCR_40MW|VPP_10MW|LOW`) and Standard-DE combined (`32.53 MW`, `FCR_30MW|VPP_20MW|LOW`) both exact.

---

## Part B: Adversarial Determinism Audit

### B.1 Committed Answer & Deciding Steps
- **Committed answer:** `FCR_50MW|VPP_30MW|MID` (`C(50) = EUR 13.1516 M/yr`, `R* = 49.677 MW`), fed by three independent structural chains:
  - **Step 1 (`c_opp = 195.59`, `MID [155, 245)`):** forward-looking intertemporal Euler equilibrium vs backward-looking/non-IV pass-through.
  - **Step 2 (`sigma_jump = 29.72 MW`, `FCR_50MW` band `(25.29, 35.02) MW`):** sparse (`<= 15%`), Q4-calibrated continuous/jump ACE deconvolution vs multipower/threshold/self-including-kernel/unconstrained-Merton shortcuts.
  - **Step 3 (`R_vpp = 32.71 MW`, `VPP_30MW [25, 35)`):** stochastic short-side disequilibrium deconvolution vs reduced-form/SFA/MoE/deterministic-kink attenuation.

### B.2 Comprehensive Adversarial Fork Table (26 Forks Run in Code)

| # | Stage / Choice Point | Alternative Tested in Code | Source | Computed Figure & Call | Leaves Band / Flips Call? | Pin (Quoted Rule or Data Refutation) & Convention Class |
|---|---|---|---|---|---|---|
| 1 | **Step 1** Instrument / IV Family | Predetermined-Wind 2SLS (`[1, W_t..W_{t-2}]` / `[1, W_t..W_{t-3}, P_{t-1}]`), LIML, Wind-4/6 HAC GMM, Lagged CS-VAR, HAC `lags=0..24`, Split-Half GMM | Box valid + choice point | `c_opp = 195.27–195.88` (Q4 `p = 0.400`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — all stay within `±0.2%` of golden (`MID`) and lock `FCR_50MW`. |
| 2 | **Step 1** Exogeneity of `W_t` | Strictly lagged instruments excluding `W_t` (`[1, W_{t-1..t-4}, P_{t-1}]` & `[1, W_{t-1..t-3}, P_{t-1..t-2}]`) | Adversarial choice point | `c_opp = 184.72–187.19` (Q4 `p = 0.47–0.49`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **No flip** — stays strictly inside `MID` and `FCR_50MW`; also C-test confirms `W_t` exogeneity (`C = 0.26, p = 0.6103`) while excluding `W_t` causes near-collinear weak ID (`corr(W_hat, P_next_hat) = -0.9959`). |
| 3 | **Step 1** Hybrid Euler (`+W_{t-1}` / `+P_{t-1}`) | Add lagged wind `W_{t-1}` (`t = 0.25`) or lagged price `P_{t-1}` (`t = -0.70`) or both to structural Euler | Adversarial choice point | `c_opp = 181.86–191.00`, **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Stated + Data-refuted** — Schedule Sec. 2.1: *"with no separate direct lagged-wind ramping surcharge once forward clearing expectations are reflected"*; neither lag is statistically significant (`|t| <= 0.74`), and all stay `MID` / `FCR_50MW`. |
| 4 | **Step 1** Aggregation Grain | Hourly-aggregated 4-tick Euler GMM (`8,760` hrs) | Adversarial choice point | `c_opp = 185.61` (Q4 `p = 0.146`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Stated + No flip** — Schedule Sec. 2.1 specifies `"35,040-interval calendar-2027 15-minute ... step 0.25 h"`, and even aggregated keeps `FCR_50MW\|VPP_30MW\|MID`. |
| 5 | **Step 1** Q4 Split Definition | Calendar Q1–Q3/Q4 (`26,208 / 8,832`) vs 75/25 (`26,280 / 8,760`) | Choice point | `Wald = 4.65 (p = 0.4605)` vs `5.13 (p = 0.4008)`, **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Invariant** — identical pass/fail across both split conventions. |
| 6 | **Step 1** Backward & Non-IV Routes | Plain OLS (`127.43`), 15-min diff (`123.41`), `ARDL(3,3)` (`124.92`), `DL(12)` (`125.17`), Naive Fwd OLS (`131.30`), `VAR(3)` IRF (`98.06`), 2-step `VAR(3)` w/ `P_t` (`77.31`), Lead-Lag OLS (`128.99–131.52`) | Box wrong + adversarial | `LOW` (`FCR_50MW\|VPP_30MW\|LOW` for `123–131`; `FCR_60MW\|VPP_30MW\|LOW` for `77–98`) | **Yes / Flips** | **Stated + Forced (PINNED)** — Schedule Sec. 2.1 requires forward clearing expectations passing Q4 orthogonality (`joint p >= 0.05`); all fail Q4 at `p = 0.0000` (`Wald = 162.7–713.5`) and ignore price-to-next-wind Granger anticipation (`t = -52.89`). |
| 7 | **Step 2** Kitagawa Grid Resolution (`B=6`) | Hourly Kitagawa HMM-SVJ `K = 15, 17, 21, 25, 31, 41, 61, 81, 101` (`shep=0/1`), `16..120` EM iters, Direct Exact MLE (`K=21`), Calendar Q4 split | Box valid + choice point | `sigma_jump = 28.91–31.43 MW` (Direct MLE `30.52 MW`, `p = 8.27–10.69%`, Q4 `JB p = 0.23–0.86`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — tightly converged across `K`, iterations, Sheppard rule, and Q4 split. |
| 8 | **Step 2** Tick-Level (`B=1`) Kitagawa HMM-SVJ (Direct MLE & Fine Grid) | Direct Exact MLE `B=1, K=21` (`ll = -238,821.2`) & `K=31` (`ll = -238,820.7`); fine-grid EM `K=31, 41, 61, 81, 101` (bimodal) & `K=41, 61, 81` (sparse Merton) | Strongest adversarial rival | Direct MLE `30.39 / 30.45 MW` (Q4 `JB p = 0.90`); fine EM `27.11–30.42 MW` (bimodal), `26.09–27.71 MW` (Merton), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — exact continuous-state tick SVJ agrees completely with hourly Kitagawa (`30.4` vs `29.7 MW`, all `FCR_50MW`). |
| 9 | **Step 2** Tick-Level (`B=1`) Coarse-Grid Midpoint-EM Bug (`K=21`) | Naive midpoint-formula EM M-step on `B=1, K=21` (`dh = 0.1672` vs true `tau = 0.0463`) | Adversarial stress test | `24.53 MW` (bimodal) / `20.93 MW` (Merton) (`FCR_40MW`) | **Yes / Flips** | **Forced / Numerical Error (PINNED)** — Midpoint M-step when `dh = 3.6 * tau` suffers severe discretization error, **dropping the exact log-likelihood by 1,522 points** (`-240,343.3` vs true `K=21` MLE `-238,821.2`) and inflating `tau` 5x (`0.046 -> 0.229`). Direct MLE on the exact same `K=21, B=1` grid recovers `ll = -238,821.2` and `30.39 MW` (`FCR_50MW`). |
| 10 | **Step 2** Zero-Mean Merton-Scaled Kitagawa (`B=6`) | `K=21, 31` sparse-capped (`<=15%`) Merton-Scaled HMM-SVJ (note: `K >= 41` and Direct MLE fail Q4 `JB p = 0.010–0.036`) | Box valid + adversarial | `27.09–28.37 MW` (Q4 `JB p = 0.068–0.545`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** where Q4 passes (`K=21, 31`); all lock `FCR_50MW`. |
| 11 | **Step 2** Leave-One-Out (`k(0)=0`) Gaussian-Kernel SVJ-EM | `bw = 6, 12, 16, 24` (uniform & octile, continuous-only & exact-EM; `bw=36` fails Q4 `JB p=0.028`) | Box valid + choice point | `29.98–31.54 MW` (`p = 7.3–11.6%`, Q4 `JB p = 0.26–0.80`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — all out-of-observation Q4-passing LOO kernels lock `FCR_50MW`. |
| 12 | **Step 2** Self-Including (`k(0)>0`) Gaussian-Kernel SVJ-EM | `bw = 6, 12, 16, 24` with `k(0) > 0` | Box wrong + adversarial | `11.63 / 23.50 / 25.48 / 26.98 MW` (`bw=6, 12` flip to `FCR_30/40MW`) | **Yes / Flips** | **Stated (PINNED)** — Schedule Sec. 2.2 explicitly requires `"local continuous volatility computed without using that interval itself"`; `k(0) > 0` directly violates that rule. |
| 13 | **Step 2** Unconstrained GARCH / JF-GARCH / Log-GARCH / EGARCH / EWMA (`B=6` & `B=1`) | 40+ unconstrained specs (Merton-Sc & Bimodal-Sc across Raw & JF GARCH, Log-GARCH, EGARCH, EWMA at hourly & tick resolution) | Strongest adversarial rival | `35.15–36.74 MW` (`FCR_60MW`) when Q4 passes, with `p_jump = 20.9%–33.8%` | **Yes / Flips** | **Stated (PINNED)** — Schedule Sec. 2.2 & workbook `S2_MAX_JUMP_RATE = 0.15` explicitly cap discrete trips at `"at most 15% of 10-minute intervals across the year"`; every flipping unconstrained spec assigns `21%–34% > 15%`. |
| 14 | **Step 2** Sparse-Capped (`<=15%`) Merton & Additive-Jump GARCH Family (`B=6` & `B=1`) | 60+ sparse-capped Merton-Sc, Merton-Add, and Bimodal-Add specs across Raw/JF GARCH, Log-GARCH, EGARCH, EWMA (hourly & tick) | Strongest adversarial rival | `23.68–32.57 MW`; **0 of 60+ pass Q4** (`kurt = +0.11..+0.48`, `JB p = 0.0000..0.0360`) | Fails Q4 | **Stated + Data-refuted (PINNED)** — Every single sparse-capped Merton and Additive-Jump GARCH-family model fails Schedule Sec. 2.2's Q4 calibration (`JB p < 0.05` and/or `|kurt| > 0.15`). |
| 15 | **Step 2** Sparse-Capped (`<=15%`) Bimodal-Scaled GARCH / Log-GARCH / EGARCH / EWMA (`B=6` & `B=1`) | `HR Raw-EGARCH` (`33.37 MW`, `p=13.9%`), `TK Raw-EGARCH` (`33.34 MW`, `p=14.0%`), `TK Raw-LogGARCH` (`33.34 MW`, `p=11.9%`), `TK JF-EWMA-sp` (`32.92 MW`, `p=13.5%`), `HR Raw-LogGARCH` (`33.71–33.75 MW`), `HR/TK Raw-GARCH` (`32.71–32.86 MW`) | Strongest adversarial rival + box valid | `32.71–33.75 MW` (Q4 `JB p = 0.30–0.63`), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — every sparse (`<=15%`), Q4-passing GARCH-family model across BOTH hourly and tick grids locks `FCR_50MW`! (Note: `HR JF-EWMA-ex CAP15` at `34.28 MW` violates `<=15%` empirically at `p_emp = 16.00%`, and still locks `FCR_50MW` alone.) |
| 16 | **Step 2** Free-State MS-HMM (`K=2..6`) & HRS Kalman SVJ | `MS-HMM K=3..6` (`B=6`, bimodal & `K=4` merton); `HRS-Kalman SVJ` (`B=1` & `B=6`) | Adversarial rival families | Passing: `MS-HMM K=3..6` `30.66–33.23 MW`, `HRS-Kalman B=1` `29.62 MW`; **`FCR_50MW\|VPP_30MW\|MID`** (`K=2` & `HRS B=6` fail Q4 `JB p <= 0.008`) | No / No | **Valid route** — all Q4-passing MS-HMM and continuous-state Kalman models lock `FCR_50MW`. |
| 17 | **Step 2** Multipower, Thresholds, Static & Global 2-GMM | `BV` (`16.75`), `MedRV` (`19.38`), `MinRV` (`21.37`), `TPV` (`19.35`), `25-tick MAD 3.0–4.0σ` (`14.73–23.56`), `Local-BV` (`8.74–18.76`), `Static 3.5*SD` (`25.19`), `Global 2-GMM` (`40.72` / `p=23.9%`) | Box wrong + choice point | `FCR_30MW`, `FCR_40MW`, or `FCR_60MW` | **Yes / Flips** | **Stated + Data-refuted (PINNED)** — Every single one fails Schedule Sec. 2.2's Q4 Gaussian diffusion gate (`JB p = 0.0000–0.0001`, `kurt = +0.19..+2.62`) and Global 2-GMM also violates `<=15%` (`23.9%`). |
| 18 | **Step 3** Alternative Short-Side Distributional Families | `Truncated-Normal EM` (`32.71`), `Student-t15/t10/t5` (`32.48 / 32.32 / 31.77`), `Logistic` (`32.14`), `Correlated BVN` (`31.66`, `rho=0.109`), `Clark-Expectation NLLS` (`31.01`) | Box valid + choice point | `R_vpp = 31.01–32.71 MW` (**VPP_30MW**), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — tightly clustered in `[31.01, 32.71] MW`, zero flips. |
| 19 | **Step 3** Heterogeneity / Panel / Interaction Specs | `4-Corridor Stratified MN` (`33.13`), `Corridor FE` (`32.84`), `48-Substation Grid FE` (`32.82`), `48-Substation Both FE` (`32.78`), `MN + kwh*soc` (`33.20`), `MN + load*temp` (`32.71`) | Adversarial choice point | `R_vpp = 32.71–33.20 MW` (**VPP_30MW**), **`FCR_50MW\|VPP_30MW\|MID`** | No / No | **Valid route** — substation/corridor FE and branch interactions leave `R_vpp` essentially unchanged inside `VPP_30MW`. |
| 20 | **Step 3** Deterministic-Kink Additive-Error NLLS | `Y = min(mu_VPP, mu_grid) + eps` | Strongest Step 3 rival (box wrong) | `beta_DR = 0.234670`, `R_vpp = 24.6404 MW` (**VPP_20MW**), flips to **`FCR_50MW\|VPP_20MW\|MID`** | **Yes / Flips** | **Forced / Data-refuted + Standard Practice (PINNED)** — Rejected by `Delta BIC = +130.76`, BIC-adjusted `Vuong z = +5.86`, nested `Clark-Expectation NLLS` (`F = 59.45`, `SSE_drop = 1016.15`, restoring `31.01 MW` `VPP_30MW`), tight-kink Jensen attenuation (`-0.6787 kW`, `t = -5.55`, `n = 932`), kink skew (`-0.1562`), and Levene variance compression (`F = 24.5–34.8`, `p < 1e-6`). Standard econometrics treats deterministic-kink NLLS as biased under stochastic two-sided regimes (`sigma_vpp = 4.25, sigma_grid = 4.59 kW`). |
| 21 | **Step 3** Reduced-Form, Slicing, QR, SFA, MoE | `Pooled OLS` (`10.04`), `Multi OLS` (`10.03`), `Poly2 @ p05/min` (`15.66/16.31`), `Low-Load 5–20%` (`12.70–14.07`), `QR(0.95)` (`11.62–13.36`), `NHN/BC SFA` (`10.15–10.29`), `2-comp MoE` (`24.08`) | Box wrong + adversarial | `VPP_10MW` or `VPP_20MW` (flips tier) | **Yes / Flips** | **Forced / Data-refuted (PINNED)** — Overwhelmingly rejected by likelihood/BIC (`Delta BIC = +124.6` to `+1096.0`), residual skewness (`-0.094` to `-0.158`), and failure to model the two-sided stochastic minimum (Schedule Sec. 2.3 asks for structural capability `"prior to local 2027 distribution-feeder thermal and loading curtailment"`). |
| 22 | **Step 3** Fleet Capacity Constant | Scaling `beta_DR` by empirical 480-unit OEM sum (`33.4474 MWh`) instead of contractual `105.0 MWh` | Constant fork check | `R_vpp = 10.42 MW` (`VPP_10MW`) | **Yes / Flips** | **Stated (PINNED)** — Schedule Sec. 2.3 and workbook `Contract_Parameters` (`S3_Q_VPP_MWH = 105`) literally prescribe `"R_vpp = 105.0 * beta_DR (MW)"`. |
| 23 | **Constants** Contractual Formula Constants | `S1_OPP_MULT = 52`, `S2_JUMP_DIVISOR = 18500`, `S2_MAX_JUMP_RATE = 0.15`, `S3_Q_VPP_MWH = 105`, `kappa = 6.20`, `P_pen = 4.00`, `N_yr = 400`, FCR/VPP/Opp bounds & tie-break | Constant check | All exact | No | **Stated (PINNED)** — 100% of constants match identically between `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx` with zero contradictions. |
| 24 | **Conformation** `AMENDED` Rows & Deduplication | Dropping `AMENDED` vs retaining max `(export_batch_rev, seq)` | Data anomaly check | Identical (`35,040 / 35,040 / 52,560 / 4,800 / 480`) | No / No | **Stated + Invariant** — Every `AMENDED` row is strictly `R1` superseded by an `R2` `VALID`/`SETTLED`/`FINAL`/`ACTIVE` row (`0` ties). |
| 25 | **Conformation** Excluded Distractors & Units/Folds/Rollups | Including Portugal REN / Ebro / Pyrenees / Madrid, or skipping unit scaling / DST folds / rollup pruning | Population & anomaly check | Corrupted scales (`1000x` kW, `100x` cEUR) or wrong scope | **Yes / Corrupts** | **Stated (PINNED)** — Schedule Sec. 1.1 explicitly excludes all four reference archives; Sec. 1.2 & `iberred_telemetry_conformation_etl.py` v2.4.0 explicitly mandate all unit, DST fold, quarantine, and leaf-pruning rules. |
| 26 | **Cross-Route Corners** `Step 1 x Step 2 x Step 3` | Full `2,200`-combination adversarial matrix (`10` Step 1 x `22` compliant `<=15%` Step 2 x `10` Step 3) | Corner check | **`0` flips out of `2,200` combinations** (all `FCR_50MW\|VPP_30MW\|MID`); Author 216 core `R* in [48.771, 51.713]` (`min margin EUR 0.4994 M`), 324 ext `[46.665, 53.858]` (`min margin EUR 0.1671 M`) | No / No | **Pinned** — even extreme cross-family corners keep `FCR_50MW\|VPP_30MW\|MID` invariant (the only 7 flips in the 2,300 superset required non-compliant `p_emp = 16.00% > 15%` `HR JF-EWMA-ex` paired with weak-ID/hourly Step 1). |

### B.3 Convention Check, Prompt-Instruction Replay, Margin, & Reproducibility

1. **Convention Check (Part B Step 5):** Every deciding convention (`35,040` 15-min grain, Q4 orthogonality gate `p >= 0.05`, no direct lagged-wind surcharge, `RV = IV + JV`, `<= 15%` discrete trip cap, out-of-observation Q4 Gaussian diffusion gate with all 4 numeric bounds, `R_vpp = 105.0 * beta_DR`, inclusive lower-bound tiers/bands, convex `C(R)` formula, lower-MW tie-break, and 4 excluded archives) is **explicitly stated** in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`, with **zero contradictions** across documents.
2. **Prompt-Instruction Replay & Population-as-Named (Part B Step 6 & Rule 4):**
   - *"What 2028/29 fast-reserve block and virtual power plant accreditation tier should IberRed Grid Storage and Balancing S.A. lock in under its balancing schedule"* -> literal solver applies Schedule IR-BAL-2028 to Meseta Norte (`ES_MESETA_NORTE`) -> **`FCR_50MW|VPP_30MW|MID`** (exact match).
   - *"and what drives the opportunity cost, contingency risk, and distributed storage yield behind that setting?"* -> literal solver reports structural drivers and certified figures (`c_opp`, `sigma_jump`, `beta_DR`/`R_vpp`) -> exact match.
   - *"CSV schedule... linked workbook... upgraded Python conformation pipeline that rebuilds every certified figure from the archived station feeds"* -> deliverables explicitly specified in Supplementary Answer 5 -> exact match.
3. **Margin Assessment (Part B Step 7):**
   - **Zero defensible variants cross any threshold** (`PASS`).
   - **Thin-margin notes (for `improve`, NOT a fail):**
     - *Step 2 (`sigma_jump`):* Golden `29.72 MW` sits centrally in `(25.29, 35.02) MW` (margins `4.43 MW` below, `5.29 MW` above), and the core 6-route spread is tight (`2.29 MW`: `29.25–31.54 MW`), but across all sparse Q4-passing families (`27.26–33.75 MW`, spread `6.49 MW`) the upper edge (`33.75 MW` under Hourly Log-GARCH-Bimodal) sits `1.27 MW` below the `35.02 MW` boundary (`< 2x` cross-family spread).
     - *Step 3 (`R_vpp`):* Golden `32.71 MW` sits inside `[25.0, 35.0) MW` with `2.29 MW` headroom to `35.0 MW`, while valid structural variants span `1.54 MW` (`31.66–33.20 MW`; `2.29 < 2 * 1.54 = 3.08 MW`).
     - *Combine (`C(50)` vs `C(60)`):* Golden margin is `EUR 0.8113 M/yr` (`0.4994 M/yr` worst-case across 216 core combos; `0.1671 M/yr` worst-case across 324 extended combos).
4. **Reproducibility (Part B Step 9):**
   - All three main estimators are deterministic (closed-form 2-Step HAC GMM; fixed-initialization Kitagawa EM; BFGS Maddala-Nelson MLE). Testing 3 perturbed random starting seeds on Step 2 Kitagawa EM (`seeds 101, 202, 303` -> `29.35–31.23 MW`) and 3 random starting seeds on Step 3 Maddala-Nelson MLE (`seeds 11, 22, 33` -> identical `logLik = -13579.9257`, `beta_DR = 0.311529–0.311530`, `R_vpp = 32.7106 MW`) reproduces **`FCR_50MW|VPP_30MW|MID`** on every seed.

---

## Fix (`must_fix` — Answer Blocks Only; `prompt.txt` and `inputs/` Untouched)

**Where:** `submission.md` (solution answer blocks only; **no** changes to `prompt.txt` or `inputs/`).

1. **Fix inaccurate wrong-approach block-flip claim in Supplementary Answer 2 and literal typo in Alternatives Box (`Tempting wrong approaches #2`):**
   - *Supplementary Answer 2 (end of paragraph):* Replace *"understates permanent lock-up in the LOW band, and flips the reserve block from `FCR_50MW` to `FCR_60MW`"* with:
     > *"understates permanent lock-up in the LOW band (`< 155` EUR k/MW-yr), flipping the composite lock-in schedule off `FCR_50MW|VPP_30MW|MID` to `FCR_50MW|VPP_30MW|LOW` for plain OLS (`127.43`), 15-min differences (`123.41`), `ARDL(3,3)` (`124.92`), `DL(12)` (`125.17`), and naive forward OLS (`131.30`) — and crossing the `114.46` EUR k/MW-yr block-flip threshold to flip the reserve block itself to `FCR_60MW|VPP_30MW|LOW` for `VAR(3)` cumulative IRF (`98.06`) and 2-step `VAR(3)` plug-in conditioning on `P_t` (`77.31`)."*
   - *Alternatives Box — Tempting wrong approaches #2:* Replace *"(both LOW, flipping `FCR_50MW` to `FCR_50MW` alone; naive forward OLS lands LOW at `EUR 131.2998`, and 2-step `VAR(3)` plug-in with `P_t` collapses to `EUR 77.3066`)"* with:
     > *"(both LOW: `ARDL(3,3)` flips the schedule to `FCR_50MW|VPP_30MW|LOW` while `VAR(3)` cumulative IRF crosses `114.46` and flips the block itself to `FCR_60MW|VPP_30MW|LOW`; naive forward OLS lands LOW at `EUR 131.3017` -> `FCR_50MW|VPP_30MW|LOW`, and 2-step `VAR(3)` plug-in with `P_t` collapses to `EUR 77.3066` -> `FCR_60MW|VPP_30MW|LOW`)"*
2. **Add one parenthetical rebuildability sentence to Step-by-Step (`Independent step 2`, sub-step 3):**
   - Explicitly state that: (i) `MAD109` is the median-centered 109-tick rolling MAD scale (`median(|y - med_109(y)|) / 0.6745`); (ii) symmetric bimodal jumps have conditional variance `(1 + v_j) * sigma_k^2` (additive excess standardized variance `v_j` over continuous unit diffusion); and (iii) the Sheppard `dh^2/12` cell-variance correction is added to the AR(1) transition residual variance `tau^2`.
