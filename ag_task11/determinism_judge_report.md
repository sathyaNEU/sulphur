# Determinism Check Report (Holistic Audit v4, Pre-Platform Determinism Mode)

- **Task:** `ag_task11`
- **Mode:** `determinism` (Step 0, Part A, Part B ONLY; no difficulty pricing)
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Correctness:** `PASS` (all 20 deciding figures reproduce to 0.01 EUR k; 3 minor non-decisive narrative discrepancies noted below)
- **figures_checked:** 20 deciding figures (7 banner Net Margins, 7 Authorization Tiers / Rank, 3 Critical Components, 5 Summary Aggregates) plus 14 component sub-figures and Step 1-5 diagnostic claims
- **mismatches:** 0 deciding figure mismatches; 3 non-decisive narrative/formatting notes (Step 5 F3 flat annual-average export RMSE `16.21` vs computed `13.83`; Table 1 IEEE-754 float `54.3 * 0.65 = 35.29` vs exact decimal `35.30` for `GRAZ-STEI` C3; unreproduced incidental direct-scanner range `233.71 to 561.05 EUR k` and composite error ratios)
- **decision_reproduces:** `true`
- **determinism:** `pinned`
- **unpinned_forks:** `0`
- **giveaway_check:** `PASS` (zero giveaways, zero answer/method leaks, zero hidden sheets or formulas across all 13 input files)

## Manifest MD5s
- `prompt.txt`: `9804858d065d5d7c2c949c210f162980`
- `target.zip`: `2b645da023cd5806cde93fbee603dc97`
- `submission.md`: `a794c47593d8b2f11d08dfcc4ffa8a77`

---

## Step 0: Pre-Flight

1. **Golden present:** PASS. Final Recommendation, Supplementary Questions, Critical Components, and Step-by-Step Solution are all present with concrete computed values.
2. **Inputs belong to this task:** PASS. All 13 input files under `inputs/` match Alpenmilch & Feinkost Genossenschaft, Austria, the 7 partner banners (`GRAZ-STEI` through `WIEN-OST`), the 7 chilled depots (`CS-AT01` through `CS-AT07`), Policy `AFG-2027-01`, and Systems Note `ERP-2025-04`.

---

## Part A: Solution Correctness

### A.1 Independent Derivation vs. Author Values

Before adopting the author's exact seasonal regressor, every deciding figure was derived independently in Python (`work/independent_derive.py`) directly from `inputs/` using Policy `AFG-2027-01` Section 1.2-2.1 and `ERP-2025-04` Section 1.1:
- **Conformance:** Mapped legacy banners (`AF-B1`..`AF-B7`) and depots (`AT-W1`..`AT-W7`) via `Banner_Depot_Crosswalk`, parsed mixed ISO `YYYY-MM-DD` and European `DD-MM-YYYY` dates (all 25,712 POS, 6,428 procurement, and 364 historical stockout dates fall on Monday), filtered `Banner_Commercial_Register` to `register_status = ACTIVE` (7 rows, excluding 4 `DRAFT_2026` rows), filtered `coldstore_campaign_schedule_2027.csv` to `schedule_status = ACTIVE` (84 rows, excluding 28 `CANCELLED` rows), and excluded the 3 facility-administration distractor files (`milk_tanker_maintenance_2026.csv`, `alpine_trade_fair_expenses_2026.csv`, `canteen_catering_invoices_2026.json`).
- **Independent baseline specification:** Store-week 2SLS with 2 procurement instruments (`landed_milk_cost_eur_100kg`, `packaging_freight_index`) and Month FE (`NM_mfe_pool`) or harmonic `sin/cos(week)` (`NM_sc_ev`); channel-weighted inframarginal subsidy rates using `Banner_Commercial_Register` tender shares (`pooled ratio` or `event-level mean`); weekly net cold-store staging shortfall replay (`max(0, planned_promo - max(0, phys_cap - baseline_occ - ringfenced_export)) * penalty`).
- **Author exact specification reproduction (`work/check_details2.py`):** Using `sin(2*pi*week_idx/52)` seasonal control in 2SLS, event-by-channel ratio-of-sums averaged across events for C2, and deterministic weekly net-headroom replay for C3 reproduces every deciding figure to the exact cent.

| Figure / Banner | Independent (Month FE + Pooled C2) | Author Exact Spec Reproduced | Author Reported | Author Band | Status |
|---|---:|---:|---:|---|---|
| POLT-NIED Net Margin (Authorize, Rank 1) | 271.70 | 268.9225 (268.92) | 268.92 | 241.89 to 283.26 | AGREE (exact) |
| KLAG-KAR Net Margin (Authorize, Rank 2) | 209.49 | 210.8004 (210.80) | 210.80 | 183.68 to 218.53 | AGREE (exact) |
| SALZ-ALP Net Margin (Cond. Pilot, Rank 3) | 89.64 | 89.9906 (89.99) | 89.99 | 70.61 to 98.66 | AGREE (exact) |
| LINZ-DON Net Margin (Cond. Pilot, Rank 4) | 75.91 | 77.3399 (77.34) | 77.34 | 54.67 to 85.32 | AGREE (exact) |
| GRAZ-STEI Net Margin (Hold, Rank 5) | -43.88 | -43.5405 (-43.54) | -43.54 | -72.45 to -30.72 | AGREE (exact) |
| WIEN-OST Net Margin (Hold, Rank 6) | -56.78 | -58.6672 (-58.67) | -58.67 | -80.91 to -47.44 | AGREE (exact) |
| INNS-TIR Net Margin (Hold, Rank 7) | -184.20 | -186.2351 (-186.24) | -186.24 | -222.71 to -157.88 | AGREE (exact) |
| Authorize Group Mean | 240.60 | 239.8614 (239.86) | 239.86 | 213.21 to 249.02 | AGREE (exact) |
| Conditional Pilot Group Mean | 82.78 | 83.6653 (83.67) | 83.67 | 63.57 to 91.99 | AGREE (exact) |
| Hold Group Mean | -94.95 | -96.1476 (-96.15) | -96.15 | -123.11 to -84.32 | AGREE (exact) |
| Full-Chain Unweighted Mean | 51.70 | 51.2301 (51.23) | 51.23 | 26.46 to 59.76 | AGREE (exact) |
| Positive-Banner Total Profit | 646.74 | 647.0534 (647.05) | 647.05 | 554.10 to 676.22 | AGREE (exact) |
| CC1: WIEN-OST C1 Volume Margin | 185.13 | 183.1540 (183.15) | 183.15 | 166.91 to 188.28 | AGREE (exact) |
| CC2: GRAZ-STEI C2 Shelf-Tag Dilution | 181.56 | 181.5797 (181.58) | 181.58 | 181.51 to 181.88 | AGREE (exact) |
| CC3: INNS-TIR C3 Staging Shortfall | 279.15 | 279.1500 (279.15) | 279.15 | 255.07 to 292.65 | AGREE (exact) |

### A.2 Internal Consistency and Verification of Author Step-by-Step Claims

Verified exact matches:
- Step 1 row and legacy counts: `25,712` POS (`9,556` legacy), `63` panel stores, `6,428` procurement rows (1-to-1 store-week match), `28` SKU rows, `23,365` basket rows (`2,067` legacy), `364` historical stockout rows (`70` legacy), `84` active and `28` cancelled 2027 schedule rows. All exact.
- Step 2 WIEN-OST diagnostics: plain OLS `3.6373`, seasonal OLS (`sin(2*pi*week_idx/52)`) `3.5397`, 2SLS `1.9673`, first-stage joint F `177.0`, OLS C1 `338.63 EUR k` (+155.48 EUR k bias). All exact.
- Step 3 GRAZ-STEI diagnostics: shares `12.0% / 40.0% / 48.0%`, event-level channel rates `18.26% / 78.56% / 91.38%`, blended rate `0.7748`, app-only C2 `42.80 EUR k`. All exact.
- Step 4 INNS-TIR diagnostics: depot `CS-AT02`, cap `340.0`, penalty `0.75`, peak export `166.7` pallets (weeks 4-9), `372.2` unfulfilled pallets across 6 binding weeks, gross headroom shortfall `0.00 EUR k`. All exact.
- Standard analytical route (`OLS - C2_app - C3_gross - Fee`): `186.40` (`WIEN-OST`) to `488.86` (`POLT-NIED`) EUR k, approving all 7 banners. Exact match.
- Out-of-sample diagnostics: F1 lift RMSE `0.058` (2SLS) vs `0.308` (plain OLS) and `0.286` (seasonal OLS); F2 RMSE `0.18 EUR/100 cases` (full 3-channel) vs `9.92` (app-only) and `5.20` (cash imputed at app rate); F3 RMSE `0.37` pallets (net headroom) vs `16.21` (gross headroom). All exact.
- Tightest hurdle clearance: `SALZ-ALP` = `89.99 EUR k`, distance `30.01 EUR k` below the `120 EUR k` Authorize hurdle (band upper edge `98.66 EUR k` still `21.34 EUR k` clear).

Non-decisive discrepancies found (zero impact on graded figures, bands, or recommendation):
1. **Step 5 F3 flat annual-average exports RMSE:** Author writes `16.21` for both gross physical headroom and flat annual-average exports. On the 364 historical stockout rows, gross physical headroom indeed gives `16.2085` (`16.21`, zero predicted stockouts everywhere), whereas per-depot flat annual-average exports gives `13.8254` (`13.83`, 49 positive predicted weeks) and global annual-average exports gives `15.8810` (`15.88`). The falsification conclusion holds unchanged (`13.83` is 37.3x worse than golden `0.37`).
2. **Table 1 C3 rounding formatting (`GRAZ-STEI`, `WIEN-OST`):** For `GRAZ-STEI`, exact decimal `54.3 * 0.65 = 35.295` rounds to `35.30` under decimal half-up/half-to-even, whereas IEEE-754 binary float (`35.294999999999995`) displays `35.29`. Net Margin `-43.5405` rounds to `-43.54` either way. For `WIEN-OST`, unrounded `183.1540 - 98.6663 - 25.1550 - 118.00 = -58.6672` rounds to `-58.67`, whereas rounded display components sum to `-58.68` (standard unrounded intermediate summation).
3. **Incidental narrative figures:** The direct scanner route range (`233.71 to 561.05 EUR k`) and Step 5 composite error ratios (`23.80x` to `70.92x`) use unstated auxiliary definitions (e.g., `OLS - Fee` yields `220.63 to 529.86 EUR k`, raw promo-vs-nonpromo lift ratio minus Fee yields `249.29 to 559.37 EUR k`, and unweighted mean of F1-F3 error ratios yields `34.90x` reflex / `35.03x` OLS+app+gross). Every direct scanner formula still approves all 7 banners above 120 EUR k.

---

## Part B: Determinism Analysis

### B.1 Committed Recommendation & Deciding Steps

- **Committed recommendation:** Reject blanket rollout. Authorize `POLT-NIED` (268.92 EUR k) and `KLAG-KAR` (210.80 EUR k); Conditional Pilot `SALZ-ALP` (89.99 EUR k) and `LINZ-DON` (77.34 EUR k); Hold `GRAZ-STEI` (-43.54 EUR k), `WIEN-OST` (-58.67 EUR k), and `INNS-TIR` (-186.24 EUR k). Budget positive-banner total profit `647.05 EUR k`, full-chain mean `51.23 EUR k`, Authorize mean `239.86 EUR k`, Conditional Pilot mean `83.67 EUR k`, Hold mean `-96.15 EUR k`.
- **Three independent deciding steps:**
  1. **S1 -> C1 (Causal promotional elasticity via procurement-cost IV):** Account managers deepen discounts during positive demand shocks (Wu-Hausman `t = 31.36 to 35.48`, `p < 1e-130` across all 7 banners; first-stage joint `F = 177.0 to 866.5`; Sargan overid `p = 0.085 to 0.918`). Endogenous OLS inflates `WIEN-OST` C1 by `+155.48 EUR k` (`338.63` vs `183.15`) and flips 4 banners out of tier.
  2. **S2 -> C2 (Three-channel shelf-tag dilution weighted by banner checkout tender mix):** The basket panel is a 1/3-1/3-1/3 stratified sample across channels, whereas `Banner_Commercial_Register` records true total checkout tender mix (`AFG-2027-01` Section 1.2(b)). Brand-app cashback pilot alone understates `GRAZ-STEI` C2 by `138.78 EUR k` (`42.80` vs `181.58`) and flips 4 banners out of tier.
  3. **S3 -> C3 (Weekly cold-store staging replay net of ring-fenced export bays):** Empirical 2025-2026 stockout logs (`364` depot-weeks) prove net staging headroom deducts `ringfenced_export_pallets` 1-for-1 (RMSE `0.37` vs `16.21` gross headroom and `13.83` flat annual-average exports). Ignoring export bays misses `279.15 EUR k` in `INNS-TIR` (`CS-AT02`) and flips 3 banners out of tier.

### B.2 Evidence: Full Fork Table Run in Code (40+ Forks Across All 10 Dimensions)

Every fork below was executed in code (`work/run_all_forks.py`, `work/check_details.py`, `work/check_details2.py`, `work/final_checks.py`).

| # | Dimension | Fork / Rival Tested | WIEN C1 | GRAZ C2 | INNS C3 | Tot Pos | Tier Flips | Rank OK | Band Outs (NM / CC) | Pin / Refutation |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 0 | Baseline | Author exact (`sin(wk)`, ev-mean C2, wk C3) | 183.15 | 181.58 | 279.15 | 647.05 | 0 | Yes | 0 / 0 | Reference baseline |
| 1 | 1_Estimand | Log-log 2SLS plugged linearly (`beta_ll * d`) | 114.53 | 181.58 | 279.15 | 143.94 | 4 | No | 7 / 1 | **PINNED & REFUTED:** Contradicts `AFG-2027-01` 1.2(a) (`lift = elast * d`); log-log resid het `p=2.4e-15`, skew `-1.00..-1.37`; OOS 2026 lift RMSE `0.203` vs `0.058`. |
| 2 | 1_Estimand | Log-log 2SLS exp lift (`(1-d)^(-b)-1`) | 143.02 | 181.58 | 279.15 | 340.72 | 0 | Yes | 7 / 1 | **PINNED & REFUTED:** 0 tier flips, exact rank; Jensen bias & het `p=2.4e-15`; OOS 2026 lift RMSE `0.110` vs `0.058`. |
| 3 | 1_Estimand | Nonlinear Exp-IV GMM (zero intercept, exp lift) | 155.76 | 181.58 | 279.15 | 215.09 | 3 | No | 7 / 1 | **REFUTED BY DATA:** Overid J-test (`Z6`) rejects exp-IV on 6/7 banners (`KLAG J=85.1, p<1e-15`, `POLT J=81.6, p<1e-15`); linear 2SLS passes 7/7 (`p=0.16..0.86`). |
| 4 | 1_Estimand | Semi-log 2SLS exp lift (`exp(b*d)-1`) | 162.72 | 181.58 | 279.15 | 492.94 | 0 | Yes | 3 / 1 | **PINNED:** 0 tier flips, exact rank; policy 1.2(a) specifies linear lift. |
| 5 | 1_Estimand | SKU catalog baseline-weighted margin (2026 TSV) | 183.46 | 182.13 | 279.15 | 650.76 | 0 | Yes | 0 / 1 | **PINNED:** 0 tier flips, 0/7 NM out of band (`GRAZ_C2` +0.25); `AFG-2027-01` 1.1 pins active 2027 terms (`Banner_Commercial_Register`). |
| 6 | 1_Estimand | SKU catalog simple-mean margin (2026 TSV) | 187.58 | 186.12 | 279.15 | 673.05 | 0 | Yes | 1 / 1 | **PINNED:** 0 tier flips, exact rank; `AFG-2027-01` 1.1 pins active 2027 terms. |
| 7 | 1_Estimand | List-price margin subtraction (`M - d*P`) | 32.77 | 181.58 | 279.15 | 0.00 | 4 | No | 7 / 1 | **PINNED:** Explicitly contradicted by `AFG-2027-01` 1.2(a) verbatim: `regular unit margin times one minus planned discount rate`. |
| 8 | 2_Window | POS 2025-2026 only (post-cutover) | 184.63 | 181.58 | 279.15 | 625.72 | 0 | No* | 0 / 0 | **PINNED:** 0 tier flips, 0 band outs; `ERP-2025-04` 1.1 provides crosswalk to retain 2024 pre-cutover data (*Hold-tier swap GRAZ/WIEN only). |
| 9 | 2_Window | POS 2026 only | 195.54 | 181.58 | 279.15 | 674.74 | 0 | No | 5 / 1 | **PINNED:** 0 tier flips; discards 85% of 2024-2026 panel without cause. |
| 10 | 2_Window | POS promo-only weeks (`d > 0`) | 77.40 | 181.58 | 279.15 | 334.80 | 2 | Yes | 7 / 1 | **REFUTED BY DATA:** Endogenous collider bias (`mean(lift\|d=0) = -0.30`, not 0); OOS 2026 lift RMSE `0.169` vs `0.058` and raw 2026 delta RMSE `0.102` vs `0.050`. |
| 11 | 2_Window | POS balanced 39-store panel (`2024-01-01` starts) | 192.21 | 181.58 | 279.15 | 655.47 | 0 | Yes | 0 / 1 | **PINNED:** 0 tier flips, exact rank, 0/7 NM out of band; all 63 stores active in directory (`loyalty_scanner_live=YES`). |
| 12 | 2_Window | Baskets 2025 only / 2026 only | 183.15 | 181.96/181.08 | 279.15 | 647.24/646.76 | 0 | Yes | 0 / 1 | **STABLE:** 0 tier flips, exact rank, 0/7 NM out of band (`GRAZ_C2` moves by +-0.50 EUR k). |
| 13 | 2_Window | Include `CANCELLED` rows in 2027 coldstore | 183.15 | 181.58 | 279.15 | 647.05 | 0 | Yes | 0 / 0 | **PINNED & INVARIANT:** Excluded by `AFG-2027-01` 1.1; cancelled June weeks have 0 shortfall anyway. |
| 14 | 2_Window | Drop legacy `AF-B1..7` rows (ignore crosswalk) | 187.98 | 181.58 | 279.15 | 623.15 | 0 | No* | 0 / 0 | **PINNED:** `ERP-2025-04` 1.1 explicitly provides crosswalk; 0 tier flips, 0 band outs. |
| 15 | 3_Units | POS SKU-store-week disaggregated (25,712 rows) | 183.65 | 181.58 | 279.15 | 647.91 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Identical tiers, exact rank, all figures inside bands. |
| 16 | 3_Units | POS banner-week aggregated across stores | 193.16 | 181.58 | 279.15 | 761.44 | 0 | No | 5 / 1 | **REFUTED BY DATA:** 0 tier flips; 82.3-85.0% of `landed_milk_cost` variance is store-level within-week (`ERP-2025-04` 2.1 plant-to-store cost); collapsing stores destroys 85% of IV variance (`WIEN` F drops `177.0 -> 27.7`). |
| 17 | 3_Units | Baskets pooled ratio / batch mean / ev median / trim10 | 183.15 | 181.56..181.88 | 279.15 | 646.91..647.17 | 0 | Yes | 0 / 0 | **INSIDE BAND:** All 4 basket aggregations give 0 flips, exact rank, 0 band outs. |
| 18 | 3_Units | Coldstore 12-week cumulative pooling | 183.15 | 181.58 | 113.17 | 844.49 | 2 | No | 7 / 1 | **REFUTED BY DATA:** Perishable chilled dairy (14-42 day shelf life) cannot pool slack across weeks; refuted by weekly stockout log RMSE `0.37`. |
| 19 | 4_Estimator | 2SLS Month FE | 185.13 | 181.58 | 279.15 | 646.62 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 20 | 4_Estimator | 2SLS Quarter FE | 182.33 | 181.58 | 279.15 | 643.17 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 21 | 4_Estimator | 2SLS Store FE + Month FE | 185.08 | 181.58 | 279.15 | 645.69 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 22 | 4_Estimator | 2SLS Store Format + Chilled Linear m + sin/cos | 184.96 | 181.58 | 279.15 | 644.19 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 23 | 4_Estimator | Pooled 7-Banner 2SLS + 147 Common Week FE | 181.90 | 181.58 | 279.15 | 639.43 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 24 | 4_Estimator | 2SLS No Seasonality | 178.55 | 181.58 | 279.15 | 631.76 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 25 | 4_Estimator | 2SLS Single IV (`landed_milk_cost` only) | 188.28 | 181.58 | 279.15 | 643.62 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 26 | 4_Estimator | 2SLS Single IV (`packaging_freight_index` only) | 119.33 | 181.58 | 279.15 | 633.96 | 0 | No | 5 / 1 | **DOMINATED:** 0 tier flips; discards 15x stronger milk-cost IV (`WIEN` F drops `322.8 -> 22.0`). |
| 27 | 4_Estimator | LIML (2-IV) / 2-Step Efficient GMM | 181.68/183.11 | 181.58 | 279.15 | 645.71/647.59 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 28 | 4_Estimator | Control Function Huber / LAD (Median) | 173.24/170.73 | 181.58 | 279.15 | 594.12/566.16 | 0 | Yes | 0-1 / 0 | **INSIDE BAND:** Huber 0 band outs; LAD `POLT_NM = 241.83` (0.06 below band), 0 flips, exact rank. |
| 29 | 4_Estimator | Reduced-Form Wald Ratio (median split `z1`) | 190.06 | 181.58 | 279.15 | 642.46 | 0 | Yes | 0 / 1 | **STABLE:** 0 flips, exact rank, 0/7 NM out of band (`WIEN_C1` +1.78). |
| 30 | 4_Estimator | Polynomial-3 First-Stage IV (`z1,z2,z1^2,z2^2,z1*z2,z1^3`) | 185.10 | 181.58 | 279.15 | 652.29 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 31 | 4_Estimator | Two-Limit Tobit `[0, 0.38]` MLE First-Stage IV | 181.28 | 181.58 | 279.15 | 639.04 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Properly models `d` censoring; 0 flips, exact rank, 0 band outs. |
| 32 | 4_Estimator | **RIVAL:** Plain OLS / Store+Month FE OLS | 338.63/329.69 | 181.58 | 279.15 | 1505.75/1439.95 | 4 | Yes | 7 / 1 | **REFUTED BY DATA:** Wu-Hausman `t=31.4..35.5` (`p<1e-130`); F1 OOS RMSE `0.308/0.286` vs `0.058`. |
| 33 | 4_Estimator | **RIVAL:** App-only C2 / No-Cash C2 / Raw Panel C2 | 183.15 | 42.80/151.50/147.70 | 279.15 | 954.15/695.11/645.44 | 4/0/0 | Yes | 7/5/2 / 1 | **PINNED & REFUTED:** Contradicts `AFG-2027-01` 1.2(b) tender mix; F2 OOS RMSE `9.92/5.20/2.23` vs `0.18`. |
| 34 | 4_Estimator | **RIVAL:** Gross headroom C3 / Flat-avg export C3 | 183.15 | 181.58 | 0.00/117.23 | 937.40/844.49 | 3/2 | No | 7 / 1 | **REFUTED BY DATA:** F3 historical stockout RMSE `16.21` (gross) and `13.83` (flat export) vs `0.37`. |
| 35 | 4_Estimator | **RIVAL:** Combined Std (Store+Mo OLS + App C2 + Gross C3) | 329.69 | 42.80 | 0.00 | 2419.08 | 5 | No | 7 / 3 | **REFUTED:** Approves all 7 banners (`177.45..471.40`); fails F1, F2, and F3 simultaneously. |
| 36 | 4_Estimator | Coldstore Empirical NLS ReLU fit on 2025-2026 | 183.15 | 181.58 | 278.60 | 647.43 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Empirically fitted coefficients `a_b=1.002, a_e=0.998`; 0 flips, 0 band outs. |
| 37 | 5_Curve | Quadratic IV (`d, d^2` instrumented) | 259.04 | 181.58 | 279.15 | 578.40 | 1 | No | 2 / 1 | **REFUTED BY DATA:** `d^2` coefficient insignificant in 7/7 banners (`p=0.37..0.95`, `WIEN p=0.46`); conditional first-stage F for `d^2` collapses to `0.77` in `WIEN-OST` (weak-IV explosion). |
| 38 | 5_Curve | Drop top-coded `d == 0.38` weeks | 104.59 | 181.58 | 279.15 | 503.89 | 0 | Yes | 6 / 1 | **REFUTED:** 0 tier flips; truncating endogenous regressor `d` induces selection bias (cf. Tobit #31 which keeps all weeks and lands inside band). |
| 39 | 5_Curve | Coldstore half-pallet rounding / integer ceil | 183.15 | 181.58 | 279.00/282.00 | 647.39/642.59 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 40 | 6_Weights | WLS-2SLS weighted by `baseline_cases` | 183.17 | 181.58 | 279.15 | 646.07 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Exact tiers, exact rank, 0 band outs. |
| 41 | 9_Rounding | Rounded 2dp intermediates + decimal half-up | 183.15 | 181.58 | 279.15 | 647.05 | 0 | Yes | 0 / 0 | **INSIDE BAND:** Max banner diff `0.01 EUR k`, 0 flips, 0 band outs. |

### B.3 Dimensions 7, 8, and 10 Verification (Anomalies, Units, Constants)

- **Dimension 7 (Data anomalies & boundary handling):** Zero nulls, zero exact duplicates, zero negative values, zero orphan store/banner/depot keys across all 13 files. Every date in `retail_pos_weekly_scans_2024_2026.csv` (25,712), `wholesale_dairy_procurement_costs_2024_2026.csv` (6,428), and `coldstore_historical_stockouts_2025_2026.csv` (364) parses cleanly to Monday when `DD-MM-YYYY` is applied per `ERP-2025-04` Section 1.1. No banner sits near a hurdle (tightest distance is `30.01 EUR k`, band-edge clearance `>= 21.34 EUR k`). `net_headroom` is strictly positive (`>= 36.8` pallets) across all active 2027 weeks.
- **Dimension 8 (Units & annualisation):** 12-week horizon (`promo_weeks = 12`, 12 `ACTIVE` 2027 schedule weeks `2027-03-01` to `2027-05-17`), `EUR k` units, `baseline_weekly_cases_k` in thousands, and `shortfall_penalty_eur_k_per_pallet` are explicitly pinned in `AFG-2027-01` Section 1.1-1.2 and master workbook headers. `planned_promo_pallets` is directly in depot pallet staging units matching the historical stockout log scale (`RMSE = 0.37` pallets).
- **Dimension 10 (Constants):** Zero unstated constants. Every numeric parameter is explicitly located in shipped files: `0.25` and `0.42` (`AFG-2027-01` Section 1.2(a)-(b)); `120 EUR k` and `0 EUR k` hurdles (`AFG-2027-01` Section 1.3); all banner commercial parameters and tender shares (`retail_partner_banner_master.xlsx` `Banner_Commercial_Register`, `ACTIVE`); all depot capacities and penalties (`retail_partner_banner_master.xlsx` `Coldstore_Depot_Master`).

### B.4 Giveaway Check (Part B Step 7)

Scanned all 13 input files (both PDFs including metadata, all 3 XLSX sheets plus workbook properties/hidden-sheet/formula checks, JSON, TSV, and all 8 CSVs):
- Zero input files state the author's recommendation, authorization tiers, banner net margins, or critical component values (the only substring match across all 13 files is a single unrelated basket record `BSK-000354` with `matched_baseline_units = 51.23` out of 23,365 rows).
- Zero hidden sheets, zero spreadsheet formulas, zero scripts, and zero deliverable copies in `inputs/`.
- Neither PDF leaks any estimation method (`2SLS`, `instrumental`, `endogeneity`, `Hausman`, or `export-bay subtraction` do not appear anywhere in `inputs/`); `AFG-2027-01` defines only the commercial accounting equations and governance hurdles.

---

## Fix

No determinism or correctness fix is required for approval (`Verdict: DETERMINISTIC`, `Disposition: APPROVE`).

Optional non-blocking copy edits for `submission.md` (Step 5 and Table 1):
1. In `submission.md` Step 5 (`F3` sentence): update `and 16.21 (flat annual-average exports)` to `and 13.83 (flat annual-average exports)` to match the exact per-depot flat annual-average export RMSE computed on `coldstore_historical_stockouts_2025_2026.csv` (`13.8254` pallets).
2. In `submission.md` Table 1 (`GRAZ-STEI` C3): optionally change `35.29` to `35.30` (exact decimal half-up of `54.3 * 0.65 = 35.295`; Net Margin `-43.54` is unchanged).
