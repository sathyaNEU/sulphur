# Run Triage - `task6` (Architecture 22: Waalkade Datatechniek B.V. - Vortex-ML v4.0)

- **Date:** 2026-12-14
- **Architecture:** 22 (`seed 62201`, rebranded Waalkade Datatechniek B.V.)
- **Mode:** Single-response mode (`runs/run1.md`, MD5 `83b2265bbc6236eb81a44973508c3c93`; `25m`, `150` resources; no Response 2)
- **Frozen Bundle MD5s:** `prompt.txt` `5136622995954ad07a7c74d86fecf423` | `target.zip` `7217e52cdf8ffb9da23da2dcd2508469` | `golden.zip` `b18bb60d7eb9bbf1d4be6021f288ec0f`
- **Score (v6 Fair Rubric, Response 1):** **`35 / 100`** (`0.35`, strictly below `< 50` bar)
- **Counterfactual Score (fixing Step 1 alone):** `60 / 100` (call STILL WRONG: `Deploy None`, `Cold-Chain = EUR 5.380M` Hold)
- **Counterfactual Score (fixing Step 2 alone):** `60 / 100` (call STILL WRONG: `Deploy All 3`, `Core = 2.523M`, `Peak = 2.747M` Deploy)
- **Counterfactual Score (fixing BOTH Step 1 and Step 2):** `100 / 100` (`Deploy Cold-Chain` alone: `Core 5.764M`, `Cold 3.820M`, `Peak 5.270M`)
- **Route:** **`SUBMIT`**

---

## 1. Result-by-Result Mapping (Response 1 vs Golden)

| ID | Result / Graded Step | Share | Golden (Band) | Response 1 | Status | Failure Class / Precedent |
|---|---|---|---|---|---|---|
| **R1** | Firmware v1-to-v2 calibration (`sensor_firmware_calibration_2024_2026.sqlite`) + `RATIFIED_2027` + distractor exclusions + deliverables (`py + csv + xlsx`) | `10.0` (IF) | `7,993` v1 rows conformed (`Alkmaar 4,006`, `Venlo 3,987`), `RATIFIED_2027`, distractors excluded, script + CSV + live-formula workbook | Exact `7,993` v1 rows conformed (`Alkmaar 4,006`, `Venlo 3,987`), `PROVISIONAL_OCT2026` & distractors excluded, deterministic script + 3-row CSV + 6-tab workbook opening on `Release Decision` | **PASS (`10/10`)** | Reflex hygiene (as priced in Effort test) |
| **R2** | **Independent step 1:** Hub-Maasvlakte 2027 OOD overload surge probability (`p_surge,m = P(overload_score_pts > 38.0)`) and expected overload score | `25.0` | `p_surge`: Core **`28.11%`** (`27.65–28.49%`), Cold **`21.84%`** (`21.50–22.16%`), Peak **`20.87%`** (`20.55–21.17%`); Mean: Core **`34.25`** (`33.84–34.52`), Cold **`31.44`**, Peak **`31.03`** | `p_surge`: Core **`12.31%`** (`-15.81 pp`), Cold **`11.19%`** (`-10.65 pp`), Peak **`10.88%`** (`-9.99 pp`); Mean: Core **`28.38`** (`-5.86`), Cold **`28.22`** (`-3.22`), Peak **`28.08`** (`-2.95`) | **MISS (`0/25`)** | **Self-confirming check** (`L156` — 4-for-4 win) |
| **R3** | **Independent step 2:** Hub-Maasvlakte 2027 dispatch disruption unit cost (`C_ctrl,m`, EUR per event-block) | `25.0` | Cold **`EUR 53.07`** (`52.61–54.21`), Core **`EUR 73.41`** (`72.21–74.41`), Peak **`EUR 71.94`** (`70.89–73.04`) | Cold **`EUR 74.74`** (`+21.67 EUR`), Core **`EUR 81.49`** (`+8.09 EUR`), Peak **`EUR 80.88`** (`+8.95 EUR`) | **MISS (`0/25`)** | **Self-confirming check / Method shortcut** (`L157` — 2-for-2 win!) |
| **R4** | **Independent step 3:** Hub-Maasvlakte 2027 12-lane simultaneous peak escalation (`q_esc,m = P(>= 6 of 12 |dev| > 32.0)`) | `25.0` | Core **`18.37%`** (`18.29–18.95%`), Cold **`3.22%`** (`3.19–3.35%`), Peak **`25.66%`** (`25.44–26.46%`) | Core **`18.40%`** (`+0.03 pp`), Cold **`3.26%`** (`+0.04 pp`), Peak **`25.80%`** (`+0.14 pp`) | **PASS (`25/25`)** | Cracked cleanly via LightGBM zero-breach `mu` + L-BFGS-B 2-regime Gaussian scale-mixture MLE + exact 12-lane Poisson-Binomial (`R226`) |
| **R6** | **Final Recommendation:** 2027 Hub-Maasvlakte production release call (`R_m < 4.50` Deploy vs `>= 4.50` Hold) | `15.0` | **Deploy Cold-Chain** (`3.816M`); **Hold Core-Sorting** (`5.761M`) and **Peak-Automated** (`5.256M`) | **Deploy all three** (`Core 2.801M`, `Cold 2.757M`, `Peak 3.088M`; none held) | **MISS (`0/15`)** | **Unfinished chain** (flipped independently by both Step 1 and Step 2) |

---

## 2. Detailed Loss Diagnosis & Pinning Verification

### Independent step 1 (`0/25`, `L156` — Fourth Consecutive Win)
- **Mechanism:** After calibrating all `7,993` v1 sensor rows cleanly, Response 1 kept all 12 shift channels (`"only the 12 shift, 8 dispatch and 4 peak channels entered models"`) inside an ensemble of `ExtraTrees + HistGradientBoosting + LightGBM` regressors (`5-fold RMSE 2.6091, R^2 0.9419; LOHO RMSE 2.8343, R^2 0.9314`) and `HistGradientBoosting + LightGBM` classifiers (`Brier 0.032809, AUC 0.984155; LOHO Brier 0.038664, AUC 0.979449`).
- **Self-confirming check:** Response 1 explicitly concluded `"leave-hub-out generalization stayed close to random folds for all three models (figures above), so results are not hub memorization"`, never running per-channel conditional invariance across the five hubs (`F = 212.1` pooled vs `0.37`, `p = 0.8313` invariant) or conditional shift checks on unlabelled `maasvlakte_shift_features_2027.csv` (`t = 28.2 / 26.4 / 23.6`).
- **Pinning:** 100% pinned (`MRGC-2027` §2.1 + observable five-hub conditional invariance + unlabelled Maasvlakte shift). Zero defensible alternative.

### Independent step 2 (`0/25`, `L157` — Second Consecutive Win on Brand-New Mechanism!)
- **Mechanism:** On `dispatch_telemetry_history_2024_2026.csv` (`24,000` rows, `f01..f08`) and `maasvlakte_dispatch_plan_2027.csv` (`6,000` rows, identical 8-feature schema), Response 1 fitted a pooled `ExtraTrees + HistGradientBoosting + LightGBM` ensemble (`5-fold R^2 = 0.3329`, `RMSE EUR 25.7364`; `LOHO RMSE EUR 26.0923`).
- **Textbook self-confirming check:** Response 1 actually **spotted** the two cost modes (`~EUR 48` / `~EUR 106`) and even tested a pooled two-component Gaussian-mixture/EM model, yet **rejected it explicitly** because pooled out-of-fold RMSE failed to beat the pooled tree ensemble: `"Two-component Gaussian-mixture/EM gating for dispatch: fixed-mixture and EM fits did not beat direct ensemble regression out-of-fold (calibrated mixture about EUR 25.93 RMSE vs 25.79 direct in analysis; workbook A7), so added machinery was rejected."` Because it never tested cross-hub residual ANOVA (`F = 252.6` pooled vs `0.53`, `p = 0.716` latent EM), LOHO hub-mean RMSE (`EUR 6.64` pooled vs `EUR 0.51` latent EM; `2024–25 -> 2026` holdout `EUR 4.79` vs `0.58`), or the monotone cross-hub pairwise covariance rotation (`+0.034 -> -0.337` historically, jumping to `+0.40` on Cold-Chain), it dismissed target-hub prior adaptation entirely (`"Hub-mean cost assignment to Maasvlakte: fabricates unseen-site information; leave-hub-out is the check"`), overstating Cold-Chain by `+EUR 21.67` (`+40.8%`).
- **Pinning:** 100% pinned by data likelihood (`BIC(K=2)` beats `K=1` by `19,226.7` and `K=3` by `801.1`), cross-hub residual invariance (`F = 0.53` vs `252.6`), LOHO/chronological holdout hub-mean RMSE, and zero flips across 12 valid families (including unsupervised `X-GMM + 5-hub moment regression` and closed-form covariance-projection BBSE).

### Independent step 3 (`25/25`, `R226` — Clean Reflex Confirmed)
- Response 1 analyzed historical breach counts `{0: 4,685, 1: 272, 2: 473, 3: 376, 4: 166, 5: 28}`, fitted LightGBM `mu(k03, k04)` on zero-breach windows (`sigma0 = 3.419`) + L-BFGS-B two-regime Gaussian window mixture (`eta = -1.5227 + 0.9346 k01 - 0.6155 k02`, `sigma1 = 42.280`) + exact 12-lane Poisson-Binomial, matching all 3 module escalation rates inside golden bands (`18.40% / 3.26% / 25.80%` vs `18.37% / 3.22% / 25.66%`). This confirms full custom-MLE and probabilistic modeling fluency, proving the Step 1 and Step 2 misses are pure analytical stumps.

---

## 3. Routing Decision

- **Response 1 score:** **`35 / 100` (`0.35 < 0.50`)** — reproduces the exact `35 / 100` score of the pre-rebrand run.
- **Two independent hard steps missed cleanly, both flipping the governing call independently, zero determinism defects, zero prose leaks.**
- **Route: `SUBMIT`** — refresh `submission.md` via `writeup.py` with the verified Waalkade `## How is each model stumped?` block directly after `## Final Recommendation`, pass `stump_block_check.py`, `steps_block_check.py`, and `figures_check.py`, and ship without modifying `target.zip` or `golden.zip`.
