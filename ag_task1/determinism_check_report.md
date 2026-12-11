# Holistic Audit v6 (Determinism Mode) - ag_task1

Workspace: `/tmp/det-ag_task1-v2/` (created `2026-12-11T00:12:58`, `input_files: 16`)
Audit basis: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (Step 0, Part A, Part B) plus Gates A to E of `guidelines/determinism_judge_system_prompt.md`.
Manifest MD5s:
- `prompt.txt`: `f83137c84ebf37cfc51b18f60488249a`
- `target.zip`: `cc73b79afbf95216c2a075299fc26e01`
- `submission.md`: `0afcc322f2d540a75344059f0c4aadbc`

## Verdict and Audit Output Lines

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block wording/specification edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`)
- **correctness**: `correct`
- **figures_checked**: `31 deciding figures (6 Step 1 gross active returns, 6 Step 2 execution costs, 6 Step 3 short-leg financing costs, 1 six-sleeve Step 3 mean, 6 net active returns, 6 hurdle margins, plus 6 launch calls and all 11 data-cleaning counts)`
- **mismatches**: `0 deciding-figure mismatches (all 31 deciding figures match to 0.00 pp; 4 answer-block rebuildability and diagnostic-claim items logged under Fix)`
- **decision_reproduces**: `yes` (Approve `OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`; Hold `BALT-CAR`, `NORD-MOM`, `SKAG-REV` against the inclusive 4.50% net active return hurdle)
- **determinism**: `pinned`
- **unpinned_forks**: `none (0 call-flipping unpinned forks; all 42 consistent independent rivals across Steps 1 to 3 and all 2,730 simultaneous Cartesian cross-step combinations keep the exact Approve/Hold call with minimum clearance +0.882 pp and land 100% inside all stated bands)`
- **giveaway_check**: `clean (0 giveaways, hidden sheets, comments, scripts, or deliverable copies across all 16 shipped input files, verified via pdfplumber text/tables and XLSX XML inspection)`

---

## Step 0: Pre-flight

1. **Answer present**: Pass. Final recommendation, supplementary answers (covering both requested deliverables `nsc_sleeve_deployment_review_2027.xlsx` and `nsc_sleeve_deployment_manifest_2027.json` with all computed values and bands), step-by-step solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and alternatives box (6 valid routes, 2 tempting wrong approaches) are all populated.
2. **Inputs belong to this task**: Pass. All 16 files under `/tmp/det-ag_task1-v2/inputs/` match Nordhavn Systematic Capital A/S, the six proposed 2027 sleeves (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`, `BALT-CAR`, `NORD-MOM`, `SKAG-REV`), the 2017-2026 backtest archive, the 2024-2026 execution and prime-broker feeds, the EUR 250.0M allocation, and the 4.50% hurdle.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

All figures below were derived independently in `/tmp/det-ag_task1-v2/work/` (`python3 -I`) from raw shipped files before comparing against the author's blocks.

### 1. Data-Cleaning and Reconciliation Counts

| Dataset / Check | Shipped File(s) | Judge Value | Author Value | Status |
|---|---|---|---|---|
| Eligible 2027 sleeves (`PROPOSED_2027`) | `sleeve_deployment_plan_2027.xlsx` | 6 (2 `DRAFT_2026` excluded) | 6 (2 `DRAFT_2026` excluded) | Exact match |
| Backtest trial-months / configs / months | `research_backtest_trials_2017_2026.csv` | 55,920 / 466 / 120 | 55,920 / 466 / 120 | Exact match |
| Legacy pre-2024 trial rows (`NSC-S1..S6`) | `research_backtest_trials_2017_2026.csv` | 11,778 | 11,778 | Exact match |
| Parent orders raw / exact dups / unique | `execution_parent_orders_2024_2026.csv` | 33,820 / 220 / 33,600 | 33,820 / 220 / 33,600 | Exact match |
| European slash dates (`DD/MM/YYYY`) / Q1 2024 legacy | `execution_parent_orders_2024_2026.csv` | 7,585 / 1,455 | 7,585 / 1,455 | Exact match |
| Daily commingled-fund capital flow records | `fund_capital_flows_2024_2026.csv` | 756 (exact 1:1 date join) | 756 | Exact match |
| Prime-broker borrow invoices raw / dups / unique | `prime_broker_borrow_invoices_2024_2026.csv` | 21,740 / 140 / 21,600 | 21,740 / 140 / 21,600 | Exact match |
| Q1 2024 legacy invoices / recall notices | `prime_broker_borrow_invoices` & `recall_notices` | 771 / 1,519 (100% 1:1 on `RECALLED_MID_MONTH`) | 771 / 1,519 | Exact match |
| Historical utilization support | `prime_broker_borrow_invoices_2024_2026.csv` | 22.004% to 95.499% | 22.0% to 95.5% | Exact match |
| `BALT-CAR` pilot / post-footprint util (wt) | `stock_loan_availability_2026.csv` & `target_short_baskets_2027.csv` | 70.68% / 88.40% | 70.7% / 88.4% | Exact match |
| `JYLL-QUAL` pilot / post-footprint util (wt) | `stock_loan_availability_2026.csv` & `target_short_baskets_2027.csv` | 67.89% / 71.85% (71.849%) | 67.9% / 71.8% | Exact match |

Historical pilot summary reconciliation (`historical_sleeve_cost_summary_2024_2026.xlsx`): all 6 champion gross returns (`champion_ann_gross_return_pct_2017_2026`), all 6 pilot notional-weighted IS bps and execution drags (`pilot_exec_drag_pct_2024_2026`), and all 6 pilot borrow fees and recall buy-ins (restricted to the 180 target-basket tickers, 6,480 invoice-months) match `historical_sleeve_cost_summary_2024_2026.xlsx` to 0.001.

### 2. Deciding Figures Comparison (Judge Independent Derivation vs Author)

- **Step 1 derivation**: Covariance-aware Empirical Bayes shrinkage separating the monthly cross-sectional sleeve common factor `f_t` from idiosyncratic trial deviations `E_{t,m} = R_{t,m} - f_t`, with unbiased annualized idiosyncratic sampling variance `s2_unb = (M/(M-1)) * (144/120) * mean(var_t(E_{t,m}))`, true alpha dispersion `tau^2 = max(var_m(y_m) - s2_unb, 0)`, and shrinkage factor `B = tau^2 / (tau^2 + s2_unb)` (`OREN-VAL` `B = 0.538`, `NORD-MOM` `B = 0.076`).
- **Step 2 derivation**: Nonlinear Control Function execution impact model with first-stage `log(pov) ~ 1 + abs_flow_rate + abs_flow_rate^2 + log(adv) + log(daily_vol) + sleeve_FE` (`F = 27,190`, `R^2 = 0.573`) and volatility-scaled second-stage arrival IS `IS = c0 * half_spread + Y * daily_vol * pov^delta + gamma * daily_vol * v_hat` (`c0 = 0.8833`, `Y = 0.5013`, `delta = 0.5154`, `gamma = -0.0963`), projected at `pov_2027 = (order_notional_eur * 250 / pilot_aum) / adv_eur`, weighted by 2027 scaled order notional, and multiplied by `planned_annual_turnover_2027 / 100`. Note: structural error standard deviation scales strictly linearly with `daily_vol_bps` across all four volatility quartiles (`std(e)/vol = 0.11`), and adding `vol * v_hat` over unscaled `v_hat` has `t = -36.89`.
- **Step 3 derivation**: Two-part specialness-boundary model across all 21,600 unique prime-broker invoice-months (`u` from 22.0% to 95.5%): piecewise quadratic hinge for ongoing invoiced borrow fee (`12 * invoiced_borrow_fee_eur / short_notional_eur * 100`, profiled knot `79.75%`) plus kinked-logit monthly recall probability (`knot 78.0%`) times conditional annualized buy-in severity (`12 * buyin_cost_eur / short_notional_eur * 100`, profiled knot `74.5%`), evaluated at each target stock's post-footprint utilization `(market_borrowed_ex_nsc_eur_m + target_short_notional_eur_m) / lendable_supply_eur_m * 100` and weighted by `short_weight` (identical to `target_short_notional_eur_m / 250` within `6e-7`).

| Sleeve | Step 1 Judge (Author) | Step 2 Judge (Author) | Step 3 Judge (Author) | Net Judge (Author) | Margin vs 4.50% | Launch Call | Match? |
|---|---|---|---|---|---|---|---|
| `OREN-VAL` | 9.893% (9.89%) | 0.842% (0.84%) | 1.069% (1.07%) | +7.982% (+7.98%) | +3.48 pp (+3.48 pp) | Approve | Exact |
| `KATT-VOL` | 11.383% (11.38%) | 3.254% (3.25%) | 1.097% (1.10%) | +7.032% (+7.03%) | +2.53 pp (+2.53 pp) | Approve | Exact |
| `JYLL-QUAL` | 8.215% (8.21%) | 0.547% (0.55%) | 1.270% (1.27%) | +6.397% (+6.40%) | +1.90 pp (+1.90 pp) | Approve | Exact |
| `BALT-CAR` | 9.464% (9.46%) | 0.774% (0.77%) | 6.247% (6.25%) | +2.442% (+2.44%) | -2.06 pp (-2.06 pp) | Hold | Exact |
| `NORD-MOM` | 4.540% (4.54%) | 0.987% (0.99%) | 1.115% (1.12%) | +2.438% (+2.44%) | -2.06 pp (-2.06 pp) | Hold | Exact |
| `SKAG-REV` | 10.347% (10.35%) | 8.319% (8.32%) | 1.090% (1.09%) | +0.938% (+0.94%) | -3.56 pp (-3.56 pp) | Hold | Exact |
| **Step 3 6-Sleeve Mean** | - | - | 1.981% (1.98%) | - | - | - | Exact |

### 3. Internal Consistency, Alternatives Box, and Step-by-Step Hurried-Figure Recomputation

- **Cross-block consistency**: Every sleeve headline figure agrees verbatim across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine. Minor 0.01 pp rounding arithmetic differences in Combine (`JYLL-QUAL` `8.21 - 0.55 - 1.27 = 6.39` vs unrounded `6.397 -> 6.40%`; `NORD-MOM` `4.54 - 0.99 - 1.12 = 2.43` vs unrounded `2.438 -> 2.44%`) and Step 3 (`BALT-CAR` `2.09 + 4.15 = 6.24` vs unrounded `2.090 + 4.157 = 6.247 -> 6.25%`) stem from unrounded component arithmetic.
- **Step 1 hurried & F1 claims**: All 6 F1 5-block OOS sleeve-mean MAE values reproduce to 0.001 pp (`EB 1.768`, `direct 2.627`, `Winsorized 2.714`, `top-5 2.491`, `0.8x raw-M haircut 3.326`, `1.0x full EV haircut 3.989`), as do raw champion `NORD-MOM 10.36%`, Winsorized `10.41%`, and `OREN-VAL` independent haircuts `5.10%` (0.8x) and `3.62%` (1.0x). `NORD-MOM` mean cross-trial correlation is `0.0883` (Pearson off-diagonal) / `0.0888 -> 0.089` (unbiased ICC); `OREN-VAL` is `0.9324 -> 0.932`.
- **Step 2 hurried & F2 claims**: Pilot carry `SKAG-REV = 2.987% -> 2.99%` matches; observational square-root NLS (`delta = 0.50` to `0.52`) gives `Y_ols = 0.076 to 0.081` and `SKAG-REV = 3.25% to 3.31%` (matches); linear IV (`delta = 1.0`) gives `KATT-VOL = 8.02% to 8.69%` (matching author's `8.13%` 2SLS and `8.78%` linear IV). On 2026 high exogenous LP-flow days (`abs_net_flow_rate >= 0.015`, 6 bins), F2 reproduces the exact ordering and scale (`CF 0.618 bps`, `LinIV 1.013 bps`, `Obs_ew 3.131 bps`, `Pilot 4.191 bps` vs author's `0.570`, `1.047` / `0.997`, `3.132`, `4.271` bps). Minor alignment note: Step-by-Step cites `1.047 bps` for linear-in-POV IV while Alternatives cites `0.997 bps` (likely CF linear IV vs 2SLS linear IV; should be labelled explicitly).
- **Step 3 hurried & F3 claims**: Pilot utilization carry `BALT-CAR = 1.255% -> 1.25%`, invoice-only spline `2.090% -> 2.09%`, invoice-only plus 6-sleeve mean pilot recall (`0.055%`) `2.145% -> 2.15%` (note: using `BALT-CAR`'s own pilot recall `0.122%` gives `2.21%`), and linear utilization OLS `4.652% -> 4.65%` all reproduce. On 2026 `u >= 75%` bins, F3 reproduces `TP 0.30 to 0.34 pp`, `Linear 2.82 to 3.00 pp`, `Flat-recall 3.20 to 3.50 pp`, `Invoice-only 3.26 to 3.56 pp`, and `Pilot carry 4.10 to 4.26 pp` (matching author's `0.320`, `2.999`, `3.351`, `3.406`, `4.146 pp`). **Flagged defect (Rule 3 / Rule 6)**: Step-by-Step Step 3 item 4 cites `4.146 pp` identically for BOTH `pilot carry` and `early-kink over-penalty` without defining the early-kink specification (a linear early kink at `k = 60% to 70%` yields `2.03 to 2.41 pp`, while shifting the two-part curve early by +5 to +6 pp yields `3.75 to 4.72 pp`); this appears to be either a duplicate paste or an unspecified shortcut rule.
- **Alternatives box valid routes**:
  1. `V_S1_eb_reml`: Judge REML gives `NORD-MOM = 4.545% -> 4.54%`, `OREN-VAL = 10.01%` (author: `4.54%`, `10.00%`); 0 out-of-band, 0 flips.
  2. `V_S1_cv_cpcv10_5`: Judge CPCV(10,5) gives `NORD-MOM = 4.401% -> 4.40%`, `OREN-VAL = 9.322% -> 9.32%` (exact match); 0 out-of-band, 0 flips.
  3. `V_S1_boot_mbb3`: Author claims `NORD-MOM = 4.22%`, `OREN-VAL = 9.81%`, without stating seed or centering/OOB rule. Judge tested out-of-bag 3-month block bootstrap (`OOB_MBB3`, seeds 42/101/2027: `NORD-MOM 4.27% to 4.36%`, `OREN-VAL 9.32% to 9.39%`), EB-centered MBB3 (`NORD-MOM 4.00%`, `OREN-VAL 9.45% to 9.58%`), and null-centered idiosyncratic MBB3 (`NORD-MOM 3.98%`, `OREN-VAL 9.18%`): all stay 100% inside bands with 0 flips across all seeds. Flagged as `FIX_NOW` to state the exact seed and recentering/OOB rule for `V_S1_boot_mbb3`.
  4. `V_S2_gmm_subred`: Judge 2-step nonlinear GMM with separate subscription/redemption flow instruments gives `SKAG-REV = 8.23% to 8.33%`, `KATT-VOL = 3.21% to 3.26%` (author: `7.94%`, `3.01%`; both inside bands `[7.69, 8.52]` and `[2.80, 3.46]`), 0 flips.
  5. `V_S2_wald_bins20`: Judge 20-bin exogenous flow Wald estimator (`c0 = 1.0` or `0.9` fixed, since half-spread is orthogonal to LP flow bins) gives `SKAG-REV = 8.02% to 8.09%`, `KATT-VOL = 3.08% to 3.14%` (author: `7.89%`, `3.00%`; both inside bands), 0 flips.
  6. `V_S3_joint_profile_hinge`: Judge joint piecewise quadratic hinge on total cost gives `BALT-CAR = 6.25%`, `JYLL-QUAL = 1.31%` (author: `6.27%`, `1.30%`; both inside bands), 0 flips.
- **Alternatives box tempting wrong approaches**:
  1. Standard rigorous workflow (2%-Winsorized champion + observational square-root NLS + invoice-only borrow spline): arithmetic matches author's net returns (`NORD-MOM 10.41 - 0.53 - 1.05 = 8.83%`, `SKAG-REV 12.69 - 3.31 - 1.03 = 8.35%`, `BALT-CAR 11.49 - 0.44 - 2.09 = 8.96%`, approving all 6 sleeves). Ruled out by standard practice (ignoring selection bias on `M=200` trials, ignoring smart-router endogeneity `t = -36.89`, and omitting mandatory recall buy-ins explicitly required by Policy Section 2.3) plus out-of-time diagnostics F1-F3.
  2. Over-simplified raw-M independent haircut + linear-in-POV IV (`delta = 1.0`): arithmetic matches author's net returns (`OREN-VAL 3.62 - 0.84 - 1.07 = 1.71%`, `KATT-VOL 11.38 - 8.13 - 1.10 = 2.15%`, falsely holding both). Ruled out by data (`OREN-VAL` cross-trial correlation `0.932`, `M_eff = 1.15`; empirical impact exponent `delta = 0.515 +/- 0.011`, rejecting `delta = 1.0` at `t = -43.5`) and F1-F2 validation.

---

## Part B: Determinism Analysis

### 1. Committed Answer and Deciding Steps

- **Committed call**: Approve `OREN-VAL` (+7.98%), `KATT-VOL` (+7.03%), `JYLL-QUAL` (+6.40%); Hold `BALT-CAR` (+2.44%), `NORD-MOM` (+2.44%), `SKAG-REV` (+0.94%) against the inclusive 4.50% hurdle.
- **Three independent deciding steps**:
  1. **Step 1 (Gross active return)**: Separating true alpha dispersion from Winner's Curse selection bias while accounting for cross-trial correlation (`NORD-MOM` `M=200`, `rho=0.089` vs `OREN-VAL` `M=120`, `rho=0.932`). Separates Hold `NORD-MOM` from naive Approve, and protects Approve `OREN-VAL` from naive raw-M over-penalization.
  2. **Step 2 (Execution cost at EUR 250M)**: Identifying concave causal market impact (`delta ~ 0.515`) via exogenous daily LP flows (`F = 27,190`) to overcome smart-router toxicity throttling (`v_hat`). Separates Hold `SKAG-REV` (15.5x turnover) from observational NLS Approve, and protects Approve `KATT-VOL` (10x AUM scale-up) from linear-IV (`delta = 1.0`) Hold.
  3. **Step 3 (Short-leg financing cost)**: Modeling the utilization cliff above ~78% including BOTH ongoing borrow fees and forced mid-month recall buy-ins under post-footprint EUR 250M utilization. Separates Hold `BALT-CAR` (88.4% post-footprint util) from pilot/invoice-only Approve, while keeping Approve `JYLL-QUAL` (71.8% post-footprint util) safely below the cliff.

### 2. Evidence Fork Table (26 Rows Run in Code)

Every row below was executed in `python3 -I` under `/tmp/det-ag_task1-v2/work/`. Non-varied steps are held at the golden baseline unless stated (row 26 tests simultaneous Cartesian cross-step variation across 2,730 combinations).

| # | Fork / Alternative | Source | Key Figure(s) Computed | Leaves Band? | Call Flips? | Pin / Resolution | Class |
|---|---|---|---|---|---|---|---|
| 1 | Include `DRAFT_2026` rows in `sleeve_deployment_plan_2027.xlsx` (`SKAG-REV` 150M / 9.2x, `BALT-CAR` 120M / 3.2x) | Choice point (population/scope) | `SKAG-REV` net +4.94%, `BALT-CAR` net +7.39% | Yes | **Yes** (2 flips) | **PINNED (Stated)**: Policy Sec. 1.1: "Only sleeves marked as proposed for 2027 production (`PROPOSED_2027`) are in scope; superseded preliminary 2026 planning drafts (`DRAFT_2026`) are excluded." Prompt also specifies EUR 250M. | Stated |
| 2 | Include firm-wide overhead distractors (market data EUR 554k + compute cluster EUR 591k, split 6 ways = 0.08%/yr) | Choice point (scope/cost) | Shifts every sleeve net by -0.08 pp (even 100% on one sleeve = -0.46 pp) | No | No (0 flips) | **PINNED (Stated)**: Policy Sec. 1.2 explicitly excludes facilities, market-data vendor fees, and compute cluster hosting charges. | Stated |
| 3 | Step 1: Leave 11,778 legacy `NSC-S1..S6` rows unmapped (drop them) | Choice point (data anomaly) | `OREN` 12.43%, `KATT` 13.70%, `JYLL` 9.00%, `NORD` 5.07%, `SKAG` 11.42% | Yes (5 sleeves) | No (0 flips) | **PINNED (Stated)**: Handbook Sec. 1.1 requires mapping `NSC-S1..S6` via `sleeve_code_crosswalk.csv`. | Stated |
| 4 | Step 1: Geometric compounding vs arithmetic `12 * mean` on champion | Choice point (annualizing) | Champion geom +0.14 to +0.54 pp higher (`OREN` 11.16 vs 11.02) | N/A | No (0 flips) | **PINNED (Stated)**: Policy Sec. 2.1 defines "annualized arithmetic gross active return (defined as 12 times expected monthly gross active return)". | Stated |
| 5 | Step 1: Restrict window to last 5y (2022-2026) or last 3y (2024-2026) EB | Choice point (time window) | Last 5y: `KATT` 14.73%, `OREN` 8.64% (0 flips); Last 3y: `SKAG` 14.56% -> net +5.15% | Yes (5 sleeves) | **Yes** (last 3y flips `SKAG`) | **PINNED (Stated + Data)**: Handbook Sec. 2 and `sleeve_champion_registry_2026.csv` pin the 120-month window (Jan 2017 to Dec 2026). Formal stationarity tests across all 6 sleeves find zero break (split-half `p = 0.104 to 0.916`; time trend `p = 0.203 to 0.933`). | Stated |
| 6 | Step 1: Positive-part James-Stein (`S1_EB_JS_pospart`) & HAC Newey-West 3-lag EB (`S1_EB_HAC_nw3`) | Judge rival (estimator neighbor) | JS: `OREN` 9.91, `NORD` 4.60; HAC: `OREN` 9.93, `NORD` 4.79 | **No** (0/6) | **No** (0 flips) | Covered by stated bands; min margin 1.81 to 1.90 pp. | Valid route |
| 7 | Step 1: REML hierarchical EB (`V_S1_eb_reml`) & Median-prior EB (`S1_EB_median_prior`) | Box valid route / Judge rival | REML: `OREN` 10.01, `NORD` 4.54; Median: `OREN` 9.84, `NORD` 4.46 | **No** (0/6) | **No** (0 flips) | Covered by stated bands; min margin 1.88 to 1.96 pp. | Valid route |
| 8 | Step 1: Empirical Bayes on Sharpe ratios (`EB_Sharpe`, shrunk SR times champ vol) | Judge strongest rival (metric family) | `OREN` 10.07, `KATT` 11.58, `JYLL` 8.03, `BALT` 9.77, `NORD` 4.59, `SKAG` 10.60 | **No** (0/6) | **No** (0 flips) | Covered 100% by stated bands; min margin 1.72 pp. | Valid route |
| 9 | Step 1: CPCV(10,5), CPCV(10,5) purged 1m, CPCV(6,3) | Box valid route / Judge rival | CPCV(10,5): `OREN` 9.32, `NORD` 4.40; Purged: `OREN` 9.24, `NORD` 4.65; (6,3): `OREN` 9.05, `NORD` 4.74 | **No** (0/6) | **No** (0 flips) | Covered 100% by stated bands; min margin 0.98 to 1.37 pp. | Valid route |
| 10 | Step 1: Out-of-bag 3m Block Bootstrap (`OOB_MBB3`), EB-centered MBB3, Parametric MVN MC (3 seeds: 42, 101, 2027) | Box valid route / Seed check | OOB: `OREN` 9.32-9.39, `NORD` 4.27-4.36; EB-MBB: `OREN` 9.45-9.58, `NORD` 4.00; ParamMC: `OREN` 9.75, `NORD` 4.09-4.12 | **No** (0/6) | **No** (0 flips) | Covered 100% by stated bands across all 3 seeds; min margin 1.43 to 1.51 pp. (Seed/rule for `V_S1_boot_mbb3` flagged under Fix.) | Valid route |
| 11 | Step 1: Uncentered raw empirical plug-in MBB (`S1_MBB3_raw_emp`) & 5-fold CV (`cv5`) / Walk-Forward 5y | Judge stress rival (under-correcting / noisy CV) | Raw MBB: `NORD` 5.88, `BALT` 10.82, `SKAG` 11.95; `cv5`: `KATT` 13.08 (= raw champ), `NORD` 1.96 | Yes (4-5 sleeves) | **No** (0 flips) | **Refuted by standard practice**: uncentered plug-in MBB treats pure noise variance (`5.61/6.10` in `NORD-MOM`) as true dispersion (White 2000 / Hansen 2005 SPA require recentering); 5-fold CV collapses identically to raw champion on `KATT-VOL`/`SKAG-REV` when one model wins all 5 overlapping 80% folds. Even so, 0 calls flip. | Refuted (standard practice) |
| 12 | Step 1: Raw / 2%-Winsorized champion vs naive raw-M independent haircut (0.8x / 1.0x) | Box wrong approaches / Notes | Raw/Win2 `NORD` 10.36/10.41% (flips `NORD`); raw-M `OREN` 5.10/3.62% (flips `OREN`) | Yes | **Yes** (flips) | **PINNED (Standard practice + Data)**: `NORD-MOM` spans 200 nearly orthogonal trials (`rho=0.089`, `B=0.076`); `OREN-VAL` spans 120 nearly colinear trials (`rho=0.932`, `M_eff=1.15`). Ruled out by F1 OOS validation (`1.768` vs `2.627-3.989 pp`). | Refuted (data + practice) |
| 13 | Step 2: Keep 220 exact duplicate `order_id` rows OR drop 7,585 `DD/MM/YYYY` slash dates | Choice point (data anomalies) | Dups: `SKAG` 8.36, `KATT` 3.26; Drop slash: `SKAG` 8.11, `KATT` 3.22 | **No** (0/6) | **No** (0 flips) | **PINNED (Stated)**: Handbook Sec. 1.2 mandates deduplication per unique `order_id` and parsing both ISO and European slash dates. | Stated |
| 14 | Step 2: Volatility-normalized CF (`IS/vol`), linear 1st-stage CF, `sub+red` CF, `gross_flow` CF, notional-weighted CF, Huber-robust CF | Judge rivals (CF family & weights) | `SKAG` 8.17-8.34%, `KATT` 3.14-3.27%, `OREN` 0.83-0.84% | **No** (0/6) | **No** (0 flips) | Covered 100% by stated bands; min margin 1.90 pp. | Valid route |
| 15 | Step 2: Fixed square-root law (`delta=0.5`) 2SLS (levels & `IS/vol`), 2-step nonlinear GMM (`sub+red` & `abs_net`), 20-bin Wald (`c0=1.0`), Almgren-Chriss `sqrt(pov)+pov` CF | Judge strongest rivals / Box valid routes | 2SLS d=0.5: `SKAG` 8.09-8.10, `KATT` 3.12; GMM2: `SKAG` 8.23-8.33, `KATT` 3.21-3.26; Wald20: `SKAG` 8.09, `KATT` 3.14; AC sqrt+lin: `SKAG` 8.38, `KATT` 3.34 | **No** (0/6) | **No** (0 flips) | Covered 100% by stated bands; min margin 1.90 to 1.91 pp. | Valid route |
| 16 | Step 2: Sleeve-specific CF, BUY/SELL separate CF, 2025-2026 only CF, 2026 only CF | Judge rivals (heterogeneity & window) | Sleeve-specific: `SKAG` 8.21, `KATT` 3.16; BUY/SELL: `SKAG` 8.33, `KATT` 3.27; 2025-26: `SKAG` 8.23, `KATT` 3.26; 2026: `SKAG` 8.25, `KATT` 3.31 | **No** (0/6) | **No** (0 flips) | Covered 100% by stated bands; min margin 1.90 to 1.91 pp. | Valid route |
| 17 | Step 2: Unscaled additive Control Function (`IS = c0*s + Y*vol*pov^d + gamma*v_hat`, omitting `vol * v_hat`) | Judge first reading (literal Step-by-Step) | `c0=1.158, Y=0.425, d=0.494`; `SKAG` 7.43%, `KATT` 2.80%, all other 4 sleeves inside band | Yes (`SKAG` -0.26 pp below `[7.69, 8.52]`) | **No** (0 flips; minM 1.93 pp) | **Refuted by data (`t = -36.89`)**: structural error `std(e)` and toxicity slope scale strictly linearly with `daily_vol_bps` (`slope(e/vol on v_hat)` constant at `-0.10` across all 4 vol quartiles); omitting `vol * v_hat` induces heteroskedastic OVB (`t = -36.89`). Flagged under Fix to document `vol * v_hat` in Step-by-Step. | Refuted (data; Rule 6 Fix) |
| 18 | Step 2: Equal-weight 2027 IS projection vs notional-weight, OR capping/splitting `POV_2027 > 1.0` | Choice point (weighting & ceiling) | EW proj: `SKAG` 4.44% (flips `SKAG`!); Cap POV<=1: `KATT` 2.72%, `SKAG` 8.02% (0 flips); Split >100% ADV: `KATT` 2.58%, `SKAG` 7.86% (0 flips) | Yes | **Yes** for EW proj; **No** for cap/split | **PINNED (Stated)**: Policy Sec. 2.2 explicitly pins "scaling each sleeve's historical parent execution order sizes proportionally from pilot capital to EUR 250.0 million, weighting implementation shortfall by 2027 traded order notional, and multiplying by the sleeve's planned 2027 annual two-way traded notional turnover". | Stated |
| 19 | Step 2: Observational square-root NLS (`Y_ols ~ 0.08`) vs Linear-in-POV IV (`delta = 1.0`) | Box wrong approaches / Notes | Obs NLS: `SKAG` 3.25-3.31% (flips `SKAG`); Linear IV: `KATT` 8.02-8.69% (flips `KATT`) | Yes | **Yes** (flips) | **PINNED (Standard practice + Data)**: Obs NLS fails to instrument smart-router toxicity throttling (`corr(e_struct, vol*v_hat) = -0.62`, `F = 27,190`); linear `delta = 1.0` rejected at `t = -43.5` (`delta = 0.515 +/- 0.011`) and worse on 2026 F2 (`1.01` vs `0.62 bps`). | Refuted (data + practice) |
| 20 | Step 3: De-censor mid-month recalled borrow fees (`HELD_FULL_MONTH` only, or `360 / days_billed` scaling) | Judge strongest rival (censoring treatment) | Full-month only: `BALT` 6.62%, M6 2.05%; Daily-360: `BALT` 6.71%, M6 2.06%; Joint Hinge 360: `BALT` 6.71%, M6 2.09%; LocalLin 360: `BALT` 6.82%, M6 2.09% | **No** (0/7) | **No** (0 flips) | Covered 100% by author's upward-asymmetric bands (`BALT` `[5.91, 6.95]`, `MEAN6` `[1.88, 2.11]`); min margin 1.84 to 1.89 pp. | Valid route |
| 21 | Step 3: Probit recall, notional-weighted two-part, Joint quadratic/cubic hinge, Cubic spline, Local-linear kernel (`bw=1.5`), Isotonic regression, GBR (2 seeds), Exponential specialness curve, 2025-26 / 2026 only | Box valid route / Judge rivals | `BALT` 6.12% (Exp) to 6.53% (2026-only); `JYLL` 1.25% to 1.31%; `MEAN6` 1.90% to 2.03% | **No** (0/7) | **No** (0 flips) | Every single model family lands 100% inside all 6 sleeve bands AND `MEAN6` `[1.88, 2.11]`; 0 flips. | Valid route |
| 22 | Step 3: Keep 140 duplicate invoices OR equal-weight 30 target stocks vs `short_weight` | Choice point (anomalies & weighting) | Dups: `BALT` 6.24%, M6 1.98%; Eq-wt stocks: `BALT` 6.11%, M6 1.96% | **No** (0/7) | **No** (0 flips) | Both pinned by Handbook Sec. 1.2 (dedup) and Policy Sec. 2.3 (weighted by target 2027 short-position notional); even unpinned they stay inside bands with 0 flips. | Stated |
| 23 | Step 3: Double-count `nsc_pilot_short` in post-footprint utilization (`ex_nsc + pilot + target`) | Choice point (formula error) | `BALT` util 90.40% -> cost 8.28%, M6 2.34% | Yes (`BALT`, `MEAN6`) | **No** (0 flips) | **PINNED (Stated)**: Handbook Sec. 4 defines `market_borrowed_ex_nsc_eur_m` as "external market borrowed inventory excluding Nordhavn Systematic Capital"; Policy Sec. 2.3 evaluates total market demand including NSC's EUR 250M short demand (replacing pilot, not adding to it). | Stated |
| 24 | Step 3: Fit curve on target-basket tickers only (dropping 15,120 `EUxxx` prime-broker rows) | Choice point (sample scope) | `BALT` 8.77%, M6 2.39% | Yes (`BALT`, `MEAN6`) | **No** (0 flips) | **Refuted by data**: target-basket tickers max out at 77.0% utilization (zero support in the 78%-95.5% specialness cliff), whereas all 21,600 invoices are from the firm's prime-broker book; even so, 0 flips. | Refuted (data) |
| 25 | Step 3: Pilot utilization carry, invoice-only spline, flat-recall spline, or linear utilization OLS | Box wrong approaches / Notes | `BALT`: pilot 1.25%, inv-only 2.09%, flat-rec 2.15-2.21%, linear OLS 4.65% (all flip `BALT`!) | Yes | **Yes** (flips `BALT`) | **PINNED (Stated + Data)**: Policy Sec. 2.3 explicitly requires BOTH ongoing borrow fees AND forced recall buy-ins under post-deployment market utilization. Linear OLS is refuted by the sharp cliff above 78% (F3 MAE `2.97` vs `0.32 pp`). | Stated + Data |
| 26 | **Simultaneous Cartesian cross-step stress test** (`15 S1 x 13 S2 x 14 S3 = 2,730` combos of independent judge defensible rivals) | Multi-step robustness | `OREN` [+7.12, +8.12], `KATT` [+6.66, +7.56], `JYLL` [+5.58, +6.50], `BALT` [+1.87, +3.62], `NORD` [+1.84, +2.72], `SKAG` [+0.81, +2.09] | **No** (0/42 individual) | **No** (0 / 2,730 flips) | Minimum clearance to 4.50% across all 2,730 combinations is **+0.882 pp** (`JYLL-QUAL` +1.08 pp above, `BALT-CAR` -0.88 pp below). | Robust |

### 3. Convention Check (Part B Step 5)

- **Scope (`PROPOSED_2027` vs `DRAFT_2026`, overhead exclusion)**: **Stated** (`NSC_Sleeve_Deployment_Policy_2027.pdf` Sections 1.1 and 1.2).
- **Accounting identity, arithmetic gross return, proportional 250M order scaling & notional weighting, post-footprint total short financing including recalls**: **Stated** (`NSC_Sleeve_Deployment_Policy_2027.pdf` Sections 2, 2.1, 2.2, 2.3).
- **Legacy crosswalk, date parsing (`DD/MM/YYYY`), deduplication per unique ID**: **Stated** (`NSC_Trading_Operations_Handbook_2026.pdf` Sections 1.1 and 1.2).
- **120-month backtest evaluation window (`2017-01-31` to `2026-12-31`)**: **Stated** (`NSC_Trading_Operations_Handbook_2026.pdf` Section 2 and `sleeve_champion_registry_2026.csv`) and confirmed stationary in data.
- **Step 2 heteroskedastic control function (`vol * v_hat`)**: **Forced** by data (`t = -36.89`, constant `-0.10` vol-normalized toxicity slope across all volatility quartiles), and corroborated by all consistent non-CF IV/GMM/Wald estimators landing inside the same bands; missing sentence in Step-by-Step flagged under Fix.
- **Step 3 ongoing borrow fee censoring (raw invoiced vs de-censored 360-day / full-month)**: Both conventions are **admitted** by the author's upward-asymmetric bands (`BALT-CAR` `5.91% to 6.95%`, `MEAN6` `1.88% to 2.11%`) and produce identical launch calls.

### 4. Prompt-Instruction Replay and Literally Named Population (Part B Step 6 & Rule 4)

1. *"Should Nordhavn Systematic Capital approve any of its quantitative equity sleeves for EUR 250 million 2027 live deployment against the 4.50 percent net expected active return hurdle?"*
   - Literal reading: Evaluate every proposed EUR 250M 2027 sleeve (`PROPOSED_2027` in `sleeve_deployment_plan_2027.xlsx`, excluding the 150M/120M `DRAFT_2026` rows per Policy Sec. 1.1) independently against the inclusive 4.50% hurdle and state which sleeves (if any) to approve. Author obeys literally; pricing the literally named population by the blocks' steps yields the exact golden call.
2. *"Each sleeve's expected 2027 gross active return, execution cost, and short-leg financing cost in percent per year go into an Excel workbook alongside the launch calls."*
   - Literal reading: Report all three annualized rate components (% per year) and launch calls for all six sleeves in an Excel workbook. Author obeys literally (`nsc_sleeve_deployment_review_2027.xlsx` summarized with all 18 rates, 6 net returns, bands, and calls).
3. *"Our order-management system also loads a JSON deployment manifest carrying each sleeve's approval status and those three annual rate components."*
   - Literal reading: Deliver a JSON manifest with each sleeve's approval status and the three annual rate components. Author obeys literally (`nsc_sleeve_deployment_manifest_2027.json` specified with those fields).

### 5. Margin, Reproducibility (Seeds), Data Anomalies, and Giveaways

- **Margin (Part B Step 7)**: Golden clearances to 4.50% are `+3.48 pp` (`OREN-VAL`), `+2.53 pp` (`KATT-VOL`), `+1.90 pp` (`JYLL-QUAL`), `-2.06 pp` (`BALT-CAR`), `-2.06 pp` (`NORD-MOM`), and `-3.56 pp` (`SKAG-REV`). Across all 2,730 simultaneous Cartesian combinations of 42 defensible independent rivals, zero sleeves cross 4.50%, and the tightest worst-case combination clears 4.50% by `+0.882 pp` (`BALT-CAR` max net +3.62%, `JYLL-QUAL` min net +5.58%). Neither a fail nor a thin margin.
- **Reproducibility / Seeds (Part B Step 9)**: All three golden estimators (`eb_unb`, `CF_vol_quad`, `TP_allraw`) are 100% closed-form / deterministic (no random seed needed). One listed valid route in the Alternatives box (`V_S1_boot_mbb3`) uses a block bootstrap without stating a seed; testing three seeds (`42`, `101`, `2027`) on properly recentered / out-of-bag MBB3 and parametric MVN Winner's Curse Monte Carlo keeps every sleeve inside its band with 0 call flips. Stating the seed for `V_S1_boot_mbb3` is a `FIX_NOW` must-fix, not a fail.
- **Data Anomalies (Part B Step 10)**: Every anomaly in the pack has an explicit documented policy in `NSC_Sleeve_Deployment_Policy_2027.pdf` or `NSC_Trading_Operations_Handbook_2026.pdf`: 2 `DRAFT_2026` rows (excluded), 3 overhead distractor files (excluded), 11,778 + 1,455 + 771 legacy `NSC-S1..S6` codes (crosswalked 1:1), 220 exact duplicate parent orders and 140 exact duplicate borrow invoices (deduplicated on primary ID), 7,585 European slash dates (`DD/MM/YYYY`, standardized to ISO), and 1,519 `RECALLED_MID_MONTH` invoices (1:1 join to recall notices). Zero missing values (`NaN = 0`) across all 10 CSV files.
- **Giveaways (Part B Step 11)**: Clean. Automated scan of all 3 PDFs (via `pdfplumber`) and all 3 XLSX files (all sheets visible, zero comments, full XML inspection) found zero leaks of post-model golden figures or recommendations (the lone substring `'0.99'` in `historical_sleeve_cost_summary_2024_2026.xlsx` is `OREN-VAL`'s raw pilot borrow fee `0.994%`, unrelated to `NORD-MOM`'s 0.99% execution cost).

---

## Gates A to E Summary

- **Gate A (Correctness)**: **PASS** (all 31 deciding figures and all cleaning counts reproduce to 0.00 pp; minor answer-block rebuildability and diagnostic-text items flagged under `FIX_NOW`).
- **Gate B (Completeness & Action Vocabulary)**: **PASS** (every decisive rule, threshold, capital basis, formula, and action term - `Approve`, `Hold in Research`, all six sleeve IDs, `4.50`, `250`, `order-management`, `JSON` - appears verbatim in the shipped files; zero external dependencies).
- **Gate C (Uniquely Forced & Margin Robustness)**: **PASS** (0 call flips across 42 independent rivals and 2,730 simultaneous Cartesian cross-step combinations; minimum Cartesian clearance +0.882 pp; all 42 consistent rivals fall 100% inside stated bands).
- **Gate D (Analytical Hardness, Not Semantics)**: **PASS** (every call-flipping alternative fails on documented policy rules or verifiable statistical/econometric error, never on prompt semantics).
- **Gate E (Prompt Unambiguous on Decision, Open on Method)**: **PASS** (decision, basis, units, hurdle, and deliverables are pinned; methodology is left completely open).

---

## Fix (Disposition: `FIX_NOW` - Answer Blocks Only)

Where: **`solution` (`submission.md` only; zero edits to `prompt.txt` or `target.zip`)**.

1. **Step-by-Step, Independent Step 2, item 3 (Rule 6 - rebuild on its own)**:
   - Add the exact first-stage and second-stage Control Function specification so a reader reproduces `c0 = 0.883`, `Y = 0.501`, `delta = 0.515` without guessing: state that the first-stage `log(pov)` regression includes both linear and quadratic daily LP flow intensity (`abs(net_flow)/nav` and its square) alongside `log(adv)`, `log(daily_vol)`, and sleeve indicators, and that the second-stage arrival IS regression scales the toxicity control-function term by daily volatility (`gamma * daily_vol * v_hat`, or equivalently volatility-normalized `IS / daily_vol`), noting that omitting the `daily_vol` interaction is rejected in the data at `t = -36.89` (and attenuates `Y` to `0.425` / `SKAG-REV` to `7.43%`, still Hold).
2. **Alternatives box, `V_S1_boot_mbb3` (Part B step 9 / Rule 3 - missing seed & centering rule)**:
   - State the fixed random seed and exact recentering or out-of-bag Winner's Curse debiasing rule used for `V_S1_boot_mbb3` (e.g., out-of-bag or EB-recentered 3-month block bootstrap with fixed seed, distinguishing it from uncentered raw empirical plug-in bootstrap which treats estimation noise as true alpha dispersion).
3. **Step-by-Step, Independent Step 3, item 4 & Combine (Rule 3 / Rule 6 - duplicated F3 figure & rounding/recall clarity)**:
   - Inspect and correct or specify the duplicated `4.146 pp` cited for BOTH `pilot carry` and `early-kink over-penalty` in Step 3 item 4 (either correct a copy-paste error or define the exact early-kink over-penalty model that yields `4.146 pp`).
   - Note explicitly that `flat pilot recall 2.15%` adds the six-sleeve mean pilot recall (`+0.055 pp` to `2.090%`; `BALT-CAR`'s own pilot recall adds `+0.122 pp` to `2.21%`), and add one parenthetical noting that Combine net figures (`JYLL-QUAL +6.40%`, `NORD-MOM +2.44%`) and `BALT-CAR` Step 3 (`2.09% + 4.15% = 6.25%`) reflect unrounded component arithmetic (`2.090% + 4.157% = 6.247%`).
4. **Step-by-Step Step 2 item 4 vs Alternatives box (Rule 6 - cross-block diagnostic alignment)**:
   - Clarify the label difference between `1.047 bps` (`linear-in-POV IV` in Step-by-Step Step 2 item 4) and `0.997 bps` (Alternatives box wrong approach 2) by naming which corresponds to Control Function `delta = 1.0` versus 2SLS `delta = 1.0`, and naming the 2026 high-flow exogenous bin basis used for F2.
