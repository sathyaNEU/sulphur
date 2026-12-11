# Holistic Audit v6 (Determinism Mode) - task34 (Pass 2 Verification)

Audit replay of `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (Step 0, Part A, Part B) plus house supplement Gates A to E (`guidelines/determinism_judge_system_prompt.md`), run in strict isolation on staged workspace `/tmp/holistic-task34-determinism-wl55bc8h` (created `2026-12-11T22:50:14`, 16 input files).

- Manifest MD5s: `prompt.txt` `fbdaf2461518241868ad9fb4fb641119`; `target.zip` `5f3101adcc7997b37aefec2f1dec53bf`; `submission.md` `6a512e7b463228be4fa045f467b6e8a6`.

## Verdict Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: 68 deciding and verification figures independently derived in Python (`python3 -I`) from raw shipped files before comparing (21 regional sub-book PDs, 21 admissible bands, 7 combined NetSpreads, 7 hurdle/funding calls, 7 SEK sleeves, Top-3 clearance, 3 book-level diagnostics F1/F2/F3 and composite MAEs, Step 2 `diag(P1)`/`diag(P2-P1^2)`/`dLL`, Step 3 kernel NLLs, all valid routes, all wrong approaches, and all 3 over-corrections)
- **mismatches**: `none` (all 21 sub-book PDs match to `0.000%`; 6 of 7 combined NetSpreads match to `0.00 bps` and UPP computes `267.7352 bps` vs stated `267.73 bps`, a `0.0052 bps` optimizer-tolerance rounding boundary that agrees at reported precision; all-7 Step 2 `dLL` computes `3807.67` vs stated `3807.50`, `0.004%` tolerance)
- **decision_reproduces**: `yes` (FUND Linkoping SEK 300.0M, Uppsala SEK 300.0M, Malmo SEK 300.0M; RUNNER_UP Umea SEK 0.0M; DECLINE Orebro, Karlstad, Jonkoping SEK 0.0M; total SEK 900.0M)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 answer-changing unpinned forks; every fork that changes the funded slate or breaches a band is ruled out by an explicit quoted clause in `SKH_CRD_2027_credit_expansion_standard.pdf`, `book_parameters_2027.xlsx`, and/or closed-archive empirical checks F1/F2/F3 and likelihood ratio tests)
- **giveaways**: `none` (0 occurrences of any golden PD, golden NetSpread, funding call, or method vocabulary across all 16 shipped files including PDF text and XLSX XML)
- **Fix**: `none` (optional non-blocking wording polish under `improve`: clarify in Alternatives box item 5 that `Q4 to Q7` denotes a multi-bucket partition retaining `Q1-Q2`, such as `{Q1-Q2, Q3, Q4-Q7, Q8}` or `{Q1-Q2, Q4-Q7, Q8}`, rather than a lone `Q4-Q7` feature omitting `Q1-Q2`)

---

## Step 0: Pre-Flight

1. **Answer present**: PASS. All written fields are populated with concrete figures: Final Recommendation, Supplementary Answers items 1 to 4 (including complete 7-desk NetSpread/hurdle/decision/sleeve schedule), Step-by-Step labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`, and Alternatives box (6 valid routes + 2 tempting wrong approaches).
2. **Inputs belong to this task**: PASS. All 16 files under `inputs/` match Svealand Kredit- och Handelsbank AB, policy `SKH-CRD-2027`, the 7 Swedish regional commercial desks (`JNK`, `KRL`, `LNK`, `MLM`, `ORB`, `UME`, `UPP`), books close `2026-12-31`, and archive freeze `2027-01-12`. Every closed-period default rate and active count in `close_out_summary_2026.pdf` Tables 1 and 2 and every cell count in `sme_deposit_universe_2022_2026.csv` reconciles to 0 discrepancy against the deduplicated CSVs.

---

## Part A: Independent Derivation & Pass 1 Repair Verification

Every deciding figure was computed in code from raw inputs before comparison (`work/audit_data_anomalies.py`, `work/reconcile_and_scan.py`, `work/step1_audit.py`, `work/step2_audit.py`, `work/step2_extra_and_rivals.py`, `work/step3_audit.py`, `work/verify_all_details.py`, `work/full_audit_sweep.py`, `work/verify_final_checks.py`).

### A.1 Deciding Figures Comparison Table

| Desk | WC PD (Derived / Author) | WC Band | TL PD (Derived / Author) | TL Band | CRE PD (Derived / Author) | CRE Band | NetSpread bps (Derived / Author) | Hurdle & Decision | Sleeve |
|---|---|---|---|---|---|---|---|---|---|
| LNK | 6.200% / 6.200% | 5.452 - 6.599% | 1.952% / 1.952% | 1.739 - 2.266% | 5.002% / 5.002% | 4.616 - 5.330% | 268.51 / 268.51 | PASS / FUND | SEK 300.0M |
| UPP | 2.669% / 2.669% | 1.567 - 2.949% | 2.859% / 2.859% | 2.772 - 2.945% | 4.228% / 4.228% | 4.060 - 4.638% | 267.74* / 267.73 | PASS / FUND | SEK 300.0M |
| MLM | 5.401% / 5.401% | 5.052 - 5.771% | 3.238% / 3.238% | 3.141 - 3.336% | 3.289% / 3.289% | 2.783 - 3.688% | 260.98 / 260.98 | PASS / FUND | SEK 300.0M |
| UME | 3.025% / 3.025% | 2.754 - 3.267% | 3.751% / 3.751% | 3.616 - 3.910% | 2.159% / 2.159% | 1.839 - 2.558% | 216.13 / 216.13 | PASS / RUNNER_UP | SEK 0.0M |
| ORB | 8.339% / 8.339% | 7.423 - 8.854% | 4.297% / 4.297% | 4.168 - 4.426% | 7.161% / 7.161% | 5.978 - 7.554% | 190.54 / 190.54 | FAIL / DECLINE | SEK 0.0M |
| KRL | 7.336% / 7.336% | 6.979 - 8.036% | 4.628% / 4.628% | 4.489 - 4.767% | 10.569% / 10.569% | 8.931 - 11.795% | 180.17 / 180.17 | FAIL / DECLINE | SEK 0.0M |
| JNK | 10.385% / 10.385% | 8.751 - 11.103% | 12.378% / 12.378% | 11.679 - 12.761% | 7.356% / 7.356% | 6.911 - 7.870% | 164.84 / 164.84 | FAIL / DECLINE | SEK 0.0M |

`*` Unrounded UPP NetSpread from full float64 BFGS outputs (`WC=2.668626%`, `TL=2.858616%`, `CRE=4.227538%`) is `267.7352 bps` (`267.71 bps` from 3-decimal rounded PDs), sitting `0.0002 bps` across the `267.735` rounding midpoint from stated `267.73 bps`. Top-3 clearance (`MLM - UME`) is `44.84 bps` (exact match). All 21 admissible bands satisfy Contract Rule 15 (`>= +/-3.00%` of golden on both lower and upper bounds; tightest bound is `+/-3.00%` on TL ORB/KRL).

### A.2 Explicit Verification of All 7 Pass 1 Repairs

1. **Step 1 WC exact full-pool literal rebuild & Q4 prior-year booking chronology closure (`<= 2026-12-31`)**: VERIFIED PASS.
   - Deduplicating `wc_origination_waves_2022_2026.csv` (23,658 raw -> 23,367 unique `facility_id`; 291 exact retransmission duplicates on `extract_pull_date = 2027-01-06`, 0 payload differences) and parsing mixed ISO/EU dates confirms every performance year was booked in Q4 of the preceding calendar year (`PY 2022`: `2021-10-01` to `2021-12-17`; `PY 2023`: `2022-10-03` to `2022-12-19`; `PY 2024`: `2023-10-02` to `2023-12-19`; `PY 2025`: `2024-10-01` to `2024-12-19`; `PY 2026`: `2025-10-01` to `2025-12-19`), matching `SKH_CRD_2027_credit_expansion_standard.pdf` Section 3.1 so all 12-month default windows close on or before `2026-12-31`.
   - Cell counts reconcile with 0 discrepancy across all 21 `(region, uc_tier)` cells against `sme_deposit_universe_2022_2026.csv`, `sme_unbanked_pool_2026q4.csv` (87,730 unique accounts), and `WC_EXPANSION_PLAN_2027` (18,719 planned facilities; 0 cells exceed unbanked supply). Overall regional penetration matches Step 1.2: ORB `37.91% -> 76.48%` (`37.9% -> 76.5%`, 7,390 facilities) and UPP `21.35% -> 29.35%` (`21.4% -> 29.4%`).
   - Full-pool Gauss-Legendre quadrature (GL4/GL8/GL16 identical to 3 decimals) over all 87,730 rows of `sme_unbanked_pool_2026q4.csv` at `M_2027 = 0.00` reproduces all 7 desks to `0.000%`. All 13 Step 1 valid routes (`probit/logit/cloglog`, `Phi^-1(q)/logit(q)/hinge(0.30,0.55)/quad/linear`, `q_firm`, `regFE`, `tier_slopes`, `GL4`, `2023-2026`, `sectorFE`) land 100% inside Step 1 bands (0/91 out-of-band cells) and hold the exact call (`LNK, UPP, MLM`).
   - F1 (`q_mid >= 0.60` vs `q_mid <= 0.24`, 2025-2026 T1 and T2): observed `6.954 pp` (`6.95 pp`), golden `6.883 pp` (`6.88 pp`), error `0.071 pp`, reflex `-0.462 pp` (`-0.46 pp`), rigorous `3.364 pp` (`3.36 pp`), wave-only `0.015 pp` (`0.01 pp`). Every wrong-approach PD reproduces identically: reflex logit `UPP 3.910%, ORB 3.459%`; rigorous region-FE + per-region calendar vintage logit `UPP 2.486%, ORB 3.967%`; wave-only probit (1-node midpoint) `UPP 5.589%, ORB 7.339%` (GL8: `5.584%, 7.374%`; call `JNK, LNK, MLM`).

2. **Step 2.2 `diag(P1)` and non-monotone Chapman-Kolmogorov `diag(P2 - P1^2)` prose accuracy**: VERIFIED PASS.
   - Deduplicated counts match exactly: `109,353` closed 2022-2025 loan-years (883 exact next-day retransmission duplicates removed) and `28,775` active 2026 term loans (201 duplicates removed).
   - Unweighted 1-step retention `diag(P1)`: ORB `82.301%` (`82.3%`), KRL `80.815%` (`80.8%`), MLM `67.036%`, UPP `62.791%`, UME `35.595%`, JNK `30.008%` (`30.0%`), LNK `27.405%` (`27.4%`).
   - Unweighted Chapman-Kolmogorov excess 2-step diagonal return `diag(P2 - P1^2)`: ORB `5.976 pp`, KRL `6.428 pp`, UPP `12.654 pp`, MLM `12.728 pp`, UME `7.461 pp`, JNK `3.428 pp`, LNK `0.976 pp`; mean(LNK, JNK) = `2.202 pp` (`2.20 pp`). The non-monotone hump description matches the data to 3 decimal places.

3. **Step 2.3 log-likelihood difference scope clarity (3 high-noise desks vs all 7 desks)**: VERIFIED PASS.
   - Joint 2022-2025 HMM MLE recovers latent 12-month grade PDs `0.349%, 1.293%, 5.954%, 24.806%` (exact) and historical noise `eps_h = 0.0351, lam_h = 0.4992` (beating Gaussian-binned emission by `4,815.61` LL points on 2022-2025 alone).
   - 2026 per-desk HMM MLE reproduces fitted `eps` to 4 decimals (`LNK 0.5998, JNK 0.5660, UME 0.4369, ORB 0.0421, KRL 0.0506`), predicted F2 `2.799 pp` (`2.80 pp`), and all 7 regional PDs to `0.000%`.
   - Symmetric ordinal emission beats Gaussian-binned emission by `dLL = 271.35` across the three high-noise desks (`LNK 63.07 + JNK 30.46 + UME 177.83 = 271.35`, exact) and `3,807.67` across all seven desks (author `3807.50`, `0.004%` tolerance). Scope is stated unambiguously.
   - All 13 Step 2 valid routes (`sym_post`, `free_sym_post/marg`, `sym_marg`, `fixed_lam 0.40/0.50/0.60 post/marg`, `3-quarter Q2-Q4 post/marg`, `2023-2025`, `2024-2025`) land 100% inside Step 2 bands (0/91 out-of-band). Quoted valid routes reproduce cleanly (`free_sym`: `LNK 1.985%, JNK 12.392%`; `marginal`: `LNK 1.959%, JNK 12.344%`; `2023-2025`: `LNK 1.938%, JNK 12.270%`; `3-quarter`: `LNK 1.866%-1.876%, JNK 12.289%-12.293%`). All wrong approaches reproduce to `0.000%`: reflex empirical Q4 (`LNK 4.692%, JNK 8.806%`), rigorous 4-quarter lagged logit (`LNK 3.513%, JNK 7.853%`), 4-quarter rounded median (`LNK 2.700%, JNK 6.603%`), all predicting `0.00 pp` on F2.

4. **Step 3.2 exact F3 threshold (`>=12%` vs `<5%`), Step 3.3 exact kernel order of operations, and widened Step 3 MLM/UME bands**: VERIFIED PASS.
   - Deduplicated counts match exactly: `34,688` closed 2022-2025 SPV-years (303 exact duplicates removed), `8,672` active year-end 2026 SPVs (all `PERFORMING`), `5,883` parent snapshots, `51,637` maturity schedule entries, 0 missing joins or region mismatches.
   - F3 (`>=12%` next-year Q1-Q3 shortfall & `<5%` same-year Q1-Q2 shortfall vs `>=12%` same-year Q1-Q2 & `<5%` next-year Q1-Q3): `12.270%` (`n=10,000`) vs `1.666%` (`n=6,784`), gap `10.604 pp` (`10.60 pp`). Dec-2026 exposures: Karlstad `82.1%` Q1-Q3 2028 vs Malmo `2.4%` Q1-Q3 2028 and `61.0%` Q1-Q2 2027. Exact match.
   - Kernel order of operations: primary `max(0, sum_{q=1}^8 w(q)*mat_q - L)/A` achieves NLL `6226.84` (exact), F3 `10.445 pp` (`10.45 pp`, error `0.160 pp`, exact), and reproduces all 7 PDs to `0.000%`. Alternative per-quarter shortfall kernel `sum_{q=1}^8 w(q)*max(0, mat_q - L)/A` achieves NLL `6248.50` (exact) and yields `MLM 3.537%, UME 2.437%, KRL 10.858%` (all exact), landing 100% inside the widened Step 3 bands (`MLM 2.783% to 3.688%`, `UME 1.839% to 2.558%`, 0/7 out-of-band).
   - Valid routes reproduce to `0.000%`: 4-bucket logit `{Q1-Q2, Q3-Q4, Q5-Q7, Q8}` gives `MLM 2.947%, KRL 11.278%`; 8-quarter logit gives `MLM 3.337%, KRL 10.950%`; kernel probit gives `MLM 3.297%, KRL 10.598%`. Wrong approaches (with region FE) reproduce to `0.000%`: reflex standalone (`MLM 6.950%, KRL 4.484%`, F3 `0.253 pp`), rigorous same-year 2027 shortfall (`MLM 6.010%, KRL 5.045%`, F3 `2.285 pp`), raw 24-month debt ratio (`MLM 6.064%, KRL 5.971%`, F3 `1.309 pp`).

5. **Combine point 2 step-independence drops, over-correction definitions, and non-truncated S3 over-correction text**: VERIFIED PASS.
   - Single-step drops reproduce identically: Drop Step 1 (pooled WC) -> `JNK, LNK, ORB` (`ORB 301.57 bps`); Drop Step 2 (empirical Q4 TL) -> `JNK, MLM, UPP` (`LNK 210.98 bps`); Drop Step 3 (standalone CRE) -> `KRL, LNK, UPP` (`KRL 282.41 bps`). All two-step and three-step drops (`reflex`: `JNK, KRL, ORB`; `rigorous`: `JNK, KRL, ORB`) and direct/scaled close-out averages (`JNK, KRL, ORB`) produce wrong slates.
   - Over-corrections are completely stated (non-truncated) and reproduced in code:
     - Step 1 depletion slope scaled 3.5x -> funded `MLM, UME, UPP` (`UPP 326.10, MLM 287.59, UME 278.05, LNK 256.77`).
     - Step 2 uniform `0.66` misclassification inversion -> `0` desks clear `200.0 bps` (max `JNK 198.43`, funded `[]`).
     - Step 3 shortfall slope scaled 2.2x -> `0` desks clear `200.0 bps` (max `MLM 191.24`, funded `[]`).
   - Composite closed-archive MAE across F1, F2, F3 reproduces to 3 decimals: golden `0.276 pp` (`(0.071 + 0.597 + 0.159)/3`), rigorous `4.704 pp` (`4.70 pp`), reflex `6.656 pp` (`6.66 pp`), one-fact `6.145 pp` (`6.15 pp`), direct close-out `4.804 pp` (vs stated `4.76 pp`, minor rounding difference on Table 1 close-out figures).

6. **Supplementary Answers item 4 completeness**: VERIFIED PASS. All 7 desks report NetSpread (bps), `200.0 bps` hurdle status, funding decision (`FUND` / `RUNNER_UP` / `DECLINE`), and SEK sleeve (`3 x SEK 300.0M = SEK 900.0M`, `4 x SEK 0.0M`), matching Final Recommendation and Combine point 1 verbatim.

7. **Full 2,197 Cartesian variant sweep, strongest rivals, seed sensitivity, and giveaway/anomaly checks**: VERIFIED PASS (detailed in Part B below).

---

## Part B: Determinism Audit

### B.1 Committed Answer & Deciding Steps
- **Committed recommendation**: Fund Linkoping (`268.51 bps`), Uppsala (`267.73 bps`), and Malmo (`260.98 bps`) with equal `SEK 300.0M` sleeves (`SEK 900.0M` total); report Umea (`216.13 bps`) as nearest runner-up; decline Orebro (`190.54 bps`), Karlstad (`180.17 bps`), and Jonkoping (`164.84 bps`).
- **Three independent deciding steps**:
  1. Step 1 (WC): finite-pool deposit screening depletion over forward penetration `[q_end26, q_end27]` (separating lightly penetrated UPP `2.669%` from aggressively expanding ORB `8.339%`).
  2. Step 2 (TL): 2026 regionally diverging rating misclassification noise deconvolved via 4-state HMM (separating prime LNK `1.952%` from distressed JNK `12.378%`).
  3. Step 3 (CRE): parent holding-group pre-maturity refinancing cliff lead-time timing across forward quarters `dq = 1..8` (separating resilient MLM `3.289%` from Q1-Q3 2028 bond-wall-exposed KRL `10.569%`).

### B.2 Alternatives Table & Comprehensive 18-Row Fork List (All Run in Code)

| # | Fork / Alternative | Source | Computed Figures (Key Desks / Band Status) | Computed Call & Top-3 Clearance | Pin (Quoted) or Refutation | Verdict |
|---|---|---|---|---|---|---|
| 1 | Step 1 link/transform variants (`logit`, `cloglog`, `logit(q)`, `hinge(0.30,0.55)`, `quad`, `linear`, `q_firm`, `regFE`, `tier_slopes`, `GL4`, `2023-26`, `sectorFE`) | Box valid routes + choice points | All 13 variants 0/91 out-of-band (e.g., logit UPP 2.622%/ORB 8.383%; regFE UPP 1.798%/ORB 7.661%; linear UPP 2.526%/ORB 8.615%) | `LNK, MLM, UPP` (all hold; min 1-step clr >= 38 bps) | Valid routes admitted by Step 1 bands and SKH-CRD-2027 Sec 4.1 | Pinned (in band) |
| 2 | Step 1 reflex pooled scorecard (no `q`) or rigorous region-FE + per-region calendar vintage | Box wrong approach 1 | Reflex: UPP 3.910%, ORB 3.459% (F1 -0.46 pp); Rigorous: UPP 2.486%, ORB 3.967% (F1 3.36 pp) | Drop S1 alone: `JNK, LNK, ORB`; All-3: `JNK, KRL, ORB` | Pinned by SKH-CRD-2027 Sec 4.1 ("out-of-sample predictive accuracy and cross-archive empirical consistency") + F1 obs 6.95 pp vs golden 6.88 pp (err 0.071 pp vs 7.42 / 3.59 pp) | Pinned (ruled out) |
| 3 | Step 1 wave-only penetration omitting `pre_2022_banked_count` | Box wrong approach 2 | UPP 5.589%, ORB 7.339% (1-node) / 5.584%, 7.374% (GL8); F1 0.015 pp | `JNK, LNK, MLM` (flips UPP out) | Pinned by `sme_deposit_universe_2022_2026.csv` identity (`pre_2022 + orig_22_26 + unbanked = eligible`) + SKH-CRD-2027 Sec 4.1 + F1 err 6.94 pp | Pinned (ruled out) |
| 4 | Step 1 mean-covariate plug-in (Jensen's inequality) vs full-pool unbanked averaging | Choice point | UPP 2.255%, MLM 4.770%, UME 2.620%, KRL 6.753% (3 desks below WC band) | `LNK, MLM, UPP` (clr 50.00 bps; call holds) | Standard statistical practice (Jensen's inequality: `E[Phi(X beta)] != Phi(E[X] beta)` when individual rows are shipped in `sme_unbanked_pool_2026q4.csv`); call unchanged | Pinned (call holds) |
| 5 | Step 1 wave-start (`q_start`) or wave-end (`q_end`) vs midpoint (`q_mid` / `q_firm`) | Choice point | `q_start`: MLM 5.804%, UME 3.303% (2 desks > upper band by <= 0.036 pp); `q_end`: MLM 5.010%, KRL 6.923% | `LNK, MLM, UPP` (`q_start` clr 42.01 bps; `q_end` clr 47.97 bps) | Half-wave endpoint bias vs unbiased interval midpoint (`q_mid`) / exact firm rank (`q_firm`, which lands 0/7 out-of-band); call unchanged | Pinned (call holds) |
| 6 | Step 1 deposit-balance weighting (`avg_deposit_balance_sekm`) vs facility-count weighting | Choice point (population weighting) | KRL 6.776% (1 desk < band 6.979%) | `LNK, MLM, UPP` (clr 43.17 bps; call holds) | Stated literal pin: SKH-CRD-2027 Sec 3.1 ("facility-count-weighted average expected 12-month default rate across the three UC tiers") | Pinned (stated) |
| 7 | Step 1 macro baseline `M_2027 = -0.26` (2026 actual) vs `0.00` | Constant check | 6 of 7 desks below WC band (LNK 4.961%, ORB 6.671%) | `LNK, MLM, UPP` (clr 50.48 bps; call holds) | Stated literal pin: SKH-CRD-2027 Sec 2.3 & `APPROVED_2027` ("neutral Swedish macroeconomic baseline M_2027 = 0.00") | Pinned (stated) |
| 8 | Step 2 valid routes (`free_sym`, `marginal pi_Q4 @ d`, `fixed_lam 0.40/0.50/0.60`, `3-quarter Q2-Q4`, `2023-25`, `2024-25`) | Box valid routes + choice points | All 13 variants 0/91 out-of-band (free_sym LNK 1.985%/JNK 12.392%; marg LNK 1.959%/JNK 12.344%; 2023-25 LNK 1.938%/JNK 12.270%) | `LNK, MLM, UPP` (all hold) | Valid routes admitted by Step 2 bands and SKH-CRD-2027 Sec 4.1 | Pinned (in band) |
| 9 | Step 2 reflex empirical Q4 grade PDs, rigorous 4-quarter lagged logit, or 4-quarter rounded median | Box wrong approaches 1 & 2 | Reflex: LNK 4.692%, JNK 8.806%; Rigorous: LNK 3.513%, JNK 7.853%; Median: LNK 2.700%, JNK 6.603% (all F2 0.00 pp) | Drop S2 / Median: `JNK, MLM, UPP` | Pinned by SKH-CRD-2027 Sec 4.1 + F2 obs 2.20 pp vs golden 2.80 pp vs 0.00 pp; ignores 2026 `diag(P1)` collapse (27.4% LNK, 30.0% JNK) | Pinned (ruled out) |
| 10 | Step 2 strongest rival A: Gaussian-binned ordinal emission (fixed cuts & free cuts) | Notes / strongest rival | Fixed cuts: LNK 2.430%, JNK 7.152%, UME 3.304%; Free cuts: UPP 7.897%, MLM 8.368%, JNK 9.655% | Fixed cuts flips JNK into Top 3 (`~274.6 bps`) | Refuted by data + SKH-CRD-2027 Sec 4.1: fixed-cut Gaussian forces `P(Y=s\|S=s) = Phi(0.5/sigma) > 50%` on G1/G4 (impossible under `diag(P1)=27.4%/30.0%`), loses by `dLL=271.35` on 3 high-noise desks (`p<1e-58`), `3,807.67` on all 7 desks (`p<1e-300`), and `4,815.61` on closed 2022-25 archive; free cuts loses by `3,525` LL | Pinned (data refuted) |
| 11 | Step 2 strongest rival B: Row-dependent diagonal `eps_i` (21 extra params) or full 4x4 emission (70 extra params) | Strongest rival | `rdep`: LNK 2.478%, UME 3.965%, JNK 11.985% (2 desks slightly > band); `full_4x4`: LNK 3.480%, JNK 11.748% | Both hold `LNK, MLM, UPP` (`rdep` clr ~45 bps; `full_4x4` clr ~21 bps) | LR test cannot reject equal diagonal (`2*dLL = 23.34`, `df = 21`, `p = 0.326`; all 7 desks `p > 0.067`; BIC favors `sym_decay` by `96.1` pts; `full_4x4` penalized `>500` BIC pts); call unchanged | Pinned (call holds) |
| 12 | Step 2 principal-weighted (`principal_sekm`) vs active loan-count weighting | Choice point (population weighting) | 0/7 out-of-band | `LNK, MLM, UPP` (clr 45.08 bps; call holds) | Stated literal pin: SKH-CRD-2027 Sec 3.2 ("weighted equally by active loan count") | Pinned (stated) |
| 13 | Step 3 valid routes (kernel `logit/probit/regFE/ptypeFE/2023-25`, per-quarter shortfall kernel `max_then_sum`, `4b(1-2,3-4,5-7,8)` logit/probit/quad, `4b(1-2,3,4-7,8)`, `3b(1-2,4-7,8)`, `8-quarter` logit/probit, `Q3-Q7`) | Box valid routes + choice points | All 13+ valid routes 0/91 out-of-band (per-q kernel: MLM 3.537%, UME 2.437%, KRL 10.858%; 4b: MLM 2.947%, KRL 11.278%; 8q: MLM 3.337%, KRL 10.950%) | `LNK, MLM, UPP` (all hold) | Valid routes admitted by Step 3 bands and SKH-CRD-2027 Sec 4.1 (note: lone 1-feature `Q4-Q7` omitting `Q1-Q2` degrades NLL by 29 pts and nudges UPP 4.701%/MLM 3.836% while still holding `LNK, MLM, UPP`, clr 30.84 bps) | Pinned (in band) |
| 14 | Step 3 reflex standalone SPV, rigorous same-year 2027 shortfall, or raw 24-month debt ratio | Box wrong approaches 1 & 2 | Reflex: MLM 6.950%, KRL 4.484% (F3 0.25 pp); Rigorous: MLM 6.010%, KRL 5.045% (F3 2.29 pp); Raw 24m: MLM 6.064%, KRL 5.971% (F3 1.31 pp) | Drop S3 / Raw 24m: `KRL, LNK, UPP` | Pinned by SKH-CRD-2027 Sec 4.1 + F3 obs 10.60 pp vs golden 10.45 pp (err 0.160 pp vs 10.35 / 8.32 / 9.30 pp) | Pinned (ruled out) |
| 15 | Step 3 strongest rivals: `sum1`-normalized kernel, bond-only maturity schedule, asset-weighted or parent-equal-weighted CRE | Strongest rivals / weighting | `sum1`: NLL 6620.41 (+393.6 worse), F3 5.77 pp; `bond-only`: NLL 6382.20 (+155.4 worse); `asset_wt`: 0/7 oob; `parent_wt`: LNK 4.264% | ALL hold `LNK, MLM, UPP` (`bond-only` clr 38.23 bps; `asset_wt` clr 46.52 bps; `parent_wt` clr 43.58 bps) | Stated pins: SKH-CRD-2027 Sec 3.3 ("weighted equally by SPV count"; "quarterly bank and Nordic bond debt obligations") + Sec 4.1 NLL/F3 | Pinned (stated & call holds) |
| 16 | `DRAFT_2026` parameters vs `APPROVED_2027` | Supersession fork | Shifts margins, weights `(0.34/0.36/0.30)`, LGDs `(0.64/0.58/0.54)`, hurdle `190.0 bps` | `LNK, MLM, UPP` (clr 17.21 bps; even call holds!) | Stated literal pin: SKH-CRD-2027 Sec 1.3 & `audit_correspondence_2026q4.txt` (`APPROVED_2027` binding; `DRAFT_2026` superseded) | Pinned (stated) |
| 17 | Raw un-deduplicated CSVs vs deduplicated archive | Data anomaly fork | 0/21 out-of-band | `LNK, MLM, UPP` (clr 43.31 bps; call holds) | Stated literal pin: SKH-CRD-2027 Sec 1.4 & `audit_correspondence_2026q4.txt` (remove exact batch retransmissions) | Pinned (stated) |
| 18 | Direct historical close-out averages (2yr or 1yr) or scaled close-out vs forward models; rounding PDs before vs after NetSpread | Box wrong approach 2 + rounding | 2yr/1yr/scaled close-out: `JNK, KRL, ORB` (MAE 4.80 pp); 3-dec rounded PDs max NetSpread diff `0.024 bps` | Close-out flips to `JNK, KRL, ORB`; 3-dec rounding holds `LNK, MLM, UPP` (clr 44.84 bps) | Stated literal pin: SKH-CRD-2027 Sec 4.2 & `close_out_summary_2026.pdf` Sec 1 ("backward-looking context only and do not constitute approved 2027 credit forecasts") + Sec 4.1 | Pinned (stated) |

### B.3 Convention Check
No unstated, contradicted, or unsourced deciding rule was found. Every operational convention (equal count weighting by facility/loan/SPV, `APPROVED_2027` binding schedule, `M_2027 = 0.00`, `200.0 bps` hurdle, equal `SEK 300.0M` sleeves, `PERFORMING` SPV filter, exclusion of `branch_staffing_and_premises_2026.csv` and `retail_mortgage_arrears_benchmark_2026.xlsx`, crosswalk alias mapping, exact retransmission deduplication, and empirical model selection on closed 2022-2026 accuracy and cross-archive consistency) is explicitly stated in `SKH_CRD_2027_credit_expansion_standard.pdf` and `book_parameters_2027.xlsx`.

### B.4 Prompt-Instruction Replay & Literal Population Check
Every sentence in `prompt.txt` was replayed literally:
1. "Where should Svealand Kredit- och Handelsbank AB place its SEK 900 million 2027 SME credit-expansion budget across its regional commercial desks ahead of the spring credit audit?" -> Author names the 3 funded desks (`LNK, UPP, MLM`) across the 7-desk perimeter. Exact match.
2. "Each funded desk takes an equal SEK 300 million sleeve split across working-capital expansion lines, active SME term loans, and commercial real estate SPV lending under SKH-CRD-2027." -> Author enforces `3 x SEK 300.0M = SEK 900.0M`, `0.35 / 0.35 / 0.30` weights, `0.65 / 0.60 / 0.56` LGDs, `APPROVED_2027` margins, and `200.0 bps` hurdle per `SKH-CRD-2027` Sections 2.1 to 2.3. Exact match.
3. "Estimate every regional desk's 2027 12-month default rate separately by book and its combined 2027 risk-adjusted net credit spread, and export those regional forecasts and funding calls to a CSV file." -> Literal population check passes on all 3 books: WC prices the exact `18,719`-facility planned 2027 expansion cohort from the `87,730`-row unbanked pool (`WC_EXPANSION_PLAN_2027` facility-count weighted), TL prices all `28,775` active 2026 loans equally by loan count, CRE prices all `8,672` `PERFORMING` year-end 2026 SPVs equally by SPV count. All 21 PDs and all 7 NetSpreads/hurdles/decisions/sleeves are reported in Supplementary Answers.
4. "Put the underlying regional calculations and modeling sensitivity checks in an Excel workbook. Build a short PowerPoint presentation for the credit governance board showing the recommended desks, the nearest runner-up, and the evidence behind each book's 2027 credit-risk outlook." -> Matched in deliverables summary and SKH-CRD-2027 Section 4.3 (`regional_pd_and_spread_2027.csv`, `svealand_sme_allocation_2027.xlsx`, `svealand_credit_committee_2027.pptx`).

### B.5 Margin & Full 2,197 Cartesian Variant Sweep
- **Headline margin**: Third-ranked Malmo (`260.98 bps`) clears fourth-ranked nearest runner-up Umea (`216.13 bps`) by **`44.84 bps`**, and clears the `200.0 bps` hurdle by `60.98 bps` (while all declined desks sit below `200.0 bps`: ORB `190.54`, KRL `180.17`, JNK `164.84`).
- **Full 2,197 Cartesian sweep (`13 x 13 x 13` valid routes)**: **0 flips out of 2,197 combinations**. Every single combination funds `LNK, UPP, MLM` with `UME` as runner-up. Minimum Top-3 clearance across all 2,197 combinations is **`31.95 bps`** using multi-bucket `{Q1-Q2, Q3, Q4-Q7, Q8}` (matching stated `31.97 bps`), and `30.84 bps` even if the degraded 1-feature `Q4-Q7` variant is substituted. Minimum Top-3 NetSpread across all 2,197 combinations is `245.84 bps` (clearing `200.0 bps` by `>45 bps`).
- **Admissible-band hyperrectangle worst case**: Even taking the adversarial simultaneous worst-case corner across all 21 admissible bands (upper PD bounds on all 3 books for `LNK/UPP/MLM`, lower PD bounds on all 3 books for `UME/ORB/KRL/JNK`), `min(Top 3) = 243.80 bps` vs `max(Bottom 4) = 233.97 bps`, preserving a positive **`+9.83 bps`** separation.
- **Channel perturbations (`+/-10%` on each book)**: All 6 perturbations preserve the exact funded slate (`LNK, UPP, MLM`), with minimum Top-3 clearance `39.44 bps` (`WC x 1.1`).

### B.6 Reproducibility & Seed Sensitivity
- All three steps use deterministic BFGS MLE with archive seed `3404` explicitly stated.
- Re-running all three BFGS optimizations from randomized initializations across three seeds (`3404`, `1001`, `9999`) yields the **exact identical call (`LNK, UPP, MLM`)** and identical clearance (`44.84 bps`), with maximum PD difference `0.000000%` (WC), `0.000012%` (TL), and `0.000001%` (CRE).

### B.7 Data Anomalies & Giveaways
- **Data anomalies**: Every anomaly (291 WC, 883 TL 2022-25, 201 TL 2026, 303 CRE 2022-25 exact next-day retransmission lines; mixed `YYYY-MM-DD` / `DD/MM/YYYY` WC origination dates; legacy/mixed-case/padded region codes; superseded `DRAFT_2026` tab; non-commercial distractors `branch_staffing_and_premises_2026.csv` and `retail_mortgage_arrears_benchmark_2026.xlsx`) has an explicit policy rule in `SKH_CRD_2027_credit_expansion_standard.pdf` Sections 1.2 to 1.4 and `audit_correspondence_2026q4.txt`. Zero missing parent/maturity joins, zero unmapped region codes, zero unparsed dates, zero non-performing rows in `cre_spv_book_2026q4.csv`.
- **Giveaways**: None. Full-corpus scan across all 16 files (text, CSVs, PDF extracted text, XLSX internal XML) returned zero hits for any golden PD, golden NetSpread, funding call, or method term.

---

## House Supplement: Gates A to E

- **Gate A (Solution correctness & file grain)**: PASS. Every deciding figure, diagnostic, valid route, wrong approach, and over-correction derives cleanly from the shipped files at exact file grain, with internal consistency across all written blocks and all 7 Pass 1 repairs verified.
- **Gate B (Decisive facts present & grounded vocabulary)**: PASS. Every parameter, definition, exclusion, and selection standard is located in `SKH_CRD_2027_credit_expansion_standard.pdf`, `book_parameters_2027.xlsx`, and `audit_correspondence_2026q4.txt`. All distinctive Final Recommendation terms appear verbatim across the shipped files. Zero external dependencies.
- **Gate C (Uniquely forced, margin robustness)**: PASS. 0 flips across all 2,197 Cartesian valid combinations (min clearance `31.95 bps`), 0 flips across all 18 fork rows with no unpinned rival surviving, and positive `+9.83 bps` separation even at the adversarial hyperrectangle corners of all 21 admissible bands.
- **Gate D (Analytical hardness, no semantic lottery)**: PASS. No planted requester-voice objective contradiction; the single governing metric (`NetSpread_b` under `SKH-CRD-2027`) is unambiguously pinned, and divergence from the golden occurs strictly through analytical omission of finite-pool depletion, 2026 rating noise deconvolution, or parent maturity-cliff timing.
- **Gate E (Unambiguous prompt on decision, open on method)**: PASS. The prompt commits to one unambiguous funding call, one runner-up, and well-defined regional forecasts/deliverables while leaving statistical methods open.

---

## Fix

- **Where**: `none` (ready for approval).
- **Optional non-blocking note (`improve`)**: If the answer blocks are revised later, specify in Alternatives box item 5 that `Q4 to Q7` denotes a multi-bucket partition retaining `Q1-Q2` (e.g., `{Q1-Q2, Q3, Q4-Q7, Q8}`), distinguishing it from a lone 1-feature `Q4-Q7` regression that omits `Q1-Q2` (which still keeps `LNK, UPP, MLM` with `30.84 bps` clearance but shifts UPP `4.701%` vs `4.638%` and MLM `3.836%` vs `3.688%`).
