# Determinism Check Report (Holistic Audit v6 - Determinism Mode): `ag_task4`

- **Audit date:** 2026-12-17
- **Audit workspace:** `/tmp/holistic-ag_task4-determinism-hz383fij` (staged via `holistic.py ag_task4 --mode determinism`; strict workspace isolation observed)
- **Audited artifact MD5s (`manifest.json`):**
  - `prompt.txt`: `5c0511118a687b1bf0a8517c6cf28cf9`
  - `target.zip`: `d5d6d83a840532e59f37604a17df1c91`
  - `submission.md`: `047d978debabc16e1ab832f09ab5efdd`

---

## Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`; no change required to `prompt.txt` or `target/`)

### Audit Summary Lines (Holistic Audit v6)

- **correctness:** `pass_with_minor_substep_defects` (main recommendation **CZK 30 per cubic meter**, all 6 headline empirical estimates, all 8 statutory tier welfare totals, all 5 valid routes, and all wrong-approach headline estimates reproduce cleanly; one sub-step diagnostic figure in Step 2.3 does not reproduce, Step 3 omits the exact HAC lag/convention behind a 0.015 difference from Panel NW `L=6`, and the rejected Step 2 DML shortcut omits its random seed)
- **figures_checked:** 46 (main call, 8 tier welfare totals, 7 welfare components at CZK 30, 3 sensitivity bounds, 6 primary structural estimates + 2 class/stratum sub-estimates, 15 valid-route values, 14 wrong-approach and sub-step diagnostic claims - all independently recomputed in `work/` with `python3 -I`)
- **mismatches:**
  1. **Step 2.3 sub-step diagnostic (material `FIX_NOW`):** `submission.md` claims `"residual legacy-proxy correlation 0.0004 vs 0.9629 under kitchen-sink OLS"`. While `0.0004` reproduces for Proximal GMM2 (`mean |corr(e_prox, Z1/Z2)| = 0.00038`, `max = 0.00041`), `0.9629` does **not** reproduce for Kitchen-Sink OLS: because `Z1` and `Z2` are included as regressors in Kitchen-Sink OLS, its actual OLS residual has exact zero correlation with `Z1, Z2` (`2.1e-15`, `1.2e-15`). Even dropping the `Z` terms from the Kitchen-Sink prediction (`e_ks_noZ`) yields `corr(e_ks_noZ, Z1/Z2) = 0.5930 / 0.5623` (mean `0.5777`; `0.6478` with `Z_avg`), and dry-proxy-only OLS (`Y ~ ex + W1 + W2`) yields `0.2040 / 0.1974` (mean `0.2007`). In Alternatives Wrong Approach 2, `0.9479` reproduces (`0.94788`) as the standardized Classical-IV placebo slope of `A` on `W1` (`b_iv_w1_outer * std(A) / std(W1)`), which is a different scale/metric than Proximal GMM2's `0.0004` residual correlation (`partial |corr(e_iv, W_avg | ex)| = 0.5973`).
  2. **Step 3 HAC bandwidth / rounding display (minor `FIX_NOW`):** Author reports permanent scarcity relief `5.361` (`Hansen J p = 0.219`, and writes `1.068 / (1 - 0.801) = 5.361`). Across standard Newey-West HAC GMM (`L = 0, 1, 2, 3, 4, 6, 12`, Bartlett/Parzen/QS, Panel NW, Stacked NW, Driscoll-Kraay), our code yields `spot = 1.067–1.069`, `delta = 0.8005–0.8024`, `perm = 5.358–5.378` (2SLS `5.363`, Panel NW `L=1` `5.367` [`p=0.217`], Panel NW `L=6` `5.376` [`p=0.205`], sorted-`(ym,node)` NW `L=4` `5.365` [`p=0.219`]). The gap (`0.002–0.015`, i.e., `0.04%–0.28%`, vs SE `0.310` and band width `1.395`) leaves `W(30)` at `3,069.0M` vs `3,060.6M` (+0.27%) and never approaches any tier boundary; however, literal `1.068 / (1 - 0.801) = 5.367` rather than `5.361`, and Step 3.3 does not state the HAC lag length.
  3. **Step 2.2 / Wrong 1 DML random seed (minor `FIX_NOW`):** `5-fold cross-fit gradient-boosted Double ML gives 1.729 CZK/CZK` omits its `KFold`/`HistGradientBoostingRegressor` seed and hyperparameters (across seeds `0, 42, 123, 2026` and `max_depth=3..None`, stratified/pooled HistGBR DML reproduces `1.727–1.752`, e.g., stratified `max_depth=4, seed=0` gives `1.728`, always confirming the wrong `CZK 20/m3` call).
  4. **Step 1.2 Wooldridge lead-test SE convention (minor note):** Author's `t = 170.4` (res) / `149.5` (com) reproduces only when demeaning over all 5 years first and computing plain OLS SE without the block-FE degrees-of-freedom penalty (`N*4 - 3`). Proper 4-year demeaning with block-clustered SEs yields even stronger rejection (`t = 191.2` res, `168.5` com; 5-yr demeaning with FE dof gives `147.5` / `129.5`).
- **decision_reproduces:** `yes` (**CZK 30 per cubic meter**; 99.91% of 10,000 joint asymptotic Monte Carlo draws select CZK 30/m3; every defensible rival across all 3 steps and Combine selects CZK 30/m3)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks move the call or push a graded figure outside a fair band; two tiny band-edge touches on valid rivals - Standalone Proximal Treatment Bridge core `3.3415` vs band lower edge `3.344`, and 1%-winsorized connection-weighted FOD-GMM2 `b1 = 1.639` vs `1.640` - are cleanly settled via `FIX_NOW` band adjustments in `submission.md`)
- **giveaways:** `none` (zero golden values, zero method names, zero hidden sheets/comments/annotations, zero scripts in the 12 shipped inputs)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (3 asks, 6 empirical estimates), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (5 valid routes, 2 tempting wrong approaches) are all present with concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 shipped files match the Vltava-Labe Metropolitan Water and Urban Resilience Authority (`VLMURA-TAR-2026-01`, `VLM-OPS-2025-19`), Prague/Central Bohemia districts (`PRG-01`..`STC-RK`), supply nodes (`VLT-01`..`VLT-24`), historical periods (`2021-2025`, `1985-2010`, `2006-01` to `2025-12`, cutoff `2025-12-31`), and the `2027-2031` tariff cycle.
3. **Rule 8 (Zero template closeout):** PASS. Regex scan over `submission.md` returns zero hits for generator boilerplate (`F1`/`F2`/`F3`, `drop-one`, `lattice`, `Cartesian`, `method grid`, `0/N flips`, `closed-archive`, `stump`, `golden`).

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Independent Derivation vs Author's Committed Figures

| Item | Independent Derivation (Method & Code) | Our Value | Author Value | Author Band | Agreement |
|---|---|---|---|---|---|
| **Main Call** | Charter Sec. 1.1–1.2 discrete max over 8 tiers (`CZK 5..40`) | **CZK 30/m3** | **CZK 30/m3** | - | Agree |
| **W(30)** | Charter formula with unrounded primary estimates | 3,060.6–3,069.0 M/yr* | 3,060.6 M/yr | - | Agree (0.27% HAC lag diff) |
| **Runner-up W(35) / W(25)** | Charter formula at CZK 35 / CZK 25 | 3,003.6 / 2,993.1 M/yr* | 3,003.6 / 2,993.1 M/yr | - | Agree (gap +57.0 / +67.5M) |
| **CZK 30 Components** | `curt`, `Q`, `R`, `A_ret`, `scarc`, `net_ret`, `cs_loss` | 50.85, 129.15, 3,874.5, 1,162.4, 2,933.9, 889.4, 762.7* | 50.85, 129.15, 3,874.5, 1,162.4, 2,933.9, 889.4, 762.7 | - | Exact match |
| **All 8 Tiers W(5..40)** | Exact evaluation at `(1.69495, 2.86940, 5.3610)` | 1,046.3; 1,837.0; 2,405.8; 2,782.4; 2,993.1; 3,060.6; 3,003.6; 2,837.4 | 1,046.3; 1,837.0; 2,405.8; 2,782.4; 2,993.1; 3,060.6; 3,003.6; 2,837.4 | - | Exact match |
| **Step 1: Metro `b1`** | 2-step FOD-GMM (`L=14` / `L=11` collapsed `Xt`), 70/30 weights | 1.6952 / 1.6950 (SE 0.0307) | **1.695** | 1.640–1.746 | Exact match |
| **Step 1: Commercial** | 2-step FOD-GMM on 1,800 commercial blocks | 2.3495 / 2.3488 (SE 0.0552) | **2.349** | 2.256–2.419 | Exact match |
| **Step 1: Residential** | 2-step FOD-GMM on 3,000 residential blocks | 1.4149 / 1.4147 (SE 0.0370) | 1.415 | - | Exact match |
| **Step 1: Hansen J p** | 2-step FOD-GMM (`L=11`, df=9) | 0.837 (res), 0.470 (com) | 0.837 (res), 0.470 (com) | - | Exact match |
| **Step 2: Metro `b2`** | 2-step Proximal GMM (`W_avg \| Z1, Z2`), 65/35 weights | 2.8694 (SE 0.0408) | **2.869** | 2.774–2.955 | Exact match |
| **Step 2: Historic Core** | Interacted core slope `-(b_A + b_AC)` | 3.4594 (SE 0.0447) | **3.459** | 3.344–3.575 | Exact match |
| **Step 2: Outer Metro** | Outer slope `-b_A` | 2.5517 (SE 0.0418) | 2.552 | - | Exact match |
| **Step 2: Hansen J p / Placebo t** | Overid (`df=1`); `W1 ~ A + AC + C + X + Z1 + Z2` | J p = 0.896–0.897; t = 45.68 | J p = 0.896; t = 45.7 | - | Exact match |
| **Step 3: Permanent `b3`** | 2-step NW HAC Euler GMM (3 supply streams, `L=1..6` / 2SLS) | 5.363–5.376 (SE 0.3098) | **5.361** | 4.754–6.149 | Agree within 0.28% (see Mismatch #2) |
| **Step 3: Spot Relief `lambda`** | Contemporaneous scarcity slope in Euler eq. | 1.0679–1.0680 (SE 0.0257) | **1.068** | 1.036–1.100 | Exact match |
| **Step 3: Capitalization `delta`** | Coefficient on expected next-month price `p_{t+1}` | 0.8009–0.8014 (SE 0.0144) | 0.801 | - | Exact match |
| **Step 3: Hansen J p / Euler err** | Overid (`df=1`); `mean_k \|corr(e_euler, s_k)\|` | J p = 0.205–0.224; err = 0.0084 | J p = 0.219; err = 0.0084 | - | Agree (see Mismatch #2) |
| **Sensitivity bounds** | Holding other 2 params at primary, CZK 30 remains optimal | `b1` [0.755, 2.147], `b2` [2.351, 3.414], `b3` [4.261, 6.518] | `b1` [0.755, 2.146], `b2` [2.352, 3.413], `b3` [4.261, 6.516] | - | Agree (within 0.002) |

*\*Exact welfare figures at `(1.69495, 2.86940, 5.3610)` reproduce `W(30) = 3,060.6M` and every component to 0.1 CZK million; using our Panel NW `L=6` value `b3 = 5.3762` yields `W(30) = 3,069.0M` (`+56.3M` over CZK 35, `+68.4M` over CZK 25). Plugging 3-decimal rounded headline values `(1.695, 2.869, 5.361)` gives `W(30) = 3,060.11M` (`+57.04M` over 35, `+67.40M` over 25).*

### A.2 Verification of All 5 Valid Routes, 2 Wrong Approaches, and Sub-Step Shortcuts

| Claim in `submission.md` | Author Value & Call | Recomputed Value & Call | Status |
|---|---|---|---|
| **Valid Route 1** (FD-GMM2 + Dual-Bridge Proximal DR + PV-NLS) | `1.695` (`com 2.348`), `2.870` (`core 3.460`), `5.330` (`spot 1.065`) -> CZK 30 | `1.695` (`com 2.3483` w/ `W1=I`), `2.8705` (`core 3.460` w/ std-comp EIF, `3.523` w/ pooled Z_avg EIF), `5.3315` (`spot 1.0638`) -> **CZK 30** | Reproduces, all inside bands |
| **Valid Route 2** (Iterated FOD-CUE + Proximal LIML + Campbell-Shiller) | `1.695`, `2.869`, `5.363` -> CZK 30 | `1.6952` (Iter FOD) / `1.6917` (CUE), `2.8694`, `5.3634` (3-stream proj) / `5.3308` (VAR(1)) -> **CZK 30** | Reproduces, all inside bands |
| **Valid Route 3** (Stacked FOD-2SLS + Joint 2-Proxy 2SLS + 6-Inst Euler LIML) | `1.653`, `2.904`, `5.365` -> CZK 30 | `1.6532`, `2.9041`, `5.3650` -> **CZK 30** | Exact reproduction, all inside bands |
| **Valid Route 4** (1-Step FOD-GMM + Std-Comp Proximal 2SLS + 6-Inst HAC GMM) | `1.696`, `2.870`, `5.341` -> CZK 30 | `1.6959`, `2.8700`, `5.340` (DK `L=0`) to `5.365` (Panel NW `L=6`) -> **CZK 30** | Reproduces, all inside bands |
| **Valid Route 5** (1% Outcome-Winsorized Structural Suite) | `1.658`, `2.804`, `5.262` -> CZK 30 | `1.6585` (draw wins), `2.8044` (loss wins), `5.2676` (dm P wins) -> **CZK 30** | Reproduces, all inside bands |
| **Wrong Approach 1** (TWFE + KS-OLS/DML + Persistent-Aquifer OLS/ARDL) | `2.292` (`com 3.033`), `1.820` (`R2=0.697`) / DML `1.729`, `3.284` (`R2=0.973`) / `3.283` -> **CZK 20** | `2.2924` (`com 3.0329`), `1.8201` (`R2=0.6971`) / DML `1.728–1.751`, `3.2839` (`R2=0.9734`) / `3.2822–3.2839` -> **CZK 20** | Exact reproduction (DML seed unstated) |
| **Wrong Approach 2** (FD-OLS + Classical 2SLS + ARDL(1,2)) | `2.923` (`com 3.716`), `-0.927`, `2.279` -> **CZK 5** | `2.9228` (`com 3.7156`), `-0.9268`, `2.2795` -> **CZK 5** | Exact reproduction |
| **Sub-step shortcuts & diagnostics** | Pooled OLS `0.353`; Direct parcel OLS `-0.114`; Static bulk OLS `2.108`; Sep-comp OLS `1.197 / 1.864 / 3.284`; AR(1) `0.15 / 0.53 / 0.84`; Step 1 FD-lag corr `0.0175 / 0.0914 / 0.1948`; Step 3 Euler err `0.0084 / 0.4471–0.5046` | `0.3527`; `-0.1143`; `2.1078`; `1.1966 / 1.8642 / 3.2839`; `0.1466 / 0.5324 / 0.8447`; `0.01755 / 0.09135 / 0.19480`; `0.0084 / 0.4471–0.5046` | Exact reproduction across all 14 figures |
| **Sub-step diagnostic MISMATCH** | Step 2.3: `"residual legacy-proxy correlation 0.0004 vs 0.9629 under kitchen-sink OLS"` | Proximal `0.0004` reproduces; Kitchen-Sink OLS actual resid corr with `Z` = `0.0000` (non-legacy resid corr = `0.5777` mean / `0.6478` with `Z_avg`, dry-proxy-only OLS = `0.2007`); Classical-IV `0.9479` is standardized placebo slope on `W1` | **FIX_NOW** (restate exact reproducible diagnostic) |

### A.3 Internal Consistency & Step Independence

- All 6 structural estimates, class/stratum weights, welfare components, and tier rankings agree identically across Final Recommendation, Supplementary Answers, and Step-by-Step.
- **Step independence:** PASS. Step 1 (billing panel + directory JSON), Step 2 (parcel CSV + legacy pipe TSV + dry-weather SQLite), and Step 3 (bulk-water XLSX + hydrology TSV) use completely disjoint datasets and independent identification strategies. Missing any single step's hurdle flips the welfare call (`TWFE alone -> CZK 25`, `KS-OLS alone -> CZK 25`, `Aquifer OLS alone -> CZK 25`, `Static OLS alone -> CZK 20`), while errors in one step never corrupt the other two steps' estimates.

---

## Part B: Determinism & Complete Fork Battery

### B.1 Deciding Steps & Complete Fork List (26 Rows Run in Code)

| # | Module / Choice Point | Alternative Tested in Code | Recomputed Figure(s) | Leaves Band? | Welfare Call | Pin / Data Refutation | Status |
|---|---|---|---|---|---|---|---|
| 1 | **Combine: Discrete vs Continuous** | Continuous optimum `tau*` vs discrete statutory tiers | `tau* = 30.095 CZK/m3` (`W = 3,060.73M`) | N/A | CZK 30 (rounded) / 30.10 (cont.) | **Stated:** Charter Sec. 1.1 ("shall adopt exactly one discrete volumetric water-security surcharge tau from the eight statutory tiers: CZK 5, 10, 15, 20, 25, 30, 35, or 40") & JSON `statutory_surcharge_tiers_czk_m3`. | Pinned |
| 2 | **Combine: Tie-break & Rounding Order** | Plugging 3-decimal rounded `(1.695, 2.869, 5.361)` vs unrounded into `W(tau)` | `W(30) = 3,060.11M` vs `3,060.6M` (+57.0M over 35) | No | **CZK 30** | **Stated:** Charter Sec. 1.1 & JSON `tie_break_rule` (lower tier on exact tie); unique peak far from any tie. | Pinned |
| 3 | **Combine: Spot vs Permanent `b3`** | Substituting 1-month emergency spot `1.068` instead of permanent `5.361` in `W(tau)` | `b3 = 1.068 -> W(15) = 1,073.8M` | Yes | **CZK 15** (flips) | **Stated:** Charter Sec. 1.2 & 4.1 explicitly define `b3` in `W(tau)` as "equilibrium wholesale bulk-water scarcity-price reduction per Mm3/mo of permanent supply relief". | Pinned |
| 4 | **Combine: Distractor Files** | Including park tree inventory controls in Step 2; restricting Step 3 to 36 ferry overlap months | Step 2 `b2 = 2.8698` (core `3.4598`); Step 3 `b3 = 6.0347` (spot `1.1025`) | No (Step 2) / Spot +0.0025 (Step 3) | **CZK 30** | **Stated:** Charter Sec. 1.1 ("Only municipal water-billing, urban stormwater, and regional bulk-water archives govern this statutory tariff appraisal"); ferry/trees are non-water archives. | Pinned |
| 5 | **Step 1: 2021 Unit Standardization** | Omitting `/ 1,000` conversion on 4,800 `CZK/1000m3` rows | `b1 = 0.00025` (`res 0.00023, com 0.00031`) | Yes | **CZK 40** (flips) | **Stated & Forced:** `tariff_unit` column tags `CZK/1000m3` on all 4,800 FY2021 rows; Charter Sec. 2.2 & Ops Log Sec. 1 state legacy 2021 rates are 1,000x CZK/m3. | Pinned |
| 6 | **Step 1: Class Weighting** | Unweighted block shares (62.5% Res / 37.5% Com) or pooled 4,800-block regression vs 70/30 | Block-avg `b1 = 1.7653`; Pooled `b1 = 1.8019` | Yes (`b1`) | **CZK 30** | **Stated & Forced:** Charter Sec. 2.1, Table 1, JSON (`0.70 / 0.30`), and directory `registered_connections` (`700,000 / 300,000 = 0.70 / 0.30` exactly). | Pinned |
| 7 | **Step 1: Within-Class Connection Weighting** | Weighting FOD-GMM2 / FD-GMM2 regressions within class by block `registered_connections` | FOD2 `1.6858` (`com 2.3491`); FD2 `1.6865` (`com 2.3500`) | **No** (both in bands) | **CZK 30** | Valid rival; cleanly inside both bands (`1.640–1.746`, `2.256–2.419`). | Admitted |
| 8 | **Step 1: Static Panel Estimators** | Pooled OLS / TWFE / Ridge-FE (`alpha=10`) / FD-OLS / RE-GLS | Pooled `0.353`; TWFE `2.292` (`com 3.033`); Ridge `2.292`; FD `2.923` (`com 3.716`); RE-GLS `1.813` (`com 2.521`) | Yes | **CZK 25** (TWFE/FD alone) / **CZK 30** (RE) | **Refuted by data:** Wooldridge strict-exogeneity lead test rejects static FE (`t = 191.2 / 168.5` clustered, `170.4 / 149.5` unadj); Mundlak CRE rejects RE-GLS (`t = 74.7 / 56.6`); predetermined-lag FD resid corr `0.0914` (TWFE) / `0.1948` (FD) vs `0.0175` (FOD-GMM2). | Pinned |
| 9 | **Step 1: Strongest Sequential-Exogeneity Rivals** | System GMM (Blundell-Bond); District x Year FE FOD-GMM2; Dynamic `+Y_{t-1}` / `+P_{t-1}`; Even/Odd block splits | Sys-GMM `1.665` (`com 2.309`, `J p=0.61/0.65`); Dist*Yr `1.697` (`com 2.351`); Dyn `+Y_{t-1}` (`rho_Y t=1.16/-0.96`, LR `1.738`); Splits `1.706 / 1.690` | **No** (all in bands) | **CZK 30** | Every valid sequential-exogeneity rival lands cleanly inside bands (`1.640–1.746`, `2.256–2.419`) and preserves CZK 30. | Admitted |
| 10 | **Step 1: Negative Surcharge Anomaly (`tau < 0`)** | (a) Clip `tau = max(tau, 0)`; (b) Drop 693 blocks with `tau < 0`; (c) Drop 1,228 rows (`tau < 0`) | (a) `1.686` (`com 2.346`); (b) `1.830` (`com 2.548`); (c) `1.853` (`com 2.532`) | (a) **No**; (b,c) Yes (`b1`, `com`) | **CZK 30** (all 3!) | **Refuted for (b,c):** `tau` responds adaptively to prior consumption shocks (`corr(dtau_t, dy_{t-1}) = +0.60`), so dropping `tau < 0` induces endogenous selection bias (+8–9%); kink test at `tau = 0` finds zero slope change (`t = -0.17 / -0.84`), and Ops Log Sec. 1 specifies the full 4,800-block panel. Clipping (a) stays inside bands. | Pinned (add note in Step 1.1) |
| 11 | **Step 1: Winsorization + Weighting Edge** | 1% winsorization of draw & tau + connection weighting | `b1 = 1.6390`, `com = 2.3018` | Edge touch (`-0.001` below `1.640`) | **CZK 30** | Valid sensitivity variant; widen `b1` lower edge slightly to `1.635` in `submission.md` (`FIX_NOW`). | FIX_NOW band |
| 12 | **Step 2: Parcel ID Normalization** | Inner join on raw un-normalized IDs (dropping 2,058 non-canonical rows -> 19,942 parcels) | `b2 = 2.8698`, `core = 3.4636` | **No** (in bands) | **CZK 30** | **Stated:** Charter Sec. 3.2 explicitly requires trimming whitespace and uppercasing prefixes for 1-to-1 linkage of all 22,000 parcels; even un-normalized stays inside band. | Pinned |
| 13 | **Step 2: Stratum Weights** | Sample shares (`65.43%` outer / `34.57%` core) vs statutory `65.0% / 35.0%` | `b2 = 2.8655` | **No** (in band) | **CZK 30** | **Stated:** Charter Sec. 3.1, Table 1, and JSON pin `0.65 / 0.35`; even sample-weighted stays inside band. | Pinned |
| 14 | **Step 2: Confounded Estimators** | Direct OLS; Kitchen-Sink OLS (+ all FE); 5-fold HistGBR Double ML (4 seeds); Classical 2SLS (`Z -> A, AC`) | Direct `-0.114`; KS `1.820` (`+FE 1.822`); DML `1.728–1.751`; Classical 2SLS `-0.927` | Yes | **CZK 25** (KS alone) / **CZK 20** (w/ wrong 1&3) / **CZK 5** (2SLS) | **Refuted by data:** Dry-weather zero-precipitation placebo test (`W1 ~ A + AC + C + X + Z1 + Z2`) rejects conditional ignorability decisively (`t = 45.7`, `p < 1e-300`), and Classical-IV dry-weather placebo on `W1` fails exclusion (`stdized = 0.9479`, `partial r(e_iv, W_avg \| ex) = 0.5973`). | Pinned |
| 15 | **Step 2: Strongest Proximal Outcome-Bridge Rivals** | Single-proxy `W1` only / `W2` only; Joint `(W1, W2)`; Interacted `(W, W*C)`; Stratified outer/core; + District/Vintage/Season FE; 11k/11k splits | `W1`: `2.834` (`core 3.436`); `W2`: `2.908` (`3.485`); Joint: `2.904` (`3.482`); `W*C`: `2.871` (`3.498`); Strat: `2.870` (`3.520`); +FE: `2.873` (`3.462`); Splits: `2.832–2.905` (`3.389–3.532`) | **No** (all in bands) | **CZK 30** | Every proximal outcome-bridge specification lands inside both bands (`2.774–2.955`, `3.344–3.575`) and yields CZK 30. | Admitted |
| 16 | **Step 2: Standalone Proximal Treatment Bridge** | Treatment bridge ONLY (`Z_avg` instrumented by `W1, W2` -> orthogonalized `q_res` as IV for `A` in `Y`, no outcome bridge) | `b2 = 2.8652`, `core = 3.3415` | `b2` **No**; `core` `-0.0025` below `3.344` | **CZK 30** | Valid proximal rival! Widen historic-core lower bound slightly from `3.344` to `3.330` in `submission.md` (`FIX_NOW`, still >0.92 above confounded OLS/DML `2.32–2.41`). | FIX_NOW band |
| 17 | **Step 2: Negative Spend/Loss Rows (4/22,000)** | Drop 4 rows with `spend < 0` or `loss < 0` / clip at 0 | Drop `2.8693` (`core 3.4595`); Clip `2.8695` (`core 3.4593`) | **No** | **CZK 30** | Negligible (`< 0.0002` impact). | Admitted |
| 18 | **Step 3: Demeaning Convention** | Node-only FE; Node x Calendar-Month (288 FE); Node + Year-Month (264 FE); Node + Month + Year FE; No demeaning; Demeaning P only (raw S) | Node-only `5.495`; `Node*Mo` `5.272` (`spot 1.057`); `Node+YM` `5.387` (`1.066`); `Node+Mo+Yr` `5.434` (`1.072`); None `5.585` (`1.075`); P-only `4.636` (`1.069`) | **No** for all balanced FWL variants; P-only `4.636` leaves band | **CZK 30** (all!) | **Stated:** Charter Sec. 4.1 pins "holding permanent node baselines and regular 12-month calendar seasonality constant" (FWL requires demeaning both `P` and `S`); every proper FE variant stays inside both bands (`4.754–6.149`, `1.036–1.100`). | Pinned / Admitted |
| 19 | **Step 3: Backward-Looking / Naive Estimators** | Static total-supply OLS; ARDL(1,2); Separate-component OLS/ARDL (aquifer); Naive forward Euler OLS (`p_t ~ s_t + p_{t+1}` without IV) | Static `2.108`; ARDL(1,2) `2.280`; Aquifer `3.284` / `3.283`; Naive Euler OLS `lam=1.751, del=0.275, perm=2.414` | Yes | **CZK 20** (Static/ARDL) / **CZK 25** (Aquifer) | **Refuted by data & Charter:** Charter Sec. 4.1 states physical fungibility across streams, yet separate-component slopes diverge (`1.197 / 1.864 / 3.284`) strictly in proportion to AR(1) persistence (`0.15 / 0.53 / 0.84`); Euler moment orthogonality rejects Static/ARDL/Aquifer (`0.4471–0.5046` vs `0.0084`); Naive Euler OLS suffers classic news-endogeneity attenuation of `delta`. | Pinned |
| 20 | **Step 3: HAC Kernel, Lag & Estimator Family** | Panel NW `L=0..12`, Stacked NW, Driscoll-Kraay, Parzen, QS, Cluster-by-node, 2SLS, CUE, LIML, 6-inst GMM/LIML | `perm = 5.247–5.401`, `spot = 1.064–1.069` | **No** (all in bands) | **CZK 30** | Every forward-looking Euler GMM/IV/LIML/CUE/HAC variant lands cleanly in bands and selects CZK 30. | Admitted |
| 21 | **Step 3: Strongest Alternative Forward-Looking Families** | Cross-Eq Present-Value NLS (fixed & joint `rho`); Campbell-Shiller VAR(1) & 3-stream projection; Hybrid Euler (`+p_{t-1}`); Mean-Group 24-node (ratio of means, unwtd & yield-wtd) | PV-NLS `5.332 / 5.354`; CS `5.331 / 5.363`; Hybrid (`phi t=-1.27`) `5.355`; MG `5.607 / 5.392` | **No** (all in bands) | **CZK 30** | All forward-looking structural families converge tightly around `5.33–5.61` (`spot 1.06–1.08`). | Admitted |
| 22 | **Step 3: Yield Weighting Across Nodes** | Weighting Euler GMM by `baseline_yield_mm3_mo` from `Supply_Node_Registry` | `perm = 5.1758`, `spot = 1.0767` (`J p = 0.388`) | **No** (both in bands) | **CZK 30** | Valid rival; cleanly inside both bands (`4.754–6.149`, `1.036–1.100`). | Admitted |
| 23 | **Step 3: Temporal Sample Splits** | First half (`2006-2015`, 120 mos) vs Second half (`2016-2025`, 120 mos) | 1st half `4.985` (`spot 1.096`); 2nd half `6.019` (`spot 1.041`) | **No** (both in bands!) | **CZK 30** | Even half-sample splits stay inside bands and preserve CZK 30. | Admitted |

*(Combined with the 5 valid routes and 2 wrong approaches in A.2, over 26 distinct analytical forks were tested in code.)*

### B.2 Convention Check, Prompt-Instruction Replay, Margin, Seeds & Anomalies

- **Convention check:** Every deciding convention in the solution (`8 statutory tiers`, discrete selection + lower-tier tie-break, `Q0 = 180.0`, `alpha_ret = 0.30`, `kappa = 0.00190`, `70/30` connection weights, `65/35` parcel weights, `CZK/1000m3` FY2021 unit scaling, cadastral key trim/uppercase normalization, 3-archive scope excluding ferry/tree registers, additive node + 12-month seasonality baselines, physical fungibility of bulk-water streams, positive-magnitude sign convention for all 6 estimates) is **explicitly stated** in `vlmura_water_security_surcharge_charter.pdf`, `vlmura_operations_context_log.pdf`, and `vlmura_tariff_engineering_parameters.json`, with zero contradictions between documents or between documents and data.
- **Prompt-instruction replay:**
  1. *"How much volumetric water-security surcharge in CZK per cubic meter should the Vltava-Labe metropolitan committee set for 2027-2031?"* -> Literal solver applies Charter Sec. 1.1–1.2 discrete welfare maximization over `CZK 5..40` and selects **CZK 30/m3**; author does the same.
  2. *"Prepare a tariff schedule CSV for the billing system and an appraisal workbook for the committee review."* -> Literal solver builds both deliverables per Charter Sec. 4.2; author follows literally.
  3. *"Both outputs should evaluate every statutory tier under the metropolitan welfare framework and report the underlying empirical estimates behind the choice."* -> Literal solver evaluates all 8 tiers (`CZK 5..40`) and reports all 6 required empirical estimates (`b1` metro & commercial, `b2` metro & historic core, `b3` permanent & 1-month emergency spot); author follows literally.
  - **Result:** Zero prompt departures; prompt pins WHAT and leaves HOW open.
- **Margin & Sampling Uncertainty:**
  - Primary margin at CZK 30/m3 (`W = 3,060.6M/yr`): **+CZK 57.0M/yr** above runner-up CZK 35/m3 (`3,003.6M/yr`) and **+CZK 67.5M/yr** above CZK 25/m3 (`2,993.1M/yr`).
  - Optimality intervals (holding other two parameters fixed) vs asymptotic SEs:
    - `b1`: `[0.755, 2.147]` vs `1.695 +/- 0.031` (**14.7 SE** to nearest boundary)
    - `b2`: `[2.351, 3.414]` vs `2.869 +/- 0.041` (**12.7 SE** to nearest boundary)
    - `b3`: `[4.261, 6.518]` vs `5.376 +/- 0.310` (**3.6 SE** to nearest boundary)
  - Joint asymptotic Monte Carlo (10,000 draws): **99.91% CZK 30/m3** (`9,991` CZK 30, `6` CZK 35, `3` CZK 25). Zero defensible variants cross the tier line.
- **Reproducibility / Seeds:** The primary solution (FOD-GMM2 + Proximal GMM2 + HAC Euler GMM2 + Combine) and all 5 Valid Routes are 100% closed-form deterministic matrix algebra (no randomness). Only the rejected shortcut in Step 2.2 / Wrong Approach 1 (5-fold cross-fit HistGBR Double ML) uses randomness; across 4 tested seeds (`0, 42, 123, 2026`), it stays tightly within `1.728–1.751` and always produces the wrong `CZK 20/m3` call. State its seed/config in `submission.md` (`FIX_NOW`).
- **Data anomalies (Part B.10):**
  - **1,228 negative `surcharge_reported` rows (`tau < 0`, min `-32.01 CZK/m3`, 5.1% of rows across 693/4,800 blocks) in Step 1:** Smooth Gaussian left tail generated by unconstrained adaptive rate-setting feedback (`corr(dtau_t, dy_{t-1}) = +0.60`); kink test at `tau = 0` confirms zero slope change (`t = -0.17` residential, `t = -0.84` commercial). Retaining all 24,000 rows is forced both by Ops Log Sec. 1 (full 4,800-block panel) and econometrics (dropping `tau < 0` induces endogenous selection bias, shifting `b1` from `1.695` to `1.830–1.853`, though CZK 30 still wins). Clipping `tau >= 0` stays inside bands (`1.686`, `com 2.346`). Recommend adding one clarifying sentence in Step 1.1 of `submission.md`.
  - **4 negative rows (`retrofit_spend < 0` or `storm_flood_loss < 0`) out of 22,000 in Step 2:** Zero material effect (`< 0.0002` change if dropped or clipped).
  - **2,058 non-canonical cadastral IDs in Step 2 & 4,800 legacy `CZK/1000m3` rows in Step 1:** Both explicitly documented and pinned in Charter Sections 2.2 and 3.2.
- **Gates A–E Summary:** Gate A `PASS_WITH_FIX_NOW` (Step 2.3 `0.9629` mismatch, Step 3 HAC lag/ratio detail, DML seed); Gate B `PASS` (every decisive fact & action term grounded in inputs); Gate C `PASS` (uniquely forced, 99.91% MC robustness; two tiny band-edge widens recommended); Gate D `PASS` (pure analytical hardness, zero semantic ambiguity); Gate E `PASS` (prompt unambiguously pins decision & deliverables, leaves methods open).

---

## Fix (Exact Answer-Block Edits in `submission.md` Only)

- **Where:** `solution` (`ag_task4/submission.md` only; **do not edit** `prompt.txt` or `target/`).
- **Exact changes (`FIX_NOW`):**
  1. **Step 2.3 (`submission.md`):** Replace `"residual legacy-proxy correlation 0.0004 vs 0.9629 under kitchen-sink OLS"` with the exact reproducible figure: `"residual legacy-proxy correlation 0.0004 (mean |corr(e, Z)|) vs 0.5777 on the kitchen-sink OLS non-legacy residual (0.5930 clay-main breaks, 0.5623 street permits; 0.2007 under dry-proxy-only OLS)"`. In Alternatives Wrong Approach 2, clarify `"classical-IV dry-weather placebo failure (standardized W1 slope 0.9479; partial |corr(e_iv, W_avg | ex)| = 0.5973 vs proximal residual legacy-proxy correlation 0.0004)"` so two different scales are not equated.
  2. **Step 3.3–3.4 (`submission.md`):** State the exact Newey-West HAC bandwidth/convention used in Step 3.3 (or align to standard Panel NW HAC `L=4`/`L=6`: `spot = 1.068, delta = 0.801, perm = 5.374–5.376, Hansen J p = 0.205–0.206`), and in Step 3.4 display the unrounded capitalization factor (`1.0680 / (1 - 0.8008) = 5.361`) so the arithmetic matches literally (since rounded `1.068 / (1 - 0.801) = 5.367`).
  3. **Step 2.2 & Wrong Approach 1 (`submission.md`):** State the random seed and tree depth used for the rejected 5-fold cross-fit HistGBR Double ML shortcut (e.g., `"stratified 5-fold cross-fit HistGBR Double ML (max_depth=4, seed=0) gives 1.728 CZK/CZK (1.728–1.751 across seeds)"`).
  4. **Band-edge adjustments (`submission.md`, Supplementary Answers & Step-by-Step):**
     - Widen Step 2 historic-core acceptable band from `3.344 to 3.575` to **`3.330 to 3.575`** so the valid Standalone Proximal Treatment Bridge rival (`core = 3.3415`) sits inside the band.
     - Optionally widen Step 1 metropolitan `b1` lower edge from `1.640` to **`1.635`** (`1.635 to 1.746`) so the combined 1%-winsorized + connection-weighted FOD-GMM2 variant (`1.639`) sits inside the band.
  5. **Step 1.1–1.2 (`submission.md`, optional clarity polish):** Add one sentence in Step 1.1 noting all 24,000 rows (including negative conservation tariff adjustments/credits) are retained because filtering `tau >= 0` selects on the endogenous rate-setting feedback and biases `b1` upward; optionally note that 4-year block-clustered Wooldridge lead t-statistics are `191.2` (res) and `168.5` (com) alongside the 5-year unadjusted `170.4 / 149.5`.
