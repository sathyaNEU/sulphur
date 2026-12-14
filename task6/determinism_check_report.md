# Holistic Audit v6 — Determinism Mode Report (`task6`, Architecture 20)

In-house foreground replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B), `2026-12-13`; `prompt.txt` `5136622995954ad07a7c74d86fecf423`, `target.zip` `c4141cfe15f3ba0603a36164cab8f55e`, `golden.zip` `c71362a36cea32713427dcb22557b466`, `submission.md` `ab157cfc598071077049d9ad93dd4e8a`; `holistic.py task6 --mode determinism --check` -> `CHECK PASS` (12 files in `target.zip`; answer fields: Final Recommendation, Supplementary Questions, Step-by-Step, Alternative Answers / Paths; left out: Tags).

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Correctness:** `passed` (`0` mismatches across all archive counts, 12 component estimates, 3 composite risks, 3 release calls, all published bands, 6 valid routes, 2 wrong approaches, and standalone pipeline reproduction)
- **Figures checked:** `78` golden figures in `submission.md` + `3` module rows in `rijnveld_maasvlakte_2027_predictions.csv` + `60+` live formulas in `rijnveld_vortex_v4_release_audit.xlsx` (`0` LibreOffice Calc formula errors)
- **Mismatches:** `0`
- **Decision reproduces:** `yes` (`Deploy: Cold-Chain`; `Hold: Core-Sorting, Peak-Automated`)
- **Determinism:** `pinned` (`0` unpinned forks across 18 code-run forks, `0/2,366` Cartesian cross-family flips, `5/5` multi-seed simulation invariance `62001..62005`, zero observational equivalence)
- **Unpinned forks:** `none`
- **Giveaways:** `none` (0 method announcements, 0 verbatim CSV column names in prose docs, 0 ranking artifacts, 0 template closeout boilerplate in `submission.md`)
- **Must-fix:** `None`

---

## Step 0 — Pre-Flight & Bundle Integrity

1. **Archive & Prompt Alignment:** `target.zip` unpacks to 12 files (`MRGC_2027_Release_Governance_Standard.pdf` [2 pages], `vortex_engineering_closeout_memo_dec2026.docx`, `MRGC_2027_Parameters.xlsx`, `sensor_firmware_calibration_2024_2026.sqlite`, `hub_environment_training_2024_2026.csv` [40,000 rows], `maasvlakte_shift_features_2027.csv` [9,000 rows], `throttle_dispatch_history_2024_2026.csv` [10,000 x 65], `maasvlakte_throttle_schedule_2027.csv` [4,500 x 63], `queue_dynamics_trajectories_2024_2026.tsv` [30,000 rows = 500 x 60h], `maasvlakte_peak_schedules_2027.json` [60 x 30h], plus commercial exclusions `nl_grid_wholesale_clearing_2024_2026.xlsx` and `rotterdam_berth_throughput_2026.json`).
2. **Governing Pins (`MRGC_2027_Release_Governance_Standard.pdf`):** Pure-WHAT governance standard pinning: (i) `RATIFIED_2027` supersedes `PROVISIONAL_OCT2026` (§1.2), (ii) exclusion of the two commercial liaison files (§1.3), (iii) legacy firmware v1-to-v2 engineering scale conversion via `sensor_firmware_calibration_2024_2026.sqlite` (§2.1), (iv) strict thresholds `> 38.0` pts (`p_surge,m`) and `> 40.0` pts (`q_esc,m`) and realized expected disruption cost under the planned 2027 throttle schedule (`C_ctrl,m`) (§2.1–2.3), and (v) unrounded multiplicative risk `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)` against EUR `4.50` million/yr (`< 4.50` Deploy; `>= 4.50` Hold) (§3.1–3.2).
3. **Zero Template Closeout:** `submission.md` uses domain reasoning throughout without internal generator tags (`F1`/`F2`/`F3` checklists, drop-one lattice boilerplate, or Cartesian grid tags).

---

## Part A — Independent Correctness & Deliverable Verification

All figures were independently recomputed from a fresh unzip of `target.zip` using zero-shared-code scripts (`python3 -I` standalone audit + `verify.py`) and by directly executing the shipped deliverable script `rijnveld_vortex_ml_pipeline.py` under `python3 -I`:

| Quantity | Core-Sorting | Cold-Chain | Peak-Automated | Independent Drift |
|---|---:|---:|---:|---:|
| Step 1 `p_surge,m` (`> 38.0` pts) | `28.06%` (`0.2806`) | `21.94%` (`0.2194`) | `22.11%` (`0.2211`) | `0.0000` |
| Step 1 Expected Overload Score (pts) | `34.06` | `31.55` | `31.53` | `0.00` |
| Step 2 `C_ctrl,m` (EUR / event-block) | `59.44` | `53.16` | `58.93` | `0.00` |
| Step 3 `q_esc,m` (`Y_30 > 40.0` pts) | `56.51%` (`0.5651`) | `31.67%` (`0.3167`) | `74.63%` (`0.7463`) | `0.0000` |
| Step 3 Expected Hour-30 Backlog `E[Y_30]` | `43.01` | `29.97` | `52.43` | `0.00` |
| Composite Annual SLA Risk `R_m` (EUR M/yr) | `6.393` | `3.936` | `6.717` | `0.000` |
| Margin vs EUR `4.50M` Ceiling | `+1.893M` | `-0.564M` | `+2.217M` | `0.000` |
| Governing Release Verdict (`< 4.50` Deploy) | **Hold** | **Deploy** | **Hold** | Exact match |

- **Archive & Diagnostic Checks Verified:** `8,057` legacy `v1` rows conformed (`Hub-Alkmaar` `4,020`, `Hub-Venlo` `4,037`), invariant residual ANOVA `F = 1.12` (`p = 0.3454`) vs all-12 ERM `F = 215.7` and Maasvlakte conditional shift `t = 27.5 / 24.7 / 23.9`; PDS exact `10/60` (`f01..f10`), 5-fold cross-fitted quadratic propensity `R^2 = 92.39%`, residual interaction balance `|Corr(A_res, f01*f02)| = 0.0006` (vs `0.4242` raw / `0.5328` linear DML), `tau(X) = -11.55 - 3.27*f01 + 2.66*f02`; 1-step queue MLP `R^2 = 97.31%`, `sigma_hat = 3.8059`, saddle-zone empirical next-hour crossings `7.22%` (of `263` obs) vs stochastic `4.38%` and deterministic `3.42%`.
- **Deliverables Verified:**
  1. `rijnveld_vortex_ml_pipeline.py` executed standalone under `python3 -I` against `target.zip` (and again with both distractors deleted) and produced a **byte-identical** `rijnveld_maasvlakte_2027_predictions.csv`.
  2. `rijnveld_vortex_v4_release_audit.xlsx` recalculated cleanly in headless LibreOffice Calc with **`0` formula errors** (`60+` live formulas), exact recalculated `R_m` and Deploy/Hold verdicts on `Release Decision`, and all 5 tabs visually verified via rendered PNGs (zero clipping, zero `###`).

---

## Part B — Determinism, Fork Battery & Identification Audit

### 1. Code-Run Fork Battery (18 Substantive Forks & Rivals)

| Fork / Rival Specification | Core-Sorting `R_m` | Cold-Chain `R_m` | Peak-Automated `R_m` | Deploy Set | Flips Call? | Status / Pin |
|---|---:|---:|---:|---|---|---|
| Primary (Poly2 Inv + 5f PDS-Poly2 DML + MLP H=28 CK) | `6.393` | `3.936` | `6.717` | `Cold-Chain` | No | Golden |
| F1a: Step 1 Invariant `tanh` MLP (`H=24`, Gaussian tail) | `6.378` | `3.946` | `6.723` | `Cold-Chain` | No | Valid (in band) |
| F1b: Step 1 9-Feature Invariant Poly2-Ridge (retains 5 stable neutral channels) | `6.388` | `3.934` | `6.714` | `Cold-Chain` | No | Valid (in band) |
| F1c: Step 1 Invariant Poly2-Ridge + Empirical-Residual Tail Integration | `6.433` | `3.980` | `6.757` | `Cold-Chain` | No | Valid (in band) |
| F1d: Step 1 Huber-Robust Invariant Poly2 (`delta=1.35`) | `6.394` | `3.937` | `6.719` | `Cold-Chain` | No | Valid (in band) |
| F2a: Step 2 3-Fold Cross-Fitted Neural PDS-MLP (`H=48`) DML | `6.455` | `4.014` | `6.785` | `Cold-Chain` | No | Valid (in band) |
| F2b: Step 2 Homogeneous Constant-Slope PDS-Poly2 DML (`tau_0 = -11.42`) | `6.212` | `3.822` | `6.461` | `Cold-Chain` | No | Valid (in band) |
| F2c: Step 2 All-10-Modifier PDS-Poly2 DML (no `|t| > 3` pruning) | `6.386` | `3.934` | `6.710` | `Cold-Chain` | No | Valid (in band) |
| F2d: Step 2 Unregularized PDS-Poly2 OLS (Frisch-Waugh-Lovell) | `6.368` | `3.919` | `6.676` | `Cold-Chain` | No | Valid (in band) |
| F3a: Step 3 Coarse CK Quadrature Grid (`dy = 0.50`, 209 nodes) | `6.391` | `3.937` | `6.718` | `Cold-Chain` | No | Valid (in band) |
| F3b: Step 3 2D Tensor B-Spline + CK Quadrature | `6.191` | `3.715` | `6.655` | `Cold-Chain` | No | Valid (in band) |
| F3c: Step 3 RBF Random-Fourier Kernel Ridge + CK Quadrature | `6.565` | `4.017` | `6.898` | `Cold-Chain` | No | Valid (in band) |
| F3d: Step 3 MLP `H=28` + Empirical-Residual CK Convolution | `6.271` | `3.854` | `6.578` | `Cold-Chain` | No | Valid (in band) |
| F3e: Step 3 Seeded `8,000` & `10,000`-Path Monte Carlo Rollout (`s79`, `s91`) | `6.387 / 6.395` | `3.938 / 3.936` | `6.719 / 6.715` | `Cold-Chain` | No | Valid (in band) |
| SF1: Superseded `PROVISIONAL_OCT2026` draft parameters | `5.311` | `3.488` | `6.375` | `Cold-Chain` | No | Pinned out (`MRGC-2027` §1.2) |
| SF2: Uncalibrated raw `v1` records (omitting SQLite gain scaling) | `6.369` | `3.920` | `6.688` | `Cold-Chain` | No | Pinned out (`MRGC-2027` §2.1) |
| SF7: Rounding `R_m` to 2 decimals prior to `4.50` gate | `6.39` | `3.94` | `6.72` | `Cold-Chain` | No | Identical call (min margin `0.56M`) |
| SF8: Deleting both commercial distractor files before running pipeline | `6.393` | `3.936` | `6.717` | `Cold-Chain` | No | Byte-identical CSV (`0` diff) |

### 2. Full Cross-Family Envelope, Multi-Seed Stability & Non-Compliant Refutations

- **Full Cartesian Cross-Family Envelope (`13 x 14 x 13 = 2,366` valid specification combinations):** **`0` call flips (`0/2,366`)**.
  - `Cold-Chain`: EUR `3.597M` to `4.174M` (worst-case clearance `+EUR 0.326M` strictly below `4.50M`, margin/half-spread `1.95x`).
  - `Core-Sorting`: EUR `6.001M` to `6.717M` (worst-case clearance `+EUR 1.501M` strictly above `4.50M`, margin/half-spread `5.29x`).
  - `Peak-Automated`: EUR `6.307M` to `7.089M` (worst-case clearance `+EUR 1.807M` strictly above `4.50M`, margin/half-spread `5.67x`).
- **Multi-Seed Simulation Invariance:** Verified across 5 independent simulation seeds (`62001` through `62005`) in `core.py`; all 5 pass `CORE PASS level 5` and file `Deploy: Cold-Chain`.
- **Non-Compliant Shortcuts Explicitly Refuted by Data Diagnostics (Not Unpinned Forks):**
  - *All-12 ERM (`Core-Sorting p_surge = 13.68%`)*: refuted by cross-hub residual ANOVA `F = 215.7` (vs `1.12`) and Maasvlakte conditional shift `t = 27.5 / 24.7 / 23.9`.
  - *Joint Ridge (`Cold-Chain C_ctrl = EUR 74.41`, `tau_0 = +1.16`), Joint L2-MLP (`EUR 65.16`), and Linear DML (`EUR 76.09`)*: refuted by severe nonlinear confounder leakage `|Corr(A_res, f01*f02)| = 0.4242` and `0.5328` (vs `0.0006` under quadratic orthogonalization) and quadratic propensity `R^2 = 92.39%`.
  - *Deterministic 1-step rollout (`q_esc = 0.00%`) and linearized EKF (`Peak-Automated q_esc = 0.01%`)*: refuted by `sigma_hat = 3.8059` pts and `7.22%` empirical next-hour transitions above `40.0` pts inside the `263`-row historical saddle zone.
  - *Plugin point exceedance (`mean(mu_hat > 38.0)`)*: refuted by `MRGC-2027` §2.1 defining `p_surge,m` on the realized shift overload score (`sigma = 5.4067` pts), not the conditional mean.
- **Zero Observational Equivalence:** Every step is directly point-identified from observable distributions (multi-hub conditional residual invariance across 5 environments; orthogonal cross-fitted residual moments on 10,000 rows with exogenous residual variation; 30,000 dense 2D hourly transitions spanning both basins and the saddle region).

---

## Fix

- **Where:** `none`
- **Action:** Ready to advance to `READY` and push.
