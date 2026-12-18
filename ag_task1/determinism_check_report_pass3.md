# Determinism Check Report (Pass 3): ag_task1

- **Audit basis:** In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B) plus house Gates A to E (`guidelines/determinism_judge_system_prompt.md`), 2026-12-18.
- **Workspace hashes (`manifest.json`):** `prompt.txt` `dfd8bf778f1a08dab88007ed20dacef7`, `target.zip` `e4ba3ed93a222884fc7a3085e2e05796`, `submission.md` `35c943cb962691b74f5f585015b0ef49` (12 input files under `inputs/`).
- **Isolation note:** Per the `determinism-judge` isolation contract and Holistic Audit v6 ("You receive the author's written answer only, not their deliverable files"), only the workspace's `audit_prompt.md`, `manifest.json`, and `inputs/` were read. The task's `golden/` deliverables (Excel workbook and PPTX deck), `golden.zip`, `generator/`, `DESIGN_NOTE.md`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, and prior reports were not accessed. Every figure below was independently derived from `inputs/` via isolated `python3 -I` scripts under `work/`.

---

## Summary Verdict and Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (strictly minor answer-block precision edits in `submission.md` for Rule 3 / Rule 6 self-rebuilding and a 0.03 bps unrounded band-edge margin on Valid Route 2; ZERO changes needed to `prompt.txt` or `target.zip`; eligible for immediate `APPROVE` once those minor wording/lower-bound polishes are applied)
- **correctness:** `correct` (all 6 graded supplementary figures, all 7 tier active volatilities, markout drags, unfilled-order drags, Net Alphas, and Net IRs, all 6 Valid Routes, all 3 single-layer omissions, and both Wrong Approaches reproduce from raw `inputs/`)
- **figures_checked:** 56 (1 main recommendation + 6 graded supplementary figures + 21 full-tier Step 1/2/3 projections + 7 tier Net IRs + 21 Valid Route, omission, and hurried-shortcut claims)
- **mismatches:** 0 on graded/deciding figures and Valid Routes (all match to 0.01 bps/yr / 0.0001 Net IR); 3 minor Rule 6 self-rebuilding specification omissions on non-graded shortcut descriptions and an unrounded 0.01-0.03 bps boundary clip on Valid Route 2 (Pooled L1)
- **decision_reproduces:** `true` (BRL 250M ceiling: Net IR 1.1456 >= 1.00 at BRL 250M and all lower tiers 1.652 / 1.703 / 1.666; drops to 0.8770 < 1.00 at BRL 300M)
- **determinism:** `pinned`
- **unpinned_forks:** 0 (0 across 46 tested code forks and strongest rivals; every answer-changing or out-of-band alternative has an explicit quoted policy/release-note pin or direct empirical data refutation)
- **giveaways:** `none` (zero leaks of the recommendation, decisive figures, or analytical methods across all 12 input files; 4 raw substring hits for `1143`, `1183`, `1.146`, `0.877` verified as unrelated portfolio weight decimals and out-of-scope FII dividends)
- **Rule 8 (zero template closeout):** `PASS` (no internal generator boilerplate such as F1/F2/F3, drop-one lattice, Cartesian method grid, or 0/N flips in the written answer blocks)
- **Gates A to E:**
  - **Gate A (Solution correct given shipped files):** `PASS`
  - **Gate B (All decisive facts and vocabulary grounded in shipped files):** `PASS`
  - **Gate C (Uniquely forced, zero unpinned forks, robust margin):** `PASS`
  - **Gate D (Analytical difficulty, not semantic ambiguity):** `PASS`
  - **Gate E (Unambiguous prompt on decision, method left open):** `PASS`

---

## Step 0: Pre-flight

1. **Answer present:** `PASS`. Final recommendation, supplementary answers (with explicit values and acceptable bands), labeled Step-by-Step solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** `PASS`. All 12 shipped files match Pinheiros Asset Management S.A., Pinheiros IBrX-Alpha Master FIM, B3 trading/OMS/BTC/resting-book feeds, CVM peer fund disclosures (2022-2026), and the CY 2027 capacity plan (`as_of_date = 2026-12-31`). The two out-of-scope files (`Tesouro_Direto_Yield_Bulletin_2026.pdf` and `b3_fii_dividend_calendar_2026.xlsx`) are explicitly named and excluded in `Mandate_Capacity_Policy_2027.pdf` Section 1.

---

## Part A: Solution Correctness (Derive, Then Compare)

### 1. Deciding and Graded Figures Table

All figures were independently derived from `inputs/` before comparing with the author's written fields.

| Item | Independent Derivation | Author Value | Stated Band | Diff | Status |
|---|---|---|---|---|---|
| **Main Recommendation** | **BRL 250M** (Net IR 1.1456; BRL 300M = 0.8770) | **BRL 250M** (1.146 / 0.877) | Exact call | 0 | AGREE |
| **Q1a: Active Vol, BRL 350M** | 1143.53 bps/yr | 1143.5 bps/yr | 1109.2 to 1177.8 | +0.03 | AGREE |
| **Q1b: Active Vol, BRL 400M** | 1183.43 bps/yr | 1183.4 bps/yr | 1147.9 to 1218.9 | +0.03 | AGREE |
| **Q2a: Adverse-Selection Drag, BRL 250M** | 228.23 bps/yr | 228.2 bps/yr | 221.4 to 235.1 | +0.03 | AGREE |
| **Q2b: Adverse-Selection Drag, BRL 400M** | 594.95 bps/yr | 595.0 bps/yr | 577.1 to 612.8 | -0.05 | AGREE |
| **Q3a: Unfilled-Order Drag, BRL 300M** | 327.32 bps/yr | 327.3 bps/yr | 311.3 to 337.1 | +0.02 | AGREE |
| **Q3b: Unfilled-Order Drag, BRL 400M** | 454.32 bps/yr | 454.3 bps/yr | 438.2 to 467.9 | +0.02 | AGREE |

### 2. Full Seven-Tier Independent Reconciliation

Using `Policy_and_Forward_Curve` (`gross_alpha_charter_bps = 1600`, `fixed_platform_fee_brl_m = 2`, `annual_turnover_mult = 12`, `trading_days_2027 = 250`, `min_net_ir_floor = 1.00`, `forward_di1_selic_slope_bps = -110`, `forward_ibov_rv_20d_pct = 22`, `forward_basket_rv_20d_pct = 22`):

| Tier | Fee (`20000/K`) | Step 1 Vol (bps/yr) | Step 2 Drag (bps/yr) | Step 3 Drag (bps/yr) | Net Alpha (bps/yr) | Net IR (Derived / Author) | Floor >= 1.00 |
|---|---|---|---|---|---|---|---|
| BRL 100M | 200.00 | 723.00 (723.0) | 205.91 (205.9) | 0.00 (0.0) | 1194.09 (1194.1) | 1.6516 / 1.652 | PASS |
| BRL 150M | 133.33 | 735.97 (736.0) | 213.22 (213.2) | 0.00 (0.0) | 1253.45 (1253.5) | 1.7031 / 1.703 | PASS |
| BRL 200M | 100.00 | 768.64 (768.6) | 218.88 (218.9) | 0.22 (0.2) | 1280.90 (1280.9) | 1.6664 / 1.666 | PASS |
| **BRL 250M** | **80.00** | **1063.99 (1064.0)** | **228.23 (228.2)** | **72.89 (72.9)** | **1218.88 (1218.9)** | **1.1456 / 1.146** | **PASS (Ceiling)** |
| BRL 300M | 66.67 | 1090.51 (1090.5) | 249.61 (249.6) | 327.32 (327.3) | 956.40 (956.4) | 0.8770 / 0.877 | FAIL |
| BRL 350M | 57.14 | 1143.53 (1143.5) | 396.21 (396.2) | 400.24 (400.2) | 746.41 | 0.6527 / 0.653 | FAIL |
| BRL 400M | 50.00 | 1183.43 (1183.4) | 594.95 (595.0) | 454.32 (454.3) | 500.73 | 0.4231 / 0.423 | FAIL |

- **Step 1 parameters reproduced:** 1243 REGULAR daily active returns, 12000 monthly portfolio weights (200 equities x 60 months), 12 ticker migrations, 4800 `FINAL_AUDITED` CVM records (excluding 240 superseded `PROVISIONAL` `revision_seq=1` duplicates; 15840 legacy ticker entries remapped). `MULTIMERCADO_D1` (20 funds) mean flow variance `50.4437` vs `PENSION_EFPC` (45 funds) `0.1388` = **363.37x** (author: `363.4x`). Unweighted overlap `sum|w'theta|` ratio = **7.214x** (author: `7.2 to 1`). Daily Gaussian QMLE exact gradient BFGS: `b0 = 36.9559`, `b1 = 0.025746`, `b2 = 219.8091` (author: `36.96, 0.0257, 219.81`).
- **Step 2 parameters reproduced:** 32000 fills, 11954 pre-2024-07-01 `PCT` rows standardized by x100, 354 migrated fill rows, 24000 BTC rows (500 equities x 48 months, 259 migrated rows). OLS (`R^2 = 0.9145`, RMSE `7.286 bps`): `const = 1.7952`, `rv_20d_pct = 1.3400`, `|slope| = 0.07105`, `three_way = 0.8295` (author: `1.80, 1.34, 0.0710, 0.830`).
- **Step 3 parameters reproduced:** 19928 resting-book rows = 19888 REGULAR (1243 sessions x 8 bars x 2 sides) + 40 `ASH_WEDNESDAY_HALF` rows (5 half-days, bars 5-8, zero submitted volume); 9960 pre-2024-07-01 `PCT` drift rows standardized by x100. Per-side L2 NLS over active bars (`Q > 0`): BUY `R_max = 3.67532, kappa = 0.44023, rho = 0.05421` (`SSE = 0.096826`), SELL `R_max = 3.53839, kappa = 0.42033, rho = 0.04984` (`SSE = 0.133824`) (author: `3.675, 0.4402, 0.0542`; `3.538, 0.4203, 0.0498`). Drift OLS on 19888 regular bars (`R^2 = 0.7870`): `1.4354 + 0.06821 * vol + 959.984 * (U/V)` (author: `1.44, 0.0682, 960.0`).
- **Wave-turnover algebraic identity reproduced:** Across all seven tiers in `Intraday_Wave_Schedules_2027`, `250 * sum(buy_wave) === 6.0 * K`, `250 * sum(sell_wave) === 6.0 * K`, and `250 * sum(buy_wave + sell_wave) === 12.0 * K` to `1e-12`. Consequently, direct 250-session annualization and `12.0x` turnover-normalized wave scaling differ by **`0.000000000000 bps/yr`** on every tier (zero fork).

### 3. Verification of Valid Routes 1-6, Combine Omissions, and Hurried Shortcuts (Rule 3 & Rule 6)

| Claim in Written Answer | Independently Reproduced Value | Author Value | Status / Rule 6 Note |
|---|---|---|---|
| Valid Route 1 (Golden) | Ceil 250M; IR 1.146 / 0.877; v350 1143.5, c2_250 228.2, c3_300 327.3 | Exact match | PASS |
| Valid Route 2 (Gamma GLM + Huber + Pooled L1) | Ceil 250M; IR 1.161 / 0.891; v350 1144.0, c2_250 228.2, c3_300 **311.289**, c3_400 **438.172** | IR 1.161 / 0.891; v350 1144.0, c2_250 228.2, c3_300 311.3 | **MINOR FIX_NOW:** Rounds to 311.3 / 438.2, but sits 0.011 / 0.028 bps below stated lower bounds unrounded |
| Valid Route 3 (Monthly iter WLS + WLS + Huber drift) | Ceil 250M; IR 1.145 / 0.877; v350 1144.0, c2_250 228.3, c3_300 327.4 | Exact match | PASS (using equal-day monthly weight `1/v^2`) |
| Valid Route 4 (MAD flow + `log(L/S)` + per-side drift) | Ceil 250M; IR 1.144 / 0.876; v350 1145.3, c2_250 228.7, c3_300 327.3 | Exact match | PASS |
| Valid Route 5 (Winsorized + pool BTC + 2023-26 refit+replay) | Ceil 250M; IR 1.144 / 0.877; v350 1144.2, c2_250 230.1, c3_300 324.8 | Exact match | PASS (note: refitting+replaying 2023-26 gives 324.8; replay-only gives 327.7) |
| Valid Route 6 (H2-26 CVM + Q4-26 BTC + clipped drift) | Ceil 250M; IR 1.146 / 0.878; v350 1143.8, c2_250 227.2, c3_300 327.3 | Exact match | PASS |
| Step 1 shortcuts: rolling 2026 / unweighted / 5-yr avg / GBDT | 696.70 / 854.88 / 777.99 / 670.00 bps/yr | 696.7 / 854.9 / 778.0 / 670.0 | PASS |
| Step 1 shortcut: GARCH(1,1) `814.6 bps/yr (persistence 0.985)` | 250-day avg forecast with `alpha+beta <= 0.985` cap = **814.6**; unconstrained MLE = **822.5** (pers 0.9888) | 814.6 (pers 0.985) | **MINOR FIX_NOW (Rule 6):** Must note 250-day horizon cap at `0.985`, or cite unconstrained `822.5 (pers 0.989)` |
| Step 1 quintile R^2 (flow / macro / pension / unw) | 97.75% / 18.32% / 18.72% / 18.59% (monthly OLS SSE-based) | 97.7% / 18.3% / 18.7% / 18.6% | PASS |
| Step 2 shortcuts: main OLS / 2-way / raw GBDT / 4-yr BTC | 473.44 & 474.27 / 464.71 / 359.02 & 525.71 / 430.05 bps/yr | 473.4 & 474.3 / 464.7 / 359.0 & 525.7 / 430.0 | PASS |
| Step 2 OOS `|slope|>=70` directional RMSE | 22.7067 -> 0.0722 bps (314.6x, 2-bucket sign) | 22.71 -> 0.07 bps (314.6x) | PASS |
| Step 2 wording: `"140 newly rotated tickers per tier"` | All 140 `EQ361-EQ500` tickers are in every tier; 132 have sparse fills (677/32000 = 2.1%, mean 4.8 fills) and 8 have 0 fills | `"140 newly rotated tickers per tier"` | **MINOR POLISH (Rule 6):** Clarify sparsely traded `EQ361-EQ500` (2.1% of fills, 8 unseen) |
| Step 3 shortcuts: static / marginal per-bar / 1-lag GBDT | 0.37 / 8.21 / 41.99 & 44.69 bps/yr | 0.4 / 8.2 / 42.0 & 44.7 | PASS |
| Step 3 shortcut: reservoir + unconditional mean drift | Per-side active-bar (`Q>0`) mean drift = **12.17 -> 12.2** (all-regular-bar mean drift = 10.04) | 12.2 bps/yr | **MINOR FIX_NOW (Rule 6):** Specify "active-bar mean drift" rather than "unconditional mean drift" |
| Step 3 OOS 2026 4-bar burst RMSE | 0.00242 vs 0.00019 BRL M/day (12.54x, OOS per `(day, side)`, `n=82`; per-day `n=77` = 0.00247 vs 0.00020) | 0.00242 vs 0.00019 (12.5x) | PASS (minor clarity: state per side-session `n=82`) |
| Combine single-layer omissions (S1 / S2 / S3) | S1 -> 350M (1.071); S2 -> 200M (0.915); S3 -> 300M (1.170) | 1.071 / 0.915 / 1.170 | PASS |
| Wrong Approach #1 (Reflex / ML BRL 400M Net IR) | 1.5355 (1.535) / 1.441 (Ceil 400M) | 1.535 / 1.441 (Ceil 400M) | PASS |
| Wrong Approach #2 (unw CVM / 5yr CVM / 4yr BTC / mean drift / det `E[V]`) | Ceil 300M / 300M / 200M / 300M / 250M (`9.9, 299.1, 393.3`; IR `1.205 / 0.903`) | Exact match on all 5 ceilings and figures | PASS |

---

## Part B: Determinism

### 1. Committed Answer and Deciding Steps

- **Committed call:** CY 2027 AUM capacity ceiling = **BRL 250M** (`Net_IR(250M) = 1.146 >= 1.00`, `Net_IR(300M) = 0.877 < 1.00`).
- **Three independent deciding steps:**
  1. **Step 1 (Active Volatility):** Flow-variance-weighted Greenwood-Thesmar co-ownership fragility (`MULTIMERCADO_D1` vs `PENSION_EFPC`) evaluated on stationary FY 2026 CVM holdings. Omitting it lifts BRL 350M above 1.00 (`1.071`), flipping the ceiling to BRL 350M.
  2. **Step 2 (Adverse-Selection Drag):** Scale-free B3 BTC securities-lending three-way parity (`m * side * slope`) evaluated on stationary FY 2026 BTC balances at pinned forward benchmarks (`22.0%`, `-110.0 bps`, `12.0x`). Omitting it pulls BRL 250M below 1.00 (`0.915`), cutting the ceiling prematurely to BRL 200M.
  3. **Step 3 (Unfilled-Order Drag):** Daily-reset resting-book liquidity reservoir (`R_max, kappa, rho`) coupled with convex excess-demand drift, replayed empirically across historical `(V, vol)` paths over 250 sessions. Omitting it lifts BRL 300M above 1.00 (`1.170`), over-allocating to BRL 300M.

### 2. Historical Regime Pin Evidence (CVM Peer Rotation & BTC Sign Reversal)

Independent time-series forensics on `inputs/` verify that multi-year holdings/BTC averaging is objectively contradicted by the data, while every current-regime as-of-31-Dec-2026 window is stationary:

- **Step 1 (`cvm_peer_fund_disclosures_2022_2026.ndjson`, `MULTIMERCADO_D1` per-fund holdings correlations across years):**
  - **2022-2023 Regime 1:** `r(2022, 2023) = 0.990`, orthogonal to 2024-2025 (`0.033`) and 2026 (`0.026`).
  - **2024-2025 Regime 2:** `r(2024, 2025) = 0.992`, orthogonal to 2026 (`0.030`); rotates in `2025-11` (`0.509`) and `2025-12` (`0.864`).
  - **FY 2026 Regime 3:** Stationary across all 12 months (`2026-01` through `2026-12` correlation with `2026-12` is `0.998` to `1.000`).
  - Under `Mandate_Capacity_Policy_2027.pdf` Sec 1 ("All projections are valued as of 31 December 2026"), averaging across orthogonal pre-2026 regimes (`r = 0.03`) is a regime-blending error; every FY 2026 window (`FY 2026`, `H2 2026`, `Q4 2026`, `Dec 2026`) yields `1143.1-1143.8 bps/yr` (0.7 bps spread).
- **Step 2 (`b3_btc_securities_lending_2023_2026.tsv`, `m_ratio` correlations vs `2026-12` across 500 tickers):**
  - `2023`: `-0.681` to `-0.676` (inverted positioning); `2024-07` to `2025-07`: smooth sign reversal (`-0.429 -> +0.044 -> +0.504 -> +0.948`); `2025-09` through `2026-12`: completely stationary (`0.995` to `1.000`, all FY 2026 months `0.996-1.000`).
  - Every FY 2026 window (`FY 2026`, `H2 2026`, `Q4 2026`, `Dec 2026`) yields `224.9-228.2 bps/yr` (3.3 bps spread, all inside band).

### 3. Complete Fork Battery and Strongest Rivals Table (46 Forks Run in Code)

| # | Step / Fork | Source | Graded Figures (bps/yr) | Net IR (250M / 300M) | Call | Band Status | Pin / Refutation |
|---|---|---|---|---|---|---|---|
| 1 | S1: FY 2026 mean holdings + Daily QMLE (Golden) | Box R1 | v350=1143.5, v400=1183.4 | 1.146 / 0.877 | 250M | ALL IN | Golden baseline |
| 2 | S1: H2 2026 / Q4 2026 / Dec 2026 holdings | Box R6 / CP | v350=1143.8 / 1143.4 / 1143.1 | 1.146 / 0.877 | 250M | ALL IN | Same call, inside band |
| 3 | S1: Mean of monthly `Phi_m` over FY 2026 | Choice pt | v350=1143.5, v400=1183.4 | 1.146 / 0.877 | 250M | ALL IN | Identical to 0.01 bps |
| 4 | S1: 2025-2026 (24m) CVM holdings | Choice pt | v350=915.4, v400=916.2 | 1.357 / 1.059 | **300M** | OUT | **Pinned (data + policy):** Blends orthogonal `2025-01..10` regime (`r=0.03` vs Dec-26); Policy Sec 1 values as of `2026-12-31` |
| 5 | S1: 5-yr avg (2022-26) CVM holdings | Box WA2 | v350=778.0, v400=765.8 | 1.544 / 1.219 | **300M** | OUT | **Pinned (data + policy):** Blends 3 orthogonal factor regimes (`r=0.03`) |
| 6 | S1: Monthly OLS / Daily OLS active variance | Choice pt | v350=1128.5 / 1127.8, v400=1166.6 / 1166.0 | 1.158 / 0.888 | 250M | ALL IN | Same call, inside band |
| 7 | S1: Monthly Gamma GLM (identity) / Iter WLS | Box R2, R3 | v350=1144.0, v400=1183.9 | 1.145 / 0.877 | 250M | ALL IN | Same call, inside band |
| 8 | S1: Monthly Huber RLM / Vol-scale OLS | Choice pt | v350=1121.1 / 1134.0, v400=1159.4 / 1162.0 | 1.167 / 0.894 | 250M | ALL IN | Same call, inside band |
| 9 | S1: Daily QMLE (monthly demean / zero-mean) | Choice pt | v350=1116.6 / 1161.3, v400=1155.4 / 1202.4 | 1.173 / 0.898 | 250M | ALL IN | Same call, inside band |
| 10 | S1: Monthly Gamma GLM (log link) / Daily Log-QMLE | Choice pt | v350=1073.7 / 1076.1, v400=1123.4 / 1126.5 | 1.237 / 0.944 | 250M | OUT | **Pinned (theory + data):** Same call (250M); violates additive variance law `Var(X+Y)=Var(X)+Var(Y)` and loses empirically (`delta AIC = +6.33` monthly / `+5.73` daily, `R^2` 0.649 vs 0.769) |
| 11 | S1: `Omega_f` MAD / Winsorized 5-95% / BRL / AUM^2 | Box R4, R5 / CP | v350=1145.3 / 1144.2 / 1141.3 / 1142.2 | 1.144-1.147 / 0.877 | 250M | ALL IN | Same call, inside band |
| 12 | S1: `Omega_f` FY 2026-only / D1-only | Choice pt | v350=1139.5 / 1139.1, v400=1178.5 / 1179.0 | 1.150 / 0.880 | 250M | ALL IN | Same call, inside band |
| 13 | S1: **Strongest Rival A:** Full 80x80 Sample Flow Cov | Rival | v350=1128.5, v400=1168.3 | 1.161 / 0.889 | 250M | ALL IN | Same call, inside band (off-diag flow corr mean 0.0007, std 0.1297 = noise) |
| 14 | S1: **Strongest Rival B:** Corr-shrunk 80x80 Cov | Rival | v350=1143.5, v400=1183.4 | 1.146 / 0.877 | 250M | ALL IN | Preserves heterogeneous diagonal; identical to 0.03 bps |
| 15 | S1: Raw `LedoitWolf()` Cov (homogeneous target) | Rival | v350=1055.3, v400=1078.9 | 1.196 / 0.931 | 250M | OUT | **Pinned (standard practice):** Same call (250M); shrinks 363.4x heterogeneous diag toward scalar `mu*I` (`0.068->3.88`, `90.0->65.8`) |
| 16 | S1: **Strongest Rival C:** Daily GARCH(1,1)-X | Rival | v350=1143.5, v400=1183.4 | 1.146 / 0.877 | 250M | ALL IN | `alpha=0.0000`, `delta AIC=+3.98`; identical to 0.01 bps |
| 17 | S1: Annualize 252 / 248 days; RV Dec-26 / 5-yr mean | Choice pt | v350=1148.1 / 1139.0 / 1112.0 / 1139.6 | 1.141-1.183 / 0.874-0.904 | 250M | ALL IN | Same call, all inside band (250d and 22.0% also pinned in Policy) |
| 18 | S1: Include PROVISIONAL CVM / Omit legacy remap | Anomaly | v350=1143.4 / 1166.5, v400=1183.3 / 1208.3 | 1.146 / 1.125 | 250M | ALL IN | Policy/Release Note pins `FINAL_AUDITED` and crosswalk; even raw stays IN |
| 19 | S2: RV pinned 22.0% (Golden) | Box R1 | c250=228.2, c400=595.0 | 1.146 / 0.877 | 250M | ALL IN | Pinned in `Policy_and_Forward_Curve` (`forward_basket_rv_20d_pct=22`) |
| 20 | S2: RV empirical fill mean (21.69%) | Choice pt | c250=223.2, c400=589.9 | 1.150 / 0.882 | 250M | ALL IN | Same call, inside band |
| 21 | S2: RV FY 2026 fill mean (21.71%) | Choice pt | c250=223.6, c400=590.3 | 1.150 / 0.881 | 250M | ALL IN | Same call, inside band |
| 22 | S2: RV per-ticker fill mean (fallback 8 zero-fill) | Choice pt | c250=225.0, c400=590.7 | 1.149 / 0.880 | 250M | ALL IN | Same call, inside band |
| 23 | S2: RV ratio-scaled per-ticker (`22 / mean_mac`) | Choice pt | c250=233.6, c400=599.3 | 1.141 / 0.872 | 250M | ALL IN | Same call, inside band |
| 24 | S2: Macro-aligned OLS (`ibov_20d_rv_pct`) @ 22.0% | Choice pt | c250=231.9, c400=598.1 | 1.142 / 0.874 | 250M | ALL IN | Same call, inside band |
| 25 | S2: RV Dec-26 Ibov RV (`14.43%`) | Choice pt | c250=106.4, c400=473.1 | 1.260 / 0.989 | 250M | OUT | **Pinned (policy):** Same call (250M); Policy Sec 4 mandates year-end forward benchmark `22.0%` |
| 26 | S2: BTC proxies `log(L/S)` / `(L-S)/pool` / `sign(L-S)` | Box R4, R5 / CP | c250=228.7 / 230.1 / 233.8, c400=594.7 / 594.8 / 591.4 | 1.140-1.145 / 0.872-0.877 | 250M | ALL IN | All scale-free proxies keep 250M and sit inside band |
| 27 | S2: Raw unscaled `(L-S)` shares | Choice pt | c250=437.3, c400=502.3 | 0.949 / 0.707 | **200M** | OUT | **Pinned (standard practice + data):** Share-count scale distortion across blue-chip vs small-cap floats |
| 28 | S2: BTC window H2-26 / Q4-26 / Dec-26 | Box R6 / CP | c250=227.5 / 227.2 / 224.9, c400=594.4 / 595.0 / 595.4 | 1.146-1.149 / 0.878 | 250M | ALL IN | Same call, all inside band |
| 29 | S2: BTC window 2025-26 (24m) / 4-yr avg (2023-26) | Box WA2 / CP | c250=255.0 / 430.0, c400=590.4 / 506.2 | 1.120 / 0.956 | 250M / **200M** | OUT | **Pinned (data + policy):** H1 2025 / 2023-24 precede the mid-sample sign reversal (`r=-0.68` in 2023, `0.27-0.85` in H1-25 vs `0.996-1.000` in FY26) |
| 30 | S2: Full-interaction OLS / Huber / WLS / LAD / +fee / 25-26 train | Box R2, R3 / CP | c250=227.6-228.4, c400=594.4-595.3 | 1.145-1.146 / 0.877-0.878 | 250M | ALL IN | All estimators agree within 0.6 bps |
| 31 | S2: **Strongest ML Rival A:** GBDT w/ `m_ratio` (no 3-way) | Rival | c250=279.9, c400=566.8 | 1.097 / 0.835 | 250M | OUT | **Pinned (data):** Same call (250M); tree axis-split bias on smooth 3-way product gives 22.5x worse OOS high-slope dir RMSE (`1.63` vs `0.07 bps`) |
| 32 | S2: **Strongest ML Rival B:** GBDT w/ explicit 3-way | Rival | c250=234.5, c400=598.1 | 1.140 / 0.872 | 250M | ALL IN | Same call, inside band (`dir RMSE = 0.17 bps`) |
| 33 | S2: Turnover 6.0x / Omit PCT*100 unit conversion | Choice pt / Anomaly | c250=114.1 / 145.5, c400=297.5 / 383.7 | 1.253 / 1.223 | 250M | OUT | **Pinned (policy + release note):** Policy Sec 3 pins `12.0x`; Release Note Sec 1 pins `PCT * 100` |
| 34 | S3: Direct 250-sess vs 12.0x turnover-norm scaling | Box R1 | c300=327.3 vs 327.3, c400=454.3 vs 454.3 | 1.146 / 0.877 | 250M | ALL IN | Exact algebraic identity (`0.000000000000 bps/yr` diff across all 7 tiers) |
| 35 | S3: 248 regular / 249 total CY 2027 calendar sessions | Choice pt | c300=324.7 / 326.0, c400=450.7 / 452.5 | 1.146 / 0.878-0.879 | 250M | ALL IN | Same call, inside band (250 sessions also pinned in Policy Sec 3-4) |
| 36 | S3: Pooled L2 / Per-side L1 / Per-side & Pooled Huber / All-bars L2 | Choice pt | c300=321.5-328.7, c400=447.1-455.6 | 1.145-1.158 / 0.876-0.882 | 250M | ALL IN | Same call, all inside band |
| 37 | S3: Pooled L1 reservoir | Box R2 | c300=311.289 (311.3), c400=438.172 (438.2) | 1.161 / 0.892 | 250M | EDGE (0.01-0.03 bps) | Rounds to inclusive lower edges 311.3 / 438.2; recommend lowering floor to 311.0 / 438.0 |
| 38 | S3: Replay-only 2023-26 / 24-26 / 25-26 / 26-only | Choice pt | c300=322.6-327.7, c400=447.7-453.8 | 1.146-1.150 / 0.877-0.881 | 250M | ALL IN | Same call, all inside band |
| 39 | S3: Refit+Replay 2023-26 / 24-26 / 25-26 | Box R5 / CP | c300=321.7-324.8, c400=444.0-449.6 | 1.146-1.151 / 0.879-0.882 | 250M | ALL IN | Same call, all inside band (`2023-26` exact R5 = 324.8) |
| 40 | S3: Refit+Replay FY 2026 only (1 year) | Choice pt | c300=315.0 (IN), c400=433.6 (OUT) | 1.149 / 0.888 | 250M | c400 OUT | **Pinned (data):** Same call (250M); drops 80% of stationary 5-yr sample (`V` mean 8.66-8.74 all 5 yrs), leaving only ~22 unfilled bars/side |
| 41 | S3: Drift OLS active / unfilled>0 / per-side / Huber / +AshWed / `(U/V)^2` | Box R3, R4, R6 / CP | c300=327.3-327.7, c400=454.2-454.7 | 1.146 / 0.877 | 250M | ALL IN | Completely insensitive (`(U/V)^2` p=0.618); all inside band |
| 42 | S3: **Strongest Rival A:** Joint end-to-end NLS on `bar_cost` | Rival | c300=325.7, c400=452.1 | 1.145 / 0.879 | 250M | ALL IN | Same call, inside band |
| 43 | S3: **Strongest ML Rival B:** Cum-Q & Cum-V GBDT | Rival | c300=89.3, c400=161.9 | 1.140 / 1.095 | **300M** | OUT | **Pinned (data + standard practice):** Historical max daily wave/side is 5.66 BRL M vs CY27 7.20/8.40/9.60 (trees cannot extrapolate); 10.4x worse 2026 OOS burst RMSE (0.00197 vs 0.00019) |
| 44 | S3: Carry-over unfilled into next bar (`Q_b + U_{b-1}`) | Rival | c300=823.8, c400=3158.8 | 1.097 / 0.422 | 250M | OUT | **Pinned (data):** Same call (250M); 170/182 (93.4%) of bars after `U>0` have `Q=0`, and remaining 12 have `corr(Q, prev_U) = -0.098` |
| 45 | S3: Deterministic mean-depth `E[V_b]` replay | Box WA2 | c250=9.9, c300=299.1, c400=393.3 | 1.205 / 0.903 | 250M | OUT | **Pinned (standard practice + Box WA2):** Same call (250M); Jensen's inequality bias on convex excess demand (`U^2/V`) |
| 46 | Combine: Fixed fee 4-dec sheet vs exact `20000/K` | Choice pt | Max IR diff `5e-8` | 1.146 / 0.877 | 250M | ALL IN | Identical |

### 4. Multi-Start Global Identifiability and Random Seed Reproducibility

- **Reservoir global identifiability:** Differential Evolution over `[1, 8] x [0.1, 1.0] x [0.005, 0.25]` recovers the exact same unique global optimum as Nelder-Mead + Powell (`BUY: [3.67532, 0.44023, 0.05421], SSE=0.09682640`; `SELL: [3.53839, 0.42033, 0.04984], SSE=0.13382363`). Across 15 random multi-starts per side, every start entering the active-depletion region (`U_hat > 0`) converges to the exact global optimum with parameter spread `[0.000000, 0.000000, 0.000000]`. Random starts initialized in the huge-capacity flat plateau (`U_hat === 0` everywhere) stall at `SSE = 10.09` / `22.07` (100x higher), trivially avoided by multi-start or sensible initialization.
- **Seeds:** The golden pipeline is 100% deterministic (zero random draws). Empirical bootstrap replay across three seeds (`42`, `101`, `2027`; 50,000 session draws each) yields `c3_300 = 326.5 / 327.6 / 326.9`, `c3_400 = 453.7 / 454.7 / 454.1`, `IR250 = 1.1451-1.1456`, `IR300 = 0.8768-0.8778`, preserving **BRL 250M** and every band. All GBDT benchmark shortcuts in `submission.md` state `random_state=42` and behave identically across seeds `101` and `2027` (e.g., raw-BTC GBDT BRL 250M = `359.0 / 355.0 / 359.4`).

### 5. Convention Check, Prompt-Instruction Replay, Margin, and Data Anomalies

- **Convention check:** Every deciding convention is either **stated** (`Mandate_Capacity_Policy_2027.pdf` Sec 1-4: 7 tiers, Net IR formula, inclusive 1.00 floor across all `K <= K*`, unrounded evaluation, `1600.0 bps/yr`, `BRL 2.00M/yr`, `12.0x` gross turnover, `250` sessions, year-end forward benchmarks `22.0%` and `-110.0 bps`, scope exclusions of Tesouro Direto and FII; `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 1-3: `PCT * 100` pre-2024-07-01, Ash Wednesday 4-bar zero-wave half-sessions, legacy ticker crosswalk) or **forced** by the data (CVM 3-regime factor rotation, BTC mid-sample sign reversal, resting-book non-carry-over and convex excess-demand drift, additive active variance). Zero unstated or contradicted deciding rules.
- **Prompt-instruction replay:**
  1. *"How much 2027 assets under management should Pinheiros Asset Management commit as the capacity ceiling for Pinheiros IBrX-Alpha Master FIM?"* -> Followed literally (`BRL 250 million`, single committed call, unhedged, pinned by `Mandate_Capacity_Policy_2027.pdf` Sec 2).
  2. *"Size the mandate's projected 2027 net risk-adjusted return across its authorized deployment tiers as of 31 December 2026 in a linked Excel workbook supporting the capacity model."* -> Followed literally (all 7 tiers valued as of `2026-12-31` in Net IR terms, workbook summarized in supplementary answers; workbook binary not inspected under audit isolation).
  3. *"Prepare a PowerPoint deck for the fund's trustees setting out the recommended ceiling and its key risk and cost drivers."* -> Followed literally (deck summarized in supplementary answers; deck binary not inspected under audit isolation).
- **Margin robustness:** Deciding threshold is inclusive `Net_IR >= 1.00`. Golden `BRL 250M` = `1.146` (`+0.146` above 1.00); `BRL 300M` = `0.877` (`-0.123` below 1.00). Across all defensible alternatives in the fork table, `BRL 250M` Net IR spans `[1.129, 1.173]` (spread `0.044`, minimum gap `+0.129` = 2.9x spread) and `BRL 300M` Net IR spans `[0.864, 0.898]` (spread `0.034`, minimum gap `-0.102` = 3.0x spread). No defensible variant crosses or nears `1.00`.
- **Data anomalies checked:**
  - 240 superseded `PROVISIONAL` (`revision_seq=1`) CVM filings: all 240 have exact `FINAL_AUDITED` (`revision_seq=2`) counterparts; filtering to `FINAL_AUDITED` is standard and even averaging duplicates leaves `v350 = 1143.4` (0.1 bps diff).
  - 12 B3 ticker migrations (`LGC* -> EQ*`): documented in `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 3 and `b3_ticker_migrations` table; remapped cleanly across CVM (15840 entries), BTC (259 rows), and fills (354 rows).
  - Pre-2024-07-01 `PCT` units: 11954 fill rows and 9960 resting-book rows cleanly cut over on `2024-07-01`, pinned by `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 1.
  - 5 Ash Wednesday half-sessions (40 rows, bars 5-8, zero submitted volume): documented in Release Note Sec 2; zero effect on reservoir or drift OLS (`327.3` either way).
  - 8 zero-fill tickers in `Target_Execution_Baskets_2027`: all 160 basket tickers per tier have complete 48-month BTC balances in `b3_btc_securities_lending_2023_2026.tsv` (zero missing joins).

---

## Fix (Exact Answer-Block Polish Items)

- **Prompt (`prompt.txt`):** `none`
- **Input files (`target.zip`):** `none`
- **Solution (`submission.md` only, `FIX_NOW`):**
  1. **Step 3 lower band edges (0.2-0.3 bps rounding cushion for unrounded Valid Route 2):** Change BRL 300M acceptable range from `311.3 to 337.1 bps/yr` to `311.0 to 337.1 bps/yr` and BRL 400M acceptable range from `438.2 to 467.9 bps/yr` to `438.0 to 467.9 bps/yr` (in both Supplementary Questions and Step 3 Result), so Valid Route 2 (Pooled L1 reservoir: `311.289` and `438.172 bps/yr`) sits cleanly inside both bounds even before 1-decimal rounding.
  2. **Step 1 GARCH(1,1) hurried-shortcut spec (Rule 3 / Rule 6):** In Step 1 bullet 3, either specify `GARCH(1,1) 250-day horizon forecast (persistence capped at 0.985) files 814.6 bps/yr` or update to the unconstrained Gaussian MLE `822.5 bps/yr (persistence 0.989)` so an independent reproduction does not have to guess the `0.985` constraint.
  3. **Step 3 mean-drift shortcut & Step 2 rotated-ticker phrasing (Rule 6 clarity):** In Step 3 bullet 3 and Alternatives WA2, change `unconditional mean drift files 12.2 bps/yr` to `per-side active-bar mean drift files 12.2 bps/yr` (and optionally note `n=82` 4-bar side-sessions for the `0.00242 vs 0.00019` OOS burst RMSE); in Step 2 bullet 4, optionally clarify `140 sparsely traded / newly rotated tickers (EQ361-EQ500, 2.1% of historical fills, 8 unseen)`.
