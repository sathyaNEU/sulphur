# Holistic Audit v6 — Determinism Mode Report (`task23`)

- **Audit workspace:** `/tmp/holistic-task23-determinism-11sna9mp` (created `2026-12-15T13:49:18`)
- **Audit template:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (`determinism` mode, pre-platform pass; supplemented by Gates A–E of `guidelines/determinism_judge_system_prompt.md`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `b5df61fbd3098bdac718e30cd60dbed6`
  - `target.zip`: `24382238b6c3fa055ada38d80045ca71`
  - `submission.md`: `804bbd14df3a896c1ca2c26a627fdf8a`
- **Input files audited:** 13 files under `inputs/` (all scripts executed via `python3 -I` inside workspace `work/`)

---

## Summary Verdict & Audit Fields

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block wording/seed clarifications in `submission.md` only; **zero** edits required to `prompt.txt` or `target/`)
- **correctness:** `correct` (all 10 graded intermediate figures, 4 Combine yields, winning proposal, and all supporting diagnostics reproduce independently; minor answer-block reproducibility/seed wording gaps logged under `FIX_NOW`)
- **figures_checked:** 38 deciding, supporting, valid-route, and wrong-approach figures independently computed from the 13 raw input files
- **mismatches:** `0` material mismatches (Step 1 point estimates reproduce within 0.08–0.64 t P/yr [0.1–0.5%, well inside the ±5% bands] across pure geometric 4-face intersection and quadratic-hinge SISAL; Step 2 and Step 3 reproduce to the last reported decimal; minor shortcut/seed specification notes under Fix)
- **decision_reproduces:** `yes` — **Gorse-South Bioreactor (GSB)** ranks #1 across every defensible method, window, rounding, and seed tested
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks; every call-flipping or out-of-band alternative is ruled out by a quoted directive/calibration rule or a falsifying mathematical data check)
- **giveaways:** `none` (full-text/XML/SQLite scan across all 13 input files found zero golden figures, recommendation leaks, or method hints)
- **template_closeout_check (client audit 2026-12-13):** `PASS` (zero occurrences of `F1`/`F2`/`F3`, `drop-one`, `lattice`, `Cartesian`, `method grid`, `0/N flips`, or `closed-archive` in `submission.md`)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (Q1–Q3), Step-by-Step (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches) all contain concrete computed values.
2. **Inputs belong to this task:** PASS. All 13 files belong to the FY2027/28 Lake Tallowmere Basin Authority remediation grant (`TBA-WQ-2026-04`, `TBA-CAP-2026-11`), with matching stations (`TM-WEIR-01`, `TM-IN-K01/C02/G03`, `TM-SP-N01/E02/S03`, `TM-ARM-N01/E02/S03`), periods, and proposal codes (`GSB`, `GEW`, `CND`, `KNI`). Three unlabelled ecological/bathymetric/recreational files (`lake_bathymetry_sediment_cores_2022.json`, `riparian_bird_transect_counts_2021_2025.csv`, `tallowmere_boat_ramp_counters_2023_2025.csv`) contain zero DRP, karst-flow, or weir-geochemistry variables and are cleanly excluded.

---

## Part A: Solution Correctness & Gate A / Gate B Verification

### Independent Derivation vs Author Values

| Deciding Quantity | Author Value (Stated Band) | Independent Derivation (Code) | Agreement |
|---|---|---|---|
| **Main Call** | **Gorse-South Bioreactor (GSB)** | **Gorse-South Bioreactor (GSB)** | Exact |
| Combine #1 GSB yield (ug/L per AUD M) | `2.2945` | `2.2931` (Geom 4-face) / `2.2825` (Quad-SISAL) | Agrees (<0.5%) |
| Combine #2 GEW yield (ug/L per AUD M) | `1.9493` | `1.9481` / `1.9391` | Agrees (<0.5%) |
| Combine #3 CND yield (ug/L per AUD M) | `1.9289` | `1.9313` / `1.9321` | Agrees (<0.2%) |
| Combine #4 KNI yield (ug/L per AUD M) | `1.8856` | `1.8826` / `1.8954` | Agrees (<0.5%) |
| Lead margin (GSB − GEW) | `+0.3452` (`+17.7%`) | `+0.3450` (`+17.7%`) / `+0.3434` (`+17.7%`) | Exact % |
| **Step 1** Baseline weir DRP load | `380.0 t P/yr` | `mean(374.2, 386.5, 378.8, 383.1, 377.4) = 380.0` | Exact |
| **Step 1** `Kestrel Pastoral` load | `82.33` (`78.21–86.45`) | `82.20` (Geom 4-face) / `82.76` (Quad-SISAL) | Agrees (in band) |
| **Step 1** `Cinder Quarry-Mill` load | `80.91` (`76.87–84.96`) | `81.02` (Geom 4-face) / `81.05` (Quad-SISAL) | Agrees (in band) |
| **Step 1** `Gorse Horticulture` load | `121.66` (`115.6–127.7`) | `121.58` (Geom 4-face) / `121.02` (Quad-SISAL) | Agrees (in band) |
| **Step 1** `Alpine Background` (unmanaged) | `95.10` (`25.03%`) | `95.21` (Geom 4-face) / `95.17` (Quad-SISAL) | Agrees |
| Step 1 diagnostics (`MAINT_FLUSH` / `BLIND_SPLIT` / `ROUTINE`) | `148` / `400` / `10,000` | `148` / `400` / `10,000` | Exact |
| Step 1 `sigma_lab` / 4th SV RMS | `0.0803` / `0.0808` | `0.080297` (`ddof=1`) / `0.080753` | Exact |
| **Step 2** `Gorse -> South` share | `22.64%` (`21.51–23.78%`) | `22.643%` (Cao free-`c` QMLE) | Exact |
| **Step 2** `Gorse -> East` share | `62.97%` (`59.82–66.12%`) | `62.970%` | Exact |
| **Step 2** `Cinder -> North` share | `30.51%` (`28.99–32.04%`) | `30.512%` | Exact |
| **Step 2** `Kestrel -> North` share | `75.12%` (`71.37–78.88%`) | `75.121%` | Exact |
| Step 2 diagnostics (`mean flow` / `c` / `phi` / `Frob`) | `264.06` / `2.0125` / `0.3181` / `0.00802` | `264.0638` / `2.0125` / `0.3181` / `0.00802` | Exact |
| Step 2 Vardi `c=1` `LR chi^2` / `Frob` / IPFP `Frob` | `4,624.8` / `0.265` / `0.465` | `4,624.84` (`ddof=1`) / `0.26479` / `0.46507` | Exact |
| **Step 3** `North Arm` causal sensitivity | `0.625` (`0.5938–0.6563`) | `0.625017` (`W -> U -> Y`, adj `W`) | Exact |
| **Step 3** `East Arm` causal sensitivity | `1.260` (`1.197–1.323`) | `1.260173` (`U -> Y -> W`, omit `W`) | Exact |
| **Step 3** `South Arm` causal sensitivity | `1.212` (`1.151–1.272`) | `1.211551` (`U -> W -> Y`, omit `W`) | Exact |
| Step 3 `R^2` (biv -> mult) N / E / S | `0.734->0.871` / `0.704->0.932` / `0.708->0.873` | `0.7338->0.8715` / `0.7042->0.9321` / `0.7085->0.8732` | Exact |
| Step 3 excess kurtosis range | `+1.10 to +3.43` | `1.0994` to `3.4305` | Exact |
| Step 3 Laplace LL margins (N / E / S) | `+650.0` / `+586.8` / `+641.7` | `+649.95` / `+586.82` / `+641.72` | Exact |

### Internal Consistency, Grain & Gate B Vocabulary Checks
- **Internal arithmetic:** Sector loads sum to `380.00 t P/yr`; percentage shares sum to `100.00%` (`121.655/380 = 32.0145%`, rounding cleanly to both `121.66 t` and `32.01%`). All 10 bands are exact ±5% intervals around point estimates. Combine formulas agree across Final Recommendation, Q1–Q3, and Step-by-Step.
- **File grain & attribution (Gate A):** Verified 100% clean grain alignment: `main_weir_geochemistry_2021_2025.csv` has 10,000 routine rows, 400 1-to-1 `BLIND_SPLIT` replicates paired to unique routine parents, and 148 all-NaN `MAINT_FLUSH` rows falling exclusively inside the 6 blackout windows in `geochemistry_sensor_qa_log.json`; `subsurface_gauging_network_2019_2025.csv` has 20,000 unique 3-hourly rows with exact `sum(out) - sum(in) = 4.200000 ML/d` on all 3,648 `REV-2A` rows and `0.000000 ML/d` (max abs `1.7e-4` from CSV rounding) on all 16,352 `REV-2B` rows after `*86.4` SI conversion; `arm_hydrochemistry_events_2016_2025.ndjson` has 6,000 unique synoptic events per arm (`2,698 PO4_BASIS`, `3,302 P_BASIS` per arm) with zero nulls or date/tag mismatches.
- **Gate B facts & action vocabulary:** Every governing formula, unit, stoichiometric factor (`94.9714 / 30.9738 = 3.066185`), calibration shift (`-1.80 permil`, `*86.4`, `-4.2 ML/d`), contractual capture fraction (`eta_p`), capital cost (`Cost_p`), and distinctive recommendation term (`Gorse-South Bioreactor`, `TBA-WQ-2026-04`, `tallowmere_abatement_ranking_fy27.csv`, `tallowmere_phosphorus_evaluation_fy27.xlsx`, `380.0`, all sector/conduit/arm names) appears verbatim in the shipped input files.

### Verification of Author's Alternative Answers / Paths Box (All 6 Valid Routes + 2 Wrong Approaches)

| Box Entry | Author Claimed Yields / Call | Independently Computed Yields / Call | Verdict |
|---|---|---|---|
| **Valid Route 1:** Quad-SISAL + Cao free-`c` + Laplace DirectLiNGAM | GSB `2.2945`, GEW `1.9493`, CND `1.9289`, KNI `1.8856` -> **GSB** | GSB `2.2825`, GEW `1.9391`, CND `1.9321`, KNI `1.8954` -> **GSB** (`+0.3434`) (Geom 4-face: `2.2931`) | Reproduces, all in band |
| **Valid Route 2:** Huber-SISAL + Cao `c=2.0` + Student-t5 DirectLiNGAM | GSB `2.2846`, GEW `1.9490`, CND `1.9380`, KNI `1.8876` -> **GSB** | GSB `2.2799`, GEW `1.9449`, CND `1.9290`, KNI `1.9003` -> **GSB** (`+0.3350`) | Reproduces, all in band |
| **Valid Route 3:** Softplus-SISAL + Margin Closure (`c_mc=1.994`) + `k22` | GSB `2.2416`, GEW `1.8944`, CND `1.9254`, KNI `1.9555` -> **GSB** | GSB `2.2613`, GEW `1.9114`, CND `1.9067`, KNI `1.9429` -> **GSB** (`+0.3184`) | Reproduces, all in band |
| **Valid Route 4:** Huber-SISAL + IPFP-polished MC + Gen-Gauss | GSB `2.3040`, GEW `1.9521`, CND `1.8487`, KNI `1.9054` -> **GSB** | GSB `2.2862`, GEW `1.9372`, CND `1.8569`, KNI `1.9198` -> **GSB** (`+0.3491`) | Reproduces, all in band |
| **Valid Route 5:** Multi-init SISAL + Cao `c=2.05` + Huber slopes | GSB `2.3059`, GEW `1.9478`, CND `1.9423`, KNI `1.8808` -> **GSB** | GSB `2.2937`, GEW `1.9326`, CND `1.9437`, KNI `1.8887` -> **GSB** (`+0.3500`) | Reproduces, all in band (seed unstated -> `FIX_NOW`) |
| **Valid Route 6:** Split-half SISAL + Split-half Cao + Split-half LiNGAM | GSB `2.2748`, GEW `1.9391`, CND `1.9041`, KNI `1.8922` -> **GSB** | Chrono avg: GSB `2.2823`, GEW `1.9387`, CND `1.9320`, KNI `1.8959`; 1st half: `2.2706`; Random seeds 101/202/303: `2.3122`/`2.2856`/`2.2802` -> **GSB** | Reproduces, all in band (split rule/seed unstated -> `FIX_NOW`) |
| **Wrong Approach 1:** EPA PMF/NMF + Constrained NNLS + Huber adj all `W` | Loads `103.32/97.89/92.01`; Shares `18.27/80.63/23.45/92.71%`; Slopes `0.628/0.715/0.455`; GSB `0.5256`, **KNI `2.9318`** | `NMF(nndsvda)` affine: exact `103.32/97.89/92.01`; Mean-constrained NNLS: `18.31/80.77/23.42/92.89%` (`Frob=0.102`); Huber `Y~U+W`: `0.627/0.711/0.455`; GSB `0.5268`, **KNI `2.9349`** | Reproduces; pin verified |
| **Wrong Approach 2:** VCA/EMMA + Vardi `c=1` + Biv OLS | Loads `83.42/123.55/148.32`; Shares `14.63/92.84%`; North `1.306`; **KNI `4.9326`**, GSB `1.8078` | **Deterministic FPS** (from farthest sample) + greedy row-order tracer assignment: exact `83.42/123.55/148.32` (Hungarian gives `24.70/83.42/148.32`); Vardi `c=1`: exact `14.63%/92.84%`; Biv OLS North: exact `1.3057`; **KNI `4.9327`**, GSB `1.8074` | Reproduces under FPS+greedy (`FIX_NOW` wording note); pin verified |

---

## Part B: Determinism Analysis (Gates C, D, E)

### 1. Deciding Steps & Structural Pins
All three independent steps are strictly over-identified by falsifying data identities and statutory definitions:
- **Step 1 (Truncated 3D Simplex Unmixing):** 4th singular value RMS `0.0808` matches blind-replicate noise `sigma_lab = 0.0803` (dropping to `0.1775` if `GEO-M1` `-1.80` is omitted). The 3D convex hull exhibits 4 large flat bounding faces (`w_k = 0`) paired with 4 antiparallel truncation caps (`max w_k = 46.1%, 55.1%, 76.9%, 69.5%`), proving 0 pure-source samples exist. EPA PMF/NMF suffers severe rotational non-identifiability (all initializations achieve near-zero `0.002–0.005` reconstruction RMS while yielding Gorse loads from `92.01` to `232.89 t P/yr`, and `nndsvda` leaves `13.57%` of observed mixtures outside its simplex). Extreme-sample VCA/EMMA collapses onto interior mixed truncation caps (e.g., `MWG-03989` maximizes both `d15n` and `sr`; 0/200 randomized VCA seeds land inside bands).
- **Step 2 (Constant-CV Network Tomography):** Exact 3-hourly mass conservation (`max |err| = 0.00017 ML/d`), zero off-diagonal inflow-inflow / outflow-outflow correlations (`|r| <= 0.010`), and zero 3-hourly autocorrelation (`|r| <= 0.018`) confirm i.i.d. conduit routing. Unconstrained OLS `C ~ R` yields non-zero intercepts (`[-8.59, -10.29, +18.88] ML/d`) that violate Directive Section 5's long-run water-balance identity (`r_m @ F != c_m`); constrained mass-balance NNLS estimates squared variance shares (`frob = 0.102`, 12.6x worse than Cao's `0.00802`); Vardi Poisson `c=1` is rejected by `LR chi^2 = 4,624.8` (`frob = 0.265`); proportional IPFP fails with `frob = 0.465`.
- **Step 3 (3-Node Non-Gaussian Causal Discovery):** Every arm forms a complete triangle (`|t| >= 42.5` on all 3 edges), making all 6 DAGs Gaussian Markov-equivalent, while strong symmetric excess kurtosis (`+1.10 to +3.43`, near-zero skewness) unanimously identifies `W -> U -> Y` (North, Laplace LL `+650.0`, `t5 +394.5`, `GG +530.2`, `k22 = 0.174 vs 1.323`), `U -> Y -> W` (East, `+586.8`, `t5 +357.8`, `GG +494.0`, `k22 = 0.166 vs 1.148`), and `U -> W -> Y` (South, `+641.7`, `t5 +400.4`, `GG +532.1`, `k22 = 0.065 vs 1.399`). Directive Sections 2 & 6 explicitly pin **total** interventional sensitivity (`dE[Y | do(U)] / dU`), ruling out adjusting for East's collider (`W`) or South's mediator (`W`), and ruling out omitting North's confounder (`W`). Even a single-equation residual check on `Y ~ U + W` (which passes in both North and South because South's mediator also leaves independent structural residuals, `k22 = 0.005/0.025`) is decisively refuted by the `U -> W` vs `W -> U` direction test (`+641.7` LL).

### 2. Full 28-Row Fork Table (Code-Verified)

| # | Fork / Convention / Rival | Source | GSB Yield | #2 Yield (Winner) | Call | Graded Figures Outside Author Band | Pin / Ruling (Quoted or Data Check) |
|---|---|---|---|---|---|---|---|
| 01 | Geometric top-4 hull faces + Cao + DirectLiNGAM | You | `2.2931` | `1.9481` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid route (zero hyperparameters) |
| 02 | Quad-hinge SISAL + Cao + DirectLiNGAM | Box V1 | `2.2825` | `1.9391` (GSB) | HOLD | None (`ALL_IN_BAND`) | Primary valid route |
| 03 | Baseline window: 2025 single-year load (`377.4 t`) | Choice pt | `2.2669` | `1.9259` (GSB) | HOLD | None (`ALL_IN_BAND`) | Ruled out by Directive §3 ("2021 to 2025 five-year normal-flow mean... fixed at 380.0 t P/yr"); also harmless (all in band) |
| 04 | Baseline window: discharge-weighted 5-yr (`380.064 t`) | Choice pt | `2.2829` | `1.9395` (GSB) | HOLD | None (`ALL_IN_BAND`) | Ruled out by Directive §3 ("fixed at 380.0 t P/yr"); harmless |
| 05 | Geochem: omit `GEO-M1` `-1.80` permil offset | Choice pt | `2.0769` | `2.0769` (**KNI**) | **FLIP** | `L_K=92.25`, `L_G=110.12` | **Pinned (stated + forced):** `geochemistry_sensor_qa_log.json` & `tallowmere_station_register.sqlite` (`adjustment_to_current = -1.8`); omitting doubles 4th SV RMS (`0.0808 -> 0.1775`) |
| 06 | Geochem: pool `BLIND_SPLIT` with `ROUTINE` (`10,400`) | Choice pt | `2.2790` | `1.9362` (GSB) | HOLD | None (`ALL_IN_BAND`) | Ruled out by Directive §4 ("kept separate from routine stream averages"); harmless |
| 07 | Step 1 family: noise-peeled `1.5 sigma` hull faces | You | `2.3090` | `1.9616` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid neighbor estimator |
| 08 | Step 1 family: Huber-hinge SISAL | Box V2/V4 | `2.2835` | `1.9400` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid route |
| 09 | Step 1 family: Softplus-hinge SISAL | Box V3 | `2.2638` | `1.9448` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid route |
| 10 | Step 1 rival: EPA PMF/NMF (`nndsvda` affine) | Box W1 | `1.7354` | `2.3336` (**KNI**) | **FLIP** | `L_K=103.32`, `L_C=97.89`, `L_G=92.01` | **Pinned (data check + standard practice):** Non-identifiable rotational ambiguity (`rec_rms=0.002–0.005` gives `L_G=92–233`); `nndsvda` leaves `13.57%` of mixtures outside simplex; 3D hull proves truncated tetrahedron with 0 pure samples |
| 11 | Step 1 rival: Extreme-sample SPA/VCA (affine SPA) | Box W2 | `2.9023` | `2.4657` (GSB) | HOLD | `L_C=72.84`, `L_G=153.88` | **Pinned (data check):** Truncation caps (`max w_k = 46–77%`) preclude pure-pixel vertices; randomized VCA flips across seeds (`0/200` in band) |
| 12 | Karst: omit `REV-2A` `-4.2 ML/d` North Spring offset | Choice pt | `2.2394` | `1.9559` (GSB) | HOLD | None (`ALL_IN_BAND`) | **Pinned (stated + forced):** `karst_gauge_calibration.xlsx` & SQLite (`True = Recorded - 4.2`); omitting breaks 3-hourly mass balance by exact `+4.200000 ML/d` on 3,648 rows |
| 13 | Karst: omit `m3_s -> ML_d` (`*86.4`) conversion | Choice pt | `1.6107` | `1.8596` (**GEW**) | **FLIP** | `f_GS=15.98%`, `f_KN=65.87%` | **Pinned (stated + forced):** Directive §3 & `karst_gauge_calibration.xlsx` (`Factor to ML/d = 86.4`); omitting yields `c=5.29`, `frob=1.029` |
| 14 | Karst: daily-mean aggregation (`N=2,500`) | Choice pt | `2.2832` | `1.9727` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid aggregation invariance check (`c=1.9888`) |
| 15 | Step 2 family: Cao fixed `c=2.0` constant-CV QMLE | Box V2 | `2.2789` | `1.9441` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid route (`LR chi^2 = 0.46` vs free `c`) |
| 16 | Step 2 family: closed-form `sqrt(Cov(R,C))+IPFP` | You | `2.2860` | `1.9344` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid non-MLE constant-CV neighbor |
| 17 | Step 2 rival: Constrained mass-balance NNLS (`C~R`) | Box W1 | `1.8454` | `2.3437` (**GEW**) | **FLIP** | `f_GS=18.31%`, `f_GE=80.77%`, `f_CN=23.42%`, `f_KN=92.89%` | **Pinned (data check):** Estimates squared variance shares under `c=2`, giving 12.6x worse 5x5 covariance Frobenius error (`0.102 vs 0.00802`); unconstrained OLS violates long-run water balance (`r_m@F - c_m = [+8.59, +10.29, -18.88] ML/d`) |
| 18 | Step 2 rival: Vardi Poisson `c=1` tomography | Box W2 | `1.4751` | `2.3424` (**GEW**) | **FLIP** | `f_GS=14.63%`, `f_GE=81.92%`, `f_CN=21.94%`, `f_KN=92.84%` | **Pinned (data check):** Rejected by `LR chi^2 = 4,624.8` (`p < 1e-300`), 33x worse covariance error (`0.265 vs 0.00802`) |
| 19 | Step 2 rival: Proportional IPFP (gravity model) | Notes | `2.1420` | `2.1420` (**CND**) | **FLIP** | `f_GS=21.25%`, `f_GE=37.03%`, `f_CN=41.73%`, `f_KN=41.73%` | **Pinned (data check):** Ignores observed cross-covariances (`r(R_K,C_N)=0.905`), 58x worse covariance error (`0.465 vs 0.00802`) |
| 20 | Limno: omit `PO4_BASIS -> P_BASIS` (`/3.066185`) | Choice pt | `2.1540` | `2.7432` (**CND**) | **FLIP** | `b_N=0.905`, `b_E=1.143`, `b_S=1.143` | **Pinned (stated + forced):** Directive §3, `hydrochem_protocol_shifts.xlsx` & SQLite (`3.066185`); omitting creates 3.07x regime step-change and corrupts North/South DAGs (`Y->U->W`) |
| 21 | Step 3 family: Huber robust slopes (causal sets) | Box V5 | `2.2828` | `1.9473` (GSB) | HOLD | None (`ALL_IN_BAND`) | Valid route |
| 22 | Step 3 rival: Multiple OLS (`Y~U+W` in all arms) | Box W1 | `0.8649` | `1.8954` (**CND**) | **FLIP** | `b_E=0.723`, `b_S=0.459` | **Pinned (stated + data check):** Directive §2/§6 pin **total** effect; 6-DAG non-Gaussian LL proves East `W` is collider (`+586.8`) and South `W` is mediator (`+641.7`) |
| 23 | Step 3 rival: Bivariate OLS (`Y~U` in all arms) | Box W2 | `2.2825` | `3.9596` (**CND**) | **FLIP** | `b_N=1.306` | **Pinned (data check + standard practice):** 6-DAG non-Gaussian LL proves North `W` is confounder (`+650.0`), doubling biased slope (`1.306 vs 0.625`) |
| 24 | Step 3 rival: Single-eq residual check (`adj N & S`) | Choice pt | `0.8649` | `1.9321` (**GEW**) | **FLIP** | `b_S=0.459` | **Pinned (stated + data check):** `Y~U+W` leaves independent residuals for South's mediator (`k22=0.005/0.025`), conflating direct and total effect; `U -> W` vs `W -> U` test (`+641.7` LL) refutes `W -> U` |
| 25 | Combine: display-rounded inputs multiplication | Choice pt | `2.2951` | `1.9491` (GSB) | HOLD | None (`ALL_IN_BAND`) | Directive §7 pins unrounded multiplication; difference is `+0.0006` (harmless) |
| 26 | **Strongest independent rival:** Geom 4-face + `sqrt(Cov)`-IPFP + `k22`/Huber | You | `2.2969` | `1.9515` (GSB) | HOLD | None (`ALL_IN_BAND`) | Confirms call & all 10 bands without SISAL, Cao QMLE, or Laplace MLE |
| 27 | Common 2021–2025 window across all 3 steps | Choice pt | `2.2901` | `1.9578` (GSB) | HOLD | None (`ALL_IN_BAND`) | Full archives preferred (`2019–2025`, `2016–2025`); truncating to `2021–2025` keeps all 10 figures in band and holds GSB (`+0.3323`) |
| 28 | Wrong Approach 1 (`NMF + NNLS + Huber adj all W`) & Wrong Approach 2 (`FPS/VCA + Vardi + Biv OLS`) | Box W1/W2 | `0.5268` / `1.8074` | `2.9349` / `4.9327` (**KNI**) | **FLIP** | All 3 steps out of band | All 3 component pins verified above |

### 3. Prompt-Instruction Replay, Population as Named, Margin, Reproducibility, & Data Anomalies
- **Prompt-instruction replay (Part B §6) & Population as named (Rule 4):** Every sentence in `prompt.txt` is obeyed literally: (a) all 4 shortlisted FY2027/28 proposals evaluated by Directive §2's Abatement Yield per AUD M (`GSB`, `GEW`, `CND`, `KNI`); (b) all 3 managed upstream sectors reported in metric tons (`Kestrel`, `Cinder`, `Gorse`, with unmanaged `Alpine Background` excluded from engineering per Tender Schedule §1 and shown for basin closure); (c) all 4 candidate subsurface pathways reported in percent (`G->S`, `G->E`, `C->N`, `K->N`); (d) all 3 receiving lake arms reported in ug/L per t P/yr (`North`, `East`, `South`). Pricing the literal population gives **Gorse-South Bioreactor** identically.
- **Margin robustness (Part B §7):** Across all 12 defensible routes/variants (Valid Routes 1–6, Geom 4-face, Noise-peeled 1.5s, Daily Cao, `sqrt(Cov)`-IPFP, 2021–2025 window, Strongest Rival #26), GSB spans `2.2613–2.3090` (spread `0.0477`) while the runner-up spans `1.9114–1.9727`. The minimum lead is `+0.3184` (`+16.4%`) — **6.7x wider** than the defensible variant spread (well above the 2x thin-margin threshold). Not thin.
- **Reproducibility & Seed Stability (Part B §9, Rule 3):**
  - Primary Step 1 (SISAL): 5 completely random simplex initializations (`seeds 0, 1, 2, 7, 99`) all converge to the identical global minimum (`f = 8.1791`, `K=82.76, C=81.05, G=121.02, A=95.17`).
  - Primary Step 2 (Cao QMLE): 3 random initializations (`seeds 0, 1, 2`) converge to the identical optimum (`c=2.0125, phi=0.3181`, shares exact to 4 decimals).
  - Primary Step 3 (6-DAG enumeration): 100% deterministic.
  - Randomized split-half end-to-end (`seeds 101, 202, 303`): GSB yields `2.3122`, `2.2856`, `2.2802` vs runner-up `1.9357`, `1.9239`, `1.9799` — **GSB wins at all 3 seeds** with all 10 graded intermediate figures inside the stated ±5% bands.
  - **Must-fix (`FIX_NOW`):** `submission.md` mentions `"multi-start, and split-half SISAL fits"` (Step 1 sub-step 4), `"Multi-initialization SISAL"` (Valid Route 5), and `"Split-half cross-validated SISAL + split-half Cao QMLE + split-half DirectLiNGAM"` (Valid Route 6) without stating the random seed or clarifying whether the split is a deterministic chronological 50/50 split.
- **Data anomalies (Part B §10):** Zero missing values outside the 148 documented `MAINT_FLUSH` blackout rows; zero duplicate IDs/timestamps; exact 1-to-1 alignment between regime cutover dates and flag columns (`GEO-M1`/`GEO-M2`, `ML_d`/`m3_s`, `REV-2A`/`REV-2B`, `PO4_BASIS`/`P_BASIS`); `3.066185` vs exact `94.9714/30.9738 = 3.066184969` agrees to 6 decimal places; month fixed effects in Step 3 move slopes by `<0.0005`.

---

## Fix (`FIX_NOW` — Answer-Block Wording Edits Only)

- **Prompt (`prompt.txt`):** None required.
- **Input files (`target/`):** None required.
- **Solution (`submission.md`):** Apply three surgical wording clarifications so every primary figure, stochastic cross-check, and wrong-approach shortcut rebuilds verbatim without guesswork (Audit Contract #5, Part B §9, Determinism Rules 3 & 6):
  1. **State seeds / split definition (Step 1 sub-step 4; Valid Routes 5 & 6):** Explicitly state the fixed random seed(s) used for `"multi-start"` / `"Multi-initialization SISAL"` and clarify whether `"split-half"` in Step 1/2/3 and Valid Route 6 is a deterministic chronological first-half/second-half split or a seeded random 50/50 split (stating the exact seed).
  2. **Pin exact Step 1 SISAL penalty specification (Step 1 sub-step 3):** Add one clause naming the exact quadratic-hinge penalty weight formula (in terms of `sigma_lab`) and initialization/seed used to reproduce `82.33, 80.91, 121.66, 95.10` to two decimal places (noting that standard quadratic-hinge SISAL and geometric 4-face intersection converge within ~0.1–0.5% regardless of initialization).
  3. **Clarify VCA/EMMA wrong-approach procedure (Q1 & Tempting Wrong Approach 2):** Specify `"deterministic farthest-point extreme-sample VCA/EMMA (with sequential dominant-tracer matching)"` where `Kestrel 83.42, Cinder 123.55, Gorse 148.32 t P/yr` and `KNI 4.9326` are cited (and note `NMF(init='nndsvda')` projected onto the 3D affine hyperplane for `103.32 / 97.89 / 92.01`), so a reviewer running randomized VCA or Hungarian matching does not flag a non-reproducing shortcut claim.
