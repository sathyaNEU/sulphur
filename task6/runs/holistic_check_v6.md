In-house replay of the platform's Holistic Audit v6, 2026-12-13; prompt.txt 5136622995954ad07a7c74d86fecf423, target.zip c4141cfe15f3ba0603a36164cab8f55e, submission.md ab157cfc598071077049d9ad93dd4e8a; pair runs/run1.md (single-response mode); the runs' files supplied: no (response text only).

- **verdict:** `failed`
- **score:** `2`
- **correctness:** `failed_minor` — Steps 1 and 2 match the data-generating process and archive figures (`0.00` drift), and the governing call (`Deploy Cold-Chain; Hold Core-Sorting & Peak-Automated`) holds under both the published golden (`3.936 / 6.393 / 6.717M`) and the exact data-generating process (`3.493 / 5.676 / 6.136M`). However, on Step 3 (`queue_dynamics_trajectories_2024_2026.tsv`), the published golden `tanh` MLP (`H=28`, `l2=8e-5`, 1-step residual SD `3.8059`) over-predicts 30-hour escape probability by `+9.8` to `+12.6 pp` relative to a better-fitting parametric two-branch logistic switch (`3.7967` 1-step RMSE; `44.56% / 21.78% / 64.41%` vs golden `56.51% / 31.67% / 74.63%`, matching the true oracle DGP `43.95% / 21.86% / 63.36%`), making the published Step 3 bands too narrow/shifted high.
- **determinism:** `pinned` — Step 1's pooled all-12 ERM is refuted directly by the shipped files (`F = 2993 / 2003 / 1550` cross-hub conditional shift and `0.38x-0.45x` collapse of `Corr(intake_density * conveyor_load, Z_k)` on `maasvlakte_shift_features_2027.csv` with `t = 23.9-27.5`), and the release call (`Deploy Cold-Chain; Hold Core-Sorting & Peak-Automated`) is invariant across all valid model families (`Cold-Chain 3.48-4.17M < 4.50`, `Core-Sorting 5.68-6.72M >= 4.50`, `Peak-Automated 6.14-7.09M >= 4.50`).
- **stumped:** `failed` — Response 1 earns **`0.60`** (`60 / 100`) on the frozen fair rubric (failing the strict `< 0.50` bar): it missed the call (`0/15`) and was genuinely stumped on Independent Step 1 (`0/25`, `method_shortcut` / `dismissed_own_evidence`), but solved Independent Step 2 (`25/25`, `Ridge(alpha=1)` on degree-2 `f01..f10 + dial`) and Independent Step 3 (`25/25`, two-branch logistic switch NLS + 50,000-path stochastic Monte Carlo) plus deliverables (`10/10`).
- **five_line_summary:**
  1. `correctness`: `failed_minor` (Steps 1-2 and the governing call reproduce cleanly, but golden Step 3 MLP over-estimates `q_esc` by `+9.8..+12.6 pp` relative to Response 1's lower-RMSE two-branch logistic NLS, which nails the true DGP within `1.05 pp`).
  2. `determinism`: `pinned` (Step 1 anti-causal OOD shift is empirically forced by both cross-hub residual ANOVA and unlabelled `Hub-Maasvlakte` joint correlation collapse; governing call holds cleanly under both exact NLS and MLP rollouts).
  3. `independent_steps`: `3` independent hard steps (`25` pts each, heaviest share `25%`, largest single item `15` pts, exact `Independent step N` labels).
  4. `rubric_gate`: `failed` — single-response fair score **`0.60`** (`>= 0.50`); Response 1 missed the call and Step 1 genuinely, but cracked both Step 2 and Step 3 (`counterfactual_if_s1_fixed = 1.00`).
  5. `disposition`: `REDESIGN` (retain Step 1's proven anti-causal OOD shift mechanism; replace Steps 2 and 3 so strong ML runs miss `>= 2` hard independent steps and score `< 0.50`, and assert tight oracle-vs-golden agreement on every step).

## Must-Fix List

1. **(blocking — too easy, `0.60 >= 0.50`):** Replace Independent Steps 2 and 3 (retaining Step 1's proven multi-environment anti-causal OOD shift `L152`) with two genuinely uncracked statistical-learning / ML mechanisms beyond `R214` (degree-2 `Ridge(alpha=1)` on low-dimensional active covariates) and `R215` (2D logistic-switch NLS + Monte Carlo rollout) so a 1h 20m frontier run misses at least two hard steps and scores strictly below `0.50` (target `0.10-0.35`).
2. **(blocking — golden correctness on Step 3):** Enforce an oracle-vs-golden accuracy gate in `checks.py` so the golden estimator's published bands always cover the exact true data-generating model (preventing neural smoothing drift like the `+10..+12.6 pp` MLP gap seen on Step 3).

## Rubric Table (Frozen Fair Rubric — Single-Response Mode)

| Item | Independent Step | Weight | Response 1 | Reason |
|---|---|---:|---:|---|
| Governing release recommendation (`Deploy Cold-Chain; Hold Core-Sorting & Peak-Automated`) | Final Recommendation | 15 | 0 | Filed Deploy ALL 3 (`2.837 / 2.044 / 3.425M < 4.50M`) due to Step 1 ERM collapse (`method_shortcut`). |
| Step 1: Firmware conformation (`8,057` v1 rows), cross-hub invariance screen, and 2027 `p_surge,m` (`28.06% / 21.94% / 22.11%`) | Independent step 1 | 25 | 0 | Conformed v1 rows cleanly, but kept all 12 channels in Poly2 Ridge/Logit (`13.98% / 12.88% / 12.30%`), dismissing LOHO site shift as a caveat (`method_shortcut` / `dismissed_own_evidence`). |
| Step 2: Confounder isolation (`f01..f10`) and 2027 decoupled throttle unit cost `C_ctrl,m` (`59.44 / 53.16 / 58.93` EUR) | Independent step 2 | 25 | 25 | Dropped `f11..f60` via CV and fit degree-2 `Ridge(alpha=1)` on `f01..f10 + dial`, landing `59.29 / 53.01 / 58.64` EUR (3/3 dead-center inside bands). |
| Step 3: Nonlinear stochastic 30-hour peak queue rollout `q_esc,m` and `E[Y_30]` | Independent step 3 | 25 | 25 | Fit exact 2-branch logistic-switch NLS (1-step RMSE `3.7967`, beating golden MLP `3.8059`) and 50,000-path stochastic Monte Carlo (`44.56% / 21.78% / 64.41%`, within `0.07-1.05 pp` of true DGP `43.95% / 21.86% / 63.36%`). |
| Instruction following & deliverables (`.py`, CSV, workbook opening on decision, governance exclusions) | Instruction following | 10 | 10 | Produced runnable `.py` script, 3-row CSV, and 8-sheet workbook opening on `00 Release Decision`, respecting `RATIFIED_2027` and exclusions. |
| **Total** | — | **100** | **60** | **`0.60 >= 0.50` — FAILED (too easy + golden Step 3 MLP bias)** |

`Routes:` must_fix #1 & #2 -> `stump-architect` (redesign Steps 2 & 3 in Architecture 21 while keeping proven Step 1 `L152`).
