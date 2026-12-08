# Determinism Audit Report (Holistic Audit v6, Pre-Platform Determinism Mode): ag_task12

Scope: Pre-platform Holistic Audit v6 (Step 0, Part A, and Part B only; no Part C rubric pricing and no Part D difficulty assessment) run on `ag_task12` on 2026-12-08 against `/tmp/holistic-ag_task12/`.
Manifest MD5s: `prompt.txt` = `97b2865740c965068c39b0aabdd73490`, `target.zip` = `20c2bbe5f38de0c6edfc07e730b8a538`, `submission.md` = `6ef3d30e4b1dd98c14f3b7c06cbf764e` (16 input files).

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK`

## Summary of Audit Output (Part A & Part B)

- `correctness`: `correct_with_minor_step_by_step_omissions` (all 7 Retain/Sell calls reproduce cleanly and all 21 component estimates reproduce once exact Step 1/Step 3 author specifications are reconstructed, but Step 3's Step-by-Step omits that separate per-scheme month-end break dates capped at 2025-12-31 were fitted -- `SOWALFIN-REG` at `2025-08-31`, not July 2025 -- and Step 1's Step-by-Step omits the `sil_0` log-normal + additive tail-floor form; also `CHAR-SAMB` 13.31% and `LEUV-BRAB` 6.43% reflect unrounded float summation vs 13.32% and 6.44% from 2-dp displayed components).
- `decision_reproduces`: `yes` (Retain `LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`; Sell `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`; 7 of 7 match, 0 call flips across 32 coded forks and simultaneous worst-case defensible stress tests).
- `determinism`: `not_pinned` (the 7-book Retain/Sell decision itself is fully forced, with zero defensible call flips; however, two issues push graded Step 3 component figures outside their stated bands: (1) an unpinned cross-file relational data anomaly in the shipped Step 3 CSVs where 188 `ACTIVE` Dec-2026 loans in `loan_guarantee_register_2026.csv` already carry exact-key `(loan_id, guarantor_scheme)` `LAPSED_ON_REVIEW` or `PAID`/`REJECTED_LAPSED_CERT` records after `last_cert_refresh_date`, which shifts 4 of 7 Step 3 figures out of band if reconciled; and (2) unpinned Step 3 break-date and sample choices -- specifically a single common July 2025 break date `2025-07-01`, pure post-break claims-only, and claims-only two-regime MLE -- that push `NAMU-ARDE` and/or `BRUG-KUST` outside their stated bands without flipping any Retain/Sell call).
- `giveaway_check`: `none` (all 16 input files scanned including PDF text and XLSX XML; zero recommendation phrases, zero deliverable copies, zero scripts; numeric substrings in CSVs are unrelated euro amounts).

### `figures_checked`

Independent first-principles derivation (before comparing with the author's figures):
- **Step 1 (Unsecured Cash):** Non-parametric empirical silence-age Markov chain by `employment_segment` with 12-month empirical seasonality, rolled deterministically over Jan-Dec 2027 (2026 out-of-time cohort MAE = 0.36 pp).
- **Step 2 (Direct Servicing Cost):** Ordinary non-negative least squares (NNLS, zero intercept) on the 144 monthly cost-center GL rows across all 8 serviced books (including `RUNOFF-KEM` in `CC-ANTWERP`) using chronological `(account_id, event_date, event_id)` `handler_id` transfers (2026 holdout MAPE = 6.47%; relative-error NNLS reproduces author at 6.27%).
- **Step 3 (Credit-Guarantee Recovery):** Piecewise-constant continuous-time interval-censored survival MLE on Joint Reviews + Claims with a single common break date at `2025-07-01` (and Reviews-Only at `2025-07-01`), integrating each Dec-2026 `ACTIVE` loan from `last_cert_refresh_date` to `scheduled_claim_filing_date_2027` times 83.00% mean paid payout severity.

| Portfolio | Metric (% Dec-2026 Face) | Independent Derived | Author Repro (Author Method) | Author Published (Band) | Agree (Indep vs Band / Repro vs Author) |
|---|---|---:|---:|---|---|
| LUIK-MAAS | S1 Unsecured Cash | 14.22% | 14.38% | 14.40% (13.96%-14.83%) | Agree (in band; 0.02 pp repro delta) |
| CHAR-SAMB | S1 Unsecured Cash | 14.29% | 14.44% | 14.46% (14.03%-14.89%) | Agree (in band; 0.02 pp repro delta) |
| GENT-LEIE | S1 Unsecured Cash | 9.06% | 8.99% | 9.03% (8.76%-9.30%) | Agree (in band; 0.04 pp repro delta) |
| BRUG-KUST | S1 Unsecured Cash | 10.21% | 10.16% | 10.20% (9.89%-10.51%) | Agree (in band; 0.04 pp repro delta) |
| NAMU-ARDE | S1 Unsecured Cash | 9.69% | 9.63% | 9.67% (9.38%-9.96%) | Agree (in band; 0.04 pp repro delta) |
| ANTW-NOORD | S1 Unsecured Cash | 6.08% | 5.90% | 5.96% (5.71%-6.14%) | Agree (in band; 0.06 pp repro delta) |
| LEUV-BRAB | S1 Unsecured Cash | 9.66% | 9.57% | 9.62% (9.33%-9.91%) | Agree (in band; 0.05 pp repro delta) |
| LUIK-MAAS | S2 Direct Servicing Cost | 3.75% | 3.70% | 3.70% (3.59%-3.81%) | Agree (in band; 0.00 pp exact) |
| CHAR-SAMB | S2 Direct Servicing Cost | 4.12% | 4.06% | 4.06% (3.94%-4.18%) | Agree (in band; 0.00 pp exact) |
| GENT-LEIE | S2 Direct Servicing Cost | 1.45% | 1.40% | 1.40% (1.32%-1.51%) | Agree (in band; 0.00 pp exact) |
| BRUG-KUST | S2 Direct Servicing Cost | 3.81% | 3.75% | 3.75% (3.64%-3.87%) | Agree (in band; 0.00 pp exact) |
| NAMU-ARDE | S2 Direct Servicing Cost | 3.75% | 3.70% | 3.70% (3.59%-3.81%) | Agree (in band; 0.00 pp exact) |
| ANTW-NOORD | S2 Direct Servicing Cost | 3.39% | 3.34% | 3.34% (3.24%-3.44%) | Agree (in band; 0.00 pp exact) |
| LEUV-BRAB | S2 Direct Servicing Cost | 10.66% | 10.54% | 10.54% (10.23%-10.86%) | Agree (in band; 0.00 pp exact) |
| LUIK-MAAS | S3 Guarantee Recovery | 3.16% | 3.08% | 3.08% (2.99%-3.19%) | Agree (in band; 0.00 pp exact) |
| CHAR-SAMB | S3 Guarantee Recovery | 2.97% | 2.92% | 2.92% (2.83%-3.01%) | Agree (in band; 0.00 pp exact) |
| GENT-LEIE | S3 Guarantee Recovery | 4.94% | 4.87% | 4.87% (4.72%-5.01%) | Agree (in band; 0.00 pp exact) |
| BRUG-KUST | S3 Guarantee Recovery | 4.14% | 3.78% | 3.77% (3.48%-4.18%) | Agree (in band; 0.01 pp exact) |
| NAMU-ARDE | S3 Guarantee Recovery | 3.83% | 3.22% | 3.20% (3.01%-3.69%) | **Disagree (Indep 3.83% > 3.69% band; both defensible)** |
| ANTW-NOORD | S3 Guarantee Recovery | 6.25% | 6.02% | 6.02% (5.84%-6.32%) | Agree (in band; 0.00 pp exact) |
| LEUV-BRAB | S3 Guarantee Recovery | 7.60% | 7.36% | 7.36% (7.14%-7.68%) | Agree (in band; 0.00 pp exact) |
| LUIK-MAAS | Net Recovery vs 11.30% Hurdle | 13.63% (RETAIN) | 13.76% (RETAIN) | 13.78% (RETAIN) | Agree |
| CHAR-SAMB | Net Recovery vs 10.90% Hurdle | 13.14% (RETAIN) | 13.30% (RETAIN) | 13.31% (RETAIN) | Agree (rounded components sum to 13.32%) |
| GENT-LEIE | Net Recovery vs 10.60% Hurdle | 12.55% (RETAIN) | 12.46% (RETAIN) | 12.50% (RETAIN) | Agree |
| BRUG-KUST | Net Recovery vs 11.30% Hurdle | 10.54% (SELL) | 10.19% (SELL) | 10.22% (SELL) | Agree |
| NAMU-ARDE | Net Recovery vs 10.40% Hurdle | 9.77% (SELL) | 9.15% (SELL) | 9.17% (SELL) | Agree |
| ANTW-NOORD | Net Recovery vs 12.30% Hurdle | 8.94% (SELL) | 8.58% (SELL) | 8.64% (SELL) | Agree |
| LEUV-BRAB | Net Recovery vs 8.60% Hurdle | 6.60% (SELL) | 6.39% (SELL) | 6.43% (SELL) | Agree (rounded components sum to 6.44%) |

### `mismatches`

1. **Step 3 `NAMU-ARDE` independent derivation vs author band (both defensible):** Independent common-break `2025-07-01` survival MLE yields `NAMU-ARDE = 3.78%` (Reviews-Only) and `3.83%` (Joint Reviews+Claims), exceeding the author's stated band `[3.01% to 3.69%]` (+0.09 to +0.14 pp). Both retain the exact same SELL call (`Net 9.75%-9.80%` vs `10.40%` hurdle) and nearly identical 2026 claim validation (`F3 = 5.05 pp` vs `4.65 pp`).
2. **Step 3 Step-by-Step rebuildability (Rule 5 omission):** The Step-by-Step says `"detecting the July 2025 tightening blindly via profile log-likelihood (VLAIO-KMO hazard rising from 0.0213 to 0.0949/month, SOWALFIN-REG from 0.0174 to 0.1015/month, while FED-GARANTIE stays stable from 0.0139 to 0.0151/month)"`. Reproducing those exact parameters requires fitting **separate per-scheme month-end break dates capped at `2025-12-31`**: `VLAIO-KMO = 2025-07-31`, **`SOWALFIN-REG = 2025-08-31`** (August 2025, not July 2025), and `FED-GARANTIE = 2025-03-31`/`2025-06-30`. If an analyst searches unconstrained month-ends through `2026-06-30`, `FED-GARANTIE` fits an insignificant noise break at `2026-06-30` (`l2 = 0.0226/month`, LR p = 0.27), pushing 5 of 7 books below band (`LUIK-MAAS 2.95%`, `CHAR-SAMB 2.77%`, `GENT-LEIE 4.65%`, `ANTW-NOORD 5.70%`, `LEUV-BRAB 7.02%`).
3. **Alternatives box `V_S3_joint_rev_clm` break-date subtlety:** Author states `V_S3_joint_rev_clm` gives `BRUG-KUST 3.88%, NAMU-ARDE 3.29%`. Holding the review-log break dates fixed (`07-31` / `08-31`) reproduces `3.86% / 3.29%`; refitting per-scheme profile-LL breaks jointly on Reviews+Claims shifts `SOWALFIN-REG` to `2025-07-31` and gives `BRUG-KUST 3.94%, NAMU-ARDE 3.54%`.
4. **Step 1 Step-by-Step rebuildability (Rule 5 omission):** Reproducing `peak = 12.59 months, salaried base = 0.1211, self-employed = 0.0270` and `ANTW-NOORD = 5.96%` requires 0-indexed completed silence (`sil_0`), a log-normal reactivation hump, and an additive baseline tail floor (`~0.0019/month`). Omitting the tail floor drops `ANTW-NOORD` to `5.58%` (below `[5.71% to 6.14%]`), though the tail floor is statistically proven by the data (`sil_m > 36` shows 56 reactivations in 17,884 rows, LR = 69.74, p < 1e-16).
5. **Combine 0.01 pp display rounding:** Displayed 2-dp components sum to `13.32%` for `CHAR-SAMB` (author states `13.31%`) and `6.44%` for `LEUV-BRAB` (author states `6.43%`), consistent with summing unrounded floats.

### `unpinned_forks`

1. **Cross-file `loan_id` relational contradiction in Step 3 CSVs (Part B Step 10 Data Anomaly -- PACK DEFECT, `SEND_BACK`):**
   - *Rival reading:* A diligent analyst checks `loan_guarantee_register_2026.csv` (`ACTIVE` loans) against `facility_review_refresh_log_2024_2026.csv` and `guarantee_claims_settled_2024_2026.csv` on exact `(loan_id, guarantor_scheme)` and excludes loans that already recorded `LAPSED_ON_REVIEW` or `PAID`/`REJECTED_LAPSED_CERT` **strictly after** `last_cert_refresh_date`.
   - *Code evidence:* Every `loan_id` in `rev` (6,800 rows) and `clm` (2,400 rows) matches `reg.loan_id` and `reg.book_code` 100%, yet `guarantor_scheme` was sampled independently of `reg` (only 32.4%/31.7% match on `ACTIVE` loans; 3,247 `rev` rows and 1,164 `clm` rows belong to `reg.guarantor_scheme = NONE`; 1,579 loans switch schemes inside `rev`; 322 loans are `PAID` multiple times in `clm`, 132 under the same scheme; 88 reviews and 13 claims have refresh dates earlier than `borrower_credit_master_2026.csv` `origination_date`). Crucially, **188 `ACTIVE` loans** in `reg` (including 48 lapsed + 43 claimed [26 already `PAID`] in `BRUG-KUST`, and 46 lapsed + 34 claimed [20 already `PAID`] in `NAMU-ARDE`) have an exact-key `(loan_id, guarantor_scheme)` lapse or claim strictly after `last_cert_refresh_date`.
   - *Computed figures & call:* Excluding those 188 loans drops `BRUG-KUST` from `3.77%` to **`3.24%`** (band `3.48%-4.18%`), `NAMU-ARDE` from `3.20%` to **`2.77%`** (band `3.01%-3.69%`), `ANTW-NOORD` from `6.02%` to **`5.82%`** (band `5.84%-6.32%`), and `LEUV-BRAB` from `7.36%` to **`7.12%`** (band `7.14%-7.68%`). All 7 Retain/Sell calls remain unchanged (0 flips).
   - *Pin check:* **NO PIN FOUND** in prompt or governing PDFs explaining that `rev`/`clm` `loan_id`s are decoupled from `reg`; because this is a relational contradiction inside `target.zip` itself, it requires a pack fix (`SEND_BACK`).
2. **Step 3 common July 2025 break date (`2025-07-01`) vs per-scheme break dates (`VLAIO 07-31`, `SOWALFIN 08-31`) (BAND DEFECT -- closed in blocks):**
   - *Rival reading:* Fit a single common regime-break date at `2025-07-01` across all 3 schemes (on Reviews-Only or Joint Reviews+Claims), or fit pure post-break Claims-Only (`t0 >= 2025-07-01`) or Claims-Only two-regime MLE.
   - *Computed figures & call:* Common `2025-07-01` gives `NAMU-ARDE = 3.78%` (Reviews-Only, `F3 = 5.05 pp`) and `3.83%` (Joint, `F3 = 4.99 pp`), exceeding `[3.01%-3.69%]`; post-break Claims-Only gives `NAMU-ARDE = 3.75%`; Claims-Only two-regime at `2025-07-01` gives `BRUG-KUST = 4.40%`, `NAMU-ARDE = 3.98%` (and at global MLE `2025-08-01` gives `ANTW-NOORD = 6.322%`, `BRUG-KUST = 4.17%`, `NAMU-ARDE = 3.68%`); 2026-only post-break Reviews gives `NAMU-ARDE = 2.99%` (below `3.01%`). All 7 Retain/Sell calls remain unchanged (0 flips).
   - *Pin check:* **NO PIN FOUND** forcing per-scheme break dates over a common July 2025 break; log-likelihood difference on `SOWALFIN-REG` between `2025-08-01` and `2025-08-31` is only 1.43 units (not significant). Since the Retain/Sell call never flips, widen the Step 3 bands in `submission.md` to admit these defensible variants.
3. **Step 2 `GENT-LEIE` minor band-edge tightness (BAND DEFECT -- closed in blocks):**
   - *Rival reading:* Relative Huber regression (`1.512%`), 2025-2026 recent window (`1.318%`), or 2026-only window (`1.57%`) on `GENT-LEIE` vs stated band `[1.32% to 1.51%]`. All 7 Retain/Sell calls remain unchanged (0 flips). Closed cleanly by widening `GENT-LEIE` Step 2 band slightly to `[1.30% to 1.58%]`.

---

## Prompt-Instruction Replay, Convention Check & Gates A-E

- **Prompt-Instruction Replay (Part B Step 6):**
  - `"retain each regional distressed installment-credit portfolio for 2027 in-house collections or accept the external debt buyer's binding bid"`: Followed literally; `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Section 1.1 pins scope to `schedule_status = BINDING_2027` active portfolios (excluding `DRAFT_2026`, `RUNOFF-KEM`, mortgage escrow, and branch cash) and Section 1.3 pins `Retain iff Net >= Bid + 2.50 pp`.
  - `"linked Excel workbook for credit operations that lays out every book's projected 2027 unsecured cash collections, direct servicing costs, and credit-guarantee recoveries alongside net recovery against the buyer's offer"`: Followed literally; matches `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Section 2.1 required columns and 31 Dec 2026 face denominator. **Zero prompt departures; zero prompt edits required.**
- **Convention Check (Part B Step 5) & Pinning List Verification:**
  - *31 Dec 2026 face denominator:* **Stated** (`BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec. 1.2: `"percentage of the portfolio's total active distressed face balance as of 31 December 2026"`) and **Forced** (exact EUR 0.00 match across `borrower_credit_master_2026.csv`, `account_monthly_payment_tape_2024_2026.csv` Dec-2026, `monthly_book_cash_collections_2023_2026.csv` Dec-2026, and `loan_guarantee_register_2026.csv` = EUR 32,152,275.22).
  - *`BINDING_2027` vs `DRAFT_2026`:* **Stated** (`BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec. 1.1: `"holding binding external purchase offers (schedule_status = BINDING_2027)... Indicative earlier bid drafts (DRAFT_2026)... are outside the scope"`).
  - *`RUNOFF-KEM` in `CC-ANTWERP` historical calibration:* **Stated** (`BSK_Collections_Operations_Charter_2026.pdf` Sec. 1.2: `"excluded from external debt-buyer bidding for 2027 while remaining part of CC-ANTWERP's historical shared operating base"`) and **Forced** (exact 0-account reconciliation with `Monthly_Open_Stock_2024_2026`; excluding `RUNOFF-KEM` degrades F2 holdout MAPE from 6.27% to 14.36%).
  - *Deduplicating `tape_id` (180 exact dupes) and `event_id` (140 exact dupes) + Q1-2024 legacy crosswalk (`BSK-R1..R8`):* **Forced** (deduplicated + crosswalked payment tape matches `monthly_book_cash_collections_2023_2026.csv` to EUR 0.00 across all 36 months, vs EUR 15,736.80 error raw; deduplicated + crosswalked workflow distinct accounts match `Monthly_Open_Stock_2024_2026` with 0 discrepancy).
  - *Step 2 `handler_id` transfers vs `CASE_REVIEW_UPDATE` / `total_events`:* **Forced** (`Operations_Schedule_2027` gives `scheduled_panel_transfers_2027`, matching historical annual `handler_id` changes in scale and structure; `CASE_REVIEW_UPDATE` is insignificant at p = 0.38 once `handler_id` handoffs are included at p = 5.6e-8; `total_events` OLS yields an impossible negative `open_account_stock` cost of EUR -182.82 and negative `GENT-LEIE` servicing cost of -0.46%).
  - *Step 3 full staleness integration from `last_cert_refresh_date` vs conditional-from-Dec-2026 (`ACTIVE` treated as verified live):* **Forced** (`facility_review_refresh_log_2024_2026.csv` has `status_before_review = ACTIVE` on 100% of 6,800 rows yet 1,820 lapse as a function of elapsed duration from `prev_refresh_date`; ignoring prior staleness degrades 2026 claim-approval F3 RMSE from 4.64 pp to 15.36 pp).
  - *Step 3 per-scheme break dates vs common `2025-07-01` break:* **Unstated** (moves `NAMU-ARDE` outside band, 0 call flips -> widen band).
  - *Step 3 `loan_id` decoupling between `reg` and `rev`/`clm`:* **Contradicted / Unstated anomaly** (moves 4 of 7 Step 3 figures outside bands, 0 call flips -> fix pack CSVs).
- **Gate B Distinctive-Term Check:** Every distinctive term in Final Recommendation (`LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`, `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`, `Retain`, `Sell`, `in-house`, `binding`, `unsecured`, `servicing`, `credit-guarantee`, `2.50 pp`) appears verbatim in the shipped input files.
- **Reproducibility (Part B Step 9):** All three steps use deterministic exact Markov expectations, convex NNLS/WLS, and deterministic BFGS survival MLE (zero RNG/bootstrap/simulation randomness).
- **Margin & Simultaneous Worst-Case Defensible Stress Test (Part B Step 7):**
  - Author thinnest boundary clearance: `BRUG-KUST` at `10.22%` vs `11.30%` hurdle (`-1.08 pp`), `NAMU-ARDE` at `9.17%` vs `10.40%` (`-1.23 pp`), `GENT-LEIE` at `12.50%` vs `10.60%` (`+1.90 pp`).
  - Simultaneous worst-case combination across all defensible variants in Steps 1, 2, and 3 (`S1 min/max` x `S2 max/min` x `S3 min/max` including common `2025-07-01`, global `2025-08-01`, pure post-break, Weibull, and `Claims-Only 2025-08-01`):
    - RETAIN books (worst-case LOW Net vs Hurdle): `LUIK-MAAS 13.29% (+1.99 pp)`, `CHAR-SAMB 12.83% (+1.93 pp)`, `GENT-LEIE 12.24% (+1.64 pp)`.
    - SELL books (worst-case HIGH Net vs Hurdle): `BRUG-KUST 10.70% (-0.60 pp)`, `NAMU-ARDE 9.90% (-0.50 pp)`, `ANTW-NOORD 9.29% (-3.01 pp)`, `LEUV-BRAB 6.95% (-1.65 pp)`. Even pairing extreme `Claims-Only 2025-07-01` (`BRUG 4.40%, NAMU 3.98%`) with max S1 and min S2 keeps `BRUG-KUST` at `10.93% (-0.37 pp)` and `NAMU-ARDE` at `10.05% (-0.35 pp)` -- **zero call flips anywhere**.
  - *Thin-margin note:* For `NAMU-ARDE`, the author gap to hurdle (`1.23 pp`) is slightly below twice the widest Step 3 variant spread (`0.68 pp` from `3.15%` to `3.83%`, or `0.83 pp` if including `Claims-Only 2025-07-01`), though every single defensible variant stays strictly SELL with >= 0.35 pp clearance.

---

## Evidence: Coded Fork Battery (32 Rows Run in `python3 -I`)

All scripts executed via `python3 -I` in `/tmp/holistic-ag_task12/work/`. Native-unit 2026 diagnostics: `F1` = 2026 OOT cash MAE (pp; author 0.38 pp), `F2` = 2026 holdout center GL MAPE (%; author 6.27%), `F3` = 2026 claim approval RMSE across scheme x `[0,5,10,15,24]`-month bins (pp; author 4.90 pp, exact author-param repro 4.64 pp, nominal 44.13 pp, flat 20.46 pp).

| # | Class / Source | Fork / Rival Specification | Key Deciding Figures (% Face) | Native 2026 Check | Any Figure Outside Band? | Retain/Sell Call Flip? | Pin / Disposition |
|---|---|---|---|---|---|---|---|
| 1 | Global / Pinning | Alt denominator: mean 2026 face (instead of 31 Dec 2026 face) | S1 LUIK 18.56, CHAR 18.94, GENT 9.25 | -- | Yes (2 books: LUIK, CHAR) | No (0 flips) | **Pinned (Stated):** Valuation Policy Sec. 1.2 pins 31 Dec 2026 active face |
| 2 | Global / Pinning | Use `DRAFT_2026` bids where present instead of `BINDING_2027` | Hurdles: LUIK 9.90, LEUV 10.10, BRUG 12.40 | -- | N/A (bids) | No (0 flips) | **Pinned (Stated):** Valuation Policy Sec. 1.1 excludes `DRAFT_2026` |
| 3 | Global / Choice pt | Drop 2.50 pp retain hurdle (`Net >= Bid`) | BRUG 10.22 vs 8.80, NAMU 9.17 vs 7.90, LEUV 6.44 vs 6.10 | -- | N/A (threshold) | **Yes (3 flips: BRUG, NAMU, LEUV -> RETAIN)** | **Pinned (Stated):** Valuation Policy Sec. 1.3 pins `Bid + 2.50 pp` |
| 4 | S1 / Cleaning | Raw undeduplicated payment tape (keep 180 dupes) | LUIK 14.38, CHAR 14.45, ANTW 5.91 | Cash diff EUR 15,737 vs ledger | No (0 OOB) | No (0 flips) | **Pinned (Forced):** Dedup matches `monthly_book_cash_collections` to EUR 0.00 |
| 5 | S1 / Cleaning | Omit Q1-2024 legacy `BSK-R1..R7` rows (no crosswalk) | LUIK 14.08, CHAR 14.13, ANTW 5.85 | Breaks Q1-2024 ledger tie-out | No (0 OOB) | No (0 flips) | **Pinned (Forced/Stated):** Crosswalk + Charter Sec. 2.2 |
| 6 | S1 / Box Valid | Non-parametric 8-bin silence hazard (`V_S1_empirical_bins`) | LUIK 14.26, CHAR 14.32, ANTW 6.08 | F1 = 0.34 pp (cohort) | No (0 OOB) | No (0 flips) | Valid route verified (inside all 7 bands) |
| 7 | S1 / Box Valid | Gamma-kernel + floor silence hazard (`V_S1_gamma_kernel`) | LUIK 14.49, CHAR 14.53, ANTW 6.00 | F1 = 0.36 pp (cohort) | No (0 OOB) | No (0 flips) | Valid route verified (inside all 7 bands) |
| 8 | S1 / Curve form | Standard log-normal hump **without** additive tail floor | LUIK 14.30, CHAR 14.35, **ANTW 5.58** | F1 = 0.47 pp (ANTW err -0.71 pp); LR = 69.7 (p<1e-16) | **Yes (1: ANTW 5.58 < 5.71)** | No (0 flips) | **Pinned (Data):** Tail >36m has 56 reactivations (LR 69.7); add floor to Step-by-Step |
| 9 | S1 / Curve form | Exact 1-month empirical hazard (`s=7..30`, pooled `31+`) | LUIK 14.45, CHAR 14.50, **ANTW 6.26** | Over-pools 31-36m with 48-67m | **Yes (1: ANTW 6.26 > 6.14)** | No (0 flips) | Minor tail-pooling bias; splitting 31-36 vs 37+ gives 6.08% (in band) |
| 10 | S1 / Seasonality | 2-regime seasonality (May/Jun/Nov/Dec vs rest) & no seasonality | 2-reg: LUIK 14.32, ANTW 5.90; None: LUIK 14.63, ANTW 5.95 | -- | No (0 OOB) | No (0 flips) | Invariant; all 7 inside band |
| 11 | S1 / Severity | Face-weighted severity & segment-specific severity | FW: LUIK 14.34, ANTW 5.89; By-seg: LUIK 14.38, ANTW 5.90 | -- | No (0 OOB) | No (0 flips) | Invariant; all 7 inside band |
| 12 | S1 / Severity | 5%-trimmed mean severity & median severity | Trim5: LUIK 13.73, ANTW 5.64; Med: LUIK 12.81, ANTW 5.27 | Biases E[cash] down 4.5%-11% | **Yes (7 OOB)** | No (0 flips) | **Pinned (Stated/Standard):** Policy Sec. 1.2(a) requires expected total cash `E[cash]` on skewed severity |
| 13 | S1 / Window | Recent training window: `2025-2026` vs `2026-only` | 25-26: LUIK 13.98, CHAR 14.05 (0 OOB); 26-only: **LUIK 13.69, CHAR 13.76** | Stationary 2024-26 WO hazard (0.092/0.095/0.093) | 25-26: No; 26-only: **Yes (4 OOB)** | No (0 flips) | 2025-2026 in band; 2026-only discards 2/3 of stationary history (0 flips) |
| 14 | S1 / **Strongest Rival** | Book-specific fixed effects on reactivation hazard | **LUIK 13.82**, CHAR 14.82, **GENT 8.71**, BRUG 10.41 | Book homogeneity chi2(6) = 8.19, **p = 0.225** | **Yes (2: LUIK, GENT)** | No (0 flips) | **Pinned (Data):** Homogeneity test p = 0.225 shows zero real book fixed effects |
| 15 | S1 / Box Wrong | Active-only absorbing Markov chain (6-state) & Trailing-12m cash | AO: LUIK 4.63, CHAR 4.47; T12: LUIK 8.43, CHAR 8.30 | F1: AO 4.62 pp, T12 1.04 pp (vs 0.34 pp) | **Yes (7 OOB)** | **Yes (2 flips: LUIK, CHAR -> SELL)** | **Pinned (Data/Standard):** Ignores EUR 3.54M WO reactivations; F1 refuted |
| 16 | S2 / Estimators | Ordinary NNLS, OLS, WLS (`1/y`), LAD (`L1`), OLS+intercept, 5-driver NNLS | NNLS/OLS: LEUV 10.66, GENT 1.45; LAD: LEUV 10.61, GENT 1.49 | F2 = 6.06%-6.47% | No (0 OOB) | No (0 flips) | All 6 standard estimators land cleanly inside all 7 bands |
| 17 | S2 / Box Valid | Huber (`RLM` & `huber_rel`) and Log-NLS (`V_S2_huber`, `V_S2_log_nls`) | Huber_rel: LEUV 10.41, **GENT 1.512**; Log-NLS: LEUV 10.58, GENT 1.46 | F2 = 6.19%-6.37% | Edge (GENT 1.512 vs 1.51) | No (0 flips) | Valid routes verified; widen GENT ceiling slightly to 1.58% |
| 18 | S2 / Window | Recent GL window: `2025-2026` (96 rows) vs `2026-only` (48 rows) | 25-26: **GENT 1.318**, LEUV 10.66; 26-only: **GENT 1.57**, LEUV 10.25 | No year trend (<1% residual shift) | **Yes (1: GENT)** | No (0 flips) | Minor band edge; widen GENT Step 2 band to `[1.30%-1.58%]` |
| 19 | S2 / **Strongest Rival** | Per-center separate NNLS (allows center-specific unit costs) | LUIK 3.64, CHAR 3.99, GENT 1.33, LEUV 10.53 | F2 = 8.25% (vs 6.27% pooled) | No (0 OOB) | No (0 flips) | **Strongest rival lands 100% inside all 7 author bands!** |
| 20 | S2 / Pinning | Exclude `RUNOFF-KEM` from `CC-ANTWERP` calibration | **GENT 1.08, LEUV 11.51** | F2 explodes to **14.36%** (vs 6.27%) | **Yes (2: GENT, LEUV)** | No (0 flips) | **Pinned (Stated/Data):** Charter Sec. 1.2 + Monthly_Open_Stock + F2 = 14.36% |
| 21 | S2 / Cleaning | Raw undeduplicated workflow (140 dupes), omit Q1-2024, sort by `action_code` | Raw: LEUV 10.55, GENT 1.40; Action-sort: LEUV 10.49, GENT 1.40 | F2 = 6.24%-6.28% | No (0 OOB) | No (0 flips) | Invariant; dedup + event_id sort forced by exact stock/chronology |
| 22 | S2 / Pinning | Use `CASE_REVIEW_UPDATE` or `total_events` instead of `handler_id` transfers | Review: **LEUV 8.34**; TotEv: **GENT -0.46**, BRUG 2.28 | F2 = 6.92% / 8.55%; review p=0.38; negative cost | **Yes (7 OOB)** | **Yes (LEUV / BRUG, NAMU -> RETAIN)** | **Pinned (Data/Standard):** Unit mismatch vs `scheduled_panel_transfers_2027`; negative cost |
| 23 | S2 / Box Wrong | Finance stock-allocated cost & Stock-only OLS | Fin: LEUV 3.88, GENT 4.92; StockOLS: LEUV 4.48, GENT 6.38 | F2 = 20.59% / 22.63% (vs 6.27%) | **Yes (7 OOB)** | **Yes (2 flips: LEUV->RET, GENT->SELL)** | **Pinned (Data):** Fails 2026 center GL holdout by >3.5x |
| 24 | S3 / Break date | Common break `2025-07-01` (Reviews-Only & Joint Reviews+Claims) | Rev: BRUG 4.06, **NAMU 3.78**; Jnt: BRUG 4.14, **NAMU 3.83** | F3 = 5.05 pp / 4.99 pp (vs 4.64 pp) | **Yes (1: NAMU > 3.69)** | No (0 flips) | **NO PIN FOUND -> Widen Step 3 band (`NAMU` to >= 3.85%)** |
| 25 | S3 / Break date | Global MLE common break `2025-08-01` (Reviews-Only & Joint) & FED 1-regime | Rev: BRUG 3.82, NAMU 3.46; Jnt: BRUG 3.91, NAMU 3.51; FED1R: 3.80/3.23 | F3 = 4.65-4.70 pp | No (0 OOB) | No (0 flips) | All 3 land cleanly inside all 7 bands |
| 26 | S3 / Box Valid | Joint Reviews+Claims per-scheme ME (`24-07..25-12`) & Rev-breaks (`V_S3_joint`) | Rev-breaks: BRUG 3.86, NAMU 3.29; Refit: BRUG 3.94, NAMU 3.54 | F3 = 4.65-4.75 pp | No (0 OOB) | No (0 flips) | Verified; clarify fixed vs refit breaks in Alternatives box |
| 27 | S3 / Sample | Claims-Only two-regime MLE (`2025-08-01` global & `2025-07-01` common) | Aug1: BRUG 4.17, NAMU 3.68, **ANTW 6.322**; Jul1: **BRUG 4.40, NAMU 3.98** | F3 = 4.70 / 5.10 pp | **Yes (1 / 7 OOB)** | No (0 flips) | **NO PIN FOUND** ruling out Claims-Only; widen bands if admitting |
| 28 | S3 / **Strongest Rival** | Pure post-break intervals (`t0 >= 25-07-01` / `>= 25-08-01` Rev & Joint; `2026-only`; Clm) | Rev/Jnt >=7/25: BRUG 4.06-4.11, NAMU 3.49-3.58 (0 OOB); 26-only: **NAMU 2.99**; Clm: **NAMU 3.75** | F3 = 7.70 pp (drops pre-break mix) | Rev/Jnt: No; 26/Clm: **Yes (1: NAMU)** | No (0 flips) | Strongest Rev/Jnt rivals land inside band; widen `NAMU` floor/cap to 2.95%-3.85% |
| 29 | S3 / Curve & Units | Weibull (2-regime & post-break), mean 2027 lag (5.59m), `days/30.0`, weighted/scheme sev | Weib2r: BRUG 3.55, NAMU 3.45; Lag: 3.78/3.20; dd30: 3.71/3.16 | F3 = 4.65-6.78 pp | No (0 OOB) | No (0 flips) | All 6 specification choices land cleanly inside all 7 bands |
| 30 | S3 / Trap | Conditional survival from 31 Dec 2026 ONLY (treat `ACTIVE` as live on 12/31) | **BRUG 10.83, NAMU 10.05** | F3 = **15.36 pp** (vs 4.64 pp) | **Yes (7 OOB)** | **Yes (2 flips: BRUG, NAMU -> RETAIN)** | **Pinned (Data):** `rev` shows 100% `ACTIVE` pre-review yet 1,820 lapse; F3 refuted |
| 31 | S3 / **Data Anomaly** | Reconcile `reg` vs `rev`/`clm` on `(loan_id, guarantor_scheme)` after `last_cert_refresh` | **BRUG 3.24, NAMU 2.77, ANTW 5.82, LEUV 7.12** (188 loans excluded) | Contradictory foreign keys in CSVs | **Yes (4 OOB)** | No (0 flips) | **NO PIN FOUND (Part B Step 10) -> `SEND_BACK` pack repair** |
| 32 | S3 / Box Wrong | Nominal `ACTIVE` payout & Flat scheme review-lapse discount | Nom: BRUG 17.19, NAMU 16.57; Flat: BRUG 11.91, NAMU 11.64 | F3 = **44.13 pp / 20.46 pp** (exact match) | **Yes (7 OOB)** | **Yes (2 flips: BRUG, NAMU -> RETAIN)** | **Pinned (Data):** Catastrophically fails 2026 claim-approval F3 check |

---

## Fix

The 7-portfolio Retain/Sell recommendation, prompt wording, and core three-step design are sound and require **no prompt change** and **no stump redesign**. Close the `SEND_BACK` cleanly with the following targeted repairs:

1. **`input_files` (`target.zip` -- required to clear Part B Step 10 `SEND_BACK`):**
   - Regenerate `facility_review_refresh_log_2024_2026.csv` and `guarantee_claims_settled_2024_2026.csv` so their `loan_id` column does **not** collide inconsistently with active Dec-2026 loans in `loan_guarantee_register_2026.csv`. Specifically: assign distinct historical/resolved facility IDs (e.g., `BSK-<BOOK>-H00001` etc.) with a consistent 1-to-1 `loan_id -> guarantor_scheme` mapping and at most one `PAID` settlement per `loan_id` (or if linking to `reg`, enforce exact scheme match, `review_date <= last_cert_refresh_date` with `status_after_review = ACTIVE` on Dec-2026 `ACTIVE` loans, zero prior `PAID` claims on Dec-2026 `ACTIVE` loans, and `refresh_date >= origination_date`). Keep all interval lengths, break dynamics, and scheme lapse distributions unchanged so all Step 3 estimates and Retain/Sell calls stay identical.
   - *(Optional realism polish while regenerating pack):* Ensure `workflow_event_log_2024_2026.csv` account event dates do not precede `borrower_credit_master_2026.csv` `origination_date` (currently 39 accounts).
2. **`solution` (`submission.md` -- band & Rule 5 wording updates):**
   - **Widen Step 3 bands** to admit defensible common July 2025 break (`2025-07-01`), pure post-break (including 2026-only and claims-only), and global-MLE claims-only variants (none of which flips any Retain/Sell call): specifically widen `NAMU-ARDE` from `3.01%-3.69%` to **`2.95%-3.90%`** (or `2.95%-4.00%` if admitting `Claims-Only 2025-07-01`), `BRUG-KUST` from `3.48%-4.18%` to **`3.48%-4.25%`** (or `4.42%` if admitting `Claims-Only 2025-07-01`), and nudge `ANTW-NOORD` upper edge from `6.32%` to **`6.35%`**.
   - **Widen Step 2 `GENT-LEIE` band** slightly from `1.32%-1.51%` to **`1.30%-1.58%`** so relative Huber (`1.512%`), 2025-2026 (`1.318%`), and 2026-only (`1.57%`) sit comfortably inside (still far from Finance `4.91%` and Stock-OLS `6.38%`).
   - **Step-by-Step rebuildability (Rule 5):**
     - In Step 1 Step-by-Step, name the exact hazard form: 0-indexed completed silence months (`sil_0`), log-normal hump plus additive baseline tail floor (`~0.0019/month`).
     - In Step 3 Step-by-Step, state explicitly that separate per-scheme month-end break dates capped at `2025-12-31` were fitted (`VLAIO-KMO = 2025-07-31`, `SOWALFIN-REG = 2025-08-31`, `FED-GARANTIE` stable / no significant break, LR p = 0.27), and in Alternatives box item 5 (`V_S3_joint_rev_clm`), clarify whether break dates are held at the review-log dates (`3.88% / 3.29%`) or refitted jointly (`3.94% / 3.54%`).
     - In Combine item 1, note that `CHAR-SAMB 13.31%` and `LEUV-BRAB 6.43%` come from unrounded component totals.
3. **`prompt`:** `none` (prompt is clean, concise, and literally consistent with all policy rules and figures).
