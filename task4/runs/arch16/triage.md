# Architecture 16 Triage (`task4`, Stichting Rijnwaard Statistiek)

- **Date:** 2026-12-15
- **Platform input:** Response 1 (`runs/arch16/run1.md`, single-response default, 1h 48m, 217 resources)
- **Score:** **100.0 / 100** (every graded figure inside band; exact call landed)
- **Route:** **`REDESIGN`** (re-root to Architecture 17 in `general-statistics-data-science`, new world, new decision structure, new combination structure, three brand-new non-reflexive stumps)

## Result-by-Result Loss Map

| Result | Golden (Band) | Response 1 | Status | Route Taken by Response 1 |
|---|---|---|---|---|
| **R1** Conformation | 3,200 / 30,000 / 60,000 | 3,200 / 30,000 / 60,000 | **RIGHT** | Cleanly followed MRS-2027 §2 rules and `rase4_deployment_notes_2026.txt` |
| **R2 (Step 1)** `beta_1`, `gamma` | `0.943` (`0.915–0.971`), `2.112` (`2.049–2.175`) | `0.936710`, `2.069638` (`Gate_Cls = 1.9387`, Band-2) | **RIGHT** (cracked -> **`R239`**) | Diagnosed subsample MLE divergence across `n = 1600..3200`, verified isotropic Marchenko-Pastur predictor spectrum and unimodal coefficients, installed `polyagamma 2.0.2`, and ran 3-chain Pólya-Gamma Gibbs Hierarchical Bayes (flat prior on `beta_0, beta_1`, isotropic `N(0, tau^2 I)` on `beta_{2..544}`), corroborated by Laplace marginal likelihood (`1.9018`) |
| **R3 (Step 2)** `U(2.0)`, `U(3.0)` | `20,776` (`19,486–21,008`), `30,256` (`25,900–30,813`) | `20,482.42`, `29,407.22` (`Gate_Nov = 29,407`, Band-2) | **RIGHT** (cracked -> **`R240`**) | Inspected `f_1..f_9` ledger (`f_3 > 0.5*f_2`, `f_4/f_5` collapse), rejected Chao1 and divergent Efron-Thisted alternating series, fit 2-component Poisson-rate mixture EM (`k <= 9`, `S = S_obs/(1-p_0)`, Pearson `chi^2 = 8.13`), corroborated by 4-component mixture (`28,866`), Gamma+mid (`29,731`), NPMLE (`27,245`), random holdouts, and 12 parametric recovery simulations |
| **R4 (Step 3)** `eta`, `E_dual` | `0.799` (`0.754–0.823`), `15.61` (`11.50–17.00`) | `0.783027`, `13.992764` (`Gate_Tail = 13.99`, Band-2) | **RIGHT** (cracked -> **`R241`**) | Read `P(U > 1-p, V > 1-p) ~ L(p) p^(1/eta)` directly from MRS-2027 §3.3, built `T = min(1/(1-U), 1/(1-V))`, ran Hill across `k = 200..3,000` (primary `k = 1,500`), reconciled expected vs observed joint counts down to `p = 0.002`, and rejected Gaussian copula (`4.80`) on observed `p = 0.01/0.005/0.002` exceedances |
| **R6** Call | `Band-2 / Band-2 / Band-2 + Dial-B` (`I_sys = 6.73`) | `Band-2 / Band-2 / Band-2 + Dial-B` (`I_sys = 6.18`) | **RIGHT** | Landed exact profile and systemic dial |

## Root-Cause Diagnosis for Architecture 17
1. **Isolated clean single-table DGP = exact textbook model:** Each of the three steps lived in one self-contained archive whose exact DGP matched a textbook parametric/semi-parametric model (isotropic Gaussian hierarchical Bayes for Step 1, 2-component Poisson mixture for Step 2, explicit Ledford-Tawn formula in MRS-2027 §3.3 for Step 3). A 2-hour frontier model with PyPI access (`polyagamma`, `scipy`, `statsmodels`) immediately diagnoses and solves single-table textbook models.
2. **Middle-band attractor:** All three gates and the systemic dial targeted the middle band (`Band-2 / Dial-B`), which acts as a natural basin of attraction for moderate/regularized estimates rather than forcing a sharp directional action flip when a solver takes a plausible wrong analytical path.
3. **Never write estimator-revealing asymptotic formulas in the governing PDF:** Writing `P(U > 1-p, V > 1-p) ~ L(p) p^(1/eta)` in §3.3 handed the exact Ledford-Tawn structure-variable construction to Response 1 on line 1.
4. **Action:** Retire Architecture 16 (`R239`, `R240`, `R241` logged), move to a completely new world, decision form, and combination structure in `general-statistics-data-science` (`objective: forecasting`), and design three independent **multi-step statistical triaging** pillars where a careful 2-hour frontier model's natural statistical workflow looks completely self-consistent and passes its own internal diagnostics while leading cleanly to a **different concrete action**.
