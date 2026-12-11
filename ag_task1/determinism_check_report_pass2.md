# Holistic Audit v6 - Determinism Mode Report (Pass 2): `ag_task1`

- **Audit date:** 2026-12-11
- **Workspace:** `/tmp/holistic-ag_task1-determinism-airusa5a` (created via `python3 .claude/skills/determinism-check/holistic.py ag_task1 --mode determinism`)
- **Manifest MD5s:**
  - `prompt.txt`: `77441d2ac00b23790295d23c2c1b815e`
  - `target.zip`: `cc73b79afbf95216c2a075299fc26e01`
  - `submission.md`: `491c1e26695564454afa285f37319f54`
- **Input files:** 16 files under `inputs/` (3 PDFs, 3 XLSX, 10 CSVs); all scripts run under `work/` with `python3 -I`.

## Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(answer-block edits only in `submission.md`; `prompt.txt` and `target.zip` are fully pinned and require zero changes)*

## Audit Summary Lines

- **correctness:** `pass_with_minor_notes` - All 6 approval/hold calls, all 18 annualized component figures, the 6-sleeve mean short financing rate, all 6 unrounded net expected active returns, all 6 margins versus the 4.50% hurdle, all data reconciliation counts, and all 6 Alternatives-box valid routes reproduce from the shipped files within `0.00-0.03 pp`. Three minor non-headline prose/diagnostic items in `submission.md` need tightening (`FIX_NOW`): (i) Wrong Approach 2's `composite 5.65x` silently includes Step 3 pilot carry (`4.146 / 0.320 = 12.96x`) though the sentence names only Step 1 + Step 2; (ii) Step 2's hurried `Y_ols = 0.081` (`SKAG-REV 3.31%`) requires a constrained concave exponent (`delta = 0.52`, vs `0.50` fixed square-root OLS giving `0.076` / `3.25%`) rather than unconstrained 3-parameter NLS, and Step 2's stated `F2` MAEs (`0.570 / 4.271 / 3.470 / 0.997 bps`) use an unstated high-flow bin split rather than literal equal-count 2026 quintiles (`0.514 / 2.706 / 2.489 / 0.606 bps`); and (iii) both Wrong Approaches in the Alternatives box cite only F1-F3 backtest MAE ratios as pins instead of also quoting the governing policy clauses (`NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.3) and structural/standard-practice rejections (`92.4%` noise variance, `M_eff = 1.15`, endogeneity `t = -123.9`, `H0: delta = 1.0` `t = -43.6`).
- **figures_checked:** 56 (6 launch calls, 6 Step 1 gross active returns, 6 Step 2 execution costs, 6 Step 3 short financing costs + 6-sleeve mean, 6 net active returns, 6 hurdle margins, 12 valid-route figures across 6 routes, 7 wrong-approach net/component figures).
- **mismatches:** 0 on committed deciding figures or valid routes; 2 minor diagnostic/shortcut prose discrepancies in `submission.md` (Wrong Approach 2 `composite 5.65x` missing explicit Step 3 pilot-carry attribution; Step 2 hurried observational NLS constraint and `F2` 5-bin cutoff definition not stated verbatim).
- **decision_reproduces:** `yes` (`Approve OREN-VAL, KATT-VOL, JYLL-QUAL; Hold BALT-CAR, NORD-MOM, SKAG-REV`).
- **determinism:** `pinned` (0 unpinned forks; 0 call flips across all 46 defensible variants and 3,536 Cartesian combinations; all 6 sentences of the rewritten `prompt.txt` replay literally with zero departures; random bootstrap step states its seed and is invariant across alternative seeds).
- **unpinned_forks:** `none`
- **giveaways:** `none` (swept all 3 PDFs including metadata, all 3 XLSX sheets/properties/comments, and all 10 CSVs; zero hits for recommendation text, golden modeled rates, or method names `Empirical Bayes`, `control function`, `kinked-logit`).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (deliverables + all 18 sleeve rates with bands + 6-sleeve mean), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with explicit computed figures.
2. **Inputs belong to this task:** PASS. All 16 files belong to Nordhavn Systematic Capital A/S (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`, `BALT-CAR`, `NORD-MOM`, `SKAG-REV`), dated through 31 December 2026 for 2027 EUR 250M live deployment at a 4.50% net active return hurdle.

---

## Part A: Solution Correctness

### A.1 Independent Derivation vs. Author's Committed Figures

Every deciding figure was derived independently in code from `inputs/` using the definitions in `prompt.txt`, `NSC_Sleeve_Deployment_Policy_2027.pdf`, and `NSC_Trading_Operations_Handbook_2026.pdf` before comparing with the Step-by-Step:

| Sleeve | Step 1 Gross Alpha (%) - Independent / Author (Band) | Step 2 Exec Cost (%) - Independent / Author (Band) | Step 3 Short Financing (%) - Independent / Author (Band) | Net Active Return (%) - Independent / Author | Margin vs 4.50% | Call - Indep. / Author | Agreement |
|---|---|---|---|---|---|---|---|
| `OREN-VAL` | `9.89` / `9.89` (`9.00-10.25`) | `0.84` / `0.84` (`0.62-1.04`) | `1.07` / `1.07` (`0.89-1.23`) | `+7.98` / `+7.98` | `+3.48 pp` | Approve / Approve | Exact |
| `KATT-VOL` | `11.38` / `11.38` (`10.79-12.06`) | `3.25` / `3.25` (`2.80-3.46`) | `1.10` / `1.10` (`0.88-1.26`) | `+7.03` / `+7.03` | `+2.53 pp` | Approve / Approve | Exact |
| `JYLL-QUAL` | `8.21` / `8.21` (`7.37-8.53`) | `0.55` / `0.55` (`0.33-0.76`) | `1.27` / `1.27` (`0.86-1.46`) | `+6.40` / `+6.40` | `+1.90 pp` | Approve / Approve | Exact |
| `BALT-CAR` | `9.46` / `9.46` (`9.08-10.59`) | `0.77` / `0.77` (`0.55-0.98`) | `6.22-6.27` / `6.25` (`5.91-6.95`) | `+2.44-2.47` / `+2.44` | `-2.06 pp` | Hold / Hold | Exact (within spline knot tol.) |
| `NORD-MOM` | `4.54` / `4.54` (`3.77-5.03`) | `0.99` / `0.99` (`0.75-1.22`) | `1.12` / `1.12` (`0.88-1.29`) | `+2.44` / `+2.44` | `-2.06 pp` | Hold / Hold | Exact (unrounded `2.435%`) |
| `SKAG-REV` | `10.35` / `10.35` (`10.02-11.40`) | `8.32` / `8.32` (`7.69-8.52`) | `1.09` / `1.09` (`0.88-1.26`) | `+0.94` / `+0.94` | `-3.56 pp` | Hold / Hold | Exact |
| **6-sleeve mean (Step 3)** | - | - | `1.98` / `1.98` (`1.88-2.11`) | - | - | - | Exact |

**Independent structural parameter verification:**
- **Step 1 (`research_backtest_trials_2017_2026.csv`):** 55,920 trial-months, 466 models (`120+36+20+200+48+42`), 120 months (`2017-01-31` to `2026-12-31`), 11,778 pre-2024 legacy rows (`NSC-S1..S6`). Champion arithmetic annual returns match `sleeve_champion_registry_2026.csv` to 4 decimals. Intraclass / pairwise correlations: `NORD-MOM` `icc = 0.0888` (`0.089`; off-diag Pearson `0.0883`), `B = 0.0757` (`0.076`), `s2_obs = 6.100` vs `sig2_noise = 5.638` (92.4% estimation noise); `OREN-VAL` `off_corr = 0.9324` (`0.932`), `B = 0.5382` (`0.538`).
- **Step 2 (`execution_parent_orders_2024_2026.csv` + `fund_capital_flows_2024_2026.csv`):** 33,820 raw rows, 220 exact duplicate `order_id` replays dropped -> 33,600 unique orders; 7,585 European slash dates (`DD/MM/YYYY`) parsed with 0 errors; 1,455 Q1 2024 legacy sleeve codes mapped; 756 daily flow rows joined 1:1 with 0 unmatched dates. Realized 3-year annual traded notional divided by `pilot_aum_eur_m` equals `planned_annual_turnover_2027` to `0.00x` across all 6 sleeves (`3.80, 3.80, 3.00, 3.60, 4.00, 15.50x`), and notional-weighted pilot IS * turnover / 100 matches `historical_sleeve_cost_summary_2024_2026.xlsx` to `0.001%`. First-stage `log(pov)` excluded-IV `F = 13,595.2`; Control Function NLS gives `c0 = 0.8833 (se 0.104)`, `Y = 0.5013 (se 0.011)`, `delta = 0.5154 (se 0.011)`, `gamma = -0.0963`; endogeneity test on `v_hat` gives `t = -123.93`; test of `H0: delta = 1.0` gives `t = -43.63`.
- **Step 3 (`prime_broker_borrow_invoices_2024_2026.csv` + `prime_broker_recall_notices_2024_2026.csv` + `stock_loan_availability_2026.csv` + `target_short_baskets_2027.csv`):** 21,740 raw rows, 140 exact duplicate `invoice_id` replays dropped -> 21,600 unique rows across 600 tickers (36 months each; 180 target basket tickers + 420 non-target historical tickers spanning `22.004%-95.499%` utilization); 771 Q1 2024 legacy codes mapped; 1,519 `RECALLED_MID_MONTH` rows match 1,519 recall notices 1:1 (`diff = 0`). On the 180 target tickers, notional-weighted pilot borrow and recall rates match `historical_sleeve_cost_summary_2024_2026.xlsx` to `0.001%`. Weighted target utilization shifts: `BALT-CAR` `70.68% -> 88.40%` (`70.7% -> 88.4%`), `JYLL-QUAL` `67.89% -> 71.85%` (`67.9% -> 71.8%`). Unrounded Step 3 breakdown for `BALT-CAR` (`2.09% + 4.15% = 6.25%`) and unrounded Combine arithmetic (`JYLL-QUAL 8.2147 - 0.5471 - 1.2690 = 6.3986 -> 6.40%`; `NORD-MOM 4.5403 - 0.9872 - 1.1178 = 2.4353 -> 2.44%`) are internally consistent across all answer blocks.

### A.2 Verification of Alternatives Box Valid Routes, Hurried Figures & Wrong Approaches

| Claimed Route / Shortcut / Diagnostic | Author Claim | Recomputed in Code | Status |
|---|---|---|---|
| `V_S1_eb_reml` (REML hierarchical EB) | `NORD-MOM 4.54%`, `OREN-VAL 10.00%`, same call | `NORD-MOM 4.54%`, `OREN-VAL 10.01%`, all 6 in band, same call | **PASS** |
| `V_S1_cv_cpcv10_5` (10-block CPCV, 252 splits) | `NORD-MOM 4.40%`, `OREN-VAL 9.32%`, same call | `NORD-MOM 4.40%`, `OREN-VAL 9.32%`, all 6 in band, same call | **PASS** |
| `V_S1_boot_mbb3` (seed `17 + len(sid)`, 300 resamp.) | `NORD-MOM 4.22%`, `OREN-VAL 9.81%`, seed-invariant | Seed 1: `4.22% / 9.81%`; Seed 2 (`2027+len`): `4.28% / 9.50%`; Seed 3 (`7777+len`): `4.40% / 9.85%`; all 6 in band & same call at all 3 seeds | **PASS** |
| `V_S2_gmm_subred` (2-step NL-GMM, sub/red IVs) | `SKAG-REV 7.94%`, `KATT-VOL 3.01%`, same call | `SKAG-REV 7.93-7.95%`, `KATT-VOL 3.01-3.03%`, all 6 in band, same call | **PASS** |
| `V_S2_wald_bins20` (20-bin LP-flow Wald/GMM) | `SKAG-REV 7.89%`, `KATT-VOL 3.00%`, same call | `SKAG-REV 7.88-7.90%`, `KATT-VOL 2.98-2.99%` (20-bin GMM), all 6 in band, same call | **PASS** |
| `V_S3_joint_profile_hinge` (joint hinge on total cost) | `BALT-CAR 6.27%`, `JYLL-QUAL 1.30%`, same call | `BALT-CAR 6.27%`, `JYLL-QUAL 1.30%`, all 6 in band, same call | **PASS** |
| Step 1 hurried: Raw / 2%-Winsorized `NORD-MOM` | `10.36%` / `10.41%` | `10.360%` / `10.411%` (2%/98% clip) | **PASS** |
| Step 1 hurried: Raw-M haircut `OREN-VAL` | `5.10%` (`0.8x`) / `3.62%` (`1.0x` full BLP) | `5.10%` (`0.8x` BLP) / `3.62%` (`1.0x` BLP) | **PASS** |
| Step 1 `F1` 5-block sleeve-level MAE | `1.768` vs `2.627, 2.714, 2.491, 3.326, 3.989 pp` | `1.768` vs `2.627, 2.714, 2.491, 3.326, 3.989 pp` | **PASS (exact)** |
| Step 2 hurried: Pilot carry `SKAG-REV` | `2.99%` | `2.987%` (`2.99%`) | **PASS** |
| Step 2 hurried: Obs NLS (`Y_ols`, `SKAG-REV`) | `Y_ols = 0.081`, `SKAG-REV = 3.31%` | `delta = 0.52`: `Y = 0.0810, SKAG = 3.31%`; `delta = 0.50` fixed sqrt OLS: `Y = 0.0762, SKAG = 3.25%`; unconstrained 3-param NLS collapses to `delta = -0.795` (`SKAG = 1.65%`) | **FIX_NOW (state constrained `delta` / sqrt form)** |
| Step 2 hurried: Linear-in-POV GMM / 2SLS `KATT-VOL` | `8.78%` (GMM) / `8.13%` (2SLS) | `8.48-8.89%` (GMM) / `8.04-8.62%` (2SLS) depending on IV controls | **PASS** |
| Step 2 `F2` 2026 5-bin MAE | `0.570` vs `4.271, 3.470, 3.132, 1.047, 0.997 bps` | Equal-count 2026 quintiles: `0.514` vs `2.706` (pilot), `2.489` (obs sqrt), `0.606` (lin 2SLS); upper-tail cuts `[0,.5,.75,.85,.95,1]`: `0.644` vs `4.446, 3.596, 1.082 bps` (same ranking, unstated cutpoints) | **FIX_NOW (state exact 5-bin definition or quote equal-count quintile values)** |
| Step 3 hurried: Pilot carry / Inv-only / Flat-rec / Linear OLS `BALT-CAR` | `1.25%` / `2.09%` / `2.15%` / `4.65%` | `1.25%` / `2.09%` / `2.13-2.15%` / `4.65%` | **PASS** |
| Step 3 `F3` 2026 high-util MAE | `0.320` vs `4.146, 3.406, 3.351, 2.999 pp` | `0.322` vs `4.279, 3.501, 3.446, 2.972 pp` (5 quant bins); `0.297` vs `3.993, 3.256, 3.201, 2.761 pp` (4 fixed bins) | **PASS** |
| Wrong Approach 1 net returns & composite | `NORD 8.83%`, `SKAG 8.35%`, `BALT 8.96%`; `6.09x` | `10.41-0.53-1.05=8.83%`, `12.69-3.31-1.03=8.35%`, `11.49-0.44-2.09=8.96%`; `(2.714/1.768+3.470/0.570+3.406/0.320)/3 = 6.09x` | **PASS** *(add policy/structural pins)* |
| Wrong Approach 2 net returns & composite | `OREN 1.71%`, `KATT 2.15%`; `composite 5.65x` | `3.62-0.84-1.07=1.71%`, `11.38-8.13-1.10=2.15%`; `5.65x` equals `(3.989/1.768 + 0.997/0.570 + 4.146/0.320)/3` - silently includes Step 3 pilot carry (`12.96x`) omitted from sentence (golden Step 3 gives `1.67x`; F1+F2 mean `2.00x`) | **FIX_NOW (reconcile `5.65x` & add structural pins)** |

---

## Part B: Determinism

### B.1 Committed Answer & Deciding Steps
- **Committed Answer:** Approve `OREN-VAL` (+7.98%), `KATT-VOL` (+7.03%), and `JYLL-QUAL` (+6.40%); Hold `BALT-CAR` (+2.44%), `NORD-MOM` (+2.44%), and `SKAG-REV` (+0.94%) against the inclusive 4.50% hurdle at EUR 250M 2027 deployment.
- **Three Independent Deciding Steps:**
  1. **Step 1 (Post-selection alpha):** Separates `NORD-MOM` (Hold at `4.54%` gross / `+2.44%` net vs raw `10.36%` / `+8.26%`) while preserving `OREN-VAL` (Approve at `9.89%` gross / `+7.98%` net vs raw-M haircut `3.62%` / `+1.71%`).
  2. **Step 2 (Causal concave market impact):** Separates `SKAG-REV` (Hold at `8.32%` exec / `+0.94%` net vs observational NLS `3.25-3.31%` / `+6.0%`) while preserving `KATT-VOL` (Approve at `3.25%` exec / `+7.03%` net vs linear-in-POV 2SLS `8.13%` / `+2.15%`).
  3. **Step 3 (Post-footprint stock-loan specialness & mandatory recalls):** Separates `BALT-CAR` (Hold at `6.25%` short financing / `+2.44%` net vs pilot carry `1.25%` or invoice-only `2.09%`) while preserving `JYLL-QUAL` (Approve at `1.27%` short financing / `+6.40%` net).

### B.2 Comprehensive Fork Battery & Strongest Rivals (46 Computed Variants)

Every Pinning-list convention, choice point, valid route, wrong approach, and strongest rival was run in code (`work/fork_battery_s1.py`, `work/fork_battery_s2_s3.py`, `work/deep_audit_checks.py`):

#### Global Scope, Accounting & Convention Forks

| # | Alternative / Fork | Source | Computed Figures (Key Sleeves) | Band Status | Call Flip? | Pin (Quoted / Structural) & Class |
|---|---|---|---|---|---|---|
| G1 | Include 2 `DRAFT_2026` plan rows (`SKAG-REV` 150M/9.2x, `BALT-CAR` 120M/3.2x) | Choice point | Adds 2 superseded 2026 drafts at lower AUM | N/A (wrong pop.) | Changes pop. | **Stated:** `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1 ("Only sleeves marked as proposed for 2027 production (PROPOSED_2027) are in scope; superseded preliminary 2026 planning drafts (DRAFT_2026) are excluded") + prompt ("EUR 250 million 2027 live deployment"). |
| G2 | Allocate 3 firm-wide overhead files (market data EUR 554.2k + compute EUR 591.2k = EUR 1.145M) across 6 sleeves | Choice point | `0.076%` (`7.64 bps`) per sleeve on EUR 250M | N/A | **No flip** (`JYLL +6.32%`, `BALT +2.36%`) | **Stated:** `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.2 ("booked as firm-wide fixed partnership overhead and excluded from per-sleeve net active return"). |
| G3 | Multiplicative net return `(1+g)(1-e)(1-s)-1` vs additive `g - e - s` | Choice point | `OREN +7.80%`, `KATT +6.58%`, `JYLL +6.26%`, `BALT +1.83%`, `NORD +2.35%`, `SKAG +0.06%` | N/A | **No flip** | **Stated:** Policy Sec 2 (`Net = Gross - Execution - Short-Leg Financing`). |
| G4 | EUR 125M long / EUR 125M short (50/50) instead of EUR 250M / EUR 250M | Choice point | Step 2 `SKAG 5.96%`, `KATT 2.31%`; Step 3 `BALT 1.62%` | OOB (Step 2 & 3) | **Flips `BALT-CAR` (`+7.07% -> APP`)** | **Stated & Forced:** Policy Sec 1.1 ("EUR 250.0 million long gross exposure and EUR 250.0 million short gross exposure"); `sleeve_deployment_plan_2027.xlsx` (`target_short_gross_eur_m = 250`); `target_short_baskets_2027.csv` sums to `EUR 250.0M` per sleeve. |
| G5 | Inclusive (`>= 4.50%`) vs strict (`> 4.50%`) hurdle | Choice point | Min distance to 4.50% is `1.90 pp` | OK | **No flip** | **Stated:** Policy Sec 1.1 ("at least 4.50 percent per year (inclusive)") & prompt ("falls below the 4.50 percent hurdle"). |
| G6 | Rounded-component subtraction vs unrounded subtraction | Choice point | `JYLL 6.39% vs 6.40%`, `NORD 2.43% vs 2.44%` (0.01 pp diff) | OK | **No flip** | Identical decision; unrounded arithmetic is standard practice and explicitly noted in Combine. |

#### Step 1: Post-Selection Expected 2027 Gross Active Return Forks & Strongest Rivals

| # | Alternative / Fork | Source | Computed Figures (`OREN / KATT / JYLL / BALT / NORD / SKAG`) | Band Status | Call Flip? | Pin & Class |
|---|---|---|---|---|---|---|
| S1-01 | Golden Empirical Bayes MoM (120m, demeaned common factor) | Author / You | `9.89 / 11.38 / 8.21 / 9.46 / 4.54 / 10.35` | **All 6 OK** | **No flip** | Baseline (matches author to `0.00 pp`). |
| S1-02 | REML hierarchical EB (hetero `sig2_i`, `M/(M-1)`) | Box valid route | `10.01 / 11.09 / 8.20 / 9.38 / 4.54 / 10.38` | **All 6 OK** | **No flip** | Valid route inside bands. |
| S1-03 | REML hierarchical EB (hetero `sig2_i`, no `M/(M-1)`) | Strongest rival | `10.02 / 11.13 / 8.20 / 9.43 / 4.57 / 10.43` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-04 | Positive-part James-Stein shrinkage | Strongest rival | `9.91 / 11.48 / 8.21 / 9.56 / 4.60 / 10.44` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-05 | PCA 1-factor residual EB (heterogeneous betas) | Strongest rival | `9.90 / 11.40 / 8.21 / 9.48 / 4.59 / 10.36` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-06 | PCA 2-factor residual EB | Strongest rival | `9.93 / 11.46 / 8.21 / 9.55 / 4.70 / 10.43` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-07 | Newey-West HAC (Bartlett lag 3) EB | Strongest rival | `9.92 / 11.41 / 8.21 / 9.51 / 4.75 / 10.41` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-08 | Ledoit-Wolf analytical shrunk full-covariance REML EB | Strongest rival | `9.89 / 11.25 / 8.21 / 9.57 / 4.59 / 10.34` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-09 | CPCV 10-block (`C(10,5)=252` splits) | Box valid route | `9.32 / 11.22 / 7.69 / 10.04 / 4.40 / 10.97` | **All 6 OK** | **No flip** | Valid route inside bands. |
| S1-10 | Purged CPCV 10-5 (1-month embargo) | Strongest rival | `9.24 / 11.29 / 7.55 / 9.98 / 4.65 / 10.88` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-11 | CPCV 8-block (`C(8,4)=70` splits) | Strongest rival | `9.36 / 11.28 / 7.77 / 9.82 / 4.65 / 10.98` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-12 | EB-recentered 3m circular MBB (`seed = 17+len`, `2027+len`, `7777+len`) | Box valid route | `9.50-9.85 / 11.76-11.93 / 7.80-7.91 / 9.85-10.07 / 4.22-4.40 / 11.15-11.28` | **All 6 OK (all 3 seeds)** | **No flip** | Valid route; seed-invariant. |
| S1-13 | EB-recentered 6m circular MBB (`block = 6m`) | Strongest rival | `9.85 / 11.72 / 7.88 / 10.32 / 4.29 / 11.19` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-14 | Null-centered MBB3 (White/Hansen SPA null) | Strongest rival | `9.29 / 11.22 / 7.80 / 9.47 / 3.96 / 10.53` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-15 | Idiosyncratic-SE Bailey-Lopez de Prado haircut | Strongest rival | `9.13 / 11.13 / 7.73 / 9.54 / 3.79 / 10.44` | **All 6 OK** | **No flip** | Admitted by bands. |
| S1-16 | Geometric annualization with EB | Choice point | `9.93 / 11.75 / 8.34 / 9.65 / 4.36 / 10.64` | **All 6 OK** | **No flip** | **Stated:** Policy Sec 2.1 pins arithmetic (`12 * monthly`); even geometric stays inside every band. |
| S1-17 | Nonparametric EB (Kiefer-Wolfowitz NPMLE) | Choice point | `9.60 / 11.72 / 8.22 / 10.78 / 4.60 / 11.64` | OOB (`BALT`, `SKAG` +0.2pp) | **No flip** | Known small-`M` boundary-spike overfitting (`M=42,48`); zero call flip. |
| S1-18 | 10-fold contiguous CV (9tr/1te) / 5-fold CV | Choice point | `9.27 / 13.08 / 6.74 / 11.48 / 1.54 / 11.59` | OOB (5 sleeves) | **No flip** | High-overlap leave-one-block-out CV selects identical winner in every fold (`KATT`, `BALT` equal raw champion); fails to debias. |
| S1-19 | Last 5-year window (`2022-2026`) / Pilot 3-year window (`2024-2026`) | Choice point | 5y: `8.64 / 14.73 / 9.22 / 7.65 / 3.98 / 11.41`; 3y: `8.85 / 15.75 / 13.03 / 7.43 / 4.32 / 14.56` | OOB | 5y: No flip; **3y: Flips `SKAG-REV` (`+5.15% -> APP`)** | **Stated:** `NSC_Trading_Operations_Handbook_2026.pdf` Sec 2 ("120-month historical backtest window from January 2017 through December 2026") + `sleeve_champion_registry_2026.csv` (`2017-01-31` to `2026-12-31`). |
| S1-20 | Drop 11,778 legacy `NSC-S1..S6` rows (skip crosswalk) | Choice point | `12.43 / 13.70 / 9.00 / 9.88 / 5.07 / 11.42` | OOB (5 sleeves) | **No flip** | **Stated:** Handbook Sec 1.1 ("mapped through the firm's sleeve crosswalk table"). |
| S1-21 | Raw / 2%-Winsorized champion (no multiple-testing adjustment) | Box wrong approach | `11.02 / 13.08 / 9.32 / 11.48 / 10.36-10.41 / 12.55` | OOB | **Flips `NORD-MOM` (`+8.26% -> APP`)** | **Standard practice + data check:** Ignoring Winner's Curse across `M=200` orthogonal models where `92.4%` of cross-model variance is sampling noise (`s2_obs=6.10` vs `sig2_noise=5.64`, `r=0.088`). |
| S1-22 | Raw-`M` independent-trial BLP haircut (`0.8x` / `1.0x`) | Box wrong approach | `1.0x`: `3.62 / 8.28 / 5.79 / 6.74 / 3.46 / 7.97` | OOB | **Flips `OREN-VAL` (`+1.71% -> HOLD`)** | **Standard practice + data check:** Treats 120 trials with `r = 0.932` (`M_eff = 1.15`) as 120 independent draws. |

#### Step 2: Causal EUR 250M Market-Impact Execution Cost Forks & Strongest Rivals

| # | Alternative / Fork | Source | Computed Figures (`OREN / KATT / JYLL / BALT / NORD / SKAG`) | Band Status | Call Flip? | Pin & Class |
|---|---|---|---|---|---|---|
| S2-01 | Golden Control Function NLS (raw IS) | Author / You | `0.84 / 3.25 / 0.55 / 0.77 / 0.99 / 8.32` | **All 6 OK** | **No flip** | Baseline (`c0=0.883, Y=0.501, delta=0.515`). |
| S2-02 | CF NLS (volatility-normalized `IS/vol`) | Strongest rival | `0.84 / 3.25 / 0.55 / 0.77 / 0.99 / 8.31` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-03 | CF NLS with quadratic toxicity control (`v_hat^2`) | Strongest rival | `0.84 / 3.24 / 0.54 / 0.77 / 0.98 / 8.28` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-04 | CF NLS + BUY/SELL side & year FE in first stage | Strongest rival | `0.84 / 3.25 / 0.55 / 0.77 / 0.99 / 8.32` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-05 | CF NLS with Huber robust loss | Strongest rival | `0.84 / 3.31 / 0.55 / 0.78 / 0.99 / 8.38` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-06 | CF NLS with notional-weighted 2nd stage | Strongest rival | `0.83 / 3.14 / 0.54 / 0.76 / 0.97 / 8.17` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-07 | 2SLS fixing textbook Square-Root Law (`delta = 0.50`, raw & norm) | Strongest rival | `0.83 / 3.12 / 0.54 / 0.76 / 0.97 / 8.09` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-08 | 2-step Nonlinear GMM (`flow_int`, `sub/red`, `gross_flow`) | Box valid route + rival | `0.82 / 3.03-3.04 / 0.54 / 0.75 / 0.96 / 7.95-7.97` | **All 6 OK** | **No flip** | Valid route (`V_S2_gmm_subred`) + rival; inside bands. |
| S2-09 | 20-bin & 10-bin LP-flow Wald/GMM (`V_S2_wald_bins20`) | Box valid route + rival | `0.82 / 2.99-3.03 / 0.53-0.54 / 0.75 / 0.95-0.96 / 7.90-7.96` | **All 6 OK** | **No flip** | Valid route; inside bands. |
| S2-10 | Sleeve-specific (heterogeneous) CF NLS (6 separate models) | Strongest rival | `0.81 / 3.17 / 0.52 / 0.75 / 1.03 / 8.19` | **All 6 OK** | **No flip** | Admitted by bands (confirms structural homogeneity across sleeves). |
| S2-11 | Estimation sub-windows (`2026-only` / `2025-2026` CF NLS) | Choice point | 2026: `0.81 / 3.27 / 0.54 / 0.77 / 1.01 / 8.20`; 25-26: `0.83 / 3.18 / 0.53 / 0.75 / 1.00 / 8.28` | **All 6 OK** | **No flip** | Admitted by bands. |
| S2-12 | Data anomalies left uncleaned (keep 220 dupes / drop 7,585 slash dates / drop 1,455 legacy) | Choice point | Max shift `<= 0.21 pp` (`SKAG 8.11-8.39%`) | **All 6 OK** | **No flip** | **Stated:** Handbook Sec 1.1-1.2 pins dedup, `DD/MM/YYYY` parsing, and crosswalk. |
| S2-13 | Equal-weight orders instead of 2027 notional weighting | Choice point | `0.51 / 1.86 / 0.34 / 0.46 / 0.59 / 4.75` | OOB (5 sleeves) | **Flips `SKAG-REV` (`+4.51% -> APP`)** | **Stated:** Policy Sec 2.2 ("weighting implementation shortfall by 2027 traded order notional"). |
| S2-14 | Cap `pov27` at `100%` or `25%` ADV (multi-day slicing cap) | Choice point | 100%: `KATT 2.72%, SKAG 8.02%`; 25%: `KATT 1.80%, SKAG 6.59%` | OOB (`KATT`, `SKAG`) | **No flip** (`SKAG` stays Hold at `+2.67%`) | **Stated:** Policy Sec 2.2 pins proportional parent order scaling with no cap rule; square-root metaorder impact law is horizon-invariant. |
| S2-15 | Double-count turnover (`2 * planned_annual_turnover_2027`) | Choice point | `1.68 / 6.51 / 1.09 / 1.55 / 1.97 / 16.64` | OOB (all 6) | **Flips `KATT-VOL` (`+3.78% -> HOLD`)** | **Stated & Forced:** Policy Sec 2.2 ("two-way traded notional turnover (total annual buys plus sells divided by sleeve capital)"); blotter annual notional / `pilot_aum` and `historical_sleeve_cost_summary` reconcile to `planned_annual_turnover_2027` to `0.00x`. |
| S2-16 | Observational sqrt OLS / NLS without IV (`delta=0.50` / `0.52`) | Box wrong approach | `0.47 / 0.89 / 0.33 / 0.44 / 0.53 / 3.25-3.31` | OOB | **Flips `SKAG-REV` (`+5.95% -> APP`)** | **Standard practice + structural test:** Severe smart-router throttling endogeneity (`corr(IS/vol, sqrt(pov)) = -0.020`, excluded-IV `F = 13,595`, CF Hausman endogeneity `t = -123.9`). |
| S2-17 | Linear-in-POV 2SLS / GMM (`delta = 1.0`) | Box wrong approach | `KATT-VOL 8.04-8.89%` | OOB | **Flips `KATT-VOL` (`+2.15% -> HOLD`)** | **Standard practice + structural test:** Violates concave square-root market-impact law; data reject `H0: delta = 1.0` at `t = -43.6` (`delta = 0.515 ± 0.011`). |

#### Step 3: Post-Footprint 2027 Short-Leg Financing Cost Forks & Strongest Rivals

| # | Alternative / Fork | Source | Computed Figures (`OREN / KATT / JYLL / BALT / NORD / SKAG`) | Band Status | Call Flip? | Pin & Class |
|---|---|---|---|---|---|---|
| S3-01 | Two-part spline + kinked-logit (`[75,80,85,90]` / `[78]`) | Author / You | `1.07 / 1.10 / 1.27 / 6.22-6.27 / 1.12 / 1.09` | **All 6 OK** | **No flip** | Baseline (matches author `6.25%` within `0.02-0.03 pp`). |
| S3-02 | Joint piecewise hinge on total cost (`V_S3_joint_profile_hinge`) | Box valid route | `1.07 / 1.10 / 1.27-1.30 / 6.25-6.27 / 1.12 / 1.09` | **All 6 OK** | **No flip** | Valid route; inside bands. |
| S3-03 | Cubic B-spline on total cost | Strongest rival | `1.07 / 1.11 / 1.25 / 6.25 / 1.13 / 1.10` | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-04 | Local linear kernel regression (`bw = 1.0%, 1.5%, 2.0%`) | Strongest rival | `1.07 / 1.11 / 1.26-1.27 / 6.29-6.42 / 1.12 / 1.10` | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-05 | Nonparametric 1%-utilization-bin empirical lookup | Strongest rival | `1.08 / 1.10 / 1.25 / 6.25 / 1.12 / 1.11` | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-06 | Isotonic (monotone nonparametric) regression | Strongest rival | `1.07 / 1.11 / 1.26 / 6.24 / 1.13 / 1.10` | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-07 | Two-part Probit recall prob + log-OLS Duan-smeared severity | Strongest rival | `1.07 / 1.10 / 1.27 / 6.22 / 1.11 / 1.09` | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-08 | Notional-weighted invoice curve estimation | Strongest rival | `1.07 / 1.09 / 1.27 / 6.22 / 1.11 / 1.09` | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-09 | Mid-month recall censoring gross-up (`borrow * 30 / days_billed`) | Strongest rival | `1.07 / 1.10 / 1.28 / 6.68 / 1.12 / 1.09` (mean `2.06%`) | **All 6 OK** | **No flip** | Admitted by bands (`BALT` band reaches `6.95%`, mean band `2.11%`). |
| S3-10 | Estimation sub-windows (`2026-only` / `2025-2026`) | Choice point | 2026: `BALT 6.60%`; 25-26: `BALT 6.31%` (others `<=0.02pp` shift) | **All 6 OK** | **No flip** | Admitted by bands. |
| S3-11 | Equal-weight 30 target tickers vs `short_weight` | Choice point | `1.06 / 1.09 / 1.26 / 6.09 / 1.11 / 1.09` | **All 6 OK** | **No flip** | **Stated:** Policy Sec 2.3 pins target short-position notional weighting; even equal-weight stays inside bands. |
| S3-12 | Keep 140 duplicate invoices / drop 771 legacy rows | Choice point | `BALT 6.20-6.21%` (others identical) | **All 6 OK** | **No flip** | **Stated:** Handbook Sec 1.1-1.2 pins dedup & crosswalk. |
| S3-13 | Double-count `pilot + target` short in utilization numerator | Choice point | `1.08 / 1.10 / 1.32 / 8.27 / 1.12 / 1.10` | OOB (`BALT`) | **No flip** (`BALT` deeper Hold at `+0.42%`) | **Forced by schema & Policy:** `market_borrowed_ex_nsc_eur_m` excludes NSC; 2027 EUR 250M short basket replaces pilot short, not stacks atop it. |
| S3-14 | Pilot utilization carry / ex-NSC utilization (ignore EUR 250M footprint) | Box wrong / notes | `BALT 1.25%` (pilot) / `1.23%` (ex-NSC) | OOB (`BALT`) | **Flips `BALT-CAR` (`+7.44% -> APP`)** | **Stated:** Policy Sec 2.3 ("evaluated under total post-deployment market stock-loan utilization including Nordhavn Systematic Capital's EUR 250.0 million short demand"). |
| S3-15 | Invoice-only borrow spline / flat-recall spline | Box wrong approach | `BALT 2.09%` (inv-only) / `2.15%` (flat-recall) | OOB (`BALT`) | **Flips `BALT-CAR` (`+6.60% -> APP`)** | **Stated:** Policy Sec 2.3 ("explicitly encompassing both ongoing monthly prime-broker stock-loan borrow fees and any forced mandatory recall buy-in and replacement charges"). |
| S3-16 | Linear utilization OLS on total cost | Notes | `OREN 1.15 / KATT 1.45 / JYLL 3.20 / BALT 4.65 / NORD 1.66 / SKAG 1.38` | OOB (`JYLL`, `BALT`, etc.) | **Flips `JYLL-QUAL` (`+4.47% -> HOLD`)** | **Standard practice + data check:** Severe functional-form misspecification across a documented specialness cliff (cost is flat ~`1.0-1.3%` for `22-78%` utilization, then jumps 10x to `13.6%` by `95%`; linear OLS invents a `3.20%` rate at `71.8%` where empirical invoices average `1.21%`). |
| S3-17 | Fit utilization curve on 180 target tickers only (drop 420 non-target tickers) | Choice point | `BALT 1.39%` (linear extrap. from max `77%`) | OOB (`BALT`) | **Flips `BALT-CAR` (`+7.30% -> APP`)** | **Standard practice:** Discards 70% of prime-broker invoices (`4,563` direct observations spanning `80%-95.5%` utilization) to extrapolate linearly out of sample. |

### B.3 Convention Check (All Pinning-List Conventions)
Every deciding convention is either **stated** in `NSC_Sleeve_Deployment_Policy_2027.pdf` / `NSC_Trading_Operations_Handbook_2026.pdf`, **forced** by schema/accounting identities, or **invariant** across all defensible estimators (zero `unstated` or `contradicted` deciding rules):
1. Proposal scope (`PROPOSED_2027` vs `DRAFT_2026`): **Stated** (Policy Sec 1.1) & matches prompt's literal EUR 250M 2027 population.
2. Overhead exclusions: **Stated** (Policy Sec 1.2) and immaterial (`0.076%` if allocated).
3. Capital basis (EUR 250M long / EUR 250M short): **Stated** (Policy Sec 1.1) & **Forced** (`target_short_baskets_2027.csv` sums to EUR 250M/sleeve).
4. Net active return additive identity (`Gross - Exec - Short`): **Stated** (Policy Sec 2); multiplicative leaves calls unchanged.
5. Arithmetic annualization (`12 * monthly`): **Stated** (Policy Sec 2.1); geometric stays inside all bands with zero flips.
6. Backtest window (120 months Jan 2017-Dec 2026) & legacy crosswalk: **Stated** (Handbook Sec 1.1 & Sec 2; Registry dates).
7. Post-selection alpha estimator family: **Invariant** across all 16 defensible debiasing families (EB MoM, REML, James-Stein, PCA-EB, NW-HAC, Ledoit-Wolf full-cov EB, CPCV, Purged CPCV, EB-MBB, Null-MBB, Idiosyncratic BLP).
8. Parent-order dedup, `DD/MM/YYYY` parsing, proportional EUR 250M scaling, notional weighting, two-way turnover: **Stated** (Policy Sec 2.2, Handbook Sec 1.1-1.2) & **Forced** (blotter turnover reconciles to `0.00x`).
9. Causal concave impact estimator family: **Invariant** across all 16 defensible IV/CF/GMM/Wald/2SLS-sqrt/heterogeneous-sleeve variants.
10. Prime-broker invoice dedup, post-footprint utilization numerator/denominator, ongoing borrow + forced recall buy-ins, target notional weighting: **Stated** (Policy Sec 2.3, Handbook Sec 1.2 & Sec 4) & **Forced** by 1:1 `invoice_id` recall join.
11. Specialness-cliff estimator family & mid-month censoring gross-up: **Invariant** across all 13 defensible parametric/nonparametric variants (two-part, joint hinge, cubic B-spline, local linear, 1%-bin lookup, isotonic, Probit+log-OLS, `30/days_billed` censoring gross-up).
12. Inclusive `4.50%` launch hurdle: **Stated** (Policy Sec 1.1 & prompt).

### B.4 Prompt-Instruction Replay (Every Sentence of Rewritten `prompt.txt` - Part B Step 6 & Rule 4)

1. *"Should Nordhavn Systematic Capital approve any dollar-neutral equity sleeves for EUR 250 million 2027 live deployment, or hold them where modeled net expected active return falls below the 4.50 percent hurdle?"*
   - **Literal action:** Evaluate every EUR 250M 2027 proposed sleeve (the 6 `PROPOSED_2027` rows in `sleeve_deployment_plan_2027.xlsx`, matching Policy Sec 1.1; the 2 `DRAFT_2026` rows are EUR 150M / EUR 120M dated 2026-09-15), approve if modeled net expected active return `>= 4.50%`, hold if `< 4.50%`.
   - **Author compliance:** **PASS** (exact match on population, hurdle, and calls).
2. *"Since no sleeve has traded live at full scale by 31 December 2026, 2027 alpha and trading costs must be forecast from quantitative research and pilot records."*
   - **Literal action:** Forecast forward 2027 alpha from the 2017-2026 quantitative research archive/registry and forecast 2027 execution and stock-loan costs from the 2024-2026 pilot records.
   - **Author compliance:** **PASS** (exact match; no method leak).
3. *"Estimate each sleeve's expected 2027 gross active return and model its EUR 250 million market-impact execution cost, both in percent per year."*
   - **Literal action:** Produce annualized `% per year` estimates for 2027 gross active return (Policy Sec 2.1) and EUR 250M market-impact execution cost (Policy Sec 2.2) across all 6 sleeves.
   - **Author compliance:** **PASS** (exact match in units and scope).
4. *"An Excel workbook should open on the launch calls, trace each sleeve's estimates from historical records, and test whether the calls hold across modeling assumptions."*
   - **Literal action:** Deliver an Excel workbook opening on the launch calls, tracing estimates from historical inputs, and including a modeling-assumption sensitivity check.
   - **Author compliance:** **PASS** (matches Policy Sec 3 and `nsc_sleeve_deployment_review_2027.xlsx` specification).
5. *"We also need projected 2027 short-leg stock-loan financing cost in percent per year for each sleeve's target short basket."*
   - **Literal action:** Compute projected 2027 annualized `% per year` short-leg stock-loan financing cost (including ongoing borrow + mandatory recall buy-ins under post-deployment utilization per Policy Sec 2.3) for each sleeve's target short basket.
   - **Author compliance:** **PASS** (all 6 sleeves reported in `% per year`; incidental 6-sleeve mean is consistent).
6. *"Our order-management system loads a JSON deployment manifest with each sleeve's approval status and forecast gross active return, execution cost, and short-leg financing cost."*
   - **Literal action:** Deliver a JSON deployment manifest containing each sleeve's approval status and the three annualized forecast components.
   - **Author compliance:** **PASS** (matches Policy Sec 3 and `nsc_sleeve_deployment_manifest_2027.json` specification).

**Prompt-instruction replay verdict:** **CLEAN PASS (6/6 sentences obeyed literally; zero prompt edits required).**

### B.5 Margin Analysis (Joint Cartesian Check)

Across all **3,536 Cartesian combinations** of our 17 defensible Step 1 estimators, 16 defensible Step 2 estimators, and 13 defensible Step 3 estimators:

| Sleeve | Golden Net | Worst-Case Min Net | Best-Case Max Net | Cartesian Spread | Min Clearance to 4.50% | Gap / Spread | Status |
|---|---|---|---|---|---|---|---|
| `OREN-VAL` (Approve) | `+7.98%` | `+7.21%` | `+8.14%` | `0.93 pp` | `+2.71 pp` | `3.74x` | CLEAN |
| `KATT-VOL` (Approve) | `+7.03%` | `+6.67%` | `+7.85%` | `1.18 pp` | `+2.17 pp` | `2.14x` | CLEAN |
| `JYLL-QUAL` (Approve) | `+6.40%` | `+5.71%` | `+6.44%` | `0.73 pp` | `+1.21 pp` | `2.60x` | CLEAN |
| `BALT-CAR` (Hold) | `+2.44%` | `+1.92%` | `+3.35%` | `1.43 pp` | `-1.15 pp` | `1.44x` | Note (wide union `<2x`, 0 flips) |
| `NORD-MOM` (Hold) | `+2.44%` | `+1.63%` | `+2.69%` | `1.06 pp` | `-1.81 pp` | `1.94x` | Note (wide union `<2x`, 0 flips) |
| `SKAG-REV` (Hold) | `+0.94%` | `+0.85%` | `+2.29%` | `1.44 pp` | `-2.21 pp` | `2.47x` | CLEAN |

- **Zero defensible variants cross the 4.50% threshold** (minimum clearance `+1.21 pp` approved / `-1.15 pp` held).
- *Thin-margin note (Part B Step 7, note only):* Under the ultra-wide 46-variant adversarial union (including 2026-only invoice windows and `30/days_billed` censoring gross-up), `BALT-CAR` (`1.44x`) and `NORD-MOM` (`1.94x`) have a gap-to-spread ratio slightly below `2.0x`, though every single variant sits well over `1.15 pp` away from `4.50%`.

### B.6 Reproducibility, Data Anomalies & Giveaways
- **Randomness / Seeds:** Golden path (EB MoM, CF NLS, two-part spline/kinked-logit) is 100% deterministic. The one stochastic valid route (`V_S1_boot_mbb3`) explicitly states its seed (`17 + len(sleeve_code)`), reproduces to `0.00 pp`, and preserves all 6 bands and the exact launch call across two independent alternative seeds (`2027 + len`, `7777 + len`).
- **Data anomalies:** All 5 realistic anomalies (`DRAFT_2026` rows, legacy `NSC-S1..S6` codes, `DD/MM/YYYY` slash dates, 220 duplicate `order_id`s, 140 duplicate `invoice_id`s) are explicitly governed by `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1 and `NSC_Trading_Operations_Handbook_2026.pdf` Sec 1.1-1.2.
- **Giveaways:** None found across all 16 files.

### B.7 Gates A-E Summary (House Supplement)
- **Gate A (Correctness & grain):** PASS on all committed figures and grains (minor `FIX_NOW` on Step 2 hurried/F2 and Wrong Approach 2 `5.65x` prose).
- **Gate B (All decisive facts & action vocabulary grounded):** PASS (every decisive rule, threshold, and `FINAL_RECOMMENDATION` term returns direct hits in `inputs/`).
- **Gate C (Uniquely forced, margin robust):** PASS (0 flips across 46 variants and 3,536 Cartesian combinations).
- **Gate D (Difficulty is analytical, not semantic):** PASS (no planted-objective conflict; every fork is pinned or invariant).
- **Gate E (Prompt unambiguous on decision, open on method):** PASS (all 6 sentences of rewritten `prompt.txt` pin WHAT, units, scope, and deliverables without leaking method).

---

## Fix (`FIX_NOW` - Answer Blocks Only)

- **`prompt.txt`:** **None** (fully pinned; all 6 sentences replay literally).
- **`target.zip` (`input_files`):** **None** (clean, consistent, zero giveaways).
- **`submission.md` (`solution` - 3 surgical prose/diagnostic edits only; zero changes to any committed figure, band, or call):**
  1. **Alternatives Box - Wrong Approach 2 (`composite 5.65x`):** Either explicitly state that `composite 5.65x` pairs Step 1 raw-M over-correction (`2.26x`), Step 2 linear-in-POV 2SLS (`1.75x`), and Step 3 pilot carry (`12.96x`), OR keep Step 3 at golden (`1.00x`) and report the exact 3-step composite `1.67x` (2-step F1+F2 mean `2.00x`).
  2. **Alternatives Box - Wrong Approaches 1 & 2 pins (Audit v6 Part B Step 4 hardening):** Because out-of-time validation MAE alone is not a pin unless named in a shipped policy, lead each wrong approach's ruling-out clause with its governing policy / standard-practice / structural pin before citing F1-F3:
     - *Wrong Approach 1:* Step 1 raw/Winsorized champion violates standard multiple-testing practice across `M=200` orthogonal `NORD-MOM` trials (`92.4%` noise variance, `s2_obs=6.10` vs `sig2_noise=5.64`); Step 2 observational NLS violates standard IV/endogeneity practice (`corr(IS/vol, sqrt(pov)) = -0.020`, excluded-IV `F = 13,595`, Control Function Hausman `t = -123.9`); Step 3 invoice-only spline violates `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.3 ("explicitly encompassing both ongoing monthly prime-broker stock-loan borrow fees and any forced mandatory recall buy-in and replacement charges").
     - *Wrong Approach 2:* Step 1 raw-`M` independent-trial haircut violates standard correlation-adjusted multiple-testing practice (`OREN-VAL` mean correlation `0.932`, `M_eff = 1.15`); Step 2 linear-in-POV 2SLS (`delta = 1.0`) violates the concave square-root market-impact law and is directly rejected by the data (`delta = 0.515 ± 0.011`, `H0: delta = 1.0` rejected at `t = -43.6`).
  3. **Step-by-Step - Step 2 hurried observational NLS & `F2` bin specification:** Clarify that the observational benchmark (`Y_ols = 0.081`, `SKAG-REV 3.31%`; or fixed square-root `delta = 0.50` OLS giving `Y = 0.076`, `SKAG-REV 3.25%`) imposes a concave exponent constraint (`delta = 0.52` / `0.50`) because unconstrained 3-parameter observational NLS collapses due to endogeneity, and state the exact 2026 `F2` 5-bin quantile cutpoints (or quote the literal equal-count 2026 quintile `F2` MAEs: `0.514 bps` CF NLS vs `2.706 bps` pilot carry, `2.489 bps` observational sqrt OLS, `0.606 bps` linear-in-POV 2SLS) so an independent auditor reproduces every shortcut figure verbatim without guesswork.
