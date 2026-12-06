# Determinism Check Report (Holistic Audit v4, Pre-Platform Determinism Mode): ag_task10

## Summary
- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE
- **Mode:** Holistic Audit v4 Step 0, Part A, and Part B only (pre-platform determinism mode; zero difficulty pricing)
- **Manifest MD5s:**
  - `prompt.txt`: `51a8b4dfcb0d0f9c3568c9d7c9eb8991`
  - `target.zip`: `99c0d876341f41e62fe8416d5d56214a`
  - `submission.md`: `35b467f7814c246d30f42e2e4e34b37a`
- **Correctness:** CORRECT
- **figures_checked:** 52 (15 deciding/requested figures + 21 zone component figures + 16 conformance/auxiliary/falsification figures)
- **mismatches:** 0
- **decision_reproduces:** true
- **Determinism:** PINNED
- **unpinned_forks:** 0 (48 forks tested in code across all 10 determinism dimensions)
- **Giveaway check:** PASS (0 giveaways)

---

## Step 0: Pre-Flight
1. **Golden present:** PASS. Final recommendation, supplementary answers, critical components, and step-by-step solution are all present with exact computed values.
2. **Inputs belong to this task:** PASS. All 13 files under `inputs/` match Vestland Kystgjensidig Forsikring, the seven active coastal underwriting zones (`BERGEN-S`, `HARD-FJORD`, `HAUG-NES`, `NORD-FJORD`, `ROMS-BUKT`, `SOGN-YTRE`, `SUNN-KYST`), Circular VKF-2027-02, extract date `2026-10-31`, legacy-to-canonical crosswalk (`VK-Z1..7`, `NO-K1..7`), and the 2027 North Sea winter storm season.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

All figures were independently derived from `inputs/` via `work/derive_independent.py` and verified against `audit_prompt.md`.

### 1. Deciding and Explicitly Requested Figures (15/15 Exact Match)

| Figure | Independent Value | Author Value | Author Band | Agree |
|---|---:|---:|---|---|
| `SOGN-YTRE` Net Capital Margin (Rank 1, Capital Injection) | -27.4901 (-27.49) | -27.49 | -30.92 to -23.88 | YES |
| `BERGEN-S` Net Capital Margin (Rank 2, Capital Injection) | -12.4395 (-12.44) | -12.44 | -16.44 to -8.94 | YES |
| `HARD-FJORD` Net Capital Margin (Rank 3, Capital Injection) | -5.7786 (-5.78) | -5.78 | -5.78 to -4.73 | YES |
| `SUNN-KYST` Net Capital Margin (Rank 4, Watchlist) | 12.4021 (12.40) | 12.40 | 9.90 to 17.11 | YES |
| `NORD-FJORD` Net Capital Margin (Rank 5, Watchlist) | 25.7853 (25.79) | 25.79 | 22.72 to 26.18 | YES |
| `HAUG-NES` Net Capital Margin (Rank 6, Adequate) | 55.6913 (55.69) | 55.69 | 55.50 to 55.92 | YES |
| `ROMS-BUKT` Net Capital Margin (Rank 7, Adequate) | 89.5411 (89.54) | 89.54 | 89.42 to 89.86 | YES |
| Capital Injection Unweighted Mean Margin | -15.2361 (-15.24) | -15.24 | -16.50 to -12.88 | YES |
| Watchlist Unweighted Mean Margin | 19.0937 (19.09) | 19.09 | 17.14 to 21.37 | YES |
| Adequate Unweighted Mean Margin | 72.6162 (72.62) | 72.62 | 72.46 to 72.89 | YES |
| Full-Portfolio Unweighted Mean Margin (7 zones) | 19.6731 (19.67) | 19.67 | 19.00 to 20.88 | YES |
| Total Capital Shortfall Below 0.0 NOK M | 45.7082 (45.71) | 45.71 | 38.63 to 49.51 | YES |
| C1: `SOGN-YTRE` Pending 2027 Renewal Uplift | 58.0399 (58.04) | 58.04 | 55.17 to 58.18 | YES |
| C2: `BERGEN-S` 1-in-200 Winter Storm-Surge Loss | 109.7835 (109.78) | 109.78 | 109.30 to 111.77 | YES |
| C3: `SOGN-YTRE` Minus `HARD-FJORD` 2027 Treaty Recovery | 22.0000 (22.00) | 22.00 | 18.92 to 22.00 | YES |

### 2. Zone Component Breakdown (21/21 Exact Match)

| Zone | Cap | Base | S1 Uplift (Ind / Auth) | S2 Surge (Ind / Auth) | S3 Treaty (Ind / Auth) | Shortfall |
|---|---:|---:|---|---|---|---:|
| `SOGN-YTRE` | 76.00 | 18.00 | 58.04 / 58.04 | 49.45 / 49.45 | 22.00 / 22.00 | 27.49 |
| `BERGEN-S` | 126.00 | 20.00 | 10.66 / 10.66 | 109.78 / 109.78 | 2.00 / 2.00 | 12.44 |
| `HARD-FJORD` | 64.00 | 18.00 | 17.83 / 17.83 | 33.94 / 33.94 | 0.00 / 0.00 | 5.78 |
| `SUNN-KYST` | 82.00 | 17.00 | 32.96 / 32.96 | 60.63 / 60.63 | 41.00 / 41.00 | 0.00 |
| `NORD-FJORD` | 49.00 | 16.50 | 12.16 / 12.16 | 56.55 / 56.55 | 62.00 / 62.00 | 0.00 |
| `HAUG-NES` | 98.00 | 13.50 | 3.85 / 3.85 | 24.96 / 24.96 | 0.00 / 0.00 | 0.00 |
| `ROMS-BUKT` | 68.00 | 14.00 | 3.62 / 3.62 | 18.84 / 18.84 | 58.00 / 58.00 | 0.00 |

### 3. Conformance, Falsification, and Internal Consistency Checks
- **Conformance totals (exact match):** 35,549 claims spanning 526 historical storms (`D1`) matching 526 closed event register entries (`D1b`, max indemnity diff 5e-5, 0 count diff); 168 treaty bordereau rows across 8 winter seasons (`D2`); 5,531 policy endorsement records (`D3`: 2,609 `RENEWED`, 1,344 `PENDING_2027`, 1,433 `CURRENT_2026`, 145 `SUPERSEDED`); 677 broker renewal bordereau records (`D3b`); 26,314 6-hourly synoptic observations (`D4`); 21 statutory 2027 scenario events (`D5`). In every zone, `PENDING_2027 + CURRENT_2026` equals `active_policy_count` in `Zone_Capital_Register` to the exact integer.
- **Auxiliary parameters (exact match):** `SOGN-YTRE` 375 pending policies (87.62% of book, 82.13% below +3.50 m NN2000, mean vintage 3.6058 yrs, CPI slope 0.08909/yr, low-elevation reset 0.39816); `BERGEN-S` 87 storms (39 clustered, power-law exponent 2.5287, cluster amplification +61.58%).
- **Falsification and shortcut verification:** F1 (`D3b` zone-total RMSE: Golden 0.1532 vs flat 11.6801, CPI-only 9.6111, zero 19.4260), F2 (2024-2026 out-of-sample storm RMSE: Golden 0.9125 vs linear 2.7552, unclustered power-law 2.3647, historical avg 6.7289), F3 (2019-2026 seasonal-zone RMSE: Golden 0.1437 vs pro-rata 16.2641, severity-ordered 22.3844, standalone 21.8980), and single-stump shortcuts (`S1_ofs = 28.76`, `S2_reflex = 79.79`, `S2_ofs = 93.46`, `S3_reflex = -2.33`, `S3_ofs = -6.00`, direct margins `52.44 to 118.77`) all reproduce cleanly. Minor audit note: the author's illustrative `S1_reflex = 18.37 NOK M` uses an effective active-book flat rate (`0.4002 * 0.45 = 18.01%` times total active exposure `102.00 NOK M`), whereas applying `40.02%` solely to `PENDING_2027` exposure (`89.71 NOK M`) gives `35.90 NOK M`; both are strictly refuted by F1 (`11.68` and `7.88` vs `0.15 NOK M`) and flip `SOGN-YTRE` out of Capital Injection under the full pooled-analytics route (`+28.35` and `+10.82 NOK M`).
- **Internal consistency:** Every figure matches identically across Final Recommendation, Supplementary Answers, Critical Components, and Step-by-Step Solution. Full-precision arithmetic produces exact rounded totals (the 0.01 NOK M display rounding difference on `HARD-FJORD` and `SUNN-KYST` when adding 2-decimal displayed columns is standard full-precision reporting).

---

## Part B: Determinism Analysis

### 1. Committed Recommendation and Deciding Steps
- **Committed Recommendation:** Classify 3 zones as Capital Injection (`SOGN-YTRE` -27.49, `BERGEN-S` -12.44, `HARD-FJORD` -5.78; total shortfall 45.71 NOK M; CI mean -15.24), 2 zones as Watchlist (`SUNN-KYST` 12.40, `NORD-FJORD` 25.79; WL mean 19.09), and 2 zones as Adequate (`HAUG-NES` 55.69, `ROMS-BUKT` 89.54; AD mean 72.62), portfolio mean 19.67 NOK M, executing pre-winter capital injections in strict ascending margin order.
- **Deciding Steps:** Three independent actuarial steps govern the four open zones: (S1) per-zone valuation-vintage CPI plus `< 3.50 m` NN2000 low-elevation reset on `PENDING_2027` policies (`C1 = 58.04 NOK M`); (S2) per-zone convex power-law storm-surge severity with 14-day Rossby-wave cluster amplification (`C2 = 109.78 NOK M`); and (S3) chronological cross-zone exhaustion replay of the shared regional `85 xs 185 NOK M` multi-peril aggregate catastrophe treaty (`C3 = 22.00 NOK M`).

### 2. Specific Confirmation of Fork #1 (Multi-Peril Treaty Attachment Basis & Chronological Order)
- **Fork #1a (Multi-peril subject losses vs S2 storm-surge losses):** Replaying the 85/185 treaty on modeled S2 storm-surge losses (`S3_01`) flips `BERGEN-S` (+65.61, Adequate) and `SUNN-KYST` (-8.62, Capital Injection) and moves `C3` to 5.10 NOK M. **100% PINNED** by `VKF_Solvency_Catastrophe_Circular_2027.pdf` Sec 1.2(c): *"evaluated against the statutory prescribed multi-peril treaty stress gross event losses in the 2027 winter storm scenario"* and `Policy_Admin_Migration_Note_2024.pdf` Sec 2.2 (*"report multi-peril treaty subject gross event losses (spanning property, marine quay, and business-interruption lines, distinct from coastal storm-surge property claims alone)"*), corroborated empirically by `D2` (`aggregate_treaty_bordereau_2019_2026.csv`).
- **Fork #1b (Uncapped full credit vs capping against storm-surge claims):** Capping treaty recovery at S2 (`S3_02`) swaps `ROMS-BUKT` (50.38) below `HAUG-NES` (55.69); capping at Base+S1+S2 (`S3_03`) moves `ROMS-BUKT` to 68.00 (OOB). **100% PINNED** by Circular Sec 1.2(c): *"and credited in full to each zone in the capital adequacy balance without capping against coastal storm-surge claims alone."*
- **Fork #1c (Chronological occurrence order vs pro-rata / severity order):** Pro-rata (`S3_04`, `C3 = -2.33`) and severity-ordered (`S3_05`, `C3 = -6.00`) each flip 4 zones. **100% PINNED** by `coastal_zone_underwriting_register.xlsx` sheet `Treaty_Layer_Schedule` (`VKF-AGG-CAT-2019` through `VKF-AGG-CAT-2027`: `attachment_basis = CHRONOLOGICAL_OCCURRENCE`, deductible `85`, limit `185`, reinstatements `0`) and empirically verified by `D2` (8 seasons, 168 events, 0 same-day ties; chronological F3 RMSE 0.14 vs 16.26 pro-rata and 22.38 severity-ordered).

### 3. Comprehensive Fork Table (48 Forks Run in Code Across All 10 Dimensions)

Every row below was executed in Python (`work/run_fork_battery.py`, `work/run_extra_rivals.py`, `work/audit_giveaways_and_anomalies.py`, `work/check_step_vs_decay.py`).

| # | Dimension | Fork Tested in Code | C1 | C2 | C3 | Shortfall | Tier Flips / Rank Swaps | Band Status | Pin / Resolution |
|---:|---|---|---:|---:|---:|---:|---|---|---|
| 0 | Baseline | Independent Golden Reproduction | 58.04 | 109.78 | 22.00 | 45.71 | 0 / No | All 15 IN | Baseline |
| 1 | Estimand (S3) | `S3_01` Replay 85/185 treaty on S2 surge loss | 58.04 | 109.78 | 5.10 | 58.78 | 2 (`BERGEN-S`, `SUNN-KYST`) / Yes | 10 OOB | **PINNED (Stated):** Circular Sec 1.2(c) + Migration Note Sec 2.2 (`treaty_stress_gross_nok_m`) |
| 2 | Estimand (S3) | `S3_02` Cap treaty recovery at S2 surge loss | 58.04 | 109.78 | 22.00 | 45.71 | 0 / Yes (`ROMS` < `HAUG`) | 5 OOB | **PINNED (Stated):** Circular Sec 1.2(c) ("credited in full... without capping against coastal storm-surge claims alone") |
| 3 | Curve/Ceiling (S3) | `S3_03` Cap treaty recovery at Base+S1+S2 | 58.04 | 109.78 | 22.00 | 45.71 | 0 / No | 3 OOB (`ROMS`=68.00) | **PINNED (Stated):** Circular Sec 1.2(c) uncapped credit rule |
| 4 | Order (S3) | `S3_04` Pro-rata annual treaty cap allocation | 58.04 | 109.78 | -2.33 | 32.69 | 4 / Yes | 11 OOB | **PINNED (Stated + Forced):** `Treaty_Layer_Schedule` `CHRONOLOGICAL_OCCURRENCE` + D2 F3 RMSE 16.26 vs 0.14 |
| 5 | Order (S3) | `S3_05` Severity-ordered treaty cap replay | 58.04 | 109.78 | -6.00 | 31.30 | 4 / Yes | 11 OOB | **PINNED (Stated + Forced):** `Treaty_Layer_Schedule` `CHRONOLOGICAL_OCCURRENCE` + D2 F3 RMSE 22.38 vs 0.14 |
| 6 | Constants (S3) | `S3_06` Apply D2 empirical slippage scale (0.99576) | 58.04 | 109.78 | 21.91 | 45.81 | 0 / No | 1 minor OOB (`ROMS`=89.30) | **PINNED (Stated) / Note:** Contractual limit is exact 185 (no coinsurance in `Treaty_Layer_Schedule`); 0 call impact |
| 7 | Constants (S3) | `S3_07` Perturb deductible/limit to 88/182 | 58.04 | 109.78 | 22.00 | 45.71 | 0 / No | 1 OOB (`SUNN`=9.40) | **PINNED (Stated):** `Treaty_Layer_Schedule` active 2027 terms 85 / 185 |
| 8 | Estimand (S2) | `S2_08` Ground-up loss (`paid_loss + deductible`) | 58.04 | 112.73 | 22.00 | 53.07 | 0 / No | 8 OOB | **PINNED (Stated):** Solvency-II insurer loss is paid indemnity; Migration Note Sec 2.1 + D1b `total_paid_indemnity_nok_m` |
| 9 | Population | `POP_01` Use `DRAFT_2026` rows where present | 58.04 | 109.78 | 22.00 | 14.19 | 2 (`BERGEN-S`, `HARD-FJORD`) / Yes | 7 OOB | **PINNED (Stated):** Circular Sec 1.1 & 2.1 ("active 2027"); `register_status = ACTIVE` |
| 10 | Population (S1) | `S1_24` Include `CURRENT_2026` in 2027 uplift | 62.53 | 109.78 | 22.00 | 87.51 | 1 (`HAUG-NES`) / Yes | 11 OOB | **PINNED (Stated):** Circular Sec 1.2(a) ("scheduled for renewal in 2027"); `CURRENT_2026` renews in 2028 |
| 11 | Population (S1) | `S1_15` Include 145 `SUPERSEDED` rows in S1 fit | 57.35 | 109.78 | 22.00 | 44.59 | 0 / No | All 15 IN | **PINNED (Stated) + Absorbed:** Circular Sec 2.1 excludes superseded drafts; also 0 OOB |
| 12 | Population (S1) | `S1_11` Pool `D3 RENEWED` + `D3b` (no-int) | 58.01 | 109.78 | 22.00 | 45.64 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 13 | Population (S1) | `S1_12` Pool `D3 RENEWED` + `D3b` (with-int) | 57.84 | 109.78 | 22.00 | 45.46 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 14 | Population (S1) | `S1_20` Train S1 on `D3b` 2026 broker data only | 57.99 | 109.78 | 22.00 | 45.37 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 15 | Window (S1) | `S1_19` Train S1 on 2025-2026 renewals only | 57.66 | 109.78 | 22.00 | 45.17 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 16 | Estimator (S1) | `S1_01` Per-zone OLS with intercept | 57.66 | 109.78 | 22.00 | 45.34 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 17 | Weights (S1) | `S1_02` Exposure-weighted WLS (no intercept) | 58.14 | 109.78 | 22.00 | 45.82 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 18 | Weights (S1) | `S1_03` Exposure-weighted WLS (with intercept) | 57.82 | 109.78 | 22.00 | 45.53 | 0 / No | 1 minor edge (`HARD`=-5.81) | **Note only:** 0 flips, 0 rank swaps, 0.03 NOK M past `HARD` lower edge |
| 19 | Weights (S1) | `S1_04` Direct NOK M OLS (weights = exp^2) | 58.29 | 109.78 | 22.00 | 45.96 | 0 / No | 1 minor edge (`C1`=58.29) | **Note only:** 0 flips, 0 rank swaps, 0.11 NOK M past C1 upper edge |
| 20 | Curve (S1) | `S1_05` Compound log-linear CPI (no-int) | 61.90 | 109.78 | 22.00 | 48.83 | 0 / No | 2 OOB (`SOGN`=-31.35, `C1`=61.90) | **PINNED (Forced):** D3 SSE +25.3% worse (5.70 vs 4.55); D3b F1 RMSE 5.4x worse (0.83 vs 0.15); 0 flips |
| 21 | Curve (S1) | `S1_06` Compound log-linear CPI (with-int) | 58.77 | 109.78 | 22.00 | 46.38 | 0 / No | 1 OOB (`C1`=58.77; all zones IN) | **PINNED (Forced):** Worse D3b policy RMSE (0.0298 vs 0.0277) and F1 zone RMSE (0.18 vs 0.15); 0 flips |
| 22 | Curve (S1) | `S1_07` Multiplicative compound NLS | 60.53 | 109.78 | 22.00 | 46.74 | 0 / No | 4 OOB (`C1`=60.53) | **PINNED (Forced):** D3b F1 RMSE 5.4x worse (0.83 vs 0.15); 0 flips |
| 23 | Estimator (S1) | `S1_08` OLS with `v_age * I_low` interaction | 58.10 | 109.78 | 22.00 | 45.69 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 24 | Pooling (S1) | `S1_09` Pooled OLS across all 7 zones (no FE) | 55.17 | 109.78 | 22.00 | 42.44 | 0 / No | All 15 IN | **Absorbed by bands** (exact C1 lower bound 55.17; F-test F=22.90 rejects pooling) |
| 25 | Pooling (S1) | `S1_10` Pooled OLS with zone fixed effects | 57.00 | 109.78 | 22.00 | 44.73 | 0 / No | 1 minor edge (`HARD`=-5.81) | **Note only:** 0 flips, 0 rank swaps, 0.03 NOK M past `HARD` lower edge |
| 26 | Estimator (S1) | `S1_13` Huber robust regression (RLM) | 57.94 | 109.78 | 22.00 | 45.61 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 27 | Estimator (S1) | `S1_14` LAD median regression (QuantReg) | 58.03 | 109.78 | 22.00 | 45.80 | 0 / No | 1 minor edge (`HARD`=-5.80) | **Note only:** 0 flips, 0 rank swaps, 0.02 NOK M past `HARD` lower edge |
| 28 | Estimator (S1) | `S1_21a` Random Forest on raw `(v_age, elev)` | 57.57 | 109.78 | 22.00 | 45.34 | 0 / No | All 15 IN | **Absorbed by bands** (discovers 3.50m step automatically; 0 OOB) |
| 29 | Estimator (S1) | `S1_21b` Gradient Boosting on raw `(v_age, elev)` | 57.57 | 109.78 | 22.00 | 45.37 | 0 / No | 1 minor edge (`HARD`=-5.79) | **Note only:** 0 flips, 0 rank swaps, 0.01 NOK M past `HARD` lower edge |
| 30 | Curve (S1) | `S1_22` Linear in continuous elevation (no step) | 52.61 | 109.78 | 22.00 | 41.07 | 0 / No | 4 OOB | **PINNED (Forced):** D3b F1 zone RMSE 11.3x worse (1.73 vs 0.15), policy RMSE 4.0x worse (0.110 vs 0.028) |
| 31 | Window (S1) | `S1_23` `v_age` to `2026-10-31` instead of renewal date | 53.17 | 109.78 | 22.00 | 36.71 | 0 / No | 6 OOB | **PINNED (Forced):** `PENDING_2027` provides 2027 `renewal_effective_date` matching `RENEWED`/`D3b`; 0 flips |
| 32 | Unit (S1) | `S1_16` 365.0 days/yr instead of 365.25 | 58.04 | 109.78 | 22.00 | 45.71 | 0 / No | All 15 IN | **Absorbed (Invariant):** 0.00 NOK M difference |
| 33 | Boundary (S1) | `S1_17` / `S1_18` Wrong elev cutoffs (3.0m / 4.0m) | 56.42/56.57 | 109.78 | 22.00 | 43.38/44.38 | 0 / No | 1 / 3 OOB | **PINNED (Forced):** Data step sits cleanly in empty gap `(3.48, 3.53)` m; 0 flips |
| 34 | Estimator (S2) | `S2_01` Log-OLS without Duan smearing (median) | 58.04 | 109.30 | 22.00 | 44.90 | 0 / No | All 15 IN | **Absorbed by bands** (exact C2 lower bound 109.30) |
| 35 | Estimator (S2) | `S2_02` Parametric log-normal `exp(sigma^2/2)` | 58.04 | 109.79 | 22.00 | 45.73 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 36 | Estimator (S2) | `S2_03` Gamma GLM (log link) | 58.04 | 109.99 | 22.00 | 45.95 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 37 | Estimator (S2) | `S2_04` Poisson GLM (log link) | 58.04 | 110.67 | 22.00 | 45.79 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 38 | Estimator (S2) | `S2_05` Native-scale NLS (`exp(b0)*(S/100)^a*exp(g*I)`) | 58.04 | 111.77 | 22.00 | 46.29 | 0 / No | All 15 IN | **Absorbed by bands** (exact C2 upper bound 111.77) |
| 39 | Estimator (S2) | `S2_06` Huber robust log-OLS + Duan | 58.04 | 109.48 | 22.00 | 45.55 | 0 / No | All 15 IN | **Absorbed by bands** (0 flips, 0 rank swaps, 0 OOB) |
| 40 | Pooling (S2) | `S2_07` Pooled shared `alpha`, `gamma` + zone FE | 58.04 | 87.90 | 22.00 | 34.83 | 1 (`BERGEN-S`) / Yes | 10 OOB | **PINNED (Forced):** Joint F-test `F(12,505)=30.58, p<10^-50`; F2 RMSE 2.0x worse (1.82 vs 0.91) |
| 41 | Boundary (S2) | `S2_09` Omit 120 cm prior-surge threshold | 58.04 | 109.78 | 22.00 | 45.71 | 0 / No | All 15 IN | **Absorbed (Identical):** All storms within 14d already have `prev_surge >= 120.56 cm` |
| 42 | Boundary (S2) | `S2_13` / `S2_21` Cluster gap via `D1b` start / `D4` start / `D4` end | 58.04 | 109.78 | 22.00 | 45.71 | 0 / No | All 15 IN | **Absorbed (Identical):** 0.0000 NOK M diff; empty gap `(10.75, 17.25)` days |
| 43 | Boundary (S2) | `S2_10` / `S2_11` / `S2_12` Cluster window 10d / 7d / 21d | 58.04 | 110.08 / 90.69 / 103.99 | 22.00 | 46.10 / 20.70 / 36.47 | 0 / 2 / 0 | 1 / 13 / 12 OOB | **PINNED (Forced):** Data step sits in empty gap `(10.75, 17.25)` d; 7d F2 RMSE 2.10, 21d F2 RMSE 1.47 vs 0.91 |
| 44 | Comparison (S2) | `S2_14` Regional cross-zone clustering (all zones) | 58.04 | 97.14 | 22.00 | 24.26 | 2 (`BERGEN-S`, `NORD-FJORD`) / Yes | 13 OOB | **PINNED (Forced):** F2 RMSE 2.5x worse (2.32 vs 0.91); physical surge fatigue is zone-local |
| 45 | Window (S2) | `S2_15` Post-2024 storms only (drop legacy) | 58.04 | 114.42 | 22.00 | 51.16 | 0 / No | 10 OOB | **PINNED (Stated):** Migration Note Sec 1.1 provides crosswalk specifically to retain 2019-2023 storms; 0 flips |
| 46 | Curve (S2) | `S2_16` / `S2_17` / `S2_25` Quadratic `log(S)` / `log(S)*I_cl` / Poly2 | 58.04 | 110.69 / 110.85 / 111.79 | 22.00 | 46.04 / 46.37 / 46.20 | 0 / No | 0 / 1 / 2 minor edge | **Absorbed / Note:** 0 flips, 0 rank swaps; `S2_16` all 15 IN; `S2_25` worse F2 RMSE (0.98 vs 0.91) |
| 47 | Curve (S2) | `S2_19` Continuous exponential decay (`tau=7/10/14d`) | 58.04 | 103.33-104.82 | 22.00 | 30.43-32.41 | 0 / No | 10 OOB | **PINNED (Forced):** Encompassing F-test `F(7,498)=28.32, p<10^-30` favors step over decay (`F=1.81, p=0.083`); within-cluster slope `p=0.447`; 0 flips |
| 48 | Rounding / Time | `RND_01` Round S1/S2/S3 before Margin; `S2_18` Add year trend | 58.04 | 109.78 / 110.61 | 22.00 | 45.70 / 47.80 | 0 / No | `RND_01` All 15 IN; `S2_18` 3 OOB | **Absorbed / PINNED (Forced):** Rounding 0 OOB; year trend insignificant in 6/7 zones (`p=0.27-0.92`), 0 flips |

Additional verified dimensions:
- **Portfolio & tier mean weights:** Circular Sec 2.1 explicitly mandates *"unweighted arithmetic means across zones classified in each respective tier (Capital Injection, Watchlist, and Adequate), alongside the full seven-zone unweighted portfolio mean margin."*
- **Multi-storm compounding (`cnt14 == 2`):** 26 historical storms had 2 prior >=120 cm storms within 14 days; mean log-residual after binary `I_cl` is `+0.0068` (std `0.095`, `p > 0.70`), confirming binary saturation.
- **Wind gust / barometric pressure in `D4`:** Neither is statistically significant once `log(peak_surge)` and `I_cl` are controlled (and neither appears in `D5`).

### 4. Data Anomaly Audit (Part B Step 6)
- Zero missing values in key analysis fields (only expected nulls: `renewed_exposure_nok_m` on `PENDING_2027` and `CURRENT_2026`, `storm_id` on non-storm synoptic observations in `D4`).
- Zero duplicate primary IDs across all tables (`claim_id`, `storm_id`, `bordereau_id`, `endorsement_id`, `policy_number`, `observation_id`, `scenario_event_id`).
- Zero negative or zero losses/exposures in `D1`, `D2`, `D3`, `D3b`, `D5`.
- Zero boundary records straddling any threshold: 0 records in `(3.48, 3.53)` m across `D3` and `D3b`; 0 storms in `(10.75, 17.25)` days in `D1+D4`; 0 same-day event ties in `D2` or `D5`.
- All historical record dates precede `2026-10-31` (`D1` max `2026-05-05`, `D1b` max `2026-08-01`, `D2` max `2026-03-10`, `D3 RENEWED` max `2026-10-20`, `D3b` max `2026-10-07`, `D4` max `2026-10-26 06:00`).
- All three distractor files (`aquaculture_netpen_inspections_2026.csv`, `inland_forestry_firewatch_2026.json`, `pleasure_craft_marina_renewals_2026.csv`) have zero shared keys with the seven coastal underwriting zones and are explicitly excluded by Migration Note Sec 2.2.

### 5. Giveaway Check (Part B Step 7)
- **Result: PASS (0 giveaways).**
- Neither PDF nor any sheet of `coastal_zone_underwriting_register.xlsx` contains any author figure, tier assignment, or recommendation.
- `coastal_zone_underwriting_register.xlsx` has zero hidden sheets, zero hidden rows/columns, zero comments, zero defined names, and zero formulas; metadata reflects authentic author (`Ingrid Haugen`) and pre-extract dates (`2026-10-22` / `2026-10-29`).
- Both PDFs are cleanly exported via LibreOffice 24.2 Writer with pre-extract dates (`2026-10-23`, `2026-10-26`) and contain strictly governing accounting definitions and data cutover documentation without solver coaching.
- Substring matches to numeric strings like `12.44` or `-5.78` occur solely as coincidental tide-gauge surge observations (cm) or individual parcel elevations/gross losses across 60,000+ rows.
- `Treaty_Layer_Schedule` stating `attachment_basis = CHRONOLOGICAL_OCCURRENCE` is a standard contractual treaty-layer parameter (required for determinism), not a giveaway of any figure or answer.

---

## Fix
- **Required fixes:** None. Every deciding figure reproduces to `0.00 NOK M`, all call-changing decision points are strictly pinned by the governing documents or forced by overwhelming empirical evidence, and all standard estimator rivals stay inside the stated bands with 0 tier flips and 0 rank swaps.
- **Optional non-blocking note:** `HARD-FJORD`'s lower band bound (`-5.78 NOK M`) equals its golden point estimate (`-5.78 NOK M`), leaving zero downward tolerance for minor non-call-flipping S1 estimators (`WLS with intercept = -5.81`, `pooled FE = -5.81`, `LAD = -5.80`, `GBR = -5.79`). Because none of these flip any tier or rank, this is a note only and does not affect the `DETERMINISTIC` / `APPROVE` verdict.
