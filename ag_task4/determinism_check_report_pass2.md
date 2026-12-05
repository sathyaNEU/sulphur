# Determinism Check Report - Pass 2 (Holistic Audit v4, Determinism Mode): ag_task4

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (2 minor text-only lines in `submission.md` for F1 slice and F1 label consistency; **100% CLEAR** on `prompt.txt`, `target.zip`, all 7 corridor calls, all 49 corridor cells, all 7 network totals, all 13 updated honest bands, and all giveaway/convention checks)
- **Audit Mode:** Holistic Audit v4 `determinism` mode, Pass 2 verification (Step 0, Part A, Part B, plus Gates A to E; zero difficulty pricing)
- **Workspace Manifest MD5s (`/tmp/holistic-ag_task4-determinism-qbekwhu0/`):**
  - `prompt.txt`: `fb45284d4bb9033b1883f76856de8a26` (verified match)
  - `target.zip`: `dd3b352fea861c35bf5dd56fd7618822` (verified match)
  - `submission.md`: `82715d6cb944fd81bf70ede1efb85b3f` (verified match)
  - `input_files`: 12
- **Summary Flags:**
  - `correctness`: `PASS_WITH_TWO_MINOR_F1_PROSE_FIXES` (every corridor figure, network total, capex share, parameter, ablation, Shortcut 1/2, F2, F3, and composite index reproduces 100% exactly; F1 stated slice `phi >= 0.70, T <= 1.0 C` yields `1.297 / 23.707 pp` whereas the actual slice yielding `1.2800 / 23.8402 pp` is `phi >= 0.72, T <= 4.0 C`, and Step 2.1 mislabels `23.840 pp` as `raw p95 polled drops` instead of `direct observed mean`)
  - `figures_checked`: 94
  - `mismatches`: 2 minor prose lines in `submission.md` (F1 cutoff typo `phi >= 0.70, T <= 1.0 C` vs actual `phi >= 0.72, T <= 4.0 C`; Step 2.1 `raw p95 polled drops` vs Q3 `direct observed mean` for `F1 = 23.840 pp`)
  - `decision_reproduces`: `true`
  - `determinism`: `pinned` (0 tier flips across 756/864 simultaneous Cartesian rival combinations and 500 joint bootstrap draws; **13/13 updated honest bands PASS** full BIC-competitive cross-stream enclosure)
  - `unpinned_forks`: `none` (LIND-02 `101.40 pp` uncapped drop is now explicitly pinned in `kmma_capital_allocation_standard_2027.pdf` Section 2.1)
  - `giveaway_check`: `PASS` (zero method-word hits in either updated PDF; zero decisive-figure or script leakage across all 12 files)

---

## Pass 1 Fix Verification

| Pass 1 Item | Pass 2 Verification | Status |
|---|---|---|
| Widen narrow honest bands across Cartesian cross-stream rivals | Tested all 13 bands against 756 BIC-competitive joint combinations (`7 S1 x 9 S2 x 12 S3`, including Duan smearing, Student-t AFT, Cox PH, Weibull/Log-Logistic/Gamma AFT, quadratic/cubic/B-spline S1, exact constant-elasticity S3 `exp(m_ch*b)-1` across K1/K2/MonthFE/CtrlDiD, and direct 2024-2025 linear tariff elasticities). **13/13 PASS**, 0 tier flips. | **CLEARED** |
| Fix `"Sections 4.1 and 4.2"` -> `"Section 4.1"` | Final Recommendation line 41 now states `"under Standard KMMA-CAP-2027 Section 4.1:"`, matching `kmma_capital_allocation_standard_2027.pdf`. | **CLEARED** |
| Fix Step 4.1 `41.38 M` attribution & remove `OFS_S3` | Step 4.1 line 93 now attributes SEK 41.38 M to applying `SMART_CARD` pilot elasticity uniformly across all three channels, notes literal `1 / share_card` total-ridership gross-up yields a lower value, and removes `OFS_S3`. | **CLEARED** |
| Clarify F2 evaluation slice | Q3 line 72 & Step 3.1 line 89 state `"completed projects at or above the 70th trenching-length percentile"`. Using the 70th percentile across all 180 works (`>= 2.0860 km`, `n = 45` completed works) reproduces all four F2 figures to 3 decimals: `3.7981` (3.798), `15.5316` (15.532), `9.1909` (9.191), `8.9328` (8.933). | **CLEARED** (optional clarity: note `"across all 180 works"`) |
| Clarify F1 evaluation slice | Q3 line 71 & Step 2.1 line 85 state `phi >= 0.70, ambient_temp_c <= 1.0 C` (`n = 311`), which computes `1.2969 / 23.7069 / 21.7278 pp` (NOT `1.280 / 23.840 / 21.976 pp`). Code search recovers the exact slice: **`phi >= 0.72` and `ambient_temp_c <= 4.0 C` (`n = 427`)**, which gives `1.2800 / 23.8402 / 21.978 pp`. Also Step 2.1 contradicts Q3 by calling `23.840 pp` `"raw p95 polled drops"` (actual p95 RMSE = `8.225 pp`) instead of `"direct observed mean"`. | **RESIDUAL FIX_NOW (2 lines in `submission.md`)** |
| Updated PDFs (`Standard` & `Board Brief`) | Verified visually and via `pdfplumber`: Section 2.1 adds `"uncapped energy-equivalent"` (cleanly pins LIND-02 `101.40 pp`), Section 2.2/5/5.1 cleaned (`Valuation Date: 20 January 2027`, `Head of Capital Analytics`, Section 5 heading added, `"channel-elasticity specifications"` removed), Board Brief Section 3 generalizes archive phrasing. Word-boundary method-word scan returns `[]` on both PDFs. | **CLEARED** |

---

## Part B Band-Enclosure Audit Table (Pass 2 Updated Bands)

Tested across **756 BIC-competitive simultaneous cross-stream combinations** (`7 S1` [power L2, Huber, soft_l1, quad_phi, cubic_phi, unclamped cubic B-spline, corridor-indep power] x `9 S2` [Log-Normal AFT, LN+Duan smearing, Weibull AFT, Log-Logistic AFT, Gamma AFT, Cox PH Breslow, LN queue-categorical, LN interactions, Student-t df=10 AFT] x `12 S3` [Fourier K1/K2/K3, Ctrl-DiD, TWFE, Month-FE, 2024-only tariff, exact constant-elasticity `exp(m_ch*b)-1` under K1/K2/Ctrl-DiD/Month-FE, and direct 2024-2025 linear tariff]): **0 tier flips (0/756)** and **13/13 bands PASS**.

| Quantity | Point (SEK M) | Pass 2 Band (SEK M) | 756-Combo BIC-Competitive Env | 864-Combo Env (incl. `quadT`, `dBIC=+515`) | Status |
|---|---:|---|---|---|---|
| ANGE-05 | 54.45 | 51.06 to 60.61 | 53.59 to 55.88 | 53.59 to 55.97 | **PASS** |
| HAGA-01 | 53.58 | 50.20 to 59.81 | 52.10 to 58.23 | 52.10 to 58.36 | **PASS** |
| LIND-02 | 49.31 | 46.90 to 51.82 | 47.94 to 50.89 | 47.94 to 50.89 | **PASS** |
| MOLO-03 | 35.65 | 33.80 to 37.36 | 34.68 to 37.35 | 34.68 to 37.48 (+0.12 under BIC-refuted `quadT`) | **PASS** |
| FRID-04 | 32.57 | 28.28 to 35.09 | 29.75 to 33.95 | 29.75 to 34.09 | **PASS** |
| PART-06 | 27.83 | 26.20 to 30.26 | 27.26 to 29.16 | 27.26 to 29.33 | **PASS** |
| TORSL-07 | 11.62 | 7.99 to 13.78 | 11.27 to 12.35 | 11.27 to 12.52 | **PASS** |
| **C1 (Battery)** | 94.60 | 87.69 to 101.11 | 92.92 to 98.88 | 92.92 to 99.60 | **PASS** |
| **C2 (Substation)** | 51.12 | 49.64 to 51.77 | 50.34 to 51.41 | 50.34 to 51.41 | **PASS** |
| **C3 (Mode-Shift)** | 119.30 | 114.77 to 126.96 | 115.56 to 124.90 | 115.56 to 124.90 | **PASS** |
| **Total Network** | 265.01 | 252.10 to 279.85 | 258.82 to 275.20 | 258.82 to 275.92 | **PASS** |
| **Full-Conv Value** | 157.35 | 149.66 to 167.31 | 154.45 to 164.21 | 154.45 to 164.33 | **PASS** |
| **Full-Conv Capex** | 260.81 | 258.19 to 267.18 | 259.68 to 263.02 | 259.32 to 263.02 | **PASS** |

---

## Residual `FIX_NOW` Items (Solution-Only in `submission.md`; Zero Changes to `prompt.txt`, `target.zip`, or Numeric Bands)

1. **[Solution-only, `submission.md` Q3 & Step 2.1] Fix exact F1 slice thresholds:**
   - Replace `phi >= 0.70` and `ambient_temp_c <= 1.0 C` with **`phi >= 0.72` and `ambient_temp_c <= 4.0 C`** (`n = 427` polls), which reproduces `1.2800 pp` (1.280), `23.8402 pp` (23.840), and `21.976 pp` exactly.
2. **[Solution-only, `submission.md` Step 2.1] Fix F1 baseline label mismatch with Q3:**
   - Replace `"raw p95 polled drops (F1 = 23.840 pp)"` with `"direct observed corridor means (F1 = 23.840 pp)"` (matching Q3 and actual computation; raw p95 polled drops yield `8.225 pp`, not `23.840 pp`).
3. **[Optional clarity, `submission.md` Q3 & Step 3.1]:** Specify `"at or above the 70th trenching-length percentile of all 180 works (>= 2.086 km, n = 45 completed projects)"` so F2 reproduces unambiguously to 3 decimals without testing completed-only percentiles.

Once items 1 and 2 are corrected in `submission.md`, the task clears every Step 0, Part A, Part B, and Gate A to E requirement with Disposition `APPROVE`.
