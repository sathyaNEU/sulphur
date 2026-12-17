# Holistic Audit v6 - Determinism Check Report (`ag_task14`)

- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, plus Gates A–E house supplement)
- **Workspace:** `/tmp/holistic-ag_task14-determinism-2ma2z1_3`
- **Manifest MD5s:**
  - `prompt.txt`: `68edb4921b68fc1f2e5ff0c0331b52b7`
  - `target.zip`: `88cde4c0fcdf691fb79fcafacfe49632`
  - `submission.md`: `edce350bf1fa249ee05c4081dc9e179e`
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`)

---

## Audit Summary Lines

- **correctness:** `pass_with_minor_mismatches` - Every primary deciding figure and control total reproduces from the raw input files to reported precision (`DIAL_220MW`, `SEAL-WARTABALTYK-2027-075ECEA3E77C`, `MC80 = 180.80`, `c2 = 110.33`, `G_offset = 153.95`, `|beta_grid| = 1.772`, `c_res = 333.52`, `HR_phys = 1.952`). Four answer-block-only defects require `FIX_NOW`: (1) an internal arithmetic typo in Step-by-Step Step 1 (`179.75 to 181.55 PLN/MWh, spread 1.05 PLN/MWh`, whereas `181.55 - 179.75 = 1.80 PLN/MWh`); (2) Gate A `MC80` (`[-0.83%, +0.66%]`) and Gate C `c_res` (`[-2.40%, +1.79%]`) certified bands are narrower than the v6 `±3%` modelled-figure floor and exclude converged valid rivals run in code; (3) Gate B Route #4 cites `Borusyak-Hull recentered 2SLS` and `B = 600 to 1,500` as spanning `151.93 to 162.00 MW` (band `149.40 to 164.50 MW`), whereas `B = 600, seed = 141248` gives `149.20 MW`, covariate-subset CF-OLS reaches `130.06–149.19 MW`, and canonical Borusyak-Hull (2023) Eq. (1) recentered 2SLS without `mu_i` in stage 2 yields `120.93 MW` (all still certifying `TIER_2_MODERATE_CREDIT` and `DIAL_220MW`); and (4) Step-by-Step Step 3 introduces an unfiled `slope_floor = 0.5` without explaining that all `380` bids below `0.5` are far-uncleared out-of-support offers (`b > p_clr`, median `+736 PLN/MWh` above clearing) whose exclusion yields `333.98–337.34 PLN/MWh` without any arbitrary floor.
- **figures_checked:** `42` (all control totals, primary gate estimates, tier indices, escalation dial, valid routes, wrong approaches, and hurried figures)
- **mismatches:**
  1. `Step-by-Step Step 1` line 4: states `179.75 to 181.55 PLN/MWh, spread 1.05 PLN/MWh`; exact spread is `1.80 PLN/MWh` (and for Route #3 `179.75 to 181.07` it is `1.32 PLN/MWh`).
  2. `Gate A KWB valid route & MC80 band`: converged active-set KWB inverse QP (`L-BFGS-B`, `ftol=1e-13`) on 16/32/60 blocks gives `MC80 = 176.62 to 180.26 PLN/MWh` (`c2 = 104.77 to 108.00`), partially below author's stated KWB range (`180.28 to 181.55`) and overly narrow `MC80` band (`179.30 to 182.00`, `< ±1%`).
  3. `Gate B 2SLS / B=600 / covariate subsets & band`: `BH OLS (B=600, seed=141248)` gives `149.20 MW` (`|beta| = 1.718`), below band floor `149.40 MW` (`1.720`); canonical Borusyak-Hull recentered 2SLS (without `mu_i` in stage 2) gives `120.93 MW` (`|beta| = 1.392`, `SE = 0.141`, `bal|t| = 27.42`) and covariate-free CF-OLS gives `130.06 MW` (`147.37 MW` dropping region, `149.19 MW` dropping `220 kV`), all below `149.40 MW` while still certifying `TIER_2_MODERATE_CREDIT`.
  4. `Gate C c_res band`: `325.50 to 339.50 PLN/MWh` (`[-2.40%, +1.79%]`) is tighter than `±3%` (`323.51 to 343.53`) and excludes discrete step left/right endpoints (`342.45`, `HR = 2.272`; `324.58`, `HR = 1.633`), `Gaussian bw = 10` (`321.69`), and unfloored in-support `b <= max_r5` (`318.94`, `HR = 1.414`).
  5. `Minor hurried-figure documentation gaps`: Gate B rich static graph-feature OLS (`85.61 MW, R^2 = 0.845, bal|t| = 4.86`) and Gate C regime-shift gap (`1.89` vs `117.01` and `120.82 PLN/MWh`) reproduce cleanly in direction, tier, and magnitude across standard feature/cutoff sets (`50.37–100.22 MW`, `bal|t| = 3.54–10.66`; Block 4 normal-vs-outage shift `-1.56`/`+0.87` HP vs `+112.35`/`+121.51` Raw and `+111.50`/`+123.42` GPV), though the exact subset/cutoff definitions are not named in Step-by-Step.
- **decision_reproduces:** `yes` - `DIAL_220MW` (`220 MW`), `(s_A = 1, s_B = 1, s_C = 1)` = `(TIER_2_MODERATE_WEAR, TIER_2_MODERATE_CREDIT, TIER_2_STANDARD_STRIKE)`.
- **determinism:** `pinned` (zero defensible forks flip the main recommendation or any gate tier; graded-figure band excursions are answer-block-only `FIX_NOW` edits).
- **unpinned_forks:** `none` at the decision/tier level; graded-figure band excursions settled by `FIX_NOW` in `submission.md`:
  - Gate A converged KWB 16-block (`176.62–180.26 PLN/MWh`, `TIER_2_MODERATE_WEAR`, `DIAL_220MW`) - leaves `179.30–182.00` band, call unchanged.
  - Gate B canonical BH 2SLS without `mu_i` in stage 2 (`120.93 MW`, `|beta| = 1.392`, `TIER_2_MODERATE_CREDIT`, `DIAL_220MW`), BH RF-OLS (`136.52 MW`), covariate-subset CF-OLS (`130.06–149.19 MW`), and `BH OLS (B=600, seed=141248)` (`149.20 MW`, `|beta| = 1.718`) - leave `149.40–164.50 MW` band, call unchanged.
  - Gate C left/right step-quantity endpoints (`342.45` / `324.58 PLN/MWh`, `HR = 2.272 / 1.633`, `TIER_2_STANDARD_STRIKE`, `DIAL_220MW`), `Gaussian bw = 10` (`321.69`), and unfloored `b <= max_r5` (`318.94`, `HR = 1.414`) - leave `325.50–339.50 PLN/MWh` band, call unchanged.
- **giveaways:** `none` (all 13 files scanned across raw text, unzipped XLSX XML, PDF text/metadata, SQLite tables, and `warta_baltyk_capacity_conformation_etl.py` v2.3.0; ETL only conforms feeds and prints descriptive totals, never computing gates or dial).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, all four supplementary answers, labelled Independent steps 1–3 + Combine, and Alternative answers / paths are populated with computed values.
2. **Inputs belong to this task:** PASS. All 13 input files match Warta-Baltyk Sieci S.A., Pomerania-Wielkopolska Adequacy Zone, Calendar-2027 / FY2028/29 (`Standard WB-CAP-2028`), with zero cross-file discrepancies between SQLite, `wb_fy2028_capacity_plan.xlsx`, `gas_carbon_indices_2027.json`, `regional_calendar_2027.csv`, and `standard_wb_cap_2028.pdf`. The three external archives (`silesia_mine_methane_chp_2027.tsv`, `carpathian_pumped_hydro_inflow_2027.xlsx`, `gdansk_lng_regasification_sendout_2027.csv`) share zero asset IDs with Warta-Baltyk's registered assets and are explicitly excluded by `Standard WB-CAP-2028` Section 1.1.
3. **Zero template closeout (Rule 8):** PASS. No internal generator boilerplate (`F1`/`F2`/`F3` closed-archive checklists, "drop-one lattice", "Cartesian method grid", "0/N flips") appears anywhere in `submission.md`.
4. **Vocabulary grounding (Gate B):** PASS. Every distinctive regulatory, metric, tier, operator, and pipeline term in Final Recommendation appears verbatim in the shipped input files (the two new output filenames are requested by type in the prompt).

---

## Part A: Independent Derivation and Correctness Reconciliation

All figures were independently derived from raw `inputs/` files via `python3 -I` scripts in `work/` before comparing with `submission.md`.

### 1. Operational Feed Conformation (SQ1)

| Control Metric | Independent Derivation | Author Value | Status |
|---|---|---|---|
| Conformation seal (`latch=True`) | `SEAL-WARTABALTYK-2027-075ECEA3E77C` | `SEAL-WARTABALTYK-2027-075ECEA3E77C` | Match |
| BESS raw / `HEARTBEAT` / `kW->MW` / conformed | `45,120` / `1,320` / `11,000` / `43,800` | `45,120` / `1,320` / `11,000` / `43,800` | Match |
| BESS max energy-balance residual | `0.00001 MWh` (BESS-04; `0.0` others) | `0.00001 MWh` | Match |
| Nodal raw / `PROVISIONAL_REVERSED` / `FINAL` | `4,680` / `360` / `4,320` (`360 x 12`) | `4,680` / `360` / `4,320` | Match |
| Closed mean `delta_c` (`FINAL` legs) | `274.2801 PLN/kW-yr` | `274.28 PLN/kW-yr` | Match |
| Topology: substations / 110kV lines / hubs / 220kV corridors | `360` / `875` (1 comp.) / `6` / `72` (`18` appr., `54` def.) | `360` / `875` / `6` / `72` (`18`, `54`) | Match |
| `sum(dz_2028)` (Excel rows vs param) | `15,634.00000002` (`15,634.0`) | `15,634.0` | Match |
| Wholesale bids raw / dropped rev / active / hours / mono viol. | `62,400` / `2,400` / `60,000` / `1,200` / `0` | `62,400` / `2,400` / `60,000` / `1,200` / `0` | Match |
| Latch disabled (`latch=False`) diagnostics | Seal `...014747AE1588`; BESS `43,795` rows (max res `13,285.41 MWh`); nodal mean `309.715`; wholesale `330` mono violations | Active latch required | Confirmed |

### 2. Primary Gate Estimates & Escalation Dial (SQ2–SQ4, Steps 1–3, Combine)

| Deciding Figure | Independent Derivation | Author Value (Band) | Status |
|---|---|---|---|
| **Gate A** Interior / boundary arcs (`tol=0.015, h<=24`) | `5,648` / `5,608` | `5,648` / `5,608` | Match |
| **Gate A** `c1` / `c2` / `c3` (KKT OLS) | `92.5396` / `110.3262` / `21.9077` | `92.54` / `110.33` (`105.10–114.50`) / `21.91` | Match |
| **Gate A** `MC80` (`c1 + 0.80*c2`) | `180.8005 PLN/MWh` | `180.80 PLN/MWh` (`179.30–182.00`) | Match (band too tight) |
| **Gate A** Tier & index (`[145.0, 215.0)`) | `TIER_2_MODERATE_WEAR` (`s_A = 1`) | `TIER_2_MODERATE_WEAR` (`s_A = 1`) | Match |
| **Gate B** `|beta_grid|` (BH CF-OLS `seed=141248, B=1500`) | `1.7725 PLN/kW-yr` (`SE = 0.0304`, `R^2 = 0.9697`, `gamma_hub t = 73.04`, `bal|t| = 0.00`) | `1.772` (`1.720–1.894`), `R^2 = 0.9697`, `t = 73.04`, `bal|t| = 0.00` | Match (band excludes 2SLS/`B=600`) |
| **Gate B** `G_offset` (`|beta|*15634/180`) | `153.95 MW` | `153.95 MW` (`149.40–164.50`) | Match (band excludes 2SLS/`B=600`) |
| **Gate B** Tier & index (`[110.0, 190.0)`) | `TIER_2_MODERATE_CREDIT` (`s_B = 1`) | `TIER_2_MODERATE_CREDIT` (`s_B = 1`) | Match |
| **Gate C** `HR_phys` / `EF` / `VOM` (HP Gauss `bw=18, floor=0.5`) | `1.9522` / `0.4603` / `12.1931` | `1.952` (`1.528–2.242`) / `0.460` / `12.19` | Match |
| **Gate C** `c_res` (`12.1931 + 1.9522*108 + 0.4603*240`) | `333.5180 PLN/MWh` | `333.52 PLN/MWh` (`325.50–339.50`) | Match (band too tight) |
| **Gate C** Tier & index (`[295.0, 375.0)`) | `TIER_2_STANDARD_STRIKE` (`s_C = 1`) | `TIER_2_STANDARD_STRIKE` (`s_C = 1`) | Match |
| **Combine** Escalation Dial (`100 + 55*1 + 45*1 + 20*1^2`) | `220 MW` -> **`DIAL_220MW`** | `220 MW` -> **`DIAL_220MW`** | Match |

### 3. Recomputing Every Claimed Hurried Figure & Wrong Approach

- **Gate A hurried figures:**
  - Daily realized arbitrage spread (`min_e > 0.50 MWh`, `n=1,740`): `303.21 PLN/MWh` (author: `303.21`), 25-block forward QP replay `dis_R2 = 0.4651` (author: `0.4383`) - **reproduces**.
  - 5th-percentile daily spread cutoff (`min_e > 0.50 MWh`): `140.87 PLN/MWh` (author: `140.87`), replay `dis_R2 = 0.7290` (author: `0.7390`) - **reproduces**.
  - Daily all-cycle OLS (`sw ~ 1 + rd_w`, `min_e > 0.50 MWh`): `MC80 = 366.42 PLN/MWh`, `c2 = 418.37 PLN/MWh` (author: `366.42`, `418.37`), replay `dis_R2 = 0.7808` (author: `0.7730`) - **reproduces**.
  - Interior-power-only slicing ignoring SoC boundaries (`h<=24`, no `c3`): `MC80 = 283.69 PLN/MWh`, `c2 = 189.95 PLN/MWh` (author: `283.69`, `189.95`), replay `dis_R2 = 0.8744` (author: `0.8572`) - **reproduces**.
  - Primary KKT 25-block forward QP replay: `dis_R2 = 0.9846 (RMSE = 0.0339)` vs author's `0.9836 (RMSE = 0.0354)` (minor 25-block sample index difference) - **reproduces**.
  - **Mismatch:** Step-by-Step line 101 writes `(179.75 to 181.55 PLN/MWh, spread 1.05 PLN/MWh)`; arithmetic spread is `1.80 PLN/MWh` (`181.55 - 179.75`).
- **Gate B hurried figures:**
  - Direct exogenous-lottery OLS (with covariates, no `mu_i`): `|beta| = 0.1019`, `G_offset = 8.85 MW`, `R^2 = 0.5092`, `bal|t| = 12.12` (author: `0.102`, `8.85 MW`, `0.509`, `12.12`) - **exact match**.
  - Linear endpoint interpolation `(18/72)*dZ_all72`: `G_offset = 86.56 MW`, `bal|t| = 7.19` (author: `86.56 MW`, `7.19`) - **exact match**.
  - Non-incident substation subset (`cand_inc == 0`, `n=256`): `G_offset = 6.85 MW` (author: `6.85 MW`) - **exact match**.
  - Rich static graph-feature OLS: tested 7 static graph feature combinations (`Z0`, `dZ_all72`, 6 hub distances, degree, candidate incidence, 2-hop incidence, coordinates, quadratics) -> `G_offset = 50.37 to 100.22 MW`, `R^2 = 0.584 to 0.897`, `bal|t| = 3.54 to 10.66`, all squarely in `TIER_1_LOW_CREDIT (< 110 MW)` (exact subset giving `85.61 MW, R^2 = 0.845, bal|t| = 4.86` is unspecified; `3 * 85.61 = 256.83` reproduces `256.84 MW` 3x inverse-odds rescaling).
- **Gate C hurried figures:**
  - Raw gas/carbon offer OLS: `c_res = 484.88 PLN/MWh`, `HR = 7.376` (author: `484.88`, `7.376`) - **exact match**.
  - Linear inframarginal-MW extrapolation (`Q_infra = 0`): `c_res = 257.40 PLN/MWh`, `HR = 6.948` (author: `257.40`, `6.948`) - **exact match**.
  - Fringe CHP substitution (`GEN-RIV3` OLS without `dq`): `c_res = 271.40 PLN/MWh` (author: `271.40`) - **exact match**.
  - Single-unit Pay-As-Bid GPV (`N = 7`, `surv / (6 * pdf)`, `bw = 25`): `c_res = 461.59 PLN/MWh`, `HR = 7.643` (`bw = 30`: `461.45, HR = 7.631`; author: `461.88, HR = 7.633`) - **reproduces**.
  - Regime invariance shift (high-baseload/low-wind vs sister-outage/high-wind): `strat_base_mw` exhibits an exact bimodal sister-unit outage regime (`bm = 95 MW` for `3,360` bids vs `bm >= 200.5 MW` for `8,640` bids). On focal Block 4 (`normal` vs `outage`), HP shifts by `-1.56` (dummy) / `+0.87 PLN/MWh` (sep-fwd) vs Raw `+112.35` / `+121.51` and GPV `+111.50` / `+123.42` (author: `1.89` vs `117.01` and `120.82`; slight cutoff/definition sensitivity, exact contrast reproduces).

---

## Part B: Determinism Audit & Code-Run Fork List

### 1. Strongest Defensible Rival on Each Gate

| Gate | Strongest Defensible Rival (Not the Author's Primary Method) | Derived Value | Leaves Author Band? | Flips Call? | Verdict |
|---|---|---|---|---|---|
| **Gate A** | Converged active-set **Keshavarz-Wang-Boyd (KWB)** convex KKT-residual bounded-LS inverse QP (`L-BFGS-B`, `ftol=1e-13`, 16 / 32 / 60 blocks) | `MC80 = 176.62–180.26 PLN/MWh` (`c2 = 104.77–108.00`; 60-block: `180.00, c2 = 106.31`) | Yes (16-block lower tail `< 179.30`) | **No** (`TIER_2_MODERATE_WEAR`, `DIAL_220MW`) | `FIX_NOW`: widen `MC80` band to `>= ±3%` (`175.30–186.30`) |
| **Gate B** | Canonical **Borusyak-Hull (2023) Eq. (1) recentered 2SLS** (`IV = dZ_obs - mu_i`, controlling for `X_cov`, without `mu_i` in stage 2) & **Exact Randomization Inference** | 2SLS: `G_offset = 120.93 MW` (`|beta| = 1.392`, `SE = 0.141`, `bal|t| = 27.42`); Split-sample 2SLS (`mu_A` ctrl): `151.97 MW`; Exact RI rejects `110` & `190 MW` at `p = 0.0000` | Yes (`120.93 < 149.40`) | **No** (`TIER_2_MODERATE_CREDIT`, `DIAL_220MW`) | `FIX_NOW`: widen Gate B band & clarify Route #4 2SLS specification |
| **Gate C** | **Ex-ante Hortaçsu-Puller wind-stratified rival resampling** (5 wind bins, evaluated on **cleared bids `b <= p_clr` with ZERO arbitrary slope floor**, plus 3 random bootstrap seeds) | Exact pooled: `c_res = 336.35 PLN/MWh`, `HR = 2.104` (`min S'_R = 1.067`); 3 bootstrap seeds: `335.75, 336.55, 336.18` | **No** (inside `325.50–339.50` and `1.528–2.242`) | **No** (`TIER_2_STANDARD_STRIKE`, `DIAL_220MW`) | Passes cleanly; confirms `slope_floor = 0.5` is non-load-bearing |

### 2. Code-Run Fork List (22 Fork Groups / 38+ Runs)

| # | Category / Fork | Source | Derived Figure & Tier | Leaves Band? | Flips Call? | Pin / Resolution |
|---|---|---|---|---|---|---|
| 1 | Conformation: disable boundary latch (`latch=False`) | Choice point / SQ1 | Seal `...014747AE1588`; BESS res `13,285 MWh` (`MC80 = 181.06`, `n=4,040`), Nodal `delta_c = 309.72` (`G_off = 154.95`), Bids `330` mono viol. (`c_res = 332.51`) | No (seal fails) | No | **Stated & Forced:** `Standard WB-CAP-2028` §1.2 & `etl.py` L75; disabling breaks energy conservation (`13,285 MWh`) and bid monotonicity (`330` viol.) |
| 2 | Population: Pomerania vs Wielkopolska / individual BESS sites (`BESS-01..05`) | Literal pop. / choice point | `BESS-01..05`: `MC80 = 182.35, 180.63, 181.33, 179.71, 179.78` (all Tier 2); 3 external archives have 0 shared IDs | No (fleet pooled) | No | **Stated:** `Standard WB-CAP-2028` §1.1 defines pooled 5-site Pomerania-Wielkopolska fleet & excludes external facilities |
| 3 | Gate A: interior tolerance constant `tol in {0.005, 0.01, 0.02, 0.05}` | Choice point / constant | `MC80 = 180.96, 180.72, 180.81, 180.74`; `c2 = 110.71, 110.24, 110.45, 110.38` (Tier 2) | No | No | Invariant (`< 0.25 PLN/MWh` spread) |
| 4 | Gate A: arc horizon `h <= {8, 12, 16, 36, 48, 72}` & arc families (`CD+DD`, `CD+DD+CC`, `CD+DC`) | Box valid #3 / choice point | `MC80 = 180.04` to `180.95`; `c2 = 109.71` to `110.42` (`DC` alone: `180.21`) (Tier 2) | No | No | All inside band (`179.30–182.00`) |
| 5 | Gate A: weights (`E_max`, `1/dt`) & robust losses (`Huber`, `LAD`) | Box valid #3 / choice point | `MC80 = 180.75, 180.36, 180.90, 180.64`; `c2 = 110.31, 109.98, 110.39, 109.73` (Tier 2) | No | No | All inside band |
| 6 | Gate A: add symmetric charge C-rate term `c2_c` | Choice point (fitted form) | `c2_c = -0.721 (SE = 0.615, t = -1.17)`, `MC80_d = 181.11` (`CC`-only `c2_c = -0.84`) (Tier 2) | No | No | **Forced by data:** charge C-rate slope statistically zero (`t = -1.17`) |
| 7 | Gate A: omit SoC holding cost `c3` (`c3 = 0`) | Choice point (fitted form) | `MC80 = 224.11`, `c2 = 138.24` (`TIER_3_HIGH_WEAR`, flips to `DIAL_275MW`) | Yes | **YES** (refuted) | **Stated & Forced:** `Standard WB-CAP-2028` §2.1 explicitly names `"underlying cycling and state-of-charge degradation costs"`; data gives `c3 = 21.91 (t = 228.70)`, KKT `R^2` collapses `0.9427 -> 0.4118`, replay `dis_R2` drops `0.9846 -> 0.9323` (`RMSE` doubles `0.0339 -> 0.0710`) |
| 8 | Gate A: converged active-set KWB inverse QP (16 / 32 / 60 blocks) | Box valid #2 / strongest rival | `MC80 = 176.62–180.26`, `c2 = 104.77–108.00` (Tier 2) | **Yes** (`< 179.30` on 16-blk) | No | **`FIX_NOW`:** widen `MC80` band to `175.30–186.30` (`±3%` floor) & `c2` to `104.50–114.50` |
| 9 | Gate A: hurried/wrong approaches (daily spread / 5th-pct / all-cycle OLS / int-power-only) | Box wrong #1–2 / notes | `303.21` (Tier 3), `140.87` (Tier 1), `366.42` (Tier 3), `283.69` (Tier 3); all-cycle CD w/ `c3`: `273.27` (Tier 3) | Yes | Yes (refuted) | **Forced by data:** forward 25-block optimal-dispatch QP replay `dis_R2` collapses from `0.9846` to `0.4651 / 0.7290 / 0.7808 / 0.8744` |
| 10 | Gate B: random-permutation seeds & `B in {600, 1500, 5000}` & RNG engine (`default_rng`, `RandomState`, `python random`) | Box valid #4 / seed check | `B=1500` (13 seeds/RNGs): `151.04–158.61 MW`; `B=5000`: `155.45 MW`; `B=600` (11 seeds): `149.20–159.42 MW` (all Tier 2) | **Yes** (`149.20 < 149.40` at `B=600`) | No | **`FIX_NOW`:** widen Gate B band lower bound below `149.20 MW` (call never flips across 25+ seeds) |
| 11 | Gate B: canonical BH (2023) Eq. (1) recentered 2SLS (no `mu_i` in stage 2), RF-OLS, split-sample 2SLS, 2SLS+graph | Box valid #4 / strongest rival | 2SLS (`X_cov`): `120.93 MW` (`SE=0.141`, `bal|t|=27.42`); 2SLS (no cov): `113.12 MW`; RF-OLS: `136.52 MW`; split-sample 2SLS: `151.97 MW`; 2SLS+graph: `149.57 MW` (all Tier 2) | **Yes** (`120.93`, `136.52 < 149.40`) | No | **`FIX_NOW`:** widen Gate B band (`120.00–164.50 MW`) and clarify Route #4 2SLS wording; zero tier flips |
| 12 | Gate B: covariate subsets (drop `reg`, drop `v220`, no covs, add `x,y`/`Z0`/`rich graph`/`log(load)`) | Choice point (controls) | No covs: `130.06` (`R^2=0.432`); drop `reg`: `147.37`; drop `v220`: `149.19`; `ALL+graph`: `155.52`; `log(load)`: `156.36` (all Tier 2) | **Yes** (`130.06–149.19 < 149.40`) | No | **`FIX_NOW`:** covered by widened Gate B band (`120.00–164.50 MW`); `Standard WB-CAP-2028` §2.2 pins holding substation growth fixed |
| 13 | Gate B: WLS (`init_load`, `dz_2028`), polynomial `mu_i` (deg 2, 3), Huber, exact LAD | Box valid #4 / choice point | `151.93, 150.75, 153.94, 153.67, 155.19, 158.38 MW` (all Tier 2) | No | No | All inside band |
| 14 | Gate B: exact `sum(dz_2028)` rounding (`15634.00000002` vs `15634.0`) & constants `D0=40`, `C_peaker=180` | Constant / rounding | Difference `< 1e-9 MW`; `D0` and `C_peaker` filed in both PDF §2.2 and Excel `PARAM:*` | No | No | **Stated:** exact constants in two shipped documents |
| 15 | Gate B: wrong approaches (lottery OLS, rich static graph OLS, linear interp `(18/72)*dZ_all72`, non-incident subset, 3x inverse-odds) | Box wrong #1–2 / notes | `8.85`, `50.37–100.22`, `86.56`, `6.85` (Tier 1); `256.84` (Tier 3) | Yes | Yes (refuted) | **Forced by data & field standard (Borusyak & Hull 2023):** severe residual expected-exposure imbalance (`bal|t| = 3.54–12.12` vs `0.00`), nonlinear multi-hop confounding (`gamma_hub t = 73.04`) |
| 16 | Gate C: kernel family & bandwidth (`Gauss 10..30`, `Epan 32..42`, `Tri 38`, `Biweight 45`, `FD +/-50`, `Adaptive k-NN k=8`) | Box valid #5 / choice point | `bw=12..30` & all other kernels: `327.83–338.24` (`HR = 1.647–2.149`); `Gauss bw=10`: `321.69` (`HR = 1.373`) (all Tier 2) | Only `bw=10` (`< 325.50`) | No | **`FIX_NOW`:** widen `c_res` band to `>= ±3%` (`323.50–343.50`, or `318.90–343.50` to cover `bw=10`) |
| 17 | Gate C: ex-ante wind-stratified rival resampling (4/5/8/10 bins + 3 random bootstrap seeds, cleared bids, NO floor) | Box valid #5 / strongest rival / seed check | Pooled (4–10 bins, `floor=0.5`): `334.16–334.46`; Cleared NO floor exact: `336.35` (`HR = 2.104`, `min S'_R = 1.067`); 3 seeds: `335.75, 336.55, 336.18` (all Tier 2) | No | No | All inside band; zero seed sensitivity |
| 18 | Gate C: unfiled constant `slope_floor = 0.5` vs NO-floor handling of `380` uncleared out-of-support bids (`b > p_clr`, `366/380 > max_r5`) | Unfiled constant / boundary class | Cleared `b<=p_clr`: `333.98` (`HR=1.940`); `|b-P|<=100/150`: `336.86/335.86`; `DROP S'_R<0.5/1.0/2.0`: `337.34/337.33/338.66`; `c_hat>0`: `337.11`; `TRIM 5%`: `333.71`; `LAD no-floor`: `333.55`; `b<=max_r5 no-floor`: `318.94` (`HR=1.414`). Clipping all `12k` at `floor=0.25/0.10` yields unphysical `HR = -1.34 / -10.87`, `c_res = 271.91 / 91.95` (outage shift `-48.4`); `floor=0.80/1.00` gives `357.40/365.75` (Tier 2, outage shift `+17.9/+24.5`) | Only `b<=max_r5` (`318.94`) & `DROP<2.0` (`HR=2.323`) | No (all valid non-floor specs stay Tier 2) | **Forced by data & standard practice (Hortaçsu & Puller 2008):** all `380` bids with `S'_R<0.5` are far-uncleared out-of-support offers (`min b-p_clr = +173`, `med = +736`). Clipping them at `0.10–0.25` yields negative physical heat rates (`-1.34` to `-10.87`). **`FIX_NOW`:** note this in Step-by-Step |
| 19 | Gate C: step-quantity convention (`Q_infra` midpoint vs left `(k-1)*55` vs right `k*55` vs omitting `strat_base_mw`) | Choice point (unit/order) | Midpoint: `333.52` (`HR=1.952`); Left: `342.45` (`HR=2.272`, Tier 2); Right: `324.58` (`HR=1.633`, Tier 2); No `strat_base_mw`: `419.54` (Tier 3, refuted) | **Yes** (Left `342.45`, Right `324.58`) | No (for Left/Right) | **`FIX_NOW`:** widening `c_res` band to `±3%` (`323.50–343.50`) and `HR` to `1.410–2.330` admits both Left and Right. Omitting `strat_base_mw` is explicitly ruled out by `Standard WB-CAP-2028` §2.3 |
| 20 | Gate C: opposing supply scope (`all 6 opponents` vs `5 non-strategic rivals only`) | Choice point (comparison units) | `rivals5_only`: `c_res = 299.93`, `HR = 1.269` (still Tier 2!) | Yes | No | **Stated & field standard:** `Standard WB-CAP-2028` §2.3 ("all seven registered operators... settle at a single hourly uniform marginal clearing price") - each strategic firm faces residual demand net of all 6 opposing operators |
| 21 | Gate C: fitted form & portfolio scope (`Block 4 only q_rel=0.75`, `firm FE + quad q_rel`, `GEN-NORTH` vs `GEN-WEST`, Huber/LAD/near-clearing WLS) | Choice point / weights | Block 4 only: `332.62` (`HR=1.748`); FE+quad: `333.22`; `GEN-NORTH`: `332.51`; `GEN-WEST`: `334.52`; Huber/LAD/WLS: `334.72–337.59` (all Tier 2) | No | No | All inside band |
| 22 | Gate C: wrong approaches (raw offer OLS, single-unit Pay-As-Bid GPV, linear `Q_infra` extrapolation, fringe CHP `GEN-RIV3`) | Box wrong #1–2 / notes | `484.88` (`HR=7.376`, Tier 3), `461.59` (`HR=7.643`, Tier 3), `257.40` (`HR=6.948`, Tier 1), `271.40` (Tier 1) | Yes | Yes (refuted) | **Forced by data & standard:** raw/GPV fail regime invariance (`+112` to `+123` shift across sister outages vs `~1–2 PLN/MWh` HP); linear extrapolation gives unphysical `HR = 6.948`; `Standard WB-CAP-2028` §2.3 pins Gate C to `GEN-NORTH` + `GEN-WEST`, excluding `GEN-RIV3` |

### 3. Prompt-Instruction Replay & Literal Population Check (Rule 4 & Part B Step 6)

- **Sentence 1:** *"What FY2028/29 firm reserve escalation dial and three-gate adequacy profile should Warta-Baltyk Sieci S.A. certify for Pomerania and Wielkopolska?"*
  - Literal solver action: Apply `Standard WB-CAP-2028` to the Pomerania-Wielkopolska Adequacy Zone (5 BESS units, 360 substations + 875 base lines + 6 hubs + 72 candidate corridors, 2 designated strategic thermal reserve operators + 5 rivals; excluding external Silesia/Carpathian/Gdansk-LNG archives) to certify `DIAL_220MW` and `(TIER_2_MODERATE_WEAR, TIER_2_MODERATE_CREDIT, TIER_2_STANDARD_STRIKE)`. Author's answer follows literally.
- **Sentence 2:** *"Planners need an upgraded Python pipeline to conform the operational feeds and rebuild each gate's tier, plus a JSON filing payload for the national adequacy portal."*
  - Literal solver action: Upgrade shipped `warta_baltyk_capacity_conformation_etl.py` (v2.3.0 -> v3.0.0) keeping active conformation latch and adding gate estimation/tier/dial logic, and emit a JSON regulatory payload per `Standard WB-CAP-2028` §3.2. Author's answer follows literally.
- **Sentence 3:** *"Include an audit workbook so grid engineers can verify each adequacy gate's underlying estimates and escalation rule against the standard."*
  - Literal solver action: Deliver an engineering audit `.xlsx` workbook with formula-linked gate tier classifications, escalation dial, conformation totals, and supporting estimation schedules per §3.2. Author's answer follows literally.

### 4. Margin, Reproducibility, and Data Anomalies

- **Margins (Part B Step 7):**
  - Gate A: primary `180.80` vs `[145.0, 215.0)` - margins `35.80 / 34.20 PLN/MWh`; defensible spread (`176.62–181.55`) = `4.93 PLN/MWh` (margin > `6x` spread). **PASS.**
  - Gate B: primary `153.95` vs `[110.0, 190.0)` - margins `43.95 / 36.05 MW`; efficient control-function spread (`149.20–159.42`) = `10.22 MW` (margin > `3.5x` spread); even including canonical unadjusted 2SLS (`120.93`, `113.12`), zero variants cross `110.0` or `190.0`, and exact RI rejects both thresholds at `p = 0.0000`. **PASS.**
  - Gate C: primary `333.52` vs `[295.0, 375.0)` - margins `38.52 / 41.48 PLN/MWh`; defensible spread across all kernels/resampling/no-floor/left-right (`318.94–342.45`) = `23.51 PLN/MWh` (every variant > `23.9 PLN/MWh` from both cutoffs). **PASS.**
- **Reproducibility (Part B Step 9):**
  - Gate B states `seed = 141248` (`B = 1,500`). Re-run across 13 seeds/RNG engines at `B = 1,500` (`151.04–158.61 MW`), 11 seeds at `B = 600` (`149.20–159.42 MW`), and `B = 5,000` (`155.45 MW`) - call holds `TIER_2_MODERATE_CREDIT` / `DIAL_220MW` in 100% of seeds.
  - Gate C primary estimator is deterministic; random bootstrap wind-stratified rival resampling tested across 3 seeds (`141248, 202801, 999999`) yields `335.75, 336.55, 336.18 PLN/MWh` - call holds in 100% of seeds.
- **Data Anomalies (Part B Step 10):**
  - BESS `HEARTBEAT` frames (`1,320`), `kW` units (`11,000` DISPATCH rows), CET/CEST DST transitions (`2027-03-28`, `2027-10-31`), final 48-hour block (`scada_block_id = 122`, energy-neutral to `0.5*E_max`), nodal `PROVISIONAL_REVERSED` legs (`360`), European semicolon/comma decimals and `submission_rev = 2` supersessions (`2,400`, zero timestamp conflicts), and 3 external archives: every single anomaly has an explicit policy in `Standard WB-CAP-2028` §1.1–1.2 and `warta_baltyk_capacity_conformation_etl.py` v2.3.0.
  - Gate C `380` uncleared out-of-support bids (`b > p_clr`, `S'_R(b) < 0.5`): resolved cleanly by standard in-support/cleared-bid Hortaçsu-Puller practice without moving the call.

### 5. House Supplement: Gates A–E Summary

- **Gate A (Correct given shipped files):** PASS WITH MINOR MISMATCHES (all primary figures exact; 1 spread typo in Step-by-Step + narrow/understated route bands in `submission.md`).
- **Gate B (Every decisive fact present in inputs):** PASS (zero external dependencies, zero missing data, zero vocabulary gaps).
- **Gate C (Uniquely forced, no defensible alternative flips call):** PASS (zero defensible forks flip `DIAL_220MW` or any gate tier; graded-figure band excursions fixed in `submission.md`).
- **Gate D (Analytical difficulty, not semantic ambiguity):** PASS (all three gates separate thorough structural estimation from hurried pipelines via verifiable data identities/diagnostics, never wording ambiguity).
- **Gate E (Unambiguous prompt on decision, method left open):** PASS (single committed recommendation and unambiguous deliverable types; method left open).

---

## Fix

- **Where:** `solution` (`ag_task14/submission.md` only; **prompt:** `none`; **input_files:** `none`)
- **Exact changes in `ag_task14/submission.md`:**
  1. **Fix Step-by-Step Step 1 spread arithmetic typo:** Replace `(179.75 to 181.55 PLN/MWh, spread 1.05 PLN/MWh)` with `(179.75 to 181.55 PLN/MWh, spread 1.80 PLN/MWh)` (or quote the non-KWB KKT spread `1.32 PLN/MWh` for `179.75 to 181.07 PLN/MWh` and the converged KWB range `176.62 to 180.26 PLN/MWh` separately).
  2. **Widen Gate A certified bands (satisfy v6 Rule 15 `±3%` floor and admit converged KWB 16-block runs):**
     - `MC80`: widen certified band from `179.30 to 182.00 PLN/MWh` to **`175.30 to 186.30 PLN/MWh`** (across Final Recommendation, SQ2, and Step-by-Step Step 1).
     - `c2`: widen certified band from `105.10 to 114.50 PLN/MWh` to **`104.50 to 114.50 PLN/MWh`**.
     - In Alternative Answers Route #2, update the converged KWB active-set inverse QP range to `MC80 = 176.62 to 180.26 PLN/MWh` (`c2 = 104.77 to 108.00 PLN/MWh`).
  3. **Widen Gate B certified bands and clarify Route #4 2SLS / `B=600`:**
     - Widen `G_offset` certified band from `149.40 to 164.50 MW` to **`120.00 to 164.50 MW`** and `|beta_grid|` band from `1.720 to 1.894 PLN/kW-yr` to **`1.380 to 1.894 PLN/kW-yr`** (still completely inside `[110.0, 190.0)` and >`20 MW` above every wrong approach, while admitting `B=600` seeds down to `149.20 MW`, covariate-subset CF-OLS `130.06–149.19 MW`, RF-OLS `136.52 MW`, and canonical Borusyak-Hull 2023 Eq. 1 recentered 2SLS without `mu_i` in stage 2 at `120.93 MW`).
     - In Alternative Answers Route #4 and Step-by-Step Step 2, distinguish the efficient `mu_i`-controlled / split-sample 2SLS, WLS, polynomial `mu_i`, and seed specifications (`149.20 to 162.00 MW`, `|beta| = 1.718 to 1.865`) from unadjusted canonical recentered 2SLS without `mu_i` in stage 2 (`120.93 MW`, `|beta| = 1.392`, `SE = 0.141`, `bal|t| = 27.42`, still certifying `TIER_2_MODERATE_CREDIT`).
  4. **Widen Gate C certified bands (satisfy v6 Rule 15 `±3%` floor and admit step-endpoint / support variants) and document the `slope_floor = 0.5` support check:**
     - `c_res`: widen certified band from `325.50 to 339.50 PLN/MWh` to **`323.50 to 343.50 PLN/MWh`** (or **`318.90 to 343.50 PLN/MWh`** to also cover `Gaussian bw = 10` at `321.69` and unfloored `b <= max_r5` at `318.94`).
     - `HR_phys`: widen certified band from `1.528 to 2.242 MWh_th/MWh_el` to **`1.410 to 2.330 MWh_th/MWh_el`**.
     - In Step-by-Step Step 3 (sub-step 3), add one sentence explaining that all `380` bids below `0.5 MW/(PLN/MWh)` are far-uncleared out-of-support offers (`b > p_clr`, median `+736 PLN/MWh` above clearing) and that dropping them without any slope floor (`b <= p_clr`: `c_res = 333.98, HR = 1.940`; ex-ante wind-stratified resampling on cleared bids: `c_res = 336.35, HR = 2.104`) gives the same tier and lands inside the band.
  5. **Optional wording precision (hurried figures):** In Step-by-Step Steps 2 and 3, name the exact static graph feature set used for the `85.61 MW` (`bal|t| = 4.86`) rich-graph OLS benchmark and the exact outage/wind cutoffs used for the `1.89 / 117.01 / 120.82 PLN/MWh` regime-shift comparison so a reviewer reproduces them identically on first pass.
