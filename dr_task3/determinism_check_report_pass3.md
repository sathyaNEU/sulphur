# Determinism Audit Report — `dr_task3` (Pass 3)

**Audit:** In-house replay of Holistic Audit v6 (`determinism` mode — Step 0, Part A, Part B, Gates A–E, and House Rules 8–10)  
**Date:** 2026-12-19  
**Task:** `dr_task3` — Hanbit Quartz and Silicon-Carbide Materials Corp. (HQSM)  
**Manifest MD5s (`manifest.json`):**
- `prompt.txt`: `f835272a80a3f48cf2233708552d39a0`
- `target.zip`: `814f434a2378adae0e0170ed72949670`
- `submission.md`: `959339f0797f7965f994cc54e460b306`
- `input_files`: 13 files extracted to isolated workspace; all code executed via `python3 -I` in `work/`.

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** `DETERMINISTIC` (the `2028-H2` breach call is uniquely forced across every defensible method in all three steps; `prompt.txt` and all 13 input files are clean and require zero changes; one answer-block-only band adjustment is required in `submission.md` so a valid reliability-engineering parametric rival — 2-component Weibull mixture MLE — lands inside the Step 2 grading bands).
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`).
- **correctness:** `pass` — every headline recommendation, intermediate reconciliation figure, LP/MILP optimum, shortcut/wrong-approach figure, and Alternatives Box valid-route figure reproduces from the 13 shipped input files.
- **figures_checked:** `48` (all 6 supplementary figures, 4 semi-annual consumption forecasts, 4 semi-annual LP supplies, 4 semi-annual ending reserves, ledger & bailment counts, pool clearing rates & integer variants, twin-chamber 40h survival diagnostics, 6 Alternatives Box valid routes, 12 hurried/wrong-approach claims, and 2 Combine shortcut envelopes).
- **mismatches:** `0` arithmetic or derivation errors in `submission.md`. (Minor PRNG-engine note: Rubin Bayesian bootstrap at `B=140`, seed `8101` and Direct MC at `M=4,000`, seed `9201` use finite-sample stochastic draws whose exact point realizations depend on PRNG stream — e.g., NumPy PCG64 vs Python MT19937 — and our 10-seed check confirms the author's quoted `735.7 / 801.3` and `745.6 / 811.4` sit centrally within the 10-seed envelopes `[727.5, 748.9]` and `[729.7, 756.5]` with 10/10 `2028-H2` calls.)
- **decision_reproduces:** `yes` (`2028-H2` — first semi-annual window dropping to or below `1,190.0` crucibles, with `2028-H1 = 1,338.0` and `2028-H2 = 1,128.0`; 100% unanimous across all 26+ valid bimodal Step 2 methods, all Step 1 continuous/integer pool clearing solvers, and all Step 3 LP/MILP/direct-outbound solvers).
- **determinism:** `pinned` for the main call (`2028-H2`) and for Steps 1 and 3; **band exclusion defect (answer-block `FIX_NOW`) on Step 2**: 2-component Weibull mixture MLE (and marginally Hybrid 2-component Truncated Normal MLE) passes all data checks and preserves the `2028-H2` call, yet lands above the current Step 2 upper bands (`766.0` / `834.4`).
- **unpinned_forks (moving a graded figure outside its current band, call unchanged):**
  1. **2-component Weibull mixture MLE** (`k=1`: `2028-H2 = 771.6`, `2029-H1 = 840.7`, `2028-H2` reserve `1,076.8`, call **`2028-H2`**; Pooled `k=1+k=2`: `2028-H2 = 780.1`, `2029-H1 = 842.0`, `2028-H2` reserve `1,066.1`, call **`2028-H2`**; Hybrid obs-`k=2` + Pooled: `2028-H2 = 780.0`, `2029-H1 = 843.7`, `2028-H2` reserve `1,067.1`, call **`2028-H2`**) — exceeds current Step 2 upper bands `[721.3, 766.0]` by `+5.6` to `+14.1` crucibles and `[785.7, 834.4]` by `+6.3` to `+9.3` crucibles. Passes 1-sample KS at $\alpha = 0.05$ on all 8 `(tier, k)` strata and reproduces twin-chamber 40h survival (`0.4418` for `k=1`, `0.4371` pooled vs `0.4383` observed). No shipped document prescribes a parametric family or deviance/BIC tie-break (nor may it per 2026-12-17 policy). Settled cleanly in `submission.md` by widening Step 2 upper bands to `781.0` / `845.0` (which still excludes every wrong method by `>= 22.5` to `150.7` crucibles).
  2. **Hybrid obs-`k=2` + Pooled 2-component Truncated Normal MLE** (`2028-H2 = 766.4`, `2029-H1 = 828.5`, `2028-H2` reserve `1,091.2`, call **`2028-H2`**) — exceeds current `766.0` upper band by `+0.4` crucibles; automatically admitted by the same Step 2 band widening.
- **giveaways:** `none` — full scan across all 13 files (including DOCX/XLSX XML) found zero occurrences of any decisive figure, breach call, or method keyword.

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. `Final Recommendation`, `Supplementary Questions`, `Step-by-Step` (properly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternatives` box are all populated with concrete computed values.
2. **Inputs belong to this task:** PASS. All 13 files reference HQSM (`D1_Hwaseong`, `D2_Icheon`, `D3_Pyeongtaek`, `D4_Cheongju`, `D5_Gumi`), the 17 crystal-pulling lines (`L01`–`L17`), 4 finish tiers (`300mm-EUV`, `300mm-NAND`, `300mm-Logic`, `300mm-Power`), 4 melters (`M0_Yeosu`, `M1_Pohang`, `M2_Kitakyushu`, `M3_Ulsan`), 7 pool warehouses (`HQSM`, `W1`–`W6`), 2022–2027 historical window, 2028-H1–2029-H2 forecast horizon, and the `1,190.0`-crucible floor.

---

## Part A: Solution Correctness (Independent Derivation & Full Verification)

Every figure below was independently derived from the 13 input files via pure-Python `python3 -I` scripts in `work/` before comparison against `submission.md`.

### A.1 Deciding Figures Comparison Table

| Item | Independent Derivation | Author Value (Band) | Agreement |
|---|---:|---:|---|
| Main recommendation (first window $\le 1,190.0$) | **2028-H2** (`H1=1,338.0`, `H2=1,128.0`) | **2028-H2** | Exact |
| Physical floor (23,443 ledger rows; 3,923 serials) | `1,014 + 2,909 - 2,829 = 1,094` | `1,094` | Exact |
| Customer bailment exclusion (`fab_bailment_balances.csv`) | `54 + 37 + 26 = 117` | `117` | Exact |
| HQSM own physical floor (vs ERP `2,106.0`) | `977.0` | `977.0` (ERP `2,106.0`) | Exact |
| **Step 1a:** Realized multilateral pool inflow | `770.1034` (`770.1`) | `770.1` (`747.0–793.3`) | Exact |
| **Step 1b:** Unencumbered opening reserve (2027-12-31) | `1,576.1034` (`1,576.1`) | `1,576.1` (`1,528.8–1,623.4`) | Exact |
| Pool clearing delivery rates (`W1`, `W5`) | `W1 = 74.328%`, `W5 = 77.577%` | `74.3%`, `77.6%` | Exact |
| Historical puller totals (`puller_consumption_log.csv`) | `1,800` runs, `2,829` crucibles, `193,231.93` hrs | `1,800`, `2,829`, `193,231.9` | Exact |
| Twin-chamber 40h survival (obs vs empirical $S_1^2$) | `0.43829` obs vs `0.44180` (`err = 0.00351`) | `0.4383` vs `0.4418` (`0.0035`) | Exact |
| Step 2 consumption — 2028-H1 / 2029-H2 | `746.0189` / `584.9072` | `746.0` / `584.9` | Exact |
| **Step 2a:** Consumption — 2028-H2 | `743.6532` (`743.7`) | `743.7` (`721.3–766.0`*) | Exact (*band too tight on top) |
| **Step 2b:** Consumption — 2029-H1 | `810.0233` (`810.0`) | `810.0` (`785.7–834.4`*) | Exact (*band too tight on top) |
| Contracted melter totals (28H1 / 28H2 / 29H1 / 29H2) | `708 / 738 / 766 / 794` | `708.0 / 738.0 / 766.0 / 794.0` | Exact |
| Shared etch-bay slot totals (28H1–29H2) | `800 / 846 / 890 / 936` | `800.0 / 846.0 / 890.0 / 936.0` | Exact |
| Step 3 LP supply — 2028-H1 / 2029-H2 (primal=dual) | `507.9459` / `580.7027` | `507.9` / `580.7` | Exact |
| **Step 3a:** Deliverable qualified supply — 2028-H2 | `533.6216` (`533.6`) | `533.6` (`517.6–549.7`) | Exact |
| **Step 3b:** Deliverable qualified supply — 2029-H1 | `557.2973` (`557.3`) | `557.3` (`540.5–574.1`) | Exact |
| Combine ending reserves (unrounded: 28H1 / 28H2 / 29H1 / 29H2) | `1,338.03` / `1,128.00` / `875.27` / `871.07` | `1,338.0` / `1,128.0` (1-dp sum `1,127.9`) / `875.3` / `871.1` | Exact |

*Verification notes:*
- **Step 1 uniqueness:** Tarski greatest fixed point (initialized at $p=L$) and Tarski least fixed point (initialized at $p=0$) converge identically (max diff `1.14e-13`) and match the exact active-set Gaussian elimination solve (`W1, W3, W4, W5, W6` defaulted; `HQSM` and `W2` solvent). ERP book total (`2,106`) reconciles structurally as physical floor (`1,094`, which includes `117` bailment) plus gross swap receivables (`1,012`).
- **Step 3 optimality:** Exact two-phase simplex verified primal == dual to `5.68e-14` (`d_viol = 1.11e-16`, `min_y = 0.0`) across all four half-years. Under shuttle-minimizing tie-break (`-1e-4 * sum(s)`), supply is unchanged and `0.000000` ISO-4 EUV shuttles are strictly required (`9.0–10.0` Logic and `100.89–104.67` NAND shuttles).

### A.2 Alternatives Box Valid Routes & Hurried/Wrong-Approach Claims Recomputed

Every claim in the Step-by-Step, Combine, and Alternatives Box was independently recomputed:

| Claimed Route / Shortcut | Recomputed Value(s) | Author Claim | Status |
|---|---|---|---|
| **Box Valid 1:** Pool Gauss-Seidel / active-set / integer floor–LR | Continuous `770.1 / 1,576.1`; integer floor `764 / 1,570`, LR `770 / 1,576` | `764.0–770.0` inflow; `1,570.0–1,576.0` open (`770.1 / 1,576.1`) | Exact (`2028-H2`) |
| **Box Valid 2a:** Rubin BB (`B=140`, base seed `8101` + 9 alt seeds) | 10-seed range: `H2 = 727.5–748.9`, `29H1 = 791.9–815.6` (all 10/10 `2028-H2`) | `735.7 / 801.3` (res `1,140.2`) | Verified in MC envelope (`2028-H2`) |
| **Box Valid 2b:** Direct MC (`M=4,000`, base seed `9201` + 9 alt seeds) | 10-seed range: `H2 = 729.7–756.5`, `29H1 = 793.2–821.8` (all 10/10 `2028-H2`) | `745.6 / 811.4` (res `1,126.1`) | Verified in MC envelope (`2028-H2`) |
| **Box Valid 3:** 5h actuarial life-table / log-KDE | 5h life-table `744.3–745.9 / 811.1–812.4`; mode-local log-KDE `748.2 / 815.1` (res `1,119.5`); `0.25·sd·n^-0.2` log-KDE `757.5 / 825.6` (res `1,101.5`) | `748.6–757.5 / 815.3–825.6` (res `1,101.5–1,119.3`) | Reproduces (`2028-H2`) |
| **Box Valid 4:** `k=1` 2-comp Log-Normal & Gamma MLE | 2-LN `744.65 / 811.23` (`1,125.72`); 2-Gamma `744.90 / 811.57` (`1,125.53`) | `744.6–744.9 / 811.2–811.6` (`1,125.6–1,125.7`) | Exact (`2028-H2`) |
| **Box Valid 5:** Pooled `k=1+k=2` KM / NA / Hybrid KM / Composite / Pooled & Hybrid 2-LN & 2-Gamma | KM `759.2 / 819.2` (`1,103.9`); NA `758.2 / 818.2` (`1,105.7`); Hyb-KM `760.2 / 821.7` (`1,101.8`); Comp `757.3 / 818.3` (`1,106.3`); Pool/Hyb 2-LN & 2-Gamma `758.6–761.4 / 818.5–822.9` (`1,099.6–1,104.7`) | KM `759.2 / 819.2` (`1,103.9`); NA `758.2 / 818.1` (`1,105.7`); Hyb-KM `760.2 / 821.7` (`1,101.8`); Pool/Hyb 2-LN/G `758.6–761.4 / 818.5–822.9` (`1,099.6–1,104.7`); Comp `757.2 / 818.2` (`1,106.6`) | Exact (`2028-H2`) |
| **Box Valid 6:** Shuttle-min LP & exact whole-crucible MILP | Shuttle-min `533.6 / 557.3` (`0.0` EUV); MILP `507 / 533 / 556 / 579` (`H2` res `1,126.43`) | `533.6 / 557.3`; MILP `507.0 / 533.0 / 556.0 / 579.0` (`1,126.4`) | Exact (`2028-H2`) |
| **Shortcut (S1):** Direct-counterparty gross netting | Inflow `1,012.0`, opening `1,818.0` | `1,012.0` / `1,818.0` | Exact |
| **Shortcut (S1):** Single-pass acyclic cascade (Jacobi iter 3) | Inflow `841.33`, opening `1,647.33` | `841.3` / `1,647.3` | Exact |
| **Shortcut (S1):** 100% swap-receivable write-off | Opening `977 - 171 = 806.0` | `806.0` | Exact |
| **Shortcut (S2):** Flat historical rate (`2,829 / 193,231.93`) | `202.84` (`28H2`) / `208.63` (`29H1`) | `202.8` / `208.6` | Exact |
| **Shortcut (S2):** Linear `k`-scaling (from `k=1` mean) | `293.74` / `313.53`; `S_2(40) = 0.6641` | `293.7` / `313.5`; `0.6641` | Exact |
| **Shortcut (S2):** Two-point `k=1/k=2` linear-rate extrap | `529.70` / `565.72` | `529.7` / `565.7` | Exact |
| **Shortcut (S2):** MoM single-Weibull (sample var) | `625.43` / `679.23`; `S_2(40) = 0.7619` (`err = 0.3236`) | `625.4` / `679.2`; `0.7619` (`0.3236`) | Exact |
| **Shortcut (S2):** MLE single-Weibull (`k=1`) | `809.49` / `881.92`; `S_2(40) = 0.6264` | `809.5` / `881.9`; `0.6264` | Exact |
| **Shortcut (S2):** Memoryless Exponential scaling (`k=1`) | `943.44` (`28H1`) / `912.99` (`28H2`) / `995.72` (`29H1`); `S_2(40) = 0.5544` | `943.4` / `913.0` / `995.7`; `0.5544` | Exact |
| **Shortcut (S3):** Decoupled per-grade LP | `612.0 / 638.0 / 662.0 / 685.0` | `638.0` / `662.0` | Exact |
| **Shortcut (S3):** Unweighted shared-bay LP | `608.0 / 634.0 / 658.0 / 681.0` | `634.0` / `658.0` | Exact |
| **Shortcut (S3):** No inter-depot shuttles | `477.71 / 502.05 / 526.85 / 551.65` (lift `30.24 / 31.57 / 30.45 / 29.05`) | `477.7 / 502.0 / 526.8 / 551.7` (lift `30.2 / 31.6 / 30.4 / 29.1`) | Exact |
| **Combine Wrong 1:** Upward shortcuts envelope | Min `1,563.15` (acyclic + MoM-W + unw, 29H1) to Max `1,900.05` (gross + MoM-W + decoup, 29H2) -> After 2029 | `1,563.2` to `1,900.0` (After 2029) | Exact |
| **Combine Wrong 2:** Downward shortcuts (`806 + 477.7 - 943.4`) | `2028-H1 = 340.27` -> `2028-H1` | `340.3` (`2028-H1`) | Exact |

---

## Part B: Determinism, Strongest Rivals, Fork List & Gates A–E

### B.1 Strongest Rival Battery (Step 2 Pooled Nonparametric & All 5+1 Joint 2-Component Parametric MLEs)

Because `puller_consumption_log.csv` contains 1,800 completed runs (`771` at `k=1` and `1,029` at `k=2`), the strongest statistical rivals pool all 1,800 runs via the exact series-system likelihood (where each `k=2` failure at $t$ contributes one failure and one right-censored sibling at $t$, yielding likelihood $2 f(t) S(t)$). All nonparametric and parametric families were maximized via exact BFGS (`max|grad| < 1e-4` across every tier and family):

| Estimator (Step 2) | Joint LL | $S_2(40)$ (obs `0.4383`) | 2028-H1 FC | 2028-H2 FC | 2029-H1 FC | 2028-H2 Res | Call | In Current Band? |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Empirical $S_1(t)^k$ (`k=1`, Golden) | — | `0.4418` | `746.0` | `743.7` | `810.0` | `1,128.0` | `2028-H2` | Yes (center) |
| Pooled `k=1+k=2` KM NPMLE (strongest nonparam) | — | `0.4383` | `754.7` | `759.2` | `819.2` | `1,103.9` | `2028-H2` | Yes |
| Pooled `k=1+k=2` Nelson-Aalen | — | — | `753.8` | `758.2` | `818.2` | `1,105.7` | `2028-H2` | Yes |
| Hybrid obs-`k=2` + Pooled KM NPMLE | — | `0.4383` | `755.6` | `760.3` | `821.7` | `1,101.8` | `2028-H2` | Yes |
| `k=1` 2-comp Log-Normal MLE | `-3,850.7` | `0.4433` | `747.3` | `744.7` | `811.2` | `1,125.7` | `2028-H2` | Yes |
| `k=1` 2-comp Gamma MLE | `-3,844.2` | `0.4421` | `747.2` | `744.9` | `811.6` | `1,125.5` | `2028-H2` | Yes |
| `k=1` 2-comp Inverse-Gaussian MLE | `-3,852.7` | `0.4432` | `748.1` | `745.6` | `812.3` | `1,124.1` | `2028-H2` | Yes |
| `k=1` 2-comp Log-Logistic MLE | `-3,849.4` | `0.4450` | `742.8` | `739.8` | `805.9` | `1,135.1` | `2028-H2` | Yes |
| `k=1` 2-comp Truncated Normal MLE | — | — | `749.5` | `748.4` | `815.5` | `1,119.8` | `2028-H2` | Yes |
| **`k=1` 2-comp Weibull MLE** | `-3,877.7` | `0.4418` | `769.4` | **`771.6`** | **`840.7`** | `1,076.8` | `2028-H2` | **NO (+5.6 / +6.3)** |
| Pooled `k=1+k=2` 2-comp Log-Normal MLE | `-8,419.8` | `0.4400` | `754.4` | `758.6` | `818.5` | `1,104.7` | `2028-H2` | Yes |
| Hybrid obs-`k=2` + Pooled 2-comp Log-Normal | — | `0.4400` | `755.4` | `759.8` | `821.0` | `1,102.5` | `2028-H2` | Yes |
| Pooled `k=1+k=2` 2-comp Gamma MLE | `-8,407.4` | `0.4380` | `755.7` | `760.3` | `820.4` | `1,101.6` | `2028-H2` | Yes |
| Hybrid obs-`k=2` + Pooled 2-comp Gamma | — | `0.4380` | `756.6` | `761.4` | `822.9` | `1,099.6` | `2028-H2` | Yes |
| Pooled `k=1+k=2` 2-comp Inverse-Gaussian MLE | `-8,423.8` | `0.4401` | `754.4` | `758.7` | `818.6` | `1,104.6` | `2028-H2` | Yes |
| Hybrid obs-`k=2` + Pooled 2-comp Inv-Gaussian | — | `0.4401` | `755.5` | `759.9` | `821.1` | `1,102.4` | `2028-H2` | Yes |
| Pooled `k=1+k=2` 2-comp Log-Logistic MLE | `-8,423.1` | `0.4414` | `753.0` | `757.1` | `816.9` | `1,107.6` | `2028-H2` | Yes |
| Hybrid obs-`k=2` + Pooled 2-comp Log-Logistic | — | `0.4414` | `754.1` | `758.3` | `819.5` | `1,105.3` | `2028-H2` | Yes |
| Pooled `k=1+k=2` 2-comp Truncated Normal | `-8,455.9` | — | `759.6` | `765.6` | `826.2` | `1,092.5` | `2028-H2` | Yes (edge) |
| **Hybrid obs-`k=2` + Pooled 2-comp TruncNormal** | — | — | `760.1` | **`766.4`** | `828.5` | `1,091.2` | `2028-H2` | **NO (+0.4 on H2)** |
| **Pooled `k=1+k=2` 2-comp Weibull MLE** | `-8,492.1` | `0.4371` | `771.5` | **`780.1`** | **`842.0`** | `1,066.1` | `2028-H2` | **NO (+14.1 / +7.6)** |
| **Hybrid obs-`k=2` + Pooled 2-comp Weibull MLE** | — | `0.4371` | `770.6` | **`780.0`** | **`843.7`** | `1,067.1` | `2028-H2` | **NO (+14.0 / +9.3)** |

*Why 2-component Weibull cannot be ruled out as an error:* In semiconductor equipment reliability, a 2-component Weibull mixture (infant-mortality + wear-out) is a canonical parametric choice. It passes 1-sample KS goodness-of-fit at $\alpha = 0.05$ on all 8 `(tier, k)` strata (EUV `0.0519/0.0506` vs crit `0.0872/0.0699`; NAND `0.0625/0.0474` vs `0.0808/0.0730`; Logic `0.0595/0.0647` vs `0.1056/0.0952`; Power `0.1360/0.1054` vs `0.1530/0.1367`) and reproduces `S_2(40) = 0.4371–0.4418` vs `0.4383` observed. Although Gamma and Log-Normal achieve higher log-likelihood (because the wear-out component is mildly right-skewed while Weibull with $\beta \approx 6$ is mildly left-skewed, depressing $S(150)$ slightly and raising $k=3,4$ consumption by ~2–3%), no shipped document specifies a BIC/deviance selection rule, so Audit v6 Part B step 4 prohibits using goodness-of-fit as a pin. Widening the Step 2 upper bands in `submission.md` to `781.0` (2028-H2) and `845.0` (2029-H1) cleanly admits all 2-component Weibull and Truncated Normal routes while preserving wide separation from every wrong unimodal model (`k=1` single-Weibull MLE `809.5 / 881.9`, pooled single-Weibull MLE `852.4 / 923.0`, pooled Exponential `803.5 / 872.5`, `k=1` Exponential `913.0 / 995.7`).

### B.2 Comprehensive Fork List (20 Rows Run in Code)

| # | Dimension | Fork / Alternative | Source | Recomputed Figures & 2028-H2 Res | Call | Band / Flip? | Pin (Quoted) or Status |
|---:|---|---|---|---|---|---|---|
| 1 | Who counts (S1) | Include 117 customer-owned bailment bowls (`1,094` floor) | Choice point | Inflow `770.1`, Open `1,693.1`, `H2` res `1,245.0` | `2029-H1` | Leaves band & flips | **PINNED:** Spec §2 *"Customer-owned fab bailment crucibles stored on consignment at HQSM depots remain property of the customer fabs and are excluded from HQSM's unencumbered reserve."* |
| 2 | Source authority (S1) | Use ERP book snapshot minus bailment (`1,989` floor) | Choice point | Inflow `770.1`, Open `2,588.1`, `H2` res `2,140.0` | After 2029 | Leaves band & flips | **PINNED:** Spec §2 *"Verified physical depot floor counts reconcile to the serialized warehouse movement ledger from the 2022-01-01 opening balance through 2027-12-31."* |
| 3 | Clearing rule (S1) | Bilateral netting of reciprocal pairs before pro-rata | Choice point | Inflow `781.4`, Open `1,587.4`, `H2` res `1,139.3` | `2028-H2` | Inside band, same call | **PINNED (and benign):** Spec §2 Art. 7 specifies gross outbound obligations (`"proportion to each bilateral obligation's share of that participant's total outbound obligations"`). |
| 4 | Clearing rule (S1) | Agreement-ID / filing-date seniority instead of pro-rata | Choice point | Inflow `902.0`, Open `1,708.0`, `H2` res `1,259.9` | `2029-H1` | Leaves band & flips | **PINNED:** Spec §2 Art. 7 *"strictly pro-rata... with no bilateral seniority or filing-date priority."* |
| 5 | Clearing rule (S1) | Direct-counterparty gross netting / 1-pass acyclic cascade | Box wrong / notes | Gross `1,012 / 1,818` (`1,369.9`); Acyclic `841.3 / 1,647.3` (`1,199.2`) | `2029-H1` | Leaves band & flips | **PINNED:** Spec §2 Art. 7 simultaneous clearing balance conservation across all 7 participants. |
| 6 | Rounding / units (S1) | Whole-crucible integer bilateral clearing (floor to LR) | Box valid 1 | Inflow `764–770`, Open `1,570–1,576`, `H2` res `1,121.9–1,127.9` | `2028-H2` | Inside band, same call | Valid route admitted by Step 1 bands (`747.0–793.3`, `1,528.8–1,623.4`). |
| 7 | Population / window (S2) | Restrict history to recent 2025–2027 (`k=1` only vs pooled KM) | Choice point | `k=1` only: `H2=706.8`, res `1,199.6` (`2029-H1`); Pooled KM: `H2=736.5`, res `1,147.4` (`2028-H2`) | Flips only on `k=1`-only | Leaves band on `k=1`-only | **PINNED:** Spec §3 *"Every completed run in the 2022-2027 historical puller log..."*; data check confirms stationarity across 2022–2027 (all 8 tier×k strata $|z| \le 1.29$). |
| 8 | Comparison unit / agg (S2) | Pool all finish tiers together (`k=1` tier-agnostic) | Choice point | `H2=706.3`, `29H1=769.8`, `H2` res `1,192.3` | `2029-H1` | Leaves band & flips | **PINNED:** Spec §3 *"expected run duration of a k-chamber cycle for that finish tier, summed across all 17 lines."* |
| 9 | Comparison unit / agg (S2) | Fit separate survival curve per line (17 lines, pooled KM) | Choice point | `H2=764.6`, `29H1=830.2`, `H2` res `1,102.6` | `2028-H2` | Inside band, same call | Benign (same call & inside band); also Spec §3 pins finish-tier level. |
| 10 | Estimator family (S2) | Pooled `k=1+k=2` KM NPMLE / Nelson-Aalen / Hybrid KM / Composite | Strongest rival / Box 5 | `H2 = 757.3–760.3`, `29H1 = 818.2–821.7`, `H2` res `1,101.8–1,106.3` | `2028-H2` | Inside band, same call | Valid routes admitted by Step 2 bands. Note max obs in all 4 tiers is uncensored `k=1`, so KM tail drops cleanly to `0.00000` (no tail-censoring ambiguity). |
| 11 | Estimator family (S2) | 2-comp Log-Normal, Gamma, Inv-Gaussian, Log-Logistic (`k=1`, pooled, hybrid) | Strongest rivals / Box 4–5 | `H2 = 739.8–761.4`, `29H1 = 805.9–822.9`, `H2` res `1,099.6–1,135.1` | `2028-H2` | Inside band, same call | Valid routes admitted by Step 2 bands. |
| 12 | Estimator neighbor (S2) | **2-comp Weibull MLE** (`k=1`, pooled `k=1+k=2`, hybrid) | Strongest rival (you) | `H2 = 771.6–780.1`, `29H1 = 840.7–843.7`, `H2` res `1,066.1–1,076.8` | `2028-H2` | **Leaves current band**, same call | **NO PIN FOUND** (passes KS & `S_2(40)` check; no BIC contest in docs) -> **`FIX_NOW`: widen Step 2 upper bands in `submission.md` to `781.0 / 845.0`.** |
| 13 | Estimator neighbor (S2) | **2-comp Truncated Normal MLE** (pooled / hybrid) | Strongest rival (you) | Pooled `765.6 / 826.2`; Hybrid `766.4 / 828.5` (`H2` res `1,091.2–1,092.5`) | `2028-H2` | Hybrid +0.4 over `766.0`, same call | **NO PIN FOUND** -> automatically admitted by same `FIX_NOW` upper band (`781.0 / 845.0`). |
| 14 | Fitted form (S2) | Unimodal single-Weibull (MoM / `k=1` MLE / pooled MLE) & Exponential | Box wrong / notes | MoM-W `625.4 / 679.2` (`2029-H1`); `k=1` MLE-W `809.5 / 881.9`; Pool MLE-W `852.4 / 923.0`; Exp `913.0 / 995.7` | Flips (MoM-W) or overshoots | Outside band | **PINNED (data check):** All unimodal fits badly violate closed-history twin-chamber 40h survival (`0.5544–0.7619` vs `0.4383` observed). |
| 15 | Weights (S3) | Unweighted shared etch-bay LP (weights = 1.0) | Box wrong / notes | `608 / 634 / 658 / 681`, `H2` res `1,328.4` | `2029-H1` | Leaves band & flips | **PINNED:** Spec §4 & `depot_etch_certifications.csv` explicitly specify `1.85 / 1.35 / 1.05 / 0.85` slot weights. |
| 16 | Coupling / ceiling (S3) | Decoupled per-grade LP (ignoring shared bays/shuttles) | Box wrong / notes | `612 / 638 / 662 / 685`, `H2` res `1,336.4` | `2029-H1` | Leaves band & flips | **PINNED:** Spec §4 *"shared across all finish tiers qualified at that depot"* & *"shared semi-annual van capacity."* |
| 17 | Contract scope (S3) | Pool melter allocations across finish tiers | Choice point | `564.0 / 594.4 / 623.7 / 654.0`, `H2` res `1,244.9` | `2029-H1` | Leaves band & flips | **PINNED:** Spec §4 *"obeying all melter allocations by contracted finish tier."* |
| 18 | Transshipment rule (S3) | Direct-outbound-only LP ($\sum_{\text{out}} s_{d,v,g} \le q_{d,g}$, no multi-hop) | Choice point (you) | `506.3 / 532.5 / 556.2 / 579.9`, `H2` res `1,125.3` | `2028-H2` | Inside band, same call | Benign: `-0.8` to `-1.6` crucibles; cleanly inside Step 3 bands (`517.6–549.7`, `540.5–574.1`) and preserves `2028-H2`. |
| 19 | Rounding / integer (S3) | Whole-crucible integer MILP (`x, s` integer) + Integer pool | Box valid 6 | MILP `507 / 533 / 556 / 579`; with canon pool `H2` res `1,126.4`; with int-floor pool `1,120.3` | `2028-H2` | Inside band, same call | Valid route admitted by Step 3 bands. |
| 20 | Boundary & order of ops | Strict `< 1,190` vs `<= 1,190`; 1-dp displayed rounding | Choice point | `H1=1,338.0`, `H2=1,128.0` (1-dp sum `1,127.9`) | `2028-H2` | Inside band, same call | Benign: both `2028-H1` (`+148.0`) and `2028-H2` (`-62.0`) sit far from `1,190.0`; `prompt.txt` pins `<=` (*"drop to or below"*). |

### B.3 Convention Check, Prompt-Instruction Replay & Literal Population Check

- **Convention check:** Every constant (`1,190.0` floor, `1.85/1.35/1.05/0.85` etch weights, `2027-12-31` cut-off, `2028-H1`–`2029-H2` windows), exclusion (`117` bailment units), clearing rule (Article 7 simultaneous pro-rata), operating physics (`k`-chamber full-charge emergency cooldown scrap), and network rule is **stated verbatim** in `hqsm_depot_operations_spec.docx` or the shipped tables. Zero unstated, contradicted, or unsourced constants.
- **Prompt-instruction replay:** Every instruction sentence in `prompt.txt` (breach threshold `<= 1,190`, expansion order ahead of first breaching 6-month window, accounting for opening stock + forward consumption + deliverable supply, CSV trajectory table, operations dashboard) is followed literally by the author's answer.
- **Literal population check (Rule 4):** The prompt names HQSM across 2028–2029; the author prices all 5 depots, all 17 lines, all 4 finish tiers, all 4 melters, and all 7 swap-pool entities with zero omissions.

### B.4 Margin, Gate C Stability & Multi-Seed Reproducibility

- **Deciding figure vs threshold:** Unrounded `2028-H1` reserve = `1,338.0` (`+148.0` above `1,190.0`); `2028-H2` reserve = `1,128.0` (`-62.0` below `1,190.0`).
- **Valid-method envelope across all 3 steps combined:**
  - `2028-H1` ending reserve spans `[1,304.8, 1,349.1]` (lowest valid corner: integer-floor pool `1,570.0` + pooled 2-Weibull `771.5` + direct-outbound supply `506.3`) — strictly `+114.8` to `+159.1` crucibles above `1,190.0`.
  - `2028-H2` ending reserve spans `[1,060.0, 1,148.3]` (`[1,099.6, 1,140.2]` excluding 2-Weibull/2-TruncNormal) — strictly `-41.7` to `-130.0` crucibles below `1,190.0`.
  - **Zero defensible variants cross `1,190.0`.** Under Audit v6 Part B step 7, because the canonical `2028-H2` gap (`62.0`) is less than twice the full valid-estimator spread (`74.1` with 2-Weibull; `40.6` without), note as **thin-but-clean (note only, not a fail)**.
- **Gate C finite-sample bootstrap stability:** Stratified nonparametric bootstrap (`B=500`) on the full 1,800-run pooled `k=1+k=2` KM NPMLE yields **`2028-H2` in 473/500 (94.6%)** resamples (`2028-H1` reserve mean `1,326.7`, SD `27.4`, 95% CI `[1,273.2, 1,375.4]`; `2028-H2` reserve mean `1,098.2`, SD `60.1`, 95% CI `[978.0, 1,206.5]`).
- **Reproducibility (seeds):** Both stochastic Box routes state explicit seeds (`8101`, `B=140` for Rubin BB; `9201`, `M=4,000` for Direct MC). Tested across 10 independent seeds each: Rubin BB gives `H2 = [727.5, 748.9]`, `29H1 = [791.9, 815.6]`, **10/10 `2028-H2`**; Direct MC gives `H2 = [729.7, 756.5]`, `29H1 = [793.2, 821.8]`, **10/10 `2028-H2`**.

### B.5 Gate B Vocabulary & Data Anomaly Audit

- **Gate B vocabulary:** Every distinctive term in `Final Recommendation` (`Hanbit Quartz and Silicon-Carbide Materials`, `continuity floor`, `melter expansion`, `unencumbered`, `strategic reserve`, `pool`, `multi-chamber`, `continuous-recharge`, `puller`, `etch-bay`, `shuttle`, `qualified`, `replenishment`, `1,190`, `2027-12-31`, `2028-H1`–`2029-H2`) appears verbatim in `hqsm_depot_operations_spec.docx` and the shipped data tables. Zero invented action vocabulary.
- **Data anomalies:** Zero duplicate `movement_id`s, zero duplicate `run_id`s, zero missing numeric fields, zero post-`2027-12-31` timestamps (`ledger` max `2027-12-30 09:47:40`, `puller` max `2027-12-18 05:11:55`), zero mismatches between `etch_cert_status == YES` and `depot_grade_intake_cap > 0`, and both distractors (`cleanroom_gowning_audits.csv`: 3,463 rows, 100% `PASS`, max `2,446` particles/m³ < ISO-5 limit `3,520`; `wafer_box_barcode_scans.ndjson`: 1,427 FOUP scans in 2026–2027) are completely non-confounding.

---

## House Rules 8, 9, and 10 Audit

- **House Rule 8 (Zero template closeout in answer blocks):** **PASS.** `submission.md` contains zero internal generator boilerplate (`F1`/`F2`/`F3` closed-archive checklists, "drop-one lattice", "Cartesian method grid", or "0/N flips"); all explanations are written in plain semiconductor-operations domain prose.
- **House Rule 9 (Zero planted model-selection contests):** **PASS.** Full XML/text scan of `hqsm_depot_operations_spec.docx` and all 12 data files shows zero holdout RMSE, MAPE, Brier, deviance, AIC, BIC, or cross-validation contests. Step 2 uses closed-history twin-chamber 40-hour survival solely as a physical law check ruling out misspecified unimodal models while admitting all bimodal survival families.
- **House Rule 10 (Production-data realism & mixed-step-kinds audit):** **PASS.**
  - **Mixed step kinds:** Only ONE statistical/survival modeling step (Step 2); Step 1 is serialized inventory conservation + bailment reconciliation + cyclic Eisenberg-Noe physical swap clearing; Step 3 is a multi-grade shared-resource cleanroom etch-bay & ISO-4/ISO-5 shuttle linear program. No Gen-2 recipe (no policy PDF + 3 disjoint simulated estimator streams + ratified tier table).
  - **Full per-serial FIFO lifecycle audit on `physical_movement_ledger.csv`:** All `23,443` rows across `3,923` unique `crucible_serial`s have **0 lifecycle anomalies** (every serial enters once via `OPENING_BALANCE` or `MELTER_RECEIPT`, never mutates finish tier, scans only on floor at current depot with `qty_delta=0`, shuttles out/in along permitted lanes with `0` unmatched pairs, `0` unpermitted routes, `0` EUV-on-ISO-5 violations, `0` negative transit times, issues at most once, and leaves `1,094` surviving serials matching depot net deltas identically). Cross-link to `puller_consumption_log.csv` is **1,800/1,800 exact 1-to-1** (`2,829` `PULLER_ISSUE` records matching `run_id`, depot, finish tier, and `chambers_k`, issued `1.50–4.50` hours before run start, `0` after completion). Strict FIFO queue check across all `3,136` issues and shuttle-outs: **3,136/3,136 exact FIFO (0 violations)**, with minimum running depot-tier inventory `= 0`.
  - **Zero same-line run overlaps on `puller_consumption_log.csv`:** **0 overlaps** across all 17 lines (`min inter-run gap = 13.1781 hours`).
  - **Absence of toy/random generation tells:** Non-round organic counts (`23,443` ledger rows, `3,463` gowning audits, `1,427` scans), zero boundary clipping walls (`min=3.50` occurs only twice out of 1,800; gowning particles span `167–2,446` smoothly), realistic quarterly issue/receipt variation across 24 quarters (`0.760–1.197`, SD `0.123`), no `N(0,1)` latent indices.

---

## Fix (Exact Answer-Block Edit Required — `FIX_NOW`)

- **Prompt (`prompt.txt`):** `none` (no edit needed).
- **Input files (`target.zip`):** `none` (no edit needed).
- **Solution (`submission.md` only):**
  1. **Widen the Step 2 upper grading bands** in `Supplementary Questions` (items 2a and 2b) and `Step-by-Step` (Independent step 2, item 5) from:
     - `2028-H2`: `721.3 to 766.0` -> **`721.3 to 781.0`**
     - `2029-H1`: `785.7 to 834.4` -> **`785.7 to 845.0`**
     *(Rationale: admits all defensible 2-component Weibull mixture MLE routes — `k=1` `771.6 / 840.7`, pooled `k=1+k=2` `780.1 / 842.0`, hybrid `780.0 / 843.7` — plus Hybrid 2-component Truncated Normal `766.4 / 828.5`, all of which pass KS goodness-of-fit and `S_2(40)` checks and yield the identical `2028-H2` call, while keeping `>= 22.5` to `150.7` crucibles of separation from every wrong unimodal/memoryless model: MoM single-Weibull `625.4 / 679.2`, two-point power-law `647.3 / 692.6`, pooled Exponential `803.5 / 872.5`, `k=1` single-Weibull MLE `809.5 / 881.9`, pooled single-Weibull MLE `852.4 / 923.0`, `k=1` Exponential `913.0 / 995.7`.)*
  2. **Update Alternatives Box Valid Routes 4 and 5** in `submission.md` to explicitly include 2-component Inverse-Gaussian, Log-Logistic, Truncated Normal, and Weibull mixture MLEs (`k=1`: `739.8 to 771.6` in 2028-H2 and `805.9 to 840.7` in 2029-H1, reserve `1,076.8 to 1,135.1`; pooled/hybrid `k=1+k=2`: `757.1 to 780.1` in 2028-H2 and `816.9 to 843.7` in 2029-H1, reserve `1,066.1 to 1,107.6`; all `2028-H2`).
