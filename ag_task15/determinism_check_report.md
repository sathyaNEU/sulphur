# Holistic Audit v6 — Determinism Mode Report (`ag_task15`)

- **Audit date:** 2026-12-17
- **Mode:** `determinism` (Step 0, Part A, Part B + Gates A–E house supplement; no platform model runs yet)
- **Workspace manifest MD5s:**
  - `prompt.txt`: `d0c5a1badb35c13cc0bd932171683f9b`
  - `target.zip`: `2e781ca05a99f10b2ec701f0bb8dd43a`
  - `submission.md`: `5ad6ce2711f338aceed83846b91a7b30`
- **Input files verified:** 13 files under `inputs/`

---

## Executive Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; `prompt.txt` and `target.zip` require no changes)
- **Gates A–E summary:**
  - **Gate A (Solution correctness & grain):** PASS — every headline figure, gate figure, valid-route figure, and wrong-approach/shortcut figure reproduces from the shipped files (three 0.1-order display rounding differences on per-metro Supp 4 rows out of 60 per-metro values are noted for cleanup).
  - **Gate B (All decisive facts & vocabulary in shipped files):** PASS — every Charter parameter, threshold, menu price, shipping rule, launch-metro roster, buyer base, and action vocabulary term (`HOLD`, `Staged Regional Pilot`, `GO`, `STOP`, tier and merchant names) is verified directly in PDF text/tables, XLSX sheets, SQLite tables, JSON, and TSV/CSV/NDJSON inputs.
  - **Gate C (Uniquely forced, margin robust):** PASS — every defensible econometric rival across all three independent steps lands inside the stated bands and preserves `HOLD` with >2.3× safety margin to every threshold (`Gate 1` min `+CAD 4.61M` vs `>= 2.80M`; `Gate 2` `18.87%–20.89%` vs `[14.0%, 40.0%)`; `Gate 3` `+CAD 6.07M–6.71M` vs `[4.50M, 8.20M)`).
  - **Gate D (Analytical hardness, not semantics):** PASS — zero unpinned semantic forks; every call-flipping alternative is explicitly pinned out by Charter HL-FIN-2027-02 or refuted by direct empirical diagnostics on the shipped data.
  - **Gate E (Prompt unambiguous on decision, not method):** PASS — prompt pins the single committed verdict (`full national launch`, `staged regional pilot`, or `cancel`), scope (`target launch metros`), and deliverables (executive spreadsheet + per-metro CSV) while leaving statistical methods open.
- **Zero template boilerplate check (Rule 8):** PASS — `submission.md` contains plain domain reasoning throughout, with zero internal generator boilerplate (`F1`/`F2`/`F3`, closed-archive checklists, drop-one lattice, Cartesian method grid, or `0/N flips`).

---

## Audit Output Lines (Holistic Audit v6 — Step 0, Part A, Part B)

- **Step 0 (Pre-flight):** PASS. Final recommendation, supplementary answers, step-by-step solution, and alternatives box are complete with numerical values; all 13 input files belong to Hearthline Market Inc. (Charter `HL-FIN-2027-02`, historical records through `2026-12-31`, target operating year `FY2027`, 12 designated Canadian launch metros totaling `120,000` unique registered annual active buyers).
- **`correctness`:** `correct` (minor Step-by-Step rebuildability omissions and 0.1-order display rounding on 3 Supp 4 rows flagged under `FIX_NOW`)
- **`figures_checked`:** 89 (1 authorization verdict; 3 Charter gates + 4 Combine bridge figures; 9 headline metrics across Steps 1–3; 60 per-metro figures in Supp 4a–4l; 12 Step-by-Step intermediate/wrong-approach and Alternatives Box diagnostic figures)
- **`mismatches`:** `0 material` (three negligible `0.1`-order display-rounding differences in Supp 4: Edmonton net `+3,068.1` vs `3,068.04 -> 3,068.0` and Artisan `+10,630.5` vs `10,630.41 -> 10,630.4`; Hamilton Artisan `+9,895.5` vs `9,895.58 -> 9,895.6`; Halifax projected `51,597.1` / net `+4,073.0` / Artisan `+9,071.2` vs `51,597.05 / 4,072.94 / 9,071.11`; all `< 0.001%` relative difference)
- **`decision_reproduces`:** `yes` (`HOLD (Staged Regional Pilot)`: Gate 1 `+CAD 4.92M >= 2.80M` PASS, Gate 2 `19.71% in [14.0%, 40.0%)` PASS, Gate 3 `+CAD 6.40M in [4.50M, 8.20M)` PILOT CORRIDOR)
- **`determinism`:** `pinned`
- **`unpinned_forks`:** `none` (0 call-flipping or band-breaking defensible forks without a pin; see 20-row fork list and strongest-rival audit below)
- **`giveaways`:** `none` (grepped all 13 files including PDF text, XLSX XML/hidden sheets, SQLite dump, JSON, TSV, CSV, NDJSON; no file contains the recommendation answer, golden numbers `74.82 / 130.77 / 0.4285 / 19.71 / 56.25`, method labels `Slutsky / Choo-Siow / bunching / optimization-friction`, deliverable copies, or solution scripts)

---

## Part A: Independent Derivation vs Author's Answer

### 1. Deciding Figures Comparison (Derived Independently Before Comparing)

| Component / Metric | Independent Derivation (Method) | Author Value (Band) | Agreement |
|---|---|---|---|
| **Authorization Verdict** | `HOLD (Staged Regional Pilot)` (Charter HL-FIN-2027-02 gates) | `HOLD (Staged Regional Pilot)` | Exact |
| **Step 1: Active paid share** | `74.82%` (`0.748223`, DSC-Logit MLE on 64,000 sessions) | `74.82%` (`71.30%–78.26%`) | Exact |
| **Step 1: Expected annual sub fee/buyer** | `CAD 130.77` (`130.7717`, paid tiers × 12 mo, excl. Basic) | `CAD 130.77` (`124.66–136.73`) | Exact |
| **Step 1: Plus_Annual active share** | `32.78%` (`0.327846`; Basic `25.18%`, Plus_Mo `26.25%`, HH_Pro `15.79%`) | `32.78%` (`30.78%–34.77%`) | Exact |
| **Step 1: Slutsky prop. asymmetry** | `0.1225` (`0.1256 / 0.1222 / 0.1197`); DSC predicted `0.1122` | `0.1225` (`0.1256 / 0.1222 / 0.1197`); `0.1122` | Exact |
| **Step 2: Dominated-zone obs / hat** | `4,631` obs in `[88, 100)`; `10,552.7` (Trunc. LN MLE) / `10,573.1` (`[35,180)` ex `[62,112)` d6 log-poly) | `4,631` / `10,573.1` | Exact |
| **Step 2: Excess bunching `B`** | `21,199.1` (Trunc. LN MLE) / `21,137.0` (`[35,180)` ex `[62,112)` d6 log-poly) | `21,137.0` | Exact |
| **Step 2: Optimization-friction share** | `43.88%` (Trunc. LN MLE) / `43.80%` (`[35,180)` ex `[62,112)` d6 log-poly) | `43.80%` (`42.27%–45.33%`) | Exact |
| **Step 2: Marginal responder `dz`** | `CAD 32.71` (backward density integral) | `CAD 32.71` | Exact |
| **Step 2: Structural basket elasticity** | `0.4285` (exact iso-elastic notch inversion at `dz=32.705`) | `0.4285` (`0.4021–0.4544`) | Exact |
| **Step 2: Discount margin offset ratio** | `19.71%` (`19.711%`, Charter Sec. 3 formula); net margin `-CAD 12.5251` (`-12.53`) | `19.71%` (`18.46%–20.95%`); `-CAD 12.53` | Exact |
| **Step 3: 48-metro clearing elasticities** | `alpha(log u)=0.4965` (SE `0.0012`), `beta(log v)=0.4952` (SE `0.0014`), `R^2=0.9986` | `0.4965` and `0.4952` | Exact |
| **Step 3: 12-metro baseline -> projected** | `879.84k -> 936.09k` (`879,844.6 -> 936,091.2`, 48-metro match-wt annual Choo-Siow) | `879.84k -> 936.09k` | Exact |
| **Step 3: Total net incremental orders** | `+56.25k` (`+56,246.6`) | `+56.25k` (`+54.28k to +58.22k`) | Exact |
| **Step 3: Verified Artisan incremental** | `+156.45k` (`+156,454.3`) | `+156.45k` (`+150.98k to +161.93k`) | Exact |
| **Step 3: Standard Catalog displacement** | `-55.52k` (`-55,523.0`; Curated Boutique `-44.68k`) | `-55.52k` (`-57.47k to -53.58k`) | Exact |
| **Step 3: Supp 4a–4l (12 metros)** | 9/12 metros match to `0.0` orders; Edmonton/Hamilton/Halifax differ by `0.1` order (`<0.001%`) | 12 rows summing to `879.84k -> 936.09k (+56.25k)` | Agrees (0.1 rounding) |
| **Combine: Annual sub fee revenue** | `120,000 * 130.7717 = CAD 15.69M` (`15.6926M`) | `CAD 15.69M` | Exact |
| **Combine: Incremental order GM** | `56,246.6 * 58.24 = CAD 3.28M` (`3.2758M`) | `CAD 3.28M` | Exact |
| **Combine: Member discount impact** | `936,091.2 * 0.748223 * (-12.5251) = -CAD 8.77M` (`-8.7726M`) | `-CAD 8.77M` | Exact |
| **Combine: Gate 1 (Membership Net)** | `+CAD 4.92M` (`4.9200M >= 2.80M`, margin `+2.12M`) | `+CAD 4.92M` (PASS, `+2.12M`) | Exact |
| **Combine: Gate 2 (Offset Ratio)** | `19.71%` (`in [14.0%, 40.0%)`) | `19.71%` (PASS) | Exact |
| **Combine: Gate 3 (Integrated Net)** | `+CAD 6.40M` (`6.3958M in [4.50M, 8.20M)`, `+1.90M` above STOP, `1.80M` below GO) | `+CAD 6.40M` (`HOLD`, `+1.90M` / `-1.80M`) | Exact |

### 2. Verification of Every Valid Route, Wrong Approach, and Hurried Figure Claimed in `submission.md`

- **Step 1 Step-by-Step hurried figures:**
  - Full-attention Nested Logit: reproduced `26.21%`, `CAD 45.87`, `LR chi2 = 1,422.7` (exact match).
  - Full-attention MNL: reproduced `26.48%`, `LR chi2 = 1,449.0` (exact match).
  - Constant-inattention mixture: reproduced `27.02%`, `LR chi2 = 1,447.7` (exact match).
- **Step 1 Alternatives Box valid routes:**
  - Common engagement covariate on paid active utilities: reproduced `74.86%`, `CAD 130.83`, `32.80%` (exact match; inside bands, `HOLD`).
  - Probit default-consideration link: reproduced `75.11%`, `CAD 131.27` (exact match; inside bands, `HOLD`).
  - Quadratic default-price term: reproduced `75.20%` (exact match; inside bands, `HOLD`).
  - Separate 2025 vs 2026 waves: reproduced `72.46%` (2026) to `77.10%` (2025) (exact match; inside bands, `HOLD`).
- **Step 2 Step-by-Step hurried figures:**
  - Frictionless bunching (`a* = 0.0%`): reproduced `0.1259`, offset `5.65%` (exact match).
  - Linear kink elasticity (`dz / F = 32.705 / 12`): reproduced `2.7254`, offset `152.32%` (exact match).
- **Step 2 Alternatives Box valid routes (all on `[35, 180)`, excluded `[62, 112)`):**
  - Log-polynomial degrees 5, 7, 8: reproduced `0.4113` (d7) to `0.4322` (d5), offset `18.90%` to `19.89%` (exact match; inside bands, `HOLD`).
  - Counts polynomials degrees 6, 7: reproduced `0.4108` (d6) to `0.4238` (d7) (exact match; inside bands, `HOLD`).
  - Bin widths `CAD 0.50` / `CAD 2.00`: reproduced `0.4279` (`bw=0.50` and `[34,180) bw=2.00`) (inside bands, `HOLD`).
  - Wider excluded window (`[58, 114)`): reproduced `0.4221` (exact match; inside bands, `HOLD`).
  - Quadratic notch elasticity approximation (`dz^2 / (2 F z*)`): reproduced `0.4457`, offset `20.53%` (exact match; inside bands, `HOLD`).
- **Step 3 Step-by-Step hurried figures:**
  - Unconstrained multi-tier log-linear regression (separate per pair on all `log B_1..3, log M_1..3`): reproduced mean `R^2 = 0.9888`, `+258.53k` (exact match).
  - Cobb-Douglas pair-specific regression: reproduced mean `R^2 = 0.9566`, `+228.15k` (exact match).
  - Fixed-margin raking (average of fixed-buyer-total and constant-merchant-rate totals): reproduced `+203.63k` (exact match).
  - One-sided buyer logit (`log(mu_ij/u_i) ~ a_ij + b_m log(M_j) + b_b log(B_i)`): reproduced `+65.11k` total, `+328.34k` Artisan, `-149.38k` Standard (exact match).
- **Step 3 Alternatives Box valid routes:**
  - Unweighted metro mean: `+56.23k`; metro median: `+56.18k`; monthly pooled unweighted: `+56.05k`; 12-cycle monthly replay (monthly mw): `+56.26k`; H1 vs H2 monthly unweighted: `+55.99k` to `+56.11k`; 12-launch-metro-only (annual mw): `+56.11k` (author `+56.09k`). All reproduce within 0.02k and preserve `HOLD`.
- **Combine & Alternatives Box wrong-approach gate figures:**
  - Only Step 1 naive (Nested Logit): Gate 1 `+CAD 0.43M`, Gate 3 `+CAD 1.91M` (`STOP`) — exact match.
  - Only Step 2 frictionless: Gate 2 `5.65%` (`STOP`) — exact match.
  - Only Step 3 naive (unconstrained log-linear): Gate 3 `+CAD 16.28M` (`GO`) — exact match.
  - Wrong Approach 1 (`Nested Logit + Frictionless + Unconstrained log-linear`): Gate 1 `-CAD 0.89M` (FAIL), Gate 2 `5.65%` (FAIL), Gate 3 `+CAD 12.37M` (`STOP` on Gates 1 & 2) — exact match.
  - Wrong Approach 2 (`Raw empirical near FY27 [±20% box: 30.10%, CAD 52.65 vs author 30.11%, CAD 52.69] + Direct right-mirror w=12 [1.1502, 56.18%] + Constant match-rate scaling [+407.25k]`): Gate 1 `+CAD 1.67M` (FAIL), Gate 2 `56.18%` (FAIL), Gate 3 `+CAD 23.59M` (`STOP` on Gates 1 & 2) — exact match.

---

## Part B: Determinism, Pinning Audit, Strongest Rivals, and Fork List

### 1. Pinning-List Conventions Check

| Pinning-List Convention | Pin Location & Quoted / Verified Basis | Status |
|---|---|---|
| **FY2027 active-choice checkout scope (no pre-selected Basic) & four-tier menu prices** | Charter HL-FIN-2027-02 Sec. 2: *"no tier is pre-selected at checkout and 100% of returning active accounts make an active selection among all four tiers at the FY2027 monthly-equivalent menu schedule: Basic at CAD 8.00 ... Plus Monthly at CAD 12.00 ... Plus Annual at CAD 14.00 ... (billed CAD 168.00 annually), and Household Pro at CAD 20.00 ... (billed CAD 240.00 annually). Annual subscription fee revenue per active buyer counts the three paid membership tiers ... excluding Basic per-period checkout fees."* Confirmed identically in `fy2027_relaunch_parameters.xlsx` (`Plan_Pricing_FY27`) and `checkout_experiment_waves_2025_2026.json` (`default_preselected_tier: "Basic"`). | **STATED & PINNED** |
| **FY2026 non-member flat shipping schedule on tax-exclusive subtotals & constant-elasticity 15% discount formula** | Charter Sec. 3 & `fulfillment_cost_schedule.db` (`shipping_tariff_history`, `SHP-2026-NM`): flat CAD 12.00 strictly below CAD 100.00 tax-exclusive pre-shipping subtotal, CAD 0.00 at/above CAD 100.00; taxes separate; empirical check confirms 100% compliance (`75,218` below 100 at `12.0`, `44,782` at/above 100 at `0.0`, including all 9 rows at exact `100.00`). Charter Sec. 3 & `Charter_Hurdles` fix baseline organic order value at `CAD 104.00`, pre-discount GM at `56.0%`, discount at `15.0%`, and give exact closed-form formulas for net margin change and Gate 2 offset ratio. | **STATED & PINNED** |
| **12 Canadian launch metros, 120,000 registered annual buyers, and 2.75x Verified Artisan multiplier** | Charter Sec. 1 & 4, `fy2027_relaunch_parameters.xlsx` (`Target_Launch_Metros`, `Charter_Hurdles`), and `metro_directory_2026.tsv` (`fy2027_launch_metro == YES`) agree identically on the exact 12 Canadian metros, exact sum `120,000` registered annual active buyers, and `2.75x` (`+175.0%`) Verified Artisan multiplier holding Curated Boutique, Standard Catalog, and buyer pools at FY2026 baseline levels. | **STATED & PINNED** |
| **Board Charter fixed costs, gate accounting definitions, threshold inclusivity, and GO/HOLD/STOP rule** | Charter Sec. 1 table & `Charter_Hurdles`: computed on unrounded intermediates with no multi-year discounting; Gate 1 fixed cost `CAD 2.00M`, PASS `>= 2.80M`; Gate 2 PASS `[14.0%, 40.0%)`; Gate 3 fixed cost `CAD 3.80M`, GO `>= 8.20M`, HOLD `[4.50M, 8.20M)`, STOP `< 4.50M` (or Gate 1/2 FAIL). | **STATED & PINNED** |
| **Exclusion of corporate overhead outside Charter line items** | Charter Sec. 4: *"Base corporate overhead outside these defined relaunch revenue, merchandise margin, and fixed-cost lines is excluded from the authorization gates."* Rules out incorporating the 4 non-causal operational/overhead files (`warehouse_packaging_costs_2026.csv` CAD 3.04M, `customer_care_ticket_summary_2026.tsv`, `email_newsletter_campaigns_2026.json`, `mobile_app_crash_metrics_2026.csv`). | **STATED & PINNED** |

### 2. Comprehensive 20-Row Fork List & Strongest-Rival Audit (All Run in Code)

| # | Fork / Rival Specification | Source | Key Step Figure(s) | Leaves Band? | Gate 1 / Gate 2 / Gate 3 | Call | Pin / Empirical Refutation |
|---|---|---|---|---|---|---|---|
| 1 | **Strongest Rival S1a:** Mixed Logit (random price slope, GH-15) + DSC | Strongest rival | `74.88%`, `CAD 130.87`, `32.81%` (`sig=0.017`, LR `+0.12`) | No | `+4.93M / 19.71% / +6.40M` | `HOLD` | Admitted by band; preserves HOLD |
| 2 | **Strongest Rival S1b:** DSC + Nested Logit active choice (`lam=1.124`) | Strongest rival | `76.92%`, `CAD 134.43`, `33.70%` (LR `+1.16`) | No | `+5.11M / 19.71% / +6.59M` | `HOLD` | Admitted by band; preserves HOLD |
| 3 | **Strongest Rival S1c:** Nonparametric cubic spline `mu(p0)` + DSC | Strongest rival | `75.21%`, `CAD 131.45`, `32.95%` (LR `+4.34`, p=0.50) | No | `+4.96M / 19.71% / +6.43M` | `HOLD` | Admitted by band; preserves HOLD |
| 4 | **S1d:** DSC + all covariates (channel, tier, tenure, orders, eng) in U & mu | Choice point | `74.63%`, `CAD 130.42`, `32.67%` | No | `+4.90M / 19.71% / +6.38M` | `HOLD` | Admitted by band; preserves HOLD |
| 5 | **S1e:** DSC + Cloglog link / DSC + tier-specific price slopes / DSC + `mu(all prices)` | Choice point | `71.60%–74.35%`, `CAD 125.15–129.88` (`mu` paid-price LR `0.34`, p=0.95) | No | `+4.62M–4.88M / 19.71% / +6.10M–6.35M` | `HOLD` | Admitted by band; preserves HOLD |
| 6 | **S1f:** DSC + log-price active utility (`log p_k`) | Model family | `91.78%`, `CAD 161.75`, `40.49%` | Yes (S1) | `+6.65M / 19.71% / +8.13M` | `HOLD` | **Data-refuted:** Vuong `z = +10.62` (`NLL` worse by `212.55` on equal df); still `HOLD` |
| 7 | **S1g:** Alternative-Specific Consideration (ASC, independent `phi_j(p_j)`) | Rival model | `31.30%`, `CAD 54.98`, `13.40%` | Yes (S1) | `+0.93M / 19.71% / +2.41M` | `STOP` | **Data-refuted:** `NLL` worse by `444.06` (`LR=888.1` vs DSC) & paid-paid Slutsky symmetry holds (`|z|<=0.51`) |
| 8 | **S1h:** Full-attention Nested Logit / MNL / Const-inattention mix | Box wrong / notes | `26.21%–27.02%`, `CAD 45.87–47.29` | Yes (S1) | `+0.43M–0.51M / 19.71% / +1.91M–1.98M` | `STOP` | **Data-refuted:** Slutsky asymmetry `0.1225` (`LR chi2 = 1,422.7–1,449.0`) |
| 9 | **S1i:** Include Basic `CAD 8/mo` (`CAD 96/yr`) in paid subscription revenue | Pinning fork | `Sub rev +CAD 2.90M` | Yes (G1/G3) | `+7.82M / 19.71% / +9.30M` | `GO` | **Stated pin:** Charter Sec. 2 & `Plan_Pricing_FY27` (`Basic annual_fee = 0`, `included = No`) |
| 10 | **Strongest Rival S2a:** Exact Truncated LogNormal MLE counterfactual | Strongest rival | `a*=43.88%–43.90%`, `eps=0.4285–0.4303`, `off=19.71%–19.80%` (`c2/df=1.25`) | No | `+4.92M / 19.72% / +6.40M` | `HOLD` | Admitted by band; dead-center match |
| 11 | **Strongest Rival S2b:** Cubic B-spline log-density on `[15, 255)` | Strongest rival | `a*=43.14%–43.15%`, `eps=0.4195–0.4237`, `off=19.29%–19.49%` (`c2/df=1.26`) | No | `+4.87M / 19.29% / +6.35M` | `HOLD` | Admitted by band; preserves HOLD |
| 12 | **S2c:** Poisson GLM (`z` d6 & `log z` d2/d4/d6) on full clean `[12, 259)` | Fit range / family | `a*=43.73%–45.16%`, `eps=0.4288–0.4531`, `off=19.73%–20.89%` (`c2/df=1.23–2.04`) | No | `+4.92M–5.05M / 19.73%–20.89% / +6.40M–6.53M` | `HOLD` | Admitted by band; preserves HOLD |
| 13 | **S2d:** Post-tax dominated zone (`100 - 12/(1+tau_p)` by province) & 6 launch provinces only | Scope / tax boundary | Post-tax: `44.19% / 0.4346 / 20.00%`; 6 provs: `43.82% / 0.4281 / 19.69%` | No | `+4.95M / 20.00% / +6.43M` | `HOLD` | Admitted by band; Charter Sec. 3 also states tax-exclusive threshold |
| 14 | **S2e:** Unweighted OLS log-poly d6 on `[12, 260]` incl. 180 top-coded `z=260` orders | Data anomaly | `a*=49.14%`, `eps=0.5747`, `off=26.76%` (`c2/df=27.65`) | Yes (S2) | `+5.69M / 26.76% / +7.17M` | `HOLD` | **Data-refuted:** `180`-order top-code spike at `z=260.00` creates `chi2/df=27.65` misfit (even `[12,259)` unweighted OLS has `c2_loc=7.02`); still `HOLD` |
| 15 | **S2f:** Parametric Truncated Gamma (`c2=18.0`) / Weibull (`c2=71.8`) | Rival distribution | Gamma: `0.2262 / 10.23%`; Weibull: `0.1899 / 8.57%` | Yes (S2) | `+3.89M / 10.23% / +5.37M` | `STOP` | **Data-refuted:** Outside-window `chi2/df = 18.01` & `71.81` vs `1.08–1.25` for log-poly / LN / B-spline (`delta chi2 > 3,000`) |
| 16 | **S2g:** Empirical non-member AOV (`CAD 78.90`) or SQLite category GM (`55.33%`) | Pinning fork | AOV: `G1 +7.04M, G3 +7.72M`; DB GM: `G2 19.39%, G3 +6.32M` | No (call) | `+7.04M / 19.71% / +7.72M` (AOV); `+4.88M / 19.39% / +6.32M` (GM) | `HOLD` | **Stated pin:** Charter Sec. 3 & `Charter_Hurdles` fix `CAD 104.00` & `56.0%`; both still `HOLD` |
| 17 | **Strongest Rival S3a:** Poisson MLE, NLLS, & Nested Choo-Siow (`lam=1.038`), Free-`(alpha,beta)` equil | Strongest rival | Net `+56.00k` to `+56.29k`, Art `+154.92k` to `+156.51k`, Std `-55.53k` to `-55.00k` | No | `+4.92M / 19.71% / +6.38M–6.40M` | `HOLD` | Admitted by band; preserves HOLD |
| 18 | **S3b:** Metro-specific 12 kappas / XLSX `12*baseline_monthly_buyer_slots` / vs observed baseline | Choice point | MS: `+56.21k`; XLSX slots: `+55.22k`; vs obs base: `+56.00k` | No (agg) | `+4.92M–4.96M / 19.71% / +6.38M–6.39M` | `HOLD` | Admitted by agg bands (note Kitchener `-3.88%` under MS -> add Supp 4 band in `FIX_NOW`) |
| 19 | **S3c:** All 24 Canadian metros (`339,270` buyers, `+318.47k` net) | Population fork | `+318.47k` net | Yes (S3/G) | `+20.68M / 19.71% / +37.43M` | `GO` | **Stated pin:** Prompt ("target launch metros"), Charter Sec. 1 (`12 metros / 120,000 buyers`), `Target_Launch_Metros`, `metro_directory` (`YES`) |
| 20 | **Combine:** Include `warehouse_packaging_costs_2026.csv` (`CAD 3.04M`) overhead; OR apply discount to FY26 base orders (`879.8k`) | Pinning fork | Overhead: `G1 +1.88M, G3 +3.36M`; FY26 base orders: `G1 +5.45M, G3 +6.92M` | Yes (overhead) | Overhead: `STOP`; FY26 base: `HOLD` | `STOP` / `HOLD` | **Stated pins:** Charter Sec. 4 explicitly excludes corporate overhead; Charter Sec. 1 & 3 explicitly specify *"projected FY2027 member matched orders"* |

### 3. Prompt-Instruction Replay, Population as Named, Margin, Data Anomalies & Reproducibility

- **Prompt-instruction replay (Part B step 6):** Every sentence in `prompt.txt` is obeyed literally by the author's solution (verdict from Charter HL-FIN-2027-02, executive spreadsheet opening on verdict alongside the 3 independent steps across the target launch metros, and 12-row CSV comparing baseline and projected FY2027 matched orders by target metro). Zero departures.
- **Population as named (Rule 4):** Pricing the literally named population ("target launch metros", confirmed identically as the 12 designated Canadian metros / 120,000 registered annual buyers in Charter Sec. 1, `Target_Launch_Metros`, and `metro_directory_2026.tsv`) yields `HOLD` (`+CAD 4.92M / 19.71% / +CAD 6.40M`), identical to the golden.
- **Margin robustness (Part B step 7):** Across worst-case and best-case combinations of all valid routes across Steps 1–3, Gate 1 ranges `+CAD 4.61M to +CAD 5.22M` (`>= 2.80M`, safety gap `3.0×` spread), Gate 2 ranges `18.87% to 20.89%` (`[14.0%, 40.0%)`, safety gap `2.4×` spread), and Gate 3 ranges `+CAD 6.07M to +CAD 6.71M` (`[4.50M, 8.20M)`, safety gap `2.3×` spread to GO and `2.5×` spread to STOP). Zero variants cross any threshold.
- **Reproducibility / Seeds (Part B step 9):** All three primary estimators are strictly deterministic (convex/well-conditioned BFGS MLE, linear OLS + Brent root-finding, contraction-mapping IPFP). Multi-start verification of Step 1 DSC-Logit across three distinct random initializations (`seeds 42, 101, 2027`) converges identically to `74.8223% / CAD 130.7717 / 32.7846% / NLL 59,125.1303`.
- **Data anomalies (Part B step 10):**
  - Currency prefixes on mobile channels in `checkout_plan_menu_experiments_2025_2026.csv` (`CAD ` on iOS, `$` on Android, bare decimals on web) — cleanly normalized; zero nulls/duplicates.
  - Exact boundary rows in `nonmember_checkout_baskets_2026.csv`: `5` rows at `88.00` (shipping `12.0`), `9` rows at `100.00` (shipping `0.0`); `[88, 100)` vs `(88, 100)` moves `a*` by only `0.05pp` (`43.80% -> 43.75%`).
  - Top-coding at `CAD 260.00` (`180` orders stacked at `260.00` vs ~5/bin adjacent): any well-fitting counterfactual density (core support window `[35, 180)` / `[30, 200)` / `[25, 220)`, or full-range clean `[12, 259)` Poisson GLM / `log(z)` polynomial / Truncated Lognormal MLE / Cubic B-spline) lands inside all Step 2 bands.

---

## Fix

- **Where:** `solution` (`submission.md` only; `prompt.txt`: **none**, `input_files`: **none**)
- **Exact changes (`FIX_NOW` — answer-block rebuildability & precision edits):**
  1. **`Step-by-step solution -> Independent step 2, sub-step 2` (Rule 6 rebuildability):** State the exact fitting support window, excluded response window, and mass-conservation rule so `21,137.0` and `10,573.1` rebuild verbatim without guessing: change *"Constructed CAD 1.00 merchandise-subtotal bins and fitted a mass-conserving degree-6 log-polynomial counterfactual density outside the excluded shipping-threshold response window, recovering 21,137.0 excess bunching orders above CAD 100.00."* to *"Constructed CAD 1.00 merchandise-subtotal bins across the core fitting support CAD 35.00 to CAD 180.00 (excluding sparse tails and the 180 top-coded CAD 260.00 orders) and fitted a degree-6 log-polynomial counterfactual density outside the excluded response window CAD 62.00 to CAD 112.00, rescaling counterfactual counts inside CAD 62.00 to CAD 112.00 to conserve observed window mass, recovering 21,137.0 excess bunching orders above CAD 100.00."*
  2. **`Step-by-step solution -> Independent step 1, sub-step 3` (Rule 6 clarity):** Specify *"logistic consideration link in default price `p_0` and linear-price active multinomial logit utilities"* so the MLE specification rebuilds unambiguously from the text alone.
  3. **`Answers to the supplementary questions -> 4` (Band & 0.1-order rounding):** Add one clarifying parenthetical noting that Supp 4 reports model-fitted Choo-Siow equilibrium baselines (`879.84k` total, within `±0.6%` of observed FY2026 integer matched orders per metro) with an acceptable per-metro tolerance band of `±1%` on baseline/projected orders and `±4%` on net incremental orders (admitting metro-specific $\Phi_{ij,m}$ calibration and 12-cycle monthly replay across all 12 metros, including Kitchener at `-3.88%`), and align the three 0.1-order rounding entries under exact pair-match-weighted annual pooling (`Edmonton: +3,068.0 net, +10,630.4 Artisan`; `Hamilton: +9,895.6 Artisan`; `Halifax: 51,597.0 projected, +4,072.9 net, +9,071.1 Artisan`).
