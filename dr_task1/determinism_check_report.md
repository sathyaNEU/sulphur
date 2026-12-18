# Determinism Audit Report: `dr_task1` (Holistic Audit v6, Determinism Mode)

- **Verdict:** `NOT_DETERMINISTIC` (`determinism: not_pinned`)
- **Disposition:** `SEND_BACK` (shipped input documents and data files must be repaired alongside answer-block fixes)
- **Workspace:** `/tmp/holistic-dr_task1-determinism-_li5u_09`
- **Manifest MD5s (`manifest.json`, created `2026-12-18T08:34:23`, 17 input files):**
  - `prompt.txt`: `33285bbcd128048eddefaec2a6543463`
  - `target.zip`: `ef29171e844932467d013b3557a28c95`
  - `submission.md`: `ed04bd39f9192edb54d6e96b4d117c05`

---

## Audit Summary Lines

- **Step 0 (Pre-flight):** `PASS`. All four answer blocks are populated with concrete figures; all 17 input files match the Limmat Education and Heritage Foundation / Alpine Systematic Equity FY2027 mandate sizing task.
- **correctness:** `PARTIAL_FAIL` (all 8 headline/supplementary deciding figures reproduce exactly under the author's formulas, but Part A Step 6 fails on an internal contradiction in `submission.md`, two method misdescriptions, and multiple unreproducible shortcut/diagnostic/alternative claims).
- **figures_checked:** `39` (8 headline/supplementary deciding figures, 4 Combine LCB/net-return rows, 6 Alternatives valid routes, 2 Alternatives wrong approaches, and 19 Step-by-Step intermediate/diagnostic/shortcut figures, all recomputed independently in `work/` via `python3 -I`).
- **decision_reproduces:** `YES` under the author's formulas (`CHF 140 million`: LCB_95 = `+269.83 bps/yr >= 200.0`; `CHF 235 million`: `+135.89 < 200.0`; `CHF 285 million`: `+53.67 < 200.0`; `CHF 340 million`: `-45.15 < 200.0`), **NO** under every defensible combination of unpinned forks (see `unpinned_forks`).
- **determinism:** `not_pinned`
- **giveaways:** `NONE` (full sweep of all 17 files including unzipped `.docx`/`.xlsx` XML found no leaked recommendation or decisive output figures; numeric substring hits in large execution CSVs are incidental digits inside transaction prices/notionals).
- **randomness / seeds:** `N/A` (all steps are closed-form arithmetic, OLS/WLS, or discrete quadrature; zero stochastic steps).
- **Client Policy Checks (Rules 8, 9, 10):**
  - **2026-12-13 Anti-Template Closeout (Rule 8):** `PASS` (no `F1/F2/F3`, drop-one lattice, Cartesian method grid, or `0/N flips` in `submission.md`).
  - **2026-12-17 Zero Planted Model-Selection Contests (Rule 9):** `PASS` (no holdout RMSE/MAPE/Brier/deviance/BIC/CV contest prescribed in any shipped document or Step-by-Step).
  - **2026-12-17 Mixed Step Kinds & Real-World Mirroring (Rule 10):** `MIXED_STEP_KINDS PASS` (`reconciliation_or_entity_linkage` + `attribution_or_causal_analysis` + `model_or_estimator_choice`, 8 file formats, zero Gen-1 cleaning quartet or Gen-2 Layer-1 wrapper); **`REAL_WORLD_MIRRORING FAIL`** (four concrete operational contradictions and synthetic-generation artifacts in `inputs/`, detailed below).

---

## Part A: Solution Correctness & Mismatches

### 1. Headline & Supplementary Deciding Figures (All 8 Reproduce)

| Item | Author Value (Band) | Independent Derivation | Status |
|---|---|---|---|
| Main call | Authorize CHF 140 million | Authorize CHF 140 million (`+269.84` vs `+135.89` at 235M) | AGREE (under author's Step 2 wave formula) |
| Custodian headline active return | 783.28 bps/yr | `783.2821` bps/yr (`mean(daily) * 252`) | AGREE |
| Step 1: Standalone pilot gross active return | 668.83 bps/yr (`648.77-688.90`) | `668.8350` (`blk_avg`) / `668.8310` (`day_ref`) bps/yr | AGREE |
| Step 1: Total stripped omnibus cross-subsidy | 114.45 bps/yr (`111.02-123.41`) | `114.4471` (`37.3773` fill + `77.0698` borrow; CHF `4.3055M` vs `1.5474M`, `0.0000%` billing error, `1.82e-11` share closure error across 60 months) | AGREE |
| Step 2: Incremental scale-up drag (CHF 140M) | 67.22 bps/yr (`63.61-69.24`) | `67.22` bps/yr (`beta=0.58`, no-intercept, linear in `concurrent_sector_waves`) | AGREE (conditional on unpinned wave fork) |
| Step 2: Incremental scale-up drag (CHF 235M) | 201.16 bps/yr (`188.64-208.00`) | `201.16` bps/yr (same specification) | AGREE (conditional on unpinned wave fork) |
| Step 2: Incremental scale-up drag (CHF 285M) | 283.38 bps/yr (unbanded in Combine) | `283.38` bps/yr | AGREE (conditional on unpinned wave fork) |
| Step 2: Incremental scale-up drag (CHF 340M) | 382.20 bps/yr (`350.51-397.87`) | `382.20` bps/yr | AGREE (conditional on unpinned wave fork) |
| Step 3: Forward FY2027 physical dispersion | 29.79% (`28.31%-30.68%`) | `29.7885%` (CBOE midpoint-dK MFIV, pooled VRP `(1.7168, 1.0667)` on uncentered monthly avg realized variance) | AGREE (method mislabeled trapezoidal) |
| Step 3: Forward FY2027 95% LCB half-width | 331.78 bps/yr (`314.53-341.73`) | `331.78` bps/yr (`TE reg int=-0.001989, slope=0.158086`, `sig=4.51%`, `z=1.6448536/sqrt(5)`) | AGREE |

### 2. Mismatches & Internal Contradictions (`mismatches`)

1. **Direct internal contradiction in `submission.md` (Step 2.3 vs Alternatives Wrong Approach 2):**
   - Step 2.3 states unadjusted pooled total-peer regression yields **`163.79 / 487.44 / 921.36 bps/yr`** (`0.7062` bias). Our code reproduces `163.79 / 487.44 / 921.36` **exactly** at `beta = 0.50` (`c_peer = 1.0721`, actual bias vs `0.4453` is **`0.6268`**, not `0.7062`).
   - Alternatives Wrong Approach 2 cites the exact same regression and `0.7062` bias but reports **`181.93 bps/yr`** for CHF 140M drag (off by `18.14 bps/yr` from Step 2.3; neither `beta=0.50` (`163.79`), `beta=0.58` (`177.83`), nor `beta=0.60` (`181.00`) equals `181.93`).
2. **Step 3.1 misstates Breeden-Litzenberger integration rule:**
   - Step 3.1 claims `"trapezoidal integration"` and quotes `20.02% / 20.53%`, `34.58% / 24.83%`, `29.79%`, and `331.78 bps/yr`.
   - True trapezoidal integration (`np.trapezoid`, half-step at endpoints) yields **`19.86% / 20.34%`**, **`33.89% / 24.52%`**, **`29.25%`**, and **`325.54 bps/yr`**. The author's reported values come from **CBOE midpoint-$\Delta K$ integration** (full step `K[1]-K[0]` and `K[-1]-K[-2]` at both endpoints) with RMS historical volatility (`sqrt(mean(var))`; arithmetic mean vols are `20.44%` and `24.63%`).
3. **Step 1 Alternatives Valid Route 1 misnomer:**
   - Calls `659.87 / 123.41 bps/yr` `"Target-weighted FIFO post-release fill allocation"`, whereas `659.87 / 123.41` is **target-weighted pro-rata** (true legacy-first chronological FIFO gives `645.63 / 137.66 bps/yr`, outside both Step 1 bands).
4. **Step 2.2 profile grid omission:**
   - Claims profile OLS over `0.48 to 0.64` selects `beta = 0.58`. Without an intercept, on a `0.01` grid **`beta = 0.59`** has strictly lower SSE (`6,671,965.7` vs `6,672,329.8` at `0.58`), giving `67.52 / 202.97 / 386.96 bps/yr` (in band); `0.58` wins only on a `0.02` grid (`0.48, 0.50, ..., 0.64`) or with a free intercept (`SSE = 6,670,538.7`).
5. **Step 2.3 placebo, markout, and single-stock AC figures do not match stated procedures:**
   - **Afternoon placebo (`0.0132`):** Regressing the Step 2.2 causal model's own residuals on afternoon legacy flow (`13:30-16:30`) yields **`-0.0065`** (`t = -0.42`), not `0.0132`. The exact `0.0132` comes from regressing the **single-stock AC** residual on afternoon legacy flow.
   - **Five-day post-trade sector markouts (`2.03 bps` vs `74.50 bps`):** Direct `t+1..t+5` equal-weighted sector markouts from `market_daily_bars_2022_2026.parquet` give **`-2.72 bps`** (Legacy) vs **`+54.93 bps`** (Alpine) (notional-weighted: `-4.71` vs `+86.04`; `|adv|^0.58`-weighted: `-2.81` vs `+74.69`; `t..t+4` equal-weighted: `+6.88` vs `+42.32`). While qualitatively confirming informed Alpine drift vs uninformed Legacy cash flows, neither `2.03` nor `74.50` reproduces under standard markout definitions.
   - **Hurried single-stock AC (`13.76 / 31.47 / 46.99` and `0.4155`):** At `beta=0.50` (no intercept), single-stock AC yields `13.91 / 32.15 / 48.37` (unmodeled exogenous slope `0.3603`); at `beta=0.47` with intercept it yields `13.70 / 31.40 / 46.93`; `0.4154` occurs only at `beta=0.56` (`12.95 / 30.47 / 46.46`).
6. **Step 2 Alternatives Valid Route 4 (`204.70` Sector FE, `208.00` WLS):**
   - Both figures reproduce **only** at fixed `beta = 0.60` (`204.70` and `208.00`, `340M = 397.87`), whereas profile-fitted `beta = 0.58` gives `201.08` (Sector FE) and `204.45` (WLS).
7. **Step 3 Alternatives Valid Route 6 (`330.53 bps/yr`) & Step 3.3 / Wrong Approach figures:**
   - **Standalone TE regression:** Recomputing monthly active TE on standalone reconciled daily returns (`headline - fill_sub - borrow_sub`) yields **`331.77 bps/yr`** (`0.01 bps` from `331.78`), not `330.53 bps/yr`.
   - **Flat index IV half-width (`176.11 bps/yr`):** Applying the TE-dispersion regression at `15.93%` yields **`170.62 bps/yr`** (and `175.32 * 20.02 / 20.53 = 170.98 bps/yr`; `176.11 > 175.32` even though Dec 2026 index IV `20.02%` is below its `20.53%` historical mean).
   - **Wrong Approach 2 (`542.87` alpha, `58.00%` billing mismatch, `435.74` raw const MFIV):** Charging worst post-release fills (`65.37 bps/yr`) plus p88 external SLB rates gives `573.31` (p88 all = `890.1 bps`, `3.81%` omnibus mismatch) or `505.31` (p88 SPECIAL = `1213.9 bps`, `39.51%` mismatch). Using unnetted raw constituent MFIV (`34.58%`) gives **`387.49 bps/yr`** (mean option IV `38.50%` gives `433.11 bps/yr`), not `435.74`.
   - **12-month historical calibration biases:** Asymmetric VRP `0.19%` reproduces exactly (`|mean(pred - realized)| = 0.19%`); symmetric VRP yields `8.08%` (author `8.39%`); raw constituent MFIV yields `6.93%` (author `9.73%`); flat index IV yields `0.09%` mean bias / `10.58%` MAPE (author `10.60%`).

---

## Part B: Determinism, Unpinned Forks, & Margin

### 1. Unpinned Forks (`unpinned_forks`)

1. **UNPINNED FORK #1 (CRITICAL, CALL-FLIPPING & BAND-BREAKING): Aggregation of `concurrent_sector_waves` inside vs outside the Step 2 power law (`NO PIN FOUND`).**
   - `ic_mandate_review_fy2027.docx` Section 3 states only: *"Under the FY2027 blueprint, per-order and per-wave ADV participation scale linearly with AUM (Q / 84.0M), and the expected count of concurrent same-sector rebalance waves per order is filed as concurrent_sector_waves in the tier parameters schedule."*
   - It never specifies whether `concurrent_sector_waves` ($\lambda(Q)$, rising from `0.35` at CHF 84M to `1.54` at CHF 235M and `2.29` at CHF 340M) multiplies **linearly outside** the power law ($\lambda(Q) \cdot c_{\text{peer}} \sigma (m p_0)^\beta$) or aggregates concurrent same-sector volume **inside** the concave power law ($c_{\text{peer}} \sigma (\lambda(Q) m p_0)^\beta$ or discrete $E[N^\beta] c_{\text{peer}} \sigma (m p_0)^\beta$).
   - Under standard concave market-impact theory (Bouchaud / Almgren-Chriss), simultaneous peer flow in the same `09:00-12:00` window is aggregated before applying $(\cdot)^\beta$ so splitting 1 wave of size $2V$ into 2 concurrent waves of size $V$ does not artificially increase impact by $2 / 2^{0.58} = 1.338\times$.
   - **Computed impact:**
     - Concave pooled waves `(nw * m * p0)^0.58`: CHF 140M = **`59.66`** (band `63.61-69.24`), CHF 235M = **`155.15`** (band `188.64-208.00`), CHF 340M = **`262.53`** (band `350.51-397.87`). Breaks ALL THREE Step 2 bands by `4.0 / 33.5 / 88.0 bps/yr`, cuts the CHF 235M margin to `18.1 bps`, and **flips the main recommendation to `Authorize CHF 235 million` (`LCB_235M = +201.56 bps/yr >= 200.0`)** when paired with Valid Route 2 (geometric daily return annualization `688.49 bps/yr`, which the author's own Alternatives box admits as valid).
     - Exact discrete 2-point $E[N^{0.58}]$ (avoids Jensen bias at $\lambda=0.35$ while preserving concavity for $N \in \{1,2,3\}$): CHF 140M = `67.22`, CHF 235M = **`166.49`** (out of band by `22.2 bps`), CHF 340M = **`274.93`** (out of band by `75.6 bps`).
     - Poisson($\lambda$) $E[N^{0.58}]$: CHF 140M = **`55.61`**, CHF 235M = **`150.21`**, CHF 340M = **`258.60`** (breaks all three bands by `8.0 / 38.4 / 91.9 bps/yr`; reaches `LCB_235M = +199.56` with golden Step 1 + trimmed-wing CBOE MFIV, and **`+206.50` -> flips to CHF 235M** with geometric annualization).
2. **UNPINNED FORK #2 (BAND-BREAKING, CALL HOLDS): Post-release omnibus fill tie-breaking (`NO PIN FOUND` in shipped documents).**
   - `ic_mandate_review_fy2027.docx` rules out pre-release fills (`ALPINE_SYS cannot receive execution fills transacted before its own order-management release timestamp`) but never pins how post-release slices split between Alpine and Legacy.
   - Standard institutional pro-rata rules (remaining-open pro-rata `668.83 / 114.45`; target-weighted pro-rata `659.88 / 123.40`; equal-weighted post-release slices `668.82 / 114.46`) all sit inside Step 1's bands and hold CHF 140M. However, strict chronological price-time FIFO (`legacy_first_FIFO`, since Legacy entered at `09:00` before Alpine's `11:30-14:00` release) yields `645.63 bps/yr` alpha and `137.66 bps/yr` subsidy (outside both Step 1 bands, though call stays CHF 140M: `LCB_140M = +246.63`, `LCB_235M = +112.69`). The author's own Alternatives box further invites confusion by mislabeling target-weighted pro-rata as `"Target-weighted FIFO"`.
3. **MINOR BAND EDGE (CALL HOLDS): Trimmed-wing pure trapezoidal MFIV (`Step 3`).**
   - Dropping the outermost strike pair (13 interior strikes) under true trapezoidal integration yields `28.10%` dispersion and `312.15 bps/yr` half-width, just outside Step 3's lower bands (`28.31%` and `314.53`), while keeping the call firmly at CHF 140M (`LCB_140M = +289.46`, `LCB_235M = +155.52`). All other MFIV and VRP variants (all-15 pure trapezoidal, Simpson, trimmed-wing CBOE, 12m/6m/3m alone, median VRP, affine OLS, log OLS, active-listed-only bars, standalone TE) land inside Step 3's bands and hold CHF 140M.

### 2. Prompt-Instruction Replay & Population as Named (Part B Step 6 & Rule 4)

- `"expand ... to CHF 140 million, CHF 235 million, CHF 285 million, or CHF 340 million for FY2027, or hold at CHF 84 million"`: Followed literally (`5` discrete choices).
- `"largest tier whose 95% lower confidence bound on annualized net active return clears 200 basis points"`: Followed literally via `ic_mandate_review_fy2027.docx` (`LCB_95(Q) = Alpha_standalone - DeltaC_scale(Q) - H_95 >= 200.0`). Even two-sided `z = 1.96` (`H_95 = 395.34`) still keeps CHF 140M above 200 (`+206.28`) and CHF 235M below (`+72.33`).
- **Active-listed population check:** Excluding the 54 delisted stocks (`is_active_listed == False` on `2026-12-31`) from `Planned_Orders_FY2027` (`66.79 / 199.89 / 379.81`) and filtering `is_active_listed == True` in `market_daily_bars_2022_2026.parquet` (`29.75% / 331.19`) both stay inside band and hold CHF 140M.

### 3. Complete Fork Battery (28 Distinct Code-Run Rows + Extreme Corners & Strongest Rival)

*Bands under test: Alpha `[648.77, 688.90]`, Subsidy `[111.02, 123.41]`, C140 `[63.61, 69.24]`, C235 `[188.64, 208.00]`, C340 `[350.51, 397.87]`, Disp `[28.31%, 30.68%]`, H95 `[314.53, 341.73]`.*

| # | Fork / Alternative | Source | Key Figure(s) | LCB_140M / LCB_235M | Call | Leaves Band? | Flips Call? | Pin Status |
|---|---|---|---|---|---|---|---|---|
| 0 | Golden Baseline (author formulas) | Author | A=668.83, Sub=114.45; C=67.22/201.16/382.20; D=29.79%, H=331.78 | +269.84 / +135.89 | CHF 140M | No | No | Baseline |
| 1 | S1: ACT/365 borrow accrual (`1/365`) | Box valid #2 | A=669.89, Sub=113.39 | +270.89 / +136.95 | CHF 140M | No | No | Pinned (`pb_master_fee_schedule.txt` ACT/360; 1.37% billing err) |
| 2 | S1: Calendar-day ACT/360 (wknd=3d on Fri) | Choice point | A=635.67, Sub=147.62 | +236.67 / +102.73 | CHF 140M | Yes (A, Sub) | No | **FORCED/PINNED** by `pb_omnibus_borrow_billing.tsv` (41.68% billing closure err vs 0.0000% for `1/360` per trading day) |
| 3 | S1: Geometric active annualization | Box valid #2 | A=688.49, Sub=114.45 | +289.49 / +155.55 | CHF 140M | No | No | Stated arithmetic in `ic_mandate_review_fy2027.docx` (`mean * 252`); admitted by box |
| 4 | S1: Target-weighted pro-rata fills | Box valid #1 | A=659.88, Sub=123.40 | +260.88 / +126.94 | CHF 140M | No | No | Valid route (admitted by band; fix "FIFO" label) |
| 5 | S1: Equal-wt post-release slices | Choice point | A=668.82, Sub=114.46 | +269.82 / +135.88 | CHF 140M | No | No | Valid route (in band) |
| 6 | S1: Legacy-first strict FIFO fills | Choice point | A=645.63, Sub=137.66 | +246.63 / +112.69 | CHF 140M | Yes (A, Sub) | No | **NO PIN FOUND** in docs (non-standard vs pro-rata, but box's "FIFO" wording invites it) |
| 7 | S1: Alpine-first strict FIFO fills | Choice point | A=692.40, Sub=90.88 | +293.40 / +159.46 | CHF 140M | Yes (A, Sub) | No | Ruled out by standard agency fair-allocation practice (Alpine released later) |
| 8 | S1: Exclude 42 corp-action dates | Choice point | A=692.01, Sub=114.44 | +293.01 / +159.07 | CHF 140M | Yes (A) | No | **STATED PIN**: `ic_mandate_review_fy2027.docx` Sec 1-2 defines all 1,264 pilot trading days |
| 9 | S2: Fixed exponent `beta=0.55` | Box valid #3 | C=66.23 / 195.57 / 367.82 | +270.82 / +141.49 | CHF 140M | No | No | Valid route (in band) |
| 10 | S2: Profile-SSE-min `beta=0.59` (step 0.01) | You / Choice | C=67.52 / 202.97 / 386.96 | +269.54 / +134.09 | CHF 140M | No | No | Valid route (in band) |
| 11 | S2: Fixed exponent `beta=0.60` | Box valid #3 | C=67.80 / 204.75 / 391.70 | +269.25 / +132.31 | CHF 140M | No | No | Valid route (in band) |
| 12 | S2: Free-intercept OLS (`beta=0.58`) | Choice point | C=67.12 / 200.90 / 381.77 | +269.94 / +136.15 | CHF 140M | No | No | Valid route (in band) |
| 13 | S2: Sector FE (`beta=0.58` / `0.60`) | Box valid #4 | C=67.18/201.08/382.07 (`0.60`: 204.70) | +269.87 / +135.98 | CHF 140M | No | No | Valid route (in band; note `0.60` needed for `204.70`) |
| 14 | S2: Inverse-var WLS `1/vol^2` (`0.58` / `0.60`) | Box valid #4 | C=68.33/204.45/388.40 (`0.60`: 208.00/397.87) | +268.72 / +132.60 | CHF 140M | No (at edge `0.60`) | No | Valid route (in band) |
| 15 | S2: 1%-trimmed robust (`beta=0.56`) | Box valid #4 | C=63.61 / 188.74 / 356.28 | +273.44 / +148.31 | CHF 140M | No | No | Valid route (in band) |
| 16 | S2: Separate exponents (`bo=0.67, bp=0.57`) | Choice point | C=66.32 / 198.81 / 377.69 | +270.73 / +138.25 | CHF 140M | No | No | Valid route (in band) |
| 17 | S2: Exclude 54 delisted stocks in BP | Data anomaly | C=66.79 / 199.89 / 379.81 | +270.26 / +137.16 | CHF 140M | No | No | Valid route (in band; pack defect noted) |
| 18 | **S2: Concave waves inside `(nw*m*p)^b`** | **You / Choice** | **C=59.66 / 155.15 / 262.53** | **+277.40 / +181.90** | **CHF 140M** | **YES (all 3: -4/-33/-88 bps)** | No alone (**YES w/ #3**) | **NO PIN FOUND (NOT_DETERMINISTIC)** |
| 19 | **S2: Discrete 2-pt `E[N^b]` waves** | **You / Choice** | **C=67.22 / 166.49 / 274.93** | **+269.84 / +170.56** | **CHF 140M** | **YES (C235, C340: -22/-76 bps)** | No alone | **NO PIN FOUND (NOT_DETERMINISTIC)** |
| 20 | **S2: Poisson(`nw`) `E[N^b]` waves** | **You / Choice** | **C=55.61 / 150.21 / 258.60** | **+281.44 / +186.84** | **CHF 140M** | **YES (all 3: -8/-38/-92 bps)** | No alone (**YES w/ #3**) | **NO PIN FOUND (NOT_DETERMINISTIC)** |
| 21 | S3: Pure trapezoidal MFIV (15 strikes) | You / Step 3.1 | D=29.25%, H=325.54 | +276.07 / +142.13 | CHF 140M | No | No | Valid route (in band; Step 3.1 mislabels CBOE as trapz) |
| 22 | S3: Simpson MFIV (15 strikes) | Box valid #5 | D=29.10%, H=323.80 | +277.82 / +143.88 | CHF 140M | No | No | Valid route (in band) |
| 23 | S3: Trimmed-wing CBOE MFIV (13 strikes) | Choice point | D=28.70%, H=319.06 | +282.55 / +148.61 | CHF 140M | No | No | Valid route (in band) |
| 24 | S3: Trimmed-wing trapz MFIV (13 strikes) | Choice point | D=28.10%, H=312.15 | +289.46 / +155.52 | CHF 140M | Yes (D -0.21%, H -2.38) | No | Minor wing-truncation edge (call holds) |
| 25 | S3: VRP horizon `12m` / `6m` / `3m` alone | Box valid #5 | D=29.98/29.68/29.73%, H=334.05/330.54/331.06 | +267.57..+271.07 / +133.63..+137.13 | CHF 140M | No | No | Valid routes (all in band) |
| 26 | S3: VRP estimator `median` / `affine` / `log` | Box valid #5 | D=29.73/29.29/29.03%, H=331.11/325.98/322.97 | +270.51..+278.64 / +136.57..+144.70 | CHF 140M | No | No | Valid routes (all in band) |
| 27 | S3: Active-listed-only bars / Standalone TE | Box #6 / Anomaly | D=29.75%/29.79%, H=331.19/331.77 | +270.43 / +136.49 | CHF 140M | No | No | Valid routes (in band) |
| 28 | S3: Two-sided 95% (`z = 1.96`) | Choice point | D=29.79%, H=395.34 | +206.28 / +72.33 | CHF 140M | Yes (H) | No | **STATED PIN**: `ic_mandate_review_fy2027.docx` Sec 3 (`1.6448536`, one-sided) |
| C1 | Corner: Box-valid max-235M (`#3 + #15 + #26 log`) | Sensitivity | A=688.49, C235=188.74, H=322.97 | +301.91 / +176.78 | CHF 140M | No | No | Safe margin (`23.2 bps`) if #18-#20 are pinned |
| C2 | **Corner: `#3 (geom)` + `#18 (inside_power)` + golden S3** | **Joint fork** | **A=688.49, C235=155.15, H=331.78** | **+297.06 / +201.56** | **CHF 235M** | **YES** | **YES (FLIPS)** | **UNPINNED FORK FLIP** |
| C3 | **Corner: `#3 (geom)` + `#20 (Poisson waves)` + golden S3** | **Joint fork** | **A=688.49, C235=150.21, H=331.78** | **+301.10 / +206.50** | **CHF 235M** | **YES** | **YES (FLIPS)** | **UNPINNED FORK FLIP** |
| R1 | **Strongest Standard Rival (all 3 shortcuts)** | Box wrong #1 | A=738.46, C=13.91/32.15/48.37, D=15.93%, H=170.62 | +553.93 / +535.69 (340M: +519.47) | CHF 340M | Yes (all) | Yes | **REFUTED BY DATA**: 87.15% borrow billing error (`pb_omnibus_borrow_billing.tsv`), unmodeled exogenous cross-impact `0.36-0.44` (`endowment_sleeve_cashflows.csv`), 10.58% 12m disp MAPE & missed +9.75 vol-pt constituent jump (`eurex_option_surface_2022_2026.parquet`) |

### 4. Margin Analysis (Part B Step 7)

- **Within the author's pinned linear-wave model (rows 0-17, 21-27, C1):** CHF 140M LCB_95 spans `+256.94 to +301.91 bps/yr` (always `>= 56.9 bps` above `200.0`), and CHF 235M LCB_95 spans `+117.83 to +176.78 bps/yr` (always `>= 23.2 bps` below `200.0`). Once Step 2's wave aggregation rule is pinned, the margin is clean and robust.
- **Without pinning Step 2's wave aggregation (rows 18-20, C2-C3):** CHF 235M LCB_95 reaches `+181.90` to `+186.84` on its own and crosses the `200.0 bps/yr` threshold (`+201.56` to `+206.50`) when combined with box-admitted geometric annualization (`688.49`), failing Part B Step 7.

---

## Real-World Mirroring & Operational Data Contradictions (2026-12-17 Audit & Part B Step 10)

Four concrete defects in `inputs/` undermine operational realism and create unnecessary data-anomaly hazards:

1. **`ALPINE_SYS` 130/30 holdings contradiction (`pb_master_fee_schedule.txt` vs `custodian_holdings_monthend.parquet` & `custodian_settled_trades_2022_2026.parquet`):** `pb_master_fee_schedule.txt` defines `ALPINE_SYS` as `130/30 active-extension`, yet `custodian_holdings_monthend.parquet` records **zero long positions**, holds a short position in **all 238 stocks** (including pre-IPO and post-acquisition-delist stocks), and fixes aggregate short market value at **literally `0.30000000` (30.000000%) of `alpine_nav_chf_m`** on every single one of the 60 month-ends. `custodian_settled_trades_2022_2026.parquet` records zero `BUY_LONG` / `SELL_LONG` trades for `ALPINE_SYS`, contradicting the 17,753 `BUY` orders in `oms_order_staging_2022_2026.csv`.
2. **`is_active_listed == False` stocks retain live weights and appear in FY2027 blueprint (`market_daily_bars_2022_2026.parquet` & `fy2027_target_rebalance_blueprint.xlsx`):** All 13,282 rows with `is_active_listed == False` (before IPO or after acquisition delisting per `corporate_actions_registry.xml`) still carry non-zero prices, returns, and `index_weight` entering `benchmark_daily_ret` (summing to `1.0` across all 238 vs `0.966-0.982` for active stocks). Worse, `Planned_Orders_FY2027` schedules **54 orders (`3.40%` of weight)** in stocks already delisted by acquisition in 2023-2026 (e.g., `CH8655835343 / KITZ`, delisted `2024-09-09`).
3. **Synthetic smooth legacy NAVs & NAV-return disconnect (`custodian_daily_nav_2022_2026.csv`):** The three legacy long-only equity sleeve NAVs drift by smooth deterministic increments (`+-0.0785 / +-0.0557 / +-0.0443` CHF M/day) disconnected from daily equity benchmark returns; `alpine_nav_chf_m` deviates up to `4.7%/day` from compounding `alpine_total_daily_ret_bps` while closing at exact `84.000000`M; and `benchmark_daily_ret_bps` exhibits zero volatility clustering (`lag-1 |r| autocorr = -0.011`).
4. **Rigid synthetic grids (`pb_omnibus_executions_2022_2026.csv` & `eurex_option_surface_2022_2026.parquet`):** All 9,350 omnibus blocks use exact 6 fixed clock slices (`09:30` to `15:45` every 75 min) and exact 3 release times (`11:30, 12:45, 14:00`); all 360 option chains use exact 15 uniform strikes with strike #8 equal to `forward_level` to `0.0` error and a flat `1.15%` CHF risk-free rate across all 60 months of 2022-2026.

---

## Fix

### 1. `input_files` (`ic_mandate_review_fy2027.docx` + data tables in `target/`)

1. **Pin Step 2 `concurrent_sector_waves` aggregation rule (WHAT pin in `ic_mandate_review_fy2027.docx`, Section 3):** Add one explicit sentence defining the FY2027 blueprint's multi-wave cost convention, e.g.:
   > *"Under the FY2027 rebalance schedule, expected same-sector peer impact per order is evaluated as the expected count of concurrent same-sector rebalance waves (`concurrent_sector_waves`) multiplied by the single-wave peer impact at per-wave participation `(Q / 84.0M) * pilot_84m_peer_wave_adv_frac`."*
   *(Alternatively, if the author prefers concave pooled-volume impact `(concurrent_sector_waves * Q / 84.0M * pilot_84m_peer_wave_adv_frac)^beta`, pin that sentence explicitly and recalibrate the tier parameters / bands accordingly so CHF 235M keeps a safe margin below 200 bps/yr.)*
2. **Pin Step 1 post-release fill allocation convention (WHAT pin in `ic_mandate_review_fy2027.docx`, Section 3):** Append to the Standalone Gross Active Return paragraph:
   > *"On co-traded omnibus blocks, fills transacted at or after ALPINE_SYS's order-management release timestamp are allocated pro-rata across active participating sleeves on a remaining-open notional basis."*
3. **Repair operational data contradictions in `target/` (real-world mirroring):**
   - Remove the 54 already-delisted stocks (`is_active_listed == False` on `2026-12-31`) from `Planned_Orders_FY2027` (renormalizing weights across actively listed names) and zero out `index_weight` (and trading/shorting) for `is_active_listed == False` dates in `market_daily_bars_2022_2026.parquet`, `custodian_holdings_monthend.parquet`, and `custodian_settled_trades_2022_2026.parquet`.
   - Either include `ALPINE_SYS`'s 130% long leg in `custodian_holdings_monthend.parquet` and `custodian_settled_trades_2022_2026.parquet` (with realistic day-to-day short gross exposure variation rather than exact `0.30000000` at every month-end) or explicitly label the file as the PB short-book / stock-loan ledger (with realistic gross short fluctuation).
   - Give legacy sleeve NAVs realistic equity-market co-movement with `benchmark_daily_ret_bps`, reconcile `alpine_nav_chf_m` to compounded `alpine_total_daily_ret_bps` (plus explicit cashflows if any), and introduce realistic time-varying SNB CHF rates / GARCH volatility clustering / non-uniform intraday execution timing.

### 2. `solution` (`submission.md` answer blocks)

1. **Resolve the `163.79` vs `181.93` contradiction:** Align Step 2.3 and Alternatives Wrong Approach 2 to the exact code-reproduced pooled total-peer figures (`163.79 / 487.44 / 921.36 bps/yr`, confounding bias `0.6268` at `beta=0.50`, or `177.83 / 548.64 / 1065.35` with bias `0.9073` at `beta=0.58`) and recompute the Wrong Approach 2 LCB_95 consistently.
2. **Fix Step 3.1 integration wording:** Replace `"trapezoidal integration"` with `"discrete CBOE midpoint-delta-K Breeden-Litzenberger quadrature"` (and state RMS historical MFIV `20.53% / 24.83%`), noting pure trapezoidal (`29.25% / 325.54`) as a valid route inside the band.
3. **Fix Step 1 Alternatives Valid Route 1 label:** Rename `"Target-weighted FIFO"` to `"Target-weighted pro-rata"` (`659.87 / 123.41 bps/yr`).
4. **Fix Step 2.2 grid & recompute every diagnostic / shortcut / alternative figure verbatim from the rebuilt `target/`:**
   - State the `0.02` exponent grid (or free-intercept OLS) if keeping `beta = 0.58`, or use the exact SSE minimum `beta = 0.59`.
   - Replace unreproducible prose diagnostics with exact recomputed values from `target/`: afternoon placebo on causal residuals (`-0.0065`, not `0.0132`), 5-day post-trade sector markouts (`-2.72 bps` Legacy vs `+54.93 bps` Alpine equal-weighted `t+1..t+5`), exact single-stock AC figures (`13.91 / 32.15 / 48.37` at `beta=0.50`), Sector FE and WLS at profile-fitted `beta` (`201.08` and `204.45`, or specify `beta=0.60`), standalone TE regression (`331.77`, not `330.53`), Flat IV half-width (`170.62`, not `176.11`), exact 12m calibration biases, and exact Wrong Approach 2 figures (`573.31` or `505.31` alpha, `387.49` unnetted raw constituent MFIV).

### 3. `prompt` (`prompt.txt`)

- `none` required (the prompt is clean, concise, method-silent, and literally aligned with the governing memo).
