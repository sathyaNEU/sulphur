# Clean-Room Pre-Platform Holistic Audit v6 — Determinism Mode (`ag_task1`, Pass 2)

- **Date:** 2026-12-17
- **Mode:** `determinism` (Pre-Platform Holistic Audit v6: Step 0, Part A, Part B + Gates A–E)
- **Workspace:** `/tmp/holistic-ag_task1-determinism-1ttzjlog`
- **Manifest MD5s:**
  - `prompt.txt`: `dfd8bf778f1a08dab88007ed20dacef7`
  - `target.zip`: `9e483a0839588b67e5801ea397c893a9`
  - `submission.md`: `c6e9a90405f6ab684017544d16d9fa40`
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (two minor Step-by-Step self-rebuilding wording clarifications in `submission.md` only; zero changes to `prompt.txt`, `target.zip`, graded figures, or bands)

## Audit Summary Lines
- **correctness:** `correct` (all 6 supplementary figures, all 7 tier values across Steps 1–3 and Combine, all 6 Valid Routes, both Tempting Wrong Approaches, all 3 single-layer omissions, and every hurried benchmark and historical diagnostic independently reproduce from the 12 shipped input files; two minor Rule 6 wording clarifications noted in Step-by-Step for intermediate coefficient scaling and per-side 1-lag GBDT specification)
- **figures_checked:** `64` (7 tier figures × 4 blocks = 28 core figures, 6 supplementary answers + bands, 3 single-layer omissions, 6 Valid Routes × 5 headline metrics = 30 checks, plus 17 hurried benchmarks, regression parameters, and OOS diagnostics)
- **mismatches:** `0` on graded figures, bands, and decision (`2` minor Step-by-Step self-rebuilding wording gaps under Rule 6: Step 1.2–1.3 omits the `%` / `100x` unit scaling needed to read `b0 = 46.80, b1 = 0.0091, b2 = 96.38`, though projected volatilities are 100% scale-invariant; Step 3.3 omits the "per-side" qualifier on the 1-lag GBDT hurried benchmark needed to avoid pooled `early_stopping='auto'` drift above `n = 10,000`)
- **decision_reproduces:** `true` (`BRL 250 million` CY 2027 AUM capacity ceiling; `Net_IR(BRL 250M) = 1.156 >= 1.00`, `Net_IR(BRL 300M) = 0.853 < 1.00`)
- **determinism:** `pinned` (`0` unpinned answer-changing or band-escaping forks across 40+ tested forks and strongest econometric/ML rivals)
- **unpinned_forks:** `none` (every fork that escapes a band or flips the call is ruled out either by an explicit quoted policy/release-note rule or by a decisive quantitative refutation on the shipped historical data)
- **giveaways:** `none` (no input file states `BRL 250M` as the ceiling or contains any decisive computed output, deliverable copy, or solution script)

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** Final recommendation, Supplementary Answers, Step-by-Step Solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 Valid Routes, 2 Tempting Wrong Approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** **PASS.** All 12 shipped input files belong to Pinheiros Asset Management S.A. / Pinheiros IBrX-Alpha Master FIM CY 2027 capacity planning (`Mandate_Capacity_Policy_2027.pdf`, `B3_PUMA_OMS_Release_Note_2024.pdf`, `pinheiros_2027_capacity_plan.xlsx`, `pinheiros_mandate_backtest_2022_2026.db`, `cvm_peer_fund_disclosures_2022_2026.ndjson`, `b3_macro_di1_ibov_2022_2026.tsv`, `b3_btc_securities_lending_2023_2026.tsv`, `b3_institutional_fills_2023_2026.csv`, `b3_intraday_resting_book_2022_2026.csv`, `b3_trading_calendar_2022_2027.csv`, plus the two explicitly out-of-scope distractors `Tesouro_Direto_Yield_Bulletin_2026.pdf` and `b3_fii_dividend_calendar_2026.xlsx`).

---

## Part A: Solution Correctness & Gate A

### A.1–A.4 Independent Derivation vs Author Values (Derive, Then Compare)

All figures were independently derived in `work/derive_independent.py` and `work/verify_all_claims.py` directly from the 12 shipped inputs before comparing against the author's written blocks.

| Deciding Item / Tier | Derived Value | Author Value | Band (if graded) | Status |
|---|---:|---:|---|---|
| **Main Recommendation: CY 2027 Ceiling `K*`** | **BRL 250M** | **BRL 250M** | Exact | **Agree** |
| **Combine: Net IR (`BRL 100M`)** | `1.6141` (`NA 1194.13`) | `1.614` (`1194.1`) | — | **Agree** |
| **Combine: Net IR (`BRL 150M`)** | `1.6620` (`NA 1252.34`) | `1.662` (`1252.3`) | — | **Agree** |
| **Combine: Net IR (`BRL 200M`)** | `1.6168` (`NA 1277.32`) | `1.617` (`1277.3`) | — | **Agree** |
| **Combine: Net IR (`BRL 250M`, binding pass)** | **`1.1559`** (`NA 1230.90`) | **`1.156`** (`1230.9`) | `>= 1.00` | **Agree** |
| **Combine: Net IR (`BRL 300M`, binding fail)** | **`0.8525`** (`NA 920.55`) | **`0.853`** (`920.6`) | `< 1.00` | **Agree** |
| **Combine: Net IR (`BRL 350M`)** | `0.7155` (`NA 790.54`) | `0.715` | — | **Agree** |
| **Combine: Net IR (`BRL 400M`)** | `0.4740` (`NA 529.12`) | `0.474` | — | **Agree** |
| **Step 1 Active Vol: `BRL 100M / 150M / 200M`** | `739.83 / 753.53 / 790.01` | `739.8 / 753.5 / 790.0` | — | **Agree** |
| **Step 1 Active Vol: `BRL 250M / 300M`** | `1064.85 / 1079.82` | `1064.8 / 1079.8` | — | **Agree** |
| **Q1a: Step 1 Active Vol (`BRL 350M`, bps/yr)** | **`1104.93`** | **`1104.9`** | `1071.5–1138.1` | **Agree** |
| **Q1b: Step 1 Active Vol (`BRL 400M`, bps/yr)** | **`1116.23`** | **`1116.2`** | `1082.0–1149.7` | **Agree** |
| **Step 2 Markout Drag: `BRL 100M / 150M / 200M`** | `205.87 / 214.33 / 222.68` | `205.9 / 214.3 / 222.7` | — | **Agree** |
| **Q2a: Step 2 Markout Drag (`BRL 250M`, bps/yr)** | **`231.87`** | **`231.9`** | `224.9–238.8` | **Agree** |
| **Step 2 Markout Drag: `BRL 300M / 350M`** | `261.99 / 435.11` | `262.0 / 435.1` | — | **Agree** |
| **Q2b: Step 2 Markout Drag (`BRL 400M`, bps/yr)** | **`593.90`** | **`593.9`** | `576.1–611.7` | **Agree** |
| **Step 3 Unfilled Drag: `BRL 100M / 150M / 200M / 250M`** | `0.00 / 0.00 / 0.01 / 57.23` | `0.0 / 0.0 / 0.0 / 57.2` | — | **Agree** |
| **Q3a: Step 3 Unfilled Drag (`BRL 300M`, bps/yr)** | **`350.79`** | **`350.8`** | `340.2–361.3` | **Agree** |
| **Step 3 Unfilled Drag: `BRL 350M`** | `317.21` | `317.2` | — | **Agree** |
| **Q3b: Step 3 Unfilled Drag (`BRL 400M`, bps/yr)** | **`426.98`** | **`427.0`** | `414.2–439.8` | **Agree** |

### A.5–A.6 Internal Consistency, Valid Routes, Wrong Approaches, Hurried Benchmarks & Diagnostics

- **Completeness & Consistency:** Every asked figure and question has a value; all figures match verbatim across Final Recommendation, Supplementary Answers, Step-by-Step, Combine, and Alternatives Box. File grains are honored (`1,243` regular daily sessions; `4,800` `FINAL_AUDITED` CVM fund-months excluding `240` `PROVISIONAL` rows; `24,000` canonical BTC stock-months across `500` equities; `32,000` institutional fills with `11,942` pre-2024-07-01 `PCT` rows scaled ×100 and `363` legacy tickers remapped; `19,888` `REGULAR` resting-book bars excluding `40` Ash Wednesday half-session bars with zero submitted volume; `140` lightly traded / newly rotated tickers with `< 50` historical fills out of `160` in every tier's execution basket).
- **Alternatives Box — All 6 Valid Routes Recomputed:**
  1. **Route 1 (Baseline):** `BRL 250M` (`NIR250 = 1.156, NIR300 = 0.853`; S1 350M `1104.9`, S2 250M `231.9`, S3 300M `350.8`) — **Exact match**, inside all bands.
  2. **Route 2 (Gamma GLM + Huber BTC + Pooled L1):** `BRL 250M` (`1.153 / 0.842`; `1112.6`, `231.6`, `355.9` vs author `356.0`, 0.1 bps L1 solver tolerance) — **Matches**, inside all bands.
  3. **Route 3 (Iterative WLS + Notional WLS + Huber Drift):** `BRL 250M` (`1.149 / 0.847`; `1112.6`, `231.4`, `350.6`) — **Exact match**, inside all bands.
  4. **Route 4 (MAD flow var + `log(L/S)` BTC + Per-side Drift):** `BRL 250M` (`1.156 / 0.853`; `1105.1`, `232.1`, `350.8`) — **Exact match**, inside all bands.
  5. **Route 5 (Winsor 5/95 flow var + `(L-S)/pool` BTC + 2023–2026 fit/replay):** `BRL 250M` (`1.154 / 0.852`; `1105.0`, `233.6`, `349.5`) — **Exact match**, inside all bands.
  6. **Route 6 (H2-2026 CVM + Q4-2026 BTC + `unfilled > 0` Drift):** `BRL 250M` (`1.156 / 0.853`; `1104.8`, `231.4`, `350.2`) — **Exact match**, inside all bands.
- **Step-by-Step Parameters, Hurried Benchmarks, Diagnostics & Wrong Approaches Recomputed:**
  - **Step 1:** D1/Pension mean flow-variance ratio `363.37x` (author `363.4x`); daily QMLE `b0 = 46.801, b1 = 0.00906, b2 = 96.382` (author `46.80, 0.0091, 96.38` — **note Rule 6 wording gap below**); rolling 2026 vol `709.78` (`709.8`); GARCH(1,1) 250d-avg `805.63` with persistence `0.9829` (`805.6`, `0.983`); unweighted CVM overlap `812.16` at 350M (`812.2`); Step 1 GBDT (`seed=42`) `842.86` at 350M and `833.49` at 400M (`842.9`); 5-quintile variance `R^2`: flow-weighted `95.68%` (`95.7%`), macro-only `11.56%` (`11.6%`), pension-only `8.55%` (`8.6%`), unweighted overlap `7.91%` (`7.9%`).
  - **Step 2:** Three-way OLS `4.183, 2.655, 0.1419, 1.6488` (author `4.18, 2.65, 0.1419, 1.649`); main-effects OLS (`rv, |slope|, slope`) `473.05` at 250M & 400M (`473.1`); all-two-way OLS `474.79` at 250M (`474.8`); raw-BTC GBDT (`seed=42`) `358.72` at 250M & `521.42` at 400M (`358.7`, `521.4`); 4-year average BTC `470.46` at 250M (`470.5`); 2026 OOS `|slope| >= 70 bps` directional parity-sign RMSE drops `86.00x` from `39.19` (`39.20`) to `0.456` (`0.46`) bps.
  - **Step 3:** Per-side L2 reservoir (`least_squares`): BUY `R_max = 6.2462, kappa = 0.4494, rho = 0.0541`, SELL `R_max = 6.1454, kappa = 0.4390, rho = 0.0531` (author `6.246, 0.4493, 0.0541` and `6.145, 0.4389, 0.0531` — negligible 5e-5 piecewise-linear optimization tolerance); drift OLS `1.499 + 0.06613 * vol + 559.53 * (U/V)` (`1.50, 0.0661, 559.5`); static unfill rate × active-bar mean drift `0.88` (`0.9`) at 300M; marginal per-bar `mean(cost/Q)` `16.54` (`16.5`) at 300M and `12.71` at 400M; per-side 1-lag GBDT (`seed=42`) `17.32` (`17.3`) at 300M and `16.62` (`16.6`) at 400M (**note Rule 6 wording gap below**); reservoir unfilled × active-bar mean drift `20.06` (`20.1`) at 300M; 2026 4-bar burst OOS daily cost RMSE drops `16.8x` from `0.00406` (per-side 1-lag GBDT, clipped `>= 0`) to `0.00024` BRL M/day (reservoir replay).
  - **Combine Omissions & Wrong Approaches:** Omitting Step 1 (rolling 2026 vol) gives `NIR(350M) = 1.114 -> BRL 350M` (exact); omitting Step 2 (flat `473.1`) gives `NIR(250M) = 0.929 -> BRL 200M` (exact); omitting Step 3 (marginal `16.5`) gives `NIR(300M) = 1.162 -> BRL 300M` (exact). Wrong Approach 1 at 400M: Reflex `NIR = 1.4994 -> 1.499`, ML `NIR = 1.2141 -> 1.214` (exact). Wrong Approach 2: unweighted CVM overlap `NIR(300M) = 1.135, NIR(350M) = 0.973 -> BRL 300M`; 4-year avg BTC `NIR(250M) = 0.932 -> BRL 200M`; unconditional mean drift `NIR(300M) = 1.159 -> BRL 300M` (all exact).

---

## Part B: Determinism & Gates B–E

### B.1–B.2 Committed Answer and Deciding Steps
- **Committed recommendation:** `BRL 250 million` CY 2027 AUM capacity ceiling (`Net_IR(250M) = 1.156 >= 1.00`, `Net_IR(300M) = 0.853 < 1.00`).
- **Deciding steps:** Three independent analytical layers jointly force `BRL 250M`: (1) CVM peer-fund flow-weighted co-ownership fragility (`Step 1`, separating `<= 200M` from `>= 250M` and rejecting `BRL 350M`), (2) B3 BTC zero-marginal three-way parity markout (`Step 2`, preventing premature cut to `BRL 200M` and rejecting `BRL 400M`), and (3) intraday resting-book reservoir depletion replay (`Step 3`, rejecting `BRL 300M`).

### B.3–B.4 Comprehensive Fork Matrix & Strongest Rivals (38 Forks Run in Code)

Bands: **S1** `350M [1071.5, 1138.1]`, `400M [1082.0, 1149.7]`; **S2** `250M [224.9, 238.8]`, `400M [576.1, 611.7]`; **S3** `300M [340.2, 361.3]`, `400M [414.2, 439.8]`.

| # | Domain / Fork | Source | Key Graded Figure(s) | In Band? | Call (`NIR250 / NIR300`) | Pin / Refutation & Class |
|---|---|---|---|---|---|---|
| 1 | **CVM vintage:** include 240 `PROVISIONAL` rows | Choice point | S1: `1104.9 / 1116.2` | Yes | `BRL 250M` (`1.156 / 0.853`) | Standard practice + `revision_seq = 2` (`FINAL_AUDITED`) supersedes `revision_seq = 1` (`PROVISIONAL`, 0 orphans); also band-invariant. |
| 2 | **B3 ticker migrations:** no remap in CVM / fills+BTC | Choice point | S1: `1113.1 / 1124.7`; S2: `231.9 / 593.9` | Yes | `BRL 250M` (`1.148 / 0.846`) | **Stated:** `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 3 ("authoritative crosswalk from legacy tickers to current canonical equity identifiers is maintained in the internal mandate research database"). |
| 3 | **PUMA OMS unit cutover:** omit pre-2024-07-01 `PCT * 100` | Choice point | S2: `149.5 / 392.9`; S3: `179.9 / 218.9` | **No** | S2: `250M`; S3: **`BRL 300M`** (`1.011`) | **Stated:** `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 1 ("must standardize all PCT-tagged entries by multiplying by 100 so every price-move observation is expressed in basis points (BPS)"). |
| 4 | **Ash Wednesday half-sessions:** include 40 half-day bars in drift OLS | Choice point | S3: `350.8 / 427.0` | Yes | `BRL 250M` (`1.156 / 0.853`) | **Stated:** `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 2 (multi-bar wave schedules suspended with zero submitted qty); also zero impact (`0.0 bps`). |
| 5 | **Non-equity files:** Tesouro Direto & FII dividend calendar | Choice point | Excluded | Yes | `BRL 250M` | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 1 ("lie outside this equity mandate and are excluded from all capacity calculations"). |
| 6 | **Annualization day count:** `248d` (CY27 REGULAR) / `249d` (CY27 ALL) / `252d` (ANBIMA) | Choice point | S1: `1100.5–1109.3`; S3: `348.0–353.6` | Yes | `BRL 250M` (`1.151–1.161 / 0.849–0.856`) | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 1 & 3 + `Policy_and_Forward_Curve` (`trading_days_2027 = 250`, official CY 2027 B3 convention); also all 3 variants stay inside every band. |
| 7 | **Step 1 estimator:** Daily OLS / Monthly OLS (global & monthly-demeaned `ddof=1`) | Choice point | S1: `1097.0–1116.0 / 1108.1–1127.5` | Yes | `BRL 250M` (`1.145–1.164 / 0.844–0.859`) | Defensible valid alternatives; all land cleanly inside both bands. |
| 8 | **Step 1 estimator:** Monthly Gamma GLM (Identity & Log link) / Log-Var OLS + smearing / Iterative WLS | Box R2, R3 + Choice point | S1: `1112.6–1117.1 / 1124.0–1134.2` | Yes | `BRL 250M` (`1.148–1.164 / 0.847–0.854`) | Defensible valid alternatives; all land cleanly inside both bands. |
| 9 | **Step 1 strongest econometric rival:** `GARCH(1,1)-X` (`h_t` with `RV^2` and `Phi_m`) | Strongest rival | S1: `1104.2 / 1115.5` | Yes | `BRL 250M` (`1.157 / 0.853`) | Agrees within `0.7 bps` of baseline (`alpha = 0.0125, beta = 0.0025`, confirming apparent `0.983` GARCH persistence is absorbed by `Phi_m`). |
| 10 | **Step 1 demeaning & RV form:** raw zero-mean `r^2`; linear `RV` instead of `RV^2` | Choice point | S1: `1106.7–1107.6 / 1117.9–1119.0` | Yes | `BRL 250M` (`1.153–1.154 / 0.851`) | Defensible valid alternatives; inside both bands. |
| 11 | **Step 1 flow-variance metric:** `ddof=0`, MAD-robust, Winsor 5/95, BRL flow variance `var(net_flow_brl_m)`, AUM-scaled GT, full `80×80` flow covariance matrix `Omega` | Box R4, R5 + Strongest rival | S1: `1092.2–1107.0 / 1103.1–1118.3` | Yes | `BRL 250M` (`1.154–1.168 / 0.851–0.862`) | Full Greenwood-Thesmar covariance matrix (`1095.4 / 1106.6`) and AUM/BRL-scaled metrics (`1092.2–1107.0`) all land cleanly inside both bands! |
| 12 | **Step 1 flow & holdings windows:** 2026-only / 2024–26 flow var; Dec-26 / Q4-26 / H2-26 / 5-yr holdings | Box R6 + Choice point | S1: `1104.5–1105.6 / 1115.8–1116.6` | Yes | `BRL 250M` (`1.155–1.156 / 0.852–0.853`) | CVM holdings are stationary (`2026 mean std = 0.000028`); all windows agree within `1.1 bps`. |
| 13 | **Step 1 forward RV:** Dec-26 (`21.65%`) / 5-yr mean (`21.22%`) vs `22.0%` benchmark | Choice point | S1: `1103.6–1104.3 / 1114.9–1115.6` | Yes | `BRL 250M` (`1.157 / 0.853–0.854`) | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 4 + `forward_ibov_rv_20d_pct = 22.0%`; also band-invariant. |
| 14 | **Step 1 ML rivals WITH `Phi_m`:** Standardized Ridge (`a=1.0`); Unstandardized Ridge (`a=1.0`) | Strongest rival | S1: `1112.1 / 1123.4` (Std); `1073.1 / 1082.9` (Raw) | Yes | `BRL 250M` (`1.148–1.186 / 0.847–0.876`) | Both land inside both bands and preserve `BRL 250M`. |
| 15 | **Step 1 tree ML rivals WITH `Phi_m`:** `GBDT(RV^2, Phi)` / `RF(RV^2, Phi)` | Strongest rival | S1: `956.8 / 948.3` (GBDT); `960.0 / 1014.6` (RF) | **No** | `BRL 250M` (`1.352–1.432 / 0.962–0.997`) | **Refuted by data (forced):** Only `6/60` historical months have `Phi_m >= Phi(350M)` (`0.7356`); 5-fold CV top-quintile variance RMSE jumps from `38.40` (OLS) to `52.69` (GBDT) and `43.62` (RF) due to leaf averaging (`min_samples_leaf=5`) truncating the upper tail. Call stays `BRL 250M`. |
| 16 | **Step 1 hurried shortcuts:** rolling 2026 vol (`709.8`), GARCH(1,1) (`805.6`), unweighted overlap (`812.2`), agg-CVM GBDT (`842.9`) | Box WA1, WA2 + Notes | S1: `709.8–842.9` | **No** | `BRL 300M / 350M / 400M` | **Refuted by data (forced):** 5-quintile variance `R^2` collapses from `95.7%` (flow-weighted fragility) to `11.6%` (macro-only), `8.6%` (pension placebo), and `7.9%` (unweighted overlap). |
| 17 | **Step 2 BTC proxy:** `(L-S)/(L+S)` vs `log(L/S)` vs `(L-S)/pool` vs `sign(L-S)` | Box R4, R5 + Choice point | S2: `231.9–235.7 / 591.6–593.9` | Yes | `BRL 250M` (`1.152–1.156 / 0.848–0.853`) | All scale-free imbalance proxies land cleanly inside both bands. |
| 18 | **Step 2 regression spec:** Full factorial OLS (all 1/2/3-way + borrow fee), Huber RLM, Notional WLS, LAD/QuantReg | Box R2, R3 + Choice point | S2: `230.5–232.4 / 593.3–594.1` | Yes | `BRL 250M` (`1.155–1.157 / 0.852–0.854`) | Defensible valid alternatives; all agree within `1.4 bps`. |
| 19 | **Step 2 fit sample window:** Post-cutover BPS only (`2024-07+`), `2025–2026`, `2026` only | Choice point | S2: `230.3–231.5 / 593.9–595.6` | Yes | `BRL 250M` (`1.156–1.157 / 0.853–0.854`) | Structural markout coefficients are stable across sub-periods; all inside bands. |
| 20 | **Step 2 BTC positioning window (stationary):** `Dec-2026` (1m), `Q4-2026` (3m), `H2-2026` (6m), `FY 2026` (12m), `H2-2025..FY26` (18m) | Box R6 + Choice point | S2: `230.4–231.9 / 593.8–594.7` | Yes | `BRL 250M` (`1.156–1.157 / 0.853–0.854`) | Monthly `corr(m_ratio, FY26)` is `+0.998` to `+0.999` for all 18 months `2025-07..2026-12`; all stationary windows land dead inside bands. |
| 21 | **Step 2 BTC positioning window (pre-reversal):** `2025–2026` (24m) / `2023–2026` (48m) | Box WA2 + Choice point | S2: `274.7 / 566.8` (24m); `470.5 / 463.3` (48m) | **No** | `24m`: `BRL 250M`; `48m`: **`BRL 200M`** (`0.932`) | **Refuted by data (forced):** Cross-sectional `m_ratio` completely reverses mid-sample (`2023-01..2024-06` corr `-0.999` vs FY26; `2024-07..2025-06` transition `-0.41 -> +0.07 -> +0.49`; `2025-07..2026-12` stationary `+0.999`). Averaging across a documented sign reversal misstates year-end 2026 positioning. |
| 22 | **Step 2 `rv_20d_pct` eval:** `forward_basket_rv_20d_pct = 22.0%` vs empirical fill mean (`23–26`: `21.86%`; `2026`: `22.22%`) vs per-ticker `23–26` vs per-ticker ratio-scaled vs global ratio-scaled vs macro-aligned OLS (`ibov_20d_rv @ 22.0%`) | Choice point (pinning list) | S2: `227.0–238.6 / 588.6–600.3` | **Yes** | `BRL 250M` (`1.150–1.161 / 0.846–0.858`) | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 4 + `Policy_and_Forward_Curve` (`forward_basket_rv_20d_pct = 22.0%`). Moreover, ALL 6 alternative RV conventions also land INSIDE both bands! |
| 23 | **Step 2 `rv_20d_pct` eval:** Per-ticker `2026`-only fill mean | Choice point (pinning list) | S2: `244.7 / 607.4` | **No** (250M) | `BRL 250M` (`1.144 / 0.842`) | **Stated + Refuted by data:** Explicitly superseded by `Mandate_Capacity_Policy_2027.pdf` Sec 4 (`forward_basket_rv_20d_pct = 22.0%`); also `74/160` basket tickers have zero 2026 fills and the rest average only 1–3 fills (severe small-sample noise). Call stays `BRL 250M`. |
| 24 | **Step 2 forward curve slope:** Dec-26 (`-87.69 bps`) / FY26 mean (`-71.9 bps`) vs `-110.0 bps` benchmark | Choice point | S2: `259.6–261.0 / 549.6–551.7` | **No** | `BRL 250M` (`1.129–1.130 / 0.831–0.832`) | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 4 ("evaluate equity volatility and rate-curve slope at the year-end forward benchmarks filed in pinheiros_2027_capacity_plan.xlsx") + `forward_di1_selic_slope_bps = -110.0`. Call stays `BRL 250M`. |
| 25 | **Step 2 strongest ML rivals:** `GBDT(rv, slope, side, m, 3w)` vs `GBDT(rv, slope, side, m)` (no 3w term) | Strongest rival | S2: `230.6 / 587.7` (w/ 3w); `245.0 / 585.3` (no 3w) | Yes (w/ 3w); No (no 3w, 250M) | `BRL 250M` (`1.144–1.157 / 0.846–0.854`) | With the 3-way term, GBDT lands inside both bands. Without it, 2026 OOS all-fill RMSE rises from `14.66` to `16.88 bps` and high-slope (`|slope| >= 70`) directional RMSE worsens **10.2×** (`4.66` vs `0.46 bps`). Call stays `BRL 250M`. |
| 26 | **Step 2 hurried shortcuts:** main-effects OLS (`473.1`), all-2-way OLS (`474.8`), raw-BTC GBDT (`358.7 / 521.4`) | Box WA1 + Notes | S2: `358.7–474.8` at 250M | **No** | `BRL 200M` (alone) / `BRL 400M` (joint) | **Refuted by data (forced):** 2026 OOS high-slope directional RMSE is `86.0×` worse (`39.20` vs `0.46 bps`; full-sample `R^2` `0.160` vs `0.913`). |
| 27 | **Step 3 reservoir pooling & loss:** Pooled L2, Per-side L1, Pooled L1, Per-side Huber, Additive `rho0 + rho1*V`, Fit on `U > 0` only | Box R2 + Choice point | S3: `350.3–355.9 / 426.3–429.1` | Yes | `BRL 250M` (`1.156–1.160 / 0.848–0.853`) | Defensible valid alternatives; all land cleanly inside both bands. |
| 28 | **Step 3 reservoir initialization:** `R_1 = R_max` (full open, omitting `kappa * V_1`) | Choice point (pinning list) | S3: `378.4 / 448.8` | **No** | `BRL 250M` (`1.199 / 0.827`) | **Refuted by data (forced):** Active-bar fill RMSE degrades **14.0×** (`0.05815` vs `0.00417 BRL M`, max `|err|` `1.667` vs `0.078 BRL M`; unfilled `R^2` drops from `0.9994` to `0.8764`). Call stays `BRL 250M`. |
| 29 | **Step 3 reservoir cap:** No `R_max` cap (`R_b = R_{b-1} - F_{b-1} + rho * V_b`) | Choice point (pinning list) | S3: `166.5 / 343.1` | **No** | **`BRL 300M`** (`1.023`) | **Refuted by data (forced):** Active-bar fill RMSE degrades **26.8×** (`0.11175` vs `0.00417 BRL M`, max `|err|` `1.877` vs `0.078 BRL M`; unfilled `R^2` collapses from `0.9994` to `0.5459`). |
| 30 | **Step 3 drift equation:** Active-bar OLS, `U > 0` OLS, Huber RLM, Per-side OLS, Quadratic `(U/V)^2` OLS | Box R3, R4, R6 + Choice point | S3: `350.2–350.8 / 426.2–427.1` | Yes | `BRL 250M` (`1.156 / 0.852–0.853`) | Defensible valid alternatives; all agree within `0.8 bps`. |
| 31 | **Step 3 replay horizon:** `2023–2026`, `2024–2026`, Post-cutover BPS (`2024-07+`), Replay `2026` only | Box R5 + Choice point | S3: `345.9–350.3 / 419.3–425.9` | Yes | `BRL 250M` (`1.156–1.158 / 0.853–0.857`) | All sub-period replay windows land cleanly inside both bands. |
| 32 | **Step 3 ML rival (drift):** `Drift GBDT(vol, U/V)` on top of reservoir `U` | Strongest rival | S3: `322.3 / 389.1` | **No** | `BRL 250M` (`1.159 / 0.879`) | **Refuted by data (forced):** Only `193/19,888` historical bars have `U > 0`; 2026 `U > 0` OOS drift RMSE is `2.828` vs `2.332 bps` OLS (top-quartile `U/V` RMSE `3.245` vs `2.182 bps`) due to `min_samples_leaf=20` truncating high `U/V` (`max = 0.315` in 2027 vs `0.253` in history). Call stays `BRL 250M`. |
| 33 | **Step 3 strongest ML rival (direct):** 10-feature Cumulative-Q Multi-lag GBDT (`cum_q, n_prev_act, q_lag1..3, cum_v, ...`) | Strongest rival | S3: `202.0 / 226.6` | **No** | `BRL 250M` (`1.091 / 0.990`) | **Refuted by data (forced):** Historical bars contain at most 4 consecutive active bars (`{1: 1281, 2: 1013, 4: 192}`, zero 5-bar/6-bar bursts), and 2026 4-bar burst OOS daily cost RMSE is **11.2× worse** (`0.00268` vs `0.00024 BRL M/day`). Even so, call stays `BRL 250M` (`0.990 < 1.00`). |
| 34 | **Step 3 hurried shortcuts:** static unfill (`0.9`), marginal per-bar (`16.5`), per-side 1-lag GBDT (`17.3 / 16.6`), mean drift (`20.1`) | Box WA1, WA2 + Notes | S3: `0.9–20.1` at 300M | **No** | `BRL 300M` / `BRL 400M` | **Refuted by data (forced):** 2026 4-bar burst OOS daily cost RMSE is `16.8×` worse (`0.00406` vs `0.00024 BRL M/day`). |
| 35 | **Combine floor inclusivity:** strict `> 1.00` vs inclusive `>= 1.00` | Choice point | Identical (`1.1559` vs `0.8525`) | Yes | `BRL 250M` | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 2 ("inclusive minimum mandate floor of 1.00"); no tier near `1.00`. |
| 36 | **Combine rounding & fee table:** 2dp-rounded Net IR; 4dp `Authorized_Tiers.fixed_fee_bps_yr` vs exact `20,000 / K` | Choice point | `1.16 / 0.85`; `1.1559 / 0.8525` | Yes | `BRL 250M` | **Stated:** `Mandate_Capacity_Policy_2027.pdf` Sec 2 ("evaluated on unrounded Net_IR(K) values"); identical outcome under both. |

### B.5 Convention Check
Every deciding rule relied on by the author is **stated** in a shipped governing document or **forced** by a verified empirical identity in the shipped data:
- **Stated:** Charter gross alpha (`1,600.0 bps/yr`), fixed fee (`BRL 2.00M/yr = 20,000 / K bps/yr`), gross turnover (`6.0x`), CY 2027 annualization (`250` sessions), inclusive `1.00` Net IR floor with monotonic ceiling rule (`all K <= K*`), non-equity exclusions (`Tesouro Direto` and `FII`), and year-end forward benchmarks (`forward_ibov_rv_20d_pct = 22.0%`, `forward_basket_rv_20d_pct = 22.0%`, `forward_di1_selic_slope_bps = -110.0 bps`) — all stated in `Mandate_Capacity_Policy_2027.pdf` and `pinheiros_2027_capacity_plan.xlsx`. Pre-July-2024 `PCT -> BPS` (`×100`), Ash Wednesday half-session suspension, and internal DB ticker crosswalk — all stated in `B3_PUMA_OMS_Release_Note_2024.pdf`.
- **Forced:** `FINAL_AUDITED` (`revision_seq = 2`) CVM vintage; flow-variance weighting (`95.7%` vs `7.9%` quintile `R^2`, `363.4×` D1/pension variance ratio); zero-marginal 3-way BTC parity (`0.46` vs `39.20 bps` OOS RMSE) with post-reversal stationary 2026 BTC positioning (`corr = +0.999` across `2025-07..2026-12` vs `-0.999` in `2023–2024H1`); capped daily-reset resting-book reservoir with `kappa * V_1` opening depth (`R^2 = 0.9994`, RMSE `0.00417` vs `0.05815` / `0.11175`) and linear excess-demand drift (`R^2 = 0.9905` on `U > 0`).
- **Unstated / Contradicted:** **None.**

### B.6 Prompt-Instruction Replay & Literal Population (Rule 4)
1. *"How much 2027 assets under management should Pinheiros Asset Management commit as the capacity ceiling for Pinheiros IBrX-Alpha Master FIM?"* — Literal solver commits to one discrete authorized CY 2027 tier (`BRL 250M`) under `Mandate_Capacity_Policy_2027.pdf`. Author matches literally.
2. *"Size the mandate's projected 2027 net risk-adjusted return across its authorized deployment tiers as of 31 December 2026 in a linked Excel workbook supporting the capacity model."* — Literal solver values all 7 authorized tiers (`BRL 100M`–`BRL 400M`) as of `2026-12-31` in a linked Excel workbook (`pinheiros_2027_capacity_model.xlsx`). Author matches literally.
3. *"Prepare a PowerPoint deck for the fund's trustees setting out the recommended ceiling and its key risk and cost drivers."* — Literal solver prepares a trustee deck (`pinheiros_2027_capacity_committee_deck.pptx`) covering the ceiling and the three risk/cost drivers. Author matches literally.
- **Literal population (Rule 4):** Pricing Pinheiros IBrX-Alpha Master FIM across all 7 authorized CY 2027 equity tiers (excluding out-of-scope Tesouro Direto and FII files per policy) reproduces the exact golden figures and `BRL 250M` ceiling.

### B.7 Margin & Simultaneous Worst-Case Robustness
- **Baseline margin:** `Net_IR(BRL 250M) = 1.156` (`+0.156` above `1.00`) vs `Net_IR(BRL 300M) = 0.853` (`-0.147` below `1.00`).
- **Single-step defensible variant range:** `Net_IR(250M)` spans `[1.145, 1.168]` (spread `0.023`; gap to `1.00` is `6.8×` the spread); `Net_IR(300M)` spans `[0.842, 0.862]` (spread `0.020`; gap to `1.00` is `7.4×` the spread).
- **Simultaneous worst-case across all 3 steps** (stacking highest defensible S1 `1075.1`, S2 `238.6`, S3 `57.7` at `250M`; lowest defensible S1 `1052.0`, S2 `256.3`, S3 `345.9` at `300M`): `Net_IR(250M) >= 1.1382` (`+0.138` above `1.00`) and `Net_IR(300M) <= 0.8851` (`-0.115` below `1.00`). Under pinned-benchmark variants alone, `250M >= 1.1410` and `300M <= 0.8680`. Margin is wide, clean, and uncontested (**PASS**).

### B.9 Reproducibility & Seeds
- **Golden pipeline:** 100% deterministic (daily Gaussian QMLE, OLS, deterministic nonlinear least squares reservoir fit, full historical replay; zero random sampling).
- **Hurried ML benchmarks (`random_state=42` stated on all three):** Re-run at seeds `42`, `7`, and `123`:
  - Step 1 agg-CVM GBDT (`350M`): `842.86 / 842.86 / 842.86` (100% invariant).
  - Step 2 raw-BTC GBDT (`250M`): `358.72 / 362.63 / 303.19` (consistently misses `224.9–238.8` band across all seeds).
  - Step 3 per-side 1-lag GBDT (`300M`): `17.32 / 17.32 / 17.32` (100% invariant since per-side `n = 9,944 <= 10,000` disables random validation early stopping).

### B.10–B.11 Data Anomalies & Giveaways
- **Data anomalies:** Zero missing values (`NaN`), zero negative/corrupt records, zero orphan `PROVISIONAL` records, exact book conservation `max |executed + unfilled - submitted| = 4.4e-16`, zero duplicate keys after `FINAL_AUDITED` filtering and ticker migration. All cleaning policies are explicitly pinned in the shipped PDFs.
- **Giveaways:** Zero giveaways in PDFs, Excel workbooks, SQLite tables, or tabular/NDJSON text fields.

### Gates A–E, Gate B Vocabulary, Rule 6 & Rule 8 Checks
- **Gate A (Correctness):** **PASS** (with 2 minor Step-by-Step wording clarifications under Rule 6 below).
- **Gate B (All decisive facts in files + vocabulary scan):** **PASS.** Every distinctive term in Final Recommendation (`Pinheiros Asset Management`, `Pinheiros IBrX-Alpha Master FIM`, `capacity ceiling`, `250/300/350/400`, `active return volatility`, `adverse-selection`, `markout`, `unfilled-order`, `opportunity drag`, `resting`, `B3`, `CVM`) matches the shipped PDFs/Excel/filenames.
- **Gate C (Uniquely forced & margin):** **PASS.**
- **Gate D (Analytical hardness, no semantic lottery):** **PASS.**
- **Gate E (Unambiguous goal, method open):** **PASS.**
- **Rule 8 (Zero template closeout in answer blocks):** **PASS.** Zero occurrences of `F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", "0/N flips", or closed-archive checklist boilerplate; plain domain reasoning throughout.
- **Rule 6 (Blocks rebuild on their own):** **2 minor `FIX_NOW` wording items** in `submission.md` Step-by-Step:
  1. **Step 1.2–1.3 (`b0 = 46.80, b1 = 0.0091, b2 = 96.38`):** Rebuilding the reported QMLE regression coefficients from the raw table columns (`active_return_bps` in bps, `net_flow_pct` in `%`, decimal `active_weight` and `holdings`) requires scaling daily returns to percentage points (`r_t = active_return_bps / 100`, variance in `%^2/yr`) and scaling signed co-ownership overlap to percentage points (`100 * w_m' theta_{f,m}`, i.e. `Phi_m = sum_f Omega_f (100 * w_m' theta_{f,m})^2 / 10`, equivalently `1000 * sum_f var(net_flow_pct) * (w_m' theta_{f,m})^2`). Without stating these units, literal raw-column evaluation yields `b0 = 468,014`, `b1 = 90.58`, and `b2 = 9.638e9` (or `963,818.6` in `%^2/yr`), even though projected volatility is 100% invariant.
  2. **Step 3.3 (1-lag GBDT hurried benchmark `17.3 / 16.6 bps/yr` and `0.00406 BRL M/day`):** Rebuilding the quoted figures requires fitting the `HistGradientBoostingRegressor` **separately per side (`BUY` and `SELL`, `n = 9,944` bars each)** with non-negative clipping on predicted bar cost. Fitting a single pooled model across all `19,888` regular bars triggers scikit-learn's `early_stopping='auto'` (`n > 10,000`), producing `21.1–29.9 bps/yr` (varying by row sort order) and `0.00442–0.00455` RMSE.

---

## Fix

- **Where:** `solution` (`submission.md` Step-by-Step only).
  - `prompt`: **none** (do not edit `prompt.txt`).
  - `input_files`: **none** (do not edit `target.zip` or any input file).
  - Graded figures & bands: **none** (all 6 supplementary answers, all 7 tier rows, and all bands remain unchanged).
- **Exact changes in `submission.md`:**
  1. In **Independent step 1**, bullet 2 & bullet 3: clarify the `%` unit scaling for the reported QMLE coefficients:
     - Bullet 2: change `Phi_m = sum_f Omega_f (w_m' theta_{f,m})^2 / 10` to `Phi_m = sum_f Omega_f (100 * w_m' theta_{f,m})^2 / 10` (with `Omega_f` in `%^2` and signed overlap in percentage points).
     - Bullet 3: change `(r_t - mean(r))^2 * 250` to `(r_t - mean(r))^2 * 250` (with `r_t = active_return_bps / 100` in `%`, annualized variance in `%^2/yr`).
  2. In **Independent step 3**, bullet 3: change `a 1-lag GBDT (HistGradientBoostingRegressor, max_iter=200, max_depth=5, random_state=42, predicting per-bar unfilled cost from ...)` to `a per-side 1-lag GBDT (HistGradientBoostingRegressor, max_iter=200, max_depth=5, random_state=42, fit separately on BUY and SELL regular bars to predict non-negative per-bar unfilled cost from ...)`.
