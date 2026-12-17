# Pre-Platform Holistic Audit v6 (Determinism Mode) — `ag_task1`

**Date:** 2026-12-17  
**Manifest MD5s:** `prompt.txt` `dfd8bf778f1a08dab88007ed20dacef7` | `target.zip` `82eaf190dcbc9f2d3feca50eef84ce6c` | `submission.md` `8f641e13e0db51ed991193572d5b8aa2`  
**Inputs checked:** 12 files in isolated holistic workspace (`/tmp/holistic-ag_task1-determinism-x8ug8uyu/inputs/`)

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK` (pack fix required in `Mandate_Capacity_Policy_2027.pdf` and `pinheiros_2027_capacity_plan.xlsx`, or regeneration of `b3_institutional_fills_2023_2026.csv`, to close the unpinned Step 2 volatility input fork; plus minor `FIX_NOW` self-rebuilding wording cleanups in `submission.md` Step-by-Step)
- **correctness:** `correct_with_minor_omissions` — all 7 primary tier figures across Steps 1–3, all 7 Net Alpha / Net IR values, all 6 graded supplementary figures, all 6 valid routes, all parametric shortcuts, and all 3 historical out-of-sample diagnostics reproduce to 0.1 bps / 0.001 Net IR from the shipped files. Only the illustrative GBDT shortcut numbers in Step-by-Step (`838.4`, `365.2/525.1`, `85.9/78.6`, ML Net IR `1.150`) lack stated hyperparameters/seeds (standard GBDT/HistGBDT replications produce the same qualitative `BRL 400M` failure with slightly shifted point values), and two Step-by-Step implementation details (global demeaning of daily active returns in Step 1; explicit `R_1 = min(R_max, kappa * V_1)` reservoir recursion in Step 3) had to be inferred from the data rather than read verbatim from the blocks.
- **figures_checked:** 56 figures reproduced in code (`7` tiers × `5` headline outputs [`Vol`, `AdvSel`, `Unfill`, `NetAlpha`, `NetIR`], `6` valid routes × `5` outputs, `12` parametric/ML shortcuts, `7` model parameter sets, `3` single-layer omissions, and `3` out-of-sample diagnostics).
- **mismatches:** `0` mismatches on committed answers, primary model parameters, valid routes, or empirical diagnostics; minor feature/seed sensitivity on unseeded illustrative GBDT shortcut point estimates (`Step 1 GBDT 350M`: `764–867` vs `838.4`; `Step 2 raw-BTC 300×6 GBDT`: `330–415 / 487–533` vs `365.2 / 525.1`; `Step 3 1-lag GBDT`: `15–69 / 14–66` vs `85.9 / 78.6`; all still wrongly recommend `BRL 400M`).
- **decision_reproduces:** `yes` — the main recommendation (`BRL 250 million` CY 2027 capacity ceiling) reproduces verbatim (`Net_IR(250M) = 1.163 >= 1.00`, `Net_IR(300M) = 0.847 < 1.00`) and holds across every defensible variant tested (including the unpinned Step 2 RV fork, where `Net_IR(250M)` moves to `1.031–1.051` and `Net_IR(300M)` to `0.723–0.735`).
- **determinism:** `not_pinned` — committed **Supplementary Question 2** (Step 2 CY 2027 adverse-selection markout drag at BRL 250M and BRL 400M) rests on an unstated, empirically contradicted substitution of index `forward_ibov_rv_20d_pct = 22.0%` into the fill-level `rv_20d_pct` regressor.
- **unpinned_forks:**
  1. **Step 2 CY 2027 fill-level volatility (`fills.rv_20d_pct`) evaluation convention (`NO PIN FOUND`):** In `b3_institutional_fills_2023_2026.csv`, `rv_20d_pct` is i.i.d. `Uniform(12, 48)` (KS `p = 0.1142`, mean **`29.99%`**, FY 2026 mean `29.97%`, cross-sectional daily std `10.34%`) with **zero correlation** to `macro.ibov_20d_rv_pct` (`r = +0.0020`, `p = 0.7236`; in joint OLS `fills.rv_20d_pct` has `t = +336.13, p = 0` while `macro.ibov_20d_rv_pct` has `t = +0.42, p = 0.6758`). Neither `prompt.txt`, `Mandate_Capacity_Policy_2027.pdf`, `B3_PUMA_OMS_Release_Note_2024.pdf`, nor `pinheiros_2027_capacity_plan.xlsx` (`Policy_and_Forward_Curve`, where row 10 is specifically `forward_ibov_rv_20d_pct = 22`, `"B3 Ibovespa 20d implied volatility"`) instructs substituting index `22.0%` for single-stock `rv_20d_pct`. Four standard, apples-to-apples quant treatments all move Supplementary Q2 `+119` to `+133 bps/yr` outside the author's bands (`223.6–237.5` at 250M; `577.8–613.6` at 400M) while keeping `K* = BRL 250M`:
     - Empirical fill mean `rv_20d_pct = 29.99%` (or FY26 `29.97%`): **BRL 250M = `357.1 bps/yr`** (`356.8`), **BRL 400M = `722.2 bps/yr`** (`722.0`), `Net_IR(250M) = 1.044`, call `BRL 250M`.
     - Per-ticker historical fill mean `rv_20d_pct` (fallback global mean): **BRL 250M = `350.0 bps/yr`**, **BRL 400M = `711.3 bps/yr`**, `Net_IR(250M) = 1.051`, call `BRL 250M`.
     - Train-test feature alignment (fit Step 2 on `macro.ibov_20d_rv_pct`, evaluate at `forward_ibov_rv_20d_pct = 22.0%`): **BRL 250M = `356.5 bps/yr`**, **BRL 400M = `721.9 bps/yr`**, `Net_IR(250M) = 1.045`, call `BRL 250M`.
     - Ratio-scaled single-stock vol (`29.99% × 22.0 / 21.665 = 30.45%`): **BRL 250M = `363.7 bps/yr`**, **BRL 400M = `728.9 bps/yr`**, `Net_IR(250M) = 1.038` (`1.031` under Monthly Gamma GLM), call `BRL 250M`.
     - **Why unfixable by an answer-block band (`FIX_NOW`):** A band widened to `[223.6, 363.7]` at BRL 250M (`±24%`) collides directly with the raw-BTC GBDT wrong approach (`330.1–365.2 bps/yr` at BRL 250M), destroying Step 2's discrimination between valid three-way parity and failed ML baselines.
- **giveaways:** `none` — zero input files contain the recommendation, decisive outputs, deliverable templates, hidden Excel sheets/comments/formulas, or generator scripts.

---

## Step 0: Pre-Flight Verification

1. **Answer present:** PASS. `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Alternative Answers / Paths` all contain explicit numerical answers and committed decisions.
2. **Inputs belong to this task:** PASS. All 12 files under `inputs/` match Pinheiros Asset Management S.A., Pinheiros IBrX-Alpha Master FIM, B3/CVM Brazilian equity markets, 2022–2026 history, and CY 2027 capacity tiers (`BRL 100M` to `BRL 400M`) valued as of 31 December 2026.
3. **Zero template closeout boilerplate (Rule 8):** PASS. Regex scan of the answer blocks found zero occurrences of `F1`/`F2`/`F3`, `drop-one`, `lattice`, `Cartesian`, `method grid`, `0/N flips`, or `closed-archive`. All answer blocks use plain domain prose.

---

## Part A: Solution Correctness (Derive, Then Compare)

### A1. Deciding Figures & Completeness
Every ask in `prompt.txt` and `Supplementary Questions` has an explicit committed answer:
- **Main recommendation:** CY 2027 capacity ceiling `K* = BRL 250 million` (rejecting 300M, 350M, 400M) under the inclusive `Net_IR(K) >= 1.00` rule across all `K <= K*` (`Mandate_Capacity_Policy_2027.pdf` Sec 2).
- **Supplementary Q1 (Step 1 Active Volatility):** BRL 350M = `1101.6 bps/yr` (`1068.5–1134.6`), BRL 400M = `1112.7 bps/yr` (`1079.3–1146.1`).
- **Supplementary Q2 (Step 2 Adverse-Selection Markout Drag):** BRL 250M = `230.6 bps/yr` (`223.6–237.5`), BRL 400M = `595.7 bps/yr` (`577.8–613.6`).
- **Supplementary Q3 (Step 3 Intraday Unfilled-Order Opportunity Drag):** BRL 300M = `356.0 bps/yr` (`345.3–366.6`), BRL 400M = `430.3 bps/yr` (`417.4–443.2`).

### A2. Independent Derivation vs. Author's Values

All 7 authorized tiers derived from raw shipped inputs via `python3 -I` scripts in `work/`:

| Tier | AUM (`K`) | Fixed Fee (`20,000/K`) | Step 1 Vol (Derived / Author) | Step 2 AdvSel @22% RV (Derived / Author) | Step 3 Unfill (Derived / Author) | Net Alpha (Derived / Author) | Net IR (Derived / Author) | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| BRL 100M | 100 | 200.00 | 742.84 / 742.8 | 206.87 / 206.9 | 0.00 / 0.0 | 1193.13 / 1193.1 | 1.6062 / 1.606 | Match |
| BRL 150M | 150 | 133.33 | 756.24 / 756.2 | 211.91 / 211.9 | 0.00 / 0.0 | 1254.76 / 1254.8 | 1.6592 / 1.659 | Match |
| BRL 200M | 200 | 100.00 | 791.98 / 792.0 | 224.26 / 224.3 | 0.00 / 0.0 | 1275.74 / 1275.7 | 1.6108 / 1.611 | Match |
| **BRL 250M** | **250** | **80.00** | **1062.08 / 1062.1** | **230.55 / 230.6** | **54.00 / 54.0** | **1235.45 / 1235.4** | **1.1632 / 1.163** | **Match (Ceiling K\*)** |
| BRL 300M | 300 | 66.67 | 1076.83 / 1076.8 | 265.81 / 265.8 | 355.95 / 356.0 | 911.57 / 911.6 | 0.8465 / 0.847 | Match |
| BRL 350M | 350 | 57.14 | 1101.58 / 1101.6 | 434.40 / 434.4 | 321.71 / 321.7 | 786.75 / 786.7* | 0.7142 / 0.714 | Match |
| BRL 400M | 400 | 50.00 | 1112.70 / 1112.7 | 595.69 / 595.7 | 430.31 / 430.3 | 524.01 / 524.0* | 0.4709 / 0.471 | Match |

*\*Exact arithmetic verified; Combine reports Net Alpha explicitly for 100M, 150M, 200M, 250M, 300M and Net IR for all 7 tiers.*

**Model parameter verification:**
- **Step 1:** `1,246` regular daily active returns, `12,000` monthly weights across `200` equities, `12` ticker migrations, `4,800` `FINAL_AUDITED` disclosures (`240` `PROVISIONAL` excluded). Flow variance ratio `MULTIMERCADO_D1` (`n=20`, mean `50.4437`) / `PENSION_EFPC` (`n=45`, mean `0.1388`) = **`363.37x`** (`363.4x`). Daily Gaussian QMLE on globally demeaned annualized squared returns `(r_t - mean(r))^2 * 250` (with `Phi_m = sum_f Omega_f (100 * w_m' theta_{f,m})^2 / 10`) yields `b0 = 45.1286` (`45.13`), `b1 = 0.013564` (`0.0136`), `b2 = 94.6835` (`94.68`). *(First-pass uncentered `r_t^2 * 250` gives `b0 = 46.39, b1 = 0.0120, b2 = 94.53`, `350M = 1103.3`, `400M = 1114.4` — within `0.16%`, both inside band; Step-by-Step should state global demeaning explicitly per Rule 6.)*
- **Step 2:** `32,000` institutional fills (`11,993` pre-July-2024 `PCT` rows standardized `×100`), `366` legacy-ticker fills, `24,000` BTC stock-months (`259` legacy rows), exactly `140` sparse/newly rotated tickers (`< 10` historical fills; median `3`, `8–11` with `0` fills) in every tier's 160-ticker basket. OLS on `[1, rv_20d_pct, |slope|, m*side*slope]` yields `b0 = 4.9737` (`4.97`), `b_rv = 2.6401` (`2.64`), `b_|slope| = 0.138138` (`0.1381`), `b_3way = 1.6484` (`1.648`), `R^2 = 0.9252`, `RMSE = 14.59 bps`.
- **Step 3:** `19,976` resting-book bars (`9,960` pre-July-2024 `PCT` rows standardized `×100`), `19,936` `REGULAR` bars (`1,246` sessions), `40` `ASH_WEDNESDAY_HALF` bars (`5` half-days, max submitted `0.0`). Reservoir recursion `R_1 = min(R_max, kappa * V_1)`, `R_b = min(R_max, R_{b-1,post} + rho * V_b)` fitted via per-side L2 NLS on active bars (`n = 6,685`) yields BUY `(R_max = 6.2311, kappa = 0.4488, rho = 0.05447; RMSE = 0.00459)` and SELL `(R_max = 6.1327, kappa = 0.4398, rho = 0.05325; RMSE = 0.00426)`. Drift OLS on all `19,936` regular bars yields `1.7213 + 0.055117 * intraday_vol + 558.49 * (unfilled / lit_volume)` (`1.72, 0.0551, 558.5`). *(Step-by-Step should write out the 1-line `R_1 = min(R_max, kappa * V_1)` recursion explicitly per Rule 6.)*

### A3. Verification of All 6 Valid Routes, Shortcuts, and Diagnostics

**All 6 Valid Routes (`Alternatives` box) — 6/6 reproduced verbatim, 6/6 hold `K* = BRL 250M` inside all bands:**

| Route | Derived `K*` | `IR_250` (Der / Auth) | `IR_300` (Der / Auth) | `v350` (Der / Auth) | `a250` (Der / Auth) | `u300` (Der / Auth) | All 6 Graded Figs In-Band? |
|---|---:|---:|---:|---:|---:|---:|---|
| 1. Daily QMLE + BTC OLS + Per-side L2 | 250M | 1.163 / 1.163 | 0.847 / 0.847 | 1101.6 / 1101.6 | 230.6 / 230.6 | 356.0 / 356.0 | Yes |
| 2. Monthly Gamma GLM (id) + Huber + Pooled L1 | 250M | 1.156 / 1.156 | 0.845 / 0.845 | 1109.1 / 1109.1 | 230.5 / 230.5 | 352.0 / 352.0 | Yes |
| 3. Monthly IWLS + Notional WLS + Huber drift | 250M | 1.155 / 1.155 | 0.841 / 0.841 | 1109.1 / 1109.1 | 231.0 / 231.0 | 355.9 / 355.9 | Yes |
| 4. MAD flow var + Log-ratio BTC + Per-side drift | 250M | 1.163 / 1.163 | 0.846 / 0.846 | 1101.8 / 1101.8 | 230.7 / 230.7 | 355.9 / 355.9 | Yes |
| 5. Winsor5 flow var + Pool BTC + 2023–26 fit+replay | 250M | 1.162 / 1.162 | 0.847 / 0.846 | 1101.6 / 1101.6 | 232.9 / 232.9 | 354.0 / 354.0 | Yes |
| 6. H2-26 CVM + Q4-26 BTC + Clipped-bar drift | 250M | 1.163 / 1.163 | 0.847 / 0.847 | 1101.4 / 1101.4 | 230.6 / 230.6 | 356.0 / 356.0 | Yes |

**Hurried shortcut figures & empirical diagnostics (Rule 3 check):**
- **Step 1:** Rolling 2026 vol `713.57` (`713.6`); GARCH(1,1) 250-day avg `813.6`, persistence `0.9829` (`813.7`, `0.983`); unweighted CVM overlap monthly OLS `809.5` at 350M and `808.2` at 300M (`NetIR(300M) = 1.128`, `NetIR(350M) = 0.972` -> ceiling `300M`, exact!); 5-quintile active-variance R²: flow-weighted `96.3%` vs macro-only `12.6%`, pension-only `9.6%`, unweighted `8.6%` (**all 4 exact!**). Single-layer omission (rolling 2026 vol) lifts BRL 350M Net IR to `786.75 / 713.57 = 1.103` (exact!). Illustrative Step 1 GBDT on `[rv, agg_cvm, unw, smll]` gives `764–867 bps/yr` at 350M across tree depth/target/seed choices vs author's `838.4` (unseeded; same failure direction).
- **Step 2:** Main-effects OLS `469.7` (250M) and `469.4` (400M) (exact!); single-layer omission pulls BRL 250M Net IR to `0.938` (exact!); all-2-way OLS `468.6` (250M, exact!); 4-year avg BTC `461.2` (250M, exact!, cutting ceiling to `200M` at `IR250 = 0.946`); 2026 OOS `|slope| >= 70 bps` (`n = 7,393` fills) 2-direction residual RMSE `39.33 bps` vs `0.28 bps` (`138.6x`, **exact!**). Illustrative 300-tree depth-6 raw-BTC GBDT gives `330–415` (250M) and `487–533` (400M) across lr/feature subsets vs author's `365.2 / 525.1` (unseeded; same failure direction, OOS directional RMSE `27.68 bps`, `99x` worse than parity).
- **Step 3:** Static unfill rate × active-bar mean drift `1.09` (`1.1`, exact!); marginal per-bar average `18.5–19.8` (`19.4`), lifting BRL 300M Net IR to `1.159` (exact!); reservoir unfilled volume at unconditional active-bar mean drift `21.13` (`21.1`, exact!, lifting ceiling to `300M`); 2026 4-bar burst-day cumulative cost RMSE `0.00533 vs 0.00025` (`21.0x` vs author's `0.00538 vs 0.00026`, `20.8x`, match!). Illustrative 1-lag GBDT gives `15–69` (300M) and `14–66` (400M) vs author's `85.9 / 78.6` (unseeded; same severe underestimation). Combined reflex BRL 400M Net IR = `1.493` (at marginal unfill `15.0 bps/yr`, exact!).

---

## Part B: Determinism Analysis & Full Fork Battery

### B1. Complete Fork List (36 Variants Tested in Code)

Bands under test: `v350 ∈ [1068.5, 1134.6]`, `v400 ∈ [1079.3, 1146.1]`, `a250 ∈ [223.6, 237.5]`, `a400 ∈ [577.8, 613.6]`, `u300 ∈ [345.3, 366.6]`, `u400 ∈ [417.4, 443.2]`.

| # | Fork Dimension & Variant | Source | `K*` (Call) | `IR_250` / `IR_300` | Key Graded Figure(s) | Band Status | Pin / Assessment |
|---:|---|---|---:|---:|---|---|---|
| 1 | CVM vintage: include `PROVISIONAL` pooled (`5,040` rows) or prefer `PROVISIONAL` | Choice point | 250M (Hold) | 1.163 / 0.847 | `v350 = 1101.5`, `v400 = 1112.6` | IN-BAND | Standard dedup (`FINAL_AUDITED`, `revision_seq=2` supersedes `1`); invariant anyway. |
| 2 | B3 ticker migrations: ignore `b3_ticker_migrations` (raw tickers) | Choice point | 250M (Hold) | 1.155 / 0.841 | `v350 = 1109.4`, `a250 = 230.6` | IN-BAND | **Pinned:** `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 3 (`authoritative crosswalk... in the internal mandate research database`). |
| 3 | Pre-July-2024 PUMA OMS units: leave `PCT` unstandardized | Choice point | **300M (FLIP)** | 1.248 / 1.064 | `a250 = 164.7`, `u300 = 198.9` | OOB | **Pinned:** `B3_PUMA_OMS_Release_Note_2024.pdf` Sec 1 (`must standardize all PCT-tagged entries by multiplying by 100`). |
| 4 | Ash Wednesday half-sessions: scale Step 3 by `249` regular CY 2027 days OR include 5 historical Ash Wed zero-wave days (`1246/1251 × 250`) | Choice point | 250M (Hold) | 1.163 / 0.848 | `u300 = 354.5`, `u400 = 428.6` | IN-BAND | **Pinned:** `Mandate_Capacity_Policy_2027.pdf` Sec 1 & 3 (`250 sessions`) + Release Note Sec 2 (Ash Wed suspended); both conventions stay well inside band (`-0.4%`). |
| 5 | Out-of-scope files (`Tesouro_Direto_Yield_Bulletin_2026.pdf`, `b3_fii_dividend_calendar_2026.xlsx`) | Choice point | 250M (Hold) | 1.163 / 0.847 | Unchanged | IN-BAND | **Pinned:** `Mandate_Capacity_Policy_2027.pdf` Sec 1 explicitly excludes Tesouro Direto and FII schedules. |
| 6 | Step 1 annualization: `252` market convention vs `250` policy | Choice point | 250M (Hold) | 1.159 / 0.843 | `v350 = 1106.0`, `v400 = 1117.2` | IN-BAND | **Pinned:** `Mandate_Capacity_Policy_2027.pdf` Sec 1 & 3 (`250 sessions`); `252` stays in-band anyway. |
| 7 | Step 1 estimator: Daily QMLE raw uncentered `r^2 * 250` | You / Choice point | 250M (Hold) | 1.161 / 0.845 | `v350 = 1103.3`, `v400 = 1114.4` | IN-BAND | In-band (`+0.16%`); global demeaning is standard variance convention. |
| 8 | Step 1 estimator: Daily OLS on `r_dm^2 * 250` / Monthly OLS on `mean(r_dm^2)` / Monthly OLS on `var(ddof=1)` | Choice point | 250M (Hold) | 1.151–1.166 / 0.837–0.848 | `v350 = 1099.4–1114.2` | IN-BAND | All three linear variance OLS variants stay well inside band. |
| 9 | Step 1 estimator: Monthly Gamma GLM — Identity link (Route 2) & Log link; Monthly IWLS (Route 3); Log-var OLS (Duan smear) | Box valid + Choice point | 250M (Hold) | 1.155–1.169 / 0.841–0.847 | `v350 = 1109.1–1113.8` | IN-BAND | All four stay inside band (`ll = -265.05` id vs `-264.22` log). |
| 10 | Step 1 estimator: `GARCH(1,1)-X` (dynamic persistence + `RV^2` + `Phi_m`) | Choice point | 250M (Hold) | 1.164 / 0.847 | `v350 = 1100.9`, `v400 = 1112.0` | IN-BAND | GARCH persistence collapses to `alpha+beta = 0.014` once `Phi_m` enters; matches baseline to `0.7 bps`. |
| 11 | Step 1 estimator: Daily QMLE linear-in-vol `sigma ~ rv + sqrt(phi)` vs Monthly Vol-scale OLS | Choice point | 250M (Hold) | 1.177–1.188 / 0.858–0.868 | QMLE `1075.8/1083.0` (IN-BAND); OLS `1066.0/1073.3` (OOB) | QMLE IN-BAND / OLS OOB | Linear-in-vol QMLE is IN-BAND (`dLL = -1.92` worse than variance-linear); monthly std-dev OLS suffers textbook chi-squared Jensen downward bias (`c4(df=19.8) = 0.9874`; debiased `1066.0/c4 = 1079.6`, in-band). |
| 12 | Step 1 estimator: Daily QMLE monthly-demeaned WITH Bessel `n/(n-1)` vs WITHOUT Bessel | Choice point | 250M (Hold) | 1.181 / 0.860 (Bessel); 1.211 / 0.882 (no) | Bessel `1084.0` (IN-BAND); no Bessel `1057.0` (OOB) | Bessel IN-BAND | Uncorrected within-month demeaning (`n ≈ 20.8`) is biased downward by `(n-1)/n = 0.952`; Bessel-corrected lands cleanly in-band. |
| 13 | Step 1 co-ownership: AUM-weighted dollar-flow `Var(net_flow_brl_m)`, time-varying `AUM^2 * Omega_pct`, `MULTIMERCADO_D1`-only | Choice point | 250M (Hold) | 1.163–1.178 / 0.847–0.858 | `v350 = 1086.6–1101.6` | IN-BAND | Full Greenwood-Thesmar AUM weighting holds `K* = 250M` and stays cleanly inside band! |
| 14 | Step 1 co-ownership: Unsigned `(|w|' theta)^2` | Choice point | 250M (Hold) | 1.286 / 0.937 | `v350 = 1017.1`, `v400 = 1026.4` | OOB | **Ruled out by standard practice & data:** for dollar-neutral `w`, fire-sale return is signed `(w' theta) * f`; unsigned degrades daily Gaussian LL by `dLL = -23.40`. |
| 15 | Step 1 flow-variance estimator: `ddof=0`, MAD-robust (Route 4), Winsor 5/95 (Route 5), FY26 trailing 12m, expanding no-look-ahead (`2023–26`) | Box valid + Choice point | 250M (Hold) | 1.162–1.191 / 0.846–0.867 | `v350 = 1074.8–1102.3` | IN-BAND | All 5 variants stay inside band and hold `250M`. |
| 16 | Step 1 CVM holdings window: H2-26 (Route 6), Q4-26, Dec-26, full `2022–26` | Box valid + Choice point | 250M (Hold) | 1.163–1.164 / 0.846–0.847 | `v350 = 1101.2–1101.7` | IN-BAND | Stationary CVM holdings (`|mean(FY26)-mean(all)| = 0.000012`); invariant across all windows. |
| 17 | Step 2 BTC normalization: `(L-S)/pool` (Route 5), `log(L/S)` (Route 4), `sign(L-S)` | Box valid + Choice point | 250M (Hold) | 1.159–1.163 / 0.845–0.846 | `a250 = 230.7–234.7` | IN-BAND | All scale-free imbalance proxies land inside band (`RMSE = 14.59–16.27 bps`). |
| 18 | Step 2 BTC raw share diff `L - S` (unnormalized) | Notes / Choice point | **200M (FLIP)** | 0.967 / 0.680 | `a250 = 439.0`, `a400 = 492.9` | OOB | **Ruled out by data:** float varies 5 orders of magnitude (`55k` to `27.5B` shares); fill RMSE degrades `3.1x` (`44.65` vs `14.59 bps`). |
| 19 | Step 2 regression spec & weighting: Saturated 3-way hierarchy OLS, Huber (Route 2), Notional WLS (Route 3), LAD (`q=0.5`), post-cutover `>=2024-07`, post-reversal `>=2025-07`, recomputed slope `100*(di1-selic)` | Box valid + Choice point | 250M (Hold) | 1.162–1.163 / 0.846–0.847 | `a250 = 230.5–231.6`, `a400 = 595.3–596.0` | IN-BAND | All 7 econometric specs converge within `±1.0 bps`. |
| 20 | Step 2 BTC balance window: H2-26, Q4-26 (Route 6), Dec-26, post-reversal `2025-07..2026-12` | Box valid + Choice point | 250M (Hold) | 1.162–1.163 / 0.846–0.847 | `a250 = 230.5–231.8` | IN-BAND | Post-reversal positioning is stationary (`r = +0.997` across all 18 months `2025-07..2026-12`). |
| 21 | Step 2 BTC balance window: full 4-year mean (`2023–2026`) | Box wrong | **200M (FLIP)** | 0.946 / 0.660 | `a250 = 461.2`, `a400 = 469.8` | OOB | **Ruled out by data:** `corr(2023, 2026) = -0.9997` (documented mid-sample sign reversal `2024-07..2025-06`); averaging cancels entering-2027 signs to ~0. |
| 22 | Step 2 forward curve: Dec-26 spot (`-133.9 bps`, `21.65%`) or FY26 avg (`-104.2 bps`, `17.7%`) | Choice point | 250M (Hold) | 1.200 / 0.875 (Dec-26); 1.137 / 0.827 (FY26) | `a250 = 192.9` / `258.1` | OOB | **Pinned:** `Policy_and_Forward_Curve` explicitly files `forward_di1_selic_slope_bps = -110` (`B3 DI1-2Y vs SELIC forward strip (2026-12-31)`) and `forward_ibov_rv_20d_pct = 22`. |
| **23** | **Step 2 CY 2027 fill-level `rv_20d_pct` input: Empirical fill mean (`29.99%` / FY26 `29.97%`), per-ticker mean (`~29.6%`), `macro.ibov_20d_rv_pct`-matched OLS (`@22%`), or ratio-scaled (`30.45%`)** | **You / Choice point** | **250M (Hold)** | **1.038–1.051 / 0.723–0.735** | **`a250 = 350.0–363.7`, `a400 = 711.3–728.9`** | **OOB (+55% at 250M, +21% at 400M)** | **`NO PIN FOUND` (UNSTATED & CONTRADICTED BY DATA):** `fills.rv_20d_pct` is `Uniform(12, 48)` (`mean 29.99%`, `r = +0.0020, p = 0.7236` with `ibov_20d_rv_pct`; joint OLS `ibov t = 0.42, p = 0.68`). No file instructs plugging index `forward_ibov_rv_20d_pct = 22%` into single-stock `fills.rv_20d_pct`. **Fails Part B Steps 4–5 / Gates C & E on Supplementary Q2.** |
| 24 | Step 3 reservoir loss & pooling: Pooled L2, Pooled L1 (Route 2), Per-side L1 | Box valid + Choice point | 250M (Hold) | 1.162–1.163 / 0.845–0.846 | `u300 = 352.0–358.1`, `u400 = 428.9–431.6` | IN-BAND | All 3 stay well inside band. |
| 25 | Step 3 reservoir initialization: constant `R_1 = R_max` (drop `kappa * V_1`) | Choice point | 250M (Hold) | 1.201 / 0.817 | `u300 = 387.6`, `u400 = 458.5` | OOB | **Ruled out by data:** bar-2 exhaustions occur specifically on low-`V_1` days (`2023-07-25`, `2024-08-01`); `R_1 = R_max` degrades active-bar RMSE `14.2x` (`0.0624` vs `0.0044 BRL M`). |
| 26 | Step 3 drift spec: active-bar OLS (`Q>0`), clipped-bar OLS (`U>0`, Route 6), per-side OLS (Route 4), Huber (Route 3), quadratic `(U/V)^2`, raw `U` (unnormalized), constant `fwd_vol = 22%` | Box valid + Choice point | 250M (Hold) | 1.163–1.165 / 0.846–0.853 | `u300 = 348.8–356.0`, `u400 = 423.8–430.4` | IN-BAND | All 7 drift specifications stay inside band! |
| 27 | Step 3 replay horizon: `2023–26` (Route 5), `2024–26`, `2026 only` | Box valid + Choice point | 250M (Hold) | 1.162–1.166 / 0.846–0.851 | `u300 = 351.1–354.1`, `u400 = 425.1–428.5` | IN-BAND | Stationary intraday depth & volume process across all 5 years. |
| 28 | Combine rules: strict `> 1.00` floor, Excel 4dp `fixed_fee_bps_yr`, rounding Step 1–3 to 1dp before Combine | Choice point | 250M (Hold) | 1.163 / 0.847 | Unchanged | IN-BAND | Margin `+0.163 / -0.153` is far from `1.00`; zero sensitivity. |

### B2. Strongest Standard Rival Designs (Rule 2) & Historical OOS Refutation

Two full non-author rival pipelines were run in code across all 7 tiers:

1. **Rival A — Strongest Standard Tabular ML Ensemble (`GBDT`/`HistGBDT` on standard features, 3 seeds `42 / 101 / 777`):**
   - Step 1: `GBDT` on `[ibov_20d_rv_pct, agg_cvm_ownership, unweighted_overlap, smll_share]` -> `v350 = 774.1–779.8 bps/yr`.
   - Step 2: `300-tree depth-6 HistGBDT` on `[rv_20d_pct, di1_selic_slope_bps, side, margin_long, margin_short, lender_pool, borrow_fee]` -> `a250 = 388.8–414.6`, `a400 = 487.3–523.7 bps/yr`.
   - Step 3: `1-lag HistGBDT` on `[bar_idx, is_buy, V, vol, Q, prev_Q, prev_V]` + drift OLS -> `u300 = 10.0–14.9`, `u400 = 9.3–14.3 bps/yr`.
   - **Call:** **`BRL 400M`** across all 3 seeds (`Net_IR(400M) = 1.298–1.336`).
   - **Refuted by shipped-file empirical checks:**
     - Step 1 leave-one-year-out CV (`pinheiros_mandate_backtest_2022_2026.db` + `cvm_peer_fund_disclosures_2022_2026.ndjson`): ML monthly variance RMSE `43.73` vs `24.97` and quintile R² **`17.4%` vs `96.3%`**.
     - Step 2 2026 OOS `|slope| >= 70 bps` (`b3_institutional_fills_2023_2026.csv` + `b3_btc_securities_lending_2023_2026.tsv`): ML directional residual RMSE **`27.68 bps` vs `0.28 bps`** (`99x` worse).
     - Step 3 2026 4-bar burst sessions (`b3_intraday_resting_book_2022_2026.csv`): ML cumulative daily cost RMSE **`0.00502–0.00621 BRL M/day` vs `0.00026 BRL M/day`** (`19–24x` worse).

2. **Rival B — Strongest Standard Institutional Econometrics (`GARCH(1,1)` + Saturated 2-Way OLS + 1-Lag Intraday OLS):**
   - Step 1 `GARCH(1,1)` (`813.6 bps/yr`) + Step 2 All-2-Way OLS (`468.6 / 470.1 bps/yr`) + Step 3 1-Lag OLS (`7.8 / 7.1 bps/yr`).
   - **Call:** **`BRL 400M`** (`Net_IR(400M) = 1.319`).
   - **Refuted by shipped-file empirical checks:** Step 1 `GARCH(1,1)-X` shrinks persistence from `0.983` to `0.014` once `Phi_m` enters; Step 2 2026 OOS directional RMSE **`51.89 bps` vs `0.28 bps`** (`185x` worse); Step 3 2026 4-bar burst RMSE **`0.00633` vs `0.00026 BRL M/day`** (`24.3x` worse).

### B3. Convention Check (Part B Step 5) — Fork #23 Deep Dive
- **Rule relied on by author:** In Step 2, evaluate `fills.rv_20d_pct` at `Policy_and_Forward_Curve.forward_ibov_rv_20d_pct = 22.0%`.
- **Classification:** **`unstated` / `contradicted` by data.**
  - *Evidence supporting the author's reading:* `Policy_and_Forward_Curve` contains only two forward market curves (`forward_di1_selic_slope_bps = -110`, `forward_ibov_rv_20d_pct = 22`), so an analyst looking for a single forward volatility parameter on that sheet sees `22.0%`.
  - *Evidence supporting the rival reading (`29.99%` empirical fill mean / `ibov_20d_rv_pct`-aligned fit / `30.45%` scaled):*
    1. `Policy_and_Forward_Curve` Row 10 is named **`forward_ibov_rv_20d_pct`** with reference `"B3 Ibovespa 20d implied volatility (2026-12-31)"` — matching `ibov_20d_rv_pct` in `daily_active_returns` and `b3_macro_di1_ibov_2022_2026.tsv` (mean `21.22%` / `21.66%`), NOT `rv_20d_pct` in `b3_institutional_fills_2023_2026.csv`.
    2. `fills.rv_20d_pct` has mean **`29.99%`** (`Uniform(12, 48)`, `KS p = 0.1142`, FY 2026 mean `29.97%`, every month `29.13%–31.10%`, cross-sectional daily std `10.34%`), reflecting higher single-stock vs index volatility (`1.38x`).
    3. `Pearson r(fills.rv_20d_pct, macro.ibov_20d_rv_pct) = +0.0020 (p = 0.7236)`, and in joint OLS `macro.ibov_20d_rv_pct` has `t = +0.42 (p = 0.6758)` vs `fills.rv_20d_pct` `t = +336.13`.
    4. Neither `Mandate_Capacity_Policy_2027.pdf`, `B3_PUMA_OMS_Release_Note_2024.pdf`, `pinheiros_2027_capacity_plan.xlsx`, nor `prompt.txt` states that CY 2027 basket fills should be evaluated at `rv_20d_pct = 22.0%`.
    5. Under Step 3, by contrast, historical `rb.intraday_vol_pct` (mean `22.53%`, `r = 0.014` with `ibov_20d_rv_pct`) is replayed empirically rather than replaced by `22.0%` (and even replacing it shifts Step 3 by only `0.2 bps`). In Step 2, the `7.99%` gap (`29.99%` vs `22.0%`) times `2.6401 × 6.0` produces a **`+126.5 bps/yr`** swing on every tier's graded Step 2 drag!

### B4. Prompt-Instruction Replay, Population Check, Margin, Seeds & Anomalies
- **Prompt-instruction replay (Part B Step 6) & literal population (Rule 4):** Every instruction in `prompt.txt` ("2027 assets under management ... capacity ceiling for Pinheiros IBrX-Alpha Master FIM", "projected 2027 net risk-adjusted return across its authorized deployment tiers as of 31 December 2026", linked Excel workbook + trustee PowerPoint deck) is obeyed literally. Pricing the exact named mandate and all 7 authorized tiers from `pinheiros_2027_capacity_plan.xlsx` reproduces `BRL 250M`.
- **Gate B vocabulary check:** Every distinctive phrase in `Final Recommendation` maps directly to terms present in the shipped files; zero invented action vocabulary.
- **Margin (Part B Step 7):** For the main ceiling call `BRL 250M`, baseline `Net_IR(250M) = 1.163` (`+0.163` above `1.00`) vs `Net_IR(300M) = 0.847` (`-0.153` below `1.00`). Across all 6 valid routes: `Net_IR(250M) ∈ [1.155, 1.163]` (spread `0.008`, gap > `20×` spread), `Net_IR(300M) ∈ [0.841, 0.847]`. Even under the unpinned Step 2 `30.0%–30.45%` RV fork combined with the highest-volatility valid Step 1 route (Monthly Gamma GLM), `Net_IR(250M) = 1.031–1.051 >= 1.00` and `Net_IR(300M) = 0.723–0.735 < 1.00`, so the main ceiling call NEVER crosses `1.00`.
- **Reproducibility / Seeds (Part B Step 9):** All three primary steps (Daily Gaussian QMLE, OLS, deterministic NLS + exact 1,246-day replay) contain **zero randomness** and reproduce identically across reruns. (Only illustrative ML shortcut baselines in `Step-by-Step` omit `random_state`.)
- **Data anomalies (Part B Step 10):** Zero duplicate primary keys across all tables, zero missing values, zero legacy tickers on/after `effective_date`, exact cutover boundary `2024-06-28 (PCT)` -> `2024-07-01 (BPS)`, exact calendar alignment across DB/fills/resting-book (`1,246` and `996` regular days). All 240 CVM `PROVISIONAL` filings (`revision_seq = 1`) are strictly superseded by `FINAL_AUDITED` (`revision_seq = 2`).

### B5. Gates A–E Summary
- **Gate A (Correctness):** PASS on all committed figures, parameters, valid routes, and diagnostics (minor note: unseeded illustrative GBDT shortcut point estimates).
- **Gate B (Decisive facts present / vocabulary):** FAIL on Supplementary Q2 — the CY 2027 single-stock fill volatility convention (`rv_20d_pct = 22.0%` vs empirical `29.99%`) is absent from all shipped input files.
- **Gate C (Uniquely forced):** PASS for main call (`BRL 250M`), Supplementary Q1, and Supplementary Q3; **FAIL for Supplementary Q2** (`230.6 / 595.7` vs `350.0–363.7 / 711.3–728.9 bps/yr`, unfixable via band without admitting the raw-BTC GBDT wrong approach).
- **Gate D (Analytical hardness, not semantics):** PASS on all three core analytical layers (refuted rivals fail on empirical OOS diagnostics, not semantics); FAIL only on the unpinned Step 2 `rv_20d_pct` evaluation convention.
- **Gate E (Unambiguous goal/basis):** FAIL on Supplementary Q2 basis (`rv_20d_pct` valuation input unpinned).

---

## Fix

- **Where:** `input_files` (primary `SEND_BACK` fix) + minor `solution` (`submission.md`) wording cleanup.
- **Exact change — `input_files` (choose ONE of two clean WHAT pins to close Fork #23 without changing the call `BRL 250M`):**
  1. **Option A (Minimal policy/plan WHAT pin — preserves all current golden figures `230.6 / 595.7` exactly):**
     - In `pinheiros_2027_capacity_plan.xlsx` (`Policy_and_Forward_Curve`), either add a row `forward_basket_rv_20d_pct | 22 | % annualized | CY 2027 uniform equity basket 20d volatility benchmark (2026-12-31)` or update row 10's `governing_reference` to explicitly state it governs both mandate active volatility and single-stock CY 2027 execution-basket volatility; AND add one matching WHAT sentence in `Mandate_Capacity_Policy_2027.pdf` Sec 3/4: *"CY 2027 execution-basket adverse-selection projections evaluate single-stock 20-day realized volatility at the filed 31 December 2026 forward 20-day volatility benchmark (`22.0%` annualized)."* (Zero method leak; strictly pins the forward valuation input, identical to `forward_di1_selic_slope_bps = -110 bps`.)
  2. **Option B (Data-consistent regeneration — strongest realism, eliminates the index-vs-stock gap altogether):**
     - Regenerate `b3_institutional_fills_2023_2026.csv` so fill-level `rv_20d_pct` is centered around `macro.ibov_20d_rv_pct` (mean `~22.0%`, e.g., `clip(ibov_20d_rv_pct + noise, 10, 45)`), so evaluating at `forward_ibov_rv_20d_pct = 22.0%`, historical fill mean, per-ticker mean, and `ibov_20d_rv_pct`-aligned OLS ALL converge inside `[223.6, 237.5]` and `[577.8, 613.6]` naturally with no extra policy clause needed!
- **Exact change — `solution` (`submission.md` Step-by-Step, minor Rule 3 & Rule 6 cleanups):**
  1. Step 1 sub-step 3: specify *"on globally demeaned annualized daily squared active returns `(r_t - mean(r))^2 * 250`"* (so `b0 = 45.13, b1 = 0.0136, b2 = 94.68` rebuild verbatim).
  2. Step 3 sub-step 2: state the 1-line reservoir state law *"opening depth `R_1 = min(R_max, kappa * V_1)` and bar replenishment `R_b = min(R_max, R_{b-1,post} + rho * V_b)`"* (so `R_max, kappa, rho` rebuild verbatim without guessing).
  3. Step 1–3 illustrative GBDT shortcut mentions: state the exact `random_state` and feature/hyperparameter spec (or verify and align the three GBDT point numbers to a stated deterministic spec).
