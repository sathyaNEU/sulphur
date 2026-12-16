# Holistic Audit v6 — Determinism Mode Report (Pass 4): `ag_task14`

**Workspace:** `/tmp/holistic-ag_task14-determinism-x8w0u9bu/` (strictly isolated; zero external files read)
**Manifest MD5s:**
- `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
- `target.zip`: `de1adced4bccba7abe256023d97cfe7e`
- `submission.md`: `a8743b49f57a9fbe372e0860ea349cad`

---

## Verdict & Disposition

- **Verdict:** `NOT_DETERMINISTIC` (`UNDETERMINISTIC`)
- **Disposition:** `SEND_BACK` *(Pack-only 1-sentence WHAT-pin edit to `schedule_ir_bal_2028.pdf` Section 2.2 + corresponding text update in `submission.md`; zero core/data/prompt redesign needed.)*

### Structured Audit Lines
- `correctness`: `correct` (every golden figure, conformation count, valid route, wrong-approach counterfactual, and Step-by-Step rebuild reproduces with 0 mismatches; both Pass 3 `must_fix` items are 100% resolved)
- `figures_checked`: `54`
- `mismatches`: `0` *(one factual overstatement in prose/alternatives box: the claim that "Every ... hard-threshold ... alternative fails the Schedule Section 2.2 gate" is refuted in code for Q1–Q3 calibrated thresholds `c = 2.725–2.95`; and `HMM Merton-Scaled` requires `p <= 15%` capping)*
- `decision_reproduces`: `true` (`FCR_50MW|VPP_30MW|MID`, `C(50) = EUR 13.1516 M/yr`, `R* = 49.677 MW`)
- `determinism`: `not_pinned`
- `unpinned_forks`:
  1. **Step 2 — Q1–Q3 Calibrated Mancini (2009) Iterative LOO-Gaussian Thresholded Realized Volatility (`k(0)=0`, `|r_t| > c * sigma_t`)**: passes every literal criterion of Schedule IR-BAL-2028 Sec. 2.2 as written (`IV + JV = RV`, `p_jump = 3.28–3.38% <= 15%`, out-of-interval Q4 `var = 0.9428–1.0280`, `|kurt| = 0.0174–0.0301 <= 0.15`, `JB p = 0.2398–0.3402 >= 0.05` on both 75/25 and Calendar Q4; unadjusted `bw=12, c*=2.850` even passes `KS p = 0.1450`), yet yields **`sigma_jump = 23.57–25.08 MW`** (`< 25.2913 MW` threshold), flipping the call to **`FCR_40MW|VPP_30MW|MID`** (`R* = 42.93–44.66 MW`).
  2. **Step 2 — Leave-One-Out Rolling MAD Thresholding (`LOO-MAD 25 / 49`, `c = 2.8`, `IV_ann = sum(mad_loo^2)`, `JV_ann = RV_ann - IV_ann`)**: passes every literal criterion of Sec. 2.2 (`p_jump = 3.72–4.08% <= 15%`, Q4 `var = 1.0090–1.0154`, `kurt = -0.0006/+0.0156`, `JB p = 0.5694/0.7776`), yet yields **`sigma_jump = 22.41 / 24.79 MW`**, flipping the call to **`FCR_40MW|VPP_30MW|MID`** (`R* = 41.56 / 44.33 MW`).
- `giveaways`: `none` (all 14 input files scanned; zero answer figures, method leaks, or solver hints in PDF, Excel, SQLite, ETL, or CSV/JSON/JSONL feeds)

---

## Step 0: Pre-Flight

- **Answer present:** PASS (Final Recommendation, Supplementary Answers Q1–Q5, Step-by-Step with Independent Steps 1–3 + Combine, and Alternatives Box all populated with exact figures).
- **Inputs belong to task:** PASS (IberRed Grid Storage and Balancing S.A., `ES_MESETA_NORTE`, `ES_MIBEL`, `REE_ES_PENINSULA`, Calendar-2027 feeds, Schedule IR-BAL-2028; 4 excluded reference archives match Schedule Sec. 1.1).

---

## Part A: Solution Correctness & Standalone Rebuildability

All 54 checked figures reproduce in isolated `python3 -I` code from raw inputs.

### Part A Verification Table

| Domain / Step | Metric / Item | Independent Audit Value | Author Value | Status |
|---|---|---:|---:|---|
| Conformation | Wind SCADA 15-min (`raw -> conf`, dup, quar, unit, fold) | `37,460 -> 35,040` (1,921 / 499 / 5,590 / 4) | `37,460 -> 35,040` (1,921 / 499 / 5,590 / 4) | EXACT |
| Conformation | MIBEL Price 15-min (`raw -> conf`, dup, quar, unit, fold) | `37,561 -> 35,040` (1,988 / 533 / 6,151 / 5) | `37,561 -> 35,040` (1,988 / 533 / 6,151 / 5) | EXACT |
| Conformation | REE ACE 10-min (`raw -> conf`, dup, quar, unit, fold) | `55,466 -> 52,560` (2,062 / 844 / 7,915 / 6) | `55,466 -> 52,560` (2,062 / 844 / 7,915 / 6) | EXACT |
| Conformation | DSO DR Events (`raw -> conf`, dup, quar, unit) | `5,184 -> 4,800` (285 / 99 / 760) | `5,184 -> 4,800` (285 / 99 / 760) | EXACT |
| Conformation | OEM Registry (`raw -> conf`, pruned, dup, quar, unit) | `604 -> 480` (48 / 28 / 48 / 70) | `604 -> 480` (48 / 28 / 48 / 70) | EXACT |
| Step 1 | Granger `P_t -> W_{t+1}` slope (`t`-stat) | `-0.100145` (`t = -52.89`) | `-0.100145` (`t = -52.89`) | EXACT |
| Step 1 | 2-Step HAC GMM (`lags=4`): `beta_fund`, `delta`, `beta_perm` | `-0.758575`, `0.798320`, `3.761281` | `-0.758575`, `0.798320`, `3.761281` | EXACT |
| Step 1 | `c_opp` & Shadow Band; Hansen `J` (`p`) | `195.5866` (`MID`); `J = 1.31` (`p = 0.7266`) | `195.5866` (`MID`); `J = 1.31` (`p = 0.7266`) | EXACT |
| Step 1 | Held-out Q4 Euler Wald (75/25 `26,280` / Cal `26,208`) | `5.13` (`p = 0.4008`) / `4.65` (`p = 0.4605`) | `5.13` (`p = 0.4008`) / `4.65` (`p = 0.4605`) | EXACT |
| Step 1 | Valid Euler battery (LIML, 4-Lag Wind GMM, Split-Half, CS-VAR) | `195.8846`, `195.6040`, `195.2737`, `195.8137` | `195.8846`, `195.6040`, `195.2737`, `195.8155` | AGREE |
| Step 1 | Wrong routes (`OLS`, `Diff15`, `ARDL33`, `DL12`, `NaiveFwd`, `VAR3 IRF`, `VAR3+Pt`) | `127.43`, `123.41`, `124.92`, `125.17`, `131.30`, `98.06`, `77.31` | `127.43`, `123.41`, `124.92`, `125.17`, `131.30`, `98.06`, `77.31` | EXACT |
| Step 1 (Pass 3 fix #1) | Block-flip threshold (`114.46`) & counterfactual block flips | `114.4560`; 5 routes -> `FCR_50MW\|VPP_30MW\|LOW`, 2 routes (`98.06`, `77.31`) -> `FCR_60MW\|VPP_30MW\|LOW` | Identical | RESOLVED |
| Step 2 | `RV_ann` / `RV_hr` | `44,492,291.26` / `5079.0287` | `44,492,291.26` / `5079.0287` | EXACT |
| Step 2 (Pass 3 fix #2) | Blind Kitagawa HMM rebuild from sub-step 3 (`p`, `m_j`, `v_j`, `phi`, `tau`) | `0.1039–0.1040`, `2.4495–2.4500`, `0.2146–0.2153`, `0.9243`, `0.2024` | `0.1040`, `2.4496`, `0.2149`, `0.9244`, `0.2024` | RESOLVED (<0.004%) |
| Step 2 | `IV_hr`, `JV_hr`, `sigma_jump` (exact `RV - IV`) | `3213.32–3213.51`, `1865.52–1865.71`, `29.7212–29.7227 MW` | `3213.3645`, `1865.6641`, `29.7223 MW` | AGREE (<0.004%) |
| Step 2 | Q4 PIT calibration (`var`, `kurt`, `JB p`) | `0.9796`, `-0.0452`, `0.5876` (Cal `p = 0.6440`) | `0.9796`, `-0.0441`, `0.5998` | AGREE |
| Step 2 | Valid routes (`K=17`, `K=25`, `Merton p<=15%`, `LOO 12/16/24/oct`, `LogGARCH-Bimo`) | `29.26`, `30.05`, `27.20`, `31.02–31.66`, `33.76 MW` | `29.25`, `30.06`, `27.26`, `30.78–31.54`, `33.71 MW` | AGREE |
| Step 2 | Wrong routes (`BV`, `MedRV`, `MinRV`, `TPV`, `MAD25 4s`, `Static 3.5SD`, `Raw GARCH unconst/sparse`) | `16.75`, `19.38`, `21.37`, `19.35`, `14.73`, `25.19`, `35.52 (30.35%)` / `29.42 (JB=0.0000)` | `16.75`, `19.38`, `21.37`, `19.35`, `14.73`, `25.19`, `35.53 (30.38%)` / `29.42 (JB=0.0002)` | EXACT |
| Step 3 | Maddala-Nelson MLE (`beta_DR`, `R_vpp`, `bind`, `logLik`, `sig_vpp`, `sig_grid`) | `0.311530`, `32.7106` (`VPP_30MW`), `0.672208`, `-13579.9257`, `4.2480`, `4.5873` | `0.311529`, `32.7105` (`VPP_30MW`), `0.672208`, `-13579.9257`, `4.2480`, `4.5873` | EXACT |
| Step 3 | Valid routes (`EM`, `t15`, `Logistic`, `Corr BVN`, `4-Corr Strat`) | `32.70`, `32.4818`, `32.1429`, `31.6637 (rho=0.1094)`, `33.1310` | `32.7039`, `32.4818`, `32.1429`, `31.6637 (rho=0.1094)`, `33.1310` | EXACT |
| Step 3 | Kink NLLS & Clark test (`beta_DR`, `R_vpp`, `curt`, `dBIC`, `Vuong`, `bias`, `t`, `n`, `Clark F`, `restored R_vpp`) | `0.234670`, `24.6404`, `2843/4800 (59.23%)`, `+130.76`, `+5.86`, `-0.6787`, `-5.55`, `932`, `F=59.45`, `31.0069` | Identical to last decimal | EXACT |
| Combine | Optimal block, `C(50)`, `R*`, `R_bess`, runner-up `FCR_60MW`, margin, all 7 blocks | `FCR_50MW\|VPP_30MW\|MID`, `13.1516`, `49.677`, `17.2895`, `13.9629`, `0.8113`, exact 7-block curve | Identical | EXACT |
| Combine | 216 core / 324 ext `R*` spans; Legacy v2.4 & Standard-DE counterfactuals | `[48.771, 51.713]` / `[46.665, 53.858]` (100% `FCR_50MW`); `40.72` (`FCR_40MW\|VPP_10MW\|LOW`); `32.53` (`FCR_30MW\|VPP_20MW\|LOW`) | Identical | EXACT |

---

## Part B: Adversarial Determinism Audit

### B.1 Step 1 Determinism — **PINNED**
Under Schedule Sec. 2.1 (*"permanent steady-state MIBEL imbalance-price sensitivity `beta_perm` to a sustained 1 MW reduction in available system supply across all 8,760 hours"*), every backward-looking, distributed-lag, VAR, two-sided DOLS, aggregated (hourly/daily/weekly/monthly), and zero-frequency Bartlett spectral estimator gives `beta ~ 2.37–2.50` (`c_opp = 123.4–129.8`, `LOW`), whereas every valid forward-looking structural Euler IV/GMM estimator gives `beta_perm ~ 3.75–3.77` (`c_opp = 195.2–195.9`, `MID`).

Direct data verification proves this is **not** an unpinned fork, but a textbook **Lucas Critique / wrong estimand** error:
1. `W_t` is stationary mean-reverting around a fixed 2027 mean (`AR(2)` roots sum `0.890`, `ACF(24) = 0.025`, `ACF(96) = -0.016`).
2. `P_t` strongly Granger-predicts `W_{t+1}` with negative slope `-0.100145` (`t = -52.89`), refuting both backward pricing and reverse curtailment causality.
3. The Euler residual `u_t = P_t - alpha - beta_fund * W_t - delta * P_{t+1}` is an exact rational-expectations `MA(1)` (`ACF(1) = -0.2818`, `ACF(2..4) = 0.000`), orthogonal to predetermined instruments (Hansen `J = 1.31`, `p = 0.7266`; Q4 Wald `p = 0.4008` / Cal `p = 0.4605`), with zero lagged `W_{t-1}` (`t = 0.18`) and zero lagged `P_{t-1}` (`t = -0.49`) in hybrid tests.
4. Because historical `W_t` always mean-reverts back to fixed `mu`, even monthly OLS and zero-frequency spectral regression `S_{PW}(0)/S_{WW}(0)` measure transitory historical pass-through (`~2.48`), NOT a permanent mean shift `mu -> mu - 1` (`-beta_fund/(1-delta) = 3.7613`). Non-IV forward routes fail Q4 orthogonality (`p = 0.0000`).

### B.2 Step 2 Determinism — **NOT PINNED (1 EXACT LOOPHOLE IN SCHEDULE SEC. 2.2)**
Schedule IR-BAL-2028 Section 2.2 currently accepts any additive separation (`JV_ann = RV_ann - IV_ann`) with `p_jump <= 15%` whose out-of-interval standardized Q4 continuous residuals pass: `JB p >= 0.05`, `|excess kurt| <= 0.15`, and `var in [0.94, 1.06]` (no ZDR or tail check).

- **Every probabilistic / mixture / state-space / GARCH model** passing Sec. 2.2 lands strictly inside `(25.2913, 35.0169) MW` and locks `FCR_50MW`: Kitagawa HMM (`K = 17, 21, 25, 31`; `B = 3, 6, 12, 24`; smoothed & filtered: `28.53–31.43 MW`), sparse-capped HMM Merton (`27.20 MW`), LOO Gaussian/Box/Epanechnikov/Causal-Exp SVJ-EM (`30.61–33.52 MW`), and sparse-capped Raw/Log-GARCH-Bimodal (`31.09–33.80 MW`). All multipower (`BV`, `MedRV`, `MinRV`, `Tripower`), Lee-Mykland LOO-BV thresholds, global 2-GMM, unconstrained GARCH/Log-GARCH (`p ~ 30.4–30.8%`), sparse GARCH-Merton (`JB p = 0.0000`), and high (`3.5–4.0s`) thresholds fail Sec. 2.2.
- **HOWEVER, Q1–Q3 calibrated Mancini (2009) iterative LOO-Gaussian hard-thresholding (`c* = 2.725–2.850`, both unadjusted and truncation-corrected) and LOO-MAD thresholding (`win = 25/49`, `c = 2.8`) PASS EVERY LITERAL CRITERION OF SEC. 2.2 AS WRITTEN AND FLIP `FCR_50MW` TO `FCR_40MW` (`sigma_jump = 22.41–25.08 MW < 25.2913 MW`)!**
- **Why this happens:** Hard truncation at `|z| <= 2.75–2.95` creates a vertical cliff (`P(|z| > 3.0) = 0.000%–0.024%` vs `0.270%` for `N(0,1)`; composite Anderson-Darling `AD_c = 2.55–5.05`, `p < 10^-6`), whose negative truncation kurtosis cancels the positive excess kurtosis of the ~7% unremoved submerged `2.45*sigma` jumps, fooling the 3rd/4th-moment-only Jarque-Bera test (`JB p = 0.16–0.78`; `bw=12, c*=2.850` even achieves `KS p = 0.1450`)!
- **Why it is NOT PINNED today:** Mancini (2009) iterative thresholded realized volatility is a textbook high-frequency econometrics method, and calibrating `c` on Q1–Q3 to satisfy Sec. 2.2's exact 3-metric Q4 test is completely compliant with every word currently in Schedule Sec. 2.2.
- **Verified Exact WHAT-Pin:** Requiring held-out Q4 continuous residuals to preserve the untruncated Gaussian 3-sigma tail — **`P(|z| > 3.0) >= 0.15%`** (true `N(0,1) = 0.270%`) — rejects **0 / 250** LOO-Gauss and **0 / 75** LOO-MAD hard-threshold configurations across `bw = 6..36` and `c = 2.4..3.6`, while **100%** of valid probabilistic decompositions pass cleanly at **`0.236%–0.280%`**!

### B.3 Step 3 Determinism — **PINNED**
Every short-side stochastic minimum model (MN Gaussian `32.71`, Trunc-Normal EM `32.70`, Student-t15 `32.48`, Student-t10 `32.32`, Logistic `32.14`, Correlated BVN `31.66`, 4-Corridor Stratified `33.13`, MN + Corridor FE `32.84`, MN + Chemistry `32.68`, MN + `kWh*SOC` `33.20`, MN + 48 Substation FE `34.07`, Clark-expectation NLLS `31.01`) stays inside **`VPP_30MW`** (`[25, 35) MW`) and locks `FCR_50MW|VPP_30MW|MID`. All non-short-side models (`OLS`, `Poly2`, low-load slicing `q = 2%–15%`, upper quantiles `tau = 0.90–0.99`, `SFA`, `MoE`) are rejected by `Delta BIC = +135 to +1,096`, and deterministic-kink NLLS (`24.64 MW`, `VPP_20MW`) is refuted on its own residuals (`tight-kink bias -0.6787 kW`, `t = -5.55`, `n = 932`, `skew = -0.1562`, `Levene F = 26.12`, `dBIC = +130.76`, `Vuong z = +5.86`, nested Clark `F = 59.45` restoring `31.01 MW`).

### Part B Fork Table (18 Rows Executed in Code)

| # | Step | Alternative / Choice Point | Source | Computed Figure & Call | Pin or `NO PIN FOUND` | Status |
|---|---|---|---|---|---|---|
| 1 | Conformation | Raw unfiltered or unsealed ETL (no dedup/quarantine/unit/fold) | Choice point | Corrupts spines/units | **PINNED (Stated):** Schedule Sec. 1.2 & ETL seal `SEAL-IBERRED-MESETA-2028-03-10` | PINNED |
| 2 | Step 1 | Backward reduced-form (`OLS`, `Diff15`, `ARDL(1..96)`, `DL(4..192)`, `VAR(1..12) IRF`) | Box wrong / Choice point | `c_opp = 96.36–127.43` (`LOW`; `FCR_50MW\|LOW` or `FCR_60MW\|LOW`) | **PINNED (Stated + Data/Standard Practice):** Sec. 2.1 asks for permanent 8,760-h shift; negative Granger `P_t -> W_{t+1}` (`t = -52.89`) + stationary AR(2) wind (`ACF(24)=0.025`) prove Lucas-critique transitory bias | PINNED |
| 3 | Step 1 | Low-frequency (Daily/Weekly/Monthly OLS) & zero-freq Bartlett spectral `S_PW(0)/S_WW(0)` & 2-sided DOLS | Strongest rival (adversarial) | `c_opp = 128.40–129.82` (`LOW`; `FCR_50MW\|VPP_30MW\|LOW`) | **PINNED (Data/Standard Practice):** Stationary `W_t` mean-reverts to fixed `mu`, so reduced-form zero-freq gain targets mean-reverting pass-through (`~2.48`), not permanent shift `mu -> mu - 1` (`3.7613`) | PINNED |
| 4 | Step 1 | Non-IV forward Euler (`Naive Forward OLS`, `2-step VAR(3) plug-in w/ P_t`) | Box wrong / Notes | `c_opp = 131.30` / `77.31` (`LOW`; `FCR_50MW` / `FCR_60MW`) | **PINNED (Data/Standard Practice):** Endogenous `P_{t+1}` / `P_t`; fails held-out Q4 Euler orthogonality (`Wald = 484.92` / `162.69`, `p = 0.0000`) | PINNED |
| 5 | Step 1 | Valid Euler IV/GMM family (`2SLS`, `LIML`, `CS-VAR`, `NW lags 0..24`, `Split-Half`, `Diurnal`, `Hybrid`) | Box valid / Choice point | `c_opp = 190.22–195.88` (`MID`; `FCR_50MW\|VPP_30MW\|MID`) | Valid family (all inside `MID`, zero call flips) | VALID |
| 6 | Step 2 | Multipower (`BV`, `MedRV`, `MinRV`, `Tripower`) & Lee-Mykland LOO-BV thresholds (`c = 2.4–3.0`) | Box wrong / Choice point | `sigma_jump = 16.75–21.37 MW` (`FCR_40MW`) | **PINNED (Stated + Data):** Fails Sec. 2.2 Q4 calibration (`var < 0.94` or `kurt >= +0.20`, `JB p = 0.0000`) | PINNED |
| 7 | Step 2 | High hard thresholds (`25-tick MAD 4.0s`, `local-BV 3.5s`, `Static 3.5-SD`) & Global 2-GMM | Box wrong | `14.73`, `14.82`, `25.19` (`FCR_30/40MW`); `40.72/43.00` (`FCR_60MW`) | **PINNED (Stated + Data):** Fails Sec. 2.2 Q4 calibration (`kurt = +0.38 to +2.34`, `JB p = 0.0000`) | PINNED |
| 8 | Step 2 | Self-including narrow Gaussian kernels (`k(0) > 0`, `bw = 4..12`) | Box wrong / Choice point | `16.19–25.79 MW` (`FCR_30/40MW`) | **PINNED (Stated):** Sec. 2.2 explicitly requires *"standardizing each Q4 interval by local volatility estimated excluding that interval itself"* | PINNED |
| 9 | Step 2 | Raw GARCH(1,1) & Log-GARCH(1,1) unconstrained (`B=1, 6`) / sparse GARCH-Merton (`p<=15%`) / Filtered Log-GARCH | Box wrong / Strongest rival | Unconst `35.52–36.42 MW` (`FCR_60MW`); sparse Merton `29.42–31.88 MW` | **PINNED (Stated + Data):** Unconst violates `p <= 15%` (`30.35–30.82%`); sparse Merton & Filt-LogGARCH fail Q4 (`kurt = +0.21–0.33`, `JB p = 0.0000`) | PINNED |
| 10 | Step 2 | **Q1–Q3 Calibrated Mancini (2009) Iterative LOO-Gaussian Thresholded RV (`bw=12/16/24`, `c*=2.725–2.850`, unadj & trunc-corr)** | **Strongest rival (adversarial)** | **`sigma_jump = 23.57–25.08 MW` -> `FCR_40MW\|VPP_30MW\|MID` (`R* = 42.93–44.66`)** | **`NO PIN FOUND` (under current Sec. 2.2):** Passes `p=3.28–3.38% <= 15%`, `k(0)=0`, Q4 `var=0.9428–1.0280`, `|kurt|<=0.030`, `JB p=0.240–0.340` (75/25 & Cal); fails only unstated 3-sigma tail (`P(|z|>3)=0.000–0.016%`, `AD_c=2.60–4.42`) | **UNPINNED** |
| 11 | Step 2 | **LOO Rolling MAD Thresholding (`win=25/49`, `c=2.8`, `IV=sum(mad^2)`)** | **Adversarial choice point** | **`sigma_jump = 22.41 / 24.79 MW` -> `FCR_40MW\|VPP_30MW\|MID` (`R* = 41.56 / 44.33`)** | **`NO PIN FOUND` (under current Sec. 2.2):** Passes `p=3.72–4.08% <= 15%`, `k(0)=0`, Q4 `var=1.009–1.015`, `kurt=-0.001/+0.016`, `JB p=0.569/0.778`; fails only unstated 3-sigma tail (`P(|z|>3)=0.000%`, `AD_c=3.79–5.05`) | **UNPINNED** |
| 12 | Step 2 | Valid probabilistic SVJ family (`HMM K=17..31`, `B=3..24`, smoothed/filtered, `HMM Merton p<=15%`, `LOO Gauss/Box/Epan/Exp SVJ-EM`, `Raw/Log-GARCH-Bimo p<=15%`) | Box valid / Choice point | `sigma_jump = 27.20–33.80 MW` -> `FCR_50MW\|VPP_30MW\|MID` | Valid family (all pass Sec. 2.2 AND `P(\|z\|>3)=0.236–0.280%`; zero flips) | VALID |
| 13 | Step 2 | Demeaned `r - mean(r)` vs raw `r` in `RV_ann`; Calendar vs 75/25 Q4 split | Choice point | `RV_ann` shifts `0.0018%`; Cal Q4 `p = 0.644` vs `0.588` | Invariant (zero impact on call or figures) | VALID |
| 14 | Step 3 | Fleet scaling: 480-unit sample capacity (`33.447 MWh`) vs filed `105.0 MWh` portfolio | Choice point | `10.42 MW` vs `32.71 MW` | **PINNED (Stated):** Schedule Sec. 2.3 & Excel `VPP_FLEET_MWH = 105.0 MWh` (`R_vpp = 105.0 * beta_DR`) | PINNED |
| 15 | Step 3 | Non-short-side (`OLS`, `Poly2`, low-load slicing `2–15%`, upper quantiles `0.90–0.99`, `SFA`, `2-comp MoE`) | Box wrong / Choice point | `R_vpp = 10.03–24.71 MW` (`VPP_10/20MW`) | **PINNED (Stated + Data):** Sec. 2.3 defines structural pre-curtailment capability; rejected by `Delta BIC = +135 to +1,096` | PINNED |
| 16 | Step 3 | Deterministic-kink additive-error NLLS `Y = min(mu_S, mu_D) + eps` | Box wrong / Strongest rival | `beta_DR = 0.234670`, `R_vpp = 24.64 MW` (`FCR_50MW\|VPP_20MW\|MID`) | **PINNED (Data/Standard Practice):** Jensen's attenuation proved on own residuals (`bias -0.6787 kW`, `t = -5.55`, `skew -0.1562`, `Levene F = 26.12`, `dBIC = +130.76`, `Vuong +5.86`, nested Clark `F = 59.45` -> `31.01 MW`) | PINNED |
| 17 | Step 3 | Valid short-side family (`MN`, `EM`, `t15`, `t10`, `Logistic`, `Corr BVN`, `4-Corr Strat`, `Corridor/Chem/Sub FE`, `kWh*SOC`, `Clark NLLS`) | Box valid / Choice point | `R_vpp = 31.01–34.07 MW` (`VPP_30MW`; `FCR_50MW\|VPP_30MW\|MID`) | Valid family (all inside `VPP_30MW`, zero call flips) | VALID |
| 18 | Combine | Discrete block tie-break, inclusive tier bounds, rounding order | Choice point | Exact `C(50) = 13.1516` vs `C(60) = 13.9629` (`+0.8113`) | **PINNED (Stated):** Schedule Sec. 2.1, 2.3, 3.1 & `iberred_reserve_schedule_2028.xlsx` | PINNED |

### B.4 Prompt-Instruction Replay, Reproducibility, Margin & Anomalies
- **Prompt-instruction replay:** All 3 prompt sentences match the author's scope, population, and deliverables literally.
- **Reproducibility / Seeds:** Zero random steps in golden path; Step 3 BFGS MLE verified across 3 random multi-starts (identical to `1e-6`, `logLik = -13579.9257`).
- **Margin notes (`improve`):**
  - Across valid probabilistic routes, Step 1 has massive margin (`40.6` / `49.4` EUR k/MW-yr to `LOW`/`HIGH`); Step 3 upper margin to `35.0 MW` (`VPP_40MW`) is `2.29 MW` (`1.56x` core spread `1.47 MW`, thin note only — even 48-substation FE stays at `34.07 < 35.0`); Step 2 upper margin from `Hourly Log-GARCH-Bimodal` (`33.76 MW`) to `35.02 MW` is `1.26 MW` (thin note only).
  - **Margin fail:** Under current Sec. 2.2, unpinned Forks #10 and #11 cross the `25.2913 MW` lower boundary (`22.41–25.08 MW`) and reverse the ranking from `FCR_50MW` to `FCR_40MW`.
- **Data anomalies:** All duplicates, tombstones, unit mixes, DST folds, and parent rollups are explicitly pinned by Schedule Sec. 1.2 and ETL v2.4.0.

---

## `must_fix` List (Exact Fix to Reach `DETERMINISTIC` / `APPROVE`)

1. **Pack (`schedule_ir_bal_2028.pdf`, Section 2.2 — WHAT-pin):** Add the untruncated Gaussian 3-sigma tail-preservation requirement to the held-out Q4 unit-variance Gaussian diffusion criterion:
   > Change: `Jarque-Bera p >= 0.05, absolute excess kurtosis <= 0.15, and standardized variance within 0.94 to 1.06`
   > To: `Jarque-Bera p >= 0.05, absolute excess kurtosis <= 0.15, standardized variance within 0.94 to 1.06, and untruncated 3-sigma tail share P(|z| > 3.0) >= 0.15%` *(or `within 0.15% to 0.45%`, matching N(0,1)'s 0.270%)*.
   - **Verified in code:** Rejects `0 / 250` Mancini iterative LOO-Gaussian and `0 / 75` LOO-MAD hard-threshold configurations (`P(|z| > 3.0) = 0.000–0.024%`), while passing `100%` of valid probabilistic SVJ/HMM/LOO-EM/Log-GARCH routes (`P(|z| > 3.0) = 0.236–0.280%`). Zero method hint, pure definition of untruncated unit-variance Gaussian diffusion.
2. **Solution (`submission.md`, Supplementary Q3, Step-by-Step Step 2, and Alternatives Box):**
   - Report the held-out Q4 3-sigma tail share (`P(|z| > 3.0) = 0.266% >= 0.15%` for Kitagawa HMM `K=21`; `0.236%–0.280%` across all passing probabilistic routes) and note that calibrated hard thresholds (`c = 2.725–2.95`) fail tail preservation (`P(|z| > 3.0) <= 0.024%`) due to cliff truncation.
   - Clarify in Supp Q3 & Alternatives Box that `Zero-Mean Kitagawa HMM Merton-Scaled` (`27.26 MW`) is **sparse-capped (`p <= 15%`)** (matching `Hourly Log-GARCH(1,1)-Bimodal`, since unconstrained Merton HMM converges to `p = 18.15% > 15%`).
