# Holistic Audit v6 (Determinism Mode) - task39

- **Audit date**: 2026-12-11 (workspace created `2026-12-11T06:56:28`, isolated workspace `/tmp/holistic-task39-determinism-3lnmyzvi`)
- **Client text**: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (with Gates A to E of `guidelines/determinism_judge_system_prompt.md`)
- **Manifest digests (`manifest.json`)**:
  - `prompt.txt`: `94a36b5b50d3881878446e7fe6f0438f`
  - `target.zip`: `976965959aa3032ccef54affd5ffec10`
  - `submission.md`: `276f29d60925c1320354cc84e344c31a`
  - `input_files`: `15` (`prompt_rewritten: false`)

---

## Executive Verdict and Audit Summary

- **Verdict**: `DETERMINISTIC` (with `SOLUTION_WRONG` flagged on answer-block bands and Step-by-Step/Alternatives-box reproducibility; the main 8-tranche / EUR 200M funding call is uniquely forced across 560/560 multi-family combinations, while a stronger out-of-time Channel 2 rival moves 4 to 6 graded Channel 2 figures outside the currently stated bands and must be settled in `submission.md` before platform runs)
- **Disposition**: `FIX_NOW` (answer-block edits in `submission.md` only; zero changes required to `prompt.txt` or `inputs/`)
- **correctness**: `minor_issues` (all 7 Channel 1 and all 7 Channel 3 golden figures reproduce to 0.00 EUR M; the 8-tranche / EUR 200M call reproduces identically; however, Channel 2 Step-by-Step omits the exact regression covariates and drop-intercept/drop-mean-reversion forecast rule, leaving a 0.00 to 0.24 EUR M gap under the closest reconstructed formula, and several secondary diagnostic/shortcut/alternative figures in Step-by-Step and the Alternatives box do not match verbatim)
- **figures_checked**: 35 primary graded figures (21 channel-book outflows, 7 regional totals, 7 regional standby tranche counts + bank-wide 8-tranche / EUR 200M total), plus 24 methodological forks, 560 Cartesian combinations, 6 input-forcing perturbations, 9 shortcut/drop-step tranche vectors, 3 falsification checks (F1, F2, F3), and all 6 valid-route blocks in the Alternatives box
- **mismatches**:
  1. Channel 2 strongest rival (full conditional state-space forecast from `corp_balance_sheet_dec2026.csv`, keeping estimated core mean reversion `-g*(C_{t-1} - C_bar)` and the fitted RCF baseline intercept `c0` or `rate ~ 1 + S`) beats the author's drop-MR forecast rule on every 2025-2026 out-of-time metric (4-week stress MAE `1.1563` / `1.2184` vs `2.1534` EUR M; 1-step calm-week MAE `0.3904` vs `0.7902` EUR M), keeps the exact 8-tranche / EUR 200M call, yet falls outside the author's stated Channel 2 bands on 4 of 7 books (`EHV`, `ARN`, `GRO`, `MST` under `dU ~ 1 + S*H`) or 6 of 7 books (`EHV`, `ARN`, `GRO`, `MST`, `RTM`, `ZWO` under `dU/H ~ 1 + S`).
  2. Channel 1 tight band misses on author-listed valid routes: unregularized Sparse Granger OLS lags 1-5/1-6 (`MST-LIMB` 27.34-27.42 vs 27.33, `RTM-RIJN` 25.48 vs 25.45, `ZWO-OVER` 17.15-17.29 vs 17.13) and Huber lags 1-5 (`UTR-MIDD` 23.79 vs 23.77, `RTM-RIJN` 25.47 vs 25.45).
  3. Channel 3 EUR-weighted recency logit: exit-principal weighting yields `MST-LIMB 48.18, RTM-RIJN 24.72` (0.03 above band `24.69`), not the box's claimed `48.83 and 23.43`.
  4. Secondary Step-by-Step / Alternatives-box figures: Ch1 `own-pod ARX R^2 = 0.549 to 0.722` is actually **book-level** R^2 (`0.5487-0.7218`; pod-level is `0.2253-0.6126`) and `min coupled lag-3 Granger t = 8.69` mixes pod-level (`GRO-NOOR MUNI_CORP`) with book-level (`9.06` bivariate, `11.62` joint; pod min is `4.25`); Ch1 pooled shortcut `RTM-RIJN` recomputes as `44.57-44.79` vs claimed `45.16`; Ch2 `FDL-6` recomputes `GRO-NOOR = 40.16-40.86` vs claimed `38.93`; Alternatives box "rigorous single-file pass" (`7tr [1,0,1,2,0,2,1]`) yields `GRO-NOOR = 62.29-65.22 < 75.0` (0 tranches, giving 5 or 6 tranches, not 7); F1/F2/F3 holdout window cutoffs are unstated (directionally verified by 3x-10x margins, exact 4-decimal numbers depend on the unstated window definition).
- **decision_reproduces**: `yes` (`8 standby EUR 25M HQLA tranches / EUR 200M total`, exact regional allocation `[EHV-BRAB: 2, ARN-GELD: 1, GRO-NOOR: 2, UTR-MIDD: 1, MST-LIMB: 1, RTM-RIJN: 1, ZWO-OVER: 0]`)
- **determinism**: `pinned` on the main 8-tranche / EUR 200M call (`0/560` flips); **must widen Channel 2 bands (and 5 tight edge bounds in Ch1/Ch3) in `submission.md`** so that an OOT-superior full state-space Channel 2 solver is not marked wrong on graded channel figures
- **unpinned_forks**: `0` call-flipping unpinned forks; `1` major figure-moving unpinned fork (Channel 2 full conditional state-space forecast retaining mean reversion `-g*(C-C_bar)` and RCF intercept vs author's stress-only projection dropping both: moves 4-6 Channel 2 figures outside current bands without flipping any tranche count; resolved by widening Channel 2 bands in `submission.md`)
- **giveaways**: `none` (verified across all 15 files including PDF text and XLSX XML)
- **Gates A to E**:
  - **Gate A (Correctness)**: `PARTIAL / FIX_NOW` (main call, all 7 Ch1 figures, all 7 Ch3 figures, and all 9 shortcut tranche vectors reproduce; Ch2 Step-by-Step omits the exact estimation covariates and forecast drop-MR/drop-intercept rule, and minor secondary figures mismatch as listed above)
  - **Gate B (Completeness & Groundedness)**: `PASS` (all governing parameters, reserves, caps, horizons, crosswalks, exclusions, and OOT validation rule are grounded in `ALCO_LCR_2027_liquidity_stress_standard.pdf` and `alco_liquidity_policy_2027.xlsx`; zero external dependencies; zero invented action vocabulary)
  - **Gate C (Uniquely Forced)**: `PASS on main call / FIX_NOW on Channel 2 & edge bands` (560/560 Cartesian combinations hold the exact 8-tranche / EUR 200M call with worst-case margin +3.92 EUR M; widening Channel 2 bands admits Route 2B while still excluding every wrong approach cleanly by 4 to 32 EUR M)
  - **Gate D (Analytical Hardness, Not Semantics)**: `PASS` (all three channels separate genuine dynamic/cross-file econometric structure from single-file shortcuts via OOT archive accuracy under Section 4.1, with zero semantic ambiguity in the objective)
  - **Gate E (Prompt Unambiguous on WHAT, Open on HOW)**: `PASS` (`prompt.txt` pins the decision, reporting grain, units, governing standard, and both deliverables without naming any estimation method)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. All four written answer fields (`Final recommendation`, `Supplementary questions`, `Step-by-step`, `Alternative answers / paths`) contain complete numerical commitments across all 7 regional books and all 3 channels.
2. **Inputs belong to this task**: PASS. All 15 files belong to Rijnveld Spaar- en Handelsbank N.V. (`ALCO-LCR-2027`), spanning the 7 Dutch regional books (`ARN-GELD`, `EHV-BRAB`, `GRO-NOOR`, `MST-LIMB`, `RTM-RIJN`, `UTR-MIDD`, `ZWO-OVER`), 6 wholesale desks, 6 corporate sectors, and 2022-2026 historical archives plus January 2027 severe-stress parameters (`pull_date`s in 2025-01-14 and 2027-01-04 to 2027-01-08, consistent with the January 2027 ALCO cycle).
3. **Data hygiene and cross-file reconciliation verified in Python**:
   - `REGIONAL_CROSSWALK` cleanly maps all 21 codes (7 canonical + 7 `NL-*-*` legacy + 7 `RSH-*` Core22 aliases) with 0 unmapped rows across every file.
   - Mixed `DD-MM-YYYY` and `YYYY-MM-DD` dates parse with 0 nulls.
   - Every `B02`/`P02` retransmission row is an **exact** value duplicate of a `B01`/`P01` row (0 value mismatches across all 5 archive CSVs):
     - `regional_sight_deposit_daily_2022_2026.csv`: 26,551 raw -> 26,250 unique (21 pods x 1,250 business days, 2022-02-28 to 2026-12-31).
     - `wholesale_anchor_sweeps_daily_2022_2026.csv`: 7,582 raw -> 7,500 unique (6 desks x 1,250 identical business days).
     - `corp_operational_accounts_legacy_2022_2024.csv` (EUR k -> EUR M, 156 wks) + `corp_operational_accounts_sap_2025_2026.csv` (EUR M, 104 wks, 0 date overlap): 10,920 unique book-sector-weeks -> 1,820 book-weeks (260 weeks x 7 books, 2022-01-07 to 2026-12-25).
     - `corp_rcf_utilisation_weekly_2022_2026.csv`: 1,843 raw -> 1,820 unique book-weeks (exact date match to corporate operational accounts; `max |diff(drawn) - gross_drawdown| = 0.000010`, `repayment_eur_m == 0`).
     - `corp_balance_sheet_dec2026.csv`: matches week 260 (`2026-12-25`) `operational_deposit_eur_m` and `rcf_drawn_eur_m` to 0.00000, with year-end facility renewals (`2026-12-31`) updating `rcf_committed_limit_eur_m` and `rcf_undrawn_headroom_eur_m` (`GRO-NOOR 24.0`, `UTR-MIDD 240.0`, `EHV-BRAB 48.0`, `ARN-GELD 48.0`, `MST-LIMB 45.0`, `RTM-RIJN 195.0`, `ZWO-OVER 165.0`).
     - `retail_term_lifecycle_events_2022_2026.csv`: 415,264 raw -> 413,962 unique events (all 1,302 `B02` rows match `B01` identically), reconciling against `retail_term_monthly_book_summary_2022_2026.csv` to `<= 0.000005` EUR M across all 5 event types and all 420 book-months.
     - `retail_term_active_book_dec2026.csv`: 2,932 unique contracts (`2026-12-31`), cleanly splitting into January 2027 maturing principal (`2027-01`) and unmatured principal (`> 2027-01`).
4. **Giveaways and Gate B vocabulary check**:
   - All distinctive action/entity terms in `Final recommendation` (`Rijnveld`, `ALCO-LCR-2027`, `standby`, `HQLA`, `tranche`, all 7 canonical book IDs) appear verbatim in `ALCO_LCR_2027_liquidity_stress_standard.pdf` and `alco_liquidity_policy_2027.xlsx`.
   - Zero occurrences of method terms (`Granger`, `Ridge`, `profile-OLS`, `log-recency`, `IRLS`, `draw-and-park`) or answer giveaways (`200 million`, `eight standby`, `8 tranches`, `0.1697`, `separate-file`) anywhere across all 15 files (PDF text, XLSX XML, CSVs).

---

## Part A: Solution Correctness (Derive, Then Compare)

### 1. Independent Derivation vs. Author's Method and Written Answer

Each channel was independently derived in Python from the raw files under `inputs/` before comparing to the author's written blocks:

- **Channel 1 (Sight Deposits)**: Independent derivation via unregularized pod-level OLS ARX(1) with wholesale desk lags 1-6 (`Indep_Pod_OLS_L1-6`) and book-level OLS lags 1-6 (`Book_OLS_L1-6`) matched the author's Ridge(0.5) pod-level ARX(1) lags 1-6 (`Golden_Pod_Ridge0.5_L1-6`) within `0.04-0.11` EUR M across all 7 books. Running the author's exact Ridge(0.5) pod-level ARX(1) lags 1-6 specification reproduced **all 7 books to 0.00 EUR M**.
- **Channel 2 (Corporate Operational Deposits & RCFs)**: Exploring the raw 260-week series revealed a clean stock-flow state-space DGP (`RMSE = 0.40 EUR M` across all 7 books, zero residual autocorrelation or trend):
  - Core operational balance `C_t = D_t - P_t` mean-reverts toward equilibrium `C_bar` at `g = 0.035-0.080/wk` (`GRO-NOOR g = 0.0666`, t-stat approx -18), with strong `corp_stress_idx`, `quarter_end_ind`, and `payroll_cycle_idx` effects, while parked RCF proceeds follow `P_t = (1 - delta) * P_{t-1} + phi * dU_t` (`GRO-NOOR delta = 0.25, phi = 0.808-0.811`; `UTR-MIDD delta = 0.18, phi = 0.818-0.819`).
  - **Key Part A divergence (carried to Part B as the primary rival)**: Our independent first-principles derivation (`Route 2B: FullSS_fromD0`) forecasted the **full fitted state-space equations** forward 4 weeks from `corp_balance_sheet_dec2026.csv`, retaining the estimated core mean-reversion term `-g*(C_{t-1} - C_bar)` and the fitted RCF baseline intercept `c0` (or `rate ~ 1 + S`). Because `GRO-NOOR`, `EHV-BRAB`, `ARN-GELD`, and `MST-LIMB` closed 2026-12-31 slightly below their zero-stress equilibrium `C_bar`, full state-space mean reversion pulls core balances partially back upward during stress, lowering 4-week external cash outflow by `1.4 to 5.1` EUR M relative to the author's values (`EHV 24.09`, `ARN 23.22`, `GRO 38.24`, `MST 23.97` under `dU ~ 1+S*H`; `23.42, 22.67, 36.99, 23.44, RTM 28.41, ZWO 24.47` under `dU/H ~ 1+S`).
  - Reconstructing the author's Step 2 method revealed that the author fitted `C_{t-1}` mean reversion during estimation (identifying `delta=0.25, phi=0.806-0.808` for GRO-NOOR and `delta=0.18, phi=0.818` for UTR-MIDD) and `dU ~ 1 + S*H_lag`, but **omitted the intercept `a`, the mean-reversion term `-g*C_{t-1}`, and the RCF intercept `c0` during the 4-week projection** (using `S*D_0` + `phi*(dU_t - delta*Z_{t-1})` with `dU_t = b1*S_t*H_{t-1}`), yielding `EHV 26.34, ARN 24.94, GRO 42.19, UTR 29.22, MST 25.53, RTM 26.48, ZWO 23.31` (within `0.00-0.24` EUR M of the author's figures, and reproducing `2023-2026 GRO-NOOR = 42.66` and Separate Basel `GRO 7.19 / UTR 46.12` to `0.00` EUR M).
  - Crucially, **out-of-time 2025-2026 validation** (train 2022-2024, test 2025-2026, `n=56` 4-week historical stress windows with mean stress > 0.80) shows that **our independent full state-space forecast (`Route 2B`) outperforms the author's drop-MR forecast rule on every OOT metric**:
    - 1-step all-week dD MAE: `0.3471` (`Route 2B`) vs `0.5465` (`Route 2A` drop-MR)
    - 1-step calm-week post-surge burn-off MAE (F2 OOT): `0.3904` (`Route 2B`) vs `0.7902` (`Route 2A`) vs `1.7937` (Separate Basel)
    - 4-week cumulative stress-episode `ExternalOutflow` MAE: **`1.1563`** (`Route 2B rate~1+S`, bias `+0.36`) and **`1.2184`** (`Route 2B dU~1+S*H`, bias `+0.40`) vs **`2.1534`** (`Route 2A` drop-MR, bias **`+1.40`**)!
  - Both Route 2A and Route 2B produce the **exact same 8-tranche / EUR 200M funding call**, so this is a "both defensible (with Route 2B OOT-superior)" outcome that requires widening the Channel 2 admissible bands in `submission.md` (and explicitly stating the exact Step 2 projection formula).
- **Channel 3 (Retail Fixed-Term Deposits)**: Independent derivation via binomial IRLS logit for maturity non-rollover and unmatured early redemption plus discrete-time log-recency logit hazard (`tau = 1..48`, count-weighted x average existing-client placement principal) reproduced **all 7 books to 0.00 EUR M**.

#### Reconciliation Table Across All 35 Graded Figures (EUR Millions / Tranches)

| Book | Reserve (`APPROVED_2027`) | Ch1 Indep OLS | Ch1 Author Repro / Written | Ch2 Indep FullSS (`lev` / `rat`) | Ch2 Author Repro (`SD_noMR`) / Written | Ch3 Indep = Author Repro / Written | Total Indep (`FullSS_lev`) / Written | Tranches Indep / Written |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `EHV-BRAB` | 75.0 | 52.29 | 52.18 / **52.18** (0.00) | 24.09 / 23.42 | 26.34 / **26.34** (0.00) | 37.56 / **37.56** (0.00) | 113.94 / **116.08** | **2** / **2** |
| `ARN-GELD` | 90.0 | 46.30 | 46.20 / **46.20** (0.00) | 23.22 / 22.67 | 24.94 / **24.74** (+0.20) | 34.38 / **34.38** (0.00) | 103.90 / **105.33*** | **1** / **1** |
| `GRO-NOOR` | 75.0 | 27.40 | 27.29 / **27.29** (0.00) | 38.24 / 36.99 | 42.19 / **42.08** (+0.11) | 40.61 / **40.61** (0.00) | 106.25 / **109.98** | **2** / **2** |
| `UTR-MIDD` | 60.0 | 23.11 | 23.04 / **23.04** (0.00) | 28.34 / 28.80 | 29.22 / **29.06** (+0.16) | 19.76 / **19.76** (0.00) | 71.21 / **71.86** | **1** / **1** |
| `MST-LIMB` | 90.0 | 24.98 | 24.92 / **24.92** (0.00) | 23.97 / 23.44 | 25.53 / **25.38** (+0.15) | 48.59 / **48.59** (0.00) | 97.54 / **98.90*** | **1** / **1** |
| `RTM-RIJN` | 60.0 | 24.67 | 24.59 / **24.59** (0.00) | 26.03 / 28.41 | 26.48 / **26.38** (+0.10) | 23.97 / **23.97** (0.00) | 74.67 / **74.93*** | **1** / **1** |
| `ZWO-OVER` | 85.0 | 15.59 | 15.55 / **15.55** (0.00) | 22.81 / 24.47 | 23.31 / **23.07** (+0.24) | 12.27 / **12.27** (0.00) | 50.67 / **50.89** | **0** / **0** |
| **Bank Total** | - | - | - | - | - | - | - | **8 (EUR 200M)** / **8 (EUR 200M)** |

*Note on `*` totals: `ARN-GELD` (`46.20+24.74+34.38 = 105.32` vs written `105.33`), `MST-LIMB` (`24.92+25.38+48.59 = 98.89` vs written `98.90`), and `RTM-RIJN` (`24.59+26.38+23.97 = 74.94` vs written `74.93`) differ by 0.01 EUR M due to summing unrounded channel values before 2-decimal display.*

### 2. Internal Consistency and Re-computation of Every Claimed Diagnostic, Valid Route, Shortcut, and Falsification Metric

- **Cross-block consistency**: Every headline figure matches identically across `Final recommendation`, `Supplementary questions`, `Step-by-step`, and `Combine`.
- **Re-computed Step-by-Step hurried/shortcut figures and diagnostics**:
  - Ch1 lag-0 residual `max |r|`: recomputed `0.0547` (raw W, `t>=6`) / `0.0550` (macro-stripped W) vs claimed `0.0548` -> **MATCH**.
  - Ch1 reverse lag-3 `max |r|`: recomputed `0.0855` (raw W) / `0.0897` (resid W) vs claimed `0.0877` -> **MATCH**.
  - Ch1 `own-pod ARX R^2 = 0.549 to 0.722`: **MISMATCH IN GRAIN LABEL**. Book-level own-ARX(1) R^2 is `0.5487 to 0.7218` (`0.549 to 0.722`), while pod-level own-ARX(1) R^2 is `0.2253 to 0.6126`. Similarly, `min coupled lag-3 Granger t = 8.69` is `GRO-NOOR MUNI_CORP` pod-level (minimum across all 21 coupled pod-desk pairs is `4.25` on `GRO-NOOR AFFLUENT`, while book-level minimum is `9.06` bivariate and `11.62` joint).
  - Ch1 own-pod ARX macro shortcut: recomputed `EHV 30.79, ARN 30.64, RTM 36.53` vs claimed `30.78, 30.63, 36.53` -> **MATCH** (0.01 rounding).
  - Ch1 pooled wholesale lag shortcut: recomputed `RTM-RIJN = 44.57` (pod Ridge 0.5), `44.64` (pod OLS), `44.79` (book OLS) vs claimed `45.16` -> **MISMATCH** (0.37 to 0.59 EUR M; still far above band and yields exact claimed `10tr [2,1,2,2,1,2,0]`).
  - Ch2 separate Basel `R^2`: recomputed `0.4991 to 0.9411` operational (`t>=3`) and `0.2277 to 0.5520` RCF (`dU ~ 1+S*H`) vs claimed `0.499 to 0.941` and `0.228 to 0.552` -> **EXACT MATCH**.
  - Ch2 Separate Basel shortcut: recomputed `GRO 7.19, UTR 46.12` vs claimed `7.19, 46.12` -> **EXACT MATCH (0.00)**.
  - Ch2 Direct `dU - dD` stress regression: recomputed `GRO 75.48, UTR 13.76` vs claimed `75.47, 13.76` -> **EXACT MATCH (0.01)**.
  - Ch3 Q4 2026 fresh stopped counts (`tau = 1..3`): recomputed `RTM-RIJN = 1,648`, `MST-LIMB = 407` vs claimed `1,648` and `407` -> **EXACT MATCH**.
  - Ch3 fresh vs stale empirical re-entry ratio: recomputed `12.20x` (`EHV-BRAB`) to `15.19x` (`RTM-RIJN`) vs claimed `12.16x to 15.15x` -> **MATCH**.
  - Ch3 Active-balance shortcut (`ecp ~ 1 + active_book + stress + spread`): recomputed `MST 35.02, RTM 64.91` vs claimed `35.02, 64.91` -> **EXACT MATCH (0.00)**.
  - Ch3 Flat ever-stopped shortcut (`m >= 12`, `tau <= 48`): recomputed `MST 32.77, RTM 43.09` vs claimed `32.77, 43.09` -> **EXACT MATCH (0.00)**.
  - All 9 Combine & Alternatives-box drop-step / reflex / one-fact / raw-mean tranche vectors:
    - Drop Step 1 (own-pod ARX): `7tr (EUR 175M) [1,0,2,1,1,2,0]` -> **EXACT MATCH**.
    - Drop Step 2 (sep Basel): `7tr (EUR 175M) [2,1,1,2,0,1,0]` -> **EXACT MATCH**.
    - Drop Step 3 (active-bal): `9tr (EUR 225M) [2,1,2,2,0,2,0]` -> **EXACT MATCH**.
    - Reflex (all 3 shortcuts): `5tr (EUR 125M) [1,0,0,2,0,2,0]` -> **EXACT MATCH**.
    - One-fact pooled wholesale: `10tr (EUR 250M) [2,1,2,2,1,2,0]` -> **EXACT MATCH**.
    - One-fact direct `dU-dD`: `8tr (EUR 200M) [2,2,2,0,1,1,0]` -> **EXACT MATCH**.
    - One-fact flat stopped: `7tr (EUR 175M) [2,1,1,1,0,2,0]` -> **EXACT MATCH**.
    - Raw top-decile / top-quintile stress means: `0tr (EUR 0M) [0,0,0,0,0,0,0]` -> **EXACT MATCH**.
    - **MISMATCH**: Alternatives box "rigorous single-file pass" (`7tr [EHV:1,ARN:0,GRO:1,UTR:2,MST:0,RTM:2,ZWO:1]`): all 6 single-file combinations tested (`own_pod`/`own_bk` x `sep_b1`/`sep_rat`/`sep_lev` + `active_bal`) yield `GRO-NOOR = 62.29 to 65.22 EUR M` (< 75.0 reserve -> `0` tranches, not `1`), giving `5tr [1,0,0,2,0,2,0]` or `6tr [1,0,0,2,0,2,1]`.
  - Falsification checks F1, F2, F3 & composite MAE:
    - Arithmetic averages match identically: `(0.1697 + 0.3356 + 0.7666)/3 = 0.4240`, `(0.7266 + 1.5044 + 7.6514)/3 = 3.2941`, `(0.6059 + 1.8401 + 8.1177)/3 = 3.5212`.
    - Directionally and in magnitude, all three falsification checks hold robustly across every sensible holdout window:
      - F1 (OOT 2026 burst Day +2..+6 MAE): 1-step 5-day cumulative coupled (`tr=1000`, `n=35`) gives `0.1715` golden vs `0.8978` own-ARX vs `0.7309` pooled (daily coupled gives `0.090` vs `0.286` vs `0.219`; author cites `0.1697 vs 0.7266 vs 0.6059`).
      - F2 (calm-week burn-off MAE, `stress < 0.30` after RCF draw `> 5`): full-sample (`prev 3w`, `n=153`) gives `0.3399` coupled vs `1.5192` separate vs `1.2662` direct; OOT 2025-2026 gives `0.3904` vs `1.7937` vs `1.3066` (author cites `0.3356 vs 1.5044 vs 1.8401`).
      - F3 (OOT Q4 2026 ECP MAE): `tr=12..56` gives `0.7792` golden vs `9.0130` active-bal vs `8.3222` flat stopped; `tr=0..56` gives `0.7889` vs `8.2433` vs `11.4281` (author cites `0.7666 vs 7.6514 vs 8.1177`).
    - Exact 4-decimal numbers depend on unstated holdout-window cutoffs (flag as `FIX_NOW` wording precision).
  - Alternatives box valid-route figures:
    - Ch1 OLS lags 1-5 (`t0=6`): `EHV 52.71, ARN 45.68` -> **EXACT MATCH**.
    - Ch1 Book-aggregated DL: `EHV 52.20, ARN 46.29` -> **EXACT MATCH**.
    - Ch1 Huber lags 1-5: `EHV 52.86, ARN 45.67` vs `52.84, 45.67` -> **MATCH** (0.02 Huber tuning; note `UTR 23.79` vs band `23.77`, `RTM 25.47` vs band `25.45`).
    - Ch1 Sparse Granger (`t>=3.0`): OLS lags 1-6 gives `EHV 52.41, ARN 46.58` vs `52.39, 46.56` (and `MST 27.34`, `RTM 25.48`, `ZWO 17.15` just above bands); Ridge 0.5 lags 1-6 gives `52.33, 46.50` (all in band).
    - Ch1 2023-2026 (`t0=250`): `EHV 52.65` -> **EXACT MATCH**.
    - Ch2 Huber profile: `GRO 41.88, UTR 28.74` vs `41.76, 28.72` -> **MATCH**.
    - Ch2 2023-2026: `GRO 42.66` -> **EXACT MATCH**.
    - Ch2 Linearized / FDL-6 / FDL-7: `FDL-6` gives `UTR 24.83` (vs `24.80`) and `GRO 40.16-40.86` (vs `38.93`); `FDL-7` gives `UTR 25.14` (vs `25.11`) and `GRO 40.65-41.38` (vs `39.40`); `Linearized` gives `GRO 40.93-42.09` (vs `40.55`) and `UTR 26.91-27.03` (vs `26.70`).
    - Ch3 7-bin piecewise (`MST 48.44, RTM 23.85`), Cloglog (`MST 48.14, RTM 24.14`), 2023-2026 (`MST 47.97`) -> **ALL EXACT MATCHES (0.00)**.
    - Ch3 EUR-weighted: recomputed `MST 48.18, RTM 24.72` (exit-weighted) / `48.16, 24.23` (exit-weighted x avg ECP) / `48.60, 24.46` (count hazard x exit principal) vs claimed `48.83, 23.43` -> **MISMATCH** (and `24.72` exceeds band `24.69` by 0.03).

---

## Part B: Determinism

### 1. Committed Answer and Deciding Steps

- **Committed recommendation**: Pre-fund **8 standby EUR 25 million HQLA liquidity tranches (EUR 200 million total)** across the seven Dutch regional deposit books: `EHV-BRAB: 2`, `GRO-NOOR: 2`, `ARN-GELD: 1`, `MST-LIMB: 1`, `RTM-RIJN: 1`, `UTR-MIDD: 1`, `ZWO-OVER: 0`.
- **Three independent deciding steps**:
  1. **Step 1 (Channel 1)**: Capturing cross-desk lagged wholesale-to-regional sight-deposit transmission (lags 2-5 from the 6 vertical wholesale desks) rather than own-book ARX macro or pooled total-wholesale lags.
  2. **Step 2 (Channel 2)**: Capturing the coupled draw-and-park stock-flow state space (`ExternalOutflow = dU - dD`) with headroom-constrained RCF draws and parked-proceeds burn-off rather than separate Basel regressions or direct `dU-dD` stress regressions.
  3. **Step 3 (Channel 3)**: Capturing customer-level discrete-time recency-decaying re-entry hazards over stopped fixed-term cohorts (`tau = 1..48`) rather than active-balance placement regressions or flat ever-stopped rates.

### 2. Comprehensive Fork Battery (24 Forks Run in Code)

| # | Fork / Alternative | Source | Key Figures (EUR M) | Band Status | Call & Flip? | Pin (Quoted) or `NO PIN FOUND` | Class |
|---|---|---|---|---|---|---|---|
| 1 | `DRAFT_2026` superseded reserves vs `APPROVED_2027` | Choice point | Same outflows; reserves 67.5-84.0 | N/A | 8tr (EUR 200M) `[2,1,2,1,1,1,0]` (No flip) | `ALCO-LCR-2027` Sec 1.3: "binding strictly under version APPROVED_2027 ... DRAFT_2026 ... shall not be used" | `stated` |
| 2 | Standby tranche rounding: nearest (`round`) or `floor` vs `ceil` | Choice point | Same outflows | N/A | `round`: 5tr (EUR 125M) **FLIPS**; `floor`: 2tr (EUR 50M) **FLIPS** | `ALCO-LCR-2027` Sec 2.2: "rounded up to whole EUR 25.0 million tranches ... `min(max_standby_tranches_b, ceil(max(0, Total_Outflow_b - Baseline_Reserve_b) / 25.0))`" | `stated` |
| 3 | Uncapped tranches (removing 2-tranche collateral cap) | Choice point | Same outflows (max shortfall 41.08 < 50) | N/A | 8tr (EUR 200M) `[2,1,2,1,1,1,0]` (No flip) | `ALCO-LCR-2027` Sec 2.2: "collateral cap of up to 2 standby tranches (EUR 50.0 million maximum per regional book) in APPROVED_2027" | `stated` |
| 4 | Non-liquidity distractors included (Dec-26 mortgage prepayments `-2.05 to -2.89M`, monthly leases `+0.15 to +0.30M`, 1/12 IT budget `+0.18M/bk`) | Choice point | Shifts totals by -2.89 to +0.30M | N/A | All 3 give 8tr (EUR 200M) `[2,1,2,1,1,1,0]` (No flip) | `ALCO-LCR-2027` Sec 1.2: "residential mortgage prepayment panels, branch network IFRS 16 lease obligations, and corporate IT platform capital budgets, fall outside the severe-stress outflow perimeter and shall be excluded" | `stated` |
| 5 | Ch1: Pod-level OLS lags 1-6 (`Indep_Pod_OLS_L1-6`) & Book-level OLS/Ridge lags 1-6 | You / Box valid #2 | Pod OLS: `EHV 52.29, ARN 46.30`; Book Ridge: `52.20, 46.29` | ALL IN BAND | 8tr (EUR 200M) (No flip) | Valid alternative admitted by bands | `valid` |
| 6 | Ch1: Pod-level OLS lags 1-5, OLS lags 0-6, AR(2) lags 1-7, No-AR OLS lags 1-6 | Box valid #1-2 / Choice point | L1-5: `EHV 52.71, ARN 45.68`; L0-6: `52.25, 46.18`; AR2 L1-7: `52.69, 46.19` | ALL IN BAND | 8tr (EUR 200M) (No flip) | Valid alternatives admitted by bands | `valid` |
| 7 | Ch1: Sparse Granger (`t>=3.0`) OLS lags 1-5/1-6 & Huber lags 1-5 | Box valid #1-2 | Sparse OLS L1-6: `EHV 52.41, MST 27.34, RTM 25.48, ZWO 17.15`; Huber L1-5: `UTR 23.79, RTM 25.47` | **EDGE MISS** (+0.01 to +0.16 above band on MST/RTM/ZWO/UTR) | 8tr (EUR 200M) (No flip) | Valid routes listed in box; **FIX_NOW**: widen 4 Ch1 upper bounds by 0.03-0.16 EUR M | `valid (band too tight)` |
| 8 | Ch1: Heavy Ridge regularization (`alpha = 10` or `100`) | Choice point | `a=10`: `GRO 26.01, MST 24.01, RTM 23.54, ZWO 14.94` (below bands); `a=100`: all 7 below | 4-7 books below band | `a=10`: 8tr (No flip) | Refuted by `ALCO-LCR-2027` Sec 4.1 OOT accuracy: 2026 OOT daily book MAE monotonically worsens (`0.09875` at `a=0`, `0.09883` at `a=0.5`, `0.10083` at `a=10`, `0.12186` at `a=100`) | `forced` |
| 9 | Ch1: Steady-state pre-2027 sweeps vs actual Dec-2026 closing sweeps | Box valid #2 / Choice point | `EHV 52.46, ARN 46.46, GRO 27.44, RTM 25.03` | ALL IN BAND | 8tr (EUR 200M) (No flip) | Valid alternative admitted by bands | `valid` |
| 10 | Ch1: 2023-2026 window (dropping 2022 burn-in) | Box valid #6 | `EHV 52.65-52.67, ARN 46.08-46.12, UTR 22.06-22.41` | ALL IN BAND | 8tr (EUR 200M) (No flip) | Valid alternative admitted by bands | `valid` |
| 11 | Ch1: Own-pod ARX macro / Pooled total-wholesale lags | Box wrong #1-2 | Own-pod: `EHV 30.79, ARN 30.64, RTM 36.53`; Pooled: `EHV 38.09, RTM 44.57` | All 7 out of band | Own: 7tr **FLIPS**; Pooled: 10tr **FLIPS** | Refuted by `ALCO-LCR-2027` Sec 4.1 OOT accuracy (F1 2026 burst MAE: `0.1715` golden vs `0.8978` own-ARX and `0.7309` pooled; daily coupled `0.090` vs `0.286` vs `0.219`) | `stated + forced` |
| 12 | **Ch2 STRONGEST RIVAL (Route 2B)**: Full conditional state-space forecast from `corp_balance_sheet_dec2026.csv` retaining `-g*(C_{t-1}-C_bar)` & RCF intercept (`dU ~ 1+S*H`, `dU/H ~ 1+S`, `b1*S*H`, and sinusoidal Jan-2027 payroll) | You (first derivation) / Strongest rival | `levRCF`: `EHV 24.09, ARN 23.22, GRO 38.24, UTR 28.34, MST 23.97, RTM 26.03, ZWO 22.81`; `rateRCF`: `23.42, 22.67, 36.99, 28.80, 23.44, 28.41, 24.47`; `paySin`: `23.58, 22.68, 37.70, 27.78, 23.34, 25.28, 22.39` | **4 to 6 OF 7 BOOKS OUTSIDE BAND** | **8tr (EUR 200M) `[2,1,2,1,1,1,0]` (0/560 flips!)** | **NO PIN FOUND against Route 2B**; in fact Route 2B **beats** the author's drop-MR forecast on OOT 2025-2026 4-week stress MAE (`1.1563`/`1.2184` vs `2.1534`) and calm-week F2 (`0.3904` vs `0.7902`). **FIX_NOW**: widen Ch2 bands in `submission.md` to admit Route 2B | `unstated (figure-only; settled by band)` |
| 13 | Ch2: Equilibrium start `C_0 = C_bar` with full mean reversion (`dU ~ 1+S*H`) | Choice point | `EHV 25.41, ARN 24.08, GRO 40.93, UTR 28.53, MST 24.92, RTM 26.52, ZWO 23.08` | ALL IN BAND | 8tr (EUR 200M) (No flip) | Valid alternative admitted by bands | `valid` |
| 14 | Ch2: Huber profile, WLS profile, Linearized profile, 6/7/8-week FDL (`noIntP` & `fullPred`), 2023-2026 window | Box valid #3, #4, #6 | Huber: `GRO 41.88, UTR 28.74`; WLS: `41.96, 29.37`; 2023-26: `GRO 42.66`; `FDL6 noIntP`: `GRO 40.86, UTR 24.83`; `FDL6 fullPred`: `EHV 24.06, GRO 38.80` | `noIntP`/Huber/WLS/2023 all in band; `FDL6 fullPred` 2 books below band | 8tr (EUR 200M) (No flip) | Admitted once Ch2 bands widen to cover full-prediction Route 2B | `valid (band too tight for fullPred)` |
| 15 | Ch2: Coupled reservoir WITHOUT core mean reversion (`NoMR_Coupled`, omitting `C_{t-1}`) | Choice point | `levRCF`: `GRO 34.15, UTR 29.72`; `rateRCF`: `GRO 32.73, UTR 30.21` | 5-7 books out of band | Alone: 8tr (margin 0.63 on GRO); paired with Ch1 L1-5 + Ch3 cloglog: `GRO 99.80` **FLIPS to 7tr** | Refuted by `ALCO-LCR-2027` Sec 4.1 OOT accuracy & data fit: omitting `C_{t-1}` degrades GRO-NOOR RMSE `0.405 -> 0.619` (`t approx -18`) and degrades OOT 2025-26 1-step all MAE (`0.347 -> 0.409`), calm-week F2 (`0.390 -> 0.490`), and 4-week stress MAE (`1.156/1.218 -> 1.394`) | `stated + forced` |
| 16 | Ch2: Separate Basel regressions / Direct `dU-dD` stress regression | Box wrong #1-2 | SepBasel: `GRO 7.19, UTR 46.12`; Direct: `GRO 75.48, UTR 13.76` | All 7 out of band | SepBasel: 7tr **FLIPS**; Direct: 8tr wrong books `[2,2,2,0,1,1,0]` **FLIPS** | Refuted by `ALCO-LCR-2027` Sec 3.2 (cash conservation) & Sec 4.1 OOT accuracy (F2 calm-week MAE `0.34-0.39` vs `1.52-1.79` SepBasel and `1.27-1.31` Direct; 4-wk stress MAE `1.16-1.22` vs `3.00` SepBasel and `1.91` Direct) | `stated + forced` |
| 17 | Ch2: Week-260 (`2026-12-25`) headroom vs `corp_balance_sheet_dec2026.csv` (`2026-12-31`) renewals | Choice point | Moves outflows by `<= 0.04 EUR M` | Same as base | 8tr (EUR 200M) (No flip) | `ALCO-LCR-2027` Sec 3.2: "measured from the 31 December 2026 closing corporate balance sheet reflecting year-end committed-facility renewals (`corp_balance_sheet_dec2026.csv`)" | `stated` |
| 18 | Ch3: Probit, Cloglog, Quadratic log-tau, 7-bin nonparametric, `tau=1..60`, adding `term_rate_spread_bps`, 2023-2026 window | Box valid #5-6 / Choice point | 7-bin: `MST 48.44, RTM 23.85`; Cloglog: `48.14, 24.14`; Probit: `48.88, 24.32`; `tau=60`: `48.35, 23.76`; 2023-26: `47.97, 23.21` | ALL IN BAND | 8tr (EUR 200M) (No flip) | Valid alternatives admitted by bands | `valid` |
| 19 | Ch3: EUR-weighted recency logit (exit-principal weighting) | Box valid #5 | `MST 48.18, RTM 24.72` (pred x exit_p); `48.16, 24.23` (pred x avg_p) | **EDGE MISS** (`RTM 24.72` vs `24.69`, +0.03) | 8tr (EUR 200M) (No flip) | Valid route listed in box; **FIX_NOW**: widen `RTM-RIJN` upper bound to `24.80` and correct claimed `48.83/23.43` | `valid (band too tight)` |
| 20 | Ch3: Including `NEW_TO_BANK_PLACEMENT` in stress inflows | Choice point | Lowers all 7 books by `2.05 to 2.97 EUR M` (`EHV 35.18, MST 46.54`) | All 7 below band | 8tr (EUR 200M) (No flip; MST margin shrinks to 6.84) | `ALCO-LCR-2027` Sec 3.3: "Placements by brand-new customers (NEW_TO_BANK_PLACEMENT) are excluded from stress inflow credit." | `stated` |
| 21 | Ch3: Early redemption denominator = total `active_book` vs `unmatured` (`active_book - maturing`) | Choice point | Raises outflows by `0.79 to 3.63 EUR M` (`RTM 27.60, MST 50.19`) | 5 of 7 above band | 8tr (EUR 200M) (No flip) | `ALCO-LCR-2027` Sec 3.3: "plus gross January 2027 early redemptions of unmatured contracts" | `stated` |
| 22 | Ch3: Active-balance placement regression / Flat ever-stopped return rate | Box wrong #1-2 | Active-bal: `MST 35.02, RTM 64.91`; Flat stopped: `MST 32.77, RTM 43.09` | All 7 out of band | Active-bal: 9tr **FLIPS**; Flat stopped: 7tr **FLIPS** | Refuted by `ALCO-LCR-2027` Sec 4.1 OOT accuracy (F3 Q4 2026 held-out ECP MAE: `0.78-0.79` golden vs `8.24` active-bal and `8.32` flat stopped) | `stated + forced` |
| 23 | All 3 channels: Raw top-decile / top-quintile historical stress means | Box wrong #2 | All 3 channels collapse (`Ch1 14-28, Ch2 3-43, Ch3 3-10`) | All 21 out of band | **0tr (EUR 0M) FLIPS** | Refuted by `ALCO-LCR-2027` Sec 3.1-3.3 (forward balance-sheet & scenario conditioning) & Sec 4.1 OOT accuracy | `stated + forced` |
| 24 | Full 560-combination Cartesian product (10 Ch1 x 7 Ch2 incl. Route 2B x 8 Ch3) | Strongest multi-step stress test | Worst-case book margin across all 560 combos: `+3.92 EUR M` (`GRO-NOOR 103.92 vs 100.0`) | Ch2 Route 2B outside current Ch2 bands only | **560 / 560 = 8tr (EUR 200M) `[2,1,2,1,1,1,0]` (0 flips)** | Main call uniquely forced; settle Route 2B figure spread via Ch2 bands in `submission.md` | `valid` |

### 3. Convention Check (Where Independent First Derivation Differed from Author)

- **Channel 2 forecast treatment of core mean reversion `-g*(C_{t-1} - C_bar)` and RCF intercept `c0`**:
  - **Author's rule**: Estimate `C_{t-1}` mean reversion and RCF intercept in-sample, then drop both intercept/mean-reversion terms and the RCF intercept during the 4-week January 2027 projection.
  - **Search both ways**: `ALCO_LCR_2027_liquidity_stress_standard.pdf` Section 3.2 defines the estimand as "Combined four-week net external cash leaving Rijnveld across corporate operational deposit accounts and committed corporate revolving credit facilities (RCF), measured from the 31 December 2026 closing corporate balance sheet ... (`ExternalOutflow = dU - dD`)". Nothing in the prompt or standard instructs dropping estimated mean reversion or baseline RCF draw intercepts when forecasting from `2026-12-31`, while Section 4.1 instructs selecting models on out-of-time 2022-2026 historical stress forecast accuracy (where retaining both terms reduces 4-week stress MAE from `2.1534` to `1.1563-1.2184` EUR M).
  - **Classification**: `unstated` (for the author's drop-MR projection convention). Because **both** conventions yield the identical 8-tranche / EUR 200M funding call (`0/560` flips), and widening the Channel 2 bands to admit Route 2B still cleanly excludes every wrong approach (Separate Basel, Direct `dU-dD`, Raw stress means) by 4 to 32 EUR M, this is settled cleanly in `submission.md` (`FIX_NOW`) without touching `prompt.txt` or `inputs/`.

### 4. Prompt-Instruction Replay (Literal Reading Check)

Every sentence of `prompt.txt` was replayed literally alongside `ALCO_LCR_2027_liquidity_stress_standard.pdf`:

1. *"How much EUR 25 million standby liquidity tranche funding, if any, does Rijnveld Spaar- en Handelsbank need to pre-fund across its regional deposit books for the January 2027 severe stress under ALCO-LCR-2027?"*
   - Literal solver: Applies `ALCO-LCR-2027` Sections 1.2, 1.3 (`APPROVED_2027`), 2.1, 2.2 (`ceil`, 2-tranche cap), 2.3 (Jan 2027 horizon), 3.1-3.3, and 4.1 -> arrives at **8 standby EUR 25M tranches (EUR 200M total)**. Exact match with author's call.
2. *"Report each regional book's 30-day severe-stress net cash outflow in EUR millions, broken down by liquidity channel, alongside its standby tranche count above existing reserves."*
   - Literal solver: Reports all 21 channel-book outflows (EUR millions), 7 regional totals, and 7 standby tranche counts (`EHV 2, GRO 2, ARN 1, MST 1, RTM 1, UTR 1, ZWO 0`). Exact match with author's structure; **note**: a literal solver forecasting the fitted Channel 2 state space from `corp_balance_sheet_dec2026.csv` hits `Route 2B` figures that require the widened Channel 2 bands below.
3. *"Risk review reconciles the regional figures and tranche schedule in a workbook, and ALCO needs a short slide deck opening with the 2027 funding call and regional chart. Keep every calculation traceable back to the source files for model validation."*
   - Literal solver: Produces the `.xlsx` workbook with live formulas and `.pptx` deck opening with the 2027 funding call and regional chart, matching `ALCO-LCR-2027` Section 4.2. Exact match.
- **Method leakage check**: Zero methods are named in `prompt.txt` or `ALCO_LCR_2027_liquidity_stress_standard.pdf`. Every WHAT definition, scope, horizon, exclusion, supersession, rounding rule, cap, and OOT validation principle is cleanly pinned.

### 5. Margin and Sensitivity

- **Author golden threshold distances** (minimum distance to any 25M tranche step boundary):
  - `MST-LIMB`: `98.89` vs `(90.0, 115.0]` -> margin **8.89 EUR M** (author: `8.90` unrounded)
  - `ARN-GELD`: `105.32` vs `(90.0, 115.0]` -> margin **9.68 EUR M**
  - `GRO-NOOR`: `109.98` vs `> 100.0` (capped at 2) -> margin **9.98 EUR M**
  - `RTM-RIJN`: `74.94` vs `(60.0, 85.0]` -> margin **10.06 EUR M**
  - `UTR-MIDD`: `71.86` vs `(60.0, 85.0]` -> margin **11.86 EUR M**
  - `EHV-BRAB`: `116.08` vs `> 100.0` (capped at 2) -> margin **16.08 EUR M**
  - `ZWO-OVER`: `50.89` vs `< 85.0` -> margin **34.11 EUR M**
- **Extended 560-combination Cartesian worst-case margins** (including all Channel 2 Route 2B full state-space models):
  - `GRO-NOOR`: `+3.92 EUR M` (`103.92` vs `100.0` at `C1_Pod_OLS_L1-5 + C2_FullSS_b1RCF + C3_2023_2026`)
  - `MST-LIMB`: `+5.63 EUR M` (`95.63` vs `90.0` at `C1_2023_2026 + C2_FullSS_b1RCF + C3_2023_2026`)
  - `UTR-MIDD`: `+6.08 EUR M`, `RTM-RIJN`: `+6.63 EUR M`, `ARN-GELD`: `+8.89 EUR M`, `EHV-BRAB`: `+12.09 EUR M`, `ZWO-OVER`: `+31.12 EUR M`.
  - **Zero threshold crossings across all 560 combinations.**
- **Six +/-20% input scenario forcing perturbations** (scaling Ch1 scenario macro & sweeps +/-20%, Ch2 weekly stress path +/-20%, Ch3 stress index 2.10 +/-20%): **6/6 preserve the exact 8-tranche / EUR 200M call** (`MST-LIMB` stays `93.86-104.07`, `GRO-NOOR` stays `101.90-118.25`, `EHV-BRAB` stays `106.19-125.98`).

### 6. Reproducibility / Seeds and Data Anomalies

- **Seeds**: PASS. All three channels use strictly deterministic estimation (closed-form OLS/Ridge normal equations, deterministic Huber/binomial IRLS, deterministic grid search over `delta in [0.10, 0.48]` in 0.01 steps). Zero random number generation or stochastic splits are used; repeated runs are bit-identical.
- **Data anomalies**: PASS. Every archive anomaly (mixed `DD-MM-YYYY` / `YYYY-MM-DD` dates, legacy `NL-*-*` and `RSH-*` region codes, legacy EUR thousands vs SAP EUR millions, exact `B02`/`P02` batch retransmissions, superseded `DRAFT_2026` sheet, 3 non-liquidity distractor files, `NEW_TO_BANK_PLACEMENT` exclusion) has an explicit policy rule in `ALCO_LCR_2027_liquidity_stress_standard.pdf` Sections 1.2-1.4 and 3.3, and all `B02`/`P02` rows are verified exact duplicates with 0 value conflicts.

---

## Fix (`FIX_NOW` - `submission.md` Only)

No changes are needed to `prompt.txt` or `inputs/` (`target.zip`). Apply the following 6 targeted edits strictly inside `submission.md`:

1. **Where**: `submission.md` (Supplementary Questions #2, Step-by-Step Step 2, and Alternatives box Valid Routes #3-#4)
   - **Exact change**: Widen the Channel 2 admissible bands to admit the OOT-superior full conditional state-space forecast (`Route 2B`, retaining `-g*(C_{t-1}-C_bar)` and RCF intercept `c0` or `rate ~ 1 + S`, plus `FDL-6` full prediction and sinusoidal Jan-2027 payroll), while keeping full separation from every wrong approach:
     - `GRO-NOOR`: widen from `38.93 to 43.35` to **`36.95 to 43.35 EUR M`** (excludes SepBasel `7.19`, Direct `75.48`, Quintile `27.81`)
     - `UTR-MIDD`: keep **`24.80 to 29.94 EUR M`** (already admits all Route 2B variants `27.78-28.80`; excludes SepBasel `46.12`, Direct `13.76`)
     - `RTM-RIJN`: widen from `24.01 to 27.17` to **`24.01 to 28.45 EUR M`** (admits `rate~1+S` Route 2B `28.41`; excludes SepBasel `35.35`, Direct `13.52`)
     - `EHV-BRAB`: widen from `24.55 to 27.13` to **`23.05 to 27.13 EUR M`** (admits Route 2B `23.09-24.09`; excludes SepBasel `15.34`, Direct `35.41`, Decile `19.34`)
     - `MST-LIMB`: widen from `24.24 to 26.15` to **`23.10 to 26.15 EUR M`** (admits Route 2B `23.11-23.97`; excludes SepBasel `15.82`, Direct `38.25`, Decile `20.75`)
     - `ARN-GELD`: widen from `23.24 to 25.49` to **`22.40 to 25.49 EUR M`** (admits Route 2B `22.41-23.22`; excludes SepBasel `16.54`, Direct `34.51`, Decile `18.83`)
     - `ZWO-OVER`: widen from `20.49 to 23.77` to **`20.49 to 24.50 EUR M`** (admits `rate~1+S` Route 2B `24.47`; excludes SepBasel `31.36`, Direct `11.84`)
   - Add one explicit route entry in the Alternatives box documenting the full conditional state-space forecast retaining `-g*(C-C_bar)` and the RCF baseline intercept (`EHV 24.09, GRO 38.24, UTR 28.34`, 8 tranches / EUR 200M, OOT 4-week stress MAE `1.16-1.22` EUR M), and add one sentence in Step-by-Step Step 2 specifying the exact regression covariates (`C_{t-1}`, `S_t*D_{t-1}`, `quarter_end_ind`, `payroll_cycle_idx`, `dU_t - delta*Z_{t-1}`) and the author's forecast treatment of intercept/mean reversion and RCF intercept so Step 2 rebuilds verbatim.

2. **Where**: `submission.md` (Supplementary Questions #1 and #3, Step-by-Step Steps 1 and 3)
   - **Exact change**: Widen the 5 tight band edges by 0.03 to 0.22 EUR M so every valid route already listed in the Alternatives box lands cleanly inside its band:
     - Ch1 `UTR-MIDD`: `22.05 to 23.85 EUR M` (was `23.77`; admits Huber L1-5 `23.79`)
     - Ch1 `MST-LIMB`: `24.17 to 27.45 EUR M` (was `27.33`; admits Sparse Granger OLS L1-5/L1-6 `27.34-27.42`)
     - Ch1 `RTM-RIJN`: `23.84 to 25.55 EUR M` (was `25.45`; admits Sparse Granger OLS `25.48` and Huber L1-5 `25.47`)
     - Ch1 `ZWO-OVER`: `15.08 to 17.35 EUR M` (was `17.13`; admits Sparse Granger OLS L1-5/L1-6 `17.15-17.29`)
     - Ch3 `RTM-RIJN`: `23.16 to 24.80 EUR M` (was `24.69`; admits exit-principal EUR-weighted logit `24.72`)

3. **Where**: `submission.md` (Step-by-Step Step 1, bullets 2 and 3)
   - **Exact change**:
     - Change `own-pod ARX R^2 = 0.549 to 0.722` to `book-level own ARX(1) R^2 = 0.549 to 0.722 (pod-level 0.225 to 0.613)` and clarify that `min coupled lag-3 Granger t = 9.06` at book level (`11.62` joint; pod-level `4.25` to `13.65`).
     - Update the pooled total-wholesale lag shortcut RTM-RIJN figure from `45.16 EUR M` to the reproduced value (`44.57 EUR M` under pod-level Ridge 0.5, or `44.64 EUR M` OLS / `44.79 EUR M` book-level OLS).

4. **Where**: `submission.md` (Alternatives box, Valid Route #4 and #5)
   - **Exact change**:
     - Verify and align the cited Channel 2 `6-lag DL` (`GRO 38.93` vs our `40.16-40.86`, `UTR 24.80` vs `24.83`), `7-lag DL` (`GRO 39.40` vs `40.65-41.38`, `UTR 25.11` vs `25.14`), and `Linearized` (`GRO 40.55` vs `40.93-42.09`, `UTR 26.70` vs `26.91-27.03`) figures to match the exact stated Step 2 formula.
     - Update the Channel 3 EUR-weighted recency logit citation from `48.83 and 23.43 EUR M` to the reproduced exit-principal weighted figures (`MST-LIMB 48.18 and RTM-RIJN 24.72 EUR M`, or `48.16 and 24.23 EUR M` when multiplied by mean placement principal).

5. **Where**: `submission.md` (Alternatives box, Tempting Wrong Approaches #1)
   - **Exact change**: Replace or specify the "rigorous single-file pass" (`7 tranches (EUR 175M) [EHV-BRAB:1,ARN-GELD:0,GRO-NOOR:1,UTR-MIDD:2,MST-LIMB:0,RTM-RIJN:2,ZWO-OVER:1]`) with the recomputed single-file figures (`5 tranches [1,0,0,2,0,2,0]` under pod-level own-ARX + Separate Basel + Active-balance, or `6 tranches [1,0,0,2,0,2,1]` under book-level own-ARX + rate-based Separate Basel + Active-balance, where `GRO-NOOR` sits at `62.29-65.22 < 75.0 EUR M`).

6. **Where**: `submission.md` (Step-by-Step Steps 1-3 and Combine)
   - **Exact change**: Add a brief parenthetical specifying the exact train/test split and burst/calm-week window definitions used for F1, F2, and F3 (so every 4-decimal MAE reproduces verbatim on audit), and note "(unrounded sum)" beside the three Combine totals that differ by `0.01 EUR M` from the sum of 2-decimal rounded channel figures (`ARN-GELD 105.33`, `MST-LIMB 98.90`, `RTM-RIJN 74.93`).
