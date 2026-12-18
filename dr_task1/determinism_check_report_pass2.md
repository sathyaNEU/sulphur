# Determinism Check Report (Pass 2): `dr_task1`

- **Audit Mode:** Holistic Audit v6 (Pre-Platform Determinism Mode: Step 0, Part A, Part B, Gates A to E, Client Policy Rules 8 to 10)
- **Workspace:** `/tmp/holistic-dr_task1-determinism-3yj11u8s` (17 shipped input files, isolated `python3 -I` derivation)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `33285bbcd128048eddefaec2a6543463`
  - `target.zip`: `3e1605145632ab65c0157cec035c0ff0`
  - `submission.md`: `c13bc7b310222d03f2e83e00195c158b`

## Executive Verdict and Audit Lines

- **Verdict:** `DETERMINISTIC` (the committed recommendation **Authorize CHF 140 million** is 100% forced across all 1,530 arbitrage-free valid-route and strongest-rival combinations, including simultaneous 3-way extreme corners; every headline, supplementary, diagnostic, placebo, markout, valid-route, and wrong-approach figure reproduces from `target/`; however, the stated supplementary bands in `submission.md` for Steps 2 and 3 are narrower than the strongest standard rivals, and several minor self-rebuild wording details in `submission.md` need tightening).
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` ONLY; **zero changes** required to `prompt.txt` or `target.zip`).
- **correctness:** `pass_with_minor_notes` (all 58 checked figures reproduce from `target/` to reported rounding, with 1 minor cross-reference mismatch in Combine Flip 2: `+292.51` uses `d=0.50` single-stock AC without sector FE (`51.19` drag) while Step 2 quotes `d=0.48` AC with sector FE (`49.50` drag -> `+294.20`), plus minor precision/wording notes documented in Part A Step 6).
- **figures_checked:** `58` (all headline, supplementary, Combine, diagnostic, placebo, 5-day markout, billing-closure, historical 12m MAE, 6 Valid Routes, and 2 Wrong Approaches recomputed independently from raw input files).
- **mismatches:** `1 minor cross-reference` (Combine Flip 2 `+292.51` vs Step 2 AC+sector-FE `+294.20`, both clearing `+200.0` by >92 bps; plus 0.01 bps rounding sensitivity in Step 1A between `day_ref_px_chf` (`114.97`) and `booked_exec_px_chf` (`114.96`), and Combine LCB spans referencing unlisted endpoints `75.08` and `308.20`).
- **decision_reproduces:** `yes` (**Authorize CHF 140 million**, `LCB_95(140M) = +275.17 bps/yr >= 200.0`, `LCB_95(235M) = +135.66 bps/yr < 200.0`).
- **determinism:** `pinned` for the committed decision and fair-rubric separability (0/1,530 decision flips across all arbitrage-free valid routes and strongest standard rivals, and widened bands still preserve >54 bps to >327 bps gaps to every wrong approach); **narrow stated bands in `submission.md` flagged as `FIX_NOW`** so rigorous solvers running 2SLS/IV or Jiang-Tian flat-wing Black-76 MFIV are not unfairly penalized on supplementary figures.
- **unpinned_forks (decision-preserving, band-widening only):**
  1. **Step 2 Strongest Standard Rival: 2SLS / IV** instrumenting simultaneous same-sector peer flow with exogenous morning `endowment_sleeve_cashflows.csv` (with intercept, `d=0.59`, first-stage `F > 11,600`):
     - Additive-power IV: `CHF 140M = 72.56`, `CHF 235M = 219.71` (+5.42 bps above `214.29` band), `CHF 340M = 409.93` (+9.47 bps above `400.46` band); `LCB_95(140M) = +271.14`, `LCB_95(235M) = +123.99` -> **Authorize CHF 140M** (0 flip).
     - Combined-power IV: `CHF 140M = 74.82`, `CHF 235M = 226.89` (+12.60 bps above band), `CHF 340M = 423.73` (+23.27 bps above band); `LCB_95(140M) = +268.88`, `LCB_95(235M) = +116.81` -> **Authorize CHF 140M** (0 flip). (At `d=0.50`: `140M = 75.52`, +0.44 bps above `75.08` band; `235M = 208.96`, `340M = 364.23` -> **Authorize CHF 140M**.)
  2. **Step 3 Strongest Standard Rivals: Wing-Extrapolated Black-76 MFIV / ATM-IV^2 + Separate VRP / Direct IV->TE** (because the 15 listed strikes span `[0.70F, 1.30F]` and December 2026 12m constituent ATM vol jumps to `39.20%`, leaving substantial wing prices `P(905) = 50.54` and `C(1675) = 81.69`, while `ic_mandate_review_fy2027.docx` leaves variance extraction open and `implied_vol` is shipped in every row):
     - Jiang & Tian (2005) flat-wing Black-76 extrapolated MFIV: `Disp = 34.55%` (+3.25% above `31.30%` band), `H_95 = 371.59 bps/yr` (+34.71 bps above `336.88` band), historical 12m MAE `0.50%`; `LCB_95(140M) = +230.65`, `LCB_95(235M) = +91.13` -> **Authorize CHF 140M** (0 flip).
     - ATM Implied Vol^2 + separate Index/Constituent VRP (`1.779 / 1.112`): `Disp = 33.97%` (+2.67% above band), `H_95 = 365.36 bps/yr` (+28.48 bps above band), historical 12m MAE `0.48%`; `LCB_95(140M) = +236.88`, `LCB_95(235M) = +97.36` -> **Authorize CHF 140M** (0 flip).
     - Direct forward 12m active TE regression on 12m Index + Constituent MFIV: `H_95 = 353.53 bps/yr` (+16.65 bps above band); `LCB_95(140M) = +248.71`, `LCB_95(235M) = +109.19` -> **Authorize CHF 140M** (0 flip).
  3. **Step 2 Canonical Square-Root Prior (`d=0.50`) and 1%/99% Winsorized OLS:** `d=0.50` gives `67.31 / 186.68 / 325.93` (leaves `235M` and `340M` lower bands; however, strongly rejected by profile likelihood `LR = 222.3, p < 1e-49` vs `d=0.59`); 1%/99% winsorized OLS at `d=0.59` gives `66.40 / 201.53 / 376.56` (`140M` is 0.07 bps below `66.47`). Both preserve **Authorize CHF 140M**.
- **giveaways:** `none` (verified across all 17 files, including unzipped DOCX/XLSX XML, sheet states, cell comments, and metadata; zero files state the recommendation, LCBs, or target outputs).

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions, Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives (`Valid routes` 1 to 6, `Tempting wrong approaches` 1 to 2) are complete with computed values.
2. **Inputs belong to this task:** PASS. All 17 files match Limmat Education and Heritage Foundation, Alpine Systematic Equity (`ALPINE_SYS`), prime brokerage master account `PB_MASTER_CH04` (`HELVETIA_CORE`, `DACH_QUALITY`, `RHEIN_INCOME`), FY2022 to FY2026 (`2022-01-03` to `2026-12-30`, 1,255 SIX trading days, 60 calendar months), FY2027 tiers (`CHF 84M / 140M / 235M / 285M / 340M`), Eurex option chains (`SMI_DACH_MID_IDX`, `SMI_DACH_MID_CONSTIT`), and three non-equity Foundation distractors (`cantonal_scholarship_stipends.json`, `endowment_grant_disbursements_2022_2026.csv`, `swiss_sovereign_bond_coupons.tsv`).

---

## Part A: Independent Solution Correctness & Internal Consistency

All figures were derived from raw files in `inputs/` via `python3 -I` scripts in `work/` before comparing to `answer.md`.

### 1. Headline, Supplementary, and Combine Figures

| Category | Metric | Author Value | Independent Derivation | Match? | Notes |
|---|---|---|---|---|---|
| Recommendation | FY2027 Commitment Call | Authorize CHF 140M | Authorize CHF 140M | Exact | Largest tier with `LCB_95 >= 200.0 bps/yr` |
| Step 1 | Headline omnibus gross active return | 785.73 bps/yr | 785.7331 bps/yr | Exact | `mean(alpine_gross_active_ret_bps) * 252` across 1,255 days |
| Step 1A | Pre-release fill-slice cross-subsidy | 37.48 bps/yr | 37.4808 (`day_ref`) / 37.4753 (`booked`) | Exact | 9,354 blocks x 6 slices, 0 timestamp ties |
| Step 1B | Omnibus billed borrow / closure error | CHF 1.13M / 0.00% | CHF 1,132,660.02 / 0.000000% | Exact | `max_abs_day = CHF 0.000000`; 0 share error on 60 snapshots |
| Step 1B | Standalone external borrow / subsidy | CHF 3.64M / 77.49 bps/yr | CHF 3,638,034.78 / 77.4854 bps/yr | Exact | ACT/360 (`1/360` per trading day forced by TSV) |
| Step 1 | Total stripped cross-subsidy | 114.97 bps/yr | 114.9662 (`day_ref`) / 114.9607 (`booked`) | Exact* | *0.01 bps sensitive to `day_ref_px_chf` vs `booked_exec_px_chf` |
| Step 1 | Standalone pilot gross active return | 670.77 bps/yr | 670.7669 (`day_ref`) / 670.7724 (`booked`) | Exact | Band `[650.64, 690.89]` |
| Step 2 | Fitted causal params (`d`, `hs`, `own`, `leg`, `prg`) | 0.59, 0.8277, 0.5297, 0.6077, 2.3270 | 0.59, 0.8277, 0.5297, 0.6077, 2.3270 | Exact | 15,506 `SOLO_ALGO` orders, profile no-int OLS |
| Step 2 | Incremental drag: CHF 140M | 68.53 bps/yr | 68.5284 bps/yr | Exact | 1,200 blueprint orders, 5.20x two-way turnover |
| Step 2 | Incremental drag: CHF 235M | 208.04 bps/yr | 208.0445 bps/yr | Exact | Stated band `[199.08, 214.29]` misses 2SLS (`219.71-226.89`) |
| Step 2 | Incremental drag: CHF 285M | 282.75 bps/yr | 282.7547 bps/yr | Exact | Unrequested supplementary, shown in Step-by-Step |
| Step 2 | Incremental drag: CHF 340M | 388.80 bps/yr | 388.8012 bps/yr | Exact | Stated band `[347.16, 400.46]` misses 2SLS (`409.93-423.73`) |
| Step 3 | Index 12m MFIV (Dec 2026 vs RMS) | 20.38% vs 19.92% | 20.3772% vs 19.9157% | Exact | CBOE midpoint `dK`, `K0` adj, 15 strikes, `r=1.15%` |
| Step 3 | Constituent 12m MFIV (Dec 2026 vs RMS) | 35.32% vs 24.38% (+10.94) | 35.3207% vs 24.3844% (+10.9363) | Exact | 60 months, 3 tenors (3m/6m/12m) |
| Step 3 | Historical mean dispersion / VRP ratios | 15.91% / 1.756 vs 1.075 | 15.9138% / 1.7557 vs 1.0754 | Exact | 238 unique issuers (256 ISINs - 18 splits), `mavg` RV |
| Step 3 | Forward FY2027 physical dispersion | 30.39% | 30.3902% | Exact | Stated band `[28.63%, 31.30%]` misses flat-wing Black-76 (`34.55%`) |
| Step 3 | TE-dispersion OLS (`int`, `slope`, FY27 TE) | 0.0003, 0.1455, 4.45% (444.62) | 0.000253, 0.145471, 444.62 bps | Exact | Monthly `std(ddof=1)*sqrt(252)` on monthly realized Disp |
| Step 3 | Forward FY2027 `H_95` half-width | 327.06 bps/yr | 327.0645 bps/yr | Exact | `1.6448536 * 444.62 / sqrt(5.0)` |
| Combine | CHF 140M point / `LCB_95` / margin | 602.24 / +275.17 / +75.17 | 602.24 / +275.17 / +75.17 | Exact | Clears +200.0 bps/yr |
| Combine | CHF 235M point / `LCB_95` / margin | 462.72 / +135.66 / -64.34 | 462.72 / +135.66 / -64.34 | Exact | Rejected |
| Combine | CHF 285M point / `LCB_95` / margin | 388.01 / +60.95 / -139.05 | 388.01 / +60.95 / -139.05 | Exact | Rejected |
| Combine | CHF 340M point / `LCB_95` / margin | 281.97 / -45.10 / -245.10 | 281.97 / -45.10 / -245.10 | Exact | Rejected |

### 2. Step 6 Internal Consistency: Diagnostics, Placebos, Markouts, Valid Routes, and Wrong Approaches

| Claim in `answer.md` | Author Value | Independent Derivation | Match? |
|---|---|---|---|
| Step 1A raw slippage: pooled / solo / omnibus | 21.15 / 29.37 / 7.53 bps | 21.1528 / 29.3727 / 7.5269 bps | Exact |
| Step 1 hurried 60-ME: billed / error / alpha / sub | CHF 0.16M / 85.68% / 749.53 / 36.21 | CHF 162,149 / 85.684% / 749.527 / 36.206 | Exact |
| Step 2 afternoon non-overlapping placebo slope (`13:30-16:30`) | 0.0120 | 0.0120 | Exact |
| Step 2 5-day post-trade sector excess markouts: Legacy vs Alpine | +2.30 bps vs +46.88 bps | +2.2955 (Legacy AM) vs +46.8763 (Alpine) | Exact (AM waves; ALL Legacy waves = +1.07 bps) |
| Step 2 hurried single-stock AC + sector FE: resid slope / drags | 0.5335 / 14.38 / 33.05 / 49.50 | 0.5335 / 14.38 / 33.05 / 49.50 | Exact (`d=0.48`) |
| Step 2 confounded total-peer OLS: bias / drags | 0.7867 / 156.18 / 431.64 / 750.97 | 0.7867 (`b_pl - b_leg` at `0.48`) / 156.18 / 431.64 / 750.97 | Exact |
| Step 3 12m MAE: baseline / idx-scale / sym-VRP / trailing / mean-IV | 0.37% / 2.04% / 8.01% / 1.01% / 7.53% | 0.3697% / 2.0423% / 8.0179% / 1.0117% / 7.5294% | Exact |
| Step 3 shortcuts: idx-scale / sym-VRP / trailing active SE | 16.28% (176.10) / 21.77% (234.85) / 172.15 | 16.28% (176.10) / 21.77% (234.85) / 172.15 (mean monthly TE) | Exact |
| Combine single-step flips: custodian (235M) / omit cross (340M) / trail SE (285M) | +250.62 / +292.51 / +215.86 | +250.62 / +292.51 (`d=0.50` AC no-FE `51.19`) / +215.86 | Minor cross-ref mismatch: Step 2's AC+secFE (`49.50`) gives `+294.20` |
| Valid Route 1: target-weighted pro-rata fill replay | 661.75 alpha / 123.99 sub | 661.746 / 123.987 (fixed initial block share `a_fill/(a_fill+l_fill)` w/ legacy cap, `day_ref`) | Exact (clarify wording; direct `a_targ/(a_targ+l_fill)` = `662.89 / 122.85`) |
| Valid Route 2: geometric annualization & ACT/365 | 690.62 (114.97) & 671.83 (113.90) | 690.620 (arith sub 114.97; geom diff 123.57) & 671.834 (113.899) | Exact |
| Valid Route 3: fixed `d=0.55` & `d=0.60` | 68.31/199.08/360.76 & 68.51/210.16/395.85 | 68.31/199.08/360.76 & 68.51/210.16/395.85 | Exact |
| Valid Route 4: Sector FE / Inv-var WLS / Huber IRLS (235M) | 204.99 / 207.66 / 208.75 | 204.99 / 207.66 / 208.77 (std-scale Huber) | Exact (0.02 bps) |
| Valid Route 5: Trap / 12m-only / Affine OLS / Simpson | 29.83%(321.04) / 30.54%(328.62) / 30.24%(325.45) / 29.67%(319.36) | 29.83%(321.04) / 30.54%(328.62) / 30.24%(325.43 day-RV) / 29.67%(319.36) | Exact (0.02 bps) |
| Valid Route 6: standalone TE-dispersion regression | 327.21 bps/yr (within 0.14 bps) | 327.206 bps/yr (diff 0.141 bps) | Exact |
| Wrong Approach 1: standard institutional shortcut (340M LCB) | +523.92 bps/yr -> Authorize CHF 340M | +523.93 bps/yr (`749.53 - 49.50 - 176.10`) | Exact (0.01 bps rounding) |
| Wrong Approach 2: conservative over-penalization (140M LCB, mismatch) | 583.17 / 392.34% / 156.18 / 39.64% (426.04) -> +0.96 -> Hold 84M | 583.174 (daily p88 + worst slice) / 392.34% / 156.18 / 39.64% (426.04) -> +0.95 -> Hold 84M | Exact (0.01 bps rounding) |

---

## Part B: Determinism Audit

### 1. Committed Answer & Deciding Steps
- **Committed recommendation:** Authorize **CHF 140 million** (`LCB_95(140M) = +275.17 bps/yr >= +200.0`, `LCB_95(235M) = +135.66 bps/yr < +200.0`).
- **Three genuinely independent deciding steps** (each on disjoint primary archives and distinct economic dimensions; getting any single step wrong flips a higher tier above +200.0 bps/yr):
  1. **Step 1 (`reconciliation_or_entity_linkage`):** Rebuilding standalone pilot gross active return (`670.77` vs omnibus `785.73 bps/yr`) by stripping post-release omnibus fill cross-subsidy (`37.48`) and daily T+2 internal short-boxing subsidy (`77.49`) anchored to 0-share-error holdings closure and 0.00%-error daily borrow billing.
  2. **Step 2 (`attribution_or_causal_analysis`):** Identifying causal cross-stock peer market impact (`0.6077`) using exogenous morning legacy cashflows (`endowment_sleeve_cashflows.csv`) separated from confounded informed Alpine sector programs (`2.3270`), yielding `68.53 / 208.04 / 388.80 bps/yr` incremental drag at 140M / 235M / 340M.
  3. **Step 3 (`model_or_estimator_choice`):** Deconvolving December 2026 Eurex 12-month index (`20.38%`) and constituent-strip (`35.32%`) model-free implied variances via asymmetric physical VRP multipliers (`1.756` vs `1.075`) to project forward FY2027 cross-sectional dispersion (`30.39%`) and `H_95` (`327.06 bps/yr`).

### 2. Full 22-Row Fork List & Strongest Standard Rivals (All Run in Code)

| ID | Choice Point | Variant / Rival Tested | Key Computed Figure(s) | LCB(140M) | LCB(235M) | Call | Stated Band Status | Pin / Assessment |
|---|---|---|---|---|---|---|---|---|
| F01 | Step 1 fill rule | Fixed initial block share pro-rata w/ legacy cap (VR1) | Alpha `661.75`, Sub `123.99` | +266.16 | +126.64 | CHF 140M | IN | Valid route (clarify VR1 wording) |
| F02 | Step 1 fill denom/NAV | `booked_px`/`arrival_px` denom, share-wt avg, `prev_NAV` | Alpha `670.75-670.77`, Sub `114.96` | +275.18 | +135.66 | CHF 140M | IN | Valid route (<0.03 bps spread) |
| F03 | Step 1 fill tie-break | Legacy-first LIFO residual slices (non-pro-rata) | Alpha `647.30` (Alpine-first `694.59`) | +251.71 | +112.19 | CHF 140M | OUT (Alpha) | **Pinned out:** `pb_master_fee_schedule.txt` Sec 2 specifies pro-rata remaining-open notional |
| F04 | Step 1 annualization | Geometric daily compounding (`252/1255`, VR2a; `1/5.0`: `687.79`) | Alpha `690.62` | +295.03 | +155.51 | CHF 140M | IN | Valid route; `ic_mandate_review_fy2027.docx` Sec 2 pins `mean * 252` |
| F05 | Step 1 day-count | ACT/365 stock-loan accrual (VR2b) | Alpha `671.83`, Sub `113.90` | +276.24 | +136.72 | CHF 140M | IN | Valid route; ACT/360 pinned by `pb_master_fee_schedule.txt` & billing TSV (1.37% err) |
| F06 | Step 1 weekend accrual | Calendar-days/360 (accruing weekend/holiday days) | Alpha `637.26` (`to_next`) / `635.22` | +241.67 | +102.15 | CHF 140M | OUT (Alpha) | **Pinned out by data identity:** +41.74% to +45.92% error vs `pb_omnibus_borrow_billing.tsv` (vs 0.000000% for `1/360`) |
| F07 | Step 1 grain (Wrong 1) | 60 month-end snapshots only, composite omnibus fills | Alpha `749.53`, Sub `36.21` | +353.94 | +214.42 | **CHF 235M** | OUT (Alpha) | **Pinned out:** 85.68% borrow billing closure error (`CHF 0.16M` vs `1.13M`) & pre-release timestamps |
| F08 | Step 2 intercept/NLS | Profile w/ intercept (`d=0.58`), 1D NLS (`0.5864`), 2D NLS (`0.70, 0.58`) | `68.25/205.21/380.69` to `68.53/207.27/386.26` | +275.45 | +138.49 | CHF 140M | IN | Valid route |
| F09 | Step 2 exponent | Fixed power-law `d=0.55` & `d=0.60` (VR3) | `68.31/199.08/360.76` & `68.51/210.16/395.85` | +275.39 | +144.62 | CHF 140M | IN | Valid route |
| F10 | Step 2 sqrt prior | Fixed Barra/AC square-root law (`d=0.50`) | `67.31 / 186.68 / 325.93` | +276.39 | +157.02 | CHF 140M | **OUT (235M, 340M)** | Rejected by profile likelihood (`LR=222.3, p<1e-49` vs `d=0.59`); 0 flip; optional lower-band extension |
| F11 | Step 2 FE/WLS/Huber | Sector FE (`204.99`), ISIN FE (`210.40`), Date FE (`210.69`), Inv-var WLS (`207.66`), Notional WLS (`210.03`), Huber (`208.77`) | `68.18-69.55 / 204.99-210.69 / 380.28-393.20` | +274.15 | +133.01 | CHF 140M | IN | Valid route |
| F12 | Step 2 outliers | 1%/99% winsorized solo IS (`d=0.59`) | `66.40 / 201.53 / 376.56` | +277.30 | +142.17 | CHF 140M | **OUT (140M by 0.07 bps)** | Valid route (lower 140M band edge 66.47 -> 66.40) |
| **F13** | **Step 2 Strongest Rival** | **2SLS / IV (additive-power, with intercept, `d=0.59`)** | **`72.56 / 219.71 / 409.93`** | **+271.14** | **+123.99** | **CHF 140M** | **OUT (235M +5.42, 340M +9.47)** | **DEFENSIBLE RIVAL (`FIX_NOW` band widening):** canonical IV estimator, 0 flip, >200 bps from wrong approaches |
| **F14** | **Step 2 Strongest Rival** | **2SLS / IV (combined-power `spow(leg+prg,d)`, with intercept, `d=0.59`; `d=0.50`: `75.52/208.96/364.23`)** | **`74.82 / 226.89 / 423.73`** | **+268.88** | **+116.81** | **CHF 140M** | **OUT (235M +12.60, 340M +23.27)** | **DEFENSIBLE RIVAL (`FIX_NOW` band widening):** note Model A beats combined-power on overlapping days (`ΔSSE=126k`), yet 2SLS on total flow is canonical and preserves CHF 140M |
| F15 | Step 2 linear form | Linear market impact (`d=1.0`) | `54.94 / 267.69 / 716.33` | +288.76 | +76.01 | CHF 140M | OUT (all 3) | **Pinned out by data:** `SSE = 14.60M` vs `11.73M` (`LR = 3,388`), strong concavity misspecification; still 0 flip |
| F16 | Step 3 quadrature | Trapezoidal (`29.83%/321.04`), Simpson (`29.67%/319.36`), listed-range continuous (`29.45%/317.01`), no-`K0` (`29.88%/321.58`) | `29.45-29.88% / 317.01-321.58` | +285.23 | +145.71 | CHF 140M | IN | Valid route |
| F17 | Step 3 VRP spec | 12m-only (`30.54%/328.62`), 6m/3m-only (`30.35/30.31%`), Affine (`30.24%/325.43`), Log-log (`30.20%/325.05`), Non-overlap 12m (`30.12-30.51%`), Day-RV (`30.41%`), MoR (`30.42%`) | `30.12-30.54% / 324.16-328.62` | +273.62 | +134.10 | CHF 140M | IN | Valid route |
| F18 | Step 3 TE bridge | Standalone TE reg (`327.21`), `TE^2` on `Disp^2` (`326.34`), `ddof=0` TE (`319.29`), RMS TE (`334.86`), demeaned Disp (`327.01`) | `30.39% / 319.29-334.86` | +267.38 | +127.86 | CHF 140M | IN | Valid route |
| **F19** | **Step 3 Direct IV->TE** | **Direct forward 12m active TE on 12m Index + Constituent MFIV** | **`H_95 = 353.53 bps/yr`** | **+248.71** | **+109.19** | **CHF 140M** | **OUT (H_95 +16.65)** | **DEFENSIBLE RIVAL (`FIX_NOW` band widening):** bypasses two-stage bridge, 0 flip |
| **F20** | **Step 3 Strongest Rival** | **ATM Implied Vol^2 + separate Index/Constituent VRP (`1.779 / 1.112`)** | **`Disp = 33.97%, H_95 = 365.36`** | **+236.88** | **+97.36** | **CHF 140M** | **OUT (Disp +2.67%, H_95 +28.48)** | **DEFENSIBLE RIVAL (`FIX_NOW` band widening):** `implied_vol` shipped in every row, 12m MAE `0.48%`, 0 flip |
| **F21** | **Step 3 Strongest Rival** | **Jiang-Tian (2005) flat-wing Black-76 extrapolated MFIV (`VRP = 1.854 / 1.134`)** | **`Disp = 34.55%, H_95 = 371.59`** | **+230.65** | **+91.13** | **CHF 140M** | **OUT (Disp +3.25%, H_95 +34.71)** | **DEFENSIBLE RIVAL (`FIX_NOW` band widening):** textbook truncation-bias correction when `P(905)=50.54` & `C(1675)=81.69`; 12m MAE `0.50%`, 0 flip |
| F22 | Step 3 Wrong shortcuts | Index-IV scaling (`16.28%/176.10`), Symmetric VRP (`21.77%/234.85`), Trailing active SE (`172.15`) | `H_95 = 172.15-234.85` | +426.14 | +286.62 | **CHF 285M-340M** | OUT (Disp, H_95) | **Pinned out:** 12m MAE `2.04%` / `8.01%` vs `0.37%` and misses +10.94 vol-pt constituent MFIV regime jump |

*(Note: Unconstrained quadratic-IV wing extrapolation out to `3.5F` gives `36.82% / 395.85 bps/yr` because implied variance grows like `x^4`, violating Lee's 2004 Moment Formula bound `w(x) <= 2|x|` asymptotically; even so, with baseline Steps 1 and 2 it still yields `LCB(140M) = +206.39 > 200` and Authorize CHF 140M. Standard arbitrage-compliant extrapolation uses flat-wing IV per Jiang & Tian 2005, Row F21.)*

### 3. Extreme Corner Analysis & Margin Check

Testing the full Cartesian grid of **1,530 arbitrage-free combinations** (`6` Step-1 valid routes x `17` Step-2 valid/rival routes incl. 2SLS & `d=0.50` x `15` Step-3 valid/rival routes incl. Jiang-Tian flat-wing Black-76 MFIV, ATM-IV^2+VRP, and Direct IV->TE):
- **Listed-strike MFIV + causal OLS/2SLS space (1,224 combinations):**
  - `min LCB_95(140M) = +251.37 bps/yr` (VR1 `661.75` + 2SLS-comb `d=0.50` `75.52` + RMS TE `334.86`) -> **+51.37 bps above 200.0**
  - `max LCB_95(235M) = +186.93 bps/yr` (VR2a Geom `690.62` + `d=0.50` `186.68` + Listed-range cont. `317.01`) -> **-13.07 bps below 200.0**
  - **Decision flips:** `0 / 1,224`.
- **Full extended arbitrage-free space incl. Jiang-Tian flat-wing Black-76 MFIV & ATM-IV^2 (1,530 combinations):**
  - `min LCB_95(140M) = +214.64 bps/yr` (VR1 `661.75` + 2SLS-comb `d=0.50` `75.52` + Flat-wing Black-76 `371.59`) -> **+14.64 bps above 200.0**
  - `max LCB_95(235M) = +186.93 bps/yr` (same upper corner) -> **-13.07 bps below 200.0**
  - **Decision flips:** `0 / 1,530`.
- **Margin verdict (Part B Step 7):** PASS (zero defensible variants cross the `200.0 bps/yr` threshold). **Thin-margin note (`improve` only):** across single-step variants in the extended rival space, `LCB_95(140M)` spans `+230.65` to `+295.03 bps/yr` (spread `64.38 bps`, baseline gap `+75.17 bps < 2 * 64.38`) and `LCB_95(235M)` spans `+91.13` to `+157.02 bps/yr` (spread `65.89 bps`, baseline gap `-64.34 bps < 2 * 65.89`). Within the listed-strike discrete MFIV + causal OLS space, the single-step spread is `28.87 bps` (`75.17 > 2 * 28.87`), which is comfortably above 2x.

### 4. Convention Check, Prompt-Instruction Replay, Population as Named, Reproducibility, Anomalies

- **Convention check:** All governing identities (`LCB_95(Q) = Alpha_standalone - DeltaC_scale(Q) - H_95`, `mean * 252`, ACT/360, 15.0 bps internal box fee, pro-rata remaining-open notional fair allocation, T+2 settlement, SIX corporate actions, 5.20x two-way turnover across 1,200 blueprint orders, `1.6448536 * sigma_active / sqrt(5.0)`, `Disp = sqrt(V_constituent - V_index)`, and exclusion of non-equity Foundation schedules) are explicitly **stated** in `ic_mandate_review_fy2027.docx` and `pb_master_fee_schedule.txt`, and `1/360` per trading day is **forced** by 0.000000% daily reconciliation to `pb_omnibus_borrow_billing.tsv`. No unstated or contradicted rule changes the decision.
- **Prompt-instruction replay & Population as named:** Every sentence of `prompt.txt` is obeyed literally:
  - Decision set: `{CHF 84M, 140M, 235M, 285M, 340M}` for FY2027 -> evaluated identically.
  - Rule: largest tier whose 95% LCB on annualized net active return clears 200 bps -> `CHF 140M` (`+275.17 >= 200`, `235M = +135.66 < 200`).
  - Deliverables: linked Excel workbook (`alpine_capacity_analysis.xlsx`) + slide deck opening with commitment call (`fy2027_mandate_sizing_deck.pptx`).
  - Population as named: Limmat Foundation's Alpine Systematic Equity mandate under `PB_MASTER_CH04` across all 1,255 FY2022-FY2026 trading days and all 1,200 active-listed FY2027 blueprint orders (0 delisted or legacy ISINs in blueprint; non-equity grant, scholarship, and sovereign-bond files excluded per `ic_mandate_review_fy2027.docx` Sec 4).
- **Reproducibility / randomness:** 100% deterministic closed-form / convex deterministic computations (zero bootstrap, Monte Carlo, or stochastic optimization steps; no seed required).
- **Data anomalies & boundary checks:** Zero duplicate primary keys across all tables; zero date mismatches across NAV, billing, market bars, SLB rates, settled trades, and OMS (all exact 1,255 SIX trading days); zero `(date, isin)` mismatches between market bars and SLB rates (285,507 rows each); zero OMS-to-market join failures; zero exact timestamp ties between `slice_time_cet` and `oms_release_time`; zero pre-release split-ISIN trade settlement boundary conflicts across all 18 splits; zero negative/zero prices, spreads, vols, or option mids; zero option surface monotonicity or butterfly arbitrage violations across all 360 chains.

---

## Gates A to E Summary

- **Gate A (Solution Correctness):** PASS WITH MINOR NOTES. All 58 verified figures reproduce from `target/` (minor Combine Flip 2 cross-reference `+292.51` vs `+294.20` and 0.01 bps `day_ref` denominator note).
- **Gate B (Every Decisive Fact Present & Grounded Vocabulary):** PASS. Every threshold, formula, fee rate, turnover, order schedule, corporate action, and billing control lives in shipped files (verified via full DOCX/XLSX XML extraction). All distinctive terms in `FINAL_RECOMMENDATION` are grounded in shipped files (`84.0 million` in DOCX, `eurex` in filename, `internal locate fee` + `short positions` in PB notice).
- **Gate C (Uniquely Forced Decision & Band Coverage):** **PASS ON DECISION / `FIX_NOW` ON SUPPLEMENTARY BANDS.** The main call (**Authorize CHF 140 million**) is uniquely forced (`0 / 1,530` flips across all arbitrage-free rivals and 3-way extreme corners). However, the stated supplementary bands in `submission.md` for Step 2 (`235M`, `340M`) and Step 3 (`Disp`, `H_95`) must be widened to admit 2SLS/IV and Jiang-Tian flat-wing Black-76 MFIV / ATM-IV^2+VRP; widened bands still preserve wide separation (>54 to >327 bps) from every wrong approach.
- **Gate D (Analytical Difficulty, Not Semantics):** PASS. Every divergence between golden and hurried/wrong approaches is purely analytical (omitting T+2 daily borrow / post-release replay, omitting peer cross-impact or pooling informed flow, ignoring constituent option dispersion jump or symmetric VRP).
- **Gate E (Unambiguous Prompt on Decision, Silent on Method):** PASS. Prompt pins the discrete tiers, 200 bps 95% LCB rule, and deliverables by type while leaving all modeling methods 100% silent.

---

## Client Policy Rules 8, 9, and 10 Audit

1. **Rule 8 (Zero template closeout in `submission.md`):** **PASS.** No `F1`/`F2`/`F3` closed-archive checklists, drop-one lattices, Cartesian method grids, or `0/N flips` generator boilerplate appear anywhere in `submission.md`.
2. **Rule 9 (Zero planted model-selection contests, `planted-model-races-2026-12-17.md`):** **PASS.** Neither `ic_mandate_review_fy2027.docx` nor `pb_master_fee_schedule.txt` prescribes any RMSE, MAPE, MAE, Brier, deviance, BIC, or cross-validation model-selection contest. Historical 12-month dispersion MAE in Step 3 is used only as a physical calibration sanity check ruling out broken shortcuts (`2.04% / 8.01% / 7.53%`), not as an engineered race between model families (all valid asymmetric-VRP specifications achieve `0.37%-0.50%` MAE and land on Authorize CHF 140M).
3. **Rule 10 (Real-world mirroring & mixed-step-kinds audit, `anti-templating-audit-2026-12-17.md`):** **PASS.**
   - **Mixed step kinds (at most 1 model-choice step):** Step 1 is pure accounting/execution reconciliation (`reconciliation_or_entity_linkage`, zero model choice), Step 2 is causal natural-experiment attribution (`attribution_or_causal_analysis`), and Step 3 is option-implied forward volatility modeling (`model_or_estimator_choice` = 1 step).
   - **Zero Gen-2 cloned wrapper:** Uses authentic `.docx` IC memo, `.txt` prime-broker operating notice, `.xml` SIX corporate actions registry, `.xlsx` rebalance blueprint, `.parquet` market/holdings/trades/SLB/Eurex feeds, `.csv` OMS/executions/NAV/cashflows, `.tsv` borrow billing & Swiss bond coupons, and `.json` cantonal stipends (no policy PDF + SQLite registry + Provisional-vs-Ratified Excel parameter sheet).
   - **Real-world operational mirroring:** Authentic SIX Swiss Exchange trading calendar (`1,255` trading days excluding actual Swiss holidays: Good Friday, Easter Monday, May 1, Ascension, Whit Monday, Aug 1, Dec 24-26/31); fat-tailed, volatility-clustered equity returns (benchmark excess kurtosis `+5.79`, `ac1(r^2) = +0.115`; stock excess kurtosis `+1.97`, cross-sectional `corr(log ADV, half_spread) = -0.899`, realistic top-10 weight `20.2%`); organic issuer lifecycle (`18` splits, `14` IPOs, `11` acquisition delistings, `224-232` active stocks/day); exact `130/30` active-extension holdings (`129.9%` long / `29.9%` short / `100.00%` net across 60 month-ends) with 0-share double-entry settlement closure and 0.000000% daily borrow-billing closure; 0 arbitrage violations across 360 Eurex chains and realistic SNB/SARON rate path (`-0.74%` -> `+1.80%` -> `+1.15%`).
   - *Minor realism observation (non-blocking):* `fy2027_target_rebalance_blueprint.xlsx` scales `peer_adv` by a uniform multiplier across all 1,200 orders per tier (`7.29x` at 140M up to `94.25x` at 340M, max `peer_adv_340m = 2.69x` sector ADV vs historical max `0.69x`), which is steep at CHF 340M but is a filed input schedule in the rebalance blueprint rather than an unpinned artifact.

---

## Fix (`FIX_NOW`: Answer-Block Edits in `submission.md` Only)

**Where:** `solution` (`dr_task1/submission.md` only; do NOT modify `prompt.txt` or `target.zip`).

1. **Widen Step 2 supplementary bands and add 2SLS/IV to `Alternative Answers / Paths`:**
   - Update `Supplementary Questions` item 2 and `Independent step 2` result bands to:
     - CHF 140M: `68.53 bps/yr (band 66.40 to 75.55 bps/yr)` (admits 1%/99% winsorized OLS `66.40` and 2SLS `72.56-75.52`, still >52 bps above Wrong 1 `14.38` and >80 bps below Wrong 2 `156.18`).
     - CHF 235M: `208.04 bps/yr (band 186.68 to 226.89 bps/yr)` (or `199.08 to 226.89 bps/yr` if excluding `d=0.50` on `LR=222.3`; admits additive & combined 2SLS `219.71-226.89`, still >153 bps above Wrong 1 `33.05` and >204 bps below Wrong 2 `431.64`).
     - CHF 340M: `388.80 bps/yr (band 325.93 to 423.73 bps/yr)` (or `347.16 to 423.73 bps/yr`; admits additive & combined 2SLS `409.93-423.73`, still >276 bps above Wrong 1 `49.50` and >327 bps below Wrong 2 `750.97`).
   - Add a `Valid routes` entry noting 2SLS/IV using overlapping morning legacy cashflows to instrument simultaneous peer flow (`72.56 / 219.71 / 409.93` additive-power; `74.82 / 226.89 / 423.73` combined-power, all holding Authorize CHF 140M).
2. **Widen Step 3 supplementary bands and add Jiang-Tian wing-extrapolated MFIV & ATM-IV^2+VRP to `Alternative Answers / Paths`:**
   - Update `Supplementary Questions` item 3 and `Independent step 3` result bands to:
     - Forward FY2027 physical cross-sectional return dispersion: `30.39% (band 28.63% to 34.60%)` (admits Jiang-Tian flat-wing Black-76 extrapolated MFIV `34.55%` and ATM-IV^2 + separate VRP `33.97%`, still 6.86 vol pts above symmetric index-VRP `21.77%` and 5.04 vol pts below Conservative Wrong Approach 2 `39.64%`).
     - Forward FY2027 95% one-sided active-return lower-bound half-width: `327.06 bps/yr (band 308.20 to 372.00 bps/yr)` (admits Direct IV->TE `353.53`, ATM-IV^2+VRP `365.36`, and Jiang-Tian flat-wing Black-76 MFIV `371.59`, still 73.35 bps above symmetric index-VRP `234.85` and 54.04 bps below Conservative Wrong Approach 2 `426.04`).
   - Add Jiang-Tian flat-wing Black-76 extrapolated MFIV (`34.55% / 371.59 bps/yr`) and ATM-IV^2 + separate VRP (`33.97% / 365.36 bps/yr`) to `Valid routes` (keeping within the 6-route budget by merging Step 1 valid routes 1 & 2 into one item or Step 2 valid routes 3 & 4 into one item).
3. **Tighten six self-rebuild precision/consistency wordings in `submission.md`:**
   - Step 1A: specify that per-block CHF fill cross-subsidy normalizes price difference by `day_ref_px_chf` (so `37.48 + 77.49 = 114.97` rebuilds without the 0.01 bps `booked_exec_px_chf` discrepancy).
   - Alternatives VR1: clarify "fixed initial block-share pro-rata allocation (with legacy cap)" (yielding `661.75 / 123.99`).
   - Alternatives VR2: clarify "(holding the 114.97 bps/yr arithmetic daily stripped-subsidy schedule)" alongside `690.62 bps/yr`.
   - Step 2 sub-step 3: add "overlapping morning" before "legacy cash-flow waves carry +2.30 bps average excess drift" (distinguishing AM `+2.30 bps` from all-day `+1.07 bps`).
   - Combine sub-step 2: align the single-step omit-cross-impact flip from `+292.51 bps` (`d=0.50` no-FE `51.19` drag) to `+294.20 bps` (matching Step 2's `49.50` AC+sector-FE figure), and update the Combine LCB span to match the expanded valid-route set (`+230.65 to +295.03 bps/yr` single-step and `+214.64 to +315.13 bps/yr` across 3-way corners at CHF 140M; `+91.13 to +157.02 bps/yr` single-step and `+63.27 to +186.93 bps/yr` across 3-way corners at CHF 235M).
   - Step 3 sub-steps 2 and 4: note "equal-month average forward realized variance" (`1.756 / 1.075`) and "mean monthly annualized tracking error" (`172.15 bps/yr` trailing active SE) so every intermediate value rebuilds identically.
