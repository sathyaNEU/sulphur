# Determinism Audit Report - `task40` (Holistic Audit v6, Determinism Mode)

- **Workspace:** `/tmp/holistic-task40-determinism-k8zl9hmv`
- **Audit Mode:** `determinism` (Holistic Audit v6 Step 0, Part A, Part B + Gates A-E + Client Policies 2026-12-13 & 2026-12-17)
- **Manifest MD5s:**
  - `prompt.txt`: `dd04155f598840de4946733a54cf1468`
  - `target.zip`: `a4039ef34d62143f0993f992830d4f3b`
  - `submission.md`: `581e524aba4f975a663475f13892b7c4`

---

## Executive Verdict & Holistic Audit v6 Summary

- **Verdict:** `DETERMINISTIC` *(mathematically pinned across all 21 tested forks and strongest rivals; 4 minor non-deciding discrepancies in Step-by-Step / Alternatives supporting figures)*
- **Disposition:** **`SEND_BACK`** *(MANDATORY BLOCK under Client Policies of 2026-12-17 - Rules 9 & 10: repeats the permanently retired Gen-2 3-disjoint-stream inverse-problem factory recipe, stacks 3-of-3 `model_or_estimator_choice` steps exceeding the max-1 cap, adjudicates all 3 streams via a planted-formula diagnostic contest anchored by a governing PDF fidelity clause, and uses disjoint textbook synthetic toy grids with 0 cross-stream account overlap)*

### Holistic Audit v6 Lines
- `correctness`: `correct` *(all 16 committed headline figures in Final Recommendation, Supplementary Questions, and Combine reproduce exactly from the shipped files; 4 minor non-deciding inaccuracies in Step-by-Step / Alternatives narrative)*
- `figures_checked`: `41` *(16 committed headline figures across 4 candidate dials + 25 structural parameters, diagnostics, valid routes, and shortcut figures - all computed via `python3 -I` in `work/`)*
- `mismatches`: `0` on committed headline figures; `4` minor narrative/shortcut discrepancies:
  1. **Step 3.2 theoretical first-passage CV:** Step-by-Step claims `0.7930`, whereas both exact analytical Laplace-transform MGF differentiation and exact finite-difference ODE (`0.5*sigma^2 u'' + mu u' = -2*T(z)`) give **`0.8023`** (confirmed by `dt = 0.002` Monte Carlo at `0.8046`).
  2. **Alternatives Valid Route 2 trimming rule:** Claims trimming covariates `"beyond 3.2 standard deviations"` yields `4,905` at Dial-240. Because `std(x1) = std(x2) = 1.256`, trimming at `|z| <= 3.2` (`n = 11,979`) gives **`4,895`**, whereas trimming at raw `|x| <= 3.2` (`2.55 SD`, `n = 11,724`) gives **`4,905`** (both inside band `4,747-5,042`).
  3. **Step 1.2 / Wrong Approach 1 biprobit bound:** Unconstrained bivariate probit converges to `rho = 0.9884` (`A_2027 = 2,564` at Dial-160, `3,923` at Dial-240, `dLL = 913.7`, WA1 Dial-400 = `CAD 8.785M`), whereas the author's `2,549 / 3,893`, `dLL = 961.3`, and `CAD 8.702M` require an unstated `|rho| <= 0.96` bound (reproduced exactly at `2,549 / 3,894`, `dLL = 961.31`, `CAD 8.703M`).
  4. **Combine lead rounding:** Exact unrounded `V(240) - V(320) = 8.0492 - 6.8244 = CAD 1.2248M` rounds to **`CAD 1.225M`** (author writes `CAD 1.224M`, matching `8.0484 - 6.8247 = 1.2237M` from rounded intermediates).
- `decision_reproduces`: `yes` (`Dial-240`, `CAD 8.049M`, runner-up `Dial-320` at `CAD 6.824M`, lead `+CAD 1.225M`)
- `determinism`: `pinned`
- `unpinned_forks`: `none` *(0 of 21 forks flip the call; every defensible econometric variant keeps `Dial-240` first by `+CAD 0.965M` to `+CAD 1.534M` and lands inside every committed band)*
- `giveaways`: `none` *(all 12 input files scanned; zero hits for method names or golden figures beyond incidental numeric/hex substrings and candidate tier labels)*

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (both CSV and XLSX deliverables with exact numbers and bands), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives (`6` valid routes + `2` tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 shipped files under `inputs/target/` match Vervain Collaborative Cloud Inc., FY2027 Canvas Automate rollout, Canadian provinces, CAD/USD rate cards, and exact file names referenced by the prompt and answer blocks.

---

## Part A: Independent Derivation & Solution Correctness

Every deciding quantity was derived from scratch from `inputs/target/` using isolated `python3 -I` scripts in `work/` before comparing with the author's blocks.

### 1. Committed Headline Figures

| Quantity | Dial-160 | Dial-240 | Dial-320 | Dial-400 | Author Values | Status |
|---|---:|---:|---:|---:|---|---|
| **Step 1: Active dual-team adopters `A_2027(q)`** | `3,797.47` (`3,797`) | `4,894.30` (`4,894`) | `5,625.73` (`5,626`) | `6,143.73` (`6,144`) | `3,797 / 4,894 / 5,626 / 6,144` | **Exact match** |
| **Step 2: Flat-pack upgrade conversion `p_pay(q)`** | `90.04%` | `82.98%` | `73.33%` | `61.49%` | `90.04% / 82.98% / 73.33% / 61.49%` | **Exact match** |
| **Step 3: 12m accrual seat multiplier `M_exp(q)`** | `1.0975x` | `1.1653x` | `1.0160x` | `0.8703x` | `1.0975x / 1.1653x / 1.0160x / 0.8703x` | **Exact match** |
| **Free-tier compute `C_free(q) = 0.40*q` (CAD/yr)** | `64.00` | `96.00` | `128.00` | `160.00` | `64 / 96 / 128 / 160` | **Exact match** |
| **Combine: Net incremental margin `V(q)` (CAD M)** | `6.5119` (`6.512`) | `8.0492` (`8.049`) | `6.8244` (`6.824`) | `4.9349` (`4.935`) | `6.512 / 8.049 / 6.824 / 4.935` | **Exact match** (lead `1.225M` vs `1.224M`) |
| **Top-ranked recommendation** | - | **Dial-240** | - | - | **Dial-240** | **Exact match** |

### 2. Structural Parameters, Diagnostics, Valid Routes & Shortcuts

| Stream / Claim | Independent Derivation (`work/`) | Author Claim | Outcome |
|---|---|---|---|
| **S1 MLE params** (`log(q/200)`, 16-node GL) | `b10=-1.7942, b11=0.8949, g1=1.3668, b20=-0.6246, b21=0.9515, g2=0.9596, d1=2.0971, d2=1.3663, rho=0.3346, lam=0.3251` | Identical to 4 d.p. | **Exact match** |
| **S1 Diagnostics** | Emp `eng_ci` Q4-Q1 lift `+32.23 pp`; pred `+31.91 pp`; opt-space Hessian min eig `27.15` | `+32.23 pp`, `+31.91 pp`, `27.09` | **Agree** (FD step diff) |
| **S1 Direct hist interp** (linear in `q`) | `2,458.1` (160), `3,745.2` (240) | `2,458`, `3,745` | **Exact match** |
| **S1 Biprobit (`d1=d2=0`)** | Unconstrained (`rho=0.9884`): `2,564 / 3,923`, `-0.32 pp`, `dLL=913.7`; with `\|rho\|<=0.96`: `2,549 / 3,894`, `dLL=961.31` | `2,549 / 3,893`, `-0.33 pp`, `dLL=961.3` | **Minor mismatch** (unstated `\|rho\|<=0.96` bound) |
| **S1 Valid Routes 1, 2a, 2b, 3** | 24-node: `4,894.3`; L2=0.05: `4,894.2`; `\|z\|<=3.2 SD`: `4,895.2` vs raw `\|x\|<=3.2`: `4,905.5`; hist covs: `4,837.5` | `4,894`, `4,894`, `4,905` ("3.2 SD"), `4,838` | **Minor wording mismatch** (`\|x\|<=3.2` vs `3.2 SD`) |
| **S2 BH MLE params** | `mu_eta=880.50, sig_eta=241.96, sig_eps=140.64, gamma=559.87`, shift `409.82`, log-space Hessian min eig `0.01143` | `880.50, 241.96, 140.64, 559.87`, `409.8`, `0.0114` | **Exact match** |
| **S2 Diagnostics & Shortcuts** | Kink `±45` share `40.89%` vs Gaussian `12.33%` (`3.32x`); raw `P(runs>q)` = `99.20/97.99/95.25/90.30%`; OLS `gamma=190.77`, `98.62/96.29/91.45/82.95%` | Identical to 2 d.p. | **Exact match** |
| **S2 Valid Routes 4a, 4b, 5** | Two-step (`sig_eps=140.72`): `82.98%`; 0.5% each-tail trim: `84.60%`; first 14 months: `83.09%` | `82.98%`, `84.60%`, `83.09%` | **Exact match** |
| **S3 Active summary & inversion** | `N=16,000`, `E[tau]=8.76817`, `p_U=0.6215`, `dU=0.29980`, `dL=0.23989`, `theta=2.69999`, `mu=0.01089`, `sigma=0.08984`, emp `CV=0.8098`, active `z0 = +0.0484/+0.1189/-0.0507/-0.2083` | Identical to last decimal | **Exact match** |
| **S3 Theoretical Brownian CV** | Exact analytical MGF & ODE: **`0.8023`** (`dt=0.002` MC: `0.8046`) | `0.7930` | **Minor mismatch** (`0.8023`, not `0.7930`) |
| **S3 Flat baseline & Valid Routes 6a-6c** | `z0=0` PDE avg: `1.0567x`; `301x360` PDE: `1.1653x`; median jumps: `1.1653x`; 99.5th pct wait trim: `1.1680x` | `1.0567x`, `1.1653x`, `1.1653x`, `1.1680x` | **Exact match** |
| **Wrong Approach 1 combo** | With `\|rho\|<=0.96`: Dial-400 `CAD 8.703M` vs Dial-240 `CAD 6.883M` (unconstrained: `8.785M` vs `6.935M`) -> Dial-400 | `CAD 8.702M` vs `6.882M` -> Dial-400 | **Reproduces** (under `\|rho\|<=0.96`) |
| **Wrong Approach 2 combo** | Standard linear-1st-stage RV fixed-point gives `A(240)=4,247` (`4,702` Tamer plug-in); compound-Poisson CTMC gives `1.0995x` flat (`1.1049/1.1126/1.0940/1.0766x` under `1+0.1*z0` adjustment) | `A(240)=4,515`, CTMC `1.1050/1.1131/1.0938/1.0762x`, Dial-320 `8.830M` vs Dial-240 `8.277M` | **Specification-sensitive** (shortcut exact formula unstated; qualitative Dial-320 flip confirmed) |

Internal consistency passes: all figures agree identically across Final Recommendation, Supplementary Questions, and Step-by-Step, and every headline margin follows from the stated identity.

---

## Part B: Determinism Analysis

### 1. Fork List (21 Forks + Baseline, All Run in Code)

| # | Fork / Alternative | Source | Key Figure at Dial-240 (All-4 Band Check) | `V(240)` vs Runner-up (CAD M) | Winner | Leaves Band? | Call Flips? | Pin / Refutation |
|---:|---|---|---|---:|---|---|---|---|
| 0 | **Baseline (Author)** | Author | `A=4,894`, `p=82.98%`, `M=1.1653x` | `8.049` vs `6.824` (`+1.225M`) | Dial-240 | No | No | Baseline |
| 1 | Historical sample covariates (`N=12k -> 10k`) instead of target roster | Box VR3 / Population | `A=4,838` (`3,732 / 4,838 / 5,576 / 6,100`) | `7.956` vs `6.764` (`+1.192M`) | Dial-240 | **No** (all 4 in band) | No | Commercial Brief pins target roster (`N=10,000`); valid route inside band |
| 2 | Unified quota (`q_eng = q_ops = q`) instead of decoupled Data Eng `600` | Choice point | `A=3,708` (`2,408 / 3,708 / 4,741 / 5,555`) | `6.099` vs `5.751` (`+0.348M`) | Dial-240 | Yes (`A` low) | No | **Pinned out:** Commercial Brief: *"Data Engineering receives a dedicated enterprise CI allowance fixed at 600 monthly runs across every candidate tier"* |
| 3 | Legacy overage breakeven (`p_bar*(ybar-q)>150`, empirical `ybar`) | Choice point | `p=85.61%` (`94.28 / 85.61 / 74.28 / 59.94%`) | `8.319` vs `6.922` (`+1.397M`) | Dial-240 | Yes (`p(160), p(240)`) | No | **Pinned out:** Commercial Brief: *"consumer surplus on additional automation runs above its free-tier allowance q exceeds the CAD 150 monthly fee ... rather than against retired per-run overage bills"* |
| 4 | Legacy overage breakeven on latent `eta` (`eta > q + 150/p_bar`) | Choice point | `p=94.55%` (`97.34 / 94.55 / 89.83 / 82.67%`) | `9.237` vs `8.522` (`+0.715M`) | Dial-240 | Yes (all 4 `p`) | No | **Pinned out:** Same Commercial Brief WTP consumer-surplus clause |
| 5 | End-of-month-12 spot `M_exp` instead of 12m revenue-accrual average | Choice point | `M=1.2929x` (`1.2050 / 1.2929 / 1.0915 / 0.9322x`) | `8.982` vs `7.385` (`+1.597M`) | Dial-240 | Yes (all 4 `M`) | No | **Pinned out:** Commercial Brief: *"expected 12-month time-averaged billed-seat ratio over months 0 through 12 ... rather than a single end-of-month-12 spot figure"* |
| 6 | Unnormalized legacy rate cards (no `annual/12`, no `1.36` FX) | Choice point | `p=81.30%` (`89.62 / 81.30 / 69.77 / 55.82%`) | `7.877` vs `6.458` (`+1.396M`) | Dial-240 | Yes (`p(320), p(400)`) | No | **Pinned out:** Architecture PDF: *"annual allowance_cadence state 12-month cumulative ... Finance translates all USD contract tariffs ... using 1.36 CAD per USD"* |
| 7 | No FX conversion only (`K` normalized, raw `overage_rate_stated`) | Choice point | `p=81.44%` (`88.99 / 81.44 / 71.30 / 59.11%`) | `7.891` vs `6.616` (`+1.275M`) | Dial-240 | Yes (`p(400)`) | No | **Pinned out:** Same Architecture PDF + `FX_and_FY2027_Rates` tab |
| 8 | Include `superseded` rows in Step 3 ledger & onboarding audits | Choice point | `M=1.1650x` (`1.0966 / 1.1650 / 1.0161 / 0.8705x`) | `8.047` vs `6.825` (`+1.222M`) | Dial-240 | **No** (all 4 in band) | No | **Pinned out:** Architecture PDF: *"authoritative quarter-close entry carries record_state equal to active"* |
| 9 | Step 1 quadrature `24`-node GL, L2=`0.05`, or `\|z\|<=3.2 SD` trim | Box VR1-VR2 | `A=4,894 / 4,894 / 4,895` (`\|x\|<=3.2`: `4,905`) | `8.049` vs `6.824` (`+1.225M`) | Dial-240 | **No** (all 4 in band) | No | Valid routes inside band |
| 10 | Step 1 quota form: `sqrt(q)` instead of `log(q)` | Choice point | `A=4,786` (`3,843 / 4,786 / 5,543 / 6,153`) | `7.870` vs `6.724` (`+1.146M`) | Dial-240 | **No** (all 4 in band) | No | Valid alternative inside band (`dLL = -29.6` vs `log(q)`) |
| 11 | Step 1 quota form: linear `q` instead of `log(q)` | Choice point | `A=4,694` (`3,939 / 4,694 / 5,423 / 6,095`) | `7.720` vs `6.578` (`+0.965M`) | Dial-240 | Yes (`A(160/240/320)` by 0.7-1.1%) | No | Refuted by data: `log(q)` beats linear `q` by **`+96.97` LL points** (`-7854.18` vs `-7951.15`) |
| 12 | Step 1 Simultaneous Logit Binary Game (`rho=0`) | **Strongest Rival** | `A=4,929` (`3,848 / 4,929 / 5,647 / 6,157`) | `8.105` vs `6.851` (`+1.255M`) | Dial-240 | **No** (all 4 in band) | No | Valid rival strictly inside all 4 bands |
| 13 | Step 1 fixed equilibrium selection `lam = 0.5` (or `lam=0`, `lam=1`, `rho=0`) | Choice point | `A=4,885` (`lam=0`: `4,921`, `lam=1`: `4,887`, `rho=0`: `4,925`) | `8.034` vs `6.824` (`+1.210M`) | Dial-240 | **No** (all 4 in band) | No | Valid alternatives strictly inside all 4 bands |
| 14 | Step 1 Recursive probit (`d2 = 0`, Eng upstream -> Ops downstream) | Choice point | `A=5,106` (`3,981 / 5,106 / 5,799 / 6,248`) | `8.397` vs `7.034` (`+1.363M`) | Dial-240 | Yes (`A(160/240/320)`) | No | Refuted by data: reverse quartile lift of `ops_crm` on `eng_adopted` is **`+16.50 pp`** (`dLL = -190.95` vs simultaneous game) |
| 15 | Step 2 Two-step variance-fixed BH (`sig_eps=140.72`) | Box VR4a | `p=82.98%` (`90.04 / 82.98 / 73.33 / 61.49%`) | `8.049` vs `6.824` (`+1.225M`) | Dial-240 | **No** (exact match) | No | Valid route inside band |
| 16 | Step 2 0.5% each-tail trim & 14-month panel window | Box VR4b-VR5 | `p=84.60%` (trim), `83.09%` (first 14m), `83.05%` (last 14m) | `8.215` vs `6.979` (`+1.237M`) | Dial-240 | **No** (all 4 in band) | No | Valid routes inside band |
| 17 | Step 2 Log-Normal latent demand BH (`eta ~ LogNormal`) | Choice point | `p=85.82%` (`94.03 / 85.82 / 74.09 / 60.48%`) | `8.341` vs `6.903` (`+1.438M`) | Dial-240 | Yes (`p(160)` +1.3pp, `p(240)` +0.35pp) | No | Strongly rejected by data: Gaussian BH beats Log-Normal BH by **`+136.91` LL points** (`-185,683.0` vs `-185,820.0`) |
| 18 | Step 3 Finer PDE (`301x360`, `401x480`), median jumps, 99.5th pct wait trim | Box VR6a-6c | `M=1.1653x / 1.1653x / 1.1680x` | `8.049`-`8.069` vs `6.824`-`6.836` | Dial-240 | **No** (all 4 in band) | No | Valid routes inside band |
| 19 | Step 3 Averaging `v(t, z_{0i})` over all 600 individual active audits per tier | Choice point | `M=1.1682x` (`1.0994 / 1.1682 / 1.0157 / 0.8751x`) | `8.070` vs `6.822` (`+1.248M`) | Dial-240 | **No** (all 4 in band) | No | Valid alternative strictly inside all 4 bands |
| 20 | Step 3 Discrete end-of-month `t = 1..12` accrual average | Choice point | `M=1.1777x` (`1.1062 / 1.1777 / 1.0199 / 0.8710x`) | `8.140` vs `6.853` (`+1.286M`) | Dial-240 | **No** (all 4 in band) | No | Valid alternative strictly inside all 4 bands |
| 21 | Step 3 Empirical random-jump Brownian Monte Carlo (`dt=0.005`, 3 seeds) | **Strongest Rival** | `M=1.1611-1.1631x` (`1.095-1.096 / 1.161-1.163 / 1.016-1.018 / 0.874-0.876x`) | `8.033` vs `6.825` (`+1.208M`) | Dial-240 | **No** (all 4 in band) | No | Valid stochastic rival strictly inside all 4 bands across seeds 11, 22, 33 |

### 2. Strongest Combined Standard Rival Designs

- **Strongest Rival A** *(Simultaneous Logit Binary Game + Two-Step BH + Empirical-Jump Brownian Renewal MC)*:
  - `V(q) = {Dial-160: 6.584M, Dial-240: 8.089M, Dial-320: 6.851M, Dial-400: 4.982M}` -> **Dial-240 wins by `+CAD 1.238M`**; every single one of the 12 tier forecasts sits strictly inside the author's bands!
- **Strongest Rival B** *(Simultaneous Logit Binary Game + Log-Normal BH + Discrete Monthly `t=1..12` Accrual)*:
  - `V(q) = {Dial-160: 6.959M, Dial-240: 8.493M, Dial-320: 6.958M, Dial-400: 4.853M}` -> **Dial-240 wins by `+CAD 1.534M`**!

### 3. Convention Check, Prompt-Instruction Replay, Margin, Reproducibility & Data Anomalies

- **Convention check:** Every convention the author uses (target population `N = 10,000` roster, decoupled Data Eng `600` monthly cap, CAD `150/mo` WTP consumer surplus under linear monthly demand, 12-month time-averaged seat multiplier over `[0, 12]`, `annual / 12` cadence normalization, `1.36 CAD/USD` FX conversion, `record_state = active` filtering, and exclusion of SSO latency / support SLA logs) is **stated verbatim** in `FY2027_Canvas_Automate_Commercial_Brief.pdf`, `fy2027_workspace_runner_architecture.pdf`, or `legacy_rate_cards.xlsx`. Zero unstated or contradicted deciding rules.
- **Prompt-instruction replay:** Prompt asks for the monthly Product Ops free-tier run allowance maximizing forecasted FY2027 net incremental recurring margin across eligible multi-department workspaces, plus a CSV (`active dual-team adopters, paid flat-pack upgrade conversion rates, and paid-year billed-seat expansion multipliers`) and launch-review workbook. Literal compliance reproduces the exact population (`10,000` eligible workspaces in `fy2027_target_workspace_roster.csv`) and exact call (`Dial-240`).
- **Margin robustness:** Baseline lead of `Dial-240` over runner-up `Dial-320` is `+CAD 1.225M` (`+18.0%`). Across all 21 forks and both combined rivals, the minimum lead across defensible variants is `+CAD 0.965M` (and even the pinned-out unified-quota fork keeps Dial-240 ahead by `+CAD 0.348M`). Margin is wide and robust.
- **Reproducibility:** The author's pipeline is fully deterministic (16-node Gauss-Legendre quadrature, closed-form Burtless-Hausman panel likelihood, Crank-Nicolson PDE - no random seed required). Independent stochastic Monte Carlo verification of Step 3 across 3 seeds (`11, 22, 33`) reproduces `Dial-240` inside all bands.
- **Data anomalies:** `paid_seat_amendment_ledger.csv` (`691` superseded of `16,691`) and `onboarding_utilization_benchmarks.json` (`123` superseded of `2,523`) have an explicit `record_state = active` policy in `fy2027_workspace_runner_architecture.pdf`. `legacy_rate_cards.xlsx` mixed cadence (`627` annual / `1,173` monthly) and currency (`510` USD / `1,290` CAD) have explicit normalization rules. All joins (`12,000` history = `12,000` ops = `12,000` eng; `1,800` billing accounts = `1,800` legacy rate cards) are exact 1-to-1 with zero missing keys or nulls.
- **Gates A-E Verdict:** Gate A PASS (with 4 minor supporting-text inaccuracies noted above); Gate B PASS (zero missing facts, zero external dependencies, zero invented action vocabulary); Gate C PASS; Gate D PASS; Gate E PASS.

---

## Client Guardrails Audit (Rules 8, 9, and 10 - Binding 2026-12-17 Rulings)

### Rule 8 - Zero Template Closeout in Answer Blocks (`2026-12-13`): **PASS**
None of the retired generator boilerplate phrases (`F1`/`F2`/`F3` closed-archive checklists, `"drop-one lattice"`, `"Cartesian method grid"`, or `"0/N flips"`) appear in the answer blocks.

### Rule 9 - RED FLAG: Zero Planted Model-Selection Contests (`guidelines/client/planted-model-races-2026-12-17.md`): **FAIL -> `SEND_BACK`**
`task40` triggers the exact banned pattern defined in the 2026-12-17 Client Notice:
1. **Planted formulas generate each stream's outcome column:** Stream 1 is generated from a 10-parameter Tamer simultaneous binary-game formula; Stream 2 from a 4-parameter Burtless-Hausman kinked linear-demand formula; Stream 3 from a 4-parameter two-sided `(S,s)` drifted Brownian first-passage formula.
2. **Governing document + reference answer set up a repeated diagnostic contest so the author's planted formulas win:**
   - `FY2027_Canvas_Automate_Commercial_Brief.pdf` ("Launch Governance and Empirical Fidelity") prescribes: *"Commercial planning relies on estimates consistent with observed behavioral patterns across Vervain's historical rollout, metered billing, and seat-amendment archives rather than simplified summaries that overlook cross-team dynamics, tariff clustering, or contract waiting-time patterns."*
   - Both the Step-by-Step and the Alternatives Box explicitly adjudicate all three streams via a reference-only diagnostic contest anchored to `"the commercial brief's empirical fidelity pin"` (`+32.23 pp` quartile lift & `+961.3` LL in Stream 1; `40.89% vs 12.33%` kink mass & `2.9x` attenuation in Stream 2; `CV = 0.8098 vs 1.0000` waiting-time dispersion in Stream 3), then plug the three winning parametric formulas into `V(q)` to select `Dial-240`.

### Rule 10 - Anti-Templating Gen-2 Retirement, Mixed Step Kinds & Real-World Mirroring (`guidelines/client/anti-templating-audit-2026-12-17.md`): **FAIL -> `SEND_BACK`**
Inspecting the 12 shipped files and answer blocks proves `task40` directly repeats the permanently retired Gen-2 3-stream inverse-problem factory recipe AND displays clear synthetic toy-generation tells:
1. **Retired Gen-2 4-part factory fingerprint:**
   - Governing policy PDF (`FY2027_Canvas_Automate_Commercial_Brief.pdf`) with target definitions, candidate tier rate table, and exact combine identity `V(q)` + companion technical guide (`fy2027_workspace_runner_architecture.pdf`).
   - **Three completely disjoint archives** - proven in code to have **0 overlapping entities** across streams: `hist(12,000) ∩ bill(1,800) = 0`, `hist ∩ amend(3,756) = 0`, `bill ∩ amend = 0`, `roster(10,000) ∩ {hist, bill, amend} = 0`.
   - Cloned Layer-1 wrapper: unit/FX parameter workbook (`legacy_rate_cards.xlsx`), `active` vs `superseded` deduplication (`paid_seat_amendment_ledger.csv`, `onboarding_utilization_benchmarks.json`), and 2 unlabelled IT distractors (`workspace_sso_login_latency.ndjson`, `support_ticket_sla_rollups.xlsx`) explicitly excluded by the companion PDF.
   - Combine identity evaluated over a 4-row tier table, packaged as CSV + Excel workbook.
2. **Violation of mixed `step_kinds` (hard cap: max 1 `model_or_estimator_choice` step):**
   - All 3 independent steps are parallel parametric estimator-recovery tricks (`model_or_estimator_choice` × 3: Tamer binary-game MLE, Burtless-Hausman kink MLE, `(S,s)` Brownian inversion + PDE). Zero steps are `definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, or empirical `decision_or_tradeoff_analysis` beyond plugging 3 parametric model outputs into a given formula.
3. **Toy synthetic generation tells (failing real-world mirroring):**
   - Exact round sample sizes and perfectly balanced panels (`12,000` history, `10,000` roster, `1,800 × 16 = 28,800` balanced monthly billing, `16,000` active spells, `600 × 4 = 2,400` active onboarding audits).
   - Textbook i.i.d. parametric grids: `ops_crm_readiness_score` and `eng_ci_repo_index` are uncorrelated `N(0, 1.25^2)` (`r = -0.0045` in history, `r = +0.0005` in roster); `legacy_quota_runs` is uniform across 7 exact round values `{100, 140, 200, 280, 400, 500, 600}`; legacy caps `{420, 580, 740, 920}` and CAD overage rates `{0.25, 0.45, 0.70, 0.95}` form uniform 4×4 factorial grids; and seat-amendment steps cluster tightly at `0.300 ± 0.025` / `-0.240 ± 0.025` with zero account continuity across the company's own adoption, billing, and RevOps tables.

---

## Fix

- **Where:** `prompt`, `input_files`, and `solution` (**full rebuild required - `SEND_BACK`** before upload).
- **Mandatory structural rebuild (Rules 9 & 10):**
  1. Retire the 3-disjoint-stream inverse-problem factory layout and remove the `"Launch Governance and Empirical Fidelity"` diagnostic contest clause.
  2. Rebuild around either **real public data** OR a **single unified real-world-mirroring operational system** where entities persist across tables with organic conservation, non-uniform operational mess, and domain-native distributions (no disjoint `12,000 / 1,800×16 / 16,000` parametric grids).
  3. Mix **at least 2-3 genuinely different analytical `step_kinds`** (e.g., `reconciliation_or_entity_linkage`, `definition_or_measurement_judgment`, `attribution_or_causal_analysis`, `decision_or_tradeoff_analysis`) with **at most ONE `model_or_estimator_choice` step**, and zero planted model-selection contests.
- **Minor answer-block items (if any text were retained - `FIX_NOW` scope only, superseded by the mandatory `SEND_BACK` above):**
  - Correct Step 3.2 theoretical first-passage CV from `0.7930` to `0.8023`.
  - Correct Alternatives Valid Route 2 to either state raw `|x| <= 3.2` (`4,905`) or report `4,895` for `3.2 SD`.
  - Report unconstrained biprobit (`2,564 / 3,923`, `dLL = 913.7`, `CAD 8.785M`) or explicitly state the `|rho| <= 0.96` optimizer cap.
  - Align Combine lead rounding (`CAD 1.225M` from unrounded `8.0492 - 6.8244` vs `CAD 1.224M`).
