## Tags

- Domain: general-statistics-data-science
- Subdomain: robustness-analysis
- Objective: descriptive-distribution
- Decision type: go_hold_or_stop
- Deliverables: rijnveld_vortex_ml_pipeline.py, rijnveld_maasvlakte_2027_predictions.csv, rijnveld_vortex_v4_release_audit.xlsx

## Final Recommendation

Deploy **Cold-Chain** to 2027 Hub-Maasvlakte production (projected annualized Composite SLA Risk **EUR 3.936 million/yr**, strictly below the EUR 4.50 million/yr MRGC-2027 ceiling by EUR 0.564 million/yr) and **hold Core-Sorting (EUR 6.393 million/yr)** and **Peak-Automated (EUR 6.717 million/yr)** in shadow mode for re-engineering (above the ceiling by EUR 1.893 million/yr and EUR 2.217 million/yr, respectively).

Under MRGC-2027 Section 3.1 and the ratified `RATIFIED_2027` schedule in `MRGC_2027_Parameters.xlsx`, each module's unrounded annual SLA risk combines annualized block volume `V_m`, shift-interval overload surge probability `p_surge,m`, scheduled throttle disruption unit cost `C_ctrl,m`, and 30-hour peak queue escape probability `q_esc,m` via `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)`. The release call holds identically across every defensible statistical-learning specification family tested (zero call flips across all valid cross-family combinations; Cold-Chain range EUR 3.597M to 4.174M, Core-Sorting range EUR 6.001M to 6.717M, Peak-Automated range EUR 6.307M to 7.089M). The reproducible training and inference script (`rijnveld_vortex_ml_pipeline.py`), generated predictions CSV (`rijnveld_maasvlakte_2027_predictions.csv`), and executive workbook (`rijnveld_vortex_v4_release_audit.xlsx`, opening on `Release Decision`) carry identical module predictions and release decisions.

## Supplementary Questions

1. **2027 Hub-Maasvlakte Overload Surge Probabilities (`p_surge,m = P(overload_score_pts > 38.0)`) and Expected Overload Scores:**
   - **Core-Sorting:** `p_surge` = **28.06%** (`0.2806`; band `27.79%` to `28.61%`), expected overload score = **34.06 pts** (band `33.51` to `34.24` pts).
   - **Cold-Chain:** `p_surge` = **21.94%** (`0.2194`; band `21.68%` to `22.55%`), expected overload score = **31.55 pts**.
   - **Peak-Automated:** `p_surge` = **22.11%** (`0.2211`; band `21.85%` to `22.69%`), expected overload score = **31.53 pts**.
   - Legacy firmware conformation aligned **8,057** `v1` rows across `Hub-Alkmaar` (4,020) and `Hub-Venlo` (4,037) onto the uniform firmware `v2` scale across all 40,000 historical shift records.

2. **2027 Scheduled Throttle Disruption Unit Costs (`C_ctrl,m`, EUR per surge event-block):**
   - **Cold-Chain:** **EUR 53.16** (band EUR `51.15` to `54.67`).
   - **Core-Sorting:** **EUR 59.44** (band EUR `57.36` to `60.43`).
   - **Peak-Automated:** **EUR 58.93** (band EUR `56.17` to `60.03`).
   - Post-double-selection isolated all **10** active confounder channels (`f01` through `f10`) from 60 telemetry features; 5-fold cross-fitted quadratic orthogonal residualization achieved propensity `R^2` = **92.39%**, residual interaction balance `|Corr(A_res, f01*f02)|` = **0.0006**, and heterogeneous throttle slope `tau(X)` = **-11.55 + (-3.27)*f01 + (2.66)*f02** EUR per dial unit.

3. **2027 30-Hour Peak Queue Escape Probabilities (`q_esc,m = P(Y_30 > 40.0)`) and Expected End-of-Horizon Backlog (`E[Y_30]`):**
   - **Core-Sorting:** `q_esc` = **56.51%** (`0.5651`; band `51.73%` to `60.85%`), `E[Y_30]` = **43.01 pts** (band `40.62` to `45.69` pts).
   - **Cold-Chain:** `q_esc` = **31.67%** (`0.3167`; band `25.52%` to `34.73%`), `E[Y_30]` = **29.97 pts** (band `27.22` to `32.18` pts).
   - **Peak-Automated:** `q_esc` = **74.63%** (`0.7463`; band `70.65%` to `79.41%`), `E[Y_30]` = **52.43 pts** (band `50.36` to `55.08` pts).

4. **Composite Annual SLA Risk (`R_m`) and Deliverable Verification:**
   - **Cold-Chain:** `(215,000 / 1,000,000) * 0.2194 * 53.16 * (1 + 1.80 * 0.3167)` = **EUR 3.936M/yr** (`< 4.50M` -> **Deploy**).
   - **Core-Sorting:** `(190,000 / 1,000,000) * 0.2806 * 59.44 * (1 + 1.80 * 0.5651)` = **EUR 6.393M/yr** (`>= 4.50M` -> **Hold**).
   - **Peak-Automated:** `(220,000 / 1,000,000) * 0.2211 * 58.93 * (1 + 1.80 * 0.7463)` = **EUR 6.717M/yr** (`>= 4.50M` -> **Hold**).
   - Running `rijnveld_vortex_ml_pipeline.py` directly on the 2024 to 2026 archive reproduces `rijnveld_maasvlakte_2027_predictions.csv` and all module figures on `Release Decision` of `rijnveld_vortex_v4_release_audit.xlsx` identically. Commercial utility (`nl_grid_wholesale_clearing_2024_2026.xlsx`) and port berth (`rotterdam_berth_throughput_2026.json`) files plus `PROVISIONAL_OCT2026` are excluded per MRGC-2027 Sections 1.2 and 1.3.

## Step-by-Step

### Independent step 1: Multi-Environment Invariant OOD Overload Surge Risk (`p_surge,m`)

1. **Conform Historical Firmware Scale:** Load `sensor_gains` from `sensor_firmware_calibration_2024_2026.sqlite` and divide raw `intake_density` and `conveyor_load` values in `hub_environment_training_2024_2026.csv` (40,000 rows across 5 Dutch hubs) by each row's `(hub_id, sensor_channel, firmware_ver)` multiplier (`Hub-Alkmaar` v1: 1.28 and 0.80; `Hub-Venlo` v1: 0.85 and 1.22; all `v2` rows: 1.00). Exactly 8,057 legacy `v1` records are conformed (`Hub-Alkmaar` 4,020, `Hub-Venlo` 4,037), leaving zero unconformed records.
2. **Screen Telemetry Channels for Cross-Hub Conditional Invariance:** Fit pooled quadratic Ridge regression across all 12 channels and inspect cross-hub residual stability alongside leave-one-environment-out (LOEO) MSE. Although all-12 ERM wins LOEO CV by 4.12x (MSE 7.097 vs 29.254) and 5-fold CV (MSE 6.484 vs 29.247) while every 1D marginal on `maasvlakte_shift_features_2027.csv` matches historical mean and standard deviation closely, cross-hub residual ANOVA rejects the 12-feature model decisively (`F = 215.7`). Testing each channel's conditional stability across hubs and on unlabelled `Hub-Maasvlakte` identifies three environment-varying downstream telemetry indicators (`lane_recirculation_idx` added-residual `F = 2993.4`, Maasvlakte conditional shift `t = 27.5`; `buffer_utilization_idx` `t = 24.7`; `routing_telemetry_idx` `t = 23.9`), while the four core intake channels (`intake_density`, `conveyor_load`, `parcel_mix_index`, `diverter_duty`) yield invariant cross-hub residuals (`F = 1.12`, `p = 0.3454`).
3. **Estimate Nonlinear Invariant Model and Integrate Predictive Tail Exceedance:** Fit quadratic Ridge regression (`lam = 10.0`, 15 polynomial terms including `intake_density * conveyor_load`) on the four invariant causal features across all 40,000 conformed historical rows, obtaining residual dispersion `sigma = 5.4067` pts (`ddof = 15`). Evaluate predicted conditional means `mu_hat` on each module's 3,000 rows in `maasvlakte_shift_features_2027.csv` and integrate the full predictive exceedance probability `p_surge,m = mean(P(Y > 38.0 | X)) = mean(1 - Phi((38.0 - mu_hat) / sigma))`.
4. **Result:** Expected 2027 Hub-Maasvlakte overload surge probabilities are **Core-Sorting 28.06%** (`0.2806`; band `27.79%` to `28.61%`), **Cold-Chain 21.94%** (`0.2194`; band `21.68%` to `22.55%`), and **Peak-Automated 22.11%** (`0.2211`; band `21.85%` to `22.69%`); expected Core-Sorting overload score is **34.06 pts** (band `33.51` to `34.24` pts; Cold-Chain `31.55`, Peak-Automated `31.53`).

### Independent step 2: High-Dimensional Nonlinear Decoupled-Throttle Unit Cost (`C_ctrl,m`)

1. **Post-Double-Selection Across 60 Telemetry Channels:** Load `throttle_dispatch_history_2024_2026.csv` (10,000 rows, features `f01` through `f60`, `throttle_dial`, `unit_cost_eur`). Run L1 coordinate-descent Lasso separately for the treatment equation (`throttle_dial ~ f01..f60`, `alpha = 0.032`) and outcome equation (`unit_cost_eur ~ f01..f60`, `alpha = 0.45`) and take the active union (`|w_A| > 0.001` or `|w_Y| > 0.01`), isolating the exact 10 active confounding channels (`f01` through `f10`) from the 50 noise channels.
2. **5-Fold Cross-Fitted Nonlinear Nuisance Orthogonalization:** Construct the full quadratic polynomial basis on the 10 selected confounders (66 terms including squares and pairwise interactions). Using 5-fold cross-fitting (`fold = i mod 5`), fit quadratic Ridge regressions (`lam = 5.0`) out-of-fold for both `m_hat(X) = E[unit_cost_eur | X]` and `e_hat(X) = E[throttle_dial | X]`. Historical throttle alignment is tightly nonlinear (`propensity R^2 = 92.39%`), and quadratic orthogonalization reduces residual interaction leakage `|Corr(A_res, f01*f02)|` from `0.4242` to `0.0006`.
3. **Estimate Heterogeneous Orthogonal Throttle Response and Score 2027 Schedule:** Regress `Y_res = Y - m_hat` on orthogonalized treatment interactions `A_res * [1, f01..f10]` to screen effect modifiers at `|t| > 3.0`, selecting `f01` and `f02` cleanly (`tau_0 = -11.55`, `tau_f01 = -3.27`, `tau_f02 = 2.66` EUR per dial unit). Refit full-sample quadratic Ridge nuisances `wm` and `we` (`lam = 5.0`) and evaluate `C_hat(x, a) = Phi(x)@wm + tau(x)*(a - Phi(x)@we)` across each module's 1,500 decoupled rows in `maasvlakte_throttle_schedule_2027.csv`.
4. **Result:** Expected 2027 decoupled throttle unit disruption costs are **Cold-Chain EUR 53.16** (band EUR `51.15` to `54.67`), **Core-Sorting EUR 59.44** (band EUR `57.36` to `60.43`), and **Peak-Automated EUR 58.93** (band EUR `56.17` to `60.03`).

### Independent step 3: Stochastic Bistable 30-Hour Peak Queue Rollout (`q_esc,m` and `E[Y_30]`)

1. **Fit One-Step Nonlinear Queue Transition Surface:** Load all 30,000 hourly transitions `(backlog_index_t, intake_pressure_u) -> backlog_index_next` across 500 historical 60-hour runs from `queue_dynamics_trajectories_2024_2026.tsv`. Train a one-step `tanh` neural network (`H = 28` hidden units, L2 penalty `0.00008`, exact L-BFGS-B optimization, `maxiter = 220`, seed `62062`) on standardized `(backlog_index_t, intake_pressure_u)`, achieving one-step `R^2 = 97.31%` and residual standard deviation `sigma_hat = 3.8059` pts.
2. **Verify Saddle-Zone Stochastic Transition Dynamics:** Inspect the 263 historical transitions inside the intermediate shoulder zone (`backlog_index_t` in `[20, 38]` and `intake_pressure_u` in `[0.20, 0.45]`): empirically `7.22%` cross above `40.0` pts on the next hour, closely matched by the stochastic one-step kernel (`4.38%`), whereas deterministic point predictions miss transitions driven by `sigma_hat = 3.8059`.
3. **Propagate Full State Density via Chapman-Kolmogorov Quadrature:** Load all 60 ratified 30-hour schedules (20 per module) from `maasvlakte_peak_schedules_2027.json`. On the uniform state grid `[-8.0, 96.0]` with step `dy = 0.25` (417 nodes), initialize a point mass at `initial_backlog_y0` and iteratively apply the normalized Gaussian transition kernel `K(y' | y, u_t) proportional to exp(-0.5 * ((y' - f_hat(y, u_t)) / sigma_hat)^2)` across all 30 hourly values of `hourly_pressure_u`, integrating `E[Y_30] = sum(y * p_30(y))` and `q_esc = sum_{y > 40.0} p_30(y)` per schedule and averaging equally over each module's 20 schedules.
4. **Result:** Expected 2027 30-hour queue escape probabilities and end-of-horizon backlogs are **Core-Sorting `q_esc` = 56.51%** (`0.5651`; band `51.73%` to `60.85%`) and `E[Y_30]` = **43.01 pts** (band `40.62` to `45.69`), **Cold-Chain `q_esc` = 31.67%** (`0.3167`; band `25.52%` to `34.73%`) and `E[Y_30]` = **29.97 pts** (band `27.22` to `32.18`), and **Peak-Automated `q_esc` = 74.63%** (`0.7463`; band `70.65%` to `79.41%`) and `E[Y_30]` = **52.43 pts** (band `50.36` to `55.08`).

### Combine

Combine the ratified `RATIFIED_2027` block volumes (`190,000` Core-Sorting, `215,000` Cold-Chain, `220,000` Peak-Automated) and cascade multiplier (`1.80`) from `MRGC_2027_Parameters.xlsx` with the three independent model estimates under MRGC-2027 Section 3.1 (`R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)`), tested unrounded against EUR `4.50` million/yr:
- **Cold-Chain:** `(215,000 / 1,000,000) * 0.219371 * 53.16 * (1 + 1.80 * 0.316715)` = **EUR 3.936M/yr** (`-EUR 0.564M` below ceiling) -> **Deploy**.
- **Core-Sorting:** `(190,000 / 1,000,000) * 0.280598 * 59.44 * (1 + 1.80 * 0.565082)` = **EUR 6.393M/yr** (`+EUR 1.893M` above ceiling) -> **Hold**.
- **Peak-Automated:** `(220,000 / 1,000,000) * 0.221119 * 58.93 * (1 + 1.80 * 0.746287)` = **EUR 6.717M/yr** (`+EUR 2.217M` above ceiling) -> **Hold**.

## Alternative Answers / Paths

### Valid routes

1. **Invariant Neural MLP (`H = 24`, Gaussian tail) for Overload Surge Risk:** Replaces the quadratic Ridge overload model on the four invariant features with an L2-regularized `tanh` MLP (`H = 24`), yielding `p_surge` = `28.00%` (Core-Sorting), `21.99%` (Cold-Chain), and `22.13%` (Peak-Automated), and composite risk EUR `3.946M / 6.378M / 6.723M` (identical Deploy Cold-Chain call).
2. **Invariant 9-Channel Poly2-Ridge (`lam = 50`, retaining neutral stable covariates) for Overload Surge Risk:** Keeps the five hub-stable neutral covariates alongside the four causal intake features (excluding only the three environment-varying telemetry channels), giving `p_surge` = `28.04% / 21.93% / 22.10%` and composite risk EUR `3.934M / 6.388M / 6.714M` (identical call).
3. **Cross-Fitted Neural PDS-MLP (`H = 48`) Robinson DML for Throttle Cost:** Fits 3-fold cross-fitted `tanh` MLP nuisances (`H = 48`) on the 10 PDS-selected channels instead of quadratic Ridge nuisances, giving `C_ctrl` = EUR `54.21` (Cold-Chain), `60.03` (Core-Sorting), and `59.52` (Peak-Automated), and composite risk EUR `4.014M / 6.455M / 6.785M` (identical call).
4. **Unregularized Post-Double-Selection Poly2-OLS (Frisch-Waugh-Lovell Equivalent) or Homogeneous DML for Throttle Cost:** Fits unregularized quadratic OLS on the 10 PDS confounders plus throttle interactions (`C_ctrl` = EUR `52.92 / 59.22 / 58.57`, composite risk EUR `3.919M / 6.368M / 6.676M`), or homogeneous constant-slope PDS-Poly2 DML (`tau_0 = -11.42`, Cold-Chain EUR `51.62`); both land tightly inside band with identical call.
5. **2D Tensor B-Spline or RBF Kernel Ridge + Chapman-Kolmogorov Quadrature for Queue Rollout:** Replaces the one-step MLP with a smooth 2D tensor B-spline (`q_esc` = `52.98% / 26.77% / 73.43%`, composite risk EUR `3.715M / 6.191M / 6.655M`) or RBF random-Fourier kernel ridge (`Peak-Automated q_esc = 78.16%`), both preserving the identical call.
6. **Seeded Large-Ensemble Monte Carlo Rollout (`8,000` trajectories per schedule) or Empirical-Residual Quadrature for Queue Rollout:** Propagates stochastic noise via 8,000 simulated paths per schedule (`q_esc` = `56.42% / 31.72% / 74.66%`, composite risk EUR `3.938M / 6.387M / 6.719M`) or non-Gaussian empirical-residual convolution (`Peak-Automated q_esc = 71.90%`), landing strictly inside every band with zero call flips.

### Tempting wrong approaches

1. **Standard Cross-Validated ML Pipeline (All-12 ERM + Joint Regularized L2-MLP/Ridge + Deterministic 1-Step Neural Rollout):** Selects all-12 ERM because it wins LOEO CV by 4.12x (`Core-Sorting p_surge = 13.68%`), fits joint L2-MLP (`Cold-Chain C_ctrl = EUR 65.16`) or joint Ridge (`EUR 74.41`, wrong-signed `tau_0 = +1.16`), and rolls out the 1-step neural model deterministically (`q_esc = 0.00%` across all modules, `Peak-Automated E[Y_30] = 15.54` pts), producing composite risks of **EUR 1.754M / 1.775M / 1.786M** (joint Ridge: EUR `1.912M / 2.027M / 1.968M`) and wrongly deploying all three modules. This is **ruled out by** three direct data checks in the archive: cross-hub residual ANOVA (`F = 215.7` vs `1.12`) plus Hub-Maasvlakte conditional channel shift (`t = 27.5`), nonlinear confounder leakage in raw/linear throttle regressions (`|Corr(A_res, f01*f02)| = 0.4242` vs `0.0006`), and dense historical saddle-zone transitions with `sigma_hat = 3.8059` (`7.22%` empirical next-hour crossings vs `3.42%` deterministic).
2. **Linearized Partial Corrections (Linear Invariant OLS + Linear Robinson DML + Linearized Gaussian EKF Rollout):** Drops the three environment-varying channels but fits a linear invariant regression without `intake_density * conveyor_load` (`Core-Sorting p_surge = 15.35%`), applies linear Robinson DML without quadratic confounder basis (`Cold-Chain C_ctrl = EUR 76.09`, `|Corr(A_res, f01*f02)| = 0.5328`), or propagates local Gaussian EKF variance around the deterministic trajectory (`Peak-Automated q_esc = 0.01%`, `E[Y_30] = 15.54` pts), flipping Core-Sorting (EUR `3.497M`), Cold-Chain (EUR `5.634M`), or Peak-Automated (EUR `2.867M`) across the EUR 4.50M ceiling. Each partial shortcut is **ruled out by** clear residual nonlinearity tests on the training archives (`intake_density * conveyor_load` interaction, quadratic propensity `R^2 = 92.39%`, and bimodal upper-basin transitions incompatible with local Gaussian linearization).
