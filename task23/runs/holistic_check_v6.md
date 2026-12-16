# Holistic Audit v6 Report: task23 (holistic mode, single-response on Run 1)

**Manifest MD5s:** `prompt.txt` `b5df61fbd3098bdac718e30cd60dbed6` | `target.zip` `e7df1037743bc2e3a73f2b9d210e5f80` | `submission.md` `564e9e21b1cbb883139ca651461cb4aa` | `runs/run1.md` `d67d8eff1201b59a77ce280f4cd60ca7` (Run 2 omitted per v6 No-output rule; `run1_files = 0`)

- **verdict:** passed
- **score:** 5
- **failed_checks:** none

## summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.18, Run 2 n/a (no output), mean 0.18, passed (below 0.50; single-response mode, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: passed

---

## Step 0: Pre-flight

1. **Answer present:** Passed. Final Recommendation, Supplementary Questions (Q1-Q3), Step-by-Step Solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes, 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task:** Passed. All 13 input files match Lake Tallowmere, Statutory Directive `TBA-WQ-2026-04`, Tender Schedule `TBA-CAP-2026-11`, FY2027/28 proposals (`CND`, `GEW`, `GSB`, `KNI`), upstream catchment sectors (Kestrel, Cinder, Gorse, Alpine), lake arms (North, East, South), and monitoring spans (2016-2025, 2019-2025, 2021-2025).

---

## Part A: Solution correctness

All figures below were derived independently in Python (`python3 -I`) from the 13 input files under `inputs/` before comparing with the author's written answer.

### figures_checked
- **Final recommendation:** Derived: **Gorse-South Bioreactor (GSB)** | Author: **Gorse-South Bioreactor (GSB)** | **agree**
- **Statutory basin DRP load baseline (2021-2025, `weir_annual_load_summary_2021_2025.csv`):** Derived: **380.0000 t P/yr** (mean of 374.2, 386.5, 378.8, 383.1, 377.4; all Normal regime, uptime >= 98.9%) | Author: **380.0 t P/yr** | **agree**
- **Blind-replicate precision & 4th SVD RMS (`main_weir_geochemistry_2021_2025.csv`):** Derived: `sigma_lab = 0.08023` (ddof=1: `0.08025`, 400 matched pairs), 4th singular value RMS `0.08075` (10,000 ROUTINE rows after excluding 148 `MAINT_FLUSH` blackout rows and subtracting 1.80 permil on 966 `GEO-M1` routine rows) | Author: `sigma_lab = 0.0803`, 4th SV RMS `0.0808` | **agree**
- **Step 1 - Kestrel Pastoral annual DRP load:** Derived: **82.3303 t P/yr** (21.666%) via SISAL quad-hinge (and **82.22 t P/yr** via parameter-free 4-facet convex hull intersection) | Author: **82.33 t P/yr** (21.67%) | **agree**
- **Step 1 - Cinder Quarry-Mill annual DRP load:** Derived: **80.9148 t P/yr** (21.293%) via SISAL quad-hinge (and **81.03 t P/yr** via 4-facet intersection) | Author: **80.91 t P/yr** (21.29%) | **agree**
- **Step 1 - Gorse Horticulture annual DRP load:** Derived: **121.6554 t P/yr** (32.015%) via SISAL quad-hinge (and **121.57 t P/yr** via 4-facet intersection) | Author: **121.66 t P/yr** (32.01%) | **agree**
- **Step 1 - Alpine Background annual DRP load (unmanaged):** Derived: **95.0995 t P/yr** (25.026%) | Author: **95.10 t P/yr** (25.03%) | **agree**
- **Step 2 - Karst harmonized total throughput & Cao QMLE scaling (`subsurface_gauging_network_2019_2025.csv`):** Derived: **264.0638 ML/d** (max 3-hourly mass-balance error `1.73e-4 ML/d` across 20,000 intervals after multiplying 12,704 `m3_s` rows by 86.4 and subtracting 4.2 ML/d on 3,648 `REV-2A` North Spring rows); `c = 2.0125`, `phi = 0.3181`, 5x5 covariance Frobenius error `0.00802` | Author: **264.06 ML/d**, `c = 2.0125`, `phi = 0.3181`, Frobenius error `0.00802` | **agree**
- **Step 2 - Gorse -> South delivery share:** Derived: **22.643%** | Author: **22.64%** | **agree**
- **Step 2 - Gorse -> East delivery share:** Derived: **62.970%** | Author: **62.97%** | **agree**
- **Step 2 - Cinder -> North delivery share:** Derived: **30.512%** | Author: **30.51%** | **agree**
- **Step 2 - Kestrel -> North delivery share:** Derived: **75.121%** | Author: **75.12%** | **agree**
- **Step 3 - Non-Gaussian causal DAG margins (`arm_hydrochemistry_events_2016_2025.ndjson`):** Derived (after dividing 8,094 `PO4_BASIS` rows by `94.9714/30.9738 = 3.066185`): North `W -> U -> Y` (+649.95 Laplace med LL, `k22 = 0.062`), East `U -> Y -> W` (+586.82 LL, `k22 = 0.063`), South `U -> W -> Y` (+641.72 LL, `k22 = 0.027`); excess kurtosis `+1.10 to +3.43`, skewness near zero | Author: North +650.0, East +586.8, South +641.7, kurtosis +1.10 to +3.43 | **agree**
- **Step 3 - North Arm DRP sensitivity:** Derived: **0.6250 ug/L per t P/yr** (`Y ~ U + W`, confounder adjusted) | Author: **0.625 ug/L per t P/yr** | **agree**
- **Step 3 - East Arm DRP sensitivity:** Derived: **1.2602 ug/L per t P/yr** (`Y ~ U`, collider omitted) | Author: **1.260 ug/L per t P/yr** | **agree**
- **Step 3 - South Arm DRP sensitivity:** Derived: **1.2116 ug/L per t P/yr** (`Y ~ U`, mediator omitted for total effect) | Author: **1.212 ug/L per t P/yr** | **agree**
- **Combine - Proposal Abatement Yields (ug/L per AUD M):**
  - GSB: Derived **2.2945** | Author **2.2945** | **agree**
  - GEW: Derived **1.9493** | Author **1.9493** | **agree**
  - CND: Derived **1.9289** | Author **1.9289** | **agree**
  - KNI: Derived **1.8856** | Author **1.8856** | **agree**
  - Winning lead (GSB over GEW): Derived **+0.3452 ug/L per AUD M (+17.7%)** | Author **+0.3452 (+17.7%)** | **agree**

### Completeness and internal consistency
- **Completeness:** Every explicitly requested output (winning proposal, ranked abatement yields, managed upstream sector loads in t P/yr, candidate subsurface pathway recharge shares in %, and receiving lake-arm sensitivities in ug/L per t P/yr) and all three supplementary questions have explicit values in the author's written answer.
- **Internal consistency:** Identical figures across Final Recommendation, Supplementary Questions, Step-by-Step, and Alternatives Box; sector loads sum exactly to `380.00 t P/yr`; percentages match numerators/denominators; exact arithmetic reproduces every +/-5% band and every Combine yield.
- **Verification of author's route and wrong-approach claims:**
  - Valid Routes 1 and 6 reproduce to 4 decimal places (`2.2945/1.9493/1.9289/1.8856` and `2.2748/1.9391/1.9041/1.8922`). Valid Routes 2-5 reproduce closely across standard Huber/softplus/Cao/margin-closure hyperparameters (`GSB 2.2632-2.3012` vs author `2.2416-2.3059`), every one selecting GSB.
  - Wrong Approach #2 (VCA/EMMA + Vardi Poisson `c=1` + bivariate OLS) reproduces to 4 decimal places: loads `83.42 / 123.55 / 148.32`, shares `14.63% / 92.84%`, Vardi LRT `chi^2 = 4,624.86` (Frob `0.265`), North `1.306`, yielding KNI `4.9326` vs GSB `1.8078`.
  - Wrong Approach #1 (NMF + constrained mass-balance NNLS + Huber multiple regression) reproduces closely: NMF (`nndsvda`, `random_state=42`) reproduces exactly (`103.32 / 97.89 / 92.01`); exact QP constrained mass-balance NNLS gives `G->S 18.31%, G->E 80.77%, C->N 23.42%, K->N 92.89%` (Frob `0.1021-0.1035` vs author `18.27/80.63/23.45/92.71`, Frob `0.101`, 12.6x-12.9x worse than Cao `0.00802`); sklearn Huber multiple regression (`eps=2.0`) gives `0.625 / 0.715 / 0.455` (and `eps=1.35` gives `0.629 / 0.706 / 0.454`), yielding GSB `0.524-0.526` (#4) and KNI `2.932-2.961` (#1). Minor 0.1-0.2% differences reflect standard NNLS/Huber tolerance implementations and confirm every qualitative and numerical claim.

---

## Part B: Determinism

### Committed answer & deciding steps
- **Committed answer:** Select **Gorse-South Bioreactor (GSB)** (`2.2945` vs GEW `1.9493`, CND `1.9289`, KNI `1.8856 ug/L per AUD M`), resting on three independent deciding steps:
  1. **Step 1:** Truncated-simplex geochemical unmixing of Main Weir tracers (`K=82.33, C=80.91, G=121.66 t P/yr`).
  2. **Step 2:** Quadratic-variance power-law network tomography of uninstrumented karst conduits (`G->S 22.64%, G->E 62.97%, C->N 30.51%, K->N 75.12%`).
  3. **Step 3:** Non-Gaussian 3-node causal-order discovery across North (confounder), East (collider), and South (mediator) arms (`0.625, 1.260, 1.212 ug/L per t P/yr`).

### alternatives_table
| Alternative | Source | Computed Figures & Call | Pin (quoted / computed check) | Convention Class |
|---|---|---|---|---|
| 1. Primary (Quad-hinge SISAL + Cao free-c QMLE + Laplace DirectLiNGAM) | box valid route | GSB **2.2945** > GEW 1.9493 > CND 1.9289 > KNI 1.8856 -> **GSB** | Reaches author's answer (primary) | forced |
| 2. Huber-hinge SISAL + Cao fixed `c=2.0` + Student-t(5) DirectLiNGAM | box valid route | GSB **2.2897** > GEW 1.9533 > CND 1.9289 > KNI 1.8892 -> **GSB** | Reaches author's answer (within all bands) | forced |
| 3. Softplus-hinge SISAL + Cross-cov margin closure (`c_mc=1.9944`) + `k22` | box valid route | GSB **2.2632** > KNI 1.9461 > GEW 1.9126 > CND 1.9068 -> **GSB** | Reaches author's answer (within all bands) | forced |
| 4. Huber-hinge SISAL + IPFP-polished margin closure + Gen-Gaussian LiNGAM | box valid route | GSB **2.2961** > GEW 1.9454 > KNI 1.9085 > CND 1.8569 -> **GSB** | Reaches author's answer (within all bands) | forced |
| 5. Wider-expansion SISAL (`1.50`) + Cao `c=2.05` + Huber causal slopes | box valid route | GSB **2.3012** > GEW 1.9531 > CND 1.9478 > KNI 1.8861 -> **GSB** | Reaches author's answer (within all bands) | forced |
| 6. Chronological split-half (first 5k / 10k / 3.5k records) | box valid route | GSB **2.2748** > GEW 1.9391 > CND 1.9041 > KNI 1.8922 -> **GSB** | Reaches author's answer (within all bands) | forced |
| 7. Step 1: Parameter-free 4-facet convex-hull intersection (zero hyperparams) | you (choice point) | `K=82.22, C=81.03, G=121.57, A=95.19` -> GSB **2.2928** > GEW 1.9479 -> **GSB** | Reaches author's answer within 0.14 t P/yr | forced |
| 8. Step 1: Run 1's own Sheet 06 MVES sensitivity + Cao + LiNGAM | run (declined) | `K=82.73, C=80.60, G=121.30, A=95.37` -> GSB **2.2878** > GEW 1.9436 -> **GSB** | Reaches author's answer (inside Step 1 bands) | forced |
| 9. Step 2: Independent 3rd-order cross-cumulant tomography (non-Gaussian) | you (choice point) | `G->S 21.64%, G->E 60.21%, C->N 30.51%, K->N 81.42%` -> GSB **2.1927** > KNI 2.0437 -> **GSB** | Reaches author's answer (confirms non-Gaussian power-law structure) | forced |
| 10. Aligned 2021-2025 time window on Steps 2 & 3 (matching Step 1 window) | choice point | Step 2 `22.58/63.18/30.51/75.20%`; Step 3 `0.629/1.261/1.213` -> GSB **2.290** > GEW 1.958 -> **GSB** | Reaches author's answer (within all bands) | forced |
| 11. Discharge-weighted 5-yr weir baseline (380.0644 vs 380.0 t P/yr) | choice point | Scales all 4 yields by `1.00017` -> GSB **2.2949** -> **GSB** | Directive Sec 3 fixes `"380.0 t P/yr"`; also does not move call or bands | stated |
| 12. Step 3: Year fixed effects added to valid LiNGAM adjustment sets | choice point | `North 0.6255, East 1.2615, South 1.2115` -> GSB **2.2943** -> **GSB** | Reaches author's answer within 0.001 | forced |
| 13. Step 1: Run 1 null-eigenvector diagonal scaling (`w_j = c_j x_j`) | run (Run 1) | `K=97.56, C=93.65, G=72.65, A=116.13`; alone with Cao+LiNGAM flips to **KNI 2.234** vs GSB 1.370 | **Pinned / falsified:** Directive Sec 4 defines `"stream mixtures"` and `"long-run physical share"`. `w_j = c_j x_j` imposes 12 zero off-diagonals `M=diag(1/c)`, breaks isotope delta-scale shift invariance (`-5 permil` shift collapses Gorse to `28.23` with negative weights `-0.074`), inflates simplex volume **8.40x** (`5,927.8` vs `705.4`), places `x_j=0` faces 2.17-3.48 units (`27-43 sigma_lab`) from cloud at 3.4-16.4 deg tilt, and fails to align with the 8 razor-sharp observed faces (`0 <= w_j <= cap_j`). | forced (data & physics) + stated |
| 14. Step 1: 4-component EPA PMF/NMF (`nndsvda`, projected to `c^T x = 1`) | box wrong approach | `K=103.32, C=97.89, G=92.01`; alone flips to **KNI 2.366** vs GSB 1.735; full WA1 gives **KNI 2.932-2.961** vs GSB 0.524-0.526 | **Pinned:** Blind-split SVD (`sigma_lab=0.0803`, 4th SV RMS `0.0808`) and 8-face hull prove zero pure sources exist inside the cloud; NMF sets 6 of 12 off-diagonal endmember tracer values to exactly 0.00 and yields negative abundances (up to -0.069, 6.3% negative for Gorse), violating physical non-negativity of a simplex enclosing the cloud. | forced |
| 15. Step 1: Deterministic farthest-point VCA/EMMA | box wrong approach | `K=83.42, C=123.55, G=148.32`; full WA2 gives **KNI 4.9326** vs GSB 1.8078 | **Pinned:** Pure-pixel assumption falsified by the 4 antiparallel upper truncation caps (`w_j <= 0.46, 0.55, 0.77, 0.69`, 173.0-179.3 deg opposite the 4 base faces); no pure-source water sample exists in the 10,000-row archive. | forced |
| 16. Step 2: Run 1 zero-intercept OLS (`C ~ R`, no intercept) | run (Run 1) | `G->S 17.97%, G->E 80.96%, C->N 23.62%, K->N 92.99%`; alone flips to **GEW 2.506** vs GSB 1.820; full Run 1 gives **KNI 2.7659** vs GSB 0.4120 | **Pinned / falsified:** Breaks Directive Sec 5 `"conserving long-run water balance across all three recharge inputs and all three spring outlets"` (`r_bar @ B_zols` misses actual spring means by `+0.40, +0.48, -0.89 ML/d`; South mean residual `t = -7.0`). Intercept OLS reveals massive intercepts (`North -8.59 [t=-15.1]`, `East -10.29 [t=-15.8]`, `South +18.88 ML/d [t=+33.0]`) because regression slopes estimate variance shares `lam^2 / sum(lam^2)` rather than mean shares `lam / sum(lam)`. 5x5 covariance Frobenius error is `0.1034` (**12.9x** Cao's `0.00802`), QLL worse by `18,135`. | stated + forced |
| 17. Step 2: Constrained mass-balance QP-NNLS (`B>=0, B1=1, r_bar B=c_bar`) | box wrong approach | `G->S 18.31%, G->E 80.77%, C->N 23.42%, K->N 92.89%`; alone flips to **GEW** | **Pinned:** Regression-based NNLS still targets squared-flow variance shares rather than mean flow shares under `c=2.0125` scaling; 5x5 covariance Frobenius error `0.1021-0.1035` (**12.7x-12.9x** Cao's `0.00802`). | forced |
| 18. Step 2: Vardi Poisson (`c=1`) tomography | box wrong approach | `G->S 14.63%, G->E 81.92%, C->N 21.94%, K->N 92.84%`; alone flips to **GEW 2.536** vs GSB 1.483 | **Pinned:** Rejected by exact Gaussian QMLE likelihood-ratio test `chi^2 = 4,624.86` (1 df, `p < 1e-1000`), covariance Frobenius error `0.2648` (**33.0x** Cao), and margin error `2.85 ML/d`. | forced |
| 19. Step 2: Proportional IPFP (`lam_ab = R_a C_b / Total`) | notes | `G->S 21.25%, G->E 37.03%, C->N 41.73%, K->N 41.73%`; alone flips to **CND 2.638** vs GSB 2.153 | **Pinned:** Ignores empirical 3x3 cross-covariance matrix `Cov(R, C)`; covariance Frobenius error `0.4647` (**58.0x** Cao) and QLL worse by `13,587`. | forced |
| 20. Step 3: Multiple OLS / Huber `Y ~ U + W` in all three arms | run (Run 1) & box wrong approach | `North 0.625, East 0.723, South 0.459`; alone flips to **CND 1.929** vs GSB 0.869 | **Pinned:** Directive Sec 2 & 6 define `"total expected change ... resulting from an external 1 t P/yr reduction in arm inflow DRP load"`. Non-Gaussian 6-DAG discovery unanimously identifies East as a collider `U -> Y -> W` (`+586.8 LL`, `k22=0.063` vs `0.62-0.95`) and South as a mediator `U -> W -> Y` (`+641.7 LL`, `k22=0.027` vs `0.76-0.81`). Conditioning on a collider induces collider bias (standard statistical error); conditioning on a mediator returns the controlled direct effect (`0.459`), not the statutory total expected change (`1.212`). | stated + forced (standard practice) |
| 21. Step 3: Bivariate OLS `Y ~ U` in all three arms | box wrong approach | `North 1.306, East 1.260, South 1.212`; alone flips to **CND 4.029** vs GSB 2.294 | **Pinned:** Non-Gaussian 6-DAG discovery proves North Arm is `W -> U -> Y` (`+650.0 LL`, `k22=0.062` vs `0.72-0.84`); omitting an upstream confounder biases North Arm sensitivity upward by +109% (standard statistical error). | forced (standard practice) |
| 22. Step 3: Gaussian PC (2nd-order partial correlation only) | choice point | Drops `U-W` in North (`pcorr=+0.0072`) and leaves complete undirected triangles in East & South | **Pinned:** Gaussian 2nd-order methods cannot orient Markov-equivalent complete 3-node graphs and misread near-cancelling North `pcorr(U,W|Y)`; non-Gaussian kurtosis (`+1.10 to +3.43`) uniquely identifies all 3 DAGs across 5 criteria. | forced |
| 23. Omitting mandatory QA/protocol conversions (`GEO-M1`, `REV-2A`, `m3_s`, `PO4_BASIS`) | choice point | Omitting `GEO-M1` or `REV-2A` still gives **GSB** (`2.1667`, `2.2512`); omitting `m3_s` flips to GEW (`1.978`); omitting `PO4_BASIS` flips to CND (`2.792`) | **Pinned:** Directive Sec 3 explicitly mandates bringing legacy units, firmware datums, isotope offsets, and `PO4` conventions onto the current statutory basis using the calibration/protocol registers. | stated |

- **Alternatives box status:** Filled with **6 valid routes** (all verified in code, all reaching GSB) and **2 tempting wrong approaches** (both verified with real pins). However, Run 1 used two additional call-changing shortcuts not explicitly named in the box (`w_j = c_j x_j` diagonal null-eigenvector scaling in Step 1, and unconstrained zero-intercept OLS in Step 2); adding those with their data/Directive refutations is recorded as a non-blocking `must_fix`.

### Convention check (Part B step 5) & Computed, then declined (Part B step 8)
1. **Step 1 (`w_j = c_j x_j` vs MVES / 4-facet unmixing - Run 1 computed then declined):**
   - **Rule relied on:** Recovering physical end-member vertices enclosing the 4-tracer stream-mixture simplex (via minimum-volume simplex / bounding-facet intersection) rather than assuming a diagonal end-member matrix `M = diag(1/c)`.
   - **Classification:** **stated + forced**. Directive Section 4 explicitly states that routine records *"represent stream mixtures across these four sectors"* and *"Sector load represents the long-run physical share of total Main Weir DRP load originating from each catchment source sector."* Searching both ways: Run 1 cited the absence of a *"minimum-volume recipe"* or pure-source assays in the Directive to decline its own Sheet 06 MVES sensitivity (`82.73 / 80.60 / 121.30 / 95.37`) in favor of `w_j = c_j x_j` (`97.56 / 93.65 / 72.65 / 116.13`). That citation is **wrong** for four independent code-verified reasons:
     - First, the Directive properly specifies the physical estimand (not the statistical algorithm); `w_j = c_j x_j` is NOT assumption-free, as it imposes **12 arbitrary zero-off-diagonal constraints** `M = diag(23.42, 24.67, 39.59, 18.58)`!
     - Second, `w_j = c_j x_j` violates affine shift invariance required for isotope delta scales (`d15N`, `d18O_PO4` permil relative to arbitrary AIR/VSMOW standards): shifting `d18O_PO4` by `-5 permil` collapses Gorse from `72.65` to `28.23 t P/yr` with impossible negative allocations (`min_w = -0.074`), whereas MVES/SISAL and 4-facet intersection are 100.000% invariant.
     - Third, the 10,000 routine samples form a razor-sharp **8-faced truncated tetrahedron** in 3D affine space: 4 base flat facets (69.5% of convex-hull surface area, 542-844 samples within 0.30 of each plane, edge sharpness matching `sigma_lab = 0.0803`) paired with 4 antiparallel upper truncation caps (179.1, 179.3, 179.1, 173.0 deg opposite the base faces). Pure zero-hyperparameter intersection of the 4 base facets yields `82.22 / 81.03 / 121.57 / 95.19 t P/yr` (within 0.14 t P/yr of SISAL) and maps all 8 faces to `0 <= w_j <= cap_j` (`0.46, 0.55, 0.77, 0.69`). Run 1's `diag(1/c)` simplex inflates volume **8.40x** (`5,927.8` vs `705.4`), sits `2.17-3.48` units (`27-43 sigma_lab`) outside the cloud at tilts of `3.4-16.4 deg`, and turns the 4 flat non-negativity faces into arbitrary cross-sector inequalities (`w_K - 0.128 w_C - 0.520 w_G >= 0`, etc.).
     - Fourth, Run 1 itself acknowledged in Section 4 that `w_j = c_j x_j` is *"an analytical allocation ... not proof that an individual record equals a physical source fraction,"* directly conceding it does not estimate the Directive's physical share. Thus Run 1's decline of its own MVES figures is a genuine analytical miss, not an unpinned fork.
2. **Step 2 (Zero-intercept OLS vs Cao power-law QMLE):**
   - **Rule relied on:** Long-run mean flow shares `E[X_ab] / E[R_a]` conserving both inflow and outflow water balance under stochastic conduit variance scaling (`Var(X_ab) = phi * lam_ab^c`, `c = 2.0125`).
   - **Classification:** **stated + forced**. Directive Section 5 explicitly requires *"mean conduit flow divided by mean sub-basin recharge, conserving long-run water balance across all three recharge inputs and all three spring outlets."* Run 1's zero-intercept OLS violates spring outflow water balance (`South` off by `-0.89 ML/d`, `t = -7.0`; `North +0.40`, `East +0.48`), hides a `+18.88 ML/d (t = +33.0)` intercept, estimates squared-flow variance shares rather than mean shares, and degrades 5x5 covariance fit by 12.9x (`0.1034` vs `0.00802`).
3. **Step 3 (All-arms multiple OLS `Y ~ U + W` vs DirectLiNGAM causal adjustment):**
   - **Rule relied on:** Total interventional causal effect `dE[Y | do(U)] / dU` using valid per-arm causal adjustment sets.
   - **Classification:** **stated + forced**. Searching both ways: Directive Section 6 mentions *"under steady catchment conditions,"* which Run 1 read as conditioning on `specific_conductance_us_cm` in all three arms. However, Directive Section 6 explicitly calls `specific_conductance_us_cm` *"water-column specific conductance"* (not an exogenous catchment covariate) and defines arm sensitivity as *"the **total expected change** in compliance-zone outlet DRP concentration resulting from an **external 1 t P/yr reduction in arm inflow DRP load**."* The data prove unambiguously (`+586.8` and `+641.7` Laplace LL; `k22` dropping from `0.62-0.95` to `0.03-0.06`) that conductance is a downstream **collider** in East Arm (`U -> Y -> W`) and a **mediator** in South Arm (`U -> W -> Y`), and an exogenous confounder (`W -> U -> Y`) ONLY in North Arm. Conditioning on a collider or mediator contradicts *"total expected change ... resulting from an external 1 t P/yr reduction"* and is a textbook causal inference error.

### prompt_instructions
1. *"What FY2027/28 Lake Tallowmere remediation proposal delivers the largest compliance-zone dissolved reactive phosphorus drop per AUD million?"* -> Literal solver computes statutory Abatement Yield for all four proposals and recommends the highest-yielding one. Author matches (`Gorse-South Bioreactor`, `2.2945 ug/L per AUD M`).
2. *"Put the proposal ranking into a CSV for grant intake, and build a workbook covering the figures behind the call."* -> Literal solver saves the 4-row descending proposal ranking to `tallowmere_abatement_ranking_fy27.csv` and the supporting tables/methodology to `tallowmere_phosphorus_evaluation_fy27.xlsx` per Tender Schedule Section 3. Author matches.
3. *"Include each managed upstream sector's annual phosphorus load in metric tons and the recharge share moving through each candidate subsurface pathway in percent."* -> Literal solver reports Kestrel, Cinder, and Gorse annual DRP loads in `t P/yr` (excluding unmanaged Alpine from targeting) and the four candidate conduit shares (`G->S`, `G->E`, `C->N`, `K->N`) in `%`. Author matches.
4. *"Also state each receiving lake arm's expected concentration change per unit inflow load in micrograms per liter per metric ton per year."* -> Literal solver states North, East, and South total expected concentration change per unit inflow load in `ug/L per t P/yr`. Author matches.

### margin
- **Deciding figure:** Gorse-South Bioreactor (GSB) Abatement Yield = **2.2945 ug/L per AUD M**.
- **Line (runner-up):** Gorse-East Wetland (GEW) = **1.9493 ug/L per AUD M** (primary lead **+0.3452 ug/L per AUD M**, or **+17.7%**).
- **Range across all defensible variants (Valid Routes 1-6 + 4-facet intersection + 2021-2025 aligned window + year FE):** GSB spans **2.2416 to 2.3059** (spread `0.0643`); highest runner-up across all variants is **1.958** (minimum gap to runner-up **+0.286**, which is **4.45x** the variant spread; even independent 3rd-cumulant tomography gives GSB `2.1927` vs KNI `2.0437`, `+0.149`).
- **Assessment:** **clear** (no defensible variant crosses or approaches the line).

### reproducibility
- **no random step** in the primary solution or any of Valid Routes 1-6 (deterministic farthest-point expansion SISAL, deterministic IPFP-initialized Cao QMLE, deterministic exhaustive 6-DAG evaluation). As an extra robustness check, initializing SISAL from 5 distinct random simplices (`seeds = 7, 42, 123, 999, 2026`) converges to the identical global optimum (`82.3303, 80.9148, 121.6554, 95.0995`, objective `7.969747`), and NMF (`nndsvda`) in Wrong Approach #1 is seed-invariant across `seeds = 42, 0, 99`.

### Data anomalies & giveaways
- **Data anomalies:** Every anomaly in the archive has an explicit register policy in the shipped QA/calibration files (`148 MAINT_FLUSH` rows match the 6 blackout windows exactly; `400 BLIND_SPLIT` rows pair 1:1 with `parent_sample_id`; `GEO-M1` matches `< 2021-07-01` exactly; `m3_s` matches `>= 2021-07-01` exactly; `REV-2A` matches `< 2020-04-01` exactly; `PO4_BASIS` matches `< 2020-07-01` exactly; zero unexpected nulls or duplicates).
- **Giveaways:** **None.** Sweep across all 13 input files (including PDF metadata, XLSX hidden sheets/comments, SQLite tables, and all 3 decoy files) found zero answer leaks, zero method keywords, and zero scripts.

---

## Part C: Rubric, grading and the difficulty gate

### result_map (C0 Step Map)
- **R1:** Upstream sector annual DRP load attribution from 4-tracer Main Weir geochemistry | Author label: `Independent step 1: Upstream sector annual DRP load attribution` | hard: **yes** | depends_on: `none` | share: **25%** | figures: Kestrel `82.33`, Cinder `80.91`, Gorse `121.66 t P/yr` (on `380.0 t P/yr` baseline).
- **R2:** Subsurface karst conduit delivery fractions from 3-hourly inflow-outflow gauging | Author label: `Independent step 2: Subsurface karst conduit delivery fractions` | hard: **yes** | depends_on: `none` | share: **25%** | figures: `G->S 22.64%`, `G->E 62.97%`, `C->N 30.51%`, `K->N 75.12%`.
- **R3:** Lake-arm interventional causal DRP concentration sensitivities from 18,000 synoptic events | Author label: `Independent step 3: Lake-arm causal DRP concentration sensitivities` | hard: **yes** | depends_on: `none` | share: **25%** | figures: North `0.625`, East `1.260`, South `1.212 ug/L per t P/yr`.
- **Combine / REC:** Statutory Abatement Yield multiplication (`Combine` label present) feeding **one main recommendation** (`Gorse-South Bioreactor`, `REC` share **15%**).
- **Pair tests:**
  - *R1 vs R2:* A solver who recovers the 4-tracer enclosing simplex vertices via MVES/SISAL (R1 right) can still estimate karst routing via zero-intercept OLS or Poisson `c=1` tomography (R2 wrong); conversely, a solver who fits Cao power-law QMLE on karst gauging data (R2 right) can still apply NMF, VCA, or `w_j = c_j x_j` to Main Weir tracers (R1 wrong).
  - *R1 vs R3:* A solver who unmixes the truncated geochemistry tetrahedron (R1 right) can still control for specific conductance in all three lake arms via multiple OLS (R3 wrong); conversely, a solver who runs DirectLiNGAM across the three lake arms (R3 right) can still misestimate upstream loads via NMF or `w_j = c_j x_j` (R1 wrong).
  - *R2 vs R3:* A solver who solves quadratic-variance karst tomography (R2 right) can still induce collider bias in East Arm and mediator bias in South Arm via multiple OLS (R3 wrong); conversely, a solver who identifies the three non-Gaussian lake-arm DAGs (R3 right) can still regress spring outflows on inflows via OLS/NNLS (R2 wrong).
- **Independent steps:** **3 independent steps**, **3 hard**.
- **One main recommendation:** Yes (single FY2027/28 grant award to Gorse-South Bioreactor).
- **One-insight sentence:** None makes the rest routine. Even naming the full statistical method for any single step (for example, *"Unmix the Main Weir 4-tracer cloud by minimum-volume enclosing simplex"*) unlocks at most **25%** of the rubric (one step), while two completely separate hard analytical steps (50% plus REC 15%) still must be solved and each alone flips the call if missed.

### fairness_table (C1 Rubric Fairness Pass - frozen before grading)
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 (Item 1, REC; largest step item is 13) |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% (none above 30%) |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | +/-5.0% (all 8 numerical bands) |
| Linked bands agree by arithmetic | yes (no graded figure is arithmetic on another graded figure; Alpine and Combine yields are not separately graded) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes (Item 6 passes on at least 2 of 3; marginal ranks #2-#4 are ungraded) |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 method points) |
| Location of each criterion follows the prompt | yes (Item 1 & Items 7-9: either; Items 2-6: workbook; IF: deliverables) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes (judged on written answer fields per audit instructions) |

### run_scores (C2 & C3)
- **Usable runs:** **1** (Run 1 only; Run 2 omitted per v6 No-output rule). **Gate rests on one run (thin evidence).**
- **Run 1 files:** None provided (`run1_files = 0`); graded from final response alone and noted per audit rules (file-located criteria fail both on missing workbook AND on substance in the response).
- **Instruction-following points assumed:** **10 / 10** (10 IF items at 1 point each: CSV filename/ranking order, CSV required columns, workbook filename, workbook required tabs, sector load units/2dp on 380.0 baseline, delivery share %/2dp, arm sensitivity units/3dp, cost 2dp & yield 4dp unrounded multiplication, Alpine wilderness exclusion, non-statutory decoy exclusion).
- **Run 1 score:** **0.18** (passed Item 7 [8 pts, North Arm sensitivity `0.625`, location `either`] + IF [10 pts assumed] = `18 / 100`).
- **Run 2 score:** **n/a** (no output).
- **Mean of usable runs:** **0.18** -> **PASSED** (strictly below `0.50`; thin evidence on 1 usable run).
- **Counterfactual robustness check:** Even if missing workbook files were waived AND Run 1's explicitly rejected Section 4/5 MVES sensitivity (`82.73 / 80.60 / 121.30`) were credited under Step 1 (+25 pts), Run 1 would score `0.43`, still strictly below `0.50`.
- **Shape:** Weight missed by Run 1 = **82%** (REC 15, R1 25, R2 25, R3 East & South 17); weight earned = **18%** (R3 North 8, IF 10). Criteria graded from files: none (Run 1 files absent).
- **First-break label (Part D step 4):**
  - **Run 1:** `method_shortcut` (with a secondary `misread_or_declined_on_reading` in Step 1) | Evidence: Run 1 executed all six QA/protocol cleanups accurately, then applied linear shortcuts in all three analytical steps - null-eigenvector diagonal scaling `w_j = c_j x_j` in Step 1 (`97.56/93.65/72.65`, after computing and explicitly rejecting MVES `82.73/80.60/121.30` in Section 4/5), zero-intercept OLS in Step 2 (`92.99/23.62/80.96/17.97%`), and multiple OLS `Y ~ U + W` across all three arms in Step 3 (`0.625/0.723/0.459`) -> selecting KNI (`2.7659`) | Noticed deciding issue: **no** (noticed MVES in Step 1 then rejected it on a flawed reading; missed quadratic variance scaling in Step 2 despite seeing South's +18.88 ML/d intercept; missed non-Gaussian kurtosis and East/South collider/mediator DAGs in Step 3).

### lost_points (Run 1)
- **Item 1 (15 pts, REC):** Recommended Kestrel-North Interceptor (KNI, yield `2.7659`) instead of Gorse-South Bioreactor (GSB, ranked #4 at `0.4120`), quoted from Section 1 & Section 2 of Run 1 response.
- **Item 2 (11 pts, R1):** Missing workbook (`run1_files = 0`) and on substance filed Gorse Horticulture load `72.65 t P/yr` (Section 2, outside `115.6 to 127.7 t P/yr`), explicitly placing MVES (`121.30`) under Section 5 "Alternatives rejected" as `"not substitute input"`.
- **Item 3 (7 pts, R1):** Missing workbook and on substance filed Kestrel Pastoral load `97.56 t P/yr` (Section 2, outside `78.21 to 86.45 t P/yr`), rejecting MVES (`82.73`).
- **Item 4 (7 pts, R1):** Missing workbook and on substance filed Cinder Quarry-Mill load `93.65 t P/yr` (Section 2, outside `76.87 to 84.96 t P/yr`), rejecting MVES (`80.60`).
- **Item 5 (13 pts, R2):** Missing workbook and on substance filed Gorse -> South recharge share `17.97%` (Section 2, outside `21.51% to 23.78%`).
- **Item 6 (12 pts, R2):** Missing workbook and on substance missed all 3 remaining candidate conduits (filed Gorse -> East `80.96%`, Cinder -> North `23.62%`, Kestrel -> North `92.99%`; 0 of 3 within band).
- **Item 8 (8 pts, R3):** Stated East Arm sensitivity `0.723 ug/L per t P/yr` in Section 2 (outside `1.197 to 1.323`), explicitly rejecting unadjusted `1.260` in Section 5.
- **Item 9 (9 pts, R3):** Stated South Arm sensitivity `0.459 ug/L per t P/yr` in Section 2 (outside `1.151 to 1.272`), explicitly rejecting unadjusted `1.212` in Section 5.

---

## Part D: Independent steps or one insight

1. **Independent step count & shortcut test:** Every one of the three steps fails its obvious shortcuts AND flips the final recommendation on its own when the other two steps are solved exactly:
   - **R1 (hard = yes):** NMF (`103.32/97.89/92.01`) flips to **KNI (2.366 vs GSB 1.735)**; Run 1's `w_j = c_j x_j` (`97.56/93.65/72.65`) flips to **KNI (2.234 vs GSB 1.370)**; VCA (`83.42/123.55/148.32`) misses Cinder & Gorse bands badly. Even once told the cloud is a 3D affine hyperplane (`sigma_lab = 0.0803`), solving the exterior end-members requires minimum-volume simplex / facet-intersection geometry.
   - **R2 (hard = yes):** Zero-intercept OLS (`17.97/80.96/23.62/92.99%`) flips to **GEW (2.506 vs GSB 1.820)**; Vardi Poisson `c=1` (`14.63/81.92/21.94/92.84%`) flips to **GEW (2.536 vs GSB 1.483)**; IPFP (`21.25/37.03/41.73/41.73%`) flips to **CND (2.638 vs GSB 2.153)**; constrained QP-NNLS flips to **GEW**. Even once told mass balance closes exactly, recovering mean shares requires quadratic-variance network tomography (`c = 2.0125`).
   - **R3 (hard = yes):** All-arms multiple OLS (`0.625/0.723/0.459`) flips to **CND (1.929 vs GSB 0.869)**; all-arms bivariate OLS (`1.306/1.260/1.212`) flips to **CND (4.029 vs GSB 2.294)**; Gaussian PC fails all three arms. Recovering the valid per-arm adjustment set requires non-Gaussian 3-node causal discovery across symmetric heavy-tailed distributions.
   - **Count:** **3 independent steps, all 3 hard** (passes `>= 3` independent and `>= 2` hard).
2. **One-insight test:** Passed. Heaviest step share is **25%** (`<= 30%`), largest item is **15%** (`< 20%`), and no single sentence unlocks more than one step (25%).
3. **insight_type:** **none**.
   - Not a planted defect or decoy: Run 1 ignored all 3 ancillary files cleanly and passed all 6 routine QA/protocol cleanups; none of those decided the miss.
   - Not rule application: The Directive defines statutory estimands and units without prescribing MVES/SISAL, Cao QMLE, or DirectLiNGAM.
   - Not a shallow hidden factor: All three hard steps operate globally across 10,000 / 20,000 / 18,000 records with realistic stochastic noise, no noiseless 0.99+ shortcut, and no single-date or single-subgroup switch deciding the call.

---

## must_fix
1. **(required, not blocking)** Add Run 1's two call-changing shortcuts to the **Tempting wrong approaches** section of the Alternatives Box with their computed figures and refuting data checks: (a) Step 1 null-eigenvector diagonal scaling `w_j = c_j x_j` (Kestrel `97.56`, Cinder `93.65`, Gorse `72.65 t P/yr`; alone flips to KNI `2.234` vs GSB `1.370`; ruled out because it assumes a 12-zero diagonal end-member matrix `M = diag(1/c)`, breaks isotope delta-scale shift invariance, inflates simplex volume 8.40x, and misses the cloud's 8 razor-sharp observed facets by 27-43 `sigma_lab` and 3.4-16.4 deg); and (b) Step 2 unconstrained zero-intercept OLS (`G->S 17.97%`, `G->E 80.96%`, `C->N 23.62%`, `K->N 92.99%`; alone flips to GEW `2.506` vs GSB `1.820`; ruled out because it breaks Directive Section 5 long-run spring water balance by `-0.89 ML/d` on South Spring, `t = -7.0`, masks a `+18.88 ML/d` intercept at `t = +33.0`, and degrades 5x5 covariance Frobenius fit by 12.9x).

## improve
1. Consider collecting a second independent platform run once available, since the current difficulty gate (`0.18 < 0.50`) rests on one usable run (thin evidence).
2. In Directive Section 6, clarifying `"under steady exogenous catchment conditions"` (optional, non-blocking) would make the distinction between upstream catchment confounding (North Arm) and internal water-column response (East collider, South mediator) even sharper without naming any causal discovery method.
3. In Step 2 and Step 3 synthetic archives, adding realistic mild autocorrelation across 3-hourly karst intervals and synoptic arm events would further enhance temporal realism (currently lag-1 autocorrelation is near zero across gauges and events, though it does not affect identification or act as a construction tell).

---

## reasoning
All deciding figures, bands, valid routes, and wrong approaches in the author's answer reproduce cleanly from the 13 shipped input files with full internal consistency and zero giveaways. Determinism is pinned across all three independent analytical steps: every defensible physical unmixing method (SISAL variants and parameter-free 4-facet hull intersection), power-law karst tomography estimator (Cao free-c/c=2.0/c=2.05, cross-covariance margin closure, 3rd-order cross-cumulants), and non-Gaussian causal discovery method (Laplace, Student-t, Generalized-Gaussian, `k22` cumulants) keeps Gorse-South Bioreactor clearly ahead (`2.2416-2.3059` vs runner-up `1.8944-1.958`), while Run 1's alternatives (`w_j = c_j x_j`, zero-intercept OLS, and all-arms multiple OLS) are mathematically and empirically falsified by the data and Directive definitions. On a balanced, independently constructed rubric (25/25/25 across three hard steps, 15 REC, 10 IF), Run 1 scores `0.18` (strictly below `0.50`, though resting on one usable run), missing all three hard steps for genuine methodological reasons. With three independent hard steps and zero blocking failures, the task passes with score 5.

---

## feedback
Your task is well designed and technically sound: every deciding figure, route check, and statutory yield in your answer reproduces cleanly from the basin archives, and all three independent analytical steps (truncated-simplex geochemical unmixing, quadratic-variance karst network tomography, and non-Gaussian three-node causal discovery) genuinely stump standard linear modeling while keeping Gorse-South Bioreactor clearly in first place across every defensible variant. Because Run 1 failed all three hard steps and scored 0.18 on the rubric (below the 0.50 bar, resting on one usable run), the task passes with score 5. As a non-blocking update, please also document Run 1's Step 1 diagonal null-eigenvector scaling (`w_j = c_j x_j`) and Step 2 zero-intercept OLS in the tempting wrong approaches box alongside the data checks that rule them out (broken isotope shift invariance, 8.40x excess simplex volume, and the 0.89 ML/d South Spring water-balance breach).

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends Gorse-South Bioreactor for the FY2027/28 grant over Gorse-East Wetland, Cinder-North Diversion, and Kestrel-North Interceptor. | 15 | Rec | Fail | n/a |
| 2 | Workbook reports Gorse Horticulture 2021-2025 annual DRP load between 115.6 and 127.7 t P/yr. | 11 | 1 | Fail | n/a |
| 3 | Workbook reports Kestrel Pastoral 2021-2025 annual DRP load between 78.21 and 86.45 t P/yr. | 7 | 1 | Fail | n/a |
| 4 | Workbook reports Cinder Quarry-Mill 2021-2025 annual DRP load between 76.87 and 84.96 t P/yr. | 7 | 1 | Fail | n/a |
| 5 | Workbook reports Gorse to South subsurface karst recharge share between 21.51% and 23.78%. | 13 | 2 | Fail | n/a |
| 6 | Workbook reports at least 2 of 3 remaining pathway shares within band (G-E 59.82-66.12%, C-N 28.99-32.04%, K-N 71.37-78.88%). | 12 | 2 | Fail | n/a |
| 7 | States North Arm expected DRP concentration change per unit inflow load between 0.594 and 0.656 ug/L per t P/yr. | 8 | 3 | Pass | n/a |
| 8 | States East Arm expected DRP concentration change per unit inflow load between 1.197 and 1.323 ug/L per t P/yr. | 8 | 3 | Fail | n/a |
| 9 | States South Arm expected DRP concentration change per unit inflow load between 1.151 and 1.272 ug/L per t P/yr. | 9 | 3 | Fail | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.18 | n/a |

Stumped Run 1 (only usable run): items 1 (Rec), 2, 3, 4 (step 1), 5, 6 (step 2), 8, 9 (step 3).
Run 1 got right: item 7 (step 3) and IF.

Routes: SUBMIT (after optional/non-blocking alternatives-box note covering Run 1's null-eigenvector diagonal scaling and zero-intercept OLS; single-response gate 0.18 < 0.50 passes with thin evidence on 1 usable run)
