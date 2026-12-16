# Task 4 Determinism Check Report (Holistic Audit v6 — Pre-Platform `determinism` Mode)

- **Task:** `task4` (Rheinbogen Analytics AG — 2027 KRONOS-7 Deployment Blueprint Authorization under PEP-2027)
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, plus Gates A–E)
- **Staged workspace:** `/tmp/holistic-task4-determinism-g7xrhoqf`
- **Audit instruction set:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `6b99c4eb565809a17967188c1b309d94`
  - `target.zip`: `263f74ee88b7773f300cd6aeb08a6235`
  - `submission.md`: `1c3d7d607b3126c03915e1d903785a4d`

---

## Executive Verdict & Disposition

- **Verdict:** `DETERMINISTIC` (with `SOLUTION_WRONG` — the main blueprint authorization `BP-1 (Atlas-Spine)` at `CHF 8.4 million` and all three technical gate tiers are uniquely forced by `prompt.txt` and `target.zip`, with zero defensible rivals crossing any gate threshold; however, `submission.md` contains one non-reproducing hurried-baseline label, one unspecified instrument-set detail, and three overly tight figure bands that exclude valid rival estimators).
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; zero edits required to `prompt.txt` or `target.zip`).

---

## Holistic Audit v6 Summary Lines

- **correctness:** `pass_with_answer_block_defects` (all headline figures and the `BP-1 (Atlas-Spine, CHF 8.4M)` recommendation reproduce from the shipped archives; one hurried baseline in Step 1 is mislabeled, Step 2 omits the exact 11-moment instrument definition for `Hansen J = 10.33/7`, and three figure bands exclude defensible rivals that preserve `BP-1`).
- **figures_checked:** `39` (7 committed headline figures/tiers + 10 archive conformation counts + 10 listed valid routes + 12 claimed baseline/wrong-approach figures across Steps 1–3, plus 30+ fork-battery rows and 5 random seeds).
- **mismatches:**
  1. **Step 1 hurried CV-Ridge figures mislabeled as "5-fold CV-Ridge":** `submission.md` (Step-by-Step §1.2 and Alternatives box Wrong approach 2) claims `"5-fold CV-Ridge gives R^2 = 0.297 (sigma = 10.80)"` and `"5-fold CV-Ridge after whitening gives only R^2 = 0.415 (sigma = 9.85)"`. Actual 5-fold CV-Ridge gives `R^2 = 0.157–0.235` (median `0.182–0.199`, `sigma ≈ 11.6–11.8`) on raw features and `0.314–0.391` (median `0.338–0.363`, `sigma ≈ 10.3–10.5`) after whitening across 15 seeds and non-shuffled splits (and states no CV seed). The reported values `0.297 (10.80)` and `0.414 (9.86)` are **LOOCV / GCV Ridge (`RidgeCV` default)** (`0.2965–0.2999` raw, `0.4137–0.4140` whitened).
  2. **Step 1 `sigma_irred` band inconsistency & Method-of-Moments exclusion:** Author's `sigma_irred` band (`5.86–6.26`) is algebraically narrower than the `R^2_pop` band (`0.762–0.810`, which implies `sigma_irred = 5.62` at `R^2 = 0.810` with `Var(Y) = 166.05`). Wishart-adjusted Minimax EigenPrism (`R^2_pop = 0.802, sigma_irred = 5.73`) sits inside the `R^2_pop` band yet below `5.86`. Standard unbiased Method-of-Moments rivals on whitened features — Dicker (2014) Eq. (3) (`R^2_pop = 0.675`, `sigma_irred = 7.34`; unadjusted `0.748, 6.47`) and Haseman-Elston OLS (`0.647, 7.64`) — stay cleanly in `AUTHORIZED` (`BP-1`) yet fall outside `[0.762, 0.810]` and `[5.86, 6.26]`. Minor: Wishart-adjusted whitened ML yields `0.7865 / 6.03` (vs author's `0.789 / 6.00`, both inside band).
  3. **Step 2 unspecified exact 11-moment instrument vector (`Hansen J = 10.33/7`) & band tightness:** Standard `[1, log(Y_s+1)]` sequential lags give 9 moments (5 df, `gamma = 0.598, M_5q = 40.87, J = 6.72/5, p = 0.24`). Tested 11-moment (7 df) specs give `gamma = 0.595–0.601`, `M_5q = 40.43–41.22`, `J = 7.22–9.17/7` (`p = 0.24–0.41`), so the exact 11-column specification yielding `10.33` cannot be reconstructed without guessing. Additionally, Wooldridge 2-step GMM with raw lagged counts `[1, Y_s]` (`gamma = 0.640, M_5q = 47.52, J = 7.99/5`) and 2-step BGW scaled-ratio GMM with standard `[1, log(Y_s+1)]` (`gamma = 0.522, M_5q = 32.37, J = 4.87/5`) both preserve `Elastic-Cluster` (`BP-1`) yet sit just outside `[0.541, 0.618]` and `[34.21, 42.28]`.
  4. **Step 3 2027 combined-network volume scaling, Karrer-Newman upper edge, & Adjacency spectral wording:** Plugging `target_degree_2027` directly into the 2026 core DC-SBM matrix `W_2026` yields `E_within = 60.9–63.2`, `E_between = 273.1–277.4`, `ratio = 4.34–4.54` (converged mean-field EM: `60.94 / 276.59 / 4.54`; exact Belief Propagation DC-SBM: `61.92 / 275.29 / 4.45`; 15-iter mixture-neighbor EM: `63.22 / 275.41 / 4.36`), which implies expected total 2027 degree `11.09` per incoming partner vs target `8.84`. Rescaling to 2027 combined core+incoming stub volume (global `2E_2026 + sum k_new` -> `E_within = 51.0, E_between = 231.4`; exact IPF enforcing `E[total 2027 deg] = 8.84` -> `E_within = 48.3, E_between = 218.9`) leaves `ratio = 4.54` (`Cross-Tranche Spine`, `BP-1`) unchanged but falls below the author's `[55.3, 64.9]` and `[264.8, 284.4]` bands. Karrer-Newman hard greedy MLE reaches `E_between = 286.3` (`ratio = 5.15`), slightly exceeding `284.4` (`5.14`). Finally, Step-by-Step §3.2 should specify **unnormalized** (or assortative positive-only) Adjacency spectral clustering (`ratio = 1.00–1.02`), since row-normalized both-ends Adjacency spectral clustering gives `ratio = 3.65` (still inferior by `-577` nats profile LL and outside the valid ratio band).
- **decision_reproduces:** `true` (`BP-1 (Atlas-Spine)`, `CHF 8.4 million`, `Gate_Scale = AUTHORIZED`, `Gate_Load = Elastic-Cluster`, `Gate_Fabric = Cross-Tranche Spine`).
- **determinism:** `pinned` on the main blueprint decision and all three gate calls (`0` call-flipping unpinned forks; all three figure-only band forks admit clean bands that include every valid rival while preserving wide separation from every wrong method).
- **unpinned_forks:**
  - *Call-flipping forks with NO PIN FOUND:* **None.**
  - *Figure-only band forks (do not flip any gate or `BP-1`; settled via `FIX_NOW` band widening in `submission.md`):*
    1. **Step 1 Wishart-adjusted EigenPrism & whitened Method-of-Moments (Dicker 2014 Eq. 3 / Haseman-Elston):** `R^2_pop = 0.802` (`sigma = 5.73`), `0.675` (`7.34`), `0.647` (`7.64`) — all `AUTHORIZED` -> `BP-1`, outside current `[0.762, 0.810]` / `[5.86, 6.26]`.
    2. **Step 2 Wooldridge raw-lag GMM & 9-moment `log(Y+1)` BGW scaled-ratio GMM:** `gamma = 0.640` (`M_5q = 47.52`) and `gamma = 0.522` (`M_5q = 32.37`) — both `Elastic-Cluster` -> `BP-1`, outside current `[0.541, 0.618]` / `[34.21, 42.28]`.
    3. **Step 3 2027 combined-network volume scaling (global `2E + sum k_new` / exact IPF) & Karrer-Newman hard greedy MLE:** `E_within = 48.3–51.0`, `E_between = 218.9–231.4` (`ratio = 4.54`), and `E_between = 286.3` (`ratio = 5.15`) — all `Cross-Tranche Spine` -> `BP-1`, outside current `[55.3, 64.9]` / `[264.8, 284.4]`.
- **giveaways:** `none` (0 hits for golden figures or method names across all 12 input files; zero template boilerplate in `submission.md`; all committed action vocabulary grounded verbatim in `PEP-2027_platform_expansion_policy.pdf` and `deployment_blueprints_2027.xlsx`).

---

## Step 0 & Part A: Independent Derivation vs Author's Answer

### Step 0 Pre-Flight & Data Conformation Verification
All 12 files in `inputs/` belong to Rheinbogen Analytics AG (`KRONOS-7`, `PEP-2027`). Every archive conformation count in `submission.md` reproduces exactly:
- **Step 1 (`labeled_benchmark_2026.csv`, `production_feature_stream_2026.csv`):** 452 raw labeled rows − 28 `PENDING_QA` (all 28 blank `telemetry_score_y`, zero ID overlap with `VERIFIED`) − 24 superseded earlier `revision_utc` extracts (zero timestamp ties) = **400** `VERIFIED` rows across `FEAT_001..FEAT_460` (0 missing values), paired with **12,000** unlabeled stream rows (0 missing).
- **Step 2 (`account_activity_panel_2026.csv`):** 46,670 raw rows − 1,250 `PRE_LAUNCH_TRIAL` rows (zero ID overlap with `PRODUCTION`) − 420 superseded `posting_seq = 1` rows (exact agreement between highest `posting_seq` and latest `posted_utc`, zero ties) = **45,000** balanced rows (**9,000** `PRODUCTION` accounts × 5 consecutive quarters `2025Q4..2026Q4`, 0 missing, 0 negatives, active-quarter zero rate `55.74%`).
- **Step 3 (`core_interaction_graph_2026.tsv`, `partner_onboarding_2026.sqlite`):** 7,041 raw edge rows − 186 `DECOMMISSIONED` = 6,855 `ACTIVE` rows; 554 mixed-case tokens normalized to uppercase; 42 reversed undirected duplicates removed (0 self-loops) = **6,813** unique active undirected edges across **3,200** directory nodes (GCC: **2,753** nodes, 6,796 edges, mean degree **4.937**, **594** degree-1 leaves; 413 isolated nodes; 17 two-node components). Onboarding probes: 3,863 raw − 94 `TIMEOUT` = **3,769** `VERIFIED` probes (3,571 into GCC; min 4 GCC probes per incoming partner) across **300** incoming partners (150 `TRANCHE_1`, 150 `TRANCHE_2`; 22,350 same-tranche and 22,500 cross-tranche unordered pairs).

### Part A Comparison Table (Deciding Figures)

| Item | Independent Derivation (Method & Value) | Author's Value (Band) | Agreement / Note |
|---|---|---|---|
| **Main Call** | `BP-1 (Atlas-Spine)`, `CHF 8.4M` (`Ratified_Nov2026`) | `BP-1 (Atlas-Spine)`, `CHF 8.4M` | **Agrees** |
| **Gate_Scale (`R^2_pop`)** | `0.7854` (`md_sc = 0.7860`, Wishart whitened REML, `+50.92` nats over raw REML) -> `AUTHORIZED` | `0.786` (`0.762–0.810`) -> `AUTHORIZED` | **Agrees** (band excludes Dicker/HE MoM) |
| **`sigma_irred`** | `6.050` score points (Wishart whitened REML) | `6.05` (`5.86–6.26`) | **Agrees** (band excludes Wishart EigenPrism `5.73` & MoM `7.34–7.64`) |
| **Step 2 `gamma`** | `0.5978` (2-step Wooldridge `log(Y+1)` GMM, `SE=0.0181`, 3-step `0.5990`, 11-mom `0.595–0.601`) | `0.599` (`0.541–0.618`) | **Agrees** (exact 11-mom spec for `J=10.33` unstated; band excludes raw-lag `0.640` & 9-mom BGW `0.522`) |
| **Gate_Load (`M_5q`)** | `40.87` (2-step) / `41.04` (3-step; traj `4.83, 7.19, 8.81, 9.81, 10.41`) -> `Elastic-Cluster` | `41.05` (`34.21–42.28`) -> `Elastic-Cluster` | **Agrees** (band excludes raw-lag `47.52` & 9-mom BGW `32.37`) |
| **Step 3 `E_within`** | `60.94` (converged MF EM) / `61.92` (exact BP) / `63.22` (15-iter mix EM) on `W_2026`; `48.25–50.99` on `V_2027` | `63.0` (`55.3–64.9`) | **Agrees on `W_2026`** (band excludes `V_2027` scaling `48.3–51.0`) |
| **Step 3 `E_between`** | `276.59` (MF EM) / `275.29` (exact BP) / `275.41` (15-iter mix EM) on `W_2026`; `218.89–231.43` on `V_2027` | `273.1` (`264.8–284.4`) | **Agrees on `W_2026`** (band excludes `V_2027` `218.9–231.4` & KN `286.3`) |
| **Gate_Fabric (`E_between / E_within`)** | `4.54` (MF EM, all volume scalings) / `4.45` (exact BP) / `4.36` (15-iter mix EM) -> `Cross-Tranche Spine` | `4.34` (`4.20–5.14`) -> `Cross-Tranche Spine` | **Agrees** (KN from `L_tau` hits `5.15`, right on `5.14`) |

### Verification of Every Claimed Shortcut, Valid Route, and Wrong Approach (Rule 3)

| Source in `submission.md` | Claimed Figure & Call | Recomputed in Code | Status |
|---|---|---|---|
| Step 1: 5-fold CV-Ridge (raw) | `R^2 = 0.297, sigma = 10.80` (`DEFERRED`) | Actual 5-fold: `0.157–0.235 (11.5–11.8)`; **LOOCV/GCV: `0.2965 (10.81)`** | **FIX_NOW (mislabeled LOOCV as 5-fold)** |
| Step 1: 5-fold CV-Ridge (whitened) | `R^2 = 0.415, sigma = 9.85` (`DEFERRED`) | Actual 5-fold: `0.314–0.391 (10.3–10.5)`; **LOOCV/GCV: `0.4137 (9.87)`** | **FIX_NOW (mislabeled LOOCV as 5-fold)** |
| Step 1: Raw-feature isotropic REML | `R^2 = 0.000, sigma = 12.89`, LL `-1219.40` (`DEFERRED`) | `R^2 = 0.000, sigma = 12.886`, LL `-1219.40` (vs whitened `-1168.48`, `+50.92` nats) | **Reproduces exactly** |
| Step 1: CV-Lasso | `0.000` (`DEFERRED`) | `0.0000` (nested CV `-0.0082`, 0 nonzero) | **Reproduces exactly** |
| Step 1: Semi-supervised PCR (top 56 PCs, 85.7% var) | `0.000` (`DEFERRED`), 85.7% var | Top 56 PCs = `85.70%` var; adj `R^2 = -0.052`, 5-fold CV `-0.247` -> `0.000` | **Reproduces exactly** |
| Step 1 valid: Wishart whitened ML | `0.789, 6.00` (`AUTHORIZED`) | GLS ML `0.7865 (md_sc 0.7871), 6.030` (`AUTHORIZED`) | **Reproduces in band** |
| Step 1 valid: Minimax EigenPrism | `0.770, 6.23` (`AUTHORIZED`) | Unadj `S^{-1/2}`: `0.772, 6.15` (`rho=0.5`: `0.765, 6.25`); Wishart: `0.802, 5.73` | **Reproduces call; Wishart `sigma=5.73` < band `5.86`** |
| Step 1 valid: LW / OAS whitened REML | `0.786, 6.06` (`AUTHORIZED`) | LW & OAS: `h2 = 0.7832 (md_sc 0.7856), sigma = 6.059` (`AUTHORIZED`) | **Reproduces exactly** |
| Step 1 valid: Two-block whitened REML | `0.793, 5.94` (`AUTHORIZED`) | Split 56: `0.7894, 5.953` (`+10.40` nats over 1-block); Split 50: `0.7931, 5.911` | **Reproduces in band** |
| Step 2: Pooled Negative Binomial | `0.957, 358.26` (`Surge-Cluster`) | `0.9571, 358.26` (`Surge-Cluster`) | **Reproduces to 4 digits** |
| Step 2: Conditional FE Poisson | `0.243, 17.68` (`Base-Cluster`) | `0.2429, 17.68` (`Base-Cluster`) | **Reproduces to 4 digits** |
| Step 2: Random-Effects Gamma-Poisson | `0.257, 18.12` (`Base-Cluster`) | `0.2572, 18.12` (`Base-Cluster`) | **Reproduces to 4 digits** |
| Step 2: Poly3 CRE-Poisson | `0.270, 18.51` (`Base-Cluster`) | 31-node GH: `0.2679, 18.46` (15-node: `0.2844, 19.01`) | **Reproduces closely** |
| Step 2: Linear Arellano-Bond IV `log(Y+1)` | `0.316, 20.15` (`Base-Cluster`) | Demeaned 1-step AB: `0.3157, 20.13` (2-step `0.3130, 20.03`) | **Reproduces closely** |
| Step 2: 15-node GH Poly3 CRE-NegBin | `0.712, 64.08` (`Surge-Cluster`), 55.7% zeros | `0.7121, 64.08` (`Surge-Cluster`), `55.74%` active-quarter zeros | **Reproduces to 4 digits** |
| Step 2 valid: 1-step / 3-step Wooldridge GMM | `0.583–0.600, 38.89–41.22` (`Elastic-Cluster`) | 1-step `0.5868 (39.40)` to 3-step `0.5990 (41.04)` (`Elastic-Cluster`) | **Reproduces in band** |
| Step 2 valid: Extended/capped/rank/trimmed | `M_5q = 40.46–41.53` (`Elastic-Cluster`) | `39.74–41.70` across extended/capped/rank/asinh/sqrt/exog-`Y_0`-trim | **Reproduces in band** |
| Step 2 valid: 2-step BGW scaled-ratio GMM | `0.541–0.571, 34.21–37.50` (`Elastic-Cluster`) | `0.540–0.575, 34.12–37.98` (9-mom `log(Y+1)`: `0.522, 32.37`) | **Reproduces; 9-mom sits below `0.541`** |
| Step 3: Configuration model | `128.2, 129.0`, ratio `1.01` (`Intra-Tranche Shards`) | `128.21, 129.07` (on `2E_all=13,626`), ratio `1.0068` | **Reproduces to 4 digits** |
| Step 3: Louvain modularity (seed 4173) | ratio `1.01` (`Intra-Tranche Shards`) | `183.07 / 184.07`, ratio `1.0055` (seeds `101, 2027`: `0.977, 1.013`) | **Reproduces exactly** |
| Step 3: Assortative Normalized Laplacian | ratio `1.00` (`Intra-Tranche Shards`) | `128.76 / 129.56`, ratio `1.0062` | **Reproduces closely** |
| Step 3: Unreg Norm Laplacian (both ends, GCC) | `127.7 vs 128.6`, ratio `1.01` (`Intra-Tranche Shards`) | `127.92 / 128.78`, ratio `1.0068` | **Reproduces closely** |
| Step 3: Adjacency spectral clustering | ratio `1.01` (`Intra-Tranche Shards`) | Unnormalized/pos-only: `1.003–1.023`; row-norm both-ends: `3.65` (`-577` nats worse LL) | **Clarify "unnormalized" in prose** |
| Step 3: Local-Heuristic GBDT (seed 41731) | `114.7 vs 120.9`, ratio `1.05` (`Intra-Tranche Shards`) | `114.68 vs 119.63`, ratio `1.0432` | **Reproduces closely** |
| Step 3 valid: `tau`-reg Laplacian + EM | `63.1, 272.9`, ratio `4.32` (`Cross-Tranche Spine`) | `61.49, 276.09`, ratio `4.49` (`Cross-Tranche Spine`) | **Reproduces in band** |
| Step 3 valid: Non-Backtracking Ihara-Bass + EM | ratio `4.34` (`Cross-Tranche Spine`) | `61.78, 277.20`, ratio `4.49` (`Cross-Tranche Spine`) | **Reproduces in band** |
| Step 3 valid: Karrer-Newman hard greedy MLE | `58.2, 284.4`, ratio `4.89` (`Cross-Tranche Spine`) | `55.55–58.40, 285.84–286.26`, ratio `4.90–5.15` (`Cross-Tranche Spine`) | **Reproduces call; `E_b=286.3` slightly > `284.4`** |

---

## Part B: Determinism Analysis, Strongest Rivals, Seed Stability & Fork Battery

### 1. Prompt-Instruction Replay & Population as Named (Rule 4 & Part B Step 6)
- Prompt: *"What 2027 KRONOS-7 deployment blueprint should Rheinbogen Analytics AG authorize under Platform Expansion Policy PEP-2027? Present the determination in a short slide deck covering the population explainable variance share and irreducible error floor for the telemetry scoring target. Include the quarterly activity feedback elasticity, the five-quarter cumulative activity trajectory, and the expected internal versus cross-tranche interaction load for incoming partners. Back those figures with an Excel workbook holding the underlying estimates and blueprint evaluation."*
- Every instruction maps literally to `PEP-2027_platform_expansion_policy.pdf` Sections 1–4 and `Ratified_Nov2026` in `deployment_blueprints_2027.xlsx`. Pricing the exact populations literally named by PEP-2027 (400 verified latest-revision accounts + 12,000 stream rows; 9,000 finalized production accounts across `2025Q4–2026Q4`; 6,813 active core links across 3,200 registered nodes + 3,769 verified probes across all 300 `TRANCHE_1`/`TRANCHE_2` incoming partners) reproduces `BP-1 (Atlas-Spine, CHF 8.4M)` identically.

### 2. Strongest Rival Designs Run in Code (Rule 2)
1. **Step 1 strongest rivals (non-1-block-REML):**
   - **4-block / 2-block whitened REML** (splitting top 56 variance PCs vs bottom 404 PCs; `+10.40` nats over 1-block REML): `s_1^2 = 0.00`, `s_{57..460}^2 = 132.8–133.1`, `R^2_pop = 0.789–0.791`, `sigma_irred = 5.94–5.95` -> `AUTHORIZED` -> **`BP-1`**.
   - **Wishart-adjusted Minimax EigenPrism:** `R^2_pop = 0.802`, `sigma_irred = 5.73` -> `AUTHORIZED` -> **`BP-1`** (leaves current `sigma_irred` band `5.86–6.26`; settled by band edit).
   - **Dicker (2014) Eq. (3) Method-of-Moments on whitened features:** `R^2_pop = 0.675` (`sigma = 7.34`; unadjusted `0.748, 6.47`) and **Haseman-Elston OLS** (`0.647, 7.64`) -> `AUTHORIZED` -> **`BP-1`** (leaves current bands; settled by band edit).
2. **Step 2 strongest rivals (non-Wooldridge-2-step-GMM):**
   - **Continuously Updated GMM (CUE-GMM)** across 12 instrument specs: `gamma = 0.585–0.596`, `M_5q = 39.18–40.64` -> `Elastic-Cluster` -> **`BP-1`**.
   - **Continuous 2-Component Gaussian-Mixture Zero-Inflated Negative Binomial CRE (15-node GH per component)** — the strongest parametric rival respecting both empirical zero-inflation (`obs P(Y=0 | pred_mu > 100) = 28.6%`) and bimodal `eta_i`: `gamma = 0.6067`, `M_5q = 42.14`, marginal LL `-69,692.2` (**`+2,139.3` nats** over unimodal 15-node GH Poly3 CRE-NB `-71,831.5`, and **`+530.3` nats** over 2-point ZINB-CRE `-70,222.5`) -> `Elastic-Cluster` -> **`BP-1`**.
   - By contrast, unimodal CRE-NB (`0.712, M_5q = 64.08`) is decisively refuted both by `-2,139.3` nats likelihood deficit and by the exact Wooldridge conditional-mean moment test (`dJ = 30.42` on 1 df, `p = 3.48e-8`).
3. **Step 3 strongest rivals (non-BH-mean-field-EM):**
   - **Exact Belief Propagation (BP) DC-SBM (Decelle / Zhang-Moore-Newman)** on GCC: `E_within = 61.92`, `E_between = 275.29`, `ratio = 4.45` -> `Cross-Tranche Spine` -> **`BP-1`**.
   - **2027 Combined-Network Volume DC-SBM (exact IPF enforcing `E[total 2027 deg] = target_degree_2027 = 8.84`):** `E_within = 48.25`, `E_between = 218.89`, `ratio = 4.54` -> `Cross-Tranche Spine` -> **`BP-1`** (leaves current `E_within`/`E_between` bands; settled by band edit).

### 3. Reproducibility & Multi-Seed Verification (Rule 3 & Part B Step 9)
- **Step 3 BH + spherical k-means + DC-SBM EM:** Seed `4173` is stated in `submission.md`. Rerun across four additional seeds (`1, 7, 101, 2027`): **identical to 4 decimal places** (`E_within = 60.943, E_between = 276.587, ratio = 4.5384`, `BP-1`).
- **Step 3 Louvain baseline:** Seed `4173` stated (`ratio = 1.0055`); reruns at seeds `101` (`0.9771`) and `2027` (`1.0126`) stay at `~1.00`.
- **Step 1 & Step 2 primary estimators:** Deterministic convex/analytic optimization (zero randomness). (Only the Step 1 hurried CV-Ridge baseline would require a seed if 5-fold CV is kept; relabeling to exact deterministic LOOCV/GCV Ridge removes randomness entirely.)

### 4. Margin Check (Part B Step 7)
- **Gate_Scale (`R^2_pop` vs `[0.55, 0.90)`):** Golden `0.786` (`+0.236` above `0.55`, `-0.114` below `0.90`). Defensible range across all valid estimators (`0.647–0.805`): worst-case distance to either cutoff is `0.095`–`0.097`. Zero crossings.
- **Gate_Load (`M_5q` vs `[30.0, 55.0)`):** Golden `41.05` (`+11.05` above `30.0`, `-13.95` below `55.0`). Defensible range across all valid estimators (`32.37–47.52`; Wooldridge/CUE/ZINB-CRE core `39.18–42.14`). Exact Wooldridge moment test rejects `M_5q = 30.0` (`dJ = 43.87, p = 3.5e-11`) and `M_5q = 55.0` (`dJ = 15.78, p = 7.1e-5`). Zero crossings.
- **Gate_Fabric (`E_between / E_within` vs `[2.50, 8.50)`):** Golden `4.34` (`+1.84` above `2.50`, `-4.16` below `8.50`). Defensible range across all valid estimators (`4.34–5.15`): worst-case distance to `2.50` is `+1.84`, to `8.50` is `-3.35`. Zero crossings.

---

## Comprehensive Fork List (32 Rows Run in Code)

| # | Dimension | Fork Tested (Run in Code) | Computed Figure(s) | Call | Leaves Current Band? | Flips Call? | Pin / Disposition |
|---|---|---|---|---|---|---|---|
| 1 | Schedule authority | Use `Draft_Jul2026` instead of `Ratified_Nov2026` | BP-1 thresholds `[0.45,0.85)`, `[25,50)`, `[2,7.5)`; CapEx `CHF 9.1M` | `BP-1` (wrong CapEx `9.1M`) | Yes (CapEx) | CapEx only | **Pinned:** `PEP-2027` §1.3 & `allocation_correspondence_dec2026.txt` ("sole binding schedule", "supersedes Draft_Jul2026 in full"). |
| 2 | Step 1 population | Keep earliest `revision_utc` instead of latest (400 rows) | `R^2_pop = 0.788, sigma = 6.03` | `AUTHORIZED` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.1 ("latest revision timestamp"). |
| 3 | Step 1 dedup | Do not deduplicate 24 `VERIFIED` revisions (424 rows) | `R^2_pop = 0.854, sigma = 5.10` | `AUTHORIZED` / `BP-1` | Yes | No | **Pinned:** `PEP-2027` §2.1 ("only the row carrying the latest revision timestamp shall be retained"). |
| 4 | Step 1 unlabeled cov | Include 28 `PENDING_QA` rows in unlabeled cov (`N = 12,028`) | `R^2_pop = 0.786, sigma = 6.05` | `AUTHORIZED` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.1 ("PENDING_QA records shall be excluded"). |
| 5 | Step 1 unlabeled cov | Pool 12,000 unlabeled + 400 labeled for `Sigma` (`N = 12,400`) | `R^2_pop = 0.796, sigma = 5.96` | `AUTHORIZED` / `BP-1` | No | No | **Valid route** (inside band, preserves `BP-1`). |
| 6 | Step 1 constant | Omit Wishart `(N-p-2)/(N-1)` adjustment (`w_fac = 1.0`) | `h2 = 0.779` (`md_sc = 0.786`), `sigma = 6.05` | `AUTHORIZED` / `BP-1` | No | No | **Valid route** (inside band, preserves `BP-1`). |
| 7 | Step 1 centering/ddof | Center `X_lab` by `mu_lab` vs `mu_u`; `ddof=0` vs `ddof=1`; `1 - se^2/Var(Y)` | `0.7854 / 0.7796`, `sigma = 6.050` | `AUTHORIZED` / `BP-1` | No | No | **Invariant** (all inside band). |
| 8 | Step 1 shrinkage | Ledoit-Wolf / OAS covariance whitening + REML | `h2 = 0.783 (md_sc 0.786), sigma = 6.06` | `AUTHORIZED` / `BP-1` | No | No | **Valid route** (listed in box; inside band). |
| 9 | Step 1 estimator | Wishart-adjusted whitened ML (full GLS) | `R^2_pop = 0.787, sigma = 6.03` | `AUTHORIZED` / `BP-1` | No | No | **Valid route** (listed in box; inside band). |
| 10 | Step 1 multi-block | 2-block (PC 1–56 vs 57–460) / 4-block whitened REML | `R^2_pop = 0.789–0.791, sigma = 5.94–5.95` (`+10.4` nats) | `AUTHORIZED` / `BP-1` | No | No | **Valid route** (inside band, strongest likelihood fit). |
| 11 | Step 1 estimator | Minimax EigenPrism (Wishart-adj `Xw` vs unadj `Xw`) | Wishart: `0.802, sigma = 5.73`; Unadj: `0.772, 6.15` | `AUTHORIZED` / `BP-1` | **Yes (`sigma` 5.73 < 5.86)** | No | **FIX_NOW:** Widen `sigma_irred` lower bound to `5.65` to match `R^2_pop` upper bound `0.810` and admit Wishart EigenPrism. |
| 12 | Step 1 estimator | Dicker (2014) Eq. (3) MoM & Haseman-Elston OLS on whitened `X` | Dicker: `0.675 (7.34)` / unadj `0.748 (6.47)`; HE: `0.647 (7.64)` | `AUTHORIZED` / `BP-1` | **Yes (both)** | No | **FIX_NOW:** Unbiased MoM rivals keep `AUTHORIZED`/`BP-1`; widen Step 1 bands to `0.645–0.810` / `5.65–7.65` (still `>+0.23` above all wrong methods). |
| 13 | Step 1 wrong family | Raw-feature isotropic REML / Dicker Eq. (6) labeled-only / LOOCV-Ridge / PCR-56 | `0.000`, `0.000`, `0.297 (whitened 0.414)`, `0.000` | `DEFERRED` -> `BP-5/6/7` | Yes | Yes | **Pinned:** `PEP-2027` §3.1 (population estimand, not CV) & §3.4 (`+50.9` nats whitened REML gain). |
| 14 | Step 2 population | Include `PRE_LAUNCH_TRIAL` accounts (`N = 9,250`) | `gamma = 0.596, M_5q = 40.58` | `Elastic-Cluster` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.2 ("PRE_LAUNCH_TRIAL accounts shall be excluded"). |
| 15 | Step 2 dedup | Keep lowest `posting_seq = 1` instead of highest | `gamma = 0.596, M_5q = 40.64` | `Elastic-Cluster` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.2 ("highest posting sequence number"). |
| 16 | Step 2 outliers | Exogenous pre-sample trimming (`Y_0 <= p99 / p95`) | `gamma = 0.595 / 0.584, M_5q = 40.54 / 39.09` | `Elastic-Cluster` / `BP-1` | No | No | **Valid route** (inside band). (Endogenous `max_t Y` trimming gives `0.478/28.7` — standard econometric error: selecting on outcomes.) |
| 17 | Step 2 estimator | Wooldridge 1-step / 2-step / 3-step & CUE-GMM across 10 bounded/log/rank/capped/asinh/sqrt instrument sets | `gamma = 0.585–0.604, M_5q = 39.18–41.70` (`J` `p = 0.10–0.56`) | `Elastic-Cluster` / `BP-1` | No | No | **Valid routes** (all inside band). |
| 18 | Step 2 instruments | Wooldridge 2-step GMM with raw lagged counts `[1, Y_s]` (vs CUE) | 2-step: `gamma = 0.640 (SE=0.042), M_5q = 47.52 (J=7.99/5)`; CUE: `0.588 (39.58)` | `Elastic-Cluster` / `BP-1` | **Yes (2-step > 0.618 / 42.28)** | No | **FIX_NOW:** Valid instrument set keeping `Elastic-Cluster`/`BP-1`; widen Step 2 upper bounds to `0.642` / `47.8`. |
| 19 | Step 2 quasi-diff form | 2-step BGW scaled-ratio GMM (`log(Y+1)` 9-mom vs extended/rank/capped) | 9-mom: `0.522 (32.37)`; extended/rank/capped: `0.540–0.575 (34.12–37.98)` | `Elastic-Cluster` / `BP-1` | **Yes (9-mom < 0.541 / 34.21)** | No | **FIX_NOW:** Widen Step 2 lower bounds to `0.520` / `32.0`. (Note: scaled-ratio + raw `Y_s` blows up `SE=0.186` — 11x degenerate heavy-tail leverage, not defensible.) |
| 20 | Step 2 segments | Add `account_segment` instruments in pooled Wooldridge GMM | `gamma = 0.601 (SE=0.018), M_5q = 41.29, J = 13.48/14 (p=0.49)` | `Elastic-Cluster` / `BP-1` | No | No | **Valid route** (confirms common platform `gamma` per `PEP-2027` §3.2). |
| 21 | Step 2 strong rival | Continuous 2-Comp Gaussian-Mix ZINB-CRE (15-node GH) | `gamma = 0.607, M_5q = 42.14` (`+2,139.3` nats over unimodal CRE-NB) | `Elastic-Cluster` / `BP-1` | No | No | **Valid strongest parametric rival** (inside band, preserves `BP-1`). |
| 22 | Step 2 wrong family | Unimodal 15-node GH Poly3 CRE-NB / Cond FE Poisson / RE-GP / Linear AB / Pooled NB | `0.712 (64.08)`, `0.243 (17.68)`, `0.257 (18.12)`, `0.316 (20.13)`, `0.957 (358.26)` | `Surge` / `Base` -> `BP-3/4/6/7` | Yes | Yes | **Pinned:** `PEP-2027` §3.2 (nonparametric `eta_i`, multiplicative mean) & §3.4 (`-2,139` nats & Wooldridge moment test `dJ >= 30.4, p < 4e-8`). |
| 23 | Step 3 probes | Include 94 `TIMEOUT` probes (3,863 total) | `E_w = 63.00, E_b = 274.84, ratio = 4.36` | `Cross-Tranche Spine` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.3 ("excluding TIMEOUT entries"). |
| 24 | Step 3 edges | Include 186 `DECOMMISSIONED` edges | `E_w = 59.89, E_b = 266.61, ratio = 4.45` | `Cross-Tranche Spine` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.3 ("DECOMMISSIONED links shall be excluded"). |
| 25 | Step 3 ID hygiene | Omit uppercase normalization of 554 mixed-case IDs | `E_w = 63.25, E_b = 276.23, ratio = 4.37` | `Cross-Tranche Spine` / `BP-1` | No | No | **Pinned:** `PEP-2027` §2.3 ("normalized to uppercase canonical RBA-XXXXX format"). |
| 26 | Step 3 subgraph | Fit BH + DC-SBM EM on all 2,787 active nodes (vs 2,753 GCC) | `E_w = 61.10, E_b = 275.13, ratio = 4.50` | `Cross-Tranche Spine` / `BP-1` | No | No | **Valid route** (inside band). |
| 27 | Step 3 link / probes | Bernoulli `1 - exp(-lam)` vs Poisson `lam`; flat vs `pi` prior; MF/hard vs mixture probe inference | `E_w = 61.7–62.5, E_b = 272.6–275.9, ratio = 4.37–4.46` | `Cross-Tranche Spine` / `BP-1` | No | No | **Valid routes** (all inside band). |
| 28 | Step 3 estimator | Exact Belief Propagation DC-SBM; `tau`-Laplacian + EM; Ihara-Bass + EM; `K=4` EM | BP: `61.9, 275.3, 4.45`; `L_tau`: `61.5, 276.1, 4.49`; IB: `61.8, 277.2, 4.49`; `K=4`: `60.0, 276.9, 4.62` | `Cross-Tranche Spine` / `BP-1` | No | No | **Valid routes** (all inside band). |
| 29 | Step 3 estimator | Karrer-Newman hard greedy DC-SBM profile MLE (from BH / `L_tau`) | `E_w = 55.6–58.4, E_b = 285.8–286.3, ratio = 4.90–5.15` | `Cross-Tranche Spine` / `BP-1` | **Yes (`E_b` 286.3 > 284.4; `ratio` 5.15 > 5.14)** | No | **FIX_NOW:** Raise upper bounds to `E_between = 287.0` and `ratio = 5.15`. |
| 30 | Step 3 volume scale | 2027 combined network stub volume (`2E_2026 + sum k_new` global / exact IPF `E[deg_tot] = 8.84`) | Global: `51.0, 231.4, 4.54`; IPF: `48.3, 218.9, 4.54` | `Cross-Tranche Spine` / `BP-1` | **Yes (`E_w`, `E_b` below band)** | No | **FIX_NOW:** `PEP-2027` §3.3 leaves 2026 vs 2027 stub-volume denominator open; `ratio` is invariant (`4.54`). Widen bands to `E_within: 48.0–65.0`, `E_between: 218.0–287.0` (still far from all wrong baselines `E_w >= 115, E_b <= 184`). |
| 31 | Step 3 wrong family | Config model / Louvain (3 seeds) / `K=2` DC-SBM / Unreg Norm Laplacian / Unnorm Adj Spectral / GBDT | `E_w = 114.7–184.1, E_b = 119.6–184.1, ratio = 0.98–1.04` | `Intra-Tranche Shards` -> `BP-2/6/7` | Yes | Yes | **Pinned:** `PEP-2027` §3.4 (exact Bethe-Hessian 2+1 negative spectrum; `K=3` gains `+1,384` nats over `K=2` and `+3,586` over Config model). |
| 32 | Boundaries & rounding | Rounding unrounded gate inputs to 1/2/3 decimals; inclusive vs strict cutoff inequality | `0.79 / 41.1 / 4.3` vs `0.55/0.90`, `30/55`, `2.5/8.5` | `BP-1` (`CHF 8.4M`) | No | No | **Pinned & invariant:** `PEP-2027` §4.1; all gates far from boundaries. |

---

## Required Fixes (`FIX_NOW` — `submission.md` Only)

- **Where:** `solution` (`submission.md` only; `prompt.txt` and `target.zip` require **zero** changes).
- **Exact changes:**
  1. **Step 1 hurried CV-Ridge label (Step-by-Step §1.2 & Alternatives box Wrong approach 2):** Replace `"5-fold CV-Ridge gives R^2 = 0.297 (sigma = 10.80)"` and `"5-fold CV-Ridge after whitening gives only R^2 = 0.415 (sigma = 9.85)"` with `"LOOCV/GCV Ridge gives R^2 = 0.297 (sigma = 10.80)"` and `"LOOCV/GCV Ridge after whitening gives only R^2 = 0.414 (sigma = 9.87) (and 5-fold CV-Ridge drops further to ~0.18 raw / ~0.34–0.36 whitened)"`.
  2. **Step 1 figure bands (Supplementary Q1 & Step-by-Step §1.4 & Alternatives box Valid routes 1):** Widen `R^2_pop` band from `0.762 to 0.810` to **`0.645 to 0.810`** and `sigma_irred` band from `5.86 to 6.26` to **`5.65 to 7.65`** (adding Wishart-adjusted Minimax EigenPrism `0.802 / 5.73` and whitened Dicker 2014 Eq. 3 / Haseman-Elston MoM `0.647–0.748 / 6.47–7.64` to Valid routes 1; note all wrong approaches stay `<= 0.414` and `>= 9.87`).
  3. **Step 2 exact instrument vector & bands (Supplementary Q2, Step-by-Step §2.3–2.4 & Alternatives box Valid routes 2):** Explicitly name the exact 11 instrument functions used to obtain `Hansen J = 10.33 on 7 df` (or report the exact 9-moment `[1, log(Y_s+1)]` specification yielding `gamma = 0.598, M_5q = 40.87, J = 6.72 on 5 df`), and widen the Step 2 bands from `0.541 to 0.618` / `34.21 to 42.28` to **`gamma: 0.520 to 0.642`** and **`M_5q: 32.00 to 47.80`** (adding 9-moment `log(Y+1)` BGW scaled-ratio `0.522 / 32.37`, raw-lag Wooldridge `0.640 / 47.52`, CUE-GMM `0.595 / 40.54`, and Continuous 2-Comp Gaussian-Mix ZINB-CRE `0.607 / 42.14` to Valid routes 2; all wrong approaches remain `<= 0.320 / 20.3` or `>= 0.712 / 64.1`).
  4. **Step 3 figure bands & baseline/EM wording (Supplementary Q3, Step-by-Step §3.2–3.4 & Alternatives box Valid routes 3):** Widen `E_within` band from `55.3 to 64.9` to **`48.0 to 65.0`**, `E_between` band from `264.8 to 284.4` to **`218.0 to 287.0`**, and `ratio` band from `4.20 to 5.14` to **`4.20 to 5.15`** (adding exact Belief Propagation DC-SBM `61.9 / 275.3 / 4.45` and 2027 combined-network stub-volume scaling global/IPF `48.3–51.0 / 218.9–231.4 / 4.54` to Valid routes 3; all wrong approaches remain `E_within >= 114.7`, `E_between <= 184.1`, `ratio <= 1.05`). In Step-by-Step §3.2, clarify `"unnormalized Adjacency spectral clustering (1.01)"` and note the EM convergence/update variant in §3.3.
