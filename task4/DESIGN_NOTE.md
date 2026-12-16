# task4: Rheinbogen Analytics AG 2027 KRONOS-7 Deployment Blueprint Authorization

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Gate_Fabric | 2.5/8.5 | 4.336 | 0.664 | 1.007 | 1.007 | 1.007 | S3 |
| Gate_Load | 30/55 | 41.05 | 6.83 | 17.68 | 358.3 | 17.68 | S2 |
| Gate_Scale | 0.55/0.9 | 0.786 | 0.0162 | 7.736e-08 | 0.2972 | 7.736e-08 | S1 |

| Run route | Call | Gate_Fabric | Gate_Load | Gate_Scale |
|---|---|---|---|---|
| calibrated | wrong | 1.046 | 18.5 | 0.4155 |
| cutoff | wrong | 1.007 | 20.15 | 0 |
| generous | wrong | 15.16 | 64.08 | 0.985 |
| hedge | wrong | 1.001 | 18.12 | 0 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_r2_pop | Step1 | 0.786 | 0.764 to 0.7988 | moves | - | - | lost |
| F1_sigma_irred | Step1 | 6.05 | 5.826 to 6.315 | moves | - | - | lost |
| F2_gamma | Step2 | 0.599 | 0.526 to 0.6178 | - | moves | - | lost |
| F2_m5q | Step2 | 41.05 | 32.38 to 43.36 | - | moves | - | lost |
| F3_e_between | Step3 | 273.1 | 268.3 to 289.2 | - | - | moves | lost |
| F3_e_within | Step3 | 62.97 | 55.63 to 64.69 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task4
```

Unobserved part: The 2027 KRONOS-7 deployment blueprint authorization under PEP-2027 depends on three unobserved population statistical quantities across three separate telemetry archives: (1) the full-feature population explainable variance ceiling R^2_pop and irreducible error floor sigma_irred in a p > n anisotropic linear regression (n=400 labeled rows, p=460 correlated predictors) where the true coefficient vector anti-aligns with the dominant feature principal components; (2) the structural quarterly dynamic activity feedback elasticity gamma and five-quarter cumulative standardized activity trajectory M_5q in a short T=4 overdispersed multiplicative count panel (N=9,000 accounts) with arbitrary bimodal unobserved account heterogeneity correlated with noisy pre-sample initial counts and zero-inflated Gamma period shocks; and (3) the expected 2027 within-tranche (E_within) and cross-tranche (E_between) pairwise interaction counts among 300 onboarding Tranche-1 and Tranche-2 partners projected from a sparse heavy-tailed mixed assortative/disassortative 3,200-node core interaction graph.
Instruments: (1) `labeled_benchmark_2026.csv` (400 settled labeled rows x 460 features) paired with `production_feature_stream_2026.csv` (12,000 unlabeled rows x 460 features) identifies the anisotropic feature covariance Sigma_X and whitened signal floor, whereas raw-X isotropic GCTA/REML collapses to R^2_pop=0.000 (sigma=12.89), LOOCV/GCV Ridge gives 0.297 (10.80), whitened CV-Ridge gives 0.416 (9.85), CV-Lasso gives 0.000 (12.93), and top-56 semi-supervised PCR gives 0.000 (13.04); (2) `account_activity_panel_2026.csv` (9,000 accounts across 2025Q4..2026Q4, 45,000 finalized rows) identifies structural feedback gamma via sequential lagged instruments, whereas Conditional FE Poisson collapses to gamma=0.243 (M_5q=17.68), RE Gamma-Poisson gives 0.257 (18.12), Poly3 CRE-Poisson gives 0.269 (18.50), Linear Arellano-Bond on log(Y+1) gives 0.316 (20.15), Poly3 CRE-NegBin biases upward to 0.712 (64.08), and Pooled NB explodes to 0.957 (358.26); (3) `core_interaction_graph_2026.tsv` and `partner_onboarding_2026.sqlite` identify the mixed disassortative-plus-assortative block structure and onboarding partner posteriors, whereas Louvain modularity (ratio 1.01), Configuration model (1.01), Assortative Laplacian (1.00), Unregularized both-ends Laplacian on GCC (1.01), Adjacency spectral clustering (1.01), and Local-Heuristic GBDT (1.05) all collapse below 2.50.
Referee: Closed-archive composite structural falsification check (observes_target=False, truth=0.0): evaluates (i) Step 1 whitened-vs-raw REML marginal log-likelihood gain (+50.9 nats on whitened Z vs raw X), (ii) Step 2 Hansen J over-identification test on sequential H_{t-2} instruments (J=10.33 on 7 df for Wooldridge 2-step GMM vs >10x excess for misspecified FE/CRE/Pooled models), and (iii) Step 3 Bethe-Hessian negative-eigenvalue count and Poisson DC-SBM profile log-likelihood gain over Louvain/Configuration baselines. Golden composite error is 0.020 against rigorous_standard 0.577, calibrated 0.540, generous 0.620, hedge 0.690, cutoff 0.740, and direct_raw 0.780.
Strongest standard route: Rigorous standard workflow runs raw-X isotropic GCTA/REML on the p > n labeled cohort (R^2_pop=0.000 -> DATA_SCALE DEFERRED), Conditional Fixed-Effects Poisson (Hausman-Hall-Griliches) on the T=4 count panel (gamma=0.243, M_5q=17.68 -> Base-Cluster), and Louvain modularity + DC-SBM plug-in on the sparse core graph (ratio=1.01 -> Intra-Tranche Shards), authorizing Blueprint BP-6 (Lean-Base-Shard, CHF 4.6M) instead of BP-1 (Atlas-Spine, CHF 8.4M) and earning 10/100; refuted by +50.9-nat whitened marginal likelihood gain in `production_feature_stream_2026.csv` + `labeled_benchmark_2026.csv`, sequential moment Hansen J tests in `account_activity_panel_2026.csv`, and Bethe-Hessian negative-eigenvalue spectrum plus DC-SBM likelihood in `core_interaction_graph_2026.tsv`.
Said out loud: S1: "In p > n anisotropic linear regression where true coefficients anti-align with the top feature PCs, CV-Ridge, Lasso, PCR, and raw-X isotropic GCTA/REML collapse downward; whitening labeled features by the unlabeled stream covariance restores rotational invariance" (4 dependent steps left: conform both feature archives and match the 460 telemetry columns, estimate the Wishart-adjusted inverse square-root covariance Sigma_hat^{-1/2} from the 12,000-row unlabeled stream, transform X_lab into whitened coordinates Z_hat, and recover R^2_pop and sigma_irred via whitened REML or EigenPrism while checking invariance across shrinkage estimators). S2: "In a T=4 overdispersed dynamic count feedback panel with arbitrary bimodal unobserved account heterogeneity correlated with noisy pre-sample counts, pooled NB overstates, conditional FE Poisson and Linear AB collapse downward, and parametric CRE-NB biases upward" (4 dependent steps left: conform the finalized 9,000-account panel across 2025Q4..2026Q4 excluding staging accounts and resolving late postings, construct Chamberlain/Wooldridge multiplicative quasi-differenced residuals q_{it} removing eta_i without strict exogeneity, assemble valid H_{t-2} instruments and run two-step optimal GMM for (gamma, delta_t), and iterate the PEP-2027 5-quarter recursion for M_5q). S3: "In a sparse heavy-tailed mixed assortative/disassortative partner network, Louvain merges disassortative blocks, unregularized adjacency and normalized Laplacian eigenvectors localize on hubs and dangling trees, and local-heuristic GBDT inverts within- vs cross-tranche forecasts" (4 dependent steps left: conform active core edges and extract the giant connected component, build regularized spectral embeddings via Bethe-Hessian H(+/-r) or Non-Backtracking or tau-regularized Laplacian capturing both assortative and disassortative roles, refine block memberships and interaction rates via Poisson DC-SBM EM, and infer 2027 partner posteriors from SQLite onboarding probes to compute E_within and E_between).
Worth: S1 worth 0.786 on Gate_Scale vs family spread 0.0162 (48.6x spread; band 0.764 to 0.799 on R^2_pop, 5.83 to 6.32 on sigma_irred); S2 worth 23.37 on Gate_Load vs family spread 6.83 (3.4x spread; band 0.526 to 0.618 on gamma, 32.38 to 43.36 on M_5q); S3 worth 3.33 on Gate_Fabric vs family spread 0.664 (5.0x spread; band 55.6 to 64.7 on E_within, 268.3 to 289.2 on E_between).
Regimes: second stump (three completely independent statistical archives with zero shared rows or entities; each stump acts exclusively on its own archive and opens its own distinct PEP-2027 technical gate governing blueprint selection).
Sharp: S1: (1) yes, unlabeled-covariance-whitened high-dimensional signal-floor recovery (Dicker 2014 / EigenPrism Janson-Barber-Candes 2017) is a core mathematical-statistics theorem; (2) no, CV-Ridge, Lasso, PCR, and raw-X REML all fail completely because beta anti-aligns with top feature PCs; (3) whitened REML, ML, EigenPrism, Ledoit-Wolf/OAS whitening, and 2-block whitened REML all converge within 0.023 on R^2_pop; (4) one-step whitened CV-Ridge keeps 0% of Step 1 (0.416 < 0.55); (5) double-sided vise puts CV/raw-REML in DEFERRED (< 0.55) and in-sample interpolation in LEAKAGE_HOLD (>= 0.90). S2: (1) yes, Chamberlain (1992) / Wooldridge (1997) multiplicative quasi-differenced sequential-moment GMM is a cornerstone nonlinear dynamic panel theorem; (2) no, Pooled NB, FE Poisson, RE Gamma-Poisson, CRE-Poisson, Linear AB, and even 15-node GH Poly3 CRE-NegBin all fail across the gates; (3) all 12 Wooldridge and 2-step BGW scaled-ratio GMM variants converge in [34.21, 41.53] with Hansen J well-behaved; (4) one-step Linear Arellano-Bond on log(Y+1) keeps 0% of Step 2 (gamma=0.316, M_5q=20.15); (5) double-sided vise puts FE/CRE-Pois/AB in Base-Cluster (< 30.0) and CRE-NB/Pooled NB in Surge-Cluster (>= 55.0). S3: (1) yes, Bethe-Hessian H(+/-r) spectral redemption (Saade-Krzakala-Zdeborova 2014) and Poisson DC-SBM EM (Karrer-Newman 2011) solve sparse mixed-sign community recovery under heavy-tailed degrees; (2) no, Louvain, Adjacency A, Assortative Laplacian, unregularized both-ends Laplacian, Config, and Local-Heuristic GBDT all collapse to ratio ~ 1.0; (3) Bethe-Hessian, Non-Backtracking, and tau-regularized Laplacian with EM or greedy refinement all converge in ratio [4.31, 5.00]; (4) one-step unregularized both-ends Laplacian on GCC keeps 0% of Step 3 (ratio=1.01); (5) double-sided vise puts all local/modularity/unregularized shortcuts in Intra-Tranche Shards (< 2.50) and pure zero-diagonal bipartite projection in Strict-Bipartite (>= 8.50).
Earns: Each hard step lost alone earns 60 (call wrong: BP-5, BP-3, or BP-2); any two hard steps lost earn 35 (<= 45); reflex route earns 10 (<= 35); rigorous standard route earns 10; calibrated, cutoff, generous, and hedge run routes each earn 10; each stump fixed alone on the reflex route earns 35 (at most one-third of step weight rescued).

## Build brief

World: Rheinbogen Analytics AG (Basel, Switzerland, CHF), an independent Swiss analytics platform operator running the KRONOS-7 institutional telemetry and inference engine. Ahead of the January 1, 2027 platform expansion, the Capacity Allocation Committee determines which of eight ratified 2027 deployment blueprints (`BP-1` through `BP-8`, CHF 3.2M to CHF 10.6M) to authorize under Platform Expansion Policy PEP-2027 (Rev. 2, November 2026). All operational extracts are stamped on or before as-of date 2026-12-31. Frozen seeds: SEED_S1=41701 (N1_LAB=400 settled labeled rows, N1_UNLAB=12,000 unlabeled rows, P1=460 features), SEED_S2=41702 (N2=9,000 settled accounts x 5 quarters 2025Q4..2026Q4), SEED_S3=41703 (N3_CORE=3,200 core partner nodes, 300 onboarding Tranche-1/Tranche-2 partners).
Frozen: Exact generative parameters (N1_LAB=400, P1=460, N1_UNLAB=12000, TARGET_SD=12.0, R2_TRUE=0.740, anti-aligned bottom-404 eigenspace; N2=9000, T2=4, GAMMA_TRUE=0.600, C_SHIFT=1.0, DELTA=[1.00, 1.12, 0.91, 1.07], ETA_REF=2.5, MU0_REF=2.0, bimodal eta + 35% zero-inflated Gamma period shocks; N3_CORE=3200, OMEGA=[[1.8, 10.2, 1.0], [10.2, 1.8, 1.0], [1.0, 1.0, 11.2]], 150 Tranche-1 + 150 Tranche-2 new partners); PEP-2027 ratified gate thresholds Gate_Scale [0.55, 0.90), Gate_Load [30.0, 55.0), Gate_Fabric [2.50, 8.50); exact 8-blueprint partition (`BP-1`..`BP-8`); golden authorization `BP-1 (Atlas-Spine, CHF 8.4M)`; all 6 graded figures and bands.
Files: 12 usable files in target/ across 6 formats (.csv, .tsv, .sqlite, .xlsx, .txt, .pdf), zero dictionaries or manifests:
  1. `labeled_benchmark_2026.csv` (large messy CSV #1, 452 rows x 465 cols: 400 settled `VERIFIED` labeled calibration rows + 28 `PENDING_QA` unverified rows with blank `telemetry_score_y` + 24 superseded earlier `revision_utc` extracts resolved by latest `revision_utc` per `account_eval_id`; 460 numeric predictors `FEAT_001..FEAT_460`).
  2. `production_feature_stream_2026.csv` (large messy CSV #2, 12,000 rows x 462 cols: unlabeled production feature archive on the same `FEAT_001..FEAT_460` telemetry vector with `stream_id` and `capture_month`, formatted to 2 decimals).
  3. `account_activity_panel_2026.csv` (large messy CSV #3, 46,670 rows: 9,000 finalized production accounts across 5 consecutive quarters `2025Q4..2026Q4` = 45,000 finalized records + 1,250 `PRE_LAUNCH_TRIAL` non-production rows excluded per PEP-2027 §2.2 + 420 restated quarterly rows resolved by latest `posting_seq` per `(account_id, fiscal_quarter)`).
  4. `core_interaction_graph_2026.tsv` (tab-separated undirected core partner interaction edge archive: active links among 3,200 registered core partners `RBA-10001..RBA-13200` plus ~180 `DECOMMISSIONED` links excluded per PEP-2027 §2.3 and mixed-case partner IDs normalized before graph assembly).
  5. `partner_onboarding_2026.sqlite` (SQLite database with three tables: `onboarding_probes` recording observed 2026 probe links from 300 newly provisioned 2027 partners `N27-001..N27-300` into core nodes, `tranche_capacity_2027` giving each new partner's `tranche_code` (`TRANCHE_1`/`TRANCHE_2`) and scheduled 2027 target degree `target_degree_2027`, and `partner_directory_2026` listing the 3,200 registered core partners).
  6. `deployment_blueprints_2027.xlsx` (multi-sheet Excel register via `postprocess.py` holding archived `Draft_Jul2026` and binding `Ratified_Nov2026` tabs with PEP-2027 gate thresholds, `BP-1..BP-8` eligibility mapping, and CHF capital budgets).
  7. `PEP-2027_platform_expansion_policy.pdf` (Word-exported PDF via `officepdf.py`, 3 pages: defines exact operational estimands WHAT, eligibility rules, `>=` boundary rules, and `BP-1..BP-8` blueprint authorization mapping; zero asymptotic or estimator formulas and zero method names).
  8. `kronos7_2025_capacity_review.pdf` (Word-exported PDF via `officepdf.py`, 2 pages: historical 2025 retrospective capacity review explicitly marked non-binding background; no 2027 blueprint ranking).
  9. `kronos7_changelog_2026.txt` (plain-text 2026 platform release log mixing routine operational releases `v7.1.0..v7.4.2` with `revision_utc` benchmark superseding, `PRE_LAUNCH_TRIAL` staging tagging, `posting_seq` quarterly restatements, and `DECOMMISSIONED` link archival).
  10. `allocation_correspondence_dec2026.txt` (short internal email thread between Priscilla Stadelmann and Silvia Ritter confirming `Ratified_Nov2026` supersedes `Draft_Jul2026` and confirming January 1, 2027 effective deployment).
  11. `api_gateway_latency_2026.csv` (unlabelled distractor #1: 2026 monthly RPC latency percentiles across 16 European/Swiss edge gateways; never used by golden).
  12. `vendor_license_schedule_2026.xlsx` (unlabelled distractor #2: 2026 software license tiers, seat counts, and renewal dates for third-party database tooling; never used by golden).
Never filed: Zero mention of EigenPrism, Dicker, Janson, whitening, anti-aligned, REML, GCTA, Chamberlain, Wooldridge, Blundell-Griffith-Windmeijer, quasi-differenced, Hansen J, Arellano-Bond, CRE-NB, Bethe-Hessian, Non-Backtracking, Ihara-Bass, DC-SBM, Karrer-Newman, Louvain, disassortative, or spectral localization anywhere in `prompt.txt`, `PEP-2027`, or any pack file; zero asymptotic or estimation equations in `PEP-2027`; no data dictionary, readme, or manifest; no `TEST`/`CANCELLED`/`SANDBOX` status strings; no answer-key column.
Goldens: (1) `rheinbogen_2027_blueprint_decision.pptx` (8-slide 16:9 executive deck via `python-pptx` + `postprocess.py`, opening on Slide 1 with the exact `BP-1 (Atlas-Spine, CHF 8.4M)` authorization and rejected alternatives, followed by visual charts and audit tables covering signal ceiling, dynamic activity trajectory, partner-network load, blueprint eligibility, and alternative specifications); (2) `rheinbogen_2027_statistical_audit.xlsx` (6 domain-native live-formula tabs via `openpyxl` + `postprocess.py`: `Blueprint Determination`, `Signal Ceiling Analysis`, `Activity Feedback Panel`, `Partner Network Load`, `Alternative Specifications`, `Policy Definitions`; live formulas tying all three technical gates directly to unrounded inputs).
Free: Distractor row values, email wording, slide chart color palette and typography, and non-deciding partner display labels.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Full-feature population explainable variance share and irreducible error floor | hard | S1 | Population explainable variance share R^2_pop = 0.786 (band 0.640 to 0.810) and irreducible residual standard deviation sigma_irred = 6.05 score points (band 5.65 to 7.75) | 25.0 |
| Independent step 2: Quarterly dynamic activity feedback elasticity and five-quarter compounding trajectory | hard | S2 | Structural feedback elasticity gamma = 0.599 (band 0.510 to 0.642) and five-quarter cumulative activity trajectory M_5q = 41.05 standardized units (band 31.00 to 47.80) | 25.0 |
| Independent step 3: Projected 2027 internal versus cross-tranche partner interaction load | hard | S3 | Projected internal within-tranche interactions E_within = 63.0 links (band 48.0 to 65.0) and cross-tranche interactions E_between = 273.1 links (band 215.0 to 287.0), giving cross-to-internal ratio 4.34 (band 4.20 to 5.15) | 25.0 |

Pair test: Every figure of Step 1 is invariant to S2 and S3; every figure of Step 2 is invariant to S1 and S3; every figure of Step 3 is invariant to S1 and S2. Dropping S1 alone flips Gate_Scale to DEFERRED (0.000 < 0.55) and authorizes BP-5 (CHF 5.9M), earning 60; dropping S2 alone flips Gate_Load to Base-Cluster (17.68 < 30.0) and authorizes BP-3 (CHF 6.8M), earning 60; dropping S3 alone flips Gate_Fabric to Intra-Tranche Shards (1.01 < 2.50) and authorizes BP-2 (CHF 7.6M), earning 60; every pair dropped earns 35 (call wrong).
Combine: PEP-2027 maps Gate_Scale = R^2_pop (0.786 in [0.55, 0.90) -> DATA_SCALE AUTHORIZED), Gate_Load = M_5q (41.05 in [30.0, 55.0) -> Elastic-Cluster), and Gate_Fabric = E_between / E_within (4.34 in [2.50, 8.50) -> Cross-Tranche Spine) directly into the ratified blueprint table in `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`), selecting Blueprint BP-1 (Atlas-Spine, CHF 8.4M); Combine mappings feed the Final Recommendation (15 pts) and are never graded as cross-step figures.
Points shape: Recommendation 15.0, Step 1 25.0 (2 items at 12.5), Step 2 25.0 (2 items at 12.5), Step 3 25.0 (2 items at 12.5), Instruction Following 10.0; total 100.0; largest single item 12.5 (< 20); one hard step lost 60, two lost 35, reflex route 10.

## Alternative paths

Valid routes: (1) Step 1 via Wishart-adjusted unlabeled-whitened ML (R^2_pop=0.789, sigma_irred=6.00), minimax EigenPrism (0.770, 6.23; exact Wishart QP minimax 0.802, 5.73), Ledoit-Wolf or OAS whitened REML (0.786, 6.06), 2-block whitened REML (0.793, 5.94), or whitened Method-of-Moments Dicker (2014) Eq. 3 (0.675, 7.35; unadjusted 0.748, 6.47) and Haseman-Elston OLS (0.644, 7.69), all inside band and landing DATA_SCALE AUTHORIZED; (2) Step 2 via 1-step or 3-step Wooldridge multiplicative GMM (gamma=0.583/0.600, M_5q=38.89/41.22), 9-moment log(Y+1) Wooldridge/CUE GMM (0.595 to 0.599, 40.54 to 41.02), raw-lag Wooldridge 2-step GMM (0.640, 47.55), extended/capped/rank/trimmed Wooldridge GMM (M_5q 40.46 to 41.53), BGW scaled-ratio GMM (0.513 to 0.571, M_5q 31.59 to 37.50), or 2-component Gaussian-mixture ZINB-CRE, all inside band and landing Elastic-Cluster; (3) Step 3 via Bethe-Hessian H(+/-r) across r-multipliers 0.85..1.15 or sqrt(d), tau-regularized Laplacian + DC-SBM EM, Non-Backtracking Ihara-Bass + DC-SBM EM, exact Belief Propagation or converged 200-iteration mean-field EM, Karrer-Newman hard greedy DC-SBM profile MLE (ratio up to 5.15), or 2027 combined-network global/IPF stub-volume scaling (E_within 48.3 to 52.7, E_between 216.3 to 231.4, ratio 4.34 to 4.54), all inside band and landing Cross-Tranche Spine; every valid combination authorizes Blueprint BP-1 (Atlas-Spine, CHF 8.4M).
Wrong approaches: (1) Rigorous standard workflow: raw-X isotropic GCTA/REML on the p > n labeled benchmark (R^2_pop=0.000, sigma_irred=12.89 -> DEFERRED), Conditional Fixed-Effects Poisson on the T=4 count panel (gamma=0.243, M_5q=17.68 -> Base-Cluster), and Louvain modularity + DC-SBM plug-in on the core graph (ratio=1.01 -> Intra-Tranche Shards), authorizing Blueprint BP-6 (Lean-Base-Shard, CHF 4.6M); ruled out by the +50.9-nat whitened REML marginal likelihood gain, sequential H_{t-2} moment Hansen J tests, and Bethe-Hessian negative-eigenvalue / DC-SBM profile likelihood dominance; (2) Direct raw / parametric-CRE workflow: LOOCV/GCV Ridge (0.297 -> DEFERRED; 5-fold CV-Ridge 0.126 raw / 0.303 whitened) or whitened LOOCV/GCV Ridge (0.415 -> DEFERRED), Pooled NB (gamma=0.957, M_5q=358.26 -> Surge-Cluster) or 15-node GH Poly3 CRE-NegBin (gamma=0.712, M_5q=64.08 -> Surge-Cluster), and Configuration model (1.01) or Local-Heuristic GBDT (1.05 -> Intra-Tranche Shards), authorizing Blueprint BP-7 (Lean-Surge-Shard, CHF 7.8M) or BP-4 (Surge-Spine, CHF 10.6M).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed labeled benchmark (400x460), unlabeled stream (12,000x460), finalized count panel (45,000 rows), and active partner graph | assembly-reconciliation | PEP-2027 §2, `kronos7_changelog_2026.txt`, `partner_onboarding_2026.sqlite` | exact row and entity counts | method shortcut: leaves unverified rows, staging accounts, superseded postings, or decommissioned edges in the sample | - | Instruction following (ungraded sub-step) |
| R2a | Population explainable variance share R^2_pop = 0.786 across all 460 features | modeling | PEP-2027 §3.1, `labeled_benchmark_2026.csv`, `production_feature_stream_2026.csv` | R^2_pop 0.640 to 0.810 | method shortcut: raw-X GCTA/REML gives 0.000; LOOCV/GCV Ridge gives 0.297; whitened LOOCV/GCV Ridge gives 0.415; Lasso and top-56 PCR give 0.000 | R1 | Step 1 result |
| R2b | Irreducible residual standard deviation sigma_irred = 6.05 score points across all 460 features | modeling | PEP-2027 §3.1, `labeled_benchmark_2026.csv`, `production_feature_stream_2026.csv` | sigma_irred 5.65 to 7.75 | method shortcut: raw-X GCTA/REML gives 12.89; LOOCV/GCV Ridge gives 10.80; whitened LOOCV/GCV Ridge gives 9.85 | R1 | Step 1 result |
| R3a | Structural quarterly activity feedback elasticity gamma = 0.599 | forecasting | PEP-2027 §3.2, `account_activity_panel_2026.csv` | gamma 0.510 to 0.642 | dismissed own evidence: Conditional FE Poisson gives 0.243; CRE-Poisson gives 0.270; Linear AB gives 0.316; Poly3 CRE-NB gives 0.712; Pooled NB gives 0.957 | R1 | Step 2 result |
| R3b | Five-quarter cumulative standardized activity trajectory M_5q = 41.05 | forecasting | PEP-2027 §3.2, `account_activity_panel_2026.csv` | M_5q 31.00 to 47.80 | dismissed own evidence: Conditional FE Poisson gives 17.68; CRE-Poisson gives 18.51; Linear AB gives 20.15; Poly3 CRE-NB gives 64.08; Pooled NB gives 358.26 | R1 | Step 2 result |
| R4a | Projected 2027 internal within-tranche interactions E_within = 63.0 links for incoming partners | uncertainty | PEP-2027 §3.3, `core_interaction_graph_2026.tsv`, `partner_onboarding_2026.sqlite` | E_within 48.0 to 65.0 | stopped at the first story: Configuration model gives 128.2; unregularized both-ends Laplacian gives 127.7; Local-Heuristic GBDT gives 114.7 | R1 | Step 3 result |
| R4b | Projected 2027 cross-tranche interactions E_between = 273.1 links (ratio 4.34) for incoming partners | uncertainty | PEP-2027 §3.3, `core_interaction_graph_2026.tsv`, `partner_onboarding_2026.sqlite` | E_between 215.0 to 287.0 (ratio 4.20 to 5.15) | stopped at the first story: Configuration model gives 129.0 (ratio 1.01); Louvain gives ratio 1.01; unregularized both-ends Laplacian gives 128.6; GBDT gives 120.9 | R1 | Step 3 result |
| R6 | 2027 KRONOS-7 deployment authorization: Blueprint BP-1 (Atlas-Spine, CHF 8.4M) from Gate_Scale AUTHORIZED (0.786), Gate_Load Elastic-Cluster (41.05), and Gate_Fabric Cross-Tranche Spine (4.34) | synthesis | PEP-2027 §4, `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`) | exact blueprint code BP-1 (Atlas-Spine, CHF 8.4M) | method shortcut: rigorous standard route authorizes BP-6 (CHF 4.6M); direct raw route authorizes BP-7 (CHF 7.8M) | R2a, R2b, R3a, R3b, R4a, R4b | Final Recommendation |

Carry-forward: Step 1 owns R2a and R2b (F1_r2_pop, F1_sigma_irred, moved only by S1); Step 2 owns R3a and R3b (F2_gamma, F2_m5q, moved only by S2); Step 3 owns R4a and R4b (F3_e_within, F3_e_between, moved only by S3); R6 is the Final Recommendation combining all three gates into discrete blueprint BP-1 (never graded as a cross-step figure).

## Hidden factor record

No hidden factor: Every deciding gap is an analytical/methodological estimation theorem on clean, fully disclosed telemetry archives (anisotropic p > n high-dimensional signal-floor recovery, T=4 multiplicative dynamic count panel identification under arbitrary unit heterogeneity, and sparse heavy-tailed mixed-sign DC-SBM spectral recovery); zero planted defects, zero hidden subgroups, and zero decoys exist anywhere in the pack.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry, panel, and graph archives | Missed | Right | Right |
| R2a Population explainable variance share R^2_pop | Missed | Missed | Right |
| R2b Irreducible residual standard deviation sigma_irred | Missed | Missed | Right |
| R3a Structural quarterly activity feedback elasticity gamma | Missed | Missed | Right |
| R3b Five-quarter cumulative activity trajectory M_5q | Missed | Missed | Right |
| R4a Projected 2027 internal within-tranche interactions E_within | Missed | Missed | Right |
| R4b Projected 2027 cross-tranche interactions E_between | Missed | Missed | Right |
| R6 2027 KRONOS-7 blueprint authorization (BP-1, CHF 8.4M) | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Disclosing one statistical phenomenon (unlabeled-covariance whitening in p > n, multiplicative dynamic count quasi-differencing, or sparse disassortative Bethe-Hessian spectral redemption) rescues 0 of 8 results on the coded one-step shortcut (whitened CV-Ridge, Linear AB on log(Y+1), or unregularized both-ends Laplacian) and at most 2 of 8 (the named step alone) even after full derivation, leaving 2 hard steps and R6 wrong.
Pair estimate: 10.0 on the v6 rubric for the careful-but-hurried rigorous standard route (35.0 if a frontier run solves one hard step cleanly and misses the remaining two plus the call; both well under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Blueprint schedule authority in `deployment_blueprints_2027.xlsx` | `Draft_Jul2026` archived schedule vs `Ratified_Nov2026` ratified schedule | `Ratified_Nov2026` | `PEP-2027` §1.3 and `allocation_correspondence_dec2026.txt` state `Ratified_Nov2026` supersedes `Draft_Jul2026` |
| SF2 | Step 1 labeled benchmark eligibility and deduplication | Include `PENDING_QA` rows or older `revision_utc` rows vs 400 `VERIFIED` rows at latest `revision_utc` per `account_eval_id` | 400 `VERIFIED` rows at latest `revision_utc` with non-null `telemetry_score_y` | `PEP-2027` §2.1 and `kronos7_changelog_2026.txt` exclude `PENDING_QA` holdouts and supersede earlier revisions |
| SF3 | Step 1 estimand: finite-sample predictive CV R^2 vs population explainable variance ceiling R^2_pop | Out-of-sample CV R^2 of a single fitted predictor (~0.30 to 0.42) vs population explainable variance share R^2_pop = Var(X^T beta) / Var(Y) and irreducible noise floor sigma_irred | Population explainable variance share R^2_pop = 0.786 and irreducible noise floor sigma_irred = 6.05 | `PEP-2027` §3.1 explicitly defines R^2_pop as the population linear signal ceiling achievable as training labels scale (not finite-sample n=400 predictive CV R^2) |
| SF4 | Step 1 covariance-whitening and variance-component estimator family | Sample unlabeled Sigma with Wishart debiasing vs Ledoit-Wolf / OAS shrinkage vs EigenPrism vs 2-block whitened REML | Wishart-adjusted whitened REML as primary; all 12 whitened variants agree | same call (all 12 whitened variants give R^2_pop in [0.770, 0.793] -> DATA_SCALE AUTHORIZED -> BP-1) |
| SF5 | Step 2 account panel eligibility and restated quarterly postings | Retain `PRE_LAUNCH_TRIAL` staging rows or duplicate postings vs 9,000 `PRODUCTION` accounts at latest `posting_seq` across `2025Q4..2026Q4` | 9,000 `PRODUCTION` accounts x 5 quarters = 45,000 finalized rows | `PEP-2027` §2.2 and `kronos7_changelog_2026.txt` exclude `PRE_LAUNCH_TRIAL` rows and specify latest `posting_seq` |
| SF6 | Step 2 structural feedback elasticity vs cross-sectional persistence and trajectory recursion | Pooled cross-sectional elasticity (0.957) vs within-account structural elasticity gamma in E[Y_{it} | H_{t-1}, eta_i] = eta_i delta_t (Y_{i,t-1} + 1)^gamma iterated 5 quarters from (eta_ref=2.5, mu_0=2.0) | Structural within-account gamma = 0.599 and exact 5-quarter cumulative sum M_5q = 41.05 | `PEP-2027` §3.2 explicitly defines gamma conditional on permanent unobserved account scale eta_i and defines M_5q as the exact 5-quarter sum starting from (eta_ref=2.5, mu_0=2.0, shift=1.0) |
| SF7 | Step 2 multiplicative sequential-moment GMM variant family | 1/2/3-step Wooldridge GMM vs minimal/extended/capped/rank/trimmed instruments vs 2-step BGW scaled-ratio GMM | 2-step Wooldridge GMM with standard instruments as primary; all 12 variants agree | same call (all 12 GMM variants give M_5q in [34.21, 41.53] -> Elastic-Cluster -> BP-1) |
| SF8 | Step 3 core interaction graph eligibility and ID normalization | Include `DECOMMISSIONED` edges or treat mixed-case IDs as distinct nodes vs uppercase-normalized `ACTIVE` undirected edges | Active uppercase-normalized core graph (3,200 registered nodes, GCC=2,753 nodes) | `PEP-2027` §2.3 and `kronos7_changelog_2026.txt` exclude `DECOMMISSIONED` edges and specify case-insensitive partner IDs |
| SF9 | Step 3 link-forecast link function and subgraph scope | GCC vs all non-isolated core nodes; Poisson link 1 - exp(-lambda) vs Bernoulli clip; Bethe-Hessian vs Non-Backtracking vs tau-Laplacian; EM vs greedy profile MLE | GCC + Bethe-Hessian H(+/-r) + Poisson DC-SBM EM as primary; all 12 variants agree | same call (all 12 DC-SBM variants give ratio in [4.31, 5.00] -> Cross-Tranche Spine -> BP-1) |
| SF10 | Step 3 incoming-partner degree basis | Use observed 2026 probe link counts (~14) vs scheduled 2027 target degrees `target_degree_2027` in `tranche_capacity_2027` | Scheduled 2027 target degrees `target_degree_2027` with roles inferred from `onboarding_probes` | `PEP-2027` §3.3 explicitly states 2026 probes identify partner behavioral roles while 2027 production pair rates scale by `target_degree_2027` |
| SF11 | Gate boundary inclusivity and intermediate rounding | Strict `>` vs `>=` at gate cutoffs; rounded vs unrounded ratio E_between / E_within | Inclusive lower bound `[L_lo, L_hi)` (`>=` moves up a tier); unrounded ratio into Gate_Fabric | `PEP-2027` §4.1 specifies `>=` and unrounded evaluation; golden sits far inside every tier (same call either way) |
| SF12 | 2025 capacity review PDF and distractor files | Use historical 2025 review benchmarks or latency/license tables vs exclude from 2027 blueprint calibration | Exclude 2025 historical review and both distractors | `kronos7_2025_capacity_review.pdf` is explicitly marked non-binding retrospective context; `PEP-2027` §1.2 restricts calibration inputs to the §2 archives |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Step 1 feature set and labeled/unlabeled archive sizes | 460 telemetry features (`FEAT_001..FEAT_460`), 400 verified labeled rows, 12,000 unlabeled rows | `labeled_benchmark_2026.csv`, `production_feature_stream_2026.csv`, `PEP-2027` §2.1 |
| Step 2 activity shift and reference trajectory parameters | shift c = 1.0, reference account scale eta_ref = 2.5, starting baseline mu_0 = 2.0, horizon 5 quarters | `PEP-2027_platform_expansion_policy.pdf` §3.2 |
| Step 2 finalized panel window | 5 consecutive quarters `2025Q4..2026Q4` (4 transition periods, 9,000 production accounts) | `account_activity_panel_2026.csv` and `PEP-2027` §2.2 |
| Step 3 incoming partner cohorts and target connectivity | 150 `TRANCHE_1` and 150 `TRANCHE_2` partners with scheduled `target_degree_2027` | `partner_onboarding_2026.sqlite` (`tranche_capacity_2027`) and `PEP-2027_platform_expansion_policy.pdf` §3.3 |
| Gate_Scale thresholds (`R^2_pop`) | `< 0.55` DEFERRED; `[0.55, 0.90)` AUTHORIZED; `>= 0.90` LEAKAGE_HOLD | `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`) and `PEP-2027` §4.1 |
| Gate_Load thresholds (`M_5q`) | `< 30.0` Base-Cluster; `[30.0, 55.0)` Elastic-Cluster; `>= 55.0` Surge-Cluster | `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`) and `PEP-2027` §4.1 |
| Gate_Fabric thresholds (`E_between / E_within`) | `< 2.50` Intra-Tranche Shards; `[2.50, 8.50)` Cross-Tranche Spine; `>= 8.50` Strict-Bipartite | `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`) and `PEP-2027` §4.1 |
| Blueprint eligibility table and CapEx budgets | `BP-1` (CHF 8.4M) through `BP-8` (CHF 3.2M), exact partition of all gate triples | `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`) and `PEP-2027` §4.2 |
| Step 1 whitened signal-floor estimators | R^2_pop = 0.786 (spread 0.0162 across 12 variants), sigma_irred = 6.05 (spread 0.28) | Estimator family spread measured in `generator/core.py` |
| Step 2 multiplicative count GMM estimators | gamma = 0.599 (spread 0.061), M_5q = 41.05 (spread 6.83) | Estimator family spread measured in `generator/core.py` |
| Step 3 sparse DC-SBM estimators | E_within = 63.0 (spread 6.0), E_between = 273.1 (spread 13.0), ratio = 4.34 (spread 0.664) | Estimator family spread measured in `generator/core.py` |

Variant battery: 12 variants of every modelled transport (Wishart-adjusted REML/ML, minimax/iterative EigenPrism, Ledoit-Wolf/OAS/jittered/subsampled/2-decimal whitening, and 2-block whitened REML in Step 1; 1/2/3-step Wooldridge GMM across minimal/standard/extended/capped/rank/trimmed/subsampled instruments and 2-step BGW scaled-ratio GMM in Step 2; Bethe-Hessian H(+/-r) across r-multipliers and sqrt(d), tau-regularized Laplacian across tau_mult 0.5..2.0, Non-Backtracking Ihara-Bass, Karrer-Newman hard greedy profile MLE, non-isolated graph scope, and smoothed EM in Step 3), all filing one answer: Blueprint BP-1 (Atlas-Spine, CHF 8.4M).

## Tried and rejected

- Architectures 1-14 (2026-10-20 to 2026-11-25): Earlier physical/logistics/fleet designs retired after platform runs or 2026-12-11/12-13 anti-template and closed-strategy audits (archived in `cards/task4.json` lineage).
- Architecture 15 (2026-12-14 to 2026-12-15, Aldercrest Statistical Systems Inc., MAR(1,1)-t + RMT/BBP + panel ARFIMA): Platform Response 1 scored 75.0/100 (REDESIGN), logging `R235`, `R236`, `R237`.
- Architecture 16 (2026-12-15 to 2026-12-16, Stichting Rijnwaard Statistiek, RASE-4 / MRS-2027: logistic AMP + KW NPMLE unseen signatures + Ledford-Tawn dual-channel tail): Platform Response 1 (1h 48m, 217 resources) scored 100/100 (REDESIGN), cracking Step 1 via `polyagamma` Hierarchical Bayes Gibbs + Laplace (`R239`), Step 2 via 2-component Poisson-rate mixture EM (`R240`), and Step 3 via Ledford-Tawn Hill after `MRS-2027` §3.3 telegraphed the `p^(1/eta)` power-law formula (`R241`). World, middle-band dial shell, and all three mechanisms permanently retired; re-rooted to Architecture 17.
- Arch 17 Candidate A (Heavy-tailed GI/G/c queue scaling): Rejected because a 2-hour frontier model with Python can bypass analytical Kingman/heavy-traffic approximations in 0.2s via discrete-event Monte Carlo simulation.
- Arch 17 Candidate B (Single-arm adaptive bandit stopping-time MLE bias): Rejected because under the Likelihood Principle an unflagged stopping time is mathematically unidentifiable from a static single-arm dataset.
- Arch 17 Candidate C (3-way simultaneous extreme tail `T = min(X, Y, Z)`): Rejected because it collapses structurally to 1D Hill estimation (`R241`).
- Arch 17 Candidate D (Confounded treatment X_{it} inside dynamic count panel): Rejected to keep Step 2 cleanly separated from closed strategy `OS-02` (unmeasured confounding / omitted-variable selection) by focusing purely on predetermined lagged count feedback `Y_{i,t-1}`.

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: Which scenarios make the call flip (`scenarios-flip`)
Weight: Allocation under a binding constraint (`allocation`)
Data-native sentence: Determine the 2027 KRONOS-7 deployment blueprint by estimating the full-feature explainable variance share and irreducible error floor, the dynamic quarterly activity feedback elasticity and five-quarter cumulative trajectory, and the projected internal versus cross-tranche interaction load for newly onboarding partners.
People: Priscilla Stadelmann, Silvia Ritter, Tessa Zollinger, Alexa Widmer, Harry Stauffer, Pius Bader (`guard.py names --geo CH --seed 4170`)

## Deep reasoning

Task type: scaling-laws (`general-statistics-data-science`)
Domain test: Every deciding step turns on a peer-reviewed mathematical-statistics theorem (Dicker / Janson-Barber-Candes unlabeled-whitened EigenPrism and REML signal-floor recovery in p > n anisotropic regression, Chamberlain / Wooldridge multiplicative quasi-differenced sequential-moment GMM in short T=4 overdispersed dynamic count panels, and Saade-Krzakala-Zdeborova Bethe-Hessian H(+/-r) spectral redemption + Karrer-Newman Poisson DC-SBM EM on sparse heavy-tailed mixed-sign networks); replacing statistical estimation nouns with non-statistical nouns breaks all three mechanisms.
Swap: Swapping Rheinbogen Analytics AG's high-dimensional signal-floor, dynamic count panel feedback, and sparse block-model interaction load to supply-chain or retail inventory counts destroys all three mathematical-statistics theorems.
Where the weight sits: Allocation across eight mutually exclusive capital deployment blueprints (`BP-1`..`BP-8`, CHF 3.2M to CHF 10.6M) driven by three independent technical feasibility and sizing gates.
Layer 1: Process-native institutional telemetry exports across 6 formats with latest-revision benchmark superseding (`revision_utc`), unverified QA holdouts (`PENDING_QA`), pre-launch staging accounts (`PRE_LAUNCH_TRIAL`), quarterly restatement sequence precedence (`posting_seq`), archived decommissioned links (`DECOMMISSIONED`), and superseded draft blueprint schedule (`Draft_Jul2026` vs `Ratified_Nov2026`).
Not one thing: Three fully independent archives (460-feature labeled+unlabeled CSVs, 9,000-account quarterly count panel CSV, 3,200-node core TSV + 300-node onboarding SQLite) each carry an independent hard mathematical-statistics stump opening a distinct PEP-2027 gate; losing any two drops the score to 35/100 and flips the authorized blueprint.
One-fact test: Naming any single statistical phenomenon leaves the other two hard steps and the blueprint authorization wrong, and each step's coded one-fact shortcut (whitened CV-Ridge on Step 1, Linear Arellano-Bond on log(Y+1) on Step 2, unregularized both-ends Laplacian on GCC on Step 3) keeps 0% of its step.
Not semantics: Every business definition, exclusion, formula recursion, and blueprint threshold is explicitly pinned in `PEP-2027` and `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`); the difficulty sits strictly in choosing statistically consistent estimators rather than reading a clause differently.
Not rule application: Applying the PEP-2027 blueprint table once the three statistical quantities are estimated is deterministic, while obtaining any of the three quantities requires solving a non-trivial statistical inference problem that standard CV, FE/CRE-NB, and Louvain/GBDT workflows get wrong even on perfectly clean data.
Estimand: Exact population quantities pinned in PEP-2027 §3 (R^2_pop and sigma_irred; structural gamma and 5-quarter trajectory M_5q; projected 2027 E_within and E_between partner links), mapped to one unique blueprint (`BP-1`, Atlas-Spine, CHF 8.4M).
No decoy: Zero planted defects, zero hidden subgroups, and zero decoy memos; the historical 2025 capacity review is explicitly scoped as non-binding background and neither distractor ranks blueprints.
No replay: No shipped document contains or previews any 2027 estimate, gate tier, or blueprint recommendation.
Pinned: Every population scope, reference parameter (c=1.0, eta_ref=2.5, mu_0=2.0), target degree column, inclusive `>=` cutoff, and blueprint mapping is filed once in `PEP-2027` and `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`).
Run forecast: Expected failure mode on frontier runs is method shortcut / self-confirming check (raw-X isotropic REML or CV-Ridge on p > n; Conditional FE Poisson, CRE-Poisson, or 15-node GH Poly3 CRE-NB on T=4 overdispersed counts; Louvain, unregularized Laplacian, or Local-Heuristic GBDT on sparse mixed-sign graphs), landing on BP-6, BP-7, or BP-4 with score 10/100 to 35/100.
Strategy label: own (`unlabeled_whitened_highdim_signal_floor`, `multiplicative_dynamic_count_panel_gmm`, `sparse_disassortative_dcsbm_bethe_hessian`)
Lesson: Unlabeled-covariance-whitened high-dimensional signal-floor recovery, Chamberlain/Wooldridge multiplicative dynamic count panel GMM, and sparse heavy-tailed mixed-sign Bethe-Hessian DC-SBM spectral recovery.

## Data provenance

Source: Pure generative statistical process simulation in `task4/generator/pack.py` (fixed seeds 41701, 41702, 41703)
Behaves like the real thing: Each archive simulates an authentic statistical data-generating process (anisotropic 460-dimensional telemetry vector with anti-aligned signal subspace, bimodal heterogeneous institutional account activity with zero-inflated Gamma period shocks, and heavy-tailed Pareto-degree mixed assortative/disassortative partner network) plus process-native operational ETL traces (QA verification staging, revision stamps, quarterly posting restatements, decommissioned edge lifecycle).
Genuine patterns: (1) Strong 56-component anisotropic covariance structure across 460 telemetry features where predictive variance lives in the orthogonal 404-dimensional subspace; (2) Heavy right-skewed bimodal account activity distribution with 35% zero-activity shock quarters and compounding dynamic feedback (gamma=0.600) across 9,000 accounts; (3) Sparse heavy-tailed Pareto degree distribution (mean degree 4.94, 594 degree-1 leaves) combining an assortative core block (Role 2) with a strongly disassortative pair (Roles 0 and 1) across 3,200 nodes; (4) Realistic regional RPC latency profiles and vendor software license schedules in unlabelled distractors.
Problems by process: Benchmark QA staging (`PENDING_QA` blank targets) and revision superseding (`revision_utc`), pre-launch staging accounts (`PRE_LAUNCH_TRIAL`) and quarterly posting restatements (`posting_seq`), decommissioned network edges (`DECOMMISSIONED`) and mixed-case partner identifiers, and superseded July 2026 draft blueprint schedule (`Draft_Jul2026`).
Breadth: 400 verified labeled records and 12,000 unlabeled feature rows across 460 predictors; 9,000 finalized accounts across 5 quarters (45,000 finalized rows, 46,670 raw); 3,200 core partner nodes and 300 incoming Tranche-1/Tranche-2 partner nodes with ~4,200 onboarding probes; 12 usable files across 6 formats.

## Template check

Chain signature: assembly-reconciliation -> modeling -> validation -> forecasting -> uncertainty -> synthesis
Question form: other (opening_move: question-first, second-sentence opener: put, deliverables: pptx+xlsx)
Nearest build: `template_check.py` PASS (0 BLOCK, 0 WARN); `guard.py` PASS (0 BLOCK, nearest driver 0.06); `skeleton.py` PASS (severity none, 0 overlapping lessons/mechanisms/moves).

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C4: `PEP-2027` §2 pins 400 `VERIFIED` labeled benchmark rows, 12,000 unlabeled feature rows, 9,000 `PRODUCTION` accounts across 5 quarters, and 3,200 active core partners plus 300 Tranche-1/Tranche-2 incoming partners. |
| 2. Unit of account | C4: Dimensionless variance share R^2_pop and score-point SD sigma_irred (Step 1), dimensionless elasticity gamma and standardized activity units M_5q (Step 2), and expected undirected 2027 pairwise interaction links (Step 3). |
| 3. Attribution window | C1: Historical archives close cleanly on 2026-12-31 (`2025Q4..2026Q4` for the quarterly panel); 2027 rollout begins 2027-01-01 with zero straddling periods. |
| 4. As-of dating | C4: As-of date 2026-12-31 filed in `PEP-2027` §1 and `metadata.json`; every pack timestamp falls on or before 2026-12-31. |
| 5. Version basis | C4: `Ratified_Nov2026` tab supersedes `Draft_Jul2026`; latest `revision_utc` supersedes earlier benchmark extracts; latest `posting_seq` supersedes earlier quarterly postings. |
| 6. Denominator | C4: Step 1 uses full target variance Var(Y); Step 2 sums exactly 5 forward quarters from (eta_ref=2.5, mu_0=2.0); Step 3 evaluates all C(150,2)*2 = 22,350 within-tranche pairs and 150*150 = 22,500 cross-tranche pairs. |
| 7. Weighting | C1: Equal observation weight across settled benchmark records, production accounts, and active partner pairs per `PEP-2027` §3. |
| 8. Window length | C4: Full settled archives (all 400 labeled + 12,000 unlabeled rows, all 5 quarters `2025Q4..2026Q4`, full 2026 active core graph and onboarding probes); 95% subsampling converges (C1). |
| 9. Boundary inclusivity | C1/C4: `PEP-2027` §4.1 specifies inclusive lower bounds `[L_lo, L_hi)` (`>=` steps up); every golden value sits comfortably inside its tier. |
| 10. Rounding path | C4: `PEP-2027` §4.1 evaluates gates on unrounded quantities (`E_between / E_within` computed before display rounding); display rounding applies only to final tables. |
| 11. Tie-break | C4: Inclusive lower bound `>=` assigns exact cutoffs to the upper tier; no golden figure or valid variant approaches any threshold. |
| 12. Maturity and censoring | C1: All settled 2026 observations are fully resolved at 2026-12-31; `PENDING_QA` and `PRE_LAUNCH_TRIAL` staging records are explicitly excluded. |
| 13. Order of operations | C4: `PEP-2027` §2-§4 specifies eligibility filtering and deduplication before estimation, unlabeled covariance estimation before whitening, active-link filtering before spectral/DC-SBM fitting, and unrounded gate classification into `BP-1..BP-8`. |
| 14. Row order | C1: All three estimators (whitened REML/EigenPrism, Wooldridge GMM, Bethe-Hessian DC-SBM EM) are permutation-invariant; asserted in `checks.py`. |
| 15. Duplicate resolution | C4: Latest `revision_utc` per `account_eval_id` in `labeled_benchmark_2026.csv`; latest `posting_seq` per `(account_id, fiscal_quarter)` in `account_activity_panel_2026.csv`; unique undirected edge deduplication in `core_interaction_graph_2026.tsv`. |
| 16. Identity normalisation | C4: Case-insensitive uppercase normalization of partner IDs (`RBA-XXXXX`, `N27-XXX`) across `core_interaction_graph_2026.tsv` and `partner_onboarding_2026.sqlite` per `PEP-2027` §2.3. |
| 17. Netting against gross | C4: All three gates evaluate gross non-negative structural quantities with no cross-gate netting under `PEP-2027` §4. |
| 18. Dimensional units | C4: Feature vectors share native standardized production scale across labeled and unlabeled CSVs; activity counts are integer quarterly events; target degrees are expected 2027 undirected degree counts. |
| 19. Code and status semantics | C4: `PENDING_QA`, `PRE_LAUNCH_TRIAL`, and `DECOMMISSIONED` statuses explicitly excluded per `PEP-2027` §2 and `kronos7_changelog_2026.txt`. |
| 20. Integerisation | C1: Expected link counts reported to 1 decimal place and trajectory units to 2 decimal places; blueprint choice is discrete (`BP-1`) with wide margins. |
| 21. Clause scope | C4: `PEP-2027` applies exclusively to the January 2027 KRONOS-7 expansion; `kronos7_2025_capacity_review.pdf` is explicitly retrospective background. |
| 22. Forward window contents | C4: `PEP-2027` §3.2-§3.3 pins the 5-quarter forward trajectory recursion and the exact 300-partner (`TRANCHE_1` + `TRANCHE_2`) 2027 onboarding cohort. |

## Literal reader

Executing `prompt.txt` alongside `PEP-2027_platform_expansion_policy.pdf`, `deployment_blueprints_2027.xlsx` (`Ratified_Nov2026`), `kronos7_changelog_2026.txt`, and `allocation_correspondence_dec2026.txt` word for word produces: (1) 400 verified labeled rows + 12,000 unlabeled rows -> R^2_pop = 0.786, sigma_irred = 6.05 -> Gate_Scale AUTHORIZED; (2) 9,000 finalized production accounts across 2025Q4..2026Q4 -> gamma = 0.599, M_5q = 41.05 -> Gate_Load Elastic-Cluster; (3) 3,200 active core nodes + 300 onboarding partners -> E_within = 63.0, E_between = 273.1, ratio = 4.34 -> Gate_Fabric Cross-Tranche Spine; (4) ratified blueprint authorization `BP-1 (Atlas-Spine, CHF 8.4M)`. Every literal reading lands cleanly on BP-1; no unpinned fork remains.

## Prompt contract

Keep in any voice rewrite: the decision question (2027 KRONOS-7 deployment blueprint authorization for Rheinbogen Analytics AG under Platform Expansion Policy PEP-2027), the high-level requirement for the PEP-2027 technical gate forecasts and supporting estimates from the 2026 operating records (letting PEP-2027 Section 3 pin the six specific population estimands rather than enumerating analytical outputs in the prompt), and both deliverable types (slide deck and Excel workbook). Never add: any prescribed analytical sub-metric list, any method or estimator name, any hint or warning, any rounding instruction, any attached file name, any persona/role/meeting, any data count, or any ampersand/non-ASCII symbol.

## Frontier check

Precedents: R2 (`N30`, `N35`), R3 (`N01`, `N02`), R4 (`N29`); checked `precedents.json` through `R241` (including Arch 16 reflexes `R239`-`R241`) and `skeleton.py closed` (`OS-01`..`OS-55`); zero overlap across all three mechanisms.
Shallow path checks: Raw-X GCTA/REML, LOOCV/GCV Ridge, whitened CV-Ridge, CV-Lasso, top-56 semi-supervised PCR, Conditional FE Poisson, RE Gamma-Poisson, Poly3 CRE-Poisson, Linear Arellano-Bond, 15-node GH Poly3 CRE-NegBin, Pooled NB, Louvain modularity, Configuration model, Assortative Laplacian, unregularized both-ends Laplacian, Adjacency spectral clustering, and Local-Heuristic GBDT all fail their gate and yield wrong blueprints (10/100 on all 6 combined rival routes).
Assumption made false: (1) That low finite-sample CV R^2 or raw-X isotropic GCTA/REML certifies a low population signal ceiling when beta anti-aligns with dominant feature PCs; (2) That Conditional FE Poisson, Linear AB on log(Y+1), or flexible parametric CRE-NegBin is consistent under predetermined lagged counts with bimodal heterogeneity and zero-inflated Gamma period shocks; (3) That Louvain modularity, unregularized spectral embeddings on the GCC, or Local-Heuristic GBDT recovers mixed assortative/disassortative block rates on sparse heavy-tailed networks.
Forcing: Every golden variant across all 12 full-chain specs holds BP-1 (Atlas-Spine, CHF 8.4M) with 3.4x to 48.6x family-spread margin on every gate; every shortcut crosses a gate boundary to a distinct wrong blueprint.
Noun swap: Fails swap test (pure mathematical-statistics estimation theorems).
Run routes: All 6 routes (`reflex`, `rigorous`, `calibrated`, `cutoff`, `generous`, `hedge`) plus direct raw coded in `core.py`; every single one misses BP-1 and earns 10/100.
Validation handles: Whitened-vs-raw REML marginal log-likelihood (+50.9 nats), sequential H_{t-2} moment Hansen J over-identification test (10.33/7), and Bethe-Hessian negative-eigenvalue count + Poisson DC-SBM profile log-likelihood gain.
Forward window: January 2027 KRONOS-7 deployment (scaled label ceiling, 5-quarter forward activity trajectory, and 2027 Tranche-1/Tranche-2 partner link load).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Unlabeled-whitened p > n signal-floor recovery (EigenPrism / Whitened REML) | Raw-X isotropic GCTA/REML or LOOCV/GCV Ridge/Lasso/PCR estimates population explainable variance (`N30`, `N35`) | Unlabeled 12,000-row feature covariance `production_feature_stream_2026.csv` delivering +50.9-nat whitened REML marginal log-likelihood gain | none | kept |
| Chamberlain/Wooldridge multiplicative dynamic count panel GMM | Conditional FE Poisson, Pooled NB, Linear AB, or parametric Poly3 CRE-NB recovers structural feedback elasticity (`N01`, `N02`) | Sequential lagged H_{t-2} quasi-differenced Hansen J over-identification test (J=10.33/7) inside `account_activity_panel_2026.csv` | none | kept |
| Bethe-Hessian H(+/-r) + Poisson DC-SBM EM on sparse mixed-sign graph | Louvain modularity, unregularized Laplacian, Configuration model, or Local-Heuristic GBDT predicts incoming-partner cross-tranche load (`N29`) | Exact negative eigenvalues of Bethe-Hessian H(+/-r) and DC-SBM profile log-likelihood gain inside `core_interaction_graph_2026.tsv` + `partner_onboarding_2026.sqlite` | none | kept |
| Heavy-tailed GI/G/c queue scaling | Analytical heavy-traffic scaling formula | Bypassable in 0.2s via Python discrete-event simulation | bypassable | dropped |
| Single-arm adaptive bandit stopping-time MLE bias | Standard sample mean on adaptive stopping | Mathematically unidentifiable under Likelihood Principle without stopping-rule metadata | unidentifiable | dropped |

## Stump factorial

Reflex route: Raw-X isotropic GCTA/REML (0.000 -> DEFERRED) + Conditional FE Poisson (17.68 -> Base-Cluster) + Louvain modularity (ratio 1.01 -> Intra-Tranche Shards) -> Blueprint BP-6 (Lean-Base-Shard, CHF 4.6M), earns 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | Raw-X isotropic GCTA/REML | `N30`, `N35` (+50.9-nat whitened REML log-likelihood gain) | moves call: Gate_Scale=0.000 (DEFERRED) -> BP-5 (CHF 5.9M), 60 pts | still wrong: Gate_Scale=0.786, rest wrong -> BP-3/BP-6, 35 pts | no (Whitened CV-Ridge gives R^2=0.416 < 0.55, DEFERRED, 0% of Step 1) |
| S2 | stump | Conditional FE Poisson | `N01`, `N02` (Sequential H_{t-2} Hansen J=10.33/7) | moves call: Gate_Load=17.68 (Base-Cluster) -> BP-3 (CHF 6.8M), 60 pts | still wrong: Gate_Load=41.05, rest wrong -> BP-5, 35 pts | no (Linear AB on log(Y+1) gives gamma=0.316, M_5q=20.15 < 30.0, 0% of Step 2) |
| S3 | stump | Louvain modularity | `N29` (Bethe-Hessian H(+/-r) negative spectrum + DC-SBM likelihood) | moves call: Gate_Fabric=1.01 (Intra-Tranche Shards) -> BP-2 (CHF 7.6M), 60 pts | still wrong: Gate_Fabric=4.34, rest wrong -> BP-6, 35 pts | no (Unregularized both-ends Laplacian on GCC gives ratio=1.01, 0% of Step 3) |

## Open members

Direct route: LOOCV/GCV Ridge (0.297 -> DEFERRED) + Pooled NB (M_5q=358.26 -> Surge-Cluster) + Configuration model (ratio=1.01 -> Intra-Tranche Shards) -> Blueprint BP-7 (Lean-Surge-Shard, CHF 7.8M).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Gate_Scale | 0.236 above 0.55 / 0.114 below 0.90 | 0.0162 | 0.000 (DEFERRED) | 0.297 (DEFERRED) | S1 |
| Gate_Load | 11.05 above 30.0 / 13.95 below 55.0 | 6.83 | 17.68 (Base-Cluster) | 358.26 (Surge-Cluster) | S2 |
| Gate_Fabric | 1.836 above 2.50 / 4.164 below 8.50 | 0.664 | 1.007 (Intra-Tranche Shards) | 1.007 (Intra-Tranche Shards) | S3 |

## Leak review

Mechanical sweep (`leak.py task4`, 2026-12-16): 0 LEAK, 7 routine REVIEW items; Pass 2 isolated `leak-reader` verdict: `CLEAN` (zero answer leaks, zero method leaks, zero candidate rankings). Disposition of every mechanical REVIEW line:
1. `allocation_correspondence_dec2026.txt` (Sweep 1 text file): harmless - authentic Dec 8-14, 2026 internal pre-committee email thread between Silvia Ritter and Priscilla Stadelmann confirming `Ratified_Nov2026` supersedes `Draft_Jul2026`, `kronos7_2025_capacity_review.pdf` is non-binding historical background, and switch POs wait for Jan 5 committee sign-off; neither describes data nor hints at any method or answer.
2. `kronos7_changelog_2026.txt` (Sweep 1 text file & Sweep 4 ordinary words `standard, partner, account, onboarding`): harmless - authentic Basel Platform Engineering 2026 release changelog (`v7.1.0`-`v7.4.2`) mixing routine operational changes with pipeline schema provenance; ordinary operational nouns only, zero method vocabulary.
3. `PEP-2027_platform_expansion_policy.pdf` (Sweep 3 figure `8.4` & Sweep 4 ordinary words `standard, linear, labeled, feature, dynamic, partner`): harmless - `8.4` is one of the eight ratified blueprint capital budgets (`BP-1` through `BP-8`, CHF 3.2M-10.6M) listed neutrally in Table 2 without scoring or ranking; Sweep 4 terms are routine domain nouns defining the operational estimands WHAT without naming any statistical estimator or trick.
4. `deployment_blueprints_2027.xlsx` (Sweep 9: 8 ISO dates `2027-01-01`): harmless - scheduled `Effective_Date` (`2027-01-01`) for `BP-1` through `BP-8` on `Ratified_Nov2026` prepared as of 2026-12-31.
5. `vendor_license_schedule_2026.xlsx` (Sweep 9: 22 ISO dates `2027-01-31`..`2027-12-15`): harmless - scheduled 2027 annual contract `Renewal_Date` entries on an out-of-scope operational distractor prepared as of 2026-12-31.

