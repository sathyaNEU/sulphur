# Determinism Audit Report — `ag_task15` (Pass 2, Holistic Audit v6 — `determinism` mode)

- **Audit date:** 2026-12-17
- **Workspace:** `/tmp/holistic-ag_task15-determinism-zwqx7n0n` (isolated; 13 input files)
- **Manifest MD5s:**
  - `prompt.txt`: `d0c5a1badb35c13cc0bd932171683f9b`
  - `target.zip`: `37aafd0636f81d8282fea271cdc27d03`
  - `submission.md`: `3bcd08ee3b6835638f4e25c7835252fa`
- **Audit scope:** Step 0, Part A, Part B of Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`), supplemented by Gates A–E of `guidelines/determinism_judge_system_prompt.md`. Difficulty pricing (Parts C–D / Gates F–H) excluded before platform runs.

---

## Summary Verdict & Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `pass`
- **figures_checked:** 116 (1 main verdict, 9 headline supplementary metrics + bands across Supp 1–3, 60 per-metro equilibrium figures across Supp 4a–4l, 10 Combine P&L/gate figures, 18 Step-by-Step hurried/diagnostic claims, and 18 Alternatives-box valid-route and wrong-approach figures — all derived independently in code from raw inputs before comparing)
- **mismatches:** `0` deciding or graded-figure mismatches (one non-blocking minor note on an Alternatives-box parenthetical upper bound for CAD 2.00 binning: `0.4277–0.4313` vs author `0.4324`, all deep inside `[0.4021, 0.4544]`, plus `"all nine"` wording for 8 listed Step 3 variants and `"four unlabelled non-causal corporate overhead exports"` phrasing in Combine; see Optional Polish Notes below)
- **decision_reproduces:** `yes` — `HOLD (Staged Regional Pilot)`
- **determinism:** `pinned` (Gates A–E all PASS)
- **unpinned_forks:** `none` (0 of 18 tested forks/rivals move a graded figure outside its band without a quoted Charter/data pin or standard-practice refutation, and 0 of 18 defensible variants flip `HOLD`)
- **giveaways:** `none`

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `Final recommendation`, `Supplementary questions` (1–4 including all 12 per-metro values and explicit bands), `Step-by-step solution` (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternatives the author considered and ruled out` (4 valid route groups + 2 tempting wrong approaches) are all populated with explicit computed figures.
2. **Inputs belong to this task:** PASS. All 13 input files belong to Hearthline Market Inc. (Charter `HL-FIN-2027-02`, as-of `2026-12-31`, FY2027 Hearthline Plus relaunch across 12 designated Canadian launch metros). All timestamps and report dates lie within `2025-01-04` to `2026-12-29` (`<= 2026-12-31`).

---

## Part A: Solution Correctness & Gate A (Derive, Then Compare)

All three independent analytical pillars and the Combine gate equations were coded and solved from the raw files in `inputs/` before comparing against `submission.md`.

### A1. Headline & Gate Figures (Independent Derivation vs. Author)

| Item | Independent Derivation | Author Value | Author Band | Status |
|---|---|---|---|---|
| **Main Verdict** | `HOLD (Staged Regional Pilot)` | `HOLD (Staged Regional Pilot)` | — | **AGREE** |
| **Supp 1a:** Active-choice paid share | `74.8223%` | `74.82%` | `71.30% – 78.26%` | **AGREE** |
| **Supp 1b:** Expected annual fee rev / buyer | `CAD 130.77` (`130.7654`) | `CAD 130.77` | `CAD 124.66 – 136.73` | **AGREE** |
| **Supp 1c:** `Plus_Annual` active share | `32.7847%` | `32.78%` | `30.78% – 34.77%` | **AGREE** |
| Step 1 other active shares (`Basic` / `Plus_Monthly` / `Household_Pro`) | `25.18% / 26.25% / 15.79%` | `25.18% / 26.25% / 15.79%` | — | **AGREE** |
| **Supp 2a:** Optimization-friction share `[88, 100)` | `43.80%` (`4,631 / 10,573.1`) | `43.80%` | `42.27% – 45.33%` | **AGREE** |
| **Supp 2b:** Structural basket price elasticity | `0.4285` (`0.42854`, `dz = 32.71`) | `0.4285` | `0.4021 – 0.4544` | **AGREE** |
| **Supp 2c / Gate 2:** Member-discount offset ratio | `19.71%` (`19.7112%`, `dm = -CAD 12.53`) | `19.71%` | `18.46% – 20.95%` | **AGREE** |
| **Supp 3a:** 12-metro net incremental matched orders | `+56.25k` (`+56,246.8`) | `+56.25k` | `+54.28k – +58.22k` | **AGREE** |
| **Supp 3b:** Verified Artisan incremental orders | `+156.45k` (`+156,454.3`) | `+156.45k` | `+150.98k – +161.93k` | **AGREE** |
| **Supp 3c:** Standard Catalog net displacement | `-55.52k` (`-55,523.0`) | `-55.52k` | `-57.47k – -53.58k` | **AGREE** |
| Step 3 total baseline -> projected matched orders | `879.84k -> 936.09k` (`879,844.5 -> 936,091.3`) | `879.84k -> 936.09k` | — | **AGREE** |
| **Combine:** Annual subscription fee revenue (120k buyers) | `CAD 15.69M` (`15.6925M`) | `CAD 15.69M` | — | **AGREE** |
| **Combine:** Incremental matched-order GM (`CAD 58.24`) | `CAD 3.28M` (`3.2758M`) | `CAD 3.28M` | — | **AGREE** |
| **Combine:** Member 15%-discount net margin impact | `-CAD 8.77M` (`-8.7726M`) | `-CAD 8.77M` | — | **AGREE** |
| **Gate 1:** Membership Net Contribution (floor `>= 2.80M`) | `+CAD 4.92M` (`4.9199M`, `+2.12M` margin) | `+CAD 4.92M` (PASS) | — | **AGREE** |
| **Gate 2:** Discount Offset Ratio (band `[14.0%, 40.0%)`) | `19.71%` | `19.71%` (PASS) | — | **AGREE** |
| **Gate 3:** Integrated Program Net Contribution (`[4.50M, 8.20M)` HOLD) | `+CAD 6.40M` (`6.3957M`, `+1.90M` above STOP / `1.80M` below GO) | `+CAD 6.40M` (HOLD) | — | **AGREE** |

### A2. Supplementary Question 4 (12-Metro Equilibrium Table) Verification

Every single one of the 12 metros in Supp 4a–4l reproduces to `0.1` orders (`max |derived - author| = 0.0`–`0.1` rounding):

| Metro | Observed FY26 | Derived Model Base -> Proj | Author Base -> Proj | Derived Net / Art / Std | Author Net / Art / Std | Obs vs Model Base | Status |
|---|---|---|---|---|---|---|---|
| Toronto (ON) | 127,563 | 127,928.9 -> 136,095.5 | 127,928.9 -> 136,095.5 | +8,166.6 / +23,319.7 / -9,083.1 | +8,166.6 / +23,319.7 / -9,083.1 | -0.29% | **AGREE** |
| Montreal (QC) | 108,071 | 108,262.6 -> 115,805.3 | 108,262.6 -> 115,805.3 | +7,542.7 / +20,609.7 / -7,312.2 | +7,542.7 / +20,609.7 / -7,312.2 | -0.18% | **AGREE** |
| Vancouver (BC) | 107,176 | 106,572.4 -> 120,685.0 | 106,572.4 -> 120,685.0 | +14,112.6 / +23,993.2 / -5,823.5 | +14,112.6 / +23,993.2 / -5,823.5 | +0.57% | **AGREE** |
| Calgary (AB) | 80,817 | 80,680.4 -> 83,336.4 | 80,680.4 -> 83,336.4 | +2,656.0 / +12,373.9 / -5,809.0 | +2,656.0 / +12,373.9 / -5,809.0 | +0.17% | **AGREE** |
| Ottawa (ON) | 75,308 | 75,360.0 -> 79,619.7 | 75,360.0 -> 79,619.7 | +4,259.7 / +13,563.8 / -5,011.9 | +4,259.7 / +13,563.8 / -5,011.9 | -0.07% | **AGREE** |
| Edmonton (AB) | 66,636 | 66,592.3 -> 69,660.3 | 66,592.3 -> 69,660.3 | +3,068.0 / +10,630.4 / -4,053.1 | +3,068.0 / +10,630.4 / -4,053.1 | +0.07% | **AGREE** |
| Winnipeg (MB) | 62,810 | 62,744.9 -> 65,220.4 | 62,744.9 -> 65,220.4 | +2,475.5 / +9,994.3 / -4,295.8 | +2,475.5 / +9,994.3 / -4,295.8 | +0.10% | **AGREE** |
| Quebec City (QC) | 60,276 | 60,482.7 -> 64,051.4 | 60,482.7 -> 64,051.4 | +3,568.7 / +10,704.6 / -3,749.8 | +3,568.7 / +10,704.6 / -3,749.8 | -0.34% | **AGREE** |
| Hamilton (ON) | 60,254 | 60,325.2 -> 63,768.1 | 60,325.2 -> 63,768.1 | +3,442.9 / +9,895.6 / -2,685.1 | +3,442.9 / +9,895.6 / -2,685.1 | -0.12% | **AGREE** |
| Kitchener (ON) | 53,077 | 52,934.3 -> 54,096.7 | 52,934.3 -> 54,096.7 | +1,162.5 / +7,533.4 / -3,560.4 | +1,162.5 / +7,533.4 / -3,560.4 | +0.27% | **AGREE** |
| Halifax (NS) | 47,659 | 47,524.1 -> 51,597.0 | 47,524.1 -> 51,597.0 | +4,072.9 / +9,071.1 / -2,414.5 | +4,072.9 / +9,071.1 / -2,414.5 | +0.28% | **AGREE** |
| Victoria (BC) | 30,442 | 30,436.8 -> 32,155.4 | 30,436.8 -> 32,155.4 | +1,718.6 / +4,764.6 / -1,724.6 | +1,718.6 / +4,764.6 / -1,724.6 | +0.02% | **AGREE** |

- **Per-metro band audit (`±1%` base/proj, `±4%` net incremental):** Every valid Choo-Siow variant lands inside every single metro's band — including Monthly 12-cycle replay (max base diff `0.13%`, proj `0.07%`, net `+0.93%`), Unweighted metro mean (`0.02% / 0.02% / -0.11%`), Metro median (`0.03% / 0.02% / -0.20%`), CA12-only (`0.08% / 0.06% / -0.51%`), Observed baseline + pooled net (`0.57% / 0.50% / 0.00%`), AND Metro-specific exact $\Phi_{ij,m}$ matching observed FY2026 integers exactly (max base diff `0.57%`, proj `0.35%`, max net diff `-3.88%` at Kitchener).

### A3. Verification of Every Hurried Figure, Diagnostic, & Alternatives-Box Route

Every hurried/shortcut claim in `Step-by-step` and `Alternatives` was independently recomputed in code:

- **Step 1 diagnostics & hurried models:**
  - Observed proportional default Slutsky cross-price asymmetry $( \partial P_j / \partial p_0 - \partial P_0 / \partial p_j ) / P_j$: `0.1256` (`Plus_Monthly`), `0.1222` (`Plus_Annual`), `0.1197` (`Household_Pro`), mean `0.1225`; Base DSC predicted `0.1122` — **EXACT**.
  - Paid-plan pairwise Slutsky differences $(\partial P_j/\partial p_k - \partial P_k/\partial p_j)$ are virtually zero (`+0.00038`, `-0.00017`, `+0.00008`), independently confirming symmetric active RUM among paid tiers.
  - Standard Nested Logit: `26.21%` paid share, `CAD 45.87` fee revenue, LR $\chi^2 = 1,422.7$ (`2*(59836.50 - 59125.13) = 1422.73`) — **EXACT**.
  - Standard MNL: `26.48%` paid share, LR $\chi^2 = 1,449.0$ (`1448.98`) — **EXACT**.
  - Constant-inattention mixture: `27.02%` active paid share, LR $\chi^2 = 1,447.7$ (`1447.65`) — **EXACT**.
  - Raw empirical paid share near FY2027 prices: within `±20%` relative price box (`n = 4,170`) gives `30.10%` paid share, `CAD 52.65` fee revenue (author `30.11%`, `CAD 52.69`, `L2<=3.5` gives `30.32% / 52.97`, `|p0-8|<=1.0` gives `29.94% / 51.83`) — **REPRODUCES**.
  - Valid routes in Alternatives box: `+engagement` in active U (`74.86%`, `CAD 130.83`, `32.80%`), Probit link (`75.11%`, `CAD 131.27`), Quadratic `p_0` (`75.20%`), 2025 vs 2026 wave calibration (`77.10%` vs `72.46%`) — **ALL EXACT**.
- **Step 2 diagnostics & hurried models:**
  - Counterfactual excess bunching above CAD 100 (`[100, 112)`): `21,137.0`; dominated zone `[88, 100)`: `4,631` observed vs `10,573.1` counterfactual (`43.80%`); marginal responder width `dz = CAD 32.71`; net margin change `-CAD 12.53` — **ALL EXACT**.
  - Frictionless bunching (`a* = 0%`): `dz = 21.18`, `eps = 0.1259`, offset `5.65%` — **EXACT**.
  - Linear kink elasticity (`dz / dT = 32.705 / 12`): `eps = 2.7254`, offset `152.32%` — **EXACT**.
  - Direct right-tail mirror (`c[100,112) - c[112,124) = 23,324`, `h = 443.92`, `dz = 52.54`, quadratic `dz^2 / 2400`): `eps = 1.1502`, offset `56.18%` — **EXACT**.
  - Valid routes in Alternatives box: log-poly deg 5/7/8 (`0.4322 / 0.4113 / 0.4248`, offset `18.90%–19.89%`), count-poly deg 6/7 (`0.4108 / 0.4238`), wider window `[58, 114]` (`0.4221`), reduced-form quadratic (`0.4457`, `20.53%`), bin width `CAD 0.50` (`0.4279`) — **ALL EXACT**. For `CAD 2.00` binning, aligned edges `[34,180]`/`[36,180]` give `0.4277–0.4279` and `[35,180]`-filtered `floor(z/2)*2` gives `0.4313` (vs author `0.4324`, delta `0.0011`, well within `[0.4021, 0.4544]`).
- **Step 3 diagnostics & hurried models:**
  - 48-metro annual panel bilateral clearing test: $\beta_B = 0.4965$, $\beta_M = 0.4952$, $R^2 = 0.9986$ — **EXACT**.
  - Unconstrained multi-tier log-linear regressions (9 cell regressions on all 6 log-pools): mean cell $R^2 = 0.9888$, projected `+258.53k` net orders, violates buyer-pool capacity in **12 of 12** target launch metros — **EXACT**.
  - Cell-specific Cobb-Douglas regressions: mean cell $R^2 = 0.9566$, `+228.15k` net orders — **EXACT**.
  - Fixed-margin raking (arithmetic-mean margin scaling): `+203.63k` net orders (`0.5 * 407.25k`) — **EXACT**.
  - One-sided buyer logit (`ln(mu_ij/mu_i0)` regressed on `ln(M_j), ln(B_i)`): `+65.11k` net, `+328.34k` Artisan, `-149.38k` Standard — **EXACT**.
  - Constant historical match-rate scaling (`1.75 * obs_Artisan`): `+407.25k` — **EXACT**.
  - Valid routes in Alternatives box: Unweighted metro mean (`+56.23k`), Metro median (`+56.18k`), Monthly pooled unweighted (`+56.05k`), Month-by-month 12-cycle replay (`+56.26k`), H1 vs H2 monthly unweighted (`+56.11k` vs `+55.99k`), 12-launch-metro-only unweighted (`+56.09k`) — **ALL EXACT**.
- **Combine single-miss & wrong-approach gates:**
  - Missing Step 1 (Nested Logit): Gate 1 `+CAD 0.43M`, Gate 3 `+CAD 1.91M` (`STOP`) — **EXACT**.
  - Missing Step 2 (Frictionless): Gate 2 `5.65%` (`STOP`) — **EXACT**.
  - Missing Step 3 (Multi-tier `+258.53k`): Gate 3 `+CAD 16.28M` (false `GO`) — **EXACT**.
  - Wrong Approach 1 (`NL + FL + MT`): Gate 1 `-CAD 0.89M`, Gate 2 `5.65%`, Gate 3 `+CAD 12.37M` (`STOP`) — **EXACT**.
  - Wrong Approach 2 (`Raw + Mir + CR`): Gate 1 `+CAD 1.67M`, Gate 2 `56.18%`, Gate 3 `+CAD 23.59M` (`STOP`) — **EXACT**.
  - Valid-variant gate bounds (full 540-combination Cartesian grid including 2025/2026 wave splits): Gate 1 min `CAD 4.61M`, Gate 2 `18.87%–20.53%`, Gate 3 `CAD 6.07M–6.70M` (author `4.61M`, `18.87%–20.53%`, `6.07M–6.69M`), **540/540 HOLD** — **EXACT**.

### A4. Rebuildability Audit (Steps 1, 2, 3, and Combine)

Every step rebuilds cleanly on its own from the Step-by-Step prose without hidden rules:
- **Step 1** specifies the dataset (`64,000` sessions), currency-string normalization, the Slutsky asymmetry diagnostic, the exact DSC specification (logistic link in default price `p_0` paired with linear-price active MNL), and 100% active evaluation at the FY2027 menu (`8 / 12 / 14 / 20` CAD monthly-equivalent; `144 / 168 / 240` CAD annual paid fees).
- **Step 2** specifies the dataset (`120,000` transactions), CAD 1.00 bins on `[35, 180]`, degree-6 log-polynomial fitted outside `[62, 112]` with mass-conserving rescaling inside `[62, 112]`, dominated-zone friction ratio on `[88, 100)`, friction-adjusted marginal responder width `dz`, exact iso-elastic notch indifference inversion, and the Charter Section 3 constant-elasticity discount identity.
- **Step 3** specifies the exact 3-file join (`5,184` matches, `576` participant rosters, `48` metros via `metro_directory_2026.tsv`), bilateral outside-option pooling, match-weighted 3×3 surplus estimation across all 48 metros, and two-sided Choo-Siow fixed-point solving for the 12 target Canadian metros at baseline and `2.75x` Artisan capacity.
- **Combine** specifies unrounded intermediate assembly into Gates 1–3 with all Charter fixed costs and hurdle comparisons.

---

## Part B: Determinism, Pinning Conventions & Gates B–E

### B1. Pinning-List Conventions Audit

1. **FY2027 active-choice checkout scope without pre-selected Basic default & four-tier menu prices:** **STATED** in `hearthline_fy2027_relaunch_charter.pdf` Section 2 (*"no tier is pre-selected at checkout and 100% of returning active accounts make an active selection among all four tiers at the FY2027 monthly-equivalent menu schedule: Basic at CAD 8.00 ... Plus Monthly at CAD 12.00 ... Plus Annual at CAD 14.00 ... Household Pro at CAD 20.00"*; *"excluding Basic per-period checkout fees"*), `fy2027_relaunch_parameters.xlsx` (`Plan_Pricing_FY27`: `Basic` `annual_subscription_fee_cad = 0`, `included_in_paid_sub_revenue = No`), and `checkout_experiment_waves_2025_2026.json` (`default_preselected_tier: "Basic"`).
2. **FY2026 non-member flat shipping schedule on tax-exclusive merchandise subtotals & constant-elasticity 15% discount formula:** **STATED** in Charter Section 3 (*"flat CAD 12.00 shipping charge on every order whose tax-exclusive pre-shipping merchandise subtotal fell strictly below CAD 100.00, and CAD 0.00 shipping on subtotals of CAD 100.00 or higher"*, explicit baseline order value `CAD 104.00`, gross margin `56.0%`, discount `15.0%`, and closed-form equations for net margin change and Gate 2 offset ratio), `fulfillment_cost_schedule.db` (`shipping_tariff_history` row `SHP-2026-NM`: `tax_exclusive_merchandise_subtotal`, `100.0`, `12.0`, `0.0`), and `fy2027_relaunch_parameters.xlsx` (`Charter_Hurdles`), and **FORCED** in `nonmember_checkout_baskets_2026.csv` (`75,218` orders `< 100.00` pay `CAD 12.00`; `9` orders `== 100.00` and `44,773` orders `> 100.00` pay `CAD 0.00`).
3. **Twelve designated Canadian launch metros, 120,000 registered annual buyers, & 2.75x Verified Artisan supply expansion:** **STATED** identically across Charter Sections 1 & 4, `fy2027_relaunch_parameters.xlsx` (`Target_Launch_Metros` 12 rows summing to `120,000`, all `verified_artisan_expansion_mult = 2.75`; `Charter_Hurdles` `target_metro_registered_buyers = 120000`), and `metro_directory_2026.tsv` (`fy2027_launch_metro = YES` on the exact same 12 metros summing to `120,000`).
4. **Charter HL-FIN-2027-02 fixed costs, gate accounting definitions, threshold inclusivity, & GO/HOLD/STOP verdict rule:** **STATED** in Charter Section 1 table & Binding Verdict Rule (`CAD 2.00M` Gate 1 fixed cost, `CAD 3.80M` Gate 3 fixed cost, unrounded intermediates, no multi-year discounting, Gate 1 `>= CAD 2.80M`, Gate 2 `[14.0%, 40.0%)`, Gate 3 `>= CAD 8.20M` GO / `[CAD 4.50M, CAD 8.20M)` HOLD / `< CAD 4.50M` STOP) and identically mirrored in `fy2027_relaunch_parameters.xlsx` (`Charter_Hurdles`).
5. **Exclusion of corporate overhead outside Charter line items:** **STATED** in Charter Section 4 (*"Base corporate overhead outside these defined relaunch revenue, merchandise margin, and fixed-cost lines is excluded from the authorization gates."*).

### B2. Comprehensive 18-Row Fork List & Strongest Rivals (All Run in Code)

| # | Dimension / Fork | Source | Computed Figure(s) | Leaves Graded Band? | Call & Flip? | Pin / Refutation |
|---|---|---|---|---|---|---|
| 1 | **Step 1 Strongest Rival:** DSC + Mixed Logit (random price slope $\alpha_i \sim \mathcal{N}$; GH-9 exact & 3 MC seeds `11, 29, 101`) | Strongest rival | Paid `74.79%–74.90%`, Fee `130.72–130.92`, PA `32.76%–32.82%` (`2dLL = 0.12`, $\hat{\sigma}=0.017$) | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 2 | **Step 1 Covariates Rival:** DSC + all 7 covariates (`eng`, `orders`, `tenure`, channel, metro tier) in BOTH attention & active utility | Choice point / rival | Paid `74.67%`, Fee `130.50`, PA `32.72%` (`+eng` only: `74.86% / 130.83 / 32.80%`) | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 3 | **Step 1 Model Family Rival:** DSC + Nested Logit active utility (paid nest vs Basic) | Neighbour model | Paid `76.92%`, Fee `134.43`, PA `33.70%` ($\hat{\lambda}=1.12, 2\Delta LL=1.16$) | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 4 | **Step 1 Price-Slope / Attention Rivals:** Tier-specific $\alpha_j$ (`74.35%`); all 4 prices in $\mu(p)$ (`74.02%`); 12-bin nonparametric $\mu(p_0)$ (`72.58%`); Probit (`75.11%`); Cloglog (`71.60%`); Quad `p_0` (`75.20%`) | Choice point / box | Paid `71.60%–75.20%`, Fee `125.15–131.43`, PA `31.37%–32.95%` | **No** (all inside) | `HOLD` (no flip) | Admitted by bands; non-default prices in $\mu$ have $2\Delta LL=0.34, p=0.95$ |
| 5 | **Step 1 Window / Parsing Subsamples:** 2025 waves only (`77.10%`); 2026 waves only (`72.46%`); web desktop only dropping currency strings (`76.80%`); mobile only (`73.00%`) | Box / data anomaly | Paid `72.46%–77.10%`, Fee `126.68–134.72`, PA `31.45%–34.10%` | **No** (all inside) | `HOLD` (no flip) | Admitted by bands; all 64k rows parse cleanly |
| 6 | **Step 1 Wrong Approaches:** Full-attention Nested Logit (`26.21%`), MNL (`26.48%`), constant-inattention (`27.02%`), raw near-FY27 (`30.10%`) | Box / notes | Paid `26.21%–30.10%`, Fee `45.87–52.65`; Gate 1 drops to `+0.43M` (or `-0.89M` joint) | **Yes** | Flips to `STOP` | **Refuted by data & Charter:** Slutsky asymmetry `0.1225` across paid plans (`LR chi2 = 1,422.7–1,449.0`) + Charter Sec. 2 active-choice scope |
| 7 | **Step 1 Fee Scope:** Including `Basic` CAD 8/mo (`CAD 96/yr`) in paid subscription fee revenue | Pinning list | Fee `+CAD 24.17` -> `CAD 154.94`; Gate 1 `+7.82M`, Gate 3 `+9.30M` | **Yes** | Flips to `GO` | **Pinned (STATED):** Charter Sec. 2 (*"excluding Basic per-period checkout fees"*) & XLSX `Plan_Pricing_FY27` (`included_in_paid_sub_revenue = No`, `annual_subscription_fee_cad = 0`) |
| 8 | **Step 2 Strongest Rivals:** Poisson GLM counterfactual (deg 5–7, rescaled `0.4252/19.56%` AND unrescaled `0.4031–0.4216 / 18.51%–19.39%`); Parametric Lognormal (rescaled `0.4358/20.06%` AND unrescaled `0.4144/19.04%`); Properly-knotted Natural Cubic Spline (`0.4123–0.4181 / 18.94%–19.22%`) | Strongest rivals | `a* = 43.09%–44.07%`, `eps = 0.4031–0.4358`, `offset = 18.51%–20.06%` | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 9 | **Step 2 Counterfactual Specs & Approx:** Log-poly deg 4–8 (`0.4113–0.4322`), count-poly deg 5–7 (`0.4105–0.4238`), bin widths `0.50`/`2.00` (`0.4277–0.4313`), windows `[55,115]`–`[65,110]` (`0.4221–0.4281`), supports `[25,200]`–`[30,220]` (`0.4226–0.4391`), strict `(88,100)` (`43.75%/0.4277`), right-inclusive bins (`43.84%/0.4292`), quadratic notch approx (`0.4457/20.53%`) | Box / choice points | `a* = 42.99%–44.25%`, `eps = 0.4105–0.4457`, `offset = 18.86%–20.53%` | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 10 | **Step 2 Un-rescaled OLS Polynomials / Extreme Support:** Un-rescaled `log_poly d=6` (`0.3993/18.32%`), un-rescaled `count_poly d=6` (`0.3263/14.89%`), support `[20,250]` (`0.4802/22.19%`) | Choice point | `eps = 0.3263–0.4802`, `offset = 14.89%–22.19%`; Gate 3 `5.89M–6.65M` | **Yes** (outside tight band) | `HOLD` (no flip!) | **Refuted by standard practice & fit diagnostics:** Un-rescaled OLS violates mass conservation (`M - B = +910` to `+2,976` vanished orders, Kleven & Waseem 2013 integration constraint); `[20,250]` misfits window edges by `-6.48% / +6.02%` (`RMSE 40.5` vs `26.8`) |
| 11 | **Step 2 Wrong Notch / Tax / Tariff Forms:** Frictionless (`0.1259 / 5.65%`); local flat-density `h0(100)` (`dz = 50.59`, `eps = 1.400`, `69.83%`); direct right-tail mirror (`1.1502 / 56.18%`); linear kink (`2.7254 / 152.32%`); tax-inclusive subtotal (`eps = 0.0081 / 0.36%`) | Box / pinning list | `offset = 0.36%–152.32%` (outside `[14%, 40%)`) | **Yes** | Flips to `STOP` | **Refuted by data & Charter:** `4,631` dominated orders refute frictionless; histogram missing mass starts sharply at `CAD 67.3` (zero missing mass in `[50,66)`), refuting flat-density `dz=50.59` & mirror; Charter Sec. 3 + SQLite `SHP-2026-NM` pin tax-exclusive notch (`CAD 100 / CAD 12`) |
| 12 | **Step 2 Planning Order Value & Margin Basis:** Using non-member empirical mean basket (`CAD 78.90`) or DB `category_margin_benchmarks` avg (`55.32%`) instead of Charter `CAD 104.00` & `56.0%` | Pinning list | `V0=78.90`: Gate 1 `+7.04M`, Gate 3 `+7.72M` (`HOLD`); `m0=0.5532`: Gate 2 `19.39%`, Gate 3 `+6.32M` (`HOLD`) | Gate 1/3 move (Gate 2 inside) | `HOLD` (no flip) | **Pinned (STATED):** Charter Sec. 3 (*"Finance fixes the baseline pre-discount organic order value at CAD 104.00 ... gross margin rate at 56.0%"*) & XLSX `Charter_Hurdles` |
| 13 | **Step 3 Strongest Rivals:** Generalized Choo-Siow with free $(\beta_B,\beta_M)=(0.4965,0.4952)$ (`+56.00k / +155.31k / -55.00k`); Metro-specific exact $\Phi_{ij,m}$ matching observed FY26 (`+56.21k / +156.33k / -55.47k`); Metro-month-specific exact $\Phi$ (`+56.27k`) | Strongest rivals | Net `+56.00k–+56.27k`, Art `+155.31k–+156.46k`, Std `-55.53k–-55.00k`; all 12 metros inside Supp 4 bands | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 14 | **Step 3 Choo-Siow Weighting / Aggregation Variants:** Unweighted metro mean (`+56.23k`), metro median (`+56.18k`), monthly pooled (`+56.05k`), 12-cycle replay (`+56.26k`), H1/H2 (`+55.99k–+56.11k`), CA12-only (`+56.09k` / `+56.11k`) | Box / choice points | Net `+55.98k–+56.48k`, Art `+156.26k–+156.92k`, Std `-55.94k–-55.40k` | **No** (all inside) | `HOLD` (no flip) | Admitted by bands |
| 15 | **Step 3 Wrong Aggregation / Non-Equilibrium Models:** Naive sum-first pooled $\Phi$ (`+64.87k`, predicts `836.1k` vs `880.1k` obs); Multi-tier log-linear (`+258.53k`); Cobb-Douglas (`+228.15k`); Fixed-margin raking (`+203.63k`); One-sided buyer logit (`+65.11k / +328.34k / -149.38k`); Constant match-rate (`+407.25k`) | Box / notes | Net `+64.87k–+407.25k`; Multi-tier flips Gate 3 to `+16.28M` (`GO`), Constant-rate flips Gate 1 to `+1.63M` (`STOP`) | **Yes** | Flips to `GO` or `STOP` | **Refuted by data identities:** Sum-first violates Cauchy-Schwarz & misses observed baseline by `-5.0%`; Multi-tier violates buyer capacity in `12/12` metros; One-sided logit gets `R^2 = 0.222` on $\ln M_j$ vs `R^2 = 0.9994` (`b = +0.495, -0.504`) for Choo-Siow clearing |
| 16 | **Population Scope:** Applying relaunch to all 48 North American metros (`793,587` buyers, `+789.32k` net orders) instead of 12 Canadian launch metros | Pinning list | Gate 1 `+51.42M`, Gate 3 `+95.59M` | **Yes** | Flips to `GO` | **Pinned (STATED):** Prompt (*"target launch metros"*), Charter Sec. 1 & 4 (*"twelve designated Canadian launch metros (120,000...)"*), XLSX `Target_Launch_Metros`, TSV `fy2027_launch_metro = YES` |
| 17 | **Overhead Inclusion:** Subtracting `warehouse_packaging_costs_2026.csv` (`CAD 2.658M`) as additional relaunch fixed cost | Pinning list | Gate 1 `+2.26M` (FAIL), Gate 3 `+3.74M` | **Yes** | Flips to `STOP` | **Pinned (STATED):** Charter Sec. 4 (*"Base corporate overhead outside these defined relaunch revenue, merchandise margin, and fixed-cost lines is excluded from the authorization gates."*) |
| 18 | **Rounding & Baseline Basis in Combine:** Rounded intermediates (`74.82%, 130.77, 0.4285, 879.84k, 56.25k`) or observed baseline (`880,089`) in Combine | Choice point | Rounded: `G1=4.920M, G2=19.71%, G3=6.396M`; Obs base: `G1=4.917M, G2=19.71%, G3=6.393M` | **No** (identical at reported precision) | `HOLD` (no flip) | Invariant; Charter Sec. 1 also pins unrounded intermediates |

### B3. Prompt-Instruction Replay & Literal Population Check

1. *"What authorization verdict (full national launch, staged regional pilot, or cancel) should Hearthline Market issue for the FY2027 Hearthline Plus relaunch?"* -> Literal solver evaluates Charter HL-FIN-2027-02 Gates 1–3 and issues one committed verdict: `HOLD (Staged Regional Pilot)`. Matches author.
2. *"Commercial finance needs a spreadsheet opening on the verdict alongside active-choice membership enrollment and fee revenue, member-discount basket response and margin offset, and incremental matched orders across the target launch metros."* -> Literal solver builds a workbook opening on the Board authorization verdict with all three analytical pillars evaluated on the 12 designated Canadian target launch metros (`120,000` buyers). Matches author.
3. *"Marketplace operations will also import a CSV comparing baseline and projected FY2027 matched orders by target metro."* -> Literal solver produces a 12-row CSV for the 12 target Canadian launch metros comparing baseline and projected FY2027 matched orders (plus Charter Section 5's required net incremental, Verified Artisan incremental, and Standard Catalog displacement columns). Matches author.

No departure between literal prompt instructions and the author's solution.

### B4. Margin Robustness, Reproducibility, Data Anomalies, Gate B Vocabulary & Template Closeout

- **Margin robustness:** Across all 540 valid-route combinations (including 2025/2026 wave splits), Gate 1 ranges `CAD 4.61M–5.22M` (`+2.12M` base margin, `3.5x` variant spread above `CAD 2.80M` PASS floor); Gate 2 ranges `18.87%–20.53%` (`+5.71pp` above `14.0%`, `20.29pp` below `40.0%`, `3.4x` spread); Gate 3 ranges `CAD 6.07M–6.70M` (`+1.90M` above `4.50M` STOP and `1.80M` below `8.20M` GO, `3.1x` / `2.9x` spread). Not thin; `540/540 HOLD`.
- **Reproducibility & seeds:** The golden pipeline is strictly deterministic (Step 1 exact BFGS MLE converges to identical `NLL = 59125.1303` / `Paid = 74.8223%` from random starting seeds `7`, `42`, `2027`; Step 2 OLS/Brent root-finding and Step 3 Choo-Siow fixed-point iteration have zero stochastic steps). Even the Monte Carlo Mixed Logit rival holds tightly across seeds `11`, `29`, `101` (`Paid = 74.79%–74.90%`, all `HOLD`).
- **Data anomalies:** `checkout_plan_menu_experiments_2025_2026.csv` has `33,311` mobile rows with `$` / `CAD ` currency prefixes (all parse cleanly to numeric CAD; even dropping them yields `76.80%`, still inside band). `nonmember_checkout_baskets_2026.csv` has `180` top-coded orders at `CAD 260.00` (cleanly outside `[35, 180]`), `5` orders at `CAD 88.00` (boundary inclusivity shifts `a*` by `0.05pp`, inside band), and `9` orders at `CAD 100.00` (all paid `CAD 0.00` shipping, matching Charter `< 100.00` rule). Zero duplicates, zero nulls, zero negative unmatched pools (`min buyer unmatched = 23`, `min merchant unmatched = 8`).
- **Gate B vocabulary:** All action and domain terms (`HOLD`, `Staged Regional Pilot`, `GO`, `Full National Launch`, `STOP`, `Cancel Relaunch`, `active-choice`, `Plus_Annual`, `Plus_Monthly`, `Household_Pro`, `Basic`, `basket price elasticity`, `offset ratio`, `Verified Artisan`, `Standard Catalog`, `Curated Boutique`) appear verbatim in the shipped Charter PDF, XLSX, or CSVs.
- **Giveaways:** None. The only coincidental substring hit (`6.40` in `warehouse_packaging_costs_2026.csv`) is `12836.40` (a May packaging spend total).
- **Zero template closeout (Contract Rule 8):** PASS. Zero `F1`/`F2`/`F3`, zero `"drop-one lattice"`, zero `"Cartesian method grid"`, and zero `"0/N flips"` boilerplate anywhere in `submission.md`.

---

## Fix

- **Where:** `none` (Disposition: **`APPROVE`**).
- **Non-blocking optional polish notes (not required for approval):**
  1. In `Step-by-step` (`Combine`), `"excluding the four unlabelled non-causal corporate overhead exports"` could optionally be phrased in plainer finance prose (`"excluding general corporate overhead and operational telemetry files outside the Charter gate lines"`).
  2. In `Alternatives` item 2, `"bin widths of CAD 0.50 or CAD 2.00 (0.4279 to 0.4324)"`: aligned CAD 2.00 bins give `0.4277–0.4279` (`0.4313` under `[35,180]`-truncated `floor(z/2)*2`), and in item 4, `"all nine estimators agree within 1%"` refers to 8 explicitly listed variants (base + 7 listed); both are minor prose details with zero impact on bands or verdicts.
