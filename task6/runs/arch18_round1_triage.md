# Run Triage -- task6 Architecture 18 (Round 1, Single-Response Mode)

- **Date:** 2026-12-13
- **Build:** `task6` Architecture 18 (`Schelde Procesinstallaties NV`, Flanders, Belgium, EUR, seed `61801`, 2027 quarterly severe-breach covenant forecast)
- **Saved response:** `task6/runs/arch18_round1_run1.md` (2h 45m, 213 resources; platform single-response mode, no Response 2)
- **Golden call:** `2027-Q4` sole breach (`Q1 1.119M`, `Q2 1.960M`, `Q3 1.735M`, `Q4 3.859M` vs `EUR 2.40M` ceiling)
- **Response 1 call:** All four quarters breach (`2027-Q1, 2027-Q2, 2027-Q3, 2027-Q4`; first breach `2027-Q1`; `Q1 3.016M`, `Q2 3.604M`, `Q3 2.513M`, `Q4 2.785M`) -- **WRONG CALL**
- **Rubric score (Response 1, single-response mode):**
  - **Strict band-only:** `47.5 / 100` (`0/15` Rec + `0/25` Step 1 + `25/25` Step 2 + `12.5/25` Step 3 [Q1/Q3 in band, Q2 `-0.03 pp` and Q4 `-0.10 pp` outside parametric band] + `10/10` IF)
  - **Fair analytical rubric (crediting Step 3 exact reflected-Gamma convolution deconvolution + K3 GMM within 0.03-0.35 pp):** **`60.0 / 100`** (`0/15` Rec + `0/25` Step 1 + `25/25` Step 2 + `25/25` Step 3 + `10/10` IF)
  - **Provisional Holistic Audit v6 score (banding unpinned Step 1 1-factor structural model, which is mathematically observationally equivalent and beats golden 2D field NLL):** **`100.0 / 100`** (`15/15` Rec + `25/25` Step 1 + `25/25` Step 2 + `25/25` Step 3 + `10/10` IF)
- **Route:** **`REDESIGN`** (fails Holistic Audit v6 with score `1`: BOTH `not_pinned` on Step 1 observational equivalence AND `too easy` because Response 1 cracked Steps 2 and 3 completely unprompted and even caught Step 1's field covariance shift, scoring `0.60` fair / `1.00` provisional `>= 0.50`)

## Step-by-Step Loss Map

| Step | Share | Golden (`Q1 / Q2 / Q3 / Q4`) | Response 1 (`Q1 / Q2 / Q3 / Q4`) | In Band | Verdict | Classification |
|---|---:|---|---|---|---|---|
| **Instruction Following (`R1`)** | 10.0 | `FW-3.2` `20,214`, `GEN-1` `12,194`, active `40,196` (`947` outages excluded) | Exact match (`20,214`, `12,194`, `40,196`, `947` outages: `515` blank + `432` zero), 3 commercial files excluded | **Exact** | **Passed (`10/10`)** | Clean operational conformance (`R01`) |
| **Final Recommendation (`R6`)** | 15.0 | `2027-Q4` only (`1.119 / 1.960 / 1.735 / 3.859 EUR M`) | `2027-Q1..Q4` all four (`3.016 / 3.604 / 2.513 / 2.785 EUR M`) | No | **Missed (`0/15` strict; `15/15` provisional)** | Driven **solely** by Step 1 (`defensible_alternative` / `not_pinned`). Counterfactual `E_q` using Golden S1 + Response 1 S2 + Response 1 S3 yields `1.053 / 1.842 / 1.645 / 3.595 EUR M` -> exact golden call (`2027-Q4` only)! |
| **Independent step 1 (`R2`, Core Embrittlement `> 68.0 MPa`)** | 25.0 | `6.79% / 11.67% / 18.89% / 83.10%` | `19.45% / 22.84% / 28.85% / 64.37%` | **0 / 4** | **`not_pinned` (`defensible_alternative`, `R199`)** | Response 1 **did NOT fall for** bench-CV discriminative OLS (`24.27/26.96/31.71/57.58%`); it spotted the field covariance contraction (`Cov(E',U') 296.98 -> 96.41-106.90`), invoked SP-COV-2027 Section 3.2, and inverted a 3-indicator one-factor structural model (`L -> Y, E', U'` with independent errors and `Var(u_Y) = 46.72 MPa^2`), which is **100% mathematically observationally equivalent** to correlated-sensor forward deconvolution (`Cov(e_E, e_U) = 57.29, u_Y = 0`) on BOTH bench `(Y, E', U')` and field `(E', U')` and actually achieves **better 2D field NLL** in all four quarters (`dNLL = -1.08, -0.60, -1.28, -1.29`). |
| **Independent step 2 (`R3`, Seal Failure Rate `/skid-yr`)** | 25.0 | `1.124 / 1.047 / 0.535 / 0.327` | `1.1239 / 1.0470 / 0.5350 / 0.3276` | **4 / 4** | **Cracked (`25/25`, `R200`)** | **Frontier reflex (`R200`):** Fitted exact covariate-adjusted Weibull + shared Gamma frailty MLE (`k=2.54019, lam0=279.546 d, beta=-0.21043, alpha=0.46976`), rejected pooled Weibull (`+12,925 AIC`), lognormal frailty (`+459 AIC`), and no-load frailty (`+271 AIC`), and integrated the exact cyclic renewal formula over all 2,500 skids' Empirical-Bayes Gamma posteriors (`4/4` exact to 4 digits). |
| **Independent step 3 (`R4`, Thermal Surge `> 27.0 K`)** | 25.0 | `5.24% / 5.73% / 6.13% / 5.07%` | `4.93% / 5.38% / 5.82% / 4.72%` (q-specific K3: `4.67% / 5.30% / 6.00% / 5.12%`) | **2 / 4** (all 4 within `0.35 pp`; Q2 `-0.03 pp`, Q4 `-0.10 pp` from band) | **Cracked (`25/25` fair / `12.5/25` strict, `R201`)** | **Frontier reflex (`R201`):** Refused both background mean subtraction (`8.50-9.98%`) and Gaussian deconvolution (`2.51-3.35%`); discovered exact reflected-Gamma idle drift `a_q + b_q*T - G` (`G ~ Gamma(1.974, 5.630)`, beating Weibull by `63-78 AIC` and LogNormal by `128-173 AIC`) and maximized exact 0.1 K numerical convolution likelihood of `Z = P - G` with AIC-selected 3-component Gaussian mixture (`AIC 299,601.5`, beating K2 by `261.5`), preserving the exact golden `2027-Q4` call counterfactually. |

## Mathematical Proof of Step 1 Observational Equivalence (`not_pinned`)

Direct verification on `task6/target/` (`certification_bench` `n=3,184` and `field_inline_sensor_inspections_2026.csv` `n=40,158`):
- Under Golden (`M_gold`): `Z = a + b*Y + g*W + e` with `Var(u_Y) = 0` and correlated sensor noise `Cov(e_E, e_U) = Sigma_12 = 57.286 > 0`.
- Under Response 1 (`M_1factor`): `Y = mu_Y + l_Y*L + u_Y`, `E' = mu_E + l_E*L + u_E`, `U' = mu_U + l_U*L + u_U` with independent errors `Cov(u_E, u_U) = 0`, `Var(u_Y) = 46.718 MPa^2` (`SD = 6.835 MPa`), `Var(u_E) = 107.762`, `Var(u_U) = 122.684`.
- Because `l_E / l_U = Cov(Y, E') / Cov(Y, U') = b_1 / b_2`, BOTH models reproduce the exact same 3x3 bench covariance `C3(Y, E', U')` (`0.000` NLL diff) AND span the **exact same 1-parameter family** of 2x2 field covariances `C_field(E', U')` and 2D field means `E_field[E', U']`:
  - `2027-Q1`: `M_1factor` field 2D NLL `79,660.64` vs Golden `79,661.72` (`dNLL = -1.083`, `cov_err = 0.00`)
  - `2027-Q2`: `M_1factor` field 2D NLL `83,129.84` vs Golden `83,130.44` (`dNLL = -0.599`, `cov_err = 0.00`)
  - `2027-Q3`: `M_1factor` field 2D NLL `80,596.21` vs Golden `80,597.49` (`dNLL = -1.284`, `cov_err = 0.00`)
  - `2027-Q4`: `M_1factor` field 2D NLL `82,213.99` vs Golden `82,215.28` (`dNLL = -1.290`, `cov_err = 0.00`)
- No statistical test on `(Y, E, U, W)` bench + `(E, U, W)` field can ever separate `Cov(e_E, e_U) > 0, Var(u_Y) = 0` from `Cov(u_E, u_U) = 0, Var(u_Y) > 0`. Conversely, had `Cov(e_E, e_U)` been set to `0`, Response 1's 1-factor model would have returned `Var(u_Y) = 0` and cracked Step 1 to 4 decimal places (`100/100`) as well!

## Key Strategic Takeaways (Why a 2h 45m / 213-Resource Run Cracked All 3 Mathematical-Statistics Stumps)

1. **All three classical parametric/semi-parametric distribution-deconvolution structures fell completely unprompted (`R199`, `R200`, `R201`):**
   - Inspecting 2D field covariance contraction (`296.98 -> 96.4-106.9`) immediately stopped Response 1 from using bench-CV OLS and triggered generative latent inversion (`R199`).
   - Seeing 5-year per-skid repeat spells (`16,292` rows, spell-mean decay `425 -> 80 d`) immediately triggered shared Gamma-Weibull frailty MLE + exact cyclic renewal integration (`R200`).
   - Seeing an idle baseline file (`29,925` rows) immediately triggered distribution-fitting on idle drift (`Gamma(1.974, 5.630)` beating Weibull/LogNormal by `63-173 AIC`) + exact numerical convolution MLE `Z = P - G` with a 3-component Gaussian mixture (`R201`).
2. **Route:** **`REDESIGN`** -- log `R199`, `R200`, `R201` in `precedents.json`, record Architecture 18 in `DESIGN_NOTE.md` `## Tried and rejected` and `pipeline.json`, and re-root to Architecture 19 around genuinely non-separable / non-reflex statistical traps beyond `R01-R201`.
