# Determinism Audit Report (Holistic Audit v6, Determinism Mode — Pass 3) — `dr_task2`

- **Audit date**: 2026-12-19
- **Workspace**: `/tmp/holistic-dr_task2-determinism-6pf6slpu` (`holistic.py dr_task2 --mode determinism`, 12 input files, strict isolation)
- **Stamped MD5s (`manifest.json`)**:
  - `prompt.txt`: `9101c3cec9d021c49703f3d519f9437e`
  - `target.zip`: `312744c76732f3c5414fa19b38afc848`
  - `submission.md`: `a4613cd544be7eec749f5e6b3fdfdce4`

---

## Executive Summary

- **Verdict: DETERMINISTIC** (note: `decision_reproduces: yes` and every committed answer, supplementary figure, grading band, and `Combine` margin is uniquely forced and reproduces cleanly; one sub-step diagnostic formula/figure mismatch in `submission.md` Step 2 requires an answer-block-only edit under Contract Rule 3 / Part A step 6)
- **Disposition: FIX_NOW** (answer-block edits in `submission.md` ONLY; `prompt.txt` and `target.zip` pass every gate cleanly with ZERO edits required)
- **Rule 8: PASS** (zero internal generator boilerplate, `F1`/`F2`/`F3` checklists, drop-one lattices, Cartesian grids, or `0/N flips` in `submission.md`)
- **Rule 9: PASS** (zero planted model-selection contests — no holdout RMSE/MAPE/Brier/deviance/BIC/CV selection prescriptions in any shipped governing document or Step-by-Step; all verification checks are physical plume-crossing, hydrometric mass-balance, and low-load chemical manifold checks)
- **Rule 10: PASS** (production-mirroring realistic synthetic pack across 12 files: non-uniform shuffled LiDAR point clouds with `ADMIN_COURTYARD`/`ACCESS_ROAD`/`PARKING_APR`, chronologically interleaved CEMS shift IDs with 11,047 transitions across 11,067 rows and zero boundary clipping walls, realistic Flemish meteorology, two unlabelled port distractors, and three genuinely distinct analytical step kinds; zero Gen-2 or toy-generation tells)

---

## Holistic Audit v6 Summary Lines

- **Step 0 (Pre-flight)**: **PASS** — Final recommendation, all 42 supplementary facility figures, Step-by-Step solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box are complete with computed values; all 14 facilities, 18 VMM stations, 4 met masts, dates (closed-2026 CET), and filenames match the 12 shipped inputs.
- **correctness**: **PARTIAL (`SOLUTION_WRONG` on sub-step diagnostic claims only; 100% PASS on all committed answers, bands, and Combine margins)**
- **figures_checked**: 42 committed facility pathway figures (14 Gate 1 + 14 Gate 2 + 14 Gate 3), 9 key bands, 14-facility MCCO order/clear roster, 3 `Combine` smallest cleared-facility margins, plus all shortcut/diagnostic figures across Steps 1–3 (60+ figures derived from scratch in code before comparison).
- **decision_reproduces**: **yes** — Certified 6-facility 2027 MCCO order slate (`FAC-01`, `FAC-02`, `FAC-04`, `FAC-07`, `FAC-09`, `FAC-10`) and 8 cleared facilities (`FAC-03`, `FAC-05`, `FAC-06`, `FAC-08`, `FAC-11`, `FAC-12`, `FAC-13`, `FAC-14`) reproduce identically under independent derivation and across all 30+ defensible variants.
- **mismatches**:
  1. **Step 2 storm-sump relative RMSE sub-step diagnostic claims (`submission.md` Step 2 lines 2–3 and Alternatives Box item 1 — `FIX_NOW`)**: On the exact formula printed in `submission.md` (`sqrt(mean((pred - obs)^2)) / mean(obs)` over the 476 valid `(facility, storm)` inflow rows in `facility_storm_sump_logs_2026.csv`, with `pred = parcel_lx_m * parcel_ly_m * runoff_coeff_c * whole_parcel_ret_frac * storm_rain_m` and `obs = captured_inflow_m3`), our code produces:
     - Conditioned PF8 D8: **3.86% (`3.9%`)** under both IDW2 and 4-mast mean storm rain — vs author's claimed **`3.5%`**. Mathematically, even a 14-parameter oracle least-squares fit of per-facility retention fractions directly to the 476 observed rows has a hard lower bound of **3.71%** under every rain definition (IDW2, 4-mast mean, min, max, or any single mast), proving `3.5%` is mathematically unreachable on `sqrt(mean((pred - obs)^2)) / mean(obs)` over the 476 rows.
     - Euclidean Voronoi: **20.42% (`20.4%`)** (4-mast mean: `20.41%`) — vs author's claimed **`15.7%`** (`+4.7 pp` discrepancy).
     - Planar-detrended nearest-drain (`k=11..12` bias matching author's exact `11.85% / 11.85% / 38.07%`): **20.13% (`20.1%`)** — vs author's claimed **`15.5%`** (`+4.6 pp` discrepancy).
     - Unconditioned steepest-descent D8 with origin nearest-drain puddle fallback (matching author's exact `12.59% / 16.15% / 29.04%`): **18.80% (`18.8%`)** (4-mast mean: `18.84%`) — vs author's claimed **`14.6%`** (`+4.2 pp` discrepancy).
     - Note: Even across 11 alternative normalizations tested (including `sqrt(mean((p-o)^2))/sqrt(mean(o^2))`, `sqrt(mean(((p-o)/o)^2))`, `sqrt(mean((pf-of)^2))/mean(of)` [which gives `3.48%` PF8 but `18.09%` Voronoi and `16.50%` UncondD8], `mean(|p-o|)/mean(o)`, 14-facility totals, 34-storm totals, and trapezoidal/cell-center grids), none produces `(3.5%, 15.7%, 15.5%, 14.6%)`. Importantly, the true recomputed figures (`3.9%` vs `20.4%`, `20.1%`, `18.8%`) refute the shortcuts *even more strongly* than claimed, and all 14 Step 2 facility shares and bands reproduce to `0.00%`.
  2. **Step 3 clean-inlier low-load core consistency sub-step diagnostic (`submission.md` Step 3 line 2 and Alternatives Box item 1 — minor clarity note)**: Using clean inliers below 76% steam load (excluding sporadic background anomalies via low-load MLTS-0.85 or `chi2(0.99)` trimming), the 14-facility mean discrepancy `(1/5)|log det(S_hat) - log det(S_low)| + |(1/5) mean(d^2_low) - 1|` gives **`0.06–0.07`** (`0.10` on key 3) for high-breakdown joint regression vs **`0.44–0.46`** for OLS (`0.65–0.66` key 3), **`0.45–0.46`** for coordinate-wise IRLS with classical covariance (`0.14–0.15` 14-fac mean / `0.46` key 3 with Fast-MCD residuals), and **`0.95–0.97`** for unconditional Fast-MCD (vs author's `0.148`, `0.411`, `0.360`, `0.798`). The 5x–15x separation reproduces solidly; specifying the exact background-anomaly trim rule and facility set alongside the Step 2 RMSE update will make this sub-step diagnostic verbatim reproducible too.
- **determinism**: **pinned**
- **unpinned_forks**: **none** — Every answer-moving alternative has a direct quoted pin in `viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`, `viesr_facility_permit_register.html`, or an unambiguous physical/data-identity refutation from the shipped files.
- **giveaways**: **none** — Zero input files state the recommendation, decisive figures, or scripts/deliverables. Both distractors (`antwerp_lock_barge_transits_2026.txt`, `scheldt_berth_dredging_permits_2026.xlsx`) are realistic unlabelled regional port documents.

---

## Pass 2 Residual Items Verification

1. **`Combine` smallest cleared-facility margins**: **RESOLVED / VERIFIED EXACT**. Among the 8 cleared facilities (`FAC-03`, `FAC-05`, `FAC-06`, `FAC-08`, `FAC-11`, `FAC-12`, `FAC-13`, `FAC-14`), the true smallest margins below statutory ceilings are:
   - Gate 1: **9 episodes** on `FAC-11` (`24 - 15 = 9`; next smallest `FAC-08`: `26 - 14 = 12`). Matches `submission.md` literally.
   - Gate 2: **7.46 pp** on `FAC-13` (`15.0% - 7.54% = 7.46 pp`; next smallest `FAC-12`: `15.0% - 5.67% = 9.33 pp`; note `FAC-01` at `8.17%` is ordered via Gate 3, not cleared). Matches `submission.md` literally.
   - Gate 3: **4.97 pp** on `FAC-11` (`10.0% - 5.03% = 4.97 pp`; next smallest `FAC-13`: `10.0% - 4.85% = 5.15 pp`). Matches `submission.md` literally.
2. **Step 3 lower band edges covering textbook non-reweighted 50%-bdp Lopuhaa S-regression & Multivariate MM-regression**: **RESOLVED / VERIFIED INSIDE BANDS**.
   - Textbook non-reweighted 50%-bdp Lopuhaa (1989) Multivariate Tukey-Biweight S-regression (`c0 = 4.6520` for `q = 5`): `FAC-01 = 21.92%` (band `21.80%–23.75%`), `FAC-07 = 18.00%` (band `17.90%–20.05%`), `FAC-13 = 4.73%` (band `4.50%–5.65%`). All 3 squarely inside bands; identical Gate 3 breachers (`FAC-01`, `FAC-07`).
   - Textbook Kudraszow-Maronna (2011) Multivariate MM-regression holding 50%-bdp S-scatter fixed across 85%–95% efficiency (`c1 = 4.68–6.53`): `FAC-01 = 21.92%`, `FAC-07 = 18.00%`, `FAC-13 = 4.61%–4.73%`. All 3 squarely inside bands; identical Gate 3 breachers.
3. **Step 2 storm-sump RMSE definition & Step 3 low-load core / calendar-day shift-window definitions**:
   - Step 3 calendar-day 8-hour CET shift-window definition (`S1_DAY` 06:00–14:00, `S2_EVE` 14:00–22:00, `S3_NIGHT` 22:00–06:00): **VERIFIED EXACT** (`FAC-01 = 23.02%`, `FAC-07 = 19.00%`, `FAC-13 = 4.85%`; forward/centered/backward 8h windows all stay inside bands: `FAC-01 22.90%–23.02%`, `FAC-07 19.00%–19.50%`, `FAC-13 4.85%–5.58%`).
   - Step 3 clean-inlier low-load core definition: **VERIFIED** qualitatively and quantitatively (5x–15x separation; raw untrimmed `<76%` would fail because of ~3–4% sporadic background anomalies, confirming the stated exclusion is load-bearing).
   - Step 2 `sqrt(mean((pred - obs)^2)) / mean(obs)` formula: **MISMATCH FOUND (`FIX_NOW` above)** — the newly printed explicit formula yields `3.9%` / `20.4%` / `20.1%` / `18.8%` on the final `target.zip`, not `3.5%` / `15.7%` / `15.5%` / `14.6%`.

---

## Part A: Independent Derivation vs Author's Values

### Step 1 — Attributed Annual Acute Perimeter Vapor Exceedances (Gate 1)
- **Data verified**: 310 rows in `ambient_perimeter_exceedances_2026.csv`; excluding 16 `CAL_SPAN` rows yields 294 valid arrivals spanning 223 unique `corridor_episode_id`s (152 single-station, 71 two-station; 0 duplicate `event_id`s; 0 `peak_conc_ug_m3` ties across the 71 two-station pairs; 0 overlap between `CAL_SPAN` and `VALID` episode IDs). `flanders_met_10min_2026.csv` has exact complete 10-minute fixed CET coverage (`4 × 365 × 144 = 210,240` rows; 1,825 `TELEM_DROP` rows with blank wind speed/direction; max 2 simultaneous mast dropouts across 6 steps).
- **Physics check on 71 two-station crossings**: Forward RK2 advection from station 1 to station 2's arrival time misses station 2 by a median of **0.480 km** (mean 0.570 km), versus **5.829 km** (mean 5.463 km) under straight-line arrival-time wind — confirming exact meteorological wind-from-direction physics (`u = -ws*sin(dir)`, `v = -ws*cos(dir)`, `0.6 km` per `m/s` per 10-min step).
- **Comparison**:
  - Author's RK2 10-min discrete-node midpoint trajectory with regularized IDW2 (`1/(d^2 + eps)`, `eps = 0.25–1.0 km^2`) reproduces **14/14 facilities identically** (`FAC-01: 13`, `FAC-02: 39`, `FAC-03: 13`, `FAC-04: 9`, `FAC-05: 13`, `FAC-06: 12`, `FAC-07: 13`, `FAC-08: 14`, `FAC-09: 39`, `FAC-10: 13`, `FAC-11: 15`, `FAC-12: 9`, `FAC-13: 9`, `FAC-14: 12`; sum = 223; two-station disagreement = **8.5%**; turnaround conflicts = **0.00%**).
  - Unregularized IDW2 (`eps = 1e-12`) flips 1 compliant episode (`EP-2026-0034`, 0.110 km vs 0.111 km) between `FAC-06` (11 vs 12) and `FAC-14` (13 vs 12), both >12 episodes below Cap1 = 26; our first-principles continuous segment-min RK4 5-min gives `FAC-02 = 39`, `FAC-09 = 38`, `FAC-11 = 15` (all squarely inside bands `34.0–41.0`, `34.0–40.8`, `14.0–18.0`, 2-station disagreement 5.6%).
  - Hurried shortcuts reproduce: Nearest-station `14 / 20 / 40` (exact); lag-0 upwind cone `14 / 11 / 35` (`25–30°`), `95.8%` 2-station disagreement, `4.04%` turnaround conflicts, `99.6%` hit rate; `-30 min` upwind cone `13 / 13–14 / 35`, `83.1%` 2-station disagreement.

### Step 2 — Uncontained Active Chemical-Handling Yard Share (Gate 2)
- **Data verified**: 8,844 LiDAR points in `facility_site_lidar_dem_2026.tsv` (0 duplicates; 569–701 points/facility; 0 mismatches between active `zone_class` in `{PROCESS_PAD, TANK_YARD, LOADING_BAY}` and `chem_zone_m` bounding box in `site_stormwater_culverts_2026.ndjson`); 488 rows in `facility_storm_sump_logs_2026.csv` -> 476 valid rows across 34 heavy storms after dropping 12 `AUDIT_HOLD` rows (`34 × 14 = 476`). Table 3 2-decimal rounded bounds and ndjson 4-decimal bounds produce **identical 0.00% difference** across all 14 facilities.
- **Comparison**:
  - 36×36 endpoint-inclusive linear-triangulation DEM + Priority-Flood 8-connected + D8 routing reproduces **14/14 facilities to 0.00%** (`FAC-01: 8.17%`, `FAC-02: 7.04%`, `FAC-03: 1.44%`, `FAC-04: 29.04%`, `FAC-05: 2.95%`, `FAC-06: 5.04%`, `FAC-07: 6.09%`, `FAC-08: 3.65%`, `FAC-09: 4.97%`, `FAC-10: 25.33%`, `FAC-11: 3.85%`, `FAC-12: 5.67%`, `FAC-13: 7.54%`, `FAC-14: 4.31%`).
  - Hurried active-yard shares reproduce to **0.00%**: Euclidean Voronoi `11.85% / 11.85% / 38.81%`, planar-detrended nearest-drain (`k=11..12`) `11.85% / 11.85% / 38.07%`, unconditioned D8 with origin nearest-drain fallback `12.59% / 16.15% / 29.04%`, storm-sump volume ratio proxy `FAC-06 = 15.05%` (author `15.2%` under minor rain/rounding diff; flags 13 of 14 facilities).
  - **Sub-step diagnostic mismatch (`FIX_NOW`)**: Exact 476-row `sqrt(mean((pred - obs)^2)) / mean(obs)` yields **3.86% (`3.9%`)** for PF8 D8, **20.42% (`20.4%`)** for Voronoi, **20.13% (`20.1%`)** for planar-detrended nearest-drain, and **18.80% (`18.8%`)** for unconditioned D8 (vs `3.5%`, `15.7%`, `15.5%`, `14.6%` printed in `submission.md`).

### Step 3 — Off-Regime Multi-Analyte CEMS Shift Share (Gate 3)
- **Data verified**: 11,067 rows in `facility_multiparameter_cems_2026.csv` (0 duplicate IDs or `(facility_id, shift_ts_utc)` pairs); excluding 96 `CAL_SPAN` and 56 `MAINT_TURNAROUND` rows retains **10,915** valid operating shifts, reconciling **100%** (0 daily mismatches across 5,110 facility-days, 0 valid rows on turnaround days) with `facility_operations_daily_2026.tsv` (`sum(operating_shifts) = 10,915`). `shift_ts_utc + 1h` aligns cleanly to CET hours 06 (`S1_DAY`), 14 (`S2_EVE`), and 22 (`S3_NIGHT`). Statutory cutoff `chi2.ppf(0.99, df=5) = 15.086272`.
- **Comparison**:
  - High-breakdown MLTS (`alpha = 0.65`, truncated-chi-square `c_alpha`, 97.5% reweighting with `c_rw`, `seed = 0`) reproduces **all deciding and headline figures to 0.00%** (`FAC-01: 23.02%`, `FAC-07: 19.00%`, `FAC-13: 4.85%`) and 11/14 facilities identically (`FAC-02: 3.15%`, `FAC-03: 3.26%`, `FAC-04: 3.31%`, `FAC-06: 2.96%`, `FAC-08: 4.27%`, `FAC-09: 3.67%`, `FAC-10: 3.09%`, `FAC-12: 2.40%`; remaining 3 compliant sites within 1–3 shifts / `<=0.39 pp` due solely to elemental-subset RNG draw order, all `>4.4 pp` below 10.0%).
  - Hurried shortcuts reproduce: OLS + classical Mahalanobis `1.34% / 1.38% / 2.67%` (exact); OLS + Fast-MCD (`sf=0.65`) `1.58% / 3.75%` (exact); coordinate-wise Tukey IRLS + Fast-MCD `2.07%–2.19% / 9.25%` (exact on FAC-07); unconditional Fast-MCD `22.33%–23.30%` on FAC-13 (author `22.69%`); joint 2-component GMM `23.67%` on FAC-13 (exact).

---

## Part B: Determinism & Fork Table (29 Forks Run in Code)

| # | Pathway & Fork / Rival | Source | Computed Key Figures | Gate Call / Roster Flip? | Leaves Band? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Step 1: Author baseline (RK2 10m discrete-node IDW2 `eps=0.25`, peak anchor) | Author | F02=39, F09=39, F11=15 (all 14 exact) | F02, F09 (NO flip) | No | Baseline |
| 2 | Step 1: Segment-min RK4 5m IDW2 (6h horizon) | You / Box valid | F02=39, F09=38, F11=15 (2st dis=5.6%) | F02, F09 (NO flip) | No | Inside band |
| 3 | Step 1: Euler 10m / 5m & Petterssen 10m / 5m IDW2 | Box valid | F02=39–40, F09=34–38, F11=15–16 | F02, F09 (NO flip) | No | Inside band |
| 4 | Step 1: Spatial wind interpolators (IDW p=1,3; Barnes 6/12km; nearest; 4-mast mean) | Box valid / Choice | F02=38–39, F09=37–39, F11=15–16 | F02, F09 (NO flip) | No | Inside band |
| 5 | Step 1: `TELEM_DROP` handling (drop missing mast vs circular `(ws,wd)` interp) | Box valid / Missing | F02=39, F09=37–38, F11=14–15 | F02, F09 (NO flip) | No | Inside band |
| 6 | Step 1: Horizon (2h, 3h, 6h, 12h), capture radius (1.5/2.0km), excl turnaround | Choice point | F02=39, F09=37–39, F11=15 | F02, F09 (NO flip) | No | Inside band |
| 7 | Step 1: **Strongest rival** — Forward-trajectory inverse dispersion (lags 1–24) | Box valid / Rival | F02=38, F09=39, F11=15 (2st dis=8.5%, TA=0%) | F02, F09 (NO flip) | No | Inside band |
| 8 | Step 1: Multi-station anchor (first arrival / min-dist vs peak-concentration) | Choice point | F02=38, F09=35–36, F11=14–15 | F02, F09 (NO flip) | No | Pinned (counsel email: peak-conc); also inside band |
| 9 | Step 1: No episode dedup (all 294 arrivals) / Keep `CAL_SPAN` (239 eps) | Choice / Anomaly | All 294: F02=62, F09=62, F11=19; +CAL: 39/39/16 | F02, F09 (NO flip) | All 294 leaves band | Pinned (`viesr_enforcement_counsel_thread_2026.eml`: each unique `corridor_episode_id` counts once; exclude `CAL_SPAN`) |
| 10 | Step 1: Lag-0 straight-line upwind cone / `-30m` wind / Nearest station | Box wrong / Notes | Lag-0: F02=14, F09=11, F11=35; Near: 14/20/40 | **FLIPS** (drops F02/F09, flags F11/F06) | Yes | Refuted by data identities: 2-station crossing error 5.83 km vs 0.48 km, 2-station origin disagreement 95.8% / 83.1% vs 8.5%, turnaround conflicts 4.04% vs 0.00% (counsel email: offline units generate zero releases) |
| 11 | Step 2: Author baseline (36×36 endpt Linear PF8 D8) | Author | F04=29.04%, F10=25.33%, F06=5.04% (14/14 exact) | F04, F10 (NO flip) | No | Baseline |
| 12 | Step 2: Grid phase & resolution (36×36 center; 50×50, 72×72, 100×100; Table 3 bounds) | Box valid / Choice | F04=27.78–29.61%, F10=23.57–26.01%, F06=3.70–5.86% | F04, F10 (NO flip) | No | Inside band |
| 13 | Step 2: Terrain interpolators (Clough-Tocher cubic, Thin-Plate RBF, IDW2) | Box valid | F04=28.30–29.04%, F10=24.59–25.33%, F06=5.33–5.93% | F04, F10 (NO flip) | No | Inside band |
| 14 | Step 2: **Strongest rival** — Direct Delaunay TIN (PF + steepest descent on raw LiDAR) | Box valid / Rival | F04=31.67%, F10=26.21%, F06=4.52% (RMSE 4.1%) | F04, F10 (NO flip) | No | Inside band |
| 15 | Step 2: Conditioning & routing (PF4+D4, PF4+D8, Planchon-Darboux, boundary-seeded, invert-burned, Quinn MFD p=1, Holmgren MFD p=4) | Box valid / Choice | F04=28.67–29.04%, F10=25.33–25.66%, F06=5.04–5.15% | F04, F10 (NO flip) | No | Inside band |
| 16 | Step 2: Mismatched PF8 + D4 routing (diagonal spill paths unreachable by D4) | Choice point | F04=24.89%, F10=19.11%, F06=17.78% (RMSE 9.2%) | **FLIPS** (flags F05/F06) | Yes | Standard hydrological error (topology mismatch strands flow at artificial pits; refuted by 9.2% vs 3.9% sump mass-balance RMSE) |
| 17 | Step 2: Whole-parcel scope (including `ADMIN_COURTYARD`, `ACCESS_ROAD`, `PARKING_APR`) / Storm-sump ratio proxy | Box wrong / Scope | Whole: F04=33.49%, F10=31.02%, F06=15.43%; Proxy: F06=15.05% | **FLIPS** (flags 13 of 14 facilities) | Yes | Pinned (`VIESR-2026-M19` & Bogaert email: Gate 2 strictly over `PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`; sumps collect whole parcel) |
| 18 | Step 2: Euclidean Voronoi / Planar-detrended nearest-drain / Unconditioned D8 | Box wrong / Notes | Vor: 11.85/11.85/38.81%; Uncond: 12.59/16.15/29.04% | **FLIPS** (clears F04/F10, flags F06) | Yes | Refuted by 34-storm sump mass-balance conservation: 20.4% / 20.1% / 18.8% RMSE vs 3.9% |
| 19 | Step 3: Author baseline (MLTS `a=0.65`, `c_alpha`, 97.5% rw + `c_rw`, `seed=0`) | Author | F01=23.02%, F07=19.00%, F13=4.85% | F01, F07 (NO flip) | No | Baseline |
| 20 | Step 3: Random seeds (`seed = 1, 7, 42, 99`) | Reproducibility | F01=23.02%, F07=19.00–19.38%, F13=4.85–4.98% | F01, F07 (NO flip) | No | Seed-stable inside band |
| 21 | Step 3: MLTS `alpha = 0.55, 0.70, 0.75`, non-reweighted, reweight-unscaled (`rw_c=False`) | Box valid / Choice | F01=22.78–23.02%, F07=18.75–19.50%, F13=4.73–5.10% | F01, F07 (NO flip) | No | Inside band |
| 22 | Step 3: **Strongest rival A** — Joint `(Z, Y)` Fast-MCD (`sf=0.65` & default) | Box valid / Rival | F01=23.02%, F07=19.12%, F13=5.10–5.34% | F01, F07 (NO flip) | No | Inside band |
| 23 | Step 3: **Strongest rival B** — Non-reweighted & reweighted 50%-bdp Lopuhaa Tukey-Biweight S-regression | Box valid / Rival | Non-rw: 21.92/18.00/4.73%; RW: 22.90/19.12/5.10% | F01, F07 (NO flip) | No | Inside band (Pass 2 fix verified!) |
| 24 | Step 3: **Strongest rival C** — Kudraszow-Maronna Multivariate MM-regression (85%–95% eff, `c1=5.43–6.53`, fixed S-scatter) | Box valid / Rival | Non-rw: 21.92/18.00/4.61–4.73%; RW: 22.90/19.12/5.10% | F01, F07 (NO flip) | No | Inside band (Pass 2 fix verified!) |
| 25 | Step 3: Finite-sample Hotelling F cutoff & Quadratic load sensitivity `(load-65)^2` | Box valid / Ceiling | Hotelling: 23.02/19.25/4.98%; Quad: 23.14/19.50/5.10% | F01, F07 (NO flip) | No | Inside band |
| 26 | Step 3: Shift temperature window (forward, centered, backward 8h) & IDW2 facility temp | Box valid / Window | Fwd/Ctr/Bwd: F01=22.90–23.02%, F07=19.00–19.50%, F13=4.85–5.58%; IDW2: exact | F01, F07 (NO flip) | No | Inside band |
| 27 | Step 3: Including `CAL_SPAN` and `MAINT_TURNAROUND` shifts | Anomaly / Pop | F01=24.04%, F07=20.10%, F13=6.00% | F01, F07 (NO flip) | Leaves band | Pinned (`VIESR-2026-M19`, Goossens email, Table 4: exclude `CAL_SPAN`/`MAINT_TURNAROUND`) |
| 28 | Step 3: OLS + classical Mahalanobis / OLS + Fast-MCD / Coord Tukey-IRLS + Fast-MCD | Box wrong / Notes | OLS: 1.34/1.38/2.67%; OLS+MCD: 1.58/3.75%; IRLS+MCD: 2.07–2.19/9.25% | **FLIPS** (misses F01 and F07) | Yes | Refuted by standard robust multivariate masking theory + low-load clean-inlier core discrepancy (`0.44–0.46` vs `0.06–0.07`) |
| 29 | Step 3: Unconditional Fast-MCD / Joint 2-component GMM | Box wrong / Notes | Uncond MCD: F13=22.33–23.30%; GMM: F13=23.67% | **FLIPS** (falsely flags F13) | Yes | Pinned (`VIESR-2026-M19`: Gate 3 conditioned on `steam_load_pct` and `ambient_temp_c`) + low-load discrepancy (`0.95–0.97` vs `0.06–0.07`) |

---

## Gates A–E, Prompt Replay, Margin, Reproducibility & Data Anomalies

- **Gate A (Solution correctness)**: **PASS on all committed answers, supplementary metrics, bands, and Combine margins**; one sub-step diagnostic formula/figure mismatch in Step 2 (`3.9% / 20.4% / 20.1% / 18.8%` vs `3.5% / 15.7% / 15.5% / 14.6%`) flagged as `FIX_NOW` under Rule 3.
- **Gate B (Every decisive fact & vocabulary in shipped inputs)**: **PASS** — Every statutory cap (`Cap1 = 26`, `FAC-11 = 24`; `Cap2 = 15.0%`; `Cap3 = 10.0%`), chi-square boundary (`15.086`), Article 42 logical-OR inclusive `>=` rule, QA exclusion code, and every distinctive phrase in `Final recommendation` (all 14 facility names, "Mandatory Continuous Containment Order", "acute perimeter vapor", "active chemical-handling yard", "off-regime", "CEMS") is verified present in the shipped inputs.
- **Gate C (Uniquely forced & margin robustness)**: **PASS** — Wide margins across every defensible variant:
  - Gate 1: Breachers `FAC-02` (`38–40`) and `FAC-09` (`34–40`) exceed Cap1 (`26`) by `>= +8` episodes; highest cleared `FAC-11` (`14–16` vs Cap1 `24`) clears by `>= 8` episodes.
  - Gate 2: Breachers `FAC-04` (`27.78%–31.67%`) and `FAC-10` (`23.57%–26.21%`) exceed `15.0%` by `>= +8.57 pp`; highest cleared `FAC-13` (`7.54%`) and control `FAC-06` (`3.70%–5.93%`) clear by `>= 7.46 pp`.
  - Gate 3: Breachers `FAC-01` (`21.92%–23.14%`) and `FAC-07` (`18.00%–19.50%`) exceed `10.0%` by `>= +8.00 pp`; highest cleared `FAC-11` (`5.03%`) and control `FAC-13` (`4.61%–5.58%`) clear by `>= 4.42 pp`.
- **Gate D (Analytical difficulty, no semantic fork / no planted requester objective)**: **PASS**.
- **Gate E (Unambiguous prompt on decision, open on method)**: **PASS** — Literal prompt-instruction replay across all three sentences matches the author's population (`FAC-01`..`FAC-14`), deliverables (`CSV`, `HTML`, `XLSX`), and units verbatim.
- **Reproducibility (seeds)**: **PASS** — Step 3 states `seed 0`, and reruns at `seed = 1, 7, 42, 99` keep every figure inside its band and preserve the exact 6-facility roster.
- **Data anomalies**: **PASS** — All QA flags (`16 CAL_SPAN` ambient, `1,825 TELEM_DROP` met, `12 AUDIT_HOLD` sump, `96 CAL_SPAN + 56 MAINT_TURNAROUND` CEMS) are explicitly governed by `VIESR-2026-M19`, the counsel email thread, and Register Table 4; zero duplicates, zero peak-concentration ties, zero `zone_class` vs `chem_zone_m` mismatches, zero `facility_operations_daily_2026.tsv` vs valid CEMS shift mismatches, and zero midnight-bleed rainfall ambiguity (`2026-06-10` rain ends cleanly before `2026-06-11`).

---

## Fix

- **Where**: `solution` (`dr_task2/submission.md`) ONLY. (`prompt`: **none**; `input_files`: **none**.)
- **Exact required change (`FIX_NOW`, answer-block only)**:
  1. In `dr_task2/submission.md` **Independent step 2** (items 2 and 3) and **Alternative Answers / Paths** (Tempting wrong approaches item 1), update the four storm-sump relative RMSE figures computed under the printed formula `sqrt(mean((pred - obs)^2)) / mean(obs)` on the 476 valid storm inflows from `3.5%`, `15.7%`, `15.5%`, and `14.6%` to the exact recomputed values on the final `target.zip`: **`3.9%`** (`3.86%`) for conditioned PF8 D8, **`20.4%`** (`20.42%`) for Euclidean Voronoi, **`20.1%`** (`20.13%`) for planar-detrended nearest-drain, and **`18.8%`** (`18.80%`) for unconditioned steepest-descent D8 with origin nearest-drain puddle fallback. (Alternatively, if reporting per-storm retention-fraction RMSE `sqrt(mean((pred_frac - obs_frac)^2)) / mean(obs_frac)` instead of raw volume RMSE, state that exact formula and its matching figures: `3.5%` PF8 vs `18.1%` Voronoi and `16.5%` unconditioned D8.)
  2. *(Recommended companion wording polish in the same `submission.md` edit)*: In **Independent step 3** item 2 and **Alternative Answers / Paths** item 1, align the clean-inlier low-load core consistency figures with the exact stated low-load trim rule (e.g., 14-facility mean under `chi2(0.99)`/MLTS low-load background-anomaly trimming: `0.06–0.07` high-breakdown joint regression vs `0.44–0.46` OLS, `0.45–0.46` coordinate-wise IRLS classical cov / `0.46` key-3 IRLS+MCD, and `0.95–0.97` unconditional MCD), and clarify that "unscaled MLTS" in Valid route 3 means omitting the 97.5% reweighting consistency factor (`23.02% / 19.38% / 4.98%`).
