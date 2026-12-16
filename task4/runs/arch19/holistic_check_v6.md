# Holistic Audit v6 Report: task4 (arch19)

## Provenance (manifest.json)
- **task:** `task4`
- **mode:** `holistic` (single-response mode: Run 2 omitted per v6 No-output rule)
- **client_text:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **md5 (`prompt.txt`):** `3e880f0938bf9eb1cd00f2b99e48d84f`
- **md5 (`target.zip`):** `23ee75bcab481a10f9fac291a1b58547`
- **md5 (`submission.md`):** `725d48d4d52f10360e38284bb13a30a2`
- **md5 (`runs/arch19/run1.md`):** `739e23c6ab7cf6e26534c6d4bb1cbacc` (21,138 chars; 0 deliverable files saved)
- **run2:** none (single-response mode; treated as uninformative and omitted from gate average)
- **input_files:** 13 files under workspace `inputs/`

---

## Step 0: Pre-flight
1. **Answer present:** Passed. Final recommendation, supplementary answers (all six 2027 statistical forecasts with values and bands), step-by-step solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and alternatives box are all populated with computed values.
2. **Inputs belong to this task:** Passed. All entities (Yarra Predictive Systems Pty Ltd, MERIDIAN-9, four Australian clearing hubs MEL-01, SYD-02, BNE-03, PER-04), policy (`SAP-2027-R1`), dates (2026 operating archives, valuation as-of 31 December 2026, January 2027 launch), and all 13 file names match the prompt and the author's answer.

---

## Output

- **verdict:** `passed`
- **score:** `5`
- **failed_checks:** `none`

### summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.35, Run 2 n/a (no output), mean 0.35, passed (below 0.50; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: passed (score 5)

### figures_checked
- **Final Recommendation (Authorization, Compute Posture, SLA Reserve Tier):** Audit: Authorize January 2027 MERIDIAN-9 rollout on Burst-Elastic Compute (CP-1) with Tier-2 Elevated SLA Reserve (RT-2, AUD 7.5M funded), rejecting Standard/Dedicated-Peak Compute, Tier-1 Reserve, and Tier-3 Containment/Hold. Author: Authorize on Burst-Elastic Compute with Tier-2 Elevated SLA Reserve (AUD 7.5M funded). **Agree.**
- **Conformed archive totals (SAP-2027 Sections 2.1 to 2.3):** Audit: 1,600 completed pipeline runs / 96,000 observations (52 aborted, 38 superseded excluded from 1,690 registry / 99,754 profile rows); 800 active 160-hour clearing streams / 14,097 unique events / 13,297 transitions / 0 zero-event streams (36 non-production streams / 600 rows and 185 stale duplicate retransmissions excluded from 14,882 raw rows); 20,000 consecutive native-CU production load intervals (280 SHADOW_REPLAY dropped from 20,280 rows, 7,008 pre-August deci-CU rows divided by 10, 145 FINALIZED SQLite restatements applied and 145 SUPERSEDED_PRELIM excluded). Author: identical counts across all three archives. **Agree.**
- **Grand mean active compute load (`P_bar_hist`):** Audit: `80.660523 CU` (`7,743,410.208 / 96,000`). Author: `80.66 CU`. **Agree.**
- **Synchronized peak active compute load (`P_sync`, SAP-2027 Section 3.1):** Audit: `213.52 CU` (26-knot RBF warped-FPCA EM, residual SD `30.23 CU`, log-warp SD `0.833`; 14 well-specified valid variants span `200.55 to 216.41 CU`). Author: `213.5 CU` (band `201.8 to 220.1 CU`, residual SD `30.25 CU`, log-warp SD `0.833`). **Agree.**
- **Compute Peak Factor (`kappa_sync = P_sync / P_bar_hist`):** Audit: `2.6472` (`213.52 / 80.660523`; 14 well-specified variants span `2.4864 to 2.6830`, all in Burst-Elastic `[2.00, 2.95)`). Author: `2.647` (band `2.502 to 2.728`). **Agree.**
- **Stationary fixed-clock risk exceedance (`P_stat`, `X > 1.40`, SAP-2027 Section 3.2):** Audit: `0.0810` (75-pt linear-interp FK-OU MLE, LL `-60,390.71`; `0.0812` at 95/115 pts; nearest-grid-point FK-OU at author parameters reproduces exact LL `-60,434.50` vs non-preferential CT-OU `-63,036.38`; 15 valid continuous-diffusion variants span `0.0750 to 0.0844`). Author: `0.0811` (band `0.0753 to 0.0865`). **Agree.**
- **Stationary expected excess risk (`E_stat_excess = E[max(0, X - 1.40)]`):** Audit: `0.0367` (`M=75`) to `0.0368` (`M=95, 115`); 15 valid variants span `0.0362 to 0.0384`. Author: `0.0369` (band `0.0350 to 0.0394`). **Agree.**
- **Unbuffered streaming burst breach probability (`P_burst`, `X > 405.0 CU`, SAP-2027 Section 3.3):** Audit: `0.01167` (4-tap Shifted-Gamma frequency-domain MLE empirical, `h = [0.0508, 0.1406, 0.2899, 0.5187]`), `0.01152` (5-tap SG, LogNormal, InvGauss, EMG, Johnson-SU, sample-ACF max-phase, MoM Shifted-Gamma), `0.01182` (author `h_hat = [0.052, 0.1407, 0.2899, 0.5175]` empirical); 17 valid variants span `0.01106 to 0.01258`. Author: `0.0118` (band `0.0111 to 0.0128`). **Agree.**
- **Expected per-interval excess unbuffered burst load (`E_burst_excess = E[max(0, X - 405.0)]`):** Audit: `0.4575 CU` (4-tap SG-MLE empirical), `0.4511 to 0.4600 CU` (other non-Gaussian MLEs, ACF max-phase, EVT POT), `0.4622 CU` (author `h_hat` empirical), `0.4756 CU` (MoM Shifted-Gamma); 17 valid variants span `0.4353 to 0.4908 CU`. Author: `0.462 CU` (band `0.437 to 0.497 CU`). **Agree.**
- **Annual SLA Loss Exposure (`178.0 * P_stat * E_burst_excess`, SAP-2027 Section 4.2):** Audit: `AUD 6.664M` (`178 * 0.0810 * 0.4622`) or `AUD 6.613M` (`178 * 0.0812 * 0.4575`); full 15 x 17 Cartesian variant grid spans `AUD 5.811M to AUD 7.373M`, all inside Tier-2 Elevated SLA Reserve `[AUD 5.40M, AUD 7.75M)`. Author: `AUD 6.672M` (`AUD 6.67M`; valid route range `AUD 6.143M to AUD 7.340M`). **Agree.**
- **Author's claimed shortcuts and diagnostics (Part A internal consistency):** All reproduced in code. Step 1: cross-sectional mean `94.68 CU` (`kappa 1.1738`, residual SD `72.47 CU`, 2nd-diff noise floor `27.12 CU`), rigid shift `3.544` (author `3.560`), GCV smoothing-spline max `3.580` (author `3.372`, both Dedicated-Peak), single-template elastic EM `3.777` / residual SD `38.82 CU` / LL loss `20,992 nats` (author `3.718` / `39.51` / `22,786`, same call and massive LL loss), local Gaussian peak centering `3.855 to 3.880` (author `3.959`, both Dedicated-Peak). Step 2: raw `0.4911`, per-stream `0.4793`, LOCF `0.4118`, trapezoidal `0.4124`, linear/hourly interp `0.3907 / 0.3953`, non-pref CT-OU `0.4298` (`mean 1.233`, joint LL `-63,036.38`), Cox IIW `0.3950` (`b = 0.2467`), short-gap right-censored IIW `0.1915 / 0.1495 / 0.1061` at `1.0 / 0.5 / 0.1h` (author `0.1939 / 0.1527 / 0.1098`). Step 3: sample ACF lags 1 to 5 `[0.5253, 0.2327, 0.0714, -0.0030, 0.0023]`, time-reversibility lag-1 `z = -16.92` / bicov `-17.46`, lag-2 `-14.52`, raw Y `0.0137 CU`, Gaussian MA(3) `0.0005 CU`, AR(8) `0.1011 CU`, min-phase MA(3) `h_min = [0.5203, 0.2885, 0.1396, 0.0516]` (`min 86.47 CU`, `E = 0.1112 CU`, `c3z = -6.12`), uniform 4-tap Wiener `1.579 CU` (`reg = 0.002`), Johnson-SU LL gain `14,710.6 nats` exact, `c3z` reduced `-6.12 to -1.10`. **Agree.**

### alternatives_table
- **Step 1 Warped-FPCA EM basis/prior/warp variants (RBF-22/26/30, extended RBF, BSpline-16/20, Cosine-22, wider grid `[-2.8, 2.8]`, correlated prior, NPMLE free prior, logit warp, parametric 2-bump warped MLE)** | Source: box valid route | Figure & Call: `P_sync` `200.55 to 214.90 CU`, `kappa_sync` `2.4864 to 2.6642` -> **Burst-Elastic Compute** (reaches author's answer) | Pin: valid route (sets band; note BSpline-16 at `200.55 / 2.4864` sits slightly below author's `201.8 / 2.502` lower edge).
- **Step 1 Warped-FPCA with 2 amplitude modes (`FPCA-2`) & Warped Mixture (`K=3`, `K=2`)** | Source: you / choice point | Figure & Call: `FPCA-2` `216.41 CU (2.6830, sig_e 29.30)`; `K=3` mixture `209.51 CU (2.5974, LL -4,464 nats worse)`; `K=2` mixture `195.47 CU (2.4233, LL -11,129 nats worse)` -> all **Burst-Elastic Compute** (reaches author's answer) | Pin: valid routes (confirm Burst-Elastic invariance across model families).
- **Step 1 Masked Gaussian peak centering (`0.08 <= m <= 0.92`) / single-template elastic warping / rigid shift / GCV spline maxima** | Source: Run 1 + box wrong approach + notes | Figure & Call: Run 1 `308.11 CU (kappa 3.820)`; audit reproductions `285.9 to 312.9 CU (kappa 3.544 to 3.880)` -> **Dedicated-Peak Compute (CP-2)** | Pin: **Stated + forced.** SAP-2027 Section 3.1 defines `P_sync` as *"the maximum over the normalized cycle clock of the population-mean underlying active compute profile under synchronized scheduling"*, not the mean of per-run maxima; SAP-2027 Section 3.4 requires *"empirical consistency against the settled 2026 archives."* In the archive, 341 runs exhibit two simultaneous peaks (`s ~ 0.25, 0.75`) with peak correlation `r = -0.616` (early/late half load correlation `r = -0.611`); single-template warping leaves residual SD `38.82 CU` vs noise floor `27.12 CU` and loses `>20,000 nats` of marginal log-likelihood vs warped-FPCA (`30.23 CU`). Class: **stated / forced**.
- **Step 1 Cross-sectional timestamp averaging** | Source: box wrong approach + notes | Figure & Call: `94.68 CU (kappa 1.1738)` -> **Standard Compute (CP-0)** | Pin: **Stated + forced.** SAP-2027 Section 3.1 specifies synchronized scheduling *"rather than experiencing run-specific cycle-timing shifts"*, and Section 3.4 rules out residual SD `72.47 CU` vs the `27.12 CU` noise floor. Class: **stated / forced**.
- **Step 2 Killed-generator Feynman-Kac OU variants (M=55/75/95/115, domains `[-4,5]`/`[-5.5,6.5]`, capped 6/8/12/h, softplus, log-quadratic, interior-only, `dt >= 0.015h` trim) plus Killed Student-t and Skew-Normal diffusions** | Source: box valid route + you | Figure & Call: `P_stat` `0.0750 to 0.0844`, `E_stat_excess` `0.0362 to 0.0384` (Student-t snaps to `nu = 348.3`, Skew-Normal to `a = +0.0027`) -> combined with Step 3 gives `AUD 5.81M to AUD 7.37M` -> **Tier-2 Authorized** (reaches author's answer) | Pin: valid routes (set band; note softplus `0.0750` sits `0.0003` below author's `0.0753` lower edge).
- **Step 2 Continuous-time 2-state Markov chain (CTMC) with Gaussian emissions (plus 3-state and 4-state CTMC)** | Source: Run 1 + you | Figure & Call: Run 1 `CTMC-2`: `P_stat = 0.3166`, `E_stat_excess = 0.1734`, `LL = -61,666.19` -> `AUD 26.09M` **Tier-3 Hold**; `CTMC-3`: `0.2431` (`LL = -61,028.97`); `CTMC-4`: `0.2057` (`LL = -60,801.26`) | Pin: **Stated + forced.** SAP-2027 Section 3.2 refers to each stream's *"continuous-time risk index"* and Section 3.4 mandates *"empirical consistency against the settled 2026 archives."* At short gaps `dt < 0.05h` (`n = 374`), observed `SD(dX) = 0.2656` and `corr(X_prev, X_next) = 0.9532` with exact diffusive scaling `Var(dX)/dt ~ 2.54 to 2.99`, whereas Run 1's 2-state CTMC predicts `SD(dX) >= sqrt(2)*0.673 = 0.951` (>3.5x too large in SD, >12x in variance). Moreover, adding states monotonically improves full-path LL (`-61,666 -> -61,029 -> -60,801 -> -60,391` for 5-param continuous killed-OU, a `+1,275.5`-nat gain with 3 fewer parameters). Class: **stated / forced**.
- **Step 2 Raw empirical, LOCF, trapezoidal, hourly interpolation, non-preferential CT-OU, Cox IIW, short-gap right-censored IIW** | Source: box wrong approach + notes | Figure & Call: `P_stat` `0.3907 to 0.4911` (short-gap IIW `0.1915 / 0.1495 / 0.1061` at `1.0 / 0.5 / 0.1h`) -> paired with Step 3 gives `AUD 8.7M to AUD 40.5M` **Tier-3 Hold** (or `AUD 2.17M` Tier-1 if paired with min-phase MA(3)) | Pin: **Stated + standard practice + forced.** SAP-2027 Section 3.2 targets *"stationary fixed-clock probability ... at an arbitrary calendar instant"* despite *"adaptive event-driven telemetry"*; ignoring preferential sampling / state-dependent length bias is a standard methodological error, and non-preferential CT-OU loses `2,645.7 nats` of full-path joint log-likelihood (`-63,036.4` vs `-60,390.7`) under Section 3.4. Class: **stated / forced**.
- **Step 3 Non-minimum-phase deconvolution variants (4-tap/5-tap Shifted-Gamma, Weibull, LogNormal, InvGauss, EMG, Johnson-SU MLEs, trim=250, backward recursion, ACF max-phase reflection, EVT POT GP, MoM Shifted-Gamma, Run 1 MoM SG, Lii-Rosenblatt 2+3, Cumulant 2+3+4, Donoho MED)** | Source: box valid route + Run 1 | Figure & Call: `P_burst` `0.01106 to 0.01258`, `E_burst_excess` `0.4353 to 0.4908 CU` (Run 1: `0.01130`, `0.4630 CU`) -> combined with Step 2 gives `AUD 5.81M to AUD 7.37M` -> **Tier-2 Authorized** (reaches author's answer) | Pin: valid routes (set band; note Cumulant 2+3+4 at `0.01106 / 0.4353` sits slightly below author's `0.0111 / 0.437` lower edge).
- **Step 3 Invertible minimum-phase MA(3) (`h_min`), mixed-phase twins, raw buffered Y, Gaussian MA(3), AR(8) whitening, naive uniform 4-tap Wiener** | Source: box wrong approach + notes + choice point | Figure & Call: `h_min` `P = 0.00465, E = 0.1112 CU` (gives `AUD 1.60M` Tier-1 with true `P_stat`, or `AUD 6.22M` Tier-2 with Run 1's wrong `P_stat`); mixed-phase `E = 0.1985 to 0.3645 CU`; raw Y `0.0137 CU`; Gaussian MA(3) `0.0005 CU`; AR(8) `0.1011 CU`; uniform Wiener `1.579 CU` (`AUD 22.8M` Tier-3) | Pin: **Stated + forced.** SAP-2027 Section 3.3 targets *"direct unbuffered 15-minute streaming settlement"* and Section 3.4 mandates empirical consistency. Buffered increments fail time-reversibility (`lag-1 z = -16.92`, `lag-2 -14.52`); `h_min` and mixed-phase twins leave strong nonlinear/3rd-order residual dependence (`Residual^2 ACF lag-1 = 0.443`, `c3z = -6.12`, `z(x y^2) = +24.06`), break the `260 CU` lower support (`min = 86.5 CU`), and lose `14,710.6 nats` (`10,571` to `13,594` nats for mixed twins) of Johnson-SU log-likelihood vs `h_max` (`Residual^2 ACF = -0.010`, `c3z = -1.10`). Class: **stated / forced**.
- **Track schedule (`Provisional_Aug2026`), background files (`meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, `support_ticket_queue_2026.csv`), or un-conformed rows / zero-clipped active loads** | Source: choice point | Figure & Call: would shift thresholds or sample means | Pin: **Stated.** Explicitly barred by SAP-2027 Sections 1.2, 1.3, 2.1 to 2.3, 3.1, `governance_correspondence_nov2026.txt`, and `meridian9_changelog_2026.txt`. Class: **stated**.
- **Alternatives box assessment:** Filled (3 grouped valid-route entries covering all three steps, all reaching the author's call; 2 tempting wrong-approach entries with valid pins), **missing one call-changing tempting wrong approach used by Run 1** (2-state CTMC-modulated Gaussian HMM in Step 2, which gives `P_stat = 0.3166` and `AUD 26.09M` Tier-3 Hold, ruled out by SAP-2027 Section 3.4 short-gap continuity and 1,275-nat likelihood loss; logged as non-blocking must-fix).

### prompt_instructions
- *"Should Yarra Predictive Systems authorize the 2027 MERIDIAN-9 settlement screening rollout under SAP-2027, or hold it in containment, and which compute posture and SLA reserve tier apply?"* -> Literal solver evaluates SAP-2027 Sections 4.1 to 4.3 against `Ratified_Nov2026` and commits to Authorization/Hold, Compute Posture, and SLA Reserve Tier. Author matches literally.
- *"Base the determination on the settled 2026 operating archives ahead of the January launch."* -> Literal solver conforms only the settled 2026 MERIDIAN-9 archives in SAP-2027 Section 2 as of 31 December 2026, excluding Section 1.2 background files. Author matches literally.
- *"Put the rollout configuration and primary 2027 statistical forecasts in a JSON file for production deployment, with an Excel workbook backing every figure for the external risk assurance review."* -> Literal solver produces a machine-readable JSON configuration with determination, posture, reserve tier, operating-axis figures, and all six Section 3 forecasts, plus a live-formula Excel audit workbook opening on the executive mandate summary reconciling all figures to the conformed 2026 archives (SAP-2027 Section 4.4). Author matches literally.

### margin
- **Compute Posture (`kappa_sync`):** Point estimate `2.647` against `Ratified_Nov2026` Burst-Elastic boundaries `[2.00, 2.95)`. Range across 14 well-specified defensible variants: `2.4864 to 2.6830` (author stated range `2.540 to 2.690`; even misspecified `K=2` warped mixture gives `2.4233`). Zero variants cross either boundary; gap from upper variant `2.6830` to `2.95` is `0.2670` (`1.36x` the `0.1966` spread, less than 2x). **Status: thin (note).**
- **Annual SLA Loss Exposure (`AUD M`):** Point estimate `AUD 6.672M` (audit `AUD 6.61M to 6.66M`) against `Ratified_Nov2026` Tier-2 boundaries `[AUD 5.40M, AUD 7.75M)`. Full 15 x 17 Cartesian range across all defensible Step 2 and Step 3 variants: `AUD 5.811M to AUD 7.373M` (author stated range `AUD 6.143M to AUD 7.340M`). Every single defensible variant stays strictly inside `[AUD 5.40M, AUD 7.75M)` with zero crossings, while the gap from the extreme upper Cartesian corner (`7.373M`) to `7.75M` (`AUD 0.377M`, or `AUD 1.078M` from the `6.672M` point estimate) is less than twice the `AUD 1.562M` Cartesian spread (`AUD 1.197M` author spread). **Status: thin (note).**

### reproducibility
- `no random step` (all three estimation steps in the author's solution use deterministic quadrature EM, deterministic tridiagonal spectral eigendecomposition L-BFGS-B, and deterministic frequency-domain / backward-recursion deconvolution).

### giveaways
- None found across all 13 input files (checked PDF text/metadata, XLSX sheets/visibility/comments/formulas/properties, TXT, JSON, SQLite, CSV/TSV).

### result_map
- **R1:** Synchronized 2027 peak active compute load (`P_sync`), Compute Peak Factor (`kappa_sync`), and Compute Posture (`CP-1 Burst-Elastic`) from `pipeline_cycle_profiles_2026.csv` + `pipeline_registry_2026.tsv` | Author label: `Independent step 1` | Hard: `yes` | Depends on: `none` | Weight share: `25%` (Items 2, 3).
- **R2:** Stationary fixed-clock risk exceedance probability (`P_stat`) and expected excess risk (`E_stat_excess`) from `adaptive_risk_monitor_2026.csv` + `clearing_stream_registry_2026.json` | Author label: `Independent step 2` | Hard: `yes` | Depends on: `none` | Weight share: `25%` (Items 4, 5).
- **R3:** Unbuffered 15-minute streaming burst breach probability (`P_burst`) and expected per-interval excess burst load (`E_burst_excess`) from `buffered_settlement_load_2026.csv` + `clearing_buffer_audit_2026.sqlite` | Author label: `Independent step 3` | Hard: `yes` | Depends on: `none` | Weight share: `25%` (Items 6, 7).
- **Pair test:**
  - `(R1, R2)`: Disjoint archives and unrelated statistical problems (functional amplitude-phase registration vs preferentially sampled continuous-time diffusion); a solver who runs warped-FPCA on pipelines can still fit a 2-state CTMC or LOCF to adaptive risk, and vice versa.
  - `(R1, R3)`: Disjoint archives and unrelated problems (functional registration vs non-minimum-phase blind deconvolution); Run 1 empirically solved R3 while missing R1.
  - `(R2, R3)`: Disjoint archives and unrelated problems (killed-generator diffusion vs non-minimum-phase MA deconvolution); Run 1 empirically solved R3 while missing R2.
- **Independent steps count:** `3` independent steps, `3` hard.
- **One main recommendation:** `yes` (single unified rollout authorization mandate pairing Compute Posture with SLA Reserve Tier under SAP-2027 Section 4.3).
- **One-insight sentence:** *"Model the adaptive risk process as a continuous-state Ornstein-Uhlenbeck diffusion with exponential state-dependent polling intensity using a killed-generator Feynman-Kac full-path likelihood"* (or the analogous single-sentence modeling hint for R1 or R3) unlocks at most **25%** of the rubric (one step), leaving the other two independent analytical chains (50%) and final recommendation unassisted.

### insight_type
- `none` (all three steps are genuine, full-dataset methodological analyses; SAP-2027 defines only estimands, conformation rules, thresholds, and empirical consistency without prescribing statistical methods, and no planted defect, shallow confounder, single reading, or replay decides the call).

### fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25, R2: 25, R3: 25 |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (6 IF + 4 supporting) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.1% (`P_sync` upper side: +3.09%, lower side: -6.09%) |
| Linked bands agree by arithmetic | yes (`200.5 / 80.660523 = 2.486`, `220.1 / 80.660523 = 2.729`) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

### run_scores
- **Run 1 score:** `0.35` (35/100; graded substantively from Run 1's final response alone because Run 1's deliverable files were not saved in the workspace; note that under strict missing-file failure for file-located criteria, Run 1 would score `0.06`, also well below `0.50`).
- **Run 2 score:** `n/a` (no output; platform produced Response 1 only, excluded from gate average per No-output rule).
- **Mean of usable runs:** `0.35` (passed, below `0.50`; **gate rests on one run, thin evidence**).
- **Usable runs:** `1` (Run 1).
- **Instruction-following points assumed:** `6` (Items 10 to 15, 1 point each).
- **Shape:** Weight Run 1 failed = `65` (Items 1, 2, 3, 4, 5 across Rec, Step 1, Step 2); weight Run 1 earned = `35` (Items 6, 7, 8, 9, and 6 IF points across Step 3, Other, IF); highest run score = `0.35`. Run 1 failed two genuinely independent hard steps (Steps 1 and 2) plus the final recommendation.
- **Criteria graded from files:** `none` (0 deliverable files were saved for Run 1; graded from Run 1's final response alone).
- **First-break label (Run 1):** `method_shortcut` | Evidence: Run 1 conformed all three 2026 archives accurately and solved Step 3 (`P_burst = 0.01130`, `E_burst_excess = 0.4630 CU`), but used insufficient methodological simplifications on both Step 1 (masked Gaussian peak centering yielding `P_sync = 308.11 CU`, `kappa_sync = 3.820`, Dedicated-Peak Compute) and Step 2 (2-state CTMC-modulated Gaussian HMM yielding `P_stat = 0.3166`, `E_stat_excess = 0.1734`, `Annual_SLA_Exposure_M = AUD 26.09M`, Held in Containment) | Noticed the deciding issue: `no` (addressed timing shifts, preferential sampling, and non-minimum-phase deconvolution conceptually, but missed antithetic two-stage amplitude variation in Step 1 and continuous-state diffusion dynamics in Step 2).

### lost_points
**Run 1:**
- Item 1 (15 pts, `REC`): Recommended `"HELD IN CONTAINMENT - do not authorize ... Dedicated-Peak Compute (CP-2) and Tier-3 Containment / Hold (RT-3)"` in final response instead of Authorizing on Burst-Elastic Compute with Tier-2 Elevated SLA Reserve.
- Item 2 (15 pts, `R1`): Reported `P_sync = 308.1117 CU` and `kappa_sync = 3.8199` in final response (and sensitivities `306.51 to 313.31 CU`), outside `200.5 to 220.1 CU` / `2.486 to 2.729`.
- Item 3 (10 pts, `R1`): Classified Compute Posture as `Dedicated-Peak Compute (CP-2)` in final response instead of `Burst-Elastic Compute (CP-1)`.
- Item 4 (15 pts, `R2`): Reported `P_stat = 0.3166` in final response, outside `0.0750 to 0.0865`.
- Item 5 (10 pts, `R2`): Reported `E_stat_excess = 0.1734` in final response, outside `0.0350 to 0.0394`.

### must_fix
- `(required, not blocking)` Add Run 1's tempting Step 2 wrong approach (a 2-state continuous-time Markov chain with Gaussian emissions, giving `P_stat = 0.3166`, `E_stat_excess = 0.1734`, and `AUD 26.09M` Tier-3 Hold) to the tempting wrong approaches in the Alternatives box, citing SAP-2027 Section 3.4 empirical consistency: short-gap continuity (`SD(dX) = 0.266` observed at `dt < 0.05h` vs `>= 0.951` predicted) and the `1,275.5`-nat full-path log-likelihood loss relative to continuous-state killed-OU diffusion.

### improve
1. **Thin variant-spread margins (note only):** Every defensible variant stays cleanly inside `[2.00, 2.95)` for `kappa_sync` and `[AUD 5.40M, AUD 7.75M)` for Annual SLA Exposure with zero crossings, but the upper gap from the extreme Cartesian exposure variant (`AUD 7.37M`) to `AUD 7.75M` (`AUD 0.38M`, or `AUD 1.08M` from the `AUD 6.672M` point estimate) is less than twice the full variant spread (`AUD 1.56M`), and similarly for `kappa_sync` (`2.683` to `2.95`). If you ever regenerate parameters, widening the Tier-2 / Burst-Elastic headroom slightly would move both margins from thin to clear.
2. **Slightly widen lower band edges in supplementary answers:** Lowering the stated lower band edges by ~0.5% (`P_sync` `201.8 -> 200.5 CU`, `kappa_sync` `2.502 -> 2.486`, `P_stat` `0.0753 -> 0.0750`, `P_burst` `0.0111 -> 0.0110`, `E_burst_excess` `0.437 -> 0.435 CU`) would ensure even coarse-knot B-splines (16 knots), softplus intensity, and 2nd+3rd+4th cumulant matching sit inside the author's published intervals.
3. **Archive Run 2 and deliverable files:** Saving Run 1's JSON/workbook artifacts and a second independent platform run will remove the single-run thin-evidence caveat on the difficulty gate.

### reasoning
All four parts of the audit pass cleanly. In Part A, every archive conformation total, all six SAP-2027 Section 3 statistical forecasts (`P_sync = 213.52 CU`, `kappa_sync = 2.6472`, `P_stat = 0.0810 to 0.0812`, `E_stat_excess = 0.0367 to 0.0368`, `P_burst = 0.01152 to 0.01182`, `E_burst_excess = 0.4516 to 0.4622 CU`), the combined exposure (`AUD 6.61M to 6.67M`), the recommendation (Authorize on Burst-Elastic Compute with Tier-2 Elevated SLA Reserve), and the author's shortcut diagnostics reproduced directly from the 13 shipped files. In Part B, every answer-changing alternative, including both of Run 1's failing methods (masked Gaussian peak centering in Step 1 and 2-state CTMC HMM in Step 2) and minimum-phase MA(3) deconvolution in Step 3, is ruled out by SAP-2027's estimand definitions and Section 3.4 empirical consistency checks backed by large data and likelihood gaps (>20,000 nats in Step 1, 1,275.5 nats and >3.5x short-gap SD mismatch in Step 2, and 14,710.6 nats plus time-reversibility `z = -16.9` in Step 3), while all 46 tested valid routes across the three steps stay strictly on the author's side of every boundary with no random steps and no giveaways. In Part C and Part D, the task rests on three genuinely independent, hard analytical steps over disjoint archives (25% / 25% / 25%, largest item 15%), and Run 1 scored `0.35` substantively from its final response (passing Step 3 and archive conformation while failing Steps 1, 2, and the recommendation), clearing the `< 0.50` gate (noting single-run thin evidence with Run 2 omitted under the No-output rule).

### feedback
Your task is well designed, mathematically rigorous, and fully reproducible: all six 2027 statistical forecasts, the archive conformations, and the Burst-Elastic / Tier-2 authorization call reproduce cleanly across every defensible modeling variant, and Run 1 scored 0.35 on the fair rubric by missing two independent hard steps (Steps 1 and 2) while solving Step 3. Because Run 2 had no output, the gate rests on Run 1 alone (graded substantively from its final response since deliverable files were not saved). As one non-blocking cleanup, add Run 1's 2-state CTMC-modulated Gaussian HMM (`P_stat = 0.3166`, `AUD 26.09M` Tier-3 Hold) to the tempting wrong approaches in your Alternatives box, noting that SAP-2027 Section 3.4 rules it out via short-gap continuity (`SD(dX) = 0.266` observed at `dt < 0.05h` vs `>= 0.951` predicted) and a 1,275-nat full-path log-likelihood loss relative to continuous-state killed-OU diffusion.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends authorizing the 2027 MERIDIAN-9 rollout on Burst-Elastic Compute with Tier-2 Elevated SLA Reserve, rejecting containment/hold and other tracks. | 15 | Rec | Fail | n/a |
| 2 | Reports synchronized peak active compute load P_sync between 200.5 and 220.1 CU (equivalently Compute Peak Factor kappa_sync between 2.486 and 2.729). | 15 | 1 | Fail | n/a |
| 3 | Classifies the SAP-2027 compute posture operating axis as Burst-Elastic Compute (CP-1), rejecting Standard Compute and Dedicated-Peak Compute. | 10 | 1 | Fail | n/a |
| 4 | Reports stationary fixed-clock risk exceedance probability P_stat (X > 1.40) between 0.0750 and 0.0865. | 15 | 2 | Fail | n/a |
| 5 | Reports stationary fixed-clock expected excess risk E_stat_excess between 0.0350 and 0.0394. | 10 | 2 | Fail | n/a |
| 6 | Reports unbuffered per-interval burst breach probability P_burst (X > 405.0 CU) between 0.0110 and 0.0128. | 10 | 3 | Pass | n/a |
| 7 | Reports expected per-interval excess unbuffered burst load E_burst_excess between 0.435 and 0.497 CU. | 15 | 3 | Pass | n/a |
| 8 | Reports grand mean active compute load P_bar_hist across all 96,000 completed pipeline observations between 80.65 and 80.67 CU. | 2 | Other | Pass | n/a |
| 9 | Reconciles conformed 2026 archives to 1,600 pipeline runs, 800 active streams (14,097 events), and 20,000 native-CU load intervals (145 restatements), excluding background files. | 2 | Other | Pass | n/a |
| IF | Instruction following (6 items, 1 point each: JSON config, Excel workbook, executive summary tab, live formulas, AUD/as-of-date metadata, cross-file consistency) | 6 | | 6/6 | n/a |
| | **Score** | 100 | | 0.35 | n/a |

Stumped both runs (Run 1 only): items 1, 2, 3, 4, 5 (Rec, step 1, step 2).
Both runs got right (Run 1 only): items 6, 7, 8, 9 (step 3, Other) and 6/6 IF.
No run missed: Step 3 (items 6, 7).

---

Routes: SUBMIT (passed; score 5; Run 1 0.35 < 0.50 on single-response mode, thin evidence; 1 non-blocking Alternatives-box addition for Run 1's 2-state CTMC HMM)
