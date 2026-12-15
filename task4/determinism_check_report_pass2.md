# Determinism Check Report — `task4` Pass 2 (Holistic Audit v6, `determinism` mode)

**Verdict:** `DETERMINISTIC`  
**Disposition:** `APPROVE` *(all Pass 1 `SEND_BACK` and `FIX_NOW` defects resolved; `prompt.txt` and `target.zip` fully pinned and verified; one minor non-blocking 1-line summary-range polish noted under `Improve` for Alternatives Box Valid Route 6)*

## Audit Summary Lines (Holistic Audit v6 — Pre-Platform Pass 2)

- **Workspace & manifest md5s** (`/tmp/holistic-task4-determinism-0rd4erhi/manifest.json`, created `2026-12-15T00:09:49`, `prompt_rewritten: false`, `input_files: 12`):
  - `prompt.txt`: `4bb07fc151904d63a14b8584eee825f0`
  - `target.zip`: `38eba95608f5c561c7f1ca3117968096`
  - `submission.md`: `bb636eddea1c10002bc47490f66ef77b`
- **correctness:** `correct` (all 6 primary deciding figures, all 4 checkpoint envelopes and ceilings, all 10 FY2025 retrospective reconciliation metrics, all Step-by-Step hurried/diagnostic figures, and both Tempting Wrong Approaches — including the corrected fixed `nu = 2.5` `MAR(1,1)-t` MLE over-correction claim — reproduce cleanly from the shipped inputs).
- **figures_checked:** `46` (6 primary deciding figures, 4 checkpoint envelopes & margins, 2 intermediate drift horizons, 10 historical FY2025 reconciliation figures, 14 Step-by-Step diagnostic & hurried figures, and 10 Alternatives Box valid/wrong route figures).
- **mismatches:** `0` on all headline figures, envelopes, Step-by-Step figures, and Wrong Approaches (1 minor range-summary polish noted in Valid Route 6 where globally-demeaned 20%-tapered Whittle reaches `167.3 / 299.7 DU` — inside the widened `168.5 / 302.0 DU` bands and preserving `O/O/S/O`, though above the `163.1 / 291.7 DU` summary range printed in Valid Route 6).
- **decision_reproduces:** `yes` (`H1 2027 OVERRIDE`, `H2 2027 OVERRIDE`, `H1 2028 STANDARD`, `H2 2028 OVERRIDE`).
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 call-flipping unpinned forks; the Pass 1 Step 2 $\tau_j$ vs $\theta_j = \tau_j - \sigma^2$ definitional fork is now unambiguously pinned in `PRG-2027.pdf` Section 3.2 and aligned with `prior_cycle_model_review_2025.pdf` Section 3.2, with zero method leaks).
- **giveaways:** `none` (0 giveaways and 0 method-leak terms across all 12 shipped input files; 0 template closeout boilerplate hits in `submission.md`).

---

## Step 0: Pre-flight & Pass 2 Pack Integrity Verification

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Questions Answers (all 6 sub-items with updated bands), Step-by-Step Solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes, 2 tempting wrong approaches) are complete and self-consistent.
2. **Inputs belong to this task & chronology cleanup verified:** **PASS.**
   - `submodel_registry_2026.xlsx` (`Calibration_Calendar`): 700 finalized rows matching all 700 `FINAL` `run_id`s and `run_date`s in `submodel_calibration_matrix_2024_2026.csv` 100%; `run_date` spans `2024-01-04` to `2026-12-30` with `0` weekends, `0` runs on Jan 1 / Jul 1 / Dec 25, and max `finalized_utc = 2026-12-31T06:09:42Z` (prior to the `2026-12-31T18:00:00Z` valuation cut).
   - `telemetry_release_changelog_2024_2026.json` (`v3.9.2`, `v4.1.0`): cleanly updated to *"milli-index readings (1000x scaled floating-point units per base index point)"*, matching the `REAL` column `surge_milli_idx` in `surge_index_6h_2023_2026.db`.
   - `sla_governance_correspondence_2026.txt`: chronologically consistent (`Dec 17–21, 2026`) and consistent with `PRG-2027.pdf` and `horizon_exposure_schedule_2027_2028.xlsx`.
   - `ab_console_latency_experiment_2026.tsv`: 480 rows, `2026-05-04` through `2026-11-15` (the literal string `354.5` at row 130 is an unrelated `render_ms` timing entry).
3. **All 10 FY2025 Historical Metrics in `prior_cycle_model_review_2025.pdf` Table 1 Reconciled:** **PASS (10/10 exact)**

| FY2025 Metric (Table 1) | Reported Value | Pass 2 Recomputed Value | Status |
|---|---:|---:|---|
| Six-hourly surge telemetry windows logged (2025) | `1,460` | `1,460` | Exact |
| Realized FY2025 mean surge index | `-0.07` | `-0.0742` | Exact |
| Realized FY2025 95th percentile surge index | `5.21` | `5.2108` | Exact |
| Realized FY2025 peak six-hourly surge index | `14.09` | `14.0917` | Exact |
| Windows exceeding 12.5 index points in FY2025 | `4` | `4` | Exact |
| Finalized sub-model calibration runs in FY2025 | `234` | `234` | Exact (updated post-holiday cleanup) |
| FY2025 cross-sectional mean absolute deviation | `1.600 DU` | `1.6001 DU` | Exact |
| FY2025 cross-sectional root-mean-square error | `2.003 DU` | `2.0034 DU` | Exact |
| Settled FY2025 daily baseline drift observations | `4,220` | `4,220` | Exact |
| Realized FY2025 single-day drift dispersion | `1.238 DU` | `1.2380 DU` | Exact |

---

## Verification of Pass 1 `SEND_BACK` Pin (`PRG-2027.pdf` §3.2 & `prior_cycle_model_review_2025.pdf` §3.2)

- **Verbatim `PRG-2027.pdf` Section 3.2 (Pass 2):**
  > *"Across the 595 active AtlasForecast 4 sub-models, daily calibration deviations reflect shared cross-sectional common-mode factors plus idiosyncratic sub-model noise. For the 595-by-595 population error covariance Sigma of daily sub-model calibration deviations, `lam1_pop` is defined as the largest eigenvalue of the total population covariance Sigma (that is, total population error variance along the leading common-mode principal axis, inclusive of the idiosyncratic diagonal noise variance along that axis, in DU^2). `Lambda3_pop` is defined as the sum of the top 3 largest eigenvalues of the total population covariance Sigma (in DU^2)."*
- **Verbatim `prior_cycle_model_review_2025.pdf` Section 3.2 (Pass 2):**
  > *"Because sub-models share macroeconomic calendar inputs and regional compute schedules, governance monitoring tracks cross-sectional common-mode calibration variance across the 595-sub-model error covariance alongside routine single-model dispersion summaries."*
- **Pin assessment:**
  - **Unambiguously closed:** The Pass 1 definitional fork between total population eigenvalues $\tau_j = \lambda_j(\Sigma) = \theta_j + \sigma^2$ (`12.15 / 33.59 DU^2` → `H2_2027 OVERRIDE`) and excess factor variances $\theta_j = \tau_j - \sigma^2$ (`8.16 / 21.64 DU^2` → `H2_2027 STANDARD`) is now **completely closed by explicit quoted definition** in `PRG-2027.pdf` §3.2, with zero contradiction from `prior_cycle_model_review_2025.pdf` §3.2.
  - **Zero method leaks / zero giveaways:** Full-text scan across all 12 input files returns **0 hits** for `MAR(1,1)`, `non-causal`, `noncausal`, `anticipative`, `Gourieroux`, `Jasiak`, `Baik`, `BBP`, `Marchenko`, `Pastur`, `Stieltjes`, `Ledoit`, `deconvolution`, `shrinkage`, `spiked`, `ARFIMA`, `Whittle`, `fractional`, `long-memory`, `Toeplitz`, or `Hurst`, and **0 golden-answer leaks**. The pin defines purely **WHAT** the population estimand is ($\lambda_1(\Sigma)$ and $\sum_{j=1}^3 \lambda_j(\Sigma)$), leaving **HOW** to estimate it entirely open.

---

## Part A & Part B: Pass 2 Independent Recomputation of Updated Claims & Bands

All numerical archives (`surge_index_6h_2023_2026.db`, `submodel_calibration_matrix_2024_2026.csv` values, `baseline_drift_streams_2025_2026.csv`, `horizon_exposure_schedule_2027_2028.xlsx`) were independently recomputed from scratch in `/tmp/holistic-task4-determinism-0rd4erhi/work/` under `python3 -I`:

| Updated Item / Claim in Pass 2 `submission.md` | Author Stated Value / Band | Pass 2 Independent Recomputation | Verdict |
|---|---|---|---|
| **Step 1 diagnostic labels** (sub-step 2 & 3) | AR(2) OLS squared-resid `Ljung-Box Q(10) = 640.4 (p = 0.0000); Engle ARCH-LM(10) = 465.4 (p = 0.0000)`; MAR(1,1)-t `Ljung-Box Q(10) = 3.5 (p = 0.9676)` | Squared-resid `LB Q(10) = 640.41 (p = 0.0000)`, `Engle ARCH-LM(10) = 465.39 (p = 0.0000)`; MAR(1,1)-t `LB Q(10) = 3.49 (p = 0.9676)` | **Exact match** |
| **Step 1 `P_esc` widened band** (Supp 1b & Step 1.5) | `22.16%` (`21.49% to 23.50%`) | 4 seeds at 1M (`415099, 101, 202, 303`): `22.39%–22.81%` (`Q95 = 19.13–19.60`); `MAR(2,1)-t`: `19.56 / 22.69%`; `MAR(1,2)-t`: `19.15 / 22.69%`; Pass 1 8-seed `M=80` max `23.34%` & 3M benchmark `22.36%` | **All inside band (`O/O/S/O`)** |
| **Wrong Approach 2 fixed `nu = 2.5` `MAR(1,1)-t`** | `Q95 = 24.71` index pts, `H1_2028 = 488.9 SRU` (`OVERRIDE` all 4), `+14.7 nat` LL loss vs MLE | `phi=0.2287, psi=0.7753, s=0.9339`, `LL = -10211.90` (`dLL = +14.65` nats), `Q95 = 24.7152` (`P_esc = 31.69%`), `H1_2028 = 488.9 SRU` (`488.8` at `24.71`) | **Exact match** |
| **Step 2 total pop eigenvalues** (Supp 2a/2b) | `lam1_pop = 12.15` (`11.65–12.55`), `Lambda3_pop = 33.59` (`32.33–34.98`) | Uncentered BBP (`s2_med = 3.9794`): `12.14, 11.45, 9.98` (`sum3 = 33.58`; at `3.978`: `12.15, 11.46, 9.99`, `33.59`) | **Exact match & pinned by §3.2** |
| **Valid Route 4 LW-2020 Hilbert inversion label** | *"Hilbert-transform Stieltjes population-eigenvalue inversion via the Ledoit-Wolf (2020) kernel (11.77 and 32.66 DU^2; distinct from Frobenius-loss covariance matrix shrinkage...)"* | Hilbert `1/|m_tilde|` (`h = n^-0.35`): `11.79 / 32.75 DU^2` (centered `11.77 / 32.76 DU^2`); Frobenius `d_i`: `8.09 / 21.72 DU^2` (fails subsample invariance) | **Exact match** |
| **Step 3 widened bands** (Supp 3a/3b & Step 3.5) | `157.5 DU` (`152.8 to 168.5 DU`), `280.8 DU` (`272.3 to 302.0 DU`) | Exact `ARFIMA(0,d,0)`: `157.54 / 280.80 DU`; Stream-dm Whittle 10%/20%: `159.5 / 157.9` & `284.4 / 281.5 DU`; **Global-dm Whittle 10%/20%**: `165.2 / 167.3` & `295.5 / 299.7 DU` (`165.9–168.2 / 297.0–301.4` excl Nyquist); Local Whittle `m=30`: `167.9 / 301.0 DU` | **All inside band (`O/O/S/O`)** |
| **Combine checkpoint envelopes & margins** | `H1_27 = 220.0 (+25.0, O)`, `H2_27 = 442.0 (+24.0, O)`, `H1_28 = 433.5 (-36.5, S)`, `H2_28 = 354.5 (+54.5, O)` | `220.0 (+25.0, O)`, `442.0 (+24.0, O)`, `433.5 (-36.5, S)`, `354.5 (+54.5, O)` | **Exact match** |

### Updated Margin & Fork-List Status (Part B)

- Across all **26 forks** tested in code across Pass 1 and Pass 2 (as-of timestamp, `v1/v2` cutover, centering/trimming/lag orders/skew-t/causal rivals/SIR seeds, `PROVISIONAL` filtering, covariance centering, $\tau_j$ vs $\theta_j$ now pinned by PRG-2027 §3.2, BBP/BGN/Hilbert-Stieltjes vs Frobenius LW-2020/CV-PCA/LW-linear/Sample PCA, drift vintage settlement, `ARFIMA(p,d,q)`/tapered Whittle/Local Whittle/variance-time vs `ARMA(1,1)`/`AR(1..20)`/NW HAC/`MixedLM RE+AR(1)`, ratified vs provisional schedule, unrounded vs rounded envelopes, `>=` vs `>`):
  - **Every alternative that flips the call or leaves a band has an explicit quoted pin** in `PRG-2027.pdf`, `telemetry_release_changelog_2024_2026.json`, or `sla_governance_correspondence_2026.txt` (including empirical diagnostics / likelihood / subsample invariance under PRG-2027 §1.3).
  - **Every defensible valid route** lands inside all 6 stated acceptable bands and preserves the identical `O / O / S / O` override schedule with clean margins (`min_gap >= 15.3 SRU` even under simultaneous worst-case lower or upper valid-route combinations: `H1_2027 ∈ [215.1, 229.9]` vs `195.0`; `H2_2027 ∈ [433.5, 456.8]` vs `418.0`; `H1_2028 ∈ [425.0, 454.7]` vs `470.0`; `H2_2028 ∈ [348.6, 379.1]` vs `300.0`).
- **Template boilerplate check (Contract Rule 8):** **PASS** (zero hits for `F1/F2/F3`, drop-one lattice, Cartesian grid, `0/N flips`, or closed-archive boilerplate).

### Gates A–E Final Pass 2 Status

- **Gate A (Solution correctness):** **PASS** (all committed answers, envelopes, diagnostic figures, and both wrong approaches reproduce cleanly).
- **Gate B (Decisive facts in files):** **PASS** (every fact, threshold, archive rule, and vocabulary term is grounded; all 10 FY2025 metrics reconcile exactly).
- **Gate C (Uniquely forced, no defensible alternative):** **PASS** (every defensible route preserves `O/O/S/O` inside band; all call-flipping alternatives are ruled out by quoted pins).
- **Gate D (Difficulty analytical, not semantic):** **PASS** (the Step 2 total-eigenvalue estimand is now explicitly defined in PRG-2027 §3.2).
- **Gate E (Prompt & standard unambiguous on WHAT):** **PASS** (no method leaks, no unpinned definitions).

---

## Fix / Improve

- **Required `Fix`:** `none` (`prompt.txt`, `target.zip`, and `submission.md` pass all determinism and correctness gates).
- **Optional minor wording polish (`improve` only, non-blocking):**
  1. In `submission.md` Alternatives Box Valid Route 6, the parenthetical mentions `"per-stream or globally demeaned"` while quoting `"158.8 to 163.1 DU and 24-month drift SD 283.1 to 291.7 DU"` (which reflects per-stream-demeaned Whittle + variance-time; globally-demeaned 10% and 20% tapered Whittle gives `165.2–167.3 DU` and `295.5–299.7 DU`, inside the widened `168.5 / 302.0 DU` bands). Updating the Valid Route 6 text range to `"158.8 to 167.3 DU and 24-month drift SD 283.1 to 299.7 DU"` (or changing the parenthetical to `"per-stream demeaned"`) makes the prose range match the widened band exactly.
  2. Margin note (Part B.7): no valid variant crosses any threshold (`min_gap >= 15.3 SRU`), though the simultaneous 3-step extreme spread yields gap-to-spread ratios of `1.03x–1.79x` (`< 2x`), noted under `improve` only.
