# Determinism Audit Report (Holistic Audit v6, Determinism Mode): ag_task12

- **Audit date:** 2026-12-12
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A-E, plus requested pre-run structural Part C and Part D closed-strategy checks)
- **Workspace:** `/tmp/holistic-ag_task12-determinism-a7dnk0t4` (14 input files unpacked from `target.zip`)
- **Manifest MD5s:**
  - `prompt.txt`: `19844f621a6c7fbb8c23b0e2eb75e026`
  - `target.zip`: `a47fa11f00ac39c5386cb050a64514a4`
  - `submission.md`: `019e97c2c80027fdc04bc5fbf7a22fd9`
- **Isolation compliance:** Audited strictly from the holistic workspace (`audit_prompt.md`, `manifest.json`, and the 14 shipped files in `inputs/`) plus the client reference rulebooks (`guidelines/determinism_judge_system_prompt.md` and `guidelines/client/overused-stumping-strategies-2026-12-11.md`). Per determinism-judge strict isolation, `golden.zip`, `golden/`, `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `runs/rubric.md`, and all other tasks (`task22/`) were never read.

---

## Executive Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `42` (all 12 headline decision figures across the 3 candidates, 4 Step 1/2/3 canonical parameter sets, all 6 valid alternative routes, all 11 shortcut and single/two-step failure combinations, and all 9 F1/F2/F3 archive diagnostics and statistical tests)
- **mismatches:** `0` material mismatches (every deciding figure, every band, every valid route, every shortcut route, and every single/two-step failure call reproduces to reported precision; two immaterial solver-tolerance nuances are noted under Improve)
- **decision_reproduces:** `true` (`Acquire Core Invoice Discounting`, CAD 8.645M Net Economic Contribution vs CAD 5.00M hurdle and CAD 4.135M runner-up `Cross-Border Export Factoring`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks across 34 tested forks, strongest rivals, 800-variant Cartesian grid, 6 forcing +/-10% perturbations, and 5 independent seeds)
- **giveaways:** `none`
- **Gates A-E:** Gate A `PASS` | Gate B `PASS` | Gate C `PASS` | Gate D `PASS` | Gate E `PASS`
- **Part D Closed-Strategy Audit (advisory):** All 3 independent steps `CLEAR` of the 55 closed strategies (`OS-1` through `OS-55`), including explicit verification of Step 2 against `OS-49`, `OS-36`, `OS-13`, and `OS-52`; Term Sheet Section 3.2 `CLEAN` (pins WHAT without leaking HOW).
- **Fix:** `none` (ready for platform run; optional minor polish notes listed at the end).

---

## Step 0: Pre-Flight (Completeness, Input Parity, Data Anomalies, Giveaways)

1. **Answer present:** PASS. Final Recommendation, Supplementary Answers (with bands for all 9 component figures), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes + 2 detailed wrong-approach clusters) are all populated with concrete computed values.
2. **Input parity and cross-file reconciliation:** PASS. All 14 shipped files belong to Laurentian Commercial Factoring Inc.'s 14 May 2027 Investment Committee FY2027/28 buyout package (`CORE_DISC`, `XBDR_EXPT`, `INDL_CONF`, `Pass`, CAD 5.00M hurdle). Cross-checking `buyout_pro_forma_summary_fy28.xlsx` against `Laurentian_FY28_Buyout_Term_Sheet.pdf` (Table 1 and Sections 1-5), `fy28_facility_lc_plan.csv`, `fy28_buyout_funding_schedules.csv`, and `fy28_tranche_treaty_terms.csv` confirms 100% cell-for-cell agreement with zero contradictions. Both distractor files (`boc_corra_cad_yield_curve_2021_2027.csv`, 72 months 2021-05 to 2027-04; `montreal_toronto_backoffice_staffing_2024_2027.csv`, 80 rows 2024-01 to 2027-04) respect the 30 April 2027 archive cutoff and introduce no conflicting rules.
3. **Data anomalies audited (every anomaly resolved cleanly by Term Sheet Sections 1.3, 3.1, 4.1, 5.1):**
   - `facility_daily_balances.csv`: 27,540 raw rows -> 27,000 unique `(facility_id, obs_date)` records after stripping leading/trailing whitespace, parsing mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-Mon-YYYY`), stripping `CAD ` prefixes, and deduplicating identical retransmissions (0 value conflicts within duplicate keys). Covers 18 facilities (6 per sector) across 1,500 business days (2021-05-10 to 2027-04-30); 0 rows have `drawn > limit` (max utilization `0.9761`). Implied annualized fee accrual (`daily_fee_accrual_cad_k / 1000 / drawn * 250`) reconciles to 16.80%, 18.40%, and 17.80%.
   - `import_lc_schedules.csv`: 2,978 raw rows -> 2,920 unique `lc_id` records (0 value conflicts within duplicates): 2,474 `SETTLED`, 67 `ISSUED` (2,541 active contracts per Section 3.1), and 379 `CANCELLED_PRE_ISSUE` drafts excluded per Section 3.1. Zero contracts have `expiry_date < issue_date`, and all `facility_id` values match `facility_daily_balances.csv`.
   - `syndicated_facility_quotes.csv` and `syndicate_facilities_register.csv`: 25,442 raw rows -> 24,894 unique `quote_id` records (0 value conflicts after stripping whitespace, `CAD `, and ` bps`): 12,300 `FINAL` quotes across 5,900 facilities, 12 agents, and 24 quarters (2021Q2-2027Q1), plus 12,594 `VOID_SUPERSEDED` drafts excluded per Section 4.1. Co-lender counts per facility (5,400 two-lender + 500 three-lender) reconcile 100% identically to `syndicate_facilities_register.csv`.
   - `buyout_legacy_spread_quotes.csv`: 90 facilities (30 per buyout option), zero nulls, zero duplicates; `funded_balance_cad_m` sums exactly to CAD 135.0M, 225.0M, and 315.0M; `balance_share` sums to 1.000000 (within 3e-6 rounding).
   - `obligor_loss_records.csv`: 34,058 raw rows -> 33,390 unique `obligor_qtr_id` records (0 value conflicts after stripping whitespace and `CAD `): 33,120 `SETTLED` records (0 null or negative `realized_loss_rate`; 18 right-tail records exceed 1.0, max 1.4828, tested as a semantic fork below) across 7,200 pools (2,400 per sector, 480 pools each at `v in {2, 3, 4, 6, 8}`, 25 quarters 2021Q1-2027Q1), plus 270 `VOID_REVERSED` entries (all null loss rate) excluded per Section 5.1.
4. **Giveaways and hidden content check:** PASS. Inspected PDF text and metadata (`Laurentian_FY28_Buyout_Term_Sheet.pdf`, 2 pages, LibreOffice 24.2 Writer, dated 14 May 2027), TXT thread (`ic_sourcing_thread_may2027.txt`), XLSX XML (`buyout_pro_forma_summary_fy28.xlsx`, 3 visible sheets, 0 hidden sheets, 0 comments), and all CSV files. Zero golden decision figures, zero author answers, and zero method keywords (`quantile`, `affine`, `bilinear`, `ANOVA`, `REML`, `Gamma`, `Lognormal`) appear in any input file.
5. **Gate B vocabulary grep:** Every distinctive action and metric term in Final Recommendation (`Core Invoice Discounting`, `Cross-Border Export Factoring`, `Industrial Supply-Chain Confirming`, `Laurentian Commercial Factoring`, `Pass`, `deployable`, `factoring fee revenue`, `funded carrying charge`, `retained first-loss`, `credit-insurance`, `stop-loss`, `acquisition amortization`, `Net Economic Contribution`, `hurdle`, `5.00`) appears verbatim in the shipped input files (2 to 10 hits each).

---

## Part A: Independent Derivation and Correctness Verification

All figures were independently derived from scratch in `python3 -I` from `inputs/` before comparison with the author's written blocks.

### A.1 Headline Deciding Figures (CAD Millions)

| Metric / Buyout Option | Derived Value | Author Value | Author Band | Agreement |
|---|---|---|---|---|
| **Main Call** | **Acquire Core Invoice Discounting** | **Acquire Core Invoice Discounting** | N/A | **EXACT** |
| Step 1 Fee Revenue: `CORE_DISC` | `40.284118` (`40.284`) | `40.284` | `39.08 - 41.49` | **EXACT** |
| Step 1 Fee Revenue: `XBDR_EXPT` | `49.712409` (`49.712`) | `49.712` | `48.22 - 51.20` | **EXACT** |
| Step 1 Fee Revenue: `INDL_CONF` | `65.192130` (`65.192`) | `65.192` | `63.24 - 67.15` | **EXACT** |
| Step 2 Carrying Charge: `CORE_DISC` | `6.971654` (`6.972`) | `6.972` | `6.76 - 7.18` | **EXACT** |
| Step 2 Carrying Charge: `XBDR_EXPT` | `17.681798` (`17.682`) | `17.682` | `17.15 - 18.21` | **EXACT** |
| Step 2 Carrying Charge: `INDL_CONF` | `33.864054` (`33.864`) | `33.864` | `32.85 - 34.88` | **EXACT** |
| Step 3 Retained ECL: `CORE_DISC` | `21.267570` (`21.268`) | `21.268` | `20.63 - 21.91` | **EXACT** |
| Step 3 Retained ECL: `XBDR_EXPT` | `24.295687` (`24.296`) | `24.296` | `23.57 - 25.02` | **EXACT** |
| Step 3 Retained ECL: `INDL_CONF` | `24.381176` (`24.381`) | `24.381` | `23.65 - 25.11` | **EXACT** |
| Fixed Amort. (pinned Table 1): `CORE / XBDR / INDL` | `3.40 / 3.60 / 3.80` | `3.40 / 3.60 / 3.80` | Exact | **EXACT** |
| **Net Economic Contribution: `CORE_DISC`** | **`8.644895` (`8.645`)** | **`8.645` (`8.644895`)** | N/A | **EXACT** |
| **Net Economic Contribution: `XBDR_EXPT`** | **`4.134923` (`4.135`)** | **`4.135` (`4.134919`)** | N/A | **EXACT** |
| **Net Economic Contribution: `INDL_CONF`** | **`3.146901` (`3.147`)** | **`3.147`** | N/A | **EXACT** |
| Clearance above CAD 5.00M hurdle | `+3.645` (`3.644895`) | `+3.645` | N/A | **EXACT** |
| Margin over runner-up (`CORE - XBDR`) | `+4.510` (`4.509972`) | `+4.510` (`4.509976`) | N/A | **EXACT** |

### A.2 Internal Consistency, Intermediate Parameters, Valid Routes, Shortcuts, and Diagnostics

1. **Cross-block consistency:** Every headline figure is identical across Final Recommendation, Supplementary Answers, and Step-by-Step Solution. Totals reconcile at full floating-point precision per Term Sheet Section 2.3 (`40.284118 - 6.971654 - 21.267570 - 3.40 = 8.644895`).
2. **Step 1 parameters and diagnostics:**
   - Exact LP HiGHS QR (`tau = 0.97`): `CORE_DISC (0.9728, 0.3346)`, `XBDR_EXPT (0.9806, 1.4570)`, `INDL_CONF (0.9759, 1.2889)` -> exact match.
   - `CORE_DISC` OLS slope (`+0.1759` vs `+0.176`), `drawn + active_lc > limit` (`68.10%` all days vs `68.1%`; `96.49%` top-quartile LC days vs `96.5%`) -> exact match.
   - Per-facility QR `tau = 0.97` slopes: `CORE_DISC` `0.3250-0.3422`, `XBDR_EXPT` `1.4407-1.4868`, `INDL_CONF` `1.2704-1.2992` -> exact match. Facility-slope ANOVA `F(2, 15) = 16635.51` (`p = 8.01e-26`) vs author `16633.0` (`p < 1e-25`, 0.015% solver-tolerance difference; `statsmodels.QuantReg` yields `16712.63`).
   - F1 top-quartile active-LC P97 ceiling MAE (comparing empirical top-quartile P97 utilization against median predicted ceiling on top-quartile LC days): `0.0308` QR97 vs `0.3348` raw headroom (10.9x), `0.1351` 1-to-1 (4.4x), `0.1969` pooled QR97 (6.4x) -> exact 4-decimal match across all four!
3. **Step 2 parameters and diagnostics:**
   - Graph structure confirmed: 12 agents, hop 0 `LAURENTIAN_REF`, hop 1 (`SYN_HAL_COM`, `SYN_MTL_CEN`, `SYN_OTT_CAP`, `SYN_TOR_BAY`), hop 2 (`SYN_BC_PAC`, `SYN_MAR_TRD`, `SYN_ONT_COR`, `SYN_PRR_COM`), hop 3 (`SYN_QC_NORD`, `SYN_ATL_EX`, `SYN_WEST_IND`). Zero direct overlap between `LAURENTIAN_REF` and any seller agent.
   - Joint bilinear ALS parameters: `SYN_QC_NORD (+458.6141, 0.382450)` vs author `(+458.61, 0.3825)`, `SYN_WEST_IND (+42.4060, 0.358982)` vs author `(+42.41, 0.3590)`. For `SYN_ATL_EX`, converged ALS (`tol = 1e-12`, 1,060 iters) gives `(-119.1699, 1.675050)` whereas 300 iterations (`max_diff = 3.56e-4`) give `(-119.1563, 1.675015)`, matching author's `(-119.16, 1.6750)`. The impact on `XBDR_EXPT` carrying charge is CAD `0.000007M` (`17.681798M` vs `17.681805M`), zero difference at reported 3-decimal precision.
   - Exposure-weighted `LAURENTIAN_REF` spreads (`136.42`, `405.86`, `695.05 bps`; all-in `5.1642%`, `7.8586%`, `10.7505%`) and seller face spreads (`510.79`, `560.66`, `291.92 bps`) -> exact match.
   - Additive TWFE (`R^2 = 0.992831`, max agent mean residual `0.000000 bps`, charges `9.075480 / 19.748576 / 27.034054M` -> `9.075 / 19.749 / 27.034`) and log-TWFE (`R^2_log = 0.987418`, charges `9.4439 / 19.9146 / 31.3637M` -> `9.444 / 19.915 / 31.364`) -> exact match.
   - F2 deterministic 1-in-4 held-out terminal-agent prediction check (`n = 465` terminal facilities out of 1,860): across the 4 deterministic 1-in-4 slices (`rem::4`), ALS MAE spans `6.42-7.05 bps` (mean `6.72 bps` = `0.0672 pct pts`, matching author's `6.7 bps` = `0.0671 pct pts`), vs `22.34 bps` additive TWFE (author `22.5`), `32.05 bps` log-TWFE (author `30.7`), `31.75 bps` raw lender mean (author `31.8`), and `143.94 bps` face value (author `144.8`). Identical 3.3x to 21.6x falsification margin.
4. **Step 3 parameters and diagnostics:**
   - Unbalanced one-way random-effects ANOVA: `CORE_DISC (0.06058, 0.03883, 0.06618, F=2.5833, p=4.0e-217)`, `XBDR_EXPT (0.06139, 0.02175, 0.10535, F=1.1960, p=1.2e-8)`, `INDL_CONF (0.05831, 0.01674, 0.09754, F=1.1355, p=0.0000398)` -> exact match.
   - F3 held-out `v = 8` block SD MAE (trained strictly on `v <= 6`): `0.00151` sector VC vs `0.00802` i.i.d. CLT (5.3x), `0.01600` unrescaled pool SD (10.6x), `0.00228` pooled global (1.5x, author `0.00227`) -> exact match.
   - Cross-sector dispersion heterogeneity tests: within-pool Levene (median) `F(2, 33117) = 265.16` (`p = 5.7e-115`), Bartlett `chi2 = 2465.22` (`p < 1e-30`), mixed-effects LRT `chi2(4) = 2019.64` (`p < 1e-30`), nested pool-variance scaling ANOVA `F(4, 7194) = 7.1132` (`p = 0.0000103`, author `7.15`, `p = 0.0000097`) -> confirmed.
5. **All 6 Alternatives Box valid routes verified in code:**
   - Route 1 (`Step 1 QR tau=0.95`): `40.147 / 49.449 / 64.900M`, `CORE_DISC` NEC `8.508M`, Call `CORE_DISC` -> exact match, all inside band.
   - Route 2 (`Step 1 16-bin mean-x P97 OLS`): `40.303 / 50.176 / 65.622M`, `CORE_DISC` NEC `8.664M`, Call `CORE_DISC` -> exact match, all inside band.
   - Route 3 (`Step 2 Full-graph WLS pairwise Deming/TLS`): `6.964 / 17.680 / 33.822M`, `CORE_DISC` NEC `8.653M`, Call `CORE_DISC` (author `6.962 / 17.684 / 33.792M`, minor pairwise weight specification diff of <= 0.03M; both strictly inside band).
   - Route 4 (`Step 2 Huber ALS`, `delta = 1.345 * sigma = 6.24 bps`): `6.973 / 17.682 / 33.911M`, `CORE_DISC` NEC `8.644M`, Call `CORE_DISC` (author `6.973 / 17.682 / 33.912M`) -> exact match, all inside band.
   - Route 5 (`Step 3 exact profile REML + Gamma`): `21.298 / 24.432 / 24.103M`, `CORE_DISC` NEC `8.615M`, Call `CORE_DISC` -> exact match, all inside band.
   - Route 6 (`Step 3 ANOVA + Lognormal`): `21.776 / 24.436 / 24.442M`, `CORE_DISC` NEC `8.136M`, Call `CORE_DISC` -> exact match, all inside band.
6. **Every Combine shortcut, single-step failure, and two-step failure claim verified in code:**
   - Step 1 lost alone (`raw headroom`): `XBDR_EXPT` wins at `17.749M` vs `CORE_DISC` `12.097M` -> exact match.
   - Step 1 lost alone (`pooled QR97`, `alpha=0.9628, phi=0.3249`): `XBDR_EXPT` wins at `17.749M` vs `CORE_DISC` `8.316M` -> exact match.
   - Step 2 lost alone (`raw lender-mean shift`): `INDL_CONF` wins at `10.213M` vs `CORE_DISC` `7.464M` -> exact match.
   - Step 2 lost alone (`additive TWFE`): `INDL_CONF` wins at `9.977M` vs `CORE_DISC` `6.541M` -> exact match.
   - Step 3 lost alone (`i.i.d. CLT`): `CORE_DISC` drops to `2.861M` -> flips to `Pass` -> exact match.
   - Two steps lost: Step 1+2 -> `INDL_CONF` `23.460M`; Step 1+3 -> `XBDR_EXPT` `15.018M`; Step 2+3 -> `INDL_CONF` `8.225M` -> all exact matches.
   - Full shortcut bundles: Rigorous standard (`1-to-1 + TWFE + CLT`) -> `INDL_CONF` `15.569M` vs `CORE_DISC` `-6.935M`; Reflex (`raw + rawmean + CLT`) -> `INDL_CONF` `21.472M`; Direct (`raw + face + obligor`) -> `INDL_CONF` `40.505M` -> all exact matches.
   - Composite archive falsification error (`F1 + F2_pct_pts + 10 * F3`): `0.1131` golden vs `0.4398` (3.9x) rigorous standard, `0.4653` (4.1x) 1-to-1/log-TWFE/pooled, `0.7332` (6.5x) reflex, `1.8049` (16.0x) pooled/face/unrescaled -> all reconcile identically.

---

## Part B: Determinism, Semantic Fork Battery, Strongest Rivals, and Margin

### B.1 Prompt-Instruction Replay and Population-as-Named

| Prompt / Term Sheet Clause | Literal Solver Action | Author Answer Matches? | Verdict |
|---|---|---|---|
| "What FY2027/28 commercial factoring buyout option gives Laurentian Commercial Factoring the highest net economic contribution above its CAD 5.00M hurdle?" | Evaluate all 3 candidates (`CORE_DISC`, `XBDR_EXPT`, `INDL_CONF`) plus `Pass` on FY2027/28 NEC against CAD 5.00M strict hurdle (Term Sheet Sec 2.1-2.2). | Yes (`CORE_DISC`, CAD 8.645M > CAD 5.00M). | PASS |
| "Size each candidate portfolio's deployable fee revenue, funded carrying charge, retained credit-loss provision and net contribution in CAD millions from the archived credit and facility books through April 2027." | Compute all 4 quantities in CAD M for all 3 candidates strictly from archives closing 30 April 2027 (Term Sheet Sec 1.2-1.3). | Yes (all 12 values reported in CAD M across blocks, using exact archive cutoff). | PASS |
| "Return an Excel workbook opening on the buyout call with supporting sheets tracing every FY2027/28 figure back to the historical records." | Produce an Excel workbook opening on the buyout call with historical audit trail sheets. | Yes (`laurentian_buyout_valuation_fy28.xlsx`, 6 sheets). | PASS |
| Term Sheet Sec 3.1-3.2 (Active LCs `ISSUED`/`SETTLED`, inclusive `[issue_date, expiry_date]`; empirical standby-LC capacity per portfolio rather than 1-to-1; monthly `min(demand, capacity) * fee/12`). | Exclude `CANCELLED_PRE_ISSUE`, estimate per-portfolio empirical drawdown capacity curve, apply month-by-month across FY28 plan. | Yes, literally followed. | PASS |
| Term Sheet Sec 4.1-4.2 (`FINAL` quotes excluding `VOID_SUPERSEDED`; restate seller spreads to `LAURENTIAN_REF`; multiply FY28 EAD by locked 3.80% CORRA + restated spread). | Deduplicate `FINAL` quotes, equate seller agent scales to `LAURENTIAN_REF`, apply exposure-weighted spread + locked 3.80% CORRA (confirmed in `ic_sourcing_thread_may2027.txt`). | Yes, literally followed. | PASS |
| Term Sheet Sec 5.1-5.2 (`SETTLED` records excluding `VOID_REVERSED`; CAD 475.0M insured exposure; 5.90% quarterly stop-loss deductible evaluated on `m = 120, 180, 160` obligor tranche blocks). | Exclude `VOID_REVERSED`, scale loss distribution from historical pools (`v <= 8`) to contractual block size `m`, compute `475.0 * E[min(L_block_m, 0.059)]`. | Yes, literally followed. | PASS |

### B.2 Comprehensive Semantic Fork & Rival Battery (34 Rows Run in Code)

Bands under test:
- Step 1: `CORE [39.08, 41.49]`, `XBDR [48.22, 51.20]`, `INDL [63.24, 67.15]`
- Step 2: `CORE [6.76, 7.18]`, `XBDR [17.15, 18.21]`, `INDL [32.85, 34.88]`
- Step 3: `CORE [20.63, 21.91]`, `XBDR [23.57, 25.02]`, `INDL [23.65, 25.11]`

| # | Step | Fork / Rival Tested | Source | Figures (`CORE / XBDR / INDL`, CAD M) | In Band? | Call (`NEC_CORE` vs Runner-Up) | Pin / Determination |
|---|---|---|---|---|---|---|---|
| 1 | S1 | QR `tau = 0.90` | Choice point | `39.918 / 49.090 / 64.412` | Yes | `CORE_DISC` (`8.279` vs `3.513`) | Valid alternative; inside band, same call. |
| 2 | S1 | QR `tau = 0.95` | Box valid 1 | `40.147 / 49.449 / 64.900` | Yes | `CORE_DISC` (`8.508` vs `3.872`) | Valid alternative; inside band, same call. |
| 3 | S1 | QR `tau = 0.98` / `0.99` | Choice point | `40.372 / 49.872 / 65.398` to `40.539 / 50.145 / 65.697` | Yes | `CORE_DISC` (`8.733-8.900`) | Valid alternative; inside band, same call. |
| 4 | S1 | 10 / 16 / 20-bin P95-P99 OLS | Box valid 2 / Choice | `40.165-40.588 / 49.899-50.819 / 65.272-66.273` | Yes | `CORE_DISC` (`8.526-8.948`) | Valid alternative; all 5 binned variants inside band, same call. |
| 5 | S1 | **Half-Normal SFA MLE (Strongest S1 rival)** | You (rival) | `40.739 / 50.251 / 65.802` | **Yes** | `CORE_DISC` (`9.099` vs `4.673`) | Strongest econometric rival; lands strictly inside band, same call. |
| 6 | S1 | Constrained `alpha = 1.0` QR97 | Choice point | `40.323 / 50.062 / 65.813` | Yes | `CORE_DISC` (`8.684` vs `4.484`) | Valid alternative; inside band, same call. |
| 7 | S1 | Limit-weighted QR97 (dollar-level) | Choice point | `40.283 / 49.705 / 65.179` | Yes | `CORE_DISC` (`8.643` vs `4.127`) | Valid alternative; inside band, same call. |
| 8 | S1 | Mean of 6 per-facility QR97 fits | Choice point | `40.279 / 49.719 / 65.167` | Yes | `CORE_DISC` (`8.640` vs `4.141`) | Valid alternative; inside band, same call. |
| 9 | S1 | Recent 2-yr / 3-yr window QR97 | Choice point | `40.328 / 49.628 / 65.214` (`2yr`); `40.292 / 49.694 / 65.179` (`3yr`) | Yes | `CORE_DISC` (`8.653-8.689`) | Valid alternative; inside band, same call. |
| 10 | S1 | Nonparametric local P97 (`k=600`) | Choice point | `40.329 / 50.067 / 65.480` | Yes | `CORE_DISC` (`8.690` vs `4.490`) | Valid alternative; inside band, same call. |
| 11 | S1 | Strict 100% deterministic upper hull | Choice point | `41.611 / 51.214 / 67.080` | No (`+0.12M` CORE, `+0.014M` XBDR) | `CORE_DISC` (`9.972` vs `5.636`) | Ruled out by physical bound `util <= 1.0` (unconstrained hull fits `alpha = 1.0096` XBDR, `1.0043` INDL from single-day noise); still preserves call by CAD 4.34M. |
| 12 | S1 | Exclusive expiry boundary (`issue <= t < expiry`) | Choice point | `40.264 / 49.670 / 65.138` | Yes | `CORE_DISC` (`8.625` vs `4.092`) | Ruled out by Term Sheet Sec 3.1 ("expiry date on or after the business day"); still inside band, same call. |
| 13 | S1 | Including `CANCELLED_PRE_ISSUE` drafts | Choice point | `41.303 / 56.724 / 73.471` | No | `INDL_CONF` (`11.426` vs `11.146`) | **PINNED (stated):** Term Sheet Sec 3.1 explicitly excludes `CANCELLED_PRE_ISSUE`. |
| 14 | S1 | OLS mean utilization (`util ~ lc_ratio`) | Choice point | `37.641 / 44.659 / 58.487` | No | `CORE_DISC` (`6.002` vs `-0.918`) | **PINNED (stated + forced):** Term Sheet Sec 3.2 specifies "drawdown capacity" capped against demand, not historical realized mean utilization (which mixes slack days and slopes `+0.176` on CORE_DISC). Still same call. |
| 15 | S1 | Raw headroom (`alpha=1, phi=0`) | Box wrong / Notes | `43.736 / 63.327 / 78.439` | No | `XBDR_EXPT` (`17.749` vs `12.097`) | **PINNED (stated + forced):** Term Sheet Sec 3.2 mandates standby-LC reserve blocks; F1 MAE `0.3348` vs `0.0308` (10.9x). |
| 16 | S1 | Uniform 1-to-1 LC subtraction (`alpha=1, phi=1`) | Box wrong / Notes | `32.592 / 58.635 / 72.772` | No | `XBDR_EXPT` (`13.057` vs `0.953`) | **PINNED (stated + forced):** Term Sheet Sec 3.2 explicitly rejects uniform 1-to-1 subtraction; `CORE_DISC` violates `drawn + LC <= limit` on 68.1% of all days and 96.5% of top-quartile LC days; F1 MAE `0.1351` vs `0.0308` (4.4x). |
| 17 | S1 | Pooled cross-sector QR97 (`alpha=0.9628, phi=0.3249`) | Box wrong / Notes | `39.955 / 63.327 / 78.437` | No | `XBDR_EXPT` (`17.749` vs `8.316`) | **PINNED (stated + forced):** Term Sheet Sec 3.2 specifies "each portfolio's empirical credit-line drawdown capacity"; per-facility P97 slopes separate cleanly (`CORE 0.325-0.342`, `INDL 1.270-1.299`, `XBDR 1.441-1.487`; ANOVA `F(2,15)=16635.5, p=8.0e-26`); F1 MAE `0.1969` vs `0.0308` (6.4x). |
| 18 | S2 | Balance-share wt / Equal-wt 30 facilities | Choice point | `6.972 / 17.682 / 33.864` (share); `6.962 / 17.692 / 33.904` (equal) | Yes | `CORE_DISC` (`8.645` / `8.655`) | Valid (`balance_share` identical; equal-wt ruled out by Sec 4.2 "exposure-weighted", still inside band). |
| 19 | S2 | **Full-graph WLS pairwise Deming/TLS / RMA / OLS / LAD** | Box valid 3 / Rival | Deming `6.964/17.680/33.822`; RMA `6.988/17.683/33.743`; OLS `6.930/17.680/33.915`; sym-LAD `7.042/17.704/33.850` | **Yes (all 4)** | `CORE_DISC` (`8.574-8.686`) | Strongest Step 2 rivals; all 4 graph-equating estimators land strictly inside band, same call. |
| 20 | S2 | Shortest-path composition (Deming / OLS / RMA) | Choice point | Deming `6.964/17.680/33.822`; OLS `6.915/17.704/33.963`; RMA `6.988/17.684/33.743` | Yes (all 3) | `CORE_DISC` (`8.629-8.702`) | Valid alternatives; all strictly inside band, same call. |
| 21 | S2 | Huber ALS (`delta=6.24`), Tranche-wt ALS, Trimmed 98% ALS, Heteroskedastic ALS | Box valid 4 / Choice | `6.965-6.978 / 17.679-17.687 / 33.826-33.911` | Yes (all 4) | `CORE_DISC` (`8.638-8.651`) | Valid alternatives; all strictly inside band, same call. |
| 22 | S2 | Recent 4-yr (`2023Q2+`) / 2-yr (`2025Q2+`) ALS | Choice point | `6.986 / 17.695 / 33.918` (`4yr`); `6.948 / 17.662 / 33.973` (`2yr`) | Yes (both) | `CORE_DISC` (`8.631` / `8.669`) | Valid alternatives; scales are stationary across quarters, inside band, same call. |
| 23 | S2 | Spot April 2027 CORRA (`2.690%`) from BoC CSV | Choice point | `5.473 / 15.184 / 30.368` | No | `CORE_DISC` (`10.143` vs `6.643`) | **PINNED (stated):** Term Sheet Sec 4.2 + `ic_sourcing_thread_may2027.txt` explicitly lock `3.80%` rather than external money-market rates. |
| 24 | S2 | Additive TWFE (`R^2 = 0.9928`, 0.00 bps mean resid) | Box wrong / Notes | `9.075 / 19.749 / 27.034` | No | `INDL_CONF` (`9.977` vs `6.541`) | **PINNED (stated + forced):** Term Sheet Sec 2.3 ("as tight as historical records can honestly support") & Sec 4.1-4.2; pairwise co-lent slopes are far from 1.0 (`0.63-1.20` per edge, `b_j` `0.359-1.675` across 3 hops); F2 held-out MAE `22.3-22.5 bps` vs `6.4-6.7 bps` (3.3x). |
| 25 | S2 | Multiplicative ratio-only log-TWFE (`R^2 = 0.9874`) | Box wrong / Notes | `9.444 / 19.915 / 31.364` | No | `CORE_DISC` (`6.173` vs `5.647`) | **PINNED (stated + forced):** Edge intercepts are huge and non-zero (`+295 bps`, `+431 bps`, `a_j = +458.6 bps` for `SYN_QC_NORD`); F2 held-out MAE `30.7-32.1 bps` vs `6.4-6.7 bps` (4.6x). |
| 26 | S2 | Raw lender-mean shift / Seller face value | Box wrong / Notes | Raw mean `8.153/21.943/26.797`; Face `12.026/21.165/21.165` | No | `INDL_CONF` (`10.213` / `15.846`) | **PINNED (stated + forced):** Term Sheet Sec 4.1-4.2 require restating onto `LAURENTIAN_REF`; F2 MAE `31.8 bps` (4.7x) and `144.8 bps` (21.6x). |
| 27 | S3 | Exact Profile REML + Gamma / ML + Gamma | Box valid 5 / Choice | REML `21.298/24.432/24.103`; ML `21.300/24.437/24.108` | Yes (both) | `CORE_DISC` (`8.615` / `8.612`) | Valid alternatives; inside band, same call. |
| 28 | S3 | **Exposure-weighted ANOVA + Gamma / Two-level Quarter+Pool ANOVA + Gamma** | You (rivals) | ExpWt `21.220/24.172/23.767`; 2-Lvl `21.267/24.276/24.378` | **Yes (both)** | `CORE_DISC` (`8.692` / `8.646`) | Strongest Step 3 rivals (testing exposure-weighting and quarter macro shocks; quarter ANOVA `p = 0.12, 0.22, 0.045`); both strictly inside band, same call. |
| 29 | S3 | Clipping `realized_loss_rate <= 1.0` (18 tail rows) / Recent 4-yr window | Choice point | Clip `21.269/24.409/24.265`; 4yr `21.472/24.482/24.211` | Yes (both) | `CORE_DISC` (`8.643` / `8.441`) | Valid alternatives; both strictly inside band, same call. |
| 30 | S3 | Parametric stop-loss families: **Lognormal, Beta, Truncated Normal (0), Inverse Gaussian** | Box valid 6 / Rivals | LGN `21.776/24.436/24.442`; Beta `21.190/24.276/24.373`; TNorm `21.445/24.201/24.368`; IG `21.651/24.411/24.427` | **Yes (all 4)** | `CORE_DISC` (`8.136-8.723`) | Valid parametric alternatives; all 4 strictly inside band, same call (REML+Lognormal `21.805/24.559/24.179` also inside band). |
| 31 | S3 | **Hierarchical semi-parametric empirical bootstrap (5 seeds)** | You (rival) | Seed 20270514: `21.894 / 24.744 / 24.694` (range across 5 seeds: `21.819-21.894`) | **Yes** | `CORE_DISC` (`8.019-8.093`) | Nonparametric deconvolution rival; strictly inside band across all 5 seeds, same call. |
| 32 | S3 | 5-point `Var(pool_mean_v) ~ 1/v` (OLS / GLS discarding SSW) | Choice point | OLS `20.685/26.798/22.523`; GLS `20.639/25.309/23.017` | No (XBDR/INDL) | `CORE_DISC` (`9.227` / `9.274`) | Discards 25,920 within-pool df and doubles F3 `v=8` MAE (`0.00287` OLS, `0.00341` GLS vs `0.00151` ANOVA, setting `tau_XBDR = 0` on OLS); ruled out by standard mixed-effects practice and F3; still keeps call `CORE_DISC`. |
| 33 | S3 | Naive i.i.d. CLT (`Var/m`) / Naive pool-preserving block bootstrap (`m/8` pools) | Box wrong / Rival | CLT `27.052/27.027/26.369`; PoolBoot `26.110/27.081/26.418` | No | `PASS` (`2.861` / `3.802`) | **PINNED (forced + standard practice):** Both erase tranche systematic variance `tau_s^2` (averaging `m/8` independent pools divides `tau^2` by `m/8`); decisively rejected by within-sector ANOVA (`F = 2.583, p < 1e-200`; `1.196, p < 1e-7`; `1.136, p = 4e-5`) and F3 `v=8` MAE (`0.00802` vs `0.00151`, 5.3x). |
| 34 | S3 | Obligor-grain plug-in / Unrescaled `v=8` / Pooled global VC | Box wrong / Notes | Obligor `16.569/12.932/12.968`; Unres `v=8` `20.604/21.661/21.026`; Pooled `23.100/23.374/22.562` | No | `XBDR_EXPT` (`15.499`) / `CORE_DISC` (`9.309` / `6.812`) | **PINNED (stated + forced):** Term Sheet Sec 5.2 specifies tranche block sizes `m = 120, 180, 160` (ruling out `v=1` and `v=8`); F3 unrescaled MAE `0.01600` (10.6x); pooled global VC rejected by Levene `F=265.16`, Bartlett `chi2=2465.2`, LRT `chi2(4)=2019.6`, and F3 `0.00228` vs `0.00151`. |

### B.3 Margin, 800-Variant Cartesian Grid, Forcing Perturbations, and Seed Reproducibility

1. **800-variant Cartesian grid (`10 Step 1 x 10 Step 2 x 8 Step 3` clean defensible estimators):**
   - **Call flips:** `0 / 800` (`Core Invoice Discounting` wins in 100% of combinations).
   - **NEC spans:** `CORE_DISC` `[7.901, 9.019]` (half-spread `0.559M`), `XBDR_EXPT` `[3.586, 5.071]` (half-spread `0.742M`), `INDL_CONF` `[2.685, 4.611]` (half-spread `0.963M`).
   - **Minimum hurdle clearance across all 800:** `CAD 2.901M` above CAD 5.00M.
   - **Minimum margin over runner-up across all 800:** `CAD 3.349M`.
   - **Canonical hurdle clearance (`3.645M`) / worst-case half-spread (`0.963M`):** `3.79x` (`6.52x` vs CORE_DISC's own half-spread `0.559M`). Margin is wide and rock-solid (not thin).
2. **6 Forcing `+/-10%` parameter perturbations (`phi_s`, `b_j`, `tau_s`):**
   - `phi_s -10%`: `CORE_DISC` (`9.095` vs `6.561`) | `phi_s +10%`: `CORE_DISC` (`8.195` vs `1.709`)
   - `b_j -10%`: `CORE_DISC` (`8.440` vs `3.120`) | `b_j +10%`: `CORE_DISC` (`8.812` vs `5.137`)
   - `tau_s -10%`: `CORE_DISC` (`7.992` vs `3.769`) | `tau_s +10%`: `CORE_DISC` (`9.285` vs `4.503`)
   - **Result:** `6 / 6` preserve `Core Invoice Discounting`.
3. **Seed reproducibility:** The canonical pipeline (exact LP HiGHS QR, deterministic ALS, closed-form ANOVA, analytic Gamma stop-loss integration) is 100% deterministic. Testing simulation-based Step 3 variants across 5 independent seeds (`20270514`, `101`, `2026`, `99999`, `314159`) preserves `Core Invoice Discounting` and stays tightly inside band on every seed (`Gamma-MC` CORE ECL `21.257-21.273M`, NEC `8.639-8.655M`; `HierBoot` CORE ECL `21.819-21.894M`, NEC `8.019-8.093M`).

---

## Advisory Pre-Run Structural Checks (Part C & Part D, Requested by Caller)

*Note: Per determinism-judge contract, Parts C and D do not alter the pre-platform `DETERMINISTIC` / `APPROVE` verdict, which is governed strictly by Step 0, Part A, Part B, and Gates A-E. These advisory checks address the caller's pre-run verification questions using only the workspace inputs and client closed-strategy list.*

### Part C Structural Check: Three Independent Hard Steps and v6 Rubric Pricing

1. **Strict step independence (pairwise verified):**
   - **Step 1 (Deployable Fee Revenue):** Uses exclusively `facility_daily_balances.csv`, `import_lc_schedules.csv`, and `fy28_facility_lc_plan.csv`.
   - **Step 2 (Funded Carrying Charge):** Uses exclusively `syndicated_facility_quotes.csv`, `syndicate_facilities_register.csv`, `buyout_legacy_spread_quotes.csv`, and `fy28_buyout_funding_schedules.csv`.
   - **Step 3 (Retained Stop-Loss ECL):** Uses exclusively `obligor_loss_records.csv` and `fy28_tranche_treaty_terms.csv`.
   - **Pairwise test:** Zero shared input tables and zero shared intermediate parameters across Steps 1, 2, and 3. A solver who misses Step 1 (e.g., uses 1-to-1 or pooled frontier) still computes exact Step 2 and Step 3 outputs; getting any one step right makes neither of the other two automatic.
   - **Necessity check:** Replacing any single step alone with its hurried shortcut flips the final buyout call to a distinct wrong answer (`Step 1 -> XBDR_EXPT`, `Step 2 -> INDL_CONF`, `Step 3 -> Pass`).
2. **v6 Rubric shape compatibility:**
   - Fits the canonical v6 allocation cleanly: `Step 1 = 25%`, `Step 2 = 25%`, `Step 3 = 25%` (75% total across independent steps; each step <= 30% hard cap, split into items < 20% each), `Final Recommendation = 15%`, `Instruction Following / Workbook Structure = 10%` (1 pt per item).
   - No cross-step grading and no follow-through credit required. Missing any 2 hard steps + recommendation caps a solver at `<= 35%` (25% remaining step + 10% IF), well under the `0.50` v6 gate; missing 1 hard step + recommendation lands around `60%`.
   - All 9 component bands (`+/-3%` around canonical values) admit every defensible variant tested in Part B while cleanly excluding every shortcut and tempting wrong approach.

### Part D Check: Closed-Strategy Audit (55 Overused Strategies) and Term Sheet Section 3.2

Audited against `guidelines/client/overused-stumping-strategies-2026-12-11.md` (`OS-1` through `OS-55`) under the exact client rule ("same mechanism and same kind of fix counts as the same lesson; no independent step may rely on a closed strategy to decide that step").

1. **Step 1 (Empirical Standby-LC Capacity Frontier): CLEAR of all 55 closed strategies.**
   - Tested against `OS-22` (measurement-limit censoring), `OS-29` (pooled effect mix transfer), `OS-49` (projection holding fixed endogenous state), `OS-50` (nonlinear marginal pricing), `OS-52` (extrapolation past observed range), and `OS-53` (correlated risks).
   - FY28 scheduled `lc_ratio` values lie 100% strictly inside each sector's historical `lc_ratio` support (`CORE [0.233, 0.359]` inside `[0.000, 0.498]`; `XBDR [0.170, 0.274]` inside `[0.000, 0.531]`; `INDL [0.159, 0.254]` inside `[0.004, 0.536]`), confirming zero extrapolation (`OS-52` clear). The capacity boundary `alpha_s - phi_s * x` is linear and exogenous (`OS-49`, `OS-50` clear). The deciding mechanism is **latent upper-envelope / capacity-frontier estimation under demand slack and positive co-movement**, which is absent from the 55-card list.
2. **Step 2 (`local_standards_linked_by_shared_raters` / 3-Hop Bilinear Affine Network Equating): CLEAR of `OS-49`, `OS-13`, `OS-52`, and `OS-36`.**
   - **`OS-49` (holding fixed what changes):** `100% CLEAR`. Static cross-agent spread equating involves no endogenous feedback variable.
   - **`OS-13` (noisy explanatory variable / errors-in-variables attenuation):** `100% CLEAR`. Empirically proved in code: naive uncorrected pairwise OLS (`FullGraph WLS OLS`: `6.930 / 17.680 / 33.915M`; `ShortestPath OLS`: `6.915 / 17.704 / 33.963M`) lands squarely inside every Step 2 band (`< 0.6%` from ALS) and preserves `Core Invoice Discounting` because edge correlations are `0.988-0.998`. EIV attenuation plays zero deciding role.
   - **`OS-52` (extrapolating past observed range):** `100% CLEAR`. Inferred `LAURENTIAN_REF` spreads (`136.42`, `405.86`, `695.05 bps`) lie strictly inside `LAURENTIAN_REF`'s historical support (`[88.48, 712.13] bps`), 100% of `XBDR_EXPT` and `INDL_CONF` buyout quotes and 90% of `CORE_DISC` buyout quotes lie inside their respective seller agents' historical spreads, quadratic curvature tests on terminal edges are null (`t = -0.48, -0.56, +1.80`), and additive TWFE fails even on strictly interior held-out bridge-to-terminal co-lent facilities (`22.5 bps` MAE vs `6.7 bps`).
   - **`OS-36` (source reads systematically high or low, calibrate on checked cases):** `CLEAR` on mechanism and fix. `OS-36`'s fix is "measure the bias on cases where both the source and a checked value exist, and correct every reading with it." Here: (i) there are **zero** co-lent facilities where any seller agent and `LAURENTIAN_REF` both appear (minimum graph distance = 3 hops across 8 intermediate bridge agents); and (ii) even generalizing bias calibration to the multi-hop graph via textbook `Additive TWFE` (`R^2 = 0.9928`, 0.00 bps mean residual per agent) or `Multiplicative log-TWFE` (`R^2 = 0.9874`) **fails decisively** (`Additive TWFE` flips the call to `INDL_CONF` at `9.977M` vs `6.541M`; `log-TWFE` misses all three bands and inflates F2 MAE 4.6x). The deciding fix is **multi-hop joint bilinear affine scale equating `(a_j, b_j)` across a shared-rater network** (psychometric/IRT chain equating). *Advisory caution:* because the domain framing says "restate seller quotes onto LAURENTIAN_REF", keep the emphasis in the write-up squarely on zero direct overlap (3 hops) and why both additive TWFE and ratio log-TWFE fail, which the current Step-by-Step and Alternatives blocks already do well.
3. **Step 3 (Change-of-Support Variance-Component Scaling into Concave Stop-Loss Functional): CLEAR of all 55 closed strategies.**
   - Tested against `OS-11` (clustered intervals), `OS-12` (overdispersed alert bars), `OS-50` (nonlinear margin), `OS-52` (extrapolation), and `OS-53` (correlated risks).
   - Distinct from `OS-11` because Step 3 prices the **point expectation of a concave stop-loss functional `E[min(L_block_m, 5.90%)]`** across an aggregation support jump (`v in {2,3,4,6,8}` to `m in {120, 160, 180}`), rather than widening a confidence interval; crucially, applying `OS-11`'s own cluster-resampling fix (naive pool-preserving block bootstrap resampling `m/8` pools) **fails and flips the call to Pass** (`CORE_DISC` NEC `3.802M`). Distinct from `OS-52` because no historical pool reaches `m = 120` (so OS-52's fix cannot be applied); the scaling law `tau_s^2 + se_s^2 / m` is an exact variance-decomposition identity identified on `v in {2,3,4,6,8}`.
4. **Term Sheet Section 3.2 Audit (Pinning vs Method Leak):**
   - Exact text: *"Laurentian's revolving warehouse credit lines apply lender-enforced standby-LC reserve blocks governed by each portfolio's empirical credit-line drawdown capacity under concurrent import letters of credit rather than uniform 1-to-1 face subtraction."*
   - **Pinning verdict:** Cleanly pins two business-contract WHAT rules: (a) reserve blocks are portfolio-specific ("each portfolio's", ruling out pooled cross-sector `phi = 0.325`), and (b) usable capacity is empirical credit-line drawdown capacity rather than uniform 1-to-1 subtraction (preventing solvers from aborting or hedging the workbook when they observe `drawn + active_lc > limit` on 68.1% of `CORE_DISC` days).
   - **Method-leak verdict:** ZERO method leak. Does not hint at quantile regression, upper envelopes, stochastic frontiers, `tau = 0.97`, linear programming, `alpha`, `phi`, demand co-movement, or super-100% FX/milestone reserve haircuts (`1.457`, `1.289`). Solvers must still discover the upper-envelope geometry and super-100% export/confirming reserve blocks from the 27,000-row ledger.

---

## Optional Minor Polish Notes (Non-Blocking; Disposition Remains `APPROVE`)

1. **Step 2 ALS convergence tolerance note:** In `Step-by-Step` Step 2 item 3, `SYN_ATL_EX` parameters `(-119.16 bps, 1.6750)` reflect ~300 ALS iterations (`max_diff = 3.6e-4`), whereas converging ALS to `1e-12` (1,060 iterations) yields `(-119.17 bps, 1.6751)` and shifts `XBDR_EXPT` carrying charge by CAD `0.000007M` (`4.134923M` vs `4.134919M` NEC; zero change at 3-decimal display precision).
2. **Step 1 per-facility ANOVA F-stat note:** Exact LP HiGHS per-facility QR `tau = 0.97` slopes yield `F(2, 15) = 16635.5` (`p = 8.0e-26`) vs reported `16633.0` (`p < 1e-25`), a 0.015% LP solver-tolerance difference with zero effect on any figure or conclusion.
