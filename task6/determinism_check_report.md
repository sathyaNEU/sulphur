# Determinism Check Report: task6 (Holistic Audit v6, determinism mode)

- **Date:** 2026-12-11
- **Audit Scope:** Holistic Audit v6 Step 0, Part A, and Part B, alongside Gates A to E of `guidelines/determinism_judge_system_prompt.md` (pre-platform determinism pass; no model runs yet; Part C, Part D, and stump power not priced here).
- **Isolated Workspace:** `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bd7958c1-f7e4-4a37-833c-c8a3c31ec981/scratch/holistic-task6-arch11/`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `db90135099467b6d2308cd1b884ec37a`
  - `target.zip`: `ef1de4e8ed3cfb045949fc765db09b2d`
  - `submission.md`: `209a3636df2c5b560e0dd5ad129d58bf`
- **Input files audited:** 12 files in `inputs/` (all scripts executed cleanly inside `work/` via `python3 -I`).

---

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; zero changes needed to `prompt.txt` or `target.zip`).

### Audit Summary Lines

- **correctness:** `correct` (every deciding figure, all 21 fleet-by-step reliability estimates, all 7 unit reserve burdens, all 7 fleet tiers, the EUR 19.2 million statutory reserve total, all archive conformance counts, all 2026 verification checks, all single/pair-drop totals, and Trap A / Trap B / Rigorous Standard outcomes reproduce from `inputs/`; four minor answer-block self-rebuilding, precision, and band-edge items are listed under **Fix**).
- **figures_checked:** 120+ distinct figures recomputed in code from `inputs/` (6 archive conformance tables, 21 golden reliability figures across Steps 1 to 3, 21 stated bands, 7 unit reserve burdens, 7 fleet allocations and pool total, 36 listed valid-route estimators, 1,728 Cartesian valid-route combinations, 18 wrong/shortcut approaches and single/pair-drop combinations, 19 fork-battery rows, 21 AOG covariate balance tests, 14 held-out 2026 verification metrics and composite error ratios, and 6 random-seed reruns).
- **mismatches:** 0 load-bearing or decision-changing mismatches. Four minor answer-block-only discrepancies / self-rebuilding gaps found:
  1. Step 2.3 states "the 13 `(streak_bin, m5 >= 2)` history cells per fleet" without explicitly defining `streak_bin` (recomputing all 7 fleets to 0.00 requires guessing that `streak_bin = min(streak_clean, 8)` for `m5 <= 1` [9 cells] plus `streak_clean in {0..3}` for `m5 >= 2` [4 cells]).
  2. `Combine` cites unexplained internal jargon ("All 48 named variants", "3.10x its 48-variant family half-spread", "3.20x", and code IDs `v4_3c_sld_recent + v11_mar_hmm_2s + v6_pw_7day`) that is not defined in `submission.md` (Alternatives lists 12 valid estimators per step = 36 single-step valid variants and 1,728 Cartesian crosses; live 1,728-cross audit confirms 0 tier flips, worst Cartesian margin EUR 8.95k on BLQ-04, and margin-to-half-spread 3.80x on BLQ-04 / 4.52x on GOA-05, or 2.53x / 2.90x across the full stated band box).
  3. Textbook unweighted (non-prior-balanced) hard-argmax 3-class BBSE (Lipton et al. 2018) keeps the exact EUR 19.2M call (BLQ-04 EUR 136.20k to 137.45k, Intensive, 0 tier flips), yet puts BLQ-04 at 28.96% (in-sample) / 28.39% (2-fold split), below the stated Step 1 lower band bound 30.12% (and GOA-05 in-sample 12.41% vs 12.35%), because unweighted OEM recall on `SUBSURFACE_CRACK` in `STANDARD_CRUISE` is only 0.427 (`cond = 3.25` vs `2.44` prior-balanced).
  4. Three minor precision/labeling polish items: Alternatives #5 lists Weibull MLE GOA-05 as `39.63%` whereas exact adaptive quadrature (`scipy.integrate.quad` resolving the `k_OVH = 0.79 < 1` integrable singularity near `t = 0`) yields `39.39%` (VCE-03 `42.11%` and TOR-01 `26.32%` match to 0.00%; both inside band `[37.02, 39.85%]`); Step 1.3's "sensitivity-only gross-up (27.01%)" reproduces at `27.04%` specifically via pooled-OEM 3-class logit `p_2 >= 0.5` divided by pooled sensitivity `0.5069` (binary logit `p >= 0.5`: `27.11%`, whereas per-regime 3-class argmax gives `28.27%`); and Step 3.3's "coarse two-bin median-duration split (VCE-03 23.45%, GOA-05 56.98%)" reproduces (`23.47% / 56.83%` fleet median, `23.04% / 56.99%` global median) via 2-bin post-stratification of complete-case rates rather than 2-bin piecewise-exponential survival (`30.56% / 45.00%`).
- **decision_reproduces:** `yes` (EUR 19.2 million total statutory reserve; Standard: TOR-01, VRN-06; Enhanced: MXP-02, VCE-03, GOA-05; Intensive: BLQ-04, TRS-07).
- **determinism:** `pinned` (every alternative that flips any fleet tier or total EUR reserve has a quoted Charter/Minutes pin, a field standard-practice error, and a 2026 verification refutation; zero tier flips across all 1,728 Cartesian crosses and all 19 fork-battery stress tests).
- **unpinned_forks:** `none` affecting the committed recommendation or any fleet tier. One minor band-edge rival on Step 1 graded figures only (unweighted hard-argmax 3-class BBSE on BLQ-04: 28.96% in-sample / 28.39% split vs band 30.12 to 32.61%; call unchanged at EUR 19.2M), settleable cleanly in `submission.md` via either the conditioning refutation (`recall = 0.427, cond = 3.25`) or a slightly widened lower bound.
- **giveaways:** `none` (zero hits for the EUR 19.2M reserve, unit burdens, fleet reliability outputs, or statistical estimator names across PDF text, DOCX XML, XLSX XML, and CSV files; all distractor files show near-zero correlation with operational outcomes).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, supplementary answers (covering both requested deliverables, all 21 fleet-by-step projections with bands, and all held-out 2026 verification checks), step-by-step solution (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid-route entries and 2 tempting wrong approaches) all contain concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 files in `inputs/` match Veltro AeroPropulsion S.p.A., Charter `VAP-WRP-2027`, the 7 Italian operator fleets (`TOR-01` through `TRS-07`), the 3 OEM teardown reference cells (`CELL-ALP`, `CELL-PAD`, `CELL-ADR`), the 2024 to 2026 archive window (freeze date 31 December 2026), and the `APPROVED_2027` vs `DRAFT_2026` schedules in `fleet_operating_plan_2027.xlsx`.

---

## Part A: Solution Correctness and Gate A

### A.1 Archive Conformance and Data Grain Verification

Every archive cleaning and conformance rule in `VAP_WRP_2027_Charter.pdf` Section 1.2 and `board_warranty_committee_minutes_nov2026.docx` Item 3 was verified directly from `inputs/`:

| Source File | Raw Rows | Duplicates Dropped | Legacy Q1-2024 Codes Remapped | Retained Clean Rows | Author Claim Match |
|---|---:|---:|---:|---:|---|
| `oem_teardown_reference_2024_2026.csv` | 12,000 | 0 | 0 | 12,000 (4,000/cell) | Exact (`CELL-ALP` 57.75% spall / 8.95% crack; `CELL-PAD` 25.80% / 20.75%; `CELL-ADR` 5.80% / 37.725% -> 37.72% half-to-even; pooled crack 22.475% -> 22.48%) |
| `blade_ndi_telemetry_2024_2026.csv` | 147,517 | 517 (exact = key) | 12,181 (post-dedup; 12,225 raw) | 147,000 (21,000/fleet) | Exact |
| `borescope_work_orders_2024_2026.csv` | 200,105 | 633 (exact = key) | 16,562 (post-dedup; 16,621 raw) | 199,472 (28,496/fleet; 1,096 days x 26/day) | Exact (contiguous `lot_seq` 1..28,496, monotonic `shop_date`) |
| `borescope_audit_results_2024_2026.csv` | 14,856 | 62 (exact = key) | 1,187 (post-dedup) | 14,794 (100% matched by `work_order_id`) | Exact (0 fleet mismatches; 2,269 / 14,794 = 15.34% logged next day) |
| `aog_fault_resolution_2024_2026.csv` | 44,816 | 0 (2,816 `AOG_INSPECTION_HOLD` excluded) | 3,007 ledger / 2,789 canonical | 42,000 episodes (6,000/fleet; 716 = 1.70% `OPEN_AT_FREEZE`) | Exact (every `episode_id` has 1 canonical row; every hold duration < canonical duration) |
| `fleet_operating_plan_2027.xlsx` | 14 (2 sheets) | 7 `DRAFT_2026` excluded | 0 | 7 `APPROVED_2027` fleet rows | Exact (all shares sum to 1.00; statutory multipliers 20 WOs/yr and 0.40 AOG/yr) |

### A.2 Independent Derivation vs Author Figures (Steps 1, 2, 3, and Combine)

All deciding figures were derived from `inputs/` using independent pure NumPy/SciPy/Statsmodels code before comparison:

| Fleet | S1 Crack % (Derived / Author) | S1 Band | S2 Borescope /1k (Derived / Author) | S2 Band | S3 AOG OVH % (Derived / Author) | S3 Band | Unit Burden EUR k (Derived / Author) | Tier & Alloc (EUR M) |
|---|---:|---|---:|---|---:|---|---:|---|
| `TOR-01` | 4.21 / 4.21 | 2.78 to 5.02 | 17.45 / 17.45 | 16.42 to 18.06 | 26.52 / 26.52 | 25.67 to 29.49 | 61.19 / 61.19 | Standard (1.2) |
| `MXP-02` | 6.02 / 6.02 | 4.85 to 6.64 | 56.55 / 56.55 | 54.79 to 58.31 | 30.03 / 30.03 | 28.84 to 31.13 | 108.83 / 108.84 | Enhanced (2.6) |
| `VCE-03` | 14.13 / 14.13 | 13.03 to 14.82 | 18.02 / 18.02 | 16.93 to 18.62 | 42.83 / 42.83 | 39.90 to 45.02 | 104.79 / 104.79 | Enhanced (2.6) |
| `BLQ-04` | 31.61 / 31.61 | 30.12 to 32.61 | 31.28 / 31.28 | 30.29 to 32.28 | 32.66 / 32.66 | 31.36 to 33.70 | 143.28 / 143.28 | Intensive (4.5) |
| `GOA-05` | 11.77 / 11.77 | 10.87 to 12.35 | 38.51 / 38.51 | 36.07 to 39.73 | 38.64 / 38.64 | 37.02 to 39.85 | 114.64 / 114.64 | Enhanced (2.6) |
| `VRN-06` | 6.22 / 6.22 | 5.07 to 7.19 | 7.98 / 7.98 | 7.59 to 8.29 | 20.35 / 20.35 | 19.17 to 21.38 | 48.12 / 48.12 | Standard (1.2) |
| `TRS-07` | 32.68 / 32.68 | 30.99 to 33.72 | 42.57 / 42.57 | 41.24 to 43.91 | 33.61 / 33.61 | 31.81 to 36.45 | 158.16 / 158.16 | Intensive (4.5) |
| **Total** | | | | | | | **2 Std + 3 Enh + 2 Int** | **EUR 19.2M** |

Notes on exact agreement:
- Step 1 `GOA-05` is `11.77%` at L2 penalty `1.0` (`11.78%` at `1e-4`); all other six fleets match to `0.00%`.
- Step 2 `hajek_pf_13_binned_m2` (`streak_bin = min(streak_clean, 8)` for `m5 <= 1` [9 bins] plus `streak_clean in {0..3}` for `m5 >= 2` [4 bins]) reproduces all 7 fleets to `0.00` and all 5 empirical history regimes to 4 decimal places (`0.0588` reduced / `24.56` per 1k; `0.1432` caution; `0.2883` tightened; `0.7431` immediate re-check; `0.9584` containment / `411.03` per 1k).
- Step 3 exact 0.1-day per-fleet Aalen-Johansen with last-20 event-time tail closure reproduces all 7 fleets to `0.00%`, plus unclosed AJ (`VCE-03 = 39.96%`, residual `S_noW = 3.77%`; `TRS-07 = 33.15%`, residual `S_noW = 0.57%`) to `0.00%`.
- All 21 stated bands exceed `+-3.0%` relative width around the golden estimate (minimum relative half-width across all 21 bands is `3.11%` on MXP-02 Step 2).

### A.3 Verification of Held-Out 2026 Checks, Diagnostic Claims, and Error Ratios

- **Step 1 5-fold OEM CV (seed 61,606):** Reproduced AUC `0.8699` (author `0.870`), 10-bin ECE `0.0060` uniform / `0.0069` quantile (author `0.0068`). Across alternate seeds `12345` and `77777`: AUC `0.8699` and `0.8700`, ECE `0.0073` and `0.0074` (uniform) / `0.0074` and `0.0055` (quantile).
- **Step 1 OEM LOCO 3-class prevalence RMSE:** Reproduced `0.83%` for 3-class conditional SLD-EM (author `0.83%`), `13.61%` for calibrated discriminative (author `13.60%`), and `9.77%` for binary conditional SLD-EM (author `9.78%`).
- **Step 1 2026 commercial unlabeled 3-channel `Z | (fleet, C)` moment RMSE:** Reproduced `0.0231` for 3-class conditional SLD-EM (author `0.0231`), `0.1269` discriminative (`0.1270`), `0.1798` binary conditional SLD-EM (`0.1798`), and `0.9307` unconditional 3-class SLD-EM (`0.9306`).
- **Step 2 2026 `(streak_bin, m5)` propensity calibration RMSE (2024 to 2025 fit scored on 2026):** Reproduced `0.1265` for 13-cell `(streak_bin, m5)` (author `0.1264`), `0.5422` for module GLM (`0.5413`), `0.4228` for binary CSP-1 `K = 8` (`0.4228`), `0.3938` for joint day-HMM 2s (`0.4050`), and `0.3556` for joint day-HMM 3s (`0.3090`; small EM local-optimum difference, ~3x worse than `0.1265`).
- **Step 2 2026 same-day jump on reduced-start days:** Reproduced `0.0667` (`n = 930` WOs before first rejection) jumping `11.36x` to `0.7571` (`n = 70` immediately following WOs) (author `0.0667`, `0.7571`, `11.36x`).
- **Step 3 21 covariate balance tests (`OEM_LEASE_SWAP` vs non-swapped resolved):** All 21 fleet-level KS (engine cycles, ambient temperature) and chi-square (install year) tests non-significant; minimum p-value `0.1820` on VCE-03 engine cycles (author `0.182`).
- **Step 3 pooled duration-quartile curve & Weibull shapes:** Pooled `P(HEAVY_OVERHAUL | exit in {R, L}, quartile)` reproduced `35.08%, 33.36%, 29.42%, 29.40%` (author `35.07%, 33.37%, 29.55%, 29.34%`; minor 0.1-day tie boundary difference) while individual fleets exhibit strong opposite-signed slopes (`VCE-03`: 0.56% to 66.67%, fitted Weibull `k_CLR = 0.74, k_OVH = 2.97`; `GOA-05`: 96.64% to 20.36%, `k_CLR = 2.68, k_OVH = 0.79`).
- **Step 3 2026 per-fleet duration-quartile RMSE:** Reproduced `2.69%` (Weibull non-proportional cause-specific hazards; `3.13%` empirical quartile) vs author `2.74%`, `24.25 to 24.38%` complete-case deletion (`24.24%`), `24.47%` shared-baseline Cox PH (`24.34%`), and `30.89 to 31.08%` Fine-Gray CIF (`31.16%`).
- **Composite normalized error ratios:** Arithmetic mean of `(F1/0.0231, F2/0.1264, F3/2.74)` reproduces `1.00` Golden, `5.85` Trap A, `6.21` Rigorous Standard, and `6.37` Trap B identically.

### A.4 Verification of All Valid Routes, Shortcuts, and Combine Drop Claims

- **All 36 listed valid routes (12 per step):**
  - *Step 1 (12 routes):* 3c SLD-EM logit (`4.21, 14.13, 31.61`), quad (`4.36, 14.28, 31.32`), ridge (`4.02, 14.00, 31.78`), recent 2025 to 2026 NDI+OEM (`4.74, 14.55, 30.17`) or recent NDI (`4.10, 14.23, 31.65`), prior-balanced soft BBSE (`3.84, 14.28, 31.30`), prior-balanced hard BBSE (`4.52, 14.72, 32.33`), 9-bin probability-simplex OLS (`4.58, 14.53, 30.30`), 9-bin GLS (`4.34, 14.43, 30.81`), RLLS (`3.79, 14.18, 30.60`), 3D MVN MLE (`4.67, 14.48, 31.60`), 2D LDA-KDE MLE (`3.50, 13.52, 31.44`), and 3D moment-matching (`3.28, 13.71, 31.46`). **All 12 routes land inside every stated Step 1 band and preserve the EUR 19.2M call.**
  - *Step 2 (12 routes):* Hajek 13-cell IPW (`56.55, 38.51, 42.57`), HT 13-cell IPW (`56.55, 38.55, 42.43`), direct post-stratification (`56.47, 38.43, 42.66`), pooled-pi IPW (`56.21, 38.48, 42.52`), 5-stage IPW (`56.68, 38.52, 42.88`), logistic IPW (`56.79, 38.53, 42.65`), spline IPW (`56.49, 38.60, 42.29`), tree IPW (`56.43, 38.42, 42.21`), bagged-tree RF IPW at base seed `61,130` (`56.42, 38.42, 42.48`) and alternate seeds `10001` (`56.35, 38.42, 42.54`) and `88888` (`56.39, 38.44, 42.42`), AIPW (`56.54, 38.53, 42.43`), unit-sequence MAR-HMM 2s (`57.82, 36.11, 42.75`), and converged MAR-HMM 3s (`56.46, 36.21, 42.74`; converged VCE-03 `16.98` inside `[16.93, 18.62]`). **All 12 routes land inside every stated Step 2 band and preserve the EUR 19.2M call.**
  - *Step 3 (12 routes + recent AJ):* Closed 0.1d AJ (`42.83, 26.52, 38.64`), unclosed 0.1d AJ (`39.96, 26.52, 38.64`), daily PL (`43.27, 26.61, 38.34`), daily exp (`43.62, 27.08, 38.10`), 3-day piecewise (`41.28, 26.48, 38.59`), 5-day piecewise (`40.36, 26.49, 38.94`), 7-day piecewise (`40.34, 26.29, 38.87`), 12-bin quantile piecewise-exp (`41.25, 26.19, 39.46`), Weibull MLE (`42.11, 26.32, 39.39`), Log-logistic MLE (`43.56, 28.79, 39.70`), Log-normal MLE (`44.97, 29.44, 38.31`), smooth log-time natural cubic spline Poisson GLM (`43.84, 26.64, 38.70`), and recent 2025 to 2026 AJ (`44.05, 25.83, 38.82`). **All 13 routes land inside every stated Step 3 band and preserve the EUR 19.2M call.**
- **All Step-by-Step hurried/shortcut figures and Combine drop totals:**
  - *Step 1 shortcuts:* Calibrated `P_ref(D=2|Z,C)` -> TOR-01 `22.61%` (author `22.67%`), BLQ-04 `19.53%` (`19.49%`); raw ultrasonic `z1 > 1.9775` -> TOR-01 `36.77%` (`36.77%`); binary cond SLD-EM -> TOR-01 `14.02%` (`14.03%`), quad `13.19%` (`13.02%`), binary BBSE `15.64%` (`15.65%`), BLQ-04 `23.18%` (`23.17%`); unconditional 3c SLD-EM -> TOR-01 `63.39%` (`63.39%`), BLQ-04 `0.00%` (`0.02%`); pooled-classifier `p >= 0.5` sensitivity-only gross-up -> TOR-01 `27.04%` (`27.01%`).
  - *Step 2 shortcuts:* Raw audited `MXP-02 = 182.54` (`182.54`); module GLM `MXP-02 = 182.40` (`182.40`), `TRS-07 = 103.91` (`103.91`); binary CSP-1 `c < K` misses MXP-02, GOA-05, and TRS-07 across all `K = 1..12` (`K = 8`: `75.39, 43.65, 50.84` exact); single-lag prev-reject IPW `MXP-02 = 120.90`, `TRS-07 = 77.37` (exact); forward-gap `MXP-02 = 19.15` (exact); day-HMM 2s `47.53, 18.16, 27.46` (`47.62, 18.18, 26.95`); day-HMM 3s `43.16, 16.44, 22.67` (`40.63, 16.40, 22.38`).
  - *Step 3 shortcuts:* Complete-case deletion `VCE-03 = 18.74%`, `GOA-05 = 59.19%` (exact); raw `OVH / all` `VCE-03 = 8.72%` (exact); Fine-Gray CIF `VCE-03 = 8.94%`, `GOA-05 = 26.93%` (exact); shared-baseline Cox PH `VCE-03 = 19.78%`, `TOR-01 = 19.65%`, `GOA-05 = 60.96%` (exact); 2-bin median-duration post-stratification `VCE-03 = 23.47%` / `23.04%`, `GOA-05 = 56.83%` / `56.99%` (`23.45%, 56.98%`); Manski upper bound `GOA-05 = 81.62%` (exact).
  - *Combine drop & trap totals:* Drop S1->discrim `EUR 23.9M` (TOR-01 `101.67k`, BLQ-04 `116.70k`, 5 flips); Drop S1->bin SLD `EUR 18.7M` (TOR-01 `82.77k`, BLQ-04 `124.73k`, 2 flips); Drop S2->GLM `EUR 23.0M` (MXP-02 `234.68k`, GOA-05 `137.29k`, 2 flips); Drop S2->day-HMM 2s/3s `EUR 17.3M` (BLQ-04 `126.39k` / `125.20k`, 1 flip); Drop S3->cc deletion `EUR 19.7M` (VCE-03 `73.47k`, GOA-05 `141.36k`, 2 flips); Drop S3->shared Cox `EUR 21.6M` (VCE-03, GOA-05, MXP-02 flip); Drop S3->Fine-Gray `EUR 15.9M` (VCE-03, TRS-07 flip); Pair drops S1+S2 `EUR 27.7M`, S1+S3 `EUR 23.9M`, S2+S3 `EUR 21.6M`; Rigorous Standard (`disc+GLM+cc`) `EUR 25.8M` (4 flips); Trap A (`disc+dayHMM2s+cc`) `EUR 22.0M` (6 of 7 flips); Trap B (`binSLD+dayHMM3s+Cox`) `EUR 17.3M` (flips TRS-07 to Enhanced). **Every single drop/trap reserve total matches identically.**

---

## Part B: Determinism and Gates B to E

### B.1 Committed Answer and Deciding Steps

- **Committed recommendation:** Set EUR 19.2 million in total 2027 statutory engine warranty reserves under `VAP-WRP-2027`: Standard Tier (EUR 1.2M) for `TOR-01` and `VRN-06`; Enhanced Tier (EUR 2.6M) for `MXP-02`, `VCE-03`, and `GOA-05`; Intensive Tier (EUR 4.5M) for `BLQ-04` and `TRS-07`.
- **Three independent deciding steps (disjoint operational archives):**
  1. *Step 1 (`oem_teardown_reference_2024_2026.csv` + `blade_ndi_telemetry_2024_2026.csv`):* 3-class conditional label-shift quantification per duty regime separating `SUBSURFACE_CRACK` from shifting benign `COATING_SPALL` and `INTACT`.
  2. *Step 2 (`borescope_work_orders_2024_2026.csv` + `borescope_audit_results_2024_2026.csv`):* Multi-stage sequential-MAR adjustment for adaptive `lot_seq` inspection histories `(streak_bin, m5)`.
  3. *Step 3 (`aog_fault_resolution_2024_2026.csv`):* Per-fleet non-proportional cause-specific competing-risk survival right-censoring expired `OEM_LEASE_SWAP` and `OPEN_AT_FREEZE`.

### B.2 Comprehensive 19-Row Fork Battery (All Run in Code)

| # | Fork / Choice Point | Source | Key Recomputed Figures | Any Graded Figure Leaves Band? | Call / Tier Flips? | Pin / Resolution |
|---|---|---|---|---|---|---|
| 1 | Reserve allocation basis: `active_insured_engines * unit_burden` vs flat statutory tier allocation | Choice point | Total EUR 138.87M vs EUR 19.2M | Yes (total reserve) | Yes (total) | **Stated pin:** Charter Sec. 1.3 prose and table assign flat EUR 1.2M / 2.6M / 4.5M per tier and sum the seven fleet allocations. |
| 2 | Scope: include 3 OEM cells (`CELL-ALP/PAD/ADR`) vs exclude | Choice point | 10 vs 7 facilities | Yes (scope) | Yes | **Stated pin:** Charter Sec. 1.1 & Minutes Item 2 explicitly exclude OEM labs from commercial reserve tiering. |
| 3 | Operating plan version: `DRAFT_2026` vs `APPROVED_2027` | Choice point | S1 BLQ-04 31.32%, TRS-07 32.28%; S2 TRS-07 41.50; burden min margin 12.80k | No (all 14 in band) | No (0 flips, EUR 19.2M) | **Stated pin:** Prompt ("approved 2027 operating schedule"), Charter Sec. 1.2, and Minutes Item 3 mandate `APPROVED_2027` and exclude `DRAFT_2026`. |
| 4 | Operating mix source: empirical 2024 to 2026 historical mixes vs `APPROVED_2027` | Choice point | S1 BLQ-04 31.46%, TRS-07 32.47% | No | No (0 flips, EUR 19.2M) | **Stated pin:** Charter Sec. 2.1 and 2.2 require weighting by each fleet's `APPROVED_2027` duty-regime and module-class mix. |
| 5 | Archive deduplication: retain exact duplicates vs primary-key dedup | Choice point | S1 BLQ-04 31.65%, TOR-01 4.20% | No | No (0 flips, EUR 19.2M) | **Stated pin:** Charter Sec. 1.2 requires removing exact duplicate ingestion records once on primary keys. |
| 6 | Legacy Q1-2024 fleet codes: drop unmapped `IT-*` rows vs remap via crosswalk | Choice point | S1 GOA-05 12.19%; S2 MXP-02 58.89, VRN-06 8.69, TRS-07 40.69; S3 VCE-03 43.02% | Yes (S2 MXP-02, VRN-06, TRS-07) | No (0 flips, EUR 19.2M) | **Stated pin:** Charter Sec. 1.2 & Minutes Item 3 mandate remapping legacy Q1-2024 codes via `fleet_code_crosswalk.csv`. |
| 7 | AOG interim rows: keep `AOG_INSPECTION_HOLD` vs filter `{TERMINAL_EXIT, OPEN_AT_FREEZE}` | Choice point | S3 TOR-01 27.31%, VCE-03 43.62%, GOA-05 38.01% | No | No (0 flips, EUR 19.2M) | **Stated pin:** Charter Sec. 1.2 & Minutes Item 3 explicitly restrict to `record_status in {TERMINAL_EXIT, OPEN_AT_FREEZE}`. |
| 8 | AOG `OPEN_AT_FREEZE` spells (716 rows): drop vs right-censor at elapsed duration | Choice point | S3 TOR-01 26.16%, VCE-03 42.50%, GOA-05 38.90% | No (all 7 in band) | No (0 flips, EUR 19.2M) | **Stated pin & standard practice:** Charter Sec. 1.2 & 2.3 retain `OPEN_AT_FREEZE` at observed elapsed duration as administrative right-censoring. |
| 9 | Rounding before tiering: round unit burden to nearest EUR 1k vs unrounded cuts (`80.0k`, `130.0k`) | Choice point | Min margin EUR 13.00k (BLQ-04 = 143k) | No | No (0 flips, EUR 19.2M) | **Stated pin:** Charter Sec. 1.3 specifies unrounded comparison against EUR 80.0k and EUR 130.0k. |
| 10 | Step 1 target definition: pool `COATING_SPALL` + `SUBSURFACE_CRACK` vs `SUBSURFACE_CRACK` only | Choice point | TOR-01 66.62%, VCE-03 68.34%; EUR 31.5M | Yes (all 7 fleets) | Yes (5 flips) | **Stated pin:** Charter Sec. 2.1 strictly excludes `INTACT` and benign `COATING_SPALL`. |
| 11 | Step 1 estimator family: discriminative `P_ref(D=2|Z,C)` / binary `{0,1} vs {2}` SLD-EM / unconditional 3c SLD-EM / raw `z1` cutoff vs 3-class conditional label-shift | Box wrong approach + notes | Discrim: TOR-01 22.61%, BLQ-04 19.53% (EUR 23.9M); Bin SLD: TOR-01 14.02%, BLQ-04 23.18% (EUR 18.7M); Uncond: TOR-01 63.39% | Yes (all graded fleets) | Yes (2 to 5 flips) | **Standard practice + Charter Sec. 3.1 verification pin:** OEM LOCO RMSE 0.83% vs 13.61% / 9.77%; 2026 3-ch `Z|(fleet,C)` RMSE 0.0231 vs 0.1269 / 0.1798 / 0.9307. |
| 12 | Step 1 valid family + unweighted hard-argmax 3c BBSE (Lipton 2018 default) | Box valid route + rival | All 12 listed valid routes inside band; unweighted hard BBSE gives BLQ-04 28.96% (in-sample) / 28.39% (split), GOA-05 12.41% (in-sample) | Only unweighted hard BBSE leaves BLQ-04 band [30.12, 32.61] | No (0 flips; BLQ-04 136.20k to 137.45k, EUR 19.2M) | **Settled in blocks (`FIX_NOW`):** Unweighted OEM crack recall is 0.427 (`cond = 3.25` vs `2.44` balanced); address in `submission.md` (either note conditioning or widen BLQ-04 lower bound). |
| 13 | Step 2 audit clock: sort WOs by `audit_date` (15.34% next-day) vs `work_order_id` / `shop_date` `lot_seq` | Notes + choice point | MXP-02 69.81, GOA-05 40.49, TRS-07 47.85 | Yes (MXP-02, GOA-05, TRS-07) | No (0 flips, EUR 19.2M) | **Stated pin:** Charter Sec. 2.2 ("Work orders enter the shop sequentially by work-order sequence number and floor borescope inspection outcomes are keyed by `work_order_id`"). |
| 14 | Step 2 `streak_clean` boundary initialization: `init_streak = 0` vs `init_streak = 8` | Choice point | TOR-01 17.05, MXP-02 57.35, BLQ-04 31.65, TRS-07 43.11 | No (all 7 in band) | No (0 flips, EUR 19.2M) | **Invariant:** Both initializations stay inside every stated Step 2 band (difference <= 0.80 per 1k across 28,496-order sequences). |
| 15 | Step 2 estimator family: module GLM / day-level `(N_insp,d, R_d)` 2s & 3s Binomial HMM / day-nonparam / binary CSP-1 `c<K` / 1-step prev-reject / forward-gap vs multi-stage MAR IPW/AIPW/unit-MAR-HMM | Box wrong approach + notes | GLM MXP-02 182.40 (EUR 23.0M); day-HMM 2s/3s BLQ-04 14.39/13.20 (EUR 17.3M); binary K=8 MXP-02 75.39; prev-rej 120.90; fwd-gap 19.15 | Yes (all graded fleets) | Yes (1 to 2 flips) | **Standard practice + Charter Sec. 3.1 verification pin:** 2026 `(streak_bin, m5)` RMSE 0.1265 vs 0.5422 GLM / 0.3938 day-HMM 2s / 0.3556 day-HMM 3s / 0.4228 binary K=8; 2026 same-day 11.36x jump (0.0667 to 0.7571) directly refutes day exchangeability. |
| 16 | Step 3 estimator family: complete-case `W` deletion / Fine-Gray CIF / shared-baseline Cox PH / 2-bin split vs per-fleet non-proportional cause-specific survival (AJ, piecewise, Weibull/Log-logistic/Log-normal, spline Poisson) | Box wrong approach + notes | CC del VCE-03 18.74%, GOA-05 59.19% (EUR 19.7M); Cox PH VCE-03 19.78%, GOA-05 60.96% (EUR 21.6M); Fine-Gray VCE-03 8.94% (EUR 15.9M) | Yes (all graded fleets) | Yes (2 to 3 flips) | **Charter Sec. 2.3 & 3.1 + standard practice:** `OEM_LEASE_SWAP` expires 31 Dec 2026; opposite fleet Weibull shapes (`k_CLR=0.74, k_OVH=2.97` vs `2.68, 0.79`); 2026 per-fleet quartile RMSE 2.69% vs 24.25% CC / 24.47% Cox / 30.89% Fine-Gray. |
| 17 | Step 3 AJ tail closure: unclosed (`k=0`) vs `k=10, 20, 50, 100` last event times | Choice point | VCE-03 39.96% to 43.04%; TRS-07 33.15% to 33.61% | No (all inside band) | No (0 flips, EUR 19.2M) | **Invariant:** All tail-closure variants (including pure unclosed AJ) sit inside stated bands `[39.90, 45.02]` and `[31.81, 36.45]`. |
| 18 | Estimation time window: recent 2025 to 2026 and 2026-only vs full stationary 2024 to 2026 archive | Choice point | S1 25-26 all in band (2026-only BLQ-04 32.91%, GOA-05 12.73%); S2 25-26 TRS-07 37.76 (2026-only VRN-06 1.50 from 1 reject); S3 25-26 & 2026-only all in band | S1/S2 2026-only & S2 25-26 leave band due to sparse burst noise | No (0 flips even if all 3 steps use 2026-only [min margin 9.84k] or 25-26 [11.61k]) | **Data stationarity + Charter/Minutes pin:** All archives are stationary across 2024 to 2026 (NDI year ANOVA `p >= 0.064`; borescope bursts are rare Markovian events, e.g., VRN-06 has only 15 rejects in 3 yrs and 1 in 2026); Minutes Item 4 & Charter Sec. 3.1 designate the closed 2024 to 2026 archive for estimation and 2026 for historical verification. |
| 19 | Random seeds: Step 1 5-fold OEM CV (`61606` vs `12345`, `77777`) & Step 2 RF propensity IPW (`61130` vs `10001`, `88888`) | Reproducibility | CV AUC 0.8699 to 0.8700; RF MXP-02 56.35 to 56.42, GOA-05 38.42 to 38.44, TRS-07 42.42 to 42.54 | No (all in band) | No (0 flips, EUR 19.2M) | **Seed-invariant:** Both seeds are explicitly stated and reproduce identically across alternate seeds. |

### B.3 Strongest Rival Assessment

For each deciding step, the most rigorous standard design the pack affords outside the author's primary estimator was tested:
- **Step 1:** 3D Multivariate-Gaussian Mixture MLE (`TOR-01 4.67%, VCE-03 14.48%, BLQ-04 31.60%`), 2D LDA-projected KDE Mixture MLE (`3.50%, 13.52%, 31.44%`), and prior-balanced 9-bin GLS BBSE (`4.34%, 14.43%, 30.81%`). All agree with golden inside every Step 1 band. The most tempting wrong rival (binary `{0,1} vs {2}` conditional SLD-EM) is decisively refuted by `oem_teardown_reference_2024_2026.csv` LOCO RMSE (`9.77%` vs `0.83%`) and 2026 unlabeled `Z | (fleet, C)` moment RMSE (`0.1798` vs `0.0231`).
- **Step 2:** Doubly-robust AIPW (`MXP-02 56.54, GOA-05 38.53, TRS-07 42.43`) and unit-sequence ignorable-MAR 2-state/3-state HMM MLE (`MXP-02 57.82/56.46, GOA-05 36.11/36.21, TRS-07 42.75/42.74`). All agree with golden inside every Step 2 band. The most tempting wrong rival (joint `(N_insp,d, R_d)` day-level 2-state/3-state Binomial HMM) is decisively refuted by `borescope_work_orders_2024_2026.csv` + `borescope_audit_results_2024_2026.csv` 2026 same-day jump (`11.36x`, `0.0667` to `0.7571`, refuting within-day exchangeability `1.00x`) and 2026 13-cell propensity calibration RMSE (`0.3938` / `0.3556` vs `0.1265`).
- **Step 3:** Per-fleet parametric Weibull / Log-logistic / Log-normal cause-specific hazard MLEs and smooth log-time natural cubic spline Poisson hazard GLM. All agree with golden inside every Step 3 band. The most tempting wrong rivals (complete-case deletion after observing covariate balance `min p = 0.1820`, and shared-baseline Cause-Specific Cox PH misled by flat pooled quartiles `35.08%` to `29.40%`) are decisively refuted by opposite-signed per-fleet duration slopes in `aog_fault_resolution_2024_2026.csv` (`VCE-03`: 0.56% to 66.67%; `GOA-05`: 96.64% to 20.36%) and 2026 per-fleet duration-quartile RMSE (`24.25%` / `24.47%` vs `2.69%`).

### B.4 Prompt-Instruction Replay and Literal Population Check (Gates D & E)

Every sentence in `prompt.txt` was replayed literally:
1. *"What total 2027 statutory engine warranty reserve in euros should Veltro AeroPropulsion S.p.A. set across its Italian operator fleets, and what reserve tier applies to each?"* -> Literal population is the 7 Italian operator fleets in `fleet_code_crosswalk.csv` (`facility_type = OPERATOR_FLEET`), explicitly confirmed by Charter Sec. 1.1 and Minutes Item 2 (excluding the 3 OEM labs). Author answers directly with EUR 19.2 million and exact tier for each of the 7 fleets. Match.
2. *"Base tier placement on the 2027 Warranty Reserve Pool Charter and put the fleet-level reserve schedule, tier assignments, and unit reserve burdens in a CSV."* -> Literal obedience uses `VAP_WRP_2027_Charter.pdf` cost weights (`2.2`, `1.0`, `1.3`), unrounded cuts (`EUR 80.0k`, `EUR 130.0k`), flat tier allocations (`EUR 1.2M`, `2.6M`, `4.5M`), and outputs all requested fields in the CSV (`vap_2027_reserve_allocation.csv`). Match.
3. *"Include an accompanying workbook detailing the 2027 critical subsurface crack prevalence, shop borescope rejection rate per thousand work orders, and unscheduled heavy overhaul probability for every fleet under the approved 2027 operating schedule."* -> Literal obedience filters `fleet_operating_plan_2027.xlsx` to `APPROVED_2027`, computes all three named native-unit quantities for all 7 fleets, and delivers them in the Excel workbook (`vap_2027_warranty_reserve_model.xlsx`) alongside Charter Sec. 3.2's 2026 verification checks and tier sensitivity. Match.

### B.5 Margin Robustness and 1,728 Cartesian Crosses

Across all `12 x 12 x 12 = 1,728` Cartesian combinations of the 12 valid estimators per step recomputed live from `inputs/`:
- **Tier flips:** `0` out of `1,728`.
- **Per-fleet unit reserve burden ranges (EUR k/engine) and margin-to-half-spread ratios:**
  - `TOR-01` (Standard < 80k): golden `61.19k` (margin `18.81k`), 1,728-cross range `[58.23, 66.26]` (half-spread `4.01k`, ratio `4.69x`, worst margin `13.74k`).
  - `MXP-02` (Enhanced 80 to 130k): golden `108.83k` (margin `21.17k`), range `[106.37, 112.58]` (half-spread `3.11k`, ratio `6.82x`, worst margin `17.42k`).
  - `VCE-03` (Enhanced 80 to 130k): golden `104.79k` (margin `24.79k`), range `[98.40, 109.07]` (half-spread `5.34k`, ratio `4.64x`, worst margin `18.40k`).
  - `BLQ-04` (Intensive >= 130k): golden `143.28k` (margin `13.28k`), range `[138.95, 145.94]` (half-spread `3.49k`, ratio `3.80x`, worst margin `8.95k`; even across the theoretical worst corner of all three stated bands `[137.32, 147.83]`, ratio is `2.53x` and worst margin is `7.32k`).
  - `GOA-05` (Enhanced 80 to 130k): golden `114.64k` (margin `15.36k`), range `[110.36, 117.16]` (half-spread `3.40k`, ratio `4.52x`, worst margin `12.84k`; stated-band corner ratio `2.90x`).
  - `VRN-06` (Standard < 80k): golden `48.12k` (margin `31.88k`), range `[46.24, 51.42]` (half-spread `2.59k`, ratio `12.32x`, worst margin `28.58k`).
  - `TRS-07` (Intensive >= 130k): golden `158.16k` (margin `28.16k`), range `[155.20, 163.01]` (half-spread `3.91k`, ratio `7.21x`, worst margin `25.20k`).
- Every fleet margin exceeds `2.5x` even against the widest band-box half-spread (`3.8x+` across the 1,728 Cartesian grid). No thin-margin warning applies.

### B.6 Gate B Vocabulary Grounding and Giveaways

- **Distinctive terms in Final Recommendation:** Every key term (`Veltro AeroPropulsion`, `VAP-WRP-2027`, `Standard Tier`, `Enhanced Tier`, `Intensive Tier`, all 7 fleet codes, `subsurface crack`, `borescope rejection`, `heavy overhaul`, `OEM_LEASE_SWAP`, `APPROVED_2027`, `statutory engine warranty reserve`) appears directly in `VAP_WRP_2027_Charter.pdf`, `board_warranty_committee_minutes_nov2026.docx`, and `fleet_operating_plan_2027.xlsx`.
- **Giveaways & Distractors:** Zero hits for golden figures or named statistical methods in any shipped document XML/PDF text. Distractor files (`regional_airfield_weather_2024_2026.csv`, `jet_fuel_and_lubricant_index_2024_2026.csv`, `spare_engine_transport_tariffs_2024_2026.xlsx`) contain realistic background operations data with near-zero correlation to outcomes (`|r| <= 0.043` between airfield weather and AOG outcomes) and no hidden rules.

---

## Fix

- **Where:** `solution` (`submission.md`) ONLY.
- **Prompt changes:** `none`.
- **Input files changes:** `none`.
- **Exact answer-block edits required for `FIX_NOW`:**
  1. **Step-by-Step, Independent step 2, item 3 (make the 13-cell propensity grid self-rebuilding without guessing):** Replace `"across the 13 (streak_bin, m5 >= 2) history cells per fleet"` with `"across the 13 (streak_bin, m5 >= 2) history cells per fleet (9 bins streak_clean in {0..7, 8+} when m5 <= 1 plus 4 bins streak_clean in {0..3} when m5 >= 2)"`.
  2. **Step-by-Step, Combine, paragraph 3 (remove unexplained internal code labels and variant count):** Replace `"All 48 named variants and all 1,728 Cartesian combinations across the 12 valid estimators per step preserve the exact seven-fleet tier vector and EUR 19.2 million total (0 flips). Both the thinnest absolute golden margin and the thinnest margin-to-spread ratio sit on BLQ-04 at EUR 13.28 thousand per engine (3.10x its 48-variant family half-spread; next closest GOA-05 at EUR 15.36 thousand and 3.20x), and the worst Cartesian margin across all 1,728 crosses is EUR 8.08 thousand per engine on BLQ-04 (v4_3c_sld_recent + v11_mar_hmm_2s + v6_pw_7day)."` with plain-English wording referencing the 36 listed single-step valid routes and all 1,728 Cartesian combinations (naming `"recent 2025 to 2026 3-class SLD-EM + unit-sequence 2-state MAR-HMM + 7-day piecewise-constant hazard"`, or reporting the directly reproducible 1,728-cross half-spread ratios `3.80x` on BLQ-04 / `4.52x` on GOA-05 and worst Cartesian margin `EUR 8.08k to 8.95k` on BLQ-04, with zero internal variable names like `v4_3c_sld_recent` or undefined `48 named variants`).
  3. **Supplementary Questions 1d & Alternatives #1 (close unweighted hard-argmax 3-class BBSE band edge on BLQ-04):** Either (a) add a brief parenthetical in Alternatives #1 noting why 3-class hard-argmax BBSE uses prior-balancing (`unweighted OEM hard-argmax has 0.427 crack recall and confusion-matrix condition number 3.25 in STANDARD_CRUISE vs 2.44 prior-balanced, adding finite-sample variance while still keeping BLQ-04 in Intensive Tier at EUR 136.2k to 137.5k`), OR (b) widen BLQ-04's Step 1 lower band bound from `30.12%` to `28.35%` (still >3 percentage points above the closest wrong method, binary hard BBSE `25.24%`, and >5 pp above binary conditional SLD-EM `23.18%`). Option (a) is preferred if keeping the tight `30.12 to 32.61%` band, or both together.
  4. **Step-by-Step & Alternatives minor reproducibility clarifications:**
     - In Step 1.3, specify `"pooled-classifier sensitivity-only gross-up (p >= 0.5 / sensitivity, inflating TOR-01 to 27.01%)"` so the shortcut reproduces unambiguously (`27.04%` multinomial / `27.11%` binary).
     - In Step 3.3, specify `"coarse two-bin median-duration post-stratification (VCE-03 23.45%, GOA-05 56.98%)"` to distinguish it cleanly from 2-bin piecewise-exponential survival (`30.56%, 45.00%`).
     - In Alternatives #5, update Weibull MLE GOA-05 from `39.63%` to exact adaptive quadrature `39.39%` (matching VCE-03 `42.11%` and TOR-01 `26.32%`).
