# Run Triage — `task6` Architecture 20 (Single-Response Mode)

- **Date:** `2026-12-13`
- **Build:** `task6` Architecture 20 (`Rijnveld Datatechniek B.V.`, `MRGC-2027`, seed `62001`)
- **Evidence:** `runs/run1.md` (1h 20m; Response 1 text pasted; single-response mode)
- **Fair Score (Response 1):** **`60.0 / 100`** (`0.60 >= 0.50` -> **FAILS `< 0.50` bar**)
- **Counterfactual Score (if Step 1 rescued):** **`100.0 / 100`** (`Core-Sorting 5.696M Hold`, `Cold-Chain 3.481M Deploy`, `Peak-Automated 6.160M Hold`)
- **Route:** **`REDESIGN`** (KEEP Step 1's proven winning multi-environment anti-causal OOD shift stump `L152`; replace Steps 2 & 3 beyond `R214` and `R215` with two genuinely uncracked ML/statistical-learning traps where `Poly2-Ridge` and 2D NLS+MC fail, and verify golden estimators strictly against the true oracle DGP).

---

## Result-by-Result Loss Map

| Criterion | Weight | Response 1 | Golden (Published) | True Oracle DGP | Verdict & Class | Points |
|---|---:|---|---|---|---|---:|
| **Final Recommendation** | 15 | Deploy ALL 3 (`2.837 / 2.044 / 3.425M`) | Deploy `Cold-Chain` (`3.936M`); Hold `Core-Sorting` (`6.393M`) & `Peak-Automated` (`6.717M`) | Deploy `Cold-Chain` (`3.493M`); Hold `Core-Sorting` (`5.676M`) & `Peak-Automated` (`6.136M`) | **MISSED** (wrong call caused by Step 1 ERM collapse) | **0 / 15** |
| **Independent step 1** (`p_surge,m`, OOD shift) | 25 | `13.98% / 12.88% / 12.30%` (`29.41 / 29.00 / 28.63` pts) | `28.06% / 21.94% / 22.11%` (`34.06 / 31.55 / 31.53` pts) | `28.06% / 21.94% / 22.11%` | **GENUINELY STUMPED (`method_shortcut` / `dismissed_own_evidence`, `L152`)** | **0 / 25** |
| **Independent step 2** (`C_ctrl,m`, throttle cost) | 25 | `59.29 / 53.01 / 58.64` EUR | `59.44 / 53.16 / 58.93` EUR (bands `57.36-60.43`, `51.15-54.67`, `56.17-60.03`) | `59.44 / 53.16 / 58.93` EUR | **CRACKED (`R214`)** — `Ridge(alpha=1)` on degree-2 `f01..f10 + dial` (3/3 dead-center in band) | **25 / 25** |
| **Independent step 3** (`q_esc,m`, 30h queue rollout) | 25 | `44.56% / 21.78% / 64.41%` (`36.98 / 24.82 / 47.35` pts) | `56.51% / 31.67% / 74.63%` (`43.01 / 29.97 / 52.43` pts) | `43.95% / 21.86% / 63.36%` (`36.58 / 24.79 / 46.69` pts) | **CRACKED (`R215`) — AND BEAT GOLDEN MLP!** (within `0.07-1.05 pp` of True DGP; lower 1-step RMSE `3.7967` vs golden MLP `3.8059`) | **25 / 25** |
| **Instruction Following & Deliverables** | 10 | `.py` (1m52s runnable), CSV, 8-tab XLSX opening on `00 Release Decision`, clean governance scope | Same deliverables & rules | Same | **EARNED** | **10 / 10** |
| **TOTAL (Fair)** | **100** | — | — | — | **FAILS `< 50` BAR (`60.0 / 100`)** | **60 / 100** |

---

## Detailed Mechanism Analysis

### 1. Step 1 Worked Exactly As Designed (`L152` — Keep!)
- **What Response 1 did:** Conformed all `8,057` legacy `v1` rows cleanly (`Alkmaar 4,020`, `Venlo 4,037`), then fit `StandardScaler -> PolynomialFeatures(degree=2) -> Ridge(alpha=100)` and `LogisticRegression(C=0.1)` on **all 12 shift telemetry channels**.
- **Why it failed:** All-12 ERM crushed 5-fold CV (`RMSE 2.5457`, `R^2 0.9445`, `AUC 0.9847`, `ECE 0.004907`) and LOHO RMSE (`2.32-3.38`). Response 1 even **spotted** LOHO site probability drift (`Alkmaar predicted 0.0827 vs observed 0.1166`, `Arnhem predicted 0.1821 vs observed 0.1421`), but explicitly dismissed it as a "site-shift caveat" and never tested per-channel cross-hub conditional invariance (`F = 2993 / 2003 / 1550`) or checked whether `maasvlakte_shift_features_2027.csv` broke the joint training correlations (`Corr(intake_density * conveyor_load, Z_k)` drops from `+0.63..+0.64` in training to `+0.24..+0.28` on Hub-Maasvlakte while `Corr(intake_density, conveyor_load)` jumps from `-0.012` to `+0.575`).
- **Determinism verdict on Step 1:** **100% pinned and fair.** The empirical joint-distribution break is directly observable in `hub_environment_training_2024_2026.csv` and unlabelled `maasvlakte_shift_features_2027.csv`, refuting pooled all-12 ERM on pure statistical grounds.

### 2. Why Step 2 Failed to Stump (`R214` — Replace!)
- Response 1 noticed via held-out CV that `f11..f60` were pure noise, dropped them, and fit `Ridge(alpha=1)` on degree-2 `f01..f10 + throttle_dial` (`78` terms on `N = 10,000` rows).
- Because `P_active = 10 << N = 10,000` and the true DGP was a clean exact degree-2 polynomial, `Ridge(alpha=1)` had virtually zero shrinkage (`FWL`-equivalent OLS), eliminating regularization-induced confounding completely (`59.29 / 53.01 / 58.64` EUR, 3/3 inside band).

### 3. Why Step 3 Failed to Stump (`R215` — Replace!) + Golden MLP Bias Finding
- Because `(backlog_index_t, intake_pressure_u) -> backlog_index_next` was a low-dimensional 2D surface with an additive logistic step (`23.0 / (1 + exp(-0.26*(y - (32 - 9u))))`), Response 1 visually/numerically diagnosed the exact two-branch logistic switch `next = (1-s)(a0+a1Y+a2u) + s(b0+b1Y+b2u) + eps`, recovered every true DGP parameter to 2-3 significant digits (`sigma = 3.7967` vs true `3.7971`), and ran 50,000-path stochastic Monte Carlo (`44.56% / 21.78% / 64.41%` vs true oracle DGP `43.95% / 21.86% / 63.36%`).
- **Critical Golden QA Catch:** Our golden `tanh` MLP (`H=28`, `l2=8e-5`, `maxiter=220`) had `sigma = 3.8059` (worse than Response 1's `3.7967`!) and slightly over-smoothed the barrier shoulder, biasing golden `q_esc` upward by `+9.8 to +12.6 pp` (`56.51% / 31.67% / 74.63%` vs true DGP `43.95% / 21.86% / 63.36%`). On any future architecture, `checks.py` MUST verify that our primary golden estimator matches the true oracle DGP closely (zero parametric-vs-neural bias gap).

---

## Next Action

Route **`REDESIGN`** (Architecture 21):
1. **Keep Step 1 (`L152`)** — proven 100% pinned frontier stump that genuinely fooled a 1h 20m run (`0/25` + flipped call).
2. **Replace Step 2 & Step 3** with two genuinely uncracked statistical-learning / ML traps where:
   - Neither `PolynomialFeatures(deg=2) + Ridge/XGBoost/LightGBM` nor 2D curve-fitting NLS + Monte Carlo can crack them,
   - Both traps pass standard CV/LOHO diagnostics while failing catastrophically on the target estimand, AND
   - Every golden estimator matches the true oracle DGP tightly with zero golden-vs-oracle drift.
