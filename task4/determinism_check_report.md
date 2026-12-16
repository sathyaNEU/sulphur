# Holistic Audit v6  -  Determinism Mode Report (`task4`, Pass 2)

- **Task**: `task4` (Yarra Predictive Systems  -  January 2027 MERIDIAN-9 Settlement Screening Rollout under SAP-2027)
- **Mode**: `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A-E)
- **Workspace**: `judge-task4-arch18-p2` (`created`: `2026-12-16T12:33:00`, `input_files`: `14`, `prompt_rewritten`: `true`)
- **Manifest MD5s**:
  - `prompt.txt`: `3e880f0938bf9eb1cd00f2b99e48d84f`
  - `target.zip`: `8fd181dadaa8c86938400f24bceb46b6`
  - `submission.md`: `ab6ec957c889370b2312cef3e589bfaa`

---

## Executive Summary

- **Verdict**: **DETERMINISTIC**
- **Disposition**: **APPROVE**
- **correctness**: `correct`
- **figures_checked**: `52` (all 14 archive reconciliation counts/diagnostics, all 6 primary 2027 forecasts + bands, 1 combined Annual SLA Loss Exposure + sensitivity range, all 3 decision axes, and 28 shortcut/variant claims across Steps 1-3 and Combine)
- **mismatches**: `none` (all 6 primary forecasts, all 3 decision axes, all archive counts, and all shortcut calls reproduce; two non-blocking prose/precision notes are listed under *Improve*)
- **decision_reproduces**: `yes` (`Authorize January 2027 MERIDIAN-9 rollout`, `Burst-Elastic Compute`, `Tier-2 Elevated SLA Reserve (AUD 7.5M funded)`)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 of 24 tested forks/rivals flip the call without an explicit quoted policy pin or decisive SAP-2027 Section 3.4 empirical refutation; all defensible rivals land inside the author's stated bands)
- **giveaways**: `none`
- **Fix**: `where: none` (no prompt, input-file, or blocking answer-block edit required; see *Non-Blocking Improve Notes* below for optional wording polish).

---

## Step 0: Pre-Flight & Archive Reconciliation

1. **Answer present**: **PASS**. Final Recommendation, Supplementary Questions (deliverables + all 6 primary forecasts with units and bands), Step-by-Step Solution (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (3 valid-route families + 2 tempting wrong approaches with explicit pins) are all populated with concrete computed figures.
2. **Inputs belong to task**: **PASS**. All 14 input files under `inputs/` match Yarra Predictive Systems Pty Ltd, MERIDIAN-9, SAP-2027-R1, the four Australian clearing hubs (`MEL-01`, `SYD-02`, `BNE-03`, `PER-04`), settled 2026 archives, and the ratified November 2026 deployment track schedule.
3. **Independent Archive Reconciliation (`work/step0_audit.py`)**:

| Archive / File | Check | Derived (Code) | Author Claim | Status |
|---|---|---:|---:|---|
| `pipeline_cycle_profiles_2026.csv` | Raw rows | 99,754 | 99,754 | EXACT |
| `pipeline_registry_2026.tsv` | Registry rows | 1,690 (1,600 COMPLETED, 52 ABORTED, 38 SUPERSEDED) | 1,690 (52 aborted, 38 superseded, 1,600 finalized) | EXACT |
| Conformed Step 1 telemetry | Completed observations | 96,000 (1,600 runs × 60 steps, `cycle_frac` 0.0 to 1.0) | 96,000 observations | EXACT |
| Conformed Step 1 `active_cu` | Grand mean `P_bar_hist` | 80.660523 CU (2,081 signed negative rows retained) | 80.66 CU | EXACT |
| `shadow_triple_scores_2026.csv` | Total rows / triples | 33,600 rows / 84 unique triples (exact 400/triple) | 33,600 evals / 84 triples | EXACT |
| Pre-cutover Q1 shadow rows | `eval_date < '2026-04-01'` | 8,306 rows (2,002 have $\ge 1$ score $\le 1.0$; 248 have all 3 $\le 1.0$) | 8,306 pre-April Q1 records | EXACT |
| Shadow anomaly base rate | Empirical $\hat{\pi}$ vs target $\pi$ | 3,345 / 33,600 = 0.099554 (policy ref 0.10, Brier 0.09) | 10% target base rate (ref Brier 0.09) | EXACT |
| `batch_transaction_features_2026.csv` | Historical txn rows | 35,894 rows across 600 unique `batch_id` (0 nulls, 0 unmatched) | 35,894 individual txn rows | EXACT |
| `batch_settlement_audits_2026.sqlite` | `batch_audit_totals` | 645 rows (555 v1 FINALIZED, 45 v1 SUPERSEDED_PRELIM, 45 v2 FINALIZED) | 45 superseded v1 dropped → 600 finalized | EXACT |
| Settled 2026 exceptions | Finalized sum of `exception_count` | 18,540 (across 35,894 txns; batch sizes 50-70) | 18,540 settled exceptions | EXACT |
| `scheduled_2027_stress_batches.csv` | 2027 stress roster | 12,000 rows = 200 batches × exact 60 txns/batch | 200 batches (12,000 rows of 60 txns) | EXACT |
| `deployment_tracks_2027.xlsx` | Ratified vs Provisional | `Ratified_Nov2026`: [0,2.00)/[2.00,2.95)/≥2.95; [0,5.40)/[5.40,7.75)/≥7.75; penalty AUD 0.25M | Matches verbatim (`Provisional_Aug2026` excluded) | EXACT |
| Excluded operational files | SAP-2027 Section 1.2 | `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, `support_ticket_queue_2026.csv` (1,843 rows) | Explicitly excluded | EXACT |

---

## Part A: Solution Correctness (Independent Derivation Before Comparison)

### 1. Deciding Figures & Completeness

All six primary SAP-2027 Section 3 forecasts, the combined Annual SLA Loss Exposure, and all three Section 4 decision axes are present, unambiguous in units and basis, and consistent across Final Recommendation, Supplementary Questions, and Step-by-Step Solution:

| Deciding Item | Independent Derivation (Code) | Author Primary (Band) | Agreement |
|---|---|---|---|
| **Rollout Authorization** | **AUTHORIZED** (`AUD 6.410M < AUD 7.75M`) | **Authorize** (reject Containment/Hold) | **EXACT** |
| **Compute Posture** | **Burst-Elastic Compute** (`2.622-2.647` in `[2.00, 2.95)`) | **Burst-Elastic Compute** | **EXACT** |
| **SLA Reserve Tier** | **Tier-2 Elevated SLA Reserve (AUD 7.5M)** (`AUD 6.410M` in `[5.40, 7.75)`) | **Tier-2 Elevated SLA Reserve (AUD 7.5M)** | **EXACT** |
| **Step 1a: `P_sync`** | `211.47 CU` (exact analytic-$z$, $n_a=121$, 26-RBF, $\sigma_\epsilon=27.08$ CU); `207.2-216.1 CU` on 31×11 discrete grids | `213.5 CU` (`207.1 to 219.9 CU`) | **AGREE** (0.95% diff, well inside ±3% band) |
| **Step 1b: `kappa_sync`** | `2.6217` (exact analytic-$z$); `2.569-2.679` on 31×11 discrete grids | `2.647` (`2.568 to 2.727`) | **AGREE** (0.95% diff, well inside ±3% band) |
| **Step 2a: `C_9`** | `0.5839` (`eps=1e-7`, pairwise `Cov(S)` + `1e-4` PSD floor, $V_9=0.67176$); `0.5777` (PSD corr); `0.5755` (Gaussian EM MLE) | `0.5839` (`0.5664 to 0.6066`) | **EXACT** |
| **Step 2b: `BSS_9`** | `0.3827` (exact match); `0.3747` (PSD corr); `0.3718` (Gaussian EM MLE) | `0.3827` (`0.3633 to 0.4127`) | **EXACT** |
| **Step 3a: `E[N_breach]`** | `61.622` (25-node GH logit H-LLP, Binom-mean hist, exact PB fwd, $\tau=1.5350$, LL `-2079.07`); `62.961` (exact PB hist) | `61.62` (`59.77 to 65.33`) | **EXACT** |
| **Step 3b: `E[Excess]`** | `262.70` (primary exact match); `280.21` (exact PB hist) | `262.7` (`254.8 to 308.5`) | **EXACT** |
| **Combine: `Annual_SLA_Exposure_M`** | `(1 - 0.583898) * 61.622 * 0.25 = AUD 6.4103M` | `AUD 6.410M (AUD 6.41M)` (variants `5.980M-7.042M`) | **EXACT** |

### 2. Independent Derivation Notes & Verification of Every Claimed Shortcut / Diagnostic

#### Independent Step 1 (`work/step1_explore.py`, `work/step1_models.py`, `work/step1_exact.py`, `work/step1_verify_all.py`, `work/step1_repro_check.py`)
- **Data structure uncovered independently**: The 1,600 finalized curves have two sharp bursts centered near $u \approx 0.244$ and $u \approx 0.746$ (widths $\approx 0.045$) whose amplitudes are strongly **antithetic** ($a_1 \approx 162.6, a_2 \approx 163.1, c_0 \approx 48.1$, antithetic mode $b_1 \approx +99.8, b_2 \approx -100.6$), combined with monotone run-to-run power-warping $t^{\exp(a_i)}$ ($\sigma_a \approx 0.816$). Under synchronized scheduling ($a_i = 0$), the population-mean underlying profile $\mu(t)$ has two equal-height peaks around `210-213 CU` (`kappa ~ 2.61-2.65`).
- **Exact analytic-$z$ derivation**: Marginalizing the Gaussian amplitude factor $z_i$ analytically via the rank-1 Woodbury identity over a dense 121-point uniform $a$-grid drives residual SD right down to the model-free second-difference noise floor (`27.08 CU` vs `27.116 CU`), achieves marginal LL `-463,313.6` (`+25,317 nats` over single-template elastic warping `-488,630.9`), and yields `P_sync = 211.47 CU`, `kappa_sync = 2.6217` (parametric 2-bump warped EM: `211.12 CU`, `2.6174`, `sd = 27.07 CU`, LL `-463,313.5`).
- **Author's 31×11 discrete grid**: Reproduces the author's diagnostic behavior (`sd = 30.1-31.2 CU`, `sigma_a = 0.79-0.87`, `dMLL = 19,135-23,202 nats`, `P_sync = 207.2-216.1 CU`, `kappa = 2.569-2.679`). The ~0.95% difference between `213.5 CU` (31×11 grid) and `211.5 CU` (exact continuous $z$, fine $a$-grid) is well within the stated ±3% band (`207.1 to 219.9 CU`).
- **Every Step 1 shortcut reproduced**:
  - Model-free second-difference noise floor: `27.116 CU` (author `27.12 CU`  -  **EXACT**).
  - Cross-sectional mean: peak `94.68 CU`, `kappa = 1.1738`, residual SD `72.473 CU` (author `94.7 CU`, `1.174`, `72.47 CU`  -  **EXACT**).
  - Per-curve GCV smoothing-spline maxima: `kappa = 3.384` (15-knot B-spline GCV) to `3.583` (unconstrained 2nd-diff GCV) (author `3.372`  -  **CONFIRMED**, triggers Dedicated-Peak $\ge 2.95$).
  - Rigid cross-correlation shift alignment: `kappa = 3.32-3.80` across window/smoothing variants (author `3.560`  -  **CONFIRMED**, triggers Dedicated-Peak $\ge 2.95$).
  - Single-template elastic warping EM: `kappa = 3.70-3.78` on 31×11 grids (`sd = 39.0-39.5 CU`), `3.837` on fine grid (`sd = 36.65 CU`) (author `3.718`, `39.51 CU`, losing `22,786 nats`  -  **CONFIRMED**, stacks antithetic peaks onto one synthetic spike).

#### Independent Step 2 (`work/step2_ensemble.py`, `work/step2_exact_repro.py`, `work/step2_check_details.py`, `work/final_checks.py`)
- **Data structure uncovered independently**: After date-based Q1 normalization (`eval_date < '2026-04-01'` divided by 100.0), probit scores $q_j = \Phi^{-1}(p_j)$ are virtually exact Gaussian (`skew(q)` in `[-0.043, +0.035]`, excess `kurt(q)` in `[-0.065, +0.040]`) and well calibrated ($E[q_j]$ matches $-c/\sqrt{1-v_j}$ to 3 decimals across all 9 models), whereas logit scores $\text{logit}(p_j)$ are strongly skewed (`-0.63` to `-0.71`, excess kurtosis `+0.66` to `+1.02`). Models M01-M06 form a highly redundant core cluster (mean latent correlation `0.922`) while M07-M09 are nearly independent specialists (mean correlation `0.037`, core-specialist correlation `0.210`).
- **Exact primary reproduction**: Using `eps = 1e-7` for the 6 exact-zero scores, marginal variances $v_j = \text{Var}(q_j)/(1+\text{Var}(q_j))$, pairwise overlapping-triple sample covariances of $S_j = \sqrt{1-v_j}\,q_j + c$, and `0.0001` PSD eigenvalue floor gives **`V_9 = 0.67176` (`0.6718`), `C_9 = 0.5839`, `BSS_9 = 0.3827`**  -  **EXACT to 4 decimals**.
- **Every Step 2 variant & shortcut reproduced**:
  - Strictly PSD pairwise-correlation reconstruction: `V_9 = 0.66263`, `C_9 = 0.5777`, `BSS_9 = 0.3747` (**EXACT**).
  - 1.0% score winsorizing (`cov_sub`): `C_9 = 0.5688`, `BSS_9 = 0.3633` (**EXACT** lower bound of author's variant range).
  - `y`-anchored probit marginal variance: `C_9 = 0.6066`, `BSS_9 = 0.4126` (**EXACT** upper bound `0.6066 / 0.4127`).
  - Mean pairwise correlations: `0.9216` core (`0.922`) vs `0.0372` specialists (`0.037`) (**EXACT**).
  - 3-model observed empirical Brier (zero free parameters): reconstructed probit `0.06762` (**EXACT**), theoretical optimal `0.06852` (author `0.06838`; `0.06829` with empirical $\hat{\pi}$), linear pooling `0.07295` (**EXACT**), independent Naive Bayes `0.08562` (**EXACT**).
  - Linear probability averaging: true OOS `C_9 = 0.4578` (**EXACT**), `BSS_9 = 0.1998` (author `0.1970`); self-calibrated `0.3058 / 0.0838` (author `0.3056 / 0.0844`).
  - Average log-odds: true OOS `C_9 = 0.4839` (**EXACT**), `BSS_9 = 0.1978` (author `0.1950`); self-calibrated raw top-10% `0.2735` (**EXACT**).
  - Equal-weight probit (`S`): analytic `C_9 = 0.4852` (**EXACT**). Accuracy-weighted probit (`v` on `S`): analytic `C_9 = 0.4527` (**EXACT**).
  - Independent Naive Bayes (cond-indep probit): `V = 0.81557`, `C_9 = 0.6934` (author `0.6935`  -  **EXACT**).

#### Independent Step 3 (`work/step3_batches.py`, `work/step3_diag.py`, `work/check_combine_and_vuong.py`, `work/final_checks.py`)
- **Data structure uncovered independently**: Within-batch transaction feature SDs (`ddof=0`, averaged over batches) match across 2026 (`1.1351`) and 2027 (`1.1338`), whereas within-batch mean pairwise cross-feature covariance (`ddof=1`, averaged over batches) jumps from `0.0981` (2026) to `1.0162` (2027). *(Non-blocking wording note: pooled transaction-level SDs across all rows are `1.422` vs `1.200` because 2026 has larger between-batch mean variance; Step 3.2 refers to the within-batch SDs `1.135` vs `1.134` as "marginal feature SDs".)*
- **Exact primary reproduction**: 25-node Gauss-Hermite hierarchical logit LLP (Binomial-mean historical likelihood, Gaussian random intercept, exact Poisson-Binomial forward integration on the 200 scheduled 2027 batches): **`b0 = -3.7615`, `beta = [1.6962, 1.5278, 1.2017, 1.2657]`, `tau = 1.5350`, `LL = -2079.07` (`-2079.1`), `E[N_breach] = 61.622` (`61.62`), `E[Excess] = 262.70` (`262.7`)**  -  **100% EXACT** (Nelder-Mead polished global optimum `ok=True`).
- **Every Step 3 variant & shortcut reproduced**:
  - Exact Poisson-Binomial historical likelihood: `E[N_breach] = 62.961` (`62.96`), `E[Excess] = 280.21` (`280.2`) (**EXACT**).
  - Binomial-mean forward integration (with primary params): `E[N_breach] = 65.332` (`65.33`), `E[Excess] = 308.52` (`308.5`) (**EXACT** upper band).
  - Batch-Mean Binomial GLMM (4 features): `LL = -2110.02` (`30.95 nats` worse), `121.26` breaches, `912.0` excess (author `30.9 nats`, `121.26`, `912.0`  -  **EXACT**).
  - 14-feature Mean+SD+Covariance Batch GLMM: `LL = -2102.54` (`23.46 nats` worse), `118.66` breaches, `876.7` excess (`ddof=0`: `118.60 / 876.0`) (author `23.4 nats`, `118.65`, `876.5`  -  **EXACT**).
  - Batch-Mean GLM (no RE): `117.83` breaches (**EXACT**).
  - Plain LLP ($\tau = 0$): `LL = -3049.27` (`970.20 nats` worse), `41.297` breaches (`41.30`) (**EXACT**).
  - Joined-row batch-rate logit: `1.50` breaches (**EXACT**).

#### Combine Arithmetic & Internal Consistency
- Primary Annual SLA Loss Exposure: `(1 - 0.583898) * 61.622 * 0.25 = AUD 6.4103M` → `AUD 6.410M (AUD 6.41M)` (**EXACT**).
- Valid-variant exposure range: `(1 - 0.6066) * 60.81 * 0.25 = AUD 5.981M` to `(1 - 0.5688) * 65.33 * 0.25 = AUD 7.043M` (author `AUD 5.980M to AUD 7.042M`  -  **EXACT**).
- Shortcut exposures: Linear (`0.4578`) + Batch-Mean GLMM (`121.26`) = `AUD 16.44M`; Acc-wt (`0.4527`) + 14-feat GLMM (`118.65`) = `AUD 16.23M`; Self-cal linear (`0.3056`) + Batch-Mean (`121.26`) = `AUD 21.05M`; Indep NB (`0.6935`) + primary (`61.62`) = `AUD 4.72M`; Primary `C_9` (`0.5839`) + Plain LLP (`41.30`) = `AUD 4.30M`  -  **ALL EXACT**.

---

## Part B: Determinism Audit

### 1. Committed Answer & Deciding Steps
- **Committed Recommendation**: **Authorize** January 2027 MERIDIAN-9 rollout; **Burst-Elastic Compute** (`kappa_sync = 2.647` in `[2.00, 2.95)`); **Tier-2 Elevated SLA Reserve (AUD 7.5M funded)** (`Annual_SLA_Exposure_M = AUD 6.410M` in `[AUD 5.40M, AUD 7.75M)`).
- **Deciding Steps** (all three are analytically independent across disjoint archives):
  1. **Step 1**: Separating monotone run-to-run cycle-timing warps from antithetic execution-stage amplitude variation to estimate `P_sync` and `kappa_sync` (separating Burst-Elastic `[2.00, 2.95)` from Standard `< 2.00` and Dedicated-Peak `>= 2.95`).
  2. **Step 2**: Reconstructing the full 9×9 latent probit correlation/precision structure across rotating 3-model shadow triples to forecast unified 9-model `C_9` and `BSS_9` (separating Tier-2 from Tier-3 under naive pooling and from Tier-1 under Naive Bayes).
  3. **Step 3**: Modeling transaction-level nonlinear probability averaging with a hierarchical batch random intercept ($\tau$) under 2027 cross-feature covariance shift to forecast `E[N_breach]` and `E[Excess]` (separating Tier-2 from Tier-3 under batch-summary GLMMs and from Tier-1 under Plain LLP $\tau = 0$).

### 2. Comprehensive Fork & Strongest-Rival Table (24 Forks Run in Code)

| # | Step | Alternative / Fork | Source | Computed Figure(s) | Resulting Call | Leaves Band? | Flips Call? | Pin / Refutation |
|---:|---|---|---|---|---|---|---|---|
| 1 | 1 | **Exact analytic-$z$ Warped-FPCA EM** ($n_a=121$, 26-RBF, `lam=0.1`) | Strongest rival (you) | `P_sync=211.47`, `kap=2.6217`, `sd=27.08`, `mll=-463313.6` | Burst-Elastic | No | No | Valid route; inside ±3% band (`207.1-219.9`, `2.568-2.727`). |
| 2 | 1 | **Rank-2 Warped-FPCA EM** (2 amplitude modes, centered, $n_a=121$) | Strongest rival (you) | `P_sync=209.35`, `kap=2.5955`, `sd=26.28`, `mll=-461663.3` | Burst-Elastic | No | No | Valid route; inside band. |
| 3 | 1 | **NPMLE free-prior amplitude $z$** (non-Gaussian 21-pt density) | Strongest rival (you) | `P_sync=210.18`, `kap=2.6057`, `sd=28.26` | Burst-Elastic | No | No | Valid route; relaxes Gaussianity of $z$, still dead center in band. |
| 4 | 1 | **Alternative smooth bases & priors** (22/30-RBF, 16/20-knot B-spline, 22-cosine, 2-bump parametric, corr $(a,z)$) | Box valid route | `P_sync=207.86-212.41`, `kap=2.5770-2.6334`, `sd=27.07-27.39` | Burst-Elastic | No | No | All valid routes reproduce inside band. |
| 5 | 1 | **Alternative warp families & SRSF**: Logit-shift warp (`n_a=121`) / SRSF power-warp Karcher mean | Choice point (you) | Logit: `219.52` (`2.7215`, `sd=31.12`, `-13.5k nats`); SRSF: `214.63` (`2.6610`, `sd=51.42`) | Burst-Elastic | No | No | Both still land inside band; both also lose massively on MLL / residual SD (SAP-2027 §3.4). |
| 6 | 1 | **Per-hub separate Warped-FPCA** (MEL/SYD/BNE/PER fit separately) | Choice point (stratification) | `211.19 / 210.99 / 211.50 / 212.82` (weighted `211.4 CU`, `kap=2.621`) | Burst-Elastic | No | No | Identical across all 4 hubs; inside band. |
| 7 | 1 | **2-component discrete warped mixture** (instead of continuous amplitude factor) | Choice point (model family) | `P_sync=197.91`, `kap=2.4536`, `sd=32.44`, `mll=-478227.5` | Burst-Elastic | Yes (`P_sync`) | No | **Refuted by SAP-2027 §3.4**: loses **14,914 nats** MLL vs continuous Warped-FPCA (`-463,314`) and leaves `sd=32.44` vs `27.12 CU` noise floor. |
| 8 | 1 | **Cross-sectional mean** / **GCV spline** / **Rigid shift** / **Single-template elastic EM** | Box wrong / notes | `kap=1.174` (`sd=72.47`); `3.38-3.58`; `3.32-3.80`; `3.70-3.84` (`sd=36.7-39.5`, `-22.8k to -25.3k nats`) | Standard (`<2.00`) or Dedicated-Peak (`>=2.95`) | Yes | **Yes** | **Pinned by SAP-2027 §3.1 & §3.4**: cross-sectional mean smears timing offsets (`sd 72.47 vs 27.12`); single-template / GCV / shift stack antithetic bursts (losing `22.8k-25.3k nats`, `sd 39.5 vs 27.12`). |
| 9 | 1 | **Data anomalies**: Zero-clipped `active_cu` / Including 38 SUPERSEDED runs | Choice point (data prep) | Clipped: `210.40`, `P_bar=80.88`, `kap=2.6014`; +Superseded: `211.31`, `kap=2.6476` | Burst-Elastic | No | No | **Explicitly pinned by SAP-2027 §3.1** ("preserving signed active_cu values without zero-clipping") and **§2.1** ("ABORTED partial runs and SUPERSEDED revisions are excluded"). |
| 10 | 2 | **Full Gaussian EM MLE** on incomplete 33,600×9 probit matrix (strictly PSD, no floor) | Strongest rival (you) | `V_9=0.65942`, `C_9=0.5755`, `BSS_9=0.3718`, 3-model Brier `0.06761` | Tier-2 Auth (`AUD 6.54M`) | No | No | Valid route; cleanest MLE alternative, sits cleanly inside band (`0.5664-0.6066`, `0.3633-0.4127`). |
| 11 | 2 | **Class-conditional Gaussian EM (QDA)** on probit scores $Q \mid Y$ | Strongest rival (you) | `C_9=0.5843`, `BSS_9=0.3771`, 3-model Brier `0.06762` | Tier-2 Auth (`AUD 6.40M`) | No | No | Valid route; reproduces empirical 3-model Brier and sits right at primary value inside band. |
| 12 | 2 | **Class-conditional Gaussian EM (QDA)** on **logit** scores $L \mid Y$ | Choice point (link/scale) | `C_9=0.6217`, `BSS_9=0.4275`, 3-model Brier `0.07096` | Tier-2 Auth (`AUD 5.83M`) | Yes (`C_9, BSS_9`) | No | **Refuted by SAP-2027 §3.4**: 3-model empirical Brier worsens to `0.07096` vs `0.06761`, and logit marginals have strong skew `-0.68` / excess kurtosis `+0.95` vs probit `~0.00 / 0.00`. |
| 13 | 2 | **PSD corr / Higham / Spearman / Kendall / PIT copula / Shrinkage 0.5-1.5% / Winsor 0.5-1.0% / y-anchored** | Box valid route | `C_9=0.5688-0.6066`, `BSS_9=0.3633-0.4126` | Tier-2 Auth (`AUD 6.06-6.64M`) | No | No | Every valid route in the Alternatives box reproduces inside stated bands. |
| 14 | 2 | **Empirical base rate** $\hat{\pi}=0.099554$ vs policy target $\pi=0.10$ | Choice point (constant) | `C_9=0.5835` (cov) / `0.5772` (corr), `BSS_9=0.3823` / `0.3743` | Tier-2 Auth (`AUD 6.42M`) | No | No | **Pinned by SAP-2027 §3.2** ("evaluated against the unconditional 10% target base rate (reference Brier score 0.09)"); both also sit inside band. |
| 15 | 2 | **Value-based normalization** (`score > 1` only, missing 2,002 pre-April rows $\le 1$) | Choice point (data anomaly) | `V_9=0.77976`, `C_9=0.6636`, `BSS_9=0.4905` | Tier-1 Auth (`AUD 5.18M`) | Yes | **Yes** | **Pinned by SAP-2027 §2.2 & `meridian9_changelog_2026.txt` v9.2.0**: scale cutover effective `2026-04-01 00:00 UTC`; pre-cutover rows are in 0-100 percentage points even when $\le 1\%$. |
| 16 | 2 | **Linear pooling / Log-odds avg / Equal & Acc-wt probit / Indep Naive Bayes** | Box wrong / notes | `C_9=0.4527-0.4852` (self-cal `0.2735-0.3056`); NB `0.6934` | Tier-3 Hold (with GLMM) or Tier-1 (`AUD 4.72M`) | Yes | **Yes** | **Pinned by SAP-2027 §3.2 & §3.4**: §3.2 requires *optimal* unified 9-model probability; 3-model empirical Brier degrades to `0.07295` (linear) and `0.08562` (NB) vs `0.06762` (probit). |
| 17 | 3 | **Exact Poisson-Binomial historical likelihood** (25-node GH, logit) | Strongest rival (you) & Box valid | `E[N_breach]=62.961`, `E[Excess]=280.21`, `tau=1.5241` | Tier-2 Auth (`AUD 6.55M`) | No | No | Exact transaction-sum likelihood; reproduces author's `62.96 / 280.2`, cleanly inside band (`59.77-65.33`, `254.8-308.5`). |
| 18 | 3 | **Alternative links, quadrature & approximations**: Probit, Cloglog, GH 15/35/51, Laplace, PB-normal, Student-$t$ (df 5/12/20), L2 reg, Binom-mean fwd | Box valid & Choice points | `E[N_breach]=60.57-65.33`, `E[Excess]=261.1-308.5` | Tier-2 Auth (`AUD 6.30-6.80M`) | No | No | Every single hierarchical LLP variant lands squarely inside stated bands and keeps Tier-2 Authorization. |
| 19 | 3 | **Covariate expansion**: +Hub fixed effects (`hub_code`) / +Quadratic & Interaction terms (14 txn features) | Choice point (specification) | Hubs: `60.39 / 256.3` (LRT $p=0.12$); Poly: `61.89 / 261.3` (LRT $p=0.92$) | Tier-2 Auth (`AUD 6.28-6.44M`) | No | No | Neither improves fit significantly, and both still land squarely inside the stated bands. |
| 20 | 3 | **Beta-Binomial LLP** (homogeneous-trial marginal overdispersion on $\bar{p}_b$) | Strongest rival (you) | `M=11.41`, `LL=-2091.01`, `E[N_breach]=75.35`, `E[Excess]=458.8` | Tier-3 Hold (`AUD 7.84M`) | Yes | **Yes** | **Refuted by SAP-2027 §3.4 & statistical practice**: loses **11.94 nats** in-sample on identical 6 params (AIC/BIC penalty `23.88`, Vuong $z=2.229, p=0.0258$; Q3 high-risk quartile `-7.61 nats`) and **12.48 nats** OOS in 5-fold CV (`-2089.18` vs `-2101.67`); misspecifies heterogeneous transactions as homogeneous exchangeable trials. |
| 21 | 3 | **Batch-Mean GLMM / 14-feat GLMM / Batch-Mean GLM / Plain LLP ($\tau=0$) / Joined-row logit** | Box wrong / notes | `121.26` (`-30.9 nats`); `118.66` (`-23.5 nats`); `117.83`; `41.30` (`-970.2 nats`); `1.50` | Tier-3 Hold (`AUD 12.3-12.6M`) or Tier-1 (`AUD 4.30M`) | Yes | **Yes** | **Refuted by SAP-2027 §3.4**: all suffer decisive historical marginal LL losses (`23.4-970.2 nats`) vs H-LLP (`-2079.1`) and violate transaction-level aggregation / batch dispersion structure. |
| 22 | 3 | **Superseded v1 audit rows** (retaining `audit_version=1` instead of `FINALIZED`) | Choice point (data anomaly) | `E[N_breach]=61.55`, `E[Excess]=264.7` | Tier-2 Auth (`AUD 6.40M`) | No | No | **Explicitly pinned by SAP-2027 §2.3** ("retaining strictly the latest audit_version (audit_status = FINALIZED) per batch"). |
| 23 | Comb | **Using `Provisional_Aug2026` worksheet** (cutoffs 1.8/2.5, 4.2/6.1, penalty AUD 0.22M) | Choice point (source authority) | `kappa=2.647 >= 2.5` (Dedicated-Peak); Exposure `AUD 5.641M` (Tier-2) | Dedicated-Peak + Tier-2 | No | **Yes** | **Explicitly pinned by SAP-2027 §1.3 & `governance_correspondence_nov2026.txt`**: `Ratified_Nov2026` is exclusively binding; `Provisional_Aug2026` is superseded. |
| 24 | Comb | **Rounding before Combine / Threshold comparison** (`(1-0.5839)*61.62*0.25` vs unrounded) | Choice point (rounding) | Rounded `AUD 6.4100M` vs unrounded `AUD 6.4103M` | Tier-2 Auth | No | No | **Explicitly pinned by SAP-2027 §4.1 & §4.2** ("evaluated unrounded ... with inclusive lower bounds"); zero effect even if rounded. |

### 3. Convention Check (Part B.5)
Every deciding rule and constant is **stated** in a governing shipped document or **forced** by archive diagnostics:
- **Valuation date (`2026-12-31`), currency (`AUD`), 4 hubs (`MEL-01`, `SYD-02`, `BNE-03`, `PER-04`)**: **stated** (`SAP-2027` §1.1).
- **Exclusion of `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, `support_ticket_queue_2026.csv`**: **stated** (`SAP-2027` §1.2).
- **Binding track schedule (`Ratified_Nov2026`, excluding `Provisional_Aug2026`), penalty `AUD 0.25M`, inclusive lower bounds, unrounded evaluation**: **stated** (`SAP-2027` §1.3, §4.1-§4.3; `governance_correspondence_nov2026.txt`; `deployment_tracks_2027.xlsx`).
- **Step 1 eligibility (`COMPLETED` at max `run_revision`) and signed `active_cu = total_cu - standby_cu` without zero-clipping**: **stated** (`SAP-2027` §2.1, §3.1).
- **Step 2 April 1 scale cutover (`eval_date < '2026-04-01'` ÷ 100), target base rate `0.10` (reference Brier `0.09`), top-10% capture definition**: **stated** (`SAP-2027` §2.2, §3.2; `meridian9_changelog_2026.txt` v9.2.0; `model_calibration_registry_2026.json`).
- **Step 3 `FINALIZED` latest `audit_version`, breach threshold `>= 45` of `60`, excess `max(0, K_b - 44)`**: **stated** (`SAP-2027` §2.3, §3.3).
- **Empirical consistency selection rule across Steps 1-3**: **stated** (`SAP-2027` §3.4) and **forced** by massive log-likelihood, residual-SD noise floor, and 3-model Brier checks.
- No contradicted or unsourced rules exist across any pair of documents.

### 4. Prompt-Instruction Replay & Literal Population Check (Part B.6 & Rule 4)
1. *"Should Yarra Predictive Systems authorize the 2027 MERIDIAN-9 settlement screening rollout under SAP-2027, or hold it in containment, and which compute posture and SLA reserve tier apply?"* → Literal solver applies SAP-2027 §4.1-§4.3 against `Ratified_Nov2026`. Author follows literally (`Authorize`, `Burst-Elastic Compute`, `Tier-2 Elevated SLA Reserve`). **MATCH.**
2. *"Base the determination on the settled 2026 operating archives ahead of the January launch."* → Literal solver uses strictly the three settled 2026 MERIDIAN-9 archives in SAP-2027 §2 (`1,600` completed runs, `33,600` shadow triples, `600` finalized historical batches) plus the `200` scheduled 2027 stress batches, excluding legacy/vendor/ticket files per §1.2. Author follows literally. **MATCH.**
3. *"Put the rollout configuration and primary 2027 statistical forecasts in a JSON file for production deployment, with an Excel workbook backing every figure for the external risk assurance review."* → Matches SAP-2027 §4.4 verbatim; Supplementary Questions supply both deliverable specifications and all six primary forecasts. **MATCH.**

### 5. Margin Analysis (Part B.7)
- **Compute Posture (`kappa_sync` vs `[2.00, 2.95)`)**:
  - Primary `2.647` (exact-z core `2.622`); defensible power-warp range `2.577 to 2.690` (spread `0.113`; including lower-MLL logit-shift warp `2.722`, spread `0.145`).
  - Gap to `2.00`: `>= 0.577` (`> 5×` power-warp spread). Gap to `2.95`: `0.260` (`2.3×` power-warp spread; `0.228` against logit-shift). **Zero crossings; clean margin.**
- **Annual SLA Loss Exposure (`AUD M` vs `[5.40, 7.75)`)**:
  - Primary `AUD 6.410M`; author's conservative cross-step variant range `AUD 5.980M to AUD 7.042M` (spread `AUD 1.062M`; core non-extreme variants `AUD 6.29M to AUD 6.69M`, spread `AUD 0.40M`).
  - Gap to `AUD 5.40M`: `AUD 0.580M` (core `0.89M`). Gap to `AUD 7.75M`: `AUD 0.708M` (core `1.06M`). **Zero crossings** across every defensible model combination. *(Note under Improve: using the widest conservative cross-step spread `1.062M`, the gaps `0.580M` and `0.708M` are less than `2×` spread, though well over AUD 0.58M clear on both sides and `> 2×` on core models.)*

### 6. Reproducibility & Seeds (Part B.9)
- **Step 1**: Deterministic EM (no random step). Verified also that multi-start random initializations selecting the global MLL maximum (`-463,314`) avoid suboptimal local basins (`-478,000`, `14.7k nats` worse) and recover `P_sync = 208-212 CU` inside band.
- **Step 2**: Closed-form bivariate normal analytic formulas (zero randomness). Stochastic simulation sensitivity explicitly states **seed `18806`** (400,000 draws); verified at three seeds (`work/step2_check_details.py`):
  - Seed `18806`: `C_9 = 0.5830`, `BSS_9 = 0.3822` (Tier-2 Auth, IN BAND)
  - Seed `42`: `C_9 = 0.5842`, `BSS_9 = 0.3831` (Tier-2 Auth, IN BAND)
  - Seed `99999`: `C_9 = 0.5825`, `BSS_9 = 0.3788` (Tier-2 Auth, IN BAND)
- **Step 3**: Deterministic 25-node Gauss-Hermite quadrature + exact DP Poisson-Binomial convolution (zero randomness).

### 7. Data Anomalies, Giveaways, Template Check & Gates A-E
- **Data Anomalies (Part B.10)**: Every anomaly has an explicit shipped policy  -  52 ABORTED & 38 SUPERSEDED runs (SAP-2027 §2.1), 2,081 negative `active_cu` readings (SAP-2027 §3.1), 8,306 pre-April percentage-scale scores including 2,002 rows with values $\le 1.0$ (`meridian9_changelog_2026.txt` v9.2.0 & SAP-2027 §2.2), 6 exact-zero shadow scores (negligible sensitivity across `eps` `1e-5`-`1e-8`), 45 `SUPERSEDED_PRELIM` v1 audit rows (SAP-2027 §2.3), and archived `Provisional_Aug2026` tab (`governance_correspondence_nov2026.txt` & SAP-2027 §1.3).
- **Giveaways (Part B.11)**: **NONE**. Zero input files state the recommendation, decisive figures, or analytical methods.
- **Zero Template Closeout (Rule 8)**: **PASS**. Zero generator boilerplate (`F1`/`F2`/`F3`, closed-archive checklist, drop-one lattice, Cartesian method grid, `0/N flips`) appears anywhere in the answer blocks.
- **Gates A-E Summary**:
  - **Gate A (Correctness & grain)**: **PASS**  -  all figures, grains, and shortcuts verified in code; no grain errors or misattributions.
  - **Gate B (Every decisive fact & vocabulary grounded)**: **PASS**  -  22/22 distinctive recommendation terms verified verbatim in `SAP-2027_statistical_assurance_policy.pdf` and `deployment_tracks_2027.xlsx` (including parsed tables); zero external dependencies.
  - **Gate C (Uniquely forced & margin-robust)**: **PASS**  -  all 24 tested forks/rivals either land inside band on the same call or are refuted by quoted policy/empirical checks.
  - **Gate D (Analytical hardness, not semantics)**: **PASS**  -  no semantic ambiguity or planted competing objective.
  - **Gate E (Prompt unambiguous on WHAT, open on HOW)**: **PASS**  -  all deliverables, units, basis, and cutoffs pinned without prescribing estimation algorithms.

---

## Non-Blocking Improve Notes (Optional Polish Only)

None of the items below affect correctness, determinism, bands, or the `APPROVE` disposition:
1. **Step 3.2 phrasing precision**: Step 3.2 states *"marginal feature SDs match closely across history (1.135) and 2027 (1.134), whereas mean pairwise cross-feature covariance jumps from 0.098 to 1.016."* Adding the word **"within-batch"** (`within-batch marginal feature SDs` / `within-batch mean pairwise cross-feature covariance`) removes any momentary confusion with pooled all-row feature SDs (`1.422` in 2026 vs `1.200` in 2027, which include larger 2026 between-batch mean variance).
2. **Step 1.3 exact grid specification**: Step 1.3 summarizes the 31×11 power-warp and amplitude quadrature grid and 26-knot penalized RBF basis without listing the exact RBF bandwidth, penalty weight, and grid endpoints; exact continuous-$z$ fine-grid EM converges to `211.5 CU` (`kappa 2.622`, `sd 27.08 CU`), within 0.95% of `213.5 CU` and centered in the ±3% band.
3. **Part B.7 conservative exposure spread note**: Under the author's widest cross-step variant range (`AUD 5.980M-7.042M`, spread `1.062M`), gaps to `AUD 5.40M` (`0.580M`) and `AUD 7.75M` (`0.708M`) are `< 2×` spread, though every defensible combination clears both thresholds by more than half a million AUD (and core-model spread `0.40M` clears both thresholds by `> 2×`).
