# Determinism Audit Report — `dr_task2` (Holistic Audit v6, Determinism Mode)

- **Date:** 2026-12-19
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A–E, and House Rules 1–10)
- **Workspace:** `/tmp/holistic-dr_task2-determinism-oazl5zxq` (strict isolation enforced; read only `audit_prompt.md`, `manifest.json`, and the 12 shipped files under `inputs/`; `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, golden ZIP, and `runs/` were not read)
- **Stamped MD5s (`manifest.json`):**
  - `prompt.txt`: `9101c3cec9d021c49703f3d519f9437e`
  - `target.zip`: `a40a06b8d3844761005a9f3cc28c81f7`
  - `submission.md`: `6dbcede420072eb09333b5eb14e6bf29`

---

## Executive Verdict & Audit Lines

- **Verdict: DETERMINISTIC**
- **Disposition: FIX_NOW** (answer-block edits in `submission.md` only: widen narrow Step 1/2/3 bands to meet the ±3% floor and cover defensible variants already listed or standard in the field, state the Step 2 grid phase and Step 3 MLTS reweighting/window conventions so the Step-by-Step rebuilds on its own, and align two Step 2 shortcut triples with reproducible standard implementations; **zero changes required to `prompt.txt` or `target.zip`**)
- **Rule 8: PASS** (zero template closeout boilerplate in `submission.md`)
- **Rule 9: PASS** (zero planted model-selection contests in governing documents or Step-by-Step)
- **Rule 10: PASS** (production-mirroring multi-modal synthetic pack, mixed step kinds with only one statistical modeling step, zero Gen-2 or toy-grid/clipping tells; two minor physical smoothness observations noted transparently below)

### Holistic Audit v6 Summary Fields
- **correctness:** `mostly_correct_blocks_need_band_and_shortcut_cleanup` (all 6 MCCO certifications, all 8 clearances, all 14 Step 2 facility percentages, headline Step 1 counts `39/39/15` and 12/14 facilities, and headline Step 3 shares `23.02%/19.00%/4.85%` reproduce from the shipped files; minor discrepancies on 1 compliant Step 1 pair [`FAC-06`/`FAC-14` knife-edge episode `EP-2026-0034`], 5 compliant Step 3 facilities within `0.12–0.41 pp` under reweighting scaling, overly tight bands on Steps 1–3, and two unreproduced Step 2 shortcut triples)
- **figures_checked:** 42 facility pathway metrics (`14 facilities × 3 gates`), 6 MCCO certifications, 8 clearances, 3 statutory thresholds + Article 42 logical-OR combine, 25+ Step 1 advection/shortcut variants, 20+ Step 2 DEM/routing/shortcut variants + 34-storm (476-row) sump mass balance, and 24 Step 3 CEMS estimator/window/seed/shortcut variants
- **mismatches:**
  1. Step 1: `FAC-06 = 11` vs author `12` and `FAC-14 = 13` vs author `12` under discrete-node RK2 10-min (`EP-2026-0034` passes `0.110 km` from `FAC-14` vs `0.111 km` from `FAC-06`); strongest rival (Forward-Trajectory Inverse Dispersion) matches author's `FAC-06 = 12, FAC-14 = 12` exactly (`FAC-02 = 38, FAC-09 = 39, FAC-11 = 15`). Both facilities clear `Cap1 = 26` by >= 13 events.
  2. Step 1 Alternatives box & bands: explicit `Euler` (10-min / 5-min) yields `FAC-02 = 34–40`, `FAC-09 = 33–37`, `FAC-11 = 14–18` (wider than the claimed `36–40 / 37–40 / 15–16` and stated bands `35.0–41.0 / 36.2–40.8 / 14.8–16.2`); `DropMissingMast` yields `FAC-11 = 14`.
  3. Step 2 bands & unstated grid phase: standard GIS cell-center 36×36 grid `(i+0.5)*L/36` gives `FAC-04 = 27.78%, FAC-10 = 23.57%, FAC-06 = 3.70%` (below stated bands `28.24–31.23%, 24.30–26.97%, 4.32–8.41%`), and Direct Delaunay TIN routing gives `FAC-04 = 31.67%` (above `31.23%`). Endpoint-inclusive `np.linspace(0, L, 36)` reproduces all 14 author figures to `0.00 pp`, and fine cell-center grids (`50×50`, `60×60`, `100×100`) converge inside the author's bands.
  4. Step 2 shortcut claims: Voronoi (`11.85%, 11.85%, 38.81%`) reproduces exactly (sump rRMSE `18.01%`, MAPE `15.32%` vs author `15.7%`), and storm-sump volume ratio proxy reproduces `FAC-06 = 14.81%–15.05%` (author `15.2%`), but standard global planar slope (`98.15%, 0.00%, 0.00%` D8; `12.30%, 11.56%, 32.44%` planar-projected Voronoi) and raw unconditioned D8 (`5.19%, 16.00%, 0.15%` canal-only; `40.15%, 39.56%, 59.26%` non-retention; `17.93%–20.74%, 16.00%, 21.04%` with Voronoi trap fallback) do not reproduce the author's exact triples (`11.85%, 11.85%, 38.07%` and `12.59%, 16.15%, 29.04%`).
  5. Step 3 bands & compliant minor differences: `FAC-01` (`22.84%–23.20%`, ±0.78% relative) and `FAC-07` (`18.91%–19.47%`, -0.47% lower margin) violate the ±3% floor for modeled figures and exclude non-reweighted MLTS (`22.78%, 18.75%`), unscaled reweighted MLTS (`23.26%, 20.00%`), and centered/backward 8-hr shift temperature windows (`22.53%–22.78%, 19.62%`). `FAC-13` (`4.64%–5.19%`) excludes `Joint (Z,Y) Fast-MCD` (`5.34%`), which the Alternatives box explicitly lists as a valid route. Compliant `FAC-02/05/06/11/14` vary `0.12–0.41 pp` across MLTS reweighting cutoff/consistency conventions. Low-load core discrepancy norm formula behind `0.411 / 0.360 / 0.798 / 0.148` is unstated (Frobenius relative error on `FAC-01/07` confirms `MLTS 0.059 << IRLS 0.423 < OLS 0.510 << Uncond MCD 2.664`).
- **decision_reproduces:** `true` (exact 6-facility MCCO roster `FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10` and 8 clearances reproduced with zero flips across all defensible variants, strongest rivals, and seeds)
- **determinism:** `pinned` (zero unpinned forks move the committed recommendation or any facility's Gate 1/2/3 pass/breach classification)
- **unpinned_forks:** `none` that move the call; band-only sensitivities (`Euler` step order, Step 2 grid phase at `n=36` / TIN, Step 3 estimator/temp-window spread) are settled in `submission.md` via bands and explicit convention statements.
- **giveaways:** `none` across all 12 shipped input files.

---

## Step 0: Pre-flight Verification

1. **Answer present:** **PASS.** All four audited fields (`Final recommendation`, `Supplementary questions`, `Step-by-step`, `Alternative answers / paths`) are populated with complete computed metrics across all 14 corridor facilities (`FAC-01`–`FAC-14`), explicit labels (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and concrete valid/wrong routes. Per Holistic Audit v6 and strict judge isolation, golden deliverable files (`viesr_2027_facility_compliance_register.csv`, `viesr_2027_containment_order_dossier.html`, `viesr_2027_compliance_audit_workbook.xlsx`) are not inspected in this workspace.
2. **Inputs belong to this task:** **PASS.** All 12 files in `inputs/` match the Antwerp-Ghent VIESR 2026 archive, naming `FAC-01`–`FAC-14`, `VMM-01`–`VMM-18`, 4 regional masts (`MAST-ANT-LB`, `MAST-BEV-KL`, `MAST-ZEL-KN`, `MAST-GNT-RM`), and 2026 timestamps (`2026-01-01` through `2026-12-31 23:59:59 CET`). Both distractor files (`scheldt_berth_dredging_permits_2026.xlsx` and `antwerp_lock_barge_transits_2026.txt`) are explicitly declared out of industrial permit compliance scope in `viesr_permit_compliance_memos_2026.txt` §1 and `viesr_enforcement_counsel_thread_2026.eml` §3.

---

## Part A: Solution Correctness & Gates A–B

### Independent Derivation vs. Author's Values

All computations were executed from scratch with `python3 -I` scripts in `work/` before comparing against `submission.md`.

#### Independent Step 1 — Attributed Annual Acute Perimeter Vapor Exceedances (Gate 1)
- **Data audit:** `ambient_perimeter_exceedances_2026.csv` has 310 rows: 16 `CAL_SPAN` rows (0 episode-ID overlap with valid rows) and 294 `VALID` arrivals spanning **223 unique `corridor_episode_id`** events (152 single-station, 71 two-station; **0 ties** in `peak_conc_ug_m3`; arrival spacing 30–80 min). `flanders_met_10min_2026.csv` has 210,240 rows (52,560 exact 10-min CET intervals × 4 masts) with 1,825 `TELEM_DROP` wind dropouts (6 timestamps with 2 simultaneous dropped masts; zero boundary drops).
- **Empirical wind-convention proof:** Integrating forward between the 71 sequential two-station pairs confirms standard meteorological FROM convention (`u = -v*sin(deg)`, `v = -v*cos(deg)`): median forward error `0.545 km` vs reversed sign `5.226 km` (median station separation `2.524 km`).
- **Derivation & comparison:**
  - Discrete-node 2D backward RK2 (10-min, IDW `p=2`, linear `(u,v)` interpolation across `TELEM_DROP`, peak-concentration anchor):
    `FAC-01: 13`, `FAC-02: 39`, `FAC-03: 13`, `FAC-04: 9`, `FAC-05: 13`, `FAC-06: 11` (author `12`), `FAC-07: 13`, `FAC-08: 14`, `FAC-09: 39`, `FAC-10: 13`, `FAC-11: 15`, `FAC-12: 9`, `FAC-13: 9`, `FAC-14: 13` (author `12`). Two-station disagreement = **8.5%** (6/71; author `8.5%`), turnaround conflict = **0.00%** (author `0.00%`).
  - Strongest rival (**Forward-Trajectory Inverse Dispersion** from all 14 facilities): `FAC-02: 38`, `FAC-09: 39`, `FAC-11: 15`, `FAC-06: 12`, `FAC-14: 12` (median miss `0.130 km`).
  - **Gate 1 Breaches (`>= Cap1`):** `FAC-02` (`39 >= 26`) and `FAC-09` (`39 >= 26`); `FAC-11` clears (`15 < 24`); all others clear (`9–14 < 26`).
- **Shortcut verification (Rule 3):**
  - Nearest-station: `FAC-02 = 14`, `FAC-09 = 20`, `FAC-11 = 40` (exact match to author's `14, 20, 40`; disagreement `90.1%`, turnaround `5.83%`).
  - Lag-0 upwind cone (25°–30°): `FAC-02 = 14`, `FAC-09 = 11`, `FAC-11 = 35`, hit rate `99.6%`, two-station disagreement `95.8%`, turnaround `4.04%–4.48%` (reproduces author's `14, 11, 35, 99.6%, 95.8%, 4.04%`).
  - Fixed `-30 min` upwind cone (25°): `13, 13, 35`, disagreement `84.5%` (matches author's `13, 14, 35, 83.1%`).

#### Independent Step 2 — Uncontained Active Chemical-Handling Yard Share (Gate 2)
- **Data audit:** `facility_site_lidar_dem_2026.tsv` has 8,844 RTK/LiDAR points (`569–701` per facility). Zero mismatches (`0/8,844`) between active `zone_class` (`PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`) and `chem_zone_m` bounding boxes in `site_stormwater_culverts_2026.ndjson`. `facility_storm_sump_logs_2026.csv` has 488 rows: 12 `AUDIT_HOLD` excluded, leaving **476 valid rows** (34 heavy Flemish rainstorms × 14 facilities).
- **Derivation & comparison:**
  - Linear TIN on `np.linspace(0, L, 36)` + Priority-Flood 8-connected + D8 overland routing scoped to `chem_zone_m`: reproduces **ALL 14 facilities to 0.00 pp**: `FAC-01: 8.17%`, `FAC-02: 7.04%`, `FAC-03: 1.44%`, `FAC-04: 29.04%`, `FAC-05: 2.95%`, `FAC-06: 5.04%`, `FAC-07: 6.09%`, `FAC-08: 3.65%`, `FAC-09: 4.97%`, `FAC-10: 25.33%`, `FAC-11: 3.85%`, `FAC-12: 5.67%`, `FAC-13: 7.54%`, `FAC-14: 4.31%`. Reconciles against the 34 observed rainstorms at **3.52%–3.57% relative RMSE** (author `3.5%`).
  - Standard Barnes (2014) **boundary-seeded Priority-Flood** evaluating uncontained share as `1 - lined retention capture` (Memo §2: `"equivalently less than 85.0% lined retention capture"`) gives the exact same `29.04% / 25.33% / 5.04%` (`3.69%` rRMSE).
  - HTML Table 3 2-decimal coordinates vs NDJSON 4-decimal coordinates give identical values (`0.00 pp` diff).
  - **Gate 2 Breaches (`>= 15.0%`):** `FAC-04` (`29.04%`) and `FAC-10` (`25.33%`); `FAC-06` clears (`5.04%`); all others clear (`1.44%–8.17%`).
- **Shortcut verification (Rule 3):**
  - Voronoi nearest-drain on `linspace_36`: `FAC-04 = 11.85%`, `FAC-10 = 11.85%`, `FAC-06 = 38.81%` (exact match!), storm rRMSE `18.01%` / MAPE `15.32%` (author `15.7%`).
  - Storm-sump volume ratio proxy (`1 - captured / (full_parcel * C * rain)`): `FAC-06 = 14.81%` mean / `15.05%` summed (author `15.2%`), confirming non-chemical roofs/roads confound sump totals.
  - **Unreproduced shortcut triples (`FIX_NOW`):** Standard OLS global planar slope routing (`98.15%, 0.00%, 0.00%`, rRMSE `34.6%`; planar-projected Voronoi `12.30%, 11.56%, 32.44%`, rRMSE `15.1%`) and raw unconditioned D8 (`5.19%, 16.00%, 0.15%` canal-only or `40.15%, 39.56%, 59.26%` non-retention, rRMSE `69.0%`; `17.93%–20.74%, 16.00%, 21.04%` with Voronoi trap fallback, rRMSE `10.4%–11.1%`) do not reproduce the author's exact `11.85% / 11.85% / 38.07%` and `12.59% / 16.15% / 29.04%` triples, although all shortcuts are decisively refuted by the 34-storm sump verification.

#### Independent Step 3 — Off-Regime Multi-Analyte CEMS Shift Share (Gate 3)
- **Data audit:** `facility_multiparameter_cems_2026.csv` has 11,062 rows: 91 `CAL_SPAN` and 56 `MAINT_TURNAROUND` excluded, leaving **10,915 valid shifts** (`722–847` per facility). Cross-check against `facility_operations_daily_2026.tsv` (170 `MAINT_TURNAROUND` facility-days) shows **0 valid CEMS shifts** on turnaround dates under both UTC and CET dates. Shift timestamps (`05:00`, `13:00`, `21:00` UTC = `06:00`, `14:00`, `22:00` CET) align with standard 8-hour forward shifts `[t_cet, t_cet + 8h)` (empirical clean-facility $R^2 = 0.475500$ vs `0.470863` centered, `0.467671` backward, `0.469321` instantaneous).
- **Derivation & comparison:**
  - High-breakdown MLTS (`alpha = 0.65`, seed 0, consistency-scaled one-step reweighting at `chi2(5, 0.99) = 15.08627`, forward 8-hr CET mean temp): reproduces `FAC-01 = 23.02%`, `FAC-07 = 19.00%`, `FAC-13 = 4.85%` **EXACTLY**, plus `FAC-03 = 3.26%`, `FAC-04 = 3.31%`, `FAC-08 = 4.27%`, `FAC-09 = 3.67%`, `FAC-10 = 3.09%`, `FAC-12 = 2.40%` exactly; compliant `FAC-02` (`2.88%` vs `3.15%`), `FAC-05` (`3.62%` vs `3.74%`), `FAC-06` (`3.08%` vs `2.96%`), `FAC-11` (`4.65%` vs `5.03%`), and `FAC-14` (`3.88%` vs `4.29%`) differ by `0.12–0.41 pp` (1–3 shifts) depending on reweighting consistency factor (`c_rw` vs unscaled reweight).
  - **Gate 3 Breaches (`>= 10.0%`):** `FAC-01` (`23.02%`) and `FAC-07` (`19.00%`); `FAC-13` clears (`4.85%`); all others clear (`2.40%–5.03%`).
- **Shortcut verification (Rule 3):**
  - OLS + classical Mahalanobis: `FAC-01 = 1.34%` (author `1.34%`), `FAC-07 = 1.38%` (author `1.38%`), `FAC-13 = 2.91%` (author `2.67%`) — misses both breachers.
  - OLS + Fast-MCD: `1.58%, 3.75%` (exact match to author's `1.58%, 3.75%`).
  - Coordinate-wise Tukey IRLS + Fast-MCD: `2.19%, 9.38%` (author `2.07%, 9.25%` — within 1 shift).
  - Unconditional Fast-MCD: `FAC-13 = 23.30%` (author `22.69%` — falsely flags `FAC-13`).
  - 2-component Joint GMM: `FAC-13 = 32.40%` (author `23.67%` — falsely flags `FAC-13`).
  - Low-load core (`<76%` steam load) covariance consistency: Frobenius relative error on `FAC-01/07` confirms `MLTS = 0.059 << IRLS = 0.423 < OLS = 0.510 << Uncond MCD = 2.664` (author's exact norm formula behind `0.411 / 0.360 / 0.798 / 0.148` should be named in Step-by-Step).

#### Combine & Vocabulary Check (Gate B)
- Article 42 logical-OR (`>=` on unrounded values, zero cross-pathway netting): certifies `{FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10}` (6 facilities) and clears the remaining 8.
- Every decisive term (`Mandatory Continuous Containment Order`, `VIESR`, `Cap1`, `PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`, `CANAL_CULVERT`, `RETENTION_INLET`, `15.086`, `CAL_SPAN`, `MAINT_TURNAROUND`, `TELEM_DROP`, `AUDIT_HOLD`, all 14 facility names) is explicitly grounded in the shipped inputs.

---

## Part B: Determinism, Fork List (18 Rows), Rivals, Seeds, Independence

### 1. Fork List (18 Rows — All Run in Code)

| # | Step | Fork / Variant (Source) | Key Figures (Computed) | Author Band Check | Call Flips? | Pin / Resolution |
|---|---|---|---|---|---|---|
| 1 | Step 1 | Advection integrator: RK4 10m / 5m, Petterssen 10m, RK2 5m (Box valid) | F02 `39`, F09 `38–39`, F11 `15` (dis `2.8%–8.5%`) | Inside all bands | **NO** | Convergent valid routes; identical call |
| 2 | Step 1 | Advection integrator: Euler 10m / 5m fwd & bwd (Box valid) | F02 `34–40`, F09 `33–37`, F11 `14–18` | **Outside** F02/09/11 bands | **NO** | Call invariant; `FIX_NOW` widen Step 1 bands or drop 1st-order Euler from tight band claim |
| 3 | Step 1 | Trajectory distance: continuous segments vs discrete 10m nodes (Choice point) | F02 `39`, F09 `37`, F11 `15` (vs `39, 39, 15`) | Inside all bands | **NO** | Convergent (`FIX_NOW` state discrete nodes in Step-by-Step) |
| 4 | Step 1 | Spatial wind interpolation: IDW `p=1,3`, Barnes `6/12 km`, Nearest mast, 4-mast mean (Box valid + choice point) | F02 `38–39`, F09 `37–39`, F11 `15–16` | Inside all bands | **NO** | Convergent across all 6 spatial interpolators |
| 5 | Step 1 | `TELEM_DROP` handling: drop missing mast in IDW vs circular `(speed,dir)` interp vs `(u,v)` linear interp (Choice point) | F02 `39`, F09 `37–39`, F11 `14–15` | `DropMissing` F11=`14` < `14.8` | **NO** | Call invariant; `FIX_NOW` widen F11 lower band to `14.0` |
| 6 | Step 1 | Lookback horizon: `2h, 2.5h, 3h, 4h, 6h, 8h` (Choice point) | Identical `F02=39, F09=39, F11=15` | Inside all bands | **NO** | Completely invariant for `T >= 2h` |
| 7 | Step 1 | Strongest rival: Forward-Trajectory Inverse Dispersion from 14 facilities (Rival) | F02 `38`, F09 `39`, F11 `15`, F06 `12`, F14 `12` | Inside all bands | **NO** | Confirms golden across all 14 facilities |
| 8 | Step 1 | Multi-station anchor: first arrival / closest approach / all 294 arrivals (Choice point) | First: `38, 35, 14`; Closest: `38, 36, 15`; All294: `62, 62, 19` | N/A (pinned out) | **NO** | **Stated pin:** Counsel email lines 70–72 ("each unique `corridor_episode_id` counts once... anchored on the peak-concentration station arrival") |
| 9 | Step 1 | Shortcuts: Lag-0 upwind cone / Lag-30m cone / Nearest-station (Box wrong) | Lag-0: `14, 11, 35`; Lag-30m: `13, 13, 35`; Nearest: `14, 20, 40` | Wrong call | **YES (ruled out)** | **Forced data pin:** 2-station crossing conflict `84.5%–95.8%` vs `8.5%`; turnaround conflict `4.04%–5.83%` vs `0.00%` (Counsel email lines 75–78: offline = zero releases) |
| 10 | Step 2 | Interpolator + conditioning + routing on `linspace_36`: Cubic, RBF-TPS, IDW2, PF4/D4, Planchon-Darboux, Quinn/Holmgren MFD (Box valid) | F04 `28.30–29.04%`, F10 `24.44–25.66%`, F06 `5.04–6.22%` | Inside all bands | **NO** | Convergent across all 8 valid routes (`3.5%–3.9%` storm rRMSE) |
| 11 | Step 2 | Grid phase & resolution: cell-centers `(i+0.5)*L/n` at `n=36, 40, 48, 50, 60, 72, 100` & `linspace` at `48, 60` (You + choice point) | `centers_36`: `27.78%, 23.57%, 3.70%`; `n>=40`: `28.56–29.89%, 24.90–26.30%, 4.88–6.02%` | `centers_36` **below** bands; `n>=40` inside | **NO** | Call invariant (`>=15%`); `FIX_NOW` state `linspace` phase & widen bands for `centers_36` |
| 12 | Step 2 | Strongest rivals: Direct Delaunay TIN PF+SD (no raster) & Boundary-seeded Barnes Priority-Flood (`1 - retention`) (Rivals) | TIN: `31.67%, 26.21%, 4.52%`; Boundary-PF: `29.04%, 25.33%, 5.04%` | TIN F04=`31.67%` > `31.23%` | **NO** | Call invariant; `FIX_NOW` widen F04 upper band to `31.70%` |
| 13 | Step 2 | Scope & coordinate precision: HTML 2-dec vs NDJSON 4-dec box; full-parcel scope (Choice point) | HTML vs NDJSON: `0.00 pp` diff; Full parcel: `32.79%, 30.63%, 14.20%` (9 breaches) | HTML exact; full-parcel ruled out | **NO / YES (pinned out)** | **Stated pin:** Memo §2 & Counsel email lines 47–50 ("calculated strictly over the regulated active chemical-handling yard footprint `PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`") |
| 14 | Step 2 | Shortcuts: Voronoi / Planar slope / Unconditioned D8 / Sump volume ratio (Box wrong) | Voronoi `11.85/11.85/38.81%`; Raw D8 `5.19/16.00/0.15%` (trap `17.9–20.7%`); Sump proxy F06 `14.8–15.1%` | Wrong call | **YES (ruled out)** | **Forced data pin + stated pin:** 34-storm sump mass balance (`10.4%–69.0%` rRMSE vs `3.5%`); Counsel email lines 45–50 (non-chemical roofs drain into sumps) |
| 15 | Step 3 | Strongest rivals & estimators: MLTS (`alpha=0.55–0.75`, rw99/rw975/norw/nocons), Joint `(X,Y)` Fast-MCD (`0.55–0.75`), MV-MM Tukey, Quad load, Hotelling F, Low-load `<76%` core (Box valid + rivals) | F01 `20.46–23.26%`, F07 `18.12–20.00%`, F13 `3.64–6.19%` (Joint MCD F13=`5.34%`; norw MLTS F01=`22.78%`, F07=`18.75%`) | **Outside** razor-thin Step 3 bands | **NO** | Call completely invariant (`>=10%`); `FIX_NOW` widen Step 3 bands to >= ±3% & cover `Joint_MCD` (`5.34%`) |
| 16 | Step 3 | Shift temperature matching: `[t,t+8h)` mean vs IDW2 vs centered `[t-4h,t+4h)` vs backward `[t-8h,t)` vs instant vs 1h UTC bug (Choice point) | F01 `22.53–23.02%`, F07 `19.00–19.62%`, F13 `4.85–5.58%` | Centered/bwd/inst **outside** tight bands | **NO** | Forward `[t,t+8h)` empirically pinned by clean $R^2$ (`0.4755` max) + `06/14/22 CET` shifts; call invariant; `FIX_NOW` widen Step 3 bands |
| 17 | Step 3 | Random seeds on MLTS: seed `0`, `1`, `42` (Part B step 9) | Identical `23.02%, 19.00%, 4.85%` across all 3 seeds | Inside all bands | **NO** | Seed `0` stated in Step-by-Step; zero seed sensitivity |
| 18 | Step 3 | Shortcuts: OLS classical / OLS+MCD / Coord IRLS+MCD / Uncond Fast-MCD / 2-comp GMM (Box wrong) | OLS `1.34/1.38/2.91%`; OLS+MCD `1.58/3.75%`; IRLS `2.19/9.38%`; Uncond `F13=23.30%`; GMM `F13=32.40%` | Wrong call | **YES (ruled out)** | **Stated pin + field standard:** Memo §2 ("conditioned on shift steam load and regional ambient air temperature") rules out uncond MCD/GMM; high-leverage breakdown + low-load core discrepancy (`0.059` vs `0.423–0.510`) rules out OLS/coord-IRLS |

### 2. Convention Check, Prompt-Instruction Replay & Population Check
- **Convention Check:** Every deciding rule is **stated** (Memo `VIESR-2026-M19` & counsel email: closed 2026 CET cutoff, `FAC-01`–`FAC-14` scope, maritime exclusions, `Cap1`/`15.0%`/`10.0%` ceilings, `>=` inclusive on unrounded values, logical-OR Article 42, unique `corridor_episode_id` anchored on peak concentration, active chemical polygon scope, 99% `chi2(5)=15.086` conditioned on steam load and ambient temp, QA flag exclusions) or **forced by data/physics** (wind FROM convention verified at `0.545 km` vs `5.226 km`, backward trajectory vs straight-line refuted by 2-station continuity and turnaround zero-release physics, depression-filled overland routing forced by 34-storm sump mass balance, high-breakdown multivariate regression forced by high-leverage corruption vs low-load stoichiometric core). Zero unstated or contradicted rules move the call.
- **Prompt-Instruction Replay:** All three sentences of `prompt.txt` are followed literally by the author's answer; pricing the exact population named in `prompt.txt` ("permitted industrial facilities along the Antwerp-Ghent corridor") reproduces the identical 6-facility MCCO slate.
- **Method Independence:** **CONFIRMED (3 genuinely independent steps).** Step 1 (ambient vapor trajectories), Step 2 (LiDAR DEM stormwater routing), and Step 3 (multi-analyte CEMS regime screening) share no intermediate results, use disjoint primary datasets, and certify disjoint facility pairs (`{FAC-02, FAC-09}`, `{FAC-04, FAC-10}`, `{FAC-01, FAC-07}`). Getting any step wrong leaves the other two steps' inputs and outputs completely unaffected.
- **Margin Robustness:**
  - Gate 1: Breachers `33–40` vs `Cap1 = 26` (min margin `+7` episodes); cleared `FAC-11` `14–18` vs `Cap1 = 24` (min margin `6` episodes), others `<= 17` vs `26` (`>= 9`).
  - Gate 2: Breachers `23.43%–31.67%` vs `15.0%` (min margin `+8.43 pp`); cleared `1.08%–8.73%` vs `15.0%` (min margin `6.27 pp`).
  - Gate 3: Breachers `18.12%–23.26%` vs `10.0%` (min margin `+8.12 pp`); cleared `2.40%–6.71%` vs `10.0%` (min margin `3.29 pp`).
  - All margins exceed `2×` full variant spread. Zero boundary ties (`>=` vs `>` invariant everywhere).

---

## Rules 8, 9, and 10 Audit

- **Rule 8 (Zero template closeout in answer blocks): PASS.** Checked all four fields of `submission.md`: zero occurrences of `F1`/`F2`/`F3` closed-archive boilerplate, "drop-one lattice", "Cartesian method grid", or "0/N flips". All prose is plain domain-native environmental compliance reasoning.
- **Rule 9 (Zero planted model-selection contests): PASS.** Checked all shipped governing documents (`viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`, `viesr_facility_permit_register.html`) and `submission.md`: zero holdout RMSE/MAPE/Brier/deviance/BIC/CV/diagnostic selection rules. Method adjudication rests exclusively on physical/domain laws (2-station plume continuity + offline zero-release impossibility, 34-storm hydrological mass balance `Q = C * A * R`, and breakdown resistance on the low-load stoichiometric manifold).
- **Rule 10 (Production-data realism & mixed step kinds): PASS.**
  - **Architecture & step mix:** Clean break from retired Gen-2 (no policy PDF, no 3 disjoint estimator-trick streams, no ratified tier table). Mixes three distinct analytical modalities: Lagrangian spatiotemporal plume physics + deduplication/turnaround linkage (Step 1), LiDAR DEM hydrological catchment routing + polygon scoping + storm mass-balance reconciliation (Step 2), and high-breakdown multivariate regression (Step 3 — at most one statistical model-choice step), combined via a native statutory logical-OR compliance rule.
  - **Empirical realism checks on shipped data:** Zero boundary clipping walls across all continuous numeric columns (`cnt=1` at min/max everywhere except dry `rain=0` and discrete `duration_min`); irregular per-facility LiDAR point clouds (`569–701` pts, NN-dist CV `0.33–0.46`); realistic Flemish seasonal (`2.82°C` Jan to `18.75°C` Jul) and diurnal temperature curves; 34 realistic heavy rainstorms (`18–38 mm`); cross-table turnaround reconciliation (`0` conflicts across 170 turnaround days and 10,915 valid CEMS shifts); non-uniform facility shift counts (`722–847` valid shifts) and realistic winter campaign load profile on `FAC-13` (`84%–92%` Dec–Feb vs `57%` Mar–Nov).
  - **Two minor physical smoothness observations (informational only; not `SEND_BACK`):**
    1. `flanders_met_10min_2026.csv` carries identical `ambient_temp_c` across all 4 regional masts at every timestamp (`cross-mast diff std = 0.000°C`, `corr = 1.0`), whereas `wind_speed_m_s` (`corr = 0.996`) and storm `rain_mm_10m` (`diff std = 0.844 mm`) vary slightly across masts.
    2. In `ambient_perimeter_exceedances_2026.csv`, across all 71 two-station sequential plume pairs, the second (farther downwind in 68/71 cases) arrival has a higher `peak_conc_ug_m3` than the first arrival in **71/71 pairs** (`c2/c1` spans `1.138–1.430`, median `1.310`), inverting typical downwind Gaussian dilution (this guarantees 0 peak-concentration ties under counsel's anchoring rule and does not affect determinism; even anchoring on the first arrival yields the identical MCCO call).

---

## Fix (`Disposition: FIX_NOW` — `submission.md` Only)

**Where:** `solution` (`dr_task2/submission.md` only; **do not** touch `prompt.txt` or `target.zip`).

1. **Widen Step 3 bands to meet the ±3% floor and admit listed valid routes & shift-window conventions** (in `Supplementary Questions` and `Step-by-Step` Step 3, plus update `Alternative Answers / Paths` Valid route #3):
   - `FAC-01` (`23.02%`): widen band from `22.84% to 23.20%` → **`22.30% to 23.75%`** (covers ±3% floor `22.33%–23.71%`, non-reweighted MLTS `22.78%`, unscaled reweighted MLTS `23.26%`, and centered/backward/instant 8-hr shift temperature windows `22.53%–22.78%`).
   - `FAC-07` (`19.00%`): widen band from `18.91% to 19.47%` → **`18.40% to 20.05%`** (covers ±3% floor `18.43%–19.57%`, non-reweighted MLTS `18.75%`, backward 8-hr temp `19.62%`, and unscaled reweighted MLTS `20.00%`).
   - `FAC-13` (`4.85%`): widen band from `4.64% to 5.19%` → **`4.50% to 5.65%`** (admits `Joint (Z,Y) Fast-MCD` at `5.34%` — already listed in the Alternatives box — and backward 8-hr temp at `5.58%`). Update Alternatives box Valid route #3 range for `FAC-13` from `4.73% to 5.10%` to `4.73% to 5.34%`.
   - In Step-by-Step Step 3, state the exact forward 8-hr CET shift window (`[shift_ts_cet, shift_ts_cet + 8h)`), the one-step `chi2(5, 0.99)` consistency-scaled reweighting applied to MLTS, and the specific covariance discrepancy norm behind `0.411 / 0.360 / 0.798 / 0.148`.
2. **State Step 2 grid phase & widen Step 2 bands for cell-center 36×36 and Direct Delaunay TIN** (in `Supplementary Questions` and `Step-by-Step` Step 2):
   - In Step-by-Step Step 2 item 3, explicitly state endpoint-inclusive grid coordinates (`np.linspace(0, Lx, 36)` × `np.linspace(0, Ly, 36)`) so a literal rebuild reproduces `29.04% / 25.33% / 5.04%` on the first run.
   - Widen Step 2 bands to cover standard GIS cell-center 36×36 (`27.78% / 23.57% / 3.70%`) and Direct Delaunay TIN routing (`31.67%` on `FAC-04`):
     - `FAC-04`: `28.24% to 31.23%` → **`27.30% to 31.70%`**
     - `FAC-10`: `24.30% to 26.97%` → **`23.40% to 27.00%`**
     - `FAC-06`: `4.32% to 8.41%` → **`3.40% to 8.41%`**
3. **Align Step 1 bands and `Euler` Alternatives-box claim** (in `Supplementary Questions`, `Step-by-Step` Step 1, and `Alternative Answers / Paths` Valid route #1):
   - Either widen Step 1 bands to **`FAC-02: 34.0 to 41.0`**, **`FAC-09: 34.0 to 40.8`**, **`FAC-11: 14.0 to 18.0`** (and update Alternatives box Valid route #1 spans to cover 1st-order Euler and `DropMissingMast`), OR replace `Euler` in Valid route #1 with 2nd/4th-order/inverse schemes (`RK2`, `RK4`, `Petterssen`, forward-trajectory inverse, where `FAC-02 = 38–39`, `FAC-09 = 37–39`, `FAC-11 = 15`) and widen `FAC-11` lower bound to `14.0` for `DropMissingMast`. Also note discrete 10-min trajectory nodes in Step-by-Step Step 1 item 3.
4. **Reconcile Step 2 shortcut triples** (in `Step-by-Step` Step 2 item 2 and `Alternative Answers / Paths` Wrong approach #1):
   - Either specify the exact heuristic behind the quoted global planar (`11.85%, 11.85%, 38.07%`, rRMSE `15.5%`) and raw unconditioned D8 (`12.59%, 16.15%, 29.04%`, rRMSE `14.6%`) figures, or update them to reproducible standard formulations (e.g., Voronoi `11.85%, 11.85%, 38.81%`, storm rRMSE `18.0%`; raw unconditioned D8 with nearest-drain puddle fallback `17.93%–20.74%, 16.00%, 21.04%`, rRMSE `10.4%–11.1%`, or pure unfilled D8 `5.19%, 16.00%, 0.15%` canal / `69.0%` rRMSE).
