# Determinism Check Report (Pass 2) - ag_task12

Scope: Holistic Audit v6 in pre-platform `determinism` mode (Step 0, Part A, Part B only; no difficulty pricing, no Part C/D).
Audit date: 2026-12-08
Manifest MD5s:
- `prompt.txt`: `97b2865740c965068c39b0aabdd73490`
- `target.zip`: `7afaa08d8ae657def9d2c63c5b80cd72`
- `submission.md`: `6fd10867c50a4769fbea64bf218369c2`
- Input files audited: `16` (freshly staged in `/tmp/holistic-ag_task12_p2/inputs/`)

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW`

The 7-portfolio Retain/Sell recommendation and every step-level answer are uniquely forced by `prompt.txt` and the 16 shipped input files, with zero Retain/Sell flips across all 448 defensible Cartesian combinations of Step 1, Step 2, and Step 3 rivals. No edit to `prompt.txt` or `target.zip` is needed. Disposition is `FIX_NOW` (answer-block edit only) because two textbook Step 2 robust regressions (exact LP L1/LAD minimizing MAPE and MAE, with min-MAPE achieving 5.89% 2026 holdout MAPE vs the author's 6.27%) land at `1.63%` and `1.67%` on `GENT-LEIE`, just above the currently written upper band of `1.58%` (`band 1.31% to 1.58%`) without flipping any disposition. Widening the `GENT-LEIE` Step 2 band in `submission.md` to `1.31% to 1.70%` closes this cleanly while keeping a 3.21 pp gap below the nearest wrong approach (`4.91%`).

## Holistic Audit v6 Output Lines (Part A and Part B)

- `correctness`: `correct`
- `mismatches`: `none` (all 7 Retain/Sell calls, all 21 step rates, and all 7 net economic recovery figures reproduce within 0.00 to 0.01 pp rounding; every auxiliary claim, 2026 validation metric, independence-lattice flip, valid route, and tempting wrong approach in the answer blocks reproduces from the shipped inputs)
- `decision_reproduces`: `yes`
- `determinism`: `pinned` (zero call-changing unpinned forks; zero defensible rivals move a figure outside a fair rubric band; one answer-block band edge on Step 2 `GENT-LEIE` flagged for `FIX_NOW`)
- `unpinned_forks`: `none` (call-changing); 1 answer-block band-edge gap (non-call-changing):
  - **Step 2 exact L1/LAD (min-MAPE and min-MAE LP):** Rival reading fits 4-driver non-negative linear cost rates via L1 relative error (minimizing MAPE directly; `beta = [3.44, 204.71, 120.69, 176.63]`, 2026 holdout MAPE `5.89%`) or L1 absolute error (`beta = [3.66, 203.45, 122.73, 173.32]`, holdout MAPE `6.31%`). Computed `GENT-LEIE` servicing cost is `1.63%` (min-MAPE) and `1.67%` (min-MAE) vs author's stated band `1.31% to 1.58%` (other 6 portfolios stay inside band). Call remains `Retain GENT-LEIE` (`12.23%` to `12.27%` net vs `10.60%` hurdle, `+1.63` to `+1.67 pp` clearance); 0 of 7 calls flip. Closed in answer blocks via `FIX_NOW` band widening to `1.31% to 1.70%`.
- `giveaway_check`: `pass` (zero giveaways across all 16 PDF, XLSX, and CSV files; zero scripts, zero hidden sheets or cell comments, zero recommendation or golden-figure leaks; every distinctive term in Final Recommendation is grounded in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf`, `BSK_Collections_Operations_Charter_2026.pdf`, and `portfolio_bids_and_schedules_2027.xlsx`)

### `figures_checked` (Derive-then-Compare)

Independent derivations were computed first in `/tmp/holistic-ag_task12_p2/work/` using `python3 -I` before matching the author's exact specifications:
- Step 1 independent derivation: fine non-parametric silence-duration hazard (`d = 0..24` exact, `25-29`, `30-39`, `40+`, by `employment_segment`) + controlled empirical calendar-month seasonality + exact Markov rollout.
- Step 2 independent derivation: standard 4-driver unweighted OLS (no intercept) on deduplicated workflow events including `RUNOFF-KEM` in `CC-ANTWERP` (`beta = [2.31, 194.08, 141.17, 187.17]`).
- Step 3 independent derivation: joint periodic-review + settled-claims interval-censored piecewise MLE (per-scheme profile break `tau`, `9,200` intervals) integrated to `scheduled_claim_filing_date_2027`.

| Figure / Portfolio | Independent Derivation | Author Method Repro | Author Written Value (Band) | Status |
|---|---|---|---|---|
| Call: `LUIK-MAAS` | Retain (14.00% vs 11.30%) | Retain (13.78% vs 11.30%) | Retain (13.78% vs 11.30%) | agree |
| Call: `CHAR-SAMB` | Retain (13.51% vs 10.90%) | Retain (13.31% vs 10.90%) | Retain (13.31% vs 10.90%) | agree |
| Call: `GENT-LEIE` | Retain (12.57% vs 10.60%) | Retain (12.50% vs 10.60%) | Retain (12.50% vs 10.60%) | agree |
| Call: `BRUG-KUST` | Sell (10.33% vs 11.30%) | Sell (10.22% vs 11.30%) | Sell (10.22% vs 11.30%) | agree |
| Call: `NAMU-ARDE` | Sell (9.29% vs 10.40%) | Sell (9.17% vs 10.40%) | Sell (9.17% vs 10.40%) | agree |
| Call: `ANTW-NOORD` | Sell (8.79% vs 12.30%) | Sell (8.64% vs 12.30%) | Sell (8.64% vs 12.30%) | agree |
| Call: `LEUV-BRAB` | Sell (6.53% vs 8.60%) | Sell (6.43% vs 8.60%) | Sell (6.43% vs 8.60%) | agree |
| S1 Cash: `LUIK-MAAS` | 14.57% | 14.39% | 14.40% (13.96% to 14.83%) | agree |
| S1 Cash: `CHAR-SAMB` | 14.61% | 14.46% | 14.46% (14.02% to 14.90%) | agree |
| S1 Cash: `GENT-LEIE` | 9.03% | 9.03% | 9.03% (8.76% to 9.31%) | agree |
| S1 Cash: `BRUG-KUST` | 10.18% | 10.21% | 10.20% (9.89% to 10.51%) | agree |
| S1 Cash: `NAMU-ARDE` | 9.68% | 9.67% | 9.67% (9.37% to 9.96%) | agree |
| S1 Cash: `ANTW-NOORD` | 5.99% | 5.96% | 5.96% (5.71% to 6.15%) | agree |
| S1 Cash: `LEUV-BRAB` | 9.59% | 9.63% | 9.62% (9.32% to 9.91%) | agree |
| S2 Cost: `LUIK-MAAS` | 3.75% (OLS) | 3.70% (Rel-NNLS) | 3.70% (3.59% to 3.82%) | agree |
| S2 Cost: `CHAR-SAMB` | 4.12% (OLS) | 4.06% (Rel-NNLS) | 4.06% (3.93% to 4.19%) | agree |
| S2 Cost: `GENT-LEIE` | 1.45% (OLS) | 1.40% (Rel-NNLS) | 1.40% (1.31% to 1.58%) | agree |
| S2 Cost: `BRUG-KUST` | 3.81% (OLS) | 3.75% (Rel-NNLS) | 3.75% (3.64% to 3.87%) | agree |
| S2 Cost: `NAMU-ARDE` | 3.75% (OLS) | 3.70% (Rel-NNLS) | 3.70% (3.58% to 3.82%) | agree |
| S2 Cost: `ANTW-NOORD` | 3.39% (OLS) | 3.34% (Rel-NNLS) | 3.34% (3.24% to 3.45%) | agree |
| S2 Cost: `LEUV-BRAB` | 10.66% (OLS) | 10.54% (Rel-NNLS) | 10.54% (10.22% to 10.87%) | agree |
| S3 Guar: `LUIK-MAAS` | 3.13% (Joint) | 3.08% (Rev t=19) | 3.08% (2.99% to 3.23%) | agree |
| S3 Guar: `CHAR-SAMB` | 2.96% (Joint) | 2.92% (Rev t=19) | 2.92% (2.82% to 3.03%) | agree |
| S3 Guar: `GENT-LEIE` | 4.94% (Joint) | 4.87% (Rev t=19) | 4.87% (4.72% to 5.04%) | agree |
| S3 Guar: `BRUG-KUST` | 3.90% (Joint) | 3.77% (Rev t=19) | 3.77% (3.48% to 4.40%) | agree |
| S3 Guar: `NAMU-ARDE` | 3.31% (Joint) | 3.20% (Rev t=19) | 3.20% (2.86% to 3.99%) | agree |
| S3 Guar: `ANTW-NOORD` | 6.14% (Joint) | 6.02% (Rev t=19) | 6.02% (5.83% to 6.44%) | agree |
| S3 Guar: `LEUV-BRAB` | 7.48% (Joint) | 7.36% (Rev t=19) | 7.36% (7.13% to 7.80%) | agree |

## Pre-Flight, Relational/Date Integrity, Replay, Reproducibility, and Margin

- **Step 0 Pre-flight:** Pass. All 4 answer fields are populated with computed figures, and all 16 files belong to Brabant-Schelde Kredietbank NV's 2027 portfolio valuation. Three distractor files (`BSK_Branch_Cash_Vault_Audit_2026.pdf`, `retail_branch_atm_uptime_2026.csv`, `mortgage_escrow_tax_disbursements_2026.xlsx`) are cleanly out of scope under `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Section 1.1.
- **Relational and Date Consistency (all 16 files):** Pass.
  - `borrower_credit_master_2026.csv` (4,270 accounts, EUR 32,152,275.22 face) joins 1:1 with `loan_guarantee_register_2026.csv` (0 face or book mismatches) and Dec-2026 `account_monthly_payment_tape_2024_2026.csv` (0 mismatches).
  - Deduplicating 180 exact replay rows in `account_monthly_payment_tape_2024_2026.csv` (111,723 -> 111,543 clean rows; 0 non-exact key duplicates) and mapping Q1-2024 legacy codes via `book_code_crosswalk.csv` reconciles to `monthly_book_cash_collections_2023_2026.csv` to EUR 0.00 (raw duplicates create a EUR 1,071.01 mismatch). Reconstructed 0-indexed `d_enter` matches `ledger_status` (`ACTIVE_PAY` for `d=0`, `ARREARS` for `1..5`, `WRITTEN_OFF_INACTIVE` for `>=6`) on 111,543 of 111,543 rows (0 mismatches).
  - Deduplicating 140 exact rows in `workflow_event_log_2024_2026.csv` (226,773 -> 226,633 rows; 0 non-exact `event_id` duplicates) yields exact 0-discrepancy reconciliation to `Monthly_Open_Stock_2024_2026`, `Finance_Budget_Allocation_2026` (EUR 0.00 vs 2026 GL), and `Center_Book_Mapping`. All 226,633 `handler_id` region prefixes match their assigned cost center with 0 cross-center leakage.
  - All historical dates are on or before `2026-12-31`; the only post-2026 dates are `bid_expiry_date = 2027-01-31` and `scheduled_claim_filing_date_2027` (`2027-03-20` to `2027-09-19`, mean `5.60` months after `36.0` months from `2023-12-31`). Zero accounts have `review_date < prev_refresh_date`, `claim_filing_date < cert_refresh_date_at_filing`, or `guaranteed_cover_cap_eur > face_balance_eur`.
- **Prompt-Instruction Replay (Part B step 6):** Pass. Both prompt sentences ("retain each regional distressed installment-credit portfolio for 2027 in-house collections or accept the external debt buyer's binding bid" and "linked Excel workbook for credit operations that lays out every book's projected 2027 unsecured cash collections, direct servicing costs, and credit-guarantee recoveries alongside net recovery against the buyer's offer") map literally to `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sections 1.1 to 2.1 and are followed literally by the author's answer.
- **Reproducibility (Part B step 9):** Pass. All three steps use deterministic exact expectations or deterministic convex/profile MLE optimization (zero Monte Carlo or bootstrap seed variance).
- **Margin (Part B step 7):** Pass (with thin-margin notes on `BRUG-KUST` and `NAMU-ARDE`). Across all 448 defensible Cartesian combinations (`8 Step 1 x 7 Step 2 x 8 Step 3`, including L1/LAD):
  - `LUIK-MAAS` (Retain vs `11.30%`): `[13.68%, 14.14%]`, spread `0.45 pp`, min clearance `+2.38 pp`, gap/spread `5.46x`, 0 flips.
  - `CHAR-SAMB` (Retain vs `10.90%`): `[13.22%, 13.63%]`, spread `0.41 pp`, min clearance `+2.32 pp`, gap/spread `5.93x`, 0 flips.
  - `GENT-LEIE` (Retain vs `10.60%`): `[12.13%, 12.78%]`, spread `0.64 pp`, min clearance `+1.53 pp`, gap/spread `2.95x`, 0 flips.
  - `BRUG-KUST` (Sell vs `11.30%`): `[10.00%, 10.74%]`, spread `0.74 pp`, min clearance `+0.56 pp`, gap/spread `1.46x` (thin note: `< 2x`, stays strictly below hurdle even at extreme 3-band corner `11.27% < 11.30%`), 0 flips.
  - `NAMU-ARDE` (Sell vs `10.40%`): `[8.86%, 9.95%]`, spread `1.09 pp`, min clearance `+0.45 pp`, gap/spread `1.13x` (thin note: `< 2x`, stays strictly below hurdle even at extreme 3-band corner `10.37% < 10.40%`), 0 flips.
  - `ANTW-NOORD` (Sell vs `12.30%`): `[8.35%, 8.98%]`, spread `0.64 pp`, min clearance `+3.32 pp`, gap/spread `5.75x`, 0 flips.
  - `LEUV-BRAB` (Sell vs `8.60%`): `[6.23%, 7.11%]`, spread `0.88 pp`, min clearance `+1.49 pp`, gap/spread `2.44x`, 0 flips.

## Evidence: Coded Fork Battery (38 Forks Across All Classes)

| # | Step / Class | Alternative / Rival Specification | Source | Key Computed Figures | Band Check | Call Flips | Pin / Refutation |
|---|---|---|---|---|---|---|---|
| 1 | S1 / Estimator (strongest rival) | Fine non-parametric empirical hazard (`d=0..24`, binned `25+`) + sep seasonality | You | LUIK 14.57%, CHAR 14.61%, ANTW 5.99% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 2 | S1 / Estimator | Author Valid Route 1: 8-bin non-parametric silence hazard (`V_S1_empirical_bins`) | Box valid | LUIK 14.40% (repro 14.31%), CHAR 14.43% (14.37%) | 7/7 in band (author bins) | 0 | Defensible valid route; same call. |
| 3 | S1 / Estimator | Author Valid Route 2: Gamma-kernel hazard + tail floor (`V_S1_gamma_kernel`) | Box valid | LUIK 14.50%, CHAR 14.56%, ANTW 6.05% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 4 | S1 / Estimator | Piecewise-linear log(d) spline Logistic GLM + month dummies (`d_max=120`) | Choice pt | LUIK 14.37%, CHAR 14.43%, ANTW 5.75% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 5 | S1 / Seasonality | Log-normal hump + floor, NO calendar seasonality (stationary Markov) | Choice pt | LUIK 14.63%, CHAR 14.67%, ANTW 5.95% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 6 | S1 / Seasonality | Fine non-parametric empirical hazard, NO calendar seasonality | Choice pt | LUIK 14.66%, CHAR 14.68%, ANTW 6.01% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 7 | S1 / Weights | Segment-specific reactivation severity + segment-specific active `p(d<=5)` | Choice pt | LUIK 14.44%, CHAR 14.50%, ANTW 5.91% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 8 | S1 / Weights | Face-weighted severity (`sum cash / sum face` given paid) | Choice pt | LUIK 14.45%, CHAR 14.51%, ANTW 5.98% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 9 | S1 / Window | Train Step 1 on 2025-2026 only (drop 2024) | Choice pt | LUIK 14.53%, CHAR 14.60%, ANTW 5.96% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 10 | S1 / Window | Train Step 1 on 2024-2025 only (no 2026 refit) | Choice pt | LUIK 14.33%, CHAR 14.39%, ANTW 5.99% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 11 | S1 / Cohort | Fit active `p(d=0..5)` on pre-2026 accounts only (exclude 2026 entrants) | Choice pt | LUIK 14.55%, CHAR 14.62%, ANTW 6.04% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 12 | S1 / Ceiling | Uncapped Markov state space `d_max = 120` vs `d_max = 60` | Constant | LUIK 14.39%, CHAR 14.46%, ANTW 5.95% | 7/7 in band | 0 | Constant `d_max=60` harmless (0.01 pp diff). |
| 13 | S1 / Curve form | Pure log-normal hump WITHOUT additive tail floor (`floor = 0`) | Choice pt | ANTW 5.61% (band 5.71-6.15%) | 1 OOB (ANTW) | 0 | Refuted by data: LRT `2*dLL = 66.79` (`p = 3.3e-16`); underpredicts `d>=35` payments (`40.4` vs `61` actual). |
| 14 | S1 / Curve form | Cubic-log(d) polynomial Logistic GLM (unbounded tail decay) | Choice pt | ANTW 5.69% (band 5.71-6.15%) | 1 OOB (ANTW) | 0 | Refuted vs spline GLM (`2*dLL = 23.81`); polynomial tail decays too steeply at `d>=35` (`56.8` vs `61` actual; spline gives `62.2` and ANTW `5.75%`). |
| 15 | S1 / Ceiling | Truncate Markov state space at `d_max = 36` | Boundary | ANTW 6.43% (band 5.71-6.15%) | 1 OOB (ANTW) | 0 | Refuted by data: ANTW Dec-2026 median `d=51`, max `d=67`; truncating at 36 misplaces deep-silence accounts onto decaying hump. |
| 16 | S1 / Basis | Amortize `face_balance_eur` down on payment in 2027 | Choice pt | LUIK 13.40%, CHAR 13.47%, GENT 8.44% | 7 OOB | 0 | Contradicted by shipped data: `face_balance_eur` changes on 0 of 4,270 accounts across 36 months and 23,041 payments in payment tape. |
| 17 | S1 / Wrong | Active-only absorbing Markov (`WRITTEN_OFF_INACTIVE` absorbing) | Box wrong | LUIK 4.63% (auth 4.70%), CHAR 4.47% (4.54%) | 7 OOB | 2 (LUIK, CHAR) | Refuted by 2,308 observed inactive reactivations (20.60% lump sum) and 2026 OOT MAE `4.62-5.02 pp` vs `0.39-0.44 pp`. |
| 18 | S1 / Wrong | Trailing-12m 2026 book cash / Dec-2026 face | Box wrong | LUIK 8.43%, CHAR 8.30%, ANTW 6.66% | 7 OOB | 2 (LUIK, CHAR) | Refuted by cohort silence-age wave (`50%` of LUIK/CHAR in `d=6..15`) and 2026 OOT MAE `0.93 pp` vs `0.39 pp`. |
| 19 | S2 / Estimator (strongest rival) | Standard unweighted 4-driver OLS (no intercept) | You | LEUV 10.66%, GENT 1.45%, LUIK 3.75% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 20 | S2 / Estimator | WLS weighted by `1/y` (Poisson/Gamma identity-link GLM) | Choice pt | LEUV 10.61% (10.60-10.63%), GENT 1.42% (1.47-1.50%) | 7/7 in band | 0 | Defensible valid route; inside band. |
| 21 | S2 / Estimator | Author Valid Routes 3 & 4: Huber loss (`f_scale=0.08` & IRLS `eps=1.35`) & Log-NLS | Box valid | Huber: LEUV 10.41-10.58%, GENT 1.46-1.51%; Log-NLS: 10.58%, 1.46% | 7/7 in band | 0 | Defensible valid routes; inside band. |
| 22 | S2 / Estimator | Exact LP L1 / LAD regression (min-MAPE `1/y` and min-MAE `1`) | Choice pt | Min-MAPE: GENT 1.63%, LEUV 10.29% (26 MAPE 5.89%); Min-MAE: GENT 1.67%, LEUV 10.30% | **1 OOB (GENT vs 1.31-1.58%)** | 0 | **Defensible rival (min-MAPE beats author holdout 5.89% vs 6.27%). Zero call flips. Close via FIX_NOW widening GENT band to 1.31-1.70%.** |
| 23 | S2 / Specification | 4-driver OLS WITH intercept (fixed center overhead alloc by stock share) | Choice pt | LEUV 10.63%, GENT 1.52% (intercept `-3,628 EUR/mo`, `p=0.40`) | 7/7 in band | 0 | Defensible valid route; inside band; intercept statistically zero (`F=0.71, p=0.40`). |
| 24 | S2 / Specification | 4-driver OLS with 4 center fixed effects (alloc FE by stock share) | Choice pt | LEUV 10.96% (band 10.22-10.87%) | 1 OOB (LEUV) | 0 | Refuted by F-test: all 4 center FEs jointly zero (`F=0.84, p=0.503`) and economically nonsensical (`-10k` to `-12k EUR/mo` negative fixed cost). |
| 25 | S2 / Specification | 5-driver NNLS and OLS adding `MONTHLY_STATEMENT_POST` | Choice pt | NNLS puts `0.000` on stmts (exact match); OLS 7/7 in band | 7/7 in band | 0 | Defensible valid route; inside band (`stmts/stock = 1.080` constant). |
| 26 | S2 / Window | Train Step 2 on 2025-2026 only or 2026 only | Choice pt | Both 7/7 in band | 7/7 in band | 0 | Defensible valid route; inside band. |
| 27 | S2 / Data anomaly | Reverse same-day event tie-break (`event_id DESC`) or keep 140 exact dups | Boundary | Both 7/7 in band | 7/7 in band | 0 | Insensitive to tie-break/dups; dedup forced by exact duplicate `event_id`. |
| 28 | S2 / Definition | Restrict handoffs to `->BPN` bailiff-panel transfers only (`handoff_bpn`) | Choice pt | LUIK 5.32%, CHAR 5.84%, GENT 2.17% | 7 OOB | 0 | Refuted by data: `handoff_all` beats `handoff_bpn` on `R^2` (`0.830` vs `0.764`), 2026 holdout MAPE (`6.27%` vs `7.31%`), nested OLS (`HND->HND` `t=2.97`, `BPN->HND` `t=5.63`), and 2027 schedule count scale (`232/242/58` matches `handoff_all`, 3.5x `handoff_bpn`). |
| 29 | S2 / Basis | Exclude `RUNOFF-KEM` from `CC-ANTWERP` historical shared base | Choice pt | GENT 1.08%, LEUV 11.51% | 2 OOB | 0 | Explicitly barred by Charter Section 1.2 ("remaining part of CC-ANTWERP's historical shared operating base"). |
| 30 | S2 / Wrong | Finance stock-allocated 2026 rate and stock-only OLS | Box wrong | Fin: LEUV 3.88%, GENT 4.91%; Stock-OLS: 4.48%, 6.38% | 7 OOB | 2 (LEUV, GENT) | Refuted by 2026 held-out center GL MAPE (`22.44%` / `22.63%` vs `6.27%`). |
| 31 | S3 / Estimator (strongest rival) | Author Valid Routes 5 & 6: Joint rev+clm MLE (own tau, common 2025-07-01, common 2025-08-01, continuous 0.25-mo MLE) | You / Box valid | Own: BRUG 3.90%, NAMU 3.31%; Jul-25: 4.14%, 3.83%; Cont: 3.96%, 3.43% | 7/7 in band | 0 | Defensible valid routes; all inside band. |
| 32 | S3 / Estimator | Review-only MLE using each scheme's own break `tau` (`19, 20, 17`) vs `tau=19` | Constant | BRUG 3.78%, NAMU 3.22% (vs author 3.77%, 3.20%) | 7/7 in band | 0 | Defensible valid route; 0.02 pp diff, well inside band. |
| 33 | S3 / Population | CLAIMS-ONLY piecewise MLE (2,400 formal claims, ignoring review log) | Choice pt | BRUG 4.02%, NAMU 3.63%, ANTW 6.28% | 7/7 in band | 0 | Defensible valid route; inside band. |
| 34 | S3 / Window & Family | Post-Aug-2025 const hazard, Post-Sep-2025 rev-only, 2026-only joint, Post-Aug-2025 Weibull (`k=1.03-1.09`) | Choice pt | PostAug: BRUG 4.05%, NAMU 3.49%; Weibull: 3.73%, 3.06%; 2026-jnt: 3.94%, 3.25% | 7/7 in band | 0 | Defensible valid routes; all inside band (Weibull confirms `k approx 1` constant hazard). |
| 35 | S3 / Weights & Units | Scheme-specific severity, amount-weighted severity, and month divisor `days/30.0` | Choice pt | All 3 within 0.01 to 0.05 pp of author | 7/7 in band | 0 | Defensible valid routes; all inside band. |
| 36 | S3 / Family | Logistic regression on `(e1, e2)` per scheme (linear logit extrapolation) | Choice pt | BRUG 2.21%, NAMU 1.82% (bands 3.48-4.40%, 2.86-3.99%) | 2 OOB (BRUG, NAMU) | 0 | Refuted by survival physics and data: unconstrained logit gives `P(surv|0 mo) = 0.89-0.91` (violating `P(0)=1`) and underpredicts post-break `dur>=13m` reviews (`0.185` vs `0.250` actual / `0.251` exp MLE). |
| 37 | S3 / Horizon | Truncate guarantee survival at 2026-12-31 (omit 5.60-month 2027 filing lag) | Choice pt | BRUG 5.45%, NAMU 4.86% | 7 OOB | 2 (BRUG, NAMU) | Refuted by `loan_guarantee_register_2026.csv` (`scheduled_claim_filing_date_2027`), `guarantee_claims_settled_2024_2026.csv` (lapses run to `claim_filing_date`), Policy 1.2(c), and Charter 2.1. |
| 38 | S3 / Wrong & Combine | Stationary 2024-2026 hazard, flat review-lapse, nominal ACTIVE; Round-then-sum vs sum-then-round; `DRAFT_2026` bids; discounting | Box wrong / Choice pt | Stationary: BRUG 8.26%, NAMU 8.39%; Flat: 11.91%, 11.64%; Nom: 17.19%, 16.57%; Round-then-sum max diff 0.01 pp | Wrong: 7 OOB; RTS: 7/7 OK | Wrong: 2 (BRUG, NAMU); RTS: 0 | Stationary/flat/nom refuted by break LRT (`2*dLL = 319.6` VLAIO, `358.4` SOWALFIN) and 2026 claim RMSE (`4.79` vs `20.11` / `43.68 pp`). `DRAFT_2026` barred by Policy 1.1; discounting barred by Policy 1.2. |

## Fix

- **Where:** `solution` only (`prompt`: none; `input_files`: none).
- **Exact change required (`FIX_NOW`):**
  1. In `submission.md` (Supplementary Questions item 2c and Step-by-Step Independent step 2 item 5), widen the `GENT-LEIE` projected 2027 direct servicing and legal cost band from `1.31% to 1.58%` to **`1.31% to 1.70%`** (point estimate remains `1.40%`). This admits exact LP L1/LAD estimators (min-MAPE `1.63%` with `5.89%` 2026 holdout MAPE and min-MAE `1.67%` with `6.31%` holdout MAPE) while retaining a `3.21 pp` separation below the nearest invalid shortcut (`Finance stock-allocated = 4.91%`).
  2. Optional clarity polish (non-blocking, answer blocks only): in Step 1 item 3, clarify that empirical calendar-month seasonality is estimated separately for active (`d <= 5`) and reactivation (`d >= 6`) regimes; in Step 3 item 4, note that scoring `SOWALFIN-REG` with its own month-20 break (`3.22%`) vs the common month-19 break (`3.20%`) differs by `0.02 pp` and stays well inside the `2.86% to 3.99%` band.
