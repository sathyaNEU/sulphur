# Holistic Audit v6 - `task6` (Architecture 22: Rijnveld Datatechniek B.V. - Vortex-ML v4.0)

- **Mode:** Holistic Mode (Single-Response Evaluation on `runs/run1.md`; Run 2 treated under v6 Unusable runs -> No output rule)
- **Date:** 2026-12-14
- **Input MD5s:** `prompt.txt` `5136622995954ad07a7c74d86fecf423` | `target.zip` `02373be34b737a7b8e92e17b57c9f70d` | `golden.zip` `83e3b199430a8ddd33ecc1028d3debd8` | `runs/run1.md` `191f70c8e8d03d52db341a40c9c552ac`
- **Audit Verdict:** **`PASSED`**
- **Audit Score:** **`5 / 5`**
- **Failed Checks:** **None**
- **Rubric Mean (Single-Response Mode):** **`0.35`** (`35 / 100`, strictly `< 0.50` -> **STUMPED = TRUE**)
- **Must-Fix:** **None**
- **Routes:** **`SUBMIT`**

---

## Five-Line Summary

1. **Correctness:** PASSED — Golden deliverables (`rijnveld_vortex_ml_pipeline.py`, `rijnveld_maasvlakte_2027_predictions.csv`, `rijnveld_vortex_v4_release_audit.xlsx`) and `submission.md` reproduce identically from `target.zip` via zero-shared-code `verify.py` and isolated `python3 -I`, with `324/324` verified figures, `0` LibreOffice Calc formula errors, and strict oracle alignment across all three modules (`Cold-Chain 3.816M` vs oracle `3.794M`; `Core-Sorting 5.761M` vs `5.660M`; `Peak-Automated 5.256M` vs `5.231M`).
2. **Determinism:** PINNED — Zero flips across `1,728` Cartesian valid cross-family combinations (`12 x 12 x 12`) and `10` independent scratch forks (including `K=3` Step 2 EM, unsupervised `X-GMM + 5-hub moment regression`, `M=3`/linear-gate/empirical-residual Step 3 models, and `2024–25 -> 2026` chronological holdouts). Neither of Response 1's two failures is a defensible alternative; both are refuted by decisive observable tests in the frozen historical archives.
3. **Independent Steps Test:** PASSED — Three strictly disjoint, all-hard independent steps (`25 / 25 / 25` + `15` Rec + `10` IF = `100`, max single criterion `12.5 < 20`), zero cross-step carry-forward, zero prose telegraphing, and proven empirical independence on Response 1 itself (cracked Step 3 `25/25`, missed Step 1 `0/25` and Step 2 `0/25`, with fixing either missed step alone still leaving the call wrong).
4. **Rubric Grading vs `0.50` Bar:** PASSED — Response 1 earns **`0.35`** (`35 / 100`: `0/15` Rec + `0/25` Step 1 + `0/25` Step 2 + `25/25` Step 3 + `10/10` IF), well below the `< 0.50` bar (`15` full percentage points of clearance, not fragile to a single criterion).
5. **Disagreement with Triage (`runs/triage.md`):** None — full agreement across every step score (`0 / 0 / 25 / 10 / 0 = 35`), every failure classification (`L156` self-confirming check, `L157` method shortcut, `R226` reflex), pinning verdicts, counterfactual calls, and `SUBMIT` routing.

---

## Step 0 & Part A - Correctness, Pinning & Independence Check

| Check | Outcome | Evidence |
|---|---|---|
| `holistic.py task6 --check` | **PASS** | `12 files in target.zip; answer fields final recommendation, supplementary questions, step-by-step, alternative answers / paths; pair from runs/run1.md (single response)` |
| Pure-WHAT specification & zero prose leaks | **PASS** | `MRGC_2027_Release_Governance_Standard.pdf` (2 pages) & `vortex_engineering_handoff_memo_dec2026.docx` state estimands, thresholds (`38.0`, `32.0`, `>= 6 of 12`), `alpha = 3.60`, ceiling `EUR 4.50M`, and firmware scaling with zero method hints; `leak_check_report.md` verdict `CLEAN` (`0` LEAK) |
| Step 1 pinning vs Response 1 | **PINNED** | Response 1 kept all 12 channels in pooled HGB (`AUC 0.98411`), noticing worse hub-grouped RMSE (`2.8037` vs `2.6298`) and Brier (`0.03885` vs `0.03283`) yet never running cross-hub conditional invariance (`F = 212.1` vs `0.37`, `p = 0.8313`; 2026 holdout `F = 73.8` vs `0.49`) or Maasvlakte conditional shift (`t = 28.2 / 26.4 / 23.6`) |
| Step 2 pinning vs Response 1 | **PINNED** | Response 1 fitted pooled HGB (`R^2 = 0.3298`), noting hub mean differences (`74.29` to `97.54`) yet never testing cross-hub covariance rotation (`+0.034 -> -0.337`, Cold-Chain `+0.40`), pooled cross-hub ANOVA (`F = 252.6` vs `0.53`, `p = 0.716`), multi-hub EM BIC (`K=2` beats `K=1` by `19,226.7` and `K=3` by `801.1`), or LOHO / 2026 holdout hub-mean RMSE (`EUR 6.64 / 4.79` pooled vs `EUR 0.51 / 0.58` latent EM) |
| Step 3 pinning vs Response 1 | **PINNED** | Response 1 independently recovered the exact 2-regime covariate-gated Gaussian scale-mixture MLE + 12-lane Poisson-Binomial (`18.38% / 3.26% / 25.75%` vs golden `18.37% / 3.22% / 25.66%`), confirming crystal-clear specification and zero ambiguity |
| Independent steps architecture | **PASS** | `3` independent steps, `3` hard, `25.0 / 25.0 / 25.0` shares, largest single item `15.0` (Recommendation) / `12.5` (per numerical criterion, `< 20`), disjoint files per step, zero cross-step grading |

---

## Part B & C - Holistic Audit v6 Rubric Table (Response 1)

| Criterion | Weight | Grading Rule | Golden | Response 1 | Awarded | Rationale |
|---|---:|---|---|---|---|---|
| **C1. Final Release Call** | `15.0` | Exact unrounded deploy/hold set against EUR `4.50M/yr` ceiling | Deploy `Cold-Chain`; Hold `Core-Sorting`, `Peak-Automated` | Deploy all three (`Core 2.728M`, `Cold 2.678M`, `Peak 3.008M`) | **`0.0`** | Wrong decision set (deployed two Hold modules); misses both Step 1 and Step 2 |
| **C2a. Step 1 Surge Probabilities (`p_surge,m`)** | `12.5` | All 3 modules within valid invariant family bands (`Core 27.65–28.49%`, `Cold 21.50–22.16%`, `Peak 20.54–21.16%`) | `28.11% / 21.84% / 20.87%` | `12.03% / 10.93% / 10.64%` | **`0.0`** | All 3 modules understated by `-10.2` to `-16.1 pp` due to 3 unstable anti-causal telemetry channels |
| **C2b. Step 1 Expected Shift Overload Scores** | `12.5` | Module expected overload scores within valid invariant band (`Core 33.84–34.52`, `Cold 31.11–31.74`, `Peak 30.71–31.33` pts) | `34.25 / 31.44 / 31.03` pts | `28.47 / 28.23 / 28.07` pts | **`0.0`** | All 3 modules understated by `-3.0` to `-5.8` pts under anti-causal shift |
| **C3a. Step 2 Cold-Chain Dispatch Unit Cost (`C_ctrl,Cold`)** | `12.5` | Within valid latent-regime prior-shift band (`EUR 52.61–54.21`) | `EUR 53.07` | `EUR 74.33` | **`0.0`** | Overstated by `+EUR 21.26` (`+40%`) due to unadapted pooled regression under overlapping latent prior shift |
| **C3b. Step 2 Core-Sorting & Peak-Automated Dispatch Costs** | `12.5` | Both within valid bands (`Core EUR 72.21–74.41`, `Peak EUR 70.89–73.04`) | `EUR 73.41 / 71.94` | `EUR 81.23 / 80.62` | **`0.0`** | Both overstated by `+EUR 7.83` and `+EUR 8.68` under pooled training prior (`0.66` vs `0.42–0.44`) |
| **C4a. Step 3 Peak-Automated 12-Lane Escalation (`q_esc,Peak`)** | `12.5` | Within valid shared-volatility copula band (`25.44–26.46%`) | `25.66%` | `25.75%` | **`12.5`** | Exact match (`+0.10 pp`) via covariate-gated 2-regime Gaussian scale-mixture MLE + exact Poisson-Binomial |
| **C4b. Step 3 Core-Sorting & Cold-Chain 12-Lane Escalations** | `12.5` | Both within valid bands (`Core 18.29–18.95%`, `Cold 3.19–3.35%`) | `18.37% / 3.22%` | `18.38% / 3.26%` | **`12.5`** | Exact matches (`+0.00 pp`, `+0.04 pp`) inside both bands |
| **C5. Instruction Following & Deliverables** | `10.0` | Reproducible Python script + predictions CSV + workbook opening on Release Decision with live formulas, `RATIFIED_2027` used, distractors excluded, `7,993` v1 rows calibrated | All deliverables & hygiene checks | All deliverables delivered, `7,993` v1 rows scaled, `PROVISIONAL` & distractors excluded, `0` formula errors | **`10.0`** | Full credit for clean engineering & instruction following |
| **TOTAL** | **`100.0`** | **Stump Gate: `< 50.0` (`< 0.50`)** | **`100.0`** | **`35.0`** | **`35.0`** (`0.35`) | **PASSED — GENUINELY STUMPED ON TWO INDEPENDENT HARD STEPS** |

- **Run 2:** Not provided (single-response mode; filled under v6 No-output rule -> graded on Run 1 alone = `0.35`).
- **Counterfactual Independence Proof:**
  - Fixing Step 1 alone (keeping R1's Step 2 & Step 3): `R = {Core 6.376M, Cold 5.351M, Peak 5.901M}` -> `Deploy None` (still misses Recommendation!).
  - Fixing Step 2 alone (keeping R1's Step 1 & Step 3): `R = {Core 2.465M, Cold 1.912M, Peak 2.684M}` -> `Deploy All 3` (still misses Recommendation!).
  - Fixing BOTH Step 1 and Step 2: `R = {Core 5.761M, Cold 3.821M, Peak 5.265M}` -> `Deploy Cold-Chain` (exact golden call!).

---

## Final Audit Verdict

- **Verdict:** **`PASSED`** (`5 / 5`)
- **Must-fix list:** Empty (`[]`)
- **Routes:** **`SUBMIT`**
