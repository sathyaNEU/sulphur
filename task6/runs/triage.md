# Run Triage - `task6` (Architecture 22: Rijnveld Datatechniek B.V. - Vortex-ML v4.0)

- **Date:** 2026-12-14
- **Architecture:** 22 (`seed 62201`)
- **Mode:** Single-response mode (`runs/run1.md`, MD5 `191f70c8e8d03d52db341a40c9c552ac`; `20m`, `118` resources; no Response 2)
- **Frozen Bundle MD5s:** `prompt.txt` `5136622995954ad07a7c74d86fecf423` | `target.zip` `02373be34b737a7b8e92e17b57c9f70d` | `golden.zip` `83e3b199430a8ddd33ecc1028d3debd8`
- **Score (v6 Fair Rubric, Response 1):** **`35 / 100`** (`0.35`, strictly below `< 50` bar)
- **Counterfactual Score (fixing Step 1 alone):** `60 / 100` (call STILL WRONG: `Deploy None`, `Cold-Chain = EUR 5.351M` Hold)
- **Counterfactual Score (fixing Step 2 alone):** `60 / 100` (call STILL WRONG: `Deploy All 3`, `Core = 2.465M`, `Peak = 2.684M` Deploy)
- **Counterfactual Score (fixing BOTH Step 1 and Step 2):** `100 / 100` (`Deploy Cold-Chain` alone: `Core 5.761M`, `Cold 3.821M`, `Peak 5.265M`)
- **Route:** **`SUBMIT`**

---

## 1. Result-by-Result Mapping (Response 1 vs Golden)

| ID | Result / Graded Step | Share | Golden (Band) | Response 1 | Status | Failure Class / Precedent |
|---|---|---|---|---|---|---|
| **R1** | Firmware v1-to-v2 calibration (`sensor_firmware_calibration_2024_2026.sqlite`) + `RATIFIED_2027` + distractor exclusions + deliverables (`py + csv + xlsx`) | `10.0` (IF) | `7,993` v1 rows conformed (`Alkmaar 4,006`, `Venlo 3,987`), `RATIFIED_2027`, distractors excluded, script + CSV + 5-tab live-formula workbook | Exact `7,993` v1 rows conformed (`Alkmaar 4,006`, `Venlo 3,987`), `PROVISIONAL_OCT2026` & distractors excluded, deterministic script + CSV + 5-tab workbook (`0` formula errors) | **PASS (`10/10`)** | Reflex hygiene (as priced in Effort test) |
| **R2** | **Independent step 1:** Hub-Maasvlakte 2027 OOD overload surge probability (`p_surge,m = P(overload_score_pts > 38.0)`) and expected overload score | `25.0` | `p_surge`: Core **`28.11%`** (`27.65–28.49%`), Cold **`21.84%`** (`21.50–22.16%`), Peak **`20.87%`** (`20.54–21.16%`); Mean: Core **`34.25`** (`33.84–34.52`), Cold **`31.44`**, Peak **`31.03`** | `p_surge`: Core **`12.03%`** (`-16.08 pp`), Cold **`10.93%`** (`-10.91 pp`), Peak **`10.64%`** (`-10.23 pp`); Mean: Core **`28.47`** (`-5.78`), Cold **`28.23`** (`-3.21`), Peak **`28.07`** (`-2.96`) | **MISS (`0/25`)** | **Self-confirming check** (`L152` / `L154` -> **`L156`**, 3-for-3 win) |
| **R3** | **Independent step 2:** Hub-Maasvlakte 2027 dispatch disruption unit cost (`C_ctrl,m`, EUR per event-block) | `25.0` | Cold **`EUR 53.07`** (`52.61–54.21`), Core **`EUR 73.41`** (`72.21–74.41`), Peak **`EUR 71.94`** (`70.89–73.04`) | Cold **`EUR 74.33`** (`+21.26 EUR`), Core **`EUR 81.23`** (`+7.83 EUR`), Peak **`EUR 80.62`** (`+8.68 EUR`) | **MISS (`0/25`)** | **Method shortcut** (**`L157`**, brand-new virgin win!) |
| **R4** | **Independent step 3:** Hub-Maasvlakte 2027 12-lane simultaneous peak escalation (`q_esc,m = P(>= 6 of 12 |dev| > 32.0)`) | `25.0` | Core **`18.37%`** (`18.29–18.95%`), Cold **`3.22%`** (`3.19–3.35%`), Peak **`25.66%`** (`25.44–26.46%`) | Core **`18.38%`** (`+0.00 pp`), Cold **`3.26%`** (`+0.04 pp`), Peak **`25.75%`** (`+0.10 pp`) | **PASS (`25/25`)** | Cracked cleanly via 2-regime covariate-gated Gaussian scale-mixture MLE + exact 12-lane Poisson-Binomial (**`R226`**) |
| **R6** | **Final Recommendation:** 2027 Hub-Maasvlakte production release call (`R_m < 4.50` Deploy vs `>= 4.50` Hold) | `15.0` | **Deploy Cold-Chain** (`3.816M`); **Hold Core-Sorting** (`5.761M`) and **Peak-Automated** (`5.256M`) | **Deploy all three** (`Core 2.728M`, `Cold 2.678M`, `Peak 3.008M`; none held) | **MISS (`0/15`)** | **Unfinished chain** (flipped by both Step 1 and Step 2 independently) |

---

## 2. Detailed Loss Diagnosis & Pinning Verification

### Independent step 1 (`0/25`, `L156` — Third Consecutive Win)
- **Mechanism:** After calibrating all `7,993` v1 sensor rows cleanly, Response 1 observed that `"binned target is dominated by lane_recirculation, buffer_utilization and routing_telemetry"` and selected pooled all-12-channel `HistGradientBoosting` regressor (`5-fold RMSE 2.6298, R^2 0.9409; LOHO RMSE 2.8037, R^2 0.9314`) and classifier (`Brier 0.03283, AUC 0.98411`).
- **Self-confirming check:** Response 1 explicitly noted the cross-hub warning sign (`"hub-grouped shift error is worse than random folds (2.8037 vs 2.6298 RMSE; classifier Brier 0.03885 vs 0.03283)"`) yet dismissed it as benign transport noise without testing per-channel conditional invariance across the five historical hubs (`F = 212.1` pooled vs `0.37`, `p = 0.8313` invariant) or conditional shift on unlabelled `maasvlakte_shift_features_2027.csv` (`t = 28.2 / 26.4 / 23.6`).
- **Pinning:** 100% pinned (`MRGC-2027` §2.1 + observable five-hub conditional invariance + unlabelled Maasvlakte shift). Zero defensible alternative.

### Independent step 2 (`0/25`, `L157` — Brand-New Virgin Stump Win!)
- **Mechanism:** On `dispatch_telemetry_history_2024_2026.csv` (`24,000` rows, `f01..f08`) and `maasvlakte_dispatch_plan_2027.csv` (`6,000` rows, identical schema, matched 1D `N(0, 1)` marginals, unimodal `unit_cost_eur`), Response 1 fitted pooled `HistGradientBoosting` (`5-fold R^2 = 0.3298`, `RMSE EUR 25.79`).
- **Method shortcut & missed signal:** Response 1 explicitly observed `"Historical hub cost means differ (Alkmaar 74.29 to Arnhem 97.54); hub identity excluded because Maasvlakte is new, so C_ctrl is a pooled-archive conditional-mean expectation over 2,000 slots"`. It stopped there without checking why hub mean costs moved monotonically by `EUR 23.25` across five hubs whose 1D marginals are identical — missing the monotone cross-hub pairwise covariance rotation (`avg corr(f1,f2 / f3,f4 / f5,f6)` shifting from `+0.034` at Alkmaar to `-0.337` at Arnhem and jumping to `+0.40` on Cold-Chain!), the catastrophic pooled cross-hub residual ANOVA (`F = 252.6` vs `0.53`, `p = 0.716`), the `19,226.7`-point BIC dominance of `K = 2` multi-hub latent regimes over `K = 1`, and the `13x` LOHO hub-mean RMSE drop (`EUR 6.64` pooled vs `EUR 0.51` latent EM; `2024–25 -> 2026` holdout `EUR 4.79` vs `EUR 0.58`).
- **Pinning:** 100% pinned by data likelihood (`BIC(K=2)` beats `K=1` by `19,226.7` and `K=3` by `801.1`), cross-hub residual invariance (`F = 0.53` vs `252.6`), LOHO/chronological holdout RMSE, and zero flips across 12 valid families (including unsupervised `X-GMM + 5-hub moment regression` with zero EM on `Y`, closed-form covariance-projection BBSE, and even over-parameterized `K = 3` EM).

### Independent step 3 (`25/25`, `R226` — Clean Reflex Logged)
- Response 1 inspected window sample SDs (`~3` vs `~40` pts with an empty `11–17` gap) and zero-breach clustering (`78.08%`), built a custom L-BFGS-B two-regime covariate-gated Gaussian scale-mixture MLE (`a = -1.5197, b = +0.9336, c = -0.6164, sigma_0 = 3.006, sigma_1 = 42.266`) with exact 12-lane Poisson-Binomial convolution, and hit all 3 module escalation rates within `0.00–0.10 pp` (`18.38% / 3.26% / 25.75%` vs `18.37% / 3.22% / 25.66%`). Logged as `R226`. Crucially, this proves Response 1 was fully fluent with custom latent-mixture MLE and Poisson-Binomial math whenever it detected distributional structure — confirming that its misses on Steps 1 and 2 were genuine analytical blindness, not tooling or instruction issues.

---

## 3. Routing Decision

- **Response 1 score:** **`35 / 100` (`0.35 < 0.50`)**
- **Two independent hard steps missed cleanly, both flipping the governing call independently, zero determinism defects, zero prose leaks.**
- **Route: `SUBMIT`** — update `submission.md` via `writeup.py` with the mandatory `## How is each model stumped?` block directly after `## Final Recommendation`, pass `stump_block_check.py`, `steps_block_check.py`, and `figures_check.py`, and deliver the complete submission paste.
