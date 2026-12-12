# Determinism Audit Report (Pass 2): ag_task12

In-house replay of the platform's Holistic Audit v6 in `determinism` mode (Step 0, Part A, Part B, plus Gates A to E), 2026-12-12; `prompt.txt` `8127843ee89cb0735560e394386a1146`, `target.zip` `b4356690e812b077b181ac4f597460e4`, `submission.md` `437cd392d99283171fee9429b8b2610c`; workspace `/tmp/holistic-ag_task12-determinism-ht6epurg` (13 input files; strict isolation observed; all scripts executed via `python3 -I` under `work/`).

## Verdict and Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: `127` (13 core deciding figures, 18 band bounds, 24 valid-route figures, 22 wrong-approach figures, and 50+ Step-by-Step / Combine intermediate and diagnostic figures)
- **mismatches**: `0`
- **decision_reproduces**: `yes` (`Core Invoice Discounting`, FY2027/28 Net Economic Contribution CAD 8.644M vs CAD 5.00M hurdle and runner-up `Cross-Border Export Factoring` CAD 4.805M)
- **determinism**: `pinned`
- **unpinned_forks**: `0` (26 forks and strongest rivals run in code; 0 answer-changing forks without a quoted Term Sheet or data-identity pin; 0/2,688 call flips across the independent defensible Cartesian grid)
- **giveaways**: `none`
- **Gates A to E**: Gate A `PASS` | Gate B `PASS` | Gate C `PASS` | Gate D `PASS` | Gate E `PASS`
- **Fix**: `none` (two minor non-blocking prose clarity notes recorded at the end)

---

## Step 0: Pre-flight

1. **Answer present**: `PASS`. Final Recommendation, Answers to the Supplementary Questions, Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes and 2 tempting wrong approaches) are all present with full computed values.
2. **Inputs belong to this task**: `PASS`. All 13 shipped files belong to Laurentian Commercial Factoring Inc. (Montreal & Toronto), dated on or before the 14 May 2027 Investment Committee release (`30 April 2027` archive close for daily/monthly ledgers; `2027Q1` close for quarterly credit-loss books) covering the FY2027/28 operating window (`1 July 2027` to `30 June 2028`) and the four candidate choices (`Core Invoice Discounting` / `CORE_DISC`, `Cross-Border Export Factoring` / `XBDR_EXPT`, `Industrial Supply-Chain Confirming` / `INDL_CONF`, and `Pass` below CAD 5.00M). Exact cross-file parity was verified in code across `Laurentian_FY28_Buyout_Term_Sheet.pdf` Table 1, all three sheets of `buyout_pro_forma_summary_fy28.xlsx`, `fy28_facility_lc_plan.csv` (36/36 monthly rows exact), `fy28_lane_lot_plan.csv`, and `fy28_tranche_treaty_terms.csv`.

---

## Part A: Solution Correctness (Gates A and B)

### 1. Independent Derivation vs Author Values (Deciding Figures and Bands)

Every deciding figure was derived independently in Python from the standardized raw ledgers before comparison against `submission.md`. All 13 core deciding figures and all 18 `+/-3%` band endpoints match exactly.

| Deciding item | Independent derivation (exact) | Author value | Author +/-3% band (verified) | Status |
|---|---|---|---|---|
| Main buyout call | `Core Invoice Discounting` | `Core Invoice Discounting` | n/a | Exact match |
| Step 1 Fee Revenue: `CORE_DISC` (CAD M) | `40.284118` | `40.284` | `[39.08, 41.49]` (`39.0756` to `41.4926`) | Exact match |
| Step 1 Fee Revenue: `XBDR_EXPT` (CAD M) | `49.712409` | `49.712` | `[48.22, 51.20]` (`48.2210` to `51.2038`) | Exact match |
| Step 1 Fee Revenue: `INDL_CONF` (CAD M) | `65.192130` | `65.192` | `[63.24, 67.15]` (`63.2364` to `67.1479`) | Exact match |
| Step 2 Carrying Charge: `CORE_DISC` (CAD M) | `6.988105` | `6.988` | `[6.78, 7.20]` (`6.7785` to `7.1977`) | Exact match |
| Step 2 Carrying Charge: `XBDR_EXPT` (CAD M) | `17.673095` | `17.673` | `[17.14, 18.20]` (`17.1429` to `18.2033`) | Exact match |
| Step 2 Carrying Charge: `INDL_CONF` (CAD M) | `33.767413` | `33.767` | `[32.75, 34.78]` (`32.7544` to `34.7804`) | Exact match |
| Step 3 Retained Stop-Loss ECL: `CORE_DISC` (CAD M) | `21.251867` | `21.252` | `[20.61, 21.89]` (`20.6143` to `21.8894`) | Exact match |
| Step 3 Retained Stop-Loss ECL: `XBDR_EXPT` (CAD M) | `23.634768` | `23.635` | `[22.93, 24.34]` (`22.9257` to `24.3438`) | Exact match |
| Step 3 Retained Stop-Loss ECL: `INDL_CONF` (CAD M) | `24.031166` | `24.031` | `[23.31, 24.75]` (`23.3102` to `24.7521`) | Exact match |
| Combine Net Economic Contribution: `CORE_DISC` (CAD M) | `8.644146` | `8.644` | Clears CAD 5.00M by `+3.644146M` | Exact match |
| Combine Net Economic Contribution: `XBDR_EXPT` (CAD M) | `4.804545` | `4.805` | Below CAD 5.00M hurdle; lead `+3.839601M` (`3.840` exact / `3.839` rounded diff) | Exact match |
| Combine Net Economic Contribution: `INDL_CONF` (CAD M) | `3.593551` | `3.594` | Below CAD 5.00M hurdle | Exact match |

### 2. Verification of All 6 Valid Routes and Both Wrong Approaches (Alternatives Box)

Every valid route and wrong-approach claim in the Alternatives Box was recomputed in code:

- **Valid Route 1 (`Step 1 QR tau=0.95`, exact LP HiGHS)**: Fee revenue `40.147189 / 49.449249 / 64.900326` vs author `40.147 / 49.449 / 64.900`; `CORE_DISC` NEC `8.507217` (`8.507`); call `Core Invoice Discounting`; all 3 figures inside Step 1 bands. **Exact match.**
- **Valid Route 2 (`Step 1 16-quantile-bin mean-x P97 OLS`)**: Fitted `(alpha, phi) = (0.972677, 0.332653)`, `(0.974999, 1.403889)`, `(0.970818, 1.241861)`; fee revenue `40.303398 / 50.176366 / 65.622371` vs author `40.303 / 50.176 / 65.622`; `CORE_DISC` NEC `8.663426` (`8.663`); call `Core Invoice Discounting`; all 3 figures inside Step 1 bands. **Exact match.**
- **Valid Route 3 (`Step 2 WLS (1/V^2)` no-intercept)**: Carrying charge `6.994938 / 17.678124 / 33.813154` vs author `6.995 / 17.678 / 33.813`; `CORE_DISC` NEC `8.637313` (`8.637`); call `Core Invoice Discounting`; all 3 figures inside Step 2 bands. **Exact match.**
- **Valid Route 4 (`Step 2 Huber robust regression with intercept`, statsmodels RLM HuberT)**: Carrying charge `6.973342 / 17.657598 / 33.943237` vs author `6.973 / 17.658 / 33.943`; `CORE_DISC` NEC `8.658909` (`8.659`); call `Core Invoice Discounting`; all 3 figures inside Step 2 bands. **Exact match.**
- **Valid Route 5 (`Step 3 exact profile REML + Gamma`, using REML GLS `mu_hat`)**: Recovered `(mu, tau, se) = (0.058168, 0.034363, 0.061194)`, `(0.059492, 0.022741, 0.105418)`, `(0.060576, 0.020834, 0.099407)`; retained ECL `21.390076 / 23.655904 / 24.253055` vs author `21.390 / 23.656 / 24.253`; `CORE_DISC` NEC `8.505937` (`8.506`); call `Core Invoice Discounting`; all 3 figures inside Step 3 bands. **Exact match.**
- **Valid Route 6 (`Step 3 ANOVA + Lognormal`)**: Retained ECL `21.615110 / 23.780047 / 24.168963` vs author `21.615 / 23.780 / 24.169`; `CORE_DISC` NEC `8.280903` (`8.281`); call `Core Invoice Discounting`; all 3 figures inside Step 3 bands. **Exact match.**
- **Tempting Wrong Approach 1 (`Rigorous standard banking route`: `alpha=1.0, phi=1.0` + program-FE `EAD ~ V + contractual_dso_days + C(program_id)` + i.i.d. CLT `Var/m`)**:
  - Step 1: `32.592000 / 58.634667 / 72.772333` (`32.592 / 58.635 / 72.772`). **Exact match.**
  - Step 2: `11.805976 / 14.360890 / 16.727483` (`11.806 / 14.361 / 16.727`). **Exact match.**
  - Step 3: `26.436655 / 26.626952 / 26.837981` (`26.437 / 26.627 / 26.838`). **Exact match.**
  - Combined NEC: `INDL_CONF` `25.406869` (`25.407`) vs `CORE_DISC` `-9.050631` (`-9.051`), flipping the call to `Industrial Supply-Chain Confirming`. **Exact match.**
  - Direct data-identity pin verified: `drawn_balance + active_lc > credit_limit` on `6,129 / 9,000 = 68.1000%` (`68.1%`) of all `CORE_DISC` facility-days and `2,171 / 2,250 = 96.4889%` (`96.5%`) of top-quartile active-LC days (vs `0.00%` in `XBDR_EXPT` and `INDL_CONF`), directly falsifying uniform 1-to-1 LC subtraction. All cited Term Sheet sections (2.3, 4.1, 4.2, 5.2) and archive data checks verified (`0.1351 vs 0.0308`; `24.45% vs 2.36%` for sector DSO/throughput, with Program-FE(V+DSO) even worse at `26.28%` sector-avg FE and `36.94%` program-specific FE; `0.00645 vs 0.00255`; ANOVA `F = 2.4453, p = 1.31e-191 < 1e-190`).
- **Tempting Wrong Approach 2 (`Reflex raw-archive route`: `alpha=1.0, phi=0.0` + linear DSO/throughput scaling `sum(EAD)/sum(V)` + i.i.d. CLT or obligor-grain plug-in)**:
  - Step 1: `43.736000 / 63.326667 / 78.438667` (`43.736 / 63.327 / 78.439`). **Exact match.**
  - Step 2: `11.979172 / 14.376657 / 16.737795` (`11.979 / 14.377 / 16.738`). **Exact match.**
  - Step 3 obligor-grain empirical plug-in: `16.424767 / 12.599377 / 13.060303` (`16.425 / 12.599 / 13.060`). **Exact match.**
  - Combined NEC: `INDL_CONF` `31.062891` (`31.063`) under CLT and `44.840569` (`44.841`) under obligor-grain plug-in. **Exact match.**
  - Archive pins verified: composite falsification error `0.643711` (`0.6437`) vs `0.079989` (`0.0800`, `8.05x -> 8.0x`), unrescaled `v=8` SD MAE `0.018263` (`0.01826`) vs `0.002553` (`0.00255`), plus Term Sheet Sections 3.1, 4.1, and 5.2.

### 3. Verification of Step-by-Step Hurried Figures, Diagnostics, and Combine Claims

- **Step 1**: `27,000` unique facility-business-days (`18` facilities x `1,500` banking days, `2021-05-10` to `2027-04-30`, removing `540` formatting/exact duplicates); `2,541` active LCs (`67` `ISSUED` + `2,474` `SETTLED`, excluding `379` `CANCELLED_PRE_ISSUE` after removing `58` duplicates). Fitted `(alpha, phi)` exact LP HiGHS: `(0.972819, 0.334575)`, `(0.980568, 1.456980)`, `(0.975891, 1.288881)` (author `0.9728/0.3346`, `0.9806/1.4570`, `0.9759/1.2889`). `CORE_DISC` OLS mean utilization slope `+0.175909` (`+0.176`). Pooled QR `tau=0.97` slope `phi = 0.324851` (`0.3249`). Top-quartile active-LC median-x P97 ceiling MAE: canonical `0.030822` (`0.0308`), raw headroom `0.334772` (`0.3348`, `10.86x -> 10.9x`), 1-to-1 LC subtraction `0.135110` (`0.1351`, `4.38x -> 4.4x`), pooled frontier `0.196921` (`0.1969`, `6.39x -> 6.4x`). All exact matches.
- **Step 2**: `1,728` program-months (`24` programs x `72` months, `2021-05` to `2027-04`) reconciled to `36,120` deduplicated batches in `shipment_lot_billings.csv` (removing `722` duplicates; max monthly volume difference `5.68e-14`, `CAD 0.000000M`). Mean within-program `r(EAD, V)` across steady-18 programs: `0.939123 / 0.962582 / 0.944321` (`0.939 / 0.963 / 0.944`); across all-24 programs: `0.807001 / 0.878293 / 0.806723` (`0.807 / 0.878 / 0.807`). Six programs underwent >30% ERP lot shifts in `2024-05` (`PRG_CD_137` +63.3%, `PRG_CD_143` -45.4%, `PRG_XE_241` +63.3%, `PRG_XE_248` -45.0%, `PRG_IC_339` +63.0%, `PRG_IC_346` -45.1%), forming the exact `1,512`-row train / `216`-row post-shift test split. Out-of-regime relative EAD MAE: sector OLS `(c0, c1)` `2.3640%` (`2.36%`), sector DSO/throughput scaling `24.4454%` (`24.45%`, `10.34x -> 10.3x`), pooled `(c0, c1)` `12.0767%` (`12.08%`, `5.11x -> 5.1x`), pure 1-lot cycle stock `65.0663%` (`65.07%`, `27.52x -> 27.5x`). Fitted `(c0, c1)`: `(1.847952, 9.023846)`, `(1.352318, 23.004420)`, `(2.376562, 12.769031)` (author `1.8480 / 9.02`, `1.3523 / 23.00`, `2.3766 / 12.77`). All exact matches.
- **Step 3**: `33,120` unique `SETTLED` obligor-quarters across `7,200` pools (`2,400` per sector, `480` per size `v in {2, 3, 4, 6, 8}`, `25` quarters `2021Q1` to `2027Q1`), removing `668` duplicates and `270` `VOID_REVERSED` rows (all 270 have blank `realized_loss_rate`). Held-out `v=8` block SD MAE (trained on `v <= 6`): sector ANOVA `0.002553` (`0.00255`), i.i.d. CLT `0.006449` (`0.00645`, `2.53x -> 2.5x`), unrescaled pool SD `0.018263` (`0.01826`, `7.15x -> 7.2x`), pooled global dispersion `0.003233` (`0.00323`, `1.27x -> 1.3x`). Within-sector random-effects ANOVA: `CORE_DISC F = 2.4453, p = 1.31e-191 (< 1e-190)`; `XBDR_EXPT F = 1.2171, p = 4.26e-10 (< 1e-9)`; `INDL_CONF F = 1.2258, p = 9.94e-11 (< 1e-10)`. Cross-sector dispersion tests: within-pool Brown-Forsythe Levene (`scipy.stats.levene` default `center='median'`) `F(2, 33117) = 333.0257` (`333.03`, `p = 6.37e-144 < 1e-143`); Bartlett `chi2 = 3442.49` (`3442.5`, `p = 0.0 < 1e-30`); full mixed-effects LRT (`df=4`, sector means + pooled variance components vs sector variance components) `chi2(4) = 2803.13` (`2803.1`, `p = 0.0 < 1e-30`); nested pool-variance scaling ANOVA on `(lbar - mu_s)^2 ~ inv_v` vs `C(sector) * inv_v`: `F(4, 7194) = 5.9528` (`5.95`, `p = 0.000089`). Sector ANOVA parameters `(mu, tau, se)`: `(0.057571, 0.034213, 0.061033)`, `(0.059512, 0.022894, 0.105387)`, `(0.060452, 0.021969, 0.099152)`. All exact matches.
- **Combine**: Single-step and pairwise hurried replacements match to 3 decimal places: lose Step 1 alone (`alpha=1.0, phi=0.0`) -> `XBDR_EXPT` `18.419` vs `CORE_DISC` `12.096`; lose Step 2 alone (DSO) -> `INDL_CONF` `20.623` vs `CORE_DISC` `3.653`; lose Step 3 alone (CLT) -> `CORE_DISC` `3.459` -> `Pass`; Step 1+2 -> `INDL_CONF` `33.870`; Step 1+3 -> `XBDR_EXPT` `15.427`; Step 2+3 -> `INDL_CONF` `17.816`. Composite archive falsification error (`Step1_topQ_MAE + Step2_OOR_MAE + 10 * Step3_v8_SD_MAE`): canonical `0.079989` (`0.0800`) vs pooled `0.350018` (`0.3500`, `4.4x`), rigorous standard `0.444049` (`0.4440`, `5.5x` on rounded ratio `0.4440/0.0800 = 5.55` / `5.6x` unrounded `5.551`), reflex `0.643711` (`0.6437`, `8.0x`). All 6 directional `+/-10%` perturbations on the 3 core structural parameters `(phi, c0, tau)` preserve `Core Invoice Discounting` (`CORE_DISC` NEC `8.051M` to `9.228M`), as do `c1 +/-10%`, `se +/-10%`, `mu +/-10%`, and `(1 - alpha) +/-10%`.
- **Internal consistency and Gate A / Gate B checks**: Every figure is identical across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives Box. All grains are properly honored (daily snapshots, monthly reconciled panels, obligor-quarter nested pools). Every operative constant and distinctive recommendation phrase (`Core Invoice Discounting`, `Cross-Border Export Factoring`, `Industrial Supply-Chain Confirming`, `Pass`, `deployable factoring fee revenue`, `funded working-capital carrying charges`, `retained first-loss credit-insurance losses`, `quarterly stop-loss`) appears verbatim in the prompt and `Laurentian_FY28_Buyout_Term_Sheet.pdf`.

---

## Part B: Determinism (Gates C, D, and E)

### 1. Committed Answer and Deciding Steps

- **Committed answer**: Acquire `Core Invoice Discounting` (FY2027/28 Net Economic Contribution `CAD 8.644M`, clearing the `CAD 5.00M` hurdle and beating `XBDR_EXPT` `CAD 4.805M` and `INDL_CONF` `CAD 3.594M`).
- **Three independent deciding steps**:
  1. **Step 1 (Upper-envelope LC headroom frontier)**: Estimating sector-specific usable revolving capacity under concurrent active import LCs (`phi = 0.3346 / 1.4570 / 1.2889`) rather than raw headroom (`phi = 0`) or uniform 1-to-1 LC subtraction (`phi = 1`).
  2. **Step 2 (Lot-cycle plus float working-capital EAD)**: Separating billing-lot cycle stock `c0 * (active_lanes * mean_lot_size)` from throughput float `c1 * daily_throughput` rather than scaling EAD proportionally to throughput/DSO.
  3. **Step 3 (Change-of-support stop-loss variance scaling)**: Decomposing pool loss variance into persistent systematic variance `tau^2` plus idiosyncratic variance `se^2 / m` scaled to contractual FY2027/28 tranche sizes `m = 120, 180, 160` rather than unrescaled obligor plug-in or i.i.d. CLT `Var / m`.

### 2. Fork and Strongest-Rival Table (26 Rows Run in Code)

Notation: Each row shows component figures `(CORE_DISC, XBDR_EXPT, INDL_CONF)` in CAD M, whether all three land inside the author's `+/-3%` band (`IN` / `OUT`), combined NEC call (holding the other two steps at canonical unless noted as a combined route), and the pin or classification.

| # | Alternative / Fork (Step) | Source | Component figures (CAD M) | Band | Call (CORE vs runner-up NEC) | Pin / Ruling |
|---|---|---|---|---|---|---|
| 1 | Step 1: LP QR `tau=0.95` | Box valid 1 | `40.147 / 49.449 / 64.900` | `IN` | `CORE_DISC` (`8.507` vs `4.541`) | Valid route; inside band, preserves call |
| 2 | Step 1: 16-bin mean-x P97 OLS | Box valid 2 | `40.303 / 50.176 / 65.622` | `IN` | `CORE_DISC` (`8.663` vs `5.269`) | Valid route; inside band, preserves call |
| 3 | Step 1: Neighbor quantiles `tau=0.90 / 0.98 / 0.99` | Choice point | `39.918..40.539 / 49.090..50.145 / 64.412..65.697` | `IN` | `CORE_DISC` (`8.278..8.899` vs `4.183..5.237`) | All inside band, preserve call |
| 4 | Step 1: **Strongest Rival A** Half-Normal SFA MLE | You (rival) | `40.739 / 50.251 / 65.802` | `IN` | `CORE_DISC` (`9.099` vs `5.343`) | Inside band, preserves call |
| 5 | Step 1: **Strongest Rival B** Exponential SFA MLE | You (rival) | `40.369 / 49.653 / 65.108` | `IN` | `CORE_DISC` (`8.729` vs `4.745`) | Inside band, preserves call |
| 6 | Step 1: Facility-FE LP QR / Per-facility QR / Limit-weighted QR / Quadratic QR (`tau=0.97`) | Choice points | `40.274..40.286 / 49.705..49.779 / 65.167..65.279` | `IN` | `CORE_DISC` (`8.634..8.646` vs `4.797..4.871`) | All inside band, preserve call |
| 7 | Step 1: LC expiry exclusive (`< expiry_date`) & `SETTLED`-only & 2-yr window & 12-mo avg plan | Choice points | `40.264..40.328 / 49.628..49.712 / 65.138..65.214` | `IN` | `CORE_DISC` (`8.624..8.688` vs `4.720..4.805`) | Stated pins in Term Sheet Sec. 1.2, 3.1, 3.2; all still inside band and preserve call |
| 8 | Step 1: Retain `CANCELLED_PRE_ISSUE` drafts | Choice point | `41.303 / 56.724 / 73.471` | `OUT` | `INDL_CONF` (`11.873` vs `9.663`) | **Pinned (stated)**: Term Sheet Sec. 3.1 ("Draft records marked CANCELLED_PRE_ISSUE represent voided pre-issuance entries and fall outside active commitments") |
| 9 | Step 1: Pooled QR `tau=0.97` across all sectors (`phi=0.3249`) | Notes / Choice point | `39.955 / 63.327 / 78.437` | `OUT` | `XBDR_EXPT` (`18.419` vs `8.315`) | **Pinned (forced)**: Quantile slope heterogeneity Wald `Chi2(2) = 34,155.8 (p = 0.0)`; top-Q P97 MAE `0.1969` vs `0.0308` (`6.4x`); `CORE_DISC` violates `drawn+lc <= limit` on `68.1%` (`96.5%` topQ) vs `0.0%` in other sectors |
| 10 | Step 1: Raw headroom (`alpha=1.0, phi=0.0`) | Box wrong 2 / Notes | `43.736 / 63.327 / 78.439` | `OUT` | `XBDR_EXPT` (`18.419` vs `12.096`) | **Pinned (stated + forced)**: Term Sheet Sec. 3.1-3.2 (usable capacity under scheduled LC balance); top-Q P97 MAE `0.3348` vs `0.0308` (`10.9x`) |
| 11 | Step 1: Uniform 1-to-1 LC subtraction (`alpha=1.0, phi=1.0`) | Box wrong 1 / Notes | `32.592 / 58.635 / 72.772` | `OUT` | `XBDR_EXPT` (`13.727` vs `0.952`) | **Pinned (forced data identity)**: `drawn + active_lc > credit_limit` on `68.1%` of `CORE_DISC` days (`96.5%` topQ), directly falsifying 1-to-1 subtraction; top-Q P97 MAE `0.1351` vs `0.0308` (`4.4x`) |
| 12 | Step 1: OLS mean util / COLS (`OLS + P97 resid`) | Choice point | `37.641 / 44.659 / 58.487` (OLS); `43.687 / 53.291 / 68.644` (COLS) | `OUT` | `CORE_DISC` (`6.001` / `12.047`) | Preserves call; ruled out by Term Sheet Sec. 3.2 (capacity ceiling vs demand mean) and positive `CORE_DISC` mean slope `+0.176` (demand co-movement confounding) |
| 13 | Step 2: WLS `(1/V^2)` no-intercept | Box valid 3 | `6.995 / 17.678 / 33.813` | `IN` | `CORE_DISC` (`8.637` vs `4.799`) | Valid route; inside band, preserves call |
| 14 | Step 2: Huber robust regression with intercept | Box valid 4 | `6.973 / 17.658 / 33.943` | `IN` | `CORE_DISC` (`8.659` vs `4.820`) | Valid route; inside band, preserves call |
| 15 | Step 2: **Strongest Rival C** OLS with intercept / WLS `(1/EAD^2)` / LAD / Program-FE structural `(LX+V)` / MixedLM `(LX+V)` / Additive+Interaction `(L+Q+L*Q+V)` / Extra covariates `(DSO+buyers)` | You (rivals) & Choice points | `6.968..6.994 / 17.637..17.714 / 33.721..34.045` | `IN` | `CORE_DISC` (`8.638..8.665` vs `4.764..4.841`) | All 7 structural rivals land inside band and preserve call |
| 16 | Step 2: Unweighted daily lot size / Actual billing days (`n_days` vs 21) / Steady-18 only / Post-2024-05 only / Shifted-6 only | Choice points | `6.925..7.038 / 17.664..17.737 / 33.745..34.045` | `IN` | `CORE_DISC` (`8.594..8.708` vs `4.741..4.814`) | Term Sheet Sec. 1.3 (21 days) & Sec. 4.1 (all 24 programs); every variant still inside band and preserves call |
| 17 | Step 2: Log-log power law (`log EAD ~ log LX + log V`, Duan smearing) | Choice point | `6.369 / 17.449 / 31.842` | `OUT` | `CORE_DISC` (`9.263` vs `5.519`) | Preserves call; ruled out by additive working-capital identity (`EAD = cycle stock + float`) and nearly 2x worse OOR MAE (`4.43%` vs `2.36%`) |
| 18 | Step 2: Pooled `(c0, c1)` across all sectors | Notes / Choice point | `9.243 / 18.265 / 29.594` | `OUT` | `INDL_CONF` (`7.767` vs `6.389`) | **Pinned (forced)**: Sector heterogeneity `F(4, 1722) = 10,356.7 (p = 0.0)`; OOR MAE `12.08%` vs `2.36%` (`5.1x`) |
| 19 | Step 2: Linear DSO/throughput (`sum(EAD)/sum(V)`) & Program-FE DSO/throughput (`EAD ~ V + DSO + C(program_id)`) | Box wrong 1 & 2 / Notes | `11.979 / 14.377 / 16.738` (DSO); `11.806 / 14.361 / 16.727` (FE) | `OUT` | `INDL_CONF` (`20.623` / `20.634` vs `3.653` / `3.826`) | **Pinned (stated + forced)**: Term Sheet Sec. 4.1-4.2 (explicitly requires billing-lot parameters and all 24 programs incl. ERP shifts); OOR post-ERP-shift MAE `24.45%` (DSO) and `26.28%` / `36.94%` (FE) vs `2.36%` (`10.3x` to `15.6x`) |
| 20 | Step 3: Exact profile REML + Gamma (GLS `mu`) & Exact profile ML + Gamma | Box valid 5 & You | `21.390 / 23.656 / 24.253` (REML); `21.392 / 23.661 / 24.258` (ML) | `IN` | `CORE_DISC` (`8.506` / `8.504` vs `4.783` / `4.779`) | Valid routes; inside band, preserve call |
| 21 | Step 3: ANOVA + Lognormal / Beta / Normal / Truncated Normal / Inverse Gaussian / Weibull / Empirical `v=8` shape rescaled to `sd_m` | Box valid 6 & Choice points | `21.080..21.615 / 23.499..23.813 / 23.888..24.262` | `IN` | `CORE_DISC` (`8.281..8.816` vs `4.627..4.941`) | All 7 distributional families land inside band and preserve call |
| 22 | Step 3: **Strongest Rival D** Exposure-weighted exact ANOVA / Pairwise covariance (equal-pair & equal-pool) / Across-v ANOVA / Clipped `loss_rate <= 1.0` | You (rivals) & Choice points | `21.150..21.487 / 23.621..24.339 / 24.027..24.629` | `IN` | `CORE_DISC` (`8.409..8.746` vs `4.101..4.818`) | All 5 obligor-level variance-component rivals land inside band and preserve call (and crossed quarter/obligor REs are null: quarter `p >= 0.098`, obligor `p >= 0.306`) |
| 23 | Step 3: 5-point `Var_v ~ tau^2 + se^2/v` (OLS / IRLS-WLS / v-WLS, discarding within-pool obligor data) | Choice point | `22.068..22.321 / 23.787..25.031 / 24.456..25.623` | `OUT` | `CORE_DISC` (`7.575..7.828` vs `3.408..4.652`) | Preserves call; ruled out by standard variance-components practice and Term Sheet Sec. 2.3 ("as tight as Laurentian's historical operational records can honestly support"): discarding 25,920 within-pool df inflates `Var(tau_hat)` by `12.9x-24.1x` and contradicts direct within-pool `se` in `CORE_DISC` by `8.2` sigma (`0.07219` vs `0.06103`) |
| 24 | Step 3: Pooled global `(tau, se)` with sector `mu_s` | Notes / Choice point | `22.397 / 22.990 / 23.213` | `OUT` | `CORE_DISC` (`7.499` vs `5.450`) | Preserves call; **pinned (forced)** by Levene `F=333.03 (p < 1e-143)`, Bartlett `chi2=3442.5`, LRT `chi2(4)=2803.1`, nested `F(4,7194)=5.95 (p=0.000089)`, and `v=8` MAE (`0.00323` vs `0.00255`) |
| 25 | Step 3: Naive i.i.d. CLT (`Var/m`) & Obligor-grain plug-in & Unrescaled `v=8` empirical | Box wrong 1 & 2 / Notes | `26.437 / 26.627 / 26.838` (CLT); `16.425 / 12.599 / 13.060` (emp); `19.973 / 20.234 / 20.876` (v=8) | `OUT` | `Pass` (`3.459`, CLT); `XBDR_EXPT` (`15.840`, emp); `CORE_DISC` (`9.923`, v=8) | **Pinned (stated + forced)**: Term Sheet Sec. 5.2 (stop-loss attaches per quarterly tranche of `m = 120, 180, 160` obligors); ANOVA `F = 2.445 (p < 1e-190)` rejects i.i.d. CLT; held-out `v=8` SD MAE `0.00645` (CLT) & `0.01826` (unrescaled) vs `0.00255` |
| 26 | Combined: Rigorous standard banking (Wrong 1) & Reflex raw-archive (Wrong 2) & CORRA floating carry rate | Box wrong 1 & 2 / Distractor | Wrong 1 NEC `-9.051 / 14.047 / 25.407`; Wrong 2 NEC `1.920 / 18.723 / 31.063` (CLT) or `11.932 / 32.751 / 44.841` (emp) | `OUT` | `INDL_CONF` | **Pinned**: Composite falsification error `0.4440` (`5.5x`) and `0.6437` (`8.0x`) vs `0.0800`, direct `68.1%/96.5%` identity violation, Term Sheet Sec. 3.1-5.2; CORRA floating rates ruled out by Term Sheet Sec. 4.2 & `ic_sourcing_thread_may2027.txt` (Megan Hamilton: "locked cooperative funding carry rates are fixed directly in the Term Sheet schedule rather than floating off external macro rates") |

### 3. Convention Check

Every deciding rule was searched both ways across all shipped inputs:
- **Stated rules (quoted)**: Single-structure buyout above `CAD 5.00M` hurdle else `Pass` (Prompt; Term Sheet Sec. 2.1); NEC identity and fixed amortizations `3.40 / 3.60 / 3.80` (Term Sheet Sec. 2.2, Table 1, `buyout_pro_forma_summary_fy28.xlsx`); full-precision propagation and precision standard (Term Sheet Sec. 2.3); unique-record deduplication, CAD k -> M by `/1,000`, and 21 business-day monthly convention (Term Sheet Sec. 1.3); inclusive `ISSUED`/`SETTLED` LC window excluding `CANCELLED_PRE_ISSUE` (Term Sheet Sec. 3.1); month-by-month `min(demand, effective capacity)` at `1/12` of contracted fee rates `16.8% / 18.4% / 17.8%` (Term Sheet Sec. 3.2); all 24 programs incl. ERP shifts and locked carry rates `7.2% / 7.8% / 7.5%` (Term Sheet Sec. 4.1-4.2; Megan Hamilton email); `SETTLED` obligor-quarters Q1 2021-Q1 2027 excluding `VOID_REVERSED`, quarterly stop-loss deductible `5.90%` on `CAD 475.0M` at `m = 120, 180, 160` obligors (Term Sheet Sec. 5.1-5.2).
- **Forced rules (data identities and decisive statistical tests)**: Sector-specific upper-envelope LC headroom (`drawn + active_lc > limit` on `68.1%` of `CORE_DISC` days / `96.5%` topQ; Wald `Chi2(2) = 34,155.8`); sector-specific additive lot-cycle + float EAD (`F(4, 1722) = 10,356.7`; OOR MAE `2.36%` vs `24.45%` DSO and `12.08%` pooled); sector-specific random-effects variance components (`F = 2.445`, Levene `F = 333.03`, Bartlett `3442.5`, LRT `2803.1`, nested `F = 5.95`; zero quarter or obligor crossed effects).
- **Unstated or contradicted rules**: `0`. No two documents contradict each other on any deciding point; the two distractor CSVs (`boc_corra_cad_yield_curve_2021_2027.csv`, `montreal_toronto_backoffice_staffing_2024_2027.csv`) are cleanly non-binding per Term Sheet Sec. 2.2, Sec. 4.2, and the IC email thread.

### 4. Prompt-Instruction Replay and Literal Population Compliance

Every sentence in `prompt.txt` was replayed literally:
1. *"What FY2027/28 factoring portfolio buyout (Core Invoice Discounting, Cross-Border Export Factoring, Industrial Supply-Chain Confirming, or Pass) delivers the highest net economic contribution above Laurentian's CAD 5.00M hurdle?"* -> Followed literally (`Core Invoice Discounting`, `CAD 8.644M > CAD 5.00M`).
2. *"Acquiring a single structure covers the 1 July 2027 to 30 June 2028 operating year using archived books through 30 April 2027, with Pass chosen if no option clears CAD 5.00M."* -> Followed literally: full archived books through `30 April 2027` (`27,000` facility-days, `2,541` active LCs, `1,728` program-months across all `24` programs, `36,120` settlement batches, `33,120` settled obligor-quarters through `2027Q1`) with zero silent population trimming.
3. *"Estimate deployable factoring fee revenue and funded working-capital carrying charges in CAD millions for each buyout option across FY2027/28."* -> Followed literally (all 6 figures in CAD M).
4. *"Also estimate expected retained first-loss credit-insurance losses in CAD millions for each buyout option under the quarterly stop-loss terms."* -> Followed literally (all 3 figures in CAD M at `m = 120, 180, 160`, `5.90%` deductible, `CAD 475.0M` insured exposure).
5. *"Return an Excel workbook opening with the buyout call and supporting sheets tracing every FY2027/28 figure back to the historical records."* -> Followed literally (`laurentian_buyout_valuation_fy28.xlsx`, six-sheet workbook opening on the buyout call).

### 5. Margin and Independent 2,688-Combination Defensible Grid

- Canonical `CORE_DISC` NEC `CAD 8.644M` clears the `CAD 5.00M` hurdle by **`+CAD 3.644M`** and leads runner-up `XBDR_EXPT` (`CAD 4.805M`) by **`+CAD 3.840M`** exact (`CAD 3.839M` rounded display difference).
- Across an independent **2,688-combination defensible Cartesian grid** (`16` Step 1 frontier estimators incl. QR `0.90..0.99`, Half-Normal/Exponential SFA, Facility-FE/Quadratic/Limit-weighted QR, and 12/16/20-bin P95/P97 OLS; `12` Step 2 structural estimators incl. OLS, WLS, Huber, LAD, Program-FE, MixedLM, additive+interaction, unweighted lot; `14` Step 3 estimators incl. ANOVA, REML, ML, exposure-weighted ANOVA, pairwise covariance, across-v ANOVA, clipped `<=1.0`, and 7 distributional families):
  - **Call flips**: **`0 / 2,688`**
  - `CORE_DISC` NEC range: `[CAD 7.908M, CAD 9.291M]` (worst-case hurdle clearance **`+CAD 2.908M`**)
  - `XBDR_EXPT` NEC range: `[CAD 3.438M, CAD 5.768M]`
  - `INDL_CONF` NEC range: `[CAD 1.938M, CAD 4.499M]`
  - Worst-case `CORE_DISC` lead over runner-up across all 2,688 combinations: **`+CAD 2.860M`**; `(CORE - XBDR)` half-spread is `CAD 1.045M`, so the canonical lead (`3.840M`) equals **`3.67x`** the half-spread (not thin).

### 6. Reproducibility, Data Anomalies, and Giveaways

- **Reproducibility / Seeds**: The canonical pipeline is closed-form and exact (exact LP HiGHS QR, OLS, unbalanced ANOVA, closed-form Gamma integration). Optional Monte Carlo verification states canonical seed `20270514` and was independently rerun across 5 seeds (`20270514`, `42`, `12345`, `99999`, `20270630`, `N = 200,000` draws each): all 5 seeds yield `CORE_DISC` NEC `8.614M` to `8.657M`, all 9 figures remain within `0.03M` of closed-form and well inside `+/-3%` bands, and **5/5 preserve `Core Invoice Discounting`**.
- **Data anomalies**: Every anomaly is deterministic and cleanly resolved by Term Sheet Sections 1.3, 3.1, and 5.1: mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-Mon-YYYY`), whitespace padding, `"CAD "` currency prefixes, exact/formatting duplicates (`540` in `facility_daily_balances.csv`, `58` in `import_lc_schedules.csv`, `722` in `shipment_lot_billings.csv`, `668` in `obligor_loss_records.csv`; `0` conflicting values on any primary key), `379` `CANCELLED_PRE_ISSUE` drafts, and `270` `VOID_REVERSED` rows (all 270 carry blank `realized_loss_rate`; all `33,120` `SETTLED` rows have complete numeric loss rates). Thirteen `SETTLED` obligor-quarter loss rates exceed `1.0` (`11` in `XBDR_EXPT`, `2` in `INDL_CONF`, max `1.945`); clipping them at `1.0` moves `XBDR_EXPT` ECL by only `+0.222M` (still well inside band, call unchanged).
- **Giveaways**: `none`. Full text/XML grep across `Laurentian_FY28_Buyout_Term_Sheet.pdf`, `buyout_pro_forma_summary_fy28.xlsx`, and `ic_sourcing_thread_may2027.txt` returned `0` hits for any golden component/NEC figure or methodology keyword (`quantile`, `HiGHS`, `tau`, `0.97`, `Gamma`, `ANOVA`, `REML`, `change-of-support`, `cross-collateral`, `haircut`, `holdback`). No scripts or deliverable copies are present in `inputs/`.

---

## Fix

**`none`** (Disposition: **`APPROVE`**; `DETERMINISTIC`, `0` mismatches, `0` unpinned forks, `0` giveaways).

Two minor, non-blocking prose clarity notes (recorded for transparency only; neither affects correctness, reproducibility, bands, or determinism):
1. In `Combine` item 3, `"All 6 fitted-parameter +/-10% perturbations preserve Core Invoice Discounting"` concisely refers to the 6 directional `+/-10%` perturbations on the 3 core structural parameters `(phi, c0, tau)` (all 6 verified, plus `c1`, `se`, `mu`, and `1 - alpha`; shifting the raw intercept `alpha` itself by `+/-10%` would push `alpha` above `1.0` to `1.07` or down to `0.876`). Naming `(phi, c0, tau)` parenthetically if blocks are ever touched would remove any possible reader ambiguity.
2. In `Alternatives` Wrong Approach 1, the cited Step 2 post-ERP-migration relative EAD MAE (`24.45%`) is the sector DSO/throughput scaling OOR MAE from Step 2; the exact Program-FE(`V + contractual_dso_days`) OOR MAE on the same 1,512/216 split is even worse (`26.28%` using sector-average FE or `36.94%` using program-specific FE), so the quoted `24.45%` is strictly conservative and does not weaken the pin.
