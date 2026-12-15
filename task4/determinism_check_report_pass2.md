# Determinism Audit Report — `task4` (Pass 2, Holistic Audit v6 `determinism` Mode)

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **Audit workspace**: `/tmp/holistic-task4-determinism-7vdz700b` (created `2026-12-15T15:17:56`, mode `determinism`, client text `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`, 12 input files)
- **Manifest MD5s**:
  - `prompt.txt`: `552f5a2f8d03b175d930b99f46e94266`
  - `target.zip`: `d65bff1ec87afd6a4e75f0ccd4a3d45e`
  - `submission.md`: `56cc548f2a39228e59d66f157e2878ea`

## Audit Summary Lines (Holistic Audit v6)

- **correctness**: `correct`
- **figures_checked**: 58 (all 6 headline forecasts, all 4 gate/dial indices, all 6 stated bands, all archive conformation counts, all Step-by-Step hurried/diagnostic/corroboration figures, all 6 Alternatives-box valid routes, and both Alternatives-box wrong approaches)
- **mismatches**: 0 on deciding figures, headline forecasts, bands, conformation counts, Step-by-Step hurried/diagnostic claims, and wrong approaches. One minor non-load-bearing `0.05` (`0.3%`) discrepancy noted in Alternatives box valid route 5 (`Weibull plotting positions i/(N+1)` at `q = 0.975`: strict `i/(N+1)` under the author's own `T_(n-k)` threshold indexing gives `15.56` and inclusive gives `15.50`, whereas `15.51` corresponds to `(i - 0.5)/(N + 1)`; all three stay dead-center in `[11.50, 17.00]` and Band-2).
- **decision_reproduces**: `true` (`Gate_Cls`: Band-2 Elevated, `Gate_Nov`: Band-2 Expanded, `Gate_Tail`: Band-2 Active-Breaker, `Dial_Sys`: Dial-B Elevated Monitoring; `I_sys = 6.73`)
- **determinism**: `pinned`
- **unpinned_forks**: none
- **giveaways**: none (verified across all 12 input files, including PDF text/tables, XLSX formulas/values, JSON, TXT, CSV, TSV, and SQLite metadata; substring `amp` matched only ordinary words `timestamp`/`timestamps`/`sampled`; 100% of action vocabulary is verbatim in shipped inputs)
- **template_closeout_rule8**: `pass` (zero internal generator boilerplate — no `F1`/`F2`/`F3` checklists, drop-one lattice, Cartesian method grid, or `0/N flips` text in any answer block)
- **improve** (non-blocking polish notes):
  1. *Part B Step 7 margin-vs-spread note*: Zero defensible variants cross any gate or dial threshold, including the worst-case Cartesian combination of all valid variants (`I_sys in [5.31, 7.06]` vs `[5.10, 7.95)`). However, the worst-case gaps to cutoffs are `< 2x` the full cross-estimator spread on `Gate_Nov` (worst gap `1,561` vs spread `4,210`), `Gate_Tail` (worst gap `2.15` vs spread `5.16`), and worst-case Cartesian `I_sys` (worst gap `0.207` vs spread `1.748`). Per v6 Part B Step 7 this is a note only, not a determinism failure.
  2. *Alternatives box valid route 5*: Changing `15.51` to `15.56` matches strict Weibull `i/(N+1)` (`T_(n-k)` indexing) identically.
  3. *Diagnostic 3-component GMM seed*: Step 3.2 explicitly states `seed 41688` for Student-t MC and Step 1.2 states `seed 4160` for 5-fold CV, while the diagnostic 3-component GMM (`4.35`) omits its EM seed (`41688` reproduces `4.355 -> 4.35`; seeds `0` and `42` give `4.335` and `4.340`). Because all three primary estimators are 100% deterministic and GMM is only a rejected diagnostic, this is non-blocking.
  4. *Step 1.2 CV Ridge grid granularity*: On `L2 = 140`, every claimed figure (`log-loss 0.5338`, `cal_slope 0.958`, `beta_1 = 0.619`, `||beta||_2 = 1.581`) reproduces to 4 significant digits; on a finer penalty grid, `L2 = 160` lowers 5-fold CV log-loss by `0.00029` to `0.5335` (`cal_slope = 1.011`, `beta_1 = 0.590`, `||beta||_2 = 1.507`, `Gate_Cls = 0.89`, still Band-1).

---

## Step 0: Pre-flight

- **Answer present**: PASS. Final recommendation, supplementary questions, step-by-step solution (with explicit `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine` labels), and alternatives box are complete with concrete computed figures.
- **Inputs belong to this task**: PASS. `Stichting Rijnwaard Statistiek`, `RASE-4`, `MRS-2027 (Rev. 2)`, `VEL_SIG_01`, `Ratified_Dec2026`, `Provisional_Q2_2026`, `2026-12-31` cutoff, `2027-01-01` rollout, and all 12 filenames appear in the workspace inputs.

---

## Part A: Independent Derivation & Solution Correctness (Gates A & B)

### 1. Deciding Figures Comparison (Derived Independently Before Comparing)

| Deciding Quantity | Derived Value (Independent Code) | Author Value | Author Band | Agreement |
|---|---|---|---|---|
| **Committed Profile** | Band-2 (Elevated) / Band-2 (Expanded) / Band-2 (Active-Breaker) | Band-2 / Band-2 / Band-2 | — | Exact agree |
| **Committed Dial** | Dial-B (Elevated Monitoring) | Dial-B (Elevated Monitoring) | — | Exact agree |
| **`beta_1` (`VEL_SIG_01`)** | `0.94283` (Sur-Candès MLE-AMP, 45-node GH) | `0.943` | `0.915 to 0.971` | Exact agree |
| **`gamma` (`sd(X^T beta)`)** | `2.11203` (Sur-Candès MLE-AMP, 45-node GH) | `2.112` | `2.049 to 2.175` | Exact agree |
| **`Gate_Cls` (`beta_1 * gamma`)** | `1.99128` (`[1.55, 2.75)` -> Band-2) | `1.99` (Band-2) | — | Exact agree |
| **`U(2.0)` (Phase 1, +60k)** | `20,775.82` (Exact KKT ZTP-NPMLE `k<=18`, KKT `2.5e-11`) | `20,776` | `19,486 to 21,008` | Exact agree |
| **`U(3.0)` / `Gate_Nov` (+90k)** | `30,255.65` (`[24,000, 32,000)` -> Band-2) | `30,256` (Band-2) | `25,900 to 30,813` | Exact agree |
| **`eta` (upper-tail scaling)** | `0.799497` (Ledford-Tawn mid-rank Fréchet Hill, `q=0.975`) | `0.799` | `0.754 to 0.823` | Exact agree |
| **`E_dual` / `Gate_Tail` (/1M)** | `15.6066` (`[9.5, 21.0)` -> Band-2) | `15.61` (Band-2) | `11.50 to 17.00` | Exact agree |
| **`I_sys` (composite dial)** | `6.7333` unrounded (`6.7303` rounded; `[5.10, 7.95)` -> Dial-B) | `6.73` (Dial-B) | — | Exact agree |

### 2. Archive Conformation, Hurried Figures & Alternatives Box Verification (Rule 3)

- **Step 1 conformation & diagnostics**:
  - `benchmark_cohort_2026.csv`: `3,680` raw rows (`544` active `zero_mean_unit_variance` predictors matching `feature_registry_2026.json` in exact order; `VEL_SIG_01` primary), `280` `PROVISIONAL_BENCH` (all `label_y = NaN`), `200` duplicate earlier `extracted_utc` rows (43 label flips, 0 timestamp ties) -> **`3,200`** settled labelled rows (`kappa = p/n = 0.170000`, `y_mean = 0.45125`, covariance eigenvalues `[0.3515, 1.9767]` inside Marchenko-Pastur `[0.3454, 1.9946]` for isotropic `I_p`, off-diagonal corr SD `0.01764` vs `1/sqrt(3200) = 0.01768`).
  - Raw MLE (`L2 = 0`): `beta_0 = -0.46919` (`-0.469`), `beta_1 = 1.27684` (`1.277`), `||beta||_2 = 3.31624` (`3.316`), `Gate_Cls = 4.234` (Band-3). 5-fold CV (`seed = 4160`, `eval_id`-sorted): log-loss `0.72981` (`0.7298`), cal slope `0.34516` (`0.345`).
  - Ridge `L2 = 140`: 5-fold CV log-loss `0.53375` (`0.5338`), cal slope `0.95794` (`0.958`), `beta_1 = 0.61940` (`0.619`), `||beta||_2 = 1.58137` (`1.581`), `Gate_Cls = 0.9795` (Band-1).
  - Univariate logit on `VEL_SIG_01`: `beta_1 = 0.61484` (`0.615`).
  - AMP inversion (`L2 = 0`, 45-node GH, verified via 25/70-node GH and direct Monte Carlo): `alpha* = 1.35427` (`1.354`). Sweep `L2 = 0..180`: `beta_1 in [0.93367, 0.94283]` (`0.934..0.943`), `gamma in [2.07501, 2.11203]` (`2.075..2.112`). Valid route 1: `L2 = 50` gives `0.93808 / 2.09326 / 1.9636` (`0.938 / 2.093 / 1.96`), `L2 = 120` gives `0.93486 / 2.08059 / 1.9451` (`0.935 / 2.081 / 1.95`). Valid route 2 (column-standardized `ddof=1`): `0.93617 / 2.10898` (`0.936 / 2.109`).
- **Step 2 conformation & diagnostics**:
  - `signature_event_log_2026.csv`: `30,800` raw rows, `800` `REPLAY_SHADOW` excluded, `1,405` `LEG4-XXXXX` events (0 unmapped) mapped via `signature_crosswalk_2026.tsv` (`1,517` 1-to-1 entries; 596 of 1,197 distinct mapped codes recur later under `RW-`) -> **`30,000`** settled production events, `16,820` distinct signatures, `phi_1 = 12,418`, `phi_2 = 2,278`, `phi_3 = 1,218`, `phi_4 = 524`.
  - 50/50 chronological split (`n_1 = 15,000`, `S_1 = 9,757`): actual unseen in 2nd half = **`7,063`** (3 random 50/50 splits give `6,965–6,992`, confirming temporal stationarity). NPMLE `k<=18` predicts **`6,812.80`** (`6,813`); OSW Binomial SGT (`k=7, q=0.5`) predicts **`6,800.28`** (`6,800`).
  - Hurried/wrong claims: Heaps rarefaction NLS (40-pt linear `[3000, 30000]`) gives `R^2 = 0.99927`, 50/50 split `8,101` (vs `7,063`), `U(2.0) = 24,372.7` (`24,373`), `U(3.0) = 35,105.6` (`35,106`, Band-3); Chao-2009 gives `U(2.0) = 17,597.0` (`17,597`), `U(3.0) = 22,587.6` (`22,588`, Band-1); all-`k` ZTNB MLE collapses to Fisher log-series (`r -> 0`) at `U(3.0) = 17,182.4` (`17,182`, Band-1); raw alternating Good-Toulmin hits **`679,332`** at `k <= 11` and `-1.90e9` at `k <= 18`; linear Good-Turing `t * phi_1 = 37,254` (Band-3).
  - Valid routes 3 & 4 + corroboration: OSW Binomial SGT (`k_floor + 2 = 10, q = 1/(t+1)`) gives `20,201.1 / 28,012.1` (`20,201 / 28,012`); Efron-Thisted weighted NNLS (`k<=18, w=1/sqrt(phi_k)`) gives `20,771.4 / 30,243.9` (`20,771 / 30,244`); OSW Theorem 1 Poisson SGT (`r = 3.1265` at `t=2`, `2.0647` at `t=3`) gives `19,724.9 / 26,229.0` (`19,725 / 26,229`); all-`k` ZTP-NPMLE (`grid_min = 1e-5`, KKT `2.6e-4`) reaches `30,439` (converging toward author's `30,447` as `grid_min -> 0`).
- **Step 3 conformation & diagnostics**:
  - `dual_channel_stress_telemetry.sqlite`: `30,000` rows in `stress_2025_v1` divided by `100.0` (matching `stress_2026_v2` mean `77.72 vs 77.70` alpha, `75.52 vs 75.70` beta) + `30,000` native rows in `stress_2026_v2` = **`60,000`** paired windows; normal-score corr `0.46945` (`0.469`), Kendall tau `0.35334` (`0.353`).
  - Empirical `chi(u)`: `u = 0.90 -> 0.3960`, `0.95 -> 0.3240`, `0.98 -> 0.2683`, `0.995 -> 0.1767` (and `0.998 -> 0.1250`), while lower tail `chi_lower(u)` stays flat at `0.50–0.53` across `0.90–0.995` — confirming upper-tail asymptotic independence paired with lower-tail asymptotic dependence!
  - Hurried/wrong claims: Full-sample Student-t (`nu >= 2.0`, hits boundary `nu = 2.0, rho = 0.5853`) achieves `LL = 15,336.05` (`15,336.1`) vs Gaussian `LL = 7,468.43` (`7,468.4`); Student-t MC (`seed = 41688, 600,000` draws) reproduces **`95.00`** exactly (exact 1D quadrature `88.20`; seeds `12345` and `99999` give `100.00` and `80.00` — all Band-3); Kendall-tau Gumbel `86.91` (`86.91`); Gaussian copula `4.80` (`4.80`, `-51.0%` understatement of empirical joint exceedance at `u = 0.995`); Kendall-tau Survival-Gumbel `1.62` (`1.62`); BIC-winning 3-component GMM on normal scores (`BIC = 304,329` vs `K=2: 305,598`, `K=4: 304,434`) gives `4.355` (`4.35` at `seed = 41688`, fixed `z* = 3.540`).
  - Threshold sweep (`q = 0.960..0.990`, Fréchet Hill): `eta = 0.7937..0.8019` (`0.794..0.802`), `E_dual = 14.90..15.81` (`14.90..15.81`).
  - Valid routes 5 & 6: Unit-Pareto Hill (`q = 0.985`) gives `0.7830 / 13.97` (`0.783 / 13.97`); Unit-Fréchet log-log survival OLS (`q = 0.975`) gives `0.7795 / 13.25` (`0.779 / 13.25`); Weibull `i/(N+1)` at `q = 0.975` gives `15.56` strict (`15.50` inclusive; `(i-0.5)/(N+1)` gives `15.51`).
- **Combine & Wrong-Approach Composites**:
  - Wrong 1 (`CV Ridge L2=140 / Heaps / Student-t`): `Gate_Cls = 0.9795` (Band-1), `Gate_Nov = 35,106` (Band-3), `Gate_Tail = 95.00` (Band-3), `I_sys = 13.0045` (`13.00`, Dial-C). Exact match.
  - Wrong 2 (`MLE / Linear GT / Gaussian`): `Gate_Cls = 4.234` (Band-3), `Gate_Nov = 37,254` (Band-3), `Gate_Tail = 4.80` (Band-1), `I_sys = 8.6638` (`8.66`, Dial-C). Exact match.
- **Gate B vocabulary grep**: Every distinctive term in the final recommendation (`Band-2`, `Elevated`, `Expanded`, `Active-Breaker`, `Dial-B`, `Elevated Monitoring`, `Gate_Cls`, `Gate_Nov`, `Gate_Tail`, `VEL_SIG_01`, `MRS-2027`, `RASE-4`, `Stichting Rijnwaard Statistiek`) appears verbatim in `MRS-2027_monitoring_rule_standard.pdf`, `monitoring_dial_schedule_2027.xlsx`, and/or `feature_registry_2026.json`.

---

## Part B: Determinism, Strongest Rivals, Prompt Replay & Fork Table (Gates C, D, E)

### 1. Prompt-Instruction Replay & Literal Population Check (Part B Step 6 & Rule 4)

| Prompt Sentence | Literal Solver Action | Author Compliance |
|---|---|---|
| *"What 2027 monitoring rule profile and systemic escalation dial should Stichting Rijnwaard Statistiek activate for the RASE-4 rollout?"* | Apply ratified 2027 cutoffs (`MRS-2027` Sec. 4 & `Ratified_Dec2026`) to commit `Gate_Cls`, `Gate_Nov`, `Gate_Tail` bands and `Dial_Sys`. | Exact match (`Band-2 / Band-2 / Band-2`, `Dial-B`). |
| *"Estimate the population classifier signal sensitivity and dispersion, expected unseen anomaly signatures under the planned volume expansion, and rare dual-channel simultaneous breach exposure defined in the governing standard."* | Compute all 6 `MRS-2027` Sec. 3 population estimands (`beta_1`, `gamma`, `U(2.0)`, `U(3.0)`, `eta`, `E_dual`) on the exact Sec. 2 settled populations (`3,200` labelled cohort rows, `30,000` canonical production events, `60,000` conformed native stress windows). | Exact match; zero departure from literal populations or definitions. |
| *"Automated clearing gateways load a JSON configuration file holding the committed rule profile and forecasts, paired with an Excel calibration workbook backing up each figure."* | Produce UTF-8 JSON config (`MRS-2027` Sec. 5.1) + multi-tab live-formula Excel workbook (`MRS-2027` Sec. 5.2). | Exact match (`rijnwaard_monitoring_rule_2027.json` & `rijnwaard_statistical_calibration_2027.xlsx`). |

### 2. Strongest Non-Author Rivals Tested in Code (Rule 2)

1. **Step 1 — Exact Hierarchical Bayes MCMC (HMC + conjugate Gamma Gibbs, unpenalized primary `VEL_SIG_01`, `N(0, tau^2)` on 543 background features; ZERO AMP equations)**:
   - `seed = 42`: `beta_1 = 0.954`, `gamma = 2.109`, `Gate_Cls = 2.015` (Band-2, **inside both bands**).
   - `seed = 777`: `beta_1 = 0.937`, `gamma = 2.097`, `Gate_Cls = 1.970` (Band-2, **inside both bands**).
   - *(Note: Forcing a shared exchangeable `N(0, tau^2)` prior on `VEL_SIG_01` alongside the 543 weak background features shrinks `beta_1` to `0.706–0.724` / `Gate_Cls = 1.48–1.53`, but is decisively refuted by the data: `VEL_SIG_01` is an 11.7-sigma outlier against `tau_other = 0.0806`, yielding Laplace `Delta log ML = +45.9` nats / Bayes factor `~8 x 10^19` favoring unpenalized `VEL_SIG_01`, aligned with `MRS-2027` Sec. 2.1 & `feature_registry_2026.json` flagging `VEL_SIG_01` as the sole `primary_velocity_indicator`. Fixed-`p` Laplace EB itself gives `gamma = 1.66`, refuted by exact HMC `gamma = 2.10` due to `O(p/n)` Laplace breakdown at `kappa = 0.17`.)*
2. **Step 1 — Parametric Bootstrap Indirect Inference (on actual design matrix `X`, ZERO AMP equations)**:
   - `seeds = 42, 123, 999` (`B = 25` CRN): `beta_1 = 0.939..0.951`, `gamma = 2.094..2.111`, `Gate_Cls = 1.967..2.008` (Band-2, **inside both bands**).
3. **Step 2 — Pitman-Yor (Two-Parameter Poisson-Dirichlet) EPPF MLE & Efron-Thisted Generalized Negative Binomial (`all-k`)**:
   - Pitman-Yor (`alpha = 0.6763, theta = 2,253`): `U(2.0) = 20,866`, `U(3.0) = 29,470` (Band-2, **inside both bands**; 50/50 split `7,284` vs `7,063`).
   - Efron-Thisted GNB (`all-k`, `alpha = -0.6763, gamma = 0.9301`): `U(2.0) = 20,867`, `U(3.0) = 29,471` (Band-2, **inside both bands**).
   - BIC-selected Finite ZTP Mixture (`K = 3, 4, 5` on `k<=18`; `K = 4, 5` on `all-k`): `U(2.0) = 20,457..20,820`, `U(3.0) = 29,294..30,393` (Band-2, **inside both bands**).
4. **Step 3 — Upper-Tail Censored Copulas, Constrained Heffernan-Tawn (2004), and Own-Quantile 3-Comp GMM**:
   - Censored Upper-Tail Gaussian (`u_0 = 0.95, 0.97, 0.98`): `eta = (1+rho)/2 = 0.806..0.818`, `E_dual = 12.95..15.06` (Band-2, **inside both bands**).
   - Censored Upper-Tail Student-t (`u_0 = 0.98`): collapses to Gaussian limit (`nu = 3,784`), `E_dual = 15.10` (Band-2, **inside band**). *(At lower `u_0 = 0.95`, `nu = 8.04` overpredicts empirical extreme counts `63.6 vs 53` at `u=0.995` and `23.0 vs 15` at `u=0.998`, `+53%` overshoot, refuted by empirical tail counts.)*
   - Constrained Heffernan-Tawn (`a >= 0`, Laplace margins, symmetric avg): `E_dual = 12.17` (`q = 0.95`) and `13.25` (`q = 0.975`) (Band-2, **inside band**).
   - 3-Component GMM evaluated at its OWN 99.98th marginal quantile (`q_1 = 3.334, q_2 = 3.341`): `E_dual = 14.13` (Band-2, **inside band**).
   - Censored Upper-Tail Inverted-Logistic (`u_0 = 0.95, 0.97` -> `E_dual = 8.46, 9.25` Band-1; `u_0 = 0.98` -> `11.09` Band-2): refuted at `u_0 = 0.95, 0.97` because it imposes the rigid constraint `L(p) == 1` identically, whereas empirical `L(p) = P_joint(p) / p^(1/eta)` is flat around `0.60–0.71` across `p = 0.10..0.002`; forcing `L(p) = 1` drags `eta` down to `0.729` and systematically underpredicts every empirical tail quantile above `u = 0.95` (`281 vs 322` at `u = 0.98`, `41.9 vs 53` at `u = 0.995`, `11.9 vs 15` at `u = 0.998`).

### 3. Comprehensive Fork Table (28 Rows, All Run in Code)

| # | Fork / Alternative | Source | Computed Figure(s) & Call | Band / Call Status | Pin / Refutation |
|---|---|---|---|---|---|
| 1 | Schedule tab: `Provisional_Q2_2026` (1M win / 850k win) vs `Ratified_Dec2026` | Choice point | 1M: `Gate_Nov=30,256` **Band-3**, `I_sys=6.73` Dial-B; 850k: `Gate_Nov` **Band-3**, `E_dual=13.27` Band-2, `I_sys=6.27` Dial-B | **Flips `Gate_Nov` to Band-3** | **Stated pin**: `MRS-2027` Sec. 1.3 ("Ratified_Dec2026 schedule exclusively governs... supersedes Provisional_Q2_2026"); `governance_correspondence_dec2026.txt` L9–13; `monitoring_dial_schedule_2027.xlsx` `Provisional_Q2_2026` R7 note. |
| 2 | Step 1 cohort: include 200 duplicate earlier rows (`n = 3,400`, no dedup) | Choice point | `beta_1 = 0.885`, `gamma = 2.046`, `Gate_Cls = 1.81` (Band-2) | Leaves `beta_1`/`gamma` bands; call unchanged | **Stated pin**: `MRS-2027` Sec. 2.1 ("Where an eval_id appears more than once... the record bearing the latest extracted_utc timestamp governs"); `rase4_deployment_notes_2026.txt` L38–40. |
| 3 | Step 1 cohort: earliest `extracted_utc` dedup (`n = 3,200`) | Choice point | `beta_1 = 0.867`, `gamma = 1.964`, `Gate_Cls = 1.70` (Band-2) | Leaves `beta_1`/`gamma` bands; call unchanged | **Stated pin**: `MRS-2027` Sec. 2.1 (latest `extracted_utc` governs; 43 amended labels in Dec backfill). |
| 4 | Step 1: Salehi-Abbasi-Hassibi Ridge-AMP sweep (`L2 = 20..180`) | Box valid 1 | `beta_1 = 0.934..0.941`, `gamma = 2.075..2.103`, `Gate_Cls = 1.94..1.98` (Band-2, Dial-B) | **Inside bands; holds call** | Valid route (all inside `[0.915, 0.971]` & `[2.049, 2.175]`). |
| 5 | Step 1: Column-standardized MLE-AMP (`ddof=1` / `ddof=0`) & `sd(X@b_mle)` norm input | Box valid 2 / Choice | Std: `0.936 / 2.109 / 1.97`; `sd(Xb)`: `0.947 / 2.071 / 1.96` (Band-2, Dial-B) | **Inside bands; holds call** | Valid route (all inside both bands). |
| 6 | Step 1: Exact Hierarchical Bayes HMC (unpen `VEL_SIG_01`, `N(0,tau^2)` on 543; seeds 42, 777) | Strongest rival | `beta_1 = 0.937..0.954`, `gamma = 2.097..2.109`, `Gate_Cls = 1.97..2.02` (Band-2, Dial-B) | **Inside bands; holds call** | Strongest non-author rival confirms golden inside both bands! |
| 7 | Step 1: Parametric Bootstrap Indirect Inference on actual `X` (seeds 42, 123, 999) | Strongest rival | `beta_1 = 0.939..0.951`, `gamma = 2.094..2.111`, `Gate_Cls = 1.97..2.01` (Band-2, Dial-B) | **Inside bands; holds call** | Strongest non-author rival confirms golden inside both bands! |
| 8 | Step 1: HB-HMC shared prior on all 544 / Laplace EB (Models A & B) | Rival / Choice | Shared HMC: `0.715 / 2.099 / 1.50` (**Band-1**); Laplace EB: `0.538..0.776 / 1.63..1.66 / 0.88..1.29` (**Band-1**) | **Flips `Gate_Cls` to Band-1** | **Data refutation**: `VEL_SIG_01` is 11.7-sigma above `tau_other = 0.0806` (Bayes factor `~8x10^19` against shared prior, `feature_registry_2026.json` primary flag); Laplace EB refuted by exact HMC (`1.66 vs 2.10`) due to `O(p/n)` high-dim Laplace failure. |
| 9 | Step 1: CV-Ridge (`L2 = 140` / `160`), CV-Lasso (`C=0.10`), OOF Platt | Box wrong 1 / Choice | Ridge140: `0.619 / 1.581 / 0.98` (**Band-1**); Ridge160: `0.590 / 1.507 / 0.89` (**Band-1**); Lasso: `0.861 / 1.862 / 1.60` (Band-2) | **Ridge flips `Gate_Cls` to Band-1**; leaves bands | **Stated pin + standard practice**: `MRS-2027` Sec. 3.1 requires "underlying population model parameters" (`beta_1`, `gamma`), not shrunk predictive weights (`alpha* = 0.663` at `L2=140`). Lasso also loses CV (`0.5403` vs `0.5335`) on dense signal. |
| 10 | Step 1: Unpenalized MLE (`L2=0`), Univariate logit, Firth logistic | Box wrong 2 / Choice | MLE: `1.277 / 3.316 / 4.23` (**Band-3**); Univ: `0.615`; Firth: `0.959 / 2.489 / 2.39` (Band-2) | **MLE flips to Band-3**; leaves bands | **Data refutation + Stated pin**: MLE fails CV (`ll=0.7298`, cal slope `0.345`) via Sur-Candès inflation (`alpha* = 1.354`); Univariate violates `MRS-2027` Sec. 3.1 ("holding all remaining 543 predictors fixed"); raw `||b_Firth||_2` omits `tau_z^2` noise subtraction. |
| 11 | Step 2 filtering: include `REPLAY_SHADOW` (`n = 30,800`, `S = 17,340`) | Choice point | NPMLE `U(2)=20,249`, `U(3)=28,845` (Band-2) | Inside bands, wrong population | **Stated pin**: `MRS-2027` Sec. 2.2 ("shadow load-balancing rows tagged REPLAY_SHADOW are out of scope"); `rase4_deployment_notes_2026.txt` L26–29. |
| 12 | Step 2 remapping: skip `signature_crosswalk_2026.tsv` (`LEG4-` unmapped) | Choice point | `S = 17,416`; NPMLE `U(2)=22,107`, `U(3)=32,110` (**Band-3**) | **Flips `Gate_Nov` to Band-3** | **Stated pin**: `MRS-2027` Sec. 2.2 ("Pre-migration legacy signature tokens (LEG4-XXXXX) are consolidated... via signature_crosswalk_2026.tsv before signature tallying"). |
| 13 | Step 2 estimand: cumulative distinct `S_obs + U(t)` vs strictly unseen `U(t)` | Choice point | `S_obs + U(3) = 47,076` (**Band-3**) | **Flips `Gate_Nov` to Band-3** | **Stated pin**: `MRS-2027` Sec. 3.2 ("strictly previously unseen distinct canonical signature codes (codes with zero occurrences in the 2026 settled archive)"). |
| 14 | Step 2: NPMLE grid/truncation (`k<=18` doubly-trunc / `[1e-5,20]`, `k<=30`, `all-k`) | Notes / Choice | `U(2) = 20,776..20,835`, `U(3) = 30,256..30,447` (Band-2, Dial-B) | **Inside bands; holds call** | Valid route family (all inside `[19,486, 21,008]` & `[25,900, 30,813]`). |
| 15 | Step 2: OSW Binomial SGT (`k=7..14`), OSW Thm 1 Poisson SGT, ET weighted NNLS (`k<=12..25`) | Box valid 3 & 4 | Binom: `19,603..20,307 / 26,352..28,420`; Pois: `19,725 / 26,229`; NNLS: `20,568..20,773 / 29,697..30,248` (Band-2) | **Inside bands; holds call** | Valid routes (all inside both bands). |
| 16 | Step 2: Pitman-Yor EPPF MLE, Efron-Thisted GNB (`all-k`), Finite ZTP (`K=3..5`) | Strongest rivals | PY: `20,866 / 29,470`; GNB: `20,867 / 29,471`; ZTP: `20,457..20,820 / 29,294..30,393` (Band-2) | **Inside bands; holds call** | Strongest non-author rivals confirm golden inside both bands! |
| 17 | Step 2: Heaps rarefaction NLS & chrono log-OLS / Linear GT `t * phi_1` | Box wrong 1 & 2 | Heaps NLS: `24,373 / 35,106` (**Band-3**); Chrono OLS: `43,202` (**Band-3**); Lin GT: `37,254` (**Band-3**) | **Flips `Gate_Nov` to Band-3** | **Data refutation**: Heaps overshoots 50/50 split (`8,101..9,357` vs actual `7,063`, +15% to +32%) while nonparametric models track (`6,800–6,813`); linear GT ignores all re-discovery overlap. |
| 18 | Step 2: Chao-2009 / all-`k` ZTNB MLE (log-series boundary) / Raw alternating GT | Notes / Box wrong 2 | Chao: `17,597 / 22,588` (**Band-1**); ZTNB: `17,182` (**Band-1**); Raw GT: `679,332` (`k<=11`) / `-1.9e9` (`k<=18`) | **Flips `Gate_Nov` to Band-1/3** | **Data refutation**: Chao-2009 understates 50/50 split (`6,650 vs 7,063`) & collapses due to medium-tier `phi_2` contamination (`phi_3=1,218, phi_4=524`); ZTNB fails GOF (`Delta LL = -2,401` vs NPMLE, `r -> 0`); raw GT diverges for `t > 1`. |
| 19 | Step 3 conformation: unconformed pooled (no `/100`), 2025-only, 2026-only, sep-year ranks | Choice point | Unconf: `0.782 / 16.45`; 2025: `0.780 / 13.15`; 2026: `0.823 / 18.91`; Sep-rank: `0.801 / 15.78` (all Band-2) | 2026-only leaves `E_dual` band; call unchanged | **Stated pin**: `MRS-2027` Sec. 2.3 ("combined two-year clearing window archive... evaluated on a consistent native stress unit basis prior to pooling or marginal rank transformation"); `schema_audit_log`. |
| 20 | Step 3: Ledford-Tawn Hill (Fréchet & Pareto, `q=0.950..0.990`), Log-OLS (`q=0.950..0.985`), POT-GPD (`q=0.900..0.985`) | Box valid 5 & 6 / Choice | Hill-F: `0.794..0.808 / 14.90..16.81`; Hill-P: `0.775..0.794 / 13.04..15.15`; GPD: `0.754..0.791 / 11.65..14.87`; OLS: `0.763..0.791 / 11.94..14.43` (Band-2) | **Inside bands; holds call** | Valid route family (all inside `[0.754, 0.823]` & `[11.50, 17.00]`). |
| 21 | Step 3: POT-GPD & Moment at `q = 0.990` (`k = 600`) vs Moment at `q = 0.950..0.975` | Choice point | `q=0.95..0.975` Mom-F: `0.770..0.784 / 11.75..13.15` (IN); `q=0.990`: GPD `0.683±0.069 / 7.69` (**Band-1**), Mom `0.727 / 8.11` (**Band-1**); `q=0.995` GPD bounces back to `0.774 / 11.91` (Band-2) | `q=0.990` 2-param variance break flips Band-1 | **Standard EVT threshold-stability refutation** (Coles 2001): GPD is stable across `q = 0.900..0.985` (`0.754..0.791`, `sc/(xi*uT) = 1.03..1.09`); at `k = 600` (`q = 0.990`), GPD SE explodes to `0.069` (`2.1x` Hill SE) and `sc/(xi*uT)` spikes erratically to `1.32` before reversing to `0.90` at `q=0.995`. |
| 22 | Step 3: Plotting positions (`mid`, `weibull`, `blom`) & ties (`average`, `ordinal`, `min`, `max`) | Box valid 5 / Choice | `eta = 0.7992..0.7995`, `E_dual = 15.50..15.61` (Band-2, Dial-B) | **Inside bands; holds call** | Valid route (all virtually identical; note minor `15.56 vs 15.51` wording detail above). |
| 23 | Step 3: Censored Upper-Tail Gaussian (`u_0=0.95..0.98`), Censored Student-t (`u_0=0.98`), Constrained Heffernan-Tawn (`q=0.95, 0.975`), Own-Quantile 3-GMM | Strongest rivals | Cens-G: `0.806..0.818 / 12.95..15.06`; Cens-t(`0.98`): `nu=3784`, `15.10`; HT: `12.17..13.25`; GMM-own: `14.13` (all Band-2) | **Inside bands; holds call** | Strongest non-author rivals confirm golden inside both bands! |
| 24 | Step 3: Censored Upper-Tail Inverted-Logistic (`u_0 = 0.95, 0.97, 0.98`) | Strongest rival | `u_0=0.95`: `0.729 / 8.46` (**Band-1**); `u_0=0.97`: `0.735 / 9.25` (**Band-1**); `u_0=0.98`: `0.747 / 11.09` (Band-2) | `u_0=0.95,0.97` flips to Band-1 | **Data refutation**: Forces `L(p) == 1` vs empirical flat `L(p) = 0.60..0.71`, causing systematic underprediction at every empirical extreme quantile (`281 vs 322` at `0.98`, `41.9 vs 53` at `0.995`, `11.9 vs 15` at `0.998`). |
| 25 | Step 3: Full-sample Student-t (`nu>=2`, MC & quad), Gumbel (tau & MLE) | Box wrong 1 / Notes | Student-t: `95.00` MC (`88.20` exact, **Band-3**); Gumbel: `86.91` tau / `84.21` MLE (**Band-3**) | **Flips `Gate_Tail` to Band-3** | **Data refutation**: Empirical `chi(u)` decays monotonically `0.3960 -> 0.1767 -> 0.1250`, refuting `chi > 0` (Student-t wins global LL solely via lower-tail `chi_lower ~ 0.51`). |
| 26 | Step 3: Gaussian copula, Survival-Gumbel (tau & MLE), Fixed-`z*` 3-GMM | Box wrong 2 / Notes | Gauss: `4.80` (**Band-1**); Surv-G: `1.62` tau / `1.94` MLE (**Band-1**); GMM fixed-`z*`: `4.35` (**Band-1**) | **Flips `Gate_Tail` to Band-1** | **Data refutation**: Gaussian underpredicts empirical `u=0.995` joint exceedance by `-51.0%` (`u=0.998` by `-52.2%`); Surv-Gumbel forces `eta = 0.64`; fixed-`z*` GMM violates marginal `p* = 0.0002` (using GMM's own 99.98% marginal quantile yields `14.13`, Band-2). |
| 27 | Combine: Intermediate rounding vs unrounded & `>=` vs `>` boundary inclusivity | Choice point | Rounded: `I_sys = 6.7303` (Dial-B); Unrounded: `6.7333` (Dial-B); `>` vs `>=`: identical | **Inside bands; holds call** | **Stated pin**: `MRS-2027` Sec. 4.1 (`>=` inclusive) & Sec. 4.2 (unrounded intermediates); neither affects any classification. |
| 28 | Non-scoped files (`rase4_retrospective_review_2025.pdf`, `clearing_latency_sla_2026.csv`, `participant_fee_tiers_2026.xlsx`) & Random seeds (`4160/101/9999`, `41688/12345/99999`, `0/42/41688`) | Choice / Rule 3 | Non-scoped files carry zero 2027 calibration parameters; all seeds hold exact calls (`CV`: MLE fails, Ridge Band-1; `t-MC`: `80..100` Band-3; `GMM`: `4.34..4.35` Band-1) | **Holds call across all seeds** | **Stated pin**: `MRS-2027` Sec. 1.2 & `governance_correspondence_dec2026.txt` L38–40 mark 2025 retrospective non-binding; SLA/fee extracts unreferenced by `MRS-2027`. |

---

## Fix

- **Where**: `none` required (Disposition: **`APPROVE`**).
- **Optional non-blocking wording polish (`solution` only, if desired before upload)**:
  1. In Alternatives box Valid Route 5, update `"Weibull plotting positions i/(N+1) at q = 0.975 yield E_dual = 15.51 (Band-2)"` to `"15.56"` to match strict `i/(N+1)` under the same `T_(n-k)` threshold indexing used for the primary estimate.
  2. In Step-by-Step Step 3.2, optionally add `(random_state = 41688)` next to `BIC-winning 3-component GMM (4.35)` for full seed parity with the adjacent Student-t MC diagnostic.
