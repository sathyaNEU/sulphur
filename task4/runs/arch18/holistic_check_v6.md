# Holistic Audit v6 Report: task4 (arch18, single-response mode)

## Audit Provenance (manifest.json)
- Task: `task4` (mode: `holistic`, single-response mode: Run 1 present, Run 2 absent per v6 No-output rule)
- Client specification: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- Workspace md5s:
  - `prompt.txt`: `3e880f0938bf9eb1cd00f2b99e48d84f`
  - `target.zip`: `b0c36c401d7dff6131bbf409e922fe3f`
  - `submission.md`: `f95cce44065d355f91632beaa831876d`
  - `runs/arch18/run1.md`: `f95ecd4bf08f4ac924e7450ceee7e326` (`22,472` chars, `0` attached deliverable files)
- Step 0 Pre-flight: **PASSED** (answer fields complete with computed values; all 14 input files, entities, hubs `MEL-01`/`SYD-02`/`BNE-03`/`PER-04`, dates, and policy references match the task).

---

## Verdict, Score, and Disposition

- **verdict:** `failed`
- **score:** `2`
- **disposition:** `SEND_BACK` (correctness passed and determinism is pinned, but the single usable response scored `0.66` on the fair v6 rubric, failing the `< 0.50` difficulty gate; Step 2 and/or Step 3 require analytical hardening, or a fourth hard step must be added, so strong runs fail at least two hard steps)
- **failed_checks:** `too easy: Run 1 scored 0.66 on the rubric (0.50 or above), missing only Independent Step 1 and the combined recommendation while passing both Independent Step 2 and Independent Step 3`

## summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.66, Run 2 n/a, mean 0.66, failed (0.50 or above; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 27%, largest item 19%
- verdict: failed

---

## figures_checked
- **Rollout recommendation**: Derived = Authorize January 2027 MERIDIAN-9 rollout on Burst-Elastic Compute (CP-1) with Tier-2 Elevated SLA Reserve (RT-2, AUD 7.5M funded), rejecting Standard Compute, Dedicated-Peak Compute, Tier-1 Standard Reserve, and Tier-3 Containment / Hold | Author = Authorize January 2027 MERIDIAN-9 rollout on Burst-Elastic Compute with Tier-2 Elevated SLA Reserve, rejecting the other postures and tiers | **agree**.
- **Conformed archive counts**: Derived = 1,600 completed highest-revision pipeline runs (96,000 telemetry rows; 52 ABORTED and 38 SUPERSEDED excluded), 33,600 shadow triple evaluations across 84 triples (8,239 pre-2026-04-01 rows divided by 100.0; empirical prevalence `0.099554` vs `0.10` registry target), 600 finalized historical batches (35,894 transactions, 18,540 settled exceptions; 45 SUPERSEDED_PRELIM dropped), 200 scheduled 2027 stress batches (12,000 transactions, 60 each) | Author = identical counts | **agree**.
- **Grand mean historical active compute load (`P_bar_hist`)**: Derived = `80.660523 CU` (signed `total_cu - standby_cu` without zero-clipping; 2,081 negative active rows retained) | Author = `80.66 CU` | **agree**.
- **Synchronized peak active compute load (`P_sync`, SAP-2027 Section 3.1)**: Derived = `213.79 CU` (26-knot RBF + intercept Warped-FPCA EM, `sig_eps = 30.06 CU`), `212.99 to 217.65 CU` (parametric 2-bump warped MLE, `sig_eps = 30.01 to 30.26 CU`), `207.08 CU` (NPMLE free-prior 37x17 Warped-FPCA EM, `sig_eps = 29.39 CU`, posterior-weighted nonparametric `E[Y|u] = 207.93 CU`), `201.38 to 223.32 CU` across all valid two-stage registration variants | Author = `213.5 CU` (band `207.1 to 219.9 CU`) | **agree / both defensible** (reproduces within 0.14% under the author's 26-knot RBF specification; NPMLE and alternative bases stay solidly in Burst-Elastic Compute and do not change the recommendation).
- **Compute Peak Factor (`kappa_sync`, SAP-2027 Section 3.1)**: Derived = `2.6505` (26-knot RBF), `2.5673` (NPMLE free-prior), `2.4966 to 2.7687` across all valid two-stage variants | Author = `2.647` (band `2.568 to 2.727`) | **agree / both defensible** (all strictly inside `[2.00, 2.95)` Burst-Elastic Compute).
- **Population Top-10% Anomaly Capture Rate (`C_9`, SAP-2027 Section 3.2)**: Derived = `0.5839` (`eps = 1e-7`, `V_9 = 0.6718`; `0.5835` at `eps = 1e-6`; valid variants `0.5688 to 0.5889`; Run 1 K2 class-conditional Gaussian factor model `0.5780`, our K2 reproduction `0.5726`) | Author = `0.5839` (band `0.5664 to 0.6066`) | **agree**.
- **Population Brier Skill Score (`BSS_9`, SAP-2027 Section 3.2)**: Derived = `0.3827` (`eps = 1e-7` vs reference Brier `0.09`; `0.3822` at `eps = 1e-6`; valid variants `0.3631 to 0.3893`; Run 1 K2 `0.3711`, our K2 `0.3631`) | Author = `0.3827` (band `0.3633 to 0.4127`) | **agree**.
- **Expected breaching 2027 stress batches (`E[N_breach]`, SAP-2027 Section 3.3)**: Derived = `61.62` (Logit + Binomial-mean historical likelihood, Q=25, `LL = -2079.07`, `tau = 1.5350`, exact Poisson-Binomial forward integration; Run 1 Exact PB Probit Q=32 gives `61.62` with `LL = -2077.51`; valid variants `61.00 to 65.33`) | Author = `61.62` (band `59.77 to 65.33`) | **agree**.
- **Expected total excess exceptions (`E[Excess]`, SAP-2027 Section 3.3)**: Derived = `262.70` (author specification; Run 1 Exact PB Probit gives `272.33`; valid variants `261.23 to 308.52`) | Author = `262.7` (band `254.8 to 308.5`) | **agree**.
- **Unmitigated Annual SLA Loss Exposure (`Annual_SLA_Exposure_M`, SAP-2027 Section 4.2)**: Derived = `(1 - 0.5839) * 61.62 * 0.25 = AUD 6.410M` (`AUD 5.980M to AUD 7.043M` across valid Step 2 and Step 3 variants; Run 1 gives `AUD 6.501M`) | Author = `AUD 6.410M` (`AUD 6.41M`, variant range `AUD 5.980M to AUD 7.042M`) | **agree**.
- **Author shortcut and diagnostic claims verified**: Cross-sectional mean `94.68 CU` / `1.1738` / residual SD `72.47 CU` vs model-free second-difference noise floor `27.12 CU` (exact); single-template elastic EM `3.530 to 3.830`, residual SD `38.36 to 39.32 CU`, `+19,048 to +22,506 nats` gain for two-stage Warped-FPCA (confirmed); GCV smoothing-spline maxima `3.183` vs author `3.372` and rigid cross-correlation shift `3.488` vs author `3.560` (both Dedicated-Peak `> 2.95`); Step 2 observed 3-model Brier empirical optimal `0.06762`, linear pooling `0.07295`, Naive Bayes `0.08562` (all exact to 5 decimals), linear pooling OOS `0.4556 / 0.1970`, self-calibrated `0.3054 / 0.0837`, Naive Bayes forecast `0.6934` (confirmed); Step 3 Plain LLP `41.30` breaches (`-970.2 nats`), Batch-Mean GLMM `121.32 / 912.77` (`-30.9 nats`), 14-feature GLMM `118.81 / 878.27` (`-23.4 nats`), Batch-Mean GLM `117.83`, joined-row logit `1.50` (all exact).

---

## alternatives_table

| Alternative | Source | Computed Figure & Call | Pin (quoted / data check) | Convention Class |
|---|---|---|---|---|
| Step 1: Warped-FPCA EM with alternative smooth bases (22/30-knot RBF, 16/20-knot cubic B-splines, 22-term cosine, 41x15 grid, correlated prior) | box valid route | `P_sync` `210.15 to 223.32 CU`, `kappa_sync` `2.605 to 2.769`, **Burst-Elastic (CP-1)** | Reaches author's call; feeds Step 1 band | valid route |
| Step 1: Parametric 2-bump warped MLE | box valid route | `P_sync` `212.99 to 217.65 CU`, `kappa_sync` `2.641 to 2.698`, `sig_eps` `30.01 to 30.26 CU`, **Burst-Elastic (CP-1)** | Reaches author's call; feeds Step 1 band | valid route |
| Step 1: NPMLE free-prior Warped-FPCA EM (37x17), centered D2 RBF, posterior-weighted `E[Y\|u]`, and non-power logit warp | you / choice point | `P_sync` `201.38 to 207.93 CU`, `kappa_sync` `2.497 to 2.578`, `sig_eps` `29.39 CU` (NPMLE, best LL `-469,134`), **Burst-Elastic (CP-1)** | Reaches author's call; widens Step 1 rubric band downward to `201.0 CU` / `2.48` | valid route |
| **Step 1: Run 1 local nonlinear Gaussian peak fit around largest active value, excluding amp <= 100 (24 runs), aligned on offsets [-12, +12]** | **run (Run 1)** | `P_sync` `308.79 CU` (Run 1: `308.91 CU`), `kappa_sync` `3.828` (Run 1: `3.830`), **Dedicated-Peak (CP-2)** | **PINNED / REFUTED** by SAP-2027 Section 3.1 ("single synchronized cycle clock", "maximum over the normalized cycle clock of the population-mean underlying active compute profile"), Section 2.1 (all 1,600 completed runs eligible), and Section 3.4 ("empirical consistency against the settled 2026 archives"): (1) 85.4% of runs (`1,367/1,600`) contain two distinct execution stages at canonical `u ~ 0.25` and `u ~ 0.75` whose times warp together (`Corr = +0.781`, power-warp ratio `median(log t1 / log t2) = 4.76`) while heights correlate at `-0.799` (unwarped) / `-0.781` (raw), so aligning each run's taller peak onto offset 0 stacks Stage 1 of early-dominant runs (`652` runs, center `< 25`) onto Stage 2 of late-dominant runs (`667` runs, center `> 35`), computing `E[max(S1, S2)]` instead of `max(E[S1], E[S2])`; (2) destroys normalized cycle clock `[0, 1]` (cycle start `t=0` sits at median offset `-13.2` for early-dominant vs `-46.0` for late-dominant runs, and cropping to `[-12, +12]` discards 60% of the cycle); (3) fails Section 3.4 catastrophically with full-curve residual SD `42.32 CU` (`54.15 CU` inside `[-12, +12]`) vs `27.12 CU` noise floor, losing `23,176 to 26,633 nats` of log-likelihood, and leaving smoothed secondary peaks `> 90 CU` outside `[-12, +12]` in `657/1,576` (`41.7%`) of registered runs (`84.0 CU` ghost lobe at `+30` for early-dominant, `72.2 CU` at `-30` for late-dominant); (4) drops 24 eligible completed runs (`mean active_cu = 56.73 CU`) contrary to Section 2.1. | **stated + forced** |
| Step 1: Single-template elastic warping EM (`rank=0`), rigid shift alignment, per-curve GCV spline maxima | box wrong approach / notes | `kappa_sync` `3.530 to 3.838` (elastic `r0`), `3.488` (rigid shift), `3.183` (GCV spline), **Dedicated-Peak (CP-2)** | **PINNED / REFUTED** by SAP-2027 Section 3.1 and Section 3.4: single-template elastic EM stacks the two antithetic stages onto one synthetic peak (`sig_eps = 38.36 to 39.51 CU`, losing `19,048 to 22,786 nats`, bimodal/platykurtic warp distribution `sig_w = 1.101`, ghost peaks at `u = 0.033` and `0.866`), while GCV maxima estimate `E[max_t X_i(t)]` instead of `max_u E[X_sync(u)]`. | stated + forced |
| Step 1: Cross-sectional mean across raw normalized clock | box wrong approach / notes | `P_sync = 94.68 CU`, `kappa_sync = 1.174`, **Standard Compute (CP-0)** | **PINNED / REFUTED** by SAP-2027 Section 3.1 ("under synchronized scheduling" rather than run-specific cycle-timing shifts) and Section 3.4 (residual SD `72.47 CU` vs `27.12 CU` noise floor). | stated + forced |
| Step 2: Pairwise-correlation PSD, Spearman, Kendall, PIT-rank copula, 0.5-1.0% winsorizing, 0.5-1.5% shrinkage, y-anchored probit, 400k sim | box valid route | `C_9` `0.5688 to 0.5889`, `BSS_9` `0.3633 to 0.3893`, Exposure `AUD 6.33M to 6.64M`, **Tier-2 / Authorized** | Reaches author's call; feeds Step 2 bands | valid route |
| Step 2: Run 1 class-conditional Gaussian factor model (K2 rotating-triple marginal MLE, MC 150k) | run (Run 1) | `C_9 = 0.5780`, `BSS_9 = 0.3711` (our K2 repro: `0.5726 / 0.3631`), Exposure `AUD 6.50M`, **Tier-2 / Authorized** | Reaches author's call; valid principled method with 4-fold held-out 3-model Brier `0.06785` vs empirical optimal `0.06762`; sits inside Step 2 bands | valid route |
| Step 2: Linear probability pooling, avg log-odds, equal/BSS-weighted probit | box wrong approach / notes | `C_9` `0.4422 to 0.4823` (self-cal `0.3054`), `BSS_9` `0.1949 to 0.1989` (self-cal `0.0837`), Exposure `AUD 7.97M to 10.70M` (with HLLP) or `AUD 16.23M to 21.05M` (with BM-GLMM), **Tier-3 Hold** | **PINNED / REFUTED** by SAP-2027 Section 3.2 ("optimal unified 9-model combined probability") and Section 3.4: empirical 3-model Brier degrades to `0.07295` (linear) and `0.07315` (avg log-odds) vs `0.06762` optimal because six core scorers M01-M06 have mean pairwise probit correlation `0.927` vs `0.037` among specialists M07-M09. | stated + forced |
| Step 2: Independent Naive Bayes combination | box wrong approach / notes | Forecast `C_9 = 0.6934`, `BSS_9 = 0.5326`, Exposure `AUD 4.72M`, **Tier-1 Standard** | **PINNED / REFUTED** by SAP-2027 Section 3.4: observed 3-model Brier degrades catastrophically to `0.08562` (worse than individual core models `0.072 to 0.075`) and ignores the `0.927` core correlation. | stated + forced |
| Step 3: Exact PB historical logit, Exact PB Probit (Run 1), Binom-mean Probit, PB normal approx, Q=15/35, Student-t RE (df=12/20), L2=1.0, Binom-mean forward | box valid route / run (Run 1) | `E[N_breach]` `61.00 to 65.33`, `E[Excess]` `261.23 to 308.52` (Run 1 Exact PB Probit: `61.62 / 272.33`, best `LL = -2077.51`), Exposure `AUD 6.35M to 6.80M`, **Tier-2 / Authorized** | Reaches author's call; feeds Step 3 bands | valid route |
| Step 3: Batch-Mean GLMM (logit/probit), 14-feature Batch GLMM, Batch-Mean GLM, Plain LLP (`tau=0`), joined-row batch-rate logit | box wrong approach / notes | `E[N_breach]` `117.83 to 121.32` (batch-summary -> **Tier-3 Hold**), `41.30` (Plain LLP -> **Tier-1 Standard**), `1.50` (joined-row -> **Tier-1 Standard**) | **PINNED / REFUTED** by SAP-2027 Section 3.3 ("From the settled 2026 transaction covariates and finalized batch exception totals") and Section 3.4: batch-summary GLMMs lose `30.9 nats` (4-mean) and `23.4 nats` (14-feature) of marginal LL and fail under 2027 within-batch cross-feature covariance shift (`0.098 -> 1.016`), while Plain LLP loses `970.2 nats` (`LL = -3049.3` vs `-2079.1`). | stated + forced |
| Authority: Provisional_Aug2026 cutoffs (`1.8 / 2.5`, `4.2 / 6.1`, `AUD 0.22M`) or commercial tariffs / postmortem / support tickets | choice point | Would flip posture (`2.647 >= 2.5`) and exposure cutoffs | **PINNED / REFUTED** by SAP-2027 Section 1.2 ("background context only and must not enter 2027 forecasts") and Section 1.3 + `governance_correspondence_nov2026.txt` ("governed exclusively by the Ratified_Nov2026 worksheet... Provisional_Aug2026 worksheet is superseded and carries no authority"). | stated |

**Alternatives box status:** Filled (`3` valid-route groups covering all three steps, `2` tempting wrong-approach groups), but should be updated (non-blocking) to add Run 1's local Gaussian peak-offset alignment under tempting wrong approaches and Run 1's K2 Gaussian factor model / Exact PB Probit under valid routes.

---

## prompt_instructions
1. *"Should Yarra Predictive Systems authorize the 2027 MERIDIAN-9 settlement screening rollout under SAP-2027, or hold it in containment, and which compute posture and SLA reserve tier apply?"* -> Literal solver evaluates SAP-2027 Sections 4.1 to 4.3 against `Ratified_Nov2026` to choose Authorize vs Hold, compute posture, and SLA reserve tier. Author matches literally.
2. *"Base the determination on the settled 2026 operating archives ahead of the January launch."* -> Literal solver conforms only the settled 2026 archives specified in SAP-2027 Section 2 (excluding prior-generation, procurement, and support-ticket distractors per Section 1.2) as of 2026-12-31. Author matches literally.
3. *"Put the rollout configuration and primary 2027 statistical forecasts in a JSON file for production deployment, with an Excel workbook backing every figure for the external risk assurance review."* -> Literal solver produces a JSON deployment configuration with the rollout mandate, operating axes, and all six Section 3 forecasts, plus a live-formula Excel workbook opening on the executive mandate summary reconciling all estimates to the conformed 2026 archives. Author matches literally.

---

## margin
- **Axis 1 (`kappa_sync` vs `2.00` and `2.95`)**: Author `2.647`; defensible variant range `2.497 to 2.769` (spread `0.272`); distance to upper line `2.95` is `0.181` from highest variant (`0.303` from author) and `0.497` to lower line `2.00` -> **clear** (no defensible variant crosses either boundary; note that gap from author to `2.95` is `1.11x` full variant spread across non-power logit warp through 22-term cosine, slightly below `2x` spread if all warp/basis perturbations are pooled, worth noting under improve).
- **Axis 2 (`Annual_SLA_Exposure_M` vs `AUD 5.40M` and `AUD 7.75M`)**: Author `AUD 6.410M`; defensible cross-step range `AUD 5.980M to AUD 7.043M` (Run 1 valid Step 2 + Step 3 = `AUD 6.501M`); distance to upper Hold line `AUD 7.75M` is `AUD 0.707M` from worst-case variant (`AUD 1.340M` from author) and `AUD 0.580M` to lower Tier-1 line `AUD 5.40M` (`AUD 1.010M` from author) -> **clear** (no defensible variant crosses either boundary).

---

## reproducibility
- **seed stated**: Steps 1 and 3 are fully deterministic (fixed quadrature EM and Gauss-Hermite MLE); Step 2 primary estimation is deterministic analytic integration and states seed `18806` for its 400,000-draw stochastic simulation sensitivity. Rerun verification at seeds `18806`, `42`, and `99991` gave `C_9 = 0.5781, 0.5804, 0.5836` and `BSS_9 = 0.3780, 0.3778, 0.3810`, all inside band with identical Tier-2 authorization call.
- **Giveaways**: None found in any of the 14 input files.
- **Data anomalies**: All duplicates/revisions (`38` superseded pipeline runs, `52` aborted runs, `45` superseded preliminary batch audits), unit cutover (`8,239` pre-2026-04-01 percentage rows), and signed negative `active_cu` (`2,081` rows) have explicit governing rules in SAP-2027 Section 2, Section 3.1, and `meridian9_changelog_2026.txt`; only `6` exact-zero normalized shadow probabilities exist across `100,800` scores and clipping sensitivity (`1e-5` to `1e-7`) moves `C_9` by `< 0.0016`.

---

## result_map
- **R1** (author label: `Independent step 1`): Synchronized 2027 peak active compute load (`P_sync`), Compute Peak Factor (`kappa_sync`), and conformed net-of-standby denominator (`P_bar_hist`) from 1,600 completed 2026 pipeline profiles | `hard`: **yes** | `depends_on`: `none` | `share`: **22%** (Items 2 and 3).
- **R2** (author label: `Independent step 2`): Unified 9-model population Top-10% anomaly capture rate (`C_9`) and Brier skill score (`BSS_9`) reconstructed from rotating 3-model shadow evaluations | `hard`: **yes** | `depends_on`: `none` | `share`: **27%** (Items 4 and 5).
- **R3** (author label: `Independent step 3`): Expected 2027 stress-batch SLA breaches (`E[N_breach]`) and total excess exceptions (`E[Excess]`) from transaction-level hierarchical modeling under cross-feature covariance shift | `hard`: **yes** | `depends_on`: `none` | `share`: **26%** (Items 6 and 7).
- **Combine** (author label: `Combine`): Evaluates unrounded `kappa_sync` against `[2.00, 2.95)` and `Annual_SLA_Exposure_M = (1 - C_9) * E[N_breach] * 0.25` against `[5.40, 7.75)` to reach the single integrated rollout authorization mandate (**REC**, **15%**).
- **Pair tests**:
  - `R1 vs R2`: Disjoint archives (pipeline telemetry vs rotating 3-model shadow scores) and disjoint methods (functional amplitude-phase registration vs partial-observation covariance reconstruction); empirically demonstrated by Run 1, which passed R2 (`0.5780 / 0.3711`) while failing R1 (`308.91 CU / 3.830`).
  - `R1 vs R3`: Disjoint archives (pipeline telemetry vs batch transaction features, SQLite audits, and 2027 stress roster) and disjoint methods (functional registration vs hierarchical transaction-level count modeling); empirically demonstrated by Run 1, which passed R3 (`61.62 / 272.34`) while failing R1.
  - `R2 vs R3`: Disjoint archives (33,600 shadow triple evaluations vs 600 settlement batches / 35,894 transactions) and disjoint methods; a solver applying linear probability pooling on R2 (`0.4578`, failing R2) can still fit an exact Poisson-Binomial hierarchical probit/logit model on R3 (`61.62`, passing R3), and vice versa.
- **Count**: **3 independent steps, 3 hard**; all feed **one main recommendation**.
- **One-insight sentence**: *"Pipeline runs exhibit two antithetic execution stages around canonical cycle positions 0.25 and 0.75 whose amplitudes correlate at -0.80, requiring joint amplitude-phase registration on [0, 1] rather than single-peak alignment"* -> carries at most `19%` of R1 plus flipping REC (`15%`), leaving `53%` of rubric weight in R2 (`27%`) and R3 (`26%`) completely unaddressed.

---

## insight_type
`none` (all three steps require genuine statistical methodology; no planted defect, rule application, shallow hidden factor, data semantics trick, or replay decides the call).

---

## fairness_table

| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 19 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1 22%, R2 27%, R3 26% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.0% (C_9, E[N_breach], E[Excess] lower sides) |
| Linked bands agree by arithmetic | yes (`201.0 / 80.8 = 2.488 >= 2.48`; `224.0 / 80.5 = 2.783 <= 2.79`) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes (`P_sync` and `kappa_sync` merged in Item 2; `P_bar_hist` separate denominator check in Item 3) |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes (REC `either`; primary forecasts `JSON file`; conformed denominator `Excel workbook`) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

---

## run_scores
- **Run 1**: **0.66** (`66 / 100`, substantive grade from final response; `10` instruction-following points assumed passed).
  - **Missing-files disclosure**: No deliverable files were provided in `run1_files/` (`files: 0`), so per the audit instruction Run 1 was graded from its final response alone (`runs/arch18/run1.md`), which reports every JSON field and workbook cell from the deliverables it generated (`MERIDIAN-9_2027_SAP-2027_Rollout_Configuration.json` and `MERIDIAN-9_2027_Rollout_SAP-2027_Assurance_Audit_Workbook.xlsx`). This substantive score reflects what the platform audit will compute when Run 1's actual JSON and workbook files are attached. (If deliverable files were genuinely absent on the platform, JSON/workbook-located items would fail mechanically and score `0.10`, which would be a capture artifact rather than an analytical stump.)
  - **Robustness of gate failure**: Even under alternative valid rubric splits (`25/25/25/15/10` without `P_bar_hist` -> `0.60`; or at the 30% hard cap `30/23/22/15/10` -> `0.55`), Run 1 remains strictly above `0.50` because it earned full credit on both Step 2 and Step 3.
  - **First-break label**: `method_shortcut` | Evidence: Run 1 conformed the 1,600 completed runs (`P_bar = 80.660523 CU`) and rejected the unregistered average (`94.68 CU`), then fitted a single local nonlinear Gaussian peak around each run's global maximum, dropped 24 eligible runs with amplitude `<= 100 CU`, and aligned 1,576 runs onto peak offset `0` over `[-12, +12]` (`308.91 CU`, `kappa_sync = 3.830`, Dedicated-Peak CP-2) | Noticed the deciding issue (two antithetic stages)? **no**.
- **Run 2**: **n/a** (No output: platform produced Response 1 only; excluded from gate average per No-output rule).
- **Mean of usable runs**: **0.66** (1 usable run; gate rests on one run, thin evidence) -> **FAILED (0.50 or above)**.
- **Shape**: Weight neither run earned = `34` points (Items 1 and 2); weight Run 1 earned = `66` points (Items 3 to 7 plus 10 IF points); highest run score = `0.66`.

---

## lost_points
- **Run 1**:
  - Item 1 (`15` pts, `REC`): Failed. Run 1 recommended authorizing MERIDIAN-9 with **Dedicated-Peak Compute (CP-2)** and Tier-2 Elevated SLA Reserve (response Section 1: "AUTHORIZE the January 2027 MERIDIAN-9 settlement-screening rollout with Dedicated-Peak Compute (CP-2) and Tier-2 Elevated SLA Reserve (RT-2, AUD 7.5M funded)") instead of **Burst-Elastic Compute (CP-1)**.
  - Item 2 (`19` pts, `R1`): Failed. Run 1 reported `P_sync = 308.911054 CU` and `kappa_sync = 3.829768` (response Section 2), far outside the bands `201.0 to 224.0 CU` and `2.48 to 2.79`, caused by single-peak local Gaussian offset alignment stacking Stage 1 and Stage 2 peaks together.
- **Run 2**: n/a (no output).

---

## must_fix
1. **(blocking) Redesign Step 2 and/or Step 3 analytically (or add a fourth independent hard step) so strong runs fail at least two hard steps and average strictly below 0.50:** Step 1 genuinely stumped Run 1 (`308.91 CU`, `3.830`, Dedicated-Peak CP-2 via a refuted single-peak alignment shortcut) and should be preserved intact. However, Run 1 earned full credit on both Step 2 (`C_9 = 0.5780`, `BSS_9 = 0.3711` via K2 class-conditional Gaussian factor MLE on rotating triples) and Step 3 (`E[N_breach] = 61.62`, `E[Excess] = 272.34` via exact Poisson-Binomial hierarchical probit with 32/80-node Gauss-Hermite quadrature), scoring `0.66`. Because the 30% per-step cap means missing one step plus the recommendation leaves a run at `0.55 to 0.66`, at least one of Step 2 or Step 3 must be hardened methodologically (for example, introducing genuine statistical structure where standard Gaussian-factor probit modeling on rotating triples or standard linear-probit hierarchical Poisson-Binomial GLMMs fail empirical consistency checks in the settled 2026 archives, without adding planted defects or routine filters), or a fourth independent hard analytical step must be added to the archive and prompt.
2. **(required, not blocking) Widen the written Step 1 bands in `submission.md` to cover all defensible two-stage registration variants:** Expand `P_sync` from `207.1 to 219.9 CU` to `201.0 to 224.0 CU` and `kappa_sync` from `2.568 to 2.727` to `2.48 to 2.79`, covering NPMLE free-prior Warped-FPCA EM (`207.08 CU`, `2.567`), centered D2 RBF (`204.87 CU`, `2.540`), non-power logit warping (`201.38 CU`, `2.497`), 30-knot RBF (`222.19 CU`, `2.755`), and 22-term cosine (`223.32 CU`, `2.769`), while still cleanly excluding every single-peak and naive shortcut (`94.7 CU` below; `256.7 to 309.6 CU` above).
3. **(required, not blocking) Update the alternatives box with the routes observed in Run 1:** Add class-conditional Gaussian factor MLE (K2: `C_9 = 0.5780`, `BSS_9 = 0.3711`) and exact Poisson-Binomial hierarchical probit (`E[N_breach] = 61.62`, `E[Excess] = 272.34`, `LL = -2077.51`) to the Valid routes, and add local Gaussian peak-offset alignment on `[-12, +12]` (`P_sync = 308.91 CU`, `kappa_sync = 3.830`, Dedicated-Peak CP-2) to the Tempting wrong approaches with its SAP-2027 Section 3.1 / 2.1 / 3.4 refutations (residual SD `42.32 CU` full-curve / `54.15 CU` inside window vs `27.12 CU` noise floor, `>23,000 nats` log-likelihood deficit, `41.7%` of runs showing secondary peaks `> 90 CU` outside `[-12, +12]`, and exclusion of 24 eligible completed runs).
4. **(required, not blocking) Save deliverable files with both platform runs before final audit:** Ensure the platform run captures both the solver's JSON/Excel deliverables and two independent responses so the final difficulty gate does not rest on a single text-only run.

---

## improve
1. Consider noting the slight asymmetry between the Step 1 Gaussian-prior Warped-FPCA EM point estimate (`213.5 CU`, `kappa_sync = 2.647`) and the nonparametric free-prior NPMLE estimate (`207.1 CU`, `kappa_sync = 2.567`, which fits the bimodal distribution of the antithetic stage-specialization mode with `~2,400` extra nats of marginal likelihood); both select Burst-Elastic Compute with ample margin.
2. In Step 1, note that pooling the widest warp and basis perturbations (`2.497` non-power logit warp to `2.769` 22-term cosine, spread `0.272`) leaves a `0.303` margin from the point estimate (`2.647`) to the `2.95` boundary (`0.181` from the highest variant), which is clear on the right side of the line but narrower than `2x` the full cross-family spread.

---

## reasoning
Your solution is mathematically sound, internally consistent, and cleanly pinned by SAP-2027 and the 2026 operating archives: every figure across Steps 1, 2, 3, and Combine reproduces in code, every tempting shortcut (including Run 1's local Gaussian peak-offset alignment, which stacks negatively correlated Stage 1 and Stage 2 peaks onto offset 0, breaks the normalized `[0, 1]` cycle clock, drops 24 eligible runs, and leaves `42.32 CU` full-curve residual SD against the `27.12 CU` noise floor with `>23,000 nats` log-likelihood loss) is empirically and definitionally refuted, and the three steps are genuinely independent and hard. However, the task fails the difficulty gate because Run 1 missed only Step 1 (and therefore the combined recommendation), while solving both Step 2 (`C_9 = 0.5780`, `BSS_9 = 0.3711`) and Step 3 (`E[N_breach] = 61.62`, `E[Excess] = 272.34`) cleanly using principled, valid methods well inside the rubric bands. Under the fair v6 rubric, Run 1 scores `0.66` (`>= 0.50`; still `0.60` even without the denominator item), so at least one additional hard step must stump strong runs before submission.

---

## feedback
Your MERIDIAN-9 rollout task has a realistic governance structure with three genuinely independent statistical chains, and your Step 1 compute-registration problem is pinned and works as intended. All of your figures reproduce from the 2026 archives, and Run 1's peak-offset alignment (`308.91 CU`, Compute Peak Factor `3.830`, Dedicated-Peak Compute) is a genuine methodological error that stacks negatively correlated Stage 1 and Stage 2 bursts, breaks the normalized cycle clock, and leaves `42.32 CU` residual SD against the `27.12 CU` noise floor.

The blocking issue is that the task is too easy: Run 1 scored `66%` on the rubric (above the `< 50%` gate) because it earned full credit on Step 2 (`C_9 = 0.5780`, `BSS_9 = 0.3711`) and Step 3 (`E[N_breach] = 61.62`, `E[Excess] = 272.34`), missing only Step 1 and the recommendation.

Keep Step 1 intact, and analytically harden Step 2 or Step 3 (or add a fourth independent hard step) so strong runs miss at least two hard steps and average below `50%`. Also widen your written Step 1 band to `201.0 to 224.0 CU` (`2.48 to 2.79`), add Run 1's valid and wrong routes to the alternatives box, and re-run with saved deliverables and two responses. For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends authorizing the 2027 MERIDIAN-9 rollout on Burst-Elastic Compute with Tier-2 Elevated SLA Reserve, rejecting containment and all other postures and tiers. | 15 | Rec | Fail | n/a |
| 2 | JSON reports synchronized peak active compute load P_sync between 201.0 and 224.0 CU and Compute Peak Factor kappa_sync between 2.48 and 2.79. | 19 | 1 | Fail | n/a |
| 3 | Workbook reconciles conformed grand mean active compute load P_bar_hist across the 1,600 completed 2026 runs between 80.5 and 80.8 CU. | 3 | 1 | Pass | n/a |
| 4 | JSON reports unified 9-model population Top-10% anomaly capture rate C_9 between 0.5664 and 0.6066. | 15 | 2 | Pass | n/a |
| 5 | JSON reports unified 9-model population Brier skill score BSS_9 (reference Brier 0.09) between 0.3631 and 0.4127. | 12 | 2 | Pass | n/a |
| 6 | JSON reports expected breaching 2027 stress batches E[N_breach] (45 or more of 60 exceptions) between 59.77 and 65.33. | 14 | 3 | Pass | n/a |
| 7 | JSON reports expected total excess exceptions E[Excess] (max(0, K_b - 44)) across the 200 scheduled stress batches between 254.8 and 308.5. | 12 | 3 | Pass | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.66 | n/a |

Stumped Run 1: items 1 (Rec) and 2 (step 1).
Run 1 got right: items 3 (step 1 denominator), 4 and 5 (step 2), 6 and 7 (step 3), and instruction following.
Steps no run missed: step 2 (items 4 and 5) and step 3 (items 6 and 7) did not stump Run 1.
