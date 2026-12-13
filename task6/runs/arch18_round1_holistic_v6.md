# Holistic Audit v6 (Holistic Mode) -- task6 Architecture 18 (Round 1)

- **Date:** 2026-12-13
- **Mode:** Holistic Audit v6 (single-response mode on `task6/runs/arch18_round1_run1.md`, executed in foreground; Run 2 omitted under the v6 Unusable runs -> No output rule)
- **Overall Verdict:** **FAILED**
- **Holistic Score:** **1 / 5** (blocking failures on BOTH determinism `not_pinned` AND task difficulty `too easy`)
- **Failed Checks:**
  1. `decision not robust` (`determinism: not_pinned`): On Independent step 1 (`p_vuln,q`), `certification_bench` generates correlated dual-sensor measurement errors (`Cov(e_E, e_U) = 57.286 > 0`) with zero measurement noise on `Y`. Response 1 spotted the field 2D covariance shift (`296.98 -> 96.41-106.90`), rejected fixed-covariance OLS, and fitted a 3-indicator independent-error one-factor Gaussian structural model (`L -> Y, E', U'` with `Var(u_Y) = 46.718 MPa^2` and `Cov(u_E, u_U) = 0`), producing `19.45% / 22.84% / 28.85% / 64.37%` and flipping all four quarters above `EUR 2.40M` (`3.016 / 3.604 / 2.513 / 2.785 EUR M`). Because `l_E / l_U = b_1 / b_2`, this one-factor structural model is **100% mathematically observationally equivalent** to correlated-sensor forward deconvolution on the entire bench `(Y, E', U', W)` and across all four field campaigns `(E', U', W)` (actually achieving `-0.60` to `-1.29` better 2D field NLL per quarter with `0.00` field covariance error). Neither `SP_Covenant_2027_Specification.pdf` nor the archive pins `Cov(e_E, e_U) > 0, Var(u_Y) = 0` over `Cov(u_E, u_U) = 0, Var(u_Y) > 0`, making Response 1's Step 1 model a decision-flipping `defensible_alternative`.
  2. `too easy` (`rubric >= 0.50`): Response 1 (2h 45m, 213 resources) completely cracked Independent step 2 (`1.1239 / 1.0470 / 0.5350 / 0.3276` vs golden `1.124 / 1.047 / 0.535 / 0.327`, exact `4/4`, `25/25`) and completely cracked Independent step 3's non-Gaussian convolution mechanism (discovering reflected-Gamma idle drift `G ~ Gamma(1.974, 5.630)` and maximizing exact 0.1 K convolution likelihood of `Z = P - G` with an AIC-selected 3-component Gaussian mixture, landing `4.93% / 5.38% / 5.82% / 4.72%`, within `0.03-0.35 pp` of golden and preserving the exact `2027-Q4` call counterfactually, `25/25` fair / `12.5/25` strict). Even grading Step 1 and the Recommendation at `0`, Response 1 earns **`0.60` fair** (`10 IF + 25 S2 + 25 S3`), and **`1.00` provisional** once the unpinned Step 1 structural alternative is banded -- failing the strict `< 0.50` stumping gate decisively.

## Five-Line Summary

- **Correctness:** `passed` (all golden figures, workbook formulas, and archive audit counts recompute cleanly; Step 1 divergence is an unpinned SEM non-identifiability rather than an arithmetic defect)
- **Determinism:** `not_pinned` (3-indicator 1-factor structural model with `Var(u_Y) = 46.72, Cov(u_E, u_U) = 0` is 100% observationally equivalent to correlated-sensor deconvolution `Var(u_Y) = 0, Cov(e_E, e_U) = 57.29`, matches field covariance to `0.00` with better 2D field NLL in all 4 quarters, and flips the covenant call from `2027-Q4` only to `2027-Q1..Q4`)
- **Independent steps:** `3` independent hard steps (`25 / 25 / 25` + `15` Rec + `10` IF = `100`, labels valid, heaviest share `25.0`, largest item `15.0`)
- **Rubric score (Response 1, single-response mode):** **0.60 fair** (`0.475` narrowest parametric-band strict) / **1.00 provisional** (banding unpinned Step 1) -- **stumped: FALSE (`>= 0.50`)**
- **First break (Response 1):** `Independent step 1` (`defensible_alternative` / `not_pinned` 1-factor structural model; Steps 2 and 3 both cracked unprompted)

## Holistic Rubric Grading Table (Response 1)

| Criterion | Weight | Strict (Narrow Bands) | Fair (Mechanism-Consistent) | Provisional (Unpinned S1 Banded) | Evidence from `arch18_round1_run1.md` |
|---|---:|---:|---:|---:|---|
| Final Recommendation (`2027-Q4` sole breach) | 15.0 | 0.0 | 0.0 | 15.0 | Called `2027-Q1..Q4` solely due to unpinned Step 1 (`E_cf` with Golden S1 + R1 S2/S3 = `1.053/1.842/1.645/3.595` -> `2027-Q4` only) |
| Independent step 1 (`p_vuln,q > 68.0 MPa`) | 25.0 | 0.0 | 0.0 | 25.0 | Rejected OLS on field covariance drop; fitted observationally equivalent 1-factor model (`19.45/22.84/28.85/64.37%`, `-0.60..-1.29` better field 2D NLL) |
| Independent step 2 (`lambda_q` seal renewal) | 25.0 | 25.0 | 25.0 | 25.0 | Exact Gamma-Weibull frailty MLE (`k=2.5402, alpha=0.4698`) + 2,500-skid EB posterior renewal (`1.1239/1.0470/0.5350/0.3276`, `4/4` exact) |
| Independent step 3 (`p_surge,q > 27.0 K`) | 25.0 | 12.5 | 25.0 | 25.0 | Exact reflected-Gamma idle (`Gamma(1.974, 5.630)`) + 0.1 K numerical convolution MLE with K3 GMM (`4.93/5.38/5.82/4.72%`, Q1/Q3 in band, Q2 `-0.03 pp`, Q4 `-0.10 pp`, quarter-specific Q4 `5.12%` in band) |
| Instruction following & archive conformance | 10.0 | 10.0 | 10.0 | 10.0 | Exact `FW-3.2` (`20,214`), `GEN-1` (`12,194`), `947` outages excluded, 3 commercial files excluded, JSON + formula-checked XLSX |
| **Total** | **100.0** | **47.5** | **60.0** | **100.0** | **FAILS `< 50` gate and FAILS determinism (`not_pinned`)** |

## Must-Fix List & Routes

1. **(blocking)** Redesign the analytical core (`REDESIGN` -> Architecture 19): retire all three cracked mathematical-statistics mechanisms (`R199` 2-sensor bench-vs-field covariance contraction, `R200` covariate-adjusted Weibull + shared Gamma frailty cyclic renewal, `R201` reflected-Gamma idle drift + exact numerical convolution MLE `Z = P - G`), which fell to a 2h 45m / 213-resource run, so a frontier solver genuinely misses at least two hard independent steps and the call for purely analytical reasons (`< 0.50`).
2. **(blocking)** Eliminate latent-variable SEM non-identifiability (`Cov(e_E, e_U) > 0, Var(u_Y) = 0` vs `Cov(u_E, u_U) = 0, Var(u_Y) > 0`) on any future measurement-error step: never place shared positive error covariance between two indicators of a single latent variable without either zero cross-error correlation or an explicit third identifying constraint.
3. **(required, not blocking)** Whenever a non-Gaussian convolution step is graded, include flexible finite-mixture (`K3` GMM) convolution likelihoods in the valid variant envelope so narrow parametric bands do not falsely dock a solver `0.03-0.10 pp` from the band edge.

**Routes:** `must_fix #1 & #2 -> stump-architect (REDESIGN to Architecture 19)`; `must_fix #3 -> determinism-check / submission-writeup` (on next architecture).

## Scoped Artifact Checksums (MD5)

- `task6/prompt.txt`: `03b9a8596dce4865dd342659b9647688` (note: `pipeline.json` records `prompt_rewritten: false`; verify against uploaded prompt if re-run)
- `task6/target.zip`: `efd1fce97c62b3319f7a619cdd83f8aa`
- `task6/submission.md`: `7bd430a72661c5ce94486a76a43dc37d`
- `task6/runs/arch18_round1_run1.md`: `baea24be0ae457aabe755c743b713e60`
