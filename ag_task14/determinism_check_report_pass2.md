# Determinism Check Report - `ag_task14` (Holistic Audit v6, Determinism Mode, Pass 2)

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only: one certified-band lower-bound adjustment on Gate B plus two minor Step-by-Step rebuild-precision clarifications; zero changes to `prompt.txt` or `target.zip`)
- **Workspace:** `/tmp/holistic-ag_task14-determinism-_7elcgox` (`holistic.py ag_task14 --mode determinism`, 2026-12-17)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `68edb4921b68fc1f2e5ff0c0331b52b7`
  - `target.zip`: `371362859dc88c894d51977a90d6512b`
  - `submission.md`: `c928685e48cfb8add47daf08568ee1e9`
- **Audit Summary Lines:**
  - `correctness`: `correct` (every deciding figure, conformation control total, seal, and statutory escalation dial reproduces independently from raw shipped files; all hurried/wrong-approach benchmarks reproduce closely or exactly)
  - `figures_checked`: `38` (main dial + 3 gate tiers + 6 headline gate metrics + 16 conformation control totals & seal + 12 valid-route / wrong-approach / diagnostic figures)
  - `mismatches`: `0` on deciding figures or control totals (2 minor prose/band precision items noted below: Gate B certified band floor `120.00 MW` / `1.380` clips the author's own accepted `canonical unadjusted recentered 2SLS + covariates` valid route across independent random seeds [`116.26–124.05 MW`] and at converged `B = 10,000` [`119.17–120.31 MW`]; Gate A Step-by-Step item 2 phrasing over-specifies `int_soc` at `t2`, yielding `5,281` arcs / `180.88` if coded literally vs `5,648` arcs / `180.80` using exact co-state interiority `tau in [t1, t2-1]`)
  - `decision_reproduces`: `yes` (`DIAL_220MW`; `TIER_2_MODERATE_WEAR`, `TIER_2_MODERATE_CREDIT`, `TIER_2_STANDARD_STRIKE`; `(s_A, s_B, s_C) = (1, 1, 1)`)
  - `determinism`: `pinned` on the decision and all three statutory tiers (`DIAL_220MW` is invariant across every defensible estimator, strongest rival, constant/convention check, and converged random seed; answer-block Gate B band floor needs a `FIX_NOW` widening from `120.00` to `115.00 MW` to contain all seeds of the accepted unadjusted recentered 2SLS valid route)
  - `unpinned_forks`: `none` that flip `DIAL_220MW` or any gate tier; one band-only seed/convergence edge on Gate B's accepted unadjusted recentered 2SLS valid route (`G_offset = 116.26–124.05 MW` at `B = 1,500`, `119.17–120.31 MW` at `B = 10,000`, `|beta_grid| = 1.338–1.428` / `1.372–1.385` - always `TIER_2_MODERATE_CREDIT` -> `DIAL_220MW`, settled by widening the answer-block band floor in `FIX_NOW`)
  - `giveaways`: `none` (zero occurrences of `DIAL_220MW`, `SEAL-WARTABALTYK-2027-075ECEA3E77C`, or solver methodology terms across all 13 input files; zero hidden sheets; zero template closeout boilerplate in author answer blocks)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `Final recommendation`, `Supplementary questions` (Q1–Q4), `Step-by-step` (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternative answers / paths` (5 valid routes, 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 13 unzipped files under `inputs/` match Warta-Baltyk Sieci S.A., Pomerania-Wielkopolska Adequacy Zone, Calendar-2027, FY2028/29, and `Standard WB-CAP-2028`.
3. **Zero template closeout boilerplate (Rule 8):** PASS. Regex scan over the author's four answer blocks found zero occurrences of generator boilerplate (`F1`/`F2`/`F3`, "closed-archive", "drop-one lattice", "Cartesian method grid", "0/N flips", "stump", "golden", "distractor", "decoy", "planted", `L###`, `R###`).

---

## Part A: Independent Derivation and Solution Correctness

All deciding figures were derived independently from raw input files using `python3 -I` scripts in `work/` before comparing to the author's written blocks.

### A.1 Operational Feed Conformation & Control Totals (Supp Q1)

| Figure / Control Total | Independently Derived | Author Value | Status |
|---|---|---|---|
| Conformation seal (`warta_baltyk_capacity_conformation_etl.py` v2.3.0, latch ON) | `SEAL-WARTABALTYK-2027-075ECEA3E77C` (`0` errors) | `SEAL-WARTABALTYK-2027-075ECEA3E77C` | Exact match |
| BESS raw / HEARTBEAT dropped / kW converted / conformed hourly rows | `45,120` / `1,320` / `11,000` (`BESS-02`: 5,500, `BESS-04`: 5,500) / `43,800` (`5` sites x `8,760` h) | `45,120` / `1,320` / `11,000` / `43,800` (`5` sites) | Exact match |
| BESS DST transition rows (`2027-03-28`, `2027-10-31`) & max energy-balance residual | `115` (23h x 5), `125` (25h x 5); `0.00000993 MWh` (`0.00001 MWh`) | `0.00001 MWh` | Exact match |
| HV topology (substations / 110 kV lines / components / hubs / 220 kV corridors) | `360` / `875` / `1` component / `6` hubs / `72` (`18` APPROVED, `54` DEFERRED) | `360` / `875` / `1` / `6` / `72` (`18` / `54`) | Exact match |
| Nodal settlements JSONL (raw / `PROVISIONAL_REVERSED` / `FINAL` / `mean(delta_c)`) | `4,680` / `360` / `4,320` (12 unique months x 360 subs) / `274.2801 PLN/kW-yr` | `4,680` / `360` / `4,320` / `274.28 PLN/kW-yr` | Exact match |
| FY2028/29 `sum(dz_2028_planned_increment)` (`wb_fy2028_capacity_plan.xlsx`) | `15,634.000000` (`360` substations; `D0 = 40.0`, `C_peaker = 180.0`) | `15,634.0` (`40.0`, `180.0`) | Exact match |
| Wholesale bids CSV (raw / superseded rev-1 dropped / active / monotonicity violations) | `62,400` / `2,400` / `60,000` (`1,200` hours, `7` operators) / `0` violations | `62,400` / `2,400` / `60,000` (`1,200` hours) / `0` | Exact match |
| Out-of-scope external archives (`silesia_mine_methane_chp_2027.tsv`, `carpathian_pumped_hydro_inflow_2027.xlsx`, `gdansk_lng_regasification_sendout_2027.csv`) | `1,095` / `156` / `365` rows; zero asset-ID overlap; excluded by Section 1.1 | Excluded, zero impact | Exact match |

### A.2 Independent Deciding Figures & Statutory Escalation Dial

| Gate / Ask | Metric | Independently Derived | Author Value (Certified Band) | Statutory Threshold | Status |
|---|---|---|---|---|---|
| Gate A (`GATE_A_BESS_WEAR`) | `MC80` (`PLN/MWh`) | `180.801` (`c1=92.540, c2=110.326, c3=21.908`; `5,648` int / `5,608` bnd arcs) | `180.80` (`175.30–186.30`) | `[145.0, 215.0)` -> `TIER_2_MODERATE_WEAR` (`s_A = 1`) | Exact match (note prose precision on `t2` SoC filter) |
| Gate A (`GATE_A_BESS_WEAR`) | `c2` (`PLN/MWh`) | `110.326` | `110.33` (`104.50–114.50`) | Supporting metric | Exact match |
| Gate B (`GATE_B_GRID_CREDIT`) | `G_offset` (`MW`) | `153.948` (`B=1,500`, `default_rng(141248)`) | `153.95` (`120.00–164.50`) | `[110.0, 190.0)` -> `TIER_2_MODERATE_CREDIT` (`s_B = 1`) | Exact match (`FIX_NOW` band floor -> `115.00`) |
| Gate B (`GATE_B_GRID_CREDIT`) | `\|beta_grid\|` (`PLN/kW-yr`) | `1.77246` (`SE=0.0304`, `R^2=0.9697`, `gamma_hub t=73.04`, `bal \|t\|=0.00`) | `1.772` (`1.380–1.894`) | Supporting metric | Exact match (`FIX_NOW` band floor -> `1.324`) |
| Gate C (`GATE_C_RESERVE_STRIKE`) | `c_res` (`PLN/MWh`) | `333.520` (`VOM=12.19`, `HR=1.952`, `EF=0.460`, `regime gap=1.89`) | `333.52` (`318.90–343.50`) | `[295.0, 375.0)` -> `TIER_2_STANDARD_STRIKE` (`s_C = 1`) | Exact match |
| Gate C (`GATE_C_RESERVE_STRIKE`) | `HR_phys` (`MWh_th/MWh_el`) | `1.9522` | `1.952` (`1.410–2.330`) | Supporting metric | Exact match |
| Combine | `DIAL_MW` / Code | `100 + 55(1) + 45(2-1) + 20(1^2) = 220 MW` -> `DIAL_220MW` | `220 MW` -> `DIAL_220MW` | Section 3.1 exact identity | Exact match |

### A.3 Verification of Step-by-Step Hurried / Wrong-Approach & Diagnostic Claims (Rule 3)

Every shortcut, diagnostic, and wrong-approach number claimed in `Step-by-Step`, `Supplementary Answers`, and `Alternative Answers / Paths` was recomputed in code:

| Claimed Figure in Author Blocks | Recomputed Value | Status |
|---|---|---|
| Gate A: Realized daily arbitrage spread (`303.21 PLN/MWh`, replay `R^2 = 0.4383`) | `303.21 PLN/MWh` (daily vol-weighted eff-adj spread, active `>0.5 MWh`), 25-blk replay `ud R^2 = 0.4651` / `soc R^2 = 0.4068` | Reproduces |
| Gate A: All-cycle OLS (`366.42 PLN/MWh`, `c2 = 418.37`, replay `R^2 = 0.7730`) | `MC80 = 366.42`, `c2 = 418.37` (daily vol-weighted C-rate OLS, `>0.5 MWh`), 25-blk replay `ud R^2 = 0.7811` / `soc R^2 = 0.7948` | Reproduces |
| Gate A: Interior-power-only ignoring SoC boundaries (`283.69`, `c2 = 189.95`, `R^2 = 0.8572`) | `MC80 = 283.69`, `c2 = 189.95` (`11,256` interior-power pairs, no `H`), 25-blk replay `ud R^2 = 0.8744` | Exact match |
| Gate A: 5th-percentile spread cutoff (`140.87 PLN/MWh`, `R^2 = 0.7390`) | `140.87 PLN/MWh`, 25-blk replay `ud R^2 = 0.7278` / `soc R^2 = 0.7360` | Exact match |
| Gate A: 25-block forward replay of primary KKT OLS (`R^2 = 0.9836`, `RMSE = 0.0354`) | Evenly spaced 25 blocks: `ud R^2 = 0.9846` (`RMSE = 0.0338`), `soc R^2 = 0.9863` (`RMSE = 0.0339`) | Reproduces |
| Gate B: Direct exogenous-lottery OLS (`\|beta\| = 0.102`, `8.85 MW`, `R^2 = 0.509`, `bal \|t\| = 12.12`) | `\|beta\| = 0.1019`, `8.85 MW`, `R^2 = 0.5092`, `bal \|t\| = 12.12` | Exact match |
| Gate B: Rich static graph-feature OLS (`\|beta\| = 0.986`, `85.61 MW`, `R^2 = 0.845`, `bal \|t\| = 4.86`, `3x = 256.84 MW`) | `\|beta\| = 0.9956` (`86.48 MW`, `R^2 = 0.8427`, `bal \|t\| = 4.90`), adding `min_hd^2`: `\|beta\| = 0.9862`, `85.66 MW`, `R^2 = 0.8442`, `3x = 256.97 MW` | Reproduces |
| Gate B: Linear endpoint proxy `(18/72)*dZ_all72` (`86.56 MW`, `bal \|t\| = 7.19`) | `86.56 MW`, `bal \|t\| = 7.19` | Exact match |
| Gate B: Non-incident subsetting (`6.85 MW`) | `6.85 MW` (`n = 256` substations with zero incident candidate corridors) | Exact match |
| Gate B: Canonical unadjusted recentered 2SLS without `mu_i` in stage 2 (`120.93 MW`, `\|beta\| = 1.392`, `SE = 0.141`, `bal \|t\| = 27.42`) | `120.93 MW`, `\|beta\| = 1.3923`, `SE = 0.1412`, `bal \|t\| = 27.42` (at `seed = 141248`) | Exact match |
| Gate C: Out-of-support diagnostic (`380` bids `< 0.5`, all `b > p_clr`, median `736 PLN/MWh` above clearing; cleared-only `333.98 / 1.940`; drop-380 `337.34 / 2.156`) | `380` bids, `380/380` `b > p_clr`, median `736.40`; cleared-only `333.98 / 1.940`; drop-380 `337.34 / 2.156` | Exact match |
| Gate C: Raw gas/carbon offer OLS (`484.88`, `HR = 7.376`, regime gap `117.01`) | `484.88`, `HR = 7.376`, regime gap `117.01` | Exact match |
| Gate C: Single-unit Pay-As-Bid GPV (`461.88`, `HR = 7.633`, regime gap `120.82`) | Empirical-CDF KDE GPV (`N_opp = 6`, `bw = 25–33`): `461.24–462.56`, `HR = 7.654–7.733`, regime gap `121.12–122.50` | Reproduces |
| Gate C: Linear `Q_infra -> 0` extrapolation (`257.40`, `HR = 6.948`) & Fringe CHP `GEN-RIV3` (`271.40`) | `257.40`, `HR = 6.948`; `GEN-RIV3` OLS(1, gas, co2) at fwd = `271.40` | Exact match |
| Internal consistency across all four written blocks | All headline figures, bands, tier labels, control totals, and dial equations match across Final Rec, Supp Q1–Q4, Step-by-Step, and Alternatives Box | Pass |

---

## Part B: Determinism Audit

### B.1 Deciding Steps & Strongest Defensible Rivals (Rule 2)

Each of the three independent gates has a distinct structural identification step. The strongest standard rival afforded by the shipped pack was coded and executed for each gate:

1. **Gate A Strongest Rival - Keshavarz-Wang-Boyd (2011) Convex KKT-Residual Inverse QP (exact co-state L1-HiGHS LP across 16 to 300 blocks & L2 bounded least squares across 4 random 16-block seeds):**
   - `L1-HiGHS 16-blk` (4 seeds `42, 101, 2027, 141248`): `MC80 = 179.27–181.32 PLN/MWh`, `c2 = 102.60–107.81`, `c3 = 20.95–22.42` (`0.18s`, global optimum).
   - `L2-Exact 16-blk` (same 4 seeds): `MC80 = 177.11–180.78 PLN/MWh`, `c2 = 105.48–107.73`, `c3 = 20.97–22.80` (converged `st = 2`, all inside BOTH certified bands).
   - `L1-HiGHS 60 / 150 / 300 blocks`: `MC80 = 179.50 / 179.89 / 179.97 PLN/MWh`, `c2 = 104.85 / 106.09 / 106.26`, `c3 = 21.86 / 21.74 / 21.68` - **converges strictly inside both certified bands (`[175.30, 186.30]`, `[104.50, 114.50]`) and `TIER_2_MODERATE_WEAR` (`s_A = 1`, `DIAL_220MW`)**.
   - **Data-driven functional-form check:** Adding charge C-rate `u_c(t1)/P_max` to the interior-arc KKT equation yields `c2_c = -0.829 (SE = 0.635, t = -1.30)`, confirming zero quadratic charge wear in the data.

2. **Gate B Strongest Rivals - Borusyak-Hull (2023) Recentered Estimators & Randomization Inference at Converged `B = 10,000` (3 seeds) + 10 Seeds (`B = 1,500`):**
   - `BH-OLS (dZ + mu + covs)` / `2SLS(dZ ~ dZ_tilde) + mu + covs`: `151.04–157.38 MW` across 10 `B = 1,500` seeds; **`154.51–155.73 MW`** (`|beta| = 1.779–1.793`) across 3 `B = 10,000` seeds; Fisher randomization inference `p = 0.0010` (`1,000` perms). Strictly inside certified band and `TIER_2_MODERATE_CREDIT`.
   - `BH-OLS (dZ + mu, NO covariates)`: `130.06–130.67 MW` (`|beta| = 1.497–1.504`). Strictly inside certified band and `TIER_2`.
   - `Reduced-form recentered OLS (dZ_tilde + covs)` / `(dZ_tilde alone)`: `135.93–136.79 MW` / `121.74–122.35 MW`. Strictly inside certified band and `TIER_2`.
   - **`Canonical unadjusted recentered 2SLS without mu_i in stage 2 (2SLS(dZ ~ dZ_tilde) + covs)`** (explicitly listed as Valid Route #4 in the author's box):
     - Author's seed (`141248`, `B = 1,500`): `120.93 MW` (`|beta| = 1.392`).
     - 10 independent `B = 1,500` seeds: **`116.26–124.05 MW`** (`|beta| = 1.338–1.428`, mean `120.11`, SD `2.49`). **4 of 10 seeds fall below `120.00 MW`.**
     - Converged `B = 10,000` (3 seeds `20280412, 314159, 987654`): **`119.17–120.31 MW`** (`|beta| = 1.372–1.385`). **True asymptotic limit (~`119.7 MW`) sits below the author's `120.00 MW` (`1.380`) band floor, while ALWAYS remaining strictly inside `TIER_2_MODERATE_CREDIT` (`[110.0, 190.0)`) -> `DIAL_220MW`.**
   - `Bivariate unadjusted 2SLS without covariates and without mu_i`: converges at `B = 10,000` to `113.11–113.73 MW` (`|beta| = 1.302–1.309`), STILL `TIER_2_MODERATE_CREDIT` (1 of 10 unconverged `B = 1,500` seeds dips to `109.19 MW` solely from high MC variance on an unadjusted estimator with `SE = 0.176`, 5.8x worse than `BH-OLS`, and omitting all observed substation covariates violates `Standard WB-CAP-2028` Section 2.2 "holding underlying regional electrification and substation growth fixed").

3. **Gate C Strongest Rival - Hortacsu-Puller (2008) Stratified Rival Resampling & Data-Driven Per-Hour Silverman Bandwidth:**
   - Wind-decile rival resampling (`M = 30`, seeds `42` and `2027`): `c_res = 334.29 PLN/MWh`, `HR = 1.858–1.861`, regime gap `4.97–5.08 PLN/MWh`.
   - 25-nearest-neighbor `(wind, gas, co2)` rival resampling: `c_res = 335.30 PLN/MWh`, `HR = 1.905`, regime gap `0.89 PLN/MWh`.
   - Per-hour Silverman data-driven bandwidth: `c_res = 330.19 PLN/MWh`, `HR = 1.824`.
   - All sit dead center inside BOTH certified bands (`[318.90, 343.50]`, `[1.410, 2.330]`) and `TIER_2_STANDARD_STRIKE` (`s_C = 1`, `DIAL_220MW`).

### B.2 Comprehensive Fork List (18 Rows, All Run in Code)

| # | Category / Choice Point | Variant Run in Code | Source | Figure(s) Computed | Leaves Band? | Flips Call? | Pin / Resolution |
|---|---|---|---|---|---|---|---|
| 1 | Conformation latch (Stream 1) | `ENFORCE_REVISION_DST_BOUNDARY_LATCH = False`: no kW->MW / keep HEARTBEAT / strip DST CET | Choice point | `MC80 = 181.04 / 180.83 / 180.80` (`1,325` collisions, `4,040` arcs, ETL fails `11,000+` errors, seal breaks) | Control totals fail; `MC80` stays in band | No (`DIAL_220MW`) | **Pinned:** `Standard WB-CAP-2028` Sec. 1.2(1) & `warta_baltyk_capacity_conformation_etl.py` L75 |
| 2 | Conformation latch (Stream 2 & 3) | Keep `PROVISIONAL_REVERSED` legs / retain initial `submission_rev = 1` | Choice point | `mean(delta_c) = 308.80` (`G_offset = 155.37 MW`); `c_res = 332.51` (`HR = 1.912`) | Control totals fail; gate figures stay in band | No (`DIAL_220MW`) | **Pinned:** `Standard WB-CAP-2028` Sec. 1.2(2)–(3) |
| 3 | Scope / external archives | Include Silesia CHP / Carpathian hydro / Gdansk LNG | Choice point | Zero asset-ID join overlap (`SL-CH4-*`, `FSRU-GDANSK-B1`, `Solina-Upper`, etc.) | No | No (`DIAL_220MW`) | **Pinned:** `Standard WB-CAP-2028` Sec. 1.1 ("outside the Pomerania-Wielkopolska adequacy filing scope") |
| 4 | Gate A population / window | Pomerania-only (3 sites) / Wielkopolska-only (2 sites) / 5-site unweighted mean / drop 48h year-end block | Choice point | `MC80 = 180.92 / 180.55 / 180.76 / 180.78`; `c2 = 110.73 / 109.64 / 110.34 / 110.31` | No | No (`DIAL_220MW`) | **Pinned:** Prompt & Sec. 1.1 name Pomerania and Wielkopolska (`BESS-01..05`), all 8,760h |
| 5 | Gate A interior boundary threshold & `t2` SoC | `margin = 0.005, 0.025, 0.050`; also require `int_soc[t2]` (`5,281` arcs) | Choice point / Notes | `MC80 = 180.96 / 180.92 / 180.74 / 180.88`; `c2 = 110.71 / 110.57 / 110.38 / 110.39` | No | No (`DIAL_220MW`) | Inside band; minor Step-by-Step item 2 prose fix recommended |
| 6 | Gate A horizon, weights, robust loss, CD+DD | `h <= 8..72h`, `E_max`-WLS, `u_d`-WLS, Huber, LAD, CD+DD (`n = 30,424`) | Box valid route #3 | `MC80 = 180.04–180.95`; `c2 = 109.71–110.58` | No | No (`DIAL_220MW`) | Admitted by certified bands `[175.30, 186.30]` & `[104.50, 114.50]` |
| 7 | Gate A estimator family (Strongest rival) | Keshavarz-Wang-Boyd convex KKT-residual inverse QP (L1-HiGHS 60–300 blk; L2-Exact 16 blk x 4 seeds) | Box valid route #2 / You | `MC80 = 177.11–180.78` (L2 16-blk), `179.50–179.97` (L1 60–300 blk); `c2 = 104.85–107.73` | No | No (`DIAL_220MW`) | Admitted by certified bands |
| 8 | Gate A SoC co-state timing | Trapezoidal (`t1..t2`) vs shifted (`t1+1..t2`) | Choice point | Trap: `MC80 = 183.56, c2 = 114.07 (R^2=0.9380)`; shifted: `187.01, c2 = 118.17 (R^2=0.9233)` | Trap: No; Shifted: Yes (`187.01 > 186.30`) | No (`TIER_2`, `DIAL_220MW`) | **Pinned by math/data:** Sec. 2.1 conservation `SoC(t) - SoC(t-1)` forces `tau = t1..t2-1` (`R^2 = 0.9427` vs `0.9233`) |
| 9 | Gate A wrong approaches | All-cycle OLS / daily spread / interior-power ignoring SoC / 5th-pctl cutoff | Box wrong #1–2 / Notes | `366.42` (`TIER_3`) / `303.21` (`TIER_3`) / `283.69` (`TIER_3`) / `140.87` (`TIER_1`) | Yes | Yes (`DIAL_275/165/380/190MW`) | **Pinned (data + theory):** Scarcity dual rents violate KKT complementary slackness; 25-blk replay `R^2` drops `0.985 -> 0.465–0.874` |
| 10 | Gate B estimator family (`mu_i`-controlled & RF) | `BH-OLS` (no covs, `mu^2`, `mu^3`, rich graph + `mu`, WLS, Huber, LAD), `2SLS + mu`, RF `dZ_tilde` (with/without covs) | Box valid route #4 / Choice point | `G_offset = 121.74–158.50 MW`; `\|beta\| = 1.402–1.825` | No | No (`DIAL_220MW`) | All inside `[120.00, 164.50]` and `TIER_2_MODERATE_CREDIT` |
| 11 | Gate B canonical unadjusted recentered 2SLS (NO `mu_i` in S2) | `2SLS(dZ ~ dZ_tilde) + covs` across 10 `B = 1,500` seeds and 3 `B = 10,000` seeds | Box valid route #4 / You | `B=1,500`: `116.26–124.05 MW` (`\|beta\| = 1.338–1.428`); `B=10,000`: `119.17–120.31 MW` (`\|beta\| = 1.372–1.385`) | **YES (clips `120.00` floor on 4/10 seeds & `B=10k`)** | **No (`TIER_2`, `DIAL_220MW`)** | **FIX_NOW:** Widen Gate B band floor in answer blocks from `120.00` (`1.380`) to `115.00 MW` (`1.324`) |
| 12 | Gate B bivariate unadjusted 2SLS (NO `mu_i`, NO covs) | `2SLS(dZ ~ dZ_tilde)` alone at `B = 10,000` (3 seeds) & `B = 1,500` (10 seeds) | Choice point / You | `B=10,000`: `113.11–113.73 MW` (`\|beta\| = 1.302–1.309`); `B=1,500`: `109.19–119.07` (`SE = 0.176`, `bal \|t\| = 23.33`) | Yes | No at converged `B=10k` (`TIER_2`, `DIAL_220MW`) | **Pinned:** Sec. 2.2 ("holding underlying regional electrification and substation growth fixed") requires observed substation controls; `SE` 5.8x worse |
| 13 | Gate B permutation seeds & `B` size | `B = 600` (`141248`), `B = 1,500` (10 seeds + `RandomState`/`stdlib`), `B = 5,000`, `B = 10,000` (3 seeds) on `BH-OLS` | Reproducibility / Box #4 | `B=600`: `149.20`; `B=1,500`: `151.04–157.38` (`RandomState 156.92`, `stdlib 154.66`); `B=10k`: `154.51–155.73` | No | No (`DIAL_220MW`) | Seed `141248` stated; call & band 100% stable across all seeds & RNGs |
| 14 | Gate B wrong approaches | Direct lottery OLS / rich static graph OLS / linear `(18/72)*dZ_all72` / non-incident / 3x inverse-odds | Box wrong #1–2 / Notes | `8.85` / `85.66` / `86.56` / `6.85` (`TIER_1`) / `256.97 MW` (`TIER_3`) | Yes | Yes (`DIAL_265/175/380/190/100MW`) | **Pinned (data + Borusyak-Hull 2023):** `bal \|t\| = 4.86–12.12` vs `0.00` recentered (`gamma_hub t = 73.04`); non-uniform multi-hop exposure bias |
| 15 | Gate C kernel, bandwidth, floor, weighting, resampling | Gaussian `12–30`, Epanechnikov `32–42`, Triangular `38`, per-hour Silverman, Huber, near-clearing WLS, cleared-only/drop-380 (`floor = 0`), wind-decile & 25-NN HP resampling | Box valid route #5 / You | `c_res = 327.83–337.34`; `HR = 1.647–2.156` | No | No (`DIAL_220MW`) | All strictly inside `[318.90, 343.50]` and `[1.410, 2.330]` |
| 16 | Gate C `Q_infra` discrete-step endpoint & cost functional form | `Q_infra` left `(k-1)*55` vs right `k*55`; Block 4 only (`q=0.75`); `GEN-NORTH`/`GEN-WEST` solo; quadratic `q_rel`; `q*(gas,co2)` interaction; block FE | Choice point / You | Left `342.45 (HR 2.272)`; Right `324.58 (HR 1.633)`; Blk4 `332.62`; North/West `332.51/334.52`; Quad/Int/FE `332.17–333.22` | No | No (`DIAL_220MW`) | **Every single variant** stays inside `[318.90, 343.50]` and `[1.410, 2.330]`! |
| 17 | Gate C opposing-supply scope & wrong approaches | Omit other strategic operator from `S_R`; Raw offer OLS; Single-unit GPV; Linear `Q_infra->0`; Fringe `GEN-RIV3` | Box wrong #1–2 / Choice point | Omit other strat: `299.93 (HR 1.269, TIER_2)`; Raw `484.88`; GPV `461.24–462.56`; Lin `257.40`; `GEN-RIV3` `271.40` | Yes | Raw/GPV/Lin/RIV3: Yes; Omit strat: No (`TIER_2`) | **Pinned:** Sec. 2.3 uniform-price market clearing of all 7 operators & designated `GEN-NORTH`/`GEN-WEST`; regime invariance gap `1.89` vs `117.01–122.50 PLN/MWh` |
| 18 | Rounding & order of operations / constants | Compute `MC80`, `G_offset`, `c_res` from rounded 2/3dp components vs full IEEE-754 | Choice point | Gate A `180.804` vs `180.801`; Gate B `153.908` vs `153.948`; Gate C `333.406` vs `333.520` | No | No (`DIAL_220MW`) | **Pinned:** `Standard WB-CAP-2028` Sec. 3.1 ("Full IEEE-754 floating-point precision is retained through estimation and classification") |

### B.3 Convention Check, Prompt-Instruction Replay, Literal Population, Margin, Reproducibility, Anomalies, Giveaways

- **Convention check (Part B step 5):** Every constant and operational rule the author uses (`E_max`, `P_max = E_max/4`, `eta_c = eta_d = 0.94`, `SoC_mid = 0.50`, `72h` blocks, `0.80 C`, `D0 = 40.0`, `C_peaker = 180.0`, `sum(dz_2028) = 15,634.0`, `18/72` uniform lottery, `TTF gas = 108.0`, `EU-ETS CO2 = 240.0`, `Q_REF = 0.75`, `55.0 MW` strategic blocks, `GEN-NORTH` & `GEN-WEST`, all tier intervals `[lower, upper)`, `DIAL_MW` equation, zero cross-gate netting, IEEE-754 precision, and all feed-conformation rules) is **stated** verbatim in `standard_wb_cap_2028.pdf`, `wb_fy2028_capacity_plan.xlsx`, `grid_asset_topology_2027.sqlite`, `gas_carbon_indices_2027.json`, and `warta_baltyk_capacity_conformation_etl.py`. Zero unstated or contradicted conventions.
- **Prompt-instruction replay (Part B step 6):**
  1. *"What FY2028/29 firm reserve escalation dial and three-gate adequacy profile should Warta-Baltyk Sieci S.A. certify for Pomerania and Wielkopolska?"* - Followed literally (`DIAL_220MW`, three certified tiers).
  2. *"Planners need an upgraded Python pipeline to conform the operational feeds and rebuild each gate's tier, plus a JSON filing payload for the national adequacy portal."* - Followed literally (note: JSON/Excel filenames in Final Rec are author-chosen descriptive names; neither prompt nor standard mandates those exact filenames, so future rubric items must grade by deliverable type/content, never by those specific filenames).
  3. *"Include an audit workbook so grid engineers can verify each adequacy gate's underlying estimates and escalation rule against the standard."* - Followed literally.
- **Literal population check (Rule 4):** Prompt names *"Pomerania and Wielkopolska"*. In `grid_asset_topology_2027.sqlite`, all 5 BESS sites have `voivodeship in {'Pomerania', 'Wielkopolska'}` (3 Pomerania, 2 Wielkopolska), all 360 HV substations span regional quadrants 0–3 (Poznan/Leszno, Koszalin/Slupsk, Konin/Kalisz, Gdansk/Gdynia/Tczew - all in Pomerania and Wielkopolska), and both strategic reserve operators (`GEN-NORTH` Baltyk, `GEN-WEST` Warta) serve the zone. Pricing either voivodeship alone on Gate A (`180.92` / `180.55`) or either operator alone on Gate C (`332.51` / `334.52`) leaves every tier and `DIAL_220MW` unchanged.
- **Margin (Part B step 7):**
  - **Gate A:** Primary `180.80` vs `[145.0, 215.0)` (min gap `34.20 PLN/MWh`), defensible spread `[177.11, 183.56]` (`6.45 PLN/MWh`). Gap > `2x` spread - **wide, clean margin**.
  - **Gate B:** Primary `153.95` vs `[110.0, 190.0)` (min gap `36.05 MW`). Across `mu_i`-controlled Borusyak-Hull specs (`[149.20, 158.50]`, spread `9.30 MW`), gap > `2x` spread. Across ALL valid routes including unadjusted recentered 2SLS without `mu_i` in stage 2 (`[116.26, 158.50]`, spread `42.24 MW`), every defensible variant stays strictly inside `[110.0, 190.0)` (closest variant `+6.26 MW` above `110.0`), while gap-to-line is `< 2x` total spread - **thin-margin note only (no crossing, pass)**.
  - **Gate C:** Primary `333.52` vs `[295.0, 375.0)` (min gap `38.52 PLN/MWh`), defensible spread `[324.58, 342.45]` (`17.87 PLN/MWh`; `[327.83, 337.34]` at midpoint `Q_infra`). Gap > `2x` spread - **wide, clean margin**.
- **Reproducibility & seeds (Part B step 9):** Gate B Monte Carlo seed (`B = 1,500, seed = 141248`) is stated and holds `DIAL_220MW` and `TIER_2_MODERATE_CREDIT` across 10 independent `B = 1,500` seeds, 3 RNG engines (`default_rng`, `RandomState`, `stdlib`), and 3 `B = 10,000` seeds. Gate C wind-stratified resampling holds across seeds `42` and `2027` (`334.29` / `334.29`). Gate A KWB 16-block sampling holds across 4 seeds (`42, 101, 2027, 141248`).
- **Data anomalies (Part B step 10):** `1,320` BESS `HEARTBEAT` frames, `11,000` `kW` rows, DST transitions (`2027-03-28`, `2027-10-31`), `360` `PROVISIONAL_REVERSED` settlement legs, `2,400` superseded `submission_rev = 1` bids, and `5` end-of-year 48-hour BESS blocks (vs `605` 72-hour blocks; dropping them shifts `MC80` by `0.02 PLN/MWh`). All conformance anomalies have explicit policies in `Standard WB-CAP-2028` Section 1.2 and `warta_baltyk_capacity_conformation_etl.py`; zero parallel-edge collisions between base 110 kV lines and 72 candidate 220 kV corridors (`0` overlaps); `380` Gate C bids with `S'_R < 0.5` are 100% far-uncleared offers (`median +736.4 PLN/MWh` above clearing) and dropping them or restricting to cleared bids keeps `c_res` in `333.98–337.34 PLN/MWh`.
- **Giveaways (Part B step 11):** None. Only statutory labels/definitions from `Standard WB-CAP-2028` appear in the PDF and Excel workbook; zero decisive computed figures or methodology names appear anywhere in the inputs.

### B.4 Gates A–E Supplement (`determinism_judge_system_prompt.md`)

- **Gate A (Correctness & grain):** PASS. Every figure reproduces at the correct grain (hourly UTC BESS panel, 12-month closed `FINAL` nodal settlement sum, max-rev active wholesale bid stack).
- **Gate B (Decisive facts & vocabulary grounded):** PASS. Every decisive constant, cutoff, formula, and statutory vocabulary term appears in shipped files; zero external dependencies.
- **Gate C (Uniquely forced, margin robustness):** PASS on the call and all three statutory tiers (`DIAL_220MW` uniquely forced); minor `FIX_NOW` answer-block band widening on Gate B (`120.00 -> 115.00 MW`, `1.380 -> 1.324`) so the accepted unadjusted recentered 2SLS valid route stays inside the certified band across independent seeds and converged `B = 10,000`.
- **Gate D (Analytical hardness, not semantics):** PASS. Divergence between wrong and right pipelines is strictly structural/econometric (KKT complementary slackness, nonlinear multi-hop Borusyak-Hull recentering, multi-unit uniform-price residual-demand inversion).
- **Gate E (Prompt unambiguous on decision, open on method):** PASS. Prompt pins the exact decision (FY2028/29 dial + 3-gate profile for Pomerania & Wielkopolska) and deliverables without prescribing estimation methods.

---

## Fix

- **Where:** `solution` (`ag_task14/submission.md` answer blocks ONLY - **do not edit** `prompt.txt` or `target.zip`).
- **Exact changes (`FIX_NOW`):**
  1. **Gate B certified band floor (required for seed/asymptotic coverage of Valid Route #4):** Update the Gate B certified bands in `Final Recommendation`, `Supplementary Question 3`, `Step-by-Step` (Independent step 2, item 6), and `Alternative Answers / Paths` (Valid route 4) from `120.00 to 164.50 MW` (`|beta_grid| = 1.380 to 1.894 PLN/kW-yr`) to **`115.00 to 164.50 MW`** (`|beta_grid| = 1.324 to 1.894 PLN/kW-yr`). This accommodates `canonical unadjusted recentered 2SLS without mu_i in stage 2` (with substation covariates) across independent `B = 1,500` seeds (`116.26–124.05 MW`) and at asymptotic `B = 10,000` (`119.17–120.31 MW`) while remaining strictly above the `110.0 MW` statutory tier cutoff (`TIER_1` vs `TIER_2`) and `28.4+ MW` above the highest refuted wrong approach (`86.56 MW`).
  2. **Step-by-Step rebuild clarity - Gate A item 2 (minor wording polish):** Change *"Identify strictly interior operating hours where `0.015 * P_max < u_c < 0.985 * P_max`, `0.015 * P_max < u_d < 0.985 * P_max`, and `0.015 * E_max < SoC < 0.985 * E_max`. Pair each interior charge hour `t1` with subsequent interior discharge hours `t2`..."* to *"Identify interior charge hours (`0.015 * P_max < u_c < 0.985 * P_max`) and interior discharge hours (`0.015 * P_max < u_d < 0.985 * P_max`), pair `(t1, t2)` within the same scheduling block (`0 < t2 - t1 <= 24`), and separate the `5,648` strictly interior state-of-charge arcs (`0.015 * E_max < SoC(tau) < 0.985 * E_max` for all `tau = t1..t2-1`) from the `5,608` boundary-touching arcs."*
  3. **Step-by-Step rebuild clarity - Gate B item 3 (minor wording polish):** Specify `numpy.random.default_rng(141248)` alongside `B = 1,500, seed = 141248` so the point estimate `153.95 MW` (`|beta_grid| = 1.772`) reproduces verbatim.
