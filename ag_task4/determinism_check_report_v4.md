# Holistic Audit v6 — Determinism Report (`ag_task4`, Architecture v4)

- **Audit date:** 2026-12-17
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, plus house rules and Gates A–E; difficulty / Part C / Part D not priced)
- **Workspace audited:** `/tmp/holistic-ag_task4-determinism-l0vcjdoo/` (isolated; only `audit_prompt.md`, `manifest.json`, and the 12 unpacked files under `inputs/` were read; all verification scripts executed inside `work/` via `python3 -I`)
- **Manifest MD5 checksums:**
  - `prompt.txt`: `73e533987e817573ddb68f2c560f20d5`
  - `target.zip`: `b1e5b426ce25165c100b7016fd4a2592`
  - `submission.md`: `fcda73a9b77897a4b7270d22f9604365`

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** **`DETERMINISTIC`**
- **Disposition:** **`FIX_NOW`** *(answer-block wording/claim polish in `submission.md` only; zero changes to `prompt.txt`, `target.zip`, any headline graded figure, any rubric band, or the Plan P2-Standard authorization)*
- **correctness:** `correct` (all 6 graded figures, all 6 Combine financial figures, and the Plan P2-Standard call reproduce independently and exactly from the 12 input files; two minor non-headline Alternatives Box diagnostic claims need exact wording alignment — see Fix section)
- **figures_checked:** `6` headline graded figures + `6` Combine financial figures + `1` plan authorization + `58` rival/valid/fork model variants and sub-step claims
- **mismatches:** `0` on headline graded figures or decision; `2` minor non-headline Alternatives Box claims (`composite structural error 8.3x / 15.3x` undefined formula; 1-factor correlated `228.0%` vs `224.1%–226.8%` reproduced) and `2` 0.01–0.05 pp non-headline rounding nuances (`22.6%` vs `22.65%` -> `22.7%` in Step 3.3 prose; `32.47%` vs `32.46%` in Valid Route #6)
- **decision_reproduces:** `true` (**Plan P2-Standard**, Band Profile `(1, 1, 1)`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks; every answer-changing rival across all 3 steps is ruled out by a quoted prompt/Charter rule and/or decisive data/econometric proof)
- **giveaways:** `none` (zero decisive figures, zero econometric method names, and zero solution leaks in `prompt.txt` or any of the 12 input files)
- **template_closeout_check (House Rule 8):** `PASS` (zero `F1`/`F2`/`F3` closed-archive checklists, drop-one lattice, Cartesian grid, or `0/N flips` boilerplate in `submission.md`)

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** Final Recommendation, Answers to Supplementary Questions, Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all present with computed values.
2. **Inputs belong to this task:** **PASS.** All 12 files in `inputs/` belong to the Rijn-Schie Metropolitan Spatial Planning Authority (RSMSA) 2027–2032 Deltalijn appraisal (`RSMSA-DL-2026-01`, `RSMSA-NET-2025-14`, `RSMSA-ENG-COST-2025`, `RSMSA-TOD-SPEC-2025`, Zuid-Holland COROPs CR26–CR31, 48 employment hubs, 30 residential wards, 20,000 municipal land auctions 2020–2025, 48 sub-regions × 50 quarters 2013Q2–2025Q3 × 8 Eurostat NACE sectors). All data dates sit strictly on or before the 2025-12-31 appraisal cutoff (`max` sale date `2025-12-23`, `max` CBS publication `2025-12-15`, `max` macro release `2025-11-06`, cycling cutoff `2025-11-30`, monument inspection `2025-12-05`).
3. **Gate B vocabulary grep:** Every distinctive term in Final Recommendation (`Plan P2-Standard`, `Core Rail`, `Outer Express BRT Feeder`, `Standard Commercial-Anchor TOD Land-Value Capture`, `6-Year Standard National Co-Financing`, `Full Dual-Branch Heavy Rail`, `Deficit-Grant Required`, `Accelerated 4-Year Growth Bond`, `Outer Polder Branch`, `Suburban Ring`, `openbare veiling bij opbod`, `Type-I`, `Eurostat NACE`) appears verbatim in `rsmsa_deltalijn_spatial_planning_framework.pdf` (and `Plan P3-0-2` follows the explicit hybrid charter formula in Charter §1.3).

---

## Part A: Solution Correctness (Independent Derivation & Comparison)

### A.1 Headline Graded Figures, Bands, and Combine Verification

| # | Deciding Item / Figure | Independent Derivation | Author Value | Author Band | Statutory Band / Cutoff | Match? |
|---|---|---|---|---|---|---|
| **Call** | **Authorized Corridor & Zoning Plan** | **Plan P2-Standard** `(1, 1, 1)` | **Plan P2-Standard** `(1, 1, 1)` | — | Band 1 on all 3 tracks (Charter §§1.2–1.3) | **EXACT** |
| **1a** | 2030 Core-to-Outer Polder Daily Commuting Gain | `46.583k/day` (obs base) / `46.555k/day` (mod base) | **46.58k/day** | `39.24–50.80k` | Band 1: `[35.0, 58.0)k` (margin `+11.58k` / `-11.42k`) | **EXACT** |
| **1b** | 2030 Core-to-Suburban Ring Daily Commuting Relief | `16.877k/day` (obs base) / `17.027k/day` (mod base) | **16.88k/day** | `14.10–18.50k` | Supplementary benchmark (Charter §2.2) | **EXACT** |
| **2a** | Dedicated Commercial-Office TOD Land-Value Uplift | `225.50%` (`beta_acc = 0.78680`, `da = 1.50`) | **225.5%** | `218.7–232.3%` | Band 1: `[190.0%, 260.0%)` (margin `+35.5 pp` / `-34.5 pp`) | **EXACT** |
| **2b** | Dedicated Residential Station-Hub Expected Land Value | `EUR 1,132.80/sqm` (arithmetic EV; `mu=6.9346, sig=0.44243`) | **EUR 1,133/sqm** | `EUR 1,099–1,167` | Supplementary benchmark (Charter §3.2) | **EXACT** |
| **3a** | Deltalijn Type-I Regional GVA Multiplier | `1.4187 EUR/EUR` | **1.419 EUR/EUR** | `1.376–1.461` | Band 1: `[1.26, 1.59)` (margin `+0.159` / `-0.171`) | **EXACT** |
| **3b** | Programme-Weighted Local Supply Retention | `32.750%` | **32.75%** | `26.78–38.81%` | Supplementary benchmark (Charter §4.2) | **EXACT** |
| **C1** | Direct Capital Programme (2027–2032, Band 1) | `EUR 1,450.00M` (`130.5+232.0+333.5+348.0+261.0+145.0`) | **EUR 1,450.0M** | — | Matches `deltalijn_engineering_cost_schedule.json` & `cbs_national_io_and_accounts.xlsx` | **EXACT** |
| **C2** | National Grant (55%) / Regional-Municipal Share (45%) | `EUR 797.50M` / `EUR 652.50M` | **EUR 797.5M / 652.5M** | — | Band 1 6-Year Co-Financing (`55.0%`) | **EXACT** |
| **C3** | Direct Programme GVA (`v_nat' * capex`) | `EUR 396.43M` | **EUR 396.4M** | — | Exact from `cbs_national_io_and_accounts.xlsx` | **EXACT** |
| **C4** | Cumulative Type-I Regional GVA (`v_nat' * L_reg * capex`) | `EUR 562.40M` (`396.43 * 1.41867`) | **EUR 562.4M** | — | Exact | **EXACT** |
| **C5** | Indicative Commercial-Office LVC Inflows | `EUR 76.00M` (`(1028.18 - 315.88) * 48.5 ha * 10,000 * 0.22`) | **EUR 76.0M** | — | Exact from `deltalijn_station_precinct_zoning_plan.json` | **EXACT** |

### A.2 Internal Consistency & Sub-Step Claim Reproduction

- **Cross-block consistency:** Every headline figure (`46.58`, `16.88`, `225.5`, `1,133`, `1.419`, `32.75`), every band, and the Plan P2-Standard authorization match identically across Final Recommendation, Supplementary Answers, Step-by-Step, and Combine.
- **Step 1 sub-step claims verified:**
  - Network counts: `48` hubs (`22` core `CORE_RDH`, `283,893` commuters), `30` wards (`11` inner, `13` Suburban Ring, `6` Outer Polder Branch), `1,440` OD pairs, `461,443` weekday commuters in both 2022 and 2025, `12,382` (`12.38k`) baseline core-to-outer, `107,066` (`107.07k`) baseline core-to-Suburban Ring, `352` upgraded 2022–2025 pairs with observed net shift `+93,527` (`+93.53k`): **ALL EXACT.**
  - Hurried/wrong claims: 8-basis truncated cubic-spline PPML with 5 quantile knots `[15, 30, 50, 70, 85]%` reproduces `R²_2025 = 0.941`, Gain `65.74k`, Relief `27.10k`, 2022–2025 shift RMSE `102.87`, `R²_upg = 0.9074`, close-pair congestion slope `-0.1338`, strict 2022→2025 OOS RMSE `127.56`, and `dLL = 7,405.2` nats vs LogNormal GH20 (**ALL EXACT to last digit**). Tanner-Gamma PPML (`66.00k`, `26.96k`, RMSE `98.31`), Exponential PPML (`78.18k`, `28.38k`, RMSE `260.28`), Observed-2025-flow Power-Law pivot (`90.51k`, `35.57k`, forward 2022→2025 pivot RMSE `109.67`), Unconstrained log-log FE pivot (RMSE `127.99`): **ALL EXACT.**
  - LogNormal GH20 parameters (`mu = -2.5940`, `sigma = 1.4643`), shift RMSE `36.66`, `R²_upg = 0.9882`, OOS RMSE `38.34`, congestion slope `+0.0078`, Pooled 2022+2025 (`46.68k`, `17.14k`), Latent-Class K=4 (`46.73k`, `17.01k`), Gamma mixed logit (`41.50k–41.73k` and `14.97k–15.05k` depending on quadrature vs author `41.55k`/`14.98k`): **ALL REPRODUCE.**
- **Step 2 sub-step claims verified:**
  - Counts: `20,000` auctions (`5,000` Office, `6,085` Logistics, `8,915` Residential), `642` pre-2021 `EUR_PER_ARE` records, total area `3,170.5 ha`: **ALL EXACT.**
  - Hurried/wrong claims: Stratified linear OLS own-shifter (`78.8%`, `EUR 890`), Binary Heckman ML all-cov (`34.2%`, `EUR 1,242`, leakage `0.2261`), Binary Heckman 2-Step own (`177.0%`, `EUR 514`), First-Price $B_{(1)}$ 3-sector MLE own (`171.8%`, `EUR 662`, all-cov leakage `0.0558`), Office OLS cross-sector t-stats (`t = 28.51` Freight, `t = 41.70` Park, mean leakage `0.1798`): **ALL EXACT.**
  - $B_{(2)}$ Normal MLE own-shifter: `dLL = +3,987.56` (`LR = 7,975.12`), Office slope `0.78680`, Residential params (`6.56585`, `0.24652`, `0.16644`, `0.45714`, `0.44243`), All-cov $B_{(2)}$ MLE (`223.0%`, `EUR 1,132.5` -> `1,133`, leakage `0.0063`): **ALL EXACT.**
  - **Minor non-headline discrepancy #1 (Alternatives Box Valid Route #4):** Author lists Correlated 1-Factor Trivariate-Normal $B_{(2)}$ MLE at `228.0%` and `EUR 1,132/sqm`. Our analytic-gradient GH12 1-factor MLE reproduces `224.1%` / `EUR 1,130.8` (equal loading, `lam = 0.0470`, `LL = -18,581.2`) and `226.8%` / `EUR 1,131.2` (3 sector loadings, `LL = -18,579.9`). Both sit well inside the bands (`218.7–232.3%`, `EUR 1,099–1,167`) and Band 1 (`190–260%`), but the exact figure `228.0%` should be aligned to the explicitly defined factor specification.
- **Step 3 sub-step claims verified:**
  - Counts: `23,043` raw panel rows, `3,843` `PROVISIONAL` dropped, `19,200` `DEFINITIVE` (`48 × 50 × 8`), `22.0%` employment share (`1,815.0k / 8,250.0k`): **ALL EXACT.**
  - Hurried/wrong claims: SLQ (`3.575`, `98.88%`), FLQ $\delta=0.30$ (`2.499`, `81.26%`, `off_RMS = 0.1021`), LOO-mean OLS (`1.843`, `67.29%`, `off_RMS = 0.1272`), Row-normalized `A_off` OLS (`1.628`, `54.34%`, `off_RMS = 0.0822`), Unnormalized `A_off` OLS (`2.070`, `68.55%`): **ALL EXACT.**
  - Valid structural variants: 2-Way FIML (`1.4187` -> `1.419`, `32.75%`, `off_RMS = 0.0187`), Off-diagonal shock decorrelation GMM (`1.4181` -> `1.418`, `32.71%`), First-Differenced Q-demeaned MLE (`1.4043` -> `1.404`, `32.4625%` -> `32.46%` vs author `32.47%` — 0.01 pp rounding nuance). Also Step 3.3 descriptive prose quotes tradable retention `22.6 to 41.2 percent`, whereas bounded `[0.02, 1.00]` FIML gives `r_0 = 0.226528` (`22.7%`; unbounded `[0, 1.5]` gives `0.2258` = `22.6%`).
  - **Minor non-headline discrepancy #2 (Alternatives Box Wrong Approaches #1 & #2 — House Rule 3):** Author asserts `composite structural error 8.3x the structural model` (Row-Norm OLS) and `composite structural error 15.3x higher` (LOO-Mean OLS), without defining the formula for "composite structural error". Standard defined ratios against 2-way FIML are: off-diagonal shock RMS correlation (`4.4x` and `6.8x`), off-diagonal covariance RMS (`8.9x` and `13.3x`), relative Frobenius covariance reconstruction error (`15.3x` and `31.1x`), and log-likelihood deficit (`211.5` nats and `537.4` nats). Because "composite structural error" is undefined and does not reproduce cleanly from a single named statistic, this is flagged as a `FIX_NOW` wording cleanup in `submission.md`.

---

## Part B: Determinism, Full Adversarial Rival Battery, and Giveaway Audit

### B.1 Step 1 — Complete Adversarial Specification & Rival Table (27 Models Run in Code)

| Specification | Class | 2030 Gain (obs / mod, k/day) | 2030 Relief (obs / mod, k/day) | 22–25 Upgraded RMSE | 2025 LL | Congestion Slope | Corridor Band | Inside Bands? (`39.24–50.80` / `14.10–18.50`) | Pin / Refutation |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| **LogNormal Mixed-Logit GH20 (Golden)** | Valid (Primary) | **46.58 / 46.55** | **16.88 / 17.03** | **36.66** (OOS **38.34**) | **-1,381,810.3** | **+0.0078** | **Band 1** | **YES / YES** | Best 22–25 validation (Charter §2.3) |
| LogNormal Mixed-Logit GH48 | Valid | 46.58 / 46.55 | 16.87 / 17.03 | 36.74 | -1,381,808.9 | +0.0074 | **Band 1** | **YES / YES** | Converged quadrature |
| Obs-Flow LogNormal GH20 Pivot | Valid | 46.41 / 46.41 | 16.96 / 16.96 | 25.28 (fwd 48.21) | — | 0.0000 | **Band 1** | **YES / YES** | Valid non-IIA pivot |
| Pooled 2022+2025 LogNormal GH20 | Valid | 46.68 / 46.74 | 17.14 / 17.07 | 37.13 | -1,381,824.5 | +0.0067 | **Band 1** | **YES / YES** | Valid pooled estimation |
| 2022-Only OOS LogNormal GH20 | Valid | 46.84 / 47.01 | 17.47 / 17.14 | OOS 38.34 | — | — | **Band 1** | **YES / YES** | Strict OOS validation |
| Latent-Class Logit K=3 | Valid | 47.02 / 47.09 | 17.09 / 17.39 | 38.23 | -1,381,838.9 | +0.0075 | **Band 1** | **YES / YES** | Valid discrete mixing |
| Latent-Class Logit K=4 (Box #1) | Valid | 46.73 / 46.77 | 17.01 / 17.24 | 36.79 (OOS 38.46) | -1,381,806.7 | +0.0071 | **Band 1** | **YES / YES** | Matches Box #1 |
| Latent-Class Logit K=5 | Valid | 46.93 / 46.94 | 17.02 / 17.19 | 36.69 | -1,381,802.7 | +0.0071 | **Band 1** | **YES / YES** | Valid discrete mixing |
| Gamma Mixed-Logit (GL60 / Midpt20) | Valid (Box #2) | 41.73 / 41.50 | 15.05 / 14.97 | 49.70 | -1,382,180.9 | +0.0214 | **Band 1** | **YES / YES** | Inside both bands |
| MC-500 LogNormal (Seeds 101 / 202 / 303) | Valid (Seed test) | 45.57 / 45.84 / 46.55 | 16.54 / 16.59 / 16.83 | ~37 | — | — | **Band 1** | **YES / YES** | Seed-invariant |
| LogNormal Mixed-Logit on `log(T)` | Inferior non-IIA | 47.62 | 18.55 | **85.40** | -1,384,522.3 | — | **Band 1** | YES / -0.05k | Ruled out by §2.3 (RMSE 85.40 vs 36.66; dLL -2,712) |
| **8-Basis Cubic-Spline PPML (5 quant knots)** | **Strongest Rival** | **65.74 / 68.11** | **27.10 / 26.48** | **102.87** (OOS **127.56**) | -1,389,215.5 | **-0.1338** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 (2.8x RMSE; dLL -7,405) |
| 8-Basis Cubic-Spline Obs-Flow Pivot | Rival | 79.14 | 31.14 | 65.21 (bwd) | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Charter §2.3 (RMSE 65.2 vs 25.3/36.7) |
| Tanner-Gamma PPML (2-way FE) | Rival | 66.00 / 68.68 | 26.96 / 26.69 | **98.31** (OOS 114.56) | -1,389,543.7 | -0.1481 | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Tanner-Gamma Obs-Flow Pivot | Rival | 81.32 | 31.86 | 61.38 (bwd) | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Power-Law PPML (2-way FE) | Rival | 68.88 / 72.35 | 27.70 / 28.24 | **100.14** | -1,390,000.1 | -0.1577 | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Power-Law Obs-Flow Pivot | Rival | 90.51 | 35.57 | **109.67** (fwd) | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Exponential PPML (2-way FE) | Rival | 78.18 / 83.81 | 28.38 / 34.01 | **260.28** | -1,407,101.3 | -0.2825 | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Exponential Obs-Flow Pivot | Rival | 124.47 | 49.48 | 206.88 (bwd) | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Origin-Slope PPML (linear T / log T) | Rival | 96.23 / 67.88 | 36.11 / 26.71 | **251.89 / 108.98** | -1,404,447 / -1,386,943 | -0.246 / -0.088 | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Nested Logit (3 zone nests: lin T / log T) | **Strong Rival** | 70.49 / 65.08 | 23.66 / 25.33 | **268.94 / 99.06** | -1,400,320 / -1,388,936 | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 (2.7x RMSE; dLL -7,126) |
| Pair-FE 2-Period Pivot (8-Spline, fit on 22→25) | **Strong Rival** | **101.77** | 40.14 | **100.32** (5-CV **106.57**) | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Even fit directly on 22→25, IIA fails §2.3 (RMSE >100) |
| Pooled 22+25 PPML (Tanner / 8-Spline) | Rival | 62.44 / 62.58 | 26.28 / 26.96 | **99.47 / 102.43** | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Panel DiD Pivot (linear dT / log dT) | Rival | 69.18 / 67.22 | 27.48 / 26.40 | **325.28 / 143.47** | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + Charter §2.3 |
| Unconstrained 2-way FE Log-Log (direct / pivot) | Wrong constraint | 97.54 / 109.40 | -1.02 / 0.00 | **174.02 / 127.99** | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Prompt + §2.1 (violates fixed hub totals: 550,584 vs 461,443) |
| Doubly-Constrained IPF (Power / Tanner) | Wrong constraint | **21.50 / 20.46** | 9.89 / 9.41 | **273.11 / 261.89** | — | — | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Prompt + §2.1 ("ward totals respond freely... neither freezing 2025 ward housing totals") |
| All 48 Hubs (instead of 22 CORE_RDH) | Wrong population | 48.28 | — | — | — | — | Band 1 | YES | **PINNED:** Charter §2.1 ("22 Rotterdam-Delft-Haaglanden core employment hubs") |

### B.2 Step 2 — Complete Adversarial Specification & Rival Table (24 Models Run in Code)

| Specification | Class | Office Uplift (%) | Res Hub EV (EUR/sqm) | Log-Lik | Cross-Sector Leakage | TOD Band | Inside Bands? (`218.7–232.3%` / `1,099–1,167`) | Pin / Refutation |
|---|---|---:|---:|---:|---:|---|---|---|
| **$B_{(2)}$ Normal MLE (Own-shifter, Golden)** | Valid (Primary) | **225.5%** | **1,132.8** (`1,133`) | **-18,581.5** | — | **Band 1** | **YES / YES** | Exact ascending-auction $B_{(2)}$ likelihood (Charter §3.3) |
| $B_{(2)}$ Normal MLE (All-Covariate, Box #3) | Valid | **223.0%** | **1,132.5** (`1,133`) | -18,577.2 | **0.0063** | **Band 1** | **YES / YES** | Zero leakage; inside both bands |
| $B_{(2)}$ Normal MLE (Area-Weighted) | Valid | 226.2% | 1,127.5 (`1,128`) | — | — | **Band 1** | **YES / YES** | Weighting invariant |
| $B_{(2)}$ Normal MLE (Drop 642 Are rows) | Valid sensitivity | 225.6% | 1,134.0 (`1,134`) | — | — | **Band 1** | **YES / YES** | Conversion preferred by §3.3; insensitive |
| $B_{(2)}$ Normal MLE (+Quadratic Access) | Valid | 223.6% | 1,132.7 (`1,133`) | -18,580.1 | — | **Band 1** | **YES / YES** | `dLL = +1.45` (3 df, insignificant) |
| $B_{(2)}$ Normal MLE (+Year FEs, eval 2025) | Valid | 225.4% | 1,143.1 (`1,143`) | -18,572.0 | — | **Band 1** | **YES / YES** | `dLL = +9.46` (15 df, insignificant) |
| $B_{(2)}$ Normal MLE (+18 District FEs) | Valid | 225.9% | 1,133.5 (`1,134`) | -18,554.9 | — | **Band 1** | **YES / YES** | `dLL = +26.6` (51 df, insignificant) |
| $B_{(2)}$ 1-Factor Correlated (equal `lam`) | Valid (Box #4) | 224.1% | 1,130.8 (`1,131`) | -18,581.2 | — | **Band 1** | **YES / YES** | `lam = 0.047`; `dLL = +0.3` (independent bids confirmed) |
| $B_{(2)}$ 1-Factor Correlated (3 `lam_j`) | Valid (Box #4) | 226.8% | 1,131.2 (`1,131`) | -18,579.9 | — | **Band 1** | **YES / YES** | `dLL = +1.6` (3 df, insignificant) |
| $B_{(2)}$ Student-t MLE (`df = 8 / 15 / 30 / 100`) | Valid | 224.7 / 225.4 / 225.5 / 225.5% | 1,143 / 1,136 / 1,134 / 1,133 | -18,677 to -18,582 | — | **Band 1** | **YES / YES** | Tail-robust; Normal wins LL by +6.6 to +95.8 nats |
| $B_{(2)}$ Logistic MLE | Valid | 224.6% | 1,145.7 (`1,146`) | -18,696.1 | — | **Band 1** | **YES / YES** | Distribution-robust; Normal wins LL by +114.6 nats |
| $B_{(2)}$ Normal MLE (Geometric Median fork) | Wrong metric | 225.5% | **1,027.2** | -18,581.5 | — | Band 1 | YES / NO | **PINNED:** Charter §3.2 ("arithmetic expected... not the geometric median") |
| $B_{(2)}$ Normal MLE (UNCONVERTED `EUR_PER_ARE`) | Data bug | **1,249.9%** | **2,983.1** | — | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 ("reported EUR per are divided by 100") |
| **First-Price $B_{(1)}$ 3-Sec MLE (Own)** | **Strongest Rival** | **171.8%** | **661.5** (`662`) | **-22,569.1** | — | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 (`openbare veiling bij opbod`) + **-3,987.6 nats** (`LR=7,975.1`) |
| First-Price $B_{(1)}$ 3-Sec MLE (All-Cov) | **Strong Rival** | **162.6%** | **680.4** (`680`) | -22,100.3 | **0.0558** | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 + -3,523 nats + 8.9x cross-sector leakage |
| Binary Heckman 2-Step (Own-shifter) | **Strong Rival** | **177.0%** | **513.8** (`514`) | — | — | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 (treats closing price as $V_w$, not $B_{(2)}$) |
| Binary Heckman ML (Own-shifter) | Rival | **150.2%** | **624.0** (`624`) | — | — | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 (wrong price equation $Y=V_w$) |
| Binary Heckman ML (All-Covariate) | Rival | **34.2%** | **1,241.8** (`1,242`) | — | **0.2261** | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 + 36x cross-sector leakage (`0.2261`) |
| Binary Heckman 2-Step (All-Covariate) | Rival | **34.9%** | **1,202.2** (`1,202`) | — | **0.2251** | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 + 36x cross-sector leakage (`0.2251`) |
| Lee (1983) MNL Selection (Own / All) | Rival | **169.8% / 68.4%** | **554 / 719** | — | — / **0.1699** | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 (treats $Y=V_w$) + cross-sector leakage |
| Stratified Linear OLS (Own / All) | Rival | **78.8% / 61.9%** | **890 / 967** | — | **0.1798** | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 + `t=28.51` Freight, `t=41.70` Park leakage |
| All-Feature Quadratic OLS | Rival | **62.7%** | **1,011** | — | — | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Charter §3.3 + runner-up price confounding |
| Naive 2-Bidder Right-Censored Tobit (Own) | Misspecified | **91.8%** | **1,238** | — | — | **Band 0 (FLIPS)** | NO / NO | **PINNED:** Standard auction math (3 bidders $\implies w\neq j$ is mixture of $V_j=Y$ and $V_j<Y$) |
| Binary Survival Probit (Own / All) | Misspecified | **1,173.3% / overflow** | **1,677 / overflow** | — | — / **16.36** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Standard math ($P(w=j\mid B_{(2)}=y)\neq S_j(y)$; blows up $\sigma$ to 1.40 / $\infty$) |

### B.3 Step 3 — Complete Adversarial Specification & Rival Table (24 Models Run in Code)

| Specification | Class | Type-I GVA Mult. | Local Retention (%) | Total GVA (EUR M) | Off-Diag Shock RMS Corr | Fin. Band | Inside Bands? (`1.376–1.461` / `26.78–38.81%`) | Pin / Refutation |
|---|---|---:|---:|---:|---:|---|---|---|
| **2-Way Leontief Precision MLE (`[0.02,1]`, Golden)** | Valid (Primary) | **1.4187** (`1.419`) | **32.75%** | **562.40** | **0.0187** | **Band 1** | **YES / YES** | Exact simultaneous-equations FIML (Charter §§4.1–4.3) |
| 2-Way FIML (Unbounded `[0, 1.5]`) | Valid | 1.4168 (`1.417`) | 32.67% | 561.67 | 0.0187 | **Band 1** | **YES / YES** | Lower bound 0.02 non-binding; upper bound trivial |
| Off-Diag Shock Decorrelation GMM (corr, Box #5) | Valid | 1.4181 (`1.418`) | 32.71% | 562.16 | 0.0187 | **Band 1** | **YES / YES** | Matches Box #5 |
| Off-Diag Shock Decorrelation GMM (cov) | Valid | 1.4149 (`1.415`) | 32.62% | 560.91 | 0.0204 | **Band 1** | **YES / YES** | Valid GMM weighting |
| Macro-Regressed + Subzone-FE Leontief MLE | Valid | 1.4152 (`1.415`) | 32.58% | 561.03 | 0.0185 | **Band 1** | **YES / YES** | Uses `nl_macro_business_cycle_index.tsv` directly |
| First-Differenced (Q-demeaned) MLE (Box #6) | Valid | 1.4043 (`1.404`) | 32.46% | 556.70 | 0.0194 | **Band 1** | **YES / YES** | Matches Box #6 (0.01 pp rounding note) |
| First-Differenced (2-Way demeaned) MLE | Valid | 1.4043 (`1.404`) | 32.46% | 556.70 | 0.0194 | **Band 1** | **YES / YES** | Identical to Q-demeaned FD |
| Min-Distance Covariance Matching (Frobenius) | Valid | 1.4171 (`1.417`) | 32.75% | 561.78 | 0.0200 | **Band 1** | **YES / YES** | Valid covariance structure estimator |
| Min-Distance Precision Matching | Valid | 1.4018 (`1.402`) | 32.29% | 555.72 | 0.0208 | **Band 1** | **YES / YES** | Valid precision matching estimator |
| Min-Distance Correlation Matching | Valid | 1.3841 (`1.384`) | 30.84% | 548.70 | 0.0306 | **Band 1** | **YES / YES** | Inside both bands |
| Uncleaned Vintage (Avg Prov+Def) FIML | Wrong vintage | 1.4192 | 32.84% | 562.62 | 0.0184 | Band 1 | YES / YES | **PINNED:** Charter §4.3 (`DEFINITIVE` only; benign sensitivity) |
| Type-I Output Multiplier (wrong formula fork) | Wrong metric | 1.4236 | — | — | — | Band 1 | YES | **PINNED:** Charter §4.1 (exact GVA multiplier formula) |
| COROP-Aggregated (6×50) 2-Way FIML | Wrong grain | 1.3588 | 27.35% | 538.67 | 0.0562 | **Band 1** | NO (-0.017) / YES | **PINNED:** Charter §4.3 (sub-region grain, 48 subzones; loses 87.5% obs, 3x off_RMS) |
| **Row-Normalized $A_{\text{off}}$ Panel OLS** | **Strongest Rival** | **1.6276** (`1.628`) | **54.34%** | 645.24 | **0.0822** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Simultaneity bias + 4.4x off_RMS + **dLL -211.5 nats** |
| **Uniform-Scalar FIML (1 param)** | **Strong Rival** | **1.6220** (`1.622`) | **52.58%** | 643.03 | **0.0829** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Charter §4.2 ("sector-specific RPCs") + **LR = 431.32** (df=7, $p<10^{-88}$) |
| **Quarter-Only Demeaned FIML (no subzone FE)** | **Strong Rival** | **1.7221** (`1.722`) | **50.28%** | 682.67 | **0.1426** (on $\Sigma_q$) | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Subzone FE F-tests `F=6.0–76.9` ($p\le 1.5\times10^{-32}$) + dLL -69.0 |
| Subzone-Only Demeaned FIML (no Q FE / macro) | Rival | **1.8672** | **58.73%** | 740.21 | **0.1677** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Quarter FE F-tests `F=8.9–68.1` ($p\le 2.4\times10^{-57}$); `corr(q,macro)=0.95–0.99` |
| Raw Undemeaned FIML | Rival | **2.0370** | **65.34%** | 807.53 | **0.2254** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Both FE F-tests overwhelmingly reject zero FEs |
| First-Diff (NO Q-demeaning) FIML | Rival | **1.9272** | **62.45%** | 763.99 | **0.1820** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Leaves common national business cycle unremoved |
| Leave-One-Out Mean Panel OLS | Rival | **1.8431** (`1.843`) | **67.29%** | 730.65 | **0.1272** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Simultaneity bias + wrong weights + 6.8x off_RMS + **dLL -537.4 nats** |
| Unnormalized $A_{\text{off}}$ Panel OLS | Rival | **2.0696** (`2.070`) | **68.55%** | 820.44 | **0.0731** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Simultaneity bias + 3.9x off_RMS + **dLL -223.4 nats** |
| Diagonal-Adjusted $A_{\text{off}}$ OLS | Rival | **1.9144** | **62.22%** | 758.94 | **0.0618** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Simultaneity bias + 3.3x off_RMS + **dLL -145.9 nats** |
| Non-Survey FLQ (`delta = 0.25 / 0.30 / 0.35`) | Rival | **2.690 / 2.499 / 2.305** | 85.6 / 81.3 / 76.6% | 914–1,066 | **0.096–0.107** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Charter §4.2 ("measured empirically from CBS panel, rather than... location quotients") |
| Non-Survey Matrix CILQ-FLQ (`delta = 0.25 / 0.30`) | Rival | **2.270 / 2.129** | — | 844–900 | — | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Charter §4.2 (explicitly rules out non-survey LQ proxies) |
| Non-Survey SLQ | Rival | **3.5747** (`3.575`) | **98.88%** | 1,417.13 | **0.1246** | **Band 2 (FLIPS)** | NO / NO | **PINNED:** Charter §4.2 + 6.7x off_RMS |

---

### B.4 Mandatory 12+ Row Semantic Fork List (All Run in Code)

| # | Fork Dimension | Golden Choice | Alternative Tested | Figure(s) Under Alternative | Leaves Band? | Flips Call? | Pin / Status |
|---|---|---|---|---|---|---|---|
| 1 | **Population (Step 1)** | 22 `CORE_RDH` hubs → 6 Outer Polder wards | All 48 hubs → 6 Outer Polder wards | Gain `48.28k` (vs `46.58k`) | No (`39.24–50.80`) | No (Band 1) | **Stated** (Charter §2.1: "22 Rotterdam-Delft-Haaglanden core employment hubs") |
| 2 | **Margin Constraint (Step 1)** | Origin-constrained (fixed 2025 hubs, free wards) | Doubly-constrained IPF / Unconstrained log-log | `20.46–21.50k` (IPF) / `97.54–109.40k` (Uncon.) | **Yes** | **Yes** (Band 0 / Band 2) | **Stated** (`prompt.txt` & Charter §2.1: "hold 2025 hub employment fixed while residential ward totals respond") |
| 3 | **Baseline in $\Delta F$ (Step 1)** | Observed 2025 counts (`12.38k`, `107.07k`) | Model-predicted 2025 counts | Gain `46.55k`, Relief `17.03k` | No | No (Band 1) | **Benign** (0.03k / 0.15k delta; both inside bands) |
| 4 | **Window / Fitting Sample (Step 1)** | 2025 cross-section | Pooled 2022+2025 / 2022-only OOS | `46.68k`/`17.14k` (pool); `46.84k`/`17.47k` (2022) | No | No (Band 1) | **Benign** (all inside bands & Band 1) |
| 5 | **Estimator Family & Neighbour (Step 1)** | LogNormal Mixed-Logit GH20 | 8-Spline PPML / Nested Logit / Pair-FE Pivot / LC-4 / Gamma | `65.74k`/`65.08k`/`101.77k` (IIA); `46.73k`/`41.73k` (non-IIA) | **Yes** (IIA) / No (non-IIA) | **Yes** (IIA→Band 2) / No | **Stated + Forced** (`prompt.txt` & Charter §2.3: 2022–2025 shift RMSE `36.7–49.7` vs `99–103`) |
| 6 | **Travel-Time Column (Step 1)** | Peak rail/transit (`tau_peak_min_2025/2030`) | Off-peak highway road time (`tau_offpeak_road_min_2025`) | No 2030 rail column exists for road | N/A | N/A | **Stated** (Charter §2.1: "excluding off-peak highway road times") |
| 7 | **Unit Conversion (Step 2)** | Convert 642 `EUR_PER_ARE` (`/ 100`) | Drop 642 rows / Forget `/ 100` | `225.6%`/`1,134` (drop); `1,249.9%`/`2,983` (unconv.) | No (drop) / **Yes** (unconv.) | No / **Yes** (Band 2) | **Stated** (Charter §3.3: "reported EUR per are divided by 100") |
| 8 | **Auction / Estimator Family (Step 2)** | 3-Sector $B_{(2)}$ Ascending-Auction MLE | First-Price $B_{(1)}$ / Heckman / OLS / Survival Probit / Tobit | `34.2%–177.0%` (Band 0); `1,173%` (Surv. Probit) | **Yes** | **Yes** (Band 0 / Band 2) | **Stated + Forced** (Charter §3.3 `openbare veiling bij opbod` + `LR=7,975.1` + leakage `0.1798→0.0063`) |
| 9 | **Distributional / Weight / FE Variants (Step 2)** | Unweighted Normal Own-Shifter $B_{(2)}$ | All-Cov / Area-Wtd / 1-Factor / Student-t / Logistic / Year+Dist FEs | Uplift `223.0%–226.8%`; Res EV `EUR 1,128–1,146` | No | No (Band 1) | **Benign** (all 10 valid variants inside both bands) |
| 10 | **Location vs Expectation (Step 2)** | Arithmetic expected value $\exp(\mu + \frac{1}{2}\sigma^2)$ | Geometric median $\exp(\mu)$ | Res `EUR 1,027/sqm` (vs `1,133`) | **Yes** | No | **Stated** (Charter §3.2: "arithmetic expected equilibrium land value... not the geometric median") |
| 11 | **Data Source / Estimator Family (Step 3)** | Empirical 2-Way Leontief Precision MLE | SLQ / FLQ / Row-Norm & LOO Panel OLS / Uniform-Scalar FIML | Mult `1.622–3.575`, Ret `52.6%–98.9%` | **Yes** | **Yes** (Band 2) | **Stated + Forced** (Charter §4.2 rules out LQ & uniform scalar; simultaneity bias + `off_RMS` + `LR=431.3`) |
| 12 | **Panel Demeaning & Grain (Step 3)** | 48-Subzone 2-Way FE (`DEFINITIVE`) | Macro-Reg / Q-demeaned FD / Min-Dist / Quarter-only / COROP-6 | Valid `1.384–1.418`; Q-only `1.722`; COROP `1.359` | No (valid) / **Yes** (Q-only, COROP) | No / **Yes** (Q-only→Band 2) | **Stated + Forced** (Charter §4.3 sub-region grain & `DEFINITIVE`; F-tests `p ≤ 1.5e-32`) |
| 13 | **Multiplier Formula & Bounds (Step 3)** | Type-I GVA Multiplier, `r_k in [0.02, 1.00]` | Type-I Output Multiplier / Unbounded `[0, 1.5]` | Output `1.424`; Unbounded `1.417` (`32.67%`) | No | No (Band 1) | **Stated** (Charter §4.1 exact GVA formula; `0.02` non-binding) |
| 14 | **Stochastic Integration Seeds (Step 1)** | Deterministic 20-node Gauss-Hermite | Monte Carlo 500 draws (seeds `101, 202, 303`) | `45.57k`, `45.84k`, `46.55k` (Rel `16.54–16.83k`) | No | No (Band 1) | **Deterministic primary; seed-robust across MC draws** |

---

### B.5 Convention Check, Prompt-Instruction Replay & Giveaway Audit

1. **Convention Check (Part B.5):**
   - Step 1 fixed-hub / free-ward conservation: **Stated** (`prompt.txt`, Charter §2.1).
   - Step 1 model selection by 2022–2025 timetable shift reproduction: **Stated** (`prompt.txt`, Charter §2.3) and **Forced** by 2.8x RMSE gap (`36.66` vs `98.31–102.87`) and 7,405-nat LL gap.
   - Step 1 Suburban Ring relief definition (`2025 - 2030`, 22 core hubs → 13 Suburban Ring wards): **Stated** (Charter §2.2).
   - Step 2 exclusionary single-use valuation targets and coordinates: **Stated** (Charter §§3.1–3.2, `deltalijn_station_precinct_zoning_plan.json`).
   - Step 2 arithmetic expectation (not geometric median): **Stated** (Charter §3.2).
   - Step 2 open ascending auction (`openbare veiling bij opbod`, closes at last competing bidder's withdrawal price) & `EUR_PER_ARE / 100`: **Stated** (Charter §3.3, Capacity Brief §2) and **Forced** by `LR = 7,975.1` and cross-sector leakage (`0.1798 → 0.0063`).
   - Step 3 Type-I GVA multiplier formula, empirical CBS output-panel measurement (no non-survey LQ proxies), sector-specific RPCs, `DEFINITIVE` vintage only: **Stated** (Charter §§4.1–4.3) and **Forced** by panel FE F-tests (`p ≤ 1.5e-32`), `LR = 431.3` vs uniform scalar, and simultaneous-equations shock decorrelation (`0.0187` vs `0.062–0.127`).
   - Scope exclusions (recreational cycling counters, heritage monuments, off-peak highway road times): **Stated** (Charter §§1.4, 2.1).
   - **Result:** `0` unstated rules, `0` contradicted rules, `0` inter-document conflicts.

2. **Prompt-Instruction Replay (Part B.6) & Population as Named (House Rule 4):**
   - Sentence 1 (*"Which 2027-2032 Deltalijn corridor phasing and station-precinct zoning plan should the Rijn-Schie metropolitan board authorize?"*): Literal solver evaluates the Charter §1.2 statutory band triple and outputs Plan P2-Standard. Author matches literally.
   - Sentence 2 (*"Capital programming needs a workbook for the docket and a CSV phasing schedule for the annual buildout, and budget review needs a short slide deck on the plan's tradeoffs."*): Literal solver produces the 3 Charter §5 deliverables aligned with the Plan P2-Standard EUR 1,450.0M schedule. Author matches literally.
   - Sentence 3 (*"Base the call on 2030 Outer Polder Branch commuting forecasts, station-precinct land values, and the regional gross value added multiplier."*): Literal solver computes the 3 primary Charter benchmarks (and their paired operational metrics in Charter §§2.2, 3.2, 4.2 for the required docket schedules). Author matches literally. *(Note: `prompt.txt` names the 3 broad pillars while Charter §§2.1–4.2 and §5 explicitly define all 6 figures and their schedules; no contradiction or ambiguity exists.)*
   - Sentence 4 (*"For 2030 commuting, hold 2025 hub employment fixed while residential ward totals respond, and select the forecast model that best reproduces the observed 2022-2025 timetable acceleration shifts."*): Literal solver runs origin-constrained models and validates against the 352 upgraded 2022–2025 pairs, rejecting all IIA models/pivots (RMSE `98–325`) and selecting non-IIA random-coefficient / latent-class choice (`RMSE 36.66–38.46`, OOS `38.34`). Author matches literally.

3. **Charter Giveaway Audit (Part B.11):**
   - **Charter §§2.1–2.3 & `prompt.txt`:** Pin *what* is conserved (fixed 2025 hub employment, free ward totals), *what* is measured (Core-to-Outer gain, Core-to-Suburban Ring relief), and *how* competing models are selected (reproducing observed 2022–2025 shifts). **Zero mention** of IIA, mixed logit, random coefficients, LogNormal, Gauss-Hermite, or latent classes.
   - **Charter §§3.1–3.3:** Pin *what* is valued (exclusionary single-use Office uplift and Residential arithmetic expected value) and the factual institutional auction rule (`openbare veiling bij opbod` closing at the last competing bidder's withdrawal price). **Zero mention** of second-order statistics, competing risks, MLE, Heckman, OLS bias, or exclusion leakage.
   - **Charter §§4.1–4.3:** Pin *what* is computed (Type-I GVA multiplier formula, empirical CBS output-panel sector RPCs rather than non-survey LQs, `DEFINITIVE` vintage). **Zero mention** of simultaneity bias, precision matrix, Jacobian, FIML, GMM, or two-way demeaning.
   - **File scan:** Zero decisive figures or method keywords appear in any input file. `cbs_national_io_and_accounts.xlsx` has uncached formula values (minor hygiene note only; raw numeric inputs and formulas are intact and clean).

4. **Margin & Reproducibility (Part B.7 & B.9):**
   - **Step 1 margin:** Top-validating models (`RMSE < 39`) span `46.41–47.02k` (spread `0.61k`); all valid non-IIA models including Gamma MXL span `41.50–47.02k` (spread `5.52k`). Gap to upper Band 1 threshold (`58.0k`) is `10.98k` (`11.42k` from golden); gap to lower threshold (`35.0k`) is `6.50k` (`11.58k` from golden). **Zero valid variants cross.**
   - **Step 2 margin:** All 10 valid $B_{(2)}$ variants span `223.0%–226.8%` (spread `3.8 pp`). Gap to lower threshold (`190.0%`) is `33.0 pp` (8.7x spread); gap to upper threshold (`260.0%`) is `33.2 pp` (8.7x spread). **Zero valid variants cross.**
   - **Step 3 margin:** All 9 valid sub-region structural estimators span `1.384–1.419` (spread `0.035`). Gap to lower threshold (`1.26`) is `0.124` (3.5x spread); gap to upper threshold (`1.59`) is `0.171` (4.9x spread). **Zero valid variants cross.**
   - **Reproducibility:** All three primary estimators are deterministic (no RNG). Stochastic MC-500 verification across seeds `101, 202, 303` yields `45.57k / 16.54k`, `45.84k / 16.59k`, `46.55k / 16.83k` — all inside bands and Band 1.

---

## Fix (`FIX_NOW` — Answer-Block Wording Polish Only)

- **prompt:** `none` (clean, pinned, giveaway-free)
- **input_files:** `none` (clean, consistent, giveaway-free)
- **solution (`submission.md` only):**
  1. **Alternatives Box — Tempting Wrong Approaches #1 & #2 (undefined "composite structural error 8.3x / 15.3x"):**
     - Replace `(composite structural error 8.3x the structural model)` with `(4.4x higher off-diagonal shock RMS correlation and 211.5-nat log-likelihood deficit versus the structural model)`.
     - Replace `(composite structural error 15.3x higher)` with `(6.8x higher off-diagonal shock RMS correlation and 537.4-nat log-likelihood deficit for LOO-mean OLS, and 5.5x higher off-diagonal shock RMS correlation and 533.2-nat deficit for FLQ)`.
  2. **Alternatives Box — Valid Route #4 (1-Factor Correlated $B_{(2)}$ exact figure):**
     - Align `228.0 percent` and `EUR 1,132 per square meter` to the exact converged analytic-gradient 1-factor specification (`226.8 percent` and `EUR 1,131 per square meter` for 3 sector loadings, or `224.1 percent` and `EUR 1,131 per square meter` for an equal common factor loading; both well inside bands `218.7–232.3%` and `EUR 1,099–1,167`).
  3. **Minor 0.01–0.05 pp rounding & reproducibility clarifiers (non-headline):**
     - Step 3.3 prose: update `22.6 to 41.2 percent` to `22.7 to 41.2 percent` (exact bounded `[0.02, 1.00]` FIML gives `r_0 = 22.65%`).
     - Alternatives Box Valid Route #6: update `32.47 percent` to `32.46 percent` (exact Q-demeaned FD MLE gives `32.4625%`).
     - Step 1.2 prose (optional): note `5 quantile interior knots (15th/30th/50th/70th/85th percentiles)` for the 8-basis cubic-spline PPML and `forward 2022-to-2025 pivot RMSE 109.67` for the power-law pivot so independent reviewers reproduce `65.74`, `27.10`, `102.87`, and `109.67` on first run.
