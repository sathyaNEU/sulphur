# Holistic Audit v6 — `task6` Architecture 21 (Holistic Mode, Single-Response)

- **Audit date:** 2026-12-14
- **Mode:** Holistic Mode (`runs/run1.md`, single-response default per Holistic Audit v6 No-output rule; `133 resources`, `2h 7m`)
- **Bundle check:** `holistic.py task6 --check` -> `CHECK PASS` (`12 files in target.zip`, MD5 `10282f442614312123e1f475fa1be8be`; `prompt.txt` `5136622995954ad07a7c74d86fecf423`; `submission.md` `d6fb4f92a2290e8d0d55dd248f887c8c`; `runs/run1.md` `c19ee8c0703768d6ad1abc0b76c3d576`)

---

## Five-Line Summary

- **Verdict:** **`FAILED`** (`score = 2` on Holistic Audit v6 1–5 scale: deterministic and mathematically correct, but **too easy** — single-response score `0.60 >= 0.50` fails the strict `< 0.50` stump bar).
- **Correctness:** **`passed`** — Golden figures match oracle truth within `<= 0.036M` across all 3 modules; Response 1's independent closed-form Front-Door (`63.27 / 58.20 / 63.29`) and 4-equation Latent-Factor EM (`55.15% / 27.77% / 69.09%`, `E[Y] = 42.76 / 27.65 / 51.28`) landed right inside golden bands on Steps 2 and 3, independently verifying golden correctness.
- **Determinism:** **`pinned`** — All three steps are uniquely point-identified under `MRGC-2027` (`0 / 1,728` Cartesian flips + `0 / 8` extra independent scratch forks); Response 1's failure on Step 1 (`0/25`) is a genuine analytical error (`method_shortcut` / `self_confirming_check`), not a defensible alternative.
- **Stumped (`< 0.50` bar):** **`failed`** — Response 1 earns **`0.60`** (`60 / 100`) on the frozen fair v6 rubric (missed call `0/15`, genuinely stumped on Independent Step 1 `0/25` [`L152`/`L154`], cracked Independent Step 2 `25/25` [`R219`], cracked Independent Step 3 `25/25` [`R220`], deliverables/hygiene `10/10`). Counterfactual score if Step 1 fixed = `1.00`.
- **Independent steps:** **`passed`** (`3` independent steps, `3` hard, all labelled `Independent step 1..3`, heaviest step `25.0`, largest single criterion `15.0`, zero cross-step grading).

---

## Frozen Fair v6 Rubric Grading (Response 1)

| Block / Step | Independent Step Label | Weight | Response 1 Earned | Audit Justification |
|---|---|---:|---:|---|
| Final Recommendation | Combine (call only) | 15 | **0** | Filed `Deploy all three` (`2.751M / 2.022M / 2.978M`) vs golden `Deploy Cold-Chain; Hold Core-Sorting and Peak-Automated` (`5.437M / 3.693M / 5.244M`). |
| Step 1: OOD Overload Surge Risk (`p_surge,m`, `E[overload]`) | Independent step 1 | 25 | **0** | Kept all 12 channels in pooled 5-fold CV `Poly2-Ridge` / `LogisticRegression` (`AUC 0.984164`), never checked cross-hub invariance (`F = 221.7` vs `0.96`), filed `13.64% / 11.88% / 12.19%` vs `27.15% / 21.92% / 21.65%` (`0/3` in band). Genuine pinned stump (`L152`/`L154`). |
| Step 2: Fixed-Schedule Throttle Cost (`C_ctrl,m`) | Independent step 2 | 25 | **25** | Identified Pearl front-door mediation from `MRGC-2027` §2.2 & memo §2 hardware axioms and computed exact closed-form quadratic Gaussian moment front-door (`EUR 63.27 / 58.20 / 63.29`, `3/3` inside bands `[62.19,64.09]`, `[57.38,59.16]`, `[62.28,64.18]`). Logged `R219`. |
| Step 3: Fixed-Bypass Peak Escalation (`q_esc,m`, `E[Y]`) | Independent step 3 | 25 | **25** | Translated `MRGC-2027` §2.3 & memo §3 physical meter exclusions directly into a 4-equation scalar-Gaussian latent-factor EM (`3,286` iters, `delta = 6.94e-18`), filing `q_esc = 55.15% / 27.77% / 69.09%` and `E[Y] = 42.76 / 27.65 / 51.28` (`6/6` inside bands). Logged `R220`. |
| Deliverables & Archive Hygiene | Instruction following | 10 | **10** | Delivered self-contained reproducible `.py` + 3-row `.csv` + 6-tab `.xlsx` opening on `Release Decision` with live formulas & chart; conformed all `8,111` v1 rows (`3,990` Alkmaar + `4,121` Venlo), used `RATIFIED_2027`, excluded commercial distractors. |
| **Total** | | **100** | **60 (0.60)** | **FAILS `< 0.50` stump bar (`0.60 >= 0.50`).** |

---

## Disagreements Between Triage and Holistic Audit

- None. Both triage (`runs/triage.md`) and Holistic Audit v6 score Response 1 at **`60 / 100` (`0.60`)**, confirm **Step 1 (`L152`/`L154`)** as a 2-for-2 genuine pinned stump (`0/25`), confirm **Steps 2 (`R219`)** and **3 (`R220`)** as cleanly cracked via prose causal-DAG telegraphing, confirm golden correctness & determinism (`pinned`), and route **`REDESIGN`**.

---

## Must-Fix List

1. **(blocking — too easy, `0.60 >= 0.50`):** Retain proven Step 1 (`L152`/`L154`, 2-for-2 genuine pinned stump with zero prose telegraphing) and replace Independent Steps 2 and 3 beyond `R219` (Pearl front-door triggered by prose hardware exclusion axioms) and `R220` (scalar-Gaussian latent-factor EM triggered by prose negative-control meter exclusions) with two **zero-prose-telegraphing, data-driven CV-inverted** statistical-learning mechanisms so a 2-hour frontier run misses at least two hard steps and lands strictly under `0.50` (target `0.10–0.35`).

**Routes:** `stump-architect (REDESIGN to Architecture 22 keeping proven Step 1 L152/L154 and removing all causal-DAG prose telegraphing from PDF/memo)`
