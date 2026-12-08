# Determinism Check Report (Pass 2): ag_task12

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE
- **Audit Scope:** Holistic Audit v4 (determinism mode: Step 0, Part A, Part B) + Gates A to E supplement; difficulty not priced (no platform runs yet)
- **Staged Workspace:** `/tmp/holistic-ag_task12-determinism-64v4mx7o`
- **Manifest MD5s:**
  - `prompt.txt`: `9ccf0db8cf11cdaa7642bce3ba5c8a29`
  - `target.zip`: `8f8741307275d9cb33ddd03b8d8cf869`
  - `submission.md`: `847baca9d1202d0789fde53e0dcca86f`
- **Correctness:** pass
- **Figures Checked:** 71 (all 7 pool schedules x 7 columns = 49, 2 portfolio aggregates, 3 critical components, 12 conformance counts, 5 model/falsification totals, plus 11 claimed shortcut/rival figures and all 216-combo bands)
- **Mismatches:** 0
- **Decision Reproduces:** true
- **Determinism:** pinned
- **Unpinned Forks:** 0
- **Giveaway Check:** pass (zero leaks, zero hidden sheets, zero unshipped terms, zero golden outputs in inputs or XML/PDF metadata)
- **Gates A to E:** Gate A PASS, Gate B PASS, Gate C PASS, Gate D PASS, Gate E PASS

## Pass 1 Polish Items Verification

1. **Annuity factor precision (`22.615913`):** Confirmed in `SKO_Recovery_Valuation_Standard_2027.pdf` Section 1.2(c), which states `(1 - exp(-24 * 0.005)) / 0.005 = 22.615913 months` (exact value `22.61591266`). Using exact, 6-dp, or 4-dp (`22.6159` cited in Step 3 prose) changes no pool garnishment rate at 2 decimal places (diff < `0.00001 pp`).
2. **Wider method bands (post-break S3 `2024-2026` / `2025-2026`, LAD S1, full-quarter S2):** Confirmed. Post-break `2024-2026` (`C3 = 24.53%`, `Mean = 38.93%`, `SF = 107.93 pp`) and `2025-2026` (`C3 = 24.81%`, `Mean = 38.99%`, `SF = 107.91 pp`), full-quarter S2 excluding partial `2026-Q4` (`C2 = 3.64%`, `Mean = 39.27%`, `SF = 107.20 pp`), and smoothed L1/LAD S1 (`soft_l1` `f_scale = 0.002` to `0.05`: `C1 = 15.61%` to `15.71%`) all fall inside every stated 216-combo band. See non-blocking Note 1 regarding exact unsmoothed L1/LAD on rate residuals (`C1 = 15.53%`).
3. **Explicit recovery-rate residual objective in Step 2:** Confirmed verbatim (`minimizing bundle cash recovery-rate errors ((pred_cash - obs_cash) / bundle_gross_ead_eur_k) across all 4,200 bundles`), reproducing all S1 parameters and active pool rates to `0.00 pp`.
4. **Removal of unshipped abbreviation `ETUOIK` in Step 3:** Confirmed `0` occurrences across `audit_prompt.md` and all 14 input files.

## Step 0: Pre-Flight

- **Golden present:** PASS. Final Recommendation, Supplementary Questions 1 and 2, Critical Components (C1, C2, C3), and Steps 1 to 6 contain concrete numeric figures and committed channel assignments.
- **Inputs belong to this task:** PASS. All 14 shipped files match Savo-Karjala Osuusluotto, cutoff `2026-10-31`, 7 active regional pools (`JOEN-KARJ`, `JYVA-KESK`, `KOUV-KYMI`, `KUOP-SAVO`, `PORI-SATA`, `TAMP-PIRK`, `VAAS-POHJ`), 4 superseded `DRAFT_2026` register rows, 7 district courts (`CAR-JOE` through `CAR-VAA`), legacy crosswalks (`SK-P1` to `SK-P7`, `KO-01` to `KO-07`), and 3 clearly segregated corporate-operations distractor files (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`).

## Part A: Solution Correctness (Independent Derivation vs Author)

Every deciding figure was independently derived from `inputs/` via Python scripts in `work/` before comparison. All 7 pool schedules, portfolio aggregates, critical components, conformance counts, parameters, indirect falsification metrics (F1, F2, F3), and claimed shortcut ranges match to `0.00 pp` at reported precision:

| Pool Code | Gross Coll (%) | Judicial PV 24m (%) | Disc. Coll (%) | Garn PV 24m (%) | Net Recovery (%) | Stated Band (%) | Shortfall <52% (pp) | Channel | Match |
|---|---:|---:|---:|---:|---:|---|---:|---|---|
| KOUV-KYMI | 83.39 (83.3864) | 67.00 (66.9951) | 55.86 (55.8647) | 9.22 (9.2214) | 65.09 (65.0861) | 64.74 to 65.20 | 0.00 | Internal Legal | EXACT |
| VAAS-POHJ | 76.29 (76.2851) | 63.71 (63.7087) | 48.60 (48.6003) | 8.42 (8.4213) | 57.02 (57.0216) | 55.62 to 58.29 | 0.00 | Internal Legal | EXACT |
| PORI-SATA | 62.16 (62.1553) | 57.77 (57.7699) | 35.91 (35.9070) | 6.50 (6.4975) | 42.40 (42.4045) | 41.63 to 42.97 | 9.60 (9.5955) | Hybrid Agency | EXACT |
| JYVA-KESK | 54.45 (54.4520) | 54.80 (54.8019) | 29.84 (29.8408) | 9.14 (9.1389) | 38.98 (38.9797) | 38.56 to 39.41 | 13.02 (13.0203) | Hybrid Agency | EXACT |
| TAMP-PIRK | 77.48 (77.4783) | 25.28 (25.2751) | 19.58 (19.5827) | 5.78 (5.7758) | 25.36 (25.3585) | 24.46 to 25.39 | 26.64 (26.6415) | External Sale | EXACT |
| JOEN-KARJ | 35.18 (35.1750) | 58.35 (58.3494) | 20.52 (20.5244) | 3.63 (3.6258) | 24.15 (24.1503) | 23.62 to 24.38 | 27.85 (27.8497) | External Sale | EXACT |
| KUOP-SAVO | 15.79 (15.7914) | 59.15 (59.1472) | 9.34 (9.3402) | 12.52 (12.5237) | 21.86 (21.8639) | 21.52 to 22.05 | 30.14 (30.1361) | External Sale | EXACT |

- **Portfolio Aggregates:** Unweighted mean = `39.2664%` -> **39.27%** (band `38.89% to 39.35%`); Total shortfall = `107.2432 pp` -> **107.24 pp** (band `107.09 to 108.67 pp`). Exact match.
- **Critical Components:** `C1 (KUOP-SAVO Gross Coll) = 15.79%` (band `15.61% to 15.81%`), `C2 (JOEN-KARJ Garn PV 24m) = 3.63%` (band `3.61% to 3.64%`), `C3 (TAMP-PIRK Judicial PV 24m) = 25.28%` (band `24.15% to 25.28%`). Exact match.
- **Model Parameters & Conservation:**
  - S1: `RESIDENTIAL_APT = 0.7390`, `COMMERCIAL_RETAIL = 0.5782`, `LIGHT_INDUSTRIAL = 0.4826`, `TIMBERLAND = 0.6594`, `u = 0.0604`. `KUOP-SAVO` active EAD encumbered = `93.93%`, total prior deeds / appraised value = `54.81%`.
  - S2: `MANUFACTURING = 0.2401`, `TIMBER_FORESTRY = 0.1896`, `RETAIL_HOSPITALITY = 0.1598`, `PUBLIC_SERVICES = 0.3010`. `JOEN-KARJ` active accounts with super-priority orders = `94.59%`.
  - S3: Zero conservation error (`Q_A + Q_B == month_end_total_pending_dockets`) across all 406 court-months; `WRIT_INTAKE == new_writs_filed` with zero error. `CAR-TMP` Stage A `420 -> 3169`, Stage B `4800 -> 1103`, 2026 mean `AUCTION_ORDER = 81.0/mo`, mean `final_auctions_settled = 76.6/mo`, 6m-HL EWMA `mu_A = 0.0278/mo`, `mu_B = 0.0701/mo`.
- **Internal Consistency & Claimed Rivals (Part A step 5):**
  - F1 (787 bundles with `prior/appraised >= 35%`): golden abs bias `0.11 pp` (RMSE `4.31 pp`) vs linear net-equity OLS with EAD intercept `0.65 pp`, no-prior deconvolution `36.67 pp`, pool bundle average `36.84 pp`. Exact match.
  - F2 (employers with `>= 60%` super-priority share): golden `0.20%` vs omit-SP OLS `67.76%`, pro-rata 24m `61.27%`, pooled rate `64.45%`. Exact match.
  - F3 (2026 `CAR-TMP` Stage A->B throughput vs `Q_end`): golden `2.30%` vs 1-stage EWMA `3.18%`, 12m 1-stage `4.43%`, 5y pooled 1-stage `75.75%`. Totals `2.61`, `71.59`, `102.37`, `177.04` match exactly.
  - Claimed shortcuts: S1 linear net-equity OLS `40.62%`, pooled bundle avg `59.40%`, no-prior deconv `72.46%`; S2 omit-SP `30.98%`, pro-rata 24m `22.53%`, pooled bank garnishment `11.58%`; S3 1-stage EWMA `36.83%`, 12m 1-stage `34.68%`, 5y pooled `53.95%`; pooled reflex route `42.00% to 52.35%` (0 External Sale); strongest linear route `36.94% to 66.21%` (0 External Sale). All match to `0.00 pp`.

## Part B: Determinism, Forks, Anomalies, and Giveaway Check

### Pins Settling the Decision
- **Policy & Definitions (`SKO_Recovery_Valuation_Standard_2027.pdf`):** Reporting date `2026-10-31`, exclusion of `DRAFT_2026` and historical snapshots (Sec 1.1); additive pool formula, discount rate `r = 0.005/mo`, horizon `H = 24` months, Finnish bearer-deed priority waterfall with unsecured deficiency participation (Sec 1.2a), continuous-time `E[exp(-r*T)*1{T <= 24}]` with zero credit past month 24 (Sec 1.2b), continuous annuity factor `22.615913` and super-priority first-cut statutory garnishment waterfall (Sec 1.2c); workout hurdles `>= 52.0%`, `32.0% to < 52.0%`, `< 32.0%` (Sec 1.3); unweighted 7-pool mean and total shortfall definition (Sec 2.1).
- **Identifiers & Baseline (`Core_Banking_Migration_Note_2024.pdf`, `regional_credit_pool_master.xlsx`):** 1-to-1 legacy-to-canonical pool and court crosswalks, date cutover `2024-01-01`, 2021-12-31 baseline court census `(Q_A_init, Q_B_init)` and statutory fee tariffs (`270 EUR`, `540 EUR`).
- **Data-Forced Statistical Pins (refuting rivals):**
  - Unsecured deficiency rate `u > 0`: `H0: u = 0` rejected at `F = 520.81, p < 1e-100`.
  - Common S1 parameters across pools/classes: `H0: common u vs class u_c` not rejected (`F = 0.939, p = 0.421`); `H0: common params vs pool-specific` not rejected (`F = 1.162, p = 0.249`).
  - Common S2 sector gammas across pools/years: employer-clustered ANOVA across pools `F = 1.087, p = 0.369`; year-specific `F = 1.168, p = 0.314`.
  - S3 proportional-hazard structure & 2023/2024 regime break: on `CAR-TMP`, `AUCTION_ORDER` scales linearly with `Q_A` (`45.5 -> 67.0 -> 81.0` as `Q_A` grows `2197 -> 2802 -> 3169`) and `final_auctions_settled` scales linearly with `Q_B` (`225.7 -> 76.6` as `Q_B` drains `3132 -> 1103`), refuting fixed-capacity FIFO queues. All 7 courts exhibit a massive pre- vs post-2024 structural break in `mu_A` (`p = 3.3e-5` to `2.1e-8`) with zero post-break trend (`2024-2026` slope `p = 0.11` to `0.93`), refuting 58-month pooled and long-memory (`EWMA_9m/12m`) estimators (`+11.1%` to `+47.4%` F3 throughput overprediction).
  - Open-queue hazard math: `-ln(1 - A/Q_prev)` is the closed-cohort survival formula (`W = 0`) and biases `mu` upward by `+5%` in an open queue with continuous monthly arrivals (`W ~ A`).

### Evidence: Full Fork Table Run in Code (28 Forks Across All Axes)

| # | Axis | Fork Specification | C1 (%) | C2 (%) | C3 (%) | Mean (%) | Shortfall (pp) | Tier Flips | Rank Swap | Band Check | Verdict / Status |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| 0 | Baseline | Golden (Rate NLS, EQ NLS, 2-Stage EWMA 6m) | 15.79 | 3.63 | 25.28 | 39.27 | 107.24 | 0 | No | ALL_IN_BAND | Golden |
| 1 | Weights (S1) | Cash-residual NLS (`pred_cash - obs_cash`) | 15.81 | 3.63 | 25.28 | 39.29 | 107.14 | 0 | No | ALL_IN_BAND | In band |
| 2 | Weights (S1) | Sqrt-EAD weighted NLS | 15.80 | 3.63 | 25.28 | 39.28 | 107.19 | 0 | No | ALL_IN_BAND | In band |
| 3 | Estimator (S1) | `soft_l1` (`f_scale = 0.002`) | 15.61 | 3.63 | 25.28 | 39.27 | 107.35 | 0 | No | ALL_IN_BAND | In band |
| 4 | Estimator (S1) | Exact unsmoothed L1/LAD (rate residual) | 15.53 | 3.63 | 25.28 | 39.27 | 107.33 | 0 | No | C1 -0.08 pp | Note 1 (0 flips) |
| 5 | Estimator (S1) | Exact unsmoothed L1/LAD (cash residual) | 15.76 | 3.63 | 25.28 | 39.31 | 107.07 | 0 | No | SF -0.02 pp | Note 1 (0 flips) |
| 6 | Window (S1) | Post-migration 2024-2026 bundles only | 15.74 | 3.63 | 25.28 | 39.24 | 107.39 | 0 | No | ALL_IN_BAND | In band |
| 7 | Boundary (S1) | Cap 4 bundles with `obs_cash > obs_ead` | 15.79 | 3.63 | 25.28 | 39.27 | 107.24 | 0 | No | ALL_IN_BAND | In band |
| 8 | Curve form (S1) | Asset-class-specific `u_c` (8 params) | 15.59 | 3.63 | 25.28 | 39.25 | 107.33 | 0 | No | C1 -0.02 pp | Refuted (`p=0.42`) |
| 9 | Curve form (S1) | Pool-specific S1 models (35 params) | 16.37 | 3.63 | 25.28 | 39.30 | 107.13 | 0 | No | C1/KUOP OOB | Refuted (`p=0.25`) |
| 10 | Curve form (S1) | Zero unsecured recovery (`u = 0`) | 12.13 | 3.63 | 25.28 | 38.96 | 110.61 | 0 | No | 6 metrics OOB | Refuted (`F=520.8`) |
| 11 | Grain (S2) | All 19,040 monthly batch rows directly | 15.79 | 3.63 | 25.28 | 39.27 | 107.21 | 0 | No | ALL_IN_BAND | In band |
| 12 | Grain (S2) | Employer-quarter total cash (`sum_remit`) | 15.79 | 3.64 | 25.28 | 39.27 | 107.20 | 0 | No | ALL_IN_BAND | In band |
| 13 | Weights (S2) | Rate residual per EUR EAD | 15.79 | 3.62 | 25.28 | 39.26 | 107.27 | 0 | No | ALL_IN_BAND | In band |
| 14 | Estimator (S2) | Exact unsmoothed L1/LAD (EQ mean) | 15.79 | 3.61 | 25.28 | 39.26 | 107.29 | 0 | No | ALL_IN_BAND | In band |
| 15 | Missing/Part (S2) | Full quarters only (excl. partial 2026-Q4) | 15.79 | 3.64 | 25.28 | 39.27 | 107.20 | 0 | No | ALL_IN_BAND | In band |
| 16 | Unit/Ann (S2) | Step 3 4-dp `22.6159` or Discrete `22.5629` | 15.79 | 3.62-3.63 | 25.28 | 39.25-39.27 | 107.24-107.33 | 0 | No | ALL_IN_BAND | Pinned by Sec 1.2c |
| 17 | Exposure (S3) | Mid-month stock `Q_mid` (EWMA 6m) | 15.79 | 3.63 | 25.13 | 39.25 | 107.34 | 0 | No | ALL_IN_BAND | In band |
| 18 | Exposure (S3) | End-of-month stock `Q_end` (EWMA 6m) | 15.79 | 3.63 | 24.99 | 39.24 | 107.43 | 0 | No | ALL_IN_BAND | In band |
| 19 | Window (S3) | Post-break `2024-2026` pooled ratio (`Q_prev`) | 15.79 | 3.63 | 24.53 | 38.93 | 107.93 | 0 | No | ALL_IN_BAND | In band |
| 20 | Window (S3) | Post-break `2025-2026` pooled ratio (`Q_prev`) | 15.79 | 3.63 | 24.81 | 38.99 | 107.91 | 0 | No | ALL_IN_BAND | In band |
| 21 | Window (S3) | Trailing 24m / Post-break EWMA 9m & 12m | 15.79 | 3.63 | 24.64-24.89 | 39.00-39.07 | 108.00-108.06 | 0 | No | ALL_IN_BAND | In band |
| 22 | Window (S3) | Post-break `2024-2026` (`Q_mid`) / `2026 YTD` | 15.79 | 3.63 | 24.44-25.20 | 38.88-39.24 | 107.74-108.14 | 0 | No | 0.01-0.03 pp edge | Note 2 (0 flips) |
| 23 | Estimator (S3) | Full-history EWMA 9m / 12m / All 58m | 15.79 | 3.63 | 27.12-31.41 | 39.54-40.87 | 98.44-105.31 | 0 | No | Multi OOB | Refuted by break/F3 |
| 24 | Curve form (S3) | Exact CTMC monthly discretized (mid-mo) | 15.79 | 3.63 | 25.28 | 39.27 | 107.24 | 0 | No | ALL_IN_BAND | Exact match |
| 25 | Curve form (S3) | Closed-cohort `-ln(1 - flow/Q_prev)` | 15.79 | 3.63 | 26.11 | 40.52 | 102.71 | 0 | No | Multi OOB | Invalid (open queue) |
| 26 | Rounding/Order | Register 4-dp `active_ead_eur_m` denom | 15.79 | 3.63 | 25.28 | 39.27 | 107.24 | 0 | No | ALL_IN_BAND | Exact match |
| 27 | Ceiling/Cap | Loan-level 100% combined PV cap (11 loans) | 15.79 | 3.63 | 25.28 | 39.25 | 107.30 | 0 | No | ALL_IN_BAND | Sec 1.2 additive |
| 28 | Strongest Rival | Linear net-equity + Omit-SP + 1-stage EWMA | 40.62 | 30.98 | 36.83 | 50.21 | 37.34 | 3 | Yes | Refuted | Refuted (`F1+F2+F3=71.59`) |

### Data Anomalies Checked
- 4 closed bundles (`BND-00001`..`BND-04200`) have `bundle_net_cash_eur_k` slightly above `bundle_gross_ead_eur_k` (measurement noise near 100% recovery); capping them changes no reported figure (`0.00 pp`).
- `2026-Q4` in `employer_garnishment_batches_2024_2026.csv` contains 1 month (`2026-10`) vs 3 months in earlier quarters; modeling by employer-quarter mean, all 19,040 monthly batches, quarterly total cash, or excluding `2026-Q4` all stay inside every stated band (`0` flips).
- Zero missing values, zero duplicate primary keys, zero broken foreign keys across all 11 operational/governance tables, zero junior external deeds, zero mismatch between `delinquent_account_ledger_2022_2026.csv` and `ulosotto_creditor_docket_2024_2026.csv` (`ACTIVE_BOOK`).

## Remaining FIX_NOW and NOTE Items

- **FIX_NOW:** None (0).
- **NOTE 1 (Band edge on exact unsmoothed L1/LAD S1):** Step 2 lists `L1/LAD` among the 6 confirming S1 specifications (`15.61% to 15.81%`). Smoothed `soft_l1` (`f_scale = 0.002`) hits `15.61%`, whereas exact unsmoothed L1/LAD (`min sum |pred_rate - obs_rate|`) converges to `C1 = 15.53%` (`0.08 pp` below `15.61%`), and exact unsmoothed L1/LAD on cash gives `Total Shortfall = 107.07 pp` (`0.02 pp` below `107.09 pp`). Zero tier flips, zero rank swaps, non-blocking.
- **NOTE 2 (Minor sub-0.05 pp edge touches on secondary S3 combinations):** `2024-2026` with mid-month stock grazes `KOUV-KYMI` (`64.71%` vs `64.74%`), `VAAS-POHJ` (`55.60%` vs `55.62%`), and `Mean` (`38.88%` vs `38.89%`); `2026 YTD` grazes `JOEN-KARJ` (`24.40%` vs `24.38%`). Zero tier flips, zero rank swaps, non-blocking.
- **NOTE 3 (Cosmetic prose wording in Steps 2 and 3):** Step 3 prose cites `22.6159 months` (4 dp) while `SKO_Recovery_Valuation_Standard_2027.pdf` states `22.615913 months` (6 dp; zero numerical difference at 2 dp). Step 2 describes the rejected linear net-equity rival shorthand as `alpha * max(0, V - P_prior)`, whereas the exact regression reproducing `40.62%` / `F1 = 0.65 pp` / `36.94% to 66.21%` caps net equity at EAD and includes an EAD/intercept term. Both are purely cosmetic and do not affect any golden figure or decision.

## Fix

No blocking fixes required. Task is **DETERMINISTIC** and ready to **APPROVE** for platform runs.
