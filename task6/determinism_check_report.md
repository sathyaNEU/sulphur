# Determinism Check Report — `task6` (Architecture 21: Rijnveld Datatechniek B.V. — Vortex-ML v4.0 Release Certification)

- **Audit mode:** Holistic Audit v6 — Determinism Mode (Pre-Platform Audit, Foreground Independent Replay)
- **Date:** 2026-12-14
- **Pack:** `task6/target.zip` (MD5 `10282f442614312123e1f475fa1be8be`, 12 shipped files)
- **Golden ZIP:** `task6/golden.zip` (MD5 `e6868c985312d97e73259d94ce29da0b`, 3 deliverables)
- **Prompt:** `task6/prompt.txt` (MD5 `5136622995954ad07a7c74d86fecf423`, 416 chars, `voice-check.py` `31/31 PASS`, `0/9` signals)
- **Verdict:** **DETERMINISTIC**
- **Disposition:** **APPROVE**
- **Must-fix:** **None**

---

## Step 0 — Prompt & Governing Standard Input Contract

| Item | Checked | Finding |
|---|---|---|
| `holistic.py task6 --mode determinism --check` | PASS | `12 files in target.zip; answer fields final recommendation, supplementary questions, step-by-step, alternative answers / paths; left out: tags` |
| Governing decision & ceiling | Pinned | `MRGC_2027_Release_Governance_Standard.pdf` §1.1 & §3.2 + `prompt.txt`: independent module Deploy (`R_m < 4.50` unrounded) vs Hold (`R_m >= 4.50`) against `EUR 4.50 million/yr` |
| Parameter precedence (SF1) | Pinned | `MRGC-2027` §1.2 + close-out memo §1: `RATIFIED_2027` (`160,000 / 195,000 / 172,000`, `alpha_casc = 1.80`, `38.0`, `40.0`, `4.50`) supersedes `PROVISIONAL_OCT2026` |
| Commercial liaison exclusions (SF8) | Pinned | `MRGC-2027` §1.3 + memo §4: `nl_grid_wholesale_clearing_2024_2026.xlsx` and `rotterdam_berth_throughput_2026.json` excluded; distractor-deletion invariance verified (`0` bytes CSV diff) |
| Firmware v1-to-v2 scaling (SF2) | Pinned | `MRGC-2027` §2.1 + `sensor_firmware_calibration_2024_2026.sqlite`: divide raw `intake_density` and `conveyor_load` by `gain_multiplier` (`8,111` v1 rows conformed cleanly) |
| Step 2 VFD actuator mediation facts | Pinned (pure WHAT) | `MRGC-2027` §2.2 + memo §2: historical supervisors adjusted throttle dial for unlogged dock conditions; PLC dial acts strictly via closed-loop VFD belt speed with zero supervisor input to servo and no direct physical path to cost |
| Step 3 isolated annex & feeder gate facts | Pinned (pure WHAT) | `MRGC-2027` §2.3 + memo §3: coordinators adjusted bypass for unlogged regional parcel waves; 30-min prior feeder queue meter has no direct physical effect on automated escalation given wave and bypass; manual oversize annex hall is mechanically and electrically isolated from automated bypass and feeder gate |
| Deliverables | Pinned | `rijnveld_vortex_ml_pipeline.py` (MD5 `953e31acfea61f3b4c1610d477d27370`), `rijnveld_maasvlakte_2027_predictions.csv` (MD5 `75de288ab90e8b6c90d47edb73b3ef91`), `rijnveld_vortex_v4_release_audit.xlsx` (MD5 `cce29bed0c8d9fc99bb29b59a09fe1ec`) |
| Standalone isolated pipeline execution | Verified | `python3 -I rijnveld_vortex_ml_pipeline.py` on fresh-unzipped `target.zip` reproduces `rijnveld_maasvlakte_2027_predictions.csv` byte-for-byte identically |
| LibreOffice Calc formula audit | Verified | `0` formula errors (`#REF!`, `#NAME?`, `#VALUE!`, `#N/A`, `#DIV/0!`) across all 5 tabs; recalculated `Release Decision` matches `submission.md` and CSV to `< 1e-4` |

---

## Part A — Independent Step-by-Step Numerical Audit & Oracle Accuracy Lock

Zero-shared-code independent recomputation (`task6/generator/verify.py` + isolated scratch script directly from `target.zip`) confirmed exact agreement across every module figure and exact oracle alignment (eliminating any estimator-drift artifact):

| Module | `p_surge` (Oracle) | `C_ctrl` EUR (Oracle) | `q_esc` (Oracle) | `E[Y]` pts | `R_m` EUR M (Oracle) | Margin vs `4.50M` | Call |
|---|---|---|---|---|---|---|---|
| **Core-Sorting** (`V = 160,000`) | `27.15%` (`27.28%`) | `62.92` (`63.13`) | `54.94%` (`54.65%`) | `42.64` | **`5.437`** (`5.467`) | `+0.937M` (`12.3x` half-spread) | **Hold** |
| **Cold-Chain** (`V = 195,000`) | `21.92%` (`22.06%`) | `57.68` (`57.70`) | `27.66%` (`27.43%`) | `27.57` | **`3.693`** (`3.708`) | `-0.807M` (`7.1x` half-spread) | **Deploy** |
| **Peak-Automated** (`V = 172,000`) | `21.65%` (`21.79%`) | `62.92` (`63.11`) | `68.80%` (`68.48%`) | `51.15` | **`5.244`** (`5.280`) | `+0.744M` (`8.1x` half-spread) | **Hold** |

- **Step 1 (`hub_environment_training_2024_2026.csv` + `maasvlakte_shift_features_2027.csv`):** Cross-hub residual ANOVA `F_inv = 0.96` (`p = 0.4287`) vs `F_erm = 221.73`; Hub-Maasvlakte conditional shift `t = 27.20 / 22.82 / 22.90` on the 3 environment-varying channels. Every Step 1 valid estimator family converges within `[26.71%, 27.52%]` / `[21.56%, 22.21%]` / `[21.31%, 21.96%]`.
- **Step 2 (`throttle_dispatch_history_2024_2026.csv` + `maasvlakte_throttle_schedule_2027.csv`):** Stage-1 actuator fit `R^2 = 93.67%` (`sigma_M = 0.4511`); stage-2 partial coefficients `beta_M = -13.465` (`t = -74.77`) and `beta_A|M = +17.354` (`t = +82.38`), refuting direct `(X, A)` regressions (`direct_linear_slope_a = +7.04`) and naive two-stage `Y ~ X + M_hat`. Every Step 2 Front-Door estimator family converges within `EUR [57.38, 59.16]` (Cold-Chain) and `[62.19, 64.18]` (Core/Peak).
- **Step 3 (`peak_escalation_archive_2024_2026.tsv` + `maasvlakte_peak_dispatch_2027.json`):** Proximal Stage-1 `F = 1,659.1`; bridge slope `beta_W = +17.382`, structural bypass slope `tau_0 = +12.063`, structural dispersion `sigma_R = 19.538` pts; proximal residual orthogonality `|t(Z, e_prox)| = 0.049` vs noisy-proxy residual leakage `|t(Z | X, A, W)| = 74.87`. Every Step 3 Proximal Bridge variant converges within `[53.79%, 55.43%]` / `[27.17%, 29.25%]` / `[67.28%, 69.33%]`.

---

## Part B — Exhaustive Semantic & Modeling Fork Audit (Zero Call Flips Across All Defensible Paths)

### 1. Full 1,728 Cartesian Cross-Family Envelope (`12 x 12 x 12`)

- **Core-Sorting:** `EUR 5.357M` to `5.508M` (worst-case clearance `+0.857M` above `4.50M`, margin/half-spread `12.3x`) -> **Hold** in `1,728 / 1,728` combinations.
- **Cold-Chain:** `EUR 3.637M` to `3.864M` (worst-case clearance `-0.636M` below `4.50M`, margin/half-spread `7.1x`) -> **Deploy** in `1,728 / 1,728` combinations.
- **Peak-Automated:** `EUR 5.154M` to `5.338M` (worst-case clearance `+0.654M` above `4.50M`, margin/half-spread `8.1x`) -> **Hold** in `1,728 / 1,728` combinations.
- **Cartesian flips:** **`0 / 1,728`**.

### 2. Independent Scratch Fork Battery (8 Additional Untested Alternative Specifications)

Executed directly from fresh-unzipped `task6/target.zip` via `python3 -I` with zero shared generator code:

| Fork Tested | Core-Sorting `R_m` | Cold-Chain `R_m` | Peak-Automated `R_m` | Deploy Set | Flip? | Verdict |
|---|---|---|---|---|---|---|
| Primary Golden | `5.437` | `3.693` | `5.244` | `Cold-Chain` | No | Reference |
| F1a: Step 1 near-OLS (`lam = 1e-3`, `ddof = 0`) | `5.437` | `3.693` | `5.245` | `Cold-Chain` | No | Valid (in band) |
| F1b: Step 1 cubic-diagonal (`Poly3-diag`) invariant | `5.438` | `3.695` | `5.246` | `Cold-Chain` | No | Valid (in band) |
| F2a: Step 2 Front-Door near-OLS (`lam = 1e-3`) + 9-pt GH | `5.432` | `3.687` | `5.240` | `Cold-Chain` | No | Valid (in band) |
| F2b: Step 2 Front-Door including `M * A` interaction | `5.471` | `3.732` | `5.276` | `Cold-Chain` | No | Valid (in band) |
| F2c: Step 2 Front-Door empirical `A'` integration (100 draws) | `5.384` | `3.654` | `5.193` | `Cold-Chain` | No | Valid (in band) |
| F3a: Step 3 Proximal near-OLS (`lam = 1e-3`) + `Z * X` Stage-1 | `5.433` | `3.691` | `5.241` | `Cold-Chain` | No | Valid (in band) |
| F3b: Step 3 Proximal including `W * A` interaction | `5.443` | `3.698` | `5.248` | `Cold-Chain` | No | Valid (in band) |
| F3c: Step 3 Proximal `ddof = 0` + Student-t(`df = 100`) tail | `5.436` | `3.695` | `5.242` | `Cold-Chain` | No | Valid (in band) |

### 3. Semantic Fork Closure (SF1 to SF8)

- **SF1 (Ratified vs provisional parameters):** Closed by `MRGC-2027` §1.2 and memo §1 (`RATIFIED_2027` supersedes `PROVISIONAL_OCT2026`).
- **SF2 (Firmware v1 vs v2 scale):** Closed by `MRGC-2027` §2.1 and `sensor_firmware_calibration_2024_2026.sqlite` (`raw / gain_multiplier`).
- **SF3 (Predictive tail vs mean threshold):** Closed by `MRGC-2027` §2.1 (`expected fraction of realized 2027 shift intervals whose realized shift overload score strictly exceeds 38.0 points`).
- **SF4–SF6 (Valid estimator families on Steps 1, 2, 3):** Closed by full convergence (`0 / 1,728` Cartesian flips + `0 / 8` extra scratch forks); every biased alternative (ERM, direct `(X, A)` Poly2/GBDT/MLP/DML, naive 2-stage, noisy proxy `(X, A, W)`, CV-champion `(X, A, W, Z)`, classical 2SLS IV) is deterministically refuted by `MRGC-2027` §§2.1–2.3 and archive falsification tests (`F = 221.7` vs `0.96`, `t(A | X, M) = +82.4`, `|t(Z | X, A, W)| = 74.9` vs `|t(Z, e_prox)| = 0.05`).
- **SF7 (Rounding before ceiling comparison):** Closed by `MRGC-2027` §3.2 (unrounded `R_m`) and convergent even if rounded to 2 decimals (minimum margin `EUR 0.744M`).
- **SF8 (Commercial distractors):** Closed by `MRGC-2027` §1.3 and distractor-deletion invariance (`0` bytes CSV diff).

---

## Final Verdict

- **Determinism Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Must-fix:** `None`
