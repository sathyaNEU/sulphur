# Holistic Audit v6 — Determinism Mode Report (`ag_task4`, Pass 3)

- **Task:** `ag_task4` (2027-2032 Rijn-Schie Deltalijn Corridor Spatial Planning & Capital Authorization)
- **Audit Mode:** `determinism` (Holistic Audit v6: Step 0, Part A Correctness, Part B Determinism & Anti-Giveaway; Gates A–E house supplement; no difficulty pricing)
- **Manifest MD5s (`manifest.json`, created `2026-12-16T22:46:20`):**
  - `prompt.txt`: `73e533987e817573ddb68f2c560f20d5`
  - `target.zip`: `e7a8a57353c6deba42ce3e42d2d222e5` (12 input files)
  - `submission.md`: `bd002cc6c9839a249e43eb784d47ce14`

---

## Executive Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Audit Summary Lines:**
  - `correctness`: `correct`
  - `figures_checked`: `6 graded headline figures + 1 main recommendation + 5 Combine/phasing totals + 24 Step-by-Step/validation/hurried claims + 6 valid routes + 2 wrong-approach bundles (all 44 checked in fresh Python code)`
  - `mismatches`: `none` (all 6 graded figures, the Plan P2-Standard call, all 2022–2025 validation statistics, all Step 2/Step 3 hurried diagnostics, and all 6 valid routes reproduce from raw `inputs/`; minor sub-0.3% variation on Spline-8 knot placement `65.84k vs 65.74k` and Dahl control-function variance `1,075 vs 1,078` leaves every claim and band intact)
  - `decision_reproduces`: `true` (**Plan P2-Standard**, Band Profile `(1, 1, 1)`)
  - `determinism`: `pinned`
  - `unpinned_forks`: `none` (0 unpinned answer-changing or band-escaping forks across 26 code-tested forks spanning all 3 independent steps)
  - `giveaways`: `none` (zero golden figures, zero econometric method hints, and zero internal template boilerplate across `prompt.txt`, all 12 input files, and `submission.md`)

---

## Step 0: Pre-Flight Checks

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Questions, Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with explicit computed figures. Zero internal generator boilerplate (`F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", "0/N flips") appears anywhere in the answer blocks.
2. **Inputs belong to this task:** **PASS.** All 12 files in `inputs/` match the Rijn-Schie Metropolitan Spatial Planning Authority (RSMSA) Deltalijn 2027-2032 appraisal as of 31 December 2025: 48 hubs / 30 wards / 461,443 daily commuters (`deltalijn_mobility_network.sqlite`), 20,000 Zuid-Holland parcel sales (`zuid_holland_mixed_use_parcel_sales.csv`), 23,043 raw / 19,200 `DEFINITIVE` CBS sub-regional output rows across 48 sub-regions × 50 quarters (2013Q2–2025Q3) × 8 NACE sectors (`regional_subzone_sector_output_panel.csv`), `cbs_national_io_and_accounts.xlsx`, both JSON schedules, both RSMSA PDFs, both TSV reference tables, and both Charter §1.4 excluded registers (cycling counter JSON and heritage monuments TSV).
3. **Gate B Vocabulary Check:** **PASS.** Every distinctive term in the Final Recommendation (`Plan P2-Standard`, `Core Rail`, `Outer Express BRT Feeder`, `Standard Commercial-Anchor TOD Land-Value Capture`, `6-Year Standard National Co-Financing`, `Full Dual-Branch Heavy Rail`, `Deficit-Grant Required TOD`, `Accelerated 4-Year Growth Bond`, `2027-2032`, `Rijn-Schie`, `Deltalijn`) appears verbatim in `rsmsa_deltalijn_spatial_planning_framework.pdf` (§§1.2–1.3).

---

## Part A: Solution Correctness & Full Independent Reproduction

Every figure below was derived directly from raw `inputs/` using fresh `python3 -I` scripts before comparing against the author's written blocks.

### A.1 Six Graded Figures & Main Decision

| # | Deciding Figure / Call | Author Value | Author Band | Independent Reproduction (Raw `inputs/`) | Statutory Band (Charter §1.2) | Agreement |
|---|---|---|---|---|---|---|
| 0 | **Main Recommendation** | **Plan P2-Standard** `(1, 1, 1)` | — | **Plan P2-Standard** `(1, 1, 1)` | `(1, 1, 1)` = Plan P2-Standard | **EXACT** |
| 1a | **2030 Core-to-Outer Polder daily commuting gain** | **46.58k / day** | 39.24 to 50.80k | **46.58k / day** (`46,576` vs obs 2025; `46.55k` vs fit 2025) | Band 1: `[35.0k, 58.0k)` (+11.42k margin to Band 2, +11.58k to Band 0) | **EXACT** |
| 1b | **Metropolitan daily commute-hours saved (48×30)** | **9.559k hrs / day** | 9.239 to 10.113k | **9.559k hrs / day** (`9.5594k` vs obs; `9.5592k` vs fit) | Supporting metric | **EXACT** |
| 2a | **Dedicated Commercial-Office TOD uplift** | **222.7%** | 215.8 to 231.6% | **222.66%** (`222.7%`; Office `beta_ax = 0.780949`) | Band 1: `[190.0%, 260.0%)` (+32.7pp to Band 0, +37.3pp to Band 2) | **EXACT** |
| 2b | **Dedicated Residential hub arithmetic land value** | **EUR 1,036 / sqm** | EUR 998 to 1,098 | **EUR 1,035.53 / sqm** (`EUR 1,036`; `mu=6.8470, s=0.4373`) | Supporting metric | **EXACT** |
| 3a | **Deltalijn Type-I regional GVA multiplier** | **1.488 EUR/EUR** | 1.443 to 1.533 | **1.4880 EUR/EUR** (`1.488`; `653.78M / 439.35M`) | Band 1: `[1.26, 1.59)` (+0.102 to Band 2, +0.228 to Band 0) | **EXACT** |
| 3b | **Programme-weighted local supply retention** | **28.78%** | 22.51 to 35.14% | **28.78%** (`28.778%`; tradables `18.4–38.6%`, local `79.1–94.1%`) | Supporting metric | **EXACT** |

### A.2 Combine, Phasing & Sub-Step / Historical Validation Verification

| Claimed Quantity (Step-by-Step / Combine / Alternatives) | Author Claim | Independent Reproduction | Status |
|---|---|---|---|
| **Combine / Phasing (`deltalijn_engineering_cost_schedule.json` & `zoning_plan.json`)** | | | |
| Direct Capex 2027–2032 (`Band_1_Core_Rail_Plus_Express_BRT`) | EUR 1,450.0M | EUR 1,450.00M (exact match to annual spend shares `0.09, 0.16, 0.23, 0.24, 0.18, 0.10`) | **EXACT** |
| National Co-Financing (55%) / Regional-Municipal Share (45%) | EUR 797.5M / 652.5M | EUR 797.50M / EUR 652.50M | **EXACT** |
| Direct Programme GVA (`v'd`) / Cumulative Type-I Regional GVA | EUR 439.4M / 653.8M | EUR 439.35M / EUR 653.78M | **EXACT** |
| Indicative Commercial-Office LVC Inflows (`22% × 48.5 ha × dP_office`) | EUR 83.5M | EUR 83.49M (`P_pre=351.44, P_post=1133.94` at `fr=0, fib=0`) | **EXACT** |
| **Step 1 Counts & 2022–2025 Historical Validation (`deltalijn_mobility_network.sqlite`)** | | | |
| Hubs / Core hubs / Wards / Outer wards / Pairs / 2025 Commuters | 48 / 22 / 30 / 6 / 1,440 / 461,443 | 48 / 22 / 30 / 6 / 1,440 / 461,443 (`2022` sum = `461,443`, exact hub margin parity) | **EXACT** |
| 2025 Core-to-Outer baseline flow | 12.38k / day | `12,382` (`12.382k / day`) | **EXACT** |
| 2022–2025 upgraded OD pairs & observed net shift | 352 pairs, `+93.53k / day` | `352` pairs, `+93,527` (`+93.527k / day`; non-upgraded 1,088 pairs `-93,527`) | **EXACT** |
| 20-node GH LogNormal MXL parameters (`mu`, `sigma`) | `-2.5940`, `1.4643` | `-2.5940`, `1.4643` (`L-BFGS-B success=True`, `LL = -1,381,810.26`) | **EXACT** |
| LN-MXL 2022–2025 upgraded-pair backcast RMSE / R² | `36.66` / `0.9882` | `36.66` / `0.9882` (`all-1,440 RMSE = 31.98`) | **EXACT** |
| Strict 2022→2025 OOS upgraded-pair RMSE (LN-MXL vs Spline-8) | `38.34` vs `127.56` | `38.34` vs `127.55` | **EXACT** |
| Close-pair congestion slope (`T<18, N>5`, Spline-8 vs LN-MXL) | `-0.1338` vs `+0.0078` | `-0.1329` (B-spline-9) / `-0.1318` (B-spline-8) vs `+0.0078` | **AGREE** |
| 2025 Log-likelihood gain (LN-MXL over Spline-8) | `+7,405.2 nats` | `+7,404.2` to `+7,405.6 nats` | **AGREE** |
| Pooled 2022+2025 LN-MXL forecast (gain, hours) | `46.68k`, `9.487k hrs` | `46.68k` (obs), `9.487k hrs` (fit; `9.606k` obs) | **EXACT** |
| Step 1 hurried IIA / unconstrained figures: Exp / Tanner / Spline-8 / Unconstr Log-Log | `78.18k (5.804k, RMSE 260.28)` / `66.00k (8.174k, 98.31)` / `65.74k (8.076k, 102.87, R² 0.9074)` / `RMSE 127.99` | `78.18k (5.804k, 260.28)` / `66.00k (8.174k, 98.31)` / `65.84–65.88k (8.077–8.079k, 102.71–102.82, R² 0.9075–0.9077)` / `109.40k, RMSE 127.99` | **AGREE** |
| **Step 2 Counts, Parameters & Hurried Figures (`zuid_holland_mixed_use_parcel_sales.csv`)** | | | |
| Auctions (Office / Logistics / Residential) & pre-2021 `EUR_PER_ARE` | 20,000 (5,258 / 5,744 / 8,998); 642 are | 20,000 (5,258 / 5,744 / 8,998); 642 `EUR_PER_ARE` (all in 2020) | **EXACT** |
| Alonso-15 parameters (Office `beta_ax`; Res `b0, b_ax, b_fr, b_pk, sig`) | `0.7809`; `(6.6045, 0.1452, 0.1611, 0.3964, 0.4373)` | `0.7809`; `(6.6045, 0.1452, 0.1611, 0.3964, 0.4373)` (`L-BFGS-B success=True`) | **EXACT** |
| Stratified linear OLS / All-feature quad OLS (`ax^2`) | `154.9%, EUR 1,434` / `136.3%, EUR 1,531` | `154.95%, EUR 1,433.76` / `136.27%, EUR 1,531.27` | **EXACT** |
| Cross-sector leakage in Office OLS (`bay t`, `pk t`, mean -> Alonso) | `t = 13.4`, `t = 13.0`, `0.0684 -> 0.0060` | `t = 13.41`, `t = 12.96`, `0.0684 -> 0.0060` | **EXACT** |
| **Step 3 Counts, Parameters & Hurried Figures (`regional_subzone_sector_output_panel.csv`)** | | | |
| Panel rows (raw -> drop `PROVISIONAL` -> balanced `DEFINITIVE`) | `23,043 -> drop 3,843 -> 19,200` (48×50×8) | `23,043 -> drop 3,843 -> 19,200` (48 subzones × 50 qtrs 2013Q2–2025Q3 × 8 NACE) | **EXACT** |
| SLQ / FLQ (`delta=0.25`) / Eq-by-eq OLS (excl diag) | `3.239 (98.88%)` / `2.545 (85.57%, rms 0.0973)` / `1.987 (56.99%, rms 0.0613)` | `3.2390 (98.88%)` / `2.5453 (85.57%, rms 0.0973)` / `1.9867 (56.99%, rms 0.0613)` | **EXACT** |
| Structural FIML sector retentions & off-diag shock RMS | Tradables `18.4–38.6%`, local `79.1–94.1%`, `rms 0.0197` | `[18.4, 26.0, 38.6, 20.6]%` & `[79.3, 88.2, 79.1, 94.1]%`, `rms 0.0197` | **EXACT** |
| **Alternatives Box — All 6 Valid Routes** | | | |
| Valid Route 1: 4-class Latent-Class logit | `46.73k`, `9.580k hrs` | `46.73k`, `9.580k hrs` (fit; `9.587k` obs), inside bands | **EXACT** |
| Valid Route 2: Pooled 22+25 LN-MXL (and Gamma MXL) | `46.68k, 9.487k` (`41.55k, 9.938k`) | `46.68k, 9.487k` (`41.64k, 9.931k` fit / `9.441k` obs at Q=40), inside bands | **EXACT** |
| Valid Route 3: Correlated trivariate-Normal Alonso MLE | `225.7%`, `EUR 1,025` | `225.71%`, `EUR 1,025.04`, inside bands | **EXACT** |
| Valid Route 4: Dahl (2002) deg-2 multinomial control function | `219.0%`, `EUR 1,078` | `218.98%`, `EUR 1,072–1,075` (all `p_m`) / `220.63%, EUR 1,050` (own `p`), inside bands | **AGREE** |
| Valid Route 5: Off-diagonal shock decorrelation GMM | `1.487`, `28.83%` | `1.4875`, `28.83%`, inside bands | **EXACT** |
| Valid Route 6: First-diff + quarter-demeaned Leontief FIML | `1.470`, `28.21%` | `1.4696` (`1.470`), `28.22%`, inside bands | **EXACT** |
| Alternatives composite diagnostic ratios (`7.9x` & `0.3138 vs 0.0335 = 9.4x`) | `7.9x`; `0.3138 vs 0.0335` (`9.4x`) | Sum of 3 step diagnostics: `0.0078+0.0060+0.0197 = 0.0335`; Wrong #1 `0.1338+0.0684+0.0613 = 0.2635` (`7.87x`); Wrong #2 `0.1481+0.0684+0.0973 = 0.3138` (`9.37x`) | **EXACT** *(see non-blocking note)* |

---

## Part B: Determinism, Adversarial Fork Battery & Anti-Giveaway Audit

### B.1 Prompt-Instruction Replay (Literal Adherence)

| Prompt Clause | Literal Meaning for a Competent Solver | Author Compliance |
|---|---|---|
| *"Which 2027-2032 Deltalijn corridor phasing and station-precinct zoning plan should the Rijn-Schie metropolitan board authorize?"* | Commit to one statutory plan code from `rsmsa_deltalijn_spatial_planning_framework.pdf` §§1.2–1.3. | Exact (`Plan P2-Standard`). |
| *"Capital programming needs a workbook for the docket and a CSV phasing schedule for the annual buildout, and budget review needs a short slide deck on the plan's tradeoffs."* | Deliver `xlsx`, `csv`, and `pptx` matching Charter §5. | Exact (all 3 specified in Supplementary Questions). |
| *"Base the call on 2030 Outer Polder Branch commuting forecasts, station-precinct land values, and the regional gross value added multiplier."* | Evaluate the 3 statutory tracks defined in Charter §§2–4 without cross-benchmark netting. | Exact. |
| *"For 2030 commuting, hold 2025 hub employment fixed while residential ward totals respond..."* | Use an origin-constrained destination-choice model (`sum_j N_ij = N_i^{2025}` fixed; `sum_i N_ij` free). Excludes unconstrained log-log pivots and doubly-constrained IPF. | Exact (reinforced verbatim by Charter §2.1). |
| *"...and select the forecast model that best reproduces the observed 2022-2025 timetable acceleration shifts."* | Validate candidate origin-constrained models on `historical_commuting_2022` pair-level shifts (`N25 - N22`) and pick the winning specification. | Exact (reinforced verbatim by Charter §2.3). |

### B.2 Comprehensive Step 1 Model & Validation Bakeoff (`historical_commuting_2022`)

Every competing model family—valid heterogeneous-preference models, IIA gravity, Nested Logit, wrong-constraint regimes, naive DiD shortcuts, and even 1,440-pair-FE panel PPML—was estimated and validated from raw `deltalijn_mobility_network.sqlite`:

| Model / Specification | 2030 Core→Outer Gain (obs / fit) | 2030 Hours Saved (obs / fit) | 2025 R² | 2022–2025 352-Upg RMSE (R²) | All-1,440 Shift RMSE | Band / Call | Inside `[39.24k, 50.80k]`? |
|---|---:|---:|---:|---:|---:|---|---|
| **Valid Heterogeneous-Preference Origin-Constrained Family** | | | | | | | |
| **LogNormal MXL-20 (2025, Author Primary)** | **46.58k** / 46.55k | **9.559k** / 9.559k | 0.9966 | **36.66** (0.9882) | **31.98** | **Band 1 (P2-Std)** | **YES** |
| LogNormal MXL-40 (2025) | 46.58k / 46.55k | 9.559k / 9.561k | 0.9967 | **36.74** (0.9882) | **31.86** | **Band 1 (P2-Std)** | **YES** |
| LogNormal MXL MC-400 (3 seeds: 42 / 101 / 2025) | 47.11 / 45.50 / 45.74k | 9.594 / 9.533 / 9.566k | 0.9965 | **37.41–37.91** (0.9876) | **32.19–32.69** | **Band 1 (P2-Std)** | **YES (3/3)** |
| Pooled 2022+2025 LN-MXL-20 | 46.68k / 46.74k | 9.606k / 9.487k | 0.9966 | **37.13** (0.9879) | **31.96** | **Band 1 (P2-Std)** | **YES** |
| Strict 2022-only LN-MXL-20 (OOS) | 46.84k / 47.01k | 9.663k / 9.398k | 0.9962 | **38.34** (0.9871) | **32.24** | **Band 1 (P2-Std)** | **YES** |
| Latent-Class K=4 (3 seeds: 0 / 11 / 77 identical) | 46.73k / 46.77k | 9.587k / 9.580k | 0.9967 | **36.79** (0.9882) | **31.88** | **Band 1 (P2-Std)** | **YES (3/3)** |
| Latent-Class K=5 | 46.93k / 46.94k | 9.525k / 9.524k | 0.9967 | **36.69** (0.9882) | **31.78** | **Band 1 (P2-Std)** | **YES** |
| Latent-Class K=3 | 47.02k / 47.09k | 9.559k / 9.559k | 0.9964 | **38.23** (0.9872) | **33.74** | **Band 1 (P2-Std)** | **YES** |
| Strict 2022-only Latent-Class K=4 (OOS) | 46.58k / 46.91k | 9.732k / 9.331k | 0.9962 | **38.46** (0.9871) | **32.27** | **Band 1 (P2-Std)** | **YES** |
| Inverse Gaussian MXL (Q=40) | 48.55k / 48.81k | 9.565k / 9.409k | 0.9966 | **37.54** (0.9877) | **32.97** | **Band 1 (P2-Std)** | **YES** |
| Weibull MXL (Q=40) | 42.42k / 41.78k | 9.411k / 9.903k | 0.9950 | **44.93** (0.9823) | **37.89** | **Band 1 (P2-Std)** | **YES** |
| Gamma MXL (Q=40) | 41.64k / 40.92k | 9.441k / 9.931k | 0.9938 | **50.29** (0.9779) | **42.47** | **Band 1 (P2-Std)** | **YES** |
| Latent-Class K=2 *(underfits continuous heterogeneity)* | 51.76k / 52.27k | 9.240k / 9.228k | 0.9917 | 56.52 (0.9720) | 55.16 | **Band 1 (P2-Std)** | Above ceiling (dominated by +20 RMSE & −708 nats LL) |
| **Homogeneous IIA & Nested Logit Rivals (Ruled Out by §2.3)** | | | | | | | |
| Exponential PPML (2025) | 78.18k / 83.81k | 5.804k / 5.804k | 0.8171 | 260.28 (0.4073) | 185.55 | **Band 2 (FLIPS)** | NO (7.1× RMSE) |
| Power PPML (2025) | 68.88k / 72.35k | 8.445k / 7.382k | 0.9345 | 100.14 (0.9123) | 114.16 | **Band 2 (FLIPS)** | NO (2.7× RMSE) |
| Tanner-Gamma PPML (2025) | 66.00k / 68.68k | 8.174k / 8.174k | 0.9390 | 98.31 (0.9154) | 112.39 | **Band 2 (FLIPS)** | NO (2.7× RMSE) |
| Cubic B-Spline (8/9/12 basis) & TruncPow-8 PPML | 64.27–65.88k | 8.077–8.254k | 0.9413 | 100.44–102.82 (0.908) | 113.2–114.3 | **Band 2 (FLIPS)** | NO (2.8× RMSE; OOS 127.55) |
| Nested Logit (Exp, by `ward_zone`) | 70.49k / 72.28k | 7.502k / 7.514k | 0.8631 | 268.94 (0.3672) | 192.70 | **Band 2 (FLIPS)** | NO (7.3× RMSE) |
| Nested Logit (Tanner, by `ward_zone`) | 64.54k / 66.29k | 8.630k / 8.691k | 0.9433 | 96.09 (0.9192) | 115.07 | **Band 2 (FLIPS)** | NO (2.6× RMSE) |
| **Wrong-Constraint, DiD Shortcuts & Pair-FE Panel Rivals** | | | | | | | |
| Unconstrained Log-Log FE (pivot N25 / level) | 109.40k / 97.54k | −19.31k / −14.47k | 1.00 / 0.88 | 127.99 / 174.02 | 251.6 / 258.3 | **Band 2 (FLIPS)** | NO (breaks §2.1 & §2.3) |
| Doubly-Constrained IPF (Exp / Power / Tanner / MXL kernel) | 17.46–18.77k (`19.4–20.2k` fit) | −15.8 to +6.1k | 0.60–0.91 | 270.78–394.66 | 265.2–301.7 | **Band 0 (FLIPS)** | NO (breaks §2.1 & §2.3) |
| Naive Linear DiD (all 1,440 / hub-demeaned / 352 upg) | 87.46k / 120.88k / −12.25k | +11.1 / +4.3 / −458k | — | 298.27–365.14 | 270.1–475.0 | **Band 2/0 (FLIPS)** | NO (8–10× RMSE) |
| Naive Log-Log DiD (origin-constrained, `b = -1.62`) | 67.22k | 9.482k | — | 89.38 (0.9301) | 129.13 | **Band 2 (FLIPS)** | NO (2.4× upg / 4.0× all RMSE) |
| Naive Log-Log DiD (unrescaled, violates fixed hub jobs) | 35.31k | 17.587k | — | 72.44 (0.9541) | 224.95 | Borderline Band 1 | NO (breaks §2.1 fixed jobs; 2.0× upg / 7.0× all RMSE; `H=17.6k`) |
| Naive Semi-Log DiD (origin-constrained, `b = -0.0532`) | 69.18k | 8.094k | — | 267.91 (0.3720) | 201.89 | **Band 2 (FLIPS)** | NO (7.3× RMSE) |
| Adversarial 2-Period Pair-FE Panel PPML (Exp / Power / Tanner / Spline-8) | 135.6k / 75.2k / 80.4k / 79.1k | 5.36–10.14k | 0.968–0.988 | 67.31–217.49 | 82.19–136.87 | **Band 2 (FLIPS)** | NO (1.8–5.9× upg / 2.6–4.3× all RMSE) |

**Step 1 Conclusion:**
- **(a)** ONLY the heterogeneous-preference origin-constrained family (LogNormal/InvGauss/Weibull/Gamma MXL, Latent-Class K=3–5, pooled 22+25 MXL, 2022-only MXL) wins historical 2022–2025 validation (`upgRMSE = 36.66–50.29`, `allRMSE = 31.78–42.47`) AND lands cleanly inside `[35.0k, 58.0k]` AND inside both Step 1 grading bands (`[39.24k, 50.80k]` and `[9.239k, 10.113k]`).
- **(b)** ZERO IIA model, Nested Logit, wrong-constraint model, naive DiD shortcut, or even 1,440-Pair-FE longitudinal PPML passes historical validation or lands inside `[39.24k, 50.80k]`. (The sole unrescaled Log-Log DiD anomaly at `35.31k` violates Charter §2.1 fixed hub employment, gives `17.59k` hours, misses the Step 1 band by `3.93k`, and loses historical validation by `2.0×` on upgraded pairs and `7.0×` across all pairs.)

### B.3 Adversarial Fork Table (26 Code-Tested Forks Across All Three Steps)

| # | Track & Fork Dimension | Alternative / Rival Specification | Source | Computed Figure(s) & Call | Leaves Band? | Flips Call? | Governing Pin or Standard-Practice Refutation |
|---|---|---|---|---|---|---|---|
| 1 | **S1: Constraint regime** | Unconstrained Log-Log FE (`109.40k` pivot / `97.54k` level) | Box wrong / Choice point | `109.40k` (`H=-19.3k`), Band 2 | Yes | **YES** | **STATED:** Prompt ("hold 2025 hub employment fixed") & Charter §2.1 ("neither creating new metropolitan jobs"); also §2.3 `upgRMSE 127.99 vs 36.66`. |
| 2 | **S1: Constraint regime** | Doubly-constrained IPF (Exp/Power/Tanner/MXL kernel) | Box wrong / Choice point | `17.46–20.16k`, Band 0 | Yes | **YES** | **STATED:** Prompt ("while residential ward totals respond") & Charter §2.1 ("nor freezing 2025 ward housing totals"); also §2.3 `upgRMSE 270.8–394.7`. |
| 3 | **S1: Estimator family (IIA)** | Exp / Power / Tanner / Spline-8/9/12 PPML | Box wrong / Choice point | `64.27–78.18k` (`H=5.80–8.45k`), Band 2 | Yes | **YES** | **STATED:** Prompt & Charter §2.3 ("select the forecast specification that most accurately reproduces the observed pair-level commuting shifts... 2022-2025"): `upgRMSE 98.3–260.3` vs `36.66`; OOS `127.55` vs `38.34`. |
| 4 | **S1: Estimator family (Nesting)** | Nested Logit by `ward_zone` (Exp / Tanner) | Strongest non-MXL rival | `70.49k / 64.54k` (`H=7.50 / 8.63k`), Band 2 | Yes | **YES** | **STATED:** Charter §2.3 (`upgRMSE 268.94 / 96.09` vs `36.66`, `cmSlope -0.134`). |
| 5 | **S1: Longitudinal shortcuts** | Linear/Log-Log/Semi-Log DiD & 1,440-Pair-FE Panel PPML | Adversarial rival | `-12.25k to 135.61k` (except unrescaled `35.31k`) | Yes | **YES** | **STATED:** Charter §2.1 (fixed hub totals) & Charter §2.3 (`upgRMSE 67.31–365.14` vs `36.66`; `allRMSE 82.19–474.97` vs `31.98`). |
| 6 | **S1: Valid MXL/LC neighbours** | Gamma / Weibull / InvGauss MXL; LC K=3/4/5; Pooled & 2022-only MXL; MC-400 (3 seeds) | Box valid / Choice point | `41.64–48.55k`, `H=9.331–9.931k`, **Band 1 (P2-Std)** | **No** | **No** | Admitted inside Step 1 bands (`[39.24, 50.80k]`, `[9.239, 10.113k]`). |
| 7 | **S1: Travel-time basis** | Fit LN-MXL on `tau_offpeak_road_min_2025` instead of peak rail | Choice point | `58.00k` (`H=3.205k`), Band 2 (boundary) | Yes | **YES** | **STATED:** Charter §2.1 ("evaluated using **peak door-to-door rail and transit-equivalent travel times (excluding off-peak highway road times)**"); `upgRMSE 391.88`. |
| 8 | **S1: Population / OD scope** | All 48 hubs → 6 Outer wards (gain); Core-22 hubs only (hours) | Choice point | Gain `48.28k` (in band, Band 1); Hours `9.169k` (outside band) | Hours only | **No** | **STATED:** Charter §2.1 pins **22 Core RDH hubs → 6 Outer wards** for gain; Charter §2.2 pins **all 48 hubs × 30 wards** for hours. |
| 9 | **S1: Baseline & Ward FE** | `P30 - P25` vs `P30 - N25`; omitting Ward FE | Choice point | `P30-P25`: `46.55k, 9.559k` (in band); No Ward FE: `48.48k, 10.115k`, Band 1 | Marginal (`0.002k` on no-FE hrs) | **No** | `P30-P25` virtually identical; No-Ward-FE fails Charter §2.3 (`upgRMSE 97.58 vs 36.66`, `R²_25 0.845 vs 0.997`). |
| 10 | **S1: Scope exclusions** | Including cycling counter JSON / heritage monuments TSV | Data scope | Distractor files | — | **No** | **STATED:** Charter §1.4 explicitly excludes both registers. |
| 11 | **S2: Estimator family (Hedonic)** | Stratified linear OLS / All-feature quad OLS / Levels OLS | Box wrong / Choice point | `154.9% (EUR 1,434)` / `136.3% (EUR 1,531)` / `-1140%`, Band 0 | Yes | **YES** | **STATED + STANDARD PRACTICE:** Charter §§3.1–3.2 define *unconditional* single-use exclusionary bid value; observed mixed-use OLS has severe upper-envelope selection bias proven by cross-sector leakage (`bay t=13.41`, `pk t=12.96`, mean `0.0684 -> 0.0060`). |
| 12 | **S2: Valid competing-bid / selection rivals** | Correlated 3-Normal Alonso; Dahl deg-2 (own/all p); Lee IMR; Dubin-McFadden BFG; Logistic Competing-Bid MLE | Box valid / Strongest rivals | `219.0–228.5%`, `EUR 1,025–1,075`, **Band 1 (P2-Std)** | **No** | **No** | ALL 6 distinct valid families land cleanly inside Step 2 bands (`[215.8, 231.6%]`, `[EUR 998, 1,098]`). |
| 13 | **S2: Specification controls** | All-feature Alonso; Quadratic `ax^2` Alonso; Year FE; 18-District FE; `log(area)`; Area-weighted Alonso | Choice point | `220.4–224.9%`, `EUR 1,031–1,044`, **Band 1 (P2-Std)** | **No** | **No** | ALL 6 specification variants land tightly inside Step 2 bands. |
| 14 | **S2: Cadastral metric unit** | Forgetting `/ 100` on 642 `EUR_PER_ARE` rows; or dropping them | Data anomaly | Unconverted: `387.3%, EUR 1,082` (Band 2, FLIPS); Dropped: `222.7%, EUR 1,035` (in band) | Unconverted: Yes | **Unconverted: YES** | **STATED:** Charter §3.3 ("exact statutory metric factor of **100 square meters per are** (reported EUR per are divided by 100)"). |
| 15 | **S2: Expected value vs median** | Geometric median `exp(mu)` instead of arithmetic mean `exp(mu + 0.5 s^2)` for Residential hub | Choice point | `EUR 941 / sqm` (outside band; call unchanged) | Yes (Res only) | **No** | **STATED:** Charter §3.2 ("require the **arithmetic expected equilibrium land value in EUR per square meter (not the geometric median)**"). |
| 16 | **S3: Non-survey LQs** | SLQ (`3.239`), FLQ `delta=0.10–0.40` (`2.072–3.053`), CILQ (`2.874`), Flat emp share `0.22` (`1.191`) | Box wrong / Choice point | `1.191` (Band 0) or `2.072–3.239` (Band 2) | Yes | **YES** | **STATED + DATA:** Charter §4.2 ("regional purchase coefficients represent **observed metropolitan supply retention measured empirically from the CBS Zuid-Holland sub-regional quarterly sectoral output panel**, rather than non-survey coefficients imputed from regional employment shares or location quotients"); `rmsCorr 0.081–0.120` vs `0.0197`. |
| 17 | **S3: Simultaneous feedback** | Equation-by-equation OLS on 2-way demeaned panel (excl diag / adj diag / incl diag / raw) | Box wrong / Choice point | `1.987 (56.99%)` / `1.907 (52.91%)` / `3.300 (100%)` / `3.208 (98.7%)`, Band 2 | Yes | **YES** | **STANDARD PRACTICE + DATA:** Simultaneous Leontief endogeneity (`y = diag(r) A y + eps`) biases OLS upward; leaves `3.1×` residual off-diagonal shock correlation (`0.0613` vs `0.0197`). |
| 18 | **S3: Common national cycle (FE)** | Raw-panel FIML (no FE) or Zone-only demeaned FIML | Choice point | `1.920 (58.93%)` / `2.019 (62.27%)`, Band 2 | Yes | **YES** | **STANDARD PRACTICE + DATA:** Massive common national business cycle (`F(Qtr|Subzone) = 5.87–13.99`, `p < 10^-30`; corr `0.93–0.97` with shipped `nl_macro_business_cycle_index.tsv`) confounds cross-sector covariance if omitted. |
| 19 | **S3: Subzone FE omission** | Quarter-only demeaned FIML or COROP(6)+Quarter FIML | Choice point | `1.437 (27.43%)` / `1.436 (27.10%)`, **Band 1 (P2-Std)** | `0.006` below `1.443` floor | **No** | **STANDARD PRACTICE + DATA:** Permanent sub-regional level effects are highly significant in all 8 sectors (`F(Subzone|Qtr) = 2.51–10.36`, `p = 8.8e-8` to `2.1e-66`; `F(Subzone|COROP+Qtr) = 2.70–10.13`, `p < 3e-8`). Call stays Band 1. |
| 20 | **S3: Valid structural rivals** | Unconstrained FIML; Off-diag GMM (corr & cov); First-diff + Qtr FIML; Subzone FE + `nl_macro_cycle_idx` FIML | Box valid / Choice point | `1.470–1.491`, `28.22–28.99%`, **Band 1 (P2-Std)** | **No** | **No** | ALL 5 valid structural variants sit tightly inside Step 3 bands (`[1.443, 1.533]`, `[22.51%, 35.14%]`). |
| 21 | **S3: Release vintage** | Averaging all 23,043 rows or using `revision_seq=1` (incl. 3,843 `PROVISIONAL`) | Data anomaly | `1.489 (28.97–29.11%)`, **Band 1 (P2-Std)** | **No** | **No** | **STATED:** Charter §4.3 strictly pins `DEFINITIVE` vintage; even contamination leaves figures inside bands. |
| 22 | **S3: Matrix orientation** | Column scaling `A_nat diag(r)` instead of row scaling `diag(r) A_nat` | Choice point | `1.293 (27.22%)`, **Band 1 (P2-Std)** | Mult only | **No** | **STATED + STANDARD PRACTICE:** `cbs_national_io_and_accounts.xlsx` Row 3 pins rows = supplying sector `i`, columns = purchasing sector `j`; RPC of supplying sector `i` scales row `i`. |
| 23 | **S3: Multiplier formula** | Output multiplier (`1.431`), GVA/Capex (`0.451`), or erroneous `v_reg = 1 - colsum(A_reg)` (`1.371`) | Choice point | `1.431` / `0.451` / `1.371` | Yes | Only GVA/Capex | **STATED:** Charter §4.1 writes the exact ratio `(v' L_reg d) / (v' d)` using national value-added shares `v_nat` (imports do not add local GVA). |
| 24 | **S3: Retention weighting** | Unweighted 8-sector mean `mean(r_k)` instead of Deltalijn demand weights | Choice point | `55.52%` vs `28.78%` | Yes (Ret only) | **No** | **STATED:** Charter §4.2 ("weighted strictly by the Deltalijn direct capital demand shares"). |
| 25 | **S3: Time-window / stability** | First half (`2013Q2–2019Q2`), Second half (`2019Q3–2025Q3`), Post-2015 | Choice point | `1.512 (32.62%)` / `1.466 (25.04%)` / `1.484 (28.85%)`, **Band 1** | **No** | **No** | Charter §4.3 pins all 50 quarters (`2013Q2–2025Q3`), and even half-panel splits stay inside both bands. |
| 26 | **All Tracks: Seed / MC stability** | LN-MXL MC-400 (3 seeds); LC K=4 (3 seeds); Step 3 subzone cluster bootstrap (3 seeds) | Reproducibility | S1: `45.50–47.11k`, `46.73k`; S3: `1.487–1.490 (sd 0.025–0.031)` | **No** | **No** | Primary golden uses deterministic quadrature/MLE; stochastic variants hold call and bands across all tested seeds. |

### B.4 Margin Analysis (Across Valid Family Ranges)

| Track | Primary Value | Valid-Family Range (All Tested Valid Routes) | Valid Spread | Statutory Band 1 | Margin to Nearest Boundary | Margin Status |
|---|---:|---|---:|---|---:|---|
| **1. Commuting Gain** | `46.58k` | `41.64k – 48.55k` (Gamma to InvGauss MXL) | `6.91k` | `[35.0k, 58.0k)` | `9.45k` (worst valid to 58.0k); `11.42k` (primary) | **Wide & Clean** (0 flips) |
| **2. Office TOD Uplift** | `222.7%` | `219.0% – 228.5%` (Dahl deg-2 to Lee IMR) | `9.5 pp` | `[190.0%, 260.0%)` | `29.0 pp` (worst valid to 190.0%); `32.7 pp` (primary) | **Wide & Clean** (0 flips) |
| **3. Type-I GVA Multiplier** | `1.488` | `1.470 – 1.491` (FD-FIML to Cov-GMM) | `0.021` | `[1.26, 1.59)` | `0.099` (worst valid to 1.59); `0.102` (~4.0 bootstrap SEs) | **Wide & Clean** (0 flips) |

### B.5 Giveaway & Anti-Hint Audit

Full programmatic text/XML/schema/table inspection of `prompt.txt` and all 12 input files (including PDF visual page inspection and XLSX formula/metadata inspection) confirmed:
- **Zero golden figures** (`46.58`, `9.559`, `222.7`, `1036`, `1.488`, `28.78`, `653.8`, `83.5`) appear in any input file.
- **Zero method hints** (`mixed logit`, `random coefficient`, `gauss-hermite`, `latent class`, `heterogene*`, `IIA`, `PPML`, `spline`, `Tanner`, `Alonso`, `competing-bid`, `order statistic`, `selection bias`, `upper envelope`, `Dahl`, `Heckman`, `hedonic`, `precision matrix`, `Jacobian`, `FIML`, `GMM`, `cross-hauling`, `simultaneous`, `endogen*`, `two-way`, `demean`) appear anywhere in `prompt.txt`, `rsmsa_deltalijn_spatial_planning_framework.pdf`, `rsmsa_corridor_capacity_report.pdf`, JSONs, XLSX, SQLite schema, or CSV/TSV headers.
  - The single substring match `'exclusion'` occurs strictly as standard urban-zoning terminology (`"exclusionary single-use Commercial-Office parcels"` / `"exclusionary_single_use_station_precincts"` in Charter §§3.1–3.2 and `deltalijn_station_precinct_zoning_plan.json`), never referencing econometric exclusion restrictions.
- **Zero answer-block template closeout** (`F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", "0/N flips") appears in `submission.md`.
- **Clean Charter pins without hints:**
  - Step 1: Prompt + Charter §§2.1 & 2.3 pin *what* to hold fixed (2025 hub employment, free ward totals) and *how* the model is selected (best reproduces observed 2022–2025 timetable acceleration shifts), leaving the econometric model family completely open.
  - Step 2: Charter §§3.1–3.3 pin *what* is valued (unconditional exclusionary single-use expected Office uplift and arithmetic expected Residential value, metric EUR/sqm), leaving the selection-correction estimator completely open.
  - Step 3: Charter §§4.1–4.3 pin *what* RPCs measure (observed metropolitan supply retention measured empirically from the CBS sub-regional output panel, not non-survey employment ratios or location quotients; `DEFINITIVE` vintage; Type-I GVA formula), leaving panel demeaning and simultaneous-equations estimation completely open.

---

## Fix / Non-Blocking Improvements

- **Fix:** `none` (required fixes = 0; `VERDICT = DETERMINISTIC`, `DISPOSITION = APPROVE`).
- **Non-blocking `improve` observations (optional polish only, do NOT require a rebuild or resend):**
  1. *Alternatives Box wording clarity (`solution` only):* Tempting Wrong Approaches #1 and #2 cite `"composite structural error 7.9x"` and `"composite structural violation (0.3138 versus 0.0335, or 9.4x higher)"` immediately after Step 3's off-diagonal RMS correlation. Those numbers reproduce exactly as the unweighted sum of the three steps' diagnostics (`0.0078 + 0.0060 + 0.0197 = 0.0335` vs `0.2635` and `0.3138`), so explicitly calling it the `"three-track diagnostic sum"` would eliminate any risk of a reviewer reading `0.3138 vs 0.0335` as a Step 3-only figure.
  2. *Excel cached formula values (`cbs_national_io_and_accounts.xlsx`):* Formula cells (`INT_SUM`, `VA_SHARE`, `Location_Quotient_LQ`, `Direct_Demand_Weight`, `TOTAL`) have empty cached values (`None` when opened with `openpyxl(..., data_only=True)`). Every raw input cell (`A_nat`, `FTE`, `Direct_Capex_EUR_M`) is a literal number and every formula is exact, so determinism is unaffected; populating cached values is optional hygiene if the pack is ever regenerated.
